"""
services/config_checks.py
=========================
Contrôles de cohérence de config/workflow.yaml.

Une incohérence de configuration ne fait pas planter l'application : elle
fausse SILENCIEUSEMENT les indicateurs (colonne vide, DORA gonflé, défauts mal
comptés...). Ces contrôles la rendent visible : barre latérale (compteur) et
page Administration (détail et correction proposée). Les mêmes règles sont
vérifiées par tests/test_workflow_config.py sur le vrai fichier.

Niveaux :
- « erreur »    : le résultat est faux à coup sûr (à corriger) ;
- « attention » : très probablement une erreur, à vérifier ;
- « info »      : contrôle sur les données chargées (statut jamais rencontré :
                  faute de frappe, ou statut d'un projet non chargé).
"""

from __future__ import annotations

from dataclasses import dataclass
from itertools import chain
from typing import Any, Dict, Iterable, List, Optional, Set

import pandas as pd

from services.jira_fields import normalize_team_key as _norm
from services.workflow_config import status_values

ERREUR, ATTENTION, INFO = "erreur", "attention", "info"
LEVEL_ORDER = {ERREUR: 0, ATTENTION: 1, INFO: 2}

PHASE_KEYS = (
    "dev_start_status",
    "dev_end_status",
    "test_start_status",
    "test_end_status",
    "review_start_status",
)


@dataclass(frozen=True)
class Finding:
    niveau: str
    cle: str
    probleme: str
    correction: str


def _values(config: Dict[str, Any], key: str) -> List[str]:
    """Statuts d'une clé, qu'elle soit une liste ou un dictionnaire {type/projet: [...]}."""
    value = config.get(key) or []
    if isinstance(value, dict):
        return [str(s) for s in chain.from_iterable(v or [] for v in value.values())]
    return [str(s) for s in value]


def _normset(statuses: Iterable[str]) -> Set[str]:
    return {_norm(s) for s in statuses}


def _check_deployment(config: Dict[str, Any]) -> List[Finding]:
    intermediate = _normset(_values(config, "review_start_status") + _values(config, "test_start_status"))
    wrong = [s for s in config.get("deployment_statuses") or [] if _norm(s) in intermediate]
    if not wrong:
        return []
    return [Finding(
        ERREUR, "deployment_statuses",
        f"Statut(s) intermédiaire(s) compté(s) comme déploiement : {', '.join(wrong)} "
        "(ils ouvrent aussi la revue ou les tests). La fréquence de déploiement DORA est gonflée.",
        f"Retirer {', '.join(wrong)} de deployment_statuses.",
    )]


def _check_closing(config: Dict[str, Any]) -> List[Finding]:
    other = _normset((config.get("active_statuses") or []) + (config.get("backlog_statuses") or []))
    wrong = [s for s in config.get("closing_statuses") or [] if _norm(s) in other]
    if not wrong:
        return []
    return [Finding(
        ERREUR, "closing_statuses",
        f"Statut(s) à la fois terminé(s) et actif(s)/backlog : {', '.join(wrong)}.",
        "Retirer ces statuts de active_statuses / backlog_statuses, ou de closing_statuses.",
    )]


def _check_links(config: Dict[str, Any]) -> List[Finding]:
    """Seul cas signalé : le MÊME libellé sert aux anomalies et aux tests (les mêmes liens seraient comptés
    deux fois, comme anomalies liées et comme couverture de test). Le nom du libellé lui-même n'est pas
    jugé : il dépend de l'instance (ex. « tested by » relie bien les anomalies sur certaines instances Xray)."""
    tests = _normset(config.get("test_link_labels") or [])
    both = [s for s in config.get("defect_link_labels") or [] if _norm(s) in tests]
    if not both:
        return []
    return [Finding(
        ATTENTION, "defect_link_labels",
        f"Libellé(s) utilisé(s) à la fois pour les anomalies et pour les tests : {', '.join(both)}. Les mêmes "
        "liens comptent alors comme anomalies liées ET comme couverture de test.",
        "Vérifier dans l'encart de diagnostic de la page Tests / Xray quel libellé relie les anomalies et "
        "lequel relie les tests.",
    )]


def _check_project_scoped(config: Dict[str, Any]) -> List[Finding]:
    composite = set()
    for key in PHASE_KEYS:
        value = config.get(key)
        if isinstance(value, dict):
            composite |= {str(k) for k in value if ":" in str(k)}
    findings = []
    for ck in sorted(composite):
        missing = [key for key in ("dev_start_status", "test_start_status")
                   if ck not in (config.get(key) or {})]
        if missing:
            simple = ck.split(":", 1)[1]
            findings.append(Finding(
                ATTENTION, ", ".join(missing),
                f"« {ck} » est défini pour certaines phases mais pas dans {', '.join(missing)} : "
                f"ces phases reprennent la clé « {simple} », c'est-à-dire le workflow d'un autre projet.",
                f"Ajouter « {ck} » dans {', '.join(missing)} avec les statuts de ce projet.",
            ))
    return findings


