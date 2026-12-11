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


class TestWP3LensCameraAndSpine(unittest.TestCase):
    def test_adapter_validates_camera_object_and_explode(self):
        from engines import adapter

        ok = adapter.validate_three(
            "stage",
            {
                "camera": {"move": "macro_slide", "lens": 85, "aperture": 2.4, "focus": "prop:t"},
                "explode": {"of": "t", "axis": "y", "labels": [{"text": "Tread"}, {"text": "Carcass"}]},
                "props": [{"id": "t", "type": "tire", "detail": "macro"}],
            },
        )
        self.assertEqual(ok, [])

        bad = adapter.validate_three(
            "stage",
            {
                "camera": {"move": "helicopter", "lens": 400, "aperture": 0.2},
                "explode": {"axis": "w", "labels": [{"text": str(i)} for i in range(5)]},
            },
        )
        self.assertGreaterEqual(len(bad), 5)

    def test_cinema_lint_optical_and_keyframe_rules(self):
        from vidlib import cinema_lint

        sb = {
            "style": "cinema3d-night",
            "shots": [
                {
                    "id": "C01",
                    "mode": "code",
                    "vo": "New tires have tiny rubber hairs.",
                    "code": {
                        "scene": "stage",
                        "params": {
                            "set": "black",
                            "void_ok": True,
                            "props": [
                                {
                                    "id": "t",
                                    "type": "tire",
                                    "detail": "macro",
                                    "keys": [
                                        {"u": 0.5, "at": [0, 0.2, 0], "ease": "linear"},
                                        {"u": 0.8, "at": [0, 0.4, 0], "ease": "back"},
                                    ],
                                }
                            ],
                            "camera": [
                                {"u": 0, "pos": [0, 1, 2], "look": [0, 0, 0], "lens": 20},
                                {"u": 1, "pos": [0, 1, 1], "look": [0, 0, 0], "lens": 50},
                            ],
                        },
                    },
                }
            ],
        }
        issues = cinema_lint.lint(sb)
        msgs = "\n".join(i["msg"] for i in issues)
        self.assertIn("[L1]", msgs)  # lens 20mm -> FOV 61.9° > 55°
        self.assertIn("[L3]", msgs)  # lens changed mid-shot without dolly_zoom
        self.assertIn("[L4]", msgs)  # macro without DOF
        self.assertIn("[L5]", msgs)  # linear on at + back outside scale

        # Sửa đúng chuẩn → sạch lỗi [L*]
        sb_ok = {
            "style": "cinema3d-night",
            "shots": [
                {
                    "id": "C01",
                    "mode": "code",
                    "vo": "New tires have tiny rubber hairs.",
                    "code": {
                        "scene": "stage",
                        "params": {
                            "set": "black",
                            "void_ok": True,
                            "light_rig": "rim_macro",
                            "props": [{"id": "t", "type": "tire", "detail": "macro"}],
                            "camera": {"move": "macro_slide", "of": "t", "lens": 85, "aperture": 2.4},
                        },
                    },
                }
            ],
        }
        ok_msgs = [i["msg"] for i in cinema_lint.lint(sb_ok) if i["msg"].startswith("[L")]
        self.assertEqual(ok_msgs, [])

    def test_spine_splits_mismatched_cam_z_and_avoids_fg_dive(self):
        from vidlib import spine

        shots = {
            "C01": {"id": "C01", "mode": "code", "code": {"engine": "html", "scene": "scene",
                    "params": {"camera": {"z": 0.0}, "actors": [{"id": "a", "z": -0.25, "s": 1.3}]}}},
            "C02": {"id": "C02", "mode": "code", "code": {"engine": "html", "scene": "scene",
                    "params": {"camera": {"z": 0.0}, "actors": []}}},
            "C03": {"id": "C03", "mode": "code", "code": {"engine": "html", "scene": "scene",
                    "params": {"camera": {"z": 0.6}, "actors": []}}},
        }
        segs = [{"sid": "C01", "n": 60}, {"sid": "C02", "n": 60}, {"sid": "C03", "n": 60}]
        ctx = spine.context(
            segs, shots, "hud-black", "r28-spine-test",
            lambda _s: True,
            lambda sh: {"scene": "scene", "params": sh["code"]["params"]},
            prefer=["dive", "pan_r"],
        )
        # C01→C02 có actor tiền cảnh → không dùng dive/zoom
        self.assertIn("C01", ctx)
        self.assertNotIn(ctx["C01"]["move_out"], spine.ZOOMS)
        # C02→C03 lệch camera.z = 0.6 ≥ 0.35 → ngắt chuỗi (C03 không nối spine với C02)
        self.assertNotIn("C03", ctx)

    def test_qareport_detects_edge_clipped_text(self):
        from vidlib import qareport

        chk = qareport.studio_checks(
            {"shots": []},
            ocr_rep={"boxes": [{"sid": "C01", "frame": 10, "text": "CLIPPED", "box": [-12, 400, 300, 480]}]},
            captions_on=False,
        )
        self.assertIn("chữ không bị cắt mép", chk)
        self.assertFalse(chk["chữ không bị cắt mép"][1])


if __name__ == "__main__":
    unittest.main()
