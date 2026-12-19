"""PHẦN F1 — kiểm hình khớp lời từng shot (cờ shot_match)."""

import json
import os
import shutil
import tempfile
import unittest

import numpy as np
from PIL import Image, ImageDraw

from vidlib.common import ROOT
from vidlib.qa import qagate
from vidlib.qa.checks import shot_match as SM
from vidlib.qa.runner import resolve_id


def _shot(sid, vo, props, **params):
    return {"id": sid, "vo": vo, "mode": "code", "code": {"scene": "stage", "params": {"props": props, **params}}}


def _windows_frame(path, grid=True):
    im = Image.new("RGB", (270, 480), (12, 10, 18))
    d = ImageDraw.Draw(im)
    d.ellipse([60, 120, 210, 300], fill=(40, 170, 190))
    if grid:
        for r in range(4):
            for c in range(8):
                x, y = 20 + c * 30, 40 + r * 28
                d.rectangle([x, y, x + 4, y + 12], fill=(235, 225, 150))
    im.save(path)
    return path


class TestShotMatch(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_flags_default_false_and_blocking(self):
        with open(os.path.join(ROOT, "brand", "motion_system.json"), encoding="utf-8") as fh:
            ms = json.load(fh)
        for k in ("shot_match", "preview_first", "flag_experiments", "graphic_gate"):
            self.assertIs(ms.get(k), False, k)
        self.assertIn("shot_match", qagate.DEFAULT_BLOCKING)
        self.assertIn("shot_match", qagate.blocking())
        self.assertEqual(resolve_id(SM.LABEL), "shot_match")
        self.assertFalse(SM.enabled({}, ms))

    def test_shell_inferred_from_organ_prop(self):
        self.assertEqual(SM.shot_shell(_shot("C03", "x", [{"type": "lungs"}])), "inside_body")
        self.assertIsNone(SM.shot_shell(_shot("C01", "x", [{"type": "shoe"}])))
        self.assertEqual(SM.shot_shell(_shot("C02", "x", [], shell="space")), "space")

    def test_window_grid_inside_body_is_red(self):
        sb = {"shots": [_shot("C01", "Why do lungs burn?", [{"type": "lungs"}]),
                        _shot("C02", "Your lungs fill with air.", [{"type": "lungs"}])]}
        fr = {"C01": [_windows_frame(os.path.join(self.tmp, "a.jpg"), grid=False)],
              "C02": [_windows_frame(os.path.join(self.tmp, "b.jpg"), grid=True)]}
        chk = SM.check_shot_match(sb, fr, work_dir=self.tmp)
        self.assertIs(chk.ok, False)
        self.assertIn("C02", chk.value)
        self.assertIn("window", chk.value)
        self.assertEqual(qagate.level(chk.label_vi, chk.ok, check_id=chk.id), "red")
        self.assertTrue(os.path.exists(os.path.join(self.tmp, "shot_match.json")))

    def test_hook_mismatch_red_other_shot_yellow(self):
        fr = {s: [_windows_frame(os.path.join(self.tmp, f"{s}.jpg"), grid=False)] for s in ("C01", "C02")}
        sb = {"shots": [_shot("C01", "Why do runners get stitches?", [{"type": "shoe"}]),
                        _shot("C02", "Why do runners get stitches?", [{"type": "card2d", "text": "SIDE STITCH"}])]}
        rows = SM.score_shots(sb, fr)
        self.assertEqual(rows[0]["level"], "red")
        sb["shots"] = [sb["shots"][1], sb["shots"][0]]
        rows = SM.score_shots(sb, fr)
        self.assertEqual([r["level"] for r in rows], ["green", "yellow"])
        self.assertIsNone(SM.check_shot_match(sb, fr).ok)

    def test_openclip_scorer_forbidden_red(self):
        fr = {"C01": [_windows_frame(os.path.join(self.tmp, "c.jpg"), grid=False)]}
        sb = {"shots": [_shot("C01", "Your stomach sloshes.", [{"type": "stomach"}])]}

        def fake(images, texts):
            s = np.full((len(images), len(texts)), 0.2)
            s[:, texts.index("street")] = 0.33
            return s
        rows = SM.score_shots(sb, fr, scorer=fake)
        self.assertEqual(rows[0]["backend"], "openclip")
        self.assertEqual(rows[0]["hits"][0]["what"], "street")
        self.assertEqual(rows[0]["level"], "red")

    def test_zone_c_masked(self):
        im = Image.new("RGB", (100, 100), (255, 255, 255))
        a = np.asarray(SM.crop_zone_c(im))
        self.assertEqual(int(a[70].max()), 0)
        self.assertEqual(int(a[10].min()), 255)
