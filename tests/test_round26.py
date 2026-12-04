"""Vòng 26: báo cáo analytics (view trực tiếp trong khoảng trễ, % view từ hashtag, thí nghiệm hashtag, brief) và
1–2 hashtag ở cuối tiêu đề YouTube (ghép một lần trong qareport.platform_seo)."""
import os
import tempfile
import unittest
from unittest import mock

from tests.test_round24_growth import Analytics as _A24


def _sb(titles=("Why Does Toast Fall Butter Side Down?",), hashtags=("physics", "science", "toast"), **yt):
    return {"title": titles[0], "shots": [],
            "publish": {"youtube_shorts": {"titles": list(titles), "hashtags": list(hashtags), **yt}}}


def _cfg(**over):
    base = {"brand_blocklist": ["veritasium", "ted ed"],
            "title_hashtags": {"enabled": True, "count": 2, "max_total_chars": 80, "display": {"aiart": "AIArt"}}}
    base["title_hashtags"].update(over)
    return base


class TitleHashtags(unittest.TestCase):
    def _t(self, title, pool, override=None, **over):
        from vidlib import seo
        with mock.patch.object(seo, "_cfg", return_value=_cfg(**over)):
            return seo.title_hashtags(title, pool, override)

    def test_prefers_new_words_and_keeps_writer_order(self):
        t, tags = self._t("Why Does Toast Fall Butter Side Down?", ["physics", "science", "toast"])
        self.assertEqual(tags, ["Physics", "Science"])                      # "toast" đã có trong tiêu đề → xuống cuối
        self.assertEqual(t, "Why Does Toast Fall Butter Side Down? #Physics #Science")

    def test_display_case_and_camel_case_kept(self):
        _, tags = self._t("Why Can't AI Draw Hands?", ["aiart", "EverydayPhysics"])
        self.assertEqual(tags, ["AIArt", "EverydayPhysics"])

    def test_drops_tags_when_out_of_room_never_cuts_title(self):
        long = "A" * 70
        t, tags = self._t(long, ["physics", "science"], max_total_chars=80)
        self.assertEqual(tags, ["Physics"])                                  # 70 + 9 ≤ 80, thêm cái thứ hai thì vượt
        t, tags = self._t("B" * 79, ["physics"], max_total_chars=80)
        self.assertEqual((t, tags), ("B" * 79, []))
        _, tags = self._t("C" * 10, ["physics"], max_total_chars=500)       # trần API 100 vẫn giữ
        self.assertEqual(tags, ["Physics"])

    def test_sanitizes_dirty_brand_and_shorts_tags(self):
        pool = ["#shorts", "<script>", "two words", "1abc", "x", "veritasium", "TedEd", "Physics", "physics", "Rain"]
        _, tags = self._t("Rain Title", pool)
        self.assertEqual(tags, ["Physics", "Rain"])                         # chỉ còn tag hợp lệ, không trùng

    def test_override_disable_and_existing_hash(self):
        self.assertEqual(self._t("Hail Title", ["physics"], override=["Weather"])[1], ["Weather"])
        self.assertEqual(self._t("Hail Title", ["physics"], override=[]), ("Hail Title", []))
        self.assertEqual(self._t("Hail Title", ["physics"], override=False), ("Hail Title", []))
        self.assertEqual(self._t("Hail Title #Storm", ["physics"]), ("Hail Title #Storm", []))
        self.assertEqual(self._t("Hail Title", ["physics"], enabled=False), ("Hail Title", []))
        self.assertEqual(self._t("Hail Title", []), ("Hail Title", []))

    def test_platform_seo_is_the_single_composition_point(self):
        from vidlib import lean, qareport, seo, ytupload
        sb = _sb(titles=("Why Does Toast Fall Butter Side Down?", "Blame the Table, Not the Butter"),
                 title_angles=["search", "contrast"], description="Why toast lands butter side down. Sources: Matthews.")
        with mock.patch.object(seo, "_cfg", return_value=_cfg()), tempfile.TemporaryDirectory() as tmp:
            yt = qareport.platform_seo(sb)["youtube_shorts"]
            body = ytupload.build_payload(sb)["body"]["snippet"]
            rows = {lab: ok for lab, ok, _ in seo.checks(sb)}
            text = lean.post_md(tmp, sb)
        self.assertEqual(yt["base_titles"][0], "Why Does Toast Fall Butter Side Down?")
        self.assertEqual(yt["titles"][0], "Why Does Toast Fall Butter Side Down? #Physics #Science")
        self.assertEqual(body["title"], yt["titles"][0])                     # upload dùng đúng tiêu đề đã ghép
        self.assertTrue(rows["tiêu đề 30–60 ký tự"])                         # kiểm SEO đo trên tiêu đề gốc
        self.assertIn("1. Why Does Toast Fall Butter Side Down? #Physics #Science  _(search)_", text)
        self.assertTrue(text.startswith("# Why Does Toast Fall Butter Side Down?\n"))   # H1 = tiêu đề gốc

    def test_policy_counts_title_tags_and_flags_template_pairs(self):
        from vidlib import policy, seo
        me = _sb()
        hist = [(f"v{i}", _sb(titles=(f"Why Thing {i} Breaks Apart",))) for i in range(6)]
        with mock.patch.object(seo, "_cfg", return_value=_cfg()):
            out = policy.lint(me, None, hist)
            self.assertTrue(any(i["code"] == "template" for i in out))       # 6/6 video trước cùng #Physics #Science
            out = policy.lint(me, None, hist[:2])
            self.assertFalse(any(i["code"] == "template" for i in out))
            many = _sb(hashtags=[f"tag{i}" for i in range(14)] + ["physics"], title_hashtags=["Extra"])
            spam = [i for i in policy.lint(many, None, []) if i["code"] == "spam"]
        self.assertTrue(spam)                                                # 15 mô tả + 1 tiêu đề = 16 > 15


