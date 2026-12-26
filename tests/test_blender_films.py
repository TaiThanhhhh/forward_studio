"""D-057 — phim Blender có sân khấu riêng: mốc từ, nền tiếng theo góc máy, khoá card, giữ khung cũ."""
import copy
import os
import unittest
from unittest import mock

from scripts.films import kit, make
from vidlib.audio import ambience
from vidlib.render import bridge, gpuslot

SHOTS = [{"id": "C01", "vo": "Why did it fall?"}, {"id": "C02", "vo": "It fell, and it fell fast."}]
CAMS = [kit.cam("moon", ("C01", 0, (0, -2, 1), ("hero.eyes", 0, 0, 0), 50), ("C01", "fall", (0, -1, 1), (0, 0, 1), 50)),
        kit.cam("lab", ("C02", "fell", (0, -2, 1), (0, 0, 1), 35, {"nth": 2, "fstop": 4}))]  # fmt: skip


def params(cams=CAMS):
    """Như lúc dựng thật: mọi mốc từ đã có `u`."""
    marks = [{**m, "u": 0.1 * i} for i, m in enumerate(make.marks(SHOTS))]
    blender = {"film": "demo", "marks": marks, "cams": copy.deepcopy(cams)}
    for c in blender["cams"]:
        for k in c["keys"]:
            k.setdefault("u", 0.5)
    return {"blender": blender, "clock": {"offset": 40, "shots": {"C01": [0, 40], "C02": [40, 81]}}}


class Films(unittest.TestCase):
    def test_every_spoken_word_becomes_a_mark(self):
        rows = [m for m in make.marks(SHOTS) if m["shot"] == "C02"]
        want = [("It", 1), ("fell", 1), ("and", 1), ("it", 2), ("fell", 2), ("fast", 1)]
        self.assertEqual([(m["word"], m["nth"]) for m in rows], want)

    def test_stage_gets_word_frames_of_the_whole_film(self):
        spec = bridge.spec_of(params())
        self.assertEqual((spec["start"], spec["total"]), (40, 121))
        self.assertEqual(spec["marks"]["C02"]["at"], 40)
        self.assertEqual(spec["marks"]["C02"]["words"][1], ["fell", 80.0])
        want = {"f": 80.0, "nth": 2, "pos": [0, -2, 1], "look": [0, 0, 1], "lens": 35, "fstop": 4}
        self.assertEqual(spec["cams"][1]["keys"][0], want)

    def test_later_sentences_do_not_expire_earlier_frames(self):
        with mock.patch.object(bridge, "version", return_value="v"):
            p = params()
            p["clock"]["offset"] = 0
            job = {"frames": 40, "params": p}
            one = bridge.stamp(job, bridge.spec_of(p), 75, 10)
            p["blender"]["marks"][-1]["u"] = 0.9
            self.assertEqual(one, bridge.stamp(job, bridge.spec_of(p), 75, 10))
            p["blender"]["marks"][0]["u"] = 0.05
            self.assertNotEqual(one, bridge.stamp(job, bridge.spec_of(p), 75, 10))

    def test_place_sound_follows_the_camera_and_steps_repeat(self):
        take = {"soul": {}, "beds": [{"shot": "C01", "u": 0, "place": "moon"}, {"shot": "C01", "u": 0.5, "place": "gym"}],
                "foley": [kit.rhythm(("C01", 0), ("C01", 1), "step_road", 0.5)]}  # fmt: skip
        take["soul"] = {"place": True}
        sb = {"takes": {"T1": take}, "shots": [{"id": "C01", "vo": "Hi there.", "code": {"params": {"take": "T1"}}}]}
        with mock.patch.object(ambience, "config", return_value={}):
            pl = ambience.plan(sb, {"segments": [{"sid": "C01", "start_f": 0, "n": 61}]})
        beds = [(round(a, 1), round(b, 1), p) for a, b, p in pl["beds"]]
        self.assertEqual(beds, [(0.0, 1.0, "moon"), (1.0, 2.0, "gym")])
        self.assertEqual(len(pl["hits"]), 4)

    def test_only_one_job_holds_a_card_place(self):
        home = os.path.join(make.ROOT, "qa", "_fit", "_slots_test")
        plenty = mock.patch.object(gpuslot, "free_ram", return_value=20.0)
        with plenty, mock.patch.object(gpuslot, "HOME", home), gpuslot.slot("still") as env:
            self.assertEqual(env, {})
            with gpuslot.slot("still") as other:
                self.assertEqual(other.get("CLOSEUP_DEVICE"), "CPU")

    def test_jobs_wait_until_there_is_enough_memory(self):
        with mock.patch.object(gpuslot, "free_ram", side_effect=[1.0, 2.0, 9.0]) as ram:
            gpuslot._room("still", every=0)
        self.assertEqual(ram.call_count, 3)
        with mock.patch.object(gpuslot, "free_ram", return_value=0.5):
            gpuslot._room("still", limit=0)   # không kẹt mãi


if __name__ == "__main__":
    unittest.main()
