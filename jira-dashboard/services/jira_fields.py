"""Lecture des champs Jira bruts : dates, Sprint, champs multivalués, équipes
(alias), colonnes de board, assigné, epic, priorité, statut, type.

Extrait de services/metrics.py, qui réexporte ces noms."""

from __future__ import annotations

import re
import unicodedata
from functools import lru_cache
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional

import pandas as pd

# ---------------------------------------------------------------------
# Parsing des dates Jira
# ---------------------------------------------------------------------


JIRA_DATE_FORMATS = (
    "%Y-%m-%dT%H:%M:%S.%f%z",
    "%Y-%m-%dT%H:%M:%S%z",
)


def _parse_jira_date_fast(value: str) -> Optional[pd.Timestamp]:
    """
    Chemin rapide de parsing pour le format Jira standard :
    "YYYY-MM-DDTHH:MM:SS.mmm+HHMM" (millisecondes optionnelles, "Z" ou
    décalage +/-HHMM). Découpage manuel par position de caractères plutôt
    que datetime.strptime — retourne None (jamais d'exception) si la
    valeur ne correspond pas EXACTEMENT à ce format attendu, laissant
    parse_jira_date() replier sans risque sur le chemin lent existant.
    """
    try:
        if len(value) < 19 or value[4] != "-" or value[7] != "-" or value[10] != "T":
            return None

        year = int(value[0:4])
        month = int(value[5:7])
        day = int(value[8:10])
        hour = int(value[11:13])
        minute = int(value[14:16])
        second = int(value[17:19])

        if len(value) > 19 and value[19] == ".":
            microsecond = int(value[20:23]) * 1000
            tz_start = 23
        else:
            microsecond = 0
            tz_start = 19

        tz_part = value[tz_start:]
        if tz_part == "Z":
            tz_offset_minutes = 0
        elif len(tz_part) == 5 and tz_part[0] in ("+", "-"):
            sign = 1 if tz_part[0] == "+" else -1
            tz_offset_minutes = sign * (int(tz_part[1:3]) * 60 + int(tz_part[3:5]))
        else:
            return None

        naive_local = datetime(year, month, day, hour, minute, second, microsecond)
        naive_utc = naive_local - timedelta(minutes=tz_offset_minutes)
        return pd.Timestamp(naive_utc)
    except (ValueError, IndexError):
        return None


# Fuseau horaire d'affichage et de calcul (clé « timezone » de workflow.yaml, appliquée par
# load_workflow_config). None = UTC, comportement historique. Toutes les dates Jira sont
# converties dans ce fuseau puis gardées SANS fuseau : regroupements par jour / semaine /
# mois, week-ends (jours ouvrés) et affichages correspondent à l'heure locale, comme dans Jira.
_LOCAL_TZ = None


def set_local_timezone(name: Optional[str]) -> None:
    """Fixe le fuseau horaire des dates (ex. "Europe/Paris") ; None ou "UTC" = UTC."""
    global _LOCAL_TZ
    if not name or str(name).strip().upper() == "UTC":
        new_tz = None
    else:
        from zoneinfo import ZoneInfo  # ZoneInfoNotFoundError (KeyError) si le nom est inconnu
        new_tz = ZoneInfo(str(name).strip())
    if new_tz != _LOCAL_TZ:
        _DATE_CACHE.clear()   # dates déjà lues : converties dans l'ancien fuseau
    _LOCAL_TZ = new_tz


def local_timezone():
    """Fuseau configuré (objet ZoneInfo), ou None pour UTC."""
    return _LOCAL_TZ


def now_local() -> pd.Timestamp:
    """« Maintenant », sans fuseau, dans le MÊME référentiel que les dates Jira (fuseau configuré,
    sinon UTC) : les âges et durées « jusqu'à maintenant » restent justes quelle que soit l'heure
    de l'ordinateur."""
    if _LOCAL_TZ is None:
        return pd.Timestamp(datetime.now(timezone.utc).replace(tzinfo=None))
    return pd.Timestamp(datetime.now(_LOCAL_TZ).replace(tzinfo=None))


# Dates déjà lues (texte Jira -> Timestamp local) : une même date est relue par plusieurs calculs
# (transitions, priorités, sprints, phases...) ; ~200 000 lectures pour 5 000 tickets, moitié moins de
# temps de calcul du tableau des tickets (v193). Vidé quand le fuseau change ; borné en taille.
_DATE_CACHE: Dict[str, Optional[pd.Timestamp]] = {}
_DATE_CACHE_MAX = 500_000


