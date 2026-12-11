"""Unit test vòng 28 — kiểm tra vật liệu PBR, vật hero 3D, ánh sáng, ống kính, đồng bộ từ, hạt, Remotion, 60 s, backlog."""
import json
import os
import re
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class TestWP1MaterialsAndHero(unittest.TestCase):
    REQUIRED_MATERIALS = (
        "rubber_new",
        "rubber_worn",
        "asphalt_wet",
        "steel_brushed",
        "chrome",
        "plastic_matte",
        "glass",
        "ice",
        "water",
        "skin",
        "fabric",
        "paper",
    )
    REQUIRED_HEROES = (
        "tire",
        "bolt",
        "coin",
        "phone",
        "bulb",
        "ice_cube",
        "water_drop",
        "muscle_fiber",
        "bone_section",
    )

    def test_materials3d_json_complete_and_sourced(self):
        p = os.path.join(ROOT, "config", "materials3d.json")
        self.assertTrue(os.path.exists(p), "Thiếu config/materials3d.json")
        with open(p, encoding="utf-8") as fh:
            data = json.load(fh)
        mats = data.get("materials") or {}
        self.assertGreaterEqual(len(mats), 12)
        for name in self.REQUIRED_MATERIALS:
            self.assertIn(name, mats, f"Thiếu vật liệu bắt buộc '{name}'")
            m = mats[name]
            self.assertIsInstance(m.get("color"), str)
            self.assertTrue(0.0 <= float(m["roughness"]) <= 1.0, name)
            self.assertTrue(0.0 <= float(m["metalness"]) <= 1.0, name)
            self.assertGreater(float(m.get("ior", 1.5)), 1.0, name)
            self.assertTrue(str(m.get("source") or "").strip(), f"Thiếu nguồn cho '{name}'")

    def test_adapter_validates_material_and_detail(self):
        from engines import adapter

        ok = adapter.validate_three(
            "stage",
            {
                "props": [
                    {"id": "t", "type": "tire", "detail": "macro", "material": "rubber_new"},
                    {"id": "b", "type": "box", "material": "steel_brushed"},
                ]
            },
        )
        self.assertEqual(ok, [])

        bad = adapter.validate_three(
            "stage",
            {
                "props": [
                    {"id": "t", "type": "tire", "detail": "ultra", "material": "unobtanium"},
                ]
            },
        )
        self.assertEqual(len(bad), 2)
        self.assertTrue(any("unobtanium" in e for e in bad))
        self.assertTrue(any("ultra" in e for e in bad))

    def test_three_job_embeds_materials_without_source(self):
        import tempfile

        from engines import adapter

        with tempfile.TemporaryDirectory() as d:
            spec = adapter.ShotSpec(
                sid="T01",
                engine="three",
                scene="stage",
                params={"props": [{"id": "t", "type": "tire", "detail": "mid"}]},
                frames=10,
                style="cinema3d-night",
                work=d,
            )
            jp = adapter.get("three").job(spec)
            job = adapter.load_job(jp)
            self.assertIn("materials3d", job)
            self.assertIn("rubber_new", job["materials3d"])
            self.assertNotIn("source", job["materials3d"]["rubber_new"])

    def test_hero_and_materials_js_deterministic_and_complete(self):
        for rel in ("engines/three/materials.js", "engines/three/hero.js"):
            p = os.path.join(ROOT, rel)
            with open(p, encoding="utf-8") as fh:
                raw = fh.read()
            no_blk = re.sub(r"/\*.*?\*/", "", raw, flags=re.S)
            code_only = "\n".join(ln.split("//", 1)[0] for ln in no_blk.splitlines())
            self.assertNotIn("Math.random", code_only, f"{rel} không được dùng Math.random (vi phạm luật tất định)")
        with open(os.path.join(ROOT, "engines", "three", "hero.js"), encoding="utf-8") as fh:
            hsrc = fh.read()
        for fn in ("export function strand", "export function lathe", "export function pattern",
                   "export function bevel", "export function wear"):
            self.assertIn(fn, hsrc, f"hero.js thiếu hàm hình học chung {fn}")
        for name in self.REQUIRED_HEROES:
            self.assertIn(f"'{name}'", hsrc, f"hero.js thiếu hero {name}")


class TestWP2LightRigsAndLightCheck(unittest.TestCase):
    REQUIRED_RIGS = ("three_point", "rim_macro", "product_soft", "practical_night", "silhouette")

    def test_adapter_validates_light_rig(self):
        from engines import adapter

        for rig in self.REQUIRED_RIGS:
            self.assertEqual(adapter.validate_three("stage", {"light_rig": rig}), [])
            self.assertEqual(adapter.validate_three("stage", {"light_rig": {"name": rig, "exposure": 0.9}}), [])
        bad = adapter.validate_three("stage", {"light_rig": "disco_strobe"})
        self.assertTrue(any("disco_strobe" in e for e in bad))

    def test_lightrigs_js_deterministic_and_complete(self):
        p = os.path.join(ROOT, "engines", "three", "lightrigs.js")
        with open(p, encoding="utf-8") as fh:
            raw = fh.read()
        no_blk = re.sub(r"/\*.*?\*/", "", raw, flags=re.S)
        code_only = "\n".join(ln.split("//", 1)[0] for ln in no_blk.splitlines())
        self.assertNotIn("Math.random", code_only)
        for rig in self.REQUIRED_RIGS:
            self.assertIn(f"{rig}:", code_only)

    def test_lightcheck_measure_and_verdict(self):
        import numpy as np
        from PIL import Image

        from vidlib import lightcheck, qagate

        # Ảnh tổng hợp: nền tối #06080e, vật hero tối vừa ở giữa, viền rim sáng ấm
        arr = np.full((240, 135, 3), [6, 8, 14], dtype=np.uint8)
        mask = np.zeros((240, 135), dtype=np.uint8)
        mask[70:170, 35:100] = 255
        arr[70:170, 35:100] = [48, 52, 60]
        # Viền rim sáng dọc rìa vật hero
        arr[70:76, 35:100] = [210, 135, 65]
        arr[70:170, 94:100] = [210, 135, 65]
        m = lightcheck.measure_frame(Image.fromarray(arr), mask=Image.fromarray(mask), black_min=0.35)
        self.assertEqual(m["mask_source"], "id_pass")
        self.assertGreaterEqual(m["bg_black_ratio"], 0.4)
        self.assertGreater(m["rim_luma"], m["hero_luma_median"])
        self.assertGreater(m["rim_lift"], 10.0)
        msg, ok = lightcheck.verdict(m)
        self.assertTrue(ok, msg)

        # Kiểm mức QA: lightcheck nằm mức VÀNG (không chặn đỏ)
        self.assertEqual(qagate.level("ánh sáng & tách viền (lightcheck)", False), "yellow")

        # Ảnh cháy sáng toàn khung → báo không đạt (vàng)
        blown = np.full((240, 135, 3), 255, dtype=np.uint8)
        m2 = lightcheck.measure_frame(Image.fromarray(blown), mask=Image.fromarray(mask), black_min=0.35)
        _, ok2 = lightcheck.verdict(m2)
        self.assertFalse(ok2)


if __name__ == "__main__":
    unittest.main()
