// Máy "bay": cả phim là MỘT cú máy, đổi hướng thay cho cắt cảnh (D-039). Mỗi chặng khai điểm nhìn + khoảng cách + góc;
// máy đi qua mọi chặng bằng đường cong đơn điệu (không khựng ở mốc, không vọt lố) và nghiêng nhẹ khi rẽ.
//   flight: [{shot, u, look:[x,y,z] | of:'<id prop>', index, look_offset, dist, elev, azim, lens | fov, roll}]
// azim cộng dồn được (vd. 20 → 380 = quay trọn một vòng). Hàm thuần: test chạy bằng node, không cần three.
const RAD = Math.PI / 180;

/** Độ dốc Fritsch–Carlson: chỗ đổi chiều dốc = 0, chặng chậm nối chặng nhanh thì tự tăng tốc êm. */
function slopes(F, V) {
  const n = F.length, d = [], m = new Array(n).fill(0);
  for (let i = 0; i < n - 1; i++) d.push((V[i + 1] - V[i]) / Math.max(1e-6, F[i + 1] - F[i]));
  if (n === 2) return [d[0], d[0]];
  for (let i = 1; i < n - 1; i++) {
    if (d[i - 1] * d[i] <= 0) continue;
    const h0 = F[i] - F[i - 1], h1 = F[i + 1] - F[i], w1 = 2 * h1 + h0, w2 = h1 + 2 * h0;
    m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i]);
  }
  m[0] = d[0]; m[n - 1] = d[n - 2];
  return m;
}

/** Giá trị + vận tốc (đơn vị/frame) của một kênh tại frame f. */
export function channel(F, V, f) {
  const n = F.length;
  if (n === 1 || f <= F[0]) return [V[0], 0];
  if (f >= F[n - 1]) return [V[n - 1], 0];
  const m = slopes(F, V); let i = 0; while (f > F[i + 1]) i++;
  const L = F[i + 1] - F[i], t = (f - F[i]) / L, t2 = t * t, t3 = t2 * t;
  return [V[i] * (2 * t3 - 3 * t2 + 1) + m[i] * L * (t3 - 2 * t2 + t) + V[i + 1] * (3 * t2 - 2 * t3) + m[i + 1] * L * (t3 - t2),
    ((6 * t2 - 6 * t) * V[i] + (3 * t2 - 4 * t + 1) * m[i] * L + (6 * t - 6 * t2) * V[i + 1] + (3 * t2 - 2 * t) * m[i + 1] * L) / L];
}

/** Đường cong bậc ba tự nhiên: vị trí, vận tốc VÀ gia tốc đều liên tục, nên máy lướt qua mốc không khựng (D-055, `glide: true`).
 *  Đổi lại nó có thể vọt nhẹ quá mốc ở chỗ đổi chiều. */
export function natural(F, V, f) {
  const n = F.length;
  if (n < 3 || f <= F[0] || f >= F[n - 1]) return channel(F, V, f);
  const h = F.slice(1).map((x, i) => Math.max(1e-6, x - F[i])), c = new Array(n).fill(0), d = new Array(n).fill(0), m = new Array(n).fill(0);
  for (let i = 1; i < n - 1; i++) {
    const r = 6 * ((V[i + 1] - V[i]) / h[i] - (V[i] - V[i - 1]) / h[i - 1]), w = 2 * (h[i - 1] + h[i]) - h[i - 1] * c[i - 1];
    c[i] = h[i] / w; d[i] = (r - h[i - 1] * d[i - 1]) / w;
  }
  for (let i = n - 2; i > 0; i--) m[i] = d[i] - c[i] * m[i + 1];
  let i = 0; while (f > F[i + 1]) i++;
  const u = F[i + 1] - f, v = f - F[i], k = h[i], A = V[i] / k - m[i] * k / 6, B = V[i + 1] / k - m[i + 1] * k / 6;
  return [(m[i] * u ** 3 + m[i + 1] * v ** 3) / (6 * k) + A * u + B * v, (m[i + 1] * v * v - m[i] * u * u) / (2 * k) - A + B];
}

/** keys đã có `f` (frame toàn take), `fov`; lookAt(key, f) → điểm nhìn lúc này (vật đang chạy vẫn bám được). */
export function flightAt(keys, f, lookAt, { bank = 0.9, bank_max = 3, glide = false } = {}) {
  const F = keys.map((k) => k.f), at = (V) => (glide ? natural : channel)(F, V, f), P = keys.map((k) => lookAt(k, f));
  const look = [0, 1, 2].map((q) => at(P.map((p) => p[q]))[0]);
  const d = Math.exp(at(keys.map((k) => Math.log(k.dist ?? 4)))[0]);            // log: từ toàn cảnh vào cận không lao vụt ở cuối
  const [az, vAz] = at(keys.map((k) => k.azim ?? 0)), el = at(keys.map((k) => k.elev ?? 14))[0];
  const fov = 2 * Math.atan(Math.exp(at(keys.map((k) => Math.log(Math.tan(k.fov * RAD / 2))))[0])) / RAD;
  const lean = Math.max(-bank_max, Math.min(bank_max, vAz * bank)) * Math.cos(el * RAD);
  return { f, look, fov, roll: at(keys.map((k) => k.roll ?? 0))[0] + lean,
    pos: [look[0] + d * Math.sin(az * RAD) * Math.cos(el * RAD), look[1] + d * Math.sin(el * RAD), look[2] + d * Math.cos(az * RAD) * Math.cos(el * RAD)] };
}
