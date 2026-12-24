// Sa bàn "búa và lông vũ" (D-041). Đường rơi tính từ công thức, không vẽ tay: chân không y = h − ½gt²; có khí y = h − (vt²/g)·ln cosh(gt/vt).
//   {type:'moon_drop', at, tracks:{t:[{shot,u,v}]}}  t = giây kể từ lúc buông tay (≤ 0 = còn cầm). Neo: 'hammer' | 'feather' | 'mid' | 'astro'
//   {type:'air_tube', at, tracks:{t, air (1 = đầy khí, 0 = đã hút hết)}}                          Neo: 'hammer' | 'feather' | 'mid' | 'gauge'
//   {type:'book_drop', at, h, tracks:{t}}  tờ giấy nằm trên quyển sách                                      Neo: 'book'
import { cv, hsh, mergeGeometries, speckle, texOf } from '../cinema/kit.js';
import { TAU, clamp01, dress, dropHeight, fallTime, kit, mix, tracksOf } from './diorama.js';
import { bookHolder } from './home_model.js';
import { mannequin } from './people.js';

const MOON_G = 1.62, EARTH_G = 9.81, FEATHER_VT = 0.85, HAMMER_VT = 60;                                   // m/s² và m/s: lông vũ to rơi đều dưới 1 m/s trong khí thường
/** Lông vũ chạm đất theo mép rồi đổ xuống nằm phẳng: 0 = vừa chạm → 1 = nằm yên. */
const flop = (t, T, s) => { const e = clamp01((t - T) / s); return e * e; };

