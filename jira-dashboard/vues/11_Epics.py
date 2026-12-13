"""
vues/11_Epics.py
===================
Vue par Epic — pensée pour un Product Owner ou Product Manager, qui
raisonne en thèmes/fonctionnalités plutôt qu'en tickets individuels.
Regroupe les tickets par epic parente (voir services/epics.py et
extract_epic() dans services/metrics.py pour la détection de liaison).
"""

from __future__ import annotations

import plotly.express as px
import streamlit as st

from services.epics import compute_epic_summary
from services.filters import render_filters
from services.metrics import load_workflow_config

st.title("🧩 Epics")
st.caption(
    "Avancement par epic (Story Points terminés / total) — pour piloter au niveau thème/"
    "fonctionnalité plutôt que ticket par ticket."
)

if st.session_state.get("tickets_df") is None:
    st.warning("Aucune donnée chargée. Retournez à la page d'accueil pour charger les tickets Jira.")
    st.stop()

df = st.session_state["tickets_df"]
config = load_workflow_config()

if "Epic" not in df.columns or df["Epic"].dropna().empty:
    st.info(
        "Aucune liaison ticket → epic détectée. Deux conventions Jira sont reconnues "
        "automatiquement :\n\n"
        "- **Projets \"gérés par l'équipe\"** (nouvelle génération) : détecté automatiquement "
        "via le champ natif \"parent\", aucune configuration nécessaire.\n"
        "- **Projets classiques** : nécessite de configurer `epic_field` dans "
        "`config/workflow.yaml` avec l'identifiant du champ personnalisé \"Epic Link\" de "
        "votre instance (ex: `epic_field: customfield_10014`)."
    )
    st.stop()

filtered_df = render_filters(df)
if filtered_df.empty:
    st.info("Aucun ticket ne correspond aux filtres sélectionnés.")
    st.stop()

summary = compute_epic_summary(filtered_df, config)

if summary.empty:
    st.info("Aucun ticket rattaché à une epic dans la sélection filtrée actuelle.")
    st.stop()

nb_sans_epic = filtered_df["Epic"].isna().sum()
if nb_sans_epic:
    st.caption(
        f"ℹ️ {nb_sans_epic} ticket(s) de la sélection filtrée n'ont pas d'epic détectée et "
        "n'apparaissent pas ci-dessous (voir la page Tickets pour le détail complet)."
    )

# =======================================================================
# Vue d'ensemble
# =======================================================================
st.subheader("Vue d'ensemble")

c1, c2, c3 = st.columns(3)
c1.metric("Epics actives", len(summary))
c2.metric("Tickets rattachés", int(summary["Nb tickets"].sum()))
avancement_global = None
if summary["SP total"].notna().any() and summary["SP total"].sum() > 0:
    avancement_global = round(summary["SP terminés"].sum() / summary["SP total"].sum() * 100, 1)
c3.metric("Avancement global (SP)", f"{avancement_global} %" if avancement_global is not None else "—")

fig = px.bar(
    summary.sort_values("Avancement (%)", ascending=True),
    x="Avancement (%)",
    y="Epic Résumé",
    orientation="h",
    color="Avancement (%)",
    color_continuous_scale=["#d62728", "#ff7f0e", "#2ca02c"],
    range_color=[0, 100],
    title="Avancement par epic (%)",
    hover_data=["Epic", "Nb tickets", "SP total", "SP terminés"],
)
fig.update_layout(yaxis_title="", xaxis_title="Avancement (%)")
st.plotly_chart(fig, width="stretch", key="epics_avancement_chart")

st.divider()

# =======================================================================
# Tableau détaillé
# =======================================================================
st.subheader("Détail par epic")
st.dataframe(summary, width="stretch", hide_index=True)

st.divider()

# =======================================================================
# Détail des tickets d'une epic sélectionnée
# =======================================================================
st.subheader("Tickets d'une epic")

epic_options = dict(zip(summary["Epic"], summary["Epic Résumé"]))
selected_epic = st.selectbox(
    "Epic",
    options=list(epic_options.keys()),
    format_func=lambda k: f"{epic_options[k]} ({k})",
)

epic_tickets = filtered_df[filtered_df["Epic"] == selected_epic]
display_cols = [
    c
    for c in ["Ticket", "Type", "Résumé", "Statut", "Story Points", "Assigné", "Priorité", "Sprint"]
    if c in epic_tickets.columns
]
st.dataframe(epic_tickets[display_cols], width="stretch", hide_index=True)
