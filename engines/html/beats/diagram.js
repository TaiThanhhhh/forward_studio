// Beat sơ đồ và quy trình — tách từ engines/html/beats.js (PHẦN F2); beats.js vẫn là cửa vào và re-export.
import { beatTimes, bob, decN, decOf, drawFinishedCard, drawHeader, ecgTrace, lubdub, names, num, sinceBeat, tagY } from './kit.js';
import { alt10 } from './layouts.js';

function processPath(c0, P) {                         // các bước nằm trên một đường cong, chấm sáng chạy dọc đường
  const steps = (P.steps || []).slice(0, 4), N = c0.N, n = Math.max(1, steps.length), stride = Math.max(8, Math.floor(0.72 * N / n));
  return {
    cues: steps.map((_, i) => ({ f: 6 + i * stride, name: i === steps.length - 1 ? 'ding' : 'pop' })), texts: names(P.title, ...steps.map((s) => s.label)),
    draw(c) {
      const yb = drawHeader(c, P, c.k(1, 10)), y0 = Math.max(c.A.top + 110, (Number(yb) || 0) + 96), y1 = Math.max(y0 + 200, c.A.bottom - 80);
      const pts = steps.map((_, i) => [i % 2 ? 750 : 330, y0 + i * ((y1 - y0) / Math.max(1, n - 1 || 1))]);
      const iconS = Math.min(72, Math.max(46, (y1 - y0) / Math.max(1, n - 1) * 0.34));
      const prog = c.clamp((c.f - 6) / Math.max(1, stride * (n - 1))), seg = [];
      for (let i = 0; i < pts.length - 1; i++) for (let j = 0; j <= 12; j++) { const t = j / 12, a = pts[i], b = pts[i + 1]; seg.push([c.lerp(a[0], b[0], t * t * (3 - 2 * t)), c.lerp(a[1], b[1], t)]); }
      if (seg.length) c.draw([{ k: 'line', pts: seg, role: 'dim', w: 0.5, dash: [2, 2] }], { s: 1, plain: true });
      if (seg.length > 1) { const q = seg[Math.min(seg.length - 1, Math.floor(prog * (seg.length - 1)))]; c.draw([{ k: 'circle', x: 0, y: 0, r: 1, role: 'accent' }], { x: q[0], y: q[1], s: 16 + Math.sin(c.f * 0.4) * 4, plain: true }); }
      steps.forEach((s, i) => {
        const [x, y] = pts[i], f0 = 6 + i * stride, k = c.k(f0, 9), on = c.fs >= f0, left = x < c.A.cx;
        c.enter(k, [x - iconS, y - iconS, iconS * 2, iconS * 2], () => c.icon(s.icon || 'dot', { x, y: y + (on ? bob(c, i, 5) : 0), s: iconS, role: s.role, p: s.p ?? 0.6 }));
        if (on && k >= 1) c.K.ring(c, x, y, iconS * 1.35, c.k(f0 + 4, 8));
        c.K.label(c, s.label, left ? x + 175 : x - 135, y + 14, c.k(f0 + 3, 8), { align: left ? 'left' : 'right', maxW: 370, size: 42 });
      });
    },
  };
}

