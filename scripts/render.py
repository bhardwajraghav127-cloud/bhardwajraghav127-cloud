"""Convert verified calendar aggregates into local GitHub Markdown and SVG."""

import json
import sys
from collections import Counter
from datetime import date, timedelta
from itertools import accumulate
from math import log1p
from xml.etree import ElementTree

from artwork import CYAN, PALE, PURPLE, ROOT, SOFT, dot, face, label, line, svg
from collect import DAYS, require, utc, validate, window

START = "<!-- activity:start -->"
END = "<!-- activity:end -->"
FILES = ("overview", "calendar", "terrain", "monthly", "breakdown", "snake", "snake-still", "languages")
STATS_START = "<!-- profile-stats:start -->"
STATS_END = "<!-- profile-stats:end -->"
COLORS = (CYAN, PURPLE, "#62acff", "#a7e4cf", "#dbbbff", "#92a5bf")
LEVELS = ("#23354b", "#275f7b", "#268fa8", "#43c6dc", "#a4f6fc")
TYPES = {
    "commits": "Eligible commits",
    "pull requests": "Pull requests",
    "issues": "Issues",
    "reviews": "Pull request reviews",
    "repositories": "Repositories created",
}


def metrics(counts):
    run = longest = active = 0
    for count in counts:
        run = run + 1 if count else 0
        active += bool(count)
        longest = max(longest, run)
    return run, longest, active, max(counts, default=0), sum(counts) / active if active else None


def monthly_values(data):
    totals = Counter()
    for day, n in zip(window(date.fromisoformat(data["start"])), data["counts"], strict=True):
        totals[day.replace(day=1)] += n
    return list(totals.items())


def show(value):
    return "Unavailable" if value is None else f"{value:,}"


def overview(data, values):
    first = date.fromisoformat(data["start"])
    last = first + timedelta(days=DAYS - 1)
    p = [
        label(42, 52, "GitHub contributions", 36),
        label(43, 85, f"{first:%d %b %Y} – {last:%d %b %Y} UTC", 23, SOFT, 500),
    ]
    for i, (title, value) in enumerate(values):
        x, y = 43 + i % 3 * 315, 148 + i // 3 * 106
        p += [label(x, y, value, 39 if len(value) < 9 else 28, CYAN),
              label(x, y + 32, title, 23, SOFT)]
    return svg("Annual contribution overview", "Total activity, eligible commits, streaks, active days and peak.", 312, "".join(p))


def grid(data):
    first = date.fromisoformat(data["start"])
    offset = (first.weekday() + 1) % 7
    for i, (day, n, level) in enumerate(zip(window(first), data["counts"], data["levels"], strict=True)):
        col, row = divmod(i + offset, 7)
        yield day, n, level, col, row


def calendar_content(data, title):
    p = [label(42, 49, title, 35)]
    days = list(grid(data))
    starts = [(day, col) for day, _, _, col, _ in days if day.day == 1]
    first, _, _, first_col, _ = days[0]
    if first.day != 1 and (not starts or starts[0][1] - first_col >= 4):
        starts.insert(0, (first, first_col))
    p.extend(label(67 + col * 16, 86, day.strftime("%b"), 18, SOFT) for day, col in starts)
    for day, n, level, col, row in days:
        x, y = 67 + col * 16, 98 + row * 16
        p.append(
            f'<rect x="{x}" y="{y}" width="13" height="13" rx="2" fill="{LEVELS[level]}">'
            f'<title>{day.isoformat()} • {n} contributions</title></rect>'
        )
    for index, name in [(1, "Mon"), (3, "Wed"), (5, "Fri")]:
        p.append(label(22, 109 + index * 16, name, 15, SOFT))
    return p


def legend(y):
    p = [label(655, y + 11, "Less", 20, SOFT), label(848, y + 11, "More", 20, SOFT)]
    for i, color in enumerate(LEVELS):
        p.append(f'<rect x="{708 + 26 * i}" y="{y - 5}" width="20" height="20" rx="3" fill="{color}"/>')
    return p


