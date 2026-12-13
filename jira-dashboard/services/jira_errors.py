"""
services/jira_errors.py
=======================
Lecture des réponses HTTP de Jira : données JSON, ou message d'erreur LISIBLE.

Quand Jira (ou un proxy / une page de connexion SSO devant lui) répond par une page web
au lieu de données, recopier le début de la réponse donnait un message illisible (balises,
CSS). On en tire plutôt : le code HTTP, le titre de la page, la raison d'authentification
éventuelle (en-têtes Jira) et la conduite à tenir selon le cas.
"""

from __future__ import annotations

import re
from typing import Any, Optional

from services.jira_config import JiraAPIError

# Erreurs passagères (surcharge, limitation de débit, passerelle) : un nouvel essai a du sens.
TRANSIENT_STATUSES = {429, 502, 503, 504}

_ADVICE = {
    401: "Jira refuse le token : il est expiré, révoqué ou mal copié dans .env (JIRA_TOKEN). "
         "Générez un nouveau « Personal Access Token » (profil Jira > Personal Access Tokens).",
    403: "Accès refusé : le compte du token n'a pas le droit de consulter ce projet, ou Jira exige une "
         "nouvelle connexion (CAPTCHA après plusieurs échecs) : connectez-vous une fois dans le navigateur, "
         "puis réessayez.",
    404: "Adresse introuvable : vérifiez JIRA_URL (sans chemin en trop ni « / » final) et la clé de projet.",
    429: "Trop de requêtes simultanées : Jira limite le débit. Réduisez JIRA_MAX_WORKERS (ex. 4) dans .env.",
    502: "Le serveur Jira ou un proxy intermédiaire n'a pas répondu correctement (surcharge). Réduisez "
         "JIRA_MAX_WORKERS (ex. 4) et/ou JIRA_PAGE_SIZE (ex. 30), puis réessayez.",
    503: "Jira est momentanément indisponible ou surchargé. Réduisez JIRA_MAX_WORKERS (ex. 4) et réessayez "
         "un peu plus tard.",
    504: "Délai dépassé côté serveur ou proxy (page trop lourde). Réduisez JIRA_PAGE_SIZE (ex. 30) et "
         "JIRA_MAX_WORKERS (ex. 4), ou augmentez JIRA_TIMEOUT.",
}
_HTML_ADVICE = (
    "Jira a renvoyé une PAGE WEB au lieu de données : en général une page de connexion (le token n'a "
    "pas été accepté, ou une authentification d'entreprise / SSO s'interpose devant l'API). Vérifiez "
    "JIRA_TOKEN (nouveau Personal Access Token) et que JIRA_EMAIL est vide pour un Jira Server / Data "
    "Center ; si le problème persiste, demandez à l'équipe Jira si l'API REST est accessible avec un "
    "Personal Access Token."
)


def _page_title(text: str) -> Optional[str]:
    match = re.search(r"<title[^>]*>(.*?)</title>", text or "", flags=re.IGNORECASE | re.DOTALL)
    if not match:
        return None
    title = re.sub(r"\s+", " ", match.group(1)).strip()
    return title[:120] or None


def _is_html(response: Any) -> bool:
    content_type = (response.headers or {}).get("Content-Type", "") if hasattr(response, "headers") else ""
    head = (getattr(response, "text", "") or "")[:200].lstrip().lower()
    return "text/html" in content_type.lower() or head.startswith(("<!doctype html", "<html", "<style", "<head"))


def _plain_excerpt(text: str, limit: int = 200) -> str:
    """Extrait lisible d'une réponse texte (sans balises ni CSS)."""
    text = re.sub(r"<(style|script)[^>]*>.*?</\1>", " ", text or "", flags=re.IGNORECASE | re.DOTALL)
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text[:limit]


def explain_response(response: Any, context: str) -> str:
    """Message d'erreur lisible pour une réponse Jira inattendue."""
    status = getattr(response, "status_code", None)
    headers = getattr(response, "headers", {}) or {}
    parts = [f"{context} : Jira a répondu {status}"]
    if _is_html(response):
        title = _page_title(getattr(response, "text", ""))
        parts.append("avec une page web" + (f" « {title} »" if title else ""))
    else:
        excerpt = _plain_excerpt(getattr(response, "text", ""))
        if excerpt:
            parts.append(f"({excerpt})")
    reason = headers.get("X-Authentication-Denied-Reason") or headers.get("X-Seraph-LoginReason")
    if reason:
        parts.append(f"— raison d'authentification : {reason}")
    advice = _ADVICE.get(status) or (_HTML_ADVICE if _is_html(response) else None)
    message = " ".join(parts) + "."
    return f"{message} {advice}" if advice else message


def json_or_error(response: Any, context: str) -> Any:
    """Contenu JSON d'une réponse 200, sinon JiraAPIError avec un message lisible (y compris quand
    Jira répond 200 avec une page web, typiquement une page de connexion)."""
    if response.status_code != 200:
        raise JiraAPIError(explain_response(response, context))
    if _is_html(response):
        title = _page_title(getattr(response, "text", ""))
        raise JiraAPIError(f"{context} : " + (f"page « {title} » reçue. " if title else "") + _HTML_ADVICE)
    try:
        return response.json()
    except ValueError as exc:
        raise JiraAPIError(
            f"{context} : réponse illisible (ni données JSON ni page reconnue) : {_plain_excerpt(response.text)}"
        ) from exc


def retry_delay(response: Any, attempt: int) -> float:
    """Pause avant un nouvel essai : en-tête Retry-After s'il est fourni (30 s max), sinon 2, 4, 8 s."""
    retry_after = (getattr(response, "headers", {}) or {}).get("Retry-After")
    try:
        return min(float(retry_after), 30.0)
    except (TypeError, ValueError):
        return float(2 ** attempt)
