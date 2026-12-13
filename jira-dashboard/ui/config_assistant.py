"""
ui/config_assistant.py
======================
Assistant de configuration (Administration > onglet « Assistant ») : régler les clés courantes de
workflow.yaml avec des listes alimentées par les statuts et priorités RÉELLEMENT rencontrés dans les
tickets chargés, au lieu d'éditer le fichier à la main (fautes de frappe = indicateurs faussés sans
erreur visible).

Parcours : chaque section prépare des changements ; un récapitulatif « avant / après » les montre ;
« Enregistrer » ne réécrit QUE ces clés (services/config_writer.py : commentaires et rangement du fichier
conservés, ancienne version sauvegardée). Les tickets sont ensuite recalculés et l'aperçu des
indicateurs qui changent s'affiche en haut de page (services/config_sync.py).
"""

from __future__ import annotations

from datetime import date
from typing import Any, Dict, List, Optional

import pandas as pd
import streamlit as st

from services.config_checks import detected_statuses
from services.config_writer import save_config_updates
from services.holidays import french_holidays
from services.home_kpis import FIX_MEASURES
from services.navigation import hideable_titles

PENDING = "assistant_pending"


def _fmt(value: Any) -> str:
    if value is None or value == [] or value == {}:
        return "—"
    if isinstance(value, dict):
        return " · ".join(f"{k} : {_fmt(v)}" for k, v in value.items())
    if isinstance(value, list):
        return ", ".join(v.isoformat() if isinstance(v, date) else str(v) for v in value)
    return str(value)


def _propose(title: str, config: Dict[str, Any], updates: Dict[str, Any]) -> None:
    """Garde les changements réels (valeur différente de la configuration actuelle) pour confirmation."""
    empty = lambda v: v is None or v == [] or v == {}
    changed = {k: v for k, v in updates.items() if config.get(k) != v and not (empty(config.get(k)) and empty(v))}
    pending = st.session_state.get(PENDING) or {}
    pending.update(changed)
    st.session_state[PENDING] = pending
    st.session_state["assistant_last_title"] = title if changed else None
    if not changed:
        st.session_state["assistant_info"] = f"{title} : aucun changement par rapport à workflow.yaml."


def _statuses(df: Optional[pd.DataFrame], project: Optional[str] = None) -> List[str]:
    if df is None or df.empty:
        return []
    part = df[df["Projet"].astype(str) == project] if project and "Projet" in df.columns else df
    return sorted(detected_statuses(part))


def _options(seen: List[str], current: List[Any]) -> List[str]:
    """Valeurs rencontrées + valeurs déjà configurées (même jamais rencontrées, pour pouvoir les retirer)."""
    return sorted({str(s) for s in seen} | {str(c) for c in current or []})


def _pending_rows(config: Dict[str, Any], pending: Dict[str, Any]) -> List[Dict[str, str]]:
    """Récapitulatif avant / après ; la table « statuts » est détaillée statut par statut (lignes modifiées)."""
    rows = []
    for key, value in pending.items():
        before = config.get(key)
        if key == "statuts" and isinstance(value, dict) and isinstance(before, dict):
            for status in list(before) + [s for s in value if s not in before]:
                if before.get(status) != value.get(status):
                    rows.append({"Clé": f"statuts › {status}", "Avant": _fmt(before.get(status)),
                                 "Après": _fmt(value.get(status)) if status in value else "— (retiré)"})
            continue
        rows.append({"Clé": key, "Avant": _fmt(before), "Après": _fmt(value)})
    return rows


def _render_pending(config: Dict[str, Any]) -> None:
    pending = st.session_state.get(PENDING) or {}
    if st.session_state.get("assistant_info"):
        st.info(st.session_state.pop("assistant_info"))
    if st.session_state.get("assistant_saved"):
        st.success(st.session_state.pop("assistant_saved"))
    if not pending:
        return
    with st.container(border=True):
        st.markdown("**📝 Changements prêts à enregistrer dans workflow.yaml**")
        st.dataframe(pd.DataFrame(_pending_rows(config, pending)), hide_index=True, width="stretch")
        st.caption("Seules ces clés sont réécrites ; commentaires et rangement du fichier sont conservés, l'ancienne "
                   "version est sauvegardée. Après l'enregistrement, les tickets sont recalculés et les indicateurs "
                   "qui changent s'affichent en haut de la page.")
        c1, c2 = st.columns(2)
        if c1.button("✅ Enregistrer dans workflow.yaml", type="primary", key="assistant_save", width="stretch"):
            try:
                backup = save_config_updates(pending)
            except Exception as exc:  # validation refusée : rien n'est écrit
                st.error(f"Enregistrement refusé, workflow.yaml inchangé : {exc}")
                return
            st.session_state.pop(PENDING, None)
            st.session_state["assistant_saved"] = (
                f"workflow.yaml enregistré ({len(pending)} clé(s)). Ancienne version sauvegardée : {backup}"
                if backup else "Aucun changement à écrire : workflow.yaml contient déjà ces valeurs.")
            st.rerun()
        if c2.button("Annuler ces changements", key="assistant_cancel", width="stretch"):
            st.session_state.pop(PENDING, None)
            st.rerun()


