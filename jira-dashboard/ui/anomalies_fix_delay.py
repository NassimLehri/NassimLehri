"""
ui/anomalies_fix_delay.py
=========================
Onglet « Détail anomalies » (Tests / Xray) : délai de correction et objectifs de délai.
Sections déplacées telles quelles depuis ui/anomalies_detail.py (allègement du fichier, aucun changement d'affichage) ; appelées dans le même ordre par render_anomalies_detail.
"""

from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from services.anomalies import (
    compute_excluded_from_fix_delay,
    compute_fix_delay_by_group,
    compute_fix_delay_summary,
    compute_fix_delay_trend,
)
from services.charts import flag_partial_period, scope_caption
from ui.date_columns import date_column_config, dates_as_text
from ui.anomalies_priority_delay import render_priority_delay


def _attention_block(anos: pd.DataFrame, config: dict, value_col: str, end_col: str) -> None:
    """Points d'attention des rapports mensuels (fiabilité des données du délai affiché)."""
    from services.errors import report
    from services.history_quality import attention_points
    try:
        points = attention_points(anos, config, value_col, end_col=end_col)
    except Exception as exc:   # un contrôle en erreur ne doit pas masquer le délai
        report("Délai de correction : points d'attention", exc)
        return
    if not points:
        return
    with st.expander(f"⚠️ Points d'attention sur ces chiffres ({len(points)})"):
        st.markdown("\n".join(f"- {p}" for p in points))
        st.caption("Contrôles repris des rapports mensuels d'anomalies. Liste complète, tous tickets : Administration "
                   "› Données › Qualité des historiques.")


