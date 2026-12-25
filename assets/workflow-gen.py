#!/usr/bin/env python3
"""Generate the animated GitHub profile workflow diagram.

One loop, seven stations: the diagram shows how a task moves through the
LF Engineering Framework — scope, plan, approve (human gate), implement,
verify, review, document — and returns to the start for the next task. A
token travels the loop; each station's ring pulses and its label changes
colour as the token reaches it. Dashes flow along the rail to show direction.

Self-contained SVG: CSS animation only (offset-path + keyframes), no scripts,
no external fonts. Two themes (light, dark), two languages (EN, PT). Under
prefers-reduced-motion the diagram is a complete static schematic.

Usage: python3 workflow-gen.py [output-dir]
"""

import math
import os
import sys

W, H = 1200, 440
X0, X1, Y0, Y1 = 104, 1096, 140, 318
R = 56
DUR = 26.0                     # seconds per full loop

SERIF = "'Rockwell', 'Roboto Slab', 'SuperClarendon', Georgia, 'Times New Roman', serif"
SANS = "'Helvetica Neue', Helvetica, Arial, sans-serif"
MONO = "'Martian Mono', ui-monospace, 'SF Mono', Menlo, Consolas, 'Liberation Mono', monospace"

THEMES = {
    "light": {
        "bg": "#F2EDE4", "ink": "#14181C", "ink_soft": "#4A4640",
        "muted": "#565046", "border": "#D7CFC1", "line": "#14181C",
        "node_fill": "#FBF8F1", "accent": "#B99C73", "accent_strong": "#644C29",
        "gate_text": "#F2EDE4",
    },
    "dark": {
        "bg": "#14181C", "ink": "#EDE6D8", "ink_soft": "#C6BEAF",
        "muted": "#B3AB9D", "border": "#2C3339", "line": "#D6CDBD",
        "node_fill": "#1C262E", "accent": "#CDB38A", "accent_strong": "#DCC49E",
        "gate_text": "#14181C",
    },
}

COPY = {
    "en": {
        "lang": "en", "file": "workflow-en.svg",
        "title": "How I work — the loop",
        "desc": ("Animated diagram of a working loop with seven stations in "
                 "clockwise order: 01 Scope (files, criteria, risks), 02 Plan "
                 "(written before code), 03 Approve (human gate, you approve), "
                 "04 Implement (small steps, tests first), 05 Verify (fresh "
                 "evidence), 06 Review (code, security, QA) and 07 Document "
                 "(decisions, lessons), returning to 01 for the next task."),
        "statement": "one task, one loop — evidence at every step",
        "sheet": "LF ENGINEERING FRAMEWORK · 2026",
        "stations": [
            ("01", "SCOPE", "files · criteria · risks"),
            ("02", "PLAN", "written before code"),
            ("03", "APPROVE", "human gate · you approve"),
            ("04", "IMPLEMENT", "small steps · tests first"),
            ("05", "VERIFY", "fresh evidence"),
            ("06", "REVIEW", "code · security · QA"),
            ("07", "DOCUMENT", "decisions · lessons"),
        ],
    },
    "pt": {
        "lang": "pt-BR", "file": "workflow-pt.svg",
        "title": "Como eu trabalho — o loop",
        "desc": ("Diagrama animado de um loop de trabalho com sete estações em "
                 "sentido horário: 01 Delimitar (arquivos, critérios, riscos), "
                 "02 Planejar (escrito antes do código), 03 Aprovar (decisão "
                 "humana, você aprova), 04 Implementar (passos pequenos, testes "
                 "primeiro), 05 Verificar (evidência fresca), 06 Revisar "
                 "(código, segurança, QA) e 07 Documentar (decisões, lições), "
                 "voltando a 01 para a próxima tarefa."),
        "statement": "uma tarefa, um loop — evidência em cada etapa",
        "sheet": "LF ENGINEERING FRAMEWORK · 2026",
        "stations": [
            ("01", "DELIMITAR", "arquivos · critérios · riscos"),
            ("02", "PLANEJAR", "escrito antes do código"),
            ("03", "APROVAR", "decisão humana · você aprova"),
            ("04", "IMPLEMENTAR", "passos pequenos · testes"),
            ("05", "VERIFICAR", "evidência fresca"),
            ("06", "REVISAR", "código · segurança · QA"),
            ("07", "DOCUMENTAR", "decisões · lições"),
        ],
    },
}


# Geometry ---------------------------------------------------------------------
def loop_path():
    r = R
    return (f"M {X0 + r},{Y0} L {X1 - r},{Y0} "
            f"A {r},{r} 0 0 1 {X1},{Y0 + r} L {X1},{Y1 - r} "
            f"A {r},{r} 0 0 1 {X1 - r},{Y1} L {X0 + r},{Y1} "
            f"A {r},{r} 0 0 1 {X0},{Y1 - r} L {X0},{Y0 + r} "
            f"A {r},{r} 0 0 1 {X0 + r},{Y0} Z")


