"""
services/flow_predictability.py
===============================
Prévisibilité : Cycle Time par ticket et percentiles, tendance, débit, carte de contrôle, classe de service, Flow Distribution.
Extrait de services/flow.py (allègement) ; services/flow.py réexporte ces noms : les imports existants restent valides.
"""

from __future__ import annotations

from typing import Any, Dict, Optional
import pandas as pd
from services.periods import period_start


def build_cycle_time_scatter(df: pd.DataFrame) -> pd.DataFrame:
    """
    Un point par ticket fermé : date de fermeture (x) et Cycle Time (y).
    C'est LE graphique de référence en analytique de flux pour visualiser
    la variabilité et la prévisibilité (contrairement à une simple moyenne,
    qui masque la dispersion réelle des durées).
    """
    columns = ["Ticket", "Type", "Date fermeture", "Cycle Time (j)"]
    if df.empty or "Cycle Time (j)" not in df.columns or "Date fermeture" not in df.columns:
        return pd.DataFrame(columns=columns)

    valid = df.dropna(subset=["Cycle Time (j)", "Date fermeture"])
    if valid.empty:
        return pd.DataFrame(columns=columns)

    return valid[columns].sort_values("Date fermeture").reset_index(drop=True)


def compute_percentiles(
    series: pd.Series, percentiles: tuple = (50, 70, 85, 95)
) -> Dict[int, Optional[float]]:
    """
    Percentiles de Cycle Time : ex. p85 = 12j signifie "85% des tickets sont
    terminés en 12 jours ou moins". Bien plus actionnable qu'une moyenne pour
    donner un engagement de délai réaliste (SLA interne).
    """
    if series.empty:
        return {p: None for p in percentiles}
    return {p: round(float(series.quantile(p / 100)), 1) for p in percentiles}


def compute_predictability_trend(
    df: pd.DataFrame, freq: str = "ME", min_tickets: int = 5
) -> pd.DataFrame:
    """
    Prévisibilité (P50/P85 du Cycle Time, en %) par période — même
    définition que compute_team_health_scatter, mais suivie dans le TEMPS
    plutôt qu'en instantané unique : permet de voir si la prévisibilité
    s'améliore, se dégrade, ou reste stable, pas seulement sa valeur
    actuelle. Proche de 100% = le cas typique (P50) et le pire cas
    raisonnable (P85) sont proches, donc peu de surprises.

    `min_tickets` : nombre minimal de tickets fermés dans la période pour
    calculer un P85 qui veuille dire quelque chose (un percentile sur 2-3
    tickets n'a aucune valeur statistique). Sous ce seuil, la période reste
    listée (avec son Nb tickets) mais Prévisibilité vaut None — pour que
    le graphique montre un trou visible plutôt qu'un chiffre trompeur, et
    que la période ne disparaisse pas silencieusement.
    """
    columns = ["Période", "Prévisibilité (%)", "Nb tickets"]
    if df.empty or "Cycle Time (j)" not in df.columns or "Date fermeture" not in df.columns:
        return pd.DataFrame(columns=columns)

    valid = df.dropna(subset=["Cycle Time (j)", "Date fermeture"]).copy()
    if valid.empty:
        return pd.DataFrame(columns=columns)

    valid["Date fermeture"] = pd.to_datetime(valid["Date fermeture"])

    def _predictability(group: pd.Series) -> Optional[float]:
        if len(group) < min_tickets:
            return None
        p50 = group.quantile(0.5)
        p85 = group.quantile(0.85)
        if not p85 or p85 <= 0:
            return None
        return round((p50 / p85) * 100, 1)

    grouped = (
        valid.set_index("Date fermeture")
        .resample(freq)["Cycle Time (j)"]
        .agg(["count", _predictability])
        .reset_index()
        .rename(columns={"Date fermeture": "Période", "count": "Nb tickets", "_predictability": "Prévisibilité (%)"})
    )
    grouped["Période"] = period_start(grouped["Période"], freq)
    return grouped[grouped["Nb tickets"] > 0][columns].reset_index(drop=True)


