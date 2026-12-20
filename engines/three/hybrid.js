// WP-X — Hybrid 2D ↔ 3D cho engine three.js (Vòng 10).
// 1. 2D trong 3D (`card2d`): vẽ icon / rig2d (`rig:<loài>`) / chữ bằng bút Canvas 2D + hậu kỳ look 2D (pixel/halftone/
//    cutout/…) vào CanvasTexture cập nhật mỗi frame, đặt trên mặt phẳng/tấm giấy có độ dày (`thickness`) trong không gian
//    3D (nhận ánh sáng, bóng, DOF, billboard tuỳ chọn). Hỗ trợ multiplane cắt giấy (`layers`) & HD-2D (sprite pixel trong
//    thế giới 3D).
// 2. 2D bám 3D (`overlay2d`): lớp Canvas 2D trong suốt ghép trước/sau khung 3D trong CÙNG trang; nhãn/mũi tên có `of` bám
//    vị trí chiếu màn hình của prop 3D từng frame; ghi `textBoxes()` cho QA OCR.
// 3. Hậu kỳ 3D theo look 2D (`world.look3d.post`: `pixel`, `halftone`, `misregister`, `paper`, `silhouette`, `posterize`)
//    tái dùng `makePost2D` của `engines/html/post2d.js`.
// Mọi thứ tất định theo frame f — không Math.random, không thời gian thực.

import { ICONS, iconFor, partsIcon } from '../html/icons.js';
import { rigPrims, isRig } from '../html/rig2d.js';
import { makePost2D } from '../html/post2d.js';
import * as MO from '../../lib/motion/motion.js';

const hexRgb = (h) => {
  const s = String(h || '#ffffff').replace('#', '');
  if (s.length === 3) return [0, 1, 2].map((i) => parseInt(s[i] + s[i], 16));
  return [0, 2, 4].map((i) => parseInt(s.slice(i, i + 2), 16) || 0);
};
const mixHex = (a, b, t) => {
  const A = hexRgb(a), B = hexRgb(b);
  return '#' + A.map((v, i) => Math.round(v + (B[i] - v) * t).toString(16).padStart(2, '0')).join('');
};
const hash = (a, b = 0) => {
  let h = (Math.imul(a | 0, 374761393) + Math.imul(b | 0, 668265263)) | 0;
  h = Math.imul(h ^ (h >>> 13), 1274126177); h ^= h >>> 16;
  return (h >>> 0) / 4294967296;
};
const strSeed = (s) => {
  let h = 2166136261;
  for (const ch of String(s || '')) h = Math.imul(h ^ ch.charCodeAt(0), 16777619);
  return h | 0;
};

/** Bảng màu 2D từ world của job three.js để card2d/overlay2d cùng tông với cảnh 3D. */
export function paletteFromWorld(world = {}) {
  const c = world.colors || {};
  return {
    bg: '#000000',
    ink: c.white || c.label || '#F4F1EA',
    a: c.danger || '#FF4D3D',
    b: c.water || '#3CA4F0',
    c: c.accent || '#FFD23F',
    d: c.orange || '#FF9A3D',
    dim: c.grey || '#8E8E93',
  };
}

