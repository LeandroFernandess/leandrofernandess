"""Shared pixel-art night desk scenes for the banner and the About illustration."""

import math
import random

from gen_pixel import Canvas

DARK = dict(
    sky=["#0B0F12", "#0E1317", "#111820"],
    star_dim="#6F6A5E", star_mid="#A79C88", star="#EDE6D8",
    moon="#EDE6D8", moon_shade="#DDD1B9", moon_edge="#D9CDB5",
    hillFar="#101619", hillMid="#151C23",
    tree="#090C0F", ground="#080B0E", floorShadow="#050709",
    desk="#28313A", deskTop="#46525E", legs="#20282F", shadow="#161D24",
    glow="#1D262F",
    bezel="#2A333C", bezelLight="#55616D", screen="#0F1419",
    screenInk="#DCC49E", screenDim="#7E6640",
    body="#B08A5A", bodyDark="#8A6A41", bodyLight="#D6B98F",
    robotVisor="#0E1216", eye="#EDE6D8", robotChest="#1A1F24",
    leaf="#7F8B63", leafDark="#5C6749", pot="#6B5335", potRim="#B08A5A",
    outline="#040607",
)

LIGHT = dict(
    sky=["#F4EFE6", "#F1EADF", "#EEE6D8"],
    star_dim="#D2C6AF", star_mid="#B3A386", star="#8A7654",
    moon="#E2D1AE", moon_shade="#C6B189", moon_edge="#B9A278",
    hillFar="#EBE2D2", hillMid="#D9C9AE",
    tree="#86724F", ground="#D3C3A4", floorShadow="#C4B394",
    desk="#2A2F34", deskTop="#525B63", legs="#262C32", shadow="#31383E",
    glow="#E2D5BE",
    bezel="#242A30", bezelLight="#5A6672", screen="#151A1F",
    screenInk="#DCC49E", screenDim="#8A7048",
    body="#B08A5A", bodyDark="#8A6A41", bodyLight="#D6B98F",
    robotVisor="#101418", eye="#F4EFE6", robotChest="#1C2126",
    leaf="#75825A", leafDark="#566146", pot="#6B5335", potRim="#B08A5A",
    outline="#1E2226",
)


def hill(cv, base, amp, period, phase, color):
    for x in range(cv.w):
        y = int(round(base + amp * math.sin(2 * math.pi * x / period + phase)))
        cv.vline(x, y, cv.h - 1, color)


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


def _leaf(s, x, y, w, c):
    s.rect(x + 1, y - 1, w - 2, 1, c)
    s.rect(x, y, w, 1, c)
    s.rect(x + 1, y + 1, w - 2, 1, c)


def plant_sprite(p):
    s = Canvas(20, 21)
    x, y = 5, 14
    s.rect(x + 1, y, 8, 1, p["potRim"])
    s.rect(x, y + 1, 10, 4, p["pot"])
    s.rect(x, y + 1, 1, 4, p["potRim"])
    s.vline(x + 5, y - 8, y - 1, p["leafDark"])
    s.vline(x + 5, y - 12, y - 9, p["leafDark"])
    _leaf(s, x - 5, y - 8, 6, p["leaf"])
    _leaf(s, x + 7, y - 9, 6, p["leaf"])
    _leaf(s, x - 2, y - 13, 8, p["leaf"])
    _leaf(s, x + 3, y - 4, 6, p["leafDark"])
    return s


def stars_and_sky(cv, p, rnd, count, x_range, y_range, moon=None, avoid=None):
    mx, my, mr = moon if moon else (-99, -99, 0)
    placed = []
    tries = 0
    while len(placed) < count and tries < 4000:
        tries += 1
        x = rnd.randint(*x_range)
        y = rnd.randint(*y_range)
        if (x - mx) ** 2 + (y - my) ** 2 < (mr + 6) ** 2:
            continue
        if avoid and (avoid[0] <= x <= avoid[2] and avoid[1] <= y <= avoid[3]):
            continue
        if any((x - px) ** 2 + (y - py) ** 2 < 42 for px, py in placed):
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


