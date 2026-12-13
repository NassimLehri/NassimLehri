"""Tickets recalculés quand une nouvelle version de l'application est installée pendant que l'onglet est ouvert.

Cas réel (v147) : zip installé sans fermer l'application ; Streamlit a rechargé les pages mais gardé les
tickets calculés par la v146 -> export « Détail par anomalie » avec l'ancien délai et un départ vide.
"""

import pandas as pd
import pytest

from services import metrics
from services.config_sync import (STATUS_NONE, STATUS_REBUILT, current_app_version, fields_signature,
                                  sync_tickets_with_config)
from tests.conftest import make_issue


@pytest.mark.skipif(not metrics.CONFIG_PATH.exists(), reason="pas de config/workflow.yaml")
def test_new_app_version_rebuilds_tickets():
    cfg = metrics.load_workflow_config()
    issues = [make_issue("LIVE-1", "Anomalie", [(24, "Validée pour correction"), (72, "Livraison")])]
    state = {"issues": issues, "tickets_df": pd.DataFrame({"Ticket": ["LIVE-1"]}),       # calcul de l'ancienne version
             "app_version": "v0", "custom_fields_signature": fields_signature(cfg)}
    status, message = sync_tickets_with_config(state)
    assert status == STATUS_REBUILT and current_app_version() in message
    assert "Départ du délai depuis la priorité → livraison" in state["tickets_df"].columns
    assert state["app_version"] == current_app_version()
    assert sync_tickets_with_config(state) == (STATUS_NONE, None)                          # une seule fois