def _check_types(config: Dict[str, Any]) -> List[Finding]:
    declared = set(chain.from_iterable((config.get("issue_types") or {}).values()))
    unknown = set()
    for key in PHASE_KEYS:
        value = config.get(key)
        if isinstance(value, dict):
            unknown |= {str(k).split(":")[-1] for k in value} - declared
    if not unknown:
        return []
    return [Finding(
        ATTENTION, "issue_types",
        f"Type(s) utilisé(s) dans les phases mais absent(s) de issue_types : {', '.join(sorted(unknown))}.",
        "Ajouter ces types dans issue_types (ou corriger leur orthographe dans les phases).",
    )]


def _check_board_columns(config: Dict[str, Any]) -> List[Finding]:
    # {colonne: {statut normalisé: libellé d'origine}} : comparaison tolérante, affichage fidèle.
    columns = {
        name: {_norm(s): str(s) for s in statuses or []}
        for name, statuses in (config.get("board_columns") or {}).items()
    }
    if not columns:
        return []
    findings = []
    seen: Dict[str, str] = {}
    for name, statuses in columns.items():
        for key, label in statuses.items():
            if key in seen:
                findings.append(Finding(
                    ERREUR, "board_columns",
                    f"« {label} » est dans deux colonnes : {seen[key]} et {name}.",
                    "Garder ce statut dans une seule colonne.",
                ))
            else:
                seen[key] = name

    analysis = _normset(status_values(config, "analyse_metier") + status_values(config, "analyse_technique"))
    dev = _normset(_values(config, "dev_start_status"))
    for name, statuses in columns.items():
        mixed = sorted(label for key, label in statuses.items() if key in analysis)
        if dev & set(statuses) and mixed:
            findings.append(Finding(
                ATTENTION, "board_columns",
                f"La colonne de développement « {name} » contient des statuts d'analyse : {', '.join(mixed)}.",
                "Retirer ces statuts de la colonne (ils forment alors leur propre colonne).",
            ))

    review = {_norm(s): s for s in _values(config, "review_start_status")}
    holding = {seen[key] for key in review if key in seen}
    if len(holding) > 1:
        findings.append(Finding(
            ATTENTION, "board_columns",
            f"Les débuts de revue (review_start_status) sont répartis sur plusieurs colonnes : {', '.join(sorted(holding))}.",
            "Regrouper les statuts de review_start_status dans une seule colonne.",
        ))
    elif holding:
        col = holding.pop()
        absent = sorted(label for key, label in review.items() if key not in columns[col])
        if absent:
            findings.append(Finding(
                ATTENTION, "board_columns",
                f"Début(s) de revue absent(s) de la colonne « {col} » : {', '.join(absent)}.",
                f"Ajouter {', '.join(absent)} à la colonne « {col} ».",
            ))
    return findings


def _check_active_after_phase_end(config: Dict[str, Any]) -> List[Finding]:
    """Un statut qui MARQUE LA FIN des tests (test_end_status) n'est pas du travail : le temps passé
    dedans est de l'attente (livraison, mise en production). Le compter dans active_statuses gonfle
    l'efficacité « Travail vs attente »."""
    ends = {_norm(x): x for x in _values(config, "test_end_status")}
    wrong = [s for s in config.get("active_statuses") or [] if _norm(s) in ends]
    if not wrong:
        return []
    return [Finding(
        ATTENTION, "active_statuses",
        f"Statut(s) de fin des tests compté(s) comme travail actif : {', '.join(wrong)}. Le temps passé "
        "après la fin des tests est de l'attente (livraison) : l'efficacité « Travail vs attente » est gonflée.",
        f"Retirer {', '.join(wrong)} de active_statuses.",
    )]


ANOMALY_MEASURES = (
    "« Prête » → terminée",
    "Depuis la priorité → terminée",
    "« Prête » → livraison",
    "Depuis la priorité → livraison",
)


def _check_default_measure(config: Dict[str, Any]) -> List[Finding]:
    value = config.get("anomaly_default_measure")
    if not value or value in ANOMALY_MEASURES:
        return []
    return [Finding(
        ATTENTION, "anomaly_default_measure",
        f"Mesure par défaut inconnue : « {value} » (la page affiche alors la première mesure).",
        "Valeurs possibles, à recopier exactement : " + " · ".join(f"« {m} »" for m in ANOMALY_MEASURES) + ".",
    )]


