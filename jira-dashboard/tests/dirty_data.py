"""Générateur de tickets Jira « sales » (cas limites réalistes) pour tests/test_dirty_data.py."""
import random
import pandas as pd

STATUSES = ["Open", "Go pour Dev", "En cours de dev", "Livré", "En test", "Approuvé", "Fermé", "In Progress",
            "In Review", "Done", "Correction", "Test", "Livraison", "Réalisé", "Vérifié", "Annulé",
            "Statut Inconnu", "", None, "EN COURS DE DEV", "en test"]
TYPES = ["Story", "Anomalie", "Bug", "Task", "Sub-task", "Epic", "Test", "Exigence", "Inconnu", None]
PROJ = ["LIMU", "LIVE", "AUTRE"]


def jdate(ts, fmt):
    if fmt == 0: return ts.strftime("%Y-%m-%dT%H:%M:%S.000+0000")
    if fmt == 1: return ts.strftime("%Y-%m-%dT%H:%M:%S.000+0200")
    if fmt == 2: return ts.strftime("%Y-%m-%dT%H:%M:%SZ")
    if fmt == 3: return ts.strftime("%Y-%m-%d")             # date seule
    if fmt == 4: return "pas une date"
    return None


def sprint_value(r, i):
    s = {"id": i % 5, "name": f"Sprint {i % 5}", "state": r.choice(["closed", "active", "future", None]),
         "startDate": "2026-0%d-01T08:00:00.000Z" % (1 + i % 8), "endDate": "2026-0%d-14T17:00:00.000Z" % (1 + i % 8)}
    legacy = ("com.atlassian.greenhopper.service.sprint.Sprint@1[id=%d,rapidViewId=1,state=CLOSED,name=Sprint, avec virgule %d,"
              "startDate=2026-02-01T08:00:00.000Z,endDate=2026-02-14T17:00:00.000Z,completeDate=<null>,sequence=1,goal=a, b]" % (i, i))
    return r.choice([None, [], [s], [s, dict(s, id=9, name="Sprint 9")], [legacy], "texte bizarre", [None], [{}]])


def make(n=400, seed=0):
    r = random.Random(seed)
    issues = []
    for i in range(n):
        proj = r.choice(PROJ)
        created = pd.Timestamp("2026-01-01") + pd.Timedelta(hours=r.randint(0, 24 * 300))
        hist = []
        t = created
        for _ in range(r.choice([0, 0, 1, 3, 8, 40])):
            t = t + pd.Timedelta(minutes=r.choice([-600, 0, 1, 30, 600, 3000, 20000]))   # parfois avant la création
            item = {"field": "status", "fromString": r.choice(STATUSES), "toString": r.choice(STATUSES)}
            if r.random() < 0.15:
                item = {"field": "priority", "fromString": "Low", "toString": r.choice(["High", "Highest", None])}
            if r.random() < 0.1:
                item = {"field": "Sprint", "fieldId": "customfield_10004", "from": None, "fromString": None,
                        "to": "1, 2", "toString": "Sprint 1, Sprint 2"}
            hist.append({"created": jdate(t, r.choice([0, 0, 0, 1, 2, 4, 5])), "items": [item]})
        if r.random() < 0.1:
            hist.append({"created": None, "items": None})
        fields = {
            "issuetype": r.choice([{"name": r.choice(TYPES)}, None, {}, {"name": "Sub-task", "subtask": True}]),
            "status": r.choice([{"name": r.choice(STATUSES)}, None, {}]),
            "created": jdate(created, r.choice([0, 0, 1, 2, 3, 4, 5])),
            "resolutiondate": r.choice([None, jdate(created + pd.Timedelta(days=5), 0), "", "n/a"]),
            "summary": r.choice(["Résumé", None, "", "x" * 500, "accents éàç ; virgule, \"guillemets\""]),
            "priority": r.choice([{"name": r.choice(["High", "Highest", "Low", "Medium", "Bloquant"])}, None]),
            "assignee": r.choice([None, {"displayName": "Alice"}, {"name": "bob"}, {}]),
            "components": r.choice([None, [], [{"name": "Front"}, {"name": "Back"}]]),
            "fixVersions": r.choice([None, [], [{"name": "v1.0"}], [{"name": "v2,0"}]]),
            "versions": r.choice([None, [{"name": "v1.0"}]]),
            "issuelinks": r.choice([None, [], [{"type": {"inward": "is defect of", "outward": "has defect"},
                                                "outwardIssue": {"key": f"LIMU-{r.randint(0, n)}"}}],
                                    [{"type": {}, "inwardIssue": {}}]]),
            "subtasks": r.choice([None, [], [{"key": f"{proj}-{r.randint(0, n * 2)}"}]]),
            "parent": r.choice([None, {"key": f"{proj}-{r.randint(0, n)}", "fields": {"issuetype": {"name": "Epic"}}}]),
            "customfield_10004": sprint_value(r, i),
            "customfield_10006": r.choice([None, 3, 5.5, "8", "", -1, 0]),
            "customfield_10403": r.choice([None, {"value": "Production"}, [{"value": "Recette"}, {"value": "Production"}],
                                           {"value": "Production", "child": {"value": "Recette"}}, "texte libre", []]),
            "customfield_10404": r.choice([None, {"value": "Majeure"}, {"value": "Bloquante"}]),
            "customfield_20903": r.choice([None, {"value": "Tchoupi"}, {"value": "MATCHOUPITCHOU"}, [{"value": "Mercure"}]]),
            "customfield_10000": r.choice([None, f"{proj}-1", ""]),
            "customfield_11205": r.choice([None, [{"name": "v1.0"}], {"value": "v2.0"}, "v3.0"]),
        }
        if r.random() < 0.05:
            fields.pop("status")
        key = f"{proj}-{i}" if r.random() > 0.02 else f"{proj}-0"          # doublons de clé
        issues.append({"key": key, "id": str(10000 + i), "fields": fields, "changelog": r.choice([{"histories": hist}, {}, None])})
    return issues
