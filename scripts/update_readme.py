#!/usr/bin/env python3
import hashlib
import html
import json
import os
import re
import urllib.error
import urllib.request
from datetime import datetime

USER = os.environ.get("GITHUB_USER", "M41NUL")
PAT = os.environ.get("PROFILE_TOKEN", "")
TOKEN = PAT or os.environ.get("GITHUB_TOKEN", "")
README = os.environ.get("README_PATH", "README.md")
ASSET_DIR = os.environ.get("ASSET_DIR", "assets/generated")
MAX_REPOS = int(os.environ.get("MAX_REPOS", "6"))
MAX_ACTIVITY = int(os.environ.get("MAX_ACTIVITY", "6"))
MAX_RELEASES = int(os.environ.get("MAX_RELEASES", "4"))

CARD_W = 360
FONT = "-apple-system,'Segoe UI',Helvetica,Arial,sans-serif"
THEMES = {
    "dark": dict(BG="#0D1117", BORDER="#30363D", NAME="#F0F0F0", TEXT="#A0A0A0", MUTED="#8A8A8A", CHIP="#161B22"),
    "light": dict(BG="#FFFFFF", BORDER="#D0D7DE", NAME="#1F2328", TEXT="#3D444D", MUTED="#656D76", CHIP="#F6F8FA"),
}
BG = BORDER = NAME = TEXT = MUTED = CHIP_BG = ""


def set_theme(name):
    global BG, BORDER, NAME, TEXT, MUTED, CHIP_BG
    t = THEMES[name]
    BG, BORDER, NAME, TEXT, MUTED, CHIP_BG = t["BG"], t["BORDER"], t["NAME"], t["TEXT"], t["MUTED"], t["CHIP"]


set_theme("dark")
ACCENT = "#E11D2E"
LANG_COLORS = {
    "Python": "#3572A5", "Kotlin": "#A97BFF", "JavaScript": "#F1E05A",
    "HTML": "#E34C26", "Shell": "#89E051", "Java": "#B07219", "CSS": "#563D7C",
    "TypeScript": "#3178C6", "Dart": "#00B4AB", "Go": "#00ADD8",
}
KEEP = set()


def _request(url, data=None):
    req = urllib.request.Request(url, data=data)
    req.add_header("Accept", "application/vnd.github+json")
    req.add_header("User-Agent", "readme-updater")
    if TOKEN:
        req.add_header("Authorization", f"Bearer {TOKEN}")
    if data is not None:
        req.add_header("Content-Type", "application/json")
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def api(path):
    return _request(f"https://api.github.com{path}")


def graphql(query, variables):
    body = json.dumps({"query": query, "variables": variables}).encode()
    res = _request("https://api.github.com/graphql", data=body)
    if res.get("errors"):
        raise RuntimeError(res["errors"][0].get("message", "GraphQL error"))
    return res["data"]


def all_public_repos():
    if PAT:
        try:
            repos, page = [], 1
            while True:
                chunk = api(
                    "/user/repos?visibility=public&affiliation=owner,collaborator"
                    f"&sort=pushed&per_page=100&page={page}"
                )
                repos += chunk
                if len(chunk) < 100:
                    return repos
                page += 1
        except Exception as e:
            print("Could not list collaborator repos, falling back:", e)
    return api(f"/users/{USER}/repos?sort=pushed&per_page=100&type=owner")


def pinned_repos():
    q = """query($login:String!){user(login:$login){pinnedItems(first:6,types:REPOSITORY){
      nodes{... on Repository{name description url stargazerCount pushedAt
      owner{login} primaryLanguage{name color}}}}}}"""
    nodes = graphql(q, {"login": USER})["user"]["pinnedItems"]["nodes"]
    out = []
    for n in nodes:
        if not n:
            continue
        lang = n.get("primaryLanguage") or {}
        out.append(dict(
            name=n["name"] if n["owner"]["login"].lower() == USER.lower()
            else f'{n["owner"]["login"]}/{n["name"]}',
            desc=n.get("description"), url=n["url"], stars=n["stargazerCount"],
            pushed=n.get("pushedAt"), lang=lang.get("name"), lang_color=lang.get("color"),
        ))
    return out


def norm_rest(r):
    return dict(
        name=r["name"], desc=r.get("description"), url=r["html_url"],
        stars=r["stargazers_count"], pushed=r.get("pushed_at"),
        lang=r.get("language"), lang_color=None,
    )


def esc(s):
    return html.escape(s, quote=True)


