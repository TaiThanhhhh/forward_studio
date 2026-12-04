"""Vòng 25 — Measured Cinema: luật ⚙ (vidlib/cinema_lint), take/clock (codeshot.take_shot), validate cảnh stage (adapter)."""

import unittest

from engines import adapter
from vidlib import cinema_lint, codeshot
from vidlib.common import StudioError


def sb_with(params, style="cinema3d-night", vo="Short line."):
    return {
        "style": style,
        "shots": [{"id": "C01", "mode": "code", "vo": vo, "code": {"engine": "three", "scene": "stage", "params": params}}],
    }


def msgs(issues, level=None):
    return [i["msg"] for i in issues if level is None or i["level"] == level]


class CinemaLintTest(unittest.TestCase):
    def test_floating_sign_is_error_in_direction_style(self):
        out = cinema_lint.lint(
            sb_with(
                {
                    "set": "apartment_night",
                    "props": [{"id": "s", "type": "sign", "text": "7 FLOORS"}],
                    "camera": [{"u": 0, "pos": [0, 1, 3], "look": [0, 1, 0]}],
                }
            )
        )
        self.assertTrue(any("[A5]" in m for m in msgs(out, "error")))

    def test_diegetic_sign_allowed(self):
        out = cinema_lint.lint(
            sb_with(
                {
                    "set": "apartment_night",
                    "props": [{"id": "s", "type": "sign", "text": "VET", "diegetic": True}],
                    "camera": [{"u": 0, "pos": [0, 1, 3], "look": [0, 1, 0]}],
                }
            )
        )
        self.assertFalse(any("[A5]" in m for m in msgs(out)))

    def test_old_style_only_warns(self):
        out = cinema_lint.lint(
            sb_with({"set": "black", "props": [{"id": "s", "type": "sign", "text": "X"}]}, style="lowpoly3d-black")
        )
        self.assertEqual(msgs(out, "error"), [])
        self.assertTrue(any("[A5]" in m for m in msgs(out, "warn")))

    def test_void_set_flagged(self):
        out = cinema_lint.lint(
            sb_with({"set": "black", "props": [], "camera": [{"u": 0, "pos": [0, 1, 3], "look": [0, 1, 0]}]})
        )
        self.assertTrue(any("[D1]" in m for m in msgs(out, "error")))
        ok = cinema_lint.lint(
            sb_with(
                {"set": "black", "void_ok": True, "props": [], "camera": [{"u": 0, "pos": [0, 1, 3], "look": [0, 1, 0]}]}
            )
        )
        self.assertFalse(any("[D1]" in m for m in msgs(ok)))

    def test_myth_once_and_not_at_start(self):
        twice = {
            "id": "t",
            "type": "raindrop",
            "shape": "tear",
            "truth": "myth",
            "visible": False,
            "keys": [{"u": 0.2, "visible": True}, {"u": 0.4, "visible": False}, {"u": 0.6, "visible": True}],
        }
        out = cinema_lint.lint(
            sb_with({"set": "rain_street", "props": [twice], "camera": [{"u": 0, "pos": [0, 1, 3], "look": [0, 1, 0]}]})
        )
        self.assertTrue(any("[A1]" in m and "lần" in m for m in msgs(out, "error")))
        start = {"id": "t", "type": "raindrop", "shape": "tear", "truth": "myth"}
        out = cinema_lint.lint(
            sb_with({"set": "rain_street", "props": [start], "camera": [{"u": 0, "pos": [0, 1, 3], "look": [0, 1, 0]}]})
        )
        self.assertTrue(any("[A1]" in m and "từ đầu" in m for m in msgs(out, "error")))

    def test_linear_fall_needs_physics(self):
        drop = {
            "id": "d",
            "type": "drop",
            "at": [0, 3, 0],
            "keys": [{"u": 0, "at": [0, 3, 0]}, {"u": 1, "at": [0, 0, 0], "ease": "linear"}],
        }
        out = cinema_lint.lint(
            sb_with({"set": "rain_street", "props": [drop], "camera": [{"u": 0, "pos": [0, 1, 3], "look": [0, 1, 0]}]})
        )
        self.assertTrue(any("[D3]" in m for m in msgs(out, "error")))
        drop2 = {**drop, "fall": {"u": 0, "v_t": 9}}
        out = cinema_lint.lint(
            sb_with({"set": "rain_street", "props": [drop2], "camera": [{"u": 0, "pos": [0, 1, 3], "look": [0, 1, 0]}]})
        )
        self.assertFalse(any("[D3]" in m for m in msgs(out)))

    def test_too_many_freezes(self):
        t = [
            {"u": 0.1, "rate": 0},
            {"u": 0.15, "rate": 1},
            {"u": 0.3, "rate": 0},
            {"u": 0.35, "rate": 1},
            {"u": 0.6, "rate": 0.05},
            {"u": 0.7, "rate": 1},
        ]
        out = cinema_lint.lint(
            sb_with(
                {"set": "rain_street", "props": [], "time": t, "camera": [{"u": 0, "pos": [0, 1, 3], "look": [0, 1, 0]}]}
            )
        )
        self.assertTrue(any("[B3]" in m for m in msgs(out, "error")))

    def test_hedge_words(self):
        vo = "It may fall. It might stop. It could land. Maybe not."
        out = cinema_lint.lint(sb_with({"set": "rain_street", "props": []}, vo=vo))
        self.assertTrue(any("[A2]" in m for m in msgs(out, "warn")))

    def test_take_params_are_linted_once(self):
        sb = {
            "style": "cinema3d-night",
            "takes": {"T1": {"set": "black", "props": [], "camera": [{"u": 0, "pos": [0, 1, 3], "look": [0, 1, 0]}]}},
            "shots": [
                {
                    "id": f"C0{i}",
                    "mode": "code",
                    "vo": "x.",
                    "code": {"engine": "three", "scene": "stage", "params": {"take": "T1"}},
                }
                for i in (1, 2)
            ],
        }
        out = cinema_lint.lint(sb)
        self.assertEqual(sum("[D1]" in m for m in msgs(out)), 1)


