#!/usr/bin/env python3
"""Build the static About + Tech Stack cards (dark SVGs) into assets/cards/.

Edit the data below and run:  python scripts/build_static_cards.py
Then commit the changed SVGs. (File names stay the same, so README needs no edit
unless you add a brand new card.)

Icons live in scripts/icons/ as plain SVG files (24x24 or similar, single path).
Each chip uses the icon mapped to its name in ICON below. To add one, drop an SVG
into scripts/icons/ and add a line to ICON.
"""
import html
import os
import re
import textwrap

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "assets", "cards")
ICONS = os.path.join(HERE, "icons")
W = 360          # normal card width
WIDE = 724       # full-row card (two normal cards + the gap between them)
FONT = "-apple-system,'Segoe UI',Helvetica,Arial,sans-serif"
BG, BORDER, NAME, TEXT, MUTED, CHIP_BG = "#0D1117", "#30363D", "#F0F0F0", "#C9D1D9", "#8A8A8A", "#161B22"
ACCENT = "#E11D2E"
CARD_VERSION = 2   # bump this when you change a card: GitHub caches images by file name
README = os.path.join(HERE, "..", "README.md")
WHITE = "#F0F0F0"
GREY = "#9AA4AF"
ANDROID = "#3DDC84"

PROFILE = [
    ("Name", "Md. Mainul Islam"),
    ("Location", "Bangladesh"),
    ("Role", "Independent developer, Android and Python"),
    ("Available for", "Open source collaboration and freelance projects"),
]

# (text, icon, colour)
WORK = [
    ("Focus", [
        ("Android apps with Kotlin and Jetpack Compose", "android", ANDROID),
        ("Python automation and Telegram bots", "python", "#3776AB"),
        ("Web tools and REST APIs", "mdi-web", GREY),
    ]),
    ("Built with", [
        ("Termux and Linux", "fa-terminal", WHITE),
        ("Deployed on Vercel, Render and Cloudflare", "vercel", WHITE),
    ]),
]

# tech name -> icon file in scripts/icons/ (without .svg)
ICON = {
    # languages
    "Python": "python", "Kotlin": "kotlin", "JavaScript": "javascript", "TypeScript": "typescript",
    "HTML5": "html5", "CSS3": "css", "Bash": "gnubash", "Java": "openjdk", "PHP": "php",
    "C++": "cplusplus", "C": "c", "Go": "go", "Rust": "rust", "Dart": "dart", "Lua": "lua", "Ruby": "ruby",
    # cloud and hosting
    "Vercel": "vercel", "Render": "render", "Cloudflare": "cloudflare", "Netlify": "netlify",
    "Railway": "railway", "Google Cloud": "googlecloud", "Vultr": "vultr",
    "Fly.io": "flydotio", "Koyeb": "koyeb", "Firebase Hosting": "firebase",
    "Hugging Face": "huggingface", "DigitalOcean": "digitalocean", "Replit": "replit",
    # mobile
    "Android": "android", "Jetpack Compose": "jetpackcompose", "Material 3": "materialdesign",
    "Android Studio": "androidstudio", "Gradle": "gradle", "Room": "mdi-database",
    "Retrofit": "mdi-swap-vertical", "Coroutines": "mdi-sync", "WebView": "mdi-web",
    "Flutter": "flutter", "Expo": "expo", "Google Play": "googleplay", "Capacitor": "capacitor",
    # backend
    "Node.js": "nodedotjs", "Express": "express", "Flask": "flask", "FastAPI": "fastapi",
    "REST APIs": "mdi-api", "Socket.IO": "socketdotio", "JWT": "jsonwebtokens",
    "Webhooks": "mdi-webhook", "Serverless": "serverless",
    # bots
    "Automation Bots": "mdi-robot", "Telegram Bots": "telegram", "WhatsApp Bots": "whatsapp",
    "Facebook Bots": "facebook", "Instagram Bots": "instagram", "Discord Bots": "discord",
    "Game Bots": "mdi-gamepad-variant",
    # tools
    "Git": "git", "GitHub": "github", "Linux": "linux", "Termux": "fa-terminal",
    "VS Code": "mdi-microsoft-visual-studio-code", "npm": "npm", "Postman": "postman",
    "Docker": "docker", "Vim": "vim", "curl": "curl", "ADB": "android",
    "Nginx": "nginx", "Termius": "termius", "Figma": "figma", "Wireshark": "wireshark", "ngrok": "ngrok",
    # database
    "MongoDB": "mongodb", "Firebase": "firebase", "SQLite": "sqlite", "Supabase": "supabase",
    "PostgreSQL": "postgresql", "MySQL": "mysql", "MariaDB": "mariadb", "Redis": "redis",
    "Upstash": "upstash", "Turso": "turso", "Appwrite": "appwrite", "PocketBase": "pocketbase",
    "Prisma": "prisma", "Elasticsearch": "elasticsearch", "Neo4j": "neo4j", "CockroachDB": "cockroachlabs",
}

