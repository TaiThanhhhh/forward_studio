"""Unit tests for VIỆC 3 — place_layers & place_missing QA check."""
import unittest

from vidlib.qa import runner
from vidlib.render import codeshot


class TestPlaceLayers(unittest.TestCase):

    def test_codeshot_propagates_place_layers_only_when_enabled(self):
        shot = {"id": "C01", "beat": "hook", "place": "tabletop", "foreground": "left_edge",
                "code": {"engine": "three", "scene": "stage", "params": {"set": "black"}}}
        sb_off = {"place_layers": False, "shots": [shot]}
        spec_off = codeshot.spec_for("projects/_tmp", sb_off, shot, 30, "cinema3d-night")
        self.assertNotIn("place_layers", spec_off.params)
        sb_on = {"place_layers": True, "shots": [shot]}
        spec_on = codeshot.spec_for("projects/_tmp", sb_on, shot, 30, "cinema3d-night")
        self.assertTrue(spec_on.params.get("place_layers"))
        self.assertEqual(spec_on.params.get("place"), "tabletop")
        self.assertEqual(spec_on.params.get("foreground"), "left_edge")

    def test_runner_resolves_place_missing_id(self):
        self.assertEqual(runner.resolve_id("nơi chốn 3 lớp (place_missing)"), "place_missing")


if __name__ == "__main__":
    unittest.main()
