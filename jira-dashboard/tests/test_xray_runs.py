"""Résultats d'exécution Xray (services/xray_runs.py) : dernier résultat par test, verdict par US, erreurs d'API."""

import pandas as pd
import pytest

from services.xray_runs import (FAILED, NOT_CONCLUDED, PASSED, XrayUnavailable, fetch_execution_tests, latest_statuses,
                                normalize_status, us_results)


class _Resp:
    def __init__(self, code, data=None):
        self.status_code, self._data = code, data

    def json(self):
        return self._data

    def raise_for_status(self):
        if self.status_code >= 400:
            raise RuntimeError(self.status_code)


class _Client:
    def __init__(self, code, data=None):
        self.config = type("C", (), {"url": "https://jira.example/"})()
        self.timeout, self.calls = 10, []
        self.session = type("S", (), {"get": lambda _s, url, timeout: (self.calls.append(url), _Resp(code, data))[1]})()


def test_fetch_uses_xray_server_endpoint_and_explains_errors():
    client = _Client(200, [{"key": "T-1", "status": "PASS"}])
    assert fetch_execution_tests(client, "EXE-1") == [{"key": "T-1", "status": "PASS"}]
    assert client.calls == ["https://jira.example/rest/raven/1.0/api/testexec/EXE-1/test"]
    with pytest.raises(XrayUnavailable, match="Cloud"):
        fetch_execution_tests(_Client(404), "EXE-1")
    with pytest.raises(XrayUnavailable, match="droits"):
        fetch_execution_tests(_Client(403), "EXE-1")


def test_latest_execution_wins_and_us_verdicts():
    assert [normalize_status(s) for s in ("PASS", "fail", "TODO", None)] == [PASSED, FAILED, NOT_CONCLUDED, NOT_CONCLUDED]
    runs = [("EXE-2", pd.Timestamp("2026-11-10"), [{"key": "T-1", "status": "PASS"}, {"key": "T-2", "status": "FAIL"}]),
            ("EXE-1", pd.Timestamp("2026-11-01"), [{"key": "T-1", "status": "FAIL"}, {"key": "T-3", "status": "PASS"}])]
    st = latest_statuses(runs).set_index("Test")
    assert st.loc["T-1", "Dernier résultat"] == PASSED and st.loc["T-1", "Test Execution"] == "EXE-2"   # plus récente
    links = pd.DataFrame({"Test": ["T-1", "T-3", "T-2", "T-4"], "Ticket testé": ["US-1", "US-1", "US-2", "US-3"]})
    r = us_results(links, st.reset_index()).set_index("Ticket")
    assert r.loc["US-1", "Résultat"] == "✅ Tests réussis" and r.loc["US-1", "Réussis"] == 2
    assert r.loc["US-2", "Résultat"] == "❌ Au moins un échec"
    assert r.loc["US-3", "Résultat"] == "⏳ Pas encore tous exécutés"                               # T-4 jamais exécuté
