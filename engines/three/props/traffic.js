// `traffic_ring` — xe chạy vòng tròn theo mô hình "vận tốc tối ưu" (mỗi người lái chỉ chỉnh tốc độ theo khoảng trống trước mặt).
// Không vẽ tay cụm kẹt: xe 0 chạm phanh một nhịp rồi cụm tự sinh ra và lùi ngược chiều. Hằng số ở config/minimal_studio.json → traffic,
// chỉnh để khớp số đo thật (Tadaki 2013: tự do ~40 km/h, cụm lùi ~20 km/h). Tất định: cùng tham số → cùng đường đi.
//   {type:'traffic_ring', n, length_m, start_kmh, r (bán kính vẽ), t0, t1 (giây mô phỏng ở đầu/cuối shot) hoặc khoá `value` = giây,
//    sim:[{shot,u,t}] = đồng hồ mô phỏng của một cú máy dài (tua lùi được), fewer:{n, brake_at, sim, from, to, back:[{shot,u},{shot,u}]} = nhấc bớt xe rồi thả lại,
//    brake_at (giây xe 0 chạm phanh), mark:[số xe luôn màu nhấn], dim 0..1 (mờ các xe khác), slow_color, color}
// Neo cho lớp số liệu: of:'<id>', index: 0..n−1 (một xe) | 'jam' (tâm cụm xe chậm).
import { channel } from '../flight_camera.js';
import { carGeometry, carMaterials, makeCar } from './car_kit.js';

const TAU = Math.PI * 2;

/** Mô phỏng → {dt, X:[Float32Array n], V}: vị trí (m, cộng dồn) và tốc độ (m/s) mỗi bước. */
export function simulateRing(o) {
  const { n, L, v0, c, b, a, hs, brake, brake_s: bs, brake_at: at0 = 0 } = o, dt = 0.05, steps = Math.ceil(o.T / dt) + 2;
  const F = (h) => Math.max(0, Math.tanh(b * (h - c)) + Math.tanh(b * (c - hs))), k = v0 / F(L / n);
  let x = Float64Array.from({ length: n }, (_, i) => i * L / n), v = new Float64Array(n).fill(v0);
  const X = [], V = [];
  for (let s = 0; s < steps; s++) {
    X.push(Float32Array.from(x)); V.push(Float32Array.from(v));
    const acc = v.map((vi, i) => a * (k * F((i === n - 1 ? x[0] + L : x[i + 1]) - x[i]) - vi));
    if (s * dt >= at0 && s * dt < at0 + bs) acc[0] = -brake;
    v = v.map((vi, i) => Math.max(0, vi + acc[i] * dt)); x = x.map((xi, i) => xi + v[i] * dt);
  }
  return { dt, X, V };
}

const shortest = (d) => Math.atan2(Math.sin(d), Math.cos(d));

