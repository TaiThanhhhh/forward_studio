// Sa bàn sân đẩy tạ + khẩu pháo mô hình (D-039). Đơn vị: đơn vị cảnh; `unit` = số đơn vị cảnh cho 1 m thật.
//   {type:'throw_field', from:[x,z] (tâm vòng ném), unit, len_m, width, back:true (hàng rào, cây, đèn phía sau)}
//   {type:'cannon', at, fire:{shot,u} (khói đầu nòng)} — bánh tự lăn theo vị trí khi giật lùi
import { cv, hsh, instanced, mergeGeometries, radialCanvas, speckle, texOf } from '../cinema/kit.js';

const TAU = Math.PI * 2, SECTOR = 34.92 / 2 * Math.PI / 180, CIRCLE = 1.0675;                          // luật thi: quạt 34,92°, vòng ném đường kính 2,135 m
const matOf = (ctx) => (color, o = {}) => new ctx.THREE.MeshStandardMaterial({ color: ctx.C(color), roughness: 0.9, metalness: 0, envMapIntensity: 0.35, ...o });

function groundMap(q) {
  const { W, D, x0, ox, oz, k: m, len } = q, S = 4096, sh = Math.round(S * D / W), [c, g] = cv(S, sh), k = S / W, X = (x) => (x - x0 + W / 2) * k, Z = (z) => (z + D / 2) * k, cx = X(ox), cz = Z(oz);
  g.fillStyle = '#272c29'; g.fillRect(0, 0, S, sh);
  for (let i = 0; i < 24; i += 2) { g.fillStyle = 'rgba(210,225,205,0.028)'; g.fillRect(i / 24 * S, 0, S / 24, sh); }                                                // sọc cắt cỏ
  speckle(g, S, sh, 5, 170000, 0.1, 2);
  const far = len * m * k * 1.08;
  g.save(); g.beginPath(); g.moveTo(cx, cz); g.arc(cx, cz, far, -SECTOR, SECTOR); g.closePath(); g.clip(); g.fillStyle = '#33302c'; g.fillRect(0, 0, S, sh); speckle(g, S, sh, 9, 220000, 0.13, 2);
  g.lineWidth = 0.004 * k; g.strokeStyle = '#1f1d1b'; for (let i = 0; i < 120; i++) { g.globalAlpha = 0.1 + hsh(i, 3) * 0.12; g.beginPath(); g.arc(cx, cz, (0.1 + i / 120 * len * 1.08) * m * k, -SECTOR, SECTOR); g.stroke(); }          // vệt cào
  for (let i = 0; i < 16; i++) { const r = (16.5 + hsh(i, 11) * 5.5) * m * k, a = (hsh(i, 12) - 0.5) * SECTOR * 1.5, x = cx + Math.cos(a) * r, z = cz + Math.sin(a) * r, s = (0.028 + hsh(i, 13) * 0.02) * k; const gr = g.createRadialGradient(x, z, 0, x, z, s); gr.addColorStop(0, 'rgba(10,9,8,0.6)'); gr.addColorStop(0.7, 'rgba(10,9,8,0.25)'); gr.addColorStop(1, 'rgba(180,170,155,0)'); g.globalAlpha = 1; g.fillStyle = gr; g.fillRect(x - s, z - s, s * 2, s * 2); }   // vết tạ cũ
  g.restore(); g.globalAlpha = 0.34; g.strokeStyle = '#d9d6cc'; g.lineWidth = 0.009 * k;
  for (let r = 5; r <= len; r += 5) { g.beginPath(); g.arc(cx, cz, r * m * k, -SECTOR, SECTOR); g.stroke(); }                                                        // cung mỗi 5 m
  g.globalAlpha = 0.8; g.lineWidth = 0.018 * k; for (const s of [-1, 1]) { g.beginPath(); g.moveTo(cx, cz); g.lineTo(cx + Math.cos(SECTOR) * far, cz + s * Math.sin(SECTOR) * far); g.stroke(); }
  g.globalAlpha = 1; g.fillStyle = '#4a4c51'; g.beginPath(); g.arc(cx, cz, CIRCLE * m * k * 1.02, 0, TAU); g.fill();                                                 // bê tông vòng ném
  g.save(); g.clip(); for (let i = 0; i < 1400; i++) { g.globalAlpha = 0.1; g.fillStyle = hsh(i, 21) > 0.5 ? '#d8d8d4' : '#17181a'; const a = hsh(i, 22) * TAU, r = Math.sqrt(hsh(i, 23)) * CIRCLE * m * k; g.fillRect(cx + Math.cos(a) * r, cz + Math.sin(a) * r, 5, 5); }
  g.globalAlpha = 0.16; g.strokeStyle = '#17181a'; for (let i = 0; i < 26; i++) { g.lineWidth = (0.004 + hsh(i, 24) * 0.006) * k; g.beginPath(); g.arc(cx + (hsh(i, 25) - 0.5) * 0.2 * k, cz + (hsh(i, 26) - 0.5) * 0.2 * k, (0.08 + hsh(i, 27) * 0.2) * k, hsh(i, 28) * 6, hsh(i, 28) * 6 + 1.1); g.stroke(); }   // vệt xoay giày
  g.restore(); g.globalAlpha = 1; return c;
}

