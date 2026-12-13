"""
services/anomalies.py
======================
Indicateurs propres aux anomalies :

- Délai de correction : de « prête à être traitée » (Go pour Dev sur LIMU,
  Validée pour correction sur LIVE...) jusqu'à « terminée » — médiane, P85 et
  tendance dans le temps ;
- Backlog des anomalies par environnement : anomalies ouvertes aujourd'hui, et
  évolution du backlog dans le temps.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional

import numpy as np
import pandas as pd

from services.flow import period_start
from services.metrics import split_multivalue
from services.jira_fields import now_local

NON_RENSEIGNE = "Non renseigné"
# Date du premier statut « terminé » (closing_statuses) d'une anomalie : plus fiable que « Date
# fermeture » quand le statut terminé du projet n'alimente pas la date de résolution Jira (ex. « Validée »).
DONE_DATE_COL = "Date terminé (anomalie)"
DELIVERY_DATE_COL = "Date livraison (anomalie)"


def select_anomalies(df: pd.DataFrame, config: Dict[str, Any]) -> pd.DataFrame:
    """Anomalies du DataFrame (groupe de type « anomaly », sinon types listés dans issue_types.anomaly)."""
    if df.empty:
        return df.copy()
    if "Type Groupe" in df.columns and (df["Type Groupe"] == "anomaly").any():
        return df[df["Type Groupe"] == "anomaly"].copy()
    anomaly_types = (config.get("issue_types") or {}).get("anomaly", ["Bug", "Anomalie"])
    return df[df["Type"].isin(anomaly_types)].copy()


def filter_anomalies(
    anomalies: pd.DataFrame, priorities: Optional[List[str]] = None, environments: Optional[List[str]] = None
) -> pd.DataFrame:
    """
    Filtre combiné (ET) sur la priorité ACTUELLE et l'environnement. `None` = pas de filtre sur ce critère ;
    liste vide = aucune anomalie. Une anomalie constatée dans PLUSIEURS environnements est retenue dès que
    l'un d'eux est sélectionné ; sans environnement, elle correspond à « Non renseigné ».
    """
    out = anomalies
    if priorities is not None and "Priorité" in out.columns:
        out = out[out["Priorité"].fillna(NON_RENSEIGNE).isin(priorities)]
    if environments is not None and "Environnement" in out.columns:
        wanted = set(environments)
        out = out[out["Environnement"].map(lambda v: bool(set(split_multivalue(v) or [NON_RENSEIGNE]) & wanted))]
    elif environments is not None:
        out = out if NON_RENSEIGNE in set(environments) else out.iloc[0:0]
    return out.copy()


def list_environments(anomalies: pd.DataFrame) -> List[str]:
    """Environnements présents (triés), « Non renseigné » en dernier s'il y a des anomalies sans environnement."""
    if anomalies.empty or "Environnement" not in anomalies.columns:
        return []
    found = set()
    missing = False
    for v in anomalies["Environnement"]:
        values = split_multivalue(v)
        if values:
            found |= set(values)
        else:
            missing = True
    return sorted(found) + ([NON_RENSEIGNE] if missing else [])


# ---------------------------------------------------------------------
# Délai de correction
# ---------------------------------------------------------------------
def compute_fix_delay_summary(anomalies: pd.DataFrame, value_col: str = "Délai de correction (j)") -> Dict[str, Any]:
    """Médiane / P85 / moyenne d'une mesure de délai (par défaut le délai de correction) et nombre
    d'anomalies concernées, TOUTES priorités confondues ({} si aucune)."""
    if anomalies.empty or value_col not in anomalies.columns:
        return {}
    values = pd.to_numeric(anomalies[value_col], errors="coerce").dropna()
    if values.empty:
        return {}
    return {
        "nb": int(len(values)),
        "mediane": round(float(values.median()), 2),
        "p85": round(float(values.quantile(0.85)), 2),
        "moyenne": round(float(values.mean()), 2),
    }


def compute_fix_delay_by_group(
    anomalies: pd.DataFrame, group_col: str = "Projet", value_col: str = "Délai de correction (j)"
) -> pd.DataFrame:
    """Délai (par défaut de correction) par projet ou autre colonne : nombre, médiane, moyenne, P85."""
    columns = [group_col, "Nb anomalies", "Médiane (j)", "Moyenne (j)", "P85 (j)"]
    if anomalies.empty or value_col not in anomalies.columns or group_col not in anomalies.columns:
        return pd.DataFrame(columns=columns)
    valid = anomalies.dropna(subset=[value_col])
    rows = []
    for key, group in valid.groupby(group_col):
        values = group[value_col]
        rows.append(
            {
                group_col: key,
                "Nb anomalies": int(len(values)),
                "Médiane (j)": round(float(values.median()), 2),
                "Moyenne (j)": round(float(values.mean()), 2),
                "P85 (j)": round(float(values.quantile(0.85)), 2),
            }
        )
    return pd.DataFrame(rows, columns=columns).sort_values("Nb anomalies", ascending=False).reset_index(drop=True)


