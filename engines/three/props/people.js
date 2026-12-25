// Người mẫu và bộ phận cơ thể — tách từ engines/three/props.js (PHẦN F2); props.js vẫn là cửa vào và re-export.
import { ARM_3D } from './kit.js';
import { applyClip, phaseAt } from './mocap.js';
import { skin } from './soul.js';
import * as SB from './studio_body.js';

/** Nhân vật 3D khớp nối thật (đứng trên mặt y=0, cao ~1.7m khi s=1), hỗ trợ pose động (idle/run/walk/squat/lift/curl/press/point/cheer/fall) + armL/armR + heat 0..1. */
export function mannequin(ctx, { parent = ctx.world, x = 0, y = 0, z = 0, color = 'white', accent = 'accent', pose = 'idle', heat = 0, tone = null } = {}) {
  const { THREE } = ctx, g = ctx.group(parent, x, y, z);
  const studio = Boolean(ctx.look3d && ctx.look3d.studio_body);   // PHẦN M2: thân mịn không mặt, cùng khung xương
  const root = ctx.group(g, 0, 0.88, 0); // hông tại y=0.88m
  const bodyM = ctx.toon(color), torsoM = ctx.toon(color), accM = ctx.toon(accent), darkM = ctx.toon('iron');
  if (studio && ctx.soul && color === 'white') skin(ctx, bodyM, tone);

  // Hông + thân trên + đầu
  if (!studio) ctx.add(new THREE.CylinderGeometry(0.14, 0.13, 0.14, 20), darkM, 0, 0, 0, root);
  const torso = ctx.group(root, 0, 0.06, 0);
  if (!studio) ctx.add(new THREE.CylinderGeometry(0.18, 0.14, 0.44, 24), torsoM, 0, 0.22, 0, torso);
  if (!studio) ctx.add(new THREE.BoxGeometry(0.24, 0.09, 0.22), accM, 0, 0.3, 0.02, torso); // đai/sọc ngực accent
  const heatHex = (ctx.job && ctx.job.world && ctx.job.world.colors && ctx.job.world.colors.heat_glow) || '#E8523A';
  let heatGlow = null;
  const head = ctx.group(torso, 0, studio && ctx.soul ? 0.468 : 0.5, 0);       // có hồn: cổ ngắn lại, đầu to hơn chút cho đọc được nét mặt
  if (studio && ctx.soul) head.scale.setScalar(1.12);
  if (studio) SB.studioTrunk(ctx, { root, torso, head, bodyM, torsoM });
  else {
  ctx.add(new THREE.CylinderGeometry(0.055, 0.065, 0.09, 16), bodyM, 0, 0.03, 0, head);
  ctx.add(new THREE.SphereGeometry(0.155, 28, 20), bodyM, 0, 0.17, 0, head);
  // Kính bảo hộ / visor 3D
  ctx.add(new THREE.BoxGeometry(0.23, 0.075, 0.12), accM, 0, 0.18, 0.11, head);
  ctx.add(new THREE.BoxGeometry(0.25, 0.03, 0.22), darkM, 0, 0.18, 0.01, head);
  }

  // Tay trái / phải (vai → khuỷu → bàn tay)
  const makeArm = (side) => {
    const sh = ctx.group(torso, side * (studio ? 0.185 : 0.22), studio ? 0.375 : 0.4, 0);
    if (studio) { const el = ctx.group(sh, 0, -0.26, 0); SB.studioArm(ctx, { sh, el, side, bodyM }); return { sh, el, side }; }
    ctx.add(new THREE.SphereGeometry(0.056, 16, 12), bodyM, 0, 0, 0, sh);
    ctx.add(new THREE.CylinderGeometry(0.046, 0.04, 0.26, 16), bodyM, 0, -0.13, 0, sh);
    const el = ctx.group(sh, 0, -0.26, 0);
    ctx.add(new THREE.SphereGeometry(0.044, 14, 10), bodyM, 0, 0, 0, el);
    ctx.add(new THREE.CylinderGeometry(0.04, 0.035, 0.24, 16), bodyM, 0, -0.12, 0, el);
    ctx.add(new THREE.SphereGeometry(0.048, 16, 12), bodyM, 0, -0.25, 0, el);
    return { sh, el, side };
  };
  const armL = makeArm(-1), armR = makeArm(1);
  const handSlot = (a) => { const h = new ctx.THREE.Object3D(); h.position.set(0, -0.33, 0.02); a.el.add(h); return h; };
  const slots = { hand_l: handSlot(armL), hand_r: handSlot(armR), head };                     // cầm vật: attach {to, slot: 'hand_r'}

  // Chân trái / phải (hông → gối → bàn chân/giày)
  const makeLeg = (side) => {
    const hip = ctx.group(root, side * (studio ? 0.085 : 0.1), -0.04, 0);
    if (studio) {
      const knee = ctx.group(hip, 0, -0.4, 0), foot = ctx.group(knee, 0, -0.39, 0.04);
      SB.studioLeg(ctx, { hip, knee, foot, side, bodyM }); return { hip, knee, foot, side };
    }
    ctx.add(new THREE.SphereGeometry(0.062, 16, 12), darkM, 0, 0, 0, hip);
    ctx.add(new THREE.CylinderGeometry(0.062, 0.05, 0.4, 16), bodyM, 0, -0.2, 0, hip);
    const knee = ctx.group(hip, 0, -0.4, 0);
    ctx.add(new THREE.SphereGeometry(0.052, 14, 10), bodyM, 0, 0, 0, knee);
    ctx.add(new THREE.CylinderGeometry(0.05, 0.042, 0.38, 16), bodyM, 0, -0.19, 0, knee);
    const foot = ctx.group(knee, 0, -0.39, 0.04);
    ctx.add(new THREE.BoxGeometry(0.11, 0.07, 0.22), accM, 0, -0.02, 0, foot);
    ctx.add(new THREE.BoxGeometry(0.115, 0.025, 0.23), 'white', 0, -0.055, 0, foot);
    return { hip, knee, foot, side };
  };
  const legL = makeLeg(-1), legR = makeLeg(1);

  const coldC = bodyM.color ? bodyM.color.clone() : new THREE.Color(ctx.C(color)), hotC = new THREE.Color(ctx.C('danger')), heatC = new THREE.Color(heatHex);
  const baseEm = torsoM.emissive ? torsoM.emissive.clone() : new THREE.Color(0x000000);
  let curPose = pose, curVal = 0, curHot = 0, curHeat = Math.max(0, Math.min(1, Number(heat) || 0)), curArmL = null, curArmR = null;

  const applyArmPreset = (arm, name, f) => {
    const p = ARM_3D[name];
    if (!p) return false;
    const s = arm.side;
    const w = name === 'wave' ? Math.sin(f * 0.35) * 0.35 : 0;
    arm.sh.rotation.set(p[0], p[1] * s, p[2] * s);
    arm.el.rotation.set(-p[3] + w, 0, 0);
    return true;
  };

  const J = { root, torso, head, armL, armR, legL, legR };
  let poseKeys = null;                                    // M2: khoá đổi tư thế (bind) → chuyển mượt
  let clipped = false;                                    // động tác quay thật xoay cả cổ chân và dời hông; tư thế khác không đặt lại hai chỗ này
  const playClip = (name, f) => {                         // pose 'clip:<tên>': chạy đúng tốc độ quay, tính từ mốc đặt tư thế; động tác một lần thì giữ khung cuối
    const c = ((ctx.job && ctx.job.mocap) || {})[name];
    if (!c) throw new Error(`mannequin: động tác 'clip:${name}' không có trong config/mocap_clips.json`);
    applyClip(J, c, phaseAt(c, f / (ctx.fps || 30))); clipped = !c.upper;
  };
  const poseInto = (p, f, u, from = 0) => {
    if (clipped) { legL.foot.rotation.set(0, 0, 0); legR.foot.rotation.set(0, 0, 0); clipped = false; }
    root.position.set(0, 0.88, 0); root.rotation.set(0, 0, 0);
    torso.rotation.set(0, 0, 0); head.rotation.set(0, 0, 0);
    legL.hip.rotation.set(0, 0, 0); legL.knee.rotation.set(0, 0, 0);
    legR.hip.rotation.set(0, 0, 0); legR.knee.rotation.set(0, 0, 0);
    armL.sh.rotation.set(0.06, 0, -0.08); armL.el.rotation.set(-0.15, 0, 0);
    armR.sh.rotation.set(0.06, 0, 0.08); armR.el.rotation.set(-0.15, 0, 0);

    if (String(p).startsWith('clip:')) {
      playClip(p.slice(5), f - from);
    } else if (studio && SB.STUDIO_POSES[p]) {
      SB.STUDIO_POSES[p](J, u);
    } else if (p === 'run' || p === 'sprint') {
      const ph = f * (p === 'sprint' ? 0.38 : 0.26) + u * Math.PI * 2;
      const s = Math.sin(ph), c = Math.cos(ph);
      root.position.y = 0.86 + Math.abs(s) * 0.08;
      torso.rotation.x = 0.24; torso.rotation.y = -s * 0.18;
      head.rotation.x = -0.14;
      legL.hip.rotation.x = -s * 0.85; legL.knee.rotation.x = Math.max(0.1, c * 0.95 + 0.45);
      legR.hip.rotation.x = s * 0.85; legR.knee.rotation.x = Math.max(0.1, -c * 0.95 + 0.45);
      armL.sh.rotation.x = s * 0.75 - 0.2; armL.el.rotation.x = -1.35;
      armR.sh.rotation.x = -s * 0.75 - 0.2; armR.el.rotation.x = -1.35;
    } else if (p === 'walk') {
      const ph = f * 0.16 + u * Math.PI * 2, s = Math.sin(ph), c = Math.cos(ph);
      root.position.y = 0.88 + Math.abs(s) * 0.03;
      legL.hip.rotation.x = -s * 0.45; legL.knee.rotation.x = Math.max(0, c * 0.4 + 0.15);
      legR.hip.rotation.x = s * 0.45; legR.knee.rotation.x = Math.max(0, -c * 0.4 + 0.15);
      armL.sh.rotation.x = s * 0.35; armL.el.rotation.x = -0.3;
      armR.sh.rotation.x = -s * 0.35; armR.el.rotation.x = -0.3;
    } else if (p === 'squat' || p === 'lift') {
      const d = u > 0 ? u : (0.5 - 0.5 * Math.cos(f * 0.15));
      root.position.y = 0.88 - d * 0.32;
      torso.rotation.x = d * 0.38;
      legL.hip.rotation.x = -d * 1.15; legL.knee.rotation.x = d * 1.85;
      legR.hip.rotation.x = -d * 1.15; legR.knee.rotation.x = d * 1.85;
      if (p === 'lift') {
        armL.sh.rotation.x = -1.2 - (1 - d) * 1.5; armL.el.rotation.x = -0.25;
        armR.sh.rotation.x = -1.2 - (1 - d) * 1.5; armR.el.rotation.x = -0.25;
      } else {
        armL.sh.rotation.x = -1.35; armR.sh.rotation.x = -1.35;
      }
    } else if (p === 'curl' || p === 'press') {
      const d = u > 0 ? u : (0.5 - 0.5 * Math.cos(f * 0.18));
      if (p === 'curl') {
        armL.sh.rotation.x = -0.15; armL.el.rotation.x = -0.3 - d * 1.85;
        armR.sh.rotation.x = -0.15; armR.el.rotation.x = -0.3 - d * 1.85;
      } else {
        armL.sh.rotation.set(-1.5 - d * 1.35, 0, -0.35); armL.el.rotation.x = -1.4 * (1 - d);
        armR.sh.rotation.set(-1.5 - d * 1.35, 0, 0.35); armR.el.rotation.x = -1.4 * (1 - d);
      }
    } else if (p === 'cheer' || p === 'jump') {
      const b = Math.abs(Math.sin(f * 0.22));
      root.position.y = 0.88 + b * 0.12;
      applyArmPreset(armL, 'cheer', f); applyArmPreset(armR, 'cheer', f);
    } else if (p === 'point' || p === 'present') {
      applyArmPreset(armR, p, f);
    } else if (p === 'fall') {
      const d = Math.min(1, u > 0 ? u : f / 35);
      root.rotation.z = d * 1.35; root.position.y = 0.88 * (1 - d * 0.75);
      armL.sh.rotation.set(-1.8, 0, -0.6); armR.sh.rotation.set(-2.1, 0, 0.6);
    } else {
      const br = Math.sin(f * 0.1);
      root.position.y = 0.88 + br * 0.012;
      head.rotation.z = Math.sin(f * 0.06) * 0.04;
    }
  };

  const update = (f = 0) => {
    const u = curVal || 0;
    if (poseKeys) SB.blendPoses(J, (p, from) => poseInto(p, f, u, from), poseKeys, f, 10);
    else poseInto(curPose || 'idle', f, u);
    if (curArmL) applyArmPreset(armL, curArmL, f);
    if (curArmR) applyArmPreset(armR, curArmR, f);
    bodyM.color.copy(coldC).lerp(hotC, curHot);
    const th = Math.max(curHot, curHeat);
    torsoM.color.copy(coldC).lerp(curHeat >= curHot ? heatC : hotC, th * 0.78);
    if (torsoM.emissive) torsoM.emissive.copy(baseEm).lerp(heatC, curHeat * 0.58);
    if (curHeat > 0.01 && !heatGlow && ctx.glow) {
      heatGlow = ctx.glow(heatHex, 0.72, torso, 0, 0.24, 0.04, 0);
      if (heatGlow) heatGlow.userData.noFrame = true;
    }
    if (heatGlow) {
      heatGlow.visible = curHeat > 0.01;
      const gs = curHeat > 0.01 ? 0.72 * (0.65 + 0.35 * curHeat) : 0.001;
      heatGlow.scale.set(gs, gs, 1);
      if (heatGlow.material) heatGlow.material.opacity = curHeat * 0.36;
    }
  };
  update(0);
  if (ctx.cast) ctx.cast.push({ J });                                 // D-047: người của sa bàn đang dựng → react.js phủ cảm xúc
  return {
    g,
    update,
    joints: J,
    slots,
    bind: studio ? (keys) => { const k = keys.filter((q) => q.pose !== undefined); poseKeys = k.length > 1 ? k : null; } : null,
    setPose: (v) => { curPose = v; },
    setValue: (v) => { curVal = v; },
    setHot: (v) => { curHot = Math.max(0, Math.min(1, Number(v) || 0)); },
    setHeat: (v) => { curHeat = Math.max(0, Math.min(1, Number(v) || 0)); },
    setArmL: (v) => { curArmL = v; },
    setArmR: (v) => { curArmR = v; },
  };
}

