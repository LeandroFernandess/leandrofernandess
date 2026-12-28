import math, random, sys
from gen_pixel import Canvas

W, H = 360, 104

DARK = dict(
    sky=["#0B0F12", "#0E1317", "#111820"],
    star_dim="#6F6A5E", star_mid="#A79C88", star="#EDE6D8",
    moon="#EDE6D8", moon_shade="#DDD1B9", moon_edge="#D9CDB5", moon_halo="#19212A",
    hillFar="#101619", hillMid="#151C23",
    tree="#090C0F",
    ground="#080B0E", floorShadow="#050709",
    desk="#28313A", deskTop="#46525E", legs="#20282F", shadow="#161D24",
    glow="#1D262F", outline="#040607",
    bezel="#2A333C", bezelLight="#55616D", screen="#0F1419",
    screenInk="#DCC49E", screenDim="#7E6640",
    body="#B08A5A", bodyDark="#8A6A41", bodyLight="#D6B98F",
    robotVisor="#0E1216", eye="#EDE6D8", robotChest="#1A1F24",
    leaf="#7F8B63", leafDark="#5C6749", pot="#6B5335", potRim="#B08A5A",
    frame="#3A444E", corner="#DCC49E",
    text="#EDE6D8", textDim="#D3C5AA",
)

LIGHT = dict(
    sky=["#F4EFE6", "#F1EADF", "#EEE6D8"],
    star_dim="#D2C6AF", star_mid="#B3A386", star="#8A7654",
    moon="#E2D1AE", moon_shade="#C6B189", moon_edge="#B9A278", moon_halo="#EBE2D0",
    hillFar="#EBE2D2", hillMid="#D9C9AE",
    tree="#86724F",
    ground="#D3C3A4", floorShadow="#C4B394",
    desk="#2A2F34", deskTop="#525B63", legs="#262C32", shadow="#31383E",
    glow="#E2D5BE", outline="#1E2226",
    bezel="#242A30", bezelLight="#5A6672", screen="#151A1F",
    screenInk="#DCC49E", screenDim="#8A7048",
    body="#B08A5A", bodyDark="#8A6A41", bodyLight="#D6B98F",
    robotVisor="#101418", eye="#F4EFE6", robotChest="#1C2126",
    leaf="#75825A", leafDark="#566146", pot="#6B5335", potRim="#B08A5A",
    frame="#C6B79C", corner="#8A6E45",
    text="#1B1F24", textDim="#3E352A",
)


def hill(cv, base, amp, period, phase, color):
    for x in range(cv.w):
        y = int(round(base + amp * math.sin(2 * math.pi * x / period + phase)))
        cv.vline(x, y, cv.h - 1, color)