class TakeShotTest(unittest.TestCase):
    def sb(self):
        return {
            "takes": {"T1": {"set": "apartment_night", "props": [{"id": "cat", "type": "feline"}]}},
            "shots": [
                {"id": "C01", "code": {"scene": "stage", "params": {"take": "T1"}}},
                {"id": "C02", "code": {"engine": "html", "scene": "units", "params": {}}},
                {"id": "C03", "code": {"scene": "stage", "params": {"take": "T1", "dof": {"of": "cat", "cinf": 2}}}},
            ],
        }

    def test_clock_from_timeline(self):
        segs = {"C01": {"start_f": 0, "n": 90}, "C02": {"start_f": 90, "n": 144}, "C03": {"start_f": 234, "n": 112}}
        out = codeshot.take_shot(self.sb(), self.sb()["shots"][2], segs)
        p = out["code"]["params"]
        self.assertEqual(p["clock"]["offset"], 234)
        self.assertEqual(p["clock"]["total"], 346)
        self.assertEqual(p["clock"]["shots"]["C01"], [0, 90])
        self.assertEqual(p["set"], "apartment_night")
        self.assertEqual(p["dof"]["cinf"], 2)  # khoá riêng của shot ghi đè params chung
        self.assertNotIn("take", p)

    def test_non_take_shot_untouched(self):
        sh = {"id": "C02", "code": {"engine": "html", "scene": "units", "params": {}}}
        self.assertIs(codeshot.take_shot(self.sb(), sh, {"C02": {"start_f": 0, "n": 10}}), sh)

    def test_unknown_take(self):
        sh = {"id": "C01", "code": {"scene": "stage", "params": {"take": "TX"}}}
        with self.assertRaises(StudioError):
            codeshot.take_shot(self.sb(), sh, {"C01": {"start_f": 0, "n": 10}})


class StageCinemaValidateTest(unittest.TestCase):
    def test_refs_and_shapes(self):
        p = {
            "set": "apartment_night",
            "props": [{"id": "cat", "type": "feline", "truth": "ghost", "marey": {"n": 40}}],
            "camera": [{"u": 0, "follow": "dog"}, {"u": 1}],
            "twin": {"a": ["cat"], "b": ["nope"]},
            "time": [{"u": 0, "rate": -1}],
            "dof": {"of": "x"},
        }
        errs = adapter.validate_three("stage", p)
        joined = "\n".join(errs)
        for frag in ("truth", "marey", "camera.follow", "pos+look", "twin.b", "time", "dof.of"):
            self.assertIn(frag, joined)

    def test_new_sets_known(self):
        self.assertIn("apartment_night", adapter.cinema_sets())
        self.assertEqual(adapter.validate_three("stage", {"set": "rain_street", "props": []}), [])


if __name__ == "__main__":
    unittest.main()


class StyleVoPaceTest(unittest.TestCase):
    def test_cinema_style_reads_slower_with_breaths(self):
        from vidlib import voices
        from vidlib.common import channel

        vc = voices.vo_cfg({"style": "cinema3d-night"})
        self.assertLess(vc["target_wps"], channel()["vo"]["target_wps"])
        self.assertTrue(vc["pad_all_lines"])
        self.assertLess(vc["edge_rate_delta"], 0)
        self.assertEqual(voices.vo_cfg({"style": "lowpoly3d-black"})["target_wps"], channel()["vo"]["target_wps"])
        self.assertLess(voices.adaptive_speed(3.6, vc), voices.adaptive_speed(3.6))
