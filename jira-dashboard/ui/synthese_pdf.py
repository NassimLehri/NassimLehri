"""
ui/synthese_pdf.py
==================
Bouton « Télécharger la synthèse (PDF) » : un-pager Dashboard (Cycle Time, Lead Time, anomalies), DORA
(4 indicateurs) et dernier sprint, calculés sur la sélection FILTRÉE (barre latérale), filtres actifs
rappelés dans le PDF. Déplacé de l'Accueil (où il ignorait les filtres) vers la page Dashboard.
"""

from __future__ import annotations

from typing import Any, Dict, List

import pandas as pd
import streamlit as st

from services.errors import report
from services.export_report import build_synthese_pdf
from services.jira_client import get_app_name


def _contents(df: pd.DataFrame, config: Dict[str, Any], issues: List[dict]):
    from services.dora import change_failure_rate, delivery_days, lead_time_for_change, mttr
    from services.metrics import build_kpi_summary
    from services.sprint import build_sprint_directory, compute_sprint_kpis

    kpis = build_kpi_summary(df, config)
    livraisons, ltc, mttr_res, cfr = delivery_days(df, config), lead_time_for_change(df), mttr(df, config), \
        change_failure_rate(df, config)
    dora = {"jours_livraison": livraisons["jours_livraison"], "tickets_livres": livraisons["nb_tickets"],
            "cycle_time_moyen": ltc["moyenne_j"], "resolution_anomalies_moyenne": mttr_res["moyenne_j"],
            "retours_dev_pct": cfr.get("taux_pct")}
    sprint_kpis, sprint_name = None, None
    try:
        directory = build_sprint_directory(issues, config.get("sprint_field", "customfield_10004"))
        if not directory.empty:
            sprint_name = directory.iloc[-1]["Sprint"]
            sprint_kpis = compute_sprint_kpis(df, directory, sprint_name, config)
            if not sprint_kpis.get("nb_tickets"):
                sprint_kpis, sprint_name = None, None
    except Exception as exc:
        report("Synthèse PDF : sprint", exc)
    return kpis, dora, sprint_kpis, sprint_name


def render_synthese_pdf_button(df: pd.DataFrame, config: Dict[str, Any], issues: List[dict]) -> None:
    def build() -> bytes:
        kpis, dora, sprint_kpis, sprint_name = _contents(df, config, issues)
        return build_synthese_pdf(app_name=get_app_name(), kpis=kpis, dora=dora, sprint_kpis=sprint_kpis,
                                  sprint_name=sprint_name,
                                  filtre_resume=st.session_state.get("active_filters_summary") or "aucun")
    st.download_button(
        "📥 Télécharger la synthèse (PDF)", data=build, on_click="ignore", key="dashboard_synthese_pdf",
        file_name=f"synthese_{get_app_name().lower().replace(' ', '_')}.pdf", mime="application/pdf",
        help="Un-pager Dashboard, DORA et dernier sprint, calculé sur la sélection filtrée (barre latérale) ; "
             "les filtres actifs sont rappelés dans le PDF.",
    )
