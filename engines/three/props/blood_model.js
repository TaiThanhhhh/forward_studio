// Sa bàn "đứng dậy bị choáng" và "tê chân" (tuần 05/01/2027): người trên ghế, hệ mạch trong thân kính, dây thần kinh bị đè.
//   {type:'seat_person', clips:['stand_up'], tracks:{rise 0..1, sway, hand (tay lên trán), cross (vắt chân), tap (lắc bàn chân), prick (kiến bò)}}  Neo: 'man'|'head'|'foot'|'legs'
//   {type:'blood_body', tracks:{pool 0..1 (máu dồn xuống chân), rate (nhịp mỗi giây), brain 0..1, alarm 0..1}}      Neo: 'man'|'head'|'neck'|'heart'|'legs'
//   {type:'nerve_press', tracks:{press 0..1, fuzz 0..1}}                                                              Neo: 'clamp'|'foot'|'brain'|'mid'
// Máu không tự mất đi: hạt máu chỉ dồn chỗ này thưa chỗ kia (mật độ đổi, tổng số giữ nguyên), nên chân đầy thì não vơi.
import { actor, blendFrom, brain, chair, clamp01, handTo, jointPath, linker, mix, snap, soft, standUp } from './actor_kit.js';
import { TAU, hsh, integral, kit, limb, tracksOf } from './diorama.js';

export function seatPerson(ctx, p) {
  const K = kit(ctx), { THREE } = K, T = tracksOf(p, { rise: 0, sway: 0, hand: 0, cross: 0, tap: 0, prick: 0 }), fps = ctx.fps || 30, h = K.group();
  if (p.chair !== false) chair(K, K.g);
  const { man, J } = actor(ctx, h), R = J.legR, X = new THREE.Vector3(1, 0, 0), Y = new THREE.Vector3(0, 1, 0), qx = new THREE.Quaternion(), qy = new THREE.Quaternion();
  const dots = K.swarm(new THREE.SphereGeometry(1, 10, 8), new THREE.MeshBasicMaterial({ color: ctx.C('#ffd9a0'), fog: false }), 46), numb = new THREE.MeshStandardMaterial({ color: ctx.C('mean_a'), emissive: ctx.C('mean_a'), emissiveIntensity: 0.3, transparent: true, opacity: 0, roughness: 0.6 });
  limb(ctx, 0.069, 0.052, 0.36, numb, R.knee, 1.06, 0.3); const v = new THREE.Vector3(), t = (f) => f / fps;
  const update = (f) => {
    const r = T.rise(f), c = T.cross(f), w = T.sway(f), s = t(f); man.update(0); standUp(ctx, J, r);
    if (c > 0) { const was = snap(J); qy.setFromAxisAngle(Y, -0.46); qx.setFromAxisAngle(X, -1.78); R.hip.quaternion.copy(J.root.quaternion).invert().multiply(qy).multiply(qx); R.knee.rotation.set(1.42, 0, 0); R.foot.rotation.set(0.42 + 0.05 * Math.sin(s * 1.7), 0, 0); blendFrom(J, was, soft(c)); }
    R.foot.rotation.x += 0.34 * T.tap(f) * Math.sin(s * TAU * 1.6); J.torso.rotation.x += 0.006 * Math.sin(s * 1.9);
    h.rotation.set(0.018 * w * Math.sin(s * 2.1), 0, 0.05 * w * Math.sin(s * 2.9 + 0.6)); const k = T.hand(f);
    if (k > 0) { const was = snap(J); J.torso.rotation.x += 0.16; J.head.rotation.x += 0.22; handTo(ctx, J, J.armR, [0.045, 0.17, 0.125], J.head, [1, -0.5, 0.35]); blendFrom(J, was, soft(k)); }
    K.g.updateMatrixWorld(true); const e = T.prick(f); numb.opacity = 0.62 * clamp01(e); numb.visible = e > 0.01;
    for (let i = 0; i < 46; i++) { const a = hsh(i, 1) * TAU, q = 0.5 + 0.5 * Math.sin(s * (9 + 7 * hsh(i, 2)) + i * 2.4), on = clamp01(e * 1.3 - hsh(i, 5) * 0.3) * q ** 3; if (i < 24) v.set(Math.cos(a) * 0.066, -0.03 + 0.03 * hsh(i, 3), 0.035 + Math.sin(a) * 0.13).applyMatrix4(R.foot.matrixWorld); else v.set(Math.cos(a) * 0.07, -0.08 - 0.3 * hsh(i, 3), Math.sin(a) * 0.07).applyMatrix4(R.knee.matrixWorld); K.g.worldToLocal(v); dots.set(i, v.toArray(), [0, 0, 0], 0.0095 * on + 1e-5); } dots.done();
  };
  update(0); const A = { man: [J.torso, [0, 0.05, 0]], head: [J.head, [0, 0.16, 0]], foot: [R.foot, [0, 0, 0.03]], legs: [J.legL.knee, [0.08, 0, 0.05]] };
  return { g: K.g, noBlob: true, tick: update, anchorAt: (k, f) => { if (f !== undefined) update(f); const [o, q] = A[k] || A.man; K.g.updateMatrixWorld(true); return { at: K.g.worldToLocal(o.localToWorld(new THREE.Vector3(...q))).toArray(), forward: [0, 0, 1] }; } };
}