def calendar(data):
    p = calendar_content(data, "Contribution heatmap")
    p += [label(42, 243, "Sunday-start weeks · UTC", 22, SOFT), *legend(231)]
    return svg("Contribution heatmap", "Five GitHub intensity levels. One cell per complete UTC date.", 270, "".join(p))


def terrain(data):
    p = [label(42, 49, "Contribution terrain", 35)]
    peak = max(data["counts"])
    for _, n, level, col, row in grid(data):
        x, y = 142 + col * 14 - row * 10, 177 + col * 2 + row * 7
        h = round(68 * log1p(n) / log1p(peak)) if n else 2
        top = y - h
        p += [
            face(f"M{x-8} {top+3}l10 4v{h}l-10-4Z", "#1b526b" if n else "#162b40"),
            face(f"M{x+2} {top+7}l8-4v{h}l-8 4Z", "#16435d" if n else "#101f32"),
            face(f"M{x} {top}l10 3-8 4-10-4Z", LEVELS[level]),
        ]
    p += [label(42, 347, "Log-scaled height · Oldest weeks at left", 22, SOFT), *legend(335)]
    return svg("Isometric contribution terrain", "An isometric stack for each date, colored at the same levels as the heatmap.", 380, "".join(p))


def monthly(data):
    values = monthly_values(data)
    totals = [n for _, n in values]
    peak, annual = max(max(totals), 1), max(data["total"], 1)
    p = [
        label(42, 52, "Monthly contributions", 35),
        label(44, 90, "Monthly total", 22, CYAN), label(248, 90, "Cumulative", 22, "#c2b8ff"),
        line("M48 253H952", SOFT, 1, .5),
    ]
    points = []
    step = 882 / len(values)
    for i, ((month, n), cumulative) in enumerate(zip(values, accumulate(totals), strict=True)):
        x = 51 + i * step
        h = 108 * n / peak
        p.append(f'<rect x="{x:.1f}" y="{253-h:.1f}" width="{step-21:.1f}" height="{h:.1f}" rx="3" fill="{CYAN}"/>')
        p.append(label(round(x), 283, month.strftime("%b"), 18, SOFT))
        points.append((round(x + (step - 21) / 2), round(250 - 136 * cumulative / annual)))
    p.append(line("M" + " ".join(f"{x} {y}" for x, y in points), "#c2b8ff", 4))
    p.extend(dot(x, y, 5, "#c2b8ff") for x, y in points)
    return svg("Monthly and cumulative contributions", "Bars use a monthly scale. The line uses a separate annual scale. Exact totals are provided in the README.", 308, "".join(p))


def breakdown(data):
    title = "Contribution types"
    p = [label(42, 52, title, 35),
         label(42, 88, "API categories · Shares of the calendar total", 22, SOFT)]
    for i, (key, caption) in enumerate(TYPES.items()):
        y = 133 + i * 43
        value = data["categories"][key]
        width = 420 * (value or 0) / max(data["total"], 1)
        p += [label(44, y, caption, 24),
              f'<rect x="400" y="{y-17}" width="420" height="15" rx="3" fill="#23354b"/>',
              f'<rect x="400" y="{y-17}" width="{width:.1f}" height="15" rx="3" fill="{CYAN}"/>',
              label(842, y, show(value), 18, SOFT)]
    p.append(label(44, 358, f"Restricted aggregate: {show(data['restricted'])} · Included in calendar where reported", 21, "#c2b8ff"))
    return svg(title, "GitHub-reported contribution categories and anonymous restricted aggregate, without allocating unknown counts.", 389, "".join(p))


def snake(data, motion=True):
    p = calendar_content(data, "Contribution snake")
    groups = {}
    for _, n, _, col, row in grid(data):
        if n:
            groups.setdefault(col, []).append((70 + col * 16 + 3, 104 + row * 16))
    route = [(51, 104)]
    for col, cells in groups.items():
        if col % 2:
            cells.reverse()
        route.extend([(cells[0][0], route[-1][1]), *cells])
    p.append(line("M" + " ".join(f"{x} {y}" for x, y in route), "#b9abff", 2, .75))
    if motion and groups:
        track = "M" + " ".join(f"{x} {y}" for x, y in route)
        p.append(f'<g><animateMotion path="{track}" dur="4.8s" fill="freeze"/>'
                 + dot(0, 0, 6, PALE) + dot(-7, 0, 4, PURPLE) + "</g>")
    elif groups:
        p.append(dot(*route[-1], 6, PALE))
    p += [label(42, 243, "A single pass through active dates", 22, SOFT), *legend(231)]
    return svg("Contribution snake", "A path across active days in the annual calendar. A static version is available.", 270, "".join(p))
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


