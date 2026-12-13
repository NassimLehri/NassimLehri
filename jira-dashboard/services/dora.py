"""
services/dora.py
=================
Indicateurs inspirés de DORA, calculés à partir des tickets Jira.

Jira ne voit ni les déploiements ni les incidents de production : chaque
indicateur est donc une APPROXIMATION, et seule celle qui reste comparable aux
repères publiés par DORA reçoit un palier Elite / High / Medium / Low
(voir INDICATORS) :

- Fréquence de livraison : jours où au moins un ticket atteint un statut de
  deployment_statuses (une livraison de 20 tickets compte UNE fois). Palier affiché.
- Cycle Time (début dev -> fermeture) : approche le Lead Time for Change, mais
  inclut le développement et s'arrête à la fermeture Jira. Pas de palier.
- Délai de résolution des anomalies (création -> fermeture), éventuellement limité
  aux environnements de incident_environments : approche le MTTR. Pas de palier.
- Taux de retour en développement (rollback_transitions) : du retravail AVANT la
  production, pas des échecs en production. Pas de palier.
"""

from __future__ import annotations

from typing import Any, Dict, Optional

import pandas as pd

from services.anomalies import filter_anomalies, select_anomalies
from services.metrics import status_values
from services.release_dates import DEPLOY_DATE_COL, RELEASE_DATE_COL, version_source_projects


# ---------------------------------------------------------------------
# Repères sectoriels DORA (Elite/High/Medium/Low)
# ---------------------------------------------------------------------
# Seuils issus des rapports "State of DevOps" (DORA/Google), tels que
# couramment cités dans la littérature — une référence pour se situer,
# PAS une vérité scientifique exacte : ces bornes varient légèrement
# d'un rapport à l'autre selon l'année. Exprimés dans l'unité la plus
# naturelle pour chaque métrique, en 3 seuils ORDONNÉS DU MEILLEUR AU
# PIRE (voir classify_dora_band pour leur usage exact).
DORA_BANDS = {
    "deployment_frequency": {
        # En déploiements par JOUR. Seuils CONTINUS (pas de trou entre deux
        # paliers) : Elite >= 1/jour ; High de 1/mois à 1/jour ; Medium de
        # 1/6mois à 1/mois ; Low en dessous.
        "seuils": [1.0, 1 / 30, 1 / 180],
        "higher_is_better": True,
        "unite": "/jour",
    },
    "lead_time": {
        # En JOURS. Elite : < 1 jour ; High : < 1 semaine ; Medium : < 6 mois.
        "seuils": [1.0, 7.0, 180.0],
        "higher_is_better": False,
        "unite": "j",
    },
    "mttr": {
        # En JOURS. Elite : < 1 heure ; High : < 1 jour ; Medium : < 1 semaine.
        "seuils": [1 / 24, 1.0, 7.0],
        "higher_is_better": False,
        "unite": "j",
    },
    "change_failure_rate": {
        # En %. Bornes moins nettement établies dans la littérature DORA que
        # les 3 autres métriques (plusieurs rapports regroupent Elite et High
        # ensemble) — à prendre avec d'autant plus de recul.
        "seuils": [5.0, 15.0, 30.0],
        "higher_is_better": False,
        "unite": "%",
    },
}

BAND_COLORS = {"Elite": "#2ca02c", "High": "#8fbc3f", "Medium": "#ff7f0e", "Low": "#d62728"}


def classify_dora_band(value: Optional[float], metric_key: str) -> Optional[str]:
    """
    Classe `value` (déjà dans l'unité attendue par DORA_BANDS[metric_key])
    en Elite/High/Medium/Low. Retourne None si `value` est None (pas de
    classement possible, jamais une classe "Low" par défaut qui laisserait
    croire à une donnée réelle).
    """
    if value is None:
        return None
    spec = DORA_BANDS[metric_key]
    b1, b2, b3 = spec["seuils"]
    if spec["higher_is_better"]:
        if value >= b1:
            return "Elite"
        if value >= b2:
            return "High"
        if value >= b3:
            return "Medium"
        return "Low"
    else:
        if value <= b1:
            return "Elite"
        if value <= b2:
            return "High"
        if value <= b3:
            return "Medium"
        return "Low"



