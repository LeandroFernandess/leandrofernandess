#!/usr/bin/env python3
"""Generate the GitHub profile README banners.

The banner is drawn as an engineering sheet: an exploded isometric view of a
three-layer system (data, logic, interface), each part carrying its own
numbered callout, the name set in a display serif and a short stack line. It
is drawn in two themes (paper for light mode, ink for dark mode) and two
languages (EN, PT).

Every SVG is self-contained: the animation is plain CSS inside the file, so it
runs when GitHub serves the image through an <img> tag. The first and last
frames are the exploded view (the most informative state, also used when
prefers-reduced-motion is on); one cycle closes the stack, sends a request
through the three layers and pulls the view apart again.

Usage: python3 banner-gen.py [output-dir]
"""

import os
import sys

W, H = 1200, 400
COS30 = 3 ** 0.5 / 2
FY = 0.55                     # depth foreshortening: flatter plates, clearer stack

# Isometric scene ---------------------------------------------------------------
CX, CY = 404, 305            # scene origin on the sheet
HX, HY, T = 102, 74, 15      # slab half extents (x, y) and thickness (z)
Z1, Z2 = 26, 52              # assembled heights of the logic and interface slabs
X1, X2 = 104, 208             # exploded heights
LIFT1, LIFT2 = X1 - Z1, X2 - Z2

LOOP = 14.0                  # seconds of one full cycle (starts and ends exploded)
T_L1, T_L1E = 0.9, 2.0       # logic slab drops into place
T_L2, T_L2E = 1.5, 2.6       # interface slab drops into place
T_GUIDE_OFF, T_GUIDE_ON = 1.0, 2.8
T_FLOW0, T_HOP1, T_HOP2 = 5.4, 6.5, 7.5   # packet appears; arrives at logic; interface
T_FLOW_END = 8.3
T_UP1, T_UP1E = 9.7, 10.9    # explode again
T_UP2, T_UP2E = 9.8, 11.0

SERIF = "'Rockwell', 'Roboto Slab', 'SuperClarendon', Georgia, 'Times New Roman', serif"
SANS = "'Helvetica Neue', Helvetica, Arial, sans-serif"
MONO = "'Martian Mono', ui-monospace, 'SF Mono', Menlo, Consolas, 'Liberation Mono', monospace"

THEMES = {
    "light": {
        "bg": "#F2EDE4", "ink": "#14181C", "ink_soft": "#4A4640",
        "muted": "#565046", "border": "#D7CFC1", "grid": "#E1D9CC", "line": "#14181C",
        "top": "#FFFFFF", "left": "#E8E0D3", "right": "#D5CAB8",
        "accent": "#B99C73", "accent_strong": "#644C29",
        "balloon_fill": "#14181C", "balloon_text": "#F2EDE4",
    },
    "dark": {
        "bg": "#14181C", "ink": "#EDE6D8", "ink_soft": "#C6BEAF",
        "muted": "#B3AB9D", "border": "#2C3339", "grid": "#2A333B", "line": "#D6CDBD",
        "top": "#29333B", "left": "#1D262D", "right": "#151C22",
        "accent": "#CDB38A", "accent_strong": "#DCC49E",
        "balloon_fill": "#CDB38A", "balloon_text": "#14181C",
    },
}

COPY = {
    "en": {
        "lang": "en", "file": "banner-en.svg",
        "title": "Leandro Fernandes — Full-Stack Developer",
        "desc": ("An engineering drawing sheet. In the exploded isometric view, a "
                 "three-layer system floats apart: data (Oracle, SQL), logic "
                 "(PHP, Python, Node) and interface (React, TypeScript). Leandro "
                 "Fernandes, Full-Stack Developer, Contagem, MG, Brazil."),
        "overline": "FULL-STACK DEVELOPER  ·  CONTAGEM, MG, BRAZIL",
        "name1": "Leandro", "name2": "Fernandes",
        "tag1": "I build internal systems end to end —",
        "tag2": "database, backend, interface and documentation.",
        "foot": "Systems, data and automation at CNH Industrial since 2020",
        "rows": [("01", "DATA", "Oracle · SQL"),
                 ("02", "LOGIC", "PHP · Python · Node"),
                 ("03", "INTERFACE", "React · TypeScript")],
        "sheet": "LF · SHEET 01/01 · 2026",
    },
    "pt": {
        "lang": "pt-BR", "file": "banner-pt.svg",
        "title": "Leandro Fernandes — Desenvolvedor Full-Stack",
        "desc": ("Prancha de desenho técnico. Na vista isométrica explodida, um "
                 "sistema de três camadas se separa: dados (Oracle, SQL), lógica "
                 "(PHP, Python, Node) e interface (React, TypeScript). Leandro "
                 "Fernandes, Desenvolvedor Full-Stack, Contagem, MG, Brasil."),
        "overline": "DESENVOLVEDOR FULL-STACK  ·  CONTAGEM, MG, BRASIL",
        "name1": "Leandro", "name2": "Fernandes",
        "tag1": "Construo sistemas internos de ponta a ponta —",
        "tag2": "do banco de dados à interface e à documentação.",
        "foot": "Sistemas, dados e automação na CNH Industrial desde 2020",
        "rows": [("01", "DADOS", "Oracle · SQL"),
                 ("02", "LÓGICA", "PHP · Python · Node"),
                 ("03", "INTERFACE", "React · TypeScript")],
        "sheet": "LF · PRANCHA 01/01 · 2026",
    },
}


