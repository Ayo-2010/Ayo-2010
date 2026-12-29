#!/usr/bin/env python3
"""Build every static SVG used by the profile README.

Usage:
  python .github/scripts/build_assets.py

Outputs (into ./assets):
  hero-blocks.svg  dot-matrix name with a sweeping wave and cursor
  terminal.svg     animated terminal introduction
  pipeline.svg     looping CI/CD pipeline (commit -> ... -> live)
  divider.svg      animated accent divider
  stack.svg        four-quadrant tech stack with embedded badges
  numbers.svg      five headline numbers
  footer.svg       dark card with drifting lime waves
"""
import base64
import html
import json
import math
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ASSETS = ROOT / "assets"
ICONS = HERE / "icons"
FONTS = json.loads((HERE / "fonts.json").read_text(encoding="utf-8"))
MEDIUM = FONTS["medium"]
BOLD = FONTS["bold"]


def esc(text):
    return html.escape(text, quote=False)


def write(name, svg):
    ASSETS.mkdir(parents=True, exist_ok=True)
    path = ASSETS / name
    path.write_text(svg, encoding="utf-8", newline="\n")
    print(f"wrote {path.relative_to(ROOT)} ({len(svg.encode('utf-8')):,} bytes)")


# ---------------------------------------------------------------- hero
LETTERS = {
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "B": ["####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."],
    "D": ["####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."],
    "U": ["#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "L": ["#....", "#....", "#....", "#....", "#....", "#....", "#####"],
    "H": ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
}


def build_hero():
    word = "ABDULLAH"
    x0, y0, step, size, rx = 12, 40, 24, 20.4, 2.4
    cols = len(word) * 6 - 1
    cursor_col = cols + 2
    width = x0 + cursor_col * step + size + 4

    cells = []
    for li, ch in enumerate(word):
        glyph = LETTERS[ch]
        for r, row in enumerate(glyph):
            for c, bit in enumerate(row):
                if bit == "#":
                    cells.append((li * 6 + c, r))

    def rect(cls, col, row, extra=""):
        x = x0 + col * step
        y = y0 + row * step
        return (f'<rect class="{cls}" x="{x:.1f}" y="{y:.1f}" width="{size}" height="{size}" '
                f'rx="{rx}"{extra}/>')

    base = []
    wave = []
    for col, row in cells:
        drop_delay = 0.22 + col * 0.034 + row * 0.012
        wave_delay = 3.2 + col * 0.04 + row * 0.04
        base.append(rect("b fg", col, row, f' style="animation-delay:{drop_delay:.2f}s"'))
        wave.append(rect("w", col, row, f' style="animation-delay:{wave_delay:.2f}s"'))
    cursor = [rect("cur", cursor_col, row) for row in range(7)]

    css = f"""
@font-face{{font-family:'M';font-weight:500;src:url(data:font/woff;base64,{MEDIUM}) format('woff')}}
.fg{{fill:#0b0d0e}} .faint{{fill:#788079}} .mute{{fill:#5f665f}} .acc{{fill:#4d7c0f}} .line{{fill:#d9ded6}}
@media (prefers-color-scheme: dark){{.fg{{fill:#d2fb50}} .faint{{fill:#88928c}} .mute{{fill:#98a09a}} .acc{{fill:#d2fb50}} .line{{fill:#2a3132}}}}
.b{{opacity:0;transform:translateY(-60px);animation:drop .7s cubic-bezier(.3,1.35,.5,1) forwards}}
.w{{fill:#9bd61f;opacity:0;animation:wave 7.5s ease-in-out infinite}}
.cur{{fill:#84c318;animation:cur 1.6s ease-in-out infinite}}
.lab{{font:500 12px 'M',Inter,Helvetica,Arial,sans-serif;letter-spacing:2.6px}}
.val{{font:500 20px 'M',Inter,Helvetica,Arial,sans-serif}}
.up{{opacity:0;transform:translateY(10px);animation:up .9s cubic-bezier(.2,.8,.2,1) forwards}}
.grow{{transform-box:fill-box;transform-origin:left center;transform:scaleX(0);animation:grow 1.2s cubic-bezier(.7,0,.2,1) forwards}}
@keyframes drop{{to{{opacity:1;transform:none}}}}
@keyframes wave{{0%{{opacity:0}}3.5%{{opacity:1}}8%{{opacity:0}}100%{{opacity:0}}}}
@keyframes cur{{0%,100%{{opacity:1}}50%{{opacity:.2}}}}
@keyframes up{{to{{opacity:1;transform:none}}}}
@keyframes grow{{to{{transform:scaleX(1)}}}}
@media (prefers-color-scheme: dark){{.w{{fill:#f1f4ec}} .cur{{fill:#f1f4ec}}}}
@media (prefers-reduced-motion: reduce){{
  .b{{animation:none;opacity:1;transform:none}} .w{{animation:none;opacity:0}} .cur{{animation:none;opacity:1}}
  .up{{animation:none;opacity:1;transform:none}} .grow{{animation:none;transform:none}}
}}
""".strip()

    aria = ("Abdullah Abdulwahab, frontend developer in Nigeria. "
            "Frontend Developer at Crinsol, Mechatronics Engineering at FUTMinna.")
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 352" width="1200" height="352" role="img" aria-label="{html.escape(aria)}">
<defs><style>{css}</style></defs>
{''.join(base)}
{''.join(wave)}
{''.join(cursor)}
<rect class="line grow" x="0" y="252" width="1180" height="1" style="animation-delay:1.9s"/>
<g class="up" style="animation-delay:2.1s">
  <rect x="0" y="288" width="22" height="2" class="acc"/>
  <text x="34" y="294" class="lab faint">FRONTEND DEVELOPER · NIGERIA</text>
  <text x="0" y="328" class="val fg">Frontend Developer <tspan class="mute">@</tspan> <tspan class="acc">Crinsol</tspan> <tspan class="mute">·</tspan> Mechatronics Engineering <tspan class="mute">@</tspan> <tspan class="acc">FUTMinna</tspan></text>
</g>
</svg>
'''


# ---------------------------------------------------------------- terminal
def build_terminal():
    W, H = 1200, 384
    bg = "#0a0c0a"
    cw = 9.03

    def cmd_line(cmd, y, start, label=None):
        n = len(cmd)
        dur = n * 0.055
        cover_w = n * cw + 30
        cover_x = 72
        text_x = 74
        label = cmd if label is None else label
        return (
            f'<g style="opacity:0;animation:show 0s {start:.2f}s forwards">'
            f'<text x="56" y="{y}" class="p">$</text>'
            f'<text x="{text_x}" y="{y}" class="c">{esc(label)}</text>'
            f'<rect class="cover" x="{cover_x}" y="{y - 18}" width="{cover_w:.1f}" height="24" fill="{bg}" '
            f'style="animation:type {dur:.2f}s steps({n}) {start:.2f}s forwards;--d:{cover_w - 28:.1f}px"/>'
            f'<rect class="caret" x="{text_x}" y="{y - 16}" width="9" height="20" fill="#d2fb50" '
            f'style="opacity:0;animation:caret {dur + 0.35:.2f}s steps({n}) {start:.2f}s;--d:{cover_w - 30:.1f}px"/>'
            f'</g>'
        )

    def out(text, y, start, cls="o", extra=""):
        return (f'<text x="56" y="{y}" class="{cls}" '
                f'style="opacity:0;animation:fade .45s {start:.2f}s forwards"{extra}>{esc(text)}</text>')

    parts = []
    # 1 — whoami
    parts.append(cmd_line("whoami", 78, 0.60))
    parts.append(out("Abdullah Abdulwahab — frontend developer", 106, 1.30))
    # 2 — cat now.txt
    parts.append(cmd_line("cat now.txt", 134, 1.58))
    parts.append(out("Frontend Developer @ Crinsol  ·  100L Mechatronics Engineering @ FUTMinna", 162, 2.53))
    parts.append(out("Six years building accessible interfaces with Vue, Nuxt, React & TypeScript", 186, 2.81))
    # 3 — shipped work
    parts.append(cmd_line("ls ~/shipped --sort=impact", 214, 3.09))
    rows = [
        [("medcore/", "hospital roles & booking"), ("codeingot/", "guided lessons + editor"), ("sungrid/", "solar sizing + catalogue")],
        [("vantage/", "naira car pricing"), ("dars/", "school + madrasah site"), ("sosa/", "alumni platform")],
    ]
    y = 242
    t = 4.88
    for row in rows:
        line = "  ".join(name.ljust(12) + desc.ljust(24) for name, desc in row).rstrip()
        assert len(line) <= 112, (len(line), line)
        parts.append(out(line, y, t))
        y += 24
        t += 0.28
    # 4 — status
    parts.append(cmd_line("echo $STATUS", 302, 5.44))
    parts.append(out("Open to frontend roles & freelance work. Let's build something.", 330, 6.45, cls="h"))
    parts.append('<g style="opacity:0;animation:show 0s 6.73s forwards">'
                 '<text x="56" y="358" class="p">$</text>'
                 '<rect x="74" y="342" width="9" height="20" fill="#d2fb50" class="blink"/></g>')

    css = """
  text{font:400 15px ui-monospace,'SFMono-Regular',Menlo,Consolas,'Liberation Mono',monospace;white-space:pre}
  .p{fill:#d2fb50} .c{fill:#f1f4ec} .o{fill:#98a09a} .h{fill:#f6f8f3;font-weight:700}
  .t{fill:#6f7873;font:500 13px ui-monospace,'SFMono-Regular',Menlo,Consolas,'Liberation Mono',monospace}
  .blink{animation:blink 1s steps(1) infinite}
  @keyframes type{to{transform:translateX(var(--d))}}
  @keyframes caret{0%{opacity:1;transform:translateX(0)}99%{opacity:1;transform:translateX(var(--d))}100%{opacity:0}}
  @keyframes fade{from{opacity:0;transform:translateY(4px)}to{opacity:1;transform:none}}
  @keyframes show{to{opacity:1}}
  @keyframes blink{50%{opacity:0}}
  @media (prefers-reduced-motion: reduce){
    .cover,.caret{display:none}
    g[style],text[style]{animation:none!important;opacity:1!important;transform:none!important}
    .blink{animation:none}
  }
""".strip()

    aria = ("Terminal introduction. whoami: Abdullah Abdulwahab, frontend developer. "
            "Currently Frontend Developer at Crinsol and 100 level Mechatronics Engineering at FUTMinna. "
            "Six years building accessible interfaces with Vue, Nuxt, React and TypeScript. "
            "Shipped: medcore, codeingot, sungrid, vantage, dars and sosa. "
            "Open to frontend roles and freelance work.")
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{html.escape(aria)}">
<defs><style>{css}</style></defs>
<rect x=".5" y="1.5" width="1199" height="381" rx="14" fill="{bg}" stroke="#262c2d"/>
<path d="M.5 45.5H1199.5" stroke="#1c2223"/>
<circle cx="28" cy="23" r="6" fill="#d2fb50"/><circle cx="48" cy="23" r="6" fill="#2a3232"/><circle cx="68" cy="23" r="6" fill="#1e2425"/>
<text x="600" y="28" text-anchor="middle" class="t">abdullah@nigeria: ~</text>
{''.join(parts)}
</svg>
'''


# ---------------------------------------------------------------- pipeline
def build_pipeline():
    W, H = 1200, 210
    DUR = 11.0
    steps = ["commit", "build", "test", "a11y", "review", "deploy", "live"]
    n = len(steps)
    t0, step_pct, end_pct = 6.0, 10.0, 96.0
    xs = [110 + i * (980 / (n - 1)) for i in range(n)]

    css = [
        "text{font:400 14px ui-monospace,'SFMono-Regular',Menlo,Consolas,'Liberation Mono',monospace}",
        ".st{fill:#6b7570} .on{fill:#f1f4ec} .cmd{fill:#c9d0c8} .p{fill:#d2fb50} .run{fill:#98a09a} .ok{fill:#d2fb50}",
        "@keyframes prog{0%{transform:scaleX(0)}6%{transform:scaleX(0)}76%{transform:scaleX(1)}96%{transform:scaleX(1)}100%{transform:scaleX(0)}}",
    ]
    for i in range(n):
        s = 0.0 if i == 0 else t0 + step_pct * i
        e = t0 + step_pct * (i + 1)
        css.append(
            f"@keyframes d{i}{{0%{{opacity:0}}{e - 0.1:.2f}%{{opacity:0}}{e:.2f}%{{opacity:1}}{end_pct:.2f}%{{opacity:1}}100%{{opacity:0}}}}"
            f"@keyframes a{i}{{0%{{opacity:0}}{s:.2f}%{{opacity:0}}{s + 0.2:.2f}%{{opacity:1}}{e - 0.1:.2f}%{{opacity:1}}{e:.2f}%{{opacity:0}}100%{{opacity:0}}}}"
        )
    css.append(
        f"@keyframes run{{0%,{t0 + step_pct * n - 0.1:.2f}%{{opacity:1}}{t0 + step_pct * n:.2f}%,100%{{opacity:0}}}}"
        f"@keyframes ok{{0%,{t0 + step_pct * n - 0.1:.2f}%{{opacity:0}}{t0 + step_pct * n:.2f}%,{end_pct - 0.1:.2f}%{{opacity:1}}{end_pct:.2f}%,100%{{opacity:0}}}}"
        "@media (prefers-reduced-motion: reduce){.spin,.run{display:none}.done,.ok{opacity:1!important;animation:none!important}.prog{transform:scaleX(1)!important;animation:none!important}}"
    )
    css = "".join(css)

    nodes = []
    for i, (label, x) in enumerate(zip(steps, xs)):
        nodes.append(f'''<g transform="translate({x:.1f} 118)">
  <circle r="13" fill="none" stroke="#343d3c" stroke-width="2"/>
  <g class="spin" style="opacity:0;animation:a{i} {DUR}s linear infinite"><circle r="13" fill="none" stroke="#d2fb50" stroke-width="2" stroke-dasharray="20 62"><animateTransform attributeName="transform" type="rotate" from="0" to="360" dur=".8s" repeatCount="indefinite"/></circle></g>
  <g class="done" style="opacity:0;animation:d{i} {DUR}s linear infinite"><circle r="13" fill="#d2fb50"/><path d="M-5.5 0.5l3.8 3.8 7.4-7.6" fill="none" stroke="#0a0c0a" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/></g>
  <text y="42" text-anchor="middle" class="st">{esc(label)}</text>
  <text y="42" text-anchor="middle" class="st on done" style="opacity:0;animation:d{i} {DUR}s linear infinite">{esc(label)}</text>
</g>''')

    aria = "CI pipeline: " + " → ".join(steps)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{html.escape(aria)}">
<defs><style>{css}</style></defs>
<rect x=".5" y=".5" width="1199" height="209" rx="14" fill="#0a0c0a" stroke="#262c2d"/>
<text x="40" y="46"><tspan class="p">$</tspan><tspan class="cmd"> git push origin main</tspan></text>
<text x="1160" y="46" text-anchor="end" class="run" style="animation:run {DUR}s linear infinite">running…</text>
<text x="1160" y="46" text-anchor="end" class="ok" style="opacity:0;animation:ok {DUR}s linear infinite">✓ deployed — live on vercel</text>
<path d="M110 118H1090" stroke="#2a3232" stroke-width="2" stroke-dasharray="2 7" stroke-linecap="round"/>
<rect class="prog" x="110" y="116.5" width="980" height="3" fill="#d2fb50" style="transform-origin:110px 118px;transform:scaleX(0);animation:prog {DUR}s linear infinite"/>
{''.join(nodes)}
</svg>
'''


# ---------------------------------------------------------------- divider
def build_divider():
    css = ".dot{fill:#4d7c0f} stop.s{stop-color:#4d7c0f} @media (prefers-color-scheme: dark){.dot{fill:#d2fb50} stop.s{stop-color:#d2fb50}}"
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 20" width="1200" height="20" aria-hidden="true">
<defs><style>{css}</style>
<linearGradient id="g" gradientUnits="userSpaceOnUse" x1="-260" y1="0" x2="0" y2="0">
  <stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".85" class="s" stop-opacity="1"/><stop offset="1" stop-color="#fff" stop-opacity="0"/>
  <animateTransform attributeName="gradientTransform" type="translate" values="0 0;1460 0" dur="4.5s" repeatCount="indefinite"/>
</linearGradient></defs>
<path d="M0 10H1200" stroke="#8c959f" stroke-opacity=".35"/>
<path d="M0 10H1200" stroke="url(#g)" stroke-width="1.5"/>
<circle cx="600" cy="10" r="3" class="dot"><animate attributeName="r" values="2;4;2" dur="2.4s" repeatCount="indefinite"/></circle>
</svg>
'''


# ---------------------------------------------------------------- stack
def badge_uri(name):
    """Return a data URI for a 256x256 #242938 badge, wrapping glyph-only icons."""
    if name in ("firebase", "playwright"):
        glyph = (ICONS / f"{name}-glyph.svg").read_text(encoding="utf-8")
        inner = re.sub(r"^.*?<svg[^>]*>", "", glyph, count=1, flags=re.S)
        inner = re.sub(r"</svg>\s*$", "", inner)
        tx, ty, sc = (50, 28, 0.61) if name == "firebase" else (33, 57, 0.74)
        raw = ('<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256" viewBox="0 0 256 256">'
               '<rect width="256" height="256" fill="#242938" rx="60"/>'
               f'<g transform="translate({tx} {ty}) scale({sc})">{inner}</g></svg>')
    else:
        raw = (ICONS / f"{name}.svg").read_text(encoding="utf-8")
    raw = re.sub(r'\s(width|height)="[^"]*"', "", raw, count=2)
    if 'width=' not in raw.split(">", 1)[0]:
        raw = raw.replace("<svg ", '<svg width="256" height="256" ', 1)
    return "data:image/svg+xml;base64," + base64.b64encode(raw.encode("utf-8")).decode("ascii")


def build_stack():
    W, H = 1200, 462
    quads = [
        # title, caption, icons, center x, top y, title y, caption y
        ("Frontend", "Vue · Nuxt · React · TypeScript · JavaScript",
         ["vue", "nuxt", "react", "typescript", "javascript"], 300, 84, 58, 188),
        ("UI & Design", "Figma · Tailwind CSS · HTML5 · CSS3",
         ["figma", "tailwindcss", "html", "css"], 900, 84, 58, 188),
        ("Backend & Data", "Node.js · Express · Firebase · Supabase · PostgreSQL",
         ["nodejs", "express", "firebase", "supabase", "postgresql"], 300, 314, 288, 418),
        ("Tools & DevOps", "Git · GitHub · Vite · Vercel · Playwright",
         ["git", "github", "vite", "vercel", "playwright"], 900, 314, 288, 418),
    ]
    title_d = [0.15, 0.30, 0.45, 0.60]
    cap_d = [0.65, 0.80, 0.95, 1.10]
    bodies = []
    icon_delay = 0.40
    for qi, (title, caption, icons, cx, y, ty, cy) in enumerate(quads):
        bodies.append(f'<g class="up" style="animation-delay:{title_d[qi]:.2f}s">'
                      f'<text x="{cx:.1f}" y="{ty}" text-anchor="middle" class="t fg">{esc(title)}</text></g>')
        start = cx - (len(icons) - 1) * 40 - 32
        for k, name in enumerate(icons):
            x = start + k * 80
            bodies.append(f'<image class="pop" style="animation-delay:{icon_delay:.2f}s" '
                          f'href="{badge_uri(name)}" x="{x:.1f}" y="{y}" width="64" height="64"/>')
            icon_delay += 0.035
        bodies.append(f'<g class="up" style="animation-delay:{cap_d[qi]:.2f}s">'
                      f'<text x="{cx:.1f}" y="{cy}" text-anchor="middle" class="c mute">{esc(caption)}</text></g>')

    css = f"""
@font-face{{font-family:'M';font-weight:500;src:url(data:font/woff;base64,{MEDIUM}) format('woff')}}
.fg{{fill:#0b0d0e}} .mute{{fill:#5f665f}} .faint{{fill:#788079}} .rule{{stroke:#d9ded6}} .acc{{fill:#4d7c0f}}
@media (prefers-color-scheme: dark){{.fg{{fill:#f1f4ec}} .mute{{fill:#98a09a}} .faint{{fill:#8b938d}} .rule{{stroke:#262c2d}} .acc{{fill:#d2fb50}}}}
.up{{opacity:0;animation:up .8s cubic-bezier(.2,.8,.2,1) forwards}}
.pop{{opacity:0;transform-box:fill-box;transform-origin:center;animation:pop .6s cubic-bezier(.3,1.5,.5,1) forwards}}
@keyframes up{{from{{opacity:0;transform:translateY(10px)}}to{{opacity:1;transform:none}}}}
@keyframes pop{{from{{opacity:0;transform:scale(.6)}}to{{opacity:1;transform:scale(1)}}}}
.t{{font:600 26px 'M','Inter Display',Inter,Helvetica,Arial,sans-serif;letter-spacing:-.3px}}
.c{{font:500 15px 'M',Inter,Helvetica,Arial,sans-serif}}
@media (prefers-reduced-motion: reduce){{.up,.pop{{animation:none;opacity:1;transform:none}}}}
""".strip()

    aria = ("Tech stack. Frontend: Vue, Nuxt, React, TypeScript, JavaScript. "
            "UI and design: Figma, Tailwind CSS, HTML5, CSS3. "
            "Backend and data: Node.js, Express, Firebase, Supabase, PostgreSQL. "
            "Tools and DevOps: Git, GitHub, Vite, Vercel, Playwright.")
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{html.escape(aria)}">
<defs><style>{css}</style></defs>
<path d="M600.0 16V446M16 230H1184" class="rule" stroke-width="1"/>
<circle cx="600.0" cy="230" r="4" class="acc"/>
{''.join(bodies)}
</svg>
'''


# ---------------------------------------------------------------- numbers
def build_numbers():
    stats = [
        ("6", "+", "YEARS SHIPPING"),
        ("139", "", "PUBLIC REPOSITORIES"),
        ("52", "", "LIVE PROJECT DEMOS"),
        ("3", "", "PRODUCTION ROLES"),
        ("100", "L", "MECHATRONICS @ FUTMINNA"),
    ]
    W, H = 1200, 170
    centers = [120, 360, 600, 840, 1080]
    bodies = []
    for i, ((num, suffix, label), cx) in enumerate(zip(stats, centers)):
        if suffix:
            value = f'{num}<tspan class="acc sfx">{esc(suffix)}</tspan>'
        else:
            value = num
        bodies.append(
            f'<g class="up" style="animation-delay:{0.10 + i * 0.12:.2f}s">\n'
            f'  <text x="{cx:.1f}" y="88" text-anchor="middle" class="n fg">{value}</text>\n'
            f'  <text x="{cx:.1f}" y="124" text-anchor="middle" class="l faint">{esc(label)}</text>\n'
            f'</g>'
        )

    css = f"""
@font-face{{font-family:'B';font-weight:700;src:url(data:font/woff;base64,{BOLD}) format('woff')}}
@font-face{{font-family:'M';font-weight:500;src:url(data:font/woff;base64,{MEDIUM}) format('woff')}}
.fg{{fill:#0b0d0e}} .mute{{fill:#5f665f}} .faint{{fill:#788079}} .rule{{stroke:#d9ded6}} .acc{{fill:#4d7c0f}}
@media (prefers-color-scheme: dark){{.fg{{fill:#f1f4ec}} .mute{{fill:#98a09a}} .faint{{fill:#8b938d}} .rule{{stroke:#262c2d}} .acc{{fill:#d2fb50}}}}
.up{{opacity:0;animation:up .8s cubic-bezier(.2,.8,.2,1) forwards}}
@keyframes up{{from{{opacity:0;transform:translateY(10px)}}to{{opacity:1;transform:none}}}}
.n{{font:700 60px 'B','M','Inter Display',Inter,Helvetica,Arial,sans-serif;letter-spacing:-1.5px}}
.sfx{{font:700 54px 'M','Inter Display',Inter,Helvetica,Arial,sans-serif;letter-spacing:-1px}}
.l{{font:500 11px 'M',Inter,Helvetica,Arial,sans-serif;letter-spacing:2px}}
@media (prefers-reduced-motion: reduce){{.up{{animation:none;opacity:1;transform:none}}}}
""".strip()

    dividers = "".join(f'<path d="M{x} 36V140" class="rule" stroke-width="1"/>' for x in (240, 480, 720, 960))
    aria = ("6+ years shipping, 139 public repositories, 52 live project demos, "
            "3 production roles, 100 level Mechatronics Engineering at FUTMinna.")
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{html.escape(aria)}">
<defs><style>{css}</style></defs>
{''.join(bodies)}
{dividers}
</svg>
'''


# ---------------------------------------------------------------- footer
def build_footer():
    W, H = 1200, 170

    def wave_path(y0, amp, period, phase):
        pts = []
        x = 0
        steps = (W + period) // 10
        for i in range(steps + 1):
            xx = i * 10
            yy = y0 + amp * math.sin(2 * math.pi * xx / period + phase)
            pts.append(f"{'M' if i == 0 else 'L'}{xx:.0f} {yy:.1f}")
        return " ".join(pts)

    waves = [
        # y0, amp, period, phase, speed, direction (+1 left, -1 right), opacity, width
        (84, 18, 300, 0.0, 16, +1, 0.20, 1.5),
        (94, 11, 240, 1.1, 11, -1, 0.15, 1.2),
        (74, 9, 360, 2.3, 19, +1, 0.12, 1.2),
        (100, 15, 400, 0.7, 13, -1, 0.26, 1.4),
    ]
    wave_svg = []
    keyframes = []
    for i, (y0, amp, period, phase, speed, direction, opacity, sw) in enumerate(waves):
        d = wave_path(y0, amp, period, phase)
        wave_svg.append(f'<path class="wv w{i}" d="{d}"/>')
        if direction > 0:
            keyframes.append(f"@keyframes w{i}{{from{{transform:translateX(0)}}to{{transform:translateX(-{period}px)}}}}")
        else:
            keyframes.append(f"@keyframes w{i}{{from{{transform:translateX(-{period}px)}}to{{transform:translateX(0)}}}}")
        keyframes[-1] += f".w{i}{{stroke-opacity:{opacity};stroke-width:{sw};animation:w{i} {speed}s linear infinite}}"

    css = (
        ".wv{fill:none;stroke:#d2fb50;stroke-linecap:round}"
        + "".join(keyframes)
        + ".ft{font:500 13px ui-monospace,'SFMono-Regular',Menlo,Consolas,'Liberation Mono',monospace;fill:#98a09a;letter-spacing:4px}"
        + "@media (prefers-reduced-motion: reduce){.wv{animation:none}}"
    )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Thanks for stopping by">
<defs><style>{css}</style>
<linearGradient id="fade" x1="0" x2="1"><stop offset="0" stop-color="#000" stop-opacity="1"/><stop offset=".15" stop-color="#000" stop-opacity="0"/><stop offset=".85" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity="1"/></linearGradient>
<mask id="m"><rect width="{W}" height="{H}" fill="#fff"/><rect width="{W}" height="{H}" fill="url(#fade)"/></mask></defs>
<rect x=".5" y=".5" width="1199" height="169" rx="14" fill="#0a0c0a" stroke="#262c2d"/>
<g mask="url(#m)">{''.join(wave_svg)}</g>
<text x="600.0" y="142" text-anchor="middle" class="ft">THANKS FOR STOPPING BY</text>
</svg>
'''


def main():
    write("hero-blocks.svg", build_hero())
    write("terminal.svg", build_terminal())
    write("pipeline.svg", build_pipeline())
    write("divider.svg", build_divider())
    write("stack.svg", build_stack())
    write("numbers.svg", build_numbers())
    write("footer.svg", build_footer())


if __name__ == "__main__":
    main()
