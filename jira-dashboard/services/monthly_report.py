"""
services/monthly_report.py
===========================
Données du rapport mensuel (anomalies + sprints) : calcule, pour un mois donné, les indicateurs déjà
présents dans l'app (créées / corrigées, backlog, délais de correction, objectifs, sprints clôturés)
sans rien recalculer d'autre — le PDF (services/export_report.build_monthly_report_pdf) ne fait que les mettre en page.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional

import pandas as pd

from services.errors import report

from services.anomalies import (
    DONE_DATE_COL,
    compute_fix_delay_by_group,
    compute_fix_delay_summary,
    compute_overdue_open,
    compute_target_compliance,
    select_anomalies,
)
from services.sprint import (
    build_sprint_directory,
    compute_velocity_trend,
    load_sprint_manual_data,
)


def month_bounds(month: pd.Timestamp) -> "tuple[pd.Timestamp, pd.Timestamp]":
    """(début du mois, début du mois suivant) — fin exclusive."""
    start = pd.Timestamp(month).normalize().replace(day=1)
    return start, start + pd.offsets.MonthBegin(1)


def _naive(series: pd.Series) -> pd.Series:
    s = pd.to_datetime(series, errors="coerce")
    return s.dt.tz_localize(None) if getattr(s.dt, "tz", None) is not None else s


def _done_dates(anos: pd.DataFrame) -> pd.Series:
    done = _naive(anos[DONE_DATE_COL]) if DONE_DATE_COL in anos.columns else pd.Series(pd.NaT, index=anos.index)
    if "Date fermeture" in anos.columns:
        done = done.fillna(_naive(anos["Date fermeture"]))
    return done


def _anomaly_month(anos: pd.DataFrame, config: Dict[str, Any], start: pd.Timestamp, end: pd.Timestamp,
                   targets: Dict[str, float]) -> Dict[str, Any]:
    if anos.empty:
        return {"creees": 0, "corrigees": 0, "backlog_fin": 0, "delais": {}, "par_priorite": pd.DataFrame(), "objectifs": pd.DataFrame()}
    created = _naive(anos["Date création"])
    done = _done_dates(anos)
    in_created = (created >= start) & (created < end)
    in_done = (done >= start) & (done < end)
    corrected = anos[in_done]
    # Backlog en fin de mois = créées avant la fin du mois et pas encore terminées à cette date
    ends = done
    opened_at_end = ((created < end) & (ends.isna() | (ends >= end))).sum()
    return {
        "creees": int(in_created.sum()),
        "corrigees": int(in_done.sum()),
        "backlog_fin": int(opened_at_end),
        "delais": compute_fix_delay_summary(corrected),
        "par_priorite": compute_fix_delay_by_group(corrected, "Priorité"),
        "objectifs": compute_target_compliance(corrected, targets) if targets else pd.DataFrame(),
    }


def compute_monthly_report(
    df: pd.DataFrame,
    config: Dict[str, Any],
    issues: Optional[List[Dict[str, Any]]],
    month: pd.Timestamp,
) -> Dict[str, Any]:
    """Rapport du mois `month` (n'importe quel jour du mois) avec comparaison au mois précédent."""
    start, end = month_bounds(month)
    prev_start, prev_end = month_bounds(start - pd.Timedelta(days=1))
    targets = {str(k): float(v) for k, v in (config.get("anomaly_fix_targets_days") or {}).items()}
    anos = select_anomalies(df, config)

    current = _anomaly_month(anos, config, start, end, targets)
    previous = _anomaly_month(anos, config, prev_start, prev_end, targets)
    overdue = compute_overdue_open(anos, config, targets, now=end - pd.Timedelta(seconds=1)) if targets else pd.DataFrame()

    sprints: List[Dict[str, Any]] = []
    try:
        directory = build_sprint_directory(issues or [], config.get("sprint_field", "customfield_10004"))
        if not directory.empty:
            velocity = compute_velocity_trend(df, directory, config)
            manual = load_sprint_manual_data()
            for _, row in directory.iterrows():
                close = row.get("Date clôture")
                close = row.get("Date fin") if close is None or pd.isna(close) else close
                if close is None or pd.isna(close):
                    continue
                close = pd.Timestamp(close).tz_localize(None) if pd.Timestamp(close).tzinfo else pd.Timestamp(close)
                if not (start <= close < end):
                    continue
                v = velocity[velocity["Sprint"] == row["Sprint"]]
                if v.empty:
                    continue
                v = v.iloc[0]
                rec = manual.get(row["Sprint"], {}) or {}
                sprints.append({
                    "Sprint": row["Sprint"], "SP terminés": v.get("SP terminés"), "Tickets terminés": v.get("Nb tickets terminés"),
                    "Jours-dev": v.get("Jours-développeur"), "Célérité (pts/j-dev)": v.get("Célérité (pts/j-dev)"),
                    "Objectif atteint": {True: "Oui", False: "Non"}.get(rec.get("atteint"), "-"),
                })
    except Exception as exc:
        report("Rapport mensuel : section Sprints", exc)
        sprints = []

    return {
        "mois": start, "mois_precedent": prev_start, "anomalies": current, "anomalies_precedent": previous,
        "ouvertes_en_depassement": overdue, "objectifs_configures": bool(targets), "sprints": sprints,
    }
