"""Real GitHub achievements badges.

The old profile repo (raihan-rifat007) never used a third-party service
for its numbers: a build script fetched real data, rendered the profile
from it and committed via Actions. This module does the same for GitHub
achievements — but with the REAL badge images, not drawn copies.

Source: the public achievements tab (https://github.com/<user>?tab=achievements)
— no token needed, the page is public. Each earned achievement is parsed
(name + tier + the real badge image URL from the tab HTML) and embedded
in the README as-is. The image URLs carry a content hash that GitHub
rotates, so the daily run re-fetches them — when GitHub upgrades a tier
(default -> bronze/silver/gold) the filename changes and the README
picks the new badge up automatically.

Why not lowlighter/metrics? Its achievements plugin is broken upstream:
its query asks for the deprecated classic Projects API and renders an
"Unexpected error" box. No token fixes that — the query itself is the
problem. The metrics step stays in the workflow in case upstream fixes
it; this module replaces the embed.

Levels only rise through real activity — e.g. Pull Shark's next tier
needs 16 merged pull requests.
"""

import re
import urllib.request

from .config import USERNAME

TAB_URL = "https://github.com/{user}?tab=achievements"
TAB_LINK = "https://github.com/{user}?tab=achievements"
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

TIER_LABEL = {"bronze": "Bronze", "silver": "Silver", "gold": "Gold"}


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


def build_achievements_body(achievements):
    """Render the achievements block with the REAL GitHub badge images.

    One table cell per achievement: the badge image straight from
    GitHub's own assets (as parsed from the tab), the name, the rule,
    and the tier label when it is above the base tier. The whole row
    links to the achievements tab. No drawn copies.
    """
    tab = TAB_LINK.format(user=USERNAME)
    n = len(achievements)
    lines = []
    lines.append('<p align="center">')
    lines.append(f'  <a href="{tab}">')
    for a in achievements:
        lines.append(
            f'    <img src="{a["img"]}" width="90" alt="Achievement: {a["name"]}">'
        )
    lines.append("  </a>")
    lines.append("</p>")
    lines.append("")
    lines.append("|" + "  |" * n)
    lines.append("|" + " :-- |" * n)
    header = " | ".join(f"**{a['name']}**" for a in achievements)
    lines.append(f"| {header} |")
    cells = []
    for a in achievements:
        rule, nxt = RULES.get(a["slug"], ("", None))
        cell = rule
        if a["tier"] in TIER_LABEL:
            cell += f" · {TIER_LABEL[a['tier']]}"
        if nxt:
            cell += f" · {nxt}"
        cells.append(cell)
    lines.append(f"| {' | '.join(cells)} |")
    return "\n".join(lines)