/** A4. Trái tim 3D: 2 thuỳ tròn + đỉnh nhọn mượt + cung động mạch chủ gọn gàng, nhịp đập theo value. */
export function heart(ctx, { parent = ctx.world, x = 0, y = 0, z = 0, r = 0.34, color = 'danger' } = {}) {
  const { THREE } = ctx, g = ctx.group(parent, x, y, z);
  const body = ctx.group(g, 0, r * 1.1, 0);
  for (const s of [-1, 1]) {
    const lobe = ctx.add(new THREE.SphereGeometry(r * 0.56, 24, 18), color, s * r * 0.4, r * 0.24, 0, body);
    lobe.scale.set(1.0, 1.05, 0.78);
  }
  const cone = ctx.add(new THREE.ConeGeometry(r * 0.85, r * 1.22, 28), color, 0, -r * 0.34, 0, body);
  cone.rotation.x = Math.PI;
  cone.scale.set(1.05, 1.0, 0.72);
  const arch = ctx.add(new THREE.TorusGeometry(r * 0.2, r * 0.075, 10, 20, Math.PI * 0.9), color, -r * 0.04, r * 0.62, 0, body);
  arch.rotation.z = 0.2;
  const setValue = (v = 0) => { const s = 1 + Math.sin(v * Math.PI * 2) * 0.14; body.scale.set(s, s, s); };
  return { g, setValue };
}

