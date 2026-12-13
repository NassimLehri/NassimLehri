"""« Depuis la priorité » = le plus court des deux délais (depuis « prête », depuis le dernier passage
en priorité urgente avant la fin)."""

import pandas as pd
import pytest

from services.metrics import build_tickets_dataframe
from tests.conftest import T0, make_issue

H = 24


def _anomaly(urgent_at_day=None, steps=None):
    steps = steps or [(1 * H, "Go pour Dev"), (2 * H, "En cours de dev"), (10 * H, "Approuvé")]
    issue = make_issue("LIMU-1", "Anomalie", steps, extra_fields={"priority": {"name": "High"}})
    if urgent_at_day is not None:
        when = (T0 + pd.Timedelta(days=urgent_at_day)).strftime("%Y-%m-%dT%H:%M:%S.000+0000")
        issue["changelog"]["histories"].append(
            {"created": when, "items": [{"field": "priority", "fromString": "Low", "toString": "High"}]})
    return issue


def _row(config, issue):
    cfg = {**config, "anomaly_delivery_status": {"LIMU": ["Livraison"]}}
    return build_tickets_dataframe([issue], cfg).iloc[0]


@pytest.mark.parametrize("urgent_day, expected", [
    (None, 9.0),   # jamais passée en priorité urgente : identique à « prête »
    (0, 9.0),      # priorité posée AVANT « prête » (j1) : on part de « prête »
    (4, 6.0),      # posée APRÈS « prête » : on part du passage en priorité (le plus court)
    (12, 9.0),     # posée APRÈS la fermeture (j10) : ignorée (avant : anomalie exclue de la mesure)
])
def test_priority_delay_is_the_shorter_of_the_two(config, urgent_day, expected):
    r = _row(config, _anomaly(urgent_day))
    assert r["Délai de correction (j)"] == 9.0
    assert r["Délai depuis la priorité (j)"] == expected


def test_delivery_measure_uses_passages_before_delivery(config):
    steps = [(1 * H, "Go pour Dev"), (2 * H, "En cours de dev"), (8 * H, "Livraison"), (10 * H, "Approuvé")]
    r = _row(config, _anomaly(urgent_at_day=9, steps=steps))        # urgente entre livraison (j8) et fin (j10)
    assert r["Délai depuis la priorité (j)"] == 1.0                  # vers « terminée » : depuis le passage (j9)
    assert r["Délai depuis la priorité → livraison (j)"] == 7.0      # vers livraison : passage postérieur ignoré
    assert r["Délai prête → livraison (j)"] == 7.0
