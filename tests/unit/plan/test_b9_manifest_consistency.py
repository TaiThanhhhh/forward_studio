"""Unit tests for PHẦN B9: manifest compilation consistency, drift QA, review sheet, and channel registry."""

import copy
import os
import tempfile
import unittest

from PIL import Image

from vidlib.plan import asset_resolve, manifest as manifest_mod, manifest_compile
from vidlib.qa.checks import manifest_qa


class TestB9ManifestConsistency(unittest.TestCase):
    def _sample_manifest(self):
        m = {
            "characters": [
                {
                    "id": "runner",
                    "species": "human",
                    "role": "marathon runner",
                    "height_m": 1.76,
                    "skin": "#d9a98b",
                    "hair": {"style": "short", "color": "#261c16"},
                    "outfit": [
                        {"slot": "top", "kind": "shirt", "color": "#2f6ea8", "bib_number": 42},
                        {"slot": "bottom", "kind": "shorts", "color": "#1a1f28"},
                    ],
                },
            ],
            "locations": [
                {"id": "park_track", "shell": "outdoor", "preset": "park_track"},
            ],
            "objects": [
                {"id": "lungs", "kind": "organ", "shape": "human lungs"},
                {"id": "mystic_loom", "shape": "quantum woven loom", "size_m": 0.9},
            ],
        }
        return asset_resolve.resolve_manifest(m)

    def test_three_shots_same_character_different_positions_keeps_identity_and_detects_drift(self):
        man = self._sample_manifest()
        sb = {
            "topic": "runner consistency",
            "shots": [
                {"id": "C01", "vo": "A runner starts.", "location": "loc:park_track",
                 "code": {"scene": "stage", "params": {"props": [{"ref": "char:runner", "at": [-1.2, 0, 0]}]}}},
                {"id": "C02", "vo": "The runner keeps running.", "location": "loc:park_track",
                 "code": {"scene": "stage", "params": {"props": [{"ref": "char:runner", "at": [0.0, 0, 0]}]}}},
                {"id": "C03", "vo": "The runner finishes.", "location": "loc:park_track",
                 "code": {"scene": "stage", "params": {"props": [{"ref": "char:runner", "at": [1.4, 0, 0]}]}}},
            ],
        }
        compiled = manifest_compile.compile_manifest_refs(copy.deepcopy(sb), man)
        seeds = [sh["code"]["params"]["props"][0]["seed"] for sh in compiled["shots"]]
        outfits = [sh["code"]["params"]["props"][0]["outfit"] for sh in compiled["shots"]]
        self.assertEqual(len(set(seeds)), 1)
        self.assertEqual(seeds[0], manifest_mod.seed_for_id("runner"))
        self.assertEqual(outfits[0], outfits[1])
        self.assertEqual(outfits[1], outfits[2])

        chk_ok = manifest_qa.check_manifest_drift(compiled, man)
        self.assertTrue(chk_ok.ok)
        self.assertEqual(chk_ok.severity, "green")

        # Sửa tay màu ở 1 shot → báo drift (VÀNG)
        compiled["shots"][1]["code"]["params"]["props"][0]["skin"] = "#442211"
        chk_drift = manifest_qa.check_manifest_drift(compiled, man)
        self.assertFalse(chk_drift.ok)
        self.assertEqual(chk_drift.severity, "yellow")

    def test_qa_fallback_species_location_coverage(self):
        man = self._sample_manifest()
        man["characters"].append({"id": "alien_crab", "species": "martian_crab"})
        man["locations"].append({"id": "weird_zone", "preset": "unknown_mars_dome"})
        asset_resolve.resolve_manifest(man)
        sb = {
            "shots": [
                {"id": "C01", "vo": "The runner breathes with lungs.", "code": {"params": {"props": [
                    {"id": "unlisted_thing", "type": "ball"},
                ]}}},
            ],
            "manifest_build": man["build"],
        }
        self.assertFalse(manifest_qa.check_asset_fallback(sb, man).ok)
        self.assertFalse(manifest_qa.check_species_approx(sb, man).ok)
        self.assertFalse(manifest_qa.check_location_approx(sb, man).ok)
        self.assertFalse(manifest_qa.check_manifest_coverage(sb, man).ok)

    def test_sheet_and_registry_approve_reuse(self):
        man = self._sample_manifest()
        with tempfile.TemporaryDirectory() as tmp:
            proj = os.path.join(tmp, "demo-slug")
            reg = os.path.join(tmp, "registry")
            os.makedirs(proj, exist_ok=True)
            manifest_mod.save_manifest(proj, man)
            out_jpg = os.path.join(tmp, "sheet.jpg")
            res = manifest_compile.render_manifest_sheet(proj, manifest=man, out_path=out_jpg, fast_only=True)
            self.assertTrue(os.path.exists(res))
            with Image.open(res) as im:
                self.assertGreater(im.width, 400)
                self.assertGreater(im.height, 400)

            saved = manifest_compile.approve_manifest_items(proj, ids=["runner"], recurring=True, registry_dir=reg)
            self.assertEqual(len(saved), 1)
            reused = asset_resolve.resolve_character({"id": "runner", "species": "human"}, registry_dir=reg)
            self.assertEqual(reused["step"], 1)
            self.assertEqual(reused["source"], "registry")


if __name__ == "__main__":
    unittest.main()
