"""
services/epics.py
==================
Agrégation des tickets par Epic parente — vue orientée Product Owner /
Product Manager, qui pensent en epics/thèmes plutôt qu'en tickets
individuels. Voir extract_epic() dans services/metrics.py pour la
détection de la liaison ticket -> epic (deux conventions Jira gérées).
"""

from __future__ import annotations

from typing import Any, Dict

import pandas as pd

from services.metrics import exclude_cancelled


def compute_epic_summary(df: pd.DataFrame, config: Dict[str, Any]) -> pd.DataFrame:
    """
    Indicateurs clés par epic : nombre de tickets, Story Points totaux et
    terminés, % d'avancement, statut dominant. Les tickets sans epic
    détectée (colonne "Epic" vide) sont exclus de ce tableau — voir
    plutôt la page Tickets pour eux.

    % d'avancement calculé sur les Story Points quand ils sont
    disponibles (reflète mieux "combien de travail est fait" qu'un
    simple comptage de tickets, qui pondère un ticket de 1 point comme un
    ticket de 13 points) ; repli sur un comptage de tickets si les SP
    sont absents/nuls pour cette epic.

    Calcul VECTORISÉ (une seule agrégation groupby pour toutes les epics)
    plutôt que des opérations pandas répétées dans une boucle par epic
    (~1.3 ms par epic auparavant : 390 ms pour 300 epics, contre quelques
    dizaines de ms désormais). Résultat vérifié strictement identique à
    l'ancienne implémentation sur données aléatoires (voir VERSION_HISTORY.txt).
    """
    columns = [
        "Epic",
        "Epic Résumé",
        "Nb tickets",
        "Nb tickets terminés",
        "SP total",
        "SP terminés",
        "Avancement (%)",
        "Statut dominant",
    ]
    if df.empty or "Epic" not in df.columns:
        return pd.DataFrame(columns=columns)

    # Tickets annulés hors périmètre de l'epic (avancement et Story Points).
    with_epic = exclude_cancelled(df, config).dropna(subset=["Epic"])
    if with_epic.empty:
        return pd.DataFrame(columns=columns)

    closing_statuses = set(config.get("closing_statuses", []))
    has_sp = "Story Points" in with_epic.columns

    work = pd.DataFrame({"Epic": with_epic["Epic"], "closed": with_epic["Statut"].isin(closing_statuses)})
    if has_sp:
        sp = with_epic["Story Points"].fillna(0).astype(float)
        work["sp"] = sp
        work["sp_closed"] = sp.where(work["closed"], 0.0)

    grouped = work.groupby("Epic", sort=True)
    stats = pd.DataFrame({"nb": grouped.size(), "nb_closed": grouped["closed"].sum().astype(int)})
    if has_sp:
        stats["sp_total"] = grouped["sp"].sum()
        stats["sp_closed"] = grouped["sp_closed"].sum()

    # Résumé : premier résumé non vide parmi les tickets liés (Epic Link
    # classique ne fournit que la clé — donc potentiellement absent pour
    # tous les tickets d'une même epic).
    if "Epic Résumé" in with_epic.columns:
        stats["summary"] = with_epic.groupby("Epic", sort=True)["Epic Résumé"].first()
    else:
        stats["summary"] = None

    # Statut dominant = mode ; à égalité, le premier par ordre alphabétique
    # (même convention que Series.mode().iloc[0]).
    status_counts = (
        with_epic.dropna(subset=["Statut"])
        .groupby(["Epic", "Statut"])
        .size()
        .reset_index(name="n")
        .sort_values(["Epic", "n", "Statut"], ascending=[True, False, True], kind="stable")
        .drop_duplicates("Epic")
        .set_index("Epic")["Statut"]
    )
    stats["dominant"] = status_counts

    rows = []
    for epic_key, r in stats.iterrows():
        sp_total = float(r["sp_total"]) if has_sp else None
        sp_termine = float(r["sp_closed"]) if has_sp else None

        if sp_total and sp_total > 0:
            avancement = round((sp_termine / sp_total) * 100, 1)
        else:
            # Repli sur un comptage de tickets si les SP sont absents/nuls
            avancement = round((r["nb_closed"] / r["nb"]) * 100, 1) if r["nb"] else None

        summary = r["summary"] if pd.notna(r["summary"]) else None
        dominant = r["dominant"] if pd.notna(r["dominant"]) else None

        rows.append(
            {
                "Epic": epic_key,
                "Epic Résumé": summary or epic_key,
                "Nb tickets": int(r["nb"]),
                "Nb tickets terminés": int(r["nb_closed"]),
                "SP total": round(sp_total, 1) if sp_total is not None else None,
                "SP terminés": round(sp_termine, 1) if sp_termine is not None else None,
                "Avancement (%)": avancement,
                "Statut dominant": dominant,
            }
        )

    return pd.DataFrame(rows, columns=columns).sort_values("Avancement (%)", kind="stable").reset_index(drop=True)
