"""
services/exports.py
====================
Génère les exports Excel (feuilles KPIs / Tickets / DORA) et CSV
(tableau des tickets filtré) sous forme de bytes, prêts pour
st.download_button.
"""

from __future__ import annotations

from io import BytesIO
from typing import Any, Dict

import pandas as pd
import streamlit as st
from services.df_fingerprint import HASH_FUNCS

# Colonnes internes techniques à ne jamais exporter : TOUTE colonne dont le
# nom commence par "_" (convention de l'app pour les colonnes de travail, ex:
# _transitions, _equipe_brute). Auparavant une liste FIXE de noms, qui
# laissait fuiter dans les exports chaque nouvelle colonne interne ajoutée
# sans penser à la lister (cas de _equipe_brute, détecté par un test).
_INTERNAL_PREFIX = "_"


def clean_for_export(df: pd.DataFrame) -> pd.DataFrame:
    """
    Retire les colonnes internes (préfixées "_", utilisées ailleurs dans
    l'app mais jamais destinées à l'export) et neutralise les datetimes
    "timezone-aware" (non supportés par Excel).

    Fonction publique (pas seulement interne à ce module) : appelée
    AUSSI côté page, AVANT de passer le DataFrame aux fonctions d'export
    mises en cache (@st.cache_data) ci-dessous. Raison précise : la colonne
    interne "_transitions" contient de VRAIES listes Python (pas des
    chaînes), que le hachage rapide de Streamlit ne sait pas gérer — il
    bascule alors sur un hachage par pickling, plus lent, pour calculer la
    clé de cache. Nettoyer AVANT l'appel évite ce repli et garde le calcul
    de la clé de cache aussi rapide que possible.
    """
    clean = df.drop(columns=[c for c in df.columns if str(c).startswith(_INTERNAL_PREFIX)]).copy()
    # Excel ne supporte pas les datetimes "timezone-aware" : on les convertit
    # en naïfs (les valeurs restent correctes, seul le fuseau est retiré).
    for col in clean.columns:
        if pd.api.types.is_datetime64_any_dtype(clean[col]):
            try:
                clean[col] = clean[col].dt.tz_localize(None)
            except TypeError:
                pass  # déjà tz-naive
    return clean


@st.cache_data(hash_funcs=HASH_FUNCS, show_spinner="Génération du classeur Excel…")
def export_excel(
    tickets_df: pd.DataFrame,
    kpi_summary: Dict[str, Any],
    dora_df: pd.DataFrame,
) -> bytes:
    """
    Construit un classeur Excel avec 3 feuilles : KPIs, Tickets, DORA.

    Mis en cache (clé = contenu de tickets_df/kpi_summary/dora_df) : sans
    ça, cette fonction — et la sérialisation openpyxl qu'elle déclenche —
    s'exécuterait à CHAQUE interaction sur la page (changer un filtre,
    cliquer n'importe quoi), puisque son résultat est passé en argument
    `data=` à st.download_button(), qui doit être entièrement calculé
    AVANT que le bouton lui-même puisse s'afficher. Symptôme concret sans
    ce cache : le bouton d'export "met du temps à apparaître", à chaque
    rafraîchissement de la page, même sans intention d'exporter. Avec le
    cache, seul un changement RÉEL de filtres (donc de tickets_df)
    redéclenche le calcul ; les autres interactions réutilisent le
    résultat déjà calculé instantanément.
    """
    buffer = BytesIO()
    tickets_clean = clean_for_export(tickets_df)

    kpi_df = pd.DataFrame(
        [
            {"KPI": "Cycle Time moyen (j)", "Valeur": kpi_summary.get("cycle_time_moyen")},
            {"KPI": "Lead Time moyen (j)", "Valeur": kpi_summary.get("lead_time_moyen")},
            {"KPI": "Temps Analyse moyen (j)", "Valeur": kpi_summary.get("temps_analyse_moyen")},
            {
                "KPI": "Temps Développement moyen (j)",
                "Valeur": kpi_summary.get("temps_dev_moyen"),
            },
            {
                "KPI": "Temps Attente Info moyen (j)",
                "Valeur": kpi_summary.get("temps_attente_info_moyen"),
            },
            {
                "KPI": "Temps de Réaction moyen (j)",
                "Valeur": kpi_summary.get("temps_reaction_moyen"),
            },
            {"KPI": "Anomalies ouvertes", "Valeur": kpi_summary.get("anomalies_ouvertes")},
            {"KPI": "Anomalies fermées", "Valeur": kpi_summary.get("anomalies_fermees")},
        ]
    )

    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        kpi_df.to_excel(writer, sheet_name="KPIs", index=False)
        tickets_clean.to_excel(writer, sheet_name="Tickets", index=False)
        dora_df.to_excel(writer, sheet_name="DORA", index=False)

        for sheet_name, frame in (
            ("KPIs", kpi_df),
            ("Tickets", tickets_clean),
            ("DORA", dora_df),
        ):
            worksheet = writer.sheets[sheet_name]
            for i, col in enumerate(frame.columns, start=1):
                max_len = max([len(str(col))] + [len(str(v)) for v in frame[col].head(200)])
                worksheet.column_dimensions[worksheet.cell(row=1, column=i).column_letter].width = min(
                    max(12, max_len + 2), 50
                )

    buffer.seek(0)
    return buffer.getvalue()


@st.cache_data(hash_funcs=HASH_FUNCS, show_spinner="Génération du CSV…")
def export_csv(df: pd.DataFrame, sep: str = ";", decimal: str = ",") -> bytes:
    """
    Exporte un DataFrame (tableau filtré) au format CSV, avec des réglages
    pensés pour Excel en environnement français :
    - séparateur ';' (le ',' est réservé aux décimales en France, et Excel FR
      n'ouvre pas correctement un CSV séparé par des virgules : tout se
      retrouve dans une seule colonne) ;
    - décimales avec une virgule (',') plutôt qu'un point ;
    - BOM UTF-8 pour un affichage correct des accents dans Excel ;
    - une ligne d'en-tête "sep=;" reconnue nativement par Excel, qui force
      l'utilisation du bon séparateur même si les paramètres régionaux
      Windows diffèrent.
    """
    clean = clean_for_export(df)
    csv_body = clean.to_csv(index=False, sep=sep, decimal=decimal)
    return (f"sep={sep}\n{csv_body}").encode("utf-8-sig")
