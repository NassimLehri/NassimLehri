"""
vues/17_Comite_mensuel.py
==========================
Parcours guidé pour préparer le comité mensuel, en 5 étapes sur une seule page :
① choisir le mois et le périmètre, ② lire les chiffres du mois vs le mois précédent, ③ expliquer les
cas atypiques, ④ rédiger faits marquants et actions, ⑤ figer les chiffres et exporter le PDF.

Calculs : services/committee.py ; commentaires enregistrés par mois (committee_notes.json) ;
chiffres figés avec services/kpi_snapshots.py (même mécanisme que l'Accueil).
"""

from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from services.anomalies import list_environments, select_anomalies
from services.committee import (
    HISTORY_COLUMNS,
    committee_history,
    frozen_history,
    compute_committee,
    flatten_committee,
    load_notes,
    save_notes,
    scope_label,
)
from services.df_fingerprint import fingerprint
from services.export_report import build_committee_pdf
from services.formatting import fmt_days, is_missing
from services.home_kpis import FIX_MEASURES
from services.jira_client import JiraConfig, get_app_name
from services.kpi_snapshots import compare, load_snapshots, save_snapshot, snapshots_table
from services.metrics import load_workflow_config
from services.version import read_version
from services.vsm import vsm_history
from ui.date_columns import blank_missing_text, date_column_config, jira_link_config

st.title("🗓️ Comité mensuel")
st.caption("Préparez le comité en 5 étapes : mois et périmètre, chiffres, cas à expliquer, commentaires, "
           "puis chiffres figés et PDF. Les commentaires sont enregistrés automatiquement.")

if st.session_state.get("tickets_df") is None:
    st.warning("Aucune donnée chargée. Retournez à la page d'accueil pour charger les tickets Jira.")
    st.stop()

df = st.session_state["tickets_df"]
issues = st.session_state.get("issues") or []
config = load_workflow_config()
anomalies = select_anomalies(df, config)


def _delta(cur, prev, unit: str = "", decimals: int = 1):
    if is_missing(cur) or is_missing(prev):
        return None
    d = float(cur) - float(prev)
    text = f"{d:+.{decimals}f}" if decimals else f"{int(round(d)):+d}"
    return f"{text}{(' ' + unit) if unit else ''} vs mois préc."


# ---------------------------------------------------------------------------------------------------------
# ① Mois et périmètre
# ---------------------------------------------------------------------------------------------------------
st.subheader("① Mois et périmètre")
dates = pd.concat([pd.to_datetime(df[c], errors="coerce") for c in ("Date création", "Date fermeture") if c in df.columns])
months = sorted({d.to_period("M").to_timestamp() for d in dates.dropna()}, reverse=True)
if not months:
    st.info("Aucune date dans les tickets chargés.")
    st.stop()
labels = [m.strftime("%m/%Y") for m in months]
last_month = (pd.Timestamp.now().to_period("M") - 1).to_timestamp().strftime("%m/%Y")
m1, m2 = st.columns([1, 2])
month_label = m1.selectbox("Mois du comité", labels, index=labels.index(last_month) if last_month in labels else 0,
                           key="committee_month")
month = months[labels.index(month_label)]
measures = list(FIX_MEASURES)
default_measure = config.get("anomaly_default_measure")
measure = m2.selectbox("Mesure du délai de correction", measures,
                       index=measures.index(default_measure) if default_measure in measures else 0,
                       key="committee_measure",
                       help="Par défaut : anomaly_default_measure (workflow.yaml). « Depuis la priorité → livraison » "
                            "en jours ouvrés = DCAR 2 de l'Excel de suivi.")
p1, p2 = st.columns(2)
prio_options = sorted(anomalies["Priorité"].dropna().unique()) if "Priorité" in anomalies.columns else []
urgent = [p for p in (config.get("anomaly_urgent_priorities") or ["High", "Highest"]) if p in prio_options]
priorities = p1.multiselect("Priorités des anomalies", prio_options, default=urgent, key="committee_prios",
                            placeholder="Toutes les priorités",
                            help="Par défaut : les priorités urgentes (anomaly_urgent_priorities). Vide = toutes.")
environments = p2.multiselect("Environnements", list_environments(anomalies), key="committee_envs",
                              placeholder="Tous les environnements", help="Vide = tous.")

