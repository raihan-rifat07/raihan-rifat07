#!/usr/bin/env python3
"""Refresh the auto-updated blocks of Raihan's profile README.

Reads real data from the public GitHub REST API (no secrets needed beyond
the built-in GITHUB_TOKEN in Actions) and rewrites two marker blocks:

  <!-- TELEMETRY:START --> ... <!-- TELEMETRY:END -->
      an <img> embed of assets/telemetry.svg, regenerated here on every
      run: year progress, account age, public repo count, total stars,
      top languages across public repos (by repo count). The SVG is a
      visual card — no raw numbers or ASCII bars in the README itself.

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
from xml.sax.saxutils import escape as xml_escape

USERNAME = "raihan-rifat07"
README_PATH = os.path.join(os.path.dirname(__file__), "..", "README.md")
SVG_PATH = os.path.join(os.path.dirname(__file__), "..", "assets", "telemetry.svg")

TELEMETRY_START = "<!-- TELEMETRY:START -->"
TELEMETRY_END = "<!-- TELEMETRY:END -->"
ACTIVITY_START = "<!-- ACTIVITY:START -->"
ACTIVITY_END = "<!-- ACTIVITY:END -->"

# SVG card geometry (dark card, GitHub-dark palette to match the profile).
SVG_W = 960
SVG_BG = "#0d1117"
SVG_BORDER = "#21262d"
SVG_TEXT = "#e6edf3"
SVG_MUTED = "#8b949e"
SVG_ACCENT = "#58a6ff"
SVG_TRACK = "#21262d"
BAR_X = 180
BAR_W = 560
VAL_X = 760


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


def telemetry_data(user, repos, today):
    """Collect the numbers the telemetry card shows. Returns (metrics, langs)."""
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

    metrics = [
        ("YEAR %d" % today.year, year_pct,
         "%.1f%%  ·  Day %d / %d" % (year_pct, day_of_year, days_in_year)),
        ("ON GITHUB", min(age_days / 365 * 100, 100),
         "%d days since %s" % (age_days, created.isoformat())),
        ("PUBLIC REPOS", min(len(repos) / 25 * 100, 100),
         "%d repos  ·  %d followers  ·  %d stars"
         % (len(repos), user["followers"], total_stars)),
    ]
    langs = [
        (lang, count / lang_total * 100, "%.1f%%  ·  %d repos" % (count / lang_total * 100, count))
        for lang, count in top_langs
    ]
    return metrics, langs


def build_telemetry_svg(user, repos, today):
    """Render the telemetry card as an SVG string."""
    metrics, langs = telemetry_data(user, repos, today)

    # Vertical layout: header, 3 metric rows, languages label, N lang rows.
    y = 24
    parts = []
    parts.append(
        '<svg width="%d" height="{H}" viewBox="0 0 %d {H}" fill="none" '
        'xmlns="http://www.w3.org/2000/svg" font-family="Segoe UI, Helvetica, Arial, sans-serif">'
        % (SVG_W, SVG_W)
    )
    parts.append(
        '<rect x="0.5" y="0.5" width="%d.5" height="{HM1}.5" rx="6" fill="%s" stroke="%s"/>'
        % (SVG_W - 1, SVG_BG, SVG_BORDER)
    )
    y += 14
    parts.append(
        '<text x="28" y="%d" font-size="15" font-weight="600" fill="%s">LIVE TELEMETRY</text>'
        % (y, SVG_TEXT)
    )
    parts.append(
        '<text x="%d" y="%d" font-size="12" fill="%s" text-anchor="end">SYNCED %s UTC  ·  @%s</text>'
        % (SVG_W - 28, y, SVG_MUTED, today.isoformat(), USERNAME)
    )
    y += 30
    for label, pct, value in metrics:
        parts.append(
            '<text x="28" y="%d" font-size="13" fill="%s">%s</text>'
            % (y + 4, SVG_MUTED, xml_escape(label))
        )
        parts.append(
            '<rect x="%d" y="%d" width="%d" height="10" rx="5" fill="%s"/>'
            % (BAR_X, y - 6, BAR_W, SVG_TRACK)
        )
        parts.append(
            '<rect x="%d" y="%d" width="%.1f" height="10" rx="5" fill="%s"/>'
            % (BAR_X, y - 6, BAR_W * pct / 100, SVG_ACCENT)
        )
        parts.append(
            '<text x="%d" y="%d" font-size="13" fill="%s">%s</text>'
            % (VAL_X, y + 4, SVG_TEXT, xml_escape(value))
        )
        y += 38
    y += 6
    parts.append(
        '<text x="28" y="%d" font-size="12" font-weight="600" letter-spacing="1" fill="%s">'
        "TOP LANGUAGES — BY PUBLIC REPO</text>" % (y, SVG_MUTED)
    )
    y += 26
    for label, pct, value in langs:
        parts.append(
            '<text x="28" y="%d" font-size="13" fill="%s">%s</text>'
            % (y + 4, SVG_TEXT, xml_escape(label))
        )
        parts.append(
            '<rect x="%d" y="%d" width="%d" height="10" rx="5" fill="%s"/>'
            % (BAR_X, y - 6, BAR_W, SVG_TRACK)
        )
        parts.append(
            '<rect x="%d" y="%d" width="%.1f" height="10" rx="5" fill="%s"/>'
            % (BAR_X, y - 6, BAR_W * pct / 100, SVG_ACCENT)
        )
        parts.append(
            '<text x="%d" y="%d" font-size="13" fill="%s">%s</text>'
            % (VAL_X, y + 4, SVG_MUTED, xml_escape(value))
        )
        y += 32
    height = y + 18
    svg = "\n".join(parts) + "\n</svg>\n"
    svg = svg.replace("{HM1}", str(height - 1))
    return svg.replace("{H}", str(height))


def build_telemetry_body():
    """The README block body: an image embed of the generated SVG."""
    return (
        '<p align="center">\n'
        '  <img src="assets/telemetry.svg" alt="Live telemetry — year progress, time on GitHub, '
        "public repos and top languages\" width=\"100%\">\n"
        "</p>"
    )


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

    with open(README_PATH, "w", encoding="utf-8") as f:
        f.write(readme)

    print(f"README updated: {len(repos)} public repos, "
          f"{sum(r['stargazers_count'] for r in repos)} total stars, "
          f"synced {today.isoformat()}")
    print(f"telemetry SVG written: {SVG_PATH}")


if __name__ == "__main__":
    main()
