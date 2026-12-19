"""PHẦN E4 — Mô phỏng thấy được: bake tất định theo seed, trọng lực/va chạm hợp lý, bọt instanced iridescence,
nối prop_actions (pour/splash/foam_on/steam/burn), nhúng job có điều kiện, physics_sanity [P5]."""
# ruff: noqa: E501  — khối JS nhúng chạy trong Node

import json
import os
import shutil
import subprocess
import unittest

from engines import adapter
from vidlib.common import ROOT
from vidlib.plan import cinema_lint


def _node(code):
    r = subprocess.run(["node", "--input-type=module", "-e", code], cwd=ROOT, capture_output=True, text=True,
                       encoding="utf-8", timeout=120)
    if r.returncode != 0:
        raise AssertionError(r.stderr[-2000:])
    return json.loads(r.stdout.strip().splitlines()[-1])


def _kinds():
    with open(os.path.join(ROOT, "config", "sim_kinds.json"), encoding="utf-8") as fh:
        return json.load(fh)


@unittest.skipUnless(shutil.which("node"), "cần node")
class TestSimEngine(unittest.TestCase):
    def test_bake_deterministic_gravity_floor_and_rise(self):
        out = _node(f"""
import * as SIM from './engines/three/sim/index.js';
const K = {json.dumps(_kinds())};
const res = {{}};
for (const kind of ['pour', 'splash', 'drip', 'foam', 'steam', 'smoke', 'fire', 'sparks', 'dust']) {{
  const sp = SIM.resolveSimSpec(K, kind, {{ seed: 11 }});
  const N = SIM.simFrames(sp, 30);
  const a = SIM.bakeSim(sp, N, 30), b = SIM.bakeSim(sp, N, 30), c = SIM.bakeSim({{ ...sp, seed: 12 }}, N, 30);
  let same = a.data.length === b.data.length; for (let i = 0; same && i < a.data.length; i++) if (a.data[i] !== b.data[i]) same = false;
  let diff = false; for (let i = 0; i < a.data.length; i++) if (a.data[i] !== c.data[i]) {{ diff = true; break; }}
  // quỹ đạo hạt số 0: vy trung bình khi còn sống, y thấp nhất, có lúc hiện
  let vy = 0, cnt = 0, ymin = 1e9, shown = 0, finite = true;
  for (let f = 0; f < a.frames; f++) for (let i = 0; i < a.n; i++) {{
    const o = (f * a.n + i) * SIM.STRIDE;
    if (a.data[o + 4] > 0.01) {{ vy += a.data[o + 6]; cnt++; ymin = Math.min(ymin, a.data[o + 1]); shown++; }}
    for (let k = 0; k < SIM.STRIDE; k++) if (!Number.isFinite(a.data[o + k])) finite = false;
  }}
  res[kind] = {{ same, diff, vy: vy / Math.max(1, cnt), ymin, floor: sp.floor ?? null, shown, finite, impacts: a.impacts.length, n: a.n, frames: a.frames }};
}}
const s1 = SIM.bakeCached(SIM.resolveSimSpec(K, 'splash', {{ seed: 3 }}), 40, 30), s2 = SIM.bakeCached(SIM.resolveSimSpec(K, 'splash', {{ seed: 3 }}), 40, 30);
res.cache = [s1.reused, s2.reused, s1.bake === s2.bake];
console.log(JSON.stringify(res));
""")
        for kind, r in out.items():
            if kind == "cache":
                continue
            self.assertTrue(r["same"], f"{kind}: cùng seed phải ra y hệt")
            self.assertTrue(r["diff"], f"{kind}: khác seed phải khác")
            self.assertTrue(r["finite"], kind)
            self.assertGreater(r["shown"], 0, kind)
            if r["floor"] is not None:
                self.assertGreaterEqual(r["ymin"], r["floor"] - 1e-6, f"{kind}: không xuyên sàn")
        for kind in ("pour", "splash", "drip", "sparks"):
            self.assertLess(out[kind]["vy"], 0, f"{kind}: phải rơi xuống")
        for kind in ("steam", "smoke", "fire"):
            self.assertGreater(out[kind]["vy"], 0, f"{kind}: phải bốc lên")
        self.assertGreater(out["pour"]["impacts"], 0)                       # gợn mặt khi nước chạm
        self.assertEqual(out["cache"], [False, True, True])                  # bake dùng lại (F2 sim_reuse_bake)

    def test_foam_is_instanced_iridescent_and_fire_has_sparks(self):
        out = _node(f"""
import * as THREE from './vendor/three/three.module.js';
import * as SIM from './engines/three/sim/index.js';
const K = {json.dumps(_kinds())};
const ctx = {{ THREE, job: {{ height: 1920 }} }};
const foam = SIM.createSim(ctx, K, 'foam', {{ seed: 2 }}, 30);
foam.update(20);
const m = foam.parts[0].fx.mesh;
const e = new THREE.Matrix4(); let vis = 0;
for (let i = 0; i < m.count; i++) {{ m.getMatrixAt(i, e); const s = new THREE.Vector3().setFromMatrixScale(e); if (s.x > 1e-4) vis++; }}
const fire = SIM.createSim(ctx, K, 'fire', {{}}, 30);
fire.update(5);
const pts = fire.parts[0].fx.mesh;
const before = Array.from(pts.geometry.attributes.aAlpha.array).some((v) => v > 0);
fire.update(-3);
const hidden = Array.from(pts.geometry.attributes.aAlpha.array).every((v) => v === 0);
console.log(JSON.stringify({{ inst: m.isInstancedMesh, iri: m.material.iridescence, trans: m.material.transmission, vis,
  fireParts: fire.parts.map((p) => p.fx.render), before, hidden, add: fire.parts[1].fx.mesh.material.blending === THREE.AdditiveBlending,
  none: SIM.createSim(ctx, K, 'lava', {{}}, 30) }}));
""")
        self.assertTrue(out["inst"])
        self.assertGreater(out["iri"], 0)
        self.assertGreater(out["trans"], 0.9)
        self.assertGreater(out["vis"], 5)
        self.assertEqual(out["fireParts"], ["flame", "sparks"])
        self.assertTrue(out["before"])
        self.assertTrue(out["hidden"])                                     # trước mốc bắt đầu: không hiện
        self.assertTrue(out["add"])                                        # tia lửa cộng sáng; lửa trộn thường (thấy trên nền sáng)
        self.assertIsNone(out["none"])

    def test_prop_actions_route_sims_and_keep_old_pour(self):
        acts = adapter._load_prop_actions()
        out = _node(f"""
import * as THREE from './vendor/three/three.module.js';
import * as MO from './lib/motion/motion.js';
import {{ applyPropActions }} from './engines/three/prop_actions.js';
const K = {json.dumps(_kinds())}, PA = {json.dumps(acts)};
const mk = (simOn) => {{
  const world = new THREE.Group(); world.position.y = 0.5;
  const g = new THREE.Group(); g.position.set(0.3, 0.2, 0); world.add(g);
  const ctx = {{ THREE, MO, world, job: {{ height: 1920, prop_actions: PA, sim_kinds: K, ...(simOn ? {{ sim_fx: true }} : {{}}) }} }};
  return {{ ctx, world, item: {{ o: {{ g, parts: {{}} }} }} }};
}};
const a = mk(false);
applyPropActions(a.ctx, a.item, [{{ action: 'splash', u: 0.1 }}, {{ action: 'pour', u: 0.0 }}], 20, 30, 90);
const simA = a.world.children.filter((c) => c.name.startsWith('sim_')).map((c) => c.name);
const streamA = !!a.item._paState.streamGroup;
const b = mk(true);
applyPropActions(b.ctx, b.item, [{{ action: 'pour', u: 0.0 }}], 20, 30, 90);
const simB = b.world.children.filter((c) => c.name.startsWith('sim_'));
const gw = new THREE.Vector3(); b.item.o.g.getWorldPosition(gw); const sw = new THREE.Vector3(); simB[0].getWorldPosition(sw);
const c = mk(true); c.ctx.job.sim_kinds = undefined;
applyPropActions(c.ctx, c.item, [{{ action: 'steam', u: 0 }}], 10, 30, 90);
console.log(JSON.stringify({{ simA, streamA, simB: simB.map((x) => x.name), streamB: !!b.item._paState.streamGroup,
  same: gw.distanceTo(sw) < 1e-6, tilt: b.item.o.g.rotation.z, noKinds: c.world.children.length }}));
""")
        self.assertEqual(out["simA"], ["sim_splash"])          # splash luôn là sim
        self.assertTrue(out["streamA"])                          # pour khi TẮT sim_fx: dòng hạt cũ
        self.assertEqual(out["simB"], ["sim_pour"])            # pour khi BẬT sim_fx: nước mô phỏng
        self.assertFalse(out["streamB"])
        self.assertTrue(out["same"])                             # nhóm sim đặt đúng vị trí prop (kể cả world dời BASE)
        self.assertGreater(out["tilt"], 0)                       # bình nghiêng khi rót
        self.assertEqual(out["noKinds"], 1)                      # thiếu bảng sim → không làm gì (không crash)


