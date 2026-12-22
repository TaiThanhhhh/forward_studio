// Da, mặt, mõm và khối thân của sinh vật — tách từ engines/three/creatures.js (PHẦN F2); creatures.js vẫn là cửa vào và re-export.
import * as THREE from '../../../vendor/three/three.module.js';

// dáng → biểu cảm mặc định khi storyboard không ghi expr
export const GAIT_EXPR = { idle: 'neutral', walk: 'neutral', trot: 'happy', run: 'happy', sniff: 'sniff', sit: 'happy', jump: 'happy',
  hop: 'happy', wag: 'happy', eat: 'happy', sleep: 'sleepy', fall: 'shock', swim: 'neutral' };
export const CYCLIC = { walk: [1.5, 1.6], trot: [2.2, 2.4], run: [3.4, 3.1], swim: [2.0, 1.4] };   // [sải chân × leg, nhịp tại chỗ Hz]
export const WAG = { idle: [0.25, 0.7], walk: [0.3, 1.6], trot: [0.35, 2.2], run: [0.2, 3], sniff: [0.55, 2.2], sit: [0.35, 1.4],
  jump: [0.3, 2], hop: [0.3, 2], wag: [0.95, 3.6], eat: [0.3, 1.2], sleep: [0.04, 0.3], fall: [0.1, 1], swim: [0.6, 2.4] };

export const HAS_DOM = typeof document !== 'undefined';
export const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const lerp = (a, b, t) => a + (b - a) * t;
export const smooth = (t) => { const x = clamp(t); return x * x * (3 - 2 * x); };
export const TAU = Math.PI * 2;
export const wrapA = (a) => Math.atan2(Math.sin(a), Math.cos(a));
export const fract = (x) => x - Math.floor(x);
export const hash = (i, s = 1) => fract(Math.sin(i * 127.1 + s * 311.7) * 43758.5453);

// ----------------------------------------------------------------------------------------------------------------------
// texture vẽ bằng code (mặt nhìn thẳng, thân quấn quanh trục) — độ phân giải theo look (ctx.texPx), lọc theo look
// ----------------------------------------------------------------------------------------------------------------------
export const cv = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return [c, c.getContext('2d')]; };
export const shade = (hex, k) => {           // k < 1 tối hơn, > 1 sáng hơn (giữ sắc độ)
  const n = parseInt(hex.slice(1, 7), 16), f = (v) => Math.max(0, Math.min(255, Math.round(k < 1 ? v * k : v + (255 - v) * (k - 1))));
  return `#${[(n >> 16) & 255, (n >> 8) & 255, n & 255].map((v) => f(v).toString(16).padStart(2, '0')).join('')}`;
};
export const mixHex = (a, b, t) => {
  const na = parseInt(a.slice(1, 7), 16), nb = parseInt(b.slice(1, 7), 16);
  const ch = (sh) => Math.max(0, Math.min(255, Math.round(lerp((na >> sh) & 255, (nb >> sh) & 255, t)))).toString(16).padStart(2, '0');
  return `#${ch(16)}${ch(8)}${ch(0)}`;
};
const ell = (g, x, y, rx, ry, rot = 0) => { g.beginPath(); g.ellipse(x, y, Math.max(0.1, rx), Math.max(0.1, ry), rot, 0, TAU); };
const speckle = (g, w, h, base, seed, n = 60, k = 0.06) => {   // vân lông/da nhẹ (tất định) → texture "vẽ tay" thời 90
  for (let i = 0; i < n; i++) {
    g.fillStyle = shade(base, hash(i, seed) < 0.5 ? 1 - k : 1 + k);
    ell(g, hash(i, seed + 1) * w, hash(i, seed + 2) * h, w * (0.01 + 0.02 * hash(i, seed + 3)), h * (0.02 + 0.03 * hash(i, seed + 4)));
    g.fill();
  }
};

