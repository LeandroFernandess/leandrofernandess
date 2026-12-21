#!/usr/bin/env python3
"""Generate banner-en.svg / banner-pt.svg (isometric 2.5D AI-engineering core)."""
import math, sys, os

OUT = sys.argv[1] if len(sys.argv) > 1 else "."
C30 = math.cos(math.radians(30))
CX, CY = 334, 205          # iso origin (scene shifted right so the left chip keeps a margin)
LOOP = 24.0


def P(x, y, z=0.0):
    return (CX + (x - y) * C30, CY + (x + y) / 2 - z)


def pts(*ps):
    return " ".join(f"{X:.1f},{Y:.1f}" for X, Y in ps)


def T(t):
    return f"{t / LOOP * 100:.3f}%"


def box(gx, gy, hx, hy, z0, h, top="url(#bnTop)", left="url(#bnLeft)", right="url(#bnRight)",
        rim="bn-rim", top_cls=""):
    x0, x1, y0, y1, z1 = gx - hx, gx + hx, gy - hy, gy + hy, z0 + h
    top_p = pts(P(x0, y0, z1), P(x1, y0, z1), P(x1, y1, z1), P(x0, y1, z1))
    left_p = pts(P(x0, y1, z1), P(x1, y1, z1), P(x1, y1, z0), P(x0, y1, z0))
    right_p = pts(P(x1, y0, z1), P(x1, y1, z1), P(x1, y1, z0), P(x1, y0, z0))
    fx, fy1 = P(x1, y1, z1)
    _, fy0 = P(x1, y1, z0)
    cls = " ".join(c for c in ("bn-ft", rim, top_cls) if c)
    return (f'<polygon class="bn-fl" points="{left_p}" fill="{left}"/>'
            f'<polygon class="bn-fr" points="{right_p}" fill="{right}"/>'
            f'<line class="bn-edge" x1="{fx:.1f}" y1="{fy1:.1f}" x2="{fx:.1f}" y2="{fy0:.1f}"/>'
            f'<polygon class="{cls}" points="{top_p}" fill="{top}"/>')


def iso_line(a, b, cls):
    (x1, y1), (x2, y2) = a, b
    return f'<line class="{cls}" x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}"/>'


def ell(r):
    """Ground circle of radius r -> screen ellipse radii."""
    return r * C30 * math.sqrt(2), r * math.sqrt(2) / 2


# ---------------------------------------------------------------- stations
ST = {  # key: (gx, gy, start time)
    "a": (-76, -76, 2.0),   # Agents  (north)
    "s": (76, -76, 4.0),    # Skills  (east)
    "m": (76, 76, 6.0),     # MCPs    (south)
    "p": (-76, 76, 8.0),    # Plugins (west)
}
PAD = 22
PAD_H = 8
TOPC = "url(#bnTopC)"


def sculpt_agents(gx, gy):
    z = PAD_H
    out = []
    # thin rail linking the team at low height
    out.append(iso_line(P(gx - 8, gy - 8, z + 1), P(gx + 8, gy - 4, z + 1), "bn-link"))
    out.append(iso_line(P(gx - 8, gy - 8, z + 1), P(gx - 4, gy + 8, z + 1), "bn-link"))
    for (dx, dy, h) in ((-9, -8, 27), (8, -7, 22), (-3, 8, 17)):
        out.append(box(gx + dx, gy + dy, 6.5, 6.5, z, h, top=TOPC))
        X, Y = P(gx + dx, gy + dy, z + h)
        out.append(f'<circle class="bn-led" cx="{X:.1f}" cy="{Y:.1f}" r="1.7"/>')
    return "".join(out)


