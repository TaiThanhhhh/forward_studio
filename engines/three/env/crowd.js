// Đám đông của phông cảnh (D-041): mỗi người một bộ xương giống hệt người mẫu chính (people.js), vẽ bằng lưới instanced nên
// vài chục người vẫn nhẹ. Đi/chạy dùng `gait` của motion_laws (chân trụ đứng yên trên đất), gập gối dùng khớp hai đoạn `reach`,
// nhảy theo trọng lực. Không ai trượt chân, không ai lặp động tác y hệt nhau (nhịp và biên độ theo số hạt của từng người).
import { ARMS_AT, applyClip, phaseAt } from '../props/mocap.js';
import { JOG, WALK, applyGait, gait, reach } from '../props/motion_laws.js';
import { TAU, clamp01, mix, soft } from './kit.js';

const L1 = 0.4, L2 = Math.hypot(0.39, 0.04), ANK = Math.atan2(0.04, 0.39), G = 9.81;

/** Đường đi khép kín qua các điểm [x, z]; at(m) = {x, z, a (hướng nhìn)} sau m mét. */
export function loopPath(THREE, pts, tension = 0.5) {
  const c = new THREE.CatmullRomCurve3(pts.map((q) => new THREE.Vector3(q[0], 0, q[1])), true, 'catmullrom', tension); c.arcLengthDivisions = 400; const L = c.getLength(), v = new THREE.Vector3(), d = new THREE.Vector3();
  return { L, at: (m) => { const u = ((m / L) % 1 + 1) % 1; c.getPointAt(u, v); c.getTangentAt(u, d); return { x: v.x, z: v.z, a: Math.atan2(d.x, d.z) }; } };
}

/** Khung xương dùng chung (không vẽ): đặt tư thế lên đây rồi chép ma trận sang từng người. */
function skeleton(THREE, neck = 0.5) {
  const N = (par, x = 0, y = 0, z = 0) => { const o = new THREE.Object3D(); o.position.set(x, y, z); if (par) par.add(o); return o; }, g = N(null), root = N(g, 0, 0.88, 0), torso = N(root, 0, 0.06, 0), head = N(torso, 0, neck, 0);
  const arm = (side) => { const sh = N(torso, side * 0.185, 0.375, 0), el = N(sh, 0, -0.26, 0); return { sh, el, side }; }, leg = (side) => { const hip = N(root, side * 0.085, -0.04, 0), knee = N(hip, 0, -0.4, 0), foot = N(knee, 0, -0.39, 0.04); return { hip, knee, foot, side }; };
  return { g, root, torso, head, armL: arm(-1), armR: arm(1), legL: leg(-1), legR: leg(1) };
}
const zero = (J) => { J.root.position.set(0, 0.872, 0); for (const o of [J.root, J.torso, J.head, J.armL.sh, J.armL.el, J.armR.sh, J.armR.el, J.legL.hip, J.legL.knee, J.legL.foot, J.legR.hip, J.legR.knee, J.legR.foot]) o.rotation.set(0, 0, 0); };
/** Bàn chân đứng yên tại (±dx, z) dù hông di chuyển: giải khớp gối. */
const plant = (J, { z = [0.04, 0.04], w = 0.085 } = {}) => [J.legL, J.legR].forEach((L, i) => {
  const hx = L.side * 0.085 + J.root.position.x, fx = L.side * w, roll = Math.atan2(fx - hx, J.root.position.y - 0.04 - 0.05), dy = -(J.root.position.y - 0.04 - 0.05) / Math.cos(roll), pitch = J.root.rotation.x, dz0 = z[i] - J.root.position.z, dz = dz0 * Math.cos(pitch) - dy * 0 + 0, u = reach(dz, dy, L1, L2, 1), k = u.low + ANK;
  L.hip.rotation.set(u.up - pitch, 0, roll); L.knee.rotation.set(k, 0, 0); L.foot.rotation.set(-(u.up + k), 0, 0);
});
const ARMS = {                                   // [vai x, vai y (+ = xoay vào trong), vai z (+ = dang ra), khuỷu]
  down: [0.04, 0, 0.09, -0.16], cross: [-0.52, 0.95, 0.06, -1.62], hips: [0.42, 1.15, 0.62, -1.42], phone: [-0.62, 0.42, 0.06, -1.62], photo: [-1.12, 0.52, 0.1, -1.12], chin: [-0.72, 0.5, 0.02, -2.05],
  point: [-1.4, 0.1, 0.1, -0.12], clip: [-0.4, 0.75, 0.05, -1.4], behind: [0.52, -0.5, 0.04, -0.62], up: [-2.75, 0, 0.3, -0.35], pocket: [0.12, 0.2, 0.2, -0.52], rail: [-0.62, 0.1, 0.12, -0.5], cup: [-0.3, 0.55, 0.05, -1.72], front: [-0.72, 0.12, 0.1, -0.32], bar: [-1.32, 0, 0.55, -2.1], umbrella: [-0.3, 0.12, 0.05, -1.72],
};
const arm = (A, name, k = 1) => { const a = ARMS[name] || ARMS.down, d = ARMS.down, m = (i) => mix(d[i], a[i], k); A.sh.rotation.set(m(0), -A.side * m(1), A.side * m(2)); A.el.rotation.set(m(3), 0, 0); };