/** Thân: u quanh trục (bụng ở u = 0.5), v dọc thân (0 = đuôi, 1 = đầu; canvas y = 0 là đầu). */
export function paintBody(T, H, pattern, c, seed) {
  const [cn, g] = cv(T, H);
  g.fillStyle = c.body; g.fillRect(0, 0, T, H);
  speckle(g, T, H, c.body, seed, 70, 0.05);
  const band = (x0, w, col, soft = 0.12) => {
    const gr = g.createLinearGradient((x0 - w / 2 - soft) * T, 0, (x0 + w / 2 + soft) * T, 0);
    gr.addColorStop(0, col + '00'); gr.addColorStop(soft / (w + 2 * soft), col); gr.addColorStop(1 - soft / (w + 2 * soft), col); gr.addColorStop(1, col + '00');
    g.fillStyle = gr; g.fillRect((x0 - w / 2 - soft) * T, 0, (w + 2 * soft) * T, H);
  };
  if (pattern === 'belly' || pattern === 'mask') band(0.5, 0.26, c.belly);
  if (pattern === 'tux') band(0.5, 0.42, c.belly, 0.04);
  if (pattern === 'mask') { g.fillStyle = c.belly; ell(g, 0.5 * T, 0.05 * H, 0.3 * T, 0.22 * H); g.fill(); }
  if (pattern === 'saddle') { band(0, 0.3, c.patch || shade(c.body, 0.6)); band(1, 0.3, c.patch || shade(c.body, 0.6)); }
  if (pattern === 'patches') {
    g.fillStyle = c.patch;
    for (let i = 0; i < 7; i++) {
      const x = hash(i, seed + 9) * T, y = (0.1 + 0.8 * hash(i, seed + 10)) * H, r = (0.08 + 0.08 * hash(i, seed + 11)) * T;
      if (Math.abs(x / T - 0.5) < 0.12) continue;                       // bụng trắng
      for (let k = 0; k < 4; k++) { ell(g, x + (hash(k, i + seed) - 0.5) * r, y + (hash(k, i + seed + 5) - 0.5) * r * 0.8, r * 0.6, r * 0.5, hash(k, i)); g.fill(); }
    }
  }
  if (pattern === 'stripes') {
    g.strokeStyle = c.patch; g.lineCap = 'round';
    for (let i = 1; i < 7; i++) {
      const y = (i / 7) * H; g.lineWidth = H * 0.035;
      for (const [a, b] of [[-0.02, 0.33], [0.67, 1.02]]) {
        g.beginPath(); g.moveTo(a * T, y + H * 0.02); g.quadraticCurveTo((a + b) / 2 * T, y - H * 0.03, b * T, y + H * 0.02); g.stroke();
      }
    }
  }
  return cn;
}