function drawPrims2d(g, prims, { x, y, s, pal, look = 'flat', cutEdge = false, seed = 1 }) {
  const col = (role) => {
    if (!role) return pal.ink;
    if (String(role)[0] === '#') return role;
    const map = { hot: pal.a, cold: pal.b, accent: pal.c, ink: pal.ink, dim: pal.dim, bg: pal.bg, skin: pal.skin || '#c98d66', hair: pal.hair || '#3a2a22' };
    return map[role] || pal.ink;
  };
  g.save();
  g.lineJoin = 'round'; g.lineCap = 'round';
  const isSil = look === 'silhouette';
  const isCut = look === 'cutout' || cutEdge;
  const strokeW = look === 'comic' ? 7 : look === 'halftone' ? 5 : look === 'lineart' ? 4 : 3.5;

  const trace = (p) => {
    const path = new Path2D();
    if (p.k === 'circle') {
      path.ellipse(x + (p.x || 0) * s, y + (p.y || 0) * s, Math.abs((p.rx ?? p.r ?? 0.5) * s),
        Math.abs((p.ry ?? p.r ?? 0.5) * s), p.rot || 0, 0, Math.PI * 2);
    } else if (p.k === 'rect') {
      const rx = x + (p.x || 0) * s, ry = y + (p.y || 0) * s, rw = (p.w || 1) * s, rh = (p.h || 1) * s;
      path.rect(rx, ry, rw, rh);
    } else if (p.k === 'arc') {
      path.arc(x + (p.x || 0) * s, y + (p.y || 0) * s, Math.abs((p.r ?? 0.5) * s), p.a0 || 0, p.a1 || Math.PI);
    } else if (Array.isArray(p.pts) && p.pts.length) {
      p.pts.forEach((q, i) => {
        const px = x + q[0] * s, py = y + q[1] * s;
        if (i === 0) path.moveTo(px, py); else path.lineTo(px, py);
      });
      if (p.k === 'poly') path.closePath();
    }
    return path;
  };

  if (isCut) {
    g.save();
    g.strokeStyle = mixHex(pal.ink, '#ffffff', 0.7);
    g.lineWidth = Math.max(8, s * 0.06);
    for (const p of prims) if (!p.fine && p.k !== 'line') g.stroke(trace(p));
    g.restore();
  }
  for (const p of prims) {
    const pa = trace(p);
    const fill = p.k !== 'line' && p.k !== 'arc' && p.fill !== false;
    const baseCol = p.tone ? mixHex(col(p.role), '#000000', p.tone) : col(p.role);
    g.save();
    if (p.alpha !== undefined) g.globalAlpha *= p.alpha;
    if (isSil) {
      if (!p.fine) {
        g.strokeStyle = pal.ink; g.lineWidth = strokeW + 3; g.stroke(pa);
        if (fill) { g.fillStyle = '#050505'; g.fill(pa); }
      } else if (p.role === 'ink') {
        g.fillStyle = pal.ink; g.fill(pa);
      }
    } else {
      if (fill) {
        g.fillStyle = p.hole ? 'rgba(0,0,0,0)' : (look === 'lineart' ? '#000000' : baseCol);
        g.fill(pa);
      }
      if (!p.fine && (strokeW > 0 || !fill)) {
        g.strokeStyle = look === 'comic' || look === 'halftone' ? '#0e0c0a' : (fill ? mixHex(baseCol, '#000000', 0.35) : baseCol);
        g.lineWidth = (p.w || 1) * strokeW;
        g.stroke(pa);
      }
    }
    g.restore();
  }
  g.restore();
}

/**
 * Prop `card2d`: vẽ 2D động (icon | `rig:<loài>` | text | parts) vào CanvasTexture cập nhật mỗi frame.
 * Hỗ trợ: `billboard`, `two_sided`, `thickness` (tạo viền dày cắt giấy), `cut_edge`, `look` (pixel16/sprite8/cutout/halftone/comic/silhouette/flat).
 */
