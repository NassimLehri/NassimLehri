"""
services/xray.py
=================
Analyse de la partie Tests / Qualité :

- Détection des libellés de liens Jira réellement utilisés (issuelinks),
  pour identifier sans deviner le libellé qui relie une anomalie au
  ticket (Story/Task) où elle a été trouvée (ex: "is defect of").
- Construction des liens Anomalie -> Ticket lié à partir de ce(s)
  libellé(s), configurable via `defect_link_labels` dans workflow.yaml.
- Nombre d'anomalies liées et densité de défauts par ticket.
- Classification avant/après livraison (indicateur de régression).
- Vue d'ensemble des tickets de type Test / Test Execution / Test Plan
  (si Xray est utilisé et que ces types sont déclarés dans issue_types).

Le libellé exact des liens Jira/Xray varie selon les instances : ce module
ne devine jamais un nom de libellé, il expose une fonction de détection
pour que l'utilisateur confirme la valeur réelle avant configuration.
"""

from __future__ import annotations

from typing import Any, Dict, List

import pandas as pd


# ---------------------------------------------------------------------
# Détection des libellés de liens réellement utilisés
# ---------------------------------------------------------------------
def list_detected_link_labels(issues: List[Dict[str, Any]]) -> List[str]:
    """
    Retourne la liste triée de tous les libellés de relation (inward/outward)
    réellement rencontrés dans les issuelinks des tickets chargés.

    Sert à identifier le bon libellé à mettre dans `defect_link_labels`
    (config/workflow.yaml) sans deviner : les noms exacts ("is defect of",
    "is caused by", "tests", "is tested by"...) varient selon les instances
    Jira et les configurations Xray.

    Convention Jira (confirmée par la documentation Atlassian) : si LE
    TICKET COURANT porte "outwardIssue" dans son propre champ issuelinks,
    son rôle dans la relation est décrit par le libellé "outward" (ex: un
    ticket qui "duplicates" un autre porte "outwardIssue" + label
    "outward"="duplicates"). À l'inverse, "inwardIssue" correspond au
    libellé "inward".
    """
    labels = set()
    for issue in issues:
        for link in (issue.get("fields") or {}).get("issuelinks", []) or []:
            link_type = link.get("type", {}) or {}
            if link.get("outwardIssue"):
                label = link_type.get("outward")
            elif link.get("inwardIssue"):
                label = link_type.get("inward")
            else:
                continue
            if label:
                labels.add(label)
    return sorted(labels)


def _linked_keys_for_labels(issue: Dict[str, Any], labels: set) -> List[str]:
    """Clés des tickets liés à `issue`, du point de vue où CE ticket porte
    l'un des libellés donnés (ex: ce ticket "is defect of" tel autre).
    Voir la note de convention dans list_detected_link_labels ci-dessus."""
    linked = []
    for link in (issue.get("fields") or {}).get("issuelinks", []) or []:
        link_type = link.get("type", {}) or {}
        if link.get("outwardIssue"):
            label = link_type.get("outward")
            other = link.get("outwardIssue")
        elif link.get("inwardIssue"):
            label = link_type.get("inward")
            other = link.get("inwardIssue")
        else:
            continue
        if label in labels and other:
            key = other.get("key")
            if key:
                linked.append(key)
    return linked


# ---------------------------------------------------------------------
# Construction générique de liens à partir de libellé(s)
# ---------------------------------------------------------------------
def build_links_for_labels(
    issues: List[Dict[str, Any]],
    link_labels: List[str],
    source_col: str = "Source",
    target_col: str = "Cible",
) -> pd.DataFrame:
    """
    Construit un DataFrame "Source -> Cible" à partir des liens Jira portant
    l'un des libellés `link_labels`. Généralise le mécanisme utilisé pour
    les anomalies liées (defect_link_labels) et la couverture de tests
    (test_link_labels) : parcourt TOUS les tickets (pas seulement un type
    précis), le libellé configuré pouvant apparaître de chaque côté de la
    relation selon son sens.
    """
    columns = [source_col, target_col, "Résumé source"]
    if not link_labels:
        return pd.DataFrame(columns=columns)

    labels = set(link_labels)
    rows = []
    for issue in issues:
        linked_keys = _linked_keys_for_labels(issue, labels)
        if not linked_keys:
            continue
        summary = (issue.get("fields") or {}).get("summary", "")
        key = issue.get("key")
        for target_key in linked_keys:
            rows.append({source_col: key, target_col: target_key, "Résumé source": summary})

    return pd.DataFrame(rows, columns=columns)


