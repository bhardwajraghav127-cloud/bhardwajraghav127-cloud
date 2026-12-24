"""Fetch only the fields needed for public charts. Never serialize raw responses."""

import json
import os
import sys
from collections import Counter
from datetime import UTC, date, datetime, time, timedelta
from http.client import HTTPSConnection

LOGIN = "bhardwajraghav127-cloud"
DAYS = 84
LIMIT = 100
QUERY = """
query Profile($login: String!, $from: DateTime!, $to: DateTime!) {
  user(login: $login) {
    login
    contributionsCollection(from: $from, to: $to) {
      commitContributionsByRepository(maxRepositories: 100) {
        repository { visibility isPrivate }
        contributions(first: 100) {
          pageInfo { hasNextPage }
          nodes { isRestricted occurredAt commitCount }
        }
      }
    }
    repositories(first: 100, ownerAffiliations: [OWNER], visibility: PUBLIC, isFork: false) {
      pageInfo { hasNextPage }
      nodes {
        visibility isPrivate isFork
        languages(first: 100) {
          pageInfo { hasNextPage }
          edges { size node { name } }
        }
      }
    }
  }
}
"""
# Only fixed display names can reach Markdown or SVG.
LANGUAGES = frozenset(
    (
        "JavaScript",
        "TypeScript",
        "HTML",
        "CSS",
        "SCSS",
        "Java",
        "Python",
        "Rust",
        "C",
        "C++",
        "C#",
        "Go",
        "Ruby",
        "Kotlin",
        "Swift",
        "Shell",
        "Dart",
        "Scala",
        "Jupyter Notebook",
        "Dockerfile",
        "R",
        "Vue",
        "Svelte",
        "PHP",
        "SQL",
        "Lua",
        "MDX",
        "Makefile",
        "HCL",
        "PowerShell",
        "PLpgSQL",
        "Objective-C",
        "Zig",
    )
)


def require(check):
    if not check:
        raise ValueError("Incomplete or invalid observation")


def number(value):
    require(type(value) is int and 0 <= value < 2**53)
    return value


def utc(value):
    parsed = datetime.fromisoformat(value)
    require(parsed.tzinfo is not None)
    return parsed.astimezone(UTC)


def iso(value):
    return value.astimezone(UTC).isoformat(timespec="seconds").replace("+00:00", "Z")


def complete(connection, key="nodes"):
    require(connection["pageInfo"]["hasNextPage"] is False)
    values = connection[key]
    require(type(values) is list and len(values) <= LIMIT)
    return values


def public(repo):
    return repo["visibility"] == "PUBLIC" and repo["isPrivate"] is False


def validate(data):
    require(set(data) == {"start", "observed", "counts", "bytes"})
    start = date.fromisoformat(data["start"])
    stamp = utc(data["observed"])
    require(iso(stamp) == data["observed"] and start.isoformat() == data["start"])
    require(start + timedelta(days=DAYS) == stamp.date())
    require(type(data["counts"]) is list and len(data["counts"]) == DAYS)
    require(type(data["bytes"]) is dict and set(data["bytes"]) <= LANGUAGES | {"Other"})
    for item in data["counts"] + list(data["bytes"].values()):
        number(item)
    return data


def aggregate(response, observed):
    require(not response.get("errors"))
    user = response["data"]["user"]
    require(user["login"].lower() == LOGIN)
    start = observed.date() - timedelta(days=DAYS)
    counts = [0] * DAYS
    totals = Counter()
    groups = user["contributionsCollection"]["commitContributionsByRepository"]
    require(type(groups) is list and len(groups) < LIMIT)
    for group in groups:
        if not public(group["repository"]):
            continue
        for node in complete(group["contributions"]):
            if node["isRestricted"] is not False:
                continue
            offset = (utc(node["occurredAt"]).date() - start).days
            require(0 <= offset < DAYS)
            counts[offset] += number(node["commitCount"])
    for repo in complete(user["repositories"]):
        if not public(repo) or repo["isFork"] is not False:
            continue
        for edge in complete(repo["languages"], "edges"):
            lang = edge["node"]["name"]
            require(isinstance(lang, str) and lang)
            totals[lang if lang in LANGUAGES else "Other"] += number(edge["size"])
    return validate(
        {
            "start": start.isoformat(),
            "observed": iso(observed),
            "counts": counts,
            "bytes": dict(totals),
        }
    )


def fetch():
    now = datetime.now(UTC)
    end = datetime.combine(now.date(), time.min, tzinfo=UTC)
    variables = dict(
        login=LOGIN,
        **{
            "from": iso(end - timedelta(days=DAYS)),
            "to": iso(end - timedelta(seconds=1)),
        },
    )
    connection = HTTPSConnection("api.github.com", timeout=25)
    try:
        connection.request(
            "POST",
            "/graphql",
            json.dumps({"query": QUERY, "variables": variables}),
            {
                "User-Agent": "midnight-profile",
                "Content-Type": "application/json",
                "Authorization": "Bearer " + os.environ["GITHUB_TOKEN"],
            },
        )
        response = connection.getresponse()
        require(response.status == 200)
        payload = response.read(4_000_001)
        require(len(payload) <= 4_000_000)
        observed = datetime.now(UTC)
        require(observed.date() == now.date())
        return aggregate(json.loads(payload), observed)
    finally:
        connection.close()


if __name__ == "__main__":
    try:
        print(json.dumps(fetch(), separators=(",", ":"), sort_keys=True))
    except Exception:  # noqa: BLE001 - never log remote responses or credentials
        sys.exit(
            "GitHub snapshot unavailable or incomplete. Keeping the previous assets."
        )
