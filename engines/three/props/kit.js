// Mảnh dùng chung của prop — tách từ engines/three/props.js (PHẦN F2); props.js vẫn là cửa vào và re-export.


export const ring = (ctx, r, tube, parent, y, m = 'white') => {
  const me = ctx.add(new ctx.THREE.TorusGeometry(r, tube, 10, 64), m, 0, y, 0, parent); me.rotation.x = Math.PI / 2; return me;
};
export const rod = (ctx, a, b, r, m, parent) => {
  const { THREE } = ctx, A = new THREE.Vector3(...a), B = new THREE.Vector3(...b), L = A.distanceTo(B);
  const me = ctx.add(new THREE.CylinderGeometry(r, r, L, 12), m, 0, 0, 0, parent);
  me.position.copy(A).add(B).multiplyScalar(0.5); me.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), B.clone().sub(A).normalize());
  return me;
};

// ===========================================================================
// NHÂN VẬT 3D KHỚP NỐI (mannequin / human3d / runner3d / lifter3d)
// ===========================================================================

export const ARM_3D = {
  hang: [0.08, 0, 0.08, 0.12],
  hip: [0.35, 0, 0.55, 0.9],
  wave: [-2.4, 0, -0.45, 0.6],
  up: [-2.85, 0, -0.15, 0.1],
  point: [-1.45, 0, 0, 0.05],
  hold: [-0.95, 0, 0.15, 1.1],
  shrug: [0.25, 0, 0.45, 1.65],
  cheer: [-2.55, 0, -0.38, 0.35],
  think: [-0.85, -0.25, 0.15, 1.85],
  present: [-1.05, 0.2, -0.25, 0.55],
};

// ===========================================================================
// HỆ HẠT / HIỆU ỨNG VẬT LÝ 3D (fx3d: steam, smoke, sparks, burst, splash, bubbles, shockwave, fire)
// ===========================================================================

// Vòng 28 (WP-5): trường lực curl noise tất định (ý tưởng từ iart-ai/webgl-animation-skills/particle-system, MIT,
// SHA e4430a8537db — viết lại thuần toán theo hạt giống, hoàn toàn tất định) cho hạt cận cảnh (dust_motes, strands, air_jet, debris, drip).
export function _hash01(i, s = 1) {
  const x = Math.sin(i * 127.1 + s * 311.7) * 43758.5453123;
  return x - Math.floor(x);
}
export function _pot3(x, y, z, s) {
  const p0 = Math.sin(x * 1.37 + s * 1.1) * Math.cos(y * 1.13 - z * 0.91) + 0.5 * Math.sin(z * 2.11 + x * 1.73 - s);
  const p1 = Math.cos(y * 1.49 + s * 2.3) * Math.sin(z * 1.27 + x * 0.83) + 0.5 * Math.cos(x * 2.03 - y * 1.61 + s);
  const p2 = Math.sin(z * 1.31 - s * 1.7) * Math.cos(x * 1.19 + y * 0.97) + 0.5 * Math.sin(y * 2.17 + z * 1.53 - s);
  return [p0, p1, p2];
}
export const HAS_DOM = typeof document !== 'undefined';
export const hsh = (i, s = 1) => { const x = Math.sin(i * 127.1 + s * 311.7) * 43758.5453; return x - Math.floor(x); };