export function processLoop(c0, P) {                         // vòng tuần hoàn: các bước trên vòng tròn, một hạt chạy vòng `cycles` lần, bước sáng khi hạt đi qua
  const steps = (P.steps || []).slice(0, 6), n = Math.max(1, steps.length), N = c0.N, f0 = 6, f1 = Math.max(f0 + 10, N - 4), cyc = Math.max(1, Math.round(num(P.cycles, 1)));
  const arr = (i, lap = 0) => Math.round(f0 + (f1 - f0) * ((lap + i / n) / cyc));
  return {
    cues: [...steps.map((_, i) => ({ f: arr(i), name: 'pop' })), ...Array.from({ length: cyc }, (_, lap) => ({ f: arr(0, lap + 1) - 1, name: 'ding', kick: 0.3 }))],
    texts: names(P.title, P.center, ...steps.map((s) => s.label)),
    draw(c) {
      const yb = drawHeader(c, P, c.k(1, 10)), availH = Math.max(300, c.A.bottom - yb - 130);
      const R = Math.min(n > 4 ? 235 : 215, availH * 0.36), cx = c.A.cx, cy = yb + 92 + R + Math.max(0, (availH - 2 * R - 30) * 0.45);
      const tk = c.clamp((c.f - f0) / (f1 - f0)), a = -Math.PI / 2 + 2 * Math.PI * cyc * tk, A = (i) => -Math.PI / 2 + 2 * Math.PI * i / n;
      c.draw([{ k: 'circle', x: 0, y: 0, r: 1, role: 'dim', fill: false, w: 0.4, dash: [1.5, 2] }], { x: cx, y: cy, s: R, plain: true, alpha: c.k(1, 10) });
      const sweep = Math.min(2 * Math.PI, 2 * Math.PI * cyc * tk);                   // vòng đầu: cung có mũi tên vẽ theo hạt
      for (let i = 0; i < n; i++) {
        const s0 = A(i) + 0.32, s1 = A(i + 1) - 0.32, e = Math.min(s1, -Math.PI / 2 + sweep);
        if (e <= s0) continue;
        c.draw([{ k: 'arc', x: 0, y: 0, r: 1, a0: s0, a1: e, role: 'accent', w: 0.7 }], { x: cx, y: cy, s: R, seed: 4 + i });
        if (e >= s1 - 1e-3) { const hx = cx + Math.cos(s1) * R, hy = cy + Math.sin(s1) * R, d = s1 + Math.PI / 2;
          c.draw([{ k: 'poly', role: 'accent', pts: [[hx + Math.cos(d) * 20, hy + Math.sin(d) * 20], [hx + Math.cos(d + 2.5) * 20, hy + Math.sin(d + 2.5) * 20], [hx + Math.cos(d - 2.5) * 20, hy + Math.sin(d - 2.5) * 20]] }], { s: 1 }); }
      }
      for (let j = 5; j >= 0; j--) { const aj = a - j * 0.07; c.draw([{ k: 'circle', x: 0, y: 0, r: 1, role: 'hot' }], { x: cx + Math.cos(aj) * R, y: cy + Math.sin(aj) * R, s: 18 - j * 2.2, plain: true, alpha: 1 - j / 6 }); }
      steps.forEach((s, i) => {
        const ai = A(i), x = cx + Math.cos(ai) * R, y = cy + Math.sin(ai) * R, k = c.k(arr(i) - 6, 8);
        const dA = Math.abs(((a - ai) % (2 * Math.PI) + 3 * Math.PI) % (2 * Math.PI) - Math.PI), on = c.f >= arr(i) - 2 && dA < Math.PI / n;
        c.enter(k, [x - 70, y - 70, 140, 140], () => c.icon(s.icon || 'dot', { x, y: y + (on ? bob(c, i, 5) : 0), s: on ? 70 : 58, role: s.role, p: s.p ?? 0.6 }));
        if (on) c.K.ring(c, x, y, 92, c.clamp((Math.PI / n - dA) / (Math.PI / n) * 3));
        const up = Math.sin(ai) < -0.5, ly = up ? Math.max(yb + 46, y - 92) : Math.min(c.A.bottom - 30, y + 104);
        const lx = Math.min(c.A.xr(ly) - 160, Math.max(c.A.x0 + 160, x));
        c.K.label(c, s.label, lx, ly, k, { align: 'center', maxW: 300, size: 38, role: on || c.f > f1 ? 'ink' : 'dim' });
      });
      if (P.center) c.text(P.center, cx, cy + 16, { size: 46, role: 'accent', k: c.k(4, 8), maxW: R * 1.15 });
      else c.text(`×${Math.min(cyc, 1 + Math.floor(cyc * tk))}`, cx, cy + 26, { size: 78, font: 'mono', role: 'dim', quiet: true, enter: 'none' });
    },
  };
}
export function processNest(c0, P) {                         // zoom lồng: vĩ mô → vi mô, mỗi bước nằm TRONG bước trước; camera lao vào theo thang log
  const steps = (P.steps || []).slice(0, 5), M = Math.max(1, steps.length), Z = Math.max(3, num(P.ratio, 7)), N = c0.N, R0 = 260;
  const off = steps.map((_, i) => (i ? [(c0.hash(i, 31) - 0.5) * 0.7, (c0.hash(i, 37) - 0.5) * 0.5 + 0.05] : [0, 0]));
  const W = [[0, 0]]; for (let i = 1; i < M; i++) W.push([W[i - 1][0] + off[i][0] * R0 / Z ** (i - 1), W[i - 1][1] + off[i][1] * R0 / Z ** (i - 1)]);
  const pos = (u) => { const x = c0.clamp(u) * Math.max(1, M - 1), i = Math.min(M - 2, Math.floor(x)), t = x - i; return M < 2 ? [0, 0] : [i, c0.MO.M.smooth(c0.clamp((t - 0.35) / 0.65))]; };
  return {
    cues: steps.slice(1).map((_, i) => ({ f: Math.round((i + 0.35) / Math.max(1, M - 1) * N * 0.9), name: 'whoosh' })),
    texts: names(P.title, ...steps.map((s) => s.label)),
    draw(c) {
      const yb = drawHeader(c, P, c.k(1, 10)), botNeed = 152, availH = Math.max(240, c.A.bottom - botNeed - yb - 20);
      const cx = c.A.cx, cy = yb + 20 + availH * 0.5, u = c.clamp(c.f / (c.N * 0.9)), [i, t] = pos(u);
      const L = i + t, zoom = Z ** L, w = (1 - Z ** -t) / (1 - 1 / Z), cam = M < 2 ? W[0] : [c.lerp(W[i][0], W[i + 1][0], w), c.lerp(W[i][1], W[i + 1][1], w)];
      c.zoomU = M < 2 ? 0 : L / (M - 1);
      steps.forEach((s, j) => {
        const r = R0 / Z ** j * zoom; if (r < 3 || r > 2600) return;
        const x = cx + (W[j][0] - cam[0]) * zoom, y = cy + (W[j][1] - cam[1]) * zoom, al = r > 520 ? c.clamp(1 - (r - 520) / 900) : 1;
        c.icon(s.icon || 'cell', { x, y: y + bob(c, j, 3), s: r, role: s.role || (j === Math.round(L) ? 'accent' : 'ink'), alpha: al, plain: r > 500, seed: 40 + j });
        if (j === i + 1 && t < 0.3) c.K.ring(c, x, y, Math.max(26, Math.min(500, r * 1.5)), c.clamp((u * (M - 1) - i) / 0.3));
      });
      const cur = t > 0.55 ? i + 1 : i, st = steps[cur]; if (!st) return;
      const settle = t <= 0.02 || t >= 0.98 || M < 2, kk = settle ? 1 : c.clamp(Math.abs(t - 0.55) * 5);
      const numY = Math.min(c.A.bottom - 102, cy + availH * 0.5 + 34);
      c.text(String(cur + 1).padStart(2, '0'), cx, numY, { size: 40, font: 'mono', role: 'accent', k: kk, quiet: true, enter: 'none', weight: 700 });
      c.text(st.label, cx, Math.min(c.A.bottom - 32, numY + 68), { size: 58, k: kk, quiet: !settle, maxW: 820 });
    },
  };
}
export function processDomino(c0, P) {                       // chuỗi domino: mỗi bước một quân, quân trước đổ làm quân sau đổ (nhân → quả), xa dần theo chiều sâu
  const steps = (P.steps || []).slice(0, 6), n = Math.max(1, steps.length), N = c0.N, f0 = 8, st = Math.max(6, Math.min(22, Math.floor((0.74 * N - f0) / n)));
  const fi = (i) => f0 + i * st;
  return {
    cues: steps.map((_, i) => ({ f: fi(i) + st, name: i === n - 1 ? 'thunk' : 'click', kick: i === n - 1 ? 0.6 : 0.15 })),
    texts: names(P.title, ...steps.map((s) => s.label)),
    draw(c) {
      const yb = drawHeader(c, P, c.k(1, 10)), q = (i) => (n > 1 ? i / (n - 1) : 0);
      const lh = Math.min(60, Math.max(46, (c.A.bottom - yb - 240) / (n + 1.5))), listH = n * lh + 26;
      const b0 = Math.max(yb + 190, c.A.bottom - listH - 46);
      const domH = Math.min(230, Math.max(120, b0 - yb - 44)), domW = domH * 0.31;
      const T = steps.map((_, i) => { const s = c.lerp(1, 0.64, q(i)); return { x: c.lerp(c.A.x0 + 70, c.A.x1 - 150, q(i)), b: b0 - q(i) * Math.min(140, domH * 0.55), s, w: domW * s, h: domH * s }; });
      const fallK = (i) => c.clamp((c.f - fi(i)) / st);
      T.forEach((d, i) => {                            // góc chạm quân sau (nghiêng tựa) → quân cuối nằm hẳn
        const nx = T[i + 1], lean = nx ? Math.asin(c.clamp((nx.x - d.w * 0.5 - (d.x + d.w / 2)) / d.h, 0.05, 0.98)) : Math.PI / 2;
        const k = fallK(i), rest = nx ? lean + (Math.min(1.25, lean + 0.35) - lean) * c.EASE.out(fallK(i + 1)) : lean;
        d.th = k < 1 ? lean * k * k : (nx ? rest : lean * (1 + Math.max(0, 1 - (c.f - fi(i) - st) / 6) * Math.sin((c.f - fi(i) - st) * 1.4) * -0.06));
      });
      for (let i = n - 1; i >= 0; i--) {               // xa vẽ trước
        const d = T[i], s = steps[i], px = d.x + d.w / 2, py = d.b, kin = c.k(2 + i * 2, 8);
        if (kin <= 0) continue;
        c.draw([{ k: 'circle', x: 0, y: 0, r: 1, rx: 1, ry: 0.12, role: 'dim' }], { x: d.x + Math.sin(d.th) * d.h * 0.5, y: py + 4, s: d.w * 0.9 + Math.sin(d.th) * d.h * 0.5, plain: true, alpha: 0.4 });
        c.g.save(); if (i > 0) c.g.filter = `brightness(${(1 - 0.35 * q(i)).toFixed(3)})`;
        c.enter(kin, [d.x - d.w / 2, py - d.h, d.w, d.h], () => {
          c.draw([{ k: 'rect', x: -d.w, y: -d.h, w: d.w, h: d.h, rad: 10 * d.s, role: c.f >= fi(i) ? 'accent' : 'ink' }], { x: px, y: py, s: 1, rot: d.th, seed: 50 + i });
          const ca = Math.cos(d.th), sa = Math.sin(d.th), lx = -d.w / 2, ly = -d.h * 0.62;
          c.icon(s.icon || 'dot', { x: px + lx * ca - ly * sa, y: py + lx * sa + ly * ca, s: d.w * 0.42, rot: d.th, role: c.L.pen.fill ? 'bg' : 'ink', plain: true, seed: 60 + i });
        }, 'grow');
        c.g.restore();
      }
      const ly0 = b0 + 56, lblSize = Math.min(38, Math.max(28, Math.floor(lh * 0.68)));
      steps.forEach((s, i) => {
        const y = ly0 + i * lh, k = c.k(fi(i), 7), on = c.f >= fi(i) && (i === n - 1 || c.f < fi(i + 1) + 4);
        c.text(String(i + 1).padStart(2, '0'), c.A.x0 + 10, y, { size: lblSize - 2, font: 'mono', role: 'accent', align: 'left', k, quiet: true, weight: 700 });
        c.K.label(c, s.label, c.A.x0 + 84, y, k, { align: 'left', size: lblSize, maxW: c.A.xr(y) - c.A.x0 - 94, role: on ? 'ink' : 'dim' });
      });
    },
  };
}

