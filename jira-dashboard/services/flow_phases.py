"""
services/flow_phases.py
=======================
Où passe le temps : phases du flux, travail vs attente, efficacité de flux, double lecture du Lead Time.
Extrait de services/flow.py (allègement) ; services/flow.py réexporte ces noms : les imports existants restent valides.
"""

from __future__ import annotations

from collections import defaultdict
from typing import Any, Dict, List
import pandas as pd
from services.metrics import build_status_timeline_from_values, normalize_team_key
from services.periods import period_start
from services.business_days import elapsed


PHASE_COLUMNS = [
    ("Analyse (j)", "Analyse"),
    ("Analyse Technique (j)", "Analyse technique"),
    ("Développement (j)", "Développement"),
    ("Revue Tech (j)", "Revue Tech"),
    ("Tests (j)", "Tests"),
]


def compute_phase_breakdown_trend(
    df: pd.DataFrame,
    freq: str = "ME",
    min_tickets: int = 3,
    include_wait: bool = True,
) -> pd.DataFrame:
    """
    Durée MOYENNE par phase (Analyse, Analyse technique, Développement, Revue Tech,
    Tests) des tickets fermés dans chaque période, au format long :
    Période, Phase, Jours, Nb tickets.

    Moyenne (et non médiane) : les moyennes de phases s'additionnent, ce qui permet
    de les empiler en un total lisible ; des médianes ne s'additionnent pas.
    Chaque phase est moyennée sur les tickets qui l'ont réellement traversée
    (une phase absente d'un type de ticket n'est pas comptée comme 0).

    `include_wait` : ajoute « Attente hors phases » = Lead Time − Flow Time
    (temps passé en backlog ou entre les phases), calculé ticket par ticket
    quand les deux existent.
    """
    columns = ["Période", "Phase", "Jours", "Nb tickets"]
    if df.empty or "Date fermeture" not in df.columns:
        return pd.DataFrame(columns=columns)

    closed = df.dropna(subset=["Date fermeture"]).copy()
    if closed.empty:
        return pd.DataFrame(columns=columns)
    closed["Date fermeture"] = pd.to_datetime(closed["Date fermeture"])

    if include_wait and {"Lead Time (j)", "Flow Time (j)"} <= set(closed.columns):
        closed["Attente hors phases (j)"] = (closed["Lead Time (j)"] - closed["Flow Time (j)"]).clip(lower=0)
    phases = [(c, label) for c, label in PHASE_COLUMNS if c in closed.columns]
    if "Attente hors phases (j)" in closed.columns:
        phases.append(("Attente hors phases (j)", "Attente hors phases"))

    rows = []
    for periode, group in closed.groupby(pd.Grouper(key="Date fermeture", freq=freq)):
        if len(group) < min_tickets:
            continue
        for col, label in phases:
            values = group[col].dropna()
            if values.empty:
                continue
            rows.append(
                {
                    "Période": period_start(periode, freq),
                    "Phase": label,
                    "Jours": round(float(values.mean()), 2),
                    "Nb tickets": int(len(values)),
                }
            )
    return pd.DataFrame(rows, columns=columns)


