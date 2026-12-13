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

Seuils réglables dans workflow.yaml (clé home_signals, v193 ; valeurs par défaut ci-dessous, DEFAULTS) :
    home_signals:
      attente_facteur: 2            # médiane d'attente multipliée par au moins ...
      attente_hausse_min_jours: 0.5 # ... et en hausse d'au moins ... jours
      anomalie_inactive_jours: 10   # anomalie urgente sans changement de statut depuis ... jours
      stock_ecart_min: 5            # créés - terminés sur 30 j : au moins ... tickets
      stock_ecart_pct: 20           # ... et au moins ... % des terminés
      anciennete_percentile: 85     # ticket ouvert plus vieux que ce percentile du Lead Time de son type
      nb_max: 6                     # nombre de signaux affichés
      desactives: [stock]           # signaux masqués : attente, seuil, anomalies, stock, anciennete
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
    "nb_max": 6,
}
SIGNAL_NAMES = ("attente", "seuil", "anomalies", "stock", "anciennete")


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


def aged_tickets_signal(df: pd.DataFrame, now: pd.Timestamp, percentile: float = 85) -> List[Dict[str, str]]:
    if "Lead Time (j)" not in df.columns or "Type" not in df.columns or "Date fermeture" not in df.columns:
        return []
    done = _dates(df, "Date fermeture")
    created = _dates(df, "Date création")
    recent = df[(done > now - pd.Timedelta(days=183)) & df["Lead Time (j)"].notna()]
    p85 = recent.groupby("Type")["Lead Time (j)"].quantile(min(max(percentile, 1), 100) / 100)
    counts = recent.groupby("Type").size()
    open_ = df[done.isna() & created.notna()]
    parts, total = [], 0
    for typ, limit in p85.items():
        if counts.get(typ, 0) < 10:
            continue
        ages = (now - created[open_.index][open_["Type"] == typ]).dt.total_seconds() / 86400
        n = int((ages > limit).sum())
        if n:
            total += n
            parts.append(f"{typ} : {n} (P{percentile:g} {limit:.0f} j)")
    if not total:
        return []
    return [_signal(INFO, f"{total} ticket(s) ouvert(s) plus vieux que le P{percentile:g} du Lead Time de leur type, à revoir en "
                          f"priorité : {' ; '.join(parts)}.", "vues/03_Flux.py", "aging")]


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
        rules.append(lambda: aged_tickets_signal(df, now, opts["anciennete_percentile"]))
    out: List[Dict[str, str]] = []
    for rule in rules:
        try:
            out += rule()
        except Exception as exc:
            report("Accueil : signaux", exc)
    out.sort(key=lambda s: s["niveau"] != ALERT)
    return out[:limit]
