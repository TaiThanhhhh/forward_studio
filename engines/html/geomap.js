// PHẦN G1 — Bộ vẽ bản đồ địa lý (`geo_map`) 100% offline dùng d3-geo (ISC) + Natural Earth 110m (Public Domain).
// Nền tối theo bảng màu kênh, đường biên mảnh, KHÔNG nhãn mặc định — chỉ gắn nhãn tiếng Anh cho nơi lời đọc nhắc.
// Hỗ trợ zoom quả cầu → vùng (orthographic → mercator mượt), đường đi phát sáng vẽ dần khớp mốc từ, ghim radar, bộ đếm khoảng cách/thời gian.
import {
  geoOrthographic,
  geoMercator,
  geoPath,
  geoGraticule10,
  geoInterpolate,
  geoDistance,
} from '../../vendor/geo/d3-geo.esm.js';

const EARTH_R_KM = 6371;
const clamp01 = (v) => Math.max(0, Math.min(1, Number(v) || 0));

function projectPoint(lonLat, projO, projM, blend) {
  const po = projO(lonLat);
  const pm = projM(lonLat);
  if (blend <= 0.001) return po;
  if (blend >= 0.999) return pm;
  if (!po) return pm;
  if (!pm) return po;
  return [po[0] + (pm[0] - po[0]) * blend, po[1] + (pm[1] - po[1]) * blend];
}

