"""
vues/15_Requetes_Personnalisees.py
=====================================
Compte et trace l'évolution dans le temps de n'importe quel sous-ensemble
de tickets défini par une requête JQL — mécanisme volontairement GÉNÉRIQUE
(configurable par instance, pas un filtre pré-défini comme "Composant" ou
"Label") car ce qui identifie un ticket "tech" (ou toute autre catégorie
ad hoc) varie d'un projet à l'autre et ne peut pas être deviné par l'app :
un Label ici, un Composant là, une combinaison de champs ailleurs.

Contrairement au reste de l'app (qui travaille sur le DataFrame déjà
chargé en mémoire), cette page lance un appel Jira SÉPARÉ et À LA DEMANDE
pour chaque requête (pas automatique au chargement) : une requête JQL
arbitraire peut être coûteuse sur un serveur partagé, mieux vaut que ce
soit une action délibérée. Le résultat est gardé en mémoire de session
(pas de rechargement Jira à chaque interaction sur la page), jusqu'à ce
que l'utilisateur clique sur "Rafraîchir".
"""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import streamlit as st

from services.jira_client import JiraAPIError, JiraClient, JiraConfig, JiraConfigError
from services.custom_queries import build_jql, definitions
from services.metrics import load_workflow_config

st.title("🔎 Requêtes personnalisées")
st.caption(
    "Compte et trace l'évolution dans le temps de n'importe quel sous-ensemble de tickets, "
    "défini par une requête JQL que vous configurez vous-même — utile pour une catégorie "
    "propre à votre organisation (ex: tickets « tech » parmi les Task) qu'aucun filtre "
    "pré-défini de l'app ne peut deviner."
)

GRANULARITES = {"Jour": "D", "Semaine": "W", "Mois": "ME", "Trimestre": "QE", "Année": "YE"}
FIELDS = ["summary", "issuetype", "status", "created", "resolutiondate", "project"]

config = load_workflow_config()
queries = config.get("custom_ticket_queries") or {}

if not queries:
    st.info(
        "Aucune requête configurée. Ajoutez-en dans `config/workflow.yaml` :\n\n"
        "```yaml\n"
        "custom_ticket_queries:\n"
        "  Tickets tech:            # une définition par projet Jira\n"
        "    LIMU: 'issuetype = Task AND labels = tech'\n"
        "    LIVE: 'issuetype = Task'\n"
        "```\n\n"
        "Ou une requête JQL complète en texte : `Tickets tech: 'project = LIMU AND labels = tech'`.\n\n"
        "**Mettez le JQL entre guillemets** si possible (surtout s'il contient un `:`, qui a un "
        "sens spécial en YAML et casserait silencieusement la configuration sans guillemets). La "
        "requête doit être **complète et autonome** (incluez vous-même le projet si besoin, ex: "
        "`project = LIMU AND ...`) : elle n'hérite PAS automatiquement des filtres de la barre "
        "latérale ni du périmètre de chargement de l'Accueil, puisqu'elle interroge Jira "
        "séparément, à la demande."
    )
    st.stop()

nom_choisi = st.selectbox("Requête à afficher", list(queries.keys()), key="custom_query_select")
per_project = definitions(queries[nom_choisi])
jql = build_jql(queries[nom_choisi])
if per_project:
    # La définition dépend du projet Jira : on l'affiche projet par projet.
    st.markdown("**Définition par projet**")
    st.dataframe(pd.DataFrame({"Projet": list(per_project), "Critère JQL": list(per_project.values())}),
                 hide_index=True, width="stretch")
    with st.expander("Requête complète envoyée à Jira"):
        st.code(jql, language="sql")
else:
    st.code(jql, language="sql")

state_key = f"custom_query_result::{nom_choisi}"
bouton_label = "🔄 Rafraîchir cette requête" if state_key in st.session_state else "▶️ Lancer cette requête"

if st.button(bouton_label, key="custom_query_run"):
    try:
        jira_config = JiraConfig.from_env()
        with st.spinner("Interrogation de Jira…"):
            issues = JiraClient(jira_config).search_by_jql(jql, fields=FIELDS, max_results=5000)
        st.session_state[state_key] = issues
        # Sans ce rerun explicite, le libellé du bouton ("Lancer" ->
        # "Rafraîchir") ne se mettrait à jour qu'au PROCHAIN rerun
        # indépendant : bouton_label est calculé plus haut dans CE MÊME
        # script, avant que session_state ne soit rempli par ce bloc.
        st.rerun()
    except (JiraConfigError, JiraAPIError) as exc:
        st.error(f"Impossible d'exécuter cette requête : {exc}")

issues = st.session_state.get(state_key)
if issues is None:
    st.info("Cliquez sur « Lancer cette requête » pour récupérer les tickets correspondants.")
    st.stop()

if not issues:
    st.warning("0 ticket ne correspond à cette requête. Vérifiez le JQL (une coquille y est peut-être glissée).")
    st.stop()

rows = []
for issue in issues:
    fields = issue.get("fields") or {}
    created = fields.get("created")
    closed = fields.get("resolutiondate")
    rows.append(
        {
            "Ticket": issue.get("key"),
            "Projet": (fields.get("project") or {}).get("key") or str(issue.get("key", "")).split("-")[0],
            "Résumé": fields.get("summary"),
            "Type": (fields.get("issuetype") or {}).get("name"),
            "Statut": (fields.get("status") or {}).get("name"),
            "Date création": pd.to_datetime(created).tz_localize(None) if created else pd.NaT,
            "Date fermeture": pd.to_datetime(closed).tz_localize(None) if closed else pd.NaT,
        }
    )
df = pd.DataFrame(rows)

st.metric("Nombre total de tickets correspondants", len(df))
projets = sorted(df["Projet"].dropna().unique())
if len(projets) > 1:
    # Définition différente selon le projet : un chiffre par projet, et filtre pour n'en voir qu'un.
    cols = st.columns(len(projets))
    for col, projet in zip(cols, projets):
        col.metric(projet, int((df["Projet"] == projet).sum()),
                   help=f"Critère : {per_project.get(projet)}" if per_project and projet in per_project else None)
    choix = st.multiselect("Projets", projets, key="custom_query_projects", placeholder="Tous les projets")
    if choix:
        df = df[df["Projet"].isin(choix)]

granularite = st.radio(
    "Granularité de l'évolution dans le temps",
    list(GRANULARITES.keys()),
    index=2,
    horizontal=True,
    key="custom_query_granularite",
)
freq = GRANULARITES[granularite]

trend = (
    df.dropna(subset=["Date création"])
    .groupby(["Projet", pd.Grouper(key="Date création", freq=freq)])
    .size()
    .reset_index(name="Nb tickets créés")
    .rename(columns={"Date création": "Période"})
)
if trend.empty:
    st.info("Pas de date de création exploitable pour tracer une évolution dans le temps.")
else:
    fig = px.bar(trend, x="Période", y="Nb tickets créés", color="Projet",
                 title=f"« {nom_choisi} » créés, par {granularite.lower()} et par projet")
    st.plotly_chart(fig, width="stretch", key="custom_query_trend_chart")

st.dataframe(
    df[["Ticket", "Projet", "Résumé", "Type", "Statut", "Date création", "Date fermeture"]],
    width="stretch",
    hide_index=True,
)
