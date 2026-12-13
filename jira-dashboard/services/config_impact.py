"""
services/config_impact.py
==========================
Aperçu « avant / après » d'un changement de config/workflow.yaml.

Quand workflow.yaml est modifié, les tickets sont recalculés (voir
services/config_sync.py). Ce module compare les principaux indicateurs
AVANT et APRÈS, pour voir tout de suite l'effet réel du changement (par
exemple : « 40 anomalies passent de fermées à ouvertes ») au lieu de le
découvrir plus tard sur un graphique.
"""

from __future__ import annotations

from typing import Any, Dict, List

import pandas as pd


_PHASES = [
    "Analyse (j)",
    "Développement (j)",
    "Revue Tech (j)",
    "Tests (j)",
    "Lead Time (j)",
    "Lead Time jusqu'à clôture (j)",
    "Cycle Time (j)",
    "Flow Time (j)",
]


def _status_sets(config: Dict[str, Any]) -> Dict[str, set]:
    return {
        "closed": set(config.get("closing_statuses") or []),
        "cancelled": set(config.get("cancelled_statuses") or []),
        "backlog": set(config.get("backlog_statuses") or []),
    }


def classify_tickets(df: pd.DataFrame, config: Dict[str, Any]) -> pd.Series:
    """Classe chaque ticket : « terminé », « annulé », « backlog » ou « en cours »."""
    sets = _status_sets(config)
    status = df["Statut"]
    out = pd.Series("en cours", index=df.index, dtype="object")
    out[status.isin(sets["backlog"])] = "backlog"
    out[status.isin(sets["cancelled"])] = "annulé"
    out[status.isin(sets["closed"])] = "terminé"
    return out


def summarize_kpis(df: pd.DataFrame, config: Dict[str, Any]) -> Dict[str, Any]:
    """Indicateurs clés (valeurs simples) d'un DataFrame de tickets."""
    if df is None or df.empty:
        return {}
    classes = classify_tickets(df, config)
    summary: Dict[str, Any] = {
        "Tickets": int(len(df)),
        "Terminés": int((classes == "terminé").sum()),
        "Annulés": int((classes == "annulé").sum()),
        "Backlog": int((classes == "backlog").sum()),
        "En cours": int((classes == "en cours").sum()),
        "Terminés avec date de fermeture": int(
            ((classes == "terminé") & df["Date fermeture"].notna()).sum()
        ) if "Date fermeture" in df.columns else 0,
    }
    done = df[classes == "terminé"]
    for col in _PHASES:
        if col in df.columns:
            values = done[col].dropna()
            summary[f"{col} — médiane"] = round(float(values.median()), 2) if len(values) else None
            summary[f"{col} — renseigné"] = int(len(values))
    return summary


def compare_summaries(before: Dict[str, Any], after: Dict[str, Any]) -> pd.DataFrame:
    """Tableau Indicateur / Avant / Après / Écart (uniquement les lignes qui changent)."""
    rows: List[Dict[str, Any]] = []
    for key in after.keys() | before.keys():
        b, a = before.get(key), after.get(key)
        if b == a:
            continue
        ecart = None
        if isinstance(a, (int, float)) and isinstance(b, (int, float)):
            ecart = round(a - b, 2)
        rows.append({"Indicateur": key, "Avant": b, "Après": a, "Écart": ecart})
    order = list(after.keys()) + [k for k in before.keys() if k not in after]
    rows.sort(key=lambda r: order.index(r["Indicateur"]))
    return pd.DataFrame(rows, columns=["Indicateur", "Avant", "Après", "Écart"])


def compare_class_changes(
    before_df: pd.DataFrame,
    before_config: Dict[str, Any],
    after_df: pd.DataFrame,
    after_config: Dict[str, Any],
) -> pd.DataFrame:
    """Tickets dont la CLASSE change (ex. terminé -> en cours), regroupés par projet et par transition."""
    if before_df is None or after_df is None or before_df.empty or after_df.empty:
        return pd.DataFrame(columns=["Projet", "Type", "De", "Vers", "Tickets", "Exemples"])
    b = pd.Series(classify_tickets(before_df, before_config).values, index=before_df["Ticket"].values)
    a = pd.Series(classify_tickets(after_df, after_config).values, index=after_df["Ticket"].values)
    common = b.index.intersection(a.index)
    changed = [k for k in common if b[k] != a[k]]
    if not changed:
        return pd.DataFrame(columns=["Projet", "Type", "De", "Vers", "Tickets", "Exemples"])
    meta = after_df.set_index("Ticket")[["Projet", "Type"]]
    rows = pd.DataFrame(
        {
            "Ticket": changed,
            "Projet": meta.loc[changed, "Projet"].values,
            "Type": meta.loc[changed, "Type"].values,
            "De": [b[k] for k in changed],
            "Vers": [a[k] for k in changed],
        }
    )
    grouped = (
        rows.groupby(["Projet", "Type", "De", "Vers"])["Ticket"]
        .agg(Tickets="count", Exemples=lambda s: ", ".join(list(s)[:3]))
        .reset_index()
        .sort_values("Tickets", ascending=False)
    )
    return grouped.reset_index(drop=True)


def build_change_report(
    before_df: pd.DataFrame,
    before_config: Dict[str, Any],
    after_df: pd.DataFrame,
    after_config: Dict[str, Any],
) -> Dict[str, Any]:
    """Rapport complet : écarts d'indicateurs + tickets qui changent de classe."""
    kpis = compare_summaries(summarize_kpis(before_df, before_config), summarize_kpis(after_df, after_config))
    classes = compare_class_changes(before_df, before_config, after_df, after_config)
    return {"kpis": kpis, "classes": classes, "has_changes": bool(len(kpis) or len(classes))}
