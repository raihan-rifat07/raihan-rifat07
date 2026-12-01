#!/usr/bin/env python3
"""Refresh the auto-updated blocks of Raihan's profile README.

Reads real data from the public GitHub REST API (no secrets needed beyond
the built-in GITHUB_TOKEN in Actions) and rewrites two marker blocks:

  <!-- TELEMETRY:START --> ... <!-- TELEMETRY:END -->
      year progress, account age, public repo count, total stars,
      top languages across public repos (by repo count).

  <!-- ACTIVITY:START --> ... <!-- ACTIVITY:END -->
      the 5 most recently updated public repositories.

Stdlib only. Safe to run locally: `GITHUB_TOKEN=... python3 scripts/update_profile.py`
(or without a token — unauthenticated requests are rate-limited to 60/hr).
"""

import json
import os
import re
import sys
import urllib.request
from datetime import date, datetime, timezone

USERNAME = "raihan-rifat07"
README_PATH = os.path.join(os.path.dirname(__file__), "..", "README.md")

TELEMETRY_START = "<!-- TELEMETRY:START -->"
TELEMETRY_END = "<!-- TELEMETRY:END -->"
ACTIVITY_START = "<!-- ACTIVITY:START -->"
ACTIVITY_END = "<!-- ACTIVITY:END -->"


def gh_get(path):
    """GET a GitHub REST endpoint, return parsed JSON."""
    req = urllib.request.Request(
        "https://api.github.com" + path,
        headers={
            "Accept": "application/vnd.github+json",
            "User-Agent": "raihan-rifat07-profile-updater",
            **(
                {"Authorization": "Bearer " + os.environ["GITHUB_TOKEN"]}
                if os.environ.get("GITHUB_TOKEN")
                else {}
            ),
        },
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.load(resp)


def bar(pct, width=20):
    filled = round(pct / 100 * width)
    return "\u2588" * filled + "\u2591" * (width - filled)


def build_telemetry(user, repos, today):
    created = datetime.fromisoformat(user["created_at"].replace("Z", "+00:00")).date()
    age_days = (today - created).days
    day_of_year = today.timetuple().tm_yday
    days_in_year = 366 if today.year % 4 == 0 and (today.year % 100 != 0 or today.year % 400 == 0) else 365
    year_pct = day_of_year / days_in_year * 100

    total_stars = sum(r["stargazers_count"] for r in repos)
    lang_counts = {}
    for r in repos:
        if r.get("language"):
            lang_counts[r["language"]] = lang_counts.get(r["language"], 0) + 1
    top_langs = sorted(lang_counts.items(), key=lambda kv: (-kv[1], kv[0]))[:5]
    lang_total = sum(lang_counts.values()) or 1

    lines = [
        "```text",
        f"LIVE TELEMETRY  ·  SYNCED {today.isoformat()} UTC  ·  @{USERNAME}",
        "──────────────────────────────────────────────────────────────",
        f"YEAR {today.year}      [{bar(year_pct)}]  {year_pct:4.1f}%   Day {day_of_year} / {days_in_year}",
        f"ON GITHUB     [{bar(min(age_days / 365 * 100, 100))}]  {age_days} days since {created.isoformat()}",
        f"PUBLIC REPOS  [{bar(min(len(repos) / 25 * 100, 100))}]  {len(repos)} repos  ·  {user['followers']} followers  ·  {total_stars} stars",
        "",
        "TOP LANGUAGES (by public repo)",
    ]
    for lang, count in top_langs:
        pct = count / lang_total * 100
        lines.append(f"{lang:<12} [{bar(pct)}]  {pct:4.1f}%   {count} repos")
    lines.append("```")
    return "\n".join(lines)


def build_activity(repos):
    lines = []
    for r in repos[:5]:
        updated = r["updated_at"][:10]
        lang = r.get("language") or "—"
        desc = (r.get("description") or "").strip()
        if len(desc) > 90:
            desc = desc[:87] + "…"
        lines.append(
            f"- [{r['name']}]({r['html_url']}) · `{updated}` · {lang}"
            + (f" — {desc}" if desc else "")
        )
    return "\n".join(lines)


def replace_block(text, start_marker, end_marker, new_body):
    pattern = re.compile(
        re.escape(start_marker) + r".*?" + re.escape(end_marker), re.DOTALL
    )
    replacement = f"{start_marker}\n{new_body}\n{end_marker}"
    new_text, n = pattern.subn(replacement, text, count=1)
    if n == 0:
        raise SystemExit(f"markers not found: {start_marker} ... {end_marker}")
    return new_text


def main():
    today = datetime.now(timezone.utc).date()
    user = gh_get(f"/users/{USERNAME}")
    repos = gh_get(f"/users/{USERNAME}/repos?per_page=100&type=public&sort=updated")

    with open(README_PATH, encoding="utf-8") as f:
        readme = f.read()

    readme = replace_block(
        readme, TELEMETRY_START, TELEMETRY_END, build_telemetry(user, repos, today)
    )
    readme = replace_block(
        readme, ACTIVITY_START, ACTIVITY_END, build_activity(repos)
    )

    with open(README_PATH, "w", encoding="utf-8") as f:
        f.write(readme)

    print(f"README updated: {len(repos)} public repos, "
          f"{sum(r['stargazers_count'] for r in repos)} total stars, "
          f"synced {today.isoformat()}")


if __name__ == "__main__":
    main()
