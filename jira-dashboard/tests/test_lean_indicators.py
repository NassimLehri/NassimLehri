"""Indicateurs repris des rapports Lean / anomalies (v199) : prévisibilité Lead / Cycle Time par type ou priorité,
séjours de moins d'une heure, semaines de stock, stock par nature, revue de file (P85), inflation des priorités,
allers-retours par mois, alertes de fiabilité."""

import pandas as pd
import pytest

from services.backlog_balance import compute_backlog_balance, stock_by_nature, weeks_of_stock
from services.flow_predictability import delivery_commitment_table
from services.home_signals import (aged_open_tickets, priority_inflation_signal, rework_signal, settings,
                                   short_stays_signal, unknown_settings)
from services.priority_inflation import initial_priority, priority_inflation, priority_rank
from services.status_loops import loops_by_period
from services.time_per_status import compute_status_stays, short_stays_summary

CONFIG = {"closing_statuses": ["Fermé"], "cancelled_statuses": ["Annulé"]}
NOW = pd.Timestamp("2026-06-15 12:00")


def _t(when, a, b):
    return {"timestamp": pd.Timestamp(when), "from_status": a, "to_status": b}


# --- Prévisibilité ---------------------------------------------------------------------------------------------
def test_commitment_on_lead_time_by_priority():
    df = pd.DataFrame({"Priorité": ["High"] * 4 + [None] * 2, "Lead Time (j)": [5, 15, 30, 70, 100, None],
                       "Cycle Time (j)": [1, 2, 3, 4, 5, 6]})
    t = delivery_commitment_table(df, group="Priorité", measure="Lead Time (j)").set_index("Groupe")
    assert list(t.columns[-4:]) == ["≤ 10 j (%)", "≤ 20 j (%)", "≤ 40 j (%)", "≤ 80 j (%)"]   # seuils du Lead Time
    assert t.loc["Tous", "n"] == 5 and t.loc["High", "≤ 20 j (%)"] == 50 and t.loc["Non renseigné", "n"] == 1
    assert list(t.index) == ["Tous", "High", "Non renseigné"]   # les groupes les plus fournis d'abord
    assert delivery_commitment_table(df, measure="Absente").empty


# --- Séjours de moins d'une heure ------------------------------------------------------------------------------
def test_status_stays():
    df = pd.DataFrame([
        # A : Open 2 j, En cours 10 min, En test 1 j, Fermé (pas un séjour)
        {"Date création": pd.Timestamp("2026-06-01"), "Statut": "Fermé", "_transitions": [
            _t("2026-06-03", "Open", "En cours"), _t("2026-06-03 00:10", "En cours", "En test"),
            _t("2026-06-04", "En test", "Fermé")]},
        # B : Open 30 min, puis En cours depuis le 10 juin (en cours)
        {"Date création": pd.Timestamp("2026-06-10"), "Statut": "En cours", "_transitions": [
            _t("2026-06-10 00:30", "Open", "En cours")]},
        # C : jamais bougé, toujours Open
        {"Date création": pd.Timestamp("2026-06-14 12:00"), "Statut": "Open", "_transitions": []},
        # D : annulé aussitôt : le séjour Open compte, l'annulation non
        {"Date création": pd.Timestamp("2026-06-01"), "Statut": "Annulé", "_transitions": [
            _t("2026-06-01 00:05", "Open", "Annulé")]},
    ])
    s = compute_status_stays(df, CONFIG, now=NOW).set_index("Statut")
    assert set(s.index) == {"Open", "En cours", "En test"}
    assert (s.loc["Open", "Séjours terminés"], s.loc["Open", "Séjours < 1 h"], s.loc["Open", "Tickets en cours"]) == (3, 2, 1)
    assert (s.loc["En cours", "Séjours terminés"], s.loc["En cours", "Séjours < 1 h"]) == (1, 1)
    assert s.loc["En cours", "Tickets en cours"] == 1 and s.loc["En cours", "Ancienneté médiane dans le statut (j)"] == 5.5
    assert short_stays_summary(s.reset_index()) == {"sejours": 5, "courts": 3, "part": 60.0}
    assert compute_status_stays(pd.DataFrame(), CONFIG).empty


