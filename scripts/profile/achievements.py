"""Achievements badges, the playground way.

The old profile repo (raihan-rifat007) never used a third-party service
for its numbers: a build script fetched real data with a token, rendered
local SVG assets (dark + light) and committed them via Actions. This
module does the same for GitHub achievements.

Source: the public achievements tab (https://github.com/<user>?tab=achievements)
— no token needed, the page is public. Each earned achievement is parsed
(name + tier from the badge image filename), then rendered as a local
SVG card (dark + light pair, like the old assets/stats-*.svg).

Why not lowlighter/metrics? Its achievements plugin is broken upstream:
its query asks for the deprecated classic Projects API and renders an
"Unexpected error" box. No token fixes that — the query itself is the
problem. The metrics step stays in the workflow in case upstream fixes
it; this module replaces the embed.

Tiers come from the badge filename: <slug>-default-...png (base),
<bronze|silver|gold> for higher tiers. A higher tier on GitHub changes
the filename, so the daily run picks the level-up automatically.
Levels only rise through real activity — e.g. Pull Shark's next tier
needs 16 merged pull requests.
"""

import re
import urllib.request
from xml.sax.saxutils import escape as xml_escape

from .config import USERNAME

TAB_URL = "https://github.com/{user}?tab=achievements"
USER_AGENT = "raihan-rifat07-profile-updater"

ACHIEVEMENTS_START = "<!-- ACHIEVEMENTS:START -->"
ACHIEVEMENTS_END = "<!-- ACHIEVEMENTS:END -->"

# slug -> (rule one-liner, next-tier note or None)
RULES = {
    "quickdraw": ("Issue/PR closed within 5 minutes", None),
    "pull-shark": ("2 pull requests merged", "Next tier: 16 merged PRs"),
    "yolo": ("Merged a PR without review", None),
    "starstruck": ("16 stars on one repository", None),
    "galaxy-brain": ("Accepted answer in a discussion", None),
    "pair-extraordinaire": ("Co-authored a merged PR", None),
}

IMG_RE = re.compile(r'<img[^>]*src="([^"]+)"[^>]*alt="Achievement: ([^"]+)"[^>]*>')
TIER_RE = re.compile(r"-((?:default|bronze|silver|gold))-[0-9a-f]+\.png(?:[?#]|$)")

DARK = {"bg": "#0d1117", "border": "#21262d", "chip": "#161b22",
        "text": "#e6edf3", "muted": "#8b949e", "accent": "#58a6ff"}
LIGHT = {"bg": "#ffffff", "border": "#d0d7de", "chip": "#f6f8fa",
         "text": "#1f2328", "muted": "#656d76", "accent": "#0969da"}

SVG_W = 960


def parse_achievements(html):
    """Parse earned achievements from the achievements tab HTML.

    Returns [{name, slug, tier, img}] in tab order, deduped. Prefers the
    main card images (width=90) over sidebar duplicates.
    """
    found = []
    for m in IMG_RE.finditer(html):
        tag = m.group(0)
        img, name = m.group(1), m.group(2)
        tier_m = TIER_RE.search(img)
        tier = tier_m.group(1) if tier_m else "default"
        found.append({
            "name": name,
            "slug": name.lower().replace(" ", "-"),
            "tier": tier,
            "img": img,
            "card": 'width="90"' in tag,
        })
    cards = [a for a in found if a["card"]] or found
    seen, out = set(), []
    for a in cards:
        if a["slug"] in seen:
            continue
        seen.add(a["slug"])
        out.append({k: a[k] for k in ("name", "slug", "tier", "img")})
    return out


def fetch_achievements(username=USERNAME):
    """Fetch the public achievements tab and parse it. Raises on failure."""
    req = urllib.request.Request(
        TAB_URL.format(user=username),
        headers={"User-Agent": USER_AGENT},
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        html = resp.read().decode("utf-8", errors="ignore")
    achievements = parse_achievements(html)
    if not achievements:
        raise ValueError("no achievements parsed from tab HTML")
    return achievements


def build_achievements_svg(achievements, today, dark=True):
    """Render the achievements card as an SVG string."""
    p = DARK if dark else LIGHT
    n = len(achievements)
    gap = 16
    chip_w = (SVG_W - 28 * 2 - gap * (n - 1)) // n
    chip_h = 88
    height = 54 + chip_h + 18
    parts = []
    parts.append(
        f'<svg width="{SVG_W}" height="{height}" viewBox="0 0 {SVG_W} {height}" fill="none" '
        'xmlns="http://www.w3.org/2000/svg" font-family="Segoe UI, Helvetica, Arial, sans-serif">'
    )
    parts.append(
        f'<rect x="0.5" y="0.5" width="{SVG_W - 1}.5" height="{height - 1}.5" rx="6" fill="{p["bg"]}" stroke="{p["border"]}"/>'
    )
    parts.append(
        f'<text x="28" y="38" font-size="15" font-weight="600" fill="{p["text"]}">ACHIEVEMENTS</text>'
    )
    parts.append(
        f'<text x="{SVG_W - 28}" y="38" font-size="12" fill="{p["muted"]}" text-anchor="end">SYNCED {today.isoformat()} UTC  ·  @{USERNAME}</text>'
    )
    for i, a in enumerate(achievements):
        x = 28 + i * (chip_w + gap)
        y = 54
        rule, nxt = RULES.get(a["slug"], ("", None))
        parts.append(
            f'<rect x="{x}" y="{y}" width="{chip_w}" height="{chip_h}" rx="6" fill="{p["chip"]}" stroke="{p["border"]}"/>'
        )
        cx, cy = x + 30, y + chip_h // 2
        parts.append(f'<circle cx="{cx}" cy="{cy}" r="22" fill="{p["accent"]}"/>')
        parts.append(
            f'<text x="{cx}" y="{cy + 6}" font-size="16" font-weight="700" fill="#ffffff" text-anchor="middle">{xml_escape(a["name"][0].upper())}</text>'
        )
        tx = x + 62
        parts.append(
            f'<text x="{tx}" y="{y + 34}" font-size="14" font-weight="600" fill="{p["text"]}">{xml_escape(a["name"])}</text>'
        )
        if a["tier"] != "default":
            parts.append(
                f'<text x="{x + chip_w - 12}" y="{y + 34}" font-size="11" font-weight="700" fill="{p["accent"]}" text-anchor="end">{a["tier"].upper()}</text>'
            )
        parts.append(
            f'<text x="{tx}" y="{y + 56}" font-size="11.5" fill="{p["muted"]}">{xml_escape(rule)}</text>'
        )
        if nxt:
            parts.append(
                f'<text x="{tx}" y="{y + 74}" font-size="11.5" fill="{p["muted"]}">{xml_escape(nxt)}</text>'
            )
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def build_achievements_body(achievements):
    names = ", ".join(a["name"] for a in achievements)
    return (
        '<p align="center">\n'
        "<picture>\n"
        '  <source media="(prefers-color-scheme: dark)" srcset="assets/achievements-dark.svg">\n'
        f'  <img alt="Achievements — {xml_escape(names)}" src="assets/achievements-light.svg" width="100%">\n'
        "</picture>\n"
        "</p>"
    )
