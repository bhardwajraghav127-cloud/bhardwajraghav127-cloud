"""Fetch only the fields needed for public charts. Never serialize raw responses."""

import json
import os
import re
import sys
from collections import Counter
from datetime import UTC, date, datetime, time, timedelta
from html.parser import HTMLParser
from http.client import HTTPSConnection, HTTPException
from socket import gaierror
from xml.etree import ElementTree as ET

LOGIN = "bhardwajraghav127-cloud"
DAYS = 365
LIMIT = 100
CATEGORIES = {
    "commits": "totalCommitContributions",
    "pull requests": "totalPullRequestContributions",
    "issues": "totalIssueContributions",
    "reviews": "totalPullRequestReviewContributions",
    "repositories": "totalRepositoryContributions",
}
LEVELS = ("NONE", "FIRST_QUARTILE", "SECOND_QUARTILE", "THIRD_QUARTILE", "FOURTH_QUARTILE")
QUERY = """
query Profile($login: String!, $from: DateTime!, $to: DateTime!, $after: String) {
  user(login: $login) {
    login
    followers { totalCount }
    contributionsCollection(from: $from, to: $to) {
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount contributionLevel } }
      }
      restrictedContributionsCount
      totalCommitContributions
      totalPullRequestContributions
      totalIssueContributions
      totalPullRequestReviewContributions
      totalRepositoryContributions
    }
    repositories(first: 100, after: $after, ownerAffiliations: [OWNER], visibility: PUBLIC) {
      totalCount
      pageInfo { hasNextPage endCursor }
      nodes {
        visibility isPrivate isFork stargazerCount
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


class CollectionError(ValueError):
    """A safe diagnostic that contains no untrusted response text."""


def require(check, reason="Incomplete or invalid observation"):
    if not check:
        raise CollectionError(reason)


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
    require(
        connection["pageInfo"]["hasNextPage"] is False,
        "GitHub returned additional repository or language pages. Cannot publish a partial language breakdown.",
    )
    values = connection[key]
    require(type(values) is list)
    return values


def public(repo):
    return repo["visibility"] == "PUBLIC" and repo["isPrivate"] is False


def window(start):
    return [start + timedelta(days=offset) for offset in range(DAYS)]


def validate(data):
    require(set(data) == {"start", "observed", "counts", "levels", "total", "categories", "restricted", "bytes", "followers", "public_repositories", "stars", "profile_views"})
    start = date.fromisoformat(data["start"])
    stamp = utc(data["observed"])
    require(iso(stamp) == data["observed"] and start.isoformat() == data["start"])
    require(start + timedelta(days=DAYS) == stamp.date())
    counts, levels = data["counts"], data["levels"]
    require(type(counts) is list and type(levels) is list and len(counts) == len(levels) == DAYS)
    for count, level in zip(counts, levels, strict=True):
        number(count)
        require(number(level) < len(LEVELS) and bool(count) == bool(level))
    require(sum(counts) == number(data["total"]))
    require(type(data["bytes"]) is dict and set(data["bytes"]) <= LANGUAGES | {"Other"})
    require(type(data["categories"]) is dict and set(data["categories"]) == CATEGORIES.keys())
    for size in data["bytes"].values():
        number(size)
    for key in ("followers", "public_repositories", "stars"):
        if data[key] is not None:
            number(data[key])
    if data["profile_views"] is not None:
        number(data["profile_views"])
    categories = sum(number(n) for n in data["categories"].values() if n is not None)
    restricted = 0 if data["restricted"] is None else number(data["restricted"])
    require(categories + restricted <= data["total"])
    return data


def aggregate(response, observed, public_counts):
    check_graphql_errors(response)
    user = response["data"]["user"]
    require(user is not None and user["login"].lower() == LOGIN,
            "GitHub GraphQL did not return the expected profile for this credential.")
    start = observed.date() - timedelta(days=DAYS)
    collection = user["contributionsCollection"]
    calendar = collection["contributionCalendar"]
    days = {}
    for week in calendar["weeks"]:
        for entry in week["contributionDays"]:
            day = date.fromisoformat(entry["date"])
            require(day.isoformat() == entry["date"] and day not in days,
                    "GitHub GraphQL returned a duplicate or invalid calendar date.")
            days[day] = (number(entry["contributionCount"]), LEVELS.index(entry["contributionLevel"]))
    expected = window(start)
    expected_set = set(expected)
    require(expected_set <= days.keys(), coverage("GitHub GraphQL", expected, days))
    padding = days.keys() - expected_set
    require(
        all(days[day] == (0, 0) and min(abs((day - expected[0]).days),
                                       abs((day - expected[-1]).days)) <= 6 for day in padding),
        "GitHub GraphQL returned unexpected activity or excess padding outside the requested UTC window.",
    )
    require(public_counts.keys() == expected_set, coverage("Public GitHub calendar", expected, public_counts))
    counts, levels = map(list, zip(*(days[day] for day in expected), strict=True))
    total = number(calendar["totalContributions"])
    require(sum(counts) == total,
            "GitHub GraphQL's calendar total does not equal the daily sum for the requested UTC window.")
    compare_calendars(counts, [public_counts[day] for day in expected])
    restricted = number(collection["restrictedContributionsCount"])
    require(restricted <= total,
            "GitHub GraphQL's restricted contribution aggregate exceeds the reconciled calendar total.")
    categories = {key: number(collection[field]) for key, field in CATEGORIES.items()}
    # Some viewers can see more category detail than the public calendar exposes.
    # When the categories overlap or exceed the calendar, the calendar still stands.
    if sum(categories.values()) + restricted > total:
        categories = dict.fromkeys(CATEGORIES)
    totals = Counter()
    stars = 0
    repositories = user["repositories"]
    require(len(repositories["nodes"]) == number(repositories["totalCount"]),
            "GitHub public repository pages were incomplete. No profile metrics can be published.")
    for repo in complete(user["repositories"]):
        if not public(repo):
            continue
        if repo["isFork"] is False:
            stars += number(repo["stargazerCount"])
        if repo["isFork"] is not False:
            continue
        for edge in complete(repo["languages"], "edges"):
            lang = edge["node"]["name"]
            require(isinstance(lang, str) and lang)
            totals[lang if lang in LANGUAGES else "Other"] += number(edge["size"])
    return validate({
        "start": start.isoformat(), "observed": iso(observed), "counts": counts,
        "levels": levels, "total": total, "categories": categories,
        "restricted": restricted or None, "bytes": dict(totals),
        "followers": number(user["followers"]["totalCount"]),
        "public_repositories": number(repositories["totalCount"]), "stars": stars,
        "profile_views": None,
    })


def coverage(source, expected, days):
    missing = sorted(set(expected) - days.keys())
    return (
        f"{source} supplied {len(set(expected) & days.keys())}/{DAYS} required dates "
        f"for {expected[0]} through {expected[-1]} UTC."
        + (" Missing dates: " + ", ".join(map(str, missing)) + "." if missing else "")
    )


def compare_calendars(authenticated, public_counts):
    directions = {
        auth > visible for auth, visible in zip(authenticated, public_counts, strict=True)
        if auth != visible
    }
    if directions == {True}:
        raise CollectionError(
            "Calendar mismatch: the authenticated view exceeds the public view. "
            "Check whether your GitHub profile shares anonymous private contribution counts. "
            "GitHub indexing timing can also cause a mismatch."
        )
    if directions:
        raise CollectionError(
            "Calendar mismatch: the public view has counts absent from the authenticated view on some dates. "
            "Check credential visibility and GitHub calendar indexing."
        )


def check_graphql_errors(result):
    errors = result.get("errors")
    if not errors:
        return
    # Classify known errors without printing GitHub's messages, paths, or response.
    for error in errors:
        kind = error.get("type") or (error.get("extensions") or {}).get("code")
        message = error.get("message", "").lower()
        if kind in ("FORBIDDEN", "INSUFFICIENT_SCOPES") or any(
            marker in message for marker in ("not accessible by integration", "required scopes", "insufficient scope")
        ):
            raise CollectionError("GitHub GraphQL denied access. Check the existing credential's GraphQL permissions and any organization SSO requirements.")
        if kind == "UNAUTHENTICATED" or "bad credentials" in message:
            raise CollectionError("GitHub GraphQL rejected the existing credential.")
        if kind == "RATE_LIMITED" or "rate limit" in message:
            raise CollectionError("GitHub GraphQL is rate-limited.")
        if "must not exceed 1 year" in message:
            raise CollectionError("GitHub GraphQL rejected the requested calendar date range.")
    raise CollectionError("GitHub GraphQL returned an error or partial data. No incomplete response can be used.")


class PublicCalendar(HTMLParser):
    """Read GitHub's anonymous profile calendar cells and their associated tooltips."""

    def __init__(self):
        super().__init__()
        self.cells = {}
        self.tips = {}
        self.tip = None

    def handle_starttag(self, tag, attributes):
        attrs = dict(attributes)
        # Weekly grids can contain padding cells with the same class but no date.
        if tag == "td" and attrs.get("data-date") and "ContributionCalendar-day" in attrs.get("class", "").split():
            day = date.fromisoformat(attrs["data-date"])
            require(day not in self.cells, "Public GitHub calendar returned duplicate date cells.")
            self.cells[day] = (attrs.get("data-count"), attrs.get("id"))
        if tag == "tool-tip" and attrs.get("for"):
            self.tip = attrs["for"]
            self.tips[self.tip] = ""

    def handle_data(self, data):
        if self.tip is not None:
            self.tips[self.tip] += data

    def handle_endtag(self, tag):
        if tag == "tool-tip":
            self.tip = None

    def counts(self, start, last=None):
        expected = window(start) if last is None else [
            start + timedelta(days=i) for i in range((last - start).days + 1)
        ]
        require(set(expected) <= self.cells.keys(), coverage("Public GitHub calendar", expected, self.cells))
        return self.available_counts(expected)

    def available_counts(self, expected):
        """Read only dates actually present, without filling missing dates."""
        counts = {}
        for day in expected:
            if day not in self.cells:
                continue
            count, cell = self.cells[day]
            if count is None:
                match = re.match(r"\s*(No|\d{1,3}(?:,\d{3})+|\d+)\s+contributions?\b",
                                 self.tips.get(cell, ""), re.IGNORECASE | re.ASCII)
                require(match is not None, f"Public GitHub calendar has no readable exact count for {day} UTC.")
                shown = match[1]
                count = "0" if shown.lower() == "no" else shown.replace(",", "")
            counts[day] = number(int(count))
        return counts


