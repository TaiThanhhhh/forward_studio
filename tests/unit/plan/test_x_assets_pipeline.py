"""Unit test & kiểm chứng cho PHẦN X (X1–X5 — Dứt điểm vụ thiếu đồ vật, ghép bừa)."""

import json
import os
import tempfile
import unittest

from vidlib.pipeline import make as make_mod
from vidlib.plan import asset_resolve, story_lint

EVERYDAY_30 = [
    ("kitchen_scale", "kitchen scale", 0.22),
    ("running_shoe", "running shoe", 0.30),
    ("water_bottle", "water bottle", 0.24),
    ("stethoscope", "stethoscope", 0.55),
    ("umbrella", "umbrella", 0.85),
    ("toothbrush", "toothbrush", 0.18),
    ("bicycle", "bicycle", 1.10),
    ("laptop", "laptop", 0.35),
    ("microwave", "microwave", 0.50),
    ("soap_bar", "soap bar", 0.10),
    ("smartphone", "smartphone", 0.15),
    ("light_bulb", "light bulb", 0.12),
    ("coffee_mug", "coffee mug", 0.11),
    ("frying_pan", "frying pan", 0.32),
    ("backpack", "backpack", 0.45),
    ("headphones", "headphones", 0.22),
    ("alarm_clock", "alarm clock", 0.14),
    ("magnifying_glass", "magnifying glass", 0.20),
    ("syringe", "syringe", 0.16),
    ("dumbbell", "dumbbell", 0.30),
    ("tennis_ball", "tennis ball", 0.07),
    ("book", "hardcover book", 0.24),
    ("eyeglasses", "eyeglasses", 0.15),
    ("battery", "AA battery", 0.08),
    ("thermometer", "thermometer", 0.20),
    ("ceramic_plate", "ceramic plate", 0.26),
    ("wooden_chair", "wooden chair", 0.90),
    ("coffee_table", "coffee table", 0.80),
    ("pencil", "wooden pencil", 0.18),
    ("scissors", "metal scissors", 0.18),
]


class TestPartXAssetsPipeline(unittest.TestCase):
    def test_x1_unresolved_type_and_primary_fallback_red_lint(self):
        prof = make_mod.load_profile("explainer_v2")
        self.assertTrue(prof.get("scene_manifest"))
        self.assertTrue(prof.get("semantic_lookup"))

        sb = {
            "story_film": True,
            "manifest_build": {
                "obj:bottle": {"step": 4, "source": "library", "type": "model:bottle-a-brown"},
                "obj:mystery": {"step": 7, "source": "card2d_fallback", "type": "card2d"},
            },
            "shots": [
                {"id": "C01", "code": {"engine": "three", "scene": "stage", "params": {
                    "props": [{"id": "rogue_prop", "type": "unknown_fuzzy_thing", "role": "hero"}],
                }}},
                {"id": "C02", "code": {"engine": "three", "scene": "stage", "params": {
                    "props": [{"id": "mystery", "manifest_ref": "obj:mystery", "type": "card2d", "role": "hero"}],
                }}},
            ],
        }
        iss = story_lint.lint_manifest_strict(sb)
        wheres = [i["where"] for i in iss]
        self.assertIn("C01/unresolved_type", wheres)
        self.assertIn("C02/primary_asset_fallback", wheres)

    def test_x4_x5_30_everyday_objects_dry_run_and_missing_report(self):
        fallbacks = 0
        rows = []
        for oid, shape, sz in EVERYDAY_30:
            res = asset_resolve.resolve_object(
                {"id": oid, "shape": shape, "name": shape, "size_m": sz},
                flags={"semantic_lookup": True},
            )
            rows.append((oid, res["step"], res["source"], res.get("model") or res.get("type")))
            if res["source"] == "card2d_fallback":
                fallbacks += 1
        self.assertLessEqual(fallbacks / len(EVERYDAY_30), 0.10, f"Quá 10% giấy cắt: {fallbacks}/{len(EVERYDAY_30)}")

        # Kiểm X5 missing_assets_report gom từ manifest.json
        with tempfile.TemporaryDirectory() as tmp:
            p1 = os.path.join(tmp, "proj-a")
            os.makedirs(p1)
            with open(os.path.join(p1, "manifest.json"), "w", encoding="utf-8") as fh:
                json.dump({
                    "objects": [{"id": "rare_orb", "shape": "rare glass orb"}],
                    "build": {"obj:rare_orb": {"step": 7, "source": "card2d_fallback"}},
                }, fh)
            rep = asset_resolve.missing_assets_report(last_n=10, projects_dir=tmp)
            self.assertEqual(rep["videos_checked"], 1)
            self.assertEqual(rep["items"][0]["ref"], "obj:rare_orb")


if __name__ == "__main__":
    unittest.main()
