"""Accueil : premier chargement complet, mise à jour incrémentale, réouverture sans appel Jira."""

from pathlib import Path

from streamlit.testing.v1 import AppTest

from tests.test_pages_smoke import _issues

PAGE = str(Path(__file__).resolve().parent.parent / "vues" / "00_Accueil.py")
CALLS = []


class _Client:
    DEFAULT_FIELDS = ["summary"]

    def __init__(self, config):
        from services.jira_config import JiraConfig
        self.config = JiraConfig(url="https://jira.example", project="LIMU", token="x")
        self.last_fetch_timings = {"total_s": 0.1}

    def fetch_issues(self, max_results, fields, jql=None, **_):
        CALLS.append(jql or "COMPLET")
        issues = _issues()
        return [] if jql and "updated" in jql else issues[:max_results]

    def search_by_jql(self, jql, fields, max_results):
        return [{"key": i["key"]} for i in _issues()][:max_results]


def _app(monkeypatch, tmp_path, config):
    import services.incremental as inc
    import services.jira_client as jc
    import services.metrics as metrics
    from services.jira_config import JiraConfig
    monkeypatch.setattr(metrics, "load_workflow_config", lambda *a, **k: config)
    monkeypatch.setattr(jc, "JiraClient", _Client)
    monkeypatch.setattr(JiraConfig, "from_env", classmethod(lambda cls: JiraConfig(url="https://jira.example", project="LIMU", token="x")))
    monkeypatch.setattr(inc, "snapshot_path", lambda: tmp_path / inc.SNAPSHOT_NAME)
    return AppTest.from_file(PAGE, default_timeout=60)


def _captions(at):
    return " | ".join(c.value for c in at.caption)


def _button(at, label):
    return [b for b in at.button if b.label == label][0]


def test_full_then_incremental_then_reopen(monkeypatch, tmp_path, config):
    CALLS.clear()
    at = _app(monkeypatch, tmp_path, config).run()
    assert not at.exception and at.session_state["tickets_df"] is None
    assert not [b for b in at.button if b.label == "🔄 Mettre à jour les données"]   # un seul bouton avant le 1er chargement

    _button(at, "📥 Charger les données").click().run()
    assert not at.exception, [e.message for e in at.exception]
    assert "Chargement complet en" in _captions(at) and "(aucun chargement précédent)" in _captions(at)
    assert CALLS == ["COMPLET"]
    # Le panneau annonce ce que fera « Mettre à jour » : incrémental...
    assert "⚡ Rapide : ne récupère que les tickets créés ou modifiés" in _captions(at)
    # ... ou complet si le nombre maximum change.
    at.number_input(key="max_results").set_value(1000).run()
    assert "Rechargera **tous** les tickets" in _captions(at) and "nombre maximum" in _captions(at)
    at.number_input(key="max_results").set_value(2000).run()

    _button(at, "🔄 Mettre à jour les données").click().run()
    assert "Mise à jour incrémentale" in _captions(at)
    assert CALLS[1] == "(project=LIMU) AND updated >= -2d ORDER BY created DESC"   # tickets modifiés seulement
    assert "COMPLET" not in CALLS[1:]

    # Nouvelle session : les données réapparaissent sans appel à Jira.
    CALLS.clear()
    at2 = _app(monkeypatch, tmp_path, config).run()
    assert not at2.exception and at2.session_state["tickets_df"] is not None
    assert "Dernier chargement enregistré" in _captions(at2) and CALLS == []

    _button(at2, "🔁 Rechargement complet").click().run()
    assert "rechargement complet demandé" in _captions(at2) and CALLS == ["COMPLET"]


class _EmptyClient(_Client):
    def fetch_issues(self, max_results, fields, jql=None, **_):
        CALLS.append(jql or "COMPLET")
        return []

    def search_by_jql(self, jql, fields, max_results):
        return []


def test_zero_tickets_gives_clear_message_and_saves_nothing(monkeypatch, tmp_path, config):
    import services.incremental as inc
    import services.jira_client as jc
    at = _app(monkeypatch, tmp_path, config)
    monkeypatch.setattr(jc, "JiraClient", _EmptyClient)
    at.run()
    _button(at, "📥 Charger les données").click().run()
    assert not at.exception, [e.message for e in at.exception]
    assert any("aucun ticket" in e.value and "project=LIMU" in e.value for e in at.error)
    assert at.session_state["tickets_df"] is None
    assert not (tmp_path / inc.SNAPSHOT_NAME).exists()                    # rien d'enregistré
    assert _button(at, "📥 Charger les données") and at.session_state["tickets_df"] is None


def test_empty_snapshot_from_older_version_is_not_reopened(monkeypatch, tmp_path, config):
    import services.incremental as inc
    from services.jira_config import JiraConfig
    cfg = JiraConfig(url="https://jira.example", project="LIMU", token="x")
    fields = _Client.DEFAULT_FIELDS + __import__("services.cache", fromlist=["x"]).collect_custom_fields(config)
    inc.save_snapshot({"format": 1, "signature": inc.scope_signature(cfg, fields, 2000), "loaded_at": "2026-11-01T00:00:00+00:00",
                       "full_loaded_at": "2026-11-01T00:00:00+00:00", "issues": []}, tmp_path / inc.SNAPSHOT_NAME)
    at = _app(monkeypatch, tmp_path, config).run()
    assert not at.exception and at.session_state["tickets_df"] is None
