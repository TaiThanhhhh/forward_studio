// PHẦN M2 — thân "studio" cho người mẫu có sẵn (props/people.js): cùng khung xương, cùng tên khớp, cùng tư thế; chỉ thay
// hình khối: thân mịn liền nhau, bàn tay năm ngón, mặt gợi khối (không mắt miệng), quần áo và giày tập trung tính (D-039). Đơn vị mét, người cao ~1.75 m.

/** Khối tròn xoay theo biên dạng [[bán kính, y]…], nội suy mượt; sz = bẹt theo chiều sâu. */
export function lathe(ctx, prof, mat, parent, { sx = 1, sz = 1, seg = 40 } = {}) {
  const { THREE } = ctx, curve = new THREE.SplineCurve(prof.map(([r, y]) => new THREE.Vector2(r, y)));
  const pts = curve.getPoints(prof.length * 8).map((p) => new THREE.Vector2(Math.max(0.0005, p.x), p.y));
  const me = ctx.add(new THREE.LatheGeometry(pts, seg), mat, 0, 0, 0, parent); me.scale.set(sx, 1, sz); return me;
}
/** Chi thuôn hai đầu bo tròn, treo xuống từ khớp (y = 0 → −L); mid = độ phồng cơ ở `at`. Biên dạng đi từ dưới lên (mặt ra ngoài). */
export function limb(ctx, r0, r1, L, mat, parent, mid = 1.04, at = 0.35) {
  const arc = (r, y, s) => [10, 35, 62].map((d) => [r * Math.sin(d * Math.PI / 180), y + s * r * Math.cos(d * Math.PI / 180)]);
  const prof = [...arc(r1, -L, -1), [r1, -L], [r1 * 1.03, -L * 0.88], [(r0 + (r1 - r0) * at) * mid, -L * at], [r0, 0], ...arc(r0, 0, 1).reverse()];
  return lathe(ctx, prof, mat, parent, { seg: 32 });
}
export const ball = (ctx, r, mat, parent, x = 0, y = 0, z = 0, sc = [1, 1, 1]) => { const m = ctx.add(new ctx.THREE.SphereGeometry(r, 36, 26), mat, x, y, z, parent); m.scale.set(...sc); return m; };

const std = (ctx, color, o = {}) => new ctx.THREE.MeshStandardMaterial({ color: color.isColor ? color : ctx.C(color), roughness: 0.86, metalness: 0, envMapIntensity: 0.45, ...o });
const KIT = new WeakMap(), look = (ctx, k, d) => (ctx.soul && ctx.soul[k]) || d;      // D-048: màu áo quần, tóc của nhân vật chính theo từng video
/** Quần áo tập trung tính (không logo): áo, quần, giày, tóc — một bộ chất liệu cho mỗi cảnh. */
function outfit(ctx) {
  if (KIT.has(ctx)) return KIT.get(ctx);
  const c = document.createElement('canvas'); c.width = c.height = 64; const g = c.getContext('2d');          // vải dệt: hạt nhỏ, lặp dày
  g.fillStyle = '#808080'; g.fillRect(0, 0, 64, 64); for (let y = 0; y < 64; y += 4) for (let x = 0; x < 64; x += 4) { g.fillStyle = (x + y) / 4 % 2 ? '#8f8f8f' : '#6f6f6f'; g.fillRect(x, y, 4, 4); }
  const weave = new ctx.THREE.CanvasTexture(c); weave.wrapS = weave.wrapT = ctx.THREE.RepeatWrapping; weave.repeat.set(26, 18);
  const K = { shirt: std(ctx, look(ctx, 'shirt', '#4c5568'), { bumpMap: weave, bumpScale: 0.5 }), hem: std(ctx, ctx.soul ? new ctx.THREE.Color(ctx.C(ctx.soul.shirt)).multiplyScalar(0.62) : '#3a4252'), shorts: std(ctx, look(ctx, 'shorts', '#23262d'), { bumpMap: weave, bumpScale: 0.5 }), sock: std(ctx, '#c9c5ba'),
    shoe: std(ctx, look(ctx, 'shoe', '#33383f'), { roughness: 0.6 }), sole: std(ctx, '#d8d4c9', { roughness: 0.7 }), hair: std(ctx, look(ctx, 'hair', '#2b2724'), { roughness: 0.78 }), lace: std(ctx, '#bdb9ae') };
  KIT.set(ctx, K); return K;
}
export const hoop = (ctx, r, t, mat, parent, y, sx = 1, sz = 1) => { const m = ctx.add(new ctx.THREE.TorusGeometry(r, t, 10, 56), mat, 0, y, 0, parent); m.rotation.x = Math.PI / 2; m.scale.set(sx, sz, 1); return m; };