def sculpt_skills(gx, gy):
    z = PAD_H
    out = []
    # Three offset cards, a little thicker so the stack reads at banner scale.
    for i in range(3):
        out.append(box(gx - 2 * i, gy + 2 * i, 16, 10.5, z + 2 + i * 8, 4.2, top=TOPC))
    # "text" lines on the top card
    tx, ty, tz = gx - 4, gy + 4, z + 2 + 16 + 4.2
    for k, (a, b) in enumerate(((-9, 6), (-9, 1), (-9, 4))):
        yy = ty - 4 + k * 4
        out.append(iso_line(P(tx + a, yy, tz), P(tx + b, yy, tz), "bn-ink"))
    return "".join(out)


def sculpt_mcps(gx, gy):
    z = PAD_H
    out = [box(gx - 12, gy - 3, 7.5, 7.5, z, 16, top=TOPC)]        # client node
    out.append(box(gx - 4.5, gy - 1, 10, 2.6, z + 6, 4.5, top=TOPC))  # link bridge
    out.append(box(gx + 5, gy - 3, 8.5, 8.5, z, 24, top=TOPC))     # server node
    # glowing cable between the two nodes, above the bridge
    a = P(gx - 12, gy + 0.5, z + 17)
    b = P(gx + 5, gy + 0.5, z + 25)
    out.append(iso_line(a, b, "bn-link"))
    out.append(f'<circle class="bn-led" cx="{a[0]:.1f}" cy="{a[1]:.1f}" r="1.6"/>')
    out.append(f'<circle class="bn-led" cx="{b[0]:.1f}" cy="{b[1]:.1f}" r="1.6"/>')
    for k in range(3):                                            # server status leds on right face
        X, Y = P(gx + 13.5, gy - 7 + k * 4.5, z + 17)
        out.append(f'<circle class="bn-led" cx="{X:.1f}" cy="{Y:.1f}" r="1.2"/>')
    return "".join(out)


def sculpt_plugins(gx, gy):
    z = PAD_H
    out = []
    for (dx, dy, h, lift) in ((-9, -9, 14, 0), (9, -9, 10, 0), (-9, 9, 18, 0), (9, 9, 9, 6)):
        if lift:
            cx_, cy_ = P(gx + dx, gy + dy, z)
            rx, ry = ell(6)
            out.append(f'<ellipse class="bn-gap" cx="{cx_:.1f}" cy="{cy_:.1f}" rx="{rx:.1f}" ry="{ry:.1f}"/>')
        out.append(box(gx + dx, gy + dy, 5.7, 5.7, z + lift, h, top=TOPC))
    return "".join(out)


SCULPT = {"a": sculpt_agents, "s": sculpt_skills, "m": sculpt_mcps, "p": sculpt_plugins}


def station(k):
    gx, gy, _ = ST[k]
    px, py = P(gx, gy, PAD_H)
    rx, ry = ell(30)
    hx, hy = ell(17)
    return (f'<g class="bn-dim bn-dim-{k}">'
            f'{box(gx, gy, PAD, PAD, 0, PAD_H)}'
            f'<g transform="translate({px:.1f},{py:.1f})">'
            f'<ellipse class="bn-halo bn-on-{k}" rx="{hx:.1f}" ry="{hy:.1f}"/>'
            f'<ellipse class="bn-ring bn-ring-{k}" rx="{rx:.1f}" ry="{ry:.1f}"/></g>'
            f'<g class="bn-lift-{k}"><g class="bn-bob bn-bob-{k}">{SCULPT[k](gx, gy)}</g></g>'
            f'</g>')


# ---------------------------------------------------------------- rails & packets
RAIL_IN, RAIL_OUT = 22, 56
RAILS = {  # key: ground unit direction
    "a": (-1, -1), "s": (1, -1), "m": (1, 1), "p": (-1, 1),
}


def rail_ends(k):
    dx, dy = RAILS[k]
    return P(dx * RAIL_IN, dy * RAIL_IN), P(dx * RAIL_OUT, dy * RAIL_OUT)


def rail(k):
    a, b = rail_ends(k)
    return (iso_line(a, b, "bn-rail") + iso_line(a, b, "bn-rail-c") +
            iso_line(a, b, f"bn-rail-on bn-on-{k}"))