_by_res_default = str(config.get("anomaly_group_by", "")).strip().lower() in ("résolution", "resolution")
grouping = st.radio("Délais rattachés au mois de", ["Fin de la mesure", "Résolution Jira"],
                    index=1 if _by_res_default else 0, horizontal=True, key="committee_grouping",
                    help="**Fin de la mesure** : livraison (DCAR 2) ou fermeture. **Résolution Jira** : champ "
                         "« Resolved », comme une vue Structure qui regroupe par résolution. Le délai de chaque anomalie "
                         "ne change pas, seulement le mois où il est compté. Défaut : anomaly_group_by (workflow.yaml).")
c = compute_committee(df, config, issues, month, measure, priorities, environments,
                      by_resolution=grouping == "Résolution Jira")
if c["mesure"] != measure:
    st.caption(f"ℹ️ Aucune livraison mesurée sur ce périmètre : mesure « {c['mesure']} » utilisée à la place.")
prev_label = c["mois_precedent"].strftime("%m/%Y")

# ---------------------------------------------------------------------------------------------------------
# ② Les chiffres du mois
# ---------------------------------------------------------------------------------------------------------
st.divider()
st.subheader(f"② Les chiffres de {month_label} (vs {prev_label})")
st.caption(f"Anomalies — {scope_label(c)}. Décompte des délais : réglage anomaly_delay_days.")
d, dp = c["delais"] or {}, c["delais_precedent"] or {}
r1 = st.columns(4)
r1[0].metric("Délai médian", fmt_days(d.get("mediane")), delta=_delta(d.get("mediane"), dp.get("mediane"), "j"),
             delta_color="inverse")
r1[1].metric("Délai moyen", fmt_days(d.get("moyenne")), delta=_delta(d.get("moyenne"), dp.get("moyenne"), "j"),
             delta_color="inverse")
r1[2].metric("P85", fmt_days(d.get("p85")), delta=_delta(d.get("p85"), dp.get("p85"), "j"), delta_color="inverse",
             help="85 % des anomalies du mois ont été corrigées en moins de ce délai.")
r1[3].metric("Anomalies mesurées", d.get("nb", 0), delta=_delta(d.get("nb", 0), dp.get("nb", 0), decimals=0),
             delta_color="off")
a, ap = c["anomalies"], c["anomalies_precedent"]
r2 = st.columns(4)
r2[0].metric("Anomalies créées", a["creees"], delta=_delta(a["creees"], ap["creees"], decimals=0), delta_color="inverse")
r2[1].metric("Anomalies corrigées", a["corrigees"], delta=_delta(a["corrigees"], ap["corrigees"], decimals=0))
r2[2].metric("Backlog fin de mois", a["backlog_fin"], delta=_delta(a["backlog_fin"], ap["backlog_fin"], decimals=0),
             delta_color="inverse")
r2[3].metric("Solde du mois", f"{a['creees'] - a['corrigees']:+d}", help="Créées − corrigées : positif, le backlog grossit.")
r2b = st.columns(4)
r2b[0].metric("dont annulées", f"{a['annulees']}" + (f" ({a['pct_annulees']:.0f} %)".replace(".", ",")
                                                       if a.get("pct_annulees") is not None else ""),
              delta=_delta(a["annulees"], ap["annulees"], decimals=0), delta_color="off",
              help="Créées du mois annulées : statut de cancelled_statuses ou résolution de cancelled_resolutions "
                   "(Canceled, Abandoned). Elles restent comptées dans les créées.")
r2b[1].metric("Créées et corrigées", a["creees_et_corrigees"],
              delta=_delta(a["creees_et_corrigees"], ap["creees_et_corrigees"], decimals=0),
              help="Anomalies créées ET corrigées dans le mois.")
r2b[2].metric("Corrigées, créées avant", a["corrigees_creees_avant"],
              delta=_delta(a["corrigees_creees_avant"], ap["corrigees_creees_avant"], decimals=0), delta_color="off",
              help="Anomalies corrigées dans le mois, créées avant le mois.")
st.caption("Corrigée = dernier passage au statut de livraison (anomaly_delivery_status ; à défaut, statut terminé) "
           "dans le mois, hors résolution d'annulation (résolution vide gardée).")
if not c["relivrees_apres"].empty:
    with st.expander(f"⚠️ {len(c['relivrees_apres'])} anomalie(s) relivrée(s) après le mois"):
        st.caption("Livrées pendant le mois puis de nouveau après : leur correction et leur délai sont rattachés au "
                   "mois de la DERNIÈRE livraison, pas à celui-ci.")
        st.dataframe(c["relivrees_apres"], hide_index=True, width="stretch",
                     column_config=date_column_config(c["relivrees_apres"]))
