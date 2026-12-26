// Phản ứng của nhân vật theo từng từ của lời đọc (D-047): cảm xúc trên mặt, dáng người và một động tác ngắn, phủ LÊN chuyển động
// sẵn có của sa bàn (chạy, vung gậy, đứng trong thang). Mọi sa bàn dựng người bằng `actor()` đều nhận được, không phải sửa từng cái.
//   {type:…, react: [{shot, u | word, mood:'calm'|'surprise'|'worry'|'strain'|'relief'|'joy'|'doubt'|'focus'|'tired'|'cold',
//                     act?: 'nod'|'shake'|'flinch'|'glance_l'|'glance_r'|'look_up'|'look_down', arms?: 'chin'|'fist'|'open'|'head', k?: 0..1, who?: 0}]}
// `react_body: false` (cầm gậy, vật tính theo toạ độ thế giới): chỉ đổi đầu và mặt.
// Tâm trạng giữ tới mốc sau; `act` chạy một lần rồi thôi; `arms` chỉ dùng khi hai tay đang rảnh (không cầm nắm). Hàm thuần theo frame.
import { M } from '../../../lib/motion/motion.js';
import { eyes as livingEyes, gaze } from './soul.js';

const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), mix = (a, b, t) => a + (b - a) * t;
/** head/torso = [cúi, xoay, nghiêng]; up = nhún vai; brow = nhướn mày; tilt = đầu mày nhướn (+ lo) hay cau (−); eye = độ mở mắt; smile; open = há miệng. */
export const MOODS = {
  calm: {},
  surprise: { head: [-0.17, 0, 0], torso: [-0.07, 0, 0], up: 0.5, brow: 1, tilt: 0.1, eye: 1.35, smile: 0, open: 0.9 },
  worry: { head: [0.09, 0, 0.08], torso: [0.04, 0, 0], up: 0.4, brow: 0.45, tilt: 0.9, eye: 1.08, smile: -0.75, open: 0 },
  strain: { head: [0.1, 0, -0.03], torso: [0.05, 0, 0], up: 0.85, brow: -0.7, tilt: -0.75, eye: 0.42, smile: -0.45, open: 0.35 },
  relief: { head: [-0.07, 0, 0.03], torso: [-0.05, 0, 0], up: -0.35, brow: 0.35, tilt: 0.2, eye: 0.72, smile: 0.7, open: 0.12 },
  joy: { head: [-0.11, 0, 0.05], torso: [-0.05, 0, 0], up: 0.15, brow: 0.7, tilt: 0.05, eye: 0.8, smile: 1, open: 0 },
  doubt: { head: [0.02, 0.14, 0.16], torso: [0, 0.05, 0], up: 0.1, brow: 0.3, tilt: -0.2, skew: 0.8, eye: 0.82, smile: -0.35, open: 0 },
  focus: { head: [0.07, 0, 0], torso: [0.04, 0, 0], up: 0, brow: -0.5, tilt: -0.5, eye: 0.78, smile: -0.05, open: 0 },
  tired: { head: [0.2, 0, 0.05], torso: [0.1, 0, 0], up: -0.45, brow: -0.05, tilt: 0.65, eye: 0.42, smile: -0.45, open: 0.45 },
  cold: { head: [0.15, 0, 0], torso: [0.08, 0, 0], up: 1, brow: 0.05, tilt: 0.6, eye: 0.7, smile: -0.55, open: 0.05 },
};
const ACTS = {                                    // [số giây, hàm (t 0..1) → [cúi, xoay, nghiêng, lưng, vai]]
  nod: [0.75, (t) => [0.2 * Math.sin(t * Math.PI * 4) * (1 - t), 0, 0, 0, 0]],
  shake: [0.85, (t) => [0, 0.34 * Math.sin(t * Math.PI * 4) * (1 - t), 0, 0, 0]],
  flinch: [0.7, (t) => { const e = Math.exp(-5 * t) * M.easeOut(t * 8); return [-0.2 * e, 0, 0.05 * e, -0.16 * e, 0.9 * e]; }],
  glance_l: [1.1, (t) => [0.02, 0.55 * bell(t), 0, 0, 0]], glance_r: [1.1, (t) => [0.02, -0.55 * bell(t), 0, 0, 0]],
  look_up: [1.2, (t) => [-0.34 * bell(t), 0, 0, -0.04 * bell(t), 0]], look_down: [1.2, (t) => [0.36 * bell(t), 0, 0, 0.05 * bell(t), 0]],
};
const bell = (t) => M.smooth(clamp(t * 4)) * M.smooth(clamp((1 - t) * 4));      // quay đi, dừng nhìn, quay về
const ARMS = {                                    // [vai x, vai y (+ vào trong), vai z (+ dang ra), khuỷu] cho tay trái, tay phải; null = giữ nguyên
  chin: [null, [-0.92, 0.62, -0.02, -2.2]], fist: [null, [-1.15, 0.05, 0.42, -2.0]], open: [[-0.42, -0.2, 0.42, -0.95], [-0.42, -0.2, 0.42, -0.95]],
  head: [[-1.95, 0.7, 0.5, -2.1], [-1.95, 0.7, 0.5, -2.1]],
};
const BLEND = 0.3, FACE = ['up', 'brow', 'tilt', 'skew', 'eye', 'smile', 'open'], REST = { eye: 1 };
const val = (k, name) => { const v = (MOODS[k.mood] || MOODS.calm)[name], d = REST[name] ?? 0; return mix(d, v ?? d, k.k ?? 1); };
const vec = (k, name) => ((MOODS[k.mood] || MOODS.calm)[name] || [0, 0, 0]).map((v) => v * (k.k ?? 1));

