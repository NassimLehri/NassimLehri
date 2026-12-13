"""
ui/flux_aging_wip.py
====================
Onglet « ⏳ Aging WIP » de la page Flux (âge des tickets en cours, temps par
statut de référence, tendance), extrait tel quel de vues/03_Flux.py.
"""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from services.charts import flag_partial_period, scope_caption
from services.flow import (
    INSTANT_PASSAGE_HOURS,
    compute_aging_wip,
    compute_percentiles,
    compute_time_per_status_closed_reference,
    compute_time_per_status_trend,
    list_status_passages,
)
from services.metrics import build_board_column_lookup
from services.status_diagnostics import find_unclassified_final_statuses


def _aged_block(filtered_df: pd.DataFrame, config: dict) -> None:
    """Revue de file (rapport Lean) : tickets ouverts plus vieux que le P85 du Lead Time de leur type."""
    from services.home_signals import aged_open_tickets, settings
    from services.jira_fields import now_local
    from services.workflow_config import exclude_cancelled
    percentile = settings(config)["anciennete_percentile"]
    late = aged_open_tickets(exclude_cancelled(filtered_df, config), now_local(), percentile)
    title = (f"🧹 Revue de file : {len(late)} ticket(s) ouvert(s) plus vieux que le P{percentile:g} du Lead Time de "
             "leur type")
    with st.expander(title if not late.empty else f"🧹 Revue de file : aucun ticket au-delà du P{percentile:g} de son type"):
        st.caption(f"Âge depuis la création comparé au P{percentile:g} du Lead Time des tickets du même type terminés "
                   f"sur 6 mois (au moins 10 par type) : ils ont déjà dépassé le délai de {percentile:g} % des tickets livrés. Bons "
                   "candidats pour une revue de file : relancer, découper ou abandonner. Seuil réglable "
                   "(home_signals › anciennete_percentile).")
        if not late.empty:
            st.dataframe(late, width="stretch", hide_index=True, key="aging_late_table")


