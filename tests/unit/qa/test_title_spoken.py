"""Unit tests for PHẦN C2: title_spoken QA check."""

import unittest

from vidlib.qa.checks.title_spoken import check_title_spoken


class TestTitleSpoken(unittest.TestCase):
    def test_pass_when_overlap_and_timing_met(self):
        csb = {
            "publish": {"titles": ["Why Do Runners Get Side Stitches? #Shorts #Science"]},
            "shots": [{"id": "C01", "vo": "Why do runners get sharp side stitches?", "target_sec": 2.2}],
        }
        vo = {
            "lines": [{
                "text": "Why do runners get sharp side stitches?",
                "words": [
                    {"w": "Why", "start": 0.0, "end": 0.25},
                    {"w": "stitches?", "start": 1.8, "end": 2.15},
                ],
            }],
        }
        chk = check_title_spoken(csb, vo=vo)
        self.assertTrue(chk.ok)
        self.assertEqual(chk.id, "title_spoken")
        self.assertEqual(chk.severity, "green")

    def test_yellow_when_greeting_or_low_overlap(self):
        csb = {
            "publish": {"titles": ["Why Pencils Have Six Sides #Shorts"]},
            "shots": [{"id": "C01", "vo": "Hey guys welcome back to another cool episode!", "target_sec": 2.0}],
        }
        chk = check_title_spoken(csb)
        self.assertFalse(chk.ok)
        self.assertEqual(chk.severity, "yellow")

    def test_yellow_when_too_slow_over_2_5s(self):
        csb = {
            "publish": {"titles": ["Why Do Runners Get Side Stitches?"]},
            "shots": [{"id": "C01", "vo": "Why do runners get side stitches?", "target_sec": 3.4}],
        }
        vo = {
            "lines": [{
                "text": "Why do runners get side stitches?",
                "words": [{"w": "stitches?", "start": 2.8, "end": 3.2}],
            }],
        }
        chk = check_title_spoken(csb, vo=vo)
        self.assertFalse(chk.ok)
        self.assertEqual(chk.severity, "yellow")
        self.assertIn("2.5s", chk.value)


if __name__ == "__main__":
    unittest.main()
