// Beat số liệu: đếm, so sánh, đồ thị, đồng hồ đo — tách từ engines/html/beats.js (PHẦN F2); beats.js vẫn là cửa vào và re-export.
import {
  beatTimes, bob, decN, decOf, drawFinishedCard, drawHeader, drawLegend, drawUnits, ecgTrace, fitText, fmtV, hasHdr, labOf,
  legendOf, lubdub, names, nice, num, perUnit, sinceBeat, tagY, unitGrid,
} from './kit.js';
import { alt10 } from './layouts.js';

function counterGiant(c0, P) {                        // một con số khổng lồ + thanh tiến độ mảnh chạy theo
  const N = c0.N, f0 = 4, f1 = Math.max(f0 + 10, Math.round((P.land ?? 0.6) * N)), from = Number(P.from ?? 0), to = Number(P.to ?? P.value ?? 0), dec = P.decimals ?? 0;
  const final = `${P.prefix || ''}${c0.fmtNum(to, dec)}${P.suffix || ''}`;
  return {
    cues: [...Array.from({ length: Math.min(10, Math.floor((f1 - f0) / 3)) }, (_, i) => ({ f: f0 + i * 3, name: 'tick' })), { f: f1, name: 'hit', kick: 0.8 }],
    texts: names(P.title, final, P.unit, P.label),
    draw(c) {
      const yb = drawHeader(c, P, c.k(1, 10)), k = c.clamp((c.f - f0) / (f1 - f0)), e = c.EASE.out(k), landed = c.f >= f1;
      const txt = landed ? final : `${P.prefix || ''}${c.fmtNum(c.lerp(from, to, e), dec)}${P.suffix || ''}`;
      const botNeed = 68 + (P.unit ? 92 : 0) + (P.label ? 104 : 0) + 36;
      const avail = Math.max(160, c.A.bottom - botNeed - yb - 24);
      const numSize = Math.min(final.length > 5 ? 210 : 280, Math.max(116, avail * 0.78));
      const cy = yb + 24 + numSize * 0.84 + Math.max(0, (avail - numSize * 1.06) * 0.48);
      const sc = landed ? 1 + Math.max(0, 1 - (c.f - f1) / 8) * 0.16 : 0.92 + 0.08 * e;
      c.g.save(); c.g.translate(c.A.cx, cy - numSize * 0.3); c.g.scale(sc, sc); c.g.rotate(landed ? 0 : (1 - e) * -0.05); c.g.translate(-c.A.cx, -(cy - numSize * 0.3));
      const nb = c.text(txt, c.A.cx, cy, { size: numSize, quiet: !landed, enter: 'none', maxW: 940, track: -0.02, weight: 900 });
      c.g.restore();
      const bw = 760, bx = c.A.cx - bw / 2, barY = nb.y1 + 26;
      c.g.fillStyle = c.col('dim'); c.g.fillRect(bx, barY, bw, 10);
      c.g.fillStyle = c.col(P.role || 'hot'); c.g.fillRect(bx, barY, bw * Math.max(0.01, e), 10);
      if (P.icon) c.icon(P.icon, { x: bx + bw * e, y: barY + 5, s: 40, role: P.icon_role || 'accent', p: e });
      let curY = barY + 24;
      if (P.unit) { const ub = c.text(P.unit, c.A.cx, curY + 58, { size: 58, role: 'accent', k: c.k(6, 8), maxW: 820 }); curY = ub.y1; }
      if (P.label) c.K.tag(c, P.label, c.A.cx, tagY(c, curY + 82), c.k(f1 + 4, 9));
    },
  };
}
function counterBar(c0, P) {                          // cột dâng như mực nước, con số cưỡi trên mặt cột
  const N = c0.N, f0 = 6, f1 = Math.max(f0 + 12, Math.round((P.land ?? 0.6) * N)), from = Number(P.from ?? 0), to = Number(P.to ?? P.value ?? 0), dec = P.decimals ?? 0;
  const final = `${P.prefix || ''}${c0.fmtNum(to, dec)}${P.suffix || ''}`, top = Math.max(Math.abs(to), Math.abs(from), 1e-9);
  return {
    cues: [{ f: f0, name: 'riser' }, { f: f1, name: 'ding', kick: 0.6 }], texts: names(P.title, final, P.unit, P.label),
    draw(c) {
      const yb = drawHeader(c, P, c.k(1, 10)), botNeed = (P.icon ? 96 : 16) + (P.unit ? 74 : 0) + (P.label ? 96 : 0) + 36;
      const base = Math.min(c.A.bottom - botNeed, 1160), Hmax = Math.max(170, Math.min(480, base - yb - 150));
      const k = c.clamp((c.f - f0) / (f1 - f0)), e = c.EASE.out(k);
      const v = c.lerp(from, to, e), h = Hmax * Math.abs(v) / top * (0.25 + 0.75) + 6, x = c.A.cx - 115, w = 230, landed = c.f >= f1;
      c.g.fillStyle = c.col('dim'); c.g.globalAlpha = 0.35; c.g.fillRect(x, base - Hmax, w, Hmax); c.g.globalAlpha = 1;
      const wav = (i) => Math.sin(c.f * 0.25 + i * 0.9) * 8 * (1 - (landed ? Math.min(1, (c.f - f1) / 20) : 0));
      c.draw([{ k: 'poly', pts: [[x, base], [x, base - h + wav(0)], [x + w * 0.33, base - h + wav(1)], [x + w * 0.66, base - h + wav(2)], [x + w, base - h + wav(3)], [x + w, base]], role: P.role || 'cold' }], { s: 1, plain: true });
      c.text(landed ? final : `${P.prefix || ''}${c.fmtNum(v, dec)}${P.suffix || ''}`, c.A.cx, Math.max(yb + 108, base - h - 32), { size: 108, quiet: !landed, enter: 'none', maxW: 820 });
      let y = base;
      if (P.icon) { c.icon(P.icon, { x: c.A.cx, y: y + 54, s: 44, role: P.icon_role, p: e }); y += 96; }
      if (P.unit) { const ub = c.text(P.unit, c.A.cx, y + 60, { size: 52, role: 'accent', k: c.k(6, 8), maxW: 760 }); y = ub.y1; }
      if (P.label) c.K.tag(c, P.label, c.A.cx, tagY(c, y + 78), c.k(f1 + 4, 9));
    },
  };
}

function compareSplit(c0, P) {                        // màn hình chia đôi: hai vật khổng lồ đối mặt, đường chia trượt vào
  const l = P.left || {}, r = P.right || {};
  const lab = (o) => (o.value !== undefined ? `${c0.fmtNum(o.value, decOf(o, P))}${o.unit ? ' ' + o.unit : ''}` : '');
  const win = (Number(l.value) || 0) >= (Number(r.value) || 0) ? 'l' : 'r';
  return {
    cues: [{ f: 3, name: 'whoosh' }, { f: 12, name: 'pop' }, { f: 20, name: 'pop' }, { f: 32, name: 'hit', kick: 0.6 }],
    texts: names(P.title, l.label, r.label, lab(l), lab(r), P.result),
    draw(c) {
      const yb = drawHeader(c, P, c.k(1, 10)), kd = c.EASE.out(c.k(3, 12)), mx = c.A.cx;
      const y0 = Math.max(yb + 26, c.A.top + 36), y1 = c.A.bottom - (P.result ? 102 : 24);
      const availH = Math.max(190, y1 - y0 - 155), sBase = Math.min(148, availH * 0.42), cy = y0 + availH * 0.5;
      c.g.save(); c.g.strokeStyle = c.col('ink'); c.g.lineWidth = 4; c.g.beginPath(); c.g.moveTo(mx + 50, y0 + (y1 - y0) * (1 - kd)); c.g.lineTo(mx - 50, y1); c.g.stroke(); c.g.restore();
      [[l, mx - 245, 'l', 12], [r, mx + 245, 'r', 20]].forEach(([o, x, side, f0]) => {
        const k = c.k(f0, 12), s = sBase * (side === win ? 1.1 : 0.94), y = cy + bob(c, f0, 8);
        c.enter(k, [x - s, y - s, 2 * s, 2 * s], () => c.icon(o.icon || 'dot', { x, y, s, role: o.role || (side === win ? 'hot' : 'cold'), p: o.p ?? 0.6 }), 'pop');
        let ty = cy + sBase * 1.1 + 66;
        if (lab(o)) { const vb = c.text(lab(o), x, Math.min(y1 - (o.label ? 68 : 16), ty), { size: 58, k: c.k(f0 + 6, 8), role: side === win ? 'accent' : 'ink', maxW: 410 }); ty = vb.y1 + 54; }
        if (o.label) c.K.label(c, o.label, x, Math.min(y1 - 12, ty), c.k(f0 + 8, 8), { align: 'center', maxW: 390, size: 42 });
      });
      if (P.vs) { const k = c.k(26, 6); c.enter(k, [mx - 70, cy - 70, 140, 140], () => c.draw([{ k: 'circle', x: 0, y: 0, r: 1, role: 'bg' }, { k: 'circle', x: 0, y: 0, r: 1, role: 'ink', fill: false }], { x: mx, y: cy, s: 62 }), 'pop');
        c.text(P.vs, mx, cy + 18, { size: 46, k, enter: 'none', font: 'mono', quiet: true }); }
      if (P.result) c.K.tag(c, P.result, mx, tagY(c, y1 + 64), c.k(32, 9));
    },
  };
}
function compareBalance(c0, P) {                      // cân đòn: hai vật trên hai đĩa, cân nghiêng về bên nặng hơn
  const l = P.left || {}, r = P.right || {}, lv = Number(l.value) || 0, rv = Number(r.value) || 0;
  const lab = (o) => (o.value !== undefined ? `${c0.fmtNum(o.value, decOf(o, P))}${o.unit ? ' ' + o.unit : ''}` : '');
  const tilt = Math.max(-0.28, Math.min(0.28, (rv - lv) / Math.max(lv, rv, 1e-9) * 0.36));
  return {
    cues: [{ f: 8, name: 'thunk' }, { f: 16, name: 'thunk' }, { f: 26, name: 'creak', kick: 0.4 }], texts: names(P.title, l.label, r.label, lab(l), lab(r), P.result),
    draw(c) {
      const yb = drawHeader(c, P, c.k(1, 10));
      const kt = c.k(22, 22, false), wob = Math.sin(c.f * 0.35) * 0.05 * Math.max(0, 1 - (c.f - 22) / 30) * (c.f > 22 ? 1 : 0);
      const baseY = c.A.bottom - (P.result ? 114 : 30), availH = Math.max(240, baseY - yb - 40);
      const a = tilt * c.EASE.spring(kt) + wob, px = c.A.cx, py = yb + 40 + availH * 0.28, arm = 305, panDrop = Math.min(125, availH * 0.24);
      c.draw([{ k: 'line', pts: [[px, py], [px, baseY - 12]], role: 'dim', w: 1.2 }, { k: 'poly', pts: [[px - 24, py + 4], [px + 24, py + 4], [px, py - 30]], role: 'accent' },
              { k: 'rect', x: px - 120, y: baseY - 22, w: 240, h: 22, rad: 8, role: 'dim' }], { s: 1, plain: true });
      c.draw([{ k: 'line', pts: [[px - arm * Math.cos(a), py - arm * Math.sin(a)], [px + arm * Math.cos(a), py + arm * Math.sin(a)]], role: 'ink', w: 1.6 }], { s: 1 });
      [[l, -1, 8], [r, 1, 16]].forEach(([o, sd, f0]) => {
        const ex = px + sd * arm * Math.cos(a), ey = py + sd * arm * Math.sin(a), panY = ey + panDrop, panR = Math.min(96, availH * 0.19);
        c.draw([{ k: 'line', pts: [[ex, ey], [ex - panR * 0.82, panY]], role: 'dim', w: 0.5 }, { k: 'line', pts: [[ex, ey], [ex + panR * 0.82, panY]], role: 'dim', w: 0.5 },
                { k: 'arc', x: ex, y: panY, r: panR, a0: 0, a1: Math.PI, role: 'ink', w: 1.2 }], { s: 1, plain: true });
        c.enter(c.k(f0, 10), [ex - 80, panY - 150, 160, 150], () => c.icon(o.icon || 'dot', { x: ex, y: panY - 68, s: 68, role: o.role, p: o.p ?? 0.6 }), 'slide');
        let ty = panY + panR + 46;
        if (lab(o)) { const vb = c.text(lab(o), ex, Math.min(baseY - (o.label ? 66 : 16), ty), { size: 48, k: c.k(f0 + 6, 8), role: 'accent', maxW: 380 }); ty = vb.y1 + 48; }
        if (o.label) c.K.label(c, o.label, ex, Math.min(baseY - 12, ty), c.k(f0 + 8, 8), { align: 'center', maxW: 360, size: 38 });
      });
      if (P.result) c.K.tag(c, P.result, px, tagY(c, c.A.bottom - 36), c.k(30, 9));
    },
  };
}

