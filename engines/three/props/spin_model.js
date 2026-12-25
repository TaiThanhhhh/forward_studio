// Sa bàn "xoay nhanh nhờ khép tay" và "vung tay khi đi" (tuần 05/01/2027).
//   {type:'ice_spin', seat:false|true (ghế xoay + hai quyển sách), tracks:{arm 1 = dang hết → 0 = khép, turn (hệ số tốc độ phim), ring 0..1}}   Neo: 'man'|'head'|'hand'|'skate'
//   {type:'arm_walk', belt:true (máy chạy bộ), tracks:{x (m đã đi), hold 0 = vung → 1 = giữ yên tay, ring / arms 0..1 (vành hông / vành vai)}}   Neo: 'man'|'hand'|'feet'|'hips'
// Người xoay không ai đẩy thêm: động lượng góc L giữ nguyên, nên tốc độ = L / I(tay). Góc xoay là tích phân của tốc độ đó, không đặt tay.
import { actor, clamp01, handTo, legTo, mix, soft } from './actor_kit.js';
import { TAU, integral, kit, tracksOf } from './diorama.js';
import { ARMS_AT, applyClip, swingArms } from './mocap.js';
import { WALK, applyGait, gait } from './motion_laws.js';

/** Mô men quán tính (kg·m²) theo độ dang tay: hai tay 3,6 kg mỗi bên ở bán kính bàn tay, thân 1,1 (ngồi ghế 1,9, sách 1,2 kg). */
export const inertia = (r, seat) => (seat ? 1.9 : 1.1) + 2 * (seat ? 2.6 : 1.45) * r * r;
const handR = (arm) => mix(0.12, 0.74, arm);

