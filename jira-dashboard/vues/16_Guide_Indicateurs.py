"""
vues/16_Guide_Indicateurs.py
=============================
Fiche des indicateurs pour le comité : définition, calcul, limites et bonne
lecture de chaque indicateur (contenu : services/indicator_guide.py).
"""

from __future__ import annotations

import streamlit as st

from services.indicator_guide import full_guide, guide_markdown
from services.jira_client import get_app_name

st.title("📖 Guide des indicateurs")
st.caption(
    "Ce que mesure chaque indicateur, comment il est calculé (et avec quelles clés de workflow.yaml), "
    "ses limites et la bonne façon de le lire. À partager avec le comité pour éviter les malentendus."
)
st.download_button(
    "⬇️ Télécharger le guide (Markdown)",
    guide_markdown(get_app_name()).encode("utf-8"),
    file_name="guide_indicateurs.md",
    mime="text/markdown",
)

query = st.text_input("Rechercher un indicateur", placeholder="ex. Cycle Time, célérité, MTTR…", key="guide_query")

for section in full_guide():
    items = [
        item for item in section["items"]
        if not query or query.lower() in " ".join(item.values()).lower()
    ]
    if not items:
        continue
    st.subheader(section["section"])
    st.caption(section["intro"])
    for item in items:
        with st.expander(item["nom"], expanded=bool(query)):
            st.markdown(
                f"**Définition** : {item['definition']}\n\n"
                f"**Calcul** : {item['calcul']}\n\n"
                f"**Limites** : {item['limites']}\n\n"
                f"**Bonne lecture** : {item['lecture']}"
            )