def path_length():
    w, h = X1 - X0, Y1 - Y0
    return 2 * (w - 2 * R) + 2 * (h - 2 * R) + 2 * math.pi * R


def station_points():
    """(x, y, arc fraction) for the seven stations, clockwise from top-left."""
    total = path_length()
    arc = math.pi * R / 2
    top_start = X0 + R
    bottom_start = (X1 - X0 - 2 * R) + arc + (Y1 - Y0 - 2 * R) + arc
    pts = []
    for x in (286, 566, 836):
        pts.append((x, Y0, (x - top_start) / total))
    for x in (936, 690, 450, 230):
        pts.append((x, Y1, (bottom_start + (X1 - R) - x) / total))
    return total, pts


def chevrons():
    """Four direction marks on the straights: right, down, left, up."""
    mid_y = (Y0 + Y1) / 2
    s = "M {x:.1f},{y:.1f} L {ax:.1f},{ay:.1f} L {bx:.1f},{by:.1f}"
    a = 5.0
    parts = [
        s.format(x=701 - a, y=Y0 - a, ax=701, ay=Y0, bx=701 - a, by=Y0 + a),
        s.format(x=X1 - a, y=mid_y - a, ax=X1, ay=mid_y, bx=X1 + a, by=mid_y - a),
        s.format(x=570 + a, y=Y1 - a, ax=570, ay=Y1, bx=570 + a, by=Y1 + a),
        s.format(x=X0 - a, y=mid_y + a, ax=X0, ay=mid_y, bx=X0 + a, by=mid_y + a),
    ]
    return " ".join(parts)


# CSS --------------------------------------------------------------------------
def halo_kf(idx, frac):
    """Ring pulse keyframes peaking when the token reaches the station."""
    p = frac * 100.0
    a, b = max(0.0, p - 0.9), min(100.0, p + 3.6)
    return (f"@keyframes halo-{idx}{{0%,{a:.2f}%{{opacity:0;transform:scale(.92)}}"
            f"{p:.2f}%{{opacity:.85;transform:scale(1)}}"
            f"{b:.2f}%{{opacity:0;transform:scale(1.95)}}"
            f"100%{{opacity:0;transform:scale(1.95)}}}}")


def colour_kf(idx, frac):
    """Label colour change while the token is at the station."""
    p = frac * 100.0
    a, b = max(0.0, p - 0.9), min(100.0, p + 4.0)
    return (f"@keyframes col-{idx}{{0%,{a:.2f}%{{fill:var(--ink)}}"
            f"{p:.2f}%{{fill:var(--accent-strong)}}"
            f"{b:.2f}%{{fill:var(--ink)}}100%{{fill:var(--ink)}}}}")


def build_css(path_d, stations):
    kfs = []
    for i, (_, _, frac) in enumerate(stations, 1):
        kfs.append(halo_kf(i, frac))
        kfs.append(colour_kf(i, frac))
    return f"""
    .frame{{fill:none;stroke:var(--border);stroke-width:1}}
    .sheet{{font-family:{MONO};font-size:11.5px;letter-spacing:1.4px;fill:var(--muted)}}
    .rail{{fill:none;stroke:var(--line);stroke-opacity:.22;stroke-width:2}}
    .flow{{fill:none;stroke:var(--accent-strong);stroke-width:2.2;stroke-linecap:round;stroke-dasharray:3 15;animation:flow 1.8s linear infinite}}
    .arrow{{fill:none;stroke:var(--accent-strong);stroke-width:2.2;stroke-linecap:round;stroke-linejoin:round}}
    .node{{fill:var(--node-fill);stroke:var(--line);stroke-width:2}}
    .node-gate{{fill:var(--accent-strong);stroke:var(--ink);stroke-width:2}}
    .num{{font-family:{MONO};font-size:16px;font-weight:700;fill:var(--ink);text-anchor:middle}}
    .num-gate{{font-family:{MONO};font-size:16px;font-weight:700;fill:var(--gate-text);text-anchor:middle}}
    .st-name{{font-family:{MONO};font-size:19px;font-weight:700;letter-spacing:1.3px;fill:var(--ink);text-anchor:middle}}
    .st-sub{{font-family:{SANS};font-size:15px;fill:var(--muted);text-anchor:middle}}
    .halo{{fill:none;stroke:var(--accent-strong);stroke-width:2.2;opacity:0;transform-box:fill-box;transform-origin:center}}
    .statement{{font-family:{SERIF};font-size:27px;fill:var(--ink-soft);text-anchor:middle}}
    .token{{offset-path:path("{path_d}");animation:walk {DUR}s linear infinite}}
    .token-core{{fill:var(--accent-strong)}}
    .token-halo{{fill:var(--accent-strong);opacity:.16}}
    .h1{{animation:halo-1 {DUR}s linear infinite}}
    .h2{{animation:halo-2 {DUR}s linear infinite}}
    .h3{{animation:halo-3 {DUR}s linear infinite}}
    .h4{{animation:halo-4 {DUR}s linear infinite}}
    .h5{{animation:halo-5 {DUR}s linear infinite}}
    .h6{{animation:halo-6 {DUR}s linear infinite}}
    .h7{{animation:halo-7 {DUR}s linear infinite}}
    .s1{{animation:col-1 {DUR}s linear infinite}}
    .s2{{animation:col-2 {DUR}s linear infinite}}
    .s3{{animation:col-3 {DUR}s linear infinite}}
    .s4{{animation:col-4 {DUR}s linear infinite}}
    .s5{{animation:col-5 {DUR}s linear infinite}}
    .s6{{animation:col-6 {DUR}s linear infinite}}
    .s7{{animation:col-7 {DUR}s linear infinite}}
    @keyframes flow{{to{{stroke-dashoffset:-36}}}}
    @keyframes walk{{from{{offset-distance:0%}}to{{offset-distance:100%}}}}
    {''.join(kfs)}
    @media (prefers-reduced-motion:reduce){{
      *{{animation:none!important}}
      .token{{display:none}}
    }}
    """


