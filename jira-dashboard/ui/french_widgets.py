"""
ui/french_widgets.py
====================
Textes par défaut des listes en français. Streamlit affiche « Choose options » / « Choose an option »
et « No options to select » quand aucun `placeholder` n'est donné : on fournit un texte français à
TOUTES les listes de l'application (st.multiselect, st.selectbox, et leurs variantes dans les colonnes,
onglets et barre latérale), sauf si la page en donne déjà un.
"""

from __future__ import annotations

import functools

from streamlit.delta_generator import DeltaGenerator

CHOOSE_MANY, CHOOSE_ONE, NOTHING = "Choisir…", "Choisir…", "Aucune valeur disponible"


def _has_options(args, kwargs) -> bool:
    options = kwargs.get("options", args[1] if len(args) > 1 else None)
    try:
        return options is not None and len(list(options)) > 0
    except TypeError:
        return True


def _wrap(method, choose: str):
    if getattr(method, "_fr_placeholder", False):
        return method

    @functools.wraps(method)
    def wrapper(self, *args, **kwargs):
        if kwargs.get("placeholder") is None:
            kwargs["placeholder"] = choose if _has_options(args, kwargs) else NOTHING
        return method(self, *args, **kwargs)

    wrapper._fr_placeholder = True
    return wrapper


def install() -> None:
    """À appeler une fois au démarrage (app.py) ; sans effet si déjà installé."""
    import streamlit as st

    DeltaGenerator.multiselect = _wrap(DeltaGenerator.multiselect, CHOOSE_MANY)
    DeltaGenerator.selectbox = _wrap(DeltaGenerator.selectbox, CHOOSE_ONE)
    # st.multiselect / st.selectbox sont des méthodes déjà liées à la zone principale : à relier aussi.
    main = st.multiselect.__self__
    st.multiselect = DeltaGenerator.multiselect.__get__(main)
    st.selectbox = DeltaGenerator.selectbox.__get__(main)
