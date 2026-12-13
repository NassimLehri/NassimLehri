"""Bilan du backlog : cas relevés par la revue de code de la v197 (corrigés en v198)."""

import pandas as pd

from services.backlog_balance import compute_backlog_balance

CONFIG = {"closing_statuses": ["Fermé"], "cancelled_statuses": ["Annulé"]}
NOW = pd.Timestamp("2026-08-15")


def _t(when, a, b):
    return {"timestamp": pd.Timestamp(when), "from_status": a, "to_status": b}


def _row(key, created, status, transitions, sp=None, resolution=None):
    return {"Ticket": key, "Date création": pd.Timestamp(created), "Statut": status, "_transitions": transitions,
            "Story Points": sp, "Résolution": resolution}


def _reconciles(bilan):
    for _, r in bilan.iterrows():
        moves = r["Créés"] + r["Réouverts"] - r["Livrés"] - r["Annulés"] + r.get("Ré-estimations", 0)
        assert abs(r["Stock début"] + moves - r["Stock fin"]) < 1e-9


def test_reestimation_at_the_exact_exit_time_is_counted():
    df = pd.DataFrame([_row("A", "2026-01-05", "Fermé", [_t("2026-02-10", "Open", "Fermé")], sp=3)])
    points = {"A": [{"date": pd.Timestamp("2026-02-10"), "de": 5, "vers": 3}]}
    r = compute_backlog_balance(df, CONFIG, freq="ME", now=NOW, points=points)
    assert r["bilan"]["Stock fin"].iloc[-1] == 0   # était −2
    _reconciles(r["bilan"])


def test_semesters_are_real_semesters():
    df = pd.DataFrame([_row("A", "2025-11-05", "Open", []), _row("B", "2026-03-05", "Open", []),
                       _row("C", "2026-07-20", "Open", [])])
    r = compute_backlog_balance(df, CONFIG, freq="2QE", now=NOW)
    assert list(r["bilan"]["Période"].dt.strftime("%Y-%m")) == ["2025-07", "2026-01", "2026-07"]
    assert list(r["bilan"]["Créés"]) == [1, 1, 1]


def test_everything_in_the_future_gives_an_empty_balance():
    df = pd.DataFrame([_row("A", "2027-01-05", "Open", [])])
    r = compute_backlog_balance(df, CONFIG, freq="ME", now=NOW)
    assert r["bilan"].empty and r["stock_actuel"] == 0


def test_ticket_created_in_the_future_is_not_in_the_current_stock():
    df = pd.DataFrame([_row("A", "2026-05-05", "Open", []), _row("B", "2026-06-05", "Open", []),
                       _row("C", "2026-09-01", "Open", [])])
    r = compute_backlog_balance(df, CONFIG, freq="ME", now=NOW)
    assert r["bilan"]["Stock fin"].iloc[-1] == r["stock_actuel"] == 2 and r["ecarts"].empty


def test_undated_points_change_is_ignored():
    df = pd.DataFrame([_row("A", "2026-01-05", "Open", [], sp=8)])
    points = {"A": [{"date": None, "de": 1, "vers": 5}, {"date": pd.Timestamp("2026-02-01"), "de": 5, "vers": 8}]}
    r = compute_backlog_balance(df, CONFIG, freq="ME", now=NOW, points=points)
    assert r["bilan"]["Stock fin"].iloc[-1] == 8
    _reconciles(r["bilan"])


def test_default_cancel_resolutions_like_the_committee():
    df = pd.DataFrame([_row("A", "2026-01-05", "Fermé", [_t("2026-02-10", "Open", "Fermé")], resolution="  abandoned "),
                       _row("B", "2026-01-05", "Fermé", [_t("2026-02-10", "Open", "Fermé")], resolution="Done")])
    r = compute_backlog_balance(df, CONFIG, freq="ME", now=NOW)
    feb = r["bilan"].set_index("Période").loc["2026-02-01"]
    assert (feb["Annulés"], feb["Livrés"]) == (1, 1)
