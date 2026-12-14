"""Unit tests for VIỆC 1 — frame_fill QA check."""
import unittest

import numpy as np
from PIL import Image

from vidlib.qa import lightcheck, runner


def _make_img(w=270, h=480, bg=(0, 0, 0), box=None, fg=(220, 200, 180)):
    arr = np.zeros((h, w, 3), dtype=np.uint8)
    arr[:, :] = bg
    if box is not None:
        x0, y0, x1, y1 = box
        arr[y0:y1, x0:x1] = fg
    return Image.fromarray(arr, "RGB")


class TestFrameFill(unittest.TestCase):
    def test_small_object_on_black_is_yellow(self):
        # Vật nhỏ ~5% giữa nền đen → khoảng trống ~95% > 60%, vật chính ~5% < 20% → VÀNG
        im = _make_img(box=(105, 160, 165, 240))
        m = lightcheck.measure_frame(im, max_void=0.60, ignore_subtitle_band=True)
        chk = lightcheck.frame_fill_check({
            "void_ratio": m["void_ratio"],
            "max_void": 0.60,
            "hero_area": m["fill_hero_area"],
            "low_hero_share": 1.0,
            "worst_shots": [{"sid": "C01", "void_ratio": m["void_ratio"], "hero_area": m["fill_hero_area"]}],
        })
        self.assertEqual(chk.id, "frame_fill")
        self.assertEqual(chk.severity, "yellow")
        self.assertIsNone(chk.ok)
        self.assertIn("khoảng trống", chk.value)
        self.assertIn("C01", chk.value)

    def test_large_object_on_black_is_green(self):
        # Vật lớn chiếm ~52% giữa nền đen → void ~48% <= 60%, hero ~52% >= 20% → ĐẠT
        im = _make_img(box=(35, 40, 235, 360))
        m = lightcheck.measure_frame(im, max_void=0.60, ignore_subtitle_band=True)
        chk = lightcheck.frame_fill_check({
            "void_ratio": m["void_ratio"],
            "max_void": 0.60,
            "hero_area": m["fill_hero_area"],
            "low_hero_share": 0.0,
        })
        self.assertEqual(chk.severity, "green")
        self.assertTrue(chk.ok)

    def test_bright_full_scene_is_green(self):
        # Cảnh sáng đầy (không nền đen trống) → void 0%, hero cao → ĐẠT
        arr = np.full((480, 270, 3), 140, dtype=np.uint8)
        arr[80:300, 50:220] = (210, 190, 150)
        im = Image.fromarray(arr, "RGB")
        m = lightcheck.measure_frame(im, max_void=0.60, ignore_subtitle_band=True)
        chk = lightcheck.frame_fill_check({
            "void_ratio": m["void_ratio"],
            "max_void": 0.60,
            "hero_area": m["fill_hero_area"],
            "low_hero_share": 0.0,
        })
        self.assertEqual(m["void_ratio"], 0.0)
        self.assertEqual(chk.severity, "green")
        self.assertTrue(chk.ok)

    def test_low_hero_share_over_30_pct_is_yellow(self):
        chk = lightcheck.frame_fill_check({
            "void_ratio": 0.50,
            "max_void": 0.60,
            "hero_area": 0.25,
            "low_hero_share": 0.40,
        })
        self.assertEqual(chk.severity, "yellow")
        self.assertIsNone(chk.ok)

    def test_runner_resolves_frame_fill_id(self):
        self.assertEqual(runner.resolve_id("độ đầy khung (frame_fill)"), "frame_fill")


if __name__ == "__main__":
    unittest.main()