export function iceSpin(ctx, p) {
  const K = kit(ctx), { THREE } = K, seat = !!p.seat, T = tracksOf(p, { arm: 1, turn: 1, ring: 0 }), fps = ctx.fps || 30, w0 = p.rev ?? 0.62, UP = seat ? 0 : 0.085, h = K.group(K.g, 0, UP, 0), { man, J } = actor(ctx, h);
  const steel = K.std('#b9bec7', { roughness: 0.2, metalness: 0.9, envMapIntensity: 1.4 }), dark = K.std('#23262d', { roughness: 0.5 }), boot = K.std('#e4dfd1', { roughness: 0.5 }), acc = K.std('#f2a33a', { roughness: 0.5 }), wine = K.std('#7a3f52', { roughness: 0.8 });
  if (seat) {
    const cush = K.std('#4c5f72', { bumpMap: K.grain(4, 256, 5), bumpScale: 0.6 }), sp = K.group(h); K.put(K.box(0.5, 0.08, 0.48, 0.035), cush, sp, 0, 0.45, -0.02); const bk = K.put(K.box(0.44, 0.46, 0.06, 0.03), cush, sp, 0, 0.82, -0.29); bk.rotation.x = -0.1; K.tube([[0, 0.42, -0.1], [0, 0.45, -0.3], [0, 0.62, -0.345], [0, 0.78, -0.33]], 0.018, dark, sp);
    K.put(new THREE.CylinderGeometry(0.026, 0.026, 0.24, 24), steel, K.g, 0, 0.29, -0.02); K.put(new THREE.CylinderGeometry(0.045, 0.045, 0.12, 24), dark, K.g, 0, 0.14, -0.02); for (let i = 0; i < 5; i++) { const a = i / 5 * TAU + 0.3, x = Math.cos(a) * 0.3, z = Math.sin(a) * 0.3 - 0.02; K.rod([0, 0.11, -0.02], [x, 0.075, z], 0.02, dark, K.g, 0.014); const c = K.put(new THREE.CylinderGeometry(0.03, 0.03, 0.03, 20), dark, K.g, x, 0.03, z); c.rotation.set(0, a, Math.PI / 2); }
    for (const A of [J.armL, J.armR]) { const b = K.group(A.el, 0, -0.335, 0.03); K.put(K.box(0.05, 0.16, 0.23, 0.006), A.side > 0 ? acc : wine, b); K.put(K.box(0.042, 0.15, 0.224, 0.003), K.std('#efe9da'), b, 0, 0.002, 0.006); }
  } else for (const L of [J.legL, J.legR]) {                                                                                        // giày trượt: thân giày, đế, lưỡi thép
    K.put(new THREE.CylinderGeometry(0.056, 0.052, 0.13, 28), boot, L.foot, 0, 0.045, -0.02); const s = K.put(new THREE.SphereGeometry(0.056, 28, 20), boot, L.foot, 0, -0.022, 0.035); s.scale.set(0.86, 0.72, 2.3); K.put(K.box(0.078, 0.018, 0.25, 0.006), dark, L.foot, 0, -0.056, 0.03); for (const z of [-0.055, 0.1]) K.put(K.box(0.012, 0.05, 0.03, 0.004), steel, L.foot, 0, -0.085, z); K.put(K.box(0.005, 0.028, 0.29, 0.0024), steel, L.foot, 0, -0.121, 0.03);
  }
  const ring = K.put(new THREE.TorusGeometry(1, 0.011, 12, 128), new THREE.MeshBasicMaterial({ color: ctx.C('accent'), transparent: true, opacity: 0, fog: false }), K.g, 0, 1, 0, false); ring.rotation.x = Math.PI / 2; ring.userData.noFrame = true;
  const disc = K.put(new THREE.CircleGeometry(1, 96), new THREE.MeshBasicMaterial({ color: ctx.C('accent'), transparent: true, opacity: 0, fog: false, side: THREE.DoubleSide, depthWrite: false }), K.g, 0, 1, 0, false); disc.rotation.x = Math.PI / 2; disc.userData.noFrame = true;
  const I = (f) => inertia(handR(clamp01(T.arm(f))), seat), ang = integral((f) => TAU * w0 * T.turn(f) * inertia(handR(1), seat) / I(f), fps), hand = new THREE.Vector3();
  const pose = (f) => {
    const k = clamp01(T.arm(f)), e = soft(k); man.update(0); h.rotation.y = 0;
    if (seat) { J.root.position.set(0, 0.565, -0.06); J.torso.rotation.x = -0.02; legTo(J, J.legL, 0.24, 0.36, { a: 0.2, roll: -0.05 }); legTo(J, J.legR, 0.22, 0.38, { a: 0.2, roll: 0.05 }); } else {
      J.root.position.set(0, 0.868, 0); legTo(J, J.legL, 0.05, 0.0, { roll: 0.09 }); J.root.position.x = 0.075 * (1 - 0.0); const R = J.legR; R.hip.rotation.set(mix(-0.5, -0.12, e), 0, mix(-0.24, 0.62, e)); R.knee.rotation.set(mix(0.72, 0.3, e), 0, 0); R.foot.rotation.set(0.55, 0, 0);
    }
    J.head.rotation.x = -0.04; const y = seat ? 1.0 : 1.27 + 0.03 * e, r = handR(k); for (const A of [J.armL, J.armR]) handTo(ctx, J, A, [A.side * mix(seat ? 0.1 : -0.06, r, soft(k * 1.6)), mix(seat ? y : 1.2, y + 0.04, e), mix(0.2, 0.03, e) + 0.22 * Math.sin(Math.PI * e)], h, [A.side * 0.7, -1, 0]);
    man.slots.hand_r.getWorldPosition(hand); h.worldToLocal(hand);
  };
  const update = (f) => { pose(f); const R = Math.hypot(hand.x, hand.z), o = clamp01(T.ring(f)), y = hand.y + UP; h.rotation.y = ang(f); for (const m of [ring, disc]) { m.position.y = y; m.visible = o > 0.01; } ring.scale.set(R, R, 1); disc.scale.set(R, R, 1); ring.material.opacity = 0.95 * o; disc.material.opacity = 0.13 * o; };
  update(0);
  return { g: K.g, noBlob: true, tick: update, anchorAt: (k, f) => { if (k === 'hand') { pose(f ?? 0); const R = Math.hypot(hand.x, hand.z); return { at: [R, hand.y + UP, 0], forward: [0, 0, 1] }; } return { at: k === 'head' ? [0, seat ? 1.32 : 1.72, 0] : k === 'skate' ? [0, 0.1, 0] : [0, seat ? 0.8 : 1.0, 0], forward: [0, 0, 1] }; } };
}

/** Máy chạy bộ (mặt băng cao 0,17 m): trả về hàm đặt vạch băng theo quãng đã chạy. */
export function treadmill(K, par = K.g) {
  const { THREE } = K, dark = K.std('#24262c', { roughness: 0.5 }), steel = K.std('#9aa0a8', { roughness: 0.3, metalness: 0.75, envMapIntensity: 1 });
  K.put(K.box(0.86, 0.13, 2.1, 0.03), dark, par, 0, 0.075, 0); K.put(K.box(0.56, 0.02, 1.98, 0.004), K.std('#121317', { roughness: 0.75 }), par, 0, 0.155, 0); for (const s of [-1, 1]) { K.put(K.box(0.09, 0.03, 1.9, 0.01), K.std('#5a616e', { roughness: 0.4, metalness: 0.4 }), par, s * 0.355, 0.15, 0); K.rod([s * 0.38, 0.12, 0.84], [s * 0.38, 1.12, 1.0], 0.025, steel, par); K.rod([s * 0.38, 1.0, 0.98], [s * 0.38, 0.94, 0.56], 0.02, dark, par); } K.rod([-0.38, 1.12, 1.0], [0.38, 1.12, 1.0], 0.022, steel, par);
  const c = K.put(K.box(0.46, 0.2, 0.04, 0.02), dark, par, 0, 1.2, 1.02); c.rotation.x = 0.5; const bars = K.swarm(new THREE.BoxGeometry(0.54, 0.003, 0.035), K.std('#4a4f5a'), 8, par);
  return (x) => { for (let i = 0; i < 8; i++) { const z = ((((i * 0.25 - x) % 2) + 2) % 2) - 1; bars.set(i, [0, 0.167, z * 0.97]); } bars.done(); };
}

