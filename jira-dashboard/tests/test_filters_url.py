"""Filtres dans l'adresse de la page (v195, services/filters.py) : lien partagé = même vue."""

from datetime import date

from streamlit.testing.v1 import AppTest

from services.filters import filters_from_url_params, url_params_from_filters
from tests.test_filters_banner import _app, _banner


def test_params_roundtrip():
    state = {"global_type": ["Anomalie"], "global_priorite": ["High", "Low"], "global_exclude_types": False}
    params = url_params_from_filters(state, (date(2026, 2, 1), date(2026, 3, 31)))
    assert params == {"type": ["Anomalie"], "priorite": ["High", "Low"], "du": ["2026-02-01"],
                      "au": ["2026-03-31"], "types_exclus": ["inclus"]}
    back = filters_from_url_params(params)
    assert back["global_type"] == ["Anomalie"] and back["global_priorite"] == ["High", "Low"]
    assert back["global_dates"] == (date(2026, 2, 1), date(2026, 3, 31))
    assert back["global_exclude_types"] is False
    # Dates illisibles ignorées, dates inversées remises dans l'ordre ; pas de période par défaut dans l'adresse.
    assert "global_dates" not in filters_from_url_params({"du": ["n'importe quoi"], "au": ["2026-01-01"]})
    assert filters_from_url_params({"du": ["2026-03-01"], "au": ["2026-01-01"]})["global_dates"][0] == date(2026, 1, 1)
    assert url_params_from_filters({"global_dates": (date(2026, 1, 1), date(2026, 2, 1))}) == {}


def test_shared_link_opens_the_same_filters(tmp_path, monkeypatch):
    monkeypatch.setenv("APP_DATA_DIR", str(tmp_path))
    at = AppTest.from_function(_app)
    at.query_params.update({"type": "Anomalie", "priorite": "High", "inconnu": "x"})
    at.run()
    assert not at.exception
    assert at.multiselect(key="global_type").value == ["Anomalie"]
    assert "Type : **Anomalie**" in _banner(at) and "1 ticket(s) sur 3" in _banner(at)
    # Valeur absente des données : ignorée sans erreur.
    at2 = AppTest.from_function(_app)
    at2.query_params.update({"type": "Inexistant", "du": "2026-02-01", "au": "2026-03-31"})
    at2.run()
    assert not at2.exception and at2.multiselect(key="global_type").value == []
    assert "Période (création) : **01/02/2026 → 31/03/2026**" in _banner(at2)


def test_address_follows_the_sidebar(tmp_path, monkeypatch):
    monkeypatch.setenv("APP_DATA_DIR", str(tmp_path))
    at = AppTest.from_function(_app)
    at.query_params.update({"type": "Anomalie", "onglet": "vsm"})
    at.run()
    # Choix fait ensuite dans la barre latérale : il n'est pas écrasé par l'ancienne adresse, qui le suit.
    at.multiselect(key="global_type").set_value(["Story"]).run()
    assert at.multiselect(key="global_type").value == ["Story"]
    assert at.query_params.get("type") in (["Story"], "Story")
    assert at.query_params.get("onglet") in (["vsm"], "vsm")   # autres paramètres conservés
    at.button(key="filters_reset_banner").click().run()
    assert "type" not in at.query_params