# (file name, title, width, [(tech, icon colour), ...]); cards in one row share a height
STACK_ROWS = [
    [
        ("stack-languages", "Languages", W, [("Python", "#3776AB"), ("Kotlin", "#7F52FF"), ("JavaScript", "#F7DF1E"), ("TypeScript", "#3178C6"), ("HTML5", "#E34F26"), ("CSS3", "#1572B6"), ("Bash", "#4EAA25"), ("Java", "#ED8B00"), ("PHP", "#777BB4"), ("C++", "#00599C"), ("C", "#A8B9CC"), ("Go", "#00ADD8"), ("Rust", "#DEA584"), ("Dart", "#0175C2"), ("Lua", "#6C7BD9"), ("Ruby", "#CC342D")]),
        ("stack-cloud", "Cloud and Hosting", W, [("Vercel", WHITE), ("Render", "#46E3B7"), ("Cloudflare", "#F38020"), ("Netlify", "#00C7B7"), ("Railway", WHITE), ("Fly.io", "#9B7BFF"), ("Koyeb", WHITE), ("Firebase Hosting", "#FFCA28"), ("Hugging Face", "#FFD21E"), ("DigitalOcean", "#0080FF"), ("Replit", "#F26207"), ("Google Cloud", "#4285F4"), ("Vultr", "#5AB0F7")]),
    ],
    [
        ("stack-mobile", "Mobile Development", W, [("Android", ANDROID), ("Kotlin", "#7F52FF"), ("Jetpack Compose", "#4285F4"), ("Material 3", "#9AA4AF"), ("Android Studio", ANDROID), ("Gradle", "#8FB8C7"), ("Room", ANDROID), ("Retrofit", ANDROID), ("Coroutines", "#7F52FF"), ("Firebase", "#FFCA28"), ("WebView", ANDROID), ("Flutter", "#54C5F8"), ("Expo", WHITE), ("Google Play", "#34A853"), ("Capacitor", "#53B9FF")]),
        ("stack-backend", "Backend", W, [("Node.js", "#5FA04E"), ("Express", WHITE), ("Flask", WHITE), ("FastAPI", "#009688"), ("REST APIs", GREY), ("Socket.IO", WHITE), ("JWT", "#D63AFF"), ("Webhooks", GREY), ("Serverless", "#FD5750")]),
    ],
    [
        ("stack-bots", "Bots and Automation", W, [("Automation Bots", GREY), ("Telegram Bots", "#2CA5E0"), ("WhatsApp Bots", "#25D366"), ("Facebook Bots", "#1877F2"), ("Instagram Bots", "#E4405F"), ("Discord Bots", "#5865F2"), ("Game Bots", "#FFB300")]),
        ("stack-database", "Database", W, [("MongoDB", "#47A248"), ("Firebase", "#FFCA28"), ("SQLite", "#5BB0E0"), ("Supabase", "#3ECF8E"), ("PostgreSQL", "#4169E1"), ("MySQL", "#4479A1"), ("MariaDB", "#C0765A"), ("Redis", "#FF4438"), ("Upstash", "#00E9A3"), ("Turso", "#4FF8D2"), ("Appwrite", "#F02E65"), ("PocketBase", WHITE), ("Prisma", "#6B7FD7"), ("Elasticsearch", "#00BFB3"), ("Neo4j", "#4581C3"), ("CockroachDB", "#8A63FF")]),
    ],
    [
        ("stack-tools", "Tools", WIDE, [("Git", "#F05032"), ("GitHub", WHITE), ("Linux", "#FCC624"), ("Termux", WHITE), ("VS Code", "#007ACC"), ("npm", "#CB3837"), ("Postman", "#FF6C37"), ("Docker", "#2496ED"), ("Vim", "#019733"), ("curl", WHITE), ("ADB", ANDROID), ("Nginx", "#009639"), ("Termius", "#3DD6C0"), ("Figma", "#F24E1E"), ("Wireshark", "#1679A7"), ("ngrok", "#6F8BFF")]),
    ],
]

