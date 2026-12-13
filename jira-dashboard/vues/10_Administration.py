"""
vues/10_Administration.py
============================
Page d'administration :
- Contrôles de cohérence de workflow.yaml.
- Vérification des calculs sur un échantillon de tickets, complétude des données.
- Pages consultées (compteur local).
- Inspection des champs d'un ticket (écart avec une requête ou un export Jira).
- Test de connexion Jira.
- Liste des statuts détectés dans les tickets récupérés.
- Configuration des statuts métier (mapping workflow.yaml).
- Purge du cache (mémoire Streamlit + disque).
"""

from __future__ import annotations

import streamlit as st
from ui.config_assistant import render_config_assistant
from services.errors import report
from services.metrics import load_workflow_config
from ui.admin_config import render_config_tab
from ui.admin_data import render_data_tab
from ui.admin_connexion import render_connexion_tab
from ui.admin_usage import render_usage_tab

st.title("⚙️ Administration")

# Page découpée en onglets (auparavant ~7 écrans d'affilée) : réglages, vérification des données,
# connexion / performance, utilisation. Les sections sont inchangées, seulement rangées.
from services.tab_links import open_requested_tab
open_requested_tab("vues/10_Administration.py")   # lien vers un onglet précis (?onglet=assistant...)
_tab_assistant, _tab_config, _tab_data, _tab_connexion, _tab_usage = st.tabs(
    ['🧭 Assistant', '⚙️ Configuration', '🔎 Vérifier les données', '🔌 Connexion & performance', '📈 Utilisation'],
    key="admin_onglet", on_change="rerun",
)

with _tab_assistant:
    try:
        render_config_assistant(load_workflow_config(), st.session_state.get("tickets_df"))
    except Exception as exc:  # workflow.yaml illisible : l'erreur est détaillée dans l'onglet Configuration
        st.error(f"Assistant indisponible : {report('Administration : assistant de configuration', exc)}")

with _tab_config:
    render_config_tab()

with _tab_data:
    render_data_tab()

with _tab_connexion:
    render_connexion_tab()

with _tab_usage:
    render_usage_tab()

