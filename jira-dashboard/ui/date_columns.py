"""
ui/date_columns.py
==================
Colonnes de DATES des tableaux : gardées en vraies dates (tri chronologique quand on clique sur l'en-tête)
et affichées au format français. Une date transformée en texte « 25/02/2026 » se triait par ordre
alphabétique (01/12/2025 avant 02/10/2025) : à éviter dans st.dataframe.
"""

from __future__ import annotations

from typing import Dict

import pandas as pd
import streamlit as st

DATETIME_FMT, DATE_FMT = "DD/MM/YYYY HH:mm", "DD/MM/YYYY"

# Colonne « Période » : libellé de la période (« 02/2026 », « T1 2026 »...) plutôt qu'une date de début ou
# de fin de mois, qui laisse croire à une mesure faite ce jour-là. La valeur reste la date de début : tri juste.
PERIOD_FMT = {"Semaine": "[Sem. du] DD/MM/YYYY", "Mois": "MM/YYYY", "Trimestre": "[T]Q YYYY", "Année": "YYYY"}


def period_label(ts: pd.Timestamp, granularity: str) -> str:
    """Libellé texte d'une période (exports CSV), même rendu que PERIOD_FMT."""
    if pd.isna(ts):
        return ""
    if granularity == "Semaine":
        return ts.strftime("Sem. du %d/%m/%Y")
    if granularity == "Trimestre":
        return f"T{ts.quarter} {ts.year}"
    if granularity == "Année":
        return str(ts.year)
    return ts.strftime("%m/%Y")


def date_column_config(df: pd.DataFrame, with_time: bool = True, period: str = None) -> Dict[str, object]:
    """column_config de st.dataframe pour toutes les colonnes de dates de `df`. `period` (granularité :
    Semaine, Mois, Trimestre, Année) : la colonne « Période » est affichée comme un libellé de période."""
    config = {}
    for col in df.columns:
        if pd.api.types.is_datetime64_any_dtype(df[col]):
            if period and col == "Période":
                config[col] = st.column_config.DateColumn(col, format=PERIOD_FMT.get(period, DATE_FMT))
            else:
                config[col] = (st.column_config.DatetimeColumn(col, format=DATETIME_FMT) if with_time
                               else st.column_config.DateColumn(col, format=DATE_FMT))
    return config


def dates_as_text(df: pd.DataFrame, with_time: bool = True, period: str = None) -> pd.DataFrame:
    """Copie de `df` avec les dates en texte JJ/MM/AAAA [HH:MM] (exports CSV lisibles dans Excel) ; avec
    `period`, la colonne « Période » devient son libellé (« 02/2026 »)."""
    fmt = "%d/%m/%Y %H:%M" if with_time else "%d/%m/%Y"
    out = df.copy()
    for col in out.columns:
        if pd.api.types.is_datetime64_any_dtype(out[col]):
            if period and col == "Période":
                out[col] = [period_label(v, period) for v in out[col]]
            else:
                out[col] = out[col].dt.strftime(fmt)
    return out


def blank_missing_text(df: pd.DataFrame) -> pd.DataFrame:
    """Copie de `df` où les cases texte vides s'affichent vides (au lieu de « None » en gris)."""
    out = df.copy()
    for col in out.columns:
        if out[col].dtype == object or pd.api.types.is_string_dtype(out[col]):
            out[col] = out[col].astype(object).where(out[col].notna(), "")
    return out


def jira_link_config(df: pd.DataFrame, jira_url: str, column: str = "Ticket"):
    """Remplace la clé par un lien vers Jira (le texte affiché reste la clé). Renvoie (df, column_config)."""
    if not jira_url or column not in df.columns:
        return df, {}
    out = df.copy()
    base = jira_url.rstrip("/") + "/browse/"
    out[column] = [base + str(k) if pd.notna(k) and str(k) else k for k in out[column]]
    return out, {column: st.column_config.LinkColumn(column, display_text=r".*/browse/(.*)$")}
