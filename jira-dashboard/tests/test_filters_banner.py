"""Bandeau des filtres actifs, réinitialisation et filtres enregistrés (services/filters.py)."""

from datetime import date

from streamlit.testing.v1 import AppTest

from services.saved_filters import delete_filter, load_saved_filters, save_filter


def _app():
    import pandas as pd
    import streamlit as st
    from services.filters import render_filters
    df = pd.DataFrame({
        "Ticket": ["A-1", "A-2", "A-3"], "Projet": ["A"] * 3, "Type": ["Story", "Anomalie", "Anomalie"],
        "Priorité": ["High", "Low", "High"], "Statut": ["Fermé"] * 3,
        "Date création": pd.to_datetime(["2026-01-05", "2026-02-10", "2026-03-15"]),
    })
    out = render_filters(df)
    st.write(f"retenus={len(out)}")


def _banner(at):
    return " ".join(i.value for i in at.info)


def test_banner_lists_active_filters_and_reset_clears_them(tmp_path, monkeypatch):
    monkeypatch.setenv("APP_DATA_DIR", str(tmp_path))
    at = AppTest.from_function(_app).run()
    assert not at.exception and not at.info
    assert any("Aucun filtre : 3 ticket(s)" in c.value for c in at.caption)
    at.multiselect(key="global_type").set_value(["Anomalie"]).run()
    at.multiselect(key="global_priorite").set_value(["High"]).run()
    assert "Type : **Anomalie**" in _banner(at) and "Priorité : **High**" in _banner(at)
    assert "1 ticket(s) sur 3" in _banner(at)
    at.button(key="filters_reset_banner").click().run()
    assert not at.info and at.multiselect(key="global_type").value == []
    assert any("retenus=3" in m.value for m in at.markdown)


def test_date_range_is_active_only_when_narrowed(tmp_path, monkeypatch):
    monkeypatch.setenv("APP_DATA_DIR", str(tmp_path))
    at = AppTest.from_function(_app).run()
    assert not at.info
    at.date_input(key="global_dates").set_value((date(2026, 2, 1), date(2026, 3, 31))).run()
    assert "Période (création) : **01/02/2026 → 31/03/2026**" in _banner(at)
    # Période large puis filtre Type plus étroit : la période n'écarte rien, elle n'est pas « active ».
    at.date_input(key="global_dates").set_value((date(2025, 1, 1), date(2026, 12, 31))).run()
    at.multiselect(key="global_type").set_value(["Anomalie"]).run()
    assert "Période" not in _banner(at) and "Type : **Anomalie**" in _banner(at)


def test_saved_filters_roundtrip_and_apply(tmp_path, monkeypatch):
    monkeypatch.setenv("APP_DATA_DIR", str(tmp_path))
    path = tmp_path / "f.json"
    save_filter("Urgent", {"global_priorite": ["High"], "global_dates": [date(2026, 1, 1), date(2026, 2, 28)]}, path)
    assert load_saved_filters(path) == {"Urgent": {"global_priorite": ["High"],
                                                   "global_dates": [date(2026, 1, 1), date(2026, 2, 28)]}}
    delete_filter("Urgent", path)
    assert load_saved_filters(path) == {}

    at = AppTest.from_function(_app).run()
    at.multiselect(key="global_type").set_value(["Anomalie"]).run()
    at.text_input(key="saved_filter_name").set_value("Anomalies").run()
    at.button(key="saved_filter_save").click().run()
    assert "Anomalies" in load_saved_filters()
    at.button(key="filters_reset_banner").click().run()
    assert at.multiselect(key="global_type").value == []
    at.button(key="saved_filter_apply").click().run()
    assert at.multiselect(key="global_type").value == ["Anomalie"] and not at.exception
    assert not at.warning
