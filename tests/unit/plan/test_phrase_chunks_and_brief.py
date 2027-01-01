"""Vòng 27 — nâng sàn chất lượng lên 7.5 (harsh-viewer): phụ đề, cầu nối vòng lặp, brief, linter, engine."""
import unittest


def _words(s):
    return [{"w": w, "start": i * 0.3, "end": i * 0.3 + 0.28} for i, w in enumerate(s.split())]


def _chunks(s, burnt=True):
    from vidlib import lang
    kw = (dict(max_words=3, max_chars=22, min_words=2, slack=1, stop_merge=False, min_sec=0.4) if burnt
          else dict(max_words=7, max_chars=42, min_words=3))
    return [" ".join(x["w"] for x in c) for c in lang.phrase_chunks(_words(s), **kw)]


class CaptionNumberBlocks(unittest.TestCase):
    def test_spelled_numbers_stay_whole(self):
        for burnt in (True, False):
            c = _chunks("Without air, a raindrop would fall two and a half miles and hit you at over six hundred "
                        "miles an hour.", burnt)
            self.assertTrue(any("two and a half miles" in x for x in c), c)
            self.assertTrue(any("six hundred miles an hour." in x for x in c), c)

    def test_ratio_and_approximator_stay_whole(self):
        c = _chunks("It only has time for about half a turn.")
        self.assertTrue(any("about half a turn." in x for x in c), c)
        c = _chunks("A study of one hundred thirty-two cats found nine in ten treated cats survived.", burnt=False)
        self.assertTrue(any("nine in ten" in x for x in c), c)

    def test_sentence_end_orphan_merges(self):
        c = _chunks("A normal table is only about seventy-five centimeters tall.")
        self.assertNotIn("tall.", c)

    def test_number_spans(self):
        from vidlib import lang
        w = _words("clocks gain thirty-eight microseconds a day in orbit")
        a, b = lang.number_spans(w)[0]
        self.assertEqual(" ".join(x["w"] for x in w[a:b]), "thirty-eight microseconds a day")


class LoopBridge(unittest.TestCase):
    def _img(self, x):
        from PIL import Image, ImageDraw
        im = Image.new("RGB", (180, 320), (5, 5, 8))
        ImageDraw.Draw(im).ellipse([x, 120, x + 60, 180], fill=(230, 230, 230))
        ImageDraw.Draw(im).rectangle([20, 250, 160, 262], fill=(200, 120, 40))
        return im

    def test_misaligned_end_never_double_exposes(self):
        import numpy as np

        from vidlib.render import apply_loop_bridge, loop_alignment
        end, first = self._img(10), self._img(110)
        self.assertLess(loop_alignment(end, first), 0.6)
        out = np.asarray(apply_loop_bridge(end, first, 0.5))
        # không có hình của frame 0 (hình tròn ở x 110–170) lẫn vào frame cuối
        self.assertLess(out[140:160, 125:155].mean(), 40)

    def test_aligned_end_blends(self):
        from vidlib.render import apply_loop_bridge, loop_alignment
        a = self._img(60)
        self.assertGreater(loop_alignment(a, a.copy()), 0.95)
        self.assertEqual(list(apply_loop_bridge(a, a.copy(), 0.5).getdata()), list(a.getdata()))


