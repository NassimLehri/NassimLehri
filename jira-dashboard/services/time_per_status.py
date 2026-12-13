"""Temps passé par statut réel (goulots d'étranglement) : durées par statut, passages,
référence sur tickets fermés et tendance.

Extrait de services/flow.py, qui réexporte ces noms."""

from __future__ import annotations

from collections import defaultdict
from typing import Any, Callable, Dict, List, Optional

import numpy as np
import pandas as pd
import streamlit as st

from services.periods import period_start
from services.business_days import elapsed
from services.metrics import build_status_timeline_from_values, resolve_board_column
from services.df_fingerprint import HASH_FUNCS


# ---------------------------------------------------------------------
# Temps moyen par statut réel (détection de goulot d'étranglement)
# ---------------------------------------------------------------------
def _collect_durations_by_status(
    df: pd.DataFrame, group_key_fn: Optional[Callable[[str], str]] = None
) -> Dict[str, List[float]]:
    """
    Pour chaque ticket de `df`, calcule sa timeline complète de statuts et
    cumule, PAR STATUT (ou par GROUPE si `group_key_fn` est fourni — voir
    resolve_board_column, pour regrouper plusieurs statuts sous une même
    colonne de board), le temps total passé (en jours) — un ticket qui
    repasse plusieurs fois par le même statut/groupe compte comme UNE
    SEULE valeur cumulée, pas une par passage (y compris si deux passages
    sont séparés par un passage dans un AUTRE statut du même groupe : ex.
    "En cours de dev" -> "Code Review" -> "En cours de dev", si les deux
    appartiennent à la colonne "En développement", tout est cumulé dans
    CETTE colonne). Factorisé hors de compute_time_per_status() pour être
    réutilisable PAR SOUS-GROUPE (ex: une période de temps) sans dupliquer
    cette boucle — voir compute_time_per_status_trend().
    """
    durations_by_status: Dict[str, List[float]] = defaultdict(list)
    if df.empty or "_transitions" not in df.columns:
        return durations_by_status

    created_col = df["Date création"] if "Date création" in df.columns else pd.Series([None] * len(df))
    end_col = df["Date fermeture"] if "Date fermeture" in df.columns else pd.Series([None] * len(df))
    statut_col = df["Statut"] if "Statut" in df.columns else pd.Series([None] * len(df))

    for created, end_date, fallback_status, transitions in zip(
        created_col, end_col, statut_col, df["_transitions"]
    ):
        segments = build_status_timeline_from_values(
            created, end_date, transitions or [], fallback_status
        )

        cumulative_seconds_for_ticket: Dict[str, float] = defaultdict(float)
        for seg in segments:
            status = seg["status"]
            if not status:
                continue
            key = group_key_fn(status) if group_key_fn else status
            cumulative_seconds_for_ticket[key] += elapsed(seg["start"], seg["end"]).total_seconds()

        for status, total_seconds in cumulative_seconds_for_ticket.items():
            durations_by_status[status].append(total_seconds / 3600 / 24)

    return durations_by_status


# Un passage de moins d'1 heure dans un statut est considéré "quasi
# instantané" : typiquement un ticket dont les statuts ont été cliqués à la
# suite (mise à jour a posteriori) ou une transition automatique, pas du
# temps réellement passé à travailler dans ce statut.
INSTANT_PASSAGE_HOURS = 1.0


def _summarize_durations(durations: List[float], min_hours: float = 0.0) -> Optional[Dict[str, Any]]:
    """
    Résume les durées (en jours, une par ticket) d'un statut/colonne :
    moyenne, médiane, nombre de tickets retenus, et PART de passages quasi
    instantanés (< INSTANT_PASSAGE_HOURS) calculée sur TOUTES les durées,
    même quand `min_hours` en écarte une partie des statistiques — pour que
    cette part reste un diagnostic honnête de ce qui a été écarté.

    `min_hours` > 0 : ignore, pour la moyenne/médiane/le décompte, les
    tickets dont le temps cumulé dans ce statut est inférieur à ce seuil
    (0 = aucun filtre, comportement historique inchangé). Retourne None si
    plus aucun ticket ne reste après filtrage.
    """
    if not durations:
        return None
    instant_days = INSTANT_PASSAGE_HOURS / 24
    part_instant = round(sum(1 for d in durations if d < instant_days) / len(durations) * 100, 1)
    min_days = min_hours / 24
    kept = [d for d in durations if d >= min_days] if min_days > 0 else durations
    if not kept:
        return None
    # numpy plutôt qu'une pd.Series par appel (appelée des centaines de fois par la tendance
    # par période : ~10x plus rapide). Mêmes résultats : interpolation linéaire des quantiles,
    # comme pandas.
    values = np.asarray(kept, dtype=float)
    return {
        "mean": round(float(values.mean()), 2),
        "median": round(float(np.median(values)), 2),
        "p85": round(float(np.quantile(values, 0.85)), 2),
        "n": len(kept),
        "part_instant": part_instant,
    }