def compute_fix_delay_trend(
    anomalies: pd.DataFrame,
    freq: str = "ME",
    min_tickets: int = 3,
    value_col: str = "Délai de correction (j)",
    date_col: str = DONE_DATE_COL,
    keep_small: bool = False,
) -> pd.DataFrame:
    """
    Délai (par défaut de correction) par période de FERMETURE (`date_col` : date de livraison pour les
    mesures « livraison ») : médiane, P85, moyenne et nombre d'anomalies, toutes priorités confondues.
    Les périodes avec moins de `min_tickets` anomalies sont écartées (une médiane sur 1 ou 2 valeurs ne
    dit rien) ; avec `keep_small`, elles sont gardées (et les périodes vides ajoutées) avec des valeurs
    vides et leur nombre d'anomalies : le graphique montre alors un TROU au lieu de relier deux points
    éloignés comme si les périodes intermédiaires existaient.
    """
    columns = ["Période", "Médiane (j)", "P85 (j)", "Moyenne (j)", "Nb anomalies"]
    needed = {value_col, date_col}
    if anomalies.empty or not needed <= set(anomalies.columns):
        return pd.DataFrame(columns=columns)
    valid = anomalies.dropna(subset=list(needed)).copy()
    if valid.empty:
        return pd.DataFrame(columns=columns)
    valid[date_col] = pd.to_datetime(valid[date_col])
    rows = []
    for periode, group in valid.groupby(pd.Grouper(key=date_col, freq=freq)):
        if len(group) < min_tickets:
            if keep_small:
                rows.append({"Période": period_start(periode, freq), "Médiane (j)": None, "P85 (j)": None,
                             "Moyenne (j)": None, "Nb anomalies": int(len(group))})
            continue
        values = group[value_col]
        rows.append(
            {
                "Période": period_start(periode, freq),
                "Médiane (j)": round(float(values.median()), 2),
                "P85 (j)": round(float(values.quantile(0.85)), 2),
                "Moyenne (j)": round(float(values.mean()), 2),
                "Nb anomalies": int(len(values)),
            }
        )
    return pd.DataFrame(rows, columns=columns)


PRIORITY_DELAY_COL = "Délai depuis la priorité (j)"


def compute_priority_delay_by_priority(anomalies: pd.DataFrame, value_col: str = PRIORITY_DELAY_COL) -> pd.DataFrame:
    """
    Par priorité ACTUELLE : délai entre le dernier passage à cette priorité et le statut terminé
    (tous environnements confondus). Colonnes : Priorité, Nb anomalies, Médiane (j), P85 (j), Moyenne (j).
    """
    columns = ["Priorité", "Nb anomalies", "Médiane (j)", "Moyenne (j)", "P85 (j)"]
    if anomalies.empty or value_col not in anomalies.columns or "Priorité" not in anomalies.columns:
        return pd.DataFrame(columns=columns)
    valid = anomalies.dropna(subset=[value_col]).copy()
    if valid.empty:
        return pd.DataFrame(columns=columns)
    valid["Priorité"] = valid["Priorité"].fillna(NON_RENSEIGNE)
    rows = []
    for key, group in valid.groupby("Priorité"):
        v = group[value_col]
        rows.append({"Priorité": key, "Nb anomalies": int(len(v)), "Médiane (j)": round(float(v.median()), 2),
                     "Moyenne (j)": round(float(v.mean()), 2), "P85 (j)": round(float(v.quantile(0.85)), 2)})
    return pd.DataFrame(rows, columns=columns).sort_values("Nb anomalies", ascending=False).reset_index(drop=True)


def compute_priority_delay_trend(
    anomalies: pd.DataFrame, priority: Optional[str] = None, freq: str = "ME", min_tickets: int = 3
) -> pd.DataFrame:
    """Tendance (par période de fermeture) du délai depuis la priorité, pour une priorité ou toutes (None)."""
    if anomalies.empty or "Priorité" not in anomalies.columns:
        return compute_fix_delay_trend(pd.DataFrame(), freq, min_tickets)
    subset = anomalies if priority is None else anomalies[anomalies["Priorité"] == priority]
    if PRIORITY_DELAY_COL not in subset.columns:
        return compute_fix_delay_trend(pd.DataFrame(), freq, min_tickets)
    renamed = subset.assign(**{"Délai de correction (j)": subset[PRIORITY_DELAY_COL]})
    return compute_fix_delay_trend(renamed, freq=freq, min_tickets=min_tickets)


READY_DELAY_COL = "Délai de correction (j)"


def common_delay_population(anomalies: pd.DataFrame) -> pd.DataFrame:
    """Anomalies ayant LES DEUX délais (« prête » -> terminée ET dernier passage à la priorité -> terminée)."""
    if anomalies.empty or not {READY_DELAY_COL, PRIORITY_DELAY_COL} <= set(anomalies.columns):
        return anomalies.iloc[0:0].copy()
    return anomalies.dropna(subset=[READY_DELAY_COL, PRIORITY_DELAY_COL]).copy()