export function counterUnits(c0, P) {                        // isotype: đúng số đơn vị rơi vào lưới (khối 10), số đếm chạy theo số biểu tượng
  const N = c0.N, f0 = 6, f1 = Math.max(f0 + 14, Math.round((P.land ?? 0.66) * N)), to = num(P.to ?? P.value), dec = P.decimals ?? decN(to);
  const per = perUnit([to], num(P.max_units, 100), num(P.per)), n = Math.abs(to) / per, cnt = Math.ceil(n - 1e-9);
  const final = fmtV(c0, to, dec, P), legend = per !== 1 || P.per_label ? legendOf(c0, per, P, P.per_unit || P.unit) : '';
  const fOf = (i) => f0 + (f1 - f0) * (cnt > 1 ? i / (cnt - 1) : 0);
  return {
    cues: [...Array.from({ length: Math.min(10, Math.floor(cnt / 10)) }, (_, b) => ({ f: Math.round(fOf(b * 10 + 9)), name: 'tick' })), { f: f1, name: 'ding', kick: 0.5 }],
    texts: names(P.title, final, P.unit, P.label, legend && `= ${legend}`),
    draw(c) {
      const yb = drawHeader(c, P, c.k(1, 10)), ny = Math.max(yb + 126, c.A.top + 150), landed = c.f >= f1;
      let gy = ny + 48;
      if (P.unit) { const ub = c.text(P.unit, c.A.cx, ny + 76, { size: 50, role: 'accent', k: c.k(4, 8), maxW: 800 }); gy = ub.y1 + 24; }
      const botNeed = (legend ? 62 : 0) + (P.label ? 92 : 0) + 38;
      const grid = unitGrid(n, { x: c.A.x0, y: gy, w: c.A.x1 - c.A.x0, h: Math.max(150, c.A.bottom - botNeed - gy) }, { maxS: 120 });
      const shown = drawUnits(c, grid, n, { icon: P.icon, role: P.icon_role || P.role, fOf, seed: 7 });
      const v = Math.sign(to) * Math.min(Math.abs(to), shown * per), pop = landed ? 1 + Math.max(0, 1 - (c.f - f1) / 7) * 0.1 : 1;
      c.g.save(); c.g.translate(c.A.cx, ny - 44); c.g.scale(pop, pop); c.g.translate(-c.A.cx, -(ny - 44));
      c.text(landed ? final : fmtV(c, v, dec, P), c.A.cx, ny, { size: 132, quiet: !landed, enter: 'none', maxW: 900, weight: 900 });
      c.g.restore();
      let ly = grid.y0 + grid.h + 52;
      if (legend) { drawLegend(c, P.icon, P.icon_role || P.role, legend, c.A.cx, Math.min(c.A.bottom - (P.label ? 102 : 34), ly), c.k(f0 + 6, 8)); ly += 78; }
      if (P.label) c.K.tag(c, P.label, c.A.cx, tagY(c, ly + (legend ? 14 : 26)), c.k(f1 + 4, 9));
    },
  };
}

// bánh xe số kiểu đồng hồ km: chữ số hàng p chỉ quay khi các hàng thấp hơn đang qua 9 → 0 (nhớ cơ khí)
const wheel = (V, p) => {
  const base = 10 ** p, d = Math.floor(V / base) % 10;
  if (p === 0) return ((V % 10) + 10) % 10;
  const r = (V % base) / base;
  return d + (r > 0.9 ? (r - 0.9) * 10 : 0);
};
/** ô chữ số mono của một chuỗi số: [{ch, digit, p}] (p = hàng của chữ số, 0 = hàng đơn vị nhỏ nhất) */
const cellsOf = (str) => {
  let p = 0; const out = [];
  for (let i = str.length - 1; i >= 0; i--) { const ch = str[i], dg = ch >= '0' && ch <= '9'; out.unshift({ ch, digit: dg, p: dg ? p++ : -1 }); }
  return out;
};
export function counterOdometer(c0, P) {                     // đồng hồ cơ: từng bánh xe chữ số lăn, hàng cao chỉ nhích khi hàng thấp qua 9
  const N = c0.N, f0 = 5, f1 = Math.max(f0 + 14, Math.round((P.land ?? 0.62) * N)), from = num(P.from), to = num(P.to ?? P.value), dec = P.decimals ?? decN(to);
  const body = c0.fmtNum(Math.abs(to), dec), cells = cellsOf(body), sc = 10 ** dec, final = fmtV(c0, to, dec, P);
  return {
    cues: [{ f: f0, name: 'riser' }, ...Array.from({ length: Math.min(8, Math.floor((f1 - f0) / 4)) }, (_, i) => ({ f: f0 + 2 + i * 4, name: 'click' })), { f: f1, name: 'ding', kick: 0.6 }],
    texts: names(P.title, final, P.unit, P.label),
    draw(c) {
      const yb = drawHeader(c, P, c.k(1, 10)), landed = c.f >= f1;
      const topNeed = P.icon ? 136 : 44, botNeed = (P.unit ? 90 : 0) + (P.label ? 104 : 0) + 52;
      const avail = Math.max(130, c.A.bottom - botNeed - (yb + topNeed));
      const e = c.EASE.out(c.clamp((c.f - f0) / (f1 - f0))), V = Math.round(Math.abs(c.lerp(from, to, e)) * sc * 1000) / 1000;
      const Vp = Math.abs(c.lerp(from, to, c.EASE.out(c.clamp((c.f - 1 - f0) / (f1 - f0))))) * sc;
      const size = Math.min(200, 880 / Math.max(3, cells.length) * 1.5, Math.max(92, avail * 0.72)), m = c.text('0', 0, 0, { size, font: 'mono', k: 0, track: 0 });
      const cw = m.x1 - m.x0, ch = size * 1.18, x0 = c.A.cx - cw * cells.length / 2;
      const top = yb + topNeed + Math.max(0, (avail - ch) * 0.45), cy = top + size * 0.86;
      c.g.save(); c.g.fillStyle = c.mix(c.pal.bg, c.col('ink'), 0.1); c.g.fillRect(x0 - 26, top - 22, cw * cells.length + 52, ch + 44); c.g.restore();
      c.draw([{ k: 'rect', x: x0 - 26, y: top - 22, w: cw * cells.length + 52, h: ch + 44, rad: 18, role: 'dim', fill: false }], { s: 1, plain: true });
      cells.forEach((cl, i) => {
        const x = x0 + cw * (i + 0.5);
        if (!cl.digit || landed) return;
        const w = wheel(V, cl.p), d0 = Math.floor(w), fr = w - d0, speed = Math.abs(V - Vp) / 10 ** cl.p;   // tốc độ bánh xe (số/frame)
        const lead = V < 10 ** cl.p && cl.p > 0;                                 // chữ số đầu chưa tới: bánh xe tối (số 0 mờ)
        c.g.save(); c.g.beginPath(); c.g.rect(x - cw / 2 + 3, top, cw - 6, ch); c.g.clip();
        for (const [dg, off] of [[d0, -fr], [(d0 + 1) % 10, 1 - fr], [(d0 + 9) % 10, -1 - fr]]) {
          const y = cy + off * ch, al = speed > 0.6 ? 0.55 : 1;
          if (Math.abs(off) > 1.05) continue;
          c.g.globalAlpha = al * (lead ? 0.3 : 1);
          c.text(String(dg), x, y, { size, font: 'mono', quiet: true, enter: 'none', track: 0, role: 'ink' });
        }
        c.g.restore();
      });
      if (landed) {                                     // đứng: cả dãy số là MỘT dòng chữ mono trùng khít các ô (OCR đọc được)
        c.g.save(); c.g.beginPath(); c.g.rect(x0, top, cw * cells.length, ch); c.g.clip();
        c.text(body, c.A.cx, cy, { size, font: 'mono', enter: 'none', track: 0, maxW: 2000 });
        c.g.restore();
      } else cells.forEach((cl, i) => { if (!cl.digit) c.text(cl.ch, x0 + cw * (i + 0.5), cy, { size, font: 'mono', quiet: true, enter: 'none', track: 0 }); });
      c.g.save(); c.g.globalAlpha *= 0.35; c.g.fillStyle = c.pal.bg; c.g.fillRect(x0 - 20, cy - size * 0.36 - 2, cw * cells.length + 40, 4); c.g.restore();   // khe giữa bánh xe
      const sgn = to < 0 ? '-' : '';
      if (P.prefix || sgn) c.text(`${sgn}${P.prefix || ''}`, x0 - 40, cy, { size: size * 0.6, align: 'right', role: 'accent', k: c.k(3, 8) });
      if (P.suffix) c.text(P.suffix, x0 + cw * cells.length + 40, cy, { size: size * 0.6, align: 'left', role: 'accent', k: c.k(3, 8) });
      let y = top + ch + 28;
      if (P.unit) { const ub = c.text(P.unit, c.A.cx, y + 60, { size: 58, role: 'accent', k: c.k(4, 8), maxW: 840 }); y = ub.y1; }
      if (P.icon) c.icon(P.icon, { x: c.A.cx, y: Math.max(yb + 62, top - 82) + bob(c, 2, 6), s: 56, role: P.icon_role, p: e });
      if (P.label) c.K.tag(c, P.label, c.A.cx, tagY(c, y + 82), c.k(f1 + 4, 9));
    },
  };
}

