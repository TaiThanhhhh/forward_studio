"""Câu mở đầu rút gọn vừa mốc hook mà không xê dịch câu sau (vidlib/audio/vo.fit_hook)."""
import unittest

import numpy as np

from vidlib.audio import vo

SR = 48000


def _tone(sec):
    return 0.3 * np.sin(np.arange(int(sec * SR)) * 2 * np.pi * 220 / SR).astype(np.float32)


class HookFit(unittest.TestCase):
    def setUp(self):
        gap = np.zeros(int(0.4 * SR), np.float32)
        self.mono = np.concatenate([_tone(1.2), gap, _tone(1.2), gap, _tone(1.0)])
        self.ws = [{"w": "one", "start": 0.0, "end": 1.2}, {"w": "two", "start": 1.6, "end": 2.8}]

    def test_fits_and_keeps_the_rest(self):
        out, ws, r = vo.fit_hook(self.mono, SR, self.ws, 2.5, 1.25)
        self.assertLessEqual(ws[-1]["end"], 2.5)
        self.assertLessEqual(r, 1.25)
        self.assertEqual(len(out), len(self.mono))
        i = int(3.2 * SR)
        np.testing.assert_array_equal(out[i:], self.mono[i:])

    def test_short_hook_untouched(self):
        out, ws, r = vo.fit_hook(self.mono, SR, self.ws, 3.0, 1.25)
        self.assertIs(ws, self.ws)
        self.assertEqual(r, 1.0)
        self.assertIs(out, self.mono)


if __name__ == "__main__":
    unittest.main()
