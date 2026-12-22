// Hero máy móc và đồ vật — tách từ engines/three/hero.js (PHẦN F2); hero.js vẫn là cửa vào và re-export.
import { getMaterial, hsh, resolveRoleColor } from '../materials.js';
import { bevel, clamp, detailTier, lathe, pattern, roundedRectShape, strand } from './kit.js';

/**
 * 1. `tire` — Lốp xe thật (LatheGeometry vai bo tròn + 4 hàng khối gai bo cạnh + rãnh dọc/ngang + râu cao su instanced).
 * Trục bánh theo Z, đỉnh lốp tại y = +r (khớp quy ước dựng bánh thẳng đứng và khung thử tire-probe).
 * Kênh động: growth (0..1 sợi mọc ra khỏi lỗ khuôn), shed (0..1 sợi mòn/rụng), spin (độ quay bánh), sway (rung sợi).
 */
export function tire(ctx, p = {}) {
  const { THREE } = ctx;
  const tier = detailTier(p.detail);
  const R = p.r ?? 0.34;
  const W = p.width ?? R * 0.66;
  const seed = p.seed ?? 17;
  const g = ctx.group(ctx.world);
  const wheel = new THREE.Group();
  g.add(wheel);

  const rubberMat = getMaterial(ctx, p.material || 'rubber_new', {
    ...(p.color ? { color: p.color } : {}),
    seed,
  });
  const grooveMat = getMaterial(ctx, p.material || 'rubber_new', {
    color: p.groove_color || '#0e0f12',
    roughness: 0.92,
    seed: seed + 5,
  });
  const hairMat = getMaterial(ctx, p.hair_material || 'rubber_hair', {
    ...(p.hair_color ? { color: p.hair_color } : {}),
    ...(p.hair_rim ? { rimGlow: { color: p.hair_rim, power: 2.3, strength: 1.0 } } : {}),
    seed: seed + 13,
  });

  // 1) Thân lốp tròn xoay (LatheGeometry quay quanh Y rồi xoay 90° quanh X để trục bánh theo Z)
  const rInner = R * 0.58;
  const rShoulder = R * 0.955;
  const rCrown = R * 0.972; // rãnh lõm nằm trên bề mặt carcass này, khối gai nhô lên tới R
  const hw = W * 0.5;
  const profile = [
    [rInner, -hw * 0.78],
    [rInner * 1.06, -hw * 0.88],
    [R * 0.74, -hw * 1.01],
    [R * 0.87, -hw * 0.99],
    [rShoulder, -hw * 0.88],
    [rCrown, -hw * 0.62],
    [rCrown * 1.004, 0],
    [rCrown, hw * 0.62],
    [rShoulder, hw * 0.88],
    [R * 0.87, hw * 0.99],
    [R * 0.74, hw * 1.01],
    [rInner * 1.06, hw * 0.88],
    [rInner, hw * 0.78],
  ];
  const carcassGeo = lathe(ctx, profile, { detail: p.detail, segments: [36, 64, 108][tier] });
  carcassGeo.rotateX(Math.PI / 2); // trục bánh dọc Z
  const carcass = new THREE.Mesh(carcassGeo, grooveMat);
  carcass.castShadow = true;
  carcass.receiveShadow = true;
  wheel.add(carcass);

  // Vành kim loại bên trong (ẩn nếu chỉ cần vỏ macro hoặc rim_hub: false)
  if (p.rim_hub !== false) {
    const rimMat = getMaterial(ctx, 'steel_brushed', { color: '#7a808a', roughness: 0.32, seed: seed + 3 });
    const rimGeo = new THREE.CylinderGeometry(rInner * 1.02, rInner * 1.02, W * 0.64, [24, 36, 56][tier], 1, true);
    rimGeo.rotateX(Math.PI / 2);
    const rimMesh = new THREE.Mesh(rimGeo, rimMat);
    rimMesh.castShadow = true; rimMesh.receiveShadow = true;
    wheel.add(rimMesh);
    const hub = new THREE.Mesh(new THREE.CylinderGeometry(rInner * 0.27, rInner * 0.30, W * 0.42, 24).rotateX(Math.PI / 2), rimMat);
    wheel.add(hub);
    const spokeN = 5;
    const spShape = roundedRectShape(THREE, rInner * 0.13, rInner * 0.78, rInner * 0.04);
    const spGeo = bevel(ctx, spShape, { detail: p.detail, depth: W * 0.10, bevelSize: rInner * 0.02 });
    for (let s = 0; s < spokeN; s++) {
      const ang = (s / spokeN) * Math.PI * 2;
      const sp = new THREE.Mesh(spGeo, rimMat);
      sp.position.set(Math.cos(ang) * rInner * 0.56, Math.sin(ang) * rInner * 0.56, 0);
      sp.rotation.z = ang - Math.PI / 2;
      sp.castShadow = true; sp.receiveShadow = true;
      wheel.add(sp);
    }
  }

  // 2) Hoa văn khối gai bo cạnh lặp theo chu vi (4 hàng gai tách bởi 3 rãnh dọc sâu — tuyệt đối không scale âm)
  const pitchN = p.tread_count ?? [32, 48, 64][tier];
  const lugH = R * 0.028; // chiều cao khối gai nhô khỏi đáy rãnh
  const pitchArc = (Math.PI * 2 * R) / pitchN;
  const rows = [
    { z: -W * 0.34, zw: W * 0.215, skew: 0.14, phase: 0.0, shoulder: true },
    { z: -W * 0.112, zw: W * 0.18, skew: -0.07, phase: 0.25, shoulder: false },
    { z: W * 0.112, zw: W * 0.18, skew: 0.07, phase: 0.5, shoulder: false },
    { z: W * 0.34, zw: W * 0.215, skew: -0.14, phase: 0.75, shoulder: true },
  ];

  // Dựng riêng từng hàng có skew dương/âm để winding order & normal luôn hướng ra ngoài
  const makeLugGeo = (arcLen, zWidth, skew) => {
    const sh = new THREE.Shape();
    const ha = arcLen * 0.41;
    const hz = zWidth * 0.46;
    const sk = skew * zWidth * 0.45;
    sh.moveTo(-ha - sk, -hz);
    sh.lineTo(ha - sk, -hz);
    sh.lineTo(ha + sk, hz);
    sh.lineTo(-ha + sk, hz);
    sh.closePath();
    const geo = bevel(ctx, sh, {
      detail: p.detail,
      depth: lugH,
      bevelSize: Math.min(arcLen * 0.055, lugH * 0.32),
      bevelThickness: lugH * 0.26,
      centerZ: false,
    });
    // Xoay -90° quanh X: mặt đùn +Z trở thành +Y (hướng tâm ra ngoài đỉnh lốp)
    geo.rotateX(-Math.PI / 2);
    return geo;
  };

  for (const row of rows) {
    const lugGeo = makeLugGeo(pitchArc * (row.shoulder ? 0.96 : 1.0), row.zw, row.skew);
    const rBase = row.shoulder ? rShoulder + (rCrown - rShoulder) * 0.52 : rCrown;
    const xfs = [];
    for (let i = 0; i < pitchN; i++) {
      const theta = ((i + row.phase) / pitchN) * Math.PI * 2;
      const cx = Math.cos(theta) * rBase;
      const cy = Math.sin(theta) * rBase;
      xfs.push({ pos: [cx, cy, row.z], rot: [0, 0, theta - Math.PI / 2] });
    }
    wheel.add(pattern(ctx, lugGeo, xfs, rubberMat));
  }

  // 3) Sợi "râu" cao su thoát khí khuôn (vent_hairs) — CHỈ mọc trên mặt ngoài vai/gai, thon cong đầu tròn
  const defaultHairCount = [84, 240, 560][tier];
  const hairCount = p.hairs ?? defaultHairCount;
  const hairLenBase = p.hair_len ?? R * 0.095;
  const hairRadiusBase = p.hair_r ?? R * 0.0028;
  // Khi macro cận cảnh đỉnh lốp (`arc_focus: true` hoặc `detail === 'macro'`), ưu tiên mật độ sợi cao ở cung trên
  const arcSpan = p.hair_arc_deg ? (p.hair_arc_deg * Math.PI) / 180 : (tier === 2 && p.full_hairs !== true ? Math.PI * 0.72 : Math.PI * 2);
  const arcCenter = Math.PI * 0.5; // đỉnh lốp +Y

  const hairPlacements = [];
  const hairZTracks = [-W * 0.39, -W * 0.23, -W * 0.03, W * 0.03, W * 0.23, W * 0.39];
  for (let i = 0; i < hairCount; i++) {
    const u = (i + 0.5) / hairCount;
    const jitterA = (hsh(i, seed + 101) - 0.5) * (arcSpan / Math.max(12, hairCount * 0.4));
    const theta = arcCenter + (u - 0.5) * arcSpan + jitterA;
    const trackIdx = i % hairZTracks.length;
    const zPos = hairZTracks[trackIdx] + (hsh(i, seed + 103) - 0.5) * W * 0.045;
    const edgeFrac = Math.abs(zPos) / (W * 0.5);
    // Mặt ngoài đỉnh gai lốp tại z đó (luôn nằm trên bề mặt ngoài, không bao giờ xuyên xuống dưới!)
    const rSurf = (edgeFrac > 0.65 ? rShoulder + (rCrown - rShoulder) * 0.55 : rCrown) + lugH * 0.92;
    const nx = Math.cos(theta), ny = Math.sin(theta);
    // Hơi nghiêng ra ngoài ở hai vai lốp giống khuôn đúc thật
    const nz = Math.sign(zPos) * Math.max(0, edgeFrac - 0.55) * 0.28;
    const nLen = Math.hypot(nx, ny, nz);
    const dir = [nx / nLen, ny / nLen, nz / nLen];
    const len = hairLenBase * (0.72 + hsh(i, seed + 107) * 0.58);
    const radius = hairRadiusBase * (0.85 + hsh(i, seed + 109) * 0.32);
    hairPlacements.push({
      pos: [nx * rSurf, ny * rSurf, zPos],
      dir,
      len,
      radius,
      yaw: hsh(i, seed + 113) * Math.PI * 2,
      lean: (hsh(i, seed + 127) - 0.5) * 0.42,
      phase: hsh(i, seed + 131),
      shedOrder: hsh(i, seed + 137),
    });
  }

  const strands = strand(ctx, hairPlacements, hairMat, {
    detail: p.detail,
    radiusRatio: clamp(hairRadiusBase / Math.max(1e-5, hairLenBase), 0.015, 0.08),
    tipRatio: clamp((hairRadiusBase * 0.42) / Math.max(1e-5, hairLenBase), 0.006, 0.04),
    bend: p.hair_bend ?? 0.24,
    growth: p.growth ?? 1,
    shed: p.shed ?? 0,
  });
  wheel.add(strands.mesh);

  const state = { growth: p.growth ?? 1, shed: p.shed ?? 0, sway: p.sway ?? 0.03, spin: p.spin ?? 0 };
  const refresh = (f = 0) => {
    strands.update({ growth: state.growth, shed: state.shed, sway: state.sway, time: f / (ctx.fps || 30) });
    wheel.rotation.z = -(state.spin * Math.PI) / 180;
  };
  refresh(0);

  return {
    g,
    tick: (f) => { if (state.sway > 0) refresh(f); },
    set: {
      growth: (v) => { state.growth = v; refresh(0); },
      shed: (v) => { state.shed = v; refresh(0); },
      sway: (v) => { state.sway = v; },
      spin: (v) => { state.spin = v; wheel.rotation.z = -(v * Math.PI) / 180; },
      value: (v) => { state.growth = v; refresh(0); },
    },
  };
}

