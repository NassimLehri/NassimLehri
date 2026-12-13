"""Fuseau horaire des dates (clé timezone de workflow.yaml)."""

from datetime import datetime, timezone

import pandas as pd
import pytest

from services import jira_fields as jf
from services.metrics import build_tickets_dataframe
from services.periods import period_start
from services.workflow_config import WorkflowConfigError
from tests.conftest import make_issue


def test_dates_are_converted_to_the_configured_timezone():
    jf.set_local_timezone("Europe/Paris")
    assert jf.parse_jira_date("2026-10-31T23:30:00.000+0000") == pd.Timestamp("2026-11-01 00:30")   # heure d'hiver
    assert jf.parse_jira_date("2026-07-01T08:00:00.000Z") == pd.Timestamp("2026-07-01 10:00")       # heure d'été
    jf.set_local_timezone("UTC")
    assert jf.parse_jira_date("2026-10-31T23:30:00.000+0000") == pd.Timestamp("2026-10-31 23:30")


def test_month_of_a_ticket_closed_just_after_midnight_paris(config):
    issue = make_issue("A-1", "Story", [(1, "En cours de dev"), (2, "Approuvé")],
                       created=pd.Timestamp("2026-10-31 21:30"))   # fermé à 23:30 UTC = 00:30 à Paris
    utc = build_tickets_dataframe([issue], config)["Date fermeture"].iloc[0]
    jf.set_local_timezone("Europe/Paris")
    paris = build_tickets_dataframe([issue], config)["Date fermeture"].iloc[0]
    assert period_start(utc, "ME") == pd.Timestamp("2026-10-01")
    assert period_start(paris, "ME") == pd.Timestamp("2026-11-01")


def test_now_local_is_in_the_same_reference_as_dates():
    utc_now = datetime.now(timezone.utc).replace(tzinfo=None)
    assert abs((jf.now_local() - pd.Timestamp(utc_now)).total_seconds()) < 5
    jf.set_local_timezone("Asia/Tokyo")                      # UTC+9, sans heure d'été
    assert abs((jf.now_local() - pd.Timestamp(utc_now)).total_seconds() - 9 * 3600) < 5


def test_unknown_timezone_is_a_clear_config_error(tmp_path, monkeypatch):
    import services.workflow_config as wc
    bad = tmp_path / "workflow.yaml"
    bad.write_text("timezone: Europe/Pariss\n", encoding="utf-8")
    monkeypatch.setattr(wc, "CONFIG_PATH", bad)
    with pytest.raises(WorkflowConfigError, match="fuseau horaire"):
        wc.load_workflow_config()


def test_real_config_uses_paris_time():
    from services.metrics import load_workflow_config
    assert load_workflow_config().get("timezone") == "Europe/Paris"
    assert str(jf.local_timezone()) == "Europe/Paris"