class TitleShortsTag(unittest.TestCase):
    """D-059: tiêu đề giữ một hashtag chủ đề, không còn #Shorts."""

    def test_one_topic_tag_and_no_shorts(self):
        from vidlib import seo
        title, tags = seo.title_hashtags("Why Do Cats Survive Falls?", ["Cats", "Shorts", "Science"])
        self.assertEqual(title, "Why Do Cats Survive Falls? #Cats")
        self.assertEqual(tags, ["Cats"])
        self.assertEqual(seo.title_hashtags("Why Do Cats Survive Falls?", ["Cats"], [])[0],
                         "Why Do Cats Survive Falls?")

    def test_films_of_the_old_plan_keep_their_titles(self):
        from vidlib import seo
        old = seo.title_always("how-figure-skaters-spin-so-fast-3d")
        title = seo.title_hashtags("How Do Skaters Spin?", ["Physics"], None, old)[0]
        self.assertEqual(title, "How Do Skaters Spin? #Physics #Shorts")
        self.assertEqual(seo.title_always("a-new-film-3d"), [])

    def test_long_title_is_never_cut_for_a_tag(self):
        from vidlib import seo
        long = "A" * 78
        title, tags = seo.title_hashtags(long, ["Cats", "Science"])
        self.assertLessEqual(len(tags), 1)
        self.assertTrue(title.startswith(long))
        self.assertLessEqual(len(title), 100)

    def test_policy_ignores_shorts_in_repeat_pairs(self):
        from vidlib import policy
        sb = {"title": "Why Do Cats Survive Falls?", "publish": {"youtube_shorts": {"hashtags": ["Cats", "Science"]}}}
        self.assertNotIn("shorts", policy._title_tags(sb))


class DeadAir(unittest.TestCase):
    def _sb(self, labels, actors=None):
        sh = [{"id": "C01", "mode": "code", "target_sec": 4.5, "vo": "x", "code": {"scene": "title", "params": {}}},
              {"id": "C02", "mode": "code", "target_sec": 5.0, "vo": "y",
               "code": {"scene": "scene", "params": {"actors": actors or [{"id": "a", "icon": "drop"}],
                                                      "labels": labels, "camera": [{"u": 0.5, "zoom": 2}]}}}]
        return {"shots": sh}

    def test_wall_gap_flagged_and_camera_ignored(self):
        from vidlib import retention
        gaps = retention.dead_air(self._sb([{"text": "a", "u": 0.05}]))
        self.assertTrue(gaps and gaps[0][0] == "C02" and gaps[0][3], gaps)

    def test_events_every_two_seconds_pass(self):
        from vidlib import retention
        lab = [{"text": str(i), "u": u} for i, u in enumerate((0.1, 0.35, 0.6, 0.85))]
        self.assertEqual(retention.dead_air(self._sb(lab)), [])

    def test_rig_action_counts_as_motion_until_freeze(self):
        from vidlib import retention
        act = [{"id": "l", "icon": "rig:lifter:curl"}]
        self.assertEqual(retention.dead_air(self._sb([], act)), [])
        act[0]["freeze"] = 0.2
        self.assertTrue(retention.dead_air(self._sb([], act)))

    def test_take_only_counts_keys_of_its_own_shot(self):
        from vidlib import retention
        sb = {"shots": [{"id": "C01", "mode": "code", "target_sec": 6, "vo": "x", "code": {"scene": "stage",
                                                                                         "params": {"take": "T1"}}}],
              "takes": {"T1": {"props": [{"id": "p", "keys": [{"shot": "C09", "u": 0.5}]}],
                               "camera": [{"shot": "C01", "u": 0.5}]}}}
        self.assertTrue(retention.dead_air(sb))


class VoiceBreath(unittest.TestCase):
    CFG = {"edge_tone": {"question": {"rate": -15}, "setup": {}, "twist": {}},
           "edge_pause": {"before_twist": 0.3, "after_question": 0.25}}
    LINES = [{"text": "Cats fell.", "beat": "setup"}, {"text": "They landed.", "beat": "setup"},
             {"text": "Who brings a cat to a vet?", "beat": "setup"}, {"text": "Only survivors.", "beat": "twist"}]

    def test_question_is_its_own_segment(self):
        from vidlib import tts
        segs = tts._tone_segments(self.LINES, self.CFG)
        self.assertEqual([s[2] for s in segs], ["setup", "question", "twist"])

    def test_gaps_after_question_and_before_twist(self):
        from vidlib import tts
        segs = tts._tone_segments(self.LINES, self.CFG)
        self.assertEqual(tts._edge_gap(self.CFG, segs, 0), 0.0)
        self.assertAlmostEqual(tts._edge_gap(self.CFG, segs, 2), 0.3)

    def test_hand_icon_and_drawn_hand_lint(self):
        import re
        with open("engines/html/icons.js", encoding="utf-8") as fh:
            src = fh.read()
        self.assertTrue(re.search(r"hand: \(\{ role, fingers = 4, mark_extra", src))
        from vidlib import retention
        rect = {"k": "rect", "w": 0.17, "h": 0.7}
        sb = {"shots": [{"id": "C1", "code": {"params": {"actors": [{"id": "h5", "icon": {"parts": [rect] * 5}}]}}}]}
        self.assertEqual(retention.drawn_hands(sb), [("C1", "h5")])


