// Prop phòng thí nghiệm và vật lý — tách từ engines/three/props.js (PHẦN F2); props.js vẫn là cửa vào và re-export.
import { ring, rod } from './kit.js';
import { stopwatch } from './objects.js';

/** Cốc thuỷ tinh kiểu nét vẽ: vành + đáy là vòng, hai cạnh bên là ống quay theo camera, nước xám bên trong. */
export function glass(ctx, { r = 0.32, h = 0.9, water = 0.62, parent = ctx.world, x = 0, y = 0, z = 0, line = 0.022 } = {}) {
  const { THREE } = ctx, g = ctx.group(parent, x, y, z);
  ring(ctx, r, line, g, h); ring(ctx, r * 0.9, line, g, 0.02);
  const sides = ctx.group(g); sides.userData.facing = true;
  for (const s of [-1, 1]) rod(ctx, [s * r, h, 0], [s * r * 0.9, 0.02, 0], line, 'white', sides);
  const wall = ctx.add(new THREE.CylinderGeometry(r, r * 0.9, h, 48, 1, true), new THREE.MeshBasicMaterial({ color: ctx.C('white'), transparent: true, opacity: 0.07, side: THREE.DoubleSide, depthWrite: false }), 0, h / 2, 0, g, { cast: false });
  wall.userData.ndSkip = true;
  const wh = h * water;
  const waterM = ctx.add(new THREE.CylinderGeometry(r * (0.9 + 0.1 * water) - line, r * 0.9 - line, wh, 48), 'water', 0, wh / 2 + 0.02, 0, g, { cast: false });
  return { g, sides, water: waterM, waterTop: wh + 0.02, r, h };
}

export function iceCube(ctx, { s = 0.18, parent = ctx.world, x = 0, y = 0, z = 0, m = 'accent' } = {}) {
  const { THREE } = ctx, g = ctx.group(parent, x, y, z);
  const cube = ctx.add(new THREE.BoxGeometry(s, s, s, 1, 1, 1), m, 0, 0, 0, g);
  const hi = ctx.add(new THREE.BoxGeometry(s * 0.5, s * 0.08, s * 0.02), ctx.flat('accent_hi'), -s * 0.12, s * 0.28, s * 0.51, g, { cast: false });
  hi.userData.ndSkip = true;
  return { g, cube };
}

/** Bi sắt: lạnh = xám đậm; hot 0..1 → đỏ phát sáng + quầng glow (giống bi 1,000°C trong clip Flow). */
export function ball(ctx, { r = 0.11, parent = ctx.world, x = 0, y = 0, z = 0 } = {}) {
  const { THREE } = ctx, g = ctx.group(parent, x, y, z);
  const m = ctx.toon('iron'); const me = ctx.add(new THREE.SphereGeometry(r, 32, 20), m, 0, 0, 0, g);
  const hi = ctx.add(new THREE.SphereGeometry(r * 0.22, 12, 8), ctx.flat('#ffffff'), -r * 0.35, r * 0.4, r * 0.75, g, { cast: false }); hi.userData.ndSkip = true;
  const gl = ctx.glow('danger', r * 4.2, g, 0, 0, 0, 0);
  const cold = new THREE.Color(ctx.C('iron')), hotC = new THREE.Color(ctx.C('danger'));
  const setHot = (k) => { m.color.copy(cold).lerp(hotC, k); if (m.emissive) m.emissive.copy(hotC).multiplyScalar(k * 0.55); /* holo/wire: không có emissive → chỉ đổi màu */ gl.material.opacity = k * 0.85; };
  return { g, mesh: me, setHot };
}

