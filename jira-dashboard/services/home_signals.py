"""
services/home_signals.py
========================
Signaux automatiques de l'Accueil : ce qui a bougé ou demande une action, en phrases courtes, sur la
sélection (filtres de la barre latérale). Chaque signal a un niveau (« alerte » ou « info »), un texte et la
page où creuser. Inspiré des « constats » et « points d'attention » des rapports Lean et anomalies.

- Attente qui augmente : étape d'attente dont la médiane a au moins doublé (et pris 0,5 j) sur les tickets
  terminés des 30 derniers jours vs les 30 précédents (VSM, 5 tickets au moins de chaque côté).
- Étapes au-delà de leur seuil d'alerte (vsm_step_alert_days), sur les 30 derniers jours.
- Anomalies urgentes (anomaly_urgent_priorities) ouvertes sans changement de statut depuis `idle_days` jours.
- Stock qui grossit : plus de tickets créés que terminés sur 30 jours (écart d'au moins 5 et de 20 %).
- Tickets ouverts plus vieux que le P85 du Lead Time de leur type (tickets terminés sur 6 mois) : bons
  candidats pour une revue de file.
- Alertes de fiabilité (v199, « points d'attention » du rapport Lean) :
  · séjours courts : au moins 30 % des séjours dans un statut durent moins d'une heure (statuts régularisés
    après coup ?) : temps par statut et VSM peu fiables ;
  · priorités : part des tickets créés en priorité haute sur 90 jours en hausse d'au moins 10 points (et
    au moins 50 %) par rapport aux 90 jours précédents ;
  · retours : part des tickets terminés avec un aller-retour sur 90 jours en hausse d'au moins 10 points.

Seuils réglables dans workflow.yaml (clé home_signals, v193 ; valeurs par défaut ci-dessous, DEFAULTS) :
    home_signals:
      attente_facteur: 2            # médiane d'attente multipliée par au moins ...
      attente_hausse_min_jours: 0.5 # ... et en hausse d'au moins ... jours
      anomalie_inactive_jours: 10   # anomalie urgente sans changement de statut depuis ... jours
      stock_ecart_min: 5            # créés - terminés sur 30 j : au moins ... tickets
      stock_ecart_pct: 20           # ... et au moins ... % des terminés
      anciennete_percentile: 85     # ticket ouvert plus vieux que ce percentile du Lead Time de son type
      sejours_courts_pct: 30        # part des séjours de moins d'une heure
      priorites_hausse_points: 10   # hausse de la part créée en priorité haute (points de %)
      retours_hausse_points: 10     # hausse de la part de tickets avec aller-retour (points de %)
      nb_max: 6                     # nombre de signaux affichés
      desactives: [stock]           # signaux masqués : attente, seuil, anomalies, stock, anciennete,
                                    # sejours_courts, priorites, retours
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional

import pandas as pd

ALERT, INFO = "alerte", "info"

DEFAULTS: Dict[str, float] = {
    "attente_facteur": 2.0,
    "attente_hausse_min_jours": 0.5,
    "anomalie_inactive_jours": 10,
    "stock_ecart_min": 5,
    "stock_ecart_pct": 20,
    "anciennete_percentile": 85,
    "sejours_courts_pct": 30,
    "priorites_hausse_points": 10,
    "retours_hausse_points": 10,
    "nb_max": 6,
}
SIGNAL_NAMES = ("attente", "seuil", "anomalies", "stock", "anciennete", "sejours_courts", "priorites", "retours")
MIN_TICKETS = 10   # en dessous, une part en % ne veut rien dire


def _key(text: Any) -> str:
    import unicodedata
    text = unicodedata.normalize("NFKD", str(text))
    return "".join(c for c in text if unicodedata.category(c) != "Mn").strip().lower().replace(" ", "_")


def settings(config: Dict[str, Any]) -> Dict[str, Any]:
    """Seuils effectifs : DEFAULTS complétés par home_signals (accents / casse des clés indifférents ;
    valeur non numérique ou négative ignorée), plus la liste des signaux désactivés."""
    out: Dict[str, Any] = dict(DEFAULTS)
    raw = config.get("home_signals") or {}
    if not isinstance(raw, dict):
        raw = {}
    for name, value in raw.items():
        key = _key(name)
        if key in DEFAULTS:
            try:
                number = float(value)
            except (TypeError, ValueError):
                continue
            if number >= 0:
                out[key] = number
    disabled = raw.get(next((k for k in raw if _key(k) == "desactives"), "desactives")) or []
    out["desactives"] = {_key(v) for v in (disabled if isinstance(disabled, list) else [disabled])}
    return out


def unknown_settings(config: Dict[str, Any]) -> List[str]:
    """Clés ou noms de signaux inconnus dans home_signals (contrôle de configuration)."""
    raw = config.get("home_signals")
    if not isinstance(raw, dict):
        return [] if raw is None else ["home_signals (doit être un dictionnaire)"]
    bad = [str(k) for k in raw if _key(k) not in DEFAULTS and _key(k) != "desactives"]
    bad += [f"desactives : {v}" for v in settings(config)["desactives"] if v not in SIGNAL_NAMES]
    return bad


def _signal(level: str, text: str, page: str, tab: Optional[str] = None) -> Dict[str, Any]:
    """Signal ; `tab` = onglet ouvert par le lien (services/tab_links.py)."""
    return {"niveau": level, "texte": text, "page": page, "onglet": tab}


def _naive(ts: pd.Timestamp) -> pd.Timestamp:
    ts = pd.Timestamp(ts)
    return ts.tz_localize(None) if ts.tzinfo else ts


def _dates(df: pd.DataFrame, col: str) -> pd.Series:
    s = pd.to_datetime(df[col], errors="coerce") if col in df.columns else pd.Series(pd.NaT, index=df.index)
    try:
        return s.dt.tz_localize(None)
    except TypeError:
        return s


def wait_signals(df: pd.DataFrame, config: Dict[str, Any], now: pd.Timestamp) -> List[Dict[str, str]]:
    from services.vsm import WAIT, compute_vsm, over_threshold
    opts = settings(config)
    if "_transitions" not in df.columns or "Date fermeture" not in df.columns:
        return []
    done = _dates(df, "Date fermeture")
    cur = df[(done > now - pd.Timedelta(days=30)) & (done <= now)]
    prev = df[(done > now - pd.Timedelta(days=60)) & (done <= now - pd.Timedelta(days=30))]
    if len(cur) < 5:
        return []
    a, _ = compute_vsm(cur, config, include_upstream=False)
    out = []
    if len(prev) >= 5 and "attente" not in opts["desactives"]:
        b, _ = compute_vsm(prev, config, include_upstream=False)
        before = b.set_index("Étape")
        for _, r in a[a["Nature"] == WAIT].iterrows():
            if r["Étape"] not in before.index or r["Nb tickets"] < 5 or before.loc[r["Étape"], "Nb tickets"] < 5:
                continue
            old, new = float(before.loc[r["Étape"], "Médiane (j)"]), float(r["Médiane (j)"])
            if new >= opts["attente_facteur"] * old and new - old >= opts["attente_hausse_min_jours"]:
                out.append(_signal(ALERT, f"L'attente en « {r['Étape']} » a augmenté : médiane {new:.1f} j sur 30 j "
                                          f"contre {old:.1f} j les 30 jours précédents.", "vues/03_Flux.py", "vsm"))
    for _, r in (over_threshold(a).iterrows() if "seuil" not in opts["desactives"] else []):
        out.append(_signal(ALERT, f"« {r['Étape']} » dépasse son seuil d'alerte : médiane {r['Médiane (j)']:.1f} j "
                                  f"pour un seuil de {float(r['Seuil (j)']):g} j (tickets terminés sur 30 j).",
                           "vues/03_Flux.py", "vsm"))
    return out


def idle_urgent_anomalies(df: pd.DataFrame, config: Dict[str, Any], now: pd.Timestamp,
                          idle_days: Optional[float] = None) -> List[Dict[str, str]]:
    if idle_days is None:
        idle_days = settings(config)["anomalie_inactive_jours"]
    if "Type Groupe" not in df.columns or "Priorité" not in df.columns:
        return []
    urgent = set(config.get("anomaly_urgent_priorities") or ["High", "Highest"])
    closing = set(config.get("closing_statuses") or []) | set(config.get("cancelled_statuses") or [])
    open_ = df[(df["Type Groupe"] == "anomaly") & df["Priorité"].isin(urgent) & df["Date fermeture"].isna()
               & ~df["Statut"].isin(closing)] if "Date fermeture" in df.columns else df.iloc[0:0]
    idle = []
    for _, r in open_.iterrows():
        trans = r.get("_transitions") or []
        last = trans[-1]["timestamp"] if trans else r.get("Date création")
        if last is None or pd.isna(last):
            continue
        days = (now - _naive(last)).total_seconds() / 86400
        if days >= idle_days:
            idle.append((days, r["Ticket"], r.get("Statut")))
    if not idle:
        return []
    idle.sort(reverse=True)
    names = ", ".join(f"{k} ({s}, {d:.0f} j)" for d, k, s in idle[:5]) + (" ..." if len(idle) > 5 else "")
    return [_signal(ALERT, f"{len(idle)} anomalie(s) urgente(s) sans changement de statut depuis {idle_days:g} jours "
                           f"ou plus : {names}.", "vues/06_Tests_Xray.py", "anomalies")]


def stock_signal(df: pd.DataFrame, now: pd.Timestamp, min_gap: float = 5, pct: float = 20) -> List[Dict[str, str]]:
    if "Date création" not in df.columns or "Date fermeture" not in df.columns:
        return []
    created = _dates(df, "Date création")
    done = _dates(df, "Date fermeture")
    since = now - pd.Timedelta(days=30)
    n_in = int(((created > since) & (created <= now)).sum())
    n_out = int(((done > since) & (done <= now)).sum())
    if n_in - n_out >= max(min_gap, pct / 100 * max(n_out, 1), 1):
        return [_signal(INFO, f"Le stock grossit : {n_in} tickets créés pour {n_out} terminés sur 30 jours "
                              f"(+{n_in - n_out}).", "vues/03_Flux.py", "cfd")]
    return []


AGED_COLUMNS = ["Ticket", "Type", "Statut", "Priorité", "Âge (j)", "Repère P85 du type (j)", "Dépassement (j)"]


def aged_open_tickets(df: pd.DataFrame, now: pd.Timestamp, percentile: float = 85, min_closed: int = 10,
                      months: int = 6) -> pd.DataFrame:
    """Tickets ouverts plus vieux que le P`percentile` du Lead Time de leur type (tickets terminés sur `months`
    mois, au moins `min_closed` par type) : les candidats d'une revue de file (rapport Lean). Âge = depuis la
    création, en jours calendaires (le Lead Time suit delay_days ; en jours ouvrés le repère est donc prudent)."""
    if df is None or df.empty or not {"Lead Time (j)", "Type", "Date fermeture"} <= set(df.columns):
        return pd.DataFrame(columns=AGED_COLUMNS)
    now = _naive(now)
    done = _dates(df, "Date fermeture")
    created = _dates(df, "Date création")
    q = min(max(float(percentile), 1), 100) / 100
    recent = df[(done > now - pd.DateOffset(months=months)) & df["Lead Time (j)"].notna()]
    counts = recent.groupby("Type").size()
    limits = recent.groupby("Type")["Lead Time (j)"].quantile(q)[counts >= min_closed]
    open_ = df[done.isna() & created.notna()]
    if open_.empty or limits.empty:
        return pd.DataFrame(columns=AGED_COLUMNS)
    ages = (now - created[open_.index]).dt.total_seconds() / 86400
    limit = open_["Type"].map(limits)
    late = open_[ages > limit]
    if late.empty:
        return pd.DataFrame(columns=AGED_COLUMNS)
    out = pd.DataFrame({
        "Ticket": late["Ticket"], "Type": late["Type"], "Statut": late.get("Statut"), "Priorité": late.get("Priorité"),
        "Âge (j)": ages[late.index].round(1), "Repère P85 du type (j)": limit[late.index].round(1),
    })
    out["Dépassement (j)"] = (out["Âge (j)"] - out["Repère P85 du type (j)"]).round(1)
    out = out.rename(columns={"Repère P85 du type (j)": f"Repère P{percentile:g} du type (j)"})
    return out.sort_values("Dépassement (j)", ascending=False).reset_index(drop=True)


def aged_tickets_signal(df: pd.DataFrame, now: pd.Timestamp, percentile: float = 85,
                        config: Optional[Dict[str, Any]] = None) -> List[Dict[str, str]]:
    from services.workflow_config import exclude_cancelled   # comme Flux › Aging WIP › Revue de file
    late = aged_open_tickets(exclude_cancelled(df, config or {}), now, percentile)
    if late.empty:
        return []
    limit_col = late.columns[5]
    parts = [f"{typ} : {len(part)} (P{percentile:g} {part[limit_col].iloc[0]:.0f} j)"
             for typ, part in late.groupby("Type")]
    return [_signal(INFO, f"{len(late)} ticket(s) ouvert(s) plus vieux que le P{percentile:g} du Lead Time de leur type, "
                          f"à revoir en priorité : {' ; '.join(parts)}.", "vues/03_Flux.py", "aging")]


def short_stays_signal(df: pd.DataFrame, config: Dict[str, Any], now: pd.Timestamp,
                       pct: float = 30) -> List[Dict[str, str]]:
    """Séjours de moins d'une heure, sur les tickets créés dans les 6 derniers mois."""
    from services.time_per_status import compute_status_stays, fmt_pct, short_stays_summary
    created = _dates(df, "Date création")
    recent = df[created > now - pd.DateOffset(months=6)]
    if recent.empty:
        return []
    summary = short_stays_summary(compute_status_stays(recent, config, now=now.floor("h")))
    if summary["part"] is None or summary["sejours"] < 5 * MIN_TICKETS or summary["part"] < pct:
        return []
    return [_signal(INFO, f"Fiabilité : {fmt_pct(summary['part'])} des séjours dans un statut durent moins d'une heure "
                          "(tickets créés sur 6 mois). Statuts régularisés après coup ? Le temps par statut et la VSM "
                          "en sont faussés.", "vues/03_Flux.py", "goulot")]