/** Mặt nhìn thẳng (canvas vuông, đường tròn đầu bán kính 0.49): mắt + lông mày (+ miệng khi không có mõm). */
export function paintFace(T, F, st) {
  const [cn, g] = cv(T, T), c = F.c, s = (v) => v * T, ed = !!F.editorial;
  g.fillStyle = c.head; g.fillRect(0, 0, T, T);
  speckle(g, T, T, c.head, F.seed, ed ? 12 : 26, ed ? 0.02 : 0.04);
  if (F.mask) { g.fillStyle = c.belly; ell(g, s(0.5), s(0.74), s(0.3), s(0.2)); g.fill(); }
  if (F.blush && !ed) { g.fillStyle = c.blush + '99'; for (const k of [-1, 1]) { ell(g, s(0.5 + k * 0.25), s(0.6), s(0.07), s(0.04)); g.fill(); } }
  const e = st.expr, er = F.r, lineW = Math.max(1.2, s(0.025));
  const eye = (k) => {
    const cx = s(0.5 + k * F.gap), cy = s(F.y), rx = s(er * (e === 'shock' ? 1.12 : 0.92)), ry = s(er * (e === 'shock' ? 1.2 : 1.05));
    const closed = st.blink >= 1 || e === 'sniff' || (e === 'wink' && k > 0) || st.sleep;
    g.lineCap = 'round'; g.lineJoin = 'round';
    if (ed) {                                        // mắt editorial tối giản: chấm tối tinh gọn, không lòng trắng googly/đốm sáng
      if (closed) {
        g.strokeStyle = c.pupil; g.lineWidth = lineW * 0.85; g.beginPath();
        g.moveTo(cx - rx * 0.55, cy); g.lineTo(cx + rx * 0.55, cy); g.stroke(); return;
      }
      const dr = s(er * (e === 'shock' ? 0.48 : 0.42));
      const px = cx + st.look[0] * rx * 0.22, py = cy + st.look[1] * ry * 0.18 + (e === 'sad' ? dr * 0.15 : 0);
      g.fillStyle = c.pupil; ell(g, px, py, dr, dr * 1.08); g.fill();
      const lid = Math.max(st.blink >= 0.5 ? 0.55 : 0, e === 'sleepy' ? 0.48 : 0, e === 'angry' ? 0.28 : 0);
      if (lid > 0) {
        const tilt = e === 'angry' ? 0.3 : 0, yl = py - dr + 2 * dr * lid;
        g.fillStyle = c.head; g.beginPath();
        g.moveTo(px - dr * 1.4, py - dr * 1.5); g.lineTo(px + dr * 1.4, py - dr * 1.5);
        g.lineTo(px + dr * 1.4, yl + k * tilt * dr); g.lineTo(px - dr * 1.4, yl - k * tilt * dr); g.closePath(); g.fill();
      }
      return;
    }
    if (closed) {                                    // mắt nhắm: ∩ (vui/đánh hơi) hoặc ⌣ (ngủ/chớp)
      const happy = e === 'sniff' || e === 'wink' || e === 'happy' || e === 'love';
      g.strokeStyle = c.pupil; g.lineWidth = lineW * 1.25; g.beginPath();
      if (happy && !st.sleep && st.blink < 1) g.arc(cx, cy + ry * 0.35, rx * 0.85, Math.PI * 1.15, Math.PI * 1.85);
      else g.arc(cx, cy - ry * 0.25, rx * 0.85, Math.PI * 0.15, Math.PI * 0.85);
      g.stroke(); return;
    }
    if (e === 'love') {                              // mắt tim
      g.fillStyle = c.heart; const r = rx * 0.75;
      g.beginPath(); g.moveTo(cx, cy + r * 0.9); g.bezierCurveTo(cx - r * 1.6, cy - r * 0.2, cx - r * 0.6, cy - r * 1.3, cx, cy - r * 0.45);
      g.bezierCurveTo(cx + r * 0.6, cy - r * 1.3, cx + r * 1.6, cy - r * 0.2, cx, cy + r * 0.9); g.fill(); return;
    }
    g.fillStyle = c.eye; ell(g, cx, cy, rx, ry); g.fill();
    g.strokeStyle = c.brow; g.lineWidth = lineW * 0.6; ell(g, cx, cy, rx, ry); g.stroke();
    const pr = Math.min(rx, ry) * (e === 'shock' ? 0.42 : 0.62);
    const px = cx + st.look[0] * rx * 0.38, py = cy + st.look[1] * ry * 0.3 + (e === 'sad' ? ry * 0.15 : 0);
    g.save(); ell(g, cx, cy, rx, ry); g.clip();
    g.fillStyle = c.pupil; ell(g, px, py, pr, pr * 1.06); g.fill();
    g.fillStyle = '#FFFFFF'; ell(g, px - pr * 0.36, py - pr * 0.4, pr * 0.34, pr * 0.34); g.fill();   // chấm sáng
    ell(g, px + pr * 0.32, py + pr * 0.36, pr * 0.14, pr * 0.14); g.fill();
    // mí trên: nửa nhắm (chớp 0.5 / buồn ngủ) hoặc nghiêng theo cảm xúc (giận: phía trong thấp; buồn: phía ngoài thấp)
    const lid = Math.max(st.blink >= 0.5 ? 0.55 : 0, e === 'sleepy' ? 0.5 : 0, e === 'angry' ? 0.3 : 0, e === 'sad' ? 0.25 : 0);
    if (lid > 0) {
      const tilt = e === 'angry' ? 0.35 : e === 'sad' ? -0.3 : 0, yl = cy - ry + 2 * ry * lid;
      g.fillStyle = c.head; g.beginPath();
      g.moveTo(cx - rx * 1.2, cy - ry * 1.3); g.lineTo(cx + rx * 1.2, cy - ry * 1.3);
      g.lineTo(cx + rx * 1.2, yl + k * tilt * ry); g.lineTo(cx - rx * 1.2, yl - k * tilt * ry); g.closePath(); g.fill();
      g.strokeStyle = c.brow; g.lineWidth = lineW * 0.8; g.beginPath(); g.moveTo(cx - rx * 1.1, yl - k * tilt * ry); g.lineTo(cx + rx * 1.1, yl + k * tilt * ry); g.stroke();
    }
    g.restore();
  };
  eye(-1); eye(1);
  // lông mày: [nâng (âm = lên), nghiêng phía trong (dương = nhíu)]
  const B = { neutral: [0, 0], happy: [-0.04, -0.01], shock: [-0.08, -0.02], sad: [-0.03, -0.06], angry: [0.01, 0.07],
    sleepy: [0.02, 0], sniff: [-0.02, 0], love: [-0.04, 0], wink: [-0.02, 0.02] }[e] || [0, 0];
  if (F.brows !== false) {
    g.strokeStyle = c.brow; g.lineWidth = lineW * (ed ? 0.82 : 1.3); g.lineCap = 'round';
    for (const k of [-1, 1]) {
      const cx = s(0.5 + k * F.gap), y0 = s(F.y - er * (ed ? 1.12 : 1.55) + B[0] * (ed ? 0.7 : 1));
      const bw = s(er * (ed ? 0.62 : 0.85));
      g.beginPath(); g.moveTo(cx - k * bw, y0 + s(B[1] * (ed ? 0.7 : 1))); g.lineTo(cx + k * bw, y0 - s(B[1] * (ed ? 0.3 : 0.4))); g.stroke();
    }
  }
  if (F.mouth) paintMouth(g, T, s(0.5), s(F.my), s(F.wide ? 0.2 : 0.1), st, c, lineW, ed);
  return cn;
}