export function drop(c0, P) {                                // A rơi/đi vào B → va chạm → kết quả
  const N = c0.N, fh = Math.round((P.hit ?? 0.45) * N), a = P.a || {}, b = P.b || {};
  const hot = (a.role || '') === 'hot';
  return {
    cues: [{ f: Math.max(0, fh - 8), name: 'whoosh' }, { f: fh, name: P.sfx || 'splash', kick: 1 }, ...(hot ? [{ f: fh + 3, name: 'sizzle' }] : [])],
    texts: names(P.title, a.label, b.label, P.result),
    draw(c) {
      const yb = drawHeader(c, P, c.k(1, 10)), cx = c.A.cx;
      const botNeed = (b.label ? 74 : 14) + (P.result ? 92 : 16) + 36;
      const availH = Math.max(260, c.A.bottom - botNeed - yb - 20);
      const bs = Math.min(165, availH * 0.27), as = Math.round(bs * 0.48), by = c.A.bottom - botNeed - bs;
      const ay0 = Math.max(yb + as + 32, by - bs * 2.0);
      const fall = c.clamp((c.fs - (fh - 8)) / 8), ay = fall <= 0 ? ay0 + bob(c) - c.EASE.out(c.k(fh - 16, 8)) * 22 : c.lerp(ay0 - 22, by + 10, c.EASE.in(fall));
      const after = c.fs - fh, shake = after >= 0 && after < 10 ? Math.sin(after * 2.4) * (10 - after) * 1.6 : 0;
      c.K.ground(c, cx, by + bs * 0.98, bs * 2.3);
      if (after > 2) c.icon('steam', { x: cx, y: by - bs - 110 - Math.min(50, after * 1.4), s: 80 + Math.min(40, after), alpha: c.clamp(after / 8) * (hot ? 1 : 0.5), k: c.clamp(after / 10) });
      c.enter(c.k(4, 10), [cx - bs, by - bs, bs * 2, bs * 2], () => c.icon(b.icon || 'glass', { x: cx + shake, y: by, s: bs, p: b.p ?? 0.62, role: b.role }));
      if (after < 0 || hot) {                         // vật nóng vẫn thấy được sau khi chìm (nằm dưới đáy)
        const sunk = after >= 0;
        if (hot && !sunk) c.K.halo(c, cx, ay, as);
        c.enter(c.k(8, 8), [cx - as, ay - as, as * 2, as * 2], () => c.icon(a.icon || 'ball', { x: cx + (sunk ? shake : 0), y: sunk ? by + bs * 0.42 : ay, s: sunk ? as * 0.82 : as, role: a.role, sy: fall > 0 && !sunk ? 1.18 : 1 }), 'pop');
      }
      if (after >= 0 && after < 9) c.icon('burst', { x: cx, y: by - bs * 0.6, s: 55 + after * 30, alpha: 1 - after / 9, role: hot ? 'hot' : 'accent', plain: true });
      if (a.label && after < 0) { const k = c.k(12, 8); c.K.arrow(c, cx + 310, ay0, cx + as + 24, ay0, k, 'dim'); c.K.label(c, a.label, cx + 190, Math.max(yb + 46, ay0 - 36), k, { align: 'center', maxW: 320, size: 42 }); }
      let y = by + bs + 12;
      if (b.label) { const blb = c.K.label(c, b.label, cx, y + 50, c.k(8, 8), { role: 'dim', align: 'center', size: 42 }); y = blb.y1; }
      if (P.result) c.K.tag(c, P.result, cx, tagY(c, y + 76), c.k(fh + 8, 9));
    },
  };
}

