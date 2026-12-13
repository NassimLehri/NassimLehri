"""Tickets rouverts : Lead / Cycle Time jusqu'à la DERNIÈRE fermeture ; délai de correction des
anomalies à la PREMIÈRE (comme l'Excel de suivi)."""

import pandas as pd

from services.metrics import build_tickets_dataframe
from tests.conftest import T0, make_issue

H = 24


def _row(config, issue_type, steps):
    return build_tickets_dataframe([make_issue("A-1", issue_type, steps)], config).iloc[0]


def test_never_reopened_is_unchanged(config):
    r = _row(config, "Story", [(1 * H, "En cours de dev"), (5 * H, "Approuvé"), (6 * H, "Fermé")])
    assert (r["Lead Time (j)"], r["Cycle Time (j)"]) == (5.0, 4.0)        # Approuvé -> Fermé n'est pas une réouverture
    assert r["Date fermeture"] == T0 + pd.Timedelta(days=5)
    assert r["Lead Time jusqu'à clôture (j)"] == 6.0 and r["Attente de clôture (j)"] == 1.0


def test_reopened_then_closed_again_uses_last_closure(config):
    r = _row(config, "Story", [(1 * H, "En cours de dev"), (5 * H, "Approuvé"),
                               (7 * H, "En cours de dev"), (10 * H, "Approuvé")])
    assert (r["Lead Time (j)"], r["Cycle Time (j)"]) == (10.0, 9.0)
    assert r["Date fermeture"] == T0 + pd.Timedelta(days=10)


def test_reopened_and_still_open_has_no_closure(config):
    r = _row(config, "Story", [(1 * H, "En cours de dev"), (5 * H, "Approuvé"), (7 * H, "En cours de dev")])
    assert pd.isna(r["Date fermeture"]) and pd.isna(r["Lead Time (j)"])   # ticket de nouveau en cours


def test_anomaly_fix_delay_keeps_first_closure(config):
    r = _row(config, "Anomalie", [(1 * H, "Go pour Dev"), (2 * H, "En cours de dev"), (5 * H, "Approuvé"),
                                  (7 * H, "En cours de dev"), (10 * H, "Approuvé")])
    assert r["Délai de correction (j)"] == 4.0                              # prête (j1) -> 1re fermeture (j5)
    assert r["Lead Time (j)"] == 10.0                                       # dernière fermeture