@st.cache_data(hash_funcs=HASH_FUNCS, show_spinner=False)
def compute_time_per_status(
    df: pd.DataFrame,
    column_lookup: Optional[Dict[str, str]] = None,
    group_label: str = "Statut",
    min_hours: float = 0.0,
) -> pd.DataFrame:
    """
    Temps moyen ET médian (par ticket ayant traversé ce statut, cumulé si
    le ticket y est repassé plusieurs fois) passé dans chaque statut RÉEL
    rencontré dans les tickets.

    `column_lookup` (voir services.metrics.build_board_column_lookup) :
    si fourni, regroupe plusieurs statuts sous une même COLONNE de board
    plutôt que de les distinguer individuellement (ex: "En cours de dev"
    et "Code Review" cumulés sous "En développement") — `group_label`
    permet alors de renommer la colonne "Statut" du résultat en "Colonne",
    pour que l'affichage reste cohérent avec ce qui est montré.

    La MÉDIANE est importante en plus de la moyenne : un seul ticket resté
    bloqué très longtemps dans un statut (oublié, en attente d'une équipe
    externe...) peut à lui seul gonfler fortement la moyenne d'un statut
    par ailleurs plutôt rapide pour la plupart des tickets — la médiane
    (valeur du milieu, insensible à ce genre de valeur extrême) donne alors
    une image plus fidèle du cas "typique". Un grand écart entre les deux
    est lui-même un signal : la distribution a une traîne, pas seulement
    un niveau.

    Réutilise la colonne interne "_transitions" (déjà extraite une seule
    fois dans build_tickets_dataframe, voir services/metrics.py) plutôt
    que de re-parser le changelog brut depuis des issues Jira — cette
    fonction recevait auparavant la liste d'issues BRUTES et reconstruisait
    l'historique complet depuis zéro à CHAQUE appel (donc à chaque
    interaction sur la page Flux), dupliquant un travail déjà fait une
    fois au chargement. Mesuré : ~120ms économisés par appel sur 2000
    tickets (v58) ; le passage à moyenne+médiane (collecte des durées
    individuelles par ticket plutôt qu'une simple somme cumulée) a été
    revérifié pour ne pas réintroduire de coût significatif (v86).

    Prend directement le DataFrame déjà filtré (respecte donc les filtres
    de la sidebar automatiquement, sans paramètre `ticket_keys` séparé).
    """
    columns = [group_label, "Temps moyen (j)", "Temps médian (j)", "Temps P85 (j)", "Nb tickets", "Part < 1h (%)"]
    group_key_fn = (lambda status: resolve_board_column(status, column_lookup)) if column_lookup else None
    durations_by_status = _collect_durations_by_status(df, group_key_fn)

    if not durations_by_status:
        return pd.DataFrame(columns=columns)

    rows = []
    for status, durations in durations_by_status.items():
        summary = _summarize_durations(durations, min_hours)
        if summary is None:
            continue
        rows.append(
            {
                group_label: status,
                "Temps moyen (j)": summary["mean"],
                "Temps médian (j)": summary["median"],
                "Temps P85 (j)": summary["p85"],
                "Nb tickets": summary["n"],
                "Part < 1h (%)": summary["part_instant"],
            }
        )
    if not rows:
        return pd.DataFrame(columns=columns)

    return pd.DataFrame(rows, columns=columns).sort_values("Temps moyen (j)", ascending=False).reset_index(drop=True)


