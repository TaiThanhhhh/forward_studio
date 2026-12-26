// Sa bàn "rơi tự do" (D-041): hai người nhảy dù trong cột gió, mặt đất nhìn từ trên cao; và người đạp xe trên bệ lăn trong hầm gió. Đơn vị ~ mét.
//   {type:'freefall_pair', tracks:{va, vb (mph), pose (0 = úp bụng → 1 = cắm đầu, người b), slow (tốc độ chiếu: 0.07 = chậm 14 lần), lock (0 = máy rơi theo a, 1 = theo b),
//     scene (đổi số = quay lại từ lúc hai người ngang nhau; chỉ đổi khi người đó ngoài khung), sky, ground}}     Neo: 'a' | 'b' | 'mid'
//     Khoảng cách hai người = tích phân hiệu tốc độ thật, không đặt tay: ai rơi nhanh hơn thì luôn tụt xuống dưới.
//   {type:'wind_rider', tracks:{tuck (0..1), v}}                                                                 Neo: 'rider'
// Dòng khí rẽ quanh người theo tiết diện thật của tư thế: thân càng choán chỗ thì dòng khí bị đẩy ra càng xa.
import { cv, hsh, speckle, texOf } from '../cinema/kit.js';
import { TAU, dress, integral, kit, mix, reach, tracksOf } from './diorama.js';
import { mannequin } from './people.js';
import { hatHair } from './actor_kit.js';

