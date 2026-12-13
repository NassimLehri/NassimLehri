"""
vues/01_Dashboard.py
======================
Résumé exécutif : KPIs moyens, répartitions (statut/composant/type),
relation Story Points / Développement, distribution du Flow Time, Top 20
tickets les plus longs.

Les analyses de tendance et de prévisibilité (Cycle Time avec percentiles,
CFD, WIP, aging, efficacité de flux, débit) vivent sur la page "Flux" — pas
dupliquées ici, une moyenne seule masquant la variabilité réelle. L'analyse
détaillée des anomalies (statut/priorité/tendance/top 20) vit sur la page
"Tests / Xray".
"""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import streamlit as st

from services.charts import box_plot_caption

from services.filters import render_filters
from services.metrics import build_kpi_summary, compute_kpi_deltas, load_workflow_config
from services.formatting import fmt_days
from ui.synthese_pdf import render_synthese_pdf_button

st.title("📊 Dashboard")
st.caption(
    "Résumé exécutif. Pour l'analyse de tendance et de prévisibilité (Cycle Time avec "
    "percentiles, CFD, WIP, aging, débit), voir la page **🌊 Flux**. Pour le détail des "
    "anomalies, voir la page **🧪 Tests / Xray**."
)

if st.session_state.get("tickets_df") is None:
    st.warning("Aucune donnée chargée. Retournez à la page d'accueil pour charger les tickets Jira.")
    st.stop()

df = st.session_state["tickets_df"]
config = load_workflow_config()

filtered_df = render_filters(df)

if filtered_df.empty:
    st.info("Aucun ticket ne correspond aux filtres sélectionnés.")
    st.stop()

kpis = build_kpi_summary(filtered_df, config)
deltas = compute_kpi_deltas(filtered_df, config, window_days=30)

# Un-pager PDF (Dashboard + DORA + dernier sprint) sur la sélection filtrée — auparavant sur l'Accueil, sans filtre.
render_synthese_pdf_button(filtered_df, config, st.session_state.get("issues") or [])


def _delta_arg(key: str) -> str | None:
    """Formate le delta pour st.metric (30 derniers jours vs 30 jours précédents), None si non calculable."""
    value = deltas.get(key)
    if value is None or pd.isna(value):
        return None
    sign = "+" if value > 0 else ""
    return f"{sign}{value:.1f} j vs 30j précédents"


def _top_n_plus_autres(series: pd.Series, n: int = 8) -> pd.DataFrame:
    """
    Regroupe une série de comptages en Top N + 'Autres', pour garder un
    graphique lisible même quand la colonne source a beaucoup de valeurs
    distinctes (ex: 30+ statuts réels sur une instance Jira hétérogène).
    """
    counts = series.fillna("Non renseigné").value_counts()
    if len(counts) <= n:
        result = counts.reset_index()
    else:
        top = counts.head(n)
        autres = pd.Series({"Autres": counts.iloc[n:].sum()})
        result = pd.concat([top, autres]).reset_index()
    result.columns = ["Catégorie", "Nombre"]
    return result


# ---------------------------------------------------------------------
# Indicateurs clés
# ---------------------------------------------------------------------
st.subheader("Indicateurs clés")
st.caption(
    "Les tendances (flèches) comparent les tickets fermés dans les 30 derniers jours aux "
    "30 jours précédents — une baisse est une amélioration pour ces métriques (délai plus "
    "court), d'où la couleur verte associée à une flèche vers le bas."
)
c1, c2, c3, c4 = st.columns(4)
c1.metric(
    "Cycle Time moyen",
    fmt_days(kpis['cycle_time_moyen']),
    delta=_delta_arg("cycle_time_moyen"),
    delta_color="inverse",
)
c2.metric(
    "Lead Time moyen",
    fmt_days(kpis['lead_time_moyen']),
    delta=_delta_arg("lead_time_moyen"),
    delta_color="inverse",
)
c3.metric(
    "Temps Analyse moyen",
    fmt_days(kpis['temps_analyse_moyen']),
    delta=_delta_arg("temps_analyse_moyen"),
    delta_color="inverse",
)
c4.metric(
    "Temps Développement moyen",
    fmt_days(kpis['temps_dev_moyen']),
    delta=_delta_arg("temps_dev_moyen"),
    delta_color="inverse",
)