def list_status_passages(
    df: pd.DataFrame,
    config: Dict[str, Any],
    key: str,
    column_lookup: Optional[Dict[str, str]] = None,
) -> pd.DataFrame:
    """
    Un enregistrement par ticket FERMÉ ayant traversé le statut `key` (ou la
    colonne `key` si `column_lookup` est fourni) : temps cumulé en minutes,
    nombre de segments, date de première entrée. Sert à VÉRIFIER, ticket par
    ticket, ce que résument les moyennes/médianes/percentiles de
    compute_time_per_status() — même population (tickets fermés), même
    cumul par ticket (somme des segments, y compris plusieurs passages),
    donc les deux vues sont strictement cohérentes (testé).

    "Nb segments" compte les segments de la chronologie : en mode colonne, un
    passage entre deux statuts de la même colonne en ajoute un.
    """
    columns = ["Ticket", "Type", "Date fermeture", "Temps cumulé (min)", "Nb segments", "Première entrée"]
    if df.empty or "_transitions" not in df.columns or "Statut" not in df.columns:
        return pd.DataFrame(columns=columns)

    closing_statuses = config.get("closing_statuses", [])
    closed_df = df[df["Statut"].isin(closing_statuses)]
    if closed_df.empty:
        return pd.DataFrame(columns=columns)

    group_key_fn = (lambda status: resolve_board_column(status, column_lookup)) if column_lookup else None
    n = len(closed_df)
    created_col = closed_df["Date création"] if "Date création" in closed_df.columns else pd.Series([None] * n)
    end_col = closed_df["Date fermeture"] if "Date fermeture" in closed_df.columns else pd.Series([None] * n)
    type_col = closed_df["Type"] if "Type" in closed_df.columns else pd.Series([None] * n)

    rows = []
    for ticket, type_, created, end_date, fallback_status, transitions in zip(
        closed_df["Ticket"], type_col, created_col, end_col, closed_df["Statut"], closed_df["_transitions"]
    ):
        segments = build_status_timeline_from_values(created, end_date, transitions or [], fallback_status)
        total_seconds = 0.0
        nb_segments = 0
        first_entry = None
        for seg in segments:
            status = seg["status"]
            if not status:
                continue
            seg_key = group_key_fn(status) if group_key_fn else status
            if seg_key != key:
                continue
            total_seconds += elapsed(seg["start"], seg["end"]).total_seconds()
            nb_segments += 1
            first_entry = seg["start"] if first_entry is None else min(first_entry, seg["start"])
        if nb_segments:
            rows.append(
                {
                    "Ticket": ticket,
                    "Type": type_,
                    "Date fermeture": end_date,
                    "Temps cumulé (min)": round(total_seconds / 60, 1),
                    "Nb segments": nb_segments,
                    "Première entrée": first_entry,
                }
            )
    return pd.DataFrame(rows, columns=columns)


def build_status_durations_long(df: pd.DataFrame, config: Dict[str, Any]) -> pd.DataFrame:
    """
    Durées PAR STATUT, une ligne par (ticket, statut traversé) : temps cumulé
    (somme de tous les passages dans ce statut), nombre de segments, première
    entrée, dernière sortie. Format "long" fait pour être comparé ligne à
    ligne à un autre outil (ex: colonne « Time in status » de Jira Structure)
    en joignant sur la clé du ticket — les durées PAR PHASE de l'export
    Tickets (Développement, Tests...) ne se comparent pas à des durées par
    statut (voir VERSION_HISTORY.txt, v101).

    Même moteur que compute_time_per_status/list_status_passages
    (build_status_timeline_from_values) : les chiffres sont donc cohérents
    avec ceux affichés dans l'onglet Aging WIP. Durées en jours CALENDAIRES
    (24 h/jour, pas de jours ouvrés). Pour un ticket encore ouvert, le dernier
    segment court jusqu'au moment de l'export ("Ticket ouvert" = True).
    """
    columns = [
        "Ticket", "Type", "Statut actuel", "Ticket ouvert", "Statut traversé",
        "Temps cumulé (j)", "Temps cumulé (h)", "Nb segments", "Première entrée", "Dernière sortie",
    ]
    if df.empty or "_transitions" not in df.columns or "Statut" not in df.columns:
        return pd.DataFrame(columns=columns)

    n = len(df)
    created_col = df["Date création"] if "Date création" in df.columns else pd.Series([None] * n)
    end_col = df["Date fermeture"] if "Date fermeture" in df.columns else pd.Series([None] * n)
    type_col = df["Type"] if "Type" in df.columns else pd.Series([None] * n)

    rows = []
    for ticket, type_, created, end_date, current_status, transitions in zip(
        df["Ticket"], type_col, created_col, end_col, df["Statut"], df["_transitions"]
    ):
        segments = build_status_timeline_from_values(created, end_date, transitions or [], current_status)
        per_status: Dict[str, Dict[str, Any]] = {}
        for seg in segments:
            status = seg["status"]
            if not status:
                continue
            acc = per_status.setdefault(status, {"seconds": 0.0, "n": 0, "first": seg["start"], "last": seg["end"]})
            acc["seconds"] += elapsed(seg["start"], seg["end"]).total_seconds()
            acc["n"] += 1
            acc["first"] = min(acc["first"], seg["start"])
            acc["last"] = max(acc["last"], seg["end"])
        is_open = end_date is None or pd.isna(end_date)
        for status, acc in per_status.items():
            rows.append(
                {
                    "Ticket": ticket,
                    "Type": type_,
                    "Statut actuel": current_status,
                    "Ticket ouvert": is_open,
                    "Statut traversé": status,
                    "Temps cumulé (j)": round(acc["seconds"] / 86400, 4),
                    "Temps cumulé (h)": round(acc["seconds"] / 3600, 2),
                    "Nb segments": acc["n"],
                    "Première entrée": acc["first"],
                    "Dernière sortie": acc["last"],
                }
            )
    return pd.DataFrame(rows, columns=columns)


