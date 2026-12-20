"""Tests for profile.achievements.

Run from the repo root:
    python3 -m unittest discover -s scripts -p "test_*.py" -v
"""

import unittest

from profile.achievements import build_achievements_body, parse_achievements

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


class TestBuildBody(unittest.TestCase):
    def test_uses_real_badge_images_and_tier(self):
        ach = parse_achievements(FIXTURE)
        body = build_achievements_body(ach)
        # the real GitHub badge images, not drawn copies
        self.assertIn("pull-shark-bronze-aaaa1111bbbb.png", body)
        self.assertIn("quickdraw-default-39c6aec8ff89.png", body)
        self.assertIn("**Pull Shark**", body)
        self.assertIn("Bronze", body)
        self.assertIn("Next tier: 16 merged PRs", body)
        self.assertIn("?tab=achievements", body)


if __name__ == "__main__":
    unittest.main()
