"""
services/paths.py
==================
Emplacement des données PROPRES À L'UTILISATEUR : dernier chargement des tickets (cache), objectifs et
saisies de sprint, maturité, chiffres figés, compteur de pages, filtres enregistrés, commentaires du
comité.

Par défaut (v158), ces données sont HORS du dossier de l'application, dans le profil de l'utilisateur :
%USERPROFILE%\\.jira-analytics\\data sous Windows, ~/.jira-analytics/data ailleurs — à côté de la
sauvegarde du .env. Remplacer ou supprimer le dossier de l'application lors d'une mise à jour ne les
efface donc plus. La variable APP_DATA_DIR (dans .env ou le système) choisit un autre dossier.

Reprise automatique : un fichier encore présent à l'ancien emplacement (config/ ou cache/ du dossier de
l'application, versions <= v157) est COPIÉ au nouvel emplacement la première fois qu'il est demandé
(l'original n'est jamais supprimé). Profil non accessible en écriture : repli sur l'ancien emplacement.

config/workflow.yaml reste volontairement dans le dossier de l'application (c'est la configuration,
pas une donnée).
"""

from __future__ import annotations

import os
import shutil
from pathlib import Path

APP_ROOT = Path(__file__).resolve().parent.parent

# Les chemins sont évalués à l'import des modules (avant que app.py n'ait chargé
# le .env) : on lit donc le .env ici, sans écraser les variables déjà définies.
try:
    from dotenv import load_dotenv

    load_dotenv(APP_ROOT / ".env", override=False)
except ImportError:  # python-dotenv absent : seules les variables système comptent
    pass


def default_data_dir() -> Path:
    """Dossier des données par défaut : dans le profil de l'utilisateur, à côté de la sauvegarde du .env."""
    return Path.home() / ".jira-analytics" / "data"


def app_data_dir() -> Path | None:
    """Dossier des données (APP_DATA_DIR, sinon le dossier par défaut), créé si besoin ; None s'il ne peut
    pas être créé (on garde alors l'ancien emplacement, dans le dossier de l'application)."""
    value = (os.environ.get("APP_DATA_DIR") or "").strip()
    path = Path(value).expanduser() if value else default_data_dir()
    try:
        path.mkdir(parents=True, exist_ok=True)
    except OSError:
        return None
    return path


def _report(message: str, exc: Exception) -> None:
    try:
        from services.errors import report
        report(message, exc)
    except Exception:
        pass


def cache_dir() -> Path:
    legacy = APP_ROOT / "cache"
    data = app_data_dir()
    if data is None:
        return legacy
    target = data / "cache"
    if not target.exists() and legacy.is_dir() and any(legacy.iterdir()):
        try:   # reprise du dernier chargement enregistré par une version <= v157
            shutil.copytree(legacy, target)
        except OSError as exc:
            _report("Reprise de l'ancien cache", exc)
    return target


def history_path(filename: str) -> Path:
    """Chemin d'un fichier de données (historique, chiffres figés, filtres...) dans le dossier des
    données ; repris de config/ s'il n'y existe pas encore."""
    legacy = APP_ROOT / "config" / filename
    data = app_data_dir()
    if data is None:
        return legacy
    target = data / filename
    if not target.exists() and legacy.is_file():
        try:
            shutil.copy2(legacy, target)
        except OSError as exc:
            _report(f"Reprise de {filename}", exc)
    return target