const wrap = (x, a, L) => a + (((x - a) % L) + L) % L;
/** Vạch gió rẽ quanh một vật ở gốc toạ độ, chảy theo +y. R = bán kính choán chỗ. */
export function flow(K, n, color, opacity = 0.7) {
  const { THREE } = K, sw = K.swarm(new THREE.CylinderGeometry(1, 1, 1, 6), new THREE.MeshBasicMaterial({ color: new THREE.Color(color), transparent: true, opacity, depthWrite: false, fog: false }), n);
  sw.im.userData.ndSkip = true; const bump = (y) => { const q = (y + 0.12) / (y < -0.12 ? 0.42 : 1.15); return Math.exp(-q * q); };
  return (c, s, R, v, { lo = -1.7, hi = 2.1, r1 = 1.15, w = 0.0042, on = 1, axis = null } = {}) => {
    for (let i = 0; i < n; i++) {
      const r0 = 0.03 + Math.sqrt(hsh(i, 1)) * r1, th = hsh(i, 2) * TAU, y = wrap(lo + hsh(i, 3) * (hi - lo) + s * (0.85 + 0.3 * hsh(i, 4)), lo, hi - lo), rad = (q) => Math.sqrt(r0 * r0 + R * R * bump(q));
      const wake = y > 0.15 && r0 < R * 0.9 ? 0.05 * Math.sin(y * 9 + i) : 0, r = rad(y) + wake, dr = (rad(y + 0.03) - rad(y - 0.03)) / 0.06, fade = Math.min(1, (y - lo) / 0.4, (hi - y) / 0.5), len = Math.min(0.42, 0.035 + v * 0.0011) * (0.6 + 0.8 * hsh(i, 5));
      const a = [c[0] + Math.cos(th) * r, c[1] + y, c[2] + Math.sin(th) * r], rot = [Math.atan(dr * Math.sin(th)), 0, -Math.atan(dr * Math.cos(th))], q = Math.max(0.00001, w * fade * on);
      if (axis) sw.set(i, [c[0] + Math.cos(th) * r, c[1] + Math.sin(th) * r, c[2] - y], [Math.PI / 2 - Math.atan(dr * Math.sin(th)), 0, -Math.atan(dr * Math.cos(th))], [q, len, q]); else sw.set(i, a, rot, [q, len, q]);
    }
    sw.done();
  };
}
/** Mặt đất nhìn từ trên cao: ruộng ghép mảnh, đường, sông, vài cụm nhà. */
function landscape(K, R) {
  const { THREE } = K, S = 2048, [c, g] = cv(S, S), cols = ['#4a594b', '#3c4c43', '#5f5f4a', '#4f5244', '#59644e', '#3e4b4b', '#685f49', '#47534e']; g.fillStyle = '#343c36'; g.fillRect(0, 0, S, S);
  g.save(); g.translate(S / 2, S / 2); g.rotate(0.38);
  for (let i = -9; i < 9; i++) for (let j = -7; j < 7; j++) {
    const w = 165, h = 215, x = i * w + (hsh(i, j + 40) - 0.5) * 26, y = j * h + (hsh(j, i + 60) - 0.5) * 30, k = Math.floor(hsh(i * 13 + j, 3) * 8); g.fillStyle = cols[k]; g.fillRect(x, y, w - 5, h - 5);
    g.globalAlpha = 0.16; g.strokeStyle = hsh(i, j) > 0.5 ? '#0f1412' : '#aab09a'; g.lineWidth = 2; for (let q = 6; q < w - 8; q += 9) { g.beginPath(); if (k % 2) { g.moveTo(x + q, y + 4); g.lineTo(x + q, y + h - 8); } else { g.moveTo(x + 4, y + q); g.lineTo(x + w - 8, y + q); } g.stroke(); } g.globalAlpha = 1;
  }
  g.strokeStyle = '#8f8d84'; g.lineWidth = 7; for (const y of [-212, 432]) { g.beginPath(); g.moveTo(-S, y); g.lineTo(S, y + 20); g.stroke(); } g.beginPath(); g.moveTo(330, -S); g.lineTo(322, S); g.stroke();
  g.strokeStyle = '#4d6390'; g.lineWidth = 22; g.lineCap = 'round'; g.beginPath(); g.moveTo(-S, -520); g.bezierCurveTo(-500, -260, -420, 160, -60, 120); g.bezierCurveTo(200, 90, 420, 520, S, 640); g.stroke();
  for (let i = 0; i < 90; i++) { const a = i % 3, x = [300, -260, 520][a] + (hsh(i, 8) - 0.5) * 210, y = [-190, 440, 380][a] + (hsh(i, 9) - 0.5) * 170, s = 9 + hsh(i, 10) * 12; g.fillStyle = 'rgba(0,0,0,0.4)'; g.fillRect(x + 4, y + 4, s, s); g.fillStyle = i % 4 ? '#8d887c' : '#8a6a4e'; g.fillRect(x, y, s, s); }
  g.restore(); speckle(g, S, S, 7, 90000, 0.1, 3);
  const [m, q] = cv(512, 512), gr = q.createRadialGradient(256, 256, 90, 256, 256, 256); gr.addColorStop(0, '#fff'); gr.addColorStop(1, '#000'); q.fillStyle = gr; q.fillRect(0, 0, 512, 512);
  const mat = K.std('#ffffff', { map: texOf({ THREE }, c), alphaMap: texOf({ THREE }, m, 1, 1, false), transparent: true, roughness: 1, envMapIntensity: 0.3, depthWrite: false }), me = K.put(new THREE.CircleGeometry(R, 96), mat, K.g, 0, 0, 0, false); me.rotation.x = -Math.PI / 2; me.receiveShadow = false; me.userData.noFrame = me.userData.ndSkip = true; me.renderOrder = -5;
  return me;
}

