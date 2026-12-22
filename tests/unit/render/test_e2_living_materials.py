"""PHẦN E2 — Chất liệu sống: 11 preset có tham số, decal lan dần theo frame, job.json cũ không đổi khi cờ tắt."""

import json
import os
import shutil
import subprocess
import unittest

from engines.js_source import js_source
from engines import adapter
from vidlib.common import ROOT

REQUIRED = ("skin", "organ_wet", "mucosa", "blood_vessel", "bone", "fabric", "glass", "water", "soap_foam", "dirt", "burn")
DECAL_KINDS = ("dirt", "burn", "wet", "cut", "inflammation")


def _read(*parts):
    if parts[0] == "engines" and parts[-1].endswith(".js"):          # file đã tách: đọc cả các phần
        return js_source(*parts[1:])
    with open(os.path.join(ROOT, *parts), encoding="utf-8") as fh:
        return fh.read()


def _node(code):
    r = subprocess.run(["node", "--input-type=module", "-e", code], cwd=ROOT, capture_output=True, text=True,
                       encoding="utf-8", timeout=120)
    if r.returncode != 0:
        raise AssertionError(r.stderr[-2000:])
    return json.loads(r.stdout.strip().splitlines()[-1])


class TestLivingPresets(unittest.TestCase):
    def setUp(self):
        self.raw = json.loads(_read("config", "materials3d.json"))
        self.living = adapter.materials3d_living()

    def test_eleven_presets_with_physical_parameters(self):
        pre = self.living["presets"]
        for name in REQUIRED:
            self.assertIn(name, pre, name)
            for k in ("color", "roughness", "ior", "wetness"):
                self.assertIn(k, pre[name], f"{name}.{k}")
        skin = pre["skin"]
        self.assertGreater(skin["transmission"], 0)                    # giả tán xạ dưới da
        self.assertGreater(skin["thickness"], 0)
        self.assertGreater(skin["sheen"], 0)
        self.assertIn("sheenColor", skin)
        self.assertEqual(pre["organ_wet"]["clearcoat"], 0.92)
        self.assertEqual(pre["organ_wet"]["clearcoatRoughness"], 0.14)
        self.assertEqual(pre["organ_wet"]["proc"]["kind"], "wrinkle")
        self.assertGreater(pre["fabric"]["sheen"], 0)
        self.assertGreater(pre["soap_foam"]["iridescence"], 0)
        self.assertEqual(len(pre["soap_foam"]["iridescenceThicknessRange"]), 2)
        self.assertAlmostEqual(pre["water"]["ior"], 1.333, places=3)
        self.assertNotIn("source", skin)                                 # không nhúng trường nguồn vào job

    def test_decal_kinds_and_anatomy_map(self):
        for k in DECAL_KINDS:
            self.assertIn(k, self.living["decals"])
            self.assertIn(self.living["decals"][k]["shape"], ("blob", "line"))
        self.assertEqual(self.living["decals"]["cut"]["shape"], "line")
        self.assertEqual(self.living["anatomy_map"]["soft_tissue"], "organ_wet")
        for v in self.living["anatomy_map"].values():
            self.assertIn(v, self.living["presets"])

    def test_base_library_unchanged_so_old_jobs_keep_hash(self):
        lib = adapter.materials3d_library()
        self.assertNotIn("organ_wet", lib)
        self.assertNotIn("living", lib)
        self.assertFalse(adapter._needs_living_materials({"props": [{"id": "a", "type": "tire", "material": "rubber_new"}]}))
        self.assertTrue(adapter._needs_living_materials({"living_materials": True}))
        self.assertTrue(adapter._needs_living_materials({"film_look": True}))
        self.assertTrue(adapter._needs_living_materials({"props": [{"id": "a", "material": "organ_wet"}]}))
        self.assertIn("soap_foam", adapter.materials3d_vocab())

    def test_job_embeds_living_block_only_when_flag_on(self):
        tmp = os.path.join(ROOT, "projects", "_tmp_e2_job")
        try:
            eng = adapter.ThreeEngine()
            base = {"props": [{"id": "hand", "type": "box"}]}
            jobs = {}
            for tag, extra in (("off", {}), ("on", {"living_materials": True})):
                work = os.path.join(tmp, tag)
                os.makedirs(work, exist_ok=True)
                spec = adapter.ShotSpec(sid="C01", engine="three", scene="stage", params={**base, **extra}, frames=30,
                                        style="cinema3d-night", work=work)
                eng.job(spec)
                jobs[tag] = _read_job(work)
            self.assertNotIn("materials3d_living", jobs["off"])
            self.assertIn("materials3d_living", jobs["on"])
            self.assertIn("organ_wet", jobs["on"])
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_decal_validation(self):
        ok = {"props": [{"id": "hand"}], "decals": [{"kind": "dirt", "of": "hand"}]}
        self.assertEqual(adapter.stage_decal_errors(ok), [])
        bad = {"props": [{"id": "hand"}], "decals": [{"kind": "mud", "of": "nose"}]}
        errs = adapter.stage_decal_errors(bad)
        self.assertEqual(len(errs), 2)


