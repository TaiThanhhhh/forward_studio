// Hàm vẽ dùng chung của các beat — tách từ engines/html/beats.js (PHẦN F2); beats.js vẫn là cửa vào và re-export.


// Beat = "ngữ pháp giải thích" của engine html: mỗi beat nhận params (dữ liệu từ storyboard) và trả về {cues, texts, draw(c)}.
// Beat không biết look: mọi nét đặc trưng (tiêu đề, cột, nhãn, mũi tên, vòng nhấn, mặt đất) gọi qua c.K (looks.js).
// Mốc thời gian tính theo số frame của shot (N, do timeline theo VO quyết định) — không có mốc tuyệt đối nào trong mã;
// params.hit (0..1) cho phép storyboard đặt khoảnh khắc chính đúng vào từ khoá trong lời đọc.
const hd = (P) => ({ kicker: P.kicker, title: P.title, index: P.index, size: P.title_size });
export const names = (...xs) => xs.filter((x) => x !== undefined && x !== null && x !== '').map(String);
export const bob = (c, seed = 0, a = 8) => Math.sin((c.f + seed * 17) * 0.09) * a;      // trôi nhẹ liên tục (không frame nào đứng yên)
export const hasHdr = (P) => !!(P.title || P.kicker || P.index);
export function drawHeader(c, P, k, minimal = false) {
  if (!hasHdr(P)) return c.A.top;
  if (minimal && !P.title && !P.index && P.kicker) {
    c.g.save(); c.g.globalAlpha *= 0.55;
    const kb = c.text(P.kicker, c.A.cx, c.A.top + 28, { size: 24, font: 'mono', role: 'dim', k, enter: 'type', weight: 600 });
    c.g.restore();
    return kb.y1 + 16;
  }
  return c.K.header(c, hd(P), k);
}
export function fitText(c, str, x, sizes, o = {}) {
  let pick = null;
  for (const size of sizes) {
    const b = c.text(str, x, 0, { ...o, size, k: 0 });
    pick = { size, b, h: b.y1 - b.y0 };
    if (!o.maxH || pick.h <= o.maxH) return pick;
  }
  return pick;
}
export const tagY = (c, y) => Math.min(c.A.bottom - 36, y);
// số chữ số thập phân của một giá trị: riêng của mục → chung của beat → tự đếm từ chính giá trị (tối đa 2),
// để 1.33 không bao giờ hiện thành "1" khi người viết quên `decimals`
export const decOf = (o, P, key = 'value') => o.decimals ?? P.decimals ?? Math.min(2, (String(o[key] ?? '').split('.')[1] || '').length);

