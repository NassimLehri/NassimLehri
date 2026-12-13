"""
services/theme.py
===================
Thème Plotly partagé par TOUTE l'application — enregistré une seule fois
(apply_brand_theme(), appelé depuis app.py avant le routage des pages) et
appliqué automatiquement à CHAQUE graphique de chaque page, sans avoir à
modifier individuellement les dizaines d'appels px.*/go.* existants.

Contexte : seules 4 pages sur 17 reprenaient la couleur de marque
(#1F4E79, voir .streamlit/config.toml et VERSION_HISTORY.txt v70) dans leurs
graphiques — les autres utilisaient la palette par défaut de Plotly
(bleu/rouge/vert génériques), sans rapport avec l'identité visuelle de
l'app. Plutôt que de modifier chaque graphique un par un (des dizaines
d'appels, risque élevé d'en oublier ou d'en casser un), Plotly permet de
définir un template GLOBAL : tout graphique qui ne spécifie pas sa propre
couleur hérite automatiquement de cette palette.

Ce mécanisme ne touche QUE les couleurs par défaut (categorical colorway)
— les couleurs EXPLICITEMENT choisies ailleurs dans le code pour leur
SENS (vert=bon/fermé, orange=vigilance, rouge=alerte/dépassement — ex:
les repères P50/P85/P95, les limites de contrôle, les badges de statut)
restent INCHANGÉES et continuent de primer, comme il se doit : ce ne
sont pas des choix esthétiques arbitraires à uniformiser, mais des
couleurs qui PORTENT un sens (vert/orange/rouge = sévérité croissante)
qu'il ne faut surtout pas mélanger avec la palette de marque.
"""

from __future__ import annotations

import copy

import plotly.express as px
import plotly.io as pio

TEMPLATE_NAME = "marque_jira_analytics"

# Couleur de marque en premier (toujours utilisée pour la première série
# d'un graphique à catégorie unique ou la première catégorie d'un
# graphique multi-catégories), puis une palette complémentaire choisie
# pour rester lisible sur fond blanc et suffisamment distincte même pour
# un daltonien (alternance de teintes contrastées, pas des dégradés d'une
# même couleur qui se confondraient).
BRAND_COLORWAY = [
    "#1F4E79",  # Bleu marque (couleur primaire de l'app, .streamlit/config.toml)
    "#F2A541",  # Orange doux
    "#4A90A4",  # Bleu-vert
    "#9B5DE5",  # Violet
    "#7B9E3F",  # Vert olive
    "#E15554",  # Rouge corail
    "#48A9A6",  # Turquoise
    "#C9ADA7",  # Beige rosé
    "#4D5B6A",  # Gris bleu foncé
    "#E8C547",  # Jaune doré
]


def apply_brand_theme() -> None:
    """
    Enregistre le template de marque auprès de Plotly et le définit comme
    template PAR DÉFAUT pour tout graphique créé ensuite dans ce process
    (px.bar, px.line, px.scatter, go.Figure...), sans qu'aucune page n'ait
    à le préciser explicitement. Idempotent (peut être appelée plusieurs
    fois sans effet de bord) — utile si plusieurs pages l'appelaient
    chacune par sécurité plutôt que de dépendre d'un unique point d'entrée.
    """
    # copy.deepcopy (pas une simple référence) : pio.templates["plotly"]
    # renvoie l'objet RÉELLEMENT enregistré par Plotly — le muter en place
    # modifierait le template de base partagé par tout le process, pas
    # seulement NOTRE template nommé.
    template = copy.deepcopy(pio.templates["plotly"])
    template.layout.colorway = BRAND_COLORWAY
    pio.templates[TEMPLATE_NAME] = template
    pio.templates.default = TEMPLATE_NAME
    px.defaults.color_discrete_sequence = BRAND_COLORWAY
