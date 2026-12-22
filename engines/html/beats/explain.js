// Beat hồ sơ, mặt cắt, bản đồ — tách từ engines/html/beats.js (PHẦN F2); beats.js vẫn là cửa vào và re-export.
import { drawGeoMap } from '../geomap.js';
import { beatTimes, bob, drawHeader, fitText, hasHdr, lubdub, names, num, wrapLinesPx } from './kit.js';

export function dossier(c0, P) {                              // thẻ hồ sơ lưu trữ (LEMMiNO · Johnny Harris · Fern)
  const N = c0.N, headline = String(P.headline || P.title || ''), ev = (P.evidence || []).slice(0, 4);
  const tag = String(P.tag || P.kicker || 'CASE FILE'), stamp = P.stamp ? String(P.stamp) : '';
  const hiRaw = P.highlight ? String(P.highlight).trim() : '';
  const hiInHead = hiRaw && headline.toLowerCase().includes(hiRaw.toLowerCase());
  const fHi = Math.max(8, Math.round((P.hit ?? 0.28) * N));
  const fStamp = Math.max(fHi + 8, Math.round(N * 0.56));
  const seed = c0.strSeed(`${tag}|${headline}|${stamp}`) >>> 0;
  const cues = [{ f: 2, name: 'whoosh_soft' }, ...ev.map((_, i) => ({ f: 12 + i * 7, name: 'tick' })),
                ...(stamp ? [{ f: fStamp, name: 'stamp', kick: 0.55 }] : [])];
  const texts = names(P.kicker !== tag ? P.kicker : '', P.title !== headline ? P.title : '', tag, headline,
                      !hiInHead ? hiRaw : '', ...ev.flatMap((r) => [r.k, r.v]), stamp, P.cite);
  return {
    cues, texts,
    draw(c) {
      const g = c.g;
      const showTopHdr = (P.title && P.title !== headline) || (P.kicker && P.kicker !== tag);
      const yb = showTopHdr ? drawHeader(c, { kicker: P.kicker !== tag ? P.kicker : '', title: P.title !== headline ? P.title : '' }, c.k(1, 10), true) : c.A.top;
      const kCard = c.EASE.out(c.k(1, 10)), slideY = (1 - kCard) * 26;
      const cardX = c.A.x0 + 6, cardW = c.A.x1 - c.A.x0 - 12;
      const cardY = Math.max(c.A.top + 8, yb + (showTopHdr ? 18 : 10)) + slideY;
      const cardBot = c.A.bottom - 16, cardH = Math.max(380, cardBot - (cardY - slideY));
      const padX = 34, hdrH = 54, footH = (P.cite || stamp) ? 78 : 22;

      // nền thẻ hồ sơ tối phân cấp + thanh đầu mục + viền 1.5px + dấu chữ thập 4 góc
      g.save();
      g.globalAlpha *= c.clamp(kCard * 1.4);
      const cardFill = c.mix(c.pal.bg, '#141820', 0.92), hdrFill = c.mix(c.pal.bg, '#1D2330', 0.92);
      g.fillStyle = cardFill;
      g.beginPath(); g.roundRect(cardX, cardY, cardW, cardH, 12); g.fill();
      g.fillStyle = hdrFill;
      g.beginPath(); g.roundRect(cardX, cardY, cardW, hdrH, [12, 12, 0, 0]); g.fill();
      g.strokeStyle = c.col('dim'); g.globalAlpha *= 0.58; g.lineWidth = 1.5;
      g.beginPath(); g.roundRect(cardX, cardY, cardW, cardH, 12); g.stroke();
      g.beginPath(); g.moveTo(cardX, cardY + hdrH); g.lineTo(cardX + cardW, cardY + hdrH); g.stroke();
      g.restore();

      // vạch nhấn trên cùng chạy từ trái sang phải + 4 chữ thập kỹ thuật ở 4 góc thẻ
      g.save();
      g.fillStyle = c.col(P.role || 'accent'); g.globalAlpha *= 0.92;
      g.fillRect(cardX + 12, cardY, (cardW - 24) * kCard, 3);
      g.strokeStyle = c.col(P.role || 'accent'); g.lineWidth = 1.5; g.globalAlpha = 0.65 * kCard;
      const arm = 12;
      g.beginPath();
      for (const [cx, cy] of [[cardX, cardY], [cardX + cardW, cardY], [cardX, cardY + cardH], [cardX + cardW, cardY + cardH]]) {
        g.moveTo(cx - arm, cy); g.lineTo(cx + arm, cy);
        g.moveTo(cx, cy - arm); g.lineTo(cx, cy + arm);
      }
      g.stroke();
      g.restore();

      // dòng tiêu đề mono góc trên trái (tag) + mã hồ sơ mờ góc trên phải
      c.text(tag, cardX + padX, cardY + 35, { size: 24, font: 'mono', role: P.role || 'accent', align: 'left', k: c.k(2, 8), enter: 'type', weight: 700, maxW: cardW * 0.62 });
      const pulse = 0.55 + 0.45 * Math.sin(c.f * 0.22);
      g.save(); g.fillStyle = c.col(P.role || 'accent'); g.globalAlpha = pulse * kCard;
      g.beginPath(); g.arc(cardX + cardW - padX - 102, cardY + 27, 4.5, 0, c.TAU); g.fill(); g.restore();
      c.text(`REF-${String((seed % 899) + 100)}`, cardX + cardW - padX, cardY + 34, { size: 20, font: 'mono', role: 'dim', align: 'right', quiet: true, enter: 'none', weight: 600, k: kCard });

      // khối tiêu đề chính + tùy chọn visual_icon ở góc phải
      const hasIcon = !!P.visual_icon, iconBox = 132;
      const headX = cardX + padX, headTop = cardY + hdrH + 26;
      const headMaxW = cardW - padX * 2 - (hasIcon ? iconBox + 24 : 0);
      const maxHeadH = Math.min(185, Math.max(96, (cardH - hdrH - footH) * 0.34));
      const hf = fitText(c, headline, headX, [54, 46, 40, 34], { align: 'left', maxW: headMaxW, lh: 1.12, maxH: maxHeadH, weight: 800 });
      const headY = headTop - hf.b.y0;

      if (hasIcon) {
        const ix = cardX + cardW - padX - iconBox, iy = headTop;
        g.save(); g.fillStyle = c.mix(c.pal.bg, '#0B0E14', 0.9);
        g.strokeStyle = c.col('dim'); g.lineWidth = 1.2; g.globalAlpha = 0.85 * kCard;
        g.beginPath(); g.roundRect(ix, iy, iconBox, iconBox, 10); g.fill();
        g.globalAlpha = 0.42 * kCard; g.stroke(); g.restore();
        c.enter(c.k(6, 10), [ix, iy, iconBox, iconBox], () => c.icon(P.visual_icon, { x: ix + iconBox / 2, y: iy + iconBox / 2 + bob(c, 2, 3), s: 46, role: P.icon_role || P.role || 'accent', p: 0.65 }), 'pop');
      }

      // vệt bút dạ quang quét ngang từ khóa highlight đồng bộ nhịp u / fHi
      const kHi = c.EASE.snap(c.k(fHi, 14, false));
      if (hiRaw && hiInHead && kHi > 0) {
        const wInfo = wrapLinesPx(c, headline, hf.b.size || hf.size, headMaxW, { weight: 800 });
        const sz = hf.b.size || hf.size, lh = sz * 1.12, target = (c.L.type.upper ? c.caps(hiRaw) : hiRaw);
        let drewHi = false;
        wInfo.lines.forEach((ln, li) => {
          const idx = ln.toLowerCase().indexOf(target.toLowerCase());
          if (idx < 0) return;
          drewHi = true;
          const preW = wInfo.meas(ln.slice(0, idx)), segW = wInfo.meas(ln.slice(idx, idx + target.length));
          const ly = headY + li * lh;
          g.save(); g.fillStyle = c.col(P.role || 'accent'); g.globalAlpha = 0.34;
          g.beginPath(); g.roundRect(headX + preW - 6, ly - sz * 0.84, (segW + 12) * kHi, sz * 1.06, 5); g.fill();
          g.globalAlpha = 0.85; g.fillRect(headX + preW - 4, ly + sz * 0.16, (segW + 8) * kHi, 3);
          g.restore();
        });
        if (!drewHi) {
          const words = target.split(/\s+/).filter((w) => w.length >= 2);
          wInfo.lines.forEach((ln, li) => {
            for (const w of words) {
              const idx = ln.toLowerCase().indexOf(w.toLowerCase());
              if (idx < 0) continue;
              const preW = wInfo.meas(ln.slice(0, idx)), segW = wInfo.meas(ln.slice(idx, idx + w.length));
              const ly = headY + li * lh;
              g.save(); g.fillStyle = c.col(P.role || 'accent'); g.globalAlpha = 0.32;
              g.beginPath(); g.roundRect(headX + preW - 5, ly - sz * 0.84, (segW + 10) * kHi, sz * 1.04, 5); g.fill();
              g.restore();
            }
          });
        }
      }
      const hb = c.text(headline, headX, headY, { size: hf.b.size || hf.size, align: 'left', maxW: headMaxW, lh: 1.12, weight: 800, k: c.k(4, 10) });
      let curY = Math.max(hb.y1, hasIcon ? headTop + iconBox : hb.y1) + 22;

      // nếu highlight là cụm riêng không nằm trong headline → vẽ 1 dải bút dạ quang ngay dưới headline
      if (hiRaw && !hiInHead) {
        const hiBox = c.text(hiRaw, headX + 14, curY + 34, { size: 30, align: 'left', maxW: cardW - padX * 2 - 28, weight: 800, k: 0 });
        if (kHi > 0) {
          g.save(); g.fillStyle = c.col(P.role || 'accent'); g.globalAlpha = 0.92;
          g.beginPath(); g.roundRect(headX, hiBox.y0 - 8, (hiBox.x1 - hiBox.x0 + 28) * kHi, hiBox.y1 - hiBox.y0 + 16, 6); g.fill();
          g.restore();
        }
        const h2 = c.text(hiRaw, headX + 14, curY + 34, { size: 30, align: 'left', maxW: cardW - padX * 2 - 28, weight: 800, role: 'bg', k: c.k(fHi + 3, 8), enter: 'wipe', bare: true });
        curY = h2.y1 + 22;
      }

      // các dòng bằng chứng (key-value) chia lưới sắc nét bằng hairline dividers
      const footTop = cardY + cardH - footH;
      if (ev.length) {
        const evAvail = Math.max(72, footTop - curY - 12);
        const rowH = Math.min(84, Math.floor(evAvail / ev.length));
        const kSz = Math.min(23, Math.max(18, Math.floor(rowH * 0.32)));
        const vSz = Math.min(32, Math.max(22, Math.floor(rowH * 0.44)));
        const kMaxW = (cardW - padX * 2) * 0.36, vMaxW = (cardW - padX * 2) * 0.56;
        ev.forEach((row, i) => {
          const ry = curY + i * rowH, kr = c.EASE.out(c.k(10 + i * 7, 9));
          g.save(); g.strokeStyle = c.col('dim'); g.globalAlpha = 0.34 * kr; g.lineWidth = 1;
          g.beginPath(); g.moveTo(cardX + padX, ry); g.lineTo(cardX + padX + (cardW - padX * 2) * kr, ry); g.stroke(); g.restore();
          const ty = ry + rowH * 0.62;
          const kf = fitText(c, String(row.k || ''), cardX + padX, [kSz, Math.max(16, kSz - 4)], { align: 'left', font: 'mono', maxW: kMaxW, maxH: rowH - 12, weight: 700 });
          const vf = fitText(c, String(row.v || ''), cardX + cardW - padX, [vSz, Math.max(18, vSz - 5), 18], { align: 'right', maxW: vMaxW, maxH: rowH - 12, weight: 700 });
          c.text(String(row.k || ''), cardX + padX, Math.min(ry + rowH - 12, ty), { size: kf.b.size || kf.size, font: 'mono', role: 'dim', align: 'left', maxW: kMaxW, k: kr, weight: 700 });
          c.text(String(row.v || ''), cardX + cardW - padX, Math.min(ry + rowH - 12, ty), { size: vf.b.size || vf.size, role: i === ev.length - 1 ? (P.role || 'accent') : 'ink', align: 'right', maxW: vMaxW, k: c.k(13 + i * 7, 9), weight: 700 });
        });
      }

      // chân thẻ: cite góc trái dưới + con dấu stamp góc phải dưới (tách ngang 100%, không bao giờ chồng)
      if (P.cite) {
        const citeW = stamp ? (cardW - padX * 2) * 0.54 : (cardW - padX * 2);
        c.text(String(P.cite), cardX + padX, cardY + cardH - 28, { size: 22, font: 'mono', role: 'dim', align: 'left', maxW: citeW, k: c.k(18, 9), weight: 600 });
      }
      if (stamp) {
        const ks = c.k(fStamp, 6, false);
        if (ks > 0) {
          const isNeg = /busted|false|myth|debunk|warning|fail|danger/i.test(stamp);
          const sRole = isNeg ? 'hot' : (P.role || 'accent'), stTxt = c.caps(stamp);
          const stMaxW = (cardW - padX * 2) * 0.36;
          const sf = fitText(c, stTxt, 0, [30, 25, 21], { font: 'mono', weight: 900, maxW: stMaxW, maxH: 46 });
          const sw = (sf.b.x1 - sf.b.x0) + 34, sh = (sf.b.y1 - sf.b.y0) + 18;
          const sx = cardX + cardW - padX - sw / 2, sy = cardY + cardH - 36;
          const sc = c.lerp(2.05, 1, c.EASE.out(ks));
          g.save();
          g.translate(sx, sy); g.rotate(-0.07); g.scale(sc, sc); g.globalAlpha *= c.clamp(ks * 2.2);
          g.fillStyle = c.mix(c.pal.bg, c.col(sRole), 0.14);
          g.strokeStyle = c.col(sRole); g.lineWidth = 3.2;
          g.beginPath(); g.roundRect(-sw / 2, -sh / 2, sw, sh, 6); g.fill(); g.stroke();
          g.lineWidth = 1; g.globalAlpha *= 0.65;
          g.beginPath(); g.roundRect(-sw / 2 + 4, -sh / 2 + 4, sw - 8, sh - 8, 3); g.stroke();
          g.restore();
          g.save();
          g.translate(sx, sy); g.rotate(-0.07); g.scale(sc, sc); g.globalAlpha *= c.clamp(ks * 2.2);
          c.text(stTxt, 0, -(sf.b.y0 + sf.b.y1) / 2, { size: sf.b.size || sf.size, font: 'mono', role: sRole, weight: 900, enter: 'none', quiet: ks < 1, maxW: stMaxW });
          g.restore();
        }
      }
    },
  };
}

