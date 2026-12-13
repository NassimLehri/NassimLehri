"""Fiabilité des données (v200) : contrôles repris des rapports mensuels d'anomalies et du rapport Lean (délai
quasi nul, environnement modifié, priorité changée après le départ du délai, échantillon réduit, anomalie qui pèse sur la moyenne)."""

import pandas as pd

from services.history_quality import attention_points, history_issues
from services.metrics import build_tickets_dataframe
from services.timeline import get_field_changes
from tests.conftest import T0, make_issue


def _hist(hours, field, frm, to, field_id=None):
    item = {"field": field, "fromString": frm, "toString": to}
    if field_id:
        item["fieldId"] = field_id
    return {"created": (T0 + pd.Timedelta(hours=hours)).strftime("%Y-%m-%dT%H:%M:%S.000+0000"), "items": [item]}


def test_field_changes_by_id_or_name():
    issue = {"changelog": {"histories": [_hist(5, "Environnement concerné", "Recette", "Production"),
                                         _hist(2, "Env (renommé)", None, "Recette", "customfield_1"),
                                         _hist(3, "Autre", "a", "b")]}}
    by_name = get_field_changes(issue, None, ["environnement concerné"])
    by_id = get_field_changes(issue, "customfield_1", [])
    assert [(c["from"], c["to"]) for c in by_name] == [("Recette", "Production")]
    assert [(c["from"], c["to"]) for c in by_id] == [(None, "Recette")]


def _anomaly(key, steps, histories=(), priority="High", env="Production"):
    issue = make_issue(key, "Anomalie", steps, extra_fields={"customfield_20001": {"value": env},
                                                              "priority": {"name": priority}})
    issue["changelog"]["histories"] += list(histories)
    return issue


def test_history_checks_on_anomalies(config):
    issues = [
        # Prête puis terminée 10 min plus tard : délai quasi nul ; environnement Recette -> Production
        _anomaly("LIMU-1", [(1, "Go pour Dev"), (1 + 10 / 60, "Fermé")],
                 [_hist(0.5, "Environnement", "Recette", "Production"), _hist(0.2, "Environnement", None, "Recette")]),
        # Priorité Medium -> High après le départ du délai : entre dans les urgentes, à examiner
        _anomaly("LIMU-2", [(1, "Go pour Dev"), (30, "Fermé")], [_hist(5, "priority", "Medium", "High")]),
        # High -> Highest après le départ : reste urgente, sans effet
        _anomaly("LIMU-3", [(1, "Go pour Dev"), (30, "Fermé")], [_hist(5, "priority", "High", "Highest")],
                 priority="Highest"),
    ]
    df = build_tickets_dataframe(issues, config)
    found = history_issues(df, config)
    by = {(r.Ticket, r.Problème): r.Détail for r in found.itertuples()}
    assert ("LIMU-1", "Délai quasi nul") in by and "10 min" in by[("LIMU-1", "Délai quasi nul")]
    assert by[("LIMU-1", "Environnement modifié")].startswith("Recette → Production")   # la 1re saisie n'est pas un changement
    assert "à examiner" in by[("LIMU-2", "Priorité changée après le début")]
    assert "départ du délai" in by[("LIMU-2", "Priorité changée après le début")]
    assert "sans effet" in by[("LIMU-3", "Priorité changée après le début")]
    assert ("LIMU-2", "Délai quasi nul") not in by


def test_attention_points():
    rows = pd.DataFrame({"Ticket": ["A", "B", "C", "D"], "Délai (j)": [1.0, 2.0, 1.5, 13.0],
                         "Date prête pour correction": pd.to_datetime(["2026-11-02 09:00"] * 4),
                         "Fin": pd.to_datetime(["2026-11-02 09:05", "2026-11-04 09:00", "2026-11-03 09:00", "2026-11-20 09:00"])})
    points = attention_points(rows, {}, "Délai (j)", end_col="Fin")
    assert points[0].startswith("Échantillon réduit (4 anomalies)")
    assert "D pèse fortement sur la moyenne (13,00 j). Sans cette anomalie, la moyenne est de 1,50 j au lieu de 4,38 j." in points
    assert any(p.startswith("1 anomalie(s) dont le départ et la fin s'enchaînent en moins de 15 minutes (A)") for p in points)
    # Dix délais réguliers : rien à signaler
    calm = pd.DataFrame({"Ticket": list("ABCDEFGHIJ"), "Délai (j)": [2.0, 2.5, 3.0, 2.0, 2.2, 2.8, 3.1, 2.4, 2.6, 2.9]})
    assert attention_points(calm, {}, "Délai (j)") == []
    assert attention_points(pd.DataFrame(), {}, "Délai (j)") == []


def test_attention_points_list_environment_and_priority(config):
    issues = [_anomaly("LIMU-1", [(1, "Go pour Dev"), (40, "Fermé")], [_hist(5, "Environnement", "Recette", "Production")]),
              _anomaly("LIMU-2", [(1, "Go pour Dev"), (30, "Fermé")], [_hist(5, "priority", "Low", "High")])]
    df = build_tickets_dataframe(issues, config)
    points = attention_points(df, config, "Délai de correction (j)", end_col="Date terminé (anomalie)")
    assert any(p.startswith("LIMU-1 : l'environnement a été modifié (Recette → Production") for p in points)
    assert any("LIMU-2" in p and "priorités urgentes" in p for p in points)


def test_committee_carries_the_attention_points(config):
    from services.committee import compute_committee
    issues = [_anomaly(f"LIMU-{i}", [(1, "Go pour Dev"), (1 + 5 / 60, "Fermé")]) for i in range(3)]
    df = build_tickets_dataframe(issues, config)
    c = compute_committee(df, config, issues, pd.Timestamp(T0).replace(day=1), include_sprints=False)
    assert any("Échantillon réduit" in p for p in c["points_attention"])
    assert any("moins de 15 minutes" in p for p in c["points_attention"])


def test_many_environment_changes_are_grouped(config):
    issues = [_anomaly(f"LIMU-{i}", [(1, "Go pour Dev"), (40, "Fermé")], [_hist(5, "Environnement", "Recette", "Production")])
              for i in range(1, 8)]
    df = build_tickets_dataframe(issues, config)
    points = attention_points(df, config, "Délai de correction (j)", end_col="Date terminé (anomalie)")
    env = [p for p in points if "environnement" in p]
    assert env == ["7 anomalies ont changé d'environnement (LIMU-1, LIMU-2, LIMU-3, LIMU-4, LIMU-5 ...) : chacune est "
                   "comptée dans son environnement actuel (détail : Administration › Vérifier les données)."]


def test_attention_points_robustness():
    # Sans historique (_transitions absent) et avec un index en double (tableaux concaténés)
    rows = pd.DataFrame({"Ticket": ["A", "B", "C"], "Délai (j)": [1.0, 1.2, 9.0]}, index=[0, 0, 1])
    points = attention_points(rows, {}, "Délai (j)")
    assert any(p.startswith("C pèse fortement sur la moyenne (9,00 j). Sans cette anomalie, la moyenne est de 1,10 j")
               for p in points)
