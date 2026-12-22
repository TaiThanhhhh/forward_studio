"""Unit tests cho PHẦN H — Chỉ đạo hình ảnh kiểu studio (H1–H8, cờ art_direction)."""

import json
import os
import tempfile
import unittest

import numpy as np
from PIL import Image, ImageDraw

from vidlib.plan import art_direction, color_script, story_film, story_lint, transitions
from vidlib.qa.checks import composition, style_drift
from vidlib.render import fx


def _make_clean_frame(bg=(10, 14, 22), fg=(242, 163, 58), box=(100, 120, 220, 320), clutter=False, competing=False):
    im = Image.new("RGB", (320, 568), bg)
    dr = ImageDraw.Draw(im)
    if clutter:
        for y in range(0, 568, 4):
            for x in range(0, 320, 4):
                c = (210, 215, 225) if ((x // 4 + y // 4) % 2 == 0) else (12, 16, 24)
                dr.rectangle([x, y, x + 2, y + 2], fill=c)
    if competing:
        dr.rectangle([12, 20, 92, 140], fill=(255, 255, 255))
    dr.ellipse(list(box), fill=fg)
    mask = Image.new("L", (320, 568), 0)
    ImageDraw.Draw(mask).ellipse(list(box), fill=255)
    return im, mask


class TestPartHArtDirection(unittest.TestCase):
    def test_h1_composition_clean_vs_bad_hook_clutter_competing(self):
        good_im, good_m = _make_clean_frame()
        rep_good = composition.measure_composition(good_im, mask=good_m, shot_id="C01", is_hook=True)
        self.assertTrue(rep_good["ok"])
        self.assertGreaterEqual(rep_good["score"], 0.65)
        self.assertGreater(rep_good["squint_contrast"], 18.0)

        # Hook tối mờ + nền rối + đỉnh phụ cạnh tranh → ĐỎ cho C01 + bắt clutter & competing_focus
        bad_im, bad_m = _make_clean_frame(bg=(24, 26, 30), fg=(30, 32, 36), box=(10, 4, 290, 520),
                                          clutter=True, competing=True)
        chks, reps = composition.check_composition_frames([
            {"shot_id": "C01", "img": bad_im, "mask": bad_m, "is_hook": True},
        ])
        by_id = {c.id: c for c in chks}
        self.assertEqual(by_id["composition"].severity, "red")
        self.assertFalse(by_id["clutter"].ok)
        self.assertTrue(all(i.get("fix_hint") for i in reps[0]["issues"]))

    def test_h2_color_script_plan_strip_and_drift(self):
        sb = {
            "question_arc": {"answer_shot": "C04", "takeaway": {"shot": "C05"}},
            "shots": [
                {"id": "C01", "vo": "Why does cold water wake you up?", "code": {"engine": "three", "params": {}}},
                {"id": "C02", "vo": "People think it is just shock.", "role": "myth",
                 "code": {"engine": "three", "params": {}}},
                {"id": "C03", "vo": "But your trigeminal nerve fires first.", "code": {"engine": "three", "params": {}}},
                {"id": "C04", "vo": "That triggers the mammalian dive reflex.", "code": {"engine": "three", "params": {}}},
                {"id": "C05", "vo": "Splash cool water for 15 seconds.", "code": {"engine": "three", "params": {}}},
            ],
        }
        plan = color_script.plan_color_script(sb, apply_to_shots=True)
        phases = [p["phase"] for p in plan]
        self.assertEqual(phases, ["hook", "myth", "twist", "answer", "takeaway"])
        self.assertEqual(plan[3]["swatch"], "#F2A33A")
        self.assertEqual(sb["shots"][3]["code"]["params"]["color_plan"]["swatch"], "#F2A33A")

        with tempfile.TemporaryDirectory() as tmp:
            strip = os.path.join(tmp, "color_script.jpg")
            frames = {
                "C01": Image.new("RGB", (64, 114), (110, 136, 184)),
                "C04": Image.new("RGB", (64, 114), (242, 163, 58)),
            }
            out = color_script.render_color_script_strip(plan, strip, rendered_frames=frames)
            self.assertTrue(os.path.isfile(out))
            chk_ok = color_script.check_color_script_drift(plan, frames)
            self.assertTrue(chk_ok.ok)
            chk_bad = color_script.check_color_script_drift(
                plan, {"C04": Image.new("RGB", (64, 114), (20, 60, 240))},
            )
            self.assertFalse(chk_bad.ok)
            self.assertEqual(chk_bad.severity, "yellow")

    def test_h3_axis_180_and_eyeline_lead(self):
        sb = {
            "shots": [
                {"id": "C01", "vo": "The runner sprints forward.", "code": {"params": {"props": [
                    {"id": "runner", "type": "creature", "at": [-1.4, 0, 0], "travel": {"speed": 2.0, "dir": [1, 0]}},
                ]}}},
                {"id": "C02", "vo": "Air hits the lungs.", "transition_in": "cut", "code": {"params": {"props": [
                    {"id": "runner", "type": "creature", "at": [1.5, 0, 0], "travel": {"speed": 2.0, "dir": [-1, 0]}},
                ]}}},
            ],
        }
        ax = transitions.check_axis_180(sb)
        el = transitions.check_eyeline_lead(sb)
        self.assertFalse(ax.ok)
        self.assertEqual(ax.severity, "yellow")
        self.assertFalse(el.ok)

        # Khi lời đọc nói đổi hướng ("turns back") → không vi phạm trục 180°
        sb["shots"][1]["vo"] = "The runner turns back immediately."
        sb["shots"][1]["transition_in"] = "whip_match"
        self.assertTrue(transitions.check_axis_180(sb).ok)
        self.assertTrue(transitions.check_eyeline_lead(sb).ok)

    def test_h5_h6_h7_h8_foreground_morph_style_drift_and_director_loop(self):
        # H5: chọn ~1/4 số shot quay qua tiền cảnh thật
        sb = {
            "art_direction": True,
            "shots": [
                {"id": f"C{i:02d}", "vo": f"Shot {i} walks.", "code": {"engine": "three", "params": {
                    "shell": "interior",
                    "props": [{"id": "runner", "type": "creature", "at": [0, 0, 0],
                               "travel": 1.0 if i != 3 else -1.0}],
                }}}
                for i in range(1, 9)
            ],
        }
        assigned = art_direction.assign_foreground_framing(sb)
        self.assertEqual(len(assigned), 2)
        self.assertNotIn("C01", assigned)

        # H6: morph_cut trong nhóm match của story_film, tối đa 1 lần
        sb["shots"][2]["transition_in"] = "morph_cut"
        self.assertIn("morph_cut", story_film.STORY_TRANSITIONS)
        self.assertEqual(story_lint.lint_morph_cut(sb), [])
        sb["shots"][5]["transition_in"] = "morph_cut"
        self.assertEqual(len(story_lint.lint_morph_cut(sb)), 1)

        im_a, _ = _make_clean_frame(fg=(242, 163, 58), box=(60, 140, 180, 260))
        im_b, _ = _make_clean_frame(fg=(100, 180, 250), box=(130, 180, 260, 310))
        morphed = fx.transition(im_b, im_a, "morph_cut", 3)
        self.assertEqual(morphed.size, im_b.size)
        self.assertGreater(float(np.abs(np.asarray(morphed, float) - np.asarray(im_a, float)).mean()), 2.0)

        # H7: style_drift so với khung mẫu + chế độ ignore_brightness cho dark mode
        with tempfile.TemporaryDirectory() as tmp:
            ref_p = os.path.join(tmp, "ref_bright.png")
            ref_im, _ = _make_clean_frame(bg=(220, 224, 232), fg=(242, 163, 58))
            ref_im.save(ref_p)
            dark_im, _ = _make_clean_frame(bg=(16, 20, 28), fg=(242, 163, 58))
            chk_same = style_drift.check_style_drift([ref_im], frames_dir=tmp)
            self.assertTrue(chk_same.ok)
            chk_struct = style_drift.check_style_drift([dark_im], frames_dir=tmp, ignore_brightness=True)
            self.assertTrue(chk_struct.ok)
            index = os.path.join(tmp, "index.json")
            cases = ((False, "minimal-studio", []), (True, "minimal-studio", ["m"]), (True, "detail-dark", []))
            for approved, look, want in cases:
                with open(index, "w", encoding="utf-8") as fh:
                    entry = {"id": "m", "file": "ref_bright.png", "look": "minimal-studio", "approved": approved}
                    json.dump({"frames": [entry]}, fh)
                got = [r["id"] for r in style_drift.load_style_frames(frames_dir=tmp, look=look) if "look" in r]
                self.assertEqual(got, want)                  # khung chờ duyệt / của look khác không được làm chuẩn

        # H8: vòng chỉ đạo hình tối đa 2 vòng sửa lỗi bố cục + trục 180°
        state = {"n": 0}

        def fake_eval(cur_sb):
            state["n"] += 1
            if state["n"] == 1:
                return ([{
                    "shot_id": "C01", "score": 0.45, "ok": False,
                    "issues": [{"code": "squint_fail", "severity": "red", "fix_hint": "thêm rim"}],
                }], [])
            return ([{"shot_id": "C01", "score": 0.88, "ok": True, "issues": []}], [])

        fixed_sb, hist = art_direction.run_director_visual_loop(sb, fake_eval, max_rounds=2)
        self.assertEqual(len(hist), 2)
        self.assertGreater(hist[-1]["avg_composition_score"], hist[0]["avg_composition_score"])
        self.assertTrue(hist[-1]["axis_ok"])
        self.assertIn("light_rig", fixed_sb["shots"][0]["code"]["params"])


if __name__ == "__main__":
    unittest.main()