def explain_population_gap(anomalies: pd.DataFrame) -> Dict[str, int]:
    """
    Pourquoi les deux mesures ne portent pas sur les mêmes anomalies : `seulement_pretes` = délai « prête » mais pas
    de délai depuis la priorité (priorité changée APRÈS la fermeture) ; `seulement_priorite` = l'inverse (cas rare) ; `communes` = les deux.
    """
    if anomalies.empty or not {READY_DELAY_COL, PRIORITY_DELAY_COL} <= set(anomalies.columns):
        return {"communes": 0, "seulement_pretes": 0, "seulement_priorite": 0}
    a, b = anomalies[READY_DELAY_COL].notna(), anomalies[PRIORITY_DELAY_COL].notna()
    return {"communes": int((a & b).sum()), "seulement_pretes": int((a & ~b).sum()), "seulement_priorite": int((~a & b).sum())}


def compute_measure_comparison(anomalies: pd.DataFrame) -> pd.DataFrame:
    """
    Les deux mesures côte à côte, sur les MÊMES anomalies (celles qui ont les deux), par priorité + ligne « Toutes ».
    Colonnes : Priorité, Anomalies, Médiane « prête » (j), Médiane priorité (j), Écart médian (j), Moyenne « prête » (j),
    Moyenne priorité (j), Écart moyen (j). Écart = priorité − « prête » (≤ 0 : la mesure depuis la priorité part au plus tard de « prête »).
    """
    columns = ["Priorité", "Anomalies", "Médiane « prête » (j)", "Médiane priorité (j)", "Écart médian (j)",
               "Moyenne « prête » (j)", "Moyenne priorité (j)", "Écart moyen (j)"]
    common = common_delay_population(anomalies)
    if common.empty:
        return pd.DataFrame(columns=columns)
    common["Priorité"] = common["Priorité"].fillna(NON_RENSEIGNE) if "Priorité" in common.columns else NON_RENSEIGNE

    def row(label: str, g: pd.DataFrame) -> Dict[str, Any]:
        a, b = g[READY_DELAY_COL], g[PRIORITY_DELAY_COL]
        return {"Priorité": label, "Anomalies": int(len(g)),
                "Médiane « prête » (j)": round(float(a.median()), 2), "Médiane priorité (j)": round(float(b.median()), 2),
                "Écart médian (j)": round(float(b.median() - a.median()), 2),
                "Moyenne « prête » (j)": round(float(a.mean()), 2), "Moyenne priorité (j)": round(float(b.mean()), 2),
                "Écart moyen (j)": round(float(b.mean() - a.mean()), 2)}

    rows = [row(k, g) for k, g in sorted(common.groupby("Priorité"), key=lambda kv: -len(kv[1]))]
    rows.append(row("Toutes", common))
    return pd.DataFrame(rows, columns=columns)


def compute_delay_by_period_and_priority(
    anomalies: pd.DataFrame,
    value_col: str = "Délai de correction (j)",
    freq: str = "ME",
    min_tickets: int = 2,
    date_col: str = DONE_DATE_COL,
) -> pd.DataFrame:
    """
    Médiane / P85 / nombre par période de FERMETURE ET par priorité, pour la colonne de délai
    `value_col` (« Délai de correction (j) » ou « Délai depuis la priorité (j) »).
    Colonnes : Période, Priorité, Médiane (j), P85 (j), Nb anomalies. Les points avec moins de
    `min_tickets` anomalies sont écartés.
    """
    columns = ["Période", "Priorité", "Médiane (j)", "Moyenne (j)", "P85 (j)", "Nb anomalies"]
    needed = {value_col, date_col, "Priorité"}
    if anomalies.empty or not needed <= set(anomalies.columns):
        return pd.DataFrame(columns=columns)
    valid = anomalies.dropna(subset=[value_col, date_col]).copy()
    if valid.empty:
        return pd.DataFrame(columns=columns)
    valid["Priorité"] = valid["Priorité"].fillna(NON_RENSEIGNE)
    valid[date_col] = pd.to_datetime(valid[date_col])
    rows = []
    for (periode, prio), group in valid.groupby([pd.Grouper(key=date_col, freq=freq), "Priorité"]):
        if len(group) < min_tickets:
            continue
        v = group[value_col]
        rows.append({"Période": period_start(periode, freq), "Priorité": prio,
                     "Médiane (j)": round(float(v.median()), 2), "Moyenne (j)": round(float(v.mean()), 2),
                     "P85 (j)": round(float(v.quantile(0.85)), 2), "Nb anomalies": int(len(v))})
    return pd.DataFrame(rows, columns=columns).sort_values(["Période", "Priorité"]).reset_index(drop=True)


