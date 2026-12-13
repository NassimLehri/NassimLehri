"""
vues/00_Accueil.py
=====================
Page d'accueil : test de connexion, chargement des tickets (mis en cache),
aperçu global. Stocke les données chargées dans st.session_state pour que
les autres pages puissent les réutiliser sans réinterroger Jira à chaque
navigation.
"""

from __future__ import annotations

import streamlit as st

from services.jira_client import JiraConfig, JiraConfigError, get_app_name
from services.metrics import load_workflow_config
from services.filters import render_filters
from ui.home_dashboard import render_home_dashboard

APP_NAME = get_app_name()

_APP_DESCRIPTION = f"""
Bienvenue sur **{APP_NAME}**. Cette application se connecte à votre
instance Jira, reconstitue l'historique complet des transitions de statut de
chaque ticket, et calcule automatiquement les indicateurs de performance
(Cycle Time, Lead Time, temps par étape...) ainsi que les 4 métriques DORA.

Le menu à gauche est organisé en 5 sections : **Suivi** (Dashboard, sprints, versions,
roadmap), **Qualité** (anomalies, tests, DORA), **Analyse** (flux, prévisions, détail des
tickets, epics, dépendances), **Équipe** (comparatif multi-projets, auto-évaluation) et
**Aide & réglages** (guide des indicateurs, Administration). Les pages inutiles se masquent
avec `hidden_pages` dans config/workflow.yaml.
"""


from ui.data_session import (  # noqa: E402 - partagé avec app.py (ouverture sur n'importe quelle page)
    ago as _ago,
    fields as _fields,
    freshness_icon as _freshness_icon,
    init_session_state,
    load_data,
    open_saved_data_once,
)


def _fmt_date(iso: str) -> str:
    try:
        return __import__("datetime").datetime.fromisoformat(iso).astimezone().strftime("%d/%m/%Y à %H:%M")
    except (TypeError, ValueError):
        return "?"


def _max_results_input() -> int:
    max_results = st.number_input(
        "Nombre max de tickets à récupérer", min_value=50, value=2000, step=50, key="max_results"
    )
    if max_results > 5000:
        st.warning(
            f"⚠️ {int(max_results)} tickets est un volume important : le chargement peut prendre "
            "plusieurs minutes et solliciter fortement le serveur Jira. Assurez-vous que c'est "
            "voulu avant de lancer le chargement."
        )
    return max_results


def _render_load_details() -> None:
    """Détail technique du dernier chargement (durées, pages) ; l'état et le mode sont dans le panneau."""
    fetch_timings = st.session_state.get("fetch_timings")
    if (fetch_timings or {}).get("mode") in ("enregistré", "incrémental"):
        st.caption(_last_action(fetch_timings))
        return
    if fetch_timings:
        total_s = fetch_timings.get("total_s")
        recherche_s = fetch_timings.get("recherche_tickets_s")
        historique_s = fetch_timings.get("recuperation_historique_s")
        nb_pages = fetch_timings.get("nb_pages")
        temps_moyen_page = fetch_timings.get("temps_moyen_par_page_s")

        if recherche_s is not None and historique_s is not None:
            # Jira Cloud : détail recherche / historique séparés
            st.caption(
                f"⏱️ Temps de chargement : {total_s}s au total "
                f"(recherche des tickets : {recherche_s}s, récupération de "
                f"l'historique : {historique_s}s)"
            )
        elif nb_pages is not None:
            # Jira Server/Data Center : détail par page (recherche +
            # changelog combinés en une seule requête par page ici,
            # contrairement à Cloud)
            temps_min_page = fetch_timings.get("temps_min_page_s")
            temps_max_page = fetch_timings.get("temps_max_page_s")
            detail = f"{nb_pages} page(s) de {fetch_timings.get('page_size')} tickets"
            if temps_moyen_page is not None:
                detail += f", {temps_moyen_page}s en moyenne par requête"
            if temps_min_page is not None and temps_max_page is not None:
                detail += f" (min {temps_min_page}s / max {temps_max_page}s)"
            detail += f", {fetch_timings.get('max_workers')} requêtes en parallèle"
            st.caption(f"⏱️ Temps de chargement : {total_s}s au total ({detail}).")
            if temps_moyen_page is not None and temps_moyen_page > 3:
                st.caption(
                    "⚠️ Chaque requête individuelle prend plusieurs secondes à répondre "
                    "— le serveur Jira lui-même semble lent à traiter chaque page "
                    "(historique volumineux par ticket, serveur sous-dimensionné...), "
                    "plutôt qu'un problème de nombre de requêtes."
                )
        elif total_s is not None:
            st.caption(f"⏱️ Temps de chargement : {total_s}s au total")


