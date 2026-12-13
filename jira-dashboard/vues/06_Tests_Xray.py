"""
vues/06_Tests_Xray.py
========================
Analyse Tests / Qualité : anomalies liées aux Stories/Tasks (via les liens
Jira/Xray), densité de défauts, régressions post-livraison, analyse
détaillée des anomalies, et vue d'ensemble des tickets Xray (Test / Test
Execution / Test Plan) si utilisés.
"""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import streamlit as st

from services.errors import report
from services.filters import render_filters
from services.metrics import load_workflow_config
from services.xray import (
    build_defect_links,
    build_defects_per_ticket,
    build_test_coverage,
    build_test_links,
    coverage_by_project,
    build_xray_overview,
    classify_defect_timing,
    compute_test_coverage_summary,
    list_detected_link_labels,
)
from services.jira_client import JiraConfig
from ui.anomalies_detail import render_anomalies_detail
from ui.xray_results import render_xray_execution_results
from ui.date_columns import blank_missing_text, jira_link_config

st.title("🧪 Tests / Qualité / Xray")
st.caption(
    "Anomalies détectées par ticket, densité de défauts, régressions post-livraison, "
    "analyse détaillée des anomalies, et vue d'ensemble Xray si utilisé sur ce projet."
)

if st.session_state.get("tickets_df") is None:
    st.warning("Aucune donnée chargée. Retournez à la page d'accueil pour charger les tickets Jira.")
    st.stop()

df = st.session_state["tickets_df"]
issues = st.session_state.get("issues") or []
config = load_workflow_config()

# =======================================================================
# Filtres partagés (toujours actifs, quelle que soit la config ci-dessous)
# =======================================================================
filtered_df = render_filters(df)
if filtered_df.empty:
    st.info("Aucun ticket ne correspond aux filtres sélectionnés.")
    st.stop()

filtered_keys = set(filtered_df["Ticket"])

# =======================================================================
# 0. Diagnostic : libellés de liens réellement détectés
# =======================================================================
with st.expander("🔬 Libellés de liens détectés (pour configurer defect_link_labels / test_link_labels)"):
    st.caption(
        "Le libellé exact reliant une anomalie à son ticket (Story/Task), ou un Test à ce "
        "qu'il teste, varie selon les instances Jira/Xray. Voici tous ceux réellement "
        "rencontrés dans vos tickets chargés — copiez celui qui correspond dans "
        "`defect_link_labels` ou `test_link_labels` (config/workflow.yaml)."
    )
    detected_labels = list_detected_link_labels(issues)
    if detected_labels:
        st.dataframe({"Libellé détecté": detected_labels}, width="stretch", hide_index=True)
    else:
        st.info("Aucun lien Jira (issuelinks) détecté dans les tickets chargés.")

defect_link_labels = config.get("defect_link_labels", [])


# Ouverture sur « Détail anomalies » (délais de correction, backlog : l'usage le plus courant).
# Onglets suivis : seul l'onglet ouvert est calculé (show).
from services.tab_links import open_requested_tab
open_requested_tab("vues/06_Tests_Xray.py")   # lien de l'Accueil vers un onglet précis (?onglet=anomalies...)
tabs = st.tabs(['🔗 Anomalies liées', '📋 Détail anomalies', '🎯 Couverture de test', '📦 Xray'],
               default='📋 Détail anomalies', key="xray_onglet", on_change="rerun")
show = [tab.open is not False for tab in tabs]

