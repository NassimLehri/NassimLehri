"""
services/status_loops.py
========================
Allers-retours d'un ticket sur les statuts, d'après son historique Jira.

- Parcours : suite des statuts traversés, du statut de création au statut actuel (un changement vers le même
  statut est ignoré).
- Aller-retour : RETOUR dans un statut déjà visité (ex. En cours de dev -> En test -> En cours de dev : 1).
  Les statuts de fin (closing_statuses) ne comptent pas : une réouverture puis une nouvelle fermeture compte
  une fois (le retour dans le statut de travail), pas deux.
- Statuts revisités : statuts concernés et nombre de passages (ex. « En cours de dev ×3, En test ×2 »).

Générique : aucun ordre de workflow n'est supposé (à la différence des retours arrière de la VSM, qui
comptent les passages vers une étape PLUS TÔT dans le parcours type).
"""

from __future__ import annotations

from collections import Counter
from typing import Any, Dict, Iterable, List, Optional

import pandas as pd

LOOP_COLUMNS = ["Changements de statut", "Allers-retours", "Statuts revisités"]


def _key(status: Any) -> str:
    return " ".join(str(status or "").split()).casefold()


def status_path(transitions: List[Dict[str, Any]], current: Optional[str] = None) -> List[str]:
    """Statuts successifs (doublons consécutifs fusionnés), statut de création compris."""
    path: List[str] = []
    if transitions:
        first = transitions[0].get("from_status")
        if first:
            path.append(str(first))
    for t in transitions or []:
        to = t.get("to_status")
        if to and (not path or _key(path[-1]) != _key(to)):
            path.append(str(to))
    if not path and current:
        path.append(str(current))
    return path


def status_loops(transitions: List[Dict[str, Any]], closing: Iterable[str] = (), current: Optional[str] = None
                 ) -> Dict[str, Any]:
    """{« Changements de statut », « Allers-retours », « Statuts revisités »} pour un ticket."""
    closing_keys = {_key(s) for s in closing}
    path = status_path(transitions, current)
    visits = Counter()
    names: Dict[str, str] = {}
    for status in path:
        if _key(status) in closing_keys:
            continue
        visits[_key(status)] += 1
        names.setdefault(_key(status), status)
    loops = sum(n - 1 for n in visits.values())
    revisited = sorted(((n, names[k]) for k, n in visits.items() if n > 1), key=lambda x: (-x[0], x[1]))
    return {
        "Changements de statut": max(len(path) - 1, 0),
        "Allers-retours": int(loops),
        "Statuts revisités": ", ".join(f"{name} ×{n}" for n, name in revisited),
    }


def loop_distribution(values) -> Dict[str, int]:
    """Nombre de tickets par nombre d'allers-retours : 0, 1, 2, 3 et plus."""
    out = {"0": 0, "1": 0, "2": 0, "3 et plus": 0}
    for v in values:
        try:
            v = int(v)
        except (TypeError, ValueError):
            continue
        out["3 et plus" if v >= 3 else str(v)] += 1
    return out


def loops_by_period(df: pd.DataFrame, freq: str = "ME") -> pd.DataFrame:
    """Par période de FERMETURE (mois de livraison du rapport Lean) : tickets terminés, part avec au moins un
    aller-retour, allers-retours. Les périodes sans ticket terminé n'apparaissent pas."""
    from services.periods import period_of_date
    cols = ["Période", "Tickets terminés", "Avec aller-retour (%)", "Allers-retours"]
    if df is None or df.empty or not {"Allers-retours", "Date fermeture"} <= set(df.columns):
        return pd.DataFrame(columns=cols)
    done = pd.to_datetime(df["Date fermeture"], errors="coerce")
    if getattr(done.dt, "tz", None) is not None:
        done = done.dt.tz_localize(None)
    loops = pd.to_numeric(df["Allers-retours"], errors="coerce").fillna(0)
    data = pd.DataFrame({"Période": done, "n": loops})[done.notna()]
    if data.empty:
        return pd.DataFrame(columns=cols)
    data["Période"] = period_of_date(data["Période"], freq)
    g = data.groupby("Période")["n"]
    out = pd.DataFrame({"Tickets terminés": g.size(), "Avec aller-retour (%)": (100 * g.apply(lambda s: (s > 0).mean())).round(1),
                        "Allers-retours": g.sum().astype(int)}).reset_index()
    return out[cols]
