"""
services/sprint_velocity.py
===========================
Vélocité, célérité par jour-développeur, comparaison entre sprints et capacité suggérée.
Extrait de services/sprint.py (allègement) ; services/sprint.py réexporte ces noms : les imports existants restent valides.
"""

from __future__ import annotations

from typing import Any, Dict, Optional
import pandas as pd
from services.jira_fields import now_local
from services.sprint_scope import _effective_story_points, compute_business_days, done_at_sprint_end, sprint_end_date, sprint_scope
from services.sprint_history import get_team_capacity_days


def compute_velocity_trend(
    tickets_df: pd.DataFrame,
    sprint_directory: pd.DataFrame,
    config: Dict[str, Any],
) -> pd.DataFrame:
    """
    Story Points terminés par sprint (velocity), et Story Points totaux du
    sprint, ordonnés chronologiquement (par date de début de sprint).

    Inclut deux notions de "temps disponible", volontairement distinctes :
    jours ouvrés (calendaire, toujours calculable) et jours-développeur
    (jours ouvrés × nombre de développeurs saisi manuellement pour ce
    sprint via save_team_size() — Jira ne connaît pas cette donnée, elle
    reste vide tant qu'elle n'a pas été renseignée). La célérité par
    jour-développeur est la seule des deux comparable entre deux sprints
    dont la taille d'équipe a changé.
    """
    columns = [
        "Sprint",
        "État",
        "SP terminés",
        "SP total",
        "Nb tickets terminés",
        "Nb tickets total",
        "Jours ouvrés",
        "Jours-développeur",
        "Célérité (pts/j-dev)",
        "Célérité (tickets/j-dev)",
    ]
    if tickets_df.empty or sprint_directory.empty:
        return pd.DataFrame(columns=columns)

    closing_statuses = config.get("closing_statuses", [])

    # Pré-filtre : seuls les tickets dont l'historique mentionne au moins un sprint sont examinés.
    if "_sprint_timeline" in tickets_df.columns:
        mentions = tickets_df["_sprint_timeline"].map(
            lambda tl: bool(tl) and any(sprints for _, sprints in tl) if isinstance(tl, list) else False)
        candidates = tickets_df[mentions | tickets_df["Sprint"].notna()]
    else:
        candidates = tickets_df

    rows = []
    for _, sprint_row in sprint_directory.iterrows():
        sprint_name = sprint_row["Sprint"]
        # Tickets dans le sprint à sa fin (historique du champ Sprint, voir sprint_scope).
        scope, _, at_end = sprint_scope(candidates, sprint_name, sprint_row.get("Date début"), sprint_end_date(sprint_row))
        subset = scope[at_end]
        if subset.empty:
            continue

        sp_col = _effective_story_points(subset)
        is_closed = done_at_sprint_end(subset, sprint_end_date(sprint_row), closing_statuses)

        sp_termine = round(float(sp_col[is_closed].sum()), 1)
        nb_tickets_termines = int(is_closed.sum())

        sprint_end = sprint_row.get("Date clôture")
        if sprint_end is None or pd.isna(sprint_end):
            sprint_end = sprint_row.get("Date fin")

        jours_ouvres = compute_business_days(sprint_row.get("Date début"), sprint_end)
        jours_dev = get_team_capacity_days(sprint_name)

        celerite_points_jd = round(sp_termine / jours_dev, 2) if jours_dev and jours_dev > 0 else None
        celerite_tickets_jd = round(nb_tickets_termines / jours_dev, 2) if jours_dev and jours_dev > 0 else None

        rows.append(
            {
                "Sprint": sprint_name,
                "État": sprint_row.get("État"),
                "SP terminés": sp_termine,
                "SP total": round(float(sp_col.sum()), 1),
                "Nb tickets terminés": nb_tickets_termines,
                "Nb tickets total": len(subset),
                "Jours ouvrés": jours_ouvres,
                "Jours-développeur": jours_dev,
                "Célérité (pts/j-dev)": celerite_points_jd,
                "Célérité (tickets/j-dev)": celerite_tickets_jd,
            }
        )

    result = pd.DataFrame(rows, columns=columns)
    # Conserve l'ordre chronologique de l'annuaire (déjà trié par date de début)
    order = list(sprint_directory["Sprint"])
    result["_ordre"] = result["Sprint"].apply(lambda s: order.index(s) if s in order else len(order))
    return result.sort_values("_ordre").drop(columns="_ordre").reset_index(drop=True)


