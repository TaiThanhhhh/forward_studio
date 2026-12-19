"""Tuần 27 (WP-1..WP-3): hero finger / subpixel_grid / food_block, hand.wrinkle, peritoneum dựng lại, cut front (R9).

Chạy node trên mã JS thật (như test_b5_anatomy) — không render, chỉ kiểm hình học/màu đổi đúng theo kênh keyable,
và mặc định (không dùng kênh mới) không đổi hình cũ.
"""

import json
import os
import shutil
import subprocess
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

_CTX = r"""
import fs from 'fs';
import * as THREE from './vendor/three/three.module.js';
const mkCtx = (job = {}) => {
  const world = new THREE.Group();
  return {
    THREE, world, job,
    group: (parent = world, x = 0, y = 0, z = 0) => {
      const g = new THREE.Group(); g.position.set(x, y, z); parent.add(g); return g;
    },
    toon: (c) => new THREE.MeshStandardMaterial({ color: new THREE.Color(c) }),
    C: () => null,
  };
};
"""


def _node(body):
    proc = subprocess.run(
        ["node", "--input-type=module", "-e", _CTX + body],
        cwd=ROOT, capture_output=True, text=True, check=True,
    )
    return json.loads(proc.stdout.strip().splitlines()[-1])


@unittest.skipUnless(shutil.which("node"), "cần node")
class TestWeek27Heroes(unittest.TestCase):
    def test_heroes_registered_everywhere(self):
        from vidlib.plan.asset_resolve import HERO_ALIASES, HERO_NAMES

        with open(os.path.join(ROOT, "config", "real_sizes.json"), encoding="utf-8") as fh:
            sizes = json.load(fh)
        with open(os.path.join(ROOT, "engines", "three", "scenes", "stage.js"), encoding="utf-8") as fh:
            stage = fh.read()
        for name in ("finger", "subpixel_grid", "food_block"):
            self.assertIn(name, HERO_NAMES)
            self.assertIn(f"{name}: (p) => PROPS.HERO.{name}(ctx, p)", stage)
            self.assertIn(name, json.dumps(sizes))
        self.assertEqual(HERO_ALIASES["knuckle"], "finger")

    def test_finger_channels(self):
        res = _node(r"""
import { finger } from './engines/three/hero.js';
const ctx = mkCtx();
const a = finger(ctx, { neighbors: true });
const skin = a.g.children[0].children[0].children[0];
const p0 = Float32Array.from(skin.geometry.attributes.position.array);
a.set.wrinkle(1);
const p1 = skin.geometry.attributes.position.array;
let moved = 0; for (let i = 0; i < p0.length; i++) moved = Math.max(moved, Math.abs(p1[i] - p0[i]));
let moved_low = 0;      // đốt gần (y < 0.04) không nhăn
for (let i = 0; i < p0.length; i += 3) {
  if (p0[i + 1] < 0.04) moved_low = Math.max(moved_low, Math.abs(p1[i + 2] - p0[i + 2]));
}
a.set.wrinkle(0);
let back = 0; const p2 = skin.geometry.attributes.position.array;
for (let i = 0; i < p0.length; i++) back = Math.max(back, Math.abs(p2[i] - p0[i]));
const inner = a.g.children.find((c) => c.children.length >= 3 && !c.visible);
const innerHidden = Boolean(inner);
a.set.xray(1); a.set.gap(1); a.set.bubble(1);
const lift = a.g.children[0];
const gas = inner.children[2];
console.log(JSON.stringify({ moved, moved_low, back, innerHidden, innerShown: inner.visible, liftY: lift.position.y,
  gasVisible: gas.visible, gasR: gas.scale.x, digits: a.g.children.length }));
""")
        self.assertGreater(res["moved"], 0.0005, "wrinkle=1 phải lõm đệm ngón")
        self.assertLess(res["moved_low"], 1e-9, "đốt gần không nhăn")
        self.assertLess(res["back"], 1e-9, "wrinkle=0 trả đúng hình gốc")
        self.assertTrue(res["innerHidden"])
        self.assertTrue(res["innerShown"])
        self.assertAlmostEqual(res["liftY"], 0.004, places=6)
        self.assertTrue(res["gasVisible"])
        self.assertGreater(res["gasR"], 0.002)

    def test_subpixel_grid_channels(self):
        res = _node(r"""
import { subpixel_grid } from './engines/three/hero.js';
const ctx = mkCtx();
const s = subpixel_grid(ctx, { cols: 4, rows: 5 });
const ims = s.g.children.filter((c) => c.isInstancedMesh);
s.set.b(0);
console.log(JSON.stringify({ n: ims.length, count: ims[0].count, r: ims[0].material.color.r, b: ims[2].material.color.b }));
""")
        self.assertEqual(res["n"], 3)
        self.assertEqual(res["count"], 20)
        self.assertGreater(res["r"], 0.9)
        self.assertLess(res["b"], 0.2, "b=0 → vạch xanh dương gần tắt nhưng vẫn thấy")
        self.assertGreater(res["b"], 0.0)

    def test_food_block_heat_then_conduction(self):
        res = _node(r"""
import { food_block } from './engines/three/hero.js';
const ctx = mkCtx();
const f = food_block(ctx, {});
const face = f.g.children[1];
const pos = face.geometry.attributes.position, col = face.geometry.attributes.color;
let iC = 0, iE = 0, dC = 1e9, dE = 1e9;
for (let i = 0; i < pos.count; i++) {
  const d = Math.hypot(pos.getX(i), pos.getY(i)); if (d < dC) { dC = d; iC = i; }
  const e = Math.hypot(pos.getX(i) - 0.085, pos.getY(i)); if (e < dE) { dE = e; iE = i; }
}
const rd = (i) => [col.getX(i), col.getZ(i)];
const cold = rd(iC);
f.set.heat(1);
const shellHot = rd(iE), coreAfterHeat = rd(iC);
f.set.conduct(1);
const coreAfterConduct = rd(iC);
console.log(JSON.stringify({ cold, shellHot, coreAfterHeat, coreAfterConduct }));
""")
        self.assertGreater(res["cold"][1], res["cold"][0], "lõi ban đầu lạnh (xanh > đỏ)")
        self.assertGreater(res["shellHot"][0], res["shellHot"][1], "vỏ nóng (đỏ > xanh)")
        self.assertGreater(res["coreAfterHeat"][1], res["coreAfterHeat"][0], "vi sóng chưa tới lõi")
        self.assertGreater(res["coreAfterConduct"][0], res["coreAfterConduct"][1], "dẫn nhiệt làm nóng lõi")

    def test_hand_wrinkle_only_when_used(self):
        res = _node(r"""
import { hand } from './engines/three/cinema.js';
const plain = hand(mkCtx(), {});
const wr = hand(mkCtx(), { keys: [{ u: 0, wrinkle: 0 }, { u: 1, wrinkle: 1 }] });
const sl = hand(mkCtx(), { arm_len: 0.18 });
const tips = [];
wr.g.traverse((o) => {
  if (o.isMesh && o.geometry.type === 'CapsuleGeometry' && o.geometry.parameters.capSegments === 10) tips.push(o);
});
const p0 = Float32Array.from(tips[0].geometry.attributes.position.array);
wr.set.wrinkle(1);
let moved = 0; const p1 = tips[0].geometry.attributes.position.array;
for (let i = 0; i < p0.length; i++) moved = Math.max(moved, Math.abs(p1[i] - p0[i]));
const armLen = (h) => {
  let L = 0;
  h.g.traverse((o) => {
    if (o.isMesh && o.geometry.type === 'CylinderGeometry') L = Math.max(L, o.geometry.parameters.height);
  });
  return L;
};
console.log(JSON.stringify({ plainHasWrinkle: 'wrinkle' in plain.set, wrHasWrinkle: 'wrinkle' in wr.set, tips: tips.length,
  moved, armDefault: armLen(plain), armShort: armLen(sl), hasCurl: typeof plain.set.curl === 'function' }));
""")
        self.assertFalse(res["plainHasWrinkle"], "không dùng wrinkle → tay cũ giữ nguyên lưới/vật liệu")
        self.assertTrue(res["wrHasWrinkle"])
        self.assertEqual(res["tips"], 5)   # 4 đốt xa + đầu ngón cái
        self.assertGreater(res["moved"], 0.0002)
        self.assertAlmostEqual(res["armDefault"], 1.1, places=6)
        self.assertAlmostEqual(res["armShort"], 0.18, places=6)
        self.assertTrue(res["hasCurl"])

    def test_peritoneum_shells_and_front_cut(self):
        res = _node(r"""
import { makeBodyProp } from './engines/three/anatomy.js';
const anatomy = JSON.parse(fs.readFileSync('./config/anatomy.json', 'utf8'));
const mk = (vfa) => makeBodyProp(mkCtx({ fps: 30, frames: 90, anatomy, visual_fix_a: vfa }),
  { type: 'body', show: ['stomach', 'peritoneum'], focus: 'peritoneum', cut: 'front', pose: 'run' });
const rimX = (b) => {
  const xs = [];
  b.g.traverse((o) => {
    if (!o.isMesh || o.geometry.type !== 'TubeGeometry' || o.geometry.parameters.radius >= 0.005) return;
    o.geometry.computeBoundingBox(); const bb = o.geometry.boundingBox;
    xs.push([(bb.min.x + bb.max.x) / 2, (bb.min.z + bb.max.z) / 2]);
  });
  return xs;
};
const b = mk(true), old = mk(false);
const per = b.organs.peritoneum.refs;
const c0 = per.outer.material.color.clone();
b.tick(0); const r0 = per.outer.material.color.r - per.outer.material.color.b;
b.tick(85); const r1 = per.outer.material.color.r - per.outer.material.color.b;
const gOuter = per.outer.geometry;
console.log(JSON.stringify({ type: gOuter.type, open: gOuter.parameters.thetaStart > 0.1, shell: per.frictionShell === true,
  redder: r1 > r0 + 0.05, rimsNew: rimX(b), rimsOld: rimX(old) }));
""")
        self.assertEqual(res["type"], "SphereGeometry")
        self.assertTrue(res["open"], "vỏ màng hở trên/dưới — không nắp")
        self.assertTrue(res["shell"])
        self.assertTrue(res["redder"], "màng đỏ dần theo thời gian")
        # visual_fix_a: hai viền khe cắt nằm phía trước (+z), đối xứng qua x = 0; bản cũ nằm bên hông +x
        for _x, z in res["rimsNew"]:
            self.assertGreater(z, 0.0)
        self.assertAlmostEqual(res["rimsNew"][0][0], -res["rimsNew"][1][0], places=3)
        self.assertTrue(all(x > 0 for x, _ in res["rimsOld"]))


if __name__ == "__main__":
    unittest.main()
