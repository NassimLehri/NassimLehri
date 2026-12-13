"""
services/forecast.py
=====================
Prévisions Monte Carlo (technique Kanban/Lean popularisée par Daniel
Vacanti / Troy Magennis) : simule des milliers de scénarios à partir du
débit historique (tirage aléatoire avec remise) pour répondre à deux
questions concrètes, sans estimation manuelle :

- "Combien de tickets a-t-on de bonnes chances de terminer d'ici le [date] ?"
- "Combien de temps pour terminer N tickets restants ?"

Convention de confiance : pour "combien de tickets" (plus = mieux), une
confiance de 85% signifie "on a 85% de chances d'en terminer AU MOINS X" ;
X est donc le 15e percentile de la distribution simulée (et non le 85e).
Pour "combien de temps" (moins = mieux), une confiance de 85% signifie "on
a 85% de chances de terminer EN X jours ou moins" ; X est alors bien le
85e percentile de la distribution simulée. Ces deux sens opposés sont la
source de confusion la plus fréquente en prévision Monte Carlo : les
fonctions ci-dessous appliquent déjà la bonne convention en interne.
"""

from __future__ import annotations

from typing import Dict, List, Optional

import numpy as np
import pandas as pd
from services.jira_fields import now_local


def monte_carlo_how_many(
    daily_throughput: List[float],
    num_periods: int,
    num_simulations: int = 10000,
    seed: Optional[int] = None,
) -> Dict[str, object]:
    """
    Simule le nombre de tickets probablement terminés sur les `num_periods`
    prochaines périodes (jours), par tirage aléatoire avec remise dans le
    débit historique.

    Retourne p50/p85/p95 = nombre de tickets garanti avec ce niveau de
    confiance ("on a 85% de chances d'en terminer au moins p85").
    """
    empty = {"p50": None, "p85": None, "p95": None, "distribution": np.array([])}
    values = np.array([v for v in daily_throughput if v is not None])
    if values.size == 0 or num_periods <= 0:
        return empty

    rng = np.random.default_rng(seed)
    draws = rng.choice(values, size=(num_simulations, num_periods), replace=True)
    totals = draws.sum(axis=1)

    return {
        "p50": float(np.percentile(totals, 50)),
        "p85": float(np.percentile(totals, 15)),  # "au moins" -> percentile bas
        "p95": float(np.percentile(totals, 5)),
        "distribution": totals,
    }


def monte_carlo_how_long(
    daily_throughput: List[float],
    num_items: int,
    num_simulations: int = 10000,
    seed: Optional[int] = None,
    max_periods: int = 365,
) -> Dict[str, object]:
    """
    Simule le nombre de périodes (jours) nécessaires pour terminer
    `num_items` tickets, par tirage aléatoire avec remise dans le débit
    historique.

    Retourne p50/p85/p95 = délai garanti avec ce niveau de confiance ("on a
    85% de chances de terminer en p85 jours ou moins").

    Implémentation vectorisée (tirage d'une matrice complète puis somme
    cumulée) plutôt qu'une boucle Python par simulation, pour rester rapide
    même avec 10 000 simulations.
    """
    empty = {"p50": None, "p85": None, "p95": None, "distribution": np.array([])}
    values = np.array([v for v in daily_throughput if v is not None])
    if values.size == 0 or num_items <= 0:
        return empty
    if values.sum() == 0:
        return empty

    rng = np.random.default_rng(seed)
    draws = rng.choice(values, size=(num_simulations, max_periods), replace=True)
    cumsum = np.cumsum(draws, axis=1)
    reached = cumsum >= num_items

    # Jour (1-indexé) où le cumul atteint num_items pour la première fois ;
    # si jamais atteint dans max_periods, on plafonne à max_periods (borne
    # conservatrice plutôt qu'une valeur infinie).
    days_needed = np.where(reached.any(axis=1), reached.argmax(axis=1) + 1, max_periods)

    return {
        "p50": float(np.percentile(days_needed, 50)),
        "p85": float(np.percentile(days_needed, 85)),
        "p95": float(np.percentile(days_needed, 95)),
        "distribution": days_needed,
        # Part des simulations qui n'atteignent pas l'objectif dans max_periods : leurs délais sont
        # plafonnés, les percentiles concernés sont alors des MINIMUMS (signalé par la page).
        "part_plafonnee": float(1 - reached.any(axis=1).mean()),
        "max_periods": max_periods,
    }


def get_daily_throughput_history(df: pd.DataFrame, config: Dict[str, object], lookback_days: int = 90) -> List[float]:
    """
    Construit l'historique de débit journalier (nombre de tickets fermés
    par jour) sur les `lookback_days` derniers jours, à utiliser comme base
    d'échantillonnage pour les simulations Monte Carlo. Ne conserver qu'une
    fenêtre récente évite qu'un débit ancien et non représentatif (équipe
    différente, méthode différente) ne fausse la prévision.
    """
    if df.empty or "Date fermeture" not in df.columns or "Statut" not in df.columns:
        return []

    closing_statuses = config.get("closing_statuses", [])
    closed = df[df["Statut"].isin(closing_statuses) & df["Date fermeture"].notna()].copy()
    if closed.empty:
        return []

    closed["Date fermeture"] = pd.to_datetime(closed["Date fermeture"])
    now = now_local()
    cutoff = now - pd.Timedelta(days=lookback_days)
    closed = closed[closed["Date fermeture"] >= cutoff]
    if closed.empty:
        return []

    daily_counts = (
        closed.set_index("Date fermeture")
        .resample("D")
        .size()
    )
    # Complète les jours sans aucune fermeture avec 0 (sinon le débit
    # journalier moyen serait surestimé en ignorant les jours à zéro).
    full_range = pd.date_range(cutoff.normalize(), now.normalize(), freq="D")
    daily_counts = daily_counts.reindex(full_range, fill_value=0)

    return daily_counts.tolist()
