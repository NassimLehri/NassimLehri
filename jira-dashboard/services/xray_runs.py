"""
services/xray_runs.py
=====================
Résultats d'EXÉCUTION Xray (Jira Server / Data Center) : pour chaque test, le statut de sa dernière
exécution (PASS, FAIL, TODO...), puis pour chaque US / Task couverte, si ses tests ont réussi.

Source : l'API REST de Xray Server / DC, « tests d'une Test Execution » :
    GET {JIRA_URL}/rest/raven/1.0/api/testexec/{clé de la Test Execution}/test
qui renvoie [{"key": "TEST-1", "status": "PASS", ...}, ...]. Les Test Executions interrogées sont celles
CHARGÉES dans l'application (types issue_types.test_execution), les plus récentes d'abord ; le statut
retenu pour un test est celui de la Test Execution la plus récente qui le contient.

Appels faits À LA DEMANDE (bouton de la page), un par Test Execution : Xray Cloud (API différente) et un
Xray absent ou inaccessible sont signalés clairement, sans bloquer le reste de la page.
"""

from __future__ import annotations

from typing import Any, Dict, Iterable, List, Optional, Tuple

import pandas as pd

PASSED, FAILED, NOT_CONCLUDED = "Réussi", "Échec", "Non conclu"
_STATUS_MAP = {"PASS": PASSED, "PASSED": PASSED, "OK": PASSED,
               "FAIL": FAILED, "FAILED": FAILED, "KO": FAILED, "ABORTED": FAILED}


class XrayUnavailable(Exception):
    """API Xray Server / DC non disponible (Xray Cloud, Xray absent, droits insuffisants)."""


def normalize_status(status: Any) -> str:
    return _STATUS_MAP.get(str(status or "").strip().upper(), NOT_CONCLUDED)


def fetch_execution_tests(client, exec_key: str) -> List[Dict[str, Any]]:
    """Tests d'une Test Execution avec leur statut. `client` : JiraClient (session et URL authentifiées)."""
    url = f"{client.config.url.rstrip('/')}/rest/raven/1.0/api/testexec/{exec_key}/test"
    response = client.session.get(url, timeout=client.timeout)
    if response.status_code in (404, 405):
        raise XrayUnavailable(
            f"API Xray Server / Data Center introuvable ({response.status_code} sur /rest/raven/1.0) : Xray n'est pas "
            "installé, ou c'est Xray Cloud (API différente, non prise en charge)."
        )
    if response.status_code in (401, 403):
        raise XrayUnavailable(f"Accès refusé à l'API Xray ({response.status_code}) : droits du token à vérifier.")
    response.raise_for_status()
    data = response.json()
    return data if isinstance(data, list) else []


def latest_statuses(executions: Iterable[Tuple[str, pd.Timestamp, List[Dict[str, Any]]]]) -> pd.DataFrame:
    """Statut de chaque test d'après la Test Execution la PLUS RÉCENTE qui le contient.
    `executions` : (clé de la Test Execution, date, tests renvoyés par Xray)."""
    latest: Dict[str, Dict[str, Any]] = {}
    for exec_key, when, tests in sorted(executions, key=lambda e: (pd.Timestamp(e[1]) if pd.notna(e[1]) else pd.Timestamp.min)):
        for test in tests or []:
            key = test.get("key")
            if key:
                latest[key] = {"Test": key, "Dernier résultat": normalize_status(test.get("status")),
                               "Statut Xray": test.get("status"), "Test Execution": exec_key,
                               "Date de l'exécution": when}
    return pd.DataFrame(list(latest.values()),
                        columns=["Test", "Dernier résultat", "Statut Xray", "Test Execution", "Date de l'exécution"])


US_STATUS_COLUMNS = ["Ticket", "Tests liés", "Réussis", "En échec", "Non exécutés / non conclus", "Résultat"]


def us_results(test_links: pd.DataFrame, statuses: pd.DataFrame, us_keys: Optional[Iterable[str]] = None) -> pd.DataFrame:
    """Pour chaque US / Task couverte : nombre de tests réussis, en échec, non exécutés, et un résultat
    global : « ✅ Tests réussis » (tous réussis), « ❌ Au moins un échec », « ⏳ Pas encore tous exécutés »."""
    if test_links.empty:
        return pd.DataFrame(columns=US_STATUS_COLUMNS)
    status_of = dict(zip(statuses["Test"], statuses["Dernier résultat"])) if not statuses.empty else {}
    links = test_links if us_keys is None else test_links[test_links["Ticket testé"].isin(set(us_keys))]
    rows = []
    for us, group in links.groupby("Ticket testé"):
        results = [status_of.get(t, NOT_CONCLUDED) for t in sorted(set(group["Test"]))]
        passed, failed = results.count(PASSED), results.count(FAILED)
        other = len(results) - passed - failed
        verdict = "❌ Au moins un échec" if failed else ("✅ Tests réussis" if other == 0 else "⏳ Pas encore tous exécutés")
        rows.append([us, len(results), passed, failed, other, verdict])
    return pd.DataFrame(rows, columns=US_STATUS_COLUMNS)
