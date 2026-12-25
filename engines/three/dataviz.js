// PHẦN M3/M4 — lớp số liệu trong không gian 3D cho look tối giản: quỹ đạo, vòng khẩu độ, thước đo, cung góc, mũi tên mảnh,
// nhãn viên, vòng chú ý, nhãn tên, vệt chạy. Mọi vị trí là hàm thuần theo frame; SỐ chỉ là chữ do storyboard đưa vào
// (đối chiếu sổ dữ kiện ở vidlib/plan/dataviz_facts.py) — file này không tự nghĩ ra con số nào để hiện.
//
// Kiểu prop (stage): trajectory{from,v0,angle,az,scale,g,reveal,markers[],head,ghost} | trajectory{of} (đường vật lý thật) ·
//   aperture_ring{at|of,r,axis} · dimension{from,to,text,off} · angle_arc{at,a0,a1,r,text} · arrow_thin{at|of,dir,len,text} ·
//   label_chip{at|of,text,side,offset} · name_chip{of,text} · focus_ring{of|at,r} · run_trail{of,sec}
// Khoá động chung: reveal 0..1, opacity 0..1, value (tuỳ loại).

import { track } from './props/motion_laws.js';

const DEG = Math.PI / 180;
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const DATAVIZ_TYPES = ['trajectory', 'aperture_ring', 'dimension', 'angle_arc', 'arrow_thin', 'label_chip', 'name_chip', 'focus_ring', 'run_trail'];

/** Màu trên màn hình ĐÚNG mã đã khai: đảo ngược đường cong ACES của bước hậu kỳ (nếu look có bật). */
export function screenColor(ctx, name) {
  const c = new ctx.THREE.Color(ctx.C(name || 'white')), lk = ctx.look3d || {};
  if (!lk.tm) return c;
  const inv = (y0) => {
    const y = Math.min(0.985, y0), a = 2.51 - 2.43 * y, b = 0.03 - 0.59 * y;
    return (-b + Math.sqrt(b * b + 4 * a * 0.14 * y)) / (2 * a) / (lk.exposure ?? 1);
  };
  return c.setRGB(inv(c.r), inv(c.g), inv(c.b), ctx.THREE.LinearSRGBColorSpace);
}

/** Điểm trên đường ném xiên không lực cản, mét, tại giây t (v0 m/s, góc độ, độ cao thả h0). */
export function projectileAt(v0, angle, h0, g, t) {
  const a = angle * DEG;
  return [v0 * Math.cos(a) * t, h0 + v0 * Math.sin(a) * t - 0.5 * g * t * t];
}
export function projectileInfo(v0, angle, h0 = 0, g = 9.81) {
  const vy = v0 * Math.sin(angle * DEG), T = (vy + Math.sqrt(vy * vy + 2 * g * h0)) / g;
  return { T, range: v0 * Math.cos(angle * DEG) * T, apexT: vy / g, apexH: h0 + (vy * vy) / (2 * g) };
}

// Nét mờ = màu ĐẶC đã trộn sẵn với nền (trộn trên màn hình), không dùng alpha: màu đảo ACES vượt 1, trộn alpha sẽ ngả gắt.
const faded = (ctx, color, k) => { const a = new ctx.THREE.Color(ctx.C(((ctx.job || {}).world || {}).bg || '#17191e')), b = new ctx.THREE.Color(ctx.C(color)); a.convertLinearToSRGB().lerp(b.convertLinearToSRGB(), k); return `#${a.convertSRGBToLinear().getHexString()}`; };
const basic = (ctx, color, o = {}) => new ctx.THREE.MeshBasicMaterial({ color: screenColor(ctx, color), transparent: true, depthWrite: false,
  fog: false, side: ctx.THREE.DoubleSide, ...o });
const mark = (me, order = 6) => { me.castShadow = me.receiveShadow = false; me.userData.ndSkip = true; me.userData.noFrame = true; me.renderOrder = order; me.frustumCulled = false; return me; };

