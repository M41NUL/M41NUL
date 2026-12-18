#!/usr/bin/env python3
"""Auto-update README sections: latest projects and recent activity."""
import json
import os
import re
import urllib.request

USER = os.environ.get("GITHUB_USER", "M41NUL")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
README = os.environ.get("README_PATH", "README.md")
MAX_REPOS = int(os.environ.get("MAX_REPOS", "5"))
MAX_ACTIVITY = int(os.environ.get("MAX_ACTIVITY", "5"))


def api(path):
    req = urllib.request.Request(f"https://api.github.com{path}")
    req.add_header("Accept", "application/vnd.github+json")
    req.add_header("User-Agent", "readme-updater")
    if TOKEN:
        req.add_header("Authorization", f"Bearer {TOKEN}")
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def projects_block():
    repos = api(f"/users/{USER}/repos?sort=pushed&per_page=100&type=owner")
    repos = [
        r for r in repos
        if not r["fork"] and not r["archived"] and r["name"].lower() != USER.lower()
    ][:MAX_REPOS]
    if not repos:
        return "_No public projects yet._"
    lines = ["| Project | Description | Language | Stars |", "|:--|:--|:--|:--:|"]
    for r in repos:
        desc = (r["description"] or "").replace("|", "/")
        lang = r["language"] or "-"
        lines.append(
            f"| [**{r['name']}**]({r['html_url']}) | {desc} | {lang} | {r['stargazers_count']} |"
        )
    return "\n".join(lines)


def activity_block():
    events = api(f"/users/{USER}/events/public?per_page=100")
    items = []
    for e in events:
        if e["type"] != "PushEvent":
            continue
        repo = e["repo"]["name"]
        for c in reversed(e["payload"].get("commits", [])):
            msg = c["message"].splitlines()[0][:80].replace("|", "/")
            items.append(f"- `{repo.split('/')[-1]}`: {msg}")
            if len(items) >= MAX_ACTIVITY:
                return "\n".join(items)
    return "\n".join(items) if items else "_No recent public activity._"


def replace_section(text, name, content):
    pattern = re.compile(
        rf"(<!--START_SECTION:{name}-->)(.*?)(<!--END_SECTION:{name}-->)", re.S
    )
    if not pattern.search(text):
        print(f"Marker for '{name}' not found, skipping.")
        return text
    return pattern.sub(lambda m: f"{m.group(1)}\n{content}\n{m.group(3)}", text)


def main():
    with open(README, encoding="utf-8") as f:
        text = f.read()
    text = replace_section(text, "projects", projects_block())
    text = replace_section(text, "activity", activity_block())
    with open(README, "w", encoding="utf-8") as f:
        f.write(text)
    print("README updated.")


if __name__ == "__main__":
    main()
