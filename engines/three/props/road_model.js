// Sa bàn đường vòng (D-039): đế tròn có gờ, mặt nhựa có hạt + vệt lốp, vạch sơn, cọc tiêu, máy quay ở tâm. Đơn vị: đơn vị cảnh.
//   {type:'road_ring', r (tâm làn), w (bề rộng làn), pad (đế rộng hơn), cones, trees, lamps, lamp_phase, camera:true}
import { cv, hsh, instanced, mergeGeometries, radialCanvas, speckle, texOf } from '../cinema/kit.js';

const TAU = Math.PI * 2;

function groundMap(ctx, R, r, w) {
  const S = 4096, [c, g] = cv(S, S), k = S / (2 * R), o = S / 2, ring = (rad, width, style, a = 1) => { g.globalAlpha = a; g.strokeStyle = style; g.lineWidth = width * k; g.beginPath(); g.arc(o, o, rad * k, 0, TAU); g.stroke(); };
  g.fillStyle = '#26282d'; g.fillRect(0, 0, S, S); speckle(g, S, S, 3, 60000, 0.09, 4);
  for (let i = 0; i < 260; i++) { const x = hsh(i, 5) * S, y = hsh(i, 6) * S, q = (40 + hsh(i, 7) * 220), gr = g.createRadialGradient(x, y, 0, x, y, q), v = hsh(i, 8) > 0.5 ? '255,250,240' : '0,0,0'; gr.addColorStop(0, `rgba(${v},0.035)`); gr.addColorStop(1, `rgba(${v},0)`); g.fillStyle = gr; g.fillRect(x - q, y - q, q * 2, q * 2); }
  ring(r, w * 1.16, '#1d1f23'); ring(r, w, '#383b42');
  g.save(); g.beginPath(); g.arc(o, o, (r + w / 2) * k, 0, TAU); g.arc(o, o, (r - w / 2) * k, 0, TAU, true); g.clip(); speckle(g, S, S, 21, 90000, 0.16, 3);
  for (const s of [-1, 1]) for (let i = 0; i < 9; i++) ring(r + s * 0.064 + (hsh(i, 31) - 0.5) * 0.05, 0.012 + hsh(i, 32) * 0.02, '#14151a', 0.16);          // vệt lốp mòn
  for (let i = 0; i < 26; i++) { const a = hsh(i, 41) * TAU, l = 0.05 + hsh(i, 42) * 0.22; g.globalAlpha = 0.28; g.strokeStyle = '#17181c'; g.lineWidth = 0.007 * k; g.beginPath(); g.arc(o, o, (r + (hsh(i, 43) - 0.5) * w * 0.8) * k, a, a + l); g.stroke(); }
  g.restore();
  for (const s of [-1, 1]) ring(r + s * w * 0.43, 0.018, '#d9d6cc', 0.72);
  g.globalAlpha = 0.5; g.strokeStyle = '#d9d6cc'; g.lineWidth = 0.02 * k;                                                                                      // vạch đo mỗi 1/46 vòng (5 m)
  for (let i = 0; i < 46; i++) { const a = i / 46 * TAU, l = i % 2 ? 0.05 : 0.1, q = r + w * 0.62; g.beginPath(); g.moveTo(o + Math.cos(a) * q * k, o + Math.sin(a) * q * k); g.lineTo(o + Math.cos(a) * (q + l) * k, o + Math.sin(a) * (q + l) * k); g.stroke(); }
  for (const q of [0.55, 1.1, 1.65]) ring(q, 0.006, '#8b909a', 0.22);
  g.globalAlpha = 1; return c;
}