/** Dải mảnh luôn quay mặt về máy, bề rộng tính theo tỉ lệ chiều cao khung (không dày lên khi máy lại gần). */
class Ribbon {
  constructor(ctx, parent, max, material) {
    const { THREE } = ctx;
    this.T = THREE; this.max = max;
    this.pos = new Float32Array(max * 6); this.col = new Float32Array(max * 8);
    const g = new THREE.BufferGeometry(), idx = [];
    for (let i = 0; i < max - 1; i++) { const a = i * 2; idx.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); }
    g.setAttribute('position', new THREE.BufferAttribute(this.pos, 3)); g.setAttribute('color', new THREE.BufferAttribute(this.col, 4)); g.setIndex(idx);
    material.vertexColors = true;
    this.g = g; this.me = mark(new THREE.Mesh(g, material)); parent.add(this.me);
  }

  /** pts: [[x,y,z]…]; w: bề rộng (phần chiều cao khung); alphaAt(i,n) → 0..1 */
  set(pts, cam, w, alphaAt = null, widthAt = null) {
    const n = Math.min(this.max, pts.length);
    this.me.visible = n > 1;
    if (n < 2) return;
    const V = this.T.Vector3, c = new V(...cam.pos), tan = Math.tan((cam.fov || 38) * DEG / 2), t = new V(), s = new V(), v = new V(), p = new V();
    for (let i = 0; i < n; i++) {
      const a = pts[Math.max(0, i - 1)], b = pts[Math.min(n - 1, i + 1)];
      t.set(b[0] - a[0], b[1] - a[1], b[2] - a[2]); p.set(...pts[i]); v.copy(c).sub(p);
      s.crossVectors(t, v); if (s.lengthSq() < 1e-12) s.set(0, 1, 0); s.normalize().multiplyScalar(w * v.length() * tan * (widthAt ? widthAt(i, n) : 1));
      this.pos.set([p.x - s.x, p.y - s.y, p.z - s.z, p.x + s.x, p.y + s.y, p.z + s.z], i * 6);
      const al = alphaAt ? alphaAt(i, n) : 1;
      this.col.set([1, 1, 1, al, 1, 1, 1, al], i * 8);
    }
    this.g.setDrawRange(0, (n - 1) * 6);
    this.g.attributes.position.needsUpdate = true; this.g.attributes.color.needsUpdate = true;
  }
}

/** Nhãn viên: nền than trong mờ, viền mảnh, chữ sáng; cỡ cố định trên màn hình, luôn nằm trong vùng an toàn. */
class Chip {
  constructor(ctx, parent, text, o = {}) {
    const { THREE } = ctx, H = 160, padX = 46;
    this.ctx = ctx; this.o = o; this.k = o.size ?? 0.034; text = o.roll ? o.roll.widest : text;
    const cv = document.createElement('canvas'); let g = cv.getContext('2d');
    const font = `${o.weight || 700} 92px "${(ctx.job && ctx.job.font_family) || 'sans-serif'}"`;
    g.font = font; const tw = Math.ceil(g.measureText(String(text)).width);
    cv.width = tw + padX * 2; cv.height = H; g = cv.getContext('2d');
    if (o.bare !== true) {
      g.beginPath(); g.roundRect(4, 4, cv.width - 8, H - 8, o.round ?? 40);
      g.fillStyle = o.fill || (ctx.job && ctx.job.environments ? 'rgba(18,20,24,0.96)' : 'rgba(18,20,24,0.82)'); g.fill();
      g.lineWidth = 5; g.strokeStyle = ctx.C(o.color || 'grey'); g.stroke();
    }
    g.font = font; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = ctx.C(o.text_color || 'white');
    if (o.roll) { this.pen = { g, w: cv.width, h: H, tw, back: g.getImageData(0, 0, cv.width, H), ink: ctx.C(o.text_color || 'white') }; } else g.fillText(String(text), cv.width / 2, H / 2 + 5);
    const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
    this.mat = new THREE.MeshBasicMaterial({ map: t, transparent: true, depthWrite: false, depthTest: false, fog: false });
    this.asp = cv.width / H;
    this.me = mark(new THREE.Mesh(new THREE.PlaneGeometry(1, 1), this.mat), 9);
    this.me.userData.billboard = true; this.me.userData.text = String(text); parent.add(this.me);
  }

