"""
ui/flux_vsm.py
==============
Onglet Flux « VSM » : chaîne de valeur du workflow (services/vsm.py). Une boîte par étape, dans l'ordre du
parcours, avec le temps passé (statistique au choix) ; dessous, l'échelle de temps travail / attente ;
synthèse (temps de la chaîne, efficacité) et tableau complet (moyenne, médiane, P85, P95). Arcs au-dessus
des boîtes : retours arrière les plus fréquents. Comparaison possible entre deux périodes, entre projets, entre types
de ticket ou entre couples projet × type.
"""

from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from services.formatting import fmt_days
from services.jira_fields import build_board_column_lookup
from services.vsm import HOURS, UPSTREAM, WAIT, WORK, compare_steps, compute_vsm, over_threshold, summarize

COLORS = {WORK: "#2e9e5b", WAIT: "#e69f00", UPSTREAM: "#9aa5b1"}
ALERT = "#d35400"
BASES = {"Selon delay_days": None, "Heures ouvrées (8 h)": HOURS}
STATS = ["Médiane", "Moyenne", "P85", "P95"]


MAX_ARCS = 5


def _plot(fig, key: str, filename: str = "vsm") -> None:
    """Graphique avec export PNG haute définition (icône 📷 de la barre d'outils du graphique)."""
    safe = "".join(ch if ch.isalnum() or ch in "-_" else "_" for ch in filename)
    st.plotly_chart(fig, width="stretch", key=key, config={
        "displaylogo": False,
        "toImageButtonOptions": {"format": "png", "filename": safe, "scale": 2, "width": 1400,
                                 "height": int(fig.layout.height or 400)},
    })
MAX_GROUPS = 6
GROUPINGS = {"Par projet": ["Projet"], "Par type": ["Type"], "Par projet et type": ["Projet", "Type"]}


