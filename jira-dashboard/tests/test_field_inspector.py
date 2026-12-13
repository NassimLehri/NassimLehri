"""Inspection des champs d'un ticket (écart d'environnement avec une requête Jira)."""

from services.field_inspector import configured_field_report, environment_fields, field_history, find_issue, search_value
from services.jira_client import JiraClient, JiraConfig

ISSUE = {
    "key": "LIMU-2232",
    "fields": {
        "customfield_10403": {"value": "Production", "child": {"value": "Recette"}},   # champ en cascade
        "customfield_99999": [{"value": "Recette"}],
        "summary": "Bug en recette",
    },
    "changelog": {"histories": [
        {"created": "2026-10-20T10:00:00.000+0200", "author": {"displayName": "Alice"},
         "items": [{"field": "Environnement", "fieldId": "customfield_10403", "fromString": "Recette", "toString": "Production"}]},
        {"created": "2026-10-21T10:00:00.000+0200", "items": [{"field": "status", "fromString": "Open", "toString": "Go pour Dev"}]},
    ]},
}
CONFIG = {"environment_field": "customfield_10403", "environment_field_by_project": {}}


def test_find_issue_is_case_insensitive():
    assert find_issue([ISSUE], " limu-2232 ") is ISSUE and find_issue([ISSUE], "LIMU-1") is None


def test_report_flags_cascading_field_and_missing_fields():
    fields = environment_fields(CONFIG, "LIMU")
    assert fields["customfield_10403"] == "environment_field (utilisé)" and "environment" in fields
    report = configured_field_report(ISSUE, fields).set_index("Champ")
    assert report.loc["customfield_10403", "Libellé retenu par l'application"] == "Production"
    assert "CASCADE" in report.loc["customfield_10403", "Remarque"]
    assert report.loc["environment", "Valeur brute (Jira)"].startswith("(non demandé")


def test_project_specific_field_takes_precedence():
    fields = environment_fields({**CONFIG, "environment_field_by_project": {"LIMU": "customfield_99999"}}, "LIMU")
    assert list(fields)[0] == "customfield_99999" and fields["customfield_10403"] == "environment_field"


def test_history_and_search():
    hist = field_history(ISSUE, ["customfield_10403"])
    assert list(hist[["De", "Vers", "Auteur"]].iloc[0]) == ["Recette", "Production", "Alice"]
    found = search_value(ISSUE, "recette", {"customfield_99999": "Environnement LIMU"})
    assert set(found["Champ"]) >= {"customfield_10403", "customfield_99999", "summary"}
    assert "Environnement LIMU" in set(found["Nom du champ"])
    assert any(found["Où"].str.startswith("Historique"))


def test_client_fetches_all_fields_of_one_ticket(monkeypatch):
    client = JiraClient(JiraConfig(url="https://jira.example", project="LIMU", token="x"))
    calls = []
    monkeypatch.setattr(client, "_get_with_retries", lambda url, params: calls.append((url, params)) or {"key": "LIMU-2232"})
    assert client.fetch_issue_all_fields(" LIMU-2232 ") == {"key": "LIMU-2232"}
    assert calls == [("https://jira.example/rest/api/2/issue/LIMU-2232", {"fields": "*all", "expand": "names,changelog"})]


def test_administration_inspector(monkeypatch, config):
    from pathlib import Path
    from streamlit.testing.v1 import AppTest
    import services.metrics as metrics
    monkeypatch.setattr(metrics, "load_workflow_config", lambda *a, **k: {**config, **CONFIG})
    at = AppTest.from_file(str(Path(__file__).resolve().parent.parent / "vues" / "10_Administration.py"), default_timeout=60)
    at.session_state["issues"] = [ISSUE]
    at.run()
    at.text_input(key="inspect_key").set_value("limu-2232").run()
    assert not at.exception, [e.message for e in at.exception]
    tables = [d.value for d in at.dataframe]
    assert any("Libellé retenu par l'application" in t.columns for t in tables)
    assert any(list(t.columns[:2]) == ["Date", "Champ"] and len(t) == 1 for t in tables)
    [b for b in at.button if b.label.startswith("🔍 Chercher")][0].click().run()      # pas de .env : message clair
    assert not at.exception and any("Connexion Jira non configurée" in w.value for w in at.warning)