# --- Semaines de stock et stock par nature --------------------------------------------------------------------
def _backlog():
    rows = []
    for i in range(12):   # 12 stories créées en janvier, 1 livrée par semaine à partir de février
        rows.append({"Ticket": f"S-{i}", "Type": "Story", "Date création": pd.Timestamp("2026-01-05"),
                     "Statut": "Fermé" if i < 8 else "Open",
                     "_transitions": [_t(pd.Timestamp("2026-02-02") + pd.Timedelta(weeks=i), "Open", "Fermé")] if i < 8 else []})
    for i in range(3):
        rows.append({"Ticket": f"B-{i}", "Type": "Bug", "Date création": pd.Timestamp("2026-03-10"), "Statut": "Open",
                     "_transitions": []})
    return pd.DataFrame(rows)


def test_weeks_of_stock():
    bilan = compute_backlog_balance(_backlog(), CONFIG, freq="ME", now=pd.Timestamp("2026-04-15"))["bilan"]
    w = weeks_of_stock(bilan)
    # Périodes complètes : janvier à mars (12,7 semaines), 8 livrés ; stock actuel 4 + 3 = 7.
    weeks = (pd.Timestamp("2026-04-01") - pd.Timestamp("2026-01-01")).days / 7
    assert w["debit_hebdo"] == round(8 / weeks, 2) and w["semaines"] == round(7 / (8 / weeks), 1)
    assert weeks_of_stock(bilan.tail(1))["semaines"] is None   # pas de période complète


def test_stock_by_nature_adds_up():
    df = _backlog()
    total = compute_backlog_balance(df, CONFIG, freq="ME", now=pd.Timestamp("2026-04-15"))["bilan"]
    parts = {t: compute_backlog_balance(p, CONFIG, freq="ME", now=pd.Timestamp("2026-04-15"))["bilan"]
             for t, p in df.groupby("Type")}
    frame = stock_by_nature(parts, list(total["Période"]))
    assert list(frame.columns) == ["Story", "Bug"]   # la plus lourde d'abord
    assert (frame.sum(axis=1).values == total["Stock fin"].values).all()
    assert frame["Bug"].iloc[0] == 0   # avant le premier bug


# --- Revue de file ---------------------------------------------------------------------------------------------
def test_aged_open_tickets():
    done = [{"Ticket": f"D-{i}", "Type": "Story", "Lead Time (j)": 10 + i, "Date création": NOW - pd.Timedelta(days=40),
             "Date fermeture": NOW - pd.Timedelta(days=5), "Statut": "Fermé"} for i in range(10)]
    open_ = [{"Ticket": "O-old", "Type": "Story", "Lead Time (j)": None, "Date création": NOW - pd.Timedelta(days=30),
              "Date fermeture": pd.NaT, "Statut": "Open"},
             {"Ticket": "O-new", "Type": "Story", "Lead Time (j)": None, "Date création": NOW - pd.Timedelta(days=2),
              "Date fermeture": pd.NaT, "Statut": "Open"},
             {"Ticket": "O-bug", "Type": "Bug", "Lead Time (j)": None, "Date création": NOW - pd.Timedelta(days=300),
              "Date fermeture": pd.NaT, "Statut": "Open"}]   # pas de repère pour les bugs (moins de 10 terminés)
    late = aged_open_tickets(pd.DataFrame(done + open_), NOW)
    assert list(late["Ticket"]) == ["O-old"] and late["Repère P85 du type (j)"].iloc[0] == pytest.approx(17.6, abs=0.05)


# --- Inflation des priorités -----------------------------------------------------------------------------------
def test_priority_levels():
    assert priority_rank("Highest") == 0 and priority_rank("  très HAUTE ") == 0 and priority_rank("1 - Bloquant") == 0
    assert priority_rank("Haute") == 1 and priority_rank("Moyenne") == 2 and priority_rank("Mineure") == 3
    assert priority_rank("Sans avis") is None
    changes = [{"timestamp": pd.Timestamp("2026-02-01"), "from": "High", "to": "Highest"},
               {"timestamp": pd.Timestamp("2026-01-10"), "from": "Low", "to": "High"}]
    assert initial_priority("Highest", changes) == "Low" and initial_priority("High", []) == "High"


def test_priority_inflation():
    df = pd.DataFrame([
        {"Date création": pd.Timestamp("2026-01-05"), "Priorité": "Medium", "_priority_changes": []},
        {"Date création": pd.Timestamp("2026-01-06"), "Priorité": "High", "_priority_changes": [
            {"timestamp": pd.Timestamp("2026-01-20"), "from": "Low", "to": "High"}]},
        {"Date création": pd.Timestamp("2026-02-05"), "Priorité": "High", "_priority_changes": []},
        {"Date création": pd.Timestamp("2026-02-06"), "Priorité": "Highest", "_priority_changes": []},
        {"Date création": pd.Timestamp("2026-02-07"), "Priorité": "Inconnue", "_priority_changes": []},
    ])
    summary, mix = priority_inflation(df, "ME")
    jan, feb = summary.iloc[0], summary.iloc[1]
    assert (jan["Tickets créés"], jan["Priorité haute à la création (%)"], jan["Rehaussés ensuite (%)"]) == (2, 0.0, 50.0)
    assert (feb["Tickets créés"], feb["Priorité haute à la création (%)"], feb["Priorités reconnues (%)"]) == (3, 100.0, 66.7)
    assert list(mix["Priorité à la création"].cat.categories) == ["Highest", "High", "Medium", "Low", "Inconnue"]
    s2, _ = priority_inflation(df, "2QE")
    assert list(s2["Période"]) == [pd.Timestamp("2026-01-01")]