export function counterFlap(c0, P) {                         // bảng lật (split-flap): mỗi ô lật qua từng chữ số tới đích, ô sau trễ hơn ô trước
  const N = c0.N, f0 = 4, f1 = Math.max(f0 + 16, Math.round((P.land ?? 0.66) * N)), to = num(P.to ?? P.value), dec = P.decimals ?? decN(to);
  const body = fmtV(c0, to, dec, P), cells = cellsOf(body), FL = 3;          // một lần lật = 3 frame (lá trên gập · lá dưới mở)
  const fromV = Math.round(Math.abs(num(P.from)) * 10 ** dec);
  const plan = cells.map((cl, i) => {
    if (!cl.digit) return null;
    const st = f0 + i * 2, tgt = +cl.ch, a = Math.floor(fromV / 10 ** cl.p) % 10;     // chữ số xuất phát cùng hàng của `from`
    const base = (tgt - a + 10) % 10, avail = Math.max(0, Math.floor((f1 - st) / FL)), laps = Math.max(0, Math.floor((avail - base) / 10));
    return { st, a, n: base + laps * 10 };
  });
  const last = Math.max(f0 + 1, ...plan.filter(Boolean).map((q) => q.st + q.n * FL));
  return {
    cues: [{ f: f0, name: `typing:${Math.max(0.3, (last - f0) / c0.FPS).toFixed(2)}` }, { f: last, name: 'click' }, { f: last + 2, name: 'ding', kick: 0.5 }],
    texts: names(P.title, body, P.unit, P.label),
    draw(c) {
      const yb = drawHeader(c, P, c.k(1, 10)), landed = c.f >= last;
      const topNeed = P.icon ? 132 : 42, botNeed = (P.unit ? 90 : 0) + (P.label ? 104 : 0) + 50;
      const avail = Math.max(130, c.A.bottom - botNeed - (yb + topNeed));
      const size = Math.min(185, 860 / Math.max(3, cells.length) * 1.45, Math.max(88, avail * 0.72)), m = c.text('0', 0, 0, { size, font: 'mono', k: 0, track: 0 });
      const cw = m.x1 - m.x0, gap = cw * 0.08, ch = size * 1.22, x0 = c.A.cx - cw * cells.length / 2;
      const top = yb + topNeed + Math.max(0, (avail - ch) * 0.45), cy = top + size * 0.84, hinge = top + ch / 2;
      const plate = c.mix(c.pal.bg, c.col('ink'), 0.13), plate2 = c.mix(c.pal.bg, c.col('ink'), 0.2);
      cells.forEach((cl, i) => {
        const x = x0 + cw * (i + 0.5), q = plan[i], g = c.g;
        g.save(); g.fillStyle = plate; g.fillRect(x - cw / 2 + gap, top, cw - 2 * gap, ch); g.restore();
        if (!q) { c.text(cl.ch, x, cy, { size, font: 'mono', quiet: true, enter: 'none', track: 0 }); return; }
        const done = c.clamp(Math.floor((c.f - q.st) / FL), 0, q.n), cur = (q.a + done) % 10, nxt = (cur + 1) % 10;
        const ph = done < q.n && c.f >= q.st ? ((c.f - q.st) % FL + 0.5) / FL : 0;
        const half = (dg, upper, sy = 1, shadeK = 0) => {                       // nửa trên/dưới của một chữ số (gập quanh bản lề)
          g.save(); g.beginPath(); g.rect(x - cw / 2 + gap, upper ? top : hinge, cw - 2 * gap, ch / 2); g.clip();
          g.translate(0, hinge); g.scale(1, sy); g.translate(0, -hinge);
          if (shadeK) { g.fillStyle = plate2; g.fillRect(x - cw / 2 + gap, upper ? top : hinge, cw - 2 * gap, ch / 2); }
          c.text(String(dg), x, cy, { size, font: 'mono', quiet: true, enter: 'none', track: 0, role: 'ink' });
          if (shadeK) { g.fillStyle = `rgba(0,0,0,${0.55 * shadeK})`; g.fillRect(x - cw / 2, top, cw, ch); }
          g.restore();
        };
        if (landed) return;
        if (ph <= 0) { half(cur, true); half(cur, false); return; }
        half(nxt, true); half(cur, false);                                       // phía sau: nửa trên số mới, nửa dưới số cũ
        if (ph < 0.5) half(cur, true, Math.cos(ph * Math.PI), ph * 2);           // lá trên (số cũ) gập xuống
        else half(nxt, false, -Math.cos(ph * Math.PI), (1 - ph) * 2);            // lá dưới (số mới) mở ra
      });
      if (landed) c.text(body, c.A.cx, cy, { size, font: 'mono', enter: 'none', track: 0, maxW: 2000 });
      c.g.save(); c.g.fillStyle = c.pal.bg; c.g.fillRect(x0, hinge - 2, cw * cells.length, 4); c.g.restore();      // bản lề
      if (P.icon) c.icon(P.icon, { x: c.A.cx, y: Math.max(yb + 62, top - 82) + bob(c, 2, 6), s: 56, role: P.icon_role });
      let y = top + ch + 26;
      if (P.unit) { const ub = c.text(P.unit, c.A.cx, y + 60, { size: 58, role: 'accent', k: c.k(4, 8), maxW: 840 }); y = ub.y1; }
      if (P.label) c.K.tag(c, P.label, c.A.cx, tagY(c, y + 82), c.k(last + 4, 9));
    },
  };
}

// đồng hồ kim: thang tự chọn từ dữ liệu (min..max bội số đẹp), vùng đỏ từ `danger`, kim vượt rồi rung như cảm biến thật
function drawDial(c, o) {
  const { x, y, R, lo, hi, v, k, danger, dec } = o, a0 = Math.PI * 0.8, a1 = Math.PI * 2.2, A = (val) => c.lerp(a0, a1, c.clamp((val - lo) / Math.max(1e-9, hi - lo)));
  c.draw([{ k: 'arc', x: 0, y: 0, r: 1, a0, a1, role: 'dim', w: 0.7 }], { x, y, s: R, plain: true, k });
  if (danger !== undefined && danger < hi) c.draw([{ k: 'arc', x: 0, y: 0, r: 1, a0: A(danger), a1, role: 'hot', w: 1.6 }], { x, y, s: R * 0.94, plain: true, k });
  const step = nice((hi - lo) / 5), g = c.g;
  for (let t = Math.ceil(lo / step) * step, i = 0; t <= hi + 1e-9 && i < 12; t += step, i++) {
    const a = A(t), ca = Math.cos(a), sa = Math.sin(a);
    c.draw([{ k: 'line', pts: [[x + ca * R * 0.84, y + sa * R * 0.84], [x + ca * R * 0.98, y + sa * R * 0.98]], role: 'ink', w: 0.6 }], { s: 1, plain: true, alpha: k });
    c.text(c.fmtNum(t, decN(step)), x + ca * R * 0.68, y + sa * R * 0.68 + 14, { size: 36, font: 'mono', role: 'dim', quiet: true, enter: 'none', k });
    for (let j = 1; j < 5 && t + step * j / 5 <= hi; j++) {
      const b = A(t + step * j / 5);
      g.save(); g.globalAlpha *= 0.5 * k; c.draw([{ k: 'line', pts: [[x + Math.cos(b) * R * 0.91, y + Math.sin(b) * R * 0.91], [x + Math.cos(b) * R * 0.98, y + Math.sin(b) * R * 0.98]], role: 'dim', w: 0.4 }], { s: 1, plain: true }); g.restore();
    }
  }
  const a = A(v), hot = danger !== undefined && v >= danger;
  c.draw([{ k: 'poly', pts: [[x + Math.cos(a) * R * 0.9, y + Math.sin(a) * R * 0.9], [x + Math.cos(a + 1.57) * 14, y + Math.sin(a + 1.57) * 14], [x - Math.cos(a) * 40, y - Math.sin(a) * 40], [x + Math.cos(a - 1.57) * 14, y + Math.sin(a - 1.57) * 14]], role: hot ? 'hot' : 'accent' },
          { k: 'circle', x, y, r: 26, role: 'ink' }], { s: 1, plain: true, alpha: k });
  return { dec };
}
function dialRange(vals, P) {
  const top = Math.max(...vals, num(P.danger, -Infinity));
  const lo = P.min !== undefined ? num(P.min) : Math.min(0, ...vals), hi = P.max !== undefined ? num(P.max) : lo + nice((top - lo) * 1.18 || 1) ;
  return [lo, Math.max(hi, lo + 1e-6)];
}
export function counterGauge(c0, P) {                        // đồng hồ kim: kim quét theo giá trị, vượt nhẹ rồi rung (cảm biến sống)
  const N = c0.N, f0 = 6, f1 = Math.max(f0 + 12, Math.round((P.land ?? 0.6) * N)), from = num(P.from), to = num(P.to ?? P.value), dec = P.decimals ?? decN(to);
  const [lo, hi] = dialRange([from, to], P), final = fmtV(c0, to, dec, P);
  return {
    cues: [{ f: f0, name: 'whoosh_soft' }, { f: f1, name: P.danger !== undefined && to >= num(P.danger) ? 'warn' : 'ding', kick: 0.6 }],
    texts: names(P.title, final, P.unit, P.label),
    draw(c) {
      const yb = drawHeader(c, P, c.k(1, 10)), landed = c.f >= f1;
      const botNeed = 122 + (P.unit ? 68 : 0) + (P.label ? 92 : 0) + 36;
      const availDial = Math.max(220, c.A.bottom - botNeed - yb - 20);
      const R = Math.min(280, availDial / 1.62), cy = yb + 20 + R + Math.max(0, (availDial - R * 1.62) * 0.4);
      const t = c.clamp((c.f - f0) / (f1 - f0)), e = c.EASE.back(t, 1.4), live = landed ? (c.noise(c.f, 3) * 0.6 + Math.sin(c.f * 0.9) * 0.4) * (hi - lo) * 0.006 : 0;
      const v = c.lerp(from, to, e) + live;
      drawDial(c, { x: c.A.cx, y: cy, R, lo, hi, v, k: c.k(1, 10), danger: P.danger !== undefined ? num(P.danger) : undefined, dec });
      const ry = cy + R * 0.7 + 56, rSize = Math.min(118, Math.max(76, R * 0.44));
      const rb = c.text(landed ? final : fmtV(c, c.lerp(from, to, Math.min(1, e)), dec, P), c.A.cx, ry, { size: rSize, quiet: !landed, enter: 'none', maxW: 820, weight: 900 });
      let y = rb.y1;
      if (P.unit) { const ub = c.text(P.unit, c.A.cx, y + 54, { size: 50, role: 'accent', k: c.k(4, 8), maxW: 800 }); y = ub.y1; }
      if (P.icon) c.icon(P.icon, { x: c.A.cx, y: cy - R * 0.46, s: Math.min(54, R * 0.2), role: P.icon_role, p: t });
      if (P.label) c.K.tag(c, P.label, c.A.cx, tagY(c, y + 78), c.k(f1 + 4, 9));
    },
  };
}
export function compareRace(c0, P) {                         // đua về phía camera: tốc độ ∝ giá trị (faster: higher|lower) → bên thắng chạm đích đúng lúc land
  const l = P.left || {}, r = P.right || {}, lower = P.faster === 'lower';
  const sp = [l, r].map((o) => { const v = Math.abs(num(o.value)); return lower ? (v > 0 ? 1 / v : 0) : v; }), smax = Math.max(...sp, 1e-9), dist = sp.map((s) => s / smax);
  const N = c0.N, f0 = 4, f1 = Math.max(f0 + 16, Math.round((P.land ?? 0.68) * N)), Z0 = 1.45, acc = 0.16;
  const prog = (f, d) => { const t = c0.clamp((f - f0) / (f1 - f0)), g = t < acc ? t * t / (2 * acc) : t - acc / 2; return d * g / (1 - acc / 2); };
  const win = dist[0] >= dist[1] ? 0 : 1;
  return {
    cues: [{ f: f0, name: 'whoosh' }, ...Array.from({ length: Math.min(6, Math.floor((f1 - f0) / 6)) }, (_, i) => ({ f: f0 + 4 + i * 6, name: 'thud' })), { f: f1, name: 'hit', kick: 0.7 }],
    texts: names(P.title, l.label, r.label, labOf(c0, l, P), labOf(c0, r, P), P.result),
    draw(c) {
      const yb = drawHeader(c, P, c.k(1, 10), true), vy = yb + 84, near = c.A.bottom - (P.result ? 132 : 56), cx = c.A.cx;
      const pj = (lx, z) => { const s = 1 / (1 + Math.max(-0.35, z)); return [cx + lx * s, vy + (near - vy) * s / 1, s]; };
      const zAt = (d) => Z0 * (1 - d), g = c.g, k0 = c.k(1, 10), Sbase = Math.min(185, Math.max(105, (near - vy) * 0.31));
      // mặt đường chạy phối cảnh (terracotta / nhấn mờ) để khung không bị trống đen
      {
        const tl = pj(-420, Z0 + 0.18), tr = pj(420, Z0 + 0.18), bl = pj(-420, -0.1), br = pj(420, -0.1);
        g.save(); g.globalAlpha *= 0.18 * k0; g.fillStyle = c.col('hot');
        g.beginPath(); g.moveTo(tl[0], tl[1]); g.lineTo(tr[0], tr[1]); g.lineTo(br[0], br[1]); g.lineTo(bl[0], bl[1]); g.closePath(); g.fill();
        g.restore();
      }
      for (const lx of [-420, 0, 420]) { const a = pj(lx, Z0 + 0.18), b = pj(lx, -0.1); c.draw([{ k: 'line', pts: [[a[0], a[1]], [b[0], b[1]]], role: lx ? 'ink' : 'dim', w: lx ? 0.55 : 0.35 }], { s: 1, plain: true, k: k0, alpha: lx ? 0.7 : 0.45 }); }
      [0.25, 0.5, 0.75].forEach((d) => { const a = pj(-420, zAt(d)), b = pj(420, zAt(d)); g.save(); g.globalAlpha *= 0.35; c.draw([{ k: 'line', pts: [[a[0], a[1]], [b[0], b[1]]], role: 'dim', w: 0.3, dash: [1, 2] }], { s: 1, plain: true, k: k0 }); g.restore(); });
      { const a = pj(-420, Z0), b = pj(420, Z0); c.draw([{ k: 'line', pts: [[a[0], a[1]], [b[0], b[1]]], role: 'ink', w: 0.5 }], { s: 1, plain: true, k: k0 }); }
      const fa = pj(-420, 0), fb = pj(420, 0), flash = c.f >= f1 ? Math.max(0, 1 - (c.f - f1) / 10) : 0;          // vạch đích (ô cờ)
      for (let i = 0; i < 16; i++) for (let j = 0; j < 2; j++) if ((i + j) % 2 === 0) { g.save(); g.fillStyle = c.col(flash > 0 ? 'hot' : 'ink'); g.globalAlpha *= 0.8 * k0; g.fillRect(c.lerp(fa[0], fb[0], i / 16), fa[1] - 8 + j * 9, (fb[0] - fa[0]) / 16, 9); g.restore(); }
      const items = [[l, -210, 0], [r, 210, 1]].map(([o, lx, i]) => ({ o, lx, i, d: prog(c.f, dist[i]) })).sort((a, b) => a.d - b.d);   // xa vẽ trước
      for (const it of items) {
        const z = zAt(it.d), [x, y, s] = pj(it.lx, z), run = c.f < f1 && it.d < dist[it.i] - 1e-4, ph = it.d * 46;
        const hop = run ? Math.abs(Math.sin(ph)) * 18 * s : Math.sin(c.f * 0.1 + it.i) * 3, S = Sbase * s;
        c.draw([{ k: 'circle', x: 0, y: 0, r: 1, rx: 1, ry: 0.16, role: 'dim' }], { x, y: y + 6, s: S * 0.8, plain: true, alpha: 0.5 });
        if (run) for (let q = 1; q <= 4; q++) {                                  // bụi sau chân: phun theo nhịp bước
          const fq = c.f - q * 3, dq = prog(fq, dist[it.i]), [px, py, ps] = pj(it.lx + (c.hash(q, it.i, Math.floor(fq / 3)) - 0.5) * 60, zAt(dq) + 0.05);
          c.draw([{ k: 'circle', x: 0, y: 0, r: 1, role: 'dim' }], { x: px, y: py - 6, s: (8 + q * 6) * ps, plain: true, alpha: 0.4 * (1 - q / 5) });
        }
        g.save(); if (z > 0.3) g.filter = `brightness(${(1 - Math.min(0.45, z * 0.2)).toFixed(3)})`;
        c.icon(it.o.icon || 'runner', { x, y: y - S - hop, s: S, role: it.o.role || (it.i === win ? 'hot' : 'cold'), rot: run ? 0.08 : 0, seed: 3 + it.i });
        g.restore();
        const lSize = Math.max(32, 48 * Math.sqrt(s)), vSize = Math.max(36, 56 * Math.sqrt(s)), hasVal = !!labOf(c, it.o, P);
        const minLabelY = yb + 44 + (hasVal ? vSize + 30 : 0);
        const ty = Math.max(minLabelY, y - 2 * S - 28 * s - hop);
        if (it.o.label) c.K.label(c, it.o.label, x, ty, c.k(6 + it.i * 4, 8), { align: 'center', maxW: 380, size: lSize });
        if (hasVal) c.text(labOf(c, it.o, P), x, Math.max(yb + vSize + 12, ty - (it.o.label ? lSize + 24 : 0)), { size: vSize, k: c.k(f1 - 2, 8), role: it.i === win ? 'accent' : 'ink', maxW: 400 });
      }
      if (P.result) c.K.tag(c, P.result, cx, tagY(c, c.A.bottom - 36), c.k(f1 + 5, 9));
    },
  };
}

