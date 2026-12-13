"""Chargement et validation de config/workflow.yaml, et résolution des statuts
par rôle métier et par type de ticket (« PROJET:Type » > « Type » > rôle).

Extrait de services/metrics.py, qui réexporte ces noms."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List, Optional

import pandas as pd
import yaml

from services.business_days import is_working_mode, set_delay_days
from services.jira_fields import _extract_dict_label, set_local_timezone

CONFIG_PATH = Path(__file__).resolve().parent.parent / "config" / "workflow.yaml"


# ---------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------


class WorkflowConfigError(ValueError):
    """Levée quand config/workflow.yaml a une structure invalide."""


# Clés qui DOIVENT être des dictionnaires (mapping clé -> valeur), sans
# interprétation alternative possible.
_DICT_ONLY_KEYS = (
    "status_mapping",
    "status_aliases",
    "team_aliases",
    "roadmap_version_dates",
    "board_columns",
    "custom_ticket_queries",
    "status_renames_by_project",
    "anomaly_ready_status",
    "anomaly_delivery_status",
    "environment_field_by_project",
    "issue_types",
    "vsm_step_alert_days",
)

# Clés qui acceptent SOIT une liste plate (s'applique à tous les types de
# ticket, comme closing_statuses), SOIT un dictionnaire {type: [...]}
# (s'applique par type). Voir _resolve_status_list_for_issue_type.
_DICT_OR_LIST_KEYS = (
    "dev_start_status",
    "dev_end_status",
    "test_start_status",
    "test_end_status",
    "review_start_status",
)


# Dernière lecture validée de workflow.yaml : (empreinte du contenu, configuration). La lecture du fichier
# (< 1 ms) est refaite à chaque appel ; l'analyse YAML (~15 ms, plusieurs appels par affichage) n'est
# refaite que si le CONTENU a changé : toute modification du fichier est prise en compte immédiatement.
_parsed_cache: Dict[str, Any] = {}


def load_workflow_config() -> Dict[str, Any]:
    import copy
    import hashlib

    with open(CONFIG_PATH, "rb") as file:
        raw = file.read()
    digest = hashlib.sha1(raw + str(CONFIG_PATH).encode()).hexdigest()
    if _parsed_cache.get("digest") == digest:
        config = copy.deepcopy(_parsed_cache["config"])   # copie : un appelant peut modifier la sienne
        set_delay_days(config.get("delay_days"), config.get("non_working_days"))
        set_local_timezone(config.get("timezone"))
        return apply_detected(config)
    config = _load_and_validate(raw)
    _parsed_cache.update(digest=digest, config=copy.deepcopy(config))
    return apply_detected(config)


def apply_detected(config: Dict[str, Any]) -> Dict[str, Any]:
    """Champs Sprint / Story Points / Epic Link détectés dans Jira, pour les clés absentes du fichier."""
    from services.field_detection import apply_detected as _apply
    return _apply(config)


def _load_and_validate(raw: bytes) -> Dict[str, Any]:
    config = yaml.safe_load(raw.decode("utf-8"))

    if config is None:
        set_local_timezone(None)
        set_delay_days(None)
        return {}

    try:
        set_delay_days(config.get("delay_days"), config.get("non_working_days"))
        if config.get("anomaly_delay_days"):
            is_working_mode(config["anomaly_delay_days"])
    except Exception as exc:
        raise WorkflowConfigError(
            f"config/workflow.yaml : delay_days / non_working_days invalide ({exc}). "
            "Valeurs : delay_days: calendaires | ouvrés ; non_working_days : liste de dates AAAA-MM-JJ."
        ) from exc

    try:
        set_local_timezone(config.get("timezone"))
    except Exception as exc:
        raise WorkflowConfigError(
            f"config/workflow.yaml : fuseau horaire « {config.get('timezone')} » inconnu ({exc}). "
            "Utilisez un nom de la base IANA, ex. timezone: Europe/Paris."
        ) from exc

    validate_structure(config)
    from services.status_table import expand
    return expand(config)   # table « statuts » -> anciennes listes (backlog_statuses, dev_start_status...)


def validate_values(config: Dict[str, Any]) -> None:
    """Décomptes, jours fériés et fuseau valides (sans rien appliquer) ; WorkflowConfigError sinon."""
    try:
        for key in ("delay_days", "anomaly_delay_days"):
            if config.get(key):
                is_working_mode(config[key])
        for day in config.get("non_working_days") or []:
            pd.Timestamp(day)
        if config.get("timezone"):
            from zoneinfo import ZoneInfo
            ZoneInfo(str(config["timezone"]))
    except Exception as exc:
        raise WorkflowConfigError(f"config/workflow.yaml : valeur invalide ({exc}).") from exc


def validate_structure(config: Dict[str, Any]) -> None:
    """Contrôles de structure de load_workflow_config ; WorkflowConfigError au premier problème."""
    from services.status_table import TABLE_KEY, table_errors
    errors = table_errors(config.get(TABLE_KEY))
    if errors:
        raise WorkflowConfigError("config/workflow.yaml : " + errors[0])
    for key in _DICT_ONLY_KEYS:
        if key in config and not isinstance(config[key], dict):
            raise WorkflowConfigError(
                f"config/workflow.yaml : la clé '{key}' doit être un dictionnaire "
                f"(clé: valeur), mais une {type(config[key]).__name__} a été lue à la "
                "place. Vérifiez l'indentation YAML de cette section (un tiret '- ' en "
                "début de ligne en fait une liste au lieu d'un dictionnaire)."
            )

    for canonical, old_names in (config.get("team_aliases") or {}).items():
        if old_names is not None and not isinstance(old_names, (list, str)):
            raise WorkflowConfigError(
                f"config/workflow.yaml : team_aliases -> '{canonical}' doit contenir la liste "
                f"de ses anciens noms (ou un seul nom), mais une {type(old_names).__name__} a "
                "été lue. Format : nom actuel, puis ses anciens noms en liste."
            )

    for project, renames in (config.get("status_renames_by_project") or {}).items():
        if not isinstance(renames, dict) or not all(
            isinstance(old_name, str) and isinstance(new_name, str) and new_name.strip()
            for old_name, new_name in renames.items()
        ):
            raise WorkflowConfigError(
                f"config/workflow.yaml : status_renames_by_project -> '{project}' doit contenir "
                "des paires « statut Jira: nouveau libellé » (textes non vides). Exemple :\n"
                "  status_renames_by_project:\n    LIVE:\n      Livré: Livré (LIVE)"
            )

    from services.custom_queries import validation_error
    for name, jql in (config.get("custom_ticket_queries") or {}).items():
        message = validation_error(name, jql)
        if message:
            raise WorkflowConfigError(
                f"config/workflow.yaml : {message} Formats acceptés : la requête JQL complète en texte, "
                "ou une définition par projet :\n  custom_ticket_queries:\n    Tickets tech:\n"
                "      LIMU: 'issuetype = Task'\n      LIVE: 'issuetype = Task'"
            )

    for key in _DICT_OR_LIST_KEYS:
        if key in config and not isinstance(config[key], (dict, list)):
            raise WorkflowConfigError(
                f"config/workflow.yaml : la clé '{key}' doit être une liste (ex: une "
                f"suite de '- Statut') ou un dictionnaire par type de ticket, mais une "
                f"{type(config[key]).__name__} a été lue à la place. Vérifiez la "
                "structure YAML de cette section."
            )


def save_workflow_config(config: Dict[str, Any]) -> None:
    """Enregistre `config` en ne réécrivant QUE les clés modifiées : commentaires, sections et ordre du
    fichier sont conservés (auparavant, le fichier entier était régénéré, sans aucun commentaire)."""
    from services.config_writer import save_config_updates
    with open(CONFIG_PATH, "r", encoding="utf-8") as file:
        current = yaml.safe_load(file) or {}
    from services.field_detection import FIELD_KEYS, load_detected
    detected = load_detected()
    updates = {k: v for k, v in config.items() if (current.get(k) != v or k not in current)
               and not (k in FIELD_KEYS and k not in current and detected.get(k) == v)}   # champ détecté : non écrit
    updates.update({k: None for k in current if k not in config})
    if updates:
        save_config_updates(updates)


def _normalize_status(value: str) -> str:
    import unicodedata

    if value is None:
        return ""

    normalized = unicodedata.normalize("NFD", str(value))
    normalized = "".join(
        char
        for char in normalized
        if unicodedata.category(char) != "Mn"
    )

    return " ".join(normalized.upper().split())


def validate_status_mapping(
    mapping: Dict[str, str],
    detected_statuses: List[str],
) -> List[Dict[str, Any]]:
    detected_normalized = {
        _normalize_status(status): status
        for status in detected_statuses
    }

    rows = []

    for role, configured_status in mapping.items():
        normalized = _normalize_status(configured_status)
        jira_status = detected_normalized.get(normalized)

        suggestion = ""

        if jira_status is None:
            for detected_status in detected_statuses:
                detected_normalized_value = _normalize_status(detected_status)

                if normalized and normalized in detected_normalized_value:
                    suggestion = detected_status
                    break

                if detected_normalized_value and detected_normalized_value in normalized:
                    suggestion = detected_status
                    break

        rows.append(
            {
                "role": role,
                "configured_status": configured_status,
                "configured": configured_status,
                "status": configured_status,
                "found": jira_status is not None,
                "jira_status": jira_status or "",
                "actual_status": jira_status or "",
                "suggestion": suggestion,
            }
        )

    return rows

def get_issue_type_group(
    issue_type: Optional[str],
    config: Dict[str, Any],
) -> str:
    if not issue_type:
        return "other"

    groups = config.get("issue_types", {})

    for group_name, values in groups.items():
        if isinstance(values, list) and issue_type in values:
            return group_name

    return "other"
    
def _resolve_status_list_for_issue_type(
    config_key: str,
    issue_type: Optional[str],
    config: Dict[str, Any],
    default_role: str,
    projet: Optional[str] = None,
) -> List[str]:
    """
    Résout une liste de statuts pour dev_start_status / dev_end_status /
    test_start_status / test_end_status, qui acceptent PLUSIEURS formats
    dans workflow.yaml :

    - une liste plate (ex: ["En test", "In Review"]) : s'applique à TOUS
      les types de ticket, exactement comme closing_statuses ou
      deployment_statuses ;
    - un dictionnaire {type: [...]} : s'applique seulement au(x) type(s)
      explicitement listé(s), avec repli sur le rôle métier par défaut
      (`default_role`) pour les types absents ;
    - une clé composite {"Projet:Type": [...]} : prioritaire sur la clé
      simple "Type" quand `projet` est fourni. Indispensable en
      configuration multi-projets si DEUX projets utilisent le MÊME nom de
      type (ex: "Story" partout) mais avec des workflows différents — la
      simple clé "Type" ne peut pas les distinguer, la clé composite si.

    Ordre de résolution : "Projet:Type" > "Type" > rôle métier par défaut.

    Accepter plusieurs formats évite un crash si la structure attendue est
    ambiguë (les autres clés du fichier utilisent tantôt l'un, tantôt
    l'autre format, la confusion est facile).
    """
    value = config.get(config_key, {})

    if isinstance(value, list):
        if len(value) > 0:
            return value
    elif isinstance(value, dict):
        if projet and issue_type:
            composite_key = f"{projet}:{issue_type}"
            statuses = value.get(composite_key)
            if isinstance(statuses, list) and len(statuses) > 0:
                return statuses
        if issue_type:
            statuses = value.get(issue_type)
            if isinstance(statuses, list) and len(statuses) > 0:
                return statuses

    return status_values(config, default_role)


def get_dev_statuses_for_issue_type(
    issue_type: Optional[str],
    config: Dict[str, Any],
    projet: Optional[str] = None,
) -> List[str]:
    return _resolve_status_list_for_issue_type(
        "dev_start_status", issue_type, config, "en_cours_de_dev", projet
    )


def get_dev_end_statuses_for_issue_type(
    issue_type: Optional[str],
    config: Dict[str, Any],
    projet: Optional[str] = None,
) -> List[str]:
    """
    Statut(s) marquant la FIN de la phase de développement pour un type de
    ticket donné (utilisé pour calculer "Développement (j)").

    Par défaut, la fin du développement correspond au premier passage en
    "En test" (rôle en_test), plutôt qu'à "Livré" : sinon, le temps passé
    entre "Livré" et l'arrivée effective en test serait perdu (ni compté en
    Développement, ni en Tests). Configurable via dev_end_status dans
    workflow.yaml (liste plate = tous types, dict par type, ou dict par
    "Projet:Type" en configuration multi-projets).
    """
    return _resolve_status_list_for_issue_type(
        "dev_end_status", issue_type, config, "en_test", projet
    )


def get_test_start_statuses_for_issue_type(
    issue_type: Optional[str],
    config: Dict[str, Any],
    projet: Optional[str] = None,
) -> List[str]:
    """
    Statut(s) marquant le DÉBUT de la phase de Tests pour un type de ticket
    donné (utilisé pour calculer "Tests (j)" et la colonne "Date test").

    Par défaut, correspond au premier passage dans le rôle "en_test"
    ("En test"). Configurable via test_start_status dans workflow.yaml
    (liste plate = tous types, dict par type, ou dict par "Projet:Type").
    """
    return _resolve_status_list_for_issue_type(
        "test_start_status", issue_type, config, "en_test", projet
    )


def get_anomaly_ready_statuses(config: Dict[str, Any], projet: Optional[str] = None) -> List[str]:
    """
    Statut(s) où une anomalie devient PRÊTE À ÊTRE TRAITÉE (départ du « Délai de
    correction »). Ce statut dépend du projet (ex. « Go pour Dev » sur LIMU,
    « Validée pour correction » sur LIVE) : clé anomaly_ready_status de
    workflow.yaml, {PROJET: [statuts]}. Repli : le rôle go_pour_dev.
    """
    value = config.get("anomaly_ready_status") or {}
    if isinstance(value, dict) and projet:
        statuses = value.get(projet)
        if isinstance(statuses, str):
            statuses = [statuses]
        if isinstance(statuses, list) and statuses:
            return statuses
    return status_values(config, "go_pour_dev")


def get_anomaly_delivery_statuses(config: Dict[str, Any], projet: Optional[str] = None) -> List[str]:
    """
    Statut(s) de LIVRAISON d'une anomalie (ex. « Livraison » sur LIVE), fin de la mesure
    « prête -> livraison » (correction + test, sans l'attente de mise en production).
    Clé anomaly_delivery_status de workflow.yaml, {PROJET: [statuts]}. Aucun repli : vide si non configuré.
    """
    value = config.get("anomaly_delivery_status") or {}
    if isinstance(value, dict) and projet:
        statuses = value.get(projet)
        if isinstance(statuses, str):
            statuses = [statuses]
        if isinstance(statuses, list):
            return statuses
    return []


def _per_project_statuses(config: Dict[str, Any], key: str, projet: Optional[str]) -> List[str]:
    """Liste {PROJET: [statuts]} d'une clé de workflow.yaml (texte seul accepté) ; vide si absent."""
    value = config.get(key) or {}
    if isinstance(value, dict) and projet:
        statuses = value.get(projet)
        if isinstance(statuses, str):
            statuses = [statuses]
        if isinstance(statuses, list):
            return statuses
    return []


def get_anomaly_reentry_excluded_statuses(config: Dict[str, Any], projet: Optional[str] = None) -> List[str]:
    """
    Statuts d'ANALYSE retirés du délai d'une anomalie en cas de RÉENTRÉE (bilan des temps de passage),
    clé anomaly_reentry_excluded_statuses de workflow.yaml, {PROJET: [statuts]}. Vide si non configuré.
    """
    return _per_project_statuses(config, "anomaly_reentry_excluded_statuses", projet)


def _extract_field_labels(raw: Any) -> Optional[str]:
    """Libellé(s) d'un champ Jira de type texte, liste de choix ou multi-choix (joints par « , »)."""
    if raw is None:
        return None
    if isinstance(raw, dict):
        return _extract_dict_label(raw)
    if isinstance(raw, list):
        labels = []
        for item in raw:
            label = _extract_dict_label(item) if isinstance(item, dict) else (str(item).strip() if item else None)
            if label:
                labels.append(label)
        return ", ".join(labels) if labels else None
    text = str(raw).strip()
    return text or None


def get_review_start_statuses_for_issue_type(
    issue_type: Optional[str],
    config: Dict[str, Any],
    projet: Optional[str] = None,
) -> List[str]:
    """
    Statut(s) marquant le DÉBUT de la phase « Revue Tech » (revue de code /
    livraison pour test), distincte du développement ET des tests.

    Phase OPTIONNELLE : sans review_start_status dans workflow.yaml, aucun
    statut n'est retourné et « Revue Tech (j) » reste vide (comportement
    inchangé). La phase court de ce statut jusqu'au début des tests (ou, à
    défaut, jusqu'à la fermeture). Formats acceptés : comme dev_end_status
    (liste plate, {type: [...]}, {"Projet:Type": [...]}).
    """
    return _resolve_status_list_for_issue_type(
        "review_start_status", issue_type, config, "_review_start_unset", projet
    )


def get_test_end_statuses_for_issue_type(
    issue_type: Optional[str],
    config: Dict[str, Any],
    projet: Optional[str] = None,
) -> List[str]:
    """
    Statut(s) marquant la FIN de la phase de Tests pour un type de ticket
    donné (utilisé pour calculer "Tests (j)" et la colonne "Date approbation").

    Par défaut, correspond au premier passage dans le rôle "approuve"
    ("Approuvé"). Configurable via test_end_status dans workflow.yaml
    (liste plate = tous types, dict par type, ou dict par "Projet:Type").
    """
    return _resolve_status_list_for_issue_type(
        "test_end_status", issue_type, config, "approuve", projet
    )


def status_values(config: Dict[str, Any], key: str) -> List[str]:
    values = []

    mapping = config.get("status_mapping", {})
    aliases = config.get("status_aliases", {})

    main_value = mapping.get(key)

    if main_value:
        values.append(main_value)

    alias_values = aliases.get(key, [])

    if isinstance(alias_values, list):
        values.extend(alias_values)

    deduped = []

    for value in values:
        if value and value not in deduped:
            deduped.append(value)

    return deduped


def cancelled_mask(df, config: Dict[str, Any]):
    """Tickets dont le statut est dans cancelled_statuses (Annulé, Abandonné...)."""
    return df["Statut"].isin(set(config.get("cancelled_statuses") or [])) if "Statut" in df.columns else False


def exclude_cancelled(df, config: Dict[str, Any]):
    """Retire les tickets annulés : ils ne font partie d'aucun périmètre de livraison (version, epic),
    ne seront jamais terminés et ne doivent ni bloquer un avancement à 100 % ni allonger une date estimée."""
    if df is None or len(df) == 0 or "Statut" not in df.columns:
        return df
    return df[~cancelled_mask(df, config)]