/** Miệng theo biểu cảm (dùng cho mặt người/ếch/cá và cho mõm). w = nửa bề rộng (px). */
function paintMouth(g, T, x, y, w, st, c, lw, editorial = false) {
  const e = st.expr, open = st.jaw > 0.5 || e === 'happy' || e === 'love';
  g.lineCap = 'round'; g.lineJoin = 'round'; g.strokeStyle = c.mouth; g.fillStyle = c.mouth; g.lineWidth = lw * (editorial ? 0.85 : 1.2);
  if (editorial) {
    if (e === 'shock') { ell(g, x, y + w * 0.1, w * 0.24, w * 0.32); g.fill(); return; }
    if (e === 'sad' || e === 'angry') { g.beginPath(); g.moveTo(x - w * 0.65, y + w * 0.18); g.quadraticCurveTo(x, y - w * 0.15, x + w * 0.65, y + w * 0.18); g.stroke(); return; }
    if (e === 'happy' || e === 'love') { g.beginPath(); g.moveTo(x - w * 0.72, y); g.quadraticCurveTo(x, y + w * 0.42, x + w * 0.72, y); g.stroke(); return; }
    g.beginPath(); g.moveTo(x - w * 0.55, y + w * 0.04); g.lineTo(x + w * 0.55, y + w * 0.04); g.stroke();
    return;
  }
  if (e === 'shock') { ell(g, x, y + w * 0.15, w * 0.42, w * 0.55); g.fill(); return; }
  if (e === 'sad' || e === 'angry') { g.beginPath(); g.arc(x, y + w * 0.9, w * 0.8, Math.PI * 1.2, Math.PI * 1.8); g.stroke(); return; }
  if (e === 'sleepy' || (e === 'sniff' && !open)) { ell(g, x, y + w * 0.1, w * 0.22, w * 0.16); g.fill(); return; }
  if (open) {                                      // cười há miệng + lưỡi
    g.beginPath(); g.moveTo(x - w, y - w * 0.1); g.quadraticCurveTo(x, y + w * 1.25, x + w, y - w * 0.1); g.closePath(); g.fill();
    g.save(); g.clip(); g.fillStyle = c.tongue; ell(g, x, y + w * 0.75, w * 0.5, w * 0.38); g.fill(); g.restore();
    return;
  }
  g.beginPath(); g.moveTo(x - w, y); g.quadraticCurveTo(x, y + w * 0.6, x + w, y); g.stroke();      // cười mỉm
}

/** Mõm nhìn thẳng: màu mõm + miệng "ω" dưới mũi + (lỗ mũi / ria) — miệng đổi theo biểu cảm. */
export function paintSnout(T, F, st) {
  const [cn, g] = cv(T, T), c = F.c, s = (v) => v * T, lw = Math.max(1.2, s(0.03)), ed = !!F.editorial;
  g.fillStyle = c.snout; g.fillRect(0, 0, T, T);
  speckle(g, T, T, c.snout, F.seed + 7, ed ? 6 : 12, ed ? 0.02 : 0.04);
  if (F.nostrils) { g.fillStyle = shade(c.snout, 0.45); for (const k of [-1, 1]) { ell(g, s(0.5 + k * 0.15), s(0.42), s(0.055), s(0.08)); g.fill(); } }
  if (F.whiskers) {
    g.strokeStyle = shade(c.snout, 0.55); g.lineWidth = lw * 0.5;
    for (const k of [-1, 1]) for (let i = 0; i < 3; i++) { g.beginPath(); g.moveTo(s(0.5 + k * 0.2), s(0.56 + i * 0.05)); g.lineTo(s(0.5 + k * 0.48), s(0.5 + i * 0.09)); g.stroke(); }
  }
  if (F.mouth === false) return cn;
  if (ed) {
    g.strokeStyle = shade(c.snout, 0.42); g.lineCap = 'round'; g.lineWidth = lw * 0.7;
    g.beginPath(); g.moveTo(s(0.38), s(0.68)); g.quadraticCurveTo(s(0.5), s(0.71), s(0.62), s(0.68)); g.stroke();
    return cn;
  }
  const e = st.expr, y = s(0.66), w = s(0.17), open = st.jaw > 0.5 || e === 'happy' || e === 'love';
  g.strokeStyle = c.mouth; g.fillStyle = c.mouth; g.lineCap = 'round'; g.lineWidth = lw;
  if (!F.nostrils) { g.beginPath(); g.moveTo(s(0.5), s(0.46)); g.lineTo(s(0.5), y); g.stroke(); }
  if (open && e !== 'shock') {
    g.beginPath(); g.moveTo(s(0.5) - w * 1.1, y - w * 0.15); g.quadraticCurveTo(s(0.5), y + w * 1.5, s(0.5) + w * 1.1, y - w * 0.15); g.closePath(); g.fill();
    g.save(); g.clip(); g.fillStyle = c.tongue; ell(g, s(0.5), y + w * 0.95, w * 0.6, w * 0.5); g.fill(); g.restore();
  } else if (e === 'shock') { ell(g, s(0.5), y + w * 0.3, w * 0.4, w * 0.55); g.fill(); }
  else if (e === 'sad' || e === 'angry') { g.beginPath(); g.arc(s(0.5), y + w * 1.1, w * 0.9, Math.PI * 1.2, Math.PI * 1.8); g.stroke(); }
  else { for (const k of [-1, 1]) { g.beginPath(); g.arc(s(0.5) + k * w * 0.5, y, w * 0.5, 0, Math.PI, false); g.stroke(); } }   // ω
  return cn;
}