export function compareUnits(c0, P) {                        // hai nhóm isotype cùng tỉ giá, rơi CÙNG nhịp → nhóm lớn rơi lâu hơn, chênh lệch hiện bằng thời gian
  const l = P.left || {}, r = P.right || {}, vals = [num(l.value), num(r.value)], per = perUnit(vals, num(P.max_units, 100), num(P.per));
  const ns = vals.map((v) => Math.abs(v) / per), cmax = Math.max(1, ...ns.map((n) => Math.ceil(n - 1e-9))), N = c0.N;
  const f0 = 8, f1 = Math.max(f0 + 14, Math.round((P.land ?? 0.66) * N)), fOf = (i) => f0 + (f1 - f0) * (cmax > 1 ? i / (cmax - 1) : 0);
  const ends = ns.map((n) => Math.round(fOf(Math.max(0, Math.ceil(n - 1e-9) - 1)))), legend = legendOf(c0, per, P, P.per_unit || l.unit);
  return {
    cues: [{ f: f0, name: 'whoosh_soft' }, ...ends.map((f) => ({ f, name: 'tick' })), { f: f1 + 3, name: 'hit', kick: 0.5 }],
    texts: names(P.title, l.label, r.label, labOf(c0, l, P), labOf(c0, r, P), P.result, `= ${legend}`),
    draw(c) {
      const yb = drawHeader(c, P, c.k(1, 10)), resY = P.result ? yb + 70 : yb;
      const top = resY + (P.result ? 112 : 82), base = c.A.bottom - 172, half = (c.A.x1 - c.A.x0 - 60) / 2;
      const boxes = [{ x: c.A.x0, y: top, w: half, h: Math.max(160, base - top) }, { x: c.A.x0 + half + 60, y: top, w: half, h: Math.max(160, base - top) }];
      const s = Math.min(...ns.map((n, i) => unitGrid(n, boxes[i], { maxS: 105 }).s));
      [l, r].forEach((o, i) => {
        const grid = unitGrid(ns[i], boxes[i], { maxS: s, anchor: 'bottom', up: true }), shown = drawUnits(c, grid, ns[i], { icon: o.icon, role: o.role || (i ? 'cold' : 'hot'), fOf, seed: 11 + i * 5 });
        const cx = boxes[i].x + half / 2, done = c.f >= ends[i], v = Math.min(Math.abs(vals[i]), shown * per);
        c.text(done ? labOf(c, o, P) : `${c.fmtNum(v, decOf(o, P))}${o.unit ? ' ' + o.unit : ''}`, cx, Math.max(resY + (P.result ? 64 : 26), grid.y0 - 28), { size: 52, quiet: !done, enter: 'none', role: done ? 'accent' : 'ink', maxW: half });
        if (o.label) c.K.label(c, o.label, cx, base + 60, c.k(f0 + 2 + i * 4, 8), { align: 'center', maxW: half - 10, size: 42 });
      });
      c.draw([{ k: 'line', pts: [[c.A.x0, base + 12], [c.A.x1, base + 12]], role: 'dim', w: 0.4 }], { s: 1, plain: true });
      drawLegend(c, l.icon, l.role || 'hot', legend, c.A.cx, Math.min(c.A.bottom - 32, base + 130), c.k(f0 + 8, 8));
      if (P.result) c.K.tag(c, P.result, c.A.cx, resY, c.k(f1 + 3, 9));
    },
  };
}

export function compareStack(c0, P) {                        // chồng vật: mỗi vật = per đơn vị, rơi từng cái (cùng nhịp hai bên), tháp cao = giá trị lớn
  const l = P.left || {}, r = P.right || {}, vals = [num(l.value), num(r.value)], per = perUnit(vals, num(P.max_units, 12), num(P.per));
  const ns = vals.map((v) => Math.abs(v) / per), cnt = ns.map((n) => Math.ceil(n - 1e-9)), cmax = Math.max(1, ...cnt), N = c0.N;
  const f0 = 6, f1 = Math.max(f0 + 14, Math.round((P.land ?? 0.66) * N)), fOf = (j) => f0 + (f1 - f0) * (cmax > 1 ? j / (cmax - 1) : 0), DR = 7;
  const legend = per !== 1 ? legendOf(c0, per, P, P.per_unit || l.unit) : '';
  return {
    cues: [...Array.from({ length: Math.min(10, cmax) }, (_, j) => ({ f: Math.round(fOf(Math.floor(j * cmax / Math.min(10, cmax))) + DR), name: 'thunk' })), { f: f1 + DR + 2, name: 'hit', kick: 0.5 }],
    texts: names(P.title, l.label, r.label, labOf(c0, l, P), labOf(c0, r, P), P.result, legend && `= ${legend}`),
    draw(c) {
      const yb = drawHeader(c, P, c.k(1, 10)), resY = P.result ? yb + 70 : yb;
      const base = c.A.bottom - (legend ? 172 : 104), topY = resY + (P.result ? 116 : 82), sz = Math.min(148, Math.max(32, (base - topY) / cmax));
      c.K.ground(c, c.A.cx, base + 4, 860);
      [[l, c.A.cx - 210, 0], [r, c.A.cx + 210, 1]].forEach(([o, x, i]) => {
        let topNow = base;
        const sway = Math.sin(c.f * 0.08 + i * 2) * 0.0035 * cnt[i];
        for (let j = 0; j < cnt[i]; j++) {
          const t = c.f - fOf(j); if (t < 0) break;
          const yT = base - (j + 0.5) * sz, kd = c.clamp(t / DR), y = kd < 1 ? c.lerp(Math.min(yT - 3 * sz, topY), yT, c.EASE.in(kd)) : yT;
          const sq = kd >= 1 ? Math.max(0, 1 - (t - DR) / 5) * 0.16 : 0, frac = j === cnt[i] - 1 ? ns[i] - j : 1, xs = x + Math.sin(sway) * (base - yT);
          c.g.save();
          if (frac < 0.999) { c.g.beginPath(); c.g.rect(xs - sz, yT + sz / 2 - sz * frac, sz * 2, sz * frac + 2); c.g.clip(); }
          c.icon(o.icon || 'cube', { x: xs, y: y + sz * sq * 0.4, s: sz * 0.48, sx: 1 + sq, sy: 1 - sq, role: o.role || (i ? 'cold' : 'hot'), rot: sway, seed: 20 + j, alpha: c.clamp(kd * 3) });
          c.g.restore();
          topNow = base - (j + frac) * sz;
        }
        const done = c.f >= fOf(cnt[i] - 1) + DR;
        if (labOf(c, o, P)) c.text(labOf(c, o, P), x, Math.max(resY + (P.result ? 64 : 26), topNow - 28), { size: 52, k: done ? 1 : 0, enter: 'none', role: 'accent', maxW: 380 });
        if (o.label) c.K.label(c, o.label, x, base + 64, c.k(f0 + i * 4, 8), { align: 'center', maxW: 380, size: 42 });
      });
      drawLegend(c, l.icon || 'cube', l.role || 'hot', legend, c.A.cx, Math.min(c.A.bottom - 32, base + 132), c.k(f0 + 8, 8));
      if (P.result) c.K.tag(c, P.result, c.A.cx, resY, c.k(f1 + DR + 2, 9));
    },
  };
}