# --- Allers-retours par mois -----------------------------------------------------------------------------------
def test_loops_by_period():
    df = pd.DataFrame({"Allers-retours": [0, 2, 1, 0, None], "Date fermeture": [
        pd.Timestamp("2026-01-05"), pd.Timestamp("2026-01-20"), pd.Timestamp("2026-02-02"), pd.Timestamp("2026-02-03"), pd.NaT]})
    out = loops_by_period(df, "ME")
    assert list(out["Tickets terminés"]) == [2, 2] and list(out["Avec aller-retour (%)"]) == [50.0, 50.0]
    assert list(out["Allers-retours"]) == [2, 1]


# --- Alertes de fiabilité --------------------------------------------------------------------------------------
def test_reliability_settings():
    cfg = {"home_signals": {"sejours_courts_pct": 40, "desactives": ["retours"]}}
    assert settings(cfg)["sejours_courts_pct"] == 40 and "retours" in settings(cfg)["desactives"]
    assert unknown_settings(cfg) == []


def test_short_stays_signal():
    rows = [{"Date création": NOW - pd.Timedelta(days=10), "Statut": "Fermé", "_transitions": [
        _t(NOW - pd.Timedelta(days=9), "Open", "En cours"), _t(NOW - pd.Timedelta(days=9) + pd.Timedelta(minutes=5),
                                                              "En cours", "Fermé")]} for _ in range(30)]
    out = short_stays_signal(pd.DataFrame(rows), CONFIG, NOW, 30)
    assert len(out) == 1 and "50 %" in out[0]["texte"] and out[0]["onglet"] == "goulot"
    assert not short_stays_signal(pd.DataFrame(rows), CONFIG, NOW, 60)


def test_priority_and_rework_signals():
    def rows(days_ago, priority, loops, n):
        return [{"Date création": NOW - pd.Timedelta(days=days_ago), "Date fermeture": NOW - pd.Timedelta(days=days_ago - 1),
                 "Priorité": priority, "_priority_changes": [], "Allers-retours": loops} for _ in range(n)]
    df = pd.DataFrame(rows(150, "Medium", 0, 10) + rows(150, "High", 0, 2) + rows(30, "High", 1, 9) + rows(30, "Low", 0, 3))
    prio = priority_inflation_signal(df, NOW)
    assert len(prio) == 1 and "75 %" in prio[0]["texte"] and "17 %" in prio[0]["texte"]
    rework = rework_signal(df, NOW)
    assert len(rework) == 1 and "75 %" in rework[0]["texte"] and "0 %" in rework[0]["texte"]
    assert not rework_signal(df.iloc[:12], NOW)   # moins de 10 tickets récents


# --- Pages : chaque onglet modifié s'ouvre sans erreur et montre son bloc -------------------------------------
@pytest.mark.parametrize("tab", ["previsibilite", "goulot", "cos", "aging", "vsm", "debit"])
def test_flux_tabs(tab, config, monkeypatch):
    from services.tab_links import TABS
    from tests.test_backlog_balance import _page
    at = _page("03_Flux.py", config, monkeypatch, dict(TABS["vues/03_Flux.py"][tab]))
    assert not at.exception, [e.message for e in at.exception]
    text = " ".join([m.value for m in at.markdown] + [c.value for c in at.caption] + [e.label for e in at.expander])
    expected = {"previsibilite": "Tableau de prévisibilité", "goulot": "Séjours", "cos": "Inflation des priorités",
                "aging": "Revue de file", "vsm": "VSM", "debit": "Bilan du backlog"}[tab]
    assert expected in text or any(expected in str(m.value) for m in at.markdown), tab
    if tab == "previsibilite":
        at.radio(key="commitment_measure").set_value("Lead Time (j)").run()
        at.radio(key="commitment_group").set_value("Priorité").run()
        assert not at.exception
    if tab == "debit" and at.toggle(key="flux_bilan_nature") is not None:
        at.toggle(key="flux_bilan_nature").set_value(True).run()
        assert not at.exception, [e.message for e in at.exception]


