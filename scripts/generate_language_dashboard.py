#!/usr/bin/env python3
"""Generate a visual language/repository dashboard for github.com/kraa965."""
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
    "Rust": "#DEA584", "C++": "#F34B7D", "C": "#858585", "C#": "#178600",
    "Java": "#B07219", "Go": "#00ADD8", "HTML": "#E34C26", "CSS": "#563D7C",
    "Shell": "#89E051", "Jupyter Notebook": "#DA5B0B", "Dart": "#00B4AB",
    "Kotlin": "#A97BFF", "Swift": "#F05138", "PHP": "#4F5D95",
    "Ruby": "#701516", "Vue": "#41B883", "SCSS": "#C6538C",
    "Dockerfile": "#384D54", "PowerShell": "#012456",
}

def request_json(url: str, attempts: int = 4):
    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "kraa965-repository-dashboard",
    }
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    for attempt in range(attempts):
        req = urllib.request.Request(url, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=40) as response:
                return json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            body = exc.read().decode("utf-8", "replace")
            if exc.code in (403, 429) and attempt < attempts - 1:
                retry = exc.headers.get("Retry-After")
                delay = int(retry) if retry and retry.isdigit() else 2 ** (attempt + 2)
                print(f"GitHub API rate limit; retrying in {delay}s")
                time.sleep(delay)
                continue
            raise RuntimeError(f"GitHub API {exc.code} for {url}: {body[:700]}") from exc
        except (urllib.error.URLError, TimeoutError) as exc:
            if attempt == attempts - 1:
                raise RuntimeError(f"GitHub API request failed for {url}: {exc}") from exc
            time.sleep(2 ** attempt)
    raise RuntimeError(f"GitHub API request failed after {attempts} attempts: {url}")

def get_repositories():
    repos = []
    page = 1
    while True:
        # /user/repos is required here: /users/{username}/repos only returns
        # public repositories. visibility=all + affiliation=owner includes
        # private repositories the token is allowed to see.
        batch = request_json(
            f"{API}/user/repos?visibility=all&affiliation=owner&per_page=100&page={page}&sort=updated"
        )
        if not batch:
            break
        repos.extend(
            r for r in batch
            if not r.get("fork", False)
            and r.get("owner", {}).get("login", "").lower() == USER.lower()
        )
        if len(batch) < 100:
            break
        page += 1
    return repos

def get_languages(repo):
    return request_json(f"{API}/repos/{USER}/{repo['name']}/languages")

def esc(value):
    return html.escape(str(value), quote=True)

