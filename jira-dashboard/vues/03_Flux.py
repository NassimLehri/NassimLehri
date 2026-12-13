"""
vues/03_Flux.py
=================
Analyse de flux (Kanban/Lean) : prévisibilité (Cycle Time & percentiles),
diagramme de flux cumulé + WIP, aging WIP, temps moyen par statut réel
(goulots d'étranglement), efficacité de flux (avec tendance), débit.
"""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from services.charts import flag_partial_period, scope_caption
from services.colors import TYPE_GROUPE_COLORS
from services.filters import render_filters
from services.flow import (
    build_cycle_time_scatter,
    build_flow_bands,
    compute_active_vs_queue,
    compute_active_vs_queue_trend,
    compute_flow_distribution,
    compute_flow_efficiency,
    compute_flow_efficiency_trend,
    compute_lead_time_double_reading,
    compute_phase_breakdown_trend,
    compute_throughput,
    compute_time_per_status,
    compute_wip_alert,
)
from services.metrics import build_trend_alert, compute_latest_vs_previous_delta, load_workflow_config
from services.formatting import fmt_days
from services.time_per_status import SHORT_STAYS_ALERT_PCT, compute_status_stays, fmt_pct, short_stays_summary
from ui.backlog_balance import render_backlog_balance
from ui.flux_aging_wip import render_aging_wip
from ui.flux_vsm import render_vsm
from ui.flux_predictability import render_class_of_service, render_control_chart, render_predictability

st.title("🌊 Analyse de flux")
st.caption(
    "Prévisibilité, accumulation, âge des tickets en cours et goulots "
    "d'étranglement — la vision temps réel du flux de travail."
)

if st.session_state.get("tickets_df") is None:
    st.warning("Aucune donnée chargée. Retournez à la page d'accueil pour charger les tickets Jira.")
    st.stop()

df = st.session_state["tickets_df"]
issues = st.session_state.get("issues") or []
config = load_workflow_config()

filtered_df = render_filters(df)

if filtered_df.empty:
    st.info("Aucun ticket ne correspond aux filtres sélectionnés.")
    st.stop()

# =======================================================================
# Granularité partagée (utilisée par CFD/WIP, tendance d'efficacité, débit)
# =======================================================================
GRANULARITES = {
    "Jour": "D",
    "Semaine": "W",
    "Mois": "ME",
    "Trimestre": "QE",
    "Semestre": "2QE",
    "Année": "YE",
}
granularite = st.radio(
    "Granularité des graphiques dans le temps",
    list(GRANULARITES.keys()),
    index=1,
    horizontal=True,
    key="flux_granularite",
)
freq = GRANULARITES[granularite]

st.divider()

st.caption(
    "Choisissez une famille, puis une analyse — **vue d'ensemble** (VSM, Efficacité de flux, Débit, "
    "CFD & WIP), **prévisibilité** (Prévisibilité, Carte de contrôle, Flow Distribution), "
    "**diagnostic** (Aging WIP, Goulot d'étranglement, Classe de Service, Phases du flux, Travail vs attente)."
)

# Nuage de points du Cycle Time : partagé par Prévisibilité, Carte de contrôle et Aging WIP.
scatter_df = build_cycle_time_scatter(filtered_df)

# Deux niveaux d'onglets : 3 familles, puis leurs analyses (11 onglets d'affilée débordaient de l'écran).
# `tabs` garde l'ordre historique des 11 analyses : les blocs `with tabs[i]` ci-dessous sont inchangés.
# Onglets « suivis » (key + on_change="rerun") : seul l'onglet ouvert est calculé (show ci-dessous) ;
# auparavant les 11 analyses et leurs graphiques étaient recalculés à chaque clic.
from services.tab_links import open_requested_tab
open_requested_tab("vues/03_Flux.py")   # lien de l'Accueil vers un onglet précis (?onglet=vsm...)
_fam_ensemble, _fam_previsibilite, _fam_diagnostic = st.tabs(
    ["🧭 Vue d'ensemble", "🎯 Prévisibilité", "🩺 Diagnostic"], key="flux_famille", on_change="rerun"
)
with _fam_ensemble:
    _t_vsm, _t_efficacite, _t_debit, _t_cfd = st.tabs(
        ["🗺️ VSM", "⚡ Efficacité de flux", "📦 Débit", "📊 CFD & WIP"], key="flux_ensemble", on_change="rerun")