/** Cân đĩa: đế, trụ, đòn cân quay quanh đỉnh, 2 đĩa treo bằng 3 dây; tilt(độ) dương = bên trái xuống. */
export function scale(ctx, { parent = ctx.world, x = 0, y = 0, z = 0, span = 0.4, post = 0.62, panR = 0.16, drop = 0.34 } = {}) {
  const { THREE } = ctx, g = ctx.group(parent, x, y, z);
  ctx.add(new THREE.CylinderGeometry(0.22, 0.26, 0.05, 48), 'white', 0, 0.025, 0, g);
  ctx.add(new THREE.CylinderGeometry(0.14, 0.17, 0.05, 48), 'white', 0, 0.075, 0, g);
  ctx.add(new THREE.CylinderGeometry(0.025, 0.035, post, 16), 'white', 0, 0.1 + post / 2, 0, g);
  const pivot = ctx.group(g, 0, 0.12 + post, 0);
  ctx.add(new THREE.SphereGeometry(0.045, 16, 12), 'white', 0, 0, 0, pivot);
  ctx.add(new THREE.BoxGeometry(span * 2 + 0.06, 0.036, 0.045), 'white', 0, 0, 0, pivot);
  ctx.add(new THREE.ConeGeometry(0.025, 0.12, 12), 'accent', 0, -0.085, 0.03, pivot).rotation.x = Math.PI;
  const pans = [];
  for (const s of [-1, 1]) {
    const hang = ctx.group(pivot, s * span, 0, 0);          // điểm treo trên đòn
    const pan = ctx.group(g);                                 // đĩa luôn thẳng đứng (treo)
    ctx.add(new THREE.CylinderGeometry(panR, panR * 0.72, 0.035, 40), 'white', 0, -drop + 0.0175, 0, pan);          // đĩa nông: vật đặt lên thấy rõ
    ring(ctx, panR, 0.008, pan, -drop + 0.036);
    const strings = [];
    for (let k = 0; k < 3; k++) { const a = k / 3 * Math.PI * 2 + 0.3; strings.push([Math.cos(a) * panR * 0.85, Math.sin(a) * panR * 0.85]); }
    const lines = strings.map(() => rod(ctx, [0, 0, 0], [0, -0.1, 0], 0.006, 'white', g));
    pans.push({ s, hang, pan, drop, strings, lines });
  }
  const setTilt = (deg) => {
    pivot.rotation.z = -deg * Math.PI / 180;
    pivot.updateMatrixWorld(true); g.updateMatrixWorld(true);
    for (const P of pans) {
      const wp = new THREE.Vector3(); P.hang.getWorldPosition(wp); const lp = g.worldToLocal(wp.clone());
      P.pan.position.set(lp.x, lp.y, lp.z);
      P.strings.forEach(([sx, sz], k) => {
        const a = new THREE.Vector3(lp.x, lp.y, lp.z), b = new THREE.Vector3(lp.x + sx, lp.y - P.drop + 0.03, lp.z + sz);
        const L = a.distanceTo(b), me = P.lines[k]; me.scale.set(1, L / 0.1, 1);
        me.position.copy(a).add(b).multiplyScalar(0.5); me.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), b.clone().sub(a).normalize());
      });
    }
  };
  setTilt(0);
  /** toạ độ (local của g) mặt đĩa trái/phải để đặt vật lên */
  const panTop = (i) => { const P = pans[i]; return [P.pan.position.x, P.pan.position.y - P.drop + 0.036, P.pan.position.z]; };
  return { g, pivot, pans, setTilt, panTop };
}

