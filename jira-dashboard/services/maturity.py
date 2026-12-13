"""
services/maturity.py
=====================
Auto-évaluation de maturité Agile/Kanban/Lean, visualisée en radar chart,
avec historique persistant (fichier YAML) pour suivre l'évolution dans le
temps — pas d'IA générative, un simple questionnaire structuré.

Dimensions inspirées des pratiques Kanban/Lean couvertes par cette
application (flux, qualité, prévisibilité) plutôt qu'un modèle de maturité
générique : chaque dimension correspond à quelque chose que l'app mesure
ou permet d'observer.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional

import pandas as pd
import yaml

from services.paths import history_path as _history_path

HISTORY_PATH = _history_path("maturity_history.yaml")

# Dimensions évaluées (1 à 5). Libellé court utilisé comme clé de stockage,
# description longue affichée dans le formulaire.
DIMENSIONS: Dict[str, str] = {
    "visibilite_flux": "Visibilité du flux (le statut réel de chaque ticket est-il clair pour tous ?)",
    "limitation_wip": "Limitation du travail en cours (le WIP est-il limité et respecté ?)",
    "previsibilite": "Prévisibilité (les délais annoncés sont-ils fiables ?)",
    "qualite": "Qualité (taux de défauts, couverture de test, régressions maîtrisées)",
    "amelioration_continue": "Amélioration continue (les rétros débouchent-elles sur des actions suivies ?)",
    "collaboration": "Collaboration (communication fluide entre les rôles/équipes)",
    "automatisation": "Automatisation (CI/CD, tests automatisés, déploiements)",
    "dette_technique": "Gestion de la dette technique (visible, priorisée, traitée régulièrement)",
}


def load_maturity_history() -> List[Dict[str, Any]]:
    """Charge l'historique des auto-évaluations (liste de records triés par date)."""
    if not HISTORY_PATH.exists():
        return []
    with open(HISTORY_PATH, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)
    if not data or "evaluations" not in data:
        return []
    records = data["evaluations"]
    return sorted(records, key=lambda r: r.get("date", ""))


def save_maturity_evaluation(scores: Dict[str, int], notes: str = "") -> None:
    """Ajoute une nouvelle auto-évaluation à l'historique persistant (fichier YAML)."""
    history = load_maturity_history()
    record = {
        "date": pd.Timestamp.now().strftime("%Y-%m-%d %H:%M"),
        "scores": {k: int(v) for k, v in scores.items()},
        "notes": notes or "",
    }
    history.append(record)

    HISTORY_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(HISTORY_PATH, "w", encoding="utf-8") as f:
        yaml.safe_dump({"evaluations": history}, f, allow_unicode=True, sort_keys=False)


def get_latest_evaluation(history: List[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    """Dernière auto-évaluation enregistrée, ou None si aucune."""
    return history[-1] if history else None


def build_radar_dataframe(evaluation: Optional[Dict[str, Any]]) -> pd.DataFrame:
    """Construit un DataFrame {Dimension, Score} prêt pour un radar chart."""
    columns = ["Dimension", "Score"]
    if not evaluation:
        return pd.DataFrame(columns=columns)

    scores = evaluation.get("scores", {})
    rows = [
        {"Dimension": label, "Score": scores.get(key, 0)}
        for key, label in DIMENSIONS.items()
    ]
    return pd.DataFrame(rows, columns=columns)


def build_trend_dataframe(history: List[Dict[str, Any]]) -> pd.DataFrame:
    """
    Construit un DataFrame long (Date, Dimension, Score) pour tracer
    l'évolution de chaque dimension au fil des auto-évaluations successives.
    """
    columns = ["Date", "Dimension", "Score"]
    if not history:
        return pd.DataFrame(columns=columns)

    rows = []
    for record in history:
        date = record.get("date")
        scores = record.get("scores", {})
        for key, label in DIMENSIONS.items():
            if key in scores:
                rows.append({"Date": date, "Dimension": label, "Score": scores[key]})

    return pd.DataFrame(rows, columns=columns)