def parse_jira_date(value: Optional[str]) -> Optional[pd.Timestamp]:
    if isinstance(value, str):
        cached = _DATE_CACHE.get(value, _MISSING)
        if cached is not _MISSING:
            return cached
        result = _parse_jira_date_local(value)
        if len(_DATE_CACHE) >= _DATE_CACHE_MAX:
            _DATE_CACHE.clear()
        _DATE_CACHE[value] = result
        return result
    return _parse_jira_date_local(value)


_MISSING = object()


def _parse_jira_date_local(value: Optional[str]) -> Optional[pd.Timestamp]:
    utc = _parse_jira_date_utc(value)
    if utc is None or _LOCAL_TZ is None:
        return utc
    local = utc.to_pydatetime().replace(tzinfo=timezone.utc).astimezone(_LOCAL_TZ).replace(tzinfo=None)
    return pd.Timestamp(local)


def _parse_jira_date_utc(value: Optional[str]) -> Optional[pd.Timestamp]:
    if not value:
        return None

    # Chemin rapide (voir _parse_jira_date_fast) : Jira utilise
    # systématiquement un format ISO 8601 fixe et prévisible — un
    # découpage manuel par position évite le coût de reconnaissance de
    # format généraliste de datetime.strptime (compilation/lookup regex,
    # locale...). MESURÉ : strptime représentait à lui seul ~49% du temps
    # total de chargement de 8000 tickets (2.16s sur 4.4s) — ce chemin
    # rapide élimine la quasi-totalité de ce coût pour le format standard,
    # sans jamais réduire la robustesse : tout ce qui ne correspond pas
    # exactement retombe sur l'ancien code ci-dessous, inchangé.
    fast = _parse_jira_date_fast(value)
    if fast is not None:
        return fast

    for date_format in JIRA_DATE_FORMATS:
        try:
            parsed = datetime.strptime(value, date_format)
            parsed_utc = parsed.astimezone(timezone.utc).replace(tzinfo=None)
            return pd.Timestamp(parsed_utc)
        except ValueError:
            continue

    parsed_fallback = pd.to_datetime(value, errors="coerce", utc=True)

    if pd.isna(parsed_fallback):
        return None

    return parsed_fallback.tz_convert(None)


# ---------------------------------------------------------------------
# Extraction du champ Sprint
# ---------------------------------------------------------------------


def extract_sprint_name(raw_value: Any) -> Optional[str]:
    if raw_value is None:
        return None

    if isinstance(raw_value, list) and raw_value:
        raw_value = raw_value[-1]

    if isinstance(raw_value, dict):
        return raw_value.get("name")

    if isinstance(raw_value, str):
        for part in raw_value.split(","):
            clean_part = part.strip()

            if clean_part.startswith("name="):
                return clean_part.split("name=", 1)[1]

    return None


# Clés reconnues dans le format Greenhopper historique (chaîne "clé=valeur"
# séparée par des virgules), dans l'ordre où Jira les émet habituellement.
_SPRINT_STRING_KEYS = (
    "id",
    "rapidViewId",
    "state",
    "name",
    "startDate",
    "endDate",
    "completeDate",
    "activatedDate",
    "sequence",
    "goal",
    "autoStartStop",
)


