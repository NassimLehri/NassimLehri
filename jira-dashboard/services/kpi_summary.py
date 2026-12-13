"""
services/kpi_summary.py
=======================
Synthèses sur un ensemble de tickets : moyennes des indicateurs clés, tendances (30 derniers jours vs précédents), alertes de tendance.
Extrait de services/metrics.py (allègement) ; services/metrics.py réexporte ces noms : les imports existants restent valides.
"""

from __future__ import annotations

from typing import Any, Dict, Optional
import pandas as pd
from services.jira_fields import now_local
from services.workflow_config import status_values


def compute_latest_vs_previous_delta(
    trend_df: pd.DataFrame,
    value_col: str,
    period_col: str = "Période",
    window: int = 3,
    min_count: Optional[int] = None,
    count_col: str = "Nb tickets",
) -> Dict[str, Optional[float]]:
    """
    Compare la DERNIÈRE période ayant une valeur connue à la moyenne des
    `window` périodes précédentes (qui la précèdent chronologiquement,
    valeur également connue) — généralisation, pour n'importe quelle
    tendance dans le temps déjà calculée ailleurs dans l'app (efficacité
    de flux, prévisibilité, limites de contrôle, temps par statut...), du
    même principe que compute_sprint_comparison (services/sprint.py) :
    la dernière période se compare à ce qui la précède, jamais à
    elle-même ni à des périodes plus récentes.

    Retourne {valeur_actuelle, moyenne_precedente, delta, delta_pct,
    nb_periodes_reference}. delta_pct reste None si la moyenne de
    référence est nulle ou indisponible (jamais une division par zéro
    déguisée en 0% ou infini).
    """
    empty: Dict[str, Optional[float]] = {
        "valeur_actuelle": None,
        "moyenne_precedente": None,
        "delta": None,
        "delta_pct": None,
        "nb_periodes_reference": 0,
    }
    if trend_df.empty or value_col not in trend_df.columns or period_col not in trend_df.columns:
        return empty

    valid = trend_df.dropna(subset=[value_col]).sort_values(period_col)
    if valid.empty:
        return empty

    valeur_actuelle = float(valid.iloc[-1][value_col])
    # `min_count` : pas de comparaison (donc pas d'alerte) quand la DERNIÈRE
    # période repose sur trop peu de tickets — une variation de 40 % sur 1 ou 2
    # tickets est du bruit, pas un signal. Les périodes de référence trop
    # petites sont écartées de la moyenne pour la même raison.
    has_count = min_count and count_col in valid.columns
    if has_count and valid.iloc[-1][count_col] < min_count:
        return {**empty, "valeur_actuelle": valeur_actuelle}
    preceding = valid.iloc[:-1]
    if has_count:
        preceding = preceding[preceding[count_col] >= min_count]
    if preceding.empty:
        return {**empty, "valeur_actuelle": valeur_actuelle}

    reference = preceding.tail(window)
    moyenne_precedente = round(float(reference[value_col].mean()), 2)
    delta = round(valeur_actuelle - moyenne_precedente, 2)
    delta_pct = round(delta / moyenne_precedente * 100, 1) if moyenne_precedente != 0 else None

    return {
        "valeur_actuelle": valeur_actuelle,
        "moyenne_precedente": moyenne_precedente,
        "delta": delta,
        "delta_pct": delta_pct,
        "nb_periodes_reference": len(reference),
    }


def build_trend_alert(
    label: str,
    delta_info: Dict[str, Optional[float]],
    threshold_pct: float = 20.0,
    higher_is_better: bool = True,
    unite: str = "",
    unite_periode: str = "période",
) -> Optional[str]:
    """
    Message d'alerte (bandeau proactif) si `delta_info` (voir
    compute_latest_vs_previous_delta) montre une DÉGRADATION dépassant
    `threshold_pct` en valeur absolue — JAMAIS un message pour une
    amélioration (un bandeau d'alerte qui se déclenche aussi sur le
    positif perd vite toute valeur d'alerte, l'utilisateur apprend à
    l'ignorer). `higher_is_better` inverse le sens de la dégradation
    (ex: Cycle Time ou temps par statut : une hausse est une dégradation,
    contrairement à une vélocité ou un taux d'efficacité).

    Retourne None si delta_pct est indisponible (pas assez de données
    pour juger, pas une absence de problème) ou si la variation ne
    dépasse pas le seuil.
    """
    delta_pct = delta_info.get("delta_pct")
    if delta_pct is None:
        return None

    degraded = (delta_pct < -threshold_pct) if higher_is_better else (delta_pct > threshold_pct)
    if not degraded:
        return None

    # Le sens affiché ("en hausse"/"en baisse") décrit la VARIATION RÉELLE
    # de la valeur, peu importe si cette variation est bonne ou mauvaise
    # (higher_is_better ne sert qu'à déterminer `degraded` ci-dessus, pas
    # le sens littéral de la phrase) — un bug antérieur confondait les
    # deux, produisant "en baisse" pour une valeur qui avait en réalité
    # augmenté dès que higher_is_better valait False.
    sens = "en hausse" if delta_pct > 0 else "en baisse"
    valeur_actuelle = delta_info.get("valeur_actuelle")
    nb_ref = delta_info.get("nb_periodes_reference")
    valeur_txt = f"{valeur_actuelle:.1f}{unite}" if valeur_actuelle is not None else "?"
    return (
        f"⚠️ {label} {sens} de {abs(delta_pct):.0f}% vs la moyenne des {nb_ref} {unite_periode}(s) "
        f"qui précèdent (valeur actuelle : {valeur_txt}). Signal à investiguer, pas un verdict."
    )


