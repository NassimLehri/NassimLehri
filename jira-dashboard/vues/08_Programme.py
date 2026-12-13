"""
vues/08_Programme.py
=======================
Vue Programme : agrégation des indicateurs clés à travers plusieurs
équipes (inspiré du concept "ART Flow" de SAFe).

Fonctionne aussi bien en configuration multi-projets classique
(JIRA_PROJECT=PROJ1,PROJ2,... ou JIRA_JQL multi-projets) qu'en mono-projet
avec des équipes distinguées autrement (via team_field dans
config/workflow.yaml, ex: par Composant) — la colonne "Équipe" (services/
metrics.py) gère cette équivalence en amont, cette page n'a pas besoin de
savoir laquelle des deux configurations est utilisée.
"""

from __future__ import annotations

import plotly.express as px
import streamlit as st

from services.charts import flag_partial_period, scope_caption
from services.filters import render_filters
from services.metrics import load_workflow_config
from services.team_diagnostics import diagnose_team_aliases, unmatched_aliases
from services.programme import (
    compute_programme_summary,
    compute_programme_throughput_trend,
    compute_team_health_scatter,
    find_multi_team_tickets,
)

st.title("🗂️ Vue Programme")
st.caption(
    "Comparaison des indicateurs clés à travers plusieurs équipes. Regroupe par projet Jira "
    "si vous en avez plusieurs (JIRA_PROJECT=PROJ1,PROJ2,...), ou par team_field "
    "(config/workflow.yaml) si vous distinguez vos équipes autrement au sein d'un même projet "
    "(ex: par Composant)."
)

if st.session_state.get("tickets_df") is None:
    st.warning("Aucune donnée chargée. Retournez à la page d'accueil pour charger les tickets Jira.")
    st.stop()

df = st.session_state["tickets_df"]
config = load_workflow_config()

# Un alias d'équipe qui ne correspond à aucun ticket n'a aucun effet et ne
# produit aucune erreur : on le signale ici, là où l'équipe apparaît
# fragmentée, plutôt que de laisser croire que la configuration est ignorée.
if config.get("team_aliases") and "_equipe_brute" in df.columns:
    _alias_problems = unmatched_aliases(diagnose_team_aliases(df, config))
    if not _alias_problems.empty:
        st.warning(
            f"⚠️ {len(_alias_problems)} alias d'équipe (`team_aliases`) sans effet ou à vérifier : "
            "voir Administration › « Vérifier mes alias d'équipe » pour le détail et les "
            "corrections proposées."
        )

if "Équipe" not in df.columns or df["Équipe"].nunique(dropna=True) <= 1:
    st.info(
        "Cette page compare plusieurs équipes entre elles — une seule est actuellement "
        "détectée. Si vous avez plusieurs projets Jira, configurez-les dans `JIRA_PROJECT` "
        "(séparés par des virgules) ou `JIRA_JQL`. Si vous n'avez qu'un seul projet mais "
        "plusieurs équipes distinguées autrement (ex: par Composant), ajoutez dans "
        "`config/workflow.yaml` :\n\n```yaml\nteam_field: Composant\n```"
    )
    st.stop()

filtered_df = render_filters(df)
if filtered_df.empty:
    st.info("Aucun ticket ne correspond aux filtres sélectionnés.")
    st.stop()

# =======================================================================
# Tableau comparatif par équipe
# =======================================================================
st.subheader("Comparatif par équipe")

summary = compute_programme_summary(filtered_df, config)

if summary.empty:
    st.info("Pas assez de données pour construire le comparatif.")
    st.stop()

st.dataframe(summary, width="stretch", hide_index=True)

multi_team_tickets = find_multi_team_tickets(filtered_df)
if not multi_team_tickets.empty:
    st.caption(
        f"ℹ️ {len(multi_team_tickets)} ticket(s) rattaché(s) à PLUSIEURS équipes à la fois — "
        "chacun compte dans le total de CHAQUE équipe concernée ci-dessus (donc aussi dans le "
        "résultat si vous filtrez sur une seule de ces équipes), ce qui peut faire apparaître "
        "une équipe inattendue dans le tableau."
    )
    with st.expander(f"Voir le{'s' if len(multi_team_tickets) > 1 else ''} {len(multi_team_tickets)} ticket(s) concerné(s)"):
        st.dataframe(multi_team_tickets, width="stretch", hide_index=True)

