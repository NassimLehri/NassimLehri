"""
services/status_table.py
========================
Table unique des statuts de workflow.yaml (clé `statuts`, v191) : chaque statut est décrit UNE fois, dans
l'ordre du workflow, avec sa nature et ses rôles. Les anciennes listes (backlog_statuses, active_statuses,
closing_statuses, dev_start_status...) en sont DÉDUITES au chargement : le reste de l'application n'a pas
changé.

    statuts:
      Go pour Dev:     {nature: amont, rôle: go_pour_dev, parcours: oui, anomalie_prête: [LIMU]}
      En cours de dev: {nature: travail, rôle: en_cours_de_dev, colonne: En développement,
                        début_dev: [Story, Anomalie, Bug]}
      Fermé:           {nature: fin, rôle: ferme, clôture_finale: oui, déploiement: oui}

Règles :
- Une ancienne clé ENCORE PRÉSENTE dans le fichier l'emporte sur la table (compatibilité, ou réglage
  ponctuel) ; le contrôle de configuration le signale.
- Noms des champs et natures : accents et majuscules indifférents (« role » = « rôle »).
- Enregistrement depuis l'application (Assistant, Administration) : une mise à jour d'une clé déduite
  modifie la TABLE (translate_updates), pas une nouvelle liste. Exceptions écrites telles quelles :
  status_mapping (rôle -> statut principal) et une liste plate pour une clé par type.
"""

from __future__ import annotations

import unicodedata
from typing import Any, Dict, List, Optional, Tuple

TABLE_KEY = "statuts"

# nature -> liste déduite (« attente » : aucune liste, c'est le cas par défaut des calculs de flux)
NATURES = {
    "amont": "backlog_statuses",
    "travail": "active_statuses",
    "attente": None,
    "suspendu": "suspended_statuses",
    "fin": "closing_statuses",
    "annule": "cancelled_statuses",
}

# champ « oui/non » -> liste plate déduite
FLAGS = {
    "parcours": "workflow_order",
    "special": "special_statuses",
    "cloture_finale": "final_closing_statuses",
    "deploiement": "deployment_statuses",
}

# champ « liste de portées » (Type, PROJET:Type ou PROJET) -> clé {portée: [statuts]}
SCOPED = {
    "debut_dev": "dev_start_status",
    "fin_dev": "dev_end_status",
    "debut_revue": "review_start_status",
    "debut_test": "test_start_status",
    "fin_test": "test_end_status",
    "anomalie_prete": "anomaly_ready_status",
    "anomalie_livraison": "anomaly_delivery_status",
    "anomalie_reentree_exclue": "anomaly_reentry_excluded_statuses",
}

# Libellés écrits dans le fichier (avec accents) pour chaque champ normalisé.
FIELD_LABELS = {
    "nature": "nature", "role": "rôle", "colonne": "colonne", "parcours": "parcours", "special": "spécial",
    "cloture_finale": "clôture_finale", "deploiement": "déploiement", "debut_dev": "début_dev",
    "fin_dev": "fin_dev", "debut_revue": "début_revue", "debut_test": "début_test", "fin_test": "fin_test",
    "anomalie_prete": "anomalie_prête", "anomalie_livraison": "anomalie_livraison",
    "anomalie_reentree_exclue": "anomalie_réentrée_exclue",
}
NATURE_LABELS = {"annule": "annulé"}

ROLE_KEYS = ("status_mapping", "status_aliases")
DERIVED_KEYS = (tuple(v for v in NATURES.values() if v) + tuple(FLAGS.values()) + tuple(SCOPED.values())
                + ("board_columns",) + ROLE_KEYS)


def _norm(text: Any) -> str:
    text = unicodedata.normalize("NFKD", str(text))
    text = "".join(c for c in text if unicodedata.category(c) != "Mn")
    return text.strip().lower().replace(" ", "_").replace("-", "_")


def _truthy(value: Any) -> bool:
    if isinstance(value, bool):
        return value
    return _norm(value) in ("oui", "yes", "true", "vrai", "1", "o", "y")


def _as_list(value: Any) -> List[str]:
    if value is None:
        return []
    if isinstance(value, (list, tuple)):
        return [str(v) for v in value if v is not None and str(v).strip()]
    return [str(value)] if str(value).strip() else []