NATURE_OPTIONS = ["amont", "travail", "attente", "suspendu", "fin", "annulé"]
NATURE_HELP = ("amont : pas encore démarré (hors Aging WIP) · travail : on y travaille (efficacité de flux) · "
               "attente : file entre deux étapes · suspendu : en pause (hors Aging WIP) · fin : terminé "
               "(date de fermeture) · annulé")


def status_rows(table: Dict[str, Any], seen: Dict[str, int]) -> pd.DataFrame:
    """Lignes de l'éditeur : statuts rencontrés absents de la table (non classés, en tête), puis ceux de la
    table dans son ordre."""
    from services.status_table import _fields, _norm, _truthy
    rows = []
    for status, entry in (table or {}).items():
        f = _fields(entry)
        nature = _norm(f.get("nature") or "")
        rows.append({"Statut": str(status), "Tickets": seen.get(str(status), 0),
                     "Nature": "annulé" if nature == "annule" else (nature or None),
                     "Colonne de board": str(f["colonne"]) if f.get("colonne") else "",
                     "Chemin principal": _truthy(f.get("parcours"))})
    known = {r["Statut"] for r in rows}
    for status in sorted((s for s in seen if s not in known), reverse=True):   # non classés : en tête
        rows.insert(0, {"Statut": status, "Tickets": seen[status], "Nature": None, "Colonne de board": "",
                     "Chemin principal": False})
    return pd.DataFrame(rows, columns=["Statut", "Tickets", "Nature", "Colonne de board", "Chemin principal"])


def table_from_rows(table: Dict[str, Any], rows: pd.DataFrame) -> Dict[str, Any]:
    """Table « statuts » après édition : nature, colonne et chemin principal remplacés, autres champs (rôle,
    phases...) conservés ; un statut non classé absent de la table n'y est pas ajouté."""
    from services.status_table import _fields, _norm, _set_field, _truthy
    new = {str(k): dict(v or {}) for k, v in (table or {}).items()}
    for _, r in rows.iterrows():
        status = str(r["Statut"])
        nature = r["Nature"] if isinstance(r["Nature"], str) and r["Nature"] else None
        column = str(r["Colonne de board"]).strip() if isinstance(r["Colonne de board"], str) else ""
        main = bool(r["Chemin principal"]) if not pd.isna(r["Chemin principal"]) else False
        if status not in new and not (nature or column or main):
            continue
        entry = new.get(status, {})
        f = _fields(entry)
        if _norm(f.get("nature") or "") != _norm(nature or ""):        # inchangé : écriture d'origine gardée
            entry = _set_field(entry, "nature", nature)
        if str(f.get("colonne") or "").strip() != column:
            entry = _set_field(entry, "colonne", column or None)
        if _truthy(f.get("parcours")) != main:
            entry = _set_field(entry, "parcours", "oui" if main else None)
        new[status] = entry
    return {k: (v if v else {}) for k, v in new.items()}


