"""Unit test & kiểm chứng cho PHẦN X (X1–X5 — Dứt điểm vụ thiếu đồ vật, ghép bừa)."""

import json
import os
import tempfile
import unittest
from unittest import mock

from vidlib.core import asset_ingest
from vidlib.pipeline import make as make_mod
from vidlib.plan import asset_resolve, recipe_llm, story_lint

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

    def test_x2_recipe_llm_generator_with_mock_llm_and_clip_retry(self):
        calls = []

        def fake_llm(prompt):
            calls.append(prompt)
            return json.dumps({
                "size_m": 0.25,
                "parts": [
                    {"name": "base", "k": "box", "size": [0.24, 0.08, 0.20],
                     "at": [0, 0.04, 0], "material": "steel_brushed"},
                    {"name": "plate", "k": "cylinder", "r": 0.10, "h": 0.03,
                     "at": [0, 0.09, 0], "material": "plastic_matte"},
                ],
            })

        clip_scores = [0.10, 0.32]
        gen = recipe_llm.make_generator(
            llm_fn=fake_llm,
            render_fn=lambda rec, angs: [b"img"] * len(angs),
            clip_fn=lambda imgs, txt: clip_scores.pop(0),
            clip_threshold=0.22,
        )
        rec = gen("kitchen scale", 0.25, [], 1)
        self.assertEqual(len(calls), 2)
        self.assertEqual(len(rec["parts"]), 2)

    def test_x3_generate_3d_asset_budget_zero_missing_key_and_meshy_mock(self):
        # 1. asset_generate bật + trần 0 → KHÔNG gọi API
        http_called = []
        r0 = asset_ingest.generate_3d_asset(
            "a vintage brass microscope", "microscope",
            budget_usd=0.0, flags={"asset_generate": True},
            http_fn=lambda *_a, **_kw: http_called.append(1),
        )
        self.assertFalse(r0["ok"])
        self.assertIn("budget_exceeded", r0["reason"])
        self.assertEqual(http_called, [])

        # 2. trần > 0 + thiếu MESHY_API_KEY → báo rõ, không lỗi TypeError
        with mock.patch.dict(os.environ, {"MESHY_API_KEY": ""}, clear=False):
            r_no_key = asset_ingest.generate_3d_asset(
                "a vintage brass microscope", "microscope",
                budget_usd=1.0, flags={"asset_generate": True},
            )
        self.assertFalse(r_no_key["ok"])
        self.assertEqual(r_no_key["reason"], "missing_MESHY_API_KEY")

        # 3. resolve_object truyền đủ slug không còn TypeError khi bật asset_generate + trần > 0
        with mock.patch.dict(os.environ, {"MESHY_API_KEY": ""}, clear=False):
            res_obj = asset_resolve.resolve_object(
                {"id": "quantum_flux_tapestry", "shape": "abstract quantum tapestry", "size_m": 0.8},
                flags={"semantic_lookup": True, "asset_generate": True, "max_usd_per_video": 1.0},
            )
            self.assertEqual(res_obj["step"], 7)

        # 4. Meshy v2 mock đầy đủ: create -> poll SUCCEEDED -> download GLB -> normalize -> pending_approve
        polls = [
            {"id": "task-123", "status": "PENDING"},
            {"id": "task-123", "status": "SUCCEEDED", "output": {"model_urls": {"glb": "https://assets.meshy.ai/m.glb"}}},
        ]

        def fake_http(method, url, api_key, body=None, timeout=60):
            if method == "POST":
                self.assertTrue(url.endswith("/openapi/v2/text-to-3d"))
                return {"id": "task-123", "status": "PENDING"}
            self.assertIn("/openapi/v2/tasks/task-123", url)
            return polls.pop(0)

        with tempfile.TemporaryDirectory() as tmp:
            fake_norm = {"ok": True, "dims": [0.2, 0.3, 0.2], "tris": 1200, "bbox": [[-0.1, 0, -0.1], [0.1, 0.3, 0.1]]}
            with mock.patch.dict(os.environ, {"MESHY_API_KEY": "test_key", "MESHY_TIER": "free"}, clear=False), \
                 mock.patch.object(asset_ingest.A, "LIB3D", tmp), \
                 mock.patch.object(asset_ingest.asset_norm, "normalize_to_glb", return_value=fake_norm), \
                 mock.patch.object(asset_ingest.A, "sha256_file", return_value="abc123"), \
                 mock.patch.object(asset_ingest, "_upsert_index") as mock_up:
                r_ok = asset_ingest.generate_3d_asset(
                    "a brass microscope", "brass_microscope",
                    budget_usd=1.0, flags={"asset_generate": True},
                    http_fn=fake_http, download_fn=lambda _u: b"glTF_BYTES",
                )
            self.assertTrue(r_ok["ok"], r_ok)
            self.assertEqual(r_ok["license"], "CC-BY-4.0")
            self.assertTrue(r_ok["pending_approve"])
            self.assertEqual(r_ok["cost_usd"], 0.25)
            mock_up.assert_called_once()

    def test_x4_x5_30_everyday_objects_dry_run_and_missing_report(self):
        fallbacks = 0
        rows = []
        for oid, shape, sz in EVERYDAY_30:
            res = asset_resolve.resolve_object(
                {"id": oid, "shape": shape, "name": shape, "size_m": sz},
                flags={"semantic_lookup": True, "asset_generate": False},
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