# ---------------------------------------------------------------------
# Anomalies liées à un ticket (Story/Task/...)
# ---------------------------------------------------------------------
def build_defect_links(
    issues: List[Dict[str, Any]],
    defect_link_labels: List[str],
) -> pd.DataFrame:
    """
    Construit un DataFrame "Anomalie -> Ticket lié" à partir des liens Jira
    portant l'un des libellés `defect_link_labels` (ex: "is defect of").
    """
    result = build_links_for_labels(
        issues, defect_link_labels, source_col="Anomalie", target_col="Ticket lié"
    )
    return result.rename(columns={"Résumé source": "Résumé anomalie"})


def build_defects_per_ticket(defect_links: pd.DataFrame, tickets_df: pd.DataFrame) -> pd.DataFrame:
    """Nombre d'anomalies liées par ticket, avec Story Points et densité de
    défauts (anomalies / Story Point) quand disponible."""
    columns = ["Ticket", "Type", "Statut", "Nb anomalies liées", "Story Points", "Densité (anos/SP)"]
    if defect_links.empty:
        return pd.DataFrame(columns=columns)

    counts = (
        defect_links.groupby("Ticket lié").size().reset_index(name="Nb anomalies liées")
        .rename(columns={"Ticket lié": "Ticket"})
    )

    available_cols = [c for c in ["Ticket", "Type", "Story Points", "Statut"] if c in tickets_df.columns]
    merged = counts.merge(tickets_df[available_cols], on="Ticket", how="left")

    if "Story Points" in merged.columns:
        merged["Densité (anos/SP)"] = merged.apply(
            lambda r: round(r["Nb anomalies liées"] / r["Story Points"], 2)
            if pd.notna(r.get("Story Points")) and r.get("Story Points", 0) > 0
            else None,
            axis=1,
        )
    else:
        merged["Densité (anos/SP)"] = None

    return merged.sort_values("Nb anomalies liées", ascending=False).reset_index(drop=True)


# ---------------------------------------------------------------------
# Couverture de test par User Story / Task
# ---------------------------------------------------------------------
TEST_LINK_COLUMNS = ["Test", "Ticket testé", "Projet du test", "Type du test", "Statut du test", "Résumé du test"]


def _issue_info(issue: Dict[str, Any]) -> Dict[str, Any]:
    fields = issue.get("fields") or {}
    return {"Type du test": (fields.get("issuetype") or {}).get("name"),
            "Statut du test": (fields.get("status") or {}).get("name"),
            "Résumé du test": fields.get("summary")}


def build_test_links(issues: List[Dict[str, Any]], test_link_labels: List[str]) -> pd.DataFrame:
    """
    Paires (Test, Ticket testé), lues DES DEUX CÔTÉS du lien Jira :
    - côté test : le Test porte le libellé de test_link_labels (« tests ») vers le ticket ;
    - côté ticket testé : la US porte le même type de lien dans l'autre sens (« is tested by ») ; le test est
      alors connu même s'il n'est PAS chargé (projet de tests à part), avec son type, son statut et son résumé
      tels que Jira les renvoie dans le lien.
    """
    if not test_link_labels:
        return pd.DataFrame(columns=TEST_LINK_COLUMNS)
    labels = set(test_link_labels)
    by_key = {i.get("key"): i for i in issues or [] if i.get("key")}
    pairs: Dict[tuple, Dict[str, Any]] = {}
    for issue in issues or []:
        key = issue.get("key")
        for link in (issue.get("fields") or {}).get("issuelinks") or []:
            link_type = link.get("type") or {}
            if link.get("outwardIssue") and link_type.get("outward") in labels:      # ce ticket « tests » l'autre
                test, tested, info_src = key, link["outwardIssue"].get("key"), issue
            elif link.get("inwardIssue") and link_type.get("outward") in labels:      # l'autre « tests » ce ticket
                test, tested, info_src = link["inwardIssue"].get("key"), key, link["inwardIssue"]
            else:
                continue
            if not test or not tested:
                continue
            info = _issue_info(by_key.get(test) or info_src)
            current = pairs.get((test, tested))
            if current is None or (not current["Type du test"] and info["Type du test"]):
                pairs[(test, tested)] = {"Test": test, "Ticket testé": tested,
                                         "Projet du test": str(test).split("-")[0], **info}
    return pd.DataFrame(list(pairs.values()), columns=TEST_LINK_COLUMNS)