def compute_time_per_status_closed_reference(
    df: pd.DataFrame,
    config: Dict[str, Any],
    column_lookup: Optional[Dict[str, str]] = None,
    group_label: str = "Statut",
) -> pd.DataFrame:
    """
    Référence historique de temps par statut (ou par colonne de board, voir
    `column_lookup`), calculée UNIQUEMENT sur les tickets déjà FERMÉS
    (closing_statuses, config/workflow.yaml) — sert à comparer l'âge d'un
    ticket encore ouvert (Aging WIP) à ce qui est historiquement normal
    pour CE statut précis, plutôt qu'au Cycle Time global tous statuts
    confondus (déjà utilisé ailleurs sur l'onglet Aging WIP, mais qui ne
    distingue pas "En cours de dev" de "En test" — deux statuts au rythme
    très différent).

    Restreindre aux tickets fermés AVANT de réutiliser
    compute_time_per_status() (pas de nouveau calcul, juste un DataFrame
    pré-filtré en entrée) donne des durées par statut COMPLÈTES (un ticket
    encore ouvert a un dernier segment tronqué à "maintenant", qui grossit
    chaque jour — le mélanger à des durées achevées fausserait la
    référence).
    """
    closing_statuses = config.get("closing_statuses", [])
    if df.empty or "Statut" not in df.columns:
        return compute_time_per_status(df, column_lookup, group_label)
    closed_df = df[df["Statut"].isin(closing_statuses)]
    return compute_time_per_status(closed_df, column_lookup, group_label)


def compute_time_per_status_trend(
    df: pd.DataFrame,
    config: Dict[str, Any],
    freq: str = "ME",
    min_tickets: int = 5,
    column_lookup: Optional[Dict[str, str]] = None,
    group_label: str = "Statut",
    min_hours: float = 0.0,
) -> pd.DataFrame:
    """
    Temps moyen ET médian par statut, PAR PÉRIODE plutôt qu'en instantané
    unique — pour voir si un statut particulier s'améliore, se dégrade, ou
    reste stable dans le temps. Calculé sur les tickets FERMÉS uniquement
    (même raison que compute_time_per_status_closed_reference : une durée
    encore en cours grossirait avec le temps, faussant la période à
    laquelle elle serait rattachée).

    Chaque ticket fermé est rattaché à la période de SA DATE DE FERMETURE
    (pas sa date de création) : c'est à ce moment-là que son temps passé
    dans chaque statut devient définitivement connu.

    `min_tickets` : sous ce seuil, une moyenne/médiane calculée sur trop
    peu de tickets fermés dans la période n'est pas fiable — la ligne est
    simplement omise pour cette période/statut (contrairement aux autres
    tendances de cette page qui gardent la période avec une valeur vide,
    ici le nombre de STATUTS en jeu rendrait un DataFrame truffé de trous
    difficile à lire ; filtré plutôt qu'affiché vide).
    """
    columns = ["Période", group_label, "Temps moyen (j)", "Temps médian (j)", "Temps P85 (j)", "Nb tickets"]
    closing_statuses = config.get("closing_statuses", [])
    if df.empty or "Statut" not in df.columns or "Date fermeture" not in df.columns:
        return pd.DataFrame(columns=columns)

    closed_df = df[df["Statut"].isin(closing_statuses)].dropna(subset=["Date fermeture"]).copy()
    if closed_df.empty:
        return pd.DataFrame(columns=columns)
    closed_df["Date fermeture"] = pd.to_datetime(closed_df["Date fermeture"])

    group_key_fn = (lambda status: resolve_board_column(status, column_lookup)) if column_lookup else None

    rows = []
    for periode, group in closed_df.groupby(pd.Grouper(key="Date fermeture", freq=freq)):
        if group.empty:
            continue
        durations_by_status = _collect_durations_by_status(group, group_key_fn)
        for status, durations in durations_by_status.items():
            summary = _summarize_durations(durations, min_hours)
            if summary is None or summary["n"] < min_tickets:
                continue
            rows.append(
                {
                    "Période": period_start(periode, freq),
                    group_label: status,
                    "Temps moyen (j)": summary["mean"],
                    "Temps médian (j)": summary["median"],
                    "Temps P85 (j)": summary["p85"],
                    "Nb tickets": summary["n"],
                }
            )

    return pd.DataFrame(rows, columns=columns)


