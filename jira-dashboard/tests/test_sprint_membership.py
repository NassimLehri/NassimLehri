"""Appartenance aux sprints reconstruite depuis l'historique du champ Sprint."""

import pandas as pd

from services import sprint as sp
from services.metrics import build_tickets_dataframe
from services.sprint_membership import membership, sprint_timeline
from tests.conftest import make_issue

SF = "customfield_10004"
S1 = {"id": 1, "name": "S1", "state": "closed", "startDate": "2026-07-01T08:00:00.000Z",
      "endDate": "2026-07-14T17:00:00.000Z", "completeDate": "2026-07-14T17:00:00.000Z"}
S2 = {"id": 2, "name": "S2", "state": "closed", "startDate": "2026-07-15T08:00:00.000Z",
      "endDate": "2026-07-28T17:00:00.000Z", "completeDate": "2026-07-28T17:00:00.000Z"}
T0 = pd.Timestamp("2026-06-25 08:00")


def _sprint_change(when, frm, to, frm_ids, to_ids):
    return {"created": pd.Timestamp(when).strftime("%Y-%m-%dT%H:%M:%S.000+0000"),
            "items": [{"field": "Sprint", "fieldId": SF, "from": frm_ids, "fromString": frm, "to": to_ids, "toString": to}]}


def _issue(key, steps, sprints, changes, sp_points):
    issue = make_issue(key, "Story", steps, created=T0, extra_fields={SF: sprints, "customfield_10006": sp_points})
    issue["changelog"]["histories"] += changes
    return issue


H = 24
ISSUES = [
    # Engagé dans S1 (ajouté avant le démarrage), terminé pendant S1.
    _issue("T-1", [(7 * H, "En cours de dev"), (12 * H, "Approuvé")], [S1],
           [_sprint_change("2026-06-30", None, "S1", None, "1")], 3.0),
    # Ajouté à S1 en cours de route, pas fini, reporté sur S2 à la clôture, fini dans S2.
    _issue("T-2", [(9 * H, "En cours de dev"), (25 * H, "Approuvé")], [S1, S2],
           [_sprint_change("2026-07-05", None, "S1", None, "1"),
            _sprint_change("2026-07-14 17:00", "S1", "S1, S2", "1", "1, 2")], 5.0),
    # Engagé dans S1, retiré pendant le sprint (retour au backlog).
    _issue("T-3", [(1 * H, "Go pour Dev")], [],
           [_sprint_change("2026-06-30", None, "S1", None, "1"), _sprint_change("2026-07-08", "S1", None, "1", None)], 8.0),
]


def _data(config):
    cfg = {**config, "sprint_field": SF, "story_points_field": "customfield_10006"}
    return build_tickets_dataframe(ISSUES, cfg), sp.build_sprint_directory(ISSUES, SF), cfg


def test_timeline_and_membership():
    tl = sprint_timeline(ISSUES[1], SF)
    assert [s for _, s in tl] == [(), ("S1",), ("S1", "S2")]
    start, end = pd.Timestamp("2026-07-01 08:00"), pd.Timestamp("2026-07-14 17:00")
    assert membership(tl, "S1", start, end) == (False, True, True)       # ajouté en cours de route
    removed = sprint_timeline(ISSUES[2], SF)
    assert membership(removed, "S1", start, end) == (True, True, False)  # retiré avant la fin


def test_renamed_sprint_is_followed_by_id():
    issue = {"fields": {SF: [{"id": 1, "name": "Sprint 1 (renommé)"}]},
             "changelog": {"histories": [_sprint_change("2026-06-30", None, "Sprint 1", None, "1")]}}
    assert sprint_timeline(issue, SF)[-1][1] == ("Sprint 1 (renommé)",)


def test_sprint_kpis_from_history(monkeypatch, config):
    monkeypatch.setattr(sp, "get_team_capacity_days", lambda name: None)
    df, directory, cfg = _data(config)
    assert set(directory["Sprint"]) == {"S1", "S2"}           # S1 recensé même si T-2 est maintenant dans S2
    k = sp.compute_sprint_kpis(df, directory, "S1", cfg)
    assert (k["sp_engage"], k["sp_ajoute"], k["sp_termine"]) == (11.0, 5.0, 3.0)   # T-1 + T-3 engagés, T-2 ajouté
    assert (k["sp_non_termine"], k["sp_retire"], k["nb_retire"]) == (5.0, 8.0, 1)   # T-2 reporté, T-3 retiré
    assert list(k["tickets_non_termines"]["Ticket"]) == ["T-2"]


def test_velocity_counts_tickets_in_sprint_at_its_end(monkeypatch, config):
    monkeypatch.setattr(sp, "get_team_capacity_days", lambda name: None)
    df, directory, cfg = _data(config)
    v = sp.compute_velocity_trend(df, directory, cfg).set_index("Sprint")
    assert v.loc["S1", "SP terminés"] == 3.0 and v.loc["S1", "SP total"] == 8.0   # T-1 et T-2 (T-3 retiré)
    assert v.loc["S2", "SP terminés"] == 5.0                                      # T-2 fini dans S2
