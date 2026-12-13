"""Historique des transitions de statut d'un ticket (changelog Jira) et durées
cumulées par statut.

Extrait de services/metrics.py, qui réexporte ces noms."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

import pandas as pd

from services.jira_fields import extract_issue_type, extract_status, parse_jira_date
from services.workflow_config import get_dev_statuses_for_issue_type
from services.business_days import elapsed
from services.jira_fields import now_local

# ---------------------------------------------------------------------
# Historique des transitions par ticket
# ---------------------------------------------------------------------


def get_status_transitions(issue: Dict[str, Any]) -> List[Dict[str, Any]]:
    transitions = []

    changelog = issue.get("changelog") or {}
    histories = changelog.get("histories") or []

    for history in histories:
        created = parse_jira_date(history.get("created"))

        if created is None:
            continue

        for item in history.get("items") or []:
            if item.get("field") == "status":
                transitions.append(
                    {
                        "timestamp": created,
                        "from_status": item.get("fromString"),
                        "to_status": item.get("toString"),
                    }
                )

    transitions.sort(key=lambda transition: transition["timestamp"])

    return transitions


def get_priority_changes(issue: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Changements de priorité de l'historique Jira, dans l'ordre : [{timestamp, from, to}, ...]."""
    out = []
    for history in (issue.get("changelog") or {}).get("histories") or []:
        created = parse_jira_date(history.get("created"))
        if created is None:
            continue
        for item in history.get("items") or []:
            if item.get("field") == "priority":
                out.append({"timestamp": created, "from": item.get("fromString"), "to": item.get("toString")})
    out.sort(key=lambda c: c["timestamp"])
    return out


def get_field_changes(issue: Dict[str, Any], field_id: Optional[str] = None,
                      names: Optional[List[str]] = None) -> List[Dict[str, Any]]:
    """Changements d'un champ dans l'historique Jira, dans l'ordre : [{timestamp, from, to}, ...]. Reconnu par
    son identifiant (fieldId, Jira Cloud) ou par son nom affiché (Jira Server / Data Center n'envoie que le nom)."""
    wanted = {str(n).strip().casefold() for n in names or []}
    out = []
    for history in (issue.get("changelog") or {}).get("histories") or []:
        created = parse_jira_date(history.get("created"))
        if created is None:
            continue
        for item in history.get("items") or []:
            if (field_id and item.get("fieldId") == field_id) or str(item.get("field") or "").strip().casefold() in wanted:
                out.append({"timestamp": created, "from": item.get("fromString"), "to": item.get("toString")})
    out.sort(key=lambda c: c["timestamp"])
    return out


def get_last_priority_change(
    issue: Dict[str, Any], target_priorities, before: Optional[pd.Timestamp] = None
) -> Optional[pd.Timestamp]:
    """
    Date du DERNIER passage EN priorité cible : dernier changement de priorité de l'historique Jira
    dont la nouvelle valeur est une cible et l'ancienne N'EN EST PAS une. Avec plusieurs cibles
    (High, Highest), High -> Highest n'est donc pas un nouveau départ : l'urgence avait déjà commencé
    (même règle que l'export Excel « DCAR 2 with priority »). None s'il n'y a eu aucun passage (la
    priorité est alors celle de la création : voir l'appelant).
    `before` : ne retient que les passages jusqu'à cette date (ex. la fin du délai mesuré).
    """
    # target_priorities : une priorité (str) ou plusieurs (ex. High et Highest).
    targets = {target_priorities} if isinstance(target_priorities, str) else set(target_priorities or [])
    last = None
    for history in (issue.get("changelog") or {}).get("histories") or []:
        created = parse_jira_date(history.get("created"))
        if created is None:
            continue
        for item in history.get("items") or []:
            if (item.get("field") == "priority" and item.get("toString") in targets
                    and item.get("fromString") not in targets):
                if before is not None and created > before:
                    continue
                if last is None or created > last:
                    last = created
    return last


def build_status_timeline_from_values(
    created: Optional[pd.Timestamp],
    end_date: Optional[pd.Timestamp],
    transitions: List[Dict[str, Any]],
    fallback_status: Optional[str] = None,
) -> List[Dict[str, Any]]:
    """
    Cœur du calcul de build_status_timeline(), séparé pour pouvoir être
    réutilisé directement à partir de valeurs DÉJÀ EXTRAITES (ex: colonnes
    d'un DataFrame déjà construit par build_tickets_dataframe) sans
    reparser un dict "issue" Jira brut à chaque appel — voir
    compute_time_per_status dans services/flow.py, qui en avait besoin sur
    un DataFrame déjà construit et re-parsait pourtant tout depuis les
    issues brutes, dupliquant un travail déjà fait une fois.

    `end_date` : date de fin à utiliser si le ticket n'a pas de dernière
    transition postérieure (ex: "Date fermeture" déjà calculée, ou la date
    de résolution Jira brute) ; si None/NaT, la date/heure actuelle est
    utilisée (ticket toujours ouvert).
    """
    if created is None or pd.isna(created):
        return []

    # « Maintenant » dans le référentiel des dates (fuseau configuré) pour un ticket encore ouvert.
    resolved_end_date = end_date if (end_date is not None and pd.notna(end_date)) else now_local()

    current_status = None

    if transitions:
        current_status = transitions[0].get("from_status")

    if current_status is None:
        current_status = fallback_status

    if current_status is None:
        return []

    segments = []
    segment_start = created

    for transition in transitions:
        transition_time = transition["timestamp"]

        if transition_time < segment_start:
            current_status = transition.get("to_status") or current_status
            continue

        segments.append(
            {
                "status": current_status,
                "start": segment_start,
                "end": transition_time,
            }
        )

        current_status = transition.get("to_status") or current_status
        segment_start = transition_time

    if resolved_end_date >= segment_start:
        segments.append(
            {
                "status": current_status,
                "start": segment_start,
                "end": resolved_end_date,
            }
        )

    return segments


