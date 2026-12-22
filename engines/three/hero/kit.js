// Bộ dựng hình dùng chung của hero (tiện, vát, hao mòn, sợi) — tách từ engines/three/hero.js (PHẦN F2); hero.js vẫn là cửa vào và re-export.
import { hsh } from '../materials.js';

export const DETAIL_LEVELS = ['far', 'mid', 'macro'];

export const detailTier = (d) => (d === 'far' ? 0 : d === 'macro' ? 2 : 1);
export const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));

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
export function roundedRectShape(THREE, w, h, r) {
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