/** Động tác: nhận khung xương J, giây t, người q ({seed, arms, act…}); hàm thuần theo t. */
const ACTS = {
  stand(J, t, q) {
    const s = q.seed, sway = 0.022 * Math.sin(t * (0.55 + 0.25 * q.r(1)) + s), br = Math.sin(t * 1.5 + s) * 0.004; J.root.position.set(sway, 0.868 + br * 0.4, 0.004 * Math.sin(t * 0.7 + s * 2)); J.torso.rotation.set(0.02 + br, (q.turn || 0) * 0.35 + 0.05 * Math.sin(t * 0.4 + s), -sway * 0.8);
    const look = (q.turn || 0) * 0.6 + (q.glance ?? 0.22) * Math.sin(t * (0.5 + 0.3 * q.r(2)) + s * 3); J.head.rotation.set((q.nod ?? 0.03) + 0.05 * Math.sin(t * 0.8 + s), look, 0.03 * Math.sin(t * 0.33 + s));
    const a = q.arms || 'down', [l, r] = Array.isArray(a) ? a : [a, a]; arm(J.armL, l); arm(J.armR, r); J.armR.sh.rotation.x += 0.03 * Math.sin(t * 0.9 + s); plant(J, { w: 0.1 + 0.03 * q.r(4), z: [0.05 + 0.05 * q.r(5), 0.03] });
  },
  talk(J, t, q) { ACTS.stand(J, t, { ...q, glance: 0.12 }); const k = 0.5 + 0.5 * Math.sin(t * 1.9 + q.seed), h = 0.5 + 0.5 * Math.sin(t * 1.15 + q.seed * 2); arm(J.armR, 'clip', 0.35 + 0.6 * k); J.armR.sh.rotation.x -= 0.25 * h; arm(J.armL, 'clip', 0.25 + 0.4 * h); J.head.rotation.x += 0.06 * Math.sin(t * 2.6 + q.seed); },
  clap(J, t, q) { ACTS.stand(J, t, q); const w = Math.abs(Math.sin(t * (6.2 + q.r(6)) + q.seed)); for (const A of [J.armL, J.armR]) { A.sh.rotation.set(-0.78, -A.side * mix(0.62, 0.28, w), A.side * 0.12); A.el.rotation.x = -1.2; } },
  cheer(J, t, q) {                                // nhảy: khuỵu gối → bay theo trọng lực → tiếp đất
    const T = 1.25 + 0.5 * q.r(1), p = ((t + q.seed) / T) % 1, air = 0.3 + 0.08 * q.r(2), v = G * air / 2, s = (p * T - 0.32), h = s > 0 && s < air ? v * s - G * s * s / 2 : 0, dip = p * T < 0.32 ? Math.sin(Math.PI * p * T / 0.32) * 0.09 : s > air && s < air + 0.26 ? Math.sin(Math.PI * (s - air) / 0.26) * 0.07 : 0;
    J.root.position.set(0, 0.868 - dip + h, 0); J.torso.rotation.x = dip * 1.2; const save = J.root.position.y; J.root.position.y -= h; plant(J, { w: 0.12 }); J.root.position.y = save; if (h > 0) for (const L of [J.legL, J.legR]) L.foot.rotation.x += Math.min(0.5, h * 6);
    for (const A of [J.armL, J.armR]) { arm(A, 'up'); A.sh.rotation.z = A.side * (0.32 + 0.12 * Math.sin(t * 7 + q.seed + A.side)); }
  },
  wave(J, t, q) { ACTS.stand(J, t, q); J.armR.sh.rotation.set(-0.3, 0, 2.35); J.armR.el.rotation.set(-0.35, 0, 0.42 * Math.sin(t * 6.4 + q.seed)); },
  sit(J, t, q) { const s = q.seed; J.root.position.set(0, (q.seat ?? 0.45) + 0.09, 0); J.torso.rotation.set((q.lean ?? 0.04) + 0.02 * Math.sin(t * 0.8 + s), 0.06 * Math.sin(t * 0.4 + s), 0); J.head.rotation.set(0.05 + 0.05 * Math.sin(t * 0.9 + s), (q.turn || 0) + 0.25 * Math.sin(t * 0.5 + s * 2), 0); plant(J, { z: [0.46, 0.42], w: 0.1 }); const a = q.arms || 'front', [l, r] = Array.isArray(a) ? a : [a, a]; arm(J.armL, l); arm(J.armR, r); if (q.sip) { const k = soft((Math.sin(t * 0.9 + s) - 0.35) / 0.4); arm(J.armR, 'cup', 1); J.armR.sh.rotation.x = mix(-0.3, -0.95, k); J.armR.el.rotation.x = mix(-1.35, -2.1, k); } },
  walk(J, t, q) { applyGait(J, gait(q.dist, q.g || WALK, { go: 1 })); if (q.arms) { const [l, r] = Array.isArray(q.arms) ? q.arms : [q.arms, q.arms]; if (l) arm(J.armL, l); if (r) arm(J.armR, r); } J.head.rotation.y += (q.glance ?? 0.18) * Math.sin(t * 0.6 + q.seed); },
  jog(J, t, q) { applyGait(J, gait(q.dist, q.g || JOG, {})); },
  skate(J, t, q) {                                // trượt băng: chân trụ lướt cùng người, chân kia đẩy ra sau-ngoài rồi thu về
    const u = q.dist / (q.stroke || 4.4), k = u - Math.floor(u), s = k < 0.5 ? 1 : -1, w = (k % 0.5) * 2, push = w < 0.55 ? Math.sin(Math.PI * w / 0.55) : 0; J.root.position.set(0.05 * s * Math.sin(Math.PI * w), 0.79, 0); J.torso.rotation.set(0.42, 0.14 * s * Math.sin(Math.PI * w), 0); J.head.rotation.x = -0.34; plant(J, { w: 0.1, z: [0.04, 0.04] });
    const L = s > 0 ? J.legL : J.legR; L.hip.rotation.x += 0.62 * push; L.hip.rotation.z += L.side * 0.42 * push; L.knee.rotation.x *= 1 - 0.55 * push; L.foot.rotation.x = 0.35 * push; const a = Math.cos(TAU * u); J.armL.sh.rotation.set(0.7 * a, 0, -0.22); J.armR.sh.rotation.set(-0.7 * a, 0, 0.22); for (const A of [J.armL, J.armR]) A.el.rotation.x = -0.55;
  },
  squat(J, t, q) { const d = 0.5 - 0.5 * Math.cos(TAU * ((t + q.seed) / (q.T || 3.4))); J.root.position.set(0, 0.868 - 0.4 * d, -0.22 * d); J.torso.rotation.x = 0.06 + 0.62 * d; J.head.rotation.x = -0.4 * d; plant(J, { w: 0.17, z: [0.04, 0.04] }); for (const A of [J.armL, J.armR]) arm(A, 'bar'); },
  deadlift(J, t, q) { const d = 0.5 - 0.5 * Math.cos(TAU * ((t + q.seed) / (q.T || 3.8))); J.root.position.set(0, 0.868 - 0.24 * d, -0.24 * d); J.torso.rotation.x = 0.03 + 1.0 * d; J.head.rotation.x = -0.45 * d; plant(J, { w: 0.13 }); for (const A of [J.armL, J.armR]) { A.sh.rotation.set(-J.torso.rotation.x + 0.02 - 0.1 * (1 - d), 0, A.side * 0.12); A.el.rotation.x = -0.05; } },
  curl(J, t, q) { ACTS.stand(J, t, { ...q, glance: 0.05 }); for (const A of [J.armL, J.armR]) { const d = 0.5 - 0.5 * Math.cos(TAU * ((t + q.seed) / (q.T || 2.8) + (q.alt && A.side > 0 ? 0.5 : 0))); A.sh.rotation.set(0.06 - 0.16 * d, 0, A.side * 0.12); A.el.rotation.set(-0.15 - 2.0 * d, 0, 0); } },
  press(J, t, q) { ACTS.stand(J, t, { ...q, glance: 0.04 }); const d = 0.5 - 0.5 * Math.cos(TAU * ((t + q.seed) / (q.T || 3))); for (const A of [J.armL, J.armR]) { A.sh.rotation.set(mix(-1.05, -2.95, d), 0, A.side * mix(0.5, 0.14, d)); A.el.rotation.set(mix(-2.0, -0.12, d), 0, 0); } },
  bench(J, t, q) {                                // nằm ghế đẩy ngực: lưng trên ghế, hai bàn chân trên sàn
    const d = 0.5 - 0.5 * Math.cos(TAU * ((t + q.seed) / (q.T || 3.2))); J.root.position.set(0, 0.56, 0); J.root.rotation.x = -Math.PI / 2; for (const L of [J.legL, J.legR]) { L.hip.rotation.set(0.12, 0, L.side * 0.24); L.knee.rotation.x = 1.45; L.foot.rotation.x = 0; }
    for (const A of [J.armL, J.armR]) { A.sh.rotation.set(-Math.PI / 2 + 0.55 * (1 - d), 0, A.side * mix(0.95, 0.3, d)); A.el.rotation.set(mix(-1.35, -0.06, d), 0, 0); }
  },
  bike(J, t, q) {                                 // đạp xe tại chỗ: bàn chân nằm trên bàn đạp quay đều
    const c = q.crank || { y: 0.32, z: 0.12, r: 0.16 }, a = t * (q.rpm || 82) / 60 * TAU + q.seed; J.root.position.set(0, q.seat ?? 0.98, -0.2); J.torso.rotation.x = 0.52; J.head.rotation.x = -0.36; [J.legL, J.legR].forEach((L, i) => { const p = a + i * Math.PI, fy = c.y + c.r * Math.cos(p) + 0.06, fz = c.z + c.r * Math.sin(p), u = reach(fz - J.root.position.z, fy - (J.root.position.y - 0.04), L1, L2, 1), k = u.low + ANK; L.hip.rotation.set(u.up, 0, 0); L.knee.rotation.x = k; L.foot.rotation.x = -(u.up + k) + 0.12 * Math.sin(p); }); for (const A of [J.armL, J.armR]) { A.sh.rotation.set(-1.32, 0, A.side * 0.06); A.el.rotation.x = -0.32; }
  },
  freefall(J, t, q) { const w = 0.05 * Math.sin(t * 2.1 + q.seed); J.root.rotation.set(Math.PI / 2 + w * 0.5, 0, w); J.torso.rotation.x = -0.24; J.head.rotation.x = -0.6; for (const A of [J.armL, J.armR]) { A.sh.rotation.set(-0.35 + w, 0, A.side * 1.6); A.el.rotation.x = -1.2; } for (const L of [J.legL, J.legR]) { L.hip.rotation.set(0.22, 0, L.side * 0.38); L.knee.rotation.x = 0.95 + w; L.foot.rotation.x = 0.9; } },
  hang(J, t, q) { const w = 0.06 * Math.sin(t * 1.3 + q.seed); J.root.rotation.x = w; for (const A of [J.armL, J.armR]) { A.sh.rotation.set(-2.85, 0, A.side * 0.32); A.el.rotation.x = -0.25; } for (const L of [J.legL, J.legR]) { L.hip.rotation.x = -0.22 + w * L.side * 0.5; L.knee.rotation.x = 0.3; } },
};

