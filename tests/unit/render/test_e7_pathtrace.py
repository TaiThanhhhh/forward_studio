"""PHẦN E7 — Path tracer tuỳ chọn: cờ tắt mặc định, chỉ shot hero đánh dấu + cờ bật mới vào job, quá giờ / thiếu
module / thiếu WebGL2 → rơi về render thường + pathtrace_fallback + QA VÀNG."""

import json
import os
import shutil
import subprocess
import tempfile
import unittest

from engines import adapter
from vidlib.common import ROOT
from vidlib.qa import qagate
from vidlib.qa.checks.pathtrace import check_pathtrace_fallback
from vidlib.qa.runner import resolve_id
from vidlib.render import codeshot, coderender


def _node(code):
    r = subprocess.run(["node", "--input-type=module", "-e", code], cwd=ROOT, capture_output=True, text=True,
                       encoding="utf-8", timeout=60)
    if r.returncode != 0:
        raise AssertionError(r.stderr[-2000:])
    return json.loads(r.stdout.strip().splitlines()[-1])


class TestFlagsAndJob(unittest.TestCase):
    def test_flag_off_by_default_and_budget_present(self):
        with open(os.path.join(ROOT, "brand", "motion_system.json"), encoding="utf-8") as fh:
            ms = json.load(fh)
        self.assertIs(ms.get("pathtrace"), False)
        self.assertGreater(ms["render_budget"]["pathtrace_samples"], 0)
        self.assertGreater(ms["render_budget"]["pathtrace_timeout_sec"], 0)
        with open(os.path.join(ROOT, "config", "pathtrace.json"), encoding="utf-8") as fh:
            cfg = json.load(fh)
        self.assertEqual(cfg["license"], "MIT")
        self.assertTrue(cfg["module"].startswith("vendor/"))           # không vendor sẵn, không vào git

    def _job(self, sb_flags, shot_extra):
        code = {"scene": "stage", "params": {"props": [{"id": "a", "type": "box"}]}}
        sb = {"topic": "t", **sb_flags,
              "shots": [{"id": "C01", "mode": "code", "target_sec": 1.0, **shot_extra, "code": code}]}
        with tempfile.TemporaryDirectory() as proj:
            return adapter.load_job(codeshot.job_for(proj, sb, sb["shots"][0], 10, "cinema3d-night"))

    def test_only_flag_plus_hero_shot_reaches_job(self):
        none = self._job({}, {})
        self.assertNotIn("pathtrace", none)
        self.assertNotIn("pathtrace", none["params"])
        shot_only = self._job({}, {"pathtrace": True})                  # dấu shot nhưng cờ tắt → không gì cả
        self.assertNotIn("pathtrace", shot_only)
        self.assertNotIn("pathtrace", shot_only["params"])
        self.assertNotIn("pathtrace_shot", shot_only["params"])
        flag_only = self._job({"pathtrace": True}, {})                  # cờ bật nhưng shot không phải hero
        self.assertNotIn("pathtrace", flag_only)
        both = self._job({"pathtrace": True}, {"pathtrace": True})
        self.assertTrue(both["pathtrace"])
        self.assertTrue(both["pathtrace_module"].endswith(".js"))
        self.assertIn("pathtrace_samples", both["render_budget"])
        self.assertIn("pathtrace_timeout_sec", both["render_budget"])

    def test_main_js_wires_fallback(self):
        with open(os.path.join(ROOT, "engines", "three", "main.js"), encoding="utf-8") as fh:
            src = fh.read()
        self.assertIn("import * as PTX from './pathtrace.js'", src)
        self.assertIn("if (JOB.pathtrace) {", src)
        self.assertIn("PTX.ptRun(", src)
        self.assertIn("fallBack(res.reason); renderOnce(f, st)", src)   # quá giờ → render WebGL thường ngay frame đó