def stats_panel(values, light=False):
    """Six compact profile metrics, shared across GitHub's two color schemes."""
    items = (
        ("Profile views · approx.", values[0], "◉"),
        ("Followers", values[1], "↗"),
        ("Public repositories", values[2], "⌘"),
        ("Annual contributions", values[3], "▦"),
        ("Current streak", values[4], "↗"),
        ("Total stars earned", values[5], "★"),
    )
    p = []
    for i, (title, value, icon) in enumerate(items):
        col, row = i % 3, i // 3
        x, y = 12 + col * 248, 12 + row * 100
        p += [
            f'<rect x="{x}" y="{y}" width="236" height="88" rx="11" fill="#0e1e31" stroke="#243e58"/>',
            f'<circle cx="{x+31}" cy="{y+44}" r="17" fill="#12344a" stroke="#2c8397"/>',
            label(x + 31, y + 50, icon, 14, CYAN, 700),
            label(x + 58, y + 35, title, 15, SOFT, 550),
            label(x + 58, y + 65, show(value), 21, PALE, 700, True),
        ]
    doc = svg(
        "GitHub profile statistics",
        "Six profile metrics in a compact three-column, two-row layout. Unverified values are marked unavailable. Profile views are approximate page hits from Komarev.",
        212, "".join(p), width=760, radius=16,
    )
    if light:
        doc = (doc.replace('<stop stop-color="#07111f"/><stop offset="1" stop-color="#0c1a2b"/>',
                           '<stop stop-color="#f6f9fc"/><stop offset="1" stop-color="#eaf2f8"/>')
               .replace('fill="#0e1e31" stroke="#243e58"', 'fill="#ffffff" stroke="#c7d6e2"')
               .replace('fill="#12344a" stroke="#2c8397"', 'fill="#e7f5f8" stroke="#74b8c5"')
               .replace(SOFT, "#476176").replace(PALE, "#102338"))
    return doc


def stats_markdown(data):
    current = metrics(data["counts"])[0]
    values = (
        data["profile_views"], data["followers"], data["public_repositories"],
        data["total"], current, data["stars"],
    )
    # Whitelist values and encode display text only through label() in SVG.
    return '''<picture>
  <source media="(prefers-color-scheme: light)" srcset="assets/profile-stats-light.svg">
  <img width="100%" src="assets/profile-stats.svg" alt="GitHub profile statistics: approximate profile views, followers, public repositories, annual contributions, current contribution streak, and total stars earned.">
</picture>''', values




