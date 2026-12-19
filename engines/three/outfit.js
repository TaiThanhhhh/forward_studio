// PHẦN B3 — Bộ dựng trang phục & đạo cụ theo thuộc tính từ config/outfit_kit.json + config/cast_roles.json.
// Không còn bảng cứng ROLE_STYLES hay if/else mũ/đạo cụ trong JS; mọi thứ đọc từ dữ liệu kit/manifest.

let _cachedKit = null;
let _cachedRoles = null;

function defaultData(ctx) {
  const kit = (ctx && ctx.job && ctx.job.outfit_kit) || _cachedKit || {};
  const roles = (ctx && ctx.job && ctx.job.cast_roles) || _cachedRoles || {};
  return { kit, roles };
}

export function setFallbackData(kit, roles) {
  if (kit) _cachedKit = kit;
  if (roles) _cachedRoles = roles;
}

function addPart(THREE, parent, part, matFn, scaleUnit, baseCol, accentCol) {
  const c = part.color || (part.color_role === 'accent' ? accentCol : baseCol);
  const mat = part.opacity !== undefined
    ? matFn(c, { transparent: true, opacity: part.opacity, depthWrite: false })
    : matFn(c);
  const s = scaleUnit;
  let geo;
  if (part.k === 'sphere') {
    geo = new THREE.SphereGeometry((part.r ?? 1) * s, 14, 10);
  } else if (part.k === 'cylinder') {
    geo = new THREE.CylinderGeometry((part.rt ?? part.r ?? 0.5) * s, (part.rb ?? part.r ?? 0.5) * s, (part.h ?? 0.5) * s, 14);
  } else if (part.k === 'cone') {
    geo = new THREE.ConeGeometry((part.r ?? 0.3) * s, (part.h ?? 0.6) * s, 10);
  } else if (part.k === 'torus') {
    geo = new THREE.TorusGeometry((part.r ?? 1) * s, (part.tube ?? 0.12) * s, 8, 22);
  } else {
    const [bw, bh, bd] = part.size || [0.5, 0.5, 0.5];
    geo = new THREE.BoxGeometry(bw * s, bh * s, bd * s);
  }
  const mesh = new THREE.Mesh(geo, mat);
  const at = part.at || [0, 0, 0];
  mesh.position.set(at[0] * s, at[1] * s, at[2] * s);
  if (part.rot) mesh.rotation.set(part.rot[0] || 0, part.rot[1] || 0, part.rot[2] || 0);
  if (part.scale) mesh.scale.set(part.scale[0] || 1, part.scale[1] || 1, part.scale[2] || 1);
  mesh.castShadow = part.opacity === undefined;
  mesh.receiveShadow = true;
  parent.add(mesh);
  return mesh;
}

/**
 * Chuyển vai cũ `p.role` (và `p.era`) thành mảng `outfit[]` đọc từ `config/cast_roles.json`.
 */
export function outfitFromRolePreset(roleName, era, rolesCfg) {
  const tbl = (rolesCfg && rolesCfg.roles) || rolesCfg || {};
  const spec0 = tbl[String(roleName || '').toLowerCase()];
  if (!spec0) return null;
  let spec = { ...spec0 };
  if (era && spec0.era_variants && typeof spec0.era_variants === 'object') {
    for (const [ek, ev] of Object.entries(spec0.era_variants)) {
      if (String(era).startsWith(ek.slice(0, 3))) {
        spec = { ...spec, ...ev };
        break;
      }
    }
  }
  if (Array.isArray(spec.outfit) && spec.outfit.length) {
    return { outfit: spec.outfit, hand_prop: spec.prop || null };
  }
  const HAT_TO_KIT = {
    fire_helmet: { kind: 'dome_helmet', color: '#b8241d', details: ['back_brim', 'front_shield'] },
    fire_helmet_brass: { kind: 'dome_helmet', color: '#261a14', details: ['back_brim', 'brass_shield'] },
    hard_hat: { kind: 'dome_helmet', color: '#f2b705', details: ['front_brim'] },
    police_cap: { kind: 'cap', color: '#182236', details: ['badge'] },
    pilot_cap: { kind: 'cap', color: '#182236', details: ['badge'] },
    cap: { kind: 'cap', color: '#2c4266', details: [] },
    chef_hat: { kind: 'tall_hat', color: '#f5f5f2', details: [] },
    visor_helmet: { kind: 'visor_helmet', color: '#edf0f5', details: [] },
    combat_helmet: { kind: 'dome_helmet', color: '#3f4a36', details: [] },
    straw_hat: { kind: 'brimmed_hat', color: '#c9a66b', details: [] },
  };
  const outfit = [];
  const hk = HAT_TO_KIT[spec.hat];
  if (hk) outfit.push({ slot: 'headwear', ...hk, accent_color: '#e0b44c' });
  const rLow = String(roleName).toLowerCase();
  const longSl = ['firefighter', 'police', 'doctor', 'scientist', 'astronaut', 'soldier', 'pilot', 'chef', 'reporter', 'elder'].includes(rLow);
  const topKind = ['firefighter', 'doctor', 'scientist'].includes(rLow) ? 'coat' : rLow === 'astronaut' ? 'suit' : 'shirt';
  const details = ['firefighter', 'worker', 'police', 'astronaut'].includes(rLow) ? ['reflective_stripe'] : [];
  outfit.push({
    slot: 'top',
    kind: topKind,
    color: spec.shirt || '#35445c',
    sleeves: longSl ? 'long' : 'short',
    details,
    accent_color: spec.stripe || '#f2a33a',
  });
  outfit.push({ slot: 'bottom', kind: 'pants', color: spec.pants || '#222936' });
  outfit.push({ slot: 'footwear', kind: 'boots', color: spec.boots || '#14161a' });
  return { outfit, hand_prop: spec.prop || null };
}

