"""PHẦN E5 — Nhìn xuyên / cắt mở / zoom micro ngay tại chỗ: shader reveal, khớp cơ quan vào thân, tầng micro theo
config/micro_kits.json, thước tỉ lệ, nhúng job có điều kiện, kiểm tra hợp lệ."""
# ruff: noqa: E501  — khối JS nhúng chạy trong Node

import json
import os
import shutil
import subprocess
import unittest

from engines import adapter
from vidlib.common import ROOT


def _node(code):
    r = subprocess.run(["node", "--input-type=module", "-e", code], cwd=ROOT, capture_output=True, text=True,
                       encoding="utf-8", timeout=180)
    if r.returncode != 0:
        raise AssertionError(r.stderr[-3000:])
    return json.loads(r.stdout.strip().splitlines()[-1])


def _cfg(name):
    with open(os.path.join(ROOT, "config", name), encoding="utf-8") as fh:
        return json.load(fh)


class TestRevealConfig(unittest.TestCase):
    def test_micro_kits_levels_and_scale_units(self):
        k = _cfg("micro_kits.json")
        for lv in ("skin_surface", "pores_oil", "bacteria_rods_cocci", "cells", "molecules"):
            self.assertIn(lv, k["levels"])
            self.assertGreater(k["levels"][lv]["view_h_m"], 0)
        self.assertEqual([k["levels"][n]["bar_hint"] for n in k["kits"]["skin_to_bacteria"]], ["10 mm", "100 µm", "2 µm"])
        shapes = {e["shape"] for lv in k["levels"].values() for e in lv["elements"]}
        self.assertLessEqual(shapes, {"sphere", "capsule", "disc", "ring", "strand", "blob", "crease", "chain", "cell"})
        # tầng sau nhỏ hơn tầng trước (đi vào trong, không đi ra)
        for kit in k["kits"].values():
            hs = [k["levels"][n]["view_h_m"] for n in kit]
            self.assertEqual(hs, sorted(hs, reverse=True), kit)

    def test_reveals_defaults_and_tools(self):
        r = _cfg("reveals.json")
        for t in ("xray_reveal", "cut_reveal", "micro_zoom"):
            self.assertIn(t, r)
        self.assertIn(r["cut_reveal"]["interior"], ("organ_wet", "mucosa", "bone"))
        self.assertTrue({"knife", "scissors", "lens"} <= set(r["tools"]))