def render_fix_delay(anos_df, config, sel_prios, sel_envs, _env_options) -> None:
    """Délai de correction des anomalies (mesure, tendance, détail par anomalie, détail par priorité)."""
    # -------------------------------------------------------------
    # Délai de correction : « prête à traiter » -> « terminée »
    # -------------------------------------------------------------
    st.subheader("🛠️ Délai de correction des anomalies")
    st.caption(
        "Délai moyen et médian des anomalies retenues par le filtre priorité / environnement ci-dessus, "
        "**toutes priorités confondues**. Choisissez la mesure : départ au statut **« prête »** (ex. « Go pour "
        "Dev » sur LIMU, « Validée pour correction » sur LIVE) ou **depuis le passage en priorité urgente** ; "
        "arrivée au premier statut **terminé** ou à la **livraison**. L'analyse amont n'est pas comptée. "
        "Le détail par priorité est dans la section repliée plus bas."
    )
    ready_cfg = config.get("anomaly_ready_status") or {}
    if not ready_cfg:
        st.info(
            "`anomaly_ready_status` n'est pas configuré : le départ du délai est le rôle « Go pour dev » "
            "pour tous les projets. Si le statut « prête » diffère selon le projet, précisez-le :\n\n"
            "```yaml\nanomaly_ready_status:\n  LIMU: [Go pour Dev]\n  LIVE: [Validée pour correction]\n```"
        )
    anos_delay_df = anos_df  # filtré plus haut (priorité + environnement)
    _excl = compute_excluded_from_fix_delay(anos_delay_df, config)
    if _excl["exclues"]:
        st.warning(
            f"⚠️ **{_excl['exclues']} anomalie(s) terminée(s) sur {_excl['terminees']} sont EXCLUES** du délai de "
            "correction : elles ne sont jamais passées par leur statut « prête ». Pour les inclure en partant du "
            "début du développement, ajoutez dans `workflow.yaml` : `anomaly_delay_fallback_to_dev_start: true` "
            "(le départ est alors « Début dev (repli) », plus tardif donc plus court)."
        )
    elif _excl["repli"]:
        st.info(
            f"{_excl['repli']} anomalie(s) utilisent le repli « début du développement » faute de statut « prête » "
            "(`anomaly_delay_fallback_to_dev_start`)."
        )

    # Mesure au choix, TOUTES priorités confondues (celles retenues par le filtre de la page).
    _has_delivery = (
        "Délai prête → livraison (j)" in anos_delay_df.columns
        and anos_delay_df["Délai prête → livraison (j)"].notna().any()
    )
    _measures = {
        "« Prête » → terminée": ("Délai de correction (j)", "Date terminé (anomalie)", "fermeture"),
        "Depuis la priorité → terminée": ("Délai depuis la priorité (j)", "Date terminé (anomalie)", "fermeture"),
    }
    if _has_delivery:
        _measures["« Prête » → livraison"] = ("Délai prête → livraison (j)", "Date livraison (anomalie)", "livraison")
        _measures["Depuis la priorité → livraison"] = (
            "Délai depuis la priorité → livraison (j)", "Date livraison (anomalie)", "livraison")
    fx1, fx2, fx3 = st.columns([2.2, 1.6, 1])
    # Mesure affichée par défaut : anomaly_default_measure (workflow.yaml), sinon la première.
    _default_measure = config.get("anomaly_default_measure")
    _measure_index = list(_measures).index(_default_measure) if _default_measure in _measures else 0
    fix_measure = fx1.radio(
        "Mesure", list(_measures), index=_measure_index, key="anos_fix_measure",
        help="**« Prête »** : depuis le statut « prête à traiter » du projet (`anomaly_ready_status`). "
        "**Depuis la priorité** : le PLUS COURT des deux délais, depuis « prête » et depuis la dernière entrée "
        "en High / Highest (`anomaly_urgent_priorities`) avant la fin ; sans passage urgent, identique à "
        "« prête ». **Terminée** : premier statut terminé ; **livraison** : dernier passage au statut de "
        "livraison (`anomaly_delivery_status`), sans l'attente de mise en production.",
    )
    fix_gran = fx2.radio(
        "Granularité de la tendance", ["Semaine", "Mois", "Trimestre", "Année"], index=1, horizontal=True,
        key="anos_fix_granularite",
    )
    fix_min = fx3.number_input(
        "Minimum par point", min_value=1, max_value=20, value=3, key="anos_fix_min",
        help="Une période avec moins d'anomalies n'est pas tracée (trou dans la courbe) : une médiane sur "
        "1 ou 2 valeurs ne dit rien.",
    )
    fix_col, fix_date_col, fix_event = _measures[fix_measure]
    # Mois de rattachement d'une anomalie dans la tendance : fin de la mesure (livraison / fermeture), ou
    # date de RÉSOLUTION Jira, comme une vue Structure ou un export qui regroupe par « Resolved ». Le délai
    # de chaque anomalie ne change pas, seulement la période où il est compté.
    _end_label = "Livraison" if fix_event == "livraison" else "Fermeture"
    _group_default = 1 if str(config.get("anomaly_group_by", "")).strip().lower() in ("résolution", "resolution") else 0
    fix_group = st.radio(
        "Regrouper les anomalies par date de", [_end_label, "Résolution Jira"], index=_group_default,
        horizontal=True, key="anos_fix_group",
        help=f"**{_end_label}** : fin de la mesure (mois où la correction a été {_end_label.lower()}e). "
        "**Résolution Jira** : champ « Resolved » de Jira, comme une vue Structure ou un export qui regroupe par "
        "résolution. Le délai de chaque anomalie est le même ; seul son mois de rattachement change. Valeur par "
        "défaut : anomaly_group_by (workflow.yaml).",
    )
    if fix_group == "Résolution Jira":
        fix_date_col, fix_event = "_date_resolution", "résolution"
    if fix_measure.startswith("Depuis la priorité"):
        st.caption(
            "ℹ️ **Depuis la priorité** = le plus court des deux délais : depuis « prête » et depuis la dernière "
            "ENTRÉE en priorité urgente (d'une priorité non urgente à High / Highest ; High → Highest ne relance "
            "pas le délai). Priorité urgente posée AVANT « prête » : on part de « prête » ; posée APRÈS : on part "
            "du passage en priorité ; posée après la fin : ignorée. **Livraison** = dernier passage au statut de "
            "livraison (une anomalie relivrée compte jusqu'à la livraison qui a tenu)."
        )
    _prio_txt = ", ".join(sel_prios) if sel_prios else "toutes"
    _env_txt = ", ".join(sel_envs) if sel_envs else (
        "tous, sans filtre (" + ", ".join(_env_options) + ")" if _env_options else "tous")
    from services.business_days import is_working_mode, working_days_enabled
    _ouvres = is_working_mode(config["anomaly_delay_days"]) if config.get("anomaly_delay_days") else working_days_enabled()
    st.caption(
        f"**Périmètre** : priorités {_prio_txt} · environnements {_env_txt} (filtre ci-dessus et barre de gauche), "
        f"**toutes priorités confondues**. Mesure : {fix_measure}. Décompte : **jours "
        + ("ouvrés de 8 h** (" + str(config.get("anomaly_working_hours") or "09:00-17:00")
           + ", week-ends et jours fériés exclus" if _ouvres else "calendaires** (durée réelle / 24 ; même jour ouvré : "
           "heures dans l'horaire / 8")
        + ", réglage anomaly_delay_days). Réentrée (au moins 2 entrées en « prête » ou en livraison) : les séjours "
        "dans les statuts d'analyse (anomaly_reentry_excluded_statuses) ne sont pas comptés."
    )
    fix_summary = compute_fix_delay_summary(anos_delay_df, fix_col)
    if not fix_summary:
        st.info(
            "Aucune anomalie de ce périmètre n'a cette mesure (anomalies non terminées / non livrées, ou jamais "
            "passées par leur statut « prête ») : changez de mesure ou de filtre, ou vérifiez "
            "`anomaly_ready_status` puis rechargez les données."
        )
    else:
        f1, f2, f3, f4 = st.columns(4)
        f1.metric("Délai moyen", f"{fix_summary['moyenne']:.1f} j")
        f2.metric("Délai médian", f"{fix_summary['mediane']:.1f} j",
                  help="La moitié des anomalies sont traitées en moins de ce délai ; moins sensible que la "
                  "moyenne aux quelques anomalies très longues.")
        f3.metric("P85", f"{fix_summary['p85']:.1f} j", help="85 % des anomalies sont traitées en moins de ce délai.")
        f4.metric("Anomalies mesurées", fix_summary["nb"])
        _attention_block(anos_delay_df, config, fix_col, _measures[fix_measure][1])
        fix_freq = {"Semaine": "W", "Mois": "ME", "Trimestre": "QE", "Année": "YE"}[fix_gran]
        fix_trend = compute_fix_delay_trend(
            anos_delay_df, freq=fix_freq, min_tickets=int(fix_min), value_col=fix_col,
            date_col=fix_date_col, keep_small=True,
        )
        if fix_trend["Médiane (j)"].notna().sum() < 1:
            st.info(f"Aucune période n'atteint {int(fix_min)} anomalies : baissez le minimum par point.")
        else:
            fig_fix = go.Figure()
            for col, color, dash in [("Moyenne (j)", "blue", "solid"), ("Médiane (j)", "green", "solid"), ("P85 (j)", "#e69f00", "dot")]:
                fig_fix.add_trace(
                    go.Scatter(
                        x=fix_trend["Période"],
                        y=fix_trend[col],
                        name=col,
                        mode="lines+markers",
                        connectgaps=False,
                        line=dict(color=color, dash=dash),
                        customdata=fix_trend[["Nb anomalies"]],
                        hovertemplate="%{x|%d/%m/%Y}<br>%{y} j<br>%{customdata[0]} anomalie(s)<extra>" + col + "</extra>",
                    )
                )
            _tick = {"W": None, "ME": ("%m/%Y", "M1"), "QE": ("%m/%Y", "M3"), "YE": ("%Y", "M12")}[fix_freq]
            if _tick:
                fig_fix.update_xaxes(tickformat=_tick[0], dtick=_tick[1])
            else:
                fig_fix.update_xaxes(tickformat="%d/%m/%Y")
            fig_fix.update_layout(title=f"{fix_measure} — par {fix_gran.lower()} de {fix_event}", yaxis_title="Jours")
            _sans_date = int(anos_delay_df.dropna(subset=[fix_col])[fix_date_col].isna().sum()) \
                if fix_date_col in anos_delay_df.columns else 0
            _partial = flag_partial_period(fig_fix, fix_freq)
            st.plotly_chart(fig_fix, width="stretch", key="anos_fix_delay_trend")
            scope_caption(
                f"jours ({fix_measure})",
                f"anomalies {dict(livraison='livrées', résolution='résolues dans Jira').get(fix_event, 'fermées')} "
                f"dans chaque {fix_gran.lower()} ; trou = moins de {int(fix_min)} anomalie(s) dans la période"
                + (f" ; {_sans_date} anomalie(s) sans date de résolution Jira hors tendance" if _sans_date else ""),
                _partial,
            )
            with st.expander("Voir les valeurs par période"):
                _tbl = fix_trend.copy()
                _tbl["Période"] = pd.to_datetime(_tbl["Période"])
                st.dataframe(_tbl, width="stretch", hide_index=True,
                             column_config=date_column_config(_tbl, period=fix_gran))
        with st.expander(f"🔍 Détail par anomalie ({fix_summary['nb']}) : pour comparer ticket par ticket avec un export"):
            _det = anos_delay_df.dropna(subset=[fix_col]).copy()
            _end = pd.to_datetime(_det[_measures[fix_measure][1]])          # fin de la mesure
            # Départ réel de la mesure (et non fin − délai, faux en jours ouvrés).
            _start_col = {
                "Délai depuis la priorité (j)": "Départ du délai depuis la priorité",
                "Délai depuis la priorité → livraison (j)": "Départ du délai depuis la priorité → livraison",
            }.get(fix_col, "Date prête pour correction")
            _start = _det[_start_col] if _start_col in _det else pd.Series(pd.NaT, index=_det.index)
            _fmt = lambda col: pd.to_datetime(col)   # vraies dates : tri chronologique dans le tableau
            _detail = pd.DataFrame({
                "Ticket": _det["Ticket"],
                "Priorité": _det.get("Priorité"),
                "Environnement": _det.get("Environnement"),
                "« Prête » le": _fmt(_det["Date prête pour correction"]) if "Date prête pour correction" in _det else None,
                "Dernier passage en priorité urgente": _fmt(_det["Date dernier passage à la priorité"])
                if "Date dernier passage à la priorité" in _det else None,
                "Départ retenu": _fmt(_start),
                "Fin (" + ("livraison" if _measures[fix_measure][2] == "livraison" else "terminée") + ")": _fmt(_end),
                "Résolution Jira": _fmt(_det["_date_resolution"]) if "_date_resolution" in _det else None,
                "Délai (j)": pd.to_numeric(_det[fix_col]).round(2),
            }).sort_values("Délai (j)", ascending=False)
            st.dataframe(_detail, width="stretch", hide_index=True, column_config=date_column_config(_detail))
            st.download_button(
                "⬇️ Exporter ce détail (CSV)",
                data=dates_as_text(_detail).to_csv(index=False, sep=";", decimal=",").encode("utf-8-sig"),
                file_name="delai_anomalies_detail.csv", mime="text/csv", key="anos_fix_detail_csv",
            )
        by_projet = compute_fix_delay_by_group(anos_delay_df, "Projet", fix_col)
        if len(by_projet) > 1:
            st.markdown("**Par projet**")
            st.dataframe(by_projet, width="stretch", hide_index=True)

    render_priority_delay(anos_delay_df, config)

    st.divider()