  /** D-047: chữ có số chạy — chữ số nằm trong ô rộng bằng nhau nên không rung khi số đổi; `hot` 0..1 đổi màu chữ dần. */
  write(text, hot = 0) {
    const P = this.pen, key = `${text}|${hot.toFixed(2)}`; if (!P || P.key === key) return; P.key = key;
    const { g } = P, cell = Math.max(...'0123456789'.split('').map((d) => g.measureText(d).width)), wide = (c) => (/\d/.test(c) ? cell : g.measureText(c).width), chars = [...text];
    g.putImageData(P.back, 0, 0); let x = P.w / 2 - chars.reduce((s, c) => s + wide(c), 0) / 2;
    g.fillStyle = hot > 0 && this.o.hot_color ? `#${new this.ctx.THREE.Color(P.ink).lerp(new this.ctx.THREE.Color(this.ctx.C(this.o.hot_color)), hot).getHexString()}` : P.ink;
    for (const c of chars) { const w = wide(c); g.fillText(c, x + w / 2, P.h / 2 + 5); x += w; }
    this.mat.map.needsUpdate = true; this.me.userData.text = text;
  }

  /** đặt tại điểm thế giới + dời theo trục màn hình (đơn vị: chiều cao chip); kẹp trong khung, tránh dải phụ đề */
  place(at, cam, dx = 0, dy = 0, opacity = 1) {
    const V = this.ctx.THREE.Vector3, W = this.ctx.job.width || 1080, H = this.ctx.job.height || 1920;
    const c = new V(...cam.pos), f = new V(...cam.look).sub(c).normalize(), r = new V().crossVectors(f, new V(0, 1, 0));
    if (r.lengthSq() < 1e-6) r.set(1, 0, 0); r.normalize();
    const u = new V().crossVectors(r, f), p = new V(...at), rel = p.clone().sub(c), z = Math.max(0.05, rel.dot(f));
    const tV = Math.tan((cam.fov || 38) * DEG / 2), tH = tV * W / H, h = 2 * this.k * z * tV, w = h * this.asp;
    const hx = w / 2 / (z * tH), hy = h / 2 / (z * tV);
    const x0 = rel.dot(r) / (z * tH), y0 = rel.dot(u) / (z * tV), S = this.ctx.job.label_zone || { x: 0.88, top: 0.8, caption: [-0.56, -0.24] };
    const nx = clamp(x0 + dx * 2 * hy * H / W, -S.x + hx, S.x - hx);
    let ny = Math.min(y0 + dy * 2 * hy, S.top - hy);
    if (ny - hy < S.caption[1] && ny + hy > S.caption[0]) ny = S.caption[1] + hy;      // dải phụ đề: nhãn luôn đứng trên
    this.me.position.copy(p).addScaledVector(r, (nx - x0) * z * tH).addScaledVector(u, (ny - y0) * z * tV);
    this.me.scale.set(w, h, 1); this.mat.opacity = opacity;
    this.me.visible = opacity > 0.01 && Math.abs(x0) < 1.25 && Math.abs(y0) < 1.25 && rel.dot(f) > 0.05;
  }
}

/** Hộp màn hình (px khung) của mọi nhãn đang hiện — QA `label_over_subject` so với hộp vật chính. */
export function chipBoxes(ctx, scene, camera, W, H) {
  const out = [];
  scene.updateMatrixWorld(true); camera.updateMatrixWorld(true);        // nhãn vừa dời ở khung này: không đọc ma trận cũ
  scene.traverse((o) => {
    if (!o.userData.billboard || !o.userData.text || !o.visible || (o.material && o.material.opacity < 0.5)) return;
    for (let q = o.parent; q; q = q.parent) if (!q.visible) return;
    const v = new ctx.THREE.Vector3().setFromMatrixPosition(o.matrixWorld).applyMatrix4(camera.matrixWorldInverse);
    if (v.z > -0.05) return;
    const e = camera.projectionMatrix.elements, x = v.x * e[0] / -v.z, y = v.y * e[5] / -v.z;
    const hx = o.scale.x / 2 * e[0] / -v.z, hy = o.scale.y / 2 * e[5] / -v.z;
    out.push({ text: o.userData.text, box: [(x - hx + 1) / 2 * W, (1 - y - hy) / 2 * H, (x + hx + 1) / 2 * W, (1 - y + hy) / 2 * H].map(Math.round) });
  });
  return out;
}

