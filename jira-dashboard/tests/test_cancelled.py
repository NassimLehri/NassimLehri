"""Les tickets annulés ne font partie d'aucun périmètre de livraison."""

import pandas as pd

from services.dependencies import compute_dependency_risk
from services.epics import compute_epic_summary
from services.versions import compute_global_celerity_points_per_day, compute_version_burnup, compute_version_summary

CONFIG = {"closing_statuses": ["Fermé"], "cancelled_statuses": ["Annulé"]}
DF = pd.DataFrame({
    "Ticket": ["A-1", "A-2", "A-3"],
    "Statut": ["Fermé", "Fermé", "Annulé"],
    "Version": ["v1"] * 3,
    "Epic": ["E-1"] * 3,
    "Story Points": [3.0, 5.0, 8.0],
    "Date fermeture": pd.to_datetime(["2026-10-01", "2026-10-02", "2026-10-03"]),   # l'annulé a une date de résolution
})


def test_version_reaches_100_percent_without_cancelled_ticket():
    row = compute_version_summary(DF, CONFIG).iloc[0]
    assert row["Avancement (%)"] == 100.0 and row["SP total"] == 8.0 and row["Statut délai"] == "Terminée"


def test_epic_progress_ignores_cancelled_ticket():
    row = compute_epic_summary(DF, CONFIG).iloc[0]
    assert row["Avancement (%)"] == 100.0 and row["Nb tickets"] == 2


def test_burnup_and_global_celerity_ignore_cancelled_ticket():
    burnup, total = compute_version_burnup(DF, "v1", CONFIG)
    assert total == 8.0 and burnup["SP terminés cumulés"].iloc[-1] == 8.0
    with_cancelled = compute_global_celerity_points_per_day(DF)
    without = compute_global_celerity_points_per_day(DF, CONFIG)
    assert without < with_cancelled                       # les 8 SP annulés ne sont plus « terminés »


def test_cancelled_blocker_no_longer_blocks():
    links = pd.DataFrame({"Ticket": ["B-1", "B-2"], "Bloqué par": ["B-9", "B-8"]})
    tickets = pd.DataFrame({"Ticket": ["B-1", "B-2", "B-9", "B-8"], "Résumé": ["", "", "", ""],
                            "Statut": ["En cours", "En cours", "Annulé", "En cours"]})
    risk = compute_dependency_risk(links, tickets, CONFIG)
    assert list(risk["blocked"]["Ticket"]) == ["B-2"]          # B-1 n'est plus bloqué par un ticket annulé
