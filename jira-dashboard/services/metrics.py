"""
services/metrics.py

Reconstitue l'historique des transitions de statut à partir du changelog Jira
et calcule les KPI de performance :
Lead Time, Cycle Time, Temps Analyse, Temps Analyse Technique,
Temps Développement, Temps Tests, Temps Attente Info.

Ce fichier construit aussi le DataFrame central utilisé par les pages
Dashboard, DORA, Tickets et par les exports.
"""

from __future__ import annotations

from typing import Any, Dict, List

import pandas as pd

from services.business_days import is_working_mode
from services.jira_fields import now_local
from services.sprint_membership import sprint_timeline


# Noms déplacés dans des modules dédiés, réexportés ici pour que les imports
# existants (« from services.metrics import ... ») restent valides.
from services.workflow_config import (  # noqa: F401
    CONFIG_PATH,
    WorkflowConfigError,
    cancelled_mask,
    exclude_cancelled,
    _DICT_ONLY_KEYS,
    _DICT_OR_LIST_KEYS,
    load_workflow_config,
    save_workflow_config,
    _normalize_status,
    validate_status_mapping,
    get_issue_type_group,
    _resolve_status_list_for_issue_type,
    get_dev_statuses_for_issue_type,
    get_dev_end_statuses_for_issue_type,
    get_test_start_statuses_for_issue_type,
    get_anomaly_ready_statuses,
    get_anomaly_delivery_statuses,
    _extract_field_labels,
    get_review_start_statuses_for_issue_type,
    get_test_end_statuses_for_issue_type,
    status_values,
)
from services.jira_fields import (  # noqa: F401
    JIRA_DATE_FORMATS,
    _parse_jira_date_fast,
    parse_jira_date,
    extract_sprint_name,
    _SPRINT_STRING_KEYS,
    extract_sprint_details,
    split_multivalue,
    normalize_team_key,
    _normalize_team_key_cached,
    build_team_alias_lookup,
    resolve_team_name,
    build_board_column_lookup,
    resolve_board_column,
    extract_name_list,
    extract_assignee,
    _extract_dict_label,
    extract_epic,
    extract_priority,
    extract_status,
    extract_issue_type,
    is_subtask_issue_type,
)
from services.release_dates import RELEASE_DATE_COL, release_date
from services.timeline import (  # noqa: F401
    get_status_transitions,
    get_last_priority_change,
    build_status_timeline_from_values,
    build_status_timeline,
    first_transition_to,
    first_transition_to_any,
    last_transition_to_any,
    last_reopening,
    earliest_timestamp_from_list,
    get_subtask_keys,
    first_dev_transition_for_issue,
    cumulative_time_in_status,
    cumulative_time_in_any_status,
    duration_between,
    _days,
)

from services.issue_kpis import (  # noqa: F401  (réexport : imports existants inchangés)
    _to_number,
    compute_issue_kpis,
)
from services.kpi_summary import (  # noqa: F401  (réexport : imports existants inchangés)
    compute_latest_vs_previous_delta,
    build_trend_alert,
    build_kpi_summary,
    compute_kpi_deltas,
)


# ---------------------------------------------------------------------
# Calcul des KPI pour un ticket
# ---------------------------------------------------------------------


# ---------------------------------------------------------------------
# Construction du DataFrame complet des tickets
# ---------------------------------------------------------------------


def apply_status_renames(issue: Dict[str, Any], renames: Dict[str, str]) -> Dict[str, Any]:
    """
    Copie de `issue` où les libellés de statut listés dans `renames` sont
    remplacés (statut courant ET transitions de statut du changelog) ; les
    autres champs du changelog (Story Points, etc.) ne sont jamais touchés.
    L'issue d'origine n'est pas modifiée (copie superficielle sur le chemin
    modifié seulement). `renames` vide -> l'issue elle-même, sans copie.

    Sert à distinguer UN MÊME libellé de statut qui n'a pas le même sens d'un
    projet à l'autre (ex: « Livré » = étape avant la recette dans un projet,
    fin de processus dans un autre) alors que closing_statuses et les autres
    listes de config sont GLOBALES — voir status_renames_by_project.
    """
    if not renames:
        return issue
    out = dict(issue)
    fields = dict(issue.get("fields") or {})
    status = fields.get("status")
    if isinstance(status, dict) and status.get("name") in renames:
        fields["status"] = {**status, "name": renames[status["name"]]}
    out["fields"] = fields

    changelog = issue.get("changelog") or {}
    new_histories = []
    for history in changelog.get("histories") or []:
        items = history.get("items") or []
        if any(
            item.get("field") == "status" and (item.get("fromString") in renames or item.get("toString") in renames)
            for item in items
        ):
            new_items = []
            for item in items:
                if item.get("field") == "status":
                    item = dict(item)
                    for key in ("fromString", "toString"):
                        if item.get(key) in renames:
                            item[key] = renames[item[key]]
                new_items.append(item)
            history = {**history, "items": new_items}
        new_histories.append(history)
    if "changelog" in issue:
        out["changelog"] = {**changelog, "histories": new_histories}
    return out