// ================= VÒNG 10 — bố cục/beat mà DỮ LIỆU lái chuyển động (số thật → số biểu tượng, nhịp tim, quãng chạy…) =================
export const num = (v, d = 0) => { const x = Number(v); return Number.isFinite(x) ? x : d; };
export const fmtV = (c0, v, dec, P) => `${P.prefix || ''}${c0.fmtNum(v, dec)}${P.suffix || ''}`;
export const decN = (x) => (Number.isInteger(x) ? 0 : Math.min(2, (String(x).split('.')[1] || '').length));
export const nice = (x) => {                                 // bội số "đẹp" ≥ x: 1 · 2 · 2.5 · 5 × 10^k
  if (!(x > 0)) return 1;
  const p = 10 ** Math.floor(Math.log10(x));
  for (const m of [1, 2, 2.5, 5, 10]) if (m * p >= x * 0.9999) return +(m * p).toPrecision(6);
  return 10 * p;
};
// isotype: mỗi biểu tượng = `per` đơn vị THẬT. Số nguyên ≤ cap → đếm từng cái; lớn hơn → per là bội số đẹp (10, 50…);
// giá trị nhỏ có phần lẻ (1.33) → per 0.1 để khác biệt vẫn thấy được
export const perUnit = (vals, cap = 100, given = 0) => {
  if (given > 0) return given;
  const vmax = Math.max(1e-9, ...vals.map((v) => Math.abs(v)));
  if (vmax > cap) return nice(vmax / cap);
  return vals.every((v) => Number.isInteger(v)) || vmax >= 8 ? 1 : nice(vmax / 16);
};
/** lưới isotype: khối 10 (5 × 2), các khối xếp lưới vừa khung. o: {maxS, anchor:'center'|'bottom', up} → {s, pos(i)} */
export function unitGrid(n, box, o = {}) {
  const cnt = Math.max(1, Math.ceil(n - 1e-9)), nb = Math.ceil(cnt / 10), gap = 0.55, cols = cnt <= 5 ? cnt : 5, rows = cnt <= 5 ? 1 : 2;
  let best = null;
  for (let bc = 1; bc <= Math.min(nb, 8); bc++) {
    const br = Math.ceil(nb / bc), wu = bc * cols + (bc - 1) * gap, hu = br * rows + (br - 1) * gap;
    const s = Math.min(o.maxS || 130, box.w / wu, box.h / hu);
    if (!best || s > best.s + 1e-6) best = { bc, br, s, wu, hu };
  }
  const { bc, br, s, wu, hu } = best, x0 = box.x + (box.w - wu * s) / 2;
  const y0 = o.anchor === 'bottom' ? box.y + box.h - hu * s : box.y + (box.h - hu * s) / 2;
  return { s, x0, y0, w: wu * s, h: hu * s, pos: (i) => {
    const b = Math.floor(i / 10), j = i % 10, bx = b % bc, byr = Math.floor(b / bc), by = o.up ? br - 1 - byr : byr, jr = Math.floor(j / cols);
    return [x0 + (bx * (cols + gap) + (j % cols) + 0.5) * s, y0 + (by * (rows + gap) + (o.up ? rows - 1 - jr : jr) + 0.5) * s];
  } };
}
// vẽ n biểu tượng (n lẻ → biểu tượng cuối bị cắt theo phần lẻ — quy ước isotype); biểu tượng i rơi vào ô ở frame fOf(i)
export function drawUnits(c, grid, n, o) {
  const cnt = Math.ceil(n - 1e-9), s = grid.s * 0.43;
  let shown = 0;
  for (let i = 0; i < cnt; i++) {
    const t = c.f - o.fOf(i); if (t < 0) break;
    shown = Math.min(n, i + 1);
    const [x, y] = grid.pos(i), k = c.clamp(t / 7), dy = (1 - c.EASE.bounce(k)) * -grid.s * 0.8, frac = i === cnt - 1 ? n - (cnt - 1) : 1;
    c.g.save();
    if (frac < 0.999) { c.g.beginPath(); c.g.rect(x - grid.s / 2, y - grid.s, grid.s * frac, grid.s * 2); c.g.clip(); }
    c.icon(o.icon || 'dot', { x, y: y + dy, s, role: o.role, alpha: c.clamp(k * 3), seed: (o.seed || 1) + i, plain: cnt > 150,
                              rot: (c.hash(i, o.seed || 1) - 0.5) * 0.5 * (1 - k) });
    c.g.restore();
  }
  return shown;
}
export const legendOf = (c0, per, P, unit) => P.per_label || `${c0.fmtNum(per, decN(per))}${unit ? ' ' + unit : ''}`;
export function drawLegend(c, icon, role, txt, x, y, k) {    // "● = 10 people": một biểu tượng nhỏ + giá trị của nó
  if (k <= 0 || !txt) return;
  const b = c.text(`= ${txt}`, 0, 0, { size: 44, k: 0, maxW: 700 }), w = b.x1 - b.x0, x0 = x - (w + 70) / 2;
  c.icon(icon || 'dot', { x: x0 + 24, y: y - 16, s: 24, role, alpha: c.clamp(k * 2) });
  c.text(`= ${txt}`, x0 + 70, y, { size: 44, k, align: 'left', role: 'dim', maxW: 700 });
}

export const labOf = (c0, o, P) => (o.value !== undefined ? `${c0.fmtNum(o.value, decOf(o, P))}${o.unit ? ' ' + o.unit : ''}` : '');