export function bloodBody(ctx, p) {
  const K = kit(ctx), { THREE } = K, T = tracksOf(p, { pool: 0, rate: 1.1, brain: 1, alarm: 0 }), fps = ctx.fps || 30, link = linker(THREE), h = K.group();
  K.plate(1.05, (g, S, k) => { g.fillStyle = '#2a2c32'; g.fillRect(0, 0, S, S); g.strokeStyle = 'rgba(217,214,204,0.2)'; g.lineWidth = 0.006 * k; for (let r = 0.25; r < 1.05; r += 0.25) { g.beginPath(); g.arc(S / 2, S / 2, r * k, 0, TAU); g.stroke(); } });
  const { man, J } = actor(ctx, h); man.update(0); for (const A of [J.armL, J.armR]) { A.sh.rotation.set(0.02, 0, A.side * 0.26); A.el.rotation.x = -0.12; } for (const L of [J.legL, J.legR]) L.hip.rotation.z = L.side * 0.07;
  // thân kính: thấy rõ mạch bên trong, vẫn đọc ra hình người
  const glass = new THREE.MeshStandardMaterial({ color: ctx.C('#c4cee6'), roughness: 0.25, metalness: 0, transparent: true, opacity: 0.15, depthWrite: false, envMapIntensity: 1.2 }); h.traverse((o) => { if (o.isMesh) { o.material = glass; o.castShadow = false; o.renderOrder = 5; } }); h.updateMatrixWorld(true);
  const art = K.std('#d9694a', { roughness: 0.45, emissive: ctx.C('#5a2115') }), vein = K.std('#7486cc', { roughness: 0.45, emissive: ctx.C('#1f2a55') }), heartM = K.std('#b8432f', { roughness: 0.4, emissive: ctx.C('#5a1a10') }), brM = K.std('#e3b9a4', { roughness: 0.5, emissive: ctx.C('#f2a33a'), emissiveIntensity: 0 }), brD = K.std('#8d6a5e');
  const H = [J.torso, [-0.02, 0.27, 0.035]], leg = (L, d) => [[J.torso, [d, 0.12, -0.01]], [J.root, [d, 0.02, -0.01]], [L.hip, [d, -0.06, 0]], [L.hip, [d, -0.36, 0]], [L.knee, [d, -0.06, -0.005]], [L.knee, [d, -0.32, 0]], [L.foot, [d * 0.7, 0.0, 0.0]]], up = (d) => [[J.torso, [d, 0.38, 0]], [J.head, [d, 0.02, 0.005]], [J.head, [d, 0.1, 0]]];
  const loops = [...[J.legL, J.legR].map((L) => ({ c: 0.52, n: 64, A: [H, ...leg(L, -0.02)], V: [H, ...leg(L, 0.02)] })), ...[-1, 1].map((s) => ({ c: 0.02, n: 22, A: [H, ...up(s * 0.03)], V: [H, ...up(s * 0.048)] }))].map((q) => ({ ...q, a: jointPath(THREE, q.A, K.g), v: jointPath(THREE, q.V, K.g) }));
  const pipes = loops.flatMap((q) => [[q.a, art, 1], [q.v, vein, 0]].map(([path, m, isA]) => ({ path, isA, leg: q.n > 30, seg: Array.from({ length: path.P.length - 1 }, () => K.put(new THREE.CylinderGeometry(0.0075, 0.0075, 1, 14), m)), joint: path.P.map(() => K.put(new THREE.SphereGeometry(0.0075, 14, 10), m)) })));
  const heart = K.group(K.g), hb = K.put(new THREE.SphereGeometry(0.052, 32, 24), heartM, heart); hb.scale.set(0.92, 1.15, 0.86); hb.rotation.z = 0.5; for (const [x, y] of [[-0.02, 0.045], [0.026, 0.04]]) K.put(new THREE.SphereGeometry(0.026, 20, 16), heartM, heart, x, y, 0);
  const br = brain(K, K.g, 0.062, brM), n = loops.reduce((a, q) => a + q.n, 0), cells = K.swarm(new THREE.SphereGeometry(1, 12, 9), new THREE.MeshStandardMaterial({ color: ctx.C('#ff8a5e'), emissive: ctx.C('#c8452a'), emissiveIntensity: 0.5, roughness: 0.5 }), n);
  const ping = K.swarm(new THREE.SphereGeometry(1, 12, 9), new THREE.MeshBasicMaterial({ color: ctx.C('#ffd9a0'), fog: false }), 24), node = [-1, 1].map((s) => K.put(new THREE.SphereGeometry(0.0145, 20, 16), new THREE.MeshStandardMaterial({ color: ctx.C('accent'), emissive: ctx.C('accent'), roughness: 0.4 }))), halo = K.puffs(2, '255,176,80', 1.1);
  const beat = integral(T.rate, fps), go = integral((f) => 0.085 * (0.45 + 0.5 * T.rate(f)), fps), v = new THREE.Vector3(), a = new THREE.Vector3(), warp = (u, c, k) => u - k / TAU * Math.sin(TAU * (u - c));
  const update = (f) => {
    const pool = clamp01(T.pool(f)), b = beat(f) % 1, kick = Math.exp(-7 * b) + 0.45 * Math.exp(-9 * Math.abs(b - 0.32)), al = T.alarm(f); K.g.updateMatrixWorld(true); for (const q of loops) { q.a.update(); q.v.update(); }
    for (const { path, isA, leg: isL, seg, joint } of pipes) { const w = (i) => (isL && !isA ? 1 + 1.5 * pool * clamp01((i - 1.6) / 2) : isL ? 1 : isA ? 1 - 0.25 * pool : 1 - 0.35 * pool); seg.forEach((m, i) => link(m, path.P[i], path.P[i + 1], w(i))); joint.forEach((m, i) => { m.position.copy(path.P[i]); m.scale.setScalar(w(i)); }); }
    heart.position.copy(loops[0].a.P[0]); heart.scale.setScalar(1 + 0.11 * kick); br.position.copy(K.g.worldToLocal(J.head.localToWorld(v.set(0, 0.175, 0.005)))); const lit = clamp01(T.brain(f)); brM.emissiveIntensity = 0.42 * lit; brM.color.set(ctx.C('#6f6a78')).lerp(new THREE.Color(ctx.C('#e3b9a4')), lit); brD.color.copy(brM.color).multiplyScalar(0.55);
    let i = 0; for (const q of loops) { const isL = q.n > 30, k = isL ? 0.93 * pool : 0; for (let j = 0; j < q.n; j++, i++) { const u = (j / q.n + hsh(j, 4) * 0.4 / q.n + go(f)) % 1, s = warp(u, q.c, k), th = isL ? 0 : pool * 0.62, show = isL || hsh(j, 9) >= th; (s < 0.5 ? q.a : q.v).at(s < 0.5 ? s * 2 : 2 - s * 2, v); const wide = isL && s > 0.4 ? 0.012 * pool : 0.002; v.x += (hsh(j, 5) - 0.5) * 2 * wide; v.z += (hsh(j, 6) - 0.5) * 2 * wide; cells.set(i, v.toArray(), [0, 0, 0], show ? 0.0088 : 1e-5); } } cells.done();
    node.forEach((m, k) => { const s = k ? 1 : -1; m.position.copy(K.g.worldToLocal(J.head.localToWorld(a.set(s * 0.036, 0.035, 0.022)))); const e = al * (0.55 + 0.45 * Math.sin(f / fps * 15)); m.scale.setScalar(0.35 + 0.75 * clamp01(al * 1.5)); m.material.emissiveIntensity = 0.2 + 1.4 * e; halo[k].position.copy(m.position); halo[k].scale.setScalar(0.12 + 0.05 * e); halo[k].material.opacity = 0.75 * e; for (let j = 0; j < 12; j++) { const u = (f / fps * 1.5 + j / 12) % 1; v.copy(m.position).lerp(j % 2 ? heart.position : br.position, soft(u)); ping.set(k * 12 + j, v.toArray(), [0, 0, 0], al > 0.05 ? 0.0085 * al * Math.sin(Math.PI * u) : 1e-5); } }); ping.done();
  };
  update(0); const A = { man: [0, 0.95, 0], head: [0, 1.62, 0.02], neck: [0, 1.47, 0.02], heart: [-0.02, 1.21, 0.04], legs: [0, 0.42, 0], feet: [0, 0.1, 0.05] };
  return { g: K.g, noBlob: true, tick: update, anchorAt: (k) => ({ at: A[k] || A.man, forward: [0, 0, 1] }) };
}