/** Đầu một khối liền: sống mũi, gờ mày, hốc mắt, cằm nặn ngay trên lưới (không mắt miệng); tóc ngắn phồng từ CHÍNH lưới đó nên không hở da. */
function sculptHead(ctx, head, bodyM, hairM) {
  const { THREE } = ctx, V2 = THREE.Vector2, G = (d, w) => Math.exp(-(d / w) * (d / w)), step = (x) => { const t = Math.max(0, Math.min(1, x)); return t * t * (3 - 2 * t); };
  const prof = new THREE.SplineCurve([[0.002, 0.036], [0.044, 0.046], [0.068, 0.085], [0.086, 0.145], [0.091, 0.195], [0.078, 0.25], [0.045, 0.283], [0.002, 0.294]].map((q) => new V2(...q))).getPoints(110);
  prof.forEach((q) => { q.x = Math.max(0.0005, q.x); });
  if (ctx.soul) prof.forEach((q) => { q.x *= 1 + 0.13 * step((q.y - 0.045) / 0.06); });       // mặt tròn, má đầy hơn
  const make = (fn, mat) => {
    const geo = new THREE.LatheGeometry(prof, 144), P = geo.attributes.position, N = geo.attributes.normal;
    for (let i = 0; i < P.count; i++) { const v = [P.getX(i), P.getY(i), P.getZ(i) * 1.14], n = [N.getX(i), N.getY(i), N.getZ(i)]; fn(v, n); P.setXYZ(i, ...v); }
    geo.computeVertexNormals();
    const A = geo.attributes.normal, row = prof.length, last = 144 * row;                          // khép mối nối 0°/360° cho khỏi thấy vết
    for (let j = 0; j < row; j++) { const x = A.getX(j) + A.getX(last + j), y = A.getY(j) + A.getY(last + j), z = A.getZ(j) + A.getZ(last + j), l = Math.hypot(x, y, z) || 1; A.setXYZ(j, x / l, y / l, z / l); A.setXYZ(last + j, x / l, y / l, z / l); }
    return ctx.add(geo, mat, 0, 0, 0, head);
  };
  make((v) => {
    if (v[2] <= 0) return;
    const [x, y] = v, ax = Math.abs(x), front = step(v[2] / 0.05);
    v[2] += front * (0.017 * G(x, 0.0115) * G(y - 0.14, 0.016) + 0.009 * G(x, 0.009) * G(y - 0.163, 0.02) + 0.0045 * G(ax - 0.026, 0.026) * G(y - 0.19, 0.011)
      - 0.0085 * G(ax - 0.033, 0.017) * G(y - 0.168, 0.0125) + 0.006 * G(x, 0.024) * G(y - 0.07, 0.014) - 0.0035 * G(x, 0.03) * G(y - 0.092, 0.009) + 0.0025 * G(x, 0.02) * G(y - 0.108, 0.008));
  }, bodyM);
  make((v, n) => {
    const line = 0.232 - 0.118 * step((0.075 - v[2]) / 0.13) + 0.012 * G(Math.abs(v[0]) - 0.06, 0.02), k = step((v[1] - line) / 0.012), o = -0.012 + 0.0205 * k + (ctx.soul ? k * (0.005 * step((v[1] - 0.2) / 0.06) + 0.0022 * Math.sin(Math.atan2(v[0], v[2]) * 26 + v[1] * 90) + 0.0016 * Math.sin(v[0] * 210 + v[2] * 150)) : 0);
    for (let q = 0; q < 3; q++) v[q] += n[q] * o;
  }, hairM);
  for (const s of [-1, 1]) ball(ctx, 0.021, bodyM, head, s * (ctx.soul ? 0.0995 : 0.0885), 0.155, -0.004, [0.42, 1.3, 0.82]);
}

