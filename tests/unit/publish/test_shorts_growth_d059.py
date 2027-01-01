"""D-059: giờ đăng, tỉ lệ ở lại theo quốc gia và lưới lọc thử nhanh."""

import unittest

from scripts.films import precheck
from vidlib.publish import analytics
from vidlib.qa.checks import jitter


class PostingSlots(unittest.TestCase):
    def test_groups_by_vietnam_hour_and_skips_empty(self):
        rows = [
            {"at": "2026-12-23T00:00:05Z", "views": 1000, "engaged": 500},
            {"at": "2026-12-24T00:00:05Z", "views": 200, "engaged": 50},
            {"at": "2026-12-24T13:00:00Z", "views": 50, "engaged": 10},
            {"at": "2026-12-25T13:00:00Z", "views": 0, "engaged": 0},
            {"views": 9},
        ]
        got = analytics.by_slot(rows)
        self.assertEqual(list(got), ["07:00", "20:00"])
        self.assertEqual((got["07:00"]["n"], got["07:00"]["views"]), (2, 600))
        self.assertAlmostEqual(got["20:00"]["stay"], 0.2)

    def test_stay_share(self):
        self.assertAlmostEqual(analytics._stay({"views": 100, "engagedViews": 27}), 0.27)
        self.assertIsNone(analytics._stay({"views": 100}))


class Precheck(unittest.TestCase):
    def test_flat_frames(self):
        self.assertEqual(precheck.flat_frames([30.0, 0.4, 1.9, 12.0]), [1, 2])

    def test_verdict_names_only_bad_shots(self):
        shots = {
            "C01": {"osc": 0.05, "twos": 0.0, "spikes": 0},
            "C04": {"osc": 0.90, "twos": 0.0, "spikes": 0},
            "C06": {"osc": 0.0, "twos": 0.0, "spikes": 1},
        }
        bad = precheck.verdict(shots, {"C06": [71, 72]}, jitter.LIMITS)
        self.assertEqual(list(bad), ["C04", "C06"])
        self.assertTrue(any("71, 72" in w for w in bad["C06"]))


if __name__ == "__main__":
    unittest.main()
