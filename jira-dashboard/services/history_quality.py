"""
services/history_quality.py
===========================
Qualité des historiques Jira (Administration > Données) : tickets dont l'historique fausse les délais, la VSM
ou les indicateurs de flux, sans provoquer d'erreur. Contrôles :

- « Fermé sans travail » : ticket terminé (hors annulé) jamais passé par un statut de travail (active_statuses).
  Délais et VSM le comptent alors comme de l'attente pure (souvent : fermé en masse ou travail hors Jira).
- « Réouvert » : sortie d'un statut de fin (closing_statuses) vers un autre statut. Du travail refait ;
  la date de fermeture retenue est la dernière.
- « Statuts en rafale » : au moins `burst_size` changements de statut en moins de `burst_minutes` minutes.
  Signe d'un ticket régularisé après coup : le temps par statut ne reflète pas le travail réel.
- « Priorité changée après le début » : changement de priorité après le début du travail (ou de la création
  pour un ticket jamais démarré si c'est une anomalie). Les délais par priorité retiennent la priorité FINALE.
- « Dates incohérentes » : changement de statut daté avant la création du ticket.
- Statuts non cités dans la configuration : voir Administration > Configuration (find_uncited_statuses).

Inspiré des contrôles des rapports mensuels d'anomalies et du rapport Lean LIVERUN (« vérification des
priorités », « statuts enchaînés rapidement », « retours en arrière »).
"""

from __future__ import annotations

from typing import Any, Dict, List

import pandas as pd

from services.metrics import normalize_team_key

COLUMNS = ["Ticket", "Projet", "Type", "Statut", "Problème", "Détail"]
PROBLEMS = {
    "Fermé sans travail": "Temps compté en attente pure : efficacité de flux, VSM et Cycle Time faussés.",
    "Réouvert": "Travail refait ; la fermeture retenue est la dernière (délais allongés).",
    "Statuts en rafale": "Statuts régularisés après coup : temps par statut et VSM peu fiables pour ce ticket.",
    "Priorité changée après le début": "Délais par priorité : la priorité finale est retenue.",
    "Dates incohérentes": "Changement de statut avant la création : durées négatives ignorées.",
}


def _fmt(ts: Any) -> str:
    return pd.Timestamp(ts).strftime("%d/%m/%Y %H:%M")


