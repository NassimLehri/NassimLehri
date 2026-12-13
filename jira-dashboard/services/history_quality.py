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
- « Priorité changée après le début » : changement de priorité après le début du travail ; pour une anomalie,
  après le DÉPART DU DÉLAI de correction (statut « prête », comme la « vérification des priorités » des
  rapports d'anomalies). Le détail précise si le changement reste dans les priorités urgentes
  (anomaly_urgent_priorities : sans effet sur le périmètre) ou en sort / y entre (à examiner). Les délais
  par priorité retiennent la priorité FINALE.
- « Dates incohérentes » : changement de statut daté avant la création du ticket.
- « Délai quasi nul » (v200) : anomalie dont le départ et la fin du délai de correction s'enchaînent en
  moins de 15 minutes : statuts sans doute régularisés après coup, délai de 0 j à lire avec prudence.
- « Environnement modifié » (v200) : le champ environnement a changé (ex. Recette -> Production) ; le ticket
  est compté dans l'environnement ACTUEL.
- Statuts non cités dans la configuration : voir Administration > Configuration (find_uncited_statuses).

Inspiré des contrôles des rapports mensuels d'anomalies et du rapport Lean LIVERUN (« vérification des
priorités », « statuts enchaînés rapidement », « retours en arrière »).
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional

import pandas as pd

from services.metrics import normalize_team_key

COLUMNS = ["Ticket", "Projet", "Type", "Statut", "Problème", "Détail"]
PROBLEMS = {
    "Fermé sans travail": "Temps compté en attente pure : efficacité de flux, VSM et Cycle Time faussés.",
    "Réouvert": "Travail refait ; la fermeture retenue est la dernière (délais allongés).",
    "Statuts en rafale": "Statuts régularisés après coup : temps par statut et VSM peu fiables pour ce ticket.",
    "Priorité changée après le début": "Délais par priorité : la priorité finale est retenue.",
    "Dates incohérentes": "Changement de statut avant la création : durées négatives ignorées.",
    "Délai quasi nul": "Délai de correction de moins de 15 min : statuts régularisés après coup ? Moyennes tirées vers 0.",
    "Environnement modifié": "Compté dans l'environnement actuel : délais et volumes par environnement à relire.",
}
QUICK_DELAY = pd.Timedelta(minutes=15)


def _dated(value: Any) -> bool:
    return value is not None and not pd.isna(value)


def _blank(value: Any) -> bool:
    return value is None or (isinstance(value, float) and pd.isna(value)) or str(value).strip() == ""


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
    cancelled_res = {str(r).strip().lower() for r in config.get("cancelled_resolutions") or ["Canceled", "Abandoned"]}
    urgent = {normalize_team_key(p) for p in config.get("anomaly_urgent_priorities") or ["High", "Highest"]}
    rows: List[Dict[str, Any]] = []
    col = lambda name: df[name] if name in df.columns else pd.Series([None] * len(df), index=df.index)
    is_anomaly = (df["Type Groupe"].astype(str).str.lower() == "anomaly") if "Type Groupe" in df.columns \
        else pd.Series(False, index=df.index)
    for key, projet, typ, statut, created, done, start, resolution, trans, prios, anomaly, ready, ended, delivered, \
            envs in zip(
            col("Ticket"), col("Projet"), col("Type"), col("Statut"), col("Date création"), col("Date fermeture"),
            col("Date début dev retenue"), col("Résolution"), df["_transitions"], col("_priority_changes"), is_anomaly,
            col("Date prête pour correction"), col("Date terminé (anomalie)"), col("Date livraison (anomalie)"),
            col("_environment_changes")):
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
        has_ready = anomaly and _dated(ready)
        ref = ready if has_ready else (start if _dated(start) else None)
        if ref is not None and prios:
            late = [c for c in prios if pd.Timestamp(c["timestamp"]) > pd.Timestamp(ref)]
            if late:
                if anomaly:
                    moved = any((normalize_team_key(c.get("from")) in urgent) != (normalize_team_key(c.get("to")) in urgent)
                                for c in late)
                    effect = " (entre ou sort des priorités urgentes : à examiner)" if moved else \
                        " (reste dans les priorités urgentes : sans effet sur le périmètre)"
                else:
                    effect = ""
                rows.append({**base, "Problème": "Priorité changée après le début",
                             "Détail": f"{'départ du délai' if has_ready else 'début'} {_fmt(ref)} ; " + "; ".join(
                                 f"{_fmt(c['timestamp'])} : {c.get('from')} → {c.get('to')}" for c in late[:3]) + effect})
        if has_ready:
            quick = [(label, end) for label, end in (("terminée", ended), ("livrée", delivered))
                     if _dated(end) and pd.Timedelta(0) <= pd.Timestamp(end) - pd.Timestamp(ready) < QUICK_DELAY]
            if quick:
                label, end = quick[0]
                minutes = (pd.Timestamp(end) - pd.Timestamp(ready)).total_seconds() / 60
                rows.append({**base, "Problème": "Délai quasi nul",
                             "Détail": f"prête le {_fmt(ready)}, {label} {minutes:.0f} min plus tard ({_fmt(end)})"})
        real_env = [c for c in envs or [] if not _blank(c.get("from")) and c.get("from") != c.get("to")]
        if real_env:
            rows.append({**base, "Problème": "Environnement modifié",
                         "Détail": "; ".join(f"{c.get('from')} → {c.get('to') or '(vide)'} le {_fmt(c['timestamp'])}"
                                             for c in real_env[:3])})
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


