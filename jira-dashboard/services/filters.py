"""
services/filters.py
====================
Composants de filtre réutilisables sur toutes les pages : Projet, Équipe,
Type, Sprint, Version, Composant, Assigné, Priorité, Statut, Date début,
Date fin.

Filtres EN CASCADE : chaque filtre ne propose que les valeurs encore
présentes compte tenu des filtres précédents déjà sélectionnés dans cet
ordre (ex: si Type=Story est choisi, Statut ne montre ensuite que les
statuts réellement utilisés par les tickets Story, pas tous les statuts de
tous les types). L'ordre des filtres détermine le sens de la cascade —
Projet puis Équipe en tout premier (deux dimensions indépendantes dès que
team_field est configuré : Projet = projet Jira réel, Équipe = équipe au
sein de ce projet, ex: par Composant — voir services/metrics.py), puis
Type car c'est la dimension la plus structurante ensuite (les workflows
diffèrent fortement d'un type de ticket à l'autre).

Filtres MULTI-VALUÉS (Équipe, Composant, Version) : un ticket peut porter
PLUSIEURS valeurs à la fois (ex: 2 équipes participantes, 2 composants).
Ces colonnes stockent alors une chaîne jointe par ", " (ex: "Backend,
Frontend" — convention services/metrics.py). Un filtre "classique" (égalité
exacte sur la chaîne entière) échouerait à la fois à proposer "Backend"
comme option isolée ET à faire correspondre un ticket "Backend, Frontend"
si on sélectionne juste "Backend". _cascading_multiselect_multivalue()
gère ça : options ET filtrage se font sur les valeurs individuelles
décomposées (services.metrics.split_multivalue), pas sur la chaîne brute.
"""

from __future__ import annotations

from typing import Any, Dict, List, Tuple

import pandas as pd
import streamlit as st

from services.metrics import load_workflow_config, split_multivalue
from services.saved_filters import delete_filter, load_saved_filters, save_filter

# Clés de session des filtres de la barre latérale (dans l'ordre de la cascade) et libellés.
FILTER_KEYS = {
    "global_projet": "Projet", "global_equipe": "Équipe", "global_type": "Type", "global_sprint": "Sprint",
    "global_version": "Version", "global_composant": "Composant", "global_assigne": "Assigné",
    "global_priorite": "Priorité", "global_severite": "Sévérité", "global_statut": "Statut",
    "global_dates": "Période (création)",
}
# Les filtres SUIVENT l'utilisateur d'une page à l'autre (persist_state) : le bandeau en haut de page
# rappelle ceux qui sont actifs, avec un bouton pour tout réinitialiser.
_PERSIST = "session"

# Colonnes où un ticket peut porter plusieurs valeurs simultanément
# (chaîne jointe par ", "), nécessitant un filtrage par décomposition
# plutôt qu'une égalité exacte sur la chaîne entière.
MULTIVALUE_COLUMNS = {"Équipe", "Composant", "Version"}

# v195 : les filtres sont AUSSI dans l'adresse de la page (…/Flux?equipe=Backend&du=2026-01-01), tenue à jour à
# chaque affichage. Copier l'adresse suffit donc à partager la vue exacte ; à l'ouverture d'une adresse qui en
# contient, ces filtres remplacent ceux de la session. Noms courts et lisibles, une valeur par paramètre répété.
URL_PARAMS = {
    "global_projet": "projet", "global_equipe": "equipe", "global_type": "type", "global_sprint": "sprint",
    "global_version": "version", "global_composant": "composant", "global_assigne": "assigne",
    "global_priorite": "priorite", "global_severite": "severite", "global_statut": "statut",
}
URL_FROM, URL_TO, URL_EXCLUDED = "du", "au", "types_exclus"
_URL_NAMES = tuple(URL_PARAMS.values()) + (URL_FROM, URL_TO, URL_EXCLUDED)
_URL_WRITTEN = "filters_url_written"   # paramètres écrits au dernier affichage (session)


def _url_filter_params() -> Dict[str, List[str]]:
    """Paramètres de filtre présents dans l'adresse actuelle."""
    return {name: st.query_params.get_all(name) for name in _URL_NAMES if st.query_params.get_all(name)}


def _parse_date(text: str):
    try:
        stamp = pd.Timestamp(text) if text else None
    except (TypeError, ValueError):
        return None
    return None if stamp is None or pd.isna(stamp) else stamp.date()


