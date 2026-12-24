"""Offline regression tests. No token, Git repository, network or external packages."""

import json
import re
from contextlib import redirect_stderr
from datetime import UTC, date, datetime, timedelta
from io import StringIO
from itertools import pairwise, product
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch
from xml.etree import ElementTree as ET

from artwork import ROOT, flagship, footer, hero, project
from collect import CATEGORIES, DAYS, LOGIN, PublicCalendar, aggregate, fetch, fetch_public, parse_profile_views, window
from render import END, FILES, START, STATS_END, STATS_START, build, distribution, grid, install, metrics, monthly_values, stats_panel
from router import BOARD, shortest_path

STAMP = datetime(2001, 3, 1, 3, 23, tzinfo=UTC)
PUBLIC = {"visibility": "PUBLIC", "isPrivate": False}


def connection(values, key="nodes"):
    return {key: values, "totalCount": len(values), "pageInfo": {"hasNextPage": False, "endCursor": None}}


def official():
    dates = window(STAMP.date() - timedelta(days=DAYS))
    return dict(zip(dates, [2] + [0] * (DAYS - 3) + [1, 3], strict=True))


def example():
    def langs(repo, name, fork=False):
        return {
            **repo, "isFork": fork,
            "languages": connection([{"size": 7, "node": {"name": name}}], "edges"),
        }
    days = [{"date": str(day), "contributionCount": n,
             "contributionLevel": "FIRST_QUARTILE" if n else "NONE"} for day, n in official().items()]
    weeks = [{"contributionDays": days[i:i+7]} for i in range(0, DAYS, 7)]
    return {"data": {"user": {
        "login": LOGIN,
        "followers": {"totalCount": 11},
        "contributionsCollection": {
            "contributionCalendar": {"totalContributions": 6, "weeks": weeks},
            **dict.fromkeys(CATEGORIES.values(), 0),
            "totalCommitContributions": 3,
            "totalPullRequestContributions": 2,
            "restrictedContributionsCount": 1,
        },
        "repositories": {**connection([
            {**langs(PUBLIC, "Python"), "stargazerCount": 4},
            {**langs({"visibility": "PRIVATE", "isPrivate": True}, "Rust"), "stargazerCount": 99},
            {**langs(PUBLIC, "Kotlin", True), "stargazerCount": 20},
            {**langs(PUBLIC, "<script>"), "stargazerCount": 3},
        ]), "totalCount": 4},
    }}}


def example_snapshot():
    return aggregate(example(), STAMP, official())


def distance(board):
    # Repeated relaxation serves as a separate reference for small test boards.
    cells = {
        (x, y): char
        for y, row in enumerate(board)
        for x, char in enumerate(row)
        if char != "#"
    }
    inf = len(cells) + 1
    d = {p: (0 if c == "S" else inf) for p, c in cells.items()}
    for _ in range(len(d)):
        old = d.copy()
        for x, y in cells:
            d[x, y] = min(
                old[x, y],
                1
                + min(
                    old.get(p, inf)
                    for p in [(x + 1, y), (x - 1, y), (x, y - 1), (x, y + 1)]
                ),
            )
        if old == d:
            break
    target = next(p for p, c in cells.items() if c == "E")
    return d[target] if d[target] < inf else -1


def safe_svg(doc):
    ns = "{http://www.w3.org/2000/svg}"
    tags = [
        "svg",
        "title",
        "desc",
        "defs",
        "linearGradient",
        "radialGradient",
        "stop",
        "pattern",
        "clipPath",
        "rect",
        "circle",
        "path",
        "g",
        "text",
        "animate",
        "animateMotion",
        "ellipse",
    ]
    if re.search(
        r"<!|<\?|(?:javascript|data|https?|file):",
        doc.replace('xmlns="http://www.w3.org/2000/svg"', ""),
        re.IGNORECASE,
    ):
        raise ValueError("Unsafe XML or reference")
    tree = ET.fromstring(doc)
    ids = [tag.get("id") for tag in tree.iter() if tag.get("id")]
    if (
        len(ids) != len(set(ids))
        or tree.tag != ns + "svg"
        or not tree.findtext(ns + "title")
        or not tree.findtext(ns + "desc")
    ):
        raise ValueError("Invalid figure")
    for tag in tree.iter():
        if tag.tag not in {ns + t for t in tags}:
            raise ValueError("Unexpected element")
        for k, v in tag.attrib.items():
            if k.lower().startswith("on") or k.endswith("href") or k == "style":
                raise ValueError("Unexpected attribute")
            if "url(" in v and v not in {"url(#" + ref + ")" for ref in ids}:
                raise ValueError("Non-local reference")
        if (
            tag.tag == ns + "animate"
            and tag.get("attributeName") != "stroke-dashoffset"
        ):
            raise ValueError("Unexpected animation target")


