"""Unit tests for VIỆC 10 — inside_view cutaway, xray look, D1 auto void_ok, and inside_missing QA."""
import unittest

from vidlib.plan import cinema_lint, motionplan
from vidlib.qa import runner
from vidlib.qa.checks.visual_craft import apply_inside_view, check_inside_missing


class TestInsideView(unittest.TestCase):
    def _bulb_sb(self):
        return {
            "style": "cinema3d-night",
            "topic": "Why a 1901 lightbulb filament never burned out",
            "shots": [
                {
                    "id": "C01",
                    "target_sec": 3.0,
                    "vo": "Why does this 1901 lightbulb still glow inside?",
                    "code": {
                        "engine": "three",
                        "scene": "stage",
                        "params": {
                            "set": "fire_station",
                            "props": [{"id": "bulb1", "type": "bulb", "at": [0, 0.5, 0]}],
                        },
                    },
                },
                {
                    "id": "C02",
                    "target_sec": 4.0,
                    "vo": "Look inside at the thick carbon filament glowing gently.",
                    "code": {
                        "engine": "three",
                        "scene": "stage",
                        "params": {
                            "set": "black",
                            "props": [{"id": "bulb_inner", "type": "bulb", "at": [0, 0.5, 0]}],
                        },
                    },
                },
                {
                    "id": "C03",
                    "target_sec": 6.0,
                    "vo": "It runs at just four watts so the carbon barely evaporates.",
                    "code": {
                        "engine": "three",
                        "scene": "stage",
                        "params": {
                            "set": "fire_station",
                            "props": [{"id": "bulb3", "type": "bulb", "at": [0, 0.5, 0]}],
                        },
                    },
                },
            ],
        }

    def test_bulb_without_inside_view_reports_yellow(self):
        chk = check_inside_missing(self._bulb_sb())
        self.assertEqual(chk.id, "inside_missing")
        self.assertEqual(chk.severity, "yellow")
        self.assertIsNone(chk.ok)

    def test_bulb_with_inside_view_adds_cutaway_and_auto_void_ok(self):
        fixed = apply_inside_view(self._bulb_sb())
        c02_p = fixed["shots"][1]["code"]["params"]
        self.assertIn("cutaway", c02_p)
        self.assertEqual(c02_p["cutaway"]["of"], "bulb_inner")
        # QA inside_missing passes green
        chk = check_inside_missing(fixed)
        self.assertEqual(chk.severity, "green")
        self.assertTrue(chk.ok)
        # cinema_lint [D1] allows set='black' automatically when cutaway is present
        c02_p.pop("void_ok", None)
        issues = cinema_lint.lint(fixed)
        d1 = [i for i in issues if "[D1]" in i["msg"]]
        self.assertEqual(d1, [])

    def test_motionplan_counts_three_mechanism_only_with_inside_or_macro(self):
        sb_plain = {
            "style": "cinema3d-night",
            "shots": [
                {
                    "id": "C01",
                    "code": {
                        "engine": "three",
                        "scene": "stage",
                        "params": {"set": "fire_station", "props": [{"id": "b", "type": "box"}]},
                    },
                },
                {
                    "id": "C02",
                    "code": {
                        "engine": "three",
                        "scene": "stage",
                        "params": {
                            "set": "black",
                            "cutaway": {"of": "b", "plane": "z"},
                            "props": [{"id": "b", "type": "bulb"}],
                        },
                    },
                },
            ],
        }
        fp = motionplan.signature(sb_plain, "cinema3d-night")
        self.assertFalse(fp["shots"][0]["mechanism_shot"])
        self.assertTrue(fp["shots"][1]["mechanism_shot"])

    def test_runner_resolves_inside_missing_id(self):
        self.assertEqual(runner.resolve_id("cảnh nhìn bên trong (inside_missing)"), "inside_missing")


if __name__ == "__main__":
    unittest.main()