ct, ctp, lv, lvp = c["cycle_time"], c["cycle_time_precedent"], c["livraisons"], c["livraisons_precedent"]
r3 = st.columns(4)
r3[0].metric("Cycle Time médian", fmt_days(ct["mediane"]), delta=_delta(ct["mediane"], ctp["mediane"], "j"),
             delta_color="inverse", help="Tous types de tickets terminés dans le mois.")
r3[1].metric("Tickets terminés", ct["nb"], delta=_delta(ct["nb"], ctp["nb"], decimals=0))
r3[2].metric("Jours de livraison", lv["jours"], delta=_delta(lv["jours"], lvp["jours"], decimals=0))
r3[3].metric("Tickets livrés", lv["tickets"], delta=_delta(lv["tickets"], lvp["tickets"], decimals=0))
t1, t2 = st.columns(2)
with t1:
    st.markdown("**Délais par priorité**")
    if c["par_priorite"].empty:
        st.caption("Aucune anomalie mesurée ce mois-ci.")
    else:
        st.dataframe(c["par_priorite"], hide_index=True, width="stretch")
with t2:
    st.markdown("**Sprints clôturés dans le mois**")
    if c["sprints"]:
        st.dataframe(pd.DataFrame(c["sprints"]), hide_index=True, width="stretch")
    else:
        st.caption("Aucun sprint clôturé dans ce mois.")

vsm = c.get("vsm")
if vsm is not None and not vsm.empty:
    st.markdown("**Chaîne de valeur des tickets terminés dans le mois** (médianes par étape, hors amont)")
    st.dataframe(vsm, hide_index=True, width="stretch")
    st.caption("Tickets terminés dans le mois, une ligne par projet × type (chacun a son workflow). Historique sur "
               "12 mois plus bas ; détail et comparaisons : Flux > VSM.")

# ---------------------------------------------------------------------------------------------------------
# ③ Cas à expliquer  /  ④ Commentaires (enregistrés automatiquement, par mois)
# ---------------------------------------------------------------------------------------------------------
notes = load_notes(month)
mkey = month.strftime("%Y-%m")


def _save_notes() -> None:
    tickets = {k[len(f"committee_ticket_{mkey}_"):]: v for k, v in st.session_state.items()
               if isinstance(k, str) and k.startswith(f"committee_ticket_{mkey}_")}
    save_notes(month, {
        "faits_marquants": st.session_state.get(f"committee_facts_{mkey}", ""),
        "actions": st.session_state.get(f"committee_actions_{mkey}", ""),
        "tickets": {**notes.get("tickets", {}), **tickets},
    })


st.divider()
st.subheader("③ Cas à expliquer")
atyp = c["atypiques"]
if c.get("points_attention"):
    with st.expander(f"⚠️ Points d'attention sur les délais du mois ({len(c['points_attention'])})", expanded=True):
        st.markdown("\n".join(f"- {p}" for p in c["points_attention"]))
if atyp.empty:
    st.caption("Aucune anomalie mesurée ce mois-ci sur ce périmètre.")
else:
    st.caption("Anomalies dont le délai sort du lot (points isolés de la boîte à moustaches), ou à défaut les plus "
               "longues du mois. Notez en une phrase ce qui s'est passé : le commentaire part dans le PDF.")
    try:
        jira_url = JiraConfig.from_env().url
    except Exception:
        jira_url = ""
    table, link_cfg = jira_link_config(blank_missing_text(atyp), jira_url)
    st.dataframe(table, hide_index=True, width="stretch", column_config=link_cfg)
    for _, row in atyp.iterrows():
        st.text_input(f"{row['Ticket']} — {row['Délai (j)']:.1f} j", value=notes["tickets"].get(row["Ticket"], ""),
                      key=f"committee_ticket_{mkey}_{row['Ticket']}", on_change=_save_notes,
                      placeholder="ex. en attente d'une livraison de la recette, bloquée par…")

st.divider()
st.subheader("④ Faits marquants et actions")
n1, n2 = st.columns(2)
n1.text_area("Faits marquants du mois", value=notes["faits_marquants"], key=f"committee_facts_{mkey}",
             on_change=_save_notes, height=150, placeholder="ex. pic d'anomalies après la version 3.2…")
n2.text_area("Actions et décisions", value=notes["actions"], key=f"committee_actions_{mkey}",
             on_change=_save_notes, height=150, placeholder="ex. revue des anomalies bloquées chaque lundi…")
st.caption("💾 Enregistré automatiquement à chaque modification (fichier committee_notes.json).")

