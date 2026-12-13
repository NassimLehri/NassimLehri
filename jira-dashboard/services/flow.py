"""
services/flow.py
=================
Calculs pour l'analyse de flux (au sens Kanban/Lean) :

- Diagramme de flux cumulé (Cumulative Flow Diagram) et WIP dans le temps :
  bandes "À faire" / "En cours" / "Terminé" par jour ou semaine.
- Aging WIP : âge des tickets actuellement ouverts dans leur statut courant.
- Temps moyen par statut réel (détection de goulot d'étranglement), calculé
  directement depuis les tickets Jira bruts (nécessite les transitions
  complètes, pas seulement le DataFrame de KPI).
- Efficacité de flux : part du Lead Time réellement passée en travail actif
  (Flow Time / Lead Time).
- Débit (Throughput) : nombre de tickets terminés par semaine.

Ces fonctions restent agnostiques du vocabulaire exact des statuts : les
bandes À faire/En cours/Terminé s'appuient sur les 3 jalons déjà calculés
par compute_issue_kpis (Date création, Date début dev retenue, Date
fermeture), qui sont eux-mêmes résolus de façon configurable par type de
ticket. Cela évite d'avoir à mapper chaque statut réel (très hétérogène
d'un type de ticket à l'autre) à une étape générique.
"""

from __future__ import annotations

from collections import defaultdict

from services.df_fingerprint import HASH_FUNCS

from services.metrics import build_status_timeline_from_values, normalize_team_key, resolve_board_column
from services.periods import _PERIOD_FREQ_MAP, period_start  # noqa: F401  (réexport)
from services.business_days import elapsed
from services.jira_fields import now_local


# ---------------------------------------------------------------------
# Diagramme de flux cumulé / WIP dans le temps
# ---------------------------------------------------------------------


# ---------------------------------------------------------------------
# Aging WIP
# ---------------------------------------------------------------------


# Temps par statut : déplacé dans services/time_per_status.py, réexporté ici.
from services.time_per_status import (  # noqa: F401
    _collect_durations_by_status,
    _summarize_durations,
    compute_time_per_status,
    list_status_passages,
    build_status_durations_long,
    compute_time_per_status_closed_reference,
    compute_time_per_status_trend,
    INSTANT_PASSAGE_HOURS,
)

from services.flow_wip import (  # noqa: F401  (réexport : imports existants inchangés)
    build_flow_bands,
    compute_aging_wip,
    compute_wip_alert,
)
from services.flow_phases import (  # noqa: F401  (réexport : imports existants inchangés)
    PHASE_COLUMNS,
    compute_phase_breakdown_trend,
    compute_active_vs_queue,
    compute_active_vs_queue_trend,
    compute_flow_efficiency,
    compute_flow_efficiency_trend,
    compute_lead_time_double_reading,
)
from services.flow_predictability import (  # noqa: F401  (réexport : imports existants inchangés)
    build_cycle_time_scatter,
    compute_percentiles,
    compute_predictability_trend,
    compute_throughput,
    compute_control_limits,
    compute_control_limits_trend,
    compute_cycle_time_by_priority,
    compute_flow_distribution,
)

# ---------------------------------------------------------------------
# Décomposition du flux par phase (empilé, dans le temps)
# ---------------------------------------------------------------------


# ---------------------------------------------------------------------
# Temps actif vs temps d'attente (efficacité de flux « réelle »)
# ---------------------------------------------------------------------


# ---------------------------------------------------------------------
# Efficacité de flux
# ---------------------------------------------------------------------


# ---------------------------------------------------------------------
# Scatterplot Cycle Time & percentiles (prévisibilité du flux)
# ---------------------------------------------------------------------


# ---------------------------------------------------------------------
# Tendance de l'efficacité de flux dans le temps
# ---------------------------------------------------------------------


# ---------------------------------------------------------------------
# Débit (Throughput)
# ---------------------------------------------------------------------


# ---------------------------------------------------------------------
# Carte de contrôle statistique (Statistical Process Control)
# ---------------------------------------------------------------------


# ---------------------------------------------------------------------
# Classe de service (analyse par Priorité)
# ---------------------------------------------------------------------


# ---------------------------------------------------------------------
# Flow Distribution (Flow Framework, Mik Kersten)
# ---------------------------------------------------------------------


# ---------------------------------------------------------------------
# Alerte WIP adaptative
# ---------------------------------------------------------------------


# ---------------------------------------------------------------------
# Lead Time à double lecture : livraison vs clôture finale
# ---------------------------------------------------------------------


# Noms réexportés : les imports existants « from services.flow import X » restent valides.
__all__ = [
    "HASH_FUNCS",
    "INSTANT_PASSAGE_HOURS",
    "PHASE_COLUMNS",
    "_PERIOD_FREQ_MAP",
    "_collect_durations_by_status",
    "_summarize_durations",
    "build_cycle_time_scatter",
    "build_flow_bands",
    "build_status_durations_long",
    "build_status_timeline_from_values",
    "compute_active_vs_queue",
    "compute_active_vs_queue_trend",
    "compute_aging_wip",
    "compute_control_limits",
    "compute_control_limits_trend",
    "compute_cycle_time_by_priority",
    "compute_flow_distribution",
    "compute_flow_efficiency",
    "compute_flow_efficiency_trend",
    "compute_lead_time_double_reading",
    "compute_percentiles",
    "compute_phase_breakdown_trend",
    "compute_predictability_trend",
    "compute_throughput",
    "compute_time_per_status",
    "compute_time_per_status_closed_reference",
    "compute_time_per_status_trend",
    "compute_wip_alert",
    "defaultdict",
    "elapsed",
    "list_status_passages",
    "normalize_team_key",
    "now_local",
    "period_start",
    "resolve_board_column",
]
