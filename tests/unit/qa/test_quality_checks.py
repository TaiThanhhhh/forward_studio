"""Mục 5.2, 5.3, 5.5, 5.10, 5.11 — Unit tests cho các kiểm QA chất lượng và linter nguyên lý chuyển động."""
import os
import tempfile
import unittest

import cv2
import numpy as np

from vidlib import analytics, linter
from vidlib.qa.checks.captions import check_caption_cps, check_caption_overlap
from vidlib.qa.checks.hook import check_hook
from vidlib.qa.checks.loop import check_loop_match


def _write_test_mp4(path, frames):
    h, w = frames[0].shape[:2]
    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    vw = cv2.VideoWriter(path, fourcc, 30.0, (w, h))
    for f in frames:
        vw.write(f)
    vw.release()


class QualityChecksTests(unittest.TestCase):
    def test_caption_cps_pass_and_fail(self):
        good = [{"start": 0.0, "end": 1.0, "words": [{"w": "Heart"}, {"w": "rate"}, {"w": "rises"}]}]
        bad = [{"start": 0.0, "end": 0.5, "words": [{"w": "Extremely"}, {"w": "long"}, {"w": "subtitle"}, {"w": "chunk"}]}]
        self.assertTrue(check_caption_cps(good).ok)
        self.assertFalse(check_caption_cps(bad).ok)

    def test_caption_overlap_pass_and_fail(self):
        ok_cb = [{"frame": 10, "box": [200, 1200, 800, 1300]}]
        bad_cb = [{"frame": 10, "box": [200, 1200, 800, 1300]}]
        obj = [{"id": "bulb", "frame": 10, "box": [250, 1180, 750, 1320]}]
        self.assertTrue(check_caption_overlap(ok_cb, []).ok)
        self.assertFalse(check_caption_overlap(bad_cb, obj).ok)

    def test_hook_5_checks_and_loop_match(self):
        with tempfile.TemporaryDirectory() as tmp:
            mp4 = os.path.join(tmp, "hook.mp4")
            frames = []
            for i in range(12):
                img = np.zeros((160, 90, 3), dtype=np.uint8)
                # Vật sáng chiếm > 20% khung và di chuyển từ frame 0 -> 6, rồi quay lại giống frame 0 ở frame cuối
                offset = 0 if i in (0, 11) else (i * 5)
                cv2.rectangle(img, (10, 20 + offset), (80, 100 + offset), (240, 240, 240), -1)
                frames.append(img)
            _write_test_mp4(mp4, frames)

            csb = {"shots": [{"id": "C01", "text_fx": [{"text": "WHY IT STILL BURNS", "at": 0.0, "dur": 2.2}]}]}
            vo = {"lines": [{"words": [{"w": "This", "start": 0.0, "end": 0.3}, {"w": "burns", "start": 0.3, "end": 1.8}]}]}
            cues = [{"t": 0.1, "name": "whoosh"}]
            checks = {c.id: c for c in check_hook(mp4, csb, vo=vo, sfx_cues=cues)}
            self.assertTrue(checks["hook_frame0_luma"].ok)
            self.assertTrue(checks["hook_motion"].ok)
            self.assertTrue(checks["hook_claim_timing"].ok)
            self.assertTrue(checks["hook_text_2s"].ok)
            self.assertTrue(checks["hook_first_sfx"].ok)

            lp = check_loop_match(mp4, loop_enabled=True, min_ssim=0.6)
            self.assertTrue(lp.ok)

    def test_lint_motion_principles_catches_linear_and_short_label(self):
        bad_sb = {
            "shots": [{
                "id": "C01",
                "code": {"params": {"props": [{"id": "box", "keys": [{"u": 0, "ease": "linear"}]}]}},
                "text_fx": [{"text": "Twenty character label here!", "dur": 0.4}],
            }]
        }
        good_sb = {
            "shots": [{
                "id": "C01",
                "code": {"params": {"props": [{"id": "ball", "fall": {"u": 0.2}, "keys": [{"u": 0, "ease": "linear"}]}]}},
                "text_fx": [{"text": "Short", "dur": 1.0}],
            }]
        }
        self.assertGreaterEqual(len(linter.lint_motion_principles(bad_sb)), 2)
        self.assertEqual(linter.lint_motion_principles(good_sb), [])

    def test_merge_manual_stayed(self):
        vids = [{"id": "abc", "slug": "demo", "views": 500}]
        analytics.merge_manual_stayed(vids, {"abc": {"stayed_to_watch": 64.5}})
        self.assertEqual(vids[0]["stayed_to_watch"], 64.5)


if __name__ == "__main__":
    unittest.main()
