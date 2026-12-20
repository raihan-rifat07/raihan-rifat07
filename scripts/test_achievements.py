"""Tests for profile.achievements.

Run from the repo root:
    python3 -m unittest discover -s scripts -p "test_*.py" -v
"""

import unittest
from datetime import date

from profile.achievements import build_achievements_svg, parse_achievements

FIXTURE = """
<img src="https://github.githubassets.com/assets/quickdraw-default-39c6aec8ff89.png" width="64" alt="Achievement: Quickdraw">
<img src="https://github.githubassets.com/assets/pull-shark-default-498c279a747d.png" width="64" alt="Achievement: Pull Shark">
<img src="https://github.githubassets.com/assets/yolo-default-be0bbff04951.png" width="64" alt="Achievement: YOLO">
<img src="https://github.githubassets.com/assets/quickdraw-default-39c6aec8ff89.png" width="90" alt="Achievement: Quickdraw">
<img src="https://github.githubassets.com/assets/pull-shark-bronze-aaaa1111bbbb.png" width="90" alt="Achievement: Pull Shark">
<img src="https://github.githubassets.com/assets/yolo-default-be0bbff04951.png" width="90" alt="Achievement: YOLO">
"""


class TestParseAchievements(unittest.TestCase):
    def test_prefers_card_images_and_dedupes(self):
        out = parse_achievements(FIXTURE)
        self.assertEqual(
            [a["name"] for a in out], ["Quickdraw", "Pull Shark", "YOLO"]
        )
        self.assertEqual(
            [a["tier"] for a in out], ["default", "bronze", "default"]
        )

    def test_empty_html(self):
        self.assertEqual(parse_achievements("<html></html>"), [])


class TestBuildSvg(unittest.TestCase):
    def test_contains_names_rules_and_tier(self):
        ach = parse_achievements(FIXTURE)
        svg = build_achievements_svg(ach, date(2026, 12, 20), dark=True)
        self.assertIn("Quickdraw", svg)
        self.assertIn("Pull Shark", svg)
        self.assertIn("Next tier: 16 merged PRs", svg)
        self.assertIn("BRONZE", svg)
        light = build_achievements_svg(ach, date(2026, 12, 20), dark=False)
        self.assertNotEqual(svg, light)


if __name__ == "__main__":
    unittest.main()
