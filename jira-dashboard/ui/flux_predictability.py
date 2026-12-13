"""
ui/flux_predictability.py
=========================
Onglets « Prévisibilité », « Carte de contrôle » et « Classe de Service » de la
page Flux, extraits tels quels de vues/03_Flux.py.
"""

from __future__ import annotations

from typing import Optional

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from services.charts import flag_partial_period, scope_caption
from services.flow import (
    compute_control_limits,
    compute_control_limits_trend,
    compute_cycle_time_by_priority,
    compute_percentiles,
    compute_predictability_trend,
)
from services.metrics import build_trend_alert, compute_latest_vs_previous_delta
from services.formatting import fmt_days
from services.workflow_config import exclude_cancelled
from services.flow_predictability import MEASURE_THRESHOLDS, delivery_commitment_table


def commitment_source(filtered_df: pd.DataFrame, config: Optional[dict] = None) -> pd.DataFrame:
    """Tickets fermés de la sélection, annulés exclus (ils ne sont pas livrés), une ligne par ticket."""
    if filtered_df is None or filtered_df.empty or "Date fermeture" not in filtered_df.columns:
        return pd.DataFrame()
    done = exclude_cancelled(filtered_df, config or {})
    return done[pd.to_datetime(done["Date fermeture"], errors="coerce").notna()]


def _commitment_block(filtered_df: pd.DataFrame, config: Optional[dict] = None) -> None:
    """Tableau de prévisibilité (rapport Lean) : Cycle Time ou Lead Time, par type ou par priorité."""
    st.markdown("**Tableau de prévisibilité : engagement de délai**")
    c1, c2 = st.columns(2)
    measure = c1.radio("Délai", list(MEASURE_THRESHOLDS), horizontal=True, key="commitment_measure",
                       format_func=lambda m: m.replace(" (j)", ""),
                       help="Cycle Time : du début du développement à la fermeture. Lead Time : de la création à "
                            "la fermeture (ce que voit le demandeur).")
    group = c2.radio("Par", ["Type", "Priorité"], horizontal=True, key="commitment_group",
                     help="Priorité : valeur actuelle du ticket.")
    table = delivery_commitment_table(commitment_source(filtered_df, config), group=group, measure=measure)
    if table.empty:
        st.info(f"Aucun ticket fermé avec un {measure.replace(' (j)', '')} calculé dans la sélection.")
        return
    st.caption("Part des tickets terminés en au plus x jours, et dispersion P85 / P50 : proche de 1, les délais "
               "sont réguliers ; au-delà de 2, le pire cas raisonnable est loin du cas typique. Le P85 est le "
               "meilleur repère pour s'engager sur un délai. À lire avec prudence sous 10 tickets (n).")
    st.dataframe(table.rename(columns={"Groupe": group}), width="stretch", hide_index=True,
                 key="delivery_commitment_table")


