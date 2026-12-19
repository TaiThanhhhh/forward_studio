"""Unit tests for PHẦN D5: shared 3D/2D gestures.json and idle breathing acting layer."""

import json
import os
import subprocess
import unittest

from vidlib.common import ROOT


class TestD5ActingGestures(unittest.TestCase):
    def test_gestures_config_contains_all_11_shared_gestures(self):
        with open(os.path.join(ROOT, "config", "gestures.json"), encoding="utf-8") as fh:
            cfg = json.load(fh)
        required = {
            "point", "wave", "shrug", "hand_to_side", "hold_belly",
            "gasp", "nod", "shake_head", "facepalm", "lean_in", "catch_breath",
        }
        self.assertTrue(required.issubset(set((cfg.get("gestures") or {}).keys())))

    def test_creatures_applies_idle_breathing_and_data_driven_gestures(self):
        script = r"""
import fs from 'fs';
import * as THREE from './vendor/three/three.module.js';
import * as MO from './lib/motion/motion.js';
import * as CR from './engines/three/creatures.js';

const gestures = JSON.parse(fs.readFileSync('./config/gestures.json', 'utf8'));
const world = new THREE.Group();
const toon = (c) => new THREE.MeshStandardMaterial({ color: c || '#ccc' });
const add = (g, m, x=0, y=0, z=0, p=world) => {
  const me = new THREE.Mesh(g, typeof m==='string'?toon(m):m);
  me.position.set(x,y,z); p.add(me); return me;
};
const ctx = {
  THREE, MO, world, add, toon, N: 60, fps: 30, look3d: { kind: 'cinema' },
  group: (p=world) => { const g = new THREE.Group(); p.add(g); return g; },
  C: (k) => k || '#ccc',
  job: { fps: 30, frames: 60, gestures, world: { colors: {} } },
};

const idleChar = CR.creature(ctx, { id: 'idle_c', species: 'adult', gait: 'idle' });
idleChar.update(0, {});
const s0 = idleChar.joints.torso.scale.y;
idleChar.update(25, {});
const s25 = idleChar.joints.torso.scale.y;

const clutchChar = CR.creature(ctx, {
  id: 'clutch_c', species: 'adult', gait: 'idle',
  gestures: [{ name: 'hand_to_side', u: 0.0 }],
});
clutchChar.update(20, {});
const armR = clutchChar.joints.arms[1].sh.rotation.x;
const elbowR = clutchChar.joints.arms[1].el.rotation.x;

console.log(JSON.stringify({
  breathesWhenIdle: Math.abs(s25 - s0) > 0.005,
  handToSideApplied: armR < -0.25 && elbowR < -0.9,
}));
"""
        proc = subprocess.run(
            ["node", "--input-type=module", "-e", script],
            cwd=ROOT, capture_output=True, text=True, check=True,
        )
        out = json.loads(proc.stdout.strip().splitlines()[-1])
        self.assertTrue(out["breathesWhenIdle"])
        self.assertTrue(out["handToSideApplied"])


if __name__ == "__main__":
    unittest.main()
