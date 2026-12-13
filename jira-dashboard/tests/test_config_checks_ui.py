"""Les incohérences de workflow.yaml sont visibles : barre latérale (app.py) et page Administration."""

from pathlib import Path

from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parent.parent
BAD = {
    "deployment_statuses": ["Fermé", "Livré (LIMU)"],
    "test_start_status": {"Anomalie": ["Livré (LIMU)"]},
    "closing_statuses": ["Fermé"],
    "active_statuses": ["Fermé"],
    "issue_types": {"anomaly": ["Anomalie"]},
}


def _patch(monkeypatch, cfg):
    import services.metrics as metrics
    monkeypatch.setattr(metrics, "load_workflow_config", lambda *a, **k: cfg)


def test_administration_lists_findings(monkeypatch):
    _patch(monkeypatch, BAD)
    at = AppTest.from_file(str(ROOT / "vues" / "10_Administration.py"), default_timeout=60).run()
    assert not at.exception
    assert any("2 erreur(s)" in w.value for w in at.warning)
    table = at.dataframe[0].value
    assert set(table["Clé"]) == {"deployment_statuses", "closing_statuses"}


def test_administration_clean_config(monkeypatch):
    _patch(monkeypatch, {"defect_link_labels": ["tested by"], "test_link_labels": ["tests"]})
    at = AppTest.from_file(str(ROOT / "vues" / "10_Administration.py"), default_timeout=60).run()
    assert not at.exception
    assert any("Aucune incohérence" in s.value for s in at.success)


def test_sidebar_counter(monkeypatch):
    _patch(monkeypatch, BAD)
    at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=60).run()
    assert not at.exception, [e.message for e in at.exception]
    assert any("2 erreur(s), 0 point(s) d'attention" in w.value for w in at.sidebar.warning)