def _fields(entry: Any) -> Dict[str, Any]:
    """Champs d'une ligne de la table, noms normalisés (accents / casse indifférents)."""
    return {_norm(k): v for k, v in (entry or {}).items()} if isinstance(entry, dict) else {}


def table_errors(table: Any) -> List[str]:
    """Problèmes BLOQUANTS de structure (WorkflowConfigError au chargement)."""
    if table is None:
        return []
    if not isinstance(table, dict):
        return [f"la clé '{TABLE_KEY}' doit être un dictionnaire « statut: {{nature: ..., ...}} », mais une "
                f"{type(table).__name__} a été lue."]
    errors = []
    for status, entry in table.items():
        if entry is not None and not isinstance(entry, dict):
            errors.append(f"{TABLE_KEY} -> '{status}' : attendu {{nature: ..., rôle: ...}} (ou rien), mais une "
                          f"{type(entry).__name__} a été lue.")
            continue
        nature = _fields(entry).get("nature")
        if nature is not None and _norm(nature) not in NATURES:
            errors.append(f"{TABLE_KEY} -> '{status}' : nature « {nature} » inconnue (valeurs : "
                          f"{', '.join(NATURE_LABELS.get(n, n) for n in NATURES)}).")
    return errors


def table_warnings(config: Dict[str, Any]) -> List[str]:
    """Avertissements NON bloquants : champs inconnus, et anciennes clés écrites EN PLUS de la table avec
    une valeur différente de celle de la table (elles l'emportent)."""
    table = config.get(TABLE_KEY)
    if not isinstance(table, dict):
        return []
    out = []
    known = {"nature", "role", "colonne"} | set(FLAGS) | set(SCOPED)
    for status, entry in table.items():
        unknown = [k for k in (entry or {}) if _norm(k) not in known] if isinstance(entry, dict) else []
        if unknown:
            out.append(f"{TABLE_KEY} -> '{status}' : champ(s) inconnu(s) {', '.join(map(str, unknown))} (ignoré(s)). "
                       f"Champs : {', '.join(FIELD_LABELS.values())}.")
    derived = derive(table)
    shadow = [k for k in DERIVED_KEYS if k != "status_mapping" and k in config and k in derived
              and config[k] != derived[k]]
    if shadow:
        out.append(f"Clé(s) {', '.join(shadow)} écrite(s) en plus de la table '{TABLE_KEY}' : elles l'emportent "
                   "sur la table pour ces listes. Retirez-les (ou reportez leurs statuts dans la table).")
    return out


def derive(table: Dict[str, Any]) -> Dict[str, Any]:
    """Anciennes clés déduites de la table (seulement celles qui ont au moins une valeur)."""
    out: Dict[str, Any] = {}

    def add(key: str, status: str) -> None:
        values = out.setdefault(key, [])
        if status not in values:
            values.append(status)

    def add_scoped(key: str, scope: str, status: str) -> None:
        values = out.setdefault(key, {}).setdefault(scope, [])
        if status not in values:
            values.append(status)

    for status, entry in (table or {}).items():
        status = str(status)
        fields = _fields(entry)
        nature = NATURES.get(_norm(fields.get("nature") or "attente"))
        if nature:
            add(nature, status)
        for field, key in FLAGS.items():
            if _truthy(fields.get(field)):
                add(key, status)
        for field, key in SCOPED.items():
            for scope in _as_list(fields.get(field)):
                add_scoped(key, scope, status)
        column = fields.get("colonne")
        if column is not None and str(column).strip():
            add_scoped("board_columns", str(column), status)
        for role in _as_list(fields.get("role")):
            add_scoped("status_aliases", role, status)
            out.setdefault("status_mapping", {}).setdefault(role, status)   # statut principal = le premier
    return out


def expand(config: Dict[str, Any]) -> Dict[str, Any]:
    """Configuration chargée : anciennes clés déduites de la table, sauf celles écrites explicitement."""
    table = config.get(TABLE_KEY)
    if not isinstance(table, dict):
        return config
    for key, value in derive(table).items():
        if key not in config:
            config[key] = value
    return config


