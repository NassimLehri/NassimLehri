"""
services/home_kpis.py
=====================
Tableau de bord de l'Accueil : 5 chiffres clés sur les 30 DERNIERS JOURS, comparés aux 30 jours
précédents, chacun menant à la page qui le détaille.

1. Délai de correction des anomalies urgentes (médiane, mesure anomaly_default_measure)  -> Tests / Xray
2. Cycle Time (médiane des tickets terminés)                                               -> Flux
3. Anomalies ouvertes (solde créées − corrigées sur 30 jours)                              -> Tests / Xray
4. Livraisons (jours de livraison distincts)                                               -> DORA
5. Dernier sprint terminé (SP terminés vs moyenne des 5 précédents)                        -> Sprint

Calcul seul (testable) ; l'affichage est dans ui/home_dashboard.py. Toutes les données chargées,
sans les filtres de la barre latérale (l'Accueil n'en a pas).
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional

import pandas as pd

WINDOW_DAYS = 30

# Mesure du délai de correction -> (colonne de délai, colonne de date de fin). Mêmes libellés que la page
# Tests / Xray et que la clé anomaly_default_measure.
FIX_MEASURES = {
    "« Prête » → terminée": ("Délai de correction (j)", "Date terminé (anomalie)"),
    "Depuis la priorité → terminée": ("Délai depuis la priorité (j)", "Date terminé (anomalie)"),
    "« Prête » → livraison": ("Délai prête → livraison (j)", "Date livraison (anomalie)"),
    "Depuis la priorité → livraison": ("Délai depuis la priorité → livraison (j)", "Date livraison (anomalie)"),
}


def _windows(now: pd.Timestamp):
    end = pd.Timestamp(now)
    mid = end - pd.Timedelta(days=WINDOW_DAYS)
    return mid - pd.Timedelta(days=WINDOW_DAYS), mid, end


def _split(df: pd.DataFrame, date_col: str, now: pd.Timestamp):
    """(lignes des 30 derniers jours, lignes des 30 jours précédents) selon `date_col`."""
    if df.empty or date_col not in df.columns:
        return df.iloc[0:0], df.iloc[0:0]
    start, mid, end = _windows(now)
    dates = pd.to_datetime(df[date_col], errors="coerce")
    return df[(dates > mid) & (dates <= end)], df[(dates > start) & (dates <= mid)]


def _median(values: pd.Series) -> Optional[float]:
    values = pd.to_numeric(values, errors="coerce").dropna()
    return float(values.median()) if len(values) else None


def _delta(current: Optional[float], previous: Optional[float]) -> Optional[float]:
    return None if current is None or previous is None else current - previous


# Onglet ouvert par le lien de chaque carte (services/tab_links.py).
CARD_TABS = {"delai_correction": "anomalies", "cycle_time": "previsibilite", "efficacite_flux": "vsm",
             "anomalies_ouvertes": "anomalies"}


def _card(cle, titre, valeur, unite, delta, plus_est_mieux, detail, aide, page) -> Dict[str, Any]:
    return {"cle": cle, "titre": titre, "valeur": valeur, "unite": unite, "delta": delta,
            "plus_est_mieux": plus_est_mieux, "detail": detail, "aide": aide, "page": page,
            "onglet": CARD_TABS.get(cle)}


def anomaly_fix_card(df: pd.DataFrame, config: Dict[str, Any], now: pd.Timestamp) -> Optional[Dict[str, Any]]:
    if "Type Groupe" not in df.columns:
        return None
    measure = config.get("anomaly_default_measure")
    measure = measure if measure in FIX_MEASURES else "« Prête » → terminée"
    urgent = config.get("anomaly_urgent_priorities") or ["High", "Highest"]
    # Mesure « → livraison » sans statut de livraison pour ce projet : repli sur la même mesure « → terminée ».
    candidates = [measure] + ([measure.replace("livraison", "terminée")] if measure.endswith("livraison") else [])
    anos = df.iloc[0:0]
    for measure in candidates:
        value_col, date_col = FIX_MEASURES[measure]
        if value_col not in df.columns:
            continue
        anos = df[(df["Type Groupe"] == "anomaly") & df[value_col].notna()]
        if "Priorité" in anos.columns:
            anos = anos[anos["Priorité"].isin(urgent)]
        if not anos.empty:
            break
    if anos.empty:
        return None
    cur, prev = _split(anos, date_col, now)
    m_cur, m_prev = _median(cur[value_col]), _median(prev[value_col])
    return _card(
        "delai_correction", "Délai de correction (médiane)", m_cur, "j", _delta(m_cur, m_prev), False,
        f"{len(cur)} anomalie(s) {', '.join(urgent)} sur 30 j (préc. : {len(prev)})",
        f"Mesure « {measure} » (anomaly_default_measure), anomalies {', '.join(urgent)} "
        "(anomaly_urgent_priorities), tous environnements. Détail et filtres : Tests / Xray > Détail anomalies.",
        "vues/06_Tests_Xray.py",
    )


def cycle_time_card(df: pd.DataFrame, now: pd.Timestamp) -> Optional[Dict[str, Any]]:
    if "Cycle Time (j)" not in df.columns or "Date fermeture" not in df.columns:
        return None
    done = df[df["Cycle Time (j)"].notna()]
    if done.empty:
        return None
    cur, prev = _split(done, "Date fermeture", now)
    m_cur, m_prev = _median(cur["Cycle Time (j)"]), _median(prev["Cycle Time (j)"])
    return _card(
        "cycle_time", "Cycle Time (médiane)", m_cur, "j", _delta(m_cur, m_prev), False,
        f"{len(cur)} ticket(s) terminé(s) sur 30 j (préc. : {len(prev)})",
        "Du début du développement à la fermeture, tickets terminés dans les 30 derniers jours. "
        "Percentiles et tendance : Flux > Prévisibilité.",
        "vues/03_Flux.py",
    )


def flow_efficiency_card(df: pd.DataFrame, config: Dict[str, Any], now: pd.Timestamp) -> Optional[Dict[str, Any]]:
    """Efficacité de flux des tickets terminés sur 30 j (VSM, services/vsm.py) : temps de travail / (travail +
    attente), hors amont. Sans active_statuses, pas de carte (rien ne serait compté comme travail)."""
    from services.vsm import compute_vsm, flow_efficiency
    if not config.get("active_statuses") or "Date fermeture" not in df.columns or "_transitions" not in df.columns:
        return None
    cur_df, prev_df = _split(df[df["Date fermeture"].notna()], "Date fermeture", now)
    cur = flow_efficiency(compute_vsm(cur_df, config, include_upstream=False)[1]) if len(cur_df) else None
    prev = flow_efficiency(compute_vsm(prev_df, config, include_upstream=False)[1]) if len(prev_df) else None
    if cur is None:
        return None
    return _card(
        "efficacite_flux", "Efficacité de flux", round(cur), "%", None if prev is None else round(cur) - round(prev),
        True, f"{len(cur_df)} ticket(s) terminé(s) sur 30 j (préc. : {len(prev_df)})",
        "Part du temps passée en travail (active_statuses) plutôt qu'en attente, tickets terminés dans les 30 "
        "derniers jours, hors amont (backlog). Carte des étapes : Flux > VSM.",
        "vues/03_Flux.py",
    )


def open_anomalies_card(df: pd.DataFrame, config: Dict[str, Any], now: pd.Timestamp) -> Optional[Dict[str, Any]]:
    from services.metrics import build_kpi_summary
    if "Type Groupe" not in df.columns or not (df["Type Groupe"] == "anomaly").any():
        return None
    ouvertes = build_kpi_summary(df, config)["anomalies_ouvertes"]
    anos = df[df["Type Groupe"] == "anomaly"]
    creees, _ = _split(anos, "Date création", now)
    fin_col = "Date terminé (anomalie)" if "Date terminé (anomalie)" in anos.columns else "Date fermeture"
    corrigees, _ = _split(anos, fin_col, now)
    solde = len(creees) - len(corrigees)
    return _card(
        "anomalies_ouvertes", "Anomalies ouvertes", ouvertes, "", solde, False,
        f"30 j : {len(creees)} créée(s), {len(corrigees)} corrigée(s)",
        "Anomalies non terminées aujourd'hui. La variation est le solde des 30 derniers jours (créées − "
        "corrigées) : positive, le backlog grossit. Détail : Tests / Xray > Détail anomalies.",
        "vues/06_Tests_Xray.py",
    )


def deliveries_card(df: pd.DataFrame, config: Dict[str, Any], now: pd.Timestamp) -> Optional[Dict[str, Any]]:
    from services.dora import deployed_tickets
    deployed = deployed_tickets(df, config)
    if deployed.empty:
        return None
    from services.release_dates import DEPLOY_DATE_COL
    cur, prev = _split(deployed, DEPLOY_DATE_COL, now)
    days = lambda part: int(pd.to_datetime(part[DEPLOY_DATE_COL]).dt.normalize().nunique())
    return _card(
        "livraisons", "Livraisons (jours)", days(cur), "", days(cur) - days(prev), True,
        f"{len(cur)} ticket(s) livré(s) sur 30 j (préc. : {len(prev)})",
        "Nombre de JOURS avec au moins une livraison dans les 30 derniers jours (≈ Deployment Frequency). "
        "Détail : DORA.",
        "vues/05_DORA.py",
    )


def sprint_card(df: pd.DataFrame, config: Dict[str, Any], issues: List[dict]) -> Optional[Dict[str, Any]]:
    from services.sprint import build_sprint_directory, compute_average_velocity, compute_velocity_trend
    if not issues:
        return None
    directory = build_sprint_directory(issues, config.get("sprint_field", "customfield_10004"))
    if directory.empty:
        return None
    velocity = compute_velocity_trend(df, directory, config)
    if velocity.empty:
        return None
    closed = velocity[velocity["État"].astype(str).str.strip().str.lower() == "closed"]
    if closed.empty:
        return None
    last = closed.iloc[-1]
    previous = compute_average_velocity(velocity[velocity["Sprint"] != last["Sprint"]], None)
    sp = float(last["SP terminés"])
    return _card(
        "sprint", f"Sprint {last['Sprint']}", sp, "SP", _delta(sp, previous), True,
        f"{int(last['Nb tickets terminés'])} ticket(s) terminé(s) sur {int(last['Nb tickets total'])}",
        "Story Points terminés au dernier sprint clôturé ; variation par rapport à la vélocité moyenne des "
        "5 sprints précédents. Détail : Sprint.",
        "vues/02_Sprint.py",
    )


# Cartes de l'Accueil : clé (home_cards) -> titre. L'ordre est celui d'affichage par défaut.
CARD_TITLES = {
    "delai_correction": "Délai de correction",
    "cycle_time": "Cycle Time",
    "efficacite_flux": "Efficacité de flux",
    "anomalies_ouvertes": "Anomalies ouvertes",
    "livraisons": "Livraisons",
    "sprint": "Dernier sprint",
}


def _norm(text: Any) -> str:
    import unicodedata
    text = unicodedata.normalize("NFKD", str(text or "")).encode("ascii", "ignore").decode()
    return " ".join(text.replace("_", " ").split()).casefold()


def card_key(name: Any) -> Optional[str]:
    """Clé d'une carte à partir de sa clé ou de son titre (accents et casse ignorés) ; None si inconnue."""
    wanted = _norm(name)
    for key, title in CARD_TITLES.items():
        if wanted in (_norm(key), _norm(title)):
            return key
    return None


