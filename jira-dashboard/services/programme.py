"""
services/programme.py
======================
Vue Programme : agrégation des indicateurs clés à travers plusieurs
équipes (inspiré du concept "ART Flow" de SAFe).

Regroupe par la colonne "Équipe" (services/metrics.py), qui vaut le Projet
Jira par défaut (multi-projets classique, JIRA_PROJECT=PROJ1,PROJ2,...) OU
une valeur dérivée de team_field (config/workflow.yaml) si les équipes sont
distinguées AUTREMENT que par projet (ex: une seule instance/projet Jira,
équipes différenciées par Composant) — fonctionne donc aussi bien en
mono-projet qu'en multi-projets, sans distinction de code particulière.

TICKETS MULTI-ÉQUIPES : si team_field est un champ Jira multi-sélection, un
ticket peut porter plusieurs équipes à la fois (ex: "Backend, Frontend",
convention services/metrics.py). Avant tout regroupement, _explode_equipe()
décompose ces tickets en une ligne par équipe participante (technique
standard dite "explode") : un ticket à 2 équipes compte dans les
statistiques des DEUX équipes, plutôt que de former un groupe combiné
"Backend, Frontend" à part, ni filtrable ni comparable aux autres.
"""

from __future__ import annotations

from typing import Any, Dict

import pandas as pd

from services.flow import compute_flow_efficiency
from services.metrics import cancelled_mask, split_multivalue


def _explode_equipe(df: pd.DataFrame) -> pd.DataFrame:
    """
    Décompose chaque ticket multi-équipes en une ligne par équipe
    participante, pour que les regroupements ci-dessous comptent
    correctement un ticket dans CHACUNE de ses équipes plutôt que dans un
    groupe combiné unique. Les autres colonnes sont dupliquées telles
    quelles sur chaque ligne générée (comportement standard de
    DataFrame.explode) : un ticket à 2 équipes contribue 2 fois au total
    "Nb tickets" du tableau croisé, ce qui est le résultat attendu pour une
    contribution partagée entre équipes.
    """
    if df.empty or "Équipe" not in df.columns:
        return df

    working = df.copy()
    working["Équipe"] = working["Équipe"].apply(
        lambda v: split_multivalue(v) if split_multivalue(v) else [v]
    )
    return working.explode("Équipe", ignore_index=True)


def find_multi_team_tickets(df: pd.DataFrame) -> pd.DataFrame:
    """
    Tickets rattachés à PLUSIEURS équipes à la fois (Équipe multi-valuée,
    ex: "Krakino, NovaStarz") — chacun contribue au total de CHAQUE équipe
    dans compute_programme_summary (via _explode_equipe), ce qui peut faire
    apparaître une équipe inattendue en filtrant sur une autre. Sert à
    expliquer ce cas plutôt que de laisser une équipe surgir sans raison
    visible dans le tableau croisé.
    """
    columns = ["Ticket", "Résumé", "Équipes"]
    if df.empty or "Équipe" not in df.columns:
        return pd.DataFrame(columns=columns)

    rows = []
    has_resume = "Résumé" in df.columns
    for ticket, equipe, resume in zip(
        df["Ticket"], df["Équipe"], df["Résumé"] if has_resume else [None] * len(df)
    ):
        values = split_multivalue(equipe)
        if len(values) > 1:
            rows.append({"Ticket": ticket, "Résumé": resume, "Équipes": ", ".join(values)})

    return pd.DataFrame(rows, columns=columns)


def compute_programme_summary(df: pd.DataFrame, config: Dict[str, Any]) -> pd.DataFrame:
    """Indicateurs clés par équipe, pour comparaison croisée en un coup d'œil."""
    columns = [
        "Équipe",
        "Nb tickets",
        "Cycle Time moyen (j)",
        "Lead Time moyen (j)",
        "Anomalies ouvertes",
        "Anomalies fermées",
        "Débit (terminés)",
    ]
    if df.empty or "Équipe" not in df.columns:
        return pd.DataFrame(columns=columns)

    df = _explode_equipe(df)

    closing_statuses = config.get("closing_statuses", [])
    has_type_groupe = "Type Groupe" in df.columns

    rows = []
    for equipe, group in df.groupby("Équipe"):
        is_closed = group["Statut"].isin(closing_statuses)
        is_anomaly = group["Type Groupe"] == "anomaly" if has_type_groupe else pd.Series(False, index=group.index)

        cycle_time_moyen = None
        if "Cycle Time (j)" in group.columns and group["Cycle Time (j)"].notna().any():
            cycle_time_moyen = round(float(group["Cycle Time (j)"].mean()), 1)

        lead_time_moyen = None
        if "Lead Time (j)" in group.columns and group["Lead Time (j)"].notna().any():
            lead_time_moyen = round(float(group["Lead Time (j)"].mean()), 1)

        rows.append(
            {
                "Équipe": equipe,
                "Nb tickets": len(group),
                "Cycle Time moyen (j)": cycle_time_moyen,
                "Lead Time moyen (j)": lead_time_moyen,
                "Anomalies ouvertes": int((~is_closed & ~cancelled_mask(group, config) & is_anomaly).sum()) if has_type_groupe else None,
                "Anomalies fermées": int((is_closed & is_anomaly).sum()) if has_type_groupe else None,
                "Débit (terminés)": int(is_closed.sum()),
            }
        )

    return pd.DataFrame(rows, columns=columns).sort_values("Équipe").reset_index(drop=True)


