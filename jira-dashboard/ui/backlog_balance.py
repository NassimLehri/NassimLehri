"""
ui/backlog_balance.py
=====================
Affichage du bilan du backlog rapproché (calcul : services/backlog_balance.py), repris à deux endroits :
Flux › Débit (tous les tickets filtrés) et Tests / Xray › Détail anomalies › backlog (par environnement).
"""

from __future__ import annotations

from typing import Any, Dict, List

import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st

from services.backlog_balance import (
    COL_CANCELLED, COL_CANCELLED_NEW, COL_CREATED, COL_DONE, COL_END, COL_ESTIMATED, COL_PERIOD,
    COL_REESTIMATED, COL_REOPENED, COL_START, compute_backlog_balance, nature_column, stock_by_nature, weeks_of_stock,
)
from services.df_fingerprint import HASH_FUNCS

_PERIODS_SHOWN = {"6 dernières": 6, "12 dernières": 12, "24 dernières": 24, "Toutes": None}


def _label(period: pd.Timestamp, freq: str) -> str:
    code = str(freq).upper()
    if code.startswith("ME") or code == "M":
        return period.strftime("%m/%Y")
    if code.startswith("QE") or code == "Q":
        return f"T{(period.month - 1) // 3 + 1} {period.year}"
    if code == "2QE":
        return f"S{1 if period.month <= 6 else 2} {period.year}"
    if code.startswith("YE") or code == "Y":
        return str(period.year)
    if code.startswith("W"):
        return f"sem. du {period:%d/%m/%Y}"
    return period.strftime("%d/%m/%Y")


def _points_changes(df: pd.DataFrame, config: Dict[str, Any], issues_list) -> Dict[str, List[Dict[str, Any]]]:
    """Changements d'estimation (Story Points) de chaque ticket, lus dans l'historique Jira chargé."""
    from services.estimation_stability import extract_story_points_changes
    issues = {i.get("key"): i for i in (issues_list or []) if isinstance(i, dict)}
    by_project = config.get("story_points_field_by_project") or {}
    names = config.get("story_points_changelog_field_names") or None
    out = {}
    for key in df["Ticket"]:
        issue = issues.get(key)
        if issue is None:
            continue
        project = str(key).rsplit("-", 1)[0]
        field = by_project.get(project) or config.get("story_points_field")
        out[key] = extract_story_points_changes(issue, field, names)
    return out


@st.cache_data(hash_funcs=HASH_FUNCS, show_spinner=False, max_entries=20)
def _balance(df: pd.DataFrame, config: Dict[str, Any], freq: str, in_points: bool, today: str, _issues) -> Dict[str, Any]:
    """Calcul mis en cache : refait seulement si les tickets (empreinte du tableau), la configuration, la
    granularité, l'unité ou l'heure changent. `_issues` (historique Jira, non haché) suit toujours le tableau :
    ils sont chargés ensemble."""
    points = _points_changes(df, config, _issues) if in_points else None
    return compute_backlog_balance(df, config, freq=freq, points=points)


@st.cache_data(hash_funcs=HASH_FUNCS, show_spinner=False, max_entries=10)
def _nature_balances(df: pd.DataFrame, config: Dict[str, Any], freq: str, in_points: bool, today: str, col: str,
                     _issues) -> Dict[str, pd.DataFrame]:
    """Bilans de toutes les natures en UN appel mis en cache (une entrée par appel : beaucoup de types ne chassent
    pas le bilan global du cache)."""
    points = _points_changes(df, config, _issues) if in_points else None
    return {str(name): compute_backlog_balance(part, config, freq=freq,
                                               points=({k: v for k, v in points.items() if k in set(part["Ticket"])}
                                                       if points is not None else None))["bilan"]
            for name, part in df.groupby(df[col].fillna("Non renseigné"), sort=False)}


