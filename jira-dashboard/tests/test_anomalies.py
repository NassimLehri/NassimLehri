from services import sprint_reports  # les fonctions de sprint vivent ici (services/sprint.py réexporte)
import pandas as pd

from services.anomalies import (
    compute_backlog_by_environment,
    compute_backlog_history,
    compute_backlog_summary,
    compute_fix_delay_summary,
    compute_fix_delay_trend,
    explode_environments,
    select_anomalies,
)
from services.metrics import build_tickets_dataframe
from tests.conftest import make_issue

H = 24


def env(*names):
    return {"customfield_20001": [{"value": n} for n in names]}


def _issues():
    out = []
    # LIMU : prête à « Go pour Dev », terminée à « Approuvé »
    out.append(make_issue("LIMU-1", "Anomalie", [(2 * H, "Prise en compte"), (3 * H, "Go pour Dev"), (5 * H, "En cours de dev"), (8 * H, "Livré"), (9 * H, "En test"), (10 * H, "Approuvé")], extra_fields=env("Production")))
    # LIVE : prête à « Validée pour correction », terminée à « Validée »
    out.append(make_issue("LIVE-1", "Anomalie", [(1 * H, "Analyse MOE"), (2 * H, "Validée pour correction"), (4 * H, "Correction"), (6 * H, "Test"), (8 * H, "Livraison"), (12 * H, "Validée")], extra_fields=env("Recette")))
    # ouvertes
    out.append(make_issue("LIMU-2", "Anomalie", [(1 * H, "Open")], extra_fields=env("Production", "Recette")))
    out.append(make_issue("LIVE-2", "Anomalie", [(1 * H, "Correction")], extra_fields=env("Recette")))
    out.append(make_issue("LIMU-3", "Anomalie", [(1 * H, "Open")]))                     # sans environnement
    out.append(make_issue("LIMU-4", "Anomalie", [(1 * H, "Open"), (2 * H, "Annulé")], extra_fields=env("Production")))  # annulée
    out.append(make_issue("LIMU-5", "Story", [(1 * H, "En cours de dev")]))              # pas une anomalie
    return out


def _anos(config):
    return select_anomalies(build_tickets_dataframe(_issues(), config), config)


def test_ready_status_depends_on_the_project(config):
    df = _anos(config).set_index("Ticket")
    assert df.loc["LIMU-1", "Délai de correction (j)"] == 7.0    # Go pour Dev (3 j) -> Approuvé (10 j)
    assert df.loc["LIVE-1", "Délai de correction (j)"] == 10.0   # Validée pour correction (2 j) -> Validée (12 j)
    assert pd.isna(df.loc["LIMU-2", "Délai de correction (j)"])  # jamais prête / jamais terminée


def test_fix_delay_only_for_anomalies(config):
    full = build_tickets_dataframe(_issues(), config).set_index("Ticket")
    assert pd.isna(full.loc["LIMU-5", "Délai de correction (j)"])


def test_fix_delay_summary_and_trend(config):
    anos = _anos(config)
    summary = compute_fix_delay_summary(anos)
    assert summary["nb"] == 2 and summary["mediane"] == 8.5
    assert compute_fix_delay_trend(anos, "ME", min_tickets=1)["Nb anomalies"].sum() == 2
    assert compute_fix_delay_trend(anos, "ME", min_tickets=3).empty


def test_environment_is_extracted_and_exploded(config):
    anos = _anos(config)
    assert anos.set_index("Ticket").loc["LIMU-2", "Environnement"] == "Production, Recette"
    exploded = explode_environments(anos[anos["Ticket"] == "LIMU-2"])
    assert sorted(exploded["Environnement"]) == ["Production", "Recette"]


