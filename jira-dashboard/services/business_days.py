"""
services/business_days.py
=========================
Durées en jours CALENDAIRES (par défaut) ou en jours OUVRÉS (clé delay_days de
workflow.yaml), appliquées à toutes les durées calculées depuis l'historique
(Lead Time, Cycle Time, phases, délais d'anomalies, temps par statut, travail vs
attente).

En jours ouvrés, le temps qui tombe un samedi, un dimanche ou un jour férié
(non_working_days) ne compte pas : une anomalie ouverte le vendredi à 17 h et
corrigée le lundi à 9 h compte 16 heures (0,67 j) au lieu de 2,67 jours. Les dates
sont lues dans le fuseau configuré (clé timezone) : un samedi est un samedi à
l'heure locale.
"""

from __future__ import annotations

from typing import Iterable, Optional

import numpy as np
import pandas as pd

CALENDAIRES, OUVRES = "calendaires", "ouvres"
_ALIASES = {"calendaires": CALENDAIRES, "calendaire": CALENDAIRES, "ouvres": OUVRES, "ouvrés": OUVRES,
            "ouvre": OUVRES, "ouvré": OUVRES}

_working = False
_holidays = np.array([], dtype="datetime64[D]")
_DAY = pd.Timedelta(days=1)


def is_working_mode(mode: Optional[str]) -> bool:
    """« ouvrés » (ou variantes) -> True, « calendaires » -> False ; ValueError sinon."""
    key = str(mode or CALENDAIRES).strip().lower()
    if key not in _ALIASES:
        raise ValueError(f"valeur « {mode} » inconnue : « calendaires » ou « ouvrés »")
    return _ALIASES[key] == OUVRES


def set_delay_days(mode: Optional[str], holidays: Optional[Iterable] = None) -> None:
    """Fixe le mode de décompte ; ValueError si le mode ou une date de jour férié est invalide."""
    global _working, _holidays
    key = str(mode or CALENDAIRES).strip().lower()
    if key not in _ALIASES:
        raise ValueError(f"delay_days doit valoir « calendaires » ou « ouvrés », pas « {mode} »")
    _working = _ALIASES[key] == OUVRES
    _holidays = np.array(sorted({pd.Timestamp(d).strftime("%Y-%m-%d") for d in (holidays or [])}),
                         dtype="datetime64[D]")


def working_days_enabled() -> bool:
    return _working


def _is_working(day: pd.Timestamp) -> bool:
    return bool(np.is_busday(np.datetime64(day.strftime("%Y-%m-%d"), "D"), holidays=_holidays))


def working_timedelta(start: pd.Timestamp, end: pd.Timestamp) -> pd.Timedelta:
    """Temps entre start et end hors week-ends et jours fériés (journées entières non ouvrées)."""
    if end <= start:
        return pd.Timedelta(0)
    d0, d1 = start.normalize(), end.normalize()
    if d0 == d1:
        return end - start if _is_working(d0) else pd.Timedelta(0)
    total = pd.Timedelta(0)
    if _is_working(d0):
        total += (d0 + _DAY) - start
    if _is_working(d1):
        total += end - d1
    first_full, last_full = d0 + _DAY, d1            # journées entières : [first_full, last_full)
    if last_full > first_full:
        n = np.busday_count(np.datetime64(first_full.strftime("%Y-%m-%d"), "D"),
                            np.datetime64(last_full.strftime("%Y-%m-%d"), "D"), holidays=_holidays)
        total += int(n) * _DAY
    return total


def _dst_shift(start: pd.Timestamp, end: pd.Timestamp) -> pd.Timedelta:
    """Changement d'heure entre deux dates LOCALES (sans fuseau) : les dates étant converties à l'heure
    locale (clé timezone), une durée qui traverse le passage à l'heure d'été (ou d'hiver) gagnait ou
    perdait 1 h. Renvoie (décalage UTC à la fin − décalage au début), à retrancher."""
    from services.jira_fields import local_timezone
    tz = local_timezone()
    if tz is None:
        return pd.Timedelta(0)
    try:
        return pd.Timedelta(tz.utcoffset(end.to_pydatetime()) - tz.utcoffset(start.to_pydatetime()))
    except (AttributeError, ValueError, OverflowError):
        return pd.Timedelta(0)


def elapsed(start: pd.Timestamp, end: pd.Timestamp, working: Optional[bool] = None) -> pd.Timedelta:
    """Durée RÉELLE entre deux dates locales, en calendaire ou en ouvré (mode configuré, ou `working`
    pour forcer : ex. délais d'anomalies en jours ouvrés via anomaly_delay_days)."""
    use_working = _working if working is None else working
    raw = working_timedelta(start, end) if use_working else end - start
    return max(raw - _dst_shift(start, end), pd.Timedelta(0))
