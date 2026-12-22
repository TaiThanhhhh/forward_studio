// Bối cảnh và cây cỏ — tách từ engines/three/props.js (PHẦN F2); props.js vẫn là cửa vào và re-export.
import { HAS_DOM, hsh } from './kit.js';

// ===========================================================================
// THIÊN NHIÊN NHỎ (flower · tuft · rock · tree · bush) + BỐI CẢNH (set) meadow · tabletop · street
// Mọi mép bối cảnh tan vào ĐEN (màu đỉnh giảm dần → sân khấu đen của kênh). Màu: world.colors.<token> của style, nếu
// không có thì SET_COL; set_opts.colors ghi đè từng token. Texture vẽ bằng code (paint.js) qua ctx.lookTex (lọc theo look).
// ===========================================================================
export const SETS = ['black', 'lab', 'track', 'stadium', 'diorama', 'meadow', 'tabletop', 'street', 'gym', 'bedroom'];
/** Mặt đứng của set (prop y đo từ đây, như mặt bàn lab). */
export const setBase = (name, o = {}) => (name === 'lab' ? 0.92 : name === 'tabletop' ? (o.top ?? 0.76) : 0);
const SET_COL = { grass: '#2B4C3B', tuft: '#365C47', dirt: '#3F362E', flower: '#D8B45A', flower_center: '#B87236', stem: '#294F39',
  rock: '#636872', hill: '#1D332B', wood: '#735036', wood_dark: '#422D1E', wall: '#283042', asphalt: '#2A2E36',
  road_line: '#C9B15A', curb: '#6A6D73', brick: '#7E5343', window: '#1D2433', window_lit: '#DFBA6E', lamp: '#E8D59C',
  leaf: '#284A39', trunk: '#4A3B30', tartan: '#943F30', track_line: '#E6E2D8', infield: '#244535', stand: '#1C212B',
  stadium_base: '#12151C', cone: '#C96336', trail: '#7C664E', rubber: '#1E2128', metal: '#5A606C', plate: '#2B2F38',
  night_sky: '#0B1426', moon: '#E9E6D6', blanket: '#2E4A6E', sheet: '#C9CCD4', floor_wood: '#3A2A20' };
export const setCol = (ctx, o, k) => {
  const own = o && o.colors && o.colors[k];
  const v = own || k, c = ctx.C ? ctx.C(v) : v;
  if (typeof c === 'string' && c[0] === '#' && (c !== v || own)) return c;
  return SET_COL[k] || '#888888';
};
const stex = (ctx, canvas, rx = 1, ry = 1) => (!canvas ? null : ctx.lookTex ? ctx.lookTex(canvas, rx, ry) : ctx.P.tex(canvas, rx, ry));
const sstep = (a, b, x) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
/** màu đỉnh (xám k 0..1, nhân với màu vật) — bối cảnh mờ dần vào đen */
const fadeGeo = (ctx, geo, fn) => {
  const p = geo.attributes.position, a = new Float32Array(p.count * 3);
  for (let i = 0; i < p.count; i++) { const k = Math.max(0, Math.min(1, fn(p.getX(i), p.getY(i), p.getZ(i)))); a[i * 3] = a[i * 3 + 1] = a[i * 3 + 2] = k; }
  geo.setAttribute('color', new ctx.THREE.BufferAttribute(a, 3)); return geo;
};
const setMesh = (ctx, geo, m, parent, x = 0, y = 0, z = 0, nd = false) => {
  const me = ctx.add(geo, m, x, y, z, parent); me.castShadow = false; me.receiveShadow = true; if (!nd) me.userData.ndSkip = true; return me;
};
const shadeHexP = (hex, dl) => {
  const n = parseInt(hex.slice(1, 7), 16), k = 1 + dl / 100, ch = (v) => Math.max(0, Math.min(255, Math.round(v * k))).toString(16).padStart(2, '0');
  return `#${ch((n >> 16) & 255)}${ch((n >> 8) & 255)}${ch(n & 255)}`;
};

