"""D-055: cầu nối three.js → Blender. Kiểm phần thuần Python và phép tính máy lướt; không cần Blender."""

import json
import os
import re
import shutil
import subprocess
import tempfile
import unittest
from unittest import mock

from PIL import Image

from scripts import blender_films
from vidlib.common import save_json
from vidlib.core import assets3d
from vidlib.qa.checks import jitter
from vidlib.render import bridge, closeups, coderender

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class SpecTest(unittest.TestCase):
    def test_only_films_that_ask_for_blender(self):
        self.assertFalse(bridge.wanted({"params": {"flight": []}}))
        self.assertFalse(bridge.wanted({}))
        self.assertTrue(bridge.wanted({"params": {"blender": {"set": "living_room"}}}))

    def test_blender_films_credit_the_body_model(self):
        self.assertIn("BodyParts3D", assets3d.cc_by_credits_block({"takes": {"T1": {"blender": {"set": "living_room"}}}}))
        self.assertEqual(closeups.credits({"takes": {"T1": {}}}), [])
        both = closeups.credits({"takes": {"T1": {"blender": {"film": "x", "credits": ["100style"]}}}})
        self.assertEqual([c.split()[0] for c in both], ["BodyParts3D,", "Motion:"])

    def test_word_marks_become_local_frames(self):
        params = {
            "blender": {"side": "L", "wave": [{"shot": "C02", "u": 0.5, "v": 1}, {"shot": "C01", "u": 0, "v": 0}]},
            "clock": {"offset": 60, "shots": {"C01": [0, 60], "C02": [60, 101]}},
            "soul": {"skin": "#C98F6B", "shirt": "#C9902F"},
        }
        spec = bridge.spec_of(params)
        self.assertEqual(spec["wave"], [(-60, 0.0), (50.0, 1.0)])
        self.assertEqual((spec["start"], spec["total"]), (60, 161))
        self.assertEqual(spec["hero"], {"skin": "#C98F6B", "shirt": "#C9902F"})
        self.assertEqual(params["blender"]["wave"][0]["shot"], "C02")  # không sửa bản gốc

    def test_acted_film_counts_in_film_frames(self):
        params = {
            "blender": {
                "cams": [
                    {"stage": "room", "keys": [{"shot": "C01", "u": 0, "pos": [0, 0, 0], "look": [0, 1, 0], "lens": 30}]},
                    {
                        "stage": "nerve",
                        "keys": [{"shot": "C02", "u": 0.5, "pos": [0, 0, 0], "look": [1, 0, 0], "lens": 24}],
                        "chip": [0.5, 0.3],
                    },
                ],
                "act": {
                    "keys": [{"shot": "C02", "u": 0, "pose": {"toeL": 1}, "dur": 9, "late": 4}],
                    "dangle": [{"side": "L", "from": {"shot": "C01", "u": 0}, "to": {"shot": "C02", "u": 0}}],
                },
            },
            "clock": {"offset": 60, "shots": {"C01": [0, 60], "C02": [60, 101]}},
        }
        spec = bridge.spec_of(params)
        self.assertEqual([c["keys"][0]["f"] for c in spec["cams"]], [0, 110])
        self.assertNotIn("u", spec["cams"][0]["keys"][0])
        self.assertEqual(spec["act"]["keys"], [[64, {"toeL": 1}, 9]])
        self.assertEqual(spec["act"]["dangle"], [["L", 0, 60]])
        self.assertEqual(bridge.chip_at(spec, 49), [0.5, 0.18])  # khung 109 của phim: vẫn góc máy đầu
        self.assertEqual(bridge.chip_at(spec, 50), [0.5, 0.3])
        self.assertIsNone(bridge.chip_at({"start": 0}, 5))

    def test_only_a_film_that_asks_is_drawn_finer(self):
        self.assertEqual(bridge.finer({}, 75, 10, True), (75, 10))
        self.assertEqual(bridge.finer({"real": {}}, 75, 10, True), (100, 16))   # `REAL = {}` là bật với số mặc định
        self.assertEqual(bridge.finer({"real": {"samples": 24}}, 75, 10, True), (100, 24))
        self.assertEqual(bridge.finer({"real": {"samples": 24}}, 35, 8, False), (35, 8))   # bản thử vẫn nhanh

    def test_dust_near_the_lens_is_too_big_and_far_dust_is_not(self):
        import importlib.util  # noqa: PLC0415
        spec = importlib.util.spec_from_file_location("lens", os.path.join(ROOT, "engines", "closeup", "lens.py"))
        lens = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(lens)
        size = [float(lens.blur_px(d, 35, 5, 3.0, 0.0014)) for d in (0.3, 0.6, 2.0, 3.0)]
        self.assertEqual(size, sorted(size, reverse=True))
        self.assertGreater(size[1], lens.LIMIT)
        self.assertLess(size[2], lens.LIMIT)

    def test_rounded_box_keeps_its_size_and_faces_outwards(self):
        import ast  # noqa: PLC0415
        import math  # noqa: PLC0415

        import numpy as np  # noqa: PLC0415
        with open(os.path.join(ROOT, "engines", "closeup", "props_kit.py"), encoding="utf-8") as fh:
            tree = ast.parse(fh.read())
        env = {"np": np, "math": math}
        only = [q for q in tree.body if getattr(q, "name", "") == "round_box"]   # file này cần Blender: chỉ lấy đúng hàm
        exec(compile(ast.Module(only, []), "round_box", "exec"), env)
        for n in (1, 2, 3):
            v, f, nr = env["round_box"]((0.25, 0.06, 0.05), 0.03, n)
            v, nr = np.array(v), np.array(nr)
            np.testing.assert_allclose(np.abs(v).max(0), (0.25, 0.06, 0.05), atol=1e-9)
            np.testing.assert_allclose(np.linalg.norm(nr, axis=1), 1, atol=1e-9)
            for q in f:
                up = np.cross(v[q[1]] - v[q[0]], v[q[2]] - v[q[0]])
                self.assertGreater(float(up @ nr[list(q)].mean(0)), 0)

    def test_fixing_one_sentence_leaves_the_others_alone(self):
        def spec(x):
            cam = lambda f, x=0: {"stage": "room", "keys": [{"f": f, "pos": [x, 0, 0]}]}  # noqa: E731
            return {
                "start": 0,
                "cams": [cam(0), cam(100, x)],
                "act": {"keys": [[5, "A", 9], [150, "B", 9]]},
                "wave": [(0, 0), (40, 1), (160, x)],
            }

        self.assertEqual(bridge.own_part(spec(0), 60)["cams"], bridge.own_part(spec(9), 60)["cams"])
        self.assertEqual(bridge.own_part(spec(0), 60)["act"]["keys"], [[5, "A", 9]])
        self.assertNotEqual(bridge.own_part({**spec(0), "start": 100}, 60), bridge.own_part({**spec(9), "start": 100}, 60))

    def test_quality_checks_know_the_cuts_and_the_face(self):
        def cam(u):
            key = {"shot": "C01", "u": u, "pos": [0, 0, 0], "look": [0, 1, 0]}
            return {"stage": "room", "chip": [0.5, 0.1], "keys": [key]}

        params = {
            "blender": {"set": "living_room", "cams": [cam(0), cam(0.5)], "act": {"base": "SIT", "keys": []}},
            "clock": {"offset": 0, "shots": {"C01": [0, 40]}, "total": 40},
        }
        with tempfile.TemporaryDirectory() as tmp:
            job = os.path.join(tmp, "C01", "job.json")
            os.makedirs(os.path.dirname(job))
            save_json(job, {"params": params, "frames": 40})
            (cut,) = bridge.cuts(params, 40)
            self.assertAlmostEqual(cut, 20, delta=1)
            seg = jitter.with_spine_frames([{"sid": "C01"}], tmp)
            self.assertNotIn("cut_frames", seg[0])
            os.makedirs(os.path.join(tmp, "code", "C01"))
            shutil.copy(job, os.path.join(tmp, "code", "C01", "job.json"))
            self.assertEqual(jitter.with_spine_frames([{"sid": "C01"}], tmp)[0]["cut_frames"], [cut])

            def blend(cmd, **_):
                save_json(cmd[-1], {"0": [10, 20, 30, 40], "99": [0, 0, 1, 1]})
                return mock.Mock(returncode=0)

            three = [{"f": 0, "box": [0, 0, 1080, 1920], "labels": [{"text": "2 MIN", "box": [0, 0, 200, 100]}]}]
            with mock.patch.object(bridge.subprocess, "run", side_effect=blend) as run, mock.patch.object(bridge, "blender"):
                rows = bridge.faces(job, three)
                self.assertEqual(rows, bridge.faces(job, three))
            run.assert_called_once()
        self.assertEqual([(r["f"], r["box"]) for r in rows], [(0, [10, 20, 30, 40])])
        x0, y0, x1, y1 = rows[0]["labels"][0]["box"]
        self.assertAlmostEqual((x0 + x1) / 2, 540)
        self.assertAlmostEqual((y0 + y1) / 2, 192)
        self.assertAlmostEqual((x1 - x0) / (y1 - y0), 2)

    def test_cover_uses_the_clean_blender_frame(self):
        with tempfile.TemporaryDirectory() as tmp:
            os.makedirs(os.path.join(tmp, "blend"))
            Image.new("RGB", (54, 96), (200, 0, 0)).save(os.path.join(tmp, "blend", "f0003.jpg"))
            three = Image.new("RGB", (108, 192), (0, 0, 200))
            (_, drawn, _), (_, kept, _) = bridge.clean(tmp, [(3, three, {}), (9, three, {})])
        self.assertEqual(drawn.size, (108, 192))
        self.assertGreater(drawn.getpixel((50, 90))[0], 150)
        self.assertIs(kept, three)

    def test_split_keeps_every_frame_once_and_in_runs(self):
        shots = [
            {"id": "A", "frames": list(range(50))},
            {"id": "B", "frames": list(range(20))},
            {"id": "C", "frames": list(range(31))},
        ]
        parts = bridge.split(shots, 2)
        self.assertEqual([sum(len(s["frames"]) for s in p) for p in parts], [51, 50])
        got = [(s["id"], f) for p in parts for s in p for f in s["frames"]]
        self.assertEqual(got, [(s["id"], f) for s in shots for f in s["frames"]])
        self.assertEqual(len(bridge.split([{"id": "A", "frames": [3]}], 2)), 1)

    def test_label_lands_on_its_box_and_fades(self):
        chip = Image.new("RGBA", (40, 20), (255, 0, 0, 255))
        im = bridge.label(
            Image.new("RGB", (540, 960)), [{"pic": "p", "a": 0.5, "box": [200, 400, 400, 500], "z": 1}], {"p": chip}
        )
        self.assertEqual(im.getpixel((150, 225))[0], 127)
        self.assertEqual(im.getpixel((90, 225)), (0, 0, 0))