/** Nhiệt kế: thân trắng có vạch chia + số (texture, đọc đúng chiều), ống mao dẫn, bầu + cột chất lỏng theo value (°C). */
export function thermometer(ctx, { parent = ctx.world, x = 0, y = 0, z = 0, lo = -10, hi = 30, step = 10, highlight = 0,
  h = 1.6, w = 0.34, font, unit = '°C' } = {}) {
  const { THREE } = ctx, g = ctx.group(parent, x, y, z);
  const body = ctx.add(new THREE.BoxGeometry(w, h, 0.06), 'white', 0, h / 2 + 0.16, 0, g);
  ctx.add(new THREE.CylinderGeometry(w / 2, w / 2, 0.06, 32, 1, false, 0, Math.PI), 'white', 0, h + 0.16, 0, g).rotation.set(Math.PI / 2, 0, Math.PI / 2);
  const scaleCanvas = ctx.P.thermoScale({ lo, hi, step, minor: step / 5, unit, font: font || ctx.job.font_family, ink: ctx.C('ink_text'), highlight, hiColor: ctx.C('accent') });
  const t = new THREE.CanvasTexture(scaleCanvas); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  const plate = new THREE.Mesh(new THREE.PlaneGeometry(w * 0.62, h * 0.96), new THREE.MeshBasicMaterial({ map: t, transparent: true, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }));
  plate.position.set(w * 0.16, h / 2 + 0.16, 0.0305); plate.userData.text = `${highlight}${unit}`; plate.castShadow = false; g.add(plate);
  const tubeX = -w * 0.27, y0 = 0.16 + h * 0.06, yTop = 0.16 + h * 0.94;
  ctx.add(new THREE.CylinderGeometry(0.026, 0.026, yTop - y0, 16), 'white', tubeX, (y0 + yTop) / 2, 0.035, g);
  const bulb = ctx.add(new THREE.SphereGeometry(0.075, 24, 16), 'danger', tubeX, 0.12, 0.04, g);
  const col = ctx.add(new THREE.CylinderGeometry(0.017, 0.017, 1, 12), 'danger', tubeX, 0, 0.07, g, { cast: false });
  // vạch v trên texture (thermoScale: y_canvas = 0.94 − 0.88·r, mặt chữ cao 0.96h) → toạ độ y cục bộ của nhiệt kế
  const yOf = (v) => 0.16 + h * (0.0776 + 0.8448 * (v - lo) / (hi - lo));
  const setValue = (v) => { const top = yOf(v); const b = 0.12; col.scale.y = Math.max(0.01, top - b); col.position.y = (top + b) / 2; };
  setValue(highlight);
  return { g, body, bulb, setValue, yOf };
}

/** Biển/bảng có chữ (diegetic): khung trắng, mặt tối, chữ texture. */
export function sign(ctx, { text, parent = ctx.world, x = 0, y = 0, z = 0, w = 1.2, h = 0.5, face = 'board', color = 'chalk', px = 150, font } = {}) {
  const { THREE } = ctx, g = ctx.group(parent, x, y, z);
  ctx.add(new THREE.BoxGeometry(w + 0.08, h + 0.08, 0.05), 'white', 0, 0, -0.03, g);
  ctx.add(new THREE.BoxGeometry(w, h, 0.02), face, 0, 0, 0.002, g);
  const tp = ctx.textPlane({ text, px, color, font: font || ctx.job.font_family, w: 1536, h: Math.round(1536 * h / w) }, w * 0.94, h * 0.9, g, 0, 0, 0.014);
  return { g, text: tp };
}

export function bench(ctx, { parent = ctx.world, x = 0, y = 0, z = 0, w = 3.2, d = 1.1, top = 0.92 } = {}) {
  const { THREE } = ctx, g = ctx.group(parent, x, y, z);
  const tt = ctx.P.tex(ctx.P.benchTop(1, ctx.C('bench'), ctx.C('bench_seam')), 2, 1);
  ctx.add(ctx.tbox(w, 0.08, d, 1), ctx.toon('#ffffff', { map: tt }), 0, top - 0.04, 0, g);
  for (const sx of [-1, 1]) ctx.add(ctx.tbox(0.08, top - 0.08, d * 0.9, 1), 'bench_leg', sx * (w / 2 - 0.12), (top - 0.08) / 2, 0, g);
  return { g, top };
}

