"""
services/committee.py
=====================
Parcours « Comité mensuel » : les chiffres d'UN mois comparés au mois précédent, sur le périmètre
d'anomalies choisi (priorités, environnements, mesure du délai), les cas atypiques à expliquer, et les
commentaires saisis pour ce mois (fichier committee_notes.json dans le dossier des données, voir services/paths.py).

Calcul seul (testable) ; la page est vues/17_Comite_mensuel.py, le PDF export_report.build_committee_pdf.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Optional

import pandas as pd

from services.anomalies import compute_fix_delay_by_group, compute_fix_delay_summary, filter_anomalies, select_anomalies
from services.errors import report
from services.home_kpis import FIX_MEASURES
from services.monthly_report import _anomaly_month, _done_dates, _naive, compute_monthly_report, month_bounds
from services.paths import history_path

NOTES_FILE = "committee_notes.json"
DEFAULT_MEASURE = "« Prête » → terminée"


# ---------------------------------------------------------------------------------------------------------
# Chiffres du mois
# ---------------------------------------------------------------------------------------------------------
def resolve_measure(anos: pd.DataFrame, measure: Optional[str]) -> str:
    """Mesure demandée, ou son équivalent « → terminée » si le périmètre n'a aucune livraison mesurée."""
    measure = measure if measure in FIX_MEASURES else DEFAULT_MEASURE
    col = FIX_MEASURES[measure][0]
    if measure.endswith("livraison") and (col not in anos.columns or anos[col].notna().sum() == 0):
        return measure.replace("livraison", "terminée")
    return measure


def _in_month(df: pd.DataFrame, date_col: str, start: pd.Timestamp, end: pd.Timestamp) -> pd.DataFrame:
    if df.empty or date_col not in df.columns:
        return df.iloc[0:0]
    dates = _naive(df[date_col])
    return df[(dates >= start) & (dates < end)]


def _median(values) -> Optional[float]:
    values = pd.to_numeric(pd.Series(values), errors="coerce").dropna()
    return round(float(values.median()), 2) if len(values) else None


def atypical_cases(rows: pd.DataFrame, value_col: str, minimum: int = 4, top: int = 3) -> pd.DataFrame:
    """Anomalies du mois à expliquer : au-delà de Q3 + 1,5 × (Q3 − Q1) (les points isolés d'une boîte à
    moustaches) ; à défaut (ou avec moins de `minimum` anomalies), les `top` plus longues."""
    columns = ["Ticket", "Priorité", "Environnement", "Délai (j)", "Résumé", "Motif"]
    valid = rows.dropna(subset=[value_col]) if value_col in rows.columns else rows.iloc[0:0]
    if valid.empty:
        return pd.DataFrame(columns=columns)
    values = pd.to_numeric(valid[value_col], errors="coerce")
    picked, motif = valid.iloc[0:0], ""
    if len(valid) >= minimum:
        q1, q3 = values.quantile(0.25), values.quantile(0.75)
        fence = q3 + 1.5 * (q3 - q1)
        picked = valid[values > fence]
        motif = f"au-delà de {fence:.1f} j (cas isolé)"
    if picked.empty:
        picked = valid.loc[values.sort_values(ascending=False).index[:top]]
        motif = "parmi les plus longues du mois"
    out = pd.DataFrame({
        "Ticket": picked["Ticket"],
        "Priorité": picked.get("Priorité"),
        "Environnement": picked.get("Environnement"),
        "Délai (j)": pd.to_numeric(picked[value_col], errors="coerce").round(2),
        "Résumé": picked.get("Résumé"),
        "Motif": motif,
    })
    return out.sort_values("Délai (j)", ascending=False).reset_index(drop=True)[columns]


def _committee_vsm(df, config, start, end) -> pd.DataFrame:
    try:
        from services.vsm import committee_vsm
        return committee_vsm(df, config, start, end)
    except Exception as exc:   # la chaîne de valeur ne doit jamais bloquer le comité
        report("Comité mensuel : chaîne de valeur", exc)
        return pd.DataFrame()


def _attention(rows: pd.DataFrame, config: Dict[str, Any], value_col: str, end_col: str) -> List[str]:
    """Points d'attention (fiabilité) sur les anomalies mesurées du mois ; une erreur ne bloque pas le comité."""
    try:
        from services.history_quality import attention_points
        return attention_points(rows, config, value_col, end_col=end_col)
    except Exception as exc:
        report("Comité mensuel : points d'attention", exc)
        return []


