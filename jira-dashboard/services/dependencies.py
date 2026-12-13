"""
services/dependencies.py
=========================
Analyse des dépendances entre tickets (liens Jira "bloque" / "est bloqué
par") sous l'angle du RISQUE : quels tickets non terminés bloquent le plus
de travail en aval (goulot d'étranglement / chemin critique implicite), et
quels tickets sont actuellement au point mort.

Réutilise l'infrastructure générique de détection de liens
(services/xray.py, build_links_for_labels) construite initialement pour
les anomalies — même principe : le libellé exact varie selon
l'instance/la configuration Jira, jamais deviné, toujours configurable via
`blocking_link_labels` (workflow.yaml) et diagnostiqué via
list_detected_link_labels() (déjà présent, générique, page Tests/Xray).
"""

from __future__ import annotations

from typing import Any, Dict, List

import pandas as pd

from services.xray import build_links_for_labels


def build_blocking_links(issues: List[Dict[str, Any]], blocking_link_labels: List[str]) -> pd.DataFrame:
    """
    Construit un DataFrame "Ticket -> Bloqué par" à partir des liens Jira
    portant l'un des libellés `blocking_link_labels` (typiquement "is
    blocked by" — le libellé décrivant la relation depuis le point de vue
    du ticket BLOQUÉ, pas du bloqueur).
    """
    result = build_links_for_labels(
        issues, blocking_link_labels, source_col="Ticket", target_col="Bloqué par"
    )
    return result.rename(columns={"Résumé source": "Résumé"})


def compute_dependency_risk(
    blocking_links: pd.DataFrame, tickets_df: pd.DataFrame, config: Dict[str, Any]
) -> Dict[str, pd.DataFrame]:
    """
    Deux vues sur le risque de dépendance, à partir des liens "bloqué
    par" :

    - "blocked" : tickets ACTUELLEMENT bloqués (le ticket ET son bloqueur
      sont tous les deux non terminés) — travail au point mort, ne peut
      pas avancer tant que le bloqueur ne l'est pas.
    - "blockers" : tickets qui BLOQUENT le plus de travail en aval, eux-
      mêmes non terminés — le "chemin critique" implicite d'un projet :
      s'ils dérapent, tout ce qu'ils bloquent dérape avec eux. Enrichi
      avec Épic/Équipe quand disponibles, pour situer où se concentre le
      risque.

    Ne compte QUE les relations où LES DEUX tickets sont encore ouverts :
    un lien vers un ticket déjà terminé n'est plus un risque actif, même
    si le lien Jira existe toujours (fréquent que personne ne le retire
    une fois le blocage levé).
    """
    blocked_columns = ["Ticket", "Résumé", "Statut", "Bloqué par", "Statut du bloqueur"]
    blockers_columns = ["Bloqueur", "Résumé", "Statut", "Nb tickets bloqués", "Épic", "Équipe"]
    empty = {
        "blocked": pd.DataFrame(columns=blocked_columns),
        "blockers": pd.DataFrame(columns=blockers_columns),
    }
    if blocking_links.empty or tickets_df.empty:
        return empty

    # Un ticket annulé ne bloque plus rien (et n'est plus bloqué) : traité comme terminé.
    closing_statuses = set(config.get("closing_statuses", [])) | set(config.get("cancelled_statuses") or [])
    # set_index + to_dict() : en cas de clé de ticket dupliquée (ne devrait
    # pas arriver sur un DataFrame bien formé), la dernière valeur rencontrée
    # l'emporte silencieusement plutôt que de lever une erreur — comportement
    # dégradé acceptable, pas bloquant pour le reste du calcul.
    status_by_ticket = tickets_df.set_index("Ticket")["Statut"].to_dict()
    summary_by_ticket = (
        tickets_df.set_index("Ticket")["Résumé"].to_dict() if "Résumé" in tickets_df.columns else {}
    )
    epic_by_ticket = (
        tickets_df.set_index("Ticket")["Epic"].to_dict() if "Epic" in tickets_df.columns else {}
    )
    equipe_by_ticket = (
        tickets_df.set_index("Ticket")["Équipe"].to_dict() if "Équipe" in tickets_df.columns else {}
    )

    rows = []
    for ticket, blocker in zip(blocking_links["Ticket"], blocking_links["Bloqué par"]):
        ticket_status = status_by_ticket.get(ticket)
        blocker_status = status_by_ticket.get(blocker)
        if ticket_status is None or blocker_status is None:
            # L'un des deux tickets n'est pas dans le périmètre filtré
            # actuel (ex: filtré par équipe/type) — on ignore ce lien
            # plutôt que d'afficher un risque incomplet/trompeur.
            continue
        if ticket_status in closing_statuses or blocker_status in closing_statuses:
            continue  # le blocage n'est plus actif, l'un des deux est terminé

        rows.append(
            {
                "Ticket": ticket,
                "Résumé": summary_by_ticket.get(ticket, ""),
                "Statut": ticket_status,
                "Bloqué par": blocker,
                "Statut du bloqueur": blocker_status,
            }
        )

    blocked_df = pd.DataFrame(rows, columns=blocked_columns)
    if blocked_df.empty:
        return empty

    blockers_counts = blocked_df.groupby("Bloqué par").size().reset_index(name="Nb tickets bloqués")
    blockers_counts = blockers_counts.rename(columns={"Bloqué par": "Bloqueur"})
    blockers_counts["Résumé"] = blockers_counts["Bloqueur"].map(summary_by_ticket)
    blockers_counts["Statut"] = blockers_counts["Bloqueur"].map(status_by_ticket)
    blockers_counts["Épic"] = blockers_counts["Bloqueur"].map(epic_by_ticket)
    blockers_counts["Équipe"] = blockers_counts["Bloqueur"].map(equipe_by_ticket)
    blockers_counts = blockers_counts[blockers_columns]
    blockers_counts = blockers_counts.sort_values("Nb tickets bloqués", ascending=False).reset_index(drop=True)

    return {"blocked": blocked_df, "blockers": blockers_counts}
