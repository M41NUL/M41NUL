#!/usr/bin/env python3
"""Build the static About + Tech Stack cards (dark SVGs) into assets/cards/.

Edit the data below and run:  python scripts/build_static_cards.py
Then commit the changed SVGs. (File names stay the same, so README needs no edit.)
"""
import html
import os
import textwrap

OUT = os.path.join(os.path.dirname(__file__), "..", "assets", "cards")
W = 360
FONT = "-apple-system,'Segoe UI',Helvetica,Arial,sans-serif"
BG, BORDER, NAME, TEXT, MUTED, CHIP_BG = "#0D1117", "#30363D", "#F0F0F0", "#C9D1D9", "#8A8A8A", "#161B22"
ACCENT = "#E11D2E"

PROFILE = [
    ("Name", "Md. Mainul Islam"),
    ("Location", "Bangladesh"),
    ("Role", "Independent developer"),
    ("Open to", "Collaboration on open source projects and freelance work"),
]
WORK = [
    ("Focus", "Android apps with Kotlin and Jetpack Compose, Python automation, Telegram bots, web tools and REST APIs"),
    ("Environment", "Termux and Linux, deployed on Vercel, Render and Cloudflare"),
]

# (file name, title, [(tech, brand colour), ...]); cards sharing a pair get the same height
STACK_PAIRS = [
    [
        ("stack-languages", "Languages", [("Python", "#3776AB"), ("Kotlin", "#7F52FF"), ("JavaScript", "#F7DF1E"), ("HTML5", "#E34F26"), ("Bash", "#4EAA25")]),
        ("stack-cloud", "Cloud and Hosting", [("Vercel", "#F0F0F0"), ("Render", "#46E3B7"), ("Cloudflare", "#F38020"), ("Netlify", "#00C7B7"), ("Railway", "#F0F0F0")]),
    ],
    [
        ("stack-mobile", "Mobile", [("Android", "#3DDC84"), ("Jetpack Compose", "#4285F4")]),
        ("stack-backend", "Backend", [("Node.js", "#5FA04E"), ("Telegram Bots", "#2CA5E0"), ("REST APIs", "#8A8A8A")]),
    ],
    [
        ("stack-database", "Database", [("MongoDB", "#47A248"), ("Firebase", "#FFCA28")]),
        ("stack-tools", "Tools", [("Git", "#F05032"), ("Linux", "#FCC624"), ("Termux", "#F0F0F0"), ("VS Code", "#007ACC"), ("npm", "#CB3837")]),
    ],
]

esc = lambda s: html.escape(s, quote=True)


def frame(h, body, title):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" viewBox="0 0 {W} {h}" font-family="{FONT}">
<title>{esc(title)}</title>
<defs><clipPath id="c"><rect x="0.5" y="0.5" width="{W - 1}" height="{h - 1}" rx="8"/></clipPath></defs>
<rect x="0.5" y="0.5" width="{W - 1}" height="{h - 1}" rx="8" fill="{BG}" stroke="{BORDER}"/>
<rect x="0" y="0" width="3" height="{h}" fill="{ACCENT}" clip-path="url(#c)"/>
{body}
</svg>
"""


def title_el(t):
    return f'<text x="20" y="27" font-size="15" font-weight="600" fill="{NAME}">{esc(t)}</text>'


def layout_info(title, rows):
    parts, y, last = [title_el(title)], 54, 54
    for label, value in rows:
        parts.append(f'<text x="20" y="{y}" font-size="11" fill="{MUTED}">{esc(label)}</text>')
        for i, line in enumerate(textwrap.wrap(value, 32)):
            last = y + 17 * i
            parts.append(f'<text x="104" y="{last}" font-size="13" fill="{TEXT}">{esc(line)}</text>')
        y = last + 26
    return parts, last + 18


def layout_chips(title, techs):
    parts, x, y = [title_el(title)], 20, 40
    for name, color in techs:
        w = int(len(name) * 6.6) + 24
        if x + w > W - 20:
            x, y = 20, y + 30
        parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="22" rx="11" fill="{CHIP_BG}" stroke="{BORDER}"/>')
        parts.append(f'<circle cx="{x + 11}" cy="{y + 11}" r="4" fill="{color}"/>')
        parts.append(f'<text x="{x + 20}" y="{y + 15}" font-size="12" fill="{TEXT}">{esc(name)}</text>')
        x += w + 6
    return parts, y + 22 + 16


def save(name, title, parts, h):
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, f"{name}.svg"), "w", encoding="utf-8") as f:
        f.write(frame(h, "\n".join(parts), title))


def main():
    a, ha = layout_info("Profile", PROFILE)
    b, hb = layout_info("Work", WORK)
    h = max(ha, hb)
    save("profile", "Profile", a, h)
    save("work", "Work", b, h)
    print("profile/work height", h)
    for pair in STACK_PAIRS:
        laid = [(n, t, *layout_chips(t, techs)) for n, t, techs in pair]
        h = max(x[3] for x in laid)
        for n, t, parts, _ in laid:
            save(n, t, parts, h)
        print([x[0] for x in laid], "height", h)


if __name__ == "__main__":
    main()
