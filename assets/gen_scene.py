"""Pixel-art scenes with built-in CSS motion.

Three different subjects, three different moods:
  * build_scene  - banner panel: a night desk on a terrace above the hills (135 x 100)
  * build_about  - About portrait: a window onto a city at night, a cat on the sill (84 x 104)
  * build_footer - closing strip: a lighthouse sweeping the sea (400 x 45)

Every animated element is its own pixel layer plus a keyframe rule, so the
static frame still reads when motion is off and the file stays a plain SVG.
"""

import math
import random

from gen_pixel import Canvas


class Scene:
    """A stack of pixel canvases, some of them animated by CSS class."""

    def __init__(self, w, h):
        self.w, self.h = w, h
        self.layers = []
        self.css = []
        self.defs = []

    def add(self, cv, cls=None, style=None):
        self.layers.append((cls, cv, style or ""))
        return cv

    def add_svg(self, markup):
        """Append raw SVG markup (gradients, glow) at this stack position."""
        self.layers.append((None, markup, ""))
        return markup

    def svg(self, scale=4):
        out = [
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w * scale}" '
            f'height="{self.h * scale}" viewBox="0 0 {self.w} {self.h}" '
            f'shape-rendering="crispEdges">'
        ]
        if self.css:
            out.append("<style>" + "".join(self.css) + "</style>")
        if self.defs:
            out.append("<defs>" + "".join(self.defs) + "</defs>")
        for cls, cv, style in self.layers:
            if isinstance(cv, str):
                out.append(cv)
                continue
            attrs = ""
            if cls:
                attrs += f' class="{cls}"'
            if style:
                attrs += f' style="{style}"'
            out.append(f"<g{attrs}>{cv.rects()}</g>")
        out.append("</svg>")
        return "".join(out)


# ---------------------------------------------------------------- helpers


def hill(cv, base, amp, period, phase, color, bottom=None):
    bottom = cv.h - 1 if bottom is None else bottom
    for x in range(cv.w):
        y = int(round(base + amp * math.sin(2 * math.pi * x / period + phase)))
        cv.vline(x, y, bottom, color)


def ridge_y(x, base, amp, period, phase):
    return int(round(base + amp * math.sin(2 * math.pi * x / period + phase)))


