"""PHẦN M — look minimal-studio: cờ, luật màu, số trong đường bay, mạch màu chỉ chỉnh quầng, không chèn tiền cảnh."""

import copy
import json
import math
import os
import tempfile
import unittest

from vidlib import storyboard, textstyle
from vidlib.common import ROOT
from vidlib.plan import color_rules, dataviz_facts, linter, look_profiles


def _sb(props, vo="It flew at 13.7 meters per second.", claims=(), **params):
    shot = {
        "id": "C01",
        "beat": "hook",
        "vo": vo,
        "target_sec": 3,
        "mode": "code",
        "transition_in": "cut",
        "claims": list(claims),
        "code": {"engine": "three", "scene": "stage", "params": {"props": props, **params}},
    }
    second = {**copy.deepcopy(shot), "id": "C02", "beat": "setup"}
    second["code"]["params"]["props"] = [{"id": "x", "type": "box"}]
    return {
        "topic": "t",
        "style": "minimal-studio",
        "style_resolved": "minimal-studio",
        "shots": [shot, second],
        "claims": [{"id": "CL1", "text": "13.7 m/s, height 2.15 m, 38 degrees", "source": "S1"}],
    }


PATH = {"id": "p", "type": "trajectory", "v0": 13.7, "angle": 38, "h0": 2.15, "scale": 0.36}


class LookTest(unittest.TestCase):
    def test_profile_flags(self):
        f = look_profiles.flags_for("minimal-studio")
        self.assertFalse(any(k.startswith("_") for k in f))
        for k in (
            "line_illustration",
            "detail_scenes",
            "detail_set",
            "frame_fill",
            "motion_director",
            "place_layers",
        ):
            self.assertIs(f[k], False, k)
        self.assertTrue(f["story_film"] and f["art_direction"] and f["chapter_title"])

    def test_default_look_is_the_owners_choice(self):
        """Chủ kênh chọn minimal-studio làm mặc định ngày 23/12/2026 (D-039); đổi nữa phải hỏi."""
        with open(os.path.join(ROOT, "config", "channel.json"), encoding="utf-8") as fh:
            self.assertEqual(json.load(fh)["styles"]["default"], "minimal-studio")

    def test_style_keeps_channel_colours(self):
        w = textstyle.load_style("minimal-studio")["world"]
        self.assertEqual((w["look3d"], w["ink"]["px"]), ("minimal_studio", 0))
        self.assertEqual((w["colors"]["accent"], w["colors"]["mean_a"]), ("#F2A33A", "#9FB4FF"))
        self.assertNotEqual(w["bg"].upper(), "#000000")

    def test_colour_script_only_drives_halo(self):
        sb = storyboard.normalize(_sb([{"id": "m", "type": "mannequin", "pose": "throw"}]))
        for s in sb["shots"]:
            p = s["code"]["params"]
            self.assertIsNone(p["color_plan"]["light_tint"])
            self.assertEqual(p["color_plan"]["rim_mult"], 1.0)
            self.assertIn("halo_warm", p["color_plan"])
            self.assertNotIn("foreground_prop", p)
            self.assertFalse([q for q in p["props"] if q.get("role") == "dressing"])


class SampleStoryboardTest(unittest.TestCase):
    def test_samples_pass_the_real_validator(self):
        """Bộ kiểm cấu trúc là cổng đầu tiên của `studio.py video`; linter không bắt được tên camera sai."""
        from scripts import sample_minimal_studio as smp  # noqa: PLC0415

        for make in (smp.throwing, smp.traffic):
            sb = make()
            self.assertEqual(storyboard.validate(sb)[0], [], sb["slug"])
            with tempfile.TemporaryDirectory() as proj:
                rows = linter.lint(storyboard.normalize({**sb, "style_resolved": sb["style"]}), proj)
            self.assertEqual([r["msg"] for r in rows if r["level"] == "error"], [], sb["slug"])


class ColorRuleTest(unittest.TestCase):
    def test_identity_colours_from_the_first_shot(self):
        self.assertTrue(color_rules.identity_colors({"style": "minimal-studio"}))
        self.assertFalse(color_rules.identity_colors({"style": "detail-dark"}))

    def test_classify(self):
        self.assertEqual(color_rules.classify("#F2A33A"), "accent")
        self.assertEqual(color_rules.classify("mean_b"), "mean_b")
        self.assertEqual(color_rules.classify("#8B919C"), "neutral")
        self.assertIsNone(color_rules.classify("#19C37D"))

    def test_lint(self):
        self.assertFalse(color_rules.lint(_sb([{"id": "a", "type": "box", "color": "accent"}])))
        bad = color_rules.lint(_sb([{"id": "a", "type": "box", "color": "#19C37D"}]))
        self.assertEqual([r["level"] for r in bad], ["error"])
        self.assertFalse(
            color_rules.lint({**_sb([{"type": "box", "color": "#19C37D"}]), "style": "x", "style_resolved": "x"})
        )


class DatavizFactsTest(unittest.TestCase):
    def test_projectile_formula(self):
        i = dataviz_facts.projectile(13.7, 38, 2.15)
        self.assertAlmostEqual(i["range"], 21.0, delta=0.06)
        flat = dataviz_facts.projectile(10, 45)
        self.assertAlmostEqual(flat["range"], 100 / 9.81, places=6)
        self.assertAlmostEqual(flat["apex"], (10 * math.sin(math.pi / 4)) ** 2 / (2 * 9.81), places=6)

    def _errs(self, props, **kw):
        return [r["msg"] for r in dataviz_facts.lint(_sb(props, **kw)) if r["level"] == "error"]

    def test_numbers_need_claims(self):
        self.assertFalse(self._errs([PATH], claims=["CL1"]))
        self.assertTrue(self._errs([PATH]))  # góc và độ cao không có nguồn
        self.assertTrue(self._errs([{**PATH, "v0": 15}], claims=["CL1"]))

    def test_marker_must_match_the_drawn_path(self):
        ok = {**PATH, "markers": [{"at": "land", "text": "21.0 m"}]}
        self.assertFalse(self._errs([ok], claims=["CL1"]))
        self.assertTrue(self._errs([{**PATH, "markers": [{"at": "land", "text": "24.0 m"}]}], claims=["CL1"]))

    def test_two_paths_share_scale(self):
        self.assertTrue(self._errs([PATH, {**PATH, "id": "q", "scale": 0.5}], claims=["CL1"]))

    def test_angle_text_matches_arc(self):
        arc = {"id": "a", "type": "angle_arc", "a0": 0, "a1": 38, "text": "38°"}
        self.assertFalse(self._errs([arc]))
        self.assertTrue(self._errs([{**arc, "text": "45°"}]))


if __name__ == "__main__":
    unittest.main()