/** Thân trên quay thật (bật bằng `env.mocap`), chân vẫn theo công thức nên chân trụ không trượt. Tay đang cầm đồ, khoanh lại hay
 *  chống hông giữ như cũ. Chạy, nhảy không lấy bản quay: bộ này là kiểu game, hai chân lơ lửng quá lâu. */
const real = (M) => {
  const at = (c, t, q) => phaseAt(c, t * (0.92 + 0.16 * q.r(3))) + q.r(8), look = (J, t, q, k) => { J.head.rotation.y += (q.turn || 0) * 0.6 + k * Math.sin(t * (0.5 + 0.3 * q.r(2)) + q.seed * 3); };
  return {
    walk(J, t, q) { ACTS.walk(J, t, { ...q, glance: 0 }); if (!q.arms) applyClip(J, M.walk_arms, q.dist / (q.g || WALK).S - 0.5); look(J, t, q, 0.16); },      // vòng gốc bắt đầu lúc chân phải chạm gót, vòng của kênh lúc chân trái
    talk(J, t, q) { ACTS.stand(J, t, q); applyClip(J, M.talk, at(M.talk, t, q)); look(J, t, q, 0.08); },
    sit(J, t, q) { ACTS.sit(J, t, q); if ((q.arms || 'front') !== 'front' || q.hold || q.lean) return; const c = q.r(9) < 0.5 ? M.sit_talk : M.sit; applyClip(J, c, at(c, t, q), ARMS_AT); },
  };
};

