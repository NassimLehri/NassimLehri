"""
services/ticket_scope.py
========================
Liste de tickets choisie depuis l'Accueil (v190) : projets OU requête JQL, enregistrée dans
ticket_scope.json (dossier des données, voir services/paths.py). Quand ce fichier existe, il remplace
JIRA_PROJECT / JIRA_JQL du .env (JiraConfig.from_env) ; « Revenir au .env » le supprime.

Changer la liste change l'empreinte du périmètre (services/incremental.scope_signature) : la mise à jour
suivante recharge donc automatiquement tous les tickets.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Dict, Optional

SCOPE_FILE = "ticket_scope.json"
PROJECTS, JQL = "projets", "jql"

_PROJECT_KEY = re.compile(r"^[A-Za-z][A-Za-z0-9_]*$")


def scope_path() -> Path:
    from services.paths import history_path
    return history_path(SCOPE_FILE)


def normalize_projects(text: str) -> str:
    """« limu, abc ;DEF » -> « LIMU,ABC,DEF » (doublons retirés, ordre gardé)."""
    keys = [k.strip().upper() for k in re.split(r"[,;\s]+", text or "") if k.strip()]
    return ",".join(dict.fromkeys(keys))


def validation_error(kind: str, value: str) -> Optional[str]:
    """Message si la saisie est inutilisable, sinon None (Jira reste juge de la JQL elle-même)."""
    if kind == PROJECTS:
        keys = normalize_projects(value).split(",") if normalize_projects(value) else []
        if not keys:
            return "Indiquez au moins une clé de projet (ex. LIMU ou LIMU,ABC)."
        bad = [k for k in keys if not _PROJECT_KEY.match(k)]
        if bad:
            return f"Clé(s) de projet invalide(s) : {', '.join(bad)} (lettres, chiffres et _ ; commence par une lettre)."
        return None
    if kind == JQL:
        return None if (value or "").strip() else "La requête JQL est vide."
    return f"Type de liste inconnu : {kind}."


def load_scope(path: Optional[Path] = None) -> Optional[Dict[str, str]]:
    """{"type": "projets"|"jql", "valeur": ...} ou None (pas de choix dans l'appli, ou fichier illisible)."""
    try:
        path = path or scope_path()
        if not path.exists():
            return None
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        from services.errors import report
        report("Lecture de la liste de tickets choisie", exc)
        return None
    if not isinstance(data, dict) or data.get("type") not in (PROJECTS, JQL):
        return None
    value = str(data.get("valeur") or "").strip()
    if validation_error(data["type"], value):
        return None
    return {"type": data["type"], "valeur": normalize_projects(value) if data["type"] == PROJECTS else value}


def save_scope(kind: str, value: str, path: Optional[Path] = None) -> None:
    error = validation_error(kind, value)
    if error:
        raise ValueError(error)
    value = normalize_projects(value) if kind == PROJECTS else value.strip()
    path = path or scope_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({"type": kind, "valeur": value}, ensure_ascii=False, indent=2), encoding="utf-8")


def clear_scope(path: Optional[Path] = None) -> None:
    path = path or scope_path()
    if path.exists():
        path.unlink()


def apply_scope(project: str, jql: Optional[str]) -> tuple:
    """(projet, jql) effectifs : le choix de l'Accueil s'il existe, sinon ceux du .env."""
    scope = load_scope()
    if scope is None:
        return project, jql
    if scope["type"] == PROJECTS:
        return scope["valeur"], None
    return project, scope["valeur"]
