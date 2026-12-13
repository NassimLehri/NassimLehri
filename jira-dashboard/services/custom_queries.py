"""
services/custom_queries.py
==========================
Requêtes personnalisées (custom_ticket_queries de workflow.yaml) : une catégorie de tickets (ex. « Tickets
tech ») peut avoir une définition DIFFÉRENTE selon le projet Jira. Deux formats acceptés :

    custom_ticket_queries:
      Tickets tech:                       # une définition par projet (recommandé)
        LIMU: 'issuetype = Task AND "Epic Link" in (LIMU-1, LIMU-97)'
        LIVE: 'issuetype = Task'
      Autre requête: 'project = LIMU AND labels = x'     # JQL complet (format historique)

Format par projet : la requête interrogée est
(project = "LIMU" AND (…)) OR (project = "LIVE" AND (…)), et la page découpe les résultats par projet.
"""

from __future__ import annotations

from typing import Any, Dict, Optional


def definitions(value: Any) -> Optional[Dict[str, str]]:
    """{projet: critère} pour le format par projet ; None pour un JQL complet (texte)."""
    if isinstance(value, dict):
        return {str(project): str(criterion).strip() for project, criterion in value.items()}
    return None


def build_jql(value: Any) -> str:
    """JQL à envoyer à Jira : le texte tel quel, ou l'assemblage des définitions par projet."""
    per_project = definitions(value)
    if per_project is None:
        return str(value).strip()
    parts = [f'(project = "{project}" AND ({criterion}))' for project, criterion in per_project.items()]
    return " OR ".join(parts)


def validation_error(name: str, value: Any) -> Optional[str]:
    """Message d'erreur si la définition est inutilisable, sinon None."""
    if isinstance(value, str):
        return None if value.strip() else f"custom_ticket_queries -> '{name}' : requête JQL vide."
    if isinstance(value, dict):
        if not value:
            return f"custom_ticket_queries -> '{name}' : aucune définition de projet."
        bad = [str(p) for p, c in value.items() if not isinstance(c, str) or not c.strip()]
        if bad:
            return (f"custom_ticket_queries -> '{name}' : critère vide ou non textuel pour {', '.join(bad)} "
                    "(attendu : « PROJET: 'critère JQL' »).")
        return None
    return (f"custom_ticket_queries -> '{name}' : attendu un texte (JQL complet) ou une définition par projet "
            f"(« PROJET: 'critère JQL' »), mais une {type(value).__name__} a été lue.")
