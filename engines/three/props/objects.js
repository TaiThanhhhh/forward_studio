// Đồ vật thường ngày, thể thao, máy móc — tách từ engines/three/props.js (PHẦN F2); props.js vẫn là cửa vào và re-export.
import { ICONS, iconFor } from '../../html/icons.js';
import { HAS_DOM, ring, rod } from './kit.js';
import { setCol } from './sets.js';

// ===========================================================================
// ĐẠO CỤ 3D THEO 4 VŨ TRỤ KÊNH (A–D) + KHOA HỌC / ĐỜI SỐNG / VŨ TRỤ
// ===========================================================================

/** A1. Giày chạy bộ 3D: đế đệm dày, thân nghiêng, cổ giày, dây giày; value làm cong/nén đế. */
export function shoe(ctx, { parent = ctx.world, x = 0, y = 0, z = 0, color = 'accent', sole = 'white' } = {}) {
  const { THREE } = ctx, g = ctx.group(parent, x, y, z);
  const soleG = ctx.group(g, 0, 0.045, 0);
  ctx.add(new THREE.BoxGeometry(0.64, 0.08, 0.26), sole, 0, 0, 0, soleG);
  ctx.add(new THREE.BoxGeometry(0.66, 0.025, 0.27), 'iron', 0, -0.045, 0, soleG);
  const upper = ctx.group(g, -0.03, 0.15, 0);
  ctx.add(new THREE.BoxGeometry(0.5, 0.16, 0.23), color, 0, 0, 0, upper);
  ctx.add(new THREE.CylinderGeometry(0.11, 0.12, 0.16, 20), 'iron', -0.14, 0.06, 0, upper);
  for (let i = 0; i < 3; i++) ctx.add(new THREE.BoxGeometry(0.025, 0.03, 0.24), sole, 0.04 + i * 0.065, 0.08, 0, upper);
  const setValue = (v = 0) => { soleG.scale.y = Math.max(0.45, 1 - v * 0.35); upper.position.y = 0.15 - v * 0.025; };
  return { g, setValue };
}

/** A2. Bình nước thể thao 3D: vỏ trong, mực nước động theo water/value, nắp vòi accent. */
export function bottle(ctx, { parent = ctx.world, x = 0, y = 0, z = 0, r = 0.2, h = 0.72, water = 0.65, color = 'water' } = {}) {
  const { THREE } = ctx, g = ctx.group(parent, x, y, z);
  ring(ctx, r, 0.016, g, 0.02); ring(ctx, r, 0.016, g, h * 0.78);
  const sides = ctx.group(g); sides.userData.facing = true;
  for (const s of [-1, 1]) rod(ctx, [s * r, 0.02, 0], [s * r, h * 0.78, 0], 0.016, 'white', sides);
  const wall = ctx.add(new THREE.CylinderGeometry(r, r, h * 0.76, 36, 1, true), new THREE.MeshBasicMaterial({ color: ctx.C('white'), transparent: true, opacity: 0.08, side: THREE.DoubleSide, depthWrite: false }), 0, h * 0.4, 0, g, { cast: false });
  wall.userData.ndSkip = true;
  ctx.add(new THREE.CylinderGeometry(r * 0.55, r * 0.95, h * 0.12, 32), 'accent', 0, h * 0.84, 0, g);
  ctx.add(new THREE.CylinderGeometry(r * 0.22, r * 0.26, h * 0.1, 20), 'white', 0, h * 0.94, 0, g);
  const liq = ctx.add(new THREE.CylinderGeometry(r * 0.9, r * 0.9, 1, 32), color, 0, 0, 0, g, { cast: false });
  const setWater = (w = 0.65) => {
    const wh = Math.max(0.02, Math.min(1, w)) * h * 0.72;
    liq.scale.y = wh; liq.position.y = wh / 2 + 0.03;
  };
  setWater(water);
  return { g, setWater, setValue: setWater };
}