def _nature_block(df, config, freq, in_points, view, labels, unit_word, key) -> None:
    """Stock par nature (type ou groupe de type), sur les périodes affichées : même calcul que le bilan, par nature."""
    col = nature_column(df)
    if col is None or df[col].nunique(dropna=True) < 2:
        return
    if not st.toggle(f"Ventiler le stock par {'groupe de type' if col == 'Type Groupe' else 'type'}",
                     key=f"{key}_nature",
                     help="Même calcul que le bilan, nature par nature (valeurs actuelles des tickets) : la somme "
                          "des natures redonne le stock."):
        return
    bilans = _nature_balances(df, config, freq, in_points, pd.Timestamp.now().strftime("%Y-%m-%d %H"), col,
                              st.session_state.get("issues"))
    frame = stock_by_nature(bilans, list(view[COL_PERIOD]))
    if frame.empty or not frame.shape[1]:
        return
    fig = go.Figure([go.Bar(x=labels, y=frame[name].values, name=name) for name in frame.columns])
    fig.update_layout(barmode="stack", height=360, title=f"Stock en fin de période par nature ({unit_word})",
                      legend=dict(orientation="h", y=-0.15), margin=dict(t=50))
    st.plotly_chart(fig, width="stretch", key=f"{key}_nature_chart")
    last = frame.iloc[-1]
    total = float(last.sum())
    st.caption("Stock actuel : " + " · ".join(
        f"{name} {value:g}" + (f" ({100 * value / total:.0f} %)" if total else "") for name, value in last.items()))


