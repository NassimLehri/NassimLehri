"""
ui/admin_config.py
==================
Administration — Onglet « Configuration » : cohérence de workflow.yaml, statuts détectés, statuts métier, configuration avancée.
Déplacé tel quel depuis vues/10_Administration.py (allègement du fichier, aucun changement d'affichage).
"""

from __future__ import annotations

import streamlit as st

from services.config_checks import ATTENTION, ERREUR, INFO, check_workflow_config, findings_table
from services.errors import report
from services.jira_client import JiraAPIError, JiraClient, JiraConfig, JiraConfigError
from ui.admin_advanced import render_advanced_config


def render_config_tab() -> None:
    from services.metrics import load_workflow_config, save_workflow_config, validate_status_mapping   # relu à chaque affichage (comme l'ancienne page)
    # ---------------------------------------------------------------------
    # Cohérence de workflow.yaml
    # ---------------------------------------------------------------------
    st.subheader("🧪 Cohérence de workflow.yaml")
    st.caption(
        "Une incohérence de configuration ne fait pas planter l'application : elle fausse les "
        "indicateurs sans prévenir. Ces contrôles relisent workflow.yaml (et, si des tickets sont "
        "chargés, les comparent aux statuts réellement rencontrés). Corrigez le fichier puis rechargez "
        "la page : les contrôles sont refaits à chaque affichage."
    )
    try:
        _findings = check_workflow_config(load_workflow_config(), st.session_state.get("tickets_df"))
    except Exception as exc:
        st.error(f"Contrôles impossibles : {report('Administration : contrôles de workflow.yaml', exc)}")
        _findings = None
    if _findings is not None:
        _blocking = [f for f in _findings if f.niveau in (ERREUR, ATTENTION)]
        _infos = [f for f in _findings if f.niveau == INFO]
        if _blocking:
            _nb_err = sum(f.niveau == ERREUR for f in _blocking)
            st.warning(
                f"{_nb_err} erreur(s) et {len(_blocking) - _nb_err} point(s) d'attention : "
                "les indicateurs concernés sont faux ou douteux tant qu'ils ne sont pas corrigés."
            )
            st.dataframe(findings_table(_blocking), width="stretch", hide_index=True)
        else:
            st.success("✅ Aucune incohérence détectée dans workflow.yaml.")
        if st.session_state.get("tickets_df") is None:
            st.caption("Chargez les tickets depuis l'Accueil pour vérifier aussi les statuts cités contre les données.")
        elif _infos:
            with st.expander(f"ℹ️ {len(_infos)} clé(s) citent des statuts jamais rencontrés dans les tickets chargés"):
                st.caption(
                    "Faute de frappe probable si le projet et le type concernés sont chargés ; sinon (statut "
                    "d'un autre projet, libellé générique comme « Done »), rien à faire."
                )
                st.dataframe(findings_table(_infos), width="stretch", hide_index=True)
        else:
            st.caption("✅ Tous les statuts cités dans les phases existent dans les tickets chargés.")

    st.divider()

    # ---------------------------------------------------------------------
    # Statuts détectés
    # ---------------------------------------------------------------------
    st.subheader("📋 Statuts détectés")
    issues = st.session_state.get("issues")
    if issues:
        try:
            config = JiraConfig.from_env()
            client = JiraClient(config)
            detected = client.list_detected_statuses(issues)
            st.write(f"{len(detected)} statut(s) détecté(s) dans les tickets chargés :")
            st.dataframe({"Statut": detected}, width="stretch", hide_index=True)

            # -----------------------------------------------------------------
            # Vérification du mapping configuré vs statuts réellement détectés
            # -----------------------------------------------------------------
            st.markdown("#### ✅ Vérification du mapping des statuts")
            st.caption(
                "Un statut configuré qui ne correspond à AUCUN statut détecté rend "
                "vide le KPI correspondant pour **tous** les tickets (ex: colonnes "
                "'Analyse (j)', 'Tests (j)'... vides sur le Dashboard)."
            )

            current_workflow_config = load_workflow_config()
            current_mapping = current_workflow_config.get("status_mapping", {})
            checks = validate_status_mapping(current_mapping, detected)

            problems = [c for c in checks if not c["found"]]

            st.dataframe(
                [
                    {
                        "Rôle": c["role"],
                        "Configuré": c["configured"],
                        "Trouvé ?": "✅" if c["found"] else "❌",
                        "Suggestion": c["suggestion"] or "—",
                    }
                    for c in checks
                ],
                width="stretch",
                hide_index=True,
            )

            if not problems:
                st.success("Tous les statuts configurés correspondent à des statuts réellement détectés. 🎉")
            else:
                st.warning(
                    f"{len(problems)} statut(s) configuré(s) ne correspondent à aucun statut détecté : "
                    + ", ".join(f"**{c['role']}** (`{c['configured']}`)" for c in problems)
                )
                confident_fixes = {
                    c["role"]: c["suggestion"]
                    for c in problems
                    if c.get("suggestion")
                }
                if confident_fixes and st.button(
                    "🔧 Corriger automatiquement (accents/casse/espaces)", type="primary"
                ):
                    current_mapping.update(confident_fixes)
                    current_workflow_config["status_mapping"] = current_mapping
                    save_workflow_config(current_workflow_config)
                    st.success(
                        "Mapping corrigé : "
                        + ", ".join(f"{role} → `{val}`" for role, val in confident_fixes.items())
                        + ". Rechargez les données pour appliquer."
                    )
        except JiraConfigError:
            st.info("Configuration Jira indisponible pour lister les statuts.")
    else:
        st.info("Aucun ticket chargé pour le moment. Chargez les données depuis la page d'accueil.")

    st.divider()

    # ---------------------------------------------------------------------
    # Configuration des statuts métier
    # ---------------------------------------------------------------------
    st.subheader("🛠️ Configuration des statuts métier")
    st.caption(
        "Ajustez le mapping si les noms de statuts de votre instance Jira diffèrent "
        "de ceux définis par défaut dans `config/workflow.yaml`."
    )

    workflow_config = load_workflow_config()
    mapping = workflow_config.get("status_mapping", {})

    st.markdown(
        "Le champ Sprint est un champ personnalisé Jira dont l'identifiant "
        "(`customfield_XXXXX`) **varie selon chaque instance** : la valeur configurée par "
        "défaut ci-dessous (`customfield_10004`) a été identifiée pour votre instance, mais "
        "si vous changez de projet ou d'instance Jira, ce numéro peut très bien correspondre "
        "à un tout autre champ (Version, etc.). Utilisez le détecteur ci-dessous en cas de doute."
    )

    if st.button("🔎 Détecter automatiquement le champ Sprint"):
        try:
            config = JiraConfig.from_env()
            client = JiraClient(config)
            candidates = client.list_candidate_sprint_fields()
            if not candidates:
                st.warning(
                    "Aucun champ ressemblant à un Sprint n'a été trouvé sur cette instance. "
                    "Votre projet n'utilise peut-être pas Jira Software / les Sprints."
                )
            else:
                st.success(f"{len(candidates)} champ(s) candidat(s) trouvé(s) :")
                st.dataframe(
                    [
                        {
                            "ID à utiliser": c["id"],
                            "Nom du champ": c["name"],
                            "Détection fiable (schéma technique Sprint)": "✅" if c["certain"] else "⚠️ (par nom uniquement)",
                        }
                        for c in candidates
                    ],
                    width="stretch",
                    hide_index=True,
                )
                # Pré-sélectionne le premier candidat fiable (ou le premier trouvé)
                best = next((c for c in candidates if c["certain"]), candidates[0])
                st.session_state["detected_sprint_field"] = best["id"]
                st.info(
                    f"Champ pré-rempli ci-dessous : **{best['id']}** ({best['name']}). "
                    "Vérifiez la liste ci-dessus si plusieurs candidats apparaissent, puis "
                    "enregistrez la configuration."
                )
        except JiraConfigError as exc:
            st.error(f"❌ Configuration incomplète : {exc}")
        except JiraAPIError as exc:
            st.error(f"❌ {exc}")
        except Exception as exc:
            st.error(f"❌ Erreur inattendue : {exc}")

    st.markdown("")

    with st.expander("🔬 Voir la valeur brute renvoyée par Jira pour le champ Sprint configuré"):
        st.caption(
            "Utile si le Sprint reste vide malgré la détection automatique : ceci affiche "
            "exactement ce que Jira renvoie pour le champ actuellement configuré, sur "
            "quelques tickets récents."
        )
        if st.button("Afficher les valeurs brutes"):
            try:
                config = JiraConfig.from_env()
                client = JiraClient(config)
                current_sprint_field = st.session_state.get(
                    "detected_sprint_field", workflow_config.get("sprint_field", "customfield_10004")
                )
                sample_issues = client.fetch_issues(
                    max_results=5,
                    page_size=5,
                    fields=["summary", current_sprint_field],
                )
                if not sample_issues:
                    st.warning("Aucun ticket récupéré pour l'échantillon.")
                else:
                    for issue in sample_issues:
                        raw_value = (issue.get("fields") or {}).get(current_sprint_field)
                        st.write(f"**{issue.get('key')}** — champ `{current_sprint_field}` :")
                        st.json(raw_value if raw_value is not None else "null (aucune valeur)")
            except JiraConfigError as exc:
                st.error(f"❌ Configuration incomplète : {exc}")
            except JiraAPIError as exc:
                st.error(f"❌ {exc}")
            except Exception as exc:
                st.error(f"❌ Erreur inattendue : {exc}")

    st.divider()

    st.markdown(
        "Le champ Story Points est lui aussi un champ personnalisé Jira "
        "(`customfield_XXXXX`) propre à chaque instance. Contrairement au Sprint, il n'a "
        "pas de type technique distinctif : la détection se base sur le **nom** du champ "
        "(\"Story Points\", \"Story point estimate\"...), donc à confirmer visuellement."
    )

    if st.button("🔎 Détecter automatiquement le champ Story Points"):
        try:
            config = JiraConfig.from_env()
            client = JiraClient(config)
            sp_candidates = client.list_candidate_story_points_fields()
            if not sp_candidates:
                st.warning(
                    "Aucun champ contenant \"story point\" dans son nom n'a été trouvé sur "
                    "cette instance. Vérifiez le nom exact utilisé chez vous."
                )
            else:
                st.success(f"{len(sp_candidates)} champ(s) candidat(s) trouvé(s) :")
                st.dataframe(
                    [{"ID à utiliser": c["id"], "Nom du champ": c["name"]} for c in sp_candidates],
                    width="stretch",
                    hide_index=True,
                )
                best_sp = sp_candidates[0]
                st.session_state["detected_story_points_field"] = best_sp["id"]
                st.info(
                    f"Champ pré-rempli ci-dessous : **{best_sp['id']}** ({best_sp['name']}). "
                    "Vérifiez la liste ci-dessus si plusieurs candidats apparaissent."
                )
        except JiraConfigError as exc:
            st.error(f"❌ Configuration incomplète : {exc}")
        except JiraAPIError as exc:
            st.error(f"❌ {exc}")
        except Exception as exc:
            st.error(f"❌ Erreur inattendue : {exc}")

    st.divider()

    with st.form("status_mapping_form"):
        new_mapping = {}
        cols = st.columns(2)
        labels = {
            "open": "OPEN",
            "prise_en_compte": "Prise en compte",
            "analyse_metier": "Analyse Métier",
            "analyse_technique": "Analyse Technique",
            "go_pour_dev": "Go pour Dev",
            "en_cours_de_dev": "En cours de Dev",
            "livre": "Livré",
            "en_test": "En Test",
            "approuve": "Approuvé",
            "ferme": "Fermé",
            "en_attente_info": "En attente Info",
        }
        keys = list(labels.keys())
        for i, key in enumerate(keys):
            col = cols[i % 2]
            new_mapping[key] = col.text_input(labels[key], value=mapping.get(key, ""), key=f"map_{key}")

        sprint_field = st.text_input(
            "Champ personnalisé Jira pour le Sprint",
            value=st.session_state.get(
                "detected_sprint_field", workflow_config.get("sprint_field", "customfield_10004")
            ),
        )

        story_points_field = st.text_input(
            "Champ personnalisé Jira pour le Story Points",
            value=st.session_state.get(
                "detected_story_points_field", workflow_config.get("story_points_field", "") or ""
            ),
        )

        submitted = st.form_submit_button("💾 Enregistrer la configuration", type="primary")
        if submitted:
            workflow_config["status_mapping"] = new_mapping
            workflow_config["sprint_field"] = sprint_field
            workflow_config["story_points_field"] = story_points_field
            save_workflow_config(workflow_config)
            st.success("✅ Configuration enregistrée dans config/workflow.yaml. Rechargez les données pour l'appliquer.")

    st.divider()

    render_advanced_config(issues)
