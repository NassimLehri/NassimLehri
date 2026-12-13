"""Test de fumée : chaque page s'exécute sans exception sur un petit jeu de tickets
(protège les découpages de fichiers : un nom oublié lors d'un déplacement de code
casse une page sans casser les tests de calcul)."""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from services.metrics import build_tickets_dataframe
from tests.conftest import make_issue

H = 24
PAGES = sorted((Path(__file__).resolve().parent.parent / "vues").glob("*.py"))


def _issues():
    out = []
    for i in range(6):
        out.append(make_issue(f"LIMU-{i + 1}", "Story",
                              [(H, "Go pour Dev"), (2 * H, "En cours de dev"), (5 * H, "Livré (LIMU)"),
                               (6 * H, "En test"), (8 * H, "Approuvé")]))
        out.append(make_issue(f"LIMU-{i + 11}", "Anomalie",
                              [(H, "Go pour Dev"), (3 * H, "En cours de dev"), (9 * H, "Approuvé")],
                              extra_fields={"priority": {"name": ["Highest", "High", "Low"][i % 3]},
                                            "customfield_20001": [{"value": "Production"}]}))
        out.append(make_issue(f"LIMU-{i + 21}", "Task", [(H, "In Progress"), (2 * H, "In Review")]))
    return out


@pytest.mark.parametrize("page", PAGES, ids=lambda p: p.stem)
def test_page_runs(page, config, monkeypatch):
    import services.metrics as metrics
    monkeypatch.setattr(metrics, "load_workflow_config", lambda *a, **k: config)
    monkeypatch.delenv("JIRA_TOKEN", raising=False)
    issues = _issues()
    at = AppTest.from_file(str(page), default_timeout=120)
    at.session_state["tickets_df"] = build_tickets_dataframe(issues, config)
    at.session_state["issues"] = issues
    at.run()
    assert not at.exception, [e.message for e in at.exception]
    # Une erreur de syntaxe n'est pas une « exception » pour AppTest : exiger que la page ait affiché son titre.
    assert at.title, f"{page.name} n'a rien affiché (erreur de syntaxe ?)"
