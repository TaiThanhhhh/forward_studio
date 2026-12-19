"""Unit tests for PHẦN D3: data-driven prop actions (volume-preserving squash_stretch, count_stack, hinge, glow_on)."""

import json
import subprocess
import unittest

from vidlib.common import ROOT


class TestD3PropActions(unittest.TestCase):
    def test_prop_actions_catalog_and_execution_in_three(self):
        script = r"""
import fs from 'fs';
import * as THREE from './vendor/three/three.module.js';
import * as MO from './lib/motion/motion.js';
import { applyPropActions } from './engines/three/prop_actions.js';

const cfg = JSON.parse(fs.readFileSync('./config/prop_actions.json', 'utf8'));
const ctx = { THREE, MO, job: { prop_actions: cfg } };

// 1. squash_stretch giữ thể tích sx * sy * sz == 1
const g1 = new THREE.Group();
const m1 = new THREE.Mesh(new THREE.BoxGeometry(0.2, 0.2, 0.2), new THREE.MeshStandardMaterial({ color: '#888' }));
g1.add(m1);
const it1 = { o: { g: g1, parts: { lid: m1 } } };
applyPropActions(ctx, it1, [{ action: 'squash_stretch', at: { u: 0.0 }, dur_sec: 1.0 }], 15, 30, 60);
const vol = g1.scale.x * g1.scale.y * g1.scale.z;

// 2. count_stack thêm vật theo tiến độ
const g2 = new THREE.Group();
g2.add(new THREE.Mesh(new THREE.BoxGeometry(0.1, 0.1, 0.1), new THREE.MeshStandardMaterial()));
const it2 = { o: { g: g2, parts: {} } };
applyPropActions(ctx, it2, [{ action: 'count_stack', count: 5, u: 0.0, dur_sec: 1.0 }], 29, 30, 60);
const visClones = it2._paState.stackClones.filter((c) => c.visible).length;

// 3. open + glow_on
const g3 = new THREE.Group();
const lid = new THREE.Mesh(new THREE.BoxGeometry(0.2, 0.02, 0.2), new THREE.MeshStandardMaterial());
lid.name = 'lid';
g3.add(lid);
const it3 = { o: { g: g3, parts: { lid } } };
applyPropActions(ctx, it3, [
  { action: 'open', u: 0.0, dur_sec: 0.5 },
  { action: 'glow_on', u: 0.0, dur_sec: 0.5 },
], 15, 30, 60);

console.log(JSON.stringify({
  actionCount: Object.keys(cfg.actions).length,
  volPreserved: Math.abs(vol - 1.0) < 0.01 && g1.scale.y < 0.95,
  visClones,
  lidOpened: lid.rotation.x < -1.0,
  glowIntensity: lid.material.emissiveIntensity,
}));
"""
        proc = subprocess.run(
            ["node", "--input-type=module", "-e", script],
            cwd=ROOT, capture_output=True, text=True, check=True,
        )
        out = json.loads(proc.stdout.strip().splitlines()[-1])
        self.assertGreaterEqual(out["actionCount"], 16)
        self.assertTrue(out["volPreserved"])
        self.assertEqual(out["visClones"], 4)
        self.assertTrue(out["lidOpened"])
        self.assertGreater(out["glowIntensity"], 0.4)


if __name__ == "__main__":
    unittest.main()
