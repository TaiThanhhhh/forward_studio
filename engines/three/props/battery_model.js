// Sa bàn "điện thoại tắt vì lạnh" (tuần 12/01/2027): người đi dưới tuyết cầm điện thoại, và viên pin mở nắp nối với điện thoại.
//   {type:'snow_phone', tracks:{x (m), go, on 0..1 (màn hình), pocket 0..1 (cất vào ngực áo), tap 0..1 (bấm màn hình)}}   Neo: 'man'|'head'|'phone'|'chest'
//   {type:'battery_cell', tracks:{cold 0..1, use 0..1 (điện thoại đòi điện), on 0..1 (màn hình)}}                          Neo: 'cell'|'ions'|'phone'|'left'|'right'
// Pin đang dùng: ion chạy trong chất lỏng từ cực than (trái) sang cực oxit (phải), electron đi vòng qua điện thoại. Lạnh thì chất lỏng đặc lại, ion bò chậm,
// dòng electron ngoài dây chậm theo đúng nhịp đó vì hai dòng luôn bằng nhau.
import { cv, hsh, texOf } from '../cinema/kit.js';
import { actor, blendFrom, clamp01, handTo, hatHair, mix, snap, soft } from './actor_kit.js';
import { TAU, dress, integral, kit, tracksOf } from './diorama.js';
import { WALK, applyGait, gait } from './motion_laws.js';

/** Màn hình điện thoại: vùng ảnh, ô ứng dụng, cột pin; không chữ đọc được. */
function screen(ctx, wide = false) {
  const W = wide ? 1024 : 512, H = wide ? 512 : 1024, [c, g] = cv(W, H), l = g.createLinearGradient(0, 0, W, H); l.addColorStop(0, '#2c5aa8'); l.addColorStop(0.55, '#7a6fc0'); l.addColorStop(1, '#e59a5a'); g.fillStyle = l; g.fillRect(0, 0, W, H);
  const cols = ['#ffd27a', '#8fd0a0', '#f2836a', '#9fc0ff', '#ffffff', '#c9a0e8'], n = wide ? 6 : 4, s = wide ? 104 : 88, gap = (W - n * s) / (n + 1); for (let r = 0; r < (wide ? 2 : 4); r++) for (let i = 0; i < n; i++) { const x = gap + i * (s + gap), y = (wide ? 170 : 330) + r * (s + gap * 0.9); g.fillStyle = cols[(i + r * 2) % 6]; g.beginPath(); g.roundRect(x, y, s, s, 24); g.fill(); g.fillStyle = 'rgba(30,40,70,0.55)'; g.beginPath(); if ((i + r) % 3 === 0) g.arc(x + s / 2, y + s / 2, s * 0.24, 0, TAU); else if ((i + r) % 3 === 1) g.roundRect(x + s * 0.26, y + s * 0.26, s * 0.48, s * 0.48, 8); else { g.moveTo(x + s * 0.32, y + s * 0.24); g.lineTo(x + s * 0.76, y + s * 0.5); g.lineTo(x + s * 0.32, y + s * 0.76); } g.fill(); }
  g.strokeStyle = '#ffffff'; g.lineWidth = 9; g.beginPath(); g.roundRect(W - 176, 46, 116, 56, 14); g.stroke(); g.fillStyle = '#ffffff'; g.fillRect(W - 56, 62, 12, 24); g.fillStyle = '#9be27c'; g.fillRect(W - 166, 56, 52, 36); return texOf(ctx, c);
}
function phone(ctx, K, par, w, h, d, wide) {
  const T3 = K.THREE, g = K.group(par), sh = new T3.Shape(), R = Math.min(w, h) * 0.13, a = w / 2 - R, b = h / 2 - R, bv = d * 0.18; sh.absarc(a, b, R, 0, Math.PI / 2); sh.absarc(-a, b, R, Math.PI / 2, Math.PI); sh.absarc(-a, -b, R, Math.PI, Math.PI * 1.5); sh.absarc(a, -b, R, Math.PI * 1.5, TAU); const body = new T3.ExtrudeGeometry(sh, { depth: d - 2 * bv, bevelEnabled: true, bevelSize: bv, bevelThickness: bv, bevelSegments: 3, curveSegments: 14 }); body.translate(0, 0, -(d - 2 * bv) / 2); const glow = new K.THREE.MeshBasicMaterial({ color: '#ffffff', map: screen(ctx, wide), fog: false }), off = K.std('#0a0c11', { roughness: 0.12, envMapIntensity: 1.6 }); K.put(body, K.std('#23272f', { roughness: 0.3, metalness: 0.6, envMapIntensity: 1.1 }), g); K.put(new T3.PlaneGeometry(w * 0.9, h * 0.9), off, g, 0, 0, d * 0.53, false); const lit = K.put(new T3.PlaneGeometry(w * 0.9, h * 0.9), glow, g, 0, 0, d * 0.56, false); glow.transparent = true;
  return { g, set: (k) => { glow.opacity = clamp01(k); lit.visible = k > 0.01; } };
}