export function freefallPair(ctx, p) {
  const K = kit(ctx), { THREE } = K, T = tracksOf(p, { va: 120, vb: 120, pose: 0, slow: 0.07, lock: 0, scene: 0, sky: 1, ground: 1 }), X = p.gap ?? 0.86, fps = ctx.fps || 30;
  const diver = (x, color, trim, yaw) => { const h = K.group(K.g, x, 0, 0), q = K.group(h, 0, -0.88, 0), man = mannequin(ctx, { parent: q, color: 'white', pose: 'freefall' }); dress(ctx, man, 'jump', { color, trim }); h.rotation.y = yaw; h.traverse((o) => { if (o.isMesh) o.castShadow = true; }); return { h, man }; };
  const A = diver(-X, '#52618c', '#d8d4c9', 0.55), B = diver(X, '#98683a', '#ece7da', -0.5), land = landscape(K, 10); land.position.y = -11;
  const MPS = 0.44704, sa = integral((f) => T.va(f) * MPS * T.slow(f), fps), sb = integral((f) => T.vb(f) * MPS * T.slow(f), fps), GAP = [0], gap = (f) => { const n = Math.max(0, Math.floor(f)), step = (i) => (Math.floor(T.scene(i)) !== Math.floor(T.scene(i - 1)) ? 0 : GAP[i - 1] + (T.vb(i) - T.va(i)) * MPS * T.slow(i) / fps); while (GAP.length <= n + 1) GAP.push(step(GAP.length)); return GAP[n] + (Math.floor(T.scene(n + 1)) !== Math.floor(T.scene(n)) ? 0 : (GAP[n + 1] - GAP[n]) * (f - n)); }, fa = flow(K, p.streaks ?? 130, '#9fb4ff', p.streak_opacity ?? 0.6), fb = flow(K, p.streaks ?? 130, '#9fb4ff', p.streak_opacity ?? 0.6);
  const n = 70, far = K.swarm(new THREE.CylinderGeometry(1, 1, 1, 5), new THREE.MeshBasicMaterial({ color: ctx.C('#8b919c'), transparent: true, opacity: p.far_opacity ?? 0.2, depthWrite: false, fog: false }), n); far.im.userData.ndSkip = true;
  const cl = K.puffs(34, '150,158,176', 2), R = (d) => mix(0.6, 0.23, d);
  const pos = (k, f) => { const w = k === 'a' ? 0 : 2.1; const d = gap(f), q = T.lock(f); return [k === 'a' ? -X : X, (k === 'a' ? d * q : -d * (1 - q)) + 0.035 * Math.sin(f * 0.075 + w), 0.03 * Math.sin(f * 0.052 + w)]; };
  const update = (f) => {
    const d = T.pose(f), a = pos('a', f), b = pos('b', f), va = T.va(f), vb = T.vb(f), sky = T.sky(f);
    for (const [q, at, e, w] of [[A, a, 0, 0], [B, b, d, 2.1]]) {
      q.h.position.set(...at); q.h.rotation.z = 0.05 * Math.sin(f * 0.06 + w); q.man.setValue(e); q.man.update(0); const J = q.man.joints, k = 1 - e * 0.8;
      J.armL.sh.rotation.z += 0.035 * k * Math.sin(f * 0.9 + w); J.armR.sh.rotation.z += 0.035 * k * Math.sin(f * 0.83 + w + 1); J.legL.knee.rotation.x += 0.05 * k * Math.sin(f * 0.71 + w); J.legR.knee.rotation.x += 0.05 * k * Math.sin(f * 0.77 + w + 2);         // gió rung tay chân
    }
    fa(a, sa(f), R(0), va, { on: sky }); fb(b, sb(f), R(d), vb, { on: sky, r1: 0.95 });
    const s = sb(f), len = Math.min(1.5, 0.2 + vb * 0.0036); for (let i = 0; i < n; i++) { const r = 2 + hsh(i, 11) * 1.8, th = hsh(i, 12) * TAU, y = wrap(-6 + hsh(i, 13) * 12 + s * (0.7 + 0.5 * hsh(i, 14)), -6, 12), q = Math.max(0.00001, 0.0034 * sky * Math.min(1, (6 - Math.abs(y)) / 1.5)); far.set(i, [Math.cos(th) * r, y, Math.sin(th) * r], [0, 0, 0], [q, len, q]); } far.done();
    cl.forEach((c, i) => { const r = 2.8 + hsh(i, 21) * 4.4, th = hsh(i, 22) * TAU, y = wrap(-9 + hsh(i, 23) * 18 + s * 0.3, -9, 18), z = 1.1 + hsh(i, 24) * 2.2; c.position.set(Math.cos(th) * r, y, Math.sin(th) * r); c.scale.set(z * 1.7, z * 0.8, 1); c.material.opacity = 0.11 * sky * Math.min(1, (9 - Math.abs(y)) / 3); c.visible = sky > 0.01; });
    land.material.opacity = T.ground(f); land.visible = T.ground(f) > 0.01;
  };
  update(0);
  return { g: K.g, noBlob: true, tick: update, anchorAt: (k, f) => { const a = pos('a', f), b = pos('b', f); return { at: k === 'a' ? a : k === 'b' ? b : a.map((v, i) => (v + b[i]) / 2), forward: [0, -1, 0] }; } };
}

