"""
ui/admin_advanced.py
===================
Administration > Configuration : « Configuration avancée » (diagnostic en lecture seule et extraits YAML).
Déplacé tel quel depuis ui/admin_config.py (allègement, aucun changement d'affichage).
"""

from __future__ import annotations

import streamlit as st
import yaml

from services.errors import report
from services.jira_client import JiraClient
from services.status_diagnostics import (
    compute_project_coverage,
    find_terminated_without_resolution,
    find_uncited_statuses,
    find_unclassified_final_statuses,
)
from services.team_diagnostics import diagnose_team_aliases, list_team_names, unmatched_aliases


def _table_snippet(config, key, value):
    from services.status_table import table_snippet
    return table_snippet(config, key, value)


def render_advanced_config(issues) -> None:
    from services.metrics import load_workflow_config   # relu à chaque affichage
    # ---------------------------------------------------------------------
    # Configuration avancée : diagnostic en lecture seule + snippets YAML
    # ---------------------------------------------------------------------
    st.subheader("🧩 Configuration avancée (workflow.yaml)")
    st.caption(
        "Ces réglages restent édités directement dans `config/workflow.yaml` (structures "
        "imbriquées, décisions de configuration initiale plutôt que d'usage quotidien — voir "
        "le README pour le détail du raisonnement). Cette section donne de la **visibilité** "
        "sur les valeurs actuelles et **génère le texte YAML exact** à copier-coller, sans "
        "modifier le fichier automatiquement."
    )

    advanced_config = load_workflow_config()
    ADVANCED_KEYS = [
        "issue_types",
        "dev_start_status",
        "dev_end_status",
        "test_start_status",
        "test_end_status",
        "closing_statuses",
        "deployment_statuses",
        "cancelled_statuses",
        "rollback_transitions",
        "defect_link_labels",
        "test_link_labels",
        "sprint_field_by_project",
        "story_points_field_by_project",
    ]

    team_field_check = advanced_config.get("team_field")
    tickets_df_check = st.session_state.get("tickets_df")

    with st.expander("🔬 Vérifier la résolution de \"Équipe\" avec vos données réelles"):
        st.caption(
            "Pour un échantillon de vos tickets chargés, compare la valeur BRUTE renvoyée par "
            "Jira pour team_field avec l'Équipe RÉSOLUE par l'application — pour confirmer avec "
            "vos propres données que c'est bien le nom de l'équipe qui est utilisé, pas le nom "
            "du projet."
        )
        if not team_field_check:
            st.info(
                "Aucun `team_field` configuré dans workflow.yaml — dans ce cas, \"Équipe\" vaut "
                "systématiquement le Projet Jira, c'est le comportement normal (voir la section "
                "Multi-projets/multi-équipes du README)."
            )
        elif not issues or tickets_df_check is None:
            st.info("Chargez des tickets depuis la page d'accueil pour voir cette vérification.")
        else:
            sample_size = min(20, len(issues))
            rows = []
            for issue in issues[:sample_size]:
                key = issue.get("key")
                if team_field_check in ("Composant", "Assigné"):
                    raw_value = "(dérivé d'une colonne déjà calculée, pas d'un champ Jira brut)"
                else:
                    raw_value = (issue.get("fields") or {}).get(team_field_check)
                resolved = tickets_df_check.loc[tickets_df_check["Ticket"] == key, "Équipe"]
                resolved_value = resolved.iloc[0] if not resolved.empty else "(non trouvé)"
                rows.append(
                    {
                        "Ticket": key,
                        f"Valeur brute ({team_field_check})": str(raw_value)[:80],
                        "Équipe résolue": resolved_value,
                    }
                )
            st.dataframe(rows, width="stretch", hide_index=True)
            st.caption(
                "⚠️ Si la colonne \"Équipe résolue\" affiche votre clé de projet Jira (ex: \"LIMU\") "
                "plutôt qu'un nom d'équipe alors que la valeur brute est bien renseignée, "
                "copiez une ligne de la valeur brute ci-dessus et partagez-la : le format renvoyé "
                "par votre instance diffère peut-être de ceux déjà gérés (value/name/title/"
                "displayName)."
            )

    with st.expander("🔗 Vérifier mes alias d'équipe (team_aliases)"):
        st.caption(
            "Compare les alias déclarés dans workflow.yaml avec les noms d'équipe RÉELLEMENT "
            "présents dans vos tickets. Un alias qui ne correspond à aucun nom de Jira n'a aucun "
            "effet et ne produit aucune erreur — c'est ici que ça se voit. Rappel du sens : la "
            "**clé** est le nom ACTUEL de l'équipe, les valeurs en dessous sont ses ANCIENS noms. "
            "La comparaison ignore la casse, les accents et les espaces en trop."
        )
        if tickets_df_check is None:
            st.info("Chargez des tickets depuis la page d'accueil pour voir cette vérification.")
        elif "_equipe_brute" not in tickets_df_check.columns:
            st.info("Rechargez les données depuis l'Accueil : elles datent d'avant l'ajout de cette vérification.")
        else:
            team_aliases_conf = advanced_config.get("team_aliases")
            if not team_aliases_conf:
                st.info(
                    "Aucun `team_aliases` configuré. Voici les noms d'équipe trouvés dans Jira — "
                    "recopiez l'orthographe exacte du nouveau nom (clé) et de l'ancien (valeur) :"
                )
            else:
                alias_diagnostic = diagnose_team_aliases(tickets_df_check, advanced_config)
                problems = unmatched_aliases(alias_diagnostic)
                if problems.empty:
                    st.success("✅ Tous les alias déclarés correspondent à des tickets.")
                else:
                    st.warning(f"{len(problems)} alias sans effet ou à vérifier (voir la colonne Diagnostic).")
                st.dataframe(alias_diagnostic, width="stretch", hide_index=True)
            st.markdown("**Noms d'équipe trouvés dans Jira**")
            st.dataframe(list_team_names(tickets_df_check, advanced_config), width="stretch", hide_index=True)

    with st.expander("📋 Couverture de la configuration par projet"):
        st.caption(
            "La configuration est COMMUNE à tous les projets chargés. Ce tableau montre, projet par projet, si elle "
            "leur convient : un pourcentage bas de dates de fermeture ou de durées de phase renseignées, des "
            "statuts finaux non classés ou des statuts cités nulle part indiquent qu'un workflow n'est pas "
            "couvert (voir aussi le renommage par projet : status_renames_by_project)."
        )
        if tickets_df_check is None:
            st.info("Chargez des tickets depuis la page d'accueil pour voir cette vérification.")
        else:
            st.dataframe(compute_project_coverage(tickets_df_check, advanced_config), width="stretch", hide_index=True)
            uncited = find_uncited_statuses(tickets_df_check, advanced_config)
            st.markdown("**Statuts présents dans vos tickets mais cités nulle part dans la configuration**")
            if uncited.empty:
                st.success("✅ Tous les statuts présents sont cités dans la configuration.")
            else:
                st.dataframe(uncited.head(25), width="stretch", hide_index=True)
            st.markdown("**À corriger à la source (Jira) : tickets terminés sans date de résolution**")
            if "_date_resolution" not in tickets_df_check.columns:
                st.info("Rechargez les données depuis l'Accueil : elles datent d'avant l'ajout de cette vérification.")
            else:
                sans_resolution = find_terminated_without_resolution(tickets_df_check, advanced_config)
                if sans_resolution.empty:
                    st.success("✅ Tous les tickets terminés ont une date de résolution.")
                else:
                    st.warning(
                        "Ces statuts sont déclarés « terminés » mais leurs tickets n'ont pas de résolution Jira : "
                        "ajouter une post-fonction « résolution » à la transition dans le workflow Jira ferait "
                        "coïncider l'app, Structure et vos exports. L'app, elle, doit contourner (voir "
                        "status_aliases.ferme)."
                    )
                    st.dataframe(sans_resolution, width="stretch", hide_index=True)

    with st.expander("🏁 Statuts finaux non classés (closing_statuses / cancelled_statuses)"):
        st.caption(
            "Statuts dont au moins 90 % des tickets ont une date de fermeture, mais absents de "
            "closing_statuses ET de cancelled_statuses. Un statut final oublié ne produit aucune erreur : ses "
            "tickets comptent comme OUVERTS (Aging WIP) et sont exclus des statistiques « tickets fermés »."
        )
        if tickets_df_check is None:
            st.info("Chargez des tickets depuis la page d'accueil pour voir cette vérification.")
        else:
            non_classes_admin = find_unclassified_final_statuses(tickets_df_check, advanced_config)
            if non_classes_admin.empty:
                st.success("✅ Tous les statuts de fin apparents sont classés (closing_statuses ou cancelled_statuses).")
            else:
                st.warning(f"{len(non_classes_admin)} statut(s) à classer : travail terminé -> `closing_statuses`, "
                           "annulé/rejeté -> `cancelled_statuses`.")
                st.dataframe(non_classes_admin, width="stretch", hide_index=True)
            st.markdown("**Configuration actuelle**")
            st.write({"closing_statuses": advanced_config.get("closing_statuses"),
                      "cancelled_statuses": advanced_config.get("cancelled_statuses")})

    with st.expander("👁️ Voir la configuration actuelle (lecture seule)"):
        for key in ADVANCED_KEYS:
            value = advanced_config.get(key)
            st.markdown(f"**`{key}`**")
            st.code(yaml.safe_dump({key: value}, allow_unicode=True, sort_keys=False), language="yaml")

    with st.expander("✨ Générateur de snippet YAML"):
        st.caption(
            "Remplissez le formulaire ci-dessous, copiez le snippet généré dans "
            "`config/workflow.yaml` (fusionnez-le à la main avec le contenu existant de la "
            "même clé s'il y en a déjà)."
        )

        target_key = st.selectbox("Clé à configurer", ADVANCED_KEYS, key="snippet_target_key")

        detected_statuses_for_snippet: list = []
        if issues:
            try:
                # Lecture des tickets déjà chargés : aucune connexion Jira nécessaire.
                detected_statuses_for_snippet = JiraClient.list_detected_statuses(issues)
            except Exception as exc:
                st.caption(f"Statuts détectés indisponibles ({report('Administration : statuts détectés', exc)}).")

        detected_types_for_snippet: list = []
        _tickets_df = st.session_state.get("tickets_df")
        if _tickets_df is not None and "Type" in _tickets_df.columns:
            detected_types_for_snippet = sorted(_tickets_df["Type"].dropna().unique().tolist())

        detected_projects_for_snippet: list = []
        if _tickets_df is not None and "Projet" in _tickets_df.columns:
            detected_projects_for_snippet = sorted(_tickets_df["Projet"].dropna().unique().tolist())

        snippet_yaml = None

        if target_key in ("dev_start_status", "dev_end_status", "test_start_status", "test_end_status"):
            col1, col2 = st.columns(2)
            with col1:
                snippet_type = (
                    st.selectbox("Type de ticket", detected_types_for_snippet, key="snippet_type")
                    if detected_types_for_snippet
                    else st.text_input("Type de ticket", key="snippet_type_text")
                )
            with col2:
                snippet_projet = st.selectbox(
                    "Projet (optionnel — clé composite \"Projet:Type\")",
                    ["(tous projets)"] + detected_projects_for_snippet,
                    key="snippet_projet",
                )
            snippet_statuses = (
                st.multiselect("Statut(s)", detected_statuses_for_snippet, key="snippet_statuses")
                if detected_statuses_for_snippet
                else [
                    s.strip()
                    for s in st.text_input("Statut(s), séparés par des virgules", key="snippet_statuses_text").split(",")
                    if s.strip()
                ]
            )
            if snippet_type and snippet_statuses:
                entry_key = f"{snippet_projet}:{snippet_type}" if snippet_projet != "(tous projets)" else snippet_type
                snippet_yaml = yaml.safe_dump({target_key: {entry_key: snippet_statuses}}, allow_unicode=True, sort_keys=False)
                existing_scoped = advanced_config.get(target_key)
                table_value = {**(existing_scoped if isinstance(existing_scoped, dict) else {}), entry_key: snippet_statuses}
                snippet_yaml = _table_snippet(advanced_config, target_key, table_value) or snippet_yaml

        elif target_key in ("closing_statuses", "deployment_statuses", "cancelled_statuses", "defect_link_labels", "test_link_labels"):
            existing = advanced_config.get(target_key) or []
            snippet_statuses = (
                st.multiselect(
                    "Statut(s)/libellé(s) — sélectionnez aussi les valeurs déjà présentes pour les conserver",
                    sorted(set(detected_statuses_for_snippet) | set(existing)),
                    default=existing,
                    key="snippet_list_values",
                )
                if detected_statuses_for_snippet
                else st.text_area(
                    "Une valeur par ligne", value="\n".join(existing), key="snippet_list_text"
                ).splitlines()
            )
            snippet_statuses = [s.strip() for s in snippet_statuses if s and s.strip()]
            if snippet_statuses:
                snippet_yaml = yaml.safe_dump({target_key: snippet_statuses}, allow_unicode=True, sort_keys=False)
                snippet_yaml = _table_snippet(advanced_config, target_key, snippet_statuses) or snippet_yaml

        elif target_key == "issue_types":
            group = st.selectbox(
                "Groupe", ["anomaly", "feature", "task", "test", "test_execution", "test_plan"], key="snippet_group"
            )
            type_to_add = (
                st.selectbox("Type de ticket à ajouter", detected_types_for_snippet, key="snippet_issue_type")
                if detected_types_for_snippet
                else st.text_input("Type de ticket à ajouter", key="snippet_issue_type_text")
            )
            if type_to_add:
                existing_group = (advanced_config.get("issue_types") or {}).get(group, [])
                merged = sorted(set(existing_group) | {type_to_add})
                snippet_yaml = yaml.safe_dump({"issue_types": {group: merged}}, allow_unicode=True, sort_keys=False)

        elif target_key == "rollback_transitions":
            col1, col2 = st.columns(2)
            with col1:
                from_status = (
                    st.selectbox("Statut de départ", detected_statuses_for_snippet, key="snippet_rb_from")
                    if detected_statuses_for_snippet
                    else st.text_input("Statut de départ", key="snippet_rb_from_text")
                )
            with col2:
                to_status = (
                    st.selectbox("Statut d'arrivée", detected_statuses_for_snippet, key="snippet_rb_to")
                    if detected_statuses_for_snippet
                    else st.text_input("Statut d'arrivée", key="snippet_rb_to_text")
                )
            if from_status and to_status:
                existing_rb = advanced_config.get("rollback_transitions") or []
                new_entry = {"from": from_status, "to": to_status}
                merged_rb = existing_rb + [new_entry] if new_entry not in existing_rb else existing_rb
                snippet_yaml = yaml.safe_dump({"rollback_transitions": merged_rb}, allow_unicode=True, sort_keys=False)

        elif target_key in ("sprint_field_by_project", "story_points_field_by_project"):
            col1, col2 = st.columns(2)
            with col1:
                snippet_projet_field = (
                    st.selectbox("Projet", detected_projects_for_snippet, key="snippet_field_projet")
                    if detected_projects_for_snippet
                    else st.text_input("Projet", key="snippet_field_projet_text")
                )
            with col2:
                snippet_field_id = st.text_input("ID du champ (customfield_XXXXX)", key="snippet_field_id")
            if snippet_projet_field and snippet_field_id:
                existing_map = advanced_config.get(target_key) or {}
                merged_map = {**existing_map, snippet_projet_field: snippet_field_id}
                snippet_yaml = yaml.safe_dump({target_key: merged_map}, allow_unicode=True, sort_keys=False)

        if snippet_yaml:
            if snippet_yaml.startswith("statuts:") or snippet_yaml.startswith("# Aucun"):
                st.caption("Cette liste est déduite de la table « statuts » de workflow.yaml : modifiez les lignes "
                           "ci-dessous dans la table (n'ajoutez pas l'ancienne clé, elle passerait devant la table).")
            st.code(snippet_yaml, language="yaml")
        else:
            st.info("Remplissez les champs ci-dessus pour générer le snippet.")
