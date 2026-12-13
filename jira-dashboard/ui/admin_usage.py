"""
ui/admin_usage.py
=================
Administration — Onglet « Utilisation » : emplacement des données, pages consultées.
Déplacé tel quel depuis vues/10_Administration.py (allègement du fichier, aucun changement d'affichage).
"""

from __future__ import annotations

import streamlit as st

from services.usage import counting_since, reset_usage, usage_table


def render_usage_tab() -> None:
    # ---------------------------------------------------------------------
    # Emplacement des données enregistrées
    # ---------------------------------------------------------------------
    st.subheader("📁 Vos données enregistrées")
    from services.paths import app_data_dir as _data_dir
    _dd = _data_dir()
    if _dd is not None:
        st.markdown(f"Dossier : `{_dd}`")
        st.caption(
            "Dernier chargement des tickets, objectifs et saisies de sprint, maturité, chiffres figés, filtres "
            "enregistrés, commentaires du comité, compteur de pages. Ce dossier est HORS du dossier de "
            "l'application : une mise à jour (nouveau zip, dossier remplacé) ne l'efface pas. Pour en changer, "
            "définissez APP_DATA_DIR dans .env."
        )
    else:
        st.warning("Le dossier de votre profil n'est pas accessible en écriture : les données restent dans le "
                   "dossier de l'application (config/ et cache/). Copiez-les avant une mise à jour, ou "
                   "définissez APP_DATA_DIR dans .env.")

    st.divider()

    # ---------------------------------------------------------------------
    # Pages consultées
    # ---------------------------------------------------------------------
    st.subheader("📈 Pages consultées")
    st.caption(
        "Compteur local (fichier usage_stats.json, rien n'est envoyé à l'extérieur) : une vue = l'arrivée "
        "sur une page. Au bout de quelques semaines, il montre quelles pages servent vraiment."
    )
    _usage = usage_table()
    if _usage.empty:
        st.caption("Aucune vue enregistrée pour le moment.")
    else:
        st.caption(f"Comptage depuis le {counting_since() or '?'}.")
        st.dataframe(_usage, width="stretch", hide_index=True)
        if st.button("Remettre le compteur à zéro", key="usage_reset"):
            reset_usage()
            st.rerun()
