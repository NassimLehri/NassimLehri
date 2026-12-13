"""
services/cache.py
==================
Centralise la logique de cache de l'application (appels Jira coûteux) via
st.cache_data, ainsi que la purge du cache (disque + mémoire Streamlit)
depuis la page Administration. Les tickets eux-mêmes sont gardés sur disque par
services/incremental.py (dernier chargement, purgé avec le reste du cache).
"""

from __future__ import annotations

import shutil
from typing import Any, Dict, List

import streamlit as st

from services.errors import report
from services.jira_client import JiraClient, JiraConfig

from services.paths import cache_dir as _cache_dir

CACHE_DIR = _cache_dir()
TTL_SECONDS = 60 * 15  # 15 minutes


def collect_custom_fields(workflow_config: Dict[str, Any]) -> List[str]:
    """
    Rassemble tous les champs personnalisés Jira (Sprint, Story Points) à
    demander à l'API, y compris les variantes par projet
    (sprint_field_by_project / story_points_field_by_project) : en
    multi-projets, chaque projet peut utiliser un customfield_XXXXX
    différent selon son propre schéma. On les demande TOUS en une seule
    requête plutôt que de deviner lequel s'applique avant même d'avoir reçu
    les tickets — services/metrics.py choisit ensuite le bon champ par
    ticket selon son projet.
    """
    fields = set()

    sprint_field = workflow_config.get("sprint_field", "customfield_10004")
    if sprint_field:
        fields.add(sprint_field)
    fields.update((workflow_config.get("sprint_field_by_project", {}) or {}).values())

    story_points_field = workflow_config.get("story_points_field")
    if story_points_field:
        fields.add(story_points_field)
    fields.update((workflow_config.get("story_points_field_by_project", {}) or {}).values())

    # team_field / severity_field ne sont demandés à l'API QUE s'ils
    # référencent un champ personnalisé brut (customfield_XXXXX) — s'ils
    # référencent une colonne déjà calculée (ex: "Composant"), rien à
    # demander en plus, cette colonne est déjà récupérée par ailleurs.
    team_field = workflow_config.get("team_field")
    if team_field and team_field.startswith("customfield_"):
        fields.add(team_field)

    severity_field = workflow_config.get("severity_field")
    if severity_field and severity_field.startswith("customfield_"):
        fields.add(severity_field)

    epic_field = workflow_config.get("epic_field")
    if epic_field and epic_field.startswith("customfield_"):
        fields.add(epic_field)

    # Version DÉTECTÉE (« Affects Version/s » natif : champ « versions », déjà demandé par
    # défaut) : seul un champ personnalisé (detected_version_field) est à ajouter.
    detected_version_field = workflow_config.get("detected_version_field")
    if detected_version_field and detected_version_field.startswith("customfield_"):
        fields.add(detected_version_field)

    # Environnement des anomalies : champ personnalisé (global ou par projet) ou
    # champ natif (« environment »), demandé à l'API dans les deux cas.
    environment_fields = [workflow_config.get("environment_field")] + list(
        (workflow_config.get("environment_field_by_project", {}) or {}).values()
    )
    for env_field in environment_fields:
        if env_field:
            fields.add(env_field)

    # Champ "version souhaitée" porté par les Epics (page Roadmap) — demandé
    # seulement s'il s'agit d'un champ personnalisé brut ; un champ standard
    # (ex: fixVersions) est déjà récupéré par ailleurs.
    epic_target_version_field = workflow_config.get("epic_target_version_field")
    if epic_target_version_field and epic_target_version_field.startswith("customfield_"):
        fields.add(epic_target_version_field)

    return sorted(fields)



def config_signature(config: JiraConfig) -> str:
    """Construit une signature stable (sans exposer le token en clair).

    Inclut jql_override : si vous passez d'un JQL personnalisé à un autre
    (ou à/depuis JIRA_PROJECT), le cache est invalidé automatiquement plutôt
    que de renvoyer des tickets d'une requête précédente différente.
    """
    token_fingerprint = str(abs(hash(config.token)))[:10]
    jql_part = config.jql_override or config.project
    return f"{config.url}|{jql_part}|{token_fingerprint}"


@st.cache_data(ttl=TTL_SECONDS, show_spinner="Récupération des dates de version…")
def get_cached_version_dates(config_signature_key: str, project_keys: List[str]) -> Dict[str, Any]:
    """
    Récupère les dates de sortie (releaseDate) de toutes les versions
    définies sur les projets configurés, via un appel séparé par projet
    (le champ fixVersions d'un ticket ne contient QUE le nom de la
    version, jamais sa date — voir JiraClient.fetch_project_versions).

    Retourne {nom_version: {"releaseDate": ..., "released": bool}},
    fusionné à travers tous les projets (en cas de doublon de nom entre
    projets, la dernière rencontrée l'emporte — cas rare en pratique).

    Mis en cache comme le reste des appels Jira (même TTL, même
    `config_signature_key` SANS préfixe underscore — voir
    l'historique Git (ancienne get_cached_issues) pour l'explication détaillée du bug évité par
    cette convention de nommage).
    """
    config = JiraConfig.from_env()
    client = JiraClient(config)

    version_dates: Dict[str, Any] = {}
    for project_key in project_keys:
        try:
            versions = client.fetch_project_versions(project_key)
        except Exception as exc:
            report(f"Versions du projet {project_key}", exc)
            # Une erreur sur UN projet (permissions, projet renommé...) ne
            # doit pas empêcher d'afficher les dates des autres projets.
            continue
        for v in versions:
            name = v.get("name")
            if name:
                version_dates[name] = {
                    "releaseDate": v.get("releaseDate"),
                    "released": v.get("released", False),
                }

    return version_dates


def purge_cache() -> None:
    """Vide le cache Streamlit (st.cache_data) et le répertoire cache/ disque."""
    st.cache_data.clear()
    if CACHE_DIR.exists():
        for item in CACHE_DIR.iterdir():
            if item.is_file():
                item.unlink(missing_ok=True)
            elif item.is_dir():
                shutil.rmtree(item, ignore_errors=True)
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