def _render_status_table(config: Dict[str, Any], tickets_df: Optional[pd.DataFrame]) -> None:
    from services.status_table import TABLE_KEY, table_from_config
    table = config.get(TABLE_KEY)
    if not isinstance(table, dict):
        st.info("workflow.yaml n'a pas encore de table « statuts » (une ligne par statut, v191) : vos statuts sont "
                "répartis dans plusieurs listes (backlog_statuses, active_statuses...).")
        if st.button("Préparer la table à partir des listes actuelles", key="assistant_make_table"):
            new_table, used = table_from_config(config)
            _propose("Table des statuts", config, {TABLE_KEY: new_table, **{k: None for k in used}})
            st.rerun()
        return
    seen: Dict[str, int] = {}
    if tickets_df is not None and "Statut" in tickets_df.columns:
        seen = {str(k): int(v) for k, v in tickets_df["Statut"].value_counts().items()}
    for status in _statuses(tickets_df):
        seen.setdefault(status, 0)
    rows = status_rows(table, seen)
    unclassified = int(rows["Nature"].isna().sum())
    st.caption(f"{len(rows)} statuts : ceux rencontrés dans les tickets mais absents de la table (en tête), puis "
               "ceux de la table"
               + (f" dont **{unclassified} sans nature** (comptés comme attente)." if unclassified else ".")
               + " Rôles et phases (début de dev, tests...) restent dans workflow.yaml. « Tickets » = tickets "
               "actuellement dans ce statut.")
    with st.form("assistant_statuses"):
        edited = st.data_editor(
            rows, hide_index=True, width="stretch", key="assistant_status_editor", height=min(36 * (len(rows) + 1) + 3, 560),
            disabled=["Statut", "Tickets"],
            column_config={
                "Nature": st.column_config.SelectboxColumn("Nature", options=NATURE_OPTIONS, help=NATURE_HELP),
                "Colonne de board": st.column_config.TextColumn("Colonne de board",
                                                               help="Regroupe des statuts (Aging WIP, VSM)."),
                "Chemin principal": st.column_config.CheckboxColumn(
                    "Chemin principal", help="Étape du parcours principal (ordre de la VSM)."),
            })
        if st.form_submit_button("Vérifier les changements"):
            _propose("Statuts", config, {TABLE_KEY: table_from_rows(table, edited)})
            st.rerun()


