// Nhãn và lớp thông tin bám vật — tách từ stage.js (PHẦN F2), chạy đúng một lần lúc dựng cảnh.
import * as CIN from '../../cinema.js';

// Đặt nhãn, vector, thước theo vật neo
export function makeLabelPlacer({ byIdItem, posOf, valueAt, BASE, fallOf, FPS, TK, ctx, boxNoFx, _lb, _lv, P }) {
  const placeLabel = (it, o, f, env = {}) => {
    const tgt = it.p.of && byIdItem[it.p.of];
    const ao = it.p.anchor_offset || [0, 0, 0];
    const a = tgt ? posOf(tgt, f) : (() => { const v = valueAt(it.keys, 'at', f); return [v[0], v[1] + BASE, v[2]]; })();
    const anc = [a[0] + ao[0], a[1] + ao[1], a[2] + ao[2]];
    if (o.kind === 'vector') {
      // drag_of: độ dài = (v/v_t)² — lực cản tăng theo bình phương vận tốc, bằng trọng lực (1) khi đạt vận tốc cuối
      const dg = it.p.drag_of && byIdItem[it.p.drag_of] && fallOf(byIdItem[it.p.drag_of]);
      if (dg) { const v = f <= dg.f0 ? 0 : f >= dg.fLand ? 0 : CIN.fallSpeed((f - dg.f0) / FPS, dg.vt, dg.g); o.set.value(Number.isFinite(dg.vt) ? (v / dg.vt) ** 2 : 0); }
      o.place(anc); return;
    }
    // số đo sống: readout {of, unit mph|kmh|ms, prefix, dec, line} — vận tốc rơi đọc từ mô hình (cùng mô hình máy dùng để vẽ)
    const rd = it.p.readout;
    if (rd && o.setLine && byIdItem[rd.of]) {
      const fc = fallOf(byIdItem[rd.of]);
      let v = 0;
      if (fc && f > fc.f0) v = f >= fc.fLand ? 0 : CIN.fallSpeed((f - fc.f0) / FPS, fc.vt, fc.g);
      const k2 = { mph: 2.23694, kmh: 3.6, ms: 1 }[rd.unit || 'mph'] ?? 1, un = { mph: 'mph', kmh: 'km/h', ms: 'm/s' }[rd.unit || 'mph'] || rd.unit;
      o.setLine(rd.line ?? 0, `${rd.prefix ?? ''}${(v * k2).toFixed(rd.dec ?? 0)} ${un}`);
    }
    let off = (env.F !== undefined && TK.length ? valueAt(it.keysR, 'offset', env.F, 'fr') : valueAt(it.keys, 'offset', f)) || [0.35, 0.3, 0], k = 1;
    if (it.p.screen !== false && env.cam) {
      // chữ ánh sáng giữ CỠ TRÊN MÀN HÌNH (mặc định 2.6% chiều cao khung); offset tính theo trục MÀN HÌNH (phải/lên/sâu của
      // máy) và co theo cùng tỉ lệ; nhãn sắp tràn mép phải → tự lật sang trái (chữ canh phải tại điểm dẫn).
      const c = env.cam.pos, lk = env.cam.look;
      const fw = [lk[0] - c[0], lk[1] - c[1], lk[2] - c[2]], fl = Math.hypot(...fw) || 1; fw.forEach((v, i) => { fw[i] = v / fl; });
      let rt = [fw[2] * 0 - fw[1] * 0, 0, 0]; rt = [-fw[2], 0, fw[0]]; const rl = Math.hypot(...rt) || 1; rt = rt.map((v) => v / rl);
      const up = [rt[1] * fw[2] - rt[2] * fw[1], rt[2] * fw[0] - rt[0] * fw[2], rt[0] * fw[1] - rt[1] * fw[0]];
      const rel = [anc[0] - c[0], anc[1] - c[1], anc[2] - c[2]], dz = Math.max(0.05, rel[0] * fw[0] + rel[1] * fw[1] + rel[2] * fw[2]);
      const tanV = Math.tan(((env.cam.fov || 38) * Math.PI / 180) / 2), tanH = tanV * (ctx.job.width || 1080) / (ctx.job.height || 1920);
      k = (2 * dz * tanV * (it.p.screen ?? 0.031)) / (it.p.size ?? 0.12);   // vòng 25b: chữ to hơn (2.6% → 3.1% khung)
      const xN = (rel[0] * rt[0] + rel[1] * rt[1] + rel[2] * rt[2]) / (dz * tanH);
      let ox = off[0];
      // vòng 26 (khán giả: "pea size" chỉ còn "size", "golf ball size" còn "ll size"): chữ bắt đầu NGOÀI mép vật neo —
      // vật lớn dần (grow) không che nhãn của chính nó; `clear: false` tắt
      if (tgt && tgt.o.g && it.p.clear !== false) {
        tgt.o.g.updateMatrixWorld(true); boxNoFx(tgt.o.g, _lb);
        if (!_lb.isEmpty()) { _lb.getSize(_lv); const r = Math.max(_lv.x, _lv.y, _lv.z) / 2; ox = Math.sign(ox || 1) * Math.max(Math.abs(ox), (r * 1.15) / k); }
      }
      const wN = (Math.abs(ox) * k + (o.width || 0) * k) / (dz * tanH);
      const tw = P.twin, twA = new Set(tw ? tw.a || [] : []), twB = new Set(tw ? tw.b || [] : []);
      const inA = tw && (twA.has(it.id) || (it.p.of && twA.has(it.p.of))), inB = tw && (twB.has(it.id) || (it.p.of && twB.has(it.p.of)));
      const seamX = (inA || inB) && tw ? ((tw.seam && tw.seam.length ? tw.seam[tw.seam.length - 1].x : tw.x) ?? 0.5) : null;
      const minXN = inB && seamX !== null ? seamX * 2 - 1 + 0.05 : -0.92;
      const maxXN = inA && seamX !== null ? seamX * 2 - 1 - 0.05 : 0.92;
      let shift = null;
      // vòng 29 (C08 lava/tungsten: hai dây dẫn vắt chéo thành chữ X): `side: "up"` = nhãn thẳng đứng trên vật, chữ canh
      // giữa, dây dẫn dọc — hai vật cạnh nhau không bao giờ chéo dây; offset x âm = nhãn bên trái → chữ CANH PHẢI tại điểm
      // dẫn (trước đây chữ vẫn chạy sang phải, đè lên vật bên cạnh); `side: "right"` khoá không tự lật.
      const center = it.p.side === 'up' || it.p.side === 'center';
      if (center) { ox = 0; shift = [0, 1, 2].map((q) => -0.5 * rt[q] + up[q] * (0.9 * (it.p.size ?? 0.12)) / (o.width || 1)); }
      else if (it.p.side === 'left' || (it.p.side !== 'right' && (ox < 0 || (ox > 0 && xN + wN > maxXN && xN - wN >= minXN)))) { ox = -Math.abs(ox); shift = rt.map((v) => -v); }
      const ow = [0, 1, 2].map((q) => (rt[q] * ox + up[q] * off[1] + fw[q] * (off[2] || 0)) * k);
      // kẹp cả khối chữ trong khung (và trong nửa scissor của twin) — không còn nhãn cụt ở mép hay đường nối twin
      const yN = (rel[0] * up[0] + rel[1] * up[1] + rel[2] * up[2]) / (dz * tanV);
      // vòng 26 (khán giả hail-r2 F4): neo ra ngoài khung / sau máy → nhãn mờ dần rồi ẩn, KHÔNG kẹp vào mép (dây chỉ ra ngoài)
      if (o.set && o.set.opacity) {
        const dzRaw = rel[0] * fw[0] + rel[1] * fw[1] + rel[2] * fw[2];
        const outN = dzRaw <= 0.05 ? 1 : Math.max(Math.abs(xN) - 1, Math.abs(yN) - 1, 0);
        const base = (env.F !== undefined && TK.length ? valueAt(it.keysR, 'opacity', env.F, 'fr') : valueAt(it.keys, 'opacity', f)) ?? it.p.opacity ?? 1;
        o.set.opacity(base * Math.max(0, Math.min(1, 1 - outN / 0.15)));
      }
      const txN = (Math.abs(ox) * k) / (dz * tanH), twN = ((o.width || 0) * k) / (dz * tanH);
      const [x0, x1] = center ? [xN - twN / 2, xN + twN / 2] : shift ? [xN - txN - twN, xN - txN] : [xN + txN, xN + txN + twN];
      const hN = ((it.p.size ?? 0.12) * k) / (dz * tanV), nL = Math.max(1, (it.p.lines || [0]).length);
      const yTop = yN + (off[1] * k) / (dz * tanV) + hN / 2, yBot = yTop - hN * (1 + 1.15 * (nL - 1));
      const dxN = x1 > maxXN ? maxXN - x1 : x0 < minXN ? minXN - x0 : 0, dyN = yTop > 0.86 ? 0.86 - yTop : yBot < -0.86 ? -0.86 - yBot : 0;
      for (let q = 0; q < 3; q++) ow[q] += rt[q] * dxN * dz * tanH + up[q] * dyN * dz * tanV;
      o.place(anc, [anc[0] + ow[0], anc[1] + ow[1], anc[2] + ow[2]], k, shift);
      return;
    }
    o.place(anc, [anc[0] + off[0], anc[1] + off[1], anc[2] + off[2]], k);
  };
  return { placeLabel };
}
