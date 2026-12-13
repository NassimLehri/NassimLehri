"""Le filtre priorité/environnement de la page Tests Xray cohabite avec les filtres de la barre latérale."""

from pathlib import Path

from streamlit.testing.v1 import AppTest

from services.metrics import build_tickets_dataframe
from tests.conftest import make_issue

H = 24
PAGE = str(Path(__file__).resolve().parent.parent / "vues" / "06_Tests_Xray.py")


def _issues():
    out = []
    for i, (prio, env) in enumerate([("Highest", "Production"), ("High", "Recette"), ("Low", "Production"), ("Medium", "Recette")] * 3):
        out.append(make_issue(f"LIMU-{i + 1}", "Anomalie", [(1 * H, "Go pour Dev"), (3 * H, "En cours de dev"), (9 * H, "Approuvé")],
                              extra_fields={"priority": {"name": prio}, "customfield_20001": [{"value": env}]}))
    return out


def _run(config):
    issues = _issues()
    at = AppTest.from_file(PAGE, default_timeout=60)
    at.session_state["tickets_df"] = build_tickets_dataframe(issues, config)
    at.session_state["issues"] = issues
    at.run()
    return at


def _ms(at, key):
    return [x for x in at.multiselect if x.key == key][0]


def test_sidebar_and_page_filters_do_not_conflict(config, monkeypatch):
    import services.metrics as metrics
    monkeypatch.setattr(metrics, "load_workflow_config", lambda *a, **k: config)
    at = _run(config)
    assert not at.exception
    _ms(at, "anos_filter_prio").set_value(["Highest", "High"]).run()
    assert not at.exception
    _ms(at, "global_priorite").set_value(["Low"]).run()          # la barre de gauche resserre APRÈS un choix ici
    assert not at.exception
    assert _ms(at, "anos_filter_prio").options == ["Low"]
    _ms(at, "global_priorite").set_value([]).run()
    _ms(at, "anos_filter_env").set_value(["Recette"]).run()
    assert not at.exception
