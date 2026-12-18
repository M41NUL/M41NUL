import html
import os
import re
import textwrap

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "assets", "cards")
ICONS = os.path.join(HERE, "icons")
W = 360
WIDE = 724
FONT = "-apple-system,'Segoe UI',Helvetica,Arial,sans-serif"
BG = "none"
BORDER = "rgba(139,148,158,0.45)"
NAME = "#7D8590"
TEXT = "#7D8590"
MUTED = "#6E7781"
CHIP_BG = "rgba(139,148,158,0.14)"
LINE = "rgba(139,148,158,0.3)"
ACCENT = "#E11D2E"
WHITE = "#F0F0F0"
GREY = "#9AA4AF"
ANDROID = "#3DDC84"
PAGE_DARK = (13, 17, 23)


def _lin(c):
    c /= 255
    return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4


def _contrast(rgb, bg=(255, 255, 255)):
    la = 0.2126 * _lin(rgb[0]) + 0.7152 * _lin(rgb[1]) + 0.0722 * _lin(rgb[2])
    lb = 0.2126 * _lin(bg[0]) + 0.7152 * _lin(bg[1]) + 0.0722 * _lin(bg[2])
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


def tone(color):
    if color.upper() == WHITE:
        return TEXT
    h = color.lstrip("#")
    rgb = [int(h[i:i + 2], 16) for i in (0, 2, 4)]
    f = 1.0
    while f > 0.3 and _contrast([c * f for c in rgb]) < 2.6:
        f -= 0.03
    rgb = [c * f for c in rgb]
    m = 0.0
    while m < 0.9 and _contrast(rgb, PAGE_DARK) < 2.0:
        m += 0.05
        rgb = [c + (255 - c) * 0.05 for c in rgb]
    return "#%02X%02X%02X" % tuple(int(c) for c in rgb)


VALUE_X = 86

PROFILE = [
    ("Name", "Md. Mainul Islam"),
    ("Location", "Bangladesh"),
    ("Role", "Independent developer, Android and Python"),
    ("Open to", "Open source and freelance projects"),
]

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

ICON = {
    "Python": "python", "Kotlin": "kotlin", "JavaScript": "javascript", "TypeScript": "typescript",
    "HTML5": "html5", "CSS3": "css", "Bash": "gnubash", "Java": "openjdk", "PHP": "php",
    "C++": "cplusplus", "C": "c", "Go": "go", "Rust": "rust", "Dart": "dart", "Lua": "lua", "Ruby": "ruby",
    "Vercel": "vercel", "Render": "render", "Cloudflare": "cloudflare", "Netlify": "netlify",
    "Railway": "railway", "Google Cloud": "googlecloud", "Vultr": "vultr",
    "Fly.io": "flydotio", "Koyeb": "koyeb", "Firebase Hosting": "firebase",
    "Hugging Face": "huggingface", "DigitalOcean": "digitalocean", "Replit": "replit",
    "Android": "android", "Jetpack Compose": "jetpackcompose", "Material 3": "materialdesign",
    "Android Studio": "androidstudio", "Gradle": "gradle", "Room": "mdi-database",
    "Retrofit": "mdi-swap-vertical", "Coroutines": "mdi-sync", "WebView": "mdi-web",
    "Flutter": "flutter", "Expo": "expo", "Google Play": "googleplay", "Capacitor": "capacitor",
    "Node.js": "nodedotjs", "Express": "express", "Flask": "flask", "FastAPI": "fastapi",
    "REST APIs": "mdi-api", "Socket.IO": "socketdotio", "JWT": "jsonwebtokens",
    "Webhooks": "mdi-webhook", "Serverless": "serverless",
    "Automation Bots": "mdi-robot", "Telegram Bots": "telegram", "WhatsApp Bots": "whatsapp",
    "Facebook Bots": "facebook", "Instagram Bots": "instagram", "Discord Bots": "discord",
    "Game Bots": "mdi-gamepad-variant",
    "Git": "git", "GitHub": "github", "Linux": "linux", "Termux": "fa-terminal",
    "VS Code": "mdi-microsoft-visual-studio-code", "npm": "npm", "Postman": "postman",
    "Docker": "docker", "Vim": "vim", "curl": "curl", "ADB": "android",
    "Nginx": "nginx", "Termius": "termius", "Figma": "figma", "Wireshark": "wireshark", "ngrok": "ngrok",
    "MongoDB": "mongodb", "Firebase": "firebase", "SQLite": "sqlite", "Supabase": "supabase",
    "PostgreSQL": "postgresql", "MySQL": "mysql", "MariaDB": "mariadb", "Redis": "redis",
    "Upstash": "upstash", "Turso": "turso", "Appwrite": "appwrite", "PocketBase": "pocketbase",
    "Prisma": "prisma", "Elasticsearch": "elasticsearch", "Neo4j": "neo4j", "CockroachDB": "cockroachlabs",
}

