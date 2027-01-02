"""D-057 — phim Blender có sân khấu riêng: mốc từ, nền tiếng theo góc máy, khoá card, giữ khung cũ."""
import ast
import copy
import glob
import os
import tempfile
import unittest
from unittest import mock

import numpy as np

from scripts.films import kit, make
from vidlib.audio import ambience
from vidlib.publish import lean
from vidlib.qa.checks import jitter
from vidlib.render import bridge, gpuslot, shotcomp, shotstore
from vidlib.render.subject_map import SubjectMap

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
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
        plenty_v = mock.patch.object(gpuslot, "free_vram", return_value=8.0)
        with plenty, plenty_v, mock.patch.object(gpuslot, "HOME", home), gpuslot.slot("still") as env:
            self.assertEqual(env, {})
            with gpuslot.slot("still") as second, gpuslot.slot("still") as third:  # rảnh: ba ảnh thử
                self.assertEqual((second, third), ({}, {}))
            with gpuslot.slot("still") as second, gpuslot.slot("render"):  # hết chỗ thì xếp hàng
                self.assertEqual(second, {})
                self.assertEqual(gpuslot.still_names(), ["gpu2", "gpu1"])
                self.assertIsNone(gpuslot._try("gpu2") or gpuslot._try("gpu1"))
            with mock.patch.dict(os.environ, {"FILM_CPU": "1"}):
                self.assertIn("cpu0", gpuslot.still_names())

    def test_jobs_wait_until_there_is_enough_memory(self):
        vram_ok = mock.patch.object(gpuslot, "free_vram", return_value=8.0)
        with mock.patch.object(gpuslot, "free_ram", side_effect=[1.0, 2.0, 9.0]) as ram, vram_ok:
            gpuslot.room("still", every=0)
        self.assertEqual(ram.call_count, 3)
        ram_ok = mock.patch.object(gpuslot, "free_ram", return_value=20.0)
        with ram_ok, mock.patch.object(gpuslot, "free_vram", side_effect=[0.5, 2.5]) as vram:
            gpuslot.room("still", every=0)
        self.assertEqual(vram.call_count, 2)
        with mock.patch.object(gpuslot, "free_ram", return_value=0.5), vram_ok:
            gpuslot.room("still", limit=0)   # không kẹt mãi

    def test_every_added_action_reaches_the_person(self):
        """moves.gesture, m.but… trả về động tác MỚI: gọi mà không gán thì động tác đó không bao giờ hiện trên hình."""
        lost, made = [], ("gesture", "carry", "blend", "chain")
        for path in glob.glob(os.path.join(ROOT, "engines", "closeup", "films", "*.py")):
            with open(path, encoding="utf-8") as fh:
                tree = ast.parse(fh.read())
            for n in ast.walk(tree):
                fn = n.value.func if isinstance(n, ast.Expr) and isinstance(n.value, ast.Call) else None
                if not isinstance(fn, ast.Attribute):
                    continue
                core = isinstance(fn.value, ast.Name) and fn.value.id == "moves" and fn.attr in made
                if core or fn.attr in ("but", "plus", "own"):
                    lost.append(f"{os.path.basename(path)}:{n.lineno}")
        self.assertEqual(lost, [])

    def test_old_films_keep_their_blender_frames(self):
        with tempfile.TemporaryDirectory() as home:
            for age, (name, kind) in enumerate((("film", "blend"), ("plain", "frames"), ("new", "blend")), 1):
                shot = "work/code/C01"
                rest = ("work/shots/_join.json", "out/post.md", "storyboard.json")
                for f in (f"{shot}/{kind}/f0001.jpg", f"{shot}/job.json", *rest):
                    p = os.path.join(home, name, f)
                    os.makedirs(os.path.dirname(p), exist_ok=True)
                    with open(p, "w", encoding="utf-8") as fh:
                        fh.write("{}")
                    os.utime(p, (age, age))
                os.utime(os.path.join(home, name, "out", "post.md"))
            cfg = {"keep_after_pack": True, "keep_projects": 1}
            on = mock.patch.object(shotcomp, "enabled", return_value=True)
            with on, mock.patch.object(shotstore, "cfg", return_value=cfg):
                lean._keep_shots(os.path.join(home, "new"))
            pairs = (("film", "blend"), ("plain", "frames"))
            left = {n: os.path.exists(os.path.join(home, n, "work", "code", "C01", k)) for n, k in pairs}
            self.assertEqual(left, {"film": True, "plain": False})
            self.assertFalse(os.path.exists(os.path.join(home, "film", "work", "shots")))

    def test_captions_never_land_on_a_chip(self):
        seg, face = [{"sid": "C01", "start_f": 0, "n": 60}], [300, 1200, 780, 1500]
        chip = {"text": "22 CARS", "box": [360, 300, 720, 392]}
        rows = [{"f": f, "box": face, "labels": [chip], "solid": True} for f in range(0, 60, 5)]
        # hai dải đều bận: thà che cằm còn hơn chữ chồng chữ
        self.assertEqual(SubjectMap(seg, {"C01": rows}).band(0.0, 1.5), "bottom")
        plain = [{**r, "solid": False} for r in rows]
        self.assertEqual(SubjectMap(seg, {"C01": plain}).band(0.0, 1.5), "top")            # phim three.js: như cũ

    def test_shake_is_measured_on_the_middle_block(self):
        beat = np.array([1.0 if i % 5 else 9.0 for i in range(90)], np.float32)            # vạch kẻ đường lướt qua đáy khung
        calm, seg = np.ones(90, np.float32), {"sid": "C01", "start_f": 0, "n": 90}
        self.assertGreater(jitter.measure(beat, [seg], mid=calm)["osc_share"], 0.5)  # phim không có góc máy Blender: như cũ
        film = [{**seg, "cams": True}]
        self.assertEqual(jitter.measure(beat, film, mid=calm)["osc_share"], 0.0)
        self.assertGreater(jitter.measure(beat, film, mid=beat)["osc_share"], 0.5)  # cả khung rung thì vẫn bắt được

    def test_board_upgrades_archetype_camera_matchcut_and_audio_tension(self):
        from vidlib import compiler, narratives, storyboard as sbm, viralscore  # noqa: PLC0415
        from vidlib.common import load_json  # noqa: PLC0415

        valid_archs = set(narratives.archetype_ids())
        for key in ("gains", "downhill", "throwing"):
            p = make.board(key)
            sb = load_json(p)
            self.assertIn(sb.get("archetype"), valid_archs)
            self.assertEqual(sb.get("format_family"), "cinema_3d_film")
            # Ensure iris_match/whip_match and word-synced SFX dicts survive normalize() + compile_all()
            nsb = compiler.compile_all(sbm.normalize(sb, None))
            kept_tr = [s["transition_in"] for s in nsb["shots"] if s["transition_in"] in ("iris_match", "whip_match")]
            self.assertGreaterEqual(len(kept_tr), 2, f"{key}: transitions lost after normalize/compile: {kept_tr}")
            kept_vo_sfx = [
                x for s in nsb["shots"] for x in s.get("sfx") or []
                if isinstance(x, dict) and str(x.get("at") or "").startswith("vo:")
            ]
            self.assertGreaterEqual(len(kept_vo_sfx), 1, f"{key}: word-synced sfx lost after normalize/compile")
            vs = viralscore.score_storyboard(nsb)
            self.assertEqual(vs["axes"]["camera_matchcut"], 15, f"{key}: {vs}")
            self.assertEqual(vs["axes"]["audio_tension"], 15, f"{key}: {vs}")
            self.assertGreaterEqual(vs["total"], 90, f"{key}: {vs}")
            self.assertEqual(vs["grade"], "S", f"{key}: {vs}")

    def test_jitter_skips_agency_transition_windows_for_cams(self):
        d = np.ones(120, np.float32)
        d[60] = 80.0
        d[63] = 80.0  # inside whip_match head_window (6f) of C02
        segs = [
            {"sid": "C01", "start_f": 0, "n": 60, "cams": True, "transition": "cut"},
            {"sid": "C02", "start_f": 60, "n": 60, "cams": True, "transition": "whip_match"},
        ]
        self.assertEqual(jitter.measure(d, segs)["spikes"], 0)
        d[85] = 80.0  # mid-shot spike still caught
        self.assertEqual(jitter.measure(d, segs)["spikes"], 1)


if __name__ == "__main__":
    unittest.main()
