"""
ui/data_session.py
==================
Données de la session (tickets et tableau des tickets dans st.session_state), partagées par l'Accueil
et par app.py.

v194 : le dernier chargement enregistré est rouvert sur N'IMPORTE QUELLE page à la première visite de la
session (app.py, open_saved_data_once), sans appel à Jira. Un lien collé dans un nouvel onglet (par exemple
« Flux › Aging WIP ») ouvre donc la page avec ses données, comme si l'on était passé par l'Accueil.

v195 : chargement Jira (load_data) utilisable depuis n'importe quelle page, et ligne « Données Jira du … »
avec un bouton « Mettre à jour » en haut de chaque page (render_freshness_bar, appelée par app.py).
"""

from __future__ import annotations

from datetime import datetime

import streamlit as st

from services.cache import collect_custom_fields
from services.config_sync import remember_loaded_config
from services.errors import report
from services.incremental import NoTicketsError, refresh_issues, saved_issues
import services.jira_client as jira_client   # lu à l'appel : client remplaçable (tests)
from services.jira_client import JiraAPIError, JiraConfig, JiraConfigError
import services.metrics as metrics   # lu à l'appel : configuration remplaçable (tests)
from services.metrics import build_tickets_dataframe
from services.release_dates import set_project_versions, version_source_projects

CHECKED = "saved_data_checked"


def init_session_state() -> None:
    st.session_state.setdefault("issues", None)
    st.session_state.setdefault("tickets_df", None)
    st.session_state.setdefault("last_error", None)


def fields(workflow_config) -> list:
    return jira_client.JiraClient.DEFAULT_FIELDS + collect_custom_fields(workflow_config)


def load_release_dates(issues, workflow_config) -> None:
    """Dates de sortie des versions des projets dont la mise en production vient des Fix Versions
    (deployment_source_by_project) : un appel Jira par projet, mis en cache. Sans réseau : ignoré
    (seules les dates déjà présentes dans les tickets servent)."""
    projects = sorted(version_source_projects(workflow_config))
    if not projects:
        return
    try:
        from services.cache import config_signature, get_cached_version_dates
        set_project_versions(get_cached_version_dates(config_signature(JiraConfig.from_env()), projects))
    except Exception as exc:
        report("Accueil : dates de sortie des versions", exc)


def store(issues, info, workflow_config) -> None:
    if not issues:   # jamais de « données » vides en session (les pages planteraient)
        st.session_state["last_error"] = "Aucun ticket à afficher."
        return
    st.session_state["issues"] = issues
    load_release_dates(issues, workflow_config)
    st.session_state["tickets_df"] = build_tickets_dataframe(issues, workflow_config)
    remember_loaded_config(st.session_state, workflow_config)
    st.session_state["fetch_timings"] = info
    st.session_state["last_error"] = None


def open_saved_data(max_results: int) -> bool:
    """Ouvre le dernier chargement enregistré, sans appel à Jira. False s'il n'y en a pas
    (ou s'il ne correspond pas à la connexion / aux champs / au nombre max actuels)."""
    try:
        config = JiraConfig.from_env()
        workflow_config = metrics.load_workflow_config()
        saved = saved_issues(config, fields(workflow_config), int(max_results))
    except Exception as exc:
        report("Accueil : ouverture du dernier chargement", exc)
        return False
    if saved is None:
        return False
    issues, info = saved
    store(issues, info, workflow_config)
    st.session_state["last_loaded_at"] = datetime.fromisoformat(info["loaded_at"]).astimezone()
    return True


def open_saved_data_once() -> bool:
    """Première visite de la session, quelle que soit la page : rouvre le dernier chargement (une seule
    tentative par session). True si des données viennent d'être ouvertes."""
    init_session_state()
    if st.session_state["tickets_df"] is not None or st.session_state.get(CHECKED):
        return False
    st.session_state[CHECKED] = True
    try:
        JiraConfig.from_env()
    except JiraConfigError:
        return False
    return open_saved_data(st.session_state.get("max_results", 2000))


def detect_standard_fields(config, workflow_config):
    """Champs Sprint / Story Points / Epic Link absents de workflow.yaml : détectés une fois dans Jira
    (services/field_detection.py), puis configuration relue. Une erreur n'empêche pas le chargement."""
    from services.field_detection import detect_and_save, needs_detection
    if not needs_detection(workflow_config, config.url):
        return workflow_config
    try:
        detect_and_save(jira_client.JiraClient(config))
    except Exception as exc:
        report("Accueil : détection des champs Jira standards", exc)
        return workflow_config
    return metrics.load_workflow_config()