/**
 * 2. `bolt` — Bu-lông thép xước đầu lục giác bo cạnh + long-đen + ren xoắn ốc thật.
 */
export function bolt(ctx, p = {}) {
  const { THREE } = ctx;
  const tier = detailTier(p.detail);
  const r = p.r ?? 0.045;
  const len = p.len ?? r * 4.8;
  const g = ctx.group(ctx.world);
  const mat = getMaterial(ctx, p.material || 'steel_brushed', { ...(p.color ? { color: p.color } : {}), seed: p.seed ?? 21 });

  // Đầu lục giác bo cạnh
  const hex = new THREE.Shape();
  const hr = r * 1.72;
  for (let i = 0; i < 6; i++) {
    const a = (i / 6) * Math.PI * 2;
    const x = Math.cos(a) * hr, y = Math.sin(a) * hr;
    if (i === 0) hex.moveTo(x, y); else hex.lineTo(x, y);
  }
  hex.closePath();
  const headGeo = bevel(ctx, hex, { detail: p.detail, depth: r * 1.05, bevelSize: r * 0.14, bevelThickness: r * 0.12 });
  headGeo.rotateX(Math.PI / 2);
  const head = new THREE.Mesh(headGeo, mat);
  head.position.y = len * 0.5 + r * 0.5;
  head.castShadow = true; head.receiveShadow = true;
  g.add(head);

  // Vành long-đen tròn xoay dưới đầu
  const washer = new THREE.Mesh(lathe(ctx, [[r * 0.95, 0], [hr * 1.08, 0], [hr * 1.12, r * 0.14], [r * 0.95, r * 0.18]], { detail: p.detail, smooth: false }), mat);
  washer.position.y = len * 0.5 - r * 0.06;
  g.add(washer);

  // Thân có rãnh ren tuần hoàn bằng LatheGeometry mật độ cao
  const threadN = [10, 16, 26][tier];
  const prof = [[r * 0.55, -len * 0.5], [r * 0.88, -len * 0.46]];
  const y0 = -len * 0.44, y1 = len * 0.2;
  for (let i = 0; i < threadN; i++) {
    const ya = y0 + (i / threadN) * (y1 - y0);
    const ym = y0 + ((i + 0.5) / threadN) * (y1 - y0);
    prof.push([r * 1.02, ya], [r * 0.84, ym]);
  }
  prof.push([r, y1 + r * 0.15], [r, len * 0.5]);
  const shank = new THREE.Mesh(lathe(ctx, prof, { detail: p.detail, smooth: false }), mat);
  shank.castShadow = true; shank.receiveShadow = true;
  g.add(shank);

  return { g, set: { value: (v) => { g.rotation.y = v * Math.PI * 4; } } };
}

