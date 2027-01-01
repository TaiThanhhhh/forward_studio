"""D-070: cách đọc từng câu, sự kiện phải được đáp lại."""
import unittest
from unittest import mock

import numpy as np

from scripts.films import textcheck, touch
from vidlib.audio import delivery


class Delivery(unittest.TestCase):
    def test_level_keeps_part_of_the_difference(self):
        t = np.linspace(0, 1, delivery.SR, endpoint=False)
        loud, soft = 0.4 * np.sin(1000 * t), 0.1 * np.sin(1000 * t)
        a, b = delivery.level([loud, soft], keep=0.6)
        ratio = float(np.sqrt((a ** 2).mean()) / np.sqrt((b ** 2).mean()))
        self.assertGreater(ratio, 1.5)
        self.assertLess(ratio, 4.0)

    def test_span_hears_a_flat_voice(self):
        t = np.arange(delivery.SR * 2) / delivery.SR
        flat = 0.3 * np.sign(np.sin(2 * np.pi * 120 * t))
        f = 120 * 2 ** (np.sin(2 * np.pi * 0.7 * t) * 0.5)
        lively = 0.3 * np.sign(np.sin(2 * np.pi * np.cumsum(f) / delivery.SR))
        self.assertLess(delivery.span(flat), 1.0)
        self.assertGreater(delivery.span(lively), 7.0)

    def test_live_reference_replaces_the_voice_profile(self):
        sent = {}

        class Reply:
            def __enter__(self):
                return self

            def __exit__(self, *_):
                return False

            def read(self):
                return b""

        def fake(req, timeout=0):
            sent["data"] = req.data
            return Reply()
        spec = {"base": "http://127.0.0.1:1/x", "engine": "e", "speed": 1, "voice": "abc", "live": "ref.wav"}
        with (mock.patch("urllib.request.urlopen", fake), mock.patch("builtins.open", mock.mock_open(read_data=b"RIFF")),
              mock.patch.object(delivery, "_wav", lambda _b: np.zeros(10)),
              mock.patch.object(delivery, "trim", lambda x: x)):
            delivery.ask(spec, "hi", "happy", 1)
            self.assertIn(b"ref_audio", sent["data"])
            self.assertNotIn(b"profile_id", sent["data"])
            delivery.ask({**spec, "live": None}, "hi", "happy", 1)
            self.assertIn(b"profile_id", sent["data"])


class Events(unittest.TestCase):
    SEGS = [{"sid": "C01", "start_f": 0, "n": 60}, {"sid": "C02", "start_f": 60, "n": 60}]

    def test_an_event_nobody_answers_is_red(self):
        rows = [{"stage": "bath", "f": 20, "event": "shake"}, {"stage": "bath", "f": 20, "event": "shake", "lack": "matter"}]
        self.assertEqual(len(touch.unanswered(rows, [], self.SEGS)), 1)

    def test_script_event_must_happen_in_its_own_shot(self):
        shots = [{"id": "C01", "events": ["shake"]}]
        near, far = [{"stage": "a", "f": 30, "event": "shake"}], [{"stage": "a", "f": 110, "event": "shake"}]
        self.assertEqual(touch.unanswered(near, shots, self.SEGS), [])
        self.assertEqual(len(touch.unanswered(far, shots, self.SEGS)), 1)
        self.assertEqual(touch.unanswered(far, shots, self.SEGS, whole=False), [])


class Scripts(unittest.TestCase):
    def test_every_line_needs_its_own_delivery(self):
        t = next(q for q in textcheck.batch() if all(s.get("say") for s in q["shots"]))
        clean = [r for r in textcheck.check(t) if "say" in r[2] or "đọc y hệt" in r[2]]
        self.assertEqual(clean, [])
        flat = {**t, "shots": [{**s, "say": "calm"} for s in t["shots"]]}
        self.assertTrue(any("đọc y hệt" in r[2] for r in textcheck.check(flat)))
        bare = {**t, "shots": [{**s, "say": ""} if i == 1 else s for i, s in enumerate(t["shots"])]}
        self.assertTrue(any("thiếu `say`" in r[2] for r in textcheck.check(bare)))

    def test_the_viewer_holding_layer_is_required(self):
        t = next(q for q in textcheck.batch() if q.get("hold"))
        self.assertEqual([r for r in textcheck.check(t) if r[0] == "⛔"], [])
        bare = {k: v for k, v in t.items() if k != "hold"}
        self.assertTrue(any("thiếu `hold`" in r[2] for r in textcheck.check(bare)))
        wrong = {**t, "shots": [{**s, "big": ["SOMETHING TOTALLY DIFFERENT HERE", "NO"]} for s in t["shots"]]}
        self.assertTrue(any("khác lời đọc" in r[2] for r in textcheck.check(wrong)))
        cuts = {**t, "shots": [{**s, "join": "cut"} for s in t["shots"]]}
        self.assertTrue(any("cắt khô" in r[2] for r in textcheck.check(cuts)))
