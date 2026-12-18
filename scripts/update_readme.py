#!/usr/bin/env python3
"""Auto-update README: compact project cards (SVG) and recent activity."""
import hashlib
import html
import json
import os
import re
import urllib.error
import urllib.request
from datetime import datetime

USER = os.environ.get("GITHUB_USER", "M41NUL")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
README = os.environ.get("README_PATH", "README.md")
ASSET_DIR = os.environ.get("ASSET_DIR", "assets/generated")
MAX_REPOS = int(os.environ.get("MAX_REPOS", "6"))
MAX_ACTIVITY = int(os.environ.get("MAX_ACTIVITY", "5"))

CARD_W, CARD_H = 360, 84
FONT = "-apple-system,'Segoe UI',Helvetica,Arial,sans-serif"
THEMES = {
    "light": dict(bg="#FFFFFF", border="#E5E5E5", name="#111111", text="#555555", muted="#777777"),
    "dark": dict(bg="#0D1117", border="#30363D", name="#F0F0F0", text="#A0A0A0", muted="#8A8A8A"),
}
ACCENT = "#E11D2E"
LANG_COLORS = {
    "Python": "#3572A5", "Kotlin": "#A97BFF", "JavaScript": "#F1E05A",
    "HTML": "#E34C26", "Shell": "#89E051", "Java": "#B07219", "CSS": "#563D7C",
    "TypeScript": "#3178C6", "Dart": "#00B4AB", "Go": "#00ADD8",
}


def api(path):
    req = urllib.request.Request(f"https://api.github.com{path}")
    req.add_header("Accept", "application/vnd.github+json")
    req.add_header("User-Agent", "readme-updater")
    if TOKEN:
        req.add_header("Authorization", f"Bearer {TOKEN}")
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def get_repos():
    repos = api(f"/users/{USER}/repos?sort=pushed&per_page=100&type=owner")
    return [
        r for r in repos
        if not r["fork"] and not r["archived"] and r["name"].lower() != USER.lower()
    ]


def short(text, n):
    text = " ".join((text or "").split())
    return text if len(text) <= n else text[: n - 1].rstrip() + "…"


def short_date(iso):
    d = datetime.strptime(iso[:10], "%Y-%m-%d")
    return f"{d.strftime('%b')} {d.day}"


def card_svg(repo, theme):
    t = THEMES[theme]
    esc = lambda s: html.escape(s, quote=True)
    name = esc(short(repo["name"], 30))
    desc = esc(short(repo["description"], 50)) if repo["description"] else ""
    lang = repo["language"]
    parts = []
    x = 20
    if lang:
        color = LANG_COLORS.get(lang, "#8B949E")
        parts.append(f'<circle cx="{x + 4}" cy="69" r="4.5" fill="{color}"/>')
        parts.append(f'<text x="{x + 14}" y="73" font-size="11" fill="{t["muted"]}">{esc(lang)}</text>')
        x += 14 + int(len(lang) * 6.4) + 14
    if repo["stargazers_count"]:
        parts.append(f'<text x="{x}" y="73" font-size="11" fill="{t["muted"]}">★ {repo["stargazers_count"]}</text>')
    when = short_date(repo["pushed_at"]) if repo.get("pushed_at") else ""
    if when:
        parts.append(
            f'<text x="{CARD_W - 16}" y="73" font-size="11" fill="{t["muted"]}" text-anchor="end">{esc(when)}</text>'
        )
    desc_el = (
        f'<text x="20" y="48" font-size="12" fill="{t["text"]}">{desc}</text>' if desc else ""
    )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{CARD_W}" height="{CARD_H}" viewBox="0 0 {CARD_W} {CARD_H}" font-family="{FONT}">
<title>{name}</title>
<defs><clipPath id="c"><rect x="0.5" y="0.5" width="{CARD_W - 1}" height="{CARD_H - 1}" rx="8"/></clipPath></defs>
<rect x="0.5" y="0.5" width="{CARD_W - 1}" height="{CARD_H - 1}" rx="8" fill="{t["bg"]}" stroke="{t["border"]}"/>
<rect x="0" y="0" width="3" height="{CARD_H}" fill="{ACCENT}" clip-path="url(#c)"/>
<text x="20" y="27" font-size="15" font-weight="600" fill="{t["name"]}">{name}</text>
{desc_el}
{"".join(parts)}
</svg>
"""


def projects_block(repos):
    repos = repos[:MAX_REPOS]
    if not repos:
        return "_No public projects yet._"
    os.makedirs(ASSET_DIR, exist_ok=True)
    keep = set()
    cards = []
    for r in repos:
        slug = re.sub(r"[^A-Za-z0-9_.-]", "-", r["name"])
        srcs = {}
        for theme in THEMES:
            svg = card_svg(r, theme)
            h = hashlib.sha1(svg.encode("utf-8")).hexdigest()[:8]
            fname = f"card-{slug}-{theme}-{h}.svg"
            with open(os.path.join(ASSET_DIR, fname), "w", encoding="utf-8") as f:
                f.write(svg)
            keep.add(fname)
            srcs[theme] = f"{ASSET_DIR}/{fname}"
        alt = html.escape(r["name"], quote=True)
        cards.append(
            f'<a href="{r["html_url"]}">'
            f'<img alt="{alt}" src="{srcs["light"]}#gh-light-mode-only" width="{CARD_W}" />'
            f'<img alt="{alt}" src="{srcs["dark"]}#gh-dark-mode-only" width="{CARD_W}" />'
            f"</a>"
        )
    # remove stale cards
    for f in os.listdir(ASSET_DIR):
        if f.startswith("card-") and f.endswith(".svg") and f not in keep:
            os.remove(os.path.join(ASSET_DIR, f))
    return '<p align="center">\n' + "\n".join(cards) + "\n</p>"


def activity_block(repos):
    # The public events API no longer lists commits inside push events,
    # so read commits straight from the most recently pushed repos.
    items = []
    for r in repos[:6]:
        try:
            commits = api(f"/repos/{USER}/{r['name']}/commits?author={USER}&per_page=3")
        except urllib.error.HTTPError:
            continue  # empty repo, no access, etc.
        for c in commits:
            msg = short(c["commit"]["message"].splitlines()[0], 60).replace("|", "/")
            items.append((c["commit"]["author"]["date"], r["name"], msg, c["html_url"]))
    items.sort(reverse=True)
    items = items[:MAX_ACTIVITY]
    if not items:
        return "_No recent public activity._"
    return "\n".join(
        f"- [{msg}]({url}) · `{name}` · {short_date(date)}" for date, name, msg, url in items
    )


def replace_section(text, name, content):
    pattern = re.compile(
        rf"(<!--START_SECTION:{name}-->)(.*?)(<!--END_SECTION:{name}-->)", re.S
    )
    if not pattern.search(text):
        print(f"Marker for '{name}' not found, skipping.")
        return text
    return pattern.sub(lambda m: f"{m.group(1)}\n{content}\n{m.group(3)}", text)


def main():
    repos = get_repos()
    with open(README, encoding="utf-8") as f:
        text = f.read()
    text = replace_section(text, "projects", projects_block(repos))
    text = replace_section(text, "activity", activity_block(repos))
    with open(README, "w", encoding="utf-8") as f:
        f.write(text)
    print("README updated.")


if __name__ == "__main__":
    main()
