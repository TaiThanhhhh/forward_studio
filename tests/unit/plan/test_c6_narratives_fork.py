"""Unit tests for PHẦN C6: what_if_irony, two_explanations narratives, retention fork, and fork scene."""

import unittest

from engines import html as html_eng
from vidlib import narratives
from vidlib.qa import retention


class TestC6NarrativesFork(unittest.TestCase):
    def test_new_narratives_exist_with_question_arc_map(self):
        ids = narratives.ids()
        self.assertIn("what_if_irony", ids)
        self.assertIn("two_explanations", ids)
        for nid in ("what_if_irony", "two_explanations"):
            d = narratives.get(nid)
            self.assertIn("question_arc_map", d)
            self.assertTrue(d["shape"])

    def test_retention_allows_clean_fork_question_but_still_blocks_engagement_bait(self):
        sb_ok = {
            "language": "en",
            "shots": [
                {"id": "C01", "vo": "Why do wooden pencils have six flat sides?"},
                {"id": "C02", "vo": "Folklore says carpenters hated round pencils rolling away."},
                {"id": "C03", "vo": "One, two, three pencils dropped straight off the bench."},
                {"id": "C04", "vo": "Turns out hexagons let factories cut nine pencils per slat instead of eight."},
                {"id": "C05", "vo": "Which explanation do you believe?"},
            ],
        }
        msg, ok = retention.script_check(sb_ok, duration=30.0)
        self.assertTrue(ok, msg)

        sb_bait = {
            **sb_ok,
            "shots": sb_ok["shots"][:-1] + [{"id": "C05", "vo": "Comment below which one you believe!"}],
        }
        msg2, ok2 = retention.script_check(sb_bait, duration=30.0)
        self.assertFalse(ok2, msg2)

    def test_fork_beat_registered_in_html_engine(self):
        self.assertIn("fork", html_eng.BEATS)
        self.assertIn("fork", html_eng.PARAMS)


if __name__ == "__main__":
    unittest.main()
