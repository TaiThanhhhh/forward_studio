// Sa bàn "vì sao bóng golf có lỗ" (tuần 12/01/2027): người vung gậy, hai đường bay tính từ lực cản thật, quả bóng lớn trong hầm gió.
//   {type:'golfer', ball 'new'|'old', tracks:{swing (giây kể từ lúc bắt đầu vung; ≤ 0 = đứng vào bóng), waggle 0..1}}        Neo: 'man'|'ball'|'club'|'head'   (đích ở −z)
//   {type:'golf_flight', tracks:{a (giây bay của bóng có lỗ), b (giây bay của bóng nhẵn)}}                                    Neo: 'mid'|'dimple'|'smooth'
//   {type:'golf_ball', bare (true = quả bóng thật cỡ thường nằm trên cỏ, không giá đỡ, không dòng khí), tracks:{turn (rad, xoay bóng), dimple 0..1, wind (m/s trên hình), drag 0..1 (hiện mũi tên lực cản), air 0..1}}                  Neo: 'ball'|'wake'|'skin'
// Bóng nhẵn: khí rời mặt bóng sớm (khoảng 80° tính từ mũi) để lại vùng xoáy rộng; có lỗ: khí bám tới khoảng 115° nên vùng xoáy hẹp, lực cản chừng một nửa.
import { cv, hsh, texOf } from '../cinema/kit.js';
import { SOLE, actor, clamp01, handTo, hatHair, legTo, linker, mix, soft } from './actor_kit.js';
import { TAU, integral, kit, tracksOf } from './diorama.js';

// ── cú vung: góc tay (rad) theo giây; chạm bóng ở TH, lúc đó tay và gậy đang ở đáy cung và nhanh nhất ──
const UP = 0.9, HOLD = 0.08, DOWN = 0.28, TH = UP + HOLD + DOWN, AT = 2.05, AF = 2.35, KF = 2 * AT / DOWN * 0.62 / AF;
export const HIT = TH;
export function swingAngle(t) { if (t <= 0) return 0; if (t < UP) return -AT * soft(t / UP); if (t < UP + HOLD) return -AT; if (t < TH) { const q = (t - UP - HOLD) / DOWN; return -AT * (1 - q * q); } return AF * (1 - Math.pow(1 - clamp01((t - TH) / 0.62), KF)); }
const DIR = [0, -0.862, 0.507], ARM = 0.52, CLUB = 0.905;

/** Lỗ trên mặt bóng: n điểm rải đều kiểu xoắn ốc. */
const pits = (n) => Array.from({ length: n }, (_, i) => { const y = 1 - 2 * (i + 0.5) / n, r = Math.sqrt(1 - y * y), a = i * 2.399963; return [Math.cos(a) * r, y, Math.sin(a) * r]; });
/** Mặt cầu có lỗ (n lỗ sâu `deep`), kèm bản nhẵn để biến hình giữa hai bản. */
function ballGeo(THREE, R, n, deep, seg) {
  const g = new THREE.SphereGeometry(R, seg, Math.round(seg * 0.66)), P = g.attributes.position, q = pits(n), w = Math.sqrt(4 / n) * 0.93, cell = new Map(), key = (a, b, c) => `${a},${b},${c}`, S = 6; q.forEach((v) => { const k = key(...v.map((c) => Math.floor(c * S))); if (!cell.has(k)) cell.set(k, []); cell.get(k).push(v); });
  const dent = new Float32Array(P.count * 3); for (let i = 0; i < P.count; i++) { const x = P.getX(i) / R, y = P.getY(i) / R, z = P.getZ(i) / R, a = Math.floor(x * S), b = Math.floor(y * S), c = Math.floor(z * S); let m = 9; for (let u = -1; u < 2; u++) for (let v = -1; v < 2; v++) for (let t = -1; t < 2; t++) for (const o of cell.get(key(a + u, b + v, c + t)) || []) m = Math.min(m, Math.hypot(o[0] - x, o[1] - y, o[2] - z)); const k = m / w, h = k < 1 ? (Math.cos(Math.PI * k) + 1) / 2 : 0, r = R * (1 - deep * Math.sqrt(h)); dent.set([x * r, y * r, z * r], i * 3); }
  const d = new THREE.BufferGeometry(); d.setAttribute('position', new THREE.BufferAttribute(dent, 3)); d.setAttribute('normal', new THREE.BufferAttribute(new Float32Array(dent.length), 3)); d.setIndex(g.index); d.computeVertexNormals(); g.morphAttributes.position = [d.attributes.position]; g.morphAttributes.normal = [d.attributes.normal]; return g;
}
function scuffs(ctx) { const [c, g] = cv(1024, 512); g.fillStyle = '#d9d2bd'; g.fillRect(0, 0, 1024, 512); for (let i = 0; i < 70; i++) { const x = hsh(i, 1) * 1024, y = 90 + hsh(i, 2) * 330, a = hsh(i, 3) * 3, L = 20 + 80 * hsh(i, 4); g.strokeStyle = `rgba(${70 + 40 * hsh(i, 5)},${60 + 30 * hsh(i, 5)},40,${0.35 + 0.4 * hsh(i, 6)})`; g.lineWidth = 2 + 6 * hsh(i, 7); g.beginPath(); g.moveTo(x, y); g.lineTo(x + Math.cos(a) * L, y + Math.sin(a) * L); g.stroke(); } for (let i = 0; i < 40; i++) { g.fillStyle = `rgba(90,110,60,${0.12 + 0.2 * hsh(i, 9)})`; g.beginPath(); g.ellipse(hsh(i, 10) * 1024, hsh(i, 11) * 512, 20 + 40 * hsh(i, 12), 12 + 20 * hsh(i, 13), 0, 0, TAU); g.fill(); } return texOf(ctx, c); }

