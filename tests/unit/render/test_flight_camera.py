"""D-039 — một cú máy liền: máy không khựng/vọt lố, bộ kiểm thấy đúng vật của từng cảnh, xe bớt đi rồi trở lại."""

import json
import os
import pathlib
import shutil
import subprocess
import unittest

from vidlib.common import ROOT
from vidlib.plan import takes

JS = """
const m = await import(process.argv[1]);
const K = [[0, 1.4, 10, 0], [30, 2, 20, 20], [60, 17, 80, 60], [90, 17, 78, 64], [120, 1.6, 15, 200]]
  .map(([f, dist, elev, azim]) => ({ f, dist, elev, azim, fov: 30, look: [f / 60, 0, 0] }));
const at = (f) => m.flightAt(K, f, (k) => k.look), P = [], d = (c) => Math.hypot(...c.pos.map((v, i) => v - c.look[i]));
for (let f = 0; f <= 120; f++) P.push(at(f));
const jump = P.slice(2).map((c, i) => Math.hypot(...c.pos.map((v, q) => v - 2 * P[i + 1].pos[q] + P[i].pos[q])));
console.log(JSON.stringify({ hit: d(at(60)), max: Math.max(...P.map(d)), min: Math.min(...P.map(d)), jerk: Math.max(...jump),
  still: P.slice(1).filter((c, i) => Math.hypot(...c.pos.map((v, q) => v - P[i].pos[q])) < 1e-4).length,
  roll: Math.max(...P.map((c) => Math.abs(c.roll))) }));
"""


@unittest.skipUnless(shutil.which("node"), "cần node để chạy hàm JS")
class FlightCameraTest(unittest.TestCase):
    def test_smooth_no_overshoot_never_still(self):
        url = pathlib.Path(os.path.join(ROOT, "engines", "three", "flight_camera.js")).as_uri()
        run = subprocess.run(
            ["node", "--input-type=module", "-e", JS, url],
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=True,
        )
        r = json.loads(run.stdout)
        self.assertAlmostEqual(r["hit"], 17, places=6)
        self.assertLessEqual(r["max"], 17.000001)
        self.assertGreaterEqual(r["min"], 1.399999)
        self.assertEqual(r["still"], 0)
        self.assertLess(r["jerk"], 0.25)
        self.assertLessEqual(r["roll"], 3.0)


class TakeViewTest(unittest.TestCase):
    SB = {
        "takes": {
            "T1": {
                "set": "black",
                "flight": [
                    {"shot": "C01", "u": 0, "look": [0, 0, 0], "dist": 2},
                    {"shot": "C02", "u": 1, "of": "a", "dist": 9},
                ],
                "props": [
                    {"id": "a", "type": "sphere"},
                    {
                        "id": "b",
                        "type": "label_chip",
                        "visible": False,
                        "keys": [
                            {"shot": "C02", "u": 0.5, "visible": True},
                            {"shot": "C02", "u": 0.9, "visible": False},
                        ],
                    },
                ],
            }
        },
        "shots": [
            {"id": c, "code": {"engine": "three", "scene": "stage", "params": {"take": "T1"}}}
            for c in ("C01", "C02", "C03")
        ],
    }

    def test_each_shot_sees_its_own_props_and_leg(self):
        got = [s["code"]["params"] for s in takes.view(self.SB)["shots"]]
        self.assertEqual([[p["id"] for p in g["props"]] for g in got], [["a"], ["a", "b"], ["a"]])
        self.assertEqual((got[0]["camera"]["dist"], got[1]["camera"]["dist"]), (2, 9))
        self.assertEqual(self.SB["shots"][0]["code"]["params"], {"take": "T1"})

    def test_faded_out_prop_is_not_in_the_shot(self):
        keys = [
            {"shot": "C02", "u": 0.3, "opacity": 0},
            {"shot": "C02", "u": 0.6, "opacity": 1},
            {"shot": "C03", "u": 0, "opacity": 0},
        ]
        sb = {
            **self.SB,
            "takes": {"T1": {"flight": [{"shot": "C01", "u": 0}], "props": [{"id": "p", "opacity": 0, "keys": keys}]}},
        }
        got = [len(s["code"]["params"]["props"]) for s in takes.view(sb)["shots"]]
        self.assertEqual(got, [0, 1, 0])

    def test_storyboard_without_flight_is_untouched(self):
        sb = {"takes": {"T1": {"camera": []}}, "shots": self.SB["shots"]}
        self.assertIs(takes.view(sb), sb)


if __name__ == "__main__":
    unittest.main()
