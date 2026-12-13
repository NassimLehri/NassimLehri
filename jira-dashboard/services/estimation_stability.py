"""
services/estimation_stability.py
==================================
Détecte les tickets dont l'estimation (Story Points) a changé PLUSIEURS
FOIS pendant la phase de développement (entre "Date début dev retenue" et
"Date fin dev", déjà calculées dans services/metrics.py) — signal utile en
rétro : une ré-estimation fréquente pendant le développement traduit
souvent un découpage initial trop grossier, ou une US mal cadrée avant
son démarrage.

Le champ Story Points d'un ticket est identifié dans le changelog Jira de
deux façons possibles, essayées dans cet ordre :
1. Par "fieldId" (l'identifiant technique du champ, ex: customfield_10006)
   — le plus fiable, correspond directement à `story_points_field` déjà
   configuré ailleurs dans l'app (workflow.yaml), sans dépendre du nom
   affiché du champ (qui varie selon la langue de l'instance Jira).
2. Repli sur le "field" (nom affiché), comparé à une liste de noms
   courants ("Story Points", "Story point estimate") ou à une liste
   configurable `story_points_changelog_field_names` — au cas où
   "fieldId" ne serait pas présent dans le changelog de cette instance
   (dépend de la version de Jira).

⚠️ Comme pour les autres détections basées sur le changelog dans cette
app (liens d'anomalies, dépendances...), ceci n'a de valeur que si votre
instance Jira trace bien les changements de ce champ dans l'historique —
c'est le cas par défaut sur Jira Cloud et Server/DC pour la plupart des
champs, mais peut varier selon la configuration de votre instance.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional

import pandas as pd

from services.metrics import parse_jira_date

DEFAULT_STORY_POINTS_FIELD_NAMES = ("story points", "story point estimate", "estimation")


def list_detected_estimation_field_names(issues: List[Dict[str, Any]]) -> List[str]:
    """
    Diagnostic : tous les noms de champs ("field") rencontrés dans le
    changelog de vos tickets — utile pour identifier le nom exact de votre
    champ d'estimation si la détection automatique (fieldId ou noms
    courants) ne trouve rien, à renseigner alors dans
    `story_points_changelog_field_names` (workflow.yaml).
    """
    names = set()
    for issue in issues:
        for history in (issue.get("changelog") or {}).get("histories") or []:
            for item in history.get("items") or []:
                field_name = item.get("field")
                if field_name:
                    names.add(field_name)
    return sorted(names)


def extract_story_points_changes(
    issue: Dict[str, Any],
    story_points_field: Optional[str],
    extra_field_names: Optional[List[str]] = None,
) -> List[Dict[str, Any]]:
    """
    Liste des changements de valeur du champ Story Points pour UN ticket,
    triée chronologiquement : [{"date": Timestamp, "de": ..., "vers": ...}].

    Un ticket dont l'estimation est renseignée UNE SEULE fois (jamais
    modifiée ensuite) n'a AUCUNE entrée ici — le changelog ne trace que
    les CHANGEMENTS de valeur, pas la saisie initiale sur un champ vide
    (comportement standard de Jira, pas une limite de cette app).
    """
    accepted_names = {name.lower() for name in (extra_field_names or DEFAULT_STORY_POINTS_FIELD_NAMES)}

    changes = []
    for history in (issue.get("changelog") or {}).get("histories") or []:
        created = parse_jira_date(history.get("created"))
        for item in history.get("items") or []:
            field_id = item.get("fieldId")
            field_name = (item.get("field") or "").lower()
            matches = (story_points_field and field_id == story_points_field) or (
                field_name in accepted_names
            )
            if matches:
                changes.append(
                    {
                        "date": created,
                        "de": item.get("fromString"),
                        "vers": item.get("toString"),
                    }
                )

    return sorted(changes, key=lambda c: c["date"] or pd.Timestamp.min)


def compute_reestimation_table(
    issues: List[Dict[str, Any]],
    tickets_df: pd.DataFrame,
    config: Dict[str, Any],
    min_changes: int = 2,
) -> pd.DataFrame:
    """
    Tickets dont l'estimation (Story Points) a changé au moins
    `min_changes` fois PENDANT la phase de développement (entre "Date
    début dev retenue" et "Date fin dev" — déjà calculées, voir
    services/metrics.py). Un changement d'estimation survenu AVANT le
    début du développement (affinage normal du backlog) ou APRÈS sa fin
    (ticket déjà en test/fermé) n'est PAS compté ici : seule
    l'instabilité DURANT le développement lui-même est un signal digne
    d'intérêt pour une rétro.
    """
    columns = [
        "Ticket",
        "Résumé",
        "Nb changements pendant le dev",
        "Estimation au début du dev",
        "Estimation finale",
        "Détail des changements",
    ]
    if not issues or tickets_df.empty:
        return pd.DataFrame(columns=columns)

    story_points_field = config.get("story_points_field")
    extra_names = config.get("story_points_changelog_field_names")

    # Dictionnaires Python natifs construits UNE FOIS avant la boucle,
    # plutôt que dev_window.loc[ticket_key, col] répété à chaque itération
    # — .loc dans une boucle Python est un anti-pattern pandas connu, coûteux
    # (chaque appel repasse par toute la machinerie d'indexation pandas).
    # MESURÉ : ce seul changement représente l'essentiel du gain de
    # performance de cette fonction sur un gros volume (voir
    # compute_reestimation_trend, qui appelle cette logique par ticket).
    t_dev_by_ticket = tickets_df.set_index("Ticket")["Date début dev retenue"].to_dict()
    t_dev_end_by_ticket = tickets_df.set_index("Ticket")["Date fin dev"].to_dict()
    summary_by_ticket = (
        tickets_df.set_index("Ticket")["Résumé"].to_dict() if "Résumé" in tickets_df.columns else {}
    )

    rows = []
    for issue in issues:
        ticket_key = issue.get("key")
        if ticket_key not in t_dev_by_ticket:
            continue  # hors du périmètre filtré actuel

        t_dev = t_dev_by_ticket[ticket_key]
        t_dev_end = t_dev_end_by_ticket[ticket_key]
        if pd.isna(t_dev) or pd.isna(t_dev_end):
            continue  # développement jamais démarré ou jamais terminé -> pas de fenêtre à évaluer

        all_changes = extract_story_points_changes(issue, story_points_field, extra_names)
        changes_during_dev = [
            c for c in all_changes if c["date"] is not None and t_dev <= c["date"] <= t_dev_end
        ]

        if len(changes_during_dev) < min_changes:
            continue

        detail = " → ".join(
            f"{c['de'] or '—'}→{c['vers'] or '—'} ({c['date'].strftime('%d/%m')})" for c in changes_during_dev
        )

        rows.append(
            {
                "Ticket": ticket_key,
                "Résumé": summary_by_ticket.get(ticket_key, ""),
                "Nb changements pendant le dev": len(changes_during_dev),
                "Estimation au début du dev": changes_during_dev[0]["de"],
                "Estimation finale": changes_during_dev[-1]["vers"],
                "Détail des changements": detail,
            }
        )

    return (
        pd.DataFrame(rows, columns=columns)
        .sort_values("Nb changements pendant le dev", ascending=False)
        .reset_index(drop=True)
    )


def compute_reestimation_trend(
    issues: List[Dict[str, Any]],
    tickets_df: pd.DataFrame,
    sprint_directory: pd.DataFrame,
    config: Dict[str, Any],
    min_changes: int = 2,
) -> pd.DataFrame:
    """
    Nombre de tickets ré-estimés plusieurs fois pendant le dev, PAR
    SPRINT, dans l'ordre chronologique de l'annuaire des sprints — pour
    voir si cette instabilité d'estimation augmente, diminue ou reste
    stable dans le temps, plutôt qu'un simple instantané du sprint
    actuellement sélectionné (voir compute_reestimation_table).

    Une SEULE passe sur `issues` (pas une passe PAR SPRINT en appelant
    compute_reestimation_table en boucle, comme dans une version
    antérieure) : chaque ticket n'est examiné qu'une fois, puis comptabilisé
    dans le sprint auquel il appartient déjà (colonne "Sprint", valeur
    UNIQUE par ticket — pas multi-valuée comme Équipe/Version/Composant,
    voir extract_sprint_name). MESURÉ : la version précédente (une passe
    complète par sprint) prenait ~1.8s sur 7000 tickets/80 sprints ; cette
    version référence chaque ticket une seule fois quel que soit le
    nombre de sprints.
    """
    columns = ["Sprint", "Nb tickets ré-estimés"]
    if tickets_df.empty or sprint_directory.empty or "Sprint" not in tickets_df.columns:
        return pd.DataFrame(columns=columns)

    story_points_field = config.get("story_points_field")
    extra_names = config.get("story_points_changelog_field_names")

    # Dictionnaires natifs plutôt que .loc répété (voir la même note dans
    # compute_reestimation_table, juste au-dessus dans ce fichier).
    t_dev_by_ticket = tickets_df.set_index("Ticket")["Date début dev retenue"].to_dict()
    t_dev_end_by_ticket = tickets_df.set_index("Ticket")["Date fin dev"].to_dict()
    sprint_by_ticket = tickets_df.set_index("Ticket")["Sprint"].to_dict()

    counts_by_sprint: Dict[str, int] = {}
    for issue in issues:
        ticket_key = issue.get("key")
        if ticket_key not in t_dev_by_ticket:
            continue  # hors du périmètre filtré actuel

        t_dev = t_dev_by_ticket[ticket_key]
        t_dev_end = t_dev_end_by_ticket[ticket_key]
        sprint_name = sprint_by_ticket[ticket_key]
        if pd.isna(t_dev) or pd.isna(t_dev_end) or pd.isna(sprint_name):
            continue

        all_changes = extract_story_points_changes(issue, story_points_field, extra_names)
        changes_during_dev = [
            c for c in all_changes if c["date"] is not None and t_dev <= c["date"] <= t_dev_end
        ]

        if len(changes_during_dev) >= min_changes:
            counts_by_sprint[sprint_name] = counts_by_sprint.get(sprint_name, 0) + 1

    rows = [
        {"Sprint": sprint_name, "Nb tickets ré-estimés": counts_by_sprint.get(sprint_name, 0)}
        for sprint_name in sprint_directory["Sprint"]
    ]
    return pd.DataFrame(rows, columns=columns)