const HOLD = (E) => ({                             // đồ cầm trên tay phải (gốc = khuỷu); hai tay = 'bar'
  umbrella: () => { const u = [0, -0.435, 0.9], at = (k) => [0, -0.31 + u[1] * k, 0.02 + u[2] * k], dome = new E.THREE.SphereGeometry(0.62, 16, 6, 0, TAU, 0, Math.PI * 0.38), P = at(0.36); return E.merge([[E.beam(at(-0.08), at(0.98), 0.009, 8), '#2b2e34'], [E.at(dome, P[0], P[1], P[2], 2.02), '#ffffff'], [E.at(E.cyl(0.012, 0.004, 0.1, 8), ...at(1.0), 2.02), '#2b2e34']]); },
  phone: () => E.merge([[E.at(E.box(0.012, 0.15, 0.075), 0, -0.36, 0.045), '#14161a'], [E.at(E.box(0.002, 0.135, 0.066), -0.008, -0.36, 0.045), '#c8d4ff']]),
  clip: () => E.merge([[E.at(E.box(0.012, 0.3, 0.22), 0.03, -0.32, 0.1), '#8a6a45'], [E.at(E.box(0.004, 0.27, 0.19), 0.02, -0.32, 0.1), '#e8e4d8']]),
  cup: () => E.merge([[E.at(E.cyl(0.034, 0.042, 0.11, 16), 0, -0.3, 0.06, Math.PI / 2), '#e9e4d6'], [E.at(E.cyl(0.04, 0.043, 0.04, 16), 0, -0.3, 0.05, Math.PI / 2), '#8a5a34']]),
  bag: () => E.merge([[E.at(E.box(0.09, 0.26, 0.3), 0.01, -0.52, 0.02), '#8a5c3c'], [E.at(E.tube([[0, -0.4, -0.08], [0, -0.32, 0], [0, -0.4, 0.1]], 0.008, 12, 6), 0, 0, 0), '#5f3f29']]),
  bell: () => E.merge([[E.at(E.box(0.022, 0.12, 0.022), 0, -0.33, 0.03), '#4d3a2c'], [E.at(E.cyl(0.055, 0.035, 0.1, 4), 0, -0.44, 0.03, 0, 0.78), '#b98a3a']]),
  dumbbell: () => E.merge([[E.at(E.cyl(0.014, 0.014, 0.2, 10), 0, -0.3, 0.02, 0, 0, Math.PI / 2), '#9aa0a8'], ...[-1, 1].map((s) => [E.at(E.cyl(0.055, 0.055, 0.075, 14), s * 0.11, -0.3, 0.02, 0, 0, Math.PI / 2), '#1c1e23'])]),
  flag: () => E.merge([[E.at(E.cyl(0.008, 0.008, 0.7, 6), 0, -0.6, 0.02), '#d9d4c6'], [E.at(E.box(0.008, 0.24, 0.34), 0, -0.82, 0.2), '#d98f2e']]),
});

