"""
services/tab_links.py
=====================
Liens vers un ONGLET précis d'une page (v193) : l'Accueil (signaux, cartes) ouvre par exemple Flux sur
l'onglet VSM, ou Tests / Xray sur « Détail anomalies ». Le lien porte le paramètre d'URL « onglet » ; la
page appelle open_requested_tab() AVANT de créer ses onglets (avec une clé) : l'onglet demandé (et sa
famille pour les onglets à deux niveaux) est sélectionné, puis le paramètre est retiré de l'URL pour que
les clics suivants ne soient pas écrasés.
"""

from __future__ import annotations

from typing import Dict, List, Optional, Tuple

PARAM = "onglet"

# page -> onglet -> [(clé des st.tabs, libellé à sélectionner), ...] (famille d'abord)
TABS: Dict[str, Dict[str, List[Tuple[str, str]]]] = {
    "vues/03_Flux.py": {
        **{slug: [("flux_famille", "🧭 Vue d'ensemble"), ("flux_ensemble", label)] for slug, label in (
            ("vsm", "🗺️ VSM"), ("efficacite", "⚡ Efficacité de flux"), ("debit", "📦 Débit"),
            ("cfd", "📊 CFD & WIP"))},
        **{slug: [("flux_famille", "🎯 Prévisibilité"), ("flux_previsibilite", label)] for slug, label in (
            ("previsibilite", "🎯 Prévisibilité"), ("controle", "📈 Carte de contrôle"),
            ("distribution", "🧭 Flow Distribution"))},
        **{slug: [("flux_famille", "🩺 Diagnostic"), ("flux_diagnostic", label)] for slug, label in (
            ("aging", "⏳ Aging WIP"), ("goulot", "🔍 Goulot d'étranglement"), ("cos", "🚦 Classe de Service"),
            ("phases", "🧩 Phases du flux"), ("travail", "⚖️ Travail vs attente"))},
    },
    "vues/06_Tests_Xray.py": {slug: [("xray_onglet", label)] for slug, label in (
        ("liees", "🔗 Anomalies liées"), ("anomalies", "📋 Détail anomalies"),
        ("couverture", "🎯 Couverture de test"), ("xray", "📦 Xray"))},
    "vues/10_Administration.py": {slug: [("admin_onglet", label)] for slug, label in (
        ("assistant", "🧭 Assistant"), ("configuration", "⚙️ Configuration"),
        ("donnees", "🔎 Vérifier les données"), ("connexion", "🔌 Connexion & performance"),
        ("utilisation", "📈 Utilisation"))},
    "vues/14_Roadmap.py": {slug: [("roadmap_onglet", label)] for slug, label in (
        ("frise", "🛣️ Frise"), ("trimestre", "📅 Par trimestre"), ("detail", "🗂️ Détail"))},
}


def tab_label(page: str, slug: Optional[str]) -> Optional[str]:
    """Libellé (dernier niveau) de l'onglet `slug` de `page`, None s'il n'existe pas."""
    steps = TABS.get(page, {}).get(slug or "")
    return steps[-1][1] if steps else None


def open_requested_tab(page: str) -> Optional[str]:
    """Sélectionne l'onglet demandé par le paramètre d'URL (s'il est connu de `page`) et retire le
    paramètre ; renvoie le nom court de l'onglet ouvert, sinon None. Sans effet hors Streamlit."""
    import streamlit as st
    try:
        slug = st.query_params.get(PARAM)
    except Exception:
        return None
    if not slug:
        return None
    try:
        del st.query_params[PARAM]
    except Exception:
        pass
    steps = TABS.get(page, {}).get(str(slug).strip().lower())
    if not steps:
        return None
    for key, label in steps:
        st.session_state[key] = label
    return str(slug)


def link_params(page: str, slug: Optional[str]) -> Optional[Dict[str, str]]:
    """Paramètres d'URL de st.page_link pour ouvrir `page` sur l'onglet `slug` (None si inconnu)."""
    return {PARAM: slug} if slug and tab_label(page, slug) else None