def filters_from_url_params(params: Dict[str, List[str]]) -> Dict[str, Any]:
    """Paramètres d'adresse -> valeurs de session des filtres (dates illisibles ignorées)."""
    values: Dict[str, Any] = {key: list(params[name]) for key, name in URL_PARAMS.items() if params.get(name)}
    start = _parse_date((params.get(URL_FROM) or [""])[0])
    end = _parse_date((params.get(URL_TO) or [""])[0])
    if start and end:
        values["global_dates"] = (min(start, end), max(start, end))
    if (params.get(URL_EXCLUDED) or [""])[0] == "inclus":
        values["global_exclude_types"] = False
    return values


def url_params_from_filters(state, date_filter=None) -> Dict[str, List[str]]:
    """Valeurs de session des filtres -> paramètres d'adresse. `date_filter` : (début, fin) seulement quand la
    période écarte vraiment des tickets (la période par défaut, toutes dates, n'encombre pas l'adresse)."""
    params = {name: [str(v) for v in state.get(key)] for key, name in URL_PARAMS.items() if state.get(key)}
    if date_filter:
        params[URL_FROM], params[URL_TO] = [f"{date_filter[0]:%Y-%m-%d}"], [f"{date_filter[1]:%Y-%m-%d}"]
    if state.get("global_exclude_types") is False:
        params[URL_EXCLUDED] = ["inclus"]
    return params


def _apply_url_filters() -> None:
    """Adresse ouverte avec des filtres (lien partagé, favori) : ils remplacent ceux de la session. Rien à faire
    quand l'adresse est celle que l'application vient d'écrire (sinon un choix fait dans la barre latérale
    serait aussitôt annulé par l'ancienne adresse)."""
    params = _url_filter_params()
    if not params or params == st.session_state.get(_URL_WRITTEN):
        return
    reset_filters()
    for key, value in filters_from_url_params(params).items():
        st.session_state[key] = value
    st.session_state[_URL_WRITTEN] = params


def _write_url_filters(date_filter) -> None:
    """Adresse de la page tenue à jour avec les filtres actifs (les autres paramètres, ex. onglet, restent)."""
    params = url_params_from_filters(st.session_state, date_filter)
    if params != _url_filter_params():
        for name in _URL_NAMES:
            if name in st.query_params and name not in params:
                del st.query_params[name]
        for name, values in params.items():
            st.query_params[name] = values
    st.session_state[_URL_WRITTEN] = params


def _options(df: pd.DataFrame, column: str) -> list:
    if column not in df.columns:
        return []
    if column in MULTIVALUE_COLUMNS:
        all_values = set()
        for cell in df[column].dropna():
            all_values.update(split_multivalue(cell))
        return sorted(all_values)
    return sorted([v for v in df[column].dropna().unique().tolist()])


def _cascading_multiselect(label: str, df: pd.DataFrame, column: str, key: str,
                           active: List[Tuple[str, str]] = None) -> pd.DataFrame:
    """
    Affiche un multiselect dont les options sont calculées sur `df` (déjà
    réduit par les filtres précédents), purge la sélection en session de
    toute valeur devenue invalide (sinon Streamlit lève une erreur si la
    valeur stockée ne fait plus partie des nouvelles options — cas typique
    en cascade : on resserre un filtre en amont après en avoir choisi un en
    aval), puis retourne `df` filtré selon la sélection actuelle.

    Pour les colonnes multi-valuées (MULTIVALUE_COLUMNS), les options
    proposées sont les valeurs INDIVIDUELLES (pas les chaînes combinées),
    et un ticket correspond dès qu'AU MOINS UNE de ses valeurs est
    sélectionnée (pas une égalité exacte sur la chaîne entière) — un ticket
    "Backend, Frontend" correspond bien à un filtre "Backend" seul.
    """
    options = _options(df, column)

    if key in st.session_state:
        # Valeurs venues de l'adresse : toujours du texte, rapprochées des options par leur libellé.
        by_text = {str(o): o for o in options}
        pruned = [v if v in options else by_text[str(v)] for v in st.session_state[key]
                  if v in options or str(v) in by_text]
        if pruned != st.session_state[key]:
            st.session_state[key] = pruned

    selected = st.sidebar.multiselect(label, options, key=key, persist_state=_PERSIST)

    if not selected or column not in df.columns:
        return df
    if active is not None:
        active.append((label, ", ".join(map(str, selected))))

    if column in MULTIVALUE_COLUMNS:
        selected_set = set(selected)
        mask = df[column].apply(lambda cell: bool(selected_set & set(split_multivalue(cell))))
        return df[mask]

    return df[df[column].isin(selected)]


