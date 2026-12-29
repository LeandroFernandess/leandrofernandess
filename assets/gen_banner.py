"""Editorial artboard banner: pixel-art night desk on the left, keycaps and
role list on the right. 1600 x 400, light and dark panels, EN and PT."""

import gen_scene
from fontpath import face

W, H = 1600, 400
LEFT = 540
X0, X1 = 600, 1560

LIGHT = dict(
    paper="#F3EDE1", ink="#15191D", muted="#6A6255", rule="#D9CEBB",
    key=("#1B2025", "#090C0E", "#F3EDE1"),
    cyan=("#2E8FA3", "#1B5D6B", "#0E1316"),
    sand=("#C8995A", "#93692F", "#1B1610"),
    dot="#2E8FA3",
)

DARK = dict(
    paper="#111518", ink="#EDE6D8", muted="#A69D8B", rule="#2A3036",
    key=("#E9E1D1", "#A79D89", "#14181C"),
    cyan=("#57BCCF", "#2C8194", "#0E1316"),
    sand=("#C79856", "#8C6834", "#14181C"),
    dot="#57BCCF",
)

COPY = {
    "en": dict(
        location="CONTAGEM, MG · BRAZIL",
        bullets=[
            "FULL-STACK DEVELOPER",
            "AI-ASSISTED ENGINEERING",
            "PYTHON · TYPESCRIPT · PHP",
            "OPEN SOURCE · LF FRAMEWORK",
        ],
        signature="designed & built by Leandro",
    ),
    "pt": dict(
        location="CONTAGEM, MG · BRASIL",
        bullets=[
            "DESENVOLVEDOR FULL-STACK",
            "ENGENHARIA ASSISTIDA POR IA",
            "PYTHON · TYPESCRIPT · PHP",
            "OPEN SOURCE · FRAMEWORK LF",
        ],
        signature="desenhado e feito por Leandro",
    ),
}

KEYS = ["i", "build", "with", "agents"]


def keycap(x, y, w, h, word, colors, mono, cls=None):
    base, side, text = colors
    out = []
    out.append(f'<rect x="{x}" y="{y + 5}" width="{w}" height="{h}" rx="9" fill="{side}"/>')
    body = [
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="9" fill="{base}"/>',
        f'<rect x="{x + 7}" y="{y + 3.5}" width="{w - 14}" height="1.6" rx="0.8" '
        f'fill="#FFFFFF" opacity="0.22"/>',
    ]
    tw = mono.width(word, 23)
    d, _ = mono.path(word, 23, x + (w - tw) / 2, y + 29.2)
    body.append(f'<path d="{d}" fill="{text}"/>')
    if cls:
        out.append(f'<g class="{cls}">' + "".join(body) + "</g>")
    else:
        out.append("".join(body))
    return "".join(out)


def build_banner(theme="light", lang="en"):
    p = DARK if theme == "dark" else LIGHT
    c = COPY[lang]
    disp = face("display")
    mono = face("mono")
    script = face("script")

    # keycap press timeline: each key dips just before its screen line appears
    press = [0.65, 1.55, 2.45, 3.35]
    css = []
    for i, t in enumerate(press):
        t0 = (t - 0.12) / 9.0 * 100
        t1 = (t + 0.02) / 9.0 * 100
        t2 = (t + 0.22) / 9.0 * 100
        t3 = (t + 0.32) / 9.0 * 100
        css.append(
            f"@keyframes kc{i}{{0%,{t0:.2f}%{{transform:translateY(0)}}"
            f"{t1:.2f}%,{t2:.2f}%{{transform:translateY(3px)}}"
            f"{t3:.2f}%,100%{{transform:translateY(0)}}}}"
        )
        css.append(f".kc{i}{{animation:kc{i} 9s steps(1,end) infinite}}")

    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
        f'viewBox="0 0 {W} {H}">',
        "<style>" + "".join(css) + "</style>",
        f'<rect width="{W}" height="{H}" fill="{p["paper"]}"/>',
    ]

    # left panel: fixed night scene
    out.append(gen_scene.build_scene("dark").svg(scale=4))
    out.append(f'<line x1="540" y1="0" x2="540" y2="400" stroke="{p["rule"]}" stroke-width="2"/>')

    # eyebrow + signature
    d, _ = mono.path(c["location"], 13.5, X0, 56, tracking=2.6)
    out.append(f'<path d="{d}" fill="{p["muted"]}"/>')
    sig_w = script.width(c["signature"], 26)
    d, _ = script.path(c["signature"], 26, X1 - sig_w, 58)
    out.append(f'<path d="{d}" fill="{p["muted"]}"/>')

    # name
    d, nw = disp.path("LEANDRO FERNANDES", 66, X0, 129, tracking=0.6)
    out.append(f'<path d="{d}" fill="{p["ink"]}"/>')
    out.append(
        f'<line x1="{X0}" y1="150" x2="{X1}" y2="150" stroke="{p["rule"]}" stroke-width="1.2"/>'
    )

    # keycaps: i / build / with / agents
    colors = [p["key"], p["cyan"], p["key"], p["sand"]]
    y = 174
    kh, gap = 42, 9
    for i, (word, col) in enumerate(zip(KEYS, colors)):
        kw = max(92, mono.width(word, 23) + 42)
        out.append(keycap(X0, y, kw, kh, word, col, mono, cls=f"kc{i}"))
        y += kh + gap

    # role bullets
    size = 36
    max_w = max(disp.width(b, size, tracking=0.4) for b in c["bullets"])
    if max_w > 688:
        size = size * 688 / max_w
    bullets_top = 232
    step = 48
    for i, b in enumerate(c["bullets"]):
        by = bullets_top + i * step
        out.append(f'<circle cx="830" cy="{by - 12.5}" r="5" fill="{p["dot"]}"/>')
        d, _ = disp.path(b, size, 850, by, tracking=0.4)
        out.append(f'<path d="{d}" fill="{p["ink"]}"/>')

    out.append("</svg>")
    return "".join(out)


if __name__ == "__main__":
    for lang in ("en", "pt"):
        for theme in ("light", "dark"):
            suffix = "-dark" if theme == "dark" else ""
            build_banner(theme, lang)
            print("ok", lang, theme)
