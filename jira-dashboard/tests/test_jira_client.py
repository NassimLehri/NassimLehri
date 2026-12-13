"""JiraClient après découpage (configuration, chemin Cloud, détection) : sans réseau."""

from services.jira_client import JiraAPIError, JiraClient, JiraConfig, JiraConfigError, get_app_name

ISSUES = [
    {"key": "A-1", "fields": {"issuetype": {"name": "Story"}, "status": {"name": "Approuvé"}},
     "changelog": {"histories": [{"items": [{"field": "status", "fromString": "Open", "toString": "En test"}]}]}},
    {"key": "A-2", "fields": {"issuetype": {"name": "Anomalie"}, "status": {"name": "Open"}}},
]


def _client(email=None):
    return JiraClient(JiraConfig(url="https://jira.example", project="A", token="x", email=email, page_size=2))


def test_reexports_and_mixins():
    assert issubclass(JiraAPIError, RuntimeError) and issubclass(JiraConfigError, RuntimeError)
    assert get_app_name()
    client = _client()
    for name in ("fetch_issues", "search_by_jql", "_fetch_issues_cloud", "_fetch_changelogs_bulk",
                 "list_detected_statuses", "list_candidate_sprint_fields", "search_fields_by_name"):
        assert callable(getattr(client, name)), name


def test_detection_helpers():
    client = _client()
    assert client.list_detected_issue_types(ISSUES) == ["Anomalie", "Story"]
    assert client.list_detected_statuses(ISSUES) == ["Approuvé", "En test", "Open"]


def test_cloud_search_paginates(monkeypatch):
    client = _client(email="someone@example.com")
    pages = iter([
        {"issues": [{"key": "A-1"}, {"key": "A-2"}], "nextPageToken": "p2", "isLast": False},
        {"issues": [{"key": "A-3"}], "isLast": True},
    ])
    bodies = []
    monkeypatch.setattr(client, "_post_with_retries", lambda url, body: bodies.append(body) or next(pages))
    out = client.search_by_jql("project = A", ["summary"], max_results=10)
    assert [i["key"] for i in out] == ["A-1", "A-2", "A-3"]
    assert bodies[1]["nextPageToken"] == "p2" and bodies[0]["maxResults"] == 2


def test_changelog_merge_by_id_or_key():
    client = _client(email="someone@example.com")
    issue = {"id": "10", "key": "A-1", "changelog": {"histories": []}}
    client._merge_changelog_entries(
        [{"issueId": "10", "changeHistories": [{"id": 1}]}, {"issueKey": "A-1", "histories": [{"id": 2}]},
         {"issueKey": "INCONNU", "histories": [{"id": 3}]}],
        {"10": issue}, {"A-1": issue},
    )
    assert issue["changelog"]["histories"] == [{"id": 1}, {"id": 2}]


def test_most_recent_tickets_are_kept_then_sorted_chronologically(monkeypatch):
    client = _client()
    assert client.config.build_jql() == "project=A ORDER BY created DESC"   # les plus récents d'abord
    received = [
        {"key": "A-3", "fields": {"created": "2026-03-01T10:00:00.000+0100"}},
        {"key": "A-2", "fields": {"created": "2026-02-01T10:00:00.000+0100"}},
        {"key": "A-X", "fields": {}},
        {"key": "A-1", "fields": {"created": "2026-01-01T10:00:00.000+0100"}},
    ]
    monkeypatch.setattr(client, "_fetch_issues_legacy", lambda *a, **k: received)
    out = client.fetch_issues(max_results=10)
    assert [i["key"] for i in out] == ["A-1", "A-2", "A-3", "A-X"]          # ordre chronologique, sans date à la fin


def test_jql_override_is_used_as_is():
    config = JiraConfig(url="https://jira.example", project="A", token="x", jql_override="filter = 12 ORDER BY rank")
    assert config.build_jql() == "filter = 12 ORDER BY rank"


def test_detected_statuses_tolerate_missing_status():
    from services.jira_client import JiraClient
    issues = [{"fields": {"status": None}}, {"fields": None}, {},
              {"fields": {"status": {"name": "En test"}},
               "changelog": {"histories": [{"items": [{"field": "status", "fromString": "Open", "toString": None}]}]}}]
    assert JiraClient.list_detected_statuses(issues) == ["En test", "Open"]