export function compareOverlay(c0, P) {                      // chồng hình đúng tỉ lệ: vật nhỏ trượt vào lồng trong vật lớn, hiện "×tỉ số"
  const l = P.left || {}, r = P.right || {}, lv = Math.abs(num(l.value)), rv = Math.abs(num(r.value)), bigL = lv >= rv;
  const B = bigL ? l : r, S = bigL ? r : l, vb = Math.max(lv, rv, 1e-9), vs = Math.min(lv, rv), area = P.by === 'area';
  const ratio = vb / Math.max(vs, 1e-9), rs = area ? Math.sqrt(vs / vb) : vs / vb, rtxt = `${c0.fmtNum(ratio, ratio < 10 ? 1 : 0)}×`;
  const N = c0.N, fs = Math.round(N * 0.28), fr = Math.round(N * 0.5);
  return {
    cues: [{ f: 3, name: 'pop' }, { f: fs, name: 'whoosh' }, { f: fs + 12, name: 'thunk' }, { f: fr, name: 'hit', kick: 0.6 }],
    texts: names(P.title, l.label, r.label, labOf(c0, l, P), labOf(c0, r, P), rtxt, P.result),
    draw(c) {
      const yb = drawHeader(c, P, c.k(1, 10)), base = c.A.bottom - (P.result ? 228 : 138), R = Math.max(80, Math.min(310, (base - yb - 130) / 2)), cx = c.A.cx;
      const Rs = Math.max(8, R * rs), kb = c.k(3, 12), ksl = c.EASE.back(c.clamp((c.f - fs) / 12), 1.2);
      c.K.ground(c, cx, base, R * 2.6);
      c.enter(kb, [cx - R, base - 2 * R, 2 * R, 2 * R], () => c.icon(B.icon || 'dot', { x: cx, y: base - R, s: R, role: B.role || 'cold', alpha: 0.9, p: B.p ?? 0.6 }), 'grow');
      const sx = c.lerp(c.A.x1 + Rs + 40, cx, ksl), sy = base - Rs + bob(c, 4, 4) * (ksl < 1 ? 1 : 0.3);
      if (c.f >= fs - 2) c.icon(S.icon || 'dot', { x: sx, y: sy, s: Rs, role: S.role || 'hot', p: S.p ?? 0.6, seed: 9 });
      const lead = (o, x, y, side, k) => { if (k <= 0) return; const tx = side < 0 ? c.A.x0 + 10 : c.A.xr(y) - 10;
        const cyL = c.clamp(y, yb + 76, base - 64);
        c.K.arrow(c, tx + side * -20, cyL, x, y, k, 'dim');
        if (o.label) c.K.label(c, o.label, tx, cyL - 44, k, { align: side < 0 ? 'left' : 'right', maxW: 360, size: 40 });
        if (labOf(c, o, P)) c.text(labOf(c, o, P), tx, cyL + 54, { size: 48, k, align: side < 0 ? 'left' : 'right', role: 'accent', maxW: 360 }); };
      lead(B, cx - R * 0.7, base - 2 * R + 30, -1, c.k(10, 8));
      lead(S, cx + Rs * 0.7, base - 2 * Rs, 1, c.k(fs + 12, 8));
      let rY1 = base + 108;
      if (c.f >= fr - 8) { const kr = c.k(fr, 8); c.enter(kr, [cx - 200, base + 12, 400, 140], () => { const rb = c.text(rtxt, cx, base + 106, { size: 112, role: 'hot', enter: 'none', maxW: 700, weight: 900 }); rY1 = rb.y1; }, 'pop'); }
      if (P.result) c.K.tag(c, P.result, cx, tagY(c, Math.max(base + 190, rY1 + 78)), c.k(fr + 8, 9));
    },
  };
}

export function counter(c0, P) {
  const a10 = alt10('counter', c0, P); if (a10) return a10;
  if (P.layout === 'giant') return counterGiant(c0, P);
  if (P.layout === 'bar') return counterBar(c0, P);
  const N = c0.N, f0 = 6, f1 = Math.max(f0 + 10, Math.round((P.land ?? 0.6) * N)), from = Number(P.from ?? 0), to = Number(P.to ?? P.value ?? 0), dec = P.decimals ?? 0;
  const final = `${P.prefix || ''}${c0.fmtNum(to, dec)}${P.suffix || ''}`;
  const ticks = Array.from({ length: Math.min(8, Math.floor((f1 - f0) / 4)) }, (_, i) => ({ f: f0 + i * 4, name: 'tick' }));
  return {
    cues: [...ticks, { f: f1, name: 'ding', kick: 0.6 }], texts: names(P.title, final, P.unit, P.label),
    draw(c) {
      const yb = drawHeader(c, P, c.k(1, 10)), k = c.clamp((c.f - f0) / (f1 - f0)), e = c.EASE.out(k), landed = c.f >= f1;
      const v = landed ? to : c.lerp(from, to, e), txt = landed ? final : `${P.prefix || ''}${c.fmtNum(v, dec)}${P.suffix || ''}`;
      const botNeed = P.label ? 112 : 30, availH = Math.max(280, c.A.bottom - botNeed - yb - 24);
      const R = Math.min(305, availH * 0.48), cy = yb + 24 + availH * 0.5;
      c.draw([{ k: 'arc', x: 0, y: 0, r: 1, a0: -Math.PI * 1.25, a1: Math.PI * 0.25, role: 'dim', w: 0.6 }], { x: c.A.cx, y: cy, s: R, plain: true, alpha: 0.6 });
      c.draw([{ k: 'arc', x: 0, y: 0, r: 1, a0: -Math.PI * 1.25, a1: -Math.PI * 1.25 + Math.PI * 1.5 * Math.max(0.01, e), role: P.role || 'hot', w: 1.5 }], { x: c.A.cx, y: cy, s: R, seed: 3 });
      if (P.icon) c.icon(P.icon, { x: c.A.cx, y: cy - R * 0.56 + bob(c, 2, 5), s: Math.min(62, R * 0.21), role: P.icon_role, p: e });
      const pulse = landed ? 1 + Math.max(0, 1 - (c.f - f1) / 6) * 0.08 : 1;
      const numSize = Math.min(final.length > 6 ? 150 : 190, R * 0.62);
      c.g.save(); c.g.translate(c.A.cx, cy); c.g.scale(pulse, pulse); c.g.translate(-c.A.cx, -cy);
      const nb = c.text(txt, c.A.cx, cy + R * 0.18, { size: numSize, quiet: !landed, enter: 'none', align: 'center', maxW: R * 1.85, track: 0 });
      c.g.restore();
      let lastY = nb.y1;
      if (P.unit) { const ub = c.text(P.unit, c.A.cx, nb.y1 + Math.min(72, R * 0.24), { size: Math.min(64, R * 0.22), role: 'accent', k: c.k(4, 8), align: 'center', maxW: R * 1.8 }); lastY = ub.y1; }
      if (P.label) c.K.tag(c, P.label, c.A.cx, tagY(c, Math.max(cy + R * 0.85 + 62, lastY + 78)), c.k(f1 + 4, 9));
    },
  };
}

function compareStackTB(c0, P) {                      // PHẦN W3: chia trên/dưới cho 9:16 (split_versus)
  const l = P.left || P.top || {}, r = P.right || P.bottom || {};
  const lab = (o) => (o.value !== undefined ? `${c0.fmtNum(o.value, decOf(o, P))}${o.unit ? ' ' + o.unit : ''}` : '');
  const win = (Number(l.value) || 0) >= (Number(r.value) || 0) ? 'top' : 'bot';
  return {
    cues: [{ f: 3, name: 'whoosh' }, { f: 10, name: 'pop' }, { f: 18, name: 'pop' }, { f: 28, name: 'hit', kick: 0.5 }],
    texts: names(P.title, l.label, r.label, lab(l), lab(r), P.result, P.vs),
    draw(c) {
      const yb = drawHeader(c, P, c.k(1, 10));
      const y0 = Math.max(yb + 18, c.A.top + 26), y1 = c.A.bottom - (P.result ? 94 : 24);
      const midY = (y0 + y1) / 2, panelH = (y1 - y0 - 26) / 2, pw = c.A.x1 - c.A.x0 - 24, px = c.A.x0 + 12;
      const kd = c.EASE.out(c.k(3, 10));
      [[l, y0, 'top', 8], [r, midY + 13, 'bot', 16]].forEach(([o, py, side, f0]) => {
        const k = c.k(f0, 10), isWin = side === win;
        drawFinishedCard(c, px, py, pw, panelH, { alpha: k, borderRole: isWin ? 'accent' : 'dim', glass: P.glass });
        const ix = px + 130, iy = py + panelH * 0.5 + bob(c, f0, 5), is = Math.min(82, panelH * 0.34);
        c.enter(k, [ix - is, iy - is, is * 2, is * 2], () => c.icon(o.icon || 'dot', { x: ix, y: iy, s: is, role: o.role || (isWin ? 'hot' : 'cold'), p: o.p ?? 0.6 }), 'pop');
        const tx = px + 245, maxW = pw - 275;
        if (o.label) c.text(o.label, tx, py + panelH * 0.36, { size: 42, align: 'left', role: 'ink', k: c.k(f0 + 4, 8), maxW, weight: 800 });
        if (lab(o)) c.text(lab(o), tx, py + panelH * 0.68, { size: 54, align: 'left', role: isWin ? 'accent' : 'cold', k: c.k(f0 + 6, 8), maxW, font: 'mono', weight: 800 });
      });
      c.g.save(); c.g.strokeStyle = c.col('accent'); c.g.lineWidth = 3;
      c.g.beginPath(); c.g.moveTo(px + pw * (0.5 - 0.5 * kd), midY); c.g.lineTo(px + pw * (0.5 + 0.5 * kd), midY); c.g.stroke(); c.g.restore();
      if (P.vs) {
        const kv = c.k(20, 6);
        c.draw([{ k: 'circle', x: 0, y: 0, r: 1, role: 'bg' }, { k: 'circle', x: 0, y: 0, r: 1, role: 'accent', fill: false }], { x: c.A.cx, y: midY, s: 44 * kv });
        c.text(P.vs, c.A.cx, midY + 14, { size: 34, font: 'mono', role: 'accent', k: kv, enter: 'none', quiet: true, weight: 900 });
      }
      if (P.result) c.K.tag(c, P.result, c.A.cx, tagY(c, y1 + 56), c.k(28, 9));
    },
  };
}

export function compare(c0, P) {
  const a10 = alt10('compare', c0, P); if (a10) return a10;
  if (P.layout === 'split') return compareSplit(c0, P);
  if (P.layout === 'balance') return compareBalance(c0, P);
  if (P.layout === 'stack_tb' || P.vertical) return compareStackTB(c0, P);
  const l = P.left || {}, r = P.right || {}, vmax = Math.max(Number(l.value) || 0, Number(r.value) || 0, 1e-9);
  const lab = (o) => (o.value !== undefined ? `${c0.fmtNum(o.value, decOf(o, P))}${o.unit ? ' ' + o.unit : ''}` : '');
  return {
    cues: [{ f: 8, name: 'pop' }, { f: 16, name: 'pop' }, { f: 30, name: 'hit', kick: 0.5 }], texts: names(P.title, l.label, r.label, lab(l), lab(r)),
    draw(c) {
      const yb = drawHeader(c, P, c.k(1, 10)), botNeed = 76 + (P.result ? 104 : 18) + 36;
      const base = c.A.bottom - botNeed, topNeed = (l.icon || r.icon) ? 215 : 88;
      const maxH = Math.max(130, Math.min(280, base - yb - topNeed)), cols = [[l, c.A.cx - 215, 8], [r, c.A.cx + 195, 16]];
      c.g.fillStyle = c.col('dim'); c.g.fillRect(c.A.x0 + 20, base, c.A.xr(base) - c.A.x0 - 40, 3);
      for (const [o, x, f0] of cols) {
        const k = c.k(f0, 14), e = c.EASE.out(k), h = Math.max(8, maxH * (Number(o.value) || 0) / vmax) * e, win = (Number(o.value) || 0) >= vmax, w = 148;
        c.K.bar(c, x - w / 2, base, w, h, o.role || (win ? 'hot' : 'ink'));
        if (o.icon) c.enter(c.k(f0 + 2, 9), [x - 62, base - h - 160, 124, 124], () => c.icon(o.icon, { x, y: base - h - 92 + bob(c, f0, 5), s: 58, role: o.icon_role, p: o.p ?? 0.6 }));
        if (lab(o)) c.text(k >= 1 ? lab(o) : `${c.fmtNum((Number(o.value) || 0) * e, decOf(o, P))}${o.unit ? ' ' + o.unit : ''}`, x, Math.max(yb + 62, base - h - (o.icon ? 180 : 32)), { size: 52, quiet: k < 1, enter: 'none', align: 'center', role: win ? 'accent' : 'ink', maxW: 390 });
        if (o.label) c.K.label(c, o.label, x, base + 60, c.k(f0 + 4, 8), { align: 'center', maxW: 380, size: 42 });
      }
      if (P.vs) c.text(P.vs, c.A.cx - 10, base - maxH * 0.5, { size: 50, role: 'dim', k: c.k(22, 6), enter: 'pop', align: 'center', font: 'mono' });
      if (P.result) c.K.tag(c, P.result, c.A.cx, tagY(c, base + 150), c.k(30, 9));
    },
  };
}