with tabs[0]:
    if show[0]:   # onglet fermé : rien n'est calculé
        # =======================================================================
        # 1-3. Anomalies liées, densité, régressions — nécessitent defect_link_labels
        # =======================================================================
        if not defect_link_labels:
            st.warning(
                "⚠️ `defect_link_labels` n'est pas configuré dans `config/workflow.yaml` — "
                "impossible de relier les anomalies à leur ticket sans savoir quel libellé "
                "utiliser (section ci-dessous ignorée). Ouvrez l'encart ci-dessus pour voir les "
                "libellés disponibles, puis ajoutez par exemple :\n\n"
                "```yaml\ndefect_link_labels:\n  - is defect of\n```"
            )
        else:
            st.subheader("Anomalies liées par ticket")

            defect_links = build_defect_links(issues, defect_link_labels)
            # Ne garder que les liens dont le ticket lié fait partie de la sélection filtrée
            if not defect_links.empty:
                defect_links = defect_links[defect_links["Ticket lié"].isin(filtered_keys)]

            if defect_links.empty:
                st.info(
                    "Aucune anomalie liée trouvée avec le(s) libellé(s) configuré(s) "
                    f"({', '.join(defect_link_labels)}) sur la sélection actuelle."
                )
            else:
                per_ticket = build_defects_per_ticket(defect_links, df)

                c1, c2, c3 = st.columns(3)
                c1.metric("Anomalies liées (total)", len(defect_links))
                c2.metric("Tickets impactés", per_ticket["Ticket"].nunique())
                c3.metric("Moyenne anomalies / ticket impacté", f"{per_ticket['Nb anomalies liées'].mean():.1f}")

                top20 = per_ticket.head(20)
                fig = px.bar(
                    top20,
                    x="Nb anomalies liées",
                    y="Ticket",
                    orientation="h",
                    color="Type" if "Type" in top20.columns else None,
                    title="Top 20 — tickets avec le plus d'anomalies liées",
                    hover_data=[c for c in ["Statut", "Story Points", "Densité (anos/SP)"] if c in top20.columns],
                )
                fig.update_layout(yaxis={"categoryorder": "total ascending"})
                st.plotly_chart(fig, width="stretch", key="defects_per_ticket_chart")

                st.dataframe(per_ticket, width="stretch", hide_index=True, height=300)

                st.divider()

                # ===================================================================
                # 2. Densité de défauts
                # ===================================================================
                st.subheader("Densité de défauts (anomalies / Story Point)")
                densite_df = (
                    per_ticket.dropna(subset=["Densité (anos/SP)"])
                    if "Densité (anos/SP)" in per_ticket.columns
                    else per_ticket.iloc[0:0]
                )

                if not densite_df.empty:
                    fig = px.scatter(
                        densite_df,
                        x="Story Points",
                        y="Nb anomalies liées",
                        color="Type" if "Type" in densite_df.columns else None,
                        size="Densité (anos/SP)",
                        hover_name="Ticket",
                        title="Anomalies liées vs Story Points",
                    )
                    st.plotly_chart(fig, width="stretch", key="defect_density_chart")
                else:
                    st.info("Story Points non disponibles sur les tickets concernés : densité non calculable.")

                st.divider()

                # ===================================================================
                # 3. Régressions post-livraison
                # ===================================================================
                st.subheader("Anomalies avant / après livraison (régressions)")
                st.caption(
                    "Une anomalie créée APRÈS la date de livraison du ticket auquel elle est liée "
                    "est un signal de régression : le problème est apparu après la mise à disposition."
                )

                timing_df = classify_defect_timing(defect_links, df)

                if not timing_df.empty:
                    timing_counts = timing_df["Timing"].value_counts().reset_index()
                    timing_counts.columns = ["Timing", "Nombre"]

                    # Taux de fuite de défauts (%) : proportion d'anomalies liées
                    # apparues APRÈS livraison, calculée sur le sous-ensemble
                    # classable (exclut les cas "Inconnu (date manquante)", qui
                    # fausseraient sinon le taux en le diluant avec des données
                    # absentes plutôt que réellement "avant livraison").
                    classified = timing_df[timing_df["Timing"] != "Inconnu (date manquante)"]
                    nb_regressions = int((timing_df["Timing"] == "Après livraison (régression)").sum())
                    taux_fuite = round(nb_regressions / len(classified) * 100, 1) if not classified.empty else None

                    col1, col2 = st.columns([1, 2])
                    with col1:
                        st.metric("Régressions détectées", nb_regressions)
                        st.metric(
                            "Taux de fuite de défauts",
                            f"{taux_fuite} %" if taux_fuite is not None else "—",
                            help="% des anomalies liées classables qui sont apparues APRÈS la livraison "
                            "du ticket concerné (indicateur qualité standard : plus bas = mieux, signifie "
                            "que la phase de test attrape la majorité des défauts avant mise à disposition).",
                        )
                        fig = px.pie(timing_counts, names="Timing", values="Nombre", hole=0.4, title="Répartition")
                        st.plotly_chart(fig, width="stretch", key="defect_timing_pie")
                    with col2:
                        st.dataframe(
                            timing_df.sort_values("Timing"),
                            width="stretch",
                            hide_index=True,
                            height=350,
                        )
                else:
                    st.info(
                        "Impossible de classer avant/après livraison : la colonne 'Date livraison' "
                        "n'est pas renseignée sur les tickets liés (aucun n'a atteint le statut Livré)."
                    )


with tabs[1]:
    if show[1]:   # onglet fermé : rien n'est calculé
        render_anomalies_detail(filtered_df, config)

