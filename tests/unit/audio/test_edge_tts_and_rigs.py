"""Vòng 20 (PR-18): kiểm tra nhân vật 2D mới (`duck`, `owl`, `scientist`) và fallback giọng miễn phí Edge Neural TTS."""
import unittest
from pathlib import Path
from unittest import mock

from engines.html import rig2d
from vidlib import tts


class TestRound20EdgeTtsAndRigs(unittest.TestCase):
    def test_new_explainer_rigs_in_vocab(self):
        sp = set(rig2d.species())
        for name in ("duck", "owl", "scientist"):
            self.assertIn(name, sp)
            self.assertIsNone(rig2d.check(f"rig:{name}:idle:happy"))
        # vòng 21: bí danh mang tên kênh khác bị bỏ (brand-safety)
        self.assertIsNotNone(rig2d.check("rig:kurzbird:wave:happy"))
        self.assertIsNone(rig2d.check("rig:doctor:point:neutral"))
        self.assertIsNone(rig2d.check("rig:kitty:sit:love"))

    def test_silent_voice_is_replaced_for_the_whole_video(self):
        import edge_tts

        asked = []

        class Fake:
            def __init__(self, text, voice, **kw):
                self.voice = voice
                asked.append(voice)

            async def stream(self):
                if self.voice == "en-IE-EmilyNeural":
                    raise edge_tts.exceptions.NoAudioReceived("none")
                yield {"type": "audio", "data": b"mp3"}

        cfg = {**tts.voice_cfg(), "voice": {"id": "edge:en-IE-EmilyNeural", "edge": {"voice": "en-IE-EmilyNeural"}}}
        with mock.patch.object(edge_tts, "Communicate", Fake), \
                mock.patch.object(tts, "probe", lambda *_: {"duration": 1.0}), \
                mock.patch.object(tts, "_edge_gap", lambda *_: 0), \
                mock.patch.object(tts, "_align_boundary_words", lambda *_: []), \
                mock.patch.object(tts, "run", lambda cmd, *_: Path(cmd[-1]).touch()):
            lines = [{"text": "One.", "beat": "hook"}, {"text": "Two.", "beat": "setup"}]
            used = tts._synth_edge(lines, cfg, log=lambda *_: None)[3]
        self.assertEqual(used, "en-GB-LibbyNeural")
        self.assertEqual(asked, ["en-IE-EmilyNeural", "en-GB-LibbyNeural", "en-GB-LibbyNeural"])

    def test_edge_voice_mapping_and_boundary_alignment(self):
        self.assertEqual(tts._edge_voice_for("George"), "en-GB-RyanNeural")
        self.assertEqual(tts._edge_voice_for("Sarah"), "en-US-AvaMultilingualNeural")
        self.assertEqual(tts._edge_voice_for("edge:en-US-GuyNeural"), "en-US-GuyNeural")

        lines = [
            {"text": "Twenty-four hours later, your brain resets.", "beat": "hook"},
        ]
        cfg = {**tts.voice_cfg(), "audio_tags": {"enabled": False}}
        spoken, words = tts.build_text(lines, cfg)
        bounds = [
            ("Twenty", 0.05, 0.30),
            ("four", 0.31, 0.55),
            ("hours", 0.56, 0.85),
            ("later", 0.86, 1.15),
            ("your", 1.16, 1.32),
            ("brain", 1.33, 1.65),
            ("resets", 1.66, 2.10),
        ]
        wt = tts._align_boundary_words(spoken, words, bounds)
        self.assertEqual(len(wt), len(words))
        self.assertEqual(wt[0]["w"], "Twenty-four")
        self.assertEqual(wt[0]["start"], 0.05)
        self.assertEqual(wt[0]["end"], 0.55)
        self.assertEqual(wt[-1]["w"], "resets.")
        self.assertEqual(wt[-1]["end"], 2.10)


if __name__ == "__main__":
    unittest.main()