def compute_committee(
    df: pd.DataFrame,
    config: Dict[str, Any],
    issues: Optional[List[dict]],
    month: pd.Timestamp,
    measure: Optional[str] = None,
    priorities: Optional[List[str]] = None,
    environments: Optional[List[str]] = None,
    by_resolution: bool = False,
    include_sprints: bool = True,
) -> Dict[str, Any]:
    """Chiffres du mois `month` et du mois précédent, sur le périmètre d'anomalies donné. `by_resolution` :
    délais rattachés au mois de RÉSOLUTION Jira (comme une vue Structure) au lieu du mois de fin de mesure."""
    start, end = month_bounds(month)
    prev_start, prev_end = month_bounds(start - pd.Timedelta(days=1))
    anos = filter_anomalies(select_anomalies(df, config), priorities or None, environments or None)
    measure = resolve_measure(anos, measure or config.get("anomaly_default_measure"))
    value_col, date_col = FIX_MEASURES[measure]
    if by_resolution:
        date_col = "_date_resolution"

    targets = {str(k): float(v) for k, v in (config.get("anomaly_fix_targets_days") or {}).items()}
    counts = {**_anomaly_month(anos, config, start, end, targets), **anomaly_flow(anos, config, start, end)}
    counts_prev = {**_anomaly_month(anos, config, prev_start, prev_end, targets),
                   **anomaly_flow(anos, config, prev_start, prev_end)}
    rows, rows_prev = _in_month(anos, date_col, start, end), _in_month(anos, date_col, prev_start, prev_end)

    closed = df[df["Cycle Time (j)"].notna()] if "Cycle Time (j)" in df.columns else df.iloc[0:0]
    ct, ct_prev = _in_month(closed, "Date fermeture", start, end), _in_month(closed, "Date fermeture", prev_start, prev_end)
    try:
        from services.dora import deployed_tickets
        deployed = deployed_tickets(df, config)
    except Exception as exc:
        report("Comité mensuel : livraisons", exc)
        deployed = df.iloc[0:0]
    from services.release_dates import DEPLOY_DATE_COL
    days = lambda part: int(_naive(part[DEPLOY_DATE_COL]).dt.normalize().nunique()) if len(part) else 0
    dep, dep_prev = _in_month(deployed, DEPLOY_DATE_COL, start, end), _in_month(deployed, DEPLOY_DATE_COL, prev_start, prev_end)

    sprints = []
    if include_sprints:
        try:
            sprints = compute_monthly_report(df, config, issues, start)["sprints"]
        except Exception as exc:
            report("Comité mensuel : sprints", exc)

    return {
        "mois": start, "mois_precedent": prev_start, "mesure": measure, "par_resolution": by_resolution,
        "perimetre": {"priorites": list(priorities or []), "environnements": list(environments or [])},
        "anomalies": {k: counts[k] for k in ("creees", "annulees", "pct_annulees", "corrigees", "creees_et_corrigees", "corrigees_creees_avant", "backlog_fin")},
        "anomalies_precedent": {k: counts_prev[k] for k in ("creees", "annulees", "pct_annulees", "corrigees", "creees_et_corrigees", "corrigees_creees_avant", "backlog_fin")},
        "relivrees_apres": redelivered_after(anos, config, start, end) if include_sprints else pd.DataFrame(),
        "vsm": _committee_vsm(df, config, start, end) if include_sprints else pd.DataFrame(),
        "delais": compute_fix_delay_summary(rows, value_col),
        "delais_precedent": compute_fix_delay_summary(rows_prev, value_col),
        "par_priorite": compute_fix_delay_by_group(rows, "Priorité", value_col),
        "atypiques": atypical_cases(rows, value_col),
        "points_attention": _attention(rows, config, value_col, FIX_MEASURES[measure][1]),
        "cycle_time": {"mediane": _median(ct["Cycle Time (j)"]) if len(ct) else None, "nb": int(len(ct))},
        "cycle_time_precedent": {"mediane": _median(ct_prev["Cycle Time (j)"]) if len(ct_prev) else None,
                                 "nb": int(len(ct_prev))},
        "livraisons": {"jours": days(dep), "tickets": int(len(dep))},
        "livraisons_precedent": {"jours": days(dep_prev), "tickets": int(len(dep_prev))},
        "sprints": sprints,
    }


def _norm(value: Any) -> str:
    return " ".join(str(value or "").casefold().split())


def cancelled_anomalies(anos: pd.DataFrame, config: Dict[str, Any]) -> pd.Series:
    """Anomalies annulées : statut de cancelled_statuses ou résolution de cancelled_resolutions."""
    statuses = {_norm(s) for s in (config.get("cancelled_statuses") or [])}
    resolutions = {_norm(r) for r in (config.get("cancelled_resolutions") or ["Canceled", "Abandoned"])}
    status = anos["Statut"].map(_norm) if "Statut" in anos.columns else pd.Series("", index=anos.index)
    resolution = anos["Résolution"].map(_norm) if "Résolution" in anos.columns else pd.Series("", index=anos.index)
    return status.isin(statuses) | resolution.isin(resolutions)


