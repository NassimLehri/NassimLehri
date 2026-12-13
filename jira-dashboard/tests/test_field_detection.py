"""Détection automatique des champs Sprint / Story Points / Epic Link (clés absentes de workflow.yaml)."""

import json

from services import field_detection as fd

FIELDS = [
    {"id": "customfield_10020", "name": "Sprint", "schema": {"custom": "com.pyxis.greenhopper.jira:gh-sprint"}},
    {"id": "customfield_10014", "name": "Epic Link", "schema": {"custom": "com.pyxis.greenhopper.jira:gh-epic-link"}},
    {"id": "customfield_10016", "name": "Story point estimate", "schema": {"type": "number"}},
    {"id": "customfield_10099", "name": "Sprint précédent", "schema": {"type": "string"}},
]


def test_pick_unambiguous_fields_only():
    assert fd.pick_fields(FIELDS) == {"sprint_field": "customfield_10020", "epic_field": "customfield_10014",
                                      "story_points_field": "customfield_10016"}
    twice = FIELDS + [{"id": "customfield_10030", "name": "Story Points", "schema": {}}]
    assert "story_points_field" not in fd.pick_fields(twice)          # deux candidats : on ne devine pas


class _Resp:
    status_code = 200
    ok = True
    headers = {"Content-Type": "application/json"}
    text = json.dumps(FIELDS)

    def json(self):
        return FIELDS


class _Client:
    timeout = 5

    class config:
        url = "https://jira.example"

    class session:
        @staticmethod
        def get(url, timeout=None):
            assert url.endswith("/rest/api/2/field")
            return _Resp()


def test_detect_save_and_apply(monkeypatch):
    monkeypatch.setenv("JIRA_URL", "https://jira.example")
    assert fd.needs_detection({}, "https://jira.example")
    fd.detect_and_save(_Client())
    assert not fd.needs_detection({}, "https://jira.example")
    cfg = fd.apply_detected({"sprint_field": "customfield_1"})        # clé écrite : elle l'emporte
    assert cfg == {"sprint_field": "customfield_1", "epic_field": "customfield_10014",
                   "story_points_field": "customfield_10016"}
    monkeypatch.setenv("JIRA_URL", "https://autre.example")
    assert fd.apply_detected({}) == {}                                # autre instance : non appliqué


def test_detected_fields_not_written_back(tmp_path, monkeypatch):
    import services.workflow_config as wc
    monkeypatch.setenv("JIRA_URL", "https://jira.example")
    fd.detect_and_save(_Client())
    cfg_file = tmp_path / "workflow.yaml"
    cfg_file.write_text("delay_days: calendaires\n", encoding="utf-8")
    monkeypatch.setattr(wc, "CONFIG_PATH", cfg_file)
    wc._parsed_cache.clear()
    cfg = wc.load_workflow_config()
    assert cfg["sprint_field"] == "customfield_10020"
    wc.save_workflow_config(cfg)
    assert cfg_file.read_text(encoding="utf-8") == "delay_days: calendaires\n"


def test_empty_detection_not_repeated():
    class Empty(_Client):
        class session:
            @staticmethod
            def get(url, timeout=None):
                r = _Resp()
                r.json = lambda: []
                return r
    fd.detect_and_save(Empty())
    assert not fd.needs_detection({}, "https://jira.example")
    assert fd.needs_detection({}, "https://autre.example")
