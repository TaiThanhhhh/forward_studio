// Vòng 28 (WP-1) — Thư viện vật HERO dựng thủ tục chi tiết cao cho cận cảnh macro (engine three.js).
// 5 hình học dùng chung: strand (sợi thon cong đầu tròn, instanced ≥ 2000), lathe (tròn xoay từ profile),
// pattern (lặp theo chu vi/lưới), bevel (bo cạnh tránh cạnh sắc "đồ hoạ lập trình"), wear (mòn/bẩn tất định).
// 12 vật hero: tire, bolt, coin, phone, bulb, ice_cube, water_drop, muscle_fiber, bone_section, finger,
// subpixel_grid, food_block.
// Mỗi vật hỗ trợ detail: "far" | "mid" | "macro" và vai màu "hot" | "cold" | "ink" | hex, 100% tất định.

import { getMaterial, hsh, resolveRoleColor } from './materials.js';

export const HERO_NAMES = [
  'tire', 'bolt', 'coin', 'phone', 'bulb',
  'ice_cube', 'water_drop', 'muscle_fiber', 'bone_section', 'finger', 'subpixel_grid', 'food_block',
  'brain_v2', 'dish', 'water_molecules', 'retina_cones',
];
export const DETAIL_LEVELS = ['far', 'mid', 'macro'];

const detailTier = (d) => (d === 'far' ? 0 : d === 'macro' ? 2 : 1);
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));

// ============================================================================
// 5 HÌNH HỌC DÙNG CHUNG CHO MỌI HERO
// ============================================================================

/**
 * 1. `lathe`: vật tròn xoay từ danh sách điểm profile [[r, y], ...], nội suy mượt Catmull-Rom theo mức detail.
 */
export function lathe(ctx, profilePts, opts = {}) {
  const { THREE } = ctx;
  const tier = detailTier(opts.detail);
  const segs = opts.segments ?? [32, 56, 88][tier];
  const smoothSub = opts.subdivide ?? [3, 5, 8][tier];
  const phiStart = opts.phiStart ?? 0;
  const phiLength = opts.phiLength ?? Math.PI * 2;
  const raw = profilePts.map(([r, y]) => new THREE.Vector2(Math.max(0.0001, r), y));
  let pts = raw;
  if (opts.smooth !== false && raw.length >= 3 && smoothSub > 1) {
    const curve = new THREE.SplineCurve(raw);
    pts = curve.getPoints((raw.length - 1) * smoothSub);
    pts.forEach((p) => { p.x = Math.max(0.0001, p.x); });
  }
  const geo = new THREE.LatheGeometry(pts, segs, phiStart, phiLength);
  geo.computeVertexNormals();
  // Hàn pháp tuyến đường nối kinh tuyến đầu/cuối khi quay đủ 360° để không lộ vệt dọc
  if (phiLength >= Math.PI * 1.999 && geo.attributes.normal) {
    const norm = geo.attributes.normal;
    const stride = pts.length;
    for (let r = 0; r < stride; r++) {
      const i0 = r;
      const i1 = segs * stride + r;
      if (i1 < norm.count) {
        let nx = norm.getX(i0) + norm.getX(i1);
        let ny = norm.getY(i0) + norm.getY(i1);
        let nz = norm.getZ(i0) + norm.getZ(i1);
        const len = Math.hypot(nx, ny, nz) || 1;
        nx /= len; ny /= len; nz /= len;
        norm.setXYZ(i0, nx, ny, nz);
        norm.setXYZ(i1, nx, ny, nz);
      }
    }
    norm.needsUpdate = true;
  }
  return geo;
}

/**
 * 2. `bevel`: đùn phẳng (Shape → ExtrudeGeometry) luôn có bo cạnh mượt + chuẩn hoá UV 0..1 theo kích thước hình.
 */
export function bevel(ctx, shape, opts = {}) {
  const { THREE } = ctx;
  const tier = detailTier(opts.detail);
  const depth = opts.depth ?? 0.04;
  const bSize = opts.bevelSize ?? Math.min(depth * 0.22, 0.008);
  const bThick = opts.bevelThickness ?? bSize;
  const bSegs = opts.bevelSegments ?? [2, 3, 5][tier];
  const curveSegs = opts.curveSegments ?? [10, 18, 28][tier];
  const geo = new THREE.ExtrudeGeometry(shape, {
    depth,
    bevelEnabled: bSize > 0,
    bevelSize: bSize,
    bevelThickness: bThick,
    bevelSegments: bSegs,
    curveSegments: curveSegs,
    steps: 1,
  });
  if (opts.centerZ !== false) geo.translate(0, 0, -depth / 2);
  // Chuẩn hoá UV theo kích thước bao để normal/roughness map không bị kéo/phóng sai tỉ lệ mét
  geo.computeBoundingBox();
  const bb = geo.boundingBox;
  const uv = geo.attributes.uv;
  if (bb && uv) {
    const sx = Math.max(1e-4, bb.max.x - bb.min.x);
    const sy = Math.max(1e-4, bb.max.y - bb.min.y);
    const scale = Math.max(sx, sy);
    for (let i = 0; i < uv.count; i++) {
      uv.setXY(i, (uv.getX(i) - bb.min.x) / scale, (uv.getY(i) - bb.min.y) / scale);
    }
    uv.needsUpdate = true;
  }
  geo.computeVertexNormals();
  return geo;
}

/**
 * 3. `pattern`: lặp chi tiết theo danh sách biến đổi (chu vi hoặc lưới) bằng InstancedMesh (1 draw call).
 */
export function pattern(ctx, geo, transforms, mat, opts = {}) {
  const { THREE } = ctx;
  const n = transforms.length;
  const im = new THREE.InstancedMesh(geo, mat, Math.max(1, n));
  const dummy = new THREE.Object3D();
  for (let i = 0; i < n; i++) {
    const t = transforms[i];
    dummy.position.set(t.pos[0], t.pos[1], t.pos[2]);
    if (t.quat) dummy.quaternion.copy(t.quat);
    else if (t.rot) dummy.rotation.set(t.rot[0], t.rot[1], t.rot[2]);
    else dummy.rotation.set(0, 0, 0);
    if (t.scale !== undefined) {
      if (Array.isArray(t.scale)) dummy.scale.set(t.scale[0], t.scale[1], t.scale[2]);
      else dummy.scale.setScalar(t.scale);
    } else {
      dummy.scale.set(1, 1, 1);
    }
    dummy.updateMatrix();
    im.setMatrixAt(i, dummy.matrix);
  }
  im.count = n;
  im.instanceMatrix.needsUpdate = true;
  im.castShadow = opts.castShadow ?? true;
  im.receiveShadow = opts.receiveShadow ?? true;
  return im;
}

/**
 * 4. `wear`: biến dạng vi mô bề mặt + tô tối kẽ mòn tất định theo seed (không Math.random).
 */
export function wear(ctx, geo, opts = {}) {
  const amount = opts.amount ?? 0.004;
  const freq = opts.freq ?? 14.0;
  const seed = opts.seed ?? 11;
  const pos = geo.attributes.position;
  if (!pos || amount <= 0) return geo;
  geo.computeVertexNormals();
  const norm = geo.attributes.normal;
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i), y = pos.getY(i), z = pos.getZ(i);
    const n1 = Math.sin(x * freq + seed * 1.3) * Math.cos(y * freq * 1.13 + seed * 2.1) * Math.sin(z * freq * 0.91 + seed * 0.7);
    const n2 = Math.sin((x + y) * freq * 2.3 + seed * 4.1) * 0.45;
    const d = (n1 + n2) * amount;
    pos.setXYZ(i, x + norm.getX(i) * d, y + norm.getY(i) * d, z + norm.getZ(i) * d);
  }
  pos.needsUpdate = true;
  geo.computeVertexNormals();
  return geo;
}

/**
 * Dựng BufferGeometry cho MỘT sợi thon dần, cong tự nhiên, đầu tròn bán cầu (gốc tại y=0, hướng +Y, dài L=1).
 * Đưa vào InstancedMesh (`strand`) để có hàng nghìn sợi trong 1 draw call mà vẫn sắc nét ở cận cảnh macro.
 */
