"""Unit tests cho PHẦN B2 — Manifest thế giới mô tả bằng thuộc tính."""
import os
import tempfile
import unittest

from vidlib.plan import brief, manifest


class TestB2Manifest(unittest.TestCase):
    def test_extract_side_stitch_manifest_has_organs_and_runner_attributes(self):
        vo = [
            "Why do runners get sharp side stitches right under the ribs?",
            "Even horseback riders get stitches barely breathing hard.",
            "Your lungs, diaphragm, and stomach slosh with water.",
            "Turns out the peritoneum abdominal lining gets irritated.",
        ]
        m = manifest.extract_from_vo("why do runners get side stitches", vo, "side-stitch-demo")
        errs, _warns = manifest.validate_manifest(m)
        self.assertEqual(errs, [])
        char_ids = {c["id"] for c in m["characters"]}
        self.assertIn("runner_main", char_ids)
        self.assertIn("horse_mount", char_ids)
        self.assertIn("horse_rider", char_ids)
        # Kiểm cơ quan được đánh dấu kind="organ"
        organs = {o["id"]: o for o in m["objects"] if o["kind"] == "organ"}
        for expected in ("lungs", "diaphragm", "stomach", "peritoneum", "ribs"):
            self.assertIn(expected, organs)
        # Kiểm location inside_body
        shells = {loc["shell"] for loc in m["locations"]}
        self.assertIn("inside_body", shells)
        self.assertIn("outdoor", shells)
        # Seed cố định theo id
        self.assertEqual(manifest.seed_for_id("runner_main"), manifest.seed_for_id("runner_main"))

    def test_extract_honeybee_manifest(self):
        vo = [
            "How do honeybees build perfect hexagon combs from warm wax?",
            "Inside the beehive each worker bee shapes circular cells that melt into hexagons.",
        ]
        m = manifest.extract_from_vo("how do honeybees build hexagon combs", vo, "honeybee-demo")
        errs, _ = manifest.validate_manifest(m)
        self.assertEqual(errs, [])
        self.assertTrue(any(c["species"] == "bee" for c in m["characters"]))
        self.assertTrue(any(o["id"] == "honeycomb_cell" for o in m["objects"]))
        self.assertTrue(any(loc["shell"] == "inside_object" for loc in m["locations"]))

    def test_brief_includes_manifest_refs(self):
        vo = ["Why do runners get side stitches?"]
        m = manifest.extract_from_vo("why do runners get side stitches", vo, "demo-brief")
        with tempfile.TemporaryDirectory() as tmp:
            manifest.save_manifest(tmp, m)
            self.assertTrue(os.path.isfile(manifest.manifest_path(tmp)))
            txt = brief.build("why do runners get side stitches", "demo-brief", proj=tmp)
            self.assertIn("WORLD MANIFEST", txt)
            self.assertIn("char:runner_main", txt)
            self.assertIn("loc:running_track", txt)


if __name__ == "__main__":
    unittest.main()
