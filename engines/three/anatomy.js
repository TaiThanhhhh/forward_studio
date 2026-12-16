// PHẦN B5 — Bộ dựng cơ thể người cắt bổ có tham số (type: "body").
// Đọc thông số cơ quan từ config/anatomy.json (ctx.job.anatomy); nếu đã nạp BodyParts3D sẽ ưu tiên lưới thật
// ghép đúng toạ độ gốc rồi co giãn vào thân; chưa nạp thì dựng thủ tục chất lượng cao từ hero.js.
// Hỗ trợ chuyển động sinh lý: phổi phồng-xẹp + cơ hoành lên-xuống, dịch dạ dày sóng sánh khi chạy,
// hai lớp màng bụng (peritoneum) trượt cọ và đỏ dần tại vùng ma sát.

import * as HERO from './hero.js';
import * as MODELS from './models.js';

const FALLBACK_TORSO = {
  height_m: 1.72,
  torso_bottom_y: 0.78,
  torso_top_y: 1.46,
  chest_w: 0.36,
  chest_d: 0.22,
  waist_w: 0.29,
  waist_d: 0.19,
  hip_w: 0.33,
  shell_color: '#e8c4b0',
  shell_opacity: 0.24,
};

function organMat(ctx, spec, isFocus, hasFocus) {
  const { THREE } = ctx;
  const col = new THREE.Color(spec.color || '#d87a7a');
  const accent = new THREE.Color((ctx.world && ctx.world.accent) || '#F2A33A');
  let opacity = spec.opacity ?? 0.9;
  if (hasFocus && !isFocus) opacity = Math.min(opacity, 0.34);
  if (isFocus) opacity = Math.max(opacity, 0.92);
  const transparent = opacity < 0.98;

  // Thử lấy chất liệu PBR từ materials3d nếu có, rồi clone chỉnh màu/độ trong/emissive cho focus
  let m;
  // E2: bật chất liệu sống → cơ quan dùng preset ướt/niêm mạc/xương (config/materials3d.json → anatomy_map)
  const lv = ctx.job && ctx.job.materials3d_living;
  const matName = lv && lv.anatomy_map && lv.anatomy_map[spec.material] ? lv.anatomy_map[spec.material] : spec.material;
  if (ctx.pbr && matName && (matName !== spec.material
      || (spec.material !== 'translucent_membrane' && spec.material !== 'soft_tissue'))) {
    try {
      const base = ctx.pbr(matName, { color: spec.color });
      m = base.clone ? base.clone() : base;
    } catch (_) {
      m = null;
    }
  }
  if (!m) {
    m = new THREE.MeshPhysicalMaterial({
      color: isFocus ? col.clone().lerp(accent, 0.22) : col,
      roughness: spec.material === 'bone' ? 0.55 : spec.material === 'translucent_membrane' ? 0.22 : 0.34,
      metalness: 0.02,
      clearcoat: spec.material === 'bone' ? 0.12 : 0.45,
      clearcoatRoughness: 0.25,
      transparent,
      opacity,
      depthWrite: !transparent || opacity > 0.75,
      side: spec.material === 'translucent_membrane' ? THREE.DoubleSide : THREE.FrontSide,
    });
  } else {
    m.color = isFocus ? col.clone().lerp(accent, 0.22) : col;
    m.transparent = transparent;
    m.opacity = opacity;
    m.depthWrite = !transparent || opacity > 0.75;
  }
  if (isFocus) {
    m.emissive = accent.clone().lerp(col, 0.35);
    m.emissiveIntensity = 0.38;
  } else if (hasFocus) {
    m.emissive = new THREE.Color(0x000000);
    m.emissiveIntensity = 0.0;
  } else {
    m.emissive = col.clone();
    m.emissiveIntensity = 0.06;
  }
  return m;
}

