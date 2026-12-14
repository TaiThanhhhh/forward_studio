"""Unit tests for PHẦN B8: data-driven locations and location takes."""

import json
import os
import subprocess
import unittest

from vidlib.common import ROOT
from vidlib.plan import locations


class TestB8Locations(unittest.TestCase):
    def test_presets_config_and_no_hardcoded_interior_table_in_cinema_js(self):
        presets = locations.load_presets()
        for name in (
            "fire_station", "workshop", "meeting_room", "newsroom", "garage",
            "apartment_night", "rain_street", "park_track", "beehive",
            "submarine", "roman_arena", "inside_body",
        ):
            self.assertIn(name, presets)
        with open(os.path.join(ROOT, "engines", "three", "cinema.js"), encoding="utf-8") as fh:
            cinema_src = fh.read()
        self.assertNotIn("INTERIOR_PRESETS", cinema_src)

    def test_locations_js_builds_new_places_and_flags_unknown_without_workshop_fallback(self):
        script = r"""
import fs from 'fs';
import * as THREE from './vendor/three/three.module.js';
import { buildLocation } from './engines/three/locations.js';

const presets = JSON.parse(fs.readFileSync('./config/locations/presets.json', 'utf8'));
const ctx = { THREE, world: new THREE.Group(), scene: {}, job: { location_presets: presets } };

const track = buildLocation(ctx, 'park_track');
const hive = buildLocation(ctx, 'beehive');
const sub = buildLocation(ctx, 'submarine');
const arena = buildLocation(ctx, 'roman_arena');
let insideCalled = false;
const body = buildLocation(ctx, 'inside_body', {}, {
  buildInsideBackdrop: () => { insideCalled = true; return { root: new THREE.Group(), base: 0, info: { inside: true } }; },
});
const unknown = buildLocation(ctx, 'mars_bunker_99');

console.log(JSON.stringify({
  trackShell: track.info.shell,
  hiveShell: hive.info.shell,
  subShell: sub.info.shell,
  arenaShell: arena.info.shell,
  insideCalled,
  bodyShell: body.info.shell,
  unknownApprox: unknown.info.location_approx,
  unknownNotWorkshop: unknown.info.preset !== 'workshop',
}));
"""
        proc = subprocess.run(
            ["node", "--input-type=module", "-e", script],
            cwd=ROOT, capture_output=True, text=True, check=True,
        )
        out = json.loads(proc.stdout.strip().splitlines()[-1])
        self.assertEqual(out["trackShell"], "outdoor")
        self.assertEqual(out["hiveShell"], "inside_object")
        self.assertEqual(out["subShell"], "interior")
        self.assertEqual(out["arenaShell"], "outdoor")
        self.assertTrue(out["insideCalled"])
        self.assertEqual(out["bodyShell"], "inside_body")
        self.assertTrue(out["unknownApprox"])
        self.assertTrue(out["unknownNotWorkshop"])

    def test_assign_location_takes_groups_same_location_shots(self):
        manifest = {
            "locations": [
                {"id": "park", "shell": "outdoor"},
                {"id": "torso", "shell": "inside_body"},
            ],
        }
        sb = {
            "shots": [
                {"id": "C01", "location": "loc:park"},
                {"id": "C02", "location": "loc:park"},
                {"id": "C03", "location": "loc:torso"},
                {"id": "C04", "location": "loc:torso"},
            ],
        }
        locations.assign_location_takes(sb, manifest)
        self.assertEqual(sb["shots"][0]["take"], sb["shots"][1]["take"])
        self.assertEqual(sb["shots"][2]["take"], sb["shots"][3]["take"])
        self.assertNotEqual(sb["shots"][0]["take"], sb["shots"][2]["take"])
        self.assertEqual(len(sb["takes"]), 2)


if __name__ == "__main__":
    unittest.main()