def compute_created_vs_fixed(
    anomalies: pd.DataFrame, freq: str = "ME", split_by: Optional[str] = None, now: Optional[pd.Timestamp] = None
) -> pd.DataFrame:
    """
    Volume d'anomalies créées et corrigées par période (créées = date de création ; corrigées =
    premier statut terminé, à défaut date de fermeture), éventuellement découpé par `split_by`
    ("Priorité", "Projet", "Environnement"... ; une anomalie multi-environnements compte dans chacun).
    Colonnes : Période, [Groupe], Créées, Corrigées, Solde. Toutes les périodes entre la première et
    la dernière date sont présentes (zéro si aucune), pour une courbe sans trou.
    """
    columns = ["Période"] + (["Groupe"] if split_by else []) + ["Créées", "Corrigées", "Solde"]
    if anomalies.empty:
        return pd.DataFrame(columns=columns)
    df = explode_environments(anomalies) if split_by == "Environnement" else anomalies.copy()
    if split_by:
        if split_by not in df.columns:
            df[split_by] = NON_RENSEIGNE
        df["Groupe"] = df[split_by].fillna(NON_RENSEIGNE).astype(str)
    done = pd.to_datetime(df[DONE_DATE_COL], errors="coerce") if DONE_DATE_COL in df.columns else pd.Series(pd.NaT, index=df.index)
    if "Date fermeture" in df.columns:
        done = done.fillna(pd.to_datetime(df["Date fermeture"], errors="coerce"))
    df["_created"] = pd.to_datetime(df["Date création"], errors="coerce").dt.tz_localize(None) if "Date création" in df.columns else pd.NaT
    df["_done"] = done.dt.tz_localize(None) if getattr(done.dt, "tz", None) is not None else done

    def _count(col: str) -> pd.DataFrame:
        sub = df.dropna(subset=[col])
        keys = [pd.Grouper(key=col, freq=freq)] + (["Groupe"] if split_by else [])
        out = sub.groupby(keys).size().rename("n").reset_index().rename(columns={col: "_p"})
        return out

    created, fixed = _count("_created"), _count("_done")
    if created.empty and fixed.empty:
        return pd.DataFrame(columns=columns)
    merge_keys = ["_p"] + (["Groupe"] if split_by else [])
    merged = created.merge(fixed, on=merge_keys, how="outer", suffixes=("_c", "_f")).fillna({"n_c": 0, "n_f": 0})
    merged["Créées"], merged["Corrigées"] = merged["n_c"].astype(int), merged["n_f"].astype(int)
    merged["Solde"] = merged["Créées"] - merged["Corrigées"]
    merged["Période"] = merged["_p"].map(lambda d: period_start(d, freq))
    out = merged[columns]
    # Périodes sans aucune anomalie : zéro (pas de trou dans la courbe)
    all_periods = sorted({period_start(d, freq) for d in pd.date_range(merged["_p"].min(), merged["_p"].max(), freq=freq)})
    keys = ["Période"] + (["Groupe"] if split_by else [])
    if split_by:
        full = pd.MultiIndex.from_product([all_periods, sorted(out["Groupe"].unique())], names=keys).to_frame(index=False)
    else:
        full = pd.DataFrame({"Période": all_periods})
    out = full.merge(out, on=keys, how="left").fillna({"Créées": 0, "Corrigées": 0, "Solde": 0})
    for c in ("Créées", "Corrigées", "Solde"):
        out[c] = out[c].astype(int)
    return out[columns].sort_values(["Période"] + (["Groupe"] if split_by else [])).reset_index(drop=True)


# ---------------------------------------------------------------------
# Qualité des données, exclusions, objectifs de délai
# ---------------------------------------------------------------------
def _norm(value: Any) -> str:
    return str(value).strip().lower()


def compute_data_quality(anomalies: pd.DataFrame, config: Dict[str, Any]) -> pd.DataFrame:
    """
    Contrôle de cohérence par projet : combien d'anomalies ont un environnement, une sévérité, une
    version détectée, une date « prête », et combien de terminées ont été EXCLUES du délai de
    correction faute de passage par le statut « prête ».
    """
    columns = ["Projet", "Anomalies", "Terminées", "Avec environnement (%)", "Avec sévérité (%)",
               "Avec version détectée (%)", "Passées par « prête » (%)", "Terminées sans « prête »",
               "dont exclues du délai"]
    if anomalies.empty:
        return pd.DataFrame(columns=columns)
    done_statuses = set(config.get("closing_statuses") or [])
    rows = []
    for projet, g in anomalies.groupby(anomalies["Projet"].fillna(NON_RENSEIGNE)):
        n = len(g)
        done = g["Statut"].isin(done_statuses) | g.get(DONE_DATE_COL, pd.Series(pd.NaT, index=g.index)).notna()
        def pct(col):
            if col not in g.columns:
                return None
            return round(float(g[col].map(lambda v: bool(split_multivalue(v)) if isinstance(v, (str, list)) else pd.notna(v)).mean()) * 100, 0)
        # VRAI passage par le statut « prête » : avec anomaly_delay_fallback_to_dev_start, la colonne
        # « Date prête pour correction » contient aussi le début du dev (repli) ; on s'appuie donc sur
        # l'origine du départ quand elle est connue.
        if "Départ du délai de correction" in g.columns:
            ready = g["Départ du délai de correction"].eq("Prête")
        elif "Date prête pour correction" in g.columns:
            ready = g["Date prête pour correction"].notna()
        else:
            ready = pd.Series(False, index=g.index)
        has_delay = g["Délai de correction (j)"].notna() if "Délai de correction (j)" in g.columns \
            else pd.Series(False, index=g.index)
        rows.append({
            "Projet": projet, "Anomalies": n, "Terminées": int(done.sum()),
            "Avec environnement (%)": pct("Environnement"), "Avec sévérité (%)": pct("Sévérité"),
            "Avec version détectée (%)": pct("Version détectée"),
            "Passées par « prête » (%)": round(float(ready.mean()) * 100, 0),
            "Terminées sans « prête »": int((done & ~ready).sum()),
            "dont exclues du délai": int((done & ~ready & ~has_delay).sum()),
        })
    return pd.DataFrame(rows, columns=columns).sort_values("Anomalies", ascending=False).reset_index(drop=True)