/**
 * 3. `coin` — Đồng xu kim loại có khía răng cưa quanh mép (pattern), gờ nổi bo tròn (lathe), hình dập nổi giữa.
 */
export function coin(ctx, p = {}) {
  const { THREE } = ctx;
  const tier = detailTier(p.detail);
  const r = p.r ?? 0.12;
  const thick = p.thick ?? r * 0.14;
  const g = ctx.group(ctx.world);
  const mat = getMaterial(ctx, p.material || 'chrome', {
    color: p.color || resolveRoleColor(ctx, p.role || 'accent', '#d8b25c'),
    roughness: p.roughness ?? 0.22,
    metalness: 1.0,
    seed: p.seed ?? 31,
  });

  // Thân đồng xu có gờ mép nổi 2 mặt
  const prof = [
    [0.001, -thick * 0.36],
    [r * 0.82, -thick * 0.36],
    [r * 0.88, -thick * 0.5],
    [r * 0.96, -thick * 0.5],
    [r, -thick * 0.35],
    [r, thick * 0.35],
    [r * 0.96, thick * 0.5],
    [r * 0.88, thick * 0.5],
    [r * 0.82, thick * 0.36],
    [0.001, thick * 0.36],
  ];
  const body = new THREE.Mesh(lathe(ctx, prof, { detail: p.detail, smooth: false }), mat);
  body.rotation.x = Math.PI / 2;
  body.castShadow = true; body.receiveShadow = true;
  g.add(body);

  // Răng cưa quanh mép (reeded edge)
  const reedN = [36, 72, 120][tier];
  const reedGeo = new THREE.BoxGeometry(r * 0.022, thick * 0.72, r * 0.028);
  const xfs = [];
  for (let i = 0; i < reedN; i++) {
    const a = (i / reedN) * Math.PI * 2;
    xfs.push({ pos: [Math.cos(a) * r, Math.sin(a) * r, 0], rot: [Math.PI / 2, a, 0] });
  }
  g.add(pattern(ctx, reedGeo, xfs, mat));

  // Vòng tròn dập nổi 2 mặt
  const emb = new THREE.Mesh(new THREE.TorusGeometry(r * 0.52, thick * 0.08, 8, [24, 36, 48][tier]), mat);
  emb.position.z = thick * 0.36;
  g.add(emb);
  const emb2 = emb.clone();
  emb2.position.z = -thick * 0.36;
  g.add(emb2);

  return { g, set: { value: (v) => { g.rotation.y = v * Math.PI * 2; } } };
}

