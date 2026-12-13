"""
services/config_writer.py
=========================
Modifie config/workflow.yaml CLÉ PAR CLÉ, sans toucher au reste du fichier : commentaires, sections,
ordre et lignes vides sont conservés (le fichier est relu par des humains). Utilisé par l'assistant de
configuration (Administration) et par save_workflow_config.

Sécurités : le résultat est relu et doit donner EXACTEMENT la configuration attendue (sinon rien n'est
écrit) ; il passe les mêmes contrôles qu'au chargement ; l'ancienne version est sauvegardée dans le
dossier des données (workflow_backups/, les 20 dernières) ; écriture atomique.

Dans un bloc réécrit : les commentaires en fin de ligne des éléments conservés (« - 2027-03-29  # lundi
de Pâques ») et les lignes de commentaire internes sont gardés ; les commentaires AU-DESSUS de la clé ne
bougent pas.
"""

from __future__ import annotations

import re
from datetime import date, datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import yaml

from services.paths import app_data_dir

FLOW_ROW_KEYS = ("statuts",)   # dictionnaires écrits une ligne par entrée : « Statut: {nature: ..., ...} »
KEY_RE = re.compile(r"^([A-Za-z_][A-Za-z0-9_]*):(.*)$")
MAX_BACKUPS = 20


def _scalar(value: Any) -> str:
    """Valeur YAML sur une ligne (guillemets seulement si nécessaire)."""
    if isinstance(value, (date, datetime)):
        return value.isoformat()
    text = yaml.safe_dump(value, allow_unicode=True, default_flow_style=True, width=10_000,
                          sort_keys=False).strip()
    if text.endswith("\n..."):
        text = text[: -len("\n...")]
    return text.removesuffix("...").strip()


def _block_span(lines: List[str], key: str) -> Optional[Tuple[int, int]]:
    """(début, fin exclue) des lignes de la clé de premier niveau `key` : sa ligne et sa valeur (lignes
    indentées), sans les commentaires de colonne 0 qui suivent (ils introduisent la clé suivante)."""
    start = next((i for i, l in enumerate(lines) if KEY_RE.match(l) and KEY_RE.match(l).group(1) == key), None)
    if start is None:
        return None
    end = start + 1
    last_value = start
    while end < len(lines):
        line = lines[end]
        if line.strip() == "":
            end += 1
            continue
        if line[0] in " \t":          # ligne de valeur (ou commentaire interne indenté)
            last_value = end
            end += 1
            continue
        break                          # nouvelle clé ou commentaire de colonne 0
    return start, last_value + 1


def _comment_split(text: str) -> Tuple[str, str]:
    """(valeur, commentaire en fin de ligne) ; un « # » précédé d'un espace hors guillemets (ou en tête :
    « clé:   # commentaire », sans valeur sur la ligne)."""
    if text.startswith("#"):
        return "", text
    quote = None
    for i, ch in enumerate(text):
        if ch in "'\"":
            quote = None if quote == ch else (quote or ch)
        elif ch == "#" and quote is None and i > 0 and text[i - 1] in " \t":
            return text[:i].rstrip(), text[i:]
    return text.rstrip(), ""


def _old_comments(block: List[str]) -> Tuple[Dict[Tuple[Optional[str], str], str], List[str]]:
    """Commentaires en fin de ligne par (sous-clé, valeur) et lignes de commentaire internes du bloc."""
    item_comments: Dict[Tuple[Optional[str], str], str] = {}
    inner: List[str] = []
    sub = None
    for line in block[1:]:
        stripped = line.strip()
        if not stripped:
            continue
        if stripped.startswith("#"):
            inner.append(stripped)
            continue
        m_sub = re.match(r"^\s{1,4}([^\s-][^:]*):\s*(.*)$", line)
        if m_sub and not stripped.startswith("- "):
            sub = m_sub.group(1).strip()
            value, comment = _comment_split(m_sub.group(2))
            if value and comment:
                item_comments[(sub, "=" + value)] = comment
            continue
        if stripped.startswith("- "):
            value, comment = _comment_split(stripped[2:])
            if comment:
                try:
                    parsed = yaml.safe_load(value)
                except yaml.YAMLError:
                    continue
                item_comments[(sub, _scalar(parsed))] = comment
    return item_comments, inner