def _cancelled_resolution(anos: pd.DataFrame, config: Dict[str, Any]) -> pd.Series:
    resolutions = {_norm(r) for r in (config.get("cancelled_resolutions") or ["Canceled", "Abandoned"])}
    resolution = anos["Résolution"].map(_norm) if "Résolution" in anos.columns else pd.Series("", index=anos.index)
    return resolution.isin(resolutions)


def correction_dates(anos: pd.DataFrame) -> pd.Series:
    """Date de correction : DERNIER passage au statut de livraison (anomaly_delivery_status), sur tout
    l'historique ; à défaut (projet sans statut de livraison), premier statut terminé / fermeture."""
    delivery = _naive(anos["Date livraison (anomalie)"]) if "Date livraison (anomalie)" in anos.columns \
        else pd.Series(pd.NaT, index=anos.index)
    return delivery.fillna(_done_dates(anos))


def anomaly_flow(anos: pd.DataFrame, config: Dict[str, Any], start: pd.Timestamp, end: pd.Timestamp) -> Dict[str, Any]:
    """Créées / annulées / corrigées du mois [start, end[ :
    - créées : date de création dans le mois, annulées comprises (nombre et % d'annulées) ;
    - corrigées : date de correction (correction_dates) dans le mois, hors résolution d'annulation ;
    - créées ET corrigées dans le mois, et corrigées dans le mois mais créées avant."""
    if anos.empty:
        return {"creees": 0, "annulees": 0, "pct_annulees": None, "corrigees": 0, "creees_et_corrigees": 0,
                "corrigees_creees_avant": 0}
    created = _naive(anos["Date création"])
    in_created = (created >= start) & (created < end)
    fixed = correction_dates(anos)
    in_fixed = (fixed >= start) & (fixed < end) & ~_cancelled_resolution(anos, config)
    cancelled = int((in_created & cancelled_anomalies(anos, config)).sum())
    n_created = int(in_created.sum())
    return {
        "creees": n_created, "annulees": cancelled,
        "pct_annulees": round(100 * cancelled / n_created, 1) if n_created else None,
        "corrigees": int(in_fixed.sum()),
        "creees_et_corrigees": int((in_fixed & in_created).sum()),
        "corrigees_creees_avant": int((in_fixed & (created < start)).sum()),
    }


def redelivered_after(anos: pd.DataFrame, config: Dict[str, Any], start: pd.Timestamp, end: pd.Timestamp) -> pd.DataFrame:
    """Point d'attention : anomalies passées au statut de livraison PENDANT le mois puis de nouveau APRÈS :
    leur correction (et leur délai) est rattachée au mois de la dernière livraison, pas à celui-ci."""
    from services.workflow_config import get_anomaly_delivery_statuses
    columns = ["Ticket", "Priorité", "Livraison dans le mois", "Dernière livraison"]
    rows = []
    if anos.empty or "_transitions" not in anos.columns:
        return pd.DataFrame(columns=columns)
    for _, row in anos.iterrows():
        ends = {_norm(s) for s in get_anomaly_delivery_statuses(config, row.get("Projet"))}
        if not ends:
            continue
        passages = [pd.Timestamp(t["timestamp"]) for t in (row.get("_transitions") or [])
                    if t.get("timestamp") is not None and _norm(t.get("to_status")) in ends]
        inside = [t for t in passages if start <= t < end]
        if inside and max(passages) >= end:
            rows.append([row.get("Ticket"), row.get("Priorité"), max(inside), max(passages)])
    return pd.DataFrame(rows, columns=columns)


def flatten_committee(c: Dict[str, Any]) -> Dict[str, Optional[float]]:
    """Chiffres du comité à plat (pour les figer, services/kpi_snapshots.py)."""
    num = lambda v: None if v is None or pd.isna(v) else round(float(v), 2)
    out = {
        "Anomalies créées": num(c["anomalies"]["creees"]),
        "Anomalies corrigées": num(c["anomalies"]["corrigees"]),
        "Anomalies créées annulées": num(c["anomalies"].get("annulees")),
        "Anomalies créées et corrigées dans le mois": num(c["anomalies"].get("creees_et_corrigees")),
        "Anomalies corrigées créées avant le mois": num(c["anomalies"].get("corrigees_creees_avant")),
        "Backlog d'anomalies en fin de mois": num(c["anomalies"]["backlog_fin"]),
        "Délai de correction - médiane (j)": num(c["delais"].get("mediane")),
        "Délai de correction - moyenne (j)": num(c["delais"].get("moyenne")),
        "Délai de correction - P85 (j)": num(c["delais"].get("p85")),
        "Délai de correction - anomalies mesurées": num(c["delais"].get("nb")),
        "Cycle Time - médiane (j)": num(c["cycle_time"]["mediane"]),
        "Livraisons (jours)": num(c["livraisons"]["jours"]),
    }
    for sprint in c.get("sprints") or []:
        out[f"{sprint.get('Sprint')} - SP terminés"] = num(sprint.get("SP terminés"))
    return out


