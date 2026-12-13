"""Qualité des historiques (services/history_quality.py, Administration > Données)."""

import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

from services.history_quality import history_issues, history_summary, short_stays_share
from services.metrics import build_tickets_dataframe
from tests.conftest import make_issue


@pytest.fixture
def cfg(config):
    return {**config, "closing_statuses": ["Fermé"], "active_statuses": ["En cours de dev", "En test"],
            "cancelled_statuses": ["Annulé"]}


def _issues():
    ok = make_issue("OK-1", "Story", [(0, "Open"), (24, "En cours de dev"), (48, "Fermé")])
    no_work = make_issue("NW-1", "Story", [(0, "Open"), (24, "Fermé")])
    cancelled = make_issue("AN-1", "Story", [(0, "Open"), (24, "Annulé")])
    reopened = make_issue("RE-1", "Story", [(0, "En cours de dev"), (24, "Fermé"), (48, "En cours de dev"),
                                             (72, "Fermé")])
    burst = make_issue("BU-1", "Story", [(0, "Open"), (24, "En cours de dev"), (24.01, "En test"),
                                          (24.02, "Livré (LIMU)"), (24.03, "Fermé")])
    prio = make_issue("PR-1", "Bug", [(0, "Open"), (24, "En cours de dev"), (72, "Fermé")])
    prio["changelog"]["histories"].append({"created": "2026-01-06T20:00:00.000+0000",
                                           "items": [{"field": "priority", "fromString": "Low", "toString": "Highest"}]})
    return [ok, no_work, cancelled, reopened, burst, prio]


def test_history_issues_detects_each_problem(cfg):
    df = build_tickets_dataframe(_issues(), cfg)
    issues = history_issues(df, cfg)
    found = {(r.Ticket, r.Problème) for r in issues.itertuples()}
    assert ("NW-1", "Fermé sans travail") in found
    assert ("RE-1", "Réouvert") in found
    assert ("BU-1", "Statuts en rafale") in found
    assert ("PR-1", "Priorité changée après le début") in found
    assert not any(t in ("OK-1", "AN-1") for t, _ in found)
    summary = history_summary(issues, len(df)).set_index("Problème")
    assert summary.loc["Réouvert", "Tickets"] == 1 and summary.loc["Dates incohérentes", "Tickets"] == 0
    share = short_stays_share(df, cfg)
    assert share["courts"] == 3 and share["part"] > 0


def test_history_issues_without_active_statuses(cfg):
    df = build_tickets_dataframe(_issues(), cfg)
    issues = history_issues(df, {**cfg, "active_statuses": []})
    assert "Fermé sans travail" not in set(issues["Problème"])
    assert history_issues(pd.DataFrame(), cfg).empty


def test_admin_data_tab_renders_quality_section(cfg):
    df = build_tickets_dataframe(_issues(), cfg)

    def app(df):
        import streamlit as st
        st.session_state["tickets_df"] = df
        from ui.admin_data import render_data_tab
        render_data_tab()

    at = AppTest.from_function(app, args=(df,), default_timeout=60)
    at.run()
    assert not at.exception, [e.message for e in at.exception]
    assert any("Qualité des historiques" in s.value for s in at.subheader)
