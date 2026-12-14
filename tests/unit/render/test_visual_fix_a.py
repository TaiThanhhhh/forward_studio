"""Unit tests cho PHẦN A (cờ visual_fix_a + body_bright)."""
import json
import os
import subprocess
import tempfile
import unittest

from engines import adapter
from vidlib.common import ROOT
from vidlib.qa.checks.visual_craft import check_place_missing
from vidlib.render import codeshot


def _run_node(script_body):
    cmd = ["node", "--input-type=module", "-e", script_body]
    r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, encoding="utf-8", check=True)
    return json.loads(r.stdout.strip().splitlines()[-1])


class TestA1InsidePlaceLayers(unittest.TestCase):
    def test_motion_system_has_visual_fix_a_default_false(self):
        with open(os.path.join(ROOT, "brand", "motion_system.json"), encoding="utf-8") as fh:
            ms = json.load(fh)
        self.assertIn("visual_fix_a", ms)
        self.assertFalse(ms["visual_fix_a"])

    def test_inside_shots_never_get_apartment_night(self):
        script = r"""
import * as THREE from './vendor/three/three.module.js';
import * as MO from './lib/motion/motion.js';
import * as P from './engines/three/paint.js';
import * as CAST from './engines/three/cast.js';
import * as PROPS from './engines/three/props.js';
import { build, isInsideShotSpec, estimatePropSizeM } from './engines/three/scenes/stage.js';

function makeCtx(realSizes) {
  const scene = new THREE.Scene();
  const world = new THREE.Group();
  scene.add(world);
  const camera = new THREE.PerspectiveCamera(40, 9/16, 0.05, 400);
  const group = (parent = world, x = 0, y = 0, z = 0) => {
    const g = new THREE.Group(); g.position.set(x, y, z); parent.add(g); return g;
  };
  const toon = (col, o = {}) => new THREE.MeshStandardMaterial({
    color: typeof col === 'string' && col.startsWith('#') ? col : '#cccccc', ...o,
  });
  const add = (geo, m, x = 0, y = 0, z = 0, parent = world) => {
    const me = new THREE.Mesh(geo, typeof m === 'string' ? toon(m) : m);
    me.position.set(x, y, z); parent.add(me); return me;
  };
  const flat = (col, o = {}) => new THREE.MeshBasicMaterial({ color: '#cccccc', ...o });
  const glow = (col, s, parent = world) => add(new THREE.PlaneGeometry(s, s), flat(col), 0, 0, 0, parent);
  const textPlane = (spec, w, h, parent = world) => add(new THREE.PlaneGeometry(w, h), flat('#ffffff'), 0, 0, 0, parent);
  return {
    THREE, MO, P, CAST, PROPS, scene, world, camera, add, group,
    mat: toon, toon, flat, C: (k) => k, glow, textPlane, textTexture: () => null,
    job: {
      width: 1080, height: 1920, frames: 30, fps: 30,
      world: { colors: {} }, visual_fix_a: true, real_sizes: realSizes,
    },
    params: {}, N: 30, fps: 30, rx: (a) => a * Math.PI / 180,
    key: new THREE.DirectionalLight(), rim: new THREE.DirectionalLight(), hemi: new THREE.HemisphereLight(),
    look3d: { kind: 'cinema', mat: 'physical' }, RAPIER: null,
  };
}

const realSizes = { cup: 0.1, phone: 0.15, bulb: 0.11, adult: 1.72, horse: 1.6 };
const runOne = (p) => build(makeCtx(realSizes), { set: 'black', place_layers: true, visual_fix_a: true, ...p }).stageInfo;
const cases = {
  inside_view: runOne({ inside_view: true, props: [{ id: 'l', type: 'lungs', at: [0, 0, 0] }] }),
  cutaway: runOne({ cutaway: { of: 'b', plane: 'z' }, props: [{ id: 'b', type: 'bulb', at: [0, 0, 0] }] }),
  xray: runOne({ props: [{ id: 'h', type: 'heart', look: 'xray', at: [0, 0, 0] }] }),
  void_ok: runOne({ void_ok: true, props: [{ id: 'c', type: 'cell', at: [0, 0, 0] }] }),
  body_prop_detected: isInsideShotSpec({ props: [{ id: 'org', type: 'body', show: ['lungs'] }] }),
  small_prop_tabletop: runOne({ props: [{ id: 'p1', type: 'phone', at: [0, 0, 0] }] }),
  large_prop_outdoor: runOne({ props: [{ id: 'a1', type: 'adult', at: [0, 0, 0] }] }),
  est_cup: estimatePropSizeM({ type: 'model:cup' }, realSizes),
};
console.log(JSON.stringify(cases));
"""
        res = _run_node(script)
        for key in ("inside_view", "cutaway", "xray", "void_ok"):
            self.assertNotEqual(res[key]["set"], "apartment_night", f"{key} fell back to apartment_night")
            self.assertEqual(res[key]["set"], "black")
            self.assertTrue(res[key]["insideBackdrop"], f"{key} missing insideBackdrop")
        self.assertTrue(res["body_prop_detected"])
        self.assertEqual(res["small_prop_tabletop"]["set"], "tabletop")
        self.assertEqual(res["large_prop_outdoor"]["set"], "apartment_night")
        self.assertAlmostEqual(res["est_cup"], 0.1, places=3)

    def test_job_includes_real_sizes_when_visual_fix_a(self):
        sb = {
            "topic": "side stitch",
            "visual_fix_a": True,
            "shots": [
                {
                    "id": "C01",
                    "beat": "hook",
                    "vo": "Why do runners get side stitches?",
                    "code": {
                        "engine": "three",
                        "scene": "stage",
                        "params": {"set": "black", "inside_view": True, "props": []},
                    },
                }
            ],
        }
        with tempfile.TemporaryDirectory() as tmp:
            spec = codeshot.spec_for(tmp, sb, sb["shots"][0], 30, "cinema3d-night")
            self.assertTrue(spec.params.get("visual_fix_a"))
            job_p = adapter.get("three").job(spec)
            with open(job_p, encoding="utf-8") as fh:
                job = json.load(fh)
            self.assertTrue(job.get("visual_fix_a"))
            self.assertIn("cup", job.get("real_sizes") or {})

    def test_place_missing_exempts_inside_and_body(self):
        csb = {
            "shots": [
                {
                    "id": "C01",
                    "code": {
                        "engine": "three",
                        "scene": "stage",
                        "params": {"set": "black", "inside_view": True, "props": []},
                    },
                },
                {
                    "id": "C02",
                    "code": {
                        "engine": "three",
                        "scene": "stage",
                        "params": {"set": "black", "props": [{"id": "b1", "type": "body"}]},
                    },
                },
            ]
        }
        chk = check_place_missing(csb)
        self.assertTrue(chk.ok)


if __name__ == "__main__":
    unittest.main()