export function studioTrunk(ctx, { root, torso, head, bodyM }) {
  const S = { sx: 1.16, sz: 0.76, seg: 56 }, K = outfit(ctx);
  lathe(ctx, [[0.015, -0.118], [0.084, -0.104], [0.134, -0.05], [0.132, 0.015], [0.115, 0.05], [0.08, 0.08], [0.02, 0.09]], K.shorts, root, S);                  // quần liền eo
  hoop(ctx, 0.137, 0.004, K.hem, root, -0.012, S.sx, S.sz);                                                                                                       // cạp quần
  lathe(ctx, [[0.128, -0.02], [0.141, -0.025], [0.136, 0.06], [0.131, 0.16], [0.145, 0.27], [0.152, 0.34], [0.127, 0.415], [0.082, 0.45], [0.058, 0.462]], K.shirt, torso, S);
  hoop(ctx, 0.1405, 0.0045, K.hem, torso, -0.023, S.sx, S.sz);                                                                                                       // gấu áo
  hoop(ctx, 0.061, 0.0075, K.hem, torso, 0.461, S.sx, S.sz * 1.18);                                                                                               // cổ áo
  lathe(ctx, ctx.soul ? [[0.082, 0.412], [0.06, 0.442], [0.05, 0.47], [0.049, 0.545]] : [[0.07, 0.43], [0.052, 0.47], [0.046, 0.51], [0.045, 0.57]], bodyM, torso, { sx: 1.05, sz: 0.98, seg: 40 });
  for (const s of [-1, 1]) ball(ctx, 0.072, K.shirt, torso, s * 0.135, 0.378, 0, [1.14, 0.78, 0.9]);
  sculptHead(ctx, head, bodyM, K.hair);
}
export function studioArm(ctx, { sh, el, side, bodyM }) {
  const K = outfit(ctx);
  ball(ctx, 0.061, K.shirt, sh, side * -0.014, 0.0, 0);
  limb(ctx, 0.05, 0.038, 0.26, bodyM, sh, 1.08, 0.4);
  lathe(ctx, [[0.05, -0.128], [0.0565, -0.126], [0.059, -0.07], [0.0575, 0.0], [0.04, 0.045]], K.shirt, sh, { seg: 36 }); hoop(ctx, 0.0555, 0.005, K.hem, sh, -0.125);   // tay áo + viền
  limb(ctx, 0.039, 0.026, 0.235, bodyM, el, 1.1, 0.28);
  const hand = ctx.group(el, 0, -0.262, 0.004);
  ball(ctx, 0.03, bodyM, hand, 0, -0.018, 0, [0.52, 1.25, 1.02]);
  for (let i = 0; i < 4; i++) {                                                                    // bốn ngón, hai đốt, hơi cong tự nhiên
    const z = 0.0215 - i * 0.0142, L = [0.026, 0.029, 0.027, 0.021][i], f = ctx.group(hand, 0, -0.048, z); f.rotation.set(0, 0, -side * 0.14);
    limb(ctx, 0.0074, 0.0068, L, bodyM, f, 1, 0.5); const q = ctx.group(f, 0, -L, 0); q.rotation.z = -side * 0.32; limb(ctx, 0.0068, 0.0055, L * 0.86, bodyM, q, 1, 0.5);
  }
  const th = ctx.group(hand, -side * 0.004, -0.002, 0.026); th.rotation.x = -0.62; limb(ctx, 0.0088, 0.0076, 0.025, bodyM, th, 1.05, 0.4); const t2 = ctx.group(th, 0, -0.025, 0); t2.rotation.x = 0.3; limb(ctx, 0.0076, 0.006, 0.02, bodyM, t2, 1, 0.5);
}
export function studioLeg(ctx, { hip, knee, foot, side, bodyM }) {
  const K = outfit(ctx);
  limb(ctx, 0.082, 0.05, 0.4, bodyM, hip, 1.03, 0.35);
  lathe(ctx, [[0.07, -0.232], [0.0835, -0.23], [0.0885, -0.12], [0.0925, -0.02], [0.0915, 0.025], [0.077, 0.066], [0.045, 0.09], [0.004, 0.1]], K.shorts, hip, { seg: 40 }); hoop(ctx, 0.0822, 0.0055, K.hem, hip, -0.228);   // ống quần
  ball(ctx, 0.032, bodyM, knee, 0, 0.0, 0.026, [1, 1.12, 0.72]);                                    // xương bánh chè
  limb(ctx, 0.051, 0.033, 0.375, bodyM, knee, 1.13, 0.3);
  ball(ctx, 0.04, bodyM, knee, 0, -0.115, -0.02, [0.86, 1.9, 0.72]);                                // bắp chân
  lathe(ctx, [[0.03, -0.38], [0.0375, -0.35], [0.0385, -0.29], [0.037, -0.268]], K.sock, knee, { seg: 32 }); hoop(ctx, 0.0375, 0.0042, K.sock, knee, -0.27);
  // giày: thân, mũi, gót, đế, dây
  ball(ctx, 0.05, K.shoe, foot, side * 0.003, -0.028, 0.035, [0.9, 0.78, 2.42]); ball(ctx, 0.044, K.shoe, foot, 0, -0.012, -0.036, [0.92, 1.05, 1.12]); hoop(ctx, 0.0355, 0.0055, K.hem, foot, 0.022, 1, 1.1).position.z = -0.03;
  const { THREE } = ctx, sp = new THREE.Shape(); sp.absellipse(0, 0, 0.0475, 0.128, 0, Math.PI * 2); const sg = new THREE.ExtrudeGeometry(sp, { depth: 0.017, bevelEnabled: true, bevelSize: 0.003, bevelThickness: 0.003, bevelSegments: 3, curveSegments: 40 });
  const sole = ctx.add(sg, K.sole, side * 0.003, -0.03, 0.03, foot); sole.rotation.x = Math.PI / 2;
  for (let i = 0; i < 4; i++) { const l = ctx.add(new THREE.CapsuleGeometry(0.0028, 0.034, 4, 8), K.lace, 0, 0.0105 - i * 0.0034, 0.03 + i * 0.017, foot); l.rotation.z = Math.PI / 2; l.rotation.y = i % 2 ? 0.16 : -0.16; }
}

