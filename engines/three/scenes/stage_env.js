// @ts-check
// PHẦN Y1 — Tách trách nhiệm dựng môi trường & hiệu ứng từ `stage.js` sang `stage_env.js` (giữ nguyên hành vi 100%).
// Chứa: T5 `makeInvisibleFxProp`, H5 `buildShellDustMotes`, H5 `buildRealForegroundProp`.

/**
 * PHẦN T5: Lớp hiện cái vô hình (khí, nhiệt, âm thanh, dòng chảy, lực) — bong bóng/luồng trong suốt viền mực + mũi tên accent.
 * @param {any} ctx
 * @param {any} p
 * @param {number} fps
 */
export function makeInvisibleFxProp(ctx, p, fps) {
  const { THREE } = ctx;
  const g = ctx.group(ctx.world);
  const kind = String(p.kind || 'air').toLowerCase();
  const rad = Number(p.r || 0.45);
  const tint = kind === 'heat' ? '#FF7A45' : (kind === 'sound' ? '#9FB4FF' : '#8AD8FF');
  const shellMat = new THREE.MeshPhysicalMaterial({
    color: ctx.C(p.color || tint), transparent: true, opacity: 0.28, roughness: 0.2,
    transmission: 0.35, depthWrite: false, side: THREE.DoubleSide,
  });
  const inkWireMat = new THREE.MeshBasicMaterial({ color: ctx.C('#101522'), wireframe: true, transparent: true, opacity: 0.45 });
  const bubble = new THREE.Mesh(new THREE.SphereGeometry(rad, 16, 12), shellMat);
  const bubbleInk = new THREE.Mesh(new THREE.SphereGeometry(rad * 1.015, 10, 8), inkWireMat);
  g.add(bubble, bubbleInk);
  /** @type {any[]} */
  const arrows = [];
  const arrowMat = new THREE.MeshStandardMaterial({
    color: ctx.C(p.arrow_color || '#F2A33A'), emissive: ctx.C('#F2A33A'), emissiveIntensity: 0.35, roughness: 0.4,
  });
  const arrowCount = Math.min(5, Math.max(2, Number(p.arrows || 3)));
  for (let ai = 0; ai < arrowCount; ai++) {
    const ag = new THREE.Group();
    const shaft = new THREE.Mesh(new THREE.CylinderGeometry(0.028, 0.028, rad * 0.72, 8), arrowMat);
    shaft.rotation.z = -Math.PI * 0.5;
    const head = new THREE.Mesh(new THREE.ConeGeometry(0.068, 0.14, 8), arrowMat);
    head.rotation.z = -Math.PI * 0.5;
    head.position.x = rad * 0.42;
    ag.add(shaft, head);
    ag.userData = { idx: ai, baseY: (ai - (arrowCount - 1) * 0.5) * rad * 0.48 };
    ag.position.set(0, ag.userData.baseY, rad * 0.65);
    g.add(ag);
    arrows.push(ag);
  }
  return {
    g,
    tick: (/** @type {number} */ f) => {
      const ts = f / Math.max(1, fps);
      bubble.scale.setScalar(1 + Math.sin(ts * 2.4) * 0.04);
      arrows.forEach((ag) => {
        const ph = (ts * 0.9 + ag.userData.idx * 0.33) % 1;
        ag.position.x = (ph - 0.5) * rad * 1.1;
      });
    },
    set: {},
  };
}

/**
 * PHẦN H5: Tạo hạt bụi trong luồng sáng (W4) tất định theo shell của nơi chốn.
 * @param {any} ctx
 * @param {any} shellAtmo
 * @param {number} baseY
 */
export function buildShellDustMotes(ctx, shellAtmo, baseY) {
  /** @type {any[]} */
  const atmoDust = [];
  if (!shellAtmo || !(shellAtmo.dust_motes > 0)) return atmoDust;
  const { THREE } = ctx;
  const dustG = new THREE.Group();
  const dMat = new THREE.MeshBasicMaterial({
    color: ctx.C(shellAtmo.shaft_color || '#FFE8C2'), transparent: true, opacity: 0.42, depthWrite: false,
  });
  const dGeo = new THREE.SphereGeometry(0.014, 6, 6);
  const dn = Math.min(32, Number(shellAtmo.dust_motes) || 14);
  for (let di = 0; di < dn; di++) {
    const m = new THREE.Mesh(dGeo, dMat);
    const sx = ((Math.sin(di * 12.9898) * 43758.5453) % 1);
    const sy = ((Math.sin(di * 78.233) * 43758.5453) % 1);
    const sz = ((Math.sin(di * 39.425) * 43758.5453) % 1);
    m.userData = { bx: (sx - 0.5) * 3.2, by: baseY + 0.4 + Math.abs(sy) * 2.2, bz: (sz - 0.5) * 2.6, ph: di * 0.7 };
    m.position.set(m.userData.bx, m.userData.by, m.userData.bz);
    dustG.add(m);
    atmoDust.push(m);
  }
  ctx.world.add(dustG);
  return atmoDust;
}

/**
 * PHẦN H5: Vật tiền cảnh thật (lá cây / khung cửa / mép bàn) đặt lệch góc trên-bên, không che vật chính & Zone C.
 * @param {any} ctx
 * @param {string} fgKind
 * @param {string} side
 */
export function buildRealForegroundProp(ctx, fgKind, side) {
  const { THREE } = ctx;
  const fgG = new THREE.Group();
  const fgCol = fgKind.includes('leaf') || fgKind.includes('branch')
    ? '#1E3A24' : (fgKind.includes('desk') ? '#3A2A1E' : '#181E2B');
  const fgMat = new THREE.MeshStandardMaterial({
    color: ctx.C(fgCol), roughness: 0.85, metalness: 0.1, transparent: true, opacity: 0.82,
  });
  if (fgKind.includes('leaf') || fgKind.includes('branch')) {
    for (let li = 0; li < 3; li++) {
      const leaf = new THREE.Mesh(new THREE.SphereGeometry(0.11, 8, 6), fgMat);
      leaf.scale.set(1.5, 0.45, 0.22);
      leaf.position.set(li * 0.08 - 0.06, 0.16 - li * 0.06, 0);
      leaf.rotation.z = -0.35 + li * 0.28;
      fgG.add(leaf);
    }
  } else {
    const post = new THREE.Mesh(new THREE.BoxGeometry(0.12, 0.72, 0.08), fgMat);
    post.position.set(0, 0.12, 0);
    fgG.add(post);
  }
  fgG.userData = { fgSide: side === 'right' ? 1 : -1, realForeground: true };
  ctx.world.add(fgG);
  return fgG;
}