def _check_hidden_pages(config: Dict[str, Any]) -> List[Finding]:
    from services.navigation import hideable_titles, unknown_or_protected
    unknown, protected = unknown_or_protected(config)
    findings = []
    if unknown:
        findings.append(Finding(
            ATTENTION, "hidden_pages",
            "Page(s) inconnue(s), donc toujours affichée(s) : " + ", ".join(f"« {t} »" for t in unknown) + ".",
            "Titres possibles (comme dans le menu) : " + " · ".join(hideable_titles()) + ".",
        ))
    if protected:
        findings.append(Finding(
            ATTENTION, "hidden_pages",
            "Page(s) qui ne peuvent pas être masquées : " + ", ".join(f"« {t} »" for t in protected) + ".",
            "Accueil, Guide des indicateurs et Administration restent toujours accessibles : retirez-les de la liste.",
        ))
    return findings


def _check_home_cards(config: Dict[str, Any]) -> List[Finding]:
    from services.home_kpis import CARD_TITLES, unknown_home_cards
    unknown = unknown_home_cards(config)
    if not unknown:
        return []
    return [Finding(
        ATTENTION, "home_cards",
        "Carte(s) inconnue(s), ignorée(s) : " + ", ".join(f"« {t} »" for t in unknown) + ".",
        "Valeurs possibles (clé ou titre) : " + " · ".join(f"{k} ({t})" for k, t in CARD_TITLES.items()) + ".",
    )]


def _check_holidays(config: Dict[str, Any], today: Optional[pd.Timestamp] = None) -> List[Finding]:
    """Décompte en jours ouvrés sans jours fériés pour l'année en cours (ou, à partir de novembre, pour
    l'année suivante) : les jours fériés seraient comptés comme travaillés, sans que rien ne le signale."""
    from services.business_days import is_working_mode
    modes = [config.get("delay_days"), config.get("anomaly_delay_days")]
    try:
        if not any(is_working_mode(m) for m in modes if m):
            return []
    except ValueError:
        return []
    today = pd.Timestamp(today) if today is not None else pd.Timestamp.now()
    years = set()
    for d in config.get("non_working_days") or []:
        try:
            years.add(pd.Timestamp(d).year)
        except (ValueError, TypeError):
            continue
    needed = [today.year] + ([today.year + 1] if today.month >= 11 else [])
    missing = [y for y in needed if y not in years]
    if not missing:
        return []
    return [Finding(
        ATTENTION, "non_working_days",
        f"Aucun jour férié pour {', '.join(map(str, missing))} alors que des délais sont comptés en jours ouvrés : "
        "ces jours fériés seraient comptés comme travaillés.",
        "Ajoutez les jours fériés de l'année dans non_working_days (format AAAA-MM-JJ).",
    )]


def _check_deployment_source(config: Dict[str, Any]) -> List[Finding]:
    bad = {p: v for p, v in ((config.get("deployment_source_by_project") or {}).items())
           if str(v).strip().lower() not in ("version", "statut")}
    if not bad:
        return []
    return [Finding(
        ATTENTION, "deployment_source_by_project",
        "Valeur inconnue pour " + ", ".join(f"{p} (« {v} »)" for p, v in bad.items()) + " : statuts utilisés.",
        "Valeurs possibles : « version » (date de sortie des Fix Versions publiées) ou « statut » (deployment_statuses).",
    )]


def _check_group_by(config: Dict[str, Any]) -> List[Finding]:
    value = config.get("anomaly_group_by")
    if value is None or str(value).strip().lower() in ("mesure", "résolution", "resolution"):
        return []
    return [Finding(ATTENTION, "anomaly_group_by", f"Valeur inconnue « {value} » : regroupement par fin de mesure.",
                    "Valeurs possibles : « mesure » ou « résolution ».")]


def _check_status_table(config: Dict[str, Any]) -> List[Finding]:
    from services.status_table import TABLE_KEY, table_warnings
    return [Finding(ATTENTION, TABLE_KEY, message, "Voir l'en-tête de la section STATUTS de workflow.yaml.")
            for message in table_warnings(config)]


def _check_home_signals(config: Dict[str, Any]) -> List[Finding]:
    from services.home_signals import DEFAULTS, SIGNAL_NAMES, unknown_settings
    bad = unknown_settings(config)
    if not bad:
        return []
    return [Finding(ATTENTION, "home_signals", "Réglage(s) inconnu(s), ignoré(s) : " + ", ".join(bad) + ".",
                    "Clés possibles : " + ", ".join(DEFAULTS) + ", desactives (" + ", ".join(SIGNAL_NAMES) + ").")]


