"""Mục 5.2, 5.3, 5.5, 5.10, 5.11 — Unit tests cho các kiểm QA chất lượng và linter nguyên lý chuyển động."""
import os
import tempfile
import unittest

import cv2
import numpy as np

from vidlib import linter
from vidlib.qa.checks.loop import check_loop_match


def _write_test_mp4(path, frames):
    h, w = frames[0].shape[:2]
    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    vw = cv2.VideoWriter(path, fourcc, 30.0, (w, h))
    for f in frames:
        vw.write(f)
    vw.release()


class QualityChecksTests(unittest.TestCase):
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

            lp = check_loop_match(mp4, loop_enabled=True, min_ssim=0.6)
            self.assertTrue(lp.ok)

    def test_lint_motion_principles_catches_short_label(self):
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
        self.assertEqual(len(linter.lint_motion_principles(bad_sb)), 1)
        self.assertEqual(linter.lint_motion_principles(good_sb), [])

if __name__ == "__main__":
    unittest.main()
