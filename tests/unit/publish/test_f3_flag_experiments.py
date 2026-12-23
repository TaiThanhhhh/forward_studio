"""PHẦN F3 — production.json + so sánh cờ ↔ giữ chân (luật ≥ 5 video & ≥ 300 lượt xem mỗi nhóm)."""

import copy
import json
import os
import shutil
import tempfile
import unittest
from unittest import mock

from vidlib.common import ROOT
from vidlib.publish import analytics, experiments

FIX = os.path.join(ROOT, "tests", "fixtures", "f3_analytics_fixture.json")


def _fixture():
    with open(FIX, encoding="utf-8") as fh:
        return json.load(fh)


class TestProduction(unittest.TestCase):
    def test_record_fields_and_manual_cell_preserved(self):
        csb = {"narrative": "mystery", "story_film": True, "auto_beats": [{}, {}],
               "shots": [{"id": "C01", "beat": "hook", "segment_look": "film_day",
                          "code": {"params": {"camera": {"move": "hands_ecu"}}}}]}
        ms = {"story_film": False, "motion_director": True, "frame_fill": True, "render_budget": {}}
        qa_rows = [{"id": "static_share", "value": "16.5% (15/91 cặp)"}, {"id": "dead_air", "value": "28.6% (6.50s)"}]
        rec = experiments.production_record(csb, ms, qa_rows, {"C01": {"sec": 12.5}}, {"degradations": ["blur_3"]})
        self.assertEqual(rec["flags_on"], ["frame_fill", "motion_director", "story_film"])
        self.assertEqual(rec["segment_looks"], ["film_day"])
        self.assertEqual(rec["camera_moves"], ["hands_ecu"])
        self.assertEqual(rec["auto_beats"], 2)
        self.assertAlmostEqual(rec["static_share"], 0.165)
        self.assertAlmostEqual(rec["dead_air"], 0.286)
        self.assertEqual(rec["dead_air_sec"], 6.5)
        self.assertEqual(rec["render_sec"], 12.5)
        self.assertEqual(rec["degradations"], ["blur_3"])
        tmp = tempfile.mkdtemp()
        try:
            with open(os.path.join(tmp, "production.json"), "w", encoding="utf-8") as fh:
                json.dump({"studio_manual": {"viewed_vs_swiped_away_pct": 71.5}, "preview": {"ok": True}}, fh)
            experiments.write_production(tmp, rec)
            with open(os.path.join(tmp, "production.json"), encoding="utf-8") as fh:
                data = json.load(fh)
            self.assertEqual(data["studio_manual"]["viewed_vs_swiped_away_pct"], 71.5)
            self.assertTrue(data["preview"]["ok"])
            self.assertEqual(data["narrative"], "mystery")
        finally:
            shutil.rmtree(tmp)
        tmp = tempfile.mkdtemp()
        try:
            experiments.write_production(tmp, rec)
            with open(os.path.join(tmp, "production.json"), encoding="utf-8") as fh:
                self.assertIn("viewed_vs_swiped_away_pct", json.load(fh)["studio_manual"])
        finally:
            shutil.rmtree(tmp)

    def test_flag_off_by_default(self):
        self.assertFalse(experiments.enabled({}))
        self.assertTrue(experiments.enabled({"flag_experiments": True}, {}))


class TestCompare(unittest.TestCase):
    def test_conclusive_only_with_enough_samples(self):
        d = _fixture()
        res = experiments.compare(d["rows"], d["productions"])
        fl = res["features"]["story_film"]
        self.assertTrue(fl["conclusive"])
        self.assertEqual(fl["groups"]["bật"]["n"], 6)
        self.assertGreater(fl["groups"]["bật"]["avg_view_pct"], fl["groups"]["tắt"]["avg_view_pct"])
        self.assertIsNotNone(fl["groups"]["bật"]["viewed_vs_swiped_pct"])
        self.assertTrue(fl["groups"]["bật"]["drop_at"])
        self.assertFalse(res["features"]["punch_center"]["conclusive"])     # nhóm bật chỉ 3 video
        self.assertFalse(res["features"]["narrative"]["conclusive"])        # mystery chỉ 4 video
        self.assertFalse(res["features"]["motion_director"]["conclusive"])  # chỉ 1 nhóm

    def test_views_floor_hides_conclusion(self):
        d = _fixture()
        rows = copy.deepcopy(d["rows"])
        for r in rows:
            r["views"] = 40                                                  # 6 × 40 = 240 < 300
        res = experiments.compare(rows, d["productions"])
        self.assertFalse(res["features"]["story_film"]["conclusive"])
        md = experiments.compare_md(res)
        self.assertIn("Ẩn kết luận", md)
        self.assertIn("thiếu mẫu", md)

    def test_report_always_says_not_causal(self):
        d = _fixture()
        md = experiments.compare_md(experiments.compare(d["rows"], d["productions"]))
        self.assertIn("CHƯA PHẢI chứng minh nhân quả", md)
        self.assertIn("Gợi ý theo dõi", md)

    def test_storyboard_lessons(self):
        d = _fixture()
        txt = experiments.storyboard_lessons(d["rows"], d["productions"])
        lines = [ln for ln in txt.splitlines() if ln.startswith("- ")]
        self.assertGreaterEqual(len(lines), 3)
        self.assertLessEqual(len(lines), 5)
        self.assertIn("story_film", txt)
        self.assertIn("not proof", txt)
        self.assertEqual(experiments.storyboard_lessons(d["rows"][:3], d["productions"]), "")

    def test_cli_compare_on_fixture(self):
        tmp = tempfile.mkdtemp()
        try:
            with mock.patch.object(analytics, "REPORTS", tmp):
                rc = analytics.compare_main(FIX, log=lambda *_a: None)
            self.assertEqual(rc, 0)
            out = [f for f in os.listdir(tmp) if f.startswith("compare-")]
            self.assertEqual(len(out), 1)
        finally:
            shutil.rmtree(tmp)

    def test_brief_block_storyboard_level(self):
        with mock.patch.object(analytics, "latest", return_value={"rows": _fixture()["rows"]}), \
             mock.patch.object(experiments, "production_of", side_effect=lambda s: _fixture()["productions"].get(s)):
            txt = analytics.brief_block(level="storyboard")
        self.assertIn("STORYBOARD LESSONS", txt)
