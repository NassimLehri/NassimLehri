"""Version de l'application, lue en première ligne de VERSION.txt (« AAAA-MM-JJ - vNNN (résumé) »)."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Tuple

_VERSION_FILE = Path(__file__).resolve().parent.parent / "VERSION.txt"


def read_version(path: Path = _VERSION_FILE) -> Tuple[str, str]:
    """Retourne (version, date), ex. ("v106", "2026-10-13"), ou ("inconnue", "") si illisible."""
    try:
        with open(path, "r", encoding="utf-8") as f:
            first = f.readline().strip()
    except OSError:
        return "inconnue", ""
    match = re.match(r"^(\d{4}-\d{2}-\d{2})\s*-\s*(v[\w.]+)", first)
    if not match:
        return "inconnue", ""
    return match.group(2), match.group(1)
