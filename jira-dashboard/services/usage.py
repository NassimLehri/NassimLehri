"""
services/usage.py
=================
Compteur LOCAL des pages consultées, pour savoir quelles pages servent vraiment
(et lesquelles simplifier ou mettre au second plan).

Rien n'est envoyé à l'extérieur : un simple fichier JSON dans le dossier des
données utilisateur, {page: {"vues": n, "derniere_vue": "AAAA-MM-JJ HH:MM"}}.
Une « vue » = l'arrivée sur une page (pas chaque clic ou filtre à l'intérieur).
"""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Optional

import pandas as pd

from services.errors import report
from services.paths import history_path

USAGE_FILE = "usage_stats.json"


def usage_path() -> Path:
    return history_path(USAGE_FILE)


def load_usage(path: Optional[Path] = None) -> Dict[str, Dict[str, Any]]:
    path = path or usage_path()
    if not path.exists():
        return {}
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, dict) else {}
    except Exception as exc:
        report("Lecture du compteur de pages", exc)
        return {}


def record_page_view(page: str, path: Optional[Path] = None, now: Optional[datetime] = None) -> None:
    """Compte une vue ; ne bloque jamais l'application (erreur journalisée seulement)."""
    path = path or usage_path()
    try:
        data = load_usage(path)
        entry = data.setdefault(page, {"vues": 0, "derniere_vue": None})
        entry["vues"] = int(entry.get("vues") or 0) + 1
        entry["derniere_vue"] = (now or datetime.now()).strftime("%Y-%m-%d %H:%M")
        data.setdefault("_depuis", {"vues": 0, "derniere_vue": entry["derniere_vue"]})
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(".tmp")
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        tmp.replace(path)
    except Exception as exc:
        report("Compteur de pages", exc)


def usage_table(path: Optional[Path] = None) -> pd.DataFrame:
    data = {k: v for k, v in load_usage(path).items() if not k.startswith("_")}
    table = pd.DataFrame(
        [{"Page": page, "Vues": int(v.get("vues") or 0), "Dernière vue": v.get("derniere_vue")}
         for page, v in data.items()],
        columns=["Page", "Vues", "Dernière vue"],
    )
    return table.sort_values("Vues", ascending=False).reset_index(drop=True)


def counting_since(path: Optional[Path] = None) -> Optional[str]:
    return (load_usage(path).get("_depuis") or {}).get("derniere_vue")


def reset_usage(path: Optional[Path] = None) -> None:
    path = path or usage_path()
    path.unlink(missing_ok=True)