/**
 * 4. `phone` — Điện thoại khung vát bo cạnh, kính trước phản chiếu, cụm 3 ống kính lồi sau.
 */
export function phone(ctx, p = {}) {
  const { THREE } = ctx;
  const tier = detailTier(p.detail);
  const w = p.w ?? 0.145, h = p.h ?? 0.30, d = p.d ?? 0.016;
  const g = ctx.group(ctx.world);
  const frameMat = getMaterial(ctx, p.material || 'plastic_matte', {
    color: p.color || '#222630',
    roughness: 0.42,
    metalness: 0.25,
    clearcoat: 0.35,
    clearcoatRoughness: 0.28,
    normalScale: 0.06,
    seed: p.seed ?? 41,
  });
  const screenMat = getMaterial(ctx, 'glass', { color: '#0b0e14', transmission: 0, roughness: 0.07, clearcoat: 1, metalness: 0.1 });
  const lensMat = getMaterial(ctx, 'glass', { color: '#1a2742', transmission: 0.65, roughness: 0.03 });
  const ringMat = getMaterial(ctx, 'chrome', { color: '#a8b2c0', roughness: 0.16 });

  const chassis = new THREE.Mesh(bevel(ctx, roundedRectShape(THREE, w, h, w * 0.14), {
    detail: p.detail, depth: d, bevelSize: d * 0.24, bevelThickness: d * 0.22,
  }), frameMat);
  chassis.castShadow = true; chassis.receiveShadow = true;
  g.add(chassis);

  const scr = new THREE.Mesh(bevel(ctx, roundedRectShape(THREE, w * 0.91, h * 0.94, w * 0.1), {
    detail: p.detail, depth: 0.002, bevelSize: 0.001, bevelThickness: 0.001,
  }), screenMat);
  scr.position.z = d * 0.52;
  g.add(scr);

  // Cụm camera sau
  const bump = new THREE.Mesh(bevel(ctx, roundedRectShape(THREE, w * 0.42, w * 0.44, w * 0.07), {
    detail: p.detail, depth: d * 0.22, bevelSize: 0.002, bevelThickness: 0.002,
  }), frameMat);
  bump.position.set(-w * 0.2, h * 0.26, -d * 0.58);
  g.add(bump);

  const lr = w * 0.085;
  const lPos = [[-w * 0.29, h * 0.32], [-w * 0.29, h * 0.20], [-w * 0.12, h * 0.26]];
  const lSeg = [14, 24, 36][tier];
  for (const [lx, ly] of lPos) {
    const ring = new THREE.Mesh(new THREE.CylinderGeometry(lr, lr * 1.04, d * 0.24, lSeg).rotateX(Math.PI / 2), ringMat);
    ring.position.set(lx, ly, -d * 0.7);
    g.add(ring);
    const gl = new THREE.Mesh(new THREE.SphereGeometry(lr * 0.78, lSeg, 12, 0, Math.PI * 2, 0, Math.PI * 0.45).rotateX(-Math.PI / 2), lensMat);
    gl.position.set(lx, ly, -d * 0.74);
    g.add(gl);
  }

  // Vòng 2 tuần 27 (S6): `screen_image` — màn hình có nội dung thật (thanh trạng thái, ảnh, thanh home) thay tấm màu trơn
  // (reviewer: "màn hình không giống màn hình điện thoại"). "lemon" | "white" | "gradient_rgb" | "photo:<màu>".
  // `stand: true` — giá đỡ nghiêng phía sau (điện thoại không đứng thăng bằng trên cạnh).
  if (p.screen_image && typeof document !== 'undefined') {
    const cw = 360, chh = Math.round(360 * (h / w));
    const cv = document.createElement('canvas'); cv.width = cw; cv.height = chh;
    const c2 = cv.getContext('2d');
    const kind = String(p.screen_image);
    c2.fillStyle = kind === 'white' ? '#f4f4f2' : '#101114'; c2.fillRect(0, 0, cw, chh);
    if (kind === 'lemon' || kind.startsWith('photo')) {
      const ph = chh * 0.62, py = chh * 0.16;
      const bg = c2.createLinearGradient(0, py, 0, py + ph);
      bg.addColorStop(0, '#6f8f4a'); bg.addColorStop(1, '#3d5a2c');
      c2.fillStyle = kind === 'lemon' ? bg : (kind.split(':')[1] || '#888'); c2.fillRect(0, py, cw, ph);
      if (kind === 'lemon') {
        const cx = cw * 0.5, cy = py + ph * 0.52, rx = cw * 0.36, ry = ph * 0.22;
        c2.save(); c2.translate(cx, cy); c2.rotate(-0.35);
        const lg = c2.createRadialGradient(-rx * 0.35, -ry * 0.4, rx * 0.1, 0, 0, rx * 1.05);
        lg.addColorStop(0, '#fff6a0'); lg.addColorStop(0.45, '#ffe02a'); lg.addColorStop(1, '#d9a400');
        c2.fillStyle = lg; c2.beginPath(); c2.ellipse(0, 0, rx, ry, 0, 0, Math.PI * 2); c2.fill();
        c2.beginPath(); c2.ellipse(rx * 0.98, 0, rx * 0.12, ry * 0.16, 0, 0, Math.PI * 2); c2.fill();
        c2.beginPath(); c2.ellipse(-rx * 0.98, 0, rx * 0.09, ry * 0.12, 0, 0, Math.PI * 2); c2.fill();
        c2.fillStyle = 'rgba(255,255,255,0.35)';
        c2.beginPath(); c2.ellipse(-rx * 0.35, -ry * 0.45, rx * 0.28, ry * 0.12, -0.2, 0, Math.PI * 2); c2.fill();
        c2.restore();
        c2.fillStyle = '#2f6b2a'; c2.beginPath(); c2.ellipse(cx + rx * 0.55, cy - ry * 1.05, rx * 0.3, ry * 0.14, -0.6, 0, Math.PI * 2); c2.fill();
      }
    } else if (kind === 'gradient_rgb') {
      const gg = c2.createLinearGradient(0, 0, cw, 0);
      gg.addColorStop(0, '#ff2020'); gg.addColorStop(0.5, '#20ff40'); gg.addColorStop(1, '#2040ff');
      c2.fillStyle = gg; c2.fillRect(0, chh * 0.2, cw, chh * 0.5);
    }
    // thanh trạng thái + thanh home
    const ink = kind === 'white' ? '#111' : '#eee';
    c2.fillStyle = ink; c2.font = `600 ${Math.round(cw * 0.06)}px sans-serif`; c2.textBaseline = 'middle';
    c2.fillText('9:41', cw * 0.1, chh * 0.04);
    c2.fillRect(cw * 0.78, chh * 0.03, cw * 0.1, chh * 0.018);
    c2.fillStyle = '#000'; c2.beginPath(); c2.ellipse(cw * 0.5, chh * 0.04, cw * 0.12, chh * 0.016, 0, 0, Math.PI * 2); c2.fill();
    c2.fillStyle = ink; c2.fillRect(cw * 0.33, chh * 0.955, cw * 0.34, chh * 0.008);
    const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace;
    // UV của bevel(roundedRectShape) = toạ độ hình (−w/2..w/2) → chuẩn hoá về 0..1 để ảnh phủ đúng màn hình
    const sg = scr.geometry, uv = sg.attributes.uv, pos = sg.attributes.position;
    const sw = w * 0.91, sh = h * 0.94;
    for (let i = 0; i < uv.count; i++) uv.setXY(i, pos.getX(i) / sw + 0.5, pos.getY(i) / sh + 0.5);
    uv.needsUpdate = true;
    screenMat.map = tex; screenMat.emissiveMap = tex; screenMat.emissive.set('#ffffff');
    screenMat.emissiveIntensity = p.screen_gain ?? 0.9; screenMat.color.set('#ffffff'); screenMat.needsUpdate = true;
  }
  if (p.stand) {
    const standMat = getMaterial(ctx, 'plastic_matte', { color: '#1c1f26', roughness: 0.6 });
    const st = new THREE.Mesh(new THREE.BoxGeometry(w * 0.7, h * 0.55, d * 0.9), standMat);
    st.position.set(0, -h * 0.2, -d * 3.2); st.rotation.x = 0.28; st.castShadow = true;
    g.add(st);
    const foot = new THREE.Mesh(new THREE.BoxGeometry(w * 0.8, d * 0.8, h * 0.32), standMat);
    foot.position.set(0, -h * 0.5 + d * 0.4, -d * 1.5); foot.castShadow = true;
    g.add(foot);
    // Có chân đế = đứng TRÊN mặt bàn: gốc toạ độ ở đáy chân đế (trước đây gốc ở tâm máy → nửa máy lún dưới mặt bàn,
    // reviewer tuần 27: "điện thoại lún vào bàn"). Dời con, không dời g, để keyframe at/rot của g giữ nguyên nghĩa.
    for (const ch of g.children) ch.position.y += h * 0.5;
  }
  // screen_color (tuỳ chọn): màu màn hình phát sáng; mặc định giữ vai `cold` như cũ.
  const scrCol = p.screen_image ? null : (p.screen_color ? new THREE.Color(p.screen_color) : null);
  const setScreen = (v) => {
    if (p.screen_image) { screenMat.emissiveIntensity = Math.max(0, Number(v)) * (p.screen_gain ?? 0.9); return; }
    if (scrCol) screenMat.emissive.copy(scrCol).multiplyScalar(v * (p.screen_gain ?? 0.6));
    else screenMat.emissive.set(resolveRoleColor(ctx, 'cold', '#4a7aff')).multiplyScalar(v * 0.6);
  };
  if (scrCol && p.value !== undefined) setScreen(Number(p.value));
  return { g, set: { value: setScreen } };
}

