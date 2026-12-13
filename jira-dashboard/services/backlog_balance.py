"""
services/backlog_balance.py
===========================
Bilan du backlog rapproché (v196) : pour chaque période,

    stock début + créés + réouverts (+ ré-estimations, en points) − livrés − annulés = stock fin

L'égalité est exacte par construction : chaque terme vient des MÊMES événements de l'historique des statuts
de chaque ticket. Le stock est l'ensemble des tickets créés et pas encore sortis (statut ni « fin » ni
« annulé » dans la table des statuts).

Événements, par ticket :
- création (date de création). Un ticket créé directement dans un statut de fin ou d'annulation (ex. Exigence
  créée fermée) est créé puis sort aussitôt : il apparaît dans les deux colonnes, sans changer le stock ;
- sortie : passage d'un statut ouvert à un statut de fin (« livré ») ou d'annulation (« annulé ») ;
  un ticket fermé dont la résolution ACTUELLE est dans `cancelled_resolutions` (Canceled, Abandoned) compte
  sa dernière sortie comme une annulation, comme dans les rapports d'anomalies ;
- réouverture : passage d'un statut de fin ou d'annulation à un statut ouvert (travail refait, retour client).

Les annulés sont donnés de deux façons, qui répondent à deux questions :
- « Annulés » : tous ceux sortis par annulation dans la période, QUELLE QUE SOIT leur date de création — seule
  vue qui fait tomber juste stock début -> stock fin ;
- « dont créés dans la période » : part des entrées de la période déjà annulées (qualité des entrées :
  doublons, faux positifs, mauvais tri).

Contrôle : l'état reconstitué à partir de l'historique doit correspondre au statut actuel. Un écart signale un
historique incomplet (changelog tronqué, ticket importé) ; les tickets concernés sont listés.

En points (option) : la valeur d'estimation de chaque ticket est suivie dans le temps (historique du champ Story
Points). Une ré-estimation d'un ticket du stock change le stock sans flux : elle forme sa propre colonne. La
part du stock estimé est donnée, car un stock en points qui baisse peut simplement venir de tickets non estimés.

Périmètre : valeurs ACTUELLES des tickets (type, projet, équipe, environnement) — comme les rapports mensuels.
"""

from __future__ import annotations

from typing import Any, Dict, Iterable, List, Optional, Tuple

import pandas as pd

from services.periods import period_start

OPEN, DONE, CANCELLED = "ouvert", "livré", "annulé"

# Colonnes du bilan (en tickets) ; en points, une colonne « Ré-estimations » s'ajoute.
COL_PERIOD = "Période"
COL_START = "Stock début"
COL_CREATED = "Créés"
COL_REOPENED = "Réouverts"
COL_REESTIMATED = "Ré-estimations"
COL_DONE = "Livrés"
COL_CANCELLED = "Annulés"
COL_CANCELLED_NEW = "dont annulés créés dans la période"
COL_BALANCE = "Solde"
COL_END = "Stock fin"
COL_ESTIMATED = "Stock estimé (%)"


def _naive(value) -> Optional[pd.Timestamp]:
    """Horodatage sans fuseau, à l'heure locale (comme « Date création » dans le reste de l'application)."""
    if value is None:
        return None
    try:
        ts = pd.Timestamp(value)
    except (TypeError, ValueError):
        return None
    if pd.isna(ts):
        return None
    return ts.tz_localize(None) if ts.tzinfo is not None else ts


def _state_of(status: Any, closing: set, cancelled: set) -> str:
    if status in cancelled:
        return CANCELLED
    if status in closing:
        return DONE
    return OPEN


