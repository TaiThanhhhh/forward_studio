// Luật chuyển động dùng chung của các sa bàn (D-041). File thuần toán (không cần three.js) để test chạy thẳng bằng node.
// Quy ước của kênh: mọi vật chỉ được chuyển động theo (1) công thức vật lý, (2) dáng người có chân trụ đứng yên trên mặt đất,
// hoặc (3) cơ cấu máy nhìn thấy được. Cần quay lại từ đầu thì đặt mốc nhảy khi vật NGOÀI khung hình, không tua ngược trước mắt.
import { M } from '../../../lib/motion/motion.js';
import { channel } from '../flight_camera.js';

const clamp01 = (x) => Math.max(0, Math.min(1, x)), mix = (a, b, t) => a + (b - a) * t, soft = (x) => { const t = clamp01(x); return t * t * (3 - 2 * t); };

/** Khoá [{f, v, ease}] → hàm giá trị theo frame. Mặc định thẳng (đồng hồ vật lý phải chạy đều), `ease` lấy từ lib/motion. */
export function track(keys, dflt = 0) {
  const K = [...(keys || [])].sort((a, b) => a.f - b.f);
  return (f) => {
    if (!K.length) return dflt;
    if (f <= K[0].f) return K[0].v;
    for (let i = 1; i < K.length; i++) if (f < K[i].f) { const a = K[i - 1], b = K[i], t = (f - a.f) / Math.max(1e-6, b.f - a.f); return mix(a.v, b.v, b.ease ? M[b.ease](t) : t); }
    return K[K.length - 1].v;
  };
}
/** Như `track` nhưng tốc độ cũng liền mạch (người, xe tăng giảm tốc dần). Hai mốc cách nhau ≤ 1 frame = nhảy (chỉ dùng khi vật ngoài khung). */
export function flowTrack(keys, dflt = 0) {
  const K = [...(keys || [])].sort((a, b) => a.f - b.f), runs = [[]];
  for (const k of K) { const r = runs[runs.length - 1]; if (r.length && k.f - r[r.length - 1].f <= 1) runs.push([k]); else r.push(k); }
  return (f) => { if (!K.length) return dflt; let r = runs[0]; for (const q of runs) if (f >= q[0].f) r = q; return channel(r.map((k) => k.f), r.map((k) => k.v), f)[0]; };
}
/** Bộ đếm của một sa bàn: tracks khai trong storyboard, thiếu thì dùng giá trị mặc định `d`; tên nằm trong `p.smooth` đi theo flowTrack. */
export const tracksOf = (p, d) => Object.fromEntries(Object.entries(d).map(([k, v]) => [k, ((p.smooth || []).includes(k) ? flowTrack : track)((p.tracks || {})[k], p[k] ?? v)]));
/** Tích phân của fn theo giây tới frame f (cộng dồn từ frame 0, nhớ lại): quãng đường khi tốc độ đổi dần. */
export function integral(fn, fps = 30) {
  const S = [0];
  return (f) => { const n = Math.max(0, Math.floor(f)); while (S.length <= n + 1) S.push(S[S.length - 1] + fn(S.length - 1) / fps); return S[n] + (S[n + 1] - S[n]) * (Math.max(0, f) - n); };
}

/** Quãng rơi sau t giây khi thả từ đứng yên; vt = tốc độ rơi đều (Infinity = chân không). */
export const fallen = (t, g, vt = Infinity) => { if (t <= 0) return 0; if (!Number.isFinite(vt)) return 0.5 * g * t * t; const q = g * t / vt; return vt * vt / g * (q > 20 ? q - Math.LN2 : Math.log(Math.cosh(q))); };
/** Thời gian rơi hết quãng h. */
export const fallTime = (h, g, vt = Infinity) => { if (!Number.isFinite(vt)) return Math.sqrt(2 * h / g); const q = h * g / (vt * vt); return vt / g * (q > 20 ? q + Math.LN2 : Math.acosh(Math.exp(q))); };
/** Độ cao trên sàn sau t giây: rơi rồi nảy vài lần, mỗi lần giữ lại `e` tốc độ (0 = cắm luôn, như búa trên bụi Mặt Trăng). */
export function dropHeight(t, h, g, vt = Infinity, e = 0) {
  const T = fallTime(h, g, vt); if (t < T) return h - fallen(t, g, vt);
  let v = e * (Number.isFinite(vt) ? vt * Math.tanh(g * T / vt) : g * T), s = t - T;
  while (v > 0.04) { const d = 2 * v / g; if (s < d) return v * s - 0.5 * g * s * s; s -= d; v *= e; }
  return 0;
}

/** Khớp hai đoạn trong mặt phẳng đứng (z trước, y lên): góc xoay quanh x của đoạn trên và đoạn dưới để đầu mút tới (dz, dy). `bend` +1 = gối, −1 = khuỷu. */
export function reach(dz, dy, l1, l2, bend) {
  const D = Math.min(l1 + l2 - 1e-4, Math.max(Math.abs(l1 - l2) + 1e-3, Math.hypot(dz, dy))), phi = Math.atan2(-dz, -dy), c = (v) => Math.acos(Math.max(-1, Math.min(1, v)));
  return { up: phi - bend * c((l1 * l1 + D * D - l2 * l2) / (2 * l1 * D)), low: bend * (Math.PI - c((l1 * l1 + l2 * l2 - D * D) / (2 * l1 * l2))) };
}