STACK_ROWS = [
    [
        ("stack-languages", "Languages", WIDE, [("Python", "#3776AB"), ("Kotlin", "#7F52FF"), ("JavaScript", "#F7DF1E"), ("TypeScript", "#3178C6"), ("HTML5", "#E34F26"), ("CSS3", "#1572B6"), ("Bash", "#4EAA25"), ("Java", "#ED8B00"), ("PHP", "#777BB4"), ("C++", "#00599C"), ("C", "#A8B9CC"), ("Go", "#00ADD8"), ("Rust", "#DEA584"), ("Dart", "#0175C2"), ("Lua", "#6C7BD9"), ("Ruby", "#CC342D")]),
        ("stack-cloud", "Cloud and Hosting", WIDE, [("Vercel", WHITE), ("Render", "#46E3B7"), ("Cloudflare", "#F38020"), ("Netlify", "#00C7B7"), ("Railway", WHITE), ("Fly.io", "#9B7BFF"), ("Koyeb", WHITE), ("Firebase Hosting", "#FFCA28"), ("Hugging Face", "#FFD21E"), ("DigitalOcean", "#0080FF"), ("Replit", "#F26207"), ("Google Cloud", "#4285F4"), ("Vultr", "#5AB0F7")]),
    ],
    [
        ("stack-mobile", "Mobile Development", WIDE, [("Android", ANDROID), ("Kotlin", "#7F52FF"), ("Jetpack Compose", "#4285F4"), ("Material 3", "#9AA4AF"), ("Android Studio", ANDROID), ("Gradle", "#8FB8C7"), ("Room", ANDROID), ("Retrofit", ANDROID), ("Coroutines", "#7F52FF"), ("Firebase", "#FFCA28"), ("WebView", ANDROID), ("Flutter", "#54C5F8"), ("Expo", WHITE), ("Google Play", "#34A853"), ("Capacitor", "#53B9FF")]),
        ("stack-backend", "Backend", WIDE, [("Node.js", "#5FA04E"), ("Express", WHITE), ("Flask", WHITE), ("FastAPI", "#009688"), ("REST APIs", GREY), ("Socket.IO", WHITE), ("JWT", "#D63AFF"), ("Webhooks", GREY), ("Serverless", "#FD5750")]),
    ],
    [
        ("stack-bots", "Bots and Automation", WIDE, [("Automation Bots", GREY), ("Telegram Bots", "#2CA5E0"), ("WhatsApp Bots", "#25D366"), ("Facebook Bots", "#1877F2"), ("Instagram Bots", "#E4405F"), ("Discord Bots", "#5865F2"), ("Game Bots", "#FFB300")]),
        ("stack-database", "Database", WIDE, [("MongoDB", "#47A248"), ("Firebase", "#FFCA28"), ("SQLite", "#5BB0E0"), ("Supabase", "#3ECF8E"), ("PostgreSQL", "#4169E1"), ("MySQL", "#4479A1"), ("MariaDB", "#C0765A"), ("Redis", "#FF4438"), ("Upstash", "#00E9A3"), ("Turso", "#4FF8D2"), ("Appwrite", "#F02E65"), ("PocketBase", WHITE), ("Prisma", "#6B7FD7"), ("Elasticsearch", "#00BFB3"), ("Neo4j", "#4581C3"), ("CockroachDB", "#8A63FF")]),
    ],
    [
        ("stack-tools", "Tools", WIDE, [("Git", "#F05032"), ("GitHub", WHITE), ("Linux", "#FCC624"), ("Termux", WHITE), ("VS Code", "#007ACC"), ("npm", "#CB3837"), ("Postman", "#FF6C37"), ("Docker", "#2496ED"), ("Vim", "#019733"), ("curl", WHITE), ("ADB", ANDROID), ("Nginx", "#009639"), ("Termius", "#3DD6C0"), ("Figma", "#F24E1E"), ("Wireshark", "#1679A7"), ("ngrok", "#6F8BFF")]),
    ],
]

