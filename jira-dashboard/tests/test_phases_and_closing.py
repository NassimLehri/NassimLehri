import pandas as pd

from services.metrics import build_tickets_dataframe
from tests.conftest import make_issue

H = 24  # heures par jour


def _row(df, key):
    return df[df["Ticket"] == key].iloc[0]


def test_limu_story_phases_are_contiguous(config):
    issue = make_issue("LIMU-1", "Story", [
        (1 * H, "En cours de dev"), (3 * H, "Livré"), (6 * H, "En test"), (6 * H + 1, "Approuvé"), (8 * H, "Fermé"),
    ])
    r = _row(build_tickets_dataframe([issue], config), "LIMU-1")
    assert r["Développement (j)"] == 2.0          # En cours de dev -> Livré
    assert r["Revue Tech (j)"] == 3.0              # Livré -> En test
    assert round(r["Tests (j)"], 2) == 0.04        # En test -> Approuvé
    assert round(r["Flow Time (j)"], 2) == 5.04    # somme des phases


def test_livre_is_renamed_per_project(config):
    steps = [(1 * H, "En cours de dev"), (2 * H, "Livré")]
    df = build_tickets_dataframe([make_issue("LIMU-2", "Story", steps), make_issue("LIVE-2", "Story", steps)], config)
    assert _row(df, "LIMU-2")["Statut"] == "Livré (LIMU)"
    assert _row(df, "LIVE-2")["Statut"] == "Livré (LIVE)"


def test_task_review_runs_to_closure_without_tests(config):
    issue = make_issue("LIMU-3", "Task", [(1 * H, "In Progress"), (2 * H, "In Review"), (5 * H, "Done")])
    r = _row(build_tickets_dataframe([issue], config), "LIMU-3")
    assert r["Développement (j)"] == 1.0
    assert r["Revue Tech (j)"] == 3.0
    assert pd.isna(r["Tests (j)"])  # pas de phase de tests pour les Task


def test_anomaly_has_no_review_phase(config):
    issue = make_issue("LIMU-4", "Anomalie", [(1 * H, "En cours de dev"), (2 * H, "Livré"), (4 * H, "En test"), (4 * H + 1, "Approuvé")])
    r = _row(build_tickets_dataframe([issue], config), "LIMU-4")
    assert pd.isna(r["Revue Tech (j)"])
    assert r["Tests (j)"] > 1.9                        # l'attente en Livré compte dans les tests


def test_live_story_uses_realise_and_verifie(config):
    issue = make_issue("LIVE-5", "Story", [
        (1 * H, "En cours de dev"), (2 * H, "Réalisé"), (4 * H, "En test"), (5 * H, "Vérifié"), (6 * H, "Livré"),
    ])
    r = _row(build_tickets_dataframe([issue], config), "LIVE-5")
    assert r["Développement (j)"] == 1.0
    assert r["Revue Tech (j)"] == 2.0
    assert r["Tests (j)"] == 1.0


def test_lead_time_double_reading(config):
    issue = make_issue("LIMU-6", "Story", [
        (1 * H, "En cours de dev"), (3 * H, "Livré"), (6 * H, "En test"), (6 * H + 1, "Approuvé"), (20 * H, "Fermé"),
    ])
    r = _row(build_tickets_dataframe([issue], config), "LIMU-6")
    assert round(r["Lead Time (j)"], 2) == 6.04                  # s'arrête à Approuvé
    assert round(r["Lead Time jusqu'à clôture (j)"], 2) == 20.0  # jusqu'à Fermé
    assert round(r["Attente de clôture (j)"], 2) == 13.96


def test_no_final_closing_key_means_no_gap(config):
    cfg = {k: v for k, v in config.items() if k != "final_closing_statuses"}
    issue = make_issue("LIMU-7", "Story", [(1 * H, "En cours de dev"), (3 * H, "Livré"), (6 * H, "En test"), (6 * H + 1, "Approuvé"), (20 * H, "Fermé")])
    r = _row(build_tickets_dataframe([issue], cfg), "LIMU-7")
    assert r["Attente de clôture (j)"] == 0  # sans clé, la clôture finale = le rôle ferme : aucun écart
