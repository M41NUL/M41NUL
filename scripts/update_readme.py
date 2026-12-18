#!/usr/bin/env python3
"""Auto-update README: pinned project cards, recent activity cards, repo count.

All cards are dark-only SVGs generated into assets/generated/.
Needs (optional but recommended) a classic token with `public_repo` scope in the
PROFILE_TOKEN secret: it enables pinned repos and counting repos you were
invited to. Without it the script falls back to your latest owned repos.
"""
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

CARD_W = 360
FONT = "-apple-system,'Segoe UI',Helvetica,Arial,sans-serif"
BG, BORDER, NAME, TEXT, MUTED = "#0D1117", "#30363D", "#F0F0F0", "#A0A0A0", "#8A8A8A"
ACCENT = "#E11D2E"
LANG_COLORS = {
    "Python": "#3572A5", "Kotlin": "#A97BFF", "JavaScript": "#F1E05A",
    "HTML": "#E34C26", "Shell": "#89E051", "Java": "#B07219", "CSS": "#563D7C",
    "TypeScript": "#3178C6", "Dart": "#00B4AB", "Go": "#00ADD8",
}
KEEP = set()


# ---------- GitHub API ----------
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
    """Owned + invited (collaborator) public repos. Needs the PAT."""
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
        except Exception as e:  # noqa: BLE001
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


# ---------- helpers ----------
def esc(s):
    return html.escape(s, quote=True)


def short(text, n):
    text = " ".join((text or "").split())
    return text if len(text) <= n else text[: n - 1].rstrip() + "…"


def short_date(iso):
    d = datetime.strptime(iso[:10], "%Y-%m-%d")
    return f"{d.strftime('%b')} {d.day}"


def write_svg(prefix, slug, svg):
    slug = re.sub(r"[^A-Za-z0-9_.-]", "-", slug)
    os.makedirs(ASSET_DIR, exist_ok=True)
    h = hashlib.sha1(svg.encode("utf-8")).hexdigest()[:8]
    fname = f"{prefix}-{slug}-{h}.svg"
    with open(os.path.join(ASSET_DIR, fname), "w", encoding="utf-8") as f:
        f.write(svg)
    KEEP.add(fname)
    return f"assets/generated/{fname}"


def frame(h, body):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{CARD_W}" height="{h}" viewBox="0 0 {CARD_W} {h}" font-family="{FONT}">
<defs><clipPath id="c"><rect x="0.5" y="0.5" width="{CARD_W - 1}" height="{h - 1}" rx="8"/></clipPath></defs>
<rect x="0.5" y="0.5" width="{CARD_W - 1}" height="{h - 1}" rx="8" fill="{BG}" stroke="{BORDER}"/>
<rect x="0" y="0" width="3" height="{h}" fill="{ACCENT}" clip-path="url(#c)"/>
{body}
</svg>
"""


# ---------- cards ----------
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


def cards_html(items):
    return '<p align="center">\n' + "\n".join(items) + "\n</p>"


def card_link(url, src, alt):
    return f'<a href="{esc(url)}"><img alt="{esc(alt)}" src="{src}" width="{CARD_W}" /></a>'


# ---------- sections ----------
def projects_block(repos):
    projects = []
    try:
        projects = pinned_repos()
        print(f"Pinned repos found: {len(projects)}")
    except Exception as e:  # noqa: BLE001
        print("Pinned lookup failed, using latest repos:", e)
    if not projects:
        own = [r for r in repos if not r["fork"] and not r["archived"] and r["name"].lower() != USER.lower()]
        projects = [norm_rest(r) for r in own[:MAX_REPOS]]
    if not projects:
        return "_No public projects yet._"
    return cards_html(
        [card_link(p["url"], write_svg("card", p["name"], project_svg(p)), p["name"]) for p in projects[:MAX_REPOS]]
    )


def activity_block(repos):
    # The public events API no longer lists commits inside push events,
    # so read commits straight from the most recently pushed repos.
    items = []
    cand = [r for r in repos if not r["fork"] and not r["archived"] and r["name"].lower() != USER.lower()]
    for r in cand[:8]:
        try:
            commits = api(f"/repos/{r['full_name']}/commits?author={USER}&per_page=3")
        except urllib.error.HTTPError:
            continue  # empty repo, no access, etc.
        for c in commits:
            msg = c["commit"]["message"].splitlines()[0]
            items.append(dict(date=c["commit"]["author"]["date"], repo=r["name"], msg=msg, url=c["html_url"]))
    items.sort(key=lambda a: a["date"], reverse=True)
    items = items[:MAX_ACTIVITY]
    if not items:
        return "_No recent public activity._"
    return cards_html(
        [card_link(a["url"], write_svg("act", f'{a["repo"]}-{a["date"][:10]}', activity_svg(a)), a["msg"]) for a in items]
    )


def repo_badge(repos):
    count = len(repos)
    if not PAT:
        try:
            count = api(f"/users/{USER}")["public_repos"]
        except Exception:  # noqa: BLE001
            pass
    src = f"https://img.shields.io/badge/Repositories-{count}-111111?style=flat-square&labelColor=555555"
    return (
        f'<a href="https://github.com/{USER}?tab=repositories">'
        f'<img src="{src}" alt="Public Repositories" /></a>'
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
        if f.endswith(".svg") and f.startswith(("card-", "act-")) and f not in KEEP:
            os.remove(os.path.join(ASSET_DIR, f))


def main():
    repos = all_public_repos()
    with open(README, encoding="utf-8") as f:
        text = f.read()
    text = replace_section(text, "repocount", repo_badge(repos))
    text = replace_section(text, "projects", projects_block(repos))
    text = replace_section(text, "activity", activity_block(repos))
    with open(README, "w", encoding="utf-8") as f:
        f.write(text)
    cleanup()
    print("README updated.")


if __name__ == "__main__":
    main()