def packets(k):
    (x, y), _ = rail_ends(k)
    d = ("M{:.1f},{:.1f} l3.9,2.25 l-3.9,2.25 l-3.9,-2.25 z").format(x, y - 2.25)
    out = [f'<g class="bn-on-{k}">']
    for i in range(2):
        out.append(f'<path class="bn-pkt bn-pk-{k}" style="animation-delay:{-1.2 * i:.1f}s" d="{d}"/>')
    out.append("</g>")
    return "".join(out)


# ---------------------------------------------------------------- chips
def chip_w(label, count):
    return 34 + len(label) * 8.2 + len(count) * 11.0


def chip(x, cy, label, count, k):
    lw = len(label) * 8.2 - 1.5
    w = chip_w(label, count)
    h = 32
    y = cy - h / 2
    return (f'<g class="bn-chip">'
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h}" rx="9" fill="#10181E" stroke="#22323C"/>'
            f'<rect class="bn-on-{k}" x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h}" rx="9" fill="none" stroke="#22D3EE" stroke-opacity=".55"/>'
            f'<circle cx="{x + 9.5:.1f}" cy="{cy}" r="2.8" fill="#2A3B46"/>'
            f'<circle class="bn-on-{k}" cx="{x + 9.5:.1f}" cy="{cy}" r="2.8" fill="#22D3EE" filter="url(#bnGlowS)"/>'
            f'<text class="bn-mono" x="{x + 18.5:.1f}" y="{cy + 4.3}" font-size="12.5" fill="#C9D1D9" '
            f'textLength="{lw:.1f}" lengthAdjust="spacing">{label}</text>'
            f'<text class="bn-sans bn-on-{k}" x="{x + w - 9.5:.1f}" y="{cy + 7.5}" font-size="21" font-weight="800" '
            f'fill="#22D3EE" text-anchor="end" filter="url(#bnGlow)" opacity=".45">{count}</text>'
            f'<text class="bn-sans bn-cnt-{k}" x="{x + w - 9.5:.1f}" y="{cy + 7.5}" font-size="21" font-weight="800" '
            f'fill="#67E8F9" text-anchor="end">{count}</text>'
            f'</g>')


def leader(x1, y1, x2, y2, k):
    return (f'<line class="bn-leader" x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}"/>'
            f'<circle cx="{x2:.1f}" cy="{y2:.1f}" r="2.2" fill="#2A3B46"/>'
            f'<circle class="bn-on-{k}" cx="{x2:.1f}" cy="{y2:.1f}" r="2.2" fill="#22D3EE"/>')


# ---------------------------------------------------------------- CSS
def keyframes():
    k = []
    on_end, off_end = 20.5, 23.0
    for key, (_, _, s) in ST.items():
        e = s + 0.9
        k.append(f"@keyframes bn-dim-{key}{{0%,{T(s)}{{opacity:.55}}{T(e)},{T(on_end)}{{opacity:1}}{T(off_end)},100%{{opacity:.55}}}}")
        k.append(f"@keyframes bn-on-{key}{{0%,{T(s)}{{opacity:0}}{T(e)},{T(on_end)}{{opacity:1}}{T(off_end)},100%{{opacity:0}}}}")
        k.append(f"@keyframes bn-cnt-{key}{{0%,{T(s)}{{opacity:.45}}{T(e)},{T(on_end)}{{opacity:1}}{T(off_end)},100%{{opacity:.45}}}}")
        k.append(f"@keyframes bn-lift-{key}{{0%,{T(s)}{{transform:translateY(3px)}}{T(e)},{T(on_end)}{{transform:translateY(0)}}"
                 f"{T(off_end)},100%{{transform:translateY(3px)}}}}")
        k.append(f"@keyframes bn-ring-{key}{{0%,{T(s)}{{opacity:0;transform:scale(.45)}}{T(s + .15)}{{opacity:.9;transform:scale(.5)}}"
                 f"{T(s + 1.7)},100%{{opacity:0;transform:scale(1.55)}}}}")
    # hub pulse on every beat
    beats = [0.4, 2.0, 4.0, 6.0, 8.0]
    stops = ["0%{opacity:0;transform:scale(.6)}"]
    for b in beats:
        stops.append(f"{T(b)}{{opacity:0;transform:scale(.6)}}")
        stops.append(f"{T(b + .2)}{{opacity:.8;transform:scale(.7)}}")
        stops.append(f"{T(b + 1.5)}{{opacity:0;transform:scale(1.6)}}")
    stops.append("100%{opacity:0;transform:scale(.6)}")
    k.append("@keyframes bn-hub{" + "".join(stops) + "}")
    # packets
    for key in RAILS:
        (ax, ay), (bx, by) = rail_ends(key)
        dx, dy = bx - ax, by - ay
        k.append(f"@keyframes bn-pk-{key}{{0%{{opacity:0;transform:translate(0,0)}}15%,78%{{opacity:1}}"
                 f"100%{{opacity:0;transform:translate({dx:.1f}px,{dy:.1f}px)}}}}")
    return "\n".join(k)


