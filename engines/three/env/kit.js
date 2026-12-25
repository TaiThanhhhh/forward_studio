// Đồ nghề dựng PHÔNG CẢNH thật quanh sa bàn (D-041): trời, núi, phố, cây, vật tĩnh gộp lưới, bóng chạm đất, bụi nắng, đèn.
// Mọi vật tĩnh gộp thành ít lưới (Batch) để pass normal/depth và render đêm không chậm đi. Màu, đèn, mật độ ở config/environments.json.
import { cv, hsh, radialCanvas, speckle, texOf } from '../cinema/kit.js';
import { screenColor } from '../dataviz.js';

export const TAU = Math.PI * 2, mix = (a, b, t) => a + (b - a) * t, clamp01 = (x) => Math.max(0, Math.min(1, x)), soft = (x) => { const t = clamp01(x); return t * t * (3 - 2 * t); };
const noise2 = (x, y, s) => { const X = Math.floor(x), Y = Math.floor(y), u = soft(x - X), v = soft(y - Y), h = (i, j) => hsh(i * 57.3 + j * 131.9, s); return mix(mix(h(X, Y), h(X + 1, Y), u), mix(h(X, Y + 1), h(X + 1, Y + 1), u), v); };
export const fbm = (x, y, s = 1, n = 4) => { let a = 0, k = 0.5; for (let i = 0; i < n; i++) { a += k * noise2(x, y, s + i); x *= 2.03; y *= 2.03; k *= 0.5; } return a; };