/** Búa địa chất: đầu thép có mặt vuông và mũi dẹt, cán thép, tay cầm cao su có khía. Dài ~0,36; tâm ở giữa cán, cán nằm theo trục y. */
function hammer(K, par) {
  const { THREE } = K, q = K.group(par), steel = K.std('#aeb4bd', { roughness: 0.28, metalness: 0.85, envMapIntensity: 1.25 }), rub = K.std('#3b4356', { roughness: 0.7 }), ring = K.std('#f2a33a', { roughness: 0.5 });
  const s = new THREE.Shape([[-0.085, -0.019], [-0.03, -0.017], [0.03, -0.02], [0.075, -0.012], [0.132, -0.03], [0.137, -0.024], [0.08, 0.017], [0.03, 0.023], [-0.03, 0.02], [-0.085, 0.02]].map((v) => new THREE.Vector2(...v)));
  const h = new THREE.ExtrudeGeometry(s, { depth: 0.03, bevelEnabled: true, bevelSize: 0.0035, bevelThickness: 0.0035, bevelSegments: 4 }); h.translate(0, 0, -0.015); K.put(h, steel, q, 0, 0.165, 0);
  K.put(K.box(0.03, 0.05, 0.05, 0.006), steel, q, -0.094, 0.1655, 0);
  K.put(K.box(0.02, 0.2, 0.013, 0.005), steel, q, 0, 0.075, 0);
  const grip = [[0.001, -0.185], [0.014, -0.183], [0.018, -0.172], [0.0165, -0.13], [0.0145, -0.09], [0.0165, -0.05], [0.0155, -0.022], [0.012, -0.016]].map((v) => new THREE.Vector2(...v));
  const g = K.put(new THREE.LatheGeometry(grip, 32), rub, q); g.scale.z = 0.78;
  for (let i = 0; i < 9; i++) { const r = K.put(new THREE.TorusGeometry(0.0162, 0.0016, 8, 32), rub, q, 0, -0.16 + i * 0.0135, 0); r.rotation.x = Math.PI / 2; r.scale.y = 0.8; }
  const b = K.put(new THREE.TorusGeometry(0.0138, 0.003, 10, 32), ring, q, 0, -0.019, 0); b.rotation.x = Math.PI / 2; b.scale.y = 0.8;
  return q;
}
/** Lông vũ: sống cong, hai phiến có sợi tơ chéo và vài chỗ tách, chùm lông tơ ở gốc. Dài ~0,36 theo trục x. */
function feather(K, par) {
  const { THREE } = K, q = K.group(par), W = 1024, H = 256, [c, g] = cv(W, H), L = 0.37;
  const half = (u) => 0.046 * Math.pow(Math.sin(Math.PI * Math.min(1, 0.06 + u * 0.95)), 0.5) * (1 - 0.32 * u) + 0.002;
  for (let i = 0; i < 760; i++) for (const s of [-1, 1]) {                                                    // từng sợi tơ, chéo về phía ngọn
    const x = i / 760 * W, v = 206 + hsh(i, 3) * 44; if (hsh(Math.floor(i / 7), s + 5) > 0.965) continue;
    g.strokeStyle = `rgba(${v},${v - 3},${v - 12},0.95)`; g.lineWidth = 2.1; g.beginPath(); g.moveTo(x, H / 2); g.quadraticCurveTo(x + 26, H / 2 + s * H * 0.22, x + 64, H / 2 + s * H * (0.44 + hsh(i, 7) * 0.055)); g.stroke();
  }
  const gr = g.createLinearGradient(0, 0, W, 0); gr.addColorStop(0, 'rgba(120,124,136,0)'); gr.addColorStop(0.62, 'rgba(112,118,134,0.18)'); gr.addColorStop(1, 'rgba(70,78,98,0.75)'); g.globalCompositeOperation = 'source-atop'; g.fillStyle = gr; g.fillRect(0, 0, W, H);
  const NU = 60, NW = 12, P = [], U = [], I = [], bow = (u) => 0.05 * u * u - 0.012 * u;
  for (let i = 0; i <= NU; i++) for (let j = 0; j <= NW; j++) { const u = i / NU, w = j / NW * 2 - 1, h = half(u); P.push((u - 0.42) * L, bow(u) + 0.16 * h * (1 - Math.abs(w)) - 0.14 * h * w * w + 0.004 * Math.sin(u * 21 + w * 3) * Math.abs(w), w * h); U.push(u, w * 0.5 + 0.5); }
  for (let i = 0; i < NU; i++) for (let j = 0; j < NW; j++) { const a = i * (NW + 1) + j, b = a + NW + 1; I.push(a, a + 1, b, a + 1, b + 1, b); }
  const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); geo.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); geo.setIndex(I); geo.computeVertexNormals();
  K.put(geo, K.std('#ffffff', { map: texOf({ THREE }, c), side: THREE.DoubleSide, alphaTest: 0.2, roughness: 0.8, emissive: new THREE.Color('#3a3a3a') }), q);
  const pts = Array.from({ length: 26 }, (_, i) => { const u = -0.16 + i / 25 * 1.13; return [(u - 0.42) * L, u > 0 ? bow(u) + 0.0015 : u * 0.06, 0]; });
  K.tube(pts, 0.0021, K.std('#e9e4d8', { roughness: 0.4 }), q, 80);
  const dm = K.std('#e4e1d8', { roughness: 1 }); for (let i = 0; i < 22; i++) { const s = i % 2 ? 1 : -1, x = (0.0 + i * 0.0045 - 0.42) * L + 0.003, l = 0.02 + hsh(i, 5) * 0.014; K.tube([[x, 0, 0], [x + 0.004, 0.004, s * l * 0.6], [x + 0.012 * hsh(i, 6), 0.004 - hsh(i, 8) * 0.01, s * l]], 0.0006, dm, q, 8); }
  return q;
}

