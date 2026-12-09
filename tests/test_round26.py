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
            "title_hashtags": {"enabled": True, "count": 2, "max_total_chars": 80, "display": {"aiart": "AIArt"},
                               "generic": ["science", "tech"]}}
    base["title_hashtags"].update(over)
    return base


class TitleHashtags(unittest.TestCase):
    def _t(self, title, pool, override=None, **over):
        from vidlib import seo
        with mock.patch.object(seo, "_cfg", return_value=_cfg(**over)):
            return seo.title_hashtags(title, pool, override)

    def test_specific_tags_first_generic_last(self):
        t, tags = self._t("Why Does Toast Fall Butter Side Down?", ["physics", "science", "toast"])
        self.assertEqual(tags, ["Physics", "Toast"])                        # "science" chung chung → xuống cuối
        self.assertEqual(t, "Why Does Toast Fall Butter Side Down? #Physics #Toast")
        self.assertEqual(self._t("How Does Hail Form?", ["hail", "weather"])[1], ["Hail", "Weather"])   # tag theo chủ đề giữ
        self.assertEqual(self._t("X Title", ["tech", "science"])[1], ["Tech", "Science"])   # chỉ có tag chung → vẫn dùng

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
        self.assertEqual(yt["titles"][0], "Why Does Toast Fall Butter Side Down? #Physics #Toast")
        self.assertEqual(body["title"], yt["titles"][0])                     # upload dùng đúng tiêu đề đã ghép
        self.assertTrue(rows["tiêu đề 30–60 ký tự"])                         # kiểm SEO đo trên tiêu đề gốc
        self.assertIn("1. Why Does Toast Fall Butter Side Down? #Physics #Toast  _(search)_", text)
        self.assertTrue(text.startswith("# Why Does Toast Fall Butter Side Down?\n"))   # H1 = tiêu đề gốc

    def test_policy_counts_title_tags_and_flags_template_pairs(self):
        from vidlib import policy, seo
        me = _sb()
        hist = [(f"v{i}", _sb(titles=(f"Why Thing {i} Breaks Apart",))) for i in range(6)]
        with mock.patch.object(seo, "_cfg", return_value=_cfg()):
            out = policy.lint(me, None, hist)
            self.assertTrue(any(i["code"] == "template" for i in out))       # 6/6 video trước cùng #Physics #Toast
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