export function golfer(ctx, p) {
  const K = kit(ctx), { THREE } = K, T = tracksOf(p, { swing: 0, waggle: 0 }), fps = ctx.fps || 30, OFF = -1.02, h = K.group(K.g, OFF, 0, 0), { man, J } = actor(ctx, h, { shirt: p.shirt }); h.rotation.y = Math.PI / 2;
  const steel = K.std('#c3c7ce', { roughness: 0.22, metalness: 0.85, envMapIntensity: 1.3 }), grip = K.std('#24262c', { roughness: 0.7 }), wood = K.std('#2d3a5c', { roughness: 0.25, envMapIntensity: 1.2 }), glove = K.std('#e9e4d6', { roughness: 0.6 }), club = K.group(h); K.put(new THREE.CylinderGeometry(0.0135, 0.0105, 0.27, 16), grip, club, 0, -0.1, 0); K.put(new THREE.CylinderGeometry(0.0062, 0.0045, CLUB - 0.2, 12), steel, club, 0, -0.2 - (CLUB - 0.2) / 2, 0); const hd = K.put(new THREE.SphereGeometry(0.056, 28, 20), wood, club, 0, -CLUB - 0.005, 0.04); hd.scale.set(0.95, 0.62, 1.15); K.put(K.box(0.014, 0.062, 0.095, 0.004), steel, club, 0.047, -CLUB - 0.002, 0.035);
  // mũ lưỡi trai, găng tay trái
  hatHair(J, !!ctx.soul); const cap = K.put(new THREE.SphereGeometry(0.123, 32, 20, 0, TAU, 0, Math.PI * 0.5), K.std('#e8e2d2', { roughness: 0.8 }), J.head, 0, 0.188, -0.008); cap.scale.set(0.98, 0.96, 1.14); const peak = K.put(new THREE.CylinderGeometry(0.085, 0.085, 0.012, 32, 1, false, -Math.PI / 2, Math.PI), K.std('#c2572e', { roughness: 0.7 }), J.head, 0, 0.19, 0.115); peak.scale.z = 1.15; K.put(new THREE.SphereGeometry(0.04, 18, 14), glove, J.armR.el, 0, -0.295, 0.004).scale.set(0.8, 1.2, 1);
  K.put(new THREE.CylinderGeometry(0.011, 0.0035, 0.05, 14), K.std('#e0a53e'), K.g, 0, 0.025, 0); const old = p.ball === 'old', R = 0.0275, ball = K.put(old ? new THREE.SphereGeometry(R, 40, 28) : ballGeo(THREE, R, 200, 0.05, 120), K.std(old ? '#ffffff' : '#f6f3ea', old ? { map: scuffs(ctx), roughness: 0.75 } : { roughness: 0.3, envMapIntensity: 0.9 }), K.g); if (!old) ball.morphTargetInfluences[0] = 1;
  const C = [-0.055, 1.25, 0.235], hand = new THREE.Vector3(), cd = new THREE.Vector3(), up = new THREE.Vector3(0, 1, 0), at = (a, r) => [C[0] + Math.sin(a) * r, C[1] + DIR[1] * Math.cos(a) * r, C[2] + DIR[2] * Math.cos(a) * r];
  const update = (f) => {
    const t = T.swing(f), wg = clamp01(T.waggle(f)) * (t <= 0 ? 1 : 0), a = swingAngle(t) - wg * 0.13 * (1 - Math.cos(f / fps * 4.2)), back = clamp01(-a / AT), thr = clamp01(a / AF), cock = t < UP + HOLD ? -1.35 * soft(back * 1.1) : t < TH ? -1.35 * (1 - Math.pow((t - UP - HOLD) / DOWN, 3)) : 1.15 * soft(thr * 1.15), turn = a * mix(0.44, 0.62, thr), lean = mix(mix(0.5, 0.46, back), 0.06, soft(thr * 1.1));
    man.update(0); J.root.position.set(mix(mix(0, -0.03, back), 0.09, soft(thr)), mix(0.835, 0.862, soft(thr)), mix(-0.07, 0, soft(thr))); J.root.rotation.set(0, turn * 0.42, 0); J.torso.rotation.set(lean, turn * 0.58, 0, 'XYZ'); J.head.rotation.set(mix(0.28, -0.02, soft(thr * 1.2)), -(t < TH + 0.12 ? turn * 0.9 : turn * mix(0.9, 0.15, soft((t - TH - 0.12) / 0.35))), 0);
    legTo(J, J.legR, SOLE, 0, { roll: 0.17 }); legTo(J, J.legL, SOLE + 0.075 * soft(thr), 0.02 * thr, { a: 0.85 * soft(thr), roll: -0.17 + 0.1 * thr }); for (const L of [J.legL, J.legR]) { L.foot.rotation.y = -J.root.rotation.y * 0.8; }
    const lift = thr > 0 ? mix(0, 0.16, soft(thr)) : 0, H = at(a, ARM * mix(1, 0.86, Math.max(back * 0.6, soft(thr)))); H[1] += lift; hand.set(...H); const e = at(a + cock, 1); cd.set(e[0] - C[0], e[1] - C[1], e[2] - C[2]).normalize(); club.position.copy(hand); club.quaternion.setFromUnitVectors(up, cd.clone().negate());
    handTo(ctx, J, J.armR, [hand.x, hand.y, hand.z], h, [0.7, -0.5, -0.3]); handTo(ctx, J, J.armL, [hand.x + cd.x * 0.085, hand.y + cd.y * 0.085, hand.z + cd.z * 0.085], h, [-0.6, -0.9, -0.2]);
    const fly = t - TH; ball.visible = fly < 1.5; if (fly <= 0) { ball.position.set(0, 0.05 + R * 0.92, 0); ball.scale.setScalar(1); } else { const q = flightAt(PATHS.dimple, fly); ball.position.set(0, 0.075 + q[1], -q[0]); ball.scale.setScalar(1 + 0.1 * q[0]); }
  };
  update(0);
  return { g: K.g, noBlob: true, tick: update, anchorAt: (k) => ({ at: { ball: [0, 0.08, 0], club: [-0.3, 0.6, 0], head: [OFF + 0.2, 1.55, 0] }[k] || [OFF + 0.28, 0.92, 0], forward: [1, 0, 0] }) };
}