CSS = """
.bn-sans{font-family:Inter,"Segoe UI",-apple-system,BlinkMacSystemFont,"Helvetica Neue",Helvetica,Arial,sans-serif}
.bn-mono{font-family:ui-monospace,SFMono-Regular,"SF Mono",Menlo,Consolas,"Liberation Mono","DejaVu Sans Mono",monospace}
.bn-fl,.bn-fr{stroke:#070C10;stroke-width:1.2;stroke-linejoin:round}
.bn-ft{stroke:#070C10;stroke-width:1.2;stroke-linejoin:round}
.bn-rim{stroke:#22D3EE;stroke-opacity:.85;stroke-width:1.3}
.bn-rim-soft{stroke:#22D3EE;stroke-opacity:.5;stroke-width:1.4}
.bn-edge{stroke:#67E8F9;stroke-opacity:.22;stroke-width:1}
.bn-grid{stroke:#22D3EE;stroke-opacity:.10;stroke-width:.8}
.bn-link{stroke:#22D3EE;stroke-opacity:.5;stroke-width:1.2;stroke-linecap:round}
.bn-ink{stroke:#A5F3FC;stroke-opacity:.6;stroke-width:1.1;stroke-linecap:round}
.bn-led{fill:#A5F3FC}
.bn-gap{fill:#22D3EE;opacity:.35}
.bn-rail{stroke:#0B1A22;stroke-width:4;stroke-linecap:round}
.bn-rail-c{stroke:#22D3EE;stroke-opacity:.28;stroke-width:1}
.bn-rail-on{stroke:#22D3EE;stroke-opacity:.6;stroke-width:1.2}
.bn-pkt{fill:#A5F3FC;filter:url(#bnGlowS)}
.bn-halo{fill:url(#bnHalo)}
.bn-ring{fill:none;stroke:#22D3EE;stroke-width:1.4;opacity:.22}
.bn-hubp{fill:none;stroke:#67E8F9;stroke-width:1.4;opacity:.18}
.bn-dash1{fill:none;stroke:#22D3EE;stroke-opacity:.38;stroke-width:1.1;stroke-dasharray:2 6}
.bn-dash2{fill:none;stroke:#22D3EE;stroke-opacity:.2;stroke-width:1;stroke-dasharray:10 8}
.bn-leader{stroke:#2A3B46;stroke-width:1}
.bn-sep{stroke:#1E2A32;stroke-width:1}

.bn-dash1{animation:bn-crawl1 12s linear infinite}
.bn-dash2{animation:bn-crawl2 18s linear infinite}
@keyframes bn-crawl1{to{stroke-dashoffset:-64}}
@keyframes bn-crawl2{to{stroke-dashoffset:72}}
.bn-breathe{animation:bn-breathe 3.2s ease-in-out infinite}
@keyframes bn-breathe{0%,100%{opacity:.55}50%{opacity:1}}
.bn-bob{animation:bn-bob 5s ease-in-out infinite alternate}
.bn-bob-s{animation-duration:5.6s;animation-delay:-1.4s}
.bn-bob-m{animation-duration:4.6s;animation-delay:-2.6s}
.bn-bob-p{animation-duration:6s;animation-delay:-3.8s}
@keyframes bn-bob{from{transform:translateY(0)}to{transform:translateY(-2.5px)}}
.bn-hubp{animation:bn-hub 24s ease-out infinite}
.bn-pkt{animation-duration:2.4s;animation-timing-function:linear;animation-iteration-count:infinite}
.bn-pk-a{animation-name:bn-pk-a}.bn-pk-s{animation-name:bn-pk-s}.bn-pk-m{animation-name:bn-pk-m}.bn-pk-p{animation-name:bn-pk-p}
.bn-cursor{animation:bn-blink 1.2s steps(1,end) infinite}
@keyframes bn-blink{0%,55%{opacity:1}56%,100%{opacity:0}}
"""