@unittest.skipUnless(shutil.which("node"), "cần node")
class TestRevealEngine(unittest.TestCase):
    def test_shader_injection_scale_bar_and_micro_build(self):
        out = _node(f"""
import * as THREE from './vendor/three/three.module.js';
import * as RV from './engines/three/reveals.js';
const U = RV.makeRevealUniforms(THREE);
const sh = {{ uniforms: {{}}, vertexShader: THREE.ShaderLib.physical.vertexShader, fragmentShader: THREE.ShaderLib.physical.fragmentShader }};
RV.injectRevealShader(sh, U);
const basic = {{ uniforms: {{}}, vertexShader: THREE.ShaderLib.basic.vertexShader, fragmentShader: THREE.ShaderLib.basic.fragmentShader }};
RV.injectRevealShader(basic, U);
const kits = {json.dumps(_cfg("micro_kits.json"))};
const ctx = {{ THREE }};
const lv = RV.buildMicroLevel(ctx, kits.levels.bacteria_rods_cocci, (n, c) => new THREE.MeshStandardMaterial({{ color: c || '#fff' }}));
const inst = lv.g.children.filter((c) => c.isInstancedMesh).map((c) => c.count);
const cell = RV.buildMicroLevel(ctx, kits.levels.cells, (n, c) => new THREE.MeshStandardMaterial({{ color: c || '#fff' }}));
const back = lv.g.children[0];
console.log(JSON.stringify({{
  vs: sh.vertexShader.includes('vRvW ='), cut: sh.fragmentShader.includes('uCutN') && sh.fragmentShader.includes('discard'),
  fres: sh.fragmentShader.includes('rvFr = pow'), uni: Object.keys(sh.uniforms).length,
  basicOk: basic.fragmentShader.includes('rvFr = 0.0'),
  inst, cellCount: cell.g.children.filter((c) => c.isInstancedMesh)[0].count,
  backAlways: back.material.depthFunc === THREE.AlwaysDepth && back.material.depthWrite,
  scales: [RV.niceScale(0.012), RV.niceScale(0.00013), RV.niceScale(2.4e-6), RV.niceScale(4e-9)].map((x) => x.label),
}}));
""")
        self.assertTrue(out["vs"])
        self.assertTrue(out["cut"])
        self.assertTrue(out["fres"])
        self.assertGreaterEqual(out["uni"], 13)
        self.assertTrue(out["basicOk"])                                     # material không ánh sáng vẫn biên dịch được
        self.assertEqual(len(out["inst"]), 4)
        self.assertTrue(all(c > 0 for c in out["inst"]))
        self.assertEqual(out["cellCount"], 32)                               # 16 tế bào + 16 nhân
        self.assertTrue(out["backAlways"])                                    # nền tầng micro ghi độ sâu thật (không bị cắt)
        self.assertEqual(out["scales"], ["10 mm", "100 µm", "2 µm", "2 nm"])

    def _stage(self, params, script, frames=60):
        tmp = os.path.join(ROOT, "projects", "_tmp_e5_stage")
        try:
            os.makedirs(tmp, exist_ok=True)
            adapter.ThreeEngine().job(adapter.ShotSpec(sid="C01", engine="three", scene="stage", params=params, frames=frames,
                                                       style="cinema3d-night", work=tmp))
            job = os.path.join(tmp, "job.json").replace("\\", "/")
            return _node(f"""
import * as THREE from './vendor/three/three.module.js';
import * as MO from './lib/motion/motion.js';
import * as PROPS from './engines/three/props.js';
import * as CAST from './engines/three/cast.js';
import {{ build }} from './engines/three/scenes/stage.js';
import fs from 'node:fs';
const job = JSON.parse(fs.readFileSync('{job}', 'utf8'));
const world = new THREE.Group();
const ctx = {{ THREE, MO, PROPS, CAST, world, N: job.frames, fps: 30, job,
  C: () => '#ffffff', toon: () => new THREE.MeshBasicMaterial(), flat: () => new THREE.MeshBasicMaterial(),
  glow: (c, size, p = world) => {{ const me = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial()); p.add(me); return me; }},
  add: (geo, m, x = 0, y = 0, z = 0, p = world) => {{ const me = new THREE.Mesh(geo, new THREE.MeshBasicMaterial()); me.position.set(x, y, z); p.add(me); return me; }},
  group: (p = world, x = 0, y = 0, z = 0) => {{ const g = new THREE.Group(); g.position.set(x, y, z); p.add(g); return g; }},
  textPlane: (spec, w, h, parent = world) => {{ const me = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial()); me.userData.text = spec.text; me.userData.setText = (t) => {{ me.userData.text = t; }}; parent.add(me); return me; }} }};
const S = build(ctx, job.params);
{script}
""")
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_xray_fits_organs_into_torso_and_pushes_in(self):
        p = {"in_place_reveals": True, "props": [
            {"id": "man", "type": "adult", "at": [0, 0, 0], "h": 1.75, "pose": "stand"},
            {"id": "inner", "type": "body", "at": [0, 0, 0], "focus": "stomach"}],
            "camera": [{"u": 0, "pos": [0, 1.2, 2.6], "look": [0, 1.1, 0]}],
            "reveals": [{"type": "xray_reveal", "of": "man", "inside": "inner", "focus": "stomach", "u": [0.1, 0.8]}]}
        out = self._stage(p, """
const a = S.frame(0);
const innerG = S.objectOf('inner'), man = S.objectOf('man');
const vis0 = innerG.visible;
const b = S.frame(59);
const box = (g, onlyVis) => { const bb = new THREE.Box3(); g.updateMatrixWorld(true); g.traverse((o) => { if (o.isMesh && (!onlyVis || o.visible)) { o.geometry.computeBoundingBox(); bb.union(o.geometry.boundingBox.clone().applyMatrix4(o.matrixWorld)); } }); return bb; };
const ib = box(innerG, true), mb = box(man, false);
let fade = null; man.traverse((o) => { if (o.isMesh && o.material && o.material.userData && o.material.userData.rvU) fade = o.material.userData.rvU; });
console.log(JSON.stringify({ vis0, vis1: innerG.visible, d0: Math.hypot(...a.cam.pos.map((v, i) => v - a.cam.look[i])),
  d1: Math.hypot(...b.cam.pos.map((v, i) => v - b.cam.look[i])), on: fade && fade.uRvOn.value, r: fade && fade.uRvR.value,
  innerY: [ib.min.y, ib.max.y], manY: [mb.min.y, mb.max.y], dof: b.dof.focus }));
""")
        self.assertFalse(out["vis0"])                     # bên trong chưa hiện trước mốc
        self.assertTrue(out["vis1"])
        self.assertEqual(out["on"], 1)
        self.assertGreater(out["r"], 0.05)
        self.assertLess(out["d1"], out["d0"] * 0.8)          # máy đẩy vào
        lo, hi = out["manY"]
        self.assertGreater(out["innerY"][0], lo + 0.3 * (hi - lo))   # cơ quan nằm trong thân, không ở chân
        self.assertLess(out["innerY"][1], hi)

    def test_cut_and_micro_zoom_drive_uniforms_camera_and_scale_bar(self):
        p = {"in_place_reveals": True, "props": [
            {"id": "apple", "type": "sphere", "at": [0, 0, 0], "r": 0.06, "color": "#c0392b"},
            {"id": "hand", "type": "box", "at": [0.5, 0, 0], "size": [0.2, 0.05, 0.1]}],
            "camera": [{"u": 0, "pos": [0, 0.2, 0.6], "look": [0, 0.06, 0]}],
            "reveals": [{"type": "cut_reveal", "of": "apple", "tool": "knife", "u": [0.0, 0.3]},
                        {"type": "micro_zoom", "of": "hand", "focus": [0.5, 0.05, 0], "u": [0.4, 1.0]}]}
        out = self._stage(p, """
const r = [];
for (const f of [0, 10, 20, 26, 40, 55, 89]) {
  const st = S.frame(f);
  let U = null; S.objectOf('apple').traverse((o) => { if (o.isMesh && o.material.userData && o.material.userData.rvU) U = o.material.userData.rvU; });
  const bar = world.getObjectByName('micro_scale_bar');
  const lab = bar && bar.visible ? bar.children.find((c) => c.userData.text !== undefined).userData.text : null;
  const tool = world.getObjectByName('cut_tool_knife');
  r.push({ f, cutOn: U ? U.uCutOn.value : null, d: U ? U.uCutD.value : null, side: U ? 0 : null, tool: tool ? tool.visible : null,
    cam: Math.hypot(...st.cam.pos.map((v, i) => v - st.cam.look[i])), lab, micro: world.getObjectByName('micro_zoom').visible });
}
console.log(JSON.stringify(r));
""", frames=90)
        by = {x["f"]: x for x in out}
        self.assertEqual(by[0]["cutOn"], 1)
        self.assertGreater(by[0]["d"], by[20]["d"])                   # mặt cắt tiến vào trong
        self.assertTrue(by[10]["tool"])
        self.assertFalse(by[89]["tool"])
        self.assertFalse(by[20]["micro"])
        self.assertTrue(by[89]["micro"])
        self.assertLess(by[89]["cam"], 0.5)                           # máy đã đi vào tầng micro (khoảng cách ≥ near)
        self.assertGreater(by[89]["cam"], 0.05)
        labs = [by[f]["lab"] for f in (55, 89) if by[f]["lab"]]
        self.assertTrue(labs)
        self.assertTrue(any(u in labs[-1] for u in ("µm", "nm")), labs)


