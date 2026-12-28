"""Outline text with fontTools so display type renders identically everywhere.

Requires fontTools (``uv run --with fonttools python3 assets/artgen.py``).
Fonts are fetched from Google Fonts / JetBrains on first use into assets/fonts/.
"""

from pathlib import Path
from urllib.request import urlretrieve

from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

FONT_DIR = Path(__file__).resolve().parent / "fonts"
SOURCES = {
    "display": (
        "ArchivoBlack-Regular.ttf",
        "https://raw.githubusercontent.com/google/fonts/main/ofl/archivoblack/ArchivoBlack-Regular.ttf",
    ),
    "mono": (
        "JetBrainsMono-Bold.ttf",
        "https://raw.githubusercontent.com/JetBrains/JetBrainsMono/master/fonts/ttf/JetBrainsMono-Bold.ttf",
    ),
    "script": (
        "Caveat.ttf",
        "https://raw.githubusercontent.com/google/fonts/main/ofl/caveat/Caveat%5Bwght%5D.ttf",
    ),
}
VARIATIONS = {"script": {"wght": 700}}
_cache = {}


class Face:
    def __init__(self, path, variations=None):
        self.font = TTFont(path)
        if variations and "fvar" in self.font:
            from fontTools.varLib.instancer import instantiateVariableFont

            instantiateVariableFont(self.font, variations, inplace=True)
        self.gs = self.font.getGlyphSet()
        self.cmap = self.font.getBestCmap()
        self.upm = self.font["head"].unitsPerEm
        self.hmtx = self.font["hmtx"]

    def width(self, text, size, tracking=0.0):
        s = size / self.upm
        total = 0.0
        for ch in text:
            name = self.cmap.get(ord(ch)) or self.cmap.get(ord(" "))
            total += self.hmtx[name][0] * s + tracking
        return total - tracking if text else 0.0

    def path(self, text, size, x=0.0, y=0.0, tracking=0.0):
        """Return the SVG path data for text, baseline at (x, y)."""
        s = size / self.upm
        cx = x
        parts = []
        for ch in text:
            name = self.cmap.get(ord(ch)) or self.cmap.get(ord(" "))
            pen = SVGPathPen(self.gs, ntos=lambda v: f"{v:.0f}")
            self.gs[name].draw(TransformPen(pen, (s, 0, 0, -s, cx, y)))
            d = pen.getCommands()
            if d:
                parts.append(d)
            cx += self.hmtx[name][0] * s + tracking
        return " ".join(parts), cx - tracking - x


def face(name):
    if name in _cache:
        return _cache[name]
    filename, url = SOURCES[name]
    path = FONT_DIR / filename
    if not path.exists():
        FONT_DIR.mkdir(parents=True, exist_ok=True)
        urlretrieve(url, path)
    _cache[name] = Face(path, VARIATIONS.get(name))
    return _cache[name]