def draw_moon(cv, p, mx, my, mr):
    cv.ring(mx, my, mr, mr + 1, p["moon_edge"])
    cv.disc(mx, my, mr, p["moon"])
    for yy in range(my - mr, my + mr + 1):
        for xx in range(mx - mr, mx + mr + 1):
            if (xx - mx) ** 2 + (yy - my) ** 2 <= mr * mr:
                if (xx - (mx + 4)) ** 2 + (yy - (my - 4)) ** 2 > mr * mr:
                    cv.put(xx, yy, p["moon_shade"])
    cv.disc(mx - 3, my - 3, 1, p["moon_shade"])
    cv.disc(mx + 1, my + 3, 1, p["moon_shade"])


def build_scene(theme="dark"):
    """135 x 100 grid (540 x 400 px) — the banner illustration."""
    p = DARK if theme == "dark" else LIGHT
    cv = Canvas(135, 100)

    cv.rect(0, 0, 135, 36, p["sky"][0])
    cv.rect(0, 36, 135, 26, p["sky"][1])
    cv.rect(0, 62, 135, 38, p["sky"][2])

    draw_moon(cv, p, 111, 21, 8)
    stars_and_sky(cv, p, random.Random(23), 22, (4, 130), (3, 52), moon=(111, 21, 8),
                  avoid=(26, 6, 112, 62))

    hill(cv, 61, 2.0, 74, 0.4, p["hillFar"])
    hill(cv, 67, 2.2, 58, 2.2, p["hillMid"])
    for tx, th in ((5, 11), (17, 14), (131, 11), (124, 8), (27, 8)):
        base = int(round(67 + 2.2 * math.sin(2 * math.pi * tx / 58 + 2.2)))
        pine(cv, tx, base + 1, th, p["tree"])

    hill(cv, 79, 0.8, 180, 1.0, p["ground"])
    # sparse ground texture so the foreground does not read as dead space
    for gx in (10, 12, 46, 48, 72, 74, 121, 123):
        cv.put(gx, 88 + (gx % 3), p["floorShadow"])
    cv.rect(22, 80, 92, 2, p["floorShadow"])

    # desk 20..122, top at y=76
    dx0, dx1 = 20, 122
    cv.rect(dx0, 76, dx1 - dx0, 2, p["deskTop"])
    cv.rect(dx0, 78, dx1 - dx0, 2, p["desk"])
    cv.rect(dx0 + 4, 80, 5, 12, p["legs"])
    cv.rect(dx1 - 9, 80, 5, 12, p["legs"])
    cv.rect(dx0 + 3, 92, 7, 2, p["floorShadow"])
    cv.rect(dx1 - 10, 92, 7, 2, p["floorShadow"])
    cv.rect(dx0 + 4, 80, 5, 1, p["deskTop"])
    cv.rect(dx1 - 9, 80, 5, 1, p["deskTop"])
    cv.rect(31, 76, 20, 1, p["shadow"])
    cv.rect(55, 76, 44, 1, p["shadow"])
    cv.rect(101, 76, 18, 1, p["shadow"])

    # monitor 52..96, y 40..64; stand reaches the desk top at 76
    mx0, my0 = 52, 40
    cv.frame(mx0 - 2, my0 - 2, 44, 28, p["glow"])
    cv.rect(mx0, my0, 40, 24, p["bezel"])
    cv.rect(mx0, my0, 40, 1, p["bezelLight"])
    cv.rect(mx0, my0, 1, 24, p["bezelLight"])
    cv.rect(mx0 + 4, my0 + 4, 32, 16, p["screen"])
    ink = p["screenInk"]
    cv.rect(mx0 + 7, my0 + 6, 1, 1, ink)
    cv.rect(mx0 + 8, my0 + 7, 1, 1, ink)
    cv.rect(mx0 + 7, my0 + 8, 1, 1, ink)
    cv.rect(mx0 + 11, my0 + 6, 19, 1, ink)
    cv.rect(mx0 + 11, my0 + 7, 12, 1, ink)
    cv.rect(mx0 + 6, my0 + 10, 13, 1, ink)
    cv.rect(mx0 + 6, my0 + 11, 20, 1, ink)
    cv.rect(mx0 + 9, my0 + 14, 15, 1, ink)
    cv.rect(mx0 + 9, my0 + 15, 9, 1, ink)
    cv.rect(mx0 + 6, my0 + 18, 4, 1, p["screenDim"])
    cv.rect(mx0 + 12, my0 + 18, 2, 1, p["screenDim"])
    cv.rect(mx0 + 16, my0 + 23, 8, 6, p["bezel"])
    cv.rect(mx0 + 8, my0 + 29, 24, 6, p["bezel"])
    cv.rect(mx0 + 8, my0 + 29, 24, 1, p["bezelLight"])
    cv.rect(mx0 + 7, my0 + 35, 26, 1, p["shadow"])

    stamp(cv, robot_sprite(p), 27, 54, p["outline"])
    stamp(cv, mug_sprite(p), 86, 67, p["outline"])
    stamp(cv, plant_sprite(p), 102, 55, p["outline"])
    return cv


