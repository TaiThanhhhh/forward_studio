"""Unit tests for PHẦN B6: fixed 7-step asset resolver."""

import json
import os
import tempfile
import unittest

from vidlib.plan import asset_resolve


class TestB6AssetResolve(unittest.TestCase):
    def test_problematic_terms_never_return_wrong_models_or_none(self):
        flags = {"semantic_lookup": True, "scene_manifest": True, "asset_generate": False}
        checks = {
            "fire station": ("location_preset", None),
            "light bulb": ("hero", "bulb"),
            "person": ("attribute_character", "creature"),
            "rocket": ({"recipe", "recipe_cache", "card2d_fallback"}, None),
            "ribs": ("body", "body"),
            "drinks": ({"recipe", "recipe_cache", "library", "card2d_fallback"}, None),
            "lungs": ("body", "body"),
        }
        forbidden_models = {"candle", "rogue", "lander", "ribcage", "pitcher", "jar"}
        for term, (expected_src, expected_type) in checks.items():
            res = asset_resolve.resolve_name_quick(term, flags=flags)
            self.assertIsNotNone(res, term)
            self.assertNotIn(res.get("model"), forbidden_models, f"{term} got forbidden model {res}")
            self.assertNotIn(res.get("type"), {f"model:{x}" for x in forbidden_models}, f"{term} got {res}")
            if isinstance(expected_src, set):
                self.assertIn(res["source"], expected_src, f"{term}: {res}")
            else:
                self.assertEqual(res["source"], expected_src, f"{term}: {res}")
            if expected_type:
                self.assertEqual(res["type"], expected_type, f"{term}: {res}")

    def test_step_1_registry_reuse_requires_recurring_or_exact_description(self):
        with tempfile.TemporaryDirectory() as tmp:
            os.makedirs(os.path.join(tmp, "characters"), exist_ok=True)
            with open(os.path.join(tmp, "characters", "host.json"), "w", encoding="utf-8") as fh:
                json.dump({"recurring": True, "type": "creature", "params": {"species": "adult", "seed": 77}}, fh)
            os.makedirs(os.path.join(tmp, "objects"), exist_ok=True)
            with open(os.path.join(tmp, "objects", "mug.json"), "w", encoding="utf-8") as fh:
                json.dump({"recurring": False, "description": "red ceramic mug", "type": "recipe", "params": {"ok": 1}}, fh)

            r_host = asset_resolve.resolve_character({"id": "host", "species": "human"}, registry_dir=tmp)
            self.assertEqual(r_host["step"], 1)
            self.assertEqual(r_host["source"], "registry")

            r_mug_same = asset_resolve.resolve_object(
                {"id": "mug", "shape": "red ceramic mug", "size_m": 0.1}, registry_dir=tmp,
            )
            self.assertEqual(r_mug_same["step"], 1)

            r_mug_diff = asset_resolve.resolve_object(
                {"id": "mug", "shape": "blue glass cup", "size_m": 0.1}, registry_dir=tmp,
            )
            self.assertNotEqual(r_mug_diff["step"], 1)

    def test_step_7_card2d_fallback_emits_asset_fallback_flag(self):
        res = asset_resolve.resolve_object(
            {"id": "quantum_flux_tapestry", "shape": "abstract shimmering quantum tapestry", "size_m": 0.8},
            flags={"semantic_lookup": True, "asset_generate": False},
        )
        self.assertEqual(res["step"], 7)
        self.assertEqual(res["source"], "card2d_fallback")
        self.assertTrue(res["asset_fallback"])
        self.assertEqual(res["type"], "card2d")


if __name__ == "__main__":
    unittest.main()
