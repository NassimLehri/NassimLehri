"""Journalisation des erreurs « tolérées ».

Certaines erreurs ne doivent pas bloquer l'affichage (une synthèse, un projet parmi
d'autres, une aide facultative). Avant, elles étaient avalées sans trace
(``except Exception: pass``) : une erreur de configuration donnait une colonne ou une
carte vide sans explication. ``report()`` les garde non bloquantes mais les écrit dans
le terminal de l'application (logger « jira_analytics ») et renvoie un résumé court
à afficher dans l'interface.
"""

from __future__ import annotations

import logging

logger = logging.getLogger("jira_analytics")


# Situations normales (ex. connexion Jira pas encore configurée) : une ligne, sans pile d'appels.
EXPECTED_ERRORS = ("JiraConfigError",)


def report(context: str, exc: BaseException, level: int = logging.WARNING) -> str:
    """Journalise ``exc`` (avec la pile) et renvoie « TypeErreur : message » (200 car. max)."""
    if type(exc).__name__ in EXPECTED_ERRORS:
        logger.info("%s : %s", context, exc)
    else:
        logger.log(level, "%s : %s", context, exc, exc_info=exc)
    return f"{type(exc).__name__} : {exc}"[:200]
