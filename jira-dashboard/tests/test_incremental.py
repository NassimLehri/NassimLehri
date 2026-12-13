"""Chargement incrémental (services/incremental.py) avec un faux client Jira."""

import re
from datetime import datetime, timedelta, timezone

import pytest

from services import incremental as inc

T0 = datetime(2026, 11, 1, 8, 0, tzinfo=timezone.utc)
FIELDS = ["summary", "status"]


class FakeConfig:
    url = "https://jira.example"
    token = "secret"

    def __init__(self, jql="project=LIMU"):
        self.jql = jql

    def build_jql(self, order_by="created DESC"):
        return f"{self.jql} ORDER BY {order_by}"


class FakeJira:
    """Tickets du serveur : {clé: (version, jours depuis la dernière modification)}."""

    def __init__(self, tickets):
        self.config = FakeConfig()
        self.tickets = dict(tickets)
        self.calls = []
        self.last_fetch_timings = {"total_s": 0.1}

    def _issue(self, key):
        return {"key": key, "fields": {"summary": f"{key} v{self.tickets[key][0]}"}}

    def fetch_issues(self, max_results, fields, jql=None, **_):
        self.calls.append(("fetch", jql))
        keys = list(self.tickets)
        if jql and "updated >=" in jql:
            days = int(re.search(r"updated >= -(\d+)d", jql).group(1))
            keys = [k for k in keys if self.tickets[k][1] <= days]
        elif jql and jql.startswith("key in"):
            wanted = re.search(r"key in \((.*)\)", jql).group(1).split(", ")
            keys = [k for k in keys if k in wanted]
        return [self._issue(k) for k in keys][:max_results]

    def search_by_jql(self, jql, fields, max_results):
        self.calls.append(("scope", jql))
        return [{"key": k} for k in list(self.tickets)[:max_results]]


@pytest.fixture
def path(tmp_path):
    return tmp_path / inc.SNAPSHOT_NAME


def _summaries(issues):
    return [i["fields"]["summary"] for i in issues]


def test_first_load_is_full_then_incremental(path):
    jira = FakeJira({"L-1": (1, 30), "L-2": (1, 30), "L-3": (1, 30)})
    issues, info = inc.refresh_issues(jira, FIELDS, 100, now=T0, path=path)
    assert info["mode"] == "complet" and info["raison"] == "aucun chargement précédent"
    assert len(issues) == 3 and path.exists()

    # Le lendemain : L-2 modifié, L-3 supprimé, L-4 créé.
    jira.tickets.update({"L-2": (2, 0), "L-4": (1, 0)})
    del jira.tickets["L-3"]
    jira.calls.clear()
    issues, info = inc.refresh_issues(jira, FIELDS, 100, now=T0 + timedelta(days=1), path=path)
    assert info["mode"] == "incrémental"
    assert _summaries(issues) == ["L-1 v1", "L-2 v2", "L-4 v1"]
    assert (info["mis_a_jour"], info["nouveaux"], info["retires"]) == (1, 1, 1)
    assert info["fenetre_jours"] == 2
    assert jira.calls[0] == ("fetch", "(project=LIMU) AND updated >= -2d ORDER BY created DESC")
    assert ("fetch", None) not in jira.calls          # pas de rechargement complet


def test_scope_ticket_missing_from_update_is_fetched_by_key(path):
    jira = FakeJira({"L-1": (1, 30)})
    inc.refresh_issues(jira, FIELDS, 100, now=T0, path=path)
    jira.tickets["L-9"] = (1, 30)                        # entré dans le périmètre sans « updated » récent
    issues, info = inc.refresh_issues(jira, FIELDS, 100, now=T0 + timedelta(hours=2), path=path)
    assert info["mode"] == "incrémental" and _summaries(issues) == ["L-1 v1", "L-9 v1"]
    assert ("fetch", "key in (L-9)") in jira.calls


@pytest.mark.parametrize("change, reason", [
    (lambda j: setattr(j.config, "jql", "project=LIVE"), "connexion, requête"),
    (lambda j: None, "plus de 7 jours"),
])
def test_full_reload_when_scope_changes_or_too_old(path, change, reason):
    jira = FakeJira({"L-1": (1, 30)})
    inc.refresh_issues(jira, FIELDS, 100, now=T0, path=path)
    change(jira)
    later = T0 + (timedelta(days=8) if reason.startswith("plus") else timedelta(hours=1))
    _, info = inc.refresh_issues(jira, FIELDS, 100, now=later, path=path)
    assert info["mode"] == "complet" and reason in info["raison"]


