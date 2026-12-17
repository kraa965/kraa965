#!/usr/bin/env python3
"""Build a GitHub profile language dashboard from public repository metadata."""
from __future__ import annotations

import html
import json
import os
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

USER = "kraa965"
API = "https://api.github.com"
TOKEN = os.getenv("METRICS_TOKEN", "").strip()
OUT = Path("assets/generated/language-dashboard.svg")

COLORS = {
    "Python": "#3572A5", "TypeScript": "#3178C6", "JavaScript": "#F1E05A",
    "Rust": "#DEA584", "C++": "#F34B7D", "C": "#555555", "C#": "#178600",
    "Java": "#B07219", "Go": "#00ADD8", "HTML": "#E34C26", "CSS": "#563D7C",
    "Shell": "#89E051", "Jupyter Notebook": "#DA5B0B", "Dart": "#00B4AB",
    "Kotlin": "#A97BFF", "Swift": "#F05138", "PHP": "#4F5D95",
    "Ruby": "#701516", "Vue": "#41B883", "SCSS": "#C6538C",
}

def request_json(url: str):
    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "kraa965-profile-dashboard",
    }
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=30) as response:
            return json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", "replace")
        raise RuntimeError(f"GitHub API {exc.code} for {url}: {body[:500]}") from exc

def get_repositories():
    repos = []
    page = 1
    while True:
        batch = request_json(
            f"{API}/users/{USER}/repos?type=owner&per_page=100&page={page}&sort=updated"
        )
        if not batch:
            break
        repos.extend(r for r in batch if not r.get("fork", False))
        if len(batch) < 100:
            break
        page += 1
    return repos

def get_languages(repo):
    return request_json(f"{API}/repos/{USER}/{repo['name']}/languages")

def esc(value):
    return html.escape(str(value), quote=True)

def build_svg(repos, language_repos, language_bytes, total_stars, total_forks):
    width = 1100
    languages = sorted(language_repos, key=lambda x: (language_repos[x], language_bytes[x]), reverse=True)
    total_bytes = sum(language_bytes.values())
    top = languages[:9]
    height = 330 + max(1, len(top)) * 48
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#0D1D2D"/><stop offset="1" stop-color="#09131F"/></linearGradient><linearGradient id="accent"><stop stop-color="#2DBDEB"/><stop offset="1" stop-color="#43E0BD"/></linearGradient></defs>',
        f'<rect width="{width}" height="{height}" rx="18" fill="url(#bg)" stroke="#29465D"/>',
        '<text x="42" y="52" fill="#4DDCF7" font-family="Segoe UI,Arial,sans-serif" font-size="14" letter-spacing="3">WOLF 965 / REPOSITORY INTELLIGENCE</text>',
        '<text x="42" y="91" fill="#F1F7FB" font-family="Segoe UI,Arial,sans-serif" font-size="27" font-weight="700">LANGUAGE DISTRIBUTION</text>',
        '<text x="42" y="119" fill="#8FA8BC" font-family="Segoe UI,Arial,sans-serif" font-size="13">Original public repositories · GitHub language metadata</text>',
    ]
    cards = [
        ("PUBLIC REPOSITORIES", len(repos)),
        ("STARS", total_stars),
        ("FORKS", total_forks),
        ("LANGUAGES", len(languages)),
    ]
    card_w = 240
    for i, (label, value) in enumerate(cards):
        x = 42 + i * (card_w + 20)
        parts += [
            f'<rect x="{x}" y="145" width="{card_w}" height="78" rx="12" fill="#10283A" stroke="#29465D"/>',
            f'<text x="{x+18}" y="174" fill="#8FA8BC" font-family="Segoe UI,Arial,sans-serif" font-size="11" letter-spacing="1.2">{esc(label)}</text>',
            f'<text x="{x+18}" y="207" fill="#F1F7FB" font-family="Segoe UI,Arial,sans-serif" font-size="27" font-weight="700">{value:,}</text>',
        ]
    ]
    parts.append('<text x="42" y="267" fill="#F1F7FB" font-family="Segoe UI,Arial,sans-serif" font-size="18" font-weight="700">Repositories using each language</text>')
    parts.append('<text x="1058" y="267" fill="#8FA8BC" text-anchor="end" font-family="Segoe UI,Arial,sans-serif" font-size="11">COUNT · REPOSITORIES</text>')
    if not top:
        parts.append('<text x="42" y="315" fill="#9EB4C6" font-family="Segoe UI,Arial,sans-serif" font-size="15">No language metadata found yet. Check repository visibility and API access.</text>')
    for i, lang in enumerate(top):
        y = 302 + i * 48
        count = language_repos[lang]
        pct = (language_bytes[lang] / total_bytes * 100) if total_bytes else 0
        color = COLORS.get(lang, "#43C6D9")
        bar_w = 650 * count / max(language_repos.values())
        parts += [
            f'<text x="42" y="{y+16}" fill="#EAF2F8" font-family="Segoe UI,Arial,sans-serif" font-size="14">{esc(lang)}</text>',
            f'<rect x="220" y="{y}" width="650" height="13" rx="6.5" fill="#1B3448"/>',
            f'<rect x="220" y="{y}" width="{bar_w:.1f}" height="13" rx="6.5" fill="{color}"/>',
            f'<text x="895" y="{y+12}" fill="#EAF2F8" font-family="Segoe UI,Arial,sans-serif" font-size="13">{count} repos</text>',
            f'<text x="1058" y="{y+12}" fill="#8FA8BC" text-anchor="end" font-family="Segoe UI,Arial,sans-serif" font-size="12">{pct:.1f}% bytes</text>',
        ]
    foot_y = height - 34
    parts += [
        f'<text x="42" y="{foot_y}" fill="#71899D" font-family="Segoe UI,Arial,sans-serif" font-size="11">Generated {time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime())} · Forks excluded · Archived repositories included</text>',
        '</svg>',
    ]
    return "\n".join(parts)

def main():
    repos = get_repositories()
    language_repos = {}
    language_bytes = {}
    stars = sum(int(r.get("stargazers_count", 0)) for r in repos)
    forks = sum(int(r.get("forks_count", 0)) for r in repos)

    # GitHub REST API rate limits are much less likely to be hit when using METRICS_TOKEN.
    with ThreadPoolExecutor(max_workers=8) as pool:
        futures = {pool.submit(get_languages, repo): repo for repo in repos}
        for future in as_completed(futures):
            repo = futures[future]
            try:
                langs = future.result()
            except Exception as exc:
                print(f"WARNING: skipped language data for {repo['name']}: {exc}")
                continue
            for lang, amount in langs.items():
                language_repos[lang] = language_repos.get(lang, 0) + 1
                language_bytes[lang] = language_bytes.get(lang, 0) + int(amount)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(build_svg(repos, language_repos, language_bytes, stars, forks), encoding="utf-8")
    print(f"Generated {OUT}: {len(repos)} repositories, {len(language_repos)} languages")
    print("Repository counts overlap when a repository contains multiple languages.")

if __name__ == "__main__":
    main()
