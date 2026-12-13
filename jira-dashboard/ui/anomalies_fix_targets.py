"""
ui/anomalies_fix_targets.py
===========================
Section « Objectifs de délai de correction » (Tests / Xray > Détail anomalies). Déplacée telle quelle depuis
ui/anomalies_fix_delay.py.
"""

from __future__ import annotations


import plotly.express as px
import streamlit as st

from services.anomalies import compute_overdue_open, compute_target_compliance
from services.colors import PRIORITY_COLORS


def render_fix_targets(anos_df, config, _prio_options) -> None:
    """Objectifs de délai de correction."""
    # -------------------------------------------------------------
    # Objectifs de délai par priorité
    # -------------------------------------------------------------
    st.subheader("🎯 Objectifs de délai de correction")
    st.caption(
        "Part des anomalies corrigées **dans les temps** (délai « prête » → terminée ≤ objectif de leur "
        "priorité) et anomalies ouvertes qui dépassent déjà l'objectif (âge depuis « prête », à défaut "
        "depuis la création). Objectifs définis dans `anomaly_fix_targets_days` de workflow.yaml, "
        "ajustables ci-dessous pour une simulation (non enregistrée)."
    )
    cfg_targets = {str(k): float(v) for k, v in (config.get("anomaly_fix_targets_days") or {}).items()}
    if not cfg_targets:
        st.info(
            "Aucun objectif configuré. Exemple à ajouter dans `config/workflow.yaml` :\n\n"
            "```yaml\nanomaly_fix_targets_days:\n  Highest: 2\n  High: 5\n  Medium: 10\n  Low: 20\n```"
        )
    targets_ui: dict = {}
    with st.expander("Ajuster les objectifs (jours, 0 = pas d'objectif)", expanded=not cfg_targets):
        _present = _prio_options
        _cols = st.columns(max(len(_present), 1))
        for _c, _p in zip(_cols, _present):
            _default = next((v for k, v in cfg_targets.items() if k.strip().lower() == str(_p).strip().lower()), 0.0)
            _v = _c.number_input(str(_p), min_value=0.0, step=1.0, value=float(_default), key=f"anos_target_{_p}")
            if _v > 0:
                targets_ui[str(_p)] = float(_v)
    if targets_ui:
        compliance = compute_target_compliance(anos_df, targets_ui)
        if compliance.empty:
            st.info("Aucune anomalie corrigée avec un objectif défini dans cette sélection.")
        else:
            tc1, tc2 = st.columns([1.5, 1])
            with tc1:
                st.dataframe(compliance, width="stretch", hide_index=True)
            with tc2:
                fig_t = px.bar(compliance, x="Priorité", y="Dans les temps (%)", text="Dans les temps (%)",
                               color="Priorité", color_discrete_map=PRIORITY_COLORS,
                               title="Anomalies corrigées dans les temps (%)")
                fig_t.update_yaxes(range=[0, 100])
                fig_t.update_layout(showlegend=False)
                st.plotly_chart(fig_t, width="stretch", key="anos_target_compliance_chart")
        overdue = compute_overdue_open(anos_df, config, targets_ui)
        st.markdown(f"**Anomalies ouvertes au-delà de leur objectif : {len(overdue)}**")
        if not overdue.empty:
            st.dataframe(overdue, width="stretch", hide_index=True)

    st.divider()
