"""Ligne « Données Jira du … » + « Mettre à jour » en haut de chaque page (ui/data_session.py, v195)."""

from streamlit.testing.v1 import AppTest


def _bar():
    import streamlit as st
    from ui.data_session import render_freshness_bar
    render_freshness_bar()
    st.write(f"appels={st.session_state.get('appels', 0)}")


def _state(at, hours_ago):
    import datetime as dt
    import pandas as pd
    at.session_state["tickets_df"] = pd.DataFrame({"Ticket": ["A-1", "A-2"]})
    at.session_state["last_loaded_at"] = dt.datetime.now() - dt.timedelta(hours=hours_ago)
    at.session_state["last_error"] = None


def test_nothing_without_data():
    at = AppTest.from_function(_bar).run()
    assert not at.exception and not at.caption and not at.button


def test_date_and_update_button(monkeypatch):
    import ui.data_session as ds

    def fake_load(max_results=2000, mode="auto"):
        import streamlit as st
        st.session_state["appels"] = st.session_state.get("appels", 0) + 1
        st.session_state["last_error"] = "Jira injoignable"

    monkeypatch.setattr(ds, "load_data", fake_load)
    at = AppTest.from_function(_bar)
    _state(at, 30)
    at.run()
    assert not at.exception
    caption = at.caption[0].value
    assert caption.startswith("🟠 2 tickets — données Jira du ") and "il y a 30 h" in caption
    at.button(key="freshness_update").click().run()
    assert any("appels=1" in m.value for m in at.markdown)
    # Échec : les données restent, un avertissement le dit.
    assert at.caption and "Jira injoignable" in at.warning[0].value
