"""
services/config_sync.py
========================
Garde les tickets déjà chargés en cohérence avec config/workflow.yaml.

Problème résolu : le DataFrame des tickets est CALCULÉ au chargement des
données (page Accueil) avec la configuration de ce moment-là. Modifier
ensuite workflow.yaml (alias d'équipe, statuts, champs...) ne changeait donc
RIEN à l'écran tant que l'utilisateur ne rechargeait pas les données — sans
aucun message pour l'expliquer, ce qui donne l'impression que la
modification « ne marche pas ».

Comportement, vérifié à chaque exécution de l'application (app.py) :
- configuration inchangée            -> rien.
- configuration modifiée, MÊMES champs Jira à récupérer -> les tickets sont
  recalculés automatiquement depuis les données déjà en mémoire (pas
  d'appel Jira ; quelques centaines de ms).
- configuration modifiée, champs Jira DIFFÉRENTS (ex: nouveau champ
  personnalisé) -> recalculer sans nouvel appel Jira donnerait des valeurs
  vides : on n'y touche pas et on demande un rechargement des données.
- fichier illisible / invalide -> message clair, tickets inchangés.
- NOUVELLE VERSION de l'application installée pendant que l'onglet était ouvert (Streamlit recharge
  le code mais garde la session) -> tickets recalculés avec le nouveau code : sans cela, les pages
  affichaient des chiffres calculés par l'ancienne version.
"""

from __future__ import annotations

import hashlib
from typing import Any, MutableMapping, Optional, Tuple

import streamlit as st

from services import metrics
from services.cache import collect_custom_fields
from services.errors import report

STATUS_NONE = "none"
STATUS_REBUILT = "rebuilt"
STATUS_RELOAD_NEEDED = "reload_needed"
STATUS_INVALID = "invalid"


def current_config_hash() -> str:
    """Empreinte du contenu actuel de config/workflow.yaml."""
    with open(metrics.CONFIG_PATH, "rb") as file:
        return hashlib.sha256(file.read()).hexdigest()


def fields_signature(workflow_config: dict) -> str:
    """Signature des champs Jira à récupérer (même formule que l'Accueil)."""
    return ",".join(collect_custom_fields(workflow_config))


def current_app_version() -> str:
    from services.version import read_version
    return str(read_version()[0])


def remember_loaded_config(state: MutableMapping[str, Any], workflow_config: dict) -> None:
    """À appeler juste après avoir construit les tickets avec `workflow_config`."""
    state["app_version"] = current_app_version()
    state["config_hash"] = current_config_hash()
    state["custom_fields_signature"] = fields_signature(workflow_config)
    state["loaded_workflow_config"] = workflow_config
    state.pop("config_change_report", None)


def sync_tickets_with_config(
    state: Optional[MutableMapping[str, Any]] = None,
) -> Tuple[str, Optional[str]]:
    """
    Retourne (statut, message). `state` vaut st.session_state par défaut
    (paramétrable pour les tests).
    """
    if state is None:
        state = st.session_state

    issues = state.get("issues")
    tickets_df = state.get("tickets_df")
    if not issues or tickets_df is None:
        return STATUS_NONE, None

    try:
        current = current_config_hash()
    except OSError as exc:
        return STATUS_INVALID, f"config/workflow.yaml illisible : {exc}"

    # Code de l'application changé depuis le calcul des tickets : recalcul avec la configuration actuelle.
    version = current_app_version()
    if state.get("app_version") != version:
        try:
            new_config = metrics.load_workflow_config()
        except Exception as exc:  # YAML mal formé ou WorkflowConfigError
            return STATUS_INVALID, str(exc)
        if fields_signature(new_config) != state.get("custom_fields_signature", fields_signature(new_config)):
            return (
                STATUS_RELOAD_NEEDED,
                "Nouvelle version de l'application : rechargez les données depuis la page Accueil.",
            )
        state["tickets_df"] = metrics.build_tickets_dataframe(issues, new_config)
        state["loaded_workflow_config"] = new_config
        state["config_hash"] = current
        state["app_version"] = version
        state.pop("config_change_report", None)
        return STATUS_REBUILT, f"Nouvelle version de l'application ({version}) : tickets recalculés."

    loaded = state.get("config_hash")
    if loaded is None:
        # Données chargées avant que l'empreinte soit mémorisée : on part
        # du principe qu'elles sont à jour et on mémorise l'état actuel.
        state["config_hash"] = current
        try:
            state.setdefault("loaded_workflow_config", metrics.load_workflow_config())
        except Exception as exc:
            report("Lecture de workflow.yaml (empreinte initiale)", exc)
        return STATUS_NONE, None
    if loaded == current:
        return STATUS_NONE, None

    try:
        new_config = metrics.load_workflow_config()
    except Exception as exc:  # YAML mal formé ou WorkflowConfigError
        return STATUS_INVALID, str(exc)

    if fields_signature(new_config) != state.get("custom_fields_signature"):
        return (
            STATUS_RELOAD_NEEDED,
            "workflow.yaml a été modifié et demande de nouveaux champs à Jira : rechargez les "
            "données depuis la page Accueil pour que la modification soit prise en compte.",
        )

    new_df = metrics.build_tickets_dataframe(issues, new_config)

    # Aperçu avant / après : on garde la config précédente (en mémoire) pour
    # comparer les indicateurs ; sans elle, pas d'aperçu (jamais bloquant).
    previous_config = state.get("loaded_workflow_config")
    if previous_config is not None:
        try:
            from services.config_impact import build_change_report

            state["config_change_report"] = build_change_report(
                tickets_df, previous_config, new_df, new_config
            )
        except Exception:  # l'aperçu ne doit jamais empêcher le recalcul
            state.pop("config_change_report", None)

    state["tickets_df"] = new_df
    state["loaded_workflow_config"] = new_config
    state["config_hash"] = current
    return STATUS_REBUILT, "workflow.yaml modifié : tickets recalculés avec la nouvelle configuration."