export function graph(c0, P) {
  const pts = (P.points || [[0, 0], [1, 1]]).map((q) => [Number(q[0]), Number(q[1])]);
  const xs = pts.map((q) => q[0]), ys = pts.map((q) => q[1]), x0 = Math.min(...xs), x1 = Math.max(...xs), y0 = Math.min(...ys, P.y_min ?? Infinity), y1 = Math.max(...ys, P.y_max ?? -Infinity);
  const N = c0.N, fa = 8, fb = Math.round((P.end ?? 0.8) * N), last = pts[pts.length - 1], dec = P.decimals ?? 0;
  const fin = `${c0.fmtNum(last[1], dec)}${P.y_unit || ''}`;
  const marks = (P.marks || []).map((m) => ({ ...m, f: Math.round(fa + (fb - fa) * (m.x - x0) / Math.max(1e-9, x1 - x0)) }));
  return {
    cues: [{ f: fa, name: 'whoosh_soft' }, ...marks.map((m) => ({ f: m.f, name: 'pop' })), { f: fb, name: 'ding', kick: 0.4 }],
    texts: names(P.title, P.x_label, P.y_label, fin, ...marks.map((m) => m.label)),
    draw(c) {
      const yb = drawHeader(c, P, c.k(1, 10)), L = c.A.x0 + 70, R = c.A.xr(1000) - 40;
      const T = yb + (P.y_label ? 84 : 44), botNeed = (marks.length ? 112 : 0) + (P.x_label ? 52 : 16) + 28;
      const B = Math.max(T + 180, Math.min(T + 480, c.A.bottom - botNeed));
      const X = (v) => c.lerp(L, R, (v - x0) / Math.max(1e-9, x1 - x0)), Y = (v) => c.lerp(B, T, (v - y0) / Math.max(1e-9, y1 - y0));
      c.draw([{ k: 'line', pts: [[L, T - 24], [L, B], [R + 20, B]], role: 'ink', w: 0.7 }], { s: 1, k: c.k(2, 10), seed: 1 });
      for (let i = 1; i <= 4; i++) c.draw([{ k: 'line', pts: [[L, c.lerp(B, T, i / 4)], [R, c.lerp(B, T, i / 4)]], role: 'dim', w: 0.25, dash: [1, 2] }], { s: 1, alpha: 0.5 * c.k(4, 8), plain: true });
      const k = c.clamp((c.f - fa) / (fb - fa)), dense = [];
      for (let i = 0; i < pts.length - 1; i++) for (let j = 0; j < 12; j++) { const t = j / 12, s = t * t * (3 - 2 * t); dense.push([X(c.lerp(pts[i][0], pts[i + 1][0], t)), Y(c.lerp(pts[i][1], pts[i + 1][1], P.smooth === false ? t : s))]); }
      dense.push([X(last[0]), Y(last[1])]);
      if (k > 0) {
        c.draw([{ k: 'line', pts: dense, role: P.role || 'hot', w: 1.4 }], { s: 1, k: Math.max(0.002, k), seed: 2 });
        const idx = Math.min(dense.length - 1, Math.floor(k * (dense.length - 1))), d = dense[idx], val = c.lerp(y1, y0, (d[1] - T) / (B - T));
        c.draw([{ k: 'circle', x: 0, y: 0, r: 1, role: P.role || 'hot' }], { x: d[0], y: d[1], s: 15 + Math.sin(c.f * 0.5) * 3, plain: true });
        const tx = Math.min(R - 110, Math.max(L + 130, d[0])), ty = Math.max(T + 14, d[1] - 42);
        c.text(k >= 1 ? fin : `${c.fmtNum(val, dec)}${P.y_unit || ''}`, tx, ty, { size: 56, quiet: k < 1, enter: 'none', align: 'center', role: 'accent' });
      }
      if (P.y_label) c.text(P.y_label, L - 20, T - 46, { size: 32, font: 'mono', role: 'dim', k: c.k(4, 8), align: 'left', weight: 600 });
      if (P.x_label) c.text(P.x_label, R + 10, B + 46, { size: 32, font: 'mono', role: 'dim', k: c.k(4, 8), align: 'right', weight: 600 });
      for (const m of marks) {
        const mk = c.k(m.f, 8, false); if (mk <= 0) continue;
        c.draw([{ k: 'line', pts: [[X(m.x), B], [X(m.x), c.lerp(B, T + 40, c.EASE.out(mk))]], role: 'dim', w: 0.4, dash: [2, 2] }], { s: 1, plain: true });
        c.K.label(c, m.label, Math.min(R - 120, Math.max(L + 120, X(m.x))), Math.min(c.A.bottom - 26, B + (P.x_label ? 104 : 62)), mk, { align: 'center', maxW: 300, size: 36 });
      }
    },
  };
}

export function scale(c0, P) {                               // thang kích thước: camera đi qua các bậc theo thang log, vật vẽ đúng tỉ lệ trong khung
  const items = (P.items || []).filter((it) => Number(it.size) > 0), M = items.length, logs = items.map((it) => Math.log(Number(it.size)));
  const pos = (u) => { const x = c0.clamp(u) * Math.max(1, M - 1), i = Math.min(M - 2, Math.floor(x)), t = x - i; return M < 2 ? [0, 0] : [i, c0.MO.M.smooth(c0.clamp((t - 0.3) / 0.7))]; };
  const tx = (it) => `${c0.fmtNum(it.size, decOf(it, P, 'size'))}${it.unit ? ' ' + it.unit : ''}`;
  return {
    cues: items.slice(1).map((_, i) => ({ f: Math.round((i + 0.3) / Math.max(1, M - 1) * c0.N * 0.92), name: 'whoosh' })), texts: names(P.title, ...items.map((it) => it.label), ...items.map(tx)),
    draw(c) {
      const yb = drawHeader(c, P, c.k(1, 10)), botNeed = 166, availH = Math.max(240, c.A.bottom - botNeed - yb - 20);
      const cx = c.A.cx, cy = yb + 20 + availH * 0.48, u = c.clamp(c.f / (c.N * 0.92)), [i, t] = pos(u);
      const ls = M < 2 ? logs[0] || 0 : c.lerp(logs[i], logs[i + 1], t), base = 128, curI = t > 0.55 ? i + 1 : i;
      c.zoomU = M < 2 ? 0 : (ls - logs[0]) / Math.max(1e-9, logs[M - 1] - logs[0]);
      items.forEach((it, j) => {
        const r = base * Math.exp(logs[j] - ls); if (r < 2.5 || r > 2600) return;
        const al = r > 420 ? c.clamp(1 - (r - 420) / 900) : 1, ox = j === 0 ? 0 : (j % 2 ? 1 : -1) * 0, y = cy + bob(c, j, 4);
        if (it.role === 'hot' && r < 500) c.K.halo(c, cx + ox, y, r);
        c.icon(it.icon || 'dot', { x: cx + ox, y, s: r, role: it.role || (j === curI ? 'accent' : 'ink'), alpha: al, plain: r > 500 });
      });
      if (M > 1 && i + 1 < M && t < 0.3) { const k = c.clamp((u * (M - 1) - i) / 0.3), rn = Math.max(26, base * Math.exp(logs[i + 1] - ls) * 1.4); c.K.ring(c, cx, cy, Math.min(rn, 500), k); }
      const it = items[curI]; if (!it) return;
      const settle = t <= 0.02 || t >= 0.98 || M < 2, kk = settle ? 1 : c.clamp(Math.abs(t - 0.55) * 5);
      const lb = c.text(it.label, cx, Math.min(c.A.bottom - 104, cy + availH * 0.52 + 42), { size: 60, k: kk, quiet: !settle, maxW: 800, align: 'center' });
      c.text(tx(it), cx, Math.min(c.A.bottom - 30, lb.y1 + 64), { size: 52, role: 'accent', k: kk, quiet: !settle, align: 'center', font: 'mono', weight: 700 });
    },
  };
}

// ================= VÒNG 10 — beat mới =================
export function units(c0, P) {                               // biểu đồ đơn vị (isotype) 1–3 nhóm: mỗi biểu tượng = per đơn vị THẬT, rơi cùng nhịp
  const gs = (P.groups || []).slice(0, 3), vals = gs.map((g) => num(g.value)), per = perUnit(vals, num(P.max_units, 120), num(P.per));
  const ns = vals.map((v) => Math.abs(v) / per), cmax = Math.max(1, ...ns.map((n) => Math.ceil(n - 1e-9))), N = c0.N;
  const f0 = 6, f1 = Math.max(f0 + 14, Math.round((P.land ?? 0.68) * N)), fOf = (i) => f0 + (f1 - f0) * (cmax > 1 ? i / (cmax - 1) : 0);
  const ends = ns.map((n) => Math.round(fOf(Math.max(0, Math.ceil(n - 1e-9) - 1)))), legend = legendOf(c0, per, P, P.per_unit || P.unit);
  const vt = (g) => `${c0.fmtNum(num(g.value), g.decimals ?? P.decimals ?? decN(num(g.value)))}${(g.unit || P.unit) ? ' ' + (g.unit || P.unit) : ''}`;
  return {
    cues: [{ f: f0, name: 'whoosh_soft' }, ...ends.map((f) => ({ f, name: 'tick' })), { f: f1 + 2, name: 'ding', kick: 0.4 }],
    texts: names(P.title, ...gs.map((g) => g.label), ...gs.map(vt), `= ${legend}`, P.result),
    draw(c) {
      const yb = drawHeader(c, P, c.k(1, 10), true), top = Math.max(yb + (P.result ? 108 : 54), c.A.stageTop + 30), bot = c.A.bottom - 134, n = gs.length || 1, W0 = c.A.x1 - c.A.x0;
      const rows = n === 3, boxes = gs.map((_, i) => (rows
        ? { x: c.A.x0, y: top + i * (bot - top) / 3 + 56, w: W0, h: Math.max(64, (bot - top) / 3 - 76) }
        : { x: c.A.x0 + i * (W0 + 50) / n, y: top + 68, w: (W0 - 50 * (n - 1)) / n, h: Math.max(120, bot - top - 120) }));
      const s = Math.min(...ns.map((v, i) => unitGrid(v, boxes[i], { maxS: 108 }).s));
      gs.forEach((g, i) => {
        const bx = boxes[i], grid = unitGrid(ns[i], bx, { maxS: s, anchor: rows ? 'center' : 'bottom', up: !rows });
        const shown = drawUnits(c, grid, ns[i], { icon: g.icon || P.icon, role: g.role || ['hot', 'cold', 'accent'][i], fOf, seed: 70 + i * 9 });
        const done = c.f >= ends[i], v = Math.min(Math.abs(vals[i]), shown * per), cx = bx.x + bx.w / 2;
        const ty = rows ? bx.y - 16 : Math.max(top + 38, grid.y0 - 30), tx = rows ? bx.x : cx, al = rows ? 'left' : 'center';
        if (g.label) c.K.label(c, g.label, tx, rows ? ty - 42 : bot + 14, c.k(f0 + i * 3, 8), { align: al, maxW: rows ? 580 : bx.w, size: 40 });
        c.text(done ? vt(g) : `${c.fmtNum(v, decN(per))}${(g.unit || P.unit) ? ' ' + (g.unit || P.unit) : ''}`, rows ? bx.x + bx.w : tx, ty, { size: rows ? 44 : 52, quiet: !done, enter: 'none', role: done ? 'accent' : 'ink', align: rows ? 'right' : 'center', maxW: rows ? 360 : bx.w });
      });
      drawLegend(c, gs[0] && (gs[0].icon || P.icon), gs[0] && (gs[0].role || 'hot'), legend, c.A.cx, tagY(c, c.A.bottom - 38), c.k(f0 + 6, 8));
      if (P.result) c.K.tag(c, P.result, c.A.cx, Math.max(yb + 46, top - 34), c.k(f1 + 4, 9));
    },
  };
}