// bố cục vòng 10: [hàm, dữ liệu có hợp không]. Không hợp (vd overlay mà một bên = 0) → bố cục gốc, không bao giờ vỡ hình.
// Python (engines/html/__init__.py → layout_fits) dùng cùng điều kiện để không tự chọn bố cục không hợp dữ liệu.
export const wordsOf = (s) => String(s || '').split(/\s+/).filter(Boolean);
export const vpos = (o) => Number.isFinite(Number(o && o.value)) && Number(o.value) >= 0;

// điện tim tổng hợp: cộng phức bộ P-QRS-T quanh mỗi nhịp; QRS cố định (~0.09 s), khoảng QT co theo nhịp (√RR) như tim thật
const G = (x, w) => Math.exp(-0.5 * (x / w) * (x / w));
export function beatTimes(c0, bpmAt, f0, f1) {               // tích phân nhịp theo frame → thời điểm đỉnh R (giây) — tất định, hàm của dữ liệu
  const out = []; let ph = 0.62;
  for (let f = f0; f < f1; f++) { const d = bpmAt(f) / 60 / c0.FPS; if (Math.floor(ph + d) > Math.floor(ph)) out.push((f + (Math.floor(ph + d) - ph) / d) / c0.FPS); ph += d; }
  return out;
}
function ecgAt(ts, beats) {
  let lo = 0, hi = beats.length - 1, y = 0;
  while (lo < hi) { const m = (lo + hi) >> 1; if (beats[m] < ts) lo = m + 1; else hi = m; }
  for (let j = Math.max(0, lo - 2); j <= Math.min(beats.length - 1, lo + 1); j++) {
    const b = beats[j], rr = Math.max(0.25, (beats[j + 1] ?? b + 0.8) - b), q = Math.sqrt(rr), d = ts - b;
    y += 0.13 * G(d + 0.17 * q, 0.028) - 0.12 * G(d + 0.028, 0.009) + G(d, 0.011) - 0.26 * G(d - 0.03, 0.011) + 0.3 * G(d - 0.27 * q, 0.05);
  }
  return y;
}
/** vết điện tim kiểu monitor: con trỏ quét trái → phải (sweep s), trước con trỏ là vết lượt trước, có khe xoá */
export function ecgTrace(c, box, beats, sweep, role = 'hot') {
  const t = c.f / c.FPS, cur = ((t % sweep) + sweep) % sweep / sweep, n = 150, a = [], b = [], gap = 0.045;
  for (let i = 0; i <= n; i++) {
    const xf = i / n, back = xf <= cur ? cur - xf : cur - xf + 1;
    if (back < gap * 0.2 && xf > cur) continue;
    if (xf > cur && xf < cur + gap) continue;
    const p = [box.x + xf * box.w, box.y + box.h * 0.62 - ecgAt(t - back * sweep, beats) * box.h * 0.5];
    (xf <= cur ? a : b).push(p);
  }
  if (b.length > 1) c.draw([{ k: 'line', pts: b, role, w: 0.7 }], { s: 1, plain: true, alpha: 0.55 });
  if (a.length > 1) c.draw([{ k: 'line', pts: a, role, w: 0.9 }], { s: 1, seed: 5 });
  if (a.length) { const h = a[a.length - 1]; c.draw([{ k: 'circle', x: 0, y: 0, r: 1, role: 'ink' }], { x: h[0], y: h[1], s: 9, plain: true }); }
}
export const lubdub = (dt) => (dt < 0 ? 0 : Math.exp(-dt * 16) + (dt > 0.2 ? 0.55 * Math.exp(-(dt - 0.2) * 20) : 0));   // tim co: "lub" + "dub"
export const sinceBeat = (beats, t) => { let last = -1e9; for (const b of beats) { if (b > t) break; last = b; } return t - last; };