def compute_unclassified_statuses(anomalies: pd.DataFrame, config: Dict[str, Any]) -> pd.DataFrame:
    """
    Statuts portés par les anomalies qui ne figurent dans AUCUNE liste du workflow (backlog, actifs,
    terminés, annulés, suspendus, « prête ») : à classer, notamment dans `active_statuses`.
    Colonnes : Statut, Projet, Nombre.
    """
    columns = ["Statut", "Projet", "Nombre"]
    if anomalies.empty or "Statut" not in anomalies.columns:
        return pd.DataFrame(columns=columns)
    known = set()
    for key in ("backlog_statuses", "active_statuses", "closing_statuses", "cancelled_statuses",
                "suspended_statuses", "final_closing_statuses"):
        known |= {_norm(x) for x in (config.get(key) or [])}
    for ready in (config.get("anomaly_ready_status") or {}).values():
        known |= {_norm(x) for x in (ready or [])}
    unknown = anomalies[~anomalies["Statut"].map(_norm).isin(known)]
    if unknown.empty:
        return pd.DataFrame(columns=columns)
    out = unknown.groupby(["Statut", "Projet"]).size().reset_index(name="Nombre")
    return out.sort_values("Nombre", ascending=False).reset_index(drop=True)


def compute_excluded_from_fix_delay(anomalies: pd.DataFrame, config: Dict[str, Any]) -> Dict[str, int]:
    """Anomalies terminées / dont le délai est calculé / exclues faute de statut « prête »."""
    if anomalies.empty:
        return {"terminees": 0, "avec_delai": 0, "exclues": 0, "repli": 0}
    done_statuses = set(config.get("closing_statuses") or [])
    done = anomalies["Statut"].isin(done_statuses) | (
        anomalies[DONE_DATE_COL].notna() if DONE_DATE_COL in anomalies.columns else False
    )
    has_delay = anomalies["Délai de correction (j)"].notna() if "Délai de correction (j)" in anomalies.columns else done & False
    repli = (
        int(((anomalies.get("Départ du délai de correction") == "Début dev (repli)") & has_delay).sum())
        if "Départ du délai de correction" in anomalies.columns else 0
    )
    return {"terminees": int(done.sum()), "avec_delai": int((done & has_delay).sum()),
            "exclues": int((done & ~has_delay).sum()), "repli": repli}


def _target_for(priority: Any, targets: Dict[str, float]) -> Optional[float]:
    lookup = {_norm(k): float(v) for k, v in (targets or {}).items()}
    return lookup.get(_norm(priority)) if priority is not None and not pd.isna(priority) else None


def compute_target_compliance(anomalies: pd.DataFrame, targets: Dict[str, float]) -> pd.DataFrame:
    """
    Par priorité ayant un objectif : part des anomalies corrigées dans les temps (délai de correction
    <= objectif). Colonnes : Priorité, Objectif (j), Corrigées, Dans les temps, Dans les temps (%).
    """
    columns = ["Priorité", "Objectif (j)", "Corrigées", "Dans les temps", "Dans les temps (%)"]
    if anomalies.empty or not targets or "Délai de correction (j)" not in anomalies.columns:
        return pd.DataFrame(columns=columns)
    valid = anomalies.dropna(subset=["Délai de correction (j)"])
    rows = []
    for prio, g in valid.groupby(valid["Priorité"].fillna(NON_RENSEIGNE)):
        target = _target_for(prio, targets)
        if target is None:
            continue
        ok = int((g["Délai de correction (j)"] <= target).sum())
        rows.append({"Priorité": prio, "Objectif (j)": target, "Corrigées": int(len(g)), "Dans les temps": ok,
                     "Dans les temps (%)": round(ok / len(g) * 100, 1)})
    return pd.DataFrame(rows, columns=columns).sort_values("Objectif (j)").reset_index(drop=True)


