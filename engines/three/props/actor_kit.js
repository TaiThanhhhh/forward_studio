// Đồ nghề đặt dáng người mẫu trong sa bàn (tuần 05/01/2027): chân tới đúng dấu chân, tay tới đúng vật, trộn hai tư thế, ống mạch nối
// các khớp và vài đồ vật dùng lại (não, ghế). Hàm thuần theo frame như mọi sa bàn khác.
import { radialCanvas, texOf } from '../cinema/kit.js';
import { armReach, clamp01, mix } from './diorama.js';
import { applyClip } from './mocap.js';
import { reach } from './motion_laws.js';
import { mannequin } from './people.js';

const L1 = 0.4, L2 = Math.hypot(0.39, 0.04), ANK = Math.atan2(0.04, 0.39);
export const SOLE = 0.05, soft = (x) => { const t = clamp01(x); return t * t * (3 - 2 * t); };
export const joints = (J) => [J.root, J.torso, J.head, J.armL.sh, J.armL.el, J.armR.sh, J.armR.el, J.legL.hip, J.legL.knee, J.legL.foot, J.legR.hip, J.legR.knee, J.legR.foot];

/** D-049: bóng tiếp đất mềm dưới từng bàn chân, nhạt dần khi chân nhấc lên. Trời mưa, trời âm u không có bóng nắng nên thiếu nó là người như lơ lửng. */
function contact(ctx, parent, J, k) {
  const { THREE } = ctx, tex = texOf(ctx, radialCanvas('0,0,0', 2)), v = new THREE.Vector3();
  for (const L of [J.legL, J.legR]) {
    const mat = new THREE.MeshBasicMaterial({ map: tex, transparent: true, depthWrite: false, fog: false }), m = new THREE.Mesh(new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2), mat), base = m.updateMatrixWorld; m.userData.noFrame = m.userData.ndSkip = true; m.renderOrder = 1; Object.defineProperty(m, 'castShadow', { get: () => false, set() {} }); parent.add(m);
    m.updateMatrixWorld = function () { parent.worldToLocal(L.foot.getWorldPosition(v)); const up = soft((v.y - SOLE) / 0.2); m.position.set(v.x, 0.018, v.z + 0.045); m.scale.set(0.34 + 0.18 * up, 1, 0.54 + 0.18 * up); m.material = mat; mat.opacity = k * (1 - up); base.call(m, true); };
  }
}

export function actor(ctx, parent, o = {}) { const man = mannequin(ctx, { parent, color: 'white', pose: 'stand', ...o }); parent.traverse((c) => { if (c.isMesh) c.castShadow = true; }); if (ctx.soul && ctx.soul.place && ctx.soul.place.contact) contact(ctx, parent, man.joints, ctx.soul.place.contact);
  if (o.lead && ctx.cast) ctx.cast.unshift(ctx.cast.pop());                                      // nhân vật chính dựng sau người nền: vẫn là `who` 0 của react
  if (o.shirt) { const own = man.joints.torso.children.find((c) => c.isMesh && c.material.bumpMap).material, dye = own.clone(); dye.color.set(o.shirt); parent.traverse((c) => { if (c.isMesh && c.material === own) c.material = dye; }); }      // áo màu riêng: phân biệt đội, vận động viên
  return { man, J: man.joints }; }

/** Đặt cổ chân tại (y, z) trong khung người (gốc ở sàn); `a` = độ nghiêng bàn chân so với sàn. Gối luôn gập về trước. */
export function legTo(J, L, y, z, { a = 0, roll = 0 } = {}) {
  const p = J.root.rotation.x, u = reach(z - (J.root.position.z - 0.04 * Math.sin(p)), y - (J.root.position.y - 0.04 * Math.cos(p)), L1, L2, 1), k = u.low + ANK;
  L.hip.rotation.set(u.up - p, 0, roll); L.knee.rotation.set(k, 0, 0); L.foot.rotation.set(a - (u.up + k), 0, 0);
}
/** Bàn tay tới điểm `at` (toạ độ của `space`). Gọi sau khi thân đã đặt xong. */
export function handTo(ctx, J, A, at, space, pole) { space.updateMatrixWorld(true); armReach(ctx.THREE, A, J.torso.worldToLocal(space.localToWorld(new ctx.THREE.Vector3(...at))), pole || [A.side * 0.5, -1, -0.2]); }

/** Chụp tư thế / trộn tư thế đang có với bản đã chụp (k = phần của bản đang có). */
export const snap = (J) => ({ q: joints(J).map((o) => o.quaternion.clone()), p: J.root.position.clone() });
export function blendFrom(J, was, k) { joints(J).forEach((o, i) => { const q = o.quaternion.clone(); o.quaternion.copy(was.q[i]).slerp(q, k); }); J.root.position.lerpVectors(was.p, J.root.position.clone(), k); }

/** Chân bước lùi/tiến theo quãng `d` (m) với bước `S`: chân trụ nằm yên trên đất. → [{z, y}] so với thân. */
export const stepFeet = (d, S = 0.34, z0 = 0, lift = 0.05) => [0, 0.5].map((off) => { const c = d / S - off, k = Math.floor(c), p = c - k, q = clamp01((p - 0.66) / 0.34); return { z: (k + off + 0.33 + soft(q)) * S - d + z0, y: SOLE + lift * Math.sin(Math.PI * q) }; });

