"""PHẦN E3 — Nhoè màn trập (chỉ frame nhanh, có trần thời gian) + move máy dựng từ config/camera_moves.json."""
# ruff: noqa: E501  — các khối JS nhúng (chạy trong Node) giữ nguyên dòng dài để so khớp nguyên văn code cũ của stage.js

import json
import os
import re
import shutil
import subprocess
import unittest

from engines.js_source import js_source
from engines import adapter
from vidlib.common import ROOT
from vidlib.render import coderender

NEW_MOVES = ("pov", "over_shoulder", "hands_ecu", "follow_lock", "crash_zoom", "handheld", "snap_tilt")
OLD_MOVES = ("push_in", "pull_out", "orbit_slow", "crane_down", "rack", "macro_slide")


def _read(*parts):
    if parts[0] == "engines" and parts[-1].endswith(".js"):          # file đã tách: đọc cả các phần
        return js_source(*parts[1:])
    with open(os.path.join(ROOT, *parts), encoding="utf-8") as fh:
        return fh.read()


def _node(code):
    r = subprocess.run(["node", "--input-type=module", "-e", code], cwd=ROOT, capture_output=True, text=True,
                       encoding="utf-8", timeout=120)
    if r.returncode != 0:
        raise AssertionError(r.stderr[-2000:])
    return json.loads(r.stdout.strip().splitlines()[-1])


# Bản sao NGUYÊN VĂN chuỗi if/else move cũ của stage.js (trước E3) — để chứng minh dữ liệu mới cho keyframe y hệt.
OLD_REF = r"""
function oldKeys(mv, E) {
  const { OFF, N, camFov, lookC, d0, az0, el0, ease, ptAt, tb, spanR, CAM } = E;
  const fMid = OFF + Math.round((N - 1) * 0.5), fEnd = OFF + N - 1;
  let keys, focus;
  if (mv === 'push_in') {
    keys = [
      { f: OFF, pos: ptAt(az0 - 6, el0, d0 * 1.18), look: lookC, fov: camFov },
      { f: fMid, pos: ptAt(az0, el0 - 1, d0 * 1.0), look: lookC, fov: camFov, ease },
      { f: fEnd, pos: ptAt(az0 + 8, el0 - 2, d0 * 0.82), look: lookC, fov: camFov, ease },
    ];
  } else if (mv === 'pull_out') {
    keys = [
      { f: OFF, pos: ptAt(az0 - 4, el0 - 2, d0 * 0.80), look: lookC, fov: camFov },
      { f: fMid, pos: ptAt(az0 + 2, el0, d0 * 1.02), look: lookC, fov: camFov, ease },
      { f: fEnd, pos: ptAt(az0 + 10, el0 + 3, d0 * 1.28), look: lookC, fov: camFov, ease },
    ];
  } else if (mv === 'orbit_slow') {
    const ang = CAM.angle ?? 75;
    keys = [0, 1 / 3, 2 / 3, 1].map((u) => ({
      f: OFF + Math.round(u * (N - 1)),
      pos: ptAt(az0 - ang * 0.5 + ang * u, el0 + Math.sin(u * Math.PI) * 3, d0 * (1.06 - 0.12 * u)),
      look: lookC, fov: camFov, ease,
    }));
  } else if (mv === 'crane_down') {
    keys = [
      { f: OFF, pos: ptAt(az0, el0 + 28, d0 * 1.12), look: lookC, fov: camFov },
      { f: fMid, pos: ptAt(az0 + 5, el0 + 12, d0 * 0.98), look: lookC, fov: camFov, ease },
      { f: fEnd, pos: ptAt(az0 + 10, Math.max(2, el0 - 4), d0 * 0.88), look: lookC, fov: camFov, ease },
    ];
  } else if (mv === 'rack') {
    keys = [
      { f: OFF, pos: ptAt(az0, el0, d0 * 1.03), look: lookC, fov: camFov },
      { f: fEnd, pos: ptAt(az0 + 4, el0, d0 * 0.96), look: lookC, fov: camFov, ease },
    ];
  } else if (mv === 'macro_slide') {
    const topY = CAM.look ? lookC[1] : (tb.isEmpty() ? lookC[1] : tb.max.y);
    const slideD = CAM.dist ?? Math.max(0.32, spanR * 0.65);
    const slideSpan = CAM.span ?? slideD * 0.34;
    const lk = [lookC[0], topY, lookC[2]];
    keys = [
      { f: OFF, pos: [lk[0] + slideSpan, topY + slideD * 0.22, lk[2] + slideD * 0.85], look: [lk[0] - slideSpan * 0.12, topY + slideD * 0.04, lk[2]], fov: camFov },
      { f: fMid, pos: [lk[0] + slideSpan * 0.30, topY + slideD * 0.19, lk[2] + slideD * 0.76], look: [lk[0] - slideSpan * 0.08, topY + slideD * 0.04, lk[2]], fov: camFov, ease },
      { f: fEnd, pos: [lk[0] - slideSpan * 0.20, topY + slideD * 0.17, lk[2] + slideD * 0.68], look: [lk[0] - slideSpan * 0.05, topY + slideD * 0.04, lk[2]], fov: camFov, ease },
    ];
    focus = slideD * 0.85;
  } else {
    keys = [
      { f: OFF, pos: ptAt(az0, el0, d0), look: lookC, fov: camFov },
      { f: fEnd, pos: ptAt(az0 + 8, el0, d0 * 0.92), look: lookC, fov: camFov, ease },
    ];
  }
  return { keys, focus };
}
"""


