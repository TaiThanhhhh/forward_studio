"""Unit tests cho PHẦN G — Bản đồ địa lý geo_map (G1), transition_plus (G2), camera_momentum (G3)."""

import os
import unittest

import numpy as np
from PIL import Image

from engines import html
from vidlib.common import ROOT
from vidlib.plan import camera_momentum, transitions
from vidlib.render import fx


class TestPartGBlueprint(unittest.TestCase):
    def test_g1_geo_map_vendor_and_beat_schema(self):
        self.assertIn("geo_map", html.BEATS)
        self.assertTrue(os.path.isfile(os.path.join(ROOT, "vendor", "geo", "d3-geo.esm.js")))
        self.assertTrue(os.path.isfile(os.path.join(ROOT, "vendor", "geo", "ne_110m_countries.geojson")))
        self.assertTrue(os.path.isfile(os.path.join(ROOT, "vendor", "geo", "SOURCES.json")))
        demo_params = {
            "projection": "morph",
            "center_from": [-74.0, 40.7],
            "center_to": [139.7, 35.7],
            "routes": [{"from": [-74.0, 40.7], "to": [139.7, 35.7], "u0": 0.1, "u1": 0.85}],
            "pins": [{"at": [139.7, 35.7], "label": "Tokyo", "u": 0.5}],
        }
        self.assertEqual(html.validate("geo_map", demo_params), [])

    def test_g2_light_leak_whip_long_ca_and_guard_flashes(self):
        a = Image.new("RGB", (320, 568), (18, 28, 48))
        b = Image.new("RGB", (320, 568), (40, 24, 32))
        leak = fx.transition(b, a, "light_leak", 3)
        self.assertEqual(leak.size, b.size)
        # Dải lóe ấm tăng kênh đỏ/vàng rõ ở giữa transition
        self.assertGreater(float(np.asarray(leak, float)[..., 0].mean()), float(np.asarray(a, float)[..., 0].mean()))

        whip = fx.transition(b, a, "whip_long", 4)
        self.assertEqual(whip.size, b.size)
        # CA tắt khi shift_px = 0 (máy đứng yên)
        arr = np.asarray(a)
        self.assertTrue(np.array_equal(fx._apply_ca(arr, 0), arr))

        # Luật transition_plus + guard_flashes: tối đa 1 light_leak mỗi 10 giây
        sb = {
            "transition_plus": True,
            "shots": [
                {"id": "C01", "vo": "Start in New York.", "location": "nyc", "duration": 3.0},
                {"id": "C02", "vo": "Two hours later we arrive.", "location": "nyc", "duration": 3.0},
                {"id": "C03", "vo": "Meanwhile in Tokyo.", "location": "tokyo", "duration": 3.0},
                {"id": "C04", "vo": "Next day in London.", "location": "london", "duration": 3.0},
            ],
        }
        transitions.apply_transition_rules(sb, flags={"transition_plus": True})
        self.assertEqual(sb["shots"][1]["transition_in"], "light_leak")
        # C02→C03 cách nhau chỉ 3s (< 10s) nên light_leak thứ 2 bị hạ xuống whip_long
        self.assertEqual(sb["shots"][2]["transition_in"], "whip_long")

    def test_g3_camera_momentum_velocity_continuity_and_cut_jump_preserved(self):
        sb = {
            "camera_momentum": True,
            "shots": [
                {"id": "C01", "location": "lab", "duration": 2.0, "code": {"engine": "three", "params": {
                    "camera": [{"u": 0.0, "pos": [0, 1.5, 4.0], "look": [0, 1.0, 0]},
                               {"u": 1.0, "pos": [0, 1.5, 3.0], "look": [0, 1.0, 0]}],
                    "props": [{"id": "hero", "type": "coin", "at": [0, 0.8, 0]}],
                }}},
                {"id": "C02", "location": "lab", "duration": 2.0, "transition_in": "cut",
                 "code": {"engine": "three", "params": {
                    "camera": {"move": "push_in"},
                    "props": [{"id": "hero", "type": "coin", "at": [0, 0.8, 0]}],
                }}},
                {"id": "C03", "location": "street", "duration": 2.0, "transition_in": "cut",
                 "code": {"engine": "three", "params": {
                    "camera": {"move": "push_in"},
                    "props": [{"id": "hero", "type": "coin", "at": [0, 0.8, 0]}],
                }}},
            ],
        }
        camera_momentum.apply_camera_momentum(sb, fps=30, carry_frames=10)
        cc2 = sb["shots"][1]["code"]["params"].get("camera_carry")
        self.assertIsNotNone(cc2)
        self.assertAlmostEqual(cc2["v_pos"][2], -0.5, places=3)
        # Khác nơi chốn → KHÔNG áp camera_carry
        self.assertNotIn("camera_carry", sb["shots"][2]["code"]["params"])

        # Tại frame 0: độ dời = 0 (không làm tăng cut_jump), vận tốc = v0 (liền mạch không khựng)
        dx0, v0 = camera_momentum.eval_critically_damped_carry(cc2["v_pos"], 0, carry_frames=10, fps=30)
        dx10, v10 = camera_momentum.eval_critically_damped_carry(cc2["v_pos"], 10, carry_frames=10, fps=30)
        self.assertEqual(dx0, [0.0, 0.0, 0.0])
        self.assertAlmostEqual(v0[2], cc2["v_pos"][2], places=4)
        self.assertEqual(dx10, [0.0, 0.0, 0.0])
        self.assertEqual(v10, [0.0, 0.0, 0.0])
        self.assertTrue(transitions.check_cut_jump(sb).ok)


if __name__ == "__main__":
    unittest.main()