def render_aging_wip(filtered_df: pd.DataFrame, scatter_df: pd.DataFrame, config: dict, freq: str, granularite: str) -> None:
    """Onglet ⏳ Aging WIP."""
    st.subheader("⏳ Aging WIP — âge des tickets en cours")
    st.caption(
        "Pour les tickets pas encore fermés : depuis combien de temps n'ont-ils pas "
        "changé de statut (ou de colonne de board, voir ci-dessous) ? Permet de repérer "
        "un ticket qui traîne avant qu'il ne devienne un vrai problème (contrairement au "
        "Cycle Time, qui ne se calcule qu'à la fermeture). Repères pointillés = Cycle Time "
        "global historique (tous statuts confondus) ; losanges noirs = moyenne/médiane "
        "historique PROPRES à chaque statut/colonne (tickets déjà terminés) — plus précis, "
        "un statut lent par nature n'est pas comparé au même seuil qu'un statut rapide."
    )

    board_columns_config = config.get("board_columns")
    column_lookup = None
    group_label = "Statut"
    age_label = "Âge dans le statut (j)"

    if board_columns_config:
        vue_choisie = st.radio(
            "Afficher l'aging par",
            ["Statut", "Colonne de board"],
            horizontal=True,
            key="aging_view_mode",
            help=(
                "Colonne de board : plusieurs statuts regroupés sous une même colonne "
                "(configuré via board_columns dans workflow.yaml) comptent comme une seule "
                "unité — un ticket qui passe d'un statut à l'autre AU SEIN de la même colonne "
                "ne voit pas son âge repartir à zéro, contrairement à la vue par statut."
            ),
        )
        if vue_choisie == "Colonne de board":
            column_lookup = build_board_column_lookup(board_columns_config)
            group_label = "Colonne"
            age_label = "Âge dans la colonne (j)"
    else:
        st.caption(
            "💡 Configurez `board_columns` dans config/workflow.yaml pour voir l'aging par "
            "colonne de board (plusieurs statuts regroupés) plutôt que par statut individuel."
        )

    non_classes = find_unclassified_final_statuses(filtered_df, config)
    if not non_classes.empty:
        liste = ", ".join(f"{r.Statut} ({r.Tickets})" for r in non_classes.itertuples())
        st.warning(
            f"⚠️ {len(non_classes)} statut(s) ressemblent à des statuts FINAUX (au moins 90 % de leurs tickets "
            f"ont une date de fermeture) mais ne figurent ni dans `closing_statuses` ni dans "
            f"`cancelled_statuses` : {liste}. Leurs tickets sont comptés comme OUVERTS ici (âges très "
            "élevés) et exclus des statistiques « tickets fermés ». Si ce sont bien des statuts terminaux, "
            "ajoutez-les dans workflow.yaml (détail dans Administration › « Statuts finaux non classés »)."
        )

    backlog_statuses = config.get("backlog_statuses") or []
    aging_config = config
    if backlog_statuses:
        nb_backlog = int(filtered_df["Statut"].isin(backlog_statuses).sum())
        inclure_backlog = st.checkbox(
            f"Inclure le backlog dans l'aging ({nb_backlog} ticket(s) : {', '.join(backlog_statuses)})",
            value=False,
            key="aging_include_backlog",
            help="Statuts « pas encore démarré » (backlog_statuses dans workflow.yaml) : un ticket qui y attend "
            "n'est pas du travail en cours, il noie les vrais tickets en cours. Exclus par défaut.",
        )
        if inclure_backlog:
            aging_config = {**config, "backlog_statuses": []}
    suspended_statuses = config.get("suspended_statuses") or []
    if suspended_statuses:
        nb_suspended = int(filtered_df["Statut"].isin(suspended_statuses).sum())
        inclure_suspended = st.checkbox(
            f"Inclure les tickets suspendus ({nb_suspended} ticket(s) : {', '.join(suspended_statuses)})",
            value=False,
            key="aging_include_suspended",
            help="Statuts de pause (suspended_statuses dans workflow.yaml) : un ticket suspendu n'est pas du "
            "travail en cours. Exclus par défaut.",
        )
        if inclure_suspended:
            aging_config = {**aging_config, "suspended_statuses": []}
    aging = compute_aging_wip(filtered_df, aging_config, column_lookup=column_lookup, group_label=group_label, age_label=age_label)

    if not aging.empty:
        seuil = st.slider("Seuil d'alerte (jours)", min_value=1, max_value=90, value=14, key="aging_seuil")
        nb_alertes = int((aging[age_label] > seuil).sum())
        if nb_alertes:
            st.warning(f"⚠️ {nb_alertes} ticket(s) au-delà de {seuil} jours sans changement de {group_label.lower()}.")

        fig_scatter = px.strip(
            aging,
            x=group_label,
            y=age_label,
            color="Type",
            hover_data=["Ticket", "Assigné", "Priorité"],
            title=f"Aging Chart — âge par {group_label.lower()} actuel (chaque point = un ticket)",
        )
        fig_scatter.add_hline(y=seuil, line_dash="dash", line_color="red", annotation_text=f"Seuil {seuil}j")
        # Marge gauche élargie : les annotations des repères historiques
        # ci-dessous (annotation_position="left") sont dessinées à GAUCHE de
        # la zone de tracé, et un texte assez long ("P95 historique (global)
        # = 60.0j") dépassait la marge par défaut, le faisant couper par le
        # conteneur de la page (constaté sur une vraie capture d'écran).
        fig_scatter.update_layout(margin=dict(l=190))

        # Repère GLOBAL (Cycle Time complet, tous statuts confondus) : utile
        # comme repère absolu ("ce ticket est déjà bloqué plus longtemps dans
        # UN SEUL statut/colonne que la durée totale typique d'un ticket").
        if not scatter_df.empty:
            aging_percentiles = compute_percentiles(scatter_df["Cycle Time (j)"], percentiles=(50, 85, 95))
            pct_colors = {50: "#2ca02c", 85: "#ff7f0e", 95: "#d62728"}
            for p in [50, 85, 95]:
                val = aging_percentiles.get(p)
                if val is not None:
                    fig_scatter.add_hline(
                        y=val,
                        line_dash="dot",
                        line_color=pct_colors[p],
                        annotation_text=f"P{p} historique (global) = {val:.1f}j",
                        annotation_position="left",
                    )

        # Repère PAR STATUT/COLONNE (moyenne + médiane, tickets déjà fermés) :
        # plus précis que le repère global ci-dessus, qui ne distingue pas un
        # statut/colonne rapide d'un autre plus lent. Marqueurs plutôt que
        # lignes horizontales : une ligne plate n'aurait pas de sens ici,
        # chaque statut/colonne a sa propre référence.
        historical_ref = compute_time_per_status_closed_reference(
            filtered_df, config, column_lookup=column_lookup, group_label=group_label
        )
        if not historical_ref.empty:
            groupes_affiches = set(aging[group_label].unique())
            ref_affichee = historical_ref[historical_ref[group_label].isin(groupes_affiches)]
            if not ref_affichee.empty:
                fig_scatter.add_trace(
                    go.Scatter(
                        x=ref_affichee[group_label],
                        y=ref_affichee["Temps moyen (j)"],
                        mode="markers",
                        marker=dict(symbol="diamond", size=12, color="black"),
                        name=f"Moyenne historique ({group_label.lower()}, tickets fermés)",
                    )
                )
                fig_scatter.add_trace(
                    go.Scatter(
                        x=ref_affichee[group_label],
                        y=ref_affichee["Temps médian (j)"],
                        mode="markers",
                        marker=dict(symbol="diamond-open", size=12, color="black"),
                        name=f"Médiane historique ({group_label.lower()}, tickets fermés)",
                    )
                )

        st.plotly_chart(fig_scatter, width="stretch", key="aging_scatter_chart")

        top20_aging = aging.head(20)
        fig_bar = px.bar(
            top20_aging,
            x=age_label,
            y="Ticket",
            orientation="h",
            color=group_label,
            title=f"Top 20 — tickets les plus anciens dans leur {group_label.lower()} actuel",
            hover_data=["Type", "Assigné", "Priorité"],
        )
        fig_bar.update_layout(yaxis={"categoryorder": "total ascending"})
        st.plotly_chart(fig_bar, width="stretch", key="aging_wip_chart")

        st.dataframe(aging, width="stretch", hide_index=True, height=300)
        _aged_block(filtered_df, config)
    else:
        st.info("Aucun ticket ouvert dans la sélection actuelle (tout est fermé, ou aucune donnée).")

    # Section indépendante du bloc ci-dessus : basée sur les tickets FERMÉS,
    # pas les tickets ouverts (aging) — doit rester visible même si l'équipe
    # n'a, par exemple, plus aucun ticket ouvert dans la sélection filtrée.
    # Utilise le MÊME mode (statut/colonne) que le bouton de bascule ci-dessus,
    # pour rester cohérente avec le reste de l'onglet.
    st.divider()
    st.markdown(f"**Évolution du temps par {group_label.lower()} dans le temps (tickets déjà fermés)**")
    st.caption(
        f"Pour un {group_label.lower()} donné : son temps moyen/médian évolue-t-il dans le temps ? "
        "Calculé uniquement sur les tickets déjà fermés, rattachés à la période de leur fermeture "
        "(c'est à ce moment-là que leur temps passé devient définitivement connu). Les périodes "
        "avec trop peu de tickets fermés (moins de 5) sont omises plutôt qu'affichées avec une "
        "valeur peu fiable."
    )
    if board_columns_config and column_lookup is None:
        st.caption(
            "💡 Plusieurs statuts forment une même colonne sur votre board ? Choisissez « Colonne de "
            "board » avec le sélecteur « Afficher l'aging par », en haut de cet onglet : cette "
            "section suit alors le même regroupement."
        )
    ignorer_instantanes = st.checkbox(
        "Ignorer les passages de moins d'1 h",
        key="status_trend_ignore_instant",
        help=(
            "Écarte, de la moyenne et de la médiane, les tickets restés moins d'1 h au total dans ce "
            "statut/cette colonne : statuts traversés d'un clic à la suite ou mis à jour a posteriori, "
            "qui ne reflètent pas du temps réellement passé. Utile quand la médiane est proche de 0 "
            "alors que la moyenne est élevée. Décoché par défaut (comportement historique)."
        ),
    )
    status_trend_all = compute_time_per_status_trend(
        filtered_df,
        config,
        freq=freq,
        column_lookup=column_lookup,
        group_label=group_label,
        min_hours=INSTANT_PASSAGE_HOURS if ignorer_instantanes else 0.0,
    )
    if status_trend_all.empty:
        closing_statuses = config.get("closing_statuses", [])
        nb_fermes = int(filtered_df["Statut"].isin(closing_statuses).sum()) if "Statut" in filtered_df.columns else 0
        if nb_fermes == 0:
            statuts_reels = sorted(filtered_df["Statut"].dropna().unique().tolist()) if "Statut" in filtered_df.columns else []
            st.error(
                f"⚠️ Aucun ticket ne correspond à `closing_statuses` ({closing_statuses}) dans la "
                "sélection actuelle — ce n'est donc PAS un manque de données : la liste configurée "
                "ne correspond à aucun de vos statuts réels. Statuts réellement présents : "
                f"{statuts_reels}. Corrigez `closing_statuses` dans workflow.yaml pour qu'il "
                "contienne le(s) libellé(s) exact(s) de vos statuts de fermeture."
            )
        else:
            # Répartition RÉELLE par statut/colonne, SANS découpage par
            # période (équivalent à "tout regrouper en un seul bloc") :
            # dit précisément lesquels ont assez de volume au total, plutôt
            # qu'un total global qui ne révèle pas la répartition — et
            # évite d'affirmer à tort qu'AUCUNE granularité ne fonctionnerait
            # (seule celle actuellement choisie a été vérifiée vide).
            repartition = compute_time_per_status_closed_reference(
                filtered_df, config, column_lookup=column_lookup, group_label=group_label
            )
            st.info(
                f"Pas assez de tickets fermés **à la granularité « {granularite} »** pour une "
                f"tendance par {group_label.lower()} dans le temps ({nb_fermes} ticket(s) fermé(s) "
                "au total dans la sélection). Répartition RÉELLE par "
                f"{group_label.lower()} (tous fermés, sans découpage par période) : si un "
                f"{group_label.lower()} affiche moins de 5 ici, aucune granularité ne l'affichera ; "
                "s'il en affiche 5 ou plus, essayez une granularité plus large (Mois, Trimestre, "
                "Année)."
            )
            if not repartition.empty:
                st.dataframe(
                    repartition[[group_label, "Nb tickets"]], width="stretch", hide_index=True
                )
    else:
        statuts_disponibles = (
            status_trend_all.groupby(group_label)["Temps moyen (j)"].mean().sort_values(ascending=False).index.tolist()
        )
        statut_choisi = st.selectbox(
            f"{group_label} à suivre dans le temps",
            statuts_disponibles,
            key="status_trend_select",
            help=f"Trié du {group_label.lower()} historiquement le plus long au plus court.",
        )
        one_status_trend = status_trend_all[status_trend_all[group_label] == statut_choisi]

        # Diagnostic : part de passages quasi instantanés, calculée SANS le
        # filtre ci-dessus (sinon elle masquerait ce que le filtre écarte).
        diag_ref = compute_time_per_status_closed_reference(
            filtered_df, config, column_lookup=column_lookup, group_label=group_label
        )
        diag_row = diag_ref[diag_ref[group_label] == statut_choisi] if not diag_ref.empty else diag_ref
        if not diag_row.empty:
            part_instant = float(diag_row.iloc[0]["Part < 1h (%)"])
            n_total = int(diag_row.iloc[0]["Nb tickets"])
            if ignorer_instantanes:
                st.caption(
                    f"Passages de moins d'1 h ignorés : {part_instant:.0f}% des {n_total} tickets fermés "
                    f"dans « {statut_choisi} » sont écartés de la moyenne et de la médiane ci-dessous."
                )
            elif part_instant >= 30:
                st.info(
                    f"ℹ️ {part_instant:.0f}% des {n_total} tickets fermés ont passé **moins d'1 h** dans "
                    f"« {statut_choisi} » ({'colonne traversée' if column_lookup else 'statut traversé'} d'un clic ou "
                    "ticket mis à jour a posteriori). C'est ce "
                    "qui explique un grand écart entre la moyenne (tirée par quelques tickets réellement "
                    "longs) et la médiane (proche de 0). Cochez « Ignorer les passages de moins d'1 h » "
                    "pour voir le temps des tickets où ce statut a réellement été utilisé."
                )
            else:
                st.caption(
                    f"{part_instant:.0f}% des {n_total} tickets fermés ont passé moins d'1 h dans "
                    f"« {statut_choisi} »."
                )
        passages_df = list_status_passages(filtered_df, config, statut_choisi, column_lookup=column_lookup)
        if not passages_df.empty:
            jours = passages_df["Temps cumulé (min)"] / 1440
            hors_instant = jours[jours >= INSTANT_PASSAGE_HOURS / 24]

            def _distribution_row(label: str, serie: pd.Series) -> dict:
                return {
                    "Population": label,
                    "Tickets": len(serie),
                    "Médiane (j)": round(float(serie.median()), 2),
                    "P85 (j)": round(float(serie.quantile(0.85)), 2),
                    "P95 (j)": round(float(serie.quantile(0.95)), 2),
                    "Moyenne (j)": round(float(serie.mean()), 2),
                    "Max (j)": round(float(serie.max()), 1),
                }

            distribution_rows = [_distribution_row("Tous les tickets fermés", jours)]
            if 0 < len(hors_instant) < len(jours):
                distribution_rows.append(_distribution_row("Hors passages < 1 h", hors_instant))
            st.markdown(f"**Distribution sur toute la période affichée (tickets fermés) — « {statut_choisi} »**")
            st.dataframe(pd.DataFrame(distribution_rows), width="stretch", hide_index=True)
            st.caption(
                "Une médiane à ~0 est mathématiquement forcée dès que plus de la moitié des tickets "
                "sont quasi instantanés ; le P95 (95 % des tickets restent en dessous de cette valeur) "
                "n'est proche de 0 que si au moins 95 % le sont. Un P85/P95 élevé à côté d'une "
                "médiane à 0 est donc cohérent : une majorité de passages instantanés, et une minorité "
                "de tickets réellement longs."
            )

            with st.expander("🔍 Vérifier ticket par ticket : passages de moins d'1 h"):
                seuil_min = INSTANT_PASSAGE_HOURS * 60
                est_instant = passages_df["Temps cumulé (min)"] < seuil_min
                if not est_instant.any():
                    st.info("Aucun ticket sous 1 h dans ce statut/cette colonne.")
                else:
                    par_type = (
                        passages_df.assign(Type=passages_df["Type"].fillna("Non renseigné"), _instant=est_instant)
                        .groupby("Type")
                        .agg(
                            Tickets=("Ticket", "size"),
                            **{"Part < 1h (%)": ("_instant", lambda x: round(float(x.mean()) * 100, 1))},
                            **{"Médiane (min)": ("Temps cumulé (min)", "median")},
                        )
                        .reset_index()
                        .sort_values("Tickets", ascending=False)
                    )
                    st.markdown("**Part de passages < 1 h par type de ticket**")
                    st.dataframe(par_type, width="stretch", hide_index=True)
                    nb_instant = int(est_instant.sum())
                    st.markdown(f"**Exemples : les 50 plus récents sur {nb_instant} ticket(s) sous 1 h**")
                    st.dataframe(
                        passages_df[est_instant].sort_values("Date fermeture", ascending=False).head(50),
                        width="stretch",
                        hide_index=True,
                    )
                    st.caption(
                        "Ouvrez-en quelques-uns dans Jira (onglet Historique) : si les transitions y sont "
                        "bien enchaînées à quelques minutes d'intervalle, ces zéros sont réels ; sinon, "
                        "c'est à me signaler."
                    )

        if len(one_status_trend) < 2:
            st.info(f"Pas assez de périodes avec assez de tickets fermés pour « {statut_choisi} ».")
        else:
            fig_status_trend = go.Figure()
            for col, color, dash in [
                ("Temps moyen (j)", "blue", "solid"),
                ("Temps médian (j)", "green", "solid"),
                ("Temps P85 (j)", "#e69f00", "dot"),
            ]:
                if col not in one_status_trend.columns:
                    continue
                fig_status_trend.add_trace(
                    go.Scatter(
                        x=one_status_trend["Période"],
                        y=one_status_trend[col],
                        name=col,
                        mode="lines+markers",
                        line=dict(color=color, dash=dash),
                    )
                )
            fig_status_trend.update_layout(
                title=f"Temps dans le {group_label.lower()} « {statut_choisi} », par période",
                yaxis_title="Jours",
            )
            _partial = flag_partial_period(fig_status_trend, freq)
            st.plotly_chart(fig_status_trend, width="stretch", key="status_time_trend_chart")
            scope_caption(
                "jours passés dans le statut, par ticket",
                f"tickets regroupés par {granularite.lower()} de FERMETURE (granularité du haut de page)",
                _partial,
            )
            st.caption("P85 = 85 % des tickets passent moins de temps que cette valeur : le cas « lent » raisonnable.")
