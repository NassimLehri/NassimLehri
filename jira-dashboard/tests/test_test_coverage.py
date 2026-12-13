"""Couverture de test des US : lien lu des deux côtés, tests par US, couverture par projet, onglet de la page."""

from pathlib import Path

import pandas as pd
from streamlit.testing.v1 import AppTest

from services.xray import build_test_coverage, build_test_links, coverage_by_project

TESTS_TYPE = {"name": "Test", "inward": "is tested by", "outward": "tests"}


def _issues():
    return [
        # LIMU-1 : testée par LIMU-T1 (test chargé, lien lu côté test) et par XTEST-9 (projet non chargé, lien côté US)
        {"key": "LIMU-1", "fields": {"summary": "US 1", "issuelinks": [
            {"type": TESTS_TYPE, "inwardIssue": {"key": "XTEST-9", "fields": {
                "summary": "Test externe", "status": {"name": "Ready"}, "issuetype": {"name": "Test"}}}}]}},
        {"key": "LIMU-T1", "fields": {"summary": "Test 1", "issuetype": {"name": "Test"}, "status": {"name": "Done"},
                                      "issuelinks": [{"type": TESTS_TYPE, "outwardIssue": {"key": "LIMU-1"}}]}},
        {"key": "LIMU-2", "fields": {"summary": "US 2", "issuelinks": []}},
        {"key": "LIVE-3", "fields": {"summary": "US 3", "issuelinks": [
            {"type": TESTS_TYPE, "inwardIssue": {"key": "LIVE-T3", "fields": {"issuetype": {"name": "Test"}}}}]}},
    ]


def _df():
    return pd.DataFrame({"Ticket": ["LIMU-1", "LIMU-2", "LIVE-3", "LIMU-T1"], "Projet": ["LIMU", "LIMU", "LIVE", "LIMU"],
                         "Type": ["Story", "Story", "Story", "Test"], "Statut": "En cours",
                         "Type Groupe": ["feature", "feature", "feature", "test"]})


def test_links_are_read_from_both_sides_including_unloaded_projects():
    links = build_test_links(_issues(), ["tests"]).set_index("Test")
    assert set(links.index) == {"LIMU-T1", "XTEST-9", "LIVE-T3"}
    assert links.loc["XTEST-9", "Projet du test"] == "XTEST" and links.loc["XTEST-9", "Statut du test"] == "Ready"
    assert links.loc["LIMU-T1", "Statut du test"] == "Done"                          # infos du test chargé


def test_coverage_lists_tests_and_splits_by_project():
    cov = build_test_coverage(_issues(), ["tests"], _df()).set_index("Ticket")
    assert cov.loc["LIMU-1", "Nb tests liés"] == 2 and cov.loc["LIMU-1", "Tests liés"] == "LIMU-T1, XTEST-9"
    assert not cov.loc["LIMU-2", "Couvert"] and cov.loc["LIVE-3", "Couvert"] and "LIMU-T1" not in cov.index
    by = coverage_by_project(cov.reset_index()).set_index("Projet")
    assert by.loc["LIMU", "Taux de couverture (%)"] == 50.0 and by.loc["LIVE", "Couvertes"] == 1


def test_coverage_tab_renders_with_project_filter(monkeypatch, config):
    import services.metrics as metrics
    from services.metrics import build_tickets_dataframe
    from tests.conftest import make_issue
    cfg = {**config, "test_link_labels": ["tests"]}
    monkeypatch.setattr(metrics, "load_workflow_config", lambda *a, **k: cfg)
    issues = [make_issue("LIMU-1", "Story", [(24, "En cours de dev")]), make_issue("LIVE-3", "Story", [(24, "En Cours")])]
    issues[0]["fields"]["issuelinks"] = _issues()[0]["fields"]["issuelinks"]
    at = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "vues" / "06_Tests_Xray.py"), default_timeout=60)
    at.session_state["tickets_df"] = build_tickets_dataframe(issues, cfg)
    at.session_state["issues"] = issues
    at.session_state["xray_onglet"] = "🎯 Couverture de test"
    at.run()
    assert not at.exception, [e.message for e in at.exception]
    assert {m.label: m.value for m in at.metric}["Taux de couverture"] == "50.0 %"
    assert any("XTEST-9" in str(d.value.get("Test", pd.Series()).tolist()) for d in at.dataframe)
    at.multiselect(key="cov_projects").set_value(["LIVE"]).run()
    assert not at.exception and {m.label: m.value for m in at.metric}["Taux de couverture"] == "0.0 %"


def test_execution_results_section(monkeypatch, config):
    import services.jira_client as jc
    import services.metrics as metrics
    import ui.xray_results as xr
    from services.metrics import build_tickets_dataframe
    from tests.conftest import make_issue
    cfg = {**config, "test_link_labels": ["tests"],
           "issue_types": {**config.get("issue_types", {}), "test_execution": ["Test Execution"]}}
    monkeypatch.setattr(metrics, "load_workflow_config", lambda *a, **k: cfg)
    monkeypatch.setattr(jc.JiraConfig, "from_env", classmethod(lambda cls: object()))
    monkeypatch.setattr(jc, "JiraClient", lambda c: object())
    monkeypatch.setattr(xr, "fetch_execution_tests",
                        lambda client, key: [{"key": "XTEST-9", "status": "FAIL"}] if key == "LIMU-90" else [])
    issues = [make_issue("LIMU-1", "Story", [(24, "En cours de dev")]), make_issue("LIMU-90", "Test Execution", [(24, "Done")])]
    issues[0]["fields"]["issuelinks"] = _issues()[0]["fields"]["issuelinks"]
    at = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "vues" / "06_Tests_Xray.py"), default_timeout=60)
    at.session_state["tickets_df"] = build_tickets_dataframe(issues, cfg)
    at.session_state["issues"] = issues
    at.session_state["xray_onglet"] = "🎯 Couverture de test"
    at.run()
    assert not at.exception, [e.message for e in at.exception]
    at.button(key="xray_runs_fetch").click().run()
    assert not at.exception, [e.message for e in at.exception]
    metrics_ = {m.label: m.value for m in at.metric}
    assert metrics_["❌ Au moins un échec"] == "1" and metrics_["✅ Tests réussis"] == "0"