/** Bộ dựng dùng chung của một phông: root đã đặt sẵn vị trí/tỉ lệ; mọi lưới noFrame (không kéo khung hình). */
export function envKit(ctx, root, cfg) {
  const FX = (ctx.soul && ctx.soul.place) || null, CAST = Boolean(FX && FX.shadows && cfg.sky && cfg.sun && cfg.sun.intensity >= 1);      // D-049: nắng của nơi quay đổ bóng thật
  const { THREE } = ctx, S = (c) => screenColor(ctx, c), C = (c) => new THREE.Color(ctx.C(c)), fogOf = (o = {}) => o;
  const std = (color, o = {}) => new THREE.MeshStandardMaterial({ color: C(color), roughness: 0.9, metalness: 0, envMapIntensity: 0.35, ...o });
  const mark = (me, { nd = true, shadow = false, order } = {}) => { me.userData.noFrame = true; if (!nd) me.userData.ndSkip = true; me.castShadow = CAST && nd; me.receiveShadow = shadow; if (order !== undefined) me.renderOrder = order; return me; };
  const put = (geo, mat, x = 0, y = 0, z = 0, par = root, o = {}) => { const me = mark(new THREE.Mesh(geo, mat), o); me.position.set(x, y, z); par.add(me); return me; };
  const group = (x = 0, y = 0, z = 0, par = root) => { const g = new THREE.Group(); g.position.set(x, y, z); par.add(g); return g; };

  // ── hình khối cơ bản ─────────────────────────────────────────────────────────────────────────────────────────────────
  const at = (geo, x = 0, y = 0, z = 0, rx = 0, ry = 0, rz = 0, s = 1) => { const m = new THREE.Matrix4().compose(new THREE.Vector3(x, y, z), new THREE.Quaternion().setFromEuler(new THREE.Euler(rx, ry, rz)), Array.isArray(s) ? new THREE.Vector3(...s) : new THREE.Vector3(s, s, s)); const g = geo.clone(); g.applyMatrix4(m); return g; };
  const box = (w, h, d) => new THREE.BoxGeometry(w, h, d), cyl = (r0, r1, h, n = 20) => new THREE.CylinderGeometry(r1, r0, h, n);
  const ball = (r, n = 20) => new THREE.SphereGeometry(r, n, Math.round(n * 0.7));
  const lathe = (prof, n = 24, sx = 1, sz = 1) => { const g = new THREE.LatheGeometry(new THREE.SplineCurve(prof.map((q) => new THREE.Vector2(...q))).getPoints(prof.length * 4).map((q) => new THREE.Vector2(Math.max(0.0005, q.x), q.y)), n); g.scale(sx, 1, sz); return g; };
  const beam = (a, b, r, n = 10) => { const A = new THREE.Vector3(...a), B = new THREE.Vector3(...b), g = new THREE.CylinderGeometry(r, r, A.distanceTo(B), n), q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), B.clone().sub(A).normalize()); g.applyQuaternion(q); g.translate(...A.lerp(B, 0.5).toArray()); return g; };
  const tube = (pts, r, seg = 24, n = 8, closed = false) => new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts.map((q) => new THREE.Vector3(...q)), closed), seg, r, n, closed);
  /** Gộp [[geo, màu]…] thành một BufferGeometry có màu theo đỉnh. */
  const merge = (parts) => {
    const P = [], N = [], K = [], U = [], I = []; let o = 0;
    for (const [g, color] of parts) {
      const c = color && color.isColor ? color : C(color), p = g.attributes.position, n = g.attributes.normal, u = g.attributes.uv;
      for (let i = 0; i < p.count; i++) { P.push(p.getX(i), p.getY(i), p.getZ(i)); N.push(n.getX(i), n.getY(i), n.getZ(i)); U.push(u ? u.getX(i) : 0, u ? u.getY(i) : 0); if (g.attributes.color) K.push(g.attributes.color.getX(i), g.attributes.color.getY(i), g.attributes.color.getZ(i)); else K.push(c.r, c.g, c.b); }
      if (g.index) for (let i = 0; i < g.index.count; i++) I.push(g.index.getX(i) + o); else for (let i = 0; i < p.count; i++) I.push(i + o);
      o += p.count;
    }
    const q = new THREE.BufferGeometry(), F = (a, n) => new THREE.BufferAttribute(new Float32Array(a), n);
    q.setAttribute('position', F(P, 3)); q.setAttribute('normal', F(N, 3)); q.setAttribute('uv', F(U, 2)); q.setAttribute('color', F(K, 3)); q.setIndex(I); return q;
  };
  /** Giỏ vật tĩnh: add(chất liệu, hình, màu, vị trí, xoay, tỉ lệ) rồi flush() một lần → mỗi chất liệu một lưới. */
  const bins = {}, MATS = { matte: {}, satin: { roughness: 0.5, envMapIntensity: 0.6 }, metal: { roughness: 0.34, metalness: 0.75, envMapIntensity: 0.9 }, glass: { roughness: 0.08, metalness: 0.2, transparent: true, opacity: 0.16, depthWrite: false, envMapIntensity: 1.4 } };
  const add = (kind, geo, color, p = [0, 0, 0], r = [0, 0, 0], s = 1) => { (bins[kind] = bins[kind] || []).push([at(geo, ...p, ...r, s), color]); };
  const flush = (par = root) => { for (const [k, list] of Object.entries(bins)) {
    if (!list.length) continue; const lit = k === 'glow', m = lit ? new THREE.MeshBasicMaterial({ vertexColors: true, fog: false }) : new THREE.MeshStandardMaterial({ roughness: 0.9, metalness: 0, envMapIntensity: 0.35, ...MATS[k], vertexColors: true });
    put(merge(list.map(([g, c]) => [g, lit ? S(c) : C(c)])), m, 0, 0, 0, par, { nd: k !== 'glass', shadow: !lit && k !== 'glass' }); list.length = 0;
  } };

  /** Nhiều bản của một hình có màu theo đỉnh: list = [{at, rot, s, tint}]. Trả về {im, set, done} để cập nhật mỗi frame khi cần. */
  const many = (geo, list, { mat, tintOf = null, nd = true, shadow = true, par = root } = {}) => {
    const im = mark(new THREE.InstancedMesh(geo, mat || new THREE.MeshStandardMaterial({ roughness: 0.92, metalness: 0, envMapIntensity: 0.3, vertexColors: true }), list.length), { nd, shadow }), o = new THREE.Object3D();
    im.frustumCulled = false; par.add(im);
    const set = (i, p, r = [0, 0, 0], s = 1) => { o.position.set(...p); o.rotation.set(...r); if (Array.isArray(s)) o.scale.set(...s); else o.scale.setScalar(s); o.updateMatrix(); im.setMatrixAt(i, o.matrix); };
    list.forEach((q, i) => { set(i, q.at, q.rot || [0, 0, 0], q.s ?? 1); if (q.tint) im.setColorAt(i, q.tint.isColor ? q.tint : C(q.tint)); else if (tintOf) im.setColorAt(i, tintOf(i)); });
    im.instanceMatrix.needsUpdate = true; if (im.instanceColor) im.instanceColor.needsUpdate = true;
    return { im, set, done: () => { im.instanceMatrix.needsUpdate = true; } };
  };

  const dome = {};
  // ── trời ─────────────────────────────────────────────────────────────────────────────────────────────────────────────
  const sky = (q) => {
    const a = (q.sun_az ?? 0) * Math.PI / 180, e = (q.sun_el ?? 8) * Math.PI / 180, dir = new THREE.Vector3(Math.sin(a) * Math.cos(e), Math.sin(e), Math.cos(a) * Math.cos(e));
    const U = { uTop: { value: S(q.top) }, uMid: { value: S(q.mid) }, uHor: { value: S(q.horizon) }, uLow: { value: S(q.low || q.horizon) }, uSunC: { value: S(q.sun || '#ffd9a0') }, uSun: { value: dir }, uK: { value: new THREE.Vector4(q.sun_glow ?? 1, q.clouds ?? 0.5, q.stars ?? 0, q.sun_disc ?? 1) }, uT: { value: 0 }, uTilt: { value: 0 } };
    const me = put(new THREE.SphereGeometry(100, 48, 32), new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, depthTest: false, fog: false, uniforms: U,
      vertexShader: 'varying vec3 vP; void main(){ vP = (modelMatrix*vec4(position,0.)).xyz; vec4 p = projectionMatrix*mat4(mat3(viewMatrix))*vec4(vP,1.); gl_Position = p; }',
      fragmentShader: `uniform vec3 uTop,uMid,uHor,uLow,uSunC,uSun; uniform vec4 uK; uniform float uT,uTilt; varying vec3 vP;
        float h1(vec2 p){ return fract(sin(dot(p, vec2(127.1,311.7)))*43758.5453); }
        float ns(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.-2.*f); return mix(mix(h1(i), h1(i+vec2(1,0)), f.x), mix(h1(i+vec2(0,1)), h1(i+vec2(1,1)), f.x), f.y); }
        float fb(vec2 p){ float a = 0., k = .5; for (int i=0;i<5;i++){ a += k*ns(p); p = mat2(1.6,1.2,-1.2,1.6)*p; k *= .5; } return a; }
        void main(){ vec3 d = normalize(vP); float h = d.y + uTilt, s = max(dot(d, uSun), 0.);
          vec3 c = h > 0. ? mix(mix(uHor, uMid, smoothstep(0., .26, h)), uTop, smoothstep(.16, .85, h)) : mix(uHor, uLow, smoothstep(0., -.3, h));
          float g = pow(s, 5.)*.32 + pow(s, 26.)*.4; c = mix(c, uSunC, clamp(g*uK.x, 0., .92));
          if (h > .004) { vec2 q = d.xz/(h+.16); float n = fb(q*vec2(.9,1.5) + uT*vec2(.006,.002)), m = smoothstep(.46, .74, n)*smoothstep(.01, .16, h)*(1.-smoothstep(.55,1.,h)*.6)*uK.y; vec3 lit = mix(uHor*1.12, uSunC*1.05, pow(s, 3.)*.8); c = mix(c, mix(uMid*.86, lit, smoothstep(.4,.8,fb(q*2.1+3.))), m*.85); }
          if (uK.z > 0. && h > .05) { vec2 q = d.xz/(h+.35)*90.; vec2 i = floor(q); float r = h1(i); c += vec3(.9,.95,1.)*step(.988, r)*smoothstep(.45,.0,length(fract(q)-.5))*uK.z*smoothstep(.05,.4,h); }
          c += uSunC*smoothstep(.99955, .9998, s)*1.6*uK.w; c *= 1.+(h1(gl_FragCoord.xy)-.5)*.03; gl_FragColor = vec4(c, 1.); }` }), 0, 0, 0, root, { nd: false, order: -30 });
    me.frustumCulled = false; dome.me = me; return { me, U, dir };
  };
  // ── mặt đất ──────────────────────────────────────────────────────────────────────────────────────────────────────────
  /** Đĩa đất: paint(g2d, cỡ) vẽ một viên lặp `tile` mét; hoặc paint cả đĩa khi tile = 0. */
  const ground = ({ R = 90, y = 0, size = 1024, tile = 4, rough = 0.95, env = 0.25, paint, hole = 0, order = -8 }) => {
    const [c, g] = cv(size, size); paint(g, size, tile ? size / tile : size / (2 * R)); const t = texOf(ctx, c, tile ? 2 * R / tile : 1, tile ? 2 * R / tile : 1); t.anisotropy = 16;
    const geo = hole ? new THREE.RingGeometry(hole, R, 96, 6) : new THREE.CircleGeometry(R, 96); if (hole) { const P = geo.attributes.position, U = geo.attributes.uv; for (let i = 0; i < P.count; i++) U.setXY(i, P.getX(i) / (2 * R) + 0.5, P.getY(i) / (2 * R) + 0.5); }
    const me = put(geo, std('#ffffff', { map: t, roughness: rough, envMapIntensity: env }), 0, y, 0, root, { shadow: true, order }); me.castShadow = false; me.rotation.x = -Math.PI / 2; return me;
  };
  const speck = (g, s, base, seed, n = 9000, a = 0.14, big = 3) => { g.fillStyle = base; g.fillRect(0, 0, s, s); speckle(g, s, s, seed, n, a, big); };
  /** Cỏ: nền + hàng nghìn nét lá, lặp không thấy mép. */
  const grass = (g, s, base, tones, seed = 5, n = 15000) => { g.fillStyle = base; g.fillRect(0, 0, s, s); g.lineWidth = Math.max(1, s / 700); for (let i = 0; i < n; i++) { const x = hsh(i, seed) * s, y = hsh(i, seed + 1) * s, a = -Math.PI / 2 + (hsh(i, seed + 2) - 0.5) * 1.6, l = s / 110 * (0.4 + hsh(i, seed + 3)); g.strokeStyle = tones[Math.floor(hsh(i, seed + 4) * tones.length)]; g.globalAlpha = 0.25 + 0.45 * hsh(i, seed + 5); g.beginPath(); g.moveTo(x, y); g.lineTo(x + Math.cos(a) * l, y + Math.sin(a) * l); g.stroke(); } g.globalAlpha = 1; };

  /** Dãy núi/đồi thật (lưới cực có sườn sáng tối): từ bán kính r0 tới r1, cao tối đa H; arc = [góc đầu, góc cuối] độ (0 = +z, 90 = +x). */
  const range = ({ r0, r1, H, y = -0.5, seed = 1, freq = 5, colors, ridge = true, arc = [0, 360], na = 260, nr = 26, snow = 2, tree = -1, front = 0.35 }) => {
    const P = [], K = [], I = [], a0 = arc[0] * Math.PI / 180, a1 = arc[1] * Math.PI / 180, closed = arc[1] - arc[0] >= 359, cc = colors.map(C), t = new THREE.Color();
    for (let i = 0; i <= na; i++) for (let j = 0; j <= nr; j++) {
      const a = a0 + (a1 - a0) * i / na, u = j / nr, r = mix(r0, r1, u), X = Math.sin(a) * r, Z = Math.cos(a) * r, k = freq / r1, n = fbm(X * k + 40, Z * k + 70, seed, 5), rd = ridge ? 1 - Math.abs(2 * fbm(X * k * 0.8 + 9, Z * k * 0.8 + 3, seed + 7, 5) * 1.05 - 1) : n;
      const env = soft(u / front) * (1 - 0.55 * soft((u - 0.7) / 0.3)) * (closed ? 1 : soft(Math.min(i, na - i) / (na * 0.24))), h = env * (0.25 * n + 0.75 * Math.pow(Math.max(0, rd), ridge ? 2.1 : 1)) * H; P.push(X, y + h, Z);
      const e = h / H + (fbm(X * k * 5, Z * k * 5, seed + 3, 2) - 0.4) * 0.16; t.copy(cc[0]).lerp(cc[1], soft(e / 0.34)); if (cc[2]) t.lerp(cc[2], soft((e - snow) / 0.1)); K.push(t.r, t.g, t.b);
    }
    for (let i = 0; i < na; i++) for (let j = 0; j < nr; j++) { const p = i * (nr + 1) + j, q = p + nr + 1; I.push(p, p + 1, q, q, p + 1, q + 1); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(P), 3)); g.setAttribute('color', new THREE.BufferAttribute(new Float32Array(K), 3)); g.setIndex(I); g.computeVertexNormals();
    const me = put(g, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 1, metalness: 0, envMapIntensity: 0.12, side: THREE.DoubleSide }), 0, 0, 0, root, { order: -12 }); me.castShadow = false; me.frustumCulled = false; return { me, closed, tree };
  };

  // ── nhà cao tầng: hộp có cửa sổ sáng đèn, tầng cao ~3,4 m ───────────────────────────────────────────────────────────
  const facade = (() => { let T = null; return () => { if (T) return T; const n = 16, px = 32, [c, g] = cv(n * px, n * px), [e, h] = cv(n * px, n * px); g.fillStyle = '#ffffff'; g.fillRect(0, 0, 512, 512); h.fillStyle = '#000'; h.fillRect(0, 0, 512, 512);
    for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) { const on = hsh(i * 17 + j, 71), x = i * px + 7, y = j * px + 6; g.fillStyle = '#3d4350'; g.fillRect(x, y, 18, 21); if (on < (cfg.lit_windows ?? 0.4)) { h.fillStyle = ['#ffcf8a', '#ffe0b0', '#ffb765', '#dfe8ff'][Math.floor(hsh(i, j + 5) * 4)]; h.globalAlpha = 0.45 + 0.55 * hsh(j, i + 9); h.fillRect(x, y, 18, 21); h.globalAlpha = 1; } }
    return (T = [texOf(ctx, c), texOf(ctx, e)]); }; })();
  /** D-049: mặt nhà bậc cao — khung cửa, bậu, rèm; kính nhẵn soi được trời, tường nhám; cửa sổ lõm vào tường. */
  const facadeFx = (() => { let T = null; return () => { if (T) return T; const n = 16, px = 64, N = n * px, [c, g] = cv(N, N), [e, h] = cv(N, N), [r, q] = cv(N, N), [b, k] = cv(N, N); g.fillStyle = '#ffffff'; g.fillRect(0, 0, N, N); speckle(g, N, N, 7, 26000, 0.05, 3); g.fillStyle = '#ffffff'; g.fillRect(0, N - 8, 12, 8); h.fillStyle = '#000'; h.fillRect(0, 0, N, N); q.fillStyle = 'rgb(0,225,0)'; q.fillRect(0, 0, N, N); k.fillStyle = '#fff'; k.fillRect(0, 0, N, N);
    for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) { const on = hsh(i * 17 + j, 71) < (cfg.lit_windows ?? 0.4), x = i * px + 13, y = j * px + 11, w = 38, H = 42; g.fillStyle = 'rgba(0,0,0,0.13)'; g.fillRect(i * px, j * px + 61, px, 3); g.fillStyle = '#d9d4ca'; g.fillRect(x - 3, y - 3, w + 6, H + 6); g.fillStyle = '#f4f0e6'; g.fillRect(x - 5, y + H + 2, w + 10, 4); g.fillStyle = '#2c3340'; g.fillRect(x, y, w, H); q.fillStyle = 'rgb(0,26,150)'; q.fillRect(x, y, w, H); k.fillStyle = '#000'; k.fillRect(x, y, w, H); k.fillStyle = '#aaa'; k.fillRect(x - 3, y - 3, w + 6, 3);
      if (on) { const G = h.createLinearGradient(0, y, 0, y + H), a = ['255,205,136', '255,224,176', '255,183,101', '214,226,255'][Math.floor(hsh(i, j + 5) * 4)], K = 0.5 + 0.5 * hsh(j, i + 9); G.addColorStop(0, `rgba(${a},${K})`); G.addColorStop(1, `rgba(${a},${K * 0.55})`); h.fillStyle = G; h.fillRect(x, y, w, H); if (hsh(i + j, 8) < 0.45) { h.fillStyle = 'rgba(0,0,0,0.5)'; h.fillRect(x, y, w * 0.24, H); h.fillRect(x + w * 0.76, y, w * 0.24, H); } }
      for (const z of [g, h]) { z.fillStyle = z === g ? '#cfc9bd' : '#000'; z.fillRect(x + w / 2 - 1.5, y, 3, H); z.fillRect(x, y + H * 0.42, w, 3); } }
    return (T = [texOf(ctx, c), texOf(ctx, e), texOf(ctx, r, 1, 1, false), texOf(ctx, b, 1, 1, false)]); }; })();
  /** Khối giật cấp, gờ tầng, gờ mái, máy lạnh, bồn nước, cột ăng ten: mỗi nhà một dáng, hàm thuần theo thứ tự nhà. */
  const tower = (b, i) => { const col = C(b.tint), dark = col.clone().multiplyScalar(0.72), pale = col.clone().lerp(new THREE.Color(1, 1, 1), 0.16), R0 = hsh(i, 61), step = b.h > 13 && R0 < 0.62, H1 = step ? b.h * (0.6 + 0.16 * hsh(i, 62)) : b.h, parts = [], W2 = b.w * 0.68, D2 = b.d * 0.7, ox = (hsh(i, 63) - 0.5) * (b.w - W2) * 0.8, top = step ? [W2, D2, ox, b.h] : [b.w, b.d, 0, b.h];
    const put1 = (g, x, y, z, c, wall = false) => { if (!wall) { const U = g.attributes.uv; for (let k = 0; k < U.count; k++) U.setXY(k, 0.004, 0.004); } parts.push([at(at(g, x, y, z), b.x, b.y || 0, b.z, 0, b.ry || 0, 0), c]); };
    const wall = (w, h, d, x, y) => { const g = box(w, h, d), U = g.attributes.uv, N = g.attributes.normal; for (let k = 0; k < U.count; k++) { const s = Math.abs(N.getY(k)) < 0.5, m = Math.abs(N.getX(k)) > 0.5 ? d : w; if (s) U.setXY(k, (U.getX(k) * Math.max(1, Math.round(m / 3.2)) + Math.round(b.x * 6)) / 16, (U.getY(k) * Math.max(1, Math.round(h / 3.4)) + Math.round(b.z)) / 16); else U.setXY(k, 0.004, 0.004); } put1(g, x, y + h / 2, 0, col, true); };
    wall(b.w, H1, b.d, 0, 0); if (step) { wall(W2, b.h - H1, D2, ox, H1); put1(box(b.w + 0.5, 0.5, b.d + 0.5), 0, H1 + 0.1, 0, pale); } put1(box(top[0] + 0.55, 0.55, top[1] + 0.55), top[2], top[3] + 0.15, 0, pale); put1(box(b.w + 0.3, 0.35, b.d + 0.3), 0, 3.5, 0, pale);
    const every = b.h > 24 ? 4 : 3; for (let f = 1; f * every * 3.4 < H1 - 3; f++) put1(box(b.w + 0.22, 0.2, b.d + 0.22), 0, f * every * 3.4, 0, dark);
    const y = top[3] + 0.42; for (let k = 0; k < 3; k++) if (hsh(i, 64 + k) < 0.75) put1(box(1 + hsh(i, 67 + k), 0.9, 1.1), top[2] + (hsh(i, 70 + k) - 0.5) * (top[0] - 2.2), y + 0.45, (hsh(i, 73 + k) - 0.5) * (top[1] - 2), dark);
    if (hsh(i, 76) < 0.42) { const x = top[2] + (hsh(i, 77) - 0.5) * (top[0] - 3); for (const s of [-1, 1]) for (const q of [-1, 1]) put1(cyl(0.07, 0.07, 1.3, 6), x + s * 0.55, y + 0.6, q * 0.55, dark); put1(cyl(0.95, 0.95, 1.9, 18), x, y + 2.1, 0, new THREE.Color(C('#7a5a44'))); put1(new THREE.ConeGeometry(1.08, 0.8, 18), x, y + 3.4, 0, dark); }
    if (b.h > 20 && hsh(i, 78) < 0.6) { put1(cyl(0.09, 0.03, 6.5, 6), top[2], y + 3.2, 0, dark); put1(box(1.2, 0.06, 0.06), top[2], y + 4.4, 0, dark); } return parts; };
  const city = (list, { glow = 0.9 } = {}) => {          // list: [{x, z, w, d, h, ry, tint}]
    if (FX && FX.towers) { const [m, e, r, b] = facadeFx(); return put(merge(list.flatMap(tower)), new THREE.MeshStandardMaterial({ vertexColors: true, map: m, emissive: new THREE.Color('#ffffff'), emissiveMap: e, emissiveIntensity: glow, roughnessMap: r, metalnessMap: r, roughness: 1, metalness: 1, bumpMap: b, bumpScale: 2, envMapIntensity: 0.9 }), 0, 0, 0, root, { order: -10, shadow: false }); }
    const parts = list.map((b) => { const g = box(b.w, b.h, b.d), U = g.attributes.uv, N = g.attributes.normal; for (let i = 0; i < U.count; i++) { const side = Math.abs(N.getY(i)) < 0.5, w = Math.abs(N.getX(i)) > 0.5 ? b.d : b.w; if (side) U.setXY(i, U.getX(i) * Math.max(1, Math.round(w / 3.2)) / 16 + b.x * 0.37, U.getY(i) * Math.max(1, Math.round(b.h / 3.4)) / 16 + Math.round(b.z) / 16); else U.setXY(i, 0.001, 0.001); } return [at(g, b.x, b.h / 2 + (b.y || 0), b.z, 0, b.ry || 0, 0), b.tint]; });
    const [m, e] = facade(); return put(merge(parts), new THREE.MeshStandardMaterial({ vertexColors: true, map: m, emissive: new THREE.Color('#ffffff'), emissiveMap: e, emissiveIntensity: glow, roughness: 0.8, metalness: 0, envMapIntensity: 0.3 }), 0, 0, 0, root, { order: -10 });
  };

  // ── cây ──────────────────────────────────────────────────────────────────────────────────────────────────────────────
  const leafy = (seed, leaf, bark, tall = 5) => {
    const parts = [[cyl(0.17, 0.1, tall * 0.5, 9), bark]]; parts[0][0].translate(0, tall * 0.25, 0); for (let i = 0; i < 4; i++) { const a = i * 1.7 + seed; parts.push([beam([0, tall * (0.3 + i * 0.045), 0], [Math.cos(a) * 0.85, tall * (0.52 + 0.05 * i), Math.sin(a) * 0.85], 0.05, 6), bark]); }
    const a = C(leaf[0]), b = C(leaf[1]);
    for (let i = 0; i < 11; i++) {
      const an = i * 2.4 + seed, r = i < 7 ? 1.02 : 0.5, R = 0.82 + 0.4 * hsh(i, seed), y = tall * (i < 7 ? 0.6 + 0.09 * hsh(i, seed + 1) : 0.8 + 0.06 * hsh(i, seed + 1)), g = new THREE.IcosahedronGeometry(R, 3), P = g.attributes.position, K = new Float32Array(P.count * 3), q = new THREE.Color();
      for (let v = 0; v < P.count; v++) { const x = P.getX(v), Y = P.getY(v), z = P.getZ(v), n = 0.86 + 0.32 * fbm(x * 3.4 + i * 3, Y * 3.4 + z * 3.1, seed + i, 3); P.setXYZ(v, x * n, Y * n * 0.82, z * n); q.copy(a).lerp(b, clamp01(0.45 + Y / R * 0.55 + (n - 1) * 1.6)); K.set([q.r, q.g, q.b], v * 3); }
      g.setAttribute('color', new THREE.BufferAttribute(K, 3)); g.translate(Math.cos(an) * r, y, Math.sin(an) * r); parts.push([g, leaf[0]]);
    }
    return merge(parts);
  };
  const pine = (seed, leaf, bark, tall = 6) => {
    const parts = [[at(cyl(0.13, 0.09, tall * 0.3, 8), 0, tall * 0.15, 0), bark]], a = C(leaf[0]), b = C(leaf[1]);
    for (let i = 0; i < 6; i++) { const u = i / 6, r = tall * 0.24 * (1 - u * 0.82), h = tall * 0.27 * (1 - u * 0.35), g = new THREE.ConeGeometry(r, h, 22, 4, true), P = g.attributes.position, K = new Float32Array(P.count * 3), q = new THREE.Color();
      for (let v = 0; v < P.count; v++) { const an = Math.atan2(P.getZ(v), P.getX(v)), t = (h / 2 - P.getY(v)) / h, n = 1 + 0.2 * t * Math.cos(an * 9 + seed + i) + 0.1 * t * (hsh(Math.round(an * 9), seed + i) - 0.5); P.setX(v, P.getX(v) * n); P.setZ(v, P.getZ(v) * n); P.setY(v, P.getY(v) - 0.07 * tall * 0.24 * t * t); q.copy(b).lerp(a, 0.25 + 0.75 * (1 - t)); K.set([q.r, q.g, q.b], v * 3); }
      g.computeVertexNormals(); g.setAttribute('color', new THREE.BufferAttribute(K, 3)); g.translate(0, tall * 0.22 + tall * 0.72 * u + h * 0.32, 0); parts.push([g, leaf[0]]); }
    return merge(parts);
  };
  /** Rừng: rải cây theo danh sách [{x, z, y, s}], ba biến thể; cây gần rung nhẹ theo gió (mỗi cây một nhịp, biên độ nhỏ). */
  const forest = (kind, spots, { leaf = ['#3c4f3a', '#74855a'], bark = '#4a3b2e', tall, wind = 0.012 } = {}) => {
    const V = [1, 4, 8].map((s) => (kind === 'pine' ? pine : leafy)(s, leaf, bark, tall)), L = V.map(() => []); spots.forEach((q, i) => L[i % 3].push({ ...q, i }));
    const im = L.map((l, k) => (l.length ? many(V[k], l.map((q) => ({ at: [q.x, q.y || 0, q.z], rot: [0, hsh(q.i, 3) * TAU, 0], s: [q.s || 1, (q.s || 1) * (0.9 + 0.25 * hsh(q.i, 4)), q.s || 1], tint: new THREE.Color().setScalar(0.8 + 0.4 * hsh(q.i, 5)) })), { shadow: !CAST }) : null));      // cây đổ bóng xuống đất nhưng không tự tối tán lá
    return (t) => L.forEach((l, k) => { if (!l.length || !wind) return; l.forEach((q, j) => im[k].set(j, [q.x, q.y || 0, q.z], [wind * Math.sin(t * 1.3 + q.x * 0.4), hsh(q.i, 3) * TAU, wind * Math.sin(t * 1.7 + q.z * 0.5 + 1)], [q.s || 1, (q.s || 1) * (0.9 + 0.25 * hsh(q.i, 4)), q.s || 1])); im[k].done(); });
  };

  // ── bóng chạm đất, quầng sáng, bụi nắng ──────────────────────────────────────────────────────────────────────────────
  const blobTex = texOf(ctx, radialCanvas('0,0,0', 1.7));
  /** Bóng mềm dưới chân vật: list = [{x, z, y, r, l, a}] (l = kéo dài theo hướng a, như bóng nắng xiên). */
  const blobs = (list, opacity = 0.5) => { const g = new THREE.PlaneGeometry(2, 2); g.rotateX(-Math.PI / 2); return many(g, list.map((q) => ({ at: [q.x, (q.y || 0) + 0.012, q.z], rot: [0, q.a || 0, 0], s: [q.r, 1, q.r * (q.l || 1)] })), { mat: new THREE.MeshBasicMaterial({ map: blobTex, transparent: true, opacity: CAST ? opacity * (FX.blob ?? 0.45) : opacity, depthWrite: false }), nd: false, shadow: false }); };
  const glowTex = {}; const glow = (color, size, x, y, z, opacity = 0.6, par = root) => { const t = glowTex.t || (glowTex.t = texOf(ctx, radialCanvas('255,255,255', 0.9))), s = new THREE.Sprite(new THREE.SpriteMaterial({ map: t, color: C(color), transparent: true, opacity, depthWrite: false, blending: THREE.AdditiveBlending, fog: false })); s.scale.setScalar(size); s.position.set(x, y, z); mark(s, { nd: false, order: 4 }); par.add(s); return s; };
  /** Cột nắng xiên qua cửa sổ / nón đèn: tấm phát sáng cộng, mờ dần hai mép và về cuối. */
  const shaft = (pts, color, opacity = 0.1) => { const g = new THREE.BufferGeometry(), v = pts.flat(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(v), 3)); g.setAttribute('uv', new THREE.BufferAttribute(new Float32Array([0, 0, 1, 0, 1, 1, 0, 1]), 2)); g.setIndex([0, 1, 2, 0, 2, 3]);
    return put(g, new THREE.ShaderMaterial({ side: THREE.DoubleSide, transparent: true, depthWrite: false, fog: false, blending: THREE.AdditiveBlending, uniforms: { c: { value: C(color) }, o: { value: opacity } }, vertexShader: 'varying vec2 u; void main(){ u = uv; gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.); }', fragmentShader: 'uniform vec3 c; uniform float o; varying vec2 u; void main(){ float a = smoothstep(0.,.35,u.x)*smoothstep(1.,.65,u.x)*(1.-u.y)*(1.-u.y); gl_FragColor = vec4(c*a*o, 1.); }' }), 0, 0, 0, root, { nd: false, order: 5 }); };
  /** Bụi li ti trôi trong nắng (chuyển động đều rất chậm, quấn vòng ngoài tầm nhận ra). */
  const motes = (n, B, color, opacity = 0.5, size = 0.012) => { const m = many(new THREE.SphereGeometry(size, 5, 4), Array.from({ length: n }, () => ({ at: [0, 0, 0] })), { mat: new THREE.MeshBasicMaterial({ color: S(color), transparent: true, opacity, depthWrite: false, fog: false }), nd: false, shadow: false }); return (t) => { for (let i = 0; i < n; i++) m.set(i, [B[0][0] + (B[1][0] - B[0][0]) * hsh(i, 1) + 0.18 * Math.sin(t * 0.3 + i), B[0][1] + (B[1][1] - B[0][1]) * ((hsh(i, 2) + t * 0.004 * (0.5 + hsh(i, 6))) % 1), B[0][2] + (B[1][2] - B[0][2]) * hsh(i, 3) + 0.16 * Math.cos(t * 0.26 + i * 2)]); m.done(); }; };
  /** D-049: lá bay theo gió quanh điểm nhìn. Rơi đều ~0,7 m/s, chao và lật; nhỏ dần ở mép khối và sát ống kính nên không hiện/mất đột ngột. */
  const leaves = ({ n = 46, colors = ['#c98a3c', '#a8632d', '#8f9a4a'], wind = [0.85, 0.2], size = 0.075, box: B = [15, 5.2, 13] }) => {
    const g = new THREE.BufferGeometry(), a = [0, 0, -1, 0.42, 0.1, -0.25, 0.36, 0.12, 0.45, 0, 0, 1, -0.36, 0.12, 0.45, -0.42, 0.1, -0.25], F = (v, k) => new THREE.BufferAttribute(new Float32Array(v), k); g.setAttribute('position', F(a, 3)); g.setIndex([0, 1, 3, 1, 2, 3, 0, 3, 5, 3, 4, 5]); g.computeVertexNormals(); g.setAttribute('color', F(Array(18).fill(1), 3));
    const m = many(g, Array.from({ length: n }, (_, i) => ({ at: [0, -99, 0], tint: colors[i % colors.length] })), { mat: new THREE.MeshStandardMaterial({ roughness: 0.7, metalness: 0, side: THREE.DoubleSide, vertexColors: true, envMapIntensity: 0.5 }), nd: false, shadow: false }), f = new THREE.Vector3(), e = new THREE.Vector3(), wrap1 = (v, c, L) => c - L / 2 + ((((v - c + L / 2) % L) + L) % L);
    return (t, cam) => { if (!cam) return; root.updateWorldMatrix(true, false); root.worldToLocal(f.set(...cam.look)); root.worldToLocal(e.set(...cam.pos));
      for (let i = 0; i < n; i++) { const w = 1.4 + 1.3 * hsh(i, 84), p = hsh(i, 85) * TAU, x = wrap1(hsh(i, 81) * B[0] + wind[0] * t + 0.32 * Math.sin(t * w + p), f.x, B[0]), z = wrap1(hsh(i, 82) * B[2] + wind[1] * t + 0.24 * Math.cos(t * w * 0.8 + p), f.z, B[2]), y = (((hsh(i, 83) * B[1] - (0.55 + 0.3 * hsh(i, 86)) * t) % B[1]) + B[1]) % B[1], d = Math.hypot(x - e.x, y - e.y, z - e.z);
        const k = soft((B[0] / 2 - Math.abs(x - f.x)) / 1.2) * soft((B[2] / 2 - Math.abs(z - f.z)) / 1.2) * soft((B[1] - y) / 0.6) * soft(y / 0.12) * soft((d - 1.5) / 1.6); m.set(i, [x, y + 0.03, z], [0.9 * Math.sin(t * w + p), p + t * (0.7 + hsh(i, 87)), 0.8 * Math.cos(t * w * 1.3 + p)], size * (0.75 + 0.6 * hsh(i, 88)) * k + 1e-5); } m.done(); };
  };
  /** D-049: gợn nước — vân kéo dài theo bề ngang, trôi chậm; mặt nước nghiêng lăn tăn nên soi trời thành vệt chứ không phẳng như gương. */
  const ripple = (mat, rx = 14, ry = 5, k = 6) => { const N = 512, [c, g] = cv(N, N); g.fillStyle = '#808080'; g.fillRect(0, 0, N, N); for (let i = 0; i < 1500; i++) { const x = hsh(i, 101) * N, y = hsh(i, 102) * N, L = 14 + 60 * hsh(i, 103), w = 1 + 3.4 * hsh(i, 104), v = Math.round(90 + 150 * hsh(i, 105)); g.fillStyle = `rgba(${v},${v},${v},0.3)`; for (const ox of [-N, 0, N]) { g.beginPath(); g.ellipse(x + ox, y, L / 2, w / 2, 0, 0, TAU); g.fill(); } }
    const t = texOf(ctx, c, rx, ry, false); t.anisotropy = 16; mat.bumpMap = t; mat.bumpScale = k; mat.roughness = 0.3; mat.userData.mirror = 0.42; return (s) => { t.offset.set(s * 0.004, s * 0.011); }; };
  /** D-049: hơi nước từ nắp cống hoặc miệng thông gió: cuộn lên, nở to và tan. spots = [[x, y, z]…]. */
  const steam = ({ spots = [], color = '#e9eef8', opacity = 0.2, h = 2.3, n = 9, wind = 0.35 }) => {
    const tex = texOf(ctx, radialCanvas('255,255,255', 1.4)), L = spots.flatMap((q, s) => Array.from({ length: n }, (_, i) => { const p = new THREE.Sprite(new THREE.SpriteMaterial({ map: tex, color: C(color), transparent: true, opacity: 0, depthWrite: false })); mark(p, { nd: false, order: 3 }); p.castShadow = false; root.add(p); return { p, q, i, s }; }));
    return (t) => { for (const { p, q, i, s } of L) { const u = (((t / 3.4 + i / n + 0.37 * s) % 1) + 1) % 1, a = hsh(i + s * 31, 91) * TAU; p.position.set(q[0] + wind * u * u * 2 + 0.16 * Math.sin(a + u * 5), q[1] + h * u, q[2] + 0.12 * Math.cos(a + u * 4)); p.scale.setScalar(0.35 + 1.25 * u); p.material.rotation = a + u * 1.2; p.material.opacity = opacity * soft(u / 0.18) * (1 - u) ** 1.3; } };
  };
  return { FX, CAST, dome, leaves, steam, ripple, ctx, THREE, cfg, root, S, C, std, put, group, mark, at, box, cyl, ball, lathe, beam, tube, merge, add, flush, many, sky, ground, speck, grass, range, city, forest, leafy, pine, blobs, glow, shaft, motes, fogOf, hsh, cv, texOf, speckle, radialCanvas };
}