export function xray_cutaway(c0, P) {                         // mặt cắt X-ray 2 lớp + dòng hạt Bézier (Zack D. Films · Fern)
  const N = c0.N, bpm = P.pulse_rate !== undefined ? c0.clamp(num(P.pulse_rate, 72), 20, 240) : 0;
  const rawFlows = Array.isArray(P.flow) ? P.flow : [
    { from: [-0.82, -0.35], via: [-0.32, -0.52], to: [-0.04, -0.02], count: 8, role: 'cold', speed: 0.6 },
    { from: [0.04, 0.02], via: [0.38, 0.28], to: [0.82, 0.48], count: 8, role: 'hot', speed: 0.72 },
  ];
  const cues = [{ f: 2, name: 'whoosh_soft' }, { f: 8, name: 'pop' }];
  if (bpm > 0) {
    const bs = beatTimes(c0, () => bpm, 0, N);
    bs.slice(0, 10).forEach((b) => cues.push({ f: Math.round(b * c0.FPS), name: 'heartbeat', kick: 0.08 }));
  }
  return {
    cues, texts: names(P.kicker, P.title, P.callout_num, P.callout_label),
    draw(c) {
      const g = c.g, yb = hasHdr(P) ? drawHeader(c, P, c.k(1, 10), true) : c.A.top;
      const hasTel = !!(P.callout_num || P.callout_label), telH = hasTel ? 104 : 0;
      const stageTop = yb + 18, stageBot = c.A.bottom - (hasTel ? telH + 26 : 20);
      const stageW = c.A.x1 - c.A.x0, stageH = Math.max(260, stageBot - stageTop);
      const cx = c.A.cx, cy = stageTop + stageH * 0.5, R = Math.min(stageW * 0.44, stageH * 0.45);
      const kIn = c.EASE.out(c.k(1, 12));

      // trường X-ray blueprint + vòng quét đồng tâm + trục chữ thập + tia scan dọc
      g.save();
      const bgGlow = g.createRadialGradient ? g.createRadialGradient(cx, cy, R * 0.08, cx, cy, R * 1.25) : null;
      if (bgGlow) {
        bgGlow.addColorStop(0, c.mix(c.pal.bg, c.col('cold'), 0.22));
        bgGlow.addColorStop(0.6, c.mix(c.pal.bg, c.col('cold'), 0.07));
        bgGlow.addColorStop(1, 'rgba(0,0,0,0)');
        g.globalAlpha = 0.85 * kIn; g.fillStyle = bgGlow;
        g.beginPath(); g.arc(cx, cy, R * 1.25, 0, c.TAU); g.fill();
      }

      g.strokeStyle = c.col('cold'); g.lineWidth = 1.4;
      [0.56, 0.86, 1.06].forEach((fr, ri) => {
        g.save(); g.translate(cx, cy); g.rotate(c.f * (ri % 2 ? -0.005 : 0.004) + ri);
        g.globalAlpha = (ri === 0 ? 0.34 : 0.18) * kIn;
        if (ri === 1) g.setLineDash([8, 10]);
        g.beginPath(); g.arc(0, 0, R * fr, 0, c.TAU); g.stroke();
        g.restore();
      });
      g.globalAlpha = 0.14 * kIn; g.setLineDash([]);
      g.beginPath();
      g.moveTo(cx - R * 1.12, cy); g.lineTo(cx + R * 1.12, cy);
      g.moveTo(cx, cy - R * 1.12); g.lineTo(cx, cy + R * 1.12);
      g.stroke();

      // tia quét X-ray chạy mượt trong vùng cutaway
      const scanY = stageTop + ((c.u * 1.55) % 1) * stageH;
      const sg = g.createLinearGradient ? g.createLinearGradient(0, scanY - 46, 0, scanY + 4) : null;
      if (sg) {
        sg.addColorStop(0, 'rgba(0,0,0,0)'); sg.addColorStop(1, c.col('cold'));
        g.globalAlpha = 0.12 * kIn; g.fillStyle = sg; g.fillRect(c.A.x0 + 16, scanY - 46, stageW - 32, 46);
      }
      g.globalAlpha = 0.36 * kIn; g.fillStyle = c.col('cold'); g.fillRect(c.A.x0 + 16, scanY, stageW - 32, 1.5);
      g.restore();

      // lớp vỏ ngoài X-ray (shell_icon mờ + khung ống kính cutaway)
      if (P.shell_icon) {
        c.enter(c.k(2, 10), [cx - R, cy - R, R * 2, R * 2], () => {
          c.icon(P.shell_icon, { x: cx, y: cy + bob(c, 1, 4), s: R * 0.94, role: P.shell_role || 'cold', alpha: 0.24, plain: true });
        }, 'pop');
        g.save(); g.strokeStyle = c.col('cold'); g.globalAlpha = 0.42 * kIn; g.lineWidth = 2; g.setLineDash([12, 8]);
        g.beginPath(); g.arc(cx, cy, R * 0.56, 0, c.TAU); g.stroke(); g.restore();
      }

      // nhịp đập của lõi (pulse_rate BPM hoặc nhịp thở mềm tất định)
      const env = bpm > 0 ? lubdub((((c.t % (60 / bpm)) + (60 / bpm)) % (60 / bpm))) : (0.5 + 0.5 * Math.sin(c.f * 0.15)) * 0.65;
      const coreRole = P.role || 'hot', coreS = R * (P.shell_icon ? 0.44 : 0.54);

      // quầng phát sáng lõi + sóng nhịp lan tỏa
      g.save();
      const cg = g.createRadialGradient ? g.createRadialGradient(cx, cy, coreS * 0.15, cx, cy, coreS * (1.45 + 0.35 * env)) : null;
      if (cg) {
        cg.addColorStop(0, c.col(coreRole)); cg.addColorStop(0.5, c.mix(c.pal.bg, c.col(coreRole), 0.35)); cg.addColorStop(1, 'rgba(0,0,0,0)');
        g.globalAlpha = (0.32 + 0.2 * env) * kIn; g.fillStyle = cg;
        g.beginPath(); g.arc(cx, cy, coreS * (1.45 + 0.35 * env), 0, c.TAU); g.fill();
      }
      if (env > 0.15) {
        g.strokeStyle = c.col(coreRole); g.lineWidth = 2.2; g.globalAlpha = 0.42 * (1 - env * 0.5) * kIn;
        g.beginPath(); g.arc(cx, cy, coreS * (1.05 + (1 - env) * 0.48), 0, c.TAU); g.stroke();
      }
      g.restore();

      // lõi chính (core_icon)
      c.enter(c.k(4, 10), [cx - coreS, cy - coreS, coreS * 2, coreS * 2], () => {
        c.icon(P.core_icon || 'heart', { x: cx, y: cy, s: coreS * (1 + 0.11 * env), role: coreRole, p: 0.6 + 0.25 * env });
      }, 'pop');

      // dòng chảy hạt tất định theo đường cong Bézier bậc 2 (flow_particles)
      const mapPt = (pt) => {
        const px = num(pt && pt[0]), py = num(pt && pt[1]);
        if (Math.abs(px) <= 1.25 && Math.abs(py) <= 1.25) {
          if (px < 0 || py < 0) return [cx + px * R, cy + py * R];
          return [c.A.x0 + px * stageW, stageTop + py * stageH];
        }
        return [c.clamp(px, c.A.x0, c.A.x1), c.clamp(py, stageTop, stageBot)];
      };
      const quadAt = (p0, p1, p2, t) => {
        const mt = 1 - t;
        return [mt * mt * p0[0] + 2 * mt * t * p1[0] + t * t * p2[0], mt * mt * p0[1] + 2 * mt * t * p1[1] + t * t * p2[1]];
      };
      rawFlows.forEach((fl, fi) => {
        if (!fl || !fl.from || !fl.to) return;
        const p0 = mapPt(fl.from), p2 = mapPt(fl.to);
        let p1;
        if (fl.via) p1 = mapPt(fl.via);
        else {
          const mx = (p0[0] + p2[0]) * 0.5, my = (p0[1] + p2[1]) * 0.5;
          const dx = p2[0] - p0[0], dy = p2[1] - p0[1], sgn = fi % 2 ? -1 : 1;
          p1 = [mx - dy * 0.2 * sgn, my + dx * 0.2 * sgn];
        }
        const fRole = fl.role || fl.color_role || 'accent', fCol = c.col(fRole);
        const count = Math.max(2, Math.min(24, Math.round(num(fl.count, 8))));
        const speed = Math.max(0.1, num(fl.speed, 0.6));
        const kf = c.EASE.out(c.k(6 + fi * 4, 10));

        // ống dẫn Bézier nét đứt mờ
        g.save(); g.strokeStyle = fCol; g.lineWidth = 2.2; g.globalAlpha = 0.26 * kf; g.setLineDash([6, 8]);
        g.beginPath(); g.moveTo(p0[0], p0[1]); g.quadraticCurveTo(p1[0], p1[1], p2[0], p2[1]); g.stroke();
        g.restore();

        // các hạt năng lượng/máu/xung chạy mượt kèm vệt sáng đuôi
        g.save();
        for (let i = 0; i < count; i++) {
          const s = ((c.t * speed + i / count + fi * 0.17) % 1 + 1) % 1;
          const edgeFade = Math.min(1, s * 6) * Math.min(1, (1 - s) * 6) * kf;
          if (edgeFade <= 0.02) continue;
          for (let tr = 4; tr >= 1; tr--) {
            const ts = s - tr * 0.024; if (ts <= 0) continue;
            const [tx, ty] = quadAt(p0, p1, p2, ts);
            g.fillStyle = fCol; g.globalAlpha = edgeFade * (0.36 - tr * 0.07);
            g.beginPath(); g.arc(tx, ty, 6.2 - tr * 0.9, 0, c.TAU); g.fill();
          }
          const [hx, hy] = quadAt(p0, p1, p2, s);
          g.fillStyle = fCol; g.globalAlpha = edgeFade * 0.26;
          g.beginPath(); g.arc(hx, hy, 15, 0, c.TAU); g.fill();
          g.globalAlpha = edgeFade * 0.96;
          g.beginPath(); g.arc(hx, hy, 6.4, 0, c.TAU); g.fill();
          g.fillStyle = c.col('ink'); g.globalAlpha = edgeFade * 0.85;
          g.beginPath(); g.arc(hx, hy, 2.6, 0, c.TAU); g.fill();
        }
        g.restore();
      });

      // cụm số liệu telemetry tối giản ở mép dưới Zone B (cách ly hoàn toàn khỏi Zone C)
      if (hasTel) {
        const tx = c.A.x0 + 8, tw = stageW - 16, ty = c.A.bottom - telH - 12, kt = c.EASE.out(c.k(10, 10));
        g.save(); g.globalAlpha = 0.9 * kt;
        g.fillStyle = c.mix(c.pal.bg, '#121620', 0.92);
        g.beginPath(); g.roundRect(tx, ty, tw, telH, 12); g.fill();
        g.strokeStyle = c.col('dim'); g.globalAlpha = 0.45 * kt; g.lineWidth = 1.5; g.stroke();
        g.fillStyle = c.col(coreRole); g.globalAlpha = 0.95 * kt;
        g.fillRect(tx + 1, ty + 14, 5, telH - 28);
        g.restore();
        const midY = ty + telH * 0.5;
        if (P.callout_num && P.callout_label) {
          const numMaxW = tw * 0.40, lblMaxW = tw * 0.50;
          const nf = fitText(c, String(P.callout_num), tx + 28, [50, 42, 34], { font: 'mono', align: 'left', weight: 800, maxW: numMaxW, maxH: telH - 22 });
          const lf = fitText(c, String(P.callout_label), tx + tw - 24, [34, 28, 24], { align: 'right', weight: 700, maxW: lblMaxW, maxH: telH - 22 });
          c.text(String(P.callout_num), tx + 28, midY - (nf.b.y0 + nf.b.y1) / 2, { size: nf.b.size || nf.size, font: 'mono', role: coreRole, align: 'left', weight: 800, maxW: numMaxW, k: kt });
          c.text(String(P.callout_label), tx + tw - 24, midY - (lf.b.y0 + lf.b.y1) / 2, { size: lf.b.size || lf.size, role: 'ink', align: 'right', weight: 700, maxW: lblMaxW, k: c.k(14, 9) });
        } else {
          const single = String(P.callout_num || P.callout_label);
          const sf = fitText(c, single, c.A.cx, [46, 38, 30], { font: P.callout_num ? 'mono' : undefined, weight: 800, maxW: tw - 48, maxH: telH - 22 });
          c.text(single, c.A.cx, midY - (sf.b.y0 + sf.b.y1) / 2, { size: sf.b.size || sf.size, font: P.callout_num ? 'mono' : undefined, role: P.callout_num ? coreRole : 'ink', weight: 800, maxW: tw - 48, k: kt });
        }
      }
    },
  };
}

