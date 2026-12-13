"""
services/sprint_history.py
==========================
Données de sprint saisies À LA MAIN (objectif atteint, nombre de développeurs,
jours-développeur, célérités de référence), persistées dans
sprint_goals_history.yaml. Extrait de services/sprint.py, qui réexporte ces noms.
"""

from __future__ import annotations

import re
from typing import Any, Dict, List, Optional

import pandas as pd
import yaml

from services.paths import history_path as _history_path

GOALS_HISTORY_PATH = _history_path("sprint_goals_history.yaml")


# ---------------------------------------------------------------------
# Données manuelles par sprint (objectif atteint, nombre de développeurs)
# ---------------------------------------------------------------------
# Contrairement aux autres KPIs de ce module, certaines informations ne
# sont PAS des données que Jira connaît : l'atteinte de l'objectif est un
# jugement humain, et le nombre de développeurs sur un sprint n'est tracé
# nulle part dans Jira (Jira ne sait pas qui "est développeur" ni combien
# de personnes travaillent sur le sprint à un instant donné — seulement
# qui est assigné à quel ticket). Ces champs sont donc saisis manuellement
# par l'équipe et persistés en YAML, avec historique — même principe que
# l'auto-évaluation de maturité (services/maturity.py). Un seul fichier,
# plusieurs champs par sprint : save_sprint_manual_data() fusionne ses
# arguments dans l'enregistrement existant plutôt que de l'écraser, pour
# que saisir le nombre de développeurs n'efface pas l'objectif atteint
# déjà renseigné (et inversement).
def load_sprint_manual_data() -> Dict[str, Dict[str, Any]]:
    """Charge toutes les données manuelles saisies par sprint."""
    if not GOALS_HISTORY_PATH.exists():
        return {}
    with open(GOALS_HISTORY_PATH, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)
    if not data or "sprints" not in data:
        return {}
    return data["sprints"] or {}


def save_sprint_manual_data(sprint_name: str, **updates: Any) -> None:
    """
    Enregistre (ou met à jour) des champs manuels pour un sprint donné,
    en FUSIONNANT avec l'enregistrement existant plutôt qu'en l'écrasant
    (ex: mettre à jour le nombre de développeurs ne doit pas effacer
    l'objectif atteint déjà saisi précédemment, et inversement).

    Préserve aussi les AUTRES clés de premier niveau du fichier (ex:
    "celerite_reference") : ce fichier YAML porte plusieurs types de
    données manuelles au-delà des seuls sprints individuels, réécrire
    aveuglément {"sprints": ...} effacerait le reste.
    """
    data: Dict[str, Any] = {}
    if GOALS_HISTORY_PATH.exists():
        with open(GOALS_HISTORY_PATH, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f) or {}

    history = data.get("sprints") or {}
    record = dict(history.get(sprint_name, {}))
    record.update({k: v for k, v in updates.items() if v is not None})
    record["date_saisie"] = pd.Timestamp.now().strftime("%Y-%m-%d %H:%M")
    history[sprint_name] = record
    data["sprints"] = history

    GOALS_HISTORY_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(GOALS_HISTORY_PATH, "w", encoding="utf-8") as f:
        yaml.safe_dump(data, f, allow_unicode=True, sort_keys=False)


def sprint_sort_key(name: str):
    """Clé de tri chronologique par numéro de sprint dans le nom ("... Sprint 27"), préfixe d'abord."""
    m = re.search(r"(\d+)\s*$", str(name))
    return (re.sub(r"\s*\d+\s*$", "", str(name)).strip().lower(), int(m.group(1)) if m else 10**9, str(name))