# --- Cas relevés par la revue de code ---------------------------------------------------------------------------
def test_priority_labels_compound_and_negated():
    assert priority_rank("Non urgent") is None and priority_rank("Not critical") is None
    assert priority_rank("1 - Très haute") == 0 and priority_rank("Très basse (P5)") == 4


def test_missing_priority_is_kept_in_the_mix():
    df = pd.DataFrame([{"Date création": pd.Timestamp("2026-03-05"), "Priorité": float("nan"), "_priority_changes": []},
                       {"Date création": pd.Timestamp("2026-03-06"), "Priorité": "Low", "_priority_changes": [
                           {"timestamp": pd.Timestamp("2026-03-07"), "from": None, "to": "Low"}]},
                       {"Date création": pd.Timestamp("2026-03-07"), "Priorité": "Custom", "_priority_changes": [
                           {"timestamp": pd.Timestamp("2026-03-08"), "from": "Medium", "to": "Custom"}]}])
    summary, mix = priority_inflation(df, "ME")
    assert mix["Tickets"].sum() == summary["Tickets créés"].sum() == 3
    assert "Non renseignée" in set(mix["Priorité à la création"])
    # « Rehaussés » : sur les tickets dont les deux priorités sont reconnues (Custom ne l'est pas) -> 0 / 1
    assert summary["Rehaussés ensuite (%)"].iloc[0] == 0.0


def test_cancelled_tickets_are_left_out_of_aged_and_rework_signals():
    from services.home_signals import aged_tickets_signal
    cfg = {"cancelled_statuses": ["Annulé"]}
    done = [{"Ticket": f"D-{i}", "Type": "Story", "Statut": "Fermé", "Lead Time (j)": 10,
             "Date création": NOW - pd.Timedelta(days=20), "Date fermeture": NOW - pd.Timedelta(days=5)} for i in range(10)]
    cancelled = {"Ticket": "X", "Type": "Story", "Statut": "Annulé", "Lead Time (j)": None,
                 "Date création": NOW - pd.Timedelta(days=200), "Date fermeture": pd.NaT}
    df = pd.DataFrame(done + [cancelled])
    assert aged_tickets_signal(df, NOW) and not aged_tickets_signal(df, NOW, config=cfg)

    def rows(days_ago, status, loops, n):
        return [{"Statut": status, "Date fermeture": NOW - pd.Timedelta(days=days_ago), "Allers-retours": loops}
                for _ in range(n)]
    # 10 tickets livrés récents dont 5 avec un retour (50 %), noyés par 60 annulations sans retour (7 %)
    df = pd.DataFrame(rows(150, "Fermé", 0, 10) + rows(30, "Fermé", 1, 5) + rows(30, "Fermé", 0, 5)
                      + rows(30, "Annulé", 0, 60))
    assert not rework_signal(df, NOW, 10) and rework_signal(df, NOW, 10, config=cfg)


def test_status_stays_age_follows_the_clock():
    df = pd.DataFrame([{"Date création": pd.Timestamp("2026-06-01"), "Statut": "Open", "_transitions": []}])
    first = compute_status_stays(df, CONFIG, now=pd.Timestamp("2026-06-02"))
    later = compute_status_stays(df, CONFIG, now=pd.Timestamp("2026-06-05"))
    assert first["Ancienneté médiane dans le statut (j)"].iloc[0] == 1.0
    assert later["Ancienneté médiane dans le statut (j)"].iloc[0] == 4.0


def test_commitment_table_without_any_cycle_time():
    from streamlit.testing.v1 import AppTest

    def app():
        import pandas as pd
        from ui.flux_predictability import render_predictability
        df = pd.DataFrame({"Ticket": ["A", "B"], "Type": ["Story"] * 2, "Statut": ["Fermé"] * 2,
                           "Date fermeture": [pd.Timestamp("2026-01-10")] * 2, "Lead Time (j)": [5.0, 9.0],
                           "Cycle Time (j)": [None, None]})
        render_predictability(df, pd.DataFrame(columns=["Ticket", "Type", "Date fermeture", "Cycle Time (j)"]),
                              "ME", "Mois", {"cancelled_statuses": []})
    at = AppTest.from_function(app).run()
    assert not at.exception
    at.radio(key="commitment_measure").set_value("Lead Time (j)").run()
    assert at.dataframe[0].value["n"].iloc[0] == 2   # ligne « Tous »