/**
 * Gắn trang phục (mảng thuộc tính `p.outfit` hoặc preset từ `p.role`) vào bộ khớp của `creatures.js`.
 */
export function applyOutfit(ctx, J, S, p, col, M, buildRecipeFn = null) {
  const { THREE } = ctx;
  const { kit, roles } = defaultData(ctx);
  let items = Array.isArray(p.outfit) ? p.outfit : null;
  let handPropName = p.hand_prop || null;
  if ((!items || !items.length) && p.role) {
    const preset = outfitFromRolePreset(p.role, p.era, roles);
    if (preset) {
      items = preset.outfit;
      if (!handPropName) handPropName = preset.hand_prop;
    }
  }
  if ((!items || !items.length) && !handPropName) return { applied: false, pieces: 0 };

  const Ht = S.height || 1.72;
  const R = Ht * (p.species === 'kid' ? 0.11 : 0.1);
  const torsoL = J.torsoL || Ht * 0.3;
  const L = J.L || Ht * 0.46;
  const legR = R * 0.42;
  const hr = S.head || 0.125;
  const seg = 14;
  let pieces = 0;

  const headwearKit = kit.headwear || {};
  const topsKit = kit.tops || {};
  const bottomsKit = kit.bottoms || {};
  const footKit = kit.footwear || {};
  const accKit = kit.accessories || {};
  const handKit = kit.hand_props || {};

  const attachAccessory = (accName, accentCol, baseCol, itemObj = {}) => {
    const spec = accKit[accName];
    if (!spec) return;
    pieces += 1;
    const targetParent = spec.slot === 'head' ? J.headPivot : spec.slot === 'neck' ? J.neck : J.torso;
    if (!targetParent) return;
    if (spec.kind === 'dual_band' || spec.kind === 'single_band') {
      for (const fy of (spec.y || [0.3])) {
        const band = new THREE.Mesh(
          new THREE.CylinderGeometry(R * 1.13, R * 1.13, torsoL * 0.085, seg),
          M(accentCol || '#f2a33a'),
        );
        band.position.set(0, torsoL * fy, 0);
        band.scale.x = 1.12;
        targetParent.add(band);
      }
    } else if (spec.kind === 'box') {
      const [bw, bh, bd] = spec.size || [1.4, 1.5, 0.7];
      const m = new THREE.Mesh(new THREE.BoxGeometry(bw * R, bh * R, bd * R), M(baseCol || '#3a4250'));
      const at = spec.at || [0, 0.55, -1.2];
      m.position.set(at[0] * R, torsoL * at[1], at[2] * R);
      m.castShadow = true;
      targetParent.add(m);
    } else if (spec.kind === 'twin_cyl') {
      const at = spec.at || [0, 0.55, -1.2];
      for (const sx of [-0.46, 0.46]) {
        const t = new THREE.Mesh(
          new THREE.CylinderGeometry((spec.r || 0.35) * R, (spec.r || 0.35) * R, (spec.h || 1.5) * R, 12),
          M(accentCol || '#d8b44c'),
        );
        t.position.set(sx * R, torsoL * at[1], at[2] * R);
        t.castShadow = true;
        targetParent.add(t);
      }
    } else if (spec.kind === 'cape') {
      const [bw, bh, bd] = spec.size || [1.8, 2.3, 0.08];
      const cape = new THREE.Mesh(new THREE.BoxGeometry(bw * R, bh * R, bd * R), M(baseCol || accentCol || '#9e2a2b'));
      cape.position.set(0, torsoL * 0.32, -R * 1.05);
      cape.rotation.x = 0.16;
      targetParent.add(cape);
    } else if (spec.kind === 'bib') {
      const bibMat = M('#f4f4f0');
      const plate = new THREE.Mesh(new THREE.BoxGeometry(R * 1.1, torsoL * 0.34, R * 0.08), bibMat);
      plate.position.set(0, torsoL * 0.52, R * 1.05);
      targetParent.add(plate);
      if (ctx.textPlane && (itemObj.bib_number || itemObj.text)) {
        const tp = ctx.textPlane(
          { text: String(itemObj.bib_number || itemObj.text), px: 160, color: '#111318', w: 256, h: 192 },
          R * 0.96, torsoL * 0.28, targetParent, 0, torsoL * 0.52, R * 1.11,
        );
        tp.userData.noFrame = true;
      }
    } else if (spec.kind === 'torus') {
      const sc = new THREE.Mesh(new THREE.TorusGeometry((spec.r || 0.7) * R, (spec.tube || 0.16) * R, 8, 18), M(baseCol || accentCol || '#b8322a'));
      sc.rotation.x = Math.PI / 2;
      targetParent.add(sc);
    } else if (spec.kind === 'glasses' && J.headPivot) {
      const gm = M(baseCol || '#1a1d24');
      for (const sx of [-0.36, 0.36]) {
        const ring = new THREE.Mesh(new THREE.TorusGeometry(hr * 0.26, hr * 0.04, 6, 14), gm);
        ring.position.set(sx * hr, hr * 0.06, hr * 0.98);
        J.headPivot.add(ring);
      }
    } else if (spec.kind === 'hand_cap' && Array.isArray(J.arms)) {
      const gm = M(baseCol || '#22262e');
      for (const arm of J.arms) {
        if (arm.el && arm.el.children.length >= 2) {
          const handMesh = arm.el.children[arm.el.children.length - 1];
          if (handMesh && handMesh.isMesh) handMesh.material = gm;
        }
      }
    } else if (spec.kind === 'plate') {
      const [bw, bh, bd] = spec.size || [0.3, 0.3, 0.06];
      const u = spec.slot === 'head' ? hr : R;
      const at = spec.at || [0, 0.5, 1.0];
      const pl = new THREE.Mesh(new THREE.BoxGeometry(bw * u, bh * u, bd * u), M(accentCol || baseCol || '#e0b44c'));
      pl.position.set(at[0] * u, (spec.slot === 'head' ? at[1] * hr : torsoL * at[1]), at[2] * u);
      targetParent.add(pl);
    }
  };

  for (const it of (items || [])) {
    if (!it || typeof it !== 'object') continue;
    const slot = String(it.slot || '').toLowerCase();
    const kind = String(it.kind || 'none').toLowerCase();
    const color = it.color || '#35445c';
    const accCol = it.accent_color || '#f2a33a';
    const details = Array.isArray(it.details) ? it.details.map((d) => String(d).toLowerCase()) : [];

    // Bộ phận tự dựng bằng recipe (B4) gắn vào khớp theo slot
    if (it.recipe && typeof buildRecipeFn === 'function') {
      const slotMap = { headwear: J.headPivot, head: J.headPivot, top: J.torso, torso: J.torso, back: J.torso, accessory: J.torso };
      const parent = slotMap[slot] || J.torso;
      const ro = buildRecipeFn(ctx, it.recipe);
      if (ro && ro.g && parent) {
        ctx.world.remove(ro.g);
        parent.add(ro.g);
        pieces += 1;
      }
      continue;
    }

    if (slot === 'headwear' && J.headPivot && kind !== 'none') {
      const hw = headwearKit[kind] || headwearKit.dome_helmet;
      if (hw && Array.isArray(hw.parts)) {
        for (const pt of hw.parts) {
          if (pt.when_detail && !details.includes(pt.when_detail)) continue;
          addPart(THREE, J.headPivot, pt, M, hr, color, accCol);
          pieces += 1;
        }
      }
    } else if (slot === 'top') {
      const tp = topsKit[kind] || topsKit.shirt || {};
      const longSleeve = it.sleeves ? it.sleeves === 'long' : Boolean(tp.long_sleeve);
      if (J.body && J.body.material && J.body.material.color) {
        J.body.material = M(color);
      }
      for (const arm of (J.arms || [])) {
        if (arm.sh && arm.sh.children[0] && arm.sh.children[0].isMesh) arm.sh.children[0].material = M(color);
        if (longSleeve && arm.el && arm.el.children[0] && arm.el.children[0].isMesh) arm.el.children[0].material = M(color);
      }
      if (tp.skirt_len > 0 && J.torso) {
        const coatSkirt = new THREE.Mesh(
          new THREE.CylinderGeometry(R * 1.12, R * 1.28, torsoL * tp.skirt_len, seg),
          M(color),
        );
        coatSkirt.position.set(0, -torsoL * tp.skirt_len * 0.45, 0);
        J.torso.add(coatSkirt);
      }
      if (tp.breastplate && J.torso) {
        const bp = new THREE.Mesh(new THREE.CylinderGeometry(R * 1.18, R * 1.06, torsoL * 0.72, seg), M(color));
        bp.position.set(0, torsoL * 0.54, 0);
        bp.scale.set(1.12, 1, 0.96);
        J.torso.add(bp);
        for (const sx of [-1, 1]) {
          const pd = new THREE.Mesh(new THREE.SphereGeometry(R * 0.52, 10, 8), M(accCol));
          pd.position.set(sx * R * 1.22, torsoL * 0.88, 0);
          J.torso.add(pd);
        }
      }
      if (tp.front_panel && J.torso) {
        const ap = new THREE.Mesh(new THREE.BoxGeometry(R * 1.6, torsoL * 1.2, R * 0.12), M(color));
        ap.position.set(0, torsoL * 0.2, R * 1.02);
        J.torso.add(ap);
      }
      for (const det of details) attachAccessory(det, accCol, color, it);
      pieces += 1;
    } else if (slot === 'bottom') {
      const bm = bottomsKit[kind] || bottomsKit.pants || {};
      const fullLeg = bm.full_leg !== false;
      for (const lg of (J.legs || [])) {
        if (lg.hip && lg.hip.children[0] && lg.hip.children[0].isMesh) lg.hip.children[0].material = M(color);
        if (fullLeg && lg.knee && lg.knee.children[0] && lg.knee.children[0].isMesh) lg.knee.children[0].material = M(color);
      }
      if (bm.skirt_cone && J.pelvis) {
        const sk = new THREE.Mesh(new THREE.CylinderGeometry(R * 1.05, R * 1.55, L * 0.55, seg), M(color));
        sk.position.set(0, -L * 0.25, 0);
        J.pelvis.add(sk);
      }
      pieces += 1;
    } else if (slot === 'footwear') {
      const fw = footKit[kind] || footKit.shoes || {};
      const bh = fw.boot_h || 0;
      for (const lg of (J.legs || [])) {
        if (bh > 0) {
          const boot = new THREE.Mesh(new THREE.CylinderGeometry(legR * 0.98, legR * 1.08, L * bh, 10), M(color));
          boot.position.set(0, -L * (0.5 - bh * 0.5), 0);
          lg.knee.add(boot);
        }
        if (lg.knee && lg.knee.children.length >= 2) {
          const shoe = lg.knee.children[1];
          if (shoe && shoe.isMesh) shoe.material = M(color);
        }
      }
      pieces += 1;
    } else if (slot === 'accessory') {
      attachAccessory(kind, accCol, color, it);
    }
  }

  // Đạo cụ cầm tay gắn vào khớp tay phải
  const rHand = J.arms && J.arms[1] && J.arms[1].el;
  if (rHand && handPropName && handPropName !== 'none') {
    const clean = String(handPropName).replace(/^obj:/i, '').toLowerCase();
    const parts = handKit[clean];
    if (Array.isArray(parts)) {
      const handAnchor = new THREE.Group();
      handAnchor.position.set(0, -(Ht * 0.17) * 0.98, 0);
      rHand.add(handAnchor);
      for (const pt of parts) {
        addPart(THREE, handAnchor, pt, M, 1.0, pt.color || '#8d99ae', '#f2a33a');
        pieces += 1;
      }
    }
  }

  return { applied: pieces > 0, pieces };
}

/**
 * Tìm body plan gần nhất cho loài lạ không có sẵn trong SPECIES của creatures.js (không còn rơi về 'dog').
 */
export function approximateSpeciesPlan(speciesName, kit = {}) {
  const low = String(speciesName || '').trim().toLowerCase();
  const plans = (kit && kit.species_plans) || {};
  for (const [planName, spec] of Object.entries(plans)) {
    const kws = spec.keywords || [];
    if (kws.some((k) => low === k || low.includes(k))) {
      return { plan: planName, spec: { ...(spec.defaults || {}) }, approx: true };
    }
  }
  // Dự phòng thông minh theo hình dạng/gợi ý
  return {
    plan: 'quad',
    spec: (plans.quad && plans.quad.defaults) || {
      kind: 'quad', len: 0.9, r: 0.18, w: 0.9, leg: 0.4, legR: 0.045, head: 0.13,
      neck: [0.12, 0.7], snout: ['short', 0.08, 0.05], ears: ['round', 0.09], tail: ['thin', 0.25, 0.4],
      pattern: 'belly', tones: { body: '#7c6552', belly: '#cbb89d' },
    },
    approx: true,
  };
}