/** A3. Đồng hồ bấm giờ (stopwatch) 3D: vỏ kim loại, nút bấm đỉnh, kim giây quay theo value. */
export function stopwatch(ctx, { parent = ctx.world, x = 0, y = 0, z = 0, r = 0.36 } = {}) {
  const { THREE } = ctx, g = ctx.group(parent, x, y, z);
  ctx.add(new THREE.CylinderGeometry(r + 0.04, r + 0.04, 0.1, 48), 'metal', 0, r + 0.04, 0, g).rotation.x = Math.PI / 2;
  ctx.add(new THREE.CylinderGeometry(r, r, 0.11, 48), 'dial', 0, r + 0.04, 0, g).rotation.x = Math.PI / 2;
  ctx.add(new THREE.CylinderGeometry(0.05, 0.05, 0.12, 20), 'accent', 0, r * 2 + 0.1, 0, g);
  ctx.add(new THREE.BoxGeometry(0.14, 0.04, 0.06), 'accent', 0, r * 2 + 0.16, 0, g);
  for (let i = 0; i < 12; i++) {
    const a = i / 12 * Math.PI * 2;
    const tk = ctx.add(new THREE.BoxGeometry(0.02, r * 0.14, 0.02), 'ink_text', Math.sin(a) * r * 0.8, r + 0.04 + Math.cos(a) * r * 0.8, 0.06, g);
    tk.rotation.z = -a;
  }
  const hand = ctx.group(g, 0, r + 0.04, 0.07);
  ctx.add(new THREE.BoxGeometry(0.024, r * 0.76, 0.02), 'danger', 0, r * 0.32, 0, hand);
  ctx.add(new THREE.CylinderGeometry(0.04, 0.04, 0.03, 16), 'danger', 0, 0, 0, hand).rotation.x = Math.PI / 2;
  const setValue = (v = 0) => { hand.rotation.z = -v * Math.PI * 2; };
  return { g, setValue };
}

/** A8. Huy chương 3D + Cúp 3D + Đường chạy 3D. */
export function medal(ctx, { parent = ctx.world, x = 0, y = 0, z = 0, r = 0.28 } = {}) {
  const { THREE } = ctx, g = ctx.group(parent, x, y, z);
  for (const s of [-1, 1]) {
    const rb = ctx.add(new THREE.BoxGeometry(r * 0.36, r * 1.1, 0.03), 'accent', s * r * 0.26, r * 1.45, -0.02, g);
    rb.rotation.z = s * 0.24;
  }
  ctx.add(new THREE.CylinderGeometry(r, r, 0.07, 40), 'orange', 0, r * 0.85, 0, g).rotation.x = Math.PI / 2;
  ctx.add(new THREE.CylinderGeometry(r * 0.76, r * 0.76, 0.08, 6), 'white', 0, r * 0.85, 0, g).rotation.x = Math.PI / 2;
  return { g };
}

export function trophy(ctx, { parent = ctx.world, x = 0, y = 0, z = 0, h = 0.78 } = {}) {
  const { THREE } = ctx, g = ctx.group(parent, x, y, z);
  ctx.add(new THREE.BoxGeometry(h * 0.44, h * 0.16, h * 0.44), 'iron', 0, h * 0.08, 0, g);
  ctx.add(new THREE.CylinderGeometry(h * 0.07, h * 0.11, h * 0.28, 20), 'orange', 0, h * 0.3, 0, g);
  ctx.add(new THREE.CylinderGeometry(h * 0.28, h * 0.14, h * 0.44, 32), 'orange', 0, h * 0.64, 0, g);
  for (const s of [-1, 1]) {
    const hd = ctx.add(new THREE.TorusGeometry(h * 0.13, h * 0.03, 12, 24), 'orange', s * h * 0.24, h * 0.64, 0, g);
    hd.rotation.z = Math.PI / 2;
  }
  return { g };
}

export function track(ctx, { parent = ctx.world, x = 0, y = 0, z = 0, w = 4.2, d = 1.8 } = {}) {
  const { THREE } = ctx, g = ctx.group(parent, x, y, z);
  const tc = setCol(ctx, null, 'tartan'), lc = setCol(ctx, null, 'track_line');
  const tTex = HAS_DOM && ctx.P && ctx.P.tartanTrack ? ctx.P.tex(ctx.P.tartanTrack(21, tc, lc, 256, 4), Math.max(1, Math.round(w / 1.8)), 1) : null;
  ctx.add(new THREE.BoxGeometry(w, 0.08, d), tTex ? ctx.toon('#ffffff', { map: tTex }) : tc, 0, 0.04, 0, g);
  ctx.add(new THREE.BoxGeometry(w, 0.11, 0.06), 'white', 0, 0.055, -d / 2 - 0.03, g);
  ctx.add(new THREE.BoxGeometry(w, 0.11, 0.06), 'white', 0, 0.055, d / 2 + 0.03, g);
  return { g };
}