def test_backlog_by_environment_counts_open_only(config):
    anos = _anos(config)
    out = compute_backlog_by_environment(anos, config, split_by=None).set_index("Environnement")["Nombre"].to_dict()
    # ouvertes : LIMU-2 (Production+Recette), LIVE-2 (Recette), LIMU-3 (sans env) ; LIMU-4 annulée exclue
    assert out == {"Recette": 2, "Production": 1, "Non renseigné": 1}


def test_backlog_summary_and_history(config):
    anos = _anos(config)
    summary = compute_backlog_summary(anos, config).set_index("Environnement")
    assert summary.loc["Recette", "Anomalies ouvertes"] == 2
    history = compute_backlog_history(anos, config, freq="ME", now=pd.Timestamp("2026-02-15"))
    last = history[history["Période"] == history["Période"].max()].set_index("Environnement")["Anomalies ouvertes"]
    assert last["Recette"] == 2 and last["Production"] == 1   # LIMU-1 / LIVE-1 terminées, LIMU-4 annulée


# ---------------------------------------------------------------------
# Anomalies par version
# ---------------------------------------------------------------------
from services.anomalies import SANS_VERSION, compute_anomalies_by_version, order_versions  # noqa: E402


def _vissue(key, priority, affects, fix, final):
    steps = [(1 * H, "Open"), (2 * H, "Go pour Dev")] + ([(5 * H, final)] if final else [])
    return make_issue(
        key, "Anomalie", steps,
        extra_fields={
            "priority": {"name": priority},
            "versions": [{"name": v} for v in affects],
            "fixVersions": [{"name": v} for v in fix],
        },
    )


def _version_anos(config):
    issues = [
        _vissue("LIMU-10", "High", ["1.2"], ["1.3"], "Approuvé"),
        _vissue("LIMU-11", "Low", ["1.2"], ["1.3"], "Approuvé"),
        _vissue("LIMU-12", "High", ["1.2", "1.10"], ["1.10"], None),   # ouverte : détectée deux fois, pas corrigée
        _vissue("LIMU-13", "High", [], [], "Approuvé"),                # sans version
        _vissue("LIMU-14", "High", ["1.2"], [], "Annulé"),             # annulée : exclue des détectées
    ]
    return select_anomalies(build_tickets_dataframe(issues, config), config)


def test_detected_by_version_and_priority(config):
    out = compute_anomalies_by_version(_version_anos(config), config, "detected")
    counts = {(r.Version, r.Priorité): r.Nombre for r in out.itertuples()}
    assert counts[("1.2", "High")] == 2 and counts[("1.2", "Low")] == 1   # LIMU-10 + LIMU-12
    assert counts[("1.10", "High")] == 1           # anomalie multi-versions comptée dans chacune
    assert counts[(SANS_VERSION, "High")] == 1
    assert sum(counts.values()) == 5               # l'annulée n'est pas comptée


def test_fixed_by_version_counts_closed_only(config):
    out = compute_anomalies_by_version(_version_anos(config), config, "fixed")
    counts = {(r.Version, r.Priorité): r.Nombre for r in out.itertuples()}
    assert counts == {("1.3", "High"): 1, ("1.3", "Low"): 1, (SANS_VERSION, "High"): 1}


def test_order_versions_naturally_and_by_date():
    assert order_versions(["1.10", "1.2", SANS_VERSION, "1.3"]) == ["1.2", "1.3", "1.10", SANS_VERSION]
    dates = {"1.10": {"releaseDate": "2026-01-01"}, "1.2": {"releaseDate": "2026-06-01"}}
    assert order_versions(["1.2", "1.10", "2.0"], dates) == ["1.10", "1.2", "2.0"]


def test_priority_delay_uses_last_change_to_current_priority():
    from services.metrics import get_last_priority_change
    issue = {"changelog": {"histories": [
        {"created": "2026-01-01T10:00:00.000+0000", "items": [{"field": "priority", "toString": "Critique"}]},
        {"created": "2026-01-05T10:00:00.000+0000", "items": [{"field": "priority", "toString": "Mineure"}]},
        {"created": "2026-01-10T10:00:00.000+0000", "items": [{"field": "priority", "toString": "Critique"}]},
    ]}}
    assert get_last_priority_change(issue, "Critique") == pd.Timestamp("2026-01-10 10:00:00")
    assert get_last_priority_change(issue, "Haute") is None