/** Trạng thái ở frame f: {head, torso, up, brow, …, act:[…], arms:[{name, w}]} — thuần toán, kiểm bằng node. */
export function stateAt(keys, f, fps = 30) {
  let i = -1; for (let q = 0; q < keys.length; q++) if (keys[q].f <= f) i = q;
  const now = i >= 0 ? keys[i] : { mood: 'calm', f: -1e9 }, was = i > 0 ? keys[i - 1] : { mood: 'calm' }, t = (f - now.f) / fps, k = i < 0 ? 1 : M.back(clamp(t / BLEND), 1.1), s = clamp(k);
  const out = { mood: now.mood || 'calm', act: [0, 0, 0, 0, 0], arms: [] };
  for (const n of ['head', 'torso']) { const a = vec(was, n), b = vec(now, n); out[n] = b.map((v, q) => mix(a[q], v, k)); }
  for (const n of FACE) out[n] = mix(val(was, n), val(now, n), n === 'eye' || n === 'open' ? s : k);
  if (now.act && ACTS[now.act] && t >= 0) { const [sec, fn] = ACTS[now.act]; if (t < sec) out.act = fn(t / sec).map((v) => v * (now.k ?? 1)); }
  if (was.act && ACTS[was.act] && t < 0.3) { const [sec, fn] = ACTS[was.act], tw = (f - was.f) / fps, w = (was.k ?? 1) * (1 - M.smooth(clamp(t / 0.3))); if (tw < sec) fn(tw / sec).forEach((v, q) => { out.act[q] += v * w; }); }      // cử chỉ trước chưa xong thì tan dần, không cắt ngang
  const e = M.smooth(clamp(t / 0.38)); if (was.arms && was.arms !== now.arms && e < 1) out.arms.push({ name: was.arms, w: 1 - e }); if (now.arms) out.arms.push({ name: now.arms, w: was.arms === now.arms ? 1 : e });
  return out;
}

const blinkAt = (s) => { const b = (s + 1.7) % 3.4; return b < 0.16 ? Math.abs(b / 0.08 - 1) : 1; };