def reset_filters() -> None:
    """Remet tous les filtres de la barre latérale à leur valeur par défaut (rappel de bouton)."""
    for key in list(FILTER_KEYS) + ["global_exclude_types"]:
        st.session_state.pop(key, None)


def current_filter_values() -> Dict[str, Any]:
    """Valeurs actuelles des filtres (pour les enregistrer sous un nom)."""
    values = {k: st.session_state[k] for k in FILTER_KEYS if st.session_state.get(k)}
    if "global_dates" in values:
        values["global_dates"] = list(values["global_dates"])
    return values


def apply_filter_values(values: Dict[str, Any]) -> None:
    """Applique un jeu de filtres enregistré (les valeurs absentes des données sont ignorées)."""
    reset_filters()
    for key, value in values.items():
        if key in FILTER_KEYS:
            st.session_state[key] = tuple(value) if key == "global_dates" else list(value)


def _apply_saved_callback() -> None:
    name = st.session_state.get("saved_filter_pick")
    saved = load_saved_filters()
    if name in saved:
        apply_filter_values(saved[name])


def _save_callback() -> None:
    name = (st.session_state.get("saved_filter_name") or "").strip()
    if name:
        save_filter(name, current_filter_values())
        st.session_state["saved_filter_pick"] = name
        st.session_state["saved_filter_name"] = ""


def _delete_callback() -> None:
    name = st.session_state.get("saved_filter_pick")
    if name:
        delete_filter(name)
        st.session_state.pop("saved_filter_pick", None)


def _render_saved_filters() -> None:
    """Barre latérale : appliquer / enregistrer / supprimer un jeu de filtres nommé."""
    with st.sidebar.expander("💾 Filtres enregistrés"):
        saved = load_saved_filters()
        if saved:
            st.selectbox("Jeu de filtres", sorted(saved), key="saved_filter_pick")
            c1, c2 = st.columns(2)
            c1.button("Appliquer", key="saved_filter_apply", on_click=_apply_saved_callback, width="stretch")
            c2.button("Supprimer", key="saved_filter_delete", on_click=_delete_callback, width="stretch")
        else:
            st.caption("Aucun jeu enregistré pour l'instant.")
        st.text_input("Nom pour les filtres actuels", key="saved_filter_name",
                      placeholder="ex. Anomalies urgentes Recette")
        st.button("Enregistrer les filtres actuels", key="saved_filter_save", on_click=_save_callback,
                  width="stretch", disabled=not current_filter_values())


def render_active_filters_banner(active: List[Tuple[str, str]], shown: int, total: int) -> None:
    """Bandeau en haut de page : filtres actifs de la barre latérale et nombre de tickets retenus."""
    if not active:
        st.caption(f"🔍 Aucun filtre : {total} ticket(s). Filtres dans la barre latérale.")
        return
    c1, c2 = st.columns([6, 1], vertical_alignment="center")
    c1.info(
        "🔍 **Filtres actifs** — " + " · ".join(f"{label} : **{value}**" for label, value in active)
        + f" — {shown} ticket(s) sur {total}.",
    )
    c2.button("✖ Réinitialiser", key="filters_reset_banner", on_click=reset_filters,
              help="Retire tous les filtres de la barre latérale.", width="stretch")


