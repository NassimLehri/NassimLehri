"""
services/status_diagnostics.py
================================
Détection des statuts qui ressemblent à des statuts FINAUX sans être classés
comme tels dans config/workflow.yaml.

Contexte : l'app décide qu'un ticket est « fermé » avec closing_statuses (liste
EXACTE de libellés). Un statut final oublié dans cette liste ne produit aucune
erreur : ses tickets sont simplement comptés comme OUVERTS (âge énorme dans
Aging WIP) et exclus des statistiques « tickets fermés » — sans que rien
n'explique pourquoi. Constaté sur un export réel : avec la liste par défaut,
50 % des tickets datés de fermeture avaient un statut hors de la liste
(Fermée, En production, Rejetée, Mise en production...).

Détection DONNÉES-D'ABORD (pas de liste de libellés devinés) : un statut dont
au moins `min_share` des tickets ont une date de fermeture (transition vers un
statut de fermeture, ou date de résolution Jira) est très probablement final.
"""

from __future__ import annotations

from typing import Any, Dict, Set

import pandas as pd

from services.metrics import normalize_team_key

COLUMNS = ["Statut", "Tickets", "Avec date de fermeture", "Part (%)"]


def find_unclassified_final_statuses(
    df: pd.DataFrame,
    config: Dict[str, Any],
    min_share: float = 0.9,
    min_tickets: int = 5,
) -> pd.DataFrame:
    """
    Statuts présents dans `df` dont >= `min_share` des tickets ont une date de
    fermeture, avec au moins `min_tickets` tickets, qui ne figurent NI dans
    closing_statuses NI dans cancelled_statuses (comparaison exacte, comme
    dans les calculs de l'app). Triés par nombre de tickets décroissant.
    """
    if df.empty or "Statut" not in df.columns or "Date fermeture" not in df.columns:
        return pd.DataFrame(columns=COLUMNS)

    known = set(config.get("closing_statuses", []) or []) | set(config.get("cancelled_statuses", []) or [])
    grouped = df.groupby("Statut").agg(
        Tickets=("Statut", "size"),
        **{"Avec date de fermeture": ("Date fermeture", lambda s: int(s.notna().sum()))},
    )
    grouped["Part (%)"] = (grouped["Avec date de fermeture"] / grouped["Tickets"] * 100).round(0)
    result = grouped[
        (~grouped.index.isin(known))
        & (grouped["Tickets"] >= min_tickets)
        & (grouped["Avec date de fermeture"] / grouped["Tickets"] >= min_share)
    ]
    return result.sort_values("Tickets", ascending=False).reset_index()[COLUMNS]


def config_cited_statuses(config: Dict[str, Any]) -> Set[str]:
    """Tous les libellés de statut cités QUELQUE PART dans la configuration."""
    cited: Set[str] = set()
    for key in ("closing_statuses", "cancelled_statuses", "deployment_statuses", "backlog_statuses", "active_statuses", "final_closing_statuses", "suspended_statuses",
                "special_statuses", "workflow_order"):
        cited |= set(config.get(key) or [])
    cited |= set((config.get("status_mapping") or {}).values())
    for values in (config.get("status_aliases") or {}).values():
        cited |= set(values or [])
    for values in (config.get("board_columns") or {}).values():
        cited |= set([values] if isinstance(values, str) else (values or []))
    for key in ("dev_start_status", "dev_end_status", "test_start_status", "test_end_status"):
        value = config.get(key)
        if isinstance(value, dict):
            for values in value.values():
                cited |= set(values or [])
        elif isinstance(value, list):
            cited |= set(value)
    for rollback in config.get("rollback_transitions") or []:
        cited |= {rollback.get("from"), rollback.get("to")}
    return {c for c in cited if c}


