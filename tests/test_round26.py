"""Vòng 26: báo cáo analytics (view trực tiếp trong khoảng trễ, % view từ hashtag, thí nghiệm hashtag, brief) và
1–2 hashtag ở cuối tiêu đề YouTube (ghép một lần trong qareport.platform_seo)."""
import os
import tempfile
import unittest
from unittest import mock

from tests.test_round24_growth import Analytics as _A24


class AnalyticsRound26(unittest.TestCase):
    def _data(self):
        d = _A24("test_iso_duration")._data()
        d["videos"][0]["sources"].append({"insightTrafficSourceType": "HASHTAGS", "views": 100})
        d["videos"].append({"id": "new", "title": "Animating on Twos", "published": "2026-12-04T00:00:00Z",
                            "privacy": "public", "duration": 32, "stats": {"viewCount": 149, "likeCount": 2}})
        d["videos"].append({"id": "sched", "title": "Not Yet", "published": "2026-12-01T00:00:00Z",
                            "privacy": "private", "duration": 30, "stats": {"viewCount": 0}})
        return d

    def test_live_views_and_hashtag_column(self):
        from vidlib import analytics
        d = self._data()
        an = analytics.analyze(d)
        self.assertEqual([p["id"] for p in an["pending"]], ["new"])         # video riêng tư không vào
        self.assertEqual(an["pending"][0]["views"], 149)
        self.assertAlmostEqual(an["rows"][0]["hashtag_share"], round(100 / 600, 3))
        md = analytics.report_md(d, an)
        self.assertIn("149 ⚡", md)
        self.assertIn("| Hashtag |", md)
        self.assertEqual(len(an["rows"]), 4)                                 # gợi ý chỉ dựa trên video có Analytics

    def test_hashtag_experiment_advice_needs_both_groups(self):
        from vidlib import analytics
        d = self._data()
        an = analytics.analyze(d)
        self.assertFalse(any("Thí nghiệm hashtag" in a for a in an["advice"]))
        for v in d["videos"][:2]:
            v["title"] += " #Physics"
        an = analytics.analyze(d)
        self.assertTrue(any("Thí nghiệm hashtag" in a for a in an["advice"]))

    def test_title_match_ignores_hashtags(self):
        from vidlib import analytics
        self.assertEqual(analytics._norm("Why Toast Falls #Physics #Science"), analytics._norm("Why Toast Falls"))

    def test_brief_block_has_length_and_drop_lesson(self):
        from vidlib import analytics
        from vidlib.common import save_json
        d = self._data()
        an = analytics.analyze(d)
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(analytics, "REPORTS", tmp):
            save_json(os.path.join(tmp, "analytics-2026-12-05.json"), {**d, "rows": an["rows"]})
            b = analytics.brief_block()
        self.assertIn("40 s", b)
        self.assertIn("Viewers leave most around second", b)


if __name__ == "__main__":
    unittest.main()