/** Mũi bóng: đen + chấm sáng (editorial: lì tinh tế, không bóng loáng hoạt hình). */
export function paintNose(T, col, editorial = false) {
  const [cn, g] = cv(T, T);
  g.fillStyle = col; g.fillRect(0, 0, T, T);
  g.fillStyle = editorial ? 'rgba(255,255,255,0.22)' : 'rgba(255,255,255,0.85)';
  ell(g, T * 0.38, T * 0.3, T * 0.13, T * 0.09, -0.4); g.fill();
  return cn;
}

/** Mai rùa: tấm lục giác. */
export function paintShell(T, c) {
  const [cn, g] = cv(T, T);
  g.fillStyle = c.shell; g.fillRect(0, 0, T, T);
  g.strokeStyle = c.patch; g.lineWidth = T * 0.03;
  for (let j = 0; j < 4; j++) for (let i = 0; i < 4; i++) {
    const cx = (i + (j % 2) * 0.5) * T / 3.5, cy = j * T / 3.5, r = T * 0.13;
    g.beginPath(); for (let k = 0; k <= 6; k++) { const a = k / 6 * TAU; g[k ? 'lineTo' : 'moveTo'](cx + Math.cos(a) * r, cy + Math.sin(a) * r); } g.stroke();
  }
  return cn;
}

// ----------------------------------------------------------------------------------------------------------------------
// hình học
// ----------------------------------------------------------------------------------------------------------------------
/** Nửa cầu trước (z ≥ 0, UV chiếu phẳng từ phía trước → mặt nhìn thẳng) hoặc nửa sau. Cùng đường nối → Gouraud liền. */
export function halfSphere(r, ws, hs, front) {
  const geo = new THREE.SphereGeometry(r, ws, hs, front ? 0 : Math.PI, Math.PI);
  if (front) {
    const pa = geo.attributes.position, uv = geo.attributes.uv;
    for (let i = 0; i < pa.count; i++) uv.setXY(i, 0.5 + 0.49 * pa.getX(i) / r, 0.5 + 0.49 * pa.getY(i) / r);
  }
  return geo;
}
/** Thân tiện dọc trục Z (đuôi → đầu): u quanh trục (bụng u = 0.5), v dọc thân. */
export function latheBody(len, r, rear, front, boxy, rings, segs) {
  const pts = [];
  for (let i = 0; i <= rings; i++) {
    const t = i / rings, k = lerp(rear, front, t) * Math.pow(Math.max(0, Math.sin(Math.PI * t)), 1 / boxy);
    pts.push(new THREE.Vector2(Math.max(1e-4, r * k), -len / 2 + t * len));
  }
  const geo = new THREE.LatheGeometry(pts, segs, Math.PI, TAU);
  geo.rotateX(Math.PI / 2);
  return geo;
}
export const ROLE_DEFAULT = { belly: 'body', snout: 'body', ear: 'body', paw: 'body', tail: 'body', tail_tip: 'tail', head: 'body',
  shell: 'body', fin: 'body', mane: 'body', beak: 'body', ear_in: 'ear', patch: 'body', extra: 'body' };