/** Mặt: mắt, mày, miệng đặt trên khối đầu nặn sẵn của studio_body; chỉ nhân vật có `react` mới có (đám đông vẫn trơn). */
function face(ctx, head, seed = 0) {
  const { THREE } = ctx, g = new THREE.Group(), S = ctx.soul; head.add(g); const live = S ? livingEyes(ctx, g, head.children.find((c) => c.isMesh && c.visible).material, S) : null;
  const ink = new THREE.MeshStandardMaterial({ color: ctx.C('#1d2027'), roughness: 0.35, envMapIntensity: 0.6 }), hair = new THREE.MeshStandardMaterial({ color: ctx.C((S && S.hair) || '#2b2724'), roughness: 0.8 }), lip = new THREE.MeshStandardMaterial({ color: ctx.C((S && S.lip) || '#7a4a44'), roughness: 0.6 });
  const put = (geo, m) => { const o = new THREE.Mesh(geo, m); g.add(o); return o; }, eyes = live ? [] : [-1, 1].map(() => put(new THREE.SphereGeometry(1, 20, 16), ink));
  const brows = [-1, 1].map((s) => { const c = new THREE.QuadraticBezierCurve3(new THREE.Vector3(-0.0175, -0.0012, -0.0045), new THREE.Vector3(0, 0.0048, 0.0035), new THREE.Vector3(0.0175, -0.0012, -0.0045)), o = put(new THREE.TubeGeometry(c, 16, 0.0038, 10), hair); o.rotation.order = 'YXZ'; o.rotation.y = s * 0.42; return o; });
  const N = 25, line = new THREE.InstancedMesh(new THREE.SphereGeometry(1, 10, 8), lip, N), hole = put(new THREE.SphereGeometry(1, 22, 14), S ? new THREE.MeshStandardMaterial({ color: ctx.C('#4a1618'), roughness: 0.9, envMapIntensity: 0.1 }) : ink), d = new THREE.Object3D(); line.frustumCulled = false; g.add(line);
  const skin = (x, r) => Math.sqrt(Math.max(1e-6, r * r - x * x)) * 1.14;
  return (q, f, fps) => {
    const blink = blinkAt(f / fps), open = clamp(q.eye, 0.12, 1.5) * mix(live ? 0 : 0.12, 1, blink);
    if (live) { const [gx, gy] = gaze(f / fps, seed); live(open, clamp(gx * 0.6 + q.act[1] * 0.7 + q.head[1] * 0.5, -0.5, 0.5), clamp(gy * 0.6 + (q.head[0] + q.act[0]) * 0.55, -0.35, 0.35)); }
    eyes.forEach((o, i) => { const s = i * 2 - 1; o.position.set(s * 0.033, 0.1665, skin(0.033, 0.0895) - 0.0085); o.scale.set(0.0104, 0.0132 * open, 0.006); });
    brows.forEach((o, i) => { const s = i * 2 - 1, up = 0.0105 * q.brow + (i ? 0.006 : -0.003) * q.skew; o.position.set(s * (live ? 0.037 : 0.034), 0.194 + (live ? 0.0045 : 0) + up, (live ? 0.1105 : skin(0.034, 0.0905) + 0.0035)); o.rotation.z = -s * 0.42 * q.tilt; });
    const o = clamp(q.open), w = mix(0.025, 0.018, o) * (1 + 0.4 * Math.max(0, q.smile)), y = 0.0905, zf = live ? 1.1 : 1; hole.visible = o > 0.04;
    hole.position.set(0, y - 0.003 * o, skin(0, 0.0705) * zf - 0.0025); hole.scale.set(w * 0.78, 0.0135 * o + 1e-5, 0.0055);
    for (let i = 0; i < N; i++) { const a = i / (N - 1) * 2 - 1, x = a * w; d.position.set(x, y + 0.0135 * q.smile * (a * a - 0.45) + 0.012 * o * Math.sqrt(1 - a * a) * 0.9, skin(x, 0.0705) * zf - 0.0012); d.scale.setScalar(o > 0.04 ? 0.0021 : 0.0028); d.updateMatrix(); line.setMatrixAt(i, d.matrix); } line.instanceMatrix.needsUpdate = true;
  };
}