def _last_action(info) -> str:
    """Phrase qui décrit le dernier chargement de la session."""
    mode = (info or {}).get("mode")
    if mode == "enregistré":
        return "💾 Dernier chargement enregistré, rouvert à l'ouverture de l'application sans appel à Jira."
    if mode == "incrémental":
        return (f"⚡ Mise à jour incrémentale en {info.get('total_s')}s : {info.get('mis_a_jour', 0)} ticket(s) "
                f"modifié(s), {info.get('nouveaux', 0)} nouveau(x), {info.get('retires', 0)} retiré(s).")
    if mode == "complet":
        return f"📥 Chargement complet en {info.get('total_s')}s ({info.get('raison')})."
    return ""


def _jql_label() -> str:
    try:
        from services.incremental import strip_order_by
        return strip_order_by(JiraConfig.from_env().build_jql())
    except Exception:
        return "?"


def _planned_action(max_results: int):
    """(type, phrase) : ce que fera « Mettre à jour » avec le nombre max choisi."""
    from services.incremental import predict_refresh, scope_signature
    try:
        signature = scope_signature(JiraConfig.from_env(), _fields(load_workflow_config()), int(max_results))
    except Exception:
        return "complet", "📥 Rechargera tous les tickets (plusieurs minutes)."
    kind, reason = predict_refresh(st.session_state.get("fetch_timings"), signature)
    if kind == "incrémental":
        since = _fmt_date((st.session_state.get("fetch_timings") or {}).get("loaded_at"))
        return kind, f"⚡ Rapide : ne récupère que les tickets créés ou modifiés dans Jira depuis le {since}."
    return kind, f"📥 Rechargera **tous** les tickets (plusieurs minutes) : {reason}."


_GUIDE = """
| Besoin | Action | Appel à Jira | Durée |
|---|---|---|---|
| Voir les derniers changements de Jira | **🔄 Mettre à jour les données** | tickets modifiés seulement | secondes |
| Chiffres qui semblent faux, ticket supprimé ou déplacé non pris en compte | **🔁 Rechargement complet** | tous les tickets | minutes |
| Analyser une autre liste de tickets (projets, JQL, nombre max) | **Changer la liste de tickets** ci-dessous (rechargement complet automatique) | tous les tickets | minutes |
| Règles de calcul modifiées (workflow.yaml : statuts, délais...) | rien : recalcul automatique au prochain affichage | aucun | instantané |
| Ouvrir l'application | rien : le dernier chargement est rouvert | aucun | instantané |
"""


def _scope_source() -> str:
    from services.ticket_scope import load_scope
    return "choisie dans l'application" if load_scope() else "fichier .env"


def render_scope_editor() -> None:
    """Projets ou requête JQL, enregistrés dans ticket_scope.json (prioritaires sur le .env) ; l'application
    recharge alors tous les tickets (l'empreinte du périmètre change)."""
    from services.ticket_scope import JQL, PROJECTS, clear_scope, load_scope, save_scope, validation_error
    scope = load_scope()
    try:
        env = JiraConfig.from_env()
        current_projects, current_jql = env.project, env.jql_override
    except JiraConfigError:
        current_projects, current_jql = "", None
    st.caption(f"Liste actuelle : {_scope_source()}. Une nouvelle liste recharge tous les tickets (plusieurs "
               "minutes pour un gros volume).")
    kind = st.radio("Tickets à analyser", [PROJECTS, JQL], horizontal=True, key="scope_kind",
                    index=1 if current_jql else 0,
                    format_func=lambda k: "Projets" if k == PROJECTS else "Requête JQL")
    if kind == PROJECTS:
        value = st.text_input("Clés de projet, séparées par des virgules", value=current_projects or "",
                              key="scope_projects", placeholder="LIMU,ABC")
    else:
        value = st.text_area("Requête JQL (sans ORDER BY de préférence)", value=current_jql or "",
                             key="scope_jql", height=80, placeholder='project = LIMU AND type in (Bug, Story)')
    if st.button("Appliquer et recharger", key="scope_apply", width="stretch"):
        error = validation_error(kind, value)
        if error:
            st.error(error)
        else:
            save_scope(kind, value)
            load_data(max_results=int(st.session_state.get("max_results", 2000)), mode="auto")
            st.rerun()
    if scope is not None and st.button("↩️ Revenir à la liste du .env", key="scope_reset", width="stretch"):
        clear_scope()
        for key in ("scope_kind", "scope_projects", "scope_jql"):
            st.session_state.pop(key, None)
        load_data(max_results=int(st.session_state.get("max_results", 2000)), mode="auto")
        st.rerun()


