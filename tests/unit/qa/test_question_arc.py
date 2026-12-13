"""Việc 2 (nhánh feat/question-arc) — Unit tests cho vòng câu hỏi, accent_reveal, ideas, narratives, SEO, analytics."""
import copy
import json
import os
import unittest

import numpy as np

from vidlib.core.common import ROOT
from vidlib.plan import ideas, narratives, storyboard
from vidlib.publish import analytics, seo
from vidlib.qa import qagate
from vidlib.qa.checks.question_arc import check_accent_reveal, check_question_arc
from vidlib.render import codeshot, hud

SAMPLE_PATH = os.path.join(ROOT, "tests", "fixtures", "storyboards", "sample_question_arc.json")


def _load_sample():
    with open(SAMPLE_PATH, encoding="utf-8") as fh:
        return json.load(fh)


def _sample_vo(q_end=2.2):
    return {"lines": [{"words": [{"w": "Why", "start": 0.0, "end": 0.3}, {"w": "pace?", "start": 1.8, "end": q_end}]}]}


class QuestionArcTests(unittest.TestCase):
    def test_valid_question_arc_storyboard_passes_green(self):
        sb = storyboard.normalize(_load_sample())
        errs, _ = storyboard.validate(sb)
        self.assertEqual(errs, [])
        ch = check_question_arc(sb, vo=_sample_vo(2.2))
        self.assertEqual(ch.id, "question_arc")
        self.assertEqual(ch.severity, "green")
        self.assertTrue(ch.ok)
        self.assertIn("question_arc", qagate.blocking())

    def test_early_answer_leak_in_shot2_text_fx_is_red(self):
        sb = _load_sample()
        sb["shots"][1]["text_fx"] = [{"text": "CARDIAC DRIFT STARTS", "at": 0.3, "dur": 2.0}]
        ch = check_question_arc(sb, vo=_sample_vo(2.2))
        self.assertEqual(ch.severity, "red")
        self.assertFalse(ch.ok)
        self.assertIn("C02.text_fx", ch.value)
        rows = qagate.classify([ch])
        self.assertEqual(rows[0]["level"], "red")

    def test_10s_gap_between_micro_loops_is_red(self):
        sb = _load_sample()
        # Bỏ C03 khỏi micro -> khoảng giữa C02 (t=2.4s) và C04 (t=14.0s) là 11.6s > 8s
        sb["question_arc"]["micro"] = [m for m in sb["question_arc"]["micro"] if m["shot"] != "C03"]
        ch = check_question_arc(sb, vo=_sample_vo(2.2))
        self.assertEqual(ch.severity, "red")
        self.assertFalse(ch.ok)
        self.assertIn("> 8s", ch.value)

    def test_missing_question_arc_is_yellow_for_legacy_storyboards(self):
        sb = copy.deepcopy(_load_sample())
        sb.pop("question_arc", None)
        ch = check_question_arc(sb, vo=_sample_vo(2.2))
        self.assertEqual(ch.severity, "yellow")
        self.assertIsNone(ch.ok)
        rows = qagate.classify([ch])
        self.assertEqual(rows[0]["level"], "yellow")

    def test_accent_reveal_with_synthetic_frames(self):
        # Màu accent #F2A33A -> BGR = (58, 163, 242)
        dark = np.zeros((100, 100, 3), dtype=np.uint8)
        ans_frame = dark.copy()
        ans_frame[20:60, 20:60] = (58, 163, 242)  # 16% diện tích màu accent

        ok_chk = check_accent_reveal([dark], [ans_frame], accent_hex="#F2A33A")
        self.assertEqual(ok_chk.id, "accent_reveal")
        self.assertEqual(ok_chk.severity, "green")
        self.assertTrue(ok_chk.ok)

        # Lộ màu accent trước shot đáp án -> vàng (chưa chặn)
        bad_chk = check_accent_reveal([ans_frame], [ans_frame], accent_hex="#F2A33A")
        self.assertEqual(bad_chk.severity, "yellow")
        self.assertIsNone(bad_chk.ok)
        self.assertEqual(qagate.classify([bad_chk])[0]["level"], "yellow")

    def test_codeshot_accent_on_and_question_hud_gating(self):
        sb = _load_sample()
        sp_before = codeshot.spec_for("projects/_tmp", sb, sb["shots"][1], 90, "cinema3d-night")
        sp_answer = codeshot.spec_for("projects/_tmp", sb, sb["shots"][4], 90, "cinema3d-night")
        self.assertFalse(sp_before.params["accent_on"])
        self.assertTrue(sp_answer.params["accent_on"])

        # Storyboard cũ không có question_arc -> không thêm accent_on
        legacy = copy.deepcopy(sb)
        legacy.pop("question_arc", None)
        sp_legacy = codeshot.spec_for("projects/_tmp", legacy, legacy["shots"][1], 90, "cinema3d-night")
        self.assertNotIn("accent_on", sp_legacy.params)

        # HUD câu hỏi trước đáp án -> role muted; tại đáp án -> role accent
        h_before = hud.question_hud_for_shot(sb, 1)
        h_answer = hud.question_hud_for_shot(sb, 4)
        self.assertEqual(h_before["mode"], "question")
        self.assertEqual(h_before["role"], "muted")
        self.assertEqual(h_answer["mode"], "answer")
        self.assertEqual(h_answer["role"], "accent")

    def test_narratives_ideas_seo_and_tiktok_manual_analytics(self):
        for nid in narratives.ids():
            blk = narratives.block(nid)
            self.assertIn("wrong_guess", blk, nid)
            self.assertIn("micro", blk, nid)
            self.assertIn("answer_shot", blk, nid)
        self.assertIn("0.3–0.5 s", narratives.get("rewind")["shape"])

        good_idea = {
            "title": "Why Your Heart Climbs on Easy Runs",
            "question": "Why does heart rate climb at flat pace?",
            "wrong_guess": "Legs run out of glycogen.",
            "answer": "Plasma volume drops and stroke volume falls.",
            "hook": "Your pace stays flat, yet your heart races faster.",
            "twist": "One cup of water early cuts the spike in half.",
            "visual": ["sweat drop", "heart gauge"],
            "truth": "True",
        }
        bad_idea = dict(good_idea)
        bad_idea.pop("wrong_guess")
        kept, dropped = ideas.filter_question_arc([good_idea, bad_idea])
        self.assertEqual(len(kept), 1)
        self.assertEqual(len(dropped), 1)
        self.assertTrue(ideas.validate({"ideas": [bad_idea] * 10}, require_question_arc=True))

        # SEO TikTok search_query check
        sb = _load_sample()
        chk_map = {k: ok for k, ok, _ in seo.checks(sb)}
        self.assertTrue(chk_map["TikTok search_query trong câu đầu & chữ 3s đầu"])

        # Analytics manual_stayed hỗ trợ platform="tiktok"
        vids = [{"slug": "why-easy-runs-make-your-heart-rate-climb"}]
        analytics.merge_manual_stayed(
            vids,
            {
                "why-easy-runs-make-your-heart-rate-climb": {
                    "platform": "tiktok", "avg_watch_s": 24.8, "full_watch_pct": 41.2,
                }
            },
            platform="tiktok",
        )
        self.assertEqual(vids[0]["platform"], "tiktok")
        self.assertEqual(vids[0]["avg_watch_s"], 24.8)
        self.assertEqual(vids[0]["full_watch_pct"], 41.2)


if __name__ == "__main__":
    unittest.main()
