#!/usr/bin/env python3
"""Generate the GitHub profile hero banner: an isometric work loop.

A single rounded band on the isometric ground plane carries four work blocks
around a continuous loop. The drawing uses the engineering-sheet palette
(warm paper / ink / sand) and ships in two themes (light, dark) and two
languages (EN, PT).

Everything is one self-contained SVG: the motion is plain CSS (offset-path)
inside the file, so it runs when GitHub serves the image through an <img>.
No scripts, no external fonts, no external requests. Under
prefers-reduced-motion the blocks rest at four positions along the loop and
the drawing still reads as a complete sheet.

Usage: python3 banner-gen.py [output-dir]
"""

import math
import os
import sys

W, H = 1200, 400
COS30 = math.sqrt(3) / 2
FY = 0.55

# Scene ------------------------------------------------------------------------
CX, CY = 858, 240           # canvas position of the loop centre
AX, AY, R = 172, 100, 54    # centreline half extents and corner radius (model)
BAND = 13                   # half width of the track band (model units)
TH = 8                      # board thickness, screen px
BLK = 12                    # block half footprint (model units)
BLK_H = 12                  # block height, screen px
N_BLOCKS = 4
DUR = 16.0                  # seconds per full loop
N_TICKS = 18

SERIF = "'Rockwell', 'Roboto Slab', 'SuperClarendon', Georgia, 'Times New Roman', serif"
SANS = "'Helvetica Neue', Helvetica, Arial, sans-serif"
MONO = "'Martian Mono', ui-monospace, 'SF Mono', Menlo, Consolas, 'Liberation Mono', monospace"

THEMES = {
    "light": {
        "bg": "#F2EDE4", "ink": "#14181C", "ink_soft": "#4A4640",
        "muted": "#565046", "border": "#D7CFC1", "line": "#14181C",
        "board_top": "#FBF8F1", "board_side": "#D9D0C1", "board_edge": "#14181C",
        "tick": "#8C8474",
        "blk_top": "#FFFFFF", "blk_left": "#C8AB80", "blk_right": "#96794E",
        "accent": "#B99C73", "accent_strong": "#644C29",
        "shadow": "#14181C", "shadow_op": "0.15",
    },
    "dark": {
        "bg": "#14181C", "ink": "#EDE6D8", "ink_soft": "#C6BEAF",
        "muted": "#B3AB9D", "border": "#2C3339", "line": "#D6CDBD",
        "board_top": "#1C262E", "board_side": "#0D1216", "board_edge": "#D6CDBD",
        "tick": "#55616A",
        "blk_top": "#E9D8B8", "blk_left": "#C3A97F", "blk_right": "#8E7B5C",
        "accent": "#CDB38A", "accent_strong": "#DCC49E",
        "shadow": "#000000", "shadow_op": "0.42",
    },
}

COPY = {
    "en": {
        "lang": "en", "file": "banner-en.svg",
        "title": "Leandro Fernandes — Full-Stack Developer",
        "desc": ("An engineering-sheet banner: an isometric conveyor loop with "
                 "four work blocks moving around the track. Leandro Fernandes, "
                 "Full-Stack Developer, Contagem, MG, Brazil — systems end to "
                 "end, planned, built, verified and documented with AI agents."),
        "overline": "FULL-STACK DEVELOPER  ·  CONTAGEM, MG, BRAZIL",
        "name1": "Leandro", "name2": "Fernandes",
        "tag1": "Systems end to end — planned, built,",
        "tag2": "verified and documented with AI agents.",
        "foot": "PHP · PYTHON · TYPESCRIPT · ORACLE · CLAUDE CODE",
        "fig": "FIG. 01 · THE LOOP",
        "sheet": "LF · SHEET 01/01 · 2026",
    },
    "pt": {
        "lang": "pt-BR", "file": "banner-pt.svg",
        "title": "Leandro Fernandes — Desenvolvedor Full-Stack",
        "desc": ("Banner em prancha de desenho técnico: um loop isométrico com "
                 "quatro blocos de trabalho percorrendo a esteira. Leandro "
                 "Fernandes, Desenvolvedor Full-Stack, Contagem, MG, Brasil — "
                 "sistemas de ponta a ponta, planejados, construídos, "
                 "verificados e documentados com agentes de IA."),
        "overline": "DESENVOLVEDOR FULL-STACK  ·  CONTAGEM, MG, BRASIL",
        "name1": "Leandro", "name2": "Fernandes",
        "tag1": "Sistemas de ponta a ponta — planejados,",
        "tag2": "construídos, verificados e documentados com IA.",
        "foot": "PHP · PYTHON · TYPESCRIPT · ORACLE · CLAUDE CODE",
        "fig": "FIG. 01 · O LOOP",
        "sheet": "LF · PRANCHA 01/01 · 2026",
    },
}


