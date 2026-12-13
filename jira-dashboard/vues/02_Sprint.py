"""
vues/02_Sprint.py
====================
Rapports de sprint : committed vs completed, burndown, spillover, velocity
au fil des sprints, anomalies pendant le sprint, célérité normalisée par
jour de dev, capacité idéale suggérée.

Les saisies manuelles (objectif atteint, jours-développeur, célérité de
référence) sont regroupées dans un encart replié en bas de page : le
contenu principal (les vraies données du sprint) reste visible sans avoir
à faire défiler trois formulaires d'abord.

Voir services/sprint.py pour la note méthodologique sur l'approximation
"engagé au démarrage vs ajouté en cours de route".
"""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from services.estimation_stability import compute_reestimation_table
from services.flow import compute_percentiles
from services.filters import render_filters
from services.metrics import build_trend_alert, load_workflow_config
from services.formatting import fmt_days
from services.sprint import (
    build_burndown,
    build_capacity_table,
    save_capacities_bulk,
    build_goal_achievement_trend,
    compute_goal_achievement_rolling_rate,
    build_sprint_directory,
    clear_celerite_reference,
    compute_average_celerity,
    compute_average_velocity,
    compute_sprint_anomalies,
    compute_sprint_comparison,
    compute_sprint_kpis,
    compute_suggested_capacity,
    compute_velocity_trend,
    find_retro_outliers,
    get_celerite_references,
    get_goal_achievement,
    get_team_capacity_days,
    resolve_celerite_for_target,
    save_celerite_reference,
    save_goal_achievement,
    save_team_capacity_days,
)

st.title("🏃 Rapport de Sprint")
st.caption(
    "Engagé / terminé, reste à faire (burndown), reports (spillover) et vélocité — pour un sprint "
    "sélectionné et à travers le temps."
)

if st.session_state.get("tickets_df") is None:
    st.warning("Aucune donnée chargée. Retournez à la page d'accueil pour charger les tickets Jira.")
    st.stop()

df = st.session_state["tickets_df"]
issues = st.session_state.get("issues") or []
config = load_workflow_config()
sprint_field = config.get("sprint_field", "customfield_10004")

filtered_df = render_filters(df)
if filtered_df.empty:
    st.info("Aucun ticket ne correspond aux filtres sélectionnés.")
    st.stop()

# Restreint aussi les issues brutes (nécessaires à build_sprint_directory)
# au même périmètre que les filtres, pour que les sprints détectés et
# leurs dates/objectifs reflètent uniquement la sélection filtrée (ex: si
# on filtre sur Équipe=Backend, un sprint n'apparaît que s'il contient au
# moins un ticket Backend).
filtered_keys = set(filtered_df["Ticket"])
filtered_issues = [issue for issue in issues if issue.get("key") in filtered_keys]

sprint_directory = build_sprint_directory(filtered_issues, sprint_field)

if sprint_directory.empty:
    st.info(
        "Aucun sprint détecté dans les tickets chargés. Vérifiez que le champ Sprint "
        "(`sprint_field` dans config/workflow.yaml) est correctement configuré — voir "
        "la page Administration (onglet « Configuration ») pour le détecter automatiquement."
    )
    st.stop()

# =======================================================================
# Sélecteur de sprint
# =======================================================================
sprint_names = list(sprint_directory["Sprint"])
default_index = len(sprint_names) - 1  # dernier sprint (le plus récent) par défaut

selected_sprint = st.selectbox("Sprint", options=sprint_names, index=default_index)

kpis = compute_sprint_kpis(filtered_df, sprint_directory, selected_sprint, config)
sprint_info = kpis["sprint_info"]

if sprint_info is None or kpis["nb_tickets"] == 0:
    st.info("Aucun ticket trouvé pour ce sprint.")
    st.stop()

# Calculée une fois ici (utilisée par plusieurs sections : capacité
# suggérée plus haut sur la page, puis détail de la velocity plus bas).
velocity = compute_velocity_trend(filtered_df, sprint_directory, config)
velocity_moyenne = compute_average_velocity(velocity, sprint_directory)
avg_celerite = compute_average_celerity(velocity, sprint_directory)
existing_goal = get_goal_achievement(selected_sprint)

# =======================================================================
# Informations du sprint
# =======================================================================
st.subheader(f"📋 {selected_sprint}")

info_col1, info_col2, info_col3, info_col4 = st.columns(4)
info_col1.metric("État", sprint_info.get("État") or "—")

