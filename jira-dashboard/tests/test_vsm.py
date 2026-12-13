"""Value Stream Map (services/vsm.py, onglet Flux « VSM ») : ordre des étapes, nature, statistiques."""

import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

from services.metrics import build_tickets_dataframe
from services.vsm import UPSTREAM, WAIT, WORK, compute_vsm, summarize
from tests.conftest import make_issue


@pytest.fixture
def cfg(config):
    return {**config, "closing_statuses": ["Fermé"], "active_statuses": ["En cours de dev", "En test"],
            "backlog_statuses": ["Open", "Go pour Dev"]}


def _issues():
    out = []
    for i, dev in enumerate([24, 48, 72, 96]):
        out.append(make_issue(f"LIMU-{i}", "Story", [(0, "Open"), (24, "Go pour Dev"), (48, "En cours de dev"),
                                                     (48 + dev, "Livré (LIMU)"), (72 + dev, "En test"),
                                                     (96 + dev, "Fermé")]))
    out.append(make_issue("LIMU-9", "Story", [(0, "Open"), (24, "En cours de dev")]))   # en cours
    return out


def test_steps_order_kind_and_stats(cfg):
    df = build_tickets_dataframe(_issues(), cfg)
    steps, tickets = compute_vsm(df, cfg)
    assert list(steps["Étape"]) == ["Open", "Go pour Dev", "En cours de dev", "Livré (LIMU)", "En test"]
    nature = dict(zip(steps["Étape"], steps["Nature"]))
    assert nature["En cours de dev"] == WORK and nature["Livré (LIMU)"] == WAIT and nature["Open"] == UPSTREAM
    dev = steps.set_index("Étape").loc["En cours de dev"]
    assert dev["Nb tickets"] == 4 and dev["Médiane (j)"] == pytest.approx(2.5) and dev["Moyenne (j)"] == pytest.approx(2.5)
    assert dev["P95 (j)"] == pytest.approx(pd.Series([1, 2, 3, 4]).quantile(0.95))
    assert len(tickets) == 4                                     # tickets terminés seulement
    s = summarize(steps, tickets, "Médiane")
    assert s["travail"] == pytest.approx(3.5) and s["attente"] == pytest.approx(1.0)
    assert s["efficacite"] == pytest.approx(350 / 4.5)
    assert len(compute_vsm(df, cfg, closed_only=False)[1]) == 5
    assert "Open" not in set(compute_vsm(df, cfg, include_upstream=False)[0]["Étape"])
    grouped, _ = compute_vsm(df, cfg, column_lookup={"Livré (LIMU)": "Dev", "En cours de dev": "Dev"})
    assert grouped.set_index("Étape").loc["Dev", "Médiane (j)"] == pytest.approx(3.5)


def test_tab_renders(cfg):
    df = build_tickets_dataframe(_issues(), cfg)

    def app(df, cfg):
        import streamlit as st
        from ui.flux_vsm import render_vsm
        st.title("x")
        render_vsm(df, cfg)

    at = AppTest.from_function(app, args=(df, cfg), default_timeout=60)
    at.run()
    assert not at.exception, [e.message for e in at.exception]
    assert at.metric[0].value == "4.5 j"                       # médianes hors amont : 2,5 + 1 + 1


def test_rework_comparison_and_committee_summary(cfg):
    from services.vsm import compare_steps, committee_vsm
    issues = _issues()
    # LIMU-0 : retour de En test vers En cours de dev avant la fermeture.
    issues[0] = make_issue("LIMU-0", "Story", [(0, "Open"), (24, "Go pour Dev"), (48, "En cours de dev"),
                                               (72, "Livré (LIMU)"), (96, "En test"), (120, "En cours de dev"),
                                               (144, "En test"), (168, "Fermé")])
    df = build_tickets_dataframe(issues, cfg)
    steps, tickets, rework = compute_vsm(df, cfg, with_rework=True)
    assert list(rework[["De", "Vers"]].itertuples(index=False, name=None)) == [("En test", "En cours de dev")]
    assert rework.iloc[0]["Nb tickets"] == 1 and rework.iloc[0]["% des tickets"] == 25.0
    table = compare_steps(steps.iloc[:3], steps, "Médiane", "avant", "récente")
    assert len(table) == len(steps) and table["Écart (j)"].iloc[:3].abs().max() == 0
    assert table["Médiane avant (j)"].iloc[3:].isna().all()
    month = committee_vsm(df, cfg, pd.Timestamp("2026-01-01"), pd.Timestamp("2026-02-01"))
    assert list(month["Projet"]) == ["LIMU"] and month.iloc[0]["Tickets"] == 4
    assert month.iloc[0]["Retour arrière le plus fréquent"] == "En test → En cours de dev (25 %)"
    assert "Livré (LIMU)" in month.iloc[0]["Attente la plus longue"]