class AnalyticsRound26(unittest.TestCase):
    def _data(self):
        d = _A24("test_iso_duration")._data()
        d["videos"][0]["sources"].append({"insightTrafficSourceType": "HASHTAGS", "views": 100})
        d["videos"].append({"id": "new", "title": "Animating on Twos", "published": "2026-12-04T00:00:00Z",
                            "privacy": "public", "duration": 32, "stats": {"viewCount": 149, "likeCount": 2}})
        d["videos"].append({"id": "sched", "title": "Not Yet", "published": "2026-12-01T00:00:00Z",
                            "privacy": "private", "duration": 30, "stats": {"viewCount": 0}})
        return d

    def test_live_views_and_hashtag_column(self):
        from vidlib import analytics
        d = self._data()
        an = analytics.analyze(d)
        self.assertEqual([p["id"] for p in an["pending"]], ["new"])         # video riêng tư không vào
        self.assertEqual(an["pending"][0]["views"], 149)
        self.assertAlmostEqual(an["rows"][0]["hashtag_share"], round(100 / 600, 3))
        md = analytics.report_md(d, an)
        self.assertIn("149 ⚡", md)
        self.assertIn("| Hashtag |", md)
        self.assertEqual(len(an["rows"]), 4)                                 # gợi ý chỉ dựa trên video có Analytics

    def test_hashtag_experiment_advice_needs_both_groups(self):
        from vidlib import analytics
        d = self._data()
        an = analytics.analyze(d)
        self.assertFalse(any("Thí nghiệm hashtag" in a for a in an["advice"]))
        for v in d["videos"][:2]:
            v["title"] += " #Physics"
        an = analytics.analyze(d)
        self.assertTrue(any("Thí nghiệm hashtag" in a for a in an["advice"]))

    def test_title_match_ignores_hashtags(self):
        from vidlib import analytics
        self.assertEqual(analytics._norm("Why Toast Falls #Physics #Science"), analytics._norm("Why Toast Falls"))

    def test_brief_block_has_length_and_drop_lesson(self):
        from vidlib import analytics
        from vidlib.common import save_json
        d = self._data()
        an = analytics.analyze(d)
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(analytics, "REPORTS", tmp):
            save_json(os.path.join(tmp, "analytics-2026-12-05.json"), {**d, "rows": an["rows"]})
            b = analytics.brief_block()
        self.assertIn("40 s", b)
        self.assertIn("Viewers leave most around second", b)


class BoardCaptionsFile(unittest.TestCase):
    """Smoke vòng 26: dict VO mang mảng âm thanh numpy → render board ghi captions.json phải chỉ lấy mốc từ."""

    def test_render_full_writes_only_word_timings(self):
        import json

        import numpy as np

        from engines.board import render as brender

        class Stop(Exception):
            pass

        vo = {"audio": np.zeros((4, 2), dtype="float32"), "sr": 48000, "lines": [{"text": "hi", "words": []}]}
        with (tempfile.TemporaryDirectory() as tmp,
              mock.patch.object(brender, "load", return_value={"frames": 30}),
              mock.patch.object(brender.subprocess, "Popen", side_effect=Stop)):
            with self.assertRaises(Stop):
                brender.render_full("b.json", os.path.join(tmp, "v.mp4"), workers=1,
                                    captions={"vo": vo, "preset": "studio_clean", "style": "x"})
            with open(os.path.join(tmp, "_parts", "captions.json"), encoding="utf-8") as fh:
                got = json.load(fh)
        self.assertEqual(got, {"vo": {"lines": vo["lines"]}, "preset": "studio_clean", "style": "x"})


if __name__ == "__main__":
    unittest.main()