date_debut = sprint_info.get("Date début")
date_fin = sprint_info.get("Date fin")
info_col2.metric("Date début", date_debut.strftime("%d/%m/%Y") if pd.notna(date_debut) else "—")
info_col3.metric("Date fin", date_fin.strftime("%d/%m/%Y") if pd.notna(date_fin) else "—")
info_col4.metric("Tickets", kpis["nb_tickets"])

if sprint_info.get("Objectif"):
    st.info(f"🎯 **Objectif du sprint** : {sprint_info['Objectif']}")

# Badge compact (lecture seule) — la saisie/modification se fait dans
# l'encart "Saisies manuelles" tout en bas de page, pour ne pas encombrer
# le haut de page d'un formulaire avant même d'arriver aux vraies données.
if existing_goal is not None:
    badge = "✅ Atteint" if existing_goal["atteint"] else "❌ Non atteint"
    st.caption(f"Objectif renseigné : {badge} (voir/modifier tout en bas de page)")

# =======================================================================
# Comparaison vs sprints précédents
# =======================================================================
FENETRE_COMPARAISON = 3
comparison = compute_sprint_comparison(velocity, sprint_directory, selected_sprint, window=FENETRE_COMPARAISON)
if comparison["nb_sprints_reference"] > 0:
    nb_ref = comparison["nb_sprints_reference"]
    st.markdown(f"**Comparaison vs les {nb_ref} sprint(s) clôturé(s) précédent(s)**")
    comp_cols = st.columns(3)
    labels_comp = {
        "SP terminés": ("SP terminés", "{:.1f}"),
        "Nb tickets terminés": ("Tickets terminés", "{:.0f}"),
        "Célérité (pts/j-dev)": ("Célérité (pts/j-dev)", "{:.2f}"),
    }
    for col, (metric_key, (label, fmt)) in zip(comp_cols, labels_comp.items()):
        m = comparison["metriques"][metric_key]
        valeur = m["valeur_actuelle"]
        if valeur is None:
            col.metric(label, "—")
            continue
        delta_txt = f"{m['delta_pct']:+.0f}%" if m["delta_pct"] is not None else (
            f"{m['delta']:+.1f}" if m["delta"] is not None else None
        )
        col.metric(label, fmt.format(valeur), delta=delta_txt)
    st.caption(
        f"Référence = moyenne des {nb_ref} sprint(s) clôturé(s) juste avant celui-ci (jamais le "
        "sprint lui-même, ni un sprint postérieur même clôturé depuis)."
    )
    for metric_key, label, unite in [
        ("SP terminés", "SP terminés", ""),
        ("Célérité (pts/j-dev)", "Célérité", " pts/j-dev"),
    ]:
        alerte = build_trend_alert(
            label,
            {**comparison["metriques"][metric_key], "nb_periodes_reference": nb_ref},
            higher_is_better=True,
            unite=unite,
            unite_periode="sprint",
        )
        if alerte:
            st.warning(alerte)
elif selected_sprint in set(velocity["Sprint"]):
    st.caption("Pas de sprint clôturé antérieur disponible pour une comparaison (début de l'historique).")

st.divider()

# =======================================================================
# Committed vs Completed
# =======================================================================
st.subheader("Engagé / terminé (Story Points)")
st.caption(
    "D'après l'historique du champ Sprint de chaque ticket, comme le rapport de sprint de Jira : "
    "« engagé » = dans le sprint à son démarrage ; « ajouté » = entré en cours de route ; "
    "terminé / non terminé = selon le statut à la fin du sprint, pour les tickets encore dans le sprint."
)

c1, c2, c3, c4 = st.columns(4)
c1.metric("SP engagés au démarrage", kpis["sp_engage"])
c2.metric("SP ajoutés en cours de route", kpis["sp_ajoute"])
c3.metric("SP terminés", kpis["sp_termine"])
c4.metric("SP non terminés (spillover)", kpis["sp_non_termine"])
if kpis.get("nb_retire"):
    st.caption(
        f"↩️ {kpis['nb_retire']} ticket(s) retiré(s) du sprint avant sa fin ({kpis['sp_retire']} SP) : "
        "comptés dans les engagés / ajoutés, mais ni terminés ni non terminés pour ce sprint."
    )

