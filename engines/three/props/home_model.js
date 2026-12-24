// Sa bàn trong nhà (D-041): người mỏi đùi bước xuống cầu thang, và người cầm sách thả rơi.
//   {type:'stair_walk', at, from (bậc xuất phát, đếm từ 0), tracks:{step (số bậc đã xuống), sore 0..1}}   Neo: 'man' | 'thigh' | 'hand'
//   {type:'book_drop', hands: true, …} dùng `bookHolder` ở đây (xem drop_model.js)
// Bước xuống kiểu "dồn chân": chân trước xuống bậc dưới, chân trụ phải gập để hạ cả người (đùi vừa bị kéo dài vừa gồng), rồi chân sau mới xuống theo.
import { armReach, clamp01, kit, limb, mix, reach, tracksOf } from './diorama.js';
import { mannequin } from './people.js';

const RISE = 0.18, RUN = 0.26, WIDTH = 1.04, SOLE = 0.05, L1 = 0.4, L2 = Math.hypot(0.39, 0.04), ANK = Math.atan2(0.04, 0.39), soft = (x) => { const t = clamp01(x); return t * t * (3 - 2 * t); };
const RAIL_H = 0.84, RAIL_Z = -0.4;

export function stairWalk(ctx, p) {
  const K = kit(ctx), { THREE } = K, T = tracksOf(p, { step: 0, sore: 1 }), n = p.steps ?? 8, k0 = p.from ?? 5, C = { tread: '#8a6446', riser: '#d9d0c0', side: '#cfc5b4', rail: '#6b4a30', brass: '#a8803c', runner: '#6b3f36', ...(p.colors || {}) };
  const tread = K.std(C.tread, { roughness: 0.5, envMapIntensity: 0.6 }), riser = K.std(C.riser), side = K.std(C.side), rail = K.std(C.rail, { roughness: 0.4, envMapIntensity: 0.7 }), brass = K.std(C.brass, { roughness: 0.35, metalness: 0.7 }), rug = K.std(C.runner, { roughness: 1 });
  for (let k = 0; k < n; k++) { const x = k * RUN, y = k * RISE; K.put(K.box(RUN + 0.03, 0.032, WIDTH, 0.006), tread, K.g, x + RUN / 2 - 0.015, y + RISE - 0.016, 0); K.put(K.box(0.02, RISE, WIDTH - 0.04, 0.003), riser, K.g, x + 0.012, y + RISE / 2 - 0.016, 0); K.put(K.box(RUN + 0.035, 0.008, 0.56, 0.002), rug, K.g, x + RUN / 2 - 0.017, y + RISE + 0.003, 0); K.put(K.box(0.009, RISE - 0.03, 0.56, 0.002), rug, K.g, x - 0.002, y + RISE / 2 - 0.02, 0); K.rod([x + 0.004, y + 0.012, -0.31], [x + 0.004, y + 0.012, 0.31], 0.006, brass); }
  { const s = new THREE.Shape(); s.moveTo(-0.02, 0); s.lineTo(n * RUN, 0); s.lineTo(n * RUN, n * RISE - 0.03); for (let k = n - 1; k >= 0; k--) { s.lineTo(k * RUN + 0.0, (k + 1) * RISE - 0.03); s.lineTo(k * RUN + 0.0, k * RISE - (k ? 0.03 : 0)); } const g = new THREE.ExtrudeGeometry(s, { depth: WIDTH - 0.06, bevelEnabled: false }); g.translate(0.01, 0, -(WIDTH - 0.06) / 2); K.put(g, side, K.g).userData.noFrame = true; }
  const railY = (x) => (x / RUN + 1) * RISE + RAIL_H, a = [-0.12, railY(-0.12), RAIL_Z - 0.03], b = [n * RUN, railY(n * RUN), RAIL_Z - 0.03]; K.rod(a, b, 0.024, rail).userData.noFrame = true; for (const x of [0.1, 0.8, 1.5]) { K.rod([x, railY(x) - 0.02, RAIL_Z - 0.03], [x, railY(x) - 0.07, RAIL_Z - 0.09], 0.008, brass); K.rod([x, railY(x) - 0.07, RAIL_Z - 0.09], [x, railY(x) - 0.07, RAIL_Z - 0.17], 0.008, brass); }
  const h = K.group(), man = mannequin(ctx, { parent: h, color: 'white', pose: 'stand' }), J = man.joints; h.rotation.y = -Math.PI / 2; h.position.z = -0.1; h.traverse((o) => { if (o.isMesh) o.castShadow = true; });
  // cơ đùi đang mỏi: lớp cơ màu nhấn ôm mặt trước đùi, sáng lên khi chân đó chịu tải
  const glow = [J.legL, J.legR].map((L) => { const m = new THREE.MeshStandardMaterial({ color: ctx.C('accent'), emissive: ctx.C('accent'), emissiveIntensity: 0.25, transparent: true, opacity: 0, roughness: 0.6 }); limb(ctx, 0.104, 0.082, 0.3, m, L.hip, 1.05, 0.3); return m; });
  const xOf = (k) => k * RUN + RUN * 0.62, yOf = (k) => (k + 1) * RISE;                                                   // cổ chân đứng giữa bậc
  /** Bàn chân đi từ bậc k xuống bậc k−1: nhấc nhẹ, đưa ra khỏi mép rồi mới hạ. */
  const foot = (k, q) => { const e = clamp01(q); return [mix(xOf(k), xOf(k - 1), soft(e / 0.72)), yOf(k) + 0.045 * Math.sin(Math.PI * Math.min(1, e * 1.5)) - RISE * soft((e - 0.4) / 0.6), 0.22 * Math.sin(Math.PI * e)]; };
  const state = (f) => {
    const s = Math.max(0, T.step(f)), i = Math.floor(s + 1e-6), u = s - i, k = k0 - i, lead = foot(k, u / 0.44), trail = foot(k, (u - 0.54) / 0.46), low = soft(u / 0.42);
    const x = mix(xOf(k), xOf(k - 1), soft((u - 0.08) / 0.76)), y = yOf(k) - RISE * low, up = 0.862 - 0.012 * Math.sin(Math.PI * u); return { u, x, y: y + up, lead, trail, load: soft(u / 0.4) * (1 - soft((u - 0.5) / 0.25)) };
  };
  const update = (f) => {
    const q = state(f), w = T.sore(f), lean = 0.13 + 0.07 * q.load; man.update(0); h.position.x = q.x + 0.02; h.position.y = 0; J.root.position.set(0, q.y, 0); J.torso.rotation.set(lean, -0.06, 0.05 * w); J.head.rotation.set(0.24, 0.05, -0.04);
    // chân trái (phía tường) xuống trước, chân phải (phía máy) ở lại chịu tải
    [[J.legL, q.lead], [J.legR, q.trail]].forEach(([L, t]) => { const r = reach(h.position.x - t[0], t[1] + SOLE - (q.y - 0.04), L1, L2, 1), knee = r.low + ANK; L.hip.rotation.set(r.up, 0, 0); L.knee.rotation.set(knee, 0, 0); L.foot.rotation.set(t[2] - (r.up + knee), 0, 0); });
    h.updateMatrixWorld(true); const px = h.position.x - 0.2, rw = new THREE.Vector3(px, railY(px) + 0.03, RAIL_Z - 0.03); armReach(THREE, J.armL, J.torso.worldToLocal(K.g.localToWorld(rw)), [-0.5, -0.5, -1]);
    const th = J.legR.hip.localToWorld(new THREE.Vector3(0.02, -0.2, 0.115)); armReach(THREE, J.armR, J.torso.worldToLocal(th), [0.8, -0.1, -1]);
    glow[0].opacity = w * 0.3; glow[1].opacity = w * (0.32 + 0.36 * q.load); glow[1].emissiveIntensity = 0.08 + 0.3 * q.load;
  };
  update(0);
  return { g: K.g, noBlob: true, tick: update, anchorAt: (k, f) => { const q = state(f); return { at: k === 'thigh' ? [q.x - 0.1, q.y - 0.18, 0] : k === 'hand' ? [q.x - 0.2, railY(q.x - 0.2), RAIL_Z] : [q.x, q.y + 0.05, -0.1], forward: [-1, 0, 0] }; } };
}

/** Người đứng cầm hai mép quyển sách, tới giờ mở hai tay ra. Trả về {set(mở 0..1)}; sách ở z = 0 của nhóm cha, cao `y`. */
export function bookHolder(ctx, K, { y, half, back = 0.42 }) {
  const { THREE } = K, h = K.group(), man = mannequin(ctx, { parent: h, color: 'white', pose: 'stand' }), J = man.joints; h.position.z = -back; h.traverse((o) => { if (o.isMesh) o.castShadow = true; });
  return { set: (open, look) => { man.update(0); J.torso.rotation.x = 0.1; J.head.rotation.x = 0.28 + 0.3 * look; h.updateMatrixWorld(true); [[J.armL, -1], [J.armR, 1]].forEach(([A, s]) => armReach(THREE, A, J.torso.worldToLocal(K.g.localToWorld(new THREE.Vector3(s * (half + 0.035 + 0.1 * open), y + 0.02 + 0.02 * open, -0.02))), [s * 0.9, -0.7, -0.4])); } };
}
