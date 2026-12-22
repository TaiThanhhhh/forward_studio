"""PHẦN U8 — render theo shot: sửa chỗ nào chỉ làm lại chỗ đó, bản nối khớp bản ghép cả video."""
import json
import os
import shutil
import subprocess
import tempfile
import unittest
from unittest import mock

import numpy as np
from PIL import Image, ImageDraw

from vidlib import autocaptions, textfx
from vidlib.common import FPS, H, W, ffbin
from vidlib.render import auditcache, coderender, codeshot, compose, shotcomp, shotdeps, shotstore, timeline_lock

N = 14
SIDS = ("C01", "C02", "C03")


def job(scene="scene", engine="html", **params):
    return {"engine": engine, "scene": scene, "frames": N, "width": W, "height": H, "params": params}


def paint(proj, sid, x, hue, frames=range(N)):
    """Khung giả của một shot: ô vuông trôi trên nền màu."""
    d = codeshot.frames_dir(proj, sid)
    os.makedirs(d, exist_ok=True)
    for f in frames:
        im = Image.new("RGB", (W, H), hue)
        ImageDraw.Draw(im).rectangle([x + f * 9, 700, x + 260 + f * 9, 960], fill=(240, 180, 60))
        im.save(os.path.join(d, f"f{f:04d}.jpg"), quality=92)


def read(path, idx):
    r = subprocess.run([ffbin("ffmpeg"), "-v", "error", "-i", path, "-f", "rawvideo", "-pix_fmt", "rgb24", "-vf",
                        "scale=270:480", "-"], capture_output=True, check=True)
    a = np.frombuffer(r.stdout, np.uint8).reshape(-1, 480, 270, 3).astype(int)
    return len(a), a[idx]


