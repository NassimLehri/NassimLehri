"""
services/release_dates.py
=========================
Date de MISE EN PRODUCTION d'un ticket d'après ses Fix Versions Jira : la plus ancienne date de sortie
(releaseDate) parmi ses versions PUBLIÉES (« Released »). Sert aux projets dont aucun statut ne marque la
mise en production (deployment_source_by_project: {LIMU: version}) : sur LIMU, « Approuvé » n'est pas
une mise en prod et « Fermé » n'est pas posé automatiquement à la mise en prod.

Sources, dans l'ordre : la version telle que renvoyée avec le ticket (si Jira y inclut released /
releaseDate), sinon la liste des versions du projet (JiraClient.fetch_project_versions, mise en cache),
enregistrée ici au chargement des données (set_project_versions). État du module, comme le décompte
des jours ouvrés : l'application est mono-utilisateur, sur le poste.
"""

from __future__ import annotations

from typing import Any, Dict, Iterable, Optional

import pandas as pd

DEPLOY_DATE_COL = "Date déploiement"
RELEASE_DATE_COL = "Date mise en production (version)"

_project_versions: Dict[str, Dict[str, Any]] = {}


def set_project_versions(versions: Optional[Dict[str, Dict[str, Any]]]) -> None:
    """{nom de version: {"releaseDate": "AAAA-MM-JJ", "released": bool}} (services.cache.get_cached_version_dates)."""
    global _project_versions
    _project_versions = dict(versions or {})


def project_versions() -> Dict[str, Dict[str, Any]]:
    return _project_versions


def release_date(fix_versions: Optional[Iterable[Any]]) -> Optional[pd.Timestamp]:
    """Plus ancienne date de sortie parmi les versions publiées du ticket ; None s'il n'y en a pas."""
    dates = []
    for version in fix_versions or []:
        if not isinstance(version, dict):
            continue
        known = _project_versions.get(version.get("name")) or {}
        released = version.get("released", known.get("released"))
        date = version.get("releaseDate") or known.get("releaseDate")
        if released and date:
            try:
                dates.append(pd.Timestamp(date).tz_localize(None) if pd.Timestamp(date).tzinfo else pd.Timestamp(date))
            except (ValueError, TypeError):
                continue
    return min(dates) if dates else None


def version_source_projects(config: Dict[str, Any]) -> set:
    """Projets dont la mise en production vient des versions Jira (deployment_source_by_project)."""
    sources = (config or {}).get("deployment_source_by_project") or {}
    return {str(p) for p, v in sources.items() if str(v).strip().lower() == "version"}
