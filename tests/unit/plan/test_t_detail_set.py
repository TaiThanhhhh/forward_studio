"""Unit tests cho PHẦN T — Set thật dày chi tiết + nhân vật viền mực, mặc định dark mode detail_dark (T1–T8)."""

import os
import unittest

from PIL import Image, ImageDraw

from vidlib.common import ROOT, channel, load_json
from vidlib.plan import diegetic, story_lint
from vidlib.qa.checks import detail
from vidlib.render import autocaptions


class TestPartTDetailSet(unittest.TestCase):
    def test_t1_default_dark_mode_and_legacy_preserved(self):
        ch = channel()
        ms = load_json(os.path.join(ROOT, "brand", "motion_system.json"))
        self.assertEqual(ch["styles"]["default"], "minimal-studio")
        self.assertEqual(ms["signature_style"], "minimal-studio")
        self.assertTrue(os.path.isfile(os.path.join(ROOT, "styles", "detail-dark.json")))
        self.assertTrue(os.path.isfile(os.path.join(ROOT, "styles", "detail-bright.json")))
        self.assertTrue(os.path.isfile(os.path.join(ROOT, "styles", "cinema3d-night.json")))

    def test_t3_t4_diegetic_planner_and_strict_red_validation(self):
        sb = {
            "detail_set": True,
            "sources": ["NASA ISS Study 2024: CO2 climbs to 4000 ppm in stagnant pockets"],
            "manifest": {"characters": [{"id": "astro", "role": "Flight Engineer", "species": "human"}]},
            "shots": [
                {"id": "C01", "vo": "Carbon dioxide reaches 4000 ppm around your head.", "location": "space_station",
                 "code": {"engine": "three", "params": {
                     "set": "space_station",
                     "props": [{"id": "astro", "type": "creature", "species": "adult"}],
                 }}},
            ],
        }
        diegetic.plan_diegetic_and_grounding(sb)
        P = sb["shots"][0]["code"]["params"]
        kinds = {d["kind"] for d in P["diegetic"]}
        self.assertTrue({"char_nametag", "custom_sign", "emotional_prop", "data_screen"}.issubset(kinds))
        self.assertEqual(diegetic.lint_diegetic_text(sb), [])
        # Nhân vật có contact & badge kênh tự thiết kế
        actor = P["props"][0]
        self.assertTrue(actor.get("contact"))
        self.assertTrue(actor.get("badge"))
        self.assertTrue(detail.check_floating_actors(sb).ok)

        # Số liệu không khớp sources → ĐỎ
        P["diegetic"].append({"kind": "data_screen", "text": "9999 ppm", "font_px": 30, "y_norm": 0.30})
        errs = diegetic.lint_diegetic_text(sb)
        self.assertTrue(any("diegetic_unverified_number" in e["where"] for e in errs))

    def test_t5_t6_limits_speed_lines_and_flat_cutaways(self):
        sb = {
            "shots": [
                {"id": "C01", "code": {"params": {"speed_lines": True, "flat_compare": True}}},
                {"id": "C02", "code": {"params": {"speed_lines": True, "flat_compare": True}}},
                {"id": "C03", "code": {"params": {"speed_lines": True, "flat_compare": True}}},
            ],
        }
        errs = story_lint.lint_detail_set(sb)
        wheres = [e["where"] for e in errs]
        self.assertIn("C03/speed_lines_limit", wheres)
        self.assertIn("C03/flat_compare_limit", wheres)

    def test_t7_detail_pop_and_auto_contrast_scrim(self):
        self.assertIn("detail_pop", autocaptions.PRESETS)
        bright = Image.new("RGB", (400, 400), (225, 230, 238))
        dark = Image.new("RGB", (400, 400), (16, 20, 28))
        need_b, ratio_b = autocaptions.needs_caption_scrim(bright, (40, 250, 360, 320))
        need_d, ratio_d = autocaptions.needs_caption_scrim(dark, (40, 250, 360, 320))
        self.assertTrue(need_b)
        self.assertLess(ratio_b, 4.5)
        self.assertFalse(need_d)
        self.assertGreater(ratio_d, 4.5)

    def test_t8_detail_qa_dark_void_vs_detailed_dark_set(self):
        # 1. Nền đen trống hoàn toàn → empty_void & flat_set & crushed_blacks
        void_im = Image.new("RGB", (320, 568), (0, 0, 0))
        ImageDraw.Draw(void_im).ellipse([120, 180, 200, 300], fill=(242, 163, 58))
        m_void = detail.measure_detail_frame(void_im, mode="detail_dark")
        self.assertFalse(m_void["empty_void_ok"])
        self.assertTrue(m_void["flat_set"])
        self.assertFalse(m_void["crushed_black_ok"])

        # 2. Dark mode dày chi tiết tường module + nhân vật sáng bão hoà → đạt sạch
        det_im = Image.new("RGB", (320, 568), (28, 36, 50))
        dr = ImageDraw.Draw(det_im)
        for y in range(16, 550, 44):
            for x in range(12, 308, 48):
                dr.rectangle([x, y, x + 38, y + 34], fill=(38, 48, 66), outline=(12, 16, 24), width=2)
                dr.line([x + 6, y + 14, x + 30, y + 14], fill=(80, 96, 122), width=2)
        dr.ellipse([96, 140, 224, 340], fill=(242, 163, 58), outline=(10, 14, 20), width=4)
        m_det = detail.measure_detail_frame(det_im, mode="detail_dark")
        self.assertTrue(m_det["empty_void_ok"])
        self.assertFalse(m_det["flat_set"])
        self.assertTrue(m_det["actor_separation_ok"])
        self.assertTrue(m_det["set_ink_ok"])
        self.assertTrue(m_det["crushed_black_ok"])


if __name__ == "__main__":
    unittest.main()
