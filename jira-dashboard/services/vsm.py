"""
services/vsm.py
===============
Value Stream Map (VSM) du workflow : les étapes (statuts, ou colonnes de board) dans l'ordre où les tickets
les traversent, avec pour chacune le temps passé (moyenne, médiane, P85, P95), la part des tickets qui y
passent et sa nature : TRAVAIL (active_statuses), ATTENTE (autres statuts) ou AMONT (backlog_statuses).

- Temps d'une étape pour un ticket : cumul de ses passages (un ticket qui y revient compte une fois).
- Ordre des étapes : position médiane de la PREMIÈRE entrée dans l'étape au sein du parcours de chaque
  ticket (0 = première étape, 1 = dernière) ; à égalité, ordre de workflow_order. Générique : aucun
  workflow n'est supposé, chaque projet / type a le sien (filtrer sur un projet et un type est plus lisible).
- Statuts de fin (closing_statuses) : pas des étapes, c'est l'arrivée.
- Retours arrière : passage d'une étape à une étape PLUS TÔT dans l'ordre (ex. En test -> En cours de dev),
  comptés par couple d'étapes (compute_vsm(..., with_rework=True)).
- Durées en jours calendaires ou ouvrés selon delay_days (comme le reste de la page Flux), ou, avec
  time_basis="heures", en journées ouvrées de 8 h (horaires anomaly_working_hours, défaut 09:00-17:00 : même
  règle que les délais d'anomalies et les rapports mensuels) : un week-end ou une nuit d'attente ne compte pas.
- « En cours » : tickets NON terminés actuellement dans l'étape (stock du moment, travail en cours).
- Seuils d'alerte (vsm_step_alert_days, workflow.yaml) : jours au-delà desquels une étape est signalée.
"""

from __future__ import annotations

from collections import defaultdict
from typing import Any, Dict, List, Optional

import numpy as np
import pandas as pd

from services.business_days import elapsed
from services.metrics import build_status_timeline_from_values, normalize_team_key
from services.passage_time import _holidays, clipped_working_seconds, working_hours

WORK, WAIT, UPSTREAM = "Travail", "Attente", "Amont (backlog)"
STEP_COLUMNS = ["Étape", "Nature", "Ordre", "Nb tickets", "% des tickets", "Moyenne (j)", "Médiane (j)",
                "P85 (j)", "P95 (j)", "Part du temps total (%)", "En cours", "Seuil (j)"]
HOURS = "heures"
TICKET_COLUMNS = ["Ticket", "Total (j)", "Travail (j)", "Attente (j)", "Amont (j)", "Efficacité (%)"]
REWORK_COLUMNS = ["De", "Vers", "Nb retours", "Nb tickets", "% des tickets"]


def _kind(statuses: set, active: set, backlog: set) -> str:
    keys = {normalize_team_key(s) for s in statuses}
    if keys & active:
        return WORK
    if keys and keys <= backlog:
        return UPSTREAM
    return WAIT


