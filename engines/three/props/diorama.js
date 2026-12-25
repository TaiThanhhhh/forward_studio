// Đồ nghề chung cho các sa bàn của look minimal-studio (D-041): đế tròn có gờ, bộ đếm theo mốc (`tracks`), tích phân theo frame,
// khớp hai đoạn (tay, chân) và đồ mặc cho người mẫu. Mọi thứ là hàm thuần theo frame: render song song vẫn ra đúng một hình.
import { hsh, radialCanvas, speckle, cv, texOf } from '../cinema/kit.js';
import { ball, hoop, lathe, limb } from './studio_body.js';

export const TAU = Math.PI * 2, clamp01 = (x) => Math.max(0, Math.min(1, x)), mix = (a, b, t) => a + (b - a) * t;

export function kit(ctx, { bare = false } = {}) {
  const { THREE } = ctx, g = new THREE.Group(); ctx.world.add(g);
  const std = (color, o = {}) => new THREE.MeshStandardMaterial({ color: ctx.C(color), roughness: 0.88, metalness: 0, envMapIntensity: 0.4, ...o });
  const put = (geo, mat, par = g, x = 0, y = 0, z = 0, cast = true) => { const me = new THREE.Mesh(geo, mat); me.position.set(x, y, z); me.castShadow = cast; me.receiveShadow = true; par.add(me); return me; };
  const group = (par = g, x = 0, y = 0, z = 0) => { const q = new THREE.Group(); q.position.set(x, y, z); par.add(q); return q; };
  const box = (w, h, d, r = 0.01) => { const s = new THREE.Shape(), a = w / 2 - r, b = h / 2 - r; s.moveTo(-a, -h / 2); s.lineTo(a, -h / 2); s.absarc(a, -b, r, -Math.PI / 2, 0); s.lineTo(w / 2, b); s.absarc(a, b, r, 0, Math.PI / 2); s.lineTo(-a, h / 2); s.absarc(-a, b, r, Math.PI / 2, Math.PI); s.lineTo(-w / 2, -b); s.absarc(-a, -b, r, Math.PI, Math.PI * 1.5);
    const q = new THREE.ExtrudeGeometry(s, { depth: Math.max(0.001, d - r * 1.2), bevelEnabled: true, bevelSize: r * 0.5, bevelThickness: r * 0.6, bevelSegments: 3, curveSegments: 8 }); q.translate(0, 0, -(d - r * 1.2) / 2); return q; };
  const rod = (a, b, r, mat, par = g, r2 = r) => { const A = new THREE.Vector3(...a), B = new THREE.Vector3(...b), me = put(new THREE.CylinderGeometry(r2, r, A.distanceTo(B), 18), mat, par); me.position.copy(A).lerp(B, 0.5); me.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), B.sub(A).normalize()); return me; };
  const tube = (pts, r, mat, par = g, seg = 48) => put(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts.map((q) => new THREE.Vector3(...q))), seg, r, 12), mat, par);
  const grain = (n, s = 512, seed = 41) => { const [c, q] = cv(s, s); q.fillStyle = '#808080'; q.fillRect(0, 0, s, s); speckle(q, s, s, seed, 26000, 0.5, 2); return texOf(ctx, c, n, n, false); };
  /** Mặt đế tan dần ở mép: dùng khi sa bàn nằm thẳng trên đất của phông cảnh. */
  const melt = (from = 0.8) => { const [c, q] = cv(512, 512), r = q.createRadialGradient(256, 256, 256 * from, 256, 256, 255); r.addColorStop(0, '#fff'); r.addColorStop(1, '#000'); q.fillStyle = '#000'; q.fillRect(0, 0, 512, 512); q.fillStyle = r; q.fillRect(0, 0, 512, 512); return { alphaMap: texOf(ctx, c, 1, 1, false), transparent: true, depthWrite: false }; };
  /** Đế tròn (`bare` = không gờ, mép mặt tan dần vào nền đất của phông): mặt vẽ bằng canvas (paint(g2d, S, px mỗi đơn vị)), gờ gỗ sẫm; không tính vào khung hình (noFrame). */
  const plate = (R, paint, { x = 0, y = 0, z = 0, H = 0.14, S = 2048, rim = '#4a4640', bump = 14, bumpScale = 0.6, top = true } = {}) => {
    const q = group(g, x, y, z);
    if (top) {
      const [c, d] = cv(S, S); paint(d, S, S / (2 * R)); const map = texOf(ctx, c); map.anisotropy = 16;
      const me = put(new THREE.CircleGeometry(R, 128), std('#ffffff', { map, bumpMap: grain(bump), bumpScale, ...(bare ? melt() : {}) }), q, 0, 0.0005, 0, false); me.rotation.x = -Math.PI / 2; me.userData.noFrame = true;
    }
    if (bare) return q;
    const side = [[R - 0.02, -H], [R + 0.05, -H], [R + 0.06, -H + 0.02], [R + 0.06, -0.012], [R + 0.045, 0.006], [R + 0.004, 0.008], [R - 0.004, 0]].map((v) => new THREE.Vector2(...v));
    put(new THREE.LatheGeometry(side, 128), std(rim, { roughness: 0.62, envMapIntensity: 0.6 }), q).userData.noFrame = true; return q;
  };
  /** Bụi/khói mềm: n sprite dùng chung một ảnh; trả về mảng để vị trí do nơi gọi đặt. */
  const puffs = (n, rgb = '214,210,202', soft = 1.6, par = g) => { const tex = texOf(ctx, radialCanvas(rgb, soft)); return Array.from({ length: n }, () => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: tex, transparent: true, depthWrite: false, fog: false, opacity: 0 })); s.userData.noFrame = s.userData.ndSkip = true; par.add(s); return s; }); };
  /** Nhiều bản của một hình, cập nhật mỗi frame: set(i, [x,y,z], [rx,ry,rz], tỉ lệ | [sx,sy,sz]); gọi done() cuối frame. */
  const swarm = (geo, mat, n, par = g, noFrame = true) => {
    const im = new THREE.InstancedMesh(geo, mat, n), o = new THREE.Object3D(); im.frustumCulled = false; im.userData.noFrame = noFrame; im.castShadow = false; par.add(im);
    return { im, set: (i, at, rot = [0, 0, 0], s = 1) => { o.position.set(...at); o.rotation.set(...rot); if (Array.isArray(s)) o.scale.set(...s); else o.scale.setScalar(s); o.updateMatrix(); im.setMatrixAt(i, o.matrix); }, done: () => { im.instanceMatrix.needsUpdate = true; } };
  };
  return { THREE, g, std, put, group, box, rod, tube, plate, puffs, swarm, grain, bare, melt };
}