def _closed_sprints_mask(
    velocity_df: pd.DataFrame, sprint_directory: Optional[pd.DataFrame] = None
) -> pd.Series:
    """
    Détermine quels sprints (lignes de `velocity_df`) sont considérés
    terminés — voir la docstring de compute_average_velocity pour le
    raisonnement complet. Factorisé pour être réutilisé par
    compute_average_velocity ET compute_average_celerity, qui partagent
    exactement le même critère de "sprint terminé".
    """
    is_closed = pd.Series(False, index=velocity_df.index)

    if "État" in velocity_df.columns:
        is_closed = is_closed | (
            velocity_df["État"].fillna("").astype(str).str.strip().str.lower() == "closed"
        )

    if sprint_directory is not None and not sprint_directory.empty:
        cloture_by_sprint = sprint_directory.set_index("Sprint")["Date clôture"].to_dict()
        fin_by_sprint = sprint_directory.set_index("Sprint")["Date fin"].to_dict()
        now = now_local()

        for idx, row in velocity_df.iterrows():
            sprint_name = row["Sprint"]
            if sprint_name not in cloture_by_sprint:
                continue
            end_date = cloture_by_sprint[sprint_name]
            if pd.isna(end_date):
                end_date = fin_by_sprint[sprint_name]
            if pd.notna(end_date) and end_date < now:
                is_closed.loc[idx] = True

    return is_closed


def compute_average_velocity(
    velocity_df: pd.DataFrame,
    sprint_directory: Optional[pd.DataFrame] = None,
    window: int = 5,
) -> Optional[float]:
    """
    Moyenne de vélocité (SP terminés) calculée UNIQUEMENT sur les
    `window` DERNIERS sprints considérés comme terminés (lissée sur une
    fenêtre glissante, pas sur tout l'historique) — une équipe qui change
    dans le temps (montée en compétence, changement d'effectif, évolution
    du produit) doit voir sa moyenne refléter son rythme RÉCENT, pas être
    tirée par des sprints vieux de plusieurs mois qui ne représentent plus
    la réalité actuelle. Les sprints futurs (0 SP terminé par définition,
    puisqu'ils n'ont pas commencé) et le sprint actif en cours (résultat
    pas encore final) sont exclus, quelle que soit la fenêtre.

    Un sprint est considéré terminé si SOIT son état Jira vaut "closed"
    (comparaison insensible à la casse et aux espaces), SOIT (repli plus
    robuste, car le champ état peut être absent ou formaté différemment
    selon l'instance/le format Jira) sa date de fin/clôture est déjà
    passée. Ce second critère est le principal filet de sécurité : les
    dates sont plus fiablement extraites que le champ état brut.
    """
    if velocity_df.empty:
        return None

    closed = velocity_df[_closed_sprints_mask(velocity_df, sprint_directory)]
    if closed.empty:
        return None

    # velocity_df est déjà trié chronologiquement par l'appelant
    # (compute_velocity_trend) : .tail(window) prend donc bien les
    # `window` sprints clôturés les plus RÉCENTS, pas un échantillon
    # arbitraire.
    recent = closed.tail(window)

    return round(float(recent["SP terminés"].mean()), 1)


def compute_sprint_comparison(
    velocity_df: pd.DataFrame,
    sprint_directory: pd.DataFrame,
    sprint_name: str,
    window: int = 3,
) -> Dict[str, Any]:
    """
    Compare le sprint sélectionné aux `window` DERNIERS sprints CLÔTURÉS
    qui le PRÉCÈDENT chronologiquement (jamais les sprints suivants, même
    clôturés depuis : la question posée est "fait-on mieux ou moins bien
    qu'avant ce sprint", pas une moyenne sur tout l'historique autour).
    Le sprint sélectionné lui-même est TOUJOURS exclu de sa propre
    référence, même s'il est clôturé — sinon un sprint se comparerait
    partiellement à lui-même.

    Pour chaque métrique clé (SP terminés, Nb tickets terminés, Célérité
    pts/j-dev) : {valeur_actuelle, moyenne_precedente, delta, delta_pct}.
    `delta_pct` vaut None si la moyenne de référence est None ou nulle
    (une variation en % n'a pas de sens face à une base de zéro ou
    inconnue) — JAMAIS une division par zéro déguisée en 0% ou ∞.

    Retourne aussi `nb_sprints_reference` (combien de sprints précédents
    ont réellement pu être utilisés, qui peut être < `window` en début
    d'historique) : 0 -> aucune comparaison possible, à signaler plutôt
    qu'à masquer silencieusement.
    """
    empty: Dict[str, Any] = {"nb_sprints_reference": 0, "metriques": {}}
    if velocity_df.empty or sprint_name not in set(velocity_df["Sprint"]):
        return empty

    # velocity_df est déjà trié chronologiquement (voir compute_velocity_trend)
    ordered = velocity_df.reset_index(drop=True)
    position = ordered.index[ordered["Sprint"] == sprint_name][0]
    preceding = ordered.iloc[:position]
    if preceding.empty:
        return empty

    closed_mask = _closed_sprints_mask(preceding, sprint_directory)
    reference = preceding[closed_mask].tail(window)
    if reference.empty:
        return empty

    current_row = ordered.iloc[position]
    metriques: Dict[str, Dict[str, Optional[float]]] = {}
    for col in ["SP terminés", "Nb tickets terminés", "Célérité (pts/j-dev)"]:
        valeur_actuelle = current_row.get(col)
        ref_values = reference[col].dropna()
        moyenne_precedente = round(float(ref_values.mean()), 2) if not ref_values.empty else None

        delta = None
        delta_pct = None
        if valeur_actuelle is not None and pd.notna(valeur_actuelle) and moyenne_precedente is not None:
            delta = round(float(valeur_actuelle) - moyenne_precedente, 2)
            if moyenne_precedente != 0:
                delta_pct = round(delta / moyenne_precedente * 100, 1)

        metriques[col] = {
            "valeur_actuelle": None if valeur_actuelle is None or pd.isna(valeur_actuelle) else float(valeur_actuelle),
            "moyenne_precedente": moyenne_precedente,
            "delta": delta,
            "delta_pct": delta_pct,
        }

    return {"nb_sprints_reference": len(reference), "metriques": metriques}