c5, c6, c7, c8 = st.columns(4)
c5.metric(
    "SP non commencés",
    kpis["sp_non_commence"],
    help="Distinct de \"non terminé\" : le développement n'a jamais démarré (pas juste en cours).",
)
c6.metric("Tickets non commencés", kpis["nb_non_commence"])
c7.metric(
    "Jours ouvrés",
    kpis["jours_ouvres"] if kpis["jours_ouvres"] is not None else "—",
    help="Jours calendaires ouvrés (lun-ven) entre le début et la fin/clôture du sprint — ne reflète PAS la disponibilité réelle de l'équipe (absences, temps partiel).",
)
c8.metric(
    "Jours-développeur",
    kpis["jours_dev_disponibles"] if kpis["jours_dev_disponibles"] is not None else "—",
    help="Total de jours-développeur saisi dans l'encart 'Saisies manuelles' tout en bas de page. Vide tant qu'il n'a pas été renseigné pour ce sprint.",
)

cel_col1, cel_col2 = st.columns(2)
cel_col1.metric(
    "Célérité (pts / jour-développeur)",
    f"{kpis['celerite_points_jour_dev']:.2f}" if kpis["celerite_points_jour_dev"] is not None else "—",
    help="Story Points terminés / jours-développeur saisis. Comparable d'un sprint à l'autre même si la taille de l'équipe change.",
)
cel_col2.metric(
    "Célérité (tickets / jour-développeur)",
    f"{kpis['celerite_tickets_jour_dev']:.2f}" if kpis["celerite_tickets_jour_dev"] is not None else "—",
    help="Tickets terminés / jours-développeur saisis.",
)

if kpis["celerite_points_jour_dev"] is None:
    st.caption(
        "⚠️ Célérité par jour-développeur non calculable : renseignez les jours-développeur "
        "dans l'encart \"Saisies manuelles\" tout en bas de page."
    )

fig = go.Figure()
fig.add_trace(go.Bar(name="Engagés au démarrage", x=["Story Points"], y=[kpis["sp_engage"]]))
fig.add_trace(go.Bar(name="Ajoutés en cours de route", x=["Story Points"], y=[kpis["sp_ajoute"]]))
fig.add_trace(go.Bar(name="Non commencés", x=["Terminés / en cours / non commencés"], y=[kpis["sp_non_commence"]]))
fig.add_trace(
    go.Bar(
        name="En cours (démarrés, non terminés)",
        x=["Terminés / en cours / non commencés"],
        y=[round(kpis["sp_non_termine"] - kpis["sp_non_commence"], 1)],
    )
)
fig.add_trace(go.Bar(name="Terminés", x=["Terminés / en cours / non commencés"], y=[kpis["sp_termine"]]))
fig.update_layout(barmode="stack", title="Répartition des Story Points", yaxis_title="Story Points")
st.plotly_chart(fig, width="stretch", key="committed_completed_chart")

st.divider()

# =======================================================================
# Capacité idéale suggérée (pour le sprint sélectionné)
# =======================================================================
st.subheader("📐 Capacité idéale suggérée")
st.caption(
    "Célérité (moyenne glissante sur les 5 derniers sprints clôturés, ou référence "
    "manuelle si définie en bas de page) multipliée par le temps disponible de CE sprint — "
    "répond à \"combien de points/tickets prendre ?\" à partir du rythme réel déjà observé, "
    "plutôt qu'à la louche."
)

celerite_resolue = resolve_celerite_for_target(selected_sprint, sprint_directory, avg_celerite)
capacite = compute_suggested_capacity(celerite_resolue, kpis["jours_ouvres"], kpis["jours_dev_disponibles"])

if capacite["capacite_points_suggeree"] is None and capacite["capacite_tickets_suggeree"] is None:
    st.info(
        "Pas assez de sprints clôturés récents avec une célérité calculable pour suggérer "
        "une capacité (nécessite au moins un sprint terminé, parmi les 5 derniers, avec des "
        "jours ouvrés et des Story Points renseignés)."
    )
