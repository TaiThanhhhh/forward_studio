// Sa bàn "đường thói quen" (D-041): 254 phiến ngày xếp theo đường xoắn; 66 phiến đầu cao dần theo mức "thành phản xạ" rồi phẳng ra.
//   {type:'habit_path', miss:30, tracks:{day (ngày người đi đang đứng), day2, day3 (hai người khác), lit (đèn sáng tới ngày nào),
//     flag18, flag21, flag66, flag254 (0..1 = kéo cờ lên cột), miss}}   Neo: 'walker' | 'walker2' | 'walker3' | số ngày (mặt trên phiến)
//     Bước chân tính từ quãng đường (motion_laws.gait): chân trụ đứng yên trên phiến; hai dấu chân nằm hai bên ngày bị lỡ.
//   {type:'new_face', tracks:{mirror (0..1 = nâng gương lên soi)}}  bệnh nhân ngồi ghế và bác sĩ phẫu thuật (D-050). Neo: 'patient' | 'doctor' | 'mid'
//   {type:'morning_desk', tracks:{check (số ô đã đánh dấu)}}  cốc cà phê + sổ theo dõi. Neo: 'mug' | 'book'
import { cv, hsh, speckle, texOf } from '../cinema/kit.js';
import { TAU, WALK, applyGait, clamp01, dress, gait, kit, mix, tracksOf } from './diorama.js';
import { swingArms } from './mocap.js';
import { mannequin } from './people.js';
import { actor, chair, handTo, hatHair, standUp } from './actor_kit.js';

const SC = 0.42, DAYS = 254, AVG = 66, PITCH = 0.165, R0 = 1.18, GROW = 0.5 / TAU, TAUD = 19;
const angles = (() => { const a = [0]; for (let d = 1; d <= DAYS + 1; d++) a.push(a[d - 1] + PITCH / (R0 + GROW * a[d - 1])); return a; })();
const lerpAt = (d) => { const i = Math.max(0, Math.min(DAYS, Math.floor(d))), t = d - i; return angles[i] + (angles[i + 1] - angles[i]) * Math.max(0, Math.min(1, t)); };
const spot = (d) => { const a = lerpAt(d), r = R0 + GROW * a; return [Math.cos(a) * r, -Math.sin(a) * r, a]; };                 // đi ngược chiều kim đồng hồ khi nhìn từ trên xuống
/** Mức "tự động" theo ngày: tăng nhanh lúc đầu, chậm dần rồi phẳng ở mốc trung bình 66 ngày (dạng đường trong nghiên cứu, không ghi số). */
const height = (d) => (d <= AVG ? 0.05 + 0.92 * (1 - Math.exp(-d / TAUD)) / (1 - Math.exp(-AVG / TAUD)) : 0.05);

