"""Réponses Jira inattendues : messages lisibles (pas de HTML/CSS recopié), nouvel essai si surcharge."""

import pytest

from services.jira_client import JiraClient, JiraConfig
from services.jira_config import JiraAPIError

HTML = ("<!DOCTYPE html><html><head><title>Connexion - Jira SNCF</title><style>html:not([data-theme]) "
        "{--jira-custom-logo-content: url(/s/-boanet/1103/logo.png);}</style></head><body>Login</body></html>")


class Resp:
    def __init__(self, status, text="", headers=None, json_data=None):
        self.status_code, self.text, self.headers, self._json = status, text, headers or {}, json_data

    def json(self):
        if self._json is None:
            raise ValueError("pas de JSON")
        return self._json


class Session:
    def __init__(self, responses):
        self.responses, self.calls = list(responses), 0

    def get(self, *a, **k):
        self.calls += 1
        return self.responses.pop(0)

    post = get


def _client(responses):
    client = JiraClient(JiraConfig(url="https://jira.example", project="LIVE", token="x"))
    client.session = Session(responses)
    return client


def test_html_error_page_gives_a_readable_message():
    client = _client([Resp(401, HTML, {"Content-Type": "text/html;charset=UTF-8"})])
    with pytest.raises(JiraAPIError) as err:
        client._get_with_retries("https://jira.example/rest/api/2/search", {})
    msg = str(err.value)
    assert "401" in msg and "Connexion - Jira SNCF" in msg and "token" in msg
    assert "<style" not in msg and "jira-custom-logo" not in msg            # plus de CSS recopié


def test_login_page_with_status_200_is_detected():
    client = _client([Resp(200, HTML, {"Content-Type": "text/html"})])
    with pytest.raises(JiraAPIError, match="PAGE WEB"):
        client._get_with_retries("https://jira.example/rest/api/2/search", {})


def test_authentication_reason_header_is_reported():
    client = _client([Resp(403, "Forbidden", {"X-Authentication-Denied-Reason": "CAPTCHA_CHALLENGE"})])
    with pytest.raises(JiraAPIError) as err:
        client._get_with_retries("https://jira.example/rest/api/2/search", {})
    assert "CAPTCHA_CHALLENGE" in str(err.value) and "navigateur" in str(err.value)


def test_overload_is_retried_then_succeeds(monkeypatch):
    import services.jira_client as jc
    monkeypatch.setattr(jc.time, "sleep", lambda s: None)
    client = _client([Resp(429, "", {"Retry-After": "1"}), Resp(503, HTML, {"Content-Type": "text/html"}),
                      Resp(200, "{}", {"Content-Type": "application/json"}, {"issues": []})])
    assert client._get_with_retries("https://jira.example/rest/api/2/search", {}) == {"issues": []}
    assert client.session.calls == 3


def test_persistent_overload_advises_fewer_workers(monkeypatch):
    import services.jira_client as jc
    monkeypatch.setattr(jc.time, "sleep", lambda s: None)
    client = _client([Resp(503, HTML, {"Content-Type": "text/html"})] * 3)
    with pytest.raises(JiraAPIError, match="JIRA_MAX_WORKERS"):
        client._get_with_retries("https://jira.example/rest/api/2/search", {})


def test_json_error_keeps_a_short_plain_excerpt():
    client = _client([Resp(400, '{"errorMessages":["La valeur \'LIVEX\' n\'existe pas pour le champ \'project\'."]}')])
    with pytest.raises(JiraAPIError, match="LIVEX"):
        client._get_with_retries("https://jira.example/rest/api/2/search", {})
