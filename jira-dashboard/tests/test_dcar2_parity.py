"""Délai depuis la priorité jusqu'à la Livraison sur un cas réel (LIVE-22284), en JOURS OUVRÉS de 8 h
(09:00-17:00, fériés FR), à l'heure de Paris : mode de calcul du bilan des temps de passage (v181).
Avant la v181 (jours ouvrés de 24 h), la valeur était celle de la colonne « DCAR 2 with priority » de l'Excel."""

import pandas as pd

from services import business_days as bd
from services.jira_fields import set_local_timezone
from services.metrics import build_tickets_dataframe, load_workflow_config


def _jira(ts_utc: str) -> str:
    return pd.Timestamp(ts_utc).strftime("%Y-%m-%dT%H:%M:%S.000+0000")


def _status(ts, frm, to):
    return {"created": _jira(ts), "items": [{"field": "status", "fromString": frm, "toString": to}]}


def test_live_22284_matches_dcar2():
    """Export du 24/11 : Validée 27/03 16:23:46 (Paris), dernier passage en priorité 27/03 09:50:34,
    Livraison 21/04 16:30:03 (Paris). Journées de 8 h : 27/03 16:23:46 -> 17:00 (36 min 14 s) + 15 jours
    ouvrés du 30/03 au 20/04 (lundi de Pâques exclu) + 21/04 09:00 -> 16:30:03 = 15 j 08 h 06 min 17 s."""
    issue = {
        "key": "LIVE-22284",
        "fields": {"issuetype": {"name": "Anomalie"}, "status": {"name": "Mise en production"},
                   "created": _jira("2026-03-20 09:00"), "priority": {"name": "High"}, "summary": "x"},
        "changelog": {"histories": [
            {"created": _jira("2026-03-27 08:50:34"), "items": [{"field": "priority", "fromString": "Medium", "toString": "High"}]},
            _status("2026-03-27 15:23:46", "Open", "Validée pour correction"),     # 16:23:46 à Paris (UTC+1)
            _status("2026-04-01 08:00:00", "Validée pour correction", "Correction"),
            _status("2026-04-21 14:30:03", "Test", "Livraison"),                   # 16:30:03 à Paris (UTC+2)
            _status("2026-05-04 08:00:00", "Livraison", "Mise en production"),
        ]},
    }
    row = build_tickets_dataframe([issue], load_workflow_config()).iloc[0]   # vrai workflow.yaml
    expected = 15 + pd.Timedelta(hours=8, minutes=6, seconds=17).total_seconds() / 3600 / 8   # 16,01
    assert abs(row["Délai depuis la priorité → livraison (j)"] - round(expected, 2)) < 0.01
    assert abs(row["Délai prête → livraison (j)"] - round(expected, 2)) < 0.01   # priorité posée avant « prête »


def test_daylight_saving_change_is_real_elapsed_time():
    set_local_timezone("Europe/Paris")
    bd.set_delay_days("calendaires")
    # Samedi 28/03 12:00 -> lundi 30/03 12:00 heure de Paris : 47 h réelles (passage à l'heure d'été).
    assert bd.elapsed(pd.Timestamp("2026-03-28 12:00"), pd.Timestamp("2026-03-30 12:00")) == pd.Timedelta(hours=47)
    # Octobre (retour à l'heure d'hiver) : 49 h réelles.
    assert bd.elapsed(pd.Timestamp("2026-10-24 12:00"), pd.Timestamp("2026-10-26 12:00")) == pd.Timedelta(hours=49)


def test_anomaly_delay_days_only_changes_anomaly_delays(config):
    from tests.conftest import make_issue
    issue = make_issue("LIMU-1", "Anomalie", [(1, "Go pour Dev"), (2, "En cours de dev"), (73, "Approuvé")],
                       created=pd.Timestamp("2026-11-06 08:00"))   # vendredi -> lundi
    cal = build_tickets_dataframe([issue], config).iloc[0]
    work = build_tickets_dataframe([issue], {**config, "anomaly_delay_days": "ouvrés"}).iloc[0]
    assert work["Délai de correction (j)"] < cal["Délai de correction (j)"]   # week-end retiré
    assert work["Lead Time (j)"] == cal["Lead Time (j)"]                     # le reste reste calendaire
