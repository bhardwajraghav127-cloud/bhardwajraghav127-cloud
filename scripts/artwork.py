"""Build the original circuit artwork. Only local inputs and the standard library."""

from html import escape
from pathlib import Path

from router import BOARD, shortest_path

ROOT = Path(__file__).resolve().parents[1]
CYAN, PALE, SOFT, PURPLE = "#42e8f5", "#f2f8ff", "#a8bfd3", "#978cff"
FONT = "Avenir Next,Arial,sans-serif"
MONO = "Menlo,Consolas,monospace"


def label(x, y, value, size, color=PALE, weight=600, mono=False, spacing=0):
    return (
        f'<text x="{x}" y="{y}" fill="{color}" font-family="{MONO if mono else FONT}" '
        f'font-size="{size}" font-weight="{weight}" letter-spacing="{spacing}">'
        f"{escape(str(value))}</text>"
    )


def line(d, color, width=1, opacity=1, extra=""):
    return (
        f'<path d="{d}" stroke="{color}" stroke-width="{width}" opacity="{opacity}" '
        f'fill="none" stroke-linejoin="round" stroke-linecap="round"{extra}/>'
    )


def dot(x, y, radius, color, opacity=1):
    return (
        f'<circle cx="{x}" cy="{y}" r="{radius}" fill="{color}" opacity="{opacity}"/>'
    )


def face(d, fill, edge="none", w=1):
    return f'<path d="{d}" fill="{fill}" stroke="{edge}" stroke-width="{w}" stroke-linejoin="round"/>'