def build_status_timeline(
    issue: Dict[str, Any],
    transitions: Optional[List[Dict[str, Any]]] = None,
) -> List[Dict[str, Any]]:
    fields = issue.get("fields") or {}

    created = parse_jira_date(fields.get("created"))
    resolution_date = parse_jira_date(fields.get("resolutiondate"))

    if created is None:
        return []

    if transitions is None:
        transitions = get_status_transitions(issue)

    fallback_status = extract_status(fields)

    return build_status_timeline_from_values(created, resolution_date, transitions, fallback_status)


def first_transition_to(
    transitions: List[Dict[str, Any]],
    status: str,
) -> Optional[pd.Timestamp]:
    for transition in transitions:
        if transition["to_status"] == status:
            return transition["timestamp"]

    return None



def last_reopening(transitions: List[Dict[str, Any]], closed_statuses) -> Optional[pd.Timestamp]:
    """Date de la DERNIÈRE réouverture : passage d'un statut fermé à un statut non fermé."""
    closed = set(closed_statuses)
    last = None
    previous = None
    for transition in transitions:
        # Statut quitté = statut atteint par la transition précédente (plus fiable que fromString,
        # parfois incohérent) ; pour la première transition, fromString.
        left = previous if previous is not None else transition.get("from_status")
        if left in closed and transition.get("to_status") not in closed:
            last = transition["timestamp"]
        previous = transition.get("to_status")
    return last


def first_transition_to_any(
    transitions: List[Dict[str, Any]],
    statuses: List[str],
) -> Optional[pd.Timestamp]:
    for transition in transitions:
        if transition["to_status"] in statuses:
            return transition["timestamp"]

    return None


def last_transition_to_any(
    transitions: List[Dict[str, Any]],
    statuses: List[str],
) -> Optional[pd.Timestamp]:
    """Date du DERNIER passage vers l'un des statuts (transitions triées par date)."""
    last = None
    for transition in transitions:
        if transition["to_status"] in statuses:
            last = transition["timestamp"]
    return last


def earliest_timestamp_from_list(
    timestamps: List[Optional[pd.Timestamp]],
) -> Optional[pd.Timestamp]:
    valid = []

    for timestamp in timestamps:
        if timestamp is not None and pd.notna(timestamp):
            valid.append(timestamp)

    if not valid:
        return None

    return min(valid)


def get_subtask_keys(issue: Dict[str, Any]) -> List[str]:
    fields = issue.get("fields") or {}
    subtasks = fields.get("subtasks") or []

    keys = []

    for subtask in subtasks:
        key = subtask.get("key")

        if key:
            keys.append(key)

    return keys


def first_dev_transition_for_issue(
    issue: Dict[str, Any],
    config: Dict[str, Any],
) -> Optional[pd.Timestamp]:

    fields = issue.get("fields") or {}

    issue_type = extract_issue_type(
        fields
    )

    ticket_key = issue.get("key")
    projet = ticket_key.rsplit("-", 1)[0] if ticket_key and "-" in ticket_key else None

    dev_statuses = get_dev_statuses_for_issue_type(
        issue_type,
        config,
        projet,
    )

    transitions = get_status_transitions(
        issue
    )

    return first_transition_to_any(
        transitions,
        dev_statuses,
    )

def cumulative_time_in_status(
    segments: List[Dict[str, Any]],
    status: str,
) -> pd.Timedelta:
    total = pd.Timedelta(0)

    for segment in segments:
        if segment["status"] == status:
            total += elapsed(segment["start"], segment["end"])

    return total


def cumulative_time_in_any_status(
    segments: List[Dict[str, Any]],
    statuses: List[str],
) -> pd.Timedelta:
    total = pd.Timedelta(0)

    for segment in segments:
        if segment["status"] in statuses:
            total += elapsed(segment["start"], segment["end"])

    return total


def duration_between(
    start: Optional[pd.Timestamp],
    end: Optional[pd.Timestamp],
    working: Optional[bool] = None,
) -> Optional[pd.Timedelta]:
    if start is None or end is None:
        return None

    if pd.isna(start) or pd.isna(end):
        return None

    if end < start:
        return None

    return elapsed(start, end, working)  # calendaire ou ouvré (services/business_days.py)


def _days(duration: Optional[pd.Timedelta]) -> Optional[float]:
    if duration is None or pd.isna(duration):
        return None

    return round(duration.total_seconds() / 3600 / 24, 2)