export function armWalk(ctx, p) {
  const K = kit(ctx), { THREE } = K, T = tracksOf(p, { x: 0, hold: 0, ring: 0, arms: 0 }), belt = !!p.belt, UP = belt ? 0.17 : 0, h = K.group(K.g, 0, UP, 0), { man, J } = actor(ctx, h);
  let bars = null;
  if (belt) {
    bars = treadmill(K);
  }
  // hai vành khuyên cho thấy hông xoay một đằng, vai và tay xoay ngược lại
  const arc = (r, col) => { const m = new THREE.MeshBasicMaterial({ color: ctx.C(col), transparent: true, opacity: 0, fog: false }), g = K.group(h), t = K.put(new THREE.TorusGeometry(r, 0.0125, 12, 96, Math.PI * 1.25), m, g, 0, 0, 0, false); t.rotation.set(Math.PI / 2, 0, -Math.PI * 0.125); for (const [e, s] of [[-Math.PI * 0.125, -1], [Math.PI * 1.125, 1]]) { const c = K.put(new THREE.ConeGeometry(0.036, 0.085, 20), m, g, Math.cos(e) * r, 0, Math.sin(e) * r, false); c.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), new THREE.Vector3(-Math.sin(e) * s, 0, Math.cos(e) * s)); } g.traverse((o) => { o.userData.noFrame = true; }); return { g, m }; }, hip = arc(0.33, 'accent'), sho = arc(0.4, 'mean_a'), clips = (ctx.job || {}).mocap, was = new THREE.Quaternion(), still = new THREE.Quaternion(), eu = new THREE.Euler(), base = p.ph ?? 0, wide = p.swing ?? 0;
  const update = (f) => {
    const x = T.x(f), d = x + base, H = clamp01(T.hold(f)), q = gait(d, WALK, {}); man.update(0); applyGait(J, q); swingArms(J, clips, d, WALK.S, 1); [[J.armL, J.legL], [J.armR, J.legR]].forEach(([A, L]) => { A.sh.rotation.x -= wide * (L.hip.rotation.x + 0.12); A.el.rotation.x -= wide * 0.35 * Math.max(0, L.hip.rotation.x + 0.12); });  // swing: tay vung thêm, luôn ngược chân cùng bên
    for (const A of [J.armL, J.armR]) for (const [o, e] of [[A.sh, [0.03, 0, A.side * 0.045]], [A.el, [-0.05, 0, 0]]]) { was.copy(o.quaternion); still.setFromEuler(eu.set(...e)); o.quaternion.copy(was).slerp(still, soft(H)); }
    J.root.rotation.y = -q.sw * mix(0.045, 0.13, H); J.torso.rotation.y = mix(J.torso.rotation.y, 0.02 * q.sw, H); J.head.rotation.y = -J.root.rotation.y - J.torso.rotation.y;
    if (belt) bars(x); else h.position.set(x, UP, 0); h.rotation.y = belt ? 0 : Math.PI / 2;
    const o = clamp01(T.ring(f)); hip.g.position.y = J.root.position.y + 0.02; sho.g.position.y = J.root.position.y + 0.36; hip.g.rotation.y = -q.sw * mix(0.42, 0.75, H); sho.g.rotation.y = q.sw * mix(0.5, 0.06, H); hip.m.opacity = o; sho.m.opacity = clamp01(T.arms(f)) * mix(1, 0.22, H); hip.g.visible = o > 0.01; sho.g.visible = sho.m.opacity > 0.01;
  };
  update(0);
  return { g: K.g, noBlob: true, tick: update, anchorAt: (k, f) => { const x = belt ? 0 : T.x(f ?? 0), y = { man: 0.95, hand: 0.78, feet: 0.08, hips: 0.9, head: 1.6 }[k] ?? 0.95; return { at: [x, y + UP, 0], forward: belt ? [0, 0, 1] : [1, 0, 0] }; } };
}
export { ARMS_AT, applyClip };
