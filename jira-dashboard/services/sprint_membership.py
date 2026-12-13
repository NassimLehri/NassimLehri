"""
services/sprint_membership.py
=============================
Appartenance RÉELLE d'un ticket aux sprints, reconstruite à partir de l'historique
Jira (changelog du champ Sprint).

Le champ Sprint d'un ticket ne donne que sa situation ACTUELLE (le dernier sprint).
Or Jira enregistre chaque ajout / retrait de sprint dans l'historique : on peut donc
savoir, comme le rapport de sprint de Jira, si un ticket était dans le sprint à son
DÉMARRAGE (engagé), s'il y a été ajouté en cours de route, ou retiré avant la fin.

Frise d'appartenance : liste de (date, sprints) triée ; la première entrée a une
date None (= depuis toujours). Les sprints sont identifiés par leur NOM ACTUEL : les
identifiants de l'historique sont rapprochés des sprints actuels du ticket pour
suivre un sprint renommé.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional, Sequence, Tuple

import pandas as pd

from services.jira_fields import extract_sprint_details, parse_jira_date

Timeline = List[Tuple[Optional[pd.Timestamp], Tuple[str, ...]]]


def all_sprint_details(raw_value: Any) -> List[Dict[str, Any]]:
    """Détails de TOUS les sprints du champ (Jira les liste du plus ancien au plus récent)."""
    if raw_value is None:
        return []
    values = raw_value if isinstance(raw_value, list) else [raw_value]
    out = []
    for value in values:
        details = extract_sprint_details(value)
        if details and details.get("name"):
            out.append(details)
    return out


def _split(text: Any) -> List[str]:
    if text is None:
        return []
    return [part.strip() for part in str(text).split(",") if part.strip()]


def _is_sprint_item(item: Dict[str, Any], sprint_field: Optional[str]) -> bool:
    return (sprint_field and item.get("fieldId") == sprint_field) or str(item.get("field", "")).strip().lower() == "sprint"


def _names(ids: List[str], names: List[str], id_to_name: Dict[str, str]) -> Tuple[str, ...]:
    """Noms ACTUELS : par identifiant quand il est connu (sprint renommé), sinon nom de l'historique."""
    if ids and len(ids) == len(names):
        return tuple(id_to_name.get(i, n) for i, n in zip(ids, names))
    if ids and not names:
        return tuple(id_to_name[i] for i in ids if i in id_to_name)
    return tuple(names)


def sprint_timeline(issue: Dict[str, Any], sprint_field: Optional[str]) -> Timeline:
    """Frise d'appartenance du ticket aux sprints."""
    current = all_sprint_details((issue.get("fields") or {}).get(sprint_field)) if sprint_field else []
    current_names = tuple(d["name"] for d in current)
    id_to_name = {str(d["id"]): d["name"] for d in current if d.get("id") is not None}

    changes = []
    for history in (issue.get("changelog") or {}).get("histories") or []:
        when = parse_jira_date(history.get("created"))
        if when is None:
            continue
        for item in history.get("items") or []:
            if _is_sprint_item(item, sprint_field):
                before = _names(_split(item.get("from")), _split(item.get("fromString")), id_to_name)
                after = _names(_split(item.get("to")), _split(item.get("toString")), id_to_name)
                changes.append((when, before, after))
    if not changes:
        return [(None, current_names)]
    changes.sort(key=lambda c: c[0])
    timeline: Timeline = [(None, changes[0][1])]
    timeline += [(when, after) for when, _, after in changes]
    return timeline


def sprints_at(timeline: Sequence[Tuple[Optional[pd.Timestamp], Tuple[str, ...]]], when: pd.Timestamp) -> Tuple[str, ...]:
    state: Tuple[str, ...] = ()
    for ts, sprints in timeline:
        if ts is None or ts <= when:
            state = sprints
        else:
            break
    return state


def membership(
    timeline: Sequence[Tuple[Optional[pd.Timestamp], Tuple[str, ...]]],
    sprint: str,
    start: Optional[pd.Timestamp],
    end: pd.Timestamp,
) -> Tuple[bool, bool, bool]:
    """(dans le sprint au démarrage, dans le sprint à un moment entre démarrage et fin,
    dans le sprint à la fin). Sans date de démarrage : seul l'état à la fin compte."""
    at_end = sprint in sprints_at(timeline, end)
    if start is None or pd.isna(start):
        return at_end, at_end, at_end
    at_start = sprint in sprints_at(timeline, start)
    during = at_start or at_end or any(
        ts is not None and start < ts <= end and sprint in sprints for ts, sprints in timeline
    )
    return at_start, during, at_end