export function throwField(ctx, p) {
  const { THREE } = ctx, std = matOf(ctx), g = new THREE.Group(); ctx.world.add(g);
  const m = p.unit ?? 0.36, [ox, oz] = p.from || [-3.4, 0], len = p.len_m ?? 23, W = p.length ?? len * m + 1.9, D = p.width ?? 4.4, H = 0.14, x0 = ox - 1.05 + W / 2;
  const put = (geo, mat, x = 0, y = 0, z = 0, cast = true) => { const me = new THREE.Mesh(geo, mat); me.position.set(x, y, z); me.castShadow = cast; me.receiveShadow = true; me.userData.noFrame = true; g.add(me); return me; };
  const rr = (w, d, r) => { const s = new THREE.Shape(), a = w / 2, b = d / 2; s.moveTo(-a + r, -b); s.lineTo(a - r, -b); s.absarc(a - r, -b + r, r, -Math.PI / 2, 0); s.lineTo(a, b - r); s.absarc(a - r, b - r, r, 0, Math.PI / 2); s.lineTo(-a + r, b); s.absarc(-a + r, b - r, r, Math.PI / 2, Math.PI); s.lineTo(-a, -b + r); s.absarc(-a + r, -b + r, r, Math.PI, Math.PI * 1.5); return s; };
  const grain = (() => { const [c, q] = cv(512, 512); q.fillStyle = '#808080'; q.fillRect(0, 0, 512, 512); speckle(q, 512, 512, 78, 26000, 0.5, 2); return texOf(ctx, c, 34, 15, false); })();
  const map = texOf(ctx, groundMap({ W, D, x0, ox, oz, k: m, len })); map.anisotropy = 16;
  const tg = new THREE.ShapeGeometry(rr(W, D, 0.34), 24), P = tg.attributes.position, U = tg.attributes.uv; for (let i = 0; i < P.count; i++) U.setXY(i, P.getX(i) / W + 0.5, P.getY(i) / D + 0.5);
  put(tg, std('#ffffff', { map, bumpMap: grain, bumpScale: 0.7 }), x0, 0.0005, 0, false).rotation.x = -Math.PI / 2;
  const rim = new THREE.ExtrudeGeometry(rr(W + 0.1, D + 0.1, 0.38), { depth: H - 0.03, bevelEnabled: true, bevelSize: 0.012, bevelThickness: 0.012, bevelSegments: 4, curveSegments: 24 });
  put(rim, std('#4a4640', { roughness: 0.62, envMapIntensity: 0.6 }), x0, -H + 0.012, 0).rotation.x = -Math.PI / 2; g.children[1].position.y = -H;                                       // đế gỗ sẫm
  const R = CIRCLE * m, white = std('#d9d6cc', { roughness: 0.55 }), dark = std('#33363d', { roughness: 0.45, metalness: 0.4, envMapIntensity: 0.8 });
  put(new THREE.TorusGeometry(R, 0.006, 10, 120), white, ox, 0.003, oz).rotation.x = Math.PI / 2;                                                                    // vành thép vòng ném
  const bs = new THREE.Shape(), a = 0.6; bs.absarc(0, 0, R + 0.045, -a, a, false); bs.absarc(0, 0, R + 0.006, a, -a, true);
  put(new THREE.ExtrudeGeometry(bs, { depth: 0.036, bevelEnabled: true, bevelSize: 0.003, bevelThickness: 0.003, bevelSegments: 2, curveSegments: 40 }), white, ox, 0.002, oz).rotation.x = -Math.PI / 2;   // bục chắn
  const flag = [15, 20].flatMap((r) => [-1, 1].map((s) => [ox + Math.cos(SECTOR) * r * m, 0, oz + s * (Math.sin(SECTOR) * r * m + 0.05)]));                         // cờ mốc bên quạt
  const pole = new THREE.CylinderGeometry(0.003, 0.003, 0.17, 8); pole.translate(0, 0.085, 0); const cloth = new THREE.BoxGeometry(0.062, 0.036, 0.002); cloth.translate(0.033, 0.15, 0);
  instanced(ctx, pole, white, flag, g).userData.noFrame = true; instanced(ctx, cloth, std('#8f7a4c'), flag, g).userData.noFrame = true;
  // giá để tạ cạnh vòng ném
  const rx = ox - 0.3, rz = oz - 0.78, iron = std('#3d4148', { roughness: 0.32, metalness: 0.75, envMapIntensity: 1 });
  for (const dz of [-0.035, 0.035]) put(new THREE.CapsuleGeometry(0.006, 0.4, 4, 10), dark, rx, 0.085, rz + dz).rotation.z = Math.PI / 2;
  for (const dx of [-0.18, 0.18]) for (const dz of [-0.05, 0.05]) put(new THREE.CylinderGeometry(0.005, 0.006, 0.09, 8), dark, rx + dx, 0.045, rz + dz);
  for (let i = 0; i < 4; i++) put(new THREE.SphereGeometry(0.026, 28, 20), iron, rx - 0.13 + i * 0.085, 0.112, rz);
  if (p.back !== false) {
    const zb = -D / 2 + 0.2, n = Math.floor((W - 0.7) / 0.34), posts = Array.from({ length: n + 1 }, (_, i) => [x0 - W / 2 + 0.35 + i * 0.34, 0, zb]);
    const post = new THREE.CylinderGeometry(0.006, 0.007, 0.17, 8); post.translate(0, 0.085, 0); instanced(ctx, post, white, posts, g).userData.noFrame = true;
    for (const y of [0.07, 0.15]) put(new THREE.BoxGeometry(n * 0.34, 0.009, 0.006), white, x0 - W / 2 + 0.35 + n * 0.17, y, zb);                                     // hàng rào
    const T = Array.from({ length: 13 }, (_, i) => { const k = 0.95 + hsh(i, 63) * 0.75; return [x0 - W / 2 + 0.4 + (i + hsh(i, 61) * 0.6) / 13 * (W - 0.8), 0, zb - 0.1 + (hsh(i, 62) - 0.5) * 0.04, 0, hsh(i, 64) * 6, 0, k, k * (1 + hsh(i, 65) * 0.4), k]; });
    const puff = Array.from({ length: 11 }, (_, i) => { const b = hsh(i, 71) * TAU, y = 0.12 + hsh(i, 72) * 0.13, q = (0.27 - y) * 0.28 * Math.sqrt(hsh(i, 73) + 0.2), s = new THREE.IcosahedronGeometry(0.034 + hsh(i, 74) * 0.02, 2); s.translate(Math.cos(b) * q, y, Math.sin(b) * q); return s; });
    const trunk = new THREE.CylinderGeometry(0.006, 0.01, 0.13, 10); trunk.translate(0, 0.065, 0);
    instanced(ctx, mergeGeometries(puff), std('#465149', { roughness: 1 }), T, g).userData.noFrame = true; instanced(ctx, trunk, std('#4b4038'), T, g).userData.noFrame = true;
    const L = [0.12, 0.5, 0.88].map((u) => [x0 - W / 2 + u * W, 0, zb + 0.13]), mast = new THREE.CylinderGeometry(0.011, 0.018, 1.25, 14); mast.translate(0, 0.625, 0);
    const head = new THREE.BoxGeometry(0.3, 0.13, 0.03); head.rotateX(0.5); head.translate(0, 1.29, 0.02);
    const bulbs = mergeGeometries([0, 1, 2, 3, 4, 5].map((i) => { const b = new THREE.CylinderGeometry(0.02, 0.02, 0.012, 16); b.rotateX(Math.PI / 2 + 0.5); b.translate(-0.095 + (i % 3) * 0.095, 1.312 - Math.floor(i / 3) * 0.054, 0.046 - Math.floor(i / 3) * 0.028); return b; }));
    instanced(ctx, mergeGeometries([mast, head]), dark, L, g).userData.noFrame = true; instanced(ctx, bulbs, std('#fff0d6', { emissive: ctx.C('#ffdca6'), emissiveIntensity: 1.5 }), L, g, false).userData.noFrame = true;
    const pool = new THREE.MeshBasicMaterial({ map: texOf(ctx, radialCanvas('255,214,156', 1.4)), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: false, opacity: 0.12 });
    for (const [x, , z] of L) { const me = put(new THREE.PlaneGeometry(2.6, 2.2), pool, x, 0.004, z + 1.1, false); me.rotation.x = -Math.PI / 2; me.renderOrder = 2; me.userData.ndSkip = true; }
  }
  return { g, noBlob: true };
}