def build_capacity_table(velocity_df: pd.DataFrame) -> pd.DataFrame:
    """
    Tableau de saisie groupée : un sprint par ligne (ordre chronologique) avec SP / tickets terminés
    (lecture seule) et les jours-développeur / effectif déjà saisis (modifiables).
    Colonnes : Sprint, État, SP terminés, Nb tickets terminés, Jours-développeur, Nb développeurs.
    """
    columns = ["Sprint", "État", "SP terminés", "Nb tickets terminés", "Jours-développeur", "Nb développeurs"]
    if velocity_df is None or velocity_df.empty:
        return pd.DataFrame(columns=columns)
    manual = load_sprint_manual_data()
    rows = []
    for _, r in velocity_df.iterrows():
        rec = manual.get(r["Sprint"], {}) or {}
        rows.append({
            "Sprint": r["Sprint"], "État": r.get("État"), "SP terminés": r.get("SP terminés"),
            "Nb tickets terminés": r.get("Nb tickets terminés"),
            "Jours-développeur": rec.get("jours_dev_total"), "Nb développeurs": rec.get("nb_developpeurs"),
        })
    out = pd.DataFrame(rows, columns=columns)
    out["_k"] = out["Sprint"].map(sprint_sort_key)
    return out.sort_values("_k").drop(columns="_k").reset_index(drop=True)


def save_capacities_bulk(table: pd.DataFrame) -> int:
    """
    Enregistre en UNE écriture les jours-développeur / effectifs saisis dans `table` (colonnes Sprint,
    Jours-développeur, Nb développeurs). Les cellules vides ne modifient rien ; les enregistrements
    et clés existants (objectif atteint, références de célérité...) sont conservés.
    Retourne le nombre de sprints réellement modifiés.
    """
    data: Dict[str, Any] = {}
    if GOALS_HISTORY_PATH.exists():
        with open(GOALS_HISTORY_PATH, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f) or {}
    history = data.get("sprints") or {}
    now = pd.Timestamp.now().strftime("%Y-%m-%d %H:%M")
    changed = 0
    for _, row in table.iterrows():
        updates: Dict[str, Any] = {}
        jd, nb = row.get("Jours-développeur"), row.get("Nb développeurs")
        if pd.notna(jd) and float(jd) > 0:
            updates["jours_dev_total"] = float(jd)
        if pd.notna(nb) and float(nb) > 0:
            updates["nb_developpeurs"] = int(nb) if float(nb).is_integer() else float(nb)
        record = dict(history.get(row["Sprint"], {}))
        if not updates or all(record.get(k) == v for k, v in updates.items()):
            continue
        record.update(updates)
        record["date_saisie"] = now
        history[row["Sprint"]] = record
        changed += 1
    if changed:
        data["sprints"] = history
        GOALS_HISTORY_PATH.parent.mkdir(parents=True, exist_ok=True)
        with open(GOALS_HISTORY_PATH, "w", encoding="utf-8") as f:
            yaml.safe_dump(data, f, allow_unicode=True, sort_keys=False)
    return changed


def get_sprint_manual_data(sprint_name: str) -> Optional[Dict[str, Any]]:
    """Toutes les données manuelles existantes pour un sprint donné, ou None si jamais renseignées."""
    return load_sprint_manual_data().get(sprint_name)


def save_goal_achievement(sprint_name: str, atteint: bool, commentaire: str = "") -> None:
    """Enregistre (ou met à jour) la saisie "objectif atteint" pour un sprint donné."""
    save_sprint_manual_data(sprint_name, atteint=bool(atteint), commentaire=commentaire or "")


def get_goal_achievement(sprint_name: str) -> Optional[Dict[str, Any]]:
    """Saisie existante pour un sprint donné (objectif atteint), ou None si jamais renseignée."""
    record = get_sprint_manual_data(sprint_name)
    if record is None or "atteint" not in record:
        return None
    return record