def compute_overdue_open(
    anomalies: pd.DataFrame, config: Dict[str, Any], targets: Dict[str, float], now: Optional[pd.Timestamp] = None
) -> pd.DataFrame:
    """
    Anomalies OUVERTES déjà au-delà de l'objectif de leur priorité. Âge = depuis le passage à « prête »
    (à défaut, depuis la création). Colonnes : Ticket, Résumé, Priorité, Statut, Âge (j), Objectif (j), Dépassement (j).
    """
    columns = ["Ticket", "Résumé", "Priorité", "Statut", "Âge (j)", "Objectif (j)", "Dépassement (j)"]
    opened = open_anomalies(anomalies, config)
    if opened.empty or not targets:
        return pd.DataFrame(columns=columns)
    now = now_local() if now is None else pd.Timestamp(now)
    start = pd.to_datetime(opened.get("Date prête pour correction"), errors="coerce")
    created = pd.to_datetime(opened["Date création"], errors="coerce")
    start = start.fillna(created)
    start = start.dt.tz_localize(None) if getattr(start.dt, "tz", None) is not None else start
    age = (now - start).dt.total_seconds() / 86400
    rows = []
    for idx, row in opened.iterrows():
        target = _target_for(row.get("Priorité"), targets)
        if target is None or pd.isna(age[idx]) or age[idx] <= target:
            continue
        rows.append({"Ticket": row.get("Ticket"), "Résumé": row.get("Résumé"), "Priorité": row.get("Priorité"),
                     "Statut": row.get("Statut"), "Âge (j)": round(float(age[idx]), 1), "Objectif (j)": target,
                     "Dépassement (j)": round(float(age[idx]) - target, 1)})
    return pd.DataFrame(rows, columns=columns).sort_values("Dépassement (j)", ascending=False).reset_index(drop=True)


AGE_BUCKETS = [("< 7 j", 0, 7), ("7-30 j", 7, 30), ("30-90 j", 30, 90), ("> 90 j", 90, float("inf"))]


def compute_backlog_age_by_priority(
    anomalies: pd.DataFrame, config: Dict[str, Any], now: Optional[pd.Timestamp] = None
) -> pd.DataFrame:
    """
    Anomalies ouvertes par priorité ET tranche d'âge (depuis la création). Colonnes :
    Priorité, Tranche d'âge, Nombre. Voir compute_backlog_age_summary pour médiane / max.
    """
    columns = ["Priorité", "Tranche d'âge", "Nombre"]
    opened = open_anomalies(anomalies, config)
    if opened.empty:
        return pd.DataFrame(columns=columns)
    now = now_local() if now is None else pd.Timestamp(now)
    created = pd.to_datetime(opened["Date création"], errors="coerce")
    created = created.dt.tz_localize(None) if getattr(created.dt, "tz", None) is not None else created
    opened = opened.assign(_age=(now - created).dt.total_seconds() / 86400,
                           Priorité=opened["Priorité"].fillna(NON_RENSEIGNE)).dropna(subset=["_age"])
    rows = []
    for prio, g in opened.groupby("Priorité"):
        for label, lo, hi in AGE_BUCKETS:
            rows.append({"Priorité": prio, "Tranche d'âge": label, "Nombre": int(((g["_age"] >= lo) & (g["_age"] < hi)).sum())})
    return pd.DataFrame(rows, columns=columns)


def compute_backlog_age_summary(
    anomalies: pd.DataFrame, config: Dict[str, Any], now: Optional[pd.Timestamp] = None
) -> pd.DataFrame:
    """Par priorité : anomalies ouvertes, âge médian, âge maximum et plus ancienne."""
    columns = ["Priorité", "Anomalies ouvertes", "Âge médian (j)", "Âge max (j)", "Plus ancienne"]
    opened = open_anomalies(anomalies, config)
    if opened.empty:
        return pd.DataFrame(columns=columns)
    now = now_local() if now is None else pd.Timestamp(now)
    created = pd.to_datetime(opened["Date création"], errors="coerce")
    created = created.dt.tz_localize(None) if getattr(created.dt, "tz", None) is not None else created
    opened = opened.assign(_age=(now - created).dt.total_seconds() / 86400,
                           Priorité=opened["Priorité"].fillna(NON_RENSEIGNE)).dropna(subset=["_age"])
    rows = []
    for prio, g in opened.groupby("Priorité"):
        oldest = g.sort_values("_age", ascending=False).iloc[0]
        rows.append({"Priorité": prio, "Anomalies ouvertes": int(len(g)), "Âge médian (j)": round(float(g["_age"].median()), 1),
                     "Âge max (j)": round(float(g["_age"].max()), 1), "Plus ancienne": oldest.get("Ticket")})
    return pd.DataFrame(rows, columns=columns).sort_values("Âge max (j)", ascending=False).reset_index(drop=True)


# ---------------------------------------------------------------------
# Backlog par environnement
# ---------------------------------------------------------------------
def _terminal_statuses(config: Dict[str, Any]) -> set:
    return set(config.get("closing_statuses") or []) | set(config.get("cancelled_statuses") or [])


