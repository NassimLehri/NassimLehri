"""Bilan du backlog : cas limites (changement d'unité, lignes incomplètes, transition datée dans le futur)."""

import pandas as pd
from streamlit.testing.v1 import AppTest

from services.backlog_balance import compute_backlog_balance

CONFIG = {"closing_statuses": ["Fermé"], "cancelled_statuses": ["Annulé"]}


def _app():
    import pandas as pd
    import streamlit as st
    from ui.backlog_balance import render_backlog_balance
    with_points = st.session_state.get("with_points", True)
    df = pd.DataFrame([
        {"Ticket": "A-1", "Date création": pd.Timestamp("2026-01-05"), "Statut": "Open",
         "Story Points": 3 if with_points else None, "_transitions": []},
        {"Ticket": "A-2", "Date création": pd.Timestamp("2026-02-05"), "Statut": "Fermé", "Story Points": None,
         "_transitions": [{"timestamp": pd.Timestamp("2026-02-10"), "from_status": "Open", "to_status": "Fermé"}]},
    ])
    render_backlog_balance(df, {"closing_statuses": ["Fermé"], "cancelled_statuses": ["Annulé"]}, "ME", "Mois", key="t")


def test_unit_switch_then_points_disappear():
    at = AppTest.from_function(_app).run()
    at.radio(key="t_unite").set_value("Story Points").run()
    assert not at.exception
    at.session_state["with_points"] = False
    at.run()
    assert not at.exception   # l'option « Story Points » disparaît : retour aux tickets, sans erreur
    assert at.radio(key="t_unite").value == "Nombre de tickets"


def test_odd_rows():
    df = pd.DataFrame([
        {"Ticket": "N", "Date création": pd.NaT, "Statut": "Open", "_transitions": None, "Story Points": "3,5"},
        {"Ticket": "F", "Date création": pd.Timestamp("2026-01-05"), "Statut": "Fermé", "Story Points": "3,5",
         "_transitions": [{"timestamp": pd.Timestamp("2027-01-01"), "from_status": "Open", "to_status": "Fermé"}]},
        {"Ticket": "S", "Date création": pd.Timestamp("2026-01-06"), "Statut": "Open", "Story Points": "abc",
         "_transitions": [{"timestamp": None, "from_status": "Open", "to_status": "Fermé"}]},
    ])
    r = compute_backlog_balance(df, CONFIG, freq="ME", now=pd.Timestamp("2026-03-01"), points={})
    assert r["bilan"]["Stock fin"].iloc[-1] == 3.5   # « 3,5 » lu ; « abc » vaut 0 ; sans date de création : ignoré
    r2 = compute_backlog_balance(df, CONFIG, freq="D", now=pd.Timestamp("2026-03-01"))
    # Écart signalé ET listé : F, livré à une date future, est encore dans le stock aujourd'hui.
    assert int(r2["bilan"]["Stock fin"].iloc[-1]) - r2["stock_actuel"] == len(r2["ecarts"]) == 1
    assert list(r2["ecarts"]["Ticket"]) == ["F"]