with _fam_previsibilite:
    _t_previsibilite, _t_controle, _t_distribution = st.tabs(
        ["🎯 Prévisibilité", "📈 Carte de contrôle", "🧭 Flow Distribution"], key="flux_previsibilite", on_change="rerun"
    )
with _fam_diagnostic:
    _t_aging, _t_goulot, _t_cos, _t_phases, _t_travail = st.tabs(
        ["⏳ Aging WIP", "🔍 Goulot d'étranglement", "🚦 Classe de Service", "🧩 Phases du flux", "⚖️ Travail vs attente"],
        key="flux_diagnostic", on_change="rerun",
    )
tabs = [_t_previsibilite, _t_controle, _t_cos, _t_cfd, _t_aging, _t_goulot, _t_efficacite, _t_debit,
        _t_distribution, _t_phases, _t_travail, _t_vsm]
_families = [_fam_previsibilite, _fam_previsibilite, _fam_diagnostic, _fam_ensemble, _fam_diagnostic, _fam_diagnostic,
             _fam_ensemble, _fam_ensemble, _fam_previsibilite, _fam_diagnostic, _fam_diagnostic, _fam_ensemble]
# Une analyse est calculée si sa famille ET son onglet sont ouverts (open vaut None hors suivi : tout calculer).
show = [fam.open is not False and tab.open is not False for fam, tab in zip(_families, tabs)]

with tabs[11]:
    if show[11]:   # onglet fermé : rien n'est calculé
        render_vsm(filtered_df, config)

with tabs[0]:
    if show[0]:   # onglet fermé : rien n'est calculé
        render_predictability(filtered_df, scatter_df, freq, granularite, config)


with tabs[1]:
    if show[1]:   # onglet fermé : rien n'est calculé
        render_control_chart(filtered_df, scatter_df, freq)


with tabs[2]:
    if show[2]:   # onglet fermé : rien n'est calculé
        render_class_of_service(filtered_df, freq, granularite)


with tabs[3]:
    if show[3]:   # onglet fermé : rien n'est calculé
        st.subheader("📊 Diagramme de flux cumulé & WIP")
        st.caption(
            "Une bande qui s'élargit dans le temps = les tickets s'accumulent à cette "
            "étape = goulot d'étranglement. Bandes génériques (À faire / En cours / "
            "Terminé) car le détail des statuts varie selon le type de ticket."
        )

        bands = build_flow_bands(filtered_df, freq=freq)

        if not bands.empty:
            fig = go.Figure()
            for band_name, color in [("Terminé", "#2ca02c"), ("En cours", "#1f77b4"), ("À faire", "#d3d3d3")]:
                fig.add_trace(
                    go.Scatter(
                        x=bands["Date"],
                        y=bands[band_name],
                        mode="lines",
                        name=band_name,
                        stackgroup="one",
                        line=dict(color=color),
                    )
                )
            fig.update_layout(title="Diagramme de flux cumulé", xaxis_title="Date", yaxis_title="Nombre de tickets")
            st.plotly_chart(fig, width="stretch", key="cfd_chart")
            scope_caption("tickets (état à chaque date)", "de la création du plus ancien ticket sélectionné à aujourd'hui")

            wip_moyen = bands["En cours"].mean()
            wip_actuel = bands["En cours"].iloc[-1] if len(bands) else 0

            c1, c2, c3 = st.columns([1, 1, 2])
            c1.metric("WIP actuel", int(wip_actuel))
            c2.metric("WIP moyen sur la période", f"{wip_moyen:.1f}")
            with c3:
                wip_limite = st.number_input(
                    "Limite WIP cible (0 = désactivé)", min_value=0, value=0, step=1, key="wip_limite"
                )

            alerte_wip = compute_wip_alert(bands)
            if alerte_wip:
                if alerte_wip["depassement"]:
                    st.warning("⚠️ " + alerte_wip["message"])
                else:
                    st.caption(alerte_wip["message"])

            fig_wip = px.line(bands, x="Date", y="En cours", markers=True, title="WIP dans le temps")
            if wip_limite > 0:
                fig_wip.add_hline(
                    y=wip_limite, line_dash="dash", line_color="red", annotation_text=f"Limite WIP = {wip_limite}"
                )
                nb_depassements = int((bands["En cours"] > wip_limite).sum())
                if nb_depassements:
                    st.warning(f"⚠️ La limite WIP a été dépassée sur {nb_depassements} période(s).")
            if alerte_wip:
                fig_wip.add_hline(
                    y=alerte_wip["seuil"],
                    line_dash="dot",
                    line_color="#e69f00",
                    annotation_text=f"Seuil habituel (P85) = {alerte_wip['seuil']:.0f}",
                )
            st.plotly_chart(fig_wip, width="stretch", key="wip_chart")
            scope_caption(
                "nombre de tickets en cours (PAS des jours)",
                "à chaque date : tickets dont le développement a commencé et qui ne sont pas encore fermés",
            )
        else:
            st.info("Pas assez de données pour tracer le diagramme de flux cumulé.")