function buildTorsoShell(ctx, torso, cut, skinColor, bodyBright) {
  const { THREE } = ctx;
  const grp = new THREE.Group();
  grp.name = 'body_shell';
  const y0 = torso.torso_bottom_y ?? 0.78;
  const y1 = torso.torso_top_y ?? 1.46;
  const h = y1 - y0;
  const rChest = (torso.chest_w ?? 0.36) * 0.5;
  const rWaist = (torso.waist_w ?? 0.29) * 0.5;
  const rHip = (torso.hip_w ?? 0.33) * 0.5;
  const depthRatio = (torso.chest_d ?? 0.22) / Math.max(0.1, torso.chest_w ?? 0.36);

  // Thân ngoài dựng bằng lathe của hero.js; phiLength cắt mở phía trước hoặc bên hông để lộ cơ quan
  const profile = [
    [rHip * 0.85, y0 - 0.08],
    [rHip * 1.02, y0 + h * 0.08],
    [rWaist * 0.96, y0 + h * 0.34],
    [rChest * 1.02, y0 + h * 0.74],
    [rChest * 1.05, y0 + h * 0.92],
    [rChest * 0.42, y1 + 0.04],
    [rChest * 0.36, y1 + 0.12],
  ];
  let phiStart = 0;
  let phiLength = Math.PI * 2;
  // tuần 27 (R9): lathe đặt x = sin(phi)·r, z = cos(phi)·r → khe mở phải căn giữa phi = 0 mới là MẶT TRƯỚC (+z).
  // Bản cũ (0.65π..2.35π) mở khe ở hông +x nên hai viền xanh nằm bên phải thân. Sửa có cờ visual_fix_a (job cũ giữ y hệt).
  const vfa = Boolean(ctx.job && ctx.job.visual_fix_a);
  if (cut === 'front' && vfa) {
    phiStart = Math.PI * 0.17;
    phiLength = Math.PI * 1.66;
  } else if (cut === 'front') {
    phiStart = Math.PI * 0.65;
    phiLength = Math.PI * 1.7;
  } else if (cut === 'side') {
    phiStart = Math.PI * 0.15;
    phiLength = Math.PI * 1.55;
  }
  const geo = HERO.lathe(ctx, profile, { detail: 'mid', phiStart, phiLength, smooth: true });
  geo.scale(1, 1, depthRatio);
  const shellCol = new THREE.Color(skinColor || torso.shell_color || '#e8c4b0');
  const shellMat = new THREE.MeshPhysicalMaterial({
    color: shellCol,
    roughness: 0.42,
    metalness: 0.0,
    transmission: cut === 'none' ? 0.55 : 0.25,
    thickness: 0.08,
    transparent: true,
    opacity: cut === 'none' ? (bodyBright ? 0.24 : 0.28) : (bodyBright ? 0.34 : 0.42),
    side: THREE.DoubleSide,
    depthWrite: false,
  });
  const shellMesh = new THREE.Mesh(geo, shellMat);
  shellMesh.name = 'torso_shell_mesh';
  grp.add(shellMesh);

  // Đầu & cổ mờ gợi hình người rõ ràng
  const headGeo = new THREE.SphereGeometry(0.105, 24, 18);
  headGeo.scale(0.92, 1.12, 0.98);
  const head = new THREE.Mesh(headGeo, shellMat.clone());
  head.material.opacity = bodyBright ? 0.28 : 0.34;
  head.position.set(0, y1 + 0.22, 0);
  grp.add(head);

  // Đường viền mặt cắt sáng nhẹ để người xem đọc ngay lớp da/cơ cắt bổ
  if (cut === 'front' || cut === 'side') {
    const rimMat = new THREE.MeshBasicMaterial({
      color: bodyBright ? 0xc26e5c : 0x7aa8cc,
      transparent: true,
      opacity: vfa && cut === 'front' ? 0.26 : 0.52,     // R9: khe trước nằm ngay trên tạng → viền mảnh, mờ hơn
    });
    for (const ang of [phiStart, phiStart + phiLength]) {
      const pts = profile.map(([r, y]) => new THREE.Vector3(
        Math.sin(ang) * r,
        y,
        Math.cos(ang) * r * depthRatio,
      ));
      const curve = new THREE.CatmullRomCurve3(pts);
      const rim = new THREE.Mesh(new THREE.TubeGeometry(curve, 24, vfa && cut === 'front' ? 0.0025 : 0.0045, 8, false), rimMat);
      grp.add(rim);
    }
  }
  return grp;
}