def compute_programme_throughput_trend(
    df: pd.DataFrame, config: Dict[str, Any], freq: str = "W"
) -> pd.DataFrame:
    """Débit (tickets terminés) par période ET par équipe, pour comparer la tendance
    entre équipes sur un même graphique."""
    columns = ["Période", "Équipe", "Tickets terminés"]
    if df.empty or "Équipe" not in df.columns:
        return pd.DataFrame(columns=columns)

    df = _explode_equipe(df)

    closing_statuses = config.get("closing_statuses", [])
    closed = df[df["Statut"].isin(closing_statuses) & df["Date fermeture"].notna()].copy()
    if closed.empty:
        return pd.DataFrame(columns=columns)

    closed["Date fermeture"] = pd.to_datetime(closed["Date fermeture"])
    grouped = (
        closed.groupby([pd.Grouper(key="Date fermeture", freq=freq), "Équipe"])
        .size()
        .reset_index(name="Tickets terminés")
        .rename(columns={"Date fermeture": "Période"})
    )
    from services.flow import period_start

    grouped["Période"] = period_start(grouped["Période"], freq)
    return grouped[grouped["Tickets terminés"] > 0].reset_index(drop=True)


def compute_team_health_scatter(df: pd.DataFrame, min_tickets_predictabilite: int = 5) -> pd.DataFrame:
    """
    Pour chaque équipe : efficacité de flux moyenne (%) et score de
    prévisibilité (P50/P85 du Cycle Time, exprimé en %). Sert de base à
    un scatter "santé d'équipe" pour un coach agile/lean : les deux
    scores sont orientés dans le MÊME sens ("plus haut = mieux") pour
    faciliter le repérage visuel — une équipe en bas à gauche (peu
    efficace ET peu prévisible) est un candidat naturel pour un
    accompagnement, sans avoir à lire un tableau de chiffres.

    Prévisibilité = P50/P85 × 100 : proche de 100% signifie que le cas
    typique (P50) et le pire cas raisonnable (P85) sont proches — donc
    peu de surprises. Proche de 0% signifie un grand écart entre le
    fonctionnement habituel et les dérapages, donc une équipe
    imprévisible même si sa moyenne semble correcte.

    `min_tickets_predictabilite` : nombre minimal de tickets avec Cycle
    Time connu pour calculer une prévisibilité (sinon un percentile sur 2-3
    tickets n'aurait aucune valeur statistique) — équipe incluse quand
    même dans le résultat (avec Prévisibilité=None) si elle a des tickets
    mais pas assez pour ce calcul précis, pour ne pas la faire disparaître
    silencieusement du graphique.
    """
    columns = ["Équipe", "Efficacité de flux moyenne (%)", "Prévisibilité (%)", "Nb tickets"]
    if df.empty or "Équipe" not in df.columns:
        return pd.DataFrame(columns=columns)

    exploded = _explode_equipe(df)

    rows = []
    for equipe, group in exploded.groupby("Équipe"):
        eff_df = compute_flow_efficiency(group)
        eff_moyenne = float(eff_df["Efficacité (%)"].mean()) if not eff_df.empty else None

        predictabilite = None
        if "Cycle Time (j)" in group.columns:
            cycle_valid = group.dropna(subset=["Cycle Time (j)"])
            if len(cycle_valid) >= min_tickets_predictabilite:
                p50 = cycle_valid["Cycle Time (j)"].quantile(0.5)
                p85 = cycle_valid["Cycle Time (j)"].quantile(0.85)
                if p85 and p85 > 0:
                    predictabilite = round((p50 / p85) * 100, 1)

        rows.append(
            {
                "Équipe": equipe,
                "Efficacité de flux moyenne (%)": round(eff_moyenne, 1) if eff_moyenne is not None else None,
                "Prévisibilité (%)": predictabilite,
                "Nb tickets": len(group),
            }
        )

    return pd.DataFrame(rows, columns=columns)
