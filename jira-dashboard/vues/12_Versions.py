"""
vues/12_Versions.py
======================
Vue Roadmap par Version Jira — orientée Product Owner / Product Manager :
avancement de livraison par version plutôt que par sprint ou ticket
individuel. Un ticket visant plusieurs versions à la fois compte dans
l'avancement de chacune (voir services/versions.py).

Récupère aussi la date de sortie prévue de chaque version (appel Jira
séparé, le champ fixVersions d'un ticket ne contient que le nom) et la
compare à une date estimée calculée à partir de la célérité historique,
pour répondre à "est-on dans les temps ?" — pas seulement "combien reste
fait".
"""

from __future__ import annotations

import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from services.cache import config_signature, get_cached_version_dates
from services.filters import render_filters
from services.errors import report
from services.jira_client import JiraAPIError, JiraConfig, JiraConfigError
from services.metrics import load_workflow_config, split_multivalue
from services.sprint import (
    build_sprint_directory,
    compute_average_celerity,
    compute_velocity_trend,
    load_sprint_manual_data,
)
from services.versions import (
    compute_team_throughput_per_business_day,
    compute_version_burnup,
    compute_version_summary,
    latest_team_size,
)

st.title("📦 Versions (releases)")
st.caption(
    "Avancement par version de livraison (Story Points terminés / total), avec date de "
    "sortie prévue et date estimée d'après le rythme actuel — pour répondre à \"est-on dans "
    "les temps ?\", pas seulement \"combien reste à faire\"."
)

if st.session_state.get("tickets_df") is None:
    st.warning("Aucune donnée chargée. Retournez à la page d'accueil pour charger les tickets Jira.")
    st.stop()

df = st.session_state["tickets_df"]
config = load_workflow_config()

if "Version" not in df.columns or df["Version"].dropna().empty:
    st.info(
        "Aucune version (fixVersion) détectée sur les tickets chargés. Vérifiez que vos "
        "tickets Jira ont bien des versions cibles renseignées (champ \"Fix Version/s\")."
    )
    st.stop()

filtered_df = render_filters(df)
if filtered_df.empty:
    st.info("Aucun ticket ne correspond aux filtres sélectionnés.")
    st.stop()

# ---------------------------------------------------------------------
# Dates de sortie (appel Jira séparé, best-effort) : une erreur ici ne
# doit pas empêcher d'afficher le reste de la page (juste sans les dates).
# ---------------------------------------------------------------------
version_dates = {}
try:
    jira_config = JiraConfig.from_env()
    project_keys = (
        sorted(filtered_df["Projet"].dropna().unique().tolist())
        if "Projet" in filtered_df.columns
        else []
    )
    if project_keys:
        signature = config_signature(jira_config)
        version_dates = get_cached_version_dates(signature, project_keys)
except (JiraConfigError, JiraAPIError, Exception):
    pass

# ---------------------------------------------------------------------
# Débit de l'équipe pour la date estimée : célérité par JOUR-DÉVELOPPEUR (comme la page Sprint)
# × effectif prévu. Calculée sur TOUS les sprints chargés (pas sur la sélection filtrée) : c'est
# le rythme de l'équipe, pas celui d'un sous-ensemble de tickets.
# ---------------------------------------------------------------------
cel_jd = None
try:
    _dir = build_sprint_directory(st.session_state.get("issues") or [], config.get("sprint_field", "customfield_10004"))
    if not _dir.empty:
        _avg = compute_average_celerity(compute_velocity_trend(df, _dir, config), _dir)
        cel_jd = _avg.get("celerite_points_jour_dev")
except Exception as exc:
    st.caption(f"Célérité par jour-développeur non calculée ({report('Versions : célérité', exc)}).")
    cel_jd = None
_default_team = latest_team_size(load_sprint_manual_data())
with st.expander("⚙️ Débit de l'équipe utilisé pour les dates estimées", expanded=cel_jd is None):
    st.caption(
        "Date estimée = aujourd'hui + reste à faire ÷ (célérité par jour-développeur × effectif). "
        "La célérité vient de la page Sprint (moyenne des derniers sprints clôturés avec jours-développeur "
        "saisis) ; l'effectif par défaut est celui du dernier sprint saisi."
    )
    team_size = st.number_input(
        "Effectif prévu (développeurs)", min_value=0.0, step=1.0, value=float(_default_team or 0.0), key="versions_team_size"
    )
throughput = compute_team_throughput_per_business_day(cel_jd, team_size)
if throughput is None:
    st.warning(
        "⚠️ Célérité par jour-développeur indisponible (jours-développeur non saisis sur les sprints clôturés, "
        "ou effectif à 0) : les dates estimées utilisent le débit global par jour ouvré, moins fiable car il "
        "ignore la taille de l'équipe. Saisissez les jours-développeur dans la page Sprint."
    )