# ---------------------------------------------------------------------------------------------------------
# ⑤ Figer les chiffres et exporter
# ---------------------------------------------------------------------------------------------------------
st.divider()
st.subheader("⑤ Figer et exporter")
figures = flatten_committee(c)
same_month = [s for s in load_snapshots() if s.get("mois") == mkey and str(s.get("commentaire", "")).startswith("Comité")]
e1, e2, e3 = st.columns(3)
if e1.button("📌 Figer les chiffres présentés", key="committee_freeze", width="stretch",
             help="Garde une photo datée des chiffres ci-dessus : ils peuvent changer après coup (tickets mis à jour "
                  "tardivement, configuration modifiée)."):
    save_snapshot(month, figures, config, read_version()[0], f"Comité {month_label} — {scope_label(c)}")
    st.success(f"Chiffres de {month_label} figés.")
    same_month = [s for s in load_snapshots() if s.get("mois") == mkey and str(s.get("commentaire", "")).startswith("Comité")]
e2.download_button(
    "📥 Télécharger le PDF du comité",
    data=lambda: build_committee_pdf(get_app_name(), c, load_notes(month)),
    file_name=f"comite_{mkey}.pdf", mime="application/pdf", on_click="ignore", width="stretch",
    help="Chiffres, délais par priorité, cas à expliquer avec leurs commentaires, sprints, faits marquants et actions.",
)


def _pptx() -> bytes:
    from services.export_pptx import build_committee_pptx
    return build_committee_pptx(get_app_name(), c, load_notes(month), st.session_state.get("committee_history"),
                                st.session_state.get("committee_vsm_history"))


e3.download_button(
    "📊 Télécharger la présentation (PowerPoint)", data=_pptx,
    file_name=f"comite_{mkey}.pptx", mime="application/vnd.openxmlformats-officedocument.presentationml.presentation",
    on_click="ignore", width="stretch",
    help="Une diapositive par section, graphiques PowerPoint modifiables (données, couleurs, libellés) : "
         "anomalies, délais par priorité, cas à expliquer, flux, chaîne de valeur, historiques sur 12 mois, "
         "sprints, faits marquants et actions.",
)
if same_month:
    last = same_month[-1]
    table = compare(last.get("chiffres") or {}, figures)
    changed = int((table["A changé"] == "oui").sum())
    st.caption(f"Dernière photo de ce mois : figée le {last['fige_le']} — {changed} chiffre(s) différent(s) aujourd'hui.")
    if changed:
        with st.expander("Voir ce qui a changé depuis la photo"):
            st.dataframe(table[table["A changé"] == "oui"], hide_index=True, width="stretch")

# ---------------------------------------------------------------------------------------------------------
# Historique : les mêmes chiffres sur 12 mois (recalculés), et ce qui avait été figé en comité
# ---------------------------------------------------------------------------------------------------------
st.divider()
st.subheader("📈 Historique des comités")
st.caption(f"12 mois jusqu'à {month_label}, même périmètre que ci-dessus. Trait plein : chiffres recalculés "
           "aujourd'hui ; croix : chiffres figés au moment du comité (s'il y en a eu).")
# Recalcul (~0,5 s) seulement si les tickets, la configuration, le mois ou le périmètre changent : pas à chaque
# commentaire saisi plus haut (chaque saisie réaffiche la page).
_hist_key = (fingerprint(df), str(sorted(config.items(), key=str)), mkey, measure, tuple(priorities), tuple(environments),
             grouping, len(issues))
if st.session_state.get("committee_history_key") != _hist_key:
    st.session_state["committee_history"] = committee_history(df, config, issues, month, 12, measure, priorities,
                                                              environments, by_resolution=grouping == "Résolution Jira")
    st.session_state["committee_history_key"] = _hist_key
history = st.session_state["committee_history"]
frozen = frozen_history(load_snapshots())
indicator = st.selectbox("Indicateur", [c_ for c_ in HISTORY_COLUMNS if c_ != "Mois"],
                         index=0, key="committee_history_indicator")
fig = go.Figure(go.Scatter(x=history["Mois"], y=history[indicator], mode="lines+markers", name="Recalculé",
                           connectgaps=False, hovertemplate="%{x|%m/%Y} : %{y}<extra>Recalculé</extra>"))
_frozen = frozen[frozen["Mois"].between(history["Mois"].min(), history["Mois"].max())].dropna(subset=[indicator])
if len(_frozen):
    fig.add_trace(go.Scatter(x=_frozen["Mois"], y=_frozen[indicator], mode="markers", name="Figé en comité",
                             marker=dict(symbol="x", size=11), hovertemplate="%{x|%m/%Y} : %{y}<extra>Figé</extra>"))