// ================= VÒNG 13 — 3 beat điện ảnh cao cấp (dossier · xray_cutaway · hero_stat) =================
export function wrapLinesPx(c, str, size, maxW, o = {}) {
  const g = c.g, T = c.L.type;
  const s = (o.upper ?? (o.font === 'mono' ? T.monoUpper : T.upper)) ? c.caps(str) : String(str);
  g.save();
  g.font = `${o.weight || T.weight || 700} ${Math.round(size)}px "${o.font === 'mono' ? 'StyleMono' : 'StyleFont'}", sans-serif`;
  if ('letterSpacing' in g) g.letterSpacing = `${(o.track ?? (o.font === 'mono' ? 0.04 : T.track || 0)) * size}px`;
  const mw = (txt) => {
    const m = g.measureText ? g.measureText(txt) : null;
    return (m && typeof m.width === 'number') ? m.width : String(txt).length * size * 0.56;
  };
  const out = [];
  for (const para of s.split('\n')) {
    let line = '';
    for (const w of para.split(/\s+/).filter(Boolean)) {
      const t = line ? `${line} ${w}` : w;
      if (line && maxW && mw(t) > maxW) { out.push(line); line = w; } else line = t;
    }
    out.push(line);
  }
  const widths = out.map(mw);
  const meas = (txt) => mw(txt);
  g.restore();
  return { lines: out, widths, meas, s };
}

// ================= PHẦN W4 + W5 + W3 (ambient motion nền, card finish đọc config, ui_mock, checklist) =================
export function drawFinishedCard(c, x, y, w, h, opts = {}) {
  const cf = (c.job && c.job.card_finish) || {};
  const g = c.g;
  const rad = opts.rad ?? cf.radius ?? 20;
  const alpha = opts.alpha ?? 1;
  if (alpha <= 0.01) return;
  const shadows = Array.isArray(cf.shadows) && cf.shadows.length ? cf.shadows : [
    { blur: 6, offset_y: 2, color: 'rgba(0,0,0,0.34)' },
    { blur: 18, offset_y: 8, color: 'rgba(0,0,0,0.24)' },
    { blur: 34, offset_y: 16, color: 'rgba(0,0,0,0.18)' },
  ];
  const path = () => {
    g.beginPath();
    if (g.roundRect) g.roundRect(x, y, w, h, rad);
    else g.rect(x, y, w, h);
  };
  g.save();
  g.globalAlpha *= alpha;
  for (const sh of shadows) {
    g.save();
    g.shadowColor = sh.color || 'rgba(0,0,0,0.3)';
    g.shadowBlur = Number(sh.blur || 10);
    g.shadowOffsetY = Number(sh.offset_y || 4);
    g.fillStyle = opts.glass ? (cf.glass_bg || 'rgba(18,24,36,0.72)') : (opts.bg || cf.bg || 'rgba(15,19,28,0.9)');
    path(); g.fill();
    g.restore();
  }
  // Phủ vân giấy / halftone 5–8% trong vùng thẻ
  const tex = cf.texture || {};
  const texOp = Number(tex.opacity ?? 0.06);
  if (texOp > 0.005) {
    g.save();
    path(); g.clip();
    g.fillStyle = c.col('ink'); g.globalAlpha *= texOp;
    const step = Math.max(8, Number(tex.step_px || 14)), dr = Number(tex.dot_r || 1.3);
    for (let gy = y + step / 2; gy < y + h; gy += step) {
      for (let gx = x + step / 2; gx < x + w; gx += step) {
        g.beginPath(); g.arc(gx, gy, dr, 0, Math.PI * 2); g.fill();
      }
    }
    g.restore();
  }
  g.strokeStyle = opts.borderRole ? c.col(opts.borderRole) : (cf.border_color || 'rgba(159,180,255,0.28)');
  g.lineWidth = Number(cf.border_width || 1.5);
  path(); g.stroke();
  // Viền sáng 1 px cạnh trên
  const rim = cf.top_rim || { enabled: true, width: 1, color: 'rgba(255,255,255,0.34)' };
  if (rim.enabled !== false) {
    g.strokeStyle = rim.color || 'rgba(255,255,255,0.34)';
    g.lineWidth = Number(rim.width || 1);
    g.beginPath();
    g.moveTo(x + rad, y + 1); g.lineTo(x + w - rad, y + 1);
    g.stroke();
  }
  g.restore();
}
