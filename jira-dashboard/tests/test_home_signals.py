"""Signaux automatiques de l'Accueil (services/home_signals.py)."""

import pandas as pd

from services.home_signals import (aged_tickets_signal, compute_signals, idle_urgent_anomalies, stock_signal,
                                   wait_signals)
from services.metrics import build_tickets_dataframe
from tests.conftest import make_issue

NOW = pd.Timestamp("2026-11-30 12:00")


def _frame(rows):
    return pd.DataFrame(rows, columns=["Ticket", "Type", "Type Groupe", "Priorité", "Statut", "Date création",
                                       "Date fermeture", "Lead Time (j)", "_transitions"])


def test_idle_urgent_anomalies_and_stock():
    d = lambda days: NOW - pd.Timedelta(days=days)
    rows = [["A-1", "Anomalie", "anomaly", "High", "En test", d(40), None, None,
             [{"timestamp": d(15), "from_status": "x", "to_status": "En test"}]],
            ["A-2", "Anomalie", "anomaly", "High", "En test", d(5), None, None, []],          # récente
            ["A-3", "Anomalie", "anomaly", "Low", "Open", d(40), None, None, []]]             # non urgente
    rows += [[f"S-{i}", "Story", "feature", "Medium", "Open", d(3), None, None, []] for i in range(8)]
    df = _frame(rows)
    cfg = {"anomaly_urgent_priorities": ["High"], "closing_statuses": ["Fermé"]}
    idle = idle_urgent_anomalies(df, cfg, NOW)
    assert len(idle) == 1 and "A-1 (En test, 15 j)" in idle[0]["texte"] and "1 anomalie" in idle[0]["texte"]
    stock = stock_signal(df, NOW)
    assert stock and "9 tickets créés pour 0 terminés" in stock[0]["texte"]


def test_aged_tickets_over_p85():
    d = lambda days: NOW - pd.Timedelta(days=days)
    rows = [[f"S-{i}", "Story", "feature", "Medium", "Fermé", d(60), d(30), float(10 + i), []] for i in range(10)]
    rows += [["S-old", "Story", "feature", "Medium", "Open", d(100), None, None, []],
             ["S-new", "Story", "feature", "Medium", "Open", d(2), None, None, []]]
    out = aged_tickets_signal(_frame(rows), NOW)
    assert out and out[0]["texte"].startswith("1 ticket(s) ouvert(s)") and "Story : 1" in out[0]["texte"]


def test_wait_increase_detected(config):
    cfg = {**config, "closing_statuses": ["Fermé"], "active_statuses": ["En cours de dev"]}

    def issue(i, created, wait_h):
        return make_issue(f"W-{i}", "Story", [(0, "En cours de dev"), (24, "Livré (LIMU)"), (24 + wait_h, "Fermé")],
                          created=created)
    issues = [issue(i, NOW - pd.Timedelta(days=50), 24) for i in range(5)]        # avant : 1 j d'attente
    issues += [issue(10 + i, NOW - pd.Timedelta(days=15), 96) for i in range(5)]   # récent : 4 j
    df = build_tickets_dataframe(issues, cfg)
    out = wait_signals(df, cfg, NOW)
    assert any("Livré (LIMU)" in s["texte"] and "4.0 j" in s["texte"] for s in out)
    assert compute_signals(df, cfg, NOW)[0]["niveau"] == "alerte"
    assert compute_signals(pd.DataFrame(), cfg, NOW) == []


def test_thresholds_from_config():
    from services.home_signals import settings, unknown_settings
    d = lambda days: NOW - pd.Timedelta(days=days)
    rows = [["A-1", "Anomalie", "anomaly", "High", "En test", d(40), None, None,
             [{"timestamp": d(15), "from_status": "x", "to_status": "En test"}]]]
    rows += [[f"S-{i}", "Story", "feature", "Medium", "Open", d(3), None, None, []] for i in range(8)]
    df = _frame(rows)
    base = {"anomaly_urgent_priorities": ["High"], "closing_statuses": ["Fermé"]}
    assert len(compute_signals(df, base, NOW)) == 2                                   # anomalie + stock
    cfg = {**base, "home_signals": {"anomalie_inactive_jours": 20, "Stock écart min": 12}}
    assert compute_signals(df, cfg, NOW) == []                                         # 15 j < 20 ; écart 9 < 12
    cfg = {**base, "home_signals": {"désactivés": ["stock"], "nb_max": 1}}
    out = compute_signals(df, cfg, NOW)
    assert len(out) == 1 and "anomalie" in out[0]["texte"]
    assert settings({"home_signals": {"stock_ecart_pct": "beaucoup", "nb_max": -1}})["nb_max"] == 6
    assert unknown_settings({"home_signals": {"seuil_bizarre": 1, "desactives": ["meteo"]}}) == [
        "seuil_bizarre", "desactives : meteo"]
    assert unknown_settings({}) == []


def test_aged_percentile_configurable():
    d = lambda days: NOW - pd.Timedelta(days=days)
    rows = [[f"S-{i}", "Story", "feature", "Medium", "Fermé", d(60), d(30), float(10 + 10 * i), []] for i in range(10)]
    rows += [["S-mid", "Story", "feature", "Medium", "Open", d(70), None, None, []]]
    df = _frame(rows)
    assert not aged_tickets_signal(df, NOW, 85)                 # P85 ≈ 87 j > 70 j
    out = aged_tickets_signal(df, NOW, 50)                      # P50 = 55 j < 70 j
    assert out and "P50" in out[0]["texte"]