# ---------------------------------------------------------------------
# Libellés et comparabilité (page DORA, Accueil, rapport PDF)
# ---------------------------------------------------------------------
INDICATORS = {
    "deployment_frequency": {
        "libelle": "Fréquence de livraison",
        "court": "Fréquence de livraison",
        "dora": "Deployment Frequency",
        "comparable": True,
        "explication": "Jours de mise en production : jours où au moins un ticket atteint un statut de "
        "deployment_statuses, ou, pour les projets de deployment_source_by_project à « version » (ex. LIMU), "
        "dates de sortie des Fix Versions publiées (une version = un jour de livraison). Comparable à DORA si "
        "ces statuts / versions correspondent bien à une mise en production.",
    },
    "lead_time": {
        "libelle": "Cycle Time (début dev → fermeture)",
        "court": "Cycle Time",
        "dora": "Lead Time for Change",
        "comparable": False,
        "explication": "DORA mesure du commit à la production ; ici on part du début du développement "
        "et on s'arrête à la fermeture Jira (souvent avant la production) : pas de palier DORA.",
    },
    "mttr": {
        "libelle": "Délai de résolution des anomalies",
        "court": "Résolution des anomalies",
        "dora": "MTTR",
        "comparable": False,
        "explication": "DORA mesure le rétablissement du service après un incident de production "
        "(en heures) ; ici, création → fermeture des anomalies (limitées à incident_environments "
        "si renseigné) : pas de palier DORA.",
    },
    "change_failure_rate": {
        "libelle": "Taux de retour en développement",
        "court": "Retours en développement",
        "dora": "Change Failure Rate",
        "comparable": False,
        "explication": "DORA mesure les déploiements qui provoquent un échec en production ; ici, "
        "les tickets renvoyés en développement (rollback_transitions), donc du retravail avant la "
        "production : pas de palier DORA.",
    },
}


def indicator_label(key: str) -> str:
    """Libellé affiché, ex. « Délai de résolution des anomalies (≈ MTTR) »."""
    spec = INDICATORS[key]
    return f"{spec['libelle']} (≈ {spec['dora']})"


DEFAULT_DEPLOYMENT_STATUSES = ["Livré", "Fermé"]


def deployed_tickets(df: pd.DataFrame, config: Dict[str, Any]) -> pd.DataFrame:
    """Tickets comptés comme DÉPLOYÉS, avec leur date de déploiement (colonne DEPLOY_DATE_COL).

    - Par défaut : statut courant dans deployment_statuses ET date de fermeture connue (date = fermeture).
    - Projets de deployment_source_by_project à « version » (ex. LIMU, où aucun statut ne marque la mise
      en prod) : tickets dont une Fix Version est PUBLIÉE (date = sa date de sortie), quel que soit leur
      statut.
    Partagé par la fréquence de livraison, le taux par jour, l'Accueil et le comité mensuel."""
    if df.empty or "Statut" not in df.columns or "Date fermeture" not in df.columns:
        return df.iloc[0:0].assign(**{DEPLOY_DATE_COL: pd.Series(dtype="datetime64[ns]")})
    statuses = config.get("deployment_statuses", DEFAULT_DEPLOYMENT_STATUSES)
    by_version = version_source_projects(config)
    in_version = df["Projet"].astype(str).isin(by_version) if by_version and "Projet" in df.columns \
        else pd.Series(False, index=df.index)
    by_status = df[~in_version & df["Statut"].isin(statuses)].dropna(subset=["Date fermeture"])
    by_status = by_status.assign(**{DEPLOY_DATE_COL: pd.to_datetime(by_status["Date fermeture"])})
    if not in_version.any() or RELEASE_DATE_COL not in df.columns:
        return by_status
    released = df[in_version].dropna(subset=[RELEASE_DATE_COL])
    released = released.assign(**{DEPLOY_DATE_COL: pd.to_datetime(released[RELEASE_DATE_COL])})
    return pd.concat([by_status, released])


def compute_deployment_rate_per_day(df: pd.DataFrame, config: Dict[str, Any]) -> Optional[float]:
    """
    Nombre moyen de déploiements par JOUR sur toute la période couverte
    par la sélection (du plus ancien au plus récent déploiement) — pas un
    simple total, nécessaire pour classer Deployment Frequency (voir
    DORA_BANDS, exprimée en déploiements/jour). Nécessite au moins 2
    déploiements à des dates différentes pour qu'une période ait un sens
    (sinon : combien de temps représente UN SEUL déploiement ? Aucune
    réponse sensée, mieux vaut None qu'une fausse précision).
    """
    deployed = deployed_tickets(df, config)
    if len(deployed) < 2:
        return None
    span_days = (deployed[DEPLOY_DATE_COL].max() - deployed[DEPLOY_DATE_COL].min()).total_seconds() / 86400
    if span_days <= 0:
        return None
    return len(deployed) / span_days


