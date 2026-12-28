import math, html, sys
from gen_pixel import Canvas

CARD_W, CARD_H = 600, 384
ART_W, ART_H = 150, 46

SANS = "ui-sans-serif,-apple-system,'Segoe UI',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"

DARK = dict(
    sky=["#0B0F12", "#0E1317", "#111820"], star="#EDE6D8", star_dim="#7C7566",
    hill="#151C23", ground="#080B0E", moon="#EDE6D8", moon_shade="#D8CCB4",
    panel="#131A21", panelBar="#1B242D", panelEdge="#3C4854", node="#8E8574",
    accent="#DCC49E", accent_text="#14181C", cream="#EDE6D8", dim="#4A5560",
    win="#0F1419", winBar="#1C252E", winEdge="#3E4A56",
    face="#C7B48C", faceSide="#94805A", faceTop="#DCC49E", faceInk="#1B1F22",
    cta="#DCC49E", ctaText="#14181C", cursor="#EDE6D8",
    card="#151B21", border="#2A333C", eyebrow="#C9A066", title="#EDE6D8",
    desc="#B4AB99", chip="#1D242B", chipEdge="#35404B", chipText="#D6CCB7",
    ctaTextLink="#DCC49E", pillBg="#0B1015", pillEdge="#46535F", pillText="#F0E9DA",
    uiPanel="#1C252E", uiPanelLight="#141B22", uiEdge="#3A4652", uiInk="#8E8574",
    roomFloor="#1A232C", roomWallL="#202A34", roomWallR="#17202A",
)

LIGHT = dict(
    sky=["#F4EFE6", "#F1EADF", "#EEE6D8"], star="#8A7654", star_dim="#C4B79F",
    hill="#D9C9AE", ground="#D3C3A4", moon="#E2D1AE", moon_shade="#C6B189",
    panel="#FBF8F1", panelBar="#F1E8D8", panelEdge="#B7A88C", node="#A6946F",
    accent="#8A6A41", accent_text="#FFFFFF", cream="#1B1F24", dim="#BFAF92",
    win="#FBF8F1", winBar="#EFE4D1", winEdge="#B7A88C",
    face="#C7B48C", faceSide="#94805A", faceTop="#DCC49E", faceInk="#3A2E1E",
    cta="#B08A5A", ctaText="#F7F1E6", cursor="#1B1F24",
    card="#FBF8F1", border="#D9CDB7", eyebrow="#775C36", title="#1B1F24",
    desc="#544A3D", chip="#F2EBDD", chipEdge="#D5C6AB", chipText="#3C342A",
    ctaTextLink="#7A6039", pillBg="#F4EDDF", pillEdge="#C4B398", pillText="#2E271E",
    uiPanel="#EADFCB", uiPanelLight="#F7F1E4", uiEdge="#C9B897", uiInk="#8C7750",
    roomFloor="#DDCDAF", roomWallL="#EFE4D1", roomWallR="#E7DAC3",
)


def merge_rects(cv):
    active, merged = {}, []
    for yy in range(cv.h):
        runs = []
        x = 0
        while x < cv.w:
            c = cv.px[yy][x]
            if c is None:
                x += 1
                continue
            x0 = x
            while x < cv.w and cv.px[yy][x] == c:
                x += 1
            runs.append((x0, x, c))
        cur = set(runs)
        for key in list(active.keys()):
            if key not in cur:
                y0 = active.pop(key)
                merged.append((key[0], y0, key[1] - key[0], yy - y0, key[2]))
        for (x0, x1, c) in runs:
            key = (x0, x1, c)
            if key not in active:
                active[key] = yy
    for key, y0 in active.items():
        merged.append((key[0], y0, key[1] - key[0], cv.h - y0, key[2]))
    merged.sort(key=lambda r: (r[1], r[0]))
    return "".join(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}"/>' for (x, y, w, h, c) in merged
    )


def rrect(x, y, w, h, r, fill="none", stroke="none", sw=1.5):
    return (
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" ry="{r}" '
        f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
    )


def frame_scene(p):
    cv = Canvas(ART_W, ART_H)
    cv.rect(0, 0, ART_W, 26, p["sky"][0])
    cv.rect(0, 26, ART_W, ART_H - 26, p["sky"][1])
    return cv