def read_response(source, host, method, path, headers, body=None):
    connection = HTTPSConnection(host, timeout=25)
    try:
        connection.request(method, path, body, headers)
        response = connection.getresponse()
        status = response.status
        if status != 200:
            detail = {
                401: " Authentication was rejected.",
                403: " Access was denied.",
                429: " The endpoint is rate-limited.",
            }.get(status, "")
            if response.getheader("X-RateLimit-Remaining") == "0":
                detail = " The endpoint is rate-limited."
            elif status == 403 and host == "api.github.com":
                sso = response.getheader("X-GitHub-SSO")
                detail += (" Organization SSO authorization is required." if sso and sso.startswith("required")
                           else " Check the existing credential's API permissions.")
            raise CollectionError(f"{source} returned HTTP {status}.{detail}")
        payload = response.read(4_000_001)
        require(len(payload) <= 4_000_000, f"{source} exceeded the response size limit.")
        return payload
    except gaierror:
        raise CollectionError(f"{source} could not resolve its GitHub hostname (DNS).") from None
    except TimeoutError:
        raise CollectionError(f"{source} timed out.") from None
    except (OSError, HTTPException):
        raise CollectionError(f"{source} connection failed.") from None
    finally:
        connection.close()


def request_public_calendar(start, last):
    response = read_response(
        "Public GitHub calendar", "github.com", "GET",
        f"/users/{LOGIN}/contributions?from={start}&to={last}",
        {"User-Agent": "profile-activity-check", "Accept": "text/html", "Accept-Language": "en-US"},
    )
    try:
        calendar = PublicCalendar()
        calendar.feed(response.decode("utf-8"))
        calendar.close()
        return calendar
    except CollectionError:
        raise
    except (KeyError, TypeError, ValueError):
        raise CollectionError("Public GitHub calendar returned unrecognized date or count markup.") from None


