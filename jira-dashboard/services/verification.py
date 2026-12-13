"""
services/verification.py
========================
Aide à la vérification des calculs sur Jira (page Administration).

Comparer des moyennes à un export ne dit pas OÙ un calcul se trompe. Ici on
tire quelques tickets au hasard et on affiche, pour chacun, les dates retenues
par l'application (début de dev, fin de dev, revue, tests, fermeture...), les
durées qui en découlent et l'historique des statuts tel qu'il a été lu. Il
suffit d'ouvrir le ticket dans Jira (onglet Historique) pour contrôler, ticket
par ticket, que les bonnes dates ont été prises.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional

import pandas as pd

from services.jira_fields import local_timezone

DATE_COLUMNS = [
    "Date création",
    "Date début dev retenue",
    "Date fin dev",
    "Date livraison",
    "Date test",
    "Date approbation",
    "Date fermeture",
]
DURATION_COLUMNS = [
    "Lead Time (j)",
    "Cycle Time (j)",
    "Analyse (j)",
    "Développement (j)",
    "Revue Tech (j)",
    "Tests (j)",
    "Attente Info (j)",
]


def sample_tickets(
    df: pd.DataFrame,
    n: int = 10,
    seed: int = 0,
    types: Optional[List[str]] = None,
    projets: Optional[List[str]] = None,
    only_closed: bool = True,
) -> pd.DataFrame:
    """Tirage aléatoire reproductible (même graine = mêmes tickets)."""
    pool = df
    if types:
        pool = pool[pool["Type"].isin(types)]
    if projets and "Projet" in pool.columns:
        pool = pool[pool["Projet"].isin(projets)]
    if only_closed and "Date fermeture" in pool.columns:
        pool = pool[pool["Date fermeture"].notna()]
    if pool.empty:
        return pool
    return pool.sample(n=min(n, len(pool)), random_state=seed).sort_values("Ticket")


def jira_link(jira_url: str, key: str) -> str:
    return f"{jira_url.rstrip('/')}/browse/{key}"


def _fmt_date(value: Any) -> Optional[pd.Timestamp]:
    """Date à l'heure locale (sans fuseau), comme dans l'historique Jira. Avec la clé « timezone », les
    dates sont déjà dans ce fuseau ; sinon elles sont en UTC et on les convertit à l'heure de l'ordinateur.
    Renvoie une vraie date (tri chronologique dans les tableaux ; affichage JJ/MM/AAAA HH:MM par l'appelant)."""
    if value is None or pd.isna(value):
        return None
    ts = pd.Timestamp(value)
    if local_timezone() is not None:
        return ts.tz_localize(None) if ts.tzinfo is not None else ts
    ts = ts.tz_localize("UTC") if ts.tzinfo is None else ts
    return pd.Timestamp(ts.to_pydatetime().astimezone()).tz_localize(None)


def verification_table(sample: pd.DataFrame, jira_url: str = "") -> pd.DataFrame:
    """Une ligne par ticket : lien Jira, dates retenues (texte lisible) et durées."""
    columns = ["Ticket", "Lien Jira", "Type", "Statut"] + DATE_COLUMNS + DURATION_COLUMNS
    if sample.empty:
        return pd.DataFrame(columns=columns)
    out = pd.DataFrame({
        "Ticket": sample["Ticket"],
        "Lien Jira": [jira_link(jira_url, k) if jira_url else None for k in sample["Ticket"]],
        "Type": sample.get("Type"),
        "Statut": sample.get("Statut"),
    })
    for col in DATE_COLUMNS:
        out[col] = pd.to_datetime(pd.Series([_fmt_date(v) for v in sample[col]], index=sample.index)) \
            if col in sample.columns else pd.NaT
    for col in DURATION_COLUMNS:
        out[col] = pd.to_numeric(sample[col], errors="coerce").round(2) if col in sample.columns else None
    return out.reset_index(drop=True)


def status_history(ticket_row: pd.Series) -> pd.DataFrame:
    """Transitions de statut LUES par l'application (après renommage par projet)."""
    rows: List[Dict[str, Any]] = []
    for t in ticket_row.get("_transitions") or []:
        rows.append({
            "Date": _fmt_date(t.get("timestamp") or t.get("date") or t.get("created")),
            "De": t.get("from_status"),
            "Vers": t.get("to_status"),
        })
    out = pd.DataFrame(rows, columns=["Date", "De", "Vers"])
    out["Date"] = pd.to_datetime(out["Date"])
    return out
