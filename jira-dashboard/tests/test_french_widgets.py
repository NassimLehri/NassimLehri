"""Listes en français : « Choisir… » / « Aucune valeur disponible » au lieu des textes anglais de Streamlit."""

from streamlit.testing.v1 import AppTest


def _app():
    from ui import french_widgets
    import streamlit as st
    french_widgets.install()
    french_widgets.install()                       # idempotent
    st.multiselect("Avec options", ["a", "b"], key="m1")
    st.multiselect("Sans option", [], key="m2")
    st.sidebar.multiselect("Barre latérale", ["x"], key="m3")
    c1, _ = st.columns(2)
    c1.selectbox("Colonne", ["x"], index=None, key="s1")
    st.multiselect("Texte de la page", ["a"], placeholder="Tous", key="m4")


def test_french_placeholders():
    at = AppTest.from_function(_app).run()
    assert not at.exception
    ph = {w.key: w.placeholder for w in list(at.multiselect) + list(at.selectbox)}
    assert ph == {"m1": "Choisir…", "m2": "Aucune valeur disponible", "m3": "Choisir…", "s1": "Choisir…", "m4": "Tous"}


def test_fmt_days_never_shows_nan():
    import math
    import pandas as pd
    from services.formatting import fmt_days
    assert fmt_days(float("nan")) == fmt_days(None) == fmt_days(pd.NaT) == "—"
    assert fmt_days(0.0) == "0.0 j" and fmt_days(6.14) == "6.1 j" and not math.isnan(0.0)


def test_tickets_table_blank_cells_and_jira_links():
    import pandas as pd
    from ui.date_columns import blank_missing_text, jira_link_config
    df = pd.DataFrame({"Ticket": ["LIVE-1"], "Epic": [None], "Story Points": [float("nan")]})
    out = blank_missing_text(df)
    assert out.loc[0, "Epic"] == "" and pd.isna(out.loc[0, "Story Points"])
    linked, cfg = jira_link_config(out, "https://jira.example/")
    assert linked.loc[0, "Ticket"] == "https://jira.example/browse/LIVE-1" and "Ticket" in cfg
    assert jira_link_config(out, "")[1] == {}