esc = lambda s: html.escape(s, quote=True)
_cache = {}


def load_icon(key):
    """Return (viewbox_w, viewbox_h, viewbox_x, viewbox_y, [path d, ...]) for scripts/icons/<key>.svg"""
    if key not in _cache:
        with open(os.path.join(ICONS, f"{key}.svg"), encoding="utf-8") as f:
            svg = f.read()
        vb = [float(v) for v in re.search(r'viewBox="([^"]+)"', svg).group(1).split()]
        paths = re.findall(r'<path[^>]*?\sd="([^"]+)"', svg)
        _cache[key] = (vb[2], vb[3], vb[0], vb[1], paths)
    return _cache[key]


def icon_el(key, x, y, size, color):
    """Draw icon `key` inside the size x size box whose top-left corner is (x, y)."""
    vw, vh, vx, vy, paths = load_icon(key)
    s = size / max(vw, vh)
    tx = x + (size - vw * s) / 2 - vx * s
    ty = y + (size - vh * s) / 2 - vy * s
    d = "".join(paths) if len(paths) == 1 else None
    if d is not None:
        return f'<path transform="translate({tx:.2f} {ty:.2f}) scale({s:.4f})" d="{d}" fill="{color}"/>'
    inner = "".join(f'<path d="{p}"/>' for p in paths)
    return f'<g transform="translate({tx:.2f} {ty:.2f}) scale({s:.4f})" fill="{color}">{inner}</g>'


def frame(w, h, body, title):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" font-family="{FONT}">
<title>{esc(title)}</title>
<defs><clipPath id="c"><rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="8"/></clipPath></defs>
<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="8" fill="{BG}" stroke="{BORDER}"/>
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


def layout_bullets(title, sections):
    parts, y, last = [title_el(title)], 54, 54
    for label, items in sections:
        parts.append(f'<text x="20" y="{y}" font-size="11" fill="{MUTED}">{esc(label)}</text>')
        y += 20
        for text, icon, color in items:
            for i, line in enumerate(textwrap.wrap(text, 38)):
                last = y
                if i == 0:
                    parts.append(icon_el(icon, 20, y - 11, 13, color))
                parts.append(f'<text x="40" y="{y}" font-size="13" fill="{TEXT}">{esc(line)}</text>')
                y += 17
            y += 2
        y += 8
    return parts, last + 18


def layout_chips(title, techs, w):
    parts, x, y = [title_el(title)], 20, 40
    for name, color in techs:
        cw = int(len(name) * 7.1) + 36
        if x + cw > w - 20:
            x, y = 20, y + 30
        parts.append(f'<rect x="{x}" y="{y}" width="{cw}" height="22" rx="11" fill="{CHIP_BG}" stroke="{BORDER}"/>')
        parts.append(icon_el(ICON[name], x + 9, y + 5, 12, color))
        parts.append(f'<text x="{x + 27}" y="{y + 15}" font-size="12" fill="{TEXT}">{esc(name)}</text>')
        x += cw + 6
    return parts, y + 22 + 16


def save(name, title, parts, w, h):
    os.makedirs(OUT, exist_ok=True)
    for f in os.listdir(OUT):  # drop older copies of this card
        if f == f"{name}.svg" or re.fullmatch(re.escape(name) + r"-v\d+\.svg", f):
            os.remove(os.path.join(OUT, f))
    with open(os.path.join(OUT, f"{name}-v{CARD_VERSION}.svg"), "w", encoding="utf-8") as f:
        f.write(frame(w, h, "\n".join(parts), title))


def sync_readme():
    """Point the README at the versioned card files."""
    with open(README, encoding="utf-8") as f:
        text = f.read()
    text = re.sub(r"assets/cards/([a-z-]+?)(?:-v\d+)?\.svg", rf"assets/cards/\1-v{CARD_VERSION}.svg", text)
    with open(README, "w", encoding="utf-8") as f:
        f.write(text)


def main():
    a, ha = layout_info("Profile", PROFILE)
    b, hb = layout_bullets("Work", WORK)
    h = max(ha, hb)
    save("profile", "Profile", a, W, h)
    save("work", "Work", b, W, h)
    print("profile/work height", h)
    for row in STACK_ROWS:
        laid = [(n, t, w, *layout_chips(t, techs, w)) for n, t, w, techs in row]
        h = max(x[4] for x in laid)
        for n, t, w, parts, _ in laid:
            save(n, t, parts, w, h)
        print([x[0] for x in laid], "height", h)
    sync_readme()


if __name__ == "__main__":
    main()
