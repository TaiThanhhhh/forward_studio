"""Unit tests for PHẦN C5: punch_center captions preset."""

import unittest

import numpy as np
from PIL import Image

from vidlib.render import autocaptions


class TestC5PunchCenter(unittest.TestCase):
    def _sample_vo(self):
        return {
            "lines": [{
                "text": "Why 70 percent feel peritoneum rub?",
                "words": [
                    {"w": "Why", "start": 0.0, "end": 0.25},
                    {"w": "70", "start": 0.25, "end": 0.55},
                    {"w": "percent", "start": 0.55, "end": 0.90},
                    {"w": "feel", "start": 0.90, "end": 1.15},
                    {"w": "peritoneum", "start": 1.15, "end": 1.65},
                    {"w": "rub?", "start": 1.65, "end": 2.00},
                ],
            }],
        }

    def test_chunks_max_two_words_and_14_chars(self):
        layer = autocaptions.Layer(self._sample_vo(), preset="punch_center")
        self.assertTrue(layer.chunks)
        for ch in layer.chunks:
            self.assertLessEqual(len(ch["words"]), 2)
            txt = " ".join(w["w"] for w in ch["words"])
            self.assertLessEqual(len(txt), 14)

    def test_choose_cy_prefers_center_band_and_falls_back_to_1395_when_busy(self):
        layer = autocaptions.Layer(self._sample_vo(), preset="punch_center")
        dark = Image.new("RGB", (1080, 1920), (8, 10, 14))
        cy_dark, _ = layer._choose_cy(dark, 0, shot_id="C01")
        self.assertGreaterEqual(cy_dark, int(1920 * 0.49))
        self.assertLessEqual(cy_dark, int(1920 * 0.61))

        # Ảnh có vật sáng chi tiết dày đặc ở giữa (50–60% chiều cao) → rơi về 1395
        arr = np.zeros((1920, 1080, 3), dtype=np.uint8)
        arr[860:1240, 100:980, :] = ((np.indices((380, 880))[0] + np.indices((380, 880))[1]) % 2 * 255)[:, :, None]
        busy = Image.fromarray(arr)
        cy_busy, _ = layer._choose_cy(busy, 0, shot_id="C01")
        self.assertEqual(cy_busy, 1395)

    def test_highlight_switches_blue_before_answer_to_amber_from_answer(self):
        sb = {
            "captions": "punch_center",
            "question_arc": {"answer_shot": "C02", "answer_keywords": ["peritoneum"]},
            "shots": [{"id": "C01"}, {"id": "C02"}],
        }
        self.assertEqual(autocaptions.resolve_preset(sb), "punch_center")
        self.assertEqual(autocaptions.resolve_preset({}), "studio_clean")

        layer = autocaptions.Layer(self._sample_vo(), preset="punch_center", sb=sb)
        base = Image.new("RGB", (1080, 1920), (0, 0, 0))
        im_pre = layer.draw(base, 0.35, shot={"id": "C01"})
        arr_pre = np.asarray(im_pre)
        # Trước answer_shot: con số "70" tô #9FB4FF (B > R)
        blue_px = int(np.sum((arr_pre[:, :, 2] > 200) & (arr_pre[:, :, 0] < 190)))
        self.assertGreater(blue_px, 40)

        im_ans = layer.draw(base, 0.35, shot={"id": "C02"})
        arr_ans = np.asarray(im_ans)
        # Từ answer_shot: tô #F2A33A (R > 210, B < 90)
        amber_px = int(np.sum((arr_ans[:, :, 0] > 210) & (arr_ans[:, :, 2] < 90)))
        self.assertGreater(amber_px, 40)


if __name__ == "__main__":
    unittest.main()