def compute_active_vs_queue(df: pd.DataFrame, config: Dict[str, Any]):
    """
    Pour chaque ticket TERMINÉ (début de dev et fermeture connus), répartit le
    temps du Cycle Time (début de dev -> fermeture) entre :
      - temps ACTIF   : statuts listés dans active_statuses (travail en cours) ;
      - temps d'ATTENTE : tous les autres statuts non backlog (file d'attente
        entre deux étapes, attente d'information, suspension...).

    Retourne (par_ticket, par_statut_attente) :
      par_ticket : Ticket, Projet, Type, Date fermeture, Cycle (j), Actif (j),
                   Attente (j), Efficacité réelle (%) = Actif / Cycle ;
      par_statut_attente : pour chaque statut d'attente, nombre de tickets,
                   temps moyen / médian / P85 passé dedans et part du temps
                   d'attente total — le classement des files à réduire en priorité.

    Sans active_statuses dans workflow.yaml, retourne deux DataFrames vides :
    c'est à vous de dire quels statuts sont du travail (voir workflow.yaml).
    La comparaison des noms est tolérante (casse, accents, espaces).
    """
    cols_ticket = ["Ticket", "Projet", "Type", "Date fermeture", "Cycle (j)", "Actif (j)", "Attente (j)", "Efficacité réelle (%)"]
    cols_queue = ["Statut d'attente", "Nb tickets", "Temps moyen (j)", "Temps médian (j)", "Temps P85 (j)", "Part de l'attente (%)"]
    empty = (pd.DataFrame(columns=cols_ticket), pd.DataFrame(columns=cols_queue))

    active = {normalize_team_key(x) for x in (config.get("active_statuses") or [])}
    if not active or df.empty or "_transitions" not in df.columns:
        return empty
    if not {"Date début dev retenue", "Date fermeture", "Statut"} <= set(df.columns):
        return empty
    backlog = {normalize_team_key(x) for x in (config.get("backlog_statuses") or [])}

    valid = df.dropna(subset=["Date début dev retenue", "Date fermeture"])
    if valid.empty:
        return empty

    rows = []
    queue_durations: Dict[str, List[float]] = defaultdict(list)
    for _, r in valid.iterrows():
        t0 = pd.Timestamp(r["Date début dev retenue"])
        t1 = pd.Timestamp(r["Date fermeture"])
        if t1 <= t0:
            continue
        segments = build_status_timeline_from_values(
            r.get("Date création"), r["Date fermeture"], r["_transitions"] or [], r.get("Statut")
        )
        actif = attente = 0.0
        per_status: Dict[str, float] = defaultdict(float)
        for seg in segments:
            start, end = max(seg["start"], t0), min(seg["end"], t1)
            if end <= start or not seg["status"]:
                continue
            days = elapsed(start, end).total_seconds() / 86400   # calendaire ou ouvré
            key = normalize_team_key(seg["status"])
            if key in backlog:
                continue
            if key in active:
                actif += days
            else:
                attente += days
                per_status[seg["status"]] += days
        total = actif + attente
        if total <= 0:
            continue
        for status, days in per_status.items():
            queue_durations[status].append(days)
        rows.append(
            {
                "Ticket": r.get("Ticket"),
                "Projet": r.get("Projet"),
                "Type": r.get("Type"),
                "Date fermeture": t1,
                "Cycle (j)": round(total, 2),
                "Actif (j)": round(actif, 2),
                "Attente (j)": round(attente, 2),
                "Efficacité réelle (%)": round(actif / total * 100, 1),
            }
        )
    if not rows:
        return empty

    per_ticket = pd.DataFrame(rows, columns=cols_ticket)
    total_wait = sum(sum(v) for v in queue_durations.values()) or 1.0
    q_rows = []
    for status, values in queue_durations.items():
        series = pd.Series(values)
        q_rows.append(
            {
                "Statut d'attente": status,
                "Nb tickets": int(len(series)),
                "Temps moyen (j)": round(float(series.mean()), 2),
                "Temps médian (j)": round(float(series.median()), 2),
                "Temps P85 (j)": round(float(series.quantile(0.85)), 2),
                "Part de l'attente (%)": round(float(series.sum()) / total_wait * 100, 1),
            }
        )
    per_status_df = (
        pd.DataFrame(q_rows, columns=cols_queue)
        .sort_values("Part de l'attente (%)", ascending=False)
        .reset_index(drop=True)
    )
    return per_ticket, per_status_df


def compute_active_vs_queue_trend(per_ticket: pd.DataFrame, freq: str = "ME", min_tickets: int = 3) -> pd.DataFrame:
    """Temps actif et d'attente MOYENS par période de fermeture (format long : Période, Type de temps, Jours, Nb tickets)."""
    columns = ["Période", "Type de temps", "Jours", "Nb tickets"]
    if per_ticket.empty:
        return pd.DataFrame(columns=columns)
    rows = []
    for periode, group in per_ticket.groupby(pd.Grouper(key="Date fermeture", freq=freq)):
        if len(group) < min_tickets:
            continue
        label = period_start(periode, freq)
        rows.append({"Période": label, "Type de temps": "Actif", "Jours": round(float(group["Actif (j)"].mean()), 2), "Nb tickets": int(len(group))})
        rows.append({"Période": label, "Type de temps": "Attente", "Jours": round(float(group["Attente (j)"].mean()), 2), "Nb tickets": int(len(group))})
    return pd.DataFrame(rows, columns=columns)


def compute_flow_efficiency(df: pd.DataFrame) -> pd.DataFrame:
    """
    Efficacité de flux par ticket = Flow Time / Lead Time (en %). Réutilise
    les colonnes déjà calculées (pas de nouveau calcul de dates) : Flow Time
    est la somme des phases de travail actif (Analyse + Analyse Technique +
    Développement + Tests), Lead Time est la durée totale création->fermeture.
    """
    columns = ["Ticket", "Type", "Flow Time (j)", "Lead Time (j)", "Efficacité (%)"]
    if df.empty or "Flow Time (j)" not in df.columns or "Lead Time (j)" not in df.columns:
        return pd.DataFrame(columns=columns)

    valid = df.dropna(subset=["Flow Time (j)", "Lead Time (j)"])
    valid = valid[valid["Lead Time (j)"] > 0]
    if valid.empty:
        return pd.DataFrame(columns=columns)

    efficacite = (valid["Flow Time (j)"] / valid["Lead Time (j)"] * 100).clip(upper=100).round(1)

    return pd.DataFrame(
        {
            "Ticket": valid["Ticket"],
            "Type": valid["Type"],
            "Flow Time (j)": valid["Flow Time (j)"],
            "Lead Time (j)": valid["Lead Time (j)"],
            "Efficacité (%)": efficacite,
        }
    ).reset_index(drop=True)