@unittest.skipUnless(shutil.which("node"), "cần node")
class TestCameraMovesData(unittest.TestCase):
    def setUp(self):
        self.table = adapter.camera_moves_table()

    def test_table_has_old_and_seven_new_moves(self):
        for m in OLD_MOVES + NEW_MOVES:
            self.assertIn(m, self.table["moves"], m)
            self.assertIn(m, adapter.CAMERA_MOVES)
        self.assertNotIn("_doc", self.table)

    def test_old_moves_identical_to_previous_hardcoded_chain(self):
        out = _node(f"""
import * as THREE from './vendor/three/three.module.js';
import * as CM from './engines/three/camera_moves.js';
{OLD_REF}
const T = {json.dumps(self.table)};
const deg = (a) => a * Math.PI / 180;
const res = {{}};
for (const [mv, CAM] of [['push_in', {{}}], ['pull_out', {{}}], ['orbit_slow', {{ angle: 90 }}], ['orbit_slow', {{}}],
                         ['crane_down', {{ elev: 3 }}], ['rack', {{}}], ['macro_slide', {{}}], ['macro_slide', {{ dist: 0.5, span: 0.1 }}],
                         ['nope', {{}}]]) {{
  for (const [OFF, N] of [[0, 90], [12, 47]]) {{
    const spec = CM.moveSpec(T, mv);
    const lookC = [0.1, 0.7, -0.2], tb = new THREE.Box3(new THREE.Vector3(-0.2, 0.1, -0.3), new THREE.Vector3(0.3, 0.9, 0.1));
    const el0 = CAM.elev ?? spec.elev ?? 14;
    const ptAt = (az, el, dd, c = lookC) => [c[0] + dd * Math.sin(deg(az)) * Math.cos(deg(el)), c[1] + dd * Math.sin(deg(el)),
      c[2] + dd * Math.cos(deg(az)) * Math.cos(deg(el))];
    const E = {{ THREE, OFF, N, camFov: 31.5, lookC, d0: 2.3, az0: 18, el0, ease: 'sine', ptAt, tb, spanR: 0.8, CAM, fallback: T.fallback }};
    const a = CM.buildKeys(spec, E), b = oldKeys(mv, E);
    const diff = JSON.stringify(a.keys) === JSON.stringify(b.keys) ? 0 : Math.max(...a.keys.flatMap((k, i) =>
      ['pos', 'look'].flatMap((q) => k[q].map((v, j) => Math.abs(v - b.keys[i][q][j])))));
    res[mv + JSON.stringify(CAM) + OFF] = {{ n: [a.keys.length, b.keys.length], diff,
      f: JSON.stringify(a.keys.map((k) => [k.f, k.fov, k.ease])) === JSON.stringify(b.keys.map((k) => [k.f, k.fov, k.ease])),
      focus: [a.focus ?? null, b.focus ?? null] }};
  }}
}}
console.log(JSON.stringify(res));
""")
        for name, r in out.items():
            self.assertEqual(r["n"][0], r["n"][1], name)
            self.assertLess(r["diff"], 1e-12, name)
            self.assertTrue(r["f"], name)
            self.assertEqual(r["focus"][0], r["focus"][1], name)

    def test_new_moves_build_valid_keys(self):
        out = _node(f"""
import * as THREE from './vendor/three/three.module.js';
import * as CM from './engines/three/camera_moves.js';
const T = {json.dumps(self.table)};
const deg = (a) => a * Math.PI / 180;
// nhân vật giả: thân + đầu + 2 slot tay, đứng ở gốc, vật đích ở trước mặt
const g = new THREE.Group(); const body = new THREE.Mesh(new THREE.BoxGeometry(0.4, 1.7, 0.25)); body.position.y = 0.85; g.add(body);
const head = new THREE.Object3D(); head.position.set(0, 1.62, 0); g.add(head);
const hr = new THREE.Object3D(); hr.position.set(0.18, 1.0, 0.3); g.add(hr); const hl = new THREE.Object3D(); hl.position.set(-0.18, 1.0, 0.3); g.add(hl);
const who = {{ id: 'cook', o: {{ g, joints: {{ headMesh: head }}, slots: {{ hand_r: hr, hand_l: hl }} }} }};
const lookC = [0, 0.95, 0.5];
const rig = CM.rigAnchors(THREE, who, lookC);
const res = {{ rig: {{ eye: rig.eye.toArray(), hands: rig.hands.toArray(), h: rig.h, fwd: rig.fwd.toArray() }} }};
for (const mv of {json.dumps(list(NEW_MOVES))}) {{
  const spec = CM.moveSpec(T, mv);
  const ptAt = (az, el, dd, c = lookC) => [c[0] + dd * Math.sin(deg(az)) * Math.cos(deg(el)), c[1] + dd * Math.sin(deg(el)),
    c[2] + dd * Math.cos(deg(az)) * Math.cos(deg(el))];
  const E = {{ THREE, OFF: 0, N: 75, camFov: 30, lookC, d0: 2.0, az0: 18, el0: 14, ease: 'sine', ptAt, spanR: 0.3, CAM: {{}},
    rig: spec.mode === 'rig' ? rig : null, centerAt: (f) => [f * 0.01, 0.5, 0], tb: new THREE.Box3(), fallback: T.fallback }};
  const out = CM.buildKeys(spec, E);
  res[mv] = {{ keys: out.keys, blur: CM.blurWindow(spec, out.keys), hh: !!CM.handheldSpec(T, spec, {{}}),
    lens: CM.lensFor(spec, false), film: CM.lensFor(spec, true), ap: spec.aperture ?? null }};
}}
const hh = CM.handheldSpec(T, CM.moveSpec(T, 'push_in'), {{ handheld: true, seed: 3 }});
const o1 = CM.handheldOffset(40, hh, 30, [], 2), o2 = CM.handheldOffset(40, hh, 30, [], 2), o3 = CM.handheldOffset(40, hh, 30, [38], 2);
const amp = (o) => Math.hypot(...o.dp);
const cam = CM.applyHandheld({{ pos: [0, 1, 2], look: [0, 1, 0], fov: 30 }}, 40, hh, 30, []);
res.hhTest = {{ same: JSON.stringify(o1) === JSON.stringify(o2), a1: amp(o1), a3: amp(o3), moved: cam.pos[0] !== 0,
  noHH: CM.handheldSpec(T, CM.moveSpec(T, 'push_in'), {{}}) }};
console.log(JSON.stringify(res));
""")
        rig = out["rig"]
        self.assertAlmostEqual(rig["eye"][1], 1.62, places=3)
        self.assertAlmostEqual(rig["hands"][1], 1.0, places=3)
        self.assertGreater(rig["fwd"][2], 0.9)                   # nhìn về phía vật
        for mv in NEW_MOVES:
            ks = out[mv]["keys"]
            self.assertGreaterEqual(len(ks), 2, mv)
            fs = [k["f"] for k in ks]
            self.assertEqual(fs, sorted(fs), mv)
            self.assertEqual(fs[0], 0, mv)
            self.assertEqual(fs[-1], 74, mv)
            for k in ks:
                self.assertEqual(len(k["pos"]), 3)
                self.assertTrue(all(isinstance(v, (int, float)) for v in k["pos"] + k["look"]), mv)
            # lens film_day: cận cảnh 50–100 mm; pov là cú máy chủ quan góc rộng hơn (35 mm, thấy tay tiền cảnh)
            self.assertGreaterEqual(out[mv]["film"], 35 if mv == "pov" else 50, mv)
            self.assertLessEqual(out[mv]["film"], 100, mv)
        pov = out["pov"]["keys"][0]
        self.assertAlmostEqual(pov["pos"][1], 1.62, delta=0.05)   # máy ở tầm mắt nhân vật
        self.assertGreater(pov["pos"][2], 0)                      # ra trước mặt, không nằm trong đầu
        osh = out["over_shoulder"]["keys"][0]
        self.assertLess(osh["pos"][2], rig["eye"][2])             # sau vai
        ecu = out["hands_ecu"]["keys"][0]
        self.assertAlmostEqual(ecu["look"][1], rig["hands"][1], delta=0.05)   # nhìn vào vùng hai tay
        self.assertNotEqual(ecu["look"], rig["hands"])            # không nhắm khoảng trống giữa hai tay (khung chứa cả 2)
        import math
        dist = math.dist(ecu["pos"], ecu["look"])
        half_w = dist * math.tan(math.radians(15)) * 9 / 16              # FOV dọc 30° của test, khung 9:16
        self.assertGreaterEqual(half_w * 2, 0.2)                          # tay làm việc + vật lọt chiều ngang
        self.assertLess(dist, 1.5)                                         # vẫn là cận cảnh
        fol = out["follow_lock"]["keys"]
        self.assertGreater(fol[-1]["look"][0], fol[0]["look"][0])  # bám vật đang chạy
        cz = out["crash_zoom"]
        self.assertIsNotNone(cz["blur"])
        self.assertTrue(6 <= cz["blur"][1] - cz["blur"][0] <= 10, cz["blur"])
        self.assertTrue(out["handheld"]["hh"])
        st = out["snap_tilt"]["keys"]
        self.assertGreater(st[0]["look"][1], st[-1]["look"][1])  # nhìn lên rồi gập xuống
        self.assertLessEqual(st[2]["f"] - st[1]["f"], 8)
        h = out["hhTest"]
        self.assertTrue(h["same"])                                # tất định theo seed
        self.assertGreater(h["a3"], h["a1"])                      # biên độ tăng theo nhịp
        self.assertLess(h["a1"], 0.05)                            # rung nhỏ
        self.assertTrue(h["moved"])
        self.assertIsNone(h["noHH"])


