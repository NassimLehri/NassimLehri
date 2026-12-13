"""Délais en jours ouvrés (clé delay_days, jours fériés non_working_days)."""

import random

import pandas as pd
import pytest

from services import business_days as bd
from services.metrics import build_tickets_dataframe
from tests.conftest import make_issue


def _brute_force(start, end, holidays=()):
    """Référence : minute par minute."""
    hol = {pd.Timestamp(h).date() for h in holidays}
    minutes = pd.date_range(start, end, freq="min", inclusive="left")
    ok = [(m.weekday() < 5 and m.date() not in hol) for m in minutes]
    return pd.Timedelta(minutes=sum(ok))


def test_friday_evening_to_monday_morning():
    bd.set_delay_days("ouvrés")
    assert bd.elapsed(pd.Timestamp("2026-11-06 17:00"), pd.Timestamp("2026-11-09 09:00")) == pd.Timedelta(hours=16)
    bd.set_delay_days("calendaires")
    assert bd.elapsed(pd.Timestamp("2026-11-06 17:00"), pd.Timestamp("2026-11-09 09:00")) == pd.Timedelta(hours=64)


def test_matches_minute_by_minute_reference():
    random.seed(7)
    holidays = ["2026-11-11", "2026-12-25"]
    bd.set_delay_days("ouvres", holidays)
    base = pd.Timestamp("2026-11-01")
    for _ in range(300):
        start = base + pd.Timedelta(minutes=random.randint(0, 60 * 24 * 60))
        end = start + pd.Timedelta(minutes=random.randint(0, 60 * 24 * 20))
        assert bd.working_timedelta(start, end) == _brute_force(start, end, holidays), (start, end)


def test_holiday_and_weekend_only_interval():
    bd.set_delay_days("ouvrés", ["2026-11-11"])
    assert bd.elapsed(pd.Timestamp("2026-11-11 08:00"), pd.Timestamp("2026-11-11 18:00")) == pd.Timedelta(0)
    assert bd.elapsed(pd.Timestamp("2026-11-07 08:00"), pd.Timestamp("2026-11-08 20:00")) == pd.Timedelta(0)


def test_invalid_values_are_rejected():
    with pytest.raises(ValueError):
        bd.set_delay_days("hebdomadaire")
    with pytest.raises(ValueError):
        bd.set_delay_days("ouvrés", ["pas une date"])


def test_ticket_durations_follow_the_mode(config):
    # Créé vendredi 6/11 à 9 h, dev le lundi 9/11 à 9 h, approuvé le mardi 10/11 à 9 h.
    issue = make_issue("A-1", "Story", [(72, "En cours de dev"), (96, "Approuvé")],
                       created=pd.Timestamp("2026-11-06 09:00"))
    cal = build_tickets_dataframe([issue], config).iloc[0]
    bd.set_delay_days("ouvrés")
    work = build_tickets_dataframe([issue], config).iloc[0]
    assert (cal["Lead Time (j)"], cal["Cycle Time (j)"]) == (4.0, 1.0)
    assert (work["Lead Time (j)"], work["Cycle Time (j)"]) == (2.0, 1.0)   # le week-end ne compte pas


def test_config_keys_are_applied_and_validated(tmp_path, monkeypatch):
    import services.workflow_config as wc
    from services.workflow_config import WorkflowConfigError
    f = tmp_path / "workflow.yaml"
    f.write_text("delay_days: ouvrés\nnon_working_days:\n  - 2026-11-11\n", encoding="utf-8")
    monkeypatch.setattr(wc, "CONFIG_PATH", f)
    wc.load_workflow_config()
    assert bd.working_days_enabled()
    f.write_text("delay_days: hebdo\n", encoding="utf-8")
    with pytest.raises(WorkflowConfigError, match="delay_days"):
        wc.load_workflow_config()