/** Buồng chân không: ống kính trụ (viền vẽ bằng ống) + nắp & đế kim loại + ống hút. */
export function chamber(ctx, { parent = ctx.world, x = 0, y = 0, z = 0, r = 0.42, h = 1.5 } = {}) {
  const { THREE } = ctx, g = ctx.group(parent, x, y, z);
  ctx.add(new THREE.CylinderGeometry(r + 0.06, r + 0.08, 0.1, 48), 'metal', 0, 0.05, 0, g);
  ctx.add(new THREE.CylinderGeometry(r + 0.06, r + 0.06, 0.1, 48), 'metal', 0, h + 0.15, 0, g);
  ring(ctx, r, 0.018, g, 0.1, 'glass_line'); ring(ctx, r, 0.018, g, h + 0.1, 'glass_line');
  const sides = ctx.group(g); sides.userData.facing = true;
  for (const s of [-1, 1]) rod(ctx, [s * r, 0.1, 0], [s * r, h + 0.1, 0], 0.018, 'glass_line', sides);
  const wall = ctx.add(new THREE.CylinderGeometry(r, r, h, 48, 1, true), new THREE.MeshBasicMaterial({ color: ctx.C('glass_line'), transparent: true, opacity: 0.06, side: THREE.DoubleSide, depthWrite: false }), 0, h / 2 + 0.1, 0, g, { cast: false });
  wall.userData.ndSkip = true;
  rod(ctx, [r + 0.06, 0.05, 0], [r + 0.5, 0.05, 0], 0.03, 'metal', g);
  return { g, sides, inner: { bottom: 0.1, top: h + 0.1, r } };
}

/** Đồng hồ áp suất: mặt số (texture có số), kim quay theo value 0..1. */
export function gauge(ctx, { parent = ctx.world, x = 0, y = 0, z = 0, r = 0.22, labels = ['0', '50', '100'], unit = 'kPa', font } = {}) {
  const { THREE } = ctx, g = ctx.group(parent, x, y, z);
  ctx.add(new THREE.CylinderGeometry(r + 0.03, r + 0.03, 0.06, 48), 'metal', 0, 0, 0, g).rotation.x = Math.PI / 2;
  const c = document.createElement('canvas'); c.width = c.height = 512; const q = c.getContext('2d');
  q.fillStyle = ctx.C('dial'); q.beginPath(); q.arc(256, 256, 250, 0, 7); q.fill();
  q.strokeStyle = ctx.C('ink_text'); q.fillStyle = ctx.C('ink_text'); q.lineCap = 'round';
  for (let i = 0; i <= 10; i++) { const a = Math.PI * (0.75 + 1.5 * i / 10); q.lineWidth = i % 5 ? 6 : 12; q.beginPath(); q.moveTo(256 + Math.cos(a) * 200, 256 + Math.sin(a) * 200); q.lineTo(256 + Math.cos(a) * (i % 5 ? 175 : 160), 256 + Math.sin(a) * (i % 5 ? 175 : 160)); q.stroke(); }
  q.font = `64px "${font || ctx.job.font_family}"`; q.textAlign = 'center'; q.textBaseline = 'middle';
  labels.forEach((t, i) => { const a = Math.PI * (0.75 + 1.5 * i / (labels.length - 1)); q.fillText(t, 256 + Math.cos(a) * 112, 256 + Math.sin(a) * 112); });
  q.font = `56px "${font || ctx.job.font_family}"`; q.fillText(unit, 256, 380);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
  const face = new THREE.Mesh(new THREE.CircleGeometry(r, 48), new THREE.MeshBasicMaterial({ map: t })); face.position.z = 0.032; face.userData.text = unit; g.add(face);
  const needle = ctx.group(g, 0, 0, 0.04);
  ctx.add(new THREE.BoxGeometry(0.012, r * 0.8, 0.01), 'danger', 0, r * 0.38, 0, needle, { cast: false });
  ctx.add(new THREE.CylinderGeometry(0.025, 0.025, 0.02, 16), 'danger', 0, 0, 0, needle, { cast: false }).rotation.x = Math.PI / 2;
  const setValue = (k) => { needle.rotation.z = -(Math.PI * (0.75 + 1.5 * k) + Math.PI / 2); };
  setValue(0);
  return { g, setValue };
}

/** Mỗi frame: các nhóm "facing" xoay quanh trục Y về phía camera (cạnh bên của kính luôn là đường viền). */
export function faceCamera(ctx, root = ctx.world) {
  const cam = ctx.camera.position, v = new ctx.THREE.Vector3();
  root.traverse((o) => { if (o.userData.facing) { o.getWorldPosition(v); o.rotation.y = Math.atan2(cam.x - v.x, cam.z - v.z); } });
}