function buildTaperedStrandGeo(THREE, { rBase = 0.04, rTip = 0.018, bend = 0.16, segsY = 10, segsR = 7, capRings = 3 } = {}) {
  // Trục cong nhẹ theo đường cong bậc 2 hướng +X với uốn hình chữ S nhẹ ở ngọn
  const spine = (t) => {
    const x = bend * t * t * (1.15 - 0.15 * t);
    const y = t * (1 - 0.06 * bend * bend * t * t);
    const z = bend * 0.18 * Math.sin(t * Math.PI) * t;
    return [x, y, z];
  };
  const tangent = (t) => {
    const dt = 0.002;
    const a = spine(Math.max(0, t - dt)), b = spine(Math.min(1, t + dt));
    const dx = b[0] - a[0], dy = b[1] - a[1], dz = b[2] - a[2];
    const inv = 1 / (Math.hypot(dx, dy, dz) || 1);
    return [dx * inv, dy * inv, dz * inv];
  };

  const rings = [];
  // Các vòng thân từ t = 0..1 (gốc hơi phồng cổ khuôn rất nhẹ rồi thon đều về ngọn)
  for (let i = 0; i <= segsY; i++) {
    const t = i / segsY;
    const collar = i === 0 ? 1.25 : i === 1 ? 1.04 : 1.0;
    const r = (rBase + (rTip - rBase) * Math.pow(t, 0.85)) * collar;
    rings.push({ p: spine(t), tan: tangent(t), r, v: t * 0.92 });
  }
  // Nắp tròn bán cầu ở ngọn (không cắt phẳng như khúc gỗ)
  const tipP = spine(1), tipT = tangent(1);
  for (let c = 1; c <= capRings; c++) {
    const ang = (c / capRings) * (Math.PI * 0.5);
    const cr = Math.max(0.00005, rTip * Math.cos(ang));
    const ext = rTip * Math.sin(ang);
    rings.push({
      p: [tipP[0] + tipT[0] * ext, tipP[1] + tipT[1] * ext, tipP[2] + tipT[2] * ext],
      tan: tipT,
      r: cr,
      v: 0.92 + 0.08 * (c / capRings),
    });
  }

  const pos = [], norm = [], uv = [], idx = [];
  const stride = segsR + 1;
  for (let ri = 0; ri < rings.length; ri++) {
    const { p, tan, r, v } = rings[ri];
    // Khung trực chuẩn (N, B) quanh tiếp tuyến tan
    let bx = -tan[2], by = 0, bz = tan[0];
    let bl = Math.hypot(bx, by, bz);
    if (bl < 1e-4) { bx = 0; by = 0; bz = 1; bl = 1; }
    bx /= bl; by /= bl; bz /= bl;
    const nx = tan[1] * bz - tan[2] * by;
    const ny = tan[2] * bx - tan[0] * bz;
    const nz = tan[0] * by - tan[1] * bx;
    for (let j = 0; j <= segsR; j++) {
      const a = (j / segsR) * Math.PI * 2;
      const ca = Math.cos(a), sa = Math.sin(a);
      const dx = nx * ca + bx * sa;
      const dy = ny * ca + by * sa;
      const dz = nz * ca + bz * sa;
      pos.push(p[0] + dx * r, p[1] + dy * r, p[2] + dz * r);
      norm.push(dx, dy, dz);
      uv.push(j / segsR, v);
    }
  }
  for (let ri = 0; ri < rings.length - 1; ri++) {
    for (let j = 0; j < segsR; j++) {
      const a = ri * stride + j;
      const b = a + stride;
      idx.push(a, a + 1, b, a + 1, b + 1, b);
    }
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  geo.setAttribute('normal', new THREE.Float32BufferAttribute(norm, 3));
  geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  geo.setIndex(idx);
  geo.computeVertexNormals();
  return geo;
}

/**
 * 5. `strand`: cụm sợi mảnh thon + cong + đầu tròn (InstancedMesh, ≥ 2000 sợi vẫn nhẹ), hỗ trợ mọc lệch pha & rụng/lắc.
 * placements: [{ pos:[x,y,z], dir:[nx,ny,nz], len, radius, lean, yaw, phase }]
 */
export function strand(ctx, placements, mat, opts = {}) {
  const { THREE } = ctx;
  const tier = detailTier(opts.detail);
  const segsY = opts.segsY ?? [5, 8, 12][tier];
  const segsR = opts.segsR ?? [5, 6, 8][tier];
  const baseRatio = opts.radiusRatio ?? 0.035; // bán kính gốc / chiều dài đơn vị
  const tipRatio = opts.tipRatio ?? (baseRatio * 0.44);
  const geo = buildTaperedStrandGeo(THREE, {
    rBase: baseRatio,
    rTip: tipRatio,
    bend: opts.bend ?? 0.22,
    segsY,
    segsR,
    capRings: tier === 0 ? 1 : 3,
  });

  const n = placements.length;
  const im = new THREE.InstancedMesh(geo, mat, Math.max(1, n));
  im.castShadow = opts.castShadow ?? true;
  im.receiveShadow = opts.receiveShadow ?? true;

  const up = new THREE.Vector3(0, 1, 0);
  const dirV = new THREE.Vector3();
  const qAlign = new THREE.Quaternion();
  const qTwist = new THREE.Quaternion();
  const qLean = new THREE.Quaternion();
  const qSway = new THREE.Quaternion();
  const axY = new THREE.Vector3(0, 1, 0);
  const axZ = new THREE.Vector3(0, 0, 1);
  const axX = new THREE.Vector3(1, 0, 0);
  const dummy = new THREE.Object3D();

  // Lưu trạng thái gốc từng sợi để cập nhật growth/shed/sway tức thì mỗi frame (tất định 100%)
  const data = placements.map((pl, i) => {
    dirV.set(pl.dir[0], pl.dir[1], pl.dir[2]).normalize();
    const q0 = new THREE.Quaternion().setFromUnitVectors(up, dirV);
    qTwist.setFromAxisAngle(axY, pl.yaw ?? (hsh(i, 19) * Math.PI * 2));
    qLean.setFromAxisAngle(axZ, pl.lean ?? ((hsh(i, 23) - 0.5) * 0.35));
    q0.multiply(qTwist).multiply(qLean);
    const len = pl.len ?? 0.08;
    const radScale = (pl.radius ?? (len * baseRatio)) / Math.max(1e-6, len * baseRatio);
    return {
      pos: pl.pos,
      q0,
      len,
      radScale,
      phase: pl.phase ?? hsh(i, 31),
      shedOrder: pl.shedOrder ?? hsh(i, 47),
    };
  });

  const applyState = ({ growth = 1, shed = 0, sway = 0, time = 0 } = {}) => {
    for (let i = 0; i < n; i++) {
      const d = data[i];
      // Mọc lệch pha: mỗi sợi trượt dần ra theo phase (cửa sổ 0.35), mượt smoothstep
      let g = 1;
      if (growth < 0.999) {
        const t = clamp((growth * 1.35 - d.phase * 0.35) / 0.35, 0, 1);
        g = t * t * (3 - 2 * t);
      }
      // Rụng/gãy dần khi lốp chạy: sợi có shedOrder < shed bị ngắn lại thành gốc cụt hoặc mất
      if (shed > 0.001 && d.shedOrder < shed) {
        const k = clamp((shed - d.shedOrder) / 0.08, 0, 1);
        g *= 1 - k * 0.92;
      }
      if (g < 0.01) {
        dummy.position.set(d.pos[0], d.pos[1], d.pos[2]);
        dummy.scale.set(0, 0, 0);
        dummy.updateMatrix();
        im.setMatrixAt(i, dummy.matrix);
        continue;
      }
      dummy.position.set(d.pos[0], d.pos[1], d.pos[2]);
      dummy.quaternion.copy(d.q0);
      if (sway > 0.0001) {
        const ang = Math.sin(time * 2.4 + d.phase * Math.PI * 2) * sway;
        qSway.setFromAxisAngle(axX, ang);
        dummy.quaternion.multiply(qSway);
      }
      dummy.scale.set(d.len * d.radScale, d.len * g, d.len * d.radScale);
      dummy.updateMatrix();
      im.setMatrixAt(i, dummy.matrix);
    }
    im.instanceMatrix.needsUpdate = true;
  };
  applyState({ growth: opts.growth ?? 1, shed: opts.shed ?? 0, sway: 0, time: 0 });
  return { mesh: im, update: applyState, count: n };
}

// ============================================================================
// 9 VẬT HERO THỦ TỤC (detail: far | mid | macro)
// ============================================================================

/** Tạo hình chữ nhật bo góc (Shape) cho khối gai, thân điện thoại, v.v. */
function roundedRectShape(THREE, w, h, r) {
  const s = new THREE.Shape();
  const hw = w / 2, hh = h / 2, cr = Math.min(r, hw * 0.9, hh * 0.9);
  s.moveTo(-hw + cr, -hh);
  s.lineTo(hw - cr, -hh);
  s.quadraticCurveTo(hw, -hh, hw, -hh + cr);
  s.lineTo(hw, hh - cr);
  s.quadraticCurveTo(hw, hh, hw - cr, hh);
  s.lineTo(-hw + cr, hh);
  s.quadraticCurveTo(-hw, hh, -hw, hh - cr);
  s.lineTo(-hw, -hh + cr);
  s.quadraticCurveTo(-hw, -hh, -hw + cr, -hh);
  return s;
}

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
 * 6. `ice_cube` — Khối băng bo góc tan nhẹ (wear + bevel) + bọt khí mắc kẹt bên trong + PBR `ice` (IOR 1.31).
 */
export function ice_cube(ctx, p = {}) {
  const { THREE } = ctx;
  const tier = detailTier(p.detail);
  const s = p.s ?? 0.22;
  const seed = p.seed ?? 61;
  const g = ctx.group(ctx.world);
  const iceMat = getMaterial(ctx, p.material || 'ice', { ...(p.color ? { color: p.color } : {}), seed });

  // Khối lập phương chia lưới mịn → chiếu lên khối bo tròn liên tục (không bị cạnh sắc/vỡ đường nối như ExtrudeGeometry)
  const seg = [10, 16, 24][tier];
  const geo = new THREE.BoxGeometry(s, s, s, seg, seg, seg);
  const pos = geo.attributes.position;
  const half = s * 0.5, rad = s * 0.16, inner = half - rad;
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i), y = pos.getY(i), z = pos.getZ(i);
    const cx = clamp(x, -inner, inner), cy = clamp(y, -inner, inner), cz = clamp(z, -inner, inner);
    const dx = x - cx, dy = y - cy, dz = z - cz;
    const dl = Math.hypot(dx, dy, dz);
    if (dl > 1e-6) {
      const k = rad / dl;
      pos.setXYZ(i, cx + dx * k, cy + dy * k, cz + dz * k);
    }
  }
  pos.needsUpdate = true;
  wear(ctx, geo, { amount: s * 0.014, freq: 14 / s, seed });
  const cube = new THREE.Mesh(geo, iceMat);
  cube.castShadow = true; cube.receiveShadow = true;
  g.add(cube);

  // Bọt khí nhỏ li ti kẹt trong lõi băng
  const bubN = [12, 32, 72][tier];
  const bubMat = new THREE.MeshPhysicalMaterial({ color: '#eef8ff', roughness: 0.1, transmission: 0.5, opacity: 0.55, transparent: true });
  const bubGeo = new THREE.SphereGeometry(s * 0.018, 8, 6);
  const xfs = [];
  for (let i = 0; i < bubN; i++) {
    const px = (hsh(i, seed + 1) - 0.5) * s * 0.64;
    const py = (hsh(i, seed + 2) - 0.5) * s * 0.64;
    const pz = (hsh(i, seed + 3) - 0.5) * s * 0.64;
    const sc = 0.35 + hsh(i, seed + 4) * 1.1;
    xfs.push({ pos: [px, py, pz], scale: [sc, sc * (0.8 + hsh(i, seed + 5) * 0.6), sc] });
  }
  g.add(pattern(ctx, bubGeo, xfs, bubMat, { castShadow: false, receiveShadow: false }));

  return {
    g,
    set: {
      value: (v) => {
        const k = clamp(v, 0, 1);
        cube.scale.set(1 + k * 0.06, 1 - k * 0.22, 1 + k * 0.06);
        if (iceMat.clearcoat !== undefined) iceMat.clearcoat = 0.55 + k * 0.45;
      },
    },
  };
}

