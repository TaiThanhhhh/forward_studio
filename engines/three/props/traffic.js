// `traffic_ring` — xe chạy vòng tròn theo mô hình "vận tốc tối ưu" (mỗi người lái chỉ chỉnh tốc độ theo khoảng trống trước mặt).
// Không vẽ tay cụm kẹt: xe 0 chạm phanh một nhịp rồi cụm tự sinh ra và lùi ngược chiều. Hằng số ở config/minimal_studio.json → traffic,
// chỉnh để khớp số đo thật (Tadaki 2013: tự do ~40 km/h, cụm lùi ~20 km/h). Tất định: cùng tham số → cùng đường đi.
//   {type:'traffic_ring', n, length_m, start_kmh, r (bán kính vẽ), t0, t1 (giây mô phỏng ở đầu/cuối shot) hoặc khoá `value` = giây,
//    brake_at (giây xe 0 chạm phanh), mark:[số xe luôn màu nhấn], dim 0..1 (mờ các xe khác), slow_color, color}
// Neo cho lớp số liệu: of:'<id>', index: 0..n−1 (một xe) | 'jam' (tâm cụm xe chậm).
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

function carGeometry(THREE, len, wid) {
  const h = len * 0.17, s = new THREE.Shape(), q = len / 2;          // thân nhìn nghiêng, bo tròn; không theo mẫu xe nào
  s.moveTo(-q * 0.94, 0); s.lineTo(q * 0.94, 0); s.quadraticCurveTo(q, 0, q, h * 0.45); s.quadraticCurveTo(q * 0.98, h * 0.9, q * 0.6, h);
  s.lineTo(-q * 0.8, h); s.quadraticCurveTo(-q, h, -q, h * 0.5); s.quadraticCurveTo(-q, 0, -q * 0.94, 0);
  const t = new THREE.Shape();
  t.moveTo(-q * 0.66, 0); t.lineTo(q * 0.42, 0); t.quadraticCurveTo(q * 0.2, h * 0.8, q * 0.02, h * 0.86); t.lineTo(-q * 0.38, h * 0.86); t.quadraticCurveTo(-q * 0.6, h * 0.8, -q * 0.66, 0);
  const ex = (sh, w) => { const bv = w * 0.12, g = new THREE.ExtrudeGeometry(sh, { depth: w - bv * 2, bevelEnabled: true, bevelSize: bv * 0.6, bevelThickness: bv, bevelSegments: 4, curveSegments: 10 }); g.translate(0, bv * 0.6, -(w - bv * 2) / 2); return g; };
  return { body: ex(s, wid), top: ex(t, wid * 0.82), h };
}

export function trafficRing(ctx, p) {
  const { THREE } = ctx, M = { ...(((ctx.job || {}).minimal || {}).traffic || {}) }, n = p.n ?? 22, L = p.length_m ?? 230, R = p.r ?? 3, k = R * TAU / L;
  const t0 = p.t0 ?? 0, t1 = p.t1 ?? t0 + 5, keyT = [t0, t1, p.value ?? 0, ...(p.keys || []).map((q) => q.value ?? 0)];
  const v0 = (p.start_kmh ?? 30) / 3.6, sim = simulateRing({ ...M, ...(p.brake_at !== undefined ? { brake_at: p.brake_at } : {}), n, L, v0, T: Math.max(...keyT) + 0.2 });
  const g = new THREE.Group(); ctx.world.add(g);
  const geo = carGeometry(THREE, (p.car_m ?? M.car_m) * k * (p.car_scale ?? 1), 1.8 * k * (p.car_scale ?? 1));
  const cBase = new THREE.Color(ctx.C(p.color || 'group_1')), cSlow = new THREE.Color(ctx.C(p.slow_color || 'mean_b')), cMark = new THREE.Color(ctx.C(p.mark_color || 'accent')), cBg = new THREE.Color(ctx.C(((ctx.job || {}).world || {}).bg || '#17191e')), glass = new THREE.Color(ctx.C('iron'));
  const marks = new Set(p.mark || []), cars = Array.from({ length: n }, () => {
    const c = new THREE.Group(), mb = ctx.toon(p.color || 'group_1').clone(), mt = ctx.toon('iron').clone();
    const b = new THREE.Mesh(geo.body, mb), t = new THREE.Mesh(geo.top, mt); t.position.y = geo.h; for (const q of [b, t]) { q.castShadow = q.receiveShadow = true; } c.add(b, t); g.add(c); return { c, mb, mt };
  });
  const S = { value: null, dim: p.dim ?? 0 };
  const simT = (f) => S.value ?? t0 + (t1 - t0) * Math.max(0, Math.min(1, f / Math.max(1, ((ctx.job || {}).frames || 2) - 1)));
  const read = (A, t, i) => { const u = Math.max(0, Math.min(sim.X.length - 1.001, t / sim.dt)), j = Math.floor(u); return A[j][i] + (A[j + 1][i] - A[j][i]) * (u - j); };
  // góc tăng = chạy NGƯỢC chiều kim đồng hồ khi nhìn từ trên xuống
  const angle = (x) => x / L * TAU, spot = (a, rr = R) => [Math.cos(a) * rr, 0, -Math.sin(a) * rr];
  const slow = (v) => { const e = Math.max(0, Math.min(1, (M.slow_hi - v * 3.6) / (M.slow_hi - M.slow_lo))); return e * e * (3 - 2 * e); };
  const jamAngle = (t) => { let c = 0, s = 0; for (let i = 0; i < n; i++) { const w = slow(read(sim.V, t, i)), a = angle(read(sim.X, t, i)); c += w * Math.cos(a); s += w * Math.sin(a); } return Math.atan2(s, c); };
  const update = (f) => {
    const t = simT(f);
    for (let i = 0; i < n; i++) {
      const a = angle(read(sim.X, t, i)), q = cars[i], e = slow(read(sim.V, t, i)), d = marks.has(i) ? 0 : S.dim;
      q.c.position.set(...spot(a)); q.c.rotation.y = a + Math.PI / 2;
      q.mb.color.copy(marks.has(i) ? cMark : cBase).lerp(cSlow, marks.has(i) ? 0 : e).lerp(cBg, d); q.mt.color.copy(glass).lerp(cBg, d * 0.7);
    }
  };
  update(0);
  return { g, noBlob: true, tick: update, set: { value: (v) => { S.value = v; }, dim: (v) => { S.dim = v; } }, sim,
    anchorAt: (idx, f, dr = 0) => { const t = simT(f), a = idx === 'jam' ? jamAngle(t) : angle(read(sim.X, t, Number(idx))); return { at: spot(a, R + dr), forward: [-Math.sin(a), 0, -Math.cos(a)] }; } };
}