def compute_vsm(df: pd.DataFrame, config: Dict[str, Any], column_lookup: Optional[Dict[str, str]] = None,
                closed_only: bool = True, include_upstream: bool = True, with_rework: bool = False,
                time_basis: Optional[str] = None):
    """Renvoie (étapes, par ticket), plus les retours arrière si `with_rework`. `closed_only` : tickets terminés
    seulement (parcours complet) ; sinon les tickets en cours comptent aussi, jusqu'à maintenant.
    `include_upstream` : garder les étapes amont. `time_basis` : None = delay_days ; HOURS = journées ouvrées
    de 8 h (anomaly_working_hours)."""
    empty = (pd.DataFrame(columns=STEP_COLUMNS), pd.DataFrame(columns=TICKET_COLUMNS)) + \
        ((pd.DataFrame(columns=REWORK_COLUMNS),) if with_rework else ())
    if df.empty or "_transitions" not in df.columns:
        return empty
    data = df
    if closed_only and "Date fermeture" in df.columns:
        data = df[df["Date fermeture"].notna()]
    if data.empty:
        return empty

    lookup = {normalize_team_key(k): v for k, v in (column_lookup or {}).items()}

    def step_of(status: str) -> str:
        return lookup.get(normalize_team_key(status), status)

    closing = {normalize_team_key(s) for s in (config.get("closing_statuses") or [])}
    active = {normalize_team_key(s) for s in (config.get("active_statuses") or [])}
    backlog = {normalize_team_key(s) for s in (config.get("backlog_statuses") or [])}
    order = {normalize_team_key(s): i for i, s in enumerate(config.get("workflow_order") or [])}
    thresholds = {normalize_team_key(k): float(v) for k, v in (config.get("vsm_step_alert_days") or {}).items()
                  if v is not None}

    if time_basis == HOURS:
        hours, holidays = working_hours(config), _holidays(config)
        day_seconds = (pd.Timestamp.combine(pd.Timestamp(0).date(), hours[1])
                       - pd.Timestamp.combine(pd.Timestamp(0).date(), hours[0])).total_seconds() or 86400.0

        def measure(a, b) -> float:      # en « secondes de jour » : 1 journée ouvrée de 8 h = 86 400
            a, b = (pd.Timestamp(x).tz_localize(None) if pd.Timestamp(x).tzinfo else pd.Timestamp(x) for x in (a, b))
            return clipped_working_seconds(a, b, holidays, hours) * 86400.0 / day_seconds
    else:
        def measure(a, b) -> float:
            return elapsed(a, b).total_seconds()

    # Stock du moment : tickets non terminés, par étape actuelle.
    wip: Dict[str, int] = defaultdict(int)
    if "Statut" in df.columns:
        open_mask = df["Date fermeture"].isna() if "Date fermeture" in df.columns else pd.Series(True, index=df.index)
        for status in df.loc[open_mask, "Statut"].dropna():
            if normalize_team_key(status) not in closing:
                wip[step_of(status)] += 1

    durations: Dict[str, List[float]] = defaultdict(list)
    positions: Dict[str, List[float]] = defaultdict(list)
    members: Dict[str, set] = defaultdict(set)
    per_ticket_steps = []
    paths: List[List[str]] = []          # parcours de chaque ticket (étapes successives, doublons fusionnés)
    n_tickets = 0
    for key, created, end, status, transitions in zip(
            data.get("Ticket", pd.Series([None] * len(data))), data.get("Date création", pd.Series([None] * len(data))),
            data.get("Date fermeture", pd.Series([None] * len(data))), data.get("Statut", pd.Series([None] * len(data))),
            data["_transitions"]):
        segments = build_status_timeline_from_values(created, end, transitions or [], status)
        seconds: Dict[str, float] = defaultdict(float)
        sequence: List[str] = []
        path: List[str] = []
        for seg in segments:
            if not seg["status"] or normalize_team_key(seg["status"]) in closing or seg["end"] <= seg["start"]:
                continue   # statut de fin, ou passage de durée nulle
            step = step_of(seg["status"])
            members[step].add(seg["status"])
            seconds[step] += measure(seg["start"], seg["end"])
            if step not in sequence:
                sequence.append(step)
            if not path or path[-1] != step:
                path.append(step)
        if not sequence:
            continue
        n_tickets += 1
        paths.append(path)
        last = max(len(sequence) - 1, 1)
        for i, step in enumerate(sequence):
            positions[step].append(i / last)
            durations[step].append(seconds[step] / 86400)
        per_ticket_steps.append((key, {s: seconds[s] / 86400 for s in sequence}))

    if not durations:
        return empty
    kinds = {step: _kind(members[step], active, backlog) for step in durations}
    if not include_upstream:
        kinds = {s: k for s, k in kinds.items() if k != UPSTREAM}

    total_time = sum(sum(v) for s, v in durations.items() if s in kinds) or 1.0
    rows = []
    for step, kind in kinds.items():
        v = pd.Series(durations[step])
        wf = min((order.get(normalize_team_key(m), 999) for m in members[step]), default=999)
        rows.append({
            "Étape": step, "Nature": kind, "Ordre": (float(np.median(positions[step])), wf),
            "Nb tickets": int(len(v)), "% des tickets": round(100 * len(v) / n_tickets, 1),
            "Moyenne (j)": float(v.mean()), "Médiane (j)": float(v.median()),
            "P85 (j)": float(v.quantile(0.85)), "P95 (j)": float(v.quantile(0.95)),
            "Part du temps total (%)": round(100 * float(v.sum()) / total_time, 1),
            "En cours": int(wip.get(step, 0)),
            "Seuil (j)": thresholds.get(normalize_team_key(step),
                                        min((thresholds[normalize_team_key(m)] for m in members[step]
                                             if normalize_team_key(m) in thresholds), default=None)),
        })
    steps = pd.DataFrame(rows, columns=STEP_COLUMNS)
    steps = steps.sort_values("Ordre", key=lambda s: s.map(lambda t: (round(t[0], 3), t[1]))).reset_index(drop=True)
    steps["Ordre"] = range(1, len(steps) + 1)

    t_rows = []
    for key, by_step in per_ticket_steps:
        parts = {WORK: 0.0, WAIT: 0.0, UPSTREAM: 0.0}
        for step, days in by_step.items():
            if step in kinds:
                parts[kinds[step]] += days
        total = sum(parts.values())
        if total <= 0:
            continue
        flow = parts[WORK] + parts[WAIT]
        t_rows.append({"Ticket": key, "Total (j)": total, "Travail (j)": parts[WORK], "Attente (j)": parts[WAIT],
                       "Amont (j)": parts[UPSTREAM],
                       "Efficacité (%)": round(100 * parts[WORK] / flow, 1) if flow > 0 else None})
    tickets = pd.DataFrame(t_rows, columns=TICKET_COLUMNS)
    if not with_rework:
        return steps, tickets
    rank = dict(zip(steps["Étape"], steps["Ordre"]))
    counts: Dict[tuple, int] = defaultdict(int)
    holders: Dict[tuple, int] = defaultdict(int)
    for path in paths:
        kept = [p for p in path if p in rank]
        seen = set()
        for a, b in zip(kept, kept[1:]):
            if a != b and rank[b] < rank[a]:
                counts[(a, b)] += 1
                seen.add((a, b))
        for pair in seen:
            holders[pair] += 1
    rework = pd.DataFrame([{"De": a, "Vers": b, "Nb retours": n, "Nb tickets": holders[(a, b)],
                            "% des tickets": round(100 * holders[(a, b)] / n_tickets, 1)}
                           for (a, b), n in counts.items()], columns=REWORK_COLUMNS)
    rework = rework.sort_values(["Nb tickets", "Nb retours"], ascending=False).reset_index(drop=True)
    return steps, tickets, rework