def compute_throughput(df: pd.DataFrame, config: Dict[str, Any], freq: str = "W") -> pd.DataFrame:
    """Nombre de tickets fermés par période, toutes closing_statuses confondues."""
    columns = ["Période", "Tickets terminés"]
    if df.empty:
        return pd.DataFrame(columns=columns)

    closing_statuses = config.get("closing_statuses", [])
    closed = df[df["Statut"].isin(closing_statuses) & df["Date fermeture"].notna()].copy()
    if closed.empty:
        return pd.DataFrame(columns=columns)

    closed["Date fermeture"] = pd.to_datetime(closed["Date fermeture"])
    grouped = (
        closed.set_index("Date fermeture")
        .resample(freq)
        .size()
        .reset_index(name="Tickets terminés")
        .rename(columns={"Date fermeture": "Période"})
    )
    grouped["Période"] = period_start(grouped["Période"], freq)
    return grouped


def compute_control_limits(series: pd.Series) -> Dict[str, Optional[float]]:
    """
    Limites de contrôle statistique (moyenne ± 2/3 écarts-types) pour une
    carte de contrôle Lean/Six Sigma : distingue la variation "normale" du
    processus (cause commune) d'un point réellement hors norme (cause
    spéciale à investiguer en priorité). Convention Shewhart classique :
    ±2σ = zone de vigilance, ±3σ = hors contrôle.
    """
    valid = series.dropna()
    if valid.empty or len(valid) < 2:
        return {"mean": None, "std": None, "ucl_2s": None, "ucl_3s": None, "lcl_2s": None, "lcl_3s": None}

    mean = float(valid.mean())
    std = float(valid.std())
    return {
        "mean": round(mean, 1),
        "std": round(std, 1),
        "ucl_2s": round(mean + 2 * std, 1),
        "ucl_3s": round(mean + 3 * std, 1),
        "lcl_2s": round(max(0.0, mean - 2 * std), 1),
        "lcl_3s": round(max(0.0, mean - 3 * std), 1),
    }


def compute_control_limits_trend(
    df: pd.DataFrame, freq: str = "ME", min_tickets: int = 5
) -> pd.DataFrame:
    """
    Limites de contrôle (voir compute_control_limits) recalculées PAR
    PÉRIODE plutôt qu'une seule fois sur toute la sélection — pour voir si
    le processus devient plus stable (limites qui se resserrent) ou moins
    stable (limites qui s'écartent) dans le temps, pas seulement sa
    variabilité actuelle. La MOYENNE en fait aussi partie : une dérive du
    Cycle Time typique se verrait aussi ici, pas seulement un changement de
    dispersion.

    `min_tickets` : sous ce seuil, une moyenne/écart-type calculé sur trop
    peu de tickets n'a pas de sens fiable (même risque qu'un percentile sur
    un petit échantillon) — la période reste listée (Nb tickets visible)
    mais avec des limites à None, pour un trou visible plutôt qu'un chiffre
    trompeur.
    """
    columns = ["Période", "Moyenne (j)", "UCL 2σ (j)", "UCL 3σ (j)", "Nb tickets"]
    if df.empty or "Cycle Time (j)" not in df.columns or "Date fermeture" not in df.columns:
        return pd.DataFrame(columns=columns)

    valid = df.dropna(subset=["Cycle Time (j)", "Date fermeture"]).copy()
    if valid.empty:
        return pd.DataFrame(columns=columns)

    valid["Date fermeture"] = pd.to_datetime(valid["Date fermeture"])

    rows = []
    for periode, group in valid.set_index("Date fermeture").resample(freq)["Cycle Time (j)"]:
        if group.empty:
            continue
        limits = compute_control_limits(group) if len(group) >= min_tickets else {}
        rows.append(
            {
                "Période": period_start(periode, freq),
                "Moyenne (j)": limits.get("mean"),
                "UCL 2σ (j)": limits.get("ucl_2s"),
                "UCL 3σ (j)": limits.get("ucl_3s"),
                "Nb tickets": len(group),
            }
        )

    return pd.DataFrame(rows, columns=columns)


def compute_cycle_time_by_priority(df: pd.DataFrame) -> pd.DataFrame:
    """
    Percentiles de Cycle Time par Priorité ("Classe de Service" au sens
    Kanban) : permet de vérifier concrètement si les tickets Critique/Haute
    sont réellement traités plus vite que les autres, plutôt que de le
    supposer.
    """
    columns = ["Priorité", "Nb tickets", "P50 (j)", "P85 (j)", "P95 (j)"]
    if df.empty or "Cycle Time (j)" not in df.columns or "Priorité" not in df.columns:
        return pd.DataFrame(columns=columns)

    valid = df.dropna(subset=["Cycle Time (j)"]).copy()
    if valid.empty:
        return pd.DataFrame(columns=columns)

    valid["Priorité"] = valid["Priorité"].fillna("Non renseigné")

    rows = []
    for priorite, group in valid.groupby("Priorité"):
        pct = compute_percentiles(group["Cycle Time (j)"], percentiles=(50, 85, 95))
        rows.append(
            {
                "Priorité": priorite,
                "Nb tickets": len(group),
                "P50 (j)": pct.get(50),
                "P85 (j)": pct.get(85),
                "P95 (j)": pct.get(95),
            }
        )

    return pd.DataFrame(rows, columns=columns).sort_values("P85 (j)", na_position="last").reset_index(drop=True)


