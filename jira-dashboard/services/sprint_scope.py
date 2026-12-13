"""
services/sprint_scope.py
========================
Périmètre d'un sprint d'après l'historique (engagé, ajouté, retiré, statut à la fin du sprint), annuaire des sprints et indicateurs d'un sprint.
Extrait de services/sprint.py (allègement) ; services/sprint.py réexporte ces noms : les imports existants restent valides.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple
import pandas as pd
from services.metrics import parse_jira_date
from services.sprint_membership import all_sprint_details, membership
from services.jira_fields import now_local
from services.sprint_history import get_team_capacity_days


def compute_business_days(start: Optional[pd.Timestamp], end: Optional[pd.Timestamp]) -> Optional[int]:
    """
    Nombre de jours ouvrés (lundi-vendredi) entre deux dates, bornes
    incluses — utilisé comme approximation des "jours de dev disponibles"
    dans un sprint. N'exclut pas les jours fériés (non connus par l'app,
    variables selon le pays/l'entreprise) : une approximation raisonnable,
    à ajuster manuellement si votre organisation a beaucoup de jours
    fériés/RTT sur la période.
    """
    if start is None or end is None or pd.isna(start) or pd.isna(end) or end < start:
        return None
    days = pd.bdate_range(start.normalize(), end.normalize())
    return len(days)


def _effective_story_points(df: pd.DataFrame) -> pd.Series:
    """
    Story Points en excluant les sous-tâches : si des Story Points sont
    renseignés sur une sous-tâche, ils doublonneraient ceux déjà comptés
    sur le ticket parent (Story/Task), faussant tout total ou moyenne de
    vélocité à la hausse. Détection via le flag booléen Jira natif
    "Est sous-tâche" (issuetype.subtask), pas le nom du type.
    """
    if "Story Points" not in df.columns:
        return pd.Series(0.0, index=df.index)

    sp = df["Story Points"].fillna(0)
    if "Est sous-tâche" in df.columns:
        sp = sp.where(~df["Est sous-tâche"].fillna(False), 0.0)
    return sp


# Un ticket compte comme terminé dans un sprint s'il était dans un statut de
# closing_statuses À LA DATE DE FIN du sprint (clôture, sinon fin prévue), d'après
# l'historique des transitions — comme le rapport de sprint de Jira. Auparavant
# le statut ACTUEL était utilisé : un ticket terminé après la fin du sprint mais
# resté rattaché comptait pour ce sprint, et un ticket rouvert depuis n'y
# comptait plus. Pour un sprint pas encore terminé, le statut actuel reste utilisé.
def status_at(transitions: Optional[List[Dict[str, Any]]], when: pd.Timestamp, current_status: Any) -> Any:
    """Statut du ticket à l'instant `when`, d'après ses transitions triées par date."""
    if not transitions:
        return current_status
    status = None
    for t in transitions:
        ts = t.get("timestamp")
        if ts is None or pd.isna(ts) or ts > when:
            break
        status = t.get("to_status")
    if status is None:
        # Aucune transition avant `when` : statut d'origine (avant la première transition).
        return transitions[0].get("from_status") or current_status
    return status


def sprint_end_date(sprint_row: Any) -> Optional[pd.Timestamp]:
    """Date de fin effective d'un sprint : clôture, sinon fin prévue (None si inconnue)."""
    if sprint_row is None:
        return None
    end = sprint_row.get("Date clôture")
    if end is None or pd.isna(end):
        end = sprint_row.get("Date fin")
    return None if end is None or pd.isna(end) else pd.Timestamp(end)


def done_at_sprint_end(
    tickets: pd.DataFrame, sprint_end: Optional[pd.Timestamp], closing_statuses: List[str],
    now: Optional[pd.Timestamp] = None,
) -> pd.Series:
    """Masque des tickets terminés à la fin du sprint (statut actuel si le sprint n'est pas fini)."""
    now = now if now is not None else now_local()
    if sprint_end is None or sprint_end > now or "_transitions" not in tickets.columns:
        return tickets["Statut"].isin(closing_statuses)
    closing = set(closing_statuses)
    return pd.Series(
        [status_at(tr, sprint_end, st) in closing for tr, st in zip(tickets["_transitions"], tickets["Statut"])],
        index=tickets.index,
    )


