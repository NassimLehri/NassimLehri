"""
services/navigation.py
======================
Menu de l'application, regroupé par usage, et pages masquables depuis workflow.yaml.

    hidden_pages: [Maturité, Programme]     # titres du menu (casse et accents ignorés)

Accueil, Guide des indicateurs et Administration ne peuvent pas être masqués : sans eux, on ne
pourrait plus charger les données, comprendre les indicateurs ni corriger la configuration.
"""

from __future__ import annotations

import unicodedata
from dataclasses import dataclass
from typing import Any, Dict, Iterable, List, Set, Tuple


@dataclass(frozen=True)
class PageDef:
    path: str
    title: str
    icon: str
    hideable: bool = True
    default: bool = False


SECTIONS: Tuple[Tuple[str, Tuple[PageDef, ...]], ...] = (
    ("Suivi", (
        PageDef("vues/00_Accueil.py", "Accueil", "🏠", hideable=False, default=True),
        PageDef("vues/17_Comite_mensuel.py", "Comité mensuel", "🗓️"),
        PageDef("vues/01_Dashboard.py", "Dashboard", "📊"),
        PageDef("vues/02_Sprint.py", "Sprint", "🏃"),
        PageDef("vues/12_Versions.py", "Versions (releases)", "📦"),
        PageDef("vues/14_Roadmap.py", "Roadmap", "🛣️"),
    )),
    ("Qualité", (
        PageDef("vues/06_Tests_Xray.py", "Tests / Xray", "🧪"),
        PageDef("vues/05_DORA.py", "DORA", "🚀"),
    )),
    ("Analyse", (
        PageDef("vues/03_Flux.py", "Flux", "🌊"),
        PageDef("vues/04_Previsions.py", "Prévisions", "🔮"),
        PageDef("vues/07_Tickets.py", "Tickets", "🗂️"),
        PageDef("vues/11_Epics.py", "Epics", "🧩"),
        PageDef("vues/13_Dependances.py", "Dépendances & Risques", "🔗"),
        PageDef("vues/15_Requetes_Personnalisees.py", "Requêtes personnalisées", "🔎"),
    )),
    ("Équipe", (
        PageDef("vues/08_Programme.py", "Programme", "🌐"),
        PageDef("vues/09_Maturite.py", "Maturité", "🕸️"),
    )),
    ("Aide & réglages", (
        PageDef("vues/16_Guide_Indicateurs.py", "Guide des indicateurs", "📖", hideable=False),
        PageDef("vues/10_Administration.py", "Administration", "⚙️", hideable=False),
    )),
)


def _norm(text: Any) -> str:
    text = unicodedata.normalize("NFKD", str(text)).encode("ascii", "ignore").decode()
    return " ".join(text.casefold().split())


def all_pages() -> List[PageDef]:
    return [page for _, pages in SECTIONS for page in pages]


def hidden_titles(config: Dict[str, Any]) -> Set[str]:
    """Titres normalisés listés dans hidden_pages (liste, ou texte seul)."""
    value = (config or {}).get("hidden_pages") or []
    if isinstance(value, str):
        value = [value]
    return {_norm(v) for v in value if str(v).strip()}


def visible_sections(config: Dict[str, Any]) -> Dict[str, List[PageDef]]:
    """{section: [pages visibles]} ; une section dont toutes les pages sont masquées disparaît."""
    hidden = hidden_titles(config)
    out: Dict[str, List[PageDef]] = {}
    for section, pages in SECTIONS:
        kept = [p for p in pages if not (p.hideable and _norm(p.title) in hidden)]
        if kept:
            out[section] = kept
    return out


def unknown_or_protected(config: Dict[str, Any]) -> Tuple[List[str], List[str]]:
    """(titres inconnus, pages qui ne peuvent pas être masquées) cités dans hidden_pages."""
    by_title = {_norm(p.title): p for p in all_pages()}
    value = (config or {}).get("hidden_pages") or []
    value = [value] if isinstance(value, str) else list(value)
    unknown = [str(v) for v in value if _norm(v) not in by_title]
    protected = [by_title[_norm(v)].title for v in value if _norm(v) in by_title and not by_title[_norm(v)].hideable]
    return unknown, protected


def hideable_titles() -> Iterable[str]:
    return [p.title for p in all_pages() if p.hideable]