# ---------------------------------------------------------------------
# Célérité de référence (points de départ manuels pour les sprints futurs)
# ---------------------------------------------------------------------
# Cas d'usage : juste après un changement d'équipe important (montée en
# charge, réorganisation), l'historique existant ne reflète plus le rythme
# réel — mais attendre 5 sprints clôturés pour avoir une moyenne glissante
# fiable (voir compute_average_celerity) retarde d'autant la capacité
# suggérée. Une référence manuelle permet de fixer un point de départ
# explicite : "à partir du sprint X, utilise CETTE célérité comme base".
#
# PLUSIEURS références peuvent coexister (liste, pas une valeur unique) :
# si l'équipe change une deuxième fois plus tard, ajouter une nouvelle
# référence à partir d'un sprint plus récent NE DOIT PAS effacer la
# précédente ni changer ce qu'elle suggérait pour SA propre fenêtre de
# sprints — chaque référence reste valable du sprint où elle démarre
# jusqu'au sprint juste avant le démarrage de la référence suivante (ou
# jusqu'à la fin s'il n'y en a pas d'autre après). Revenir consulter un
# sprint passé donne donc toujours la même suggestion qu'au moment où
# elle a été montrée à l'équipe pour sa planification, même après l'ajout
# d'une référence plus récente.
#
# Important : ces références ne modifient JAMAIS la célérité déjà
# calculée des sprints passés (toujours dérivée de leurs propres données
# réelles, visible dans le tableau "Velocity au fil des sprints") — elles
# influencent UNIQUEMENT la suggestion de capacité.
def _load_celerite_references() -> List[Dict[str, Any]]:
    if not GOALS_HISTORY_PATH.exists():
        return []
    with open(GOALS_HISTORY_PATH, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f) or {}

    # Compatibilité ascendante : une version antérieure de cette
    # fonctionnalité stockait une référence UNIQUE sous la clé
    # "celerite_reference" (singulier). Si trouvée, elle est traitée
    # comme la première entrée de la liste plutôt que perdue.
    if "celerite_references" in data:
        return data["celerite_references"] or []
    single = data.get("celerite_reference")
    return [single] if single else []


def _save_celerite_references(references: List[Dict[str, Any]]) -> None:
    data: Dict[str, Any] = {}
    if GOALS_HISTORY_PATH.exists():
        with open(GOALS_HISTORY_PATH, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f) or {}

    data.setdefault("sprints", {})
    data.pop("celerite_reference", None)  # migre définitivement vers le pluriel
    data["celerite_references"] = references

    GOALS_HISTORY_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(GOALS_HISTORY_PATH, "w", encoding="utf-8") as f:
        yaml.safe_dump(data, f, allow_unicode=True, sort_keys=False)


def save_celerite_reference(
    sprint_depart: str,
    celerite_points_jour_dev: float,
    celerite_tickets_jour_dev: Optional[float] = None,
) -> None:
    """
    Enregistre une célérité de référence à utiliser pour les sprints à
    partir de `sprint_depart` (inclus). S'AJOUTE aux références déjà
    existantes plutôt que de les remplacer — sauf si une référence pour
    ce MÊME sprint de départ existe déjà, auquel cas elle est mise à jour
    (permet de corriger une saisie sans dupliquer). Les autres références
    (portant sur d'autres sprints de départ) restent inchangées et
    continuent de s'appliquer à leur propre fenêtre.
    """
    references = _load_celerite_references()
    new_entry = {
        "sprint_depart": sprint_depart,
        "celerite_points_jour_dev": float(celerite_points_jour_dev),
        "celerite_tickets_jour_dev": (
            float(celerite_tickets_jour_dev) if celerite_tickets_jour_dev is not None else None
        ),
        "date_saisie": pd.Timestamp.now().strftime("%Y-%m-%d %H:%M"),
    }
    references = [r for r in references if r.get("sprint_depart") != sprint_depart]
    references.append(new_entry)
    _save_celerite_references(references)


def get_celerite_references() -> List[Dict[str, Any]]:
    """Toutes les célérités de référence enregistrées, dans leur ordre de saisie."""
    return _load_celerite_references()


def clear_celerite_reference(sprint_depart: str) -> None:
    """
    Supprime UNE SEULE célérité de référence (celle dont le sprint de
    départ est `sprint_depart`), laissant les autres intactes — retirer
    une référence spécifique ne doit pas affecter celles portant sur
    d'autres sprints de départ.
    """
    references = _load_celerite_references()
    references = [r for r in references if r.get("sprint_depart") != sprint_depart]
    _save_celerite_references(references)