def extract_sprint_details(raw_value: Any) -> Optional[Dict[str, Any]]:
    """
    Extrait les détails complets du sprint (id, nom, état, dates, objectif)
    à partir de la valeur brute du champ Sprint Jira, quel que soit le
    format : dict API Cloud (avec expand), ou chaîne Greenhopper historique
    "com.atlassian.greenhopper...[id=1,state=CLOSED,name=Sprint 1,
    startDate=...,endDate=...,completeDate=...,goal=...]".

    Ne garde que le DERNIER sprint si le ticket en a traversé plusieurs
    (Jira ordonne le tableau chronologiquement : le dernier est le plus
    récent/actuel), cohérent avec extract_sprint_name ci-dessus.

    Le format legacy est parsé par position des clés connues (plutôt qu'un
    simple split sur ",") pour rester robuste si "goal" contient lui-même
    des virgules.
    """
    if raw_value is None:
        return None

    if isinstance(raw_value, list) and raw_value:
        raw_value = raw_value[-1]

    if isinstance(raw_value, dict):
        return {
            "id": raw_value.get("id"),
            "name": raw_value.get("name"),
            "state": raw_value.get("state"),
            "start_date": raw_value.get("startDate"),
            "end_date": raw_value.get("endDate"),
            "complete_date": raw_value.get("completeDate"),
            "goal": raw_value.get("goal"),
        }

    if isinstance(raw_value, str):
        positions = []
        for key in _SPRINT_STRING_KEYS:
            idx = raw_value.find(f"{key}=")
            if idx != -1:
                positions.append((idx, key))
        if not positions:
            return None
        positions.sort()

        parsed: Dict[str, Optional[str]] = {}
        for i, (idx, key) in enumerate(positions):
            start = idx + len(key) + 1
            end = positions[i + 1][0] if i + 1 < len(positions) else len(raw_value)
            value = raw_value[start:end].strip().rstrip(",]").strip()
            parsed[key] = None if value in ("", "<null>") else value

        if not parsed.get("name"):
            return None

        return {
            "id": parsed.get("id"),
            "name": parsed.get("name"),
            "state": parsed.get("state"),
            "start_date": parsed.get("startDate"),
            "end_date": parsed.get("endDate"),
            "complete_date": parsed.get("completeDate"),
            "goal": parsed.get("goal"),
        }

    return None


# ---------------------------------------------------------------------
# Extraction des champs Jira simples
# ---------------------------------------------------------------------


def split_multivalue(value: Any) -> List[str]:
    """
    Décompose une valeur potentiellement multi-valuée, jointe par ", "
    (convention utilisée par extract_name_list pour Composant/Version, et
    par la résolution d'Équipe quand le champ Jira est multi-sélection) en
    liste de valeurs individuelles. Utilisé par les filtres en cascade et
    les regroupements (Vue Programme) pour qu'un ticket appartenant à
    PLUSIEURS équipes/composants soit correctement pris en compte dans
    CHACUNE d'elles, plutôt que de créer une pseudo-valeur combinée
    ("Backend, Frontend") ni filtrable ni comptée nulle part correctement.
    """
    if value is None:
        return []
    if isinstance(value, float) and pd.isna(value):
        return []
    text = str(value).strip()
    if not text:
        return []
    return [part.strip() for part in text.split(",") if part.strip()]


def normalize_team_key(name: Any) -> str:
    """
    Clé de comparaison d'un nom d'équipe : insensible à la casse, aux
    accents et aux espaces superflus (début/fin/multiples). Un nom saisi à
    la main dans workflow.yaml ne colle presque jamais au caractère près à
    ce que renvoie Jira ("Equipe" vs "Équipe", espace final, majuscule...) —
    et un alias qui ne matche pas ne produit AUCUNE erreur, l'équipe reste
    simplement fragmentée : on préfère donc une comparaison tolérante.
    """
    return _normalize_team_key_cached(str(name))


@lru_cache(maxsize=4096)
def _normalize_team_key_cached(text: str) -> str:
    # Fonction pure appelée pour chaque ticket alors que les noms d'équipe
    # distincts sont peu nombreux : mémorisée (86 ms -> ~0 sur 7000 tickets).
    text = unicodedata.normalize("NFKD", text)
    text = "".join(ch for ch in text if not unicodedata.combining(ch))
    return re.sub(r"\s+", " ", text).strip().casefold()


def build_team_alias_lookup(team_aliases: Optional[Dict[str, Any]]) -> Dict[str, str]:
    """
    Construit {clé_normalisée: nom_actuel} à partir de `team_aliases`
    (config/workflow.yaml) — même principe que status_aliases, mais pour
    les noms d'Équipe : une équipe qui change de nom au fil du temps ne
    doit pas se retrouver fragmentée en plusieurs lignes distinctes dans
    les métriques (Vue Programme, filtres...), toutes les anciennes
    appellations doivent compter comme la même équipe.

    Format attendu (clé = nom ACTUEL/canonique, valeurs = anciens noms) :
        team_aliases:
          Team Falcon:
            - Team Phoenix
            - Ancien Nom
    Raccourci accepté pour un seul ancien nom :  Team Falcon: Team Phoenix
    (auparavant ignoré SILENCIEUSEMENT, l'alias n'avait alors aucun effet).

    Les clés sont normalisées (voir normalize_team_key). Le nom actuel
    lui-même est aussi enregistré : ses variantes de casse/accents/espaces
    sont ainsi ramenées à l'orthographe canonique.
    """
    lookup: Dict[str, str] = {}
    if not team_aliases:
        return lookup
    for canonical_name, old_names in team_aliases.items():
        if not canonical_name:
            continue
        lookup[normalize_team_key(canonical_name)] = str(canonical_name).strip()
        if isinstance(old_names, str):
            old_names = [old_names]
        if not isinstance(old_names, list):
            continue
        for old_name in old_names:
            if old_name:
                lookup[normalize_team_key(old_name)] = str(canonical_name).strip()
    return lookup


