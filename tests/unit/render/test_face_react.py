"""Unit tests for VIỆC 7 — face_react close-up human paper-cutout shot."""
import unittest

from vidlib.qa.checks.visual_craft import build_face_react_shot
from vidlib.render import codeshot


class TestFaceReact(unittest.TestCase):
    def test_build_face_react_clamps_duration_and_sets_card2d_cutout(self):
        sh = build_face_react_shot("C04R", draw="rig:casualf", expr="shock", dur=2.5, place="apartment_night")
        self.assertEqual(sh["shot_type"], "face_react")
        self.assertGreaterEqual(sh["target_sec"], 0.6)
        self.assertLessEqual(sh["target_sec"], 1.2)
        pr = sh["code"]["params"]["props"][0]
        self.assertEqual(pr["type"], "card2d")
        self.assertTrue(pr["face_zoom"])
        self.assertEqual(pr["expr"], "shock")
        self.assertGreater(pr["thickness"], 0)
        self.assertEqual(pr["look"], "cutout")

    def test_face_react_rejects_mannequin(self):
        with self.assertRaises(ValueError):
            build_face_react_shot("C04R", draw="mannequin")

    def test_codeshot_propagates_face_react_only_when_flag_enabled(self):
        sh = build_face_react_shot("C04R", draw="rig:casual", expr="angry", dur=0.8)
        sh_no_flag = dict(sh)
        sh_no_flag.pop("face_react", None)
        sh_no_flag["code"] = {
            "engine": "three", "scene": "stage",
            "params": {"set": "apartment_night", "props": sh["code"]["params"]["props"]},
        }
        spec_off = codeshot.spec_for(
            "projects/_tmp", {"face_react": False, "shots": [sh_no_flag]}, sh_no_flag, 24, "cinema3d-night"
        )
        self.assertNotIn("face_react", spec_off.params)
        spec_on = codeshot.spec_for(
            "projects/_tmp", {"face_react": True, "shots": [sh_no_flag]}, sh_no_flag, 24, "cinema3d-night"
        )
        self.assertTrue(spec_on.params.get("face_react"))


if __name__ == "__main__":
    unittest.main()