class TestStageAndJobWiring(unittest.TestCase):
    def test_stage_has_no_move_name_branches(self):
        st = _read("engines", "three", "scenes", "stage.js")
        for m in OLD_MOVES + NEW_MOVES:
            self.assertNotRegex(st, rf"===\s*'{m}'", m)
        self.assertIn("CM.buildKeys(MV", st)
        self.assertIn("CM.applyHandheld(", st)
        self.assertNotIn("('push_in', 'pull_out'", _read("engines", "adapter.py"))

    def test_job_embeds_camera_table_and_blur_only_when_used(self):
        tmp = os.path.join(ROOT, "projects", "_tmp_e3_job")
        try:
            eng = adapter.ThreeEngine()
            jobs = {}
            cases = {"plain": {"props": [{"id": "a", "type": "box"}]},
                     "cam": {"props": [{"id": "a", "type": "box"}], "camera": {"move": "crash_zoom", "of": "a"}},
                     "blur": {"props": [{"id": "a", "type": "box"}], "shutter_blur": True},
                     "film": {"props": [{"id": "a", "type": "box"}], "film_look": True}}
            for tag, prm in cases.items():
                work = os.path.join(tmp, tag)
                os.makedirs(work, exist_ok=True)
                eng.job(adapter.ShotSpec(sid="C01", engine="three", scene="stage", params=prm, frames=30,
                                         style="cinema3d-night", work=work))
                with open(os.path.join(work, "job.json"), encoding="utf-8") as fh:
                    jobs[tag] = json.load(fh)
            self.assertNotIn("camera_moves", jobs["plain"])
            self.assertNotIn("shutter_blur", jobs["plain"])
            self.assertIn("crash_zoom", jobs["cam"]["camera_moves"]["moves"])
            self.assertTrue(jobs["blur"]["shutter_blur"])
            self.assertEqual(jobs["blur"]["motion_blur_subframes"], 6)
            self.assertIn("max_sec_per_video_sec", jobs["blur"]["render_budget"])
            self.assertTrue(jobs["film"]["shutter_blur"])                 # film_look kéo theo nhoè
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_validation(self):
        ok = {"props": [{"id": "cook"}, {"id": "pan"}], "camera": {"move": "pov", "from": "cook", "of": "pan"}}
        self.assertEqual([e for e in adapter.validate_three("stage", ok) if "camera" in e], [])
        bad = {"props": [{"id": "pan"}], "camera": {"move": "dolly_wobble", "from": "ghost", "handheld": "yes"}}
        errs = [e for e in adapter.validate_three("stage", bad) if "camera" in e]
        self.assertEqual(len(errs), 3, errs)