/** Tư thế thêm cho look này; `d` = tiến độ 0..1 (khoá `value`). Góc nằm trong tầm khớp thật (config/minimal_studio.json → joints). */
export const STUDIO_POSES = {
  // đẩy tạ: 0 = khuỵu gối, tạ kê cổ → 1 = duỗi hết người, tay thẳng theo hướng đẩy
  throw: (J, d) => {
    J.root.position.y = 0.80 + 0.08 * d; J.torso.rotation.set(-0.16 + 0.1 * d, -0.95 + 1.3 * d, 0); J.head.rotation.set(-0.12 - 0.12 * d, 0.55 - 0.7 * d, 0);
    J.armR.sh.rotation.set(-0.75 - 1.5 * d, 0, 0.62 - 0.5 * d); J.armR.el.rotation.x = -2.35 + 2.25 * d;
    J.armL.sh.rotation.set(-1.25 + 1.0 * d, 0, -0.5 - 0.35 * d); J.armL.el.rotation.x = -0.35 - 0.75 * d;
    J.legR.hip.rotation.x = -0.25 + 0.55 * d; J.legR.knee.rotation.x = 0.95 - 0.75 * d; J.legL.hip.rotation.x = -0.55 + 0.22 * d; J.legL.knee.rotation.x = 0.55 - 0.5 * d;
  },
  // đứng cầm hai vật chìa ra trước (0 = vừa thả tay, 1 = đang giữ)
  hold_out: (J, d) => {
    J.torso.rotation.x = 0.06; J.head.rotation.x = 0.2;
    for (const A of [J.armL, J.armR]) { A.sh.rotation.set(-0.72, 0, A.side * (0.34 + 0.12 * (1 - d))); A.el.rotation.x = -0.86; }
    for (const L of [J.legL, J.legR]) { L.hip.rotation.set(-0.06, 0, L.side * 0.09); L.knee.rotation.x = 0.1; }
  },
  // rơi tự do: 0 = úp bụng dang tay chân, 1 = cắm đầu khép người (thân xoay quanh hông)
  freefall: (J, d) => {
    const k = 1 - d; J.root.rotation.x = Math.PI / 2 * (1 + d); J.torso.rotation.x = -0.24 * k; J.head.rotation.x = -0.5 * k - 0.1;
    for (const A of [J.armL, J.armR]) { A.sh.rotation.set(-0.35 * k, 0, A.side * (0.1 + 1.5 * k)); A.el.rotation.set(-1.25 * k - 0.05, 0, 0); }
    for (const L of [J.legL, J.legR]) { L.hip.rotation.set(0.22 * k, 0, L.side * (0.05 + 0.33 * k)); L.knee.rotation.x = 0.95 * k + 0.05; L.foot.rotation.x = 0.95; }
  },
  kick: (J, d) => {
    J.torso.rotation.set(-0.08 - 0.12 * d, 0.25 - 0.4 * d, 0); J.armL.sh.rotation.set(-0.5 - 0.5 * d, 0, -0.9); J.armR.sh.rotation.set(0.5 - 0.2 * d, 0, 0.75);
    J.legR.hip.rotation.x = 0.75 - 1.85 * d; J.legR.knee.rotation.x = 1.35 - 1.2 * d; J.legL.hip.rotation.x = -0.12; J.legL.knee.rotation.x = 0.28;
  },
  sit: (J) => {
    J.root.position.y = 0.5; J.torso.rotation.x = -0.06;
    for (const L of [J.legL, J.legR]) { L.hip.rotation.x = -1.42; L.knee.rotation.x = 1.4; }
    for (const A of [J.armL, J.armR]) { A.sh.rotation.x = -0.75; A.el.rotation.x = -0.7; }
  },
};

/** Chuyển tư thế mượt: trộn góc khớp giữa tư thế cũ và mới trong `n` frame quanh khoá đổi (hàm thuần theo frame). */
export function blendPoses(J, poseInto, keys, f, n) {
  let i = keys.length - 1; while (i > 0 && keys[i].f > f) i--;
  const cur = keys[i], prev = i > 0 ? keys[i - 1] : null, t = prev ? Math.min(1, (f - cur.f) / n) : 1;
  if (!prev || t >= 1) { poseInto(cur.pose, cur.f); return; }
  const nodes = [J.root, J.torso, J.head, J.armL.sh, J.armL.el, J.armR.sh, J.armR.el, J.legL.hip, J.legL.knee, J.legL.foot, J.legR.hip, J.legR.knee, J.legR.foot], e = t * t * (3 - 2 * t);
  poseInto(prev.pose, prev.f); const q = nodes.map((o) => o.quaternion.clone()), at = J.root.position.clone();
  poseInto(cur.pose, cur.f); nodes.forEach((o, k) => { const to = o.quaternion.clone(); o.quaternion.copy(q[k]).slerp(to, e); }); J.root.position.lerpVectors(at, J.root.position.clone(), e);
}