with tabs[2]:
    if show[2]:   # onglet fermé : rien n'est calculé
        # =======================================================================
        # 5. Couverture de test par US / Task
        # =======================================================================
        st.subheader("🎯 Couverture de test — US / Task")
        st.caption(
            "Pour chaque Story/Epic (feature) ou Task, hors sous-tâches et anomalies : au moins un "
            "Test Xray lui est-il lié ? C'est la question qui compte réellement en qualité — pas le "
            "nombre brut de tickets Test/Test Execution/Test Plan."
        )

        test_link_labels = config.get("test_link_labels", [])

        if not test_link_labels:
            st.warning(
                "⚠️ `test_link_labels` n'est pas configuré dans `config/workflow.yaml` — impossible "
                "de calculer la couverture de test sans savoir quel libellé utilise votre instance "
                "pour relier un Test à ce qu'il teste. Ouvrez l'encart de diagnostic en haut de page "
                "pour voir les libellés disponibles, puis ajoutez par exemple :\n\n"
                "```yaml\ntest_link_labels:\n  - tests\n```"
            )
        else:
            coverage = build_test_coverage(issues, test_link_labels, df)
            if not coverage.empty:
                coverage = coverage[coverage["Ticket"].isin(filtered_keys)]   # filtres de la barre latérale

            if coverage.empty:
                st.info(
                    "Aucune US/Task éligible trouvée avec le(s) libellé(s) configuré(s) "
                    f"({', '.join(test_link_labels)}) sur la sélection actuelle."
                )
            else:
                st.caption(
                    "Lien lu des deux côtés : le test « " + " / ".join(test_link_labels) + " » la US, ou la US « est "
                    "testée par » le test. Un test d'un autre projet Jira compte donc, même s'il n'est pas chargé "
                    "(son type et son statut viennent alors du lien)."
                )
                # Projet : filtre de la barre latérale, puis filtre propre à l'onglet pour n'afficher que le projet utile.
                _cov_projects = sorted(coverage["Projet"].dropna().unique())
                if len(_cov_projects) > 1:
                    _sel_cov = st.multiselect("Projets Jira des US / Tasks", _cov_projects, key="cov_projects",
                                              placeholder="Tous les projets",
                                              help="S'ajoute au filtre Projet de la barre latérale ; vide = tous.")
                    if _sel_cov:
                        coverage = coverage[coverage["Projet"].isin(_sel_cov)]
                summary = compute_test_coverage_summary(coverage)

                c1, c2, c3 = st.columns(3)
                c1.metric("Taux de couverture", f"{summary['taux_pct']:.1f} %" if summary["taux_pct"] is not None else "—")
                c2.metric("US/Task couvertes", summary["couverts"])
                c3.metric("US/Task NON couvertes", summary["non_couverts"])

                by_project = coverage_by_project(coverage)
                if len(by_project) > 1:
                    st.markdown("**Couverture par projet Jira**")
                    st.dataframe(by_project, width="stretch", hide_index=True)

                fig = px.pie(
                    names=["Couvertes", "Non couvertes"],
                    values=[summary["couverts"], summary["non_couverts"]],
                    hole=0.4,
                    title="Répartition de la couverture de test",
                    color_discrete_sequence=["#2ca02c", "#d62728"],
                )
                st.plotly_chart(fig, width="stretch", key="test_coverage_pie")

                try:
                    _jira_url = JiraConfig.from_env().url
                except Exception:
                    _jira_url = ""

                st.markdown("**US/Task non couvertes** (à traiter en priorité) :")
                non_couvertes = coverage[~coverage["Couvert"]].drop(columns=["Couvert", "Tests liés"])
                if not non_couvertes.empty:
                    _t, _cfg = jira_link_config(blank_missing_text(non_couvertes), _jira_url)
                    st.dataframe(_t, width="stretch", hide_index=True, height=300, column_config=_cfg)
                else:
                    st.success("✅ Toutes les US/Task de la sélection sont couvertes par au moins un test.")

                # US -> tests : par quels tests chaque US est couverte, et de quel projet viennent ces tests.
                st.markdown("**Tests par US / Task couverte**")
                _links = build_test_links(issues, test_link_labels)
                _links = _links[_links["Ticket testé"].isin(set(coverage["Ticket"]))]
                if _links.empty:
                    st.caption("Aucun test lié aux US / Tasks de la sélection.")
                else:
                    _us = coverage.set_index("Ticket")
                    _detail = pd.DataFrame({
                        "US / Task": _links["Ticket testé"],
                        "Projet de la US": _links["Ticket testé"].map(_us["Projet"]),
                        "Type de la US": _links["Ticket testé"].map(_us["Type"]),
                        "Test": _links["Test"],
                        "Projet du test": _links["Projet du test"],
                        "Type du test": _links["Type du test"],
                        "Statut du test": _links["Statut du test"],
                        "Résumé du test": _links["Résumé du test"],
                    }).sort_values(["US / Task", "Test"])
                    _test_projects = sorted(_detail["Projet du test"].dropna().unique())
                    st.caption(f"{len(_detail)} lien(s) US → test, {_detail['Test'].nunique()} test(s) distinct(s) ; "
                               f"projets des tests : {', '.join(_test_projects)}.")
                    _shown, _cfg_us = jira_link_config(blank_missing_text(_detail), _jira_url, column="US / Task")
                    _shown, _cfg_test = jira_link_config(_shown, _jira_url, column="Test")
                    st.dataframe(_shown, width="stretch", hide_index=True, height=350, column_config={**_cfg_us, **_cfg_test})
                    st.download_button("⬇️ Exporter US → tests (CSV)", key="cov_links_csv",
                                       data=_detail.to_csv(index=False, sep=";").encode("utf-8-sig"),
                                       file_name="couverture_tests_par_us.csv", mime="text/csv")

                render_xray_execution_results(df, config, coverage, build_test_links(issues, test_link_labels), _jira_url)


