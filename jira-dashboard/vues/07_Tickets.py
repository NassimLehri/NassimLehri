"""
vues/07_Tickets.py
====================
Tableau détaillé des tickets (colonnes définies dans le cahier des charges),
avec filtres partagés et exports Excel (KPIs / Tickets / DORA) et CSV
(tableau filtré).
"""

from __future__ import annotations

import re
import unicodedata
from datetime import datetime

import plotly.express as px
import streamlit as st

from services.dora import build_dora_summary
from services.estimation_stability import compute_reestimation_table, compute_reestimation_trend
from services.exports import clean_for_export, export_csv, export_excel
from services.flow import build_status_durations_long
from services.filters import render_filters
from services.jira_client import get_app_name
from services.metrics import build_kpi_summary, load_workflow_config
from services.sprint import build_sprint_directory
from services.jira_client import JiraConfig
from ui.date_columns import blank_missing_text, date_column_config, jira_link_config

st.title("🗂️ Tableau des Tickets")

if st.session_state.get("tickets_df") is None:
    st.warning("Aucune donnée chargée. Retournez à la page d'accueil pour charger les tickets Jira.")
    st.stop()

df = st.session_state["tickets_df"]
config = load_workflow_config()

filtered_df = render_filters(df)

DISPLAY_COLUMNS = [
    "Ticket",
    "Projet",
    "Équipe",
    "Epic",
    "Type",
    "Type Groupe",
    "Story Points",
    "Résumé",
    "Sprint",
    "Version",
    "Assigné",
    "Priorité",
    "Sévérité",
    "Environnement",
    "Statut",
    "Changements de statut",
    "Allers-retours",
    "Statuts revisités",
    "Temps de Réaction (j)",
    "Analyse (j)",
    "Développement (j)",
    "Revue Tech (j)",
    "Tests (j)",
    "Recette (j)",
    "Lead Time (j)",
    "Lead Time jusqu'à clôture (j)",
    "Délai de correction (j)",
    "Cycle Time (j)",
    "Flow Time (j)",
    "Date création",
    "Date début dev retenue",
    "Date fermeture",
]

st.caption(f"{len(filtered_df)} ticket(s) affiché(s) sur {len(df)} au total.")

if filtered_df.empty:
    st.info("Aucun ticket ne correspond aux filtres sélectionnés.")
else:
    # Cases vides au lieu de « None », dates triables au format JJ/MM/AAAA, clé du ticket = lien vers Jira.
    _table = blank_missing_text(filtered_df[[c for c in DISPLAY_COLUMNS if c in filtered_df.columns]])
    try:
        _jira_url = JiraConfig.from_env().url
    except Exception:  # pas de configuration Jira : pas de lien
        _jira_url = ""
    _table, _link_cfg = jira_link_config(_table, _jira_url)
    st.dataframe(
        _table,
        width="stretch",
        hide_index=True,
        height=550,
        column_config={**date_column_config(_table, with_time=False), **_link_cfg},
    )

st.divider()

# =======================================================================
# Tendance : ré-estimations pendant le dev, par sprint
# =======================================================================
# Sur la page Tickets plutôt que Sprint (déplacé à la demande d'un
# utilisateur) : ce graphique porte sur TOUS LES SPRINTS, pas sur un
# sprint sélectionné — il a plus sa place ici, aux côtés du reste des
# vues transversales sur les tickets, que sur une page organisée autour
# d'un sprint précis.
st.subheader("📏 Tendance des ré-estimations pendant le dev")
st.caption(
    "Nombre de tickets ré-estimés (Story Points changés) AU MOINS UNE FOIS pendant le "
    "développement, par sprint — pour voir si cette instabilité augmente, diminue, ou reste "
    "stable au fil du temps. Un changement d'estimation avant le démarrage du dev (affinage "
    "normal du backlog) n'est pas compté."
)

issues = st.session_state.get("issues") or []
# Restreint les issues brutes aux tickets ayant survécu aux filtres de la
# sidebar (ex: Projet) AVANT de construire l'annuaire des sprints — sinon
# choisir un projet dans le filtre n'a aucun effet sur les sprints
# affichés dans le graphique de tendance (ils viendraient de TOUS les
# tickets chargés, pas de la sélection filtrée). Même correctif déjà en
# place sur la page Sprint (signalé par un utilisateur pour cette page-ci).
filtered_keys = set(filtered_df["Ticket"])
filtered_issues_for_sprints = [issue for issue in issues if issue.get("key") in filtered_keys]
sprint_field = config.get("sprint_field", "customfield_10004")
sprint_directory = build_sprint_directory(filtered_issues_for_sprints, sprint_field)

if sprint_directory.empty:
    st.info("Aucun sprint détecté dans les tickets chargés.")