with tabs[4]:
    if show[4]:   # onglet fermé : rien n'est calculé
        render_aging_wip(filtered_df, scatter_df, config, freq, granularite)


with tabs[5]:
    if show[5]:   # onglet fermé : rien n'est calculé
        st.subheader("🔍 Temps par statut — détection de goulot d'étranglement")
        st.caption(
            "Temps cumulé (par ticket ayant traversé ce statut, cumulé si le ticket y est repassé "
            "plusieurs fois) passé dans chaque statut RÉEL de votre Jira — moyenne ET médiane. Un "
            "grand écart entre les deux signale qu'un ou quelques tickets extrêmes tirent la moyenne "
            "vers le haut (la médiane, elle, n'en est pas affectée) : le cas typique est alors plus "
            "proche de la médiane que de la moyenne. ⚠️ Si plusieurs types de tickets sont sélectionnés "
            "dans les filtres, leurs statuts sont mélangés dans le même graphique — "
            "**filtrez sur un seul Type** (barre latérale) pour une lecture fiable, les "
            "workflows différant fortement d'un type à l'autre."
        )

        time_per_status = compute_time_per_status(filtered_df)

        if not time_per_status.empty:
            top_n = st.slider("Nombre de statuts affichés", min_value=5, max_value=30, value=15, key="tps_top_n")
            display_df = time_per_status.head(top_n)
            fig = px.bar(
                display_df,
                x=[c for c in ["Temps moyen (j)", "Temps médian (j)", "Temps P85 (j)"] if c in display_df.columns],
                y="Statut",
                orientation="h",
                barmode="group",
                title="Temps moyen et médian par statut",
                hover_data=["Nb tickets"],
                labels={"value": "Jours", "variable": ""},
            )
            fig.update_layout(yaxis={"categoryorder": "total ascending"}, legend_title="")
            st.plotly_chart(fig, width="stretch", key="time_per_status_chart")
            scope_caption(
                "jours passés dans le statut, par ticket",
                "tickets CRÉÉS dans la période de la barre latérale (tous leurs passages, quelle que soit la date) — "
                "la granularité n'agit pas sur ce graphique",
            )
            stays = compute_status_stays(filtered_df, config)
            short = short_stays_summary(stays)
            if short["part"] is not None:
                msg = (f"{fmt_pct(short['part'])} des {short['sejours']} séjours terminés durent moins d'une "
                       "heure (statut franchi presque aussitôt).")
                if short["part"] >= SHORT_STAYS_ALERT_PCT:
                    st.warning(f"⚠️ {msg} Une partie correspond sans doute à des statuts régularisés après coup : "
                               "les médianes sont tirées vers zéro, le temps par statut est à lire avec prudence. "
                               "À vérifier avec l'équipe (colonne « Séjours < 1 h (%) » ci-dessous).")
                else:
                    st.caption(msg)
            table = display_df.rename(columns={"Part < 1h (%)": "Tickets < 1 h au total (%)"})
            if not stays.empty:
                table = table.merge(stays.drop(columns=["Séjours < 1 h"]), on="Statut", how="left")
            st.dataframe(table, width="stretch", hide_index=True)
            st.caption("Temps : cumulés par ticket. Séjours : chaque passage dans le statut compte ; « Séjours < 1 h » "
                       "signale les statuts franchis presque aussitôt. « Tickets en cours » : tickets qui y sont "
                       "aujourd'hui, avec l'ancienneté médiane de leur séjour.")
        else:
            st.info("Pas de données de transitions disponibles pour ce calcul.")


