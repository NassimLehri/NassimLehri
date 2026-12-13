"""
ui/anomalies_detail.py
======================
Onglet « 📋 Détail anomalies » de la page Tests / Xray (analyse détaillée des
anomalies : contrôle des données, délais, objectifs, créées / corrigées, backlog
par environnement, versions). Extrait tel quel de vues/06_Tests_Xray.py pour
alléger la page ; les calculs restent dans services/anomalies.py.
"""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import streamlit as st

from services.anomalies import (
    compute_data_quality,
    compute_unclassified_statuses,
    filter_anomalies,
    list_environments,
)
from services.charts import box_plot_caption
from services.colors import PRIORITY_COLORS
from services.formatting import fmt_days
from ui.anomalies_backlog import render_backlog_age, render_backlog_by_environment, render_anomalies_by_version
from ui.anomalies_fix_delay import render_fix_delay
from ui.anomalies_fix_targets import render_fix_targets
from ui.anomalies_trends import render_created_vs_fixed, render_counts_by_period, render_time_distribution, render_top20


def render_anomalies_detail(filtered_df: pd.DataFrame, config: dict) -> None:
    """Affiche l'onglet « Détail anomalies » pour les tickets filtrés."""
    # =======================================================================
    # 4. Analyse détaillée des anomalies (statut, priorité, tendance, top 20)
    # =======================================================================
    st.subheader("Analyse détaillée des anomalies")
    st.caption(
        "Caractéristiques propres aux tickets de type anomalie dans la sélection "
        "actuelle (indépendamment des liens vers d'autres tickets ci-dessus)."
    )

    anomaly_types = config.get("issue_types", {}).get("anomaly", ["Bug", "Anomalie"])

    if "Type Groupe" in filtered_df.columns:
        anos_df = filtered_df[filtered_df["Type Groupe"] == "anomaly"].copy()
    elif "Type" in filtered_df.columns:
        anos_df = filtered_df[filtered_df["Type"].isin(anomaly_types)].copy()
    else:
        anos_df = pd.DataFrame()

    if anos_df.empty:
        st.info("Aucune anomalie ne correspond aux filtres sélectionnés.")
    else:
        # ---------------------------------------------------------------
        # Filtre COMBINÉ priorité + environnement, en TÊTE d'onglet : s'applique à TOUT l'onglet
        # (indicateurs, boîtes à moustaches, créées / corrigées, délais, objectifs, backlog, versions).
        # ---------------------------------------------------------------
        _prio_rank = ["Highest", "Critique", "Blocker", "High", "Haute", "Medium", "Moyenne", "Low", "Basse", "Lowest"]
        _prio_present = list(anos_df["Priorité"].dropna().unique()) if "Priorité" in anos_df.columns else []
        _prio_options = sorted(_prio_present, key=lambda p: (_prio_rank.index(p) if p in _prio_rank else 99, str(p)))
        _env_options = list_environments(anos_df)
        st.markdown("**🎚️ Filtre des anomalies : priorité et environnement**")
        # Même convention que les filtres de la barre latérale : liste vide = pas de filtre. Les options
        # sont calculées APRÈS les filtres de gauche (on ne peut restreindre que ce qu'ils laissent passer)
        # et la sélection en session est purgée des valeurs devenues indisponibles (sinon Streamlit lève
        # une erreur quand un filtre de gauche resserre la liste après un choix ici).
        for _key, _opts in (("anos_filter_prio", _prio_options), ("anos_filter_env", _env_options)):
            if _key in st.session_state:
                _pruned = [v for v in st.session_state[_key] if v in _opts]
                if _pruned != st.session_state[_key]:
                    st.session_state[_key] = _pruned
        ff1, ff2 = st.columns(2)
        sel_prios = ff1.multiselect(
            "Priorités", _prio_options, key="anos_filter_prio", placeholder="Toutes les priorités",
            help="Priorité ACTUELLE du ticket. Vide = toutes. Se combine (ET) avec le filtre « Priorité » de la barre de gauche, "
            "qui s'applique en premier et limite les choix proposés ici.",
        )
        sel_envs = ff2.multiselect(
            "Environnements", _env_options, key="anos_filter_env", placeholder="Tous les environnements",
            help="Une anomalie constatée dans plusieurs environnements est retenue dès que l'un d'eux est "
            "sélectionné. « Non renseigné » = environnement vide. Vide = tous.",
        )
        _n_before = len(anos_df)
        anos_df = filter_anomalies(anos_df, sel_prios or None, sel_envs or None)
        st.caption(
            f"{len(anos_df)} anomalie(s) retenue(s) sur {_n_before} (après les filtres de la barre de gauche) — "
            "le filtre s'applique à tout cet onglet."
        )
        if anos_df.empty:
            st.info("Aucune anomalie ne correspond à ce filtre priorité / environnement.")
            return
        st.divider()

        with st.expander("🩺 Contrôle des données anomalies (à lire après un rechargement)"):
            st.caption(
                "Vérifie que les champs et statuts attendus sont bien présents : un faible pourcentage "
                "signale un champ non configuré ou non rechargé, ou un workflow qui contourne le statut « prête ». "
                "« Terminées sans « prête » » : anomalies terminées jamais passées par le statut « prête » ; "
                "« dont exclues du délai » : celles qui n'ont pas de délai de correction (sans repli possible "
                "sur le début du développement)."
            )
            dq = compute_data_quality(anos_df, config)
            st.dataframe(dq, width="stretch", hide_index=True)
            unclassified = compute_unclassified_statuses(anos_df, config)
            if unclassified.empty:
                st.success("Tous les statuts des anomalies sont classés dans workflow.yaml.")
            else:
                st.warning(
                    "Statuts portés par des anomalies mais absents de toutes les listes du workflow "
                    "(`backlog_statuses`, `active_statuses`, `closing_statuses`, `cancelled_statuses`, "
                    "`suspended_statuses`, `anomaly_ready_status`) — à classer, notamment dans `active_statuses` :"
                )
                st.dataframe(unclassified, width="stretch", hide_index=True)

        ano_kpi_1, ano_kpi_2, ano_kpi_3, ano_kpi_4 = st.columns(4)

        with ano_kpi_1:
            st.metric("Anomalies", len(anos_df))

        with ano_kpi_2:
            if "Cycle Time (j)" in anos_df.columns:
                cycle_moyen = anos_df["Cycle Time (j)"].dropna().mean()
                st.metric("Cycle Time moyen", fmt_days(cycle_moyen))
            else:
                st.metric("Cycle Time moyen", "—")

        with ano_kpi_3:
            if "Lead Time (j)" in anos_df.columns:
                lead_moyen = anos_df["Lead Time (j)"].dropna().mean()
                st.metric("Lead Time moyen", fmt_days(lead_moyen))
            else:
                st.metric("Lead Time moyen", "—")

        with ano_kpi_4:
            if "Flow Time (j)" in anos_df.columns:
                flow_moyen = anos_df["Flow Time (j)"].dropna().mean()
                st.metric("Flow Time moyen", fmt_days(flow_moyen))
            else:
                st.metric("Flow Time moyen", "—")

        st.divider()

        ano_col_1, ano_col_2 = st.columns(2)

        with ano_col_1:
            if "Statut" in anos_df.columns:
                ano_status_counts = anos_df["Statut"].fillna("Non renseigné").value_counts().reset_index()
                ano_status_counts.columns = ["Statut", "Nombre"]
                fig = px.bar(ano_status_counts, x="Statut", y="Nombre", text="Nombre", title="Répartition des anomalies par statut")
                st.plotly_chart(fig, width="stretch", key="anos_repartition_statut")
            else:
                st.info("La colonne Statut n'est pas disponible.")

        with ano_col_2:
            if "Priorité" in anos_df.columns:
                ano_priority_counts = anos_df["Priorité"].fillna("Non renseigné").value_counts().reset_index()
                ano_priority_counts.columns = ["Priorité", "Nombre"]
                fig = px.bar(ano_priority_counts, x="Priorité", y="Nombre", text="Nombre", title="Répartition des anomalies par priorité")
                st.plotly_chart(fig, width="stretch", key="anos_repartition_priorite")
            else:
                st.info("La colonne Priorité n'est pas disponible.")

        st.divider()

        ano_col_3, ano_col_4 = st.columns(2)

        with ano_col_3:
            if "Cycle Time (j)" in anos_df.columns:
                ano_cycle_df = anos_df.dropna(subset=["Cycle Time (j)"]).copy()
                if not ano_cycle_df.empty:
                    fig = px.box(
                        ano_cycle_df,
                        x="Priorité" if "Priorité" in ano_cycle_df.columns else None,
                        y="Cycle Time (j)",
                        color="Priorité" if "Priorité" in ano_cycle_df.columns else None,
                        color_discrete_map=PRIORITY_COLORS,
                        points="all",
                        title="Cycle Time des anomalies par priorité",
                        hover_data=[c for c in ["Ticket", "Résumé", "Statut", "Assigné", "Sprint"] if c in ano_cycle_df.columns],
                    )
                    st.plotly_chart(fig, width="stretch", key="anos_cycle_time_priorite")
                    box_plot_caption(points_shown=True)
                else:
                    st.info("Pas assez de données Cycle Time pour les anomalies.")
            else:
                st.info("La colonne Cycle Time (j) n'est pas disponible.")

        with ano_col_4:
            if "Flow Time (j)" in anos_df.columns:
                ano_flow_df = anos_df.dropna(subset=["Flow Time (j)"]).copy()
                if not ano_flow_df.empty:
                    fig = px.box(
                        ano_flow_df,
                        x="Priorité" if "Priorité" in ano_flow_df.columns else None,
                        y="Flow Time (j)",
                        color="Priorité" if "Priorité" in ano_flow_df.columns else None,
                        color_discrete_map=PRIORITY_COLORS,
                        points="all",
                        title="Flow Time des anomalies par priorité",
                        hover_data=[c for c in ["Ticket", "Résumé", "Statut", "Assigné", "Sprint"] if c in ano_flow_df.columns],
                    )
                    st.plotly_chart(fig, width="stretch", key="anos_flow_time_priorite")
                    box_plot_caption(points_shown=True)
                else:
                    st.info("Pas assez de données Flow Time pour les anomalies.")
            else:
                st.info("La colonne Flow Time (j) n'est pas disponible.")

        st.divider()

        render_created_vs_fixed(anos_df)
        render_fix_delay(anos_df, config, sel_prios, sel_envs, _env_options)
        render_fix_targets(anos_df, config, _prio_options)
        render_backlog_age(anos_df, config, _prio_options)
        render_backlog_by_environment(anos_df, config)
        render_anomalies_by_version(anos_df, config)
        render_counts_by_period(anos_df)
        render_time_distribution(anos_df)
        render_top20(anos_df)
