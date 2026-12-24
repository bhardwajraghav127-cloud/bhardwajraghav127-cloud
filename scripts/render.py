"""Convert validated aggregate observations into local GitHub Markdown and SVG."""

import json
import sys
from datetime import date, timedelta
from itertools import pairwise
from math import log1p
from xml.etree import ElementTree

from artwork import CYAN, PALE, PURPLE, ROOT, SOFT, dot, face, label, line, svg
from collect import DAYS, require, utc, validate

START = "<!-- activity:start -->"
END = "<!-- activity:end -->"
FILES = ("calendar", "terrain", "snake", "snake-still", "languages")
COLORS = (CYAN, PURPLE, "#62acff", "#a7e4cf", "#dbbbff", "#92a5bf")
LEVELS = ("#213b55", "#267792", "#42becf", "#7bfff4")


def grid_point(index):
    """One column per seven-day interval, oldest at left."""
    col, row = divmod(index, 7)
    return 242 + 49 * col + (6 - row) * 28, 222 + 9 * col + 15 * row


def terrain(data):
    counts = data["counts"]
    peak = max(counts)
    first = date.fromisoformat(data["start"])
    last = first + timedelta(days=DAYS - 1)
    total = f"{sum(counts):,}"
    p = [
        label(42, 55, "Public commit contributions", 32, PALE, 700),
        label(43, 94, f"{first:%d %b %Y} – {last:%d %b %Y}  ·  UTC", 21, SOFT, 400),
        label(43, 207, total, min(56, 244 // len(total)), CYAN, 700),
        label(45, 239, "commits", 23, SOFT, 500),
        label(43, 324, sum(1 for n in counts if n), 48, PALE, 700),
        label(45, 356, "active days", 23, SOFT, 500),
        label(43, 455, f"Peak   {peak:,} / day", 21, PALE, 500),
        label(
            390,
            455,
            "12 weeks, oldest at left. Height uses a log scale.",
            21,
            SOFT,
            500,
        ),
    ]
    for i, n in enumerate(counts):
        x, y = grid_point(i)
        h = 4 + round(90 * log1p(n) / log1p(peak)) if n else 3
        z = y - h
        level = h / 94
        top = (
            "#1d3952"
            if not n
            else (
                "#337aab" if level < 0.42 else "#2cbfd3" if level < 0.8 else "#8afaf5"
            )
        )
        p.append(
            face(f"M{x - 34} {z + 3}l44 8v{h}l-44 -8Z", "#167495" if n else "#13283c")
        )
        p.append(
            face(
                f"M{x + 10} {z + 11}l24 -14v{h}l-24 14Z", "#155076" if n else "#101c33"
            )
        )
        p.append(face(f"M{x - 10} {z - 11}l44 8 -24 14 -44 -8Z", top))
    return svg(
        "Commit terrain",
        "Each seven-day column starts at the back. Taller columns indicate more public commits.",
        490,
        "".join(p),
    )


def grid_cells(counts, coords):
    peak = max(counts)
    for n, (x, y) in zip(counts, coords, strict=True):
        level = 0 if not n else (1 if n / peak < 0.4 else 2 if n < peak else 3)
        yield (
            f'<rect x="{x - 14}" y="{y - 13}" rx="5" width="28" height="26" '
            f'fill="{LEVELS[level]}"/>'
        )


def calendar(data):
    counts = data["counts"]
    first = date.fromisoformat(data["start"])
    last = first + timedelta(days=DAYS - 1)
    p = [
        label(43, 67, "Commit calendar", 38),
        label(45, 112, f"{first:%d %b} – {last:%d %b %Y} UTC", 24, SOFT, 400),
        label(43, 207, f"{sum(counts):,}", 56, CYAN, 700),
        label(45, 244, "public commits", 24, SOFT, 500),
        label(45, 289, f"{sum(bool(n) for n in counts)} active days", 24, PALE, 500),
        label(417, 375, "No commits", 22, SOFT, 500),
        label(731, 375, "More commits", 22, SOFT, 500),
    ]
    for index, color in enumerate(LEVELS):
        p.append(f'<rect x="{556 + index * 41}" y="354" rx="5" width="30" height="24" fill="{color}"/>')
    for week in (0, 3, 6, 9):
        p.append(label(421 + 43 * week, 49, f"{first + timedelta(days=week * 7):%d %b}", 19, SOFT, 600))
    p.extend(grid_cells(counts, [(435 + 43 * (i // 7), 83 + 37 * (i % 7)) for i in range(DAYS)]))
    return svg(
        "Public commit calendar",
        "One cell per UTC date over twelve weeks. Read down each column, then start the next column to the right.",
        410,
        "".join(p),
    )


def snake(data, motion=True):
    counts = data["counts"]
    p = [
        label(44, 61, "Contribution snake", 34, PALE, 700),
        label(46, 100, "Brighter cells mark busier days.", 21, SOFT, 500),
        label(46, 158, "12 weeks", 23, CYAN, 600),
        label(46, 190, "7 days per column", 21, SOFT, 500),
    ]
    coords = [(460 + 40 * (i // 7), 35 + 35 * (i % 7)) for i in range(DAYS)]
    p.extend(grid_cells(counts, coords))
    # Visit active days, following a serpentine traversal across weeks.
    route = [(418, 35)]
    for col in range(12):
        active = [coords[7 * col + i] for i in range(7) if counts[col * 7 + i]]
        if col % 2:
            active.reverse()
        if active:
            route.append((active[0][0], route[-1][1]))
            route.extend(active)
    d = "M" + " ".join(f"{x} {y}" for x, y in route)
    p.append(line(d, "#c3ffff", 2, 0.44, ' stroke-dasharray="3 8"'))
    # Extend the route just enough to leave a visible tail at rest.
    route.append((route[-1][0] + 72, route[-1][1]))
    motion_path = "M" + " ".join(f"{x - 418} {y - 35}" for x, y in route)
    distance = sum(abs(x - a) + abs(y - b) for (x, y), (a, b) in pairwise(route))
    for k in range(6, -1, -1):
        if motion:
            gap = 12 * k / distance
            timing = (
                f' keyPoints="0;0;{1 - gap:.8f}" keyTimes="0;{gap:.8f};1"' if k else ""
            )
            p.append(
                f'<g transform="translate(418 35)"><g><animateMotion path="{motion_path}" calcMode="linear"{timing} dur="4.8s" fill="freeze"/>'
            )
            x, y = 0, 0
        else:
            x, y = route[-1]
            x -= k * 12
        p += [
            dot(x, y, 12 - k * 0.95, "#081a34"),
            dot(x, y, 10 - k * 0.95, PALE if k == 0 else PURPLE),
        ]
        if k == 0:
            p.extend(
                [dot(x + 3, y - 3, 1.8, "#0b2034"), dot(x + 3, y + 3, 1.8, "#0b2034")]
            )
        if motion:
            p.append("</g></g>")
    return svg(
        "Contribution snake",
        "A single pass visits active days, alternating direction with each seven-day column.",
        280,
        "".join(p),
    )


def distribution(data):
    ordered = sorted(
        ((k, v) for k, v in data["bytes"].items() if v and k != "Other"),
        key=lambda item: (-item[1], item[0]),
    )
    total = sum(data["bytes"].values())
    rows = ordered[:5]
    remaining = total - sum(v for _, v in rows)
    if remaining:
        rows.append(("Other", remaining))
    return [(name, count / total) for name, count in rows]


def fraction(ratio):
    return f"{ratio:.1%}" if ratio >= 0.001 else "under 0.1%"


def languages(rows):
    p = [
        label(44, 57, "Languages by code size", 34, PALE, 700),
        label(45, 96, "Owned public repositories, excluding forks", 22, SOFT, 500),
    ]
    pos = 45
    for i, (name, ratio) in enumerate(rows):
        w = 910 * ratio
        p.append(
            f'<rect x="{pos:.2f}" y="126" width="{w:.2f}" height="17" fill="{COLORS[i]}"/>'
        )
        pos += w
        x, y = 47 + (i % 2) * 457, 198 + (i // 2) * 46
        p += [
            dot(x + 6, y - 8, 7, COLORS[i]),
            label(x + 28, y, name, 24),
            label(x + 273, y, fraction(ratio), 21, SOFT, 500, True),
        ]
    return svg(
        "Language distribution",
        "Share of bytes attributed by GitHub, including an Other group where applicable.",
        188 + 46 * ((len(rows) + 1) // 2),
        "".join(p),
    )


def text_view(data, rows):
    """Provide equivalent text for small displays and assistive technology."""
    parts = ["<details>\n<summary>Read the chart values as text</summary>"]
    counts = data["counts"]
    if any(counts):
        first = date.fromisoformat(data["start"])
        parts.append(
            f"**{sum(counts):,} public commit contributions** over {sum(bool(n) for n in counts)} active days. "
            "Each row lists seven consecutive UTC days, starting on the date shown."
        )
        table = ["| Week starting | Daily counts | Total |", "| --- | --- | ---: |"]
        for offset in range(0, DAYS, 7):
            week = counts[offset : offset + 7]
            start = first + timedelta(days=offset)
            daily = ", ".join(str(n) for n in week)
            table.append(f"| {start} | {daily} | {sum(week):,} |")
        parts.append("\n".join(table))
    if rows:
        parts.append(
            "**Share of code bytes** in owned public repositories, excluding forks."
        )
        parts.append("\n".join(f"- {name} — {fraction(ratio)}" for name, ratio in rows))
    parts.append("</details>")
    return "\n\n".join(parts)


def build(data):
    validate(data)
    counts = data["counts"]
    begin = date.fromisoformat(data["start"])
    finish = begin + timedelta(days=DAYS - 1)
    active = any(counts)
    rows = distribution(data)
    empty_activity = "No public commit contributions were recorded in this period."
    empty_languages = "GitHub returned no language bytes for the repositories in scope."
    figures = {
        "calendar": calendar(data),
        "terrain": terrain(data) if active else empty_chart("Commit terrain", empty_activity),
        "snake": snake(data) if active else empty_chart("Contribution snake", empty_activity),
        "snake-still": snake(data, False) if active else empty_chart("Contribution snake", empty_activity),
        "languages": languages(rows) if rows else empty_chart("Language distribution", empty_languages),
    }
    summary = (
        f"**{sum(counts):,} public commit contributions** on {sum(bool(n) for n in counts)} active days. "
        f"Peak of {max(counts):,} in one day. Window {begin} to {finish} UTC."
    )
    sections = [
        summary,
        "![Calendar of public commit contributions by UTC date. Exact daily values follow below when there is activity.](assets/calendar.svg)",
    ]
    if active:
        sections += [
            """<details>
<summary>Explore the 3D contribution terrain</summary>

![Isometric view of the same calendar, with taller bars for busier dates.](assets/terrain.svg)

</details>""",
            """<details>
<summary>Follow the contribution snake</summary>

<picture>
  <source media="(prefers-reduced-motion: no-preference)" srcset="assets/snake.svg">
  <img width="100%" src="assets/snake-still.svg" alt="A snake visits days with public commits in the same twelve-week window.">
</picture>

</details>""",
        ]
    if rows:
        alt = ", ".join(f"{name} {fraction(n)}" for name, n in rows)
        sections.append(
            f"![Language share by bytes in owned public repositories excluding forks. {alt}.](assets/languages.svg)"
        )
    else:
        sections.append(empty_languages)
    if active or rows:
        sections.append(text_view(data, rows))
    stamp = utc(data["observed"]).strftime("%d %b %Y at %H:%M:%S UTC")
    sections.append(
        f"Last successful refresh on {stamp}. [Chart methodology](MAINTENANCE.md#data-scope)"
    )
    return figures, "\n\n".join(sections)


def empty_chart(title, message):
    return svg(title, message, 155, label(44, 61, title, 35) + label(44, 112, message, 22, SOFT))


def install(data, root=ROOT):
    figures, md = build(data)
    readme = root / "README.md"
    original = readme.read_text(encoding="utf-8")
    require(
        original.count(START) == original.count(END) == 1
        and original.index(START) < original.index(END)
    )
    updated = (
        original.split(START)[0]
        + START
        + "\n\n"
        + md
        + "\n\n"
        + END
        + original.split(END)[1]
    )
    for doc in figures.values():
        ElementTree.fromstring(doc)
    for key in FILES:
        path = root / "assets" / (key + ".svg")
        path.write_text(figures[key], encoding="utf-8")
    readme.write_text(updated, encoding="utf-8")


if __name__ == "__main__":
    install(json.load(sys.stdin))