export function process(c0, P) {
  const a10 = alt10('process', c0, P); if (a10) return a10;
  if (P.layout === 'path') return processPath(c0, P);
  const steps = (P.steps || []).slice(0, 4), N = c0.N, stride = Math.max(8, Math.floor(0.72 * N / Math.max(1, steps.length)));
  return {
    cues: steps.map((_, i) => ({ f: 6 + i * stride, name: i === steps.length - 1 ? 'ding' : 'pop' })), texts: names(P.title, ...steps.map((s) => s.label)),
    draw(c) {
      const yb = drawHeader(c, P, c.k(1, 10)), top = Math.max(yb + 92, c.A.top + 120);
      const gap = Math.min(200, Math.max(105, (c.A.bottom - 76 - top) / Math.max(1, steps.length - 1 || 1))), ix = c.A.x0 + 210;
      const iconS = Math.min(68, Math.max(46, gap * 0.38)), lblS = Math.min(46, Math.max(34, gap * 0.28));
      steps.forEach((s, i) => {
        const y = top + i * gap, f0 = s.u !== undefined ? Math.round(Number(s.u) * N) : (6 + i * stride), k = c.k(f0, 9), active = c.fs >= f0 && (i === steps.length - 1 || c.fs < f0 + stride);
        if (i > 0) {
          if (P.glow_dash) {
            const g = c.g, ay0 = y - gap + iconS + 10, ay1 = y - iconS - 14, ak = c.k(f0 - 6, 9);
            g.save();
            g.strokeStyle = c.col('accent'); g.lineWidth = 5; g.shadowColor = c.col('accent'); g.shadowBlur = 14;
            g.setLineDash([12, 10]); g.lineDashOffset = -c.f * 2.2;
            g.beginPath(); g.moveTo(ix, ay0); g.lineTo(ix, c.lerp(ay0, ay1, c.EASE.out(ak))); g.stroke();
            g.restore();
          } else {
            c.K.arrow(c, ix, y - gap + iconS + 10, ix, y - iconS - 14, c.k(f0 - 6, 7), 'dim');
          }
        }
        if (c.K.badge) c.K.badge(c, i + 1, c.A.x0 + 50, y, k); else c.text(String(i + 1).padStart(2, '0'), c.A.x0 + 6, y + 14, { size: 38, font: 'mono', role: 'accent', k, align: 'left', quiet: true, weight: 700 });
        c.enter(k, [ix - iconS, y - iconS, iconS * 2, iconS * 2], () => c.icon(s.icon || 'dot', { x: ix, y: y + (active ? bob(c, i, 5) : 0), s: iconS, role: s.role, p: s.p ?? 0.6 }));
        if (active && k >= 1) c.K.ring(c, ix, y, iconS * 1.38, c.k(f0 + 6, 8));
        c.K.label(c, s.label, ix + 140, y + 14, c.k(f0 + 3, 8), { align: 'left', maxW: c.A.xr(y) - ix - 150, size: lblS, role: active ? 'ink' : 'dim' });
      });
    },
  };
}

// lớp thị sai dùng chung (timeline, scene): vật xa trôi chậm hơn camera → thấy chiều sâu; hạt giống theo nội dung video
function parallaxDust(c, camX, camY, seed, o = {}) {
  const look = c.L.look, kind = { hud: 'spark', synth: 'spark', sketch: 'cross', boil: 'cross', swiss: 'tick', picto: 'disc', spy: 'strip' }[look] || 'mote';
  const n = o.n ?? 26, g = c.g;
  for (let i = 0; i < n; i++) {
    const z = 1.6 + c.hash(i, seed, 1) * 4.5, par = 1 / (1 + z), span = c.W * 3;
    const wx = c.hash(i, seed, 2) * span, wy = c.hash(i, seed, 3) * c.H;
    const x = (((wx - camX * par) % span) + span) % span - c.W, y = (((wy - camY * par + Math.sin((c.f + i * 13) * 0.02) * 12) % c.H) + c.H) % c.H;
    if (x < -60 || x > c.W + 60) continue;
    const s = (5 + c.hash(i, seed, 4) * 12) * (1.4 - par), rot = c.f * 0.004 * (i % 2 ? 1 : -1) + i;
    const pr = kind === 'spark' ? [{ k: 'circle', x: 0, y: 0, r: 0.35, role: 'ink' }] : kind === 'cross' ? [{ k: 'line', pts: [[-1, 0], [1, 0]], role: 'dim' }, { k: 'line', pts: [[0, -1], [0, 1]], role: 'dim' }]
      : kind === 'tick' ? [{ k: 'line', pts: [[0, -1], [0, 1]], role: 'dim' }] : kind === 'disc' ? [{ k: 'circle', x: 0, y: 0, r: 1, role: 'dim' }]
      : kind === 'strip' ? [{ k: 'rect', x: -1.6, y: -0.3, w: 3.2, h: 0.6, rad: 0, role: 'dim' }] : [{ k: 'circle', x: 0, y: 0, r: 1, role: 'dim', fill: i % 3 !== 0 }];
    g.save(); if (o.dof !== false && z > 2.5) g.filter = `blur(${Math.min(5, (z - 2.5) * 1.4).toFixed(1)}px)`;
    c.draw(pr, { x, y, s, rot, plain: true, alpha: (o.alpha ?? 0.45) * (1.15 - par), lw: 0.6 });
    g.restore();
  }
}