with st.expander("ℹ️ Comment sont calculés les temps ?"):
    st.markdown(
        """
Les temps affichés sont calculés à partir de l'historique des transitions de statut Jira.

- Temps Analyse : temps entre le passage en ANALYSE MÉTIER et le passage en GO POUR DEV.
- Temps Analyse Technique : temps cumulé passé dans le statut Analyse Technique.
- Temps Développement : temps entre le premier passage en développement et le passage en En test (configurable par type de ticket).
- Temps Tests : temps entre le passage en En test et le passage en Approuvé.
- Cycle Time : temps entre le premier passage en développement et la fermeture.
- Lead Time : temps entre la date de création Jira et la date de fermeture.

Pour les tickets de type Story et Task, le début de développement retenu peut venir du ticket parent ou de la première sous-tâche passée en En cours de dev, En Cours ou In Progress.

Les temps sont calculés en heures calendaires à partir des dates Jira. Ils peuvent donc inclure les nuits, week-ends, jours fériés, périodes d'attente ou périodes sans activité réelle.

**Moyenne vs réalité** : les valeurs ci-dessus sont des moyennes, qui masquent la variabilité réelle. Pour une vision fiable de la prévisibilité (percentiles P50/P85/P95), voir la page **🌊 Flux**.

**Tendances** : comparaison des tickets fermés dans les 30 derniers jours vs les 30 jours
précédents. N'apparaît que si les deux périodes ont des tickets fermés en nombre suffisant.
"""
    )

c5, c6, c7, c8 = st.columns(4)
c5.metric(
    "Temps Attente Info moyen",
    fmt_days(kpis['temps_attente_info_moyen']),
    delta=_delta_arg("temps_attente_info_moyen"),
    delta_color="inverse",
)
c6.metric(
    "Temps de Réaction moyen",
    fmt_days(kpis.get("temps_reaction_moyen")),
    delta=_delta_arg("temps_reaction_moyen"),
    delta_color="inverse",
    help="Délai entre la création du ticket et le démarrage réel du travail — l'attente AVANT de commencer, pas en cours de route.",
)
c7.metric("Anomalies ouvertes", kpis["anomalies_ouvertes"])
c8.metric("Anomalies fermées", kpis["anomalies_fermees"])

# N'apparaît que si en_recette est configuré (voir config/workflow.yaml) :
# reste invisible par défaut pour ne rien changer chez les utilisateurs
# qui n'ont pas cette phase distincte des tests techniques.
if "Recette (j)" in filtered_df.columns and filtered_df["Recette (j)"].notna().any():
    st.divider()
    temps_recette_moyen = filtered_df["Recette (j)"].mean()
    rc1, _, _, _ = st.columns(4)
    rc1.metric(
        "Temps de Recette moyen",
        f"{temps_recette_moyen:.1f} j",
        help="Distinct du temps de Tests technique — mesure spécifiquement la phase de recette/UAT côté métier.",
    )

st.divider()

# ---------------------------------------------------------------------
# Répartitions
# ---------------------------------------------------------------------
_med_cycle = filtered_df["Cycle Time (j)"].dropna().median() if "Cycle Time (j)" in filtered_df.columns else None
_med_lead = filtered_df["Lead Time (j)"].dropna().median() if "Lead Time (j)" in filtered_df.columns else None
if pd.notna(_med_cycle) or pd.notna(_med_lead):
    st.caption(
        "Médianes (moins sensibles aux quelques tickets très longs que les moyennes ci-dessus) : "
        f"Cycle Time {_med_cycle:.1f} j · Lead Time {_med_lead:.1f} j. "
        "Un grand écart moyenne/médiane signale une traîne de tickets très longs : "
        "présentez plutôt la médiane et les percentiles."
        if pd.notna(_med_cycle) and pd.notna(_med_lead)
        else "Médiane (moins sensible aux quelques tickets très longs que la moyenne) : "
        f"{_med_cycle if pd.notna(_med_cycle) else _med_lead:.1f} j."
    )

