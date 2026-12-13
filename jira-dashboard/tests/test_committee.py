"""Parcours « Comité mensuel » : chiffres du mois, cas à expliquer, commentaires, PDF et page."""

from pathlib import Path

import pandas as pd
from streamlit.testing.v1 import AppTest

from services.committee import atypical_cases, compute_committee, flatten_committee, load_notes, save_notes
from services.export_report import build_committee_pdf

PAGE = str(Path(__file__).resolve().parents[1] / "vues" / "17_Comite_mensuel.py")
CONFIG = {"anomaly_urgent_priorities": ["High", "Highest"], "closing_statuses": ["Fermé"],
          "deployment_statuses": ["Fermé"], "anomaly_default_measure": "Depuis la priorité → livraison"}


def _df():
    rows = [  # (ticket, priorité, env, délai, livrée le, créée le)
        ("L-1", "High", "Recette", 2.0, "2026-10-03", "2026-09-28"),
        ("L-2", "High", "Recette", 3.0, "2026-10-08", "2026-10-01"),
        ("L-3", "Highest", "Recette", 4.0, "2026-10-15", "2026-10-02"),
        ("L-4", "High", "Production", 5.0, "2026-10-20", "2026-10-05"),
        ("L-5", "High", "Recette", 40.0, "2026-10-28", "2026-08-01"),   # cas isolé
        ("L-6", "Low", "Recette", 99.0, "2026-10-10", "2026-10-01"),    # hors périmètre (priorité)
        ("L-7", "High", "Recette", 6.0, "2026-09-12", "2026-09-01"),    # mois précédent
        ("L-8", "High", "Recette", None, None, "2026-10-25"),           # encore ouverte
    ]
    fin = [pd.Timestamp(r[4]) if r[4] else pd.NaT for r in rows]
    return pd.DataFrame({
        "Ticket": [r[0] for r in rows], "Projet": "LIVE", "Type": "Anomalie", "Type Groupe": "anomaly",
        "Priorité": [r[1] for r in rows], "Environnement": [r[2] for r in rows], "Résumé": [f"Résumé {r[0]}" for r in rows],
        "Statut": ["Fermé" if r[4] else "Correction" for r in rows],
        "Délai depuis la priorité → livraison (j)": [r[3] for r in rows], "Date livraison (anomalie)": fin,
        "Date terminé (anomalie)": fin, "Date fermeture": fin, "Date création": pd.to_datetime([r[5] for r in rows]),
        "Cycle Time (j)": [r[3] for r in rows],
    })


def test_committee_figures_for_the_month_and_scope():
    c = compute_committee(_df(), CONFIG, [], pd.Timestamp("2026-10-15"), "Depuis la priorité → livraison",
                          ["High", "Highest"], None)
    assert c["delais"]["nb"] == 5 and c["delais"]["mediane"] == 4.0        # L-1..L-5 (L-6 Low exclue)
    assert c["delais_precedent"]["nb"] == 1 and c["delais_precedent"]["mediane"] == 6.0
    assert list(c["atypiques"]["Ticket"]) == ["L-5"] and "cas isolé" in c["atypiques"]["Motif"][0]
    assert c["anomalies"]["creees"] == 4 and c["anomalies"]["corrigees"] == 5   # L-2,L-3,L-4,L-8 créées ; L-1..L-5
    recette = compute_committee(_df(), CONFIG, [], pd.Timestamp("2026-10-01"), None, ["High"], ["Recette"])
    assert recette["delais"]["nb"] == 3                                       # L-1, L-2, L-5
    assert flatten_committee(c)["Délai de correction - médiane (j)"] == 4.0


def test_atypical_falls_back_to_longest_when_few_values():
    rows = pd.DataFrame({"Ticket": ["A", "B"], "Délai (j)": [1.0, 9.0]})
    out = atypical_cases(rows, "Délai (j)")
    assert list(out["Ticket"]) == ["B", "A"] and "plus longues" in out["Motif"][0]