export function timeline(c0, P) {                            // trục thời gian: khoảng cách ∝ thời gian thật (giãn tối thiểu để đọc), camera đi dọc sự kiện
  const ev = (P.events || []).map((e, i) => ({ ...e, t: num(e.t, i), i })).sort((a, b) => a.t - b.t).slice(0, 8), n = Math.max(1, ev.length), N = c0.N;
  const year = P.format === 'year' || (P.format !== 'number' && ev.length && ev.every((e) => Number.isInteger(e.t) && e.t >= 1000 && e.t <= 2999));
  const tl = (e) => e.t_label ?? (year ? String(e.t) : `${c0.fmtNum(e.t, decN(e.t))}${P.unit ? ' ' + P.unit : ''}`);
  const logT = P.scale === 'log' && ev.every((e) => e.t > 0), T = (t) => (logT ? Math.log(t) : t), t0 = T(ev[0] ? ev[0].t : 0), t1 = T(ev[n - 1] ? ev[n - 1].t : 1);
  const GAP = 430, Lw = Math.max(GAP * (n - 1), 1500), xs = [];
  ev.forEach((e, i) => { const raw = (T(e.t) - t0) / Math.max(1e-9, t1 - t0) * Lw; xs.push(i ? Math.max(raw, xs[i - 1] + GAP) : 0); });
  const f0 = 6, f1 = Math.max(f0 + 10, N - 8), seed = c0.strSeed(ev.map((e) => e.label).join('|')) >>> 0;
  const pos = (f) => { const x = c0.clamp((f - f0) / (f1 - f0)) * Math.max(1, n - 1), i = Math.min(n - 2, Math.floor(x)), t = x - i;
    return n < 2 ? [0, 0] : [i, c0.MO.M.smooth(c0.clamp((t - 0.25) / 0.75))]; };
  const arrive = ev.map((_, i) => Math.round(f0 + (f1 - f0) * (i === 0 ? 0 : (i - 1 + 1) / Math.max(1, n - 1))));
  return {
    cues: [...ev.map((_, i) => ({ f: arrive[i], name: 'pop' })), ...ev.slice(1).map((_, i) => ({ f: Math.round(f0 + (f1 - f0) * (i + 0.3) / Math.max(1, n - 1)), name: 'whoosh_soft' }))],
    texts: names(P.title, ...ev.map(tl), ...ev.map((e) => e.label)),
    draw(c) {
      const yb = drawHeader(c, P, c.k(1, 10), true), availTop = yb + 34, availBot = c.A.bottom - 30, spanH = Math.max(320, availBot - availTop);
      const ay = availTop + spanH * 0.52, stem = Math.min(126, spanH * 0.16), [i, t] = pos(c.f);
      const camX = n < 2 ? 0 : c.lerp(xs[i], xs[i + 1], t), dz = 1 - 0.1 * Math.sin(Math.PI * t), cx = c.A.cx, X = (x) => cx + (x - camX) * dz, g = c.g;
      parallaxDust(c, camX, 0, seed, { n: 22 });
      // năm/mốc lớn mờ ở hậu cảnh (thị sai 0.35): camera đi qua như qua các lớp
      // chỉ mốc đang tới/đang rời (đan chéo), lớp này trôi 0.35 lần tốc độ camera → thấy hai tầng sâu
      [[i, 1 - t], [Math.min(n - 1, i + 1), t]].forEach(([j, w]) => { const e = ev[j]; if (!e || w < 0.02) return;
        g.save(); g.globalAlpha *= 0.12 * w; g.filter = 'blur(2px)';
        c.text(tl(e), cx + (xs[j] - camX) * 0.35, Math.min(c.A.bottom - 40, ay + 180), { size: 220, font: 'mono', quiet: true, enter: 'none', weight: 800, maxW: 2000 }); g.restore(); });
      const xA = X(xs[0]) - 200, xB = X(xs[n - 1]) + 200;
      c.draw([{ k: 'line', pts: [[Math.max(-50, xA), ay], [Math.min(c.W + 50, xB), ay]], role: 'dim', w: 0.6 }], { s: 1, plain: true, alpha: c.k(1, 10) });
      c.draw([{ k: 'line', pts: [[Math.max(-50, X(xs[0])), ay], [Math.min(c.W + 50, cx), ay]], role: 'accent', w: 1.1 }], { s: 1, plain: true });
      c.draw([{ k: 'circle', x: 0, y: 0, r: 1, role: 'hot' }], { x: cx, y: ay, s: 16 + Math.sin(c.f * 0.4) * 3, plain: true });
      ev.forEach((e, j) => {
        const x = X(xs[j]); if (x < -500 || x > c.W + 500) return;
        const up = j % 2 === 0, k = c.k(arrive[j] - 6, 9), here = j === (t > 0.5 ? i + 1 : i), sy = up ? ay - stem : ay + stem;
        c.draw([{ k: 'line', pts: [[x, ay], [x, c.lerp(ay, sy, c.EASE.out(k))]], role: here ? 'accent' : 'dim', w: 0.5 }], { s: 1, plain: true });
        c.draw([{ k: 'circle', x: 0, y: 0, r: 1, role: here ? 'hot' : 'ink' }], { x, y: ay, s: here ? 13 : 9, plain: true, alpha: c.clamp(k * 2) });
        if (e.icon) c.enter(k, [x - 56, sy - 56, 112, 112], () => c.icon(e.icon, { x, y: sy + (up ? -34 : 34) + (here ? bob(c, j, 4) : 0), s: here ? 58 : 48, role: e.role, p: e.p ?? 0.6, seed: 80 + j }));
        const rawTy = up ? sy - (e.icon ? 116 : 32) : sy + (e.icon ? 132 : 56);
        const ty = c.clamp(rawTy, availTop + 82, availBot - 76), lx = Math.min(c.A.xr(ty) - 200, Math.max(c.A.x0 + 200, x));
        const lblY = c.clamp(up ? ty - 68 : ty + 68, availTop + 26, availBot - 10);
        c.text(tl(e), here ? lx : x, ty, { size: here ? 68 : 52, font: 'mono', role: here ? 'accent' : 'dim', k, weight: 700, quiet: !here });
        c.K.label(c, e.label, here ? lx : x, lblY, k, { align: 'center', maxW: 420, size: here ? 44 : 36, role: here ? 'ink' : 'dim', quiet: !here });
      });
    },
  };
}