export function makeCard2D(ctx, p) {
  const { THREE } = ctx;
  const hg = ctx.job.hybrid_grammar && typeof ctx.job.hybrid_grammar === 'object' ? ctx.job.hybrid_grammar : null;
  const paper = (hg && hg.paper) || null;
  const w = p.w ?? 0.9, h = p.h ?? (p.draw === 'text' || p.text ? 0.45 : 0.9);
  const look = paper ? (paper.look || 'cutout') : (p.look || (ctx.job.html && ctx.job.html.look) || 'flat');
  const isPx = look === 'pixel16' || look === 'sprite8';
  const res = p.res || (isPx ? (look === 'sprite8' ? 96 : 160) : (p.face_zoom ? 768 : 512));
  const cw = Math.max(32, Math.round(res * (w / Math.max(w, h))));
  const ch = Math.max(32, Math.round(res * (h / Math.max(w, h))));
  const pal = { ...paletteFromWorld(ctx.job.world), ...(p.palette || {}) };
  const seed = strSeed(p.id || p.draw || p.icon || p.text || 'card');
  const cutEdge = paper ? (paper.cut_edge !== false) : Boolean(p.cut_edge);

  const g = ctx.group(ctx.world);
  if (typeof document === 'undefined') {
    // Môi trường Node (unit test không có DOM): vẫn dựng mesh phẳng đúng kích thước
    const geo = new THREE.PlaneGeometry(w, h);
    geo.translate(0, h / 2, 0);
    const m = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ side: THREE.DoubleSide }));
    g.add(m);
    return { g, tick: () => {}, set: {} };
  }

  const cv = document.createElement('canvas'); cv.width = cw; cv.height = ch;
  const c2 = cv.getContext('2d');
  const tex = new THREE.CanvasTexture(cv);
  tex.colorSpace = THREE.SRGBColorSpace;
  if (isPx) { tex.minFilter = tex.magFilter = THREE.NearestFilter; tex.generateMipmaps = false; }

  const side = p.two_sided === false ? THREE.FrontSide : THREE.DoubleSide;
  const isLit = paper ? (paper.lit !== false) : (p.lit !== false);
  const mat = !isLit
    ? new THREE.MeshBasicMaterial({ map: tex, transparent: true, alphaTest: 0.05, side })
    : ctx.toon('#ffffff', { map: tex, transparent: true, alphaTest: 0.05, side });
  const thick = paper ? Math.max(Number(paper.thickness || 0.025), Number(p.thickness || 0)) : Number(p.thickness || 0);
  let mesh;
  if (thick > 0.002) {
    // Tấm giấy cắt có độ dày thật: mặt trước & mặt sau cách nhau `thick`, đổ bóng & nhận đèn, không hiện khung chữ nhật viền rỗng
    const frontGeo = new THREE.PlaneGeometry(w, h);
    frontGeo.translate(0, h / 2, thick * 0.5);
    const backGeo = new THREE.PlaneGeometry(w, h);
    backGeo.translate(0, h / 2, -thick * 0.5);
    const midGeo = new THREE.PlaneGeometry(w, h);
    midGeo.translate(0, h / 2, 0);
    const edgeCol = (paper && paper.edge_color) || p.edge_color || pal.ink;
    const midMat = ctx.toon(edgeCol, { map: tex, transparent: true, alphaTest: 0.05, side });
    mesh = new THREE.Group();
    const mF = new THREE.Mesh(frontGeo, mat);
    const mM = new THREE.Mesh(midGeo, midMat);
    const mB = new THREE.Mesh(backGeo, mat);
    const wantCast = paper ? (paper.cast !== false) : (p.cast !== false);
    mF.castShadow = false; mF.receiveShadow = false;
    mM.castShadow = false; mM.receiveShadow = false;
    mB.castShadow = wantCast; mB.receiveShadow = false;
    mesh.add(mF, mM, mB);
  } else {
    const geo = new THREE.PlaneGeometry(w, h);
    geo.translate(0, h / 2, 0);
    mesh = new THREE.Mesh(geo, mat);
    mesh.castShadow = paper ? (paper.cast !== false) : (p.cast !== false);
    mesh.receiveShadow = paper ? (paper.receive !== false) : (p.receive !== false);
  }
  if (p.billboard) g.userData.billboard = true;
  g.add(mesh);

  let curText = p.text || '';
  let curAction = p.action, curExpr = p.expr;
  const drawFrame = (f) => {
    // Vòng 2 tuần 27 (story_film): `anim_step: 1` vẽ nhân vật đủ 30 khung/giây — vẽ bước 2 (15 khung) trong khi máy quay
    // chạy 30 khung là nguồn "nhân vật giật giật". Không khai thì giữ như cũ (baseline).
    const step = p.anim_step != null ? Math.max(1, Math.round(Number(p.anim_step) || 1))
      : (look === 'sprite8' || look === 'cutout' ? 2 : 1);
    const fs = Math.floor(f / step) * step;
    c2.clearRect(0, 0, cw, ch);
    if (p.bg) { c2.fillStyle = p.bg; c2.fillRect(0, 0, cw, ch); }
    const rawSpec = p.draw || p.icon || (p.rig_human ? `rig:${p.rig_human}` : (curText ? 'text' : 'dot'));
    const spec = rawSpec === 'human' ? 'rig:casual' : rawSpec;
    const size = Math.min(cw, ch) * 0.38;
    if (spec === 'text' || (curText && !p.icon && !p.draw && !p.rig_human)) {
      const px = Math.max(14, Math.round(ch * 0.42));
      c2.font = `700 ${px}px "${ctx.job.font_family || 'sans-serif'}", sans-serif`;
      c2.textAlign = 'center'; c2.textBaseline = 'middle';
      c2.fillStyle = p.color || pal.ink;
      c2.fillText(String(curText), cw / 2, ch / 2, cw * 0.92);
    } else if (typeof spec === 'object' && spec.parts) {
      drawPrims2d(c2, partsIcon(spec), { x: cw / 2, y: ch / 2, s: size, pal, look, cutEdge, seed });
    } else if (isRig(spec)) {
      const pr = rigPrims(spec, {
        f: fs,
        fps: ctx.fps || 30,
        seed,
        role: p.role,
        args: {
          action: curAction,
          expr: curExpr,
          face: p.face,
          hair: p.hair,
          view: p.view || (p.face_zoom ? 'front' : undefined),
          outfit: p.outfit || p.cast_role || p.job_role,
          glasses: p.glasses,
          beard: p.beard,
          gaze: p.gaze,
          talk: p.talk,
          colors: p.colors,
        },
      });
      const drawS = p.face_zoom ? size * 2.25 : ch * 0.51;
      const drawY = p.face_zoom ? ch * 0.94 : ch - drawS * 0.92;
      drawPrims2d(c2, pr, { x: cw / 2, y: drawY, s: drawS, pal, look, cutEdge, seed });
    } else {
      const fn = ICONS[iconFor(String(spec))] || ICONS.dot;
      const pr = fn({ f: fs, p: p.p ?? 0.6, role: p.role, hash });
      drawPrims2d(c2, pr, { x: cw / 2, y: ch / 2, s: size, pal, look, cutEdge, seed });
    }
    tex.needsUpdate = true;
  };
  drawFrame(0);
  return {
    g,
    tick: (f) => drawFrame(f),
    set: {
      text: (v) => { curText = String(v ?? ''); },
      action: (v) => { curAction = v; },
      expr: (v) => { curExpr = v; },
    },
  };
}