/** Phòng thí nghiệm & Khoa học / Tự nhiên / Vũ trụ: beaker, flask, burner, syringe, anvil, pendulum, flame, drop, magnet, rocket, planet, clock, hourglass. */
export function beaker(ctx, { parent = ctx.world, x = 0, y = 0, z = 0, r = 0.32, h = 0.72, water = 0.58 } = {}) {
  return glass(ctx, { parent, x, y, z, r, h, water });
}

export function flask(ctx, { parent = ctx.world, x = 0, y = 0, z = 0, r = 0.38, h = 0.78, water = 0.52, color = 'accent' } = {}) {
  const { THREE } = ctx, g = ctx.group(parent, x, y, z);
  const bodyH = h * 0.65, neckR = r * 0.34;
  ring(ctx, r, 0.018, g, 0.02); ring(ctx, neckR, 0.018, g, bodyH); ring(ctx, neckR * 1.15, 0.02, g, h);
  const sides = ctx.group(g); sides.userData.facing = true;
  for (const s of [-1, 1]) {
    rod(ctx, [s * r, 0.02, 0], [s * neckR, bodyH, 0], 0.018, 'white', sides);
    rod(ctx, [s * neckR, bodyH, 0], [s * neckR, h, 0], 0.018, 'white', sides);
  }
  const liqH = bodyH * Math.max(0.08, Math.min(0.95, water));
  const topR = r + (neckR - r) * (liqH / bodyH);
  ctx.add(new THREE.CylinderGeometry(topR * 0.92, r * 0.92, liqH, 36), color, 0, liqH / 2 + 0.02, 0, g, { cast: false });
  return { g, sides };
}

export function flame(ctx, { parent = ctx.world, x = 0, y = 0, z = 0, r = 0.28, h = 0.68 } = {}) {
  const { THREE } = ctx, g = ctx.group(parent, x, y, z);
  const outer = ctx.group(g, 0, 0, 0);
  // Ngọn lửa 3 lưỡi bốc lên: thân chính + 2 lưỡi phụ nghiêng + lõi sáng bên trong (không dùng cầu tròn ở đáy giống giọt nước)
  const base = ctx.add(new THREE.SphereGeometry(r * 0.78, 20, 14), 'danger', 0, r * 0.55, 0, outer);
  base.scale.set(1.0, 0.72, 0.85);
  const mainT = ctx.add(new THREE.ConeGeometry(r * 0.78, h, 20), 'danger', 0, r * 0.48 + h * 0.45, 0, outer);
  mainT.rotation.z = -0.06;
  const sideL = ctx.add(new THREE.ConeGeometry(r * 0.46, h * 0.72, 16), 'danger', -r * 0.44, r * 0.38 + h * 0.3, 0.02, outer);
  sideL.rotation.z = 0.32;
  const sideR = ctx.add(new THREE.ConeGeometry(r * 0.42, h * 0.64, 16), 'danger', r * 0.42, r * 0.35 + h * 0.26, -0.02, outer);
  sideR.rotation.z = -0.36;
  const core = ctx.add(new THREE.ConeGeometry(r * 0.44, h * 0.62, 16), 'accent', 0, r * 0.42 + h * 0.28, r * 0.14, outer);
  core.rotation.z = 0.04;
  ctx.glow('danger', r * 3.2, g, 0, r * 0.6 + h * 0.3, 0, 0.45);
  const setValue = (v = 1) => {
    const s = Math.max(0.1, v);
    outer.scale.set(s, s * (1 + 0.12 * Math.sin(v * 18)), s);
  };
  return { g, setValue };
}

export function burner(ctx, { parent = ctx.world, x = 0, y = 0, z = 0, r = 0.24, h = 0.52 } = {}) {
  const { THREE } = ctx, g = ctx.group(parent, x, y, z);
  ctx.add(new THREE.CylinderGeometry(r * 0.6, r, 0.08, 28), 'iron', 0, 0.04, 0, g);
  ctx.add(new THREE.CylinderGeometry(0.045, 0.055, h, 20), 'metal', 0, h / 2 + 0.04, 0, g);
  const fl = flame(ctx, { parent: g, x: 0, y: h + 0.04, z: 0, r: 0.14, h: 0.36 });
  return { g, setValue: fl.setValue };
}

