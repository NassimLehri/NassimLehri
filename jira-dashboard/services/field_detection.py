"""
services/field_detection.py
===========================
Détection automatique des champs Jira standards (v191) quand workflow.yaml ne les donne pas :
sprint_field, story_points_field, epic_field. Une seule requête (/rest/api/2/field), faite au chargement
des données depuis l'Accueil si une de ces clés manque ; résultat enregistré dans detected_fields.json
(dossier des données) et appliqué par load_workflow_config. Une clé écrite dans workflow.yaml l'emporte
toujours (pour forcer un autre champ).

Règles (on ne devine pas quand c'est ambigu) :
- Sprint : schéma technique « gh-sprint » (fiable) ;
- Epic Link : schéma technique « gh-epic-link » (fiable) ;
- Story Points : nom exact « Story Points » ou « Story point estimate » (insensible à la casse), un seul
  champ de ce nom.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Optional

DETECTED_FILE = "detected_fields.json"
FIELD_KEYS = ("sprint_field", "story_points_field", "epic_field")
_STORY_POINT_NAMES = ("story points", "story point estimate")


def detected_path() -> Path:
    from services.paths import history_path
    return history_path(DETECTED_FILE)


def pick_fields(fields: List[Dict[str, Any]]) -> Dict[str, str]:
    """{clé de workflow.yaml: identifiant} pour les champs reconnus sans ambiguïté."""
    def by_schema(marker: str) -> List[str]:
        return [f["id"] for f in fields if marker in str((f.get("schema") or {}).get("custom") or "") and f.get("id")]

    out: Dict[str, str] = {}
    sprint = by_schema("gh-sprint")
    if len(sprint) == 1:
        out["sprint_field"] = sprint[0]
    epic = by_schema("gh-epic-link")
    if len(epic) == 1:
        out["epic_field"] = epic[0]
    points = [f["id"] for f in fields if str(f.get("name") or "").strip().lower() in _STORY_POINT_NAMES and f.get("id")]
    if len(points) == 1:
        out["story_points_field"] = points[0]
    return out


def load_detected(url: Optional[str] = None) -> Dict[str, str]:
    """Champs détectés pour l'instance `url` (toutes si None) ; vide si absent ou illisible."""
    try:
        path = detected_path()
        if not path.exists():
            return {}
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return {}
    if not isinstance(data, dict) or (url and data.get("url") != url):
        return {}
    return {k: str(v) for k, v in (data.get("champs") or {}).items() if k in FIELD_KEYS and v}


def apply_detected(config: Dict[str, Any]) -> Dict[str, Any]:
    """Complète les clés de champ ABSENTES de workflow.yaml avec les champs détectés pour l'instance du .env."""
    missing = [k for k in FIELD_KEYS if not config.get(k)]
    if not missing:
        return config
    import os
    detected = load_detected((os.getenv("JIRA_URL") or "").rstrip("/") or None)
    for key in missing:
        if key in detected:
            config[key] = detected[key]
    return config


def needs_detection(config: Dict[str, Any], url: str) -> bool:
    """Une clé de champ manque et aucune détection n'a encore été faite pour cette instance (même sans
    résultat : on ne réinterroge pas Jira à chaque chargement)."""
    if all(config.get(k) for k in FIELD_KEYS):
        return False
    try:
        data = json.loads(detected_path().read_text(encoding="utf-8"))
        return not (isinstance(data, dict) and data.get("url") == url)
    except Exception:
        return True


def detect_and_save(client: Any) -> Dict[str, str]:
    """Interroge Jira (une requête) et enregistre le résultat, même vide (pas de nouvel essai à chaque
    chargement ; supprimer detected_fields.json pour relancer)."""
    from services.jira_errors import json_or_error
    response = client.session.get(f"{client.config.url}/rest/api/2/field", timeout=client.timeout)
    fields = json_or_error(response, "Liste des champs Jira")
    found = pick_fields(fields if isinstance(fields, list) else [])
    path = detected_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({"url": client.config.url, "champs": found}, ensure_ascii=False, indent=2),
                    encoding="utf-8")
    return found