// ── dáng đi / chạy ──────────────────────────────────────────────────────────────────────────────────────────────────────
// S = một chu kỳ (hai bước) tính bằng mét; duty = phần chu kỳ mỗi chân chạm đất (đi > 0,5: luôn có chân trụ; chạy < 0,5: có lúc bay).
export const WALK = { S: 1.32, duty: 0.6, zo: -0.07, lift: 0.075, y0: 0.832, strike: -0.26, off: 0.85, heel: 0.48 };
export const JOG = { S: 1.7, duty: 0.36, zo: -0.1, lift: 0.27, y0: 0.836, strike: -0.06, off: 0.95, heel: 0.48, v: 2.2 };
export const DOWNHILL = { ...JOG, S: 1.5, zo: -0.1, y0: 0.817, v: 2.1 };                                                           // xuống dốc: bước ngắn hơn, gối gập hơn
const SOLE = 0.05, HEEL = -0.06, BALL = 0.1, L1 = 0.4, L2 = Math.hypot(0.39, 0.04), ANK = Math.atan2(0.04, 0.39), G = 9.81;      // khung xương của mannequin (people.js)
/** Khớp cổ chân khi bàn chân xoay `a` quanh gót (a < 0) hoặc quanh ức bàn chân (a > 0); [cao, trước] so với lúc đặt phẳng. */
const pivot = (a) => { const z = a < 0 ? HEEL : BALL, c = Math.cos(a), s = Math.sin(a); return [SOLE * c + z * s, z + SOLE * s - z * c]; };
const plantPitch = (q, o) => (q < 0.16 ? o.strike * (1 - q / 0.16) : q > o.heel ? o.off * Math.pow((q - o.heel) / (1 - o.heel), 1.6) : 0);

/**
 * Tư thế khi người đã đi được `dist` mét. Chân trụ nằm yên trên dấu chân của nó; chân kia vung theo cung; hông lên xuống như con lắc ngược (đi)
 * hoặc bay theo trọng lực giữa hai bước (chạy). ground(dz) = cao độ mặt đất cách người dz mét, so với mặt đất dưới người; go 0..1 = từ đứng yên tới bước đủ.
 */
export function gait(dist, o, { ground = () => 0, slope = 0, go = 1 } = {}) {
  const run = o.duty < 0.5, print = (j, off) => o.S * (j + off) + o.S * o.duty / 2 + o.zo;
  const planted = (j, off, q) => { const x = print(j, off) - dist, a = plantPitch(q, o), [py, pz] = pivot(a), c = Math.cos(slope), n = Math.sin(slope); return { y: ground(x) + py * c - pz * n, z: x + py * n + pz * c, a: a + slope }; };
  const s = ((2 * dist / o.S) % 1 + 1) % 1, sc = 2 * o.duty, wave = Math.PI * 4 * (dist / o.S - o.duty / 2);
  let y;
  if (run) { const T = o.S / 2 / o.v * (1 - sc), H = G * T * T / 8, B = 4 * H / (1 - sc) * sc / Math.PI, r = (s - sc) / (1 - sc); y = o.y0 + (s < sc ? -B * Math.sin(Math.PI * s / sc) : 4 * H * r * (1 - r)); } else y = o.y0 + 0.016 * Math.cos(wave);
  y = mix(0.872, y, go);
  const legs = [0, 0.5].map((off) => {
    const c = dist / o.S - off, k = Math.floor(c), p = c - k; let t;
    if (p < o.duty) t = planted(k, off, p / o.duty);
    else { const q = (p - o.duty) / (1 - o.duty), A = planted(k, off, 1), B = planted(k + 1, off, 0), e = soft(q); t = { y: mix(A.y, B.y, e) + o.lift * Math.sin(Math.PI * Math.pow(q, run ? 0.8 : 0.9)) ** 2, z: mix(A.z, B.z, e), a: mix(A.a, B.a, soft(q * 1.25)) }; }
    if (go < 1) { const h = 0.05 * 4 * go * (1 - go) * (p < o.duty ? 0 : 1); t = { y: mix(SOLE + ground(0), t.y, go) + h, z: mix(0, t.z, go), a: mix(slope, t.a, go) }; }
    const u = reach(t.z, t.y - (y - 0.04), L1, L2, 1), knee = u.low + ANK; return { hip: u.up, knee, foot: t.a - (u.up + knee), target: t };
  });
  const sw = Math.cos(Math.PI * 2 * dist / o.S) * go, arm = run ? 0.62 : 0.32;
  return { y, legs, sw, torso: { x: run ? 0.1 : 0.03, y: 0.12 * sw * (run ? 1 : 0.6) }, arms: [0, 1].map((i) => ({ sh: (i ? -1 : 1) * arm * sw - (run ? 0.18 : 0), el: run ? -1.5 : -0.16 - 0.14 * go })) };
}
/** Đặt tư thế của `gait` lên người mẫu (đã update về tư thế đứng). */
export function applyGait(J, q, lean = 0) {
  J.root.position.y = q.y; J.torso.rotation.set(q.torso.x + lean, q.torso.y, 0); J.head.rotation.set(-0.5 * (q.torso.x + lean), -q.torso.y, 0);
  [J.legL, J.legR].forEach((L, i) => { const a = q.legs[i]; L.hip.rotation.set(a.hip, 0, 0); L.knee.rotation.set(a.knee, 0, 0); L.foot.rotation.set(a.foot, 0, 0); });
  [J.armL, J.armR].forEach((A, i) => { A.sh.rotation.set(q.arms[i].sh, 0, A.side * 0.09); A.el.rotation.set(q.arms[i].el, 0, 0); });
}
