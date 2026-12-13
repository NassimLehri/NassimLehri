"""
app.py
======
Point d'entrée de l'application Streamlit (nom configurable via
JIRA_APP_NAME, générique par défaut : "Jira Analytics").

Rôle de ce fichier : routeur léger uniquement. Charge les variables
d'environnement, configure la page une seule fois (st.set_page_config ne
peut être appelé qu'une fois par run), et déclare la navigation groupée par
section (st.navigation) — le contenu de chaque page vit dans son propre
fichier sous vues/.
"""

from __future__ import annotations

from pathlib import Path

import streamlit as st
from dotenv import load_dotenv

from services.version import read_version
from services.config_checks import ATTENTION, ERREUR, check_workflow_config
from services.errors import report
from services.metrics import load_workflow_config
from services.navigation import visible_sections
from services.usage import record_page_view
from services.business_days import working_days_enabled
from services.config_sync import (
    STATUS_INVALID,
    STATUS_REBUILT,
    STATUS_RELOAD_NEEDED,
    sync_tickets_with_config,
)
from services.jira_client import get_app_name
from services.theme import apply_brand_theme
from ui import french_widgets

load_dotenv(override=True)
apply_brand_theme()
french_widgets.install()   # « Choisir… » au lieu de « Choose options » dans toutes les listes

APP_NAME = get_app_name()

st.set_page_config(
    page_title=APP_NAME,
    page_icon="📊",
    layout="wide",
)

# Menu regroupé par usage (services/navigation.py) ; pages inutiles masquables via hidden_pages
# (workflow.yaml). Menu toujours déplié : plus de pages cachées derrière « View N more ».
try:
    _nav_config = load_workflow_config()
except Exception as exc:  # configuration illisible : menu complet (l'erreur est signalée ailleurs)
    report("Menu : lecture de workflow.yaml", exc)
    _nav_config = {}
pg = st.navigation(
    {
        section: [st.Page(p.path, title=p.title, icon=p.icon, default=p.default) for p in pages]
        for section, pages in visible_sections(_nav_config).items()
    },
    expanded=True,
)

# Première visite de la session, sur N'IMPORTE QUELLE page (lien collé dans un nouvel onglet, favori...) :
# le dernier chargement enregistré est rouvert sans appel à Jira, comme depuis l'Accueil.
try:
    from ui.data_session import open_saved_data_once
    open_saved_data_once()
except Exception as exc:
    report("Ouverture du dernier chargement", exc)

# Les pages vivent dans vues/ (v194). Un ancien dossier pages/ resté là (nouvelle version décompressée
# par-dessus l'ancienne) remet Streamlit dans son ancien mode « menu automatique » : un lien direct vers une
# page l'ouvrirait alors seule, sans données ni menu regroupé. run.bat / run.sh l'écartent au lancement
# (services/legacy_pages.py) ; ici, filet de sécurité si l'application a été lancée autrement.
if (Path(__file__).resolve().parent / "pages").is_dir():
    try:
        from services.legacy_pages import move_legacy_pages
        _moved = move_legacy_pages()
        st.info(f"Ancien dossier « pages » (versions avant v194) renommé en « {_moved.name} » : il ne sert "
                "plus, vous pouvez le supprimer.", icon="🧹")
    except Exception as exc:
        report("Ancien dossier pages", exc)
        st.warning("Un ancien dossier « pages » est resté dans le dossier de l'application (versions avant "
                   "v194). Supprimez-le puis relancez l'application : les pages sont désormais dans « vues ».",
                   icon="⚠️")

# Haut de chaque page (sauf l'Accueil, qui a son propre panneau) : date des données et « Mettre à jour ».
if st.session_state.get("load_toast"):   # résumé d'une mise à jour lancée depuis n'importe quelle page
    st.toast(st.session_state.pop("load_toast"), icon="🔄", duration="long")
if pg.url_path:
    try:
        from ui.data_session import render_freshness_bar
        render_freshness_bar()
    except Exception as exc:
        report("Date des données", exc)

# Tickets déjà chargés vs config/workflow.yaml modifié depuis : sans cette
# vérification, une modification du fichier (alias d'équipe, statuts...) ne
# changeait rien à l'écran avant un rechargement manuel des données.
sync_status, sync_message = sync_tickets_with_config()
if sync_status == STATUS_REBUILT:
    st.toast(sync_message, icon="🔄")
elif sync_status == STATUS_RELOAD_NEEDED:
    st.warning(sync_message, icon="⚠️")
elif sync_status == STATUS_INVALID:
    st.error(f"Configuration invalide (config/workflow.yaml) : {sync_message}")
    st.stop()

_report = st.session_state.get("config_change_report")
if _report is not None:
    if not _report["has_changes"]:
        st.session_state.pop("config_change_report", None)
    else:
        with st.expander("🔄 Impact du dernier changement de workflow.yaml", expanded=True):
            nb_class = int(_report["classes"]["Tickets"].sum()) if len(_report["classes"]) else 0
            st.caption(
                f"{nb_class} ticket(s) changent de catégorie (terminé / annulé / backlog / en cours). "
                "Comparaison des indicateurs avant et après la modification."
            )
            if len(_report["classes"]):
                st.markdown("**Tickets qui changent de catégorie**")
                st.dataframe(_report["classes"], width="stretch", hide_index=True)
            if len(_report["kpis"]):
                st.markdown("**Indicateurs qui changent**")
                st.dataframe(_report["kpis"], width="stretch", hide_index=True)
            if st.button("Masquer cet aperçu", key="hide_config_change_report"):
                st.session_state.pop("config_change_report", None)
                st.rerun()

# Incohérences de workflow.yaml : compteur discret sur toutes les pages, détail dans Administration.
try:
    _findings = [f for f in check_workflow_config(load_workflow_config()) if f.niveau in (ERREUR, ATTENTION)]
except Exception as exc:
    report("Contrôles de workflow.yaml (barre latérale)", exc)
    _findings = []
if _findings:
    _nb_err = sum(f.niveau == ERREUR for f in _findings)
    st.sidebar.warning(
        f"workflow.yaml : {_nb_err} erreur(s), {len(_findings) - _nb_err} point(s) d'attention.",
        icon="⚙️",
    )
    st.sidebar.page_link("vues/10_Administration.py", label="Voir le détail (Administration)", icon="🧪")

# Compteur LOCAL des pages consultées (Administration) : une vue = l'arrivée sur une page.
if st.session_state.get("_last_page_counted") != pg.title:
    st.session_state["_last_page_counted"] = pg.title
    record_page_view(pg.title)

_version, _version_date = read_version()
st.sidebar.caption(f"Version {_version} ({_version_date})" if _version_date else f"Version {_version}")
if working_days_enabled():
    st.sidebar.caption("📅 Délais en jours ouvrés (delay_days dans workflow.yaml).")

pg.run()