// ---- PHẦN T5: invisible_fx (2D) — hiện khí/nhiệt/âm thanh/dòng chảy/lực bằng hình trong suốt viền mực + mũi tên accent
export function invisible_fx(c0, P) {
  const kind = String(P.kind || 'air').toLowerCase();
  const dir = String(P.dir || 'right').toLowerCase();
  const N = c0.N;
  return {
    cues: [{ f: 4, name: 'whoosh' }, { f: Math.round(N * 0.55), name: 'tick' }],
    texts: names(P.kicker, P.title, P.label, P.caption),
    draw(c) {
      const { g } = c;
      const yb = drawHeader(c, P, c.k(1, 10));
      const midY = (c.A.cy !== undefined ? c.A.cy : (c.A.top + c.A.bottom) * 0.50);
      const cx = c.A.cx, cy = Math.max(yb + 250, Math.round(midY + 10));
      const t = c.f / Math.max(1, c.FPS || 30);
      // Vật chính 2D (nếu có)
      if (P.icon) c.icon(P.icon, { x: cx, y: cy, s: 220, p: c.k(2, 12) });
      // Bong bóng / luồng trong suốt có viền mực
      g.save();
      const tint = kind === 'heat' ? 'rgba(255,122,69,0.24)' : (kind === 'sound' ? 'rgba(159,180,255,0.24)' : 'rgba(138,216,255,0.24)');
      const r = 220 + Math.sin(t * 1.8) * 6;
      g.fillStyle = tint;
      g.strokeStyle = c.col('ink');
      g.lineWidth = 5;
      g.beginPath(); g.arc(cx, cy, r, 0, Math.PI * 2); g.fill(); g.stroke();
      // 3 mũi tên dày viền mực màu accent chỉ hướng chuyển động
      const sgn = dir === 'left' ? -1 : 1;
      for (let i = -1; i <= 1; i++) {
        const ph = (t * 0.75 + (i + 1) * 0.33) % 1;
        const ax = cx + sgn * (-170 + ph * 340);
        const ay = cy + i * 78;
        g.save();
        g.translate(ax, ay);
        if (sgn < 0) g.scale(-1, 1);
        g.fillStyle = c.col('accent');
        g.strokeStyle = '#0D121D';
        g.lineWidth = 4;
        g.beginPath();
        g.moveTo(-44, -12); g.lineTo(12, -12); g.lineTo(12, -26);
        g.lineTo(48, 0); g.lineTo(12, 26); g.lineTo(12, 12); g.lineTo(-44, 12);
        g.closePath(); g.fill(); g.stroke();
        g.restore();
      }
      g.restore();
      if (P.label) c.text(P.label, cx, cy + r + 58, { size: 42, role: 'accent', k: c.k(6, 10), weight: 800 });
    },
  };
}

// ---- PHẦN G1: geo_map (2D) — bản đồ địa lý d3-geo (ISC) + Natural Earth 110m (Public Domain)
export function geo_map(c0, P) {
  const pins = Array.isArray(P.pins) ? P.pins : [];
  const N = c0.N;
  const cues = pins.map((p, i) => ({ f: p.u !== undefined ? Math.round(Number(p.u) * N) : Math.min(N - 2, 6 + i * 10), name: 'pop' }));
  if (!cues.length) cues.push({ f: 4, name: 'whoosh' });
  return {
    cues,
    texts: names(P.kicker, P.title, ...pins.map((p) => p && p.label)),
    draw(c) {
      drawHeader(c, P, c.k(1, 10));
      drawGeoMap(c, P);
    },
  };
}