def test_other_fields_or_limit_force_full_reload(path):
    jira = FakeJira({"L-1": (1, 30)})
    inc.refresh_issues(jira, FIELDS, 100, now=T0, path=path)
    assert inc.refresh_issues(jira, FIELDS + ["priority"], 100, now=T0, path=path)[1]["mode"] == "complet"
    assert inc.refresh_issues(jira, FIELDS + ["priority"], 50, now=T0, path=path)[1]["mode"] == "complet"
    assert inc.refresh_issues(jira, FIELDS + ["priority"], 50, now=T0, path=path)[1]["mode"] == "incrémental"


def test_too_many_updates_falls_back_to_full(path):
    jira = FakeJira({f"L-{n}": (1, 30) for n in range(5)})
    inc.refresh_issues(jira, FIELDS, 5, now=T0, path=path)
    jira.tickets = {k: (2, 0) for k in jira.tickets}
    _, info = inc.refresh_issues(jira, FIELDS, 5, now=T0 + timedelta(hours=1), path=path)
    assert info["mode"] == "complet" and "trop de tickets" in info["raison"]


def test_forced_full_and_corrupt_file(path):
    jira = FakeJira({"L-1": (1, 30)})
    inc.refresh_issues(jira, FIELDS, 100, now=T0, path=path)
    assert inc.refresh_issues(jira, FIELDS, 100, mode="full", now=T0, path=path)[1]["mode"] == "complet"
    path.write_bytes(b"pas du gzip")
    _, info = inc.refresh_issues(jira, FIELDS, 100, now=T0, path=path)
    assert info["mode"] == "complet" and info["raison"] == "aucun chargement précédent"


def test_full_reload_date_is_kept_across_incremental_updates(path):
    jira = FakeJira({"L-1": (1, 30)})
    inc.refresh_issues(jira, FIELDS, 100, now=T0, path=path)
    _, info = inc.refresh_issues(jira, FIELDS, 100, now=T0 + timedelta(days=3), path=path)
    assert info["mode"] == "incrémental" and info["dernier_complet"] == T0.isoformat()


def test_helpers():
    assert inc.strip_order_by("project = A AND x = 1 order by created DESC") == "project = A AND x = 1"
    assert inc.strip_order_by("filter = 123") == "filter = 123"
    assert inc.updated_since_days(T0, T0 + timedelta(minutes=5)) == 2
    assert inc.updated_since_days(T0, T0 + timedelta(days=2, hours=1)) == 4
    sig = inc.scope_signature(FakeConfig(), FIELDS, 100)
    assert sig == inc.scope_signature(FakeConfig(), list(reversed(FIELDS)), 100)
    assert "secret" not in sig


def test_saved_issues_only_for_same_scope(path):
    jira = FakeJira({"L-1": (1, 30), "L-2": (1, 30)})
    assert inc.saved_issues(jira.config, FIELDS, 100, path=path) is None
    inc.refresh_issues(jira, FIELDS, 100, now=T0, path=path)
    issues, info = inc.saved_issues(jira.config, FIELDS, 100, path=path)
    assert len(issues) == 2 and info["loaded_at"] == T0.isoformat()
    assert inc.saved_issues(jira.config, FIELDS, 50, path=path) is None


def test_zero_tickets_never_saves_nor_wipes_the_last_load(path):
    jira = FakeJira({})
    with pytest.raises(inc.NoTicketsError, match="project=LIMU"):
        inc.refresh_issues(jira, FIELDS, 100, now=T0, path=path)
    assert not path.exists()
    jira.tickets = {"L-1": (1, 30)}
    inc.refresh_issues(jira, FIELDS, 100, now=T0, path=path)
    jira.tickets = {}                                       # Jira renvoie soudain 0 ticket (droits, panne...)
    with pytest.raises(inc.NoTicketsError):
        inc.refresh_issues(jira, FIELDS, 100, now=T0 + timedelta(hours=1), path=path)
    assert len(inc.load_snapshot(path)["issues"]) == 1     # le dernier chargement est intact
