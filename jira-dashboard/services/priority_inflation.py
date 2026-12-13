"""
services/priority_inflation.py
==============================
Inflation des priorités (idée des rapports Lean et anomalies) : quand tout devient prioritaire, la priorité ne
trie plus rien. Deux lectures, par période de CRÉATION :
- part des tickets créés en priorité haute (priorité à la création : valeur avant le premier changement de
  priorité de l'historique Jira, sinon la priorité actuelle) ;
- part des tickets rehaussés ensuite (priorité actuelle plus haute que celle de la création).
Les niveaux sont reconnus d'après les libellés Jira usuels, en anglais et en français ; la part haute est
calculée sur les priorités reconnues (un libellé inconnu est écarté, sa part est donnée à côté).
"""

from __future__ import annotations

import unicodedata
from typing import Any, Dict, List, Optional, Tuple

import pandas as pd

from services.periods import period_of_date

# Rang : 0 = le plus urgent. « Haute » = rang 0 ou 1.
_LEVELS = {
    0: ("highest", "blocker", "bloquant", "bloquante", "critical", "critique", "tres haute", "urgent", "urgente",
        "p1", "showstopper"),
    1: ("high", "haute", "major", "majeur", "majeure", "elevee", "important", "importante", "p2"),
    2: ("medium", "moyenne", "moyen", "normal", "normale", "p3"),
    3: ("low", "basse", "bas", "minor", "mineur", "mineure", "faible", "p4"),
    4: ("lowest", "trivial", "triviale", "tres basse", "p5"),
}
_RANK = {name: rank for rank, names in _LEVELS.items() for name in names}
HIGH_RANK = 1
_NEGATIONS = {"non", "not", "pas", "no", "sans"}


def _blank(value: Any) -> bool:
    try:
        return value is None or bool(pd.isna(value)) or str(value).strip() == ""
    except (TypeError, ValueError):
        return False


def _norm(value: Any) -> str:
    text = unicodedata.normalize("NFKD", str(value or ""))
    return " ".join("".join(c for c in text if unicodedata.category(c) != "Mn").casefold().split())


def priority_rank(value: Any) -> Optional[int]:
    """Rang d'une priorité (0 = la plus urgente), None si le libellé n'est pas reconnu."""
    key = _norm(value)
    if key in _RANK:
        return _RANK[key]
    words = "".join(c if c.isalnum() else " " for c in key).split()   # « 1 - Bloquant », « Haute (P2) »...
    if any(w in _NEGATIONS for w in words):   # « Non urgent », « Not critical » : niveau inconnu
        return None
    for size in (2, 1):   # « très haute » avant « haute »
        for i in range(len(words) - size + 1):
            phrase = " ".join(words[i:i + size])
            if phrase in _RANK:
                return _RANK[phrase]
    return None


def initial_priority(current: Any, changes: Optional[List[Dict[str, Any]]]) -> Any:
    """Priorité à la création : celle d'avant le premier changement daté, sinon la priorité actuelle."""
    for change in sorted((c for c in changes or [] if c.get("timestamp") is not None), key=lambda c: c["timestamp"]):
        return current if _blank(change.get("from")) else change.get("from")
    return current


def priority_inflation(df: pd.DataFrame, freq: str = "ME") -> Tuple[pd.DataFrame, pd.DataFrame]:
    """(par période : tickets créés, part haute à la création, part rehaussée ensuite ;
        par période et priorité à la création : nombre de tickets)."""
    summary_cols = ["Période", "Tickets créés", "Priorité haute à la création (%)", "Rehaussés ensuite (%)",
                    "Priorités reconnues (%)"]
    mix_cols = ["Période", "Priorité à la création", "Tickets"]
    if df is None or df.empty or "Date création" not in df.columns or "Priorité" not in df.columns:
        return pd.DataFrame(columns=summary_cols), pd.DataFrame(columns=mix_cols)
    created = pd.to_datetime(df["Date création"], errors="coerce")
    if getattr(created.dt, "tz", None) is not None:
        created = created.dt.tz_localize(None)
    changes = df["_priority_changes"] if "_priority_changes" in df.columns else pd.Series([None] * len(df), index=df.index)
    first = [initial_priority(cur, ch) for cur, ch in zip(df["Priorité"], changes)]
    rank_first = pd.Series([priority_rank(p) for p in first], index=df.index, dtype="float")
    rank_now = pd.Series([priority_rank(p) for p in df["Priorité"]], index=df.index, dtype="float")
    data = pd.DataFrame({
        "Période": created, "Priorité à la création": ["Non renseignée" if _blank(p) else str(p) for p in first],
        "haute": rank_first <= HIGH_RANK, "connue": rank_first.notna(),
        "rehausse": rank_now < rank_first, "comparable": rank_first.notna() & rank_now.notna(),
    })[created.notna()]
    if data.empty:
        return pd.DataFrame(columns=summary_cols), pd.DataFrame(columns=mix_cols)
    data["Période"] = period_of_date(data["Période"], freq)
    grouped = data.groupby("Période")
    summary = pd.DataFrame({
        "Tickets créés": grouped.size(),
        "Priorité haute à la création (%)": (100 * grouped["haute"].sum() / grouped["connue"].sum().where(lambda s: s > 0)).round(1),
        "Rehaussés ensuite (%)": (100 * grouped["rehausse"].sum() / grouped["comparable"].sum().where(lambda s: s > 0)).round(1),
        "Priorités reconnues (%)": (100 * grouped["connue"].mean()).round(1),
    }).reset_index()
    mix = data.groupby(["Période", "Priorité à la création"]).size().reset_index(name="Tickets")
    order = sorted(mix["Priorité à la création"].unique(), key=lambda p: (priority_rank(p) is None, priority_rank(p) or 0, str(p)))
    mix["Priorité à la création"] = pd.Categorical(mix["Priorité à la création"], categories=order, ordered=True)
    return summary[summary_cols], mix.sort_values(["Période", "Priorité à la création"]).reset_index(drop=True)
