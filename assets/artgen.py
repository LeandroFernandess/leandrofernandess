"""Regenerate every SVG in assets/ (banner, about art, workflow diagram, cards).

Usage: uv run --with fonttools python3 assets/artgen.py
(fontTools is only needed for the banner lettering; the fonts are downloaded
from Google Fonts / JetBrains on first use into assets/fonts/ and ignored by git.)
"""

from pathlib import Path

import gen_banner
import gen_cards
import gen_scene
import gen_workflow

OUT = Path(__file__).resolve().parent


def _write(name, svg):
    (OUT / name).write_text(svg, encoding="utf-8")
    print(f"{name}  {len(svg):,} bytes")


def main():
    for lang in ("en", "pt"):
        for theme in ("light", "dark"):
            suffix = "-dark" if theme == "dark" else ""
            _write(f"banner-{lang}{suffix}.svg", gen_banner.build_banner(theme, lang))
    for theme in ("light", "dark"):
        suffix = "-dark" if theme == "dark" else ""
        _write(f"about{suffix}.svg", gen_scene.build_about(theme).svg(scale=4))
        _write(f"footer{suffix}.svg", gen_scene.build_footer(theme).svg(scale=4))
    for lang in ("en", "pt"):
        for theme in ("light", "dark"):
            suffix = "-dark" if theme == "dark" else ""
            _write(f"workflow-{lang}{suffix}.svg", gen_workflow.build(lang, theme))
    for name in gen_cards.CARDS:
        for lang in ("en", "pt"):
            for theme in ("light", "dark"):
                suffix = "-dark" if theme == "dark" else ""
                _write(
                    f"card-{name}-{lang}{suffix}.svg",
                    gen_cards.build_card(name, lang, theme),
                )


if __name__ == "__main__":
    main()