/** A5. Phổi 3D: khí quản + 2 lá phổi phồng/xẹp theo value. */
export function lungs(ctx, { parent = ctx.world, x = 0, y = 0, z = 0, r = 0.42, color = 'accent_hi' } = {}) {
  const { THREE } = ctx, g = ctx.group(parent, x, y, z);
  ctx.add(new THREE.CylinderGeometry(r * 0.12, r * 0.12, r * 0.9, 16), 'white', 0, r * 1.45, 0, g);
  const lobes = [];
  for (const s of [-1, 1]) {
    const lb = ctx.group(g, s * r * 0.55, r * 0.85, 0);
    const m = ctx.add(new THREE.SphereGeometry(r * 0.48, 24, 18), color, 0, 0, 0, lb);
    m.scale.set(0.85, 1.45, 0.75);
    lobes.push(lb);
  }
  const setValue = (v = 0) => {
    const k = 1 + 0.18 * Math.sin(v * Math.PI * 2);
    lobes.forEach((lb) => lb.scale.set(k, k, k));
  };
  return { g, setValue };
}

/** A6. Bộ não 3D: 2 bán cầu đại não + các nếp gấp cuộn não nổi rõ bên ngoài + tiểu não + cuống não. */
export function brain(ctx, { parent = ctx.world, x = 0, y = 0, z = 0, r = 0.38, color = 'white' } = {}) {
  const { THREE } = ctx, g = ctx.group(parent, x, y, z);
  const core = ctx.group(g, 0, r * 0.95, 0);
  for (const s of [-1, 1]) {
    const h = ctx.add(new THREE.SphereGeometry(r * 0.56, 28, 20), color, s * r * 0.33, r * 0.05, 0, core);
    h.scale.set(0.76, 0.84, 1.15);
    // Nếp gấp hồi não (gyri) nổi rõ trên bề mặt ngoài để shader mực vẽ đường cuộn não thật
    const gyri = [
      [s * r * 0.42, r * 0.28, r * 0.18, 0.35, 0.2, 0.45 * s],
      [s * r * 0.48, r * 0.05, r * 0.34, -0.25, 0.4 * s, -0.3 * s],
      [s * r * 0.45, -r * 0.08, -r * 0.12, 0.4, -0.3 * s, 0.5 * s],
      [s * r * 0.34, r * 0.36, -r * 0.22, -0.35, 0.15, -0.35 * s],
    ];
    for (const [gx, gy, gz, rx, ry, rz] of gyri) {
      const cap = ctx.add(new THREE.CapsuleGeometry(r * 0.11, r * 0.28, 6, 12), color, gx, gy, gz, core);
      cap.rotation.set(rx, ry, rz);
    }
    // Tiểu não (cerebellum) ở phía sau dưới
    const cb = ctx.add(new THREE.SphereGeometry(r * 0.26, 20, 14), color, s * r * 0.24, -r * 0.36, -r * 0.32, core);
    cb.scale.set(0.95, 0.72, 0.88);
  }
  // Cuống não (brain stem)
  const stem = ctx.add(new THREE.CylinderGeometry(r * 0.12, r * 0.09, r * 0.38, 16), color, 0, -r * 0.56, -r * 0.2, core);
  stem.rotation.x = 0.22;
  const gl = ctx.glow('accent', r * 2.1, core, 0, 0, 0, 0.18);
  const setValue = (v = 0) => { gl.material.opacity = 0.15 + 0.45 * Math.abs(Math.sin(v * Math.PI * 2)); };
  return { g, setValue };
}

