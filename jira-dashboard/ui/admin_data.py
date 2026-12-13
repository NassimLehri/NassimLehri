"""
ui/admin_data.py
================
Administration — Onglet « Vérifier les données » : échantillon de vérification, inspection d'un ticket, complétude.
Déplacé tel quel depuis vues/10_Administration.py (allègement du fichier, aucun changement d'affichage).
"""

from __future__ import annotations

import streamlit as st

from services.completeness import completeness_table, missing_tickets
from services.field_inspector import (
    configured_field_report,
    environment_fields,
    field_history,
    find_issue,
    search_value,
)
from services.verification import sample_tickets, status_history, verification_table
from ui.date_columns import date_column_config, dates_as_text
from services.jira_client import JiraAPIError, JiraClient, JiraConfig, JiraConfigError


def render_data_tab() -> None:
    from services.metrics import load_workflow_config   # relu à chaque affichage (comme l'ancienne page)
    # ---------------------------------------------------------------------
    # Vérification des calculs sur un échantillon de tickets
    # ---------------------------------------------------------------------
    st.subheader("🔎 Vérifier les calculs sur quelques tickets")
    _tickets = st.session_state.get("tickets_df")
    if _tickets is None or _tickets.empty:
        st.caption("Chargez les tickets depuis l'Accueil pour tirer un échantillon.")
    else:
        st.caption(
            "Tirez quelques tickets au hasard, ouvrez-les dans Jira (onglet Historique) et vérifiez que les "
            "dates retenues ci-dessous correspondent. Dix tickets suffisent pour repérer un statut mal "
            "configuré. Les dates sont à l'heure locale de cet ordinateur, comme dans Jira."
        )
        v1, v2, v3, v4 = st.columns([2, 2, 1, 1])
        _types = v1.multiselect("Types", sorted(_tickets["Type"].dropna().unique()), key="verif_types")
        _projets = v2.multiselect("Projets", sorted(_tickets["Projet"].dropna().unique()), key="verif_projets")
        _n = v3.number_input("Tickets", min_value=1, max_value=50, value=10, key="verif_n")
        _closed = v4.checkbox("Terminés seulement", value=True, key="verif_closed")
        if st.button("🎲 Nouveau tirage", key="verif_reroll"):
            st.session_state["verif_seed"] = st.session_state.get("verif_seed", 0) + 1
        _sample = sample_tickets(_tickets, int(_n), st.session_state.get("verif_seed", 0),
                                 _types or None, _projets or None, _closed)
        try:
            _jira_url = JiraConfig.from_env().url
        except JiraConfigError:
            _jira_url = ""
        _table = verification_table(_sample, _jira_url)
        if not _jira_url:
            _table = _table.drop(columns=["Lien Jira"])  # pas d'URL Jira configurée : pas de lien à proposer
        if _table.empty:
            st.info("Aucun ticket ne correspond à ces critères.")
        else:
            st.dataframe(
                _table, width="stretch", hide_index=True,
                column_config={**date_column_config(_table),
                               "Lien Jira": st.column_config.LinkColumn("Lien Jira", display_text="Ouvrir")},
            )
            st.download_button("⬇️ Télécharger l'échantillon (CSV)",
                               dates_as_text(_table).to_csv(index=False, sep=";", decimal=",").encode("utf-8-sig"),
                               file_name="echantillon_verification.csv", mime="text/csv", key="verif_csv")
            _pick = st.selectbox("Historique des statuts lu par l'application", list(_sample["Ticket"]), key="verif_pick")
            _hist = status_history(_sample[_sample["Ticket"] == _pick].iloc[0])
            st.dataframe(_hist, width="stretch", hide_index=True, column_config=date_column_config(_hist))

    st.divider()

    # ---------------------------------------------------------------------
    # Inspection des champs d'un ticket
    # ---------------------------------------------------------------------
    st.subheader("🧬 Inspecter les champs d'un ticket")
    st.caption(
        "Pour comprendre un écart avec une requête ou un export Jira (ex. environnement « Recette » dans la "
        "requête mais « Production » dans le tableau de bord) : valeur brute du champ et libellé retenu, "
        "modifications dans l'historique, puis recherche du texte dans TOUS les champs Jira du ticket."
    )
    i1, i2 = st.columns(2)
    _key = i1.text_input("Ticket", placeholder="ex. LIMU-2232", key="inspect_key").strip().upper()
    _needle = i2.text_input("Texte à chercher", value="Recette", key="inspect_text")
    if _key:
        _config_now = load_workflow_config()
        _issue = find_issue(st.session_state.get("issues") or [], _key)
        _projet = _key.rsplit("-", 1)[0]
        _fields = environment_fields(_config_now, _projet)
        if _issue is None:
            st.caption("Ticket absent des données chargées : utilisez la recherche dans Jira ci-dessous.")
        else:
            st.markdown("**Champ(s) d'environnement : valeur brute et libellé retenu**")
            st.dataframe(configured_field_report(_issue, _fields), width="stretch", hide_index=True)
            _hist = field_history(_issue, _fields)
            st.markdown("**Modifications de l'environnement dans l'historique**")
            if _hist.empty:
                st.caption("Aucune modification enregistrée : la valeur n'a pas changé depuis la création du ticket.")
            else:
                st.dataframe(_hist, width="stretch", hide_index=True)
        if st.button(f"🔍 Chercher « {_needle} » dans tous les champs Jira de {_key}", key="inspect_live",
                     disabled=not _needle):
            try:
                _live = JiraClient(JiraConfig.from_env()).fetch_issue_all_fields(_key)
                _found = search_value(_live, _needle, _live.get("names") or {})
                if _found.empty:
                    st.info(f"« {_needle} » n'apparaît dans aucun champ ni dans l'historique de {_key}.")
                else:
                    st.dataframe(_found, width="stretch", hide_index=True)
                    st.caption(
                        "Si le texte se trouve dans un AUTRE champ que celui configuré, renseignez cet identifiant "
                        f"dans workflow.yaml (environment_field_by_project → {_projet}), puis rechargez les données."
                    )
            except JiraConfigError as exc:
                st.warning(f"Connexion Jira non configurée : {exc}")
            except JiraAPIError as exc:
                st.error(f"Jira a refusé la demande : {exc}")

    st.divider()

    # ---------------------------------------------------------------------
    # Complétude des données
    # ---------------------------------------------------------------------
    st.subheader("🧾 Complétude des données")
    if _tickets is None or _tickets.empty:
        st.caption("Chargez les tickets depuis l'Accueil pour mesurer la complétude.")
    else:
        st.caption(
            "Part des tickets où les champs utiles aux calculs sont renseignés (sous-tâches exclues). Un champ "
            "vide ne provoque pas d'erreur : il sort le ticket des indicateurs indiqués, sans prévenir."
        )
        _comp = completeness_table(_tickets)
        st.dataframe(
            _comp, width="stretch", hide_index=True,
            column_config={"% renseigné": st.column_config.ProgressColumn("% renseigné", min_value=0, max_value=100, format="%.0f %%")},
        )
        if not _comp.empty:
            c1, c2 = st.columns(2)
            _field = c1.selectbox("Voir les tickets où ce champ est vide", list(dict.fromkeys(_comp["Champ"])), key="comp_field")
            _scope = c2.selectbox("Projet", list(dict.fromkeys(_comp["Projet"])), key="comp_scope")
            _missing = missing_tickets(_tickets, _field, _scope)
            st.caption(f"{len(_missing)} ticket(s) sans « {_field} ».")
            if not _missing.empty:
                st.dataframe(_missing, width="stretch", hide_index=True)

    st.divider()

    # ---------------------------------------------------------------------
    # Qualité des historiques
    # ---------------------------------------------------------------------
    st.subheader("🩺 Qualité des historiques")
    if _tickets is None or _tickets.empty:
        st.caption("Chargez les tickets depuis l'Accueil pour contrôler les historiques.")
        return
    from services.history_quality import history_issues, history_summary, short_stays_share
    from services.workflow_config import exclude_cancelled
    _cfg = load_workflow_config()
    st.caption(
        "Tickets dont l'historique Jira fausse les délais, la VSM ou le flux, sans provoquer d'erreur : fermés "
        "sans passer par un statut de travail, réouverts, statuts enchaînés en rafale (régularisés après coup), "
        "priorité changée après le début (pour une anomalie : après le départ du délai), dates incohérentes, "
        "délai de correction quasi nul (moins de 15 min), environnement modifié. À corriger dans Jira ou à garder en tête en lisant les chiffres. Statuts absents de la "
        "configuration : onglet Configuration."
    )
    _scope_df = _tickets[~_tickets["Est sous-tâche"].fillna(False).astype(bool)] if "Est sous-tâche" in _tickets.columns else _tickets
    _issues = history_issues(_scope_df, _cfg)
    _short = short_stays_share(exclude_cancelled(_scope_df, _cfg), _cfg)
    q1, q2, q3 = st.columns(3)
    q1.metric("Tickets avec au moins un problème", f"{_issues['Ticket'].nunique()} / {len(_scope_df)}")
    q2.metric("Séjours de moins d'une heure", "—" if _short["part"] is None else f"{_short['part']:.0f} %",
              help=f"{_short['courts']} séjours sur {_short['sejours']} (hors statuts de fin) durent moins d'une "
                   "heure. Une part élevée signale des statuts enchaînés sans travail réel : les médianes de la "
                   "VSM et du temps par statut sont tirées vers zéro.")
    q3.metric("Réouverts", int((_issues["Problème"] == "Réouvert").sum()))
    st.dataframe(history_summary(_issues, len(_scope_df)), width="stretch", hide_index=True)
    if not _issues.empty:
        h1, h2 = st.columns(2)
        _pb = h1.multiselect("Problèmes", list(dict.fromkeys(_issues["Problème"])), key="hq_problems",
                             placeholder="Tous")
        _pj = h2.multiselect("Projets", sorted(_issues["Projet"].dropna().astype(str).unique()), key="hq_projects",
                             placeholder="Tous")
        _view = _issues
        if _pb:
            _view = _view[_view["Problème"].isin(_pb)]
        if _pj:
            _view = _view[_view["Projet"].astype(str).isin(_pj)]
        st.dataframe(_view, width="stretch", hide_index=True)
        st.download_button("⬇️ Exporter (CSV)", _view.to_csv(index=False, sep=";").encode("utf-8-sig"),
                           "qualite_historiques.csv", "text/csv", key="hq_csv")
