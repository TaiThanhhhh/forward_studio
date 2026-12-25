// Ngôn ngữ máy quay phim cho cú máy liền (D-043) — số liệu ở config/minimal_studio.json → cinema. Mọi hàm tất định theo frame.
//   operator: máy có người cầm (trôi rất nhẹ, đúng số nguyên vòng nên video vẫn khép kín)
//   shutter : màn trập 180° — chỉ trộn khung con ở frame mà hình lướt nhanh, càng nhanh càng nhiều khung con
//   wipe    : cắt giấu — một vật tối lướt sát ống kính, đổi nơi đúng lúc nó che kín (`cuts: [{shot, scene, via:'wipe'}]`)
const TAU = Math.PI * 2, RAD = Math.PI / 180, clamp = (v, a, b) => Math.max(a, Math.min(b, v));

/** Dời máy quanh điểm nhìn một góc rất nhỏ → tiền cảnh và hậu cảnh trượt lên nhau (thị sai), không phải rung cả khung hình. */
export function operator(cam, F, total, fps, q) {
  if (!q || !q.deg) return cam;
  const sec = total / fps, w = (hz, ph) => Math.sin(TAU * Math.max(1, Math.round(hz * sec)) * F / total + ph), [a, b, c] = q.hz;
  const d = cam.pos.map((v, i) => v - cam.look[i]), L = Math.hypot(...d) || 1, k = L * q.deg * RAD;
  const rt = [d[2], 0, -d[0]], n = Math.hypot(...rt) || 1, x = k * (0.62 * w(a, 0.4) + 0.38 * w(b, 2.2)), y = k * 0.6 * (0.7 * w(b, 1.1) + 0.3 * w(c, 4.0));
  return { ...cam, pos: [cam.pos[0] + rt[0] / n * x, cam.pos[1] + y, cam.pos[2] + rt[2] / n * x], roll: (cam.roll || 0) + (q.roll || 0) * w(a, 3.1) };
}

/** Số khung con cho một frame lướt `px` điểm ảnh/frame; 1 = vẽ thường. Vật lướt nửa quãng đó trong lúc màn trập mở. */
export const subframes = (px, q) => (q && px >= q.min_px ? clamp(Math.ceil(px * q.angle / 360 / q.step_px), 3, q.max_n) : 1);

/** Vị trí vật che ở frame f của cảnh dài N: tâm theo bề ngang khung (0 = giữa) và độ phủ; null = không có vật che. */
export function wipeAt(f, N, { wipe_in, wipe_out } = {}, q) {
  if (!q) return null;
  const n = q.frames, dir = wipe_out && f > N - 1 - n ? wipe_out : wipe_in && f < n ? wipe_in : 0;
  if (!dir) return null;
  const p = wipe_out && f > N - 1 - n ? 0.5 * (f - (N - 1 - n)) / (n + 0.5) : 0.5 + 0.5 * (f + 0.5) / (n + 0.5);
  return { x: dir * (1 - 2 * p) * (1 + q.width) / 2, p };
}

/** Vẽ vật che lên canvas 2D: khối tối, hai mép mềm vì ngoài vùng nét và đang lướt nhanh. */
export function drawWipe(g, W, H, at, q) {
  const w = q.width * W, x0 = W / 2 + at.x * W - w / 2, s = q.soft / q.width, gr = g.createLinearGradient(x0, 0, x0 + w, H * 0.05);
  const edge = [0, 0.125, 0.25, 0.375, 0.5, 0.625, 0.75, 0.875, 1], mix = (k) => q.rgb.map((v, i) => Math.round(v + (q.rim[i] - v) * k));
  const stop = (t, k) => gr.addColorStop(t, `rgba(${mix(1 - k).join(',')},${k * k * (3 - 2 * k)})`);       // mép ngoài ăn sáng, lõi tối
  for (const k of edge) stop(k * s, k);
  for (const k of [...edge].reverse()) stop(1 - k * s, k);
  g.save(); g.globalAlpha = 1; g.globalCompositeOperation = 'source-over'; g.fillStyle = gr; g.fillRect(0, 0, W, H); g.restore();
}
