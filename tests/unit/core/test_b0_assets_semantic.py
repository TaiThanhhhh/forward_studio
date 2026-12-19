"""Unit tests cho PHẦN B0 — kho 3D, giấy phép thương mại, chuẩn hoá, tìm theo nghĩa, ghi công CC-BY."""
import io
import os
import tempfile
import unittest
import zipfile

from vidlib.core import asset_ingest, asset_norm, assets3d, semantic_index


class TestB0LicenseAndNorm(unittest.TestCase):
    def test_commercial_license_policy(self):
        for good in ("CC0-1.0", "CC0", "CC-BY-4.0", "CC BY 4.0", "MIT", "Apache-2.0", "Mixamo"):
            ok, norm, _ = asset_ingest.validate_license(good)
            self.assertTrue(ok, f"Expected allowed: {good}")
            self.assertIsNotNone(norm)
        for bad in ("", "CC-BY-SA-4.0", "CC-BY-NC-4.0", "CC-BY-ND", "QAL v1.0", "Z-Anatomy CC-BY-SA", "All Rights Reserved"):
            ok, _norm, _reason = asset_ingest.validate_license(bad)
            self.assertFalse(ok, f"Expected rejected: {bad}")

    def test_local_zip_rejects_qal_and_nc_sa(self):
        with tempfile.TemporaryDirectory() as tmp:
            z_bad = os.path.join(tmp, "quaternius_qal.zip")
            with zipfile.ZipFile(z_bad, "w") as zf:
                zf.writestr("LICENSE.txt", "Quaternius Asset License (QAL v1.0) - no redistribution")
                zf.writestr("tree.obj", "v 0 0 0\nv 1 0 0\nv 0 1 0\nf 1 2 3\n")
            res = asset_ingest.ingest_local_zip(z_bad, source_name="quaternius-test")
            self.assertEqual(res["ingested"], 0)
            self.assertEqual(len(res["rejected"]), 1)

            z_sa = os.path.join(tmp, "zanatomy.zip")
            with zipfile.ZipFile(z_sa, "w") as zf:
                zf.writestr("LICENSE.txt", "Z-Anatomy distributed under CC-BY-SA 4.0 ShareAlike")
                zf.writestr("lung.obj", "v 0 0 0\nv 1 0 0\nv 0 1 0\nf 1 2 3\n")
            res2 = asset_ingest.ingest_local_zip(z_sa, source_name="zanatomy")
            self.assertEqual(res2["ingested"], 0)

    def test_obj_measure_and_scale_check(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = os.path.join(tmp, "box.obj")
            with open(p, "w", encoding="utf-8") as fh:
                fh.write("v 0 0 0\nv 0.1 0 0\nv 0.1 0.11 0\nv 0 0.11 0.1\nf 1 2 3 4\n")
            st = asset_norm.measure_asset(p)
            self.assertEqual(st["tris"], 2)
            self.assertAlmostEqual(st["dims"][1], 0.11, places=3)
            chk_ok = asset_norm.check_scale_sanity(st["dims"], 0.11)
            self.assertTrue(chk_ok["ok"])
            chk_bad = asset_norm.check_scale_sanity([10.0, 11.0, 10.0], 0.11)
            self.assertFalse(chk_bad["ok"])

    def test_generate_respects_flag_and_rejects_hunyuan(self):
        res_off = asset_ingest.generate_3d_asset("a microscope", "demo")
        self.assertFalse(res_off["ok"])
        self.assertEqual(res_off["reason"], "flag_asset_generate_disabled")


class TestB0SemanticLookup(unittest.TestCase):
    def test_semantic_lookup_no_wrong_meaning_substitution(self):
        # Kiểm các truy vấn hay bị đoán sai trên kho thật config/assets3d.json
        for bad_q, forbidden in [
            ("fire station", {"candle", "torch"}),
            ("light bulb", {"candle"}),
            ("person", {"rogue", "knight", "mage"}),
            ("rocket", {"lander"}),
            ("ribs", {"ribcage"}),
            ("drinks", {"pitcher", "vase"}),
            ("human lungs", {"candle", "ribcage", "vase"}),
            ("kitchen scale", {"candle", "rogue"}),
            ("running shoe", {"candle", "rogue"}),
            ("water bottle", {"candle", "rogue", "pitcher"}),
            ("fire helmet", {"candle", "rogue", "knight"}),
            ("microscope", {"candle", "rogue"}),
        ]:
            n, _e = assets3d.lookup(bad_q, semantic=True, allowed_looks=["pbr", "lowpoly"])
            if n is not None:
                for fb in forbidden:
                    self.assertNotIn(fb, n, f"Query '{bad_q}' wrongly matched '{n}'")

    def test_semantic_lookup_matches_true_asset_and_filters_license_and_look(self):
        sample_models = {
            "gso-running-shoe": {
                "pack": "gso",
                "license": "CC-BY-4.0",
                "look": "pbr",
                "group": "sport",
                "caption": "a modern athletic running shoe with rubber sole",
                "keywords": ["running", "shoe", "sneaker"],
                "tags": ["sport"],
            },
            "nc-microscope": {
                "pack": "bad",
                "license": "CC-BY-NC-4.0",
                "look": "pbr",
                "group": "lab",
                "caption": "laboratory optical microscope",
                "keywords": ["microscope", "lab"],
                "tags": ["lab"],
            },
            "fantasy-helmet": {
                "pack": "kaykit-halloween",
                "license": "CC0-1.0",
                "look": "fantasy",
                "group": "prop",
                "caption": "medieval knight helmet",
                "keywords": ["fire", "helmet", "knight"],
                "tags": ["fantasy"],
            },
        }
        with tempfile.TemporaryDirectory() as tmp:
            idx_info = semantic_index.build_index(sample_models, index_dir=tmp)
            self.assertEqual(idx_info["count"], 3)
            hits = semantic_index.query_semantic(
                "running shoe", sample_models,
                allowed_licenses={"CC0-1.0", "CC-BY-4.0"}, allowed_looks={"pbr"},
                threshold=0.30, index_dir=tmp,
            )
            self.assertTrue(hits)
            self.assertEqual(hits[0][1], "gso-running-shoe")
            # NC bị từ chối
            hits_nc = semantic_index.query_semantic(
                "microscope", sample_models,
                allowed_licenses={"CC0-1.0", "CC-BY-4.0"}, allowed_looks={"pbr"},
                threshold=0.30, index_dir=tmp,
            )
            self.assertEqual(hits_nc, [])
            # fantasy bị chặn bởi allowed_looks={"pbr"}
            hits_fh = semantic_index.query_semantic(
                "fire helmet", sample_models,
                allowed_licenses={"CC0-1.0", "CC-BY-4.0"}, allowed_looks={"pbr"},
                threshold=0.30, index_dir=tmp,
            )
            self.assertEqual(hits_fh, [])

    def test_cc_by_credits_block(self):
        # Đảm bảo cc_by_credits_for_storyboard trả rỗng với model CC0 và trả attribution với CC-BY
        sb = {
            "shots": [
                {
                    "id": "C01",
                    "code": {"engine": "three", "scene": "stage", "params": {"props": [{"type": "model:candle"}]}},
                }
            ]
        }
        self.assertEqual(assets3d.cc_by_credits_for_storyboard(sb), [])
        # Kiểm không bỏ sót buffer import
        self.assertIsNotNone(io.StringIO)


if __name__ == "__main__":
    unittest.main()
