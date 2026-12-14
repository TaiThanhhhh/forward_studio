"""Unit tests cho PHẦN B4 — Đồ vật mới dựng bằng công thức recipe JSON, kiểm tra và cache."""
import json
import subprocess
import tempfile
import unittest

from vidlib.common import ROOT
from vidlib.plan import recipe_check


class TestB4Recipe(unittest.TestCase):
    def test_check_recipe_catches_all_violations(self):
        unit_box = {"k": "box", "size": [0.1, 0.1, 0.1], "at": [0, 0, 0], "material": "plastic_matte"}
        too_many = {"size_m": 0.2, "parts": [unit_box] * 13}
        ok, errs = recipe_check.check_recipe(too_many, 0.2)
        self.assertFalse(ok)
        self.assertTrue(any("12" in e for e in errs))

        bad_mat = {
            "size_m": 0.2,
            "parts": [{"k": "box", "size": [0.2, 0.2, 0.2], "at": [0, 0, 0], "material": "unobtanium"}],
        }
        ok, errs = recipe_check.check_recipe(bad_mat, 0.2)
        self.assertFalse(ok)
        self.assertTrue(any("material" in e for e in errs))

        bad_sz = {
            "size_m": 0.2,
            "parts": [{"k": "box", "size": [0.6, 0.6, 0.6], "at": [0, 0, 0], "material": "plastic_matte"}],
        }
        ok, errs = recipe_check.check_recipe(bad_sz, 0.2)
        self.assertFalse(ok)
        self.assertTrue(any("30%" in e for e in errs))

        floating = {
            "size_m": 0.6,
            "parts": [
                {"k": "box", "size": [0.1, 0.1, 0.1], "at": [0, 0, 0], "material": "plastic_matte"},
                {"k": "box", "size": [0.1, 0.1, 0.1], "at": [0, 0.5, 0], "material": "plastic_matte"},
            ],
        }
        ok, errs = recipe_check.check_recipe(floating, 0.6)
        self.assertFalse(ok)
        self.assertTrue(any("lơ lửng" in e for e in errs))

    def test_retry_up_to_two_times_and_cache(self):
        with tempfile.TemporaryDirectory() as tmp:
            calls = []

            def flaky_gen(desc, sz, prev_errs, attempt):
                calls.append(attempt)
                if attempt < 2:
                    return {
                        "size_m": sz,
                        "parts": [{"k": "box", "size": [0.1, 0.1, 0.1], "at": [0, 0, 0], "material": "bad"}],
                    }
                return recipe_check.procedural_fallback_recipe(desc, size_m=sz)

            r1 = recipe_check.build_or_retry_recipe("honeycomb cluster", 0.14, generator_fn=flaky_gen, cache_dir=tmp)
            self.assertTrue(r1["ok"])
            self.assertEqual(calls, [0, 1, 2])
            self.assertEqual(r1["source"], "recipe")

            r2 = recipe_check.build_or_retry_recipe("honeycomb cluster", 0.14, generator_fn=flaky_gen, cache_dir=tmp)
            self.assertTrue(r2["ok"])
            self.assertEqual(r2["source"], "recipe_cache")
            self.assertEqual(len(calls), 3)

            def always_bad(*_a):
                return {"size_m": 0.2, "parts": []}

            r3 = recipe_check.build_or_retry_recipe("impossible shape", 0.2, generator_fn=always_bad, cache_dir=tmp)
            self.assertFalse(r3["ok"])
            self.assertEqual(r3["source"], "card2d_fallback")

    def test_three_recipe_builds_with_parts_inside_and_slots(self):
        rec = recipe_check.procedural_fallback_recipe("water bottle", size_m=0.24)
        ok, errs = recipe_check.check_recipe(rec, 0.24)
        self.assertTrue(ok, errs)
        script = f"""
import * as THREE from './vendor/three/three.module.js';
import {{ makeRecipeProp }} from './engines/three/recipe.js';
const world = new THREE.Group();
const mats = {{ plastic_matte: {{ color: '#4ea8de', roughness: 0.6 }}, water: {{ color: '#5cb8ff', roughness: 0.1 }} }};
const ctx = {{
  THREE, world,
  group: (pa = world) => {{ const g = new THREE.Group(); pa.add(g); return g; }},
  toon: (c) => new THREE.MeshStandardMaterial({{ color: c || '#cccccc' }}),
  C: (k) => k,
  job: {{ materials3d: mats }},
}};
const rec = {json.dumps(rec)};
const o = makeRecipeProp(ctx, {{ recipe: rec }});
o.set.inside_reveal(0.8);
console.log(JSON.stringify({{
  parts: Object.keys(o.parts).sort(),
  slots: Object.keys(o.slots).sort(),
}}));
"""
        r = subprocess.run(
            ["node", "--input-type=module", "-e", script],
            cwd=ROOT, capture_output=True, text=True, check=True,
        )
        out = json.loads(r.stdout.strip().splitlines()[-1])
        self.assertIn("body", out["parts"])
        self.assertIn("liquid", out["parts"])
        self.assertIn("top", out["slots"])


if __name__ == "__main__":
    unittest.main()