class ViewerReviewToolFixes(unittest.TestCase):
    """Vòng 26 — lỗi tầng tool mà người xem khó tính thấy lặp ở ≥ 2 video."""

    def _chip_sb(self):
        jav = "Journal of the American Veterinary Medical Association"
        return {"sources": [{"id": "S1", "publisher": jav, "year": 1987},
                            {"id": "S2", "publisher": "NOAA National Severe Storms Laboratory", "short": "NOAA NSSL"}],
                "claims": [{"id": "K1", "text": "a", "source": "S1", "status": "estimate"},
                           {"id": "K2", "text": "b", "source": "S2"}],
                "shots": [{"id": "C01", "claims": ["K1"]}, {"id": "C02", "claims": ["K1"]}, {"id": "C03", "claims": ["K2"]}]}

    def test_chip_once_per_source_short_and_never_cut_mid_word(self):
        import numpy as np
        from PIL import Image

        from vidlib import facts
        sb = self._chip_sb()
        c1 = facts.cite_for(sb, sb["shots"][0])
        self.assertEqual(c1, "Source: Journal of the American… (1987)")   # cắt ở ranh giới từ, không "est."
        self.assertEqual(facts.cite_for(sb, sb["shots"][2]), "Source: NOAA NSSL")   # `short` đi trước publisher
        chip = facts.CiteChip(sb, 1080, 1920)
        self.assertEqual(sorted(chip.first), ["C01", "C03"])                 # C02 trích lại cùng nguồn → không hiện lại
        black = Image.new("RGB", (1080, 1920))
        lit = lambda shot, i, n: np.asarray(chip.draw(black, shot, i, n)).max()   # noqa: E731
        self.assertEqual(lit(sb["shots"][0], 30, 200), 0)                    # hook: chờ hết câu mở đầu
        self.assertGreater(lit(sb["shots"][0], 100, 200), 150)
        self.assertEqual(lit(sb["shots"][2], 20 + chip.dur, 300), 0)         # chỉ ~2.6 s rồi tắt
        self.assertEqual(lit(sb["shots"][1], 40, 200), 0)

    def test_caps_keeps_units_in_python_and_js_lists_match(self):
        import re

        from vidlib import lang
        self.assertEqual(lang.caps("≈ 3 m tall"), "≈ 3 m TALL")
        self.assertEqual(lang.caps("+38 µs a day"), "+38 µs A DAY")
        self.assertEqual(lang.caps("10.23 MHz, 4th floor, 10 minutes"), "10.23 MHz, 4TH FLOOR, 10 MINUTES")
        with open(os.path.join("engines", "html", "core.js"), encoding="utf-8") as fh:
            js = re.search(r"const CASE_UNITS = \[(.*?)\];", fh.read(), re.S).group(1)
        self.assertEqual(re.findall(r"'([^']+)'", js), lang.CASE_UNITS)

    def test_glyph_safe_checks_non_ascii_letters(self):
        from vidlib.common import glyph_safe

        class Font:                                         # font giả: thiếu glyph trong `missing`
            def __init__(self, missing):
                self.missing = set(missing)

            def getmask(self, ch):
                return mock.Mock(getbbox=lambda: None if ch in self.missing else (0, 0, 1, 1))
        self.assertEqual(glyph_safe("38 Μs", Font({"Μ"})), "38 s")          # chữ ngoài ASCII cũng được kiểm glyph
        self.assertEqual(glyph_safe("38 μs", Font({"μ"})), "38 µs")         # mu Hy Lạp → dấu micro Latin-1
        self.assertEqual(glyph_safe("38 μs", Font({"μ", "µ"})), "38 us")    # cả hai thiếu → "u"

    def test_reels_and_youtube_drop_tiktok_only_tags(self):
        from vidlib import qareport
        sb = {"title": "T", "shots": [], "publish": {
            "youtube_shorts": {"titles": ["Why Muscles Shake"], "hashtags": ["workout", "gymtok"]},
            "tiktok": {"caption": "Why your arm shakes #gymtok #learnontiktok",
                       "hashtags": ["gymtok", "learnontiktok", "gym"]}}}
        seo = qareport.platform_seo(sb)
        self.assertNotIn("#gymtok", seo["instagram_reels"]["caption"])
        self.assertEqual(seo["instagram_reels"]["hashtags"], ["gym"])
        self.assertNotIn("gymtok", seo["youtube_shorts"]["hashtags"])
        self.assertIn("gymtok", seo["tiktok"]["hashtags"])

    def test_calm_spine_has_no_vertical_swipes(self):
        from vidlib import spine
        self.assertEqual(spine.CALM, ["pan_r", "pan_l"])           # chỉ lia ngang phẳng: không trượt dọc, không nghiêng sàn

    def test_srt_chunks_splits_clauses_evenly_without_orphans_or_unit_breaks(self):
        from vidlib import qareport
        ws = lambda s: [{"w": w, "start": i * 0.3, "end": i * 0.3 + 0.25} for i, w in enumerate(s.split())]  # noqa: E731
        got = [" ".join(x["w"] for x in c) for c in qareport.srt_chunks(
            ws("To spin all the way back, your table would need to be about three meters tall.")
        )]
        self.assertEqual(got[0], "To spin all the way back,")
        self.assertTrue(all(len(c.split()) >= 3 for c in got))     # không cụm mồ côi 1–2 từ
        self.assertTrue(any("three meters" in c for c in got))     # số + đơn vị đi cùng nhau

    def test_html_scene_validates_tremor_and_fx_sfx(self):
        from engines import html
        bad = {"actors": [{"id": "a", "icon": "rig:lifter:curl", "tremor": 12}],
               "fx": [{"kind": "burst", "u": 0.5, "sfx": "not_a_real_sfx"}]}
        errs = html._scene_errors(bad)
        self.assertTrue(any("tremor" in e for e in errs))
        self.assertTrue(any("not_a_real_sfx" in e for e in errs))
        ok = {"actors": [{"id": "a", "icon": "rig:lifter:curl", "tremor": 3, "keys": [{"u": 1, "tremor": 4}]}],
              "fx": [{"kind": "burst", "u": 0.5, "sfx": "thud", "kick": 0.5}]}
        self.assertEqual(html._scene_errors(ok), [])

    def test_cinema_lint_blocks_titled_html_card_in_measured_cinema(self):
        from vidlib import cinema_lint
        sb = {"style": "cinema3d-night", "shots": [
            {"id": "C02", "mode": "code", "code": {"engine": "html", "scene": "units", "params": {"title": "132 CATS"}}}
        ]}
        errs = [i for i in cinema_lint.lint(sb) if i["level"] == "error"]
        self.assertEqual(len(errs), 1)
        self.assertIn("D2/D8", errs[0]["msg"])

    def test_matched_loop_bridge_does_not_zoom_warp(self):
        from PIL import Image, ImageDraw

        from vidlib.render import apply_loop_bridge
        im = Image.new("RGB", (200, 200), (0, 0, 0))
        ImageDraw.Draw(im).rectangle([80, 80, 120, 120], fill=(240, 240, 240))
        out = apply_loop_bridge(im, im.copy(), 0.5)
        self.assertEqual(list(out.getdata()), list(im.getdata()))  # hai khung khớp nhau → hoà 1:1, không phình +12%/-6%

    def test_placed_info_layer_rejects_silently_ignored_keys(self):
        from engines import adapter
        p = {"props": [{"id": "st", "type": "hailstone"},
                       {"id": "vW", "type": "vector", "of": "st", "keys": [{"u": 0.5, "scale": 2.0}]},
                       {"id": "vU", "type": "vector", "of": "st", "keys": [{"u": 0.5, "value": 0.6, "opacity": 1}]},
                       {"id": "lb", "type": "lightlabel", "of": "st", "lines": ["a"],
                        "keys": [{"shot": "C2", "u": 0, "reveal": 1}]}]}
        errs = [e for e in adapter.stage_cinema_errors(p) if "không dùng khoá" in e]
        self.assertEqual(len(errs), 1)
        self.assertIn("'vW'", errs[0])
        self.assertIn("scale", errs[0])

    @unittest.skipUnless(__import__("shutil").which("node"), "cần node")
    def test_shake_frequency_never_above_quarter_fps(self):
        import json
        import subprocess
        code = ("import { play } from './lib/motion/motion.js';"
                "const it = [{ f: 0, verb: 'shake', dur: 2, args: { amp: 1, freq: 18 } }];"
                "const xs = []; for (let f = 0; f < 12; f++) xs.push(play(it, f, 60, 30).x);"
                "console.log(JSON.stringify(xs));")
        r = subprocess.run(["node", "--input-type=module", "-e", code], capture_output=True, text=True, encoding="utf-8",
                           cwd=os.path.dirname(os.path.dirname(os.path.abspath(__file__))), timeout=60)
        xs = json.loads(r.stdout)
        flips = sum(1 for a, b in zip(xs[1:], xs[2:]) if (a > 0) != (b > 0))
        self.assertLessEqual(flips, 6)                               # 7.5 Hz ở 30 fps: đổi chiều ≤ mỗi 2 frame

    def test_cover_without_image_blocks_the_gate(self):
        from vidlib import qagate, retention
        sb = {"thumbnail": {"variants": [{"id": "T1", "archetype": "big_number", "text": "600 MPH?"}]}, "shots": []}
        val, ok = retention.cover_image_check(sb, [{"id": "T1", "bg_vertical": "code"}])
        self.assertIs(ok, False)
        self.assertEqual(qagate.level("hook ↔ bìa có hình (không phải nền trống)", ok), "red")
        self.assertIs(retention.cover_image_check(sb, [{"id": "T1", "bg_vertical": "frame C05"}])[1], True)
        self.assertIsNone(retention.cover_image_check(sb, [])[1])

    def test_autocaptions_rebalances_trailing_single_word_orphan(self):
        from vidlib import autocaptions
        vo = {"lines": [{"words": [
            {"w": "thirty-eight", "start": 0.0, "end": 0.3},
            {"w": "microseconds", "start": 0.3, "end": 0.6},
            {"w": "fast,", "start": 0.6, "end": 0.9},
            {"w": "every", "start": 1.0, "end": 1.2},
            {"w": "day.", "start": 1.2, "end": 1.5},
        ]}]}
        ch = autocaptions.build_chunks(vo, max_words=4, max_chars=26)
        self.assertTrue(all(len(c["words"]) >= 2 for c in ch))

    def test_short_name_does_not_duplicate_year_and_strip_text_drops_lightlabels(self):
        from vidlib import facts, sbedit
        self.assertEqual(facts.short_name({"short": "Buchthal 1961", "year": 1961}), "Buchthal 1961")
        p = sbedit.strip_text({"props": [{"id": "d", "type": "raindrop"}, {"id": "lb", "type": "lightlabel"}]})
        self.assertEqual([x["id"] for x in p["props"]], ["d"])

    def test_burned_captions_share_srt_phrase_rules(self):
        from vidlib import autocaptions, lang
        line = ("But from that height, it only has time for about half a turn. "
                "A table is only about seventy-five centimeters tall.")
        vo = {"lines": [{"words": [{"w": w, "start": i * 0.3, "end": i * 0.3 + 0.25} for i, w in enumerate(line.split())]}]}
        got = [" ".join(x["w"] for x in c["words"]) for c in autocaptions.build_chunks(vo, max_words=3, max_chars=22)]
        self.assertFalse(any("." in c[:-1] for c in got))                       # không dính qua dấu chấm câu
        self.assertTrue(all(len(c.split()) >= 2 for c in got))                   # không mồ côi 1 từ
        self.assertTrue(any("seventy-five centimeters" in c for c in got))      # số + đơn vị đi cùng nhau
        self.assertFalse(any(c.split()[-1].lower() in ("a", "an", "the", "on", "of") for c in got))  # không kết bằng mạo từ
        self.assertTrue(lang.glue_break("on") and lang.glue_break("seventy-five") and not lang.glue_break("tall."))

    def test_encyclopedia_chip_has_no_access_year(self):
        from vidlib import facts
        self.assertEqual(facts.short_name({"publisher": "Wikipedia", "year": 2026, "kind": "encyclopedia"}), "Wikipedia")
        self.assertEqual(facts.short_name({"short": "JAVMA", "year": 1987, "kind": "journal"}), "JAVMA (1987)")

    def test_seo_stem_folds_final_e_on_both_sides(self):
        from vidlib import seo
        for a, b in (("muscle", "muscles"), ("shake", "shaking"), ("race", "races"), ("brain", "brains")):
            self.assertEqual(seo._stem(a), seo._stem(b), (a, b))
        self.assertTrue(seo.covers("muscle shaking", "Why Your Muscles Shake on the Last Reps"))
        self.assertFalse(seo.covers("muscle shaking", "Why Toast Falls Butter Side Down"))

    def test_scene_actor_sx_sy_validated_and_interpolated_in_js(self):
        from engines import html as eh
        act = lambda **k: {"actors": [{"id": "a", "icon": "dot", "keys": [{"u": 0, **k}]}]}   # noqa: E731
        self.assertFalse([e for e in eh.validate("scene", act(sx=0.14)) if "sx" in e])
        self.assertTrue([e for e in eh.validate("scene", act(sx=0)) if "sx" in e])
        self.assertTrue([e for e in eh.validate("scene", act(sy="flat")) if "sy" in e])
        js = open(os.path.join(os.path.dirname(eh.__file__), "beats.js"), encoding="utf-8").read()
        self.assertIn("'tremor', 'sx', 'sy']", js)                           # nội suy theo key như size/rot

    def test_cover_number_uses_style_warm_accent(self):
        from vidlib import thumbs
        self.assertEqual(thumbs.number_accent({"style_resolved": "sticker-explainer-black"}), "#FF5A36")
        self.assertIsNone(thumbs.number_accent({"style": "no-such-style"}))
        self.assertIsNone(thumbs.number_accent({}))

    def test_scene_fx_size_factor_validated_and_applied(self):
        from engines import html as eh
        fx = lambda s: {"actors": [{"id": "a", "icon": "dot"}], "fx": [{"kind": "smoke", "u": 0.5, "s": s}]}   # noqa: E731
        self.assertFalse([e for e in eh.validate("scene", fx(0.3)) if "fx[0].s" in e])
        self.assertTrue([e for e in eh.validate("scene", fx(0)) if "fx[0].s" in e])
        self.assertTrue([e for e in eh.validate("scene", fx("big")) if "fx[0].s" in e])
        js = open(os.path.join(os.path.dirname(eh.__file__), "beats.js"), encoding="utf-8").read()
        self.assertIn("const fs = Math.max(0.05, x.s ?? 1);", js)
        self.assertIn("* fs, alpha: 1 - t / 22", js)                          # khói/burst nhân hệ số cỡ

    def test_apartment_set_can_drop_the_opposite_row(self):
        from vidlib.common import ROOT
        js = open(os.path.join(ROOT, "engines", "three", "cinema.js"), encoding="utf-8").read()
        self.assertIn("if (o.opposite !== false) {", js)                     # mặc định giữ dãy đối diện

    def test_scene_label_fades_instead_of_truncating_when_camera_zooms(self):
        from engines import html as eh
        js = open(os.path.join(os.path.dirname(eh.__file__), "beats.js"), encoding="utf-8").read()
        self.assertIn("const k = c.k(uf(l.u ?? 0.2), 8, false) * (l.out", js)   # nhịp viết chữ không nhân kz
        self.assertIn("let fa = kz;", js)
        self.assertIn("g.globalAlpha *= Math.min(1, fa);", js)               # mờ bằng alpha, chữ vẫn đủ


if __name__ == "__main__":
    unittest.main()
