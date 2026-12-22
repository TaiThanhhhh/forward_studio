// Hero cơ thể — tách từ engines/three/hero.js (PHẦN F2); hero.js vẫn là cửa vào và re-export.
import { getMaterial, resolveRoleColor, hsh } from '../materials.js';
import { clamp, detailTier, lathe, pattern, wear } from './kit.js';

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
