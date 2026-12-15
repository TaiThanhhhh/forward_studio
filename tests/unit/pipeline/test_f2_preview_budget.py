"""PHẦN F2 — bản nháp trước khi render đủ (cờ preview_first) + ngân sách render tự hạ theo thứ tự cố định."""

import json
import os
import shutil
import tempfile
import unittest
from unittest import mock

from PIL import Image

from vidlib.common import ROOT
from vidlib.pipeline import make, preview_gate
from vidlib.qa.types import Check
from vidlib.render import budget


def _job():
    return {"width": 1080, "height": 1920, "shutter_blur": True, "motion_blur_subframes": 6, "sim_fx": True,
            "sim_kinds": {"pour": {}}, "pathtrace": True, "pathtrace_module": "x.js",
            "params": {"pathtrace": True, "pathtrace_shot": True, "sim_fx": True, "props": []}}


class TestBudget(unittest.TestCase):
    def test_degrades_in_fixed_order_one_step_per_overrun(self):
        b = budget.Budget(max_sec_per_video_sec=10)
        self.assertIsNone(b.observe("C01", 20, 3))           # 6.7 s/giây ≤ trần
        got = [b.observe(f"C0{i}", 60, 3) for i in range(2, 7)]
        self.assertEqual(got[:4], ["pathtrace_off", "blur_3", "sim_reuse_bake", "shadow_512"])
        self.assertIsNone(got[4])                               # hết bậc để hạ
        self.assertEqual(b.applied, list(budget.STEPS))

    def test_apply_changes_job_only_for_applied_steps(self):
        b = budget.Budget(max_sec_per_video_sec=10)
        j = _job()
        self.assertEqual(b.apply(j), [])
        self.assertEqual(j, _job())
        b.observe("C01", 100, 3)
        b.observe("C02", 100, 3)
        j = _job()
        self.assertEqual(b.apply(j), ["pathtrace", "motion_blur_subframes"])
        self.assertNotIn("pathtrace", j)
        self.assertNotIn("pathtrace_shot", j["params"])
        self.assertEqual(j["motion_blur_subframes"], 3)
        self.assertNotIn("shadow_res", j)
        b.observe("C03", 100, 3)
        b.observe("C04", 100, 3)
        j = _job()
        b.apply(j)
        self.assertTrue(j["sim_reuse_bake"])
        self.assertEqual(j["shadow_res"], 512)

    def test_vietnamese_log_lists_degradations(self):
        b = budget.Budget(max_sec_per_video_sec=10)
        self.assertIn("không phải hạ gì", b.log_lines()[0])
        b.observe("C02", 100, 3)
        txt = "\n".join(b.log_lines())
        self.assertIn("đã tự hạ 1 bậc", txt)
        self.assertIn("tắt path tracer", txt)
        self.assertIn("sau C02", txt)

    def test_budget_off_by_default_and_production_json(self):
        with open(os.path.join(ROOT, "brand", "motion_system.json"), encoding="utf-8") as fh:
            ms = json.load(fh)
        self.assertFalse(budget.enabled({}, ms))
        self.assertTrue(budget.enabled({"preview_first": True}, ms))
        tmp = tempfile.mkdtemp()
        try:
            budget.write_production(tmp, "render_budget", {"degradations": ["blur_3"]})
            budget.write_production(tmp, "preview", {"ok": True})
            with open(os.path.join(tmp, "production.json"), encoding="utf-8") as fh:
                data = json.load(fh)
            self.assertEqual(data["render_budget"]["degradations"], ["blur_3"])
            self.assertTrue(data["preview"]["ok"])
        finally:
            shutil.rmtree(tmp)

    def test_engine_reads_budget_fields(self):
        with open(os.path.join(ROOT, "engines", "three", "main.js"), encoding="utf-8") as fh:
            main = fh.read()
        self.assertIn("const SHADOW_RES = Number(JOB.shadow_res) || 2048;", main)
        with open(os.path.join(ROOT, "engines", "three", "sim", "index.js"), encoding="utf-8") as fh:
            sim = fh.read()
        self.assertIn("ctx.job.sim_reuse_bake", sim)


class TestPreview(unittest.TestCase):
    def test_draft_job_strips_heavy_features(self):
        j = preview_gate.make_draft_job(_job(), (540, 960))
        self.assertEqual((j["width"], j["height"]), (540, 960))
        for k in ("shutter_blur", "sim_kinds", "sim_fx", "pathtrace", "pathtrace_module", "motion_blur_subframes"):
            self.assertNotIn(k, j)
        self.assertNotIn("animatic", j)            # vật liệu thật: animatic phẳng xoá mất lỗi cửa sổ
        self.assertTrue(j["preview_draft"])

    def test_draft_marks_spread_vo_over_shot(self):
        m = preview_gate.draft_marks({"vo": "Soap grabs the oil."}, 2.0)
        self.assertEqual([w["w"] for w in m], ["Soap", "grabs", "the", "oil"])
        self.assertAlmostEqual(m[-1]["start"], 1.5)
        self.assertEqual(preview_gate.draft_marks({"vo": ""}, 2.0), [])

    def test_gate_stops_on_red_unless_forced(self):
        tmp = tempfile.mkdtemp()
        csb = {"shots": [{"id": "C01", "mode": "code", "vo": "x", "target_sec": 1.0,
                          "code": {"scene": "stage", "params": {}}}]}

        def fake_render(jp, fdir, frames):
            os.makedirs(fdir, exist_ok=True)
            for f in frames:
                Image.new("RGB", (54, 96), (f * 9 % 255, 40, 40)).save(os.path.join(fdir, f"f{f:04d}.jpg"))

        red = Check(id="shot_match", label_vi="hình khớp lời từng shot (shot_match)", severity="red",
                    value="C01 thấy 'yellow window grid'", ok=False)
        try:
            with mock.patch("vidlib.render.codeshot.job_for", side_effect=lambda proj, *a, **k: _write_job(proj)), \
                 mock.patch.object(preview_gate, "run_preview_qa", return_value=[red]):
                res = preview_gate.gate(tmp, csb, log=lambda *_a: None, render_fn=fake_render)
                self.assertFalse(res["ok"])
                self.assertEqual(res["reds"][0]["id"], "shot_match")
                self.assertTrue(os.path.exists(os.path.join(tmp, "work", "preview", "preview.mp4")))
                res = preview_gate.gate(tmp, csb, force=True, log=lambda *_a: None, render_fn=fake_render)
                self.assertTrue(res["ok"])
                self.assertTrue(res["forced"])
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_make_returns_15_and_skips_full_render_on_red(self):
        tmp = tempfile.mkdtemp()
        try:
            with mock.patch.object(preview_gate, "gate", return_value={
                    "ok": False, "forced": False, "reds": [{"label": "shot_match", "value": "C03"}], "rows": [],
                    "preview": {"sec": 1.0}}), \
                 mock.patch("vidlib.pipeline.run.Run") as run_cls:
                rc = make._render("s", tmp, {"shots": []}, None, "cinema3d-night", False, {"preview_first": True},
                                  False, lambda *_a: None)
            self.assertEqual(rc, make.PREVIEW_BLOCKED_EXIT)
            run_cls.assert_not_called()
            with open(os.path.join(tmp, "production.json"), encoding="utf-8") as fh:
                self.assertFalse(json.load(fh)["preview"]["ok"])
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


def _write_job(proj):
    d = os.path.join(proj, "job")
    os.makedirs(d, exist_ok=True)
    p = os.path.join(d, "job.json")
    with open(p, "w", encoding="utf-8") as fh:
        json.dump({"engine": "three", "params": {}}, fh)
    return p
