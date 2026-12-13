"""
ui/anomalies_trends.py
======================
Onglet « Détail anomalies » (Tests / Xray) : créées / corrigées, nombre par période, distribution des temps, Top 20.
Sections déplacées telles quelles depuis ui/anomalies_detail.py (allègement du fichier, aucun changement d'affichage) ; appelées dans le même ordre par render_anomalies_detail.
"""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import streamlit as st

from services.anomalies import compute_created_vs_fixed
from services.charts import flag_partial_period, scope_caption
from services.colors import PRIORITY_COLORS
from services.flow import compute_percentiles
from services.formatting import fmt_days
from ui.date_columns import date_column_config, dates_as_text


def render_created_vs_fixed(anos_df) -> None:
    """Évolution des anomalies créées et corrigées."""
    st.subheader("Évolution des anomalies créées et corrigées")
    st.caption(
        "**Créées** = date de création ; **corrigées** = premier statut terminé (à défaut, date de "
        "fermeture). Solde positif = le backlog grossit. Les filtres de la page s'appliquent."
    )
    cv1, cv2 = st.columns(2)
    cv_gran = cv1.radio("Granularité", ["Semaine", "Mois", "Trimestre", "Année"], index=1, horizontal=True, key="anos_cv_gran")
    cv_split = cv2.selectbox("Découper par", ["Aucun", "Priorité", "Environnement", "Projet"], key="anos_cv_split")
    cv_freq = {"Semaine": "W", "Mois": "ME", "Trimestre": "QE", "Année": "YE"}[cv_gran]
    cv = compute_created_vs_fixed(anos_df, cv_freq, None if cv_split == "Aucun" else cv_split)
    if cv.empty:
        st.info("Pas assez de données de dates pour afficher l'évolution des anomalies.")
    else:
        if cv_split == "Aucun":
            fig = px.line(cv, x="Période", y=["Créées", "Corrigées"], markers=True,
                          title=f"Anomalies créées et corrigées par {cv_gran.lower()}")
            fig.update_layout(yaxis_title="Anomalies", legend_title="")
            _p = flag_partial_period(fig, cv_freq)
            st.plotly_chart(fig, width="stretch", key="anos_evolution_creees_fermees")
            scope_caption("anomalies", f"créées / corrigées dans chaque {cv_gran.lower()}", _p)
            table_cv = cv
        else:
            ca, cb = st.columns(2)
            for col_ui, measure in ((ca, "Créées"), (cb, "Corrigées")):
                figm = px.bar(cv, x="Période", y=measure, color="Groupe", barmode="stack",
                              color_discrete_map=PRIORITY_COLORS if cv_split == "Priorité" else None,
                              title=f"{measure} par {cv_gran.lower()} et par {cv_split.lower()}")
                figm.update_layout(yaxis_title="Anomalies", legend_title=cv_split)
                flag_partial_period(figm, cv_freq)
                col_ui.plotly_chart(figm, width="stretch", key=f"anos_cv_{measure}")
            table_cv = cv.pivot_table(index="Période", columns="Groupe", values=["Créées", "Corrigées"], fill_value=0)
            groups_sorted = list(cv["Groupe"].unique())
            table_cv = table_cv[[(m, g) for m in ("Créées", "Corrigées") for g in groups_sorted]]
            table_cv.columns = [f"{m} — {g}" for m, g in table_cv.columns]
            table_cv["Solde total"] = (
                cv.groupby("Période")["Solde"].sum().reindex(table_cv.index)
            )
            table_cv = table_cv.reset_index()
        table_cv = table_cv.assign(Période=pd.to_datetime(table_cv["Période"]))
        st.dataframe(table_cv, width="stretch", hide_index=True,
                     column_config=date_column_config(table_cv, period=cv_gran))
        st.download_button(
            "⬇️ Exporter en CSV",
            data=dates_as_text(table_cv, period=cv_gran).to_csv(index=False, sep=";", decimal=",").encode("utf-8-sig"),
            file_name=f"anomalies_creees_corrigees_{cv_gran.lower()}.csv",
            mime="text/csv",
            key="anos_cv_csv",
        )

    st.divider()