def build_test_coverage(
    issues: List[Dict[str, Any]],
    test_link_labels: List[str],
    tickets_df: pd.DataFrame,
) -> pd.DataFrame:
    """
    Couverture de test par User Story / Task : pour chaque ticket de type
    "feature" (Story/Epic) ou "task" (Task), hors sous-tâches et anomalies,
    indique si au moins un Test lui est lié via `test_link_labels` (lien lu des deux côtés, voir
    build_test_links), et lesquels.
    """
    columns = ["Ticket", "Projet", "Type", "Statut", "Nb tests liés", "Tests liés", "Couvert"]
    if not test_link_labels or tickets_df.empty or "Type Groupe" not in tickets_df.columns:
        return pd.DataFrame(columns=columns)

    eligible = tickets_df[tickets_df["Type Groupe"].isin(["feature", "task"])].copy()
    if "Est sous-tâche" in eligible.columns:
        eligible = eligible[~eligible["Est sous-tâche"].fillna(False)]
    if eligible.empty:
        return pd.DataFrame(columns=columns)

    links = build_test_links(issues, test_link_labels)
    tests_of = links.groupby("Ticket testé")["Test"].apply(lambda s: ", ".join(sorted(set(s)))) if not links.empty \
        else pd.Series(dtype=object)
    counts = links.groupby("Ticket testé")["Test"].nunique() if not links.empty else pd.Series(dtype=int)

    eligible["Nb tests liés"] = eligible["Ticket"].map(counts).fillna(0).astype(int)
    eligible["Tests liés"] = eligible["Ticket"].map(tests_of).fillna("")
    eligible["Couvert"] = eligible["Nb tests liés"] > 0
    if "Projet" not in eligible.columns:
        eligible["Projet"] = eligible["Ticket"].astype(str).str.split("-").str[0]
    return eligible[columns].reset_index(drop=True)


def coverage_by_project(coverage_df: pd.DataFrame) -> pd.DataFrame:
    """Couverture par projet Jira de la US / Task."""
    columns = ["Projet", "US/Task", "Couvertes", "Non couvertes", "Taux de couverture (%)"]
    if coverage_df.empty:
        return pd.DataFrame(columns=columns)
    g = coverage_df.groupby("Projet")["Couvert"].agg(["size", "sum"]).reset_index()
    g.columns = ["Projet", "US/Task", "Couvertes"]
    g["Couvertes"] = g["Couvertes"].astype(int)
    g["Non couvertes"] = g["US/Task"] - g["Couvertes"]
    g["Taux de couverture (%)"] = (100 * g["Couvertes"] / g["US/Task"]).round(1)
    return g[columns]


def compute_test_coverage_summary(coverage_df: pd.DataFrame) -> Dict[str, Any]:
    """Taux de couverture de test global (% de US/Task ayant au moins un test lié)."""
    if coverage_df.empty:
        return {"total": 0, "couverts": 0, "non_couverts": 0, "taux_pct": None}

    total = len(coverage_df)
    couverts = int(coverage_df["Couvert"].sum())
    return {
        "total": total,
        "couverts": couverts,
        "non_couverts": total - couverts,
        "taux_pct": round(couverts / total * 100, 1) if total else None,
    }


# ---------------------------------------------------------------------
# Anomalies avant/après livraison (indicateur de régression)
# ---------------------------------------------------------------------
def classify_defect_timing(defect_links: pd.DataFrame, tickets_df: pd.DataFrame) -> pd.DataFrame:
    """
    Pour chaque anomalie liée, détermine si elle a été créée avant ou après
    la livraison du ticket auquel elle est liée : une anomalie créée après
    la "Date livraison" du ticket lié est un signal de régression (le
    problème est apparu après une mise en production/livraison).
    """
    columns = ["Anomalie", "Ticket lié", "Anomalie créée", "Livraison du lié", "Timing"]
    if defect_links.empty or "Date livraison" not in tickets_df.columns:
        return pd.DataFrame(columns=columns)

    # Dictionnaires natifs construits UNE FOIS avant la boucle, plutôt que
    # lookup.loc[cle, col] répété à chaque itération (+ df.iterrows(), lui
    # aussi coûteux) — même correctif que compute_reestimation_table
    # (services/estimation_stability.py) pour la même raison : .loc dans
    # une boucle Python repasse par toute la machinerie d'indexation
    # pandas à chaque appel, largement plus lent qu'un dict natif.
    created_by_ticket = tickets_df.set_index("Ticket")["Date création"].to_dict()
    livraison_by_ticket = tickets_df.set_index("Ticket")["Date livraison"].to_dict()

    rows = []
    for anomalie_key, parent_key in zip(defect_links["Anomalie"], defect_links["Ticket lié"]):
        if anomalie_key not in created_by_ticket or parent_key not in livraison_by_ticket:
            continue

        anomalie_created = created_by_ticket[anomalie_key]
        parent_livraison = livraison_by_ticket[parent_key]

        if pd.isna(anomalie_created) or pd.isna(parent_livraison):
            timing = "Inconnu (date manquante)"
        elif anomalie_created > parent_livraison:
            timing = "Après livraison (régression)"
        else:
            timing = "Avant livraison"

        rows.append(
            {
                "Anomalie": anomalie_key,
                "Ticket lié": parent_key,
                "Anomalie créée": anomalie_created,
                "Livraison du lié": parent_livraison,
                "Timing": timing,
            }
        )

    return pd.DataFrame(rows, columns=columns)


