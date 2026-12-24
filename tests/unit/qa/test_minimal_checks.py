"""PHẦN M7 — kiểm khung hình look tối giản và việc nới các kiểm cũ theo look."""

import json
import os
import tempfile
import unittest

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from vidlib.qa import lightcheck, motiongate, qagate
from vidlib.qa.checks import minimal


def frame(busy=False, halo=True, hues=("#F2A33A",), subject=True):
    im = Image.new("RGB", (540, 960), "#17191E")
    if halo:
        g = Image.new("L", im.size, 0)
        ImageDraw.Draw(g).ellipse((60, 220, 480, 700), fill=120)
        im = Image.composite(Image.new("RGB", im.size, "#604C38"), im, g.filter(ImageFilter.GaussianBlur(90)))
    d = ImageDraw.Draw(im)
    if busy:
        rng = np.random.default_rng(1)
        for x, y in rng.integers(0, 900, (500, 2)):
            d.rectangle((x % 540, y, x % 540 + 14, y + 14), outline="#8B919C", width=3)
    if subject:
        d.ellipse((210, 330, 330, 640), fill="#E9E4D8")
    for i, h in enumerate(hues):
        d.rectangle((60 + 90 * i, 720, 130 + 90 * i, 780), fill=h)
    return im


def run(**kw):
    return {c.id: c for c in minimal.check_frames({"C01": frame(**kw)})[0]}


class MinimalChecksTest(unittest.TestCase):
    def test_clean_frame_passes(self):
        bad = {k: c.value for k, c in run().items() if c.ok is not True}
        self.assertFalse(bad)

    def test_each_fault_is_found(self):
        self.assertFalse(run(busy=True)["busy_set"].ok)
        self.assertFalse(run(halo=False)["halo_missing"].ok)
        self.assertFalse(run(hues=("#F2A33A", "#9FB4FF", "#19C37D", "#FF5AC8", "#E0E020"))["color_noise"].ok)

    def test_label_over_subject_is_red(self):
        with tempfile.TemporaryDirectory() as d:
            os.makedirs(os.path.join(d, "code", "C01"))
            meta = {
                "subject_boxes": [
                    {"f": 0, "box": [400, 600, 700, 1200], "labels": [{"text": "38°", "box": [450, 700, 600, 760]}]}
                ]
            }
            with open(os.path.join(d, "code", "C01", "meta.json"), "w", encoding="utf-8") as fh:
                json.dump(meta, fh)
            boxes, labels = minimal.boxes_from_meta(d, ["C01", "C02"])
        chk = {c.id: c for c in minimal.check_frames({"C01": frame()}, subject_boxes=boxes, label_boxes=labels)[0]}[
            "label_over_subject"
        ]
        self.assertEqual((chk.severity, chk.ok), ("red", False))


class LabelPartsTest(unittest.TestCase):
    def test_label_in_the_hole_of_a_ring_is_fine(self):
        """"22 CARS" nằm giữa vòng xe: khối bao trùm nhãn nhưng không chiếc xe nào bị che."""
        ring = {"C03": [[0.1, 0.2, 0.9, 0.7]]}
        lb = {"text": "22 CARS", "box": [0.4, 0.44, 0.6, 0.47], "parts": [[0.1, 0.4, 0.14, 0.43], [0.86, 0.4, 0.9, 0.43]]}
        self.assertEqual(minimal.label_overlaps({}, ring, {"C03": [lb]}), [])
        lb["parts"].append([0.42, 0.43, 0.6, 0.48])
        self.assertEqual(len(minimal.label_overlaps({}, ring, {"C03": [lb]})), 1)


class TitleAndMotionTest(unittest.TestCase):
    SB = {"story_hud": {"kind": "chapter", "style": "title", "steps": [{"shot": "C01", "text": "THE GHOST JAM"}]},
          "shots": [{"id": "C01"}]}

    def _over(self, parts, labels=None):
        with tempfile.TemporaryDirectory() as d:
            os.makedirs(os.path.join(d, "code", "C01"))
            with open(os.path.join(d, "code", "C01", "meta.json"), "w", encoding="utf-8") as fh:
                row = {"box": [0, 0, 9, 9], "parts": parts, "labels": labels or []}
                json.dump({"subject_boxes": [{"f": f, **row} for f in range(0, 30, 3)]}, fh)
            return minimal.title_overlaps(self.SB, d) if labels is None else minimal.labels_on_title(self.SB, d)

    def test_title_on_top_of_cars_is_found(self):
        self.assertEqual([r[0] for r in self._over([[420, 290, 620, 345]])], ["C01"])
        self.assertEqual(self._over([[420, 150, 620, 215], [0, 900, 1080, 1100]]), [])
        self.assertTrue({"title_over_subject", "label_over_subject"} <= set(qagate.blocking()))

    def test_label_stacked_on_the_title_is_found(self):
        """Nhãn "+54% IMPACT" từng bị kẹp đúng vào dải tiêu đề chương."""
        self.assertEqual(self._over([], [{"text": "+54%", "box": [430, 215, 640, 295]}]), [("C01", "+54%", 1.0)])
        self.assertEqual(self._over([], [{"text": "+54%", "box": [430, 365, 640, 445]}]), [])

    def test_calm_look_still_blocks_a_frozen_picture(self):
        calm = minimal.config()["calm_motion"]
        flowing = {"rapid": 0.037, "still": 0.005, "median_diff": 1.61}
        frozen = {"rapid": 0.02, "still": 0.2, "median_diff": 0.1}
        self.assertIsNone(motiongate.verdict(flowing, calm)[1])
        self.assertIs(motiongate.verdict(flowing)[1], False)                    # look khác: ngưỡng cũ
        self.assertIs(motiongate.verdict(frozen, calm)[1], False)


class OldChecksByLookTest(unittest.TestCase):
    M = {
        "void_ratio": 0.86,
        "hero_area": 0.08,
        "low_hero_share": 0.0,
        "hook_metrics": {"sid": "C01", "void_ratio": 0.86, "hero_area": 0.08},
    }

    def test_fill_limits_follow_the_style(self):
        loose, strict = {**self.M, "max_void": 0.93, "hero_min": 0.03}, {**self.M, "max_void": 0.6}
        self.assertTrue(lightcheck.frame_fill_check(loose).ok)
        self.assertTrue(lightcheck.hook_frame_fill_check(loose, blocking=True).ok)
        self.assertIsNone(lightcheck.frame_fill_check(strict).ok)
        self.assertIs(lightcheck.hook_frame_fill_check(strict, blocking=True).ok, False)


if __name__ == "__main__":
    unittest.main()