def render_data_panel(df) -> None:
    """Panneau « Données Jira » : état des données, action principale annoncée, autres rechargements."""
    info = st.session_state.get("fetch_timings") or {}
    loaded = st.session_state.get("last_loaded_at")
    max_results = int(st.session_state.get("max_results", 2000))
    with st.container(border=True):
        left, right = st.columns([2.2, 1], vertical_alignment="center")
        with left:
            st.markdown(f"**✅ {len(df)} tickets** — {_freshness_icon(loaded)} données Jira du "
                        f"**{loaded.strftime('%d/%m/%Y à %H:%M') if loaded else '?'}** ({_ago(loaded)})")
            st.caption(f"📋 Liste de tickets ({_scope_source()}) : `{_jql_label()}` · {max_results} tickets au "
                       f"plus · dernier rechargement complet : {_fmt_date(info.get('dernier_complet'))}")
            action = _last_action(info)
            if action:
                st.caption(f"Dernière action : {action}")
        with right:
            kind, plan = _planned_action(max_results)
            if st.button("🔄 Mettre à jour les données", type="primary", width="stretch", key="update",
                         help="Récupère les changements de Jira. Rechargement complet automatique si la liste de "
                              "tickets a changé ou si le dernier date de plus de 7 jours."):
                load_data(max_results=max_results, mode="auto")
                st.rerun()
            st.caption(plan)

        with st.expander("⚙️ Autres rechargements, liste de tickets et aide au choix"):
            st.markdown(_GUIDE)
            o1, o2, o3 = st.columns(3)
            with o1:
                st.markdown("**🔁 Rechargement complet**")
                st.caption("Récupère à nouveau tous les tickets et leur historique, comme au premier chargement. "
                           "Utile si des chiffres semblent faux ; fait automatiquement tous les 7 jours.")
                if st.button("🔁 Rechargement complet", width="stretch", key="reload_full"):
                    load_data(max_results=max_results, mode="full")
                    st.rerun()
            with o2:
                st.markdown("**📋 Changer la liste de tickets**")
                render_scope_editor()
                _max_results_input()
            with o3:
                st.markdown("**🧮 Recalcul sans appel à Jira**")
                st.caption("Automatique : quand config/workflow.yaml change (statuts, règles de délai...), les "
                           "indicateurs sont recalculés à partir des tickets déjà chargés, au prochain affichage. "
                           "Seul l'ajout d'un champ Jira demande une mise à jour (message dans la barre latérale).")
            st.divider()
            st.caption("Détail technique du dernier chargement")
            _render_load_details()


def render_first_load() -> None:
    """Aucune donnée : un seul bouton, et ce qui se passera ensuite."""
    with st.container(border=True):
        left, right = st.columns([2.2, 1], vertical_alignment="center")
        with left:
            if st.session_state["last_error"]:
                st.error(f"❌ {st.session_state['last_error']}")
                st.caption("Vérifiez le fichier `.env` (JIRA_URL, JIRA_PROJECT ou JIRA_JQL, JIRA_TOKEN, JIRA_EMAIL "
                           "si Jira Cloud) ou testez la connexion : Administration > Connexion & performance.")
            else:
                st.markdown("**Aucune donnée chargée pour le moment.**")
            st.caption(f"📋 Liste de tickets ({_scope_source()}) : `{_jql_label()}`")
            max_results = _max_results_input()
            with st.expander("📋 Changer la liste de tickets"):
                render_scope_editor()
        with right:
            first = st.session_state["tickets_df"] is None
            if st.button("📥 Charger les données" if first else "🔄 Mettre à jour les données", type="primary",
                         width="stretch", key="load_first" if first else "update"):
                load_data(max_results=max_results, mode="auto")
                st.rerun()
            st.caption("Premier chargement : tous les tickets et leur historique (plusieurs minutes pour un gros "
                       "volume). Ensuite, l'application rouvre ce chargement sans attendre et « Mettre à jour » ne "
                       "récupère que les changements." if first else "Nouvel essai de chargement.")