def render_filters(df: pd.DataFrame) -> pd.DataFrame:
    """Affiche les filtres en cascade dans la sidebar, le bandeau des filtres actifs en haut de page,
    et retourne le DataFrame filtré."""
    _apply_url_filters()
    st.sidebar.subheader("🔍 Filtres")
    _render_saved_filters()
    active: List[Tuple[str, str]] = []

    working = df.copy()

    # Types exclus par configuration (excluded_issue_types) : tickets qui ne sont
    # pas des éléments de flux (ex: « Exigence » créés/fermés au même instant) et
    # écrasent médianes et percentiles. Case à cocher VISIBLE et réversible plutôt
    # qu'un filtrage caché : on voit combien de tickets sont écartés.
    excluded_types = [
        t for t in (load_workflow_config().get("excluded_issue_types") or [])
        if "Type" in working.columns and (working["Type"] == t).any()
    ]
    if excluded_types:
        if st.sidebar.checkbox(
            f"Exclure les types : {', '.join(excluded_types)}",
            # Valeur par défaut seulement si la session n'en a pas déjà une (adresse partagée, autre page).
            **({} if "global_exclude_types" in st.session_state else {"value": True}),
            key="global_exclude_types",
            persist_state=_PERSIST,
            help="Types listés dans excluded_issue_types (workflow.yaml) : exclus par défaut de toutes les "
            "analyses. Décochez pour les inclure.",
        ):
            nb_exclus = int(working["Type"].isin(excluded_types).sum())
            working = working[~working["Type"].isin(excluded_types)]
            st.sidebar.caption(f"{nb_exclus} ticket(s) exclu(s) de toutes les analyses.")

    # Projet et Équipe ne s'affichent que s'ils apportent une distinction
    # réelle (plusieurs valeurs présentes) : évite d'encombrer l'interface
    # de filtres à option unique. Les deux sont indépendants dès que
    # team_field est configuré (sinon Équipe vaut Projet, et ce second
    # filtre resterait masqué faute d'apporter quoi que ce soit de plus).
    # Le calcul de cardinalité se fait sur les valeurs déjà décomposées
    # (split_multivalue) pour ne pas compter "Backend" et "Backend,
    # Frontend" comme deux équipes distinctes.
    if "Projet" in working.columns and working["Projet"].nunique(dropna=True) > 1:
        working = _cascading_multiselect("Projet", working, "Projet", "global_projet", active)

    if "Équipe" in working.columns and len(_options(working, "Équipe")) > 1:
        working = _cascading_multiselect("Équipe", working, "Équipe", "global_equipe", active)

    working = _cascading_multiselect("Type", working, "Type", "global_type", active)
    working = _cascading_multiselect("Sprint", working, "Sprint", "global_sprint", active)
    working = _cascading_multiselect("Version", working, "Version", "global_version", active)
    working = _cascading_multiselect("Composant", working, "Composant", "global_composant", active)
    working = _cascading_multiselect("Assigné", working, "Assigné", "global_assigne", active)
    working = _cascading_multiselect("Priorité", working, "Priorité", "global_priorite", active)

    # Sévérité (champ distinct de la Priorité, sans repli sur elle) : le filtre
    # n'est affiché que si ce champ contient au moins une vraie valeur —
    # inutile de proposer un filtre vide quand severity_field n'est pas
    # configuré ou jamais renseigné.
    if "Sévérité" in working.columns and working["Sévérité"].notna().any():
        working = _cascading_multiselect("Sévérité", working, "Sévérité", "global_severite", active)

    working = _cascading_multiselect("Statut", working, "Statut", "global_statut", active)

    min_date = pd.to_datetime(working["Date création"]).min() if not working.empty else None
    max_date = pd.to_datetime(working["Date création"]).max() if not working.empty else None

    date_debut, date_fin = None, None
    date_filter = None
    if min_date is not None and max_date is not None and pd.notna(min_date) and pd.notna(max_date):
        # Valeur par défaut seulement si la période n'est pas déjà en session (filtre enregistré appliqué,
        # ou choisi sur une autre page) : sinon Streamlit avertit d'un conflit entre les deux valeurs.
        _default = {} if "global_dates" in st.session_state else {"value": (min_date.date(), max_date.date())}
        date_range = st.sidebar.date_input(
            "Période (Date création)",
            key="global_dates",
            persist_state=_PERSIST,
            **_default,
        )
        # st.date_input en mode plage renvoie un tuple à UN SEUL élément tant
        # que l'utilisateur n'a sélectionné que la date de début (l'UI attend
        # encore le second clic) : ne déballer en (début, fin) que lorsque les
        # deux dates sont réellement présentes, sinon le filtre est
        # simplement ignoré pour ce cycle de rendu (pas d'erreur affichée).
        if isinstance(date_range, (tuple, list)) and len(date_range) == 2:
            date_debut, date_fin = date_range

    if date_debut and date_fin:
        # Active seulement si elle écarte réellement des tickets (plus étroite que les dates présentes) :
        # une période choisie avant de resserrer un autre filtre peut déborder sans rien exclure.
        if date_debut > min_date.date() or date_fin < max_date.date():
            active.append(("Période (création)", f"{date_debut:%d/%m/%Y} → {date_fin:%d/%m/%Y}"))
            date_filter = (date_debut, date_fin)
        created = pd.to_datetime(working["Date création"]).dt.tz_localize(None)
        working = working[(created.dt.date >= date_debut) & (created.dt.date <= date_fin)]

    _write_url_filters(date_filter)
    render_active_filters_banner(active, len(working), len(df))
    # Résumé texte des filtres actifs (repris dans les PDF : « Filtres actifs : ... »).
    st.session_state["active_filters_summary"] = " · ".join(f"{label} : {value}" for label, value in active)
    return working