for _k in ST:
    CSS += (f".bn-dim-{_k}{{animation:bn-dim-{_k} 24s ease-in-out infinite}}"
            f".bn-on-{_k}{{animation:bn-on-{_k} 24s ease-in-out infinite}}"
            f".bn-cnt-{_k}{{animation:bn-cnt-{_k} 24s ease-in-out infinite}}"
            f".bn-lift-{_k}{{animation:bn-lift-{_k} 24s ease-in-out infinite}}"
            f".bn-ring-{_k}{{animation:bn-ring-{_k} 24s ease-out infinite}}\n")

CSS += "\n" + keyframes() + "\n"
CSS += "@media (prefers-reduced-motion:reduce){*{animation:none!important}}\n"


# ---------------------------------------------------------------- defs
DEFS = """<defs>
<clipPath id="bnClip"><rect width="1200" height="400" rx="16"/></clipPath>
<linearGradient id="bnBg" x1="0" y1="0" x2=".35" y2="1"><stop offset="0" stop-color="#10161B"/><stop offset="1" stop-color="#0A0E12"/></linearGradient>
<radialGradient id="bnGlowBg" cx="334" cy="210" r="300" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#22D3EE" stop-opacity=".11"/><stop offset=".55" stop-color="#22D3EE" stop-opacity=".035"/><stop offset="1" stop-color="#22D3EE" stop-opacity="0"/></radialGradient>
<radialGradient id="bnShadow" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#04070A" stop-opacity=".75"/><stop offset="1" stop-color="#04070A" stop-opacity="0"/></radialGradient>
<radialGradient id="bnHalo" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#22D3EE" stop-opacity=".45"/><stop offset="1" stop-color="#22D3EE" stop-opacity="0"/></radialGradient>
<radialGradient id="bnCoreGlow" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#67E8F9" stop-opacity=".42"/><stop offset=".6" stop-color="#22D3EE" stop-opacity=".16"/><stop offset="1" stop-color="#22D3EE" stop-opacity="0"/></radialGradient>
<pattern id="bnDots" width="20" height="20" patternUnits="userSpaceOnUse"><circle cx="10" cy="10" r=".9" fill="#C9D1D9"/></pattern>
<linearGradient id="bnPlatTop" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#15242D"/><stop offset="1" stop-color="#0E171D"/></linearGradient>
<linearGradient id="bnTop" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#1D3743"/><stop offset="1" stop-color="#13252E"/></linearGradient>
<linearGradient id="bnTopC" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#2F7482"/><stop offset="1" stop-color="#1A4652"/></linearGradient>
<linearGradient id="bnLeft" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#13262F"/><stop offset="1" stop-color="#0C171E"/></linearGradient>
<linearGradient id="bnRight" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0D1A21"/><stop offset="1" stop-color="#081016"/></linearGradient>
<linearGradient id="bnPlatL" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0E1820"/><stop offset="1" stop-color="#0A1116"/></linearGradient>
<linearGradient id="bnPlatR" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0B141A"/><stop offset="1" stop-color="#080E12"/></linearGradient>
<linearGradient id="bnCoreTop" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#1D4D59"/><stop offset="1" stop-color="#0E272F"/></linearGradient>
<linearGradient id="bnCoreL" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#14525E"/><stop offset="1" stop-color="#0B2A33"/></linearGradient>
<linearGradient id="bnCoreR" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0D3A45"/><stop offset="1" stop-color="#081E25"/></linearGradient>
<linearGradient id="bnBeam" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#67E8F9" stop-opacity=".22"/><stop offset="1" stop-color="#67E8F9" stop-opacity="0"/></linearGradient>
<linearGradient id="bnDivider" x1="662" y1="0" x2="1150" y2="0" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#22D3EE" stop-opacity=".6"/><stop offset="1" stop-color="#22D3EE" stop-opacity="0"/></linearGradient>
<filter id="bnGlow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="3"/></filter>
<filter id="bnGlowS" x="-100%" y="-100%" width="300%" height="300%"><feGaussianBlur in="SourceGraphic" stdDeviation="1.4" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<filter id="bnGlyph" x="-40%" y="-60%" width="180%" height="220%"><feGaussianBlur in="SourceGraphic" stdDeviation="1.7" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<filter id="bnBlur" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="5"/></filter>
</defs>"""