def test_priority_delay_by_priority_and_trend():
    from services.anomalies import compute_priority_delay_by_priority, compute_priority_delay_trend
    df = pd.DataFrame({
        "Priorité": ["Critique"] * 4 + ["Mineure"],
        "Délai depuis la priorité (j)": [1.0, 2.0, 3.0, 10.0, 5.0],
        "Délai de correction (j)": [1.0] * 5,
        "Date terminé (anomalie)": pd.to_datetime(["2026-03-02", "2026-03-10", "2026-03-20", "2026-04-02", "2026-03-05"]),
    })
    out = compute_priority_delay_by_priority(df)
    row = out[out["Priorité"] == "Critique"].iloc[0]
    assert row["Nb anomalies"] == 4 and row["Médiane (j)"] == 2.5
    trend = compute_priority_delay_trend(df, "Critique", "ME", min_tickets=3)
    assert len(trend) == 1 and trend.iloc[0]["Médiane (j)"] == 2.0


def test_priority_columns_present_in_dataframe(config):
    df = _anos(config)
    assert {"Date dernier passage à la priorité", "Délai depuis la priorité (j)"} <= set(df.columns)
    done = df.dropna(subset=["Délai depuis la priorité (j)"])
    assert (done["Délai depuis la priorité (j)"] >= 0).all()


def test_delay_by_period_and_priority_both_measures():
    from services.anomalies import compute_delay_by_period_and_priority
    df = pd.DataFrame({
        "Priorité": ["Critique", "Critique", "Mineure", "Mineure", "Mineure"],
        "Délai de correction (j)": [1.0, 3.0, 4.0, 6.0, 8.0],
        "Délai depuis la priorité (j)": [2.0, 4.0, 5.0, 7.0, 9.0],
        "Date terminé (anomalie)": pd.to_datetime(["2026-03-02", "2026-03-10", "2026-03-05", "2026-03-20", "2026-04-01"]),
    })
    a = compute_delay_by_period_and_priority(df, "Délai de correction (j)", "ME", min_tickets=2)
    assert len(a) == 2 and set(a["Priorité"]) == {"Critique", "Mineure"}
    assert a[a["Priorité"] == "Critique"].iloc[0]["Médiane (j)"] == 2.0
    b = compute_delay_by_period_and_priority(df, "Délai depuis la priorité (j)", "ME", min_tickets=1)
    assert len(b) == 3 and b[(b["Priorité"] == "Mineure") & (b["Période"] == pd.Timestamp("2026-04-01"))].iloc[0]["Nb anomalies"] == 1


def test_created_vs_fixed_monthly_with_split_and_gaps():
    from services.anomalies import compute_created_vs_fixed
    df = pd.DataFrame({
        "Date création": pd.to_datetime(["2026-01-05", "2026-01-20", "2026-03-02", "2026-03-03"]),
        "Date terminé (anomalie)": pd.to_datetime(["2026-02-10", pd.NaT, "2026-03-15", pd.NaT]),
        "Date fermeture": pd.to_datetime([pd.NaT, "2026-03-30", pd.NaT, pd.NaT]),
        "Priorité": ["Haute", "Basse", "Haute", "Haute"],
        "Environnement": ["Production", "Production, Recette", None, "Recette"],
        "Projet": ["LIMU"] * 4,
    })
    out = compute_created_vs_fixed(df, "ME")
    assert list(out["Créées"]) == [2, 0, 2] and list(out["Corrigées"]) == [0, 1, 2]   # février présent à 0
    assert list(out["Solde"]) == [2, -1, 0]
    by_prio = compute_created_vs_fixed(df, "ME", "Priorité")
    assert by_prio[(by_prio["Groupe"] == "Haute") & (by_prio["Période"] == pd.Timestamp("2026-03-01"))].iloc[0]["Créées"] == 2
    by_env = compute_created_vs_fixed(df, "ME", "Environnement")
    assert set(by_env["Groupe"]) == {"Production", "Recette", "Non renseigné"}
    assert by_env["Créées"].sum() == 5   # l'anomalie multi-environnements compte dans chacun