# Geometry ---------------------------------------------------------------------
def P(x, y, z=0.0):
    """Isometric projection onto the sheet."""
    return CX + (x - y) * COS30, CY + (x + y) * 0.5 * FY - z


def P0(x, y, z=0.0):
    """Isometric projection around a local origin (for moving blocks)."""
    return (x - y) * COS30, (x + y) * 0.5 * FY - z


def rr_points(ax, ay, r, seg=10):
    """Rounded-rectangle perimeter sampled clockwise, starting at top-right."""
    pts = []
    corners = [
        (ax - r, -(ay - r), 270),
        (ax - r, ay - r, 0),
        (-(ax - r), ay - r, 90),
        (-(ax - r), -(ay - r), 180),
    ]
    for cx, cy, a0 in corners:
        for k in range(seg + 1):
            a = math.radians(a0 + 90.0 * k / seg)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def proj_path(points, z=0.0, close=True):
    out = []
    for i, (x, y) in enumerate(points):
        sx, sy = P(x, y, z)
        out.append(f"{'M' if i == 0 else 'L'}{sx:.1f},{sy:.1f}")
    if close:
        out.append("Z")
    return " ".join(out)


def local_poly(points, cls):
    pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in (P0(*p) for p in points))
    return f'<polygon class="{cls}" points="{pts}"/>'


# Track ornaments --------------------------------------------------------------
def centre_samples(points, count):
    """Points and tangents at equal arc-length steps around a closed polyline."""
    n = len(points)
    seg_len = [math.dist(points[i], points[(i + 1) % n]) for i in range(n)]
    total = sum(seg_len)
    result = []
    for k in range(count):
        target = total * k / count
        acc = 0.0
        for i, ln in enumerate(seg_len):
            if acc + ln >= target:
                t = (target - acc) / ln if ln else 0.0
                a, b = points[i], points[(i + 1) % n]
                px = a[0] + (b[0] - a[0]) * t
                py = a[1] + (b[1] - a[1]) * t
                tx, ty = b[0] - a[0], b[1] - a[1]
                norm = math.hypot(tx, ty) or 1.0
                result.append(((px, py), (tx / norm, ty / norm)))
                break
            acc += ln
    return result


def ticks_path(points, count, half):
    parts = []
    for (px, py), (tx, ty) in centre_samples(points, count):
        nx, ny = -ty, tx
        ax, ay = P(px - nx * half, py - ny * half)
        bx, by = P(px + nx * half, py + ny * half)
        parts.append(f"M{ax:.1f},{ay:.1f} L{bx:.1f},{by:.1f}")
    return " ".join(parts)


def block_polygons():
    h, z = BLK, BLK_H
    sh = [(-h - 2.2, -h - 2.2, -4.5), (h + 2.2, -h - 2.2, -4.5),
          (h + 2.2, h + 2.2, -4.5), (-h - 2.2, h + 2.2, -4.5)]
    top = [(-h, -h, z), (h, -h, z), (h, h, z), (-h, h, z)]
    left = [(-h, h, z), (h, h, z), (h, h, 0), (-h, h, 0)]
    right = [(h, -h, z), (h, h, z), (h, h, 0), (h, -h, 0)]
    return (local_poly(sh, "blk-sh") + local_poly(left, "blk-l")
            + local_poly(right, "blk-r") + local_poly(top, "blk-t"))


