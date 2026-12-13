"""
services/field_inspector.py
===========================
Inspection des champs d'UN ticket (page Administration), pour résoudre un écart
entre l'application et une requête / un export Jira (ex. un environnement
« Recette » dans la requête mais « Production » dans le tableau de bord).

Trois questions, dans l'ordre :
1. Quelle est la valeur BRUTE du champ configuré, et quel libellé l'application
   en a-t-elle tiré ? (un champ en cascade « Parent / Enfant » ne garde que le parent)
2. Cette valeur a-t-elle changé dans l'historique du ticket ? (un export daté
   ne reflète pas forcément la valeur actuelle)
3. Le texte recherché se trouve-t-il dans un AUTRE champ ? (le projet utilise
   peut-être un champ différent : environment_field_by_project)
"""

from __future__ import annotations

import json
from typing import Any, Dict, Iterable, Optional

import pandas as pd

from services.workflow_config import _extract_field_labels


def find_issue(issues: Iterable[Dict[str, Any]], key: str) -> Optional[Dict[str, Any]]:
    key = (key or "").strip().upper()
    return next((i for i in issues or [] if str(i.get("key", "")).upper() == key), None)


def _short(value: Any, limit: int = 300) -> str:
    text = json.dumps(value, ensure_ascii=False, default=str)
    return text if len(text) <= limit else text[:limit] + "…"


def environment_fields(config: Dict[str, Any], projet: Optional[str]) -> Dict[str, str]:
    """{identifiant de champ: rôle} des champs d'environnement à inspecter pour ce projet."""
    out: Dict[str, str] = {}
    by_project = config.get("environment_field_by_project") or {}
    if projet and by_project.get(projet):
        out[by_project[projet]] = f"environment_field_by_project.{projet} (utilisé)"
    if config.get("environment_field"):
        role = "environment_field" + ("" if out else " (utilisé)")
        out.setdefault(config["environment_field"], role)
    out.setdefault("environment", "champ natif Jira « Environment »")
    return out


def configured_field_report(issue: Dict[str, Any], fields: Dict[str, str]) -> pd.DataFrame:
    """Valeur brute de chaque champ et libellé retenu par l'application."""
    raw_fields = issue.get("fields") or {}
    rows = []
    for field_id, role in fields.items():
        present = field_id in raw_fields
        raw = raw_fields.get(field_id)
        cascade = isinstance(raw, dict) and isinstance(raw.get("child"), dict)
        rows.append({
            "Champ": field_id,
            "Rôle": role,
            "Valeur brute (Jira)": _short(raw) if present else "(non demandé à Jira lors du chargement)",
            "Libellé retenu par l'application": _extract_field_labels(raw) if present else None,
            "Remarque": "Champ EN CASCADE : seule la valeur principale est retenue" if cascade else "",
        })
    return pd.DataFrame(rows, columns=["Champ", "Rôle", "Valeur brute (Jira)", "Libellé retenu par l'application",
                                       "Remarque"])


def field_history(issue: Dict[str, Any], field_ids: Iterable[str], name_hint: str = "nviron") -> pd.DataFrame:
    """Modifications de ces champs dans le changelog (par identifiant, ou nom contenant `name_hint`)."""
    ids = set(field_ids)
    rows = []
    for history in (issue.get("changelog") or {}).get("histories") or []:
        for item in history.get("items") or []:
            if item.get("fieldId") in ids or name_hint.lower() in str(item.get("field", "")).lower():
                rows.append({
                    "Date": history.get("created"),
                    "Champ": item.get("field"),
                    "Identifiant": item.get("fieldId"),
                    "De": item.get("fromString"),
                    "Vers": item.get("toString"),
                    "Auteur": (history.get("author") or {}).get("displayName"),
                })
    return pd.DataFrame(rows, columns=["Date", "Champ", "Identifiant", "De", "Vers", "Auteur"])


def search_value(issue: Dict[str, Any], text: str, names: Optional[Dict[str, str]] = None) -> pd.DataFrame:
    """Champs du ticket dont la valeur contient `text` (insensible à la casse), et
    modifications de l'historique qui le mentionnent."""
    needle = (text or "").strip().lower()
    names = names or {}
    rows = []
    if not needle:
        return pd.DataFrame(columns=["Où", "Champ", "Nom du champ", "Valeur"])
    for field_id, value in (issue.get("fields") or {}).items():
        if value in (None, "", [], {}):
            continue
        dumped = json.dumps(value, ensure_ascii=False, default=str)
        if needle in dumped.lower():
            rows.append({"Où": "Valeur actuelle", "Champ": field_id, "Nom du champ": names.get(field_id, ""),
                         "Valeur": _extract_field_labels(value) if isinstance(value, (dict, list)) else _short(value)})
    for history in (issue.get("changelog") or {}).get("histories") or []:
        for item in history.get("items") or []:
            blob = f"{item.get('fromString')} {item.get('toString')}".lower()
            if needle in blob:
                rows.append({"Où": f"Historique ({history.get('created')})", "Champ": item.get("fieldId") or "",
                             "Nom du champ": item.get("field"),
                             "Valeur": f"{item.get('fromString')} → {item.get('toString')}"})
    return pd.DataFrame(rows, columns=["Où", "Champ", "Nom du champ", "Valeur"])