/**
 * Prop `multiplane`: nhiều lớp cắt giấy 2D ở các z khác nhau trong không gian 3D (parallax thật + bóng thật).
 * `layers: [{draw|icon|text, z, x, y, w, h, thickness, look, cut_edge}]`
 */
export function makeMultiplane(ctx, p) {
  const g = ctx.group(ctx.world);
  const subs = (p.layers || []).map((ly, i) => {
    const card = makeCard2D(ctx, { look: 'cutout', thickness: 0.02, cut_edge: true, ...ly, id: `${p.id || 'mp'}_${i}` });
    card.g.position.set(ly.x || 0, ly.y || 0, ly.z ?? (-i * 0.35));
    ctx.world.remove(card.g);
    g.add(card.g);
    return card;
  });
  return { g, tick: (f) => subs.forEach((s) => s.tick(f)), set: {} };
}

/**
 * Overlay 2D bám vật 3D (`overlay2d: [{kind|type, text, of, offset, x, y, u0, u1, z: "front"|"back", color, bg, arrow}]`).
 * Ghép lớp Canvas 2D trong suốt lên trên/dưới canvas WebGL trong CÙNG trang; xuất khung OCR qua `textBoxes()`.
 */
export function makeOverlay2D(ctx, items, W, H) {
  if (!Array.isArray(items) || !items.length || typeof document === 'undefined') return null;
  const pal = paletteFromWorld(ctx.job.world);
  const hgInk = (ctx.job.hybrid_grammar && ctx.job.hybrid_grammar.ink) || null;
  const penArrowW = hgInk ? Number(hgInk.arrow_width || 2.2) : 2.0;
  const penBorderW = hgInk ? Number(hgInk.border_width || 2.0) : 1.8;
  const penFont = (hgInk && hgInk.font_family) || ctx.job.font_family || 'StyleFont';
  const penBg = (hgInk && hgInk.bg) || null;
  const grid = ctx.job.layout_grid || { header: [250, 370], stage: [390, 1240] };
  const captionsOn = ctx.job.captions_on !== false;
  // story_film: phụ đề + chip nguồn có thể lên DẢI TRÊN (y 292–455, vidlib/render/subject_map.BANDS) → nhãn bám vật không
  // được nằm ở đó (OCR vòng 2: "SAME PACE" ở y 279–339 bị phụ đề đè, đọc 0 %).
  const storyFilm = Boolean(ctx.job && (ctx.job.story_film || (ctx.job.params && ctx.job.params.story_film)));
  const minY = storyFilm ? 500 : ((grid.header && grid.header[0]) || 250);
  const maxY = captionsOn ? Math.min(H - 220, ((grid.stage && grid.stage[1]) || 1240) - 36) : H - 220;
  const visualFixA = Boolean((ctx.job && ctx.job.visual_fix_a) || (ctx.params && ctx.params.visual_fix_a));
  const safePadX = visualFixA ? 56 : 40;
  const cv = document.createElement('canvas'); cv.width = W; cv.height = H;
  const g = cv.getContext('2d');
  let lastBoxes = [];

  function project(obj, camera, THREE) {
    if (!obj) return null;
    obj.updateMatrixWorld(true);
    const box = new THREE.Box3().setFromObject(obj);
    const pt = box.isEmpty() ? obj.getWorldPosition(new THREE.Vector3()) : new THREE.Vector3(
      (box.min.x + box.max.x) / 2, box.max.y, (box.min.z + box.max.z) / 2,
    );
    const p = pt.clone().project(camera);
    if (p.z > 1) return null;
    return [(p.x + 1) / 2 * W, (1 - p.y) / 2 * H];
  }

  return {
    canvas: cv,
    draw(f, N, objectOf, camera, THREE, layer = 'front') {
      const u = f / Math.max(1, N - 1);
      g.clearRect(0, 0, W, H);
      if (layer === 'front') lastBoxes = [];
      const placed = [];
      let insertCount = 0;
      for (const it of items) {
        if ((it.z || 'front') !== layer) continue;
        if (u < (it.u0 ?? 0) || u > (it.u1 ?? 1)) continue;
        // PHẦN T6: Overlay tia tốc độ kiểu truyện tranh toả từ vật chính, có mặt nạ né mặt và vùng phụ đề Zone C
        if (it.kind === 'speed_lines') {
          const anc = it.of ? project(objectOf(it.of), camera, THREE) : null;
          const cx = anc ? anc[0] : (it.x ?? 0.5) * W;
          const cy = anc ? anc[1] : (it.y ?? 0.42) * H;
          const faceR = Number(it.face_mask_radius ?? 0.24) * Math.min(W, H);
          const capYMin = Number(it.caption_y_min ?? 0.66) * H;
          const nLines = Math.min(72, Math.max(24, Number(it.count ?? 44)));
          const col = it.color || '#F2F4F8';
          const acc = it.accent || '#F2A33A';
          g.save();
          g.beginPath();
          g.rect(0, 0, W, capYMin);
          g.clip();
          const maxR = Math.hypot(W, H) * 0.72;
          for (let li = 0; li < nLines; li++) {
            const ang = (li / nLines) * Math.PI * 2 + (f % 4) * 0.018;
            const j = Math.sin(li * 17.3 + f * 0.7) * 0.5 + 0.5;
            const r0 = faceR * (1.02 + j * 0.36);
            const r1 = maxR;
            const lw = (li % 5 === 0) ? 7.5 : (2.5 + j * 3.5);
            g.strokeStyle = (li % 7 === 0) ? acc : col;
            g.globalAlpha = (li % 7 === 0) ? 0.62 : 0.42;
            g.lineWidth = lw;
            g.lineCap = 'round';
            g.beginPath();
            g.moveTo(cx + Math.cos(ang) * r0, cy + Math.sin(ang) * r0);
            g.lineTo(cx + Math.cos(ang) * r1, cy + Math.sin(ang) * r1);
            g.stroke();
          }
          g.restore();
          continue;
        }
        const isInsert = Boolean(it.insert || it.kind === 'insert' || it.kind === 'pip' || it.kind === 'diagram' || it.kind === 'icon_pop');
        if (isInsert) {
          insertCount += 1;
          if (insertCount > 2) continue; // V4: tối đa 2 hình chèn mỗi shot
        }
        const anchor = it.of ? project(objectOf(it.of), camera, THREE) : null;
        // V4: hình chèn cạnh nhân vật tự né sang bên có khoảng trống, không đè vật chính
        const defaultOff = isInsert && anchor
          ? [anchor[0] < W * 0.5 ? 250 : -250, -140]
          : [0, -100];
        const off = it.offset || defaultOff;
        const x = anchor ? anchor[0] + (off[0] || 0) : (it.x ?? (isInsert ? (insertCount === 1 ? 0.76 : 0.24) : 0.5)) * W;
        const y = anchor ? anchor[1] + (off[1] || 0) : (it.y ?? (isInsert ? 0.34 : 0.24)) * H;
        const isCircle = it.kind === 'circle' || it.kind === 'ring' || it.radius !== undefined || it.circle !== undefined;
        let rad = isCircle ? Number(it.radius ?? it.r ?? (typeof it.circle === 'number' ? it.circle : 120)) : 0;
        if (visualFixA && isCircle) {
          const maxRad = Math.min((W - safePadX * 2) * 0.45, (maxY - minY) * 0.45);
          rad = Math.max(24, Math.min(rad, maxRad));
        }
        const padXClamp = isCircle && visualFixA ? Math.max(120, safePadX + rad + 12) : (isInsert ? 165 : 120);
        const padYMin = isCircle && visualFixA ? minY + rad + 12 : (isInsert ? minY + 95 : minY);
        const padYMax = isCircle && visualFixA ? Math.max(padYMin, maxY - rad - 12) : (isInsert ? Math.max(padYMin, maxY - 95) : maxY);
        const clampedX = Math.max(padXClamp, Math.min(W - padXClamp, x));
        let clampedY = Math.max(padYMin, Math.min(padYMax, y));
        for (const pb of placed) {
          if (Math.abs(clampedX - pb.x) < 280 && Math.abs(clampedY - pb.y) < 96) {
            clampedY = Math.max(padYMin, Math.min(padYMax, clampedY >= pb.y ? pb.y + 110 : pb.y - 110));
          }
        }
        placed.push({ x: clampedX, y: clampedY });
        const u0 = it.u0 ?? 0, u1 = it.u1 ?? 1;
        const inProg = Math.min(1, Math.max(0, (u - u0) / 0.08));
        const outProg = Math.min(1, Math.max(0, (u1 - u) / 0.07));
        const fadeIn = isInsert ? MO.M.easeOut(inProg) : Math.min(1, Math.max(0, (u - u0) / 0.07));
        const fadeOut = isInsert ? MO.M.easeOut(outProg) : Math.min(1, Math.max(0, (u1 - u) / 0.06));
        const alpha = Math.min(fadeIn, fadeOut);
        if (alpha <= 0.01) continue;
        const popScale = isInsert ? (0.72 + 0.28 * MO.M.back(inProg, 1.35)) : 1.0;
        const accent = (it.color && pal[it.color]) || (it.color && String(it.color)[0] === '#' ? it.color : null) || pal.c;
        const textCol = it.color === 'danger' ? pal.a : it.color === 'accent' ? pal.c : it.color === 'water' ? pal.b : (it.color && String(it.color)[0] === '#' ? it.color : pal.ink);

        g.save();
        g.globalAlpha = alpha;
        if (isInsert && popScale !== 1.0) {
          g.translate(clampedX, clampedY);
          g.scale(popScale, popScale);
          g.translate(-clampedX, -clampedY);
        }
        if (it.kind === 'pip') {
          // V4: khung nhỏ trong khung (Picture-in-Picture) với icon + nhãn ngắn ≤ 3 từ
          const pw = Number(it.w || 270), ph = Number(it.h || 210);
          const px0 = clampedX - pw / 2, py0 = clampedY - ph / 2;
          g.save();
          g.shadowColor = 'rgba(0,0,0,0.55)'; g.shadowBlur = 18; g.shadowOffsetY = 6;
          g.fillStyle = penBg || it.bg || 'rgba(12,15,22,0.92)';
          g.strokeStyle = accent; g.lineWidth = penBorderW + 1;
          g.beginPath(); g.roundRect(px0, py0, pw, ph, 16); g.fill();
          g.shadowBlur = 0; g.shadowOffsetY = 0; g.stroke();
          if (it.icon) {
            const fn = typeof it.icon === 'object' && it.icon.parts ? () => partsIcon(it.icon.parts) : (ICONS[iconFor(it.icon)] || ICONS.dot);
            drawPrims2d(g, fn({ f, p: 0.6, hash }), { x: clampedX, y: clampedY - (it.text ? 22 : 0), s: it.size || 54, pal, look: it.look || 'flat' });
          }
          if (it.text) {
            g.font = `700 ${it.px || 26}px "${penFont}", sans-serif`;
            g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = textCol;
            g.fillText(String(it.text), clampedX, py0 + ph - 28, pw - 24);
            if (layer === 'front' && alpha > 0.7) {
              lastBoxes.push({ text: String(it.text), box: [px0 + 10, py0 + ph - 48, px0 + pw - 10, py0 + ph - 8], tex: null });
            }
          }
          g.restore();
          g.restore();
          continue;
        }
        if (it.kind === 'diagram' && Array.isArray(it.steps) && it.steps.length) {
          // V4: sơ đồ mini 2–3 bước nối bằng mũi tên
          const steps = it.steps.slice(0, 3);
          const sw = Number(it.w || 300), shBox = 48, gap = 28;
          const totalH = steps.length * shBox + (steps.length - 1) * gap + 28;
          const dx0 = clampedX - sw / 2, dy0 = clampedY - totalH / 2;
          g.save();
          g.fillStyle = penBg || it.bg || 'rgba(12,15,22,0.9)';
          g.strokeStyle = accent; g.lineWidth = penBorderW;
          g.beginPath(); g.roundRect(dx0, dy0, sw, totalH, 14); g.fill(); g.stroke();
          g.font = `600 24px "${penFont}", sans-serif`;
          g.textAlign = 'center'; g.textBaseline = 'middle';
          steps.forEach((st, idx) => {
            const label = typeof st === 'string' ? st : String(st.label || st.text || '');
            const by = dy0 + 14 + idx * (shBox + gap);
            g.fillStyle = idx === steps.length - 1 ? accent : 'rgba(255,255,255,0.08)';
            g.beginPath(); g.roundRect(dx0 + 16, by, sw - 32, shBox, 8); g.fill();
            g.fillStyle = idx === steps.length - 1 ? '#0B0C10' : textCol;
            g.fillText(label, clampedX, by + shBox / 2, sw - 48);
            if (idx < steps.length - 1) {
              const ay0 = by + shBox + 3, ay1 = by + shBox + gap - 3;
              g.strokeStyle = accent; g.lineWidth = penArrowW;
              g.beginPath(); g.moveTo(clampedX, ay0); g.lineTo(clampedX, ay1); g.stroke();
            }
          });
          g.restore();
          g.restore();
          continue;
        }
        if (isCircle && rad > 0) {
          g.save();
          g.strokeStyle = accent;
          g.lineWidth = Number(it.line_width ?? it.stroke_width ?? 6);
          if (it.dash) g.setLineDash(Array.isArray(it.dash) ? it.dash : [14, 10]);
          g.beginPath();
          g.arc(clampedX, clampedY, rad, 0, Math.PI * 2);
          g.stroke();
          g.restore();
        }
        if (anchor && it.arrow !== false && !isCircle) {
          const ax = visualFixA ? Math.max(safePadX, Math.min(W - safePadX, anchor[0])) : anchor[0];
          const ay = visualFixA ? Math.max(minY, Math.min(maxY, anchor[1])) : anchor[1];
          g.save();
          g.strokeStyle = accent;
          g.lineWidth = penArrowW;
          g.globalAlpha = alpha * 0.82;
          g.beginPath(); g.moveTo(clampedX, clampedY + 22); g.lineTo(ax, ay); g.stroke();
          g.fillStyle = accent;
          g.beginPath(); g.arc(ax, ay, 5, 0, Math.PI * 2); g.fill();
          g.restore();
        }
        if (it.icon) {
          const fn = ICONS[iconFor(it.icon)] || ICONS.dot;
          drawPrims2d(g, fn({ f, p: 0.6, hash }), { x: clampedX, y: clampedY, s: it.size || 56, pal, look: it.look || 'flat' });
        }
        if (it.text) {
          let px = it.px || 36;
          const fam = penFont;
          const hasPin = it.pin !== undefined && it.pin !== null && it.pin !== '';
          g.save();
          const padX = 20, padY = 12;
          let font = `600 ${px}px "${fam}", sans-serif`;
          g.font = font; g.textAlign = 'center'; g.textBaseline = 'middle';
          let pinW = hasPin ? px * 1.1 + 12 : 0;
          let tw = g.measureText(String(it.text)).width;
          let bw = tw + pinW + padX * 2;
          if (bw > W - 80) {
            const sc = (W - 80) / Math.max(1, bw);
            px = Math.max(16, Math.floor(px * sc));
            font = `600 ${px}px "${fam}", sans-serif`;
            g.font = font;
            pinW = hasPin ? px * 1.1 + 12 : 0;
            tw = g.measureText(String(it.text)).width;
            bw = tw + pinW + padX * 2;
          }
          const bh = px + padY * 2;
          const bx0 = Math.max(40, Math.min(W - 40 - bw, clampedX - bw / 2));
          const by0 = clampedY - bh / 2;
          g.shadowColor = 'rgba(0,0,0,0.48)'; g.shadowBlur = 14; g.shadowOffsetY = 4;
          g.fillStyle = penBg || it.bg || 'rgba(12,15,20,0.82)';
          g.strokeStyle = it.border || accent;
          g.lineWidth = penBorderW;
          g.beginPath(); g.roundRect(bx0, by0, bw, bh, 10); g.fill();
          g.shadowBlur = 0; g.shadowOffsetY = 0; g.stroke();
          if (hasPin) {
            const pcx = bx0 + padX + px * 0.48, pcy = by0 + bh / 2;
            g.fillStyle = accent;
            g.beginPath(); g.arc(pcx, pcy, px * 0.48, 0, Math.PI * 2); g.fill();
            g.fillStyle = '#0B0C10';
            g.font = `800 ${Math.round(px * 0.68)}px "${fam}", sans-serif`;
            g.fillText(String(it.pin), pcx, pcy + 1);
            g.font = font;
          }
          g.fillStyle = textCol;
          g.fillText(String(it.text), bx0 + padX + pinW + tw / 2, by0 + bh / 2 + 1);
          g.restore();
          if (layer === 'front' && alpha > 0.7) {
            lastBoxes.push({ text: String(it.text), box: [bx0, by0, bx0 + bw, by0 + bh], tex: null });
          }
        }
        g.restore();
      }
      return cv;
    },
    textBoxes: () => lastBoxes,
  };
}

/**
 * Hậu kỳ 3D theo look 2D (`world.look3d.post`: `pixel`, `halftone`, `misregister`, `paper`, `silhouette`, `posterize`).
 * Tái dùng WebGL2 pass `makePost2D` của `engines/html/post2d.js` → shot 3D cùng chất với shot 2D.
 */
export function make3DPost2D(look3d, world, W, H) {
  const po = look3d && typeof look3d.post === 'object' ? look3d.post : null;
  if (!po || (!po.pixel && !po.halftone && !po.misregister && !po.paper)) return null;
  const pal = paletteFromWorld(world);
  const p2 = makePost2D(po, pal, W, H);
  if (!p2) return null;
  const out = document.createElement('canvas'); out.width = W; out.height = H;
  const ctx2d = out.getContext('2d');
  return {
    canvas: out,
    info: p2.info,
    apply(webglCanvas) {
      p2.apply(webglCanvas, ctx2d);
      return out;
    },
  };
}