def direction_marks(points):
    """Chevrons on the projected centreline showing the clockwise flow."""
    pts = [P(x, y) for x, y in points]
    n = len(pts)
    lens = [math.dist(pts[i], pts[(i + 1) % n]) for i in range(n)]
    total = sum(lens)
    out = []
    for frac in (0.12, 0.37, 0.62, 0.87):
        target = total * frac
        acc = 0.0
        for i, ln in enumerate(lens):
            if acc + ln >= target:
                t = (target - acc) / ln
                a, b = pts[i], pts[(i + 1) % n]
                px = a[0] + (b[0] - a[0]) * t
                py = a[1] + (b[1] - a[1]) * t
                tx, ty = b[0] - a[0], b[1] - a[1]
                norm = math.hypot(tx, ty) or 1.0
                tx, ty = tx / norm, ty / norm
                nx, ny = -ty, tx
                ah, side = 4.8, 4.4
                ax, ay = px + tx * ah, py + ty * ah
                w1x, w1y = px - tx * ah + nx * side, py - ty * ah + ny * side
                w2x, w2y = px - tx * ah - nx * side, py - ty * ah - ny * side
                out.append(f"M{w1x:.1f},{w1y:.1f} L{ax:.1f},{ay:.1f} L{w2x:.1f},{w2y:.1f}")
                break
            acc += ln
    return " ".join(out)


# CSS --------------------------------------------------------------------------
def build_css(path_d):
    return f"""
    .overline{{font-family:{SANS};font-size:13px;font-weight:700;letter-spacing:2.4px;fill:var(--accent-strong)}}
    .name{{font-family:{SERIF};font-weight:700;font-size:86px;fill:var(--ink)}}
    .tagline{{font-family:{SANS};font-size:20px;fill:var(--ink-soft)}}
    .foot{{font-family:{MONO};font-size:13px;letter-spacing:.3px;fill:var(--muted)}}
    .sheet{{font-family:{MONO};font-size:11.5px;letter-spacing:1.4px;fill:var(--muted)}}
    .fig{{font-family:{MONO};font-size:11.5px;letter-spacing:1.8px;fill:var(--muted);text-anchor:middle}}
    .arrow{{fill:none;stroke:var(--accent-strong);stroke-width:2.1;stroke-linecap:round;stroke-linejoin:round}}
    .blk-sh{{fill:var(--shadow);opacity:var(--shadow-op)}}
    .frame{{fill:none;stroke:var(--border);stroke-width:1}}
    .rule{{stroke:var(--ink);stroke-opacity:.28;stroke-width:1;fill:none}}
    .band-top{{fill:var(--board-top);stroke:var(--board-edge);stroke-width:1.6;stroke-linejoin:round}}
    .band-side{{fill:var(--board-side);stroke:var(--board-edge);stroke-width:1.6;stroke-linejoin:round}}
    .tick{{fill:none;stroke:var(--tick);stroke-width:1;stroke-opacity:.55;stroke-linecap:round}}
    .rail{{fill:none;stroke:var(--line);stroke-opacity:.32;stroke-width:1.6}}
    .flow{{fill:none;stroke:var(--accent-strong);stroke-width:2;stroke-linecap:round;stroke-dasharray:3 15;animation:flow 1.8s linear infinite}}
    .blk-l{{fill:var(--blk-left);stroke:var(--board-edge);stroke-width:1.2;stroke-linejoin:round}}
    .blk-r{{fill:var(--blk-right);stroke:var(--board-edge);stroke-width:1.2;stroke-linejoin:round}}
    .blk-t{{fill:var(--blk-top);stroke:var(--board-edge);stroke-width:1.2;stroke-linejoin:round}}
    .blk{{offset-path:path("{path_d}");offset-rotate:0deg;animation:walk {DUR}s linear infinite}}
    .blk{{offset-distance:0%}}
    .b2{{animation-delay:-{DUR / N_BLOCKS:.2f}s;offset-distance:25%}}
    .b3{{animation-delay:-{DUR * 2 / N_BLOCKS:.2f}s;offset-distance:50%}}
    .b4{{animation-delay:-{DUR * 3 / N_BLOCKS:.2f}s;offset-distance:75%}}
    @keyframes flow{{to{{stroke-dashoffset:-36}}}}
    @keyframes walk{{from{{offset-distance:0%}}to{{offset-distance:100%}}}}
    @media (prefers-reduced-motion:reduce){{
      *{{animation:none!important}}
    }}
    """