export function snowPhone(ctx, p) {
  const K = kit(ctx), { THREE } = K, T = tracksOf(p, { x: 0, go: 1, on: 1, pocket: 0, tap: 0 }), fps = ctx.fps || 30, h = K.group(), { man, J } = actor(ctx, h), ph = p.ph ?? 0, coat = p.coat ?? '#8a4a34'; h.rotation.y = Math.PI / 2;
  dress(ctx, man, 'jump', { color: coat, trim: '#d8b27a', gear: false }); h.traverse((c) => { if (c.isMesh) c.castShadow = true; });
  // khăn len, mũ len, tà áo khoác
  const wool = K.std('#d9a441', { roughness: 0.95, bumpMap: K.grain(8, 256, 3), bumpScale: 1.1 }), skirt = K.std(coat, { roughness: 0.92, bumpMap: K.grain(6, 256, 9), bumpScale: 0.8, side: THREE.DoubleSide }); for (const [y, r, q] of [[0.44, 0.078, 0.034], [0.4, 0.09, 0.03]]) { const t = K.put(new THREE.TorusGeometry(r, q, 14, 40), wool, J.torso, 0, y, 0.004); t.rotation.x = Math.PI / 2 + 0.1; } const tail = K.put(K.box(0.075, 0.3, 0.03, 0.012), wool, J.torso, 0.05, 0.27, 0.128); tail.rotation.set(-0.06, 0, 0.06);
  hatHair(J, !!ctx.soul); const cap = K.put(new THREE.SphereGeometry(0.124, 36, 22, 0, TAU, 0, Math.PI * 0.5), wool, J.head, 0, 0.185, -0.008); cap.scale.set(0.98, 1.0, 1.14); const cuff = K.put(new THREE.TorusGeometry(0.116, 0.02, 12, 40), wool, J.head, 0, 0.188, -0.008); cuff.rotation.x = Math.PI / 2 - 0.06; cuff.scale.set(0.98, 1.14, 1.4); K.put(new THREE.SphereGeometry(0.036, 18, 14), wool, J.head, 0, 0.33, -0.012); const hem = K.put(new THREE.CylinderGeometry(0.148, 0.185, 0.25, 40, 1, true), skirt, J.root, 0, -0.1, 0); hem.scale.z = 0.8;
  const dev = phone(ctx, K, h, 0.086, 0.176, 0.011), breath = K.puffs(10, '236,242,250', 1.5), q0 = new THREE.Quaternion(), q1 = new THREE.Quaternion(), e = new THREE.Euler(), v = new THREE.Vector3(), HOLD = [0.05, 1.2, 0.35], IN = [0.05, 1.17, 0.13];
  const update = (f) => {
    const x = T.x(f), go = clamp01(T.go(f)), pk = clamp01(T.pocket(f)), a = soft(pk), t = f / fps, tap = clamp01(T.tap(f)), hold = HOLD.map((c, i) => mix(c, IN[i], a)); man.update(0); h.position.x = x; applyGait(J, gait(x + ph, WALK, { go })); J.torso.rotation.x += 0.05; J.head.rotation.x = mix(0.42, 0.1, a);
    const bob = J.root.position.y - 0.832; hold[1] += bob; dev.g.position.set(...hold); q0.setFromEuler(e.set(-0.95, Math.PI, 0, 'YXZ')); q1.setFromEuler(e.set(-0.1, Math.PI, 0, 'YXZ')); dev.g.quaternion.copy(q0).slerp(q1, a); dev.g.visible = pk < 0.97; dev.set(T.on(f));
    const was = snap(J); handTo(ctx, J, J.armR, [hold[0] + 0.045, hold[1] - 0.055, hold[2] - 0.012], h, [1, -0.8, -0.3]); const out = soft((pk - 0.93) / 0.07); if (out > 0) blendFrom(J, was, 1 - out);
    if (tap > 0) { const w2 = snap(J), u = (t * 2.6) % 1, dip = 0.03 * Math.sin(Math.PI * clamp01(u * 1.6)); handTo(ctx, J, J.armL, [hold[0] - 0.045, hold[1] + 0.055 - dip, hold[2] - 0.045 + dip * 0.6], h, [-1, -0.8, -0.3]); blendFrom(J, w2, soft(tap) * (1 - a)); }
    v.set(0, 0.06, 0.14); J.head.localToWorld(v); K.g.worldToLocal(v); breath.forEach((s, i) => { const T0 = 2.4, u = ((t / T0) % 1) * T0 - i * 0.055, on = u > 0 && u < 1.5; s.visible = on; if (on) { s.position.set(v.x + 0.32 * (1 - Math.exp(-2.2 * u)) + 0.02 * i, v.y + 0.09 * u, v.z + 0.03 * (hsh(i, 1) - 0.5)); s.scale.setScalar(0.05 + 0.17 * u); s.material.opacity = 0.17 * Math.min(1, u * 8) * (1 - u / 1.5); } });
  };
  update(0); const Y = { man: 0.95, head: 1.6, phone: 1.2, chest: 1.2 };
  return { g: K.g, noBlob: true, tick: update, anchorAt: (k, f) => ({ at: [T.x(f ?? 0) + (k === 'phone' ? 0.34 : 0), Y[k] ?? 0.95, 0], forward: [1, 0, 0] }) };
}