/** Bọc một sa bàn: chạy động tác gốc rồi mới phủ cảm xúc. Trả khớp về như cũ trước mỗi khung nên không cộng dồn. */
export function withReact(ctx, o, cast, p) {
  const all = (p.react || []).filter((k) => Number.isFinite(k.f)).sort((a, b) => a.f - b.f); if (!all.length || !cast.length) return o;
  const fps = ctx.fps || 30, E = new ctx.THREE.Euler(), Q = new ctx.THREE.Quaternion(), V = ctx.THREE.Vector3;
  const men = cast.map(({ J }, i) => ({ J, keys: all.filter((k) => (k.who ?? 0) === i), face: null })).filter((m) => m.keys.length);
  for (const m of men) {
    const J = m.J, bare = J.head.children.some((c) => c.isMesh && c.visible); m.bones = [J.head, J.torso, J.armL.sh, J.armL.el, J.armR.sh, J.armR.el]; m.base = [J.armL.sh, J.armR.sh].map((s) => s.position.clone());
    if (p.face !== false && !p.ghost && bare) m.face = face(ctx, J.head, (p.react[0].who || 0) + men.indexOf(m) * 7);
  }
  const add = (b, x, y, z) => { b.quaternion.multiply(Q.setFromEuler(E.set(x, y, z))); }, tick = o.tick;
  o.tick = (f, env) => {
    for (const m of men) if (m.was) m.bones.forEach((b, i) => b.quaternion.copy(m.was[i]));
    if (tick) tick(f, env);
    for (const m of men) {
      const J = m.J, q = stateAt(m.keys, f, fps), a = q.act; m.was = m.bones.map((b) => b.quaternion.clone());
      const body = p.react_body !== false; if (body) add(J.torso, q.torso[0] + a[3], q.torso[1], q.torso[2]); add(J.head, q.head[0] + a[0], q.head[1] + a[1], q.head[2] + a[2]);
      if (ctx.soul) { const s = f / fps, br = Math.sin(s * 1.75) * (1 + 0.8 * clamp(q.up)); if (body) add(J.torso, -0.011 * br, 0.012 * Math.sin(s * 0.53 + 1), 0.006 * Math.sin(s * 0.41)); add(J.head, 0.007 * br + 0.012 * Math.sin(s * 0.9 + 2), 0.022 * Math.sin(s * 0.62), 0.01 * Math.sin(s * 0.47 + 1)); }      // thở và giữ thăng bằng: người sống không đứng im
      [J.armL.sh, J.armR.sh].forEach((s, i) => s.position.copy(m.base[i]).add(new V(0, body ? 0.016 * clamp(q.up + a[4], -1, 1.4) : 0, 0)));
      if (body) for (const { name, w } of q.arms) (ARMS[name] || []).forEach((r, i) => { if (!r) return; const A = i ? J.armR : J.armL; A.sh.quaternion.slerp(Q.setFromEuler(E.set(r[0], -A.side * r[1], A.side * r[2])), w); A.el.quaternion.slerp(Q.setFromEuler(E.set(r[3], 0, 0)), w); });
      if (m.face) m.face(q, f, fps);
      const [gx, gy] = gaze(f / fps, men.indexOf(m) * 7); J.root.userData.mood = [q.brow, q.tilt, q.skew, clamp(q.eye, 0.12, 1.5) * blinkAt(f / fps), q.smile, clamp(q.open), clamp(gx * 0.6 + q.act[1] * 0.7, -0.5, 0.5), clamp(gy * 0.6 + q.act[0] * 0.4, -0.35, 0.35)];   // D-055: Blender vẽ mặt từ bộ số này
    }
  };
  o.tick(0, {}); return o;
}
