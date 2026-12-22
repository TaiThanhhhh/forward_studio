"""PHẦN M4 — máy quay look tối giản đi liền qua mọi mốc (làm mềm từng đoạn khiến máy khựng ở giữa shot)."""

import json
import os
import pathlib
import shutil
import subprocess
import unittest

from vidlib.common import ROOT

JS = """
const m = await import(process.argv[1]);
const keys = [0, 30, 60, 90].map((f, i) => ({ f, pos: [i * 2, 0, 5], look: [0, 0, 0], fov: 38, ease: 'sine' }));
const out = m.throughKeys(keys);
const speed = out.slice(1).map((q, i) => Math.abs(q.pos[0] - out[i].pos[0]) / (q.f - out[i].f));
console.log(JSON.stringify({ min: Math.min(...speed), max: Math.max(...speed), last: out.at(-1).pos,
  two: m.throughKeys(keys.slice(0, 2)).length }));
"""


@unittest.skipUnless(shutil.which("node"), "cần node để chạy hàm JS")
class ThroughKeysTest(unittest.TestCase):
    def test_speed_never_drops_to_zero(self):
        url = pathlib.Path(os.path.join(ROOT, "engines", "three", "minimal_studio.js")).as_uri()
        pr = subprocess.run(
            ["node", "--input-type=module", "-e", JS, url], capture_output=True, text=True, encoding="utf-8", check=True
        )
        r = json.loads(pr.stdout)
        self.assertGreater(r["min"], 0.8 * r["max"])
        self.assertEqual((r["last"], r["two"]), ([6, 0, 5], 2))


if __name__ == "__main__":
    unittest.main()