HISTORY_COLUMNS = ["Mois", "Délai médian (j)", "Délai moyen (j)", "Anomalies mesurées", "Anomalies créées",
                   "Anomalies corrigées", "Backlog fin de mois"]


def committee_history(df: pd.DataFrame, config: Dict[str, Any], issues: Optional[List[dict]], last_month: pd.Timestamp,
                      months: int = 12, measure: Optional[str] = None, priorities: Optional[List[str]] = None,
                      environments: Optional[List[str]] = None, by_resolution: bool = False) -> pd.DataFrame:
    """Chiffres du comité recalculés sur les `months` derniers mois (jusqu'à `last_month` inclus), même périmètre."""
    start = month_bounds(last_month)[0]
    rows = []
    for k in range(months - 1, -1, -1):
        month = (start - pd.DateOffset(months=k)).normalize()
        c = compute_committee(df, config, issues, month, measure, priorities, environments, by_resolution,
                              include_sprints=False)
        d, a = c["delais"] or {}, c["anomalies"]
        rows.append([month, d.get("mediane"), d.get("moyenne"), d.get("nb", 0), a["creees"], a["corrigees"],
                     a["backlog_fin"]])
    return pd.DataFrame(rows, columns=HISTORY_COLUMNS)


def frozen_history(snapshots: List[Dict[str, Any]]) -> pd.DataFrame:
    """Dernière photo figée « Comité » de chaque mois : mêmes colonnes que committee_history (vides si absentes)."""
    keys = {"Délai médian (j)": "Délai de correction - médiane (j)", "Délai moyen (j)": "Délai de correction - moyenne (j)",
            "Anomalies mesurées": "Délai de correction - anomalies mesurées", "Anomalies créées": "Anomalies créées",
            "Anomalies corrigées": "Anomalies corrigées", "Backlog fin de mois": "Backlog d'anomalies en fin de mois"}
    latest: Dict[str, Dict[str, Any]] = {}
    for snap in snapshots or []:
        if str(snap.get("commentaire", "")).startswith("Comité"):
            latest[snap["mois"]] = snap
    rows = [[pd.Timestamp(f"{m}-01")] + [(snap.get("chiffres") or {}).get(src) for src in keys.values()]
            for m, snap in sorted(latest.items())]
    return pd.DataFrame(rows, columns=["Mois"] + list(keys))


def scope_label(c: Dict[str, Any]) -> str:
    p = c["perimetre"]
    return (f"Mesure : {c['mesure']} · priorités : {', '.join(p['priorites']) or 'toutes'} · "
            f"environnements : {', '.join(p['environnements']) or 'tous'} · délais rattachés au mois de "
            + ("résolution Jira" if c.get("par_resolution") else "fin de la mesure"))


# ---------------------------------------------------------------------------------------------------------
# Commentaires du comité (par mois)
# ---------------------------------------------------------------------------------------------------------
def notes_path() -> Path:
    return history_path(NOTES_FILE)


def _month_key(month: pd.Timestamp) -> str:
    return pd.Timestamp(month).strftime("%Y-%m")


def load_notes(month: pd.Timestamp, path: Optional[Path] = None) -> Dict[str, Any]:
    """{"faits_marquants": str, "actions": str, "tickets": {clé: commentaire}} du mois (vide sinon)."""
    path = path or notes_path()
    try:
        data = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    except Exception as exc:
        report("Lecture des commentaires du comité", exc)
        data = {}
    notes = data.get(_month_key(month)) or {}
    return {"faits_marquants": notes.get("faits_marquants", ""), "actions": notes.get("actions", ""),
            "tickets": dict(notes.get("tickets") or {})}


def save_notes(month: pd.Timestamp, notes: Dict[str, Any], path: Optional[Path] = None) -> None:
    path = path or notes_path()
    try:
        data = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    except Exception:
        data = {}
    data[_month_key(month)] = {"faits_marquants": notes.get("faits_marquants", ""),
                               "actions": notes.get("actions", ""),
                               "tickets": {k: v for k, v in (notes.get("tickets") or {}).items() if v}}
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(path)