/** Xe đua có nan hoa, líp, xích, tay cong; mũi xe hướng +z, bánh chạm y = 0. */
export function bicycle(K, par) {
  const { THREE } = K, q = K.group(par), fr = K.std('#5d6b94', { roughness: 0.35, metalness: 0.3, envMapIntensity: 0.9 }), blk = K.std('#23262d', { roughness: 0.55 }), al = K.std('#a9aeb7', { roughness: 0.3, metalness: 0.8, envMapIntensity: 1.1 }), W = 0.335, HD = [0, 0.83, 0.38], turn = K.group(q, ...HD), fk = K.group(turn, ...HD.map((e) => -e)), axis = new THREE.Vector3(0, 0.83 - 0.69, 0.38 - 0.42).normalize();     // fk = cụm lái, xoay quanh trục cổ phuộc
  const wheels = [[-0.41], [0.58]].map(([z]) => { const w = K.group(z > 0 ? fk : q, 0, W, z), tr = K.put(new THREE.TorusGeometry(W - 0.013, 0.0135, 14, 96), blk, w); tr.rotation.y = Math.PI / 2; const rm = K.put(new THREE.TorusGeometry(W - 0.036, 0.009, 10, 96), al, w); rm.rotation.y = Math.PI / 2; rm.scale.z = 1.6; const hub = K.put(new THREE.CylinderGeometry(0.02, 0.02, 0.09, 24), al, w); hub.rotation.z = Math.PI / 2; for (let i = 0; i < 24; i++) { const a = i / 24 * TAU; K.rod([i % 2 ? 0.03 : -0.03, Math.cos(a) * 0.018, Math.sin(a) * 0.018], [0, Math.cos(a + 0.32) * (W - 0.04), Math.sin(a + 0.32) * (W - 0.04)], 0.0011, al, w); } return w; });
  const bb = [0, 0.27, 0], st = [0, 0.8, -0.17], hd = [0, 0.83, 0.38], hb = [0, 0.69, 0.42], t = (a, b, r, m = fr, on = q) => K.rod(a, b, r, m, on);
  t(bb, st, 0.016); t(st, hd, 0.015); t(bb, hb, 0.02); t(hd, hb, 0.019); t(st, [0, 0.94, -0.215], 0.0135, al); t([0, 0.83, 0.38], [0, 0.9, 0.36], 0.015, blk, fk); t([0, 0.9, 0.36], [0, 0.915, 0.47], 0.014, blk, fk);
  for (const s of [-1, 1]) { t([s * 0.012, 0.27, 0], [s * 0.06, W, -0.41], 0.0095); t([s * 0.012, 0.79, -0.165], [s * 0.06, W, -0.41], 0.008); t([s * 0.022, 0.69, 0.42], [s * 0.05, W, 0.58], 0.0115, blk, fk); K.tube([[0, 0.918, 0.47], [s * 0.12, 0.918, 0.47], [s * 0.19, 0.915, 0.485], [s * 0.2, 0.9, 0.56], [s * 0.2, 0.83, 0.575], [s * 0.2, 0.785, 0.52], [s * 0.2, 0.78, 0.46]], 0.0135, blk, fk, 60); }
  for (const [w, h, l, z] of [[0.068, 0.026, 0.085, -0.27], [0.044, 0.022, 0.1, -0.2], [0.021, 0.019, 0.115, -0.12]]) K.put(new THREE.SphereGeometry(1, 36, 22), blk, q, 0, 0.962, z).scale.set(w, h, l);      // yên: đuôi rộng, mũi thon
  const crank = K.group(q, ...bb); const ring = K.put(new THREE.TorusGeometry(0.085, 0.006, 8, 64), al, crank, 0.045, 0, 0); ring.rotation.y = Math.PI / 2; for (let i = 0; i < 5; i++) { const a = i / 5 * TAU; K.rod([0.045, 0, 0], [0.045, Math.cos(a) * 0.083, Math.sin(a) * 0.083], 0.005, al, crank); }
  for (const s of [-1, 1]) { K.rod([s * 0.06, 0, 0], [s * 0.068, s * -0.165, 0], 0.0085, al, crank); } const cass = K.put(new THREE.CylinderGeometry(0.04, 0.05, 0.03, 32), al, wheels[0], 0.045, 0, 0); cass.rotation.z = Math.PI / 2;
  t([0.045, 0.352, 0], [0.045, W + 0.045, -0.41], 0.0032, blk); t([0.045, 0.188, 0], [0.045, W - 0.045, -0.41], 0.0032, blk);
  return { q, wheels, crank, steer: (a) => turn.quaternion.setFromAxisAngle(axis, a), pedal: (a, s) => [0.27 - s * 0.165 * Math.cos(a), -s * 0.165 * Math.sin(a)] };
}

