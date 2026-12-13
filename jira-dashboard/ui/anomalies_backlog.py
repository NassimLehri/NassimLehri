"""
ui/anomalies_backlog.py
=======================
Onglet « Détail anomalies » (Tests / Xray) : âge du backlog, backlog par environnement, anomalies par version.
Sections déplacées telles quelles depuis ui/anomalies_detail.py (allègement du fichier, aucun changement d'affichage) ; appelées dans le même ordre par render_anomalies_detail.
"""

from __future__ import annotations

import plotly.express as px
import streamlit as st

from services.anomalies import (
    NON_RENSEIGNE,
    SANS_VERSION,
    compute_anomalies_by_version,
    compute_backlog_age_by_priority,
    compute_backlog_age_summary,
    compute_backlog_by_environment,
    compute_backlog_history,
    compute_backlog_summary,
    list_environments,
    open_anomalies,
    order_versions,
)
from services.cache import config_signature, get_cached_version_dates
from services.charts import scope_caption
from services.colors import PRIORITY_COLORS, SEVERITY_COLORS
from services.jira_client import JiraAPIError, JiraClient, JiraConfig, JiraConfigError
from services.metrics import split_multivalue
from ui.backlog_balance import render_backlog_balance


def render_backlog_age(anos_df, config, _prio_options) -> None:
    """Âge du backlog par priorité."""
    # -------------------------------------------------------------
    # Âge du backlog par priorité
    # -------------------------------------------------------------
    st.subheader("⏳ Âge du backlog par priorité")
    st.caption(
        "Anomalies **ouvertes** (ni terminées ni annulées) par priorité et par tranche d'âge depuis la "
        "création. Les vieilles anomalies de priorité haute sont le risque le plus visible."
    )
    age_df = compute_backlog_age_by_priority(anos_df, config)
    if age_df.empty or int(age_df["Nombre"].sum()) == 0:
        st.info("Aucune anomalie ouverte dans cette sélection.")
    else:
        ag1, ag2 = st.columns([1.3, 1])
        with ag1:
            fig_a = px.bar(age_df, x="Priorité", y="Nombre", color="Tranche d'âge", barmode="stack",
                           category_orders={"Tranche d'âge": ["< 7 j", "7-30 j", "30-90 j", "> 90 j"],
                                            "Priorité": [p for p in _prio_options if p in set(age_df["Priorité"])]},
                           color_discrete_map={"< 7 j": "#2ca02c", "7-30 j": "#bcbd22", "30-90 j": "#ff7f0e", "> 90 j": "#d62728"},
                           title="Anomalies ouvertes par priorité et par âge")
            st.plotly_chart(fig_a, width="stretch", key="anos_backlog_age_prio_chart")
        with ag2:
            st.dataframe(compute_backlog_age_summary(anos_df, config), width="stretch", hide_index=True)

    st.divider()