def assess_change_failure_rate(
    cfr: Dict[str, Any], df: pd.DataFrame, config: Dict[str, Any], min_deployments: int = 10
) -> Dict[str, Any]:
    """
    Le Change Failure Rate est-il ÉVALUABLE sur cette sélection ? Un taux affiché
    (et surtout un badge Elite) n'a de sens que si des retours arrière peuvent
    réellement être détectés : un 0 % peut simplement vouloir dire « aucune
    transition de rollback_transitions ne correspond aux statuts de ce projet ».
    Retourne {"reliable": bool, "reason": str | None}.
    """
    if cfr.get("taux_pct") is None:
        return {"reliable": False, "reason": "(pas assez de données)"}
    if cfr.get("nb_deploiements", 0) < min_deployments:
        return {"reliable": False, "reason": f"(moins de {min_deployments} déploiements : un taux serait du bruit)"}
    definitions = config.get("rollback_transitions") or []
    if not definitions:
        return {"reliable": False, "reason": "(aucune transition définie dans rollback_transitions)"}
    if cfr.get("nb_rollback", 0) == 0:
        seen = set()
        for transitions in df["_transitions"]:
            for t in transitions or []:
                seen.add(t.get("from_status"))
                seen.add(t.get("to_status"))
        if not any(d.get("from") in seen and d.get("to") in seen for d in definitions):
            return {
                "reliable": False,
                "reason": "(aucune transition de rollback_transitions n'existe dans cette sélection : "
                "taux non évaluable, pas forcément 0 %)",
            }
    return {"reliable": True, "reason": None}


def deployment_frequency(df: pd.DataFrame, config: Dict[str, Any]) -> pd.DataFrame:
    """Nombre de tickets livrés/fermés, groupés par sprint."""
    deployed = deployed_tickets(df, config)
    if deployed.empty:
        return pd.DataFrame(columns=["Sprint", "Déploiements"])

    # Tickets sans sprint (Kanban, LIVE...) regroupés sous un libellé visible : avec un Sprint vide
    # (NaN), la barre n'était pas dessinée et le graphique restait vide.
    deployed = deployed.assign(Sprint=deployed["Sprint"].fillna("Sans sprint"))
    result = (
        deployed.groupby("Sprint", dropna=False)
        .size()
        .reset_index(name="Déploiements")
        .sort_values("Sprint")
    )
    return result


def lead_time_for_change(df: pd.DataFrame) -> Dict[str, Any]:
    """Moyenne et médiane du Lead Time for Change (EN COURS DE DEV -> FERMÉ)."""
    if "Cycle Time (j)" not in df.columns:
        return {"moyenne_j": None, "mediane_j": None, "serie": pd.Series(dtype=float)}
    valid = df.dropna(subset=["Cycle Time (j)"])
    if valid.empty:
        return {"moyenne_j": None, "mediane_j": None, "serie": pd.Series(dtype=float)}
    return {
        "moyenne_j": valid["Cycle Time (j)"].mean(),
        "mediane_j": valid["Cycle Time (j)"].median(),
        "serie": valid["Cycle Time (j)"],
    }