/** Bông hoa low-poly: thân + lá + 5 cánh dẹt + nhuỵ; mặt hoa nghiêng về phía trước (+Z) cho camera thấy. */
export function flower(ctx, { parent = ctx.world, x = 0, y = 0, z = 0, h = 0.2, color = null, center = null, petals = 5, s = 1, tilt = 0.45 } = {}) {
  const { THREE } = ctx, g = ctx.group(parent, x, y, z), H = h * s;
  const pc = color ? (ctx.C ? ctx.C(color) : color) : setCol(ctx, null, 'flower'), cc = center ? (ctx.C ? ctx.C(center) : center) : setCol(ctx, null, 'flower_center');
  const stem = setCol(ctx, null, 'stem');
  ctx.add(new THREE.CylinderGeometry(0.006 * s, 0.008 * s, H, 5), stem, 0, H / 2, 0, g);
  const leaf = ctx.add(new THREE.SphereGeometry(0.03 * s, 6, 4), stem, 0.02 * s, H * 0.35, 0, g); leaf.scale.set(1, 0.25, 0.5); leaf.rotation.z = 0.5;
  const head = ctx.group(g, 0, H, 0); head.rotation.x = tilt;
  ctx.add(new THREE.SphereGeometry(0.018 * s, 8, 6), cc, 0, 0.006 * s, 0, head).scale.set(1, 0.6, 1);
  for (let i = 0; i < petals; i++) {
    const a = i / petals * Math.PI * 2, pm = ctx.add(new THREE.SphereGeometry(0.022 * s, 8, 5), pc, Math.cos(a) * 0.03 * s, 0, Math.sin(a) * 0.03 * s, head);
    pm.scale.set(1.3, 0.3, 0.75); pm.rotation.y = -a;
  }
  return { g, head, top: H };
}
/** Cụm cỏ: 2 mặt phẳng chéo dán texture cỏ (nền trong suốt) — sprite/mesh đơn giản kiểu thời 90. */
export function tuft(ctx, { parent = ctx.world, x = 0, y = 0, z = 0, h = 0.12, color = null, seed = 1, yaw = 0 } = {}) {
  const { THREE } = ctx, g = ctx.group(parent, x, y, z), col = color ? (ctx.C ? ctx.C(color) : color) : setCol(ctx, null, 'tuft');
  const t = HAS_DOM && ctx.P && ctx.P.tuft ? stex(ctx, ctx.P.tuft(seed % 4 + 1, col, Math.min(64, ctx.texPx || 64))) : null;
  if (!t) { const c = ctx.add(new THREE.ConeGeometry(h * 0.3, h, 5), col, 0, h / 2, 0, g); c.userData.ndSkip = true; return { g }; }
  t.wrapS = t.wrapT = THREE.ClampToEdgeWrapping;
  const m = ctx.toon('#ffffff', { map: t, alphaTest: 0.5, side: THREE.DoubleSide });
  for (const a of [0, Math.PI / 2]) {
    const me = ctx.add(new THREE.PlaneGeometry(h * 1.2, h), m, 0, h / 2, 0, g); me.rotation.y = yaw + a; me.castShadow = false; me.userData.ndSkip = true;
  }
  return { g };
}
/** Hòn đá low-poly: cầu ít đỉnh, đỉnh lệch tất định theo vị trí (pháp tuyến mượt cho Gouraud). */
export function rock(ctx, { parent = ctx.world, x = 0, y = 0, z = 0, r = 0.12, color = null, seed = 3 } = {}) {
  const { THREE } = ctx, g = ctx.group(parent, x, y, z);
  const geo = new THREE.SphereGeometry(r, 7, 5), p = geo.attributes.position;
  for (let i = 0; i < p.count; i++) {
    const vx = p.getX(i), vy = p.getY(i), vz = p.getZ(i), k = 0.78 + 0.4 * hsh(Math.round(vx * 997) + Math.round(vy * 557) * 3 + Math.round(vz * 331) * 7, seed);
    p.setXYZ(i, vx * k, vy * k * 0.7, vz * k);
  }
  geo.computeVertexNormals();
  ctx.add(geo, color || setCol(ctx, null, 'rock'), 0, r * 0.35, 0, g);
  return { g };
}
/** Cây kiến trúc tối giản: thân thuôn + 3 tầng tán hình nón chuyển sắc trầm theo độ cao (thay cho cầu tròn kiểu kẹo mút). */
export function tree(ctx, { parent = ctx.world, x = 0, y = 0, z = 0, h = 1.4, color = null } = {}) {
  const { THREE } = ctx, g = ctx.group(parent, x, y, z), lc = color ? (ctx.C ? ctx.C(color) : color) : setCol(ctx, null, 'leaf');
  ctx.add(new THREE.CylinderGeometry(h * 0.024, h * 0.044, h * 0.36, 8), setCol(ctx, null, 'trunk'), 0, h * 0.18, 0, g);
  [[0.21, 0.36, 0.42, -14], [0.165, 0.34, 0.62, -4], [0.115, 0.3, 0.81, 8]].forEach(([r, th, yy, dl], idx) => {
    const cHex = /^#[0-9a-fA-F]{6}/.test(lc) ? shadeHexP(lc, dl) : lc;
    const tier = ctx.add(new THREE.ConeGeometry(h * r, h * th, 8), cHex, 0, yy * h, 0, g);
    tier.rotation.y = idx * 0.4;
  });
  return { g };
}
export function bush(ctx, { parent = ctx.world, x = 0, y = 0, z = 0, r = 0.22, color = null } = {}) {
  const { THREE } = ctx, g = ctx.group(parent, x, y, z), lc = color ? (ctx.C ? ctx.C(color) : color) : setCol(ctx, null, 'leaf');
  const dark = /^#[0-9a-fA-F]{6}/.test(lc) ? shadeHexP(lc, -12) : lc;
  [[0, 0.42, 0, 1.0, lc], [-0.62, 0.32, 0.12, 0.72, dark], [0.58, 0.3, -0.1, 0.76, dark]].forEach(([dx, yy, dz, k, cHex]) => {
    ctx.add(new THREE.SphereGeometry(r * k, 8, 6), cHex, dx * r, yy * r, dz * r, g).scale.set(1.1, 0.72, 1.05);
  });
  return { g };
}

