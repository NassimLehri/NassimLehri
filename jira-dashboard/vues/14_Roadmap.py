"""
vues/14_Roadmap.py
=====================
Roadmap basée sur les EPICS : chaque Epic est positionnée dans le temps
d'après son champ « version souhaitée » (champ personnalisé posé sur
l'Epic, `epic_target_version_field` dans config/workflow.yaml) et la date
de sortie de cette version. Voir services/roadmap.py pour les règles de
positionnement.

Complète la page Versions (avancement par release Jira, calculé sur les
fixVersions des tickets) sans la remplacer : ici on répond à « que
prévoit-on de livrer, quand, et où en est-on ? » au niveau des Epics.
"""

from __future__ import annotations

import streamlit as st

from services.cache import config_signature, get_cached_version_dates
from services.filters import render_filters
from services.jira_client import JiraAPIError, JiraClient, JiraConfig, JiraConfigError
from services.metrics import load_workflow_config
from services.roadmap import (
    PLACEMENT_NO_DATE,
    PLACEMENT_NO_VERSION,
    PLACEMENT_PLACED,
    build_roadmap,
    build_roadmap_by_version,
    build_roadmap_figure,
    build_version_roadmap_figure,
    extract_epic_target_versions,
)

st.title("🛣️ Roadmap")
st.caption(
    "Les Epics sur une frise temporelle : de leur démarrage réel jusqu'à la date de la version "
    "souhaitée, avec leur avancement (Story Points terminés / total)."
)

if st.session_state.get("tickets_df") is None:
    st.warning("Aucune donnée chargée. Retournez à la page d'accueil pour charger les tickets Jira.")
    st.stop()

df = st.session_state["tickets_df"]
issues = st.session_state.get("issues") or []
config = load_workflow_config()
field_id = config.get("epic_target_version_field")

# ---------------------------------------------------------------------
# Aide : retrouver l'identifiant technique du champ à partir de son nom
# (toujours disponible, avant même que le champ soit configuré).
# ---------------------------------------------------------------------
with st.expander("🔎 Retrouver l'identifiant de mon champ « version souhaitée »"):
    st.caption(
        "Chaque instance Jira attribue ses propres identifiants (`customfield_XXXXX`). Tapez une "
        "partie du nom du champ tel qu'il apparaît sur vos Epics, puis lancez la recherche."
    )
    query = st.text_input("Nom (ou partie du nom) du champ", value="version", key="roadmap_field_query")
    if st.button("Rechercher dans Jira", key="roadmap_field_search"):
        try:
            found = JiraClient(JiraConfig.from_env()).search_fields_by_name(query)
        except (JiraConfigError, JiraAPIError) as exc:
            st.error(str(exc))
        else:
            if not found:
                st.info("Aucun champ ne correspond à ce nom.")
            else:
                st.dataframe(found, width="stretch", hide_index=True)
                st.caption(
                    "Repérez la ligne dont le nom correspond, puis reportez son `id` dans "
                    "`config/workflow.yaml` (voir le bloc ci-dessous)."
                )

if not field_id:
    st.info(
        "`epic_target_version_field` n'est pas configuré (config/workflow.yaml) : la roadmap ne "
        "peut pas savoir quel champ de l'Epic porte la version souhaitée. Identifiez-le avec l'outil "
        "ci-dessus, puis :\n\n"
        "```yaml\nepic_target_version_field: customfield_XXXXX\n```\n\n"
        "Rechargez ensuite les données depuis l'Accueil (le champ doit être demandé à Jira)."
    )
    st.stop()

filtered_df = render_filters(df)
if filtered_df.empty:
    st.info("Aucun ticket ne correspond aux filtres sélectionnés.")
    st.stop()

epic_info = extract_epic_target_versions(issues, field_id, config.get("epic_issue_types"))
if not epic_info:
    st.warning(
        "Aucune Epic parmi les tickets chargés. Vérifiez que votre périmètre de chargement "
        "(projet / JQL) inclut bien les tickets de type Epic — si votre Jira les nomme autrement, "
        "renseignez `epic_issue_types` dans `config/workflow.yaml`."
    )
    st.stop()

if not any(info["versions"] for info in epic_info.values()):
    st.warning(
        f"Le champ `{field_id}` est vide sur **toutes** les Epics chargées : soit ce n'est pas le "
        "bon identifiant (utilisez la recherche ci-dessus), soit les données n'ont pas été "
        "rechargées depuis l'ajout du champ dans la configuration (page Accueil → Charger)."
    )

# ---------------------------------------------------------------------
# Dates de sortie des versions (appel Jira séparé, best-effort : une
# erreur n'empêche pas d'afficher le reste de la page).
# ---------------------------------------------------------------------
version_dates: dict = {}
try:
    jira_config = JiraConfig.from_env()
    project_keys = sorted(filtered_df["Projet"].dropna().unique().tolist()) if "Projet" in filtered_df.columns else []
    if project_keys:
        version_dates = get_cached_version_dates(config_signature(jira_config), project_keys)
except (JiraConfigError, JiraAPIError, Exception):
    pass

roadmap = build_roadmap(filtered_df, epic_info, config, version_dates)
if roadmap.empty:
    st.info("Aucune Epic dans la sélection filtrée actuelle.")
    st.stop()

placed = roadmap[roadmap["Placement"] == PLACEMENT_PLACED]
no_date = roadmap[roadmap["Placement"] == PLACEMENT_NO_DATE]
no_version = roadmap[roadmap["Placement"] == PLACEMENT_NO_VERSION]