const SPLIT_ACTS = ['pulse', 'spin', 'run', 'fill', 'bounce', 'drip', 'count', 'grow'];
export function split(c0, P) {                               // chia đôi màn hình (trên/dưới): hai hành động trên CÙNG một đồng hồ, nhịp = dữ liệu thật
  const S = [P.a || {}, P.b || {}], N = c0.N, FPS = c0.FPS, T = N / FPS, vmax = Math.max(1e-9, ...S.map((o) => Math.abs(num(o.value))));
  const act = (o) => (SPLIT_ACTS.includes(o.action) ? o.action : o.rate ? 'pulse' : 'grow');
  const B = S.map((o) => (num(o.rate) > 0 ? beatTimes(c0, () => num(o.rate), -2 * FPS, N + FPS) : []));
  const evName = { pulse: 'heartbeat', bounce: 'thud', drip: 'tick', count: 'tick' };
  const cues = [];
  S.forEach((o, i) => { const nm = evName[act(o)]; if (!nm) return; B[i].filter((b) => b >= 0 && b * FPS < N).slice(0, 12).forEach((b) => cues.push({ f: Math.round(b * FPS), name: nm, kick: i === 0 && act(o) === 'pulse' ? 0.12 : 0 })); });
  const vtxt = (o) => (o.value !== undefined ? `${c0.fmtNum(num(o.value), decOf(o, P))}${o.unit ? ' ' + o.unit : ''}` : o.rate ? `${c0.fmtNum(num(o.rate), decN(num(o.rate)))}${o.unit ? ' ' + o.unit : ''}` : '');
  return {
    cues, texts: names(P.title, ...S.map((o) => o.label), ...S.map(vtxt)),
    draw(c) {
      const yb = drawHeader(c, P, c.k(1, 10), true), top = yb + 24, mid = (top + c.A.bottom) / 2, t = c.f / FPS, g = c.g;
      const kd = c.EASE.out(c.k(1, 12));
      c.draw([{ k: 'line', pts: [[c.A.cx - 470 * kd, mid], [c.A.cx + 470 * kd, mid]], role: 'dim', w: 0.6 }], { s: 1, plain: true });
      const clk = `${c.fmtNum(Math.max(0, Math.min(T, t)), 1)} s`, cb = c.text(clk, 0, 0, { size: 34, font: 'mono', k: 0 });
      g.save(); g.fillStyle = c.pal.bg; g.fillRect(c.A.cx - (cb.x1 - cb.x0) / 2 - 22, mid - 26, cb.x1 - cb.x0 + 44, 52); g.restore();
      c.text(clk, c.A.cx, mid + 12, { size: 34, font: 'mono', role: 'accent', quiet: true, enter: 'none', weight: 700 });
      S.forEach((o, i) => {
        const y0 = i ? mid + 34 : top, y1 = i ? c.A.bottom - 14 : mid - 34, paneH = Math.max(180, y1 - y0);
        const cy = y0 + Math.min(paneH * 0.62, paneH - 76), ax = c.A.x0 + 170, a = act(o), k = c.k(2 + i * 4, 9);
        const role = o.role || (i ? 'cold' : 'hot'), ic = o.icon || (a === 'pulse' ? 'heart' : a === 'drip' ? 'drop' : a === 'run' ? 'runner' : 'dot');
        const icS = Math.min(92, paneH * 0.30);
        if (o.label) c.K.label(c, o.label, c.A.x0 + 10, y0 + 44, k, { align: 'left', maxW: 520, size: 42 });
        if (vtxt(o)) c.text(vtxt(o), c.A.xr(y0 + 44) - 10, y0 + 48, { size: 50, align: 'right', role: 'accent', k: c.k(6 + i * 4, 8), maxW: 420, weight: 800 });
        const dt = sinceBeat(B[i], t), env = lubdub(dt);
        if (a === 'pulse') {
          for (const b of B[i]) { const q = t - b; if (q < 0 || q > 0.6) continue; c.draw([{ k: 'circle', x: 0, y: 0, r: 1, role, fill: false, w: 0.5 }], { x: ax, y: cy, s: icS + q * 220, plain: true, alpha: 0.5 * (1 - q / 0.6) }); }
          c.enter(k, [ax - icS, cy - icS, icS * 2, icS * 2], () => c.icon(ic, { x: ax, y: cy, s: icS * (1 + 0.2 * env), role, seed: 90 + i }));
          const eh = Math.min(165, paneH * 0.54);
          ecgTrace(c, { x: ax + 145, y: cy - eh / 2, w: c.A.xr(cy) - ax - 165, h: eh }, B[i], 2.2, role);
        } else if (a === 'spin') {
          c.enter(k, [ax - icS, cy - icS, icS * 2, icS * 2], () => c.icon(ic, { x: c.A.cx, y: cy, s: icS * 1.15, role, rot: 2 * Math.PI * num(o.rate) / 60 * t, seed: 90 + i }));
        } else if (a === 'bounce') {
          const ph = dt * num(o.rate) / 60, h = Math.sin(Math.PI * c.clamp(ph)) * Math.min(130, paneH * 0.4), sq = dt < 0.08 ? 0.18 * (1 - dt / 0.08) : 0;
          c.K.ground(c, c.A.cx, Math.min(y1 - 12, cy + icS * 0.9), 340);
          c.icon(ic, { x: c.A.cx, y: cy + 20 - h, s: icS * 0.78, sx: 1 + sq, sy: 1 - sq, role, seed: 90 + i });
        } else if (a === 'drip') {
          for (const b of B[i]) { const q = t - b; if (q < 0 || q > 1.2) continue; const fy = y0 + 84 + 0.5 * 2200 * q * q;
            if (fy < y1 - 30) c.icon(ic, { x: c.A.cx, y: fy, s: 30, role, seed: 90 + i, plain: true }); else c.icon('burst', { x: c.A.cx, y: y1 - 30, s: 36 + (q - Math.sqrt(Math.max(10, y1 - y0 - 114) / 1100)) * 260, role, plain: true, alpha: 0.6 }); }
          c.draw([{ k: 'line', pts: [[c.A.cx - 200, y1 - 22], [c.A.cx + 200, y1 - 22]], role: 'dim', w: 0.6 }], { s: 1, plain: true });
        } else if (a === 'count') {
          const n = B[i].filter((b) => b >= 0 && b <= t).length, pop = 1 + 0.15 * Math.exp(-dt * 12);
          g.save(); g.translate(c.A.cx, cy); g.scale(pop, pop); g.translate(-c.A.cx, -cy);
          c.text(c.fmtNum(n, 0), c.A.cx, cy + 48, { size: Math.min(156, paneH * 0.52), font: 'mono', quiet: true, enter: 'none', role, weight: 800 }); g.restore();
          c.icon(ic, { x: ax - 50, y: cy, s: 52 * (1 + 0.2 * env), role, seed: 90 + i });
        } else {                                       // run · fill · grow: quãng/mức/cỡ ∝ value (cùng thời gian → khác biệt là dữ liệu)
          const p = Math.abs(num(o.value)) / vmax * c.EASE.smooth(c.clamp((c.f - 4) / Math.max(1, N * 0.75 - 4)));
          if (a === 'run') {
            const x = c.lerp(c.A.x0 + 70, c.A.xr(cy) - 70, p);
            c.draw([{ k: 'line', pts: [[c.A.x0 + 20, Math.min(y1 - 14, cy + 74)], [c.A.xr(cy) - 20, Math.min(y1 - 14, cy + 74)]], role: 'dim', w: 0.5, dash: [1, 2] }], { s: 1, plain: true });
            c.icon(ic, { x, y: cy + 4 - Math.abs(Math.sin(p * 40)) * 12, s: icS * 0.85, role, seed: 90 + i });
          } else if (a === 'fill') {
            const bw = 540, bh = Math.min(104, paneH * 0.36), bx = c.A.cx - bw / 2 + 56;
            c.draw([{ k: 'rect', x: bx, y: cy - bh / 2, w: bw, h: bh, rad: 20, role: 'dim', fill: false }], { s: 1, plain: true });
            g.save(); g.fillStyle = c.col(role); g.fillRect(bx + 10, cy - bh / 2 + 10, Math.max(0, (bw - 20) * p), bh - 20); g.restore();
            c.icon(ic, { x: ax - 60, y: cy, s: 54, role, seed: 90 + i });
          } else c.icon(ic, { x: c.A.cx, y: cy, s: 26 + Math.min(110, paneH * 0.36) * Math.sqrt(p), role, seed: 90 + i });
        }
      });
    },
  };
}

