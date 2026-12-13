"""Liens vers un onglet précis (services/tab_links.py) : paramètre d'URL « onglet »."""

import ast
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from services import tab_links
from services.home_kpis import CARD_TABS

ROOT = Path(__file__).resolve().parent.parent


def _tabs_in_page(page: str):
    """{clé des st.tabs: libellés} lus dans le code de la page (les libellés liés doivent exister)."""
    tree = ast.parse((ROOT / page).read_text(encoding="utf-8"))
    out = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and getattr(node.func, "attr", "") == "tabs":
            key = next((k.value.value for k in node.keywords if k.arg == "key"), None)
            if key and isinstance(node.args[0], ast.List):
                out[key] = [e.value for e in node.args[0].elts]
    return out


@pytest.mark.parametrize("page", sorted(tab_links.TABS))
def test_every_linked_tab_exists_in_its_page(page):
    tabs = _tabs_in_page(page)
    for slug, steps in tab_links.TABS[page].items():
        for key, label in steps:
            assert label in tabs.get(key, []), (page, slug, key, label)


def test_link_params_and_cards():
    assert tab_links.link_params("vues/03_Flux.py", "vsm") == {"onglet": "vsm"}
    assert tab_links.link_params("vues/03_Flux.py", "inconnu") is None
    assert tab_links.link_params("vues/02_Sprint.py", "vsm") is None
    pages = {"delai_correction": "vues/06_Tests_Xray.py", "cycle_time": "vues/03_Flux.py",
             "efficacite_flux": "vues/03_Flux.py", "anomalies_ouvertes": "vues/06_Tests_Xray.py"}
    for card, slug in CARD_TABS.items():
        assert tab_links.tab_label(pages[card], slug), card


def test_signals_point_to_existing_tabs(config):
    import inspect
    from services import home_signals
    src = inspect.getsource(home_signals)
    for page, slug in (("vues/03_Flux.py", "vsm"), ("vues/06_Tests_Xray.py", "anomalies"),
                       ("vues/03_Flux.py", "cfd"), ("vues/03_Flux.py", "aging")):
        assert f'"{page}", "{slug}"' in src and tab_links.tab_label(page, slug)


def test_requested_tab_opened_then_param_removed(monkeypatch, config):
    import services.metrics as metrics
    from tests.test_improvements import _df, _issues
    monkeypatch.setattr(metrics, "load_workflow_config", lambda *a, **k: config)
    at = AppTest.from_file(str(ROOT / "vues" / "06_Tests_Xray.py"), default_timeout=60)
    at.session_state["tickets_df"] = _df(config)
    at.session_state["issues"] = _issues()
    at.query_params["onglet"] = "xray"
    at.run()
    assert not at.exception, [e.message for e in at.exception]
    assert at.session_state["xray_onglet"] == "📦 Xray"
    assert "onglet" not in dict(at.query_params)