def _two_windows(dates: pd.Series, now: pd.Timestamp, days: int = 90):
    recent = (dates > now - pd.Timedelta(days=days)) & (dates <= now)
    before = (dates > now - pd.Timedelta(days=2 * days)) & (dates <= now - pd.Timedelta(days=days))
    return recent, before


def priority_inflation_signal(df: pd.DataFrame, now: pd.Timestamp, points: float = 10) -> List[Dict[str, str]]:
    from services.priority_inflation import HIGH_RANK, initial_priority, priority_rank
    if "Priorité" not in df.columns:
        return []
    created = _dates(df, "Date création")
    changes = df["_priority_changes"] if "_priority_changes" in df.columns else pd.Series([None] * len(df), index=df.index)
    ranks = pd.Series([priority_rank(initial_priority(p, c)) for p, c in zip(df["Priorité"], changes)],
                      index=df.index, dtype="float")
    recent, before = _two_windows(created, now)
    known_recent, known_before = recent & ranks.notna(), before & ranks.notna()
    if known_recent.sum() < MIN_TICKETS or known_before.sum() < MIN_TICKETS:
        return []
    share_recent = 100 * float((ranks[known_recent] <= HIGH_RANK).mean())
    share_before = 100 * float((ranks[known_before] <= HIGH_RANK).mean())
    if share_recent - share_before < points or share_recent < 50:
        return []
    return [_signal(INFO, f"Inflation des priorités : {share_recent:.0f} % des tickets créés sur 90 jours le sont en "
                          f"priorité haute, contre {share_before:.0f} % les 90 jours précédents. Quand tout est "
                          "prioritaire, la priorité ne trie plus rien.", "vues/03_Flux.py", "cos")]


