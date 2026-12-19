"""Unit tests for PHẦN E1: film_day look style, lighting rig, and segment_look assignment."""

import json
import os
import subprocess
import unittest

from vidlib.common import ROOT
from vidlib.plan import segment_look


class TestE1FilmDay(unittest.TestCase):
    def test_film_day_style_and_segment_look_rules(self):
        with open(os.path.join(ROOT, "styles", "film-day.json"), encoding="utf-8") as fh:
            st = json.load(fh)
        self.assertEqual(st["world"]["look3d"], "film_day")
        self.assertEqual(st["asset_looks"], ["pbr"])
        self.assertEqual(st["palette"]["a"], "#F2A33A")

        sb = {
            "shots": [
                {"id": "C01", "beat": "hook", "code": {"scene": "stage", "params": {"camera": {"move": "hands_ecu"}}}},
                {"id": "C02", "beat": "explain", "code": {"scene": "stage", "params": {"inside_view": True}}},
                {"id": "C03", "beat": "consequence", "code": {"scene": "stage", "params": {}}},
                {"id": "C04", "beat": "twist", "code": {"scene": "fork", "params": {"a": "A", "b": "B"}}},
            ],
        }
        segment_look.assign_segment_looks(sb)
        self.assertEqual(sb["shots"][0]["segment_look"], "film_day")
        self.assertEqual(sb["shots"][0]["code"]["params"]["camera"]["lens"], 65)
        self.assertEqual(sb["shots"][1]["segment_look"], "night_stage")
        self.assertEqual(sb["shots"][1]["transition_in"], "zoom_through")
        self.assertEqual(sb["shots"][2]["segment_look"], "film_day")
        self.assertEqual(sb["shots"][3]["segment_look"], "night_stage")

    def test_film_day_js_builds_soft_daylight_rig(self):
        script = r"""
import * as THREE from './vendor/three/three.module.js';
import { applyFilmDayLook } from './engines/three/looks/film_day.js';
const scene = new THREE.Scene(), world = new THREE.Group();
const res = applyFilmDayLook({ THREE, scene, world });
console.log(JSON.stringify({
  hasKey: Boolean(res.key && res.key.castShadow),
  hasFill: Boolean(res.fill),
  hasBounce: Boolean(res.bounce),
  hasBg: Boolean(scene.background),
}));
"""
        proc = subprocess.run(
            ["node", "--input-type=module", "-e", script],
            cwd=ROOT, capture_output=True, text=True, check=True,
        )
        out = json.loads(proc.stdout.strip().splitlines()[-1])
        self.assertTrue(out["hasKey"] and out["hasFill"] and out["hasBounce"] and out["hasBg"])


if __name__ == "__main__":
    unittest.main()
