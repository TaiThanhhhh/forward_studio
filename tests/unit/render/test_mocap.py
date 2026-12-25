"""D-042 — động tác quay thật: chân chạm đất, không trượt, trộn khung liền mạch, chỉ nhúng khi shot dùng."""

import json
import os
import pathlib
import shutil
import subprocess
import unittest

from engines import adapter
from scripts import import_mocap
from vidlib.common import ROOT

with open(import_mocap.OUT, encoding="utf-8") as fh:
    CLIPS = json.load(fh)["clips"]

JS = """
const { turnAt, frameAt, phaseAt } = await import(process.argv[1]);
const { readFileSync } = await import('node:fs');
const clips = JSON.parse(readFileSync(process.argv[2], 'utf8')).clips, out = {};
for (const [k, c] of Object.entries(clips)) {
  const n = c.upper ? 6 : 13, steps = 600; let jump = 0, norm = 0, last = null;
  for (let s = 0; s <= steps; s++) {
    const q = Array.from({ length: n }, (_, i) => turnAt(c, s / steps, i));
    for (const v of q) norm = Math.max(norm, Math.abs(Math.hypot(...v) - 1));
    if (last) q.forEach((v, i) => {
      const d = Math.min(1, Math.abs(v.reduce((a, x, m) => a + x * last[i][m], 0)));
      jump = Math.max(jump, 2 * Math.acos(d) * steps / (c.n / c.fps));
    });
    last = q;
  }
  out[k] = { jump, norm, end: frameAt(c, 5), dur: phaseAt(c, 1) };
}
console.log(JSON.stringify(out));
"""


class MocapDataTest(unittest.TestCase):
    def test_every_clip_is_complete(self):
        self.assertEqual(set(CLIPS), set(import_mocap.CLIPS))
        for k, c in CLIPS.items():
            self.assertEqual(len(c["rot"]), c["n"] * (6 if c.get("upper") else 13) * 4, k)

    def test_shoes_rest_on_the_ground_and_do_not_slide(self):
        for k, c in CLIPS.items():
            if c.get("upper"):
                continue
            low = import_mocap.feet(c)[:, :, 0].min(1)
            self.assertLess(abs(low).max(), 0.005, k)  # dưới 5 mm
            self.assertLess(import_mocap.slip(c), 0.03, k)

    def test_job_carries_only_the_clips_a_shot_uses(self):
        pick = lambda p: set(adapter._mocap_job_fields(p).get("mocap", {}))  # noqa: E731
        self.assertEqual(pick({"props": [{"type": "mannequin", "pose": "walk"}]}), set())
        self.assertEqual(pick({"env": "park"}), adapter.CROWD_CLIPS)  # mặc định bật cho mọi nơi
        self.assertEqual(pick({"env": {"kind": "park", "mocap": False}}), set())
        man = {"type": "mannequin", "pose": "clip:sit", "keys": [{"u": 0.5, "pose": "clip:stand_up"}]}
        self.assertEqual(pick({"props": [man]}), {"sit", "stand_up"})
        with self.assertRaises(ValueError):
            pick({"props": [{"type": "mannequin", "pose": "clip:nope"}]})


@unittest.skipUnless(shutil.which("node"), "cần node để chạy hàm JS")
class MocapPlaybackTest(unittest.TestCase):
    def test_playback_is_smooth_and_holds_the_last_frame(self):
        url = pathlib.Path(os.path.join(ROOT, "engines", "three", "props", "mocap.js")).as_uri()
        run = subprocess.run(
            ["node", "--input-type=module", "-e", JS, url, import_mocap.OUT],
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        self.assertEqual(run.returncode, 0, run.stderr[-1500:])
        for k, r in json.loads(run.stdout).items():
            self.assertLess(r["norm"], 1e-6, k)
            self.assertLess(r["jump"], 16, k)  # rad/giây: tay người vung nhanh nhất cỡ này, vòng lặp không giật
            if not CLIPS[k]["loop"]:
                self.assertEqual(r["end"][0], CLIPS[k]["n"] - 1, k)


if __name__ == "__main__":
    unittest.main()
