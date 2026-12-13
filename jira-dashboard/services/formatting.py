"""
services/formatting.py
======================
Mise en forme des valeurs affichées (cartes d'indicateurs, légendes).
"""

from __future__ import annotations

import math
from typing import Any


def is_missing(value: Any) -> bool:
    """None, NaN, NaT ou valeur non numérique : rien à afficher."""
    if value is None:
        return True
    try:
        return math.isnan(float(value))
    except (TypeError, ValueError):
        return True


def fmt_days(value: Any, digits: int = 1, missing: str = "—") -> str:
    """« 6.1 j », ou « — » si la valeur manque (auparavant « nan j » ; 0 j reste affiché)."""
    return missing if is_missing(value) else f"{float(value):.{digits}f} j"