class CoverTopic(unittest.TestCase):
    def _sb(self, cover):
        return {"title": "How Fast Raindrops Fall", "shots": [{"id": "C01", "vo": "Rain with no air would hit at 600 mph."}],
                "publish": {"youtube_shorts": {"hashtags": ["Physics", "Rain"]}},
                "thumbnail": {"variants": [{"id": "T1", "text": cover}]}}

    def test_cover_needs_topic_word(self):
        from vidlib import retention
        self.assertEqual(retention.cover_topic(self._sb("x")), "Rain")
        self.assertFalse(retention.cover_check(self._sb("NO AIR 600 MPH?"))[1])
        self.assertTrue(retention.cover_check(self._sb("RAIN AT 600 MPH?"))[1])


class SpinRampAndChips(unittest.TestCase):
    """Vòng 27b: bánh xe tăng tốc đều, chip nguồn ưu tiên nguồn gốc, chấm brand tắt, switch spine."""

    def test_spin_ramp_integrates_speed(self):
        from lib.motion import verbs
        D = {}
        verbs._spin_loop(D, {}, 2.0, {"rpm": 60})
        self.assertAlmostEqual(D["rot"], -720.0)
        verbs._spin_loop(D, {}, 4.0, {"rpm": 0, "rpm_to": 60, "ramp": 4})
        self.assertAlmostEqual(D["rot"], -720.0)          # trung bình 30 rpm × 4 s = 2 vòng
        verbs._spin_loop(D, {}, 5.0, {"rpm": 0, "rpm_to": 60, "ramp": 4})
        self.assertAlmostEqual(D["rot"], -1080.0)         # thêm 1 s ở 60 rpm
        self.assertEqual(verbs.verb_errors([{"u": 0, "verb": "spin_loop", "args": {"rpm": 1, "rpm_to": 2, "ramp": 3}}]), [])

    def test_chip_prefers_primary_source(self):
        from vidlib import facts
        sb = {"sources": [{"id": "S1", "kind": "encyclopedia", "publisher": "Wikipedia", "url": "https://w", "title": "W"},
                          {"id": "S2", "kind": "journal", "short": "Klotz", "year": 2015, "url": "https://a", "title": "A"}],
              "claims": [{"id": "K1", "text": "x", "source": ["S1", "S2"], "status": "established"},
                         {"id": "K2", "text": "y", "source": ["S1"], "status": "established"}]}
        c1 = facts.cite_for(sb, {"claims": ["K1"]})
        self.assertIn("Klotz", c1)
        self.assertNotIn("Wikipedia", c1)
        self.assertIn("Wikipedia", facts.cite_for(sb, {"claims": ["K2"]}))   # chỉ có bách khoa → vẫn ghi

    def test_brand_dot_off_by_default(self):
        from vidlib import thumbs
        self.assertFalse(thumbs._brand_dot())

    def test_spine_switch_off(self):
        from vidlib import codeshot
        self.assertEqual(codeshot.spine_context({"spine": False, "shots": []}, {"segments": []}, "forward"), {})


if __name__ == "__main__":
    unittest.main()