def compute_flow_efficiency_trend(df: pd.DataFrame, freq: str = "ME") -> pd.DataFrame:
    """
    Efficacité de flux moyenne par période (selon la granularité choisie),
    calculée sur les tickets fermés dans chaque période. Permet de voir si
    l'efficacité s'améliore ou se dégrade dans le temps, pas seulement sa
    valeur instantanée.
    """
    columns = ["Période", "Efficacité moyenne (%)", "Nb tickets"]
    if df.empty or "Flow Time (j)" not in df.columns or "Lead Time (j)" not in df.columns:
        return pd.DataFrame(columns=columns)

    valid = df.dropna(subset=["Flow Time (j)", "Lead Time (j)", "Date fermeture"]).copy()
    valid = valid[valid["Lead Time (j)"] > 0]
    if valid.empty:
        return pd.DataFrame(columns=columns)

    valid["Efficacité (%)"] = (valid["Flow Time (j)"] / valid["Lead Time (j)"] * 100).clip(upper=100)
    valid["Date fermeture"] = pd.to_datetime(valid["Date fermeture"])

    grouped = (
        valid.set_index("Date fermeture")
        .resample(freq)["Efficacité (%)"]
        .agg(["mean", "count"])
        .reset_index()
        .rename(columns={"Date fermeture": "Période", "mean": "Efficacité moyenne (%)", "count": "Nb tickets"})
    )
    grouped["Période"] = period_start(grouped["Période"], freq)
    grouped["Efficacité moyenne (%)"] = grouped["Efficacité moyenne (%)"].round(1)
    return grouped[grouped["Nb tickets"] > 0].reset_index(drop=True)


def compute_lead_time_double_reading(df: pd.DataFrame, freq: str = "ME", min_tickets: int = 3):
    """
    Compare, sur les tickets dont la clôture FINALE est connue :
      - Lead Time jusqu'à la livraison (« Lead Time (j) », s'arrête au statut de fin du rôle ferme) ;
      - Lead Time jusqu'à la clôture finale (« Lead Time jusqu'à clôture (j) ») ;
      - Attente de clôture = écart entre les deux.

    Retourne (résumé, tendance) :
      résumé  : dict {nb, lead_livraison_median, lead_cloture_median, attente_mediane, attente_p85, part_attente_pct}
                ou {} sans ticket exploitable ;
      tendance : Période, Attente de clôture moyenne (j), Nb tickets (période de clôture finale).
    """
    needed = {"Lead Time (j)", "Lead Time jusqu'à clôture (j)", "Attente de clôture (j)"}
    empty_trend = pd.DataFrame(columns=["Période", "Attente de clôture moyenne (j)", "Nb tickets"])
    if df.empty or not needed <= set(df.columns):
        return {}, empty_trend
    valid = df.dropna(subset=["Lead Time (j)", "Lead Time jusqu'à clôture (j)"]).copy()
    if valid.empty:
        return {}, empty_trend
    wait = valid["Attente de clôture (j)"].fillna(0)
    lead_cloture = valid["Lead Time jusqu'à clôture (j)"]
    summary = {
        "nb": int(len(valid)),
        "lead_livraison_median": round(float(valid["Lead Time (j)"].median()), 2),
        "lead_cloture_median": round(float(lead_cloture.median()), 2),
        "attente_mediane": round(float(wait.median()), 2),
        "attente_p85": round(float(wait.quantile(0.85)), 2),
        "part_attente_pct": round(float(wait.sum() / lead_cloture.sum() * 100), 1) if lead_cloture.sum() > 0 else 0.0,
    }
    if "Date fermeture" not in valid.columns:
        return summary, empty_trend
    valid["_wait"] = wait
    valid["Date fermeture"] = pd.to_datetime(valid["Date fermeture"])
    rows = []
    for periode, group in valid.groupby(pd.Grouper(key="Date fermeture", freq=freq)):
        if len(group) < min_tickets:
            continue
        rows.append(
            {
                "Période": period_start(periode, freq),
                "Attente de clôture moyenne (j)": round(float(group["_wait"].mean()), 2),
                "Nb tickets": int(len(group)),
            }
        )
    return summary, pd.DataFrame(rows, columns=empty_trend.columns)