def _figure(steps, stat: str, rework=None, title: str = "") -> go.Figure:
    col = f"{stat} (j)"
    fig = go.Figure()
    n = len(steps)
    pos = {name: i for i, name in enumerate(steps["Étape"])}
    arcs = rework.head(MAX_ARCS) if rework is not None and not rework.empty else None
    top = 2.45
    if arcs is not None:
        # Retours arrière : arc au-dessus des boîtes, de l'étape quittée vers l'étape reprise.
        for k, r in enumerate(arcs.itertuples(index=False)):
            a, b = pos[r.De] + 0.5, pos[r.Vers] + 0.5
            height = 2.55 + 0.22 * min(abs(a - b), 4) + 0.08 * k
            top = max(top, height + 0.1)
            width = 1 + min(r[4], 50) / 8
            fig.add_shape(type="path", path=f"M {a},2.36 Q {(a + b) / 2},{height + 0.15} {b},2.36",
                          line=dict(color="#c0392b", width=width, dash="dot"), opacity=0.7)
            peak = 0.5 * 2.36 + 0.5 * (height + 0.15)          # sommet de la courbe de Bézier
            fig.add_annotation(x=(a + b) / 2, y=peak + 0.09, text=f"↩ {r[4]:.0f} %", showarrow=False,
                               font=dict(size=11, color="#c0392b"), bgcolor="rgba(255,255,255,0.85)")
    alerts = set(over_threshold(steps, stat)["Étape"])
    for i in range(n):
        kind, value = steps.iloc[i]["Nature"], steps.iloc[i][col]
        x0, x1 = i + 0.08, i + 0.92
        # Boîte de l'étape (bordure épaisse orangée : au-delà du seuil d'alerte)
        fig.add_shape(type="rect", x0=x0, x1=x1, y0=1.35, y1=2.35, line=dict(color=COLORS[kind], width=2),
                      fillcolor=COLORS[kind], opacity=0.18, layer="below")
        if steps.iloc[i]["Étape"] in alerts:
            fig.add_shape(type="rect", x0=x0, x1=x1, y0=1.35, y1=2.35, line=dict(color=ALERT, width=4))
        name = str(steps.iloc[i]["Étape"])
        fig.add_annotation(x=i + 0.5, y=2.05, text=f"<b>{name if len(name) <= 18 else name[:17] + '…'}</b>",
                           showarrow=False, font=dict(size=12))
        wip = int(steps.iloc[i].get("En cours", 0) or 0)
        fig.add_annotation(x=i + 0.5, y=1.7, text=f"{kind}<br>{int(steps.iloc[i]['Nb tickets'])} tickets "
                           f"({steps.iloc[i]['% des tickets']:.0f} %)<br>{wip} en cours", showarrow=False,
                           font=dict(size=10))
        if i < n - 1:
            fig.add_annotation(x=i + 1.04, y=1.85, ax=i + 0.96, ay=1.85, xref="x", yref="y", axref="x", ayref="y",
                               text="", showarrow=True, arrowhead=2, arrowsize=1, arrowwidth=1.5)
        # Échelle de temps : attente / amont en haut, travail en bas
        y = 0.25 if kind == WORK else 0.85
        fig.add_shape(type="line", x0=i, x1=i + 1, y0=y, y1=y, line=dict(color=COLORS[kind], width=4))
        if i < n - 1:
            nxt = 0.25 if steps.iloc[i + 1]["Nature"] == WORK else 0.85
            if nxt != y:
                fig.add_shape(type="line", x0=i + 1, x1=i + 1, y0=y, y1=nxt, line=dict(color="#888", width=1))
        alert = steps.iloc[i]["Étape"] in alerts
        fig.add_annotation(x=i + 0.5, y=y + 0.18, text=f"<b>{'⚠ ' if alert else ''}{fmt_days(value)}</b>",
                           showarrow=False, font=dict(size=13, color=ALERT if alert else None))
        # Survol : toutes les statistiques
        fig.add_trace(go.Scatter(
            x=[i + 0.5], y=[1.85], mode="markers", marker=dict(size=40, opacity=0), showlegend=False,
            hovertemplate=(f"<b>{name}</b> ({kind})<br>{int(steps.iloc[i]['Nb tickets'])} tickets ; "
                           f"{int(steps.iloc[i].get('En cours', 0) or 0)} en cours aujourd'hui<br>"
                           + (f"Seuil d'alerte : {float(steps.iloc[i]['Seuil (j)']):g} j<br>"
                              if pd.notna(steps.iloc[i].get("Seuil (j)")) else "")
                           + "<br>".join(f"{s} : {fmt_days(steps.iloc[i][f'{s} (j)'])}" for s in STATS)
                           + "<extra></extra>")))
    if alerts:
        fig.add_trace(go.Scatter(x=[None], y=[None], mode="lines", line=dict(color=ALERT, width=4),
                                 name="Au-delà du seuil d'alerte"))
    for kind in (WORK, WAIT, UPSTREAM):
        if (steps["Nature"] == kind).any():
            fig.add_trace(go.Scatter(x=[None], y=[None], mode="lines", line=dict(color=COLORS[kind], width=4),
                                     name=kind))
    fig.update_xaxes(visible=False, range=[-0.05, n + 0.05])
    if arcs is not None:
        fig.add_trace(go.Scatter(x=[None], y=[None], mode="lines", line=dict(color="#c0392b", dash="dot"),
                                 name="Retour arrière (% des tickets)"))
    fig.update_yaxes(visible=False, range=[0, top])
    fig.update_layout(height=int(340 + 110 * (top - 2.45)), margin=dict(l=10, r=10, t=30, b=10),
                      plot_bgcolor="rgba(0,0,0,0)", legend=dict(orientation="h", y=-0.02),
                      title=title or f"Chaîne de valeur — {stat.lower()} par étape")
    return fig


def _visible(steps, rework, min_share):
    shown = steps[steps["% des tickets"] >= min_share].reset_index(drop=True)
    names = set(shown["Étape"])
    back = rework[rework["De"].isin(names) & rework["Vers"].isin(names)] if rework is not None else None
    return shown, back