/** people = [{at:[x,z], y, face, s, act, path, lap, v, arms, hold, shirt, pants, hair, style:'short'|'long'|'cap'|'bun', skirt, coat, pack, skin}] ; o.dur = số giây của cả cú máy (vòng đi khép kín đúng một số nguyên vòng để video lặp không giật). */
export function crowd(E, people, { dur = 30, ground = null, shadow = {}, par = E.root } = {}) {
  const { THREE, lathe, ball, at, merge, C, cfg } = E, clips = cfg.mocap && E.ctx.job.mocap, DO = clips ? { ...ACTS, ...real(clips) } : ACTS, soul = E.ctx.soul, J = skeleton(THREE, soul ? 0.468 : 0.5), _ = soul && J.head.scale.setScalar(1.1), n = people.length, W = cfg.wardrobe || {}, limb = (r0, r1, L, m = 1.05) => lathe([[0.002, -L - r1], [r1 * 0.8, -L - r1 * 0.55], [r1, -L], [(r0 * 0.6 + r1 * 0.4) * m, -L * 0.45], [r0, 0], [r0 * 0.75, r0 * 0.62], [0.002, r0]], 14);
  const pick = (list, i, k) => list[Math.floor(E.hsh(i, k) * list.length) % list.length], w = '#ffffff', hairCap = (s = 1) => at(new THREE.SphereGeometry(0.1, 22, 12, 0, TAU, 0, Math.PI * 0.56), 0, 0.19, -0.012, -0.34, 0, 0, [0.99 * s, 1.16 * s, 1.18 * s]);
  const P = {
    pelvis: [lathe([[0.01, -0.12], [0.085, -0.104], [0.137, -0.05], [0.136, 0.015], [0.12, 0.055], [0.01, 0.09]], 22, 1.16, 0.8), 'root', 'pants'],
    torso: [merge([[lathe([[0.02, -0.03], [0.142, -0.025], [0.138, 0.06], [0.134, 0.16], [0.147, 0.27], [0.154, 0.34], [0.127, 0.415], [0.075, 0.455], [0.02, 0.47]], 24, 1.16, 0.79), w], [at(ball(0.07, 14), -0.14, 0.378, 0, 0, 0, 0, [1.1, 0.8, 0.9]), w], [at(ball(0.07, 14), 0.14, 0.378, 0, 0, 0, 0, [1.1, 0.8, 0.9]), w]]), 'torso', 'shirt'],
    head: [merge([[at(lathe([[0.002, 0.036], [0.044, 0.046], [0.068, 0.085], [0.086, 0.145], [0.091, 0.195], [0.078, 0.25], [0.045, 0.283], [0.002, 0.294]], 26), 0, 0, 0, 0, 0, 0, [1, 1, 1.14]), w], [at(ball(0.013, 10), 0, 0.15, 0.1, 0.3, 0, 0, [0.9, 1.9, 1.1]), w], [at(lathe([[0.055, -0.05], [0.047, 0.0], [0.045, 0.07]], 16), 0, 0, 0), w], ...(soul ? [-1, 1].flatMap((s) => [[at(ball(0.0125, 10), s * 0.034, 0.168, 0.089, 0, 0, 0, [1, 0.78, 0.6]), '#2a201c'], [at(ball(0.012, 8), s * 0.035, 0.193, 0.09, 0, 0, s * -0.12, [1.5, 0.3, 0.5]), '#4a3a30'], [at(ball(0.02, 10), s * 0.0885, 0.155, -0.004, 0, 0, 0, [0.45, 1.3, 0.8]), w]]).concat([[at(ball(0.011, 8), 0, 0.093, 0.0835, 0, 0, 0, [1.9, 0.26, 0.5]), '#8a5a50']]) : [])]), 'head', 'skin'],
    hairS: [hairCap(1.03), 'head', 'hair'], hairL: [merge([[hairCap(1.05), w], [at(ball(0.1, 16), 0, 0.105, -0.052, 0.1, 0, 0, [0.98, 1.55, 0.62]), w]]), 'head', 'hair'], hairB: [merge([[hairCap(1.03), w], [at(ball(0.045, 12), 0, 0.27, -0.09), w]]), 'head', 'hair'],
    cap: [merge([[at(new THREE.SphereGeometry(0.104, 20, 10, 0, TAU, 0, Math.PI * 0.46), 0, 0.2, 0, -0.08, 0, 0, [1, 1.05, 1.16]), w], [at(E.cyl(0.075, 0.075, 0.01, 20), 0, 0.212, 0.115, 0.12, 0, 0, [1, 1, 0.9]), w]]), 'head', 'hat'],
    upper: [limb(0.058, 0.046, 0.25), 'arm', 'sleeve'], fore: [merge([[limb(0.041, 0.028, 0.22), w]]), 'fore', 'cuff'], hand: [at(ball(0.036, 12), 0, -0.29, 0.004, 0, 0, 0, [0.62, 1.55, 1]), 'fore', 'skin'],
    thigh: [limb(0.09, 0.062, 0.38), 'thigh', 'pants'], shin: [limb(0.06, 0.044, 0.35, 1.12), 'shin', 'leg'], shoe: [merge([[at(ball(0.05, 14), 0, -0.024, 0.035, 0, 0, 0, [0.92, 0.72, 2.4]), w], [at(E.box(0.082, 0.016, 0.245), 0, -0.045, 0.032), '#cfcac0']]), 'foot', 'shoe'],
    skirt: [lathe([[0.245, -0.47], [0.24, -0.45], [0.18, -0.2], [0.137, 0], [0.12, 0.06]], 24, 1.06, 0.92), 'root', 'skirt'], coat: [lathe([[0.2, -0.36], [0.195, -0.34], [0.165, -0.1], [0.148, 0.05], [0.14, 0.12]], 24, 1.12, 0.86), 'root', 'coat'],
    pack: [merge([[at(E.box(0.27, 0.36, 0.13), 0, 0.21, -0.18), w], [at(E.box(0.19, 0.14, 0.035), 0, 0.14, -0.255), '#b9b4a8']]), 'torso', 'pack'],
  };
  const PAIR = { arm: ['armL', 'armR', 'sh'], fore: ['armL', 'armR', 'el'], thigh: ['legL', 'legR', 'hip'], shin: ['legL', 'legR', 'knee'], foot: ['legL', 'legR', 'foot'] };
  const cols = people.map((q, i) => { const shirt = q.shirt || pick(W.shirt, i, 11), pants = q.pants || pick(W.pants, i, 12), skin = q.skin || (soul ? pick(soul.crowd_skin, i, 19) : W.skin), style = q.style || pick(['short', 'short', 'long', 'bun', 'cap'], i, 14); q.style = style; q.bare = q.bare ?? false;
    return { shirt, pants, skin, hair: q.hair || pick(W.hair, i, 13), hat: q.hat || pick(W.hat, i, 15), sleeve: shirt, cuff: q.tee ? skin : shirt, leg: q.shorts ? skin : pants, shoe: q.shoe || pick(W.shoe, i, 16), skirt: q.skirtColor || pick(W.pants, i, 17), coat: shirt, pack: pick(W.hat, i, 18) }; });
  const show = { hairS: (q) => q.style === 'short', hairL: (q) => q.style === 'long', hairB: (q) => q.style === 'bun', cap: (q) => q.style === 'cap', skirt: (q) => q.skirt, coat: (q) => q.coat, pack: (q) => q.pack };
  const meshes = Object.entries(P).map(([k, [geo, node, role]]) => {
    const who = people.map((q, i) => i).filter((i) => !show[k] || show[k](people[i])); if (!who.length) return null; const pair = PAIR[node], im = E.mark(new THREE.InstancedMesh(geo, new THREE.MeshStandardMaterial({ roughness: 0.88, metalness: 0, envMapIntensity: 0.4, vertexColors: Boolean(geo.attributes.color) }), who.length * (pair ? 2 : 1)), { shadow: false }); im.frustumCulled = false; par.add(im);
    who.forEach((i, j) => { const c = C(cols[i][role]); if (pair) { im.setColorAt(j * 2, c); im.setColorAt(j * 2 + 1, c); } else im.setColorAt(j, c); }); im.instanceColor.needsUpdate = true;
    return { im, who, get: pair ? [J[pair[0]][pair[2]], J[pair[1]][pair[2]]] : [J[node]], slot: new Map(who.map((i, j) => [i, j])) };
  }).filter(Boolean);
  const HG = HOLD(E), holds = {}; people.forEach((q, i) => { if (q.hold && HG[q.hold]) (holds[q.hold] = holds[q.hold] || []).push(i); });
  for (const [k, who] of Object.entries(holds)) { const two = k === 'dumbbell', im = E.mark(new THREE.InstancedMesh(HG[k](), new THREE.MeshStandardMaterial({ roughness: 0.6, vertexColors: true, envMapIntensity: 0.5 }), who.length * (two ? 2 : 1)), {}); im.frustumCulled = false; par.add(im); meshes.push({ im, who, get: two ? [J.armL.el, J.armR.el] : [J.armR.el], slot: new Map(who.map((i, j) => [i, j])) }); }
  // vật mang theo người (tạ đòn…): bám khớp `node`, hoặc 'hands' = giữa hai bàn tay, giữ hướng theo người
  const slot = (k) => new THREE.Vector3(0, -0.31, 0.02).applyMatrix4(J[k].el.matrixWorld), carried = people.map((q, i) => { if (!q.carry) return null; const me = E.mark(new THREE.Mesh(q.carry.geo, new THREE.MeshStandardMaterial({ roughness: 0.45, metalness: 0.35, vertexColors: true, envMapIntensity: 0.7 })), {}); me.matrixAutoUpdate = false; me.frustumCulled = false; par.add(me); return { i, me, c: q.carry, off: new THREE.Matrix4().compose(new THREE.Vector3(...(q.carry.at || [0, 0, 0])), new THREE.Quaternion().setFromEuler(new THREE.Euler(...(q.carry.rot || [0, 0, 0]))), new THREE.Vector3(1, 1, 1)) }; });
  const carry = (i, p) => { const q = carried[i]; if (!q) return; if (q.c.node === 'hands') { const a = slot('armL').add(slot('armR')).multiplyScalar(0.5); q.me.matrix.makeRotationY(p.a).setPosition(a).scale(new THREE.Vector3(p.s, p.s, p.s)); } else q.me.matrix.copy(J[q.c.node].matrixWorld); q.me.matrix.multiply(q.off); q.me.matrixWorldNeedsUpdate = true; };
  const sh = E.blobs(people.map((q) => ({ x: 0, z: 0, r: 0.34 * (q.s || 1), l: shadow.l || 1, a: 0 })), shadow.opacity ?? 0.5), paths = people.map((q) => {                                              // số vòng nguyên trong cả video → hết video là về đúng chỗ
    if (!q.path) return null; const v0 = q.v || (q.act === 'jog' ? 2.5 : 1.25), laps = Math.max(1, Math.round(v0 * (q.s || 1) * dur / q.path.L)), v = laps * q.path.L / dur, lim = q.act === 'jog' ? 4.2 : 1.9; return { v: Math.min(v, lim * (q.s || 1)) * (q.back ? -1 : 1) }; });
  const rnd = people.map((q, i) => ({ seed: q.seed ?? E.hsh(i, 21) * 20, r: (k) => E.hsh(i, 30 + k) })), M = new THREE.Matrix4(), shadowOff = shadow.off || [0, 0];
  const poseOf = (i, t) => {
    const q = people[i], s = q.s || 1; zero(J); let x, z, a = q.face || 0, dist = 0, y = q.y || 0;
    if (paths[i]) { dist = paths[i].v * t; const p = q.path.at((q.lap || 0) * q.path.L + dist); x = p.x; z = p.z; a = p.a + (paths[i].v < 0 ? Math.PI : 0); const d = q.lane || 0; x += Math.cos(p.a) * d; z -= Math.sin(p.a) * d; dist = Math.abs(dist); } else { [x, z] = q.at; if (q.belt) dist = q.belt * t; }
    if (ground && q.y === undefined) y = ground(x, z);
    J.g.position.set(x, y, z); J.g.rotation.set(0, a, 0); J.g.scale.setScalar(s); (DO[q.act || 'stand'] || DO.stand)(J, t, { ...q, ...rnd[i], dist: dist / s + rnd[i].seed }); if (q.after) q.after(J, t); J.g.updateMatrixWorld(true); return { x, y, z, s, a };
  };
  const tick = (t) => {
    for (let i = 0; i < n; i++) {
      const p = poseOf(i, t); carry(i, p); for (const m of meshes) { const j = m.slot.get(i); if (j === undefined) continue; m.get.forEach((o, k) => m.im.setMatrixAt(j * m.get.length + k, o.matrixWorld)); }
      const q = people[i], lift = q.noShadow ? 0 : 1; sh.set(i, [p.x + shadowOff[0] * p.s, p.y + 0.012 + (q.act === 'sit' ? 0 : 0), p.z + shadowOff[1] * p.s], [0, shadow.a || 0, 0], [0.34 * p.s * lift + 1e-4, 1, 0.34 * p.s * (shadow.l || 1) * lift + 1e-4]);
    }
    for (const m of meshes) m.im.instanceMatrix.needsUpdate = true; sh.done();
  };
  return { tick, J, poseOf, M };
}

