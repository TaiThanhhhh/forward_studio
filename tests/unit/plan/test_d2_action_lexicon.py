"""Unit tests for PHẦN D2: Mixamo skeleton bone naming, action_lexicon, stride matching, and clip_fallback QA."""

import json
import subprocess
import unittest

from vidlib.common import ROOT
from vidlib.plan import action_lexicon


class TestD2ActionLexicon(unittest.TestCase):
    def test_lexicon_resolves_verbs_and_clip_fallback_qa(self):
        hits = action_lexicon.lookup_actions_in_text("The runner sprints, drinks water, and clutches his side stitch.")
        self.assertIn("run", hits)
        self.assertIn("drink", hits)
        self.assertIn("clutch_side", hits)

        r_no = action_lexicon.resolve_action("run", mixamo_clips={})
        self.assertTrue(r_no["clip_fallback"])
        self.assertEqual(r_no["procedural_gait"], "run")
        self.assertEqual(r_no["rig2d_action"], "run")

        r_yes = action_lexicon.resolve_action("run", mixamo_clips={"running": "assets/lib/mixamo/Running.glb"})
        self.assertFalse(r_yes["clip_fallback"])
        self.assertTrue(r_yes["use_mixamo"])

        dist = action_lexicon.stride_matched_distance(r_no["stride_m"], 2.0)
        self.assertGreater(dist, 3.0)

        sb = {"shots": [{"id": "C01", "vo": "A runner sprints down the track."}]}
        chk = action_lexicon.check_clip_fallback(sb, mixamo_clips={})
        self.assertFalse(chk.ok)
        self.assertEqual(chk.severity, "yellow")

    def test_b3_human_has_mixamo_bone_names(self):
        script = r"""
import * as THREE from './vendor/three/three.module.js';
import * as MO from './lib/motion/motion.js';
import * as CR from './engines/three/creatures.js';
const world = new THREE.Group();
const toon = (c) => new THREE.MeshStandardMaterial({ color: c || '#ccc' });
const add = (g, m, x=0, y=0, z=0, p=world) => {
  const me = new THREE.Mesh(g, typeof m==='string'?toon(m):m);
  me.position.set(x,y,z); p.add(me); return me;
};
const ctx = {
  THREE, MO, world, add, toon, N: 30, fps: 30, look3d: { kind: 'cinema' },
  group: (p=world) => { const g = new THREE.Group(); p.add(g); return g; },
  C: (k) => k || '#ccc',
  job: { fps: 30, frames: 30, world: { colors: {} } },
};
const h = CR.creature(ctx, { id: 'runner', species: 'adult' });
const names = [];
h.g.traverse((o) => { if (o.name && o.name.startsWith('mixamorig')) names.push(o.name); });
console.log(JSON.stringify({ names: [...new Set(names)].sort(), hasRetarget: typeof h.retargetMixamoClip === 'function' }));
"""
        proc = subprocess.run(
            ["node", "--input-type=module", "-e", script],
            cwd=ROOT, capture_output=True, text=True, check=True,
        )
        out = json.loads(proc.stdout.strip().splitlines()[-1])
        self.assertTrue(out["hasRetarget"])
        for bone in ("mixamorigHips", "mixamorigSpine", "mixamorigHead", "mixamorigRightArm", "mixamorigLeftUpLeg"):
            self.assertIn(bone, out["names"])


if __name__ == "__main__":
    unittest.main()
