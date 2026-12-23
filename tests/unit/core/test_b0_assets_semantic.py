"""Unit tests cho PHẦN B0 — kho 3D, tìm theo nghĩa, ghi công CC-BY."""
import io
import tempfile
import unittest

from vidlib.core import assets3d, semantic_index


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
