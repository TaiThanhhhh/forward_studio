"""Mục 5.7 & 8.3 — Kiểm tra sound_import.py (cắt im lặng, chuẩn hoá -1 dBTP, ghi ledger) và audio_library_share."""
import json
import os
import tempfile
import unittest

import numpy as np

from scripts import sound_import
from vidlib.qa.checks.audio_library import check_audio_library_share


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

    def test_audio_library_share_red_yellow_green(self):
        with tempfile.TemporaryDirectory() as tmp:
            lp = os.path.join(tmp, "ledger.json")
            with open(lp, "w", encoding="utf-8") as fh:
                json.dump({"assets": [{"id": "sfx:whoosh", "path": "assets/sfx/whoosh.wav"}]}, fh)

            # ĐỎ: file thật không có trong ledger
            c_red = check_audio_library_share([{"cue": "boom", "path": "assets/sfx/boom.wav", "synthesized": False}], lp)
            self.assertEqual(c_red.severity, "red")
            self.assertFalse(c_red.ok)

            # VÀNG: > 20% tổng hợp
            c_yel = check_audio_library_share([
                {"cue": "whoosh", "path": "assets/sfx/whoosh.wav", "synthesized": False},
                {"cue": "pop", "path": "", "synthesized": True},
            ], lp)
            self.assertEqual(c_yel.severity, "yellow")

            # XANH: <= 20% tổng hợp và mọi file thật đều có trong ledger
            c_grn = check_audio_library_share([
                {"cue": "whoosh", "path": "assets/sfx/whoosh.wav", "synthesized": False},
                {"cue": "whoosh", "path": "assets/sfx/whoosh.wav", "synthesized": False},
                {"cue": "whoosh", "path": "assets/sfx/whoosh.wav", "synthesized": False},
                {"cue": "whoosh", "path": "assets/sfx/whoosh.wav", "synthesized": False},
                {"cue": "pop", "path": "", "synthesized": True},
            ], lp)
            self.assertEqual(c_grn.severity, "green")
            self.assertTrue(c_grn.ok)


if __name__ == "__main__":
    unittest.main()
