// Sa bàn "kéo co" (tuần 05/01/2027): hai đội trên một sợi dây. Dây căng thì hai đầu bị kéo bằng nhau; đội thua là đội TRƯỢT CHÂN.
//   {type:'tug_line', a:[tỉ lệ người…], b:[…], ice:true (thảm cao su dưới đội b), tracks:{shift (m, + = về phía đội a, trái −x), slip 0 = đội a bước, 1 = đội a trượt, strain 0..1}}
//   Neo: 'flag'|'teamA'|'teamB'|'footA'|'footB'|'handA'|'handB'
// Đội thắng lùi bằng bước chân có chân trụ đứng yên; đội thua bị lôi đi, bàn chân trượt đúng bằng quãng dây dịch.
import { SOLE, actor, clamp01, handTo, legTo, linker, stepFeet } from './actor_kit.js';
import { hsh, kit, tracksOf } from './diorama.js';

export function tugLine(ctx, p) {
  const K = kit(ctx), { THREE } = K, T = tracksOf(p, { shift: 0, slip: 1, strain: 1 }), fps = ctx.fps || 30, link = linker(THREE), rope = K.std('#c2a271', { roughness: 0.95, bumpMap: K.grain(3, 256, 8), bumpScale: 1 }), acc = K.std('#f2a33a', { roughness: 0.6 }), GAP = p.gap ?? 1.15, STEP = p.step ?? 0.92;
  if (p.ice) { const m = K.put(K.box(1.35, 0.022, 4.6, 0.008), K.std('#33373f', { roughness: 0.95, bumpMap: K.grain(20, 256, 3), bumpScale: 1.4 }), K.g, GAP + STEP * 2.2, 0.011, 0); m.rotation.y = Math.PI / 2; }
  const team = (list, side) => list.map((s, i) => { const h = K.group(K.g), a = actor(ctx, h, { shirt: side < 0 ? '#a85f2b' : '#3f6fa6' }), band = K.put(new THREE.TorusGeometry(0.062, 0.016, 10, 32), side < 0 ? K.std('#c27a22') : K.std('#52618c'), a.J.armR.sh, 0, -0.12, 0); band.rotation.x = Math.PI / 2; const vest = side < 0 ? '#c27a22' : '#52618c', sash = K.put(new THREE.CylinderGeometry(0.152, 0.15, 0.07, 40), K.std(vest), a.J.torso, 0, 0.05, 0); sash.scale.set(1.12, 1, 0.82); h.scale.setScalar(s); h.rotation.y = side < 0 ? Math.PI / 2 : -Math.PI / 2; return { ...a, h, s, side, i, x: side * (GAP + i * STEP), z: 0.2 * s * ((i % 2 ? 1 : -1) * side) }; });
  const A = team(p.a || [1, 1.04, 1.02], -1), B = team(p.b || [1, 1, 1.03], 1), all = [...A, ...B], unit = new THREE.CylinderGeometry(0.021, 0.021, 1, 16), segs = Array.from({ length: all.length + 1 }, () => K.put(unit, rope)), flag = K.group(), rib = K.put(new THREE.CylinderGeometry(0.03, 0.03, 0.05, 20), acc, flag); rib.rotation.z = Math.PI / 2; for (const s of [-1, 1]) K.put(K.box(0.05, 0.2, 0.008, 0.003), acc, flag, 0.02 * s, -0.12, 0.006 * s).rotation.z = 0.12 * s;
  const line = (x) => { const a = 0.9 * (A[0].s), b = 0.9 * (B[0].s), u = clamp01((x + GAP) / (2 * GAP)); return a + (b - a) * u; }, v = (x) => new THREE.Vector3(x, line(x), 0);
  const update = (f) => {
    const d = T.shift(f), t = f / fps, slip = clamp01(T.slip(f)), w = T.strain(f);
    for (const q of all) {
      const { J, man, h, s, side, i } = q, own = side < 0 ? d : -d, r = 0.5 + 0.5 * Math.sin(t * (2.1 + 0.4 * hsh(i, side + 3)) + i * 1.3 + (side > 0 ? 1.7 : 0)), sh = 0.008 * w * Math.sin(t * 34 + i * 2), slide = side < 0 ? slip : 1 - slip;    // own > 0 = đội này đang lùi (thắng)
      man.update(0); h.position.set(q.x - d, p.ice && side > 0 ? 0.022 : 0, q.z); const low = 0.61 - 0.05 * r * w, back = -0.42 - 0.05 * r * w; J.root.position.set(0, low, back); J.root.rotation.x = 0; J.torso.rotation.set(-0.3 - 0.12 * r * w + sh, 0.0, 0); J.head.rotation.set(0.12, 0, 0);
      const feet = stepFeet(own / s, 0.3, 0.13, 0.045), stand = [0.27, -0.03]; [J.legL, J.legR].forEach((L, k) => { const go = 1 - slide, z = stand[k] * slide + (-(feet[k].z - 0.13) + 0.13) * go, y = SOLE * slide + feet[k].y * go; legTo(J, L, y, z, { a: slide > 0.5 ? -0.12 * w : 0, roll: L.side * 0.12 }); });
      const hx = q.x - d + -side * 0.32 * s; for (const [a, dx] of [[J.armL, 0.1], [J.armR, -0.02]]) { const x = hx - side * dx * s; handTo(ctx, J, a, [x, line(x + d) + 0.0, 0.0], K.g, [a.side * 0.9, -0.6, 0]); } q.hand = hx;
    }
    const xs = [-(GAP + A.length * STEP), ...A.map((q) => q.hand + d).reverse(), ...B.map((q) => q.hand + d), GAP + B.length * STEP].map((x) => x - d); for (let i = 0; i < segs.length; i++) link(segs[i], v(xs[i]).setX(xs[i]), v(xs[i + 1]).setX(xs[i + 1])); flag.position.set(-d, line(0), 0); flag.rotation.x = 0.1 * Math.sin(t * 2.3);
  };
  update(0);
  return { g: K.g, noBlob: true, tick: update, anchorAt: (k, f) => { const d = T.shift(f ?? 0), at = { flag: [-d, line(0), 0], teamA: [-GAP - STEP - d, 0.9 * A[0].s, 0], teamB: [GAP + STEP - d, 0.9 * B[0].s, 0], footA: [-GAP - d + 0.1, 0.06, 0.1], footB: [GAP - d - 0.1, 0.06, 0.1], handA: [-GAP * 0.55 - d, line(-GAP * 0.55), 0], handB: [GAP * 0.55 - d, line(GAP * 0.55), 0] }[k] || [0, 0.9, 0]; return { at, forward: [0, 0, 1] }; } };
}
