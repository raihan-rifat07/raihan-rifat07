"""Total-stars badge (script-updated daily — no dynamic shields endpoint
exists for a user's total stars)."""


def build_total_stars_badge(total_stars):
    return (
        '  <img alt="Total stars" src="https://img.shields.io/badge/'
        f"total_stars-{total_stars}-58a6ff?style=flat-square&logo=github\">"
    )
