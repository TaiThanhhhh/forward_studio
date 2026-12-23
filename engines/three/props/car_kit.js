// Xe chi tiết cho look minimal-studio (D-039). Dựng bằng mã theo MÉT, mũi xe hướng +x, bánh chạm y = 0; không theo mẫu xe nào.
// Mọi khối cùng chất liệu được ghép thành một lưới: cả vòng 22 xe vẫn nhẹ. Hình dựng một lần, các xe dùng chung.
import { hsh, mergeGeometries, radialCanvas, texOf } from '../cinema/kit.js';

export const CAR = { len: 4.5, wid: 1.8, wheel_r: 0.33, axle: 1.34, track: 0.78 };

function extrude(THREE, shape, w, bevel, seg = 14) {
  const g = new THREE.ExtrudeGeometry(shape, { depth: w - bevel * 2, bevelEnabled: true, bevelSize: bevel * 0.7, bevelThickness: bevel, bevelSegments: 5, curveSegments: seg });
  g.translate(0, 0, -(w - bevel * 2) / 2); return g;
}
const box = (THREE, w, h, d, x, y, z, rz = 0) => { const g = new THREE.BoxGeometry(w, h, d); if (rz) g.rotateZ(rz); g.translate(x, y, z); return g; };
const both = (f) => [1, -1].map(f);

export function carGeometry(THREE) {
  const A = CAR.axle, R = 0.41, b = new THREE.Shape();                    // thân dưới có hai hốc bánh
  b.moveTo(-2.06, 0.27); b.lineTo(-A - R, 0.27); b.absarc(-A, 0.33, R, Math.PI, 0, true); b.lineTo(A - R, 0.27); b.absarc(A, 0.33, R, Math.PI, 0, true); b.lineTo(2.04, 0.27);
  b.quadraticCurveTo(2.2, 0.28, 2.2, 0.46); b.quadraticCurveTo(2.2, 0.68, 2.0, 0.745); b.quadraticCurveTo(1.55, 0.86, 0.98, 0.885); b.lineTo(-1.72, 0.945);
  b.quadraticCurveTo(-2.14, 0.945, -2.18, 0.72); b.quadraticCurveTo(-2.24, 0.3, -2.06, 0.27);
  const gl = new THREE.Shape();                                           // khoang kính
  gl.moveTo(-1.74, 0.9); gl.lineTo(1.0, 0.86); gl.quadraticCurveTo(0.62, 1.2, 0.28, 1.345); gl.quadraticCurveTo(-0.3, 1.43, -0.98, 1.38); gl.quadraticCurveTo(-1.45, 1.28, -1.74, 0.9);
  const rf = new THREE.Shape();                                           // mái sơn nổi trên kính
  rf.moveTo(0.2, 1.355); rf.quadraticCurveTo(-0.3, 1.435, -1.0, 1.385); rf.lineTo(-1.0, 1.425); rf.quadraticCurveTo(-0.3, 1.485, 0.2, 1.395); rf.lineTo(0.2, 1.355);
  const paint = [extrude(THREE, b, 1.78, 0.1), extrude(THREE, rf, 1.4, 0.05),
    ...both((s) => box(THREE, 0.075, 0.52, 0.05, -0.38, 1.13, s * 0.735)),                                                 // cột giữa
    ...both((s) => box(THREE, 0.06, 0.72, 0.05, 0.63, 1.11, s * 0.725, 0.92)), ...both((s) => box(THREE, 0.09, 0.62, 0.05, -1.36, 1.14, s * 0.725, -1.02)),   // cột trước, cột sau
    ...both((s) => { const g = new THREE.SphereGeometry(0.1, 18, 12); g.scale(0.75, 0.72, 1); g.translate(0.72, 0.98, s * 0.99); return g; })];
  const glass = [extrude(THREE, gl, 1.48, 0.1)];
  const trim = [box(THREE, 0.1, 0.13, 1.5, 2.13, 0.33, 0), box(THREE, 0.1, 0.13, 1.5, -2.14, 0.35, 0), box(THREE, 0.03, 0.11, 0.86, 2.195, 0.55, 0),
    ...both((s) => box(THREE, 1.78, 0.07, 0.04, 0, 0.28, s * 0.885)),                                                      // nẹp sườn
    ...both((s) => box(THREE, 0.014, 0.56, 0.012, 0.6, 0.62, s * 0.891)), ...both((s) => box(THREE, 0.014, 0.6, 0.012, -0.4, 0.64, s * 0.891)), ...both((s) => box(THREE, 0.014, 0.3, 0.012, -1.16, 0.8, s * 0.891)),   // khe cửa
    ...both((s) => box(THREE, 0.2, 0.026, 0.03, -0.18, 0.76, s * 0.9)), ...both((s) => box(THREE, 0.2, 0.026, 0.03, -0.98, 0.78, s * 0.9)),   // tay nắm
    box(THREE, 0.012, 0.012, 1.42, 1.02, 0.893, 0), box(THREE, 0.62, 0.012, 0.014, 0.75, 0.9, 0.3, -0.05), box(THREE, 0.62, 0.012, 0.014, 0.75, 0.9, -0.3, -0.05)];   // mép nắp ca-pô, cần gạt
  const lamp = both((s) => { const g = new THREE.SphereGeometry(0.12, 18, 12); g.scale(0.75, 0.52, 1.5); g.translate(2.06, 0.64, s * 0.6); return g; });
  const tail = [...both((s) => box(THREE, 0.06, 0.12, 0.36, -2.175, 0.74, s * 0.62)), box(THREE, 0.04, 0.03, 0.95, -2.19, 0.77, 0), box(THREE, 0.05, 0.03, 0.4, -1.03, 1.4, 0)];
  const plate = [box(THREE, 0.02, 0.11, 0.46, -2.215, 0.55, 0)];
  // bánh: trục z; lốp vai tròn + vành 5 chấu
  const r = CAR.wheel_r, prof = [[r * 0.6, -0.105], [r * 0.9, -0.108], [r, -0.07], [r, 0.07], [r * 0.9, 0.108], [r * 0.6, 0.105]].map((q) => new THREE.Vector2(...q));
  const tyre = new THREE.LatheGeometry(prof, 36); tyre.rotateX(Math.PI / 2);
  const dish = new THREE.CylinderGeometry(r * 0.62, r * 0.62, 0.13, 30); dish.rotateX(Math.PI / 2);
  const lip = new THREE.TorusGeometry(r * 0.61, 0.016, 8, 36), rims = [];
  for (const s of [1, -1]) {
    const l = lip.clone(); l.translate(0, 0, s * 0.092); rims.push(l);
    const hub = new THREE.CylinderGeometry(0.045, 0.052, 0.03, 16); hub.rotateX(Math.PI / 2); hub.translate(0, 0, s * 0.092); rims.push(hub);
    for (let i = 0; i < 5; i++) { const g = new THREE.BoxGeometry(r * 0.56, 0.05, 0.022); g.translate(r * 0.31, 0, s * 0.084); g.rotateZ(i * Math.PI * 2 / 5); rims.push(g); }
  }
  return { paint: mergeGeometries(paint), glass: mergeGeometries(glass), trim: mergeGeometries(trim), lamp: mergeGeometries(lamp), tail: mergeGeometries(tail), plate: mergeGeometries(plate),
    tyre: mergeGeometries([tyre, dish]), rim: mergeGeometries(rims) };
}