def test_means_present_in_priority_delay_tables():
    from services.anomalies import compute_delay_by_period_and_priority, compute_fix_delay_by_group, compute_priority_delay_by_priority
    df = pd.DataFrame({
        "Priorité": ["Haute"] * 3,
        "Projet": ["LIMU"] * 3,
        "Délai de correction (j)": [1.0, 2.0, 6.0],
        "Délai depuis la priorité (j)": [2.0, 3.0, 7.0],
        "Date terminé (anomalie)": pd.to_datetime(["2026-03-02", "2026-03-10", "2026-03-20"]),
    })
    assert compute_fix_delay_by_group(df, "Priorité").iloc[0]["Moyenne (j)"] == 3.0
    assert compute_priority_delay_by_priority(df).iloc[0]["Moyenne (j)"] == 4.0
    p = compute_delay_by_period_and_priority(df, "Délai de correction (j)", "ME", 1)
    assert p.iloc[0]["Moyenne (j)"] == 3.0 and p.iloc[0]["Médiane (j)"] == 2.0


def _qdf():
    return pd.DataFrame({
        "Ticket": ["A-1", "A-2", "A-3", "A-4"], "Résumé": ["a", "b", "c", "d"], "Projet": ["LIMU", "LIMU", "LIVE", "LIVE"],
        "Statut": ["Approuvé", "Weird", "Validée", "Open"],
        "Priorité": ["High", "High", "Highest", "Highest"],
        "Environnement": ["Production", None, "Recette", None],
        "Sévérité": ["Majeure", None, None, "Mineure"],
        "Version détectée": [None] * 4,
        "Date création": pd.to_datetime(["2026-01-01", "2026-01-01", "2026-01-01", "2026-01-01"]),
        "Date prête pour correction": pd.to_datetime(["2026-01-02", None, None, "2026-01-05"]),
        "Date terminé (anomalie)": pd.to_datetime(["2026-01-10", None, "2026-01-08", None]),
        "Délai de correction (j)": [8.0, None, None, None],
    })


def test_data_quality_and_exclusions(config):
    from services.anomalies import compute_data_quality, compute_excluded_from_fix_delay, compute_unclassified_statuses
    q = compute_data_quality(_qdf(), config).set_index("Projet")
    assert q.loc["LIVE", "Terminées sans « prête »"] == 1 and q.loc["LIMU", "Terminées sans « prête »"] == 0
    assert q.loc["LIVE", "dont exclues du délai"] == 1
    assert q.loc["LIMU", "Avec environnement (%)"] == 50
    ex = compute_excluded_from_fix_delay(_qdf(), config)
    assert ex == {"terminees": 2, "avec_delai": 1, "exclues": 1, "repli": 0}
    unk = compute_unclassified_statuses(_qdf(), config)
    assert list(unk["Statut"]) == ["Weird"]


def test_targets_overdue_and_backlog_age(config):
    from services.anomalies import (compute_backlog_age_by_priority, compute_backlog_age_summary,
                                    compute_overdue_open, compute_target_compliance)
    df = _qdf()
    targets = {"highest": 2, "High": 5}
    comp = compute_target_compliance(df, targets)
    assert comp.iloc[0]["Priorité"] == "High" and comp.iloc[0]["Dans les temps"] == 0   # 8 j > 5 j
    now = pd.Timestamp("2026-01-20")
    over = compute_overdue_open(df, config, targets, now=now)
    assert set(over["Ticket"]) == {"A-2", "A-4"}                                          # A-4 : prête le 05/01 -> 15 j
    assert over.set_index("Ticket").loc["A-4", "Âge (j)"] == 15.0
    age = compute_backlog_age_by_priority(df, config, now=now)
    assert age["Nombre"].sum() == 2 and (age["Tranche d'âge"] == "7-30 j").any()
    summ = compute_backlog_age_summary(df, config, now=now)
    assert summ["Anomalies ouvertes"].sum() == 2


