"""PHẦN M6 — phụ đề `minimal_key` và tiêu đề chương chữ trần."""

import pickle
import unittest

import numpy as np
from PIL import Image

from vidlib import autocaptions
from vidlib.render import hud, subject_map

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

    def test_captions_never_share_the_title_band(self):
        """Vật chính che dải dưới cũng không được đẩy phụ đề lên chỗ tiêu đề chương (lỗi thật ở bản dựng đầu)."""
        segs, box = [{"sid": "C01", "start_f": 0, "n": 90}], [
            {"f": f, "box": [200, 500, 800, 1540]} for f in range(0, 90, 3)]
        title = subject_map.SubjectMap(segs, {"C01": box}, bands=subject_map.TITLE_BANDS)
        self.assertEqual(title.band(0, 2), "low")
        cap = subject_map.TITLE_BANDS["low"]["cap"]
        self.assertTrue(1400 < cap < 1560)
        self.assertEqual(subject_map.SubjectMap(segs, {"C01": box}).band(0, 2), "top")      # look khác giữ cách cũ
        hud_title = {"story_hud": {"kind": "chapter", "style": "title"}}
        self.assertTrue(subject_map.title_on_top(hud_title))
        self.assertFalse(subject_map.title_on_top({"story_hud": {"kind": "chapter", "style": "pill"}}))

    def test_overlay_chain_survives_pickle(self):
        """Tiến trình ghép song song nhận lớp phủ qua pickle; `__getattr__` từng tự gọi mình tới tràn ngăn xếp."""
        ly = autocaptions.Layer(VO, "minimal_key", "minimal-studio", sb={})
        back = pickle.loads(pickle.dumps(hud.OverlayChain([ly])))
        self.assertEqual(back.preset, "minimal_key")
        with self.assertRaises(AttributeError):
            back.no_such_thing  # noqa: B018

    def test_layer_uses_title_style(self):
        sb = {
            "story_hud": {"kind": "chapter", "style": "title", "steps": [{"shot": "C01", "text": "The arm"}]},
            "shots": [{"id": "C01"}],
        }
        ly = hud.ChapterPillLayer(sb, {"segments": [{"sid": "C01", "start_f": 0}]})
        self.assertTrue(ly.on and ly.title)


if __name__ == "__main__":
    unittest.main()