/**
 * 7. `water_drop` — Giọt nước tròn xoay mềm mượt (lathe) PBR `water` (IOR 1.333, transmission 0.96).
 */
export function water_drop(ctx, p = {}) {
  const { THREE } = ctx;
  const r = p.r ?? 0.11;
  const g = ctx.group(ctx.world);
  const mat = getMaterial(ctx, p.material || 'water', { ...(p.color ? { color: p.color } : {}), seed: p.seed ?? 71 });
  const prof = [
    [0.001, -r * 0.92],
    [r * 0.62, -r * 0.85],
    [r * 0.98, -r * 0.42],
    [r * 0.96, r * 0.12],
    [r * 0.68, r * 0.68],
    [r * 0.30, r * 1.18],
    [r * 0.08, r * 1.52],
    [0.001, r * 1.66],
  ];
  const mesh = new THREE.Mesh(lathe(ctx, prof, { detail: p.detail }), mat);
  mesh.castShadow = true; mesh.receiveShadow = true;
  g.add(mesh);

  return {
    g,
    set: {
      value: (v) => {
        const k = clamp(v, 0, 1);
        mesh.scale.set(1 + k * 0.28, 1 - k * 0.3, 1 + k * 0.28);
      },
    },
  };
}

/**
 * 8. `muscle_fiber` — Mặt cắt bó sợi cơ vân (vỏ epimysium + bó sợi instanced có vân ngang + nhân tế bào).
 */
export function muscle_fiber(ctx, p = {}) {
  const { THREE } = ctx;
  const tier = detailTier(p.detail);
  const r = p.r ?? 0.14, len = p.len ?? 0.42;
  const seed = p.seed ?? 81;
  const g = ctx.group(ctx.world);

  const fiberMat = getMaterial(ctx, p.material || 'muscle_tissue', { ...(p.color ? { color: p.color } : {}), seed });
  const sheathMat = getMaterial(ctx, 'fabric', { color: '#d8b6b0', roughness: 0.62, sheen: 0.6, seed: seed + 3 });
  const nucleiMat = getMaterial(ctx, 'plastic_matte', { color: resolveRoleColor(ctx, 'cold', '#7fa8ff'), roughness: 0.35 });

  // Lớp vỏ màng bao bó cơ (nửa sau)
  const sheathGeo = new THREE.CylinderGeometry(r * 1.05, r * 1.05, len * 0.62, [18, 32, 48][tier], 1, true);
  sheathGeo.rotateZ(Math.PI / 2);
  const sheath = new THREE.Mesh(sheathGeo, sheathMat);
  sheath.position.x = -len * 0.2;
  sheath.castShadow = true; sheath.receiveShadow = true;
  g.add(sheath);

  // Bó sợi cơ (xếp theo vòng đồng tâm phyllotaxis)
  const fCount = [19, 37, 61][tier];
  const fRad = r / Math.sqrt(fCount) * 0.92;
  const fGeo = new THREE.CylinderGeometry(fRad, fRad, len, [8, 12, 16][tier]);
  fGeo.rotateZ(Math.PI / 2);
  wear(ctx, fGeo, { amount: fRad * 0.08, freq: 24 / r, seed });

  const fXforms = [];
  const nXforms = [];
  for (let i = 0; i < fCount; i++) {
    const rr = r * 0.88 * Math.sqrt((i + 0.5) / fCount);
    const a = i * 2.3999632; // góc vàng xếp kín tự nhiên
    const py = Math.cos(a) * rr, pz = Math.sin(a) * rr;
    const protrude = (0.04 + hsh(i, seed + 9) * 0.24) * len;
    fXforms.push({ pos: [protrude * 0.5, py, pz], scale: [1 + protrude / len, 1, 1] });
    if (i % 2 === 0) {
      nXforms.push({
        pos: [(hsh(i, seed + 17) - 0.3) * len * 0.7, py + fRad * 0.88, pz],
        scale: [2.2, 0.7, 0.7],
      });
    }
  }
  const fibers = pattern(ctx, fGeo, fXforms, fiberMat);
  g.add(fibers);
  const nucGeo = new THREE.SphereGeometry(fRad * 0.26, 8, 6);
  g.add(pattern(ctx, nucGeo, nXforms, nucleiMat, { castShadow: false }));

  return {
    g,
    set: {
      value: (v) => {
        const k = clamp(v, 0, 1);
        // Phì đại hoặc co sợi cơ: đường kính sợi đổi theo value
        fibers.scale.set(1, 0.72 + k * 0.42, 0.72 + k * 0.42);
      },
    },
  };
}

/**
 * 9. `bone_section` — Mặt cắt ống xương (vỏ xương đặc `lathe` + mạng bè xương xốp trabecular `pattern`).
 */