def render_counts_by_period(anos_df) -> None:
    """Nombre d'anomalies par période, sévérité et priorité."""
    st.subheader("📊 Nombre d'anomalies par période, sévérité et priorité")
    st.caption(
        "Deux graphiques SÉPARÉS, volontairement : la **sévérité** (champ personnalisé, "
        "`severity_field`) et la **priorité** (champ standard de Jira) sont deux notions "
        "distinctes, sans équivalence entre leurs valeurs — les mélanger rendrait chaque "
        "légende illisible."
    )

    if "Date création" in anos_df.columns:
        ano_sev_granularite = st.radio(
            "Granularité",
            ["Semaine", "Mois", "Trimestre", "Année"],
            index=1,
            horizontal=True,
            key="anos_sev_granularite",
        )
        freq_map = {"Semaine": "W", "Mois": "ME", "Trimestre": "QE", "Année": "YE"}
        sev_freq = freq_map[ano_sev_granularite]
        ano_dates_df = anos_df.dropna(subset=["Date création"]).copy()

        def _bar_par_periode(column: str, titre: str, chart_key: str) -> None:
            data = ano_dates_df.copy()
            data[column] = data[column].fillna("Non renseigné")
            grouped = (
                data.groupby([pd.Grouper(key="Date création", freq=sev_freq), column])
                .size()
                .reset_index(name="Nombre")
            )
            grouped = grouped[grouped["Nombre"] > 0]
            fig = px.bar(
                grouped,
                x="Date création",
                y="Nombre",
                color=column,
                color_discrete_map=PRIORITY_COLORS,
                title=titre,
            )
            fig.update_layout(xaxis_title="Période", yaxis_title="Nombre d'anomalies créées")
            st.plotly_chart(fig, width="stretch", key=chart_key)

        if ano_dates_df.empty:
            st.info("Pas de date de création disponible pour les anomalies.")
        else:
            if "Sévérité" in ano_dates_df.columns and ano_dates_df["Sévérité"].notna().any():
                nb_sans_sev = int(ano_dates_df["Sévérité"].isna().sum())
                if nb_sans_sev:
                    st.caption(
                        f"{nb_sans_sev} anomalie(s) sur {len(ano_dates_df)} "
                        f"({nb_sans_sev / len(ano_dates_df):.0%}) sans sévérité renseignée : "
                        "regroupées sous « Non renseigné » (elles ne reçoivent PAS leur priorité)."
                    )
                _bar_par_periode(
                    "Sévérité",
                    f"Anomalies créées par {ano_sev_granularite.lower()} et sévérité",
                    "anos_histogramme_severite",
                )
            else:
                st.info(
                    "Aucune sévérité à afficher : `severity_field` n'est pas configuré dans "
                    "workflow.yaml, ou ce champ n'est jamais renseigné sur ces anomalies. Seul "
                    "le graphique par priorité ci-dessous est disponible."
                )

            if "Priorité" in ano_dates_df.columns:
                _bar_par_periode(
                    "Priorité",
                    f"Anomalies créées par {ano_sev_granularite.lower()} et priorité",
                    "anos_histogramme_priorite",
                )
    else:
        st.info("Colonne Date création non disponible.")

    st.divider()


