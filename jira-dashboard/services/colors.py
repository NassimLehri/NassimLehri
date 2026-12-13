"""
services/colors.py
===================
Palette de couleurs sémantiques partagée entre toutes les pages, pour que
Priorité et Type Groupe aient toujours la même couleur d'un graphique à
l'autre plutôt qu'une assignation automatique différente par Plotly sur
chaque graphique pris isolément (ex: "Critique" rouge sur un graphique,
bleu sur un autre).

Les valeurs non présentes dans ces dictionnaires reçoivent automatiquement
une couleur de la palette Plotly par défaut (pas d'erreur, juste une
cohérence partielle si vos libellés de priorité diffèrent de la
convention FR ci-dessous, ex: "High"/"Low" plutôt que "Haute"/"Basse").
"""

from __future__ import annotations

PRIORITY_COLORS = {
    "Critique": "#d62728",  # rouge
    "Highest": "#d62728",
    "Haute": "#ff7f0e",  # orange
    "High": "#ff7f0e",
    "Moyenne": "#1f77b4",  # bleu
    "Medium": "#1f77b4",
    "Basse": "#2ca02c",  # vert
    "Low": "#2ca02c",
    "Lowest": "#2ca02c",
    "Non renseigné": "#7f7f7f",  # gris
}

# Sévérité (distincte de la priorité) : du plus grave (rouge) au moins grave (vert).
SEVERITY_COLORS = {
    "Bloquante": "#d62728", "Blocker": "#d62728",
    "Critique": "#e8590c", "Critical": "#e8590c",
    "Majeure": "#ff7f0e", "Major": "#ff7f0e",
    "Mineure": "#2ca02c", "Minor": "#2ca02c",
    "Triviale": "#98df8a", "Trivial": "#98df8a",
}

TYPE_GROUPE_COLORS = {
    "feature": "#1f77b4",  # bleu
    "task": "#2ca02c",  # vert
    "anomaly": "#d62728",  # rouge
    "test": "#9467bd",  # violet
    "test_execution": "#8c564b",  # brun
    "test_plan": "#e377c2",  # rose
    "other": "#7f7f7f",  # gris
}