st.subheader("Répartitions")
# Graphique « par composant » seulement si des composants sont renseignés (sinon, pas d'encadré vide).
comp_counts = filtered_df["Composant"].dropna().value_counts().reset_index() if "Composant" in filtered_df else pd.DataFrame()
if not comp_counts.empty:
    col3, col4, col5 = st.columns(3)
else:
    col3, col5 = st.columns(2)
    col4 = None

with col3:
    status_counts = _top_n_plus_autres(filtered_df["Statut"], n=8)
    fig = px.bar(
        status_counts.sort_values("Nombre", ascending=True),
        x="Nombre",
        y="Catégorie",
        orientation="h",
        text="Nombre",
        title="Répartition des statuts (Top 8 + Autres)",
    )
    st.plotly_chart(fig, width="stretch", key="repartition_statuts")

if col4 is not None:
    with col4:
        comp_counts.columns = ["Composant", "Nombre"]
        fig = px.bar(comp_counts, x="Composant", y="Nombre", title="Répartition par composant")
        st.plotly_chart(fig, width="stretch", key="repartition_composant")

with col5:
    if "Type" in filtered_df.columns:
        type_counts = filtered_df["Type"].fillna("Non renseigné").value_counts().reset_index()
        type_counts.columns = ["Type", "Nombre"]
        fig = px.bar(type_counts, x="Type", y="Nombre", text="Nombre", title="Répartition par type")
        st.plotly_chart(fig, width="stretch", key="repartition_type")

st.divider()

# ---------------------------------------------------------------------
# Relation Story Points / Temps de développement
# ---------------------------------------------------------------------
st.subheader("Relation Story Points / Temps de développement")

if "Story Points" not in filtered_df.columns:
    st.info("La colonne Story Points n'est pas disponible. Vérifiez story_points_field dans config/workflow.yaml.")
elif "Développement (j)" not in filtered_df.columns:
    st.info("La colonne Développement (j) n'est pas disponible.")
else:
    sp_dev_df = filtered_df.dropna(subset=["Story Points", "Développement (j)"]).copy()

    if not sp_dev_df.empty:
        fig = px.scatter(
            sp_dev_df,
            x="Story Points",
            y="Développement (j)",
            color="Type",
            hover_data=["Ticket", "Résumé", "Statut"],
            title="Story Points vs Développement",
        )
        st.plotly_chart(fig, width="stretch", key="story_points_vs_dev")
    else:
        st.info("Pas assez de tickets avec Story Points et Développement renseignés.")

st.divider()

# ---------------------------------------------------------------------
# Flow Time
# ---------------------------------------------------------------------
st.subheader("Distribution du Flow Time")

if "Flow Time (j)" in filtered_df.columns:
    flow_df = filtered_df.dropna(subset=["Flow Time (j)"])
    if not flow_df.empty:
        fig = px.box(flow_df, y="Flow Time (j)", color="Type", title="Distribution du Flow Time")
        st.plotly_chart(fig, width="stretch", key="flow_time_distribution")
        box_plot_caption()
    else:
        st.info("Pas assez de données de Flow Time disponibles.")

st.divider()

# ---------------------------------------------------------------------
# Top 20 tickets les plus longs
# ---------------------------------------------------------------------
st.subheader("Top 20 tickets les plus longs (Cycle Time)")
top20 = filtered_df.dropna(subset=["Cycle Time (j)"]).sort_values("Cycle Time (j)", ascending=False).head(20)
if not top20.empty:
    fig = px.bar(
        top20,
        x="Cycle Time (j)",
        y="Ticket",
        orientation="h",
        color="Type" if "Type" in top20.columns else None,
        title="Top 20 – Cycle Time (jours)",
        hover_data=["Résumé", "Statut", "Assigné"],
    )
    # Toutes les clés affichées (Plotly en sautait une sur deux) : hauteur proportionnelle au nombre de barres.
    fig.update_layout(yaxis={"categoryorder": "total ascending", "dtick": 1, "title": None},
                      height=max(350, 28 * len(top20) + 120))
    st.plotly_chart(fig, width="stretch", key="top20_cycle_time")
else:
    st.info("Pas assez de données pour établir un classement.")
