"""Lỗi tìm thấy khi review tuần 27/12 (docs/WEEK27_REMAKE_MASTER_PROMPT.md §1.1).

R1 — analytics.project_meta không được chết khi dự án chưa có production.json (F3 chỉ ghi khi cờ bật).
R2 — nơi chốn chỉ bằng dữ liệu (config/locations/presets.json, B8) phải qua được bộ kiểm `stage`.
"""
import os
import shutil
import unittest
from unittest import mock

from engines import adapter
from vidlib.core.common import ROOT, save_json
from vidlib.publish import analytics


class TestProjectMetaWithoutProduction(unittest.TestCase):
    def setUp(self):
        self.tmp = os.path.join(ROOT, "projects", "_tmp_test_week27_r1")
        os.makedirs(self.tmp, exist_ok=True)
        save_json(os.path.join(self.tmp, "storyboard.json"),
                  {"topic": "t", "shots": [{"id": "C01", "vo": "Why does it climb?"}]})

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_missing_production_json_is_optional(self):
        with mock.patch.object(analytics, "PROJECTS", os.path.dirname(self.tmp)):
            meta = analytics.project_meta(os.path.basename(self.tmp))
        self.assertEqual(meta["hook"], "Why does it climb?")
        self.assertNotIn("production", meta)

    def test_present_production_json_is_attached(self):
        save_json(os.path.join(self.tmp, "production.json"), {"flags_on": ["visual_fix_a"]})
        with mock.patch.object(analytics, "PROJECTS", os.path.dirname(self.tmp)):
            meta = analytics.project_meta(os.path.basename(self.tmp))
        self.assertEqual(meta["production"]["flags_on"], ["visual_fix_a"])


class TestDataLocationSets(unittest.TestCase):
    def test_every_data_preset_is_a_valid_set(self):
        presets = adapter._load_location_presets()["presets"]
        sets = adapter.creature_vocab()["sets"]
        for name in presets:
            self.assertIn(name, sets, name)

    def test_stage_accepts_data_preset_and_still_rejects_unknown(self):
        self.assertEqual(adapter.stage_creature_errors({"set": "kitchen_counter"}), [])
        self.assertEqual(adapter.stage_creature_errors({"set": "inside_body"}), [])
        self.assertTrue(adapter.stage_creature_errors({"set": "no_such_place"}))

    def test_no_duplicate_set_names(self):
        sets = adapter.creature_vocab()["sets"]
        self.assertEqual(len(sets), len(set(sets)))


if __name__ == "__main__":
    unittest.main()