/** B1–B6. Đạo cụ Strength & Fitness: dumbbell, barbell (uốn cong theo value), kettlebell, weightplate, shaker, muscle. */
export function dumbbell(ctx, { parent = ctx.world, x = 0, y = 0, z = 0, w = 0.72, r = 0.22 } = {}) {
  const { THREE } = ctx, g = ctx.group(parent, x, y, z);
  const bar = ctx.add(new THREE.CylinderGeometry(0.032, 0.032, w, 16), 'metal', 0, r, 0, g);
  bar.rotation.z = Math.PI / 2;
  for (const s of [-1, 1]) {
    for (const [dx, pr, col] of [[0.22, r, 'iron'], [0.3, r * 0.84, 'accent']]) {
      const p = ctx.add(new THREE.CylinderGeometry(pr, pr, 0.065, 8), col, s * dx, r, 0, g);
      p.rotation.z = Math.PI / 2;
    }
  }
  return { g };
}

export function barbell(ctx, { parent = ctx.world, x = 0, y = 0, z = 0, w = 1.9, r = 0.34 } = {}) {
  const { THREE } = ctx, g = ctx.group(parent, x, y, z);
  const bar = ctx.add(new THREE.CylinderGeometry(0.028, 0.028, w, 20), 'metal', 0, r, 0, g);
  bar.rotation.z = Math.PI / 2;
  const ends = [];
  for (const s of [-1, 1]) {
    const eg = ctx.group(g, s * w * 0.38, r, 0);
    for (const [dx, pr, col] of [[0, r, 'iron'], [s * 0.075, r * 0.88, 'accent'], [s * 0.14, r * 0.74, 'danger']]) {
      const p = ctx.add(new THREE.CylinderGeometry(pr, pr, 0.06, 32), col, dx, 0, 0, eg);
      p.rotation.z = Math.PI / 2;
    }
    ends.push({ eg, s });
  }
  const setValue = (v = 0) => { ends.forEach(({ eg, s }) => { eg.position.y = r - v * 0.12; eg.rotation.z = -s * v * 0.18; }); };
  return { g, setValue };
}

export function kettlebell(ctx, { parent = ctx.world, x = 0, y = 0, z = 0, r = 0.28 } = {}) {
  const { THREE } = ctx, g = ctx.group(parent, x, y, z);
  ctx.add(new THREE.SphereGeometry(r, 28, 20), 'iron', 0, r * 0.92, 0, g);
  ctx.add(new THREE.CylinderGeometry(r * 0.72, r * 0.72, 0.05, 24), 'accent', 0, r * 1.45, 0, g);
  ctx.add(new THREE.TorusGeometry(r * 0.58, r * 0.13, 14, 32, Math.PI), 'metal', 0, r * 1.72, 0, g);
  return { g };
}

export function weightplate(ctx, { parent = ctx.world, x = 0, y = 0, z = 0, r = 0.36 } = {}) {
  const { THREE } = ctx, g = ctx.group(parent, x, y, z);
  ctx.add(new THREE.CylinderGeometry(r, r, 0.08, 36), 'iron', 0, r, 0, g).rotation.x = Math.PI / 2;
  ctx.add(new THREE.TorusGeometry(r * 0.72, 0.022, 12, 36), 'accent', 0, r, 0.04, g);
  ctx.add(new THREE.CylinderGeometry(r * 0.24, r * 0.24, 0.09, 24), 'metal', 0, r, 0, g).rotation.x = Math.PI / 2;
  return { g };
}

export function shaker(ctx, { parent = ctx.world, x = 0, y = 0, z = 0, r = 0.2, h = 0.66, water = 0.65 } = {}) {
  return bottle(ctx, { parent, x, y, z, r, h, water, color: 'accent' });
}

