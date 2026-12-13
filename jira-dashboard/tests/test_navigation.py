"""Menu regroupé et pages masquables (hidden_pages)."""

from pathlib import Path

from services.config_checks import ATTENTION, check_workflow_config
from services.navigation import SECTIONS, all_pages, visible_sections

ROOT = Path(__file__).resolve().parents[1]


def test_every_page_file_is_in_the_menu_once():
    paths = [p.path for p in all_pages()]
    assert len(paths) == len(set(paths))
    assert set(paths) == {f"vues/{f.name}" for f in (ROOT / "vues").glob("*.py")}
    assert [p.title for p in all_pages() if p.default] == ["Accueil"]


def test_hidden_pages_ignore_case_and_accents_and_keep_protected_pages():
    sections = visible_sections({"hidden_pages": ["maturite", "PROGRAMME", "Administration", "dora"]})
    titles = [p.title for pages in sections.values() for p in pages]
    assert "Maturité" not in titles and "DORA" not in titles
    assert "Équipe" not in sections                              # section vide : disparaît
    assert {"Accueil", "Administration", "Guide des indicateurs"} <= set(titles)
    assert len(titles) == len(all_pages()) - 3


def test_no_hidden_pages_shows_everything():
    assert visible_sections({}) == {s: list(p) for s, p in SECTIONS}
    assert visible_sections({"hidden_pages": None}) == visible_sections({})


def test_config_check_flags_unknown_and_protected_titles():
    findings = [f for f in check_workflow_config({"hidden_pages": ["Maturite", "Matruité", "Accueil"]})
                if f.cle == "hidden_pages"]
    assert [f.niveau for f in findings] == [ATTENTION, ATTENTION]
    assert "Matruité" in findings[0].probleme and "Accueil" in findings[1].probleme


def test_no_pages_directory():
    # Un dossier pages/ remet Streamlit dans son ancien mode « menu automatique » : un lien direct
    # vers une page l'exécute alors seule, sans app.py (ni données rouvertes, ni menu regroupé).
    assert not (ROOT / "pages").exists()
    assert "vues/03_Flux.py" in {p.path for pages in visible_sections({}).values() for p in pages}