export function bone_section(ctx, p = {}) {
  const { THREE } = ctx;
  const tier = detailTier(p.detail);
  const r = p.r ?? 0.12, h = p.h ?? 0.36;
  const seed = p.seed ?? 91;
  const g = ctx.group(ctx.world);
  const corticalMat = getMaterial(ctx, p.material || 'bone_ivory', {
    ...(p.color ? { color: p.color } : {}),
    side: THREE.DoubleSide,
    seed,
  });
  const marrowMat = getMaterial(ctx, 'bone_ivory', { color: '#a89274', roughness: 0.84, seed: seed + 5 });

  // Vỏ xương đặc cắt mở hướng ra trước (+Z) để camera thấy trực tiếp mạng bè xương xốp bên trong
  const shellProf = [
    [r * 0.68, -h * 0.5],
    [r * 0.98, -h * 0.5],
    [r * 1.04, -h * 0.25],
    [r * 0.94, 0],
    [r * 1.02, h * 0.28],
    [r * 1.08, h * 0.5],
    [r * 0.72, h * 0.5],
    [r * 0.66, 0],
    [r * 0.68, -h * 0.5],
  ];
  const shell = new THREE.Mesh(lathe(ctx, shellProf, {
    detail: p.detail,
    phiStart: Math.PI * 0.42,
    phiLength: Math.PI * 1.48,
    smooth: false,
  }), corticalMat);
  shell.castShadow = true; shell.receiveShadow = true;
  g.add(shell);

  // Mạng thanh bè xương xốp (trabeculae) bên trong lõi
  const strutN = [24, 56, 110][tier];
  const strutGeo = new THREE.CylinderGeometry(r * 0.045, r * 0.035, r * 0.68, 6);
  const xfs = [];
  for (let i = 0; i < strutN; i++) {
    const rr = r * 0.52 * Math.sqrt(hsh(i, seed + 1));
    const a = hsh(i, seed + 2) * Math.PI * 2;
    const py = (hsh(i, seed + 3) - 0.5) * h * 0.85;
    xfs.push({
      pos: [Math.cos(a) * rr, py, Math.sin(a) * rr],
      rot: [hsh(i, seed + 4) * Math.PI, hsh(i, seed + 5) * Math.PI, hsh(i, seed + 6) * Math.PI],
      scale: [0.7 + hsh(i, seed + 7) * 0.8, 0.5 + hsh(i, seed + 8) * 0.9, 0.7 + hsh(i, seed + 7) * 0.8],
    });
  }
  const lattice = pattern(ctx, strutGeo, xfs, marrowMat);
  g.add(lattice);

  return {
    g,
    set: {
      value: (v) => {
        // Mật độ xương: điều chỉnh số thanh bè hiển thị (giải thích loãng xương / tăng mật độ)
        lattice.count = Math.max(4, Math.round(strutN * clamp(v, 0.1, 1)));
      },
    },
  };
}

/**
 * 10. `finger` — Ngón tay macro dựng đứng (đầu ngón +y, đệm ngón hướng +z về máy), cỡ thật ~9 cm từ khớp đốt bàn.
 *   lathe có phình ở khớp + nếp gấp khớp ở mặt đệm, móng tay bóng (mặt lưng −z), phần lòng bàn tay phía dưới,
 *   `neighbors: true` thêm 2 ngón bên cạnh. Kênh keyable (set):
 *   wrinkle 0..1 — nếp nhăn do nước: rãnh dọc ở đệm đầu ngón, đệm xẹp nhẹ, da tái;
 *   xray 0..1    — da trong suốt dần, lộ xương đốt ngón + bao khớp đốt bàn–ngón (MCP) có dịch khớp;
 *   gap 0..1     — kéo tách khớp MCP (phóng đại tới ~4 mm để thấy được);
 *   bubble 0..1  — bọt khí hình thành trong dịch khớp khi áp suất tụt (Kawchuk 2015: tiếng "rắc" = bọt hình thành).
 */
