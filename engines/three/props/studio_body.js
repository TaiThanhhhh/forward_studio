// PHẦN M2 — thân "studio" cho người mẫu có sẵn (props/people.js): cùng khung xương, cùng tên khớp, cùng tư thế; chỉ thay
// hình khối thành bề mặt mịn liền nhau, đầu không mặt, không sọc màu. Đơn vị mét, người cao ~1.75 m.

/** Khối tròn xoay theo biên dạng [[bán kính, y]…], nội suy mượt; sz = bẹt theo chiều sâu. */
function lathe(ctx, prof, mat, parent, { sx = 1, sz = 1, seg = 40 } = {}) {
  const { THREE } = ctx, curve = new THREE.SplineCurve(prof.map(([r, y]) => new THREE.Vector2(r, y)));
  const pts = curve.getPoints(prof.length * 8).map((p) => new THREE.Vector2(Math.max(0.0005, p.x), p.y));
  const me = ctx.add(new THREE.LatheGeometry(pts, seg), mat, 0, 0, 0, parent); me.scale.set(sx, 1, sz); return me;
}
/** Chi thuôn hai đầu bo tròn, treo xuống từ khớp (y = 0 → −L); mid = độ phồng cơ ở `at`. Biên dạng đi từ dưới lên (mặt ra ngoài). */
function limb(ctx, r0, r1, L, mat, parent, mid = 1.04, at = 0.35) {
  const arc = (r, y, s) => [10, 35, 62].map((d) => [r * Math.sin(d * Math.PI / 180), y + s * r * Math.cos(d * Math.PI / 180)]);
  const prof = [...arc(r1, -L, -1), [r1, -L], [r1 * 1.03, -L * 0.88], [(r0 + (r1 - r0) * at) * mid, -L * at], [r0, 0], ...arc(r0, 0, 1).reverse()];
  return lathe(ctx, prof, mat, parent, { seg: 32 });
}
const ball = (ctx, r, mat, parent, x = 0, y = 0, z = 0, sc = [1, 1, 1]) => { const m = ctx.add(new ctx.THREE.SphereGeometry(r, 36, 26), mat, x, y, z, parent); m.scale.set(...sc); return m; };

export function studioTrunk(ctx, { root, torso, head, bodyM, torsoM }) {
  const S = { sx: 1.16, sz: 0.76, seg: 56 };
  lathe(ctx, [[0.015, -0.115], [0.08, -0.1], [0.128, -0.045], [0.132, 0.02], [0.121, 0.09], [0.1, 0.15], [0.04, 0.18]], bodyM, root, S);                  // hông liền eo
  lathe(ctx, [[0.02, 0.0], [0.09, 0.02], [0.117, 0.08], [0.122, 0.16], [0.14, 0.27], [0.147, 0.34], [0.122, 0.415], [0.066, 0.455], [0.047, 0.49], [0.044, 0.57]], torsoM, torso, S);
  for (const s of [-1, 1]) ball(ctx, 0.072, torsoM, torso, s * 0.135, 0.378, 0, [1.12, 0.74, 0.86]);   // cơ thang nối cổ ra vai
  lathe(ctx, [[0.012, 0.036], [0.044, 0.046], [0.068, 0.085], [0.086, 0.145], [0.091, 0.195], [0.078, 0.25], [0.045, 0.283], [0.01, 0.294]], bodyM, head, { sx: 1, sz: 1.14, seg: 48 });   // đầu không mặt
}
export function studioArm(ctx, { sh, el, side, bodyM }) {
  ball(ctx, 0.058, bodyM, sh, side * -0.014, 0.0, 0);
  limb(ctx, 0.05, 0.038, 0.26, bodyM, sh, 1.08, 0.4);
  limb(ctx, 0.039, 0.026, 0.235, bodyM, el, 1.1, 0.28);
  ball(ctx, 0.036, bodyM, el, 0, -0.285, 0.004, [0.62, 1.35, 0.95]);                           // bàn tay khép
  ball(ctx, 0.0135, bodyM, el, -side * 0.004, -0.268, 0.036, [0.9, 2.0, 1]).rotation.x = -0.5;  // ngón cái
}
export function studioLeg(ctx, { hip, knee, foot, side, bodyM }) {
  limb(ctx, 0.082, 0.05, 0.4, bodyM, hip, 1.03, 0.35);
  limb(ctx, 0.051, 0.033, 0.375, bodyM, knee, 1.13, 0.3);
  ball(ctx, 0.05, bodyM, foot, side * 0.003, -0.048, 0.035, [0.86, 0.62, 2.45]);
  ball(ctx, 0.04, bodyM, foot, 0, -0.022, -0.035, [0.86, 1.05, 1.15]);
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
  if (!prev || t >= 1) { poseInto(cur.pose); return; }
  const nodes = [J.root, J.torso, J.head, J.armL.sh, J.armL.el, J.armR.sh, J.armR.el, J.legL.hip, J.legL.knee, J.legR.hip, J.legR.knee], e = t * t * (3 - 2 * t);
  poseInto(prev.pose); const q = nodes.map((o) => o.quaternion.clone()), y = J.root.position.y;
  poseInto(cur.pose); nodes.forEach((o, k) => { const to = o.quaternion.clone(); o.quaternion.copy(q[k]).slerp(to, e); }); J.root.position.y = y + (J.root.position.y - y) * e;
}