/**
 * 5. `bulb` — Bóng đèn dây tóc (3 cụm con theo đúng thứ tự dưới → trên cho `explode` trục Y:
 *    [0] `brass_base` (đui ren Edison + nút tiếp điểm),
 *    [1] `filament_assembly` (trụ thuỷ tinh + 2 cọc đỡ + dây tóc carbon dày `thick: true` hoặc vonfram 2 nửa tách khi `snap`),
 *    [2] `glass_dome` (bầu kính Fresnel + lớp sạm kính trong `darken`).
 *    Kênh động: `hot`/`value`, `temp` (0..1 bức xạ vật đen đỏ→cam→vàng→trắng loá), `flicker` (0..1 nhấp nháy bất ổn),
 *    `darken` (0..1 sạm kính hơi vonfram), `snap` (0..1 thắt điểm nóng → hồ quang → đứt đôi tắt nguội).
 */
export function bulb(ctx, p = {}) {
  const { THREE } = ctx;
  const tier = detailTier(p.detail);
  const s = p.s ?? 0.22;
  const seed = p.seed ?? 51;
  const thick = !!p.thick;
  const g = ctx.group(ctx.world);

  // --- Cụm [0]: brass_base (đui xoáy ren Edison + vòng sứ đen + tiếp điểm đồng đáy)
  const baseGrp = new THREE.Group();
  baseGrp.name = 'brass_base';
  const baseMat = getMaterial(ctx, 'steel_brushed', { color: '#b89f6d', seed });
  const insulMat = getMaterial(ctx, 'plastic_matte', { color: '#1b1d22', roughness: 0.72, seed: seed + 3 });
  const bProf = [[0.001, -s * 0.74], [s * 0.12, -s * 0.73], [s * 0.18, -s * 0.69]];
  for (let i = 0; i < 6; i++) {
    const ya = -s * 0.67 + i * (s * 0.056);
    bProf.push([s * 0.24, ya], [s * 0.21, ya + s * 0.028]);
  }
  bProf.push([s * 0.245, -s * 0.32]);
  const edison = new THREE.Mesh(lathe(ctx, bProf, { detail: p.detail, smooth: false }), baseMat);
  edison.castShadow = true; edison.receiveShadow = true;
  baseGrp.add(edison);
  const tip = new THREE.Mesh(new THREE.CylinderGeometry(s * 0.09, s * 0.06, s * 0.05, 16), insulMat);
  tip.position.set(0, -s * 0.74, 0);
  baseGrp.add(tip);
  g.add(baseGrp);

  // --- Cụm [1]: filament_assembly (trụ đỡ thuỷ tinh + 2 cọc dẫn + dây tóc 2 nửa tách được khi `snap`)
  const filGrp = new THREE.Group();
  filGrp.name = 'filament_assembly';
  const wireMat = getMaterial(ctx, 'chrome', { color: '#8e96a0' });
  const pinchMat = getMaterial(ctx, 'glass', { color: '#d8e8ff', roughness: 0.14, transmission: 0, transparent: true, opacity: 0.34 });
  pinchMat.depthWrite = false;
  const pinch = new THREE.Mesh(new THREE.CylinderGeometry(s * 0.036, s * 0.085, s * 0.34, 16), pinchMat);
  pinch.position.set(0, -s * 0.15, 0);
  filGrp.add(pinch);

  for (const sx of [-1, 1]) {
    const stem = new THREE.Mesh(new THREE.CylinderGeometry(s * 0.0085, s * 0.0085, s * 0.52, 8), wireMat);
    stem.position.set(sx * s * 0.09, s * 0.07, 0);
    stem.rotation.z = -sx * 0.14;
    filGrp.add(stem);
  }

  const fSeg = [18, 36, 60][tier];
  const halfSeg = Math.max(8, Math.floor(fSeg / 2));
  const coilRad = s * (thick ? 0.016 : 0.0075);
  const coilAmp = s * (thick ? 0.011 : 0.016);
  const coilTurns = thick ? 8 : 16;
  const buildHalfPts = (side) => {
    const pts = [];
    for (let i = 0; i <= halfSeg; i++) {
      const f = i / halfSeg; // 0 = chân cọc ngoài, 1 = đỉnh giữa
      const t = side < 0 ? f * 0.5 : 1 - f * 0.5;
      const x = (t - 0.5) * s * 0.26;
      const arch = Math.sin(t * Math.PI) * s * 0.125;
      const coil = Math.sin(t * Math.PI * coilTurns) * coilAmp;
      const coilZ = Math.cos(t * Math.PI * coilTurns) * coilAmp;
      pts.push(new THREE.Vector3(x, s * 0.28 + arch + coil, coilZ));
    }
    return pts;
  };
  const filCol = resolveRoleColor(ctx, p.role || 'hot', '#ffaa44');
  const filMat = new THREE.MeshStandardMaterial({
    color: filCol,
    emissive: new THREE.Color(filCol),
    emissiveIntensity: (p.hot ?? p.value ?? 0.85) * 4.5,
    roughness: 0.38,
    metalness: 0.2,
  });
  const filL = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(buildHalfPts(-1)), halfSeg * 2, coilRad, 8, false), filMat);
  const filR = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(buildHalfPts(1)), halfSeg * 2, coilRad, 8, false), filMat);
  filGrp.add(filL);
  filGrp.add(filR);

  // Điểm thắt nóng trắng & tia hồ quang ngắn ngay đỉnh vòm khi sắp/vừa đứt dây (không có lửa phun ra ngoài!)
  const arcMat = new THREE.MeshBasicMaterial({ color: '#fff8e0', transparent: true, opacity: 0.0, depthWrite: false });
  const arcSpot = new THREE.Mesh(new THREE.SphereGeometry(s * 0.017, 14, 10), arcMat);
  arcSpot.position.set(0, s * 0.405, 0);
  arcSpot.visible = false;
  filGrp.add(arcSpot);
  // vòng 29 (chủ kênh + harsh-viewer r3: "temp 0.96 mà bóng vẫn xám — BRIGHTNESS trông như bóng tắt"): bóng sáng thật =
  // quầng sáng tán xạ trong bầu kính + đèn điểm chiếu ra cảnh, cả hai theo màu/cường độ vật đen (≈ T⁴). `glow: false` tắt.
  const glowOn = p.glow !== false;
  const haloMat = new THREE.MeshBasicMaterial({ color: '#ffd9a0', transparent: true, opacity: 0, depthWrite: false, blending: THREE.AdditiveBlending, fog: false });
  const halo = new THREE.Mesh(new THREE.SphereGeometry(s * 0.21, 24, 16), haloMat);
  halo.position.set(0, s * 0.36, 0); halo.userData.noFrame = true; halo.userData.ndSkip = true; halo.renderOrder = 3; halo.visible = false;
  filGrp.add(halo);
  const bulbLight = glowOn ? new THREE.PointLight('#ffd9a0', 0, s * 9, 2) : null;
  if (bulbLight) { bulbLight.position.set(0, s * 0.36, 0); bulbLight.castShadow = false; filGrp.add(bulbLight); }
  const glowK = p.glow_k ?? 1;
  g.add(filGrp);

  // --- Cụm [2]: glass_dome (bầu thuỷ tinh Fresnel + lớp sạm hơi vonfram bên trong `darken`)
  const domeGrp = new THREE.Group();
  domeGrp.name = 'glass_dome';
  const glassMat = getMaterial(ctx, 'glass', {
    color: '#eaf4ff',
    roughness: 0.04,
    transmission: 0,
    transparent: true,
    opacity: 0.22,
    clearcoat: 1.0,
    clearcoatRoughness: 0.03,
  });
  glassMat.depthWrite = false;
  const gProf = [
    [s * 0.24, -s * 0.32],
    [s * 0.26, -s * 0.12],
    [s * 0.44, s * 0.16],
    [s * 0.47, s * 0.36],
    [s * 0.38, s * 0.56],
    [s * 0.18, s * 0.68],
    [0.001, s * 0.71],
  ];
  const globe = new THREE.Mesh(lathe(ctx, gProf, { detail: p.detail }), glassMat);
  globe.castShadow = false; globe.receiveShadow = false;
  domeGrp.add(globe);

  // Lớp sạm đen hơi vonfram bám mặt trong đỉnh bầu kính (bulb darkening, chuẩn NIST)
  const sootMat = new THREE.MeshStandardMaterial({
    color: '#121014',
    roughness: 0.65,
    metalness: 0.25,
    transparent: true,
    opacity: 0.0,
    depthWrite: false,
    side: THREE.BackSide,
  });
  const sProf = gProf.map(([rx, ry]) => [rx * 0.965, ry * 0.985 + s * 0.004]);
  const sootMesh = new THREE.Mesh(lathe(ctx, sProf, { detail: p.detail }), sootMat);
  sootMesh.visible = false;
  domeGrp.add(sootMesh);
  g.add(domeGrp);

  // --- Bảng màu bức xạ vật đen (blackbody): nguội → đỏ sẫm → cam 4W → vàng sáng → trắng loá 2,500 °C
  const bbStops = [
    [0.0, new THREE.Color('#2a2422')],
    [0.2, new THREE.Color('#a81c04')],
    [0.42, new THREE.Color('#ff6214')],
    [0.72, new THREE.Color('#ffd074')],
    [0.94, new THREE.Color('#fff5dc')],
    [1.0, new THREE.Color('#ffffff')],
  ];
  const bbColor = (tNorm, out) => {
    const t = clamp(tNorm, 0, 1);
    for (let i = 0; i < bbStops.length - 1; i++) {
      const [t0, c0] = bbStops[i], [t1, c1] = bbStops[i + 1];
      if (t <= t1) {
        const k = (t - t0) / Math.max(1e-5, t1 - t0);
        return out.copy(c0).lerp(c1, k);
      }
    }
    return out.copy(bbStops[bbStops.length - 1][1]);
  };

  const state = {
    hot: p.hot ?? p.value ?? 0.85,
    temp: p.temp ?? null,
    flicker: p.flicker ?? 0,
    darken: p.darken ?? 0,
    snap: p.snap ?? 0,
    frame: 0,
  };
  const tmpCol = new THREE.Color();
  const setGlow = (pwr, col) => {
    const k = glowOn ? clamp(pwr * glowK, 0, 1.5) : 0;
    halo.visible = k > 0.01;
    if (halo.visible) {
      haloMat.color.copy(col);
      haloMat.opacity = clamp(k * 0.55, 0, 0.72);
      halo.scale.setScalar(0.85 + clamp(k, 0, 1) * 0.55);
    }
    if (bulbLight) {
      bulbLight.color.copy(col);
      bulbLight.intensity = k * 4.5;
    }
  };

  const refresh = () => {
    const f = state.frame;
    // Nhấp nháy tất định đa tần khi flicker > 0
    const flWave = 0.55 + 0.45 * Math.sin(f * 1.9 + seed) * Math.cos(f * 3.7 + seed * 0.5)
      + 0.25 * Math.sin(f * 6.3 + seed * 1.3);
    const flMult = state.flicker > 0.001
      ? Math.max(0.08, 1 - state.flicker * clamp(0.75 - flWave * 0.65, 0, 0.92))
      : 1.0;

    // Tách đôi dây tóc & chớp hồ quang ngắn khi snap tăng từ 0.45 → 1.0
    const sn = clamp(state.snap, 0, 1);
    if (sn > 0.48) {
      const gap = clamp((sn - 0.48) / 0.35, 0, 1);
      filL.position.set(-gap * s * 0.022, -gap * s * 0.018, 0);
      filL.rotation.z = gap * 0.14;
      filR.position.set(gap * s * 0.022, -gap * s * 0.018, 0);
      filR.rotation.z = -gap * 0.14;
    } else {
      filL.position.set(0, 0, 0); filL.rotation.z = 0;
      filR.position.set(0, 0, 0); filR.rotation.z = 0;
    }

    // Điểm loé hồ quang tập trung ngay chỗ đứt (không có ngọn lửa bay ra ngoài!)
    if (sn > 0.22 && sn < 0.72) {
      const arcPeak = sn < 0.52
        ? clamp((sn - 0.22) / 0.28, 0, 1) * 0.65
        : clamp(1 - (sn - 0.52) / 0.18, 0, 1) * 1.0;
      arcSpot.visible = arcPeak > 0.03;
      arcMat.opacity = arcPeak;
      arcMat.color.set(sn >= 0.48 ? '#e6f4ff' : '#fff2c2');
      const sc = 0.6 + arcPeak * (sn >= 0.48 ? 1.85 : 0.9);
      arcSpot.scale.setScalar(sc);
    } else {
      arcSpot.visible = false;
    }

    // Sạm kính mặt trong theo `darken`
    const dk = clamp(state.darken, 0, 1);
    sootMesh.visible = dk > 0.01;
    sootMat.opacity = dk * 0.58;
    glassMat.opacity = 0.22 + dk * 0.18;

    // Màu sắc & cường độ dây tóc (ưu tiên kênh `temp` blackbody; nếu sau `snap > 0.58` thì nguội đỏ → tối dần)
    const coolMul = sn > 0.55 ? clamp(1 - (sn - 0.55) / 0.32, 0, 1) : 1.0;
    if (state.temp !== null && state.temp !== undefined) {
      const effT = clamp(state.temp, 0, 1) * coolMul;
      bbColor(effT, tmpCol);
      filMat.color.copy(tmpCol);
      filMat.emissive.copy(tmpCol);
      const baseInt = Math.pow(effT, 1.35) * 6.8;
      filMat.emissiveIntensity = baseInt * flMult;
      setGlow(Math.pow(effT, 3) * flMult, tmpCol);
    } else {
      const effH = clamp(state.hot, 0, 1.5) * coolMul;
      filMat.emissiveIntensity = effH * 4.5 * flMult;
      setGlow(Math.pow(clamp(effH, 0, 1), 3) * flMult * 0.6, filMat.emissive);
    }
  };

  refresh();
  return {
    g,
    set: {
      hot: (v) => { state.hot = v; refresh(); },
      value: (v) => { state.hot = v; refresh(); },
      temp: (v) => { state.temp = v; refresh(); },
      flicker: (v) => { state.flicker = v; refresh(); },
      darken: (v) => { state.darken = v; refresh(); },
      snap: (v) => { state.snap = v; refresh(); },
    },
    tick: (f) => { state.frame = f; if (state.flicker > 0.001 || state.snap > 0.001) refresh(); },
  };
}