def _render(key: str, value: Any, old_block: Optional[List[str]] = None) -> List[str]:
    comments, inner = _old_comments(old_block) if old_block else ({}, [])
    with_comment = lambda text, sub, item: f"{text}  {comments[(sub, item)]}" if (sub, item) in comments else text
    if isinstance(value, list):
        if not value:
            return [f"{key}: []"]
        return [f"{key}:"] + [f"  {c}" for c in inner] + [
            with_comment(f"  - {_scalar(v)}", None, _scalar(v)) for v in value]
    if isinstance(value, dict):
        if not value:
            return [f"{key}: {{}}"]
        out = [f"{key}:"] + [f"  {c}" for c in inner]
        for sub, sub_value in value.items():
            if isinstance(sub_value, list):
                if not sub_value:
                    out.append(f"  {sub}: []")
                    continue
                out.append(f"  {sub}:")
                out += [with_comment(f"    - {_scalar(v)}", str(sub), _scalar(v)) for v in sub_value]
            elif isinstance(sub_value, dict) and key in FLOW_ROW_KEYS:   # une ligne par statut
                out.append(with_comment(f"  {sub}: {_scalar(sub_value)}", str(sub), "=" + _scalar(sub_value)))
            elif isinstance(sub_value, dict):
                out.append(f"  {sub}:")
                out += [f"    {k}: {_scalar(v)}" for k, v in sub_value.items()]
            else:
                out.append(with_comment(f"  {sub}: {_scalar(sub_value)}", str(sub), "=" + _scalar(sub_value)))
        return out
    return [f"{key}: {_scalar(value)}"]


ITEM_RE = re.compile(r"^(\s*)- (.*)$")
SUB_RE = re.compile(r"^(\s+)([^\s#-][^:]*):\s*(.*)$")


def _flow_line(text: str) -> Any:
    """Valeur d'une ligne « Statut: {…} » (commentaire de fin retiré) ; None si illisible."""
    value, _ = _comment_split(text.strip())
    try:
        return yaml.safe_load(value) if value else None
    except yaml.YAMLError:
        return None


def _item_value(line: str) -> Any:
    m = ITEM_RE.match(line)
    value, _ = _comment_split(m.group(2))
    return yaml.safe_load(value)


def _same(a: Any, b: Any) -> bool:
    return _scalar(a) == _scalar(b)


def ordered(old: Any, new: Any) -> Any:
    """Liste `new` dans l'ordre du fichier : éléments conservés à leur place, nouveaux à la fin."""
    if not isinstance(old, list) or not isinstance(new, list):
        return new
    kept = [x for x in old if any(_same(x, y) for y in new)]
    return kept + [y for y in new if not any(_same(y, x) for x in old)]


def _edit_list(block: List[str], start: int, end: int, indent: str, old: list, new: list) -> Optional[List[str]]:
    """Lignes block[start:end] (éléments d'une liste) éditées en place : éléments retirés supprimés avec
    leur commentaire de fin de ligne, nouveaux ajoutés après le dernier élément. None si non reconnu."""
    lines = block[start:end]
    items = [i for i, l in enumerate(lines) if ITEM_RE.match(l) and ITEM_RE.match(l).group(1) == indent]
    try:
        values = [_item_value(lines[i]) for i in items]
    except yaml.YAMLError:
        return None
    if len(values) != len(old) or any(not _same(a, b) for a, b in zip(values, old)):
        return None
    keep = [i for i, v in zip(items, values) if any(_same(v, n) for n in new)]
    drop = set(items) - set(keep)
    added = [f"{indent}- {_scalar(n)}" for n in new if not any(_same(n, v) for v in values)]
    anchor = keep[-1] if keep else (items[-1] if items else len(lines) - 1)   # ajout après ce rang
    out = []
    for i, line in enumerate(lines):
        if i not in drop:
            out.append(line)
        if i == anchor:
            out += added
    return out


