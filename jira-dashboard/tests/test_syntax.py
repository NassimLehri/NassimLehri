"""Chaque fichier Python du projet se compile. Une erreur de syntaxe dans une page n'est PAS remontée
comme une exception par l'outil de test de Streamlit (AppTest) : le test de fumée des pages ne la voit
pas (cas réel v152 -> v165 : page Sprint cassée par un import inséré au milieu d'un autre)."""

import py_compile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
FILES = sorted(p for d in ("vues", "ui", "services") for p in (ROOT / d).glob("*.py")) + [ROOT / "app.py"]


@pytest.mark.parametrize("path", FILES, ids=lambda p: f"{p.parent.name}/{p.name}")
def test_file_compiles(path):
    py_compile.compile(str(path), doraise=True)