def find_uncited_statuses(df: pd.DataFrame, config: Dict[str, Any]) -> pd.DataFrame:
    """
    Statuts présents dans les tickets mais cités NULLE PART dans la configuration
    (comparaison tolérante casse/accents : un libellé mal orthographié dans une
    liste précise est déjà signalé par find_unclassified_final_statuses).
    """
    columns = ["Projet", "Statut", "Tickets", "Dont avec date de fermeture"]
    if df.empty or "Statut" not in df.columns:
        return pd.DataFrame(columns=columns)
    cited = {normalize_team_key(c) for c in config_cited_statuses(config)}
    work = df[~df["Statut"].map(lambda s: normalize_team_key(s) in cited)]
    if work.empty:
        return pd.DataFrame(columns=columns)
    grouped = work.groupby(["Projet", "Statut"], dropna=False).agg(
        Tickets=("Statut", "size"),
        **{"Dont avec date de fermeture": ("Date fermeture", lambda x: int(x.notna().sum()))},
    )
    return grouped.sort_values("Tickets", ascending=False).reset_index()[columns]


def compute_project_coverage(df: pd.DataFrame, config: Dict[str, Any]) -> pd.DataFrame:
    """
    Pour chaque projet : à quel point la configuration COMMUNE convient-elle à ses
    tickets ? Les pourcentages sont calculés sur les tickets TERMINÉS (statut dans
    closing_statuses). Un projet mal couvert (dates de fermeture ou durées de
    phase vides, statuts finaux non classés, statuts cités nulle part) se lit
    immédiatement — c'est ce tableau qui dit si la fusion des workflows tient.
    """
    columns = [
        "Projet", "Tickets", "Terminés", "Terminés avec date de fermeture (%)",
        "Cycle Time renseigné (% des terminés)", "Développement renseigné (% des terminés)",
        "Tests renseignés (% des terminés)", "Tickets en statuts finaux non classés",
        "Tickets en statuts cités nulle part",
    ]
    if df.empty or "Projet" not in df.columns or "Statut" not in df.columns:
        return pd.DataFrame(columns=columns)
    closing = set(config.get("closing_statuses") or [])
    cited = {normalize_team_key(c) for c in config_cited_statuses(config)}
    rows = []
    for projet, group in df.groupby("Projet", dropna=False):
        done = group[group["Statut"].isin(closing)]

        def pct(col: str):
            if len(done) == 0 or col not in done.columns:
                return None
            return round(float(done[col].notna().mean()) * 100, 0)

        rows.append(
            {
                "Projet": projet,
                "Tickets": len(group),
                "Terminés": len(done),
                "Terminés avec date de fermeture (%)": pct("Date fermeture"),
                "Cycle Time renseigné (% des terminés)": pct("Cycle Time (j)"),
                "Développement renseigné (% des terminés)": pct("Développement (j)"),
                "Tests renseignés (% des terminés)": pct("Tests (j)"),
                "Tickets en statuts finaux non classés": int(find_unclassified_final_statuses(group, config)["Tickets"].sum()),
                "Tickets en statuts cités nulle part": int((~group["Statut"].map(lambda s: normalize_team_key(s) in cited)).sum()),
            }
        )
    return pd.DataFrame(rows, columns=columns)


def find_terminated_without_resolution(df: pd.DataFrame, config: Dict[str, Any]) -> pd.DataFrame:
    """
    Tickets dont le statut est « terminé » (closing_statuses) mais SANS date de
    résolution dans Jira : à corriger À LA SOURCE (post-fonction « résolution »
    dans le workflow Jira) — l'app ne peut que contourner (date de fermeture =
    entrée dans un statut déclaré dans status_aliases.ferme), alors que Structure,
    les exports et les rapports Jira, eux, s'appuient sur la résolution.
    """
    columns = ["Projet", "Statut", "Tickets", "Exemples"]
    if df.empty or "_date_resolution" not in df.columns or "Statut" not in df.columns:
        return pd.DataFrame(columns=columns)
    closing = set(config.get("closing_statuses") or [])
    bad = df[df["Statut"].isin(closing) & df["_date_resolution"].isna()]
    if bad.empty:
        return pd.DataFrame(columns=columns)
    grouped = bad.groupby(["Projet", "Statut"], dropna=False).agg(
        Tickets=("Ticket", "size"), Exemples=("Ticket", lambda x: ", ".join(list(x)[:5]))
    )
    return grouped.sort_values("Tickets", ascending=False).reset_index()[columns]
