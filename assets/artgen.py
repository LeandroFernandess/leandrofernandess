"""Regenerate every SVG in assets/ (hero, workflow diagram, project cards).

Usage: python3 assets/artgen.py
No external dependencies; writes files next to this script.
"""

from pathlib import Path

import gen_cards
import gen_hero
import gen_workflow

OUT = Path(__file__).resolve().parent


def _write(name, svg):
    (OUT / name).write_text(svg, encoding="utf-8")
    print(f"{name}  {len(svg):,} bytes")


def main():
    for lang in ("en", "pt"):
        for theme in ("light", "dark"):
            suffix = "-dark" if theme == "dark" else ""
            _write(f"hero-{lang}{suffix}.svg", gen_hero.build_hero(theme, lang))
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
