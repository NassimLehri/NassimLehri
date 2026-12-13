"""
services/sprint.py
===================
Rapports de sprint : annuaire des sprints (dates, état, objectif), velocity
au fil des sprints, committed vs completed, burndown approximatif,
spillover (tickets non terminés), anomalies pendant le sprint.

Appartenance d'un ticket à un sprint : reconstruite à partir de l'HISTORIQUE du champ
Sprint (services/sprint_membership.py), comme le rapport de sprint de Jira : « engagé » =
présent au démarrage, « ajouté » = entré en cours de route, « retiré » = sorti avant la
fin. Terminé = statut terminé À LA FIN du sprint pour un ticket encore dans le sprint.
Sans historique exploitable, repli sur le sprint actuel du ticket (et, pour « engagé »,
sur sa date de création).
"""

from __future__ import annotations

import re

from services.metrics import parse_jira_date
from services.sprint_membership import all_sprint_details, membership
from services.jira_fields import now_local


# ---------------------------------------------------------------------
# Statut à la FIN du sprint
# ---------------------------------------------------------------------


# ---------------------------------------------------------------------
# Annuaire des sprints
# ---------------------------------------------------------------------


# ---------------------------------------------------------------------
# KPIs d'un sprint sélectionné
# ---------------------------------------------------------------------


# ---------------------------------------------------------------------
# Velocity au fil des sprints
# ---------------------------------------------------------------------


# ---------------------------------------------------------------------
# Burndown approximatif
# ---------------------------------------------------------------------


# ---------------------------------------------------------------------
# Anomalies pendant le sprint
# ---------------------------------------------------------------------


# Données saisies à la main : déplacées dans services/sprint_history.py, réexportées ici.
from services.sprint_history import (  # noqa: F401
    load_sprint_manual_data,
    save_sprint_manual_data,
    sprint_sort_key,
    build_capacity_table,
    save_capacities_bulk,
    get_sprint_manual_data,
    save_goal_achievement,
    get_goal_achievement,
    _load_celerite_references,
    _save_celerite_references,
    save_celerite_reference,
    get_celerite_references,
    clear_celerite_reference,
    resolve_celerite_for_target,
    save_team_capacity_days,
    get_team_capacity_days,
    GOALS_HISTORY_PATH,
)

from services.sprint_scope import (  # noqa: F401  (réexport : imports existants inchangés)
    compute_business_days,
    _effective_story_points,
    status_at,
    sprint_end_date,
    done_at_sprint_end,
    sprint_scope,
    build_sprint_directory,
    compute_sprint_kpis,
)
from services.sprint_velocity import (  # noqa: F401  (réexport : imports existants inchangés)
    compute_velocity_trend,
    _closed_sprints_mask,
    compute_average_velocity,
    compute_sprint_comparison,
    compute_average_celerity,
    compute_suggested_capacity,
)
from services.sprint_reports import (  # noqa: F401  (réexport : imports existants inchangés)
    build_burndown,
    compute_sprint_anomalies,
    find_retro_outliers,
    build_goal_achievement_trend,
    compute_goal_achievement_rolling_rate,
)


# Noms réexportés : les imports existants « from services.sprint import X » restent valides.
__all__ = [
    "GOALS_HISTORY_PATH",
    "_closed_sprints_mask",
    "_effective_story_points",
    "_load_celerite_references",
    "_save_celerite_references",
    "all_sprint_details",
    "build_burndown",
    "build_capacity_table",
    "build_goal_achievement_trend",
    "build_sprint_directory",
    "clear_celerite_reference",
    "compute_average_celerity",
    "compute_average_velocity",
    "compute_business_days",
    "compute_goal_achievement_rolling_rate",
    "compute_sprint_anomalies",
    "compute_sprint_comparison",
    "compute_sprint_kpis",
    "compute_suggested_capacity",
    "compute_velocity_trend",
    "done_at_sprint_end",
    "find_retro_outliers",
    "get_celerite_references",
    "get_goal_achievement",
    "get_sprint_manual_data",
    "get_team_capacity_days",
    "load_sprint_manual_data",
    "membership",
    "now_local",
    "parse_jira_date",
    "re",
    "resolve_celerite_for_target",
    "save_capacities_bulk",
    "save_celerite_reference",
    "save_goal_achievement",
    "save_sprint_manual_data",
    "save_team_capacity_days",
    "sprint_end_date",
    "sprint_scope",
    "sprint_sort_key",
    "status_at",
]