export function syringe(ctx, { parent = ctx.world, x = 0, y = 0, z = 0, r = 0.12, h = 0.72, value = 0.65 } = {}) {
  const { THREE } = ctx, g = ctx.group(parent, x, y, z);
  ctx.add(new THREE.CylinderGeometry(0.01, 0.01, 0.22, 10), 'metal', 0, 0.11, 0, g);
  ctx.add(new THREE.CylinderGeometry(r, r, h, 24), 'white', 0, 0.22 + h / 2, 0, g);
  const liq = ctx.add(new THREE.CylinderGeometry(r * 0.82, r * 0.82, 1, 20), 'accent', 0, 0, 0, g);
  const pl = ctx.group(g, 0, 0.22 + h, 0);
  ctx.add(new THREE.CylinderGeometry(0.025, 0.025, h * 0.65, 12), 'metal', 0, h * 0.3, 0, pl);
  ctx.add(new THREE.CylinderGeometry(r * 1.15, r * 1.15, 0.04, 20), 'accent', 0, h * 0.62, 0, pl);
  const setValue = (v = 0.65) => {
    const k = Math.max(0.05, Math.min(1, v)), lh = h * 0.85 * k;
    liq.scale.y = lh; liq.position.y = 0.24 + lh / 2;
    pl.position.y = 0.24 + lh;
  };
  setValue(value);
  return { g, setValue };
}

export function anvil(ctx, { parent = ctx.world, x = 0, y = 0, z = 0, s = 1 } = {}) {
  const { THREE } = ctx, g = ctx.group(parent, x, y, z);
  ctx.add(new THREE.BoxGeometry(0.62 * s, 0.12 * s, 0.34 * s), 'iron', 0, 0.06 * s, 0, g);
  ctx.add(new THREE.BoxGeometry(0.38 * s, 0.2 * s, 0.26 * s), 'iron', 0, 0.2 * s, 0, g);
  ctx.add(new THREE.BoxGeometry(0.68 * s, 0.16 * s, 0.32 * s), 'iron', 0.06 * s, 0.36 * s, 0, g);
  const horn = ctx.add(new THREE.ConeGeometry(0.14 * s, 0.36 * s, 20), 'iron', -0.42 * s, 0.36 * s, 0, g);
  horn.rotation.z = Math.PI / 2;
  return { g };
}

export function pendulum(ctx, { parent = ctx.world, x = 0, y = 0, z = 0, h = 1.15, r = 0.18 } = {}) {
  const { THREE } = ctx, g = ctx.group(parent, x, y, z);
  ctx.add(new THREE.BoxGeometry(0.6, 0.06, 0.16), 'metal', 0, h, 0, g);
  const piv = ctx.group(g, 0, h, 0);
  rod(ctx, [0, 0, 0], [0, -h + r + 0.08, 0], 0.014, 'white', piv);
  ctx.add(new THREE.SphereGeometry(r, 28, 20), 'accent', 0, -h + r + 0.08, 0, piv);
  const setValue = (v = 0) => { piv.rotation.z = (Math.abs(v) <= 1.5 ? Math.sin(v * Math.PI * 2) * 35 : v) * Math.PI / 180; };
  return { g, setValue, setTilt: setValue };
}

export function drop(ctx, { parent = ctx.world, x = 0, y = 0, z = 0, r = 0.24, color = 'water' } = {}) {
  const { THREE } = ctx, g = ctx.group(parent, x, y, z);
  ctx.add(new THREE.SphereGeometry(r, 24, 18), color, 0, r, 0, g);
  ctx.add(new THREE.ConeGeometry(r * 0.92, r * 1.4, 24), color, 0, r * 1.85, 0, g);
  return { g };
}

