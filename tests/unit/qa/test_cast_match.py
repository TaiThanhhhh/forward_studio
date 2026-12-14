"""Unit tests for VIỆC 9 — cast_match QA, auto-apply, and 1901 fire station preset."""
import json
import os
import unittest

from vidlib.common import ROOT
from vidlib.plan import brief
from vidlib.qa import runner
from vidlib.qa.checks.visual_craft import apply_cast_match, check_cast_match


class TestCastMatch(unittest.TestCase):
    def _sb_1901(self):
        return {
            "topic": "Why a 1901 fire station lightbulb still burns",
            "title": "The 1901 Fire Station Bulb",
            "shots": [
                {
                    "id": "C01",
                    "vo": "In 1901, a firefighter hung a hand-blown bulb inside the Livermore fire station.",
                    "code": {
                        "engine": "three",
                        "scene": "stage",
                        "params": {
                            "set": "apartment_night",
                            "props": [
                                {"id": "guy", "type": "adult", "at": [-0.3, 0, 0]},
                                {"id": "bulb", "type": "bulb", "at": [0.2, 1.8, 0]},
                            ],
                        },
                    },
                }
            ],
        }

    def test_cast_roles_json_has_all_required_roles(self):
        with open(os.path.join(ROOT, "config", "cast_roles.json"), encoding="utf-8") as fh:
            cfg = json.load(fh)
        required = {
            "firefighter", "police", "doctor", "nurse", "scientist", "worker",
            "chef", "astronaut", "soldier", "pilot", "farmer", "reporter", "student", "elder",
        }
        self.assertTrue(required.issubset(set(cfg["roles"].keys())))
        self.assertIn("fire_station", cfg["places"])

    def test_1901_fire_station_flag_off_reports_yellow(self):
        chk = check_cast_match(self._sb_1901())
        self.assertEqual(chk.id, "cast_match")
        self.assertEqual(chk.severity, "yellow")
        self.assertIsNone(chk.ok)
        self.assertIn("firefighter", chk.detail)
        self.assertIn("fire_station", chk.detail)

    def test_1901_fire_station_flag_on_builds_firefighter_in_fire_station(self):
        fixed = apply_cast_match(self._sb_1901())
        p = fixed["shots"][0]["code"]["params"]
        self.assertEqual(p["set"], "fire_station")
        guy = p["props"][0]
        self.assertEqual(guy["role"], "firefighter")
        self.assertEqual(guy["era"], "1901")
        chk = check_cast_match(fixed)
        self.assertEqual(chk.severity, "green")
        self.assertTrue(chk.ok)

    def test_brief_cinema_help_reads_sets_and_roles_dynamically(self):
        txt = brief.cinema_help()
        self.assertIn("fire_station", txt)
        self.assertIn("workshop", txt)
        self.assertIn("firefighter", txt)

    def test_runner_resolves_cast_match_id(self):
        self.assertEqual(runner.resolve_id("nhân vật & bối cảnh (cast_match)"), "cast_match")


if __name__ == "__main__":
    unittest.main()