with tabs[6]:
    if show[6]:   # onglet fermé : rien n'est calculé
        st.subheader("⚡ Efficacité de flux")
        st.caption(
            "Part du Lead Time réellement passée en travail actif (Analyse + Analyse "
            "Technique + Développement + Tests) plutôt qu'en attente entre les étapes. "
            "Une efficacité basse indique que le problème principal est l'attente, pas "
            "le travail lui-même."
        )

        flow_eff = compute_flow_efficiency(filtered_df)
        eff_trend = compute_flow_efficiency_trend(filtered_df, freq=freq)

        if not flow_eff.empty:
            eff_moyenne = flow_eff["Efficacité (%)"].mean()
            st.metric("Efficacité de flux moyenne (sélection actuelle)", f"{eff_moyenne:.1f} %")

            alerte_eff = build_trend_alert(
                "Efficacité de flux",
                compute_latest_vs_previous_delta(eff_trend, "Efficacité moyenne (%)", min_count=5),
                higher_is_better=True,
                unite="%",
            )
            if alerte_eff:
                st.warning(alerte_eff)

            col1, col2 = st.columns(2)
            with col1:
                fig = px.histogram(
                    flow_eff,
                    x="Efficacité (%)",
                    color="Type",
                    nbins=20,
                    title="Distribution de l'efficacité de flux",
                )
                st.plotly_chart(fig, width="stretch", key="flow_efficiency_chart")
            with col2:
                if not eff_trend.empty:
                    fig = px.line(
                        eff_trend,
                        x="Période",
                        y="Efficacité moyenne (%)",
                        markers=True,
                        title="Tendance de l'efficacité de flux dans le temps",
                        hover_data=["Nb tickets"],
                    )
                    _partial = flag_partial_period(fig, freq)
                    st.plotly_chart(fig, width="stretch", key="flow_efficiency_trend_chart")
                    scope_caption("% (Flow Time / Lead Time)", f"tickets fermés dans chaque {granularite.lower()}", _partial)
                else:
                    st.info("Pas assez de données pour une tendance dans le temps.")
        else:
            st.info("Pas assez de données pour calculer l'efficacité de flux (nécessite Flow Time et Lead Time renseignés).")


with tabs[7]:
    if show[7]:   # onglet fermé : rien n'est calculé
        st.subheader("📦 Débit (Throughput)")
        st.caption(f"Nombre de tickets terminés par période ({granularite.lower()}), avec moyenne mobile.")

        throughput = compute_throughput(filtered_df, config, freq=freq)

        if not throughput.empty:
            throughput = throughput.copy()
            window = min(3, len(throughput))
            throughput["Moyenne mobile"] = throughput["Tickets terminés"].rolling(window=window, min_periods=1).mean()

            fig = go.Figure()
            fig.add_trace(go.Bar(x=throughput["Période"], y=throughput["Tickets terminés"], name="Tickets terminés"))
            fig.add_trace(
                go.Scatter(
                    x=throughput["Période"],
                    y=throughput["Moyenne mobile"],
                    name=f"Moyenne mobile ({window} périodes)",
                    line=dict(color="#d62728", width=2),
                )
            )
            fig.update_layout(title="Débit avec moyenne mobile", xaxis_title="Période", yaxis_title="Tickets terminés")
            _partial = flag_partial_period(fig, freq)
            st.plotly_chart(fig, width="stretch", key="throughput_chart")
            scope_caption("nombre de tickets terminés", f"chaque {granularite.lower()}, selon la date de fermeture", _partial)
            if _partial:
                st.caption("La moyenne mobile inclut la période en cours (incomplète) : elle est donc tirée vers le bas.")
        else:
            st.info("Aucun ticket terminé dans la sélection actuelle.")

        # Équilibre entrées / sorties : le débit seul ne dit pas si le stock se résorbe.
        st.divider()
        render_backlog_balance(filtered_df, config, freq, granularite, key="flux_bilan")