const SIDES = { up: [0, 1.15], down: [0, -1.15], right: [1, 0.35], left: [-1, 0.35], center: [0, 0] };
const sideOf = (p, chip) => { const s = SIDES[p.side || 'up'] || SIDES.up; return [s[0] * (chip.asp / 2 + 0.55) + ((p.offset || [0, 0])[0]), s[1] + ((p.offset || [0, 0])[1])]; };
const base = (p) => ({ reveal: p.reveal ?? 1, opacity: p.opacity ?? 1, value: p.value ?? 1 });
const setters = (S) => ({ reveal: (v) => { S.reveal = v; }, opacity: (v) => { S.opacity = v; }, value: (v) => { S.value = v; } });
const wrap = (root, S, update, extra = {}) => ({ g: root, set: setters(S), worldSpace: true, dataviz: true, update, ...extra });
const newRoot = (ctx) => { const g = new ctx.THREE.Group(); g.userData.noFrame = true; ctx.world.add(g); return g; };
const lift = (q, env) => [q[0], q[1] + env.BASE, q[2]];
/** Điểm neo của lớp số liệu: `of` + `index` (một phần tử của nhóm, vd xe 0 hay 'jam') | `of` | `at`. */
const anchor = (p, env, f) => {
  const it = p.of && env.byId[p.of];
  if (it && p.index !== undefined && it.o.anchorAt) { const o = env.posOf(it, f), q = it.o.anchorAt(p.index, f, p.radial || 0); return { p: q.at.map((v, i) => v + o[i]), forward: q.forward }; }
  if (it && it.p.attach && it.o.g) return { p: it.o.g.getWorldPosition(it.o.g.position.clone()).toArray(), it };       // vật đang cầm tay
  return { p: it ? env.posOf(it, f) : lift(p.at || [0, 0, 0], env), it };
};
const LINE = 0.0021;                                                    // nửa bề rộng nét chuẩn (phần chiều cao khung)