def _metrics(s, upstream: bool, previous=None) -> None:
    def delta(key, fmt):
        if previous is None or previous.get(key) is None or s.get(key) is None:
            return None
        return fmt(s[key] - previous[key])
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Temps de la chaîne", fmt_days(s["chaine"]), delta=delta("chaine", lambda d: f"{d:+.1f} j"),
              delta_color="inverse", help="Somme de la statistique choisie sur les étapes affichées : lecture "
              "« VSM ». Ce n'est pas la même statistique du temps total par ticket (voir sous la carte).")
    m2.metric("Travail", fmt_days(s["travail"]), delta=delta("travail", lambda d: f"{d:+.1f} j"), delta_color="off")
    m3.metric("Attente" + (" + amont" if upstream else ""), fmt_days(s["attente"] + s["amont"]),
              delta=delta("attente", lambda d: f"{d:+.1f} j"), delta_color="inverse")
    m4.metric("Efficacité de flux", "—" if s["efficacite"] is None else f"{s['efficacite']:.0f} %",
              delta=delta("efficacite", lambda d: f"{d:+.0f} pts"), help="Travail / (travail + attente), hors amont.")


def _caption(s, stat, hidden) -> None:
    st.caption(
        f"Ligne basse = travail, ligne haute = attente / amont ; chiffre = {stat.lower()} de l'étape ; arcs rouges = "
        f"retours arrière les plus fréquents (% des tickets). Survolez une boîte pour toutes les statistiques ; "
        "📷 (barre d'outils du graphique) : télécharger la carte en image PNG pour une présentation. "
        f"{s['tickets']} ticket(s)" + (f" ; {hidden} étape(s) rare(s) masquée(s)" if hidden else "")
        + (" ; jours = journées ouvrées de 8 h" if st.session_state.get("vsm_basis", "").startswith("Heures") else "")
        + f". Temps total réel par ticket : médiane {fmt_days(s['total_mediane'])}, moyenne "
        f"{fmt_days(s['total_moyenne'])}, P85 {fmt_days(s['total_p85'])}, P95 {fmt_days(s['total_p95'])}."
    )


def _alerts(steps, stat: str) -> None:
    over = over_threshold(steps, stat)
    if not over.empty:
        st.warning("⚠️ Au-delà du seuil d'alerte (vsm_step_alert_days) : " + " ; ".join(
            f"**{r['Étape']}** {fmt_days(r[f'{stat} (j)'])} (seuil {float(r['Seuil (j)']):g} j)"
            for _, r in over.iterrows()))


def _rework_table(rework, key: str) -> None:
    if rework is None or rework.empty:
        st.caption("Aucun retour arrière entre les étapes affichées.")
        return
    with st.expander(f"↩️ Retours arrière ({len(rework)} type(s))"):
        st.caption("Passage d'une étape à une étape plus tôt dans le parcours (reprise, test en échec, complément "
                   "d'analyse...). « Nb retours » compte chaque passage ; « Nb tickets », les tickets concernés.")
        st.dataframe(rework, width="stretch", hide_index=True, key=key)