with tabs[8]:
    if show[8]:   # onglet fermé : rien n'est calculé
        st.subheader("🧭 Flow Distribution — mix du travail terminé dans le temps")
        st.caption(
            "Répartition du travail TERMINÉ par type, période après période : révèle si le mix "
            "évolue vers plus d'anomalies/dette technique au détriment des fonctionnalités livrées "
            "(concept \"Flow Distribution\" du Flow Framework). Différent de la répartition par type "
            "à un instant T du Dashboard — ici, c'est l'évolution qui compte."
        )

        flow_dist = compute_flow_distribution(filtered_df, freq=freq)

        if not flow_dist.empty:
            vue = st.radio("Vue", ["Répartition (%)", "Volume brut"], horizontal=True, key="flow_dist_vue")

            fig = px.bar(
                flow_dist,
                x="Période",
                y="Nombre",
                color="Type Groupe",
                color_discrete_map=TYPE_GROUPE_COLORS,
                title="Flow Distribution par période",
            )
            if vue == "Répartition (%)":
                fig.update_layout(barnorm="percent")
            fig.update_layout(yaxis_title="% du travail terminé" if vue == "Répartition (%)" else "Nombre de tickets terminés")
            _partial = flag_partial_period(fig, freq)
            st.plotly_chart(fig, width="stretch", key="flow_distribution_chart")
            scope_caption("tickets terminés", f"chaque {granularite.lower()}, selon la date de fermeture", _partial)
        else:
            st.info("Pas assez de tickets terminés avec un type identifié pour cette analyse.")



with tabs[9]:
    if show[9]:   # onglet fermé : rien n'est calculé
        st.subheader("🧩 Phases du flux — où passe le temps ?")
        st.caption(
            "Durée moyenne de chaque phase (Analyse, Développement, Revue Tech, Tests) des tickets "
            "terminés, période après période, empilées pour voir QUELLE phase gonfle ou réduit le "
            "délai total. Les phases sont celles définies dans workflow.yaml (dev_end_status, "
            "review_start_status, test_start_status...) ; une phase absente d'un type de ticket "
            "n'est pas comptée comme zéro."
        )
        col_a, col_b = st.columns(2)
        with col_a:
            inclure_attente = st.checkbox(
                "Ajouter l'attente hors phases (Lead Time − Flow Time)",
                value=True,
                key="phases_include_wait",
            )
        with col_b:
            min_phase = st.number_input(
                "Tickets minimum par période", min_value=1, value=3, step=1, key="phases_min_tickets"
            )

        phases_df = compute_phase_breakdown_trend(
            filtered_df, freq=freq, min_tickets=int(min_phase), include_wait=inclure_attente
        )
        if phases_df.empty:
            st.info("Pas assez de tickets terminés avec des phases renseignées pour cette sélection.")
        else:
            fig_phases = px.bar(
                phases_df,
                x="Période",
                y="Jours",
                color="Phase",
                title="Durée moyenne par phase (tickets terminés)",
                hover_data=["Nb tickets"],
                labels={"Jours": "Jours (moyenne)"},
            )
            _partial = flag_partial_period(fig_phases, freq)
            st.plotly_chart(fig_phases, width="stretch", key="phases_stack_chart")
            scope_caption("jours (moyenne par phase)", f"tickets fermés dans chaque {granularite.lower()}", _partial)

            part = phases_df.groupby("Phase")["Jours"].mean().sort_values(ascending=False)
            total = part.sum()
            if total > 0:
                st.markdown("**Répartition moyenne sur toute la période affichée**")
                st.dataframe(
                    pd.DataFrame(
                        {"Phase": part.index, "Jours (moyenne des périodes)": part.round(2).values, "Part (%)": (part / total * 100).round(1).values}
                    ),
                    width="stretch",
                    hide_index=True,
                )
            st.caption(
                "Les moyennes sont tirées vers le haut par quelques tickets très longs : pour le cas "
                "typique, regardez la médiane dans l'onglet « Goulot d'étranglement »."
            )


