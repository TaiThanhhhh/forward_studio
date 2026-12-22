// Lớp thông tin trong không gian và vật lý rơi — tách từ engines/three/cinema.js (PHẦN F2); cinema.js vẫn là cửa vào và re-export.
import { HAS_DOM, clamp, cv, lerp, texOf } from './kit.js';

// ---------- dữ liệu viết bằng ánh sáng ----------
const ICE = '#e8eeff', AMBER = '#f2a33a';
const lightCol = (ctx, c) => new ctx.THREE.Color(ctx.C(c === 'amber' ? AMBER : c === 'ice' || !c ? ICE : c === 'red' ? '#ff6b5e' : c));
function stick(ctx, a, b, r, m) {                                            // thanh mảnh nối 2 điểm (đường dẫn / thước)
  const { THREE } = ctx;
  const A = new THREE.Vector3(...a), B = new THREE.Vector3(...b), L = A.distanceTo(B);
  const me = new THREE.Mesh(new THREE.CylinderGeometry(r, r, 1, 6), m);
  me.position.copy(A).add(B).multiplyScalar(0.5); me.scale.set(1, Math.max(1e-4, L), 1);
  me.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), B.clone().sub(A).normalize()); me.castShadow = false; me.userData.ndSkip = true;
  return me;
}
function glowText(ctx, parent, text, h, color, align = 'left', weight = '500') {
  const px = 140, w = Math.max(512, Math.ceil(String(text).length * px * 0.66 + 40));
  const plane = ctx.textPlane({ text, px, color: '#ffffff', w, h: 200, align, font: ctx.labelFont || ctx.job.font_family, weight }, h * w / 200, h, parent);
  plane.material.color.copy(color).multiplyScalar(1.9); plane.material.fog = false; plane.material.depthWrite = false; plane.renderOrder = 6;
  plane.userData.billboard = true; plane.castShadow = false; plane.userData.ndSkip = true;
  const off = (h * w / 200) / 2;
  if (align === 'left') plane.geometry.translate(off, 0, 0); else if (align === 'right') plane.geometry.translate(-off, 0, 0);
  return plane;
}
/**
 * lightlabel: chấm neo + đường dẫn + chữ sáng (billboard). anchor = toạ độ (đã cộng base) hoặc hàm trả toạ độ theo frame.
 * reveal 0..1: đường dẫn mọc ra rồi chữ viết dần. lines: ["dòng 1", ["dòng 2", "amber"]].
 */
