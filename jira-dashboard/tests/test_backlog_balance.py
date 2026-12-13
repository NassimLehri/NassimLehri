"""Bilan du backlog rapproché (services/backlog_balance.py, v196)."""

import pandas as pd

from services.backlog_balance import compute_backlog_balance, ticket_events

CONFIG = {"closing_statuses": ["Fermé"], "cancelled_statuses": ["Annulé"], "cancelled_resolutions": ["Canceled"]}
NOW = pd.Timestamp("2026-03-15")


def _t(when, a, b):
    return {"timestamp": pd.Timestamp(when, tz="Europe/Paris"), "from_status": a, "to_status": b}


def _df():
    rows = [
        # A : créé en janvier, livré en février
        ("A", "2026-01-05", "Fermé", [_t("2026-01-10", "Open", "En cours"), _t("2026-02-03", "En cours", "Fermé")], None),
        # B : créé et annulé en janvier
        ("B", "2026-01-20", "Annulé", [_t("2026-01-25", "Open", "Annulé")], None),
        # C : créé en décembre, annulé en février
        ("C", "2025-12-15", "Annulé", [_t("2026-02-10", "Open", "Annulé")], None),
        # D : créé et livré en février, réouvert en mars
        ("D", "2026-02-01", "En cours", [_t("2026-02-05", "Open", "Fermé"), _t("2026-03-02", "Fermé", "En cours")], None),
        # E : créé directement fermé (sans historique) : entre et sort aussitôt
        ("E", "2026-01-03", "Fermé", [], None),
        # F : fermé avec la résolution Canceled : compté comme annulé
        ("F", "2026-01-08", "Fermé", [_t("2026-01-09", "Open", "Fermé")], "Canceled"),
        # G : historique tronqué (dernier passage connu : En cours) alors que le statut actuel est Fermé
        ("G", "2026-01-02", "Fermé", [_t("2026-01-04", "Open", "En cours")], None),
    ]
    return pd.DataFrame([{"Ticket": k, "Date création": pd.Timestamp(c, tz="Europe/Paris"), "Statut": s,
                          "_transitions": tr, "Résolution": r} for k, c, s, tr, r in rows])


def test_balance_in_tickets_reconciles():
    result = compute_backlog_balance(_df(), CONFIG, freq="ME", now=NOW)
    bilan = result["bilan"].set_index("Période")
    assert list(bilan.index.strftime("%Y-%m")) == ["2025-12", "2026-01", "2026-02", "2026-03"]
    jan, feb, mar = bilan.loc["2026-01-01"], bilan.loc["2026-02-01"], bilan.loc["2026-03-01"]
    assert (jan["Stock début"], jan["Créés"], jan["Livrés"], jan["Annulés"], jan["dont annulés créés dans la période"],
            jan["Stock fin"]) == (1, 5, 1, 2, 2, 3)
    assert (feb["Créés"], feb["Livrés"], feb["Annulés"], feb["dont annulés créés dans la période"], feb["Stock fin"]) \
        == (1, 2, 1, 0, 1)
    assert (mar["Réouverts"], mar["Stock fin"]) == (1, 2)
    # Rapprochement exact, période par période, et enchaînement des stocks.
    for _, row in result["bilan"].iterrows():
        assert row["Stock début"] + row["Créés"] + row["Réouverts"] - row["Livrés"] - row["Annulés"] == row["Stock fin"]
        assert row["Solde"] == row["Stock fin"] - row["Stock début"]
    assert (result["bilan"]["Stock début"].iloc[1:].values == result["bilan"]["Stock fin"].iloc[:-1].values).all()
    # Contrôle : 1 ticket ouvert d'après les statuts actuels, 2 d'après l'historique -> G signalé.
    assert result["stock_actuel"] == 1
    assert list(result["ecarts"]["Ticket"]) == ["G"]


def test_events_of_a_ticket():
    events, state = ticket_events(pd.Timestamp("2026-01-01"), "Fermé",
                                  [_t("2026-01-02", "Open", "Fermé"), _t("2026-01-03", "Fermé", "Annulé")],
                                  ["Fermé"], ["Annulé"])
    assert [k for _, k in events] == ["créé", "livré"] and state == "annulé"   # fermé puis annulé : une seule sortie