def resolve_team_name(equipe: Optional[str], team_alias_lookup: Dict[str, str]) -> Optional[str]:
    """
    Applique la résolution d'alias à une valeur d'Équipe potentiellement
    MULTI-VALUÉE (chaîne jointe par ", ", ex: "Backend, Frontend") : chaque
    valeur individuelle est résolue séparément AVANT d'être rejointe (pas
    la chaîne entière d'un coup, qui ne matcherait jamais un alias sur un
    sous-ensemble). Dédoublonne en préservant l'ordre si plusieurs anciens
    noms convergent vers le même nom actuel (ex: une équipe renommée deux
    fois de suite, dont les deux anciens noms coexistent sur des tickets
    différents mais un même ticket multi-équipes les listerait tous les
    deux sans ce dédoublonnage).

    "Non renseigné" et None ne sont jamais résolus (ce ne sont pas des
    noms d'équipe réels, juste des marqueurs d'absence de donnée).
    """
    if not equipe or equipe == "Non renseigné" or not team_alias_lookup:
        return equipe

    individual_values = split_multivalue(equipe)
    resolved = [team_alias_lookup.get(normalize_team_key(v), v) for v in individual_values]
    deduped = list(dict.fromkeys(resolved))
    return ", ".join(deduped)


def build_board_column_lookup(board_columns: Optional[Dict[str, Any]]) -> Dict[str, str]:
    """
    Construit {statut: colonne} à partir de `board_columns`
    (config/workflow.yaml) — même principe que team_aliases/status_aliases,
    mais pour regrouper PLUSIEURS statuts Jira sous une même colonne
    visuelle de board (ex: un board où "En cours de dev" et "Code Review"
    sont affichés ensemble dans une seule colonne "En développement").

    Sert à répondre à "combien de temps un ticket passe-t-il dans cette
    COLONNE du board", par opposition à "dans ce statut précis" — utile
    quand le découpage en statuts Jira est plus fin que les colonnes
    réellement utilisées au quotidien par l'équipe.

    Format attendu (clé = nom de la colonne, valeurs = statuts qu'elle
    regroupe) :
        board_columns:
          En développement:
            - En cours de dev
            - Code Review
          En test:
            - En test
            - En recette

    Un statut non listé dans AUCUNE colonne reste sa propre colonne (son
    propre nom) — pas besoin de lister TOUS les statuts pour que la
    fonctionnalité soit utilisable, seulement ceux à regrouper. Comparaison
    tolérante (casse/accents/espaces), comme pour team_aliases, via
    normalize_team_key (même fonction, le besoin de tolérance est
    identique : un nom de statut mal recopié n'a sinon aucun effet
    visible, sans message d'erreur).
    """
    lookup: Dict[str, str] = {}
    if not board_columns:
        return lookup
    for column_name, statuses in board_columns.items():
        if not column_name:
            continue
        if isinstance(statuses, str):
            statuses = [statuses]
        if not isinstance(statuses, list):
            continue
        for status in statuses:
            if status:
                lookup[normalize_team_key(status)] = str(column_name).strip()
    return lookup


def resolve_board_column(status: Optional[str], column_lookup: Dict[str, str]) -> Optional[str]:
    """
    Retourne la colonne de board à laquelle appartient `status`, d'après
    `column_lookup` (voir build_board_column_lookup) — ou `status`
    lui-même si non mappé à aucune colonne (comportement par défaut :
    chaque statut non regroupé reste sa propre "colonne", il ne disparaît
    jamais silencieusement d'une vue qui l'attendait).
    """
    if not status or not column_lookup:
        return status
    return column_lookup.get(normalize_team_key(status), status)