export function lightlabel(ctx, p = {}) {
  const { THREE } = ctx;
  const root = new THREE.Group(); ctx.world.add(root);
  const h = p.size ?? 0.12, lines = (p.lines || [p.text || '']).map((l) => (Array.isArray(l) ? l : [l, p.color || 'ice']));
  // vòng 26: lớp thông tin luôn đọc được — chữ/đường dẫn không bị vật trong cảnh che (depthTest tắt, vẽ sau cùng)
  const lineMat = new THREE.MeshBasicMaterial({ color: lightCol(ctx, p.color).multiplyScalar(1.6), fog: false, transparent: true, depthWrite: false, depthTest: false });
  const dot = new THREE.Mesh(new THREE.SphereGeometry(h * 0.09, 12, 8), lineMat); dot.userData.ndSkip = true; root.add(dot);
  const lead = new THREE.Group(); root.add(lead);
  const textG = new THREE.Group(); root.add(textG);
  const planes = lines.map(([t, c], i) => {
    const pl = glowText(ctx, textG, t, h * (i ? 0.8 : 1), lightCol(ctx, c), p.align || 'left', i ? '400' : '600');
    pl.position.y = -i * h * 1.15; pl.userData.full = t; pl.material.depthTest = false; pl.renderOrder = 7; return pl;
  });
  const S = { reveal: p.reveal ?? 1, opacity: p.opacity ?? 1 };
  const width = Math.max(...lines.map(([t], i) => String(t).length * 0.56 * h * (i ? 0.8 : 1))) + 0.3 * h;   // vòng 26: ước bề rộng chữ thật (mono) — kẹp mép đủ, không cụt
  let leadKey = '';
  const place = (anchor, labelAt, sc = 1, shift = null) => {
    dot.position.set(...anchor); textG.position.set(...labelAt); textG.scale.setScalar(sc); dot.scale.setScalar(sc);
    if (shift) textG.position.set(labelAt[0] + shift[0] * width * sc, labelAt[1] + shift[1] * width * sc, labelAt[2] + shift[2] * width * sc);
    const rv = clamp(S.reveal / 0.35);
    const end = anchor.map((v, i) => lerp(v, labelAt[i], rv));
    const k = end.map((v) => v.toFixed(4)).join(',') + anchor.map((v) => v.toFixed(4)).join(',') + sc.toFixed(4);
    if (k !== leadKey) { leadKey = k; lead.clear(); if (rv > 0.01) lead.add(stick(ctx, anchor, end, h * 0.022 * sc, lineMat)); }
    const tv = clamp((S.reveal - 0.3) / 0.7);
    planes.forEach((pl) => { const full = pl.userData.full; const n = Math.ceil(full.length * tv); pl.userData.setText(full.slice(0, n) || ' '); pl.visible = n > 0; });
    lineMat.opacity = S.opacity; planes.forEach((pl) => { pl.material.opacity = S.opacity; pl.material.transparent = true; });
  };
  const set = { reveal: (v) => { S.reveal = v; }, opacity: (v) => { S.opacity = v; } };
  /** đổi chữ một dòng (số đo sống: vận tốc đọc từ mô hình rơi mỗi frame) */
  const setLine = (i, txt) => { const pl = planes[i]; if (pl && pl.userData.full !== txt) pl.userData.full = txt; };
  return { g: root, set, place, worldSpace: true, width, setLine };
}
/** vector: mũi tên lực sáng từ điểm neo theo hướng `dir`, dài = value × length (m). place(anchor) mỗi frame. */
export function vectorArrow(ctx, p = {}) {
  const { THREE } = ctx;
  const root = new THREE.Group(); ctx.world.add(root);
  const col = lightCol(ctx, p.color || 'amber');
  const m = new THREE.MeshBasicMaterial({ color: col.clone().multiplyScalar(1.6), transparent: true, depthWrite: false, fog: false });
  const dir = new THREE.Vector3(...(p.dir || [0, -1, 0])).normalize();
  const w = p.width ?? 0.012, L = p.length ?? 0.5;
  const shaft = new THREE.Mesh(new THREE.CylinderGeometry(w, w, 1, 10), m); shaft.userData.ndSkip = true; root.add(shaft);
  const head = new THREE.Mesh(new THREE.ConeGeometry(w * 3.2, w * 8, 16), m); head.userData.ndSkip = true; root.add(head);
  const S = { value: p.value ?? 1, opacity: p.opacity ?? 1 };
  const place = (anchor) => {
    const len = Math.max(1e-4, S.value * L), A = new THREE.Vector3(...anchor).add(dir.clone().multiplyScalar(p.gap ?? 0));
    const B = A.clone().add(dir.clone().multiplyScalar(len));
    const q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), dir);
    shaft.position.copy(A).lerp(B, 0.5); shaft.scale.set(1, Math.max(1e-4, len - w * 6), 1); shaft.quaternion.copy(q);
    head.position.copy(B).add(dir.clone().multiplyScalar(-w * 4 + w * 4)); head.quaternion.copy(q);
    shaft.visible = head.visible = S.value > 0.01;
    m.opacity = S.opacity;
  };
  return { g: root, set: { value: (v) => { S.value = v; }, opacity: (v) => { S.opacity = v; } }, place, worldSpace: true, kind: 'vector' };
}
/** ruler: thanh sáng từ `from` tới `to`, vạch `ticks` đều, nhãn `labels` (theo chỉ số vạch). reveal mọc từ from. */
export function ruler(ctx, p = {}) {
  const { THREE } = ctx;
  const root = new THREE.Group(); ctx.world.add(root);
  const a = p.from || [0, 0, 0], b = p.to || [0, 1, 0], n = p.ticks ?? 10, h = p.size ?? 0.12;
  const col = lightCol(ctx, p.color);
  const m = new THREE.MeshBasicMaterial({ color: col.clone().multiplyScalar(1.5), fog: false, transparent: true, depthWrite: false });
  const side = new THREE.Vector3(...(p.side || [1, 0, 0])).normalize();
  const A = new THREE.Vector3(...a), B = new THREE.Vector3(...b);
  const ticks = [];
  for (let i = 0; i <= n; i++) {
    const P0 = A.clone().lerp(B, i / n), major = p.labels && p.labels[i] !== undefined && p.labels[i] !== '';
    const tk = stick(ctx, P0.toArray(), P0.clone().add(side.clone().multiplyScalar(h * (major ? 0.9 : 0.45))).toArray(), h * 0.025, m);
    root.add(tk);
    let lbl = null;
    if (major) { lbl = glowText(ctx, root, String(p.labels[i]), h * 0.75, col, 'left'); lbl.position.copy(P0.clone().add(side.clone().multiplyScalar(h * 1.15))); }
    ticks.push({ tk, lbl, u: i / n });
  }
  const bar = new THREE.Group(); root.add(bar);
  const S = { reveal: p.reveal ?? 1, opacity: p.opacity ?? 1 };
  let last = -1;
  const tick = () => {
    const rv = clamp(S.reveal);
    if (Math.abs(rv - last) > 1e-4) { last = rv; bar.clear(); if (rv > 0.001) bar.add(stick(ctx, a, A.clone().lerp(B, rv).toArray(), h * 0.03, m)); }
    ticks.forEach((t) => { const v = t.u <= rv + 1e-6; t.tk.visible = v; if (t.lbl) t.lbl.visible = v; });
    m.opacity = S.opacity; ticks.forEach((t) => { if (t.lbl) { t.lbl.material.opacity = S.opacity; t.lbl.material.transparent = true; } });
  };
  tick();
  return { g: root, set: { reveal: (v) => { S.reveal = v; }, opacity: (v) => { S.opacity = v; } }, tick, worldSpace: true };
}
/** band: dải bất định giữa y0..y1 (mặt phẳng tại z, rộng x0..x1), hai mép nét đứt sáng, nhịp lung linh tất định. */
export function band(ctx, p = {}) {
  const { THREE } = ctx;
  const root = new THREE.Group(); ctx.world.add(root);
  const [x0, x1] = p.x || [-6, 6], [y0, y1] = p.y || [10, 16], z = p.z ?? 0.6, col = lightCol(ctx, p.color || 'amber');
  let tex = null;
  if (HAS_DOM) { const [c, g] = cv(256, 8); const gr = g.createLinearGradient(0, 0, 256, 0); gr.addColorStop(0, 'rgba(255,255,255,0)'); gr.addColorStop(0.5, 'rgba(255,255,255,1)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(0, 0, 256, 8); tex = texOf(ctx, c, 1, 1); }
  const fill = new THREE.MeshBasicMaterial({ color: col.clone().multiplyScalar(0.5), transparent: true, opacity: 0.12, depthWrite: false, fog: false,
    blending: THREE.AdditiveBlending, side: THREE.DoubleSide, ...(tex ? { map: tex } : {}) });
  const pl = new THREE.Mesh(new THREE.PlaneGeometry(x1 - x0, y1 - y0), fill); pl.position.set((x0 + x1) / 2, (y0 + y1) / 2, z); pl.userData.ndSkip = true; root.add(pl);
  const edge = new THREE.MeshBasicMaterial({ color: col.clone().multiplyScalar(1.4), transparent: true, opacity: 0.8, depthWrite: false, fog: false });
  for (const y of [y0, y1]) for (let x = x0; x < x1; x += 0.6) root.add(stick(ctx, [x, y, z], [Math.min(x1, x + 0.32), y, z], 0.018, edge));
  const S = { opacity: p.opacity ?? 1 };
  return { g: root, set: { opacity: (v) => { S.opacity = v; } }, tick: (f) => { const k = S.opacity * (0.85 + 0.15 * Math.sin(f * 0.21)); fill.opacity = 0.12 * k; edge.opacity = 0.8 * k; }, worldSpace: true };
}
/** arc: đường nét đứt sáng qua `points` (CatmullRom). reveal 0..1. */
export function arc(ctx, p = {}) {
  const { THREE } = ctx;
  const root = new THREE.Group(); ctx.world.add(root);
  const pts = (p.points || [[0, 0, 0], [1, 1, 0]]).map((q) => new THREE.Vector3(...q));
  const curve = new THREE.CatmullRomCurve3(pts), L = curve.getLength(), dash = p.dash ?? 0.12;
  const m = new THREE.MeshBasicMaterial({ color: lightCol(ctx, p.color).multiplyScalar(1.4), transparent: true, opacity: 0.85, depthWrite: false, fog: false });
  const segs = [];
  for (let s = 0; s < L; s += dash * 2) {
    const a = curve.getPointAt(s / L), b = curve.getPointAt(Math.min(1, (s + dash) / L));
    const me = stick(ctx, a.toArray(), b.toArray(), p.width ?? 0.012, m); root.add(me); segs.push({ me, u: s / L });
  }
  const S = { reveal: p.reveal ?? 1, opacity: p.opacity ?? 1 };
  return { g: root, set: { reveal: (v) => { S.reveal = v; }, opacity: (v) => { S.opacity = v; } },
    tick: () => { segs.forEach((s) => { s.me.visible = s.u <= S.reveal; }); m.opacity = 0.85 * S.opacity; }, worldSpace: true };
}

// ---------- chất liệu sự thật (A1) ----------
// myth / hypothesis: ma kính — fresnel phát sáng mép (cộng sáng), ruột gần như trong suốt.
// disputed: như trên + sọc nét đứt chạy dọc màn hình nhấp nháy tất định (uniform uF đặt mỗi frame).
const GHOST_U = { uF: { value: 0 } };
export function ghostTick(f) { GHOST_U.uF.value = f; }
export function ghostify(ctx, root, kind = 'myth', o = {}) {
  const { THREE } = ctx;
  const col = new THREE.Color(ctx.C(o.color || (kind === 'disputed' ? '#ffcf8a' : '#c9d3ff')));
  const mk = () => new THREE.ShaderMaterial({
    uniforms: { ...GHOST_U, color: { value: col }, op: { value: o.opacity ?? 1 }, dashed: { value: kind === 'disputed' ? 1 : 0 } },
    vertexShader: `varying vec3 vN; varying vec3 vV; void main(){ vec4 mv = modelViewMatrix * vec4(position, 1.);
      #ifdef USE_INSTANCING
        mv = modelViewMatrix * instanceMatrix * vec4(position, 1.);
      #endif
      vN = normalize(normalMatrix * normal); vV = normalize(-mv.xyz); gl_Position = projectionMatrix * mv; }`,
    fragmentShader: `uniform vec3 color; uniform float op, dashed, uF; varying vec3 vN; varying vec3 vV;
      void main(){ float fr = pow(1. - abs(dot(normalize(vN), normalize(vV))), 2.4);
        float a = (0.05 + 1.25 * fr) * op;
        if (dashed > .5) { float st = step(.5, fract((gl_FragCoord.y + gl_FragCoord.x * .35) / 14.)); a *= mix(.25, 1., st) * (.75 + .25 * sin(uF * .9)); }
        gl_FragColor = vec4(color * a * 1.6, a); }`,
    transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.FrontSide,
  });
  const m = mk();
  root.traverse((o2) => {
    if (o2.isMesh) { o2.material = m; o2.castShadow = false; o2.receiveShadow = false; o2.userData.ndSkip = true; }
    if (o2.isLine || o2.isLineSegments) o2.visible = false;
  });
  root.userData.ghost = kind;
  return { set: (v) => { m.uniforms.op.value = v; } };
}
/** Vệt Marey: bản sao mờ (vật liệu gốc, trong suốt dần). Gọi cho root của bản sao. */
export function mareyify(root, opacity) {
  root.traverse((o) => {
    if (!o.isMesh) return;
    const mats = Array.isArray(o.material) ? o.material : [o.material];
    const cl = mats.map((m) => { const c = m.clone(); c.transparent = true; c.opacity = opacity * (m.opacity ?? 1); c.depthWrite = false; if (c.uniforms && c.uniforms.op) c.uniforms.op.value *= opacity; return c; });
    o.material = Array.isArray(o.material) ? cl : cl[0]; o.castShadow = false; o.userData.ndSkip = true;
  });
}

// ---------- rơi có lực cản (giải tích) ----------
/** Quãng đã rơi sau t giây, rơi từ nghỉ với vận tốc cuối vt (m/s): (vt²/g)·ln(cosh(g·t/vt)). vt = Infinity → g·t²/2. */
export function fallDist(t, vt, g = 9.81) {
  if (t <= 0) return 0;
  if (!vt || !Number.isFinite(vt)) return 0.5 * g * t * t;
  const x = g * t / vt; return (vt * vt / g) * (x > 20 ? x - Math.LN2 : Math.log(Math.cosh(x)));
}
export function fallSpeed(t, vt, g = 9.81) { if (t <= 0) return 0; if (!vt || !Number.isFinite(vt)) return g * t; return vt * Math.tanh(g * t / vt); }
/** Thời điểm rơi hết quãng h (giải ngược bằng chia đôi). */
export function fallTime(h, vt, g = 9.81) { let a = 0, b = 60; for (let i = 0; i < 60; i++) { const m = (a + b) / 2; if (fallDist(m, vt, g) < h) a = m; else b = m; } return (a + b) / 2; }
