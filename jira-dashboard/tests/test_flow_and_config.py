from services import sprint_reports  # les fonctions de sprint vivent ici (services/sprint.py réexporte)
from services import sprint_velocity  # les fonctions de sprint vivent ici (services/sprint.py réexporte)
import pandas as pd

from services.config_impact import build_change_report
from services.flow import (
    compute_active_vs_queue,
    compute_aging_wip,
    compute_phase_breakdown_trend,
    compute_time_per_status,
    compute_wip_alert,
)
from services.metrics import build_tickets_dataframe
from tests.conftest import make_issue

H = 24


def _df(config):
    now = pd.Timestamp.now().normalize()
    created = now - pd.Timedelta(days=40)
    issues = []
    for i in range(6):
        issues.append(make_issue(f"LIMU-{i}", "Story", [
            (1 * H, "En cours de dev"), (3 * H, "Livré"), (5 * H, "En test"), (5 * H + 1, "Approuvé"), (9 * H, "Fermé"),
        ], created=created + pd.Timedelta(days=i)))
    issues.append(make_issue("LIMU-90", "Task", [(1 * H, "In Progress"), (2 * H, "Suspended")], created=created))
    issues.append(make_issue("LIMU-91", "Task", [(1 * H, "In Progress")], created=created))
    return build_tickets_dataframe(issues, config)


def test_aging_excludes_suspended(config):
    df = _df(config)
    keys = set(compute_aging_wip(df, config)["Ticket"])
    assert "LIMU-90" not in keys and "LIMU-91" in keys
    keys_incl = set(compute_aging_wip(df, {**config, "suspended_statuses": []})["Ticket"])
    assert "LIMU-90" in keys_incl


def test_time_per_status_has_p85(config):
    out = compute_time_per_status(_df(config))
    assert "Temps P85 (j)" in out.columns
    assert (out["Temps P85 (j)"] >= out["Temps médian (j)"]).all()


def test_phase_breakdown_adds_up(config):
    out = compute_phase_breakdown_trend(_df(config), freq="ME", min_tickets=1, include_wait=False)
    assert {"Développement", "Revue Tech"} <= set(out["Phase"])
    assert (out["Jours"] >= 0).all()


def test_active_vs_queue_splits_cycle(config):
    par_ticket, par_statut = compute_active_vs_queue(_df(config), config)
    assert not par_ticket.empty
    assert ((par_ticket["Actif (j)"] + par_ticket["Attente (j)"]) - par_ticket["Cycle (j)"]).abs().max() < 0.02
    assert "Livré (LIMU)" in set(par_statut["Statut d'attente"])  # file d'attente avant test


def test_active_vs_queue_needs_active_statuses(config):
    cfg = {**config, "active_statuses": []}
    par_ticket, _ = compute_active_vs_queue(_df(config), cfg)
    assert par_ticket.empty


def test_wip_alert_flags_a_spike():
    dates = pd.date_range("2026-01-01", periods=30, freq="W")
    bands = pd.DataFrame({"Date": dates, "En cours": [10] * 29 + [30]})
    alert = compute_wip_alert(bands, history_days=400)
    assert alert["depassement"] and alert["seuil"] == 10.0


def test_wip_alert_needs_history():
    bands = pd.DataFrame({"Date": pd.date_range("2026-01-01", periods=4, freq="W"), "En cours": [1, 2, 3, 4]})
    assert compute_wip_alert(bands) == {}


def test_config_change_report_lists_reclassified_tickets(config):
    before = _df(config)
    cfg_after = {**config, "closing_statuses": [s for s in config["closing_statuses"] if s != "Approuvé"]}
    # les tickets finissent à « Fermé » : on les fait finir à Approuvé pour que le changement ait un effet
    issues = [make_issue(f"LIMU-{i}", "Story", [(1 * H, "En cours de dev"), (3 * H, "Livré"), (5 * H, "En test"), (6 * H, "Approuvé")]) for i in range(3)]
    b = build_tickets_dataframe(issues, config)
    a = build_tickets_dataframe(issues, cfg_after)
    report = build_change_report(b, config, a, cfg_after)
    assert report["has_changes"]
    assert int(report["classes"]["Tickets"].sum()) == 3
    assert set(report["classes"]["De"]) == {"terminé"} and set(report["classes"]["Vers"]) == {"en cours"}
    assert not build_change_report(before, config, before, config)["has_changes"]


def test_goal_trend_sorted_by_sprint_number(monkeypatch):
    import pandas as pd
    from services import sprint as sp
    hist = {f"LIVE MM Sprint {n:02d}": {"atteint": True} for n in (28, 3, 27, 32, 1)}
    monkeypatch.setattr(sprint_reports, "load_sprint_manual_data", lambda: hist)
    directory = pd.DataFrame({
        "Sprint": ["LIVE MM Sprint 28", "LIVE MM Sprint 27"],
        "Date début": [pd.Timestamp("2026-07-01"), pd.NaT],
    })
    out = sp.build_goal_achievement_trend(directory)
    assert list(out["Sprint"]) == [f"LIVE MM Sprint {n:02d}" for n in (1, 3, 27, 28, 32)]


def test_celerity_is_per_dev_day_only(monkeypatch):
    import pandas as pd
    from services import sprint as sp
    monkeypatch.setattr(sprint_velocity, "get_team_capacity_days", lambda name: 46.0)
    directory = pd.DataFrame({"Sprint": ["S27"], "État": ["closed"],
                              "Date début": [pd.Timestamp("2026-07-01")],
                              "Date fin": [pd.Timestamp("2026-07-14")],
                              "Date clôture": [pd.NaT], "Objectif": [""]})
    tickets = pd.DataFrame({"Sprint": ["S27"] * 3, "Statut": ["Terminé"] * 2 + ["En cours"],
                            "Story Points": [3.0, 2.0, 5.0]})
    df = sp.compute_velocity_trend(tickets, directory, {"closing_statuses": ["Terminé"]})
    assert not any("ouvré)" in c for c in df.columns)
    assert df.loc[0, "Célérité (pts/j-dev)"] == round(5 / 46, 2)
    assert df.loc[0, "Célérité (tickets/j-dev)"] == round(2 / 46, 2)


def test_monte_carlo_flags_capped_simulations():
    from services.forecast import monte_carlo_how_long, monte_carlo_how_many
    slow = monte_carlo_how_long([0, 0, 0, 1], num_items=500, num_simulations=200, seed=1)
    assert slow["part_plafonnee"] > 0.9 and slow["p50"] == 365          # plafonné : signalé à la page
    fast = monte_carlo_how_long([2, 3, 4], num_items=30, num_simulations=200, seed=1)
    assert fast["part_plafonnee"] == 0 and 7 <= fast["p85"] <= 15
    many = monte_carlo_how_many([1, 1, 1], num_periods=10, num_simulations=50, seed=1)
    assert many["p85"] == many["p50"] == 10.0                            # débit constant : pas d'incertitude