function trajectory(ctx, p) {
  const root = newRoot(ctx), S = base(p), N = 180, col = p.color || 'accent';
  const lineMat = basic(ctx, col), ghostMat = basic(ctx, faded(ctx, col, 0.42));
  const line = new Ribbon(ctx, root, N, lineMat), ghost = p.ghost ? new Ribbon(ctx, root, N, ghostMat) : null;
  const { THREE } = ctx, from = [...(p.from || [0, 0, 0])], sc = p.scale ?? 1, g = p.g ?? 9.81, az = (p.az ?? 0) * DEG;
  const formula = !p.of;
  const info = formula ? projectileInfo(p.v0, p.angle, p.h0 ?? 0, g) : null;
  const at = (t) => { const [x, y] = projectileAt(p.v0, p.angle, p.h0 ?? 0, g, t); return [from[0] + x * sc * Math.cos(az), from[1] + y * sc, from[2] - x * sc * Math.sin(az)]; };
  let head = null;
  if (formula && p.head !== false) {
    const r = (p.head && p.head.r) ?? 0.06;
    head = new THREE.Mesh(new THREE.SphereGeometry(r, 32, 20), ctx.toon((p.head && p.head.color) || 'iron')); head.castShadow = true; root.add(head);
  }
  const dots = (p.markers || []).map((m) => {
    const me = mark(new THREE.Mesh(new THREE.RingGeometry(0.62, 1, 40), basic(ctx, m.color || col)), 7); me.userData.billboard = true; root.add(me);
    return { m, me, chip: m.text ? new Chip(ctx, root, m.text, { size: p.label_size, color: m.color || col }) : null };
  });
  const update = (f, env) => {
    const rv = clamp(S.reveal), src = p.from_of && env.byId[p.from_of] && anchor({ of: p.from_of }, env, f);
    if (src) { const q = src.p; from[0] = q[0]; from[1] = q[1] - env.BASE - (p.h0 ?? 0) * sc; from[2] = q[2]; }      // xuất phát đúng từ vật (quả tạ trong tay)
    let pts;
    if (formula) {
      const T = info.T * rv, n = Math.max(2, Math.round((N - 1) * rv) + 1);
      pts = Array.from({ length: n }, (_, i) => lift(at(T * i / (n - 1)), env));
      if (ghost) ghost.set(Array.from({ length: N }, (_, i) => lift(at(info.T * i / (N - 1)), env)), env.cam, LINE * 0.8);
      if (head) { head.position.set(...pts[pts.length - 1]); head.visible = S.opacity > 0.5; }
    } else {
      const it = env.byId[p.of], f0 = Math.max(0, env.fOf({ u: p.from_u ?? 0 })), f1 = Math.max(f0, Math.min(f, env.fOf({ u: p.to_u ?? 1 })));
      const n = Math.max(2, Math.min(N, Math.ceil(f1 - f0) + 1));
      pts = Array.from({ length: n }, (_, i) => env.posOf(it, f0 + (f1 - f0) * i / (n - 1)));
    }
    lineMat.opacity = S.opacity; ghostMat.opacity = S.opacity;
    line.set(rv > 0.002 ? pts : [], env.cam, (p.width ?? 1.5) * LINE, null, p.fade ? (i, n) => (i / (n - 1)) ** 0.8 : null);
    for (const d of dots) {
      const t = d.m.at === 'apex' ? info.apexT : d.m.at === 'land' ? info.T : Number(d.m.at) * info.T, on = clamp((rv * info.T - t) / (0.06 * info.T) + (t >= info.T ? 1 : 0));
      const q = lift(at(t), env), dist = Math.hypot(...q.map((v, i) => v - env.cam.pos[i])), show = rv * info.T >= t - 1e-6 ? on * S.opacity : 0;
      d.me.position.set(...q); d.me.scale.setScalar(0.011 * dist * Math.tan((env.cam.fov || 38) * DEG / 2) * 1.6); d.me.visible = show > 0.01; d.me.material.opacity = show;
      if (d.chip) d.chip.place(q, env.cam, ...sideOf(d.m, d.chip), show);
    }
  };
  return wrap(root, S, update, { info, headAt: (rv) => at(info.T * rv) });
}

const segment = (a, b, n = 2) => Array.from({ length: n }, (_, i) => a.map((v, q) => v + (b[q] - v) * i / (n - 1)));

function dimension(ctx, p) {
  const root = newRoot(ctx), S = base(p), m = basic(ctx, p.color || 'white');
  const bar = new Ribbon(ctx, root, 2, m), t0 = new Ribbon(ctx, root, 2, m), t1 = new Ribbon(ctx, root, 2, m);
  const chip = p.text ? new Chip(ctx, root, p.text, { size: p.label_size, color: p.color || 'grey' }) : null;
  const off = p.off || [0, 0, 0], tick = p.tick ?? 0.06, td = p.tick_dir || [0, 1, 0];
  return wrap(root, S, (f, env) => {
    const rv = clamp(S.reveal), a = lift((p.from || [0, 0, 0]).map((v, i) => v + off[i]), env), full = lift((p.to || [1, 0, 0]).map((v, i) => v + off[i]), env);
    const b = a.map((v, i) => v + (full[i] - v) * rv), on = rv > 0.004, T = (q) => segment(q.map((v, i) => v - td[i] * tick), q.map((v, i) => v + td[i] * tick));
    m.opacity = S.opacity;
    bar.set(on ? segment(a, b) : [], env.cam, LINE); t0.set(on ? T(a) : [], env.cam, LINE); t1.set(on ? T(b) : [], env.cam, LINE);
    if (chip) chip.place(a.map((v, i) => (v + full[i]) / 2), env.cam, ...sideOf(p, chip), S.opacity * clamp((rv - 0.6) / 0.3));
  });
}