def build_tickets_dataframe(
    issues: List[Dict[str, Any]],
    config: Dict[str, Any],
) -> pd.DataFrame:
    # Renommages de statuts PAR PROJET (status_renames_by_project) : appliqués
    # AVANT tout calcul et avant la construction de issues_by_key, pour que les
    # sous-tâches lues via issues_by_key voient aussi les libellés renommés.
    renames_by_project = config.get("status_renames_by_project") or {}
    if renames_by_project:
        renamed = []
        for issue in issues:
            key = issue.get("key") or ""
            project = key.rsplit("-", 1)[0] if "-" in key else None
            renamed.append(apply_status_renames(issue, renames_by_project.get(project, {})))
        issues = renamed

    issues_by_key = {}

    for issue in issues:
        key = issue.get("key")

        if key:
            issues_by_key[key] = issue

    rows = []

    # Table des alias d'équipe construite UNE SEULE fois pour tous les
    # tickets : la normalisation (accents, casse...) de chaque alias
    # coûtait +730 ms sur 7000 tickets quand elle était refaite pour
    # chaque ticket (mesuré, 40 entrées d'alias).
    team_alias_lookup = build_team_alias_lookup(config.get("team_aliases"))

    for issue in issues:
        row = compute_issue_kpis(
            issue=issue,
            config=config,
            issues_by_key=issues_by_key,
            team_alias_lookup=team_alias_lookup,
        )

        rows.append(row)

    df = pd.DataFrame(rows)

    return df


# Noms réexportés : les imports existants « from services.metrics import X » restent valides.
__all__ = [
    "CONFIG_PATH",
    "JIRA_DATE_FORMATS",
    "RELEASE_DATE_COL",
    "WorkflowConfigError",
    "_DICT_ONLY_KEYS",
    "_DICT_OR_LIST_KEYS",
    "_SPRINT_STRING_KEYS",
    "_days",
    "_extract_dict_label",
    "_extract_field_labels",
    "_normalize_status",
    "_normalize_team_key_cached",
    "_parse_jira_date_fast",
    "_resolve_status_list_for_issue_type",
    "_to_number",
    "build_board_column_lookup",
    "build_kpi_summary",
    "build_status_timeline",
    "build_status_timeline_from_values",
    "build_trend_alert",
    "cancelled_mask",
    "compute_kpi_deltas",
    "compute_latest_vs_previous_delta",
    "cumulative_time_in_any_status",
    "cumulative_time_in_status",
    "duration_between",
    "earliest_timestamp_from_list",
    "exclude_cancelled",
    "extract_assignee",
    "extract_epic",
    "extract_issue_type",
    "extract_name_list",
    "extract_priority",
    "extract_sprint_details",
    "extract_sprint_name",
    "extract_status",
    "first_dev_transition_for_issue",
    "first_transition_to",
    "first_transition_to_any",
    "get_anomaly_delivery_statuses",
    "get_anomaly_ready_statuses",
    "get_dev_end_statuses_for_issue_type",
    "get_dev_statuses_for_issue_type",
    "get_issue_type_group",
    "get_last_priority_change",
    "get_review_start_statuses_for_issue_type",
    "get_status_transitions",
    "get_subtask_keys",
    "get_test_end_statuses_for_issue_type",
    "get_test_start_statuses_for_issue_type",
    "is_subtask_issue_type",
    "is_working_mode",
    "last_reopening",
    "last_transition_to_any",
    "load_workflow_config",
    "normalize_team_key",
    "now_local",
    "parse_jira_date",
    "release_date",
    "resolve_board_column",
    "resolve_team_name",
    "save_workflow_config",
    "split_multivalue",
    "sprint_timeline",
    "status_values",
    "validate_status_mapping",
]
