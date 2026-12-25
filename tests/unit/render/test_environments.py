"""D-041 — phông cảnh và sa bàn: danh bạ JS khớp config, storyboard trỏ tới nơi có thật, QA hiểu khung có phông."""

import json
import os
import re
import tempfile
import unittest

from PIL import Image

from engines import adapter
from vidlib.common import ROOT
from vidlib.plan.takes import in_scene, places, scene_errors, scene_of, shot_params
from vidlib.qa.checks import minimal
from vidlib.qa.retention import CONT_TYPES


def read(*parts):
    with open(os.path.join(ROOT, *parts), encoding="utf-8") as f:
        return f.read()


CFG = json.loads(read("config", "environments.json"))
INDEX = read("engines", "three", "env", "index.js")
PLACES = set(re.findall(r"(\w+)(?::\s*\w+)?", re.search(r"PLACES = \{(.*?)\}", INDEX)[1]))


class EnvironmentsTest(unittest.TestCase):
    def test_every_configured_place_exists_and_has_light(self):
        kinds = {k for k in CFG if k not in ("_doc", "defaults")}
        self.assertLessEqual(kinds, PLACES)
        for k in kinds:
            for part in ("fog", "hemi", "dof", "colors"):
                self.assertIn(part, CFG[k], f"{k}.{part}")

    def test_builders_use_known_places(self):
        used = set()
        for name in ("week_2026_12_29.py", "week_2027_01_05.py", "week_2027_01_12.py", "sample_minimal_studio.py"):
            used |= set(re.findall(r'"env": ?\{"kind": "(\w+)"|env=\{"kind": "(\w+)"', read("scripts", name)))
        used = {a or b for a, b in used}
        self.assertGreaterEqual(len(used), 7)
        self.assertLessEqual(used, set(CFG))

    def test_job_carries_environments_only_when_asked(self):
        def job(**params):
            with tempfile.TemporaryDirectory() as d:
                spec = adapter.ShotSpec(sid="C01", engine="three", scene="stage", params=params, frames=2, fps=30, width=108,
                                        height=192, style="minimal-studio", work=d)
                out = adapter.get("three").job(spec)
                if isinstance(out, dict):
                    return out
                with open(out, encoding="utf-8") as f:
                    return json.load(f)

        self.assertIn("museum", job(props=[], env={"kind": "museum"})["environments"])
        self.assertFalse(job(props=[]).get("environments"))

    def test_continuous_types_are_registered(self):
        reg = read("engines", "three", "props", "dioramas.js")
        for t in CONT_TYPES - {"water_molecules", "traffic_ring"}:
            self.assertIn(f"{t}:", reg)

    def test_no_readable_text_in_backgrounds(self):
        for f in ("kit.js", "crowd.js", "places_in.js", "places_out.js", "places_home.js", "places_far.js", "places_ice.js",
                  "places_street.js"):
            self.assertNotIn("fillText", read("engines", "three", "env", f), f)

    def test_qa_skips_empty_backdrop_rules_for_staged_shots(self):
        im = Image.effect_noise((540, 960), 90).convert("RGB")
        shots = [{"id": "C01", "code": {"params": {"take": "T1"}}}]
        ids = [{c.id for c in minimal.check_frames({"C01": im}, csb={"takes": {"T1": t}, "shots": shots})[0]}
               for t in ({}, {"env": {"kind": "gym"}})]
        self.assertLessEqual({"busy_set", "empty_space"}, ids[0])
        self.assertFalse({"busy_set", "empty_space", "halo_missing", "color_noise"} & ids[1])
        self.assertLessEqual({"subject_separation", "label_over_subject"}, ids[1])

    def test_builders_name_known_spots(self):
        for name in ("week_2026_12_29.py", "week_2027_01_05.py", "week_2027_01_12.py", "sample_minimal_studio.py"):
            for kind, spot in re.findall(r'"kind": "(\w+)", "spot": "(\w+)"', read("scripts", name)):
                self.assertIn(spot, CFG[kind]["spots"], f"{name}: {kind}")


def story():
    """Bốn cảnh: ngoài trời → trong nhà → ngoài trời (nối vòng về đầu)."""
    take = {
        "halo_of": "man",
        "scenes": {"yard": {"env": {"kind": "park"}}, "room": {"env": {"kind": "home"}, "halo_of": "cup"}},
        "cuts": [{"shot": "C01", "scene": "yard"}, {"shot": "C02", "scene": "room"}, {"shot": "C04", "scene": "yard"}],
        "props": [{"id": "man", "type": "mannequin", "in": "yard"}, {"id": "cup", "type": "mug", "in": "room"},
                  {"id": "note", "type": "label_chip", "in": ["yard", "room"]}, {"id": "dust", "type": "sphere"}],
        "flight": [{"shot": s, "u": u, "look": [0, 0, 0], "dist": 4} for s, u in
                   (("C01", 0), ("C02", 0), ("C03", 0.5), ("C04", 0), ("C04", 1))],
    }
    shots = [{"id": f"C0{i}", "code": {"scene": "stage", "params": {"take": "T1"}}} for i in range(1, 5)]
    return {"takes": {"T1": take}, "shots": shots}


class ScenesTest(unittest.TestCase):
    """Một video đi qua nhiều nơi: cắt cảnh ở ranh giới, vật nơi nào chỉ hiện ở nơi đó."""

    def setUp(self):
        self.sb = story()
        self.take, self.order = self.sb["takes"]["T1"], [s["id"] for s in self.sb["shots"]]

    def test_scene_runs(self):
        got = [scene_of(self.take, s, self.order) for s in self.order]
        self.assertEqual(got, [("yard", ["C01"]), ("room", ["C02", "C03"]), ("room", ["C02", "C03"]), ("yard", ["C04"])])

    def test_only_local_props_camera_and_backdrop(self):
        room = in_scene(self.take, "C03", self.order)
        self.assertEqual([p["id"] for p in room["props"]], ["cup", "note", "dust"])
        self.assertEqual({k["shot"] for k in room["flight"]}, {"C02", "C03"})
        self.assertEqual((room["env"]["kind"], room["halo_of"]), ("home", "cup"))
        self.assertNotIn("scenes", room)
        self.assertEqual(in_scene(self.take, "C04", self.order)["env"]["kind"], "park")
        self.assertIn("in", self.take["props"][0])                       # bản gốc không bị sửa

    def test_take_without_cuts_is_unchanged(self):
        take = {"env": {"kind": "gym"}, "props": [{"id": "a"}], "flight": [{"shot": "C01", "u": 0}]}
        self.assertEqual(in_scene(take, "C01", ["C01"]), take)

    def test_lint_and_qa_see_the_right_place(self):
        kinds = [shot_params(self.sb, s)["env"]["kind"] for s in self.sb["shots"]]
        self.assertEqual(kinds, ["park", "home", "home", "park"])
        self.assertEqual(minimal.staged_shots(self.sb), set(self.order))
        self.assertEqual(len(places(self.take)), 2)

    def test_bad_places_are_reported(self):
        self.assertEqual(scene_errors(self.sb), [])
        self.take["props"][0]["in"] = "attic"
        self.take["cuts"].append({"shot": "C03", "scene": "cellar"})
        self.take["flight"] = [k for k in self.take["flight"] if k["shot"] != "C04"]
        self.assertEqual(len(scene_errors(self.sb)), 3)

    def test_same_place_can_cut_too(self):
        self.take["cuts"].insert(2, {"shot": "C03", "scene": "room"})
        self.assertEqual(scene_of(self.take, "C03", self.order), ("room", ["C03"]))


if __name__ == "__main__":
    unittest.main()
