"""Unit tests for VIỆC 4 — card_share QA check."""
import unittest

from vidlib.qa import runner
from vidlib.qa.checks.visual_craft import check_card_share


class TestCardShare(unittest.TestCase):
    def test_zero_cards_is_green(self):
        sb = {
            "shots": [
                {"id": "C01", "target_sec": 4.0, "code": {"engine": "three", "scene": "stage"}},
                {"id": "C02", "target_sec": 5.0, "code": {"engine": "three", "scene": "stage"}},
            ]
        }
        chk = check_card_share(sb)
        self.assertEqual(chk.id, "card_share")
        self.assertEqual(chk.severity, "green")
        self.assertTrue(chk.ok)

    def test_multiple_card_beats_or_over_15pct_is_yellow(self):
        sb = {
            "shots": [
                {"id": "C01", "target_sec": 4.0, "code": {"engine": "three", "scene": "stage"}},
                {"id": "C02", "target_sec": 4.0, "code": {"engine": "html", "scene": "hero_stat"}},
                {"id": "C03", "target_sec": 4.0, "code": {"engine": "html", "scene": "dossier"}},
                {"id": "C04", "target_sec": 8.0, "code": {"engine": "three", "scene": "stage"}},
            ]
        }
        chk = check_card_share(sb)
        self.assertEqual(chk.severity, "yellow")
        self.assertIsNone(chk.ok)
        self.assertIn("2 thẻ", chk.value)

    def test_single_short_card_under_15pct_is_green(self):
        sb = {
            "shots": [
                {"id": "C01", "target_sec": 10.0, "code": {"engine": "three", "scene": "stage"}},
                {"id": "C02", "target_sec": 2.5, "code": {"engine": "html", "scene": "fact"}},
                {"id": "C03", "target_sec": 12.5, "code": {"engine": "three", "scene": "stage"}},
            ]
        }
        chk = check_card_share(sb)
        self.assertEqual(chk.severity, "green")
        self.assertTrue(chk.ok)

    def test_runner_resolves_card_share_id(self):
        self.assertEqual(runner.resolve_id("hạn mức thẻ chữ (card_share)"), "card_share")


if __name__ == "__main__":
    unittest.main()
