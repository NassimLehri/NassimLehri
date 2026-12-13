"""Étiquetage des périodes (semaine, mois, trimestre...) par leur DÉBUT.

Extrait de services/flow.py, qui réexporte ces noms."""

from __future__ import annotations

import pandas as pd


_PERIOD_FREQ_MAP = {"W": "W", "ME": "M", "M": "M", "QE": "Q", "Q": "Q", "YE": "Y", "Y": "Y", "A": "Y"}


def period_start(value, freq: str):
    """
    Étiquette d'une période = son DÉBUT (et non sa fin).

    pandas (resample / Grouper avec "ME", "QE", "YE", "W") étiquette chaque
    période par sa date de FIN (31 oct. pour octobre, 31 déc. pour le T4,
    dimanche pour la semaine). Sur un graphique, le mois en cours semblait
    alors appartenir au mois SUIVANT (voire au futur). On ramène donc
    chaque étiquette au premier jour de sa période. Accepte un Timestamp
    ou une Series ; "D" (jour) est renvoyé tel quel.
    """
    if str(freq).upper() == "2QE":
        # Semestre : l'étiquette pandas est la fin du 2e trimestre du bloc ;
        # le début est le 1er jour du trimestre précédent.
        if isinstance(value, pd.Series):
            return (pd.to_datetime(value).dt.to_period("Q") - 1).dt.start_time
        return (pd.Timestamp(value).to_period("Q") - 1).start_time
    code = _PERIOD_FREQ_MAP.get(str(freq).split("-")[0].upper() if freq else "")
    if code is None:
        return value
    if isinstance(value, pd.Series):
        return pd.to_datetime(value).dt.to_period(code).dt.start_time
    ts = pd.Timestamp(value)
    return ts.to_period(code).start_time
