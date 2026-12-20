// PHẦN T2 + T3 — Bộ sinh chi tiết tường dạng module (`engines/three/greeble.js`) + màn hình/biển trong cảnh.
// Dùng InstancedMesh để giữ draw call & polygon trong ngân sách config/greeble_sets.json,
// tất định theo seed (giữ liền mạch giữa các shot cùng nơi chốn), giảm chi tiết quanh vật chính (detail falloff),
// giữ trống vùng phụ đề, và có phần tử tự phát sáng ở chế độ dark mode `detail_dark`.

const hash = (i, s = 1) => {
  const x = Math.sin(i * 127.1 + s * 311.7) * 43758.5453;
  return x - Math.floor(x);
};

function makeDiegeticCanvas(text, opts = {}) {
  const dark = opts.dark !== false;
  const w = opts.w || 512, h = opts.h || 256;
  const cv = document.createElement('canvas');
  cv.width = w; cv.height = h;
  const g = cv.getContext('2d');
  g.fillStyle = opts.bg || (dark ? '#0F1726' : '#F4F6FA');
  g.fillRect(0, 0, w, h);
  g.strokeStyle = opts.border || (dark ? '#F2A33A' : '#1E2636');
  g.lineWidth = 10;
  g.strokeRect(8, 8, w - 16, h - 16);
  if (opts.header) {
    g.fillStyle = dark ? '#9FB4FF' : '#4A5A75';
    g.font = '700 32px Inter, sans-serif';
    g.fillText(String(opts.header).slice(0, 24), 28, 58);
  }
  g.fillStyle = opts.color || (dark ? '#F2A33A' : '#121824');
  g.font = `800 ${opts.fontPx || 68}px Inter, sans-serif`;
  const lines = String(text || '').split('\n').slice(0, 2);
  lines.forEach((ln, idx) => {
    g.fillText(ln.slice(0, 26), 28, (opts.header ? 132 : 118) + idx * 72);
  });
  return cv;
}

/**
 * Dựng bức tường module dày chi tiết (T2) + biển/màn hình trong cảnh (T3).
 * @param {object} ctx - Ngữ cảnh engine three.js (`THREE`, `world`, `C`)
 * @param {object} spec - `{ kit, mode, seed, width, height, z, heroPos, diegetic[], cfg }`
 */
