"""Unit tests cho PHẦN S — Theme theo mùa (S1–S3, cờ seasonal_theme)."""

import datetime
import os
import tempfile
import unittest

from vidlib.plan import season


class TestPartSSeasonalTheme(unittest.TestCase):
    def test_s1_ten_secular_seasons_and_dynamic_dates(self):
        data = season.load_seasons()
        seasons = data.get("seasons") or []
        self.assertEqual(len(seasons), 10)
        self.assertEqual(data.get("channel_primary_accent"), "#F2A33A")

        # Lunar New Year 2026 (Feb 17) & Thanksgiving 2026 (4th Thu Nov = Nov 26)
        self.assertEqual(season.resolve_season(datetime.date(2026, 2, 17))["id"], "lunar_new_year")
        self.assertEqual(season.resolve_season(datetime.date(2026, 11, 26))["id"], "thanksgiving")
        self.assertEqual(season.resolve_season("25/10 19:00")["id"], "halloween")
        self.assertEqual(season.resolve_season("2026-12-20")["id"], "winter_holidays")
        self.assertEqual(season.resolve_season("2026-01-01")["id"], "new_year")
        # Override "none" tắt theme
        self.assertIsNone(season.resolve_season("2026-10-31", sb={"season": "none"}))

    def test_s2_apply_protects_hook_and_qa_checks(self):
        sb = {
            "seasonal_theme": True,
            "topic": "Why microwave ovens leave cold spots",
            "shots": [
                {"id": "C01", "vo": "Why is the middle cold?", "code": {"engine": "three", "params": {}}},
                {"id": "C02", "vo": "Standing waves skip spots.", "code": {"engine": "three", "params": {}}},
            ],
        }
        season.apply_season_to_storyboard(sb, target_date="2026-10-28")
        self.assertEqual(sb["season_resolved"], "halloween")
        # Chủ đề không liên quan Halloween → hook C01 được bảo vệ (không thêm season_theme)
        self.assertNotIn("season_theme", sb["shots"][0]["code"]["params"])
        self.assertIn("season_theme", sb["shots"][1]["code"]["params"])
        self.assertEqual(sb["outro"]["season_badge"], "SPOOKY SCIENCE")

        s_obj = season.get_season("halloween")
        self.assertTrue(season.check_season_contrast(s_obj).ok)
        self.assertTrue(season.check_season_clutter(sb).ok)
        sb["shots"][1]["code"]["params"]["season_theme"]["decor_area_share"] = 0.45
        self.assertFalse(season.check_season_clutter(sb).ok)

    def test_s3_preview_generates_sheet_and_kit(self):
        with tempfile.TemporaryDirectory() as tmp:
            res = season.render_season_preview(
                "halloween",
                qa_dir=os.path.join(tmp, "qa"),
                kit_dir=os.path.join(tmp, "kit"),
            )
            for k in ("preview", "banner", "avatar"):
                self.assertTrue(os.path.isfile(res[k]), k)


if __name__ == "__main__":
    unittest.main()