else:
    st.caption(f"Méthode utilisée : célérité par {capacite['methode']} — source : {celerite_resolue['source']}.")

    cap_col1, cap_col2, cap_col3, cap_col4 = st.columns(4)
    cap_col1.metric(
        "Célérité utilisée (pts/j-dev)",
        f"{celerite_resolue['celerite_points_jour_dev']:.2f}" if celerite_resolue["celerite_points_jour_dev"] is not None else "—",
    )
    cap_col2.metric(
        "Célérité utilisée (tickets/j-dev)",
        f"{celerite_resolue['celerite_tickets_jour_dev']:.2f}" if celerite_resolue["celerite_tickets_jour_dev"] is not None else "—",
    )
    cap_col3.metric(
        "Capacité suggérée (points)",
        f"{capacite['capacite_points_suggeree']:.1f}" if capacite["capacite_points_suggeree"] is not None else "—",
    )
    cap_col4.metric(
        "Capacité suggérée (tickets)",
        f"{capacite['capacite_tickets_suggeree']:.1f}" if capacite["capacite_tickets_suggeree"] is not None else "—",
    )

st.divider()

# =======================================================================
# Burndown
# =======================================================================
st.subheader("Reste à faire (burndown)")

burndown = build_burndown(filtered_df, sprint_directory, selected_sprint)

if not burndown.empty:
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(x=burndown["Date"], y=burndown["SP restants (réel)"], name="Réel", mode="lines+markers")
    )
    fig.add_trace(
        go.Scatter(
            x=burndown["Date"],
            y=burndown["SP restants (idéal)"],
            name="Idéal",
            mode="lines",
            line=dict(dash="dash", color="gray"),
        )
    )
    fig.update_layout(title="Burndown du sprint", xaxis_title="Date", yaxis_title="Story Points restants")
    st.plotly_chart(fig, width="stretch", key="burndown_chart")
else:
    st.info(
        "Burndown non calculable : dates de sprint ou Story Points manquants pour ce sprint."
    )

st.divider()

# =======================================================================
# Spillover — tickets non terminés
# =======================================================================
st.subheader("Reports (spillover) — tickets non terminés")

tickets_non_termines = kpis["tickets_non_termines"]
if not tickets_non_termines.empty:
    display_cols = [
        c
        for c in ["Ticket", "Type", "Résumé", "Statut", "Story Points", "Assigné", "Priorité"]
        if c in tickets_non_termines.columns
    ]
    st.dataframe(tickets_non_termines[display_cols], width="stretch", hide_index=True)
else:
    st.success("✅ Aucun ticket non terminé — le sprint est complet.")

st.divider()

# =======================================================================
# Anomalies pendant le sprint
# =======================================================================
st.subheader("Anomalies pendant ce sprint")
anos = compute_sprint_anomalies(filtered_df, selected_sprint)
c1, c2 = st.columns(2)
c1.metric("Anomalies créées", anos["creees"])
c2.metric("Anomalies fermées", anos["fermees"])

st.divider()

# =======================================================================
# Prévisibilité — Cycle Time du sprint
# =======================================================================
st.subheader("Prévisibilité du sprint (Cycle Time)")

sprint_tickets = kpis["tickets_sprint"]
if "Cycle Time (j)" in sprint_tickets.columns:
    cycle_valid = sprint_tickets.dropna(subset=["Cycle Time (j)"])
    if not cycle_valid.empty:
        percentiles = compute_percentiles(cycle_valid["Cycle Time (j)"])
        cols = st.columns(4)
        for col, p in zip(cols, [50, 70, 85, 95]):
            val = percentiles.get(p)
            col.metric(f"P{p}", fmt_days(val))
    else:
        st.info("Pas de Cycle Time calculable pour les tickets de ce sprint.")

st.divider()

# =======================================================================
# Assistant rétro — tickets à examiner
# =======================================================================
st.subheader("🔍 Points à examiner en rétro")
st.caption(
    "Tickets de ce sprint dont le Cycle Time dépasse le P85 HISTORIQUE (calculé sur "
    "l'ensemble des tickets filtrés, pas seulement ce sprint — un échantillon de sprint est "
    "souvent trop petit pour un percentile fiable). Des candidats naturels pour la question "
    "\"qu'est-ce qui explique ce délai inhabituel ?\", pas un jugement automatique."
)

outliers = find_retro_outliers(sprint_tickets, filtered_df, percentile=85)
if outliers.empty:
    st.success("✅ Aucun ticket de ce sprint ne dépasse significativement le rythme habituel.")
else:
    st.dataframe(outliers, width="stretch", hide_index=True)

st.divider()