def pine(cv, x, base, height, color):
    widths = [2 * (i // 2) + 1 for i in range(height)]
    y = base - height + 1
    for i, w in enumerate(widths):
        half = w // 2
        for dx in range(-half, half + 1):
            cv.put(x + dx, y + i, color)


def sparkle(cv, x, y, color, mid):
    cv.put(x, y, color)
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        cv.put(x + dx, y + dy, mid)


def stamp(cv, spr, ox, oy):
    for y in range(spr.h):
        for x in range(spr.w):
            c = spr.px[y][x]
            if c:
                cv.put(ox + x, oy + y, c)


def sprite(rows, pal):
    h = len(rows)
    w = max(len(r) for r in rows)
    cv = Canvas(w, h)
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch != "." and ch in pal:
                cv.put(x, y, pal[ch])
    return cv


def add_rim(cv, color, offsets=((0, -1), (1, 0))):
    """One-pixel rim light just outside the silhouette (top / right by default)."""
    orig = [row[:] for row in cv.px]
    for y in range(cv.h):
        for x in range(cv.w):
            if orig[y][x] is None:
                continue
            for dx, dy in offsets:
                nx, ny = x + dx, y + dy
                if 0 <= nx < cv.w and 0 <= ny < cv.h and orig[ny][nx] is None:
                    cv.put(nx, ny, color)
    return cv


# ---------------------------------------------------------------- sprites


def robot_sprite(p):
    s = Canvas(21, 22)
    x, y = 1, 1
    s.rect(x + 8, y + 0, 2, 1, p["robot_hi"])
    s.rect(x + 9, y + 1, 1, 3, p["robot_dark"])
    s.rect(x + 3, y + 4, 12, 8, p["robot"])
    s.rect(x + 3, y + 4, 12, 1, p["robot_hi"])
    s.rect(x + 14, y + 5, 1, 7, p["robot_dark"])
    s.rect(x + 5, y + 6, 8, 4, p["visor"])
    s.rect(x + 6, y + 7, 2, 2, p["eye"])
    s.rect(x + 10, y + 7, 2, 2, p["eye"])
    s.rect(x + 8, y + 12, 2, 1, p["robot_dark"])
    s.rect(x + 2, y + 13, 14, 7, p["robot_dark"])
    s.rect(x + 2, y + 13, 14, 1, p["robot"])
    s.rect(x + 6, y + 15, 6, 3, p["chest"])
    s.rect(x + 8, y + 16, 2, 1, p["robot_hi"])
    s.rect(x + 0, y + 14, 2, 4, p["robot"])
    s.rect(x + 16, y + 14, 2, 4, p["robot"])
    return s


def mug_sprite(p):
    s = Canvas(13, 9)
    x, y = 1, 0
    s.rect(x, y, 8, 9, p["mug"])
    s.rect(x, y, 8, 1, p["mug_rim"])
    s.rect(x + 1, y + 1, 6, 1, p["mug_dark"])
    s.rect(x, y + 1, 1, 8, p["mug_hi"])
    s.rect(x + 7, y + 2, 1, 7, p["mug_dark"])
    s.frame(x + 8, y + 2, 3, 4, p["mug"])
    return s


def plant_sprite(p):
    s = Canvas(20, 21)
    # pot (rows 14..19)
    s.rect(5, 14, 10, 1, p["pot_rim"])
    s.rect(5, 15, 9, 4, p["pot"])
    s.rect(13, 15, 1, 4, p["pot_dark"])
    s.rect(6, 19, 7, 1, p["pot_dark"])
    s.rect(7, 14, 6, 1, p["pot_dark"])
    # centre blade
    s.put(9, 3, p["leaf_hi"])
    s.put(9, 4, p["leaf_hi"])
    for y in range(5, 14):
        s.put(9, y, p["leaf"])
        s.put(10, y, p["leaf_dark"])
    # left blade
    for y, x in ((13, 8), (12, 7), (11, 7), (10, 6), (9, 6), (8, 5), (7, 5), (6, 4)):
        s.put(x, y, p["leaf"])
        s.put(x + 1, y, p["leaf_dark"])
    # right blade
    for y, x in ((13, 12), (12, 12), (11, 13), (10, 13), (9, 14), (8, 14), (7, 15), (6, 15)):
        s.put(x, y, p["leaf_dark"])
        s.put(x + 1, y, p["leaf"])
    # two low leaves resting on the pot rim
    for (lx, ly, sgn) in ((3, 12, 1), (16, 12, -1)):
        s.put(lx, ly, p["leaf"])
        s.put(lx + sgn, ly + 1, p["leaf_dark"])
        s.put(lx + sgn, ly, p["leaf"])
        s.put(lx + 2 * sgn, ly + 1, p["leaf_dark"])
    return s


# ---------------------------------------------------------------- banner


BANNER = dict(
    sky=["#0B141C", "#0D1922", "#0F1E28", "#122430", "#152A37", "#18313F"],
    star_dim="#3E4C52", star_mid="#8B8674", star="#EDE6D8",
    moon="#EDE6D8", moon_shade="#D3C6AC", moon_dark="#BFB094",
    hill_far="#0E1E29", hill_mid="#142938", pine="#060C12",
    ground="#122029", ground_line="#0B161E", shade2="#0E1B24",
    desk_shadow="#0A151C", steam="#A7B0AC",
    desk_top="#4E6172", desk_lit="#6E8496", desk_front="#2E3E4C",
    desk_face_lit="#3F5464", leg="#22313D", leg_hi="#33485A",
    shadow="#0E1922",
    bezel="#202A35", bezel_hi="#445565", bezel_lo="#141D26",
    screen="#07131C", screen_hi="#12303F",
    ink="#E8D5A6", ink_dim="#8B774E", ink_hi="#F6EAC6",
    kb="#2E3D4A", kb_key="#60788C",
    mug="#C39A63", mug_dark="#8B6A3E", mug_rim="#E4C9A0", mug_hi="#D7B27C",
    leaf="#8C9A6E", leaf_dark="#5F6C4E", leaf_hi="#A9B98C",
    pot="#7A6040", pot_rim="#C39A63", pot_dark="#54412C",
    robot="#D2A96E", robot_dark="#A17C46", robot_hi="#F0D7AC",
    visor="#0A1116", eye="#F7F1E2", chest="#16202A", led="#F6CA70",
)


def _stars(cv, rnd, count, x0, x1, y0, y1, p, avoid=()):
    placed = []
    tries = 0
    while len(placed) < count and tries < 6000:
        tries += 1
        x = rnd.randint(x0, x1)
        y = rnd.randint(y0, y1)
        if any(a[0] <= x <= a[2] and a[1] <= y <= a[3] for a in avoid):
            continue
        if any((x - px) ** 2 + (y - py) ** 2 < 30 for px, py in placed):
            continue
        placed.append((x, y))
    for i, (x, y) in enumerate(placed):
        if i % 9 == 0:
            sparkle(cv, x, y, p["star"], p["star_mid"])
        elif i % 3 == 0:
            cv.put(x, y, p["star"])
        elif i % 3 == 1:
            cv.put(x, y, p["star_mid"])
        else:
            cv.put(x, y, p["star_dim"])
    return placed


def _moon(cv, p, mx, my, mr):
    cv.disc(mx, my, mr, p["moon"])
    for yy in range(my - mr, my + mr + 1):
        for xx in range(mx - mr, mx + mr + 1):
            if (xx - mx) ** 2 + (yy - my) ** 2 <= mr * mr:
                if (xx - (mx + 4)) ** 2 + (yy - (my - 4)) ** 2 > mr * mr:
                    cv.put(xx, yy, p["moon_shade"])
    for cx, cy, r in ((mx - 2, my + 2, 1), (mx + 2, my - 1, 0)):
        cv.disc(cx, cy, r, p["moon_dark"])


def build_scene(theme="dark"):
    """Banner panel, 135 x 100 grid (540 x 400 px): night desk above the hills."""
    p = BANNER
    sc = Scene(135, 100)

    bg = Canvas(135, 100)
    heights = [10, 10, 9, 9, 10, 10]
    y = 0
    for i, hgt in enumerate(heights):
        bg.rect(0, y, 135, hgt, p["sky"][i])
        if i:                              # 2px checker dither across the seam
            for dy in (y - 1, y):
                col = p["sky"][i - 1] if dy == y else p["sky"][i]
                for dx in range(2 * (dy % 2), 135, 4):
                    bg.rect(dx, dy, 2, 1, col)
        y += hgt

    mx, my, mr = 108, 19, 8
    _moon(bg, p, mx, my, mr)
    stars = _stars(bg, random.Random(23), 22, 3, 131, 2, 46, p,
                   avoid=((94, 6, 123, 32),))

    # hills drop to the dark ground at y=76
    hill(bg, 50, 1.4, 96, 0.5, p["hill_far"], bottom=76)
    hill(bg, 54, 1.8, 60, 2.3, p["hill_mid"], bottom=76)
    for tx, th in ((6, 9), (16, 12), (28, 8), (122, 10), (131, 7), (112, 6)):
        by = ridge_y(tx, 54, 1.8, 60, 2.3) + 1
        pine(bg, tx, by, th, p["pine"])

    # ground + tufts
    bg.rect(0, 76, 135, 24, p["ground"])
    for (gx, gy) in ((7, 84), (12, 90), (44, 87), (70, 93), (96, 86), (126, 91), (58, 97)):
        bg.rect(gx, gy, 2, 1, p["ground_line"])
        bg.put(gx + 1, gy - 1, p["ground_line"])

    sc.add(bg)

    # --- desk and objects on their own layer ---------------------------
    fg = Canvas(135, 100)
    # soft shade under the desk (two steps, not a black slab)
    fg.rect(22, 80, 98, 3, p["desk_shadow"])
    fg.rect(24, 83, 94, 2, p["shade2"])

    # legs + top
    fg.rect(25, 80, 5, 13, p["leg"])
    fg.rect(114, 80, 5, 13, p["leg"])
    fg.rect(25, 80, 1, 13, p["leg_hi"])
    fg.rect(114, 80, 1, 13, p["leg_hi"])
    fg.rect(23, 92, 9, 2, p["desk_shadow"])
    fg.rect(112, 92, 9, 2, p["desk_shadow"])
    fg.rect(20, 76, 102, 3, p["desk_top"])
    fg.rect(48, 76, 46, 3, p["desk_lit"])
    fg.rect(20, 79, 102, 2, p["desk_front"])
    fg.rect(54, 79, 36, 2, p["desk_face_lit"])

    # contact shadows on the desk top
    for (sx, sw) in ((24, 22), (55, 32), (85, 14), (100, 21)):
        fg.rect(sx, 76, sw, 1, p["shadow"])

    # monitor: bezel 40 x 24 at (52, 42), screen 32 x 16 at (56, 46)
    bx0, by0 = 52, 42
    fg.rect(bx0, by0, 40, 24, p["bezel"])
    fg.rect(bx0, by0, 40, 1, p["bezel_hi"])
    fg.rect(bx0, by0, 1, 24, p["bezel_hi"])
    fg.rect(bx0 + 39, by0, 1, 24, p["bezel_lo"])
    fg.rect(bx0, by0 + 23, 40, 1, p["bezel_lo"])
    fg.rect(56, 46, 32, 16, p["screen"])
    fg.rect(56, 46, 32, 1, p["screen_hi"])
    fg.rect(68, 66, 8, 6, p["bezel"])
    fg.rect(68, 66, 1, 6, p["bezel_hi"])
    fg.rect(58, 72, 28, 4, p["bezel"])
    fg.rect(58, 72, 28, 1, p["bezel_hi"])
    fg.rect(57, 75, 30, 1, p["shadow"])

    # keyboard + mouse
    fg.rect(56, 77, 26, 2, p["kb"])
    fg.rect(56, 77, 26, 1, p["kb_key"])
    for kx in range(58, 80, 2):
        fg.put(kx, 77, p["kb"])
    fg.rect(85, 77, 3, 2, p["kb"])
    fg.put(86, 77, p["kb_key"])

    # objects (bottoms at y=75, desk top at 76)
    stamp(fg, robot_sprite(p), 24, 55)
    stamp(fg, plant_sprite(p), 101, 56)
    stamp(fg, mug_sprite(p), 86, 67)

    sc.defs.append(
        f'<radialGradient id="sglow" cx="72" cy="54" r="36" gradientUnits="userSpaceOnUse">'
        f'<stop offset="0" stop-color="{p["screen_hi"]}" stop-opacity="0.32"/>'
        f'<stop offset="1" stop-color="{p["screen_hi"]}" stop-opacity="0"/></radialGradient>'
        f'<radialGradient id="sbloom" cx="72" cy="52" r="30" gradientUnits="userSpaceOnUse">'
        f'<stop offset="0" stop-color="{p["ink"]}" stop-opacity="0.10"/>'
        f'<stop offset="1" stop-color="{p["ink"]}" stop-opacity="0"/></radialGradient>'
    )
    sc.add_svg('<circle cx="72" cy="54" r="36" fill="url(#sglow)"/>')
    sc.add(fg)
    sc.add_svg('<circle cx="72" cy="54" r="30" fill="url(#sbloom)"/>')

    # --- motion layers -------------------------------------------------
    css = sc.css
    css.append("@keyframes tw{0%,100%{opacity:.18}45%{opacity:1}}")
    css.append(".twa{animation:tw 3.8s ease-in-out infinite}")
    css.append(".twb{animation:tw 5.3s ease-in-out infinite;animation-delay:-2.2s}")

    tw_a, tw_b = Canvas(135, 100), Canvas(135, 100)
    for i, (x, y) in enumerate(stars):
        if i % 5 == 0:
            tw_a.put(x, y, p["star"])
        elif i % 5 == 2:
            tw_b.put(x, y, p["star"])
    sc.add(tw_a, "twa")
    sc.add(tw_b, "twb")

    # screen lines appear one after another, then wipe
    dur = 9.0
    lines = [
        [(58, 49, 1), (60, 49, 11)],
        [(60, 52, 7), (68, 52, 4)],
        [(60, 55, 3), (64, 55, 12)],
        [(60, 58, 15)],
        [(60, 61, 6), (67, 61, 3)],
    ]
    starts = [0.9, 1.8, 2.7, 3.6, 4.5]
    for i, segs in enumerate(lines):
        cv = Canvas(135, 100)
        for j, (lx, ly, lw) in enumerate(segs):
            col = p["ink_dim"] if (i == 1 and j == 1) or (i == 2 and j == 0) or (i == 4 and j == 1) else p["ink"]
            cv.rect(lx, ly, lw, 1, col)
        s = starts[i]
        a, b = s / dur * 100, (s + 0.15) / dur * 100
        c, d = 93.0, 96.0
        css.append(
            f"@keyframes ln{i}{{0%,{a:.1f}%{{opacity:0}}{b:.1f}%,{c:.0f}%{{opacity:1}}"
            f"{d:.0f}%,100%{{opacity:0}}}}"
        )
        css.append(f".ln{i}{{animation:ln{i} {dur}s steps(1,end) infinite}}")
        sc.add(cv, f"ln{i}")

    cur = Canvas(135, 100)
    cur.rect(71, 61, 1, 1, p["ink_hi"])
    css.append("@keyframes cur{0%,49%{opacity:1}50%,99%{opacity:.1}100%{opacity:1}}")
    css.append(".cur{animation:cur 1.1s steps(1,end) infinite}")
    sc.add(cur, "cur")

    # robot eyes blink (lids painted in visor colour); robot stamped at (24, 55)
    lid = Canvas(135, 100)
    lid.rect(31, 63, 2, 2, p["visor"])
    lid.rect(35, 63, 2, 2, p["visor"])
    css.append("@keyframes lid{0%,90%{opacity:0}91%,94%{opacity:1}95%,100%{opacity:0}}")
    css.append(".lid{animation:lid 6.4s steps(1,end) infinite}")
    sc.add(lid, "lid")

    # antenna LED
    led = Canvas(135, 100)
    led.rect(33, 56, 2, 1, p["led"])
    css.append("@keyframes ledp{0%,55%{opacity:1}60%,100%{opacity:.15}}")
    css.append(".ledp{animation:ledp 2.8s steps(1,end) infinite}")
    sc.add(led, "ledp")

    # steam from the mug (rim at y 67, x 86..98; keep right of the monitor bezel)
    css.append("@keyframes steam{0%{opacity:0;transform:translateY(0)}"
               "25%{opacity:.8}100%{opacity:0;transform:translateY(-5px)}}")
    for i, (px, py) in enumerate(((92, 64), (95, 63), (97, 64))):
        cv = Canvas(135, 100)
        cv.put(px, py, p["steam"])
        cv.put(px, py + 1, p["steam"])
        css.append(f".st{i}{{animation:steam 3.6s linear infinite;animation-delay:-{i * 1.2:.1f}s}}")
        sc.add(cv, f"st{i}")

    # shooting star on the left half of the sky
    shoot = Canvas(135, 100)
    shoot.put(40, 12, p["star"])
    shoot.put(38, 11, p["star_mid"])
    shoot.put(36, 10, p["star_dim"])
    css.append(
        "@keyframes shoot{0%,90%{opacity:0;transform:translate(0,0)}"
        "91%{opacity:1;transform:translate(0,0)}97%{opacity:1;transform:translate(31px,18px)}"
        "98%,100%{opacity:0;transform:translate(31px,18px)}}"
    )
    css.append(".shoot{animation:shoot 13s linear infinite}")
    sc.add(shoot, "shoot")

    return sc


# ---------------------------------------------------------------- about


ABOUT_LIGHT = dict(
    wall="#F2EBDD", wall_lo="#EAE0CD", wall_line="#D8CCB4",
    frame="#C7B18A", frame_hi="#E9D9B8", frame_lo="#A18A64",
    reveal="#C9B592",
    sill_top="#EBDDC2", sill_front="#CDB791", sill_shadow="#B09872",
    sky=["#0E1A24", "#101F2B", "#152A38"],
    star_dim="#3E4C52", star_mid="#8B8674", star="#EDE6D8",
    moon="#EDE6D8", moon_shade="#CFC2A7",
    far="#1E2F3B", far_edge="#2A3F4C",
    near="#101B23", near_edge="#1E2E3A",
    win_warm="#E8B266", win_teal="#63C6D8",
    cat="#06090C", cat_rim="#46596A",
    book1="#2E8FA3", book1_hi="#4BA8BC", book1_lo="#1D6573",
    book2="#C8995A", book2_hi="#E0B479", book2_lo="#9A7038",
    pages="#EFE3C8", page_line="#D3C3A0", bookmark="#B86A55",
    red="#E0664A",
)

ABOUT_DARK = dict(
    wall="#11171C", wall_lo="#0C1115", wall_line="#1E2932",
    frame="#3A464F", frame_hi="#5C6E7C", frame_lo="#1D262E",
    reveal="#1F2A33",
    sill_top="#3A464F", sill_front="#232D36", sill_shadow="#0A0F13",
    sky=["#0E1A24", "#101F2B", "#152A38"],
    star_dim="#3E4C52", star_mid="#8B8674", star="#EDE6D8",
    moon="#EDE6D8", moon_shade="#CFC2A7",
    far="#1E2F3B", far_edge="#2A3F4C",
    near="#101B23", near_edge="#1E2E3A",
    win_warm="#E8B266", win_teal="#63C6D8",
    cat="#06090C", cat_rim="#46596A",
    book1="#2E8FA3", book1_hi="#4BA8BC", book1_lo="#1D6573",
    book2="#C8995A", book2_hi="#E0B479", book2_lo="#9A7038",
    pages="#EFE3C8", page_line="#D3C3A0", bookmark="#B86A55",
    red="#E0664A",
)

CAT = [
    "..#......#......",
    ".##......##.....",
    ".###....###.....",
    ".###########....",
    ".###########....",
    ".###########....",
    "..#########.....",
    "...#######......",
    "..##########....",
    ".############...",
    ".############...",
    ".############...",
    ".############...",
    ".############...",
    ".############...",
]

FAR_BLOCKS = [(9, 15, 58), (15, 22, 51), (22, 29, 56), (29, 35, 61), (35, 40, 54),
              (43, 50, 48), (50, 57, 55), (57, 63, 52), (63, 69, 58), (69, 74, 60)]
NEAR_BLOCKS = [(9, 15, 66), (15, 22, 70), (22, 28, 64), (28, 35, 68), (35, 40, 71),
               (43, 49, 63), (49, 56, 67), (56, 62, 65), (62, 68, 70), (68, 74, 66)]


def build_about(theme="light"):
    """About portrait, 84 x 104 grid (336 x 416 px): a window on the city at night."""
    p = ABOUT_LIGHT if theme == "light" else ABOUT_DARK
    sc = Scene(84, 104)

    base = Canvas(84, 104)
    base.rect(0, 0, 84, 104, p["wall"])
    base.rect(0, 90, 84, 14, p["wall_lo"])
    base.rect(0, 97, 84, 1, p["wall_line"])

    # glass: sky bands (x 9..74, y 7..80)
    base.rect(9, 7, 66, 20, p["sky"][0])
    base.rect(9, 27, 66, 23, p["sky"][1])
    base.rect(9, 50, 66, 31, p["sky"][2])

    # crescent moon
    base.disc(61, 18, 6, p["moon"])
    base.disc(64, 16, 6, p["sky"][0])

    stars = _stars(base, random.Random(41), 22, 10, 73, 8, 46, p,
                   avoid=((53, 8, 73, 27),))

    # far skyline
    for (x0, x1, top) in FAR_BLOCKS:
        base.rect(x0, top, x1 - x0, 81 - top, p["far"])
        base.rect(x0, top, x1 - x0, 1, p["far_edge"])
    base.vline(19, 46, 50, p["far_edge"])
    base.vline(46, 43, 47, p["far_edge"])
    base.put(19, 45, p["red"])

    # near skyline
    for (x0, x1, top) in NEAR_BLOCKS:
        base.rect(x0, top, x1 - x0, 81 - top, p["near"])
        base.rect(x0, top, x1 - x0, 1, p["near_edge"])

    # window frame (bevel)
    base.rect(6, 4, 3, 80, p["frame"])
    base.rect(75, 4, 3, 80, p["frame"])
    base.rect(6, 4, 72, 3, p["frame"])
    base.rect(6, 81, 72, 3, p["frame"])
    base.rect(6, 4, 72, 1, p["frame_hi"])
    base.rect(6, 4, 1, 80, p["frame_hi"])
    base.rect(77, 5, 1, 79, p["frame_lo"])
    base.rect(6, 83, 72, 1, p["frame_lo"])

    # mullions
    base.rect(41, 7, 2, 74, p["frame"])
    base.rect(41, 7, 1, 74, p["frame_hi"])
    base.rect(9, 25, 66, 2, p["frame"])
    base.rect(9, 25, 66, 1, p["frame_hi"])

    # inner reveal shadow: gives the wall some thickness around the glass
    base.rect(9, 7, 66, 1, p["reveal"])
    base.rect(9, 7, 1, 74, p["reveal"])

    # sill
    base.rect(3, 84, 78, 2, p["sill_top"])
    base.rect(3, 86, 78, 2, p["sill_front"])
    base.rect(3, 88, 78, 1, p["sill_shadow"])
    base.rect(3, 84, 78, 1, p["frame_hi"])

    # contact shadows on the sill top, then the books
    base.rect(9, 84, 16, 1, p["sill_shadow"])
    base.rect(43, 84, 20, 1, p["sill_shadow"])
    base.rect(10, 80, 14, 4, p["book1"])
    base.rect(10, 80, 14, 1, p["book1_hi"])
    base.rect(10, 83, 14, 1, p["book1_lo"])
    base.rect(12, 81, 11, 2, p["pages"])
    base.rect(12, 82, 11, 1, p["page_line"])
    base.rect(10, 81, 2, 2, p["book1_lo"])

    base.rect(12, 76, 10, 4, p["book2"])
    base.rect(12, 76, 10, 1, p["book2_hi"])
    base.rect(12, 79, 10, 1, p["book2_lo"])
    base.rect(14, 77, 7, 2, p["pages"])
    base.rect(14, 78, 7, 1, p["page_line"])
    base.rect(12, 77, 2, 2, p["book2_lo"])

    # ribbon bookmark hanging from the top book
    base.rect(22, 77, 1, 6, p["bookmark"])

    # cat silhouette with a rim light
    cat = sprite(CAT, {"#": p["cat"]})
    add_rim(cat, p["cat_rim"])
    stamp(base, cat, 44, 70)

    sc.add(base)

    # --- motion --------------------------------------------------------
    css = sc.css

    tw_a, tw_b = Canvas(84, 104), Canvas(84, 104)
    for i, (x, y) in enumerate(stars):
        if i % 4 == 0:
            tw_a.put(x, y, p["star"])
        elif i % 4 == 2:
            tw_b.put(x, y, p["star"])
    css.append("@keyframes tw{0%,100%{opacity:.2}45%{opacity:1}}")
    css.append(".twa{animation:tw 4.4s ease-in-out infinite}")
    css.append(".twb{animation:tw 5.9s ease-in-out infinite;animation-delay:-2.3s}")
    sc.add(tw_a, "twa")
    sc.add(tw_b, "twb")

    # city windows, three independent groups
    rnd = random.Random(5)
    groups = [Canvas(84, 104), Canvas(84, 104), Canvas(84, 104)]
    n = 0
    for (x0, x1, top) in NEAR_BLOCKS:
        for wy in range(top + 2, 80, 3):
            for wx in range(x0 + 1, x1 - 1, 2):
                if 43 <= wx <= 67 and wy >= 68:
                    continue
                if rnd.random() < 0.30:
                    col = p["win_teal"] if rnd.random() < 0.12 else p["win_warm"]
                    groups[n % 3].put(wx, wy, col)
                    n += 1
    css.append("@keyframes lit{0%,22%{opacity:1}34%{opacity:.15}52%{opacity:1}100%{opacity:1}}")
    for i, cv in enumerate(groups):
        css.append(f".w{i}{{animation:lit {11 + i * 3}s steps(1,end) infinite;"
                   f"animation-delay:-{i * 3.4:.1f}s}}")
        sc.add(cv, f"w{i}")

    # red aviation light on the tallest antenna
    red = Canvas(84, 104)
    red.put(19, 45, p["red"])
    css.append("@keyframes redl{0%,55%{opacity:1}60%,100%{opacity:.1}}")
    css.append(".redl{animation:redl 2.4s steps(1,end) infinite}")
    sc.add(red, "redl")

    # tail curling up from the sill, tip swishing
    tail = Canvas(84, 104)
    for (tx, ty) in ((56, 84), (57, 84), (58, 84), (59, 84), (60, 84), (61, 83),
                     (61, 82), (62, 81), (62, 80), (61, 79), (60, 78)):
        tail.put(tx, ty, p["cat"])
    for (tx, ty) in ((60, 79), (61, 78), (62, 80), (62, 81), (61, 82)):
        tail.put(tx, ty, p["cat_rim"])
    css.append("@keyframes tail{0%,30%{transform:translate(0,0)}31%,60%{transform:translate(1px,-1px)}"
               "61%,100%{transform:translate(0,0)}}")
    css.append(".tail{animation:tail 5.4s steps(1,end) infinite}")
    sc.add(tail, "tail")

    return sc


# ---------------------------------------------------------------- footer


FOOT_DARK = dict(
    sky=["#0A1218", "#0D1921", "#11212B"],
    star_dim="#39444C", star_mid="#857F71", star="#EDE6D8",
    sea=["#14303C", "#102733", "#0D1F29"],
    sea_line="#2E4B57", wave="#1B3C4A", wave_hi="#2C5666",
    cliff="#16242E", cliff_hi="#2C4050", cliff_lo="#0B151C",
    tower_dark="#232D36", tower_hi="#48586A", tower_lo="#121A21",
    cream="#E8DCC2", cream_lo="#C3B390",
    lamp="#F6D892", lamp_hi="#FCE9B8",
    beam="#FFEFC2", refl="#E8C98C",
    boat="#05090C", sail="#E4D8BE", sail_lo="#B9AC92",
    boat_lamp="#F2C56D",
)

FOOT_LIGHT = dict(
    sky=["#F6F1E6", "#F1E8D8", "#EADFCB"],
    star_dim="#DDD2BD", star_mid="#CDBFA4", star="#C4B493",
    sea=["#B7D2D4", "#A8C8CB", "#9ABDC1"],
    sea_line="#7FA9AE", wave="#8FB6BA", wave_hi="#CBE0DF",
    cliff="#C2AC88", cliff_hi="#D9C6A4", cliff_lo="#9C8763",
    tower_dark="#39434B", tower_hi="#55626E", tower_lo="#252D34",
    cream="#F8F1E1", cream_lo="#D8C8A6",
    lamp="#F6D08A", lamp_hi="#FDEBC0",
    beam="#D99A3E", refl="#E2B877",
    boat="#3A4249", sail="#FBF6EA", sail_lo="#D9D0BC",
    boat_lamp="#E9A94E",
)


def build_footer(theme="dark"):
    """Closing strip, 400 x 45 grid (1600 x 180 px): a lighthouse sweeping the sea."""
    p = FOOT_DARK if theme == "dark" else FOOT_LIGHT
    sc = Scene(400, 45)

    bg = Canvas(400, 45)
    bg.rect(0, 0, 400, 10, p["sky"][0])
    bg.rect(0, 10, 400, 10, p["sky"][1])
    bg.rect(0, 20, 400, 10, p["sky"][2])
    stars = []
    if theme == "dark":
        stars = _stars(bg, random.Random(53), 30, 3, 395, 1, 25, p,
                       avoid=((296, 0, 400, 45),))

    # sea
    bg.rect(0, 30, 400, 5, p["sea"][0])
    bg.rect(0, 35, 400, 5, p["sea"][1])
    bg.rect(0, 40, 400, 5, p["sea"][2])
    bg.rect(0, 30, 400, 1, p["sea_line"])
    rnd = random.Random(19)
    for _ in range(34):
        wx = rnd.randint(1, 290)
        wy = rnd.randint(32, 43)
        ww = rnd.randint(3, 9)
        col = p["wave_hi"] if rnd.random() < 0.25 else p["wave"]
        bg.rect(wx, wy, ww, 1, col)

    sc.add(bg)

    # glow sits behind the cliff and the tower
    sc.defs.append(
        f'<radialGradient id="lgl" cx="339" cy="6" r="16" gradientUnits="userSpaceOnUse">'
        f'<stop offset="0" stop-color="{p["lamp_hi"]}" stop-opacity="0.55"/>'
        f'<stop offset="1" stop-color="{p["lamp_hi"]}" stop-opacity="0"/></radialGradient>'
    )
    sc.add_svg('<circle cx="339" cy="6" r="16" fill="url(#lgl)"/>')

    fg = Canvas(400, 45)
    # cliff: stepped profile rising towards the right
    for (x0, y) in ((300, 42), (304, 38), (308, 34), (312, 29), (316, 25), (318, 22)):
        fg.rect(x0, y, 400 - x0, 45 - y, p["cliff"])
        fg.rect(x0, y, 400 - x0, 1, p["cliff_hi"])
    for (rx, ry, rw) in ((326, 30, 9), (352, 34, 12), (372, 27, 8), (388, 38, 10),
                         (336, 40, 8), (360, 41, 14), (304, 43, 5), (378, 41, 12)):
        fg.rect(rx, ry, rw, 1, p["cliff_lo"])

    # lighthouse: tower rows 11..22, tapering upward
    for y in range(11, 23):
        hw = 3 + (22 - y) // 6
        x0, x1 = 339 - hw, 339 + hw + 1
        band = p["cream"] if ((y - 11) // 4) % 2 == 0 else p["tower_dark"]
        fg.rect(x0, y, x1 - x0, 1, band)
        fg.put(x1 - 1, y, p["tower_lo"])
        fg.put(x0, y, p["tower_hi"] if band == p["tower_dark"] else p["cream"])
    fg.rect(338, 19, 3, 4, p["tower_lo"])   # door
    fg.rect(339, 15, 1, 2, p["lamp"])       # small window
    # gallery
    fg.rect(332, 9, 15, 2, p["tower_dark"])
    fg.rect(332, 9, 15, 1, p["tower_hi"])
    # lantern room
    fg.rect(335, 5, 8, 4, p["lamp"])
    for fx in (335, 338, 342):
        fg.rect(fx, 5, 1, 4, p["tower_dark"])
    fg.rect(336, 6, 2, 2, p["lamp_hi"])
    # roof + finial
    fg.rect(336, 3, 6, 2, p["tower_dark"])
    fg.rect(337, 2, 4, 1, p["tower_dark"])
    fg.rect(338, 0, 2, 2, p["tower_dark"])
    fg.rect(336, 3, 6, 1, p["tower_hi"])

    # sailboat near the horizon
    fg.rect(58, 34, 15, 2, p["boat"])
    fg.rect(60, 33, 11, 1, p["boat"])
    fg.put(56, 35, p["boat"])
    fg.put(74, 35, p["boat"])
    fg.vline(64, 25, 33, p["boat"])
    for i, w in enumerate((1, 2, 3, 4, 5)):
        fg.rect(65, 27 + i, w, 1, p["sail"])
    for i, w in enumerate((1, 2, 3)):
        fg.rect(63 - w, 30 + i, w, 1, p["sail_lo"])

    sc.add(fg)

    # --- motion --------------------------------------------------------
    css = sc.css
    if stars:
        css.append("@keyframes tw{0%,100%{opacity:.2}45%{opacity:1}}")
        css.append(".twa{animation:tw 4.6s ease-in-out infinite}")
        css.append(".twb{animation:tw 6.1s ease-in-out infinite;animation-delay:-2.6s}")
        tw_a, tw_b = Canvas(400, 45), Canvas(400, 45)
        for i, (x, y) in enumerate(stars):
            if i % 4 == 0:
                tw_a.put(x, y, p["star"])
            elif i % 4 == 2:
                tw_b.put(x, y, p["star"])
        sc.add(tw_a, "twa")
        sc.add(tw_b, "twb")

    # sea sparkle drifting in two layers
    css.append("@keyframes flow{from{transform:translateX(0)}to{transform:translateX(7px)}}")
    rnd = random.Random(17)
    for i in range(2):
        cv = Canvas(400, 45)
        for _ in range(14):
            wx = rnd.randint(2, 286)
            wy = rnd.randint(32 + i, 43)
            ww = rnd.randint(3, 8)
            cv.rect(wx, wy, ww, 1, p["wave_hi"] if rnd.random() < 0.25 else p["wave"])
        css.append(f".flow{i}{{animation:flow {9 + i * 4}s linear infinite alternate}}")
        sc.add(cv, f"flow{i}")

    # warm shimmer near the cliff where the beam rakes the water
    sh = Canvas(400, 45)
    for i, yy in enumerate((33, 35, 37, 39, 41, 43)):
        w = 3 + (i % 3) * 3
        sh.rect(296 - w + (i % 2) * 2, yy, w, 1, p["refl"])
    css.append("@keyframes bob{0%,100%{opacity:.22}50%{opacity:.62}}")
    css.append(".shimmer{animation:bob 4.2s ease-in-out infinite}")
    sc.add(sh, "shimmer")

    # light beam, rotating around the lantern
    sc.defs.append(
        f'<linearGradient id="bnL" x1="339" y1="6" x2="20" y2="6" gradientUnits="userSpaceOnUse">'
        f'<stop offset="0" stop-color="{p["beam"]}" stop-opacity="0.38"/>'
        f'<stop offset="1" stop-color="{p["beam"]}" stop-opacity="0"/></linearGradient>'
        f'<linearGradient id="bnR" x1="339" y1="6" x2="400" y2="6" gradientUnits="userSpaceOnUse">'
        f'<stop offset="0" stop-color="{p["beam"]}" stop-opacity="0.28"/>'
        f'<stop offset="1" stop-color="{p["beam"]}" stop-opacity="0"/></linearGradient>'
    )
    css.append("@keyframes spin{to{transform:rotate(360deg)}}")
    css.append(".beam{animation:spin 26s linear infinite;transform-origin:339px 6px}")
    sc.add_svg(
        '<g class="beam">'
        '<polygon points="339,5 0,-16 0,28" fill="url(#bnL)"/>'
        '<polygon points="339,5 400,-16 400,28" fill="url(#bnR)"/>'
        "</g>"
    )
    return sc
