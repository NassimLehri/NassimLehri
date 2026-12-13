"""
services/incremental.py
=======================
Chargement INCRÉMENTAL des tickets Jira.

Un chargement complet récupère tous les tickets avec leur historique (plusieurs
minutes pour quelques milliers de tickets). Ici, le résultat du dernier
chargement est gardé sur disque (dossier de cache, purgé par la page
Administration) et une mise à jour ne récupère que :

1. les tickets MODIFIÉS depuis le dernier chargement (JQL « updated >= -Nd »,
   relatif à l'heure du serveur Jira : pas de problème de fuseau horaire), avec
   leur historique complet ;
2. la liste légère des clés du périmètre (sans historique), pour retirer les
   tickets supprimés ou sortis du périmètre et récupérer ceux qui y entrent.

Un ticket ne change jamais sans que sa date « updated » change (transition,
champ, commentaire) : le résultat est identique à un chargement complet.
Par prudence, un rechargement complet est fait automatiquement après
FULL_RELOAD_AFTER_DAYS jours, ou si la connexion, la requête, les champs
demandés ou le nombre maximum de tickets changent.

Fichier gzip JSON (pas de pickle) ; le token n'y figure pas (seulement une
empreinte SHA-256 dans la signature).
"""

from __future__ import annotations

import gzip
import hashlib
import json
import math
import re
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from services.errors import report
from services.paths import cache_dir

SNAPSHOT_NAME = "issues_snapshot.json.gz"
FULL_RELOAD_AFTER_DAYS = 7
KEY_BATCH = 100  # clés par requête « key in (...) »
FORMAT_VERSION = 1


class NoTicketsError(RuntimeError):
    """Jira n'a renvoyé AUCUN ticket : rien n'est enregistré (un chargement vide n'écrase jamais
    le précédent), le message indique la requête utilisée pour aider à corriger."""


def _no_tickets(config: Any) -> NoTicketsError:
    return NoTicketsError(
        "Jira n'a renvoyé aucun ticket pour la requête « " + config.build_jql() + " ». Vérifiez la clé de "
        "projet (JIRA_PROJECT) ou JIRA_JQL, que le token a le droit de consulter ce projet, et que JIRA_EMAIL "
        "est vide pour Jira Server / Data Center (renseigné seulement pour Jira Cloud). Astuce : testez la "
        "requête dans la recherche avancée de Jira."
    )


def snapshot_path() -> Path:
    return cache_dir() / SNAPSHOT_NAME


def strip_order_by(jql: str) -> str:
    """Retire la clause ORDER BY finale d'une requête JQL."""
    return re.sub(r"\s+ORDER\s+BY\s+.*$", "", jql.strip(), flags=re.IGNORECASE | re.DOTALL).strip()


def scope_signature(config: Any, fields: List[str], max_results: int) -> str:
    """Empreinte du périmètre chargé : stable d'une exécution à l'autre (contrairement à hash())."""
    token_fp = hashlib.sha256((config.token or "").encode("utf-8")).hexdigest()[:16]
    raw = "|".join([config.url, config.build_jql(), token_fp,
                    ",".join(sorted(fields)), str(int(max_results)), str(FORMAT_VERSION)])
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def load_snapshot(path: Optional[Path] = None) -> Optional[Dict[str, Any]]:
    path = path or snapshot_path()
    if not path.exists():
        return None
    try:
        with gzip.open(path, "rt", encoding="utf-8") as f:
            data = json.load(f)
        if not isinstance(data, dict) or not isinstance(data.get("issues"), list):
            return None
        return data
    except Exception as exc:  # fichier abîmé : on repart d'un chargement complet
        report("Lecture du dernier chargement (chargement incrémental)", exc)
        return None