export function roadRing(ctx, p) {
  const { THREE } = ctx, r = p.r ?? 3, w = p.w ?? 0.46, R = r + (p.pad ?? 0.95), H = p.h ?? 0.14, g = new THREE.Group(); ctx.world.add(g);
  const std = (color, o = {}) => new THREE.MeshStandardMaterial({ color: ctx.C(color), roughness: 0.9, metalness: 0, envMapIntensity: 0.35, ...o });
  const grain = (() => { const [c, q] = cv(512, 512); q.fillStyle = '#808080'; q.fillRect(0, 0, 512, 512); speckle(q, 512, 512, 77, 26000, 0.5, 2); return texOf(ctx, c, 26, 26, false); })();
  const add = (geo, m, cast = false) => { const me = new THREE.Mesh(geo, m); me.receiveShadow = true; me.castShadow = cast; me.userData.noFrame = true; g.add(me); return me; };
  const map = texOf(ctx, groundMap(ctx, R, r, w)); map.anisotropy = 16;
  const top = add(new THREE.CircleGeometry(R, 160), std('#ffffff', { map, bumpMap: grain, bumpScale: 0.6 })); top.rotation.x = -Math.PI / 2; top.position.y = 0.0005; top.rotation.z = 0;
  const side = [[R - 0.02, -H], [R + 0.05, -H], [R + 0.06, -H + 0.02], [R + 0.06, -0.012], [R + 0.045, 0.006], [R + 0.004, 0.008], [R - 0.004, 0.0]].map((q) => new THREE.Vector2(...q));
  add(new THREE.LatheGeometry(side, 180), std('#4a4640', { roughness: 0.62, envMapIntensity: 0.6 }), true);                    // vành đế gỗ sẫm
  for (const s of [-1, 1]) {                                                                                                    // gờ hai bên làn
    const q = r + s * w * 0.56, c = [[q - 0.014, 0], [q - 0.012, 0.014], [q + 0.012, 0.014], [q + 0.014, 0]].map((v) => new THREE.Vector2(...v)); add(new THREE.LatheGeometry(c, 180), std('#6d7077', { roughness: 0.8 }), true);
  }
  const n = p.cones ?? 16;
  if (n) {
    const base = new THREE.BoxGeometry(0.075, 0.008, 0.075); base.translate(0, 0.004, 0); const cone = new THREE.CylinderGeometry(0.008, 0.03, 0.1, 20); cone.translate(0, 0.057, 0);
    const band = new THREE.CylinderGeometry(0.0165, 0.0225, 0.024, 20); band.translate(0, 0.066, 0);
    const at = Array.from({ length: n }, (_, i) => { const a = (i + 0.5) / n * TAU + (hsh(i, 91) - 0.5) * 0.05, q = r + w * 0.62 + 0.2; return [Math.cos(a) * q, 0, Math.sin(a) * q, 0, hsh(i, 92) * 3]; });
    for (const [geo, col] of [[mergeGeometries([base, cone]), '#c9c5ba'], [band, '#5d6b94']]) instanced(ctx, geo, std(col, { roughness: 0.7 }), at, g).userData.noFrame = true;
  }
  const trees = p.trees ?? 18;
  if (trees) {                                                                                                                  // cây mô hình: tán bông xám xanh, thân gỗ
    const Q = Array.from({ length: trees }, (_, i) => { const a = (i + hsh(i, 61) * 0.7) / trees * TAU, q = R - 0.1 - hsh(i, 62) * 0.12, k = 0.5 + hsh(i, 63) * 0.3; return [Math.cos(a) * q, 0, Math.sin(a) * q, 0, hsh(i, 64) * 6, 0, k, k * (0.95 + hsh(i, 65) * 0.35), k]; });
    const puff = Array.from({ length: 11 }, (_, i) => { const a = hsh(i, 71) * TAU, y = 0.12 + hsh(i, 72) * 0.13, q = (0.27 - y) * 0.28 * Math.sqrt(hsh(i, 73) + 0.2), s = new THREE.IcosahedronGeometry(0.034 + hsh(i, 74) * 0.02, 2); s.translate(Math.cos(a) * q, y, Math.sin(a) * q); return s; });
    const trunk = new THREE.CylinderGeometry(0.006, 0.01, 0.13, 10); trunk.translate(0, 0.065, 0);
    instanced(ctx, mergeGeometries(puff), std('#465149', { roughness: 1 }), Q, g).userData.noFrame = true; instanced(ctx, trunk, std('#4b4038'), Q, g).userData.noFrame = true;
  }
  const lamps = p.lamps ?? 6;
  if (lamps) {                                                                                                                  // cột đèn mô hình + vũng sáng ấm dưới chân
    const q = r - w * 0.62 - 0.14, at = Array.from({ length: lamps }, (_, i) => { const a = (i + (p.lamp_phase ?? 0.35)) / lamps * TAU; return [Math.cos(a) * q, 0, Math.sin(a) * q, 0, -a, 0]; });
    const pole = new THREE.CylinderGeometry(0.006, 0.009, 0.52, 12); pole.translate(0, 0.26, 0); const arm = new THREE.CylinderGeometry(0.005, 0.005, 0.2, 10); arm.rotateZ(Math.PI / 2); arm.translate(0.1, 0.52, 0);
    const foot = new THREE.CylinderGeometry(0.02, 0.026, 0.02, 18); foot.translate(0, 0.01, 0); const hood = new THREE.BoxGeometry(0.09, 0.014, 0.034); hood.translate(0.2, 0.522, 0); const bulb = new THREE.BoxGeometry(0.074, 0.006, 0.024); bulb.translate(0.2, 0.511, 0);
    instanced(ctx, mergeGeometries([pole, arm, foot, hood]), std('#33363d', { roughness: 0.45, metalness: 0.4, envMapIntensity: 0.8 }), at, g).userData.noFrame = true;
    instanced(ctx, bulb, std('#fff0d6', { emissive: ctx.C('#ffdca6'), emissiveIntensity: 1.6 }), at, g, false).userData.noFrame = true;
    const pool = new THREE.MeshBasicMaterial({ map: texOf(ctx, radialCanvas('255,214,156', 1.4)), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: false, opacity: 0.16 });
    for (const [x, , z] of at) { const a = Math.atan2(z, x), me = new THREE.Mesh(new THREE.PlaneGeometry(1.15, 1.15), pool); me.rotation.x = -Math.PI / 2; me.position.set(Math.cos(a) * (q + 0.2), 0.004, Math.sin(a) * (q + 0.2)); me.renderOrder = 2; me.userData.ndSkip = me.userData.noFrame = true; g.add(me); }
  }
  if (p.camera !== false) {                                                                                                     // máy quay trên chân ba càng ở tâm vòng
    const t = new THREE.Group(); g.add(t); const dark = std('#1b1d22', { roughness: 0.45, envMapIntensity: 0.9 }), metal = std('#8d929c', { roughness: 0.35, metalness: 0.7, envMapIntensity: 0.9 });
    const put = (geo, m, x, y, z) => { const me = new THREE.Mesh(geo, m); me.position.set(x, y, z); me.castShadow = me.receiveShadow = true; me.userData.noFrame = true; t.add(me); return me; };
    for (let i = 0; i < 3; i++) { const a = i / 3 * TAU + 0.4, leg = put(new THREE.CylinderGeometry(0.006, 0.008, 0.42, 10), metal, Math.cos(a) * 0.075, 0.2, Math.sin(a) * 0.075); leg.rotation.set(-Math.sin(a) * 0.38, 0, Math.cos(a) * 0.38, 'XYZ'); }
    put(new THREE.CylinderGeometry(0.012, 0.012, 0.14, 14), metal, 0, 0.45, 0); put(new THREE.CylinderGeometry(0.04, 0.045, 0.055, 28), dark, 0, 0.54, 0);
    put(new THREE.SphereGeometry(0.038, 28, 18), std('#0c0f15', { roughness: 0.08, envMapIntensity: 1.6 }), 0, 0.572, 0);
  }
  return { g, noBlob: true };
}