def test_fix_delay_fallback_to_dev_start(config):
    issues = [make_issue("LIVE-90", "Anomalie", [(1 * H, "Ouvert"), (3 * H, "Correction"), (7 * H, "Validée")])]  # jamais « Validée pour correction »
    off = build_tickets_dataframe(issues, config).iloc[0]
    assert pd.isna(off["Délai de correction (j)"])
    on = build_tickets_dataframe(issues, {**config, "anomaly_delay_fallback_to_dev_start": True}).iloc[0]
    assert on["Départ du délai de correction"] == "Début dev (repli)" and on["Délai de correction (j)"] == 4.0


def test_versions_throughput_and_team_size():
    from services.versions import compute_team_throughput_per_business_day, latest_team_size
    assert compute_team_throughput_per_business_day(0.5, 8) == 4.0
    assert compute_team_throughput_per_business_day(None, 8) is None and compute_team_throughput_per_business_day(0.5, 0) is None
    data = {"LIVE MM Sprint 27": {"nb_developpeurs": 6}, "LIVE MM Sprint 32": {"nb_developpeurs": 11}, "LIVE MM Sprint 40": {"jours_dev_total": 6.0}}
    assert latest_team_size(data) == 11.0


def test_bulk_capacity_save_preserves_existing(tmp_path, monkeypatch):
    import yaml
    from services import sprint as sp
    f = tmp_path / "hist.yaml"
    f.write_text(yaml.safe_dump({"sprints": {"S1": {"atteint": True, "commentaire": "ok", "date_saisie": "2026-01-01 10:00"}},
                                 "celerite_references": [{"sprint_depart": "S1", "celerite_points_jour_dev": 0.5}]}), encoding="utf-8")
    from services import sprint_history
    monkeypatch.setattr(sprint_history, "GOALS_HISTORY_PATH", f)  # le stockage vit dans sprint_history
    table = pd.DataFrame({"Sprint": ["S1", "S2", "S3"], "Jours-développeur": [40.0, 30.5, None], "Nb développeurs": [5, None, None]})
    assert sp.save_capacities_bulk(table) == 2
    d = yaml.safe_load(f.read_text(encoding="utf-8"))
    assert d["sprints"]["S1"] == {**d["sprints"]["S1"], "atteint": True, "jours_dev_total": 40.0, "nb_developpeurs": 5}
    assert d["sprints"]["S2"]["jours_dev_total"] == 30.5 and "S3" not in d["sprints"]
    assert d["celerite_references"][0]["sprint_depart"] == "S1"
    assert sp.save_capacities_bulk(table) == 0     # idempotent
    vel = pd.DataFrame({"Sprint": ["LIVE MM Sprint 10", "LIVE MM Sprint 9"], "État": ["closed"] * 2, "SP terminés": [1, 2], "Nb tickets terminés": [1, 1]})
    assert list(sp.build_capacity_table(vel)["Sprint"]) == ["LIVE MM Sprint 9", "LIVE MM Sprint 10"]


