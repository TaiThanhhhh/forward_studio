// PHẦN B4 — Dựng đồ vật 3D từ công thức JSON (`type: "recipe"`).
// Tái dùng các hình học của hero.js (lathe, bevel, pattern, strand, wear) + box/cylinder/sphere/torus
// và vật liệu PBR của config/materials3d.json. Hỗ trợ `parts_inside` cho inside_view và `slots` cho D1.

import { bevel, lathe, pattern, strand, wear } from './hero.js';
import { getMaterial } from './materials.js';

function buildShapeFromPts(THREE, pts) {
  const sh = new THREE.Shape();
  if (!Array.isArray(pts) || pts.length < 3) {
    sh.moveTo(-0.1, -0.1); sh.lineTo(0.1, -0.1); sh.lineTo(0.1, 0.1); sh.lineTo(-0.1, 0.1); sh.closePath();
    return sh;
  }
  pts.forEach(([x, y], i) => { if (i === 0) sh.moveTo(x, y); else sh.lineTo(x, y); });
  sh.closePath();
  return sh;
}

function buildPartGeometry(ctx, part) {
  const { THREE } = ctx;
  const k = String(part.k || 'box').toLowerCase();
  let geo;
  if (k === 'lathe' && Array.isArray(part.profile) && part.profile.length >= 2) {
    geo = lathe(ctx, part.profile, { detail: part.detail || 'mid', smooth: part.smooth !== false });
  } else if (k === 'bevel') {
    const sh = buildShapeFromPts(THREE, part.shape || part.pts);
    geo = bevel(ctx, sh, {
      detail: part.detail || 'mid',
      depth: part.depth ?? 0.04,
      bevelSize: part.bevel_size ?? 0.006,
    });
  } else if (k === 'sphere') {
    geo = new THREE.SphereGeometry(part.r ?? 0.1, 20, 14);
  } else if (k === 'cylinder') {
    geo = new THREE.CylinderGeometry(part.rt ?? part.r ?? 0.08, part.rb ?? part.r ?? 0.08, part.h ?? 0.2, 20);
  } else if (k === 'torus') {
    geo = new THREE.TorusGeometry(part.r ?? 0.12, part.tube ?? 0.025, 10, 28);
  } else if (k === 'cone') {
    geo = new THREE.ConeGeometry(part.r ?? 0.1, part.h ?? 0.2, 18);
  } else {
    const [w, h, d] = part.size || [0.16, 0.16, 0.16];
    geo = new THREE.BoxGeometry(w, h, d);
  }
  if (part.wear && Number(part.wear) > 0) {
    wear(ctx, geo, { amount: Number(part.wear), seed: part.seed ?? 11 });
  }
  return geo;
}

export function makeRecipeProp(ctx, p = {}) {
  const { THREE } = ctx;
  const rec = (p.recipe && typeof p.recipe === 'object') ? p.recipe : p;
  const parts = Array.isArray(rec.parts) ? rec.parts.slice(0, 12) : [];
  const insideParts = Array.isArray(rec.parts_inside) ? rec.parts_inside.slice(0, 12) : [];
  const g = ctx.group(ctx.world);
  const partMap = {};
  const outerMeshes = [];
  const insideGroup = new THREE.Group();
  insideGroup.name = 'parts_inside';
  g.add(insideGroup);

  const buildOne = (pt, idx, parent, isInside = false) => {
    const mat = getMaterial(ctx, pt.material || 'plastic_matte', {
      ...(pt.color ? { color: pt.color } : {}),
      seed: pt.seed ?? (idx + 5),
    });
    const k = String(pt.k || 'box').toLowerCase();
    let obj;
    if (k === 'pattern' && Array.isArray(pt.transforms) && pt.transforms.length) {
      const subGeo = buildPartGeometry(ctx, pt.unit || { k: 'box', size: [0.04, 0.04, 0.04] });
      obj = pattern(ctx, subGeo, pt.transforms, mat);
    } else if (k === 'strand' && Array.isArray(pt.placements) && pt.placements.length) {
      obj = strand(ctx, pt.placements, mat, { detail: pt.detail || 'mid' }).mesh;
    } else {
      const geo = buildPartGeometry(ctx, pt);
      obj = new THREE.Mesh(geo, mat);
      obj.castShadow = true;
      obj.receiveShadow = true;
    }
    const at = pt.at || [0, 0, 0];
    obj.position.set(at[0] || 0, at[1] || 0, at[2] || 0);
    if (pt.rot) {
      const d2r = Math.PI / 180;
      obj.rotation.set((pt.rot[0] || 0) * d2r, (pt.rot[1] || 0) * d2r, (pt.rot[2] || 0) * d2r);
    }
    if (pt.scale !== undefined) {
      if (Array.isArray(pt.scale)) obj.scale.set(pt.scale[0] || 1, pt.scale[1] || 1, pt.scale[2] || 1);
      else obj.scale.setScalar(Number(pt.scale) || 1);
    }
    obj.name = pt.name || `part_${idx}`;
    if (isInside) obj.userData.isCore = true;
    else outerMeshes.push(obj);
    parent.add(obj);
    partMap[obj.name] = obj;
  };

  parts.forEach((pt, idx) => buildOne(pt, idx, g, false));
  insideParts.forEach((pt, idx) => buildOne(pt, idx + 100, insideGroup, true));

  // Co giãn tổng thể về đúng size_m (nếu recipe hoặc prop chỉ định size_m)
  const targetSize = Number(p.size_m || rec.size_m || 0);
  if (targetSize > 0) {
    g.updateMatrixWorld(true);
    const bb = new THREE.Box3().setFromObject(g);
    if (!bb.isEmpty()) {
      const sz = bb.getSize(new THREE.Vector3());
      const curMax = Math.max(sz.x, sz.y, sz.z);
      if (curMax > 1e-5) {
        const ratio = targetSize / curMax;
        if (Math.abs(ratio - 1) > 0.02) g.scale.multiplyScalar(ratio);
      }
    }
  }

  // Khai báo slots (cho D1 attach)
  const slots = {};
  if (rec.slots && typeof rec.slots === 'object') {
    for (const [sn, pos] of Object.entries(rec.slots)) {
      const anchor = new THREE.Group();
      anchor.name = `slot_${sn}`;
      if (Array.isArray(pos) && pos.length === 3) anchor.position.set(pos[0], pos[1], pos[2]);
      g.add(anchor);
      slots[sn] = anchor;
    }
  }

  return {
    g,
    parts: partMap,
    slots,
    set: {
      inside_reveal: (v) => {
        const k = Math.max(0, Math.min(1, Number(v) || 0));
        outerMeshes.forEach((m) => {
          if (m.material) {
            m.material.transparent = k > 0.02;
            m.material.opacity = 1 - k * 0.78;
          }
        });
      },
    },
  };
}