# ---------------------------------------------------------------------
# Séjours par statut (rapport Lean : « Séjours < 1 h ouvrée », tickets en cours, ancienneté)
# ---------------------------------------------------------------------
STAYS_COLUMNS = ["Statut", "Séjours terminés", "Séjours < 1 h", "Séjours < 1 h (%)", "Tickets en cours",
                 "Ancienneté médiane dans le statut (j)"]


def compute_status_stays(df: pd.DataFrame, config: Dict[str, Any], minutes: float = 60.0,
                         now: Optional[pd.Timestamp] = None) -> pd.DataFrame:
    """Voir _status_stays. `now` fait partie de la clé de cache : sans valeur, l'heure en cours (arrondie à
    l'heure) est prise, pour que l'ancienneté des séjours en cours ne reste pas figée."""
    from services.jira_fields import now_local
    return _status_stays(df, config, minutes, pd.Timestamp(now) if now is not None else now_local().floor("h"))


@st.cache_data(hash_funcs=HASH_FUNCS, show_spinner=False, max_entries=20)
def _status_stays(df: pd.DataFrame, config: Dict[str, Any], minutes: float, now: pd.Timestamp) -> pd.DataFrame:
    """Par statut : séjours TERMINÉS (chaque passage compte, à la différence de compute_time_per_status qui cumule
    par ticket), part de ceux de moins de `minutes` (statut franchi presque aussitôt, souvent régularisé après
    coup), tickets qui y sont aujourd'hui et ancienneté médiane de leur séjour en cours. Durées en jours
    calendaires ou ouvrés selon delay_days ; les statuts de fin et d'annulation ne sont pas des séjours."""
    from services.metrics import normalize_team_key as _norm   # comme history_quality.short_stays_share
    if df is None or df.empty or "_transitions" not in df.columns:
        return pd.DataFrame(columns=STAYS_COLUMNS)
    final = {_norm(s) for s in (config.get("closing_statuses") or []) + (config.get("cancelled_statuses") or [])}
    limit = pd.Timedelta(minutes=minutes)
    done: Dict[str, List[int]] = defaultdict(lambda: [0, 0])
    current: Dict[str, List[float]] = defaultdict(list)
    created_col = df["Date création"] if "Date création" in df.columns else pd.Series([None] * len(df))
    statut_col = df["Statut"] if "Statut" in df.columns else pd.Series([None] * len(df))
    for created, status_now, transitions in zip(created_col, statut_col, df["_transitions"]):
        segments = build_status_timeline_from_values(created, None, transitions or [], status_now)
        for i, seg in enumerate(segments):
            status = seg["status"]
            if not status or _norm(status) in final:
                continue
            if i == len(segments) - 1:   # séjour en cours (le ticket n'est pas dans un statut de fin)
                if _norm(status_now) not in final:
                    start = pd.Timestamp(seg["start"])
                    ref = now.tz_localize(start.tzinfo) if start.tzinfo and not now.tzinfo else now
                    current[status].append(elapsed(start, ref).total_seconds() / 86400)
                continue
            stat = done[status]
            stat[0] += 1
            stat[1] += elapsed(seg["start"], seg["end"]) < limit
    rows = []
    for status in set(done) | set(current):
        n, short = done.get(status, (0, 0))
        ages = current.get(status, [])
        rows.append([status, n, short, round(100 * short / n, 1) if n else None, len(ages),
                     round(float(np.median(ages)), 1) if ages else None])
    out = pd.DataFrame(rows, columns=STAYS_COLUMNS)
    return out.sort_values(["Séjours terminés", "Tickets en cours"], ascending=False).reset_index(drop=True)


SHORT_STAYS_ALERT_PCT = 30   # au-delà : temps par statut peu fiables (rapport Lean : 51 % des séjours < 1 h)


def fmt_pct(value: float) -> str:
    return f"{value:.0f} %" if float(value).is_integer() or value >= 10 else f"{value:.1f} %".replace(".", ",")


def short_stays_summary(stays: pd.DataFrame) -> Dict[str, Any]:
    """Part globale des séjours de moins d'une heure (tous statuts)."""
    total = int(stays["Séjours terminés"].sum()) if not stays.empty else 0
    short = int(stays["Séjours < 1 h"].sum()) if not stays.empty else 0
    return {"sejours": total, "courts": short, "part": round(100 * short / total, 1) if total else None}
