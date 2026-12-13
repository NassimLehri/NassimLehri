"""
services/sprint_reports.py
==========================
Reste à faire (burndown), anomalies du sprint, assistant rétro et tendance des objectifs de sprint.
Extrait de services/sprint.py (allègement) ; services/sprint.py réexporte ces noms : les imports existants restent valides.
"""

from __future__ import annotations

from typing import Dict
import re
import pandas as pd
from services.sprint_scope import _effective_story_points, sprint_scope
from services.sprint_history import load_sprint_manual_data


def build_burndown(
    tickets_df: pd.DataFrame,
    sprint_directory: pd.DataFrame,
    sprint_name: str,
) -> pd.DataFrame:
    """
    Burndown approximatif d'un sprint : Story Points restants jour par jour
    entre le début et la fin (ou la clôture réelle) du sprint, comparés à
    une ligne idéale linéaire.
    """
    columns = ["Date", "SP restants (réel)", "SP restants (idéal)"]
    sprint_row = sprint_directory[sprint_directory["Sprint"] == sprint_name]
    if sprint_row.empty:
        return pd.DataFrame(columns=columns)

    info = sprint_row.iloc[0]
    start = info["Date début"]
    end = info["Date clôture"] if pd.notna(info["Date clôture"]) else info["Date fin"]

    if pd.isna(start) or pd.isna(end) or end <= start:
        return pd.DataFrame(columns=columns)

    scope, _, at_end = sprint_scope(tickets_df, sprint_name, start, end)
    sprint_tickets = scope[at_end].copy()  # périmètre du sprint à sa fin (historique du champ Sprint)
    if sprint_tickets.empty or "Story Points" not in sprint_tickets.columns:
        return pd.DataFrame(columns=columns)

    sprint_tickets["Story Points"] = _effective_story_points(sprint_tickets)

    sp_total = float(sprint_tickets["Story Points"].sum())
    if sp_total <= 0:
        return pd.DataFrame(columns=columns)

    date_range = pd.date_range(start.normalize(), end.normalize(), freq="D")
    if len(date_range) < 2:
        return pd.DataFrame(columns=columns)

    closure_dates = pd.to_datetime(sprint_tickets["Date fermeture"])
    sp_values = sprint_tickets["Story Points"].values

    rows = []
    for i, d in enumerate(date_range):
        sp_closed_by_day = float(sp_values[(closure_dates.notna()) & (closure_dates <= d)].sum()) if closure_dates.notna().any() else 0.0
        sp_restant_reel = sp_total - sp_closed_by_day
        sp_restant_ideal = sp_total * (1 - i / (len(date_range) - 1))
        rows.append(
            {
                "Date": d,
                "SP restants (réel)": round(sp_restant_reel, 1),
                "SP restants (idéal)": round(sp_restant_ideal, 1),
            }
        )

    return pd.DataFrame(rows, columns=columns)


def compute_sprint_anomalies(tickets_df: pd.DataFrame, sprint_name: str) -> Dict[str, int]:
    """Nombre d'anomalies créées et fermées pendant le sprint sélectionné."""
    sprint_tickets = tickets_df[tickets_df["Sprint"] == sprint_name]
    if sprint_tickets.empty or "Type Groupe" not in sprint_tickets.columns:
        return {"creees": 0, "fermees": 0}

    anos = sprint_tickets[sprint_tickets["Type Groupe"] == "anomaly"]
    fermees = anos["Date fermeture"].notna().sum() if "Date fermeture" in anos.columns else 0
    return {"creees": int(len(anos)), "fermees": int(fermees)}