class ComposeCache(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.proj = tempfile.mkdtemp(prefix="shotcache_")
        cls.addClassCleanup(shutil.rmtree, cls.proj, True)
        code = {"engine": "html", "scene": "scene", "params": {}}
        cls.sb = {"title": "t", "style": "plate-night", "style_resolved": "plate-night", "outro": {"enabled": False},
                  "shots": [{"id": s, "vo": "one two", "code": code, "start_frame": {"file": "x.png"}} for s in SIDS]}
        cls.tl = {"frames": 3 * N, "segments": [
            {"sid": s, "index": i, "start_f": i * N, "n": N, "transition": "cut" if i != 2 else "fade"}
            for i, s in enumerate(SIDS)]}
        words = [{"w": w, "start": round(0.05 + i * 0.22, 3), "end": round(0.24 + i * 0.22, 3)}
                 for i, w in enumerate("one two three four five six".split())]
        cls.vo = {"words": words, "lines": [
            {"shots": [i], "text": "one two", "words": words[2 * i:2 * i + 2], "start": words[2 * i]["start"],
             "end": words[2 * i + 1]["end"]} for i in range(3)]}
        for i, s in enumerate(SIDS):
            paint(cls.proj, s, 90 + 120 * i, (20 + 25 * i, 28, 60))
        cls.out = os.path.join(cls.proj, "work", "video.mp4")
        cls.first = cls.build(cls.out)

    @classmethod
    def build(cls, out, preset="capcut_box", fn=shotcomp.render):
        cap = autocaptions.Layer(cls.vo, preset, cls.sb["style_resolved"], sb=cls.sb)
        kw = {} if fn is compose.render else {"log": lambda _m: None}
        return fn(cls.proj, cls.sb, cls.tl, textfx.Layer(cls.sb, []), {}, lambda _s: None, None, out, captions=cap, **kw)

    def test_unchanged_builds_nothing(self):
        self.assertEqual(self.build(self.out)["built"], [])

    def test_joined_equals_whole_compose(self):
        whole = os.path.join(self.proj, "work", "whole.mp4")
        self.build(self.out)
        self.build(whole, fn=compose.render)
        idx = [0, N - 1, N, 2 * N - 3, 2 * N - 1, 2 * N, 2 * N + 3, 3 * N - 1]
        (na, a), (nb, b) = read(self.out, idx), read(whole, idx)
        self.assertEqual((na, nb), (3 * N, 3 * N))
        self.assertLess(max(float(((x - y) ** 2).mean()) for x, y in zip(a, b)), 1.0)

    def test_repainted_shot_touches_only_itself_and_its_transition(self):
        self.build(self.out)
        paint(self.proj, "C01", 300, (10, 60, 40))
        try:
            self.assertEqual(self.build(self.out)["built"], ["C01"])            # cắt cứng: không có đoạn chuyển cảnh
            paint(self.proj, "C03", 40, (70, 20, 20))
            built = self.build(self.out)["built"]
            self.assertIn("C03", built)
            self.assertLessEqual(set(built), {"C03", "C02-C03"})
        finally:
            paint(self.proj, "C01", 90, (20, 28, 60))
            paint(self.proj, "C03", 330, (70, 28, 60))
        self.assertEqual([x for x in self.build(self.out)["built"] if "-" not in x], [])   # quay về bản cũ còn trong kho

    def test_caption_preset_recomposes_without_drawing(self):
        self.build(self.out)
        before = {s: os.stat(os.path.join(codeshot.frames_dir(self.proj, s), "f0000.jpg")).st_mtime_ns for s in SIDS}
        with mock.patch.object(coderender, "render", side_effect=AssertionError("không được vẽ lại")):
            self.assertTrue(set(SIDS) <= set(self.build(self.out, preset="karaoke_pop")["built"]))
        after = {s: os.stat(os.path.join(codeshot.frames_dir(self.proj, s), "f0000.jpg")).st_mtime_ns for s in SIDS}
        self.assertEqual(before, after)

    def test_dead_workers_fall_back_to_serial(self):
        class Dead:                                              # tiến trình con chết lúc khởi động
            def __init__(self, *_a, **_k): pass
            def __enter__(self): raise shotcomp.BrokenProcessPool("chết")
            def __exit__(self, *_a): return False
        work = os.path.join(self.proj, "work")
        self.build(self.out)
        for s in ("C01", "C02"):
            os.remove(shotstore.clip(work, s, shotstore.load(work, s)["current"]))
        with mock.patch.object(shotcomp, "ProcessPoolExecutor", Dead):
            self.assertEqual(sorted(self.build(self.out)["built"]), ["C01", "C02"])

    def test_deleted_clip_rebuilds_alone(self):
        self.build(self.out)
        work = os.path.join(self.proj, "work")
        os.remove(shotstore.clip(work, "C02", shotstore.load(work, "C02")["current"]))
        self.assertEqual(self.build(self.out)["built"], ["C02"])


class Dependencies(unittest.TestCase):
    def names(self, j):
        return {shotdeps.rel(p) for p in shotdeps.engine_files(j)}

    def test_scene_file_only_reaches_shots_that_draw_it(self):
        from engines import html
        scene = self.names(job("scene"))
        self.assertIn("engines/html/beats/scene.js", scene)
        other = next(b for b in html.BEATS if "engines/html/beats/scene.js" not in self.names(job(b)))
        self.assertTrue({"engines/html/core.js", "engines/html/rig2d.js"} <= scene & self.names(job(other)))
        spine = {**job(other), "spine": {"next": {"scene": "scene"}}}            # ô hàng xóm cũng được vẽ
        self.assertIn("engines/html/beats/scene.js", self.names(spine))

    def test_engine_rev_follows_file_content(self):
        real = shotdeps.file_sha

        def rev(j, changed):
            with mock.patch.object(shotdeps, "file_sha",
                                   lambda p: "new" if shotdeps.rel(p) == changed else real(p)):
                return shotdeps.digest(shotdeps.collect(j))
        a, b = job("scene"), job("outro")
        f = "engines/html/beats/scene.js"
        self.assertNotEqual(rev(a, f), rev(a, None))
        self.assertEqual(rev(b, f), rev(b, None))
        self.assertNotEqual(rev(b, "engines/html/core.js"), rev(b, None))


class NeighbourOnly(unittest.TestCase):
    def spine(self, text, **kw):
        nb = {"scene": "scene", "params": {"t": text}, "n": 50, "tile": {"x": 1, "y": 0, "s": 1, "r": 0}}
        return {**job(a=1), "frames": 90, "spine": {"L": 9, "next": nb}, **kw}

    def test_only_flight_frames(self):
        got = coderender.edge_frames(self.spine("a"), self.spine("b"))
        self.assertEqual((min(got), max(got)), (77, 89))

    def test_anything_else_redraws_all(self):
        self.assertIsNone(coderender.edge_frames(self.spine("a"), self.spine("b", params={"a": 2})))
        self.assertIsNone(coderender.edge_frames(self.spine("a"), self.spine("b", engine_rev="x")))
        self.assertIsNone(coderender.edge_frames(job(), self.spine("b")))


class Store(unittest.TestCase):
    def setUp(self):
        self.work = tempfile.mkdtemp(prefix="shotstore_")
        self.addCleanup(shutil.rmtree, self.work, True)

    def add(self, v, h, j="j1"):
        os.makedirs(shotstore.shot_dir(self.work, "C01"), exist_ok=True)
        for ext in (".mkv", ".npz"):
            open(shotstore.clip(self.work, "C01", v)[:-4] + ext, "w").close()
        return shotstore.commit(self.work, "C01", v, h, job=j)

    def test_keeps_newest_versions_and_finds_by_hash(self):
        keep = shotstore.cfg()["keep_versions"]
        for i in range(1, keep + 3):
            self.add(f"v{i:03d}", f"h{i}")
        rec = shotstore.load(self.work, "C01")
        self.assertEqual((len(rec["versions"]), rec["current"]), (keep, f"v{keep + 2:03d}"))
        self.assertIsNone(shotstore.find(self.work, "C01", "h1"))
        self.assertEqual(shotstore.find(self.work, "C01", f"h{keep}"), f"v{keep:03d}")
        self.assertEqual(shotstore.next_version(self.work, "C01"), f"v{keep + 3:03d}")

    def test_approval_belongs_to_content(self):
        self.add("v001", "h1")
        shotstore.mark(self.work, "C01", status="approved", job="j1")
        self.assertEqual(self.add("v002", "h2", "j1")["status"], "approved")     # chỉ đổi phụ đề: vẫn là hình đã duyệt
        self.assertEqual(self.add("v003", "h3", "j2")["status"], "draft")

    def test_pin_keeps_old_code_until_params_change(self):
        frames = os.path.join(self.work, "frames")
        os.makedirs(frames)
        old = {**job(a=1), "engine_rev": "old"}
        with open(os.path.join(frames, "_job.hash"), "w", encoding="utf-8") as fh:
            fh.write(coderender.job_hash(old))
        shotstore.pin(self.work, "C01", "old", "c1")
        j = {**job(a=1), "engine_rev": "new"}
        self.assertTrue(shotcomp.apply_pin(self.work, "C01", j, frames, log=lambda _m: None))
        self.assertEqual(j["engine_rev"], "old")
        j = {**job(a=2), "engine_rev": "new"}
        self.assertFalse(shotcomp.apply_pin(self.work, "C01", j, frames, log=lambda _m: None))
        self.assertEqual((j["engine_rev"], shotstore.pins(self.work)), ("new", {}))


class TimelineLock(unittest.TestCase):
    def setUp(self):
        self.work = tempfile.mkdtemp(prefix="tlock_")
        self.addCleanup(shutil.rmtree, self.work, True)

    def case(self, ns, vos=None):
        sb = {"shots": [{"id": f"C{i + 1:02d}", "vo": (vos or {}).get(i, f"line {i}"), "target_sec": 2}
                        for i in range(len(ns))]}
        at, segs, words, lines = 0, [], [], []
        for i, n in enumerate(ns):
            segs.append({"sid": f"C{i + 1:02d}", "index": i, "start_f": at, "n": n, "dur": n / FPS})
            w = {"w": f"w{i}", "start": at / FPS + 0.1, "end": at / FPS + 0.5}
            words.append(w)
            lines.append({"shots": [i], "words": [w]})
            at += n
        tl = {"segments": segs, "frames": at, "duration": at / FPS}
        vo = {"words": words, "lines": lines}
        return timeline_lock.apply(self.work, tl, sb, vo), tl, vo

    def test_one_new_line_keeps_the_other_shots(self):
        self.case([60, 61, 60, 59])
        got, tl, vo = self.case([60, 75, 61, 59], {1: "a longer line"})
        self.assertEqual(got["moved"], ["C02"])
        self.assertEqual([s["n"] for s in tl["segments"]], [60, 75, 60, 59])
        self.assertAlmostEqual(vo["words"][2]["start"], 135 / FPS + 0.1, places=3)

    def test_never_drifts_from_the_voice(self):
        self.case([60] * 12)
        _, tl, _ = self.case([61] * 12)                          # mỗi shot dài thêm một khung: khoá không được dồn lệch
        for i, s in enumerate(tl["segments"]):
            self.assertLessEqual(abs(s["start_f"] - 61 * i), timeline_lock.TOL_F)
        self.assertEqual(tl["frames"], sum(s["n"] for s in tl["segments"]))


class TextAudit(unittest.TestCase):
    def test_reads_text_again_only_when_the_job_changes(self):
        d = tempfile.mkdtemp(prefix="audit_")
        self.addCleanup(shutil.rmtree, d, True)
        jp, calls = os.path.join(d, "job.json"), []

        def fn(_p, frames):
            calls.append(list(frames))
            im = Image.new("RGB", (40, 20), (9, 9, 9))
            return {"crops": [(3, "HELLO", im, None), (4, "YOU", im, im)], "overlaps": [], "boxes": [], "on_object": []}

        def ask(frames=(3, 4), **kw):
            with open(jp, "w", encoding="utf-8") as fh:
                json.dump({**job(a=1), "engine_rev": "r1", **kw}, fh)
            with mock.patch.object(shotdeps, "enabled", lambda: True):
                return auditcache.text_audit(jp, list(frames), fn)
        a, b = ask(), ask()
        self.assertEqual(len(calls), 1)
        self.assertEqual([c[:2] for c in a["crops"]], [c[:2] for c in b["crops"]])
        self.assertEqual(np.asarray(b["crops"][1][3]).tolist(), np.asarray(a["crops"][1][3]).tolist())
        self.assertIsNone(b["crops"][0][3])
        ask(engine_rev="r2")
        ask(frames=(5,), engine_rev="r2")
        self.assertEqual(len(calls), 3)


class CodeRev(unittest.TestCase):
    def test_stage_groups_exist_and_are_split(self):
        from vidlib.pipeline import helpers
        revs = {g: helpers.code_rev(g) for g in helpers.CODE_GROUPS}
        self.assertEqual(len(set(revs.values())), len(revs), json.dumps(revs))


if __name__ == "__main__":
    unittest.main()