# Geometry --------------------------------------------------------------------
def P(x, y, z=0.0):
    """Isometric projection: X = (x - y)·cos30, Y = (x + y)/2 - z."""
    return CX + (x - y) * COS30, CY + (x + y) * 0.5 * FY - z


def pts(points):
    return " ".join(f"{X:.1f},{Y:.1f}" for X, Y in points)


def line3(a, b, cls):
    (x1, y1), (x2, y2) = P(*a), P(*b)
    return f'<line class="{cls}" x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}"/>'


def poly3(points, cls, fill):
    return f'<polygon class="{cls}" points="{pts([P(*p) for p in points])}" fill="{fill}"/>'


def outline3(points, cls):
    return f'<polygon class="{cls}" points="{pts([P(*p) for p in points])}"/>'


def slab(x0, x1, y0, y1, z0, z1):
    """A slab drawn as its three visible faces: left (y1), right (x1), top."""
    top = [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
    left = [(x0, y1, z1), (x1, y1, z1), (x1, y1, z0), (x0, y1, z0)]
    right = [(x1, y0, z1), (x1, y1, z1), (x1, y1, z0), (x1, y0, z0)]
    return (f'<polygon class="face-l" points="{pts([P(*p) for p in left])}"/>'
            f'<polygon class="face-r" points="{pts([P(*p) for p in right])}"/>'
            f'<polygon class="face-t" points="{pts([P(*p) for p in top])}"/>')


# Top-face ornaments, drawn in model space so they lie on the slab ------------
def ornament_data(z=T):
    x0, x1, y0, y1 = -74, 74, -48, 48
    cw, rh = (x1 - x0) / 4, (y1 - y0) / 3
    out = [poly3([(x0, y0, z), (x1, y0, z), (x1, y0 + rh, z), (x0, y0 + rh, z)], "orn-fill", "var(--line)"),
           poly3([(x0 + 2 * cw, y0 + rh, z), (x0 + 3 * cw, y0 + rh, z),
                  (x0 + 3 * cw, y0 + 2 * rh, z), (x0 + 2 * cw, y0 + 2 * rh, z)], "orn-accent", "var(--accent)")]
    for i in (1, 2, 3):
        out.append(line3((x0 + i * cw, y0, z), (x0 + i * cw, y1, z), "orn-line"))
    for j in (1, 2):
        out.append(line3((x0, y0 + j * rh, z), (x1, y0 + j * rh, z), "orn-line"))
    out.append(outline3([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], "orn-line"))
    return "".join(out)


def ornament_logic(z=T):
    """A code bracket stamped on the top face, inside an in-plane frame."""
    out = [outline3([(-50, -40, z), (50, -40, z), (50, 40, z), (-50, 40, z)], "orn-line")]
    cx, cy = P(0, 0, z)
    out.append(f'<text class="orn-glyph" x="{cx:.1f}" y="{cy + 7.5:.1f}" text-anchor="middle">&lt;/&gt;</text>')
    return "".join(out)


def ornament_ui(z=T):
    out = [outline3([(-66, -46, z), (66, -46, z), (66, 42, z), (-66, 42, z)], "orn-line"),
           line3((-66, -26, z), (66, -26, z), "orn-line")]
    for dx in (-54, -46, -38):
        cx, cy = P(dx, -36, z)
        out.append(f'<ellipse class="orn-dot" cx="{cx:.1f}" cy="{cy:.1f}" rx="2.2" ry="1.5"/>')
    out.append(line3((-54, -10, z), (6, -10, z), "orn-line"))
    out.append(line3((-54, 2, z), (-14, 2, z), "orn-line"))
    out.append(line3((-54, 14, z), (16, 14, z), "orn-line"))
    out.append(poly3([(24, 16, z), (52, 16, z), (52, 32, z), (24, 32, z)], "orn-accent", "var(--accent)"))
    return "".join(out)


def balloon(cx, cy, num, r=12):
    return (f'<circle class="balloon" cx="{cx:.1f}" cy="{cy:.1f}" r="{r}"/>'
            f'<text class="balloon-num" x="{cx:.1f}" y="{cy + 4.2:.1f}" text-anchor="middle">{num}</text>')


def layer(z, lift_cls, ornament, callout, i):
    """One layer of the exploded view: slab, ornament, rim, callout and leader."""
    lx = CX - (HX + HY) * COS30               # leftmost corner of the top face
    by = CY - (HX - HY) * 0.5 * FY - T        # its y on the sheet
    top = [(p, q, T) for p, q in ((-HX, -HY), (HX, -HY), (HX, HY), (-HX, HY))]
    body = (slab(-HX, HX, -HY, HY, 0, T) + ornament
            + f'<polygon class="rim rim-{i}" points="{pts([P(*p) for p in top])}"/>'
            + f'<g class="callout callout-{i}">'
              + f'<line class="leader" x1="{lx - 30:.1f}" y1="{by:.1f}" x2="{lx - 3:.1f}" y2="{by:.1f}"/>'
              + f'<circle class="leader-dot" cx="{lx - 1.5:.1f}" cy="{by:.1f}" r="2.3"/>'
              + balloon(56, by, callout[0], 13)
              + f'<text class="co-name" x="80" y="{by + 1:.1f}">{callout[1]}</text>'
              + f'<text class="co-tech" x="80" y="{by + 19:.1f}">{callout[2]}</text>'
              + "</g>")
    return f'<g transform="translate(0,{-z})"><g class="lift {lift_cls}">{body}</g></g>'


# CSS -------------------------------------------------------------------------
def kf(name, stops):
    frame = []
    for t, decl in stops:
        p = 0 if t <= 0 else 100 if t >= LOOP else round(t / LOOP * 100, 3)
        frame.append(f"{p:g}%{{{decl}}}")
    return f"@keyframes {name}{{{''.join(frame)}}}"


def window_kf(name, windows, peak="1"):
    """Opacity windows: fade in at the start of each window, out at the end."""
    stops = {0: "opacity:0"}
    for a, b in windows:
        stops[round(a - 0.18, 3)] = "opacity:0"
        stops[round(a, 3)] = f"opacity:{peak}"
        stops[round(b, 3)] = f"opacity:{peak}"
        stops[round(b + 0.22, 3)] = "opacity:0"
    stops[LOOP] = "opacity:0"
    return kf(name, sorted(stops.items()))


def ring_kf(name, t):
    return kf(name, [
        (0, "opacity:0;transform:scale(.55)"),
        (t - 0.02, "opacity:0;transform:scale(.55)"),
        (t + 0.04, "opacity:.9;transform:scale(.6)"),
        (t + 0.55, "opacity:0;transform:scale(2.1)"),
        (LOOP, "opacity:0;transform:scale(.55)"),
    ])


def build_css():
    return f"""
    .overline{{font-family:{SANS};font-size:13px;font-weight:700;letter-spacing:2.4px;fill:var(--accent-strong)}}
    .name{{font-family:{SERIF};font-weight:700;font-size:86px;fill:var(--ink)}}
    .tagline{{font-family:{SANS};font-size:21px;fill:var(--ink-soft)}}
    .foot{{font-family:{MONO};font-size:13px;letter-spacing:.2px;fill:var(--muted)}}
    .sheet{{font-family:{MONO};font-size:11px;letter-spacing:1.4px;fill:var(--muted)}}
    .co-name{{font-family:{MONO};font-size:17px;font-weight:700;letter-spacing:1.4px;fill:var(--ink)}}
    .co-tech{{font-family:{SANS};font-size:13px;fill:var(--ink-soft)}}
    .balloon{{fill:var(--balloon-fill)}}
    .balloon-num{{font-family:{MONO};font-size:11.5px;font-weight:700;fill:var(--balloon-text)}}
    .face-l{{fill:var(--left);stroke:var(--line);stroke-width:1.8;stroke-linejoin:round}}
    .face-r{{fill:var(--right);stroke:var(--line);stroke-width:1.8;stroke-linejoin:round}}
    .face-t{{fill:var(--top);stroke:var(--line);stroke-width:1.8;stroke-linejoin:round}}
    .orn-line{{fill:none;stroke:var(--line);stroke-width:1.35;stroke-opacity:.78;stroke-linejoin:round}}
    .orn-fill{{stroke:none;opacity:.14}}
    .orn-accent{{stroke:none}}
    .orn-dot{{fill:var(--line);fill-opacity:.72}}
    .orn-glyph{{font-family:{MONO};font-size:23px;font-weight:700;fill:var(--accent-strong)}}
    .leader{{stroke:var(--line);stroke-width:1.1;stroke-opacity:.65}}
    .leader-dot{{fill:var(--line)}}
    .guide{{stroke:var(--accent);stroke-width:1.2;stroke-dasharray:3 5;stroke-opacity:.8;fill:none}}
    .grid{{stroke:var(--grid);stroke-width:1;fill:none}}
    .ground{{stroke:var(--border);stroke-width:1;stroke-dasharray:2 6}}
    .frame{{fill:none;stroke:var(--border);stroke-width:1}}
    .rule{{stroke:var(--ink);stroke-opacity:.28;stroke-width:1;fill:none}}
    .rim{{fill:none;stroke:var(--accent-strong);stroke-width:2.6;stroke-linejoin:round;opacity:0}}
    .guide-g{{opacity:0}}
    .pkt{{fill:var(--accent-strong);opacity:0}}
    .ring{{fill:none;stroke:var(--accent-strong);stroke-width:1.6;opacity:0;transform-box:fill-box;transform-origin:center}}
    .lift{{transform:translateY(0)}}
    .callout{{opacity:1}}
    .lift-logic{{animation:lift-logic {LOOP}s cubic-bezier(.4,0,.2,1) infinite}}
    .lift-iface{{animation:lift-iface {LOOP}s cubic-bezier(.4,0,.2,1) infinite}}
    .guide-g{{animation:guides {LOOP}s ease-in-out infinite}}
    .callout-1{{animation:callout-1 {LOOP}s ease-in-out infinite}}
    .callout-2{{animation:callout-2 {LOOP}s ease-in-out infinite}}
    .callout-3{{animation:callout-3 {LOOP}s ease-in-out infinite}}
    .rim-1{{animation:rim-1 {LOOP}s linear infinite}}
    .rim-2{{animation:rim-2 {LOOP}s linear infinite}}
    .rim-3{{animation:rim-3 {LOOP}s linear infinite}}
    .pkt{{animation:packet {LOOP}s cubic-bezier(.4,0,.2,1) infinite}}
    .ring-1{{animation:ring-1 {LOOP}s ease-out infinite}}
    .ring-2{{animation:ring-2 {LOOP}s ease-out infinite}}
    .ring-3{{animation:ring-3 {LOOP}s ease-out infinite}}
    {kf("lift-logic", [(0, f"transform:translateY(-{LIFT1}px)"), (T_L1, f"transform:translateY(-{LIFT1}px)"),
                        (T_L1E, "transform:translateY(0)"), (T_UP1, "transform:translateY(0)"),
                        (T_UP1E, f"transform:translateY(-{LIFT1}px)"), (LOOP, f"transform:translateY(-{LIFT1}px)")])}
    {kf("lift-iface", [(0, f"transform:translateY(-{LIFT2}px)"), (T_L2, f"transform:translateY(-{LIFT2}px)"),
                        (T_L2E, "transform:translateY(0)"), (T_UP2, "transform:translateY(0)"),
                        (T_UP2E, f"transform:translateY(-{LIFT2}px)"), (LOOP, f"transform:translateY(-{LIFT2}px)")])}
    {kf("guides", [(0, "opacity:1"), (T_GUIDE_OFF, "opacity:1"), (T_GUIDE_ON, "opacity:0"),
                   (T_UP2, "opacity:0"), (T_UP2E, "opacity:1"), (LOOP, "opacity:1")])}
    {kf("callout-1", [(0, "opacity:1"), (0.9, "opacity:1"), (1.5, "opacity:0"),
                       (10.9, "opacity:0"), (11.5, "opacity:1"), (LOOP, "opacity:1")])}
    {kf("callout-2", [(0, "opacity:1"), (0.9, "opacity:1"), (1.6, "opacity:0"),
                       (10.0, "opacity:0"), (10.7, "opacity:1"), (LOOP, "opacity:1")])}
    {kf("callout-3", [(0, "opacity:1"), (1.5, "opacity:1"), (2.2, "opacity:0"),
                       (10.15, "opacity:0"), (10.9, "opacity:1"), (LOOP, "opacity:1")])}
    {window_kf("rim-1", [(T_FLOW0, T_FLOW0 + 1.2)])}
    {window_kf("rim-2", [(T_L1, T_L1E), (T_HOP1 - 0.2, T_HOP1 + 1.0)])}
    {window_kf("rim-3", [(T_L2, T_L2E), (T_HOP2 - 0.2, T_HOP2 + 1.0)])}
    {kf("packet", [(0, "opacity:0;transform:translateY(0)"), (T_FLOW0 - 0.05, "opacity:0;transform:translateY(0)"),
                   (T_FLOW0 + 0.05, "opacity:1;transform:translateY(0)"), (T_FLOW0 + 0.3, "opacity:1;transform:translateY(0)"),
                   (T_HOP1, f"opacity:1;transform:translateY(-{Z1}px)"), (T_HOP1 + 0.2, f"opacity:1;transform:translateY(-{Z1}px)"),
                   (T_HOP2, f"opacity:1;transform:translateY(-{Z2}px)"), (T_FLOW_END, f"opacity:0;transform:translateY(-{Z2}px)"),
                   (LOOP, f"opacity:0;transform:translateY(-{Z2}px)")])}
    {ring_kf("ring-1", T_FLOW0)}
    {ring_kf("ring-2", T_HOP1)}
    {ring_kf("ring-3", T_HOP2)}
    @media (prefers-reduced-motion:reduce){{
      *{{animation:none!important}}
      .lift-logic{{transform:translateY(-{LIFT1}px)}}
      .lift-iface{{transform:translateY(-{LIFT2}px)}}
      .guide-g{{opacity:1}}
    }}
    """


# Page ------------------------------------------------------------------------
def build(lang, theme_name):
    c = COPY[lang]
    p = THEMES[theme_name]

    grid = []
    for i in range(-5, 6):
        v = i * 22
        grid.append(line3((v, -110, 0), (v, 110, 0), "grid"))
        grid.append(line3((-110, v, 0), (110, v, 0), "grid"))
    ground = pts([P(-110, -110, 0), P(110, -110, 0), P(110, 110, 0), P(-110, 110, 0)])

    guides = []
    for gx, gy in ((-HX, -HY), (HX, -HY), (HX, HY)):
        x, y = P(gx, gy, T)
        guides.append(f'<line class="guide" x1="{x:.1f}" y1="{y:.1f}" x2="{x:.1f}" y2="{y - X2:.1f}"/>')

    css = ":root{" + ";".join(f"--{k.replace('_', '-')}:{v}" for k, v in p.items()) + "}\n" + build_css()

    rows = c["rows"]
    body = f"""<g clip-path="url(#bn-clip)">
<rect width="{W}" height="{H}" fill="var(--bg)"/>
<rect class="frame" x="20" y="20" width="{W - 40}" height="{H - 40}" rx="6"/>

<g clip-path="url(#bn-ground)">{"".join(grid)}</g>
<polygon class="ground" points="{ground}" fill="none"/>
<g class="guide-g">{"".join(guides)}</g>

{layer(0, "lift-data", ornament_data(), rows[0], 1)}
{layer(Z1, "lift-logic", ornament_logic(), rows[1], 2)}
{layer(Z2, "lift-iface", ornament_ui(), rows[2], 3)}

<ellipse class="ring ring-1" cx="{CX}" cy="{CY - T}" rx="20" ry="12"/>
<ellipse class="ring ring-2" cx="{CX}" cy="{CY - T - Z1}" rx="20" ry="12"/>
<ellipse class="ring ring-3" cx="{CX}" cy="{CY - T - Z2}" rx="20" ry="12"/>
<path class="pkt" d="M{CX},{CY - T - 6} l6,6 -6,6 -6,-6 z"/>

<text class="sheet" x="48" y="370">{c["sheet"]}</text>

<text class="overline" x="642" y="98">{c["overline"]}</text>
<text class="name" x="640" y="184">{c["name1"]}</text>
<text class="name" x="640" y="258">{c["name2"]}</text>
<rect x="642" y="278" width="54" height="4" fill="var(--accent)"/>
<line class="rule" x1="704" y1="280" x2="{W - 48}" y2="280"/>
<text class="tagline" x="642" y="314">{c["tag1"]}</text>
<text class="tagline" x="642" y="342">{c["tag2"]}</text>
<text class="foot" x="642" y="370">{c["foot"]}</text>
</g>"""

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="bn-t bn-d" lang="{c["lang"]}">
<title id="bn-t">{c["title"]}</title>
<desc id="bn-d">{c["desc"]}</desc>
<style><![CDATA[
{css}
]]></style>
<defs>
<clipPath id="bn-clip"><rect width="{W}" height="{H}" rx="16"/></clipPath>
<clipPath id="bn-ground"><polygon points="{ground}"/></clipPath>
</defs>
{body}
</svg>
"""
    for key, val in p.items():
        svg = svg.replace(f"var(--{key.replace('_', '-')})", val)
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
