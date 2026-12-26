"""D-053 — giọng VoiceStudio: đúng mốc từng từ, chỉ gọi trên máy này, không bao giờ dùng engine cấm thương mại."""
import base64
import unittest
from unittest import mock

from vidlib import tts
from vidlib.common import StudioError

LINES = [{"text": "Why does it sleep?", "beat": "hook"}, {"text": "It does not.", "beat": "payoff"}]


def _cfg(**kw):
    cfg = tts.voice_cfg()
    return {**cfg, "voicestudio": {**cfg["voicestudio"], **kw}}


class VoiceStudioTests(unittest.TestCase):
    def test_words_get_their_own_times(self):
        seen = {}

        def fake(path, body, key, base=None, who=""):
            seen.update(path=path, body=body, key=key, base=base)
            n = len(body["text"])
            return {"audio_base64": base64.b64encode(b"mp3").decode(),
                    "alignment": {"characters": list(body["text"]),
                                  "character_start_times_seconds": [i * 0.1 for i in range(n)],
                                  "character_end_times_seconds": [i * 0.1 + 0.1 for i in range(n)]}}
        with mock.patch.object(tts, "_post", fake):
            audio, wt, dur, _name = tts._synth_voicestudio(LINES, _cfg(), log=lambda *_: None)
        self.assertEqual(audio, b"mp3")
        self.assertEqual([w["w"] for w in wt], ["Why", "does", "it", "sleep?", "It", "does", "not."])
        self.assertEqual([w["line"] for w in wt], [0, 0, 0, 0, 1, 1, 1])
        self.assertTrue(all(a["end"] <= b["start"] + 1e-6 for a, b in zip(wt, wt[1:], strict=False)))
        self.assertEqual(dur, wt[-1]["end"])
        self.assertIsNone(seen["key"])                                # không gửi khoá ElevenLabs sang ứng dụng khác
        self.assertTrue(seen["base"].startswith("http://127.0.0.1:"))

    def test_non_commercial_or_unknown_engine_is_refused(self):
        for engine in ("", "omnivoice", "eleven_multilingual_v2"):
            with self.assertRaises(StudioError):
                tts.studio_spec(_cfg(engine=engine))

    def test_only_this_computer(self):
        for url in ("https://example.com/v1", "http://10.0.0.5:3900/elevenlabs/v1", "http://127.0.0.1.evil.test/v1"):
            with self.assertRaises(StudioError):
                tts.studio_spec(_cfg(base_url=url))


if __name__ == "__main__":
    unittest.main()