const METER_KINDS = ['ecg', 'battery', 'tank', 'thermo', 'dial'];
export function meter(c0, P) {                               // đồng hồ vật lý: chuyển động CHÍNH LÀ dữ liệu (điện tim đúng bpm, pin %, mực bể, thuỷ ngân, kim)
  const kind = METER_KINDS.includes(P.kind) ? P.kind : 'dial', N = c0.N, f0 = 6, f1 = Math.max(f0 + 12, Math.round((P.land ?? 0.62) * N));
  const to = num(P.value ?? P.bpm ?? P.to), from = P.from !== undefined ? num(P.from) : (kind === 'ecg' ? to : (P.min !== undefined ? num(P.min) : 0));
  const dec = P.decimals ?? decN(to), unit = P.unit ?? (kind === 'ecg' ? 'BPM' : kind === 'battery' ? '%' : '');
  const [lo, hi] = kind === 'battery' ? [num(P.min, 0), num(P.max, 100)] : dialRange([from, to], P);
  const vAt = (f) => c0.lerp(from, to, c0.EASE.out(c0.clamp((f - f0) / (f1 - f0))));
  const B = kind === 'ecg' ? beatTimes(c0, (f) => Math.max(20, vAt(f)), -3 * c0.FPS, N + c0.FPS) : [];
  const final = `${P.prefix || ''}${c0.fmtNum(to, dec)}${P.suffix || ''}`;
  const cues = kind === 'ecg' ? B.filter((b) => b >= 0 && b * c0.FPS < N).slice(0, 16).map((b) => ({ f: Math.round(b * c0.FPS), name: P.sfx || 'heartbeat', kick: 0.1 }))
    : [{ f: f0, name: kind === 'tank' ? 'bubbles' : 'riser' }, { f: f1, name: P.danger !== undefined && to >= num(P.danger) ? 'warn' : 'ding', kick: 0.5 }];
  return {
    cues, texts: names(P.title, final, unit, P.label),
    draw(c) {
      const yb = drawHeader(c, P, c.k(1, 10), true), cx = c.A.cx, landed = kind === 'ecg' ? from === to || c.f >= f1 : c.f >= f1, g = c.g, v = vAt(c.f);
      const fr = c.clamp((v - lo) / Math.max(1e-9, hi - lo)), hotNow = P.danger !== undefined && v >= num(P.danger);
      const readout = (x, y, size = 136, al = 'center') => {
        const nb = c.text(landed ? final : `${P.prefix || ''}${c.fmtNum(v, dec)}${P.suffix || ''}`, x, y, { size, quiet: !landed, enter: 'none', maxW: 700, weight: 900, align: al, role: hotNow ? 'hot' : 'ink' });
        if (unit) c.text(unit, x, Math.min(c.A.bottom - 26, nb.y1 + Math.max(46, size * 0.42)), { size: Math.max(38, size * 0.34), role: 'accent', k: c.k(4, 8), align: al, maxW: 600 });
        return nb;
      };
      if (kind === 'ecg') {
        const by = Math.max(yb + 44, c.A.stageTop + 16), eh = Math.min(280, Math.max(170, c.A.bottom - by - (P.label ? 300 : 210)));
        const box = { x: c.A.x0 + 10, y: by, w: c.A.x1 - c.A.x0 - 20, h: eh }, t = c.f / c.FPS;
        g.save(); g.strokeStyle = c.col('dim'); g.globalAlpha = 0.22; g.lineWidth = 1.5; g.beginPath();
        for (let x = box.x; x <= box.x + box.w; x += 40) { g.moveTo(x, box.y); g.lineTo(x, box.y + box.h); }
        for (let y = box.y; y <= box.y + box.h; y += 40) { g.moveTo(box.x, y); g.lineTo(box.x + box.w, y); }
        g.stroke(); g.restore();
        c.draw([{ k: 'rect', x: box.x - 10, y: box.y - 10, w: box.w + 20, h: box.h + 20, rad: 20, role: 'dim', fill: false }], { s: 1, plain: true, k: c.k(1, 10) });
        ecgTrace(c, box, B, num(P.sweep, 2.6), P.role || 'hot');
        const env = lubdub(sinceBeat(B, t)), hy = Math.min(c.A.bottom - (P.label ? 150 : 90), box.y + box.h + 114);
        c.icon(P.icon || 'heart', { x: cx - 220, y: hy, s: 94 * (1 + 0.22 * env), role: P.icon_role || 'hot' });
        readout(cx + 115, hy + 24, 132);
        if (P.label) c.K.tag(c, P.label, cx, tagY(c, c.A.bottom - 36), c.k(f1 + 4, 9));
        return;
      }
      if (kind === 'dial') {
        const botNeed = P.label ? 124 : 36, availH = Math.max(280, c.A.bottom - botNeed - yb - 24);
        const R = Math.min(265, availH * 0.42), cy = yb + 24 + R + 12;
        const live = landed ? (c.noise(c.f, 3) * 0.6 + Math.sin(c.f * 0.9) * 0.4) * (hi - lo) * 0.006 : 0;
        drawDial(c, { x: cx, y: cy, R, lo, hi, v: c.lerp(from, to, c.EASE.back(c.clamp((c.f - f0) / (f1 - f0)), 1.4)) + live, k: c.k(1, 10), danger: P.danger !== undefined ? num(P.danger) : undefined, dec });
        readout(cx, Math.min(c.A.bottom - (P.label ? 150 : 72), cy + Math.min(210, R * 0.78)), Math.min(118, R * 0.44));
        if (P.label) c.K.tag(c, P.label, cx, tagY(c, c.A.bottom - 36), c.k(f1 + 4, 9));
        return;
      }
      const top = Math.max(yb + 52, c.A.stageTop + 20), bot = c.A.bottom - (P.label ? 132 : 52), hgt = Math.max(200, bot - top);
      if (kind === 'battery') {
        const w = 300, x = cx - 220, low = fr < 0.2, segs = 5, charging = to > from && !landed;
        c.draw([{ k: 'rect', x: x - w / 2, y: top + 40, w, h: hgt - 40, rad: 34, role: 'ink', fill: false, sw: 1.2 }, { k: 'rect', x: x - 55, y: top, w: 110, h: 44, rad: 12, role: 'ink' }], { s: 1, plain: true, k: c.k(1, 10) });
        const ih = hgt - 80, sh = ih / segs;
        for (let i = 0; i < segs; i++) {
          const fill = c.clamp(fr * segs - i); if (fill <= 0) continue;
          const yb2 = top + 60 + ih - i * sh, hh = (sh - 14) * fill;
          g.save(); g.fillStyle = c.col(P.role || (low ? 'hot' : 'accent')); g.globalAlpha *= low ? 0.55 + 0.45 * Math.abs(Math.sin(c.f * 0.25)) : 1; g.fillRect(x - w / 2 + 22, yb2 - hh, w - 44, hh); g.restore();
        }
        if (charging) c.icon('bolt', { x, y: top + 40 + hgt / 2, s: 90 * (1 + 0.1 * Math.sin(c.f * 0.5)), role: 'ink', plain: true });
        readout(cx + 190, top + hgt / 2, 150);
      } else if (kind === 'tank') {
        const w = 460, x = cx - w / 2 - 70, lvl = top + hgt - hgt * fr;
        g.save(); g.beginPath(); g.rect(x, top, w, hgt); g.clip();
        const pts = [[x, top + hgt]];
        for (let i = 0; i <= 24; i++) pts.push([x + w * i / 24, lvl + Math.sin(c.f * 0.18 + i * 0.7) * 9 * (landed ? 0.5 : 1)]);
        pts.push([x + w, top + hgt]);
        c.draw([{ k: 'poly', pts, role: P.role || 'cold' }], { s: 1, plain: true });
        for (let i = 0; i < 12; i++) { const ph = ((c.f * (0.6 + c.hash(i, 2) * 0.8) + c.hash(i, 3) * 400) % 400) / 400, by = top + hgt - ph * (top + hgt - lvl);
          if (by > lvl + 12) c.draw([{ k: 'circle', x: 0, y: 0, r: 1, role: 'ink', fill: false }], { x: x + 40 + c.hash(i, 1) * (w - 80), y: by, s: 6 + c.hash(i, 4) * 8, plain: true, alpha: 0.5 }); }
        g.restore();
        c.draw([{ k: 'rect', x, y: top, w, h: hgt, rad: 28, role: 'ink', fill: false, sw: 1.1 }], { s: 1, plain: true, k: c.k(1, 10) });
        for (let i = 0; i <= 4; i++) { const yy = top + hgt * (1 - i / 4); c.draw([{ k: 'line', pts: [[x - 4, yy], [x + 26, yy]], role: 'dim', w: 0.5 }], { s: 1, plain: true });
          c.text(c.fmtNum(lo + (hi - lo) * i / 4, decN(nice((hi - lo) / 4))), x - 18, yy + 12, { size: 32, font: 'mono', role: 'dim', align: 'right', quiet: true, enter: 'none' }); }
        readout(x + w + 36, top + hgt * 0.45, 120, 'left');
      } else {                                         // thermo: cột thuỷ ngân + bầu, vạch chia từ min..max
        const x = cx - 180, tw = 64, bulbR = 78, tTop = top + 20, tBot = bot - bulbR, mh = (tBot - tTop) * fr;
        c.draw([{ k: 'rect', x: x - tw / 2, y: tTop - 20, w: tw, h: tBot - tTop + 40, rad: tw / 2, role: 'ink', fill: false, sw: 1.1 }, { k: 'circle', x, y: bot, r: bulbR, role: 'ink', fill: false, w: 1.1 }], { s: 1, plain: true, k: c.k(1, 10) });
        g.save(); g.fillStyle = c.col(P.role || (hotNow ? 'hot' : 'hot')); g.fillRect(x - tw / 2 + 14, tBot - mh, tw - 28, mh + 30); g.beginPath(); g.arc(x, bot, bulbR - 16, 0, c.TAU); g.fill(); g.restore();
        const step = nice((hi - lo) / 6);
        for (let tv = Math.ceil(lo / step) * step, i = 0; tv <= hi + 1e-9 && i < 10; tv += step, i++) { const yy = tBot - (tBot - tTop) * (tv - lo) / Math.max(1e-9, hi - lo);
          c.draw([{ k: 'line', pts: [[x - tw / 2 - 40, yy], [x - tw / 2 - 10, yy]], role: P.danger !== undefined && tv >= num(P.danger) ? 'hot' : 'dim', w: 0.5 }], { s: 1, plain: true });
          c.text(c.fmtNum(tv, decN(step)), x - tw / 2 - 56, yy + 12, { size: 32, font: 'mono', role: 'dim', align: 'right', quiet: true, enter: 'none' }); }
        readout(cx + 170, top + hgt * 0.45, 140);
      }
      if (P.icon && kind !== 'battery') c.icon(P.icon, { x: cx + 170, y: top + 40 + bob(c, 3, 5), s: 60, role: P.icon_role });
      if (P.label) c.K.tag(c, P.label, cx, tagY(c, c.A.bottom - 36), c.k(f1 + 4, 9));
    },
  };
}

