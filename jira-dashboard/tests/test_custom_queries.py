"""Requêtes personnalisées : définition différente par projet Jira (services/custom_queries.py)."""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from services.custom_queries import build_jql, definitions, validation_error

PAGE = str(Path(__file__).resolve().parents[1] / "vues" / "15_Requetes_Personnalisees.py")
TECH = {"LIMU": 'issuetype = Task AND "Epic Link" in (LIMU-1, LIMU-97)', "LIVE": "issuetype = Task"}


def test_per_project_definition_builds_one_jql():
    assert build_jql(TECH) == ('(project = "LIMU" AND (issuetype = Task AND "Epic Link" in (LIMU-1, LIMU-97))) '
                               'OR (project = "LIVE" AND (issuetype = Task))')
    assert build_jql("  project = X  ") == "project = X" and definitions("project = X") is None
    assert definitions(TECH) == TECH


def test_validation():
    assert validation_error("a", TECH) is None and validation_error("a", "project = X") is None
    assert "vide" in validation_error("a", "  ")
    assert "LIVE" in validation_error("a", {"LIMU": "x", "LIVE": ""})
    assert "list" in validation_error("a", ["x"])


def test_real_config_loads_with_per_project_definition():
    from services.metrics import CONFIG_PATH, load_workflow_config
    if not CONFIG_PATH.exists():
        pytest.skip("pas de config/workflow.yaml")
    load_workflow_config()   # ne lève pas


def test_page_splits_results_by_project(monkeypatch):
    import services.jira_client as jc
    import services.metrics as metrics
    monkeypatch.setattr(metrics, "load_workflow_config", lambda *a, **k: {"custom_ticket_queries": {"Tickets tech": TECH}})
    monkeypatch.setattr(jc.JiraConfig, "from_env", classmethod(lambda cls: object()))
    sent = []

    def fake_search(self, jql, fields, max_results=5000):
        sent.append(jql)
        issue = lambda key, project: {"key": key, "fields": {"summary": key, "project": {"key": project},
                                                             "issuetype": {"name": "Task"}, "status": {"name": "Done"},
                                                             "created": "2026-10-05T10:00:00.000+0000"}}
        return [issue("LIMU-5", "LIMU"), issue("LIVE-7", "LIVE"), issue("LIVE-8", "LIVE")]

    monkeypatch.setattr(jc.JiraClient, "__init__", lambda self, cfg: None)
    monkeypatch.setattr(jc.JiraClient, "search_by_jql", fake_search)
    at = AppTest.from_file(PAGE, default_timeout=60).run()
    assert not at.exception and "Définition par projet" in " ".join(m.value for m in at.markdown)
    at.button(key="custom_query_run").click().run()
    assert not at.exception, [e.message for e in at.exception]
    assert sent == [build_jql(TECH)]
    metrics_ = {m.label: m.value for m in at.metric}
    assert metrics_["Nombre total de tickets correspondants"] == "3" and metrics_["LIMU"] == "1" and metrics_["LIVE"] == "2"