const std = (ctx, color, o) => new ctx.THREE.MeshStandardMaterial({ color: ctx.C(color), roughness: 0.6, metalness: 0, envMapIntensity: 0.6, ...o });

/** Vật liệu dùng chung cho mọi xe trong một cảnh (sơn và đèn hậu thì mỗi xe một bản). */
export function carMaterials(ctx) {
  const pool = (rgb) => texOf(ctx, radialCanvas(rgb, 1.2));
  return { glass: std(ctx, '#11151c', { roughness: 0.16, envMapIntensity: 1.25 }), trim: std(ctx, '#15171b', { roughness: 0.7 }), tyre: std(ctx, '#17181b', { roughness: 0.92, envMapIntensity: 0.25 }),
    rim: std(ctx, '#a9adb5', { roughness: 0.34, metalness: 0.75, envMapIntensity: 1.0 }), plate: std(ctx, '#b9bcc2', {}), lamp: std(ctx, '#fff2dc', { emissive: ctx.C('#ffe6bd'), emissiveIntensity: 1.5 }),
    warm: pool('255,226,178'), red: pool('255,70,48') };
}

/** Một xe: {g, paint, set({brake 0..1, roll (m đã đi), lights 0..1})}. */
export function makeCar(ctx, geo, M, { color = 'group_1', seed = 0, pools = true } = {}) {
  const { THREE } = ctx, g = new THREE.Group();
  const paint = std(ctx, color, { roughness: 0.42, envMapIntensity: 0.75 }), tail = std(ctx, '#4a1512', { emissive: ctx.C('#ff3a26'), emissiveIntensity: 0.12, roughness: 0.4 });
  const put = (q, m, cast = true) => { const me = new THREE.Mesh(q, m); me.castShadow = cast; me.receiveShadow = true; g.add(me); return me; };
  put(geo.paint, paint); put(geo.glass, M.glass); put(geo.trim, M.trim); put(geo.lamp, M.lamp, false); put(geo.tail, tail, false); put(geo.plate, M.plate, false);
  const wheels = [[1, 1], [1, -1], [-1, 1], [-1, -1]].map(([sx, sz]) => {
    const w = new THREE.Group(); w.position.set(sx * CAR.axle, CAR.wheel_r, sz * CAR.track); w.rotation.z = hsh(seed * 7 + sx * 3 + sz) * 6.28; g.add(w);
    for (const [q, m] of [[geo.tyre, M.tyre], [geo.rim, M.rim]]) { const me = new THREE.Mesh(q, m); me.castShadow = me.receiveShadow = true; w.add(me); }
    return { w, a0: w.rotation.z };
  });
  const glow = (map, w, d, x) => {                                          // vệt đèn hắt xuống mặt đường
    const m = new THREE.MeshBasicMaterial({ map, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: false, opacity: 0 });
    const me = new THREE.Mesh(new THREE.PlaneGeometry(w, d), m); me.rotation.x = -Math.PI / 2; me.position.set(x, 0.05, 0); me.renderOrder = 3; me.userData.ndSkip = me.userData.noFrame = true; g.add(me); return m;
  };
  const front = pools && glow(M.warm, 4.6, 2.6, 4.0), back = pools && glow(M.red, 3.0, 2.6, -3.1);
  return { g, paint, tail, set: ({ brake = 0, roll = 0, lights = 1 }) => {
    tail.emissiveIntensity = 0.18 + 3.4 * brake; if (back) back.opacity = 0.55 * brake; if (front) front.opacity = 0.17 * lights;
    for (const q of wheels) q.w.rotation.z = q.a0 - roll / CAR.wheel_r;
  } };
}