def stars(cv, p, pts):
    for i, (x, y) in enumerate(pts):
        cv.put(x, y, p["star"] if i % 3 else p["star_dim"])


def hill(cv, base, amp, period, phase, color):
    for x in range(cv.w):
        y = int(round(base + amp * math.sin(2 * math.pi * x / period + phase)))
        cv.vline(x, y, cv.h - 1, color)


def cursor_arrow(cv, x, y, p):
    shape = ["#....", "##...", "###..", "####.", "#####", "##...", "#.#.."]
    filled = {(dx, dy) for dy, row in enumerate(shape) for dx, ch in enumerate(row) if ch == "#"}
    for (dx, dy) in filled:
        for ox, oy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            k = (dx + ox, dy + oy)
            if k not in filled:
                cv.put(x + k[0], y + k[1], p["win"])
    for (dx, dy) in filled:
        cv.put(x + dx, y + dy, p["cursor"])


def rounded_panel(cv, x, y, w, h, fill, edge, r=2):
    cv.rect(x + r, y, w - 2 * r, h, fill)
    cv.rect(x, y + r, w, h - 2 * r, fill)
    cv.rect(x + r, y + r, 2, 2, fill)
    cv.rect(x + w - r - 2, y + r, 2, 2, fill)
    cv.rect(x + 1, y, w - 2, 1, edge)
    cv.rect(x + 1, y + h - 1, w - 2, 1, edge)
    cv.rect(x, y + 1, 1, h - 2, edge)
    cv.rect(x + w - 1, y + 1, 1, h - 2, edge)


def scene_framework(p):
    cv = frame_scene(p)
    stars(cv, p, [(8, 7), (20, 13), (28, 5), (124, 6), (135, 12), (144, 7), (112, 4), (14, 22), (138, 24)])
    hill(cv, 41, 1.2, 60, 0.8, p["hill"])
    # panel
    px0, py0, pw, ph = 34, 5, 82, 32
    rounded_panel(cv, px0, py0, pw, ph, p["panel"], p["panelEdge"], 2)
    cv.rect(px0 + 2, py0 + 1, pw - 4, 5, p["panelBar"])
    for i, col in enumerate((p["accent"], p["node"], p["panelEdge"])):
        cv.rect(px0 + 5 + i * 4, py0 + 3, 2, 2, col)
    cv.rect(px0 + pw - 12, py0 + 3, 8, 2, p["panelEdge"])
    # code lines flanking the ring so the window body reads as a terminal
    for (lx, ly, lw) in (
        (38, 14, 18), (38, 18, 11), (38, 22, 15), (38, 26, 9), (38, 30, 14),
        (94, 14, 13), (94, 18, 16), (94, 22, 9), (94, 26, 14), (94, 30, 10),
    ):
        cv.rect(lx, ly, lw, 1, p["panelEdge"])
    # loop ring — 11 cells radius fills the 25-cell window body evenly
    cx, cy, r = 75, 23, 11
    for yy in range(cy - r - 1, cy + r + 2):
        for xx in range(cx - r - 1, cx + r + 2):
            d = math.hypot(xx - cx, yy - cy)
            if r - 0.6 <= d <= r + 0.6:
                cv.put(xx, yy, p["dim"])
    # 7 nodes on the ring, 3x3 so they hold at card size; 03 is the human gate
    for k in range(7):
        ang = -math.pi / 2 + k * 2 * math.pi / 7
        nx = int(round(cx + r * math.cos(ang)))
        ny = int(round(cy + r * math.sin(ang)))
        col = p["accent"] if k == 2 else p["node"]
        cv.rect(nx - 1, ny - 1, 3, 3, col)
    # center initials, optical centre of the ring
    cv.text("LF", cx - 5, cy - 3, 1, p["cream"], "5")
    return cv