def _loops_block(df, tickets, key: str, config=None) -> None:
    """Allers-retours par ticket (retours dans un statut déjà visité, services/status_loops.py), sur les tickets
    de la carte."""
    from services.charts import flag_partial_period
    from services.status_loops import loop_distribution, loops_by_period, status_path
    from services.workflow_config import exclude_cancelled
    if "Allers-retours" not in df.columns or tickets is None or tickets.empty or "Ticket" not in df.columns:
        return
    part = df[df["Ticket"].isin(set(tickets["Ticket"]))]
    loops = pd.to_numeric(part["Allers-retours"], errors="coerce").fillna(0).astype(int)
    if part.empty:
        return
    share = 100 * float((loops > 0).mean())
    with st.expander(f"🔁 Allers-retours par ticket — {share:.0f} % des tickets en ont au moins un"):
        st.caption("Aller-retour = retour dans un statut déjà visité (ex. En cours de dev → En test → En cours de "
                   "dev : 1), quel que soit l'ordre du workflow ; les statuts de fin ne comptent pas (une "
                   "réouverture compte une fois). Colonnes aussi disponibles dans la page Tickets.")
        k1, k2, k3 = st.columns(3)
        k1.metric("Tickets avec au moins un aller-retour", f"{int((loops > 0).sum())} / {len(part)}")
        k2.metric("Allers-retours par ticket", f"{loops.mean():.1f}".replace(".", ","),
                  help="Moyenne sur tous les tickets de la carte, y compris ceux sans aller-retour.")
        k3.metric("Maximum", int(loops.max()))
        dist = loop_distribution(loops)
        fig = go.Figure(go.Bar(x=list(dist), y=list(dist.values()), text=list(dist.values()), textposition="outside",
                               marker_color=["#2e9e5b", "#e69f00", "#d35400", "#c0392b"]))
        fig.update_layout(height=260, margin=dict(t=40, b=10), title="Tickets par nombre d'allers-retours",
                          xaxis_title="Allers-retours", yaxis_title="Tickets")
        _plot(fig, f"vsm_loops_chart_{key}", "allers_retours")
        by_month = loops_by_period(exclude_cancelled(part, config or {}), "ME")
        if len(by_month) >= 2:
            fig_m = go.Figure(go.Scatter(x=by_month["Période"], y=by_month["Avec aller-retour (%)"], mode="lines+markers",
                                         customdata=by_month[["Tickets terminés", "Allers-retours"]],
                                         hovertemplate="%{x|%m/%Y} : %{y:.0f} %<br>%{customdata[0]} tickets terminés, "
                                                       "%{customdata[1]} allers-retours<extra></extra>",
                                         line=dict(color="#d35400")))
            fig_m.update_layout(height=260, margin=dict(t=40, b=10), yaxis=dict(range=[0, 105], title="% des tickets"),
                                title="Part des tickets avec au moins un aller-retour, par mois de fermeture")
            flag_partial_period(fig_m, "ME")
            _plot(fig_m, f"vsm_loops_month_{key}", "allers_retours_par_mois")
            st.caption("Les mois à peu de tickets terminés (survol : n) sont indicatifs.")
        top = part.assign(_n=loops).sort_values("_n", ascending=False)
        top = top[top["_n"] > 0].head(50)
        if not top.empty:
            table = pd.DataFrame({
                "Ticket": top["Ticket"], "Type": top.get("Type"), "Allers-retours": top["_n"],
                "Statuts revisités": top.get("Statuts revisités"),
                "Parcours": [" → ".join(status_path(t or [], cur)) for t, cur in
                             zip(top["_transitions"], top.get("Statut", pd.Series([None] * len(top))))],
            })
            st.dataframe(table, width="stretch", hide_index=True, key=f"vsm_loops_table_{key}")
            st.download_button("⬇️ Exporter (CSV)", table.to_csv(index=False, sep=";").encode("utf-8-sig"),
                               "allers_retours.csv", "text/csv", key=f"vsm_loops_csv_{key}")


def _period_split(df, months: int):
    end = pd.Timestamp.now().normalize() + pd.Timedelta(days=1)
    mid = end - pd.DateOffset(months=months)
    start = mid - pd.DateOffset(months=months)
    done = pd.to_datetime(df["Date fermeture"], errors="coerce") if "Date fermeture" in df.columns else pd.Series(pd.NaT, index=df.index)
    before = df[(done >= start) & (done < mid)]
    after = df[(done >= mid) & (done < end)]
    label = lambda a, b: f"{a:%d/%m/%Y} → {(b - pd.Timedelta(days=1)):%d/%m/%Y}"
    return before, after, label(start, mid), label(mid, end)