const FIB = 7, SPEED = 0.95, HALF = 0.72;
/** Dây thần kinh dựng đứng: bàn chân ở dưới, não ở trên, kẹp vặn ép ngang ở giữa. Trong nhóm N, trục x chỉ XUỐNG (phía bàn chân), y chỉ sang phải (phía kẹp). */
export function nervePress(ctx, p) {
  const K = kit(ctx), { THREE } = K, T = tracksOf(p, { press: 0, fuzz: 0 }), fps = ctx.fps || 30, Y0 = 1.2, N = K.group(K.g, 0, Y0, 0); N.rotation.z = -Math.PI / 2;
  K.plate(1.15, (g, S, k) => { g.fillStyle = '#2a2c32'; g.fillRect(0, 0, S, S); g.strokeStyle = 'rgba(217,214,204,0.2)'; g.lineWidth = 0.006 * k; for (let r = 0.28; r < 1.15; r += 0.28) { g.beginPath(); g.arc(S / 2, S / 2, r * k, 0, TAU); g.stroke(); } });
  const steel = K.std('#8d929b', { roughness: 0.3, metalness: 0.8, envMapIntensity: 1.1 }), dark = K.std('#30333a', { roughness: 0.5, metalness: 0.4 }), acc = K.std('#f2a33a', { roughness: 0.45 }), skin = K.std('#e6e1d6'), fibM = K.std('#9fb4ff', { roughness: 0.5, emissive: ctx.C('#2a3558') });
  const sheath = new THREE.MeshStandardMaterial({ color: ctx.C('#d8cfae'), roughness: 0.4, transparent: true, opacity: 0.24, depthWrite: false, envMapIntensity: 1 }), g0 = (x) => Math.exp(-((x / 0.17) ** 2)), RAD = 0.125;
  // cột đỡ phía sau, tay giữ hai đầu dây; kẹp vặn: đe đứng yên bên trái, đầu ép tiến từ bên phải theo trục vít
  K.put(new THREE.CylinderGeometry(0.026, 0.03, 2.1, 28), steel, K.g, -0.3, 1.05, -0.3); K.put(new THREE.CylinderGeometry(0.13, 0.15, 0.05, 48), dark, K.g, -0.3, 0.025, -0.3); for (const y of [Y0 - HALF + 0.03, Y0 + HALF - 0.03]) K.rod([-0.3, y, -0.3], [-0.06, y, -0.1], 0.014, steel); K.rod([-0.3, Y0, -0.3], [-0.2, Y0, -0.02], 0.024, steel);
  K.put(K.box(0.3, 0.07, 0.34, 0.02), dark, N, 0, -0.165, 0); for (const s of [-1, 1]) K.rod([0, -0.17, s * 0.19], [0, 0.44, s * 0.19], 0.018, steel, N); K.put(K.box(0.12, 0.07, 0.46, 0.02), dark, N, 0, 0.44, 0);
  const jaw = K.group(N), screw = K.group(jaw), pad = K.put(new THREE.CylinderGeometry(0.095, 0.095, 0.3, 40), acc, jaw, 0, 0.095, 0); pad.rotation.x = Math.PI / 2; K.put(new THREE.CylinderGeometry(0.022, 0.022, 0.46, 24), steel, screw, 0, 0.4, 0); for (let i = 0; i < 14; i++) K.put(new THREE.TorusGeometry(0.023, 0.0035, 6, 28), dark, screw, 0, 0.24 + i * 0.026, 0).rotation.x = Math.PI / 2 + 0.05; K.rod([-0.13, 0.63, 0], [0.13, 0.63, 0], 0.012, steel, screw); for (const s of [-1, 1]) K.put(new THREE.SphereGeometry(0.022, 16, 12), acc, screw, s * 0.13, 0.63, 0);
  const lanes = Array.from({ length: FIB }, (_, i) => { const a = i ? i / (FIB - 1) * TAU : 0, r = i ? 0.072 : 0; return { y: Math.sin(a) * r, z: Math.cos(a) * r, th: 0.35 + 0.4 * i / FIB }; }), sheet = (r) => new THREE.CylinderGeometry(r, r, 2 * HALF, 30, 72, true).rotateZ(Math.PI / 2);
  const squash = (x, y, z, k) => { const e = k * g0(x); return [(y + RAD) * (1 - 0.68 * e) - RAD, z * (1 + 0.55 * e)]; };         // bẹp vào đe, phình ra hai bên: phần ruột không biến mất
  const bend = (me) => { const pos = me.geometry.attributes.position, P0 = Float32Array.from(pos.array); return (k) => { for (let i = 0; i < pos.count; i++) { const x = P0[i * 3], q = squash(x, P0[i * 3 + 1], P0[i * 3 + 2], k); pos.setXYZ(i, x, q[0], q[1]); } pos.needsUpdate = true; me.geometry.computeVertexNormals(); }; };
  const skinM = K.put(sheet(RAD), sheath, N, 0, 0, 0, false), bends = [bend(skinM), ...lanes.map((q) => { const t = new THREE.CylinderGeometry(0.0165, 0.0165, 2 * HALF, 12, 72).rotateZ(Math.PI / 2); t.translate(0, q.y, q.z); return bend(K.put(t, fibM, N)); })]; skinM.renderOrder = 4;
  for (const s of [-1, 1]) K.put(new THREE.TorusGeometry(RAD, 0.012, 12, 48), K.std('#d8cfae'), N, s * HALF, 0, 0).rotation.y = Math.PI / 2;
  const ft = K.group(K.g, 0, 0.09, 0.0); ft.rotation.y = 0.5; const an = K.put(new THREE.LatheGeometry([[0.001, 0], [0.074, 0.02], [0.07, 0.12], [0.078, 0.26], [0.096, 0.385], [0.1, 0.4]].map((v) => new THREE.Vector2(...v)), 40), skin, ft, 0, 0, -0.03), heel = K.put(new THREE.SphereGeometry(0.078, 32, 24), skin, ft, 0, -0.005, -0.055), arch = K.put(new THREE.SphereGeometry(0.078, 32, 24), skin, ft, 0, 0.0, 0.085); an.scale.z = 1.05; heel.scale.set(0.92, 1, 1.05); arch.scale.set(1.02, 0.72, 1.95); for (let i = 0; i < 5; i++) K.put(new THREE.SphereGeometry(i ? 0.021 : 0.029, 18, 14), skin, ft, 0.05 - i * 0.026, -0.022, 0.232 - i * 0.013).scale.set(1, 0.9, 1.3);
  const brM = K.std('#e3b9a4', { roughness: 0.5, emissive: ctx.C('#f2a33a'), emissiveIntensity: 0.1 }), br = brain(K, K.g, 0.17, brM); br.position.set(0, Y0 + HALF + 0.17, 0.02); br.rotation.y = 0.75;
  const M = 12, beads = K.swarm(new THREE.SphereGeometry(1, 14, 10), new THREE.MeshBasicMaterial({ color: ctx.C('#ffd9a0'), fog: false }), FIB * M * 2, N), hot = K.swarm(new THREE.SphereGeometry(1, 14, 10), new THREE.MeshBasicMaterial({ color: ctx.C('#ff8a5e'), fog: false }), 60, N), GAP = 2 * HALF / SPEED / 4, STOP = 0.17;
  const update = (f) => {
    const t = f / fps, k = clamp01(T.press(f)); bends.forEach((b) => b(k)); jaw.position.y = RAD - 2 * RAD * 0.68 * k + 0.05 * (1 - clamp01(k * 8)); screw.rotation.y = -k * TAU * 2.2; let i = 0, seen = 0;
    const put = (sw, n, q, x, r) => { const s = squash(x, q.y, q.z, k); sw.set(n, [x, s[0], s[1]], [0, 0, 0], r); };
    lanes.forEach((q, l) => { const n0 = Math.floor(t / GAP); for (let m = 0; m < M * 2; m++, i++) { const t0 = (n0 - m + hsh(l, 3)) * GAP, x = HALF - SPEED * (t - t0), arrive = t0 + (HALF - STOP) / SPEED, blocked = T.press(Math.max(0, arrive * fps)) > q.th; let r = 0.0215; if (x > HALF || x < -HALF || (blocked && x < STOP)) r = 0; else if (blocked) r *= clamp01((x - STOP) / 0.14); if (!blocked && x < -HALF + 0.3 && x > -HALF) seen += 1; put(beads, i, q, x, r + 1e-5); } }); beads.done();
    const z = T.fuzz(f); for (let j = 0; j < 60; j++) { const per = 0.55 + 0.7 * hsh(j, 1), u = (t / per + hsh(j, 2)) % 1, cyc = Math.floor(t / per + hsh(j, 2)), on = hsh(j, cyc + 11) < z * 0.75, x = HALF - 0.5 * hsh(j, cyc + 5) - u * 1.6 * SPEED * per; put(hot, j, lanes[Math.floor(hsh(j, cyc + 3) * FIB)], x, on && x > -HALF ? 0.0185 * Math.sin(Math.PI * Math.min(1, u * 1.05)) + 1e-5 : 1e-5); } hot.done();
    brM.emissiveIntensity = 0.05 + 0.45 * clamp01(seen / 6) + 0.35 * z * (0.5 + 0.5 * Math.sin(t * 21));
  };
  update(0); const A = { clamp: [0.12, Y0, 0.1], foot: [0.02, 0.16, 0.1], brain: [0, Y0 + HALF + 0.2, 0], mid: [0, Y0, 0] };
  return { g: K.g, noBlob: true, tick: update, anchorAt: (k) => ({ at: A[k] || A.mid, forward: [0, 0, 1] }) };
}
export { mix };
