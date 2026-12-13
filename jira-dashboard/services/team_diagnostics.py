"""
services/team_diagnostics.py
=============================
Diagnostic des alias d'équipe (`team_aliases`, config/workflow.yaml).

Un alias qui ne correspond à aucun nom réellement renvoyé par Jira n'a
AUCUN effet et ne produit AUCUNE erreur : l'équipe reste fragmentée en
plusieurs lignes, sans que rien n'explique pourquoi. Ce module compare ce
qui est déclaré dans le fichier avec les noms d'équipe RÉELLEMENT présents
dans les tickets chargés (colonne interne "_equipe_brute", valeur avant
application des alias — voir services/metrics.py), pour dire explicitement
quel alias a trouvé des tickets, lequel n'en trouve aucun, et proposer le
nom le plus proche en cas de faute de frappe probable.
"""

from __future__ import annotations

import difflib
from typing import Any, Dict, List, Tuple

import pandas as pd

from services.metrics import (
    build_team_alias_lookup,
    normalize_team_key,
    resolve_team_name,
    split_multivalue,
)

DIAGNOSTIC_COLUMNS = [
    "Nom actuel", "Ancien nom déclaré", "Tickets (ancien nom)", "Tickets (nom actuel)", "Diagnostic",
]
WARNING_PREFIX = "⚠️"


def _count_raw_team_names(df: pd.DataFrame) -> Tuple[Dict[str, int], Dict[str, str]]:
    """
    ({clé_normalisée: nb de tickets}, {clé_normalisée: orthographe vue dans
    Jira}) sur la colonne interne "_equipe_brute". Un ticket compte une
    seule fois par nom, même s'il est multi-équipes.
    """
    counts: Dict[str, int] = {}
    spelling: Dict[str, str] = {}
    if df.empty or "_equipe_brute" not in df.columns:
        return counts, spelling
    for raw in df["_equipe_brute"].dropna():
        seen = set()
        for name in split_multivalue(raw):
            key = normalize_team_key(name)
            if key in seen:
                continue
            seen.add(key)
            counts[key] = counts.get(key, 0) + 1
            spelling.setdefault(key, name)
    return counts, spelling


def list_team_names(df: pd.DataFrame, config: Dict[str, Any]) -> pd.DataFrame:
    """
    Tous les noms d'équipe renvoyés par Jira, avec leur nombre de tickets
    et le nom sous lequel ils sont regroupés APRÈS alias — utile pour
    recopier l'orthographe exacte dans team_aliases.
    """
    counts, spelling = _count_raw_team_names(df)
    lookup = build_team_alias_lookup(config.get("team_aliases"))
    rows = [
        {
            "Nom dans Jira": spelling[key],
            "Nb tickets": n,
            "Regroupé sous": resolve_team_name(spelling[key], lookup),
        }
        for key, n in counts.items()
    ]
    if not rows:
        return pd.DataFrame(columns=["Nom dans Jira", "Nb tickets", "Regroupé sous"])
    return pd.DataFrame(rows).sort_values("Nb tickets", ascending=False, kind="stable").reset_index(drop=True)


def diagnose_team_aliases(df: pd.DataFrame, config: Dict[str, Any]) -> pd.DataFrame:
    """Une ligne par (nom actuel, ancien nom) déclaré — voir DIAGNOSTIC_COLUMNS."""
    aliases = config.get("team_aliases") or {}
    counts, spelling = _count_raw_team_names(df)

    declared = set()
    for canonical, old_names in aliases.items():
        declared.add(normalize_team_key(canonical))
        for old in ([old_names] if isinstance(old_names, str) else (old_names or [])):
            declared.add(normalize_team_key(old))
    # Suggestions : seulement parmi les noms Jira qui ne sont pas déjà déclarés
    suggestion_pool: List[str] = [k for k in counts if k not in declared]

    rows = []
    for canonical, old_names in aliases.items():
        names = [old_names] if isinstance(old_names, str) else list(old_names or [])
        current_count = counts.get(normalize_team_key(canonical), 0)
        if not names:
            rows.append(_row(canonical, "—", 0, current_count, f"{WARNING_PREFIX} Aucun ancien nom déclaré pour cette équipe"))
            continue
        for old in names:
            old_key = normalize_team_key(old)
            old_count = counts.get(old_key, 0)
            if old_key == normalize_team_key(canonical):
                diag = f"{WARNING_PREFIX} Identique au nom actuel : cet alias ne sert à rien"
            elif old_count > 0:
                diag = f"✅ Appliqué à {old_count} ticket(s)"
            else:
                diag = f"{WARNING_PREFIX} Aucun ticket ne porte ce nom dans Jira"
                close = difflib.get_close_matches(old_key, suggestion_pool, n=1, cutoff=0.6)
                if close:
                    diag += f" — vouliez-vous dire « {spelling[close[0]]} » ?"
                elif current_count == 0:
                    diag += " (le nom actuel n'apparaît pas non plus)"
            rows.append(_row(canonical, old, old_count, current_count, diag))

    if not rows:
        return pd.DataFrame(columns=DIAGNOSTIC_COLUMNS)
    return pd.DataFrame(rows, columns=DIAGNOSTIC_COLUMNS)


def _row(canonical: Any, old: Any, old_count: int, current_count: int, diagnostic: str) -> Dict[str, Any]:
    return {
        "Nom actuel": canonical,
        "Ancien nom déclaré": old,
        "Tickets (ancien nom)": old_count,
        "Tickets (nom actuel)": current_count,
        "Diagnostic": diagnostic,
    }


def unmatched_aliases(diagnostic: pd.DataFrame) -> pd.DataFrame:
    """Lignes du diagnostic qui signalent un problème."""
    if diagnostic.empty:
        return diagnostic
    return diagnostic[diagnostic["Diagnostic"].str.startswith(WARNING_PREFIX)]