else:
    st.caption(f"Débit utilisé : **{cel_jd:.2f} pts/jour-dev × {team_size:g} dév = {throughput:.2f} pts/jour ouvré**.")

summary = compute_version_summary(filtered_df, config, version_dates, celerite_points_par_jour_ouvre=throughput)

if summary.empty:
    st.info("Aucun ticket avec version renseignée dans la sélection filtrée actuelle.")
    st.stop()

if not version_dates:
    st.caption(
        "ℹ️ Dates de sortie Jira non récupérées (connexion indisponible, ou aucune date "
        "définie sur vos versions) — l'avancement reste affiché, mais sans comparaison de "
        "délai."
    )

# =======================================================================
# Vue d'ensemble
# =======================================================================
st.subheader("Vue d'ensemble")

c1, c2, c3, c4 = st.columns(4)
c1.metric("Versions actives", len(summary))
c2.metric("Tickets rattachés à une version", int(summary["Nb tickets"].sum()))
avancement_global = None
if summary["SP total"].notna().any() and summary["SP total"].sum() > 0:
    avancement_global = round(summary["SP terminés"].sum() / summary["SP total"].sum() * 100, 1)
c3.metric("Avancement global (SP)", f"{avancement_global} %" if avancement_global is not None else "—")
nb_en_retard = int((summary["Statut délai"] == "En retard").sum())
c4.metric("Versions en retard", nb_en_retard)

fig = px.bar(
    summary.sort_values("Avancement (%)", ascending=True),
    x="Avancement (%)",
    y="Version",
    orientation="h",
    color="Statut délai",
    color_discrete_map={
        "Dans les temps": "#2ca02c",
        "Terminée": "#1f77b4",
        "En retard": "#d62728",
        "Inconnu": "#7f7f7f",
    },
    title="Avancement par version (%)",
    hover_data=["Nb tickets", "SP total", "SP terminés", "Date de sortie prévue", "Date estimée (célérité)"],
)
fig.update_layout(yaxis_title="", xaxis_title="Avancement (%)")
st.plotly_chart(fig, width="stretch", key="versions_avancement_chart")

st.caption(
    "\"Date estimée (célérité)\" est calculée à partir de la célérité par jour-développeur "
    "de l'équipe × l'effectif prévu (repli : débit global par jour ouvré) — une "
    "approximation simple, pas une prévision Monte Carlo (voir la page Prévisions pour une "
    "estimation plus rigoureuse sur un sous-ensemble précis de tickets)."
)

st.divider()

# =======================================================================
# Tableau détaillé
# =======================================================================
st.subheader("Détail par version")
st.dataframe(summary, width="stretch", hide_index=True)

st.divider()

# =======================================================================
# Détail d'une version sélectionnée : burnup + tickets
# =======================================================================
st.subheader("Détail d'une version")

selected_version = st.selectbox("Version", options=list(summary["Version"]))

burnup, sp_total_version = compute_version_burnup(filtered_df, selected_version, config)

if not burnup.empty:
    fig_burnup = go.Figure()
    fig_burnup.add_trace(
        go.Scatter(
            x=burnup["Date"],
            y=burnup["SP terminés cumulés"],
            name="SP terminés (cumulé)",
            mode="lines+markers",
            line=dict(color="#2ca02c"),
        )
    )
    if sp_total_version:
        fig_burnup.add_hline(
            y=sp_total_version,
            line_dash="dash",
            line_color="gray",
            annotation_text=f"Scope actuel = {sp_total_version:.0f} SP",
        )
    fig_burnup.update_layout(
        title=f"Progression de {selected_version} dans le temps",
        xaxis_title="Date",
        yaxis_title="Story Points",
    )
    st.plotly_chart(fig_burnup, width="stretch", key="version_burnup_chart")
    st.caption(
        "⚠️ La ligne \"Scope actuel\" est une référence CONSTANTE (le total de Story Points "
        "de la version aujourd'hui) — si des tickets ont été ajoutés ou retirés de cette "
        "version en cours de route, cette évolution du périmètre n'est pas tracée "
        "rétroactivement, seule la progression réelle (courbe verte) l'est."
    )
else:
    st.info("Pas assez de tickets terminés avec Story Points pour tracer une progression.")

# Un ticket visant plusieurs versions doit apparaître dans le détail de
# CHACUNE d'elles (même logique que le filtre Version en cascade) : on ne
# peut pas utiliser une égalité stricte sur la colonne "Version" (qui peut
# contenir une chaîne combinée "v2.0, v3.0").
mask = filtered_df["Version"].apply(
    lambda v: selected_version in split_multivalue(v)
)
version_tickets = filtered_df[mask]

display_cols = [
    c
    for c in ["Ticket", "Type", "Résumé", "Statut", "Story Points", "Assigné", "Priorité", "Sprint"]
    if c in version_tickets.columns
]
st.dataframe(version_tickets[display_cols], width="stretch", hide_index=True)