class RouterTests(TestCase):
    def verify(self, board):
        path = shortest_path(board)
        self.assertEqual(len(path) - 1, distance(board))
        if path:
            self.assertEqual(
                "".join(board[y][x] for x, y in path), "S" + "." * (len(path) - 2) + "E"
            )
            self.assertTrue(
                all(abs(a - c) + abs(b - d) == 1 for (a, b), (c, d) in pairwise(path))
            )

    def test_example(self):
        self.verify(BOARD)
        self.assertEqual(len(shortest_path(BOARD)) - 1, 24)

    def test_every_three_by_three_layout_with_opposite_corners(self):
        for obstacles in product(".#", repeat=7):
            cells = "S" + "".join(obstacles) + "E"
            self.verify([cells[:3], cells[3:6], cells[6:]])

    def test_invalid_boards(self):
        for board in ([], ["S", "EE"], ["S.."], ["SE?"], ["SSE"]):
            with self.assertRaises(ValueError):
                shortest_path(board)


class DataTests(TestCase):
    def test_357_of_365_cross_year_calendar_recovers_eight_nonzero_days(self):
        first, last = date(2025, 12, 24), date(2026, 12, 23)
        expected = window(first)
        missing = [date(2025, 12, day) for day in range(24, 32)]

        def calendar(days):
            parser = PublicCalendar()
            for day in days:
                parser.feed(
                    f'<td class="ContributionCalendar-day" data-date="{day}" '
                    f'data-count="{5 if day in missing else 1}"></td>'
                )
            return parser

        main = calendar([day for day in expected if day.year == 2026])
        self.assertEqual(len(main.cells), 357)
        output = StringIO()
        with patch("collect.request_public_calendar", side_effect=[main, calendar(missing)]) as request, redirect_stderr(output):
            counts = fetch_public(first, last)
        self.assertEqual(set(counts), set(expected))
        self.assertEqual(sum(counts.values()), 357 + 8 * 5)
        self.assertEqual(request.call_args_list[0].args, (first, last))
        self.assertEqual(request.call_args_list[1].args, (first, date(2025, 12, 31)))
        self.assertIn("357/365", output.getvalue())
        for day in missing:
            self.assertIn(str(day), output.getvalue())

        # A partial retry is an error, even when all returned counts are zero.
        with patch("collect.request_public_calendar", side_effect=[main, calendar(missing[:-1])]), redirect_stderr(StringIO()):
            with self.assertRaisesRegex(ValueError, "Missing dates: 2025-12-31"):
                fetch_public(first, last)

        # Overlapping dates must agree, including dates outside the missing year.
        inconsistent = calendar(missing + [date(2026, 1, 1)])
        inconsistent.cells[date(2026, 1, 1)] = ("9", None)
        with patch("collect.request_public_calendar", side_effect=[main, inconsistent]), redirect_stderr(StringIO()):
            with self.assertRaisesRegex(ValueError, "counts changed between range requests"):
                fetch_public(first, last)

    def test_complete_public_calendar_needs_no_additional_requests(self):
        parser = PublicCalendar()
        parser.cells = {day: (str(n), None) for day, n in official().items()}
        with patch("collect.request_public_calendar", return_value=parser) as request:
            self.assertEqual(fetch_public(date(2000, 3, 1), date(2001, 2, 28)), official())
            request.assert_called_once()

    def test_authenticated_request_and_anonymous_reconciliation(self):
        with (
            patch("collect.datetime", wraps=datetime) as clock,
            patch("collect.HTTPSConnection") as connection,
            patch("collect.fetch_public", return_value=official()) as verify_public,
            patch.dict("os.environ", GITHUB_TOKEN="fixture-only"),
        ):
            clock.now.return_value = STAMP
            client = connection.return_value
            reply = client.getresponse.return_value
            reply.status = 200
            reply.read.return_value = json.dumps(example()).encode()
            self.assertEqual(fetch(), example_snapshot())
            method, path, body, headers = client.request.call_args_list[0].args
            self.assertEqual((method, path), ("POST", "/graphql"))
            self.assertEqual(headers["Authorization"], "Bearer fixture-only")
            self.assertEqual(json.loads(body)["variables"], {
                "login": LOGIN, "from": "2000-03-01T00:00:00Z", "to": "2001-02-28T23:59:59Z", "after": None,
            })
            verify_public.assert_called_once_with(date(2000, 3, 1), date(2001, 2, 28))
            client.close.assert_called()

    def test_repository_pagination_and_profile_counter_are_aggregated_safely(self):
        first_page, second_page = example(), example()
        repos = first_page["data"]["user"]["repositories"]
        repos["nodes"] = repos["nodes"][:2]
        repos["pageInfo"] = {"hasNextPage": True, "endCursor": "cursor-one"}
        second_page["data"]["user"]["repositories"]["nodes"] = second_page["data"]["user"]["repositories"]["nodes"][2:]
        replies = [
            json.dumps(first_page).encode(), json.dumps(second_page).encode(),
            b'<svg xmlns="http://www.w3.org/2000/svg"><text>1234</text></svg>',
        ]
        with (
            patch("collect.datetime", wraps=datetime) as clock,
            patch("collect.HTTPSConnection") as connection,
            patch("collect.fetch_public", return_value=official()),
            patch.dict("os.environ", GITHUB_TOKEN="fixture-only"),
        ):
            clock.now.return_value = STAMP
            client = connection.return_value
            reply = client.getresponse.return_value
            reply.status = 200
            reply.read.side_effect = replies
            result = fetch()
            self.assertEqual(result["stars"], 7)
            self.assertEqual(result["profile_views"], 1234)
            first_body = json.loads(client.request.call_args_list[0].args[2])
            next_body = json.loads(client.request.call_args_list[1].args[2])
            self.assertIsNone(first_body["variables"]["after"])
            self.assertEqual(next_body["variables"]["after"], "cursor-one")

    def test_profile_counter_requires_one_numeric_svg_value(self):
        self.assertEqual(parse_profile_views(b'<svg><text>12,345</text></svg>'), 12345)
        self.assertEqual(parse_profile_views(
            b'<svg><text>Profile views</text><text>12,345</text><text>12,345</text></svg>'), 12345)
        for bad in (b"not svg", b"<svg><text>12</text><text>13</text></svg>", b"<svg><text>unknown</text></svg>"):
            with self.assertRaises(ValueError):
                parse_profile_views(bad)

    def test_public_parser_supports_tooltips_and_requires_all_days(self):
        parser = PublicCalendar()
        html = ['<td class="ContributionCalendar-day"></td>',
                '<td class="ContributionCalendar-day" data-date=""></td>']
        for i, (day, n) in enumerate(official().items()):
            shown = "No" if n == 0 else str(n)
            html.append(f'<td class="ContributionCalendar-day" data-date="{day}" id="d{i}"></td>'
                        f'<tool-tip for="d{i}">{shown} {"contribution" if n == 1 else "contributions"} on test date</tool-tip>')
        parser.feed("".join(html))
        self.assertEqual(parser.counts(date(2000, 3, 1)), official())
        with self.assertRaisesRegex(ValueError, "364/365 required dates"):
            parser.counts(date(2000, 2, 29))
        parser.tips.pop("d0")
        with self.assertRaisesRegex(ValueError, "no readable exact count"):
            parser.counts(date(2000, 3, 1))

    def test_boundaries_allow_only_empty_graphql_week_padding(self):
        response = example()
        calendar = response["data"]["user"]["contributionsCollection"]["contributionCalendar"]
        pad = {"date": "2000-02-29", "contributionCount": 0, "contributionLevel": "NONE"}
        calendar["weeks"][0]["contributionDays"].insert(0, pad)
        self.assertEqual(aggregate(response, STAMP, official()), example_snapshot())
        pad.update(contributionCount=1, contributionLevel="FIRST_QUARTILE")
        with self.assertRaisesRegex(ValueError, "outside the requested UTC window"):
            aggregate(response, STAMP, official())

    def test_authenticated_only_activity_and_shifted_counts_are_rejected(self):
        counts = official()
        first, second, *_ = counts
        counts[first] -= 1
        with self.assertRaisesRegex(ValueError, "authenticated view exceeds the public view"):
            aggregate(example(), STAMP, counts)
        counts[second] += 1  # Equal totals must still fail if dates differ.
        with self.assertRaisesRegex(ValueError, "Calendar mismatch"):
            aggregate(example(), STAMP, counts)

    def test_graphql_permission_errors_do_not_print_response_details(self):
        with (
            patch("collect.HTTPSConnection") as connection,
            patch("collect.fetch_public") as public,
            patch.dict("os.environ", GITHUB_TOKEN="fixture-only"),
        ):
            reply = connection.return_value.getresponse.return_value
            reply.getheader.return_value = None
            reply.status = 401
            with self.assertRaisesRegex(ValueError, "HTTP 401.*Authentication"):
                fetch()
            reply.status = 200
            reply.read.return_value = json.dumps({
                "errors": [{"type": "FORBIDDEN", "message": "Resource not accessible by integration: response-only detail"}],
            }).encode()
            with self.assertRaisesRegex(ValueError, "denied access") as error:
                fetch()
            self.assertNotIn("response-only detail", str(error.exception))
            self.assertNotIn("fixture-only", str(error.exception))
            public.assert_not_called()

    def test_total_types_and_private_filters(self):
        data = example_snapshot()
        self.assertEqual(data["total"], 6)
        self.assertEqual(data["categories"]["commits"], 3)
        self.assertEqual(data["restricted"], 1)
        self.assertEqual(data["bytes"], {"Other": 7, "Python": 7})
        self.assertEqual((data["followers"], data["public_repositories"], data["stars"]), (11, 4, 7))
        self.assertIsNone(data["profile_views"])
        self.assertNotIn("script", json.dumps(build(data)))
        result = example()
        result["data"]["user"]["contributionsCollection"]["totalCommitContributions"] = 6
        sanitized = aggregate(result, STAMP, official())
        self.assertEqual(sanitized["total"], 6)
        self.assertTrue(all(n is None for n in sanitized["categories"].values()))

    def test_profile_stats_panel_has_exact_six_metrics_and_theme_variants(self):
        dark = stats_panel((None, 11, 3, 6, 2, 7))
        light = stats_panel((None, 11, 3, 6, 2, 7), True)
        for content in (dark, light):
            safe_svg(content)
            self.assertEqual(content.count('fill="#12344a"' if content is dark else 'fill="#e7f5f8"'), 6)
            self.assertEqual(content.count('fill="#0e1e31"'), 6 if content is dark else 0)
            for title in ("Profile views · approx.", "Followers", "Public repositories",
                          "Annual contributions", "Current streak", "Total stars earned"):
                self.assertIn(title, content)
        self.assertIn("Unavailable", dark)
        self.assertIn("#102338", light)

    def test_historical_snapshot_keeps_unobserved_profile_metrics_unavailable(self):
        data = {**example_snapshot(), "followers": None, "public_repositories": None,
                "stars": None, "profile_views": None}
        figures, _ = build(data)
        panel = figures["profile-stats"]
        self.assertEqual(panel.count("Unavailable"), 4)
        self.assertIn("Annual contributions", panel)

    def test_partial_errors_dates_and_public_comparison(self):
        for fault in ("repos", "languages", "errors", "identity", "missing day", "duplicate", "wrong total", "public mismatch"):
            with self.subTest(fault=fault):
                res, public = example(), official()
                user = res["data"]["user"]
                cal = user["contributionsCollection"]["contributionCalendar"]
                days = cal["weeks"][0]["contributionDays"]
                if fault == "repos":
                    user["repositories"]["pageInfo"]["hasNextPage"] = True
                elif fault == "languages":
                    user["repositories"]["nodes"][0]["languages"]["pageInfo"]["hasNextPage"] = True
                elif fault == "errors":
                    res["errors"] = [{"message": "partial result"}]
                elif fault == "identity":
                    user["login"] = "other"
                elif fault == "missing day":
                    days.pop()
                elif fault == "duplicate":
                    days.append(days[0])
                elif fault == "wrong total":
                    cal["totalContributions"] += 1
                else:
                    public[next(iter(public))] += 1
                with self.assertRaises(ValueError):
                    aggregate(res, STAMP, public)

    def test_streaks_and_leap_window(self):
        self.assertEqual(metrics([2, 1, 4, 0, 2, 1]), (2, 3, 5, 4, 2))
        self.assertEqual(metrics([1, 0]), (0, 1, 1, 1, 1))
        self.assertEqual(metrics([0, 0]), (0, 0, 0, 0, None))
        self.assertIn(date(2000, 2, 29), window(date(2000, 1, 1)))
        leap = {**example_snapshot(), "start": "2000-01-01", "observed": "2000-12-31T03:23:00Z"}
        days = list(grid(leap))
        self.assertEqual(len(days), DAYS)
        self.assertEqual(days[-1][0], date(2000, 12, 30))
        self.assertTrue(51 <= days[-1][3] <= 52)
        self.assertEqual(sum(n for _, n in monthly_values(leap)), leap["total"])

    def test_render_preserves_previous_snapshot_after_failure_and_noop(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "assets").mkdir()
            readme = root / "README.md"
            readme.write_text("before" + STATS_START + STATS_END + START + END + "after")
            data = example_snapshot()
            install(data, root)
            original = {p: p.read_bytes() for p in root.rglob("*") if p.is_file()}
            self.assertEqual(len(original), 1 + len(FILES) + 2)
            self.assertIn("01 Mar 2001 at 03:23:00 UTC", readme.read_text())
            install({**data, "observed": "2001-03-01T04:23:00Z"}, root)
            for bad in ({"counts": [1]}, {"bytes": {"<script>": 1}}, {"observed": "bad"},
                        {"counts": [True] * DAYS}, {"total": 99}, {"extra": ""}):
                with self.assertRaises(ValueError):
                    install({**data, **bad}, root)
            with patch("collect.HTTPSConnection") as conn, patch.dict("os.environ", GITHUB_TOKEN="test"):
                conn.return_value.getresponse.return_value.status = 503
                with self.assertRaises(ValueError):
                    install(fetch(), root)
                conn.return_value.close.assert_called()
            self.assertEqual(original, {p: p.read_bytes() for p in root.rglob("*") if p.is_file()})
            self.assertTrue(readme.read_text().startswith("before" + STATS_START))
            self.assertIn(STATS_END + START, readme.read_text())
            self.assertTrue(readme.read_text().endswith(END + "after"))

    def test_zero_calendar_and_language_denominator(self):
        data = example_snapshot()
        data["bytes"] = dict(zip(("Rust", "C", "Java", "Python", "Go", "SQL", "HTML", "Other"), range(1, 9)))
        self.assertAlmostEqual(sum(n for _, n in distribution(data)), 1)
        self.assertEqual(distribution(data)[-1], ("Other", 11 / 36))
        figures, md = build({**data, "counts": [0] * DAYS, "levels": [0] * DAYS, "total": 0,
                             "categories": dict.fromkeys(CATEGORIES, 0), "restricted": None, "bytes": {}})
        self.assertIn("Annual contributions: **0**", md)
        self.assertIn("no language bytes", md)
        self.assertNotIn("<animate", figures["snake"])


class ArtworkTests(TestCase):
    def test_sources_match_checked_in_assets(self):
        assets = {
            "hero": hero(),
            "hero-still": hero(False),
            "router": project("router"),
            "renderer": project("renderer"),
            "code-helper": flagship("code-helper"),
            "pathforge-ai": flagship("pathforge-ai"),
            "footer": footer(),
        }
        for key, doc in assets.items():
            self.assertEqual(doc, (ROOT / "assets" / (key + ".svg")).read_text())
        for path in (ROOT / "assets").glob("*.svg"):
            safe_svg(path.read_text())

    def test_generated_drawings(self):
        figures, md = build(example_snapshot())
        for name, doc in figures.items():
            safe_svg(doc)
            if name in FILES:
                self.assertIn(f"assets/{name}.svg", md)
        self.assertNotIn("<animate", figures["snake-still"] + hero(False))
        for unsafe in (
            "<script/>",
            '<g onload="alert()"/>',
            '<image href="remote"/>',
            "<use/>",
            '<path fill="url(//other)"/>',
            '<animate attributeName="href"/>',
        ):
            with self.assertRaises(ValueError):
                safe_svg(hero().replace("</svg>", unsafe + "</svg>"))