# =======================================================================
# Stabilité des estimations pendant le développement
# =======================================================================
st.subheader("📏 Tickets ré-estimés plusieurs fois pendant le dev")
st.caption(
    "Tickets de ce sprint dont l'estimation (Story Points) a changé au moins 2 fois ENTRE "
    "le début et la fin du développement — un changement d'estimation avant le démarrage "
    "(affinage normal du backlog) n'est pas compté ici. Signal utile en rétro : une "
    "instabilité fréquente pendant le développement traduit souvent un découpage initial "
    "trop grossier, ou une US mal cadrée avant son démarrage."
)

reestimated = compute_reestimation_table(issues, sprint_tickets, config)
if reestimated.empty:
    st.success("✅ Aucun ticket de ce sprint n'a été ré-estimé plusieurs fois pendant le développement.")
else:
    st.dataframe(reestimated, width="stretch", hide_index=True)

st.markdown("**Liste complète : estimation avant / après le développement**")
st.caption(
    "Tous les tickets de ce sprint ré-estimés AU MOINS UNE FOIS pendant le développement "
    "(contrairement au tableau ci-dessus, limité à 2 changements ou plus) — pour voir "
    "simplement où en était l'estimation au début du dev et où elle a fini, même pour un "
    "seul changement."
)

reestimated_all = compute_reestimation_table(issues, sprint_tickets, config, min_changes=1)
if reestimated_all.empty:
    st.success("✅ Aucun ticket de ce sprint n'a été ré-estimé pendant le développement.")
else:
    st.dataframe(
        reestimated_all[["Ticket", "Résumé", "Estimation au début du dev", "Estimation finale", "Nb changements pendant le dev"]],
        width="stretch",
        hide_index=True,
    )

st.divider()

# =======================================================================
# Velocity au fil des sprints
# =======================================================================
st.subheader("Velocity au fil des sprints")

if not velocity.empty:
    st.caption(
        "La moyenne ne porte que sur les sprints **clôturés** (les sprints actif et "
        "futurs n'ont pas de résultat final et fausseraient la moyenne à la baisse s'ils "
        "étaient inclus)."
    )
    if velocity_moyenne is None:
        st.warning(
            "Aucun sprint clôturé détecté (ni par l'état Jira, ni par une date de fin déjà "
            "passée) — vérifiez le champ Sprint de votre instance Jira ci-dessous."
        )
        with st.expander("🔬 Diagnostic : états et dates de sprint détectés"):
            st.dataframe(
                sprint_directory[["Sprint", "État", "Date début", "Date fin", "Date clôture"]],
                width="stretch",
                hide_index=True,
            )
    st.metric(
        "Velocity moyenne (sprints clôturés)",
        f"{velocity_moyenne:.1f} SP/sprint" if velocity_moyenne is not None else "—",
    )

    fig = go.Figure()
    fig.add_trace(go.Bar(x=velocity["Sprint"], y=velocity["SP terminés"], name="SP terminés"))
    fig.add_trace(go.Bar(x=velocity["Sprint"], y=velocity["SP total"] - velocity["SP terminés"], name="SP non terminés"))
    if velocity_moyenne is not None:
        fig.add_hline(
            y=velocity_moyenne,
            line_dash="dash",
            line_color="red",
            annotation_text=f"Moyenne (clôturés) = {velocity_moyenne:.1f}",
        )
    fig.update_layout(barmode="stack", title="Velocity par sprint", yaxis_title="Story Points")
    st.plotly_chart(fig, width="stretch", key="velocity_chart")

    st.dataframe(velocity, width="stretch", hide_index=True)
else:
    st.info("Pas assez de données pour la velocity.")

st.divider()

# =======================================================================
# Tendance : objectifs de sprint atteints
# =======================================================================
st.subheader("🎯 Tendance des objectifs de sprint")

goal_trend = build_goal_achievement_trend(sprint_directory)

if goal_trend.empty:
    st.info(
        "Aucune saisie \"objectif atteint\" enregistrée pour l'instant — renseignez-le "
        "dans l'encart \"Saisies manuelles\" tout en bas de page pour ce sprint et les "
        "suivants afin de voir la tendance ici."
    )