// ── đường bay: trọng lực + cản + nâng do xoáy, bóng 45,9 g, đường kính 42,7 mm, rời gậy 62 m/s ở góc 13° ──
export function flightPath(cd, cl, v0 = 62, deg = 13) { const k = 0.5 * 1.2 * Math.PI * 0.02135 ** 2 / 0.0459, dt = 0.01, P = [[0, 0]]; let x = 0, y = 0, a = deg * Math.PI / 180, u = v0 * Math.cos(a), w = v0 * Math.sin(a); while (P.length < 1500) { const v = Math.hypot(u, w); u += (-k * cd * v * u - k * cl * v * w) * dt; w += (-9.81 - k * cd * v * w + k * cl * v * u) * dt; x += u * dt; y += w * dt; if (y < 0) { P.push([x, 0]); break; } P.push([x, y]); } return P; }
const PATHS = { dimple: flightPath(0.25, 0.17), smooth: flightPath(0.5, 0.05) };
export const carry = (k) => PATHS[k][PATHS[k].length - 1][0];
const flightAt = (P, t) => { const i = Math.min(P.length - 1, Math.max(0, t * 100)), a = Math.floor(i), b = Math.min(P.length - 1, a + 1); return [mix(P[a][0], P[b][0], i - a), mix(P[a][1], P[b][1], i - a)]; };
export function golfFlight(ctx, p) {
  const K = kit(ctx), { THREE } = K, T = tracksOf(p, { a: 0, b: 0 }), link = linker(THREE), side = { dimple: 0.4, smooth: -0.4 }, N = 90, A = new THREE.Vector3(), B = new THREE.Vector3();
  const line = (k, col) => { const P = PATHS[k], m = new THREE.MeshBasicMaterial({ color: ctx.C(col), fog: false, transparent: true, opacity: 0.95 }), seg = Array.from({ length: N }, () => K.put(new THREE.CylinderGeometry(1, 1, 1, 8), m, K.g, 0, 0, 0, false)), ball = K.put(new THREE.SphereGeometry(1, 24, 18), new THREE.MeshBasicMaterial({ color: '#ffffff', fog: false }), K.g, 0, 0, 0, false), ring = K.put(new THREE.TorusGeometry(1, 0.13, 10, 48), m, K.g, 0, 0, 0, false); ring.rotation.x = Math.PI / 2; const end = P.length - 1, at = (i, o) => { const q = flightAt(P, i / 100); return o.set(side[k] * (1 + q[0] * 0.06), 0.08 + q[1], -q[0]); }, wide = (z) => 0.011 + 0.0021 * Math.abs(z); [...seg, ball, ring].forEach((o) => { o.userData.noFrame = true; });
    return (t) => { const now = Math.min(end, t * 100); seg.forEach((s, i) => { const a = i / N * end, b = Math.min(now, (i + 1) / N * end); s.visible = now > a + 0.5; if (!s.visible) return; at(a, A); at(b, B); link(s, A, B, wide(A.z)); }); at(now, A); ball.visible = t > 0; ball.position.copy(A); ball.scale.setScalar(wide(A.z) * 2.4 + 0.012); ring.visible = now >= end; ring.position.set(A.x, 0.12, A.z); ring.scale.setScalar(4.2); }; };
  const go = { a: line('dimple', '#ffc24a'), b: line('smooth', '#f0704a') }, update = (f) => { go.a(T.a(f)); go.b(T.b(f)); };
  update(0); const spot = (k) => [side[k] * (1 + carry(k) * 0.06), 0.3, -carry(k)];
  return { g: K.g, noBlob: true, tick: update, anchorAt: (k) => ({ at: k === 'dimple' || k === 'smooth' ? spot(k) : [0, 9, -70], forward: [0, 0, 1] }) };
}