def summarize(steps: pd.DataFrame, tickets: pd.DataFrame, stat: str) -> Dict[str, Any]:
    """Synthèse de la chaîne : somme de la statistique choisie par nature d'étape (lecture « VSM »), et vraie
    distribution du temps total par ticket (la somme des médianes n'est pas la médiane du total)."""
    col = f"{stat} (j)"
    by_kind = steps.groupby("Nature")[col].sum() if not steps.empty else pd.Series(dtype=float)
    work, wait, up = (float(by_kind.get(k, 0.0)) for k in (WORK, WAIT, UPSTREAM))
    total = tickets["Total (j)"] if not tickets.empty else pd.Series(dtype=float)
    return {
        "travail": work, "attente": wait, "amont": up, "chaine": work + wait + up,
        "efficacite": 100 * work / (work + wait) if work + wait > 0 else None,
        "tickets": int(len(tickets)),
        "total_moyenne": float(total.mean()) if len(total) else None,
        "total_mediane": float(total.median()) if len(total) else None,
        "total_p85": float(total.quantile(0.85)) if len(total) else None,
        "total_p95": float(total.quantile(0.95)) if len(total) else None,
    }


def compare_steps(a: pd.DataFrame, b: pd.DataFrame, stat: str, label_a: str, label_b: str) -> pd.DataFrame:
    """Étapes de deux VSM côte à côte (ex. deux périodes) : statistique choisie, écart et part des tickets.
    Ordre : celui de `b` (la plus récente), puis les étapes qui n'existent que dans `a`."""
    col = f"{stat} (j)"
    left = a.set_index("Étape")[[col, "% des tickets", "Nature"]] if not a.empty else pd.DataFrame(columns=[col, "% des tickets", "Nature"])
    right = b.set_index("Étape")[[col, "% des tickets", "Nature"]] if not b.empty else pd.DataFrame(columns=[col, "% des tickets", "Nature"])
    names = list(right.index) + [n for n in left.index if n not in right.index]
    rows = []
    for name in names:
        va = left[col].get(name) if name in left.index else None
        vb = right[col].get(name) if name in right.index else None
        nature = right["Nature"].get(name) if name in right.index else left["Nature"].get(name)
        rows.append({"Étape": name, "Nature": nature, f"{stat} {label_a} (j)": va, f"{stat} {label_b} (j)": vb,
                     "Écart (j)": None if va is None or vb is None else vb - va,
                     f"% tickets {label_a}": left["% des tickets"].get(name) if name in left.index else None,
                     f"% tickets {label_b}": right["% des tickets"].get(name) if name in right.index else None})
    return pd.DataFrame(rows)