def render_config_assistant(config: Dict[str, Any], tickets_df: Optional[pd.DataFrame]) -> None:
    st.subheader("🧭 Assistant de configuration")
    st.caption("Réglez les clés les plus courantes de workflow.yaml sans éditer le fichier. Les listes proposent les "
               "statuts et priorités rencontrés dans les tickets chargés : pas de faute de frappe possible.")
    if tickets_df is None:
        st.info("Chargez les données (Accueil) pour que les listes proposent vos statuts et priorités réels.")
    _render_pending(config)
    projects = sorted({str(p) for p in (tickets_df["Projet"].dropna().unique() if tickets_df is not None
                                         and "Projet" in tickets_df.columns else [])}
                      | {str(p) for p in (config.get("anomaly_ready_status") or {})})

    # --- Statuts : nature, colonne, chemin principal ---------------------------------------------------
    with st.expander("🏷️ Classer les statuts : nature, colonne de board, chemin principal", expanded=True):
        _render_status_table(config, tickets_df)

    # --- Jours fériés et décompte ---------------------------------------------------------------------
    with st.expander("📅 Jours fériés et décompte des délais", expanded=True):
        holidays = list(config.get("non_working_days") or [])
        years = sorted({pd.Timestamp(d).year for d in holidays})
        st.caption(f"Années couvertes : {', '.join(map(str, years)) or 'aucune'}.")
        this_year = date.today().year
        for year in (this_year, this_year + 1):
            if year in years:
                continue
            days = french_holidays(year)
            if st.button(f"➕ Ajouter les jours fériés français {year}", key=f"assistant_holidays_{year}",
                         help=" · ".join(f"{d:%d/%m} {label}" for d, label in days)):
                existing = {pd.Timestamp(d).date() for d in holidays}
                _propose(f"Jours fériés {year}", config,
                         {"non_working_days": holidays + [d for d, _ in days if d not in existing]})
                st.rerun()
        with st.form("assistant_delays"):
            modes = ["calendaires", "ouvrés"]
            norm = lambda v: "ouvrés" if str(v or "").lower() in ("ouvrés", "ouvres", "ouvré", "ouvre") else "calendaires"
            delay = st.radio("Décompte général (Lead Time, Cycle Time, phases)", modes,
                             index=modes.index(norm(config.get("delay_days"))), horizontal=True)
            anomaly = st.radio("Décompte des délais d'anomalies (DCAR 2 : ouvrés)", modes,
                               index=modes.index(norm(config.get("anomaly_delay_days") or config.get("delay_days"))),
                               horizontal=True)
            if st.form_submit_button("Vérifier les changements"):
                updates = {}
                if norm(config.get("delay_days")) != delay:
                    updates["delay_days"] = delay
                if norm(config.get("anomaly_delay_days") or config.get("delay_days")) != anomaly:
                    updates["anomaly_delay_days"] = anomaly
                _propose("Décompte", config, updates)
                st.rerun()

    # --- Anomalies -------------------------------------------------------------------------------------
    with st.expander("🐞 Anomalies : priorités urgentes, mesure par défaut, statuts « prête » et livraison"):
        with st.form("assistant_anomalies"):
            seen_prios = (sorted(tickets_df["Priorité"].dropna().astype(str).unique())
                          if tickets_df is not None and "Priorité" in tickets_df.columns else [])
            urgent_now = config.get("anomaly_urgent_priorities") or ["High", "Highest"]
            urgent = st.multiselect("Priorités urgentes (départ du délai « depuis la priorité »)",
                                    _options(seen_prios, urgent_now), default=[str(p) for p in urgent_now])
            measures = list(FIX_MEASURES)
            measure_now = config.get("anomaly_default_measure")
            measure = st.selectbox("Mesure affichée par défaut", measures,
                                   index=measures.index(measure_now) if measure_now in measures else 0)
            grouping_now = "résolution" if str(config.get("anomaly_group_by", "")).strip().lower() in ("résolution", "resolution") else "mesure"
            grouping = st.radio("Délais rattachés par défaut au mois de", ["mesure", "résolution"],
                                index=["mesure", "résolution"].index(grouping_now), horizontal=True,
                                format_func={"mesure": "Fin de la mesure (livraison / fermeture)",
                                             "résolution": "Résolution Jira (comme une vue Structure)"}.get)
            ready_now = config.get("anomaly_ready_status") or {}
            delivery_now = config.get("anomaly_delivery_status") or {}
            ready, delivery = {}, {}
            for project in projects:
                seen = _statuses(tickets_df, project)
                c1, c2 = st.columns(2)
                ready[project] = c1.multiselect(f"{project} : statut « prête à corriger »",
                                                _options(seen, ready_now.get(project, [])),
                                                default=[str(s) for s in ready_now.get(project, [])],
                                                key=f"assistant_ready_{project}")
                delivery[project] = c2.multiselect(f"{project} : statut de livraison (optionnel)",
                                                   _options(seen, delivery_now.get(project, [])),
                                                   default=[str(s) for s in delivery_now.get(project, [])],
                                                   key=f"assistant_delivery_{project}")
            if st.form_submit_button("Vérifier les changements"):
                updates = {"anomaly_urgent_priorities": urgent, "anomaly_default_measure": measure,
                           "anomaly_ready_status": {p: v for p, v in ready.items() if v},
                           "anomaly_delivery_status": {p: v for p, v in delivery.items() if v}}
                if grouping != grouping_now:
                    updates["anomaly_group_by"] = grouping
                if updates["anomaly_default_measure"] == measure_now or (measure_now is None and measure == measures[0]):
                    updates.pop("anomaly_default_measure")
                _propose("Anomalies", config, updates)
                st.rerun()

    # --- Mise en production ----------------------------------------------------------------------------
    with st.expander("🚀 Mise en production (fréquence de livraison DORA)"):
        with st.form("assistant_deployment"):
            sources_now = config.get("deployment_source_by_project") or {}
            sources = {}
            for project in projects:
                label = {"version": "Version Jira publiée", "statut": "Statut de mise en production"}
                current = "version" if str(sources_now.get(project, "")).lower() == "version" else "statut"
                sources[project] = st.radio(f"{project} : la mise en production est…", list(label),
                                            index=list(label).index(current), format_func=label.get, horizontal=True,
                                            key=f"assistant_source_{project}")
            deploy_now = config.get("deployment_statuses") or []
            deploy = st.multiselect("Statuts de mise en production (projets en « statut »)",
                                    _options(_statuses(tickets_df), deploy_now), default=[str(s) for s in deploy_now])
            if st.form_submit_button("Vérifier les changements"):
                by_version = {p: "version" for p, v in sources.items() if v == "version"}
                kept = {p: v for p, v in sources_now.items() if p not in sources}   # projets non chargés
                _propose("Mise en production", config,
                         {"deployment_source_by_project": {**kept, **by_version}, "deployment_statuses": deploy})
                st.rerun()

    # --- Pages masquées --------------------------------------------------------------------------------
    with st.expander("🙈 Pages masquées dans le menu"):
        with st.form("assistant_pages"):
            titles = list(hideable_titles())
            hidden_now = [t for t in (config.get("hidden_pages") or []) if t in titles]
            hidden = st.multiselect("Pages à masquer", titles, default=hidden_now)
            if st.form_submit_button("Vérifier les changements"):
                _propose("Pages masquées", config, {"hidden_pages": hidden})
                st.rerun()
