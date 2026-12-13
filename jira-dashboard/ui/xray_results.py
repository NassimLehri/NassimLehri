"""
ui/xray_results.py
==================
Tests / Xray > Couverture de test : « ▶️ Résultats d'exécution Xray » — US couverte ET tests réussis.
Calcul et appels : services/xray_runs.py (API Xray Server / Data Center, à la demande).
"""

from __future__ import annotations

import pandas as pd
import streamlit as st

from services.errors import report
from services.xray import get_xray_type_names
from services.xray_runs import XrayUnavailable, fetch_execution_tests, latest_statuses, us_results
from ui.date_columns import blank_missing_text, date_column_config, jira_link_config

STATE = "xray_execution_results"


def _fetch(executions: pd.DataFrame) -> None:
    from services.jira_client import JiraClient, JiraConfig
    client = JiraClient(JiraConfig.from_env())
    results, errors = [], []
    progress = st.progress(0.0, text="Lecture des Test Executions dans Xray…")
    for n, (key, when) in enumerate(zip(executions["Ticket"], executions["Date création"]), start=1):
        try:
            results.append((key, when, fetch_execution_tests(client, key)))
        except XrayUnavailable as exc:      # inutile d'insister sur les suivantes
            errors.append(str(exc))
            break
        except Exception as exc:
            errors.append(f"{key} : {report('Xray : tests d’une Test Execution', exc)}")
        progress.progress(n / len(executions), text=f"Test Executions lues : {n} / {len(executions)}")
    progress.empty()
    st.session_state[STATE] = {"statuses": latest_statuses(results), "nb": len(results), "errors": errors,
                               "lu_le": pd.Timestamp.now().strftime("%d/%m/%Y %H:%M")}


def render_xray_execution_results(df: pd.DataFrame, config: dict, coverage: pd.DataFrame, test_links: pd.DataFrame,
                                  jira_url: str) -> None:
    st.divider()
    st.subheader("▶️ Résultats d'exécution Xray")
    st.caption("Couverte ne veut pas dire validée : pour chaque US / Task couverte, le résultat de la DERNIÈRE exécution "
               "de chacun de ses tests (Test Execution la plus récente qui le contient), lu dans Xray Server / Data "
               "Center à la demande.")
    exec_types = get_xray_type_names(config)["test_execution"]
    executions = df[df["Type"].isin(exec_types)] if exec_types and "Type" in df.columns else df.iloc[0:0]
    if executions.empty:
        st.info("Aucune Test Execution chargée (types issue_types.test_execution dans workflow.yaml, et projet des "
                "Test Executions inclus dans le périmètre de chargement).")
        return
    executions = executions.sort_values("Date création", ascending=False)
    c1, c2 = st.columns([1, 2], vertical_alignment="bottom")
    nb = c1.number_input("Test Executions lues (les plus récentes)", 1, len(executions), min(30, len(executions)),
                         key="xray_runs_nb", help=f"{len(executions)} Test Execution(s) chargée(s) ; un appel Xray par "
                         "Test Execution.")
    if c2.button("▶️ Lire les résultats dans Xray", key="xray_runs_fetch"):
        _fetch(executions.head(int(nb)))
    state = st.session_state.get(STATE)
    if not state:
        st.caption("Cliquez sur le bouton pour lire les résultats (non fait automatiquement : un appel par Test Execution).")
        return
    for error in state["errors"]:
        st.warning(error)
    statuses = state["statuses"]
    st.caption(f"Lu le {state['lu_le']} : {state['nb']} Test Execution(s), {len(statuses)} test(s) avec un résultat.")
    results = us_results(test_links, statuses, coverage.loc[coverage["Couvert"], "Ticket"])
    if results.empty:
        st.info("Aucune US / Task couverte dans la sélection.")
        return
    counts = results["Résultat"].value_counts()
    m = st.columns(3)
    m[0].metric("✅ Tests réussis", int(counts.get("✅ Tests réussis", 0)), help="Tous les tests liés ont réussi à leur dernière exécution.")
    m[1].metric("❌ Au moins un échec", int(counts.get("❌ Au moins un échec", 0)))
    m[2].metric("⏳ Pas encore tous exécutés", int(counts.get("⏳ Pas encore tous exécutés", 0)),
                help="Au moins un test jamais exécuté dans les Test Executions lues, ou exécution non conclue (TODO, EXECUTING).")
    choice = st.selectbox("Voir les US / Tasks", ["Toutes"] + sorted(results["Résultat"].unique()), key="xray_runs_filter")
    shown = results if choice == "Toutes" else results[results["Résultat"] == choice]
    table, cfg = jira_link_config(blank_missing_text(shown), jira_url)
    st.dataframe(table, hide_index=True, width="stretch", column_config=cfg)
    with st.expander("Dernier résultat de chaque test"):
        t2, cfg2 = jira_link_config(blank_missing_text(statuses), jira_url, column="Test")
        st.dataframe(t2, hide_index=True, width="stretch", column_config={**date_column_config(t2, with_time=False), **cfg2})