GROUP_COLUMNS = ["Projet", "Type"]


def committee_vsm(df: pd.DataFrame, config: Dict[str, Any], start: pd.Timestamp, end: pd.Timestamp,
                  min_share: float = 10.0) -> pd.DataFrame:
    """Chaîne de valeur des tickets TERMINÉS dans le mois [start, end[, par projet × type de ticket (chacun a
    son workflow) : temps de la chaîne (médianes additionnées), travail, attente, efficacité, attente la plus
    longue et retour arrière le plus fréquent. Étapes amont exclues ; étapes rares (< min_share %) ignorées."""
    columns = ["Projet", "Type", "Tickets", "Chaîne (j)", "Travail (j)", "Attente (j)", "Efficacité (%)",
               "Attente la plus longue", "Retour arrière le plus fréquent", "Étapes au-delà du seuil",
               "Avec allers-retours (%)", "Allers-retours / ticket", "Étapes (médianes)"]
    keys = [c for c in GROUP_COLUMNS if c in df.columns]
    if df.empty or "Date fermeture" not in df.columns or not keys:
        return pd.DataFrame(columns=columns)
    done = pd.to_datetime(df["Date fermeture"], errors="coerce")
    month = df[(done >= start) & (done < end)]
    rows = []
    for group, part in month.groupby(keys):
        values = dict(zip(keys, group if isinstance(group, tuple) else (group,)))
        steps, tickets, rework = compute_vsm(part, config, include_upstream=False, with_rework=True)
        steps = steps[steps["% des tickets"] >= min_share]
        if steps.empty:
            continue
        s = summarize(steps, tickets, "Médiane")
        waits = steps[steps["Nature"] == WAIT].sort_values("Médiane (j)", ascending=False)
        top_wait = (f"{waits.iloc[0]['Étape']} ({waits.iloc[0]['Médiane (j)']:.1f} j)" if not waits.empty else "—")
        rework = rework[rework["De"].isin(steps["Étape"]) & rework["Vers"].isin(steps["Étape"])]
        top_back = (f"{rework.iloc[0]['De']} → {rework.iloc[0]['Vers']} ({rework.iloc[0]['% des tickets']:.0f} %)"
                    if not rework.empty else "—")
        rows.append({"Projet": values.get("Projet"), "Type": values.get("Type"), "Tickets": s["tickets"],
                     "Chaîne (j)": round(s["chaine"], 1), "Travail (j)": round(s["travail"], 1),
                     "Attente (j)": round(s["attente"], 1),
                     "Efficacité (%)": None if s["efficacite"] is None else round(s["efficacite"]),
                     "Attente la plus longue": top_wait, "Retour arrière le plus fréquent": top_back,
                     "Avec allers-retours (%)": _loop_share(part),
                     "Allers-retours / ticket": _loop_mean(part),
                     "Étapes au-delà du seuil": ", ".join(
                         f"{r['Étape']} ({r['Médiane (j)']:.1f} j > {float(r['Seuil (j)']):g} j)"
                         for _, r in over_threshold(steps).iterrows()) or "—",
                     "Étapes (médianes)": " → ".join(f"{r['Étape']} {r['Médiane (j)']:.1f} j" for _, r in steps.iterrows())})
    out = pd.DataFrame(rows, columns=columns)
    return out.sort_values("Tickets", ascending=False).reset_index(drop=True)


