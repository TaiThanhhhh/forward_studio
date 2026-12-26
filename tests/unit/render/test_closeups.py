"""D-051 — cận cảnh cắt vào đúng cụm từ: cửa sổ khung, chép khung, tự chọn theo lời đọc, QA không coi điểm cắt là giật."""
import os
import tempfile
import unittest
from unittest import mock

import numpy as np

from vidlib.common import StudioError
from vidlib.qa.checks import jitter
from vidlib.render import closeups as C


def _lib(root, **clips):
    for name, n in clips.items():
        os.makedirs(os.path.join(root, name))
        for f in range(n):
            with open(os.path.join(root, name, f"f{f:04d}.jpg"), "wb") as fh:
                fh.write(f"{name}{f}".encode())


class Closeups(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.root = t.name
        _lib(self.root, heart=75, brain=75)
        p = mock.patch.object(C, "LIB", self.root)
        p.start()
        self.addCleanup(p.stop)

    def test_windows_snap_to_shot_edges_and_never_overlap(self):
        items = [{"clip": "heart", "from": {"shot": "C02", "u": 0.02}, "to": {"shot": "C02", "u": 0.5}},
                 {"clip": "brain", "from": {"shot": "C02", "u": 0.45}, "to": {"shot": "C02", "u": 0.97}},
                 {"clip": "brain", "from": {"shot": "C03", "u": 0.1}, "to": {"shot": "C03", "u": 0.9}}]
        w = C.windows(items, "C02", 100)
        self.assertEqual([(x["clip"], x["a"], x["b"]) for x in w], [("heart", 0, 51), ("brain", 51, 100)])

    def test_missing_clip_is_an_error_not_a_blank(self):
        with self.assertRaises(StudioError):
            C.fill({"params": {"closeups": [{"clip": "spleen", "a": 0, "b": 60, "v": "x", "at": 0}]}}, self.root, [0])

    def test_fill_copies_only_the_window_and_slows_long_ones(self):
        out = os.path.join(self.root, "_out")
        os.makedirs(out)
        C.fill({"params": {"closeups": [{"clip": "heart", "a": 10, "b": 100, "v": "x", "at": 0}]}}, out, list(range(120)))
        self.assertEqual(sorted(os.listdir(out))[0], "f0010.jpg")
        self.assertEqual(len(os.listdir(out)), 90)
        with open(os.path.join(out, "f0099.jpg"), "rb") as fh:
            self.assertEqual(fh.read(), b"heart74")

    def test_needed_counts_frames_from_the_voice_marks(self):
        work = os.path.join(self.root, "_work")
        os.makedirs(work)
        with open(os.path.join(work, "timeline.json"), "w", encoding="utf-8") as fh:
            fh.write('{"segments": [{"sid": "C01", "start_f": 0, "n": 60}]}')
        sb = {"shots": [{"id": "C01", "vo": "your heart is racing"}], "takes": {"T1": {"closeups": [
            {"clip": "heart", "at": 10, "from": {"shot": "C01", "word": "heart"},
             "to": {"shot": "C01", "word": "racing", "edge": "end"}}]}}}
        k = C.needed(sb, work)["heart"]
        self.assertTrue(40 <= k <= 72, k)
        sb["takes"]["T1"]["closeups"][0]["at"] = 60
        self.assertEqual(C.needed(sb, work)["heart"], C.FULL)

    def test_plan_matches_phrases_and_leaves_hook_and_ending_in_the_scene(self):
        cfg = {"clips": {"heart": {"words": "your heart"}, "brain": {"words": "your brain"}}}
        sb = {"slug": "x", "takes": {"T1": {"props": []}}, "shots": [
            {"id": "C01", "vo": "Your heart is loud."}, {"id": "C02", "vo": "So less of it gets back to your heart."},
            {"id": "C03", "vo": "It is your brain."}]}
        with mock.patch.object(C, "config", return_value=cfg):
            got = C.plan(sb)
        self.assertEqual([(c["clip"], c["from"]["shot"]) for c in got], [("heart", "C02")])
        self.assertEqual(got[0]["to"], {"shot": "C02", "word": "heart", "nth": 1, "edge": "end"})

    def test_jitter_ignores_phrase_cuts_but_still_sees_real_jumps(self):
        d = np.full(60, 1.0, np.float32)
        d[29] = 90
        seg = {"sid": "C02", "start_f": 0, "n": 60}
        self.assertEqual(jitter.measure(d, [seg])["spikes"], 1)
        self.assertEqual(jitter.measure(d, [{**seg, "cut_frames": [30]}])["spikes"], 0)
        d[45] = 90
        self.assertEqual(jitter.measure(d, [{**seg, "cut_frames": [30]}])["spikes"], 1)

    def test_jitter_ignores_a_beating_heart_but_not_a_wobbling_scene(self):
        d = np.asarray([3, 1, 0.5, 3, 0.5, 2.5] * 20, np.float32)
        seg = {"sid": "C02", "start_f": 0, "n": 120, "cut_frames": [40, 80]}
        beat = jitter.measure(d, [{**seg, "pulse_spans": [(40, 80)]}])["osc_share"]
        self.assertLess(beat, jitter.measure(d, [seg])["osc_share"])
        self.assertGreater(beat, 0.5)


if __name__ == "__main__":
    unittest.main()