/** Đĩa mặt đất toạ độ cực (vành lệch tất định) — UV phẳng theo x,z; trả về điểm vành để nối vách. */
function polarDisc(THREE, r, rings, segs, seed, rep) {
  const pos = [], uv = [], idx = [], rim = [];
  pos.push(0, 0, 0); uv.push(0.5 * rep, 0.5 * rep);
  for (let j = 1; j <= rings; j++) for (let i = 0; i < segs; i++) {
    const a = i / segs * Math.PI * 2, jit = 1 + (j === rings ? 0.16 : 0.08 * j / rings) * (hsh(i, seed) - 0.5), rr = r * j / rings * jit;
    const x = Math.cos(a) * rr, z = Math.sin(a) * rr, y = -0.06 * r * sstep(0.62, 1, j / rings);
    pos.push(x, y, z); uv.push((x / (2 * r) + 0.5) * rep, (0.5 - z / (2 * r)) * rep);
    if (j === rings) rim.push([x, y, z]);
  }
  for (let i = 0; i < segs; i++) idx.push(0, 1 + ((i + 1) % segs), 1 + i);
  for (let j = 1; j < rings; j++) for (let i = 0; i < segs; i++) {
    const a = 1 + (j - 1) * segs + i, b = 1 + (j - 1) * segs + (i + 1) % segs, c = 1 + j * segs + i, d = 1 + j * segs + (i + 1) % segs;
    idx.push(a, b, c, b, d, c);
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  geo.setIndex(idx); geo.computeVertexNormals();
  return { geo, rim };
}
/** Vách đảo: từ vành đĩa xuống đáy (đá/đất), tối dần xuống dưới. */
function cliff(THREE, rim, depth, seed) {
  const pos = [], uv = [], idx = [], n = rim.length, rows = 4;
  for (let k = 0; k <= rows; k++) {
    const t = k / rows;
    rim.forEach(([x, y, z], i) => {
      const s = 1 - 0.62 * Math.pow(t, 0.85) * (0.85 + 0.3 * hsh(i + k * 31, seed)), yy = y - t * depth * (0.8 + 0.4 * hsh(i * 3 + k, seed + 1));
      pos.push(x * s, yy, z * s); uv.push(i / n * 6, t * 1.5);
    });
  }
  for (let k = 0; k < rows; k++) for (let i = 0; i < n; i++) {
    const a = k * n + i, b = k * n + (i + 1) % n, c = (k + 1) * n + i, d = (k + 1) * n + (i + 1) % n;
    idx.push(a, c, b, b, c, d);
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  geo.setIndex(idx); geo.computeVertexNormals();
  return geo;
}

/** Nón ánh sáng sân khấu volumetric mềm (kiểu Fern / Blender Cycles): mép mềm theo Fresnel, không ảnh hưởng Box3 hay nét ink. */
export function volumetricSpotlight(ctx, { parent = ctx.world, x = 0, y = 0, z = 0, rTop = 0.28, rBot = 1.9, h = 4.6, color = null, opacity = 0.085, pool = true } = {}) {
  const { THREE } = ctx, g = ctx.group(parent, x, y, z);
  g.userData.noFrame = true; g.userData.ndSkip = true;
  const baseCol = new THREE.Color('#E6EEFA');
  const accRaw = ctx.C ? ctx.C('accent') : '#F5D547';
  const col = color ? new THREE.Color(ctx.C ? ctx.C(color) : color)
    : (/^#[0-9a-fA-F]{6}$/.test(String(accRaw)) ? baseCol.clone().lerp(new THREE.Color(accRaw), 0.18) : baseCol);
  const op = Math.max(0.02, Math.min(0.22, Number(opacity) || 0.085));
  const coneGeo = new THREE.CylinderGeometry(rTop, rBot, h, 36, 1, true);
  const coneMat = new THREE.ShaderMaterial({
    uniforms: { uColor: { value: col }, uOpacity: { value: op } },
    vertexShader: `varying vec2 vUv; varying vec3 vN; varying vec3 vV;
      void main(){ vUv = uv; vec4 mv = modelViewMatrix * vec4(position, 1.); vN = normalize(normalMatrix * normal); vV = normalize(-mv.xyz); gl_Position = projectionMatrix * mv; }`,
    fragmentShader: `uniform vec3 uColor; uniform float uOpacity; varying vec2 vUv; varying vec3 vN; varying vec3 vV;
      void main(){
        float ndv = abs(dot(normalize(vN), normalize(vV)));
        float radial = pow(ndv, 1.75);
        float vert = smoothstep(0.0, 0.18, vUv.y) * smoothstep(1.0, 0.84, vUv.y) * (0.28 + 0.72 * pow(vUv.y, 0.8));
        float a = radial * vert * uOpacity;
        gl_FragColor = vec4(uColor * a, a);
      }`,
    transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, fog: false, side: THREE.FrontSide,
  });
  const cone = new THREE.Mesh(coneGeo, coneMat);
  cone.position.set(0, h / 2 + 0.02, 0);
  cone.castShadow = false; cone.receiveShadow = false; cone.renderOrder = 4;
  cone.userData.noFrame = true; cone.userData.ndSkip = true;
  g.add(cone);
  if (pool) {
    const poolGeo = new THREE.CircleGeometry(rBot * 0.92, 40);
    poolGeo.rotateX(-Math.PI / 2);
    const poolMat = new THREE.ShaderMaterial({
      uniforms: { uColor: { value: col }, uOpacity: { value: op * 0.75 } },
      vertexShader: `varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }`,
      fragmentShader: `uniform vec3 uColor; uniform float uOpacity; varying vec2 vUv;
        void main(){ float d = length(vUv * 2. - 1.); float k = exp(-d * d * 3.2) * smoothstep(1., 0.15, d); float a = k * uOpacity; gl_FragColor = vec4(uColor * a, a); }`,
      transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, fog: false,
    });
    const pl = new THREE.Mesh(poolGeo, poolMat);
    pl.position.set(0, 0.009, 0);
    pl.castShadow = false; pl.receiveShadow = false; pl.renderOrder = 3;
    pl.userData.noFrame = true; pl.userData.ndSkip = true;
    g.add(pl);
  }
  return { g, cone };
}

/**
 * Dựng bối cảnh. name: black | meadow | tabletop | street | track | stadium | diorama | gym | bedroom (lab dựng ở stage như cũ).
 * ext = {cx, cz, sx, sz}: tâm + cỡ vùng đặt prop (stage đo) để bối cảnh tự vừa. o = set_opts.
 * → {root, base, frame (gợi ý góc máy), table?}
 */
export function setScene(ctx, name, o = {}, ext = { cx: 0, cz: 0, sx: 1, sz: 1 }) {
  const { THREE } = ctx, root = ctx.group(ctx.world), seed = o.seed ?? 11;
  const tx = (painter, ...a) => (HAS_DOM && ctx.P && ctx.P[painter] ? ctx.P[painter](...a) : null);
  const px = Math.min(128, ctx.texPx || 128);
  const mapMat = (t, k, extra = {}) => ctx.toon(t ? '#ffffff' : setCol(ctx, o, k), { vertexColors: true, ...(t ? { map: t } : {}), ...extra });
  const isEditorial = ((ctx.job && ctx.job.world && ctx.job.world.character_style) || '') === 'editorial';
  const addSpotlight = (y0, rBot, h = 4.6, defOp = 0.085) => {
    const sp = o.spotlight;
    if (sp === false) return;
    const cfg = typeof sp === 'object' && sp !== null ? sp : {};
    volumetricSpotlight(ctx, {
      parent: root, x: cfg.x ?? 0, y: y0, z: cfg.z ?? 0,
      rTop: cfg.rTop ?? Math.max(0.22, rBot * 0.16), rBot: cfg.rBot ?? rBot, h: cfg.h ?? h,
      color: cfg.color ?? o.spotlight_color ?? null, opacity: cfg.opacity ?? defOp, pool: cfg.pool !== false,
    });
  };
  if (name === 'black') {
    if (o.spotlight === true || (typeof o.spotlight === 'object' && o.spotlight !== null) || (isEditorial && o.spotlight !== false)) {
      root.position.set(o.at ? o.at[0] : ext.cx, 0, o.at ? o.at[1] : ext.cz);
      const span = Math.max(1.2, ext.sx || 1, ext.sz || 1);
      addSpotlight(0, Math.min(2.6, Math.max(1.35, span * 0.72 + 0.75)), 4.8, 0.085);
    }
    return { root, base: 0 };
  }
  if (name === 'meadow') {
    const span = Math.max(ext.sx, ext.sz);
    const full = o.full === true || (ctx.job && ctx.job.world && ctx.job.world.darkmode_env === true);
    const r = o.r ?? (full ? Math.max(4.5, span * 1.2 + 2.5) : Math.max(0.8, Math.min(5, span * 0.5 + 0.4)));
    root.position.set(o.at ? o.at[0] : ext.cx, 0, o.at ? o.at[1] : ext.cz);
    const { geo, rim } = polarDisc(THREE, r, full ? 12 : 8, 36, seed, Math.max(1, Math.round(r / 0.55)));
    fadeGeo(ctx, geo, full
      ? (x, y, z) => 1 - 0.68 * sstep(0.55 * r, 1.0 * r, Math.hypot(x, z))
      : (x, y, z) => 1 - 0.93 * sstep(0.34 * r, 1.0 * r, Math.hypot(x, z)));
    setMesh(ctx, geo, mapMat(stex(ctx, tx('grass', seed, setCol(ctx, o, 'grass'), px)), 'grass'), root);
    if (!full) {
      const cg = fadeGeo(ctx, cliff(THREE, rim, r * 0.55, seed), (x, y) => 0.16 * Math.pow(Math.max(0, 1 + y / (r * 0.5)), 1.6));
      setMesh(ctx, cg, mapMat(stex(ctx, tx('dirt', seed + 1, setCol(ctx, o, 'dirt'), 64)), 'dirt'), root);
    }
    // rải cụm cỏ / hoa / đá (tất định), né vùng giữa nơi đặt prop
    const keep = Math.max(0.35, Math.min(r * 0.45, span * 0.42));
    const place = (i, s, rmin, rmax) => {
      const a = hsh(i, s) * Math.PI * 2, d = Math.sqrt(rmin * rmin + hsh(i, s + 1) * (rmax * rmax - rmin * rmin));
      return [Math.cos(a) * d, Math.sin(a) * d, d];
    };
    const nT = Math.round(o.grass ?? Math.min(full ? 95 : 70, 9 * r * r)), nF = Math.round(o.flowers ?? Math.min(36, 4 + 3 * r)), nR = Math.round(o.rocks ?? 4);
    for (let i = 0; i < nT; i++) { const [x, z, d] = place(i, seed + 2, keep * 0.6, r * 0.93); tuft(ctx, { parent: root, x, y: -0.06 * r * sstep(0.62 * r, r, d), z, h: 0.07 + 0.08 * hsh(i, seed + 3), seed: i, yaw: hsh(i, 9) * 3 }); }
    for (let i = 0; i < nF; i++) { const [x, z] = place(i, seed + 4, keep, r * 0.85); flower(ctx, { parent: root, x, z, h: 0.1 + 0.1 * hsh(i, seed + 5), color: o.colors && o.colors.flower ? o.colors.flower : null }); }
    for (let i = 0; i < nR; i++) { const [x, z] = place(i, seed + 6, keep * 1.2, r * 0.85); rock(ctx, { parent: root, x, z, r: 0.06 + 0.08 * hsh(i, seed + 7), seed: i }); }
    // đồi xa mờ dần: full (darkmode) thì đồi rõ hơn một chút và nối dài ra chân trời sương tối
    const nH = Math.round(o.hills ?? (full ? 5 : 3)), hc = setCol(ctx, o, 'hill');
    for (let i = 0; i < nH; i++) {
      const hw = 0.8 + r * (0.45 + 0.35 * hsh(i, seed + 8)), hh = 0.18 + r * (full ? 0.22 + 0.18 * hsh(i, seed + 9) : 0.14 + 0.16 * hsh(i, seed + 9));
      const hg = fadeGeo(ctx, new THREE.SphereGeometry(1, 12, 6, 0, Math.PI * 2, 0, Math.PI / 2), (x, y) => sstep(0.15, 1, y) * (full ? 0.68 : 0.42));
      const hx = (i - (nH - 1) / 2) * (hw * 1.15) + (hsh(i, seed) - 0.5) * r * 0.4;
      const hm = setMesh(ctx, hg, ctx.toon(hc, { vertexColors: true }), root, hx, -hh * 0.4, -(r * 0.9 + 2.2 + 1.8 * hsh(i, seed + 10)));
      hm.scale.set(hw, hh, hw * 0.5);
    }
    if (isEditorial || o.spotlight === true || (typeof o.spotlight === 'object' && o.spotlight !== null)) {
      addSpotlight(0, Math.min(2.6, Math.max(1.3, r * 0.55)), 4.6, 0.075);
    }
    return { root, base: 0, frame: { elev: full ? 10 : 9, margin: full ? 1.2 : 1.3 }, r };
  }
  if (name === 'tabletop') {
    const top = setBase('tabletop', o), w = o.w ?? Math.max(1.8, ext.sx + 1.0), d = o.d ?? Math.max(1.0, ext.sz + 0.7);
    root.position.set(o.at ? o.at[0] : ext.cx, 0, o.at ? o.at[1] : ext.cz);
    const kx = (x) => 1 - 0.8 * sstep(0.3 * w, 0.52 * w, Math.abs(x));
    const topG = new THREE.PlaneGeometry(w, d, 12, 6); topG.rotateX(-Math.PI / 2);
    fadeGeo(ctx, topG, (x, y, z) => kx(x) * (1 - 0.75 * sstep(0.05 * d, 0.5 * d, -z)));
    setMesh(ctx, topG, mapMat(stex(ctx, tx('planks', seed, setCol(ctx, o, 'wood'), px), Math.max(1, Math.round(w / 0.8)), Math.max(1, Math.round(d / 0.8))), 'wood'), root, 0, top, 0);
    const lip = fadeGeo(ctx, new THREE.BoxGeometry(w, 0.05, 0.05, 12, 1, 1), (x) => kx(x) * 0.8);
    setMesh(ctx, lip, ctx.toon(setCol(ctx, o, 'wood_dark'), { vertexColors: true }), root, 0, top - 0.025, d / 2 - 0.02);
    for (const s of [-1, 1]) {
      const lg = fadeGeo(ctx, new THREE.CylinderGeometry(0.035, 0.03, top, 6, 3), (x, y) => 0.55 * sstep(-top / 2, top / 2, y) * kx(s * (w / 2 - 0.12)));
      setMesh(ctx, lg, ctx.toon(setCol(ctx, o, 'wood_dark'), { vertexColors: true }), root, s * (w / 2 - 0.12), top / 2, d / 2 - 0.12);
    }
    if (o.wall !== false) {
      const full = o.full === true || (ctx.job && ctx.job.world && ctx.job.world.darkmode_env === true);
      const wh = o.wall_h ?? (full ? 2.4 : 1.9), wc = setCol(ctx, o, 'wall'), wallT = stex(ctx, tx('tilesFlat', seed, wc, shadeHexP(wc, -25), 64, 4), 3, 2);
      const wg = new THREE.PlaneGeometry(w * (full ? 1.9 : 1.5), wh, 12, 6);
      fadeGeo(ctx, wg, (x, y) => (1 - (full ? 0.55 : 1.0) * sstep(-0.1, wh / 2, y)) * (1 - (full ? 0.65 : 1.0) * sstep(0.25 * w, 0.75 * w, Math.abs(x))) * (full ? 0.88 : 0.75));
      setMesh(ctx, wg, mapMat(wallT, 'wall'), root, 0, top + wh / 2 - 0.45, -d / 2 - (o.wall_gap ?? 0.25));   // wall_gap: chừa chỗ tủ/kệ sau bàn (set_dressing)
      if (o.corner !== false) {
        const cg = new THREE.PlaneGeometry(d * 1.6, wh, 6, 6);
        fadeGeo(ctx, cg, (x, y) => (1 - (full ? 0.55 : 1.0) * sstep(-0.1, wh / 2, y)) * (1 - (full ? 0.65 : 1.0) * sstep(-0.1 * d, 0.7 * d, -x)) * (full ? 0.72 : 0.55));
        setMesh(ctx, cg, mapMat(wallT, 'wall'), root, -w * 0.62, top + wh / 2 - 0.45, -d * 0.25).rotation.y = Math.PI / 2;
      }
    }
    if (o.floor) {                                 // sàn phòng dưới bàn (set_dressing: tủ/kệ/tủ lạnh đứng trên sàn, không lơ lửng)
      // floor_front (m, mặc định 1.0): sàn trải về phía máy bao xa trước mép bàn — cảnh rộng story_film cần ~4 m, nếu không
      // đáy khung là mảng đen (reviewer tuần 27: "khối đen tiền cảnh").
      const ff = Number(o.floor_front ?? 1.0), fw = w * 2.2, fd = d + (o.wall_gap ?? 0.25) + 1.0 + ff;
      const flg = new THREE.PlaneGeometry(fw, fd, 12, 6); flg.rotateX(-Math.PI / 2);
      fadeGeo(ctx, flg, (x) => 1 - 0.7 * sstep(0.3 * fw, 0.5 * fw, Math.abs(x)));
      setMesh(ctx, flg, mapMat(stex(ctx, tx('planks', seed + 5, setCol(ctx, o, 'wood_dark'), px), Math.max(1, Math.round(fw / 0.9)), Math.max(1, Math.round(fd / 0.9))), 'wood_dark'),
        root, 0, 0.001, -fd / 2 + d / 2 + ff);
    }
    return { root, base: top, frame: { elev: 16 }, table: { w, d, x: root.position.x, z: root.position.z } };
  }
  if (name === 'street') {
    const W = o.w ?? Math.max(4, ext.sx + 3), D = o.d ?? Math.max(2.2, ext.sz + 1.6);
    root.position.set(o.at ? o.at[0] : ext.cx, 0, o.at ? o.at[1] : ext.cz);
    const kx = (x) => 1 - 0.85 * sstep(0.28 * W, 0.5 * W, Math.abs(x));
    const rg = new THREE.PlaneGeometry(W, D, 14, 6); rg.rotateX(-Math.PI / 2);
    fadeGeo(ctx, rg, (x, y, z) => kx(x) * (1 - 0.6 * sstep(0.1 * D, 0.5 * D, z)));
    setMesh(ctx, rg, mapMat(stex(ctx, tx('asphalt', seed, setCol(ctx, o, 'asphalt'), setCol(ctx, o, 'road_line'), px), Math.max(1, Math.round(W / 1.6)), 1), 'asphalt'), root);
    // `front` (m, tuỳ chọn): dải nền kéo về phía máy — cảnh story_film hạ bố cục cho phụ đề thì mép trước của đường lộ ra
    // thành mảng đen ở đáy khung (reviewer tuần 27). Tối dần tiếp từ mép đường, không có cạnh cứng.
    if (Number(o.front) > 0) {
      const fz = Number(o.front), ag = new THREE.PlaneGeometry(W, fz, 14, 4); ag.rotateX(-Math.PI / 2);
      fadeGeo(ctx, ag, (x, y, z) => kx(x) * 0.4 * (1 - 0.55 * sstep(-fz / 2, fz / 2, z)));
      setMesh(ctx, ag, mapMat(stex(ctx, tx('asphalt', seed + 7, setCol(ctx, o, 'asphalt'), setCol(ctx, o, 'asphalt'), px), Math.max(1, Math.round(W / 1.6)), 1), 'asphalt'), root, 0, -0.002, D / 2 + fz / 2);
    }
    const sw = 1.1, cc = setCol(ctx, o, 'curb'), tt = stex(ctx, tx('tilesFlat', seed + 1, cc, shadeHexP(cc, -30), 64, 4), Math.round(W / 0.6), 2);
    const sg = fadeGeo(ctx, new THREE.BoxGeometry(W, 0.12, sw, 14, 1, 2), (x) => kx(x) * 0.85);
    setMesh(ctx, sg, mapMat(tt, 'curb'), root, 0, 0.06, -D / 2 - sw / 2);
    const nB = Math.round(o.buildings ?? 4);
    let bx = -W / 2 + 0.1;
    for (let i = 0; i < nB && bx < W / 2 - 0.3; i++) {
      const bw = Math.min(W / 2 - bx, 1.2 + 0.9 * hsh(i, seed)), bh = 2.2 + 2.2 * hsh(i, seed + 1), bd = 1.2, cx = bx + bw / 2;
      const ft = stex(ctx, tx('facade', seed + i, setCol(ctx, o, i % 2 ? 'brick' : 'wall'), setCol(ctx, o, 'window'), setCol(ctx, o, 'window_lit'), 64), Math.max(1, Math.round(bw / 0.9)), Math.max(1, Math.round(bh / 1.0)));
      const bg = fadeGeo(ctx, new THREE.BoxGeometry(bw, bh, bd, 4, 6, 1), (x, y) => (1 - sstep(-0.1 * bh, 0.5 * bh, y)) * kx(cx + x) * 0.8);
      setMesh(ctx, bg, mapMat(ft, 'brick'), root, cx, bh / 2 + 0.12, -D / 2 - sw - bd / 2 - 0.02);
      bx += bw + 0.06;
    }
    if (o.lamp !== false) {
      const lx = (o.lamp_x ?? 0.32) * W;
      const pole = fadeGeo(ctx, new THREE.CylinderGeometry(0.03, 0.04, 2.4, 6, 3), (x, y) => 0.5 + 0.35 * sstep(-1.2, 1.2, y));
      setMesh(ctx, pole, ctx.toon('#5A6070', { vertexColors: true }), root, lx, 1.32, -D / 2 - 0.25, true);
      const bulb = ctx.add(new THREE.SphereGeometry(0.09, 8, 6), ctx.flat(setCol(ctx, o, 'lamp')), lx, 2.56, -D / 2 - 0.25, root); bulb.castShadow = false;
      ctx.glow(setCol(ctx, o, 'lamp'), 0.9, root, lx, 2.56, -D / 2 - 0.2, 0.55);
    }
    if (o.trees !== false) tree(ctx, { parent: root, x: -(o.tree_x ?? 0.3) * W, y: 0.12, z: -D / 2 - 0.55, h: 1.6 });
    return { root, base: 0, frame: { elev: 12 } };
  }
  if (name === 'gym' || name === 'bedroom') {      // vòng 22: phòng ĐÊM có chiều sâu (darkmode = buổi tối, không nền đen trơn)
    const isGym = name === 'gym', W = o.w ?? Math.max(5.2, ext.sx + 3.6), D = o.d ?? Math.max(3.2, ext.sz + 2.4), wh = o.wall_h ?? 3.2;
    root.position.set(o.at ? o.at[0] : ext.cx, 0, o.at ? o.at[1] : ext.cz);
    const kx = (x) => 1 - 0.7 * sstep(0.3 * W, 0.52 * W, Math.abs(x));
    const SC = (k) => (o.colors && o.colors[k] ? setCol(ctx, o, k) : SET_COL[k]);   // màu riêng của phòng đêm (không lấy màu style)
    const fc = SC(isGym ? 'rubber' : 'floor_wood');
    const fg = new THREE.PlaneGeometry(W, D, 16, 8); fg.rotateX(-Math.PI / 2);
    fadeGeo(ctx, fg, (x, y, z) => kx(x) * (1 - 0.45 * sstep(0.05 * D, 0.5 * D, z)));
    const ftex = isGym ? tx('tilesFlat', seed, fc, shadeHexP(fc, -16), 64, 4) : tx('planks', seed, fc, px);
    setMesh(ctx, fg, mapMat(stex(ctx, ftex, Math.max(1, Math.round(W / 0.9)), Math.max(1, Math.round(D / 0.9))), isGym ? 'rubber' : 'floor_wood'), root);
    const wc = setCol(ctx, o, 'wall'), wallT = stex(ctx, tx('tilesFlat', seed + 1, wc, shadeHexP(wc, -22), 64, 4), 4, 2);
    const wg = new THREE.PlaneGeometry(W * 1.25, wh, 14, 6);
    fadeGeo(ctx, wg, (x, y) => kx(x * 0.9) * (1 - 0.35 * sstep(0, wh / 2, y)) * 0.9);
    setMesh(ctx, wg, mapMat(wallT, 'wall'), root, 0, wh / 2, -D / 2);
    // cửa sổ: trời đêm + thành phố sáng đèn (gym) hoặc trăng + sao (phòng ngủ), khung tối, ánh trăng hắt xuống sàn
    const wins = isGym ? [-W * 0.3, 0, W * 0.3] : [W * 0.18];
    const ww = isGym ? 1.15 : 1.3, whh = isGym ? 1.5 : 1.6, wy = isGym ? 1.75 : 1.65;
    for (const [i, wx] of wins.entries()) {
      const sky = ctx.add(new THREE.PlaneGeometry(ww, whh), ctx.flat(SC('night_sky')), wx, wy, -D / 2 + 0.01, root); sky.castShadow = false;
      if (isGym) {
        const city = stex(ctx, tx('facade', seed + 10 + i, '#141a26', setCol(ctx, o, 'window'), setCol(ctx, o, 'window_lit'), 64), 3, 2);
        for (let b = 0; b < 4; b++) {
          const bw = ww / 4 * 0.9, bh = 0.35 + 0.75 * hsh(b + i * 7, seed);
          const bm = ctx.add(new THREE.PlaneGeometry(bw, bh), city ? ctx.flat('#ffffff', { map: city }) : ctx.flat('#141a26'), wx - ww / 2 + bw * (b + 0.55), wy - whh / 2 + bh / 2, -D / 2 + 0.02, root);
          bm.castShadow = false;
        }
      } else {
        const moon = ctx.add(new THREE.CircleGeometry(0.12, 24), ctx.flat(SC('moon')), wx + 0.32, wy + 0.42, -D / 2 + 0.02, root); moon.castShadow = false;
        ctx.glow(SC('moon'), 0.6, root, wx + 0.32, wy + 0.42, -D / 2 + 0.05, 0.5);
        for (let k = 0; k < 14; k++) { const st = ctx.add(new THREE.CircleGeometry(0.012, 6), ctx.flat('#ffffff'), wx - ww / 2 + ww * hsh(k, seed + 3), wy - whh / 2 + whh * hsh(k, seed + 4), -D / 2 + 0.02, root); st.castShadow = false; }
      }
      const fr = ctx.toon(shadeHexP(wc, -30), { vertexColors: false });
      for (const [fx, fy, fw, fh] of [[0, whh / 2, ww + 0.08, 0.06], [0, -whh / 2, ww + 0.08, 0.06], [-ww / 2, 0, 0.06, whh], [ww / 2, 0, 0.06, whh], [0, 0, 0.04, whh]]) {
        ctx.add(new THREE.BoxGeometry(fw, fh, 0.06), fr, wx + fx, wy + fy, -D / 2 + 0.04, root);
      }
    }
    if (isGym && o.equipment !== false) {          // giá squat (equipment:false = phòng lab gắng sức, không phải phòng tạ), giá tạ đơn, đĩa tạ dựng tường
      const mc = ctx.toon(SC('metal')), pc = ctx.toon(SC('plate'));
      const rx = -W * 0.36, rz = -D / 2 + 0.45;
      for (const dx of [-0.55, 0.55]) for (const dz of [-0.25, 0.25]) ctx.add(new THREE.BoxGeometry(0.07, 2.2, 0.07), mc, rx + dx, 1.1, rz + dz, root);
      for (const dz of [-0.25, 0.25]) ctx.add(new THREE.BoxGeometry(1.2, 0.07, 0.07), mc, rx, 2.2, rz + dz, root);
      const bar = ctx.add(new THREE.CylinderGeometry(0.025, 0.025, 2.0, 10), mc, rx, 1.45, rz - 0.3, root); bar.rotation.z = Math.PI / 2;
      for (const sx of [-0.85, 0.85]) { const pl = ctx.add(new THREE.CylinderGeometry(0.22, 0.22, 0.06, 24), pc, rx + sx, 1.45, rz - 0.3, root); pl.rotation.z = Math.PI / 2; }
      const dx0 = W * 0.22;
      ctx.add(new THREE.BoxGeometry(1.5, 0.05, 0.4), mc, dx0, 0.55, -D / 2 + 0.4, root);
      ctx.add(new THREE.BoxGeometry(1.5, 0.05, 0.4), mc, dx0, 0.95, -D / 2 + 0.4, root);
      for (let k = 0; k < 6; k++) for (const yy of [0.62, 1.02]) {
        const db = ctx.add(new THREE.CylinderGeometry(0.02, 0.02, 0.3, 8), mc, dx0 - 0.6 + k * 0.24, yy, -D / 2 + 0.4, root); db.rotation.x = Math.PI / 2;
        for (const e of [-0.13, 0.13]) { const hd = ctx.add(new THREE.CylinderGeometry(0.06, 0.06, 0.05, 8), pc, dx0 - 0.6 + k * 0.24, yy, -D / 2 + 0.4 + e, root); hd.rotation.x = Math.PI / 2; }
      }
      for (const [k, wx] of [[0, W * 0.42], [1, W * 0.45]]) { const pl = ctx.add(new THREE.CylinderGeometry(0.28 - k * 0.06, 0.28 - k * 0.06, 0.05, 24), pc, wx, 0.3 - k * 0.06, -D / 2 + 0.12 + k * 0.06, root); pl.rotation.x = Math.PI / 2 - 0.12; }
    } else if (!isGym) {                           // tủ đầu giường + đèn ngủ ấm
      const wd = ctx.toon(setCol(ctx, o, 'wood_dark'));
      ctx.add(new THREE.BoxGeometry(0.5, 0.55, 0.4), wd, -W * 0.32, 0.275, -D / 2 + 0.35, root);
      ctx.add(new THREE.CylinderGeometry(0.03, 0.05, 0.35, 8), wd, -W * 0.32, 0.72, -D / 2 + 0.35, root);
      ctx.add(new THREE.CylinderGeometry(0.1, 0.16, 0.16, 12, 1, true), ctx.flat(setCol(ctx, o, 'lamp')), -W * 0.32, 0.95, -D / 2 + 0.35, root);
      ctx.glow(setCol(ctx, o, 'lamp'), 0.9, root, -W * 0.32, 0.95, -D / 2 + 0.4, 0.8);
    }
    if (o.lamps !== false) {                       // đèn treo + cột sáng thể tích (vũng sáng trên sàn)
      for (const lx of isGym ? [-W * 0.18, W * 0.18] : []) {
        ctx.add(new THREE.CylinderGeometry(0.008, 0.008, 1.0, 4), ctx.toon('#30343c'), lx, wh - 0.5, 0, root);
        ctx.add(new THREE.ConeGeometry(0.2, 0.18, 16, 1, true), ctx.toon('#2a2e36'), lx, wh - 1.05, 0, root);
        ctx.glow(setCol(ctx, o, 'lamp'), 0.9, root, lx, wh - 1.12, 0, 0.45);
        volumetricSpotlight(ctx, { parent: root, x: lx, y: 0, z: 0, rTop: 0.18, rBot: 1.1, h: wh - 1.12, color: setCol(ctx, o, 'lamp'), opacity: 0.07, pool: true });
      }
      if (!isGym) volumetricSpotlight(ctx, { parent: root, x: W * 0.18, y: 0, z: -D / 2 + 0.9, rTop: 0.5, rBot: 1.3, h: 2.2, color: SC('moon'), opacity: 0.05, pool: true });
    }
    return { root, base: 0, frame: { elev: 10, margin: 1.2 } };
  }
  if (name === 'track' || name === 'stadium') {
    const isStad = name === 'stadium';
    const W = o.w ?? Math.max(isStad ? 7.2 : 5.8, ext.sx + 3.4);
    const D = o.d ?? Math.max(isStad ? 2.6 : 2.1, ext.sz + 1.1);
    const inD = isStad ? 3.2 : 2.2;
    const totalD = D + inD + 0.9;
    root.position.set(o.at ? o.at[0] : ext.cx, 0, o.at ? o.at[1] : ext.cz);
    const kx = (x) => 1 - 0.92 * sstep(0.32 * W, 0.50 * W, Math.abs(x));
    const kf = (z) => 1 - 0.72 * sstep(0.28 * D, 0.52 * D, z);
    // bệ diorama dày (cạnh cắt đá/bê tông tối — mép tan sâu vào sân khấu tối dark-mode)
    const slabH = 0.28;
    const baseG = fadeGeo(ctx, new THREE.BoxGeometry(W + 0.2, slabH, totalD, 14, 2, 6), (x, y) => kx(x) * (0.08 + 0.84 * sstep(-slabH / 2, slabH / 2, y)));
    setMesh(ctx, baseG, ctx.toon(setCol(ctx, o, 'stadium_base'), { vertexColors: true }), root, 0, -slabH / 2 - 0.002, -inD / 2 + 0.15);
    // mặt đường chạy tartan cao su terracotta (4 làn + vạch trắng, tối dần mượt về 2 đầu)
    const lanes = Math.max(2, Math.round(o.lanes ?? 4));
    const tTex = stex(ctx, tx('tartanTrack', seed, setCol(ctx, o, 'tartan'), setCol(ctx, o, 'track_line'), 256, lanes), Math.max(1, Math.round(W / 2.2)), 1);
    const trackG = new THREE.PlaneGeometry(W, D, 18, 6); trackG.rotateX(-Math.PI / 2);
    fadeGeo(ctx, trackG, (x, y, z) => kx(x) * kf(z));
    setMesh(ctx, trackG, mapMat(tTex, 'tartan'), root, 0, 0.003, 0);
    if (Number(o.front) > 0) {                       // `front`: như set street — nền kéo về phía máy, tối dần
      const fz = Number(o.front), ag = new THREE.PlaneGeometry(W, fz, 18, 4); ag.rotateX(-Math.PI / 2);
      fadeGeo(ctx, ag, (x, y, z) => kx(x) * 0.28 * (1 - 0.55 * sstep(-fz / 2, fz / 2, z)));
      setMesh(ctx, ag, mapMat(tTex, 'tartan'), root, 0, 0.001, D / 2 + fz / 2);
    }
    // vạch xuất phát / về đích ô cờ (checkered finish line) + dải viền tinh tế
    if (o.finish !== false) {
      const fx = o.finish_x ?? (W * 0.22);
      const cTex = stex(ctx, tx('checkeredStrip', 128, 8), 1, 2);
      const fg = new THREE.PlaneGeometry(0.26, D * 0.98); fg.rotateX(-Math.PI / 2);
      setMesh(ctx, fg, ctx.toon('#ffffff', { map: cTex }), root, fx, 0.007, 0);
      const fline = new THREE.PlaneGeometry(0.025, D * 0.98); fline.rotateX(-Math.PI / 2);
      const fm = setMesh(ctx, fline, ctx.flat('accent', { transparent: true, opacity: 0.45 }), root, fx - 0.145, 0.008, 0);
      fm.userData.noFrame = true;
    }
    // gờ trắng phân cách sân cỏ (inner raised curb) + mép ngoài
    for (const cz of [-D / 2 - 0.04, D / 2 + 0.04]) {
      const cg = fadeGeo(ctx, new THREE.BoxGeometry(W, 0.075, 0.08, 12, 1, 1), (x) => kx(x) * 0.88);
      setMesh(ctx, cg, ctx.toon(setCol(ctx, o, 'track_line'), { vertexColors: true }), root, 0, 0.037, cz);
    }
    // viền sáng chân trời tinh tế dọc gờ sau đường chạy (rim edge polish)
    const rimStripG = fadeGeo(ctx, new THREE.BoxGeometry(W * 0.94, 0.016, 0.022, 14, 1, 1), (x) => kx(x));
    const rimStripM = setMesh(ctx, rimStripG, new THREE.MeshBasicMaterial({ color: ctx.C ? ctx.C('accent') : '#F5D547', vertexColors: true, transparent: true, opacity: 0.28, depthWrite: false }), root, 0, 0.08, -D / 2 - 0.04);
    rimStripM.userData.noFrame = true;
    // sân cỏ infield cắt sọc xanh đậm phía sau đường chạy (tan sâu vào tối ở đường chân trời)
    const infTex = stex(ctx, tx('stadiumGrass', seed + 1, setCol(ctx, o, 'infield'), 256, 6), Math.max(2, Math.round(W / 2.0)), 1);
    const infG = new THREE.PlaneGeometry(W, inD, 14, 6); infG.rotateX(-Math.PI / 2);
    fadeGeo(ctx, infG, (x, y, z) => kx(x) * (1 - 0.82 * sstep(0.05 * inD, 0.5 * inD, -z)));
    setMesh(ctx, infG, mapMat(infTex, 'infield'), root, 0, 0.002, -D / 2 - 0.08 - inD / 2);
    // cọc tiêu / cột mốc khoảng cách (marker cones) dọc mép đường chạy
    if (o.cones !== false) {
      const cc = setCol(ctx, o, 'cone');
      for (const cx of [-W * 0.3, 0, W * 0.3]) {
        const cone = ctx.add(new THREE.ConeGeometry(0.055, 0.16, 8), cc, cx, 0.08, -D / 2 - 0.18, root);
        cone.castShadow = true;
        ctx.add(new THREE.BoxGeometry(0.13, 0.02, 0.13), '#222630', cx, 0.01, -D / 2 - 0.18, root);
      }
    }
    // khán đài bậc thang tối giản (stadium bleachers) phía xa mờ dần vào tối
    if (o.stands !== false) {
      const sc = setCol(ctx, o, 'stand'), z0 = -D / 2 - inD + 0.15;
      for (let t = 0; t < 4; t++) {
        const tw = W * (0.94 - t * 0.03), th = 0.22 + t * 0.2, tz = z0 - t * 0.36;
        const sg = fadeGeo(ctx, new THREE.BoxGeometry(tw, th, 0.34, 10, 1, 1), (x) => kx(x) * (0.68 - t * 0.15));
        setMesh(ctx, sg, ctx.toon(sc, { vertexColors: true }), root, 0, th / 2, tz);
        // dải ghế mảnh nổi khối
        const rg = fadeGeo(ctx, new THREE.BoxGeometry(tw * 0.96, 0.03, 0.08, 8, 1, 1), (x) => kx(x) * (0.58 - t * 0.12));
        setMesh(ctx, rg, ctx.toon(t === 1 ? 'accent' : '#4E586C', { vertexColors: true }), root, 0, th + 0.015, tz + 0.08);
      }
    }
    // 2 trụ đèn pha sân vận động (floodlight towers) tạo ánh sáng chiều sâu sân khấu đêm
    if (o.lights !== false) {
      const zL = -D / 2 - inD - 0.6;
      for (const sx of [-1, 1]) {
        const lx = sx * W * 0.34;
        const pole = fadeGeo(ctx, new THREE.CylinderGeometry(0.036, 0.052, 3.0, 6, 4), (x, y) => 0.22 + 0.55 * sstep(-1.5, 1.5, y));
        setMesh(ctx, pole, ctx.toon('#2D3442', { vertexColors: true }), root, lx, 1.5, zL);
        const head = ctx.add(new THREE.BoxGeometry(0.56, 0.22, 0.12), '#1E232E', lx, 3.05, zL + 0.05, root);
        head.rotation.x = 0.35; head.castShadow = false;
        const bulb = ctx.add(new THREE.PlaneGeometry(0.48, 0.16), ctx.flat(setCol(ctx, o, 'lamp')), lx, 3.03, zL + 0.12, root);
        bulb.rotation.x = 0.35; bulb.castShadow = false;
        ctx.glow(setCol(ctx, o, 'lamp'), 1.35, root, lx, 3.0, zL + 0.16, 0.38);
      }
    }
    if (isEditorial || o.spotlight !== false) {
      addSpotlight(0, Math.min(2.4, Math.max(1.5, D * 0.82)), 4.8, 0.085);
    }
    return { root, base: 0, frame: { elev: 17, azim: 26, margin: 1.14, push: 0.06, orbit: 5, headroom: 0.2 } };
  }
  if (name === 'diorama') {
    // Tiny Diorama trưởng thành dark-mode: đảo đất đá phiến cắt vát, đường mòn trầm, cây thông kiến trúc, viền tối mềm + rim sắc
    const W = o.w ?? Math.max(4.4, ext.sx + 2.4), D = o.d ?? Math.max(3.2, ext.sz + 1.8), H = 0.48;
    root.position.set(o.at ? o.at[0] : ext.cx, 0, o.at ? o.at[1] : ext.cz);
    const edgeFade = (x, z) => 1 - 0.68 * Math.max(sstep(0.32 * W, 0.52 * W, Math.abs(x)), sstep(0.32 * D, 0.52 * D, Math.abs(z)));
    // khối đất cắt vát (cut soil-and-rock bevel slab) tan sâu vào khoảng tối bên dưới
    const soilT = stex(ctx, tx('dirt', seed + 1, setCol(ctx, o, 'dirt'), 64), 3, 1);
    const slabG = fadeGeo(ctx, new THREE.BoxGeometry(W, H, D, 10, 3, 8), (x, y, z) => (0.06 + 0.86 * sstep(-H / 2, H / 2, y)) * (0.45 + 0.55 * edgeFade(x, z)));
    setMesh(ctx, slabG, mapMat(soilT, 'dirt'), root, 0, -H / 2 - 0.02, 0, true);
    // lớp cỏ rêu đêm phủ trên mặt (có viền tối mềm hòa mượt vào không gian dark-mode)
    const grT = stex(ctx, tx('grass', seed, setCol(ctx, o, 'grass'), px), Math.max(2, Math.round(W / 1.5)), Math.max(2, Math.round(D / 1.5)));
    const topG = new THREE.BoxGeometry(W + 0.06, 0.09, D + 0.06, 12, 1, 10);
    fadeGeo(ctx, topG, (x, y, z) => 0.95 * edgeFade(x, z));
    setMesh(ctx, topG, mapMat(grT, 'grass'), root, 0, -0.02, 0, true);
    // đường viền rim kiến trúc siêu mảnh quanh mép trên diorama (studio edge polish)
    const rimMat = new THREE.MeshBasicMaterial({ color: ctx.C ? ctx.C('accent') : '#F5D547', vertexColors: true, transparent: true, opacity: 0.24, depthWrite: false });
    for (const sz of [-1, 1]) {
      const rg = fadeGeo(ctx, new THREE.BoxGeometry(W + 0.07, 0.014, 0.018, 12, 1, 1), (x) => 1 - 0.85 * sstep(0.3 * W, 0.52 * W, Math.abs(x)));
      const rm = setMesh(ctx, rg, rimMat, root, 0, 0.028, sz * (D / 2 + 0.032));
      rm.userData.noFrame = true;
    }
    // lối chạy đất nén băng ngang qua giữa đảo (trail)
    if (o.trail !== false) {
      const trG = new THREE.PlaneGeometry(W * 0.98, Math.min(1.1, D * 0.36), 14, 2); trG.rotateX(-Math.PI / 2);
      const trT = stex(ctx, tx('dirt', seed + 3, setCol(ctx, o, 'trail'), 64), 4, 1);
      fadeGeo(ctx, trG, (x) => 0.92 * (1 - 0.72 * sstep(0.32 * W, 0.5 * W, Math.abs(x))));
      setMesh(ctx, trG, mapMat(trT, 'trail'), root, 0, 0.028, 0.15);
    }
    // rải cây + bụi + đá xung quanh mép đảo (tránh vùng chạy giữa)
    const nTr = Math.round(o.trees ?? 4);
    for (let i = 0; i < nTr; i++) {
      const tx0 = (-0.4 + 0.8 * (i / Math.max(1, nTr - 1))) * W + (hsh(i, seed) - 0.5) * 0.35;
      const tz0 = -D * 0.34 - hsh(i, seed + 2) * 0.12 * D;
      tree(ctx, { parent: root, x: tx0, y: 0.02, z: tz0, h: 0.95 + 0.45 * hsh(i, seed + 4) });
    }
    for (let i = 0; i < 6; i++) {
      const bx = (hsh(i, seed + 10) - 0.5) * W * 0.85, bz = (i % 2 ? -1 : 1) * (D * 0.35 + hsh(i, seed + 11) * 0.08 * D);
      bush(ctx, { parent: root, x: bx, y: 0.02, z: bz, r: 0.16 + 0.08 * hsh(i, seed + 12) });
    }
    for (let i = 0; i < 5; i++) {
      const rx = (hsh(i, seed + 20) - 0.5) * W * 0.8, rz = (i % 2 ? 0.36 : -0.3) * D;
      rock(ctx, { parent: root, x: rx, y: 0.02, z: rz, r: 0.09 + 0.06 * hsh(i, seed + 21), seed: i + 1 });
    }
    if (isEditorial || o.spotlight !== false) {
      addSpotlight(0.025, Math.min(2.3, Math.max(1.4, Math.min(W, D) * 0.58)), 4.6, 0.085);
    }
    return { root, base: 0.025, frame: { elev: 24, azim: 32, margin: 1.15, push: 0.07, orbit: 7, headroom: 0.2 } };
  }
  return { root, base: 0 };
}