else:
    FENETRE_OBJECTIF = 5
    goal_rolling = compute_goal_achievement_rolling_rate(goal_trend, window=FENETRE_OBJECTIF)
    taux_atteint = round(goal_trend["Atteint"].mean() * 100, 1)
    taux_glissant = goal_rolling.iloc[-1]["Taux glissant (%)"]

    gcol1, gcol2 = st.columns(2)
    gcol1.metric("Taux global (tout l'historique renseigné)", f"{taux_atteint:.1f} %")
    gcol2.metric(
        f"Taux glissant ({min(FENETRE_OBJECTIF, len(goal_trend))} derniers sprints renseignés)",
        f"{taux_glissant:.1f} %",
        delta=round(taux_glissant - taux_atteint, 1),
        help="Le delta compare le taux RÉCENT au taux global : un delta négatif signale une "
        "dégradation qui pourrait être masquée par un bon historique ancien.",
    )

    fig = px.bar(
        goal_trend,
        x="Sprint",
        y=[1] * len(goal_trend),
        color=goal_trend["Atteint"].map({True: "Atteint", False: "Non atteint"}),
        color_discrete_map={"Atteint": "#2ca02c", "Non atteint": "#d62728"},
        title="Objectif atteint par sprint",
        labels={"y": "", "color": "Statut"},
    )
    fig.update_yaxes(visible=False)
    fig.add_trace(
        go.Scatter(
            x=goal_rolling["Sprint"],
            y=goal_rolling["Taux glissant (%)"] / 100,
            name=f"Taux glissant ({FENETRE_OBJECTIF} derniers)",
            mode="lines+markers",
            yaxis="y2",
            line=dict(color="#1F4E79", width=3),
        )
    )
    fig.update_layout(
        yaxis2=dict(overlaying="y", side="right", range=[0, 1], tickformat=".0%", title="Taux glissant"),
        xaxis=dict(categoryorder="array", categoryarray=list(goal_trend["Sprint"])),
    )
    st.plotly_chart(fig, width="stretch", key="goal_achievement_trend_chart")

st.divider()

# =======================================================================
# Saisies manuelles (regroupées, repliées par défaut) — Jira ne trace
# aucune de ces trois informations : elles restent hors du contenu
# principal pour ne pas encombrer le haut de page, mais restent
# facilement accessibles ici en une seule fois.
# =======================================================================
with st.expander("🗓️ Saisie groupée des jours-développeur (tous les sprints)"):
    st.caption(
        "Renseignez d'un coup les jours-développeur (total réel de l'équipe, absences déduites) et l'effectif "
        "de chaque sprint. Les cellules vides ne modifient rien ; la célérité par jour-développeur se recalcule "
        "après enregistrement."
    )
    capacity_table = build_capacity_table(velocity)
    if capacity_table.empty:
        st.info("Aucun sprint à saisir.")
    else:
        edited = st.data_editor(
            capacity_table,
            hide_index=True,
            width="stretch",
            disabled=["Sprint", "État", "SP terminés", "Nb tickets terminés"],
            column_config={
                "Jours-développeur": st.column_config.NumberColumn(min_value=0.0, step=0.5, format="%.1f"),
                "Nb développeurs": st.column_config.NumberColumn(min_value=0, step=1),
            },
            key="capacity_bulk_editor",
        )
        if st.button("💾 Enregistrer les jours-développeur", key="capacity_bulk_save"):
            n_changed = save_capacities_bulk(edited)
            st.success(f"{n_changed} sprint(s) mis à jour." if n_changed else "Aucune modification à enregistrer.")
            if n_changed:
                st.rerun()