export function finger(ctx, p = {}) {
  const { THREE } = ctx;
  const g = ctx.group(ctx.world);
  const seed = p.seed ?? 17;
  const R = 0.0098;
  const skinCol = p.skin || p.color || '#c48b72';
  const skinMat = new THREE.MeshPhysicalMaterial({
    color: new THREE.Color(skinCol), roughness: 0.5, clearcoat: 0.25, clearcoatRoughness: 0.45,
    sheen: 0.6, sheenRoughness: 0.55, sheenColor: new THREE.Color('#ffc9b0'), transparent: false,
  });
  const baseSkin = skinMat.color.clone();
  const nailMat = new THREE.MeshPhysicalMaterial({
    color: new THREE.Color('#e9c3b8'), roughness: 0.18, clearcoat: 1, clearcoatRoughness: 0.08,
  });
  const boneMat = getMaterial(ctx, 'bone_ivory', { seed });
  const fluidMat = new THREE.MeshPhysicalMaterial({
    color: new THREE.Color('#7fc4ff'), roughness: 0.1, transparent: true, opacity: 0.38, depthWrite: false,
    emissive: new THREE.Color('#2f6fae'), emissiveIntensity: 0.25,
  });
  const gasMat = new THREE.MeshPhysicalMaterial({
    color: new THREE.Color('#ffffff'), roughness: 0.05, transparent: true, opacity: 0.85,
    emissive: new THREE.Color('#dff1ff'), emissiveIntensity: 0.9, clearcoat: 1,
  });

  // ---- một ngón: lathe dọc trục y, dẹt nhẹ theo z (ngón thật không tròn đều) ----
  const prof = [
    [R * 1.0, -0.012], [R * 1.06, 0.0], [R * 1.0, 0.012], [R * 0.94, 0.03], [R * 0.99, 0.044],
    [R * 0.92, 0.056], [R * 0.87, 0.067], [R * 0.9, 0.074], [R * 0.84, 0.081], [R * 0.64, 0.0865],
    [R * 0.32, 0.0889], [R * 0.02, 0.0894],
  ];
  const buildDigit = (k, s, withDetail) => {
    const dg = new THREE.Group();
    const geo = lathe(ctx, prof.map(([r, y]) => [r * s, y * k]), { detail: withDetail ? 'macro' : 'mid' });
    geo.scale(1, 1, 0.86);
    // nếp gấp khớp ở mặt đệm (+z): 2 rãnh mảnh tại khớp giữa và khớp xa — luôn có, cho ngón "thật"
    const pos = geo.attributes.position, nrm = geo.attributes.normal;
    for (let i = 0; i < pos.count; i++) {
      const y = pos.getY(i), nz = nrm.getZ(i);
      if (nz <= 0.15) continue;
      let d = 0;
      for (const cy of [0.0425 * k, 0.0465 * k, 0.0675 * k]) d += Math.exp(-(((y - cy) / 0.0009) ** 2));
      const w = 0.00045 * Math.min(1, d) * nz;
      pos.setXYZ(i, pos.getX(i) - nrm.getX(i) * w, y - nrm.getY(i) * w, pos.getZ(i) - nz * w);
    }
    geo.computeVertexNormals();
    const mesh = new THREE.Mesh(geo, skinMat); mesh.castShadow = true; mesh.receiveShadow = true; dg.add(mesh);
    // móng tay: vỏ lathe mỏng phủ mặt lưng (−z) phần đầu ngón
    const nailProf = prof.filter(([, y]) => y >= 0.066 && y <= 0.0875).map(([r, y]) => [r * s * 1.045, y * k]);
    const nail = new THREE.Mesh(lathe(ctx, nailProf, { detail: 'mid', phiStart: Math.PI * 0.72, phiLength: Math.PI * 0.56 }), nailMat);
    nail.scale.set(1, 1, 0.86); dg.add(nail);
    return { dg, geo, mesh };
  };

  const lift = new THREE.Group(); g.add(lift);                 // phần ngón bị kéo khi `gap`
  const main = buildDigit(1, 1, true); lift.add(main.dg);
  if (p.neighbors) {
    [[-0.021, 0.93, 0.95, -0.05], [0.021, 0.9, 0.93, 0.06]].forEach(([x, k, s, rz]) => {
      const n = buildDigit(k, s, false); n.dg.position.set(x, -0.002, -0.002); n.dg.rotation.z = rz; g.add(n.dg);
    });
  }
  // lòng bàn tay phía dưới (máy cận thường cắt khỏi khung; đủ để ngón không "mọc từ hư không")
  const palmGeo = new THREE.SphereGeometry(1, 40, 24); palmGeo.scale(0.05, 0.1, 0.017);
  const palm = new THREE.Mesh(palmGeo, skinMat); palm.position.set(0, -0.094, -0.002); palm.castShadow = true; g.add(palm);

  // ---- bên trong (xray): xương đốt ngón + đầu xương bàn + bao khớp MCP + bọt khí ----
  const inner = new THREE.Group(); inner.visible = false; g.add(inner);
  const boneSeg = (y0, y1, r0, r1) => {
    const b = new THREE.Mesh(lathe(ctx, [[r0 * 0.8, y0], [r0, y0 + 0.002], [r1 * 0.85, (y0 + y1) / 2], [r1, y1 - 0.002], [r1 * 0.8, y1]], { detail: 'mid' }), boneMat);
    return b;
  };
  const phal = new THREE.Group(); lift.add(phal); phal.visible = false;
  phal.add(boneSeg(0.0035, 0.041, 0.0052, 0.0044), boneSeg(0.0465, 0.066, 0.0042, 0.0036), boneSeg(0.0705, 0.084, 0.0034, 0.0022));
  const meta = new THREE.Mesh(lathe(ctx, [[0.0045, -0.05], [0.0047, -0.02], [0.0058, -0.006], [0.0042, -0.0012], [0.0001, -0.0006]], { detail: 'mid' }), boneMat);
  inner.add(meta);
  const capsule = new THREE.Mesh(new THREE.SphereGeometry(1, 32, 20), fluidMat); inner.add(capsule);
  capsule.name = 'subject_focus';   // story_film: chủ thể để phụ đề né khi X-quang = khoang khớp, không phải cả bàn tay
  const gas = new THREE.Mesh(new THREE.SphereGeometry(1, 28, 18), gasMat); gas.visible = false; inner.add(gas);

  const S = { wrinkle: 0, xray: 0, gap: 0, bubble: 0 };
  const geoBase = Float32Array.from(main.geo.attributes.position.array);
  const nrmBase = Float32Array.from(main.geo.attributes.normal.array);
  const applyWrinkle = () => {
    const W = clamp(S.wrinkle), a = main.geo.attributes.position.array;
    for (let i = 0; i < a.length / 3; i++) {
      const bx = geoBase[i * 3], by = geoBase[i * 3 + 1], bz = geoBase[i * 3 + 2];
      const nx = nrmBase[i * 3], ny = nrmBase[i * 3 + 1], nz = nrmBase[i * 3 + 2];
      let d = 0;
      if (W > 0 && by > 0.044) {
        const padw = Math.max(0, nz) ** 0.6 * 0.85 + 0.15;
        const reach = by > 0.066 ? 1 : 0.45 * (by - 0.044) / 0.022;          // đầu ngón nhăn nhất, đốt giữa nhẹ
        const ridge = 0.5 + 0.5 * Math.sin((bx / R) * 8.5 + 0.7 * Math.sin(by * 700 + seed) + seed);
        d = -W * R * (0.03 + 0.075 * padw * reach * ridge ** 2.2);
      }
      a[i * 3] = bx + nx * d; a[i * 3 + 1] = by + ny * d; a[i * 3 + 2] = bz + nz * d;
    }
    main.geo.attributes.position.needsUpdate = true; main.geo.computeVertexNormals();
    skinMat.color.copy(baseSkin).lerp(new THREE.Color('#dcb5a8'), 0.4 * W);
  };
  const applyInside = () => {
    const X = clamp(S.xray), G = clamp(S.gap), B = clamp(S.bubble);
    skinMat.transparent = X > 0.01; skinMat.opacity = 1 - 0.8 * X; skinMat.depthWrite = X < 0.5;
    inner.visible = X > 0.02; phal.visible = X > 0.02;
    lift.position.y = 0.004 * G;
    const gapY = 0.004 * G;
    capsule.position.set(0, 0.0012 + gapY / 2, 0); capsule.scale.set(0.0072, 0.0058 + gapY / 2, 0.0066);
    gas.visible = B > 0.01;
    const gr = 0.0032 * B; gas.position.set(0, 0.0012 + gapY / 2, 0.0004); gas.scale.set(gr, gr * 0.8, gr * 0.9);
  };
  if (p.wrinkle) { S.wrinkle = p.wrinkle; applyWrinkle(); }
  ['xray', 'gap', 'bubble'].forEach((k) => { if (p[k] !== undefined) S[k] = p[k]; });
  applyInside();
  return {
    g,
    set: {
      wrinkle: (v) => { if (Math.abs(v - S.wrinkle) > 1e-4) { S.wrinkle = v; applyWrinkle(); } },
      xray: (v) => { S.xray = v; applyInside(); },
      gap: (v) => { S.gap = v; applyInside(); },
      bubble: (v) => { S.bubble = v; applyInside(); },
    },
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

/**
 * 12. `food_block` — Khối thức ăn cắt đôi (mặt cắt hướng +z về máy), cỡ mặc định 18 × 12 × 16 cm (khối đồ ăn đông lạnh lớn — đủ dày để còn lõi lạnh).
 *   Mặt cắt tô màu theo độ sâu tính từ bề mặt: lớp vỏ dày `shell_in` inch (mặc định 1.25) nóng cam, lõi xanh lạnh.
 *   Kênh keyable: heat 0..1 — lớp vỏ nóng dần (vi sóng chỉ vào ~1–1,5 inch); conduct 0..1 — nhiệt lan dần vào lõi
 *   (crust_heat 0..1 tuỳ chọn: vỏ ngoài ấm theo heat; mặc định 0)
 *   (dẫn nhiệt), 1 = chín đều. Vỏ ngoài + mặt dưới màu thức ăn (`color`), mặt cắt đọc nhiệt.
 */
export function food_block(ctx, p = {}) {
  const { THREE } = ctx;
  const g = ctx.group(ctx.world);
  const [W, H, D] = p.size || [0.18, 0.12, 0.16];
  const shell = (p.shell_in ?? 1.25) * 0.0254;
  const crust = new THREE.Color(p.color || '#6e4127');
  const cold = new THREE.Color(p.cold || '#5d8fc9'), raw = new THREE.Color(p.raw || '#c9a27c');
  const hot = new THREE.Color(p.hot || '#ff7a1f');
  const bodyMat = new THREE.MeshStandardMaterial({ color: crust.clone(), roughness: 0.78 });
  const crustHeat = clamp(p.crust_heat ?? 0);
  const half = new THREE.Mesh(new THREE.BoxGeometry(W, H, D / 2, 1, 1, 1), bodyMat);
  half.position.z = -D / 4; half.castShadow = true; half.receiveShadow = true; g.add(half);
  // mặt cắt: lưới mịn, màu đỉnh theo khoảng cách tới mép (x, y) — đáy nằm trên đĩa nên mép dưới cũng tính
  const N = 48;
  const faceGeo = new THREE.PlaneGeometry(W * 0.998, H * 0.998, N, Math.round(N * H / W));
  const cols = new Float32Array(faceGeo.attributes.position.count * 3);
  faceGeo.setAttribute('color', new THREE.BufferAttribute(cols, 3));
  const faceMat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.62 });
  const face = new THREE.Mesh(faceGeo, faceMat); face.position.z = 0.0005; g.add(face);
  const S = { heat: 0, conduct: 0 };
  const c = new THREE.Color();
  const apply = () => {
    const pos = faceGeo.attributes.position, Hh = clamp(S.heat), Cc = clamp(S.conduct);
    const maxDepth = Math.min(W, H) / 2;
    const front = shell + (maxDepth - shell + 0.004) * Cc;          // biên nóng lan vào trong theo `conduct`
    for (let i = 0; i < pos.count; i++) {
      const x = pos.getX(i), y = pos.getY(i);
      const depth = Math.min(W / 2 - Math.abs(x), H / 2 - Math.abs(y));
      const t = Hh * (1 - THREE.MathUtils.smoothstep(depth, front - 0.006, front + 0.006));
      c.copy(cold).lerp(raw, Math.min(1, Cc * 0.6)).lerp(hot, t);
      const grain = 0.94 + 0.12 * hsh(i, 41);                       // vân hạt thức ăn, tất định
      cols[i * 3] = c.r * grain; cols[i * 3 + 1] = c.g * grain; cols[i * 3 + 2] = c.b * grain;
    }
    faceGeo.attributes.color.needsUpdate = true;
    // crust_heat (tuỳ chọn, mặc định 0 = vỏ giữ màu cũ): vỏ ngoài ấm dần theo heat để "mép nóng" đọc được từ bên ngoài
    if (crustHeat > 0) bodyMat.color.copy(crust).lerp(hot, Hh * crustHeat);
  };
  if (p.heat !== undefined) S.heat = p.heat;
  if (p.conduct !== undefined) S.conduct = p.conduct;
  apply();
  return {
    g,
    set: {
      heat: (v) => { S.heat = v; apply(); },
      conduct: (v) => { S.conduct = v; apply(); },
    },
  };
}