def render_backlog_balance(df: pd.DataFrame, config: Dict[str, Any], freq: str, granularite: str,
                           key: str, scope: str = "tickets") -> None:
    """Bilan entrées / sorties du backlog, période par période, avec contrôle de rapprochement."""
    st.markdown("#### ⚖️ Bilan du backlog : entrées, sorties, stock")
    st.caption(
        f"Chaque {granularite.lower()} : **stock début + créés + réouverts − livrés − annulés = stock fin**. "
        "Le stock = tickets créés ni terminés ni annulés (natures « fin » et « annulé » de la table des statuts), "
        "reconstitué d'après l'historique. **Annulés** = tous ceux annulés dans la période, quelle que soit leur "
        "date de création (c'est ce qui fait tomber juste le stock) ; **dont annulés créés dans la période** = part "
        "des entrées annulées aussitôt (doublons, faux positifs). Un ticket fermé avec une résolution d'annulation "
        "(`cancelled_resolutions`) compte comme annulé. Périmètre : valeurs actuelles des tickets."
    )
    if df is None or df.empty:
        st.info(f"Aucun {scope[:-1] if scope.endswith('s') else scope} dans la sélection actuelle.")
        return
    has_points = "Story Points" in df.columns and pd.to_numeric(df["Story Points"], errors="coerce").fillna(0).gt(0).any()
    c1, c2 = st.columns(2)
    unit = c1.radio("Mesurer en", ["Nombre de tickets", "Story Points"] if has_points else ["Nombre de tickets"],
                    horizontal=True, key=f"{key}_unite",
                    help="En points : seulement utile pour les types estimés (Stories, Demandes chiffrées). Les "
                         "ré-estimations d'un ticket du stock forment leur propre colonne ; la part du stock estimé "
                         "est donnée, car un stock en points qui baisse peut venir de tickets non estimés.")
    shown = c2.selectbox("Périodes affichées", list(_PERIODS_SHOWN), index=1, key=f"{key}_periodes")
    in_points = unit == "Story Points"
    result = _balance(df, config, freq, in_points, pd.Timestamp.now().strftime("%Y-%m-%d %H"),
                      st.session_state.get("issues"))
    bilan = result["bilan"]
    if bilan.empty:
        st.info("Aucun ticket daté dans la sélection actuelle.")
        return
    n = _PERIODS_SHOWN[shown]
    view = bilan.tail(n) if n else bilan
    labels = [_label(p, freq) for p in view[COL_PERIOD]]
    labels[-1] += " (en cours)"
    unit_word = "points" if in_points else "tickets"

    last = view.iloc[-1]
    first = view.iloc[0]
    m = st.columns(5)
    m[0].metric(f"Stock actuel ({unit_word})", f"{last[COL_END]:g}",
                delta=f"{last[COL_END] - first[COL_START]:+g} depuis le début de l'affichage", delta_color="inverse")
    entered = view[COL_CREATED].sum() + view[COL_REOPENED].sum()
    # Les ré-estimations nettes peuvent être négatives : elles ne sont pas mélangées aux entrées, mais affichées à part.
    reestimated = view[COL_REESTIMATED].sum() if in_points and COL_REESTIMATED in view.columns else None
    m[1].metric("Entrées (créés + réouverts)", f"{entered:g}",
                delta=(f"{reestimated:+g} en ré-estimations" if reestimated else None), delta_color="inverse")
    m[2].metric("Sorties (livrés + annulés)", f"{view[COL_DONE].sum() + view[COL_CANCELLED].sum():g}")
    created_total = view[COL_CREATED].sum()
    m[3].metric("Créés puis annulés dans la période", f"{view[COL_CANCELLED_NEW].sum():g}",
                delta=(f"{100 * view[COL_CANCELLED_NEW].sum() / created_total:.1f} % des créés".replace(".", ",")
                       if created_total else None),
                delta_color="off")
    stock_weeks = weeks_of_stock(view)
    m[4].metric("Semaines de stock", "—" if stock_weeks["semaines"] is None else f"{stock_weeks['semaines']:g}".replace(".", ","),
                delta=(None if stock_weeks["debit_hebdo"] is None
                       else f"{stock_weeks['debit_hebdo']:g} livrés / semaine".replace(".", ",")),
                delta_color="off",
                help="Stock actuel ÷ livrés par semaine, débit mesuré sur les périodes complètes affichées (la "
                     "période en cours est écartée) : le temps qu'il faudrait pour vider le stock au rythme actuel, "
                     "sans nouvelle entrée. « — » : aucun ticket livré sur les périodes complètes.")

    # Deux graphiques sur le même axe des périodes : stock (haut), entrées / sorties (bas). Un second axe vertical
    # superposé alignait le zéro du stock sur celui des barres : la courbe semblait passer sous zéro.
    fig = make_subplots(rows=2, cols=1, shared_xaxes=True, row_heights=[0.35, 0.65], vertical_spacing=0.06,
                        subplot_titles=(f"Stock en fin de période ({unit_word})",
                                        f"Entrées (+) et sorties (−) par période ({unit_word})"))
    fig.add_trace(go.Scatter(x=labels, y=view[COL_END], name=COL_END, mode="lines+markers+text",
                             text=[f"{v:g}" for v in view[COL_END]], textposition="top center",
                             line=dict(color="#ff7f0e", width=3)), row=1, col=1)
    for col, color, s in ((COL_CREATED, "#1F4E79", 1), (COL_REOPENED, "#9467bd", 1), (COL_REESTIMATED, "#8c8c8c", 1),
                          (COL_DONE, "#2ca02c", -1), (COL_CANCELLED, "#d62728", -1)):
        if col in view.columns and view[col].abs().sum():
            fig.add_trace(go.Bar(x=labels, y=s * view[col], name=col if s > 0 else f"{col} (−)", marker_color=color),
                          row=2, col=1)
    low = min(0.0, float(view[COL_END].min()))
    fig.update_yaxes(range=[low * 1.2, max(float(view[COL_END].max()), 1.0) * 1.2], row=1, col=1)   # place des étiquettes
    fig.update_layout(barmode="relative", height=620, legend=dict(orientation="h", y=-0.12))
    st.plotly_chart(fig, width="stretch", key=f"{key}_chart")

    _nature_block(df, config, freq, in_points, view, labels, unit_word, key)

    table = view.copy()
    table[COL_PERIOD] = labels
    if in_points and COL_ESTIMATED in table.columns:
        table[COL_ESTIMATED] = table[COL_ESTIMATED].map(lambda v: "—" if v is None or pd.isna(v) else f"{v:.0f} %")
    st.dataframe(table, width="stretch", hide_index=True)

    # Contrôle : l'historique reconstitué doit retrouver les tickets ouverts d'après leur statut actuel.
    if not in_points:
        gaps = result["ecarts"]
        if gaps.empty and int(bilan[COL_END].iloc[-1]) == result["stock_actuel"]:
            st.caption(f"✅ Contrôle : le stock reconstitué ({result['stock_actuel']}) correspond aux tickets ouverts "
                       "d'après leur statut actuel.")
        else:
            st.warning(
                f"Contrôle : le stock reconstitué ({int(bilan[COL_END].iloc[-1])}) diffère des tickets ouverts d'après "
                f"leur statut actuel ({result['stock_actuel']}) : {len(gaps)} ticket(s) dont l'historique des statuts "
                "ne mène pas au statut actuel (historique incomplet ou statut modifié sans transition).", icon="⚠️")
            with st.expander(f"Voir les {len(gaps)} ticket(s) en écart"):
                st.dataframe(gaps, width="stretch", hide_index=True)
    elif COL_REESTIMATED in view.columns:
        st.caption("En points, chaque ticket compte pour son estimation au moment de l'événement (création, sortie, "
                   "réouverture) ; une estimation modifiée pendant qu'il est dans le stock est dans « Ré-estimations ». "
                   "Les tickets jamais estimés comptent pour 0 point.")