def unknown_home_cards(config: Dict[str, Any]) -> List[str]:
    return [str(n) for n in (config.get("home_cards") or []) if card_key(n) is None]


def select_cards(cards: List[Dict[str, Any]], config: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Cartes choisies par home_cards (dans l'ordre de la liste) ; toutes si la clé est vide ou absente.
    Les cartes sans valeur (aucun ticket concerné sur 30 jours) ne sont pas affichées."""
    cards = [c for c in cards if c.get("valeur") is not None and not pd.isna(c.get("valeur"))]
    wanted = [k for k in (card_key(n) for n in (config.get("home_cards") or [])) if k]
    if not wanted:
        return cards
    by_key = {c["cle"]: c for c in cards}
    return [by_key[k] for k in dict.fromkeys(wanted) if k in by_key]


def compute_home_cards(df: pd.DataFrame, config: Dict[str, Any], issues: Optional[List[dict]] = None,
                       now: Optional[pd.Timestamp] = None) -> List[Dict[str, Any]]:
    """Cartes disponibles (une carte sans données est omise), dans l'ordre d'affichage."""
    from services.errors import report
    from services.jira_fields import now_local
    now = now if now is not None else now_local()
    builders = [
        lambda: anomaly_fix_card(df, config, now),
        lambda: cycle_time_card(df, now),
        lambda: flow_efficiency_card(df, config, now),
        lambda: open_anomalies_card(df, config, now),
        lambda: deliveries_card(df, config, now),
        lambda: sprint_card(df, config, issues or []),
    ]
    cards = []
    for build in builders:
        try:
            card = build()
        except Exception as exc:  # une carte en erreur ne doit pas masquer les autres
            report("Accueil : tableau de bord", exc)
            card = None
        if card is not None:
            cards.append(card)
    return select_cards(cards, config)