def render_backlog_by_environment(anos_df, config) -> None:
    """Backlog des anomalies par environnement."""
    # -------------------------------------------------------------
    # Backlog des anomalies par environnement
    # -------------------------------------------------------------
    st.subheader("🌍 Backlog des anomalies par environnement")
    st.caption(
        "Anomalies **ouvertes** (ni terminées ni annulées), par environnement où elles ont été "
        "constatées. Une anomalie présente dans plusieurs environnements compte dans chacun. "
        "L'environnement vient du champ `environment_field` de workflow.yaml."
    )
    environment_configured = bool(config.get("environment_field") or config.get("environment_field_by_project"))
    if not environment_configured:
        st.info(
            "Aucun champ d'environnement n'est configuré (`environment_field`). Retrouvez son identifiant "
            "avec l'outil ci-dessous, puis ajoutez-le dans `config/workflow.yaml` :\n\n"
            "```yaml\nenvironment_field: customfield_XXXXX\n# ou, si le champ diffère selon le projet :\n"
            "# environment_field_by_project:\n#   LIMU: customfield_XXXXX\n#   LIVE: customfield_YYYYY\n```\n\n"
            "Rechargez ensuite les données depuis l'Accueil (le champ doit être demandé à Jira)."
        )
        with st.expander("🔎 Retrouver l'identifiant du champ « environnement »"):
            env_query = st.text_input("Nom (ou partie du nom) du champ", value="environ", key="anos_env_field_query")
            if st.button("Rechercher dans Jira", key="anos_env_field_search"):
                try:
                    found = JiraClient(JiraConfig.from_env()).search_fields_by_name(env_query)
                except (JiraConfigError, JiraAPIError) as exc:
                    st.error(str(exc))
                else:
                    if not found:
                        st.info("Aucun champ ne correspond à ce nom.")
                    else:
                        st.dataframe(found, width="stretch", hide_index=True)
    else:
        nb_open = len(open_anomalies(anos_df, config))
        nb_env_filled = int(open_anomalies(anos_df, config)["Environnement"].notna().sum()) if "Environnement" in anos_df.columns else 0
        hist_gran = st.radio(
            "Évolution et bilan du backlog — granularité",
            ["Semaine", "Mois", "Trimestre"],
            index=1,
            horizontal=True,
            key="anos_backlog_granularite",
        )
        hist_freq = {"Semaine": "W", "Mois": "ME", "Trimestre": "QE"}[hist_gran]
        if nb_open == 0:
            st.success("Aucune anomalie ouverte dans cette sélection.")
        else:
            if nb_env_filled < nb_open:
                st.warning(
                    f"{nb_open - nb_env_filled} anomalie(s) ouverte(s) sur {nb_open} n'ont pas d'environnement "
                    "renseigné : regroupées sous « Non renseigné »."
                )
            split_options = {"Sévérité": "Sévérité", "Priorité": "Priorité", "Statut": "Statut", "Projet": "Projet", "Aucun": None}
            split_label = st.radio(
                "Découper chaque barre par", list(split_options.keys()), horizontal=True, key="anos_backlog_split"
            )
            split_col = split_options[split_label]
            backlog = compute_backlog_by_environment(anos_df, config, split_by=split_col)
            fig_backlog = px.bar(
                backlog,
                x="Environnement",
                y="Nombre",
                color=split_col if split_col else None,
                color_discrete_map={"Priorité": PRIORITY_COLORS, "Sévérité": SEVERITY_COLORS}.get(split_col),
                text="Nombre",
                title="Anomalies ouvertes par environnement",
            )
            st.plotly_chart(fig_backlog, width="stretch", key="anos_backlog_env_chart")
            scope_caption("nombre d'anomalies ouvertes", "état actuel (aujourd'hui), selon les filtres de la barre latérale")

            st.markdown("**Âge du backlog par environnement**")
            st.dataframe(compute_backlog_summary(anos_df, config), width="stretch", hide_index=True)

            history = compute_backlog_history(anos_df, config, freq=hist_freq)
            if not history.empty:
                fig_hist = px.area(
                    history,
                    x="Période",
                    y="Anomalies ouvertes",
                    color="Environnement",
                    title="Évolution du backlog d'anomalies par environnement",
                )
                st.plotly_chart(fig_hist, width="stretch", key="anos_backlog_history_chart")
                scope_caption(
                    "nombre d'anomalies ouvertes",
                    f"à la fin de chaque {hist_gran.lower()} (la dernière valeur est celle d'aujourd'hui)",
                )

        # Bilan rapproché (créées, réouvertes, corrigées, annulées) pour un environnement : le stock ne dit pas
        # pourquoi il bouge. Mêmes règles que Flux › Débit.
        environments = list_environments(anos_df)
        env = st.selectbox("Bilan du backlog — environnement", ["Tous"] + environments, key="anos_bilan_env",
                           index=(environments.index("Production") + 1) if "Production" in environments else 0)
        scope_df = anos_df if env == "Tous" else anos_df[anos_df["Environnement"].map(
            lambda v: env in (split_multivalue(v) or [NON_RENSEIGNE]))]
        render_backlog_balance(scope_df, config, hist_freq, hist_gran, key="anos_bilan", scope="anomalies")

    st.divider()