/** C1–C4. Đạo cụ AI Visual & Motion: camera, clapper, screen, waveform. */
export function camera(ctx, { parent = ctx.world, x = 0, y = 0, z = 0, s = 1 } = {}) {
  const { THREE } = ctx, g = ctx.group(parent, x, y, z);
  ctx.add(new THREE.BoxGeometry(0.54 * s, 0.38 * s, 0.42 * s), 'iron', 0, 0.24 * s, 0, g);
  const lens = ctx.add(new THREE.CylinderGeometry(0.16 * s, 0.14 * s, 0.26 * s, 32), 'metal', 0, 0.24 * s, 0.28 * s, g);
  lens.rotation.x = Math.PI / 2;
  ctx.add(new THREE.TorusGeometry(0.15 * s, 0.02 * s, 12, 32), 'accent', 0, 0.24 * s, 0.4 * s, g);
  for (const dx of [-0.14, 0.14]) {
    ctx.add(new THREE.CylinderGeometry(0.13 * s, 0.13 * s, 0.08 * s, 28), 'white', dx * s, 0.54 * s, 0, g).rotation.z = Math.PI / 2;
  }
  ctx.add(new THREE.SphereGeometry(0.035 * s, 12, 10), 'danger', 0.2 * s, 0.38 * s, 0.22 * s, g);
  return { g };
}

export function clapper(ctx, { parent = ctx.world, x = 0, y = 0, z = 0, w = 0.72, h = 0.54 } = {}) {
  const { THREE } = ctx, g = ctx.group(parent, x, y, z);
  ctx.add(new THREE.BoxGeometry(w, h, 0.05), 'board', 0, h / 2, 0, g);
  ctx.add(new THREE.BoxGeometry(w, 0.09, 0.06), 'white', 0, h + 0.045, 0, g);
  const top = ctx.group(g, -w / 2, h + 0.09, 0);
  ctx.add(new THREE.BoxGeometry(w, 0.09, 0.06), 'accent', w / 2, 0.045, 0, top);
  const setValue = (v = 0) => { top.rotation.z = Math.max(0, (1 - v) * 0.52); };
  setValue(0.3);
  return { g, setValue };
}

export function screen(ctx, { parent = ctx.world, x = 0, y = 0, z = 0, w = 1.15, h = 0.76, text = '' } = {}) {
  const { THREE } = ctx, g = ctx.group(parent, x, y, z);
  ctx.add(new THREE.BoxGeometry(0.36, 0.05, 0.26), 'metal', 0, 0.025, 0, g);
  ctx.add(new THREE.BoxGeometry(0.08, 0.2, 0.06), 'metal', 0, 0.12, -0.02, g);
  ctx.add(new THREE.BoxGeometry(w + 0.08, h + 0.08, 0.06), 'iron', 0, 0.22 + h / 2, 0, g);
  ctx.add(new THREE.BoxGeometry(w, h, 0.02), 'board', 0, 0.22 + h / 2, 0.025, g);
  for (let i = 0; i < 3; i++) {
    ctx.add(new THREE.BoxGeometry(w * (0.7 - i * 0.15), 0.045, 0.02), i === 0 ? 'accent' : 'white', -w * 0.08, 0.22 + h * (0.72 - i * 0.2), 0.04, g);
  }
  const tp = text ? ctx.textPlane({ text, px: 140, color: 'chalk', font: ctx.job?.font_family || 'sans-serif', w: 1024, h: 512 }, w * 0.88, h * 0.45, g, 0, 0.22 + h * 0.35, 0.045) : null;
  return { g, set: tp ? { text: (v) => tp.userData.setText(v) } : {} };
}