def render_shortcuts() -> None:
    """Accès rapide : une ligne de liens vers les parcours principaux (pages masquées exclues), le détail en
    info-bulle — plus de grandes cartes qui répétaient le menu et les liens des chiffres clés."""
    from services.navigation import visible_sections
    visible = {p.path: p for pages in visible_sections(load_workflow_config()).values() for p in pages}
    targets = [
        ("vues/17_Comite_mensuel.py", "Comité mensuel", "préparer le comité : chiffres du mois, cas à expliquer, PDF"),
        ("vues/06_Tests_Xray.py", "Anomalies", "délais de correction, backlog, recette / production"),
        ("vues/02_Sprint.py", "Sprint", "engagé / terminé, reste à faire, vélocité"),
        ("vues/03_Flux.py", "Flux", "prévisibilité, goulots, temps d'attente"),
        ("vues/01_Dashboard.py", "Synthèse PDF", "indicateurs clés filtrables, un-pager PDF"),
    ]
    shown = [(path, label, detail) for path, label, detail in targets if path in visible]
    if not shown:
        return
    cols = st.columns([1.1] + [1] * len(shown), vertical_alignment="center")
    cols[0].caption("🧭 Accès rapide")
    for col, (path, label, detail) in zip(cols[1:], shown):
        with col:
            try:
                st.page_link(path, label=label, icon=visible[path].icon, help=detail)
            except Exception:   # page lancée seule (tests) : pas de lien possible
                st.caption(label)


def main() -> None:
    init_session_state()

    st.title(f"📊 {APP_NAME}")
    if st.session_state.get("load_toast"):   # résumé du chargement qui vient de se terminer (avant le rerun)
        st.toast(st.session_state.pop("load_toast"), icon="🔄", duration="long")

    try:
        jira_config_ok = True
        project_display = JiraConfig.from_env().project or "JQL personnalisé"
    except JiraConfigError:
        jira_config_ok = False
        project_display = "non configuré"

    # Ouverture instantanée : à la première visite de la session, on reprend le dernier chargement
    # enregistré (sans appel à Jira) ; « Mettre à jour » ne récupère ensuite que les tickets modifiés.
    if jira_config_ok:
        open_saved_data_once()   # déjà fait par app.py ; utile quand la page est lancée seule (tests)

    jamais_charge = st.session_state["tickets_df"] is None and not st.session_state["last_error"]

    if not jira_config_ok:
        # --- État 1 : jamais configuré — priorité à un parcours guidé,
        # pas au texte de présentation générale (qui ne sert à rien tant
        # que la connexion Jira elle-même n'est pas en place).
        st.caption("Suivi de performance et indicateurs DORA à partir de vos tickets Jira.")
        st.info(
            "🚀 **Pour commencer**\n\n"
            "1. Copiez `.env.example` en `.env` à la racine du projet\n"
            "2. Renseignez-y `JIRA_URL`, `JIRA_PROJECT`, `JIRA_TOKEN` "
            "(et `JIRA_EMAIL` si vous êtes sur Jira Cloud)\n"
            "3. Relancez l'application, puis revenez sur cette page pour charger vos tickets\n\n"
            "Un doute sur la configuration ? La page **Administration** peut tester la "
            "connexion (onglet « Connexion & performance ») et vous aider à identifier les bons "
            "champs Jira (onglet « Configuration »)."
        )
        with st.expander("ℹ️ Que fait cette application ?"):
            st.markdown(_APP_DESCRIPTION)
        return

    st.caption(f"Suivi de performance et indicateurs DORA — projet(s) Jira : **{project_display}**")

    if jamais_charge:
        # --- État 2 : configuré, mais aucune donnée chargée dans cette
        # session — présentation complète, une seule fois, avant le
        # premier chargement.
        st.markdown(_APP_DESCRIPTION)
    else:
        # --- État 3 : utilisateur déjà actif (données déjà chargées au
        # moins une fois) — pas la peine de réexpliquer l'app à chaque
        # visite, l'explication complète reste disponible mais repliée.
        with st.expander("ℹ️ Comment utiliser cette application"):
            st.markdown(_APP_DESCRIPTION)

    st.divider()

    has_data = st.session_state["tickets_df"] is not None and not st.session_state["last_error"]
    st.subheader("📦 Données Jira")
    if has_data:
        df = st.session_state["tickets_df"]
        render_data_panel(df)
        render_shortcuts()
        # Filtres de la barre latérale (et filtres enregistrés) : l'essentiel suit la sélection, comme les autres pages.
        filtered = render_filters(df)
        render_home_dashboard(filtered, load_workflow_config(), st.session_state.get("issues") or [])
    else:
        render_first_load()


main()
