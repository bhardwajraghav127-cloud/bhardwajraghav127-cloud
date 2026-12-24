"""Offline regression tests. No token, Git repository, network or external packages."""

import json
import re
from datetime import UTC, datetime
from itertools import pairwise, product
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch
from xml.etree import ElementTree as ET

from artwork import ROOT, flagship, footer, hero, project
from collect import LOGIN, aggregate, fetch
from render import END, FILES, START, build, distribution, install
from router import BOARD, shortest_path

STAMP = datetime(2001, 3, 26, 3, 23, tzinfo=UTC)
PUBLIC = {"visibility": "PUBLIC", "isPrivate": False}
HIDDEN = {"visibility": "PRIVATE", "isPrivate": True}


def connection(values, key="nodes"):
    return {key: values, "pageInfo": {"hasNextPage": False}}


def group(repo):
    entries = [
        {"occurredAt": "2001-01-01T00:00:00Z", "isRestricted": False, "commitCount": 2},
        {"occurredAt": "2001-03-25T23:59:59Z", "isRestricted": False, "commitCount": 3},
        {
            "occurredAt": "2001-01-01T04:00:00Z",
            "isRestricted": True,
            "commitCount": 120,
        },
    ]
    return {"repository": repo, "contributions": connection(entries)}


def example():
    def langs(repo, name, fork=False):
        return {
            **repo,
            "isFork": fork,
            "languages": connection([{"size": 7, "node": {"name": name}}], "edges"),
        }

    return {
        "data": {
            "user": {
                "login": LOGIN,
                "contributionsCollection": {
                    "commitContributionsByRepository": [group(PUBLIC), group(HIDDEN)]
                },
                "repositories": connection(
                    [
                        langs(PUBLIC, "Python"),
                        langs(HIDDEN, "Rust"),
                        langs(PUBLIC, "Kotlin", True),
                        langs(PUBLIC, "<script>"),
                    ]
                ),
            }
        }
    }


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
    def test_fetch_requests_the_closed_utc_window(self):
        with (
            patch("collect.datetime", wraps=datetime) as clock,
            patch("collect.HTTPSConnection") as connection,
            patch.dict("os.environ", GITHUB_TOKEN="fixture-only"),
        ):
            clock.now.return_value = STAMP
            client = connection.return_value
            reply = client.getresponse.return_value
            reply.status = 200
            reply.read.return_value = json.dumps(example()).encode()
            self.assertEqual(fetch(), aggregate(example(), STAMP))
            method, path, body, headers = client.request.call_args.args
            self.assertEqual((method, path), ("POST", "/graphql"))
            self.assertEqual(headers["Authorization"], "Bearer fixture-only")
            self.assertEqual(
                json.loads(body)["variables"],
                {"login": LOGIN, "from": "2001-01-01T00:00:00Z", "to": "2001-03-25T23:59:59Z"},
            )
            client.close.assert_called_once()

    def test_only_allowed_fields(self):
        data = aggregate(example(), STAMP)
        self.assertEqual(
            data,
            {
                "counts": [2] + [0] * 82 + [3],
                "start": "2001-01-01",
                "observed": "2001-03-26T03:23:00Z",
                "bytes": {"Other": 7, "Python": 7},
            },
        )
        self.assertNotIn("script", json.dumps(build(data)))

    def test_partial_pages(self):
        for target in (
            "repositories",
            "languages",
            "contributions",
            "cutoff",
            "errors",
            "identity",
        ):
            res = example()
            user = res["data"]["user"]
            groups = user["contributionsCollection"]["commitContributionsByRepository"]
            if target == "cutoff":
                groups.extend([group(PUBLIC)] * 98)
            elif target == "errors":
                res["errors"] = [{"message": "incomplete"}]
            elif target == "identity":
                user["login"] = "different"
            else:
                conn = {
                    "repositories": user["repositories"],
                    "languages": user["repositories"]["nodes"][0]["languages"],
                    "contributions": groups[0]["contributions"],
                }[target]
                conn["pageInfo"]["hasNextPage"] = True
            with self.assertRaises(ValueError):
                aggregate(res, STAMP)

    def test_filters_internal_and_inconsistent_visibility(self):
        for repo in (
            {"visibility": "INTERNAL", "isPrivate": False},
            {"visibility": "PUBLIC", "isPrivate": True},
        ):
            res = example()
            res["data"]["user"]["contributionsCollection"][
                "commitContributionsByRepository"
            ] = [group(repo)]
            self.assertEqual(sum(aggregate(res, STAMP)["counts"]), 0)

    def test_render_and_fallback(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "assets").mkdir()
            readme = root / "README.md"
            readme.write_text("before" + START + END + "after")
            data = aggregate(example(), STAMP)
            install(data, root)
            original = {p: p.read_bytes() for p in root.rglob("*") if p.is_file()}
            self.assertEqual(len(original), 1 + len(FILES))
            self.assertIn("26 Mar 2001 at 03:23:00 UTC", readme.read_text())
            for bad in (
                {"counts": [1]},
                {"bytes": {"<script>": 1}},
                {"observed": "bad"},
                {"counts": [True] * 84},
                {"extra": ""},
            ):
                with self.assertRaises(ValueError):
                    install({**data, **bad}, root)
            with (
                patch("collect.HTTPSConnection") as conn,
                patch.dict("os.environ", GITHUB_TOKEN="test"),
            ):
                conn.return_value.getresponse.return_value.status = 503
                with self.assertRaises(ValueError):
                    install(fetch(), root)
                conn.return_value.close.assert_called_once()
            self.assertEqual(
                original, {p: p.read_bytes() for p in root.rglob("*") if p.is_file()}
            )
            install({**data, "counts": [0] * 84, "bytes": {}}, root)
            self.assertIn("**0 public commit contributions**", readme.read_text())
            self.assertIn("26 Mar 2001 at 03:23:00 UTC", readme.read_text())
            self.assertNotIn("<animate", (root / "assets" / "snake.svg").read_text())
            self.assertTrue(readme.read_text().startswith("before" + START))
            self.assertTrue(readme.read_text().endswith(END + "after"))

    def test_language_denominator(self):
        data = aggregate(example(), STAMP)
        data["bytes"] = {
            name: i
            for i, name in enumerate(
                ("Rust", "C", "Java", "Python", "Go", "SQL", "HTML", "Other"), 1
            )
        }
        shares = distribution(data)
        self.assertAlmostEqual(sum(n for _, n in shares), 1)
        self.assertEqual(shares[-1], ("Other", 11 / 36))

    def test_accessible_values(self):
        data = aggregate(example(), STAMP)
        _, md = build(data)
        self.assertIn("| 2001-01-01 | 2, 0, 0, 0, 0, 0, 0 | 2 |", md)
        self.assertIn("| 2001-03-19 | 0, 0, 0, 0, 0, 0, 3 | 3 |", md)
        self.assertIn("Python — 50.0%", md)
        self.assertEqual(md.count("<details>"), md.count("</details>"))
        self.assertNotIn("Daily counts", build({**data, "counts": [0] * 84})[1])
        self.assertNotIn("Share of code bytes", build({**data, "bytes": {}})[1])

    def test_confirmed_empty_and_independent_language_data(self):
        data = aggregate(example(), STAMP)
        figures, md = build({**data, "counts": [0] * 84, "bytes": {}})
        self.assertEqual(set(figures), set(FILES))
        self.assertEqual(figures["calendar"].count('fill="#213b55"'), 85)
        self.assertIn("**0 public commit contributions**", md)
        self.assertIn("Last successful refresh", md)
        self.assertIn("GitHub returned no language bytes", md)
        self.assertIn("assets/calendar.svg", md)
        self.assertNotIn("assets/terrain.svg", md)
        self.assertNotIn("assets/snake.svg", md)
        self.assertNotIn("assets/languages.svg", md)
        self.assertIn("assets/languages.svg", build({**data, "counts": [0] * 84})[1])
        self.assertIn("assets/terrain.svg", build({**data, "bytes": {}})[1])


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
        figures, md = build(aggregate(example(), STAMP))
        for name, doc in figures.items():
            safe_svg(doc)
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
