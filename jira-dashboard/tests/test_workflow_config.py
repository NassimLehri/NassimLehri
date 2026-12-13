"""Contrôles de cohérence de workflow.yaml (services/config_checks.py).

1. Le VRAI config/workflow.yaml ne doit contenir aucune erreur ni point d'attention.
2. Chaque règle détecte bien le cas qu'elle vise (cas tirés des incohérences réellement
   trouvées dans la configuration v123).
"""

import pandas as pd
import pytest

from services.config_checks import ATTENTION, ERREUR, INFO, check_workflow_config, detected_statuses, findings_table
from services.metrics import CONFIG_PATH, load_workflow_config


def _levels(findings, cle=None):
    return [f.niveau for f in findings if cle is None or cle in f.cle]


@pytest.mark.skipif(not CONFIG_PATH.exists(), reason="pas de config/workflow.yaml à vérifier")
def test_real_config_has_no_error_or_warning():
    findings = [f for f in check_workflow_config(load_workflow_config()) if f.niveau != INFO]
    assert not findings, "\n".join(f"[{f.niveau}] {f.cle} : {f.probleme}" for f in findings)


def test_intermediate_deployment_status():
    cfg = {"deployment_statuses": ["Fermé", "Livré (LIMU)"], "test_start_status": {"Anomalie": ["Livré (LIMU)"]}}
    assert _levels(check_workflow_config(cfg), "deployment_statuses") == [ERREUR]


def test_closing_status_also_active():
    cfg = {"closing_statuses": ["Fermé", "En test"], "active_statuses": ["En Test"]}
    assert _levels(check_workflow_config(cfg), "closing_statuses") == [ERREUR]


def test_defect_label_name_is_not_judged():
    # Le nom du libellé n'est pas jugé (« tested by » relie bien les anomalies sur certaines instances).
    assert not check_workflow_config({"defect_link_labels": ["tested by"], "test_link_labels": ["tests"]})
    cfg = {"defect_link_labels": ["Tests"], "test_link_labels": ["tests"]}      # même libellé des deux côtés
    assert _levels(check_workflow_config(cfg), "defect_link_labels") == [ATTENTION]


def test_incomplete_project_scoped_type():
    cfg = {"issue_types": {"feature": ["Story"]},
           "dev_start_status": {"Story": ["En cours de dev"]},
           "test_start_status": {"Story": ["En test"]},
           "dev_end_status": {"LIVE:Story": ["Réalisé"]}}
    findings = check_workflow_config(cfg)
    assert _levels(findings) == [ATTENTION] and "LIVE:Story" in findings[0].probleme


def test_undeclared_type():
    cfg = {"issue_types": {"feature": ["Story"]}, "dev_start_status": {"Storry": ["En cours"]}}
    assert _levels(check_workflow_config(cfg), "issue_types") == [ATTENTION]


def test_board_columns():
    cfg = {
        "status_aliases": {"analyse_technique": ["En analyse Dev Team"]},
        "dev_start_status": {"Story": ["En cours de dev"]},
        "review_start_status": {"Story": ["Livré (LIMU)"], "Task": ["In Review"]},
        "board_columns": {
            "En développement": ["En cours de dev", "En analyse dev team"],
            "Revue Tech": ["In Review", "Code Review"],
            "Autre": ["code review"],
        },
    }
    problems = " | ".join(f.probleme for f in check_workflow_config(cfg))
    assert "deux colonnes" in problems                     # Code Review en double (casse ignorée)
    assert "statuts d'analyse" in problems                 # analyse dans la colonne de dev
    assert "absent(s) de la colonne « Revue Tech »" in problems  # Livré (LIMU) manquant


def test_unseen_statuses_use_loaded_tickets():
    df = pd.DataFrame({
        "Statut": ["Approuvé", "En test"],
        "_transitions": [[{"from_status": "En cours de dev", "to_status": "Approuvé"}], []],
    })
    assert detected_statuses(df) == {"Approuvé", "En test", "En cours de dev"}
    cfg = {"issue_types": {"feature": ["Story"]}, "dev_start_status": {"Story": ["En cours de dev", "En cours de devv"]}}
    findings = check_workflow_config(cfg, df)
    assert _levels(findings) == [INFO] and "En cours de devv" in findings[0].probleme
    assert check_workflow_config(cfg) == []                # sans tickets chargés : pas de contrôle données


def test_findings_are_sorted_and_tabulated():
    cfg = {"closing_statuses": ["Fermé"], "active_statuses": ["Fermé"], "issue_types": {},
           "dev_start_status": {"X": ["a"]}}
    findings = check_workflow_config(cfg)
    assert [f.niveau for f in findings] == [ERREUR, ATTENTION]
    assert list(findings_table(findings)["Niveau"]) == ["🔴 Erreur", "🟠 Attention"]