def test_notes_roundtrip_per_month(tmp_path):
    path = tmp_path / "n.json"
    save_notes(pd.Timestamp("2026-10-01"), {"faits_marquants": "Pic", "tickets": {"L-5": "Attente recette", "L-1": ""}}, path)
    assert load_notes(pd.Timestamp("2026-10-20"), path) == {"faits_marquants": "Pic", "actions": "",
                                                             "tickets": {"L-5": "Attente recette"}}
    assert load_notes(pd.Timestamp("2026-11-01"), path)["tickets"] == {}


def test_pdf_contains_comments():
    c = compute_committee(_df(), CONFIG, [], pd.Timestamp("2026-10-01"), None, ["High", "Highest"], None)
    pdf = build_committee_pdf("Test", c, {"faits_marquants": "Pic d'anomalies", "actions": "Revue hebdo",
                                          "tickets": {"L-5": "Attente recette"}})
    assert pdf.startswith(b"%PDF") and len(pdf) > 1000


def test_committee_page_runs_and_saves_notes(tmp_path, monkeypatch):
    import services.metrics as metrics
    monkeypatch.setenv("APP_DATA_DIR", str(tmp_path))
    monkeypatch.setattr(metrics, "load_workflow_config", lambda *a, **k: CONFIG)
    at = AppTest.from_file(PAGE, default_timeout=60)
    at.session_state["tickets_df"] = _df()
    at.session_state["issues"] = []
    at.run()
    assert not at.exception, [e.message for e in at.exception]
    at.selectbox(key="committee_month").set_value("10/2026").run()
    assert not at.exception
    assert any(m.label == "Délai médian" and m.value == "4.0 j" for m in at.metric)
    at.text_input(key="committee_ticket_2026-10_L-5").set_value("Attente recette").run()
    at.text_area(key="committee_facts_2026-10").set_value("Pic").run()
    assert load_notes(pd.Timestamp("2026-10-01")) == {"faits_marquants": "Pic", "actions": "",
                                                      "tickets": {"L-5": "Attente recette"}}
    at.button(key="committee_freeze").click().run()
    assert not at.exception and any("figés" in s.value for s in at.success)


def test_grouping_by_jira_resolution_matches_structure_view():
    # Cas réel (export du 24/11) : 5 anomalies RÉSOLUES en octobre, livrées de juillet à octobre.
    rows = [("LIVE-24431", 3.36, "2026-10-15", "2026-10-29"), ("LIVE-23851", 6.94, "2026-09-11", "2026-10-12"),
            ("LIVE-23565", 17.98, "2026-08-20", "2026-10-12"), ("LIVE-23491", 2.99, "2026-07-27", "2026-10-12"),
            ("LIVE-23435", 4.23, "2026-07-27", "2026-10-12")]
    df = pd.DataFrame({
        "Ticket": [r[0] for r in rows], "Projet": "LIVE", "Type": "Anomalie", "Type Groupe": "anomaly",
        "Priorité": "High", "Environnement": "Recette", "Résumé": "x", "Statut": "Fermée",
        "Délai depuis la priorité → livraison (j)": [r[1] for r in rows],
        "Date livraison (anomalie)": pd.to_datetime([r[2] for r in rows]),
        "_date_resolution": pd.to_datetime([r[3] for r in rows]),
        "Date terminé (anomalie)": pd.to_datetime([r[3] for r in rows]), "Date fermeture": pd.to_datetime([r[3] for r in rows]),
        "Date création": pd.to_datetime("2026-06-01"), "Cycle Time (j)": 1.0,
    })
    october = pd.Timestamp("2026-10-01")
    by_delivery = compute_committee(df, CONFIG, [], october, "Depuis la priorité → livraison", ["High"], None)
    by_resolution = compute_committee(df, CONFIG, [], october, "Depuis la priorité → livraison", ["High"], None,
                                      by_resolution=True)
    assert by_delivery["delais"]["nb"] == 1 and by_delivery["delais"]["moyenne"] == 3.36
    assert by_resolution["delais"]["nb"] == 5 and by_resolution["delais"]["moyenne"] == 7.1      # Excel : 7,10 j
    assert by_resolution["delais"]["mediane"] == 4.23


