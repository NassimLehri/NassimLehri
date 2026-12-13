"""Table unique des statuts (clé `statuts` de workflow.yaml) : anciennes listes déduites, enregistrement."""

import shutil
from pathlib import Path

import yaml

from services import status_table as tbl
from services.config_writer import save_config_updates

REAL = Path(__file__).resolve().parents[1] / "config" / "workflow.yaml"

TABLE = {
    "Open": {"nature": "amont", "rôle": "open", "parcours": "oui"},
    "En cours de dev": {"nature": "travail", "role": "en_cours_de_dev", "colonne": "Dev", "parcours": True,
                        "début_dev": ["Story", "LIVE:Story"]},
    "Livré": {"Nature": "Attente", "rôle": "livre", "fin_dev": ["Story"], "anomalie_prête": ["LIMU"]},
    "Approuvé": {"nature": "fin", "rôle": ["approuve", "ferme"], "fin_test": ["Story"]},
    "Fermé": {"nature": "fin", "rôle": "ferme", "clôture_finale": "oui", "deploiement": "oui"},
    "Annulé": {"nature": "Annulé"},
    "Pause": {"nature": "suspendu"},
    "Code Review": {"nature": "travail", "colonne": "Dev"},
    "Vide": None,
}


def test_derive_all_legacy_keys():
    d = tbl.derive(TABLE)
    assert d["backlog_statuses"] == ["Open"]
    assert d["active_statuses"] == ["En cours de dev", "Code Review"]
    assert d["closing_statuses"] == ["Approuvé", "Fermé"]
    assert d["cancelled_statuses"] == ["Annulé"] and d["suspended_statuses"] == ["Pause"]
    assert d["workflow_order"] == ["Open", "En cours de dev"]
    assert d["final_closing_statuses"] == ["Fermé"] and d["deployment_statuses"] == ["Fermé"]
    assert d["dev_start_status"] == {"Story": ["En cours de dev"], "LIVE:Story": ["En cours de dev"]}
    assert d["dev_end_status"] == {"Story": ["Livré"]} and d["test_end_status"] == {"Story": ["Approuvé"]}
    assert d["anomaly_ready_status"] == {"LIMU": ["Livré"]}
    assert d["board_columns"] == {"Dev": ["En cours de dev", "Code Review"]}
    assert d["status_aliases"]["ferme"] == ["Approuvé", "Fermé"]
    assert d["status_mapping"] == {"open": "Open", "en_cours_de_dev": "En cours de dev", "livre": "Livré",
                                   "approuve": "Approuvé", "ferme": "Approuvé"}


def test_explicit_legacy_key_wins_and_is_reported():
    cfg = tbl.expand({"statuts": TABLE, "backlog_statuses": ["Open", "TO DO"]})
    assert cfg["backlog_statuses"] == ["Open", "TO DO"]
    assert cfg["active_statuses"] == ["En cours de dev", "Code Review"]
    assert any("backlog_statuses" in w for w in tbl.table_warnings(cfg))
    assert not any("active_statuses" in w for w in tbl.table_warnings(cfg))


def test_errors_and_unknown_fields():
    assert tbl.table_errors(["Open"])
    assert tbl.table_errors({"Open": {"nature": "bientôt"}})
    assert tbl.table_errors({"Open": "amont"})
    assert not tbl.table_errors(TABLE)
    assert any("couleur" in w for w in tbl.table_warnings({"statuts": {"Open": {"couleur": "vert"}}}))


def test_translate_updates_edit_the_table():
    raw = {"statuts": TABLE, "delay_days": "ouvrés"}
    derived = tbl.derive(TABLE)
    out = tbl.translate_updates(raw, {
        "active_statuses": ["En cours de dev"],                                    # Code Review -> attente
        "backlog_statuses": ["Open", "TO DO"],                                     # nouveau statut
        "deployment_statuses": [],                                                 # drapeau retiré
        "dev_start_status": {"Story": ["En cours de dev"], "Task": ["Code Review"]},
        "board_columns": {"Revue": ["Code Review"]},
        "status_aliases": derived["status_aliases"],                               # inchangé : ignoré
        "delay_days": "calendaires",
    })
    assert out["delay_days"] == "calendaires" and "status_aliases" not in out
    t = out["statuts"]
    assert t["Code Review"] == {"nature": "attente", "colonne": "Revue", "début_dev": ["Task"]}
    assert t["TO DO"] == {"nature": "amont"}
    assert "deploiement" not in t["Fermé"] and t["Fermé"]["clôture_finale"] == "oui"
    assert t["En cours de dev"]["début_dev"] == ["Story"] and "colonne" not in t["En cours de dev"]
    d = tbl.derive(t)
    assert d["active_statuses"] == ["En cours de dev"] and "deployment_statuses" not in d
    assert d["backlog_statuses"] == ["Open", "TO DO"]


def test_unchanged_derived_values_write_nothing():
    raw = {"statuts": TABLE}
    full = tbl.expand(dict(raw))
    assert tbl.translate_updates(raw, {k: v for k, v in full.items() if k != "statuts"}) == {}