fig.update_xaxes(tickformat="%m/%Y", dtick="M1")
fig.update_layout(title=f"{indicator} — 12 derniers mois", yaxis_title=indicator, legend_title="")
st.plotly_chart(fig, width="stretch", key="committee_history_chart")
with st.expander("Voir l'historique en tableau"):
    _tbl = history.copy()
    _tbl["Mois"] = _tbl["Mois"].dt.strftime("%m/%Y")
    st.dataframe(_tbl, hide_index=True, width="stretch")
    st.download_button("⬇️ Exporter l'historique (CSV)", key="committee_history_csv",
                       data=_tbl.to_csv(index=False, sep=";", decimal=",").encode("utf-8-sig"),
                       file_name=f"historique_comites_{mkey}.csv", mime="text/csv")

# Chaîne de valeur sur 12 mois (efficacité de flux, temps de la chaîne), par projet × type.
st.markdown("**Chaîne de valeur sur 12 mois**")
_vsm_key = (fingerprint(df), str(sorted(config.items(), key=str)), mkey)
if st.session_state.get("committee_vsm_history_key") != _vsm_key:
    st.session_state["committee_vsm_history"] = vsm_history(df, config, month, 12)
    st.session_state["committee_vsm_history_key"] = _vsm_key
vsm_hist = st.session_state["committee_vsm_history"]
if vsm_hist.empty:
    st.caption("Aucun ticket terminé avec un historique de statuts sur ces 12 mois.")
else:
    h1, h2 = st.columns([1, 2])
    vsm_indicator = h1.selectbox("Indicateur de la chaîne", ["Efficacité (%)", "Chaîne (j)", "Tickets"],
                                 key="committee_vsm_indicator",
                                 help="Efficacité = travail / (travail + attente) ; chaîne = médianes des étapes "
                                      "additionnées (hors amont) ; tickets terminés dans le mois.")
    _groups = vsm_hist.groupby("Groupe")["Tickets"].sum().sort_values(ascending=False).index.tolist()
    vsm_groups = h2.multiselect("Projet · type", _groups, default=_groups[:4], key="committee_vsm_groups",
                                placeholder="Tous")
    _vh = vsm_hist[vsm_hist["Groupe"].isin(vsm_groups or _groups)]
    fig_v = go.Figure()
    for _g, _part in _vh.groupby("Groupe", sort=False):
        fig_v.add_trace(go.Scatter(x=_part["Mois"], y=_part[vsm_indicator], mode="lines+markers", name=_g,
                                   customdata=_part[["Tickets"]],
                                   hovertemplate="%{x|%m/%Y} : %{y}<br>%{customdata[0]} ticket(s)<extra>" + _g + "</extra>"))
    fig_v.update_xaxes(tickformat="%m/%Y", dtick="M1")
    fig_v.update_layout(title=f"{vsm_indicator} — 12 derniers mois", yaxis_title=vsm_indicator, legend_title="")
    st.plotly_chart(fig_v, width="stretch", key="committee_vsm_history_chart")
    st.caption("Un mois avec peu de tickets terminés donne une valeur peu fiable (voir le nombre au survol).")
    with st.expander("Voir la chaîne de valeur sur 12 mois en tableau"):
        _vt = _vh.copy()
        _vt["Mois"] = _vt["Mois"].dt.strftime("%m/%Y")
        st.dataframe(_vt, hide_index=True, width="stretch")
        st.download_button("⬇️ Exporter (CSV)", key="committee_vsm_history_csv",
                           data=_vt.to_csv(index=False, sep=";", decimal=",").encode("utf-8-sig"),
                           file_name=f"chaine_de_valeur_12_mois_{mkey}.csv", mime="text/csv")

# Toutes les photos figées (y compris celles du rapport mensuel de l'Accueil, avant la v173) : rien n'est perdu.
_all = load_snapshots()
if _all:
    with st.expander(f"📚 Toutes les photos figées ({len(_all)})"):
        st.dataframe(snapshots_table(_all), hide_index=True, width="stretch")
        _labels = [f"{x['mois']} — figée le {x['fige_le']} — {x.get('commentaire') or 'sans commentaire'}" for x in _all]
        _pick = st.selectbox("Voir les chiffres d'une photo", range(len(_all)), index=len(_all) - 1,
                             format_func=lambda i: _labels[i], key="committee_snapshot_pick")
        _fig = _all[_pick].get("chiffres") or {}
        st.dataframe(pd.DataFrame({"Indicateur": list(_fig), "Valeur figée": list(_fig.values())}),
                     hide_index=True, width="stretch")

