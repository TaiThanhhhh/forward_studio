// Phát động tác quay thật (D-042) lên khung xương người mẫu và đám đông. Dữ liệu: config/mocap_clips.json, sinh bởi
// scripts/import_mocap.py từ Universal Animation Library (Quaternius, CC0 1.0); adapter chỉ nhúng những động tác shot dùng.
const PARTS = (J) => [J.root, J.torso, J.head, J.armL.sh, J.armL.el, J.armR.sh, J.armR.el, J.legL.hip, J.legL.knee, J.legL.foot, J.legR.hip, J.legR.knee, J.legR.foot];
export const ARMS_AT = [3, 4, 5, 6];                       // hai tay trong PARTS

/** Pha lúc t giây ở đúng tốc độ gốc (động tác lặp: số vòng; một lần: 0..1). */
export const phaseAt = (c, t) => (t * c.fps) / (c.loop ? c.n : c.n - 1);

/** Hai khung liền nhau và tỉ lệ trộn ở pha `u`; động tác một lần giữ nguyên khung cuối. */
export function frameAt(c, u) {
  const x = c.loop ? (((u % 1) + 1) % 1) * c.n : Math.max(0, Math.min(1, u)) * (c.n - 1), i = Math.min(c.n - 1, Math.floor(x));
  return [i, c.loop ? (i + 1) % c.n : Math.min(c.n - 1, i + 1), x - i];
}

/** Góc xoay [x, y, z, w] của khớp thứ `n` (trong khung) ở pha `u`, đi đường ngắn giữa hai khung. */
export function turnAt(c, u, n) {
  const [i, j, k] = frameAt(c, u), N = c.upper ? 6 : 13, a = (i * N + n) * 4, b = (j * N + n) * 4, R = c.rot;
  let dot = 0; for (let q = 0; q < 4; q++) dot += R[a + q] * R[b + q];
  const v = [0, 1, 2, 3].map((q) => R[a + q] * (1 - k) + R[b + q] * k * (dot < 0 ? -1 : 1)), len = Math.hypot(...v);
  return v.map((x) => x / len);
}

/** Đặt tư thế ở pha `u`: cả người (gồm vị trí hông), thân trên nếu động tác là `upper`, hoặc chỉ các khớp `only`; k < 1 = trộn với dáng đang có. */
export function applyClip(J, c, u, only = null, k = 1) {
  const P = PARTS(J), first = c.upper ? 1 : 0;
  if (!only && !c.upper) { const [i, j, m] = frameAt(c, u); J.root.position.set(...[0, 1, 2].map((q) => c.pos[i * 3 + q] * (1 - m) + c.pos[j * 3 + q] * m)); }
  for (const n of only || Array.from({ length: c.upper ? 6 : 13 }, (_, q) => q + first)) { const q = P[n].quaternion, was = k < 1 ? q.clone() : null; q.set(...turnAt(c, u, n - first)); if (was) q.copy(was.slerp(q, k)); }
}

/** Tay của người đang đi (thay tay của `gait`): theo quãng đường `dist` nên luôn ngược chân; vòng gốc bắt đầu lúc chân phải chạm gót, vòng của kênh lúc chân trái. */
export const swingArms = (J, clips, dist, S, k = 1) => { if (clips && clips.walk_arms) applyClip(J, clips.walk_arms, dist / S - 0.5, ARMS_AT, k); };