with tabs[3]:
    if show[3]:   # onglet fermé : rien n'est calculé
        # =======================================================================
        # 6. Détails Xray (Test / Test Execution / Test Plan)
        # =======================================================================
        with st.expander("📦 Détails Xray (effectifs et statuts Test Execution)"):
            xray_overview = build_xray_overview(df, config)

            if not xray_overview["configured"]:
                st.info(
                    "Les types de tickets Xray (Test, Test Execution, Test Plan) ne sont pas déclarés "
                    "dans `issue_types` (config/workflow.yaml). Si vous utilisez Xray, ajoutez par "
                    "exemple :\n\n"
                    "```yaml\nissue_types:\n  test:\n    - Test\n  test_execution:\n    - Test Execution\n"
                    "  test_plan:\n    - Test Plan\n```\n\n"
                    "Types de tickets détectés dans vos données chargées, pour vous aider à identifier "
                    "les bons noms :"
                )
                if issues:
                    from services.jira_client import JiraClient

                    try:
                        # Lecture des tickets déjà chargés : aucune connexion Jira nécessaire.
                        detected_types = JiraClient.list_detected_issue_types(issues)
                        st.dataframe({"Type détecté": detected_types}, width="stretch", hide_index=True)
                    except Exception as exc:
                        st.caption(f"Types détectés indisponibles ({report('Tests Xray : types détectés', exc)}).")
            else:
                counts = xray_overview["counts"]
                c1, c2, c3 = st.columns(3)
                c1.metric("Tests", counts.get("test", 0))
                c2.metric("Test Executions", counts.get("test_execution", 0))
                c3.metric("Test Plans", counts.get("test_plan", 0))

                test_execution_status = xray_overview.get("test_execution_status")
                if test_execution_status is not None and not test_execution_status.empty:
                    taux_reussite = xray_overview.get("taux_reussite_pct")
                    if taux_reussite is not None:
                        rc1, rc2, rc3 = st.columns(3)
                        rc1.metric(
                            "Taux de réussite",
                            f"{taux_reussite} %",
                            help="Calculé sur le STATUT du ticket Test Execution lui-même (son propre "
                            "workflow Jira), pas sur le détail de chaque test individuel exécuté à "
                            "l'intérieur — cette app n'a pas accès à l'API Xray dédiée qui donnerait "
                            "ce niveau de détail.",
                        )
                        rc2.metric("Réussis", xray_overview.get("nb_passed"))
                        rc3.metric("Échoués", xray_overview.get("nb_failed"))
                    else:
                        st.caption(
                            "ℹ️ Taux de réussite non calculable : configurez `test_passed_statuses` et "
                            "`test_failed_statuses` dans `config/workflow.yaml` avec les statuts Jira "
                            "réels de vos Test Executions (voir répartition ci-dessous pour les "
                            "identifier)."
                        )

                    fig = px.bar(
                        test_execution_status,
                        x="Statut",
                        y="Nombre",
                        title="Répartition des statuts de Test Execution",
                        color="Statut",
                    )
                    st.plotly_chart(fig, width="stretch", key="test_execution_status_chart")
                elif counts.get("test_execution", 0) > 0:
                    st.info("Test Executions détectées mais aucune donnée de statut exploitable.")