def sprint_scope(
    tickets_df: pd.DataFrame,
    sprint_name: str,
    sprint_start: Optional[pd.Timestamp],
    sprint_end: Optional[pd.Timestamp],
    now: Optional[pd.Timestamp] = None,
) -> Tuple[pd.DataFrame, Optional[pd.Series], pd.Series]:
    """
    Tickets d'un sprint d'après l'HISTORIQUE du champ Sprint (colonne _sprint_timeline) :
    (tickets présents dans le sprint à un moment entre son démarrage et sa fin,
     masque « dans le sprint au démarrage » (None sans historique : l'appelant garde
     l'approximation par date de création), masque « dans le sprint à la fin »).
    Pour un sprint en cours, la fin est « maintenant ». Sans historique (ancienne
    donnée), repli sur le sprint ACTUEL du ticket.
    """
    now = now if now is not None else now_local()
    current = tickets_df["Sprint"] == sprint_name
    if "_sprint_timeline" not in tickets_df.columns:
        subset = tickets_df[current]
        return subset, None, pd.Series(True, index=subset.index)
    end = sprint_end if sprint_end is not None and pd.notna(sprint_end) and sprint_end <= now else now
    start = sprint_start if sprint_start is not None and pd.notna(sprint_start) and sprint_start <= now else None
    triples = [
        membership(tl, sprint_name, start, end) if isinstance(tl, list) else (False, False, False)
        for tl in tickets_df["_sprint_timeline"]
    ]
    at_start = pd.Series([t[0] for t in triples], index=tickets_df.index)
    during = pd.Series([t[1] for t in triples], index=tickets_df.index)
    at_end = pd.Series([t[2] for t in triples], index=tickets_df.index)
    # Sécurité : un ticket dont le sprint ACTUEL est celui-ci y était à la fin (un sprint clos
    # ne change plus), même si l'historique ne permet pas de le retrouver (nom ambigu).
    at_end = at_end | current
    during = during | current
    subset = tickets_df[during]
    return subset, (at_start[during] if start is not None else None), at_end[during]


def build_sprint_directory(issues: List[Dict[str, Any]], sprint_field: str) -> pd.DataFrame:
    """
    Un annuaire des sprints distincts rencontrés dans les tickets chargés :
    nom, état (active/closed/future), date de début, date de fin prévue,
    date de clôture réelle, objectif.
    """
    columns = ["Sprint", "État", "Date début", "Date fin", "Date clôture", "Objectif"]
    sprints: Dict[str, Dict[str, Any]] = {}

    for issue in issues:
        raw = (issue.get("fields") or {}).get(sprint_field)
        # TOUS les sprints du ticket (pas seulement le dernier) : un sprint dont tous les tickets
        # ont été reportés au suivant n'apparaissait sinon pas dans l'annuaire.
        for details in all_sprint_details(raw):
            if details["name"] not in sprints:
                sprints[details["name"]] = details

    if not sprints:
        return pd.DataFrame(columns=columns)

    rows = []
    for name, d in sprints.items():
        rows.append(
            {
                "Sprint": name,
                "État": d.get("state") or "Inconnu",
                "Date début": parse_jira_date(d.get("start_date")),
                "Date fin": parse_jira_date(d.get("end_date")),
                "Date clôture": parse_jira_date(d.get("complete_date")),
                "Objectif": d.get("goal") or "",
            }
        )

    df = pd.DataFrame(rows, columns=columns)
    return df.sort_values("Date début", na_position="last").reset_index(drop=True)


