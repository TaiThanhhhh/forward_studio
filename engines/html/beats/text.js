// Beat chữ: tiêu đề, sự thật, hội thoại, terminal — tách từ engines/html/beats.js (PHẦN F2); beats.js vẫn là cửa vào và re-export.
import { bob, drawHeader, fitText, names, tagY } from './kit.js';
import { alt10 } from './layouts.js';

// ================= BIẾN THỂ BỐ CỤC (P.layout; Python chọn và xoay vòng theo video — engines/html/__init__.py LAYOUTS) =================
function titleLeft(c0, P) {                           // chữ lớn căn trái, vật khổng lồ tràn mép phải-dưới
  return {
    cues: [{ f: 1, name: 'whoosh_soft' }, { f: 9, name: 'pop' }], texts: names(P.kicker, P.title, P.sub),
    draw(c) {
      const x0 = c.A.x0 + 10, spanH = c.A.bottom - c.A.top;
      const s = Math.min(280, spanH * 0.27), ix = c.W - 195, iy = Math.min(c.A.bottom - s * 0.65, 1120) + bob(c, 1, 10);
      if (P.icon) {
        if (P.icon_role === 'hot') c.K.halo(c, ix, iy, s * 0.8);
        c.enter(c.k(5, 12), [ix - s, iy - s, 2 * s, 2 * s], () => c.icon(P.icon, { x: ix, y: iy, s, role: P.icon_role, p: P.icon_p ?? 0.6, rot: Math.sin(c.f * 0.02) * 0.06 }));
      }
      if (P.kicker) c.text(P.kicker, x0, c.A.top + 42, { size: 32, font: 'mono', role: 'dim', align: 'left', k: c.k(1, 8), enter: 'type', weight: 600 });
      const topY = c.A.top + (P.kicker ? 96 : 36), subMaxW = P.icon ? 500 : 760;
      const sf = P.sub ? fitText(c, P.sub, x0, [54, 46, 40], { align: 'left', maxW: subMaxW, maxH: 180 }) : null;
      const maxTitleH = Math.max(200, c.A.bottom - 36 - topY - (sf ? sf.h + 56 : 20));
      const tf = fitText(c, P.title, x0, [124, 106, 90, 76, 64], { align: 'left', maxW: 760, lh: 1.02, maxH: maxTitleH });
      const ty = topY + 24 - tf.b.y0;
      const b = c.text(P.title, x0, ty, { size: tf.size, align: 'left', k: c.k(2, 12), maxW: 760, lh: 1.02 });
      if (P.sub && sf) c.text(P.sub, x0, Math.min(c.A.bottom - 36 - sf.b.y1, b.y1 + 48 - sf.b.y0), { size: sf.size, align: 'left', role: 'accent', k: c.k(12, 10), maxW: subMaxW });
    },
  };
}
function titleHero(c0, P) {                           // vật chiếm gần hết khung làm nền, chữ đè lên ở phần ba dưới
  return {
    cues: [{ f: 1, name: 'whoosh' }, { f: 12, name: 'hit', kick: 0.5 }], texts: names(P.kicker, P.title, P.sub),
    draw(c) {
      const topY = c.A.top + (P.kicker ? 76 : 24), spanH = c.A.bottom - topY;
      const s = Math.min(340, spanH * 0.34) * (1 + 0.04 * Math.sin(c.f * 0.06)), cy = topY + spanH * 0.42;
      if (P.icon) c.enter(c.k(1, 14), [c.A.cx - s, cy - s, 2 * s, 2 * s], () => c.icon(P.icon, { x: c.A.cx, y: cy, s, role: P.icon_role, p: P.icon_p ?? 0.6, alpha: 0.9 }), 'pop');
      if (P.kicker) c.text(P.kicker, c.A.cx, c.A.top + 32, { size: 32, font: 'mono', role: 'dim', k: c.k(1, 8), enter: 'type', weight: 600 });
      const subRes = P.sub ? 112 : 24, maxTH = Math.max(160, spanH * 0.48);
      const tf = fitText(c, P.title, c.A.cx, [112, 96, 82, 70], { maxW: 900, lh: 1.04, maxH: maxTH });
      const baseY = c.A.bottom - 36 - subRes - tf.b.y1;
      const ty = Math.max(topY + 20 - tf.b.y0, baseY);
      const b = c.text(P.title, c.A.cx, ty, { size: tf.size, maxW: 900, lh: 1.04, enter: 'slam', k: c.k(10, 12) });
      if (P.sub) c.K.tag(c, P.sub, c.A.cx, tagY(c, b.y1 + 88), c.k(16, 10));
    },
  };
}
function factStamp(c0, P) {                           // câu chốt + cụm nhấn đóng như con dấu (đập xuống, rung)
  const fs0 = Math.round(c0.N * 0.42);
  return {
    cues: [{ f: 2, name: 'whoosh_soft' }, { f: fs0, name: 'stamp', kick: 1 }], texts: names(P.kicker, P.text, P.em),
    draw(c) {
      if (P.kicker) c.text(P.kicker, c.A.cx, c.A.top + 38, { size: 32, font: 'mono', role: 'dim', k: c.k(1, 8), weight: 600, enter: 'type' });
      const topY = c.A.top + (P.kicker ? 86 : 26), botY = c.A.bottom - 44, iconH = P.icon ? 170 : 0;
      const ef = P.em ? fitText(c, c.caps(P.em), 0, [74, 62, 52], { maxW: 720, weight: 900, maxH: 130 }) : null;
      const emReserve = ef ? ef.h + 108 : 0;
      const tf = fitText(c, P.text, c.A.cx, [96, 82, 70, 58, 48], { maxW: 860, lh: 1.08, maxH: Math.max(150, botY - topY - iconH - emReserve - 20) });
      const totalH = iconH + tf.h + emReserve, startY = topY + Math.max(0, (botY - topY - totalH) / 2);
      if (P.icon) c.icon(P.icon, { x: c.A.cx, y: startY + 78 + bob(c), s: 82, role: P.icon_role, alpha: c.k(3, 9) });
      const b = c.text(P.text, c.A.cx, startY + iconH - tf.b.y0, { size: tf.size, k: c.k(4, 12), maxW: 860, lh: 1.08 });
      if (P.em && ef) {
        const k = c.k(fs0, 5, false), sc = c.lerp(2.4, 1, c.EASE.out(k)), y = Math.min(botY - ef.h / 2 - 22, b.y1 + 54 + ef.h / 2);
        if (k > 0) {
          c.g.save(); c.g.translate(c.A.cx, y); c.g.rotate(-0.1); c.g.scale(sc, sc); c.g.globalAlpha *= Math.min(1, k * 2);
          const t = c.text(c.caps(P.em), 0, -(ef.b.y0 + ef.b.y1) / 2, { size: ef.size, role: 'hot', enter: 'none', quiet: k < 1, maxW: 720, weight: 900 });
          c.g.strokeStyle = c.col('hot'); c.g.lineWidth = 9; c.g.strokeRect(t.x0 - 32, t.y0 - 22, t.x1 - t.x0 + 64, t.y1 - t.y0 + 42);
          c.g.restore();
        }
      }
    },
  };
}
function factLeft(c0, P) {                            // gõ chữ căn trái, vạch màu bên lề, cụm nhấn đổi màu
  const fe = Math.round(c0.N * 0.45);
  return {
    cues: [{ f: 2, name: 'typing:1.0' }, { f: fe, name: 'pop', kick: 0.4 }], texts: names(P.kicker, P.text, P.em),
    draw(c) {
      const x = c.A.x0 + 56, topY = c.A.top + 32, botY = c.A.bottom - 36, maxW = 820, emW = P.icon ? 620 : 820;
      const kickH = P.kicker ? 64 : 0;
      const ef = P.em ? fitText(c, P.em, x, [82, 68, 56, 48], { align: 'left', maxW: emW, maxH: 200 }) : null;
      const emReserve = ef ? ef.h + 54 : 0;
      const tf = fitText(c, P.text, x, [92, 80, 68, 56, 48], { align: 'left', maxW, lh: 1.08, maxH: Math.max(160, botY - topY - kickH - emReserve) });
      const totalH = kickH + tf.h + emReserve, startY = topY + Math.max(0, (botY - topY - totalH) / 2);
      c.g.fillStyle = c.col('accent'); c.g.fillRect(c.A.x0 + 10, startY - 12, 12, Math.min(botY - startY + 12, totalH + 24) * c.EASE.out(c.k(1, 14)));
      if (P.kicker) c.text(P.kicker, x, startY + 28, { size: 30, font: 'mono', role: 'dim', align: 'left', k: c.k(1, 6), weight: 600, enter: 'type' });
      const b = c.text(P.text, x, startY + kickH - tf.b.y0, { size: tf.size, align: 'left', k: c.k(3, Math.max(14, Math.round(c.N * 0.3))), enter: 'type', maxW, lh: 1.08 });
      if (P.em && ef) c.text(P.em, x, Math.min(botY - ef.b.y1, b.y1 + 48 - ef.b.y0), { size: ef.size, align: 'left', role: 'hot', k: c.k(fe, 8), enter: 'slide', maxW: emW });
      if (P.icon) c.icon(P.icon, { x: c.W - 205, y: Math.min(c.A.bottom - 95, startY + totalH - 35) + bob(c, 3, 10), s: 90, role: P.icon_role, alpha: c.k(6, 10) });
    },
  };
}