export function habitPath(ctx, p) {
  const K = kit(ctx), { THREE } = K, T = tracksOf(p, { day: 1, day2: 0, day3: 0, lit: 0, flag18: 0, flag21: 0, flag66: 0, flag254: 0, miss: 0 }), bad = p.miss ?? 30, C = (c) => new THREE.Color(ctx.C(c));
  K.plate(3.45, (g, S, k) => { g.fillStyle = '#24262b'; g.fillRect(0, 0, S, S); speckle(g, S, S, 3, 90000, 0.1, 3); g.strokeStyle = 'rgba(140,146,158,0.2)'; g.lineWidth = 0.008 * k; for (const s of [-0.21, 0.21]) { g.beginPath(); for (let d = 0; d <= DAYS; d++) { const [x, z, a] = spot(d), X = S / 2 + (x + Math.cos(a) * s) * k, Z = S / 2 + (z - Math.sin(a) * s) * k; if (d) g.lineTo(X, Z); else g.moveTo(X, Z); } g.stroke(); } }, { S: 3072 });
  const cap = K.swarm(K.box(0.142, 0.03, 0.34, 0.008), K.std('#ffffff', { roughness: 0.7 }), DAYS, K.g, false), body = K.swarm(K.box(0.132, 1, 0.33, 0.006), K.std('#ffffff', { roughness: 0.9 }), DAYS, K.g, false);
  for (const q of [cap, body]) { q.im.castShadow = q.im.receiveShadow = true; for (let i = 0; i < DAYS; i++) q.im.setColorAt(i, C('#3b4048')); }
  const off = C('#7b8494'), dim = C('#5b6270'), litc = C('#c9924c'), wall = C('#474d59'), litw = C('#8a6640'), red = C('#8c3f30'), c = new THREE.Color();
  // số ngày in trên mặt phiến
  const num = (d, col = '#f2f1ec') => { const [n, g] = cv(256, 160); g.fillStyle = col; g.font = `800 ${d > 99 ? 104 : 124}px "${(ctx.job && ctx.job.font_family) || 'sans-serif'}"`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(String(d), 128, 86); const [x, z, a] = spot(d), m = K.put(new THREE.PlaneGeometry(0.2, 0.125), new THREE.MeshStandardMaterial({ map: texOf(ctx, n), transparent: true, roughness: 0.8, depthWrite: false }), K.g, x, height(d) + 0.0335, z, false); m.rotation.set(-Math.PI / 2, 0, a + Math.PI / 2 - Math.PI / 2, 'YXZ'); m.rotation.set(-Math.PI / 2, 0, a); m.userData.noFrame = true; return m; };
  for (const d of [1, 7, 14, 18, 21, 28, 35, 42, 49, 56, 66, 100, 150, 200, 254]) num(d);
  const pole = K.std('#c9c5ba', { roughness: 0.45, metalness: 0.4 }), flag = (d, text, col, ink) => {
    const [x, z, a] = spot(d), g = K.group(K.g, x - Math.cos(a) * 0.13, height(d) + 0.03, z + Math.sin(a) * 0.13), [n, q] = cv(512, 256); q.fillStyle = col; q.fillRect(0, 0, 512, 256); q.fillStyle = ink; q.font = `800 150px "${(ctx.job && ctx.job.font_family) || 'sans-serif'}"`; q.textAlign = 'center'; q.textBaseline = 'middle'; q.fillText(text, 256, 138);
    K.put(new THREE.CylinderGeometry(0.0075, 0.0085, 0.86, 16), pole, g, 0, 0.43, 0); K.put(new THREE.SphereGeometry(0.016, 18, 14), pole, g, 0, 0.868, 0); const fc = K.group(g, 0, 0.745, 0), w = new THREE.PlaneGeometry(0.42, 0.21, 24, 8); w.translate(0.217, 0, 0); const map = texOf(ctx, n), cl = K.put(w, K.std('#ffffff', { map, roughness: 0.85, emissive: new THREE.Color('#ffffff'), emissiveMap: map, emissiveIntensity: 0.3 }), fc, 0, 0, 0), back = map.clone(); back.repeat.x = -1; back.offset.x = 1; back.needsUpdate = true; K.put(w, K.std('#ffffff', { map: back, side: THREE.BackSide, roughness: 0.85, emissive: new THREE.Color('#ffffff'), emissiveMap: back, emissiveIntensity: 0.3 }), fc, 0, 0, 0); const P = w.attributes.position, X = Float32Array.from(P.array); return { g, fc, cl, P, X };
  };
  const flags = { flag18: flag(18, '18', '#9fb4ff', '#17191e'), flag21: flag(21, '21', '#8b919c', '#17191e'), flag66: flag(AVG, '66', '#f2a33a', '#17191e'), flag254: flag(254, '254', '#9fb4ff', '#17191e') };
  const person = (sc) => { const h = K.group(), man = mannequin(ctx, { parent: h, color: 'white', pose: 'walk' }); h.scale.setScalar(sc); h.traverse((o) => { if (o.isMesh) o.castShadow = true; }); return { h, man }; }, P1 = person(SC), P2 = person(SC), P3 = person(SC);
  // người đi: quãng đường thật (mét của người mẫu) → dáng đi; pha chọn sao cho hai dấu chân kề nhau nằm hai bên ngày bị lỡ
  const M2D = SC / PITCH, half = WALK.S / 2, foot0 = WALK.S * WALK.duty / 2 + WALK.zo + 0.03, PH = ((foot0 - (bad / M2D - half / 2)) % half + half) % half;
  const tile = (d) => height(Math.max(1, Math.min(DAYS, Math.round(d)))) + 0.0285, base = (d) => height(Math.max(1, Math.min(DAYS, d))) + 0.0285;
  const stand = (d) => { const [x, z, a] = spot(d); return { at: [x, base(d), z], a }; };
  const place = (q, d, f, tr) => {
    q.h.visible = d > 0; if (d <= 0) return; const { at, a } = stand(d), v = Math.abs(tr(f + 1.5) - tr(f - 1.5)) / 3 * 30 / M2D, go = clamp01(v / 0.3); q.h.position.set(...at); q.h.rotation.y = a + Math.PI; q.man.update(0);
    applyGait(q.man.joints, gait(d / M2D + PH, WALK, { go: go * go * (3 - 2 * go), ground: (dz) => (tile(d + dz * M2D) - at[1]) / SC })); swingArms(q.man.joints, ctx.job && ctx.job.mocap, d / M2D + PH, WALK.S, go * go * (3 - 2 * go));
  };
  const update = (f) => {
    const day = T.day(f), lit = Math.max(day, T.lit(f)), m = T.miss(f);
    for (let i = 0; i < DAYS; i++) {
      const d = i + 1, [x, z, a] = spot(d), h = height(d), k = clamp01(lit - d + 0.6), gone = d === bad ? m : 0, y = h * (1 - 0.82 * gone); cap.set(i, [x, y + 0.012, z], [0, a + Math.PI / 2, 0]); body.set(i, [x, y / 2, z], [0, a + Math.PI / 2, 0], [1, Math.max(0.01, y), 1]);
      c.copy(d > AVG ? dim : off).lerp(litc, k).lerp(red, gone); cap.im.setColorAt(i, c); c.copy(wall).lerp(litw, k).lerp(red, gone * 0.7); body.im.setColorAt(i, c);
    }
    for (const q of [cap, body]) { q.done(); q.im.instanceColor.needsUpdate = true; }
    for (const [k, q] of Object.entries(flags)) { q.fc.position.y = mix(0.125, 0.745, T[k](f)); for (let i = 0; i < q.P.count; i++) q.P.setZ(i, 0.022 * Math.sin(q.X[i * 3] * 13 - f * 0.16) * (q.X[i * 3] / 0.42)); q.P.needsUpdate = true; q.cl.geometry.computeVertexNormals(); q.g.rotation.y = 0.5 + 0.08 * Math.sin(f * 0.03); }
    place(P1, day, f, T.day); place(P2, T.day2(f), f, T.day2); place(P3, T.day3(f), f, T.day3);
  };
  update(0);
  return { g: K.g, noBlob: true, tick: update, anchorAt: (k, f) => { const d = k === 'walker' ? T.day(f) : k === 'walker2' ? Math.max(1, T.day2(f)) : k === 'walker3' ? Math.max(1, T.day3(f)) : Number(k), s = stand(d, f); return { at: [s.at[0], s.at[1] + (String(k).startsWith('walker') ? 0.4 : 0), s.at[2]], forward: [-Math.sin(s.a), 0, -Math.cos(s.a)] }; } };
}