def parse_profile_views(badge):
    """Accept one integer rendered by the external page-hit counter, never its markup."""
    try:
        root = ET.fromstring(badge)
        require(root.tag.rsplit("}", 1)[-1] == "svg")
        values = {int(node.text.strip().replace(",", "")) for node in root.iter()
                  if node.text and re.fullmatch(r"(?:[0-9]{1,3}(?:,[0-9]{3})+|[0-9]+)", node.text.strip(), re.ASCII)}
        require(len(values) == 1)
        return number(values.pop())
    except (ET.ParseError, TypeError, ValueError):
        raise CollectionError("The approximate profile view counter returned an unreadable SVG value.") from None


def fetch_public(start, last):
    expected = window(start)
    require(expected[-1] == last, "Public calendar request must span exactly 365 complete UTC dates.")
    counts = request_public_calendar(start, last).available_counts(expected)
    missing = set(expected) - counts.keys()
    if missing:
        print(coverage("Public GitHub calendar", expected, counts), file=sys.stderr)
    # GitHub's HTML fragment can clamp cross-year requests to a calendar year.
    # Retrieve each missing year's explicit range, then validate every overlap.
    for year in sorted({day.year for day in missing}):
        first_in_year = max(start, date(year, 1, 1))
        last_in_year = min(last, date(year, 12, 31))
        print(f"Checking public calendar range {first_in_year} through {last_in_year} UTC.", file=sys.stderr)
        response = request_public_calendar(first_in_year, last_in_year)
        extra = response.available_counts(expected)
        require(
            all(counts[day] == n for day, n in extra.items() if day in counts),
            "Public calendar counts changed between range requests. Run collection again.",
        )
        counts.update(extra)
    require(set(expected) == counts.keys(), coverage("Public GitHub calendar", expected, counts))
    return counts