export function titleKinetic(c0, P) {                       // chữ động từng từ: mỗi từ một cú vào riêng, khối chữ dồn lên như camera bám theo
  const words = String(P.title || '').split(/\s+/).filter(Boolean).slice(0, 9), N = c0.N, nw = Math.max(1, words.length);
  const fe = Math.max(8, Math.round((P.hit ?? 0.5) * N)), step = Math.max(3, Math.floor((fe - 2) / nw)), fw = words.map((_, i) => 2 + i * step);
  const bare = (w) => w.toLowerCase().replace(/[^\p{L}\p{N}']/gu, '');
  const em = String(P.em || '').toLowerCase().split(/\s+/).map(bare).filter(Boolean);
  let hot = em.length ? words.findIndex((w) => em.includes(bare(w))) : -1;
  if (hot < 0) hot = words.reduce((b, w, i) => (bare(w).length > bare(words[b] || '').length ? i : b), 0);
  const FX = ['slam', 'pop', 'slide', 'mask'], sd = c0.strSeed(P.title || '') >>> 0;
  let lay = null;
  const layout = (c) => {                             // dòng: ≤ 2 từ (ngắn) mỗi dòng, cỡ chữ từng dòng vừa bề ngang + vừa chiều cao vùng sân khấu
    const lines = []; let cur = [];
    words.forEach((w, i) => { const len = cur.reduce((a, j) => a + words[j].length + 1, 0) + w.length; if (cur.length && (cur.length >= 2 || len > 11)) { lines.push(cur); cur = []; } cur.push(i); });
    if (cur.length) lines.push(cur);
    const topMin = c.A.top + (P.kicker ? 96 : 32), botMax = c.A.bottom - (P.sub ? 132 : 36), maxH = Math.max(240, botMax - topMin);
    const build = (sc = 1) => {
      let y = 0;
      const out = lines.map((ids) => {
        const m = c.text(ids.map((i) => words[i]).join(' '), 0, 0, { size: 100, k: 0, weight: 900 });
        const size = Math.max(54, Math.min(200, 100 * 880 / Math.max(1, m.x1 - m.x0)) * sc);
        const ws = ids.map((i) => { const b = c.text(words[i], 0, 0, { size, k: 0, weight: 900 }); return b.x1 - b.x0; }), sp = size * 0.28, tot = ws.reduce((a, b) => a + b, 0) + sp * (ids.length - 1);
        let x = c.A.cx - tot / 2; const xs = ws.map((w) => { const cxw = x + w / 2; x += w + sp; return cxw; });
        y += size * 0.92; const ln = { ids, size, xs, y }; y += size * 0.28; return ln;
      });
      return { lines: out, H: y, topMin, botMax };
    };
    const raw = build(1);
    return raw.H > maxH ? build(maxH / raw.H) : raw;
  };
  return {
    cues: [...fw.map((f, i) => ({ f, name: i === hot ? 'hit' : 'pop', kick: i === hot ? 0.6 : 0.15 })), ...(P.sub ? [{ f: fe + 4, name: 'whoosh_soft' }] : [])],
    texts: names(P.kicker, ...words, P.sub),
    draw(c) {
      lay = lay || layout(c);
      if (P.kicker) c.text(P.kicker, c.A.cx, c.A.top + 38, { size: 32, font: 'mono', role: 'dim', k: c.k(1, 8), enter: 'type', weight: 600 });
      // khối chữ canh giữa theo số dòng ĐÃ hiện → dồn lên mượt khi có dòng mới (máy quay đi theo chữ)
      const nShown = (f) => lay.lines.filter((ln) => f + 4 >= fw[ln.ids[0]]).length || 1;
      const hOf = (n) => lay.lines[n - 1].y + lay.lines[n - 1].size * 0.24, mid = (lay.topMin + lay.botMax) / 2, ns = nShown(c.f), np = nShown(c.f - 6);
      const rawOff = mid - c.lerp(hOf(np), hOf(ns), c.EASE.out(c.clamp((c.f - fw[lay.lines[ns - 1].ids[0]] + 4) / 6))) / 2;
      const off = Math.max(lay.topMin, Math.min(lay.botMax - lay.H, rawOff));
      lay.lines.forEach((ln) => ln.ids.forEach((i, j) => {
        const k = c.k(fw[i], 7), role = i === hot ? 'hot' : 'ink';
        c.text(words[i], ln.xs[j], off + ln.y, { size: ln.size, k, enter: FX[(i + sd) % FX.length], role, weight: 900, maxW: 2000 });
        if (i === hot && k >= 1) {                    // vạch nhấn quét dưới từ chính
          const b = c.text(words[i], ln.xs[j], off + ln.y, { size: ln.size, k: 0, weight: 900 }), kb = c.EASE.out(c.k(fw[i] + 6, 8));
          c.g.save(); c.g.fillStyle = c.col('accent'); c.g.fillRect(b.x0, b.y1 + 8, (b.x1 - b.x0) * kb, Math.max(7, ln.size * 0.06)); c.g.restore();
        }
      }));
      if (P.sub) c.K.tag(c, P.sub, c.A.cx, tagY(c, off + lay.H + 82), c.k(fe + 4, 10));
    },
  };
}
export function titleReveal(c0, P) {                         // lộ qua chiều sâu: iris mở trên vật (nét) → "rack focus" kéo nét sang chữ, vật lùi xa, mờ
  const N = c0.N, fr = Math.round(N * 0.24), fd = Math.max(fr + 8, Math.round(N * 0.46));
  return {
    cues: [{ f: 1, name: 'whoosh_soft' }, { f: fr, name: 'riser' }, { f: fd, name: 'hit', kick: 0.4 }],
    texts: names(P.kicker, P.title, P.sub),
    draw(c) {
      const rk = c.EASE.smooth(c.clamp((c.f - fr) / (fd - fr))), g = c.g;
      const topY = c.A.top + (P.kicker ? 84 : 26), spanH = c.A.bottom - topY, cy = topY + spanH * 0.42;
      if (P.icon) {
        const ki = c.EASE.out(c.k(1, 16)), Ri = ki * 720, s = Math.min(310, spanH * 0.34) * (1 - 0.2 * rk) * (1 + 0.025 * Math.sin(c.f * 0.05));
        g.save(); g.beginPath(); g.arc(c.A.cx, cy, Math.max(1, Ri), 0, c.TAU); g.clip();
        if (rk > 0.02) g.filter = `blur(${(rk * 9).toFixed(1)}px) brightness(${(1 - 0.5 * rk).toFixed(3)})`;
        if (P.icon_role === 'hot') c.K.halo(c, c.A.cx - rk * 40, cy, s * 0.8);
        c.icon(P.icon, { x: c.A.cx - rk * 40, y: cy + bob(c, 1, 6), s, role: P.icon_role, p: P.icon_p ?? 0.6 });
        g.restore();
        if (ki < 1) c.draw([{ k: 'circle', x: 0, y: 0, r: 1, role: 'accent', fill: false, w: 0.8 }], { x: c.A.cx, y: cy, s: Math.max(1, Ri), plain: true, alpha: 1 - ki });
      }
      if (P.kicker) c.text(P.kicker, c.A.cx, c.A.top + 38, { size: 32, font: 'mono', role: 'dim', k: c.k(1, 8), enter: 'type', weight: 600 });
      const subRes = P.sub ? 114 : 24, tbBlur = (1 - rk) * 14;
      const tf = fitText(c, P.title, c.A.cx, [118, 102, 88, 74, 64], { maxW: 900, lh: 1.02, maxH: Math.max(160, spanH - subRes - 40) });
      const wantY = P.icon ? topY + spanH * 0.72 : topY + spanH * 0.48;
      const maxTy = c.A.bottom - 36 - subRes - tf.b.y1, minTy = topY + 24 - tf.b.y0;
      const ty = Math.max(minTy, Math.min(maxTy, wantY));
      g.save(); if (tbBlur > 0.3) g.filter = `blur(${tbBlur.toFixed(1)}px)`;
      const b = c.text(P.title, c.A.cx + (1 - rk) * 30, ty, { size: tf.size, k: c.k(fr - 8, 12), maxW: 900, quiet: tbBlur > 0.5, lh: 1.02 });
      g.restore();
      if (P.sub) c.K.tag(c, P.sub, c.A.cx, tagY(c, b.y1 + 88), c.k(fd + 4, 10));
    },
  };
}

export function factFlip(c0, P) {                            // thẻ lật: mặt trước (front: lời đồn/câu hỏi) → lật 3D → mặt sau là sự thật
  const N = c0.N, fh = Math.max(10, Math.round((P.hit ?? 0.36) * N)), FL = 10, front = P.front || '?';
  return {
    cues: [{ f: 2, name: 'whoosh_soft' }, { f: fh, name: 'whoosh' }, { f: fh + FL / 2, name: 'pop' }, ...(P.em ? [{ f: fh + FL + 8, name: 'hit', kick: 0.5 }] : [])],
    texts: names(P.front, P.kicker, P.text, P.em),
    draw(c) {
      const g = c.g, cx = c.A.cx, chh = Math.min(780, c.A.bottom - c.A.top - 80), cy = (c.A.top + c.A.bottom) / 2, cw = 860;
      const ph = c.clamp((c.f - fh) / FL), back = ph >= 0.5;
      const pre = c.f < fh ? c.clamp(1 - (fh - c.f) / 8) : 0, sx = Math.max(0.02, Math.abs(Math.cos(Math.PI * ph))), sk = Math.sin(Math.PI * ph) * 0.09 * (back ? -1 : 1);
      const kin = c.EASE.out(c.k(1, 12)), lift = pre * -18 + (1 - kin) * 220, rot = pre * Math.sin(c.f * 1.3) * 0.012;
      c.draw([{ k: 'circle', x: 0, y: 0, r: 1, rx: 1, ry: 0.06, role: 'dim' }], { x: cx, y: cy + chh / 2 + 34, s: cw * 0.48 * sx, plain: true, alpha: 0.35 * kin });
      g.save(); g.translate(cx, cy + lift); g.rotate(rot); g.transform(sx, sk, 0, 1, 0, 0); g.translate(-cx, -cy);
      if (ph > 0 && ph < 1) g.filter = `brightness(${(1 - 0.45 * Math.sin(Math.PI * ph)).toFixed(3)})`;
      g.globalAlpha *= c.clamp(kin * 2);
      g.fillStyle = c.mix(c.pal.bg, c.col(back ? 'accent' : 'ink'), back ? 0.1 : 0.12); g.fillRect(cx - cw / 2, cy - chh / 2, cw, chh);
      c.draw([{ k: 'rect', x: cx - cw / 2, y: cy - chh / 2, w: cw, h: chh, rad: 28, role: back ? 'accent' : 'dim', fill: false }], { s: 1, plain: true });
      const q = ph > 0 && ph < 1, maxW = cw - 120;
      if (!back) {
        if (P.kicker) c.text(P.kicker, cx, cy - chh / 2 + 78, { size: 30, font: 'mono', role: 'dim', k: c.k(2, 8), weight: 600, quiet: q });
        const topIn = cy - chh / 2 + (P.kicker ? 124 : 56), botIn = cy + chh / 2 - 56;
        if (P.icon) {
          c.icon(P.icon, { x: cx, y: topIn + 110, s: 96, role: P.icon_role, p: 0.6 });
          const ff = fitText(c, front, cx, front.length <= 2 ? [240, 180] : [86, 72, 60, 50], { maxW, lh: 1.08, maxH: Math.max(120, botIn - (topIn + 230)) });
          c.text(front, cx, topIn + 230 + Math.max(0, (botIn - (topIn + 230) - ff.h) / 2) - ff.b.y0, { size: ff.size, k: c.k(3, 10), maxW, lh: 1.08, quiet: q, role: front.length <= 2 ? 'accent' : 'ink' });
        } else {
          const ff = fitText(c, front, cx, front.length <= 2 ? [300, 220] : [92, 78, 66, 54], { maxW, lh: 1.08, maxH: botIn - topIn });
          c.text(front, cx, topIn + Math.max(0, (botIn - topIn - ff.h) / 2) - ff.b.y0, { size: ff.size, k: c.k(3, 10), maxW, lh: 1.08, quiet: q, role: front.length <= 2 ? 'accent' : 'ink' });
        }
      } else {
        // Tự đo P.text + P.em với k=0, thu nhỏ size động để tổng chiều cao luôn vừa chh - 140, căn giữa thẻ và đặt P.em strictly dưới tb.y1
        const ef = P.em ? fitText(c, P.em, cx, [74, 64, 56, 48], { maxW, lh: 1.08, weight: 900, maxH: chh * 0.34 }) : null;
        const emGap = 52, emH = ef ? ef.h : 0, availH = Math.max(220, chh - 140);
        let tSize = 54, tb0 = null;
        for (const sz of [84, 72, 62, 54, 46, 38]) {
          const m = c.text(P.text, cx, 0, { size: sz, k: 0, maxW, lh: 1.1 });
          tSize = sz; tb0 = m;
          if ((m.y1 - m.y0) + (ef ? emH + emGap : 0) <= availH) break;
        }
        const textH = tb0.y1 - tb0.y0, gap = ef && (textH + emH + emGap > chh - 90) ? 34 : emGap;
        const totalH = textH + (ef ? gap + emH : 0), stackTop = cy - totalH / 2, textY = stackTop - tb0.y0;
        const tb = c.text(P.text, cx, textY, { size: tSize, k: c.clamp((ph - 0.5) * 2), enter: 'none', maxW, lh: 1.1, quiet: q });
        if (P.em && ef) {
          const ke = c.k(fh + FL + 8, 6);
          c.text(P.em, cx, tb.y1 + gap - ef.b.y0, { size: ef.size, role: 'hot', k: ke, enter: 'slam', maxW, lh: 1.08, weight: 900 });
        }
      }
      g.restore();
    },
  };
}
export function factQuote(c0, P) {                           // trích dẫn: ngoặc kép lớn rơi xuống, câu gõ ra từng chữ, dòng nguồn (by)
  const N = c0.N, ft = Math.max(14, Math.round(N * 0.34)), fe = Math.round(N * 0.52);
  const mark = (dx) => [{ k: 'circle', x: dx, y: 0, r: 0.42, role: 'accent' }, { k: 'poly', pts: [[dx + 0.36, 0.16], [dx + 0.12, 1.0], [dx - 0.2, 0.92], [dx - 0.02, 0.3]], role: 'accent' }];
  return {
    cues: [{ f: 2, name: 'thunk', kick: 0.3 }, { f: 4, name: `typing:${(ft / c0.FPS).toFixed(2)}` }, ...(P.em ? [{ f: fe, name: 'pop', kick: 0.4 }] : [])],
    texts: names(P.kicker, P.text, P.em, P.by && `— ${P.by}`),
    draw(c) {
      const x = c.A.x0 + 40, kq = c.k(1, 9), maxW = c.A.x1 - x - 20;
      if (P.kicker) c.text(P.kicker, x, c.A.top + 38, { size: 32, font: 'mono', role: 'dim', align: 'left', k: c.k(1, 6), weight: 600, enter: 'type' });
      const topY = c.A.top + (P.kicker ? 86 : 24), botY = c.A.bottom - 36, markH = 104;
      const ef = P.em ? fitText(c, P.em, x, [78, 66, 56, 48], { align: 'left', maxW, weight: 900, maxH: 180 }) : null;
      const bf = P.by ? fitText(c, `— ${P.by}`, x, [38, 32], { align: 'left', font: 'mono', maxW, weight: 600, maxH: 80 }) : null;
      const extraH = (ef ? ef.h + 44 : 0) + (bf ? bf.h + 38 : 0);
      const tf = fitText(c, P.text, x, [P.size || 92, 80, 68, 58, 48], { align: 'left', maxW, lh: 1.12, maxH: Math.max(150, botY - topY - markH - extraH) });
      const totalH = markH + tf.h + extraH, startY = topY + Math.max(0, (botY - topY - totalH) / 2), y0 = startY + markH - tf.b.y0;
      c.enter(kq, [x - 20, startY - 10, 220, 120], () => c.draw([...mark(0), ...mark(1.15)], { x: x + 62, y: startY + 24 + bob(c, 2, 4), s: 66, rot: Math.PI }), 'pop');
      const b = c.text(P.text, x, y0, { size: tf.size, align: 'left', k: c.k(4, ft), enter: 'type', maxW, lh: 1.12 });
      let lastY1 = b.y1;
      if (P.em && ef) { const eb = c.text(P.em, x, Math.min(botY - (bf ? bf.h + 36 : 0) - ef.b.y1, lastY1 + 42 - ef.b.y0), { size: ef.size, align: 'left', role: 'hot', k: c.k(fe, 8), enter: 'slide', maxW, weight: 900 }); lastY1 = eb.y1; }
      if (P.by && bf) { const bb = c.text(`— ${P.by}`, x, Math.min(botY - bf.b.y1, lastY1 + 36 - bf.b.y0), { size: bf.size, font: 'mono', role: 'dim', align: 'left', k: c.k(fe + 6, 10), weight: 600, enter: 'type', maxW }); lastY1 = bb.y1; }
      if (c.f >= ft) c.draw([...mark(0), ...mark(1.15)], { x: c.A.x1 - 150, y: Math.min(c.A.bottom - 48, lastY1 + 28), s: 42, alpha: c.k(ft, 8) });
    },
  };
}

export function title(c0, P) {
  const a10 = alt10('title', c0, P); if (a10) return a10;
  if (P.layout === 'left') return titleLeft(c0, P);
  if (P.layout === 'hero') return titleHero(c0, P);
  return {
    cues: [{ f: 1, name: 'whoosh_soft' }, { f: 9, name: 'pop' }], texts: names(P.kicker, P.title, P.sub),
    draw(c) {
      const yb = drawHeader(c, P, c.k(2, 12));
      const subH = P.sub ? 112 : 28, availTop = yb + 34, availBot = c.A.bottom - subH;
      const availH = Math.max(180, availBot - availTop), s = Math.min(195, availH * 0.38), cy = availTop + availH * 0.5;
      if (P.icon) {
        const k = c.k(7, 10);
        c.K.ground(c, c.A.cx, cy + s * 0.95, s * 2.2);
        if (P.icon_role === 'hot') c.K.halo(c, c.A.cx, cy + bob(c), s * 0.8);
        c.enter(k, [c.A.cx - s, cy - s, s * 2, s * 2], () => c.icon(P.icon, { x: c.A.cx, y: cy + bob(c), s, role: P.icon_role, p: P.icon_p ?? 0.6 }));
      }
      if (P.sub) c.K.tag(c, P.sub, c.A.cx, tagY(c, Math.max(yb + 86, P.icon ? cy + s + 90 : availTop + availH * 0.5)), c.k(16, 10));
    },
  };
}

export function callout(c0, P) {
  const labs = (P.labels || []).slice(0, 4), N = c0.N, stride = Math.max(6, Math.floor(0.6 * N / Math.max(1, labs.length)));
  return {
    cues: [{ f: 4, name: 'pop' }, ...labs.map((_, i) => ({ f: 12 + i * stride, name: 'tick' }))], texts: names(P.title, ...labs.map((l) => l.text)),
    draw(c) {
      const yb = drawHeader(c, P, c.k(1, 10)), availTop = yb + 64, availBot = c.A.bottom - 36, availH = Math.max(260, availBot - availTop);
      const cx = c.A.cx, cy = availTop + availH * 0.5, s = Math.min(180, availH * 0.33), span = Math.min(250, availH * 0.42);
      c.K.ground(c, cx, cy + s, s * 2.2);
      if (P.icon_role === 'hot') c.K.halo(c, cx, cy, s * 0.8);
      c.enter(c.k(4, 10), [cx - s, cy - s, s * 2, s * 2], () => c.icon(P.icon || 'dot', { x: cx, y: cy + bob(c, 1, 5), s, role: P.icon_role, p: P.icon_p ?? 0.6 }));
      const normY = labs.length > 0 && labs.every((l) => typeof l.y === 'number' && l.y >= 0 && l.y <= 1);
      const placed = { l: [], r: [] };
      labs.forEach((l, i) => {
        const left = String(l.side || (i % 2 ? 'r' : 'l')).toLowerCase().startsWith('l'), sideKey = left ? 'l' : 'r';
        const rawY = typeof l.y === 'number' ? (normY ? (l.y - 0.5) * 2.4 : l.y) : (i < 2 ? -0.85 : 0.85);
        const yOff = c.clamp(rawY, -1.0, 1.0);
        let ly = c.clamp(cy + yOff * span, availTop + 56, availBot);
        for (const py of placed[sideKey]) if (Math.abs(ly - py) < 92) ly = c.clamp(ly >= py ? py + 94 : py - 94, availTop + 56, availBot);
        placed[sideKey].push(ly);
        const lx = left ? c.A.x0 + 10 : c.A.xr(ly) - 10, k = c.k(12 + i * stride, 9);
        const ax = cx + (left ? -1 : 1) * s * 0.78, ay = cy + yOff * s * 0.48;
        const lb = c.K.label(c, l.text, lx, ly - 44, k, { align: left ? 'left' : 'right', maxW: 270, size: 38, role: l.role || 'ink' });
        const xStart = left ? Math.min(ax - 24, lb ? lb.x1 + 18 : lx + 210) : Math.max(ax + 24, lb ? lb.x0 - 18 : lx - 210);
        c.K.arrow(c, xStart, ly - 24, ax, ay, k, 'dim');
      });
    },
  };
}

export function fact(c0, P) {
  const a10 = alt10('fact', c0, P); if (a10) return a10;
  if (P.layout === 'stamp') return factStamp(c0, P);
  if (P.layout === 'left') return factLeft(c0, P);
  return {
    cues: [{ f: 2, name: 'whoosh_soft' }, { f: Math.round(c0.N * 0.4), name: 'hit', kick: 0.6 }], texts: names(P.kicker, P.text, P.em),
    draw(c) {
      const left = c.L.type.align === 'left', x = left ? c.A.x0 : c.A.cx;
      if (P.kicker) c.text(P.kicker, x, c.A.top + 38, { size: 32, font: 'mono', role: 'dim', k: c.k(1, 8), weight: 600, enter: 'type' });
      const topY = c.A.top + (P.kicker ? 88 : 28), botY = c.A.bottom - 36, iconH = P.icon ? 185 : 0, emRes = P.em ? 126 : 16;
      const tf = fitText(c, P.text, x, [P.size || 96, 84, 72, 62, 52], { maxW: 860, lh: 1.1, maxH: Math.max(150, botY - topY - iconH - emRes) });
      const totalH = iconH + tf.h + (P.em ? 116 : 0), startY = topY + Math.max(0, (botY - topY - totalH) / 2);
      if (P.icon) c.enter(c.k(3, 9), [c.A.cx - 95, startY, 190, 190], () => c.icon(P.icon, { x: c.A.cx, y: startY + 86 + bob(c), s: 94, role: P.icon_role, p: 0.6 }));
      const b = c.text(P.text, x, startY + iconH - tf.b.y0, { size: tf.size, k: c.k(4, 12), maxW: 860, lh: 1.1 });
      if (P.em) { const f0 = Math.round(c.N * 0.4), bb = c.K.tag(c, P.em, c.A.cx, tagY(c, b.y1 + 102), c.k(f0, 9)); if (bb) c.K.ring(c, (bb.x0 + bb.x1) / 2, (bb.y0 + bb.y1) / 2, Math.min(160, Math.max(100, (bb.x1 - bb.x0) * 0.55)), c.k(f0 + 8, 10)); }
    },
  };
}

// ================= VÒNG 16 — 2 BEAT TRỰC QUAN CHO TECH/AI (Fireship / ByteByteGo — 0 icon trừu tượng) =================
export function code_terminal(c0, P) {
  const N = c0.N;
  const rawLines = (P.lines || []).slice(0, 6);
  const lines = rawLines.map((ln) => (typeof ln === 'string' ? { text: ln } : ln || { text: '' }));
  const tokens = (P.tokens || []).slice(0, 5);
  const hitF = Math.round((P.hit ?? 0.55) * N);
  const cues = [{ f: 2, name: 'click' }, ...lines.map((_, i) => ({ f: Math.min(N - 6, 4 + i * 7), name: 'typing' }))];
  if (P.status || lines.some((l) => l.bug)) cues.push({ f: hitF, name: 'hit', kick: 0.7 });
  const texts = names(P.kicker, P.title, P.filename, P.status, ...lines.map((l) => l.text),
    ...tokens.flatMap((t) => [t.text, t.id !== undefined ? String(t.id) : '']));
  return {
    cues, texts,
    draw(c) {
      const g = c.g, cx = c.A.cx;
      const yb = drawHeader(c, P, c.k(1, 9), true);
      const cardW = Math.min(920, c.A.x1 - c.A.x0 - 16), x0 = cx - cardW / 2;
      const hasTok = tokens.length > 0;
      const tokH = hasTok ? 156 : 0;
      const statH = P.status ? 72 : 0;
      const maxTermH = Math.max(260, c.A.bottom - yb - tokH - statH - 54);
      const termH = Math.min(maxTermH, 86 + Math.max(2, lines.length) * 66);
      const y0 = yb + 18 + Math.max(0, (c.A.bottom - yb - termH - tokH - statH - 36) * 0.35);
      const ke = c.k(1, 10);

      // Khung terminal tối có thanh tiêu đề 3 chấm
      g.save();
      g.globalAlpha = ke;
      g.fillStyle = '#0B0E14';
      g.strokeStyle = c.col('dim'); g.lineWidth = 2;
      g.beginPath(); if (g.roundRect) g.roundRect(x0, y0, cardW, termH, 18); else g.rect(x0, y0, cardW, termH);
      g.fill(); g.stroke();
      g.fillStyle = '#151A24';
      g.beginPath(); if (g.roundRect) g.roundRect(x0 + 1, y0 + 1, cardW - 2, 52, [17, 17, 0, 0]); else g.rect(x0 + 1, y0 + 1, cardW - 2, 52);
      g.fill();
      ['#FF5F56', '#FFBD2E', '#27C93F'].forEach((col, i) => {
        g.fillStyle = col; g.beginPath(); g.arc(x0 + 30 + i * 26, y0 + 26, 7.5, 0, c.TAU); g.fill();
      });
      g.restore();
      if (P.filename) {
        c.text(String(P.filename), cx, y0 + 34, { size: 24, font: 'mono', role: 'dim', k: ke, enter: 'none', weight: 600 });
      }

      // Từng dòng code gõ lần lượt + highlight đỏ dòng lỗi
      const rowH = Math.min(64, (termH - 74) / Math.max(1, lines.length));
      lines.forEach((ln, i) => {
        const ly = y0 + 68 + i * rowH + rowH * 0.56;
        const lk = c.k(4 + i * 7, 10);
        if (ln.bug && c.f >= hitF - 4) {
          const bk = c.clamp((c.f - (hitF - 4)) / 8);
          g.save();
          g.fillStyle = c.col('hot'); g.globalAlpha = 0.22 * bk;
          g.fillRect(x0 + 10, ly - rowH * 0.52, cardW - 20, rowH * 0.84);
          g.globalAlpha = 0.95 * bk;
          g.fillRect(x0 + 10, ly - rowH * 0.52, 6, rowH * 0.84);
          g.restore();
        }
        c.text(String(i + 1).padStart(2, '0'), x0 + 38, ly, { size: 26, font: 'mono', role: 'dim', align: 'left', k: lk, enter: 'none', quiet: true });
        c.text(String(ln.text || ''), x0 + 96, ly, {
          size: 32, font: 'mono', role: ln.bug ? 'hot' : (ln.role || 'ink'), align: 'left',
          k: lk, enter: 'type', maxW: cardW - 124, weight: ln.bug ? 700 : 600,
        });
      });

      // Dải thẻ token chips ([STR] -> 496) phía dưới terminal
      let curY = y0 + termH + 24;
      if (hasTok) {
        const gap = 18, chipW = Math.min(260, (cardW - gap * (tokens.length - 1)) / tokens.length);
        const startX = cx - (chipW * tokens.length + gap * (tokens.length - 1)) / 2;
        tokens.forEach((tk, i) => {
          const kChip = c.k(Math.max(hitF - 6, 12) + i * 5, 10);
          const bx = startX + i * (chipW + gap);
          const rCol = c.col(tk.role || (i === tokens.length - 1 ? 'hot' : 'accent'));
          g.save();
          g.globalAlpha = kChip;
          g.fillStyle = '#10151F'; g.strokeStyle = rCol; g.lineWidth = 3;
          g.beginPath(); if (g.roundRect) g.roundRect(bx, curY, chipW, 126, 14); else g.rect(bx, curY, chipW, 126);
          g.fill(); g.stroke();
          g.restore();
          c.text(String(tk.text || ''), bx + chipW / 2, curY + 48, { size: 32, font: 'mono', role: 'ink', k: kChip, enter: 'none', maxW: chipW - 20, weight: 700 });
          if (tk.id !== undefined && tk.id !== null) {
            c.text(String(tk.id), bx + chipW / 2, curY + 100, { size: 36, font: 'mono', role: tk.role || 'accent', k: kChip, enter: 'none', maxW: chipW - 20, weight: 800 });
          }
        });
        curY += 146;
      }

      if (P.status) {
        const ks = c.k(hitF, 8);
        c.K.tag(c, String(P.status), cx, Math.min(c.A.bottom - 34, curY + 34), ks);
      }
    },
  };
}

export function chat_prompt(c0, P) {
  const N = c0.N, aiF = Math.round(N * 0.28), stampF = Math.round((P.hit ?? 0.62) * N);
  const cues = [{ f: 2, name: 'pop' }, { f: aiF, name: 'typing' }];
  if (P.verdict) cues.push({ f: stampF, name: 'stamp', kick: 0.85 });
  const texts = names(P.kicker, P.title, P.user, P.ai, P.verdict, P.note);
  return {
    cues, texts,
    draw(c) {
      const g = c.g, cx = c.A.cx;
      const yb = drawHeader(c, P, c.k(1, 9), true);
      const stageW = Math.min(900, c.A.x1 - c.A.x0 - 20), x0 = cx - stageW / 2;
      const bxW = stageW * 0.82;
      let curY = yb + 34;

      // 1. Bong bóng Prompt người dùng (căn phải, viền accent)
      const ku = c.k(2, 10);
      const uFit = fitText(c, String(P.user || ''), x0 + stageW - bxW + 28, [40, 34, 30], { align: 'left', maxW: bxW - 56, maxH: 150 });
      const uH = Math.max(96, uFit.h + 52);
      const ux = x0 + stageW - bxW;
      g.save();
      g.globalAlpha = ku;
      g.fillStyle = '#141B29'; g.strokeStyle = c.col('accent'); g.lineWidth = 3;
      g.beginPath(); if (g.roundRect) g.roundRect(ux, curY, bxW, uH, 22); else g.rect(ux, curY, bxW, uH);
      g.fill(); g.stroke();
      g.restore();
      c.text('USER PROMPT', ux + 28, curY + 28, { size: 20, font: 'mono', role: 'accent', align: 'left', k: ku, enter: 'none', quiet: true, weight: 700 });
      c.text(String(P.user || ''), ux + 28, curY + 52 - uFit.b.y0, { size: uFit.size, align: 'left', role: 'ink', k: ku, enter: 'none', maxW: bxW - 56, weight: 700 });
      curY += uH + 34;

      // 2. Bong bóng phản hồi AI (căn trái)
      const ka = c.k(aiF, 12);
      const aFit = fitText(c, String(P.ai || ''), x0 + 28, [42, 36, 32], { align: 'left', maxW: bxW - 56, maxH: 160 });
      const aH = Math.max(106, aFit.h + 56);
      g.save();
      g.globalAlpha = ka;
      g.fillStyle = '#18141A'; g.strokeStyle = c.col(P.verdict ? 'hot' : 'dim'); g.lineWidth = 3;
      g.beginPath(); if (g.roundRect) g.roundRect(x0, curY, bxW, aH, 22); else g.rect(x0, curY, bxW, aH);
      g.fill(); g.stroke();
      g.restore();
      c.text('AI MODEL', x0 + 28, curY + 28, { size: 20, font: 'mono', role: 'dim', align: 'left', k: ka, enter: 'none', quiet: true, weight: 700 });
      c.text(String(P.ai || ''), x0 + 28, curY + 54 - aFit.b.y0, { size: aFit.size, align: 'left', role: 'ink', k: ka, enter: 'type', maxW: bxW - 56, weight: 700 });
      curY += aH + 44;

      // 3. Con dấu kiểm chứng (VERIFIED / WRONG) đóng mạnh
      if (P.verdict && c.f >= stampF) {
        const ks = c.k(stampF, 7), sc = c.lerp(1.45, 1, c.EASE.back(ks));
        const vCol = c.col(P.verdict_role || 'hot');
        const vy = Math.min(c.A.bottom - (P.note ? 115 : 54), curY + 34);
        g.save();
        g.translate(cx, vy); g.scale(sc, sc); g.rotate(-0.06);
        g.strokeStyle = vCol; g.lineWidth = 6; g.fillStyle = '#0A0B0E';
        g.beginPath(); if (g.roundRect) g.roundRect(-240, -40, 480, 80, 12); else g.rect(-240, -40, 480, 80);
        g.fill(); g.stroke();
        g.restore();
        c.text(c.caps(P.verdict), cx, vy + 16, { size: 46, font: 'mono', role: P.verdict_role || 'hot', k: ks, enter: 'none', weight: 900, maxW: 440 });
        curY = vy + 66;
      }

      if (P.note) {
        c.text(String(P.note), cx, Math.min(c.A.bottom - 28, curY + 36), { size: 32, font: 'mono', role: 'dim', k: c.k(stampF + 6, 10), maxW: stageW - 24, weight: 600 });
      }
    },
  };
}
