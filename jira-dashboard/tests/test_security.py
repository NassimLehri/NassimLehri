"""Réglages de sécurité qui ne doivent pas régresser."""

import re
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def test_app_listens_on_this_computer_only():
    config = tomllib.loads((ROOT / ".streamlit" / "config.toml").read_text(encoding="utf-8"))
    assert config["server"]["address"] == "localhost"
    assert config["browser"]["gatherUsageStats"] is False


def test_dependencies_are_pinned():
    lines = [l.split("#")[0].strip() for l in (ROOT / "requirements.txt").read_text(encoding="utf-8").splitlines()]
    deps = [l for l in lines if l]
    assert deps and all(re.fullmatch(r"[A-Za-z0-9_.\-]+==[0-9][\w.]*", d) for d in deps), deps


def test_secrets_are_not_versioned():
    ignored = (ROOT / ".gitignore").read_text(encoding="utf-8").splitlines()
    assert ".env" in ignored and "cache/" in ignored


def test_template_values_are_refused_with_a_clear_message(monkeypatch):
    import pytest
    from services.jira_config import JiraConfig, JiraConfigError
    from dotenv import dotenv_values
    template = dotenv_values(ROOT / ".env.example")
    for key in ("JIRA_URL", "JIRA_PROJECT", "JIRA_TOKEN", "JIRA_EMAIL", "JIRA_JQL"):
        monkeypatch.delenv(key, raising=False)
        if template.get(key):
            monkeypatch.setenv(key, template[key])
    with pytest.raises(JiraConfigError, match="valeurs d'EXEMPLE"):
        JiraConfig.from_env()
    monkeypatch.setenv("JIRA_URL", "https://jira.monentreprise.fr")
    monkeypatch.setenv("JIRA_TOKEN", "vrai-token")
    assert JiraConfig.from_env().email is None          # JIRA_EMAIL vide dans le modèle : pas de mode Cloud


def test_env_example_does_not_force_cloud_mode():
    from dotenv import dotenv_values
    assert not dotenv_values(ROOT / ".env.example").get("JIRA_EMAIL")


def test_launch_scripts_back_up_and_restore_env():
    bat = (ROOT / "run.bat").read_text(encoding="ascii")
    sh = (ROOT / "run.sh").read_text(encoding="utf-8")
    assert "%USERPROFILE%\\.jira-analytics" in bat and 'copy /y .env "%ENV_BACKUP%"' in bat
    assert '$HOME/.jira-analytics' in sh and 'chmod 600 "$ENV_BACKUP"' in sh
