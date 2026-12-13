"""Fixtures communes : configuration AUTONOME (indépendante de votre workflow.yaml) et fabrique de tickets."""

import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


@pytest.fixture(autouse=True)
def _isolated_user_data(tmp_path, monkeypatch):
    """Aucun test n'écrit dans les vrais dossiers de l'application (compteur de pages,
    chiffres figés, dernier chargement, historiques) : tout va dans un dossier temporaire."""
    monkeypatch.setenv("APP_DATA_DIR", str(tmp_path / "app_data"))
    # Fuseau horaire remis à UTC après chaque test (charger le vrai workflow.yaml le change).
    from services.business_days import set_delay_days
    from services.jira_fields import set_local_timezone
    set_local_timezone(None)
    set_delay_days(None)
    yield
    set_local_timezone(None)
    set_delay_days(None)


@pytest.fixture
def config():
    return {
        "status_mapping": {
            "open": "Open",
            "analyse_metier": "ANALYSE MÉTIER",
            "go_pour_dev": "Go pour Dev",
            "en_cours_de_dev": "En cours de dev",
            "livre": "Livré (LIMU)",
            "en_test": "En test",
            "approuve": "Approuvé",
            "ferme": "Fermé",
            "en_attente_info": "En attente info",
        },
        "status_aliases": {
            "en_cours_de_dev": ["In Progress"],
            "ferme": ["Fermé", "Done", "Approuvé", "Livré (LIVE)"],
            "livre": ["Livré (LIMU)", "Livré (LIVE)"],
        },
        "closing_statuses": ["Fermé", "Done", "Approuvé", "Livré (LIVE)", "Validée"],
        "cancelled_statuses": ["Annulé", "Canceled"],
        "backlog_statuses": ["TO DO", "Open", "Go pour Dev"],
        "suspended_statuses": ["Suspended"],
        "active_statuses": ["En cours de dev", "In Progress", "In Review", "En test", "Test", "Correction"],
        "final_closing_statuses": ["Fermé", "Done"],
        "issue_types": {"anomaly": ["Anomalie"], "feature": ["Story"], "task": ["Task"]},
        "dev_start_status": {"Story": ["En cours de dev"], "Anomalie": ["En cours de dev"], "LIVE:Anomalie": ["Correction"], "Task": ["In Progress"]},
        "dev_end_status": {
            "Story": ["Livré (LIMU)"],
            "Anomalie": ["Livré (LIMU)"],
            "Task": ["In Review"],
            "LIVE:Story": ["Réalisé"],
            "LIVE:Anomalie": ["Test"],
        },
        "review_start_status": {"Story": ["Livré (LIMU)"], "Task": ["In Review"], "LIVE:Story": ["Réalisé"]},
        "test_start_status": {"Story": ["En test"], "Anomalie": ["Livré (LIMU)"], "LIVE:Story": ["En test"], "LIVE:Anomalie": ["Test"]},
        "test_end_status": {"Story": ["Approuvé"], "Anomalie": ["Approuvé"], "LIVE:Story": ["Vérifié"], "LIVE:Anomalie": ["Livraison"]},
        "status_renames_by_project": {"LIVE": {"Livré": "Livré (LIVE)"}, "LIMU": {"Livré": "Livré (LIMU)"}},
        "anomaly_ready_status": {"LIMU": ["Go pour Dev"], "LIVE": ["Validée pour correction"]},
        "environment_field": "customfield_20001",
        "sprint_field": "customfield_10004",
        "story_points_field": "customfield_10006",
    }


T0 = pd.Timestamp("2026-01-05 08:00:00")


def make_issue(key, issue_type, steps, created=T0, extra_fields=None):
    """steps : [(heures_depuis_création, statut), ...] -> issue Jira minimale avec changelog."""
    histories = []
    for hours, status in steps:
        ts = created + pd.Timedelta(hours=hours)
        histories.append(
            {
                "created": ts.strftime("%Y-%m-%dT%H:%M:%S.000+0000"),
                "items": [{"field": "status", "fromString": "x", "toString": status}],
            }
        )
    return {
        "key": key,
        "fields": {
            "issuetype": {"name": issue_type},
            "status": {"name": steps[-1][1]},
            "created": created.strftime("%Y-%m-%dT%H:%M:%S.000+0000"),
            "summary": key,
            "resolutiondate": None,
            "priority": {"name": "High"},
            **(extra_fields or {}),
        },
        "changelog": {"histories": histories},
    }