/** Tay với tới `target` (toạ độ trong thân người, gốc như vai): khuỷu gập về phía `pole`. Dài tay của mannequin: 0,26 + 0,31. */
export function armReach(THREE, arm, target, pole, l1 = 0.26, l2 = 0.31) {
  const v = target.clone().sub(arm.sh.position), D = Math.min(l1 + l2 - 1e-3, Math.max(0.09, v.length())), n = v.normalize(), P = new THREE.Vector3(...pole), side = P.addScaledVector(n, -P.dot(n)).normalize(), ac = (x) => Math.acos(Math.max(-1, Math.min(1, x)));
  const a = ac((l1 * l1 + D * D - l2 * l2) / (2 * l1 * D)), up = n.clone().multiplyScalar(Math.cos(a)).addScaledVector(side, Math.sin(a)), Y = up.clone().negate(), Z = n.clone().addScaledVector(up, -n.dot(up)).normalize(), X = new THREE.Vector3().crossVectors(Y, Z);
  arm.sh.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(X, Y, Z)); arm.el.rotation.set(-(Math.PI - ac((l1 * l1 + l2 * l2 - D * D) / (2 * l1 * l2))), 0, 0);
}

const hideAll = (o) => o.children.forEach((c) => { if (c.isMesh) c.visible = false; });
/** Mặc đồ cho người mẫu có sẵn: giữ nguyên khung xương, thay phần vải. kind: 'space' (bộ đồ phi hành gia) | 'jump' (đồ nhảy dù, `color`; `gear: false` = bỏ mũ, dù). */
export function dress(ctx, man, kind, { color = '#5d6b94', trim = '#d8d4c9', gear = true } = {}) {
  const { THREE } = ctx, J = man.joints, K = kit(ctx), cloth = K.std(kind === 'space' ? '#d9d6cc' : color, { roughness: 0.92, bumpMap: K.grain(6, 256, 9), bumpScale: 0.8 });
  const grey = K.std('#8a8d92', { roughness: 0.6, metalness: 0.35 }), dark = K.std('#2b2e34', { roughness: 0.55 }), light = K.std(trim), put = (geo, m, par, x, y, z) => K.put(geo, m, par, x, y, z);
  ctx.world.remove(K.g);
  for (const o of [J.root, J.torso, J.head, J.armL.sh, J.armL.el, J.armR.sh, J.armR.el, J.legL.hip, J.legL.knee, J.legL.foot, J.legR.hip, J.legR.knee, J.legR.foot]) hideAll(o);
  const hideDeep = (o) => o.traverse((c) => { if (c.isMesh) c.visible = false; }), sp = kind === 'space';
  for (const A of [J.armL, J.armR]) A.el.children.forEach((c) => { if (!c.isMesh && sp) hideDeep(c); });
  lathe(ctx, sp ? [[0.02, -0.15], [0.12, -0.13], [0.172, -0.05], [0.168, 0.03], [0.13, 0.09], [0.02, 0.11]] : [[0.015, -0.12], [0.09, -0.105], [0.14, -0.05], [0.138, 0.015], [0.12, 0.05], [0.02, 0.09]], cloth, J.root, { sx: 1.14, sz: 0.86 });
  lathe(ctx, sp ? [[0.02, -0.06], [0.16, -0.04], [0.172, 0.08], [0.178, 0.2], [0.186, 0.31], [0.165, 0.4], [0.1, 0.45], [0.02, 0.46]] : [[0.02, -0.05], [0.138, -0.03], [0.146, 0.08], [0.15, 0.2], [0.16, 0.31], [0.142, 0.4], [0.075, 0.455], [0.05, 0.47]], cloth, J.torso, { sx: 1.14, sz: 0.82, seg: 56 });
  for (const A of [J.armL, J.armR]) {
    const r = sp ? [0.082, 0.066, 0.064, 0.05] : [0.062, 0.05, 0.05, 0.036];
    ball(ctx, r[0] * 1.08, cloth, A.sh, A.side * -0.012, 0, 0); limb(ctx, r[0], r[1], 0.26, cloth, A.sh, 1.04, 0.4); limb(ctx, r[2], r[3], 0.225, cloth, A.el, 1.05, 0.3);
    if (sp) {
      for (const y of [-0.215, -0.235, -0.255]) hoop(ctx, r[1] * 1.02, 0.009, cloth, A.sh, y);
      hoop(ctx, 0.052, 0.008, K.std('#5d6b94'), A.el, -0.205); hoop(ctx, 0.05, 0.007, grey, A.el, -0.226);
      ball(ctx, 0.043, light, A.el, 0, -0.268, 0.004, [0.72, 1.2, 1]); for (let i = 0; i < 4; i++) { const m = put(new THREE.CapsuleGeometry(0.0125, 0.035, 6, 12), light, A.el, -A.side * 0.006, -0.32, 0.032 - i * 0.0215); m.rotation.z = A.side * 0.24; }
      const th = put(new THREE.CapsuleGeometry(0.013, 0.032, 6, 12), light, A.el, -A.side * 0.02, -0.282, 0.046); th.rotation.x = -0.7;
    } else { hoop(ctx, 0.037, 0.005, light, A.el, -0.222); if (gear) put(K.box(0.012, 0.2, 0.05, 0.005), light, A.sh, A.side * 0.052, -0.13, 0); }
  }
  for (const L of [J.legL, J.legR]) {
    limb(ctx, sp ? 0.112 : 0.092, sp ? 0.086 : 0.064, 0.4, cloth, L.hip, 1.03, 0.35); limb(ctx, sp ? 0.086 : 0.063, sp ? 0.075 : 0.05, sp ? 0.33 : 0.355, cloth, L.knee, 1.06, 0.3);
    if (sp) {
      for (const y of [-0.355, -0.38, -0.405]) hoop(ctx, 0.087, 0.01, cloth, L.hip, y);
      hoop(ctx, 0.079, 0.012, grey, L.knee, -0.325); ball(ctx, 0.074, light, L.foot, 0, -0.02, 0.03, [0.86, 0.72, 2]); put(K.box(0.125, 0.035, 0.3, 0.014), dark, L.foot, 0, -0.052, 0.03);
      for (let i = 0; i < 5; i++) put(K.box(0.13, 0.012, 0.022, 0.004), dark, L.foot, 0, -0.064, -0.09 + i * 0.056);
    } else { hoop(ctx, 0.051, 0.006, light, L.knee, -0.35); L.foot.children.forEach((c) => { c.visible = true; }); const sh = K.std('#7a7f8a', { roughness: 0.6 }); ball(ctx, 0.0525, sh, L.foot, 0, -0.026, 0.035, [0.92, 0.8, 2.44]); ball(ctx, 0.047, sh, L.foot, 0, -0.01, -0.036, [0.94, 1.06, 1.14]); if (gear) put(K.box(0.012, 0.34, 0.06, 0.005), light, L.hip, L.side * 0.08, -0.2, 0); }
  }
  const dome = (r, a, m, par, y, z, sq = 1) => { const me = put(new THREE.SphereGeometry(r, 56, 40, 0, TAU, 0, a), m, par, 0, y, z); me.scale.set(1, sq, 1); return me; };
  if (sp) {
    const shell = K.std('#e4e1d7', { roughness: 0.42, envMapIntensity: 0.7 }), gold = K.std('#7a5a26', { roughness: 0.12, metalness: 0.95, envMapIntensity: 1.7 });
    dome(0.178, Math.PI * 0.86, shell, J.head, 0.15, 0, 1.06); const v = put(new THREE.SphereGeometry(0.183, 56, 40, Math.PI * 0.5 - 1.02, 2.04, 1.02, 1.08), gold, J.head, 0, 0.15, 0.004); v.scale.set(1, 1.04, 1); v.rotation.y = 0;
    for (const s of [-1, 1]) { const q = put(new THREE.CylinderGeometry(0.042, 0.042, 0.03, 28), shell, J.head, s * 0.172, 0.155, 0.01); q.rotation.z = Math.PI / 2; }
    hoop(ctx, 0.118, 0.013, grey, J.head, -0.02, 1.1, 1.0);
    put(K.box(0.4, 0.56, 0.19, 0.035), shell, J.torso, 0, 0.23, -0.235); put(K.box(0.37, 0.13, 0.17, 0.03), shell, J.torso, 0, 0.59, -0.225); put(K.box(0.28, 0.006, 0.012, 0.002), dark, J.torso, 0, 0.5, -0.135);
    put(K.box(0.2, 0.13, 0.07, 0.014), shell, J.torso, 0, 0.21, 0.175); for (let i = 0; i < 4; i++) put(new THREE.CylinderGeometry(0.0085, 0.0085, 0.016, 16), i ? grey : K.std('#9fb4ff'), J.torso, -0.066 + i * 0.044, 0.282, 0.17);
    put(K.box(0.075, 0.045, 0.008, 0.004), dark, J.torso, -0.035, 0.215, 0.213);
    for (const [x, col] of [[-0.09, '#5d6b94'], [0.09, '#8a8d92']]) { const h = K.std(col, { roughness: 0.6 }); for (const e of [0, 0.045]) { const m = put(new THREE.TubeGeometry(new THREE.CatmullRomCurve3([[x + Math.sign(x) * e, 0.33, 0.13], [x * 1.9 + Math.sign(x) * e, 0.24, 0.17], [x * 2.35, 0.1, 0.05], [x * 2.1, 0.12, -0.13]].map((q) => new THREE.Vector3(...q))), 40, 0.0115, 10), h, J.torso); m.castShadow = true; } put(new THREE.CylinderGeometry(0.017, 0.017, 0.022, 18), grey, J.torso, x, 0.33, 0.135).rotation.x = Math.PI / 2; }
  } else if (!gear) { const skin = J.head.children[0].material; J.head.children.forEach((c) => { c.visible = true; }); J.torso.children.forEach((c) => { if (c.material === skin) c.visible = true; }); }      // chỉ quần áo dài: đồ nỉ, áo khoác (thấy đầu và cổ; không mũ, không dù)
  else {
    const shell = K.std(trim, { roughness: 0.35, envMapIntensity: 0.8 }), glass = K.std('#1a1d24', { roughness: 0.1, metalness: 0.6, envMapIntensity: 1.6 });
    ball(ctx, 0.064, dark, J.head, 0, 0, 0); lathe(ctx, [[0.066, -0.05], [0.06, 0], [0.066, 0.05], [0.088, 0.085]], dark, J.head, { seg: 40 });       // khăn ống cổ: nối thân với mũ ở mọi góc ngửa đầu
    dome(0.132, Math.PI * 0.8, shell, J.head, 0.165, -0.004, 1.14); const v = put(new THREE.SphereGeometry(0.1355, 48, 32, Math.PI * 0.5 - 1.1, 2.2, 1.08, 0.72), glass, J.head, 0, 0.165, -0.002); v.scale.set(1, 1.14, 1);
    put(new THREE.TorusGeometry(0.1, 0.012, 12, 48), dark, J.head, 0, 0.062, 0.004).rotation.x = Math.PI / 2;
    put(K.box(0.27, 0.42, 0.12, 0.04), dark, J.torso, 0, 0.21, -0.175); put(K.box(0.2, 0.15, 0.03, 0.012), K.std('#3a4252'), J.torso, 0, 0.29, -0.245); put(K.box(0.2, 0.17, 0.03, 0.012), K.std('#3a4252'), J.torso, 0, 0.1, -0.245);      // hộp dù
    for (const s of [-1, 1]) { K.tube([[s * 0.1, 0.42, -0.12], [s * 0.115, 0.42, 0.05], [s * 0.09, 0.28, 0.14], [s * 0.1, 0.08, 0.122], [s * 0.13, -0.02, 0.02]], 0.011, dark, J.torso); K.rod([s * 0.1, 0.2, 0.128], [0, 0.2, 0.142], 0.008, dark, J.torso); }
    const w = put(K.box(0.045, 0.045, 0.02, 0.008), dark, J.armL.el, 0, -0.2, -0.045); put(new THREE.CircleGeometry(0.016, 24), K.std('#f2f1ec', { emissive: ctx.C('#5a5a55') }), w, 0, 0, -0.012).rotation.y = Math.PI;                            // đồng hồ độ cao
  }
}
export { ball, hoop, lathe, limb, hsh };
export { applyGait, DOWNHILL, dropHeight, fallTime, fallen, gait, integral, reach, tracksOf, WALK } from './motion_laws.js';
