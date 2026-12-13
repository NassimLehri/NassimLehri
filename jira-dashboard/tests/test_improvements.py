"""Vérification sur échantillon, complétude, chiffres figés, compteur de pages, guide des indicateurs."""

from datetime import datetime
from pathlib import Path

import pandas as pd
from streamlit.testing.v1 import AppTest

from services import completeness, indicator_guide, kpi_snapshots, usage, verification
from services.metrics import build_tickets_dataframe
from tests.test_pages_smoke import _issues

ROOT = Path(__file__).resolve().parent.parent


def _df(config):
    return build_tickets_dataframe(_issues(), config)


# --- Vérification sur échantillon -----------------------------------------------------------
def test_sample_is_reproducible_and_filtered(config):
    df = _df(config)
    a = verification.sample_tickets(df, 5, seed=1)
    assert list(a["Ticket"]) == list(verification.sample_tickets(df, 5, seed=1)["Ticket"])
    assert a["Date fermeture"].notna().all()
    stories = verification.sample_tickets(df, 50, seed=0, types=["Story"])
    assert set(stories["Type"]) == {"Story"} and len(stories) == 6


def test_verification_table_and_history(config):
    df = _df(config)
    sample = verification.sample_tickets(df, 3, seed=0, types=["Story"])
    table = verification.verification_table(sample, "https://jira.example/")
    assert table["Lien Jira"].iloc[0] == f"https://jira.example/browse/{table['Ticket'].iloc[0]}"
    assert table["Date début dev retenue"].notna().all() and table["Cycle Time (j)"].notna().all()
    history = verification.status_history(sample.iloc[0])
    assert list(history["Vers"]) == ["Go pour Dev", "En cours de dev", "Livré (LIMU)", "En test", "Approuvé"]


# --- Complétude --------------------------------------------------------------------------------
def test_completeness_counts_only_relevant_types():
    df = pd.DataFrame({
        "Ticket": ["A-1", "A-2", "A-3", "A-4"], "Projet": ["A"] * 4,
        "Type": ["Story", "Story", "Anomalie", "Anomalie"],
        "Type Groupe": ["feature", "feature", "anomaly", "anomaly"],
        "Story Points": [3.0, None, None, None],
        "Environnement": [None, None, "Production", "Non renseigné"],
        "Priorité": ["High", "High", "High", ""],
        "Est sous-tâche": [False] * 4,
    })
    table = completeness.completeness_table(df).set_index("Champ")
    assert table.loc["Story Points", "Tickets concernés"] == 2 and table.loc["Story Points", "% renseigné"] == 50.0
    assert table.loc["Environnement", "Tickets concernés"] == 2 and table.loc["Environnement", "Renseignés"] == 1
    assert table.loc["Priorité", "Renseignés"] == 3
    assert list(completeness.missing_tickets(df, "Environnement")["Ticket"]) == ["A-4"]


# --- Chiffres figés ------------------------------------------------------------------------------
def test_snapshot_save_and_compare(tmp_path):
    path = tmp_path / "snap.json"
    report = {"anomalies": {"creees": 4, "corrigees": 2, "backlog_fin": 7,
                            "delais": {"mediane": 3.5, "p85": 8.0, "moyenne": 4.0},
                            "par_priorite": pd.DataFrame({"Priorité": ["High"], "Nb anomalies": [2], "Médiane (j)": [3.5]})},
              "ouvertes_en_depassement": pd.DataFrame({"Ticket": ["A-9"]}),
              "sprints": [{"Sprint": "S1", "SP terminés": 20, "Tickets terminés": 5, "Jours-dev": 40, "Célérité (pts/j-dev)": 0.5}]}
    flat = kpi_snapshots.flatten_monthly_report(report)
    assert flat["Anomalies créées"] == 4 and flat["Délai de correction High - Médiane (j)"] == 3.5
    assert flat["S1 - Célérité (pts/j-dev)"] == 0.5 and flat["Anomalies ouvertes en dépassement d'objectif"] == 1
    kpi_snapshots.save_snapshot(pd.Timestamp("2026-10-01"), flat, {"a": 1}, "v131", "Comité", path=path,
                                now=datetime(2026, 11, 5, 10, 0))
    kpi_snapshots.save_snapshot(pd.Timestamp("2026-10-01"), flat, {"a": 2}, "v131", path=path)
    snaps = kpi_snapshots.load_snapshots(path)
    assert len(snaps) == 2 and snaps[0]["fige_le"] == "2026-11-05 10:00"            # jamais écrasé
    assert snaps[0]["empreinte_config"] != snaps[1]["empreinte_config"]
    table = kpi_snapshots.compare(flat, {**flat, "Anomalies corrigées": 3.0})
    assert table.iloc[0]["Indicateur"] == "Anomalies corrigées" and table.iloc[0]["Écart"] == 1.0
    assert (table["A changé"] == "oui").sum() == 1