# ---------------------------------------------------------------- scene
def scene(L):
    o = []
    H = 118
    # platform shadow + slab
    sx, sy = P(H, H, -12)
    o.append(f'<ellipse cx="{CX}" cy="{sy + 2:.1f}" rx="230" ry="20" fill="url(#bnShadow)"/>')
    o.append(box(0, 0, H, H, -12, 12, top="url(#bnPlatTop)", left="url(#bnPlatL)", right="url(#bnPlatR)",
                 rim="bn-rim-soft"))
    step = 2 * H / 10
    g = ['<g>']
    for i in range(1, 10):
        v = -H + i * step
        g.append(iso_line(P(-H, v), P(H, v), "bn-grid"))
        g.append(iso_line(P(v, -H), P(v, H), "bn-grid"))
    g.append('</g>')
    o.append("".join(g))
    # dashed rings + hub pulse
    r1, r1y = ell(34)
    r2, r2y = ell(47)
    hp, hpy = ell(30)
    o.append(f'<ellipse class="bn-dash2" cx="{CX}" cy="{CY}" rx="{r2:.1f}" ry="{r2y:.1f}"/>')
    o.append(f'<ellipse class="bn-dash1" cx="{CX}" cy="{CY}" rx="{r1:.1f}" ry="{r1y:.1f}"/>')
    o.append(f'<g transform="translate({CX},{CY})"><ellipse class="bn-hubp" rx="{hp:.1f}" ry="{hpy:.1f}"/></g>')
    # rails + packets behind core
    for k in ("a", "s", "m", "p"):
        o.append(rail(k))
    for k in ("a", "s", "p"):
        o.append(packets(k))
    # back + middle stations
    o.append(station("a"))
    o.append(station("p"))
    o.append(station("s"))
    # core: pedestal + dark-topped core cube with the </> glyph on its top face
    tx, ty = P(0, 0, 32)
    o.append(f'<ellipse class="bn-breathe" cx="{tx:.1f}" cy="{ty:.1f}" rx="32" ry="18" fill="url(#bnCoreGlow)" filter="url(#bnBlur)"/>')
    o.append(box(0, 0, 24, 24, 0, 12))
    o.append(box(0, 0, 15, 15, 12, 20, top="url(#bnCoreTop)", left="url(#bnCoreL)", right="url(#bnCoreR)",
                 rim="bn-rim"))
    o.append(f'<polygon points="{tx - 13:.1f},{ty:.1f} {tx + 13:.1f},{ty:.1f} {tx + 8:.1f},{ty - 34:.1f} {tx - 8:.1f},{ty - 34:.1f}" fill="url(#bnBeam)"/>')
    # inner diamond rim on the top face
    o.append(f'<polygon points="{pts(P(-10, -10, 32.3), P(10, -10, 32.3), P(10, 10, 32.3), P(-10, 10, 32.3))}" fill="none" stroke="#22D3EE" stroke-opacity=".45" stroke-width="1"/>')
    o.append(f'<text class="bn-mono" x="{tx:.1f}" y="{ty + 7.5:.1f}" font-size="22.5" font-weight="800" fill="#A5F3FC" '
             f'text-anchor="middle" filter="url(#bnGlyph)">&lt;/&gt;</text>')
    o.append(f'<text class="bn-mono" x="{tx:.1f}" y="{ty + 7.5:.1f}" font-size="22.5" font-weight="800" fill="#CFFAFE" '
             f'text-anchor="middle">&lt;/&gt;</text>')
    # front packets + front station
    o.append(packets("m"))
    o.append(station("m"))

    # chips + leaders (all four attach to their station; dots light up with the station)
    la, ls, lm, lp = L["agents"], "Skills", "MCPs", "Plugins"
    wa = chip_w(la, "11")
    o.append(leader(CX, 58, CX, 77, "a"))
    o.append(chip(CX - wa / 2, 42, la, "11", "a"))
    ws = chip_w(ls, "220")
    xs = 640 - ws
    pad_r = P(98, -98, 8)[0]
    o.append(leader(xs, 205, pad_r + 1.2, 202, "s"))
    o.append(chip(xs, 205, ls, "220", "s"))
    wm = chip_w(lm, "5")
    o.append(leader(CX, 344, CX, 305, "m"))
    o.append(chip(CX - wm / 2, 360, lm, "5", "m"))
    wp = chip_w(lp, "15")
    pad_l = P(-98, 98, 8)[0]
    o.append(leader(32 + wp, 205, pad_l - 1.2, 202, "p"))
    o.append(chip(32, 205, lp, "15", "p"))
    return "\n".join(o)