export function morningDesk(ctx, p) {
  const K = kit(ctx), { THREE } = K, T = tracksOf(p, { check: 0 });
  K.plate(1.15, (g, S, k) => { g.fillStyle = '#574a3d'; g.fillRect(0, 0, S, S); for (let i = 0; i < 9; i++) { const x = i / 9 * S; g.fillStyle = ['#5c4e40', '#524639', '#625343'][i % 3]; g.fillRect(x, 0, S / 9 - 3, S); for (let j = 0; j < 46; j++) { g.globalAlpha = 0.12; g.strokeStyle = hsh(j, i) > 0.5 ? '#2c241c' : '#8a7660'; g.lineWidth = 1 + hsh(j, i + 9) * 3; const q = x + hsh(j, i + 3) * S / 9; g.beginPath(); g.moveTo(q, 0); g.bezierCurveTo(q + 14 * Math.sin(j), S * 0.3, q - 12 * Math.cos(j), S * 0.7, q + 8, S); g.stroke(); } g.globalAlpha = 1; } g.fillStyle = 'rgba(0,0,0,0.12)'; g.beginPath(); g.arc(S / 2 - 0.36 * k, S / 2 + 0.05 * k, 0.24 * k, 0, TAU); g.fill(); });
  const cer = K.std('#d9d2c4', { roughness: 0.32, envMapIntensity: 0.9 }), mg = K.group(K.g, -0.36, 0, 0.02), L = (a) => a.map((v) => new THREE.Vector2(...v));
  K.put(new THREE.LatheGeometry(L([[0.001, 0.012], [0.11, 0.012], [0.2, 0.022], [0.245, 0.04], [0.25, 0.046], [0.243, 0.05], [0.2, 0.034], [0.11, 0.026], [0.001, 0.026]]), 96), cer, mg);
  K.put(new THREE.LatheGeometry(L([[0.001, 0.03], [0.085, 0.03], [0.1, 0.04], [0.122, 0.09], [0.132, 0.17], [0.134, 0.26], [0.138, 0.29], [0.134, 0.297], [0.127, 0.29], [0.123, 0.2], [0.112, 0.1], [0.001, 0.05]]), 96), cer, mg); const band = K.put(new THREE.CylinderGeometry(0.1355, 0.1345, 0.03, 96, 1, true), K.std('#52618c', { roughness: 0.4 }), mg, 0, 0.235, 0); band.castShadow = false;
  const hd = K.put(new THREE.TorusGeometry(0.07, 0.0155, 18, 48, Math.PI * 1.12), cer, mg, 0.13, 0.17, 0); hd.rotation.z = -Math.PI * 0.56; hd.scale.set(0.9, 1.05, 1.3); K.put(new THREE.CircleGeometry(0.1245, 64), K.std('#2c1a10', { roughness: 0.12, envMapIntensity: 1.3 }), mg, 0, 0.262, 0, false).rotation.x = -Math.PI / 2; const fm = K.put(new THREE.TorusGeometry(0.117, 0.0045, 10, 64), K.std('#8a5c38', { roughness: 0.4 }), mg, 0, 0.262, 0, false); fm.rotation.x = Math.PI / 2;
  K.rod([-0.17, 0.05, 0.19], [0.06, 0.047, 0.23], 0.0055, K.std('#aab0b9', { roughness: 0.25, metalness: 0.85, envMapIntensity: 1.2 }), mg); const sp = K.put(new THREE.SphereGeometry(0.026, 24, 16), K.std('#aab0b9', { roughness: 0.25, metalness: 0.85, envMapIntensity: 1.2 }), mg, 0.085, 0.048, 0.234); sp.scale.set(1.3, 0.3, 0.9);
  const steam = K.puffs(16, '226,228,234', 1.5), nb = K.group(K.g, 0.36, 0, 0.08); nb.rotation.y = -0.16; K.put(K.box(0.62, 0.03, 0.82, 0.006), K.std('#2f3850', { roughness: 0.65 }), nb, 0, 0.018, 0); K.put(K.box(0.58, 0.022, 0.79, 0.003), K.std('#e4dfd1', { roughness: 0.95 }), nb, 0.012, 0.036, 0);
  for (let i = 0; i < 16; i++) { const r = K.put(new THREE.TorusGeometry(0.018, 0.0032, 8, 24), K.std('#8d929b', { roughness: 0.3, metalness: 0.8 }), nb, -0.3, 0.036, -0.36 + i * 0.048); r.rotation.y = 0; }
  const [c, g] = cv(1024, 1360), tex = texOf(ctx, c), pg = K.put(new THREE.PlaneGeometry(0.565, 0.75), K.std('#ffffff', { map: tex, roughness: 0.95 }), nb, 0.014, 0.0535, 0, false); pg.rotation.x = -Math.PI / 2; let drawn = -1;
  const draw = (n) => {
    if (n === drawn) return; drawn = n; g.fillStyle = '#efeadd'; g.fillRect(0, 0, 1024, 1360); g.strokeStyle = 'rgba(110,130,180,0.28)'; g.lineWidth = 3; for (let y = 210; y < 1340; y += 62) { g.beginPath(); g.moveTo(70, y); g.lineTo(960, y); g.stroke(); }
    g.fillStyle = '#2b2e34'; g.fillRect(90, 96, 430, 26); g.fillStyle = '#8b919c'; g.fillRect(90, 146, 270, 16);
    for (let i = 0; i < 12; i++) { const x = 118 + (i % 3) * 280, y = 270 + Math.floor(i / 3) * 262, on = i < n; g.lineWidth = 13; g.strokeStyle = on ? '#c27a22' : '#7d828c'; g.beginPath(); g.roundRect(x, y, 190, 190, 26); if (on) { g.fillStyle = 'rgba(242,163,58,0.2)'; g.fill(); } g.stroke(); if (on) { g.lineWidth = 26; g.lineCap = 'round'; g.lineJoin = 'round'; g.beginPath(); g.moveTo(x + 46, y + 102); g.lineTo(x + 82, y + 138); g.lineTo(x + 148, y + 54); g.stroke(); } }
    tex.needsUpdate = true;
  };
  const pen = K.group(K.g, 0.66, 0.06, 0.02), pb = K.std('#c27a22', { roughness: 0.4 }); K.rod([-0.12, 0, 0.26], [0.1, 0.02, -0.2], 0.015, pb, pen); K.rod([-0.12, 0, 0.26], [-0.143, -0.008, 0.308], 0.014, K.std('#d9d2c4'), pen, 0.002); K.rod([0.1, 0.02, -0.2], [0.115, 0.022, -0.232], 0.0155, K.std('#2b2e34'), pen);
  const update = (f) => { draw(Math.floor(T.check(f) + 1e-6)); steam.forEach((s, i) => { const t = ((f * 0.011 + i / 16) % 1), a = i * 2.4; s.position.set(-0.36 + 0.05 * Math.cos(a) * (1 - t) + 0.05 * Math.sin(t * 5 + i), 0.3 + t * 0.5, 0.02 + 0.05 * Math.sin(a)); s.scale.setScalar(0.07 + 0.17 * t); s.material.opacity = 0.13 * Math.sin(Math.PI * t); }); };
  update(0);
  return { g: K.g, noBlob: true, tick: update, anchorAt: (k) => ({ at: k === 'book' ? [0.36, 0.06, 0.08] : [-0.36, 0.2, 0.02], forward: [0, 0, 1] }) };
}