def compute_sprint_kpis(
    tickets_df: pd.DataFrame,
    sprint_directory: pd.DataFrame,
    sprint_name: str,
    config: Dict[str, Any],
) -> Dict[str, Any]:
    """
    KPIs "committed vs completed" pour UN sprint sélectionné : Story Points
    engagés au démarrage, ajoutés en cours de route, terminés, non commencés,
    non terminés (spillover). Voir la note méthodologique en tête de module
    pour la définition exacte de "engagé au démarrage".

    Inclut aussi deux notions de "temps disponible", volontairement
    distinctes :
    - "jours_ouvres" : jours ouvrés (lun-ven) du calendrier entre début et
      fin/clôture du sprint — ne dit RIEN sur la taille de l'équipe.
    - "jours_dev_disponibles" (jours-développeur) : jours_ouvres × nombre
      de développeurs sur ce sprint. Jira ne connaît PAS le nombre de
      développeurs (aucun champ ne le trace), donc cette valeur nécessite
      une saisie manuelle via save_team_size() — reste None tant qu'elle
      n'a pas été renseignée pour ce sprint, plutôt que de deviner un
      nombre arbitraire. La célérité rapportée aux jours-développeur (et
      non aux seuls jours ouvrés) est la vraie mesure de capacité par
      développeur : sans elle, une équipe qui grossit verrait sa "célérité
      par jour" artificiellement gonflée alors que la productivité
      individuelle n'a pas changé.
    """
    empty_result = {
        "sprint_info": None,
        "nb_tickets": 0,
        "sp_total": 0.0,
        "sp_engage": 0.0,
        "sp_ajoute": 0.0,
        "sp_termine": 0.0,
        "sp_non_termine": 0.0,
        "sp_retire": 0.0,
        "nb_retire": 0,
        "sp_non_commence": 0.0,
        "nb_non_commence": 0,
        "jours_ouvres": None,
        "jours_dev_disponibles": None,
        "celerite_points_jour_dev": None,
        "celerite_tickets_jour_dev": None,
        "tickets_non_termines": pd.DataFrame(),
        "tickets_sprint": pd.DataFrame(),
    }

    sprint_row = sprint_directory[sprint_directory["Sprint"] == sprint_name]
    sprint_info = sprint_row.iloc[0].to_dict() if not sprint_row.empty else None
    sprint_start = sprint_info.get("Date début") if sprint_info else None
    sprint_end = sprint_end_date(sprint_info)

    # Tickets passés par le sprint (historique du champ Sprint), et qui y étaient au
    # démarrage / à la fin — voir sprint_scope.
    sprint_tickets, at_start_mask, at_end_mask = sprint_scope(tickets_df, sprint_name, sprint_start, sprint_end)
    sprint_tickets = sprint_tickets.copy()
    if sprint_tickets.empty:
        return empty_result

    closing_statuses = config.get("closing_statuses", [])

    sp_col = _effective_story_points(sprint_tickets)

    if at_start_mask is not None:
        # Historique disponible : « engagé » = présent dans le sprint à son démarrage.
        engage_mask = at_start_mask
    elif sprint_start is not None and pd.notna(sprint_start):
        # Comparaison au niveau du JOUR calendaire (pas de l'heure exacte) :
        # un ticket créé le jour même du démarrage du sprint (ex: pendant la
        # planification) doit compter comme "engagé au démarrage", même s'il
        # a été créé quelques heures après l'horodatage exact de début.
        engage_mask = sprint_tickets["Date création"].dt.normalize() <= sprint_start.normalize()
    else:
        # Pas de date de début connue pour ce sprint : on considère tout
        # comme "engagé" plutôt que de risquer un résultat trompeur.
        engage_mask = pd.Series(True, index=sprint_tickets.index)

    # Terminé = encore dans le sprint à la fin ET terminé à cette date ; retiré = sorti du sprint
    # avant sa fin (ni terminé ni « non terminé » de ce sprint).
    is_closed = done_at_sprint_end(sprint_tickets, sprint_end, closing_statuses) & at_end_mask
    removed_mask = ~at_end_mask

    # "Non commencé" (distinct de "non terminé") : le développement n'avait
    # pas démarré à la fin du sprint — plus actionnable en rétro que le
    # simple "non terminé", qui mélange "en cours" et "jamais commencé".
    not_started_mask = pd.Series(False, index=sprint_tickets.index)
    if "Date début dev retenue" in sprint_tickets.columns:
        dev_start = sprint_tickets["Date début dev retenue"]
        started = dev_start.notna()
        if sprint_end is not None and pd.notna(sprint_end) and pd.Timestamp(sprint_end) <= now_local():
            started = started & (dev_start <= pd.Timestamp(sprint_end))
        not_started_mask = ~started & ~is_closed & ~removed_mask

    tickets_non_termines = sprint_tickets[~is_closed & ~removed_mask]

    jours_ouvres = compute_business_days(sprint_start, sprint_end)
    jours_dev = get_team_capacity_days(sprint_name)

    sp_termine = round(float(sp_col[is_closed].sum()), 1)
    nb_tickets_termines = int(is_closed.sum())

    celerite_points_jd = None
    celerite_tickets_jd = None
    if jours_dev and jours_dev > 0:
        celerite_points_jd = round(sp_termine / jours_dev, 2)
        celerite_tickets_jd = round(nb_tickets_termines / jours_dev, 2)

    result = {
        "sprint_info": sprint_info,
        "nb_tickets": len(sprint_tickets),
        "sp_total": round(float(sp_col.sum()), 1),
        "sp_engage": round(float(sp_col[engage_mask].sum()), 1),
        "sp_ajoute": round(float(sp_col[~engage_mask].sum()), 1),
        "sp_termine": sp_termine,
        "sp_non_termine": round(float(sp_col[~is_closed & ~removed_mask].sum()), 1),
        "sp_retire": round(float(sp_col[removed_mask].sum()), 1),
        "nb_retire": int(removed_mask.sum()),
        "sp_non_commence": round(float(sp_col[not_started_mask].sum()), 1),
        "nb_non_commence": int(not_started_mask.sum()),
        "jours_ouvres": jours_ouvres,
        "jours_dev_disponibles": jours_dev,
        "celerite_points_jour_dev": celerite_points_jd,
        "celerite_tickets_jour_dev": celerite_tickets_jd,
        "tickets_non_termines": tickets_non_termines,
        "tickets_sprint": sprint_tickets,
    }
    return result