export function waveform(ctx, { parent = ctx.world, x = 0, y = 0, z = 0, w = 1.2, h = 0.58, bars = 9 } = {}) {
  const { THREE } = ctx, g = ctx.group(parent, x, y, z);
  const list = [];
  for (let i = 0; i < bars; i++) {
    const bx = (i / (bars - 1) - 0.5) * w;
    const m = ctx.add(new THREE.CylinderGeometry(0.032, 0.032, h, 16), i % 2 ? 'white' : 'accent', bx, h / 2, 0, g);
    list.push(m);
  }
  const setValue = (v = 0) => {
    list.forEach((m, i) => {
      const k = 0.25 + 0.75 * Math.abs(Math.sin(v * Math.PI * 2 + i * 0.7));
      m.scale.y = k; m.position.y = (h * k) / 2;
    });
  };
  setValue(0.2);
  return { g, setValue };
}

/** D1–D9. Đạo cụ Developer Tech & AI Tools: laptop, server, bug, database, phone, battery, chip, lock, key. */
export function laptop(ctx, { parent = ctx.world, x = 0, y = 0, z = 0, w = 0.88, d = 0.58 } = {}) {
  const { THREE } = ctx, g = ctx.group(parent, x, y, z);
  ctx.add(new THREE.BoxGeometry(w, 0.04, d), 'metal', 0, 0.02, 0, g);
  ctx.add(new THREE.BoxGeometry(w * 0.88, 0.015, d * 0.58), 'iron', 0, 0.042, -0.04, g);
  const lid = ctx.group(g, 0, 0.04, -d / 2 + 0.02);
  ctx.add(new THREE.BoxGeometry(w, d * 0.92, 0.03), 'metal', 0, d * 0.46, 0, lid);
  ctx.add(new THREE.BoxGeometry(w * 0.92, d * 0.82, 0.02), 'board', 0, d * 0.46, 0.012, lid);
  for (let i = 0; i < 3; i++) ctx.add(new THREE.BoxGeometry(w * (0.6 - i * 0.12), 0.03, 0.015), i === 0 ? 'accent' : 'white', -w * 0.12, d * (0.66 - i * 0.16), 0.025, lid);
  const setValue = (v = 1) => { lid.rotation.x = -(1 - Math.max(0, Math.min(1, v))) * 1.45 - 0.18; };
  setValue(1);
  return { g, setValue };
}

export function server(ctx, { parent = ctx.world, x = 0, y = 0, z = 0, w = 0.62, h = 0.96, d = 0.52 } = {}) {
  const { THREE } = ctx, g = ctx.group(parent, x, y, z);
  ctx.add(new THREE.BoxGeometry(w, h, d), 'iron', 0, h / 2, 0, g);
  for (let i = 0; i < 4; i++) {
    const by = 0.14 + i * (h * 0.21);
    ctx.add(new THREE.BoxGeometry(w * 0.9, h * 0.16, 0.03), 'metal', 0, by, d / 2 + 0.005, g);
    ctx.add(new THREE.SphereGeometry(0.024, 12, 10), i === 0 ? 'danger' : 'accent', w * 0.34, by, d / 2 + 0.025, g);
  }
  return { g };
}

export function bug(ctx, { parent = ctx.world, x = 0, y = 0, z = 0, r = 0.28 } = {}) {
  const { THREE } = ctx, g = ctx.group(parent, x, y, z);
  const body = ctx.add(new THREE.SphereGeometry(r, 24, 18), 'danger', 0, r * 0.85, 0, g);
  body.scale.set(0.85, 0.7, 1.15);
  ctx.add(new THREE.BoxGeometry(0.025, r * 0.8, r * 2.1), 'iron', 0, r * 1.1, 0, g);
  ctx.add(new THREE.SphereGeometry(r * 0.45, 20, 16), 'iron', 0, r * 0.82, r * 0.95, g);
  for (const s of [-1, 1]) {
    for (const zOff of [-0.5, 0, 0.5]) {
      const lg = ctx.add(new THREE.CylinderGeometry(0.02, 0.016, r * 1.1, 10), 'white', s * r * 0.95, r * 0.45, zOff * r, g);
      lg.rotation.z = s * 0.85;
    }
  }
  return { g };
}

export function database(ctx, { parent = ctx.world, x = 0, y = 0, z = 0, r = 0.34, h = 0.78 } = {}) {
  const { THREE } = ctx, g = ctx.group(parent, x, y, z);
  for (let i = 0; i < 3; i++) {
    const cy = 0.14 + i * (h * 0.33);
    ctx.add(new THREE.CylinderGeometry(r, r, h * 0.26, 36), 'metal', 0, cy, 0, g);
    ring(ctx, r + 0.008, 0.016, g, cy, 'accent');
  }
  return { g };
}

