"""Unit test vòng 28 — kiểm tra vật liệu PBR, vật hero 3D, ánh sáng, ống kính, đồng bộ từ, hạt, Remotion, 60 s, backlog."""
import json
import os
import re
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _strip_js_comments(src):
    return re.sub(r"//[^\n]*|/\*[\s\S]*?\*/", "", src)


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

    # ---- WP-4: wordsync + weight_split ----
    def test_wordsync_resolve_and_missing_word_raises(self):
        from vidlib import wordsync

        shot = {"id": "C01", "seg": {"start_f": 0, "n": 90, "dur": 3.0}}
        marks = [
            {"w": "Rubber", "start": 0.10, "end": 0.45},
            {"w": "that", "start": 0.50, "end": 0.70},
            {"w": "escaped", "start": 0.80, "end": 1.30},
            {"w": "that", "start": 1.50, "end": 1.70},
        ]
        # default lead = 2 frames -> 0.80s (f=24) - 2 = 22
        f_start = wordsync.resolve({"word": "escaped"}, shot, marks)
        self.assertEqual(f_start, 22)
        # edge="end", lead=0 -> 1.30s = 39
        f_end = wordsync.resolve({"word": "escaped", "edge": "end"}, shot, marks)
        self.assertEqual(f_end, 39)
        # nth=2 + offset -> 1.50s (f=45) - 2 + 0.10s (+3) = 46
        f_nth2 = wordsync.resolve({"word": "that", "nth": 2, "offset": 0.10}, shot, marks)
        self.assertEqual(f_nth2, 46)
        # thiếu từ -> ném WordSyncError, không âm thầm rơi về u
        with self.assertRaises(wordsync.WordSyncError):
            wordsync.resolve({"word": "nonexistent"}, shot, marks)

    def test_wordsync_codeshot_and_linter(self):
        from vidlib import codeshot, wordsync

        vo_mock = {
            "lines": [
                {
                    "text": "Rubber that escaped the mold.",
                    "shots": [0],
                    "words": [
                        {"w": "Rubber", "start": 0.05, "end": 0.35},
                        {"w": "that", "start": 0.40, "end": 0.60},
                        {"w": "escaped", "start": 0.65, "end": 1.15},
                        {"w": "the", "start": 1.20, "end": 1.32},
                        {"w": "mold.", "start": 1.35, "end": 1.80},
                    ],
                }
            ]
        }
        sb = {
            "style": "cinema3d-night",
            "shots": [
                {
                    "id": "C01",
                    "mode": "code",
                    "beat": "hook",
                    "vo": "Rubber that escaped the mold.",
                    "code": {
                        "scene": "stage",
                        "params": {
                            "props": [
                                {
                                    "id": "t",
                                    "type": "tire",
                                    "keys": [
                                        {"at": 0.0, "rot": [0, 0, 0]},
                                        {"at": {"word": "escaped", "sfx": "pop"}, "rot": [0, 1.5, 0]},
                                    ],
                                    "body": {"kind": "box", "release": {"word": "mold"}},
                                }
                            ],
                            "fx": [{"type": "sparks", "start_at": {"word": "escaped", "edge": "start"}}],
                        },
                    },
                }
            ],
        }
        evs = []
        spec = codeshot.spec_for(
            ROOT, sb, sb["shots"][0], 90, "cinema3d-night",
            vo=vo_mock, seg={"start_f": 0, "n": 90, "dur": 3.0}, word_events=evs,
        )
        # Engine chỉ thấy số (không còn dict word trong params); keyframe đổi `at.word` → `u` (không hỏng vị trí `at`)
        self.assertFalse(wordsync.has_word_at(spec.params))
        k1_u = spec.params["props"][0]["keys"][1]["u"]
        self.assertIsInstance(k1_u, float)
        self.assertGreater(k1_u, 0.1)
        self.assertNotIn("at", spec.params["props"][0]["keys"][1])
        self.assertTrue(any(e.get("sfx") == "pop" for e in evs))

        # Linter tĩnh bắt lỗi từ không có trong VO
        bad_sb = {
            "shots": [
                {
                    "id": "C01",
                    "vo": "Rubber that escaped.",
                    "code": {
                        "scene": "stage",
                        "params": {"props": [{"id": "t", "type": "tire", "keys": [{"at": {"word": "missing"}}]}]},
                    },
                }
            ]
        }
        iss = wordsync.lint_storyboard(bad_sb)
        self.assertTrue(any(i["level"] == "error" and "missing" in i["msg"] for i in iss))

    def test_weight_split_rendering_and_above_captions(self):
        from vidlib import textfx, textstyle
        from vidlib.common import H

        art_full = textstyle.render_weight_split([["that", "light"], ["escaped.", "bold"]], "cinema3d-night", 84)
        self.assertEqual(len(art_full.words), 2)
        self.assertEqual(art_full.text, "that escaped.")
        # Chỉ hiện từ đầu tiên (alpha = [1, 0]) phải khác ảnh hiện cả 2 từ
        art_one = textstyle.render_weight_split(
            [["that", "light"], ["escaped.", "bold"]], "cinema3d-night", 84, word_alphas=[1.0, 0.0],
        )
        self.assertEqual(art_full.img.size, art_one.img.size)  # giữ cùng kích thước → chữ không nhảy ngang!
        self.assertNotEqual(art_full.img.tobytes(), art_one.img.tobytes())

        # Đảm bảo weight_split bị giữ ngoài 30% đáy (vùng phụ đề)
        c = textfx._clamp_safe((540, H * 0.90), 400, 120, above_captions=True)
        self.assertLessEqual(c[1] + 60, H * 0.70 + 1)

    # ---- WP-5: close-up particles, instanced Rapier physics, vent_escape recipe ----
    def test_wp5_particles_physics_and_vent_recipe(self):
        with open(os.path.join(ROOT, "engines", "three", "props.js"), encoding="utf-8") as fh:
            props_js = fh.read()
        with open(os.path.join(ROOT, "engines", "three", "physics.js"), encoding="utf-8") as fh:
            phys_js = fh.read()
        for kind in ("dust_motes", "strands", "air_jet", "debris", "drip"):
            self.assertIn(f"kind === '{kind}'", props_js)
        self.assertIn("export function curlNoise3", props_js)
        self.assertIn("instTracks", phys_js)
        self.assertIn("Math.min(200", phys_js)
        # Không Math.random() trong phần code mới
        self.assertNotIn("Math.random(", _strip_js_comments(props_js))
        self.assertNotIn("Math.random(", _strip_js_comments(phys_js))

        with open(os.path.join(ROOT, "config", "metaphors.json"), encoding="utf-8") as fh:
            meta = json.load(fh)
        vent = next((m for m in meta["metaphors"] if m["id"] == "vent_escape"), None)
        self.assertIsNotNone(vent)
        self.assertTrue(vent.get("general"))
        self.assertTrue(vent.get("known_pitfalls"))
        self.assertTrue(vent.get("self_check"))

    # ---- WP-5a: long 55-60s profile, retention gate, multi-scene lint, dispose/memory ----
    def test_wp5a_long_profile_and_retention_gate(self):
        from vidlib import cinema_lint, retention
        from vidlib.common import channel

        profs = channel().get("duration_profiles") or {}
        self.assertIn("long", profs)
        self.assertEqual(profs["long"]["min_sec"], 50)
        self.assertEqual(profs["long"]["max_sec"], 62)

        # > 45 s thiếu length_profile + long_reason + re-hook → đỏ
        bad_long = {
            "language": "en",
            "shots": [{"id": f"C{i:02d}", "target_sec": 4.5, "vo": "Plain explanation step."} for i in range(1, 13)],
        }
        msg_bad, ok_bad = retention.long_gate_check(bad_long)
        self.assertFalse(ok_bad)
        self.assertIn("length_profile", msg_bad)
        self.assertIn("long_reason", msg_bad)

        # > 45 s đủ profile + lý do + re-hook mỗi ~15 s → đạt
        shots_ok = []
        for i in range(1, 13):
            vo = "But wait — here's the weird part!" if i in (4, 8, 11) else "Step explaining the mold pressure."
            shots_ok.append({"id": f"C{i:02d}", "target_sec": 4.6, "vo": vo})
        good_long = {
            "language": "en",
            "length_profile": "long",
            "long_reason": "Mechanism has 5 sequential stages requiring 55s.",
            "shots": shots_ok,
        }
        _, ok_good = retention.long_gate_check(good_long)
        self.assertTrue(ok_good)

        # Multi-scene lint [M1]-[M4]
        multi_bad = {
            "assets": {"A": ["tire", "bolt", "coin"], "C": ["bg_rock"]},
            "shots": [
                {"id": "C01", "mode": "code", "code": {"scene": "stage", "params": {
                    "set": "black", "light_rig": "rim_macro", "camera": {"move": "macro_slide", "lens": 85, "aperture": 2.4},
                    "props": [{"id": "bg_rock", "type": "rock", "detail": "macro"}]}}},
                {"id": "C02", "mode": "code", "code": {"scene": "stage", "params": {
                    "set": "black", "light_rig": "three_point",
                    "camera": {"move": "macro_slide", "lens": 85, "aperture": 2.4},
                    "props": [{"id": "t", "type": "tire", "detail": "macro"}]}}},
                {"id": "C03", "mode": "code", "code": {"scene": "stage", "params": {
                    "set": "lab", "light_rig": "product_soft", "camera": {"move": "push_in", "lens": 50}}}},
                {"id": "C04", "mode": "code", "code": {"scene": "stage", "params": {
                    "set": "street", "light_rig": "silhouette", "camera": {"move": "orbit_slow", "lens": 35}}}},
                {"id": "C05", "mode": "code", "code": {"scene": "stage", "params": {
                    "set": "meadow", "light_rig": "practical_night", "camera": {"move": "pull_out", "lens": 24}}}},
            ],
        }
        m_msgs = "\n".join(i["msg"] for i in cinema_lint.lint(multi_bad))
        self.assertIn("[M1]", m_msgs)  # > 3 sets
        self.assertIn("[M2]", m_msgs)  # C01->C02 same set+lens+move
        self.assertIn("[M3]", m_msgs)  # tier A > 2 and macro on tier C
        self.assertIn("[M4]", m_msgs)  # > 3 rigs & > 3 lenses

        with open(os.path.join(ROOT, "engines", "three", "main.js"), encoding="utf-8") as fh:
            main_js = fh.read()
        self.assertIn("window.disposeScene", main_js)
        self.assertIn("renderer.info.memory", main_js)
        self.assertIn("ANIMATIC", main_js)

    # ---- WP-5b: style motion block, --sample, 3x4 contact sheet ----
    def test_wp5b_style_motion_block_and_contact_sheet(self):
        from scripts import contact_sheet
        from vidlib import pipeline, styles, textstyle

        for sid in ("cinema3d-night", "toon3d-lab", "hud-black", "clay3d-black"):
            st = textstyle.load_style(sid)
            mo = st.get("motion") or {}
            for k in ("ease_family", "stagger_sec", "camera_pref", "default_light_rig", "bloom_fog", "accent_colors_max"):
                self.assertIn(k, mo, f"{sid}.motion thiếu {k}")
        md = styles.card_md("cinema3d-night")
        self.assertIn("motion", md)
        self.assertIn("rim_macro", md)
        self.assertEqual(pipeline.EXIT["animatic_check"], 13)
        self.assertEqual(pipeline.EXIT["sample_check"], 14)
        self.assertTrue(callable(contact_sheet.make_contact_sheet))

    # ---- WP-6: backlog vòng 27 (#1, #2, #4, #5, #6, #7) ----
    def test_wp6_backlog_fixes(self):
        import lib.motion as M
        from engines.html import rig2d
        from vidlib import motiongate, retention, tts, voices

        # (#1) rig actions & organs & x-ray skin tint
        with open(os.path.join(ROOT, "engines", "html", "rig2d.js"), encoding="utf-8") as fh:
            rig_js = fh.read()
        for act in ("crunch", "leg_ext", "plug_ears", "talk", "skate", "slip"):
            self.assertIn(f"'{act}'", rig_js)
        for org in ("skull", "inner_ear"):
            self.assertIn(f"'{org}'", rig_js)
        self.assertIsNone(rig2d.check("rig:athlete:crunch"))
        self.assertIsNone(rig2d.check("rig:athlete:skate"))

        # (#2) hook motion lint blocks standing character with active verb
        sb_still = {
            "language": "en",
            "shots": [{
                "id": "C01",
                "vo": "Why does an athlete slip on ice so easily?",
                "code": {"engine": "html", "scene": "scene", "params": {
                    "actors": [{"id": "a", "icon": "rig:athlete:idle"}],
                }},
            }],
        }
        msg, ok = retention.hook_motion_check(sb_still)
        self.assertFalse(ok)
        self.assertIn("slip", msg.lower())

        # (#4) spin_loop hold_at & rpm_keys
        d_hold = M.verb("spin_loop", 1.0, {"rpm": 60, "rpm_to": 120, "ramp": 2.0, "hold_at": 1.0})
        self.assertAlmostEqual(d_hold["rot"], -360.0, places=3)
        d_keys = M.verb("spin_loop", 2.0, {"rpm_keys": [[0, 60], [2, 120]]})
        self.assertAlmostEqual(d_keys["rot"], -1080.0, places=3)

        # (#5) Edge 0.3s pre-twist pause & 2.8 wps speed cap
        segs = [(0, [{"text": "Wait"}], "setup"), (1, [{"text": "Twist!"}], "twist")]
        self.assertGreaterEqual(tts._edge_gap({}, segs, 1), 0.3)
        with open(os.path.join(ROOT, "config", "voice.json"), encoding="utf-8") as fh:
            vc = json.load(fh)
        self.assertGreaterEqual(vc["edge_pause"]["before_twist"], 0.3)
        self.assertTrue(hasattr(voices, "tempo_for"))

        # (#7) motiongate yellow when < 10% rapid frames
        msg7, ok7 = motiongate.verdict({"rapid": 0.075, "still": 0.05})
        self.assertIsNone(ok7)
        self.assertIn("10%", msg7)


if __name__ == "__main__":
    unittest.main()