export function trafficRing(ctx, p) {
  const { THREE } = ctx, M = { ...(((ctx.job || {}).minimal || {}).traffic || {}) }, n = p.n ?? 22, L = p.length_m ?? 230, R = p.r ?? 3, k = R * TAU / L;
  const t0 = p.t0 ?? 0, t1 = p.t1 ?? t0 + 5, v0 = (p.start_kmh ?? 30) / 3.6, FW = p.fewer || null;
  const make = (cnt, keys, at) => { const s = simulateRing({ ...M, ...(at !== undefined ? { brake_at: at } : {}), n: cnt, L, v0, T: Math.max(...keys) + 0.4 }); return { ...s, n: cnt }; };
  const sim = make(n, [t0, t1, p.value ?? 0, ...(p.keys || []).map((q) => q.value ?? 0), ...(p.sim || []).map((q) => q.t)], p.brake_at);
  const simB = FW ? make(FW.n, FW.sim.map((q) => q.t), FW.brake_at) : null;                    // cùng con đường, ít xe hơn: một mô phỏng riêng
  const g = new THREE.Group(); ctx.world.add(g);
  const geo = carGeometry(THREE), mats = carMaterials(ctx), sc = k * (p.car_scale ?? 1);
  const cBase = new THREE.Color(ctx.C(p.color || 'group_1')).multiplyScalar(0.5), cSlow = new THREE.Color(ctx.C(p.slow_color || 'mean_b')), cMark = new THREE.Color(ctx.C(p.mark_color || 'accent')), cBg = new THREE.Color(ctx.C(((ctx.job || {}).world || {}).bg || '#17191e'));
  const marks = new Set(p.mark || []), cars = Array.from({ length: n }, (_, i) => { const c = makeCar(ctx, geo, mats, { color: p.color || 'group_1', seed: i }); c.g.scale.setScalar(sc); g.add(c.g); return c; });
  const S = { value: null, dim: p.dim ?? 0, mark: p.mark_on ?? 1 }, along = (keys, f) => channel(keys.map((q) => q.f), keys.map((q) => q.t), f)[0];
  const simT = (f) => (p.sim ? along(p.sim, f) : S.value ?? t0 + (t1 - t0) * Math.max(0, Math.min(1, f / Math.max(1, ((ctx.job || {}).frames || 2) - 1))));
  const read = (q, A, t, i) => { const u = Math.max(0, Math.min(q.X.length - 1.001, t / q.dt)), j = Math.floor(u); return A[j][i] + (A[j + 1][i] - A[j][i]) * (u - j); };
  // góc tăng = chạy NGƯỢC chiều kim đồng hồ khi nhìn từ trên xuống
  const angle = (x) => x / L * TAU, spot = (a, rr = R) => [Math.cos(a) * rr, 0, -Math.sin(a) * rr], soft = (e) => { const q = Math.max(0, Math.min(1, e)); return q * q * (3 - 2 * q); };
  const slow = (v) => soft((M.slow_hi - v * 3.6) / (M.slow_hi - M.slow_lo));
  const stay = FW ? Array.from({ length: FW.n }, (_, j) => Math.round(j * n / FW.n)) : [], slot = new Map(stay.map((i, j) => [i, j]));
  /** Trạng thái một xe ở frame f: góc, tốc độ, phanh, quãng đường, và phần đã nhấc khỏi đường (xe bớt đi). */
  const state = (i, f) => {
    const t = simT(f), v = read(sim, sim.V, t, i), x = read(sim, sim.X, t, i), dec = (v - read(sim, sim.V, t + 0.25, i)) / 0.25;
    let s = { a: angle(x), v, x, brake: Math.max(soft((dec - 0.35) / 1.2), soft((9 - v * 3.6) / 7)), gone: 0 };
    const m = FW ? soft((f - FW.f0) / Math.max(1, FW.f1 - FW.f0)) * (FW.b0 === undefined ? 1 : 1 - soft((f - FW.b0) / Math.max(1, FW.b1 - FW.b0))) : 0;
    if (m > 0) {
      if (!slot.has(i)) return { ...s, gone: m };
      const j = slot.get(i), tb = along(FW.sim, f), vb = read(simB, simB.V, tb, j), xb = read(simB, simB.X, tb, j), d2 = (vb - read(simB, simB.V, tb + 0.25, j)) / 0.25;
      s = { a: s.a + shortest(angle(xb) - s.a) * m, v: s.v + (vb - s.v) * m, x: s.x + (xb - s.x) * m, brake: s.brake * (1 - m) + m * Math.max(soft((d2 - 0.35) / 1.2), soft((9 - vb * 3.6) / 7)), gone: 0 };
    }
    return s;
  };
  const jamAngle = (f) => { let c = 0, s = 0; for (let i = 0; i < n; i++) { const q = state(i, f), w = q.gone > 0 ? 0 : slow(q.v); c += w * Math.cos(q.a); s += w * Math.sin(q.a); } return Math.atan2(s, c); };
  const update = (f) => {
    for (let i = 0; i < n; i++) {
      const s = state(i, f), q = cars[i], e = slow(s.v), mk = marks.has(i) ? S.mark : 0, d = S.dim * (1 - mk), up = s.gone;
      const [x, , z] = spot(s.a); q.g.position.set(x, up * 1.6, z); q.g.rotation.set(0, s.a + Math.PI / 2, 0); q.g.visible = up < 0.985; q.g.scale.setScalar(sc * (1 - 0.85 * up));
      q.paint.color.copy(cBase).lerp(cSlow, e).lerp(cMark, mk).lerp(cBg, d); q.set({ brake: s.brake * (1 - d) * (1 - up), roll: s.x, lights: (1 - d) * (1 - up) });
    }
  };
  update(0);
  return { g, noBlob: true, tick: update, set: { value: (v) => { S.value = v; }, dim: (v) => { S.dim = v; }, mark_on: (v) => { S.mark = v; } }, sim,
    anchorAt: (idx, f, dr = 0) => { const a = idx === 'jam' ? jamAngle(f) : state(Number(idx), f).a; return { at: spot(a, R + dr), forward: [-Math.sin(a), 0, -Math.cos(a)] }; } };
}