def open_anomalies(anomalies: pd.DataFrame, config: Dict[str, Any]) -> pd.DataFrame:
    """Anomalies encore ouvertes (ni terminées ni annulées)."""
    if anomalies.empty:
        return anomalies.copy()
    return anomalies[~anomalies["Statut"].isin(_terminal_statuses(config))].copy()


def explode_environments(df: pd.DataFrame) -> pd.DataFrame:
    """
    Une ligne par (anomalie, environnement) : une anomalie constatée dans PLUSIEURS
    environnements compte dans chacun (comme les équipes multiples). Sans valeur, « Non renseigné ».
    """
    if df.empty:
        return df.assign(**{"Environnement": pd.Series(dtype="object")})
    out = df.copy()
    column = out["Environnement"] if "Environnement" in out.columns else pd.Series([None] * len(out), index=out.index)
    out["Environnement"] = column.map(lambda v: split_multivalue(v) or [NON_RENSEIGNE])
    return out.explode("Environnement").reset_index(drop=True)


def compute_backlog_by_environment(
    anomalies: pd.DataFrame, config: Dict[str, Any], split_by: Optional[str] = "Sévérité"
) -> pd.DataFrame:
    """
    Backlog actuel : nombre d'anomalies ouvertes par environnement (et par `split_by`,
    ex. Sévérité / Priorité / Statut / Projet ; None = pas de découpage).
    Colonnes : Environnement, [split_by], Nombre.
    """
    cols = ["Environnement"] + ([split_by] if split_by else []) + ["Nombre"]
    exploded = explode_environments(open_anomalies(anomalies, config))
    if exploded.empty:
        return pd.DataFrame(columns=cols)
    keys = ["Environnement"]
    if split_by:
        exploded[split_by] = exploded[split_by].fillna(NON_RENSEIGNE) if split_by in exploded.columns else NON_RENSEIGNE
        keys.append(split_by)
    out = exploded.groupby(keys).size().reset_index(name="Nombre")
    return out.sort_values("Nombre", ascending=False).reset_index(drop=True)


def compute_backlog_summary(anomalies: pd.DataFrame, config: Dict[str, Any]) -> pd.DataFrame:
    """Par environnement : anomalies ouvertes, âge médian et âge maximum (jours depuis la création)."""
    cols = ["Environnement", "Anomalies ouvertes", "Âge médian (j)", "Âge max (j)", "Plus ancienne"]
    exploded = explode_environments(open_anomalies(anomalies, config))
    if exploded.empty:
        return pd.DataFrame(columns=cols)
    now = now_local()
    exploded["_age"] = (now - pd.to_datetime(exploded["Date création"]).dt.tz_localize(None)).dt.total_seconds() / 86400
    rows = []
    for env, group in exploded.groupby("Environnement"):
        oldest = group.sort_values("_age", ascending=False).iloc[0]
        rows.append(
            {
                "Environnement": env,
                "Anomalies ouvertes": int(len(group)),
                "Âge médian (j)": round(float(group["_age"].median()), 1),
                "Âge max (j)": round(float(group["_age"].max()), 1),
                "Plus ancienne": oldest.get("Ticket"),
            }
        )
    return pd.DataFrame(rows, columns=cols).sort_values("Anomalies ouvertes", ascending=False).reset_index(drop=True)