def pine(cv, x, base, height, color):
    """Stepped conifer silhouette: rows grow by 2 every two steps, then a trunk."""
    widths = []
    for i in range(height):
        widths.append(2 * (i // 2) + 1)
    y = base - height + 1
    for i, w in enumerate(widths):
        half = w // 2
        for dx in range(-half, half + 1):
            cv.put(x + dx, y + i, color)


def sparkle(cv, x, y, color, mid):
    cv.put(x, y, color)
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        cv.put(x + dx, y + dy, mid)


def stamp(cv, spr, ox, oy, outline=None):
    filled = {}
    for y in range(spr.h):
        for x in range(spr.w):
            c = spr.px[y][x]
            if c:
                filled[(x, y)] = c
    if outline:
        for (x, y) in filled:
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                k = (x + dx, y + dy)
                if k not in filled:
                    cv.put(ox + k[0], oy + k[1], outline)
    for (x, y), c in filled.items():
        cv.put(ox + x, oy + y, c)


def robot_sprite(p):
    s = Canvas(21, 22)
    x, y = 1, 1
    s.rect(x + 8, y + 0, 2, 1, p["bodyLight"])
    s.rect(x + 9, y + 1, 1, 3, p["bodyDark"])
    s.rect(x + 3, y + 4, 12, 8, p["body"])
    s.rect(x + 3, y + 4, 12, 1, p["bodyLight"])
    s.rect(x + 14, y + 5, 1, 7, p["bodyDark"])
    s.rect(x + 5, y + 6, 8, 4, p["robotVisor"])
    s.rect(x + 6, y + 7, 2, 2, p["eye"])
    s.rect(x + 10, y + 7, 2, 2, p["eye"])
    s.rect(x + 8, y + 12, 2, 1, p["bodyDark"])
    s.rect(x + 2, y + 13, 14, 7, p["bodyDark"])
    s.rect(x + 2, y + 13, 14, 1, p["body"])
    s.rect(x + 6, y + 15, 6, 3, p["robotChest"])
    s.rect(x + 8, y + 16, 2, 1, p["bodyLight"])
    s.rect(x + 0, y + 14, 2, 4, p["body"])
    s.rect(x + 16, y + 14, 2, 4, p["body"])
    return s


def mug_sprite(p):
    s = Canvas(13, 9)
    x, y = 1, 1
    s.rect(x, y, 8, 7, p["bodyDark"])
    s.rect(x, y, 8, 1, p["body"])
    s.rect(x + 1, y + 1, 6, 1, p["robotVisor"])
    s.frame(x + 8, y + 2, 3, 4, p["body"])
    return s


def leaf(s, x, y, w, c):
    s.rect(x + 1, y - 1, w - 2, 1, c)
    s.rect(x, y, w, 1, c)
    s.rect(x + 1, y + 1, w - 2, 1, c)


def plant_sprite(p):
    # local origin: pot top-left at (5, 14); canvas 20x21
    s = Canvas(20, 21)
    x, y = 5, 14
    s.rect(x + 1, y, 8, 1, p["potRim"])
    s.rect(x, y + 1, 10, 4, p["pot"])
    s.rect(x, y + 1, 1, 4, p["potRim"])
    s.vline(x + 5, y - 8, y - 1, p["leafDark"])
    s.vline(x + 5, y - 12, y - 9, p["leafDark"])
    leaf(s, x - 5, y - 8, 6, p["leaf"])
    leaf(s, x + 7, y - 9, 6, p["leaf"])
    leaf(s, x - 2, y - 13, 8, p["leaf"])
    leaf(s, x + 3, y - 4, 6, p["leafDark"])
    return s


def build_hero(theme="dark", lang="en"):
    p = DARK if theme == "dark" else LIGHT
    cv = Canvas(W, H)

    cv.rect(0, 0, W, 30, p["sky"][0])
    cv.rect(0, 30, W, 22, p["sky"][1])
    cv.rect(0, 52, W, H - 52, p["sky"][2])

    # moon
    mx, my, mr = 340, 44, 9
    cv.ring(mx, my, mr, mr + 1, p["moon_edge"])
    cv.disc(mx, my, mr, p["moon"])
    for yy in range(my - mr, my + mr + 1):
        for xx in range(mx - mr, mx + mr + 1):
            if (xx - mx) ** 2 + (yy - my) ** 2 <= mr * mr:
                if (xx - (mx + 4)) ** 2 + (yy - (my - 4)) ** 2 > mr * mr:
                    cv.put(xx, yy, p["moon_shade"])
    cv.disc(mx - 3, my - 3, 1, p["moon_shade"])
    cv.disc(mx + 1, my + 3, 1, p["moon_shade"])

    # stars
    rnd = random.Random(11)
    placed = []
    tries = 0
    while len(placed) < 26 and tries < 6000:
        tries += 1
        x = rnd.randint(5, W - 6)
        y = rnd.randint(3, 52)
        if 20 <= x <= 342 and 4 <= y <= 50:
            continue
        if (x - mx) ** 2 + (y - my) ** 2 < (mr + 7) ** 2:
            continue
        if any((x - px) ** 2 + (y - py) ** 2 < 49 for px, py in placed):
            continue
        placed.append((x, y))
    for i, (x, y) in enumerate(placed):
        if i % 8 == 0:
            sparkle(cv, x, y, p["star"], p["star_mid"])
        elif i % 3 == 0:
            cv.put(x, y, p["star"])
        elif i % 3 == 1:
            cv.put(x, y, p["star_mid"])
        else:
            cv.put(x, y, p["star_dim"])

    # hills + pines
    hill(cv, 65, 2.0, 130, 0.4, p["hillFar"])
    hill(cv, 72, 2.4, 96, 2.2, p["hillMid"])
    for tx, th in ((18, 12), (33, 16), (50, 11), (311, 11), (327, 15), (344, 10)):
        base = int(round(72 + 2.4 * math.sin(2 * math.pi * tx / 96 + 2.2)))
        pine(cv, tx, base + 1, th, p["tree"])

    hill(cv, 92, 1.0, 240, 1.0, p["ground"])
    cv.rect(104, 93, 152, 2, p["floorShadow"])

    # desk
    dx0, dx1 = 96, 264
    cv.rect(dx0, 88, dx1 - dx0, 2, p["deskTop"])
    cv.rect(dx0, 90, dx1 - dx0, 2, p["desk"])
    # legs stop one pixel above the frame, with a contact shadow on the ground
    cv.rect(dx0 + 5, 92, 6, 9, p["legs"])
    cv.rect(dx1 - 11, 92, 6, 9, p["legs"])
    cv.rect(dx0 + 4, 101, 8, 2, p["floorShadow"])
    cv.rect(dx1 - 12, 101, 8, 2, p["floorShadow"])
    cv.rect(dx0 + 5, 92, 6, 1, p["deskTop"])
    cv.rect(dx1 - 11, 92, 6, 1, p["deskTop"])

    # contact shadows on the desk top
    cv.rect(114, 88, 30, 1, p["shadow"])
    cv.rect(150, 88, 60, 1, p["shadow"])
    cv.rect(210, 88, 46, 1, p["shadow"])

    # monitor
    mx0, my0 = 152, 52
    cv.frame(mx0 - 2, my0 - 2, 60, 32, p["glow"])
    cv.rect(mx0, my0, 56, 28, p["bezel"])
    cv.rect(mx0, my0, 56, 1, p["bezelLight"])
    cv.rect(mx0, my0, 1, 28, p["bezelLight"])
    cv.rect(mx0 + 4, my0 + 4, 48, 20, p["screen"])
    ink = p["screenInk"]
    cv.rect(mx0 + 9, my0 + 7, 1, 1, ink)
    cv.rect(mx0 + 10, my0 + 8, 1, 1, ink)
    cv.rect(mx0 + 9, my0 + 9, 1, 1, ink)
    cv.rect(mx0 + 13, my0 + 7, 29, 2, ink)
    cv.rect(mx0 + 7, my0 + 11, 20, 2, ink)
    cv.rect(mx0 + 11, my0 + 15, 25, 2, ink)
    cv.rect(mx0 + 11, my0 + 19, 17, 2, ink)
    cv.rect(mx0 + 7, my0 + 23, 6, 1, p["screenDim"])
    cv.rect(mx0 + 15, my0 + 23, 3, 1, p["screenDim"])
    cv.rect(mx0 + 23, my0 + 28, 10, 4, p["bezel"])
    cv.rect(mx0 + 11, my0 + 32, 34, 4, p["bezel"])
    cv.rect(mx0 + 11, my0 + 32, 34, 1, p["bezelLight"])

    stamp(cv, robot_sprite(p), 116, 67, p["outline"])
    stamp(cv, mug_sprite(p), 213, 80, p["outline"])
    stamp(cv, plant_sprite(p), 225, 69, p["outline"])

    name = "LEANDRO FERNANDES"
    nw = cv.text_width(name, 3, "5")
    cv.text(name, (W - nw) // 2, 9, 3, p["text"], "5")
    role = {"en": "FULL-STACK DEVELOPER", "pt": "DESENVOLVEDOR FULL-STACK"}[lang]
    rw = cv.text_width(role, 2, "5")
    cv.text(role, (W - rw) // 2, 34, 2, p["textDim"], "5")

    cv.frame(0, 0, W, H, p["frame"])
    for (cx, cy, dx, dy) in ((0, 0, 1, 1), (W - 1, 0, -1, 1), (0, H - 1, 1, -1), (W - 1, H - 1, -1, -1)):
        cv.rect(min(cx, cx + dx * 8), cy, 9, 1, p["corner"])
        cv.rect(cx, min(cy, cy + dy * 8), 1, 9, p["corner"])

    css = (
        "@keyframes blink{0%,55%{opacity:1}56%,100%{opacity:0}}"
        ".caret{animation:blink 1.1s steps(1) infinite}"
        "@media (prefers-reduced-motion:reduce){.caret{animation:none}}"
    )
    extra = (
        f'<rect class="caret" x="{mx0 + 31}" y="{my0 + 18}" width="4" height="5" fill="{p["screenInk"]}"/>'
    )
    return cv.svg(scale=4, css=css, extra=extra)


