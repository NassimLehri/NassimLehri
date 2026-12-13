"""
services/saved_filters.py
=========================
Filtres enregistrés de la barre latérale (ex. « Anomalies urgentes Recette ») : un nom -> les valeurs
des filtres. Fichier saved_filters.json à côté des autres historiques (dossier des données, voir services/paths.py).
"""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path
from typing import Any, Dict, Optional

from services.errors import report
from services.paths import history_path

SAVED_FILTERS_FILE = "saved_filters.json"


def saved_filters_path() -> Path:
    return history_path(SAVED_FILTERS_FILE)


def _to_json(value: Any) -> Any:
    if isinstance(value, date):
        return {"date": value.isoformat()}
    if isinstance(value, (list, tuple)):
        return [_to_json(v) for v in value]
    return value


def _from_json(value: Any) -> Any:
    if isinstance(value, dict) and set(value) == {"date"}:
        return date.fromisoformat(value["date"])
    if isinstance(value, list):
        return [_from_json(v) for v in value]
    return value


def load_saved_filters(path: Optional[Path] = None) -> Dict[str, Dict[str, Any]]:
    """{nom: {clé de filtre: valeur}} ; vide si absent ou illisible (jamais bloquant)."""
    path = path or saved_filters_path()
    if not path.exists():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        report("Lecture des filtres enregistrés", exc)
        return {}
    if not isinstance(data, dict):
        return {}
    return {str(name): {k: _from_json(v) for k, v in values.items()}
            for name, values in data.items() if isinstance(values, dict)}


def _write(data: Dict[str, Dict[str, Any]], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    serial = {name: {k: _to_json(v) for k, v in values.items()} for name, values in data.items()}
    path.write_text(json.dumps(serial, ensure_ascii=False, indent=2), encoding="utf-8")


def save_filter(name: str, values: Dict[str, Any], path: Optional[Path] = None) -> None:
    """Enregistre (ou remplace) un jeu de filtres sous ce nom."""
    path = path or saved_filters_path()
    data = load_saved_filters(path)
    data[name.strip()] = dict(values)
    _write(data, path)


def delete_filter(name: str, path: Optional[Path] = None) -> None:
    path = path or saved_filters_path()
    data = load_saved_filters(path)
    if data.pop(name, None) is not None:
        _write(data, path)
