"""D-041 — vật trong sa bàn chuyển động đúng luật: rơi, nảy, chân trụ không trượt, thân bay theo trọng lực."""

import json
import os
import pathlib
import shutil
import subprocess
import unittest

from vidlib.common import ROOT

JS = """
const m = await import(process.argv[1]);
const out = {};
// rơi: so với tích phân số của a = g(1 − v²/vt²)
const num = (h, g, vt) => { let y = 0, v = 0, t = 0; const dt = 1e-5; while (y < h) { v += g * (1 - (v / vt) ** 2) * dt; y += v * dt; t += dt; } return t; };
out.fall = [[1.8, 9.81, 0.85], [1.8, 9.81, 60], [1.2, 1.62, 1e9]].map(([h, g, vt]) => [num(h, g, vt), m.fallTime(h, g, vt > 1e8 ? Infinity : vt)]);
out.left = m.dropHeight(m.fallTime(1.8, 9.81, 60) - 1e-9, 1.8, 9.81, 60, 0.2);
const T0 = m.fallTime(1.8, 9.81); let top = 0; for (let s = 0; s < 0.6; s += 0.001) top = Math.max(top, m.dropHeight(T0 + s, 1.8, 9.81, Infinity, 0.2)); out.bounce = top;
// dáng đi: dựng lại bàn chân từ góc khớp (động học thuận), đo trượt, lún và tầm với
const fk = (q, i) => { const a = q.legs[i], v = (y, z, r) => [y * Math.cos(r) - z * Math.sin(r), y * Math.sin(r) + z * Math.cos(r)], h = v(-0.4, 0, a.hip), k = v(-0.39, 0.04, a.hip + a.knee), J = [q.y - 0.04 + h[0] + k[0], h[1] + k[1]], r = a.hip + a.knee + a.foot; return [[-0.05, -0.06], [-0.05, 0.1]].map(([y, z]) => { const p = v(y, z, r); return [J[0] + p[0], J[1] + p[1]]; }); };
for (const [name, o, slope] of [['walk', m.WALK, 0], ['jog', m.JOG, 0], ['hill', m.DOWNHILL, 9 * Math.PI / 180]]) {
  const N = 2000, tan = Math.tan(slope), g = (z) => -tan * z, R = { slip: 0, sink: 0, air: 0, jump: 0 }; let last = null;
  for (let n = 0; n < N; n++) {
    const d = 5 + n / N * o.S, q = m.gait(d, o, { ground: g, slope }), feet = [0, 1].map((i) => fk(q, i)); let down = 0;
    feet.forEach((pts, i) => { const c = d / o.S - (i ? 0.5 : 0), p = c - Math.floor(c), u = p / o.duty; for (const [y, z] of pts) R.sink = Math.max(R.sink, g(z) - y);
      if (u < 1) { down++; const c0 = Math.floor(c), X = o.S * (c0 + (i ? 0.5 : 0)) + o.S * o.duty / 2 + o.zo, j = u < 0.16 ? 0 : 1; R.slip = Math.max(R.slip, Math.abs(pts[j][1] + d - (X + (j ? 0.1 : -0.06) * Math.cos(slope))), Math.abs(pts[j][0] - g(pts[j][1])) * (j && u < 0.16 ? 0 : 1)); }
      if (last) R.jump = Math.max(R.jump, Math.hypot(pts[1][0] - last[i][1][0], pts[1][1] - last[i][1][1])); });
    if (!down) R.air++; last = feet;
  }
  R.air /= N; out[name] = R;
}
// chạy bộ ngoài đời thật 2,2 m/s: lúc bay hông phải rơi với gia tốc g
const o = m.JOG, h = 1e-3, y = (t) => m.gait(5.1 + (t * o.v), o).y, a = []; for (let t = 0; t < 0.7; t += 0.004) { const s = (2 * (5.1 + t * o.v) / o.S) % 1; if (s > 2 * o.duty + 0.03 && s < 0.97) a.push((y(t + h) - 2 * y(t) + y(t - h)) / h / h); } out.g = [Math.min(...a), Math.max(...a)];
// mốc cách nhau ≤ 1 frame là cú nhảy, không trôi ngược
const T = m.flowTrack([{ f: 0, v: 0 }, { f: 30, v: 9 }, { f: 31, v: 0 }, { f: 60, v: 6 }]); out.back = Math.min(...Array.from({ length: 60 }, (_, f) => (f === 30 ? 0 : T(f + 1) - T(f))));
console.log(JSON.stringify(out));
"""


@unittest.skipUnless(shutil.which("node"), "cần node để chạy hàm JS")
class MotionLawsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        url = pathlib.Path(os.path.join(ROOT, "engines", "three", "props", "motion_laws.js")).as_uri()
        run = subprocess.run(
            ["node", "--input-type=module", "-e", JS, url], capture_output=True, text=True, encoding="utf-8"
        )
        if run.returncode:
            raise AssertionError(run.stderr[-1500:])
        cls.r = json.loads(run.stdout)

    def test_fall_matches_numeric_integration(self):
        for numeric, formula in self.r["fall"]:
            self.assertAlmostEqual(numeric, formula, delta=0.002)
        self.assertAlmostEqual(self.r["left"], 0, places=5)
        self.assertAlmostEqual(self.r["bounce"], 1.8 * 0.2**2, places=3)  # nảy lên e² lần độ cao rơi

    def test_planted_foot_never_slides_or_sinks(self):
        for name in ("walk", "jog", "hill"):
            r = self.r[name]
            self.assertLess(r["slip"], 0.004, name)
            self.assertLess(r["sink"], 0.006, name)
            self.assertLess(r["jump"], 0.02, name)

    def test_walk_always_supported_run_has_flight(self):
        self.assertEqual(self.r["walk"]["air"], 0)
        self.assertGreater(self.r["jog"]["air"], 0.2)
        for a in self.r["g"]:
            self.assertAlmostEqual(a, -9.81, delta=0.1)

    def test_reset_is_a_jump_not_a_rewind(self):
        self.assertGreaterEqual(self.r["back"], -1e-9)


if __name__ == "__main__":
    unittest.main()
