"""
services/passage_time.py
========================
Mode de calcul du DÉLAI DE CORRECTION des anomalies (règle du « Bilan des temps de passage » : DCAR en
recette, DCAPBM en production), générique : statuts, horaires et jours fériés viennent de workflow.yaml.
Utilisé par les 4 mesures du Délai de correction (services/issue_kpis.py), chacune avec ses bornes.

Période type : du PREMIER passage au statut de début (anomaly_ready_status du projet) au DERNIER passage au
statut de fin (anomaly_delivery_status du projet). Pas de délai si la fin précède le début.

Réentrée : au moins deux ENTRÉES dans le statut de début, ou dans le statut de fin, entre les deux
bornes (incluses). Sans réentrée, toute la période compte (attentes comprises). Avec réentrée, seuls les
séjours dans les statuts d'analyse du projet (anomaly_reentry_excluded_statuses) sont retirés ; les
périodes conservées contiguës sont fusionnées, chacune est mesurée, puis les durées sont additionnées.

Mesure d'une période (journée ouvrée = 8 h, horaires anomaly_working_hours, défaut 09:00-17:00) :
- même jour ouvré : heures comprises dans l'horaire / 8, en jours ouvrés ET en jours calendaires ;
- plusieurs jours : jours ouvrés = heures comprises dans l'horaire des jours ouvrés (hors samedis,
  dimanches, jours fériés de non_working_days) / 8 ; jours calendaires = durée réelle / 24.
Heures locales (fuseau timezone), changement d'heure non compté ; secondes conservées.
"""

from __future__ import annotations

from datetime import date, datetime, time, timedelta
from typing import Any, Dict, Iterable, List, Optional, Tuple

import numpy as np
import pandas as pd

DEFAULT_HOURS = ("09:00", "17:00")


class PassageTimeError(ValueError):
    """Date de fin antérieure à la date de début."""


def working_hours(config: Optional[Dict[str, Any]] = None) -> Tuple[time, time]:
    value = (config or {}).get("anomaly_working_hours") or "-".join(DEFAULT_HOURS)
    start, end = (part.strip() for part in str(value).split("-", 1))
    return datetime.strptime(start, "%H:%M").time(), datetime.strptime(end, "%H:%M").time()


def _holidays(config: Optional[Dict[str, Any]]) -> set:
    return {pd.Timestamp(d).date() for d in (config or {}).get("non_working_days") or []}


def _is_working(day: date, holidays: set) -> bool:
    return day.weekday() < 5 and day not in holidays


def clipped_working_seconds(a: pd.Timestamp, b: pd.Timestamp, holidays: set, hours: Tuple[time, time]) -> float:
    """Secondes de [a, b] comprises dans l'horaire de travail des jours ouvrés."""
    a, b = pd.Timestamp(a).to_pydatetime(), pd.Timestamp(b).to_pydatetime()
    total, day = 0.0, a.date()
    while day <= b.date():
        if _is_working(day, holidays):
            w0, w1 = datetime.combine(day, hours[0]), datetime.combine(day, hours[1])
            lo, hi = max(a, w0), min(b, w1)
            if hi > lo:
                total += (hi - lo).total_seconds()
        day += timedelta(days=1)
    return total


def measure_period(a: pd.Timestamp, b: pd.Timestamp, config: Optional[Dict[str, Any]] = None,
                   holidays: Optional[set] = None) -> Tuple[float, float]:
    """(jours ouvrés, jours calendaires) d'une période, règles du bilan. PassageTimeError si b < a."""
    a, b = pd.Timestamp(a).tz_localize(None) if pd.Timestamp(a).tzinfo else pd.Timestamp(a), \
        pd.Timestamp(b).tz_localize(None) if pd.Timestamp(b).tzinfo else pd.Timestamp(b)
    if b < a:
        raise PassageTimeError(f"la date de fin ({b}) précède la date de début ({a})")
    hours = working_hours(config)
    holidays = _holidays(config) if holidays is None else holidays
    day_seconds = (datetime.combine(date.min, hours[1]) - datetime.combine(date.min, hours[0])).total_seconds()
    clipped = clipped_working_seconds(a, b, holidays, hours)
    working_days = clipped / day_seconds
    if a.date() == b.date() and _is_working(a.date(), holidays):
        return working_days, working_days
    return working_days, (b - a).total_seconds() / 86400


