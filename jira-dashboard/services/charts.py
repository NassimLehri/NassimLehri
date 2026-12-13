"""
services/charts.py
===================
Aides communes d'affichage des graphiques dans le temps :

- `scope_caption` : ligne « Unité · Période » sous un graphique, pour qu'on
  sache toujours CE QUI est compté (tickets ou jours) et SUR QUELLE période.
- `flag_partial_period` : marque visuellement la dernière période quand elle
  n'est pas terminée (barres hachurées, point creux) : un mois ou un
  trimestre en cours paraît sinon « en chute » alors qu'il est incomplet.
"""

from __future__ import annotations

import logging
from typing import Optional

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from services.errors import report

_ONE_PERIOD = {"D": "D", "W": "W", "ME": "M", "M": "M", "QE": "Q", "Q": "Q", "YE": "Y", "Y": "Y"}


def period_end_exclusive(start: pd.Timestamp, freq: str) -> pd.Timestamp:
    """Premier instant APRÈS la période qui commence à `start`."""
    key = str(freq).upper()
    if key == "2QE":
        return (pd.Timestamp(start).to_period("Q") + 2).start_time
    code = _ONE_PERIOD.get(key.split("-")[0])
    if code is None or code == "D":
        return pd.Timestamp(start) + pd.Timedelta(days=1)
    return (pd.Timestamp(start).to_period(code) + 1).start_time


def is_partial_period(start, freq: str, now: Optional[pd.Timestamp] = None) -> bool:
    """Vrai si la période commençant à `start` n'est pas encore terminée."""
    now = pd.Timestamp.now() if now is None else pd.Timestamp(now)
    start = pd.Timestamp(start)
    return start <= now < period_end_exclusive(start, freq)


def partial_period_flags(periods, freq: str, now: Optional[pd.Timestamp] = None) -> list:
    return [bool(is_partial_period(p, freq, now)) for p in pd.to_datetime(pd.Series(list(periods)))]


def flag_partial_period(fig: go.Figure, freq: str, now: Optional[pd.Timestamp] = None) -> bool:
    """
    Hachure les barres et creuse les points de la période en cours, sur toutes
    les traces du graphique. Retourne True si au moins une période partielle
    a été marquée. Sans effet pour une fréquence quotidienne ("D").
    """
    if str(freq).upper() == "D":
        return False
    found = False
    for trace in fig.data:
        x = getattr(trace, "x", None)
        if x is None or len(x) == 0:
            continue
        try:
            flags = partial_period_flags(x, freq, now)
        except Exception as exc:
            report("Détection des périodes partielles d'un graphique", exc, logging.DEBUG)
            continue
        if not any(flags):
            continue
        found = True
        if isinstance(trace, go.Bar):
            trace.marker.pattern = dict(
                shape=["/" if f else "" for f in flags],
                size=6,
                solidity=0.5,
            )
        elif isinstance(trace, go.Scatter) and "markers" in (trace.mode or ""):
            trace.marker.symbol = ["circle-open" if f else "circle" for f in flags]
            trace.marker.size = [10 if f else 6 for f in flags]
    return found


def scope_caption(unit: str, scope: str, partial: bool = False) -> None:
    """Ligne d'information « Unité · Période » sous un graphique."""
    text = f"**Unité :** {unit} · **Période :** {scope}"
    if partial:
        text += " · *Hachuré / point creux = période en cours, incomplète.*"
    st.caption(text)


BOX_PLOT_HELP = (
    "📦 **Comment lire une boîte à moustaches** : la **boîte** contient la moitié centrale des tickets (du "
    "1er quartile au 3e) ; le **trait dans la boîte** est la **médiane** (la moitié des tickets font moins) ; "
    "les **moustaches** s'étendent jusqu'aux valeurs les plus éloignées qui restent « normales » (au plus "
    "1,5 fois la hauteur de la boîte) ; les **points au-delà** sont des tickets atypiques, à examiner. Une boîte "
    "haute = délais très variables, peu prévisibles ; une boîte basse et serrée = délais réguliers. Survolez la "
    "boîte pour lire les valeurs exactes."
)


def box_plot_caption(points_shown: bool = False) -> None:
    """Mode d'emploi affiché sous une boîte à moustaches."""
    st.caption(BOX_PLOT_HELP + (" Les points à côté de chaque boîte sont les tickets un par un (survol : clé et "
                                "résumé)." if points_shown else ""))