def compute_backlog_history(
    anomalies: pd.DataFrame, config: Dict[str, Any], freq: str = "ME", now: Optional[pd.Timestamp] = None
) -> pd.DataFrame:
    """
    Évolution du backlog : nombre d'anomalies OUVERTES à la fin de chaque période, par
    environnement (la dernière période est évaluée à aujourd'hui). Colonnes :
    Période, Environnement, Anomalies ouvertes.

    Une anomalie est ouverte à la date d si créée avant d et pas encore terminée : date de
    fermeture si connue, sinon (statut annulé) dernière transition, sinon toujours ouverte.
    """
    columns = ["Période", "Environnement", "Anomalies ouvertes"]
    if anomalies.empty or "Date création" not in anomalies.columns:
        return pd.DataFrame(columns=columns)
    now = now_local() if now is None else pd.Timestamp(now)
    exploded = explode_environments(anomalies)
    created = pd.to_datetime(exploded["Date création"]).dt.tz_localize(None)
    done_col = DONE_DATE_COL if DONE_DATE_COL in exploded.columns else "Date fermeture"
    closed = pd.to_datetime(exploded[done_col]).where(
        pd.to_datetime(exploded[done_col]).notna(), pd.to_datetime(exploded.get("Date fermeture"))
    )
    cancelled = set(config.get("cancelled_statuses") or [])

    def _end(close, statut, transitions, created_at):
        if pd.notna(close):
            return close
        if statut in cancelled:
            stamps = [t["timestamp"] for t in (transitions or []) if t.get("timestamp") is not None]
            return max(stamps) if stamps else created_at
        return pd.NaT

    # Parcours direct des colonnes (et non iterrows, qui reconstruit une Series par ligne).
    transitions_col = exploded["_transitions"] if "_transitions" in exploded.columns else [None] * len(exploded)
    ends = pd.Series(
        [_end(c, st, tr, cr) for c, st, tr, cr in zip(closed, exploded["Statut"], transitions_col, exploded["Date création"])],
        index=exploded.index,
    )
    ends = pd.to_datetime(ends)
    start = created.min()
    if pd.isna(start):
        return pd.DataFrame(columns=columns)

    points = list(pd.date_range(start, now, freq=freq))
    if not points or points[-1] < now:
        points.append(now)
    # Comptage vectorisé par environnement : ouverte en p  <=>  créée <= p  ET  non (fin <= p).
    # Comme « créée <= p et fin <= p » équivaut à « max(créée, fin) <= p », le nombre d'ouvertes vaut
    # (créées <= p) − (max(créée, fin) <= p), obtenu par recherche dans des dates triées
    # (au lieu d'un filtrage complet du tableau pour chaque période).
    point_values = pd.DatetimeIndex(points).values
    created_v, ends_v = created.values, pd.to_datetime(ends).values
    envs = exploded["Environnement"].values
    labels = [period_start(point, freq) for point in points]
    per_env = {}
    for env in sorted(exploded["Environnement"].unique()):
        mask = envs == env
        c = np.sort(created_v[mask][~np.isnat(created_v[mask])])
        e = ends_v[mask]
        closed_at = np.maximum(created_v[mask][~np.isnat(e)], e[~np.isnat(e)])
        closed_at = np.sort(closed_at[~np.isnat(closed_at)])
        per_env[env] = (np.searchsorted(c, point_values, side="right")
                        - np.searchsorted(closed_at, point_values, side="right"))
    rows = [
        {"Période": label, "Environnement": env, "Anomalies ouvertes": int(per_env[env][i])}
        for i, label in enumerate(labels) for env in per_env
    ]
    out = pd.DataFrame(rows, columns=columns)
    return out.drop_duplicates(subset=["Période", "Environnement"], keep="last").reset_index(drop=True)


# ---------------------------------------------------------------------
# Anomalies par version : détectées / corrigées, par priorité
# ---------------------------------------------------------------------
SANS_VERSION = "Sans version"


def _natural_key(text: str):
    import re

    return [int(part) if part.isdigit() else part.lower() for part in re.split(r"(\d+)", str(text))]


def order_versions(versions: List[str], version_dates: Optional[Dict[str, Any]] = None) -> List[str]:
    """
    Versions du plus ancien au plus récent : par date de sortie Jira quand elle existe
    (`version_dates` = {nom: {"releaseDate": "AAAA-MM-JJ"}}), sinon par ordre « naturel »
    (1.2 avant 1.10). Les versions sans date passent après celles qui en ont.
    """
    version_dates = version_dates or {}

    def key(v):
        info = version_dates.get(v) or {}
        date = info.get("releaseDate") if isinstance(info, dict) else None
        return (0, str(date), _natural_key(v)) if date else (1, "", _natural_key(v))

    ordered = sorted([v for v in versions if v != SANS_VERSION], key=key)
    if SANS_VERSION in versions:
        ordered.append(SANS_VERSION)
    return ordered


def compute_anomalies_by_version(
    anomalies: pd.DataFrame, config: Dict[str, Any], kind: str = "detected"
) -> pd.DataFrame:
    """
    Nombre d'anomalies par version et par priorité. Colonnes : Version, Priorité, Nombre.

    kind="detected" : anomalies DÉTECTÉES dans la version (« Version détectée » = Affects
        Version/s ou detected_version_field), hors anomalies annulées ;
    kind="fixed"    : anomalies CORRIGÉES dans la version (« Version » = Fix Version/s), c'est-à-dire
        terminées (closing_statuses) ET rattachées à cette version de correction.

    Une anomalie rattachée à plusieurs versions compte dans chacune ; sans version, elle est
    regroupée sous « Sans version ».
    """
    columns = ["Version", "Priorité", "Nombre"]
    source = {"detected": "Version détectée", "fixed": "Version"}[kind]
    if anomalies.empty or source not in anomalies.columns:
        return pd.DataFrame(columns=columns)
    working = anomalies.copy()
    statuses = working["Statut"]
    if kind == "fixed":
        working = working[statuses.isin(set(config.get("closing_statuses") or []))]
    else:
        working = working[~statuses.isin(set(config.get("cancelled_statuses") or []))]
    if working.empty:
        return pd.DataFrame(columns=columns)
    working["Version"] = working[source].map(lambda v: split_multivalue(v) or [SANS_VERSION])
    working = working.explode("Version")
    working["Priorité"] = working["Priorité"].fillna(NON_RENSEIGNE) if "Priorité" in working.columns else NON_RENSEIGNE
    return working.groupby(["Version", "Priorité"]).size().reset_index(name="Nombre")