def history_issues(df: pd.DataFrame, config: Dict[str, Any], burst_size: int = 3,
                   burst_minutes: float = 5.0) -> pd.DataFrame:
    """Une ligne par ticket et par problème détecté."""
    if df is None or df.empty or "_transitions" not in df.columns:
        return pd.DataFrame(columns=COLUMNS)
    closing = {normalize_team_key(s) for s in config.get("closing_statuses") or []}
    active = {normalize_team_key(s) for s in config.get("active_statuses") or []}
    cancelled = {normalize_team_key(s) for s in config.get("cancelled_statuses") or []}
    cancelled_res = {str(r).strip().lower() for r in config.get("cancelled_resolutions") or []}
    rows: List[Dict[str, Any]] = []
    col = lambda name: df[name] if name in df.columns else pd.Series([None] * len(df), index=df.index)
    for key, projet, typ, statut, created, done, start, resolution, trans, prios in zip(
            col("Ticket"), col("Projet"), col("Type"), col("Statut"), col("Date création"), col("Date fermeture"),
            col("Date début dev retenue"), col("Résolution"), df["_transitions"], col("_priority_changes")):
        trans = trans or []
        base = {"Ticket": key, "Projet": projet, "Type": typ, "Statut": statut}
        is_cancelled = (normalize_team_key(statut) in cancelled if statut else False) or \
            (str(resolution).strip().lower() in cancelled_res if resolution is not None and not pd.isna(resolution) else False)
        visited = {normalize_team_key(t.get("to_status")) for t in trans if t.get("to_status")}
        if active and done is not None and not pd.isna(done) and not is_cancelled and trans and not (visited & active):
            rows.append({**base, "Problème": "Fermé sans travail",
                         "Détail": " → ".join(str(t.get("to_status")) for t in trans[-4:])})
        # Statut quitté = statut d'arrivée du changement précédent (plus fiable que fromString, renommages).
        reopen = [dict(b, from_status=a.get("to_status")) for a, b in zip(trans, trans[1:])
                  if normalize_team_key(a.get("to_status")) in closing
                  and normalize_team_key(b.get("to_status")) not in closing]
        if reopen:
            rows.append({**base, "Problème": "Réouvert",
                         "Détail": "; ".join(f"{_fmt(t['timestamp'])} : {t.get('from_status')} → {t.get('to_status')}"
                                             for t in reopen[:3]) + (" ..." if len(reopen) > 3 else "")})
        stamps = [pd.Timestamp(t["timestamp"]) for t in trans if t.get("timestamp") is not None]
        window = pd.Timedelta(minutes=burst_minutes)
        for i in range(len(stamps) - burst_size + 1):
            if stamps[i + burst_size - 1] - stamps[i] <= window:
                j = i + burst_size - 1
                while j + 1 < len(stamps) and stamps[j + 1] - stamps[i] <= window:
                    j += 1
                rows.append({**base, "Problème": "Statuts en rafale",
                             "Détail": f"{j - i + 1} changements le {_fmt(stamps[i])} en "
                                       f"{(stamps[j] - stamps[i]).total_seconds() / 60:.0f} min : "
                                       + " → ".join(str(t.get("to_status")) for t in trans[i:j + 1])})
                break
        if created is not None and not pd.isna(created) and stamps and stamps[0] < pd.Timestamp(created) - pd.Timedelta(minutes=1):
            rows.append({**base, "Problème": "Dates incohérentes",
                         "Détail": f"1er changement {_fmt(stamps[0])}, création {_fmt(created)}"})
        ref = start if start is not None and not pd.isna(start) else None
        if ref is not None and prios:
            late = [c for c in prios if pd.Timestamp(c["timestamp"]) > pd.Timestamp(ref)]
            if late:
                rows.append({**base, "Problème": "Priorité changée après le début",
                             "Détail": f"début {_fmt(ref)} ; " + "; ".join(
                                 f"{_fmt(c['timestamp'])} : {c.get('from')} → {c.get('to')}" for c in late[:3])})
    return pd.DataFrame(rows, columns=COLUMNS)


def history_summary(issues: pd.DataFrame, n_tickets: int) -> pd.DataFrame:
    """Nombre et part des tickets par problème, avec l'impact sur les indicateurs."""
    counts = issues.groupby("Problème")["Ticket"].nunique() if not issues.empty else pd.Series(dtype=int)
    return pd.DataFrame([{"Problème": p, "Tickets": int(counts.get(p, 0)),
                          "% des tickets": round(100 * counts.get(p, 0) / n_tickets, 1) if n_tickets else 0.0,
                          "Impact": impact} for p, impact in PROBLEMS.items()])


def short_stays_share(df: pd.DataFrame, config: Dict[str, Any], minutes: float = 60.0) -> Dict[str, Any]:
    """Part des séjours dans un statut (hors statuts de fin) qui durent moins de `minutes` minutes. Élevée, elle
    signale des statuts enchaînés sans travail réel (médianes de la VSM tirées vers zéro)."""
    if df is None or df.empty or "_transitions" not in df.columns:
        return {"sejours": 0, "courts": 0, "part": None}
    closing = {normalize_team_key(s) for s in config.get("closing_statuses") or []}
    total = short = 0
    limit = pd.Timedelta(minutes=minutes)
    for trans in df["_transitions"]:
        trans = trans or []
        for a, b in zip(trans, trans[1:]):
            if normalize_team_key(a.get("to_status")) in closing:
                continue
            total += 1
            if pd.Timestamp(b["timestamp"]) - pd.Timestamp(a["timestamp"]) < limit:
                short += 1
    return {"sejours": total, "courts": short, "part": round(100 * short / total, 1) if total else None}