/**
 * 11. `subpixel_grid` — Mặt màn hình LCD/OLED soi macro: lưới điểm ảnh, mỗi điểm = 3 vạch R | G | B phát sáng.
 *   cols × rows điểm ảnh (mặc định 9 × 15), pitch (m). Kênh keyable: r, g, b 0..1 = độ sáng từng loại vạch
 *   (vàng = r 1, g 1, b 0). Vạch tắt vẫn thấy mờ (tối 8%) để người xem biết NÓ CÓ Ở ĐÓ nhưng không sáng.
 */
export function subpixel_grid(ctx, p = {}) {
  const { THREE } = ctx;
  const g = ctx.group(ctx.world);
  const cols = Math.max(1, Math.round(p.cols ?? 9)), rows = Math.max(1, Math.round(p.rows ?? 15));
  const pitch = p.pitch ?? 0.03;
  const back = new THREE.Mesh(new THREE.BoxGeometry(cols * pitch + pitch * 0.4, rows * pitch + pitch * 0.4, pitch * 0.2),
    new THREE.MeshStandardMaterial({ color: '#050608', roughness: 0.55, metalness: 0.2 }));
  back.position.z = -pitch * 0.12; g.add(back);
  const bar = new THREE.BoxGeometry(pitch * 0.24, pitch * 0.78, pitch * 0.06);
  const base = [new THREE.Color('#ff2a1f'), new THREE.Color('#2bff4a'), new THREE.Color('#2f5bff')];
  const chans = base.map((col, ci) => {
    const mat = new THREE.MeshBasicMaterial({ color: col.clone(), toneMapped: false });
    const im = new THREE.InstancedMesh(bar, mat, cols * rows);
    const m4 = new THREE.Matrix4();
    let i = 0;
    for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) {
      m4.makeTranslation((c - (cols - 1) / 2) * pitch + (ci - 1) * pitch * 0.31, (r - (rows - 1) / 2) * pitch, 0);
      im.setMatrixAt(i++, m4);
    }
    im.instanceMatrix.needsUpdate = true; g.add(im);
    return { mat, col };
  });
  const S = [1, 1, 1];
  const apply = () => chans.forEach((ch, i) => ch.mat.color.copy(ch.col).multiplyScalar(0.08 + 0.92 * clamp(S[i]) * (p.gain ?? 1.6)));
  ['r', 'g', 'b'].forEach((k, i) => { if (p[k] !== undefined) S[i] = Number(p[k]); });
  apply();
  return {
    g,
    set: {
      r: (v) => { S[0] = v; apply(); },
      g: (v) => { S[1] = v; apply(); },
      b: (v) => { S[2] = v; apply(); },
    },
  };
}
