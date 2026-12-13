"""
services/kpi_snapshots.py
=========================
Chiffres FIGÉS du rapport mensuel (ce qui a été présenté en comité).

Les indicateurs sont recalculés à chaque chargement et à chaque modification de
workflow.yaml : les chiffres d'un mois passé peuvent donc changer après coup
(correction de configuration, ticket modifié tardivement dans Jira). Une photo
enregistrée au moment du comité permet de retrouver exactement ce qui a été
présenté, et de voir de combien (et pourquoi) les chiffres ont bougé depuis.

Stockage : fichier JSON dans le dossier des données utilisateur (comme les
historiques de sprint), jamais dans le cache purgeable.
"""

from __future__ import annotations

import hashlib
import json
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

import pandas as pd

from services.paths import history_path

SNAPSHOTS_FILE = "kpi_snapshots.json"


def snapshots_path() -> Path:
    return history_path(SNAPSHOTS_FILE)


def _num(value: Any) -> Optional[float]:
    if value is None:
        return None
    try:
        f = float(value)
    except (TypeError, ValueError):
        return None
    return None if pd.isna(f) else round(f, 2)


def flatten_monthly_report(report: Dict[str, Any]) -> Dict[str, Optional[float]]:
    """Chiffres scalaires du rapport mensuel (services/monthly_report.py), à plat et nommés."""
    out: Dict[str, Optional[float]] = {}
    anos = report.get("anomalies") or {}
    out["Anomalies créées"] = _num(anos.get("creees"))
    out["Anomalies corrigées"] = _num(anos.get("corrigees"))
    out["Backlog d'anomalies en fin de mois"] = _num(anos.get("backlog_fin"))
    delais = anos.get("delais") or {}
    out["Délai de correction - médiane (j)"] = _num(delais.get("mediane"))
    out["Délai de correction - P85 (j)"] = _num(delais.get("p85"))
    out["Délai de correction - moyenne (j)"] = _num(delais.get("moyenne"))
    par_prio = anos.get("par_priorite")
    if isinstance(par_prio, pd.DataFrame) and not par_prio.empty:
        label_col = par_prio.columns[0]
        for _, row in par_prio.iterrows():
            for col in ("Médiane (j)", "Nb anomalies"):
                if col in par_prio.columns:
                    out[f"Délai de correction {row[label_col]} - {col}"] = _num(row[col])
    overdue = report.get("ouvertes_en_depassement")
    if isinstance(overdue, pd.DataFrame):
        out["Anomalies ouvertes en dépassement d'objectif"] = float(len(overdue))
    for sprint in report.get("sprints") or []:
        name = sprint.get("Sprint")
        for col in ("SP terminés", "Tickets terminés", "Jours-dev", "Célérité (pts/j-dev)"):
            out[f"{name} - {col}"] = _num(sprint.get(col))
    return out


def load_snapshots(path: Optional[Path] = None) -> List[Dict[str, Any]]:
    path = path or snapshots_path()
    if not path.exists():
        return []
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    return data if isinstance(data, list) else []


def save_snapshot(
    month: pd.Timestamp,
    metrics: Dict[str, Optional[float]],
    config: Dict[str, Any],
    version: str,
    comment: str = "",
    path: Optional[Path] = None,
    now: Optional[datetime] = None,
) -> Dict[str, Any]:
    """Ajoute une photo (on ne remplace jamais une photo existante : on en ajoute une)."""
    path = path or snapshots_path()
    snapshots = load_snapshots(path)
    config_fp = hashlib.sha256(json.dumps(config, sort_keys=True, default=str).encode("utf-8")).hexdigest()[:12]
    entry = {
        "mois": pd.Timestamp(month).strftime("%Y-%m"),
        "fige_le": (now or datetime.now()).strftime("%Y-%m-%d %H:%M"),
        "version_app": version,
        "empreinte_config": config_fp,
        "commentaire": comment,
        "chiffres": metrics,
    }
    snapshots.append(entry)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(snapshots, f, ensure_ascii=False, indent=2)
    tmp.replace(path)
    return entry


def snapshots_table(snapshots: List[Dict[str, Any]]) -> pd.DataFrame:
    return pd.DataFrame(
        [{"Mois": s.get("mois"), "Figé le": s.get("fige_le"), "Version": s.get("version_app"),
          "Commentaire": s.get("commentaire"), "Nb chiffres": len(s.get("chiffres") or {})} for s in snapshots],
        columns=["Mois", "Figé le", "Version", "Commentaire", "Nb chiffres"],
    )


def compare(frozen: Dict[str, Optional[float]], current: Dict[str, Optional[float]]) -> pd.DataFrame:
    """Chiffres figés vs recalculés aujourd'hui, écarts en premier."""
    rows = []
    for name in list(frozen) + [k for k in current if k not in frozen]:
        a, b = frozen.get(name), current.get(name)
        ecart = None if a is None or b is None else round(b - a, 2)
        changed = (a is None) != (b is None) or (ecart is not None and abs(ecart) > 1e-9)
        rows.append({"Indicateur": name, "Figé": a, "Recalculé aujourd'hui": b, "Écart": ecart,
                     "A changé": "oui" if changed else ""})
    table = pd.DataFrame(rows, columns=["Indicateur", "Figé", "Recalculé aujourd'hui", "Écart", "A changé"])
    return table.sort_values("A changé", ascending=False, kind="stable").reset_index(drop=True)