def fetch():
    now = datetime.now(UTC)
    end = datetime.combine(now.date(), time.min, tzinfo=UTC)
    first = end - timedelta(days=DAYS)
    last = end - timedelta(seconds=1)
    token = os.environ.get("GITHUB_TOKEN")
    require(token, "Missing GitHub credential. Run the local collection wrapper with your existing GitHub CLI login.")
    headers = {
        "User-Agent": "profile-activity-check", "Content-Type": "application/json",
        "Authorization": "Bearer " + token,
    }
    result = None
    after = None
    repositories = []
    while True:
        payload = read_response(
            "GitHub GraphQL", "api.github.com", "POST", "/graphql", headers,
            json.dumps({"query": QUERY, "variables": {"login": LOGIN, "from": iso(first), "to": iso(last), "after": after}}),
        )
        try:
            page = json.loads(payload)
            check_graphql_errors(page)
            user = page["data"]["user"]
            require(user is not None and user["login"].lower() == LOGIN,
                    "GitHub GraphQL did not return the expected profile for this credential.")
            connection = user["repositories"]
            if result is None:
                result = page
            else:
                require(connection["totalCount"] == result["data"]["user"]["repositories"]["totalCount"],
                        "GitHub repository totals changed during collection. Run collection again.")
            repositories.extend(connection["nodes"])
            if not connection["pageInfo"]["hasNextPage"]:
                break
            cursor = connection["pageInfo"]["endCursor"]
            require(isinstance(cursor, str) and cursor and cursor != after,
                    "GitHub returned an invalid repository pagination cursor.")
            after = cursor
        except CollectionError:
            raise
        except (AttributeError, IndexError, KeyError, TypeError, ValueError):
            raise CollectionError("GitHub GraphQL returned an unreadable or unexpected response.") from None
    result["data"]["user"]["repositories"]["nodes"] = repositories
    result["data"]["user"]["repositories"]["pageInfo"]["hasNextPage"] = False
    public_counts = fetch_public(first.date(), last.date())
    observed = datetime.now(UTC)
    require(observed.date() == now.date(), "UTC midnight passed during collection. Run collection again for the new date window.")
    try:
        snapshot = aggregate(result, observed, public_counts)
        try:
            badge = read_response(
                "Approximate profile view counter", "komarev.com", "GET",
                f"/ghpvc/?username={LOGIN}&label=Profile+views&color=0b1d33&style=flat-square",
                {"User-Agent": "profile-activity-check", "Accept": "image/svg+xml"},
            )
            snapshot["profile_views"] = parse_profile_views(badge)
        except (CollectionError, ET.ParseError, ValueError):
            pass
        return validate(snapshot)
    except CollectionError:
        raise
    except (AttributeError, IndexError, KeyError, TypeError, ValueError):
        raise CollectionError("GitHub GraphQL calendar, contribution totals, or language data had an invalid shape.") from None


if __name__ == "__main__":
    try:
        print(json.dumps(fetch(), separators=(",", ":"), sort_keys=True))
    except CollectionError as error:
        sys.exit(f"Annual collection failed. {error} Previous snapshot preserved.")