def test_unseen_ignores_projects_not_loaded():
    df = pd.DataFrame({"Projet": ["LIMU"], "Statut": ["Go pour Dev"], "_transitions": [[]]})
    cfg = {"issue_types": {"feature": ["Story"]},
           "dev_start_status": {"Story": ["Go pour Dev"], "LIVE:Story": ["En Cours"]},
           "test_start_status": {"Story": ["Go pour Dev"], "LIVE:Story": ["Test"]},
           "anomaly_ready_status": {"LIMU": ["Go pour Dev"], "LIVE": ["Validée pour correction"]}}
    assert check_workflow_config(cfg, df) == []
    df_live = pd.DataFrame({"Projet": ["LIVE"], "Statut": ["Go pour Dev"], "_transitions": [[]]})
    keys = {f.cle for f in check_workflow_config(cfg, df_live)}
    assert keys == {"dev_start_status", "test_start_status", "anomaly_ready_status"}


def test_test_end_status_is_not_active_work():
    cfg = {"test_end_status": {"LIVE:Story": ["Vérifié"]}, "active_statuses": ["En test", "vérifié"]}
    findings = [f for f in check_workflow_config(cfg) if f.cle == "active_statuses"]
    assert len(findings) == 1 and findings[0].niveau == ATTENTION and "vérifié" in findings[0].probleme
    assert not [f for f in check_workflow_config({**cfg, "active_statuses": ["En test"]}) if f.cle == "active_statuses"]


def test_missing_holidays_for_current_or_next_year():
    from services.config_checks import _check_holidays
    cfg = {"anomaly_delay_days": "ouvrés", "non_working_days": ["2026-01-01", "2026-12-25"]}
    assert not _check_holidays(cfg, pd.Timestamp("2026-06-15"))                  # 2026 couvert
    late = _check_holidays(cfg, pd.Timestamp("2026-11-29"))                       # novembre : 2027 attendu
    assert len(late) == 1 and late[0].niveau == ATTENTION and "2027" in late[0].probleme
    assert "2027" in _check_holidays(cfg, pd.Timestamp("2027-02-01"))[0].probleme
    assert not _check_holidays({**cfg, "anomaly_delay_days": "calendaires"}, pd.Timestamp("2027-02-01"))
    assert not _check_holidays({**cfg, "non_working_days": cfg["non_working_days"] + ["2027-01-01"]},
                               pd.Timestamp("2026-11-29"))


@pytest.mark.skipif(not CONFIG_PATH.exists(), reason="pas de config/workflow.yaml")
def test_live_livre_and_livraison_are_the_same_in_progress_status():
    # Sur LIVE, « Livré » est l'ancien nom de « Livraison » : même statut, étape EN COURS (fin des mesures
    # DCAR « -> livraison »), ni fermeture ni déploiement.
    from services.metrics import build_tickets_dataframe
    from tests.conftest import make_issue
    H = 24
    cfg = load_workflow_config()
    old = make_issue("LIVE-1", "Anomalie", [(1 * H, "Validée pour correction"), (2 * H, "Correction"), (3 * H, "Test"),
                                            (4 * H, "Livré"), (9 * H, "Fermée")], extra_fields={"priority": {"name": "High"}})
    new = make_issue("LIVE-2", "Anomalie", [(1 * H, "Validée pour correction"), (2 * H, "Correction"), (3 * H, "Test"),
                                            (4 * H, "Livraison"), (9 * H, "Fermée")], extra_fields={"priority": {"name": "High"}})
    df = build_tickets_dataframe([old, new], cfg).set_index("Ticket")
    for key in ("LIVE-1", "LIVE-2"):
        assert df.loc[key, "Date livraison (anomalie)"] < df.loc[key, "Date fermeture"]          # Livraison < Fermée
        assert df.loc[key, "Date fermeture"] == df.loc[key, "Date terminé (anomalie)"]          # fermeture = Fermée
    assert df.loc["LIVE-1", "Date livraison (anomalie)"] == df.loc["LIVE-2", "Date livraison (anomalie)"]
    assert "Livraison" not in cfg["closing_statuses"] and "Livraison" not in cfg["deployment_statuses"]


def test_rollback_status_never_seen_is_reported():
    df = pd.DataFrame({"Statut": ["En test"], "_transitions": [[{"from_status": "En cours de dev", "to_status": "En test"}]]})
    cfg = {"rollback_transitions": [{"from": "En test", "to": "En cours de dev"}, {"from": "A approuver", "to": "En cours de dev"}]}
    found = [f for f in check_workflow_config(cfg, df) if f.cle == "rollback_transitions"]
    assert len(found) == 1 and found[0].niveau == INFO and "A approuver" in found[0].probleme
    assert "En test" not in found[0].probleme