with st.expander("✏️ Saisies manuelles de ce sprint (objectif, jours-développeur, référence de célérité)"):
    # --- Objectif atteint ---
    st.markdown("**L'objectif de ce sprint a-t-il été atteint ?**")
    st.caption(
        "Jugement d'équipe, pas une donnée Jira — saisie manuelle conservée pour suivre la "
        "tendance dans le temps (l'équipe atteint-elle ses objectifs de plus en plus souvent ?)."
    )

    goal_col1, goal_col2 = st.columns([1, 2])
    with goal_col1:
        default_choice = "Non renseigné"
        if existing_goal is not None:
            default_choice = "Oui" if existing_goal["atteint"] else "Non"
        choice = st.radio(
            "Statut",
            ["Non renseigné", "Oui", "Non"],
            index=["Non renseigné", "Oui", "Non"].index(default_choice),
            key=f"goal_choice_{selected_sprint}",
            horizontal=True,
        )
    with goal_col2:
        commentaire = st.text_input(
            "Commentaire (optionnel)",
            value=existing_goal.get("commentaire", "") if existing_goal else "",
            key=f"goal_comment_{selected_sprint}",
        )

    if choice != "Non renseigné" and st.button("💾 Enregistrer l'objectif", key=f"goal_save_{selected_sprint}"):
        save_goal_achievement(selected_sprint, choice == "Oui", commentaire)
        st.success("✅ Enregistré.")
        st.rerun()

    if existing_goal:
        st.caption(f"Dernière saisie : {existing_goal['date_saisie']}")

    st.divider()

    # --- Jours-développeur ---
    st.markdown("**Combien de jours-développeur au total sur ce sprint ?**")
    st.caption(
        "Jira ne trace pas cette information — nécessaire pour calculer une célérité par "
        "jour-développeur (et non par jour calendaire seul), comparable même si la taille de "
        "l'équipe change d'un sprint à l'autre. Saisissez le TOTAL réel (ex: \"5 personnes "
        "mais 2 jours de congés cumulés\" → 23 jours-développeur, pas 5 × 10 = 50), pas un "
        "nombre de développeurs à multiplier."
    )

    existing_capacity = get_team_capacity_days(selected_sprint)
    team_col1, team_col2 = st.columns([1, 3])
    with team_col1:
        jours_dev_input = st.number_input(
            "Jours-développeur au total",
            min_value=0.0,
            value=float(existing_capacity or 0.0),
            step=0.5,
            key=f"team_capacity_{selected_sprint}",
        )
    with team_col2:
        st.write("")
        st.write("")
        if jours_dev_input > 0 and st.button("💾 Enregistrer les jours-développeur", key=f"team_capacity_save_{selected_sprint}"):
            save_team_capacity_days(selected_sprint, jours_dev_input)
            st.success("✅ Enregistré.")
            st.rerun()

    st.divider()

    # --- Célérité de référence ---
    st.markdown("**Célérité de référence pour les sprints futurs**")
    st.caption(
        "Utile juste après un changement d'équipe important, quand l'historique récent ne "
        "reflète plus le rythme réel : fixe une célérité de départ à utiliser à partir du "
        "sprint choisi ci-dessous (inclus), SANS modifier la célérité déjà calculée des "
        "sprints passés (toujours visible, inchangée, dans le tableau \"Velocity au fil des "
        "sprints\" plus haut). Plusieurs références peuvent coexister : chacune reste valable "
        "sur sa propre fenêtre (de son sprint de départ jusqu'au sprint juste avant la "
        "référence suivante) — en ajouter une nouvelle plus tard ne modifie jamais la "
        "suggestion déjà donnée pour les sprints couverts par une référence antérieure."
    )

    existing_references = get_celerite_references()
    if existing_references:
        st.markdown("*Références actuellement enregistrées :*")
        order = list(sprint_directory["Sprint"]) if not sprint_directory.empty else []
        sorted_refs = sorted(
            existing_references,
            key=lambda r: order.index(r["sprint_depart"]) if r["sprint_depart"] in order else len(order),
        )
        for ref in sorted_refs:
            rc1, rc2 = st.columns([5, 1])
            with rc1:
                tickets_part = (
                    f", {ref['celerite_tickets_jour_dev']} tickets/j-dev"
                    if ref.get("celerite_tickets_jour_dev")
                    else ""
                )
                st.write(
                    f"À partir de **{ref['sprint_depart']}** : **{ref['celerite_points_jour_dev']} pts/j-dev**"
                    f"{tickets_part} (saisie le {ref['date_saisie']})"
                )
            with rc2:
                if st.button("🗑️", key=f"clear_ref_{ref['sprint_depart']}", help="Retirer cette référence"):
                    clear_celerite_reference(ref["sprint_depart"])
                    st.success("✅ Référence retirée.")
                    st.rerun()

    st.markdown("*Ajouter ou mettre à jour une référence :*")
    ref_col1, ref_col2, ref_col3 = st.columns(3)
    with ref_col1:
        ref_sprint = st.selectbox("Sprint de départ", sprint_names, key="ref_sprint_depart")
    with ref_col2:
        ref_pts = st.number_input("Célérité de référence (pts/j-dev)", min_value=0.0, step=0.1, key="ref_celerite_pts")
    with ref_col3:
        ref_tickets = st.number_input("Célérité de référence (tickets/j-dev)", min_value=0.0, step=0.1, key="ref_celerite_tickets")

    if ref_pts > 0 and st.button("💾 Enregistrer cette référence"):
        save_celerite_reference(ref_sprint, ref_pts, ref_tickets if ref_tickets > 0 else None)
        st.success("✅ Référence enregistrée.")
        st.rerun()