def _read_job(d):
    for root, _dirs, files in os.walk(d):
        for f in files:
            if f == "job.json":
                with open(os.path.join(root, f), encoding="utf-8") as fh:
                    return fh.read()
    return ""


@unittest.skipUnless(shutil.which("node"), "cần node")
class TestMaterialsAndDecalsInNode(unittest.TestCase):
    def test_wet_params_and_living_override(self):
        out = _node("""
import * as M from './engines/three/materials.js';
const dry = M.wetParams({ roughness: 0.6, clearcoat: 0.1, clearcoatRoughness: 0.4 });
const wet = M.wetParams({ roughness: 0.6, clearcoat: 0.1, clearcoatRoughness: 0.4, wetness: 1 });
const ctx = { job: { materials3d: { skin: { color: '#111111' }, glass: { color: '#222222' } },
                     materials3d_living: { presets: { skin: { color: '#c99579' } },
                                           anatomy_map: { soft_tissue: 'organ_wet' } } } };
const off = { job: { materials3d: { skin: { color: '#111111' } } } };
console.log(JSON.stringify({ dry, wet, lib: M.materialLibrary(ctx).skin.color, keep: M.materialLibrary(ctx).glass.color,
  libOff: M.materialLibrary(off).skin.color, an: M.livingName(ctx, 'soft_tissue'),
  anOff: M.livingName(off, 'soft_tissue') }));
""")
        self.assertEqual(out["dry"]["roughness"], 0.6)
        self.assertAlmostEqual(out["wet"]["roughness"], 0.3)
        self.assertEqual(out["wet"]["clearcoat"], 1)
        self.assertAlmostEqual(out["wet"]["clearcoatRoughness"], 0.06)
        self.assertEqual(out["lib"], "#c99579")
        self.assertEqual(out["keep"], "#222222")
        self.assertEqual(out["libOff"], "#111111")
        self.assertEqual(out["an"], "organ_wet")
        self.assertEqual(out["anOff"], "soft_tissue")

    def test_decal_spreads_over_frames_and_dissolves_when_reversed(self):
        out = _node("""
import * as D from './engines/three/decals.js';
const k = { shape: 'blob', edge: 0.35, noise: 0.5 };
const pts = []; for (let i = 0; i < 400; i++) { const a = i * 2.39996, z = 1 - 2 * (i + 0.5) / 400, r = Math.sqrt(1 - z * z);
  pts.push([Math.cos(a) * r * 0.5, Math.sin(a) * r * 0.5, z * 0.5]); }
const cover = (d, f) => { const R = D.decalRadius(d, f); let s = 0;
  for (const p of pts) s += D.decalMask(p, [0, 0, 0.5], R, k); return s / pts.length; };
const grow = { f0: 10, f1: 40, r0: 0, r1: 0.6 }, fade = { f0: 10, f1: 40, r0: 0.6, r1: 0.05 };
const line = { shape: 'line', edge: 0.3, noise: 0.1 };
console.log(JSON.stringify({
  grow: [0, 10, 20, 30, 40, 60].map((f) => cover(grow, f)),
  fade: [0, 10, 25, 40].map((f) => cover(fade, f)),
  det: D.decalMask([0.1, 0.05, 0.45], [0, 0, 0.5], 0.3, k) === D.decalMask([0.1, 0.05, 0.45], [0, 0, 0.5], 0.3, k),
  lineOn: D.decalMask([0.1, 0, 0], [0, 0, 0], 0.3, line, [1, 0, 0]),
  lineOff: D.decalMask([0, 0.1, 0], [0, 0, 0], 0.3, line, [1, 0, 0]),
}));
""")
        g = out["grow"]
        self.assertEqual(g[0], 0)
        self.assertEqual(g[1], 0)                        # chưa tới mốc bắt đầu
        self.assertTrue(g[2] < g[3] < g[4], g)          # lan dần theo frame
        self.assertAlmostEqual(g[4], g[5])              # giữ nguyên sau khi lan xong
        fd = out["fade"]
        self.assertAlmostEqual(fd[0], fd[1])           # vết bẩn có sẵn trước mốc
        self.assertTrue(fd[1] > fd[2] > fd[3], fd)      # rồi tan dần
        self.assertTrue(out["det"])
        self.assertGreater(out["lineOn"], 0.9)
        self.assertLess(out["lineOff"], 0.01)

    def test_shader_injection_on_real_three_shaders(self):
        out = _node("""
import * as THREE from './vendor/three/three.module.js';
import * as D from './engines/three/decals.js';
const res = {};
for (const name of ['physical', 'standard', 'toon', 'lambert']) {
  const L = THREE.ShaderLib[name];
  const sh = { vertexShader: L.vertexShader, fragmentShader: L.fragmentShader, uniforms: {} };
  const ok = D.injectDecalShader(sh, { uDecN: { value: 1 } });
  const resolve = (s) => s.replace(/#include <(\\w+)>/g, (m, n) => THREE.ShaderChunk[n] || m);
  const fs = resolve(sh.fragmentShader);
  res[name] = { ok, vary: sh.vertexShader.includes('vDecalW = (modelMatrix'), uni: 'uDecN' in sh.uniforms,
    rough: fs.includes('decalRoughK') && sh.fragmentShader.includes('roughnessFactor = mix(roughnessFactor'),
    emi: sh.fragmentShader.includes('totalEmissiveRadiance += decalEmi'),
    order: fs.indexOf('diffuseColor.rgb = mix(diffuseColor.rgb, uDecCol[i]') > fs.indexOf('vec4 diffuseColor') };
}
console.log(JSON.stringify(res));
""")
        for name in ("physical", "standard", "toon", "lambert"):
            self.assertTrue(out[name]["ok"], name)
            self.assertTrue(out[name]["vary"], name)
            self.assertTrue(out[name]["uni"], name)
            self.assertTrue(out[name]["emi"], name)
            self.assertTrue(out[name]["order"], name)
        self.assertTrue(out["physical"]["rough"])
        self.assertTrue(out["standard"]["rough"])

    def test_attach_decals_follows_prop_and_clones_materials(self):
        out = _node("""
import * as THREE from './vendor/three/three.module.js';
import * as D from './engines/three/decals.js';
const shared = new THREE.MeshStandardMaterial({ color: '#cccccc' });
const g = new THREE.Group(); const m = new THREE.Mesh(new THREE.BoxGeometry(0.2, 0.4, 0.2), shared); g.add(m);
const other = new THREE.Mesh(new THREE.BoxGeometry(1, 1, 1), shared);
const ctx = { THREE, job: { materials3d_living: { decals: { burn: {
  shape: 'blob', color: '#111111', mix: 0.9, roughness: 0.9,
  edge: 0.3, noise: 0.4, rim: '#ff4400', rim_w: 0.2, emissive: '#ff2200' } } } } };
const items = { hand: { id: 'hand', o: { g } } };
const DEC = D.attachDecals(ctx, [{ kind: 'burn', of: 'hand', u0: 0.2, u1: 0.6, spread_from: 0, spread_to: 0.5 },
                                  { kind: 'nope', of: 'hand' }, { kind: 'burn', of: 'ghost' }], items, { NS: 101 });
const r = []; for (const f of [0, 20, 40, 60, 100]) { DEC.update(f); r.push(+DEC.list[0].radius.toFixed(4)); }
const c0 = DEC.list[0].world.clone(); g.position.set(1, 0, 0); DEC.update(60); const c1 = DEC.list[0].world.clone();
console.log(JSON.stringify({ n: DEC.list.length, r, cloned: m.material !== shared, otherKeeps: other.material === shared,
  patched: !!m.material.userData.__decalPatched, moved: +(c1.x - c0.x).toFixed(4) }));
""")
        self.assertEqual(out["n"], 1)                     # bỏ decal sai loại / sai prop
        r = out["r"]
        self.assertEqual(r[0], 0)
        self.assertTrue(r[1] <= r[2] < r[3], r)
        self.assertAlmostEqual(r[3], r[4])
        self.assertAlmostEqual(r[3], 0.2)                 # 0.5 × cạnh lớn nhất 0.4 m
        self.assertTrue(out["cloned"])
        self.assertTrue(out["otherKeeps"])
        self.assertTrue(out["patched"])
        self.assertAlmostEqual(out["moved"], 1.0)         # decal bám theo prop


class TestStageWiring(unittest.TestCase):
    def test_stage_and_anatomy_use_living_data(self):
        st = _read("engines", "three", "scenes", "stage.js")
        self.assertIn("import { attachDecals } from '../decals.js';", st)
        self.assertIn("ctx.job.materials3d_living", st)
        self.assertIn("DECALS.update(fs)", st)
        an = _read("engines", "three", "anatomy.js")
        self.assertIn("anatomy_map", an)
        mats = _read("engines", "three", "materials.js")
        for k in ("transmission", "thickness", "sheenColor", "sheenRoughness", "clearcoatRoughness", "iridescence",
                  "wetness"):
            self.assertIn(k, mats)


if __name__ == "__main__":
    unittest.main()