def compute_flow_distribution(df: pd.DataFrame, freq: str = "ME") -> pd.DataFrame:
    """
    Répartition du travail TERMINÉ par type (Type Groupe), par période :
    révèle si le mix évolue vers plus de défauts/dette technique au
    détriment des fonctionnalités livrées (concept "Flow Distribution" du
    Flow Framework de Mik Kersten). Différent de la répartition par type à
    un instant T (Dashboard) : ici, c'est l'ÉVOLUTION dans le temps qui
    compte.
    """
    columns = ["Période", "Type Groupe", "Nombre"]
    if df.empty or "Date fermeture" not in df.columns or "Type Groupe" not in df.columns:
        return pd.DataFrame(columns=columns)

    closed = df.dropna(subset=["Date fermeture"]).copy()
    if closed.empty:
        return pd.DataFrame(columns=columns)

    closed["Date fermeture"] = pd.to_datetime(closed["Date fermeture"])
    closed["Type Groupe"] = closed["Type Groupe"].fillna("other")

    grouped = (
        closed.groupby([pd.Grouper(key="Date fermeture", freq=freq), "Type Groupe"])
        .size()
        .reset_index(name="Nombre")
        .rename(columns={"Date fermeture": "Période"})
    )
    grouped["Période"] = period_start(grouped["Période"], freq)
    return grouped[grouped["Nombre"] > 0].reset_index(drop=True)


COMMITMENT_THRESHOLDS = (5, 10, 20, 40)
# Seuils adaptés à chaque mesure : le Lead Time (depuis la création) est bien plus long que le Cycle Time.
MEASURE_THRESHOLDS = {"Cycle Time (j)": COMMITMENT_THRESHOLDS, "Lead Time (j)": (10, 20, 40, 80)}


def delivery_commitment_table(scatter_df: pd.DataFrame, thresholds=None, group: str = "Type",
                              measure: str = "Cycle Time (j)") -> pd.DataFrame:
    """Engagement de délai (idée du rapport Lean LIVERUN) par valeur de `group` (Type, Priorité...) : n, P50, P85,
    P95, dispersion P85 / P50 (proche de 1 = délais réguliers) et part des tickets terminés en au plus x jours,
    sur la mesure choisie (Cycle Time ou Lead Time). Première ligne : tous les tickets."""
    thresholds = tuple(thresholds or MEASURE_THRESHOLDS.get(measure, COMMITMENT_THRESHOLDS))
    cols = ["Groupe", "n", "P50 (j)", "P85 (j)", "P95 (j)", "Dispersion P85/P50"] \
        + [f"≤ {t} j (%)" for t in thresholds]
    if scatter_df is None or scatter_df.empty or measure not in scatter_df.columns:
        return pd.DataFrame(columns=cols)
    values = pd.to_numeric(scatter_df[measure], errors="coerce")
    data = scatter_df.assign(_v=values)[values.notna()]
    parts = [("Tous", data)]
    if group in data.columns:
        labels = data[group].fillna("Non renseigné").astype(str).replace("", "Non renseigné")
        parts += [(str(g), p) for g, p in data.groupby(labels, sort=False)]
        parts = parts[:1] + sorted(parts[1:], key=lambda gp: -len(gp[1]))   # les groupes les plus fournis d'abord
    rows = []
    for name, part in parts:
        v = part["_v"].astype(float)
        if v.empty:
            continue
        p50, p85 = float(v.quantile(0.5)), float(v.quantile(0.85))
        rows.append([name, int(len(v)), round(p50, 1), round(p85, 1), round(float(v.quantile(0.95)), 1),
                     round(p85 / p50, 1) if p50 > 0 else None]
                    + [round(100 * float((v <= t).mean())) for t in thresholds])
    return pd.DataFrame(rows, columns=cols)