function buildOrganProcedural(ctx, name, spec, isFocus, hasFocus) {
  const { THREE } = ctx;
  const g = new THREE.Group();
  g.name = `organ_${name}`;
  const pos = spec.pos || [0, 1.1, 0];
  const sz = spec.size_m || [0.12, 0.12, 0.12];
  g.position.set(pos[0], pos[1], pos[2]);
  const mat = organMat(ctx, spec, isFocus, hasFocus);
  const refs = {};
  const shape = String(spec.shape || 'ellipsoid').toLowerCase();

  if (shape === 'lungs_lobes') {
    // Hai thuỳ phổi hữu cơ + khí quản & phế quản (không còn 2 khối elip trơn)
    const lobeProf = [
      [0.002, -0.11],
      [0.056, -0.095],
      [0.062, -0.02],
      [0.054, 0.055],
      [0.032, 0.10],
      [0.004, 0.118],
    ];
    const lobeGeo = HERO.lathe(ctx, lobeProf, { detail: 'mid', smooth: true });
    lobeGeo.scale(0.88, sz[1] / 0.23, (sz[2] * 0.52) / 0.062);

    const leftLobe = new THREE.Mesh(lobeGeo, mat);
    leftLobe.position.set(sz[0] * 0.28, 0, 0);
    leftLobe.rotation.z = -0.08;
    const rightLobe = new THREE.Mesh(lobeGeo, mat);
    rightLobe.position.set(-sz[0] * 0.28, 0, 0);
    rightLobe.rotation.z = 0.08;
    rightLobe.scale.set(1.06, 1.0, 1.0); // phổi phải hơi lớn hơn 1 chút như thật

    // Khí quản + 2 nhánh phế quản có vòng sụn
    const trachMat = organMat(ctx, { ...spec, color: '#e6c9c2', opacity: Math.min(0.95, (spec.opacity ?? 0.9)) }, isFocus, hasFocus);
    const trachea = new THREE.Mesh(new THREE.CylinderGeometry(0.012, 0.013, 0.13, 14), trachMat);
    trachea.position.set(0, sz[1] * 0.56, -0.008);
    g.add(trachea);
    for (let k = 0; k < 6; k++) {
      const ring = new THREE.Mesh(new THREE.TorusGeometry(0.0135, 0.0022, 6, 16), trachMat);
      ring.rotation.x = Math.PI / 2;
      ring.position.set(0, sz[1] * 0.34 + k * 0.017, -0.008);
      g.add(ring);
    }
    for (const side of [-1, 1]) {
      const br = new THREE.Mesh(new THREE.CylinderGeometry(0.009, 0.007, 0.075, 10), trachMat);
      br.position.set(side * 0.032, sz[1] * 0.24, -0.006);
      br.rotation.z = side * 0.68;
      g.add(br);
    }
    g.add(leftLobe, rightLobe);
    refs.leftLobe = leftLobe;
    refs.rightLobe = rightLobe;
  } else if (shape === 'ribcage') {
    const pairs = Math.max(4, Math.min(10, Number(spec.pairs || 7)));
    const w = sz[0] * 0.5, h = sz[1], d = sz[2] * 0.5;
    // Xương ức ở giữa phía trước
    const sternum = new THREE.Mesh(new THREE.BoxGeometry(0.028, h * 0.62, 0.012), mat);
    sternum.position.set(0, h * 0.10, d * 0.94);
    g.add(sternum);
    for (let i = 0; i < pairs; i++) {
      const u = i / Math.max(1, pairs - 1);
      const y = h * (0.42 - u * 0.84);
      const rw = w * (0.76 + 0.24 * Math.sin(u * Math.PI * 0.85));
      const rd = d * (0.82 + 0.18 * Math.sin(u * Math.PI * 0.85));
      for (const side of [-1, 1]) {
        const pts = [];
        for (let k = 0; k <= 10; k++) {
          const a = (k / 10) * Math.PI * 0.92;
          pts.push(new THREE.Vector3(
            side * Math.sin(a) * rw,
            y - Math.sin(a) * 0.022,
            -Math.cos(a) * rd,
          ));
        }
        const curve = new THREE.CatmullRomCurve3(pts);
        const rib = new THREE.Mesh(new THREE.TubeGeometry(curve, 16, 0.0058, 8, false), mat);
        g.add(rib);
      }
    }
  } else if (shape === 'dome_muscle') {
    // Cơ hoành dạng vòm đôi mềm
    const domeGeo = new THREE.SphereGeometry(1, 28, 16, 0, Math.PI * 2, 0, Math.PI * 0.52);
    domeGeo.scale(sz[0] * 0.5, sz[1] * 1.15, sz[2] * 0.5);
    const dome = new THREE.Mesh(domeGeo, mat);
    dome.position.y = -sz[1] * 0.25;
    g.add(dome);
    refs.dome = dome;
  } else if (shape === 'sac_liquid') {
    // Dạ dày dạng túi chữ J trong suốt + mực chất lỏng có thể sóng sánh theo nhịp chạy
    const pts = [
      new THREE.Vector3(-0.025, 0.062, 0),
      new THREE.Vector3(0.025, 0.045, 0.005),
      new THREE.Vector3(0.042, -0.008, 0.008),
      new THREE.Vector3(0.010, -0.055, 0.004),
      new THREE.Vector3(-0.036, -0.042, 0),
    ];
    const curve = new THREE.CatmullRomCurve3(pts);
    const sacGeo = new THREE.TubeGeometry(curve, 24, sz[0] * 0.34, 16, false);
    const sac = new THREE.Mesh(sacGeo, mat);
    const cap1 = new THREE.Mesh(new THREE.SphereGeometry(sz[0] * 0.34, 14, 12), mat);
    cap1.position.copy(pts[0]);
    const cap2 = new THREE.Mesh(new THREE.SphereGeometry(sz[0] * 0.26, 14, 12), mat);
    cap2.position.copy(pts[pts.length - 1]);
    g.add(sac, cap1, cap2);

    // Mực chất lỏng bên trong túi dạ dày
    const liqCol = new THREE.Color(spec.liquid_color || '#4ab7e8');
    const liqMat = new THREE.MeshPhysicalMaterial({
      color: liqCol,
      roughness: 0.12,
      metalness: 0.0,
      clearcoat: 0.9,
      transparent: true,
      opacity: 0.86,
      emissive: liqCol,
      emissiveIntensity: isFocus ? 0.35 : 0.14,
    });
    const liqPivot = new THREE.Group();
    liqPivot.name = 'stomach_liquid';
    const level = Math.max(0.15, Math.min(0.85, Number(spec.liquid_level ?? 0.52)));
    const liqGeo = new THREE.SphereGeometry(sz[0] * 0.31, 18, 14, 0, Math.PI * 2, Math.PI * (1 - level), Math.PI * level);
    liqGeo.scale(1.15, 0.92, 0.86);
    const liqMesh = new THREE.Mesh(liqGeo, liqMat);
    liqMesh.position.set(0.008, -0.018, 0.004);
    const surfR = sz[0] * 0.31 * Math.sin(Math.PI * (1 - level)) * 1.12;
    const surf = new THREE.Mesh(new THREE.CircleGeometry(Math.max(0.015, surfR), 20), liqMat);
    surf.rotation.x = -Math.PI / 2;
    surf.position.set(0.008, -0.018 + sz[0] * 0.31 * Math.cos(Math.PI * (1 - level)) * 0.92, 0.004);
    liqPivot.add(liqMesh, surf);
    g.add(liqPivot);
    refs.liquid = liqPivot;
  } else if (shape === 'heart_chambers') {
    const hProf = [
      [0.003, -0.058],
      [0.032, -0.025],
      [0.048, 0.018],
      [0.042, 0.048],
      [0.012, 0.058],
    ];
    const hGeo = HERO.lathe(ctx, hProf, { detail: 'mid', smooth: true });
    hGeo.scale(1.0, 1.0, 0.82);
    const body = new THREE.Mesh(hGeo, mat);
    body.rotation.z = 0.28;
    const aortaCurve = new THREE.CatmullRomCurve3([
      new THREE.Vector3(-0.005, 0.04, 0),
      new THREE.Vector3(-0.012, 0.072, -0.005),
      new THREE.Vector3(0.018, 0.075, -0.012),
      new THREE.Vector3(0.022, 0.04, -0.02),
    ]);
    const aorta = new THREE.Mesh(new THREE.TubeGeometry(aortaCurve, 14, 0.010, 10, false), mat);
    g.add(body, aorta);
    refs.heart = g;
  } else if (shape === 'liver_wedge') {
    const geo = new THREE.SphereGeometry(1, 22, 16);
    geo.scale(sz[0] * 0.54, sz[1] * 0.46, sz[2] * 0.48);
    const wedge = new THREE.Mesh(geo, mat);
    wedge.rotation.z = -0.24;
    g.add(wedge);
  } else if (shape === 'coiled_tube') {
    const pts = [];
    const turns = 5;
    for (let i = 0; i <= 36; i++) {
      const u = i / 36;
      const x = Math.sin(u * Math.PI * turns) * sz[0] * 0.38;
      const y = (0.5 - u) * sz[1] * 0.82;
      const z = Math.cos(u * Math.PI * turns * 0.5) * sz[2] * 0.25;
      pts.push(new THREE.Vector3(x, y, z));
    }
    const curve = new THREE.CatmullRomCurve3(pts);
    const tube = new THREE.Mesh(new THREE.TubeGeometry(curve, 52, 0.017, 10, false), mat);
    g.add(tube);
  } else if (shape === 'paired_bean') {
    for (const side of [-1, 1]) {
      const geo = new THREE.SphereGeometry(0.036, 16, 12);
      geo.scale(0.85, 1.38, 0.72);
      const k = new THREE.Mesh(geo, mat);
      k.position.set(side * sz[0] * 0.36, side < 0 ? -0.01 : 0.008, 0);
      k.rotation.z = side * 0.18;
      g.add(k);
    }
  } else if (shape === 'vertebrae') {
    const n = Math.max(8, Number(spec.segments || 16));
    const vGeo = new THREE.CylinderGeometry(sz[0] * 0.45, sz[0] * 0.48, (sz[1] / n) * 0.78, 12);
    const transforms = [];
    for (let i = 0; i < n; i++) {
      const u = i / Math.max(1, n - 1);
      const y = (u - 0.5) * sz[1];
      const z = Math.sin(u * Math.PI * 1.5) * 0.016;
      transforms.push({ pos: [0, y, z] });
    }
    const inst = HERO.pattern(ctx, vGeo, transforms, mat);
    g.add(inst);
  } else if (shape === 'double_membrane') {
    // tuần 27 (WP-2): hai lớp màng bụng là VỎ MỎNG ôm mặt trong thành bụng (trước + hai bên), hở trên/dưới, KHÔNG nắp
    // (bản cũ là 2 ống trụ đặc trông như cái lọ che dạ dày). Lớp ngoài = parietal (dán thành bụng), lớp trong = visceral
    // (bọc tạng). Vùng ma sát là mảnh vỏ nằm GIỮA hai lớp ở hông phải-dưới sườn, đỏ dần theo thời gian (tick).
    const shell = (k, th0, th1, ph0, ph1, seg = 40) => {
      const geo = new THREE.SphereGeometry(1, seg, Math.max(8, Math.round(seg * 0.6)), ph0, ph1 - ph0, th0, th1 - th0);
      geo.scale(sz[0] * 0.5 * k, sz[1] * 0.5 * k, sz[2] * 0.5 * k);
      return geo;
    };
    const FRONT = Math.PI / 2;                      // SphereGeometry: +z ở phi = π/2
    const outerMat = mat.clone();
    outerMat.side = THREE.DoubleSide; outerMat.transparent = true; outerMat.depthWrite = false;
    outerMat.opacity = isFocus ? 0.3 : 0.12;
    const innerMat = outerMat.clone();
    innerMat.color = new THREE.Color(spec.color || '#d4889a').offsetHSL(0, 0.05, 0.08);
    innerMat.opacity = isFocus ? 0.24 : 0.1;
    const outer = new THREE.Mesh(shell(0.96, 0.42, Math.PI - 0.32, FRONT - 1.95, FRONT + 1.95), outerMat);
    outer.name = 'peritoneum_parietal';
    const inner = new THREE.Mesh(shell(0.86, 0.5, Math.PI - 0.4, FRONT - 1.8, FRONT + 1.8), innerMat);
    inner.name = 'peritoneum_visceral';
    inner.renderOrder = 2; outer.renderOrder = 3;

    // Vùng ma sát: mảnh vỏ giữa hai lớp, phía phải cơ thể (−x), ngang dưới bờ sườn
    const fricCol = new THREE.Color(spec.friction_color || '#ff3b2f');
    const fricMat = new THREE.MeshBasicMaterial({
      color: fricCol, transparent: true, opacity: isFocus ? 0.25 : 0.08, side: THREE.DoubleSide,
      depthWrite: false, blending: THREE.AdditiveBlending,
    });
    // đốm mềm (alpha hướng tâm) thay mảng vuông cứng: UV của mảnh cầu chạy 0..1 trong vùng mảnh
    if (typeof document !== 'undefined') {
      const cv = document.createElement('canvas'); cv.width = cv.height = 64;
      const c2 = cv.getContext('2d'), gr = c2.createRadialGradient(32, 32, 2, 32, 32, 31);
      gr.addColorStop(0, '#ffffff'); gr.addColorStop(0.45, '#a0a0a0'); gr.addColorStop(1, '#000000');
      c2.fillStyle = gr; c2.fillRect(0, 0, 64, 64);
      fricMat.alphaMap = new THREE.CanvasTexture(cv);
    }
    const fricPatch = new THREE.Mesh(shell(0.975, 0.85, 1.75, FRONT - 1.6, FRONT - 0.35, 24), fricMat);
    fricPatch.renderOrder = 4;
    g.add(inner, outer, fricPatch);
    refs.outer = outer;
    refs.inner = inner;
    refs.frictionPatch = fricPatch;
    refs.frictionShell = true;
    refs.baseColor = new THREE.Color(spec.color || '#d4889a');
    refs.frictionColor = fricCol;
  } else if (shape === 'muscle_grid') {
    const padGeo = new THREE.SphereGeometry(0.036, 12, 10);
    padGeo.scale(1.05, 0.85, 0.32);
    const transforms = [];
    for (let r = 0; r < 3; r++) {
      for (const side of [-1, 1]) {
        transforms.push({ pos: [side * sz[0] * 0.24, (1 - r) * sz[1] * 0.28, 0] });
      }
    }
    g.add(HERO.pattern(ctx, padGeo, transforms, mat));
  } else {
    // Hình tổng quát theo dữ liệu JSON khi thêm cơ quan mới mà không cần sửa JS
    const geo = new THREE.SphereGeometry(0.5, 20, 16);
    geo.scale(sz[0], sz[1], sz[2]);
    g.add(new THREE.Mesh(geo, mat));
  }
  return { g, refs, spec };
}