/** Khán đài đông người: thân + đầu, mỗi người nhấp nhô theo nhịp riêng; `wave` = làn sóng nhảy (vẫn theo trọng lực). */
export function stands(E, seats, { shirts, skin = null, excite = 0.35 } = {}) {
  const { THREE, lathe, at, merge, ball, C } = E, w = '#ffffff', body = merge([[lathe([[0.02, 0], [0.17, 0.02], [0.19, 0.2], [0.2, 0.42], [0.12, 0.54], [0.05, 0.58]], 10, 1.1, 0.75), w]]), head = merge([[at(ball(0.1, 10), 0, 0.72, 0, 0, 0, 0, [0.95, 1.2, 1.05]), w]]), hair = at(new THREE.SphereGeometry(0.106, 10, 6, 0, TAU, 0, Math.PI * 0.55), 0, 0.745, -0.012, -0.3, 0, 0, [1, 1.15, 1.1]), armG = merge([[at(E.cyl(0.035, 0.03, 0.52, 6), 0, 0.26, 0), w]]);
  const list = seats.map((q) => ({ at: [q.x, q.y, q.z], rot: [0, q.a, 0] })), A = E.many(body, list.map((q, i) => ({ ...q, tint: C(shirts[Math.floor(E.hsh(i, 2) * shirts.length)]) }))), B = E.many(head, list.map((q, i) => ({ ...q, tint: C(skin || (E.ctx.soul ? E.ctx.soul.crowd_skin[Math.floor(E.hsh(i, 9) * E.ctx.soul.crowd_skin.length)] : '#e6e1d6')) }))), H = E.many(hair, list.map((q, i) => ({ ...q, tint: C(['#2b2724', '#4a3626', '#6b4a2c', '#23262d', '#8a7a64'][Math.floor(E.hsh(i, 4) * 5)]) })), { mat: new THREE.MeshStandardMaterial({ roughness: 0.85 }) });
  const up = seats.map((_, i) => i).filter((i) => E.hsh(i, 6) < excite), R = E.many(armG, up.flatMap((i) => [list[i], list[i]]).map((q, k) => ({ ...q, tint: C(shirts[Math.floor(E.hsh(up[k >> 1], 2) * shirts.length)]) })));
  const hop = (i, t) => { if (E.hsh(i, 6) >= excite) return 0.006 * Math.sin(t * 1.6 + i); const T = 1.1 + 0.9 * E.hsh(i, 7), p = ((t / T + E.hsh(i, 8)) % 1) * T, air = 0.26; return p < air ? G * air / 2 * p - G * p * p / 2 : 0; };
  return (t) => { for (let i = 0; i < seats.length; i++) { const q = seats[i], y = q.y + hop(i, t), r = [0, q.a + 0.18 * Math.sin(t * 0.6 + i), 0]; A.set(i, [q.x, y, q.z], [0, q.a, 0]); B.set(i, [q.x, y, q.z], r); H.set(i, [q.x, y, q.z], r); } up.forEach((i, k) => { const q = seats[i], y = q.y + hop(i, t); for (const s of [-1, 1]) R.set(k * 2 + (s > 0 ? 1 : 0), [q.x + Math.cos(q.a) * 0.19 * s, y + 0.44, q.z - Math.sin(q.a) * 0.19 * s], [0.12 * Math.sin(t * 7 + i), q.a, -s * (0.28 + 0.14 * Math.sin(t * 6 + i))]); }); for (const m of [A, B, H, R]) m.done(); };
}
export { ACTS, ARMS };
