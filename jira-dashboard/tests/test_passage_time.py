"""Règle du « Bilan des temps de passage » (services/passage_time.py) : exemples de la règle, seconde méthode
indépendante (seconde par seconde), réentrée, erreurs, format d'affichage."""

import random
from datetime import timedelta

import pandas as pd
import pytest

from services.passage_time import PassageTimeError, format_working_days, measure_period, passage_time

CFG = {"non_working_days": ["2026-11-01", "2026-11-11", "2026-12-25"], "anomaly_working_hours": "09:00-17:00"}
T = pd.Timestamp


def test_examples_of_the_rule():
    assert measure_period(T("2026-11-06 09:40"), T("2026-11-06 15:10"), CFG) == (0.6875, 0.6875)   # même jour
    o, c = measure_period(T("2026-11-06 10:50"), T("2026-11-06 17:48"), CFG)                       # rogné à 17:00
    assert round(o * 8 * 60) == 370 and o == c                                                     # 6 h 10
    o, c = measure_period(T("2026-11-25 10:26"), T("2026-11-30 15:39"), CFG)
    assert round(o, 2) == 3.65 and round(c, 2) == 5.22                                             # 29 h 13 / 125 h 13
    assert measure_period(T("2026-11-10 16:00"), T("2026-11-12 10:00"), CFG)[0] == 2 / 8           # 11/11 férié
    with pytest.raises(PassageTimeError):
        measure_period(T("2026-11-06 15:00"), T("2026-11-06 09:00"), CFG)


def _second_by_second(a, b):
    """Seconde méthode : secondes entre 09:00 et 17:00 des jours ouvrés, une par une."""
    hol = {pd.Timestamp(d).date() for d in CFG["non_working_days"]}
    s, t = 0, a.to_pydatetime()
    end = b.to_pydatetime()
    while t < end:
        if t.weekday() < 5 and t.date() not in hol and 9 <= t.hour < 17:
            s += 1
        t += timedelta(seconds=1)
    working = s / 28800
    calendar = working if a.date() == b.date() and a.weekday() < 5 and a.date() not in hol else (b - a).total_seconds() / 86400
    return working, calendar


def test_independent_second_by_second_check():
    r = random.Random(4)
    for _ in range(25):
        a = T("2026-11-02") + pd.Timedelta(seconds=r.randint(0, 3 * 86400))
        b = a + pd.Timedelta(seconds=r.choice([r.randint(0, 9 * 3600), r.randint(0, 4 * 86400)]))
        o, c = measure_period(a, b, CFG)
        o2, c2 = _second_by_second(a, b)
        assert abs(o - o2) < 0.01 and abs(c - c2) < 0.01, (a, b)


def _t(day, status):
    return {"timestamp": T(day), "to_status": status}


LIVE = dict(start_statuses=["Validée pour correction"], end_statuses=["Livraison"],
            excluded_statuses=["Analyse MOA", "Analyse MOE"], config=CFG)


def test_without_reentry_everything_counts():
    tr = [_t("2026-11-25 10:26", "Validée pour correction"), _t("2026-11-26 09:00", "Analyse MOE"),
          _t("2026-11-27 09:00", "Correction"), _t("2026-11-30 15:39", "Livraison")]
    r = passage_time(tr, **LIVE)
    assert not r["reentree"] and round(r["ouvres"], 2) == 3.65 and r["non_compte_ouvres"] == 0


def test_reentry_excludes_only_analysis_stays():
    # Deux entrées en « Validée pour correction » : réentrée ; le séjour en Analyse MOE (26/11 9 h -> 27/11 9 h,
    # soit 1 jour ouvré) est retiré, tout le reste compte (attentes comprises).
    tr = [_t("2026-11-25 10:26", "Validée pour correction"), _t("2026-11-26 09:00", "Analyse MOE"),
          _t("2026-11-27 09:00", "Validée pour correction"), _t("2026-11-30 15:39", "Livraison")]
    r = passage_time(tr, **LIVE)
    assert r["reentree"] and round(r["ouvres"], 4) == round(3.6521 - 1, 4) and r["non_compte_ouvres"] == 1.0
    assert len(r["periodes"]) == 2


def test_last_delivery_and_errors():
    tr = [_t("2026-11-02 09:00", "Validée pour correction"), _t("2026-11-03 09:00", "Livraison"),
          _t("2026-11-04 09:00", "Correction"), _t("2026-11-05 09:00", "Livraison")]
    r = passage_time(tr, **LIVE)
    assert r["fin"] == T("2026-11-05 09:00") and r["reentree"]              # deux entrées en Livraison
    assert passage_time([_t("2026-11-02 09:00", "Correction")], **LIVE) is None
    r = passage_time([_t("2026-11-05 09:00", "Validée pour correction"), _t("2026-11-02 09:00", "Livraison")], **LIVE)
    assert r["erreur"] == "fin avant début" and r["ouvres"] is None


def test_format():
    assert format_working_days(6 + (2 * 60 + 55) / 480) == "6 j 02 h 55 min (6,36)"
    assert format_working_days(None) == "—"


def test_verify_period_matches_measure():
    from services.passage_time import verify_period
    r = random.Random(9)
    for _ in range(40):
        a = T("2026-10-28") + pd.Timedelta(seconds=r.randint(0, 20 * 86400))
        b = a + pd.Timedelta(seconds=r.randint(0, 12 * 86400))
        o, c = measure_period(a, b, CFG)
        o2, c2 = verify_period(a, b, CFG)
        assert abs(o - o2) < 0.01 and abs(c - c2) < 0.01, (a, b)


def test_measures_use_the_rule(config):
    """Les mesures du Délai de correction suivent la règle : journées de 8 h et, en cas de réentrée, statuts
    d'analyse retirés (LIVE : Analyse MOE)."""
    from services.metrics import build_tickets_dataframe
    from tests.conftest import make_issue
    cfg = {**config, "anomaly_delivery_status": {"LIVE": ["Livraison"]}, "anomaly_delay_days": "ouvrés",
           "anomaly_reentry_excluded_statuses": {"LIVE": ["Analyse MOA", "Analyse MOE"]}, "non_working_days": []}
    # T0 = lundi 05/01/2026 08:00 : prête lun 10:00, livrée mar 10:00, retour en Analyse MOE mar 11:00-13:00,
    # de nouveau prête mar 13:00, livrée mer 10:00 -> 9 h + 5 h = 14 h = 1,75 j (2 h d'analyse retirées).
    issue = make_issue("LIVE-2", "Anomalie", [(2, "Validée pour correction"), (26, "Livraison"), (27, "Analyse MOE"),
                                              (29, "Validée pour correction"), (50, "Livraison")])
    row = build_tickets_dataframe([issue], cfg).iloc[0]
    assert row["Délai prête → livraison (j)"] == pytest.approx(14 / 8)
    # Sans réentrée : toute la période compte (lun 10:00 -> mar 15:00 = 7 h + 6 h).
    issue = make_issue("LIVE-1", "Anomalie", [(2, "Validée pour correction"), (8, "Analyse MOE"), (31, "Livraison")])
    assert build_tickets_dataframe([issue], cfg).iloc[0]["Délai prête → livraison (j)"] == pytest.approx(13 / 8)