def verify_period(a: pd.Timestamp, b: pd.Timestamp, config: Optional[Dict[str, Any]] = None,
                  holidays: Optional[set] = None) -> Tuple[float, float]:
    """SECONDE MÉTHODE, indépendante de measure_period : chaque seconde de [a, b[ est classée une à une
    (jour ouvré ? dans l'horaire ?), puis comptée. Sert au contrôle « écart < 0,01 » du bilan."""
    a, b = pd.Timestamp(a), pd.Timestamp(b)
    if b < a:
        raise PassageTimeError(f"la date de fin ({b}) précède la date de début ({a})")
    hours = working_hours(config)
    holidays = _holidays(config) if holidays is None else holidays
    lo = hours[0].hour * 3600 + hours[0].minute * 60
    hi = hours[1].hour * 3600 + hours[1].minute * 60
    # Jour par jour (mémoire bornée à 86 400 secondes, même sur une période de plusieurs mois).
    n = int((b - a).total_seconds())
    first = int((a - a.normalize()).total_seconds())
    counted, done, day = 0, 0, a.normalize()
    while done < n:
        seconds = np.arange(first, min(86400, first + n - done), dtype=np.int64)   # secondes du jour, une à une
        if _is_working(day.date(), holidays):
            counted += int(np.count_nonzero((seconds >= lo) & (seconds < hi)))
        done += len(seconds)
        first, day = 0, day + pd.Timedelta(days=1)
    working = counted / (hi - lo)
    same_working_day = a.date() == b.date() and _is_working(a.date(), holidays)
    return working, working if same_working_day else n / 86400


def _norm(status: Any) -> str:
    return " ".join(str(status or "").casefold().split())


def _kept_periods(trans: List[Dict[str, Any]], a: pd.Timestamp, b: pd.Timestamp, starts: set, ends: set,
                  excluded: set):
    """(réentrée, périodes retenues, périodes retirées) entre a et b. Réentrée : au moins 2 entrées dans le
    statut de début, ou dans celui de fin, entre les bornes incluses ; seuls les séjours dans les statuts
    exclus sont alors retirés, les périodes contiguës étant fusionnées. Sans réentrée : [a, b] entier."""
    inside = [t for t in trans if a <= t["timestamp"] <= b]
    reentry = (sum(_norm(t.get("to_status")) in starts for t in inside) >= 2
               or sum(_norm(t.get("to_status")) in ends for t in inside) >= 2)
    if not reentry or not excluded:
        return reentry, [(a, b)], []
    # Statut à la date a (dernier passage jusqu'à a), puis séjours successifs jusqu'à b.
    before = [t for t in trans if t["timestamp"] <= a]
    current = before[-1].get("to_status") if before else None
    stays, since = [], a
    for t in inside:
        if t["timestamp"] > since:
            stays.append((since, t["timestamp"], current))
        current, since = t.get("to_status"), max(since, t["timestamp"])
    if b > since:
        stays.append((since, b, current))
    kept, dropped = [], []
    for x, y, status in stays:
        target = dropped if _norm(status) in excluded else kept
        if target and target[-1][1] == x:          # périodes contiguës fusionnées
            target[-1] = (target[-1][0], y)
        else:
            target.append((x, y))
    return reentry, kept, dropped