/** Mặt trăng thu nhỏ: hố va chạm nặn thật trên lưới, đá vụn, dấu giày; cao độ trả ra để đặt chân và vật rơi. */
const CRATERS = [[1.18, 0.62, 0.46], [-1.16, 0.75, 0.36], [0.82, -1.02, 0.4], [-0.85, -1.12, 0.3], [1.5, -0.35, 0.2], [-1.52, -0.25, 0.24], [0.12, 1.5, 0.26], [-0.45, 1.3, 0.13], [0.62, 1.2, 0.11], [-1.0, 0.1, 0.1], [0.3, -1.5, 0.17]];
const lunarY = (x, z) => {
  let y = 0.014 * Math.sin(x * 2.1 + 1.3) * Math.cos(z * 1.7) + 0.006 * Math.sin(x * 7.3 + z * 5.1);
  for (const [cx, cz, r] of CRATERS) { const d = Math.hypot(x - cx, z - cz) / r; if (d < 1.9) y += r * (d < 1 ? -0.26 * (1 - d * d) + 0.09 * d ** 4 : 0.09 * Math.exp(-(d - 1) * 3.4)); }
  return y * Math.min(1, Math.hypot(x, z) / 0.5);
};
function moonPlate(K, R = 1.95) {
  const { THREE } = K, base = K.plate(R, null, { top: false, H: 0.2 }), S = 2048, [c, g] = cv(S, S), k = S / (2 * R), o = S / 2;
  g.fillStyle = '#6f6e6b'; g.fillRect(0, 0, S, S); speckle(g, S, S, 3, 150000, 0.13, 3);
  for (let i = 0; i < 300; i++) { const x = hsh(i, 5) * S, y = hsh(i, 6) * S, q = 20 + hsh(i, 7) * 150, r = g.createRadialGradient(x, y, 0, x, y, q), v = hsh(i, 8) > 0.5 ? '205,203,196' : '40,40,42'; r.addColorStop(0, `rgba(${v},0.09)`); r.addColorStop(1, `rgba(${v},0)`); g.fillStyle = r; g.fillRect(x - q, y - q, 2 * q, 2 * q); }
  for (const [x, z, r] of CRATERS) { const q = g.createRadialGradient(o + x * k, o + z * k, 0, o + x * k, o + z * k, r * k * 1.7); q.addColorStop(0, 'rgba(38,38,40,0.42)'); q.addColorStop(0.52, 'rgba(60,60,60,0.16)'); q.addColorStop(0.62, 'rgba(214,211,203,0.34)'); q.addColorStop(1, 'rgba(200,198,190,0)'); g.fillStyle = q; g.fillRect(0, 0, S, S); }
  const step = (x, z, a, m) => { g.save(); g.translate(o + x * k, o + z * k); g.rotate(a); g.fillStyle = 'rgba(38,38,40,0.62)'; g.beginPath(); g.ellipse(0, 0, 0.055 * k, 0.135 * k, 0, 0, TAU); g.fill(); g.fillStyle = 'rgba(172,170,164,0.6)'; for (let i = -5; i <= 5; i++) g.fillRect(-0.043 * k, i * 0.022 * k, 0.086 * k, 0.008 * k); g.restore(); return m; };
  for (let i = 0; i < 9; i++) step(-0.12 + (i % 2) * 0.24 - i * 0.045, -0.5 - i * 0.16, 0.12, i); for (let i = 0; i < 5; i++) step(0.42 + i * 0.16, 0.36 + (i % 2) * 0.2 - i * 0.03, 1.35, i);
  const geo = new THREE.RingGeometry(0.002, R - 0.004, 220, 130); geo.rotateX(-Math.PI / 2); const P = geo.attributes.position, U = geo.attributes.uv;
  for (let i = 0; i < P.count; i++) { const x = P.getX(i), z = P.getZ(i), e = clamp01((R - Math.hypot(x, z)) / 0.16); P.setY(i, lunarY(x, z) * e + 0.002); U.setXY(i, x / (2 * R) + 0.5, 0.5 - z / (2 * R)); }
  geo.computeVertexNormals(); const map = texOf({ THREE }, c); map.anisotropy = 16; K.put(geo, K.std('#ffffff', { map, bumpMap: K.grain(16), bumpScale: 1.1, roughness: 1, envMapIntensity: 0.2, ...(K.bare ? K.melt(0.72) : {}) }), base, 0, 0, 0, false).userData.noFrame = true;
  const rock = new THREE.IcosahedronGeometry(1, 2), Q = rock.attributes.position; for (let i = 0; i < Q.count; i++) { const v = [Q.getX(i), Q.getY(i), Q.getZ(i)], d = 0.82 + 0.2 * Math.sin(v[0] * 4.1 + v[1] * 3.3) + 0.12 * Math.sin(v[2] * 6.7 + v[0] * 2.2); Q.setXYZ(i, v[0] * d, v[1] * d * 0.7, v[2] * d); } rock.computeVertexNormals();
  const n = 120, sw = K.swarm(rock, K.std('#7f7d79', { roughness: 1 }), n, base); sw.im.castShadow = sw.im.receiveShadow = true;
  for (let i = 0; i < n; i++) { const a = hsh(i, 21) * TAU, r = 0.75 + Math.sqrt(hsh(i, 22)) * (R - 0.85), s = 0.008 + Math.pow(hsh(i, 23), 5) * 0.085, x = Math.cos(a) * r, z = Math.sin(a) * r; sw.set(i, [x, lunarY(x, z) + s * 0.25, z], [hsh(i, 24) * 3, hsh(i, 25) * 6, 0], [s * (0.8 + hsh(i, 26) * 0.6), s, s]); } sw.done();
  return base;
}
/** Máy quay truyền hình trên chân ba: buổi thả búa được phát trực tiếp. */
function tvCamera(K, x, z, ry) {
  const { THREE } = K, q = K.group(K.g, x, lunarY(x, z), z), m = K.std('#c9c5ba', { roughness: 0.4, metalness: 0.4 }), d = K.std('#2b2e34', { roughness: 0.5 }); q.rotation.y = ry;
  for (let i = 0; i < 3; i++) { const a = i / 3 * TAU + 0.5; K.rod([0, 0.62, 0], [Math.cos(a) * 0.24, 0, Math.sin(a) * 0.24], 0.0075, m, q); K.put(new THREE.CylinderGeometry(0.026, 0.026, 0.01, 20), d, q, Math.cos(a) * 0.24, 0.004, Math.sin(a) * 0.24); }
  K.put(new THREE.CylinderGeometry(0.03, 0.03, 0.05, 24), d, q, 0, 0.64, 0); K.put(K.box(0.15, 0.13, 0.27, 0.012), m, q, 0, 0.74, 0); K.put(K.box(0.156, 0.02, 0.22, 0.005), d, q, 0, 0.77, 0);
  const l = K.put(new THREE.CylinderGeometry(0.038, 0.044, 0.12, 32), d, q, 0, 0.735, 0.19); l.rotation.x = Math.PI / 2; const e = K.put(new THREE.CircleGeometry(0.031, 32), K.std('#26406b', { roughness: 0.08, metalness: 0.7, envMapIntensity: 1.8 }), q, 0, 0.735, 0.2515); e.castShadow = false;
}

