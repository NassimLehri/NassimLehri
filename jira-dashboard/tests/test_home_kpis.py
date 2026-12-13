"""Tableau de bord de l'Accueil (services/home_kpis.py) : 30 derniers jours vs 30 précédents."""

import pandas as pd
from streamlit.testing.v1 import AppTest

from services.home_kpis import compute_home_cards

NOW = pd.Timestamp("2026-11-29 12:00")


def _df():
    d = lambda days: NOW - pd.Timedelta(days=days)
    rows = [
        # anomalies High livrées : 2 dans les 30 derniers jours (3 j et 5 j), 1 avant (10 j)
        dict(Ticket="A-1", T="anomaly", P="High", delai=3.0, fin=d(5), cree=d(20), ct=2.0),
        dict(Ticket="A-2", T="anomaly", P="Highest", delai=5.0, fin=d(10), cree=d(25), ct=4.0),
        dict(Ticket="A-3", T="anomaly", P="High", delai=10.0, fin=d(40), cree=d(50), ct=6.0),
        dict(Ticket="A-4", T="anomaly", P="Low", delai=99.0, fin=d(3), cree=d(4), ct=1.0),   # non urgente
        dict(Ticket="A-5", T="anomaly", P="High", delai=None, fin=None, cree=d(2), ct=None),  # ouverte
        dict(Ticket="S-1", T="feature", P="Medium", delai=None, fin=d(1), cree=d(30), ct=8.0),
    ]
    return pd.DataFrame({
        "Ticket": [r["Ticket"] for r in rows], "Type": ["Anomalie" if r["T"] == "anomaly" else "Story" for r in rows],
        "Type Groupe": [r["T"] for r in rows], "Priorité": [r["P"] for r in rows],
        "Statut": ["Fermé" if r["fin"] is not None else "En cours" for r in rows],
        "Délai depuis la priorité → livraison (j)": [r["delai"] for r in rows],
        "Date livraison (anomalie)": [r["fin"] for r in rows],
        "Date terminé (anomalie)": [r["fin"] if r["T"] == "anomaly" else None for r in rows],
        "Date fermeture": [r["fin"] for r in rows], "Date création": [r["cree"] for r in rows],
        "Cycle Time (j)": [r["ct"] for r in rows],
    })


CONFIG = {"anomaly_default_measure": "Depuis la priorité → livraison", "anomaly_urgent_priorities": ["High", "Highest"],
          "closing_statuses": ["Fermé"], "deployment_statuses": ["Fermé"]}


def test_cards_compare_last_30_days_with_previous_30():
    cards = {c["cle"]: c for c in compute_home_cards(_df(), CONFIG, [], now=NOW)}
    fix = cards["delai_correction"]
    assert fix["valeur"] == 4.0 and fix["delta"] == -6.0          # médiane(3, 5) vs 10 ; la Low est exclue
    assert fix["page"] == "vues/06_Tests_Xray.py" and "2 anomalie(s)" in fix["detail"]
    ct = cards["cycle_time"]
    assert ct["valeur"] == 3.0 and ct["delta"] == -3.0           # médiane(2, 4, 1, 8)=3 vs 6
    # 1 ouverte (A-5) ; solde 30 j = 4 créées (A-1, A-2, A-4, A-5) - 3 corrigées (A-1, A-2, A-4)
    assert cards["anomalies_ouvertes"]["valeur"] == 1 and cards["anomalies_ouvertes"]["delta"] == 1
    # jours de livraison : 4 sur 30 j (J-1, J-3, J-5, J-10) contre 1 avant (J-40)
    assert cards["livraisons"]["valeur"] == 4 and cards["livraisons"]["delta"] == 3
    assert "sprint" not in cards                                  # pas de sprint : carte omise


def test_cards_survive_missing_columns():
    assert compute_home_cards(pd.DataFrame({"Ticket": []}), {}, [], now=NOW) == []


def _accueil_dashboard():
    import pandas as pd
    from tests.test_home_kpis import CONFIG, _df
    from ui.home_dashboard import render_home_dashboard
    import services.home_kpis as hk
    hk_now = pd.Timestamp("2026-11-29 12:00")
    orig = hk.compute_home_cards
    hk_cards = orig(_df(), CONFIG, [], now=hk_now)
    import ui.home_dashboard as hd
    hd.compute_home_cards = lambda *a, **k: hk_cards
    render_home_dashboard(_df(), {**CONFIG, "hidden_pages": ["DORA"]}, [])


def test_dashboard_renders_cards_with_links():
    at = AppTest.from_function(_accueil_dashboard).run()
    assert not at.exception, [e.message for e in at.exception]
    labels = [m.label for m in at.metric]
    assert labels[:4] == ["Délai de correction (médiane)", "Cycle Time (médiane)", "Anomalies ouvertes", "Livraisons (jours)"]
    assert at.metric[0].value == "4.0 j" and "-6.0 j" in at.metric[0].delta


def test_delivery_measure_falls_back_to_closure_when_no_delivery_status():
    df = _df().assign(**{"Délai depuis la priorité → livraison (j)": None,
                         "Délai depuis la priorité (j)": _df()["Délai depuis la priorité → livraison (j)"]})
    fix = {c["cle"]: c for c in compute_home_cards(df, CONFIG, [], now=NOW)}["delai_correction"]
    assert fix["valeur"] == 4.0 and "Depuis la priorité → terminée" in fix["aide"]


def test_flow_efficiency_card_links_to_flux(config):
    from services.home_kpis import flow_efficiency_card
    from services.metrics import build_tickets_dataframe
    from tests.conftest import make_issue
    cfg = {**config, "closing_statuses": ["Fermé"], "active_statuses": ["En cours de dev"],
           "backlog_statuses": ["Open"]}
    created = NOW - pd.Timedelta(days=10)
    issues = [make_issue(f"S-{i}", "Story", [(0, "Open"), (24, "En cours de dev"), (48, "En attente"), (120, "Fermé")],
                         created=created) for i in range(3)]
    df = build_tickets_dataframe(issues, cfg)
    card = flow_efficiency_card(df, cfg, NOW)
    assert card["cle"] == "efficacite_flux" and card["page"] == "vues/03_Flux.py"
    assert card["valeur"] == 25                                     # 1 j de travail / 4 j de flux
    assert flow_efficiency_card(df, {**cfg, "active_statuses": []}, NOW) is None


def test_home_cards_selection_order_and_empty_cards():
    from services.config_checks import check_workflow_config
    from services.home_kpis import select_cards, unknown_home_cards
    cards = [{"cle": k, "valeur": v} for k, v in (("delai_correction", None), ("cycle_time", 2.0),
                                                   ("anomalies_ouvertes", 0), ("livraisons", 3))]
    assert [c["cle"] for c in select_cards(cards, {})] == ["cycle_time", "anomalies_ouvertes", "livraisons"]
    chosen = select_cards(cards, {"home_cards": ["Livraisons", "cycle time", "delai_correction", "inconnue"]})
    assert [c["cle"] for c in chosen] == ["livraisons", "cycle_time"]     # ordre de la liste, carte vide retirée
    assert unknown_home_cards({"home_cards": ["Efficacité de flux", "inconnue"]}) == ["inconnue"]
    found = [f for f in check_workflow_config({"home_cards": ["inconnue"]}) if f.cle == "home_cards"]
    assert found and "inconnue" in found[0].probleme


def test_signals_come_before_collapsible_cards():
    at = AppTest.from_function(_accueil_dashboard).run()
    assert not at.exception, [e.message for e in at.exception]
    assert at.expander[0].label == "📌 L'essentiel des 30 derniers jours"