def save_snapshot(snapshot: Dict[str, Any], path: Optional[Path] = None) -> None:
    """Écriture atomique (fichier temporaire puis renommage) : jamais de fichier à moitié écrit."""
    path = path or snapshot_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    with gzip.open(tmp, "wt", encoding="utf-8") as f:
        json.dump(snapshot, f, ensure_ascii=False)
    tmp.replace(path)


def _parse(ts: str) -> datetime:
    return datetime.fromisoformat(ts)


def plan_refresh(
    snapshot: Optional[Dict[str, Any]], signature: str, now: datetime, mode: str = "auto"
) -> Tuple[str, str]:
    """("complet" | "incrémental", raison affichable)."""
    if mode == "full":
        return "complet", "rechargement complet demandé"
    if snapshot is None or not snapshot.get("issues"):
        return "complet", "aucun chargement précédent"
    if snapshot.get("signature") != signature:
        return "complet", "connexion, requête, champs ou nombre maximum de tickets modifiés"
    try:
        full_age = now - _parse(snapshot["full_loaded_at"])
        _parse(snapshot["loaded_at"])
    except (KeyError, TypeError, ValueError):
        return "complet", "dernier chargement illisible"
    if full_age.total_seconds() > FULL_RELOAD_AFTER_DAYS * 86400:
        return "complet", f"dernier rechargement complet il y a plus de {FULL_RELOAD_AFTER_DAYS} jours"
    return "incrémental", "tickets modifiés depuis le dernier chargement"


def updated_since_days(loaded_at: datetime, now: datetime) -> int:
    """Fenêtre « updated >= -Nd » : jours écoulés arrondis au supérieur, + 1 jour de marge."""
    return max(1, math.ceil((now - loaded_at).total_seconds() / 86400)) + 1


def merge_issues(
    previous: List[Dict[str, Any]], updated: List[Dict[str, Any]], scope_keys: List[str]
) -> Tuple[List[Dict[str, Any]], Dict[str, int]]:
    """Remplace les tickets modifiés, garde les autres, et suit l'ordre du périmètre.
    Retourne (tickets, statistiques) ; les clés du périmètre absentes des deux listes
    sont signalées dans stats["manquants"] (à récupérer par l'appelant)."""
    old = {i["key"]: i for i in previous if i.get("key")}
    merged = dict(old)
    for issue in updated:
        if issue.get("key"):
            merged[issue["key"]] = issue
    scope = set(scope_keys)
    issues = [merged[k] for k in scope_keys if k in merged]
    stats = {
        "mis_a_jour": sum(1 for i in updated if i.get("key") in scope and i["key"] in old),
        "nouveaux": sum(1 for k in scope_keys if k not in old and k in merged),
        "retires": sum(1 for k in old if k not in scope),
        "manquants": sum(1 for k in scope_keys if k not in merged),
    }
    return issues, stats


def refresh_issues(
    client: Any,
    fields: List[str],
    max_results: int,
    mode: str = "auto",
    now: Optional[datetime] = None,
    path: Optional[Path] = None,
) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
    """
    Charge les tickets (complet ou incrémental selon plan_refresh) et met à jour le fichier
    du dernier chargement. Retourne (tickets, infos) ; infos contient « mode », « raison »,
    « total_s » et, en incrémental, les compteurs de merge_issues.
    """
    now = now or datetime.now(timezone.utc)
    t0 = time.time()
    config = client.config
    signature = scope_signature(config, fields, max_results)
    snapshot = load_snapshot(path)
    kind, reason = plan_refresh(snapshot, signature, now, mode)

    if kind == "incrémental":
        try:
            issues, info = _incremental(client, config, fields, max_results, snapshot, now)
            info.update({"mode": "incrémental", "raison": reason})
        except _NeedsFullReload as exc:
            kind, reason = "complet", str(exc)

    if kind == "complet":
        issues = client.fetch_issues(max_results=max_results, fields=fields)
        if not issues:
            raise _no_tickets(config)
        info = dict(getattr(client, "last_fetch_timings", {}) or {})
        info.update({"mode": "complet", "raison": reason})
        full_loaded_at = now.isoformat()
    else:
        full_loaded_at = snapshot["full_loaded_at"]

    save_snapshot({
        "format": FORMAT_VERSION,
        "signature": signature,
        "loaded_at": now.isoformat(),
        "full_loaded_at": full_loaded_at,
        "issues": issues,
    }, path)
    info["total_s"] = round(time.time() - t0, 1)
    info["loaded_at"] = now.isoformat()
    info["signature"] = signature
    info["nb_tickets"] = len(issues)
    info["dernier_complet"] = full_loaded_at
    return issues, info