def test_mapping_change_written_explicitly():
    out = tbl.translate_updates({"statuts": TABLE}, {"status_mapping": {"ferme": "Fermé"}})
    assert out == {"status_mapping": {"ferme": "Fermé"}}


def test_conversion_round_trip():
    legacy = {
        "workflow_order": ["OPEN", "EN COURS DE DEV"],
        "backlog_statuses": ["Open"], "active_statuses": ["En cours de dev"], "closing_statuses": ["Fermé"],
        "status_mapping": {"ferme": "Fermé"}, "status_aliases": {"ferme": ["Done"]},
        "board_columns": {"Dev": ["EN COURS de dev"]}, "dev_start_status": {"Story": ["En cours de dev"]},
    }
    table, used = tbl.table_from_config(legacy)
    assert list(table)[:2] == ["Open", "En cours de dev"]            # variantes de casse rattachées
    assert "status_mapping" in used and "workflow_order" in used
    d = tbl.derive(table)
    assert d["status_aliases"]["ferme"] == ["Fermé", "Done"]
    assert d["board_columns"] == {"Dev": ["En cours de dev"]}


def test_real_file_saves_through_table(tmp_path, monkeypatch):
    import services.workflow_config as wc
    cfg_file = tmp_path / "workflow.yaml"
    shutil.copy(REAL, cfg_file)
    monkeypatch.setattr(wc, "CONFIG_PATH", cfg_file)
    before = cfg_file.read_text(encoding="utf-8")
    cfg = wc.load_workflow_config()
    wc.save_workflow_config(cfg)                       # configuration complète, inchangée : rien n'est écrit
    assert cfg_file.read_text(encoding="utf-8") == before
    assert save_config_updates({"active_statuses": cfg["active_statuses"] + ["Correction PO"]}, cfg_file)
    after = cfg_file.read_text(encoding="utf-8")
    raw = yaml.safe_load(after)
    assert "active_statuses" not in raw and raw["statuts"]["Correction PO"] == {"nature": "travail"}
    wc._parsed_cache.clear()
    assert "Correction PO" in wc.load_workflow_config()["active_statuses"]


def test_assistant_rows_round_trip_and_edit():
    import pandas as pd
    from ui.config_assistant import status_rows, table_from_rows
    rows = status_rows(TABLE, {"Open": 3, "Nouveau": 2})
    assert list(rows["Statut"])[0] == "Nouveau" and pd.isna(rows.iloc[0]["Nature"])
    assert rows.set_index("Statut").loc["Annulé", "Nature"] == "annulé"
    assert table_from_rows(TABLE, rows) == {k: (v or {}) for k, v in TABLE.items()}   # rien modifié : identique
    rows.loc[rows["Statut"] == "Nouveau", "Nature"] = "travail"
    rows.loc[rows["Statut"] == "Code Review", ["Nature", "Colonne de board"]] = ["attente", ""]
    rows.loc[rows["Statut"] == "Livré", "Chemin principal"] = True
    new = table_from_rows(TABLE, rows)
    assert new["Nouveau"] == {"nature": "travail"}
    assert new["Code Review"] == {"nature": "attente"}
    assert new["Livré"]["parcours"] == "oui" and new["Livré"]["fin_dev"] == ["Story"]   # autres champs gardés
    d = tbl.derive(new)
    assert "Nouveau" in d["active_statuses"] and "Code Review" not in d["active_statuses"]
    assert d["workflow_order"] == ["Open", "En cours de dev", "Livré"]


def test_assistant_editor_proposes_table_change(tmp_path, monkeypatch):
    import pandas as pd
    import services.workflow_config as wc
    from streamlit.testing.v1 import AppTest
    cfg_file = tmp_path / "workflow.yaml"
    shutil.copy(REAL, cfg_file)
    monkeypatch.setattr(wc, "CONFIG_PATH", cfg_file)

    def app():
        import streamlit as st
        from services.metrics import load_workflow_config
        from ui.config_assistant import render_config_assistant
        render_config_assistant(load_workflow_config(), st.session_state.get("df"))

    at = AppTest.from_function(app, default_timeout=60)
    at.session_state["df"] = pd.DataFrame({"Statut": ["En test", "Recette MOA"], "Projet": ["LIMU", "LIVE"],
                                           "_transitions": [[], []]})
    at.run()
    assert not at.exception, [e.message for e in at.exception]
    assert any("sans nature" in c.value for c in at.caption)                  # Recette MOA non classé


def test_date_cache_follows_timezone():
    from services.jira_fields import parse_jira_date, set_local_timezone
    set_local_timezone(None)
    utc = parse_jira_date("2026-07-01T10:00:00.000+0000")
    set_local_timezone("Europe/Paris")
    assert parse_jira_date("2026-07-01T10:00:00.000+0000") == utc + __import__("pandas").Timedelta(hours=2)
    set_local_timezone(None)
    assert parse_jira_date("2026-07-01T10:00:00.000+0000") == utc
    assert parse_jira_date(None) is None and parse_jira_date("") is None
