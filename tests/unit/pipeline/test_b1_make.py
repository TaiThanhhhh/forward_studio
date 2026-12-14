"""Unit tests for PHẦN B1: single-command `studio.py make` with --review and --resume."""

import os
import shutil
import unittest

from vidlib.common import ROOT
from vidlib.pipeline import make as make_mod


class TestB1Make(unittest.TestCase):
    def setUp(self):
        self.slug = "_test_b1_make_tmp"
        self.proj = os.path.join(ROOT, "projects", self.slug)
        self.sheet = os.path.join(ROOT, "qa", "manifest", f"{self.slug}.jpg")
        shutil.rmtree(self.proj, ignore_errors=True)
        if os.path.exists(self.sheet):
            os.remove(self.sheet)

    def tearDown(self):
        shutil.rmtree(self.proj, ignore_errors=True)
        if os.path.exists(self.sheet):
            os.remove(self.sheet)

    def test_make_review_pause_and_resume(self):
        logs = []
        res1 = make_mod.run_make(
            prompt="why do runners get side stitches",
            slug=self.slug,
            review=True,
            fast_sheet=True,
            log=logs.append,
        )
        self.assertTrue(res1["paused_for_review"])
        self.assertTrue(os.path.exists(os.path.join(self.proj, "manifest.json")))
        self.assertTrue(os.path.exists(res1["sheet"]))
        self.assertTrue(any("nhân vật" in ln and "giấy cắt dự phòng" in ln for ln in logs))

        res2 = make_mod.run_make(
            resume=self.slug,
            fast_sheet=True,
            log=logs.append,
        )
        self.assertFalse(res2["paused_for_review"])
        self.assertTrue(os.path.exists(res2["storyboard"]))
        self.assertTrue(len(res2["table"]) >= 3)


if __name__ == "__main__":
    unittest.main()