# --------------------------------------------------------------------------------------------------
# Enregistrement : une mise à jour d'une clé déduite devient une modification de la table
# --------------------------------------------------------------------------------------------------

def _label(field: str) -> str:
    return FIELD_LABELS.get(field, field)


def _set_field(entry: Dict[str, Any], field: str, value: Any) -> Dict[str, Any]:
    """Copie de la ligne avec `field` remplacé (None ou [] = champ retiré), nom écrit avec accents."""
    out = {k: v for k, v in entry.items() if _norm(k) != field}
    if value is None or value == [] or value is False:
        return out
    existing = next((k for k in entry if _norm(k) == field), None)
    out[existing or _label(field)] = value
    rank = {f: i for i, f in enumerate(FIELD_LABELS)}   # ordre de lecture : nature, rôle, colonne, ...
    return dict(sorted(out.items(), key=lambda kv: rank.get(_norm(kv[0]), len(rank))))


def _get(entry: Dict[str, Any], field: str) -> Any:
    return _fields(entry).get(field)


def _translatable(key: str, value: Any) -> bool:
    if key == "status_mapping":
        return False
    if key in SCOPED.values() or key in ("board_columns", "status_aliases"):
        return isinstance(value, dict) and all(isinstance(v, (list, type(None), str)) for v in value.values())
    return isinstance(value, list) or value is None


def _apply(table: Dict[str, Any], key: str, value: Any) -> Dict[str, Any]:
    """Table où la clé déduite `key` vaut `value` (statuts absents ajoutés en fin de table)."""
    table = {s: dict(e or {}) for s, e in table.items()}

    def entry(status: str) -> Dict[str, Any]:
        match = next((s for s in table if str(s) == status), None)
        if match is None:
            table[status] = {}
            match = status
        return table[match]

    def put(status: str, entry_value: Dict[str, Any]) -> None:
        match = next((s for s in table if str(s) == status), status)
        table[match] = entry_value

    nature = next((n for n, k in NATURES.items() if k == key), None)
    flag = next((f for f, k in FLAGS.items() if k == key), None)
    scoped = next((f for f, k in SCOPED.items() if k == key), None)
    if nature:
        wanted = set(_as_list(value))
        for status in list(table):
            if _norm(_get(table[status], "nature") or "") == nature and str(status) not in wanted:
                table[status] = _set_field(table[status], "nature", "attente")
        for status in _as_list(value):
            put(status, _set_field(entry(status), "nature", NATURE_LABELS.get(nature, nature)))
    elif flag:
        wanted = set(_as_list(value))
        for status in list(table):
            if _truthy(_get(table[status], flag)) and str(status) not in wanted:
                table[status] = _set_field(table[status], flag, None)
        for status in _as_list(value):
            put(status, _set_field(entry(status), flag, "oui"))
    elif scoped or key in ("status_aliases",):
        field = scoped or "role"
        per_status: Dict[str, List[str]] = {}
        for scope, statuses in (value or {}).items():
            for status in _as_list(statuses):
                per_status.setdefault(status, []).append(str(scope))
        for status in list(table):
            table[status] = _set_field(table[status], field, None)
        for status, scopes in per_status.items():
            stored = scopes[0] if field == "role" and len(scopes) == 1 else scopes
            put(status, _set_field(entry(status), field, stored))
    elif key == "board_columns":
        per_status = {}
        for column, statuses in (value or {}).items():
            for status in _as_list(statuses):
                per_status.setdefault(status, str(column))
        for status in list(table):
            table[status] = _set_field(table[status], "colonne", None)
        for status, column in per_status.items():
            put(status, _set_field(entry(status), "colonne", column))
    return table


def translate_updates(raw: Dict[str, Any], updates: Dict[str, Any]) -> Dict[str, Any]:
    """Mises à jour à écrire : celles qui visent une clé déduite de la table (et absente du fichier)
    deviennent une mise à jour de la table ; les autres sont gardées telles quelles."""
    table = raw.get(TABLE_KEY)
    if not isinstance(table, dict):
        return updates
    out: Dict[str, Any] = {}
    new_table: Optional[Dict[str, Any]] = None
    derived = derive(table)
    empty = lambda v: v is None or v == [] or v == {}
    for key, value in updates.items():
        if key in DERIVED_KEYS and key not in raw and (value == derived.get(key)
                                                       or (empty(value) and empty(derived.get(key)))):
            continue                                      # valeur déduite inchangée : rien à écrire
        if key in DERIVED_KEYS and key not in raw and _translatable(key, value):
            new_table = _apply(new_table if new_table is not None else table, key, value)
        else:
            out[key] = value
    if new_table is not None and new_table != table:
        out[TABLE_KEY] = new_table
    return out