def build_kpi_summary(
    df: pd.DataFrame,
    config: Dict[str, Any],
) -> Dict[str, Any]:
    if df.empty:
        return {
            "cycle_time_moyen": None,
            "lead_time_moyen": None,
            "temps_analyse_moyen": None,
            "temps_dev_moyen": None,
            "temps_attente_info_moyen": None,
            "temps_reaction_moyen": None,
            "anomalies_ouvertes": 0,
            "anomalies_fermees": 0,
        }

    closed_statuses = config.get(
        "closing_statuses",
        config.get("deployment_statuses", []),
    )

    if not closed_statuses:
        closed_statuses = status_values(config, "ferme")

    if "Type" in df.columns:
        type_series = df["Type"]
    else:
        type_series = pd.Series(dtype=object)

    if "Statut" in df.columns:
        status_series = df["Statut"]
    else:
        status_series = pd.Series(dtype=object)

    anomalies_mask = type_series.isin(["Anomalie", "Bug"])
    fermees_mask = status_series.isin(closed_statuses)

    anomalies_ouvertes = int((anomalies_mask & ~fermees_mask).sum())
    anomalies_fermees = int((anomalies_mask & fermees_mask).sum())

    cycle_time_moyen = None
    lead_time_moyen = None
    temps_analyse_moyen = None
    temps_dev_moyen = None
    temps_attente_info_moyen = None

    if "Cycle Time (j)" in df.columns:
        cycle_time_moyen = df["Cycle Time (j)"].mean()

    if "Lead Time (j)" in df.columns:
        lead_time_moyen = df["Lead Time (j)"].mean()

    if "Analyse (j)" in df.columns:
        temps_analyse_moyen = df["Analyse (j)"].mean()

    if "Développement (j)" in df.columns:
        temps_dev_moyen = df["Développement (j)"].mean()

    if "Attente Info (j)" in df.columns:
        temps_attente_info_moyen = df["Attente Info (j)"].mean()

    temps_reaction_moyen = None
    if "Temps de Réaction (j)" in df.columns:
        temps_reaction_moyen = df["Temps de Réaction (j)"].mean()

    return {
        "cycle_time_moyen": cycle_time_moyen,
        "lead_time_moyen": lead_time_moyen,
        "temps_analyse_moyen": temps_analyse_moyen,
        "temps_dev_moyen": temps_dev_moyen,
        "temps_attente_info_moyen": temps_attente_info_moyen,
        "temps_reaction_moyen": temps_reaction_moyen,
        "anomalies_ouvertes": anomalies_ouvertes,
        "anomalies_fermees": anomalies_fermees,
    }


def compute_kpi_deltas(
    df: pd.DataFrame, config: Dict[str, Any], window_days: int = 30
) -> Dict[str, Optional[float]]:
    """
    Compare les KPI moyens des tickets fermés dans les `window_days`
    derniers jours vs les `window_days` jours précédents (comparaison
    "période sur période", glissante et indépendante de tout filtre de
    date manuel — répond à "est-ce qu'on s'améliore ?", pas juste "où
    en est-on maintenant ?").

    Retourne {kpi: delta} où delta = valeur période actuelle - valeur
    période précédente (donc positif = a AUGMENTÉ, quel que soit le sens
    souhaitable pour ce KPI — à l'appelant de choisir la bonne couleur de
    delta selon que "plus" est bon ou mauvais pour ce KPI précis).
    Dict vide si l'une des deux périodes n'a pas assez de données pour une
    comparaison fiable.
    """
    empty: Dict[str, Optional[float]] = {}
    if df.empty or "Date fermeture" not in df.columns:
        return empty

    now = now_local()
    current_start = now - pd.Timedelta(days=window_days)
    previous_start = now - pd.Timedelta(days=2 * window_days)

    closure = pd.to_datetime(df["Date fermeture"])
    current_df = df[(closure >= current_start) & (closure <= now)]
    previous_df = df[(closure >= previous_start) & (closure < current_start)]

    if current_df.empty or previous_df.empty:
        return empty

    current_kpis = build_kpi_summary(current_df, config)
    previous_kpis = build_kpi_summary(previous_df, config)

    deltas: Dict[str, Optional[float]] = {}
    for key in (
        "cycle_time_moyen",
        "lead_time_moyen",
        "temps_analyse_moyen",
        "temps_dev_moyen",
        "temps_attente_info_moyen",
        "temps_reaction_moyen",
    ):
        current_value = current_kpis.get(key)
        previous_value = previous_kpis.get(key)
        if current_value is not None and previous_value is not None:
            deltas[key] = round(current_value - previous_value, 1)
        else:
            deltas[key] = None

    return deltas
