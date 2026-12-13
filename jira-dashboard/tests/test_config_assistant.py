"""Assistant de configuration : réécriture minimale de workflow.yaml, jours fériés, parcours dans l'appli."""

import difflib
import shutil
from datetime import date
from pathlib import Path

import pytest
import yaml
from streamlit.testing.v1 import AppTest

from services.config_writer import apply_updates, save_config_updates
from services.holidays import easter, french_holidays

REAL = Path(__file__).resolve().parents[1] / "config" / "workflow.yaml"


def _changed_lines(a: str, b: str):
    return [l for l in difflib.unified_diff(a.split("\n"), b.split("\n"), lineterm="", n=0)
            if l[:1] in "+-" and not l.startswith(("+++", "---"))]


@pytest.mark.skipif(not REAL.exists(), reason="pas de config/workflow.yaml")
def test_rewriting_any_key_unchanged_leaves_file_identical():
    text = REAL.read_text(encoding="utf-8")
    for key, value in yaml.safe_load(text).items():
        assert apply_updates(text, {key: value}) == text, key


@pytest.mark.skipif(not REAL.exists(), reason="pas de config/workflow.yaml")
def test_changes_touch_only_the_lines_concerned(tmp_path, monkeypatch):
    """Clé déduite de la table « statuts » (anomaly_ready_status) : seule la ligne du statut ajouté change."""
    import services.workflow_config as wc
    cfg_file = tmp_path / "workflow.yaml"
    shutil.copy(REAL, cfg_file)
    monkeypatch.setattr(wc, "CONFIG_PATH", cfg_file)
    text = cfg_file.read_text(encoding="utf-8")
    cfg = wc.load_workflow_config()
    save_config_updates({
        "anomaly_urgent_priorities": ["Highest"],
        "anomaly_ready_status": {**cfg["anomaly_ready_status"], "LIMU": ["Go pour Dev", "Prêt"]},
        "non_working_days": cfg["non_working_days"] + [date(2028, 1, 1)],
    }, cfg_file)
    new = cfg_file.read_text(encoding="utf-8")
    assert sorted(_changed_lines(text, new)) == sorted(["-  - High", "+  Prêt: {anomalie_prête: [LIMU]}",
                                                        "+  - 2028-01-01"])
    assert sum(l.strip().startswith("#") for l in new.split("\n")) == sum(l.strip().startswith("#") for l in text.split("\n"))
    wc._parsed_cache.clear()
    assert wc.load_workflow_config()["anomaly_ready_status"]["LIMU"] == ["Go pour Dev", "Prêt"]


def test_save_validates_backs_up_and_never_writes_invalid(tmp_path, monkeypatch):
    import services.workflow_config as wc
    cfg_file = tmp_path / "workflow.yaml"
    cfg_file.write_text("# entête\ndelay_days: calendaires   # commentaire\nhidden_pages: []\n", encoding="utf-8")
    monkeypatch.setattr(wc, "CONFIG_PATH", cfg_file)
    backup = save_config_updates({"delay_days": "ouvrés"}, cfg_file)
    assert cfg_file.read_text(encoding="utf-8") == "# entête\ndelay_days: ouvrés  # commentaire\nhidden_pages: []\n"
    assert backup.exists() and "calendaires" in backup.read_text(encoding="utf-8")
    with pytest.raises(Exception):
        save_config_updates({"delay_days": "parfois"}, cfg_file)            # refusé : rien n'est écrit
    assert "ouvrés" in cfg_file.read_text(encoding="utf-8")


def test_save_workflow_config_keeps_comments(tmp_path, monkeypatch):
    import services.workflow_config as wc
    cfg_file = tmp_path / "workflow.yaml"
    shutil.copy(REAL, cfg_file) if REAL.exists() else cfg_file.write_text("# c\nsprint_field: x\n", encoding="utf-8")
    monkeypatch.setattr(wc, "CONFIG_PATH", cfg_file)
    before = cfg_file.read_text(encoding="utf-8")
    cfg = yaml.safe_load(before)
    cfg["sprint_field"] = "customfield_99999"
    wc.save_workflow_config(cfg)                    # utilisé par « Configuration des statuts métier »
    after = cfg_file.read_text(encoding="utf-8")
    assert _changed_lines(before, after) == [f"-sprint_field: {yaml.safe_load(before)['sprint_field']}",
                                             "+sprint_field: customfield_99999"]


def test_french_holidays():
    assert easter(2027) == date(2027, 3, 28)
    days = dict(french_holidays(2027))
    assert len(days) == 11 and days[date(2027, 3, 29)] == "Lundi de Pâques"
    assert days[date(2027, 5, 6)] == "Ascension" and days[date(2027, 5, 17)] == "Lundi de Pentecôte"


def _assistant():
    import pandas as pd
    from services.metrics import load_workflow_config
    from ui.config_assistant import render_config_assistant
    df = pd.DataFrame({"Projet": ["LIVE", "LIVE"], "Priorité": ["High", "Highest"], "Statut": ["Livraison", "Fermée"],
                       "_transitions": [[{"from_status": "Validée pour correction", "to_status": "Livraison"}], []]})
    render_config_assistant(load_workflow_config(), df)


def test_assistant_prepares_previews_and_saves(tmp_path, monkeypatch):
    import services.workflow_config as wc
    cfg_file = tmp_path / "workflow.yaml"
    cfg_file.write_text("# Jours fériés\ndelay_days: calendaires\nnon_working_days:\n  - 2020-01-01\n"
                        "anomaly_urgent_priorities:\n  - High\n  - Highest\nhidden_pages: []\n", encoding="utf-8")
    monkeypatch.setattr(wc, "CONFIG_PATH", cfg_file)
    at = AppTest.from_function(_assistant).run()
    assert not at.exception, [e.message for e in at.exception]
    year = date.today().year
    at.button(key=f"assistant_holidays_{year}").click().run()           # propose les jours fériés de l'année
    assert not at.exception and any("non_working_days" in str(d.value) for d in at.dataframe)
    assert "2020" in cfg_file.read_text(encoding="utf-8") and str(year) not in cfg_file.read_text(encoding="utf-8")
    at.button(key="assistant_save").click().run()
    assert not at.exception, [e.message for e in at.exception]
    text = cfg_file.read_text(encoding="utf-8")
    assert f"  - {year}-01-01" in text and text.startswith("# Jours fériés\n")
    assert len([d for d in yaml.safe_load(text)["non_working_days"] if d.year == year]) == 11