function angle_arc(ctx, p) {
  const root = newRoot(ctx), S = base(p), m = basic(ctx, p.color || 'accent'), m0 = basic(ctx, 'grey');
  const arcR = new Ribbon(ctx, root, 64, m), ray = new Ribbon(ctx, root, 2, m), zero = new Ribbon(ctx, root, 2, m0);
  const chip = p.text ? new Chip(ctx, root, p.text, { size: p.label_size, color: p.color || 'accent' }) : null, r = p.r ?? 0.6, az = (p.az ?? 0) * DEG;
  return wrap(root, S, (f, env) => {
    const c = anchor(p, env, f).p.map((v, i) => v + ((p.anchor_offset || [0, 0, 0])[i]));
    const a0 = (p.a0 ?? 0) * DEG, a1 = a0 + ((p.a1 ?? 45) - (p.a0 ?? 0)) * DEG * clamp(S.reveal);
    const P = (a, k) => [c[0] + Math.cos(a) * r * k * Math.cos(az), c[1] + Math.sin(a) * r * k, c[2] - Math.cos(a) * r * k * Math.sin(az)];
    m.opacity = S.opacity; m0.opacity = 0.7 * S.opacity;
    const on = S.reveal > 0.004;
    zero.set(on ? segment(c, P(a0, 1.35)) : [], env.cam, LINE * 0.7); ray.set(on ? segment(c, P(a1, 1.35)) : [], env.cam, LINE);
    arcR.set(Math.abs(a1 - a0) > 0.01 ? Array.from({ length: 40 }, (_, i) => P(a0 + (a1 - a0) * i / 39, 1)) : [], env.cam, LINE * 1.2);
    if (chip) chip.place(P((a0 + a1) / 2, 1), env.cam, chip.asp / 2 + 0.7, 0.2, S.opacity * clamp((S.reveal - 0.55) / 0.3));
  });
}

function arrow_thin(ctx, p) {
  const { THREE } = ctx, root = newRoot(ctx), S = base(p), m = basic(ctx, p.color || 'accent');
  const shaft = new Ribbon(ctx, root, 2, m), tip = mark(new THREE.Mesh(new THREE.ConeGeometry(0.34, 1, 24), basic(ctx, p.color || 'accent'))); root.add(tip);
  const chip = p.text ? new Chip(ctx, root, p.text, { size: p.label_size, color: p.color || 'accent' }) : null, d = new THREE.Vector3(...(Array.isArray(p.dir) ? p.dir : [1, 0, 0])).normalize();
  tip.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), d);
  return wrap(root, S, (f, env) => {
    const o = p.anchor_offset || [0, 0, 0], an = anchor(p, env, f), a = an.p.map((v, i) => v + o[i]);
    if (an.forward && (p.dir === 'forward' || p.dir === 'back')) { d.set(...an.forward).multiplyScalar(p.dir === 'back' ? -1 : 1); tip.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), d); }
    const L = (p.len ?? 0.6) * clamp(S.reveal) * S.value, b = a.map((v, i) => v + d.getComponent(i) * L), dist = Math.hypot(...b.map((v, i) => v - env.cam.pos[i]));
    const wt = p.weight ?? 1, hs = 0.02 * dist * Math.tan((env.cam.fov || 38) * DEG / 2) * 1.6 * (0.5 + 0.5 * wt), on = L > hs * 0.8;
    m.opacity = tip.material.opacity = S.opacity; shaft.set(on ? segment(a, b.map((v, i) => v - d.getComponent(i) * hs * 0.6)) : [], env.cam, LINE * wt);
    tip.visible = on; tip.scale.setScalar(hs); tip.position.set(...b.map((v, i) => v - d.getComponent(i) * hs * 0.5));
    if (chip) chip.place(b, env.cam, ...sideOf(p, chip), S.opacity * clamp((S.reveal - 0.5) / 0.3));
  });
}