export function magnet(ctx, { parent = ctx.world, x = 0, y = 0, z = 0, r = 0.32 } = {}) {
  const { THREE } = ctx, g = ctx.group(parent, x, y, z);
  const tr = ctx.add(new THREE.TorusGeometry(r, r * 0.28, 16, 32, Math.PI), 'danger', 0, r * 1.1, 0, g);
  tr.rotation.z = Math.PI;
  for (const s of [-1, 1]) {
    ctx.add(new THREE.CylinderGeometry(r * 0.28, r * 0.28, r * 0.55, 20), 'danger', s * r, r * 1.35, 0, g);
    ctx.add(new THREE.CylinderGeometry(r * 0.285, r * 0.285, r * 0.28, 20), 'white', s * r, r * 1.72, 0, g);
  }
  return { g };
}

export function rocket(ctx, { parent = ctx.world, x = 0, y = 0, z = 0, r = 0.24, h = 0.92 } = {}) {
  const { THREE } = ctx, g = ctx.group(parent, x, y, z);
  ctx.add(new THREE.CylinderGeometry(r * 0.85, r, h * 0.62, 28), 'white', 0, h * 0.42, 0, g);
  ctx.add(new THREE.ConeGeometry(r * 0.85, h * 0.32, 28), 'danger', 0, h * 0.89, 0, g);
  ctx.add(new THREE.CylinderGeometry(r * 0.38, r * 0.38, 0.06, 20), 'accent', 0, h * 0.52, r * 0.85, g).rotation.x = Math.PI / 2;
  for (let i = 0; i < 3; i++) {
    const a = i / 3 * Math.PI * 2;
    const fin = ctx.add(new THREE.BoxGeometry(0.04, h * 0.28, r * 0.85), 'danger', Math.sin(a) * r, h * 0.18, Math.cos(a) * r, g);
    fin.rotation.y = a;
  }
  return { g };
}

export function planet(ctx, { parent = ctx.world, x = 0, y = 0, z = 0, r = 0.42, color = 'accent' } = {}) {
  const { THREE } = ctx, g = ctx.group(parent, x, y, z);
  ctx.add(new THREE.SphereGeometry(r, 32, 24), color, 0, r * 1.15, 0, g);
  const rg = ctx.add(new THREE.TorusGeometry(r * 1.55, r * 0.12, 12, 48), 'white', 0, r * 1.15, 0, g);
  rg.rotation.set(1.25, 0.35, 0);
  return { g };
}

export function clock(ctx, { parent = ctx.world, x = 0, y = 0, z = 0, r = 0.4 } = {}) {
  return stopwatch(ctx, { parent, x, y, z, r });
}

export function hourglass(ctx, { parent = ctx.world, x = 0, y = 0, z = 0, r = 0.28, h = 0.78, value = 0.5 } = {}) {
  const { THREE } = ctx, g = ctx.group(parent, x, y, z);
  ctx.add(new THREE.CylinderGeometry(r * 1.1, r * 1.1, 0.06, 32), 'metal', 0, 0.03, 0, g);
  ctx.add(new THREE.CylinderGeometry(r * 1.1, r * 1.1, 0.06, 32), 'metal', 0, h - 0.03, 0, g);
  for (let i = 0; i < 3; i++) {
    const a = i / 3 * Math.PI * 2;
    rod(ctx, [Math.cos(a) * r, 0.04, Math.sin(a) * r], [Math.cos(a) * r, h - 0.04, Math.sin(a) * r], 0.016, 'metal', g);
  }
  const topC = ctx.add(new THREE.ConeGeometry(r * 0.78, h * 0.4, 28), 'orange', 0, h * 0.7, 0, g);
  topC.rotation.x = Math.PI;
  const botC = ctx.add(new THREE.ConeGeometry(r * 0.78, h * 0.4, 28), 'orange', 0, h * 0.24, 0, g);
  const setValue = (v = 0.5) => {
    const k = Math.max(0.05, Math.min(0.95, v));
    topC.scale.set(1 - k * 0.6, 1 - k * 0.75, 1 - k * 0.6);
    botC.scale.set(0.3 + k * 0.7, 0.25 + k * 0.75, 0.3 + k * 0.7);
  };
  setValue(value);
  return { g, setValue };
}