def extract_name_list(values: Any) -> Optional[str]:
    if not values:
        return None

    if not isinstance(values, list):
        return None

    names = []

    for value in values:
        if isinstance(value, dict):
            name = value.get("name")

            if name:
                names.append(name)

    if not names:
        return None

    return ", ".join(names)


def extract_assignee(fields: Dict[str, Any]) -> Optional[str]:
    assignee = fields.get("assignee")

    if not isinstance(assignee, dict):
        return None

    return (
        assignee.get("displayName")
        or assignee.get("name")
        or assignee.get("emailAddress")
    )


def _extract_dict_label(value: Dict[str, Any]) -> Optional[str]:
    """
    Extrait un libellé lisible d'un objet Jira arbitraire (champ
    personnalisé de type liste de sélection, ou champ natif "Team"
    d'Advanced Roadmaps), en essayant les clés les plus courantes dans cet
    ordre : "value" (listes de sélection classiques), "name" (la plupart
    des objets Jira standards), "title" (champ natif "Team"),
    "displayName" (utilisateurs). Retourne None si aucune ne correspond,
    plutôt que de deviner.
    """
    for key in ("value", "name", "title", "displayName"):
        label = value.get(key)
        if label:
            return str(label)
    return None


def extract_epic(fields: Dict[str, Any], config: Dict[str, Any]) -> "tuple[Optional[str], Optional[str]]":
    """
    Extrait (clé, résumé) de l'epic parent d'un ticket, selon deux
    conventions Jira possibles — un ticket peut n'avoir NI l'une NI
    l'autre (epic_field non configuré ET pas de champ "parent" de type
    Epic), auquel cas (None, None) est retourné :

    1. `epic_field` configuré (config/workflow.yaml) : champ personnalisé
       "Epic Link" classique (convention Jira historique, souvent
       customfield_10014 ou similaire — varie par instance). Contient
       directement la CLÉ de l'epic sous forme de chaîne (ex: "PROJ-100"),
       pas un objet imbriqué — Jira ne renvoie pas le résumé de l'epic
       via ce champ, seulement sa clé.

    2. Repli automatique sur le champ natif "parent" (projets Jira
       "gérés par l'équipe" / nouvelle génération) — mais UNIQUEMENT si
       le TYPE du parent est "Epic" : un ticket peut aussi avoir un
       parent de type Story (cas d'une sous-tâche), qu'il ne faut pas
       confondre avec une epic. "parent" donne à la fois la clé ET le
       résumé (contrairement à Epic Link), donc privilégié quand
       epic_field n'est pas configuré ou ne matche rien pour ce ticket.
    """
    epic_field = config.get("epic_field")
    if epic_field:
        raw = fields.get(epic_field)
        if isinstance(raw, str) and raw:
            return raw, None
        if isinstance(raw, dict) and raw.get("key"):
            return raw.get("key"), (raw.get("fields") or {}).get("summary")

    parent = fields.get("parent")
    if isinstance(parent, dict):
        parent_type = ((parent.get("fields") or {}).get("issuetype") or {}).get("name", "")
        if parent_type.lower() == "epic":
            return parent.get("key"), (parent.get("fields") or {}).get("summary")

    return None, None


def extract_priority(fields: Dict[str, Any]) -> Optional[str]:
    priority = fields.get("priority")

    if not isinstance(priority, dict):
        return None

    return priority.get("name")


def extract_status(fields: Dict[str, Any]) -> Optional[str]:
    status = fields.get("status")

    if not isinstance(status, dict):
        return None

    return status.get("name")


def extract_issue_type(fields: Dict[str, Any]) -> Optional[str]:
    issue_type = fields.get("issuetype")

    if not isinstance(issue_type, dict):
        return None

    return issue_type.get("name")


def is_subtask_issue_type(fields: Dict[str, Any]) -> bool:
    """
    Détecte si CE ticket est lui-même une sous-tâche, via le flag booléen
    natif `issuetype.subtask` renvoyé par Jira — plus fiable qu'une
    comparaison sur le nom du type (personnalisable d'une instance à
    l'autre, ex: "Sub-task", "Sous-tâche", "Technical Sub-task"...).
    """
    issue_type = fields.get("issuetype")
    if not isinstance(issue_type, dict):
        return False
    return bool(issue_type.get("subtask", False))