def compute_average_celerity(
    velocity_df: pd.DataFrame,
    sprint_directory: Optional[pd.DataFrame] = None,
    window: int = 5,
) -> Dict[str, Optional[float]]:
    """
    Célérité moyenne calculée UNIQUEMENT sur les `window` DERNIERS sprints
    terminés (fenêtre glissante — même raisonnement que
    compute_average_velocity : le rythme récent de l'équipe est plus
    représentatif que l'ensemble de son historique).

    Célérité = points (ou tickets) terminés / jours-développeur. La moyenne par jour-développeur n'est calculable
    que sur les sprints CLÔTURÉS RÉCENTS pour lesquels le total de
    jours-développeur a été saisi manuellement (voir
    save_team_capacity_days()) — si aucun sprint récent clôturé n'a cette
    saisie, elle reste None : mieux vaut l'absence de valeur qu'une
    capacité suggérée basée sur une hypothèse non vérifiée.
    """
    empty = {
        "celerite_points_jour_dev": None,
        "celerite_tickets_jour_dev": None,
    }
    if velocity_df.empty or "Célérité (pts/j-dev)" not in velocity_df.columns:
        return empty

    closed = velocity_df[_closed_sprints_mask(velocity_df, sprint_directory)]
    if closed.empty:
        return empty

    closed = closed.tail(window)

    result = dict(empty)

    closed_jd = closed.dropna(subset=["Célérité (pts/j-dev)"])
    if not closed_jd.empty:
        result["celerite_points_jour_dev"] = round(float(closed_jd["Célérité (pts/j-dev)"].mean()), 2)
        result["celerite_tickets_jour_dev"] = round(float(closed_jd["Célérité (tickets/j-dev)"].mean()), 2)

    return result


def compute_suggested_capacity(
    avg_celerite: Dict[str, Optional[float]],
    jours_ouvres_cible: Optional[int],
    jours_dev_cible: Optional[float] = None,
) -> Dict[str, Any]:
    """
    Capacité idéale suggérée pour un sprint à venir : célérité (moyenne
    glissante ou référence manuelle, voir resolve_celerite_for_target)
    multipliée par le temps disponible dans le sprint ciblé.

    Base unique : le "jour-développeur" (tient compte du temps réellement
    disponible de l'équipe — absences, temps partiel inclus, puisque
    jours_dev_cible est saisi en jours-développeur totaux). Nécessite une
    célérité moyenne par jour-développeur ET un total de jours-développeur
    saisi pour le sprint ciblé ; sinon aucune suggestion (pas de repli sur
    les jours ouvrés, qui ignorent la taille de l'équipe).
    """
    result = {
        "capacite_points_suggeree": None,
        "capacite_tickets_suggeree": None,
        "methode": None,
    }

    celerite_points_jd = avg_celerite.get("celerite_points_jour_dev")
    celerite_tickets_jd = avg_celerite.get("celerite_tickets_jour_dev")

    if celerite_points_jd is not None and jours_dev_cible and jours_dev_cible > 0:
        result["capacite_points_suggeree"] = round(celerite_points_jd * jours_dev_cible, 1)
        result["capacite_tickets_suggeree"] = round(celerite_tickets_jd * jours_dev_cible, 1)
        result["methode"] = "jour-développeur"
        return result

    return result
