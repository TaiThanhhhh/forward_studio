"""Unit tests cho PHẦN A (cờ visual_fix_a + body_bright)."""
import json
import os
import subprocess
import tempfile
import unittest

from engines import adapter
from vidlib.common import ROOT
from vidlib.plan.verb_motion import apply_verb_motion, detect_verbs
from vidlib.qa import lightcheck, qagate
from vidlib.qa.checks.verb_motion import check_verb_motion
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


class TestA2VoHeroAndHookGate(unittest.TestCase):
    def test_pick_hero_by_vo_and_fallback_to_character(self):
        script = r"""
import { pickHeroProp } from './engines/three/frame_fill.js';
const props = [
  { id: 'r1', type: 'ruler', at: [0, 0, 0] },
  { id: 'g1', type: 'glow', at: [0, 0, 0] },
  { id: 'stomach', type: 'stomach', at: [0, 0, 0] },
  { id: 'lungs', type: 'lungs', at: [0.3, 0, 0] },
  { id: 'runner', type: 'card2d', draw: 'rig:athlete', at: [-0.4, 0, 0] },
];
const res = {
  match_lungs: pickHeroProp(props, 'Your lungs expand as you breathe.', true)?.id,
  match_stomach: pickHeroProp(props, 'Heavy water sloshes inside your stomach.', true)?.id,
  fallback_char: pickHeroProp(
    [{ id: 'r1', type: 'ruler' }, { id: 'b1', type: 'box' }, { id: 'p1', type: 'card2d', draw: 'rig:casual' }],
    'Something weird happens right here.',
    true,
  )?.id,
  never_ruler_glow: pickHeroProp([{ id: 'r1', type: 'ruler' }, { id: 'g1', type: 'glow' }], 'A glowing ruler.', true),
};
console.log(JSON.stringify(res));
"""
        res = _run_node(script)
        self.assertEqual(res["match_lungs"], "lungs")
        self.assertEqual(res["match_stomach"], "stomach")
        self.assertEqual(res["fallback_char"], "p1")
        self.assertIsNone(res["never_ruler_glow"])

    def test_overlay_bounds_included_in_ndc(self):
        script = r"""
import * as THREE from './vendor/three/three.module.js';
import { includeOverlaysInNDC } from './engines/three/frame_fill.js';
const cam = new THREE.PerspectiveCamera(40, 1080/1920, 0.1, 100);
cam.position.set(0, 1, 3); cam.lookAt(0, 1, 0); cam.updateMatrixWorld();
const box = new THREE.Mesh(new THREE.BoxGeometry(0.4, 0.4, 0.4));
box.position.set(0, 1, 0);
const base = { minX: -0.2, maxX: 0.2, minY: -0.2, maxY: 0.2 };
const out = includeOverlaysInNDC(
  base,
  [{ kind: 'circle', of: 'hero', radius: 360, offset: [240, 0] }],
  () => box, cam, THREE, 1080, 1920,
);
console.log(JSON.stringify(out));
"""
        res = _run_node(script)
        self.assertGreater(res["maxX"], 0.9)

    def test_hook_frame_fill_red_when_blocking_and_yellow_otherwise(self):
        m_bad = {
            "max_void": 0.60,
            "void_ratio": 0.45,
            "hero_area": 0.30,
            "hook_metrics": {"sid": "C01", "void_ratio": 0.72, "hero_area": 0.14, "edge_clip": 0.40},
        }
        chk_red = lightcheck.hook_frame_fill_check(m_bad, csb={"shots": [{"id": "C01"}]}, blocking=True)
        self.assertEqual(chk_red.severity, "red")
        self.assertIs(chk_red.ok, False)
        self.assertEqual(qagate.level(chk_red.label_vi, chk_red.ok, check_id=chk_red.id), "red")

        chk_yel = lightcheck.hook_frame_fill_check(m_bad, csb={"shots": [{"id": "C01"}]}, blocking=False)
        self.assertEqual(chk_yel.severity, "yellow")
        self.assertIsNone(chk_yel.ok)

        m_ok = {
            "max_void": 0.60,
            "hook_metrics": {"sid": "C01", "void_ratio": 0.42, "hero_area": 0.38, "edge_clip": 0.05},
        }
        chk_ok = lightcheck.hook_frame_fill_check(m_ok, csb={"shots": [{"id": "C01"}]}, blocking=True)
        self.assertEqual(chk_ok.severity, "green")
        self.assertIs(chk_ok.ok, True)