def build_footer(theme="dark"):
    """400 x 45 grid (1600 x 180 px) — closing horizon strip."""
    p = DARK if theme == "dark" else LIGHT
    cv = Canvas(400, 45)

    cv.rect(0, 0, 400, 14, p["sky"][0])
    cv.rect(0, 14, 400, 12, p["sky"][1])
    cv.rect(0, 26, 400, 19, p["sky"][2])

    draw_moon(cv, p, 349, 11, 7)
    stars_and_sky(cv, p, random.Random(53), 46, (4, 396), (2, 24), moon=(349, 11, 7),
                  avoid=(60, 6, 160, 44))

    hill(cv, 31, 1.8, 90, 0.4, p["hillFar"])
    hill(cv, 36, 1.8, 64, 2.2, p["hillMid"])
    for tx, th in ((8, 8), (20, 11), (32, 7), (386, 10), (376, 7), (397, 8)):
        base = int(round(36 + 1.8 * math.sin(2 * math.pi * tx / 64 + 2.2)))
        pine(cv, tx, base + 1, th, p["tree"])

    hill(cv, 41, 0.6, 200, 1.0, p["ground"])

    dx0, dx1 = 66, 158
    cv.rect(dx0, 35, dx1 - dx0, 2, p["deskTop"])
    cv.rect(dx0, 37, dx1 - dx0, 2, p["desk"])
    cv.rect(dx0 + 4, 39, 4, 5, p["legs"])
    cv.rect(dx1 - 8, 39, 4, 5, p["legs"])
    cv.rect(dx0 + 3, 44, 6, 1, p["floorShadow"])
    cv.rect(dx1 - 9, 44, 6, 1, p["floorShadow"])
    cv.rect(dx0 + 4, 39, 4, 1, p["deskTop"])
    cv.rect(dx1 - 8, 39, 4, 1, p["deskTop"])

    mx0, my0 = 92, 19
    cv.frame(mx0 - 2, my0 - 2, 34, 20, p["glow"])
    cv.rect(mx0, my0, 30, 16, p["bezel"])
    cv.rect(mx0, my0, 30, 1, p["bezelLight"])
    cv.rect(mx0, my0, 1, 16, p["bezelLight"])
    cv.rect(mx0 + 3, my0 + 3, 24, 10, p["screen"])
    ink = p["screenInk"]
    cv.rect(mx0 + 5, my0 + 5, 14, 1, ink)
    cv.rect(mx0 + 5, my0 + 8, 18, 1, ink)
    cv.rect(mx0 + 5, my0 + 11, 10, 1, p["screenDim"])
    cv.rect(mx0 + 11, my0 + 16, 8, 2, p["bezel"])
    cv.rect(mx0 + 6, my0 + 18, 18, 1, p["bezel"])
    cv.rect(mx0 + 5, my0 + 19, 20, 1, p["shadow"])

    stamp(cv, robot_sprite(p), 70, 13, p["outline"])
    stamp(cv, mug_sprite(p), 126, 26, p["outline"])
    stamp(cv, plant_sprite(p), 136, 14, p["outline"])
    return cv


