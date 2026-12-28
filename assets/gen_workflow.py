"""Static workflow loop diagram (SVG): 7 stations, one loop.

Writes workflow-{en,pt}{,-dark}.svg
"""

W, H = 1120, 224

STEPS = {
    "en": [
        ("Scope", "files, rules, risks"),
        ("Plan", "before code"),
        ("Approve", "human gate"),
        ("Implement", "small steps"),
        ("Verify", "fresh evidence"),
        ("Review", "code, security, qa"),
        ("Document", "decisions, lessons"),
    ],
    "pt": [
        ("Delimitar", "escopo e riscos"),
        ("Planejar", "antes do código"),
        ("Aprovar", "decisão humana"),
        ("Implementar", "passos pequenos"),
        ("Verificar", "evidência fresca"),
        ("Revisar", "código, segurança, qa"),
        ("Documentar", "decisões e lições"),
    ],
}
RETURN = {"en": "next task", "pt": "próxima tarefa"}

DARK = dict(line="#596877", node="#11171D", ring="#596877", num="#DCC49E",
            label="#EDE6D8", hint="#8F8676", accent="#DCC49E", accent_text="#14181C",
            loop="#5C6B7A", ret="#9A9181")
LIGHT = dict(line="#94866D", node="#FBF8F1", ring="#94866D", num="#7A6039",
             label="#1B1F24", hint="#7B6F5D", accent="#8A6A41", accent_text="#FFFFFF",
             loop="#9A8C73", ret="#7B6F5D")

SANS = "ui-sans-serif,-apple-system,'Segoe UI',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"


def build(lang="en", theme="dark"):
    p = DARK if theme == "dark" else LIGHT
    steps = STEPS[lang]
    # nodes: 6 * 156 = 936 between centres; centring the row puts the first centre
    # at (1120 - 936) / 2 = 92 (node edges at 68 and 1052, equal 68px margins).
    xs = [92 + i * 156 for i in range(7)]
    cy = 112
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
        f'font-family="{SANS}">'
    ]
    # connectors: short of the node edge (and of the accent halo on 03)
    radii = [31 if i == 2 else 24 for i in range(7)]
    for i in range(6):
        x0 = xs[i] + radii[i] + 4
        tip = xs[i + 1] - radii[i + 1] - 6
        x1 = tip - 11
        out.append(f'<line x1="{x0}" y1="{cy}" x2="{x1}" y2="{cy}" stroke="{p["line"]}" stroke-width="1.5"/>')
        out.append(f'<path d="M{x1} {cy - 5.5} L{tip} {cy} L{x1} {cy + 5.5} z" fill="{p["line"]}"/>')
    # return loop, with a gap sized to its label and centred on the canvas
    ret_label = RETURN[lang].upper()
    # PT has two long hints next to each other on the right; one step smaller keeps a
    # readable gap there without touching the English layout.
    hint_size = 12.2 if lang == "en" else 11.4
    gap_half = max(48, round(len(ret_label) * 8.82 / 2) + 12)
    out.append(
        f'<path d="M{xs[6]} {cy + 25} V180 Q{xs[6]} 188 {xs[6] - 8} 188 H{W // 2 + gap_half}" fill="none" '
        f'stroke="{p["loop"]}" stroke-width="1.5" stroke-dasharray="5 5"/>'
    )
    out.append(
        f'<path d="M{W // 2 - gap_half} 188 H{xs[0] + 8} Q{xs[0]} 188 {xs[0]} 180 V{cy + 39}" fill="none" '
        f'stroke="{p["loop"]}" stroke-width="1.5" stroke-dasharray="5 5"/>'
    )
    out.append(f'<path d="M{xs[0]} {cy + 28} l-6 11 h12 z" fill="{p["loop"]}"/>')
    out.append(
        f'<text x="{W // 2}" y="192" text-anchor="middle" font-family="{MONO}" font-size="11" '
        f'letter-spacing="2.2" fill="{p["ret"]}">{ret_label}</text>'
    )
    # nodes
    for i, (label, hint) in enumerate(steps):
        x = xs[i]
        accent = i == 2
        fill = p["accent"] if accent else p["node"]
        stroke = p["accent"] if accent else p["ring"]
        num_color = p["accent_text"] if accent else p["num"]
        if accent:
            out.append(
                f'<circle cx="{x}" cy="{cy}" r="31" fill="none" stroke="{p["accent"]}" '
                f'stroke-width="1" opacity="0.55"/>'
            )
        out.append(f'<circle cx="{x}" cy="{cy}" r="24" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>')
        out.append(
            f'<text x="{x}" y="{cy + 5}" text-anchor="middle" font-family="{MONO}" font-size="14.5" '
            f'font-weight="600" fill="{num_color}">{i + 1:02d}</text>'
        )
        out.append(
            f'<text x="{x}" y="66" text-anchor="middle" font-size="18.5" font-weight="600" '
            f'fill="{p["label"]}">{label}</text>'
        )
        out.append(
            f'<text x="{x}" y="44" text-anchor="middle" font-family="{MONO}" font-size="{hint_size}" '
            f'letter-spacing="0.4" fill="{p["hint"]}">{hint.upper()}</text>'
        )
    out.append("</svg>")
    return "".join(out)