export function phone(ctx, { parent = ctx.world, x = 0, y = 0, z = 0, w = 0.44, h = 0.88 } = {}) {
  const { THREE } = ctx, g = ctx.group(parent, x, y, z);
  ctx.add(new THREE.BoxGeometry(w, h, 0.06), 'metal', 0, h / 2, 0, g);
  ctx.add(new THREE.BoxGeometry(w * 0.9, h * 0.9, 0.02), 'board', 0, h / 2, 0.025, g);
  ctx.add(new THREE.BoxGeometry(w * 0.32, 0.025, 0.025), 'accent', 0, h * 0.88, 0.03, g);
  return { g };
}

export function battery(ctx, { parent = ctx.world, x = 0, y = 0, z = 0, r = 0.24, h = 0.72, value = 0.75 } = {}) {
  const { THREE } = ctx, g = ctx.group(parent, x, y, z);
  ctx.add(new THREE.CylinderGeometry(r, r, 0.06, 32), 'metal', 0, 0.03, 0, g);
  ctx.add(new THREE.CylinderGeometry(r, r, 0.06, 32), 'metal', 0, h - 0.03, 0, g);
  ctx.add(new THREE.CylinderGeometry(r * 0.38, r * 0.38, 0.06, 20), 'metal', 0, h + 0.03, 0, g);
  const sides = ctx.group(g); sides.userData.facing = true;
  for (const s of [-1, 1]) rod(ctx, [s * r, 0.05, 0], [s * r, h - 0.05, 0], 0.016, 'white', sides);
  const coreM = ctx.toon('accent');
  const core = ctx.add(new THREE.CylinderGeometry(r * 0.86, r * 0.86, 1, 32), coreM, 0, 0, 0, g);
  const lowC = new THREE.Color(ctx.C('danger')), hiC = new THREE.Color(ctx.C('accent'));
  const setValue = (v = 0.75) => {
    const k = Math.max(0.05, Math.min(1, v)), ch = (h - 0.14) * k;
    core.scale.y = ch; core.position.y = 0.07 + ch / 2;
    coreM.color.copy(lowC).lerp(hiC, k);
  };
  setValue(value);
  return { g, setValue };
}

export function chip(ctx, { parent = ctx.world, x = 0, y = 0, z = 0, w = 0.64 } = {}) {
  const { THREE } = ctx, g = ctx.group(parent, x, y, z);
  ctx.add(new THREE.BoxGeometry(w, 0.08, w), 'iron', 0, 0.06, 0, g);
  ctx.add(new THREE.BoxGeometry(w * 0.62, 0.04, w * 0.62), 'accent', 0, 0.11, 0, g);
  for (let i = -2; i <= 2; i++) {
    const o = i * w * 0.18;
    ctx.add(new THREE.BoxGeometry(w * 1.18, 0.025, 0.04), 'metal', 0, 0.04, o, g);
    ctx.add(new THREE.BoxGeometry(0.04, 0.025, w * 1.18), 'metal', o, 0.04, 0, g);
  }
  return { g };
}

export function lock(ctx, { parent = ctx.world, x = 0, y = 0, z = 0, r = 0.28 } = {}) {
  const { THREE } = ctx, g = ctx.group(parent, x, y, z);
  ctx.add(new THREE.BoxGeometry(r * 1.7, r * 1.4, r * 0.7), 'accent', 0, r * 0.7, 0, g);
  ctx.add(new THREE.CylinderGeometry(r * 0.16, r * 0.16, r * 0.75, 16), 'iron', 0, r * 0.75, 0, g).rotation.x = Math.PI / 2;
  const shackle = ctx.group(g, r * 0.45, r * 1.4, 0);
  ctx.add(new THREE.TorusGeometry(r * 0.45, r * 0.12, 14, 32, Math.PI), 'metal', -r * 0.45, 0, 0, shackle);
  const setValue = (v = 0) => { shackle.position.y = r * (1.4 + v * 0.25); shackle.rotation.y = v * 0.6; };
  return { g, setValue };
}