def table_snippet(config: Dict[str, Any], key: str, value: Any) -> Optional[str]:
    """Lignes de la table à écrire pour que la clé déduite `key` vaille `value` (statuts modifiés ou
    ajoutés seulement) ; None si la configuration n'a pas de table ou si la clé n'en est pas déduite."""
    table = config.get(TABLE_KEY)
    if not isinstance(table, dict) or key not in DERIVED_KEYS or not _translatable(key, value):
        return None
    new = _apply(table, key, value)
    rows = [(s, e) for s, e in new.items() if table.get(s) != e and not (table.get(s) is None and e == {})]
    if not rows:
        return f"# Aucun changement : la table « {TABLE_KEY} » donne déjà cette valeur."
    import yaml
    width = max(len(str(s)) for s, _ in rows) + 1
    line = lambda e: yaml.safe_dump(e, allow_unicode=True, default_flow_style=True, sort_keys=False,
                                    width=10_000).strip()
    return f"{TABLE_KEY}:   # lignes à remplacer ou ajouter\n" + "\n".join(
        f"  {str(s) + ':':{width}} {line(e)}" for s, e in rows)


def _match_key(text: Any) -> str:
    return " ".join(_norm(text).replace("_", " ").split())


# Clés comparées sans tenir compte de la casse ni des accents : leurs variantes (« OPEN », « En Test »)
# sont rattachées au libellé exact cité ailleurs (« Open », « En test ») lors de la conversion.
_CASE_INSENSITIVE = ("workflow_order", "special_statuses", "board_columns")


def table_from_config(config: Dict[str, Any]) -> Tuple[Dict[str, Any], List[str]]:
    """Table construite à partir des anciennes clés (conversion d'un fichier existant) et la liste des
    clés qu'elle remplace. Ordre : workflow_order d'abord, puis les statuts dans l'ordre où le fichier les
    cite. status_mapping est fusionné dans les rôles (statut principal en tête)."""
    config = dict(config)
    roles: Dict[str, List[str]] = {}
    for role, status in (config.get("status_mapping") or {}).items():
        if status:
            roles.setdefault(str(role), []).append(str(status))
    for role, statuses in (config.get("status_aliases") or {}).items():
        for status in _as_list(statuses):
            if status not in roles.setdefault(str(role), []):
                roles[str(role)].append(status)
    if roles:
        config["status_aliases"] = roles

    exact: Dict[str, str] = {}
    for key in DERIVED_KEYS:
        if key in _CASE_INSENSITIVE or key == "status_mapping":
            continue
        value = config.get(key)
        for status in (_as_list(value) if isinstance(value, list) else
                       [s for v in (value or {}).values() for s in _as_list(v)] if isinstance(value, dict) else []):
            exact.setdefault(_match_key(status), status)
    canon = lambda status: exact.get(_match_key(status), status)
    if isinstance(config.get("workflow_order"), list):
        config["workflow_order"] = [canon(s) for s in config["workflow_order"]]
    if isinstance(config.get("special_statuses"), list):
        config["special_statuses"] = [canon(s) for s in config["special_statuses"]]
    if isinstance(config.get("board_columns"), dict):
        config["board_columns"] = {c: [canon(s) for s in _as_list(v)] for c, v in config["board_columns"].items()}

    table: Dict[str, Any] = {}
    for status in config.get("workflow_order") or []:
        table.setdefault(str(status), {})
    used = []
    for key in DERIVED_KEYS:
        if key == "status_mapping" or key not in config:
            continue
        value = config[key]
        if not _translatable(key, value):
            continue
        used.append(key)
        table = _apply(table, key, value)
    if "status_aliases" in used and "status_mapping" in config:
        used.append("status_mapping")
    return table, used
