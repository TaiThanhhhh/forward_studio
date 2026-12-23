"""Mục 5.7 & 8.3 — Kiểm tra sound_import.py (cắt im lặng, chuẩn hoá -1 dBTP, ghi ledger) và audio_library_share."""
import json
import os
import tempfile
import unittest

import numpy as np

from scripts import sound_import


class SoundLibraryTests(unittest.TestCase):
    def test_trim_and_normalize_hits_minus_1_dbtp(self):
        sr = 48000
        lead = np.zeros((4800, 2), dtype=np.float32)
        t = np.arange(4800, dtype=np.float32) / sr
        tone = 0.25 * np.sin(2 * np.pi * 440.0 * t)[:, None]
        body = np.repeat(tone, 2, axis=1)
        tail = np.zeros((4800, 2), dtype=np.float32)
        raw = np.vstack([lead, body, tail])

        out = sound_import.trim_and_normalize(raw, silence_db=-45.0, peak_dbtp=-1.0, gain_db=0.0)
        self.assertLess(len(out), len(raw))
        expected_peak = 10.0 ** (-1.0 / 20.0)
        self.assertAlmostEqual(float(np.max(np.abs(out))), expected_peak, places=3)

    def test_upsert_ledger_adds_and_updates_entry(self):
        with tempfile.TemporaryDirectory() as tmp:
            lp = os.path.join(tmp, "ledger.json")
            sound_import.upsert_ledger(lp, "whoosh", "assets/sfx/whoosh.wav", {
                "source": "Sonniss GDC 2026", "license": "Sonniss GDC Royalty-Free", "attribution": False,
            })
            sound_import.upsert_ledger(lp, "whoosh", "assets/sfx/whoosh.wav", {
                "source": "Sonniss GDC 2026", "license": "CC0-1.0", "attribution": False,
            })
            with open(lp, encoding="utf-8") as fh:
                data = json.load(fh)
            self.assertEqual(len(data["assets"]), 1)
            self.assertEqual(data["assets"][0]["license"], "CC0-1.0")

if __name__ == "__main__":
    unittest.main()