def render_anomalies_by_version(anos_df, config) -> None:
    """Anomalies par version et par priorité."""
    # -------------------------------------------------------------
    # Anomalies détectées / corrigées par version et par priorité
    # -------------------------------------------------------------
    st.subheader("📦 Anomalies par version et par priorité")
    st.caption(
        "**Détectées** : anomalies constatées dans la version (champ « Affects Version/s » de Jira, ou "
        "`detected_version_field` dans workflow.yaml), hors annulées. **Corrigées** : anomalies terminées "
        "dont la version de correction (« Fix Version/s ») est cette version. Une anomalie rattachée à "
        "plusieurs versions compte dans chacune."
    )

    version_dates: dict = {}
    try:
        _jira_config = JiraConfig.from_env()
        _projects = sorted(anos_df["Projet"].dropna().unique().tolist()) if "Projet" in anos_df.columns else []
        if _projects:
            version_dates = get_cached_version_dates(config_signature(_jira_config), _projects)
    except Exception:  # dates de sortie facultatives : sans elles, ordre alphabétique « naturel »
        version_dates = {}

    vc1, vc2, vc3, vc4 = st.columns([2, 1, 1, 1])
    with vc1:
        priorities = sorted(anos_df["Priorité"].fillna("Non renseigné").unique().tolist()) if "Priorité" in anos_df.columns else []
        chosen_priorities = st.multiselect(
            "Priorités affichées", priorities, default=priorities, key="anos_version_priorities"
        )
    with vc2:
        max_versions = st.slider("Nombre de versions", 3, 40, 12, key="anos_version_max")
    with vc3:
        include_no_version = st.checkbox("Inclure « Sans version »", value=False, key="anos_version_none")
    with vc4:
        version_barmode = st.radio("Barres", ["Empilées", "Groupées"], key="anos_version_barmode")

    def _version_chart(kind: str, title: str, key: str) -> None:
        data = compute_anomalies_by_version(anos_df, config, kind=kind)
        if data.empty:
            return st.info("Aucune anomalie rattachée à une version pour cette sélection.")
        if chosen_priorities:
            data = data[data["Priorité"].isin(chosen_priorities)]
        if not include_no_version:
            data = data[data["Version"] != SANS_VERSION]
        if data.empty:
            return st.info("Aucune anomalie à afficher avec ces filtres.")
        ordered = order_versions(data["Version"].unique().tolist(), version_dates)
        ordered_real = [v for v in ordered if v != SANS_VERSION][-max_versions:]
        ordered = ordered_real + ([SANS_VERSION] if SANS_VERSION in ordered else [])
        data = data[data["Version"].isin(ordered)]
        fig = px.bar(
            data,
            x="Version",
            y="Nombre",
            color="Priorité",
            color_discrete_map=PRIORITY_COLORS,
            barmode="stack" if version_barmode == "Empilées" else "group",
            category_orders={"Version": ordered},
            title=title,
        )
        fig.update_layout(yaxis_title="Nombre d'anomalies")
        st.plotly_chart(fig, width="stretch", key=key)
        totals = data.groupby("Version")["Nombre"].sum().reindex(ordered).dropna().astype(int)
        st.caption(
            "Total par version : " + " · ".join(f"{version} : {count}" for version, count in totals.items())
        )

    st.markdown("**Anomalies détectées dans la version**")
    if "Version détectée" not in anos_df.columns or anos_df["Version détectée"].notna().sum() == 0:
        st.info(
            "Aucune « version détectée » renseignée sur ces anomalies. Le champ « Affects Version/s » est "
            "peut-être vide, ou votre Jira utilise un autre champ : dans ce cas indiquez-le dans "
            "`workflow.yaml` (`detected_version_field: customfield_XXXXX`) puis rechargez les données."
        )
    else:
        _version_chart("detected", "Anomalies détectées par version et priorité", "anos_detected_by_version")

    st.markdown("**Anomalies corrigées dans la version**")
    _version_chart("fixed", "Anomalies corrigées par version et priorité", "anos_fixed_by_version")
    if not version_dates:
        st.caption(
            "ℹ️ Dates de sortie Jira non récupérées : les versions sont triées par numéro, pas par date."
        )

    st.divider()
