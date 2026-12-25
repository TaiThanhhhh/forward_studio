"""Mô hình tuần 05/01/2027 — xe đạp tự đứng, bảo toàn mô men động lượng, bàn chân trụ đứng yên, clip quay thật đi kèm vật."""

import json
import os
import re
import subprocess
import tempfile
import unittest

from engines import adapter
from vidlib.common import ROOT

JS = """
const base = process.argv[1], { rideOut } = await import(base + 'bike_model.js'), { inertia } = await import(base + 'spin_model.js');
const { stepFeet } = await import(base + 'actor_kit.js');
const ride = (o) => { const S = rideOut(o); return { max: Math.max(...S.map((s) => Math.abs(s.a))), end: Math.abs(S.at(-1).a), turn: Math.sign(S[Math.floor(S.length * 0.05)].a * S[Math.floor(S.length * 0.05)].d) }; };
let slip = 0;                                   // chân đang trụ (chạm đất) không được trượt trên đất khi thân lùi đều
for (let i = 1; i < 400; i++) {
  const d = i * 0.005, was = stepFeet(d - 0.005, 0.3), now = stepFeet(d, 0.3);
  const low = Math.min(...now.map((q) => q.y));
  now.forEach((q, k) => { if (q.y <= low + 1e-6 && was[k].y <= low + 1e-6) slip = Math.max(slip, Math.abs((q.z + d) - (was[k].z + d - 0.005))); });
}
console.log(JSON.stringify({ slow: ride({ v: 1, kick: 0.3, T: 4 }), fast: ride({ v: 5.4, kick: 0.6, T: 8 }), out: inertia(0.74), in: inertia(0.12), slip }));
"""


class BodyModelsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        base = "file:///" + os.path.join(ROOT, "engines", "three", "props").replace("\\", "/") + "/"
        r = subprocess.run(["node", "--input-type=module", "-e", JS, base], capture_output=True, text=True, encoding="utf-8", timeout=60)
        if r.returncode:
            raise AssertionError(r.stderr[-800:])
        cls.got = json.loads(r.stdout)

    def test_fast_bike_recovers_and_slow_bike_falls(self):
        fast, slow = self.got["fast"], self.got["slow"]
        self.assertLess(fast["max"], 0.5)
        self.assertLess(fast["end"], 0.03)
        self.assertGreater(slow["end"], 1.0)

    def test_wheel_steers_into_the_lean(self):
        self.assertEqual(self.got["fast"]["turn"], 1)

    def test_arms_in_spin_at_least_twice_as_fast(self):
        self.assertGreater(self.got["out"] / self.got["in"], 2.0)

    def test_planted_foot_does_not_slide(self):
        self.assertLess(self.got["slip"], 0.0005)

    def test_job_embeds_clips_named_by_a_prop(self):
        with tempfile.TemporaryDirectory() as d:
            spec = adapter.ShotSpec(sid="C01", engine="three", scene="stage", params={"props": [{"id": "m", "type": "seat_person", "clips": ["stand_up"]}]},
                                    frames=2, fps=30, width=108, height=192, style="minimal-studio", work=d)
            out = adapter.get("three").job(spec)
            if not isinstance(out, dict):
                with open(out, encoding="utf-8") as f:
                    out = json.load(f)
        self.assertIn("stand_up", json.dumps(out.get("mocap") or {}))

    def test_models_used_this_week_are_registered(self):
        with open(os.path.join(ROOT, "scripts", "week_2027_01_05.py"), encoding="utf-8") as f:
            used = set(re.findall(r'"type": "(\w+)"', f.read()))
        with open(os.path.join(ROOT, "engines", "three", "props", "dioramas.js"), encoding="utf-8") as f:
            reg = f.read()
        self.assertGreaterEqual(len(used), 7)
        for t in used:
            self.assertRegex(reg, rf"\b{t}\b")


if __name__ == "__main__":
    unittest.main()
