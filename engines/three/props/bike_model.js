// Sa bàn "xe đạp tự đứng" (tuần 05/01/2027). Nghiêng và bẻ lái giải từ phương trình tuyến tính của xe đạp chuẩn (Meijaard, Papadopoulos,
// Ruina, Schwab 2007, Proc. R. Soc. A 463:1955): M q″ + v C1 q′ + (g K0 + v² K2) q = 0, q = [nghiêng, lái]. Trong khoảng 4,3–6,0 m/s xe tự
// đứng lại sau cú đẩy; chậm hơn thì nó đổ. Không đặt tay góc nào.
//   {type:'ghost_bike', v (m/s), kick (rad/s, cú đẩy lúc t = 0) hoặc kicks [[giây, rad/s]…], belt:true (máy chạy), rider:true, trail:true, tracks:{t (giây vật lý: chạy chậm = quay chậm)}}  Neo: 'bike'|'front'|'bars'|'ground'
//   {type:'skate_bike', v, kick, tracks:{t}}   xe thử "hai khối nặng": bánh phụ quay ngược để khử hiệu ứng con quay            Neo: 'bike'|'front'
import { actor, clamp01, hatHair, soft } from './actor_kit.js';
import { TAU, kit, reach, tracksOf } from './diorama.js';
import { bicycle } from './sky_model.js';

const M = [80.81722, 2.31941332208709, 0.29784188199686], K0 = [-80.95, -2.59951685249872, -0.80329488458618], K2 = [76.59734589573222, 2.65431523794604], C1 = [33.86641391492494, -0.85035641456978, 1.6854039739756], G = 9.81, BASE = 1.02, TRAIL = 0.08, CL = Math.cos(Math.PI / 10), DT = 1 / 240, DOWN = 1.22;
/** Giải tới T giây: [{a: nghiêng, d: lái, y: hướng, x: lệch ngang, z: quãng đi}] mỗi 1/240 giây. Đổ hẳn (nghiêng 70°) thì nằm yên. */
export function rideOut({ v = 5, kick = 0.6, kicks = [[0, kick]], T = 16 } = {}) {
  const det = M[0] * M[2] - M[1] * M[1], acc = ([a, d, da, dd]) => { const r = -(v * C1[0] * dd + G * (K0[0] * a + K0[1] * d) + v * v * K2[0] * d), s = -(v * (C1[1] * da + C1[2] * dd) + G * (K0[1] * a + K0[2] * d) + v * v * K2[1] * d); return [da, dd, (M[2] * r - M[1] * s) / det, (M[0] * s - M[1] * r) / det]; }, add = (q, k, h) => q.map((e, i) => e + k[i] * h);
  let q = [0, 0, 0, 0], y = 0, x = 0, z = 0, down = false; const out = [];
  for (let n = 0; n <= T / DT; n++) {
    for (const [tk, w] of kicks) if (Math.round(tk / DT) === n && !down) q[2] += w;
    out.push({ a: q[0], d: q[1], y, x, z }); if (down) continue;
    const k1 = acc(q), k2 = acc(add(q, k1, DT / 2)), k3 = acc(add(q, k2, DT / 2)), k4 = acc(add(q, k3, DT)); q = q.map((e, i) => e + DT / 6 * (k1[i] + 2 * k2[i] + 2 * k3[i] + k4[i])); q[1] = Math.max(-0.9, Math.min(0.9, q[1])); if (Math.abs(q[0]) > DOWN) { q[0] = Math.sign(q[0]) * DOWN; down = true; }
    y += DT * (v * q[1] + TRAIL * q[3]) * CL / BASE; x += DT * v * Math.sin(y); z += DT * v * Math.cos(y);
  }
  return out;
}
const player = (p) => { const S = rideOut({ v: p.v ?? 5, kick: p.kick ?? 0.6, ...(p.kicks ? { kicks: p.kicks } : {}), T: p.span ?? 16 }); return (t) => { if (t < 0) return { a: 0, d: 0, y: 0, x: 0, z: (p.v ?? 5) * t }; const i = Math.min(S.length - 2, Math.floor(t / DT)), u = clamp01(t / DT - i), A = S[i], B = S[i + 1]; return Object.fromEntries(Object.keys(A).map((k) => [k, A[k] + (B[k] - A[k]) * u])); }; };

