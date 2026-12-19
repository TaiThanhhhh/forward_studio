"""Unit tests cho PHẦN B3 — Bộ dựng nhân vật theo thuộc tính (outfit_kit.json + outfit.js + loài lạ + 2D sync)."""
import json
import os
import subprocess
import unittest

from vidlib.common import ROOT


def _run_node(script_body):
    cmd = ["node", "--input-type=module", "-e", script_body]
    r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, encoding="utf-8", check=True)
    return json.loads(r.stdout.strip().splitlines()[-1])


class TestB3OutfitKitAndSpecies(unittest.TestCase):
    def test_no_hardcoded_role_styles_in_creatures_js(self):
        with open(os.path.join(ROOT, "engines", "three", "creatures.js"), encoding="utf-8") as fh:
            src = fh.read()
        self.assertNotIn("const ROLE_STYLES", src)

    def test_build_four_custom_characters_from_attributes_no_preset(self):
        script = r"""
import fs from 'node:fs';
import * as THREE from './vendor/three/three.module.js';
import * as MO from './lib/motion/motion.js';
import { creature } from './engines/three/creatures.js';

const kit = JSON.parse(fs.readFileSync('./config/outfit_kit.json', 'utf8'));
const roles = JSON.parse(fs.readFileSync('./config/cast_roles.json', 'utf8'));

function makeCtx() {
  const scene = new THREE.Scene(), world = new THREE.Group(); scene.add(world);
  const group = (pa = world, x = 0, y = 0, z = 0) => {
    const g = new THREE.Group(); g.position.set(x, y, z); pa.add(g); return g;
  };
  const toon = (col, o = {}) => new THREE.MeshStandardMaterial({ color: '#cccccc', ...o });
  const add = (geo, m, x = 0, y = 0, z = 0, pa = world) => {
    const me = new THREE.Mesh(geo, typeof m === 'string' ? toon(m) : m);
    me.position.set(x, y, z); pa.add(me); return me;
  };
  return {
    THREE, MO, scene, world, add, group, toon, C: (k) => k,
    job: {
      width: 1080, height: 1920, frames: 30, fps: 30,
      world: { colors: {} }, outfit_kit: kit, cast_roles: roles, scene_manifest: true,
    },
    N: 30, fps: 30, look3d: { kind: 'cinema' },
  };
}

const customChars = {
  beekeeper: {
    id: 'bk1', species: 'adult',
    outfit: [
      { slot: 'headwear', kind: 'brimmed_hat', color: '#f2f0e6', details: ['mesh_veil'] },
      { slot: 'top', kind: 'suit', color: '#f2f0e6', sleeves: 'long' },
      { slot: 'bottom', kind: 'pants', color: '#e6e2d5' },
      { slot: 'footwear', kind: 'boots', color: '#40382e' },
      { slot: 'accessory', kind: 'gloves', color: '#d8b468' },
    ],
    hand_prop: 'smoker',
  },
  diver1930: {
    id: 'dv1', species: 'adult',
    outfit: [
      { slot: 'headwear', kind: 'visor_helmet', color: '#b58d3d', details: ['brass_collar', 'porthole'] },
      { slot: 'top', kind: 'suit', color: '#6b655c', sleeves: 'long' },
      { slot: 'bottom', kind: 'pants', color: '#5c564e' },
      { slot: 'footwear', kind: 'boots', color: '#3b352e' },
      { slot: 'accessory', kind: 'air_tank', color: '#9c7c38' },
    ],
  },
  roman: {
    id: 'rm1', species: 'adult',
    outfit: [
      { slot: 'headwear', kind: 'dome_helmet', color: '#c4a86b', accent_color: '#b8241d', details: ['crest'] },
      { slot: 'top', kind: 'armor_plate', color: '#b0b6be', accent_color: '#c4a86b' },
      { slot: 'bottom', kind: 'skirt', color: '#8f241d' },
      { slot: 'footwear', kind: 'sandals', color: '#593a24' },
      { slot: 'accessory', kind: 'cape', color: '#9e2a2b' },
    ],
    hand_prop: 'spear',
  },
  runnerBib: {
    id: 'rn1', species: 'adult',
    outfit: [
      { slot: 'headwear', kind: 'headband', color: '#f2a33a' },
      { slot: 'top', kind: 'shirt', color: '#2b5d8c', sleeves: 'short', details: ['race_bib'], bib_number: '42' },
      { slot: 'bottom', kind: 'shorts', color: '#1c222d' },
      { slot: 'footwear', kind: 'shoes', color: '#f2a33a' },
    ],
  },
};

const out = {};
for (const [k, spec] of Object.entries(customChars)) {
  const c = creature(makeCtx(), spec);
  out[k] = c.joints.outfitResult;
}
// Kiểm 14 vai cũ từ cast_roles.json
out.presetCount = 0;
for (const roleName of Object.keys(roles.roles)) {
  const c = creature(makeCtx(), { id: 'p_' + roleName, species: 'adult', role: roleName });
  if (c.joints.outfitResult && c.joints.outfitResult.applied) out.presetCount += 1;
}
// Kiểm loài lạ không rơi về dog
const bee = creature(makeCtx(), { id: 'b1', species: 'bee' });
const shark = creature(makeCtx(), { id: 's1', species: 'shark' });
const eagle = creature(makeCtx(), { id: 'e1', species: 'eagle' });
out.species = {
  bee: { plan: bee.bodyPlan, approx: bee.approxSpecies },
  shark: { plan: shark.bodyPlan, approx: shark.approxSpecies },
  eagle: { plan: eagle.bodyPlan, approx: eagle.approxSpecies },
};
console.log(JSON.stringify(out));
"""
        res = _run_node(script)
        for name in ("beekeeper", "diver1930", "roman", "runnerBib"):
            self.assertTrue(res[name]["applied"], f"{name} did not apply custom outfit")
            self.assertGreaterEqual(res[name]["pieces"], 4, f"{name} too few outfit pieces")
        self.assertEqual(res["presetCount"], 14)
        self.assertEqual(res["species"]["bee"], {"plan": "insect", "approx": True})
        self.assertEqual(res["species"]["shark"], {"plan": "fish", "approx": True})
        self.assertEqual(res["species"]["eagle"], {"plan": "bird", "approx": True})

    def test_2d_rig_human_reads_attribute_outfit(self):
        script = r"""
import { rigPrims } from './engines/html/rig2d.js';
const prims = rigPrims('rig:athlete', {
  f: 0, fps: 30, seed: 7,
  args: {
    action: 'run',
    outfit: [
      { slot: 'headwear', kind: 'dome_helmet', color: '#b8241d' },
      { slot: 'top', kind: 'shirt', color: '#2b5d8c', details: ['race_bib'], bib_number: '42' },
      { slot: 'bottom', kind: 'shorts', color: '#1c222d' },
    ],
  },
});
console.log(JSON.stringify({ count: prims.length, hasColor: prims.some((p) => p.role === '#2b5d8c') }));
"""
        res = _run_node(script)
        self.assertGreater(res["count"], 10)
        self.assertTrue(res["hasColor"])


if __name__ == "__main__":
    unittest.main()
