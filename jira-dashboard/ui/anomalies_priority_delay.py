"""
ui/anomalies_priority_delay.py
==============================
Section repliée « Détail par priorité » du Délai de correction (Tests / Xray > Détail anomalies) : délais par
priorité et par période, comparaison des mesures. Déplacée telle quelle depuis ui/anomalies_fix_delay.py.
"""

from __future__ import annotations


import plotly.express as px
import streamlit as st

from services.anomalies import (
    common_delay_population,
    compute_delay_by_period_and_priority,
    compute_fix_delay_by_group,
    compute_measure_comparison,
    compute_priority_delay_by_priority,
    explain_population_gap,
)
from services.charts import flag_partial_period, scope_caption
from services.colors import PRIORITY_COLORS


def render_priority_delay(anos_delay_df, config) -> None:
    """Délais par priorité et par période, et comparaison des mesures (section repliée)."""
    with st.expander("🔎 Détail par priorité : résumé, tendance par priorité, comparaison des mesures", expanded=False):
        # Délai par priorité : deux définitions du départ, tous environnements confondus
        st.markdown("**🎚️ Délais par priorité et par période**")
        st.caption(
            "Deux mesures, sur les anomalies retenues par le **filtre priorité / environnement** ci-dessus (par défaut "
            "tous environnements confondus), regroupées par "
            "période de **fermeture** et par priorité ACTUELLE : (1) **« prête » → terminée** (départ = "
            "statut « prête à traiter » du projet) ; (2) **depuis la priorité → terminée** (départ = « prête », ou le "
            "DERNIER passage à High ou Highest s'il est postérieur, même si la priorité a été modifiée depuis ; "
            "sans passage urgent, identique à la mesure 1). Les filtres de la page s'appliquent."
        )
        has_delivery = "Délai prête → livraison (j)" in anos_delay_df.columns and anos_delay_df["Délai prête → livraison (j)"].notna().any()
        pc1, pc2, pc3, pc4 = st.columns([1.3, 1.2, 1.2, 0.9])
        prio_measure = pc1.radio(
            "Mesure",
            ["« Prête » → terminée", "Depuis la priorité → terminée"]
            + (["« Prête » → livraison", "Depuis la priorité → livraison"] if has_delivery else []),
            key="anos_prio_measure",
            help="Les mesures « livraison » s'arrêtent au statut de livraison (`anomaly_delivery_status`, ex. « Livraison » "
            "sur LIVE) : correction + test, sans l'attente de mise en production. Période = date de livraison.",
        )
        prio_gran = pc2.radio(
            "Granularité", ["Semaine", "Mois", "Trimestre", "Année"], index=1, horizontal=True, key="anos_prio_gran"
        )
        prio_min = pc3.number_input(
            "Minimum d'anomalies par point", min_value=1, max_value=20, value=2, key="anos_prio_min",
            help="Une médiane sur une seule anomalie ne dit rien : les points sous ce seuil sont masqués.",
        )
        prio_stat = pc4.radio("Indicateur", ["Médiane", "Moyenne", "P85"], key="anos_prio_stat")
        prio_stat_col = {"Médiane": "Médiane (j)", "Moyenne": "Moyenne (j)", "P85": "P85 (j)"}[prio_stat]
        same_pop = st.checkbox(
            "Comparer sur les mêmes anomalies (celles qui ont les deux mesures)",
            value=True,
            key="anos_prio_same_pop",
            help="Quelques anomalies n'ont qu'une des deux mesures (priorité changée après la fermeture). Coché, les DEUX "
            "mesures portent sur exactement les mêmes tickets : la différence ne vient alors que du point de départ.",
        )
        _gap = explain_population_gap(anos_delay_df)
        prio_df = common_delay_population(anos_delay_df) if same_pop else anos_delay_df
        st.caption(
            f"Anomalies terminées avec les deux mesures : **{_gap['communes']}** · seulement « prête » : {_gap['seulement_pretes']} "
            f"(priorité changée après la fermeture) · seulement « priorité » : {_gap['seulement_priorite']}. "
            + ("Les graphes et tableaux ci-dessous portent sur les **" + str(_gap["communes"]) + " anomalies communes**."
               if same_pop else "⚠️ Les deux mesures portent ici sur des anomalies différentes : elles ne sont pas comparables.")
        )
        comparison = compute_measure_comparison(anos_delay_df)
        if not comparison.empty:
            st.markdown("**Les deux mesures côte à côte (mêmes anomalies)**")
            st.dataframe(comparison, width="stretch", hide_index=True)
            st.caption(
                "Écart = mesure depuis la priorité − mesure depuis « prête ». Toujours ≤ 0 : le départ « depuis la priorité » est "
                "le plus tardif de « prête » et du dernier changement de priorité, donc le délai ne peut qu'être plus court ou égal."
            )
        prio_freq = {"Semaine": "W", "Mois": "ME", "Trimestre": "QE", "Année": "YE"}[prio_gran]
        prio_col = {
            "« Prête » → terminée": "Délai de correction (j)",
            "Depuis la priorité → terminée": "Délai depuis la priorité (j)",
            "« Prête » → livraison": "Délai prête → livraison (j)",
            "Depuis la priorité → livraison": "Délai depuis la priorité → livraison (j)",
        }[prio_measure]
        is_delivery = prio_measure.endswith("livraison")
        prio_date_col = "Date livraison (anomalie)" if is_delivery else "Date terminé (anomalie)"
        if is_delivery:
            prio_df = anos_delay_df  # mesures « livraison » : pas de population commune avec les mesures « terminée »
            st.caption("Mesure « livraison » : anomalies passées par le statut de livraison, regroupées par date de livraison.")

        if prio_col == "Délai de correction (j)":
            prio_summary = compute_fix_delay_by_group(prio_df, "Priorité")
        else:
            prio_summary = compute_priority_delay_by_priority(prio_df, prio_col)
        if prio_summary.empty:
            st.info("Aucune anomalie terminée avec une priorité et un délai exploitables dans cette sélection.")
        else:
            st.markdown("**Résumé par priorité** " + ("(mêmes anomalies pour les deux mesures)" if same_pop else "(toutes les anomalies de chaque mesure)"))
            st.dataframe(prio_summary, width="stretch", hide_index=True)

            by_period = compute_delay_by_period_and_priority(
                prio_df, prio_col, prio_freq, min_tickets=int(prio_min), date_col=prio_date_col
            )
            if by_period.empty:
                st.info("Aucun point ne atteint le minimum d'anomalies par période et par priorité.")
            else:
                fig_pp = px.line(
                    by_period, x="Période", y=prio_stat_col, color="Priorité", markers=True,
                    color_discrete_map=PRIORITY_COLORS,
                    hover_data=[c for c in ["Médiane (j)", "Moyenne (j)", "P85 (j)"] if c != prio_stat_col] + ["Nb anomalies"],
                    title=f"Délai {({"Médiane": "médian", "Moyenne": "moyen", "P85": "P85"})[prio_stat]} par priorité — {prio_measure} (par {prio_gran.lower()} de {"livraison" if is_delivery else "fermeture"})",
                )
                fig_pp.update_layout(yaxis_title="Jours")
                _partial_pp = flag_partial_period(fig_pp, prio_freq)
                st.plotly_chart(fig_pp, width="stretch", key="anos_prio_period_chart")
                scope_caption(f"jours ({prio_stat.lower()})", f"anomalies fermées dans chaque {prio_gran.lower()}", _partial_pp)

                pivot = by_period.pivot(index="Période", columns="Priorité", values=prio_stat_col)
                pivot.index = pivot.index.strftime("%Y-%m-%d")
                st.markdown(f"**{prio_stat_col} par période et par priorité**")
                st.dataframe(pivot, width="stretch")
                st.download_button(
                    "⬇️ Exporter en CSV (période × priorité)",
                    data=by_period.assign(Période=by_period["Période"].dt.strftime("%Y-%m-%d")).to_csv(
                        index=False, sep=";", decimal=","
                    ).encode("utf-8-sig"),
                    file_name=f"delai_anomalies_par_priorite_{prio_gran.lower()}.csv",
                    mime="text/csv",
                    key="anos_prio_csv",
                )