export function ghostBike(ctx, p) {
  const K = kit(ctx), { THREE } = K, T = tracksOf(p, { t: 0 }), at = player(p), v = p.v ?? 5, UP = p.belt ? 0.16 : 0.02, yaw = K.group(), lean = K.group(yaw), bk = bicycle(K, lean), dark = K.std('#24262c', { roughness: 0.5 }); let bars = null, who = null;
  if (p.belt) { K.put(K.box(1.7, 0.13, 3.3, 0.03), dark, K.g, 0, 0.07, 0); K.put(K.box(1.4, 0.02, 3.16, 0.004), K.std('#121317', { roughness: 0.8 }), K.g, 0, 0.148, 0); for (const s of [-1, 1]) { K.put(K.box(0.1, 0.035, 3.1, 0.01), K.std('#5a616e', { roughness: 0.4, metalness: 0.4 }), K.g, s * 0.77, 0.146, 0); for (const z of [-1.3, 1.3]) K.rod([s * 0.8, 0.12, z], [s * 0.8, 1.0, z], 0.022, K.std('#9aa0a8', { roughness: 0.3, metalness: 0.75 })); K.rod([s * 0.8, 1.0, -1.3], [s * 0.8, 1.0, 1.3], 0.02, K.std('#f2a33a', { roughness: 0.5 })); } bars = K.swarm(new THREE.BoxGeometry(1.38, 0.003, 0.05), K.std('#434955'), 12); }
  if (p.rider) {
    const h = K.group(lean); who = actor(ctx, h); if (ctx.soul) hatHair(who.J); const { J } = who, shell = K.std('#98683a', { roughness: 0.38, envMapIntensity: 0.8 }), hm = K.put(new THREE.SphereGeometry(0.116, 48, 32, 0, TAU, 0, Math.PI * 0.52), shell, J.head, 0, 0.196, -0.012); hm.scale.set(0.93, 1.02, 1.2); hm.rotation.x = -0.12;
    who.pose = (ang, d) => { const hp = [0.985, -0.225], tau = 0.95; who.man.update(0); J.root.position.set(0, ...hp); J.torso.rotation.set(tau, 0, 0); J.head.rotation.set(-0.72, 0, 0); for (const [L, s] of [[J.legL, 1], [J.legR, -1]]) { const [py, pz] = bk.pedal(ang, s), q = reach(pz - 0.045 - hp[1], py + 0.085 - (hp[0] - 0.04), 0.4, 0.39, 1); L.hip.rotation.set(q.up, 0, 0); L.knee.rotation.set(q.low, 0, 0); L.foot.rotation.set(-(q.up + q.low) + 0.12, 0, 0); } const sy = 0.375 * Math.cos(tau) + hp[0] + 0.06, sz = 0.375 * Math.sin(tau) + hp[1]; for (const A of [J.armL, J.armR]) { const q = reach(0.5 + A.side * 0.19 * d - sz, 0.925 - sy, 0.26, 0.31, -1); A.sh.rotation.set(q.up - tau, 0, A.side * 0.05); A.el.rotation.set(q.low, 0, 0); } };
  }
  // vệt bánh trước trên đất: nhìn thấy bánh lái về phía xe đang nghiêng
  const N = 120, dots = p.trail ? K.swarm(new THREE.CylinderGeometry(0.02, 0.02, 0.004, 14), new THREE.MeshBasicMaterial({ color: ctx.C('accent'), fog: false }), N) : null;
  const wheelAt = (s) => { const a = s.y + s.d * CL; return [-(s.x + Math.sin(s.y) * 0.58), s.z + Math.cos(s.y) * 0.58, a]; };
  // hai bánh luôn chạm mặt đường dù xe nghiêng và bẻ lái: nâng và chúi xe đúng phần bánh bị lún
  const spot = new THREE.Vector3(), axle = new THREE.Vector3(), sunk = (w) => { w.getWorldPosition(spot); K.g.worldToLocal(spot); axle.set(1, 0, 0).transformDirection(w.matrixWorld); return R0 * Math.sqrt(Math.max(0, 1 - axle.y * axle.y)) - (spot.y - UP); };
  const settle = () => { lean.position.y = 0; lean.rotation.x = 0; K.g.updateMatrixWorld(true); const [a, b] = ends.map((i) => sunk(bk.wheels[i])), k = (a - b) / (span[0] - span[1]); lean.position.y = a - k * span[0]; lean.rotation.x = -k; };
  K.g.updateMatrixWorld(true); const span = bk.wheels.map((w) => { w.getWorldPosition(spot); return K.g.worldToLocal(spot).z; }), R0 = K.g.worldToLocal(bk.wheels[0].getWorldPosition(spot)).y - UP, ends = [0, 1];
  const update = (f) => {
    const t = T.t(f), s = at(t), dist = v * t, z = p.belt ? 0 : s.z; yaw.position.set(-s.x, UP, z); yaw.rotation.y = -s.y; lean.rotation.z = s.a; bk.steer(-s.d * (1 - 0.8 * soft((Math.abs(s.a) - 0.55) / 0.6))); bk.wheels.forEach((w) => { w.rotation.x = dist / 0.335; }); settle(); bk.crank.rotation.x = p.rider ? dist * 1.0 : 0.6; if (who) who.pose(dist * 1.0, s.d);
    if (bars) { for (let i = 0; i < 12; i++) bars.set(i, [0, 0.16, ((((i * 0.263 - dist) % 3.156) + 3.156) % 3.156) - 1.578]); bars.done(); }
    if (dots) { for (let i = 0; i < N; i++) { const q = at(t - i * 0.025), [x, zz] = wheelAt(q); dots.set(i, [x, UP + 0.022, p.belt ? zz - q.z - i * 0.025 * v : zz], [0, 0, 0], (p.belt && zz - q.z - i * 0.025 * v < -1.5) ? 1e-5 : 1 - i / N * 0.6); } dots.done(); }
  };
  update(0);
  return { g: K.g, noBlob: true, tick: update, anchorAt: (k, f) => { const s = at(T.t(f ?? 0)), H = p.rider ? 0.95 : 0.55, z = p.belt ? 0 : s.z; const [h, l] = { front: [0.35, 0.55], bars: [0.95, 0.45], ground: [0.02, 0.1] }[k] || [H, 0.08], x = -h * Math.sin(s.a), c = Math.cos(s.y), n = Math.sin(s.y);      // điểm trên xe: nghiêng rồi quay theo hướng đi
    return { at: [-s.x + x * c - l * n, UP + h * Math.cos(s.a), z + x * n + l * c], forward: [0, 0, 1] }; } };
}

