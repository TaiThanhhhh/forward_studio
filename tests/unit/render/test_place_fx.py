"""D-049 — phông nền bậc cao: tắt sẵn để phim cũ không đổi; bật thì đủ bóng nắng, soi trời, nhà có khối, lá, hơi nước."""

import json
import os
import subprocess
import unittest

from vidlib.common import ROOT, load_json

JS = """
const { soulOf } = await import(process.argv[1]);
const minimal = JSON.parse(process.argv[2]), at = (soul) => (soulOf({ minimal, params: { soul } }) || {}).place;
const some = at({ place: { leaves: false } });
console.log(JSON.stringify({ plain: at(true) ?? null, off: at({ place: false }), on: at({ place: true }), some }));
"""


class TestPlaceFx(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.minimal = load_json(os.path.join(ROOT, "config", "minimal_studio.json"))
        cls.env = load_json(os.path.join(ROOT, "config", "environments.json"))
        url = "file:///" + os.path.join(ROOT, "engines", "three", "props", "soul.js").replace("\\", "/")
        args = ["node", "--input-type=module", "-e", JS, url, json.dumps(cls.minimal)]
        cls.r = json.loads(subprocess.run(args, capture_output=True, text=True, check=True, encoding="utf-8").stdout)

    def _src(self, *path):
        with open(os.path.join(ROOT, "engines", "three", *path), encoding="utf-8") as f:
            return f.read()

    def test_films_without_the_flag_keep_their_look(self):
        self.assertIsNone(self.r["plain"])
        self.assertIsNone(self.r["off"])

    def test_flag_takes_the_config_and_can_drop_one_item(self):
        base = self.minimal["cinema"]["place_fx"]
        self.assertEqual(self.r["on"], base)
        self.assertEqual(self.r["some"], {**base, "leaves": False})

    def test_only_real_sun_casts_shadows(self):
        """Trời mưa, trời tuyết không có bóng nắng; ở đó người đứng vững nhờ bóng tiếp đất."""
        self.assertIn("cfg.sun.intensity >= 1", self._src("env", "kit.js"))
        self.assertLess(self.env["street_rain"]["sun"]["intensity"], 1)
        self.assertGreaterEqual(self.env["park"]["sun"]["intensity"], 1)
        self.assertGreater(self.minimal["cinema"]["place_fx"]["contact"], 0)

    def test_leaves_only_where_trees_grow(self):
        have = {k for k, v in self.env.items() if isinstance(v, dict) and (v.get("soul") or {}).get("leaves")}
        self.assertEqual(have, {"park", "trail", "golf", "riverside"})


if __name__ == "__main__":
    unittest.main()
