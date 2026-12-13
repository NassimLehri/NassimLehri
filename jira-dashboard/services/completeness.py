"""
services/completeness.py
========================
Complétude des données Jira : part des tickets où un champ utile aux calculs
est renseigné, par projet. Un champ vide ne fait pas d'erreur : il sort le
ticket de certains indicateurs sans prévenir (célérité sans story points,
délais d'anomalies sans priorité, backlog par environnement « Non renseigné »...).
"""

from __future__ import annotations

from typing import Any, Dict, List

import pandas as pd

# (colonne, groupes de types concernés, indicateurs touchés si vide)
CHECKS = [
    ("Sprint", ("feature", "task"), "Sprint, vélocité, célérité, objectifs de sprint"),
    ("Story Points", ("feature",), "Vélocité et célérité en points, prévisions, dates estimées des versions"),
    ("Priorité", None, "Délais et objectifs par priorité, classes de service"),
    ("Assigné", ("feature", "task", "anomaly"), "Filtres par assigné"),
    ("Epic", ("feature", "task"), "Pages Epics et Roadmap"),
    ("Version", ("feature", "anomaly"), "Page Versions, anomalies corrigées par version"),
    ("Environnement", ("anomaly",), "Backlog par environnement, résolution des anomalies (≈ MTTR)"),
    ("Sévérité", ("anomaly",), "Graphiques par sévérité"),
]
GROUP_LABELS = {"feature": "US / Epics", "task": "Tâches", "anomaly": "Anomalies"}


def _filled(series: pd.Series) -> pd.Series:
    text = series.astype("string").str.strip()
    return series.notna() & text.ne("") & text.ne("Non renseigné")


def completeness_table(df: pd.DataFrame) -> pd.DataFrame:
    """Une ligne par (projet, champ) : tickets concernés, renseignés, % renseigné, impact."""
    rows: List[Dict[str, Any]] = []
    if df.empty:
        return pd.DataFrame(columns=["Projet", "Champ", "Tickets concernés", "Renseignés", "% renseigné",
                                     "Concerne", "Indicateurs touchés si vide"])
    base = df[~df["Est sous-tâche"].fillna(False).astype(bool)] if "Est sous-tâche" in df.columns else df
    projects = sorted(base["Projet"].dropna().unique()) if "Projet" in base.columns else []
    scopes = [("Tous", base)] + [(p, base[base["Projet"] == p]) for p in projects] if len(projects) > 1 \
        else [(projects[0] if projects else "Tous", base)]
    for projet, part in scopes:
        for column, groups, impact in CHECKS:
            if column not in part.columns:
                continue
            target = part if groups is None or "Type Groupe" not in part.columns \
                else part[part["Type Groupe"].isin(groups)]
            if target.empty:
                continue
            filled = int(_filled(target[column]).sum())
            rows.append({
                "Projet": projet,
                "Champ": column,
                "Tickets concernés": len(target),
                "Renseignés": filled,
                "% renseigné": round(100 * filled / len(target), 1),
                "Concerne": "Tous" if groups is None else ", ".join(GROUP_LABELS.get(g, g) for g in groups),
                "Indicateurs touchés si vide": impact,
            })
    return pd.DataFrame(rows)


def missing_tickets(df: pd.DataFrame, column: str, projet: str = "Tous") -> pd.DataFrame:
    """Tickets concernés par un contrôle dont le champ est vide (pour les corriger dans Jira)."""
    groups = next((g for c, g, _ in CHECKS if c == column), None)
    part = df if projet == "Tous" else df[df["Projet"] == projet]
    if "Est sous-tâche" in part.columns:
        part = part[~part["Est sous-tâche"].fillna(False).astype(bool)]
    if groups is not None and "Type Groupe" in part.columns:
        part = part[part["Type Groupe"].isin(groups)]
    cols = [c for c in ("Ticket", "Projet", "Type", "Statut", "Résumé") if c in part.columns]
    return part.loc[~_filled(part[column]), cols].reset_index(drop=True)