const R = 0.44, Y = 1.34;
/** Bán kính lớp khí bị đẩy ra tại vị trí s dọc dòng (s = 0 tại tâm bóng, dương = phía sau); d = 0 nhẵn … 1 có lỗ. */
export function shell(s, d) { const th = mix(82, 116, d) * Math.PI / 180, xs = -Math.cos(th) * R, rs = Math.sin(th) * R, a = s / R; if (s >= xs) return rs * mix(1.02, 0.96, d) * Math.exp(-(s - xs) * mix(0.1, 0.42, d)); if (a > -1) return Math.sqrt(Math.max(0.0004, R * R - s * s)); return R * 0.05; }
export function golfBall(ctx, p) {
  const K = kit(ctx), { THREE } = K, T = tracksOf(p, { dimple: 0, wind: 1.6, drag: 0, air: 1, turn: 0 }), fps = ctx.fps || 30;
  if (p.bare) { const r = 0.0275, b = K.put(ballGeo(THREE, r, 200, 0.055, 200), K.std('#f6f3ea', { roughness: 0.3, envMapIntensity: 0.9 }), K.g, 0, r * 0.96, 0), tick = (f) => { b.morphTargetInfluences[0] = soft(T.dimple(f)); b.rotation.y = T.turn(f); }; tick(0); return { g: K.g, noBlob: true, tick, anchorAt: () => ({ at: [0, r, 0], forward: [0, 0, 1] }) }; }
  const geo = ballGeo(THREE, R, 336, 0.045, 420), ball = K.put(geo, K.std('#f4f0e6', { roughness: 0.26, envMapIntensity: 0.95 }), K.g, 0, Y, 0);
  const steel = K.std('#8d929b', { roughness: 0.3, metalness: 0.8, envMapIntensity: 1.1 }), dark = K.std('#30333a', { roughness: 0.5, metalness: 0.4 }); K.rod([0, 0, -0.02], [0, Y - R + 0.03, -0.02], 0.034, steel, K.g, 0.024); K.put(new THREE.CylinderGeometry(0.2, 0.26, 0.09, 48), dark, K.g, 0, 0.045, -0.02);
  // dòng khí: vạch khói thổi về −z, rẽ quanh bóng theo `shell`; phía sau là các xoáy cuộn trong vùng khí bị bỏ lại
  const smoke = (c, o) => new THREE.MeshBasicMaterial({ color: ctx.C(c), transparent: true, opacity: o, depthWrite: false, fog: false }), nA = 460, air = K.swarm(new THREE.CylinderGeometry(1, 1, 1, 6), smoke('#a9c0ff', 0.85), nA), nW = 420, wake = K.swarm(new THREE.CylinderGeometry(1, 1, 1, 6), smoke('#ff8a4a', 0.8), nW), LO = -1.5, HI = 1.75, len = HI - LO, go = integral(T.wind, fps), wrap = (x) => (((x - LO) % len) + len) % len + LO;
  const rad = (r0, s, d) => { let q = 0; for (let j = -2; j <= 2; j++) q += [0.1, 0.24, 0.32, 0.24, 0.1][j + 2] * shell(s + j * 0.07 + (s < -R * 0.6 ? 0.1 : 0), d); return Math.sqrt(r0 * r0 + q * q); };
  const arrow = K.group(K.g, 0, Y, -R * 0.55), am = new THREE.MeshBasicMaterial({ color: ctx.C('#ff7a3a'), fog: false, transparent: true, opacity: 0.96, depthTest: false }), shaft = K.put(new THREE.CylinderGeometry(0.026, 0.026, 1, 20), am, arrow, 0, 0, 0, false), tip = K.put(new THREE.ConeGeometry(0.075, 0.16, 28), am, arrow, 0, 0, 0, false); shaft.rotation.x = Math.PI / 2; tip.rotation.x = -Math.PI / 2; shaft.renderOrder = tip.renderOrder = 9; [air.im, wake.im].forEach((o) => { o.userData.ndSkip = true; });
  const update = (f) => {
    const d = soft(T.dimple(f)), s = go(f), on = clamp01(T.air(f)), v = T.wind(f); ball.morphTargetInfluences[0] = d; ball.rotation.y = T.turn(f);
    for (let i = 0; i < nA; i++) { const r0 = 0.02 + 0.62 * Math.sqrt(hsh(i, 1)), th = hsh(i, 2) * TAU, x = wrap(LO + hsh(i, 3) * len + s * (0.9 + 0.2 * hsh(i, 4))), r = rad(r0, x, d), dr = (rad(r0, x + 0.03, d) - rad(r0, x - 0.03, d)) / 0.06, fade = Math.min(1, (x - LO) / 0.35, (HI - x) / 0.45), L = (0.09 + 0.05 * v) * (0.7 + 0.6 * hsh(i, 5)), w = Math.max(1e-5, 0.0046 * fade * on), a = Math.atan(dr); air.set(i, [Math.cos(th) * r, Y + Math.sin(th) * r, -x], [-Math.PI / 2 + a * Math.sin(th), 0, -a * Math.cos(th)], [w, L, w]); } air.done();
    for (let i = 0; i < nW; i++) { const ring = i % 14, k = Math.floor(i / 14), xs = 0.18 + 0.12 * d, x0 = ((ring / 14 + s * 0.3 / (HI - xs)) % 1), x = xs + x0 * (HI - xs - 0.1), W = shell(Math.max(x, 0.2), d), th = (ring * 2.4) % TAU, e = 0.4 + 0.25 * hsh(ring, 3), rr = W * 0.33 * (0.25 + 0.75 * ((k * 0.618) % 1)), phi = k * 2.4 + (ring % 2 ? 1 : -1) * (s * 3.2 + 2 * hsh(k, ring)), cr = W * e, px = Math.cos(phi) * rr, pr = Math.sin(phi) * rr, z = x + px, fade = Math.min(1, x0 * 6, (1 - x0) * 3), q = Math.max(1e-5, 0.0062 * fade * on); if (z < R * 0.45) { wake.set(i, [0, Y, 0], [0, 0, 0], 1e-5); continue; } const er = cr + pr, tz = Math.sin(phi), tr = Math.cos(phi); wake.set(i, [Math.cos(th) * er, Y + Math.sin(th) * er, -z], [Math.atan2(tz, tr * Math.sin(th)), 0, -Math.asin(tr * Math.cos(th))], [q, 0.02 + rr * 0.62, q]); } wake.done();
    const g = clamp01(T.drag(f)), L = Math.max(0.02, mix(0.82, 0.41, d) * soft(g)); arrow.visible = g > 0.02; shaft.scale.set(1, L, 1); shaft.position.z = -L / 2; tip.position.z = -L - 0.07;
  };
  update(0);
  return { g: K.g, noBlob: true, tick: update, anchorAt: (k) => ({ at: { wake: [0, Y, -0.85], skin: [0, Y + R, 0], flow: [0, Y, -0.3] }[k] || [0, Y, 0], forward: [0, 0, 1] }) };
}