def test_monthly_report_counts_and_pdf(config):
    from services.export_report import build_monthly_report_pdf
    from services.monthly_report import compute_monthly_report
    df = build_tickets_dataframe(_issues(), config)
    created_month = pd.to_datetime(df["Date création"]).min()
    r = compute_monthly_report(df, {**config, "anomaly_fix_targets_days": {"Medium": 5}}, [], created_month)
    anos = select_anomalies(df, config)
    in_month = pd.to_datetime(anos["Date création"]).dt.to_period("M") == created_month.to_period("M")
    assert r["anomalies"]["creees"] == int(in_month.sum())
    assert r["anomalies"]["backlog_fin"] >= 0 and isinstance(r["sprints"], list)
    pdf = build_monthly_report_pdf("Test", r)
    assert pdf[:4] == b"%PDF"


def test_goal_trend_ignores_empty_result(monkeypatch):
    from services import sprint as sp
    hist = {"S01": {"atteint": True}, "S02": {"atteint": None, "jours_dev_total": 10.0}, "S03": {"jours_dev_total": 5.0}}
    monkeypatch.setattr(sprint_reports, "load_sprint_manual_data", lambda: hist)
    out = sp.build_goal_achievement_trend(pd.DataFrame())
    assert list(out["Sprint"]) == ["S01"]


def test_filter_priority_and_environment_combined():
    from services.anomalies import filter_anomalies, list_environments
    df = pd.DataFrame({
        "Priorité": ["High", "High", "Low", None],
        "Environnement": ["Production", "Recette", "Production, Recette", None],
    })
    assert list_environments(df) == ["Production", "Recette", "Non renseigné"]
    both = filter_anomalies(df, ["High"], ["Production"])
    assert len(both) == 1 and both.iloc[0]["Environnement"] == "Production"
    multi = filter_anomalies(df, ["Low"], ["Recette"])                     # multi-environnements : retenue
    assert len(multi) == 1
    assert len(filter_anomalies(df, None, ["Non renseigné"])) == 1          # sans environnement
    assert len(filter_anomalies(df, [], None)) == 0 and len(filter_anomalies(df, None, None)) == 4


def test_measure_comparison_on_common_population():
    from services.anomalies import common_delay_population, compute_measure_comparison, explain_population_gap
    df = pd.DataFrame({
        "Priorité": ["High", "High", "High", "Low"],
        "Délai de correction (j)": [10.0, 20.0, None, 5.0],
        "Délai depuis la priorité (j)": [14.0, None, 30.0, 8.0],
    })
    assert explain_population_gap(df) == {"communes": 2, "seulement_pretes": 1, "seulement_priorite": 1}
    assert len(common_delay_population(df)) == 2
    cmp = compute_measure_comparison(df).set_index("Priorité")
    assert cmp.loc["High", "Anomalies"] == 1 and cmp.loc["High", "Écart médian (j)"] == 4.0
    assert cmp.loc["Toutes", "Anomalies"] == 2 and cmp.loc["Toutes", "Écart moyen (j)"] == 3.5


def test_delay_since_priority_starts_at_latest_of_ready_and_priority_change(config):
    from tests.conftest import T0

    def issue(key, steps, prio_change_day=None):
        it = make_issue(key, "Anomalie", steps, extra_fields={"priority": {"name": "High"}})
        if prio_change_day is not None:
            ts = T0 + pd.Timedelta(days=prio_change_day)
            it["changelog"]["histories"].append({"created": ts.strftime("%Y-%m-%dT%H:%M:%S.000+0000"),
                                                 "items": [{"field": "priority", "fromString": "Low", "toString": "High"}]})
        return it

    path = [(3 * H, "Go pour Dev"), (5 * H, "En cours de dev"), (10 * H, "Approuvé")]      # prête J3, terminée J10
    df = build_tickets_dataframe([
        issue("LIMU-71", path),                                   # jamais requalifiée -> départ = « prête »
        issue("LIMU-72", path, prio_change_day=1),                # requalifiée AVANT « prête » -> départ = « prête »
        issue("LIMU-73", path, prio_change_day=6),                # requalifiée APRÈS « prête » -> chronomètre repart à J6
        issue("LIMU-74", [(1 * H, "Open"), (5 * H, "En cours de dev"), (10 * H, "Approuvé")]),   # jamais « prête »
    ], {**config, "anomaly_delay_fallback_to_dev_start": False}).set_index("Ticket")
    assert df.loc["LIMU-71", "Délai depuis la priorité (j)"] == 7.0 == df.loc["LIMU-71", "Délai de correction (j)"]
    assert df.loc["LIMU-72", "Délai depuis la priorité (j)"] == 7.0
    assert df.loc["LIMU-73", "Délai depuis la priorité (j)"] == 4.0 and df.loc["LIMU-73", "Délai de correction (j)"] == 7.0
    assert pd.isna(df.loc["LIMU-74", "Délai depuis la priorité (j)"])