def build_about(theme="dark"):
    """84 x 104 grid (336 x 416 px) — portrait companion for the About section."""
    p = DARK if theme == "dark" else LIGHT
    cv = Canvas(84, 104)

    cv.rect(0, 0, 84, 38, p["sky"][0])
    cv.rect(0, 38, 84, 28, p["sky"][1])
    cv.rect(0, 66, 84, 38, p["sky"][2])

    draw_moon(cv, p, 66, 22, 8)
    stars_and_sky(cv, p, random.Random(41), 20, (3, 81), (3, 54), moon=(66, 22, 8),
                  avoid=(4, 30, 80, 74))

    hill(cv, 64, 1.8, 52, 0.4, p["hillFar"])
    hill(cv, 70, 2.0, 42, 2.2, p["hillMid"])
    for tx, th in ((6, 12), (19, 16), (31, 10), (76, 14), (81, 9)):
        base = int(round(70 + 2.0 * math.sin(2 * math.pi * tx / 42 + 2.2)))
        pine(cv, tx, base + 1, th, p["tree"])

    hill(cv, 83, 0.7, 140, 1.0, p["ground"])
    for gx in (8, 10, 30, 32, 64, 66):
        cv.put(gx, 96 + (gx % 3), p["floorShadow"])
    cv.rect(8, 84, 70, 2, p["floorShadow"])

    # desk 4..80, top at 80
    dx0, dx1 = 4, 80
    cv.rect(dx0, 80, dx1 - dx0, 2, p["deskTop"])
    cv.rect(dx0, 82, dx1 - dx0, 2, p["desk"])
    cv.rect(dx0 + 4, 84, 5, 11, p["legs"])
    cv.rect(dx1 - 9, 84, 5, 11, p["legs"])
    cv.rect(dx0 + 3, 95, 7, 2, p["floorShadow"])
    cv.rect(dx1 - 10, 95, 7, 2, p["floorShadow"])
    cv.rect(dx0 + 4, 84, 5, 1, p["deskTop"])
    cv.rect(dx1 - 9, 84, 5, 1, p["deskTop"])
    cv.rect(28, 80, 16, 1, p["shadow"])
    cv.rect(46, 80, 26, 1, p["shadow"])

    # monitor 27..57, y 46..68; stand reaches the desk top at 80
    mx0, my0 = 27, 46
    cv.frame(mx0 - 2, my0 - 2, 34, 27, p["glow"])
    cv.rect(mx0, my0, 30, 23, p["bezel"])
    cv.rect(mx0, my0, 30, 1, p["bezelLight"])
    cv.rect(mx0, my0, 1, 23, p["bezelLight"])
    cv.rect(mx0 + 3, my0 + 3, 24, 17, p["screen"])

    # workflow loop on screen: seven nodes around a centre
    cx, cy, r = mx0 + 15, my0 + 11, 6
    ink = p["screenInk"]
    dim = p["screenDim"]
    cv.ring(cx, cy, r - 1, r, dim)
    for k in range(7):
        ang = -math.pi / 2 + k * 2 * math.pi / 7
        nx = int(round(cx + math.cos(ang) * r))
        ny = int(round(cy + math.sin(ang) * r))
        cv.put(nx, ny, ink)
        if k == 3:
            cv.rect(nx - 1, ny - 1, 3, 3, ink)
    cv.rect(cx - 1, cy - 1, 3, 2, ink)
    cv.rect(mx0 + 12, my0 + 22, 6, 5, p["bezel"])
    cv.rect(mx0 + 9, my0 + 27, 12, 6, p["bezel"])
    cv.rect(mx0 + 9, my0 + 27, 12, 1, p["bezelLight"])
    cv.rect(mx0 + 8, my0 + 33, 14, 1, p["shadow"])

    stamp(cv, robot_sprite(p), 3, 58, p["outline"])
    stamp(cv, mug_sprite(p), 47, 71, p["outline"])
    stamp(cv, plant_sprite(p), 60, 59, p["outline"])
    return cv