/** Con số 21 ngày bắt đầu ở đây: bệnh nhân còn băng mũi, soi gương làm quen với khuôn mặt mới; bác sĩ đứng cạnh nhìn. */
export function newFace(ctx, p) {
  const K = kit(ctx), { THREE } = K, T = tracksOf(p, { mirror: 0 }), dh = K.group(K.g, -0.66, 0, -0.34), h = K.group(), fps = ctx.fps || 30; dh.rotation.y = 0.72;
  const D = actor(ctx, dh, { tone: '#e2b08c' }); dress(ctx, D.man, 'jump', { color: '#4c9693', trim: '#3a7c7a', gear: false }); dh.traverse((c) => { if (c.isMesh) c.castShadow = true; }); hatHair(D.J, !!ctx.soul); const teal = K.std('#3f8f8c', { roughness: 0.85 }), cap = K.put(new THREE.SphereGeometry(0.121, 32, 20, 0, TAU, 0, Math.PI * 0.5), teal, D.J.head, 0, 0.186, -0.008); cap.scale.set(0.98, 0.92, 1.12);
  const band = K.put(new THREE.TorusGeometry(0.115, 0.01, 12, 48), teal, D.J.head, 0, 0.188, -0.008); band.rotation.x = Math.PI / 2; band.scale.set(1, 1.13, 1);
  const board = K.group(), paper = K.std('#ece7da', { roughness: 0.95 }), brown = K.std('#7a5a3c', { roughness: 0.7 }); K.put(K.box(0.2, 0.28, 0.012, 0.004), brown, board); K.put(K.box(0.176, 0.235, 0.004, 0.001), paper, board, 0, -0.008, 0.008);
  for (let i = 0; i < 6; i++) K.put(K.box(0.12 - 0.03 * (i % 2), 0.006, 0.002, 0.0005), K.std('#8b919c'), board, -0.015 * (i % 2), 0.075 - i * 0.03, 0.0115);
  chair(K, K.g); const A = actor(ctx, h, { lead: true }), J = A.J, gauze = K.std('#f1eee6', { roughness: 0.95 });
  const nose = K.put(K.box(0.046, 0.036, 0.026, 0.009), gauze, J.head, 0, 0.143, 0.116); nose.castShadow = false; for (const s of [-1, 1]) { const q = K.put(K.box(0.046, 0.022, 0.006, 0.0025), gauze, J.head, s * 0.0405, 0.138, 0.1035); q.rotation.y = s * 0.62; }
  const mir = K.group(), rim = K.std('#c9a26a', { roughness: 0.35, metalness: 0.5 }), ring = K.put(new THREE.TorusGeometry(0.082, 0.009, 14, 56), rim, mir, 0, 0.17, 0); ring.scale.y = 1.2; const glass = K.put(new THREE.CircleGeometry(0.081, 56), K.std('#dfe9f2', { roughness: 0.05, metalness: 0.9, envMapIntensity: 1.6, side: THREE.DoubleSide }), mir, 0, 0.17, 0); glass.scale.y = 1.2; K.rod([0, -0.05, 0], [0, 0.075, 0], 0.0095, rim, mir);
  const update = (f) => {
    const k = T.mirror(f), e = k * k * (3 - 2 * k), s = f / fps; A.man.update(0); standUp(ctx, J, 0); D.man.update(0);
    const at = [mix(0.17, 0.17, e), mix(0.62, 0.97, e), mix(0.3, 0.33, e)]; handTo(ctx, J, J.armR, at, K.g); mir.position.set(...at); mir.rotation.set(mix(-1.2, -0.12, e), mix(0.2, 0.42, e), 0);
    const o = [-0.4 + 0.004 * Math.sin(s * 1.1), 1.05, 0.02]; handTo(ctx, D.J, D.J.armL, o, K.g); handTo(ctx, D.J, D.J.armR, [o[0] - 0.13, o[1] - 0.05, o[2] + 0.05], K.g); board.position.set(o[0] - 0.05, o[1] + 0.06, o[2] + 0.02); board.rotation.set(-0.85, 0.72, 0); D.J.head.rotation.x += 0.12; D.J.head.rotation.y += 0.1 * Math.sin(s * 0.8);
  };
  update(0); const P = { patient: [J.head, [0, 0.12, 0]], doctor: [D.J.head, [0, 0.16, 0]], mid: [J.torso, [-0.24, 0.2, 0]] };
  return { g: K.g, noBlob: true, tick: update, anchorAt: (k, f) => { if (f !== undefined) update(f); const [o, q] = P[k] || P.mid; K.g.updateMatrixWorld(true); return { at: K.g.worldToLocal(o.localToWorld(new THREE.Vector3(...q))).toArray(), forward: [0, 0, 1] }; } };
}