class TestA3VerbMotion(unittest.TestCase):
    def test_apply_verb_motion_run_and_ride(self):
        sb = {
            "topic": "side stitch",
            "visual_fix_a": True,
            "shots": [
                {
                    "id": "C01",
                    "vo": "Runners sprint down the path.",
                    "code": {
                        "engine": "three",
                        "scene": "stage",
                        "params": {
                            "set": "apartment_night",
                            "props": [{"id": "r1", "type": "card2d", "draw": "rig:athlete", "at": [0, 0, 0]}],
                        },
                    },
                },
                {
                    "id": "C02",
                    "vo": "Even horseback riders get stitches.",
                    "code": {
                        "engine": "three",
                        "scene": "stage",
                        "params": {
                            "set": "apartment_night",
                            "props": [{"id": "p1", "type": "adult", "at": [0, 0, 0]}],
                        },
                    },
                },
            ],
        }
        self.assertEqual(detect_verbs(sb["shots"][0]["vo"])[0]["verb"], "run")
        self.assertEqual(detect_verbs(sb["shots"][1]["vo"])[0]["verb"], "ride")
        # Trước khi apply: QA verb_motion báo VÀNG
        chk_before = check_verb_motion(sb)
        self.assertEqual(chk_before.severity, "yellow")
        self.assertIsNone(chk_before.ok)
        # Sau khi apply: người chạy có action 'run', có keys di chuyển, có set 'track'; cưỡi ngựa có horse + rider
        out = apply_verb_motion(sb)
        p0 = out["shots"][0]["code"]["params"]
        self.assertEqual(p0["set"], "track")
        self.assertEqual(p0["props"][0]["action"], "run")
        self.assertGreaterEqual(len(p0["props"][0]["keys"]), 2)
        p1 = out["shots"][1]["code"]["params"]
        horse = next((pr for pr in p1["props"] if pr.get("type") == "horse"), None)
        self.assertIsNotNone(horse)
        self.assertEqual(horse["gait"], "trot")
        rider = next((pr for pr in p1["props"] if pr.get("id") == "p1"), None)
        self.assertEqual(rider["ride_of"], horse["id"])
        # Sau khi apply: QA verb_motion đạt XANH
        chk_after = check_verb_motion(out)
        self.assertEqual(chk_after.severity, "green")
        self.assertIs(chk_after.ok, True)


class TestA4BodyBright(unittest.TestCase):
    def test_body_bright_flag_default_false_and_sets_day_and_warm_bg(self):
        with open(os.path.join(ROOT, "brand", "motion_system.json"), encoding="utf-8") as fh:
            ms = json.load(fh)
        self.assertIn("body_bright", ms)
        self.assertFalse(ms["body_bright"])

        script = r"""
import * as THREE from './vendor/three/three.module.js';
import * as MO from './lib/motion/motion.js';
import * as P from './engines/three/paint.js';
import * as CAST from './engines/three/cast.js';
import * as PROPS from './engines/three/props.js';
import { build } from './engines/three/scenes/stage.js';

function makeCtx() {
  const scene = new THREE.Scene();
  const world = new THREE.Group();
  scene.add(world);
  const camera = new THREE.PerspectiveCamera(40, 9/16, 0.05, 400);
  const group = (parent = world, x = 0, y = 0, z = 0) => {
    const g = new THREE.Group(); g.position.set(x, y, z); parent.add(g); return g;
  };
  const toon = (col, o = {}) => new THREE.MeshStandardMaterial({ color: '#cccccc', ...o });
  const add = (geo, m, x = 0, y = 0, z = 0, parent = world) => {
    const me = new THREE.Mesh(geo, typeof m === 'string' ? toon(m) : m);
    me.position.set(x, y, z); parent.add(me); return me;
  };
  const flat = (col, o = {}) => new THREE.MeshBasicMaterial({ color: '#cccccc', ...o });
  return {
    THREE, MO, P, CAST, PROPS, scene, world, camera, add, group,
    mat: toon, toon, flat, C: (k) => k,
    glow: (c, s, pa = world) => add(new THREE.PlaneGeometry(s, s), flat(c), 0, 0, 0, pa),
    textPlane: (sp, w, h, pa = world) => add(new THREE.PlaneGeometry(w, h), flat('#ffffff'), 0, 0, 0, pa),
    textTexture: () => null,
    job: { width: 1080, height: 1920, frames: 30, fps: 30, world: { colors: {} }, visual_fix_a: true, body_bright: true },
    params: {}, N: 30, fps: 30, rx: (a) => a * Math.PI / 180,
    key: new THREE.DirectionalLight(), rim: new THREE.DirectionalLight(), hemi: new THREE.HemisphereLight(),
    look3d: { kind: 'cinema', mat: 'physical' }, RAPIER: null,
  };
}
const sIn = build(makeCtx(), {
  set: 'black', place_layers: true, visual_fix_a: true, body_bright: true,
  inside_view: true, props: [{ id: 'l', type: 'lungs', at: [0, 0, 0] }],
});
const sOut = build(makeCtx(), {
  set: 'track', place_layers: true, visual_fix_a: true, body_bright: true,
  props: [{ id: 'r', type: 'adult', gait: 'run', at: [0, 0, 0] }],
});
console.log(JSON.stringify({
  inBg: sIn.frame(0).bgColor,
  outBg: sOut.frame(0).bgColor,
  inLight: Boolean(sIn.frame(0).dayLight),
  outLight: Boolean(sOut.frame(0).dayLight),
}));
"""
        res = _run_node(script)
        self.assertEqual(res["inBg"], "#f3e6e2")
        self.assertEqual(res["outBg"], "#e2eff8")
        self.assertTrue(res["inLight"])
        self.assertTrue(res["outLight"])


if __name__ == "__main__":
    unittest.main()