with tabs[10]:
    if show[10]:   # onglet fermé : rien n'est calculé
        st.subheader("⚖️ Travail vs attente — efficacité de flux réelle")
        st.caption(
            "Sur le Cycle Time (début du développement -> fermeture), quelle part du temps est passée "
            "dans un statut où quelqu'un TRAVAILLE (actif) et quelle part à ATTENDRE (file entre deux "
            "étapes, attente d'information, suspension) ? Contrairement à l'efficacité de flux de "
            "l'onglet précédent, qui additionne des phases, celle-ci repose sur vos statuts : elle "
            "montre quelle file d'attente précise est la plus coûteuse."
        )
        if not (config.get("active_statuses") or []):
            st.info(
                "Pour activer cette analyse, listez dans config/workflow.yaml les statuts où l'on "
                "travaille réellement (`active_statuses`), par exemple : En cours de dev, In Progress, "
                "En test, In Review. Tous les autres statuts (hors backlog) seront comptés comme de "
                "l'attente."
            )
        else:
            par_ticket, par_statut = compute_active_vs_queue(filtered_df, config)
            if par_ticket.empty:
                st.info("Pas de ticket terminé avec un début de développement et une fermeture pour cette sélection.")
            else:
                m1, m2, m3 = st.columns(3)
                m1.metric("Efficacité réelle médiane", f"{par_ticket['Efficacité réelle (%)'].median():.0f} %")
                m2.metric("Efficacité réelle moyenne", f"{par_ticket['Efficacité réelle (%)'].mean():.0f} %")
                m3.metric("Tickets analysés", len(par_ticket))

                trend_aq = compute_active_vs_queue_trend(par_ticket, freq=freq)
                if not trend_aq.empty:
                    fig_aq = px.bar(
                        trend_aq,
                        x="Période",
                        y="Jours",
                        color="Type de temps",
                        color_discrete_map={"Actif": "#2ca02c", "Attente": "#d62728"},
                        title="Temps actif et temps d'attente moyens (tickets terminés)",
                        hover_data=["Nb tickets"],
                    )
                    _partial = flag_partial_period(fig_aq, freq)
                    st.plotly_chart(fig_aq, width="stretch", key="active_queue_chart")
                    scope_caption("jours (moyenne par ticket)", f"tickets fermés dans chaque {granularite.lower()}", _partial)

                if not par_statut.empty:
                    st.markdown("**Files d'attente, classées par part du temps d'attente total**")
                    fig_q = px.bar(
                        par_statut.head(12),
                        x="Part de l'attente (%)",
                        y="Statut d'attente",
                        orientation="h",
                        title="Où les tickets attendent le plus",
                        hover_data=["Nb tickets", "Temps moyen (j)", "Temps médian (j)", "Temps P85 (j)"],
                    )
                    fig_q.update_layout(yaxis={"categoryorder": "total ascending"})
                    st.plotly_chart(fig_q, width="stretch", key="queue_status_chart")
                    st.dataframe(par_statut, width="stretch", hide_index=True)
                    st.caption(
                        "Un statut qui ne devrait PAS compter comme attente (c'est du vrai travail) ? "
                        "Ajoutez-le à `active_statuses` dans workflow.yaml. Un statut d'attente par "
                        "construction (ex. « A approuver ») est au contraire une cible naturelle de réduction."
                    )


with tabs[9]:
    if show[9]:   # onglet fermé : rien n'est calculé
        st.divider()
        st.markdown("**Lead Time à double lecture : livraison ou clôture ?**")
        st.caption(
            "« Lead Time » s'arrête à la LIVRAISON (statut de fin, ex. Approuvé sur LIMU) ; la clôture "
            "finale (ex. Fermé) peut venir bien plus tard (fermeture automatique ou administrative). "
            "L'écart est l'attente de clôture : il ne mesure pas du travail, seulement un délai "
            "administratif. Statuts de clôture finale : `final_closing_statuses` dans workflow.yaml."
        )
        resume_lt, tendance_lt = compute_lead_time_double_reading(filtered_df, freq=freq)
        if not resume_lt:
            st.info("Pas de ticket avec une clôture finale connue pour cette sélection.")
        else:
            l1, l2, l3, l4 = st.columns(4)
            l1.metric("Lead Time jusqu'à livraison (médiane)", fmt_days(resume_lt['lead_livraison_median']))
            l2.metric("Lead Time jusqu'à clôture (médiane)", fmt_days(resume_lt['lead_cloture_median']))
            l3.metric("Attente de clôture (médiane / P85)", f"{resume_lt['attente_mediane']:.1f} / {resume_lt['attente_p85']:.1f} j")
            l4.metric("Part de l'attente de clôture", f"{resume_lt['part_attente_pct']:.0f} %")
            st.caption(f"Calculé sur {resume_lt['nb']} ticket(s) fermés définitivement.")
            if not tendance_lt.empty:
                fig_lt = px.bar(
                    tendance_lt,
                    x="Période",
                    y="Attente de clôture moyenne (j)",
                    hover_data=["Nb tickets"],
                    title="Attente de clôture moyenne par période",
                )
                _partial = flag_partial_period(fig_lt, freq)
                st.plotly_chart(fig_lt, width="stretch", key="closure_wait_chart")
                scope_caption("jours (moyenne par ticket)", f"tickets fermés dans chaque {granularite.lower()}", _partial)