def render_predictability(filtered_df: pd.DataFrame, scatter_df: pd.DataFrame, freq: str, granularite: str,
                          config: Optional[dict] = None) -> None:
    """Onglet 🎯 Prévisibilité : Cycle Time par ticket, percentiles et tendance."""
    st.subheader("🎯 Prévisibilité — Cycle Time par ticket")
    st.caption(
        "Un point par ticket terminé. Plus utile qu'une simple moyenne : révèle la "
        "variabilité réelle et permet un engagement de délai fiable (ex: \"85% des "
        "tickets sont terminés en 12 jours ou moins\")."
    )

    if not scatter_df.empty:
        percentiles = compute_percentiles(scatter_df["Cycle Time (j)"])

        cols = st.columns(4)
        for col, p in zip(cols, [50, 70, 85, 95]):
            val = percentiles.get(p)
            col.metric(f"P{p}", fmt_days(val))

        fig = px.scatter(
            scatter_df,
            x="Date fermeture",
            y="Cycle Time (j)",
            color="Type",
            hover_data=["Ticket"],
            title="Cycle Time par ticket, avec percentiles",
        )
        colors = {50: "#2ca02c", 70: "#1f77b4", 85: "#ff7f0e", 95: "#d62728"}
        for p in [50, 70, 85, 95]:
            val = percentiles.get(p)
            if val is not None:
                fig.add_hline(
                    y=val,
                    line_dash="dash",
                    line_color=colors[p],
                    annotation_text=f"P{p} = {val:.1f} j",
                    annotation_position="right",
                )
        st.plotly_chart(fig, width="stretch", key="cycle_time_scatter")

        st.markdown("**Évolution de la prévisibilité dans le temps**")
        st.caption(
            "Prévisibilité = P50 ÷ P85 du Cycle Time, par période — proche de 100% signifie que le "
            "cas typique et le pire cas raisonnable se ressemblent (peu de surprises). Calculée "
            "uniquement sur les périodes ayant au moins 5 tickets fermés (sinon un percentile n'a "
            "pas de sens statistique) ; ces périodes restent visibles dans le graphique, avec un "
            "point manquant plutôt qu'un chiffre trompeur."
        )
        pred_trend = compute_predictability_trend(filtered_df, freq=freq)
        if pred_trend.empty or pred_trend["Prévisibilité (%)"].notna().sum() < 2:
            st.info("Pas assez de données pour une tendance de prévisibilité dans le temps.")
        else:
            alerte_pred = build_trend_alert(
                "Prévisibilité",
                compute_latest_vs_previous_delta(pred_trend, "Prévisibilité (%)", min_count=5),
                higher_is_better=True,
                unite="%",
            )
            if alerte_pred:
                st.warning(alerte_pred)
            fig_pred = px.line(
                pred_trend,
                x="Période",
                y="Prévisibilité (%)",
                markers=True,
                title="Prévisibilité (P50/P85 du Cycle Time) dans le temps",
                hover_data=["Nb tickets"],
            )
            fig_pred.update_yaxes(range=[0, 105])
            _partial = flag_partial_period(fig_pred, freq)
            st.plotly_chart(fig_pred, width="stretch", key="predictability_trend_chart")
            scope_caption("% (P50 / P85 du Cycle Time)", f"tickets fermés dans chaque {granularite.lower()} (date de fermeture)", _partial)
    else:
        st.info("Pas assez de tickets fermés avec un Cycle Time calculé pour cette sélection.")

    # Hors de la condition : en Lead Time, le tableau reste utile même sans aucun Cycle Time calculé.
    _commitment_block(filtered_df, config)