class FootFilmTest(unittest.TestCase):
    """Phim mẫu: mốc máy phải đi tới theo thời gian, cảnh nào cũng có góc máy, góc cuối trùng góc đầu để lặp liền."""

    def setUp(self):
        self.sb = blender_films.foot()
        self.spec = self.sb["takes"]["T1"]["blender"]
        self.words = {s["id"]: [re.sub(r"\W", "", w).lower() for w in s["vo"].split()] for s in self.sb["shots"]}

    def when(self, k):
        i = list(self.words).index(k["shot"])
        if "word" not in k:
            return i + k["u"]
        w = self.words[k["shot"]]
        self.assertIn(k["word"].lower(), w)
        return i + (w.index(k["word"].lower()) + 0.5) / len(w)

    def test_camera_marks_move_forward(self):
        starts = []
        for c in self.spec["cams"]:
            at = [self.when(k) for k in c["keys"]]
            self.assertEqual(at, sorted(set(at)), c)
            self.assertIn(c["stage"], ("room", "nerve", "press", "axon"))
            starts.append(at[0])
        self.assertEqual(starts, sorted(starts))
        self.assertEqual(starts[0], 0)
        self.assertGreaterEqual(len({c["stage"] for c in self.spec["cams"]}), 4)

    def test_last_view_meets_the_first(self):
        a, b = self.spec["cams"][0]["keys"][0], self.spec["cams"][-1]["keys"][-1]
        self.assertEqual([a[k] for k in ("pos", "look", "lens")], [b[k] for k in ("pos", "look", "lens")])


