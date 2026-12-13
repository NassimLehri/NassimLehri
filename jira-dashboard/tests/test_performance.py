"""Performance sans changement de résultat : onglets calculés seulement s'ils sont ouverts, workflow.yaml
relu seulement s'il a changé, empreinte légère des tableaux pour le cache."""

from pathlib import Path

import pandas as pd
from streamlit.testing.v1 import AppTest

from services.df_fingerprint import fingerprint
from tests.test_pages_smoke import _issues

ROOT = Path(__file__).resolve().parents[1]


def _run(page, config, monkeypatch, state):
    import services.metrics as metrics
    from services.metrics import build_tickets_dataframe
    monkeypatch.setattr(metrics, "load_workflow_config", lambda *a, **k: config)
    issues = _issues()
    at = AppTest.from_file(str(ROOT / "vues" / page), default_timeout=120)
    at.session_state["tickets_df"] = build_tickets_dataframe(issues, config)
    at.session_state["issues"] = issues
    for k, v in state.items():
        at.session_state[k] = v
    at.run()
    assert not at.exception, [e.message for e in at.exception]
    return {s.value for s in at.subheader}


def test_flux_computes_only_the_open_tab(config, monkeypatch):
    first = _run("03_Flux.py", config, monkeypatch, {})
    assert any("Value Stream Map" in s for s in first) and not any("Aging WIP" in s for s in first)
    assert not any(s.startswith("⚡ Efficacité de flux") for s in first)
    diag = _run("03_Flux.py", config, monkeypatch, {"flux_famille": "🩺 Diagnostic", "flux_diagnostic": "🧩 Phases du flux"})
    assert any("Phases" in s for s in diag) and not any("Efficacité de flux" in s for s in diag)


def test_tests_xray_computes_only_the_open_tab(config, monkeypatch):
    detail = _run("06_Tests_Xray.py", config, monkeypatch, {})
    assert "Analyse détaillée des anomalies" in detail
    liees = _run("06_Tests_Xray.py", config, monkeypatch, {"xray_onglet": "🔗 Anomalies liées"})
    assert "Analyse détaillée des anomalies" not in liees


def test_workflow_config_reloaded_only_when_content_changes(tmp_path, monkeypatch):
    import services.workflow_config as wc
    f = tmp_path / "workflow.yaml"
    f.write_text("hidden_pages: []\n", encoding="utf-8")
    monkeypatch.setattr(wc, "CONFIG_PATH", f)
    a = wc.load_workflow_config()
    a["hidden_pages"].append("modifié par l'appelant")                    # copie : le cache n'est pas touché
    assert wc.load_workflow_config() == {"hidden_pages": []}
    f.write_text("hidden_pages: [DORA]\n", encoding="utf-8")                # modification prise en compte
    assert wc.load_workflow_config() == {"hidden_pages": ["DORA"]}


def test_fingerprint_changes_with_any_value():
    df = pd.DataFrame({"Ticket": ["A-1", "A-2"], "Cycle Time (j)": [1.0, 2.0], "_transitions": [[{"x": 1}], []]})
    other = df.copy()
    other.loc[1, "Cycle Time (j)"] = 2.5
    assert fingerprint(df) == fingerprint(df.copy()) and fingerprint(df) != fingerprint(other)
    assert fingerprint(df) != fingerprint(df.iloc[:1])