export function moonDrop(ctx, p) {
  const K = kit(ctx, p), { THREE } = K, T = tracksOf(p, { t: -1 }); moonPlate(K);
  const holder = K.group(), man = mannequin(ctx, { parent: holder, color: 'white', pose: 'hold_out' }); dress(ctx, man, 'space'); holder.position.set(0, 0.0, -0.28);
  holder.traverse((o) => { if (o.isMesh && o.visible) o.castShadow = true; });
  const hm = hammer(K), fe = feather(K), start = {}, gy = { h: 0.03, f: 0.042 };
  const arms = (hold) => { man.setValue(hold); man.update(0); K.g.updateMatrixWorld(true); const q = {}; for (const [k, s] of [['h', 'hand_l'], ['f', 'hand_r']]) q[k] = K.g.worldToLocal(man.slots[s].getWorldPosition(new THREE.Vector3())); return q; };
  const h0 = arms(1); start.h = h0.h; start.f = h0.f; tvCamera(K, 1.34, 0.98, Math.PI + 0.9);
  const N = 70, grit = K.swarm(new THREE.IcosahedronGeometry(1, 0), K.std('#a5a29b', { roughness: 1 }), N * 2);
  const at = (k, t) => { const s = start[k], y = gy[k] + dropHeight(t, s.y - gy[k], MOON_G); return [s.x, y - (k === 'f' ? 0.024 * flop(t, land(k), 0.3) : 0), s.z + 0.05]; }, land = (k) => fallTime(start[k].y - gy[k], MOON_G);
  const update = (f) => {
    const t = T.t(f); man.setValue(clamp01(1 - t / 0.25)); man.update(0);
    hm.position.set(...at('h', t)); hm.rotation.set(0.1, 0.5, Math.PI / 2 - 0.12 + 0.12 * clamp01(t)); fe.position.set(...at('f', t)); const lay = 1 - flop(t, land('f'), 0.3); fe.rotation.set(0.95 * lay, -0.12, 0.16 * lay);
    [['h', 1], ['f', 0.22]].forEach(([k, w], b) => { const e = t - land(k), [x, , z] = at(k, 9); for (let i = 0; i < N; i++) { const a = hsh(i, 31 + b) * TAU, v = (0.18 + hsh(i, 32) * 0.55) * (0.4 + 0.6 * w), up = (0.25 + hsh(i, 33) * 0.6) * w, q = Math.min(Math.max(0, e), 2 * up / MOON_G), y = up * q - 0.5 * MOON_G * q * q, on = e > 0 && i < N * (0.3 + 0.7 * w), X = x + Math.cos(a) * (0.05 + v * q), Z = z + Math.sin(a) * (0.05 + v * q); grit.set(b * N + i, [X, y + 0.003, Z], [i, i * 2, 0], on ? 0.0035 + hsh(i, 34) * 0.006 : 0.00001); } });
    grit.done();
  };
  update(0);
  return { g: K.g, noBlob: true, tick: update, anchorAt: (k, f) => { const t = T.t(f), a = at('h', t), b = at('f', t); return { at: k === 'hammer' ? a : k === 'feather' ? b : k === 'astro' ? [0, 1.0, -0.2] : k === 'helmet' ? [0, 1.78, -0.1] : a.map((v, i) => (v + b[i]) / 2), forward: [0, 0, 1] }; } };
}