def find_retro_outliers(
    sprint_tickets: pd.DataFrame, reference_df: pd.DataFrame, percentile: int = 85
) -> pd.DataFrame:
    """
    Tickets DU SPRINT dont le Cycle Time dépasse le P{percentile}
    HISTORIQUE — calculé sur `reference_df` (l'ensemble des tickets déjà
    filtrés, pas seulement ce sprint, dont l'échantillon est souvent trop
    petit — parfois 5-10 tickets — pour qu'un percentile calculé dessus
    soit statistiquement fiable). Candidats naturels à examiner en
    rétrospective : "qu'est-ce qui explique ce délai inhabituel par
    rapport à notre rythme habituel ?".

    Volontairement un simple SEUIL dépassé plutôt qu'un "top N" fixe :
    certains sprints n'ont aucun outlier (rien à signaler), d'autres
    peuvent en avoir plusieurs — la liste reflète la réalité plutôt qu'un
    nombre arbitraire à remplir.
    """
    columns = ["Ticket", "Résumé", "Cycle Time (j)", "Statut", "Type"]
    if reference_df.empty or "Cycle Time (j)" not in reference_df.columns:
        return pd.DataFrame(columns=columns)

    valid_reference = reference_df.dropna(subset=["Cycle Time (j)"])
    if valid_reference.empty or sprint_tickets.empty:
        return pd.DataFrame(columns=columns)

    threshold = valid_reference["Cycle Time (j)"].quantile(percentile / 100)

    sprint_valid = sprint_tickets.dropna(subset=["Cycle Time (j)"])
    outliers = sprint_valid[sprint_valid["Cycle Time (j)"] > threshold]
    if outliers.empty:
        return pd.DataFrame(columns=columns)

    display_cols = [c for c in columns if c in outliers.columns]
    return outliers[display_cols].sort_values("Cycle Time (j)", ascending=False).reset_index(drop=True)


def build_goal_achievement_trend(sprint_directory: pd.DataFrame) -> pd.DataFrame:
    """
    DataFrame {Sprint, Atteint} pour tous les sprints ayant une saisie
    "objectif atteint", dans l'ordre chronologique de l'annuaire des
    sprints — pour tracer la tendance (l'équipe atteint-elle ses objectifs
    de plus en plus souvent, ou de moins en moins ?).
    """
    columns = ["Sprint", "Atteint"]
    history = load_sprint_manual_data()
    if not history:
        return pd.DataFrame(columns=columns)

    # Ordre chronologique = numéro de sprint dans le nom ("... Sprint 27"),
    # fiable même quand la date de début manque (sprint absent des tickets
    # chargés) ; à défaut de numéro, on retombe sur la date de début.
    # Les sprints saisis mais absents de l'annuaire sont inclus.
    starts = {}
    if sprint_directory is not None and not sprint_directory.empty:
        starts = dict(zip(sprint_directory["Sprint"], sprint_directory["Date début"]))
    names = list(dict.fromkeys(list(starts.keys()) + list(history.keys())))

    def _sort_key(name: str):
        m = re.search(r"(\d+)\s*$", str(name))
        prefix = re.sub(r"\s*\d+\s*$", "", str(name)).strip().lower()
        start = starts.get(name)
        start = start if pd.notna(start) else pd.Timestamp.max
        return (prefix, int(m.group(1)) if m else 10**9, start)

    rows = []
    for sprint_name in sorted(names, key=_sort_key):
        # « atteint » vide (résultat pas encore saisi) : sprint ignoré dans la tendance
        if sprint_name in history and history[sprint_name].get("atteint") is not None:
            rows.append({"Sprint": sprint_name, "Atteint": history[sprint_name]["atteint"]})

    return pd.DataFrame(rows, columns=columns)


def compute_goal_achievement_rolling_rate(goal_trend: pd.DataFrame, window: int = 5) -> pd.DataFrame:
    """
    Taux glissant d'objectifs atteints (% de "Atteint" sur les `window`
    DERNIERS sprints renseignés, pas la moyenne sur tout l'historique) —
    même principe que compute_average_velocity/compute_average_celerity :
    une équipe qui s'améliore ou se dégrade récemment doit voir un taux
    qui reflète son rythme RÉCENT, pas un taux noyé dans des sprints
    anciens qui ne représentent plus sa réalité actuelle.

    Ajoute une colonne "Taux glissant (%)" à `goal_trend` (voir
    build_goal_achievement_trend), calculée pour chaque sprint à partir de
    lui-même et des `window - 1` sprints renseignés précédents (moins de
    `window` disponibles en tout début d'historique -> moyenne sur ce qui
    existe, jamais une valeur manquante tant qu'au moins un sprint est
    disponible).
    """
    columns = ["Sprint", "Atteint", "Taux glissant (%)"]
    if goal_trend.empty:
        return pd.DataFrame(columns=columns)

    result = goal_trend.copy()
    result["Taux glissant (%)"] = (
        result["Atteint"].rolling(window=window, min_periods=1).mean().mul(100).round(1)
    )
    return result[columns]