def rework_signal(df: pd.DataFrame, now: pd.Timestamp, points: float = 10,
                  config: Optional[Dict[str, Any]] = None) -> List[Dict[str, str]]:
    from services.workflow_config import exclude_cancelled   # un ticket annulé n'est pas livré
    if "Allers-retours" not in df.columns or "Date fermeture" not in df.columns:
        return []
    df = exclude_cancelled(df, config or {})
    done = _dates(df, "Date fermeture")
    loops = pd.to_numeric(df["Allers-retours"], errors="coerce").fillna(0)
    recent, before = _two_windows(done, now)
    if recent.sum() < MIN_TICKETS or before.sum() < MIN_TICKETS:
        return []
    share_recent = 100 * float((loops[recent] > 0).mean())
    share_before = 100 * float((loops[before] > 0).mean())
    if share_recent - share_before < points:
        return []
    return [_signal(INFO, f"Retours en arrière en hausse : {share_recent:.0f} % des tickets terminés sur 90 jours ont "
                          f"au moins un aller-retour, contre {share_before:.0f} % les 90 jours précédents (travail "
                          "refait).", "vues/03_Flux.py", "vsm")]


def compute_signals(df: pd.DataFrame, config: Dict[str, Any], now: Optional[pd.Timestamp] = None,
                    limit: Optional[int] = None) -> List[Dict[str, str]]:
    """Signaux du moment, alertes d'abord ; une règle en erreur ne masque pas les autres."""
    from services.errors import report
    from services.jira_fields import now_local
    if df is None or df.empty:
        return []
    now = _naive(now if now is not None else now_local())
    opts = settings(config)
    limit = int(opts["nb_max"]) if limit is None else limit
    off = opts["desactives"]
    rules = [lambda: wait_signals(df, config, now)]
    if "anomalies" not in off:
        rules.append(lambda: idle_urgent_anomalies(df, config, now))
    if "stock" not in off:
        rules.append(lambda: stock_signal(df, now, opts["stock_ecart_min"], opts["stock_ecart_pct"]))
    if "anciennete" not in off:
        rules.append(lambda: aged_tickets_signal(df, now, opts["anciennete_percentile"], config))
    if "sejours_courts" not in off:
        rules.append(lambda: short_stays_signal(df, config, now, opts["sejours_courts_pct"]))
    if "priorites" not in off:
        rules.append(lambda: priority_inflation_signal(df, now, opts["priorites_hausse_points"]))
    if "retours" not in off:
        rules.append(lambda: rework_signal(df, now, opts["retours_hausse_points"], config))
    out: List[Dict[str, str]] = []
    for rule in rules:
        try:
            out += rule()
        except Exception as exc:
            report("Accueil : signaux", exc)
    out.sort(key=lambda s: s["niveau"] != ALERT)
    return out[:limit]