function aperture_ring(ctx, p) {
  const root = newRoot(ctx), S = base(p), m = basic(ctx, p.color || 'accent'), rb = new Ribbon(ctx, root, 97, m), r = p.r ?? 0.4;
  const n = new ctx.THREE.Vector3(...(p.axis || [1, 0, 0])).normalize(), q = new ctx.THREE.Quaternion().setFromUnitVectors(new ctx.THREE.Vector3(0, 0, 1), n), v = new ctx.THREE.Vector3();
  return wrap(root, S, (f, env) => {
    const c = anchor(p, env, f).p.map((q, i) => q + (p.anchor_offset || [0, 0, 0])[i]), k = 1 + 0.6 * (1 - clamp(S.reveal));
    m.opacity = S.opacity * clamp(S.reveal * 1.6);
    rb.set(Array.from({ length: 97 }, (_, i) => { const a = i / 96 * Math.PI * 2; v.set(Math.cos(a) * r * k, Math.sin(a) * r * k, 0).applyQuaternion(q); return [c[0] + v.x, c[1] + v.y, c[2] + v.z]; }), env.cam, LINE * 1.1);
  });
}

/** Số chạy trong nhãn: `text` là câu ở mốc cuối ("167 BPM"), `values: [{shot, u|word, v}]` là số ở từng mốc; kiểu số theo `text`. */
const rollText = (text, v) => { if (/\d:\d\d/.test(text)) { const s = Math.round(v); return String(text).replace(/\d+:\d\d/, `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}`); }      // đồng hồ phút:giây, `v` tính bằng giây
  const m = String(text).match(/\d[\d,]*(\.\d+)?/); if (!m) return String(text);
  const s = v.toFixed(m[1] ? m[1].length - 1 : 0); return String(text).replace(m[0], m[0].includes(',') ? s.replace(/\B(?=(\d{3})+(?!\d))/g, ',') : s); };

function label_chip(ctx, p) {
  const root = newRoot(ctx), S = base(p), small = p.type === 'name_chip', nums = (p.values || []).map((k) => k.v), v0 = nums[0], v1 = nums[nums.length - 1];
  const roll = nums.length ? { widest: [p.text || '', ...nums.map((v) => rollText(p.text, v))].sort((a, b) => b.length - a.length)[0] } : null; let value = null;
  const chip = new Chip(ctx, root, p.text || '', { size: p.size ?? (small ? 0.026 : 0.034), color: p.color || (small ? 'grey' : 'accent'), text_color: p.text_color, roll, hot_color: p.hot_color });
  return wrap(root, S, (f, env) => {
    if (roll) { value = value || track(p.values.map((k) => ({ ...k, f: env.fOf(k) })), nums[0]); const v = value(f); chip.write(rollText(p.text, v), v1 !== v0 ? clamp((v - v0) / (v1 - v0)) : 0); }
    const o = p.anchor_offset || [0, 0, 0], an = anchor(p, env, f), it = an.it;
    let a = an.p;
    if (it && !p.anchor_offset) { const b = env.boxOf(it); if (b) a = [a[0], (p.side === 'down' ? b.min.y : b.max.y), a[2]]; }
    chip.place(a.map((v, i) => v + o[i]), env.cam, ...sideOf(p, chip), S.opacity * clamp(S.reveal * 1.5));
  });
}

