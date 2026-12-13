"""Robustesse : tickets Jira « sales » (champs manquants, historique absent ou incohérent, dates
invalides, statuts inconnus, story points en texte, sprints en tous formats, doublons...)
traités par le calcul principal et par CHAQUE page, avec le vrai workflow.yaml."""

from pathlib import Path

import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

import services.metrics as metrics
from tests.dirty_data import make

ROOT = Path(__file__).resolve().parent.parent
PAGES = sorted((ROOT / "vues").glob("*.py"))


@pytest.fixture(scope="module")
def real_config():
    return metrics.load_workflow_config()


@pytest.mark.parametrize("seed", range(5))
def test_build_never_crashes_and_durations_stay_sane(seed, real_config):
    df = metrics.build_tickets_dataframe(make(300, seed), real_config)
    assert len(df) == 300
    for col in [c for c in df.columns if c.endswith("(j)")]:
        values = pd.to_numeric(df[col], errors="coerce")
        assert not (values < 0).any(), col


@pytest.mark.parametrize("page", PAGES, ids=lambda p: p.stem)
def test_every_page_survives_dirty_data(page, real_config, monkeypatch):
    issues = make(200, 3)
    df = metrics.build_tickets_dataframe(issues, real_config)
    monkeypatch.setattr(metrics, "load_workflow_config", lambda *a, **k: real_config)
    at = AppTest.from_file(str(page), default_timeout=120)
    at.session_state["tickets_df"] = df
    at.session_state["issues"] = issues
    at.session_state["saved_data_checked"] = True
    at.run()
    assert not at.exception, [e.message for e in at.exception]
