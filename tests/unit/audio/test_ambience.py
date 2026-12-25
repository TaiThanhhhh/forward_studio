"""D-048 — tiếng hiện trường: chỉ có khi phim bật `soul`, bước chân đúng lúc chân chạm đất, tổng hợp tất định."""

import unittest

import numpy as np

from vidlib import mix as mixlib
from vidlib.audio import ambience

SR = 48000


def film(soul=True):
    shots = [
        {"id": s, "vo": v, "code": {"scene": "stage", "params": {"take": "T1"}}}
        for s, v in (("C01", "Run in the rain."), ("C02", "Then stop."))
    ]
    man = {
        "id": "man",
        "type": "belt_runner",
        "in": "road",
        "tracks": {"x": [{"shot": "C01", "u": 0, "v": 0}, {"shot": "C01", "u": 1, "v": 5.1}]},
    }
    take = {
        "props": [man],
        "scenes": {"road": {"env": {"kind": "street_rain"}}, "lab": {"env": {"kind": "tunnel", "sound": "rain_rig"}}},
        "cuts": [{"shot": "C01", "scene": "road"}, {"shot": "C02", "scene": "lab"}],
        "foley": [{"shot": "C01", "word": "rain", "name": "drip"}],
        **({"soul": True} if soul else {}),
    }
    tl = {
        "segments": [{"sid": "C01", "start_f": 0, "n": 61, "index": 0}, {"sid": "C02", "start_f": 61, "n": 30, "index": 1}]
    }
    return {"shots": shots, "takes": {"T1": take}}, tl


class TestAmbience(unittest.TestCase):
    def test_off_without_soul(self):
        self.assertIsNone(ambience.plan(*film(soul=False)))

    def test_steps_follow_the_feet(self):
        pl = ambience.plan(*film())
        self.assertEqual([b[2] for b in pl["beds"]], ["street_rain", "rain_rig"])
        steps = [h[0] for h in pl["hits"] if h[1] == "step_wet"]
        # 5,1 m trong 2 giây, mỗi bước 0,85 m → sáu lần chạm đất, cách nhau 1/3 giây; hết cảnh chạy thì hết tiếng chân
        self.assertAlmostEqual(np.diff(steps).mean(), 0.85 / 5.1 * 2, delta=0.02)
        self.assertLess(max(steps), 61 / 30 + 0.05)

    def test_word_sound_lands_on_the_word(self):
        drip = [h[0] for h in ambience.plan(*film())["hits"] if h[1] == "drip"]
        self.assertEqual(len(drip), 1)
        self.assertGreater(drip[0], 0.9)

    def test_render_is_deterministic_and_finite(self):
        pl = ambience.plan(*film())
        a, b = ambience.render(pl, 3 * SR, SR), ambience.render(pl, 3 * SR, SR)
        self.assertTrue(np.array_equal(a, b))
        self.assertTrue(np.isfinite(a).all())
        self.assertGreater(float(np.abs(a).max()), 0)

    def test_config_names_exist(self):
        cfg = ambience.config()
        for kind, q in cfg["places"].items():
            self.assertLessEqual(set(q["bed"]), set(ambience.LAYERS), kind)
            self.assertIn(q["step"], ambience.SOUNDS, kind)
        rng = np.random.default_rng(1)
        for name in ambience.SOUNDS:
            self.assertAlmostEqual(float(np.abs(ambience.sound(name, rng, SR)).max()), 1, places=2, msg=name)

    def test_mix_unchanged_without_ambience(self):
        rng = np.random.default_rng(2)
        voice, amb = (rng.uniform(-0.2, 0.2, (SR, 2)).astype(np.float32) for _ in range(2))
        plain, _ = mixlib.lock(voice, None, None, SR)
        self.assertTrue(np.array_equal(plain, voice))
        _, rep = mixlib.lock(voice, None, None, SR, ambience=amb)
        self.assertLess(rep["ambience_db_vs_voice"], -10)


if __name__ == "__main__":
    unittest.main()