def build(data):
    validate(data)
    start = date.fromisoformat(data["start"])
    end = start + timedelta(days=DAYS - 1)
    current, longest, active, peak, average = metrics(data["counts"])
    values = [
        ("Annual contributions", show(data["total"])), ("Eligible commits", show(data["categories"]["commits"])),
        ("Current streak · days", show(current)), ("Longest streak · days", show(longest)),
        ("Active days", show(active)), ("Peak in one day", show(peak)),
    ]
    rows = distribution(data)
    figures = {
        "overview": overview(data, values),
        "calendar": calendar(data), "terrain": terrain(data), "monthly": monthly(data),
        "breakdown": breakdown(data), "snake": snake(data), "snake-still": snake(data, False),
        "languages": languages(rows) if rows else svg(
            "Language distribution", "No language bytes were returned for public repositories in scope.",
            115, label(44, 67, "No public language data in scope", 33),
        ),
        "profile-stats": stats_panel((data["profile_views"], data["followers"], data["public_repositories"], data["total"], current, data["stars"])),
        "profile-stats-light": stats_panel((data["profile_views"], data["followers"], data["public_repositories"], data["total"], current, data["stars"]), True),
    }
    avg_text = f"{average:.2f}" if average is not None else "Unavailable"
    summary = " · ".join(f"{title}: **{value}**" for title, value in values)
    sections = [
        f"{summary}. Average per active day: **{avg_text}**.",
        f"**{start} through {end} UTC** · 365 complete days. The total matches the public profile calendar for this window.",
        "![Annual contribution overview. Exact figures are listed above.](assets/overview.svg)",
        "![Contribution heatmap by date, with five intensity levels.](assets/calendar.svg)",
        "![Monthly totals and cumulative growth. Exact values are in the table below.](assets/monthly.svg)",
        "![Contribution types from GitHub. Exact counts and availability are listed below.](assets/breakdown.svg)",
        """<details>
<summary>Explore the annual 3D terrain and contribution snake</summary>

![Isometric terrain for the same annual calendar.](assets/terrain.svg)

<picture>
  <source media="(prefers-reduced-motion: no-preference)" srcset="assets/snake.svg">
  <img width="100%" src="assets/snake-still.svg" alt="A path through active dates in the annual contribution calendar.">
</picture>

</details>""",
    ]
    if rows:
        shares = ", ".join(f"{name} {fraction(share)}" for name, share in rows)
        sections.append(f"![Share of GitHub-attributed bytes across owned public non-fork repositories. {shares}.](assets/languages.svg)")
    else:
        sections.append("GitHub returned no language bytes for the owned public non-fork repositories in scope.")
    types = " · ".join(f"{title}: {show(data['categories'][key])}" for key, title in TYPES.items())
    monthly_table = ["| Month (UTC) | Contributions | Cumulative |", "| --- | ---: | ---: |"]
    running = 0
    for month, n in monthly_values(data):
        running += n
        monthly_table.append(f"| {month:%b %Y} | {n:,} | {running:,} |")
    daily = ["| First date (UTC) | Daily counts in date order |", "| --- | --- |"]
    for i in range(0, DAYS, 7):
        values_in_week = ", ".join(map(str, data["counts"][i:i+7]))
        daily.append(f"| {start + timedelta(days=i)} | {values_in_week} |")
    sections += [
        "<details>\n<summary>Read the underlying counts</summary>",
        types + f". Restricted aggregate: {show(data['restricted'])}. It is never added to the calendar total.",
        "Partial months at the edges count only dates in the window. The current streak ends on the last complete UTC date.",
        "\n".join(monthly_table),
        "\n".join(daily),
        "</details>",
        f"Last successful refresh on {utc(data['observed']):%d %b %Y at %H:%M:%S UTC}. [Chart methodology](MAINTENANCE.md#data-scope)",
    ]
    return figures, "\n\n".join(sections)


def install(data, root=ROOT):
    figures, md = build(data)
    readme = root / "README.md"
    original = readme.read_text(encoding="utf-8")
    require(
        original.count(START) == original.count(END) == 1
        and original.index(START) < original.index(END)
    )
    require(original.count(STATS_START) == original.count(STATS_END) == 1
            and original.index(STATS_START) < original.index(STATS_END),
            "Profile statistics insertion markers are missing or ambiguous.")
    stats_md, _ = stats_markdown(data)
    stats_updated = original.split(STATS_START)[0] + STATS_START + "\n\n" + stats_md + "\n\n" + STATS_END + original.split(STATS_END)[1]
    original = stats_updated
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
    # Ignore timestamp-only changes when dispatch sees the same data and window.
    old_body = original.split(START)[1].split(END)[0]
    if (old_body.split("Last successful refresh on ")[0] == updated.split(START)[1].split("Last successful refresh on ")[0]
        and all((root / "assets" / (key + ".svg")).is_file()
                and (root / "assets" / (key + ".svg")).read_text() == value
                for key, value in figures.items())):
        return
    for key in FILES:
        path = root / "assets" / (key + ".svg")
        path.write_text(figures[key], encoding="utf-8")
    for key in ("profile-stats", "profile-stats-light"):
        (root / "assets" / (key + ".svg")).write_text(figures[key], encoding="utf-8")
    readme.write_text(updated, encoding="utf-8")


if __name__ == "__main__":
    install(json.load(sys.stdin))