# ---------------------------------------------------------------------
# Vue d'ensemble Xray (Test / Test Execution / Test Plan)
# ---------------------------------------------------------------------
def get_xray_type_names(config: Dict[str, Any]) -> Dict[str, List[str]]:
    """
    Récupère les noms de types de tickets Xray déclarés dans issue_types
    (clés conventionnelles : test, test_execution, test_plan). Retourne un
    dict {rôle: [noms de types]}, vide si non configuré.
    """
    issue_types = config.get("issue_types", {}) or {}
    return {
        "test": issue_types.get("test", []) or [],
        "test_execution": issue_types.get("test_execution", []) or [],
        "test_plan": issue_types.get("test_plan", []) or [],
    }


def build_xray_overview(tickets_df: pd.DataFrame, config: Dict[str, Any]) -> Dict[str, Any]:
    """
    Vue d'ensemble des tickets Xray détectés : effectifs par rôle (Test,
    Test Execution, Test Plan) et répartition des statuts des Test
    Execution (souvent le seul indicateur pass/fail disponible sans champ
    personnalisé dédié, ni accès à l'API Xray dédiée — voir la note sur
    test_passed_statuses/test_failed_statuses ci-dessous).

    ⚠️ Cette app n'a PAS accès à l'API Xray dédiée (Test Runs détaillés
    par test individuel au sein d'une exécution) — seulement à l'API Jira
    standard. Le "taux de réussite" ci-dessous est donc calculé sur le
    statut du ticket TEST EXECUTION lui-même (son propre workflow Jira,
    ex: "Passed"/"Failed"/"In Progress"), pas sur le détail de chaque test
    individuel exécuté à l'intérieur. Pour la plupart des configurations
    Xray, le statut du ticket Test Execution reflète bien le résultat
    global, mais ce n'est pas garanti selon votre paramétrage.
    """
    xray_types = get_xray_type_names(config)
    all_configured = any(xray_types.values())

    result: Dict[str, Any] = {
        "configured": all_configured,
        "counts": {},
        "test_execution_status": None,
        "taux_reussite_pct": None,
        "nb_passed": None,
        "nb_failed": None,
    }

    if not all_configured or tickets_df.empty:
        return result

    for role, type_names in xray_types.items():
        if not type_names:
            result["counts"][role] = 0
            continue
        result["counts"][role] = int(tickets_df["Type"].isin(type_names).sum())

    test_exec_types = xray_types.get("test_execution", [])
    if test_exec_types:
        subset = tickets_df[tickets_df["Type"].isin(test_exec_types)]
        if not subset.empty:
            result["test_execution_status"] = (
                subset["Statut"].value_counts().reset_index().rename(
                    columns={"index": "Statut", "Statut": "Nombre"}
                )
            )
            result["test_execution_status"].columns = ["Statut", "Nombre"]

            # Taux de réussite (%) : nécessite que l'utilisateur ait
            # explicitement indiqué quels statuts Jira correspondent à un
            # succès/échec (varie totalement selon le workflow Test
            # Execution de chaque instance — impossible à deviner).
            passed_statuses = config.get("test_passed_statuses", []) or []
            failed_statuses = config.get("test_failed_statuses", []) or []
            if passed_statuses or failed_statuses:
                nb_passed = int(subset["Statut"].isin(passed_statuses).sum())
                nb_failed = int(subset["Statut"].isin(failed_statuses).sum())
                total_classe = nb_passed + nb_failed
                result["nb_passed"] = nb_passed
                result["nb_failed"] = nb_failed
                if total_classe > 0:
                    result["taux_reussite_pct"] = round(nb_passed / total_classe * 100, 1)

    return result