class _NeedsFullReload(Exception):
    """Cas où l'incrémental ne serait pas fiable : on bascule sur un chargement complet."""


def _incremental(client, config, fields, max_results, snapshot, now):
    base = strip_order_by(config.build_jql())
    days = updated_since_days(_parse(snapshot["loaded_at"]), now)
    updated = client.fetch_issues(
        max_results=max_results, fields=fields, jql=f"({base}) AND updated >= -{days}d ORDER BY created DESC"
    )
    if len(updated) >= max_results:
        raise _NeedsFullReload("trop de tickets modifiés depuis le dernier chargement")

    # Périmètre exact (clés seulement, sans historique) : même requête et même limite
    # qu'un chargement complet.
    scope = client.search_by_jql(config.build_jql(), ["created"], max_results)
    scope_keys = [i["key"] for i in scope if i.get("key")]
    if not scope_keys:
        raise _no_tickets(config)   # ne vide jamais le dernier chargement enregistré

    issues, stats = merge_issues(snapshot["issues"], updated, scope_keys)
    if stats["manquants"]:
        known = {i["key"] for i in issues}
        missing = [k for k in scope_keys if k not in known]
        extra: List[Dict[str, Any]] = []
        for start in range(0, len(missing), KEY_BATCH):
            batch = missing[start:start + KEY_BATCH]
            extra += client.fetch_issues(max_results=len(batch), fields=fields,
                                         jql=f"key in ({', '.join(batch)})")
        issues, stats2 = merge_issues(snapshot["issues"], updated + extra, scope_keys)
        stats.update(nouveaux=stats2["nouveaux"], manquants=stats2["manquants"])
    return issues, {**stats, "fenetre_jours": days}


def saved_issues(config: Any, fields: List[str], max_results: int,
                 path: Optional[Path] = None) -> Optional[Tuple[List[Dict[str, Any]], Dict[str, Any]]]:
    """Dernier chargement enregistré, SANS appel à Jira, s'il correspond au périmètre actuel
    (ouverture instantanée de l'application). None sinon."""
    snapshot = load_snapshot(path)
    if snapshot is None or snapshot.get("signature") != scope_signature(config, fields, max_results):
        return None
    if not snapshot.get("issues"):
        return None   # chargement vide (version antérieure) : on ne le rouvre pas
    return snapshot["issues"], {
        "mode": "enregistré",
        "loaded_at": snapshot.get("loaded_at"),
        "signature": snapshot.get("signature"),
        "dernier_complet": snapshot.get("full_loaded_at"),
        "nb_tickets": len(snapshot["issues"]),
    }


def predict_refresh(info: Optional[Dict[str, Any]], signature: str, now: Optional[datetime] = None) -> Tuple[str, str]:
    """Ce que fera « Mettre à jour » (« complet » | « incrémental », raison), d'après les infos du chargement en
    cours (sans relire le fichier) : sert à l'annoncer AVANT le clic."""
    info = info or {}
    meta = {"issues": [True] if info.get("loaded_at") else [], "signature": info.get("signature"),
            "loaded_at": info.get("loaded_at"), "full_loaded_at": info.get("dernier_complet")}
    return plan_refresh(meta, signature, now or datetime.now(timezone.utc), "auto")