CONNECT = [
    ("website", "Website", "https://mainulssandbox.vercel.app", "vercel", WHITE),
    ("telegram", "Telegram", "https://t.me/mdmainulislaminfo", "telegram", "#2CA5E0"),
    ("whatsapp", "WhatsApp", "https://wa.me/8801308850528", "whatsapp", "#25D366"),
    ("facebook", "Facebook", "https://www.facebook.com/MainulsSandbox", "facebook", "#1877F2"),
    ("x", "X", "https://x.com/MainulsSandbox", "x", WHITE),
    ("instagram", "Instagram", "https://www.instagram.com/_whos_mainul", "instagram", "#E4405F"),
    ("tiktok", "TikTok", "https://www.tiktok.com/@_whos_mainul", "tiktok", WHITE),
    ("github", "GitHub", "https://github.com/M41NUL", "github", WHITE),
    ("gmail", "Gmail", "mailto:githubmainul@gmail.com", "gmail", "#D14836"),
]

esc = lambda s: html.escape(s, quote=True)
_cache = {}


def load_icon(key):
    if key not in _cache:
        with open(os.path.join(ICONS, f"{key}.svg"), encoding="utf-8") as f:
            svg = f.read()
        vb = [float(v) for v in re.search(r'viewBox="([^"]+)"', svg).group(1).split()]
        paths = re.findall(r'<path[^>]*?\sd="([^"]+)"', svg)
        _cache[key] = (vb[2], vb[3], vb[0], vb[1], paths)
    return _cache[key]


def icon_el(key, x, y, size, color):
    color = tone(color)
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


def title_el(t, w=W):
    return (f'<text x="20" y="27" font-size="15" font-weight="600" fill="{NAME}">{esc(t)}</text>'
            f'<line x1="20" y1="39" x2="{w - 20}" y2="39" stroke="{LINE}"/>')


def rule(y, w=W):
    return f'<line x1="20" y1="{y}" x2="{w - 20}" y2="{y}" stroke="{LINE}"/>'


def layout_bullets(title, sections):
    parts, y = [title_el(title)], 60
    for n, (label, items) in enumerate(sections):
        if n:
            y += 22
            parts.append(rule(y))
            y += 22
        parts.append(f'<text x="20" y="{y}" font-size="11" fill="{MUTED}">{esc(label)}</text>')
        y += 21
        for i, (text, icon, color) in enumerate(items):
            if i:
                y += 21
            parts.append(icon_el(icon, 20, y - 11, 13, color))
            parts.append(f'<text x="40" y="{y}" font-size="12.5" fill="{TEXT}">{esc(text)}</text>')
    return parts, y + 22


def layout_info(title, rows, h):
    parts, top = [title_el(title)], 62
    pitch = (h - 22 - top) / (len(rows) - 1)
    for n, (label, value) in enumerate(rows):
        y = round(top + pitch * n)
        if n:
            parts.append(rule(round(y - pitch / 2 - 4)))
        parts.append(f'<text x="20" y="{y}" font-size="11" fill="{MUTED}">{esc(label)}</text>')
        parts.append(f'<text x="{VALUE_X}" y="{y}" font-size="12.5" fill="{TEXT}">{esc(value)}</text>')
    return parts


def layout_chips(title, techs, w):
    parts, x, y = [title_el(title)], 20, 48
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
    with open(os.path.join(OUT, f"{name}.svg"), "w", encoding="utf-8") as f:
        f.write(frame(w, h, "\n".join(parts), title))


def connect_chip(label, icon, color):
    # Fixed-size pills so every row lines up (3 per row fits phone and PC)
    h = 30
    w = 100
    content = 16 + 7 + len(label) * 6.9
    x0 = round((w - content) / 2, 1)
    parts = [
        f'<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="15" fill="{CHIP_BG}" stroke="{BORDER}"/>',
        icon_el(icon, x0, 7, 16, color),
        f'<text x="{x0 + 23}" y="20" font-size="12" fill="{TEXT}">{esc(label)}</text>',
    ]
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" font-family="{FONT}">\n'
            f'<title>{esc(label)}</title>\n' + "\n".join(parts) + "\n</svg>\n")


def main():
    b, h = layout_bullets("Work", WORK)
    a = layout_info("Profile", PROFILE, h)
    save("profile", "Profile", a, W, h)
    save("work", "Work", b, W, h)
    for row in STACK_ROWS:
        for n, t, w, techs in row:
            parts, h2 = layout_chips(t, techs, w)
            save(n, t, parts, w, h2)
    for key, label, _, icon, color in CONNECT:
        with open(os.path.join(OUT, f"connect-{key}.svg"), "w", encoding="utf-8") as f:
            f.write(connect_chip(label, icon, color))
    print("cards built")


if __name__ == "__main__":
    main()