export function airTube(ctx, p) {
  const K = kit(ctx, p), { THREE } = K, T = tracksOf(p, { t: -1, air: 1 }), R = 0.44, H = 2.05, y0 = 0.2;
  K.plate(1.65, (g, S, k) => { g.fillStyle = '#2b2d33'; g.fillRect(0, 0, S, S); speckle(g, S, S, 3, 60000, 0.09, 3); g.strokeStyle = '#14151a'; g.lineWidth = 0.012 * k; for (let v = 0; v <= S; v += 0.36 * k) { g.beginPath(); g.moveTo(v, 0); g.lineTo(v, S); g.moveTo(0, v); g.lineTo(S, v); g.stroke(); } g.strokeStyle = 'rgba(217,214,204,0.5)'; g.lineWidth = 0.012 * k; g.beginPath(); g.arc(S / 2, S / 2, 0.72 * k, 0, TAU); g.stroke(); });
  const steel = K.std('#8d929b', { roughness: 0.3, metalness: 0.8, envMapIntensity: 1.1 }), dark = K.std('#30333a', { roughness: 0.5, metalness: 0.4 }), brass = K.std('#8f7442', { roughness: 0.32, metalness: 0.8, envMapIntensity: 1.1 }), L2 = (a) => a.map((v) => new THREE.Vector2(...v));
  K.put(new THREE.LatheGeometry(L2([[0.001, 0], [0.62, 0], [0.63, 0.012], [0.63, 0.06], [0.6, 0.085], [0.53, 0.09], [0.52, y0 - 0.03], [0.5, y0 - 0.01], [R + 0.02, y0], [0.001, y0]]), 96), dark);
  K.put(new THREE.LatheGeometry(L2([[0.001, y0 + H], [R + 0.03, y0 + H], [R + 0.045, y0 + H + 0.015], [R + 0.045, y0 + H + 0.07], [0.36, y0 + H + 0.1], [0.09, y0 + H + 0.12], [0.07, y0 + H + 0.17], [0.001, y0 + H + 0.18]]), 96), dark);
  for (const y of [y0 + 0.02, y0 + H - 0.02]) { const m = K.put(new THREE.CylinderGeometry(R + 0.022, R + 0.022, 0.05, 96, 1, true), brass, K.g, 0, y, 0); m.material.side = THREE.DoubleSide; }
  for (let i = 0; i < 12; i++) { const a = i / 12 * TAU; K.put(new THREE.CylinderGeometry(0.012, 0.012, 0.016, 6), steel, K.g, Math.cos(a) * 0.57, 0.094, Math.sin(a) * 0.57); }
  const glass = new THREE.MeshPhysicalMaterial({ color: ctx.C('#cfd8ea'), transparent: true, opacity: 0.085, roughness: 0.04, metalness: 0, envMapIntensity: 1.6, side: THREE.DoubleSide, depthWrite: false });
  const gl = K.put(new THREE.CylinderGeometry(R, R, H, 96, 1, true), glass, K.g, 0, y0 + H / 2, 0, false); gl.userData.ndSkip = true; gl.receiveShadow = false;
  const shine = new THREE.MeshBasicMaterial({ color: ctx.C('#dfe6f5'), transparent: true, opacity: 0.055, depthWrite: false, fog: false });
  for (const [a, w] of [[-0.62, 0.05], [-0.5, 0.012], [0.95, 0.02]]) { const m = K.put(new THREE.CylinderGeometry(R + 0.002, R + 0.002, H * 0.94, 12, 1, true, a, w * 2), shine, K.g, 0, y0 + H / 2, 0, false); m.userData.ndSkip = true; }
  // bơm hút + ống + đồng hồ áp suất
  const pump = K.group(K.g, 0.98, 0, -0.32); K.put(K.box(0.4, 0.3, 0.3, 0.03), K.std('#4c5568', { roughness: 0.6 }), pump, 0, 0.17, 0); for (let i = 0; i < 7; i++) K.put(K.box(0.26, 0.009, 0.01, 0.002), dark, pump, -0.03, 0.1 + i * 0.024, 0.152); for (const x of [-0.15, 0.15]) K.put(K.box(0.05, 0.03, 0.26, 0.008), dark, pump, x, 0.014, 0);
  const cy = K.put(new THREE.CylinderGeometry(0.085, 0.085, 0.24, 40), steel, pump, 0.02, 0.4, 0); cy.rotation.z = Math.PI / 2; K.tube([[0.98, 0.42, -0.32], [0.98, 0.62, -0.3], [0.78, 0.6, -0.2], [0.66, 0.2, -0.12], [0.55, 0.14, -0.08]], 0.022, K.std('#23262d', { roughness: 0.6 }), K.g, 60).userData.noFrame = true;
  const face = K.group(K.g, 0, 0.0, 0); face.position.set(0.68, 0.2, 0.42); face.rotation.set(-0.35, 0.3, 0); const [gc, gg] = cv(512, 512);
  gg.fillStyle = '#ece8dc'; gg.fillRect(0, 0, 512, 512); gg.translate(256, 256); for (let i = 0; i <= 30; i++) { const a = (-225 + i * 9) * Math.PI / 180, l = i % 5 ? 22 : 44; gg.strokeStyle = i < 7 ? '#c2782a' : '#23262d'; gg.lineWidth = i % 5 ? 5 : 10; gg.beginPath(); gg.moveTo(Math.cos(a) * 212, Math.sin(a) * 212); gg.lineTo(Math.cos(a) * (212 - l), Math.sin(a) * (212 - l)); gg.stroke(); }
  K.put(new THREE.CircleGeometry(0.095, 64), K.std('#ffffff', { map: texOf(ctx, gc), roughness: 0.5 }), face, 0, 0, 0.012, false); const ring = K.put(new THREE.TorusGeometry(0.098, 0.011, 16, 64), brass, face, 0, 0, 0.01); ring.castShadow = true; K.put(new THREE.CylinderGeometry(0.1, 0.1, 0.03, 48), dark, face, 0, 0, -0.008).rotation.x = Math.PI / 2; K.rod([0.68, 0.0, 0.4], [0.68, 0.13, 0.4], 0.016, steel);
  const needle = K.group(face, 0, 0, 0.018); K.put(K.box(0.075, 0.006, 0.003, 0.001), K.std('#c2542a'), needle, 0.03, 0, 0); K.put(new THREE.CylinderGeometry(0.009, 0.009, 0.008, 20), dark, needle).rotation.x = Math.PI / 2;
  const hm = hammer(K), fe = feather(K), top = y0 + H - 0.22, X = { h: -0.19, f: 0.17 }, gy = { h: y0 + 0.024, f: y0 + 0.04 };
  for (const x of [X.h, X.f]) { K.rod([x, y0 + H, 0], [x, top + 0.075, 0], 0.006, steel); K.put(K.box(0.05, 0.02, 0.03, 0.005), steel, K.g, x, top + 0.07, 0); }
  const n = 420, dots = K.swarm(new THREE.SphereGeometry(1, 10, 8), new THREE.MeshBasicMaterial({ color: ctx.C('#9fb4ff'), transparent: true, opacity: 0.62, depthWrite: false, fog: false }), n);
  // búa thép nảy nhẹ trên đế; lông vũ trong khí vừa rơi vừa lắc, nghiêng theo hướng nó đang trôi, chạm đáy thì đổ nằm phẳng
  const vtOf = (k, air) => (air < 0.02 ? Infinity : (k === 'h' ? HAMMER_VT : FEATHER_VT) / Math.sqrt(air)), pos = (k, f) => {
    const t = T.t(f), air = T.air(f), h = top - gy[k], vt = vtOf(k, air), y = gy[k] + dropHeight(t, h, EARTH_G, vt, k === 'h' ? 0.16 : 0); if (k === 'h') return [X.h, y, 0];
    const L = fallTime(h, EARTH_G, vt), s = Math.max(0, Math.min(t, L)), w = air * Math.min(1, s * 1.5), lay = 1 - flop(t, L, 0.16); return [X.f + w * 0.06 * Math.sin(s * 4.1), y - 0.028 * (1 - lay), w * 0.05 * Math.sin(s * 3.1), [(0.8 + w * 0.3 * Math.cos(s * 3.1)) * lay, -0.12 + w * 0.4 * Math.sin(s * 2.2), (0.12 + w * 0.36 * Math.cos(s * 4.1)) * lay]]; };
  const update = (f) => {
    const air = clamp01(T.air(f)), a = pos('h', f), b = pos('f', f); hm.position.set(...a); hm.rotation.set(0.05, 0.35, Math.PI / 2 - 0.1);
    fe.position.set(b[0], b[1], b[2]); fe.rotation.set(...b[3]); needle.rotation.z = mix(2.2, -1.9, air) + 0.02 * Math.sin(f * 0.9);
    for (let i = 0; i < n; i++) {
      const r = Math.sqrt(hsh(i, 1)) * (R - 0.05), th = hsh(i, 2) * TAU + f * 0.004 * (hsh(i, 3) - 0.5); let x = Math.cos(th) * r + 0.02 * Math.sin(f * 0.07 + i), y = y0 + 0.05 + hsh(i, 4) * (H - 0.12) + 0.02 * Math.sin(f * 0.05 + i * 2.3), z = Math.sin(th) * r + 0.02 * Math.cos(f * 0.06 + i * 1.7);
      for (const [q, rad] of [[a, 0.17], [b, 0.2]]) { const dx = x - q[0], dy = y - q[1], dz = z - q[2], d = Math.hypot(dx, dy * 1.5, dz) || 1e-3; if (d < rad) { const m = (rad - d) / d; x += dx * m * 0.8; y += dy * m * 0.6 - 0.02; z += dz * m * 0.8; } }          // khí bị rẽ sang hai bên vật
      const q = Math.hypot(x, z); if (q > R - 0.03) { x *= (R - 0.03) / q; z *= (R - 0.03) / q; } dots.set(i, [x, y, z], [0, 0, 0], hsh(i, 6) < air ? 0.0058 + 0.0028 * hsh(i, 7) : 0.00001);
    }
    dots.done();
  };
  update(0);
  return { g: K.g, noBlob: true, tick: update, anchorAt: (k, f) => { const a = pos('h', f).slice(0, 3), b = pos('f', f).slice(0, 3); return { at: k === 'hammer' ? a : k === 'feather' ? b : k === 'gauge' ? [0.68, 0.22, 0.42] : k === 'top' ? [0, y0 + H + 0.2, 0] : a.map((v, i) => (v + b[i]) / 2), forward: [0, 0, 1] }; } };
}