export function key(ctx, { parent = ctx.world, x = 0, y = 0, z = 0, len = 0.68 } = {}) {
  const { THREE } = ctx, g = ctx.group(parent, x, y, z);
  ctx.add(new THREE.TorusGeometry(len * 0.22, 0.04, 14, 32), 'accent', -len * 0.3, len * 0.25, 0, g);
  ctx.add(new THREE.CylinderGeometry(0.032, 0.032, len * 0.65, 16), 'accent', len * 0.12, len * 0.25, 0, g).rotation.z = Math.PI / 2;
  ctx.add(new THREE.BoxGeometry(0.06, 0.12, 0.04), 'accent', len * 0.28, len * 0.17, 0, g);
  ctx.add(new THREE.BoxGeometry(0.06, 0.09, 0.04), 'accent', len * 0.39, len * 0.19, 0, g);
  return { g };
}

// ===========================================================================
// ĐẠO CỤ TỔ HỢP 3D (`parts`) & CHUYỂN ĐỔI 189 ICON KÊNH SANG KHỐI 3D (`icon3d`)
// ===========================================================================

const ROLE_COLOR = { ink: 'white', dim: 'metal', hot: 'danger', cold: 'water', accent: 'accent', bg: 'iron' };

/** Dựng prop 3D từ mảng `parts: [{k: 'box'|'sphere'|'cylinder'|'cone'|'torus'|'rod', at, rot, size, r, h, color}]`. */
export function partsProp(ctx, { parent = ctx.world, x = 0, y = 0, z = 0, parts = [], color = 'white' } = {}) {
  const { THREE } = ctx, g = ctx.group(parent, x, y, z), deg = (v) => (v || 0) * Math.PI / 180;
  for (const q of parts) {
    const col = ROLE_COLOR[q.role] || q.color || color || 'white';
    const [px, py, pz] = q.at || [q.x || 0, q.y || 0, q.z || 0];
    let m = null;
    if (q.k === 'box' || q.k === 'rect') {
      const [w, h, d] = q.size || [q.w ?? 0.3, q.h ?? 0.3, q.d ?? 0.14];
      m = ctx.add(new THREE.BoxGeometry(w, h, d), col, px, py, pz, g);
    } else if (q.k === 'sphere' || q.k === 'circle') {
      m = ctx.add(new THREE.SphereGeometry(q.r ?? 0.16, 24, 18), col, px, py, pz, g);
    } else if (q.k === 'cylinder') {
      m = ctx.add(new THREE.CylinderGeometry(q.r ?? 0.12, q.r2 ?? q.r ?? 0.12, q.h ?? 0.36, 24), col, px, py, pz, g);
    } else if (q.k === 'cone') {
      m = ctx.add(new THREE.ConeGeometry(q.r ?? 0.15, q.h ?? 0.38, 24), col, px, py, pz, g);
    } else if (q.k === 'torus' || q.k === 'arc') {
      m = ctx.add(new THREE.TorusGeometry(q.r ?? 0.2, q.tube ?? 0.035, 12, 36), col, px, py, pz, g);
    } else if (q.k === 'rod' && q.a && q.b) {
      m = rod(ctx, q.a, q.b, q.r ?? 0.02, col, g);
    }
    if (m && q.rot) m.rotation.set(deg(q.rot[0]), deg(q.rot[1]), deg(q.rot[2]));
  }
  return { g };
}

