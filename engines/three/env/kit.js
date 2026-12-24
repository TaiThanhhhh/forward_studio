// Đồ nghề dựng PHÔNG CẢNH thật quanh sa bàn (D-041): trời, núi, phố, cây, vật tĩnh gộp lưới, bóng chạm đất, bụi nắng, đèn.
// Mọi vật tĩnh gộp thành ít lưới (Batch) để pass normal/depth và render đêm không chậm đi. Màu, đèn, mật độ ở config/environments.json.
import { cv, hsh, radialCanvas, speckle, texOf } from '../cinema/kit.js';
import { screenColor } from '../dataviz.js';

export const TAU = Math.PI * 2, mix = (a, b, t) => a + (b - a) * t, clamp01 = (x) => Math.max(0, Math.min(1, x)), soft = (x) => { const t = clamp01(x); return t * t * (3 - 2 * t); };
const noise2 = (x, y, s) => { const X = Math.floor(x), Y = Math.floor(y), u = soft(x - X), v = soft(y - Y), h = (i, j) => hsh(i * 57.3 + j * 131.9, s); return mix(mix(h(X, Y), h(X + 1, Y), u), mix(h(X, Y + 1), h(X + 1, Y + 1), u), v); };
export const fbm = (x, y, s = 1, n = 4) => { let a = 0, k = 0.5; for (let i = 0; i < n; i++) { a += k * noise2(x, y, s + i); x *= 2.03; y *= 2.03; k *= 0.5; } return a; };