def test_delay_since_priority_uses_last_passage_to_high_or_highest(config):
    from tests.conftest import T0
    path = [(3 * H, "Go pour Dev"), (5 * H, "En cours de dev"), (12 * H, "Approuvé")]   # prête J3, terminée J12
    it = make_issue("LIMU-81", "Anomalie", path, extra_fields={"priority": {"name": "Medium"}})   # priorité actuelle Medium
    for day, frm, to in ((4, "Low", "High"), (6, "High", "Medium"), (7, "Medium", "Highest"), (8, "Highest", "High"),
                         (9, "High", "Medium")):                                     # dernier passage EN urgent = J7
        ts = (T0 + pd.Timedelta(days=day)).strftime("%Y-%m-%dT%H:%M:%S.000+0000")
        it["changelog"]["histories"].append({"created": ts, "items": [{"field": "priority", "fromString": frm, "toString": to}]})
    df = build_tickets_dataframe([it], {**config, "anomaly_delay_fallback_to_dev_start": False}).set_index("Ticket")
    assert df.loc["LIMU-81", "Délai depuis la priorité (j)"] == 5.0      # J7 -> J12 (Highest -> High à J8 ignoré)
    assert df.loc["LIMU-81", "Délai de correction (j)"] == 9.0           # J3 -> J12


def test_delivery_delay_stops_at_delivery_status(config):
    from tests.conftest import T0
    cfg = {**config, "anomaly_ready_status": {"LIMU": ["Go pour Dev"]}, "anomaly_delivery_status": {"LIMU": ["Livraison"]}}
    path = [(3 * H, "Go pour Dev"), (5 * H, "En cours de dev"), (8 * H, "Livraison"), (12 * H, "Approuvé")]
    it = make_issue("LIMU-91", "Anomalie", path, extra_fields={"priority": {"name": "High"}})
    ts = (T0 + pd.Timedelta(days=5)).strftime("%Y-%m-%dT%H:%M:%S.000+0000")
    it["changelog"]["histories"].append({"created": ts, "items": [{"field": "priority", "toString": "High"}]})
    df = build_tickets_dataframe([it], cfg).set_index("Ticket")
    assert df.loc["LIMU-91", "Délai prête → livraison (j)"] == 5.0              # J3 -> J8
    assert df.loc["LIMU-91", "Délai depuis la priorité → livraison (j)"] == 3.0  # J5 -> J8
    assert df.loc["LIMU-91", "Délai de correction (j)"] == 9.0                  # J3 -> J12
    sans = build_tickets_dataframe([it], {**cfg, "anomaly_delivery_status": {}}).set_index("Ticket")
    assert pd.isna(sans.loc["LIMU-91", "Délai prête → livraison (j)"])


def test_data_quality_with_dev_start_fallback(config):
    """Repli « début dev » : l'anomalie n'est PAS passée par « prête », et n'est pas exclue du délai."""
    from services.anomalies import compute_data_quality
    df = _qdf()
    df["Départ du délai de correction"] = ["Prête", None, "Début dev (repli)", "Prête"]
    df.loc[2, "Date prête pour correction"] = pd.Timestamp("2026-01-03")    # date du début de dev (repli)
    df.loc[2, "Délai de correction (j)"] = 5.0
    q = compute_data_quality(df, config).set_index("Projet")
    assert q.loc["LIVE", "Passées par « prête » (%)"] == 50                  # A-4 seulement, pas le repli
    assert q.loc["LIVE", "Terminées sans « prête »"] == 1 and q.loc["LIVE", "dont exclues du délai"] == 0