/** Thanh nối hai điểm, đặt lại mỗi frame: link(mesh cao 1, a, b, bề dày). */
export const linker = (THREE) => { const up = new THREE.Vector3(0, 1, 0), d = new THREE.Vector3(); return (m, a, b, w = 1) => { d.subVectors(a, b); const L = Math.max(1e-4, d.length()); m.position.copy(a).lerp(b, 0.5); m.quaternion.setFromUnitVectors(up, d.divideScalar(L)); m.scale.set(w, L, w); }; };

/** Đường gấp khúc qua các khớp: nodes = [[khớp, [x,y,z]]…] → at(s 0..1) theo chiều dài thật, tính lại mỗi frame. */
export function jointPath(THREE, nodes, space) {
  const P = nodes.map(() => new THREE.Vector3()), L = [0];
  return { P, update: () => { nodes.forEach(([o, v], i) => { P[i].set(...v); space.worldToLocal(o.localToWorld(P[i])); if (i) L[i] = L[i - 1] + P[i].distanceTo(P[i - 1]); }); }, at: (s, out) => { const x = clamp01(s) * L[P.length - 1]; let i = 1; while (i < P.length - 1 && L[i] < x) i++; return out.copy(P[i - 1]).lerp(P[i], (x - L[i - 1]) / Math.max(1e-6, L[i] - L[i - 1])); } };
}

/** Não: hai bán cầu, nếp cuộn, tiểu não. r = bán kính ngang. */
export function brain(K, par, r, mat) {
  const { THREE } = K, g = K.group(par), base = K.put(new THREE.SphereGeometry(1, 48, 36), mat, g); base.scale.set(r * 0.97, r * 0.9, r * 1.23);
  for (const s of [-1, 1]) for (let i = 0; i < 12; i++) {
    const pts = Array.from({ length: 26 }, (_, j) => { const u = j / 25, a = -1.35 + i * 0.44 + 0.1 * Math.sin(u * 19 + i * 2), b = 0.09 + u * 1.36 + 0.05 * Math.sin(u * 23 + i); return [s * r * 0.95 * Math.sin(b), r * 0.9 * Math.cos(b) * Math.sin(a + 0.45), r * 1.22 * Math.cos(b) * Math.cos(a + 0.45)]; });
    K.tube(pts, r * 0.135, mat, g, 60);
  }
  const c = K.put(new THREE.SphereGeometry(1, 28, 20), mat, g, 0, -r * 0.62, -r * 0.72); c.scale.set(r * 0.62, r * 0.34, r * 0.42); return g;
}

/** Ghế ăn có nệm; tâm mặt ngồi ở (0, y, z). */
export function chair(K, par, { y = 0.45, z = -0.42, wood = '#7a5638', seat = '#5e6a78' } = {}) {
  const w = K.std(wood, { roughness: 0.5, envMapIntensity: 0.6 }), c = K.std(seat, { bumpMap: K.grain(4, 256, 5), bumpScale: 0.6 }), g = K.group(par, 0, 0, z);
  K.put(K.box(0.48, 0.075, 0.46, 0.03), c, g, 0, y - 0.04, 0.02); K.put(K.box(0.46, 0.035, 0.45, 0.01), w, g, 0, y - 0.095, 0.02);
  for (const s of [-1, 1]) { K.rod([s * 0.2, y - 0.1, 0.21], [s * 0.215, 0, 0.235], 0.02, w, g, 0.014); K.rod([s * 0.2, y - 0.1, -0.19], [s * 0.215, 0, -0.25], 0.02, w, g, 0.014); K.rod([s * 0.2, y - 0.1, -0.2], [s * 0.2, y + 0.5, -0.3], 0.018, w, g); }
  const back = K.put(K.box(0.44, 0.26, 0.05, 0.02), c, g, 0, y + 0.36, -0.275); back.rotation.x = -0.2; return g;
}
/** Dáng ngồi → đứng dậy quay thật (`stand_up`), ghế có tâm mặt ngồi ở z = −0,42 so với người. */
export const standUp = (ctx, J, r) => { const c = ((ctx.job || {}).mocap || {}).stand_up; if (!c) throw new Error('sa bàn này cần clips: ["stand_up"]'); applyClip(J, c, clamp01(r)); };
/** Đội mũ: giấu mảng tóc (tóc sẫm lòi dưới vành trông như kính che mắt); đầu trơn dưới mũ giống đám đông đội mũ. keep = người có hồn (D-048): giữ tóc gáy và tóc mai, chỉ ép phần nằm trong mũ xuống. */
export function hatHair(J, keep = false) { const skin = J.head.children[0].material, hair = J.head.children.find((c) => c.isMesh && c.material !== skin); if (!hair) return; if (!keep) { hair.visible = false; return; } const P = hair.geometry.attributes.position; for (let i = 0; i < P.count; i++) { const y = P.getY(i); if (y > 0.18) { const k = 1 - 0.16 * clamp01((y - 0.18) / 0.02); P.setXYZ(i, P.getX(i) * k, 0.18 + (y - 0.18) * 0.7, P.getZ(i) * k); } } P.needsUpdate = true; }
export { clamp01, mix };