def render_control_chart(filtered_df: pd.DataFrame, scatter_df: pd.DataFrame, freq: str) -> None:
    """Onglet 📈 Carte de contrôle statistique."""
    st.subheader("📈 Carte de contrôle statistique")
    st.caption(
        "Alternative aux percentiles : limites de contrôle (moyenne ± 2σ/3σ) pour "
        "distinguer la variation normale du processus (cause commune) d'un point "
        "réellement hors norme (cause spéciale à investiguer en priorité). "
        "⚠️ Sur un petit échantillon, un point extrême peut fausser ses propres "
        "limites (effet de masquage) — à interpréter avec prudence si peu de tickets.\n\n"
        "Les limites (traits pointillés) restent volontairement FIXES sur toute la "
        "sélection : c'est ce qui permet de repérer un point réellement anormal par "
        "rapport à comment l'équipe a toujours fonctionné. Des limites qui bougeraient "
        "à chaque période suivraient une dérive progressive au lieu de la révéler. La "
        "**courbe bleue** (moyenne mobile par période) sert à voir cette dérive "
        "éventuelle, sans perdre la référence fixe."
    )

    with st.expander("ℹ️ Comment sont calculées ces limites, et que signifient-elles ?"):
        st.markdown(
            """
**Le calcul** (σ = sigma = écart-type, une mesure de la dispersion des valeurs autour de la moyenne) :

- `UCL 2σ = Moyenne + 2 × écart-type`
- `UCL 3σ = Moyenne + 3 × écart-type`

La moyenne et l'écart-type sont calculés sur le Cycle Time de tous les tickets fermés de la
sélection actuelle.

**Ce que ça signifie** : c'est la convention classique du contrôle statistique de processus
(Shewhart, popularisée en Lean/Six Sigma). Dans un processus stable, la quasi-totalité des
valeurs individuelles se situent naturellement dans ces plages, par pur hasard habituel du
processus (variation dite "cause commune" — un ticket un peu plus gros, une US un peu plus
complexe...) :

- **±2σ** ≈ 95% des valeurs attendues → zone de vigilance
- **±3σ** ≈ 99,7% des valeurs attendues → au-delà, ce n'est plus une simple coïncidence

Un ticket qui dépasse la limite à 3σ sort donc de cette fourchette très largement majoritaire :
statistiquement, il n'est plus dû au hasard habituel du processus, mais à une **cause spéciale** —
quelque chose d'identifiable et évitable (bloqué en attente d'une équipe externe, oublié, périmètre
qui a explosé en cours de route...), à investiguer en priorité en rétro.

*Exemple concret : Moyenne = 8j, écart-type = 3j → UCL 2σ = 8 + 2×3 = 14j, UCL 3σ = 8 + 3×3 = 17j.
Un ticket à 20 jours dépasse largement les deux — pas "juste un peu long", un vrai candidat pour
comprendre ce qui s'est passé.*
            """
        )

    if not scatter_df.empty:
        limits = compute_control_limits(scatter_df["Cycle Time (j)"])
        if limits.get("mean") is not None:
            c1, c2, c3 = st.columns(3)
            c1.metric("Moyenne", f"{limits['mean']:.1f} j")
            c2.metric("Limite de contrôle (2σ)", f"{limits['ucl_2s']:.1f} j")
            c3.metric("Limite de contrôle (3σ)", f"{limits['ucl_3s']:.1f} j")

            nb_hors_controle = int((scatter_df["Cycle Time (j)"] > limits["ucl_3s"]).sum())
            if nb_hors_controle:
                st.warning(f"⚠️ {nb_hors_controle} ticket(s) au-delà de la limite de contrôle à 3σ (cause spéciale probable).")

            fig_control = px.scatter(
                scatter_df,
                x="Date fermeture",
                y="Cycle Time (j)",
                color="Type",
                hover_data=["Ticket"],
                title="Carte de contrôle du Cycle Time",
            )
            fig_control.add_hline(y=limits["mean"], line_color="green", annotation_text=f"Moyenne = {limits['mean']:.1f}j")
            fig_control.add_hline(
                y=limits["ucl_2s"], line_dash="dash", line_color="orange", annotation_text="UCL 2σ"
            )
            fig_control.add_hline(
                y=limits["ucl_3s"], line_dash="dash", line_color="red", annotation_text="UCL 3σ"
            )

            # Moyenne MOBILE par période, superposée aux limites FIXES ci-dessus :
            # les limites ne bougent pas (référence stable pour repérer une anomalie
            # ponctuelle), cette courbe montre si le niveau général dérive dans le
            # temps sans supprimer cette référence — voir la discussion complète
            # dans la légende de l'onglet et VERSION_HISTORY.txt (v84).
            limits_trend = compute_control_limits_trend(filtered_df, freq=freq)
            valid_trend = limits_trend.dropna(subset=["Moyenne (j)"])
            if len(valid_trend) >= 2:
                alerte_ct = build_trend_alert(
                    "Cycle Time moyen",
                    compute_latest_vs_previous_delta(valid_trend, "Moyenne (j)", min_count=5),
                    higher_is_better=False,
                    unite="j",
                )
                if alerte_ct:
                    st.warning(alerte_ct)
                fig_control.add_trace(
                    go.Scatter(
                        x=valid_trend["Période"],
                        y=valid_trend["Moyenne (j)"],
                        name="Moyenne mobile par période",
                        mode="lines+markers",
                        line=dict(color="blue", width=2),
                    )
                )

            st.plotly_chart(fig_control, width="stretch", key="control_chart")
        else:
            st.info("Pas assez de tickets pour calculer des limites de contrôle fiables.")
    else:
        st.info("Pas assez de tickets fermés pour cette analyse.")