# --- Compteur de pages -----------------------------------------------------------------------------
def test_usage_counter(tmp_path):
    path = tmp_path / "usage.json"
    for page in ("Accueil", "Flux", "Accueil"):
        usage.record_page_view(page, path, now=datetime(2026, 11, 1, 9, 0))
    table = usage.usage_table(path)
    assert list(table["Page"]) == ["Accueil", "Flux"] and list(table["Vues"]) == [2, 1]
    assert usage.counting_since(path) == "2026-11-01 09:00"
    usage.reset_usage(path)
    assert usage.usage_table(path).empty


def test_app_counts_page_views_in_user_data_dir(monkeypatch, config):
    import services.metrics as metrics
    monkeypatch.setattr(metrics, "load_workflow_config", lambda *a, **k: config)
    at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=60).run()
    at.run()                                       # un second affichage de la même page ne compte pas
    assert not at.exception
    assert usage.usage_table()["Vues"].tolist() == [1]
    assert not (ROOT / "config" / usage.USAGE_FILE).exists()


# --- Guide des indicateurs -------------------------------------------------------------------------
def test_guide_is_complete_and_exportable():
    sections = indicator_guide.full_guide()
    assert sections[-1]["section"].startswith("Indicateurs DORA")
    for section in sections:
        for item in section["items"]:
            assert all(item[k].strip() for k in ("nom", "definition", "calcul", "limites", "lecture")), item["nom"]
    md = indicator_guide.guide_markdown("Test")
    assert md.startswith("# Test : guide des indicateurs") and "### Cycle Time (j)" in md


# --- Écrans ----------------------------------------------------------------------------------------
def test_administration_sections_with_data(monkeypatch, config):
    import services.metrics as metrics
    monkeypatch.setattr(metrics, "load_workflow_config", lambda *a, **k: config)
    at = AppTest.from_file(str(ROOT / "vues" / "10_Administration.py"), default_timeout=60)
    at.session_state["tickets_df"] = _df(config)
    at.session_state["issues"] = _issues()
    at.run()
    assert not at.exception, [e.message for e in at.exception]
    headers = [h.value for h in at.subheader]
    assert {"🔎 Vérifier les calculs sur quelques tickets", "🧾 Complétude des données", "📈 Pages consultées"} <= set(headers)
    [b for b in at.button if b.label == "🎲 Nouveau tirage"][0].click().run()
    assert not at.exception and at.session_state["verif_seed"] == 1


def test_home_page_follows_filters_and_has_no_duplicate_synthesis(monkeypatch, config):
    import services.metrics as metrics
    from services.jira_config import JiraConfig
    monkeypatch.setattr(metrics, "load_workflow_config", lambda *a, **k: config)
    monkeypatch.setattr(JiraConfig, "from_env", classmethod(
        lambda cls: JiraConfig(url="https://jira.example", project="LIMU", token="x")))
    at = AppTest.from_file(str(ROOT / "vues" / "00_Accueil.py"), default_timeout=60)
    at.session_state["tickets_df"] = _df(config)
    at.session_state["issues"] = _issues()
    at.session_state["saved_data_checked"] = True
    at.run()
    assert not at.exception, [e.message for e in at.exception]
    titles = [h.value for h in at.subheader]
    assert not any("Synthèse détaillée" in t for t in titles)              # doublon retiré (Dashboard, DORA, Sprint)
    assert any("Accès rapide" in c.value for c in at.caption)               # raccourcis en une ligne
    assert at.multiselect(key="global_type")                                # filtres de la barre latérale présents


def test_old_frozen_figures_visible_in_committee_page(monkeypatch, config):
    import pandas as pd
    import services.metrics as metrics
    monkeypatch.setattr(metrics, "load_workflow_config", lambda *a, **k: config)
    kpi_snapshots.save_snapshot(pd.Timestamp("2026-10-01"), {"Anomalies créées": 4.0}, config, "v150", "Comité du 05/11")
    at = AppTest.from_file(str(ROOT / "vues" / "17_Comite_mensuel.py"), default_timeout=60)
    at.session_state["tickets_df"] = _df(config)
    at.session_state["issues"] = _issues()
    at.run()
    assert not at.exception, [e.message for e in at.exception]
    shown = [d.value for d in at.dataframe if "Valeur figée" in d.value.columns][0]
    assert shown.set_index("Indicateur").loc["Anomalies créées", "Valeur figée"] == 4.0


def test_synthesis_pdf_on_dashboard_follows_filters(monkeypatch, config):
    import services.metrics as metrics
    monkeypatch.setattr(metrics, "load_workflow_config", lambda *a, **k: config)
    at = AppTest.from_file(str(ROOT / "vues" / "01_Dashboard.py"), default_timeout=60)
    at.session_state["tickets_df"] = _df(config)
    at.session_state["issues"] = _issues()
    at.run()
    assert not at.exception, [e.message for e in at.exception]
    from ui.synthese_pdf import _contents
    kpis, dora, _, _ = _contents(_df(config), config, _issues())
    assert "jours_livraison" in dora and "cycle_time_moyen" in kpis


def test_guide_page_search():
    at = AppTest.from_file(str(ROOT / "vues" / "16_Guide_Indicateurs.py"), default_timeout=60).run()
    assert not at.exception
    at.text_input(key="guide_query").set_value("célérité").run()
    assert [e.label for e in at.expander] == ["Célérité"]