/** A7. Tế bào / hồng cầu 3D: đĩa lõm 2 mặt, phồng/teo theo value. */
export function cell(ctx, { parent = ctx.world, x = 0, y = 0, z = 0, r = 0.34, color = 'danger' } = {}) {
  const { THREE } = ctx, g = ctx.group(parent, x, y, z);
  const body = ctx.group(g, 0, r * 0.5, 0);
  const tr = ctx.add(new THREE.TorusGeometry(r * 0.68, r * 0.28, 18, 40), color, 0, 0, 0, body);
  tr.rotation.x = Math.PI / 2;
  ctx.add(new THREE.CylinderGeometry(r * 0.58, r * 0.58, r * 0.22, 32), color, 0, 0, 0, body);
  const setValue = (v = 0) => { body.scale.set(1 + v * 0.25, 1 + v * 0.45, 1 + v * 0.25); };
  return { g, setValue };
}

export function muscle(ctx, { parent = ctx.world, x = 0, y = 0, z = 0, r = 0.34 } = {}) {
  const { THREE } = ctx, g = ctx.group(parent, x, y, z);
  ctx.add(new THREE.CylinderGeometry(r * 0.34, r * 0.38, r * 1.2, 20), 'white', -r * 0.3, r * 0.45, 0, g).rotation.z = Math.PI / 2;
  const bi = ctx.add(new THREE.SphereGeometry(r * 0.52, 24, 18), 'danger', -r * 0.25, r * 0.78, 0, g);
  const fa = ctx.group(g, r * 0.25, r * 0.45, 0);
  ctx.add(new THREE.CylinderGeometry(r * 0.3, r * 0.34, r * 1.1, 20), 'white', 0, r * 0.45, 0, fa);
  ctx.add(new THREE.SphereGeometry(r * 0.38, 18, 14), 'accent', 0, r * 1.05, 0, fa);
  const setValue = (v = 0) => {
    const s = 1 + v * 0.38; bi.scale.set(s, s, s); fa.rotation.z = v * 0.45;
  };
  setValue(0.3);
  return { g, setValue };
}
