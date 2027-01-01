"""Hàng đợi dựng Blender: hai tiến trình cùng lúc, phần nào hỏng thì dừng, không bỏ sót phần nào."""
import contextlib
import os
import tempfile
import threading
import time
import unittest
from unittest import mock

from vidlib.common import StudioError
from vidlib.render import bridge


class FakeBlender:
    now, most, made, lock = 0, 0, [], threading.Lock()

    def __init__(self, cmd, **_kw):
        man = bridge.load_json(cmd[-1])
        self.shots, self.code = man["shots"], 1 if any(s["id"] == "BAD" for s in man["shots"]) else 0
        self.stdout = self._lines()

    def _lines(self):
        cls = FakeBlender
        with cls.lock:
            cls.now += 1
            cls.most = max(cls.most, cls.now)
        for s in self.shots:
            for f in s["frames"]:
                time.sleep(0.01)
                if not self.code:
                    cls.made.append((s["id"], f))
                    yield f"KHUNG {s['id']} {f} 0.01s\n"
        with cls.lock:
            cls.now -= 1

    def poll(self):
        return self.code

    def wait(self):
        return self.code

    def kill(self):
        pass


class TestBlenderQueue(unittest.TestCase):
    def go(self, ids, workers=2):
        FakeBlender.now = FakeBlender.most = 0
        FakeBlender.made = []
        with tempfile.TemporaryDirectory() as d:
            parts = [[{"id": k, "out": os.path.join(d, f"{i}"), "frames": list(range(5))}] for i, k in enumerate(ids)]
            for p in parts:
                os.makedirs(p[0]["out"])
            with (
                mock.patch.object(bridge.subprocess, "Popen", FakeBlender),
                mock.patch.object(bridge, "blender", lambda: "blender"),
                mock.patch.object(bridge.gpuslot, "slot", lambda _k: contextlib.nullcontext({})),
                mock.patch.object(bridge.gpuslot, "room", lambda _k: None),
            ):
                bridge._blend(parts, 75, 10, lambda _m: None, "render", workers)

    def test_two_at_once_and_every_frame_once(self):
        self.go(["C01", "C02", "C03", "C04", "C05"])
        self.assertEqual(FakeBlender.most, 2)
        self.assertEqual(sorted(FakeBlender.made), sorted((f"C0{k}", f) for k in range(1, 6) for f in range(5)))

    def test_single_worker_stays_single(self):
        self.go(["C01", "C02", "C03"], workers=1)
        self.assertEqual(FakeBlender.most, 1)

    def test_a_failed_part_stops_the_film(self):
        with self.assertRaises(StudioError):
            self.go(["BAD", "C02", "C03", "C04", "C05", "C06"], workers=1)
        self.assertEqual(FakeBlender.made, [])


if __name__ == "__main__":
    unittest.main()
