"""Unit tests for PHẦN D1: slot attachment (ride horse, hold bottle, bird on shoulder)."""

import json
import subprocess
import unittest

from vidlib.common import ROOT


class TestD1Attach(unittest.TestCase):
    def test_rider_on_trotting_horse_bottle_in_hand_and_bird_on_shoulder(self):
        script = r"""
import fs from 'fs';
import * as THREE from './vendor/three/three.module.js';
import * as MO from './lib/motion/motion.js';
import * as CR from './engines/three/creatures.js';
import { makeRecipeProp } from './engines/three/recipe.js';

const outfitKit = JSON.parse(fs.readFileSync('./config/outfit_kit.json', 'utf8'));
const world = new THREE.Group();
const toon = (c, o = {}) => new THREE.MeshStandardMaterial({ color: c || '#cccccc', ...o });
const add = (geo, m, x = 0, y = 0, z = 0, pa = world) => {
  const me = new THREE.Mesh(geo, typeof m === 'string' ? toon(m) : m);
  me.position.set(x, y, z); pa.add(me); return me;
};
const ctx = {
  THREE, MO, world, add, toon, N: 60, fps: 30, look3d: { kind: 'cinema' },
  group: (pa = world, x = 0, y = 0, z = 0) => {
    const g = new THREE.Group(); g.position.set(x, y, z); pa.add(g); return g;
  },
  C: (k) => k || '#cccccc',
  job: { fps: 30, frames: 60, outfit_kit: outfitKit, materials3d: { plastic_matte: { color: '#4ea8de', roughness: 0.5 } } },
};

// 1. Người cưỡi ngựa đang trot
const horse = CR.creature(ctx, { id: 'horse', species: 'horse', gait: 'trot' });
const rider = CR.creature(ctx, {
  id: 'rider', species: 'adult', pose: 'ride',
  attach: { to: 'char:horse', slot: 'seat', pose: 'ride' },
});
const seatPos = [];
for (const f of [0, 10, 20]) {
  horse.g.position.set(f * 0.08, 0, 0);
  horse.update(f, {});
  horse.g.updateMatrixWorld(true);
  const w = new THREE.Vector3();
  horse.slots.seat.getWorldPosition(w);
  rider.g.position.copy(w);
  rider.update(f, {});
  seatPos.push([w.x, w.y]);
}

// 2. Người chạy cầm bình nước: bình đi theo hand_r
const runner = CR.creature(ctx, { id: 'runner', species: 'adult', gait: 'run', pose: 'hold' });
const bottle = makeRecipeProp(ctx, {
  recipe: {
    size_m: 0.22,
    parts: [{ k: 'cylinder', size: [0.04, 0.22, 0.04], at: [0, 0.11, 0], material: 'plastic_matte' }],
  },
});
const handPos = [];
for (const f of [0, 8, 16]) {
  runner.g.position.set(f * 0.1, 0, 0);
  runner.update(f, {});
  runner.g.updateMatrixWorld(true);
  const w = new THREE.Vector3();
  runner.slots.hand_r.getWorldPosition(w);
  bottle.g.position.copy(w);
  handPos.push([w.x, w.y, w.z]);
}

// 3. Con chim đậu trên vai (shoulder_r)
const bird = CR.creature(ctx, { id: 'bird', species: 'bird', pose: 'stand_on' });
const shW = new THREE.Vector3();
runner.slots.shoulder_r.getWorldPosition(shW);
bird.g.position.copy(shW);

console.log(JSON.stringify({
  riderTracksHorseX: seatPos[2][0] > seatPos[0][0] + 1.0,
  riderSeatAboveGround: seatPos[0][1] > 0.5,
  riderHipBent: Math.abs(rider.joints.legs[0].hip.rotation.x) > 0.8,
  bottleTracksHandX: handPos[2][0] > handPos[0][0] + 1.2,
  birdOnShoulderValid: shW.y > 0.8 && Math.abs(bird.g.position.x - shW.x) < 1e-6,
}));
"""
        proc = subprocess.run(
            ["node", "--input-type=module", "-e", script],
            cwd=ROOT, capture_output=True, text=True, check=True,
        )
        out = json.loads(proc.stdout.strip().splitlines()[-1])
        self.assertTrue(out["riderTracksHorseX"])
        self.assertTrue(out["riderSeatAboveGround"])
        self.assertTrue(out["riderHipBent"])
        self.assertTrue(out["bottleTracksHandX"])
        self.assertTrue(out["birdOnShoulderValid"])


if __name__ == "__main__":
    unittest.main()