def resolve_celerite_for_target(
    target_sprint: str,
    sprint_directory: pd.DataFrame,
    avg_celerite: Dict[str, Optional[float]],
) -> Dict[str, Any]:
    """
    Choisit quelle célérité utiliser pour suggérer la capacité du sprint
    `target_sprint` : parmi toutes les références manuelles enregistrées,
    la PLUS RÉCENTE dont le sprint de départ est À PARTIR duquel
    `target_sprint` se situe (inclus, dans l'ordre chronologique de
    l'annuaire) — pas simplement "la dernière saisie", mais celle dont la
    fenêtre couvre réellement ce sprint. Si aucune référence ne couvre
    `target_sprint` (target antérieur à toutes les références, ou aucune
    référence saisie), replie sur la moyenne glissante (`avg_celerite`,
    voir compute_average_celerity).

    Exemple : référence A à partir du Sprint 4, référence B à partir du
    Sprint 8. Le Sprint 5 utilise A (B ne le couvre pas, son départ est
    plus tard). Le Sprint 9 utilise B (la plus récente à le couvrir). Le
    Sprint 2 n'utilise aucune des deux (avant les deux), donc la moyenne
    glissante.

    Retourne un dict au même format que compute_average_celerity, plus la
    clé "source" pour que l'interface puisse l'afficher clairement.
    """
    fallback = {**avg_celerite, "source": "moyenne glissante"}

    references = get_celerite_references()
    if not references or sprint_directory is None or sprint_directory.empty:
        return fallback

    order = list(sprint_directory["Sprint"])
    if target_sprint not in order:
        return fallback
    target_pos = order.index(target_sprint)

    # Parmi les références dont le sprint de départ est CONNU dans
    # l'annuaire et couvre target_sprint (départ <= target), on garde
    # celle dont le départ est le plus TARDIF (la plus récente à
    # s'appliquer à ce sprint précis).
    candidates = []
    for ref in references:
        sprint_depart = ref.get("sprint_depart")
        if sprint_depart in order and order.index(sprint_depart) <= target_pos:
            candidates.append((order.index(sprint_depart), ref))

    if not candidates:
        return fallback

    _, best_reference = max(candidates, key=lambda c: c[0])
    return {
        "celerite_points_jour_dev": best_reference.get("celerite_points_jour_dev"),
        "celerite_tickets_jour_dev": best_reference.get("celerite_tickets_jour_dev"),
        "source": f"référence manuelle (à partir de {best_reference.get('sprint_depart')})",
    }


def save_team_capacity_days(sprint_name: str, jours_dev_total: float) -> None:
    """
    Enregistre (ou met à jour) le nombre TOTAL de jours-développeur
    disponibles pour un sprint donné — saisi directement, PAS calculé en
    multipliant un nombre de développeurs par les jours ouvrés du sprint.

    Ce choix de conception est volontaire : "nombre de développeurs × jours
    ouvrés" suppose implicitement que tous les développeurs sont
    disponibles à 100% sur toute la durée du sprint, ce qui est rarement le
    cas (congés, absences, temps partiel, arrivée/départ en cours de
    sprint). Saisir directement le total réel de jours-développeur (ex:
    "on est 5 dans l'équipe mais avec les congés ça fait 21 jours-dev
    plutôt que 25") absorbe naturellement ces écarts sans calcul
    intermédiaire trompeur.
    """
    save_sprint_manual_data(sprint_name, jours_dev_total=float(jours_dev_total))


def get_team_capacity_days(sprint_name: str) -> Optional[float]:
    """Nombre total de jours-développeur saisi pour un sprint donné, ou None si jamais renseigné."""
    record = get_sprint_manual_data(sprint_name)
    if record is None or "jours_dev_total" not in record:
        return None
    return record["jours_dev_total"]