def mttr(df: pd.DataFrame, config: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """
    Délai de résolution des ANOMALIES (Lead Time : création -> fermeture), approximation du
    MTTR. Si config['incident_environments'] est renseigné (ex. [Production]), seules les
    anomalies constatées dans ces environnements comptent (au plus près d'un incident).
    """
    config = config or {}
    has_type = "Type" in df.columns or "Type Groupe" in df.columns
    anomalies = select_anomalies(df, config) if has_type and not df.empty else df.iloc[0:0]
    environments = config.get("incident_environments") or None
    if environments and not anomalies.empty:
        anomalies = filter_anomalies(anomalies, environments=list(environments))
    empty = {"moyenne_j": None, "mediane_j": None, "serie": pd.Series(dtype=float), "nb": 0,
             "environnements": environments}
    if anomalies.empty or "Lead Time (j)" not in anomalies.columns:
        return empty
    valid = anomalies.dropna(subset=["Lead Time (j)"])
    if valid.empty:
        return empty
    return {
        "moyenne_j": valid["Lead Time (j)"].mean(),
        "mediane_j": valid["Lead Time (j)"].median(),
        "serie": valid["Lead Time (j)"],
        "nb": len(valid),
        "environnements": environments,
    }


def delivery_days(df: pd.DataFrame, config: Dict[str, Any]) -> Dict[str, Any]:
    """
    Livraisons comptées en JOURS distincts (un jour avec au moins un ticket livré = une
    livraison) : une version de 20 tickets ne compte qu'une fois, contrairement au nombre de
    tickets. `par_jour` = jours de livraison / jours couverts (du premier au dernier jour de
    livraison inclus), dans l'unité de DORA_BANDS["deployment_frequency"]. None tant qu'il y a
    moins de 2 jours de livraison (une seule date ne définit pas de rythme).
    """
    deployed = deployed_tickets(df, config)
    days = pd.to_datetime(deployed[DEPLOY_DATE_COL]).dt.normalize().drop_duplicates().sort_values()
    out = {"jours_livraison": int(len(days)), "nb_tickets": int(len(deployed)), "periode_j": None, "par_jour": None}
    if len(days) >= 2:
        span = (days.iloc[-1] - days.iloc[0]).days + 1
        out["periode_j"] = span
        out["par_jour"] = len(days) / span
    return out


def change_failure_rate(df: pd.DataFrame, config: Dict[str, Any]) -> Dict[str, Any]:
    """
    % de tickets ayant connu au moins un retour arrière parmi les
    transitions définies dans config['rollback_transitions'].
    """
    rollback_defs = config.get("rollback_transitions", [])
    if df.empty or "_transitions" not in df.columns:
        return {"taux_pct": None, "nb_rollback": 0, "nb_deploiements": 0}

    deployment_statuses = set(config.get("deployment_statuses", DEFAULT_DEPLOYMENT_STATUSES))
    # Statuts constituant une "tentative de déploiement" : on part de la
    # configuration (avec ses alias éventuels) plutôt que de valeurs en dur,
    # pour rester correct quelle que soit la casse réellement utilisée sur
    # l'instance Jira (bug précédent : "EN TEST"/"APPROUVÉ" en dur ne
    # correspondaient plus à "En test"/"Approuvé" une fois la casse corrigée).
    attempt_statuses = (
        deployment_statuses
        | set(status_values(config, "en_test"))
        | set(status_values(config, "approuve"))
    )

    nb_rollback = 0
    nb_deploiements = 0

    # zip() direct sur les colonnes nécessaires plutôt que df.iterrows() :
    # iterrows() reconstruit un objet Series pandas complet (avec inférence
    # de type) pour CHAQUE ligne, ce qui domine largement le temps
    # d'exécution sur un gros volume — zip() itère directement sur les
    # valeurs brutes des deux colonnes utilisées ci-dessous, sans ce
    # surcoût. Logique de calcul strictement identique, seule la façon de
    # parcourir le DataFrame change. Mesuré : ~3x plus rapide sur 2000
    # tickets (73ms -> ~25ms).
    for transitions, statut in zip(df["_transitions"], df["Statut"]):
        transitions = transitions or []
        has_rollback = False
        has_deployment_attempt = False

        for t in transitions:
            for rb in rollback_defs:
                if t["from_status"] == rb["from"] and t["to_status"] == rb["to"]:
                    has_rollback = True
            if t["to_status"] in attempt_statuses:
                has_deployment_attempt = True

        if has_deployment_attempt or statut in deployment_statuses:
            nb_deploiements += 1
        if has_rollback:
            nb_rollback += 1

    taux = (nb_rollback / nb_deploiements * 100) if nb_deploiements else None
    return {
        "taux_pct": taux,
        "nb_rollback": nb_rollback,
        "nb_deploiements": nb_deploiements,
    }


def build_dora_summary(df: pd.DataFrame, config: Dict[str, Any]) -> pd.DataFrame:
    """Tableau récapitulatif des indicateurs (export Excel de la page Tickets)."""
    livraisons = delivery_days(df, config)
    ltc = lead_time_for_change(df)
    mttr_res = mttr(df, config)
    cfr = change_failure_rate(df, config)
    band = classify_dora_band(livraisons["par_jour"], "deployment_frequency")

    def row(key, detail, valeur, unite, palier=None):
        return {"Indicateur": f"{indicator_label(key)} - {detail}", "Valeur": valeur, "Unité": unite,
                "Palier DORA": palier or ("non comparable" if not INDICATORS[key]["comparable"] else "-")}

    return pd.DataFrame([
        row("deployment_frequency", "jours de livraison", livraisons["jours_livraison"], "jours", band),
        row("deployment_frequency", "tickets livrés", livraisons["nb_tickets"], "tickets", band),
        row("lead_time", "moyenne", ltc["moyenne_j"], "jours"),
        row("lead_time", "médiane", ltc["mediane_j"], "jours"),
        row("mttr", "moyenne", mttr_res["moyenne_j"], "jours"),
        row("mttr", "médiane", mttr_res["mediane_j"], "jours"),
        row("change_failure_rate", "taux", cfr["taux_pct"], "%"),
    ])