/** Sách kẹp giữa hai má kẹp trên trụ (hoặc cầm trên tay người: `hands`); tới giờ buông ra, sách và tờ giấy rơi. */
export function bookDrop(ctx, p) {
  const K = kit(ctx), { THREE } = K, T = tracksOf(p, { t: -1 }), h = p.h ?? 1.15, y0 = p.hands ? 0.012 : 0.16, turn = p.hands ? 0 : 0.3, q = K.group();
  if (!p.hands) K.put(K.box(0.72, y0, 0.56, 0.02), K.std('#54483c', { roughness: 0.7, bumpMap: K.grain(3), bumpScale: 0.5 }), K.g, 0, y0 / 2, 0);
  if (!p.hands) for (const s of [-1, 1]) K.put(K.box(0.62, 0.03, 0.05, 0.01), K.std('#33302c'), K.g, 0, -0.0, s * 0.18);
  const cover = K.std('#3f4c6e', { roughness: 0.6 }), pages = K.std('#d9d4c4', { roughness: 0.95 });
  for (const y of [0.004, 0.064]) K.put(K.box(0.44, 0.008, 0.3, 0.003), cover, q, 0, y, 0); K.put(K.box(0.424, 0.052, 0.28, 0.002), pages, q, 0.004, 0.034, 0); const sp = K.put(new THREE.CylinderGeometry(0.034, 0.034, 0.3, 24, 1, false, Math.PI, Math.PI), cover, q, -0.214, 0.034, 0); sp.rotation.x = Math.PI / 2; sp.scale.x = 0.5;
  for (let i = 0; i < 9; i++) K.put(K.box(0.425, 0.0008, 0.281, 0.0003), K.std('#a8a294'), q, 0.004, 0.012 + i * 0.0055, 0); K.put(K.box(0.2, 0.001, 0.02, 0.0004), K.std('#f2a33a'), q, 0.03, 0.069, 0.1);
  const pg = new THREE.PlaneGeometry(0.27, 0.36, 18, 24), P = pg.attributes.position; for (let i = 0; i < P.count; i++) { const x = P.getX(i), y = P.getY(i); P.setZ(i, 0.0025 * Math.sin(x * 15 + 1) + 0.012 * Math.pow(Math.abs(x) / 0.135, 6) + 0.01 * Math.pow(Math.abs(y) / 0.18, 8)); } pg.computeVertexNormals();
  const [c, g] = cv(512, 680); g.fillStyle = '#f2efe6'; g.fillRect(0, 0, 512, 680); g.strokeStyle = 'rgba(120,140,190,0.5)'; g.lineWidth = 2; for (let y = 60; y < 660; y += 30) { g.beginPath(); g.moveTo(30, y); g.lineTo(482, y); g.stroke(); }
  const sheet = K.put(pg, K.std('#ffffff', { map: texOf(ctx, c), side: THREE.DoubleSide }), q, 0.0, 0.0735, 0); sheet.rotation.x = -Math.PI / 2; sheet.rotation.z = Math.PI / 2 - 0.12;
  const steel = K.std('#8d929b', { roughness: 0.3, metalness: 0.8, envMapIntensity: 1.1 }), dark = K.std('#30333a', { roughness: 0.5, metalness: 0.4 }), rub = K.std('#23262d', { roughness: 0.9 }), rig = K.group(), man = p.hands ? bookHolder(ctx, K, { y: y0 + h, half: 0.22 }) : null; rig.rotation.y = 0.3;
  const jaws = (p.hands ? [] : [-1, 1]).map((s) => { K.rod([s * 0.5, 0, -0.02], [s * 0.5, y0 + h + 0.2, -0.02], 0.016, steel, rig); K.put(new THREE.CylinderGeometry(0.075, 0.085, 0.03, 40), dark, rig, s * 0.5, 0.0, -0.02); K.put(K.box(0.07, 0.07, 0.07, 0.01), dark, rig, s * 0.5, y0 + h + 0.036, -0.02); const j = K.group(rig, 0, y0 + h + 0.036, -0.02); K.rod([s * 0.5, 0, 0], [s * 0.262, 0, 0], 0.011, steel, j); K.put(K.box(0.018, 0.052, 0.13, 0.006), dark, j, s * 0.254, 0, 0); K.put(K.box(0.008, 0.046, 0.12, 0.003), rub, j, s * 0.241, 0, 0); return { j, s }; });
  const y = (f) => y0 + dropHeight(T.t(f), h, EARTH_G);
  const update = (f) => { const o = clamp01(T.t(f) / 0.045); q.position.y = y(f); q.rotation.y = turn; if (man) man.set(clamp01(T.t(f) / 0.12), clamp01(T.t(f) / 0.4)); for (const { j, s } of jaws) j.position.x = s * 0.075 * o * (2 - o); };
  update(0);
  return { g: K.g, noBlob: true, tick: update, anchorAt: (_, f) => ({ at: [0, y(f) + 0.05, 0], forward: [0, 0, 1] }) };
}