@unittest.skipUnless(shutil.which("node"), "cần node")
class TestPathTraceLogic(unittest.TestCase):
    def test_plan_load_run_and_stats(self):
        out = _node("""
import * as PT from './engines/three/pathtrace.js';
const res = {};
res.off = PT.ptPlan({}, { webgl2: true });
res.noGl2 = PT.ptPlan({ pathtrace: true, scene: 'stage' }, { webgl2: false });
res.html = PT.ptPlan({ pathtrace: true, scene: 'graph' }, { webgl2: true });
res.on = PT.ptPlan({ pathtrace: true, scene: 'stage' }, { webgl2: true });
res.missing = await PT.ptLoad(async () => { throw new Error('Failed to fetch dynamically imported module'); }, 'x.js');
res.api = await PT.ptLoad(async () => ({ other: 1 }), 'x.js');
class WebGLPathTracer {}
res.good = (await PT.ptLoad(async () => ({ WebGLPathTracer }), 'x.js')).reason;
let t = 0, n = 0;
const fast = { renderSample() { n++; t += 100; } };
res.fast = PT.ptRun(fast, { samples: 16, timeoutSec: 8, now: () => t });
t = 0;
const slow = { renderSample() { t += 3000; } };
res.slow = PT.ptRun(slow, { samples: 16, timeoutSec: 8, now: () => t });
res.err = PT.ptRun({ renderSample() { throw new Error('context lost'); } }, { samples: 4, timeoutSec: 8, now: () => 0 });
res.statsOk = PT.ptStats({ frames: 3, sec: 1.23456, fallback: false, reason: '' });
res.statsFb = PT.ptStats({ frames: 0, sec: 9, fallback: true, reason: 'timeout>8s' });
console.log(JSON.stringify(res));
""")
        self.assertFalse(out["off"]["on"])
        self.assertEqual(out["noGl2"], {"on": False, "reason": "no_webgl2"})
        self.assertEqual(out["html"]["reason"], "scene_not_supported")
        self.assertTrue(out["on"]["on"])
        self.assertTrue(out["missing"]["reason"].startswith("module_missing"))
        self.assertEqual(out["api"]["reason"], "module_api")
        self.assertEqual(out["good"], "")
        self.assertTrue(out["fast"]["ok"])
        self.assertEqual(out["fast"]["done"], 16)
        self.assertFalse(out["slow"]["ok"])                                # quá giờ → dừng sớm, báo rơi về
        self.assertEqual(out["slow"]["reason"], "timeout>8s")
        self.assertLessEqual(out["slow"]["done"], 3)
        self.assertFalse(out["err"]["ok"])
        self.assertIn("context lost", out["err"]["reason"])
        self.assertNotIn("pathtrace_fallback", out["statsOk"])
        self.assertEqual(out["statsFb"]["pathtrace_reason"], "timeout>8s")


class TestStatsAndQa(unittest.TestCase):
    def test_worker_stats_merge_and_yellow_check(self):
        merged = coderender.merge_render_stats([
            {"pathtrace_frames": 4, "pathtrace_sec": 2.0},
            {"pathtrace_frames": 1, "pathtrace_sec": 8.5, "pathtrace_fallback": True, "pathtrace_reason": "timeout>8s"},
        ])
        self.assertEqual(merged["pathtrace_frames"], 5)
        self.assertTrue(merged["pathtrace_fallback"])
        self.assertEqual(merged["pathtrace_reason"], "timeout>8s")
        chk = check_pathtrace_fallback({"C03": merged, "C01": {"sec_per_frame": 0.2}})
        self.assertFalse(chk.ok)
        self.assertEqual(chk.id, "pathtrace_fallback")
        self.assertIn("C03", chk.value)
        self.assertEqual(resolve_id(chk.label_vi), "pathtrace_fallback")
        self.assertEqual(qagate.level(chk.label_vi, chk.ok, check_id=chk.id), "yellow")
        self.assertTrue(check_pathtrace_fallback({"C03": {"pathtrace_frames": 5, "pathtrace_sec": 3}}).ok)
        self.assertTrue(check_pathtrace_fallback({}).ok)

    def test_runner_registers_only_with_flag(self):
        with open(os.path.join(ROOT, "vidlib", "qa", "runner.py"), encoding="utf-8") as fh:
            src = fh.read()
        self.assertIn('if run_obj.csb.get("pathtrace") or ms_cfg.get("pathtrace"):', src)


if __name__ == "__main__":
    unittest.main()