/** Bộ dựng dùng chung của một phông: root đã đặt sẵn vị trí/tỉ lệ; mọi lưới noFrame (không kéo khung hình). */
export function envKit(ctx, root, cfg) {
  const { THREE } = ctx, S = (c) => screenColor(ctx, c), C = (c) => new THREE.Color(ctx.C(c)), fogOf = (o = {}) => o;
  const std = (color, o = {}) => new THREE.MeshStandardMaterial({ color: C(color), roughness: 0.9, metalness: 0, envMapIntensity: 0.35, ...o });
  const mark = (me, { nd = true, shadow = false, order } = {}) => { me.userData.noFrame = true; if (!nd) me.userData.ndSkip = true; me.castShadow = false; me.receiveShadow = shadow; if (order !== undefined) me.renderOrder = order; return me; };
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
    me.frustumCulled = false; return { me, U, dir };
  };
  // ── mặt đất ──────────────────────────────────────────────────────────────────────────────────────────────────────────
  /** Đĩa đất: paint(g2d, cỡ) vẽ một viên lặp `tile` mét; hoặc paint cả đĩa khi tile = 0. */
  const ground = ({ R = 90, y = 0, size = 1024, tile = 4, rough = 0.95, env = 0.25, paint, hole = 0, order = -8 }) => {
    const [c, g] = cv(size, size); paint(g, size, tile ? size / tile : size / (2 * R)); const t = texOf(ctx, c, tile ? 2 * R / tile : 1, tile ? 2 * R / tile : 1); t.anisotropy = 16;
    const geo = hole ? new THREE.RingGeometry(hole, R, 96, 6) : new THREE.CircleGeometry(R, 96); if (hole) { const P = geo.attributes.position, U = geo.attributes.uv; for (let i = 0; i < P.count; i++) U.setXY(i, P.getX(i) / (2 * R) + 0.5, P.getY(i) / (2 * R) + 0.5); }
    const me = put(geo, std('#ffffff', { map: t, roughness: rough, envMapIntensity: env }), 0, y, 0, root, { shadow: true, order }); me.rotation.x = -Math.PI / 2; return me;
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
    const me = put(g, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 1, metalness: 0, envMapIntensity: 0.12, side: THREE.DoubleSide }), 0, 0, 0, root, { order: -12 }); me.frustumCulled = false; return { me, closed, tree };
  };

  // ── nhà cao tầng: hộp có cửa sổ sáng đèn, tầng cao ~3,4 m ───────────────────────────────────────────────────────────
  const facade = (() => { let T = null; return () => { if (T) return T; const n = 16, px = 32, [c, g] = cv(n * px, n * px), [e, h] = cv(n * px, n * px); g.fillStyle = '#ffffff'; g.fillRect(0, 0, 512, 512); h.fillStyle = '#000'; h.fillRect(0, 0, 512, 512);
    for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) { const on = hsh(i * 17 + j, 71), x = i * px + 7, y = j * px + 6; g.fillStyle = '#3d4350'; g.fillRect(x, y, 18, 21); if (on < (cfg.lit_windows ?? 0.4)) { h.fillStyle = ['#ffcf8a', '#ffe0b0', '#ffb765', '#dfe8ff'][Math.floor(hsh(i, j + 5) * 4)]; h.globalAlpha = 0.45 + 0.55 * hsh(j, i + 9); h.fillRect(x, y, 18, 21); h.globalAlpha = 1; } }
    return (T = [texOf(ctx, c), texOf(ctx, e)]); }; })();
  const city = (list, { glow = 0.9 } = {}) => {          // list: [{x, z, w, d, h, ry, tint}]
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
    const im = L.map((l, k) => (l.length ? many(V[k], l.map((q) => ({ at: [q.x, q.y || 0, q.z], rot: [0, hsh(q.i, 3) * TAU, 0], s: [q.s || 1, (q.s || 1) * (0.9 + 0.25 * hsh(q.i, 4)), q.s || 1], tint: new THREE.Color().setScalar(0.8 + 0.4 * hsh(q.i, 5)) }))) : null));
    return (t) => L.forEach((l, k) => { if (!l.length || !wind) return; l.forEach((q, j) => im[k].set(j, [q.x, q.y || 0, q.z], [wind * Math.sin(t * 1.3 + q.x * 0.4), hsh(q.i, 3) * TAU, wind * Math.sin(t * 1.7 + q.z * 0.5 + 1)], [q.s || 1, (q.s || 1) * (0.9 + 0.25 * hsh(q.i, 4)), q.s || 1])); im[k].done(); });
  };

  // ── bóng chạm đất, quầng sáng, bụi nắng ──────────────────────────────────────────────────────────────────────────────
  const blobTex = texOf(ctx, radialCanvas('0,0,0', 1.7));
  /** Bóng mềm dưới chân vật: list = [{x, z, y, r, l, a}] (l = kéo dài theo hướng a, như bóng nắng xiên). */
  const blobs = (list, opacity = 0.5) => { const g = new THREE.PlaneGeometry(2, 2); g.rotateX(-Math.PI / 2); return many(g, list.map((q) => ({ at: [q.x, (q.y || 0) + 0.012, q.z], rot: [0, q.a || 0, 0], s: [q.r, 1, q.r * (q.l || 1)] })), { mat: new THREE.MeshBasicMaterial({ map: blobTex, transparent: true, opacity, depthWrite: false }), nd: false, shadow: false }); };
  const glowTex = {}; const glow = (color, size, x, y, z, opacity = 0.6, par = root) => { const t = glowTex.t || (glowTex.t = texOf(ctx, radialCanvas('255,255,255', 0.9))), s = new THREE.Sprite(new THREE.SpriteMaterial({ map: t, color: C(color), transparent: true, opacity, depthWrite: false, blending: THREE.AdditiveBlending, fog: false })); s.scale.setScalar(size); s.position.set(x, y, z); mark(s, { nd: false, order: 4 }); par.add(s); return s; };
  /** Cột nắng xiên qua cửa sổ / nón đèn: tấm phát sáng cộng, mờ dần hai mép và về cuối. */
  const shaft = (pts, color, opacity = 0.1) => { const g = new THREE.BufferGeometry(), v = pts.flat(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(v), 3)); g.setAttribute('uv', new THREE.BufferAttribute(new Float32Array([0, 0, 1, 0, 1, 1, 0, 1]), 2)); g.setIndex([0, 1, 2, 0, 2, 3]);
    return put(g, new THREE.ShaderMaterial({ side: THREE.DoubleSide, transparent: true, depthWrite: false, fog: false, blending: THREE.AdditiveBlending, uniforms: { c: { value: C(color) }, o: { value: opacity } }, vertexShader: 'varying vec2 u; void main(){ u = uv; gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.); }', fragmentShader: 'uniform vec3 c; uniform float o; varying vec2 u; void main(){ float a = smoothstep(0.,.35,u.x)*smoothstep(1.,.65,u.x)*(1.-u.y)*(1.-u.y); gl_FragColor = vec4(c*a*o, 1.); }' }), 0, 0, 0, root, { nd: false, order: 5 }); };
  /** Bụi li ti trôi trong nắng (chuyển động đều rất chậm, quấn vòng ngoài tầm nhận ra). */
  const motes = (n, B, color, opacity = 0.5, size = 0.012) => { const m = many(new THREE.SphereGeometry(size, 5, 4), Array.from({ length: n }, () => ({ at: [0, 0, 0] })), { mat: new THREE.MeshBasicMaterial({ color: S(color), transparent: true, opacity, depthWrite: false, fog: false }), nd: false, shadow: false }); return (t) => { for (let i = 0; i < n; i++) m.set(i, [B[0][0] + (B[1][0] - B[0][0]) * hsh(i, 1) + 0.18 * Math.sin(t * 0.3 + i), B[0][1] + (B[1][1] - B[0][1]) * ((hsh(i, 2) + t * 0.004 * (0.5 + hsh(i, 6))) % 1), B[0][2] + (B[1][2] - B[0][2]) * hsh(i, 3) + 0.16 * Math.cos(t * 0.26 + i * 2)]); m.done(); }; };
  return { ctx, THREE, cfg, root, S, C, std, put, group, mark, at, box, cyl, ball, lathe, beam, tube, merge, add, flush, many, sky, ground, speck, grass, range, city, forest, leafy, pine, blobs, glow, shaft, motes, fogOf, hsh, cv, texOf, speckle, radialCanvas };
}