# Page -------------------------------------------------------------------------
def build(lang, theme_name):
    c = COPY[lang]
    p = THEMES[theme_name]
    total, stations = station_points()
    path_d = loop_path()

    css = ":root{" + ";".join(
        "--" + k.replace("_", "-") + ":" + v for k, v in p.items()
    ) + "}\n" + build_css(path_d, stations)

    mid_x, mid_y = (X0 + X1) / 2, (Y0 + Y1) / 2

    layer = []
    for i, (x, y, frac) in enumerate(stations, 1):
        top = i <= 3
        if top:
            name_y, sub_y = Y0 - 64, Y0 - 41
        else:
            name_y, sub_y = Y1 + 48, Y1 + 70
        num, name, sub = c["stations"][i - 1]

        if i == 3:  # human gate: diamond
            layer.append(
                f'<rect class="node-gate" x="{x - 17:.1f}" y="{y - 17:.1f}" width="34" height="34" '
                f'transform="rotate(45 {x} {y})" rx="4"/>'
                f'<text class="num-gate" x="{x}" y="{y + 5.4:.1f}">{num}</text>')
        else:
            layer.append(
                f'<circle class="node" cx="{x}" cy="{y}" r="21"/>'
                f'<text class="num" x="{x}" y="{y + 5.4:.1f}">{num}</text>')
        layer.append(f'<circle class="halo h{i}" cx="{x}" cy="{y}" r="21"/>')
        layer.append(f'<text class="st-name s{i}" x="{x}" y="{name_y}">{name}</text>')
        layer.append(f'<text class="st-sub" x="{x}" y="{sub_y}">{sub}</text>')

    body = f"""<g clip-path="url(#wf-clip)">
<rect width="{W}" height="{H}" fill="var(--bg)"/>
<rect class="frame" x="18" y="18" width="{W - 36}" height="{H - 36}" rx="6"/>

<path class="rail" d="{path_d}"/>
<path class="flow" d="{path_d}"/>
<path class="arrow" d="{chevrons()}"/>
{''.join(layer)}
<g class="token">
  <circle class="token-halo" r="13"/>
  <circle class="token-core" r="6.2"/>
</g>
<text class="statement" x="{mid_x}" y="{mid_y + 8}">{c["statement"]}</text>
<text class="sheet" x="48" y="{H - 32}">{c["sheet"]}</text>
</g>"""

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="wf-t wf-d" lang="{c["lang"]}">
<title id="wf-t">{c["title"]}</title>
<desc id="wf-d">{c["desc"]}</desc>
<style><![CDATA[
{css}
]]></style>
<defs>
<clipPath id="wf-clip"><rect width="{W}" height="{H}" rx="16"/></clipPath>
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
    targets = [("en", "light", "workflow-en.svg"), ("pt", "light", "workflow-pt.svg"),
               ("en", "dark", "workflow-en-dark.svg"), ("pt", "dark", "workflow-pt-dark.svg")]
    for lang, theme, name in targets:
        path = os.path.join(out, name)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(build(lang, theme))
        print("wrote", path, os.path.getsize(path), "bytes")


if __name__ == "__main__":
    main()