def scene_engendrar(p):
    cv = frame_scene(p)
    stars(cv, p, [(8, 6), (18, 12), (30, 5), (42, 10), (120, 26), (132, 30), (10, 24), (140, 18)])
    hill(cv, 41, 1.2, 60, 0.8, p["hill"])
    # browser window
    wx, wy, ww, wh = 34, 5, 82, 32
    rounded_panel(cv, wx, wy, ww, wh, p["win"], p["winEdge"], 2)
    cv.rect(wx + 2, wy + 1, ww - 4, 5, p["winBar"])
    for i, col in enumerate((p["accent"], p["node"], p["winEdge"])):
        cv.rect(wx + 5 + i * 4, wy + 3, 2, 2, col)
    cv.rect(wx + ww - 12, wy + 3, 8, 2, p["winEdge"])
    # ground inside window
    cv.rect(wx + 2, wy + 27, ww - 4, 1, p["dim"])
    # isometric building — top face starts one cell below the title bar
    f_x0, f_x1, f_y0, f_y1 = 50, 70, 15, 32
    cv.rect(f_x0, f_y0, f_x1 - f_x0, f_y1 - f_y0, p["face"])
    cv.poly([(f_x1, f_y0), (f_x1 + 9, f_y0 - 4), (f_x1 + 9, f_y1 - 4), (f_x1, f_y1)], p["faceSide"])
    cv.poly([(f_x0, f_y0), (f_x0 + 9, f_y0 - 4), (f_x1 + 9, f_y0 - 4), (f_x1, f_y0)], p["faceTop"])
    # windows
    for row in range(3):
        for col in range(4):
            cv.rect(f_x0 + 3 + col * 5, f_y0 + 3 + row * 4, 2, 2, p["faceInk"])
    for row in range(3):
        cv.rect(f_x1 + 3, f_y0 - 1 + row * 4, 2, 2, p["faceInk"])
    # door
    cv.rect(f_x0 + 8, f_y1 - 5, 4, 5, p["faceInk"])
    # cta button inside the window
    rounded_panel(cv, wx + 46, wy + 12, 24, 9, p["cta"], p["cta"], 1)
    cv.rect(wx + 50, wy + 15, 14, 1, p["ctaText"])
    cv.rect(wx + 50, wy + 18, 9, 1, p["ctaText"])
    cursor_arrow(cv, wx + 64, wy + 19, p)
    return cv


def scene_sigp(p):
    cv = frame_scene(p)
    stars(cv, p, [(8, 7), (20, 12), (31, 5), (122, 8), (136, 14), (142, 6)])
    hill(cv, 41, 1.2, 60, 0.8, p["hill"])
    wx, wy, ww, wh = 34, 5, 82, 32
    rounded_panel(cv, wx, wy, ww, wh, p["win"], p["winEdge"], 2)
    cv.rect(wx + 2, wy + 1, ww - 4, 5, p["winBar"])
    for i, col in enumerate((p["accent"], p["node"], p["winEdge"])):
        cv.rect(wx + 5 + i * 4, wy + 3, 2, 2, col)
    cv.rect(wx + ww - 12, wy + 3, 8, 2, p["winEdge"])
    # sidebar
    cv.rect(wx + 3, wy + 8, 12, 22, p["uiPanel"])
    for row in range(4):
        yy = wy + 10 + row * 5
        cv.rect(wx + 5, yy, 2, 2, p["accent"] if row == 0 else p["node"])
        cv.rect(wx + 9, yy, 4, 1, p["uiInk"])
    # dashboard tiles: 3 x 2
    for row in range(2):
        for col in range(3):
            tx = wx + 18 + col * 20
            ty = wy + 9 + row * 11
            rounded_panel(cv, tx, ty, 18, 9, p["uiPanelLight"], p["uiEdge"], 1)
            cv.rect(tx + 3, ty + 2, 3, 3, p["accent"] if (row, col) == (0, 0) else p["node"])
            cv.rect(tx + 8, ty + 2, 7, 1, p["uiInk"])
            cv.rect(tx + 3, ty + 6, 12, 1, p["uiEdge"])
    return cv