/** Chuyển bất kỳ icon nào trong 189 icon của `engines/html/icons.js` sang khối 3D nổi (Extrude/Cylinder/Box/Torus/Rod). */
export function icon3d(ctx, { parent = ctx.world, x = 0, y = 0, z = 0, icon = 'dot', s = 0.42, value = 0.5 } = {}) {
  const { THREE } = ctx, g = ctx.group(parent, x, y, z);
  // icon = tên trong thư viện html, hoặc {parts:[…]} (icon tự ghép / SVG nhập bằng `studio.py svg`, có thể có holes)
  const fn = icon && typeof icon === 'object' ? () => icon.parts || [] : ICONS[icon] || ICONS[iconFor(icon)] || ICONS.dot;
  const tube = (pts, closed, w, col, zOff) => {        // nét nhiều điểm (SVG) → MỘT ống liền thay vì hàng trăm thanh
    const v = pts.map(([px, py]) => new THREE.Vector3(px * s, -py * s, zOff));
    if (v.length < 2) return;
    const curve = new THREE.CatmullRomCurve3(v, closed, 'catmullrom', 0);
    ctx.add(new THREE.TubeGeometry(curve, Math.min(600, v.length * 3), 0.026 * s * (w || 1), 8, closed), col, 0, 0, 0, center);
  };
  const center = ctx.group(g, 0, s, 0);
  const buildAt = (pVal = 0.5, f = 0) => {
    while (center.children.length) center.remove(center.children[0]);
    const prims = fn({ f, p: pVal }) || [];
    prims.forEach((q, idx) => {
      const col = ROLE_COLOR[q.role] || 'white';
      const zOff = idx * 0.014, depth = 0.09;
      if (q.k === 'circle') {
        const r = Math.max(0.02, (q.r || 0.2) * s);
        if (q.fill === false) {
          ctx.add(new THREE.TorusGeometry(r, 0.022 * s, 10, 32), col, (q.x || 0) * s, -(q.y || 0) * s, zOff, center);
        } else {
          const m = ctx.add(new THREE.CylinderGeometry(r, r, depth, 28), col, (q.x || 0) * s, -(q.y || 0) * s, zOff, center);
          m.rotation.x = Math.PI / 2;
        }
      } else if (q.k === 'rect') {
        const w = Math.max(0.02, (q.w || 0.2) * s), h = Math.max(0.02, (q.h || 0.2) * s);
        const cx = ((q.x || 0) + (q.w || 0) / 2) * s, cy = -((q.y || 0) + (q.h || 0) / 2) * s;
        ctx.add(new THREE.BoxGeometry(w, h, depth), col, cx, cy, zOff, center);
      } else if (q.k === 'poly' && q.pts && q.pts.length >= 3 && q.fill === false) {
        tube(q.pts, true, q.w, col, zOff);
      } else if (q.k === 'poly' && q.pts && q.pts.length >= 3) {
        const sh = new THREE.Shape();
        q.pts.forEach(([px, py], i) => { if (i === 0) sh.moveTo(px * s, -py * s); else sh.lineTo(px * s, -py * s); });
        sh.closePath();
        for (const h of q.holes || []) {                // lỗ thật khi ép khối (chữ O, bánh răng…)
          const hp = new THREE.Path();
          h.forEach(([px, py], i) => { if (i === 0) hp.moveTo(px * s, -py * s); else hp.lineTo(px * s, -py * s); });
          hp.closePath(); sh.holes.push(hp);
        }
        const geo = new THREE.ExtrudeGeometry(sh, { depth, bevelEnabled: false });
        geo.translate(0, 0, -depth / 2);
        ctx.add(geo, col, 0, 0, zOff, center);
      } else if (q.k === 'line' && q.pts && q.pts.length > 6) {
        tube(q.pts, false, q.w, col, zOff);
      } else if (q.k === 'line' && q.pts && q.pts.length >= 2) {
        for (let i = 0; i < q.pts.length - 1; i++) {
          const [x0, y0] = q.pts[i], [x1, y1] = q.pts[i + 1];
          if (Math.hypot(x1 - x0, y1 - y0) > 1e-3) {
            rod(ctx, [x0 * s, -y0 * s, zOff], [x1 * s, -y1 * s, zOff], 0.028 * s, col, center);
          }
        }
      } else if (q.k === 'arc') {
        const r = Math.max(0.02, (q.r || 0.2) * s), arc = Math.abs((q.a1 ?? Math.PI) - (q.a0 ?? 0));
        const m = ctx.add(new THREE.TorusGeometry(r, 0.024 * s, 10, 28, arc), col, (q.x || 0) * s, -(q.y || 0) * s, zOff, center);
        m.rotation.z = -(q.a0 || 0);
      }
    });
  };
  buildAt(value, 0);
  return { g, setValue: (v) => buildAt(v, 0) };
}