class TestSimJobAndSanity(unittest.TestCase):
    def _job(self, params, tag):
        tmp = os.path.join(ROOT, "projects", f"_tmp_e4_{tag}")
        try:
            os.makedirs(tmp, exist_ok=True)
            adapter.ThreeEngine().job(adapter.ShotSpec(sid="C01", engine="three", scene="stage", params=params, frames=30,
                                                       style="cinema3d-night", work=tmp))
            with open(os.path.join(tmp, "job.json"), encoding="utf-8") as fh:
                return json.load(fh)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_job_embeds_sim_tables_only_when_used(self):
        plain = self._job({"props": [{"id": "cup", "type": "box"}]}, "plain")
        self.assertNotIn("sim_kinds", plain)
        pour_off = self._job({"props": [{"id": "cup", "type": "box", "prop_actions": [{"action": "pour", "u": 0}]}]}, "poff")
        self.assertNotIn("sim_kinds", pour_off)                 # pour cũ, cờ tắt → không đổi job
        pour_on = self._job({"sim_fx": True, "props": [{"id": "cup", "type": "box", "prop_actions": [{"action": "pour"}]}]}, "pon")
        self.assertIn("pour", pour_on["sim_kinds"]["kinds"])
        self.assertTrue(pour_on["sim_fx"])
        foam_off = self._job({"props": [{"id": "hand", "type": "box", "prop_actions": [{"action": "foam_on"}]}]}, "foamoff")
        self.assertNotIn("sim_kinds", foam_off)                 # cờ tắt: foam_on giữ no-op như D3 (storyboard cũ không đổi)
        foam = self._job({"film_look": True, "props": [{"id": "hand", "type": "box", "prop_actions": [{"action": "foam_on"}]}]},
                         "foam")
        self.assertIn("foam", foam["sim_kinds"]["kinds"])

    def test_physics_sanity_flags_bad_sims(self):
        ok = {"id": "cup", "prop_actions": [{"action": "pour"}, {"action": "steam"}]}
        self.assertEqual(cinema_lint.sim_sanity_issues("cup", ok), [])
        bad = {"id": "cup", "prop_actions": [{"action": "splash", "sim": {"gravity": 3.0}},
                                             {"action": "steam", "dir": [0, -1, 0]},
                                             {"action": "pour", "speed": 9.0},
                                             {"action": "burn", "size": 0.6}]}
        msgs = cinema_lint.sim_sanity_issues("cup", bad)
        self.assertEqual(len(msgs), 4, msgs)
        self.assertTrue(all(m.startswith("[P5]") for m in msgs))
        sb = {"shots": [{"id": "C01", "mode": "code", "code": {"scene": "stage", "params": {"props": [bad]}}}]}
        lint = cinema_lint.lint_physics_sanity(sb)
        self.assertTrue(any("[P5]" in str(x) for x in lint))

    def test_soft_body_press_reuses_volume_squash(self):
        acts = adapter._load_prop_actions()["actions"]
        self.assertEqual(acts["press"]["kind"], "squash_vol")
        for a in ("pour", "splash", "foam_on", "steam", "burn"):
            self.assertIn(a, acts)
            self.assertTrue(acts[a].get("kind") == "sim" or acts[a].get("sim_kind"), a)


if __name__ == "__main__":
    unittest.main()