def build_svg(repos, language_repos, language_bytes, total_stars, total_forks):
    width = 1120
    languages = sorted(language_repos, key=lambda x: (language_repos[x], language_bytes[x]), reverse=True)
    total_bytes = sum(language_bytes.values())
    top = languages[:10]
    height = 650 + len(top) * 43
    max_count = max(language_repos.values(), default=1)
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#0D1D2D"/><stop offset="1" stop-color="#07111D"/></linearGradient><linearGradient id="cyan" x1="0" y1="0" x2="1" y2="0"><stop stop-color="#2DBDEB"/><stop offset="1" stop-color="#43E0BD"/></linearGradient><filter id="soft"><feGaussianBlur stdDeviation="9"/></filter></defs>',
        f'<rect width="{width}" height="{height}" rx="20" fill="url(#bg)" stroke="#29465D"/>',
        '<circle cx="1050" cy="35" r="95" fill="#1D7994" opacity=".12" filter="url(#soft)"/>',
        '<text x="42" y="48" fill="#4DDCF7" font-family="Segoe UI,Arial,sans-serif" font-size="13" letter-spacing="3">WOLF 965 / ENGINEERING ANALYTICS</text>',
        '<text x="42" y="91" fill="#F1F7FB" font-family="Segoe UI,Arial,sans-serif" font-size="29" font-weight="700">YOUR CODEBASE, BY THE NUMBERS</text>',
        '<text x="42" y="119" fill="#8FA8BC" font-family="Segoe UI,Arial,sans-serif" font-size="13">Owned repositories ? public + private ? GitHub Languages API</text>',
    ]
    private_count = sum(1 for repo in repos if repo.get("private", False))
    public_count = len(repos) - private_count

    cards = [
        ("ALL REPOSITORIES", len(repos)),
        ("PRIVATE REPOSITORIES", private_count),
        ("PUBLIC REPOSITORIES", public_count),
        ("STARS EARNED", total_stars),
        ("FORKS", total_forks),
        ("LANGUAGES FOUND", len(languages)),
    ]
    card_w = 163
    for i, (label, value) in enumerate(cards):
        x = 42 + i * 172
        parts.extend([
            f'<rect x="{x}" y="148" width="{card_w}" height="84" rx="13" fill="#10283A" stroke="#29465D"/>',
            f'<text x="{x+12}" y="178" fill="#8FA8BC" font-family="Segoe UI,Arial,sans-serif" font-size="9" letter-spacing=".5">{esc(label)}</text>',
            f'<text x="{x+12}" y="214" fill="#F1F7FB" font-family="Segoe UI,Arial,sans-serif" font-size="27" font-weight="700">{value:,}</text>',
        ])
    # Repository count chart.
    parts.extend([
        '<text x="42" y="282" fill="#F1F7FB" font-family="Segoe UI,Arial,sans-serif" font-size="19" font-weight="700">LANGUAGES ACROSS REPOSITORIES</text>',
        '<text x="42" y="304" fill="#8FA8BC" font-family="Segoe UI,Arial,sans-serif" font-size="11">How many of your repositories contain each language</text>',
        '<text x="1075" y="304" fill="#8FA8BC" text-anchor="end" font-family="Segoe UI,Arial,sans-serif" font-size="10" letter-spacing="1">REPOSITORY COUNT</text>',
    ])
    if not top:
        parts.append('<text x="42" y="350" fill="#F1F7FB" font-family="Segoe UI,Arial,sans-serif" font-size="15">No language metadata was returned by GitHub.</text>')
    for i, lang in enumerate(top):
        y = 333 + i * 43
        count = language_repos[lang]
        color = COLORS.get(lang, "#43C6D9")
        bar_w = 650 * count / max_count
        parts.extend([
            f'<text x="42" y="{y+14}" fill="#EAF2F8" font-family="Segoe UI,Arial,sans-serif" font-size="13">{esc(lang)}</text>',
            f'<rect x="220" y="{y}" width="650" height="12" rx="6" fill="#1B3448"/>',
            f'<rect x="220" y="{y}" width="{bar_w:.1f}" height="12" rx="6" fill="{color}"/>',
            f'<text x="905" y="{y+12}" fill="#F1F7FB" font-family="Segoe UI,Arial,sans-serif" font-size="13" font-weight="700">{count}</text>',
            f'<text x="1075" y="{y+12}" fill="#8FA8BC" text-anchor="end" font-family="Segoe UI,Arial,sans-serif" font-size="11">repos</text>',
        ])
    # Composition section.
    comp_y = 355 + len(top) * 43
    parts.extend([
        f'<path d="M42 {comp_y}H1078" stroke="#29465D"/>',
        f'<text x="42" y="{comp_y+38}" fill="#F1F7FB" font-family="Segoe UI,Arial,sans-serif" font-size="19" font-weight="700">CODE COMPOSITION</text>',
        f'<text x="42" y="{comp_y+60}" fill="#8FA8BC" font-family="Segoe UI,Arial,sans-serif" font-size="11">Share of detected source bytes · not a skill rating</text>',
    ])
    bar_x, bar_y, bar_width, bar_h = 42, comp_y + 83, 1036, 22
    parts.append(f'<rect x="{bar_x}" y="{bar_y}" width="{bar_width}" height="{bar_h}" rx="11" fill="#1B3448"/>')
    cursor = bar_x
    for lang in languages:
        share = language_bytes[lang] / total_bytes if total_bytes else 0
        seg = bar_width * share
        if seg < 1:
            continue
        parts.append(f'<rect x="{cursor:.2f}" y="{bar_y}" width="{seg:.2f}" height="{bar_h}" fill="{COLORS.get(lang, "#43C6D9")}"/>')
        cursor += seg
    # Compact legend in two columns.
    legend_y = bar_y + 54
    for i, lang in enumerate(languages[:12]):
        col = i % 2
        row = i // 2
        x = 42 + col * 520
        y = legend_y + row * 25
        pct = (language_bytes[lang] / total_bytes * 100) if total_bytes else 0
        parts.extend([
            f'<rect x="{x}" y="{y-10}" width="9" height="9" rx="2" fill="{COLORS.get(lang, "#43C6D9")}"/>',
            f'<text x="{x+18}" y="{y}" fill="#DCE8F1" font-family="Segoe UI,Arial,sans-serif" font-size="12">{esc(lang)}</text>',
            f'<text x="{x+480}" y="{y}" fill="#8FA8BC" text-anchor="end" font-family="Segoe UI,Arial,sans-serif" font-size="12">{pct:.1f}%</text>',
        ])
    legend_rows = (min(len(languages), 12) + 1) // 2
    foot_y = legend_y + legend_rows * 25 + 35
    height = max(height, foot_y + 35)
    parts[0] = f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">' 
    parts.extend([
        f'<text x="42" y="{foot_y}" fill="#71899D" font-family="Segoe UI,Arial,sans-serif" font-size="10">Updated {time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime())} · Forks excluded · Archived repositories included · Multi-language repos counted in each language</text>',
        '</svg>',
    ])
    return "\n".join(parts)

def main():
    if not TOKEN:
        raise SystemExit(
            "METRICS_TOKEN is not configured. Add a GitHub Actions secret named "
            "METRICS_TOKEN containing a classic PAT with public_repo access."
        )
    repos = get_repositories()
    private_count = sum(1 for repo in repos if repo.get("private", False))
    public_count = len(repos) - private_count
    print(
        f"Found {len(repos)} owned repositories: "
        f"{public_count} public, {private_count} private."
    )
    language_repos = {}
    language_bytes = {}
    stars = sum(int(r.get("stargazers_count", 0)) for r in repos)
    forks = sum(int(r.get("forks_count", 0)) for r in repos)

    failures = []
    with ThreadPoolExecutor(max_workers=5) as pool:
        futures = {pool.submit(get_languages, repo): repo for repo in repos}
        for future in as_completed(futures):
            repo = futures[future]
            try:
                langs = future.result()
            except Exception as exc:
                # Do not expose private repository names or API URLs in logs:
                # this workflow runs in a public profile repository.
                failures.append(type(exc).__name__)
                continue
            for lang, amount in langs.items():
                language_repos[lang] = language_repos.get(lang, 0) + 1
                language_bytes[lang] = language_bytes.get(lang, 0) + int(amount)

    if failures:
        raise RuntimeError(
            f"Could not retrieve language data for {len(failures)} repositories. "
            "Dashboard was not updated to avoid publishing incomplete statistics. "
            "Private repository names and API URLs are intentionally omitted from logs. "
            "Check that the token has Metadata: read access to every selected repository."
        )

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(build_svg(repos, language_repos, language_bytes, stars, forks), encoding="utf-8")
    print(f"Generated {OUT}: {len(repos)} owned non-fork repositories (public + private), {len(language_repos)} languages")
    print("Repository counts overlap when a repository contains multiple languages.")

if __name__ == "__main__":
    main()
