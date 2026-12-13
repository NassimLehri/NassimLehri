"""Section « Délai de correction » : mesure au choix, toutes priorités confondues, filtre appliqué."""

from pathlib import Path

import pandas as pd
from streamlit.testing.v1 import AppTest

from services.anomalies import compute_fix_delay_summary, compute_fix_delay_trend
from services.metrics import build_tickets_dataframe
from tests.test_pages_smoke import _issues

PAGE = str(Path(__file__).resolve().parent.parent / "vues" / "06_Tests_Xray.py")


def test_summary_and_trend_for_any_measure():
    df = pd.DataFrame({
        "Délai depuis la priorité (j)": [1.0, 3.0, 8.0, 2.0],
        "Date terminé (anomalie)": pd.to_datetime(["2026-08-03", "2026-08-10", "2026-08-20", "2026-10-02"]),
    })
    s = compute_fix_delay_summary(df, "Délai depuis la priorité (j)")
    assert (s["nb"], s["mediane"], s["moyenne"]) == (4, 2.5, 3.5)
    trend = compute_fix_delay_trend(df, "ME", min_tickets=3, value_col="Délai depuis la priorité (j)", keep_small=True)
    assert list(trend["Nb anomalies"]) == [3, 0, 1]                    # septembre vide, octobre sous le seuil
    assert trend["Médiane (j)"].notna().tolist() == [True, False, False]   # => trous dans la courbe


def test_page_metrics_follow_priority_filter_and_measure(monkeypatch, config):
    import services.metrics as metrics
    monkeypatch.setattr(metrics, "load_workflow_config", lambda *a, **k: config)
    issues = _issues()
    df = build_tickets_dataframe(issues, config)
    at = AppTest.from_file(PAGE, default_timeout=60)
    at.session_state["tickets_df"] = df
    at.session_state["issues"] = issues
    at.run()
    assert not at.exception

    def measured():
        return [m.value for m in at.metric if m.label == "Anomalies mesurées"][0]

    assert measured() == "6"                                          # 6 anomalies, toutes priorités
    [m for m in at.multiselect if m.key == "anos_filter_prio"][0].set_value(["High"]).run()
    assert measured() == "2" and not at.exception                     # seulement les « High », regroupées
    radio = [r for r in at.radio if r.key == "anos_fix_measure"][0]
    assert list(radio.options) == ["« Prête » → terminée", "Depuis la priorité → terminée"]
    radio.set_value("Depuis la priorité → terminée").run()
    assert not at.exception and any(m.label == "Délai moyen" for m in at.metric)


def test_detail_table_lists_the_measured_anomalies(monkeypatch, config):
    import services.metrics as metrics
    monkeypatch.setattr(metrics, "load_workflow_config", lambda *a, **k: config)
    issues = _issues()
    at = AppTest.from_file(PAGE, default_timeout=60)
    at.session_state["tickets_df"] = build_tickets_dataframe(issues, config)
    at.session_state["issues"] = issues
    at.run()
    [m for m in at.multiselect if m.key == "anos_filter_prio"][0].set_value(["High"]).run()
    detail = [d.value for d in at.dataframe if "Départ retenu" in d.value.columns][0]
    assert len(detail) == 2 and set(detail["Priorité"]) == {"High"}
    # Vraies dates (tri chronologique au clic sur l'en-tête), pas du texte « JJ/MM/AAAA ».
    assert pd.api.types.is_datetime64_any_dtype(detail["Départ retenu"])
    start, end = detail["Départ retenu"].dt.floor("min"), detail["Fin (terminée)"].dt.floor("min")
    assert ((end - start).dt.total_seconds() / 86400).round(2).tolist() == detail["Délai (j)"].tolist()


def test_default_measure_comes_from_config(monkeypatch, config):
    import services.metrics as metrics
    cfg = {**config, "anomaly_default_measure": "Depuis la priorité → terminée"}
    monkeypatch.setattr(metrics, "load_workflow_config", lambda *a, **k: cfg)
    issues = _issues()
    at = AppTest.from_file(PAGE, default_timeout=60)
    at.session_state["tickets_df"] = build_tickets_dataframe(issues, cfg)
    at.session_state["issues"] = issues
    at.run()
    assert [r for r in at.radio if r.key == "anos_fix_measure"][0].value == "Depuis la priorité → terminée"


def test_unknown_default_measure_is_reported():
    from services.config_checks import ANOMALY_MEASURES, check_workflow_config
    findings = check_workflow_config({"anomaly_default_measure": "Depuis la priorite -> livraison"})
    assert [f.cle for f in findings] == ["anomaly_default_measure"]
    assert not check_workflow_config({"anomaly_default_measure": ANOMALY_MEASURES[3]})


def test_dates_sort_chronologically_and_export_as_text():
    from ui.date_columns import date_column_config, dates_as_text
    df = pd.DataFrame({"Fin": pd.to_datetime(["2025-12-01 09:54", "2025-10-02 11:54"]), "Délai (j)": [1.0, 2.0]})
    assert df.sort_values("Fin")["Fin"].dt.month.tolist() == [10, 12]        # chronologique, pas alphabétique
    assert list(date_column_config(df)) == ["Fin"]
    assert dates_as_text(df)["Fin"].tolist() == ["01/12/2025 09:54", "02/10/2025 11:54"]


def test_period_labels():
    from ui.date_columns import dates_as_text, period_label
    ts = pd.Timestamp("2026-02-01")
    assert [period_label(ts, g) for g in ("Mois", "Trimestre", "Année", "Semaine")] == \
        ["02/2026", "T1 2026", "2026", "Sem. du 01/02/2026"]
    df = pd.DataFrame({"Période": pd.to_datetime(["2026-02-01", "2026-10-01"]), "Nb anomalies": [12, 1]})
    assert dates_as_text(df, period="Mois")["Période"].tolist() == ["02/2026", "10/2026"]


def test_group_by_jira_resolution(monkeypatch, config):
    import services.metrics as metrics
    monkeypatch.setattr(metrics, "load_workflow_config", lambda *a, **k: config)
    issues = _issues()
    at = AppTest.from_file(PAGE, default_timeout=60)
    at.session_state["tickets_df"] = build_tickets_dataframe(issues, config)
    at.session_state["issues"] = issues
    at.run()
    radio = at.radio(key="anos_fix_group")
    assert radio.value == "Fermeture" and radio.options == ["Fermeture", "Résolution Jira"]
    radio.set_value("Résolution Jira").run()
    assert not at.exception, [e.message for e in at.exception]
    detail = [d.value for d in at.dataframe if "Départ retenu" in d.value.columns][0]
    assert "Résolution Jira" in detail.columns and "Fin (terminée)" in detail.columns
    assert any(m.label == "Délai moyen" for m in at.metric)                # chiffres globaux inchangés