def render_vsm(filtered_df, config) -> None:
    st.subheader("🗺️ Value Stream Map du workflow")
    st.caption(
        "Les étapes dans l'ordre où les tickets les traversent, avec le temps passé dans chacune (cumulé si le "
        "ticket y revient) : **travail** (active_statuses), **attente** (autres statuts) et **amont** "
        "(backlog_statuses). Chaque projet et chaque type a son workflow : **filtrez sur un projet et un type** "
        "(barre latérale) pour une carte lisible."
    )
    c1, c2 = st.columns([1.4, 1])
    stat = c1.radio("Statistique", STATS, horizontal=True, key="vsm_stat",
                    help="Médiane : cas typique. Moyenne : tirée par les cas extrêmes. P85 / P95 : 85 % / 95 % "
                    "des tickets passent moins de temps dans l'étape.")
    lookup = None
    if config.get("board_columns"):
        if c2.radio("Étapes", ["Statuts", "Colonnes de board"], horizontal=True, key="vsm_group") == "Colonnes de board":
            lookup = build_board_column_lookup(config["board_columns"])
    t1, t2, t3 = st.columns(3)
    closed_only = t1.toggle("Tickets terminés seulement", value=True, key="vsm_closed",
                            help="Parcours complets. Décoché : les tickets en cours comptent aussi, jusqu'à "
                            "aujourd'hui (leur étape actuelle est alors sous-estimée).")
    upstream = t2.toggle("Inclure l'amont (backlog)", value=False, key="vsm_upstream",
                         help="Statuts de backlog_statuses (Open, Go pour Dev...) : attente avant le démarrage.")
    basis = BASES[t3.radio("Temps", list(BASES), horizontal=True, key="vsm_basis",
                           help="**Selon delay_days** : jours calendaires ou ouvrés de 24 h, comme le reste de la "
                           "page. **Heures ouvrées (8 h)** : seules comptent les heures de travail "
                           "(anomaly_working_hours, défaut 09:00-17:00) des jours ouvrés ; 1 j = 8 h, comme les "
                           "délais d'anomalies et les rapports mensuels. Une nuit ou un week-end d'attente ne "
                           "compte plus.")]
    mode = st.radio("Comparer", ["Non", "Deux périodes", "Par projet", "Par type", "Par projet et type"],
                    horizontal=True, key="vsm_compare",
                    help="**Deux périodes** : tickets terminés sur les N derniers mois vs les N mois d'avant. "
                    "**Par projet** / **par type** : une carte par projet ou par type de ticket (Story, Anomalie...), "
                    "chacun ayant son workflow. **Par projet et type** : une carte par couple (ex. LIMU · Story).")
    min_share = st.slider("Masquer les étapes traversées par moins de … % des tickets", 0, 50, 10, step=5,
                          key="vsm_min_share", help="Les étapes rares (contournements, statuts anciens) chargent "
                          "la carte sans changer la lecture.")
    options = dict(config=config, column_lookup=lookup, include_upstream=upstream, with_rework=True,
                   time_basis=basis)

    if mode == "Deux périodes":
        months = st.number_input("Durée de chaque période (mois)", 1, 12, 3, key="vsm_months")
        before, after, label_a, label_b = _period_split(filtered_df, int(months))
        a_steps, a_tickets, a_rework = compute_vsm(before, closed_only=True, **options)
        b_steps, b_tickets, b_rework = compute_vsm(after, closed_only=True, **options)
        if b_steps.empty:
            st.info(f"Aucun ticket terminé sur la période récente ({label_b}).")
            return
        a_shown, _ = _visible(a_steps, a_rework, min_share)
        b_shown, b_back = _visible(b_steps, b_rework, min_share)
        sa = summarize(a_shown, a_tickets, stat) if not a_shown.empty else None
        sb = summarize(b_shown, b_tickets, stat)
        st.markdown(f"**Période récente : {label_b}** — écarts vs {label_a}"
                    + (f" ({sa['tickets']} tickets)" if sa else " (aucun ticket terminé)"))
        _metrics(sb, upstream, sa)
        _alerts(b_shown, stat)
        _plot(_figure(b_shown, stat, b_back, f"{label_b} — {stat.lower()} par étape"), "vsm_chart_b", "vsm_periode_recente")
        _caption(sb, stat, len(b_steps) - len(b_shown))
        table = compare_steps(a_shown, b_shown, stat, "avant", "récente")
        if sa is not None:
            fig = go.Figure()
            for col, color in ((f"{stat} avant (j)", "#9aa5b1"), (f"{stat} récente (j)", "#2e6fb5")):
                fig.add_bar(x=table["Étape"], y=table[col], name=col.replace(f"{stat} ", "").replace(" (j)", ""),
                            marker_color=color)
            fig.update_layout(barmode="group", height=330, yaxis_title="Jours", margin=dict(t=40, b=10),
                              title=f"{stat} par étape : {label_a} vs {label_b}")
            _plot(fig, "vsm_compare_chart", "vsm_comparaison_periodes")
        st.dataframe(table.round(2), width="stretch", hide_index=True, key="vsm_compare_table")
        _rework_table(b_back, "vsm_rework_b")
        _loops_block(after, b_tickets, "periode", config)
        return

    if mode in GROUPINGS:
        columns = [c for c in GROUPINGS[mode] if c in filtered_df.columns]
        if len(columns) != len(GROUPINGS[mode]) or filtered_df.empty:
            st.info("Aucune donnée de projet / type dans la sélection.")
            return
        counts = filtered_df.groupby(columns, dropna=True).size().sort_values(ascending=False)
        groups = list(counts.index[:MAX_GROUPS])
        if len(counts) > MAX_GROUPS:
            st.caption(f"Les {MAX_GROUPS} groupes les plus fournis sur {len(counts)} : filtrez (barre latérale) pour "
                       "voir les autres.")
        for group in groups:
            values = group if isinstance(group, tuple) else (group,)
            mask = pd.Series(True, index=filtered_df.index)
            for col, value in zip(columns, values):
                mask &= filtered_df[col] == value
            label = " · ".join(str(v) for v in values)
            key = "_".join(str(v) for v in values)
            g_steps, g_tickets, g_rework = compute_vsm(filtered_df[mask], closed_only=closed_only, **options)
            st.markdown(f"#### {label}")
            if g_steps.empty:
                st.caption("Aucun parcours à cartographier.")
                continue
            shown, back = _visible(g_steps, g_rework, min_share)
            if shown.empty:
                st.caption("Aucune étape au-dessus du seuil.")
                continue
            s = summarize(shown, g_tickets, stat)
            _metrics(s, upstream)
            _alerts(shown, stat)
            _plot(_figure(shown, stat, back, f"{label} — {stat.lower()} par étape"), f"vsm_chart_{mode}_{key}",
                  f"vsm_{key}")
            _caption(s, stat, len(g_steps) - len(shown))
            _rework_table(back, f"vsm_rework_{mode}_{key}")
            _loops_block(filtered_df[mask], g_tickets, f"{mode}_{key}", config)
        return

    steps, tickets, rework = compute_vsm(filtered_df, closed_only=closed_only, **options)
    if steps.empty:
        st.info("Aucun parcours à cartographier sur cette sélection (pas de ticket terminé avec un historique).")
        return
    shown, back = _visible(steps, rework, min_share)
    if shown.empty:
        st.info("Aucune étape au-dessus de ce seuil : baissez-le.")
        return
    s = summarize(shown, tickets, stat)
    _metrics(s, upstream)
    _alerts(shown, stat)
    _plot(_figure(shown, stat, back), "vsm_chart", "vsm")
    _caption(s, stat, len(steps) - len(shown))
    _rework_table(back, "vsm_rework")
    _loops_block(filtered_df, tickets, "all", config)
    table = shown.copy()
    for col in ("Moyenne (j)", "Médiane (j)", "P85 (j)", "P95 (j)"):
        table[col] = table[col].round(2)
    st.dataframe(table, width="stretch", hide_index=True)
    st.download_button("⬇️ Exporter les étapes (CSV)",
                       table.to_csv(index=False, sep=";", decimal=",").encode("utf-8-sig"),
                       "vsm_etapes.csv", "text/csv", key="vsm_csv")