// ============================================================================
// Vòng 2 tuần 27 (story_film, S6) — 3 vật mới theo review: não có nếp cuộn thật (không phải cục u), bát thức ăn thật có
// mặt cắt nhiệt (không phải hộp), phân tử nước H₂O (O đỏ + 2 H trắng, góc 104.5°) xoay theo điện trường vi ba.
// ============================================================================

/**
 * 13. `brain_v2` — Hai bán cầu có hồi/rãnh uốn khúc (dời đỉnh theo đường đồng mức của trường sin cuộn), rãnh liên bán cầu,
 *     tiểu não với lá (folia) nằm ngang mịn, cuống não. `highlight`: "cerebellum" | "somatosensory" | "motor" → vùng đó phát
 *     sáng theo `value` (0..1). `cut: true` bỏ nửa trái để nhìn mặt trong. Kênh: value, highlight_glow.
 */
export function brain_v2(ctx, p = {}) {
  const { THREE } = ctx;
  const tier = detailTier(p.detail);
  const r = p.r ?? 0.12;
  const g = ctx.group(ctx.world);
  const core = new THREE.Group(); core.position.y = r * 0.95; g.add(core);
  const tissue = new THREE.MeshPhysicalMaterial({ color: p.color || '#e6b3a6', roughness: 0.5, sheen: 0.6, sheenColor: new THREE.Color('#ffd9cf'), clearcoat: 0.25, clearcoatRoughness: 0.5 });
  const hiCol = new THREE.Color(resolveRoleColor(ctx, p.highlight_color || 'hot', '#ff8a3d'));
  const seg = [64, 112, 160][tier];
  const gyri = (x, y, z) => {
    // hai tầng: rãnh lớn (rãnh trung tâm/thuỳ) + hồi nhỏ uốn khúc; rãnh = đường đồng mức v ≈ 0 (hẹp, sâu), hồi = gờ tròn
    const k = 13 / r, k2 = 6 / r;
    const v = Math.sin(k * x + 2.4 * Math.sin(k * 0.7 * z + 1.3)) + Math.sin(k * 0.95 * y + 2.2 * Math.sin(k * 0.9 * x))
      + Math.sin(k * 1.1 * z + 2.0 * Math.sin(k * 0.8 * y + 0.7));
    const big = Math.abs(Math.sin(k2 * z + 1.6 * Math.sin(k2 * 1.2 * y)));
    const a = Math.abs(v);
    const small = a < 0.42 ? -1 + (a / 0.42) ** 2 * 0.9 : -0.1 + 0.35 * Math.sqrt(Math.min(1, (a - 0.42) / 1.4));
    return small * 0.8 + (big < 0.08 ? -1.4 * (1 - big / 0.08) : 0);
  };
  const hemis = [];
  for (const s of p.cut ? [1] : [-1, 1]) {
    const geo = new THREE.SphereGeometry(r * 0.56, seg, Math.round(seg * 0.7));
    geo.scale(0.78, 0.82, 1.16);
    const pos = geo.attributes.position, n = new THREE.Vector3();
    for (let i = 0; i < pos.count; i++) {
      let x = pos.getX(i), y = pos.getY(i), z = pos.getZ(i);
      if (x * -1 > 0) x *= 0.18 + 0.82 * clamp(1 + x / (r * 0.02));   // mặt trong phẳng (rãnh liên bán cầu)
      if (y < -r * 0.2) y = -r * 0.2 + (y + r * 0.2) * 0.45;          // đáy thuỳ thái dương bằng
      n.set(x, y, z).normalize();
      const d = gyri(x + s * 0.37 * r, y, z) * r * 0.035;
      pos.setXYZ(i, x + n.x * d, y + n.y * d, z + n.z * d);
    }
    geo.computeVertexNormals();
    const cols = new Float32Array(pos.count * 3).fill(1);
    geo.setAttribute('color', new THREE.BufferAttribute(cols, 3));
    const m = new THREE.Mesh(geo, tissue.clone()); m.material.vertexColors = true;
    m.position.set(s * r * 0.3, r * 0.05, 0); m.scale.x = s;
    m.castShadow = true; m.receiveShadow = true; core.add(m); hemis.push(m);
  }
  // tiểu não: lá ngang mịn
  const cbGeo = new THREE.SphereGeometry(r * 0.3, seg, Math.round(seg * 0.8));
  cbGeo.scale(1.45, 0.7, 0.85);
  { const pos = cbGeo.attributes.position, n = new THREE.Vector3();
    for (let i = 0; i < pos.count; i++) {
      const x = pos.getX(i), y = pos.getY(i), z = pos.getZ(i);
      n.set(x, y, z).normalize();
      const d = (Math.abs(Math.sin((y * 1.2 + z * 0.35) * (46 / r))) - 0.6) * r * 0.012 - (Math.abs(x) < r * 0.03 ? r * 0.02 : 0);
      pos.setXYZ(i, x + n.x * d, y + n.y * d, z + n.z * d);
    }
    cbGeo.computeVertexNormals(); }
  const cbMat = new THREE.MeshPhysicalMaterial({ color: p.cerebellum_color || '#d9a497', roughness: 0.55, sheen: 0.5, sheenColor: new THREE.Color('#ffd9cf') });
  const cb = new THREE.Mesh(cbGeo, cbMat); cb.position.set(0, -r * 0.3, -r * 0.44); cb.castShadow = true; core.add(cb);
  const stem = new THREE.Mesh(new THREE.CylinderGeometry(r * 0.1, r * 0.075, r * 0.5, 20), cbMat);
  stem.position.set(0, -r * 0.55, -r * 0.2); stem.rotation.x = 0.28; core.add(stem);
  // vùng sáng: tô màu đỉnh (vỏ não) hoặc emissive (tiểu não)
  const which = p.highlight || null;
  const inBand = (x, y, z) => {
    if (which === 'somatosensory') return y > -r * 0.05 && Math.abs(z - (-r * 0.06)) < r * 0.09;
    if (which === 'motor') return y > -r * 0.05 && Math.abs(z - r * 0.08) < r * 0.08;
    return false;
  };
  const S = { glow: p.value ?? 0 };
  const apply = () => {
    const k = clamp(S.glow);
    if (which === 'cerebellum') { cbMat.emissive.copy(hiCol).multiplyScalar(0.55 * k); return; }
    for (const m of hemis) {
      const geo = m.geometry, pos = geo.attributes.position, col = geo.attributes.color;
      for (let i = 0; i < pos.count; i++) {
        const on = inBand(pos.getX(i), pos.getY(i), pos.getZ(i)) ? k : 0;
        col.setXYZ(i, 1 + (hiCol.r - 1) * on * 0.8, 1 + (hiCol.g - 1) * on * 0.8, 1 + (hiCol.b - 1) * on * 0.8);
      }
      col.needsUpdate = true;
      m.material.emissive.copy(hiCol).multiplyScalar(0.0);
    }
  };
  apply();
  return { g, set: { value: (v) => { S.glow = Number(v) || 0; apply(); }, highlight_glow: (v) => { S.glow = Number(v) || 0; apply(); } } };
}

/**
 * 14. `dish` — Bát sứ thật (tròn xoay, vành dày, đáy kê) đựng món hầm/lasagna: mặt trên gồ ghề có lớp sốt + phô mai.
 *     `cut: true` cắt đôi để thấy mặt cắt: lớp ngoài ~`shell_in` inch nóng trước (`heat`), rồi nóng lan vào trong bằng dẫn
 *     nhiệt (`conduct`) — cùng kênh với food_block. `food`: "stew" | "lasagna" | "soup".
 */