def _loops(part: pd.DataFrame) -> pd.Series:
    return pd.to_numeric(part["Allers-retours"], errors="coerce").dropna() if "Allers-retours" in part.columns \
        else pd.Series(dtype=float)


def _loop_share(part: pd.DataFrame) -> Optional[float]:
    v = _loops(part)
    return round(100 * float((v > 0).mean())) if len(v) else None


def _loop_mean(part: pd.DataFrame) -> Optional[float]:
    v = _loops(part)
    return round(float(v.mean()), 1) if len(v) else None


VSM_HISTORY_COLUMNS = ["Mois", "Groupe", "Tickets", "Chaîne (j)", "Efficacité (%)"]


def vsm_history(df: pd.DataFrame, config: Dict[str, Any], last_month: pd.Timestamp, months: int = 12) -> pd.DataFrame:
    """Chaîne de valeur mois par mois (tickets terminés dans chaque mois), par projet × type : temps de la chaîne
    et efficacité de flux, sur les `months` mois jusqu'à `last_month` inclus."""
    start = pd.Timestamp(last_month).to_period("M").to_timestamp()
    rows = []
    for k in range(months - 1, -1, -1):
        m0 = start - pd.DateOffset(months=k)
        for _, r in committee_vsm(df, config, m0, m0 + pd.DateOffset(months=1)).iterrows():
            label = " · ".join(str(v) for v in (r["Projet"], r["Type"]) if v is not None and not pd.isna(v))
            rows.append([m0, label, r["Tickets"], r["Chaîne (j)"], r["Efficacité (%)"]])
    return pd.DataFrame(rows, columns=VSM_HISTORY_COLUMNS)


def flow_efficiency(tickets: pd.DataFrame) -> Optional[float]:
    """Efficacité de flux d'un ensemble de tickets : temps de travail / (travail + attente), cumulés."""
    if tickets.empty:
        return None
    flow = float(tickets["Travail (j)"].sum() + tickets["Attente (j)"].sum())
    return 100 * float(tickets["Travail (j)"].sum()) / flow if flow > 0 else None


def over_threshold(steps: pd.DataFrame, stat: str = "Médiane") -> pd.DataFrame:
    """Étapes dont la statistique dépasse leur seuil d'alerte (vsm_step_alert_days)."""
    if steps.empty or "Seuil (j)" not in steps.columns:
        return steps.iloc[0:0]
    col = f"{stat} (j)"
    seuil = pd.to_numeric(steps["Seuil (j)"], errors="coerce")
    return steps[seuil.notna() & (steps[col] > seuil)]