const HERO_MOTIFS = ['rings', 'bars', 'grid', 'wave'];
function parseHeroNumber(P, c0) {
  const raw = P.number;
  if (typeof raw === 'number' && Number.isFinite(raw)) {
    const dec = P.decimals ?? decN(raw);
    return { numeric: true, val: raw, from: num(P.from, 0), dec, pre: P.prefix || '', suf: P.suffix || '', final: `${P.prefix || ''}${c0.fmtNum(raw, dec)}${P.suffix || ''}` };
  }
  const s = String(raw ?? '0').trim();
  const m = s.match(/^([^0-9.-]*)(-?\d[\d,]*(?:\.\d+)?)(.*)$/);
  if (m) {
    const cleaned = m[2].replace(/,/g, ''), val = Number(cleaned);
    if (Number.isFinite(val)) {
      const dec = P.decimals ?? ((cleaned.split('.')[1] || '').length);
      const pre = P.prefix || m[1] || '', suf = P.suffix || m[3] || '';
      return { numeric: true, val, from: num(P.from, 0), dec, pre, suf, final: `${pre}${c0.fmtNum(val, dec)}${suf}` };
    }
  }
  const final = `${P.prefix || ''}${s}${P.suffix || ''}`;
  return { numeric: false, val: 0, from: 0, dec: 0, pre: P.prefix || '', suf: P.suffix || '', final };
}

export function hero_stat(c0, P) {                            // typography kiến trúc cỡ đại tràn khung + đồ họa nền phản ứng (Cleo Abram · Vox · Ordinary Folk)
  const N = c0.N, f0 = 3, f1 = Math.max(f0 + 12, Math.round((P.land ?? 0.54) * N));
  const spec = parseHeroNumber(P, c0), motif = HERO_MOTIFS.includes(P.bg_motif) ? P.bg_motif : 'rings';
  const role = P.role || 'accent';
  const cues = [{ f: f0, name: 'riser' }, { f: f1, name: 'hit', kick: 0.7 }];
  return {
    cues, texts: names(P.kicker, P.title, spec.final, P.unit, P.label),
    draw(c) {
      const g = c.g, yb = hasHdr(P) ? drawHeader(c, P, c.k(1, 10), true) : c.A.top + 8;
      const k = c.clamp((c.f - f0) / (f1 - f0)), e = c.EASE.out(k), landed = c.f >= f1;
      const stageW = c.A.x1 - c.A.x0, cx = c.A.cx;
      const hasBar = !!(P.sub_bar && typeof P.sub_bar === 'object');
      const barAreaH = hasBar ? 92 : 0, availTop = yb + 18, availBot = c.A.bottom - 18 - barAreaH;
      const midY = availTop + (availBot - availTop) * 0.44;

      // 1. Đồ họa nền phản ứng toàn khung theo motif & tiến độ e (tất định 100%)
      g.save();
      const ac = c.col(role), dm = c.col('dim');
      if (motif === 'rings') {
        const rg = g.createRadialGradient ? g.createRadialGradient(cx, midY, 30, cx, midY, 540) : null;
        if (rg) {
          rg.addColorStop(0, c.mix(c.pal.bg, ac, 0.16 * (0.4 + 0.6 * e))); rg.addColorStop(1, 'rgba(0,0,0,0)');
          g.fillStyle = rg; g.fillRect(0, availTop - 60, c.W, c.A.bottom - availTop + 120);
        }
        for (let i = 0; i < 6; i++) {
          const r = (90 + i * 86) * (0.72 + 0.28 * e) + Math.sin(c.f * 0.06 - i * 0.7) * 8;
          g.strokeStyle = i % 2 === 0 ? ac : dm; g.lineWidth = i === 1 ? 2.5 : 1.4;
          g.globalAlpha = (0.24 - i * 0.028) * (0.35 + 0.65 * e);
          g.beginPath(); g.arc(cx, midY, r, 0, c.TAU); g.stroke();
        }
        g.save(); g.translate(cx, midY); g.rotate(c.f * 0.008);
        g.strokeStyle = ac; g.lineWidth = 3; g.globalAlpha = 0.28 * e; g.setLineDash([16, 22]);
        g.beginPath(); g.arc(0, 0, 320, 0, c.TAU * (0.25 + 0.65 * e)); g.stroke(); g.restore();
      } else if (motif === 'bars') {
        const cols = 18, bw = (c.W - 120) / cols, baseY = c.A.bottom - 8;
        for (let i = 0; i < cols; i++) {
          const dist = Math.abs(i - (cols - 1) / 2) / (cols / 2);
          const env = (1 - dist * 0.55) * (0.5 + 0.5 * c.hash(i, 41));
          const wave = 0.85 + 0.15 * Math.sin(c.f * 0.09 + i * 0.55);
          const bh = Math.max(24, (c.A.bottom - availTop) * 0.72 * env * wave * (0.2 + 0.8 * e));
          g.fillStyle = i % 3 === 1 ? ac : dm;
          g.globalAlpha = i % 3 === 1 ? 0.16 : 0.11;
          g.fillRect(60 + i * bw + 6, baseY - bh, bw - 12, bh);
        }
      } else if (motif === 'grid') {
        const step = 68, shift = (c.f * 0.6) % step;
        g.strokeStyle = dm; g.lineWidth = 1.2; g.globalAlpha = 0.16;
        g.beginPath();
        for (let x = 40; x <= c.W - 40; x += step) { g.moveTo(x, availTop); g.lineTo(x, c.A.bottom); }
        for (let y = availTop + shift; y <= c.A.bottom; y += step) { g.moveTo(40, y); g.lineTo(c.W - 40, y); }
        g.stroke();
        g.fillStyle = ac; g.globalAlpha = 0.26 * e;
        const scanX = c.lerp(c.A.x0, c.A.x1, e);
        g.fillRect(scanX - 1.5, availTop, 3, c.A.bottom - availTop);
        for (let i = 0; i < 10; i++) {
          const nx = 40 + Math.floor(c.hash(i, 71) * 14) * step, ny = availTop + Math.floor(c.hash(i, 72) * 10) * step;
          g.beginPath(); g.arc(nx, ny, 4 + 2 * Math.sin(c.f * 0.12 + i), 0, c.TAU); g.fill();
        }
      } else {                                         // wave
        for (let w = 0; w < 4; w++) {
          g.strokeStyle = w === 0 ? ac : dm; g.lineWidth = w === 0 ? 3.5 : 1.6;
          g.globalAlpha = (w === 0 ? 0.3 : 0.16) * (0.3 + 0.7 * e);
          g.beginPath();
          for (let x = 0; x <= c.W; x += 24) {
            const amp = (42 + w * 22) * (0.35 + 0.65 * e);
            const y = midY + (w - 1.5) * 44 + Math.sin(x * (0.007 + w * 0.002) + c.f * (0.06 + w * 0.015) + w) * amp;
            if (x === 0) g.moveTo(x, y); else g.lineTo(x, y);
          }
          g.stroke();
        }
      }
      g.restore();

      // 2. Dynamic Flow Layout cho số kiến trúc cỡ đại + unit + label
      const numMaxW = stageW - 16;
      const uFit = P.unit ? fitText(c, String(P.unit), cx, [52, 44, 36], { maxW: stageW - 40, maxH: 110, weight: 800 }) : null;
      const lFit = P.label ? fitText(c, String(P.label), cx, [44, 38, 32], { maxW: stageW - 40, maxH: 120, weight: 700 }) : null;
      const subReserve = (uFit ? uFit.h + 24 : 0) + (lFit ? lFit.h + 28 : 0);
      const maxNumH = Math.max(130, availBot - availTop - subReserve - 24);

      let nPick = null;
      for (const sz of [230, 214, 198, 182, 166, 150, 134, 118, 102, 86]) {
        const b = c.text(spec.final, cx, 0, { size: sz, k: 0, maxW: numMaxW, track: -0.03, weight: 900 });
        nPick = { size: b.size || sz, b, h: b.y1 - b.y0 };
        if (b.lines === 1 && nPick.h <= maxNumH) break;
      }
      const stackH = nPick.h + subReserve;
      const startY = availTop + Math.max(0, (availBot - availTop - stackH) * 0.44);
      const numY = startY - nPick.b.y0;
      const dispTxt = (landed || !spec.numeric)
        ? spec.final
        : `${spec.pre}${c.fmtNum(c.lerp(spec.from, spec.val, e), spec.dec)}${spec.suf}`;
      const sc = landed ? 1 + Math.max(0, 1 - (c.f - f1) / 8) * 0.12 : (spec.numeric ? 0.94 + 0.06 * e : c.lerp(1.45, 1, e));

      g.save();
      g.translate(cx, numY - nPick.size * 0.32); g.scale(sc, sc); g.translate(-cx, -(numY - nPick.size * 0.32));
      const nb = c.text(dispTxt, cx, numY, { size: nPick.size, quiet: !landed, enter: 'none', maxW: numMaxW, track: -0.03, weight: 900, role: P.role ? role : 'ink' });
      g.restore();

      let curY = nb.y1;
      if (P.unit && uFit) {
        const ub = c.text(String(P.unit), cx, Math.min(availBot - (lFit ? lFit.h + 28 : 0) - uFit.b.y1, curY + 24 - uFit.b.y0), { size: uFit.b.size || uFit.size, role, k: c.k(6, 9), maxW: stageW - 40, weight: 800 });
        curY = ub.y1;
      }
      if (P.label && lFit) {
        c.text(String(P.label), cx, Math.min(availBot - lFit.b.y1, curY + 28 - lFit.b.y0), { size: lFit.b.size || lFit.size, role: 'ink', k: c.k(f1 + 2, 10), maxW: stageW - 40, weight: 700 });
      }

      // 3. Thanh so sánh mảnh phía dưới (sub_bar: {from, to, max?}) tách biệt hoàn toàn trên c.A.bottom
      if (hasBar) {
        const bFrom = num(P.sub_bar.from, 0), bTo = num(P.sub_bar.to, spec.val);
        const bMax = num(P.sub_bar.max) || Math.max(Math.abs(bFrom), Math.abs(bTo), 1) * 1.15;
        const bw = stageW - 40, bx = cx - bw / 2, barY = c.A.bottom - 58, bh = 12;
        const fFrac = c.clamp(bFrom / Math.max(1e-9, bMax)), curFrac = c.clamp(c.lerp(bFrom, bTo, e) / Math.max(1e-9, bMax));
        g.save();
        g.fillStyle = dm; g.globalAlpha = 0.28;
        g.beginPath(); g.roundRect(bx, barY, bw, bh, 6); g.fill();
        g.fillStyle = dm; g.globalAlpha = 0.65;
        g.beginPath(); g.roundRect(bx, barY, Math.max(4, bw * fFrac), bh, 6); g.fill();
        g.fillStyle = ac; g.globalAlpha = 0.94;
        g.beginPath(); g.roundRect(bx, barY, Math.max(6, bw * curFrac), bh, 6); g.fill();
        g.fillStyle = c.col('ink'); g.globalAlpha = 0.95;
        g.fillRect(bx + bw * fFrac - 1.5, barY - 6, 3, bh + 12);
        g.beginPath(); g.arc(bx + bw * curFrac, barY + bh / 2, 7.5, 0, c.TAU); g.fill();
        g.restore();
        const bDec = Math.max(decN(bFrom), decN(bTo));
        c.text(P.sub_bar.label_from || c.fmtNum(bFrom, bDec), bx, barY + 38, { size: 22, font: 'mono', role: 'dim', align: 'left', quiet: true, enter: 'none', weight: 600 });
        c.text(P.sub_bar.label_to || c.fmtNum(bTo, bDec), bx + bw, barY + 38, { size: 22, font: 'mono', role, align: 'right', quiet: true, enter: 'none', weight: 700 });
      }
    },
  };
}