col1, col2 = st.columns(2)

with col1:
    cycle_df = summary.dropna(subset=["Cycle Time moyen (j)"])
    if not cycle_df.empty:
        fig = px.bar(
            cycle_df,
            x="Équipe",
            y="Cycle Time moyen (j)",
            title="Cycle Time moyen par équipe",
            color="Équipe",
        )
        st.plotly_chart(fig, width="stretch", key="programme_cycle_time_chart")
    else:
        st.info("Cycle Time non disponible pour ces équipes.")

with col2:
    fig = px.bar(
        summary,
        x="Équipe",
        y="Débit (terminés)",
        title="Débit (tickets terminés) par équipe",
        color="Équipe",
    )
    st.plotly_chart(fig, width="stretch", key="programme_debit_chart")

st.divider()

# =======================================================================
# Santé d'équipe — efficacité vs prévisibilité
# =======================================================================
st.subheader("🧭 Santé d'équipe (efficacité vs prévisibilité)")
st.caption(
    "Repérage visuel pour un coach agile/lean : les deux axes sont orientés \"plus haut = "
    "mieux\". Une équipe en bas à gauche (peu efficace ET peu prévisible) est un candidat "
    "naturel pour un accompagnement — pas un jugement automatique, un point de départ de "
    "conversation. Prévisibilité = P50/P85 du Cycle Time (proche de 100% = peu d'écart entre "
    "le cas typique et le pire cas raisonnable, donc peu de surprises)."
)

health = compute_team_health_scatter(filtered_df)
health_plot = health.dropna(subset=["Efficacité de flux moyenne (%)", "Prévisibilité (%)"])

if health_plot.empty:
    st.info(
        "Pas assez de données pour ce graphique (nécessite au moins quelques tickets fermés "
        "avec Flow Time/Lead Time/Cycle Time calculables par équipe)."
    )
else:
    fig = px.scatter(
        health_plot,
        x="Efficacité de flux moyenne (%)",
        y="Prévisibilité (%)",
        size="Nb tickets",
        color="Équipe",
        text="Équipe",
        title="Santé d'équipe : efficacité vs prévisibilité",
        range_x=[0, 100],
        range_y=[0, 100],
    )
    fig.update_traces(textposition="top center")
    st.plotly_chart(fig, width="stretch", key="programme_health_scatter")

    excluded = len(health) - len(health_plot)
    if excluded:
        st.caption(
            f"ℹ️ {excluded} équipe(s) non affichée(s) : pas assez de tickets fermés avec Cycle "
            "Time connu pour calculer une prévisibilité fiable."
        )

st.divider()

# =======================================================================
# Tendance du débit par équipe
# =======================================================================
st.subheader("Tendance du débit par équipe")

granularite = st.radio(
    "Granularité", ["Semaine", "Mois"], index=0, horizontal=True, key="programme_granularite"
)
freq = "W" if granularite == "Semaine" else "ME"

trend = compute_programme_throughput_trend(filtered_df, config, freq=freq)

if not trend.empty:
    fig = px.line(
        trend,
        x="Période",
        y="Tickets terminés",
        color="Équipe",
        markers=True,
        title="Débit par équipe dans le temps",
    )
    _partial = flag_partial_period(fig, freq)
    st.plotly_chart(fig, width="stretch", key="programme_trend_chart")
    scope_caption("nombre de tickets terminés", f"chaque {granularite.lower()}, selon la date de fermeture", _partial)
else:
    st.info("Pas assez de tickets terminés pour tracer une tendance.")

st.divider()

# =======================================================================
# Répartition des anomalies par équipe
# =======================================================================
st.subheader("Anomalies par équipe")

anos_col1, anos_col2 = st.columns(2)
with anos_col1:
    if summary["Anomalies ouvertes"].notna().any():
        fig = px.bar(summary, x="Équipe", y="Anomalies ouvertes", title="Anomalies ouvertes par équipe", color="Équipe")
        st.plotly_chart(fig, width="stretch", key="programme_anos_ouvertes")
with anos_col2:
    if summary["Anomalies fermées"].notna().any():
        fig = px.bar(summary, x="Équipe", y="Anomalies fermées", title="Anomalies fermées par équipe", color="Équipe")
        st.plotly_chart(fig, width="stretch", key="programme_anos_fermees")