class TestShutterBlurWiring(unittest.TestCase):
    def test_main_js_blurs_only_fast_frames_with_budget(self):
        m = _read("engines", "three", "main.js")
        self.assertIn("window.screenSpeed = (f)", m)
        self.assertRegex(m, r"speed <= BLUR\.thr")
        self.assertIn("f - 0.25 + (0.5 * (k + 0.5)) / n", m)        # góc trập 180°: khung con đều trong [f−¼, f+¼]
        self.assertIn("JOB.motion_blur_subframes", m)
        self.assertIn("BLUR.n = 3; BLUR.degraded = true", m)        # vượt trần → 6 → 3
        self.assertIn("window.renderStats", m)
        self.assertTrue(re.search(r"if \(!BLUR_ON && !st\.blur\) \{ window\.outCanvas = baseOut; return renderOnce\(f, st\); \}", m))

    def test_worker_stats_merge(self):
        st = coderender.merge_render_stats([
            {"motion_blur_frames": 3, "motion_blur_subframes": 6, "motion_blur_sec": 1.5, "motion_blur_degraded": False},
            {"motion_blur_frames": 2, "motion_blur_subframes": 3, "motion_blur_sec": 0.75, "motion_blur_degraded": True},
            None])
        self.assertEqual(st, {"motion_blur_frames": 5, "motion_blur_subframes": 3, "motion_blur_sec": 2.25,
                              "motion_blur_degraded": True})
        self.assertEqual(coderender.merge_render_stats([None, {}]), {})


if __name__ == "__main__":
    unittest.main()


class TestFrameFillKeepsFocus(unittest.TestCase):
    """KIỂM E: frame fill dời máy → mặt phẳng nét dời theo (chỉ khi film_look), để cận tay không nhoè cả khung."""

    def test_focus_follows_frame_fill_only_with_film_look(self):
        with open(os.path.join(ROOT, "engines", "three", "main.js"), encoding="utf-8") as fh:
            src = fh.read()
        self.assertIn("const FILM_LOOK_ON = Boolean(JOB.film_look || (JOB.params && JOB.params.film_look));", src)
        self.assertIn("if (FILM_LOOK_ON && st.dof && st.dof.focus > 0) st.dof = { ...st.dof, focus: Math.max(0.05, "
                      "st.dof.focus + (desiredDist - dist)) };", src)
