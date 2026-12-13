"""
vues/05_DORA.py
=================
Indicateurs inspirés de DORA, calculés depuis Jira. Chaque indicateur est une
approximation (voir services/dora.py) : seul celui qui reste comparable aux
repères DORA reçoit un palier Elite / High / Medium / Low.
"""

from __future__ import annotations

import plotly.express as px
import streamlit as st

from services.dora import (
    BAND_COLORS,
    INDICATORS,
    assess_change_failure_rate,
    change_failure_rate,
    classify_dora_band,
    delivery_days,
    deployment_frequency,
    lead_time_for_change,
    mttr,
)
from services.filters import render_filters
from services.metrics import load_workflow_config
from services.formatting import fmt_days, is_missing

st.title("🚀 Indicateurs DORA (approchés depuis Jira)")
st.caption(
    "Jira ne voit ni les déploiements ni les incidents de production : ces indicateurs sont des "
    "approximations. Un palier DORA n'est affiché que lorsque la mesure reste comparable aux repères "
    "publiés ; les autres servent à suivre une TENDANCE dans le temps."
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

freq_df = deployment_frequency(filtered_df, config)
livraisons = delivery_days(filtered_df, config)
ltc = lead_time_for_change(filtered_df)
mttr_res = mttr(filtered_df, config)
cfr = change_failure_rate(filtered_df, config)

st.subheader("Synthèse")


def _render_band_badge(column, value: float | None, metric_key: str) -> None:
    band = classify_dora_band(value, metric_key)
    if band is None:
        column.caption("Palier : — (pas assez de données)")
        return
    color = BAND_COLORS[band]
    column.markdown(
        f"<span style='background-color:{color};color:white;padding:2px 10px;"
        f"border-radius:10px;font-size:0.85em;font-weight:600'>{band}</span>",
        unsafe_allow_html=True,
    )


def _no_band(column) -> None:
    column.caption("Pas de palier DORA : non comparable (voir plus bas).")


c1, c2, c3, c4 = st.columns(4)
c1.metric(
    INDICATORS["deployment_frequency"]["court"],
    f"{livraisons['jours_livraison']} jour(s)",
    help=INDICATORS["deployment_frequency"]["explication"],
)
c1.caption(
    "≈ Deployment Frequency · "
    f"{livraisons['nb_tickets']} ticket(s) livré(s)"
    + (f" sur {livraisons['periode_j']} jours, soit {livraisons['par_jour'] * 7:.1f} jour(s) de livraison par semaine."
       if livraisons["par_jour"] is not None else ".")
)
_render_band_badge(c1, livraisons["par_jour"], "deployment_frequency")

c2.metric(
    INDICATORS["lead_time"]["court"],
    fmt_days(ltc['moyenne_j']),
    help=INDICATORS["lead_time"]["explication"],
)
c2.caption("≈ Lead Time for Change (début dev → fermeture)"
           + ("" if is_missing(ltc['mediane_j']) else f" · médiane : {fmt_days(ltc['mediane_j'])}"))
_no_band(c2)

c3.metric(
    INDICATORS["mttr"]["court"],
    fmt_days(mttr_res['moyenne_j']),
    help=INDICATORS["mttr"]["explication"],
)
_scope = ", ".join(mttr_res["environnements"]) if mttr_res["environnements"] else "tous environnements"
c3.caption(
    f"≈ MTTR · {mttr_res['nb']} anomalie(s) fermée(s), {_scope}"
    + ("" if is_missing(mttr_res['mediane_j']) else f" ; médiane : {fmt_days(mttr_res['mediane_j'])}")
)
_no_band(c3)

c4.metric(
    INDICATORS["change_failure_rate"]["court"],
    f"{cfr['taux_pct']:.1f} %" if cfr["taux_pct"] is not None else "—",
    help=INDICATORS["change_failure_rate"]["explication"],
)
cfr_check = assess_change_failure_rate(cfr, filtered_df, config)
c4.caption("≈ Change Failure Rate (retravail avant production)"
           + ("" if cfr_check["reliable"] else f" · taux peu fiable {cfr_check['reason']}"))
_no_band(c4)

with st.expander("ℹ️ Ce que mesure chaque indicateur, et pourquoi un seul palier DORA"):
    st.markdown("\n".join(
        f"- **{spec['libelle']}** (≈ {spec['dora']}) : {spec['explication']}" for spec in INDICATORS.values()
    ))
    st.caption(
        "Paliers Elite / High / Medium / Low : repères issus des rapports « State of DevOps » "
        "(DORA/Google), tels que couramment cités ; ils varient légèrement d'un rapport à l'autre. "
        "Pour rapprocher le délai de résolution d'un MTTR, renseignez incident_environments "
        "(ex. [Production]) dans workflow.yaml."
    )

st.divider()

col1, col2 = st.columns(2)
with col1:
    st.subheader("Tickets livrés par sprint")
    if not freq_df.empty:
        fig = px.bar(freq_df, x="Sprint", y="Déploiements", title="Tickets atteignant un statut de déploiement",
                     labels={"Déploiements": "Tickets livrés"})
        st.plotly_chart(fig, width="stretch", key="dora_deployment_frequency")
    else:
        st.info("Aucun ticket livré sur la période filtrée.")

with col2:
    st.subheader("Cycle Time – distribution")
    if not ltc["serie"].empty:
        fig = px.histogram(x=ltc["serie"], nbins=30, labels={"x": "Cycle Time (j)"},
                           title="Début du développement → fermeture (jours)")
        fig.update_layout(yaxis_title="Tickets")
        st.plotly_chart(fig, width="stretch", key="dora_lead_time_for_change")
    else:
        st.info("Pas assez de données pour un histogramme.")

col3, col4 = st.columns(2)
with col3:
    st.subheader("Résolution des anomalies – distribution")
    if not mttr_res["serie"].empty:
        fig = px.histogram(x=mttr_res["serie"], nbins=30, labels={"x": "Création → fermeture (j)"},
                           title=f"Anomalies ({_scope})")
        fig.update_layout(yaxis_title="Anomalies")
        st.plotly_chart(fig, width="stretch", key="dora_mttr")
    else:
        st.info("Aucune anomalie fermée sur la période filtrée.")

with col4:
    st.subheader("Retours en développement")
    if cfr["nb_deploiements"]:
        fig = px.pie(
            names=["Sans retour", "Renvoyés en développement"],
            values=[cfr["nb_deploiements"] - cfr["nb_rollback"], cfr["nb_rollback"]],
            title="Tickets livrés ou testés",
            hole=0.4,
        )
        st.plotly_chart(fig, width="stretch", key="dora_change_failure_rate")
        st.caption(
            f"{cfr['nb_rollback']} ticket(s) renvoyé(s) en développement sur {cfr['nb_deploiements']}."
        )
    else:
        st.info("Aucun ticket livré sur la période filtrée.")