export function drawGeoMap(c, P) {
  const { g, W, H, A } = c;
  const t = c.f / Math.max(1, c.N - 1);
  const ease = (c.EASE && c.EASE.smooth) || ((x) => x * x * (3 - 2 * x));
  const u = ease(clamp01(t));

  const cx = A.cx;
  const cy = (A.top + A.bottom) * 0.5 + 12;
  const mapR = Math.min(W * 0.42, (A.bottom - A.top) * 0.36);

  const centerFrom = Array.isArray(P.center_from) ? P.center_from : (Array.isArray(P.center) ? P.center : [0, 20]);
  const centerTo = Array.isArray(P.center_to) ? P.center_to : (Array.isArray(P.center) ? P.center : centerFrom);
  const lon = centerFrom[0] + (centerTo[0] - centerFrom[0]) * u;
  const lat = centerFrom[1] + (centerTo[1] - centerFrom[1]) * u;

  const mode = String(P.projection || 'morph').toLowerCase();
  const blend = mode === 'globe' ? 0 : (mode === 'mercator' ? 1 : ease(clamp01((t - 0.12) / 0.55)));
  const scaleFrom = Number(P.scale_from || mapR);
  const scaleTo = Number(P.scale_to || (mode === 'globe' ? mapR * 1.15 : mapR * 2.1));
  const curScale = scaleFrom + (scaleTo - scaleFrom) * u;

  const projO = geoOrthographic()
    .scale(curScale)
    .translate([cx, cy])
    .rotate([-lon, -lat, 0])
    .clipAngle(90);

  const projM = geoMercator()
    .scale(curScale * 0.62)
    .center([lon, lat])
    .translate([cx, cy]);

  const activeProj = blend < 0.5 ? projO : projM;
  const pathGen = geoPath(activeProj, g);

  const countries = (c.job && c.job.geo_countries) || { type: 'FeatureCollection', features: [] };
  const highlightSet = new Set((P.highlight || []).map((s) => String(s).toLowerCase()));

  // Khung bản đồ tối theo bảng màu kênh (không tràn safe zone)
  const boxX = 64, boxY = Math.max(A.top + 36, 250), boxW = W - 128, boxH = Math.min(A.bottom - boxY - 24, 960);
  g.save();
  g.beginPath();
  if (g.roundRect) g.roundRect(boxX, boxY, boxW, boxH, 24);
  else g.rect(boxX, boxY, boxW, boxH);
  g.clip();

  // Nền đại dương tối + lưới kinh vĩ độ mảnh
  g.fillStyle = '#0B111E';
  g.fillRect(boxX, boxY, boxW, boxH);

  if (blend < 0.5) {
    g.fillStyle = '#0E1729';
    g.strokeStyle = 'rgba(159,180,255,0.28)';
    g.lineWidth = 2;
    g.beginPath();
    pathGen({ type: 'Sphere' });
    g.fill();
    g.stroke();
  }

  g.strokeStyle = 'rgba(159,180,255,0.12)';
  g.lineWidth = 1;
  g.beginPath();
  pathGen(geoGraticule10());
  g.stroke();

  // Các quốc gia từ Natural Earth 110m (nền tối, đường biên mảnh, chỉ highlight khi chỉ định)
  for (const feat of countries.features || []) {
    const nm = String((feat.properties && feat.properties.name) || '').toLowerCase();
    const iso = String((feat.properties && feat.properties.iso2) || '').toLowerCase();
    const isHi = highlightSet.has(nm) || highlightSet.has(iso);
    g.beginPath();
    pathGen(feat);
    g.fillStyle = isHi ? '#2B3B58' : '#1B2435';
    g.fill();
    g.strokeStyle = isHi ? '#F2A33A' : 'rgba(159,180,255,0.28)';
    g.lineWidth = isHi ? 2.2 : 1.0;
    g.stroke();
  }

  // Tuyến đường phát sáng vẽ dần (dash/progress khớp mốc từ u0..u1)
  const routes = Array.isArray(P.routes) ? P.routes : (P.route ? [P.route] : []);
  let totalDistKm = 0;
  let shownDistKm = 0;
  for (const rt of routes) {
    if (!rt || !Array.isArray(rt.from) || !Array.isArray(rt.to)) continue;
    const u0 = Number(rt.u0 ?? 0.10);
    const u1 = Number(rt.u1 ?? 0.85);
    const prog = ease(clamp01((t - u0) / Math.max(0.05, u1 - u0)));
    const dKm = geoDistance(rt.from, rt.to) * EARTH_R_KM;
    totalDistKm += dKm;
    shownDistKm += dKm * prog;

    const interp = geoInterpolate(rt.from, rt.to);
    const steps = 48;
    const pts = [];
    for (let s = 0; s <= steps; s++) {
      const f = (s / steps) * prog;
      const pt = projectPoint(interp(f), projO, projM, blend);
      if (pt) pts.push(pt);
    }
    if (pts.length >= 2) {
      // Quầng sáng tuyến đường + nét chính màu accent #F2A33A
      g.save();
      g.strokeStyle = rt.color || '#F2A33A';
      g.lineCap = 'round';
      g.lineJoin = 'round';
      g.globalAlpha = 0.28;
      g.lineWidth = 14;
      g.beginPath();
      pts.forEach((p, i) => (i === 0 ? g.moveTo(p[0], p[1]) : g.lineTo(p[0], p[1])));
      g.stroke();

      g.globalAlpha = 1.0;
      g.lineWidth = 5;
      g.setLineDash([14, 6]);
      g.lineDashOffset = -c.f * 2.2;
      g.beginPath();
      pts.forEach((p, i) => (i === 0 ? g.moveTo(p[0], p[1]) : g.lineTo(p[0], p[1])));
      g.stroke();
      g.restore();
    }
  }

  // Ghim có sóng radar + nhãn tiếng Anh CHỈ cho nơi lời đọc nhắc (không tràn vùng an toàn)
  const pins = Array.isArray(P.pins) ? P.pins : [];
  const labelBoxes = [];
  for (let pi = 0; pi < pins.length; pi++) {
    const pin = pins[pi];
    if (!pin || !Array.isArray(pin.at)) continue;
    const pu = Number(pin.u ?? 0.0);
    if (t < pu) continue;
    const pt = projectPoint(pin.at, projO, projM, blend);
    if (!pt) continue;
    const px = pt[0], py = pt[1];
    const pulse = ((c.f * 0.05 + pi * 0.35) % 1);
    const col = pin.color || '#F2A33A';

    g.save();
    // Sóng radar toả tròn
    g.strokeStyle = col;
    g.lineWidth = 3;
    g.globalAlpha = (1 - pulse) * 0.78;
    g.beginPath();
    g.arc(px, py, 12 + pulse * 44, 0, Math.PI * 2);
    g.stroke();

    // Tâm ghim
    g.globalAlpha = 1;
    g.fillStyle = col;
    g.beginPath();
    g.arc(px, py, 9, 0, Math.PI * 2);
    g.fill();
    g.strokeStyle = '#0B111E';
    g.lineWidth = 3;
    g.stroke();

    if (pin.label) {
      const lbl = String(pin.label).slice(0, 26);
      g.font = '700 30px Inter, sans-serif';
      const mt = g.measureText ? g.measureText(lbl) : null;
      const tw = (mt && typeof mt.width === 'number') ? mt.width : lbl.length * 16;
      const bw = tw + 26, bh = 44;
      let lx = Math.max(boxX + 14, Math.min(boxX + boxW - bw - 14, px - bw * 0.5));
      let ly = Math.max(boxY + 14, Math.min(boxY + boxH - bh - 14, py - bh - 16));
      for (const ob of labelBoxes) {
        if (Math.abs(lx - ob[0]) < bw * 0.85 && Math.abs(ly - ob[1]) < bh + 8) {
          ly = Math.min(boxY + boxH - bh - 14, ob[1] + bh + 10);
        }
      }
      labelBoxes.push([lx, ly]);
      g.fillStyle = 'rgba(11,17,30,0.88)';
      g.strokeStyle = col;
      g.lineWidth = 2;
      g.beginPath();
      if (g.roundRect) g.roundRect(lx, ly, bw, bh, 10);
      else g.rect(lx, ly, bw, bh);
      g.fill();
      g.stroke();
      g.fillStyle = '#F2F4F8';
      g.textAlign = 'center';
      g.textBaseline = 'middle';
      g.fillText(lbl, lx + bw * 0.5, ly + bh * 0.5 + 1);
    }
    g.restore();
  }

  // Bộ đếm khoảng cách / thời gian gọn ở góc dưới-trái trong khung bản đồ (trên Zone C)
  const wantCounter = P.counter !== false && (totalDistKm > 0 || P.counter);
  if (wantCounter) {
    const cnt = typeof P.counter === 'object' ? P.counter : {};
    const unit = String(cnt.unit || 'km');
    const val = cnt.to !== undefined
      ? (Number(cnt.from || 0) + (Number(cnt.to) - Number(cnt.from || 0)) * u)
      : (unit === 'mi' ? shownDistKm * 0.621371 : shownDistKm);
    const txt = `${Math.round(val).toLocaleString('en-US')} ${unit}`;
    const cw = Math.max(210, txt.length * 24 + 44);
    const ch = 64;
    const cx0 = boxX + 20;
    const cy0 = boxY + boxH - ch - 20;
    g.save();
    g.fillStyle = 'rgba(11,17,30,0.92)';
    g.strokeStyle = '#F2A33A';
    g.lineWidth = 2.5;
    g.beginPath();
    if (g.roundRect) g.roundRect(cx0, cy0, cw, ch, 14);
    else g.rect(cx0, cy0, cw, ch);
    g.fill();
    g.stroke();
    g.fillStyle = '#F2A33A';
    g.font = '800 36px Inter, sans-serif';
    g.textAlign = 'center';
    g.textBaseline = 'middle';
    g.fillText(txt, cx0 + cw * 0.5, cy0 + ch * 0.5 + 1);
    g.restore();
  }

  g.restore();

  // Viền khung mảnh tinh tế
  g.save();
  g.strokeStyle = 'rgba(159,180,255,0.28)';
  g.lineWidth = 2;
  g.beginPath();
  if (g.roundRect) g.roundRect(boxX, boxY, boxW, boxH, 24);
  else g.rect(boxX, boxY, boxW, boxH);
  g.stroke();
  g.restore();
}
