"""Unit tests for PHẦN C7: static_share QA check (4fps, 36x64, subtitle band excluded)."""

import unittest

import numpy as np

from vidlib.qa.checks.static_share import check_static_share, measure_frames


class TestC7StaticShare(unittest.TestCase):
    def test_static_video_with_changing_subtitle_band_still_flagged_yellow(self):
        # 12 khung giống hệt nhau, chỉ đổi dải phụ đề (66–82% chiều cao) → vẫn bị bắt đứng yên 100%!
        frames = []
        for i in range(12):
            img = np.full((192, 108, 3), 30, dtype=np.uint8)
            img[130:152, 10:98, :] = (i * 22) % 255
            frames.append(img)
        chk = check_static_share(frames)
        self.assertEqual(chk.id, "static_share")
        self.assertFalse(chk.ok)
        self.assertEqual(chk.severity, "yellow")
        m = measure_frames(frames, sample_fps=4.0)
        self.assertEqual(m["static_share"], 1.0)
        self.assertGreater(m["dead_air_sec"], 1.5)

    def test_moving_video_passes_green(self):
        frames = []
        for i in range(12):
            img = np.zeros((192, 108, 3), dtype=np.uint8)
            x = (i * 8) % 80
            img[30:90, x:x + 24, :] = 220
            frames.append(img)
        chk = check_static_share(frames)
        self.assertTrue(chk.ok)
        self.assertEqual(chk.severity, "green")


if __name__ == "__main__":
    unittest.main()
