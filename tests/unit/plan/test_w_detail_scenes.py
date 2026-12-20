"""Unit test cho PHẦN W (W1–W6 — Hình chi tiết kiểu tiểu cảnh, cờ detail_scenes)."""

import json
import os
import tempfile
import unittest

from engines import adapter, html
from vidlib.common import CONFIG_DIR, ROOT, load_json
from vidlib.core import motion_assets
from vidlib.plan import beat_director, story_lint, svg_gen


class TestPartWDetailScenes(unittest.TestCase):
    def test_w1_set_dressing_2d_config_and_single_icon_void_lint(self):
        cfg = load_json(os.path.join(CONFIG_DIR, "set_dressing_2d.json"), {})
        bds = cfg.get("backdrops") or {}
        for name in ("office", "street_night", "supermarket", "server_room", "bedroom_desk", "lab_bench",
                     "bathroom", "kitchen", "living_room", "clinic"):
            self.assertIn(name, bds, f"Thiếu backdrop 2D '{name}'")
            layers = bds[name].get("layers") or {}
            total_items = sum(len(layers.get(k) or []) for k in ("far", "mid", "near"))
            self.assertGreaterEqual(total_items, 6, f"Backdrop '{name}' cần ≥ 6 vật nền")
            self.assertTrue(bds[name].get("lights"), f"Backdrop '{name}' cần đèn có lý do")

        # Lint ĐỎ single_icon_on_void cho scene 1 icon trên nền trống, nhưng KHÔNG chặn hero_stat / counter
        sb = {
            "story_film": True,
            "detail_scenes": True,
            "shots": [
                {"id": "C01", "code": {"engine": "html", "scene": "scene", "params": {
                    "actors": [{"id": "a", "icon": "phone"}],
                }}},
                {"id": "C02", "code": {"engine": "html", "scene": "hero_stat", "params": {
                    "number": 90, "suffix": "%", "label": "Drop",
                }}},
                {"id": "C03", "code": {"engine": "html", "scene": "scene", "params": {
                    "backdrop": "server_room", "actors": [{"id": "s", "icon": "server"}],
                }}},
            ],
        }
        iss = story_lint.lint_single_icon_on_void(sb)
        wheres = [i["where"] for i in iss]
        self.assertIn("C01/single_icon_on_void", wheres)
        self.assertNotIn("C02/single_icon_on_void", wheres)
        self.assertNotIn("C03/single_icon_on_void", wheres)

    def test_w2_iso_diorama_in_three_engine(self):
        with open(os.path.join(ROOT, "engines", "three", "main.js"), encoding="utf-8") as fh:
            src = fh.read()
        self.assertIn("iso_diorama", src)
        self.assertIn("OrthographicCamera", src)
        self.assertIn("cutaway", src)

    def test_w3_six_layout_presets_and_new_html_beats(self):
        vg = load_json(os.path.join(CONFIG_DIR, "visual_grammar.json"), {})
        presets = vg.get("layout_presets") or {}
        for name in ("hook_ui", "metaphor_stage", "split_versus", "metric_counter", "flow_diagram", "checklist_tip"):
            self.assertIn(name, presets)
        self.assertIn("ui_mock", html.BEATS)
        self.assertIn("checklist", html.BEATS)
        self.assertIn("stack_tb", html.LAYOUTS["compare"])
        self.assertEqual(html.validate("ui_mock", {"headline": "Alert", "shell": "phone"}), [])
        self.assertEqual(html.validate("checklist", {"items": [{"text": "Step 1"}]}), [])

    def test_w4_w5_ambient_motion_and_card_finish_configs(self):
        amb = load_json(os.path.join(CONFIG_DIR, "ambient_motion.json"), {})
        self.assertEqual(amb.get("target_layer"), "background_only")
        self.assertTrue(amb.get("forbid_on_subject"))
        for k in ("clouds", "steam", "sun_dust", "light_sweep", "clock_hand",
                  "screen_flicker", "leaf_sway", "water_ripple"):
            self.assertIn(k, amb.get("allowed_kinds") or {})
        self.assertTrue(beat_director.ambient_counts_as_change([(0.0, 1.0)], max_still_sec=1.5))
        self.assertFalse(beat_director.ambient_counts_as_change([(0.0, 2.1)], max_still_sec=1.5))

        cf = load_json(os.path.join(CONFIG_DIR, "card_finish.json"), {})
        self.assertEqual(len(cf.get("shadows") or []), 3)
        self.assertTrue((cf.get("top_rim") or {}).get("enabled"))
        self.assertGreaterEqual((cf.get("texture") or {}).get("opacity", 0), 0.05)

        # Kiểm HtmlEngine.job tự đính _set_dressing_2d, ambient_motion và card_finish từ config
        with tempfile.TemporaryDirectory() as tmp:
            eng = adapter.HtmlEngine()
            spec = adapter.ShotSpec(
                sid="W01", engine="html", scene="scene",
                params={"backdrop": "server_room", "ambient": ["sun_dust"], "detail_scenes": True,
                        "actors": [{"id": "s", "icon": "server", "x": 0.5, "y": 0.5, "size": 120}]},
                frames=10, fps=30, width=1080, height=1920, style="cinema3d-night", work=tmp,
            )
            jp = eng.job(spec)
            job = load_json(jp, {})
            self.assertIn("_set_dressing_2d", job["params"])
            self.assertIn("ambient_motion", job)
            self.assertIn("card_finish", job)

    def test_w6_lottie_rive_license_gate_and_lookup_before_svg(self):
        self.assertTrue(motion_assets.validate_commercial_license("CC0-1.0")[0])
        self.assertTrue(motion_assets.validate_commercial_license("MIT")[0])
        self.assertFalse(motion_assets.validate_commercial_license("CC-BY-NC-4.0")[0])
        self.assertFalse(motion_assets.validate_commercial_license("unknown")[0])

        with tempfile.TemporaryDirectory() as tmp:
            lt_dir = os.path.join(tmp, "lottie")
            os.makedirs(lt_dir, exist_ok=True)
            f_ok = os.path.join(lt_dir, "button_click.json")
            with open(f_ok, "w", encoding="utf-8") as fh:
                json.dump({"v": "5.7.4"}, fh)
            ledger_p = os.path.join(tmp, "ledger.json")
            with open(ledger_p, "w", encoding="utf-8") as fh:
                json.dump({"assets": []}, fh)

            # Từ chối giấy phép NC
            bad = motion_assets.register_asset(
                "lottie", "bad_btn", f_ok, ["button"], "site", "CC-BY-NC", "anon",
                base_dir=lt_dir, ledger_path=ledger_p,
            )
            self.assertFalse(bad["ok"])

            # Chấp nhận CC0 và ghi vào ledger + index
            ok = motion_assets.register_asset(
                "lottie", "button_click", f_ok, ["button", "click", "tap"], "channel", "CC0-1.0", "owner",
                base_dir=lt_dir, ledger_path=ledger_p,
            )
            self.assertTrue(ok["ok"])
            led = load_json(ledger_p, {})
            self.assertTrue(any(a["id"] == "lottie:button_click" for a in led["assets"]))

            # svg_gen ưu tiên tìm thấy Lottie trước khi sinh SVG mới
            res = svg_gen.generate_or_retry_2d(
                "tap_button", "hand clicking button",
                registry_dir=os.path.join(tmp, "reg2d"),
                motion_base_dirs={"lottie": lt_dir, "rive": os.path.join(tmp, "rive")},
            )
            self.assertTrue(res["ok"])
            self.assertEqual(res["source"], "lottie_library")
            self.assertEqual(res["motion_asset"]["actor"]["colors"], "palette")


if __name__ == "__main__":
    unittest.main()