export function dish(ctx, p = {}) {
  const { THREE } = ctx;
  const R = p.r ?? 0.085, Hb = p.h ?? 0.07, wall = R * 0.08;
  const g = ctx.group(ctx.world);
  const ceramic = getMaterial(ctx, 'plastic_matte', { color: p.color || '#efe9df', roughness: 0.32, clearcoat: 0.8, clearcoatRoughness: 0.15, seed: 77 });
  const outer = [[R * 0.52, 0], [R * 0.56, Hb * 0.04], [R * 0.6, Hb * 0.06], [R * 0.82, Hb * 0.3], [R * 0.97, Hb * 0.75], [R, Hb]];
  const inner = [[R - wall, Hb * 0.98], [R * 0.86, Hb * 0.62], [R * 0.66, Hb * 0.25], [R * 0.4, Hb * 0.12], [0.0001, Hb * 0.11]];
  const prof = [...outer, ...inner];
  const cut = Boolean(p.cut);
  // cắt đôi: giữ nửa sau (z ≤ 0) để mặt cắt z = 0 quay về phía máy
  const phiStart = cut ? Math.PI / 2 : 0, phiLength = cut ? Math.PI : Math.PI * 2;
  const bowl = new THREE.Mesh(lathe(ctx, prof, { detail: p.detail ?? 'mid', smooth: false, phiStart, phiLength }), ceramic);
  bowl.material.side = THREE.DoubleSide; bowl.castShadow = true; bowl.receiveShadow = true; g.add(bowl);
  // lòng bát ở độ cao y → bán kính trong
  const innerR = (y) => {
    for (let i = 0; i < inner.length - 1; i++) {
      const [r0, y0] = inner[i + 1], [r1, y1] = inner[i];
      if (y >= y0 && y <= y1) return r0 + (r1 - r0) * (y - y0) / Math.max(1e-6, y1 - y0);
    }
    return y > inner[0][1] ? inner[0][0] : 0;
  };
  const food = String(p.food || 'stew');
  const fill = Hb * (p.fill ?? 0.82), yBot = Hb * 0.11;
  const sauce = new THREE.Color(food === 'lasagna' ? '#b8401f' : food === 'soup' ? '#c9822d' : '#8f3f1d');
  const cheese = new THREE.Color(food === 'lasagna' ? '#f0c75e' : '#d98a3a');
  // mặt trên món ăn: đĩa lưới gồ ghề tô màu theo vệt
  const topR = innerR(fill) * 0.995;
  // lưới vuông dày, đỉnh ngoài vòng tròn kéo về mép (không dùng CircleGeometry: chỉ có tia → vệt "nan quạt")
  const tg = new THREE.PlaneGeometry(2 * topR, cut ? topR : 2 * topR, 80, cut ? 40 : 80);
  tg.rotateX(-Math.PI / 2);
  if (cut) tg.translate(0, 0, -topR / 2);
  { const pos = tg.attributes.position, cols = new Float32Array(pos.count * 3), c = new THREE.Color();
    for (let i = 0; i < pos.count; i++) {
      let x = pos.getX(i), z = pos.getZ(i);
      const L = Math.max(Math.abs(x), Math.abs(z)) / topR, rr0 = Math.hypot(x, z) / topR;
      if (rr0 > 1e-6) { const sc = L / rr0; x *= sc; z *= sc; pos.setX(i, x); pos.setZ(i, z); }   // vuông → tròn
      const rr = Math.hypot(x, z) / topR;
      const bump = (Math.sin(x * 160 + Math.sin(z * 120)) * Math.sin(z * 140 + Math.sin(x * 90)) * 0.5 + 0.5);
      pos.setY(i, fill + bump * Hb * 0.06 * (1 - rr * rr));
      const k = clamp(bump * 1.2 - 0.2);
      c.copy(sauce).lerp(cheese, food === 'soup' ? 0.2 * k : k);
      cols[i * 3] = c.r; cols[i * 3 + 1] = c.g; cols[i * 3 + 2] = c.b;
    }
    tg.setAttribute('color', new THREE.BufferAttribute(cols, 3)); tg.computeVertexNormals(); }
  const topMat = new THREE.MeshPhysicalMaterial({ vertexColors: true, roughness: 0.45, clearcoat: 0.5, clearcoatRoughness: 0.35 });
  const top = new THREE.Mesh(tg, topMat); top.receiveShadow = true; g.add(top);
  const S = { heat: p.heat ?? 0, conduct: p.conduct ?? 0 };
  let apply = () => {};
  if (cut) {
    // mặt cắt (mặt phẳng z = 0, x ∈ [-r(y), r(y)]) — lưới dày, đỉnh ngoài biên kéo về biên bát
    const N = 64, M = 32;
    const fg = new THREE.PlaneGeometry(2, 1, N, M);
    const pos = fg.attributes.position;
    for (let i = 0; i < pos.count; i++) {
      const u = pos.getX(i) / 2 + 0.5, v = pos.getY(i) + 0.5, y = yBot + (fill - yBot) * v;
      pos.setXYZ(i, (u * 2 - 1) * innerR(y) * 0.995, y, 0.0004);
    }
    const cols = new Float32Array(pos.count * 3);
    fg.setAttribute('color', new THREE.BufferAttribute(cols, 3));
    const face = new THREE.Mesh(fg, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.6, side: THREE.DoubleSide }));
    face.rotation.y = 0; g.add(face);
    const cold = new THREE.Color(p.cold || '#5d8fc9'), raw = new THREE.Color(food === 'lasagna' ? '#d9a066' : '#a9603a');
    const hot = new THREE.Color(p.hot || '#ff7a1f'), c = new THREE.Color();
    const shell = (p.shell_in ?? 0.8) * 0.0254;
    apply = () => {
      const Hh = clamp(S.heat), Cc = clamp(S.conduct), maxD = Math.max(R * 0.5, fill - yBot);
      const front = shell + (maxD - shell + 0.004) * Cc;
      for (let i = 0; i < pos.count; i++) {
        const x = pos.getX(i), y = pos.getY(i);
        const depth = Math.min(innerR(y) - Math.abs(x), fill - y, y - yBot + 0.004);
        const t = Hh * (1 - THREE.MathUtils.smoothstep(depth, front - 0.005, front + 0.005));
        const layer = food === 'lasagna' ? (Math.sin(y / (Hb * 0.11) * Math.PI) > 0.6 ? 0.88 : 1.04) : (0.94 + 0.12 * hsh(i, 41));
        c.copy(cold).lerp(raw, Math.min(1, Cc * 0.6 + 0.25)).lerp(hot, t);
        cols[i * 3] = c.r * layer; cols[i * 3 + 1] = c.g * layer; cols[i * 3 + 2] = c.b * layer;
      }
      fg.attributes.color.needsUpdate = true;
    };
    apply();
  }
  if (p.steam !== false && !cut) {
    // hơi nóng: vài dải mờ trong suốt (tĩnh theo hình, động theo `heat` qua độ mờ — không nhấp nháy)
    const sm = new THREE.MeshBasicMaterial({ color: '#ffffff', transparent: true, opacity: 0, depthWrite: false });
    for (let k = 0; k < 3; k++) {
      const c3 = new THREE.CatmullRomCurve3([0, 1, 2, 3].map((j) => new THREE.Vector3((k - 1) * R * 0.35 + Math.sin(j * 1.7 + k) * R * 0.12, fill + Hb * 0.1 + j * Hb * 0.55, Math.cos(j + k) * R * 0.08)));
      const st = new THREE.Mesh(new THREE.TubeGeometry(c3, 24, R * 0.05, 8, false), sm); g.add(st);
    }
    const prev = apply;
    apply = () => { prev(); sm.opacity = 0.22 * clamp(S.heat); };
    apply();
  }
  return { g, set: { heat: (v) => { S.heat = Number(v) || 0; apply(); }, conduct: (v) => { S.conduct = Number(v) || 0; apply(); } } };
}

/**
 * 15. `water_molecules` — lưới phân tử H₂O (O đỏ r 0.152 Å : H trắng r 0.12 Å, góc 104.5°) trong món ăn; `field` (-1..1)
 *     = hướng điện trường vi ba: mỗi phân tử (lưỡng cực) xoay theo trường với trễ ngẫu nhiên nhỏ; `heat` (0..1) = dao động
 *     nhiệt hỗn loạn tăng dần. Instanced (≤ 400 phân tử). Kích thước toàn khối `size` (m, cảnh cận vi mô).
 */