function focus_ring(ctx, p) {
  const root = newRoot(ctx), S = base(p), m = basic(ctx, p.color || 'accent'), rb = new Ribbon(ctx, root, 97, m), soft = basic(ctx, faded(ctx, p.color || 'accent', 0.24));
  const disc = mark(new ctx.THREE.Mesh(new ctx.THREE.CircleGeometry(1, 64), soft), 2); disc.rotation.x = -Math.PI / 2; root.add(disc);
  return wrap(root, S, (f, env) => {
    const c = anchor(p, env, f).p, y = env.BASE + (p.y ?? 0.012);
    const r = (p.r ?? 0.6) * (1 + 0.5 * (1 - clamp(S.reveal))) * (1 + 0.03 * Math.sin(f * 0.12));
    m.opacity = S.opacity * clamp(S.reveal * 1.6); soft.opacity = m.opacity;
    disc.position.set(c[0], y - 0.004, c[2]); disc.scale.setScalar(r);
    rb.set(Array.from({ length: 97 }, (_, i) => { const a = i / 96 * Math.PI * 2; return [c[0] + Math.cos(a) * r, y, c[2] + Math.sin(a) * r]; }), env.cam, LINE * 1.2);
  });
}

function run_trail(ctx, p) {
  const root = newRoot(ctx), S = base(p), m = basic(ctx, p.color || 'mean_a'), N = 90, rb = new Ribbon(ctx, root, N, m);
  return wrap(root, S, (f, env) => {
    const it = env.byId[p.of]; if (!it) return;
    const f0 = Math.max(p.from_u !== undefined ? env.fOf({ u: p.from_u }) : 0, f - (p.sec ?? 1.2) * env.fps), n = Math.max(2, Math.min(N, Math.ceil(f - f0) + 1)), y = env.BASE + (p.y ?? 0.014);
    const pts = Array.from({ length: n }, (_, i) => { const q = anchor(p, env, f0 + (f - f0) * i / (n - 1)).p; return [q[0], y, q[2]]; });
    m.opacity = S.opacity * clamp(S.reveal);
    rb.set(f - f0 > 0.5 ? pts : [], env.cam, (p.width ?? 2) * LINE, null, (i, k) => (i / (k - 1)) ** 0.8);              // đuôi vệt thuôn nhỏ dần
  });
}

const BUILD = { trajectory, dimension, angle_arc, arrow_thin, aperture_ring, label_chip, name_chip: label_chip, focus_ring, run_trail };
export const isDataviz = (t) => Object.prototype.hasOwnProperty.call(BUILD, t);
export function makeDataviz(ctx, p) {
  if (p.type === 'trajectory' && !p.of && !(Number(p.v0) > 0 && Number.isFinite(Number(p.angle)))) throw new Error('trajectory: cần `of` (vật có vật lý) hoặc v0 + angle thật');
  return BUILD[p.type](ctx, p);
}

/** M4 — làm mờ vật không được nhắc tới. `spotlight`: [{u, ids: [..], dim}]; ids rỗng = trả lại bình thường. */
export function makeSpotlight(ctx, P, items, fOf) {
  const keys = (P.spotlight || []).map((k) => ({ ...k, f: fOf(k), ids: new Set(k.ids || []) })).sort((a, b) => a.f - b.f);
  if (!keys.length) return null;
  const bg = new ctx.THREE.Color(ctx.C((ctx.job.world || {}).bg || '#15171b')), own = items.filter((it) => it.o.g && !it.o.dataviz && !it.o.place).map((it) => {
    const mats = [];
    it.o.g.traverse((o) => { if (o.isMesh && o.material && o.material.color) { o.material = o.material.clone(); mats.push({ m: o.material, c: o.material.color.clone(), e: o.material.emissive ? o.material.emissive.clone() : null }); } });
    return { it, mats };
  });
  const level = (k, id) => (!k || !k.ids.size || k.ids.has(id) ? 0 : k.dim ?? 0.62), ramp = 9;
  return (f) => {
    let i = keys.length - 1; while (i >= 0 && keys[i].f > f) i--;
    const cur = keys[i], prev = keys[i - 1], t = cur ? clamp((f - cur.f) / ramp) : 0, e = t * t * (3 - 2 * t);
    for (const { it, mats } of own) {
      const d = level(prev, it.id) + (level(cur, it.id) - level(prev, it.id)) * e;
      for (const q of mats) { q.m.color.copy(q.c).lerp(bg, d); if (q.e) q.m.emissive.copy(q.e).multiplyScalar(1 - d); }
    }
  };
}