# ---------------------------------------------------------------- right column
def column(L):
    o = []
    o.append('<rect x="662" y="80" width="26" height="2" fill="#22D3EE"/>')
    o.append(f'<text class="bn-mono" x="696" y="86" font-size="15" fill="#22D3EE" textLength="{L["kick_len"]}" '
             f'lengthAdjust="spacing">{L["kicker"]}</text>')
    o.append('<text class="bn-sans" x="660" y="150" font-size="54" font-weight="800" fill="#FFFFFF" letter-spacing="-0.6" '
             'textLength="486" lengthAdjust="spacing">Leandro Fernandes</text>')
    o.append(f'<text class="bn-sans" x="662" y="186" font-size="{L["role_fs"]}" font-weight="500" fill="#C9D1D9" '
             f'textLength="{L["role_len"]}" lengthAdjust="spacing">{L["role"]}</text>')
    o.append('<rect x="662" y="210" width="488" height="1" fill="url(#bnDivider)"/>')
    stats = (("11", L["agents"]), ("220", "Skills"), ("5", "MCPs"), ("15", "Plugins"))
    for i, (n, lab) in enumerate(stats):
        x = 662 + i * 124
        o.append(f'<text class="bn-sans" x="{x}" y="260" font-size="32" font-weight="800" fill="#22D3EE">{n}</text>')
        o.append(f'<text class="bn-sans" x="{x}" y="282" font-size="14" font-weight="600" letter-spacing=".8" fill="#B6C0CA">{lab}</text>')
    for x in (772, 896, 1020):
        o.append(f'<line class="bn-sep" x1="{x}" y1="236" x2="{x}" y2="287"/>')
    dot = '<tspan fill="#22D3EE"> · </tspan>'
    tools = dot.join(("Claude Code", "OpenCode", "Antigravity", "Hermes"))
    o.append('<text class="bn-mono" x="662" y="326" font-size="18" font-weight="700" fill="#22D3EE">›</text>')
    o.append(f'<text class="bn-mono" x="684" y="326" font-size="17" fill="#B0BAC4" textLength="430" '
             f'lengthAdjust="spacing">{tools}</text>')
    o.append('<rect class="bn-cursor" x="1122" y="311.5" width="8.5" height="17" rx="1" fill="#22D3EE" opacity=".7"/>')
    # closing line: the responsible-use principle behind the stack
    o.append('<rect x="662" y="350.5" width="12" height="2" fill="#22D3EE" opacity=".55"/>')
    o.append(f'<text class="bn-sans" x="682" y="356" font-size="15" font-weight="500" fill="#B0BAC4">{L["note"]}</text>')
    return "\n".join(o)