def scene_lfsystem(p):
    cv = frame_scene(p)
    stars(cv, p, [(8, 6), (18, 12), (30, 5), (120, 26), (132, 30), (10, 24), (140, 18)])
    hill(cv, 41, 1.2, 60, 0.8, p["hill"])
    wx, wy, ww, wh = 34, 5, 82, 32
    rounded_panel(cv, wx, wy, ww, wh, p["win"], p["winEdge"], 2)
    cv.rect(wx + 2, wy + 1, ww - 4, 5, p["winBar"])
    for i, col in enumerate((p["accent"], p["node"], p["winEdge"])):
        cv.rect(wx + 5 + i * 4, wy + 3, 2, 2, col)
    cv.rect(wx + ww - 12, wy + 3, 8, 2, p["winEdge"])
    # the entrance: wall, floor, door, doormat and doorbell
    cv.rect(wx + 2, wy + 6, ww - 4, 17, p["roomWallL"])       # wall, y 11..27
    cv.rect(wx + 2, wy + 23, ww - 4, 8, p["roomFloor"])       # floor, y 28..35
    cv.rect(wx + 2, wy + 23, ww - 4, 1, p["cream"])           # baseboard
    # door
    cv.rect(53, 12, 26, 16, p["cream"])
    cv.rect(55, 14, 22, 14, p["face"])
    cv.poly([(77, 14), (77, 28), (73, 28), (73, 14)], p["faceSide"])
    cv.rect(58, 17, 12, 8, p["win"])
    cv.rect(58, 17, 12, 1, p["winEdge"])
    cv.rect(58, 24, 12, 1, p["winEdge"])
    cv.rect(71, 21, 2, 3, p["accent"])
    # doormat: PT | EN
    cv.rect(52, 30, 28, 5, p["chip"])
    cv.rect(52, 30, 28, 1, p["uiEdge"])
    cv.rect(52, 34, 28, 1, p["uiEdge"])
    cv.text("PT", 55, 30, 1, p["cream"], "3")
    cv.rect(64, 31, 1, 3, p["uiEdge"])
    cv.text("EN", 67, 30, 1, p["cream"], "3")
    # wall sign and doorbell
    cv.text("LF", 84, 15, 1, p["cream"], "5")
    cv.rect(86, 22, 5, 5, p["chip"])
    cv.rect(88, 23, 2, 2, p["accent"])
    cv.rect(87, 25, 3, 1, p["uiEdge"])
    return cv


def chip_row(x, y, labels, p):
    out = []
    for label in labels:
        # 14px mono ≈ 8.43px advance + 0.4 tracking, 12px padding each side
        w = round(len(label) * 8.83 + 24)
        out.append(rrect(x, y, w, 28, 7, p["chip"], p["chipEdge"], 1.2))
        out.append(
            f'<text x="{x + w / 2:.0f}" y="{y + 19}" text-anchor="middle" font-family="{MONO}" '
            f'font-size="14" letter-spacing="0.4" fill="{p["chipText"]}">{html.escape(label)}</text>'
        )
        x += w + 8
    return x, "".join(out)


CARDS = {
    "framework": dict(
        pill="PROJECT / 01",
        eyebrow={"en": "FRAMEWORK · PYTHON", "pt": "FRAMEWORK · PYTHON"},
        title="LF Engineering Framework",
        desc={
            "en": [
                "Agent roles, workflows, protocols and schemas",
                "for AI-assisted engineering, shared across projects.",
            ],
            "pt": [
                "Papéis de agente, workflows, protocolos e esquemas",
                "para engenharia assistida por IA, entre projetos.",
            ],
        },
        chips=["11 AGENTS", "6 WORKFLOWS", "OPEN SOURCE"],
        cta={"en": "Repository ↗", "pt": "Repositório ↗"},
        scene=scene_framework,
    ),
    "engendrar": dict(
        pill="PROJECT / 02",
        eyebrow={"en": "CLIENT WORK · TYPESCRIPT", "pt": "CLIENTE · TYPESCRIPT"},
        title="EngendrarSystem",
        desc={
            "en": [
                "Corporate site and lead generation: per-route SEO,",
                "IBGE lookups and on-demand 3D previews.",
            ],
            "pt": [
                "Site institucional e geração de leads: SEO por rota,",
                "consultas ao IBGE e previews 3D sob demanda.",
            ],
        },
        chips=["REACT", "THREE.JS", "EXPRESS"],
        cta={"en": "Live site ↗", "pt": "Site ao vivo ↗"},
        scene=scene_engendrar,
    ),
    "sigp": dict(
        pill="PROJECT / 03",
        eyebrow={"en": "PERSONAL SYSTEM · DJANGO", "pt": "SISTEMA PESSOAL · DJANGO"},
        title="SIGP v3",
        desc={
            "en": [
                "Personal management system: Django REST API,",
                "React SPA, PostgreSQL and Swarm deploys.",
            ],
            "pt": [
                "Sistema de gestão pessoal: API Django REST,",
                "SPA em React, PostgreSQL e deploy em Swarm.",
            ],
        },
        chips=["DJANGO", "REACT", "POSTGRES"],
        cta={"en": "Repository ↗", "pt": "Repositório ↗"},
        scene=scene_sigp,
    ),
    "lfsystem": dict(
        pill="PROJECT / 04",
        eyebrow={"en": "EXPERIMENT · THREE.JS", "pt": "EXPERIMENTO · THREE.JS"},
        title="LF-System",
        desc={
            "en": [
                "Bilingual 3D room in React and Three.js —",
                "walk through the system and read it.",
            ],
            "pt": [
                "Quarto 3D bilíngue em React e Three.js —",
                "percorra o sistema e leia o conteúdo.",
            ],
        },
        chips=["REACT", "THREE.JS", "VITE"],
        cta={"en": "Repository ↗", "pt": "Repositório ↗"},
        scene=scene_lfsystem,
    ),
}