export function makeBodyProp(ctx, p = {}) {
  const { THREE } = ctx;
  const anatomy = (ctx.job && ctx.job.anatomy) || {};
  const torso = { ...FALLBACK_TORSO, ...(anatomy.torso || {}) };
  const organsCfg = anatomy.organs || {};
  const bp3dModels = (ctx.job && ctx.job.bodyparts3d_models) || {};
  const bodyBright = Boolean(ctx.job && ctx.job.body_bright);

  const root = ctx.group ? ctx.group(ctx.world) : new THREE.Group();
  if (!ctx.group && ctx.world && typeof ctx.world.add === 'function') ctx.world.add(root);
  root.name = p.id || 'body';

  const cut = String(p.cut || 'front').toLowerCase();
  const pose = String(p.pose || 'stand').toLowerCase();
  const focus = p.focus ? String(p.focus).toLowerCase() : null;
  const showList = Array.isArray(p.show) && p.show.length
    ? p.show.map((s) => String(s).toLowerCase())
    : (anatomy.default_show || Object.keys(organsCfg));
  const wanted = [...new Set([...showList, ...(focus ? [focus] : [])])];

  // Vỏ thân người cắt bổ khớp chiều cao nhân vật trong manifest (nếu có)
  const heightScale = Number(p.height_m || torso.height_m || 1.72) / (torso.height_m || 1.72);
  const inner = new THREE.Group();
  inner.name = 'body_inner';
  root.add(inner);

  const shell = buildTorsoShell(ctx, torso, cut, p.skin || p.skin_color, bodyBright);
  inner.add(shell);

  const built = {};
  for (const name of wanted) {
    const spec = organsCfg[name] || {
      label: name,
      shape: 'ellipsoid',
      pos: [0, 1.1, 0],
      size_m: [0.10, 0.10, 0.10],
      color: '#d87a7a',
      opacity: 0.9,
    };
    const isFocus = Boolean(focus && name === focus);
    const hasFocus = Boolean(focus);

    // Ưu tiên lưới BodyParts3D thật nếu đã được nạp ở B0
    const bpUrl = bp3dModels[name];
    if (bpUrl && MODELS && MODELS.makeModel) {
      const m = MODELS.makeModel(ctx, { type: `model:${bpUrl}`, scale: heightScale });
      if (m && m.g) {
        m.g.name = `organ_${name}`;
        inner.add(m.g);
        built[name] = { g: m.g, refs: {}, spec, isFocus, fromBodyParts3D: true };
        continue;
      }
    }
    const item = buildOrganProcedural(ctx, name, {
      ...spec,
      ...(p.liquid_level !== undefined && name === 'stomach' ? { liquid_level: p.liquid_level } : {}),
    }, isFocus, hasFocus);
    inner.add(item.g);
    built[name] = { ...item, isFocus, fromBodyParts3D: false };
  }

  // Dịch nhóm nội tại sao cho đáy thân nằm gần y=0 để đặt lên sân khấu hoặc canh khung đẹp
  const yShift = -(torso.torso_bottom_y ?? 0.78) + 0.08;
  inner.position.y = yShift;
  inner.scale.setScalar(heightScale);

  const fps = (ctx.job && ctx.job.fps) || 30;
  const totalFrames = Math.max(1, (ctx.job && ctx.job.frames) || 90);
  let statePose = pose;
  let stateLiquid = p.liquid_level ?? null;

  const tick = (f) => {
    const t = f / fps;
    const u = Math.max(0, Math.min(1, f / Math.max(1, totalFrames - 1)));
    const isRun = statePose === 'run';
    // Nhịp thở: khi chạy thở nhanh & sâu hơn
    const breathFreq = isRun ? 0.85 : 0.38;
    const breath = 0.5 + 0.5 * Math.sin(t * Math.PI * 2 * breathFreq); // 0..1
    const strideFreq = isRun ? 2.6 : 0.0;
    const stride = isRun ? Math.sin(t * Math.PI * 2 * strideFreq) : 0;

    // Thân nhấp nhô nhẹ theo nhịp chạy
    inner.position.y = yShift + (isRun ? Math.abs(stride) * 0.022 : 0);
    inner.rotation.y = isRun ? stride * 0.055 : 0;

    // 1. Phổi phồng-xẹp theo nhịp thở
    if (built.lungs && built.lungs.refs.leftLobe) {
      const sxy = 0.93 + breath * 0.14;
      const sy = 0.95 + breath * 0.09;
      built.lungs.refs.leftLobe.scale.set(sxy, sy, sxy);
      built.lungs.refs.rightLobe.scale.set(sxy * 1.06, sy, sxy);
    }

    // 2. Cơ hoành hạ xuống khi hít vào, nâng lên khi thở ra
    if (built.diaphragm && built.diaphragm.refs.dome) {
      const baseY = -(built.diaphragm.spec.size_m?.[1] || 0.06) * 0.25;
      built.diaphragm.refs.dome.position.y = baseY - (breath - 0.5) * 0.032;
      built.diaphragm.refs.dome.scale.y = 1.0 - (breath - 0.5) * 0.22;
    }

    // 3. Tim đập theo nhịp
    if (built.heart && built.heart.g) {
      const hr = isRun ? 2.2 : 1.15;
      const beat = Math.pow(Math.max(0, Math.sin(t * Math.PI * 2 * hr)), 6);
      built.heart.g.scale.setScalar(1.0 + beat * 0.075);
    }

    // 4. Chất lỏng trong dạ dày sóng sánh theo nhịp bước khi pose run
    if (built.stomach && built.stomach.refs.liquid) {
      const liq = built.stomach.refs.liquid;
      if (isRun) {
        liq.rotation.z = stride * 0.34;
        liq.rotation.x = Math.cos(t * Math.PI * 2 * strideFreq) * 0.18;
        liq.position.y = Math.abs(stride) * 0.012;
      } else {
        liq.rotation.z = Math.sin(t * 2.1) * 0.06;
        liq.position.y = 0;
      }
      if (stateLiquid !== null) {
        const sc = Math.max(0.25, Math.min(1.4, Number(stateLiquid) / 0.52));
        liq.scale.set(1, sc, 1);
      }
    }

    // 5. Hai lớp màng bụng (peritoneum) trượt cọ ngược pha & vùng tiếp xúc đỏ dần
    if (built.peritoneum && built.peritoneum.refs.inner && built.peritoneum.refs.outer) {
      const amp = isRun ? 0.020 : 0.008;
      const ph = Math.sin(t * Math.PI * 2 * (isRun ? strideFreq : breathFreq));
      built.peritoneum.refs.inner.position.y = ph * amp;
      built.peritoneum.refs.outer.position.y = -ph * amp * 0.7;
      if (built.peritoneum.refs.frictionPatch) {
        const fp = built.peritoneum.refs.frictionPatch;
        const glow = Math.min(1, 0.22 + u * 0.72 + Math.abs(ph) * 0.18);
        fp.material.opacity = built.peritoneum.isFocus ? glow : glow * 0.35;
        if (built.peritoneum.refs.frictionShell) {
          // WP-2: mảnh ma sát nằm trên mặt màng → không phình to (sẽ lòi khỏi thân); thay vào đó hai lớp màng ửng đỏ dần
          const r = built.peritoneum.refs, k = built.peritoneum.isFocus ? 0.75 * Math.max(0, glow - 0.2) : 0.15 * glow;
          r.outer.material.color.copy(r.baseColor).lerp(r.frictionColor, k);
          r.inner.material.color.copy(r.baseColor).lerp(r.frictionColor, k * 0.8);
        } else fp.scale.setScalar(0.85 + glow * 0.38);
      }
    }
  };

  const getOrganWorldPos = (organName) => {
    const key = String(organName || focus || '').toLowerCase();
    const entry = built[key] || (focus && built[focus]) || Object.values(built)[0];
    if (!entry || !entry.g) return null;
    root.updateMatrixWorld(true);
    const v = new THREE.Vector3();
    entry.g.getWorldPosition(v);
    return v;
  };

  return {
    g: root,
    tick,
    organs: built,
    focus,
    getOrganWorldPos,
    set: {
      pose: (v) => { statePose = String(v || 'stand').toLowerCase(); },
      liquid_level: (v) => { stateLiquid = Number(v); },
      fill: (v) => { stateLiquid = Number(v); },
    },
  };
}