def test_backlog_history_matches_naive_count(config):
    """Le comptage vectorisé de l'historique du backlog = filtrage naïf, période par période."""
    import random
    from services.anomalies import compute_backlog_history
    random.seed(5)
    rows = []
    for i in range(200):
        created = pd.Timestamp("2026-01-01") + pd.Timedelta(hours=random.randint(0, 24 * 200))
        done = created + pd.Timedelta(hours=random.randint(1, 24 * 90)) if random.random() < 0.7 else pd.NaT
        rows.append({"Ticket": f"A-{i}", "Projet": "LIMU", "Statut": "Approuvé" if pd.notna(done) else "Open",
                     "Environnement": random.choice(["Production", "Recette", None]),
                     "Date création": created, "Date terminé (anomalie)": done, "Date fermeture": done})
    df = pd.DataFrame(rows)
    now = pd.Timestamp("2026-10-01")
    from services.periods import period_start
    out = compute_backlog_history(df, config, freq="W", now=now).set_index(["Période", "Environnement"])
    points = list(pd.date_range(df["Date création"].min(), now, freq="W")) + [now]   # mêmes bornes
    env = df["Environnement"].fillna("Non renseigné")
    for point in points:
        for name in ("Production", "Recette", "Non renseigné"):
            naive = ((df["Date création"] <= point) & (df["Date fermeture"].isna() | (df["Date fermeture"] > point))
                     & (env == name)).sum()
            if point is not now and period_start(point, "W") == period_start(now, "W"):
                continue                                   # même semaine que « maintenant » : la dernière l'emporte
            assert out.loc[(period_start(point, "W"), name), "Anomalies ouvertes"] == naive, (point, name)


def test_escalation_high_to_highest_is_not_a_new_start():
    # Cas réels LIVE-22872 / LIVE-22908 : High -> Highest APRÈS « prête » ne relance pas le délai (export DCAR 2).
    from services.metrics import get_last_priority_change
    issue = {"changelog": {"histories": [
        {"created": "2026-05-21T10:59:00.000+0000", "items": [{"field": "priority", "fromString": "Medium", "toString": "High"}]},
        {"created": "2026-05-29T15:17:00.000+0000", "items": [{"field": "priority", "fromString": "High", "toString": "Highest"}]},
    ]}}
    assert get_last_priority_change(issue, ["High", "Highest"]) == pd.Timestamp("2026-05-21 10:59:00")
    assert get_last_priority_change(issue, ["Highest"]) == pd.Timestamp("2026-05-29 15:17:00")


def test_delivery_uses_last_passage_to_delivery_status(config):
    # Cas réel LIVE-22131 : livrée, retour, relivrée -> la fin est la DERNIÈRE livraison (TimeLivraison Excel).
    cfg = {**config, "anomaly_ready_status": {"LIMU": ["Go pour Dev"]}, "anomaly_delivery_status": {"LIMU": ["Livraison"]}}
    path = [(3 * H, "Go pour Dev"), (5 * H, "Livraison"), (6 * H, "En cours de dev"), (9 * H, "Livraison"), (12 * H, "Approuvé")]
    it = make_issue("LIMU-92", "Anomalie", path, extra_fields={"priority": {"name": "Medium"}})
    df = build_tickets_dataframe([it], cfg).set_index("Ticket")
    assert df.loc["LIMU-92", "Délai prête → livraison (j)"] == 6.0              # J3 -> J9 (et non J5)
    assert df.loc["LIMU-92", "Départ du délai depuis la priorité → livraison"] == df.loc["LIMU-92", "Date prête pour correction"]