/** Tốc độ ion (m/s trên hình) theo độ lạnh: ấm chạy nhanh gấp sáu lần lúc lạnh. */
export const ionSpeed = (cold, use = 1) => mix(0.62, 0.1, clamp01(cold)) * clamp01(use);
export function batteryCell(ctx, p) {
  const K = kit(ctx), { THREE } = K, T = tracksOf(p, { cold: 0, use: 1, on: 1 }), fps = ctx.fps || 30, Y0 = 0.42, H = 1.12, D = 0.46, X = 0.42;
  const alu = K.std('#c4c8d0', { roughness: 0.3, metalness: 0.75, envMapIntensity: 1.2 }), cop = K.std('#c67a48', { roughness: 0.32, metalness: 0.75, envMapIntensity: 1.1 }), coal = K.std('#2a2b31', { roughness: 0.6, metalness: 0.15 }), coal2 = K.std('#45464f', { roughness: 0.55, metalness: 0.2 }), oxide = K.std('#5a78b8', { roughness: 0.5 }), oxide2 = K.std('#8fa6d4', { roughness: 0.5 }), paper = K.std('#e6e2d6', { roughness: 0.9, transparent: true, opacity: 0.55, depthWrite: false, side: THREE.DoubleSide });
  K.put(K.box(1.72, 0.1, 0.66, 0.03), K.std('#33363f', { roughness: 0.5, metalness: 0.4 }), K.g, 0, Y0 - 0.12, 0); K.put(K.box(1.5, 0.3, 0.5, 0.03), K.std('#262a33', { roughness: 0.6 }), K.g, 0, 0.15, 0);
  // hai cực xếp lớp, lá góp điện phía ngoài
  for (let i = 0; i < 6; i++) { K.put(K.box(0.034, H, D, 0.006), i % 2 ? coal : coal2, K.g, -X - 0.03 - i * 0.047, Y0 + H / 2, 0); K.put(K.box(0.034, H, D, 0.006), i % 2 ? oxide : oxide2, K.g, X + 0.03 + i * 0.047, Y0 + H / 2, 0); } K.put(K.box(0.02, H + 0.22, D, 0.004), cop, K.g, -X - 0.3, Y0 + H / 2 + 0.11, 0); K.put(K.box(0.02, H + 0.22, D, 0.004), alu, K.g, X + 0.3, Y0 + H / 2 + 0.11, 0);
  // màng ngăn xốp ở giữa, chất lỏng trong suốt, vỏ kính
  K.put(new THREE.BoxGeometry(0.012, H, D), paper, K.g, 0, Y0 + H / 2, 0, false).renderOrder = 3; const liqM = new THREE.MeshStandardMaterial({ color: ctx.C('#7fb8f0'), roughness: 0.1, transparent: true, opacity: 0.2, depthWrite: false, envMapIntensity: 0.9 }), cA = new THREE.Color(ctx.C('#6fb4f4')), cB = new THREE.Color(ctx.C('#c9d8ee')); K.put(new THREE.BoxGeometry(2 * X, H - 0.03, D), liqM, K.g, 0, Y0 + H / 2, 0, false).renderOrder = 4; const gl = new THREE.MeshStandardMaterial({ color: ctx.C('#dfeaff'), roughness: 0.05, transparent: true, opacity: 0.1, depthWrite: false, envMapIntensity: 1.8 }); K.put(K.box(1.56, H + 0.04, 0.012, 0.004), gl, K.g, 0, Y0 + H / 2, D / 2 + 0.01, false).renderOrder = 6; for (const y of [Y0 - 0.03, Y0 + H + 0.02]) K.put(K.box(1.56, 0.035, D + 0.05, 0.01), alu, K.g, 0, y, 0);
  // dây ngoài đi qua điện thoại
  const top = Y0 + H + 0.72, L1 = new THREE.CatmullRomCurve3([[-X - 0.3, Y0 + H + 0.2, 0], [-X - 0.33, Y0 + H + 0.42, 0.02], [-X - 0.2, top, 0.03], [-0.36, top, 0.03]].map((q) => new THREE.Vector3(...q))), L2 = new THREE.CatmullRomCurve3([[0.36, top, 0.03], [X + 0.2, top, 0.03], [X + 0.33, Y0 + H + 0.42, 0.02], [X + 0.3, Y0 + H + 0.2, 0]].map((q) => new THREE.Vector3(...q))); for (const c of [L1, L2]) K.put(new THREE.TubeGeometry(c, 60, 0.02, 14), cop); const dev = phone(ctx, K, K.g, 0.86, 0.44, 0.05, true); dev.g.position.set(0, top, 0.02); K.rod([0, Y0 + H + 0.04, -0.1], [0, top - 0.2, -0.05], 0.025, alu);
  const n = 84, ions = K.swarm(new THREE.SphereGeometry(1, 18, 14), new THREE.MeshStandardMaterial({ color: ctx.C('#f08a14'), emissive: ctx.C('#e06a00'), emissiveIntensity: 0.55, roughness: 0.32 }), n), nE = 44, elec = K.swarm(new THREE.SphereGeometry(1, 12, 9), new THREE.MeshBasicMaterial({ color: ctx.C('#dfe9ff'), fog: false }), nE), nI = 190, ice = K.swarm(new THREE.OctahedronGeometry(1), K.std('#eaf2ff', { roughness: 0.2, envMapIntensity: 1.4, emissive: ctx.C('#8fa8d8'), emissiveIntensity: 0.15 }), nI);
  const s = integral((f) => ionSpeed(T.cold(f), T.use(f)), fps), v = new THREE.Vector3(), SP = 2 * X + 0.3;
  const update = (f) => {
    const cold = soft(T.cold(f)), d = s(f); liqM.color.copy(cA).lerp(cB, cold); liqM.opacity = mix(0.17, 0.46, cold); dev.set(T.on(f));
    for (let i = 0; i < n; i++) { const u = (d / SP + hsh(i, 1)) % 1, x = -SP / 2 + u * SP, k = Math.floor(d / SP + hsh(i, 1)), y = Y0 + 0.09 + (H - 0.18) * hsh(i + k * 17, 2), z = (hsh(i + k * 11, 3) - 0.5) * (D - 0.12), in2 = Math.min(1, (SP / 2 - Math.abs(x)) / 0.13); ions.set(i, [x, y, z], [0, 0, 0], 0.0235 * soft(in2) + 1e-5); } ions.done();
    for (let i = 0; i < nE; i++) { const u = (d * 0.75 + i / nE) % 1, a = u < 0.5; (a ? L1 : L2).getPoint(a ? u * 2 : u * 2 - 1, v); elec.set(i, [v.x, v.y, v.z + 0.02], [0, 0, 0], 0.0135); } elec.done();
    for (let i = 0; i < nI; i++) { const e = Math.floor(hsh(i, 1) * 4), a = hsh(i, 2), g = soft((cold * 1.5 - hsh(i, 3) * 0.9) / 0.6), r = 0.16 * hsh(i, 4) ** 2, x = e < 2 ? (a - 0.5) * 1.5 : (e === 2 ? -1 : 1) * (0.76 - r), y = e === 0 ? Y0 + r : e === 1 ? Y0 + H - r : Y0 + a * H; ice.set(i, [x, y, D / 2 + 0.022], [hsh(i, 5) * 3, hsh(i, 6) * 3, hsh(i, 7) * 3], g > 0.01 ? [0.012 * g, (0.02 + 0.03 * hsh(i, 8)) * g, 0.008 * g] : 1e-5); } ice.done();
  };
  update(0); const A = { cell: [0, 1.3, 0], ions: [0, Y0 + H / 2, 0], phone: [0, top, 0], left: [-0.55, 1, 0], right: [0.55, 1, 0] };
  return { g: K.g, noBlob: true, tick: update, anchorAt: (k) => ({ at: A[k] || A.cell, forward: [0, 0, 1] }) };
}