def svg(title, desc, height, content, defs="", width=1000, radius=20):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="t d">
<title id="t">{escape(title)}</title>
<desc id="d">{escape(desc)}</desc>
<defs>
<linearGradient id="base" x2=".9" y2=".55"><stop stop-color="#07111f"/><stop offset="1" stop-color="#0c1a2b"/></linearGradient>
<linearGradient id="trace"><stop stop-color="#277baf"/><stop offset=".5" stop-color="#62fffd"/><stop offset="1" stop-color="#6687ff"/></linearGradient>
<radialGradient id="glow"><stop stop-color="#31f9ff" stop-opacity=".55"/><stop offset="1" stop-color="#07c8ff" stop-opacity="0"/></radialGradient>
<pattern id="dots" width="24" height="24" patternUnits="userSpaceOnUse"><circle cx="12" cy="12" r="1" fill="#67c7ec" opacity=".23"/></pattern>
<clipPath id="edge"><rect width="{width}" height="{height}" rx="{radius}"/></clipPath>
{defs}
</defs>
<g clip-path="url(#edge)">
<rect width="{width}" height="{height}" fill="url(#base)"/>
{content}
</g></svg>
'''


def pulse(route, delay):
    return (
        f'<path d="{route}" pathLength="100" fill="none" stroke="#b0ffff" stroke-width="3" '
        'stroke-linecap="round" stroke-dasharray="18 120" stroke-dashoffset="19">'
        f'<animate attributeName="stroke-dashoffset" values="19;-101" begin="{delay:.2f}s" '
        'dur="2.8s" repeatCount="1" fill="freeze"/></path>'
    )


def hero(motion=True):
    defs = """
<linearGradient id="glass" x1="0" x2=".85" y2="1"><stop stop-color="#236382"/><stop offset=".45" stop-color="#103652"/><stop offset="1" stop-color="#0c1a37"/></linearGradient>
<linearGradient id="metal" y2=".2"><stop stop-color="#0c223c"/><stop offset=".46" stop-color="#124966"/><stop offset=".5" stop-color="#2a7ba0"/><stop offset=".54" stop-color="#0a203e"/><stop offset="1" stop-color="#132453"/></linearGradient>
<linearGradient id="white" x2=".4" y2="1"><stop stop-color="#fff"/><stop offset="1" stop-color="#8fffff"/></linearGradient>
<radialGradient id="night"><stop stop-color="#104868"/><stop offset=".65" stop-color="#0a1d34"/><stop offset="1" stop-color="#07111f" stop-opacity="0"/></radialGradient>
"""
    parts = [
        '<ellipse cx="738" cy="192" rx="438" ry="385" fill="url(#night)"/>',
        '<rect x="0" width="1000" height="390" fill="url(#dots)" opacity=".55"/>',
    ]
    # Four families of etched tracks fan out from the corners of the package.
    for sx, sy in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
        parts.append(f'<g transform="translate(730 215) scale({sx} {sy})">')
        for i in range(10):
            x, y = 124 - i * 13, 12 + i * 7
            run = 68 + (i * 23 + (sy + sx) * 7) % 78
            bend = 50 if i in (0, 1, 2, 3, 4) else 0
            end = min(x + run + 50 + (i % 4) * 26, 273 if sx < 0 else 320)
            ey = round(y + run * 0.53, 1)
            route = f"M{x} {y}l{run} {round(run * 0.53, 1)}H{end}"
            if i in (1, 6):
                route += f"l{bend + 30} {round((bend + 30) * 0.53, 1)}"
            hue = [CYAN, "#4679ca", "#518aba", "#256386", "#417aa1"][i % 5]
            parts.append(line(route, hue, 1.4 if i % 3 else 2, 0.55 if i % 4 else 0.82))
            if i not in (1, 6):
                parts.extend([dot(end, ey, 3.7, hue, 0.8), dot(end, ey, 2, "#0c1a2b")])
            if i == 0 and motion:
                parts.append(pulse(route, (2 + sx - sy) * 0.14))
        parts.append("</g>")
    # Diagonal registration guides and small solder pads.
    for x, y in ((519, 51), (928, 315), (543, 319), (944, 57), (471, 192), (962, 171)):
        parts.append(line(f"M{x - 5} {y}h10m-5 -5v10", "#6eb6e4", 1.4, 0.7))
    parts.append(
        '<ellipse cx="730" cy="226" rx="235" ry="140" fill="url(#glow)" opacity=".65"/>'
    )
    # A stack of beveled square dies, drawn in oblique projection.
    for base, r, thick, color in (
        (236, 170, 12, "#1c6f98"),
        (209, 163, 13, "#1ccbe0"),
        (165, 155, 25, CYAN),
    ):
        h = round(r * 0.53)
        parts.append(f'<g transform="translate(730 {base})">')
        outline = f"M-9 {-h + 4}Q0 {-h - 1} 9 {-h + 4}L{r - 5} -5Q{r + 4} 0 {r - 5} 5L9 {h - 4}Q0 {h + 1} -9 {h - 4}L{-r + 5} 5Q{-r - 4} 0 {-r + 5} -5Z"
        rim = f"M{-r} 0L-9 {h - 4}Q0 {h + 1} 9 {h - 4}L{r} 0"
        parts.extend(
            [
                face(
                    rim
                    + f"v{thick}L9 {h + thick - 4}Q0 {h + thick + 1} -9 {h + thick - 4}L{-r} {thick}Z",
                    "url(#metal)",
                    color,
                ),
                face(outline, "url(#glass)", color, 2),
                f'<g transform="translate(0 {thick - 3})">'
                + line(rim, color, 2.5)
                + "</g>",
            ]
        )
        if base != 165:
            parts.append(f'<g transform="scale(.88)">{line(outline, color, 1.6)}</g>')
        for i in range(14, r - 8, 9):
            y = round(h - 0.53 * i + 3, 1)
            for side in (-1, 1):
                parts.append(line(f"M{i * side} {y}v{thick - 7}", color, 2, 0.72))
        parts.append("</g>")
    # Custom, continuous-stroke RS monogram inset into the top face.
    parts.append('<g transform="translate(730 165) scale(.91)">')
    parts.append(line(outline, "#67f9fc", 1.2, 0.65))
    parts.append('<g transform="matrix(.9 .477 -.9 .477 0 0)">')
    for i in range(-60, 61, 12):
        parts.append(
            line(f"M{i} -77v14M{i} 63v14M-77 {i}h14M63 {i}h14", "#5aa2c2", 1, 0.6)
        )
    parts.append("</g></g>")
    parts.append('<g transform="matrix(1 .53 -1 .53 727 165)">')
    mark = "M-49 28V-28H-13L-5 -20V-8L-13 0H-49M-29 0L-5 28M54 -28H19L11 -20V-8L19 0H46L54 8V20L46 28H10"
    parts.extend([line(mark, CYAN, 21, 0.12), line(mark, "url(#white)", 10), "</g>"])
    # The same signal glyph closes the README.
    parts += [
        line("M60 69H88L100 57H137M76 81H104L116 69H157", CYAN, 3),
        dot(60, 69, 4, CYAN),
        dot(157, 69, 4, CYAN),
        label(61, 116, "COMPUTER SCIENCE & ENGINEERING", 17, CYAN, 600, True, .9),
        label(54, 194, "Raghav", 94, PALE, 700, spacing=-4),
        label(54, 272, "Sharma", 94, PALE, 700, spacing=-4),
        label(61, 320, "Computer Science Undergraduate", 24, "#b2ccdf", 500),
        label(61, 354, "Full-Stack Development · DSA · AI Reliability", 19, CYAN, 500),
    ]
    return svg(
        "Raghav Sharma",
        "Computer Science & Engineering. A layered RS processor connects to four groups of signal tracks.",
        390,
        "".join(parts),
        defs,
    )


def project(kind):
    trace = kind == "router"
    title = "Trace router" if trace else "Activity renderer"
    sub = "Python  /  Grid search" if trace else "GraphQL  /  Python  /  SVG"
    items = [
        '<rect x="480" width="520" height="208" fill="url(#dots)"/>',
        label(46, 98, title, 51, PALE, 700, spacing=-1.5),
        label(48, 148, sub, 27, CYAN if trace else "#b8afff", 500, True),
    ]
    if trace:
        path = shortest_path(BOARD)
        for y, row in enumerate(BOARD):
            for x, c in enumerate(row):
                xx, yy = 570 + x * 23, 31 + y * 20
                if c == "#":
                    items.append(
                        f'<rect x="{xx - 8}" y="{yy - 7}" width="16" height="14" rx="3" fill="#35516b"/>'
                    )
                else:
                    items.append(dot(xx, yy, 2.5, "#52728f"))
        items.append(
            line(
                "M" + " ".join(f"{570 + x * 23} {31 + y * 20}" for x, y in path),
                CYAN,
                5,
            )
        )
        for x, y in (path[0], path[-1]):
            xx, yy = 570 + x * 23, 31 + y * 20
            items += [
                dot(xx, yy, 21, "url(#glow)"),
                dot(xx, yy, 10, CYAN),
                dot(xx, yy, 5, "#0c2137"),
            ]
        desc = f"The shortest route on this grid takes {len(path) - 1} moves."
    else:
        for i in range(3):
            y = 57 + 46 * i
            items.append(
                line(f"M553 {y}H615L{661 if i != 1 else 615} 103H753", "#4fa7ca", 2)
            )
            items.append(dot(553, y, 8, "#60e6ff"))
            items.append(dot(553, y, 4, "#0c2137"))
        items.append(face("M671 103L722 52L773 103L722 154Z", "#102d4d", PURPLE, 3))
        items.append(line("M705 103l12 12 24 -25", "#c4bfff", 5))
        for i in range(-1, 2):
            y = 103 + i * 46
            items.append(line(f"M773 103H790L{790 + abs(i) * 46} {y}H850", PURPLE, 2))
            items.append(
                f'<rect x="850" y="{y - 16}" width="92" height="32" rx="7" fill="#253959" stroke="#9c92ff" stroke-width="2"/>'
            )
            items.append(line(f"M862 {y}h{(i + 2) * 15 + 12}", "#9b94f9", 4))
        desc = (
            "Public observations pass through validation before they become graphics."
        )
    return svg(title, desc, 208, "".join(items))


def flagship(kind):
    """Draw a conceptual illustration from the public project description."""
    if kind == "code-helper":
        nodes = [(132, "Local files"), (500, "Python CLI"), (868, "Gemini review")]
        parts = [
            '<rect width="1000" height="400" fill="url(#dots)" opacity=".46"/>',
            '<ellipse cx="500" cy="175" rx="415" ry="210" fill="url(#glow)" opacity=".41"/>',
            line("M216 170H308l22 -22h66m207 0h66l22 22h92", "#2c658e", 2),
            line("M216 190H401m198 0h185", "url(#trace)", 3),
            line("M216 210H308l22 22h66m207 0h66l22 -22h92", "#2c658e", 2),
        ]
        for x in (308, 692):
            parts.extend([dot(x, 190, 17, "url(#glow)"), dot(x, 190, 5, CYAN)])
        for x, name in nodes:
            parts.append(
                f'<rect x="{x-87}" y="108" width="174" height="160" rx="13" fill="#0c1c30" stroke="#316485" stroke-width="2"/>'
            )
            parts.append(f'<g transform="translate({x} 0)">')
            parts.append(line("M-86 151H86", "#284968"))
            for pad in (-63, -45, -27):
                parts.append(dot(pad, 129, 4, CYAN if pad == -63 else "#6483a6"))
            if x == 132:
                parts += [
                    face("M-55 221v-45h27l11 12h68v33Z", "#173c51", "#56a7cd", 2),
                    line("M-53 222l15-24h92l-11 24Z", CYAN, 2),
                ]
            elif x == 500:
                parts += [line("M-49 174l19 16-19 16m39 1h44", CYAN, 4)]
            else:
                parts += [
                    line("M-58 178l6 6 12-13m-18 30 6 6 12-13m-18 30 6 6 12-13", "#afa7ff", 3),
                    line("M-25 177h70m-70 23h58m-58 23h73", "#6483a6", 3),
                ]
            parts.append("</g>")
            parts.append(
                f'<g transform="translate({x} 0)" text-anchor="middle">'
                + label(0, 321, name, 30, PALE, 600)
                + "</g>"
            )
        return svg(kind, "Local code analysis and Gemini-assisted review, illustrated conceptually.", 400, "".join(parts))

    parts = [
        '<rect width="1000" height="400" fill="url(#dots)" opacity=".62"/>',
        '<ellipse cx="620" cy="194" rx="452" ry="234" fill="url(#glow)" opacity=".36"/>',
        '<g transform="translate(448 -106) rotate(19) skewX(-21)">',
    ]
    for row in range(8):
        for col in range(8):
            x, y = 34 + col * 91, 26 + row * 80
            fill = ("#172e49", "#15364c", "#132840", "#20344f")[(row + 3 * col) % 4]
            parts.append(
                f'<rect x="{x}" y="{y}" width="71" height="58" rx="6" fill="{fill}" stroke="#294968"/>'
            )
            for step in (13, 41):
                parts.append(
                    f'<rect x="{x + step}" y="{y + 10}" width="17" height="36" rx="3" fill="#214663" opacity=".63"/>'
                )
    for row in range(8):
        y = 15 + row * 80
        parts.append(line(f"M15 {y}h788", "#416587", 2))
    for col in range(8):
        x = 24 + col * 91
        parts.append(line(f"M{x} 15v600", "#416587", 2))
    route = "M115 335h91v-80h182v-160h182"
    parts.extend(
        [
            line("M24 335h91v-160h273m-182 80v160h273v-160h182", "#aa9aff", 3, .74, ' stroke-dasharray="6 9"'),
            line(route, "#1685ae", 14, .34),
            line(route, CYAN, 5),
            dot(115, 335, 11, CYAN),
            dot(570, 95, 11, CYAN),
            dot(115, 335, 5, "#0b1c2b"),
            dot(570, 95, 5, "#0b1c2b"),
            "</g>",
            '<rect x="46" y="81" width="278" height="237" rx="13" fill="#0a182a" stroke="#31506f" stroke-width="2"/>',
        ]
    )
    for i, (term, color) in enumerate(
        (("Road routing", CYAN), ("Traffic simulation", "#a99aff"), ("Fleet optimization", "#70a2f5"))
    ):
        y = 139 + i * 66
        parts += [dot(74, y - 7, 5, color), label(95, y, term, 24, PALE, 600)]
        if i < 2:
            parts.append(line(f"M69 {y + 24}H301", "#284667"))
    return svg(
        "PathForge AI",
        "Concept map showing connected streets, one highlighted route, and alternative paths.",
        400,
        "".join(parts),
    )


def footer():
    return svg(
        "End of profile",
        "Two traces meet at a small signal.",
        64,
        line("M0 27H448L464 43H490L512 21H533L549 37H1000", "url(#trace)", 2)
        + line("M0 37H443L459 53H494L516 31H529L545 47H1000", "#205379", 1.4)
        + dot(490, 43, 4, CYAN)
        + dot(512, 21, 4, CYAN),
        radius=12,
    )


if __name__ == "__main__":
    for file, data in {
        "hero": hero(),
        "hero-still": hero(False),
        "router": project("router"),
        "renderer": project("renderer"),
        "code-helper": flagship("code-helper"),
        "pathforge-ai": flagship("pathforge-ai"),
        "footer": footer(),
    }.items():
        (ROOT / "assets" / (file + ".svg")).write_text(data, encoding="utf-8")