class RouteTest(unittest.TestCase):
    def test_render_many_sends_only_blender_shots_to_blender(self):
        with tempfile.TemporaryDirectory() as d:
            job, out = os.path.join(d, "job.json"), os.path.join(d, "frames")
            save_json(job, {"frames": 3, "width": 1080, "height": 1920, "params": {"blender": {"side": "R"}}})
            with (
                mock.patch.object(coderender, "_pending", return_value=([0, 1, 2], [0, 1, 2])),
                mock.patch.object(bridge, "render", return_value=6.0) as blend,
            ):
                stats = coderender.render_many([(job, out, None)], log=lambda *_a: None)
            blend.assert_called_once()
            self.assertEqual(blend.call_args.args[0], [(job, out, [0, 1, 2])])
            self.assertEqual(stats[0]["gl"], "Blender Cycles")

    def test_final_frames_are_film_size_and_drafts_stay_small(self):
        with tempfile.TemporaryDirectory() as tmp:
            job, out = os.path.join(tmp, "C01", "job.json"), os.path.join(tmp, "C01", "frames")
            os.makedirs(os.path.dirname(job))
            save_json(job, {"params": {"blender": {"set": "living_room"}}, "frames": 1, "width": 108, "height": 192})

            def blend(parts, scale, *_):
                for s in (s for p in parts for s in p):
                    Image.new("RGB", (108 * scale // 100, 192 * scale // 100)).save(os.path.join(s["out"], "f0000.jpg"))

            for scale, want in ((None, (108, 192)), (50, (54, 96))):
                with (
                    mock.patch.object(coderender, "Browser"),
                    mock.patch.object(bridge, "grab", return_value={"tags": {}, "pics": {}}),
                    mock.patch.object(bridge, "spec_of", return_value={}),
                    mock.patch.object(bridge, "_blend", side_effect=blend),
                ):
                    bridge.render([(job, out, [0])], lambda *_: None, scale=scale)
                with Image.open(os.path.join(out, "f0000.jpg")) as im:
                    self.assertEqual(im.size, want)


@unittest.skipUnless(shutil.which("node"), "cần node")
class GlideTest(unittest.TestCase):
    def run_js(self, body):
        code = f"import {{ natural, flightAt }} from './engines/three/flight_camera.js';\n{body}"
        r = subprocess.run(
            ["node", "--input-type=module", "-e", code], cwd=ROOT, capture_output=True, text=True, encoding="utf-8"
        )
        self.assertEqual(r.returncode, 0, r.stderr)
        return json.loads(r.stdout)

    def test_glide_hits_every_mark_and_never_stalls(self):
        got = self.run_js(
            "const F=[0,30,55,100],V=[0,2,1,3];"
            "const at=F.map((f)=>natural(F,V,f)[0]);"
            "const v=[];for(let f=1;f<99.5;f+=0.5)v.push(natural(F,V,f)[1]);"
            "let jump=0;for(let i=2;i<v.length;i++)jump=Math.max(jump,Math.abs(v[i]-2*v[i-1]+v[i-2]));"
            "console.log(JSON.stringify({at,jump}))"
        )
        for a, b in zip(got["at"], [0, 2, 1, 3], strict=True):
            self.assertAlmostEqual(a, b, places=6)
        self.assertLess(got["jump"], 0.002)  # vận tốc không gãy ở mốc


class GpuFault(unittest.TestCase):
    """Card ngã giữa chừng: tự vẽ tiếp đúng khung còn thiếu; lỗi khác thì dừng ngay."""

    def render(self, says, faults):
        out = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, out, True)
        runs = []

        class Fake:
            def __init__(self, cmd, **_kw):
                with open(cmd[-1], encoding="utf-8") as fh:
                    shot = json.load(fh)["shots"][0]
                runs.append(shot["frames"])
                dies = len(runs) <= faults
                draw = shot["frames"][:2] if dies else shot["frames"]
                for f in draw:
                    open(os.path.join(out, f"f{f:04d}.jpg"), "w").close()
                self.stdout = [f"KHUNG C01 {f} 0.1s\n" for f in draw] + ([says + "\n"] if dies else [])
                self.code = int(dies)

            def wait(self):
                return self.code

            def poll(self):
                return self.code

        with (
            mock.patch.object(bridge.subprocess, "Popen", Fake),
            mock.patch.object(bridge.gpuslot, "slot", lambda _k: mock.MagicMock(__enter__=lambda _s: {})),
            mock.patch.object(bridge.gpuslot, "room", lambda _k: None),
            mock.patch.object(bridge, "blender", lambda: "blender"),
            mock.patch.object(bridge.time, "sleep", lambda _s: None),
        ):
            bridge._blend([[{"id": "C01", "out": out, "frames": [0, 1, 2, 3, 4]}]], 10, 1, lambda _t: None, workers=1)
        return runs

    def test_card_fault_continues_with_missing_frames(self):
        runs = self.render("RuntimeError: Error: Illegal address in CUDA queue synchronize", 1)
        self.assertEqual(runs, [[0, 1, 2, 3, 4], [2, 3, 4]])

    def test_scene_error_stops_at_once(self):
        with self.assertRaises(bridge.StudioError):
            self.render("KeyError: 'noa'", 1)


if __name__ == "__main__":
    unittest.main()
