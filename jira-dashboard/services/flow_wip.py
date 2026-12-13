"""
services/flow_wip.py
====================
Travail en cours : diagramme de flux cumulé (bandes), âge du travail en cours (Aging WIP), alerte de WIP.
Extrait de services/flow.py (allègement) ; services/flow.py réexporte ces noms : les imports existants restent valides.
"""

from __future__ import annotations

from typing import Any, Dict, Optional
import pandas as pd
import streamlit as st
from services.df_fingerprint import HASH_FUNCS
from services.metrics import resolve_board_column
from services.jira_fields import now_local


@st.cache_data(hash_funcs=HASH_FUNCS, show_spinner=False)
def build_flow_bands(df: pd.DataFrame, freq: str = "D") -> pd.DataFrame:
    """
    Construit, pour chaque date de la période couverte par les tickets,
    le nombre de tickets dans chacune des 3 bandes : "À faire" (créé mais
    dev pas commencé), "En cours" (dev commencé, pas fermé), "Terminé".

    `freq` : "D" (jour) ou "W" (semaine), passé à pandas.date_range.

    Mis en cache : cette fonction parcourt CHAQUE JOUR de la période
    (potentiellement des centaines) × CHAQUE ticket, ce qui en fait la
    fonction la plus coûteuse de toute la page Flux (mesuré ~150ms sur
    2000 tickets) — largement supérieur au coût du hachage du DataFrame
    pour la clé de cache (~15ms), donc un gain net contrairement aux
    fonctions plus rapides de ce module (voir compute_time_per_status,
    volontairement PAS mis en cache pour les mêmes tickets une fois trop
    optimisée : le hachage coûterait alors plus cher que le calcul
    lui-même).
    """
    columns = ["Date", "À faire", "En cours", "Terminé"]
    if df.empty:
        return pd.DataFrame(columns=columns)

    created = pd.to_datetime(df["Date création"])
    dev = pd.to_datetime(df["Date début dev retenue"])
    closure = pd.to_datetime(df["Date fermeture"])

    valid = created.notna()
    if not valid.any():
        return pd.DataFrame(columns=columns)

    start = created[valid].min().normalize()
    end = now_local().normalize()
    if end < start:
        end = start

    date_range = pd.date_range(start, end, freq=freq)
    rows = []

    for d in date_range:
        exists_mask = valid & (created <= d)
        closed_mask = closure.notna() & (closure <= d)
        dev_started_mask = dev.notna() & (dev <= d)

        en_cours_mask = exists_mask & dev_started_mask & ~closed_mask
        a_faire_mask = exists_mask & ~dev_started_mask & ~closed_mask
        termine_mask = exists_mask & closed_mask

        rows.append(
            {
                "Date": d,
                "À faire": int(a_faire_mask.sum()),
                "En cours": int(en_cours_mask.sum()),
                "Terminé": int(termine_mask.sum()),
            }
        )

    return pd.DataFrame(rows)