def load_data(max_results: int = 2000, mode: str = "auto") -> None:
    """Charge les tickets Jira et calcule le DataFrame de KPI (st.session_state).

    mode « auto » : mise à jour INCRÉMENTALE (seuls les tickets modifiés depuis le dernier
    chargement) quand c'est possible, sinon chargement complet — voir services/incremental.py.
    mode « full » : rechargement complet forcé.
    """
    try:
        config = JiraConfig.from_env()
    except JiraConfigError as exc:
        st.session_state["last_error"] = str(exc)
        return

    label = "Rechargement complet des tickets Jira… (plusieurs minutes pour un gros volume)" if mode == "full" \
        else "Mise à jour des tickets Jira…"
    with st.spinner(label):
        try:
            workflow_config = detect_standard_fields(config, metrics.load_workflow_config())
            issues, info = refresh_issues(jira_client.JiraClient(config), fields(workflow_config), int(max_results), mode=mode)
            store(issues, info, workflow_config)
            st.session_state["last_loaded_at"] = __import__("datetime").datetime.now()
            if not st.session_state.get("last_error"):
                st.session_state["load_toast"] = load_summary(info, len(issues))
        except (JiraAPIError, JiraConfigError, NoTicketsError) as exc:
            st.session_state["last_error"] = str(exc)
        except Exception as exc:  # sécurité : ne jamais crasher l'app sur une erreur inattendue
            st.session_state["last_error"] = f"Erreur inattendue : {report('Accueil : chargement', exc)}"


def load_summary(info, n_tickets: int) -> str:
    """Message affiché après un chargement (toast) : ce qui a changé, en une phrase."""
    info = info or {}
    if info.get("mode") == "incrémental":
        changed = int(info.get("mis_a_jour", 0) or 0) + int(info.get("nouveaux", 0) or 0) + int(info.get("retires", 0) or 0)
        if not changed:
            return f"✅ Données à jour : aucun changement dans Jira ({n_tickets} tickets, {info.get('total_s')} s)."
        parts = [f"{info.get('mis_a_jour', 0)} modifié(s)", f"{info.get('nouveaux', 0)} nouveau(x)"]
        if info.get("retires"):
            parts.append(f"{info.get('retires')} retiré(s)")
        return f"⚡ Données à jour : {', '.join(parts)} — {n_tickets} tickets ({info.get('total_s')} s)."
    return f"📥 {n_tickets} tickets rechargés en {info.get('total_s')} s ({info.get('raison') or 'chargement complet'})."


def ago(moment) -> str:
    """« il y a 3 h », « il y a 2 j »..."""
    import datetime as _dt
    if moment is None:
        return ""
    now = _dt.datetime.now(moment.tzinfo) if getattr(moment, "tzinfo", None) else _dt.datetime.now()
    minutes = max((now - moment).total_seconds() / 60, 0)
    if minutes < 2:
        return "à l'instant"
    if minutes < 60:
        return f"il y a {minutes:.0f} min"
    if minutes < 48 * 60:
        return f"il y a {minutes / 60:.0f} h"
    return f"il y a {minutes / 1440:.0f} j"


def freshness_icon(moment) -> str:
    import datetime as _dt
    if moment is None:
        return "⚪"
    now = _dt.datetime.now(moment.tzinfo) if getattr(moment, "tzinfo", None) else _dt.datetime.now()
    hours = (now - moment).total_seconds() / 3600
    return "🟢" if hours < 24 else ("🟠" if hours < 7 * 24 else "🔴")


def render_freshness_bar() -> None:
    """Haut de chaque page (sauf l'Accueil, qui a son propre panneau) : date des données, et mise à jour
    sans quitter la page. Utile surtout quand on arrive par un lien direct, sans passer par l'Accueil."""
    if st.session_state.get("tickets_df") is None:
        return
    loaded = st.session_state.get("last_loaded_at")
    n = len(st.session_state["tickets_df"])
    when = f"du {loaded.strftime('%d/%m/%Y à %H:%M')} ({ago(loaded)})" if loaded else "de date inconnue"
    left, right = st.columns([5, 1], vertical_alignment="center")
    left.caption(f"{freshness_icon(loaded)} {n} tickets — données Jira {when}.")
    if right.button("🔄 Mettre à jour", key="freshness_update", type="tertiary", width="stretch",
                    help="Récupère les changements de Jira (seulement les tickets modifiés quand c'est possible), "
                         "sans quitter cette page. Autres rechargements : page Accueil."):
        load_data(max_results=int(st.session_state.get("max_results", 2000)), mode="auto")
        st.rerun()
    if st.session_state.get("last_error"):
        st.warning(f"La dernière mise à jour a échoué : {st.session_state['last_error']} — les données affichées "
                   "sont celles d'avant. Détail et autres options sur la page Accueil.", icon="⚠️")