export function skateBike(ctx, p) {
  const K = kit(ctx), { THREE } = K, T = tracksOf(p, { t: 0 }), at = player(p), v = p.v ?? 5, yaw = K.group(), lean = K.group(yaw), al = K.std('#aab0b9', { roughness: 0.28, metalness: 0.8, envMapIntensity: 1.1 }), dk = K.std('#23262d', { roughness: 0.5 }), acc = K.std('#f2a33a', { roughness: 0.45 }), blue = K.std('#52618c', { roughness: 0.5 }), R = 0.1, H = 0.02;
  K.put(K.box(1.5, 0.11, 2.6, 0.03), dk, K.g, 0, 0.055, 0); const top = K.swarm(new THREE.BoxGeometry(1.36, 0.003, 0.05), K.std('#434955'), 10); K.put(K.box(1.38, 0.02, 2.5, 0.004), K.std('#121317', { roughness: 0.8 }), K.g, 0, 0.113, 0);
  const wheel = (par, y, z, m) => { const w = K.group(par, 0, y, z), t = K.put(new THREE.CylinderGeometry(R, R, 0.022, 48), m, w); t.rotation.z = Math.PI / 2; for (let i = 0; i < 4; i++) { const a = i / 4 * TAU; K.put(new THREE.CylinderGeometry(0.018, 0.018, 0.026, 16), dk, w, 0, Math.cos(a) * 0.055, Math.sin(a) * 0.055).rotation.z = Math.PI / 2; } return w; }, front = K.group(lean, 0, 0, 0.46), wh = [[wheel(lean, R, -0.46, al), 1], [wheel(lean, 3 * R, -0.46, blue), -1], [wheel(front, R, 0, al), 1], [wheel(front, 3 * R, 0, blue), -1]];
  for (const s of [-1, 1]) { K.rod([s * 0.026, R, -0.46], [s * 0.026, 3 * R + 0.04, -0.46], 0.009, al, lean); K.rod([s * 0.026, R, 0], [s * 0.026, 3 * R + 0.06, -0.012], 0.009, al, front); } K.rod([0, 3 * R + 0.04, -0.46], [0, 0.5, 0.02], 0.017, al, lean); K.rod([0, 0.5, 0.02], [0, 0.4, 0.44], 0.017, al, lean); K.rod([0, 0.5, 0.02], [0, 0.82, 0.06], 0.012, al, lean); K.put(new THREE.SphereGeometry(0.07, 32, 24), acc, lean, 0, 0.84, 0.06); K.rod([0, 3 * R + 0.06, -0.012], [0, 0.42, 0.1], 0.012, al, front); K.put(new THREE.SphereGeometry(0.05, 28, 20), acc, front, 0, 0.42, 0.12);
  const update = (f) => { const t = T.t(f), s = at(t), d = v * t; yaw.position.set(-s.x, 0.122 + H * 0, 0); yaw.rotation.y = -s.y; lean.rotation.z = s.a; front.rotation.y = -s.d; wh.forEach(([w, k]) => { w.rotation.x = k * d / R * 0.25; }); for (let i = 0; i < 10; i++) top.set(i, [0, 0.124, ((((i * 0.25 - d) % 2.5) + 2.5) % 2.5) - 1.25]); top.done(); };
  update(0);
  return { g: K.g, noBlob: true, tick: update, anchorAt: (k, f) => { const x = -at(T.t(f ?? 0)).x; return { at: k === 'front' ? [x, 0.4, 0.46] : [x, 0.5, 0], forward: [0, 0, 1] }; } };
}
