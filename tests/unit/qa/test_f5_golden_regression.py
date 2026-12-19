"""PHẦN F5 — bộ storyboard mẫu chống thụt lùi (tests/fixtures/golden + baselines.json, visual_regression --golden)."""

import copy
import json
import os
import unittest
from unittest import mock

from vidlib.common import ROOT
from vidlib.plan import storyboard
from vidlib.render import golden

GD = os.path.join(ROOT, "tests", "fixtures", "golden")


class TestGoldenFixtures(unittest.TestCase):
    def test_four_storyboards_valid(self):
        self.assertEqual(golden.CASES, ("side_stitch", "honeybees", "hex_pencil_part_c", "soap_film_part_e"))
        for name in golden.CASES:
            csb = storyboard.normalize(copy.deepcopy(golden.load_case(name)))
            errs, _w = storyboard.validate(csb)
            self.assertEqual(errs, [], name)

    def test_baselines_cover_every_case(self):
        with open(golden.BASELINES, encoding="utf-8") as fh:
            base = json.load(fh)
        for name in golden.CASES:
            b = base[name]
            for k in ("shots", "void_ratio", "hero_area", "static_share", "dead_air_share", "bg_luma_median",
                      "hero_bg_contrast", "shot_match"):
                self.assertIn(k, b, f"{name}.{k}")
            self.assertEqual(sorted(b["shot_match"]), sorted(b["shots"]))

    def test_no_video_and_small_frames_only(self):
        for root, _dirs, files in os.walk(GD):
            for f in files:
                self.assertFalse(f.lower().endswith((".mp4", ".mov", ".webm", ".glb", ".gltf", ".hdr", ".exr")), f)
                if f.lower().endswith((".jpg", ".png")):
                    self.assertLessEqual(os.path.getsize(os.path.join(root, f)), golden.MAX_FRAME_BYTES, f)


class TestGoldenCompare(unittest.TestCase):
    BASE = {"shots": ["C01", "C02"], "void_ratio": 0.5, "hero_area": 0.3, "static_share": 0.1, "dead_air_share": 0.0,
            "bg_luma_median": 20.0, "hero_bg_contrast": 120.0,
            "shot_match": {"C01": {"score": 0.6, "level": "green", "hits": []},
                           "C02": {"score": 0.5, "level": "green", "hits": []}}}

    def test_identical_passes(self):
        self.assertEqual(golden.compare(self.BASE, copy.deepcopy(self.BASE), hook_ssim=0.99), [])

    def test_small_noise_within_tolerance(self):
        cur = copy.deepcopy(self.BASE)
        cur["void_ratio"] += 0.03
        cur["bg_luma_median"] += 5
        cur["shot_match"]["C01"]["score"] = 0.65
        self.assertEqual(golden.compare(self.BASE, cur), [])

    def test_drift_reported(self):
        cur = copy.deepcopy(self.BASE)
        cur["hero_area"] = 0.1
        cur["static_share"] = 0.4
        cur["shot_match"]["C02"] = {"score": 0.5, "level": "red", "hits": ["yellow window grid"]}
        cur["shots"] = ["C01", "C02", "C03"]
        issues = golden.compare(self.BASE, cur, hook_ssim=0.5)
        txt = "\n".join(issues)
        for needle in ("hero_area", "static_share", "thứ cấm", "mức green → red", "danh sách shot", "SSIM"):
            self.assertIn(needle, txt)

    def test_run_flags_missing_baseline_and_writes_update(self):
        import tempfile  # noqa: PLC0415
        tmp = tempfile.mkdtemp()
        try:
            fake = (copy.deepcopy(self.BASE), b"\xff\xd8fakejpg")
            with mock.patch.object(golden, "BASELINES", os.path.join(tmp, "b.json")), \
                 mock.patch.object(golden, "GOLDEN_DIR", tmp), \
                 mock.patch.object(golden, "measure", return_value=fake):
                rows = golden.run(cases=["x"], log=lambda *_a: None)
                self.assertFalse(rows[0]["ok"])
                golden.run(update=True, cases=["x"], log=lambda *_a: None)
                with mock.patch.object(golden, "_ssim", return_value=0.99):
                    rows = golden.run(cases=["x"], log=lambda *_a: None)
                self.assertTrue(rows[0]["ok"], rows)
                self.assertTrue(os.path.exists(os.path.join(tmp, "frames", "x_hook.jpg")))
        finally:
            import shutil  # noqa: PLC0415
            shutil.rmtree(tmp, ignore_errors=True)

    def test_script_has_golden_flag(self):
        with open(os.path.join(ROOT, "scripts", "visual_regression.py"), encoding="utf-8") as fh:
            src = fh.read()
        self.assertIn('"--golden" in sys.argv', src)