else:
    reestimation_trend = compute_reestimation_trend(issues, filtered_df, sprint_directory, config, min_changes=1)
    if reestimation_trend.empty or reestimation_trend["Nb tickets ré-estimés"].sum() == 0:
        st.info("Aucune ré-estimation détectée sur les sprints disponibles dans la sélection filtrée.")
    else:
        fig = px.bar(
            reestimation_trend,
            x="Sprint",
            y="Nb tickets ré-estimés",
            title="Tickets ré-estimés pendant le dev, par sprint",
        )
        fig.update_layout(yaxis_title="Nb tickets")
        st.plotly_chart(fig, width="stretch", key="reestimation_trend_chart")

    st.markdown("**Détail : estimation avant / après le développement**")
    st.caption(
        "Uniquement les tickets RÉ-ESTIMÉS au moins une fois pendant le développement "
        "(les autres n'apparaissent pas ici) — sur toute la sélection filtrée, tous "
        "sprints confondus."
    )
    reestimated = compute_reestimation_table(issues, filtered_df, config, min_changes=1)
    if reestimated.empty:
        st.success("✅ Aucun ticket de la sélection filtrée n'a été ré-estimé pendant le développement.")
    else:
        st.dataframe(
            reestimated[
                ["Ticket", "Résumé", "Estimation au début du dev", "Estimation finale", "Nb changements pendant le dev"]
            ],
            width="stretch",
            hide_index=True,
        )

st.divider()
st.subheader("📤 Exports")

col1, col2 = st.columns(2)

timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
_normalized_name = unicodedata.normalize("NFKD", get_app_name()).encode("ascii", "ignore").decode("ascii")
file_prefix = re.sub(r"[^a-z0-9]+", "_", _normalized_name.lower()).strip("_") or "jira_analytics"

# Nettoyé une seule fois ici (colonnes internes "_..." retirées) avant
# d'être passé aux fonctions d'export mises en cache : la colonne interne
# "_transitions" contient de vraies listes Python, que le hachage rapide
# de Streamlit ne sait pas traiter (bascule sur un hachage par pickling,
# plus lent, pour calculer la clé de cache) — nettoyer AVANT l'appel
# garde le calcul de la clé de cache aussi rapide que possible.
# Fichiers générés AU CLIC seulement (data=callable) : auparavant le CSV et le classeur Excel
# étaient reconstruits à chaque affichage de la page, même sans téléchargement (≈ 1 s sur
# quelques milliers de tickets, à chaque clic sur un filtre).
def _export_ready():
    return clean_for_export(filtered_df) if not filtered_df.empty else filtered_df

with col1:
    st.markdown("**Export CSV** — tableau filtré ci-dessus")

    csv_format_default = config.get("csv_format", "fr")
    csv_format = st.selectbox(
        "Format du fichier",
        options=["France (';' et ',')", "International (',' et '.')"],
        index=0 if csv_format_default == "fr" else 1,
        help="Le format 'France' est nécessaire pour qu'Excel en paramètres régionaux "
        "français ouvre correctement le fichier (sinon tout s'affiche dans une seule "
        "colonne). Choisissez 'International' pour Excel en anglais/US ou pour un import "
        "dans un autre outil attendant le format CSV standard.",
    )
    is_french_format = csv_format.startswith("France")
    csv_sep = ";" if is_french_format else ","
    csv_decimal = "," if is_french_format else "."

    st.download_button(
        "⬇️ Télécharger le CSV",
        on_click="ignore",  # télécharger ne relance pas la page
        data=lambda: export_csv(_export_ready(), sep=csv_sep, decimal=csv_decimal) if not filtered_df.empty else b"",
        file_name=f"{file_prefix}_tickets_{timestamp}.csv",
        mime="text/csv",
        disabled=filtered_df.empty,
        width="stretch",
    )

with col2:
    st.markdown("**Export Excel** — feuilles KPIs / Tickets / DORA")
    def _excel_bytes() -> bytes:
        if filtered_df.empty:
            return b""
        return export_excel(_export_ready(), build_kpi_summary(filtered_df, config), build_dora_summary(filtered_df, config))

    st.download_button(
        "⬇️ Télécharger le classeur Excel",
        on_click="ignore",  # télécharger ne relance pas la page
        data=_excel_bytes,
        file_name=f"{file_prefix}_{timestamp}.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        disabled=filtered_df.empty,
        width="stretch",
    )

st.divider()
st.markdown("**Export des durées PAR STATUT** — une ligne par ticket et par statut traversé")
st.caption(
    "Temps cumulé (jours calendaires), nombre de segments, première entrée et dernière sortie pour "
    "chaque statut. À utiliser pour comparer ligne à ligne avec un autre outil (ex: « Time in status » "
    "de Jira Structure) en joignant sur la clé du ticket : l'export ci-dessus donne des durées par "
    "PHASE (Développement, Tests...), qui ne se comparent pas à des durées par statut. Préparé à la "
    "demande (calcul sur la sélection filtrée actuelle)."
)
if st.button("⚙️ Préparer l'export par statut", key="prepare_status_export", disabled=filtered_df.empty):
    status_long = build_status_durations_long(filtered_df, config)
    st.session_state["status_export"] = {
        "bytes": export_csv(status_long, sep=csv_sep, decimal=csv_decimal) if not status_long.empty else b"",
        "rows": len(status_long),
        "tickets": int(filtered_df["Ticket"].nunique()),
        "name": f"{file_prefix}_durees_par_statut_{timestamp}.csv",
    }
prepared = st.session_state.get("status_export")
if prepared and prepared["bytes"]:
    st.download_button(
        f"⬇️ Télécharger ({prepared['rows']} lignes, {prepared['tickets']} tickets)",
        data=prepared["bytes"],
        file_name=prepared["name"],
        mime="text/csv",
        width="stretch",
    )
    st.caption("Fichier préparé avec la sélection filtrée au moment du clic : relancez la préparation si vous changez les filtres.")
