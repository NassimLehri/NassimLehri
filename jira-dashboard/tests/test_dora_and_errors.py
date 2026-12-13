"""Alignement des deux calculs de déploiement DORA et journalisation des erreurs tolérées."""

import logging

import pandas as pd

from services.dora import compute_deployment_rate_per_day, deployed_tickets, deployment_frequency
from services.errors import report

CONFIG = {"deployment_statuses": ["Fermé", "Livré (LIVE)"]}


def _df():
    return pd.DataFrame(
        {
            "Statut": ["Fermé", "Fermé", "Livré (LIVE)", "Fermé", "En test"],
            "Date fermeture": pd.to_datetime(
                ["2026-10-01", "2026-10-11", "2026-10-06", None, "2026-10-05"]
            ),
            "Sprint": ["S1", "S2", "S1", "S2", "S1"],
        }
    )


def test_deployed_tickets_requires_status_and_closing_date():
    assert len(deployed_tickets(_df(), CONFIG)) == 3


def test_frequency_and_rate_count_the_same_tickets():
    freq = deployment_frequency(_df(), CONFIG)
    assert freq["Déploiements"].sum() == 3  # le « Fermé » sans date n'est plus compté
    assert compute_deployment_rate_per_day(_df(), CONFIG) == 3 / 10


def test_deployed_tickets_tolerates_missing_columns():
    assert deployed_tickets(pd.DataFrame({"Statut": ["Fermé"]}), CONFIG).empty
    assert deployment_frequency(pd.DataFrame(columns=["Statut", "Sprint"]), CONFIG).empty


def test_report_logs_and_summarises(caplog):
    with caplog.at_level(logging.WARNING, logger="jira_analytics"):
        summary = report("Contexte de test", ValueError("statut inconnu"))
    assert summary == "ValueError : statut inconnu"
    assert "Contexte de test" in caplog.text


def test_delivery_days_counts_distinct_days():
    from services.dora import delivery_days
    df = pd.DataFrame({
        "Statut": ["Fermé"] * 4,
        "Date fermeture": pd.to_datetime(["2026-10-01 09:00", "2026-10-01 17:00", "2026-10-01 18:00", "2026-10-10 08:00"]),
        "Sprint": ["S1"] * 4,
    })
    out = delivery_days(df, CONFIG)
    assert out["nb_tickets"] == 4 and out["jours_livraison"] == 2      # 3 tickets le même jour = 1 livraison
    assert out["periode_j"] == 10 and out["par_jour"] == 2 / 10
    assert delivery_days(df.iloc[:1], CONFIG)["par_jour"] is None      # une seule date : pas de rythme


def test_mttr_uses_anomalies_and_incident_environments():
    from services.dora import mttr
    df = pd.DataFrame({
        "Type": ["Anomalie", "Anomalie", "Story"],
        "Lead Time (j)": [2.0, 10.0, 50.0],
        "Environnement": ["Production", "Recette", None],
    })
    cfg = {"issue_types": {"anomaly": ["Anomalie"]}}
    assert mttr(df, cfg)["moyenne_j"] == 6.0 and mttr(df, cfg)["nb"] == 2   # la Story est exclue
    prod = mttr(df, {**cfg, "incident_environments": ["Production"]})
    assert prod["moyenne_j"] == 2.0 and prod["environnements"] == ["Production"]


def test_only_comparable_indicator_gets_a_band():
    from services.dora import INDICATORS, build_dora_summary, indicator_label
    assert [k for k, v in INDICATORS.items() if v["comparable"]] == ["deployment_frequency"]
    assert indicator_label("mttr") == "Délai de résolution des anomalies (≈ MTTR)"
    summary = build_dora_summary(_df(), {**CONFIG, "issue_types": {"anomaly": ["Anomalie"]}})
    paliers = dict(zip(summary["Indicateur"], summary["Palier DORA"]))
    assert all(v == "non comparable" for k, v in paliers.items() if "MTTR" in k or "Lead Time" in k or "Failure" in k)


def test_expected_error_is_logged_without_traceback(caplog):
    from services.jira_config import JiraConfigError
    with caplog.at_level(logging.INFO, logger="jira_analytics"):
        report("Admin", JiraConfigError("Variables manquantes"))
    assert caplog.records[-1].levelno == logging.INFO and caplog.records[-1].exc_info is None


def test_detected_types_need_no_jira_connection():
    from services.jira_client import JiraClient
    issues = [{"fields": {"issuetype": {"name": "Story"}, "status": {"name": "Open"}}}]
    assert JiraClient.list_detected_issue_types(issues) == ["Story"]
    assert JiraClient.list_detected_statuses(issues) == ["Open"]
