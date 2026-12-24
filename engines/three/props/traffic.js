// `traffic_ring` — xe chạy vòng tròn theo mô hình "vận tốc tối ưu" (mỗi người lái chỉ chỉnh tốc độ theo khoảng trống trước mặt).
// Không vẽ tay cụm kẹt: xe 0 chạm phanh một nhịp rồi cụm tự sinh ra và lùi ngược chiều. Hằng số ở config/minimal_studio.json → traffic,
// chỉnh để khớp số đo thật (Tadaki 2013: tự do ~40 km/h, cụm lùi ~20 km/h). Tất định: cùng tham số → cùng đường đi.
//   {type:'traffic_ring', n, length_m, start_kmh, r (bán kính vẽ), t0, t1 (giây mô phỏng ở đầu/cuối shot) hoặc khoá `value` = giây,
//    sim:[{shot,u,t}] = đồng hồ mô phỏng của một cú máy dài (tua lùi được), fewer:{n, brake_at, sim, from, to, back:[{shot,u},{shot,u}]} = nhấc bớt xe rồi thả lại,
//    brake_at (giây xe 0 chạm phanh), mark:[số xe luôn màu nhấn], dim 0..1 (mờ các xe khác), slow_color, color}
// Neo cho lớp số liệu: of:'<id>', index: 0..n−1 (một xe) | 'jam' (tâm cụm xe chậm).
import { channel } from '../flight_camera.js';
import { carGeometry, carMaterials, makeCar } from './car_kit.js';
import { tracksOf } from './motion_laws.js';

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

/** `highway_jam` — cùng mô hình lái xe đó trên một đoạn cao tốc thẳng (đường vòng rất dài cắt ra): sóng phanh tự sinh rồi lùi về phía sau.
 *    {n, length_m, unit (đơn vị cảnh mỗi mét), lanes:[{lane, shift (m), brake_at}], center:{t, s}: lúc t giây tâm cụm kẹt nằm ở s mét phía trước, tracks:{t} = giây mô phỏng, paint:[màu]}
 *  Xe chạy về −z; làn k cách tim đường (k + ½)·3,6 + 1,6 m, khớp với phông `highway`. Neo: 'jam' (tâm cụm ở làn đầu tiên) | số xe của làn đầu. */
export function highwayJam(ctx, p) {
  const { THREE } = ctx, M = { ...(((ctx.job || {}).minimal || {}).traffic || {}) }, n = p.n ?? 34, L = p.length_m ?? 356, k = p.unit ?? 0.15, c = { t: 37, s: 0, ...(p.center || {}) }, g = new THREE.Group(); ctx.world.add(g);
  const along = tracksOf(p, { t: c.t }).t, T = Math.max(c.t, ...((p.tracks || {}).t || []).map((q) => q.v)) + 0.6, geo = carGeometry(THREE), mats = carMaterials(ctx), soft = (e) => { const q = Math.max(0, Math.min(1, e)); return q * q * (3 - 2 * q); };
  const read = (A, dt, t, i) => { const u = Math.max(0, Math.min(A.length - 1.001, t / dt)), j = Math.floor(u); return A[j][i] + (A[j + 1][i] - A[j][i]) * (u - j); }, wrap = (x) => ((x + L / 2) % L + L) % L - L / 2;
  const jamOf = (q, t) => { let C = 0, S = 0; for (let i = 0; i < n; i++) { const w = soft((M.slow_hi - read(q.V, q.dt, t, i) * 3.6) / (M.slow_hi - M.slow_lo)), a = read(q.X, q.dt, t, i) / L * TAU; C += w * Math.cos(a); S += w * Math.sin(a); } return Math.atan2(S, C) / TAU * L; };
  const lanes = (p.lanes || [{ lane: 1 }, { lane: 0, shift: 6 }, { lane: 2, shift: -9 }]).map((o, r) => { const q = simulateRing({ ...M, n, L, v0: (p.start_kmh ?? 30) / 3.6, T, ...(o.brake_at === undefined ? {} : { brake_at: o.brake_at }) }); return { ...q, x: ((o.lane + 0.5) * 3.6 + 1.6) * k, off: c.s + (o.shift || 0) - jamOf(q, c.t), cars: Array.from({ length: n }, (_, i) => { const m = makeCar(ctx, geo, mats, { color: (p.paint || ['group_1'])[(i * 5 + r * 3) % (p.paint || [0]).length], seed: i + r * 50 }); m.g.scale.setScalar(k); m.g.rotation.y = Math.PI / 2; g.add(m.g); m.g.traverse((e) => { e.userData.noFrame = true; }); return m; }) }; });
  const spot = (q, t, i) => wrap(read(q.X, q.dt, t, i) + q.off);
  const update = (f) => { const t = along(f); for (const q of lanes) q.cars.forEach((m, i) => { const v = read(q.V, q.dt, t, i), d = (v - read(q.V, q.dt, t + 0.25, i)) / 0.25; m.g.position.set(q.x, 0, -spot(q, t, i) * k); m.set({ brake: Math.max(soft((d - 0.35) / 1.2), soft((9 - v * 3.6) / 7)), roll: read(q.X, q.dt, t, i), lights: 1 }); }); };
  update(0);
  return { g, noBlob: true, tick: update, anchorAt: (idx, f) => { const q = lanes[0], t = along(f), s = idx === 'jam' ? wrap(jamOf(q, t) + q.off) : spot(q, t, Number(idx)); return { at: [q.x, 0, -s * k], forward: [0, 0, -1] }; } };
}