def build_card(name, lang="en", theme="dark"):
    p = DARK if theme == "dark" else LIGHT
    spec = CARDS[name]
    art = spec["scene"](p)
    art_svg = merge_rects(art)
    uid = f"{name}-{lang}-{theme}"
    clip = (
        f'<clipPath id="clip-{uid}"><path d="M16 0 H584 A16 16 0 0 1 600 16 V184 H0 V16 '
        f'A16 16 0 0 1 16 0 Z"/></clipPath>'
    )
    # chip/button row sits 22px under the description, 24px above the card edge
    chips_end, chips = chip_row(26, 332, spec["chips"], p)
    cta = spec["cta"][lang]
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{CARD_W}" height="{CARD_H}" '
        f'viewBox="0 0 {CARD_W} {CARD_H}" font-family="{SANS}">',
        f"<defs>{clip}</defs>",
        rrect(0.75, 0.75, CARD_W - 1.5, CARD_H - 1.5, 16, p["card"], p["border"], 1.5),
        f'<g clip-path="url(#clip-{uid})"><g transform="scale(4)">{art_svg}</g></g>',
        # the art covers the top half, so redraw the outline on top of it
        rrect(0.75, 0.75, CARD_W - 1.5, CARD_H - 1.5, 16, "none", p["border"], 1.5),
        # project pill — shares the 26px content axis with the text below
        rrect(26, 14, 106, 27, 13.5, p["pillBg"], p["pillEdge"], 1.2),
        f'<text x="79" y="31.5" text-anchor="middle" font-family="{MONO}" font-size="11.5" '
        f'letter-spacing="0.8" fill="{p["pillText"]}">{html.escape(spec["pill"])}</text>',
        # eyebrow
        f'<text x="26" y="216" font-family="{MONO}" font-size="14" letter-spacing="2" '
        f'fill="{p["eyebrow"]}">{html.escape(spec["eyebrow"][lang])}</text>',
        # title
        f'<text x="26" y="254" font-size="27" font-weight="600" fill="{p["title"]}">'
        f'{html.escape(spec["title"])}</text>',
    ]
    for i, line in enumerate(spec["desc"][lang]):
        out.append(
            f'<text x="26" y="{284 + i * 22}" font-size="17" fill="{p["desc"]}">{html.escape(line)}</text>'
        )
    out.append(chips)
    cta_w = round(len(cta) * 9.0 + 28)
    # same 28px height and baseline as the chips (y 332–360)
    out.append(rrect(574 - cta_w, 332, cta_w, 28, 8, p["accent"], p["accent"], 1.2))
    out.append(
        f'<text x="{574 - cta_w / 2:.0f}" y="351" text-anchor="middle" font-family="{MONO}" '
        f'font-size="14" letter-spacing="0.6" fill="{p["accent_text"]}">{html.escape(cta)}</text>'
    )
    out.append("</svg>")
    return "".join(out)