export function water_molecules(ctx, p = {}) {
  const { THREE } = ctx;
  const n = Math.max(8, Math.min(400, Math.round(p.count ?? 90)));
  const size = p.size ?? 0.5, rO = size * 0.045, rH = rO * 0.62, bond = rO * 1.55, ang = 104.5 * Math.PI / 180;
  const g = ctx.group(ctx.world);
  const mO = new THREE.InstancedMesh(new THREE.SphereGeometry(rO, 24, 16), new THREE.MeshPhysicalMaterial({ color: resolveRoleColor(ctx, p.o_color || 'danger', '#e0473a'), roughness: 0.35, clearcoat: 0.6 }), n);
  const mH = new THREE.InstancedMesh(new THREE.SphereGeometry(rH, 20, 14), new THREE.MeshPhysicalMaterial({ color: '#f4f6fa', roughness: 0.35, clearcoat: 0.6 }), n * 2);
  mO.castShadow = mH.castShadow = true;
  g.add(mO, mH);
  const base = [];
  const cols = Math.ceil(Math.cbrt(n * 2)), rowsY = Math.ceil(n / (cols * Math.ceil(cols / 2)));
  for (let i = 0; i < n; i++) {
    const ix = i % cols, iz = Math.floor(i / cols) % Math.ceil(cols / 2), iy = Math.floor(i / (cols * Math.ceil(cols / 2)));
    base.push({
      x: (ix / Math.max(1, cols - 1) - 0.5) * size + (hsh(i, 3) - 0.5) * size * 0.08,
      y: (iy / Math.max(1, rowsY)) * size * 0.6 + size * 0.06 + (hsh(i, 5) - 0.5) * size * 0.05,
      z: (iz / Math.max(1, Math.ceil(cols / 2) - 1) - 0.5) * size * 0.5 + (hsh(i, 7) - 0.5) * size * 0.08,
      a0: hsh(i, 11) * Math.PI * 2, lag: hsh(i, 13) * 0.6, ph: hsh(i, 17) * Math.PI * 2,
    });
  }
  const S = { field: p.field ?? 0, heat: p.heat ?? 0, f: 0 };
  const M4 = new THREE.Matrix4(), Q = new THREE.Quaternion(), E = new THREE.Euler(), V = new THREE.Vector3(), one = new THREE.Vector3(1, 1, 1);
  const hOff = [new THREE.Vector3(Math.sin(ang / 2) * bond, -Math.cos(ang / 2) * bond, 0), new THREE.Vector3(-Math.sin(ang / 2) * bond, -Math.cos(ang / 2) * bond, 0)];
  const apply = () => {
    const fps = ctx.fps || 30, t = S.f / fps, F = clamp(S.field, -1, 1), Hh = clamp(S.heat);
    base.forEach((b, i) => {
      // góc lưỡng cực: nghiêng về hướng trường (F>0: O lên trên; F<0: O xuống) — trễ theo lag; nhiệt thêm rung chậm 0.7 Hz
      const align = F * (1 - b.lag * 0.5);
      const rz = (1 - Math.abs(align)) * b.a0 + (align >= 0 ? 0 : Math.PI) * Math.abs(align) + Hh * 0.5 * Math.sin(t * 0.7 * Math.PI * 2 + b.ph);
      const ry = b.a0 * 0.7 + Hh * 0.4 * Math.sin(t * 0.55 * Math.PI * 2 + b.ph * 1.3);
      E.set(0, ry, rz); Q.setFromEuler(E);
      const jx = Hh * size * 0.012 * Math.sin(t * 0.9 * Math.PI * 2 + b.ph), jy = Hh * size * 0.012 * Math.cos(t * 0.8 * Math.PI * 2 + b.ph * 0.7);
      V.set(b.x + jx, b.y + jy, b.z); M4.compose(V, Q, one); mO.setMatrixAt(i, M4);
      hOff.forEach((h, k) => { const hp = h.clone().applyQuaternion(Q).add(V); M4.compose(hp, Q, one); mH.setMatrixAt(i * 2 + k, M4); });
    });
    mO.instanceMatrix.needsUpdate = true; mH.instanceMatrix.needsUpdate = true;
  };
  apply();
  return { g, tick: (f) => { S.f = f; apply(); }, set: { field: (v) => { S.field = Number(v) || 0; apply(); }, heat: (v) => { S.heat = Number(v) || 0; apply(); } } };
}

/**
 * 16. `retina_cones` — Khảm tế bào cảm quang võng mạc (thay hình nón kem): mỗi tế bào nón = đoạn ngoài thuôn gồm các đĩa
 *     màng xếp chồng + đoạn trong hình bầu + nhân + sợi trục xuống lớp dưới; xen tế bào que mảnh. 3 loại S/M/L tô nhẹ
 *     xanh dương / lục / đỏ; kênh `l`, `m`, `s` (0..1) = mức kích thích → đoạn ngoài phát sáng màu loại đó.
 */
export function retina_cones(ctx, p = {}) {
  const { THREE } = ctx;
  const n = Math.max(3, Math.min(24, Math.round(p.count ?? 9)));
  const H = p.h ?? 0.22, r = H * 0.11;
  const g = ctx.group(ctx.world);
  const COL = { l: '#ff5a3c', m: '#46d65a', s: '#4a6dff' };
  const order = p.order || ['l', 'm', 's', 'l', 'm', 'l', 's', 'm', 'l', 'm', 'l', 's', 'm', 'l', 'm', 'l', 'm', 's', 'l', 'm', 'l', 's', 'm', 'l'];
  const mats = {};
  for (const k of ['l', 'm', 's']) {
    mats[k] = new THREE.MeshPhysicalMaterial({ color: new THREE.Color(COL[k]).lerp(new THREE.Color('#f2e6dc'), 0.55), roughness: 0.4, sheen: 0.5, emissive: new THREE.Color(COL[k]), emissiveIntensity: 0 });
  }
  const body = new THREE.MeshPhysicalMaterial({ color: '#f0d9cc', roughness: 0.5, sheen: 0.4, transmission: 0.15, thickness: 0.01 });
  const nuc = new THREE.MeshStandardMaterial({ color: '#8a5a7a', roughness: 0.6 });
  const rodM = new THREE.MeshPhysicalMaterial({ color: '#d9c7d2', roughness: 0.5 });
  const sp = r * 3.1;
  for (let i = 0; i < n; i++) {
    const k = order[i % order.length], x = (i - (n - 1) / 2) * sp, z = (hsh(i, 5) - 0.5) * r * 1.2;
    const cell = new THREE.Group(); cell.position.set(x, 0, z); g.add(cell);
    // đoạn ngoài: chồng đĩa thuôn (cone thật)
    const nd = 9;
    for (let d = 0; d < nd; d++) {
      const t = d / (nd - 1), rr = r * (0.95 - 0.6 * t);
      const disc = new THREE.Mesh(new THREE.CylinderGeometry(rr, rr * 1.04, H * 0.028, 20), mats[k]);
      disc.position.y = H * (0.62 + 0.3 * t); cell.add(disc);
    }
    const inner = new THREE.Mesh(new THREE.SphereGeometry(r * 1.05, 20, 14), body); inner.scale.set(1, 1.7, 1); inner.position.y = H * 0.48; cell.add(inner);
    const nu = new THREE.Mesh(new THREE.SphereGeometry(r * 0.7, 16, 12), nuc); nu.position.y = H * 0.27; cell.add(nu);
    const ax = new THREE.Mesh(new THREE.CylinderGeometry(r * 0.18, r * 0.24, H * 0.25, 10), body); ax.position.y = H * 0.12; cell.add(ax);
    const foot = new THREE.Mesh(new THREE.SphereGeometry(r * 0.35, 12, 8), body); foot.position.y = 0.0; foot.scale.set(1.4, 0.6, 1.4); cell.add(foot);
    cell.userData.kind = k;
    if (i < n - 1) {   // tế bào que mảnh xen giữa
      const rod = new THREE.Mesh(new THREE.CylinderGeometry(r * 0.32, r * 0.32, H * 0.85, 12), rodM);
      rod.position.set(x + sp / 2, H * 0.5, z + r * 0.6); g.add(rod);
    }
  }
  g.traverse((o) => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } });
  const S = { l: p.l ?? 0, m: p.m ?? 0, s: p.s ?? 0 };
  const apply = () => { for (const k of ['l', 'm', 's']) mats[k].emissiveIntensity = 1.6 * clamp(S[k]); };
  apply();
  return { g, set: { l: (v) => { S.l = Number(v) || 0; apply(); }, m: (v) => { S.m = Number(v) || 0; apply(); }, s: (v) => { S.s = Number(v) || 0; apply(); } } };
}

export const HEROES = {
  tire,
  bolt,
  coin,
  phone,
  bulb,
  ice_cube,
  water_drop,
  muscle_fiber,
  bone_section,
  finger,
  subpixel_grid,
  food_block,
  brain_v2,
  dish,
  water_molecules,
  retina_cones,
};