def test_balance_in_points_with_reestimations():
    df = pd.DataFrame([
        {"Ticket": "P", "Date création": pd.Timestamp("2026-01-05"), "Statut": "Fermé", "Story Points": 5,
         "_transitions": [_t("2026-02-20", "Open", "Fermé")]},
        {"Ticket": "Q", "Date création": pd.Timestamp("2026-01-06"), "Statut": "Open", "Story Points": 2,
         "_transitions": []},
    ])
    points = {"P": [{"date": pd.Timestamp("2026-01-10"), "de": None, "vers": "3"},
                    {"date": pd.Timestamp("2026-02-02"), "de": "3", "vers": "5"}]}
    bilan = compute_backlog_balance(df, CONFIG, freq="ME", now=NOW, points=points)["bilan"].set_index("Période")
    jan, feb = bilan.loc["2026-01-01"], bilan.loc["2026-02-01"]
    assert (jan["Créés"], jan["Ré-estimations"], jan["Stock fin"], jan["Stock estimé (%)"]) == (2, 3, 5, 100)
    assert (feb["Ré-estimations"], feb["Livrés"], feb["Stock fin"]) == (2, 5, 2)
    for _, row in bilan.iterrows():
        assert round(row["Stock début"] + row["Créés"] + row["Réouverts"] + row["Ré-estimations"]
                     - row["Livrés"] - row["Annulés"], 1) == row["Stock fin"]


def test_empty():
    assert compute_backlog_balance(pd.DataFrame(), CONFIG)["bilan"].empty


def _page(page, config, monkeypatch, tabs=None):
    from pathlib import Path

    from streamlit.testing.v1 import AppTest

    import services.metrics as metrics
    from services.metrics import build_tickets_dataframe
    from tests.test_pages_smoke import _issues
    monkeypatch.setattr(metrics, "load_workflow_config", lambda *a, **k: config)
    monkeypatch.delenv("JIRA_TOKEN", raising=False)
    issues = _issues()
    at = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "vues" / page), default_timeout=120)
    at.session_state["tickets_df"] = build_tickets_dataframe(issues, config)
    at.session_state["issues"] = issues
    for key, label in (tabs or {}).items():   # onglet à ouvrir (les onglets fermés ne sont pas calculés)
        at.session_state[key] = label
    return at.run()


def test_flux_page_shows_the_balance(config, monkeypatch):
    from services.tab_links import TABS
    at = _page("03_Flux.py", config, monkeypatch, dict(TABS["vues/03_Flux.py"]["debit"]))
    assert not at.exception, [e.message for e in at.exception]
    assert any("Bilan du backlog" in m.value for m in at.markdown)
    assert any("Contrôle" in c.value for c in at.caption) or at.warning
    assert at.radio(key="flux_bilan_unite").options == ["Nombre de tickets"]   # aucun ticket estimé


def test_anomalies_page_shows_the_balance(config, monkeypatch):
    from services.tab_links import TABS
    at = _page("06_Tests_Xray.py", config, monkeypatch, dict(TABS["vues/06_Tests_Xray.py"]["anomalies"]))
    assert not at.exception, [e.message for e in at.exception]
    assert at.selectbox(key="anos_bilan_env").value == "Production"   # environnement de production par défaut
    assert any("Bilan du backlog" in m.value for m in at.markdown)


def test_event_exactly_at_period_start_belongs_to_the_new_period():
    """Un ticket créé pile le 1er à minuit est dans le stock de fin du mois où il est créé, pas du précédent
    (même règle pour « Stock fin » et « Stock estimé (%) »)."""
    df = pd.DataFrame([
        {"Ticket": "A", "Date création": pd.Timestamp("2026-01-10"), "Statut": "Open", "Story Points": 0,
         "_transitions": []},
        {"Ticket": "B", "Date création": pd.Timestamp("2026-02-01 00:00"), "Statut": "Open", "Story Points": 3,
         "_transitions": []},
    ])
    bilan = compute_backlog_balance(df, CONFIG, freq="ME", now=NOW, points={})["bilan"].set_index("Période")
    assert bilan.loc["2026-01-01", "Stock fin"] == 0 and bilan.loc["2026-01-01", "Stock estimé (%)"] == 0
    assert bilan.loc["2026-02-01", "Stock fin"] == 3 and bilan.loc["2026-02-01", "Stock estimé (%)"] == 50