LANG = {
    "en": dict(
        lang="en", file="banner-en.svg", agents="Agents",
        kicker="AI-ASSISTED SOFTWARE ENGINEERING", kick_len=326,
        role="Full-Stack Developer · Software Engineering Student", role_fs=21, role_len=482,
        note="Human-approved, evidence-based AI engineering.",
        title="Leandro Fernandes — AI-Assisted Software Engineering",
        desc=("Animated isometric 2.5D banner for Leandro Fernandes, Full-Stack Developer and Software "
              "Engineering student working in AI-assisted software engineering. A glowing central code core "
              "marked &lt;/&gt; sits on a dark isometric platform and sends data packets along rails to four "
              "stations of his AI engineering stack: 11 agents, 220 skills, 5 MCPs and 15 plugins. "
              "Tools: Claude Code, OpenCode, Antigravity and Hermes."),
    ),
    "pt": dict(
        lang="pt-BR", file="banner-pt.svg", agents="Agentes",
        kicker="ENGENHARIA DE SOFTWARE ASSISTIDA POR IA", kick_len=398,
        role="Desenvolvedor Full-Stack · Estudante de Engenharia de Software", role_fs=18, role_len=486,
        note="Engenharia com IA baseada em evidências e aprovação humana.",
        title="Leandro Fernandes — Engenharia de Software Assistida por IA",
        desc=("Banner animado isométrico 2.5D de Leandro Fernandes, Desenvolvedor Full-Stack e Estudante de "
              "Engenharia de Software com foco em engenharia de software assistida por IA. Um núcleo de código "
              "central marcado com &lt;/&gt; fica sobre uma plataforma isométrica escura e envia pacotes de dados "
              "por trilhos até quatro estações da sua stack de engenharia com IA: 11 agentes, 220 skills, "
              "5 MCPs e 15 plugins. Ferramentas: Claude Code, OpenCode, Antigravity e Hermes."),
    ),
}


def build(L):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="400" viewBox="0 0 1200 400" role="img" aria-labelledby="t d" lang="{L['lang']}">
<title id="t">{L['title']}</title>
<desc id="d">{L['desc']}</desc>
<style><![CDATA[{CSS}]]></style>
{DEFS}
<g clip-path="url(#bnClip)">
<rect width="1200" height="400" fill="url(#bnBg)"/>
<rect width="1200" height="400" fill="url(#bnGlowBg)"/>
<rect width="1200" height="400" fill="url(#bnDots)" opacity=".035"/>
{scene(L)}
{column(L)}
</g>
<rect x=".5" y=".5" width="1199" height="399" rx="15.5" fill="none" stroke="#1E2A32"/>
</svg>
"""


for L in LANG.values():
    with open(os.path.join(OUT, L["file"]), "w", encoding="utf-8") as f:
        f.write(build(L))
print("ok")
