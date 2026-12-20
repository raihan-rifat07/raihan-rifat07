#!/usr/bin/env python3
"""Refresh the auto-updated blocks of Raihan's profile README.

Reads real data from the public GitHub REST API (no secrets needed beyond
the built-in GITHUB_TOKEN in Actions) and rewrites four marker blocks:

  <!-- TELEMETRY:START --> ... <!-- TELEMETRY:END -->
      an <img> embed of assets/telemetry.svg, regenerated here on every
      run: year progress, account age, public repo count, total stars,
      top languages across public repos (by repo count).

  <!-- ACTIVITY:START --> ... <!-- ACTIVITY:END -->
      the 5 most recently updated public repositories.

  <!-- PROJECTS:START --> ... <!-- PROJECTS:END -->
      the whole 'All projects' section: live repo count, Spotlight,
      the curated category tables (blurbs from scripts/profile/config.py,
      language/stars/live status from the API) and the auto 'More
      projects' table for every other public repo. Homepages are
      live-checked (HEAD, GET fallback) — a Live link only shows when
      the demo actually answers.

  <!-- TOTAL-STARS:START --> ... <!-- TOTAL-STARS:END -->
      a shields badge with the total star count across public repos.

  <!-- ACHIEVEMENTS:START --> ... <!-- ACHIEVEMENTS:END -->
      a <picture> embed of assets/achievements-dark.svg /
      assets/achievements-light.svg, rendered here from the public
      achievements tab (the playground way: real data -> local SVG).
      Fail-soft: if the tab cannot be fetched or parsed, the old SVGs
      and the old block stay untouched.

Stdlib only. Safe to run locally: `GITHUB_TOKEN=... python3 scripts/update_profile.py`
(or without a token — unauthenticated requests are rate-limited to 60/hr).
"""

import os
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone

from profile.achievements import (
    ACHIEVEMENTS_END,
    ACHIEVEMENTS_START,
    build_achievements_body,
    build_achievements_svg,
    fetch_achievements,
)
from profile.activity import build_activity
from profile.badges import build_total_stars_badge
from profile.config import LIVE_WORKERS, USERNAME
from profile.github import check_live, fetch_repos, fetch_user
from profile.projects import build_projects
from profile.render import replace_block
from profile.telemetry import build_telemetry_body, build_telemetry_svg

README_PATH = os.path.join(os.path.dirname(__file__), "..", "README.md")
SVG_PATH = os.path.join(os.path.dirname(__file__), "..", "assets", "telemetry.svg")
ACH_SVG_DARK = os.path.join(
    os.path.dirname(__file__), "..", "assets", "achievements-dark.svg"
)
ACH_SVG_LIGHT = os.path.join(
    os.path.dirname(__file__), "..", "assets", "achievements-light.svg"
)

TELEMETRY_START = "<!-- TELEMETRY:START -->"
TELEMETRY_END = "<!-- TELEMETRY:END -->"
ACTIVITY_START = "<!-- ACTIVITY:START -->"
ACTIVITY_END = "<!-- ACTIVITY:END -->"
PROJECTS_START = "<!-- PROJECTS:START -->"
PROJECTS_END = "<!-- PROJECTS:END -->"
TOTAL_STARS_START = "<!-- TOTAL-STARS:START -->"
TOTAL_STARS_END = "<!-- TOTAL-STARS:END -->"


def main():
    today = datetime.now(timezone.utc).date()
    user = fetch_user(USERNAME)
    repos = fetch_repos(USERNAME)

    homepages = {r["name"]: (r.get("homepage") or "").strip() for r in repos}
    with ThreadPoolExecutor(max_workers=LIVE_WORKERS) as pool:
        live = dict(zip(homepages, pool.map(
            lambda u: check_live(u) if u else False, homepages.values()
        )))
    for r in repos:
        r["_live"] = live.get(r["name"], False)

    total_stars = sum(r["stargazers_count"] for r in repos)

    svg = build_telemetry_svg(user, repos, today)
    with open(SVG_PATH, "w", encoding="utf-8") as f:
        f.write(svg)

    with open(README_PATH, encoding="utf-8") as f:
        readme = f.read()

    readme = replace_block(
        readme, TELEMETRY_START, TELEMETRY_END, build_telemetry_body()
    )
    readme = replace_block(
        readme, ACTIVITY_START, ACTIVITY_END, build_activity(repos)
    )
    readme = replace_block(
        readme, PROJECTS_START, PROJECTS_END, build_projects(repos)
    )
    readme = replace_block(
        readme, TOTAL_STARS_START, TOTAL_STARS_END,
        build_total_stars_badge(total_stars),
    )

    try:
        achievements = fetch_achievements(USERNAME)
    except Exception as exc:  # tab fetch/parse failed — keep old block
        print(f"achievements skipped: {exc}")
        achievements = []
    if achievements:
        for dark, path in ((True, ACH_SVG_DARK), (False, ACH_SVG_LIGHT)):
            with open(path, "w", encoding="utf-8") as f:
                f.write(build_achievements_svg(achievements, today, dark=dark))
        readme = replace_block(
            readme, ACHIEVEMENTS_START, ACHIEVEMENTS_END,
            build_achievements_body(achievements),
        )

    with open(README_PATH, "w", encoding="utf-8") as f:
        f.write(readme)

    print(f"README updated: {len(repos)} public repos, "
          f"{total_stars} total stars, "
          f"{sum(live.values())} live demos, "
          f"{len(achievements)} achievements, "
          f"synced {today.isoformat()}")
    print(f"telemetry SVG written: {SVG_PATH}")


if __name__ == "__main__":
    main()