def render_time_distribution(anos_df) -> None:
    """Distribution des temps pour les anomalies."""
    st.subheader("⏱️ Distribution des temps pour les anomalies")
    st.caption(
        "Histogramme de distribution (combien d'anomalies ont eu tel délai) — pas une "
        "tendance dans le temps. Couvre le Cycle Time, mais aussi les temps en amont "
        "(Temps de Réaction, Analyse, Développement...)."
    )

    time_columns = {
        "Cycle Time (j)": "Cycle Time",
        "Temps de Réaction (j)": "Temps de Réaction",
        "Analyse (j)": "Analyse",
        "Analyse Technique (j)": "Analyse Technique",
        "Développement (j)": "Développement",
        "Revue Tech (j)": "Revue Tech",
        "Tests (j)": "Tests",
        "Attente Info (j)": "Attente Info",
        "Lead Time (j)": "Lead Time",
    }
    available_time_columns = {k: v for k, v in time_columns.items() if k in anos_df.columns}

    if available_time_columns:
        selected_metric = st.selectbox(
            "Métrique de temps",
            list(available_time_columns.keys()),
            format_func=lambda k: available_time_columns[k],
            key="anos_time_metric",
        )
        metric_df = anos_df.dropna(subset=[selected_metric])
        if not metric_df.empty:
            percentiles = compute_percentiles(metric_df[selected_metric])
            pcols = st.columns(4)
            for pcol, p in zip(pcols, [50, 70, 85, 95]):
                val = percentiles.get(p)
                pcol.metric(f"P{p}", fmt_days(val))

            # Un ticket très extrême écrase visuellement toute la
            # distribution dans un histogramme classique : les bins
            # sont calculés sur la plage COMPLÈTE, donc la majorité des
            # tickets "normaux" se retrouvent écrasés dans une poignée
            # de bins près de zéro pendant que l'extrême occupe sa
            # propre barre isolée loin à droite. Vue resserrée par
            # défaut sur les valeurs typiques (jusqu'à ~1,3x le P95),
            # avec bascule explicite pour voir la plage complète —
            # aucune donnée n'est perdue, juste masquée par défaut.
            p95 = percentiles.get(95)
            max_value = float(metric_df[selected_metric].max())
            has_extreme_outliers = p95 is not None and p95 > 0 and max_value > p95 * 1.5

            show_all = True
            if has_extreme_outliers:
                show_all = st.checkbox(
                    "Afficher toute la plage (y compris les valeurs extrêmes)",
                    value=False,
                    key="anos_time_show_all",
                )

            display_df = metric_df
            range_x = None
            nb_excluded = 0
            if has_extreme_outliers and not show_all:
                seuil = p95 * 1.3
                display_df = metric_df[metric_df[selected_metric] <= seuil]
                nb_excluded = len(metric_df) - len(display_df)
                range_x = [0, seuil]

            # Couleur : Priorité (toujours renseignée) ou Sévérité (si ce champ
            # existe) — au choix, JAMAIS mélangées dans une même légende.
            couleur_options = ["Priorité"] if "Priorité" in display_df.columns else []
            if "Sévérité" in display_df.columns and display_df["Sévérité"].notna().any():
                couleur_options.append("Sévérité")
            couleur_dim = None
            if len(couleur_options) > 1:
                couleur_dim = st.radio(
                    "Colorer par", couleur_options, horizontal=True, key="anos_hist_color"
                )
            elif couleur_options:
                couleur_dim = couleur_options[0]
            if couleur_dim:
                display_df = display_df.copy()
                display_df[couleur_dim] = display_df[couleur_dim].fillna("Non renseigné")

            fig = px.histogram(
                display_df,
                x=selected_metric,
                color=couleur_dim,
                color_discrete_map=PRIORITY_COLORS,
                nbins=20,
                range_x=range_x,
                title=f"Distribution : {available_time_columns[selected_metric]} (anomalies)",
            )
            st.plotly_chart(fig, width="stretch", key="anos_time_histogram")
            if nb_excluded:
                st.caption(
                    f"⚠️ {nb_excluded} ticket(s) avec une valeur extrême (> {seuil:.0f} j) hors de "
                    "cette vue resserrée — cochez la case ci-dessus pour les inclure."
                )
        else:
            st.info(f"Pas de données disponibles pour {available_time_columns[selected_metric]}.")
    else:
        st.info("Aucune colonne de temps disponible pour cette sélection.")

    st.divider()


def render_top20(anos_df) -> None:
    """Top 20 anomalies avec le plus fort Cycle Time."""
    st.subheader("Top 20 anomalies avec le plus fort Cycle Time")

    if "Cycle Time (j)" in anos_df.columns:
        top_anos = anos_df.dropna(subset=["Cycle Time (j)"]).sort_values("Cycle Time (j)", ascending=False).head(20)
        if not top_anos.empty:
            fig = px.bar(
                top_anos,
                x="Cycle Time (j)",
                y="Ticket",
                orientation="h",
                color="Priorité" if "Priorité" in top_anos.columns else None,
                color_discrete_map=PRIORITY_COLORS,
                title="Top 20 anomalies par Cycle Time",
                hover_data=[c for c in ["Résumé", "Statut", "Assigné", "Sprint"] if c in top_anos.columns],
            )
            fig.update_layout(yaxis={"categoryorder": "total ascending"})
            st.plotly_chart(fig, width="stretch", key="top20_anos_cycle_time")
        else:
            st.info("Pas assez de données pour établir un Top 20 anomalies.")
    else:
        st.info("La colonne Cycle Time (j) n'est pas disponible.")