// PHẦN C6 — Cảnh kết ngã ba A/B (`fork`): hai thẻ tối sáng như nhau, ≤ 4 từ mỗi thẻ, nhãn tròn A / B.
export function fork(c0, P) {
  const optA = String((P.a && P.a.label) || P.a || 'OPTION A').split(/\s+/).slice(0, 4).join(' ');
  const optB = String((P.b && P.b.label) || P.b || 'OPTION B').split(/\s+/).slice(0, 4).join(' ');
  const q = String(P.question || P.title || '').trim();
  return {
    cues: [{ f: 2, name: 'pop' }, { f: 8, name: 'pop' }],
    texts: names(q, 'A', optA, 'B', optB),
    draw(c) {
      const { g } = c;
      const cx = c.A.cx;
      const topY = q ? c.A.top + 86 : c.A.top + 40;
      // C7: không khung đứng yên — đẩy máy chậm 4% cả cảnh (inOutSine của lib/motion) + dải sáng quét chéo trên HAI thẻ
      // cùng pha (hai thẻ luôn sáng như nhau, không thiên vị phe nào).
      const u = c.clamp(c.f / Math.max(1, c.N - 1));
      const push = 1 + 0.04 * (c.MO.M.sine || c.MO.M.smooth)(u);
      const midY = (c.A.top + c.A.bottom) / 2;
      g.save();
      g.translate(cx, midY); g.scale(push, push); g.translate(-cx, -midY);
      if (q) {
        c.text(q, cx, c.A.top + 48, { size: 46, maxW: c.A.x1 - c.A.x0 - 20, k: c.k(1, 8), weight: 800 });
      }
      const gap = 28;
      const cardW = Math.min(410, ((c.A.x1 - c.A.x0) - gap) / 2);
      const cardH = 310;
      const cy = Math.min(c.A.bottom - cardH / 2 - 40, topY + (c.A.bottom - topY) * 0.46);
      const cards = [
        { tag: 'A', label: optA, x: cx - gap / 2 - cardW, f0: 2 },
        { tag: 'B', label: optB, x: cx + gap / 2, f0: 6 },
      ];
      const breathe = 1 + Math.sin(c.f * 0.1) * 0.012;
      for (const cd of cards) {
        const k = c.k(cd.f0, 8);
        const sc = (0.9 + 0.1 * c.EASE.out(k)) * breathe;
        const ccx = cd.x + cardW / 2;
        g.save();
        g.globalAlpha = k;
        g.translate(ccx, cy);
        g.scale(sc, sc);
        g.fillStyle = '#12161F';
        g.strokeStyle = '#9FB4FF';
        g.lineWidth = 3;
        g.beginPath();
        if (g.roundRect) g.roundRect(-cardW / 2, -cardH / 2, cardW, cardH, 22);
        else g.rect(-cardW / 2, -cardH / 2, cardW, cardH);
        g.fill();
        g.stroke();
        // Nhãn tròn A / B sáng như nhau ở hai thẻ
        g.fillStyle = '#F2A33A';
        g.beginPath();
        g.arc(0, -cardH / 2 + 56, 30, 0, Math.PI * 2);
        g.fill();
        g.restore();
        c.text(cd.tag, ccx, cy - cardH / 2 + 68, { size: 36, font: 'mono', role: 'bg', k, enter: 'none', weight: 900, quiet: true });
        c.text(cd.label, ccx, cy + 28, { size: 42, role: 'ink', k, enter: 'none', maxW: cardW - 36, weight: 800 });
        // dải sáng quét chéo (chu kỳ 2.2 s), cắt trong khung thẻ
        const sw = ((c.f / (c.FPS * 2.2)) % 1) * (cardW + cardH * 1.6) - cardH * 0.8;
        g.save();
        g.globalAlpha = k * 0.16;
        g.beginPath();
        if (g.roundRect) g.roundRect(cd.x, cy - cardH / 2, cardW, cardH, 22); else g.rect(cd.x, cy - cardH / 2, cardW, cardH);
        g.clip();
        const gr = g.createLinearGradient(cd.x + sw - 90, cy - cardH / 2, cd.x + sw + 90, cy + cardH / 2);
        if (gr) {
          gr.addColorStop(0, 'rgba(159,180,255,0)'); gr.addColorStop(0.5, 'rgba(232,238,255,1)'); gr.addColorStop(1, 'rgba(159,180,255,0)');
          g.fillStyle = gr;
          g.fillRect(cd.x, cy - cardH / 2, cardW, cardH);
        }
        g.restore();
      }
      g.restore();
    },
  };
}