def short(text, n):
    text = " ".join((text or "").split())
    return text if len(text) <= n else text[: n - 1].rstrip() + "…"


def short_date(iso):
    d = datetime.strptime(iso[:10], "%Y-%m-%d")
    return f"{d.strftime('%b')} {d.day}"


def write_svg(prefix, slug, svg, theme):
    slug = re.sub(r"[^A-Za-z0-9_.-]", "-", slug)
    os.makedirs(ASSET_DIR, exist_ok=True)
    h = hashlib.sha1(svg.encode("utf-8")).hexdigest()[:8]
    fname = f"{prefix}-{slug}-{h}-{theme}.svg"
    with open(os.path.join(ASSET_DIR, fname), "w", encoding="utf-8") as f:
        f.write(svg)
    KEEP.add(fname)
    return f"assets/generated/{fname}"


def write_themed(prefix, slug, build):
    """Render the same card in dark and light and return both paths."""
    paths = {}
    for theme in ("dark", "light"):
        set_theme(theme)
        paths[theme] = write_svg(prefix, slug, build(), theme)
    set_theme("dark")
    return paths


def frame(h, body):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{CARD_W}" height="{h}" viewBox="0 0 {CARD_W} {h}" font-family="{FONT}">
<defs><clipPath id="c"><rect x="0.5" y="0.5" width="{CARD_W - 1}" height="{h - 1}" rx="8"/></clipPath></defs>
<rect x="0.5" y="0.5" width="{CARD_W - 1}" height="{h - 1}" rx="8" fill="{BG}" stroke="{BORDER}"/>
<rect x="0" y="0" width="3" height="{h}" fill="{ACCENT}" clip-path="url(#c)"/>
{body}
</svg>
"""


def project_svg(p):
    h = 84
    parts = [f'<text x="20" y="27" font-size="15" font-weight="600" fill="{NAME}">{esc(short(p["name"], 30))}</text>']
    if p["desc"]:
        parts.append(f'<text x="20" y="48" font-size="12" fill="{TEXT}">{esc(short(p["desc"], 50))}</text>')
    x = 20
    if p["lang"]:
        color = p["lang_color"] or LANG_COLORS.get(p["lang"], "#8B949E")
        parts.append(f'<circle cx="{x + 4}" cy="69" r="4.5" fill="{esc(color)}"/>')
        parts.append(f'<text x="{x + 14}" y="73" font-size="11" fill="{MUTED}">{esc(p["lang"])}</text>')
        x += 14 + int(len(p["lang"]) * 6.4) + 14
    if p["stars"]:
        parts.append(f'<text x="{x}" y="73" font-size="11" fill="{MUTED}">★ {p["stars"]}</text>')
    if p["pushed"]:
        parts.append(
            f'<text x="{CARD_W - 16}" y="73" font-size="11" fill="{MUTED}" text-anchor="end">{esc(short_date(p["pushed"]))}</text>'
        )
    return frame(h, "\n".join(parts))


def activity_svg(a):
    h = 60
    body = (
        f'<text x="20" y="26" font-size="13" font-weight="600" fill="{NAME}">{esc(short(a["msg"], 40))}</text>\n'
        f'<text x="20" y="46" font-size="11" fill="{MUTED}">{esc(short(a["repo"], 26))} · {esc(short_date(a["date"]))}</text>'
    )
    return frame(h, body)


def release_svg(r):
    h = 60
    tag = short(r["tag"], 14)
    tw = int(len(tag) * 6.6) + 18
    parts = [
        f'<text x="20" y="26" font-size="13" font-weight="600" fill="{NAME}">{esc(short(r["repo"], 24))}</text>',
        f'<rect x="{CARD_W - 16 - tw}" y="11" width="{tw}" height="20" rx="10" fill="{CHIP_BG}" stroke="{BORDER}"/>',
        f'<text x="{CARD_W - 16 - tw / 2}" y="25" font-size="11" fill="{TEXT}" text-anchor="middle">{esc(tag)}</text>',
        f'<text x="20" y="46" font-size="11" fill="{MUTED}">{esc(short(r["name"], 30))} · {esc(short_date(r["date"]))}</text>',
    ]
    return frame(h, "\n".join(parts))


def cards_html(items):
    return '<p align="left">\n' + "\n".join(items) + "\n</p>"


def card_link(url, src, alt):
    return (
        f'<a href="{esc(url)}"><picture>'
        f'<source media="(prefers-color-scheme: dark)" srcset="{src["dark"]}">'
        f'<img alt="{esc(alt)}" src="{src["light"]}" width="{CARD_W}" />'
        f'</picture></a>'
    )


def projects_block(repos):
    projects = []
    try:
        projects = pinned_repos()
        print(f"Pinned repos found: {len(projects)}")
    except Exception as e:
        print("Pinned lookup failed, using latest repos:", e)
    if not projects:
        own = [r for r in repos if not r["fork"] and not r["archived"] and r["name"].lower() != USER.lower()]
        projects = [norm_rest(r) for r in own[:MAX_REPOS]]
    if not projects:
        return "_No public projects yet._"
    return cards_html(
        [card_link(p["url"], write_themed("card", p["name"], lambda p=p: project_svg(p)), p["name"]) for p in projects[:MAX_REPOS]]
    )


def activity_block(repos):
    items = []
    cand = [r for r in repos if not r["fork"] and not r["archived"] and r["name"].lower() != USER.lower()]
    for r in cand[:8]:
        try:
            commits = api(f"/repos/{r['full_name']}/commits?author={USER}&per_page=3")
        except urllib.error.HTTPError:
            continue
        for c in commits:
            msg = c["commit"]["message"].splitlines()[0]
            items.append(dict(date=c["commit"]["author"]["date"], repo=r["name"], msg=msg, url=c["html_url"]))
    items.sort(key=lambda a: a["date"], reverse=True)
    items = items[:MAX_ACTIVITY]
    if not items:
        return "_No recent public activity._"
    return cards_html(
        [card_link(a["url"], write_themed("act", f'{a["repo"]}-{a["date"][:10]}', lambda a=a: activity_svg(a)), a["msg"]) for a in items]
    )


def releases_block(repos):
    items = []
    cand = [r for r in repos if not r["fork"] and not r["archived"] and r["name"].lower() != USER.lower()]
    for r in cand[:15]:
        try:
            rel = api(f"/repos/{r['full_name']}/releases/latest")
        except urllib.error.HTTPError:
            continue
        date = rel.get("published_at") or rel.get("created_at")
        if not date:
            continue
        items.append(dict(
            repo=r["name"], tag=rel["tag_name"], name=rel.get("name") or rel["tag_name"],
            date=date, url=rel["html_url"],
        ))
    items.sort(key=lambda a: a["date"], reverse=True)
    items = items[:MAX_RELEASES]
    if not items:
        return "_No releases yet._"
    return cards_html(
        [card_link(a["url"], write_themed("rel", f'{a["repo"]}-{a["tag"]}', lambda a=a: release_svg(a)), f'{a["repo"]} {a["tag"]}') for a in items]
    )


def badge(label, value, href):
    src = f"https://img.shields.io/badge/{label}-{value}-111111?style=flat-square&labelColor=555555"
    return f'<a href="{href}"><img src="{src}" alt="{label}" /></a>'


def repo_badge(repos):
    count = len(repos)
    if not PAT:
        try:
            count = api(f"/users/{USER}")["public_repos"]
        except Exception:
            pass
    stars = sum(r["stargazers_count"] for r in repos if r["owner"]["login"].lower() == USER.lower())
    return (
        badge("Repos", count, f"https://github.com/{USER}?tab=repositories")
        + "\n  "
        + badge("Stars", stars, f"https://github.com/{USER}?tab=repositories&sort=stargazers")
    )


def replace_section(text, name, content):
    pattern = re.compile(rf"(<!--START_SECTION:{name}-->)(.*?)(<!--END_SECTION:{name}-->)", re.S)
    if not pattern.search(text):
        print(f"Marker for '{name}' not found, skipping.")
        return text
    return pattern.sub(lambda m: f"{m.group(1)}\n{content}\n{m.group(3)}", text)


def cleanup():
    if not os.path.isdir(ASSET_DIR):
        return
    for f in os.listdir(ASSET_DIR):
        if f.endswith(".svg") and f.startswith(("card-", "act-", "rel-")) and f not in KEEP:
            os.remove(os.path.join(ASSET_DIR, f))


def main():
    repos = all_public_repos()
    with open(README, encoding="utf-8") as f:
        text = f.read()
    text = replace_section(text, "repocount", repo_badge(repos))
    text = replace_section(text, "projects", projects_block(repos))
    text = replace_section(text, "releases", releases_block(repos))
    text = replace_section(text, "activity", activity_block(repos))
    with open(README, "w", encoding="utf-8") as f:
        f.write(text)
    cleanup()
    print("README updated.")


if __name__ == "__main__":
    main()
