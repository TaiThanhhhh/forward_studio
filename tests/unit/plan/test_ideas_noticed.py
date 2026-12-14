"""Unit tests for PHẦN C1: noticed_detail (+1.0) and date_peg within 21 days (+0.5) scoring."""

import datetime
import unittest

from vidlib.plan import ideas


class TestIdeasNoticed(unittest.TestCase):
    def test_noticed_detail_and_date_peg_bonuses(self):
        ref = datetime.date(2026, 12, 15)
        base = {"title": "Why pencils have six sides", "score": 7.0}
        with_detail = {
            **base,
            "noticed_detail": "Wooden pencils have six flat faces instead of a smooth round barrel.",
            "date_peg": "",
        }
        with_near_peg = {
            **with_detail,
            "date_peg": "2027-01-01 New Year",
        }
        with_far_peg = {
            **with_detail,
            "date_peg": "2027-03-15 Far Event",
        }
        with_past_peg = {
            **with_detail,
            "date_peg": "2026-12-01 Past Event",
        }

        s_base = ideas.pick_score(base, hist=(), today=ref)
        s_det = ideas.pick_score(with_detail, hist=(), today=ref)
        s_near = ideas.pick_score(with_near_peg, hist=(), today=ref)
        s_far = ideas.pick_score(with_far_peg, hist=(), today=ref)
        s_past = ideas.pick_score(with_past_peg, hist=(), today=ref)

        self.assertAlmostEqual(s_det - s_base, 1.0)
        self.assertAlmostEqual(s_near - s_det, 0.5)
        self.assertAlmostEqual(s_far - s_det, 0.0)
        self.assertAlmostEqual(s_past - s_det, 0.0)

    def test_ideas_brief_mentions_noticed_detail_and_date_peg(self):
        txt = ideas.brief("everyday objects")
        self.assertIn("noticed_detail", txt)
        self.assertIn("date_peg", txt)


if __name__ == "__main__":
    unittest.main()