# Départ de chaque mesure du délai de correction (défaut : statut « prête »).
START_COLUMNS = {
    "Délai depuis la priorité (j)": "Départ du délai depuis la priorité",
    "Délai depuis la priorité → livraison (j)": "Départ du délai depuis la priorité → livraison",
}
SMALL_SAMPLE = 5        # en dessous, une seule anomalie fait bouger la moyenne
HEAVY_SHARE = 0.3       # « pèse fortement » : la moyenne baisse d'au moins 30 % sans ce ticket...
HEAVY_MIN_DAYS = 1.0    # ... et d'au moins 1 jour


def _num(value: float) -> str:
    return f"{value:.2f}".replace(".", ",")


def attention_points(rows: pd.DataFrame, config: Dict[str, Any], value_col: str,
                     start_col: Optional[str] = None, end_col: Optional[str] = None) -> List[str]:
    """« Points d'attention » des rapports mensuels d'anomalies, sur les anomalies d'un délai (une ligne par
    anomalie mesurée) : échantillon réduit, anomalie qui pèse fortement sur la moyenne (moyenne sans elle),
    délais quasi nuls (départ -> fin en moins de 15 min), environnement modifié, priorité changée après le
    départ du délai en entrant ou en sortant des priorités urgentes. Phrases prêtes à lire, la plus
    structurante d'abord."""
    if rows is None or rows.empty or value_col not in rows.columns:
        return []
    start_col = start_col or START_COLUMNS.get(value_col, "Date prête pour correction")
    data = rows[pd.to_numeric(rows[value_col], errors="coerce").notna()].reset_index(drop=True)   # index unique
    values = pd.to_numeric(data[value_col], errors="coerce")
    n = len(values)
    if not n:
        return []
    out: List[str] = []
    if n < SMALL_SAMPLE:
        out.append(f"Échantillon réduit ({n} anomalie{'s' if n > 1 else ''}) : une seule anomalie modifie sensiblement "
                   "la moyenne ; préférez la médiane, ou cumulez plusieurs mois.")
    if n >= 3:
        top = values.idxmax()
        mean, rest = float(values.mean()), float(values.drop(top).mean())
        if mean - rest >= max(HEAVY_SHARE * rest, HEAVY_MIN_DAYS):
            out.append(f"{data.loc[top, 'Ticket']} pèse fortement sur la moyenne ({_num(float(values[top]))} j). Sans "
                       f"cette anomalie, la moyenne est de {_num(rest)} j au lieu de {_num(mean)} j.")
    if start_col in data.columns and end_col and end_col in data.columns:
        gap = pd.to_datetime(data[end_col], errors="coerce") - pd.to_datetime(data[start_col], errors="coerce")
        quick = data[(gap >= pd.Timedelta(0)) & (gap < QUICK_DELAY)]
        if not quick.empty:
            keys = ", ".join(map(str, quick["Ticket"].head(5))) + (" ..." if len(quick) > 5 else "")
            out.append(f"{len(quick)} anomalie(s) dont le départ et la fin s'enchaînent en moins de 15 minutes ({keys}) : "
                       "statuts sans doute régularisés après coup, délai proche de 0 à lire avec prudence.")
    issues = history_issues(data, config)
    env = issues[issues["Problème"] == "Environnement modifié"]
    if 0 < len(env) <= 3:
        for _, r in env.iterrows():
            out.append(f"{r['Ticket']} : l'environnement a été modifié ({r['Détail']}). Il est compté dans "
                       "l'environnement actuel.")
    elif len(env) > 3:
        keys = ", ".join(map(str, env["Ticket"].head(5))) + (" ..." if len(env) > 5 else "")
        out.append(f"{len(env)} anomalies ont changé d'environnement ({keys}) : chacune est comptée dans son "
                   "environnement actuel (détail : Administration › Vérifier les données).")
    prio = issues[(issues["Problème"] == "Priorité changée après le début") & issues["Détail"].str.contains("à examiner")]
    if not prio.empty:
        keys = ", ".join(map(str, prio["Ticket"].head(5))) + (" ..." if len(prio) > 5 else "")
        out.append(f"{len(prio)} anomalie(s) dont la priorité est entrée dans les priorités urgentes ou en est sortie "
                   f"après le départ du délai ({keys}) : la priorité retenue est la priorité finale, à examiner "
                   "(détail : Administration › Vérifier les données).")
    return out