def test_tab_comparison_modes(cfg):
    df = build_tickets_dataframe(_issues(), cfg)

    def app(df, cfg):
        import streamlit as st
        from ui.flux_vsm import render_vsm
        st.title("x")
        render_vsm(df, cfg)

    issues = _issues() + [make_issue("LIMU-50", "Anomalie", [(0, "Open"), (24, "En cours de dev"), (60, "En test"),
                                                            (72, "Fermé")])]
    df = build_tickets_dataframe(issues, cfg)
    at = AppTest.from_function(app, args=(df, cfg), default_timeout=60)
    at.run()
    for mode in ("Deux périodes", "Par projet", "Par type", "Par projet et type"):
        at.radio(key="vsm_compare").set_value(mode).run()
        assert not at.exception, (mode, [e.message for e in at.exception])
        titles = [m.value for m in at.markdown if m.value.startswith("####")]
        if mode == "Par type":
            assert titles == ["#### Story", "#### Anomalie"]          # du plus fourni au moins fourni
        if mode == "Par projet et type":
            assert titles == ["#### LIMU · Story", "#### LIMU · Anomalie"]


def test_committee_by_type_history_and_efficiency(cfg):
    from services.vsm import VSM_HISTORY_COLUMNS, committee_vsm, flow_efficiency, vsm_history
    issues = _issues() + [make_issue("LIMU-20", "Bug", [(0, "Open"), (24, "En cours de dev"), (48, "Livré (LIMU)"),
                                                        (96, "Fermé")])]
    df = build_tickets_dataframe(issues, cfg)
    month = committee_vsm(df, cfg, pd.Timestamp("2026-01-01"), pd.Timestamp("2026-02-01"))
    assert len(month) == 2 and month.iloc[0]["Tickets"] == 4            # Story d'abord (plus de tickets)
    assert month["Type"].nunique() == 2
    _, tickets = compute_vsm(df, cfg, include_upstream=False)
    work, wait = tickets["Travail (j)"].sum(), tickets["Attente (j)"].sum()
    assert flow_efficiency(tickets) == pytest.approx(work / (work + wait) * 100)
    assert flow_efficiency(tickets.iloc[0:0]) is None
    hist = vsm_history(df, cfg, pd.Timestamp("2026-01-01"), 12)
    assert list(hist.columns) == VSM_HISTORY_COLUMNS
    assert set(hist["Groupe"]) == {f"LIMU · {t}" for t in month["Type"]}
    assert hist["Tickets"].sum() == 5


def test_working_hours_basis_wip_and_alerts(cfg):
    from services.vsm import HOURS, committee_vsm, over_threshold
    df = build_tickets_dataframe(_issues(), cfg)
    steps, _ = compute_vsm(df, cfg)
    hours, _ = compute_vsm(df, cfg, time_basis=HOURS)
    dev = steps.set_index("Étape").loc["En cours de dev", "Médiane (j)"]
    dev_h = hours.set_index("Étape").loc["En cours de dev", "Médiane (j)"]
    assert dev_h == pytest.approx(dev)        # passages de journées pleines en semaine : 24 h = une journée de 8 h
    # LIMU-9 (en cours) est dans « En cours de dev » aujourd'hui.
    assert steps.set_index("Étape").loc["En cours de dev", "En cours"] == 1
    cfg2 = {**cfg, "vsm_step_alert_days": {"En cours de dev": 1, "En test": 10}}
    steps2, _ = compute_vsm(df, cfg2)
    assert list(over_threshold(steps2)["Étape"]) == ["En cours de dev"]
    month = committee_vsm(df, cfg2, pd.Timestamp("2026-01-01"), pd.Timestamp("2026-02-01"))
    assert month.iloc[0]["Étapes au-delà du seuil"].startswith("En cours de dev (2.5 j > 1 j)")