def test_frozen_history_keeps_last_committee_photo_per_month():
    from services.committee import frozen_history
    snaps = [{"mois": "2026-10", "commentaire": "Comité 10/2026", "chiffres": {"Anomalies créées": 4.0}},
             {"mois": "2026-10", "commentaire": "Comité 10/2026", "chiffres": {"Anomalies créées": 5.0}},
             {"mois": "2026-09", "commentaire": "autre", "chiffres": {"Anomalies créées": 1.0}}]
    f = frozen_history(snaps)
    assert len(f) == 1 and f.loc[0, "Anomalies créées"] == 5.0


def test_committee_cancelled_created_and_fixed_and_redelivered():
    """Règles du comité : créées annulées comprises (nombre, %), corrigées hors résolution d'annulation,
    créées ET corrigées dans le mois, corrigées créées avant, relivrées après le mois."""
    df = _df()
    df["Résolution"] = None
    df.loc[df["Ticket"] == "L-2", "Résolution"] = "Canceled"          # créée et « livrée » en octobre, annulée
    df.loc[df["Ticket"] == "L-8", "Statut"] = "Annulé"                # créée en octobre, annulée
    df["_transitions"] = [[] for _ in range(len(df))]
    df.loc[df["Ticket"] == "L-3", "_transitions"] = pd.Series(
        [[{"timestamp": pd.Timestamp("2026-10-15"), "to_status": "Livraison"},
          {"timestamp": pd.Timestamp("2026-11-03"), "to_status": "Livraison"}]],
        index=df.index[df["Ticket"] == "L-3"])
    cfg = {**CONFIG, "cancelled_statuses": ["Annulé"], "cancelled_resolutions": ["Canceled", "Abandoned"],
           "anomaly_delivery_status": {"LIVE": ["Livraison"]}}
    c = compute_committee(df, cfg, [], pd.Timestamp("2026-10-15"), None, ["High", "Highest"], None)
    a = c["anomalies"]
    assert a["creees"] == 4 and a["annulees"] == 2 and a["pct_annulees"] == 50.0       # L-2, L-8
    assert a["corrigees"] == 4                                                          # L-1, L-3, L-4, L-5
    assert a["creees_et_corrigees"] == 2 and a["corrigees_creees_avant"] == 2          # L-3, L-4 / L-1, L-5
    assert list(c["relivrees_apres"]["Ticket"]) == ["L-3"]
    assert build_committee_pdf("Appli", c, {"faits_marquants": "", "actions": "", "tickets": {}})[:4] == b"%PDF"


def test_committee_powerpoint_has_one_slide_per_section():
    import io
    from pptx import Presentation
    from services.committee import committee_history
    from services.export_pptx import build_committee_pptx
    month = pd.Timestamp("2026-10-01")
    c = compute_committee(_df(), CONFIG, [], month, None, ["High", "Highest"], None)
    hist = committee_history(_df(), CONFIG, [], month, 3, None, ["High", "Highest"], None)
    data = build_committee_pptx("Appli", c, {"faits_marquants": "Pic", "actions": "Revue hebdo",
                                             "tickets": {"L-5": "Attente fournisseur"}}, hist)
    prs = Presentation(io.BytesIO(data))
    titles = []
    for slide in prs.slides:
        texts = [sh.text_frame.text for sh in slide.shapes if sh.has_text_frame and sh.text_frame.text.strip()]
        titles.append(texts[0] if texts else "")
    assert titles[0] == "Appli" and "Anomalies" in titles and "Historique sur 12 mois" in titles
    assert titles[-1] == "Actions et décisions"
    charts = sum(1 for slide in prs.slides for sh in slide.shapes if sh.has_chart)
    assert charts >= 3
    tables = [sh.table for slide in prs.slides for sh in slide.shapes if sh.has_table]
    assert any(t.cell(1, 3).text == "Attente fournisseur" for t in tables if len(t.columns) == 4)
