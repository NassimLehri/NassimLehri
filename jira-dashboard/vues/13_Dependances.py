"""
vues/13_Dependances.py
=========================
Risque de dépendance entre tickets : quels tickets non terminés bloquent
le plus de travail en aval (chemin critique implicite), et quels tickets
sont actuellement au point mort. Voir services/dependencies.py.

Repose sur les liens Jira "bloque"/"est bloqué par" — ne montre quelque
chose que si votre équipe utilise ces liens de façon disciplinée dans
Jira (comme pour les liens d'anomalies sur la page Tests/Xray, le libellé
exact n'est jamais deviné, toujours confirmé via diagnostic).
"""

from __future__ import annotations

import plotly.express as px
import streamlit as st

from services.dependencies import build_blocking_links, compute_dependency_risk
from services.filters import render_filters
from services.metrics import load_workflow_config
from services.xray import list_detected_link_labels

st.title("🔗 Dépendances & Risques")
st.caption(
    "Tickets non terminés qui bloquent le plus de travail en aval (chemin critique "
    "implicite), et tickets actuellement au point mort — à partir des liens \"bloque\"/"
    "\"est bloqué par\" dans Jira."
)

if st.session_state.get("tickets_df") is None:
    st.warning("Aucune donnée chargée. Retournez à la page d'accueil pour charger les tickets Jira.")
    st.stop()

df = st.session_state["tickets_df"]
issues = st.session_state.get("issues") or []
config = load_workflow_config()

blocking_link_labels = config.get("blocking_link_labels", [])

with st.expander("🔬 Libellés de liens détectés sur vos tickets"):
    st.caption(
        "Le libellé exact du lien de blocage varie selon votre instance Jira (souvent \"is "
        "blocked by\", mais pas garanti). Voici tous les libellés réellement rencontrés dans "
        "vos tickets — identifiez le bon et renseignez-le dans `blocking_link_labels` "
        "(config/workflow.yaml)."
    )
    detected = list_detected_link_labels(issues)
    if detected:
        st.write(", ".join(f"`{label}`" for label in detected))
    else:
        st.info("Aucun lien détecté dans les tickets chargés.")

if not blocking_link_labels:
    st.info(
        "`blocking_link_labels` n'est pas configuré (config/workflow.yaml) — aucun risque de "
        "dépendance ne peut être calculé sans savoir quel libellé Jira représente \"est "
        "bloqué par\". Consultez l'encart ci-dessus pour identifier le bon libellé, puis :\n\n"
        "```yaml\nblocking_link_labels:\n  - is blocked by\n```"
    )
    st.stop()

filtered_df = render_filters(df)
if filtered_df.empty:
    st.info("Aucun ticket ne correspond aux filtres sélectionnés.")
    st.stop()

# Les liens sont extraits depuis les issues BRUTES (issuelinks, pas encore
# dans tickets_df), puis le calcul de risque est restreint aux tickets
# présents dans filtered_df — un lien vers un ticket exclu par les filtres
# est ignoré plutôt que d'afficher un risque incomplet.
blocking_links = build_blocking_links(issues, blocking_link_labels)
risk = compute_dependency_risk(blocking_links, filtered_df, config)

blocked_df = risk["blocked"]
blockers_df = risk["blockers"]

if blocked_df.empty:
    st.success(
        "✅ Aucun blocage actif détecté dans la sélection filtrée actuelle (soit aucun lien "
        "de blocage entre tickets encore ouverts, soit `blocking_link_labels` ne correspond "
        "à aucun lien réel — vérifiez l'encart de diagnostic ci-dessus)."
    )
    st.stop()

# =======================================================================
# Vue d'ensemble
# =======================================================================
st.subheader("Vue d'ensemble")

c1, c2, c3 = st.columns(3)
c1.metric("Tickets actuellement bloqués", len(blocked_df))
c2.metric("Tickets bloqueurs distincts", len(blockers_df))
c3.metric(
    "Bloqueur le plus critique",
    f"{blockers_df.iloc[0]['Bloqueur']} ({blockers_df.iloc[0]['Nb tickets bloqués']} tickets)"
    if not blockers_df.empty
    else "—",
)

st.divider()

# =======================================================================
# Bloqueurs les plus risqués
# =======================================================================
st.subheader("🎯 Bloqueurs les plus risqués")
st.caption(
    "Tickets NON TERMINÉS qui bloquent le plus de travail en aval — s'ils dérapent, tout ce "
    "qu'ils bloquent dérape avec eux. Un candidat naturel à prioriser, pas un jugement "
    "automatique sur pourquoi ils sont bloqués."
)

fig = px.bar(
    blockers_df.head(15),
    x="Nb tickets bloqués",
    y="Bloqueur",
    orientation="h",
    color="Équipe" if blockers_df["Équipe"].notna().any() else None,
    hover_data=["Résumé", "Statut", "Épic"],
    title="Top bloqueurs (tickets non terminés)",
)
fig.update_layout(yaxis={"categoryorder": "total ascending"}, yaxis_title="")
st.plotly_chart(fig, width="stretch", key="dependances_blockers_chart")

st.dataframe(blockers_df, width="stretch", hide_index=True)

st.divider()

# =======================================================================
# Tickets actuellement bloqués
# =======================================================================
st.subheader("🚧 Tickets actuellement bloqués")
st.caption("Travail au point mort : ne peut pas avancer tant que son bloqueur ne l'est pas.")
st.dataframe(blocked_df, width="stretch", hide_index=True)
