"""
vues/09_Maturite.py
======================
Auto-évaluation de maturité Agile/Kanban/Lean : radar chart + historique
persistant (fichier YAML), sans IA générative — un questionnaire structuré
que l'équipe remplit elle-même, périodiquement, pour suivre son évolution.
"""

from __future__ import annotations

import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from services.maturity import (
    DIMENSIONS,
    build_radar_dataframe,
    build_trend_dataframe,
    get_latest_evaluation,
    load_maturity_history,
    save_maturity_evaluation,
)

st.title("🕸️ Auto-évaluation de maturité")
st.caption(
    "Questionnaire structuré rempli par l'équipe elle-même (pas d'IA générative) : "
    "8 dimensions Agile/Kanban/Lean notées de 1 à 5, visualisées en radar chart, avec un "
    "historique pour suivre l'évolution dans le temps."
)

history = load_maturity_history()
latest = get_latest_evaluation(history)

# =======================================================================
# Radar chart de la dernière auto-évaluation
# =======================================================================
st.subheader("📊 Dernière auto-évaluation")

if latest:
    st.caption(f"Réalisée le {latest['date']}" + (f" — _{latest['notes']}_" if latest.get("notes") else ""))

    radar_df = build_radar_dataframe(latest)

    fig = go.Figure()
    fig.add_trace(
        go.Scatterpolar(
            r=radar_df["Score"],
            theta=[d.split(" (")[0] for d in radar_df["Dimension"]],
            fill="toself",
            name=latest["date"],
        )
    )
    fig.update_layout(
        polar=dict(radialaxis=dict(visible=True, range=[0, 5])),
        showlegend=False,
        title="Radar de maturité",
    )
    st.plotly_chart(fig, width="stretch", key="maturity_radar_chart")

    score_moyen = radar_df["Score"].mean()
    st.metric("Score moyen", f"{score_moyen:.1f} / 5")
else:
    st.info("Aucune auto-évaluation enregistrée pour le moment — remplissez le formulaire ci-dessous.")

st.divider()

# =======================================================================
# Formulaire de nouvelle auto-évaluation
# =======================================================================
st.subheader("📝 Nouvelle auto-évaluation")

with st.form("maturity_form"):
    scores = {}
    for key, label in DIMENSIONS.items():
        default = latest["scores"].get(key, 3) if latest else 3
        scores[key] = st.slider(label, min_value=1, max_value=5, value=default, key=f"maturity_{key}")

    notes = st.text_area("Notes (optionnel) — contexte, décisions, actions envisagées", key="maturity_notes")

    submitted = st.form_submit_button("💾 Enregistrer cette auto-évaluation", type="primary")
    if submitted:
        save_maturity_evaluation(scores, notes)
        st.success("✅ Auto-évaluation enregistrée. Rechargez la page pour voir le radar mis à jour.")
        st.rerun()

st.divider()

# =======================================================================
# Historique et tendance par dimension
# =======================================================================
st.subheader("📈 Évolution dans le temps")

if len(history) < 2:
    st.info("Au moins 2 auto-évaluations sont nécessaires pour tracer une tendance.")
else:
    trend_df = build_trend_dataframe(history)
    trend_df["Dimension courte"] = trend_df["Dimension"].apply(lambda d: d.split(" (")[0])

    fig = px.line(
        trend_df,
        x="Date",
        y="Score",
        color="Dimension courte",
        markers=True,
        title="Évolution des scores par dimension",
    )
    fig.update_layout(yaxis=dict(range=[0, 5]))
    st.plotly_chart(fig, width="stretch", key="maturity_trend_chart")

    with st.expander("📋 Historique complet des auto-évaluations"):
        for record in reversed(history):
            st.markdown(f"**{record['date']}**" + (f" — _{record['notes']}_" if record.get("notes") else ""))
            cols = st.columns(4)
            for i, (key, label) in enumerate(DIMENSIONS.items()):
                cols[i % 4].metric(label.split(" (")[0], record["scores"].get(key, "—"))
            st.divider()