STATIC_RULES = (
    _check_status_table,
    _check_home_signals,
    _check_deployment,
    _check_closing,
    _check_links,
    _check_project_scoped,
    _check_types,
    _check_board_columns,
    _check_active_after_phase_end,
    _check_default_measure,
    _check_hidden_pages,
    _check_home_cards,
    _check_holidays,
    _check_deployment_source,
    _check_group_by,
)

# Clés dont les statuts doivent correspondre à des statuts réels (faute de frappe = phase vide).
DATA_KEYS = PHASE_KEYS + (
    "deployment_statuses",
    "final_closing_statuses",
    "anomaly_ready_status",
    "anomaly_delivery_status",
    "board_columns",
)


def detected_statuses(tickets_df: Optional[pd.DataFrame]) -> Set[str]:
    """Statuts réellement rencontrés (après renommage par projet) : statut courant et transitions."""
    if tickets_df is None or tickets_df.empty:
        return set()
    found: Set[str] = set()
    if "Statut" in tickets_df.columns:
        found |= {str(s) for s in tickets_df["Statut"].dropna()}
    if "_transitions" in tickets_df.columns:
        for transitions in tickets_df["_transitions"]:
            for t in transitions or []:
                for k in ("from_status", "to_status"):
                    if t.get(k):
                        found.add(str(t[k]))
    return found


def _project_of(entry_key: str, config_key: str) -> Optional[str]:
    """Projet auquel une entrée est rattachée : « PROJET:Type », ou clé projet des réglages
    d'anomalies ({PROJET: [...]}). None pour une entrée valable pour tous les projets."""
    if ":" in entry_key:
        return entry_key.split(":", 1)[0]
    if config_key in ("anomaly_ready_status", "anomaly_delivery_status"):
        return entry_key
    return None


def _check_unseen(config: Dict[str, Any], seen: Set[str], projects: Set[str]) -> List[Finding]:
    """Statuts cités mais jamais rencontrés. Les entrées d'un projet NON chargé sont ignorées
    (sinon tous les statuts LIVE ressortent quand seul LIMU est chargé)."""
    seen_norm = _normset(seen)
    findings = []
    for key in DATA_KEYS:
        value = config.get(key) or []
        if isinstance(value, dict):
            statuses = [
                str(s)
                for entry, items in value.items()
                if not projects or _project_of(str(entry), key) in (None, *projects)
                for s in items or []
            ]
        else:
            statuses = [str(s) for s in value]
        missing = sorted({s for s in statuses if _norm(s) not in seen_norm})
        if missing:
            findings.append(Finding(
                INFO, key,
                f"Jamais rencontré(s) dans les tickets chargés : {', '.join(missing)}.",
                "Faute de frappe ? Sinon, statut d'un type non chargé ou libellé générique : rien à faire.",
            ))
    # Retours en développement (rollback_transitions) : une transition dont un statut n'est jamais rencontré
    # ne compte jamais (ex. « A approuver » si ce statut n'existe pas ou plus dans Jira).
    rollback_missing = sorted({
        str(rb.get(side)) for rb in (config.get("rollback_transitions") or []) if isinstance(rb, dict)
        for side in ("from", "to") if rb.get(side) and _norm(str(rb.get(side))) not in seen_norm
    })
    if rollback_missing:
        findings.append(Finding(
            INFO, "rollback_transitions",
            f"Jamais rencontré(s) dans les tickets chargés : {', '.join(rollback_missing)} — la ou les transitions "
            "de retour qui les citent ne comptent jamais.",
            "Statut renommé ou disparu de Jira : retirez la transition (ou corrigez le libellé).",
        ))
    return findings


def check_workflow_config(config: Dict[str, Any], tickets_df: Optional[pd.DataFrame] = None) -> List[Finding]:
    """Toutes les incohérences détectées, les plus graves d'abord."""
    findings: List[Finding] = list(chain.from_iterable(rule(config) for rule in STATIC_RULES))
    seen = detected_statuses(tickets_df)
    if seen:
        projects = set()
        if "Projet" in tickets_df.columns:
            projects = {str(p) for p in tickets_df["Projet"].dropna()}
        findings += _check_unseen(config, seen, projects)
    return sorted(findings, key=lambda f: LEVEL_ORDER[f.niveau])


def findings_table(findings: List[Finding]) -> pd.DataFrame:
    labels = {ERREUR: "🔴 Erreur", ATTENTION: "🟠 Attention", INFO: "ℹ️ Info"}
    return pd.DataFrame(
        [{"Niveau": labels[f.niveau], "Clé": f.cle, "Problème": f.probleme, "Correction proposée": f.correction}
         for f in findings],
        columns=["Niveau", "Clé", "Problème", "Correction proposée"],
    )