class TestRevealJobAndValidation(unittest.TestCase):
    def _job(self, params):
        tmp = os.path.join(ROOT, "projects", "_tmp_e5_job")
        try:
            os.makedirs(tmp, exist_ok=True)
            adapter.ThreeEngine().job(adapter.ShotSpec(sid="C01", engine="three", scene="stage", params=params, frames=30,
                                                       style="cinema3d-night", work=tmp))
            with open(os.path.join(tmp, "job.json"), encoding="utf-8") as fh:
                return json.load(fh)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_job_embeds_only_when_used(self):
        plain = self._job({"props": [{"id": "a", "type": "box"}]})
        self.assertNotIn("reveals_cfg", plain)
        self.assertNotIn("micro_kits", plain)
        no_flag = self._job({"props": [{"id": "a", "type": "box"}], "reveals": [{"type": "cut_reveal", "of": "a"}]})
        self.assertNotIn("reveals_cfg", no_flag)                       # cờ in_place_reveals / film_look tắt → bỏ qua
        cut = self._job({"in_place_reveals": True, "props": [{"id": "a", "type": "box"}],
                         "reveals": [{"type": "cut_reveal", "of": "a"}]})
        self.assertIn("reveals_cfg", cut)
        self.assertNotIn("micro_kits", cut)
        self.assertIn("materials3d_living", cut)                     # mặt trong dùng chất liệu sống E2
        mz = self._job({"film_look": True, "props": [{"id": "a", "type": "box"}], "reveals": [{"type": "micro_zoom", "of": "a"}]})
        self.assertIn("micro_kits", mz)

    def test_validation(self):
        ok = {"props": [{"id": "a", "type": "box"}, {"id": "b", "type": "body"}],
              "reveals": [{"type": "xray_reveal", "of": "a", "inside": "b"}, {"type": "micro_zoom", "kit": "skin_to_cells"}]}
        self.assertEqual(adapter.stage_reveal_errors(ok), [])
        bad = {"props": [{"id": "a", "type": "box"}],
               "reveals": [{"type": "peel"}, {"type": "cut_reveal", "of": "zz", "tool": "laser"},
                           {"type": "xray_reveal", "of": "a", "inside": "ghost"}, {"type": "micro_zoom", "levels": ["atoms"]},
                           {"type": "micro_zoom", "u": [0.2]}]}
        errs = adapter.stage_reveal_errors(bad)
        joined = " | ".join(errs)
        for frag in ("peel", "'zz'", "laser", "ghost", "atoms", "u phải là"):
            self.assertIn(frag, joined)


if __name__ == "__main__":
    unittest.main()