def anomaly_delay(transitions: List[Dict[str, Any]], start: Optional[pd.Timestamp], end: Optional[pd.Timestamp],
                  start_statuses: Iterable[str], end_statuses: Iterable[str], excluded_statuses: Iterable[str],
                  config: Optional[Dict[str, Any]] = None, working: bool = True,
                  holidays: Optional[set] = None) -> Optional[float]:
    """Délai d'une anomalie entre `start` et `end` (jours ouvrés de 8 h si `working`, sinon jours calendaires),
    selon la règle : réentrée -> statuts d'analyse retirés, périodes mesurées puis additionnées. None si une
    borne manque ou si la fin précède le début."""
    if start is None or end is None or pd.isna(start) or pd.isna(end) or end < start:
        return None
    trans = sorted((t for t in transitions or [] if t.get("timestamp") is not None), key=lambda t: t["timestamp"])
    holidays = _holidays(config) if holidays is None else holidays
    _, kept, _ = _kept_periods(trans, start, end, {_norm(x) for x in start_statuses},
                               {_norm(x) for x in end_statuses}, {_norm(x) for x in excluded_statuses})
    return sum(measure_period(a, b, config, holidays)[0 if working else 1] for a, b in kept)


def passage_time(transitions: List[Dict[str, Any]], start_statuses: Iterable[str], end_statuses: Iterable[str],
                 excluded_statuses: Iterable[str], config: Optional[Dict[str, Any]] = None,
                 holidays: Optional[set] = None) -> Optional[Dict[str, Any]]:
    """Délai du PREMIER passage au début au DERNIER passage à la fin. None sans ces deux passages. Renvoie
    début, fin, réentrée, jours ouvrés / calendaires retenus, temps non compté et périodes retenues."""
    starts, ends = {_norm(s) for s in start_statuses}, {_norm(s) for s in end_statuses}
    excluded = {_norm(s) for s in excluded_statuses}
    trans = sorted((t for t in transitions or [] if t.get("timestamp") is not None), key=lambda t: t["timestamp"])
    first_start = next((t["timestamp"] for t in trans if _norm(t.get("to_status")) in starts), None)
    last_end = next((t["timestamp"] for t in reversed(trans) if _norm(t.get("to_status")) in ends), None)
    if first_start is None or last_end is None:
        return None
    out = {"debut": first_start, "fin": last_end, "reentree": False, "erreur": None, "ouvres": None,
           "calendaires": None, "non_compte_ouvres": 0.0, "periodes": []}
    if last_end < first_start:
        out["erreur"] = "fin avant début"
        return out
    holidays = _holidays(config) if holidays is None else holidays
    reentry, kept, dropped = _kept_periods(trans, first_start, last_end, starts, ends, excluded)
    ouvres = calendaires = 0.0
    for a, b in kept:
        o, c = measure_period(a, b, config, holidays)
        ouvres, calendaires = ouvres + o, calendaires + c
    out.update(reentree=reentry, ouvres=ouvres, calendaires=calendaires, periodes=kept,
               non_compte_ouvres=sum(measure_period(a, b, config, holidays)[0] for a, b in dropped))
    return out


def round2(value: float, decimals: int = 2) -> float:
    """Arrondi d'AFFICHAGE au plus proche, demi vers le haut (1,625 -> 1,63), et non « au pair » comme round()."""
    from decimal import ROUND_HALF_UP, Decimal
    return float(Decimal(repr(float(value))).quantize(Decimal(1).scaleb(-decimals), rounding=ROUND_HALF_UP))


def format_decimal(value: Optional[float], decimals: int = 2) -> str:
    """Nombre à virgule (« 5,22 ») ; « — » si vide."""
    if value is None or (isinstance(value, float) and np.isnan(value)):
        return "—"
    return f"{round2(value, decimals):.{decimals}f}".replace(".", ",")


def format_working_days(value: Optional[float], hours_per_day: float = 8.0) -> str:
    """« x j hh h mm min » (1 jour = 8 h ouvrées, pas de semaines) avec le décimal entre parenthèses."""
    if value is None or (isinstance(value, float) and np.isnan(value)):
        return "—"
    minutes = int(round(float(value) * hours_per_day * 60))
    days, rest = divmod(minutes, int(hours_per_day * 60))
    h, m = divmod(rest, 60)
    return f"{days} j {h:02d} h {m:02d} min ({format_decimal(value)})"
