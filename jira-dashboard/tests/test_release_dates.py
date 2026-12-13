"""Mise en production d'après les Fix Versions publiées (deployment_source_by_project: version)."""

import pandas as pd

from services import release_dates as rd
from services.dora import delivery_days, deployed_tickets
from services.release_dates import DEPLOY_DATE_COL, RELEASE_DATE_COL, release_date


def test_release_date_uses_released_versions_only(monkeypatch):
    monkeypatch.setattr(rd, "_project_versions", {"3.2": {"releaseDate": "2026-10-20", "released": True},
                                                  "3.3": {"releaseDate": "2026-12-01", "released": False}})
    assert release_date([{"name": "3.3"}, {"name": "3.2"}]) == pd.Timestamp("2026-10-20")      # 3.3 pas publiée
    assert release_date([{"name": "3.1", "released": True, "releaseDate": "2026-09-01"}, {"name": "3.2"}]) \
        == pd.Timestamp("2026-09-01")                                                             # date du ticket
    assert release_date([{"name": "3.3"}]) is None and release_date(None) is None


def test_deployments_by_version_for_limu_and_by_status_elsewhere():
    df = pd.DataFrame({
        "Ticket": ["LIMU-1", "LIMU-2", "LIMU-3", "LIVE-1", "LIVE-2"],
        "Projet": ["LIMU", "LIMU", "LIMU", "LIVE", "LIVE"],
        "Statut": ["Approuvé", "En test", "Fermé", "Mise en production", "Livraison"],
        "Date fermeture": pd.to_datetime(["2026-10-01", None, "2026-11-15", "2026-10-03", None]),
        RELEASE_DATE_COL: pd.to_datetime(["2026-10-20", "2026-10-20", None, None, None]),
        "Sprint": None,
    })
    cfg = {"deployment_statuses": ["Fermé", "Mise en production"], "deployment_source_by_project": {"LIMU": "version"}}
    dep = deployed_tickets(df, cfg).set_index("Ticket")
    # LIMU : versions publiées seulement (LIMU-3 fermé mais sans version publiée : pas une mise en prod)
    assert set(dep.index) == {"LIMU-1", "LIMU-2", "LIVE-1"}
    assert dep.loc["LIMU-2", DEPLOY_DATE_COL] == pd.Timestamp("2026-10-20")
    assert dep.loc["LIVE-1", DEPLOY_DATE_COL] == pd.Timestamp("2026-10-03")
    assert delivery_days(df, cfg)["jours_livraison"] == 2                     # 20/10 (une version) + 03/10
    sans = deployed_tickets(df, {"deployment_statuses": ["Fermé", "Mise en production"]})
    assert set(sans["Ticket"]) == {"LIMU-3", "LIVE-1"}                          # comportement par défaut


def test_metrics_column_from_fix_versions(config):
    from services.metrics import build_tickets_dataframe
    from tests.conftest import make_issue
    it = make_issue("LIMU-9", "Story", [(24, "En cours de dev"), (48, "Approuvé")],
                    extra_fields={"fixVersions": [{"name": "1.0", "released": True, "releaseDate": "2026-03-02"}]})
    df = build_tickets_dataframe([it], config)
    assert df.loc[0, RELEASE_DATE_COL] == pd.Timestamp("2026-03-02")


def test_config_check_flags_unknown_source():
    from services.config_checks import ATTENTION, check_workflow_config
    found = [f for f in check_workflow_config({"deployment_source_by_project": {"LIMU": "versions"}})
             if f.cle == "deployment_source_by_project"]
    assert [f.niveau for f in found] == [ATTENTION]
    assert not [f for f in check_workflow_config({"deployment_source_by_project": {"LIMU": "Version"}})
                if f.cle == "deployment_source_by_project"]