export function windRider(ctx, p) {
  const K = kit(ctx), { THREE } = K, T = tracksOf(p, { tuck: 0, v: 20 }), fps = ctx.fps || 30;
  K.plate(1.75, (g, S, k) => { g.fillStyle = '#292c30'; g.fillRect(0, 0, S, S); speckle(g, S, S, 3, 70000, 0.1, 3); const c = S / 2; g.fillStyle = '#33363c'; g.beginPath(); g.arc(c, c, 1.36 * k, 0, TAU); g.fill(); speckle(g, S, S, 13, 60000, 0.12, 2); g.strokeStyle = 'rgba(217,214,204,0.6)'; g.lineWidth = 0.012 * k; for (const r of [1.36, 1.3]) { g.beginPath(); g.arc(c, c, r * k, 0, TAU); g.stroke(); } for (let i = 0; i < 72; i++) { const a = i / 72 * TAU, r = i % 6 ? 1.255 : 1.2; g.beginPath(); g.moveTo(c + Math.cos(a) * r * k, c + Math.sin(a) * r * k); g.lineTo(c + Math.cos(a) * 1.3 * k, c + Math.sin(a) * 1.3 * k); g.stroke(); } });
  // bệ ba con lăn: hai con đỡ bánh sau, một con đỡ bánh trước (nối dây đai); bánh quay tới thì con lăn quay ngược lại, cùng tốc độ vành
  const RW = 0.3355, RD = 0.045, LIFT = 0.1066, drum = K.std('#a9aeb7', { roughness: 0.28, metalness: 0.8, envMapIntensity: 1.1 }), frame = K.std('#3a3e46', { roughness: 0.45, metalness: 0.5 }), belt = K.std('#b8772c', { roughness: 0.7 }), axY = LIFT + 0.335;
  const drums = [[-0.51, 0.1], [-0.31, 0.1], [0.6, 0.02]].map(([z, dz]) => { const y = axY - Math.sqrt((RW + RD) ** 2 - dz * dz), d = K.group(K.g, 0, y, z), c = K.put(new THREE.CylinderGeometry(RD, RD, 0.42, 48), drum, d); c.rotation.z = Math.PI / 2; for (let i = 0; i < 3; i++) { const a = i / 3 * TAU; K.put(K.box(0.4, 0.003, 0.007, 0.001), frame, d, 0, Math.cos(a) * RD, Math.sin(a) * RD).rotation.x = a; } for (const s of [-1, 1]) K.put(K.box(0.03, 0.06, 0.06, 0.008), frame, K.g, s * 0.232, y, z); return { d, y, z }; });
  for (const s of [-1, 1]) { K.put(K.box(0.035, 0.035, 1.36, 0.006), frame, K.g, s * 0.25, 0.034, 0.045); for (const z of [-0.6, 0.69]) K.put(K.box(0.07, 0.016, 0.07, 0.005), frame, K.g, s * 0.25, 0.008, z); } for (const z of [-0.62, 0.71]) K.put(K.box(0.53, 0.03, 0.035, 0.006), frame, K.g, 0, 0.034, z); for (const e of [-1, 1]) K.rod([0.195, drums[1].y + e * RD, drums[1].z], [0.195, drums[2].y + e * RD, drums[2].z], 0.0045, belt);
  const ride = K.group(K.g, 0, LIFT, 0), bk = bicycle(K, ride), h = K.group(ride), man = mannequin(ctx, { parent: h, color: 'white', pose: 'stand' }), J = man.joints, air = flow(K, 300, '#9fb4ff', 0.75), sp = integral((f) => T.v(f) * 0.05, fps);                                  // mét trên hình: vành bánh, con lăn và luồng khói cùng một tốc độ
  if (ctx.soul) hatHair(J);      // có tóc thật thì giấu dưới mũ bảo hiểm
  const hp = [0.985, -0.225], shell = K.std('#98683a', { roughness: 0.38, envMapIntensity: 0.8 }), dk = K.std('#23262d'), hel = K.group(J.head, 0, 0.196, -0.012), helm = K.put(new THREE.SphereGeometry(0.116, 48, 32, 0, TAU, 0, Math.PI * 0.52), shell, hel); helm.scale.set(0.93, 1.02, 1.2); hel.rotation.x = -0.12;
  for (const x of [-0.05, 0, 0.05]) { const t = K.put(new THREE.TorusGeometry(0.1165, 0.0075, 10, 40, Math.PI * 0.62), dk, hel, x, 0, 0); t.rotation.set(0, Math.PI / 2, 0); t.rotation.order = 'YXZ'; t.rotation.z = Math.PI * 0.19; const c = Math.sqrt(1 - (x / 0.108) ** 2); t.scale.set(1.2 * c, 1.02 * c, 1); }
  for (const s of [-1, 1]) K.tube([[s * 0.1, 0.0, 0.02], [s * 0.088, -0.07, 0.03], [s * 0.03, -0.135, 0.05], [0, -0.142, 0.052]], 0.004, dk, hel, 24);
  h.traverse((o) => { if (o.isMesh) o.castShadow = true; });
  const update = (f) => {
    const d = T.tuck(f), s = sp(f), ang = s * 1.15, tau = mix(0.62, 1.2, d); man.update(0); J.root.position.set(0, hp[0], hp[1]); J.torso.rotation.set(tau, 0, 0); J.head.rotation.set(-tau * 0.72, 0, 0);
    for (const [L, sgn] of [[J.legL, 1], [J.legR, -1]]) { const [py, pz] = bk.pedal(ang, sgn), q = reach(pz - 0.045 - hp[1], py + 0.085 - (hp[0] - 0.04), 0.4, 0.39, 1); L.hip.rotation.set(q.up, 0, 0); L.knee.rotation.set(q.low, 0, 0); L.foot.rotation.set(-(q.up + q.low) + 0.12, 0, 0); }
    const sy = 0.375 * Math.cos(tau) + hp[0] + 0.06, sz = 0.375 * Math.sin(tau) + hp[1], ty = mix(0.955, 0.82, d), tz = mix(0.53, 0.54, d);
    for (const A of [J.armL, J.armR]) { const q = reach(tz - sz, ty - sy, 0.26, 0.29, -1); A.sh.rotation.set(q.up - tau, 0, A.side * 0.05); A.el.rotation.set(q.low, 0, 0); }
    bk.wheels.forEach((w) => { w.rotation.x = s / RW; }); drums.forEach(({ d }) => { d.rotation.x = -s / RD; }); bk.crank.rotation.x = ang;
    air([0, LIFT + mix(1.12, 1.0, d), 0.05], s, mix(0.5, 0.3, d), 260, { lo: -1.9, hi: 2.0, r1: 0.75, w: 0.004, axis: 'z' });
  };
  update(0);
  return { g: K.g, noBlob: true, tick: update, anchorAt: () => ({ at: [0, 0.95 + LIFT, 0.05], forward: [0, 0, 1] }) };
}
