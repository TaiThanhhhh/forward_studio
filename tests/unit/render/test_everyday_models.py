"""Mô hình tuần 12/01/2027 — thang rơi, tĩnh mạch, mưa đứng yên, pin lạnh, bóng golf: hình phải khớp số trong lời."""

import json
import os
import subprocess
import unittest

from vidlib.common import ROOT

JS = """
const b = process.argv[1], load = (f) => import(b + f + '_model.js');
const { carDrop } = await load('elevator'), { armRadii } = await load('vein'), { swept, drop } = await load('rain');
const { ionSpeed } = await load('battery'), { HIT, carry, swingAngle } = await load('golf');
// quét cùng quãng đường trong mưa đứng yên với hai cỡ bước (chạy nhanh / đi chậm) → phải trúng đúng những giọt ấy
const rain = Array.from({ length: 520 }, (_, i) => drop(i, -3, 3, 0));
const hit = (step) => {
  const S = new Set();
  for (let k = 0; k <= Math.round(4 / step); k++) {
    rain.forEach(([dx, y, z], i) => { if (swept(dx, y, z, -2 + k * step, -2)) S.add(i); });
  }
  return [...S].sort((p, q) => p - q);
};
let peak = 0, at = 0;
for (let t = 0; t < HIT + 0.6; t += 0.005) {
  const w = Math.abs(swingAngle(t + 0.005) - swingAngle(t)) / 0.005;
  if (w > peak) { peak = w; at = t; }
}
console.log(JSON.stringify({
  fall: carDrop(0, 3.2, 0), stop: carDrop(0, 3.2, 99), thin: armRadii(0), full: armRadii(1),
  fast: hit(0.1), slow: hit(0.02), cold: ionSpeed(1), warm: ionSpeed(0),
  dimple: carry('dimple'), smooth: carry('smooth'), hit: HIT, at, zero: swingAngle(HIT),
}));
"""


class EverydayModelsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        base = "file:///" + os.path.join(ROOT, "engines", "three", "props").replace("\\", "/") + "/"
        cmd = ["node", "--input-type=module", "-e", JS, base]
        r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", timeout=60)
        if r.returncode:
            raise AssertionError(r.stderr[-800:])
        cls.got = json.loads(r.stdout)

    def test_fifteen_stories_is_about_seventy_mph(self):
        mph = abs(self.got["fall"]["v"]) * 2.23694
        self.assertAlmostEqual(mph, 70, delta=3)

    def test_brakes_bring_the_car_to_rest(self):
        self.assertAlmostEqual(self.got["stop"]["v"], 0, places=6)

    def test_swollen_muscle_thins_the_layer_over_it(self):
        thin, full = self.got["thin"], self.got["full"]
        self.assertGreater(full["muscle"], thin["muscle"])
        self.assertLess(full["fat"], thin["fat"])
        self.assertGreater(full["bump"], thin["bump"])

    def test_front_sweeps_the_same_drops_at_any_speed(self):
        self.assertEqual(self.got["fast"], self.got["slow"])
        self.assertGreater(len(self.got["fast"]), 20)

    def test_ions_crawl_in_the_cold(self):
        self.assertLess(self.got["cold"], 0.25 * self.got["warm"])

    def test_dimpled_ball_flies_about_twice_as_far(self):
        ratio = self.got["dimple"] / self.got["smooth"]
        self.assertAlmostEqual(ratio, 1.9, delta=0.25)

    def test_club_is_fastest_at_impact(self):
        self.assertAlmostEqual(self.got["zero"], 0, places=3)
        self.assertLess(abs(self.got["at"] - self.got["hit"]), 0.05)


if __name__ == "__main__":
    unittest.main()
