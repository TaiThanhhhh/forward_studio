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
    def test_shorts_always_last_and_survives_override(self):
        from vidlib import seo
        title, tags = seo.title_hashtags("Why Do Cats Survive Falls?", ["Cats", "Science"])
        self.assertTrue(title.endswith("#Shorts"), title)
        self.assertEqual(tags[-1], "Shorts")
        self.assertEqual(seo.title_hashtags("Why Do Cats Survive Falls?", ["Cats"], [])[0],
                         "Why Do Cats Survive Falls? #Shorts")

    def test_topic_tags_dropped_before_shorts(self):
        from vidlib import seo
        long = "A" * 78
        title, tags = seo.title_hashtags(long, ["Cats", "Science"])
        self.assertEqual(tags, ["Shorts"])
        self.assertLessEqual(len(title), 100)

    def test_policy_ignores_shorts_in_repeat_pairs(self):
        from vidlib import policy
        sb = {"title": "Why Do Cats Survive Falls?", "publish": {"youtube_shorts": {"hashtags": ["Cats", "Science"]}}}
        self.assertNotIn("shorts", policy._title_tags(sb))


if __name__ == "__main__":
    unittest.main()