/** Pháo mô hình: nòng tiện có vành, má gỗ, bánh nan hoa. Nòng nghiêng đúng 45°, đầu nòng ở (0.27, 0.45) so với gốc. */
export function cannon(ctx, p) {
  const { THREE } = ctx, std = matOf(ctx), g = new THREE.Group(); ctx.world.add(g);
  const bronze = std(p.color || '#6f6a60', { roughness: 0.36, metalness: 0.78, envMapIntensity: 1.15 }), wood = std('#5a4a3c', { roughness: 0.75 }), iron = std('#2f3238', { roughness: 0.42, metalness: 0.7, envMapIntensity: 0.9 });
  const add = (geo, m, par = g, x = 0, y = 0, z = 0) => { const me = new THREE.Mesh(geo, m); me.position.set(x, y, z); me.castShadow = me.receiveShadow = true; par.add(me); return me; };
  const bar = new THREE.Group(); bar.position.set(0.02, 0.2, 0); bar.rotation.z = -Math.PI / 4; g.add(bar);
  const prof = [[0.001, -0.2], [0.014, -0.198], [0.02, -0.186], [0.012, -0.172], [0.03, -0.162], [0.062, -0.152], [0.066, -0.14], [0.06, -0.13], [0.06, -0.03], [0.066, -0.026], [0.066, -0.01], [0.056, -0.004], [0.05, 0.12], [0.055, 0.124], [0.055, 0.138], [0.047, 0.144], [0.042, 0.29], [0.05, 0.305], [0.054, 0.33], [0.05, 0.35], [0.031, 0.352], [0.029, 0.34], [0.029, 0.12]];
  add(new THREE.LatheGeometry(prof.map((q) => new THREE.Vector2(...q)), 56), bronze, bar);
  add(new THREE.CylinderGeometry(0.0285, 0.0285, 0.006, 28), std('#050506', { roughness: 1 }), bar, 0, 0.2, 0);
  const tr = add(new THREE.CylinderGeometry(0.017, 0.017, 0.2, 20), iron, bar, 0, 0.0, 0); tr.rotation.x = Math.PI / 2;
  const ck = new THREE.Shape([[0.12, 0.13], [0.1, 0.215], [0.02, 0.225], [-0.05, 0.2], [-0.36, 0.045], [-0.39, 0.012], [-0.34, 0.01], [-0.05, 0.12]].map((q) => new THREE.Vector2(...q)));
  for (const s of [-1, 1]) {
    const e = new THREE.ExtrudeGeometry(ck, { depth: 0.022, bevelEnabled: true, bevelSize: 0.003, bevelThickness: 0.003, bevelSegments: 2 }); add(e, wood, g, 0, 0, s * 0.082 - 0.011);
    for (const [x, y] of [[0.07, 0.17], [-0.03, 0.17], [-0.18, 0.105], [-0.3, 0.05]]) add(new THREE.SphereGeometry(0.0075, 14, 10), iron, g, x, y, s * 0.096);
  }
  for (const [x, y] of [[-0.12, 0.13], [-0.3, 0.05]]) { const b = add(new THREE.CylinderGeometry(0.011, 0.011, 0.16, 14), wood, g, x, y, 0); b.rotation.x = Math.PI / 2; }
  const ax = add(new THREE.CylinderGeometry(0.012, 0.012, 0.32, 16), iron, g, 0.03, 0.155, 0); ax.rotation.x = Math.PI / 2;
  const R = 0.155, wheels = [-1, 1].map((s) => {
    const w = new THREE.Group(); w.position.set(0.03, R, s * 0.145); g.add(w);
    add(new THREE.TorusGeometry(R - 0.016, 0.0125, 14, 72), wood, w); const t = add(new THREE.CylinderGeometry(R, R, 0.024, 72, 1, true), iron, w); t.rotation.x = Math.PI / 2;
    const hub = add(new THREE.CylinderGeometry(0.024, 0.028, 0.05, 24), wood, w); hub.rotation.x = Math.PI / 2; const cap = add(new THREE.CylinderGeometry(0.013, 0.013, 0.06, 18), iron, w); cap.rotation.x = Math.PI / 2;
    for (let i = 0; i < 12; i++) { const a = i / 12 * TAU, sp = add(new THREE.CylinderGeometry(0.0055, 0.0075, R - 0.035, 10), wood, w, Math.cos(a) * (R - 0.02) * 0.55, Math.sin(a) * (R - 0.02) * 0.55, 0); sp.rotation.z = a - Math.PI / 2; }
    return w;
  });
  const smoke = [], tex = texOf(ctx, radialCanvas('214,210,202', 1.7));
  if (p.f0 !== undefined) for (let i = 0; i < 12; i++) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: tex, transparent: true, depthWrite: false, fog: false, opacity: 0 })); s.userData.noFrame = s.userData.ndSkip = true; ctx.world.add(s); smoke.push(s); }
  const x0 = (p.at || [0, 0, 0])[0], fps = ctx.fps || 30;
  return { g, tick: (f) => {
    for (const w of wheels) w.rotation.z = -(g.position.x - x0) / R;
    const t = (f - p.f0) / fps;
    smoke.forEach((s, i) => {
      const on = t > 0 && t < 2.4, k = 1 - Math.exp(-t * (2.2 + hsh(i, 1))), d = (0.05 + hsh(i, 2) * 0.42) * k, y = (hsh(i, 3) - 0.5) * 0.16 * k; s.visible = on; if (!on) return;
      s.position.set(x0 + 0.28 + d * 0.75 - y * 0.6, 0.46 + d * 0.75 + y + t * 0.05, (p.at || [0, 0, 0])[2] + (hsh(i, 4) - 0.5) * 0.18 * k); s.scale.setScalar(0.06 + 0.3 * k); s.material.opacity = 0.34 * Math.min(1, t * 14) * (1 - t / 2.4) ** 1.6;
    });
  } };
}
