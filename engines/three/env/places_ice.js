// Phông sân băng trong nhà (tuần 05/01/2027): mặt băng có vết lưỡi trượt và vạch sơn, rào kính, khán đài, giàn đèn, người trượt vòng quanh.
import { crowd, loopPath, stands } from './crowd.js';
import { TAU } from './kit.js';

export function rink(E, { dur, cfg }) {
  const { THREE, hsh } = E, K = cfg.colors, HX = 15, ZB = -13, ZF = 11, RC = 6, live = [];
  // mặt băng: nền xanh trắng, đường lưỡi trượt cong, vạch sơn nằm dưới băng
  E.ground({ R: 60, tile: 12, rough: 0.2, env: 1.05, paint: (g, s) => { E.speck(g, s, K.ice, 7, 16000, 0.05, 3); g.lineCap = 'round'; for (let i = 0; i < 340; i++) { const x = hsh(i, 1) * s, y = hsh(i, 2) * s, r = s * (0.05 + 0.3 * hsh(i, 3)), a = hsh(i, 4) * TAU; g.strokeStyle = i % 3 ? 'rgba(255,255,255,0.3)' : 'rgba(84,108,140,0.2)'; g.lineWidth = 0.8 + hsh(i, 6) * 1.4; g.beginPath(); g.arc(x, y, r, a, a + 0.3 + hsh(i, 5) * 1.1); g.stroke(); } } });
  const flat = (w, d, c, x, z, r = 0) => E.add('satin', E.box(w, 0.004, d), c, [x, 0.003, z], [0, r, 0]); flat(0.3, ZF - ZB, K.blue, -7.2, (ZF + ZB) / 2); flat(0.3, ZF - ZB, K.blue, 7.2, (ZF + ZB) / 2); flat(0.3, ZF - ZB, K.red, 0, (ZF + ZB) / 2);
  { const g = new THREE.RingGeometry(4.3, 4.4, 128); g.rotateX(-Math.PI / 2); E.add('satin', g, K.blue, [0, 0.005, -1]); }
  // rào quanh sân: góc bo tròn, chân rào vàng, tay vịn, kính phía trên
  const pts = []; const arc = (cx, cz, a0) => { for (let i = 0; i <= 8; i++) { const a = a0 + i / 8 * Math.PI / 2; pts.push([cx + Math.cos(a) * RC, cz + Math.sin(a) * RC]); } }; arc(HX - RC, ZF - RC, 0); arc(-HX + RC, ZF - RC, Math.PI / 2); arc(-HX + RC, ZB + RC, Math.PI); arc(HX - RC, ZB + RC, Math.PI * 1.5); pts.push(pts[0]);
  for (let i = 1; i < pts.length; i++) {
    const [ax, az] = pts[i - 1], [bx, bz] = pts[i], L = Math.hypot(bx - ax, bz - az), mx = (ax + bx) / 2, mz = (az + bz) / 2, r = Math.atan2(-(bz - az), bx - ax); if (L < 0.01 || (mz > 4 && Math.abs(mx) < 13)) continue;         // chừa mặt trước cho máy quay
    E.add('satin', E.box(L + 0.03, 1.05, 0.1), K.board, [mx, 0.56, mz], [0, r, 0]); E.add('satin', E.box(L + 0.03, 0.2, 0.115), K.kick, [mx, 0.1, mz], [0, r, 0]); E.add('satin', E.box(L + 0.03, 0.05, 0.16), K.rail, [mx, 1.1, mz], [0, r, 0]); E.add('glass', E.box(L, 1.3, 0.02), '#cfe0f5', [mx, 1.78, mz], [0, r, 0]);
    const n = Math.max(1, Math.round(L / 2.4)); for (let k = 0; k < n; k++) { const u = (k + 0.5) / n, x = ax + (bx - ax) * u, z = az + (bz - az) * u; E.add('metal', E.box(0.04, 1.32, 0.05), '#9aa3b0', [x, 1.78, z], [0, r, 0]); if (L > 3) { const c = K.panels[(k + i) % K.panels.length]; E.add('satin', E.box(2.0, 0.6, 0.02), c, [x + Math.sin(r) * 0.06, 0.62, z + Math.cos(r) * 0.06], [0, r, 0]); E.add('satin', E.box(1.2, 0.07, 0.024), K.board, [x + Math.sin(r) * 0.065, 0.62, z + Math.cos(r) * 0.065], [0, r, 0]); } }
  }
  // khán đài sau rào và hai đầu hồi
  const seats = [], rows = cfg.rows ?? 9; for (let r = 0; r < rows; r++) { const z = ZB - 1.7 - r * 0.85, y = 0.7 + r * 0.42; E.add('matte', E.box(40, y, 0.85), K.stand[r % 2], [0, y / 2, z]); for (let k = 0; k < 54; k++) if (k % 14 && hsh(k + r * 61, 5) < 0.82) seats.push({ x: -19.8 + k * 0.74, y, z, a: 0 }); }
  for (const s of [-1, 1]) for (let r = 0; r < 6; r++) { const x = s * (HX + 1.7 + r * 0.85), y = 0.7 + r * 0.42; E.add('matte', E.box(0.85, y, 22), K.stand[r % 2], [x, y / 2, -2]); for (let k = 0; k < 28; k++) if (k % 9 && hsh(k + r * 47 + s, 8) < 0.78) seats.push({ x, y, z: -12 + k * 0.74, a: -s * Math.PI / 2 }); }
  live.push(stands(E, seats, { shirts: K.fans, excite: 0.12 }));
  // mái: tường, vì kèo, dàn đèn dài, cờ hiệu trơn, đồng hồ treo giữa
  const back = ZB - 1.7 - rows * 0.85 - 0.4; E.add('matte', E.box(52, 13, 0.3), K.wall, [0, 6.5, back]); for (const s of [-1, 1]) E.add('matte', E.box(0.3, 13, 40), K.wall, [s * 25, 6.5, -4]); E.add('matte', E.box(52, 0.2, 40), K.roof, [0, 11.4, -4]);
  for (let i = 0; i < 7; i++) { const z = 6 - i * 4.4; for (const y of [9.1, 10.5]) E.add('metal', E.box(50, 0.13, 0.13), K.truss, [0, y, z]); for (let k = 0; k < 24; k++) E.add('metal', E.beam([-24 + k * 2, k % 2 ? 9.1 : 10.5, z], [-22 + k * 2, k % 2 ? 10.5 : 9.1, z], 0.04, 6), K.truss); for (const x of [-9, -3, 3, 9]) { E.add('satin', E.box(3.4, 0.14, 0.6), '#23262d', [x, 8.9, z]); E.add('glow', E.box(3.2, 0.03, 0.48), K.lamp, [x, 8.82, z]); } }
  for (let i = 0; i < 11; i++) { const x = -20 + i * 4; E.add('satin', E.box(1.5, 2.3, 0.03), K.panels[i % K.panels.length], [x, 7.2, back + 0.5]); E.add('satin', E.box(1.5, 0.3, 0.04), K.board, [x, 6.5, back + 0.51]); }
  E.add('satin', E.box(3.4, 1.9, 2.2), '#1b1e25', [0, 7.4, -5]); for (const [z, r] of [[-3.87, 0], [-6.13, Math.PI]]) { E.add('glow', E.box(3.0, 1.5, 0.03), '#1d2c4a', [0, 7.4, z], [0, r, 0]); for (const x of [-0.8, 0.8]) E.add('glow', E.box(0.7, 0.7, 0.035), K.kick, [x, 7.45, z]); } E.flush();
  // người trượt vòng quanh nửa sân phía sau vật chính, cùng một chiều; trọng tài và huấn luyện viên đứng sát rào
  const oval = (o) => loopPath(THREE, Array.from({ length: 32 }, (_, i) => { const a = i / 32 * TAU; return [Math.sin(a) * (11.4 - o), -7.6 + Math.cos(a) * (3.7 - o * 0.7)]; })), P = [oval(0), oval(1.1)], list = [...Array.from({ length: cfg.count ?? 9 }, (_, i) => ({ act: 'skate', path: P[i % 2], lap: (i * 0.111 + (i % 3) * 0.02) % 1, v: 2.6 + 0.5 * hsh(i, 3), style: ['bun', 'short', 'long'][i % 3] })), { at: [-5.6, ZB + 0.9], face: 0.3, coat: true, arms: 'clip', hold: 'clip', style: 'short' }, { at: [5.1, ZB + 0.95], face: -0.3, act: 'clap', style: 'long' }, { at: [6.3, ZB + 1.0], face: -0.5, act: 'talk', style: 'cap' }];
  live.push(crowd(E, list, { dur, shadow: { opacity: 0.3 } }).tick, E.motes(60, [[-9, 0.6, -10], [9, 6, 3]], K.lamp, 0.22, 0.012)); return live;
}