def _edit_block(block: List[str], old: Any, new: Any) -> Optional[List[str]]:
    """Bloc d'une clé de premier niveau édité au plus près (listes et dictionnaires de listes / valeurs) ;
    None pour un cas non reconnu (le bloc est alors réécrit entièrement)."""
    head = KEY_RE.match(block[0])
    inline_value, inline_comment = _comment_split(head.group(2).strip())
    if not isinstance(new, (list, dict)) and not isinstance(old, (list, dict)):
        return [f"{head.group(1)}: {_scalar(new)}" + (f"  {inline_comment}" if inline_comment else "")]
    if inline_value:                    # valeur sur la ligne de la clé ([], {}, flux) : réécriture
        return None
    if isinstance(old, list) and isinstance(new, list) and new:
        items = [l for l in block[1:] if ITEM_RE.match(l)]
        if not items:
            return None
        indent = ITEM_RE.match(items[0]).group(1)
        body = _edit_list(block, 1, len(block), indent, old, new)
        return None if body is None else [block[0]] + body
    if isinstance(old, dict) and isinstance(new, dict) and new:
        out = [block[0]]
        subs = [i for i, l in enumerate(block) if i and SUB_RE.match(l) and not l.strip().startswith("#")]
        if not subs:
            return None
        sub_indent = SUB_RE.match(block[subs[0]]).group(1)
        subs = [i for i in subs if SUB_RE.match(block[i]).group(1) == sub_indent]
        out += block[1:subs[0]]
        seen = set()
        for n, i in enumerate(subs):
            stop = subs[n + 1] if n + 1 < len(subs) else len(block)
            name = SUB_RE.match(block[i]).group(2).strip()
            key = next((k for k in old if str(k) == name), None)
            if key is None:
                return None
            seen.add(key)
            if key not in new:
                continue                 # sous-clé retirée : ses lignes disparaissent
            ov, nv = old[key], new[key]
            if _scalar(ov) == _scalar(nv) and not isinstance(nv, (list, dict)) or ov == nv:
                out += block[i:stop]
                continue
            if isinstance(ov, list) and isinstance(nv, list) and nv and not SUB_RE.match(block[i]).group(3):
                deeper = [l for l in block[i + 1:stop] if ITEM_RE.match(l)]
                if not deeper:
                    return None
                body = _edit_list(block, i + 1, stop, ITEM_RE.match(deeper[0]).group(1), ov, nv)
                if body is None:
                    return None
                out += [block[i]] + body
            elif isinstance(nv, dict) and isinstance(ov, (dict, type(None))) and head.group(1) in FLOW_ROW_KEYS \
                    and _flow_line(SUB_RE.match(block[i]).group(3)) == (ov or {}) \
                    and not any(l.strip() and not l.strip().startswith("#") for l in block[i + 1:stop]):
                _, comment = _comment_split(SUB_RE.match(block[i]).group(3))
                out += [f"{sub_indent}{name}: {_scalar(nv)}" + (f"  {comment}" if comment else "")] + block[i + 1:stop]
            elif not isinstance(nv, (list, dict)) and not isinstance(ov, (list, dict)):
                _, comment = _comment_split(SUB_RE.match(block[i]).group(3))
                out += [f"{sub_indent}{name}: {_scalar(nv)}" + (f"  {comment}" if comment else "")] + block[i + 1:stop]
            else:
                return None
        for key, nv in new.items():
            if key not in seen:
                if isinstance(nv, dict) and head.group(1) in FLOW_ROW_KEYS:
                    out.append(f"{sub_indent}{key}: {_scalar(nv)}")
                    continue
                out += [f"{sub_indent}{line}" for line in _render(str(key), nv)]   # nouvelle sous-clé
        while len(out) > 1 and out[-1].strip() == "":
            out.pop()
        return out
    return None


def apply_updates(text: str, updates: Dict[str, Any]) -> str:
    """Nouveau texte du fichier : chaque clé de `updates` réécrite à sa place (None = clé retirée) ; une
    clé absente est ajoutée à la fin. Lève ValueError si le résultat ne relit pas la config attendue."""
    lines = text.split("\n")
    current = yaml.safe_load(text) or {}
    updates = {k: (ordered(current.get(k), v) if v is not None else None) for k, v in updates.items()}
    for key, value in updates.items():
        span = _block_span(lines, key)
        if value is None:
            if span:
                lines[span[0]:span[1]] = []
            continue
        if span and current.get(key) == value:
            continue                      # inchangée : le bloc n'est pas touché
        if span:
            block = lines[span[0]:span[1]]
            edited = _edit_block(block, current.get(key), value)
            lines[span[0]:span[1]] = edited if edited is not None else _render(key, value, block)
        else:
            while lines and lines[-1].strip() == "":
                lines.pop()
            lines += ["", "# Ajouté par l'assistant de configuration (Administration)."] + _render(key, value) + [""]
    new_text = "\n".join(lines)
    expected = dict(current)
    for key, value in updates.items():
        if value is None:
            expected.pop(key, None)
        else:
            expected[key] = value
    if (yaml.safe_load(new_text) or {}) != expected:
        raise ValueError("la réécriture ne relit pas la configuration attendue : rien n'a été enregistré")
    return new_text


def backup_dir() -> Path:
    from services.workflow_config import CONFIG_PATH
    data = app_data_dir()
    return (data / "workflow_backups") if data else (CONFIG_PATH.parent / "workflow_backups")


def save_config_updates(updates: Dict[str, Any], path: Optional[Path] = None) -> Optional[Path]:
    """Applique `updates` à workflow.yaml (sauvegarde de l'ancienne version) ; renvoie le chemin de la
    sauvegarde. Lève ValueError / WorkflowConfigError sans rien écrire si le résultat est invalide."""
    from services.workflow_config import CONFIG_PATH, validate_structure, validate_values
    from services.status_table import translate_updates
    path = path or CONFIG_PATH
    text = path.read_text(encoding="utf-8")
    # Table « statuts » : une liste déduite modifiée (backlog_statuses...) devient une modification de la table.
    updates = translate_updates(yaml.safe_load(text) or {}, updates)
    if not updates:
        return None
    new_text = apply_updates(text, updates)
    new_config = yaml.safe_load(new_text) or {}
    validate_values(new_config)
    validate_structure(new_config)
    folder = backup_dir()
    folder.mkdir(parents=True, exist_ok=True)
    backup = folder / f"workflow-{datetime.now().strftime('%Y%m%d-%H%M%S-%f')}.yaml"
    backup.write_text(text, encoding="utf-8")
    for old in sorted(folder.glob("workflow-*.yaml"))[:-MAX_BACKUPS]:
        old.unlink(missing_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(new_text, encoding="utf-8")
    tmp.replace(path)
    return backup