# Page -------------------------------------------------------------------------
def build(lang, theme_name):
    c = COPY[lang]
    p = THEMES[theme_name]

    centre = rr_points(AX, AY, R, seg=12)
    centre_d = proj_path(centre)

    outer = rr_points(AX + BAND, AY + BAND, R + BAND, seg=10)
    inner = rr_points(AX - BAND, AY - BAND, R - BAND, seg=10)
    band_d = proj_path(outer) + " " + proj_path(inner)
    tick_d = ticks_path(centre, N_TICKS, BAND * 0.96)

    css = ":root{" + ";".join(
        "--" + k.replace("_", "-") + ":" + v for k, v in p.items()
    ) + "}\n" + build_css(centre_d)

    blocks = "".join(
        f'<g class="blk b{i}">{block_polygons()}</g>' for i in range(1, N_BLOCKS + 1)
    )

    body = f"""<g clip-path="url(#bn-clip)">
<rect width="{W}" height="{H}" fill="var(--bg)"/>
<rect class="frame" x="20" y="20" width="{W - 40}" height="{H - 40}" rx="6"/>

<text class="sheet" x="{W - 48}" y="52" text-anchor="end">{c["sheet"]}</text>

<text class="overline" x="64" y="98">{c["overline"]}</text>
<text class="name" x="60" y="190">{c["name1"]}</text>
<text class="name" x="60" y="264">{c["name2"]}</text>
<rect x="64" y="282" width="54" height="4" fill="var(--accent)"/>
<line class="rule" x1="130" y1="284" x2="520" y2="284"/>
<text class="tagline" x="64" y="318">{c["tag1"]}</text>
<text class="tagline" x="64" y="344">{c["tag2"]}</text>
<text class="foot" x="64" y="374">{c["foot"]}</text>

<path class="band-side" d="{band_d}" fill-rule="evenodd" transform="translate(0,{TH})"/>
<path class="band-top" d="{band_d}" fill-rule="evenodd"/>
<path class="tick" d="{tick_d}"/>
<path class="rail" d="{centre_d}"/>
<path class="flow" d="{centre_d}"/>
<path class="arrow" d="{direction_marks(centre)}"/>
{blocks}
<text class="fig" x="{CX}" y="{CY + 4}">{c["fig"]}</text>
</g>"""

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="bn-t bn-d" lang="{c["lang"]}">
<title id="bn-t">{c["title"]}</title>
<desc id="bn-d">{c["desc"]}</desc>
<style><![CDATA[
{css}
]]></style>
<defs>
<clipPath id="bn-clip"><rect width="{W}" height="{H}" rx="16"/></clipPath>
</defs>
{body}
</svg>
"""
    for key, val in p.items():
        svg = svg.replace("var(--" + key.replace("_", "-") + ")", val)
    return svg


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))
    os.makedirs(out, exist_ok=True)
    targets = [("en", "light", "banner-en.svg"), ("pt", "light", "banner-pt.svg"),
               ("en", "dark", "banner-en-dark.svg"), ("pt", "dark", "banner-pt-dark.svg")]
    for lang, theme, name in targets:
        path = os.path.join(out, name)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(build(lang, theme))
        print("wrote", path, os.path.getsize(path), "bytes")


if __name__ == "__main__":
    main()