def test_hours_measure_matches_anomaly_rule(cfg):
    from services.vsm import HOURS
    # En dev du lundi 09:00 au mardi 11:00 : 8 h + 2 h = 10 h = 1,25 journée de 8 h (calendaire : 1,08 j).
    issue = make_issue("LIMU-50", "Story", [(0, "En cours de dev"), (26, "Fermé")],
                       created=pd.Timestamp("2026-01-05 09:00"))
    df = build_tickets_dataframe([issue], cfg)
    steps, _ = compute_vsm(df, cfg, time_basis=HOURS)
    assert steps.set_index("Étape").loc["En cours de dev", "Médiane (j)"] == pytest.approx(10 / 8)


def test_delivery_commitment_table():
    from services.flow_predictability import delivery_commitment_table
    scatter = pd.DataFrame({"Type": ["Story"] * 4 + ["Bug"] * 2, "Cycle Time (j)": [2, 4, 6, 30, 1, 3]})
    t = delivery_commitment_table(scatter, thresholds=(5, 10)).set_index("Groupe")
    assert t.loc["Tous", "n"] == 6 and t.loc["Story", "≤ 5 j (%)"] == 50 and t.loc["Bug", "≤ 5 j (%)"] == 100
    assert t.loc["Story", "Dispersion P85/P50"] == round(pd.Series([2, 4, 6, 30]).quantile(0.85) / 5, 1)
    assert delivery_commitment_table(pd.DataFrame()).empty


def test_status_loops_per_ticket(cfg):
    from services.status_loops import loop_distribution, status_loops, status_path
    t = lambda *names: [{"timestamp": pd.Timestamp("2026-01-05") + pd.Timedelta(hours=i), "from_status": a,
                         "to_status": b} for i, (a, b) in enumerate(zip(names, names[1:]))]
    ping = t("Open", "En cours de dev", "En test", "En cours de dev", "En test", "En cours de dev", "Fermé")
    r = status_loops(ping, ["Fermé"])
    assert r["Changements de statut"] == 6 and r["Allers-retours"] == 3
    assert r["Statuts revisités"] == "En cours de dev ×3, En test ×2"
    reopen = t("Open", "En cours de dev", "Fermé", "En cours de dev", "Fermé")
    assert status_loops(reopen, ["Fermé"])["Allers-retours"] == 1          # réouverture comptée une fois
    assert status_loops([], ["Fermé"], "Open") == {"Changements de statut": 0, "Allers-retours": 0,
                                                   "Statuts revisités": ""}
    assert status_path(ping)[:3] == ["Open", "En cours de dev", "En test"]
    assert loop_distribution([0, 0, 1, 2, 5, 3]) == {"0": 2, "1": 1, "2": 1, "3 et plus": 2}
    # Colonnes des tickets et du comité.
    issues = _issues()
    issues[0] = make_issue("LIMU-0", "Story", [(0, "Open"), (24, "En cours de dev"), (48, "En test"),
                                               (72, "En cours de dev"), (96, "En test"), (120, "Fermé")])
    df = build_tickets_dataframe(issues, cfg)
    row = df.set_index("Ticket").loc["LIMU-0"]
    assert row["Allers-retours"] == 2 and row["Statuts revisités"] == "En cours de dev ×2, En test ×2"
    from services.vsm import committee_vsm
    month = committee_vsm(df, cfg, pd.Timestamp("2026-01-01"), pd.Timestamp("2026-02-01"))
    assert month.iloc[0]["Avec allers-retours (%)"] == 25 and month.iloc[0]["Allers-retours / ticket"] == 0.5


def test_tab_shows_loops_block(cfg):
    issues = _issues()
    issues[0] = make_issue("LIMU-0", "Story", [(0, "Open"), (24, "En cours de dev"), (48, "En test"),
                                               (72, "En cours de dev"), (96, "En test"), (120, "Fermé")])
    df = build_tickets_dataframe(issues, cfg)

    def app(df, cfg):
        from ui.flux_vsm import render_vsm
        render_vsm(df, cfg)

    at = AppTest.from_function(app, args=(df, cfg), default_timeout=60)
    at.run()
    assert not at.exception, [e.message for e in at.exception]
    assert any("Allers-retours par ticket — 25 %" in e.label for e in at.expander)
    loops = [d.value for d in at.dataframe if "Parcours" in d.value.columns]
    assert loops and loops[0].iloc[0]["Ticket"] == "LIMU-0" and "En test → En cours de dev" in loops[0].iloc[0]["Parcours"]