c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Epics suivies", len(roadmap))
c2.metric("Placées sur la frise", len(placed))
c3.metric("Terminées", int((roadmap["Statut"] == "Terminée").sum()))
c4.metric("Échéance dépassée", int((roadmap["Statut"] == "Échéance dépassée").sum()))
c5.metric("Non placées", len(no_date) + len(no_version))

date_column = st.column_config.DateColumn(format="DD/MM/YYYY")
progress_column = st.column_config.ProgressColumn("Avancement", min_value=0, max_value=100, format="%.0f %%")

from services.tab_links import open_requested_tab
open_requested_tab("vues/14_Roadmap.py")   # lien vers un onglet précis (?onglet=frise...)
tab_timeline, tab_quarter, tab_detail = st.tabs(["🛣️ Frise", "📅 Par trimestre", "🗂️ Détail"],
                                                key="roadmap_onglet", on_change="rerun")

# =======================================================================
# Frise
# =======================================================================
with tab_timeline:
    if placed.empty:
        st.info(
            "Aucune Epic n'a pu être placée sur la frise (version souhaitée absente, ou sans date "
            "de sortie connue) — voir les listes ci-dessous."
        )
    else:
        group_by = st.radio(
            "Afficher par",
            ["Epic", "Version souhaitée"],
            horizontal=True,
            key="roadmap_group_by",
            help=(
                "Epic : une barre par Epic. Version souhaitée : une barre par version, qui regroupe "
                "les Epics visant cette version (avancement cumulé en Story Points)."
            ),
        )

        if group_by == "Epic":
            show_titles = st.checkbox(
                "Afficher les titres des Epics",
                value=True,
                key="roadmap_show_titles",
                help=(
                    "Décochez pour n'afficher que la clé et l'avancement : la frise gagne "
                    "alors le maximum de place (le titre complet reste visible au survol)."
                ),
            )
            st.plotly_chart(
                build_roadmap_figure(placed, show_titles=show_titles),
                width="stretch",
                key="roadmap_timeline_chart",
            )
            st.caption(
                "Barre : du démarrage réel du développement (ou, si aucun ticket n'est encore en dev, "
                "d'aujourd'hui) jusqu'à la date de la version souhaitée — losange noir. L'avancement "
                "figure dans le nom de la ligne. Le statut est factuel : la roadmap ne projette pas de "
                "date de fin, elle montre où l'on en est par rapport à la date visée."
            )
        else:
            by_version = build_roadmap_by_version(placed)
            st.plotly_chart(
                build_version_roadmap_figure(by_version), width="stretch", key="roadmap_version_chart"
            )
            st.caption(
                "Une barre par version souhaitée : du plus ancien démarrage parmi ses Epics jusqu'à la "
                "date de la version (losange noir). Avancement cumulé en Story Points sur toutes les "
                "Epics de la version. Une Epic visant plusieurs versions forme son propre groupe "
                "(elle n'est jamais comptée deux fois)."
            )
            st.dataframe(
                by_version[
                    [
                        "Version souhaitée", "Date cible", "Statut", "Nb epics", "Nb epics terminées",
                        "Avancement (%)", "Epics",
                    ]
                ],
                width="stretch",
                hide_index=True,
                column_config={"Date cible": date_column, "Avancement (%)": progress_column},
            )

        alerts = placed[placed["Alerte"] != ""]
        if not alerts.empty:
            st.warning(
                "⚠️ À vérifier : "
                + " ; ".join(f"**{r.Epic}** ({r.Alerte.lower()})" for r in alerts.itertuples())
            )

    if not no_date.empty:
        st.subheader("Version sans date de sortie")
        st.caption(
            "La version souhaitée de ces Epics n'a pas de date de sortie exploitable : renseignez-la "
            "sur la version dans Jira, ou ajoutez-la dans `roadmap_version_dates` (workflow.yaml)."
        )
        st.dataframe(
            no_date[["Epic", "Résumé", "Version souhaitée", "Avancement (%)"]],
            width="stretch",
            hide_index=True,
            column_config={"Avancement (%)": progress_column},
        )

    if not no_version.empty:
        st.subheader("Sans version souhaitée")
        st.caption("Epics dont le champ est vide : elles ne peuvent pas être positionnées.")
        st.dataframe(
            no_version[["Epic", "Résumé", "Avancement (%)"]],
            width="stretch",
            hide_index=True,
            column_config={"Avancement (%)": progress_column},
        )

# =======================================================================
# Par trimestre
# =======================================================================
with tab_quarter:
    if placed.empty:
        st.info("Aucune Epic placée.")
    else:
        for quarter, group in placed.groupby("Trimestre", sort=True):
            terminees = int((group["Statut"] == "Terminée").sum())
            st.subheader(f"{quarter} — {len(group)} Epic(s), {terminees} terminée(s)")
            st.dataframe(
                group[["Epic", "Résumé", "Version souhaitée", "Date cible", "Statut", "Avancement (%)"]],
                width="stretch",
                hide_index=True,
                column_config={"Date cible": date_column, "Avancement (%)": progress_column},
            )

# =======================================================================
# Détail
# =======================================================================
with tab_detail:
    st.dataframe(
        roadmap[
            [
                "Epic", "Résumé", "Version souhaitée", "Date cible", "Début réel", "Statut",
                "Avancement (%)", "SP total", "SP terminés", "Nb tickets", "Placement", "Alerte",
            ]
        ],
        width="stretch",
        hide_index=True,
        column_config={
            "Date cible": date_column,
            "Début réel": date_column,
            "Avancement (%)": progress_column,
        },
    )
