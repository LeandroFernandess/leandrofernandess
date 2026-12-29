"""Pixel-art SVG primitives: a small grid canvas with a bitmap font.

Runs coarse grid cells (1 unit = 4 px) and emits merged SVG rectangles.
"""

FONT5 = {
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "B": ["####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."],
    "C": [".###.", "#...#", "#....", "#....", "#....", "#...#", ".###."],
    "D": ["####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."],
    "E": ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    "F": ["#####", "#....", "#....", "####.", "#....", "#....", "#...."],
    "G": [".###.", "#...#", "#....", "#.###", "#...#", "#...#", ".###."],
    "H": ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "I": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"],
    "J": ["..###", "....#", "....#", "....#", "....#", "#...#", ".###."],
    "K": ["#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"],
    "L": ["#....", "#....", "#....", "#....", "#....", "#....", "#####"],
    "M": ["#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"],
    "N": ["#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"],
    "O": [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "P": ["####.", "#...#", "#...#", "####.", "#....", "#....", "#...."],
    "Q": [".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"],
    "R": ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    "S": [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
    "T": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    "U": ["#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "V": ["#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."],
    "W": ["#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"],
    "X": ["#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"],
    "Y": ["#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."],
    "Z": ["#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"],
    ".": [".....", ".....", ".....", ".....", ".....", ".....", "..#.."],
    "-": [".....", ".....", ".....", "#####", ".....", ".....", "....."],
    " ": [".....", ".....", ".....", ".....", ".....", ".....", "....."],
    "/": ["....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."],
}

FONT3 = {
    "A": [".#.", "#.#", "###", "#.#", "#.#"],
    "B": ["##.", "#.#", "##.", "#.#", "##."],
    "C": [".##", "#..", "#..", "#..", ".##"],
    "D": ["##.", "#.#", "#.#", "#.#", "##."],
    "E": ["###", "#..", "##.", "#..", "###"],
    "F": ["###", "#..", "##.", "#..", "#.."],
    "G": [".##", "#..", "#.#", "#.#", ".##"],
    "H": ["#.#", "#.#", "###", "#.#", "#.#"],
    "I": ["###", ".#.", ".#.", ".#.", "###"],
    "J": ["..#", "..#", "..#", "#.#", ".#."],
    "K": ["#.#", "#.#", "##.", "#.#", "#.#"],
    "L": ["#..", "#..", "#..", "#..", "###"],
    "M": ["#.#", "###", "###", "#.#", "#.#"],
    "N": ["#.#", "##.", "###", ".##", "#.#"],
    "O": ["###", "#.#", "#.#", "#.#", "###"],
    "P": ["###", "#.#", "###", "#..", "#.."],
    "Q": ["###", "#.#", "#.#", "###", "..#"],
    "R": ["###", "#.#", "##.", "#.#", "#.#"],
    "S": [".##", "#..", ".#.", "..#", "##."],
    "T": ["###", ".#.", ".#.", ".#.", ".#."],
    "U": ["#.#", "#.#", "#.#", "#.#", "###"],
    "V": ["#.#", "#.#", "#.#", "#.#", ".#."],
    "W": ["#.#", "#.#", "###", "###", "#.#"],
    "X": ["#.#", "#.#", ".#.", "#.#", "#.#"],
    "Y": ["#.#", "#.#", ".#.", ".#.", ".#."],
    "Z": ["###", "..#", ".#.", "#..", "###"],
    "-": ["...", "...", "###", "...", "..."],
    ".": ["...", "...", "...", "...", ".#."],
    " ": ["...", "...", "...", "...", "..."],
}


class Canvas:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.px = [[None] * w for _ in range(h)]

    def put(self, x, y, c):
        if c and 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = c

    def rect(self, x, y, w, h, c):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.put(xx, yy, c)

    def frame(self, x, y, w, h, c):
        self.rect(x, y, w, 1, c)
        self.rect(x, y + h - 1, w, 1, c)
        self.rect(x, y, 1, h, c)
        self.rect(x + w - 1, y, 1, h, c)

    def hline(self, x0, x1, y, c):
        for xx in range(min(x0, x1), max(x0, x1) + 1):
            self.put(xx, y, c)

    def vline(self, x, y0, y1, c):
        for yy in range(min(y0, y1), max(y0, y1) + 1):
            self.put(x, yy, c)

    def disc(self, cx, cy, r, c):
        rr = r * r
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= rr:
                    self.put(xx, yy, c)

    def ring(self, cx, cy, r_in, r_out, c):
        for yy in range(cy - r_out, cy + r_out + 1):
            for xx in range(cx - r_out, cx + r_out + 1):
                d = (xx - cx) ** 2 + (yy - cy) ** 2
                if r_in * r_in < d <= r_out * r_out:
                    self.put(xx, yy, c)

    def poly(self, pts, c):
        ys = [p[1] for p in pts]
        for yy in range(min(ys), max(ys) + 1):
            xs = []
            for i in range(len(pts)):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % len(pts)]
                if (y0 <= yy < y1) or (y1 <= yy < y0):
                    t = (yy - y0) / (y1 - y0)
                    xs.append(x0 + t * (x1 - x0))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                for xx in range(int(round(xs[i])), int(round(xs[i + 1])) + 1):
                    self.put(xx, yy, c)

    def dither(self, x, y, w, h, c, phase=0):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                if (xx + yy + phase) % 2 == 0:
                    self.put(xx, yy, c)

    def text(self, s, x, y, scale, c, font="5"):
        tbl = FONT5 if font == "5" else FONT3
        gw, gh = (5, 7) if font == "5" else (3, 5)
        adv = (gw + 1) * scale
        cx = x
        for ch in s.upper():
            g = tbl.get(ch, tbl[" "])
            for row, line in enumerate(g):
                for col, bit in enumerate(line):
                    if bit == "#":
                        self.rect(cx + col * scale, y + row * scale, scale, scale, c)
            cx += adv
        return cx

    def text_width(self, s, scale, font="5"):
        gw = 5 if font == "5" else 3
        return len(s) * (gw + 1) * scale - scale

    def rects(self):
        """Merge horizontal runs that repeat on consecutive rows into rects."""
        active = {}
        merged = []
        for yy in range(self.h):
            runs = []
            x = 0
            while x < self.w:
                c = self.px[yy][x]
                if c is None:
                    x += 1
                    continue
                x0 = x
                while x < self.w and self.px[yy][x] == c:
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
            merged.append((key[0], y0, key[1] - key[0], self.h - y0, key[2]))
        merged.sort(key=lambda r: (r[1], r[0]))
        return "".join(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}"/>'
            for (x, y, w, h, c) in merged
        )

    def svg(self, scale=4, css="", extra="", bg=None):
        vb_w, vb_h = self.w, self.h
        out = [
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w * scale}" height="{self.h * scale}" '
            f'viewBox="0 0 {vb_w} {vb_h}" shape-rendering="crispEdges">'
        ]
        if css:
            out.append(f"<style>{css}</style>")
        if bg:
            out.append(f'<rect width="{vb_w}" height="{vb_h}" fill="{bg}"/>')
        out.append(self.rects())
        if extra:
            out.append(extra)
        out.append("</svg>")
        return "".join(out)
