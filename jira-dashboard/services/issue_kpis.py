"""
services/issue_kpis.py
======================
Calcul des indicateurs d'UN ticket (dates retenues, durées, délais d'anomalies) à partir de son historique.
Extrait de services/metrics.py (allègement) ; services/metrics.py réexporte ces noms : les imports existants restent valides.
"""

from __future__ import annotations

from typing import Any, Dict, Optional
import pandas as pd
from services.business_days import is_working_mode
from services.sprint_membership import sprint_timeline
from services.workflow_config import (
    get_issue_type_group,
    get_dev_end_statuses_for_issue_type,
    get_test_start_statuses_for_issue_type,
    get_anomaly_ready_statuses,
    get_anomaly_delivery_statuses,
    get_anomaly_reentry_excluded_statuses,
    _extract_field_labels,
    get_review_start_statuses_for_issue_type,
    get_test_end_statuses_for_issue_type,
    status_values,
)
from services.jira_fields import (
    parse_jira_date,
    extract_sprint_name,
    build_team_alias_lookup,
    resolve_team_name,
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
from services.passage_time import anomaly_delay
from services.status_loops import status_loops
from services.timeline import (
    get_status_transitions,
    get_last_priority_change,
    get_field_changes,
    get_priority_changes,
    build_status_timeline,
    first_transition_to_any,
    last_transition_to_any,
    last_reopening,
    earliest_timestamp_from_list,
    get_subtask_keys,
    first_dev_transition_for_issue,
    cumulative_time_in_any_status,
    duration_between,
    _days,
)


def _to_number(value: Any) -> Optional[float]:
    """Story points en nombre : un texte (« 8 », « 5,5 ») est converti, une valeur vide ou
    illisible devient None — sinon les sommes de la page Sprint, des Epics ou des Versions
    échouent dès qu'un seul ticket a une valeur texte."""
    if value is None or isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        return None if pd.isna(value) else float(value)
    try:
        return float(str(value).strip().replace(",", "."))
    except ValueError:
        return None


def compute_issue_kpis(
    issue: Dict[str, Any],
    config: Dict[str, Any],
    issues_by_key: Optional[Dict[str, Dict[str, Any]]] = None,
    team_alias_lookup: Optional[Dict[str, str]] = None,
) -> Dict[str, Any]:
    fields = issue.get("fields") or {}

    issue_type = extract_issue_type(fields)
    issue_type_group = get_issue_type_group(
        issue_type,
        config,
    )

    ticket_key = issue.get("key")
    projet = ticket_key.rsplit("-", 1)[0] if ticket_key and "-" in ticket_key else None

    # sprint_field / story_points_field peuvent être personnalisés par
    # projet (sprint_field_by_project / story_points_field_by_project),
    # utile en multi-projets si les projets ont été créés indépendamment
    # avec des schémas de champs personnalisés différents. Repli sur la
    # valeur globale si le projet n'a pas d'entrée spécifique.
    story_points_field = (config.get("story_points_field_by_project", {}) or {}).get(
        projet
    ) or config.get("story_points_field")
    story_points = None

    if story_points_field:
        story_points = _to_number(fields.get(story_points_field))

    sprint_field = (config.get("sprint_field_by_project", {}) or {}).get(
        projet
    ) or config.get("sprint_field", "customfield_10004")

    current_status = extract_status(fields)
    created = parse_jira_date(fields.get("created"))
    resolution_date = parse_jira_date(fields.get("resolutiondate"))

    transitions = get_status_transitions(issue)
    segments = build_status_timeline(issue, transitions)

    analyse_metier_statuses = status_values(config, "analyse_metier")
    analyse_technique_statuses = status_values(config, "analyse_technique")
    go_pour_dev_statuses = status_values(config, "go_pour_dev")
    livre_statuses = status_values(config, "livre")
    ferme_statuses = status_values(config, "ferme")
    en_attente_info_statuses = status_values(config, "en_attente_info")

    t_analyse = first_transition_to_any(transitions, analyse_metier_statuses)
    t_go_pour_dev = first_transition_to_any(transitions, go_pour_dev_statuses)

    own_first_dev = first_dev_transition_for_issue(issue, config)

    subtasks_first_dev = []

    if issues_by_key:
        subtask_keys = get_subtask_keys(issue)

        if subtask_keys:
            for subtask_key in subtask_keys:
                subtask_issue = issues_by_key.get(subtask_key)

                if subtask_issue:
                    subtask_first_dev = first_dev_transition_for_issue(
                        subtask_issue,
                        config,
                    )

                    if subtask_first_dev is not None:
                        subtasks_first_dev.append(subtask_first_dev)

    if subtasks_first_dev:
        t_dev = earliest_timestamp_from_list(subtasks_first_dev)
    else:
        t_dev = own_first_dev

    dev_end_statuses = get_dev_end_statuses_for_issue_type(issue_type, config, projet)
    t_dev_end = first_transition_to_any(transitions, dev_end_statuses)

    t_livre = first_transition_to_any(transitions, livre_statuses)

    test_start_statuses = get_test_start_statuses_for_issue_type(issue_type, config, projet)
    test_end_statuses = get_test_end_statuses_for_issue_type(issue_type, config, projet)
    t_test = first_transition_to_any(transitions, test_start_statuses)
    t_approuve = first_transition_to_any(transitions, test_end_statuses)

    t_ferme = first_transition_to_any(transitions, ferme_statuses)

    if t_ferme is None:
        t_ferme = resolution_date

    # DERNIÈRE fermeture (Lead Time, Cycle Time, Date fermeture) : pour un ticket fermé, rouvert puis
    # refermé, la fermeture retenue est la première APRÈS la dernière réouverture ; un ticket rouvert
    # et toujours ouvert n'a pas de date de fermeture (il est en cours). Sans réouverture : identique
    # à la première fermeture. Le délai de correction des anomalies garde, lui, la PREMIÈRE fermeture
    # (t_ferme ci-dessus), comme l'Excel de suivi.
    closed_set = set(ferme_statuses) | set(config.get("closing_statuses") or []) | set(
        config.get("final_closing_statuses") or []
    )
    t_reopen = last_reopening(transitions, closed_set)
    if t_reopen is None:
        t_ferme_last = t_ferme
    else:
        after_reopen = [t for t in transitions if t["timestamp"] >= t_reopen]
        t_ferme_last = first_transition_to_any(after_reopen, ferme_statuses)
        if t_ferme_last is None and current_status in closed_set and resolution_date is not None \
                and resolution_date >= t_reopen:
            t_ferme_last = resolution_date

    # Recette / UAT : phase OPTIONNELLE et DISTINCTE des tests techniques
    # (rôle "en_recette", non requis dans status_mapping — reste vide et
    # sans effet si non configuré, pour ne rien changer chez les
    # utilisateurs qui n'ont pas cette étape séparée dans leur workflow).
    # Utile pour un besoin QA/recette précis : combien de temps un ticket
    # passe en test TECHNIQUE (équipe dev/QA) vs en recette MÉTIER (côté
    # métier/UAT) sont souvent deux délais très différents à piloter
    # séparément.
    recette_statuses = status_values(config, "en_recette")
    t_recette = first_transition_to_any(transitions, recette_statuses) if recette_statuses else None
    recette_duration = duration_between(t_recette, t_approuve or t_ferme) if t_recette else None

    analyse_duration = duration_between(t_analyse, t_go_pour_dev)

    analyse_technique_duration = cumulative_time_in_any_status(
        segments,
        analyse_technique_statuses,
    )

    # Développement va du premier passage en dev jusqu'au premier passage
    # dans le(s) statut(s) de fin de dev configurés (par défaut "En test").
    # On ne s'arrête pas à "Livré" : le temps entre "Livré" et l'arrivée
    # réelle en test ferait sinon un trou, ni compté en Développement ni en
    # Tests. Repli sur la date de fermeture si le ticket n'atteint jamais
    # ce statut de fin de dev (ex: workflow Kanban sans étape "En test").
    developpement_duration = duration_between(t_dev, t_dev_end or t_ferme)

    tests_duration = duration_between(t_test, t_approuve)

    # Revue Tech : du premier passage en statut de revue jusqu'au début des
    # tests (repli : fermeture). Vide si review_start_status non configuré.
    review_start_statuses = get_review_start_statuses_for_issue_type(issue_type, config, projet)
    t_review = first_transition_to_any(transitions, review_start_statuses) if review_start_statuses else None
    review_end = t_test or t_ferme
    if t_review is not None and review_end is not None and review_end < t_review:
        review_end = t_ferme if (t_ferme is not None and t_ferme >= t_review) else None
    review_duration = duration_between(t_review, review_end) if t_review is not None else None
    
    flow_time = (
        (analyse_duration or pd.Timedelta(0))
        + (analyse_technique_duration or pd.Timedelta(0))
        + (developpement_duration or pd.Timedelta(0))
        + (review_duration or pd.Timedelta(0))
        + (tests_duration or pd.Timedelta(0))
    )

    attente_info_duration = cumulative_time_in_any_status(
        segments,
        en_attente_info_statuses,
    )

    cycle_time_duration = duration_between(t_dev, t_ferme_last)
    lead_time_duration = duration_between(created, t_ferme_last)

    # Double lecture du Lead Time : « Lead Time (j) » s'arrête à la LIVRAISON
    # (statut de fin du rôle `ferme`, ex. Approuvé sur LIMU) ; « Lead Time
    # jusqu'à clôture » s'arrête à la clôture FINALE (final_closing_statuses,
    # ex. Fermé), et « Attente de clôture » est l'écart entre les deux. Sans
    # final_closing_statuses, la clôture finale = le rôle `ferme` (aucun écart).
    final_closing_statuses = config.get("final_closing_statuses") or ferme_statuses
    final_search = transitions if t_reopen is None else [t for t in transitions if t["timestamp"] >= t_reopen]
    t_final = first_transition_to_any(final_search, final_closing_statuses)
    if t_final is None and current_status in final_closing_statuses:
        t_final = resolution_date
    lead_time_final_duration = duration_between(created, t_final)
    closure_wait_duration = duration_between(t_ferme_last, t_final)

    # Délai de correction d'une anomalie : du moment où elle est PRÊTE à être
    # traitée (anomaly_ready_status, selon le projet) jusqu'au premier statut
    # TERMINÉ (closing_statuses ; repli : date de fermeture). Vide hors anomalies.
    # Décompte propre aux délais d'anomalies (anomaly_delay_days) ; à défaut, celui de delay_days.
    anomaly_working = is_working_mode(config["anomaly_delay_days"]) if config.get("anomaly_delay_days") else None
    if anomaly_working is None:
        from services.business_days import working_days_enabled
        anomaly_working = working_days_enabled()
    # Mode de calcul des 4 mesures (services/passage_time.py) : journée ouvrée de 8 h (anomaly_working_hours),
    # en cas de RÉENTRÉE (≥ 2 entrées dans le statut « prête » ou dans le statut de livraison) les séjours dans
    # les statuts d'analyse du projet (anomaly_reentry_excluded_statuses) ne sont pas comptés.
    _ready_st = get_anomaly_ready_statuses(config, projet) if issue_type_group == "anomaly" else []
    _end_st = (get_anomaly_delivery_statuses(config, projet) or config.get("closing_statuses") or []) \
        if issue_type_group == "anomaly" else []
    _excl_st = get_anomaly_reentry_excluded_statuses(config, projet) if issue_type_group == "anomaly" else []

    def _anomaly_days(start, end):
        return anomaly_delay(transitions, start, end, _ready_st, _end_st, _excl_st, config, anomaly_working)

    t_ready = None
    t_done = None
    fix_duration = None
    ready_source = None
    if issue_type_group == "anomaly":
        t_ready = first_transition_to_any(transitions, get_anomaly_ready_statuses(config, projet))
        if t_ready is not None:
            ready_source = "Prête"
        elif config.get("anomaly_delay_fallback_to_dev_start") and t_dev is not None:
            # Repli (option) : l'anomalie n'est jamais passée par le statut « prête » -> départ = début du dev.
            t_ready = t_dev
            ready_source = "Début dev (repli)"
        t_done = first_transition_to_any(transitions, config.get("closing_statuses") or []) or t_ferme
        fix_duration = _anomaly_days(t_ready, t_done)

    # Délai « depuis la priorité » = le PLUS COURT des deux délais : depuis « prête » et depuis le DERNIER
    # passage en priorité urgente (anomaly_urgent_priorities), c.-à-d. départ = le plus tardif des deux.
    # Seuls les passages AVANT la fin mesurée comptent : une priorité relevée après la fermeture (ou la
    # livraison) est ignorée, le délai est alors celui depuis « prête ». Vide sans départ « prête ».
    urgent = config.get("anomaly_urgent_priorities") or ["High", "Highest"]
    t_priority = None
    t_priority_start = None
    priority_fix_duration = None
    if issue_type_group == "anomaly":
        t_priority = get_last_priority_change(issue, urgent, before=t_done) or created
        if t_ready is not None:
            t_priority_start = max(t_ready, t_priority) if t_priority is not None else t_ready
            if t_done is not None and t_done >= t_priority_start:
                priority_fix_duration = _anomaly_days(t_priority_start, t_done)

    # Mesures « jusqu'à la LIVRAISON » (anomaly_delivery_status) : mêmes départs que ci-dessus, fin = premier
    # passage au statut de livraison. Vides si le projet n'a pas de statut de livraison configuré.
    # Livraison = DERNIER passage au statut (une anomalie relivrée après un retour compte jusqu'à la
    # livraison qui a tenu), comme TimeLivraison de l'export Excel « DCAR 2 with priority ».
    t_delivery = None
    delivery_start = None
    delivery_duration = None
    priority_delivery_duration = None
    if issue_type_group == "anomaly":
        delivery_statuses = get_anomaly_delivery_statuses(config, projet)
        t_delivery = last_transition_to_any(transitions, delivery_statuses) if delivery_statuses else None
        if t_delivery is not None and t_ready is not None and t_delivery >= t_ready:
            delivery_duration = _anomaly_days(t_ready, t_delivery)
            # Même règle, avec les passages en priorité urgente antérieurs à la LIVRAISON.
            t_prio_delivery = get_last_priority_change(issue, urgent, before=t_delivery) or created
            delivery_start = max(t_ready, t_prio_delivery) if t_prio_delivery is not None else t_ready
            priority_delivery_duration = _anomaly_days(delivery_start, t_delivery)

    # Environnement (où l'anomalie a été constatée) : champ configurable, éventuellement
    # différent d'un projet à l'autre (environment_field_by_project).
    environment_field = (config.get("environment_field_by_project", {}) or {}).get(projet) or config.get(
        "environment_field"
    )
    environment = _extract_field_labels(fields.get(environment_field)) if environment_field else None
    # Changements d'environnement (Recette -> Production...) : le ticket est compté dans l'environnement ACTUEL,
    # un changement est donc signalé (Administration › Vérifier les données, délai de correction).
    environment_changes = get_field_changes(
        issue, environment_field,
        config.get("environment_changelog_field_names") or ["Environnement", "Environnement concerné", "Environment"],
    ) if environment_field else []

    # Version DÉTECTÉE (où l'anomalie a été constatée) : « Affects Version/s » natif par défaut,
    # ou champ personnalisé via detected_version_field. Distincte de « Version » (= fixVersions,
    # la version de CORRECTION / livraison).
    detected_version_field = config.get("detected_version_field") or "versions"
    detected_version = _extract_field_labels(fields.get(detected_version_field))

    # Temps de Réaction : délai entre la création du ticket et le démarrage
    # réel du travail (premier passage en dev retenu). Distinct du Cycle
    # Time (qui commence au démarrage du dev) : capture l'attente AVANT
    # même de commencer, pas l'attente en cours de route.
    reaction_duration = duration_between(created, t_dev)

    components = extract_name_list(fields.get("components"))
    versions = extract_name_list(fields.get("fixVersions"))
    # Mise en production d'après les Fix Versions publiées (deployment_source_by_project: version).
    version_release = release_date(fields.get("fixVersions"))
    assignee = extract_assignee(fields)
    priority = extract_priority(fields)
    sprint = extract_sprint_name(fields.get(sprint_field))
    epic_key, epic_summary = extract_epic(fields, config)

    # Équipe : par défaut = Projet (déjà dérivé du préfixe de la clé), mais
    # peut être surchargée par team_field (config/workflow.yaml) si les
    # équipes sont distinguées AUTREMENT que par projet Jira — cas fréquent
    # d'une seule instance/projet Jira où les équipes se distinguent par
    # Composant ou par un champ personnalisé dédié. Indispensable pour que
    # la page Programme ait un sens même en configuration mono-projet.
    team_field = config.get("team_field")
    equipe = None
    if team_field:
        if team_field == "Composant":
            equipe = components
        elif team_field == "Assigné":
            equipe = assignee
        elif team_field.startswith("customfield_"):
            raw_team = fields.get(team_field)
            if isinstance(raw_team, list):
                equipe = (
                    ", ".join(
                        str(_extract_dict_label(v)) if isinstance(v, dict) else str(v)
                        for v in raw_team
                    )
                    or None
                )
            elif isinstance(raw_team, dict):
                equipe = _extract_dict_label(raw_team)
            elif raw_team:
                equipe = str(raw_team)
        else:
            raw_team = fields.get(team_field)
            equipe = str(raw_team) if raw_team else None
        # team_field EST configuré mais vide pour ce ticket précis : on
        # l'étiquette explicitement "Non renseigné" plutôt que de retomber
        # sur le Projet, qui donnerait l'illusion trompeuse d'une vraie
        # équipe alors qu'il n'y a simplement pas de donnée pour ce ticket.
        if not equipe:
            equipe = "Non renseigné"
    else:
        # Pas de team_field configuré DU TOUT : comportement multi-projets
        # classique, Équipe vaut le Projet Jira.
        equipe = projet

    # Résolution des alias d'équipe (team_aliases, config/workflow.yaml) :
    # une équipe qui a changé de nom au fil du temps ne doit pas se
    # retrouver fragmentée entre son ancien et son nouveau nom dans les
    # métriques — voir build_team_alias_lookup()/resolve_team_name()
    # ci-dessus pour le détail (gère aussi le cas multi-valué).
    equipe_brute = equipe  # avant alias : sert au diagnostic (services/team_diagnostics.py)
    if team_alias_lookup is None:
        team_alias_lookup = build_team_alias_lookup(config.get("team_aliases"))
    equipe = resolve_team_name(equipe, team_alias_lookup)

    # Sévérité : champ personnalisé optionnel, DISTINCT de la Priorité Jira.
    # AUCUN repli sur la Priorité : ce sont deux notions différentes, sans
    # équivalence entre leurs valeurs (ex: "High" n'est pas "Majeure") — les
    # fusionner dans une même colonne mélangeait deux vocabulaires dans les
    # graphiques et les filtres (voir VERSION_HISTORY.txt, v99). Sévérité vaut donc
    # None quand le champ n'est pas configuré ou vide pour ce ticket.
    severity_field = config.get("severity_field")
    severity = None
    if severity_field:
        raw_severity = fields.get(severity_field)
        if isinstance(raw_severity, dict):
            severity = _extract_dict_label(raw_severity)
        elif raw_severity:
            severity = str(raw_severity)

    return {
        "Ticket": ticket_key,
        "Projet": projet,
        "Équipe": equipe,
        "_equipe_brute": equipe_brute,
        "Type": issue_type,
        "Type Groupe": issue_type_group,
        "Story Points": story_points,
        "Résumé": fields.get("summary"),
        "Sprint": sprint,
        "Epic": epic_key,
        "Epic Résumé": epic_summary,
        "Version": versions,
        RELEASE_DATE_COL: version_release,
        "Composant": components,
        "Assigné": assignee,
        "Priorité": priority,
        "Sévérité": severity,
        "Statut": current_status,
        "Analyse (j)": _days(analyse_duration),
        "Analyse Technique (j)": _days(analyse_technique_duration),
        "Développement (j)": _days(developpement_duration),
        "Revue Tech (j)": _days(review_duration),
        "Tests (j)": _days(tests_duration),
        "Recette (j)": _days(recette_duration),
        "Attente Info (j)": _days(attente_info_duration),
        "Temps de Réaction (j)": _days(reaction_duration),
        "Lead Time (j)": _days(lead_time_duration),
        "Lead Time jusqu'à clôture (j)": _days(lead_time_final_duration),
        "Attente de clôture (j)": _days(closure_wait_duration),
        "Date prête pour correction": t_ready,
        "Départ du délai de correction": ready_source,
        "Date terminé (anomalie)": t_done,
        "Délai de correction (j)": fix_duration,
        "Date livraison (anomalie)": t_delivery,
        "Délai prête → livraison (j)": delivery_duration,
        "Délai depuis la priorité → livraison (j)": priority_delivery_duration,
        "Départ du délai depuis la priorité → livraison": delivery_start,
        "Date dernier passage à la priorité": t_priority,
        "Départ du délai depuis la priorité": t_priority_start,
        "Délai depuis la priorité (j)": priority_fix_duration,
        "Environnement": environment,
        "Version détectée": detected_version,
        "Cycle Time (j)": _days(cycle_time_duration),
        "Flow Time (j)": _days(flow_time),
        "Date création": created,
        "Date début dev retenue": t_dev,
        "Date fin dev": t_dev_end or t_ferme,
        "Date livraison": t_livre,
        "Date test": t_test,
        "Date recette": t_recette,
        "Date approbation": t_approuve,
        "Date fermeture": t_ferme_last,
        "Résolution": (fields.get("resolution") or {}).get("name") if isinstance(fields.get("resolution"), dict)
        else fields.get("resolution"),
        "_date_resolution": resolution_date,  # brute (Jira) : sert au diagnostic « terminé sans résolution »
        **status_loops(transitions, config.get("closing_statuses") or [], current_status),
        "Sous-tâches": len(get_subtask_keys(issue)),
        "Est sous-tâche": is_subtask_issue_type(fields),
        "_t_dev": t_dev,
        "_t_ferme": t_ferme_last,
        "_t_test": t_test,
        "_t_approuve": t_approuve,
        "_transitions": transitions,
        "_priority_changes": get_priority_changes(issue),
        "_environment_changes": environment_changes,
        # Appartenance aux sprints reconstruite depuis l'historique (services/sprint_membership.py).
        "_sprint_timeline": sprint_timeline(issue, sprint_field),
    }