def ticket_events(created, current_status, transitions, closing: Iterable[str], cancelled: Iterable[str],
                  cancelled_by_resolution: bool = False) -> Tuple[List[Tuple[pd.Timestamp, str]], str]:
    """Événements d'un ticket : [(date, « créé » | « livré » | « annulé » | « réouvert »)], et son état reconstitué
    à la fin de l'historique (« ouvert », « livré » ou « annulé »)."""
    closing, cancelled = set(closing), set(cancelled)
    created = _naive(created)
    if created is None:
        return [], OPEN
    moves = sorted(
        ((_naive(t.get("timestamp")), t.get("from_status"), t.get("to_status")) for t in (transitions or [])
         if _naive(t.get("timestamp")) is not None),
        key=lambda m: m[0],
    )
    initial = moves[0][1] if moves else current_status
    state = _state_of(initial, closing, cancelled)
    events = [(created, "créé")]
    if state != OPEN:   # créé directement dans un statut de sortie : entre et sort aussitôt
        events.append((created, state))
    for when, _from, to in moves:
        new = _state_of(to, closing, cancelled)
        if state == OPEN and new != OPEN:
            events.append((max(when, created), new))
        elif state != OPEN and new == OPEN:
            events.append((max(when, created), "réouvert"))
        state = new
    if cancelled_by_resolution and state == DONE:
        # Fermé avec une résolution d'annulation (Canceled, Abandoned) : sa dernière sortie est une annulation.
        for i in range(len(events) - 1, -1, -1):
            if events[i][1] == DONE:
                events[i] = (events[i][0], CANCELLED)
                break
        state = CANCELLED
    return events, state


def _points_timeline(changes: List[Dict[str, Any]], current) -> List[Tuple[Optional[pd.Timestamp], float]]:
    """[(depuis, valeur)] : valeur de l'estimation dans le temps (None = depuis toujours)."""
    def num(v) -> float:
        try:
            return float(str(v).replace(",", "."))
        except (TypeError, ValueError):
            return 0.0
    if not changes:
        return [(None, num(current))]
    out = [(None, num(changes[0].get("de")))]
    for change in changes:
        out.append((_naive(change.get("date")), num(change.get("vers"))))
    return out


def _value_at(timeline, when: pd.Timestamp) -> float:
    value = timeline[0][1]
    for since, v in timeline[1:]:
        if since is not None and since <= when:
            value = v
        else:
            break
    return value


def _period_labels(start: pd.Timestamp, end: pd.Timestamp, freq: str) -> List[pd.Timestamp]:
    days = pd.Series(pd.date_range(start.normalize(), end.normalize(), freq="D"))
    labels = period_start(days, freq) if str(freq).upper() != "D" else days
    return sorted(pd.to_datetime(pd.Series(labels)).drop_duplicates())