def compute_aging_wip(
    df: pd.DataFrame,
    config: Dict[str, Any],
    column_lookup: Optional[Dict[str, str]] = None,
    group_label: str = "Statut",
    age_label: str = "Âge dans le statut (j)",
) -> pd.DataFrame:
    """
    Pour les tickets actuellement NON fermés, calcule depuis combien de
    temps ils n'ont pas changé de statut ("âge dans le statut courant").

    `column_lookup` (voir services.metrics.build_board_column_lookup) :
    si fourni, calcule plutôt l'âge dans la COLONNE de board courante —
    un ticket qui passe de "En cours de dev" à "Code Review", TOUS DEUX
    dans la colonne "En développement", ne voit PAS son âge repartir à
    zéro (contrairement à l'âge par statut) : seul un changement qui fait
    RÉELLEMENT changer de colonne remet le compteur à zéro. `group_label`
    renomme alors la colonne "Statut" du résultat (ex: "Colonne"), et sa
    valeur devient la colonne résolue plutôt que le statut brut ;
    `age_label` renomme similairement la colonne d'âge (ex: "Âge dans la
    colonne (j)") — par défaut, nom INCHANGÉ ("Âge dans le statut (j)")
    pour ne rien casser des usages existants de cette fonction.

    Utilise "_transitions" (déjà présent dans le DataFrame de KPI) pour
    trouver le dernier changement (de statut, ou de colonne si
    `column_lookup` est fourni) ; si le ticket n'en a jamais eu, on
    retombe sur sa date de création.
    """
    columns = ["Ticket", "Type", group_label, age_label, "Assigné", "Priorité"]
    if df.empty or "_transitions" not in df.columns:
        return pd.DataFrame(columns=columns)

    # Ni les tickets fermés NI les tickets annulés ne sont du travail en cours :
    # cancelled_statuses était pourtant lue nulle part, donc un ticket Annulé
    # remontait dans Aging WIP avec l'âge de sa dernière transition.
    # backlog_statuses : statuts « pas encore démarré » (TO DO, Open...) — un
    # ticket y est en attente, pas en cours : le compter noie les vrais travaux
    # en cours (constaté : ~80 % du « WIP » affiché était du backlog).
    closing_statuses = (
        set(config.get("closing_statuses", []) or [])
        | set(config.get("cancelled_statuses", []) or [])
        | set(config.get("backlog_statuses", []) or [])
        # suspended_statuses : travail mis en pause (Suspended, Suspendu...) —
        # pas du WIP actif ; case à cocher de la page pour les réinclure.
        | set(config.get("suspended_statuses", []) or [])
    )
    open_df = df[~df["Statut"].isin(closing_statuses)].copy()
    if open_df.empty:
        return pd.DataFrame(columns=columns)

    now = now_local()

    def _last_activity(row) -> pd.Timestamp:
        transitions = row.get("_transitions") or []
        if not column_lookup:
            if transitions:
                return max(t["timestamp"] for t in transitions)
            return row["Date création"]

        # Mode "par colonne" : ne retient que les transitions qui font
        # RÉELLEMENT changer de colonne (un aller-retour entre deux statuts
        # de la MÊME colonne ne doit pas rajeunir le ticket).
        changing = [
            t
            for t in transitions
            if resolve_board_column(t.get("from_status"), column_lookup)
            != resolve_board_column(t.get("to_status"), column_lookup)
        ]
        if changing:
            return max(t["timestamp"] for t in changing)
        return row["Date création"]

    def _displayed_group(row) -> Any:
        if not column_lookup:
            return row["Statut"]
        return resolve_board_column(row["Statut"], column_lookup)

    last_activity = open_df.apply(_last_activity, axis=1)
    age_days = (now - pd.to_datetime(last_activity)).dt.total_seconds() / 86400
    displayed_group = open_df.apply(_displayed_group, axis=1)

    result = pd.DataFrame(
        {
            "Ticket": open_df["Ticket"],
            "Type": open_df["Type"],
            group_label: displayed_group,
            age_label: age_days.round(2),
            "Assigné": open_df["Assigné"],
            "Priorité": open_df["Priorité"],
        }
    )
    return result.sort_values(age_label, ascending=False).reset_index(drop=True)


def compute_wip_alert(
    bands: pd.DataFrame,
    percentile: float = 0.85,
    history_days: int = 180,
    min_points: int = 8,
) -> Dict[str, Any]:
    """
    Seuil de WIP conseillé tiré de l'HISTORIQUE de l'équipe plutôt que d'une
    limite fixe : percentile (85 % par défaut) du WIP quotidien/hebdomadaire
    sur les `history_days` derniers jours, hors point courant. Le WIP actuel
    est comparé à ce seuil.

    Retourne {"actuel", "seuil", "mediane", "depassement" (bool), "ecart_pct",
    "message"}, ou {} si l'historique est trop court (`min_points`) pour que
    le seuil ait un sens. Signal à investiguer, pas un verdict : un WIP
    élevé peut être normal (pic de livraison, regroupement de tickets).
    """
    if bands is None or bands.empty or "En cours" not in bands.columns or "Date" not in bands.columns:
        return {}
    series = bands.sort_values("Date").set_index("Date")["En cours"]
    if len(series) < 2:
        return {}
    actuel = float(series.iloc[-1])
    history = series.iloc[:-1]
    cutoff = pd.Timestamp(series.index[-1]) - pd.Timedelta(days=history_days)
    history = history[history.index >= cutoff]
    if len(history) < min_points:
        return {}
    seuil = float(history.quantile(percentile))
    mediane = float(history.median())
    depassement = actuel > seuil
    ecart = (actuel - seuil) / seuil * 100 if seuil > 0 else 0.0
    message = (
        f"WIP actuel : {actuel:.0f} ticket(s), au-dessus du seuil habituel de {seuil:.0f} "
        f"(P{int(percentile * 100)} des {history_days} derniers jours ; médiane {mediane:.0f}). "
        "Signal à investiguer, pas un verdict."
        if depassement
        else f"WIP actuel : {actuel:.0f} ticket(s), dans la fourchette habituelle "
        f"(seuil P{int(percentile * 100)} : {seuil:.0f}, médiane {mediane:.0f})."
    )
    return {
        "actuel": actuel,
        "seuil": round(seuil, 1),
        "mediane": round(mediane, 1),
        "depassement": bool(depassement),
        "ecart_pct": round(ecart, 1),
        "message": message,
    }
