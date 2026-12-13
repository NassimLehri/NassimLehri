"""Liste de tickets choisie depuis l'Accueil (ticket_scope.json), prioritaire sur JIRA_PROJECT / JIRA_JQL."""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from services import ticket_scope
from services.jira_config import JiraConfig

ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture
def env(monkeypatch):
    monkeypatch.setenv("JIRA_URL", "https://jira.example")
    monkeypatch.setenv("JIRA_TOKEN", "x")
    monkeypatch.setenv("JIRA_PROJECT", "LIMU")
    monkeypatch.delenv("JIRA_JQL", raising=False)
    monkeypatch.delenv("JIRA_EMAIL", raising=False)


def test_normalize_and_validate():
    assert ticket_scope.normalize_projects(" limu, abc ;DEF limu") == "LIMU,ABC,DEF"
    assert ticket_scope.validation_error("projets", "") is not None
    assert "1AB" in ticket_scope.validation_error("projets", "LIMU,1AB")
    assert ticket_scope.validation_error("projets", "limu") is None
    assert ticket_scope.validation_error("jql", "  ") is not None
    assert ticket_scope.validation_error("jql", "project = LIMU") is None
    with pytest.raises(ValueError):
        ticket_scope.save_scope("projets", "")


def test_env_used_without_choice(env):
    assert ticket_scope.load_scope() is None
    assert JiraConfig.from_env().build_jql() == "project=LIMU ORDER BY created DESC"


def test_projects_choice_overrides_env(env):
    ticket_scope.save_scope("projets", "abc, def")
    cfg = JiraConfig.from_env()
    assert cfg.project == "ABC,DEF" and cfg.jql_override is None
    assert cfg.build_jql().startswith("project in (ABC, DEF)")


def test_jql_choice_overrides_env_and_reset(env, monkeypatch):
    monkeypatch.setenv("JIRA_JQL", "project = OLD")
    ticket_scope.save_scope("jql", " project = LIMU AND type = Bug ")
    assert JiraConfig.from_env().build_jql() == "project = LIMU AND type = Bug"
    ticket_scope.clear_scope()
    assert JiraConfig.from_env().build_jql() == "project = OLD"


def test_choice_without_project_in_env(monkeypatch, env):
    monkeypatch.delenv("JIRA_PROJECT")
    ticket_scope.save_scope("projets", "LIMU")
    assert JiraConfig.from_env().project == "LIMU"


def test_unreadable_file_ignored(env):
    ticket_scope.scope_path().write_text("{pas du json", encoding="utf-8")
    assert ticket_scope.load_scope() is None
    assert JiraConfig.from_env().project == "LIMU"


def test_choice_changes_scope_signature(env):
    from services.incremental import scope_signature
    before = scope_signature(JiraConfig.from_env(), ["status"], 2000)
    ticket_scope.save_scope("projets", "ABC")
    assert scope_signature(JiraConfig.from_env(), ["status"], 2000) != before


def test_home_editor_saves_choice_and_reloads(monkeypatch, env):
    at = AppTest.from_file(str(ROOT / "vues" / "00_Accueil.py"), default_timeout=60)
    at.session_state["saved_data_checked"] = True
    at.session_state["last_error"] = "réseau indisponible"     # écran de chargement : l'éditeur est dans un expander
    at.run()
    assert not at.exception, [e.message for e in at.exception]
    at.text_input(key="scope_projects").set_value("abc,def")
    at.button(key="scope_apply").click().run()
    assert not at.exception, [e.message for e in at.exception]
    assert ticket_scope.load_scope() == {"type": "projets", "valeur": "ABC,DEF"}
    assert any("choisie dans l'application" in c.value for c in at.caption)
    at.button(key="scope_reset").click().run()
    assert ticket_scope.load_scope() is None


def test_home_editor_rejects_invalid(env):
    at = AppTest.from_file(str(ROOT / "vues" / "00_Accueil.py"), default_timeout=60)
    at.session_state["saved_data_checked"] = True
    at.session_state["last_error"] = "réseau indisponible"
    at.run()
    at.text_input(key="scope_projects").set_value("1AB")
    at.button(key="scope_apply").click().run()
    assert ticket_scope.load_scope() is None
    assert any("invalide" in e.value for e in at.error)


def test_cards_state_remembered():
    from ui import home_dashboard
    assert home_dashboard.cards_expanded() is True
    home_dashboard.save_cards_expanded(False)
    assert home_dashboard.cards_expanded() is False
    home_dashboard.save_cards_expanded(True)
    assert home_dashboard.cards_expanded() is True


def test_signals_rendered_with_link(monkeypatch, config):
    import services.home_signals as hs
    import services.metrics as metrics
    from tests.test_improvements import _df, _issues
    monkeypatch.setattr(metrics, "load_workflow_config", lambda *a, **k: config)
    monkeypatch.setattr(JiraConfig, "from_env", classmethod(
        lambda cls: JiraConfig(url="https://jira.example", project="LIMU", token="x")))
    monkeypatch.setattr(hs, "compute_signals", lambda df, cfg: [hs._signal(hs.ALERT, "Signal de test", "vues/03_Flux.py")])
    at = AppTest.from_file(str(ROOT / "vues" / "00_Accueil.py"), default_timeout=60)
    at.session_state["tickets_df"] = _df(config)
    at.session_state["issues"] = _issues()
    at.session_state["saved_data_checked"] = True
    at.run()
    assert not at.exception, [e.message for e in at.exception]
    assert any("Signal de test" in m.value for m in at.markdown)


def test_load_summary_messages():
    from ui.data_session import load_summary as summary
    assert "aucun changement" in summary({"mode": "incrémental", "mis_a_jour": 0, "nouveaux": 0, "retires": 0, "total_s": 1.2}, 400)
    msg = summary({"mode": "incrémental", "mis_a_jour": 12, "nouveaux": 3, "retires": 1, "total_s": 2}, 415)
    assert "12 modifié(s)" in msg and "3 nouveau(x)" in msg and "1 retiré(s)" in msg
    assert "rechargés" in summary({"mode": "complet", "total_s": 90, "raison": "liste changée"}, 2000)


def test_toast_shown_once_after_load(env):
    at = AppTest.from_file(str(ROOT / "vues" / "00_Accueil.py"), default_timeout=60)
    at.session_state["saved_data_checked"] = True
    at.session_state["load_toast"] = "⚡ Données à jour : 2 modifié(s)"
    at.run()
    assert [t.value for t in at.toast] == ["⚡ Données à jour : 2 modifié(s)"]
    at.run()
    assert not at.toast
