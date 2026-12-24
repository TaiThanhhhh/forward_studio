"""Khung trống phải bị chặn: cảnh kết dựng hỏng thế giới chỉ còn nền xám chuyển màu (tuần 29/12/2026)."""

import os
import tempfile
import unittest

import cv2
import numpy as np

from vidlib.qa import qagate
from vidlib.qa.checks import empty
from vidlib.render import timeline


def scene(i, w=108, h=192):
    rng = np.random.default_rng(3)
    img = cv2.resize(rng.integers(30, 220, (24, 14, 3), np.uint8), (w, h), interpolation=cv2.INTER_NEAREST)
    return np.roll(img, i, axis=1)


def blank(w=108, h=192):
    ramp = np.linspace(38, 74, h, dtype=np.float32)[:, None, None]
    return np.repeat(np.repeat(ramp, w, 1), 3, 2).astype(np.uint8)


def write(path, frames):
    out = cv2.VideoWriter(path, cv2.VideoWriter_fourcc(*"mp4v"), 30.0, frames[0].shape[1::-1])
    for f in frames:
        out.write(f)
    out.release()


class EmptyFrameTests(unittest.TestCase):
    def test_blank_ending_is_found_and_blocks(self):
        with tempfile.TemporaryDirectory() as tmp:
            good, bad = os.path.join(tmp, "good.mp4"), os.path.join(tmp, "bad.mp4")
            write(good, [scene(i) for i in range(90)])
            write(bad, [scene(i) for i in range(60)] + [blank()] * 30)
            self.assertTrue(empty.check_empty_frames(good).ok)
            chk = empty.check_empty_frames(bad)
        self.assertFalse(chk.ok)
        self.assertIn("2.0s", chk.value)
        self.assertEqual(qagate.level(chk.label_vi, chk.ok), "red")

    def test_short_dip_between_shots_is_allowed(self):
        self.assertEqual(empty.runs([5, 0.6, 5, 5]), [])
        self.assertEqual(empty.runs([5, 0.6, 0.7, 5, 0.5, 0.5, 0.5]), [(1, 2), (4, 3)])


class FlightLoopTests(unittest.TestCase):
    def board(self, last="T1", **take):
        shots = [{"id": s, "target_sec": 3, "code": {"params": {"take": t}}} for s, t in (("C01", "T1"), ("C02", last))]
        return {"outro": {"enabled": True, "mode": "loop_frame"}, "shots": shots, "takes": {"T1": take}}

    def test_one_flight_video_closes_on_itself_without_an_outro_shot(self):
        sb = self.board(flight=[{"shot": "C01", "u": 0}, {"shot": "C02", "u": 1}])
        self.assertTrue(timeline.is_seamless_loop(sb))
        tl = timeline.build(sb, outro_sec=1.2)
        self.assertNotIn("OUTRO", [s["sid"] for s in tl["segments"]])
        self.assertEqual(tl["loop_bridge_frames"], 0)

    def test_other_videos_keep_their_outro(self):
        self.assertFalse(timeline.is_seamless_loop(self.board()))
        self.assertFalse(timeline.is_seamless_loop(self.board(last=None, flight=[{"shot": "C01", "u": 0}])))


if __name__ == "__main__":
    unittest.main()