def compute_backlog_balance(
    df: pd.DataFrame,
    config: Dict[str, Any],
    freq: str = "ME",
    now: Optional[pd.Timestamp] = None,
    points: Optional[Dict[str, List[Dict[str, Any]]]] = None,
) -> Dict[str, Any]:
    """
    Bilan du backlog par période.

    `points` : {ticket: changements d'estimation [{date, de, vers}]} pour le bilan en points (None : en tickets).
    Retourne {"bilan": DataFrame, "ecarts": DataFrame (Ticket, Statut actuel, État reconstitué),
    "stock_actuel": int (tickets ouverts d'après leur statut actuel)}.
    """
    in_points = points is not None
    columns = [COL_PERIOD, COL_START, COL_CREATED, COL_REOPENED] + ([COL_REESTIMATED] if in_points else []) + [
        COL_DONE, COL_CANCELLED, COL_CANCELLED_NEW, COL_BALANCE, COL_END] + ([COL_ESTIMATED] if in_points else [])
    empty = {"bilan": pd.DataFrame(columns=columns),
             "ecarts": pd.DataFrame(columns=["Ticket", "Statut actuel", "État reconstitué"]), "stock_actuel": 0}
    if df is None or df.empty or "Date création" not in df.columns:
        return empty
    closing = set(config.get("closing_statuses") or [])
    cancelled = set(config.get("cancelled_statuses") or [])
    cancel_resolutions = {str(r).strip().lower() for r in (config.get("cancelled_resolutions") or [])}
    now = _naive(now) if now is not None else _naive(pd.Timestamp.now())

    tickets = df["Ticket"] if "Ticket" in df.columns else pd.Series(range(len(df)), index=df.index).astype(str)
    transitions = df["_transitions"] if "_transitions" in df.columns else [None] * len(df)
    resolutions = df["Résolution"] if "Résolution" in df.columns else [None] * len(df)
    sp = df["Story Points"] if "Story Points" in df.columns else [None] * len(df)

    rows, gaps, open_now, per_ticket = [], [], 0, {}
    for key, created, status, trans, resolution, current_points in zip(
            tickets, df["Date création"], df["Statut"], transitions, resolutions, sp):
        by_resolution = str(resolution or "").strip().lower() in cancel_resolutions
        events, state = ticket_events(created, status, trans, closing, cancelled, by_resolution)
        if not events:
            continue
        current_state = _state_of(status, closing, cancelled)
        if by_resolution and current_state == DONE:
            current_state = CANCELLED
        open_now += current_state == OPEN
        if (state == OPEN) != (current_state == OPEN):
            gaps.append({"Ticket": key, "Statut actuel": status, "État reconstitué": state})
        timeline = _points_timeline((points or {}).get(key) or [], current_points) if in_points else None
        per_ticket[key] = (events, timeline)
        created_at = events[0][0]
        for when, kind in events:
            weight = _value_at(timeline, when) if in_points else 1.0
            rows.append((key, when, kind, weight, created_at))
        if in_points:
            # Ré-estimations pendant que le ticket est dans le stock (entre une entrée et la sortie suivante).
            inside, last_in = [], None
            for when, kind in events:
                if kind in ("créé", "réouvert"):
                    last_in = when
                elif last_in is not None:
                    inside.append((last_in, when))
                    last_in = None
            if last_in is not None:
                inside.append((last_in, pd.Timestamp.max))
            for i in range(1, len(timeline)):
                since, value = timeline[i]
                delta = value - timeline[i - 1][1]
                if since is not None and delta and any(a < since < b for a, b in inside):
                    rows.append((key, since, "réestimé", delta, created_at))

    if not rows:
        return empty
    ev = pd.DataFrame(rows, columns=["Ticket", "Date", "Type", "Poids", "Créé le"])
    ev = ev[ev["Date"] <= now]
    labels = _period_labels(ev["Date"].min(), now, freq)
    bounds = labels[1:] + [pd.Timestamp.max]
    ev["Période"] = period_start(ev["Date"], freq) if str(freq).upper() != "D" else ev["Date"].dt.normalize()
    ev["Période création"] = (period_start(ev["Créé le"], freq) if str(freq).upper() != "D"
                              else ev["Créé le"].dt.normalize())
    sign = ev["Type"].map({"créé": 1, "réouvert": 1, "réestimé": 1, DONE: -1, CANCELLED: -1})
    ev["Δ"] = sign * ev["Poids"]

    out, stock = [], 0.0
    grouped = {label: g for label, g in ev.groupby("Période")}
    for label, _end in zip(labels, bounds):
        g = grouped.get(label, ev.iloc[0:0])

        def total(kind):
            return float(g.loc[g["Type"] == kind, "Poids"].sum())
        cancelled_new = float(g.loc[(g["Type"] == CANCELLED) & (g["Période création"] == label), "Poids"].sum())
        row = {COL_PERIOD: label, COL_START: stock, COL_CREATED: total("créé"), COL_REOPENED: total("réouvert")}
        if in_points:
            row[COL_REESTIMATED] = total("réestimé")
        row.update({COL_DONE: total(DONE), COL_CANCELLED: total(CANCELLED), COL_CANCELLED_NEW: cancelled_new})
        row[COL_BALANCE] = float(g["Δ"].sum())
        stock = stock + row[COL_BALANCE]
        row[COL_END] = stock
        out.append(row)
    bilan = pd.DataFrame(out, columns=[c for c in columns if c != COL_ESTIMATED])
    if in_points:
        bilan[COL_ESTIMATED] = _estimated_share(per_ticket, bounds, now)
    numeric = [c for c in bilan.columns if c not in (COL_PERIOD, COL_ESTIMATED)]
    bilan[numeric] = bilan[numeric].round(1) if in_points else bilan[numeric].round(0).astype(int)
    return {"bilan": bilan, "ecarts": pd.DataFrame(gaps, columns=["Ticket", "Statut actuel", "État reconstitué"]),
            "stock_actuel": int(open_now)}


def _estimated_share(per_ticket, bounds, now) -> List[Optional[float]]:
    """Part des tickets du stock en fin de période qui ont une estimation (> 0 point)."""
    shares = []
    for end in [min(b, now) for b in bounds]:
        inside = estimated = 0
        for events, timeline in per_ticket.values():
            last = None
            for when, kind in events:
                if when <= end:
                    last = kind
            if last in ("créé", "réouvert"):
                inside += 1
                estimated += _value_at(timeline, end) > 0
        shares.append(round(100.0 * estimated / inside) if inside else None)
    return shares
