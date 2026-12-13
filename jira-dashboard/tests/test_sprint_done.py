"""Vélocité / sprint : un ticket compte comme terminé selon son statut À LA FIN du sprint."""

from services import sprint_velocity  # fonctions de sprint déplacées ici (services/sprint.py réexporte)

import pandas as pd

from services import sprint as sp

END = pd.Timestamp("2026-07-14 17:00")
CLOSING = ["Approuvé", "Fermé"]


def _tr(*steps):
    return [{"timestamp": pd.Timestamp(ts), "from_status": a, "to_status": b} for ts, a, b in steps]


TICKETS = pd.DataFrame({
    "Ticket": ["T-1", "T-2", "T-3", "T-4"],
    "Sprint": ["S27"] * 4,
    "Statut": ["Approuvé", "Approuvé", "En cours de dev", "En cours de dev"],
    "Story Points": [3.0, 5.0, 8.0, 2.0],
    "Date création": [pd.Timestamp("2026-06-25")] * 4,
    "Date début dev retenue": [pd.Timestamp("2026-07-02"), pd.Timestamp("2026-07-03"),
                               pd.Timestamp("2026-07-04"), pd.Timestamp("2026-07-20")],
    "_transitions": [
        _tr(("2026-07-02", "Open", "En cours de dev"), ("2026-07-10", "En cours de dev", "Approuvé")),   # fini dans le sprint
        _tr(("2026-07-03", "Open", "En cours de dev"), ("2026-07-20", "En cours de dev", "Approuvé")),   # fini APRÈS la fin
        _tr(("2026-07-04", "Open", "En cours de dev"), ("2026-07-12", "En cours de dev", "Approuvé"),
            ("2026-07-25", "Approuvé", "En cours de dev")),                                              # rouvert APRÈS
        _tr(("2026-07-20", "Open", "En cours de dev")),                                                  # démarré après
    ],
})
DIRECTORY = pd.DataFrame({"Sprint": ["S27"], "État": ["closed"], "Date début": [pd.Timestamp("2026-07-01")],
                          "Date fin": [END], "Date clôture": [pd.NaT], "Objectif": [""]})


def test_status_at():
    tr = TICKETS["_transitions"][2]
    assert sp.status_at(tr, pd.Timestamp("2026-07-01"), "x") == "Open"          # avant toute transition
    assert sp.status_at(tr, END, "x") == "Approuvé"
    assert sp.status_at(tr, pd.Timestamp("2026-08-01"), "x") == "En cours de dev"
    assert sp.status_at([], END, "Fermé") == "Fermé"


def test_done_at_sprint_end_and_active_sprint():
    assert list(sp.done_at_sprint_end(TICKETS, END, CLOSING)) == [True, False, True, False]
    # Sprint pas encore fini : statut actuel.
    assert list(sp.done_at_sprint_end(TICKETS, END, CLOSING, now=pd.Timestamp("2026-07-13"))) == [True, True, False, False]


def test_velocity_counts_status_at_sprint_end(monkeypatch):
    monkeypatch.setattr(sprint_velocity, "get_team_capacity_days", lambda name: 20.0)
    v = sp.compute_velocity_trend(TICKETS, DIRECTORY, {"closing_statuses": CLOSING}).iloc[0]
    assert v["SP terminés"] == 11.0 and v["Nb tickets terminés"] == 2      # T-1 (3) + T-3 (8)
    assert v["Célérité (pts/j-dev)"] == round(11 / 20, 2)


def test_sprint_kpis_use_the_same_rule(monkeypatch):
    monkeypatch.setattr(sprint_velocity, "get_team_capacity_days", lambda name: None)
    k = sp.compute_sprint_kpis(TICKETS, DIRECTORY, "S27", {"closing_statuses": CLOSING})
    assert k["sp_termine"] == 11.0
    assert sorted(k["tickets_non_termines"]["Ticket"]) == ["T-2", "T-4"]
    assert k["nb_non_commence"] == 1                                        # T-4 démarré après la fin du sprint