def render_class_of_service(filtered_df: pd.DataFrame, freq: str = "ME", granularite: str = "Mois") -> None:
    """Onglet 🚦 Classe de Service : Cycle Time par priorité."""
    st.subheader("🚦 Classe de Service — Cycle Time par priorité")
    st.caption(
        "Les tickets Critique/Haute vont-ils *vraiment* plus vite que les autres ? "
        "Comparaison directe des percentiles de Cycle Time par priorité."
    )

    cos_df = compute_cycle_time_by_priority(filtered_df)

    if not cos_df.empty:
        fig = go.Figure()
        for p, color in [("P50 (j)", "#2ca02c"), ("P85 (j)", "#ff7f0e"), ("P95 (j)", "#d62728")]:
            fig.add_trace(go.Bar(name=p, x=cos_df["Priorité"], y=cos_df[p], marker_color=color))
        fig.update_layout(barmode="group", title="Cycle Time (percentiles) par priorité", yaxis_title="Jours")
        st.plotly_chart(fig, width="stretch", key="class_of_service_chart")
        st.dataframe(cos_df, width="stretch", hide_index=True)
    else:
        st.info("Pas assez de données (Priorité et Cycle Time requis) pour cette analyse.")

    _inflation_block(filtered_df, freq, granularite)


def _inflation_block(filtered_df: pd.DataFrame, freq: str, granularite: str) -> None:
    """Inflation des priorités : part des tickets créés en priorité haute, et part rehaussée ensuite."""
    from services.priority_inflation import priority_inflation, priority_rank
    st.markdown("**Inflation des priorités**")
    st.caption(f"Par {granularite.lower()} de création : priorité à la création (avant tout changement dans Jira) "
               "et part des tickets rehaussés ensuite. Quand presque tout est « haute », la priorité ne trie plus "
               "rien et les tickets urgents ne vont plus plus vite (comparez avec le Cycle Time par priorité "
               "ci-dessus).")
    summary, mix = priority_inflation(filtered_df, freq)
    if summary.empty:
        st.info("Pas de ticket daté avec une priorité dans la sélection.")
        return
    fig = go.Figure()
    palette = {0: "#c0392b", 1: "#e67e22", 2: "#5b8db8", 3: "#9ecae1", 4: "#d9e7f2"}   # du plus au moins urgent
    for name in mix["Priorité à la création"].cat.categories:
        part = mix[mix["Priorité à la création"] == name]
        fig.add_trace(go.Bar(x=part["Période"], y=part["Tickets"], name=str(name),
                             marker_color=palette.get(priority_rank(name), "#b0b0b0")))
    fig.update_layout(barmode="stack", height=340, title="Tickets créés par priorité à la création",
                      legend=dict(orientation="h", y=-0.2, traceorder="normal"), margin=dict(t=50))
    _partial = flag_partial_period(fig, freq)
    st.plotly_chart(fig, width="stretch", key="priority_mix_chart")
    fig2 = go.Figure()
    for col, color in (("Priorité haute à la création (%)", "#d62728"), ("Rehaussés ensuite (%)", "#ff7f0e")):
        fig2.add_trace(go.Scatter(x=summary["Période"], y=summary[col], name=col.replace(" (%)", ""),
                                  mode="lines+markers", line=dict(color=color)))
    fig2.update_layout(height=300, yaxis=dict(range=[0, 105], title="% des tickets créés"),
                       legend=dict(orientation="h", y=-0.25), margin=dict(t=30))
    flag_partial_period(fig2, freq)
    st.plotly_chart(fig2, width="stretch", key="priority_inflation_chart")
    scope_caption("% des tickets créés", f"tickets créés dans chaque {granularite.lower()}", _partial)
    if (summary["Priorités reconnues (%)"] < 100).any():
        st.caption("« Priorité haute » : Highest, High, Bloquant, Critique, Haute, Majeure… La part haute est "
                   "calculée sur les priorités reconnues ; les autres libellés sont écartés (voir « Priorités "
                   "reconnues »).")
    with st.expander("Tableau"):
        st.dataframe(summary, width="stretch", hide_index=True)
