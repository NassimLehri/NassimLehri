"""
ui/home_dashboard.py
====================
Accueil : signaux « À regarder » (services/home_signals.py, avec un lien vers la page où creuser), puis « L'essentiel des 30 derniers jours »
(repliable ; replié ou ouvert est mémorisé) — une carte par chiffre clé (services/home_kpis.py, choix par home_cards), avec sa variation vs les
30 jours précédents et un lien vers la page qui le détaille.
"""

from __future__ import annotations

from typing import Any, Dict, List

import streamlit as st

from services.formatting import is_missing
from services.home_kpis import compute_home_cards
from services.navigation import visible_sections


def _value(card: Dict[str, Any]) -> str:
    if is_missing(card["valeur"]):
        return "—"
    v = card["valeur"]
    if card["unite"] == "j":   # durées : toujours une décimale, comme le reste de l'application
        return f"{float(v):.1f} j"
    text = f"{v:.1f}" if isinstance(v, float) and not float(v).is_integer() else f"{int(v)}"
    return f"{text} {card['unite']}".strip()


def _delta(card: Dict[str, Any]):
    d = card["delta"]
    if is_missing(d):
        return None
    if card["unite"] == "j":
        return f"{float(d):+.1f} j vs 30 j préc."
    text = f"{d:+.1f}" if isinstance(d, float) and not float(d).is_integer() else f"{int(d):+d}"
    return f"{text} {card['unite']} vs 30 j préc.".replace("  ", " ")


def render_home_dashboard(df, config: Dict[str, Any], issues: List[dict]) -> None:
    """Signaux « À regarder » d'abord (ce qui demande une action), puis les chiffres clés, repliables."""
    visible = {p.path: p for pages in visible_sections(config).values() for p in pages}
    _render_signals(df, config, visible)
    cards = compute_home_cards(df, config, issues)
    if not cards:
        return
    with st.expander("📌 L'essentiel des 30 derniers jours", expanded=cards_expanded(), key="home_cards_open",
                     on_change=_remember_cards_state):
        st.caption("Sur la sélection (filtres de la barre latérale, filtres enregistrés compris), 30 derniers jours "
                   "vs 30 précédents. Flèche verte = amélioration. Cartes affichées : clé home_cards de "
                   "workflow.yaml (toutes par défaut) ; une carte sans ticket concerné n'apparaît pas.")
        columns = st.columns(max(len(cards), 3))   # une carte seule ne s'étire pas sur toute la largeur
        for col, card in zip(columns, cards):
            with col.container(border=True):
                color = "normal" if card["plus_est_mieux"] else "inverse"
                if not is_missing(card["delta"]) and float(card["delta"]) == 0:
                    color = "off"   # pas de variation : flèche grise, ni rouge ni verte
                st.metric(card["titre"], _value(card), delta=_delta(card), delta_color=color, help=card["aide"])
                st.caption(card["detail"])
                page = visible.get(card["page"])
                if page is not None:   # page masquée par hidden_pages : pas de lien
                    try:
                        _link(page, card.get("onglet"))
                    except Exception:  # page lancée seule (hors menu, ex. tests) : lien impossible
                        st.caption(f"➡️ Page {page.title}")


def _link(page, tab=None) -> None:
    """Lien « Voir <page> », ouvert sur l'onglet `tab` s'il existe (« Voir Flux › VSM »)."""
    from services.tab_links import link_params, tab_label
    params = link_params(page.path, tab)
    label = f"Voir {page.title}"
    if params:
        label += " › " + tab_label(page.path, tab).split(" ", 1)[-1]
    st.page_link(page.path, label=label, icon="➡️", query_params=params)


def _render_signals(df, config: Dict[str, Any], visible) -> None:
    from services.home_signals import ALERT, compute_signals
    signals = compute_signals(df, config)
    if not signals:
        return
    with st.container(border=True):
        st.markdown("**🔔 À regarder**")
        for s in signals:
            page = visible.get(s["page"])
            icon = "🔴" if s["niveau"] == ALERT else "🔵"
            if page is None:   # page masquée : texte seul
                st.markdown(f"{icon} {s['texte']}")
                continue
            text, link = st.columns([5, 1], vertical_alignment="center")
            text.markdown(f"{icon} {s['texte']}")
            with link:
                try:
                    _link(page, s.get("onglet"))
                except Exception:   # page lancée seule (tests) : lien impossible
                    st.caption(f"➡️ {page.title}")


# --- Bloc « L'essentiel » replié ou ouvert : mémorisé d'une visite à l'autre (home_prefs.json). ---
PREFS_FILE = "home_prefs.json"


def _prefs_path():
    from services.paths import history_path
    return history_path(PREFS_FILE)


def cards_expanded() -> bool:
    import json
    try:
        path = _prefs_path()
        if path.exists():
            return bool(json.loads(path.read_text(encoding="utf-8")).get("cartes_ouvertes", True))
    except Exception:
        pass
    return True


def save_cards_expanded(opened: bool) -> None:
    import json
    from services.errors import report
    try:
        path = _prefs_path()
        data = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
        data["cartes_ouvertes"] = bool(opened)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    except Exception as exc:
        report("Accueil : mémorisation du bloc des chiffres clés", exc)


def _remember_cards_state() -> None:
    save_cards_expanded(bool(st.session_state.get("home_cards_open", True)))
