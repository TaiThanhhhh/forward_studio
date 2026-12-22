"""PHẦN M6 — phụ đề `minimal_key` và tiêu đề chương chữ trần."""

import unittest

import numpy as np
from PIL import Image

from vidlib import autocaptions
from vidlib.render import hud

VO = {
    "lines": [
        {
            "sid": "C01",
            "start": 0.0,
            "end": 3.0,
            "text": "speed beats the perfect angle",
            "words": [
                {"w": w, "start": 0.5 * i, "end": 0.5 * i + 0.45}
                for i, w in enumerate("speed beats the perfect angle".split())
            ],
        }
    ]
}
ACCENT = np.array([242, 163, 58])


def orange(im):
    a = np.asarray(im.convert("RGB")).astype(int)
    return int((np.abs(a - ACCENT).sum(axis=2) < 40).sum())


class MinimalTextTest(unittest.TestCase):
    def test_preset_registered(self):
        self.assertIn("minimal_key", autocaptions.PRESETS)

    def test_one_keyword_at_most(self):
        ly = autocaptions.Layer(
            VO, "minimal_key", "minimal-studio", sb={"question_arc": {"answer_keywords": ["speed"]}}
        )
        self.assertTrue(all(len(c["words"]) <= 4 for c in ly.chunks))
        self.assertEqual(ly._key_word(["Speed", "beats", "the"]), 0)
        self.assertEqual(ly._key_word(["the", "perfect"]), -1)
        self.assertEqual(ly._key_word(["about", "12", "speed"]), 1)

    def test_title_is_plain_white_text(self):
        base = Image.new("RGBA", (1080, 1920), (23, 25, 30, 255))
        out = hud.draw_chapter_title_rgba(base, "The arm", frame_in_step=8)
        d = np.abs(np.asarray(out).astype(int) - np.asarray(base).astype(int)).sum(axis=2) > 200
        ys, xs = np.where(d)
        self.assertTrue(220 < ys.min() and ys.max() < 380)
        self.assertEqual(orange(out), 0)
        self.assertLess(d.mean(), 0.02)  # chỉ có chữ, không hộp nền

    def test_layer_uses_title_style(self):
        sb = {
            "story_hud": {"kind": "chapter", "style": "title", "steps": [{"shot": "C01", "text": "The arm"}]},
            "shots": [{"id": "C01"}],
        }
        ly = hud.ChapterPillLayer(sb, {"segments": [{"sid": "C01", "start_f": 0}]})
        self.assertTrue(ly.on and ly.title)


if __name__ == "__main__":
    unittest.main()