export function ui_mock(c0, P) {                             // PHẦN W3 (`hook_ui`): khung điện thoại/trình duyệt chung chung, không sao chép app thật
  const shell = P.shell === 'browser' ? 'browser' : 'phone';
  const heading = String(P.headline || P.title || 'System Notice');
  const body = String(P.body || P.sub || '');
  const cta = String(P.button || 'Check');
  const notif = String(P.notification || P.toast || '');
  const timerFrom = P.timer_from !== undefined ? Number(P.timer_from) : null;
  const timerTo = P.timer_to !== undefined ? Number(P.timer_to) : 0;
  return {
    cues: [{ f: 2, name: 'whoosh_soft' }, { f: 14, name: 'pop' }, ...(notif ? [{ f: Math.round(c0.N * 0.45), name: 'ding' }] : [])],
    texts: names(P.kicker, heading, body, cta, notif),
    draw(c) {
      const { g } = c;
      const yb = drawHeader(c, { kicker: P.kicker }, c.k(1, 8), true);
      const pw = shell === 'browser' ? 860 : 620;
      const ph = shell === 'browser' ? 620 : 780;
      const px = c.A.cx - pw / 2;
      const py = Math.max(yb + 26, (c.A.top + c.A.bottom - ph) / 2);
      const k = c.k(2, 12);
      const sc = 0.92 + 0.08 * c.EASE.out(k);
      g.save();
      g.translate(c.A.cx, py + ph / 2); g.scale(sc, sc); g.translate(-c.A.cx, -(py + ph / 2));
      drawFinishedCard(c, px, py, pw, ph, { alpha: k, borderRole: 'cold', rad: shell === 'browser' ? 18 : 42, glass: P.glass });
      // Thanh trên chung chung (3 chấm cho trình duyệt, viên thuốc camera cho điện thoại)
      if (shell === 'browser') {
        for (let i = 0; i < 3; i++) {
          g.fillStyle = c.col(i === 0 ? 'hot' : i === 1 ? 'accent' : 'cold');
          g.beginPath(); g.arc(px + 34 + i * 24, py + 28, 7, 0, Math.PI * 2); g.fill();
        }
        g.fillStyle = 'rgba(255,255,255,0.08)';
        g.beginPath(); if (g.roundRect) g.roundRect(px + 110, py + 15, pw - 140, 26, 10); else g.rect(px + 110, py + 15, pw - 140, 26); g.fill();
      } else {
        g.fillStyle = 'rgba(255,255,255,0.14)';
        g.beginPath(); if (g.roundRect) g.roundRect(c.A.cx - 64, py + 18, 128, 14, 7); else g.rect(c.A.cx - 64, py + 18, 128, 14); g.fill();
      }
      if (P.icon) {
        c.icon(P.icon, { x: c.A.cx, y: py + 160 + bob(c, 2, 5), s: 72, role: P.icon_role || 'accent', alpha: c.k(6, 10) });
      }
      const headY = py + (P.icon ? 286 : 165);
      c.text(heading, c.A.cx, headY, { size: 54, maxW: pw - 72, k: c.k(6, 10), weight: 800 });
      if (body) {
        c.text(body, c.A.cx, headY + 96, { size: 36, role: 'dim', maxW: pw - 80, k: c.k(10, 10), weight: 600 });
      }
      if (timerFrom !== null) {
        const u = c.clamp((c.f - 6) / Math.max(1, c.N * 0.65));
        const cur = c.lerp(timerFrom, timerTo, c.EASE.out(u));
        const tStr = `${c.fmtNum(cur, P.decimals ?? 1)}${P.timer_unit || 's'}`;
        c.text(tStr, c.A.cx, headY + 195, { size: 68, font: 'mono', role: 'accent', k: c.k(8, 8), enter: 'none', quiet: u < 1, weight: 900 });
      }
      // Nút bấm chung chung ở đáy khung UI
      const bw = Math.min(360, pw - 120), bh = 68, bx = c.A.cx - bw / 2, by = py + ph - 120;
      const pulse = c.f >= Math.round(c.N * 0.55) && c.f <= Math.round(c.N * 0.65) ? 0.96 : 1.0;
      g.save();
      g.translate(c.A.cx, by + bh / 2); g.scale(pulse, pulse); g.translate(-c.A.cx, -(by + bh / 2));
      g.fillStyle = c.col(P.button_role || 'accent');
      g.beginPath(); if (g.roundRect) g.roundRect(bx, by, bw, bh, 16); else g.rect(bx, by, bw, bh); g.fill();
      g.restore();
      c.text(cta, c.A.cx, by + bh / 2 + 12, { size: 34, role: 'bg', k: c.k(14, 8), enter: 'none', weight: 800, maxW: bw - 24 });
      if (notif) {
        const kn = c.k(Math.round(c.N * 0.45), 10);
        if (kn > 0.02) {
          const ny = py - 24 + (1 - c.EASE.out(kn)) * -36;
          drawFinishedCard(c, px + 36, ny, pw - 72, 74, { alpha: kn, borderRole: 'accent', rad: 16 });
          c.text(notif, c.A.cx, ny + 48, { size: 30, role: 'ink', k: kn, enter: 'none', maxW: pw - 110, weight: 700 });
        }
      }
      g.restore();
    },
  };
}

export function checklist(c0, P) {                           // PHẦN W3 (`checklist_tip`): thẻ ghi chú + dấu tick bật lên đúng từ khoá
  const rawItems = (P.items || []).slice(0, 5);
  const items = rawItems.map((it) => (typeof it === 'string' ? { text: it } : (it || { text: '' })));
  const N = c0.N, n = Math.max(1, items.length), stride = Math.max(8, Math.floor(0.68 * N / n));
  return {
    cues: items.map((it, i) => ({ f: it.u !== undefined ? Math.round(Number(it.u) * N) : (8 + i * stride), name: i === n - 1 ? 'ding' : 'pop' })),
    texts: names(P.kicker, P.title, ...items.map((it) => it.text), P.source),
    draw(c) {
      const { g } = c;
      const yb = drawHeader(c, P, c.k(1, 10));
      const cw = c.A.x1 - c.A.x0 - 20, cx0 = c.A.x0 + 10;
      const topY = Math.max(yb + 28, c.A.top + 80);
      const rowH = Math.min(128, Math.max(86, (c.A.bottom - topY - (P.source ? 88 : 34)) / Math.max(1, n)));
      const cardH = rowH * n + 44;
      drawFinishedCard(c, cx0, topY, cw, cardH, { alpha: c.k(2, 10), borderRole: 'accent', glass: P.glass });
      items.forEach((it, i) => {
        const f0 = it.u !== undefined ? Math.round(Number(it.u) * N) : (8 + i * stride);
        const k = c.k(f0, 8), ry = topY + 22 + i * rowH + rowH / 2, bx = cx0 + 54;
        g.save();
        g.strokeStyle = c.col(k > 0.2 ? 'accent' : 'dim'); g.lineWidth = 3.5;
        g.beginPath(); if (g.roundRect) g.roundRect(bx - 22, ry - 22, 44, 44, 10); else g.rect(bx - 22, ry - 22, 44, 44); g.stroke();
        if (k > 0.05) {
          g.fillStyle = c.col('accent'); g.globalAlpha *= c.EASE.out(k);
          g.beginPath(); if (g.roundRect) g.roundRect(bx - 22, ry - 22, 44, 44, 10); else g.rect(bx - 22, ry - 22, 44, 44); g.fill();
          g.strokeStyle = c.col('bg'); g.lineWidth = 5; g.lineCap = 'round'; g.lineJoin = 'round';
          g.beginPath(); g.moveTo(bx - 11, ry + 1); g.lineTo(bx - 2, ry + 10); g.lineTo(bx + 12, ry - 9); g.stroke();
        }
        g.restore();
        c.text(it.text, bx + 48, ry + 14, { size: 40, align: 'left', role: k > 0.2 ? 'ink' : 'dim', k: c.k(Math.max(1, f0 - 4), 8), maxW: cw - 130, weight: 700 });
      });
      if (P.source) {
        c.text(P.source, c.A.cx, Math.min(c.A.bottom - 24, topY + cardH + 46), { size: 28, font: 'mono', role: 'dim', k: c.k(14, 8), maxW: cw });
      }
    },
  };
}
