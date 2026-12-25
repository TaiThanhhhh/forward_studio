"""D-048 — 'có hồn': tắt thì không đổi gì, bật thì đèn ven mạnh lên; ánh mắt là hàm thuần theo giây."""

import json
import os
import subprocess
import unittest

from vidlib.common import ROOT, load_json

JS = """
const { soulOf, lightCfg, gaze } = await import(process.argv[1]);
const minimal = JSON.parse(process.argv[2]), env = JSON.parse(process.argv[3]);
const on = soulOf({ minimal, params: { soul: { skin: '#112233', grade: { rays: 0 } } } });
console.log(JSON.stringify({
  off: soulOf({ minimal, params: {} }), skin: on.skin, rays: on.grade.rays, haze: on.grade.haze,
  lit: lightCfg(env, on), g: [gaze(3.2, 1), gaze(3.2, 1), gaze(9.7, 1)],
}));
"""


class TestSoul(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.minimal = load_json(os.path.join(ROOT, "config", "minimal_studio.json"))
        cls.env = load_json(os.path.join(ROOT, "config", "environments.json"))
        url = "file:///" + os.path.join(ROOT, "engines", "three", "props", "soul.js").replace("\\", "/")
        args = ["node", "--input-type=module", "-e", JS, url, json.dumps(cls.minimal), json.dumps(cls.env["park"])]
        cls.r = json.loads(subprocess.run(args, capture_output=True, text=True, check=True, encoding="utf-8").stdout)

    def test_off_by_default(self):
        self.assertIsNone(self.r["off"])

    def test_film_overrides_merge(self):
        self.assertEqual((self.r["skin"], self.r["rays"]), ("#112233", 0))
        self.assertEqual(self.r["haze"], self.minimal["cinema"]["soul"]["grade"]["haze"])

    def test_rim_beats_the_flat_light(self):
        rig = self.env["park"]["rig"]
        self.assertGreater(self.r["lit"]["rig"]["rim_mult"], 1.8 * rig["rim_mult"])
        self.assertLess(self.r["lit"]["hemi"]["intensity"], self.env["park"]["hemi"]["intensity"])

    def test_gaze_is_pure_and_moves(self):
        a, b, c = self.r["g"]
        self.assertEqual(a, b)
        self.assertNotEqual(a, c)


if __name__ == "__main__":
    unittest.main()