export function buildGreebleWall(ctx, spec = {}) {
  const { THREE } = ctx;
  const cfg = spec.cfg || (ctx.job && ctx.job.greeble_sets) || {};
  const budgets = cfg.budgets || {};
  const mode = String(spec.mode || (ctx.look && ctx.look.kind) || 'detail_dark').toLowerCase();
  const isDark = mode !== 'detail_bright';
  const pal = (cfg.palettes && cfg.palettes[isDark ? 'detail_dark' : 'detail_bright']) || {
    wall: isDark ? '#1E2534' : '#DCE2EA',
    panel: isDark ? '#263042' : '#E8EDF4',
    trim: isDark ? '#344156' : '#B8C4D4',
    metal: isDark ? '#4C5A70' : '#8E9CAE',
    accent_emissive: '#F2A33A',
    cool_emissive: '#9FB4FF',
    warm_lamp: '#FFD18C',
    emissive_share: isDark ? 0.22 : 0.10,
  };
  const kits = cfg.location_kits || {};
  const kitName = String(spec.kit || 'lab').toLowerCase();
  const kit = kits[kitName] || kits.lab || {
    modules: ['cabinet', 'drawer', 'pipe', 'handrail', 'mini_screen', 'strip_light', 'bolt', 'label_plate'],
    density: 0.80, grid_cols: 6, grid_rows: 4,
  };

  const wallW = Number(spec.width || 6.4);
  const wallH = Number(spec.height || 5.2);
  const wallZ = Number(spec.z ?? -1.9);
  const baseY = Number(spec.baseY ?? 0);
  const seed = Number(spec.seed || 42);
  const heroPos = Array.isArray(spec.heroPos) ? spec.heroPos : [0, baseY + 1.0, 0];
  const falloffR = Number(budgets.hero_falloff_radius_m ?? 1.15);
  const maxInst = Number(budgets.max_instances_per_wall ?? 180);

  const root = new THREE.Group();
  root.name = `greeble_wall_${kitName}`;

  // Tấm tường nền kín khung + sàn đỡ (không mảng đen trống)
  const wallMat = new THREE.MeshStandardMaterial({ color: ctx.C(pal.wall), roughness: 0.78, metalness: 0.10 });
  const backWall = new THREE.Mesh(new THREE.BoxGeometry(wallW * 1.45, wallH * 1.35, 0.18), wallMat);
  backWall.position.set(0, baseY + wallH * 0.5, wallZ - 0.12);
  backWall.receiveShadow = true;
  root.add(backWall);

  // Tường bên trái/phải khép góc tạo chiều sâu không gian kín khung
  const sideL = new THREE.Mesh(new THREE.BoxGeometry(0.18, wallH * 1.35, 5.2), wallMat);
  sideL.position.set(-wallW * 0.56, baseY + wallH * 0.5, wallZ + 2.4);
  sideL.receiveShadow = true;
  root.add(sideL);
  const sideR = sideL.clone();
  sideR.position.x = wallW * 0.56;
  root.add(sideR);

  const floorMesh = new THREE.Mesh(
    new THREE.BoxGeometry(wallW * 1.45, 0.16, 6.2),
    new THREE.MeshStandardMaterial({ color: ctx.C(pal.panel), roughness: 0.82, metalness: 0.08 }),
  );
  floorMesh.position.set(0, baseY - 0.08, wallZ + 2.5);
  floorMesh.receiveShadow = true;
  root.add(floorMesh);

  // Gom các ma trận theo nhóm hình học để vẽ bằng InstancedMesh (hiệu năng cao, ít draw call)
  const boxMats = [];
  const metalMats = [];
  const pipeMats = [];
  const glowWarmMats = [];
  const glowCoolMats = [];
  const dummy = new THREE.Object3D();
  const cols = Number(kit.grid_cols || 6);
  const rows = Number(kit.grid_rows || 4);
  const cellW = wallW / cols;
  const cellH = wallH / rows;
  const mods = kit.modules || ['cabinet', 'pipe', 'strip_light', 'bolt'];
  const dens = Number(kit.density || 0.8);

  let count = 0;
  for (let r = 0; r < rows; r++) {
    for (let c = 0; c < cols; c++) {
      if (count >= maxInst) break;
      const idx = r * cols + c;
      const cx = (c + 0.5 - cols * 0.5) * cellW;
      const cy = baseY + (r + 0.5) * cellH;
      // Detail falloff quanh vật chính & giữ êm vùng phụ đề đáy khung
      const dHero = Math.hypot(cx - heroPos[0], cy - heroPos[1]);
      const inCaptionZone = r === 0 && Math.abs(cx) < wallW * 0.35;
      const pKeep = dHero < falloffR ? dens * 0.38 : (inCaptionZone ? dens * 0.45 : dens);
      if (hash(idx, seed) > pKeep) continue;

      const mod = mods[Math.floor(hash(idx + 19, seed) * mods.length)];
      const jx = (hash(idx + 3, seed) - 0.5) * cellW * 0.12;
      const jy = (hash(idx + 7, seed) - 0.5) * cellH * 0.10;
      const px = cx + jx, py = cy + jy;

      if (mod === 'cabinet' || mod === 'drawer' || mod === 'label_plate') {
        const sx = cellW * (mod === 'label_plate' ? 0.58 : 0.82);
        const sy = cellH * (mod === 'drawer' ? 0.38 : (mod === 'label_plate' ? 0.24 : 0.78));
        const sz = mod === 'label_plate' ? 0.04 : 0.18;
        dummy.position.set(px, py, wallZ + sz * 0.5);
        dummy.rotation.set(0, 0, 0);
        dummy.scale.set(sx, sy, sz);
        dummy.updateMatrix();
        boxMats.push(dummy.matrix.clone());
        count++;
        // Tay nắm kim loại nhỏ
        if (mod !== 'label_plate' && count < maxInst) {
          dummy.position.set(px + sx * 0.28, py, wallZ + sz + 0.03);
          dummy.scale.set(0.05, sy * 0.32, 0.05);
          dummy.updateMatrix();
          metalMats.push(dummy.matrix.clone());
          count++;
        }
      } else if (mod === 'pipe' || mod === 'cable' || mod === 'handrail') {
        const horiz = mod === 'handrail' || hash(idx + 11, seed) > 0.45;
        dummy.position.set(px, py, wallZ + (mod === 'handrail' ? 0.16 : 0.09));
        dummy.rotation.set(0, 0, horiz ? Math.PI * 0.5 : 0);
        dummy.scale.set(mod === 'cable' ? 0.025 : 0.045, horiz ? cellW * 0.92 : cellH * 0.92, mod === 'cable' ? 0.025 : 0.045);
        dummy.updateMatrix();
        pipeMats.push(dummy.matrix.clone());
        count++;
      } else if (mod === 'strip_light' || mod === 'mini_screen' || mod === 'button_bank') {
        const isWarm = mod === 'strip_light' || hash(idx + 23, seed) < 0.5;
        const sx = mod === 'strip_light' ? cellW * 0.84 : cellW * 0.52;
        const sy = mod === 'strip_light' ? 0.07 : cellH * 0.36;
        dummy.position.set(px, py, wallZ + 0.06);
        dummy.rotation.set(0, 0, 0);
        dummy.scale.set(sx, sy, 0.05);
        dummy.updateMatrix();
        (isWarm ? glowWarmMats : glowCoolMats).push(dummy.matrix.clone());
        count++;
      } else {
        // bolt / handle / cable_tie
        dummy.position.set(px, py, wallZ + 0.05);
        dummy.rotation.set(0, 0, 0);
        dummy.scale.set(0.08, 0.08, 0.06);
        dummy.updateMatrix();
        metalMats.push(dummy.matrix.clone());
        count++;
      }
    }
  }

  let drawCalls = 4; // backWall, sideL, sideR, floorMesh
  const addInst = (geo, mat, list) => {
    if (!list.length) return;
    const im = new THREE.InstancedMesh(geo, mat, list.length);
    list.forEach((m, i) => im.setMatrixAt(i, m));
    im.instanceMatrix.needsUpdate = true;
    im.castShadow = false;
    im.receiveShadow = true;
    root.add(im);
    drawCalls++;
  };

  const boxGeo = new THREE.BoxGeometry(1, 1, 1);
  const cylGeo = new THREE.CylinderGeometry(0.5, 0.5, 1, 8);
  addInst(boxGeo, new THREE.MeshStandardMaterial({ color: ctx.C(pal.panel), roughness: 0.72, metalness: 0.14 }), boxMats);
  addInst(boxGeo, new THREE.MeshStandardMaterial({ color: ctx.C(pal.metal), roughness: 0.38, metalness: 0.65 }), metalMats);
  addInst(cylGeo, new THREE.MeshStandardMaterial({ color: ctx.C(pal.trim), roughness: 0.45, metalness: 0.52 }), pipeMats);
  addInst(boxGeo, new THREE.MeshStandardMaterial({
    color: ctx.C(pal.accent_emissive), emissive: ctx.C(pal.accent_emissive),
    emissiveIntensity: isDark ? 1.45 : 0.75, roughness: 0.3,
  }), glowWarmMats);
  addInst(boxGeo, new THREE.MeshStandardMaterial({
    color: ctx.C(pal.cool_emissive), emissive: ctx.C(pal.cool_emissive),
    emissiveIntensity: isDark ? 1.25 : 0.65, roughness: 0.3,
  }), glowCoolMats);

  // PHẦN T3: gắn màn hình số liệu / biển cá nhân hoá / nhãn tên lên tường trong cảnh (diegetic text)
  const diegList = Array.isArray(spec.diegetic) ? spec.diegetic : [];
  if (typeof document !== 'undefined') {
    diegList.slice(0, 4).forEach((item, i) => {
      const txt = String(item.text || '');
      if (!txt) return;
      const cv = makeDiegeticCanvas(txt, {
        dark: isDark,
        header: item.header || (item.kind === 'data_screen' ? 'LIVE DATA' : ''),
        color: item.kind === 'data_screen' ? pal.accent_emissive : (isDark ? '#F2F4F8' : '#141B26'),
      });
      const tex = new THREE.CanvasTexture(cv);
      tex.colorSpace = THREE.SRGBColorSpace;
      const wM = Number(item.w || 1.15);
      const hM = Number(item.h || 0.58);
      const mat = new THREE.MeshStandardMaterial({
        map: tex,
        emissiveMap: tex,
        emissive: new THREE.Color(isDark ? '#FFFFFF' : '#555555'),
        emissiveIntensity: isDark ? 0.85 : 0.25,
        roughness: 0.35,
      });
      const mesh = new THREE.Mesh(new THREE.PlaneGeometry(wM, hM), mat);
      const at = Array.isArray(item.at) ? item.at : [
        (i % 2 === 0 ? -1.45 : 1.45),
        baseY + 2.35 + Math.floor(i / 2) * 0.85,
        wallZ + 0.14,
      ];
      mesh.position.set(at[0], at[1], at[2]);
      root.add(mesh);
      drawCalls++;
    });
  }

  ctx.world.add(root);
  return {
    g: root,
    stats: { kit: kitName, mode, instances: count, drawCalls, diegeticCount: diegList.length },
  };
}
