// Engine code-shot cho kênh "forward." — port engine/main.js của cartoon-short-kit (toon material, ink pass theo
// normal/depth, DOF, grade, flash) sang SÂN KHẤU ĐEN: không sky/hills, nền #000, fog đen, màu ink + viền rim theo
// style (styles/*.json → world), palette lấy từ style. Cảnh (engines/three/scenes/*.js) là hàm thuần theo frame.
// Hợp đồng với vidlib/coderender.py: ?job=<url job.json> → window.ready, window.renderFrame(f), window.meta.
import * as THREE from '../../vendor/three/three.module.js';
import * as MO from '../../lib/motion/motion.js';
import * as P from './paint.js';
import * as CAST from './cast.js';
import * as PROPS from './props.js';
import { getMaterial } from './materials.js';
import { needsPhysics, loadRapier } from './physics.js';
import { makeOverlay2D, make3DPost2D } from './hybrid.js';
import { makePlatePass } from './looks/plate.js';
import { applyFilmDayLook } from './looks/film_day.js';
import * as PTX from './pathtrace.js';
import {
  NON_HERO_TYPES,
  pickHeroProp,
  isCharacterProp,
  isThinDecorativeBox,
  projectBoxNDC,
  includeOverlaysInNDC,
} from './frame_fill.js';

window.stage = 'job';
const qs = new URLSearchParams(location.search);
const JOB = await (await fetch(qs.get('job'), { cache: 'no-store' })).json();
window.stage = 'fonts';
const ST = JOB.world;
const W = JOB.width || 1080, H = JOB.height || 1920;
await Promise.all((JOB.fonts || []).map(async (f) => {
  const ff = new FontFace(f.family, `url(${f.url})`); await ff.load(); document.fonts.add(ff);
}));

// vòng 25: font chữ ánh sáng (nhãn/thước) — luôn nạp, rẻ
try { const lf = new FontFace('LabelMono', 'url(/assets/fonts/RobotoMono-Variable.ttf)'); await lf.load(); document.fonts.add(lf); } catch (e) { /* thiếu font → dùng font style */ }
window.stage = 'gl';
const canvas = document.getElementById('c');
// Z4 siêu mẫu: bộ đệm to SS lần, còn `res` của mọi shader vẫn là W×H nên cỡ nét mực/DOF tính theo khung xuất không đổi
const SS = Math.max(1, Number(JOB.supersample) || 1), RW = Math.round(W * SS), RH = Math.round(H * SS);
canvas.width = RW; canvas.height = RH;
const renderer = new THREE.WebGLRenderer({ canvas, antialias: false, preserveDrawingBuffer: true });
renderer.setPixelRatio(1); renderer.setSize(RW, RH, false);
renderer.localClippingEnabled = true;
renderer.shadowMap.enabled = ST.shadows !== false; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.NoToneMapping;

const scene = new THREE.Scene();
// PHẦN W2: preset camera trực giao `iso_diorama` (OrthographicCamera góc isometric + cutaway tường trước)
const ISO_DIORAMA = Boolean(
  JOB.params && (
    JOB.params.iso_diorama
    || JOB.params.camera_preset === 'iso_diorama'
    || (JOB.params.camera && JOB.params.camera.preset === 'iso_diorama')
  ),
);
const ISO_CFG = ISO_DIORAMA
  ? (typeof JOB.params.iso_diorama === 'object' ? JOB.params.iso_diorama : {})
  : null;
const camera = ISO_DIORAMA
  ? (() => {
    const halfH = Number(ISO_CFG.half_h || 3.2), halfW = halfH * (W / H);
    const oc = new THREE.OrthographicCamera(-halfW, halfW, halfH, -halfH, -80, 240);
    oc.fov = 38;
    return oc;
  })()
  : new THREE.PerspectiveCamera(40, W / H, 0.05, 400);
const rx = (a) => a * Math.PI / 180;
const ACCENT_ON = !JOB.params || JOB.params.accent_on !== false;
const C = (k) => {
  if (!ACCENT_ON && (k === 'accent' || k === 'hot' || k === 'a')) return '#C8CED8';
  return (ST.colors && ST.colors[k]) || k;
};

// ---------- look 3D (styles/<id>.json → world.look3d): chất liệu + hậu kỳ cho CẢ cảnh ----------
// Chuỗi ("clay") hoặc object ({"kind": "clay", "rough": 0.8, "bloom": 0.3, …}) ghi đè từng tham số của preset.
// mat: toon | standard | physical | lambert | wire | xray · env: cường độ env map studio (0 = tắt) · facet: số cạnh tối đa
// của khối tròn (low-poly) · tm: tone map ACES · bloom/bloom_th · grain · ink_px: ghi đè độ dày nét (0 = không nét).
const LOOK3D = {
  toon: { mat: 'toon' },
  clay: { mat: 'standard', rough: 0.82, metal: 0.04, env: 0.72, bump: 0.012, tm: 1, exposure: 1.06, bloom: 0.14, bloom_th: 0.72, grain: 0.03 },
  plastic: { mat: 'physical', rough: 0.3, metal: 0, clearcoat: 1, coat_rough: 0.08, env: 1.0, tm: 1, exposure: 1.0, bloom: 0.18 },
  glass: { mat: 'physical', rough: 0.06, metal: 0, transmission: 0.5, thickness: 0.6, ior: 1.5, env: 2.4, glow: 0.14, clearcoat: 1,
    coat_rough: 0.04, tm: 1, exposure: 1.15, bloom: 0.3, bloom_th: 0.45, ink_px: 1.2 },
  chrome: { mat: 'standard', rough: 0.24, metal: 1, env: 2.6, env_wide: 1.9, glow: 0.04, tm: 1, exposure: 1.2, bloom: 0.25, ink_px: 0 },
  lowpoly: { mat: 'standard', rough: 0.78, metal: 0, env: 0.35, facet: 7, tm: 1, ink_px: 1.6 },
  paper: { mat: 'lambert', facet: 6, tm: 1, grain: 0.05, ink_px: 1.2 },
  holo: { mat: 'wire', facet: 10, opacity: 0.9, shadows: false, bloom: 0.55, bloom_th: 0.15, grain: 0.04, ink_px: 0 },
  xray: { mat: 'xray', power: 2.2, base: 0.06, shadows: false, bloom: 0.45, bloom_th: 0.1, grain: 0.03, ink_px: 0 },
  // thời 90 — retro90 (kiểu N64) · psx (kiểu PS1): mat 'gouraud' = ánh sáng tính ở ĐỈNH rồi nội suy màu (khối ít đỉnh,
  // pháp tuyến mượt), không viền, không shadow map (blob = bóng tròn dưới vật). Texture vẽ bằng code tex_px px, lọc
  // filter: bilinear | nearest. Hậu kỳ: render nội bộ 1/res_div → lượng tử color_bits bit/kênh + Bayer 4×4 dither →
  // phóng lại upscale: bilinear (+ vi_blur) | nearest. wobble = snap đỉnh theo lưới màn hình thấp (px), affine 0..1 = méo
  // texture không phối cảnh, wrap = sáng quấn mềm, spec/shine = bóng theo đỉnh, ambient = nhân đèn hemi, fog_near/fog_far
  // = sương theo đỉnh tan vào ĐEN, text_hd = chữ trong cảnh vẽ ở độ phân giải đầy đủ (OCR đọc được).
  retro90: { mat: 'gouraud', facet: 10, ink_px: 0, shadows: false, post: false, blob: 0.6, spec: 0.2, shine: 14, wrap: 0.35,
    ambient: 1, res_div: 3, upscale: 'bilinear', vi_blur: 0.5, aa: true, filter: 'bilinear', tex_px: 128, color_bits: 5,
    dither: 1, wobble: 0, affine: 0, text_hd: true, grain: 0.01 },
  // vòng 25 — "Measured Cinema": vật liệu vật lý, env map ĐÊM dựng bằng code (đèn natri + trăng + quầng thành phố),
  // không nét ink, ACES, bloom ngưỡng cao (chỉ đèn/cửa sổ/chữ ánh sáng toả), sương mũ, grain nhân theo độ sáng (đen vẫn #000).
  cinema: { mat: 'physical', rough: 0.7, metal: 0, env: 0.85, env_kind: 'night', tm: 1, exposure: 1.05, ink_px: 0, grain: 0.02,
    fog_exp: 0.012, post: { smaa: true, bloom: { intensity: 0.9, threshold: 0.82, radius: 0.6 }, ca: 0.0007 } },
  psx: { mat: 'gouraud', facet: 8, ink_px: 0, shadows: false, post: false, blob: 0.55, spec: 0, wrap: 0.15, ambient: 1,
    res_div: 4, upscale: 'nearest', aa: false, filter: 'nearest', tex_px: 64, color_bits: 5, dither: 1, wobble: 1,
    affine: 0.85, text_hd: true },
  // Mục 8.2 — "Bản khắc sáng": nét khắc ngà trên nền đen từ depth/normal + gạch chéo bám bề mặt + riso halftone
  plate: { mat: 'standard', rough: 0.78, metal: 0.05, env: 0.7, tm: 1, exposure: 1.08, ink_px: 0, plate: true,
    post: { smaa: true } },
  // PHẦN E1 — "film_day": ánh sáng ban ngày mềm cho đoạn đời thật, không viền ink, DOF nông, IBL mềm
  film_day: { mat: 'physical', rough: 0.52, metal: 0.02, env: 1.05, env_kind: 'studio', tm: 1, exposure: 1.12,
    ink_px: 0, grain: 0.012, film_day: true, post: { smaa: true, bloom: { intensity: 0.25, threshold: 0.92, radius: 0.45 } } },
  // PHẦN T1 (D-033) — "detail_dark" (mặc định dark mode) & "detail_bright" (biến thể sáng): set dày chi tiết + nét mực phân lớp
  detail_dark: { mat: 'physical', rough: 0.66, metal: 0.08, env: 0.78, env_kind: 'night', tm: 1, exposure: 1.08,
    ink_px: 2.2, ink_dark_mode: 1, bloom: 0.22, bloom_th: 0.76, grain: 0.014, fog_exp: 0.018, post: { smaa: true } },
  detail_bright: { mat: 'physical', rough: 0.62, metal: 0.04, env: 1.08, env_kind: 'studio', tm: 1, exposure: 1.12,
    ink_px: 2.2, ink_dark_mode: 0, bloom: 0.14, bloom_th: 0.86, grain: 0.010, fog_exp: 0.012, post: { smaa: true } },
};
const LK = (() => {
  const segLook = JOB.params && String(JOB.params.segment_look || '').toLowerCase();
  if (segLook === 'film_day' && (JOB.film_look || (JOB.params && JOB.params.film_look))) {
    return { ...LOOK3D.film_day, kind: 'film_day' };
  }
  const raw = ST.look3d || 'toon', o = typeof raw === 'string' ? { kind: raw } : { kind: 'toon', ...raw };
  return { ...(LOOK3D[o.kind] || LOOK3D.toon), ...o };
})();
const steps = ST.toon_steps || [150, 255];
const grad = (() => {
  const d = new Uint8Array(steps.length * 4); steps.forEach((v, i) => d.set([v, v, v, 255], i * 4));
  const t = new THREE.DataTexture(d, steps.length, 1); t.minFilter = t.magFilter = THREE.NearestFilter; t.needsUpdate = true; return t;
})();
// vân tay đất sét: nhiễu tất định (không Math.random) → frame nào cũng giống nhau, render song song an toàn
const noiseTex = (() => {
  if (!LK.bump) return null;
  const n = 256, d = new Uint8Array(n * n * 4); let s = 1234567;
  for (let i = 0; i < n * n; i++) { s = (s * 1103515245 + 12345) & 0x7fffffff; const v = 110 + (s % 36); d.set([v, v, v, 255], i * 4); }
  const t = new THREE.DataTexture(d, n, n); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(3, 3);
  t.magFilter = THREE.LinearFilter; t.needsUpdate = true; return t;
})();
const xrayMat = (color, o = {}) => {
  const col = new THREE.Color(C(color));
  const m = new THREE.ShaderMaterial({
    uniforms: { color: { value: col }, power: { value: LK.power ?? 2.2 }, base: { value: LK.base ?? 0.06 } },
    vertexShader: `varying vec3 vN; varying vec3 vV; void main(){ vec4 mv = modelViewMatrix*vec4(position,1.); vN = normalize(normalMatrix*normal); vV = normalize(-mv.xyz); gl_Position = projectionMatrix*mv; }`,
    fragmentShader: `uniform vec3 color; uniform float power, base; varying vec3 vN; varying vec3 vV;
      void main(){ float f = pow(1. - abs(dot(normalize(vN), normalize(vV))), power); gl_FragColor = vec4(color*(base + f*1.5), 1.); }`,
    transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, side: o.side ?? THREE.DoubleSide,
  });
  m.color = col;                 // đạo cụ đổi màu bằng m.color.copy/lerp (bi nóng đỏ, pin…) → trỏ thẳng vào uniform
  return m;
};
// ---------- Gouraud theo đỉnh (mat 'gouraud' — retro90/psx). r160 MeshLambertMaterial đã tính sáng theo fragment nên tự
// viết ShaderMaterial: hemi (ambient) + đèn key + đèn rim/fill + bóng Blinn nhẹ, TẤT CẢ ở vertex shader; fragment chỉ
// nhân màu nội suy với texture. Uniform đèn là MỘT object dùng chung cho mọi vật liệu → renderFrame cập nhật 1 lần/frame
// (hướng đèn trong hệ camera của frame đó → tất định). SNAP = rung đỉnh (snap toạ độ màn hình theo lưới res thấp).
const GU = LK.mat === 'gouraud' ? {
  uKeyDir: { value: new THREE.Vector3(0, 1, 0) }, uKeyCol: { value: new THREE.Color(1, 1, 1) },
  uRimDir: { value: new THREE.Vector3(0, 0, -1) }, uRimCol: { value: new THREE.Color(0, 0, 0) },
  uUp: { value: new THREE.Vector3(0, 1, 0) }, uSky: { value: new THREE.Color() }, uGround: { value: new THREE.Color() },
  uSpec: { value: LK.spec ?? 0 }, uShine: { value: LK.shine ?? 16 }, uWrap: { value: LK.wrap ?? 0 }, uAffine: { value: LK.affine ?? 0 },
  uFogCol: { value: new THREE.Color(C(ST.fog || '#000000')) }, uFogNear: { value: LK.fog_near ?? ST.fog_near ?? 30 },
  uFogFar: { value: LK.fog_far ?? ST.fog_far ?? 120 }, uSnapRes: { value: new THREE.Vector2(W, H) },
} : null;
const GOURAUD_VS = `uniform vec3 uKeyDir, uKeyCol, uRimDir, uRimCol, uUp, uSky, uGround; uniform float uSpec, uShine, uWrap, uFogNear, uFogFar; uniform vec2 uSnapRes;
varying vec3 vLit; varying vec3 vSpec; varying float vFog;
#ifdef USE_COLOR
varying vec3 vCol;
#endif
#ifdef USE_MAP
varying vec2 vUv; varying vec3 vUvA;
#endif
void main(){
  vec4 mv = modelViewMatrix * vec4(position, 1.);
  vec3 n = normalize(normalMatrix * normal), v = normalize(-mv.xyz);
  float nk = dot(n, uKeyDir);
  vec3 lit = mix(uGround, uSky, .5 + .5 * dot(n, uUp)) + uKeyCol * max((nk + uWrap) / (1. + uWrap), 0.) + uRimCol * max(dot(n, uRimDir), 0.);
  vLit = lit * .3183099;                                   // 1/π như BRDF_Lambert của three → cùng cường độ đèn với look khác
  vSpec = nk > 0. ? uKeyCol * (uSpec * .3183099 * pow(max(dot(n, normalize(uKeyDir + v)), 0.), uShine)) : vec3(0.);
  vFog = clamp((-mv.z - uFogNear) / max(1e-3, uFogFar - uFogNear), 0., 1.);
  vec4 cp = projectionMatrix * mv;
#ifdef SNAP
  vec2 gr = uSnapRes * .5; cp.xy = floor(cp.xy / cp.w * gr + .5) / gr * cp.w;
#endif
#ifdef USE_COLOR
  vCol = color;
#endif
#ifdef USE_MAP
  vUv = uv; vUvA = vec3(uv * cp.w, cp.w);                  // vUvA: nội suy affine kiểu PS1 (chia lại ở fragment)
#endif
  gl_Position = cp;
}`;
const GOURAUD_FS = `uniform vec3 uColor, uEmissive, uFogCol; uniform float uOpacity, uAlphaTest, uAffine; uniform sampler2D uMap;
varying vec3 vLit; varying vec3 vSpec; varying float vFog;
#ifdef USE_COLOR
varying vec3 vCol;
#endif
#ifdef USE_MAP
varying vec2 vUv; varying vec3 vUvA;
#endif
void main(){
  vec4 b = vec4(uColor, uOpacity);
#ifdef USE_MAP
  b *= texture2D(uMap, mix(vUv, vUvA.xy / vUvA.z, uAffine));
#endif
  vec3 sp = vSpec;
#ifdef USE_COLOR
  b.rgb *= vCol; sp *= vCol;                               // mép bối cảnh tan vào đen: cả bóng sáng cũng tắt
#endif
  if (b.a < uAlphaTest) discard;
  gl_FragColor = vec4(mix(b.rgb * vLit + sp + uEmissive, uFogCol, vFog), b.a);
}`;
const gouraudMat = (color, o = {}) => {
  const map = o.map || null;
  const m = new THREE.ShaderMaterial({
    uniforms: { ...GU, uColor: { value: new THREE.Color(C(color)) }, uEmissive: { value: new THREE.Color(o.emissive ?? 0x000000) },
      uMap: { value: map }, uOpacity: { value: o.opacity ?? 1 }, uAlphaTest: { value: o.alphaTest ?? (map ? 0.02 : 0) } },
    defines: { ...(map ? { USE_MAP: '' } : {}), ...(LK.wobble ? { SNAP: '' } : {}) },
    vertexColors: !!o.vertexColors, vertexShader: GOURAUD_VS, fragmentShader: GOURAUD_FS,
    side: o.side ?? THREE.FrontSide, transparent: !!o.transparent, depthWrite: o.depthWrite ?? true,
  });
  m.color = m.uniforms.uColor.value; m.emissive = m.uniforms.uEmissive.value;   // đạo cụ đổi màu/độ nóng như vật liệu thường
  Object.defineProperty(m, 'opacity', { get: () => m.uniforms.uOpacity.value, set: (v) => { m.uniforms.uOpacity.value = v; } });
  return m;
};
// glow: tự phát sáng nhẹ theo màu vật (kính/kim loại trên nền đen vẫn đọc được hình khối)
const glowOf = (c) => (LK.glow ? { emissive: new THREE.Color(c).multiplyScalar(LK.glow) } : {});
const surf = (color, o = {}) => {
  const c = C(color);
  switch (LK.mat) {
    case 'standard':
      return new THREE.MeshStandardMaterial({ color: c, roughness: LK.rough ?? 0.6, metalness: LK.metal ?? 0,
        envMapIntensity: LK.env ?? 0, flatShading: !!LK.facet, ...glowOf(c), ...(noiseTex ? { bumpMap: noiseTex, bumpScale: LK.bump } : {}), ...o });
    case 'physical':
      return new THREE.MeshPhysicalMaterial({ color: c, roughness: LK.rough ?? 0.3, metalness: LK.metal ?? 0,
        clearcoat: LK.clearcoat ?? 0, clearcoatRoughness: LK.coat_rough ?? 0.1, transmission: LK.transmission ?? 0,
        thickness: LK.thickness ?? 0, ior: LK.ior ?? 1.5, envMapIntensity: LK.env ?? 0, flatShading: !!LK.facet,
        ...(LK.transmission ? { attenuationColor: new THREE.Color(c), attenuationDistance: 0.6 } : {}), ...glowOf(c), ...o });
    case 'lambert': return new THREE.MeshLambertMaterial({ color: c, flatShading: !!LK.facet, ...o });
    case 'wire': return new THREE.MeshBasicMaterial({ color: c, wireframe: !o.map, transparent: true, opacity: LK.opacity ?? 0.9, ...o });
    case 'xray': return o.map ? new THREE.MeshBasicMaterial({ color: c, ...o }) : xrayMat(color, o);
    case 'gouraud': return gouraudMat(color, o);
    default: return new THREE.MeshToonMaterial({ gradientMap: grad, color: c, ...o });
  }
};
const toon = surf;   // tên cũ: đạo cụ/cảnh gọi ctx.toon(...) → chất liệu theo look 3D của style
// low-poly: khối tròn ít cạnh (đạo cụ dựng hình qua ctx.THREE → bản THREE có lớp hình học "ít cạnh")
const T3 = (() => {
  if (!LK.facet) return THREE;
  const k = LK.facet, kh = Math.max(3, Math.round(k * 0.7));
  return {
    ...THREE,
    SphereGeometry: class extends THREE.SphereGeometry { constructor(r, w = 32, h = 16, ...a) { super(r, Math.min(w, k), Math.min(h, kh), ...a); } },
    CylinderGeometry: class extends THREE.CylinderGeometry { constructor(rt, rb, h, rs = 32, ...a) { super(rt, rb, h, Math.min(rs, k), ...a); } },
    ConeGeometry: class extends THREE.ConeGeometry { constructor(r, h, rs = 32, ...a) { super(r, h, Math.min(rs, k), ...a); } },
    TorusGeometry: class extends THREE.TorusGeometry { constructor(r, t, rs = 12, ts = 48, ...a) { super(r, t, Math.min(rs, kh), Math.min(ts, k * 2), ...a); } },
    CapsuleGeometry: class extends THREE.CapsuleGeometry { constructor(r, l, cs = 4, rs = 8) { super(r, l, Math.min(cs, 2), Math.min(rs, k)); } },
    CircleGeometry: class extends THREE.CircleGeometry { constructor(r, sg = 32, ...a) { super(r, Math.min(sg, k), ...a); } },
  };
})();
const flat = (color, o = {}) => new THREE.MeshBasicMaterial({ color: C(color), ...o });
// texture vẽ bằng code theo look: retro → lọc filter (bilinear | nearest), không mipmap (máy thời 90 lọc thô)
const lookTex = (canvas, rx = 1, ry = 1) => {
  const t = P.tex(canvas, rx, ry);
  if (LK.filter === 'nearest' || LK.filter === 'bilinear') {
    t.magFilter = t.minFilter = LK.filter === 'nearest' ? THREE.NearestFilter : THREE.LinearFilter;
    t.generateMipmaps = false; t.anisotropy = 1;
  }
  return t;
};
const glowTex = P.tex(P.radial('255,255,255', 1.0), 1, 1);
const MATS = {};
const mat = (k, o) => { const key = k + JSON.stringify(o || {}); return MATS[key] || (MATS[key] = toon(k, o)); };

// ---------- ink / normal-depth contract (giữ nguyên hợp đồng của kit) ----------
const ndMat = new THREE.ShaderMaterial({
  vertexShader: `varying vec3 vN; varying float vD; void main(){ vec4 p = vec4(position,1.); vec3 nn = normal;
    #ifdef USE_INSTANCING
      p = instanceMatrix * p; nn = mat3(instanceMatrix) * nn;
    #endif
    vN = normalize(normalMatrix*nn); vec4 mv = modelViewMatrix*p; vD = -mv.z; gl_Position = projectionMatrix*mv; }`,
  fragmentShader: `varying vec3 vN; varying float vD; void main(){ vec3 n = normalize(vN); if(!gl_FrontFacing) n = -n; gl_FragColor = vec4(n*.5+.5, vD); }`,
  side: THREE.DoubleSide,
});
const cardNd = (map) => new THREE.ShaderMaterial({
  uniforms: { map: { value: map } },
  vertexShader: `varying vec2 vUv; varying float vD; void main(){ vUv=uv; vec4 mv = modelViewMatrix*vec4(position,1.); vD=-mv.z; gl_Position=projectionMatrix*mv; }`,
  fragmentShader: `uniform sampler2D map; varying vec2 vUv; varying float vD; void main(){ if(texture2D(map,vUv).a<.5) discard; gl_FragColor=vec4(0.,0.,0.,vD); }`,
  side: THREE.DoubleSide,
});

// ---------- helpers ----------
const world = new THREE.Group(); scene.add(world);
const add = (geo, m, x = 0, y = 0, z = 0, parent = world, opts = {}) => {
  const me = new THREE.Mesh(geo, typeof m === 'string' ? mat(m) : m);
  me.position.set(x, y, z); me.castShadow = opts.cast ?? true; me.receiveShadow = opts.receive ?? true; parent.add(me); return me;
};
const group = (parent = world, x = 0, y = 0, z = 0) => { const g = new THREE.Group(); g.position.set(x, y, z); parent.add(g); return g; };
const tbox = (w, h, d, t = 1) => {
  const g = new THREE.BoxGeometry(w, h, d), uv = g.attributes.uv;
  const dims = [[d, h], [d, h], [w, d], [w, d], [w, h], [w, h]];
  for (let f = 0; f < 6; f++) for (let k = 0; k < 4; k++) { const i = f * 4 + k; uv.setXY(i, uv.getX(i) * dims[f][0] / t, uv.getY(i) * dims[f][1] / t); }
  return g;
};
/** Chữ trong cảnh (diegetic): canvas → texture trên mặt phẳng, UV phẳng, đọc đúng chiều khi nhìn từ +Z cục bộ. */
const textTexture = (spec) => {
  const s = { text: '', font: JOB.font_family || 'sans-serif', weight: '', px: 160, color: C('ink_text') || '#000', bg: null,
    w: 1024, h: 256, align: 'center', outline: null, outlineW: 0, letter: 0, ...spec };
  const c = document.createElement('canvas'); c.width = s.w; c.height = s.h; const g = c.getContext('2d');
  if (s.bg) { g.fillStyle = C(s.bg); g.fillRect(0, 0, s.w, s.h); }
  // vừa khung: tự xuống dòng theo bề rộng rồi thu cỡ chữ tới khi tất cả dòng lọt (chữ trong cảnh không bao giờ bị cắt)
  let px = s.px, lines;
  const wrap = () => {
    const out = [];
    for (const para of String(s.text).split('\n')) {
      let cur = '';
      for (const w of para.split(' ')) {
        const tt = cur ? cur + ' ' + w : w;
        if (cur && g.measureText(tt).width > s.w * 0.92) { out.push(cur); cur = w; } else cur = tt;
      }
      out.push(cur);
    }
    return out;
  };
  for (;;) {
    g.font = `${s.weight} ${px}px "${s.font}"`; lines = wrap();
    const wide = Math.max(...lines.map((l) => g.measureText(l).width));
    if ((wide <= s.w * 0.94 && lines.length * px * 1.05 <= s.h * 0.92) || px < 24) break;
    px = Math.floor(px * 0.93);
  }
  g.textAlign = s.align; g.textBaseline = 'middle';
  const lh = px * 1.05, y0 = s.h / 2 - (lines.length - 1) * lh / 2;
  const x = s.align === 'center' ? s.w / 2 : s.align === 'left' ? px * 0.2 : s.w - px * 0.2;
  lines.forEach((ln, i) => {
    if (s.outline) { g.lineJoin = 'round'; g.strokeStyle = C(s.outline); g.lineWidth = s.outlineW; g.strokeText(ln, x, y0 + i * lh); }
    g.fillStyle = C(s.color); g.fillText(ln, x, y0 + i * lh);
  });
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
};
const textPlane = (spec, w, h, parent = world, x = 0, y = 0, z = 0) => {
  const t = textTexture(spec);
  const m = new THREE.MeshBasicMaterial({ map: t, transparent: true, alphaTest: 0.05, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 });
  const me = new THREE.Mesh(new THREE.PlaneGeometry(w, h), m); me.position.set(x, y, z); me.castShadow = false; me.receiveShadow = false;
  me.userData.text = spec.text;
  me.userData.setText = (txt) => {           // chữ đổi theo frame (bộ đếm): chỉ vẽ lại khi chuỗi đổi
    if (txt === me.userData.text) return; me.userData.text = txt;
    const nt = textTexture({ ...spec, text: txt }); m.map.dispose(); m.map = nt; m.needsUpdate = true;
  };
  parent.add(me); return me;
};
const glow = (color, size, parent = world, x = 0, y = 0, z = 0, opacity = 1) => {
  const m = new THREE.MeshBasicMaterial({ map: glowTex, color: C(color), transparent: true, opacity, blending: THREE.AdditiveBlending, depthWrite: false, fog: false });
  const me = new THREE.Mesh(new THREE.PlaneGeometry(size, size), m); me.position.set(x, y, z);
  me.userData.ndSkip = true; me.userData.billboard = true; me.renderOrder = 5; me.castShadow = false; parent.add(me); return me;
};

// ---------- lights: sân khấu tối — key + rim (accent) + hemi thấp ----------
const L = ST.lights || {};
const hemi = new THREE.HemisphereLight(C(L.hemi_sky || '#ffffff'), C(L.hemi_ground || '#ffffff'), L.hemi ?? 1.2); scene.add(hemi);
const key = new THREE.DirectionalLight(C(L.key_color || '#ffffff'), L.key ?? 2.2); key.castShadow = ST.shadows !== false;
const SHADOW_RES = Number(JOB.shadow_res) || 2048;   // F2: ngân sách render có thể hạ 512
key.shadow.mapSize.set(SHADOW_RES, SHADOW_RES); key.shadow.bias = -0.0006; key.shadow.normalBias = 0.02; key.shadow.radius = 3;
scene.add(key); scene.add(key.target);
const rim = new THREE.DirectionalLight(C(L.rim_color || 'accent'), L.rim ?? 0.0); scene.add(rim); scene.add(rim.target);
// bầu trời darkmode (tuỳ chọn theo style: world.sky = {top, horizon, bottom}) → dome chuyển sắc màu tối
// giữ phong cách darkmode của kênh nhưng không bắt buộc đen tuyền #000 mọi pixel.
const SKY = ST.sky || null;
if (SKY && typeof SKY === 'object') {
  const skyMat = new THREE.ShaderMaterial({
    uniforms: {
      uTop: { value: new THREE.Color(C(SKY.top || '#070B16')) },
      uHor: { value: new THREE.Color(C(SKY.horizon || '#193052')) },
      uBot: { value: new THREE.Color(C(SKY.bottom || '#080D14')) },
    },
    vertexShader: 'varying vec3 vP; void main(){ vP = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }',
    fragmentShader: 'uniform vec3 uTop, uHor, uBot; varying vec3 vP; void main(){ float h = vP.y; vec3 c = h >= 0. ? mix(uHor, uTop, pow(clamp(h, 0., 1.), 0.65)) : mix(uHor, uBot, clamp(-h * 2.5, 0., 1.)); gl_FragColor = vec4(c, 1.); }',
    side: THREE.BackSide, depthWrite: false, fog: false,
  });
  const skyDome = new THREE.Mesh(new THREE.SphereGeometry(180, 20, 12), skyMat);
  skyDome.userData.ndSkip = true; skyDome.renderOrder = -10;
  scene.add(skyDome);
}
scene.fog = (ST.fog_exp ?? LK.fog_exp) ? new THREE.FogExp2(C(ST.fog || ST.bg || '#000000'), ST.fog_exp ?? LK.fog_exp)
  : new THREE.Fog(C(ST.fog || ST.bg || '#000000'), LK.fog_near ?? ST.fog_near ?? 30, LK.fog_far ?? ST.fog_far ?? 120);
if (LK.shadows === false) { renderer.shadowMap.enabled = false; key.castShadow = false; }
// env map "studio" dựng bằng code (softbox trắng + dải rim màu accent): kim loại/nhựa/kính cần thứ để phản chiếu
// trên sân khấu đen. Nền vẫn đen (scene.background = null).
if ((LK.env ?? 0) > 0 && (LK.mat === 'standard' || LK.mat === 'physical')) {
  const es = new THREE.Scene();
  es.add(new THREE.Mesh(new THREE.BoxGeometry(12, 12, 12), new THREE.MeshBasicMaterial({ color: 0x030303, side: THREE.BackSide })));
  const ew = LK.env_wide ?? 1;          // kim loại: softbox to hơn → phản chiếu rộng, vật không chìm vào nền
  const night = LK.env_kind === 'night';
  const panel = (w, h, col, k, pos) => {
    const m = new THREE.Mesh(new THREE.PlaneGeometry(w * ew, h * ew), new THREE.MeshBasicMaterial({ color: new THREE.Color(col).multiplyScalar(k), side: THREE.DoubleSide }));
    m.position.set(...pos); m.lookAt(0, 0, 0); es.add(m);
  };
  if (night) {                                                      // đêm phố: trời xanh đen, quầng cam thành phố, đèn natri, trăng
    panel(14, 6, '#0b1222', 1.0, [0, 5.8, 0]);
    panel(12, 1.4, '#ff9a4a', 0.55, [0, 0.4, -5.8]); panel(12, 1.4, '#ff9a4a', 0.4, [0, 0.4, 5.8]);
    panel(0.7, 0.4, '#ffb066', 9.0, [-3.2, 3.6, 3.0]); panel(0.7, 0.4, '#ffb066', 7.0, [3.6, 3.2, -2.6]); panel(0.6, 0.35, '#ffb066', 6.0, [0.5, 3.8, 4.4]);
    panel(1.0, 1.0, '#cfdcff', 2.2, [-4.0, 4.6, -3.0]);
    panel(10, 10, '#06070a', 0.6, [0, -5.5, 0]);
  } else {
  panel(4.8, 3.2, '#fff6eb', 2.8, [-3.6, 3.4, 3.4]);                // softbox chính ấm (trước-trái-trên kiểu Fern/Blender)
  panel(6.4, 1.4, '#eef4ff', 1.25, [0, 5.6, 0.4]);                  // đèn trần studio rộng
  panel(1.2, 7.2, C(L.rim_color || 'accent'), 3.2, [4.2, 1.2, -3.5]); // dải rim màu accent phía sau
  panel(3.2, 2.2, '#d8e6ff', 0.65, [3.2, 0.7, 4.0]);                // fill lạnh bên phải tạo tương phản ấm/lạnh
  panel(5.0, 5.0, '#18202c', 0.45, [0, -4.5, 0]);                   // phản xạ sàn mềm giữ chi tiết gầm khối 3D
  }
  const pm = new THREE.PMREMGenerator(renderer);
  scene.environment = pm.fromScene(es, 0.025).texture; pm.dispose();
}

// ---------- cards (nhân vật 2D trong không gian 3D — cơ chế của kit) ----------
const DW = 800, CW = 1600, CH = 2000, CM = 2.25; // thiết kế 800×1000 (rộng hơn kit 600 để tay duỗi không bị cắt)
const cardGeo = new THREE.PlaneGeometry(CM * DW / 1000, CM); cardGeo.translate(0, CM / 2 - CM * 0.025, 0);
const blobTex = P.tex(P.radial('0,0,0', 0.7));
class Card {
  constructor() {
    this.c = document.createElement('canvas'); this.c.width = CW; this.c.height = CH; this.g = this.c.getContext('2d');
    this.t = new THREE.CanvasTexture(this.c); this.t.colorSpace = THREE.SRGBColorSpace; this.t.anisotropy = 4;
    this.mat = new THREE.MeshBasicMaterial({ map: this.t, transparent: true, alphaTest: 0.02, side: THREE.DoubleSide, fog: false });
    this.mesh = new THREE.Mesh(cardGeo, this.mat); this.mesh.userData.nd = cardNd(this.t); this.mesh.castShadow = true;
    this.mesh.customDepthMaterial = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, map: this.t, alphaTest: 0.5 });
    this.blob = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: blobTex, transparent: true, depthWrite: false, opacity: 0.6 }));
    this.blob.rotation.x = -Math.PI / 2; this.blob.userData.ndSkip = true; this.blob.renderOrder = 1;
    scene.add(this.mesh); scene.add(this.blob); this.key = ''; this.mesh.visible = this.blob.visible = false;
  }
  draw(key, fn) {
    if (key === this.key) return; this.key = key;
    const g = this.g; g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, CW, CH); g.setTransform(CW / DW, 0, 0, CH / 1000, 0, 0);
    fn(g); this.t.needsUpdate = true;
  }
}
const cards = []; const getCard = (i) => cards[i] || (cards[i] = new Card());
function drawActors(list) {
  cards.forEach((c) => { c.mesh.visible = c.blob.visible = false; });
  list.forEach((a, i) => {
    const c = getCard(i); c.draw(a.key, a.draw);
    c.mesh.visible = true; c.mesh.position.set(a.x, a.y, a.z);
    const s = a.s || 1; c.mesh.scale.set(s * (a.flip ? -1 : 1), s * (a.sy || 1), s);
    c.mesh.rotation.set(0, Math.atan2(camera.position.x - a.x, camera.position.z - a.z) + (a.yaw || 0), a.roll || 0);
    c.mat.opacity = a.alpha ?? 1; c.mesh.renderOrder = a.order || 2;
    if (a.blob !== false && a.ground !== undefined) { c.blob.visible = true; c.blob.position.set(a.x, a.ground + 0.004, a.z); c.blob.scale.set(0.9 * s, 0.35 * s, 1); }
  });
}

// ---------- render targets & post ----------
// retro: ảnh màu đầy đủ chỉ nhận ảnh phóng + chữ (nhiều lượt vẽ) → không MSAA (three huỷ nội dung bộ đệm MSAA sau mỗi lượt)
const RETRO_ON = (LK.res_div || 1) > 1 || Boolean(LK.color_bits);
const rtColor = new THREE.WebGLRenderTarget(RW, RH, { samples: RETRO_ON ? 0 : 4, type: THREE.HalfFloatType });
const rtNd = new THREE.WebGLRenderTarget(RW, RH, { type: THREE.HalfFloatType, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter });
const rtInk = new THREE.WebGLRenderTarget(RW, RH, { type: THREE.HalfFloatType });
const fsCam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1), fsGeo = new THREE.PlaneGeometry(2, 2);
const fs = (m) => { const s = new THREE.Scene(); s.add(new THREE.Mesh(fsGeo, m)); return s; };
const INK = ST.ink || {};
const inkU = {
  col: { value: rtColor.texture }, nd: { value: rtNd.texture }, res: { value: new THREE.Vector2(W, H) }, px: { value: INK.px ?? 3.2 },
  inkCol: { value: new THREE.Color(C(INK.color || '#000000')) }, rimCol: { value: new THREE.Color(C(INK.rim || '#ffffff')) },
  rimPx: { value: INK.rim_px ?? 0 }, sat: { value: ST.grade?.sat ?? 1.0 }, vig: { value: ST.grade?.vig ?? 0.0 }, temp: { value: ST.grade?.temp ?? 0.0 }, flash: { value: 0 },
  creaseK: { value: INK.crease ?? 0.9 },
  tm: { value: LK.tm ? 1 : 0 }, expo: { value: LK.exposure ?? 1 }, bloom: { value: LK.bloom ?? 0 },
  bloomTh: { value: LK.bloom_th ?? 0.6 }, grain: { value: LK.grain ?? 0 }, seed: { value: 0 },
  grainRes: { value: new THREE.Vector2(W, H) }, grainQ: { value: 0 },   // retro: hạt theo lưới pixel thấp (grainQ = 1)
  lodB: { value: Math.log2(SS) },        // siêu mẫu: bloom đọc đúng mức mip như khi không siêu mẫu
  seamX: { value: -1 },                  // vòng 25 (A7 Controlled Twin): đường nối sáng dọc tại x (0..1), -1 = không có
  inkDarkMode: { value: LK.ink_dark_mode ? 1 : 0 }, // PHẦN T1: dark mode → nét set tối hơn bề mặt 1 bậc, nhân vật nét đậm + rim sáng
};
if (LK.ink_px !== undefined) inkU.px.value = LK.ink_px;
// VIỆC 5 (cờ grade_lock, mặc định tắt): khoá một lớp chỉnh màu chung giữa mọi shot (exposure, sat, vig, temp)
const GRADE_LOCK = Boolean(JOB.grade_lock || (JOB.params && JOB.params.grade_lock));
const GRADE_CFG = GRADE_LOCK ? ((JOB.hybrid_grammar && JOB.hybrid_grammar.grade_lock) || { exposure: 1.05, sat: 1.02, vig: 0.22, temp: 0.04 }) : null;
if (GRADE_CFG) {
  inkU.expo.value = Number(GRADE_CFG.exposure ?? 1.05);
  inkU.sat.value = Number(GRADE_CFG.sat ?? 1.02);
  inkU.vig.value = Number(GRADE_CFG.vig ?? 0.22);
  inkU.temp.value = Number(GRADE_CFG.temp ?? 0.04);
}
if (inkU.bloom.value > 0) {             // bloom = trung bình các mức mip của ảnh màu → cần mipmap của rtColor
  rtColor.texture.generateMipmaps = true; rtColor.texture.minFilter = THREE.LinearMipmapLinearFilter;
}
const inkScene = fs(new THREE.ShaderMaterial({ uniforms: inkU, vertexShader: `varying vec2 vUv; void main(){ vUv=uv; gl_Position=vec4(position.xy,0.,1.); }`,
  fragmentShader: `uniform sampler2D col, nd; uniform vec2 res, grainRes; uniform float px, sat, vig, temp, flash, rimPx, creaseK, tm, expo, bloom, bloomTh, grain, seed, grainQ, seamX, inkDarkMode, lodB; uniform vec3 inkCol, rimCol; varying vec2 vUv;
  vec3 aces(vec3 x){ x *= expo; return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14), 0., 1.); }
  vec3 glowAt(vec2 uv){ vec3 b = vec3(0.); float w = 0.;
    for (int i=3;i<7;i++){ float l = float(i); vec3 s = textureLod(col, uv, l + lodB).rgb; float k = 1./(l-1.5);
      b += max(s - vec3(bloomTh), 0.)*k; w += k; }
    return b/w; }
  float hash(vec2 p){ return fract(sin(dot(p, vec2(12.9898,78.233)) + seed*1.618) * 43758.5453); }
  float edgeAt(vec2 uv, float r){
    vec4 c = texture2D(nd, uv); if (c.a <= 0.) return 0.; if (dot(c.rgb,c.rgb) < .01) return 0.; float d = c.a; vec3 n = c.rgb*2.-1.;
    float e = 0.; float rr = r * clamp(4./d, .62, 1.35);
    for (int i=0;i<16;i++){ float a = float(i)*.785398 + (i>7 ? .39 : 0.); float k = i>7 ? .5 : 1.;
      vec2 o = vec2(cos(a), sin(a))*rr*k/res; vec4 s = texture2D(nd, uv+o);
      float ds = s.a; bool card = dot(s.rgb,s.rgb) < .01;
      if (card && ds > 0.) continue;                 // card nhân vật: tự có nét, world ink bỏ qua
      if (card) ds = 1e4;                             // nền đen = rất xa → viền ngoài
      vec3 ns = s.rgb*2.-1.;
      e = max(e, smoothstep(.006, .02, (ds - d)/d));
      if (!card && abs(ds-d)/d < .06) e = max(e, smoothstep(.88, .72, dot(n, ns)) * creaseK);
    }
    return e;
  }
  float rimAt(vec2 uv, float r){                      // viền sáng NGOÀI vật (kiểu sticker như clip Flow)
    if (r < .5) return 0.; vec4 c = texture2D(nd, uv); if (c.a > 0.) return 0.;
    float h = 0.;
    for (int i=0;i<16;i++){ float a = float(i)*.392699; vec2 o = vec2(cos(a), sin(a))*r/res; vec4 s = texture2D(nd, uv+o);
      if (s.a > 0. && dot(s.rgb,s.rgb) >= .01) h = 1.; }
    return h;
  }
  void main(){
    vec3 c = texture2D(col, vUv).rgb;
    if (bloom > 0.) c += glowAt(vUv)*bloom*2.5;
    if (tm > .5) c = aces(c);
    float e = px > .05 ? edgeAt(vUv, px) : 0.;
    float depthNow = texture2D(nd, vUv).a;
    float depthFade = depthNow > 0. ? clamp(1. - (depthNow - 4.5) / 14., .42, 1.) : 1.;
    vec3 effInk = inkDarkMode > .5 && depthNow > 4.5 ? c * .44 : inkCol;
    c = mix(c, effInk, e * depthFade);
    c = mix(c, rimCol, rimAt(vUv, rimPx));
    if (flash < -0.5) c = vec3(e);
    float l = dot(c, vec3(.299,.587,.114)); c = mix(vec3(l), c, sat);
    if (abs(temp) > .001) c *= vec3(1. + temp * .14, 1., 1. - temp * .14);
    vec2 q = vUv-.5; c *= 1. - vig*dot(q*vec2(1.,.75), q*vec2(1.,.75))*2.2;
    c = mix(c, vec3(1.), max(flash, 0.));
    if (seamX >= 0.) { float dx = abs(vUv.x - seamX) * res.x; c = mix(c, vec3(.93,.95,1.), clamp(1.6 - dx, 0., 1.) * .95); c += vec3(.35,.4,.55) * exp(-dx * .18) * .25; }
    if (grain > 0.) c *= 1. + (hash(grainQ > .5 ? floor(vUv*grainRes) + .5 : vUv*res) - .5)*grain*5.;   // hạt nhân theo độ sáng: nền đen vẫn đen tuyền
    gl_FragColor = vec4(c,1.); }` }));
const dofU = { src: { value: rtInk.texture }, nd: { value: rtNd.texture }, res: { value: new THREE.Vector2(W, H) }, focus: { value: 5 }, cinf: { value: 0 }, near: { value: 1 } };
const PLATE_PASS = LK.plate ? makePlatePass(THREE, rtColor, rtNd, W, H, { ...LK, accentOn: ACCENT_ON }) : null;
const dofScene = fs(new THREE.ShaderMaterial({ uniforms: dofU, vertexShader: `varying vec2 vUv; void main(){ vUv=uv; gl_Position=vec4(position.xy,0.,1.); }`,
  fragmentShader: `uniform sampler2D src, nd; uniform vec2 res; uniform float focus, cinf, near; varying vec2 vUv;
  float depthAt(vec2 uv){ float d = texture2D(nd, uv).a; return d <= 0. ? 400. : d; }
  float cocOf(float d){ float k = 1. - focus/d; return k > 0. ? cinf*k : min(-k*cinf*near, cinf*1.35); }
  void main(){
    if (cinf < .5) { gl_FragColor = linearToOutputTexel(vec4(texture2D(src, vUv).rgb, 1.)); return; }
    float d0 = depthAt(vUv), c0 = cocOf(d0);
    // Kiểm nhanh vùng mờ tiền cảnh lân cận để sợi/mép gần không bị cắt cứng vào hậu cảnh
    float maxC = c0;
    if (c0 < 1.2) {
      float probeR = min(cinf * .65, 18.);
      for (int j=0;j<8;j++){
        float a = float(j) * .785398;
        float ds = depthAt(vUv + vec2(cos(a), sin(a)) * probeR / res);
        if (ds < focus) maxC = max(maxC, cocOf(ds));
      }
    }
    if (maxC < .6) { gl_FragColor = linearToOutputTexel(vec4(texture2D(src, vUv).rgb, 1.)); return; }
    float rad = max(c0, maxC * .82);
    vec3 acc = texture2D(src, vUv).rgb * .30; float wsum = .30;
    for (int i=0;i<64;i++){
      float fi = float(i); float r = sqrt((fi+.5)/64.); float a = fi*2.39996;
      vec2 uvS = vUv + vec2(cos(a), sin(a))*r*rad/res;
      float ds = depthAt(uvS), cs = cocOf(ds);
      float distPx = r * rad;
      float w = smoothstep(distPx - 1.8, distPx + 1.4, cs + 1.0) * exp(-r * r * 1.15);
      if (ds > d0 + .02 && c0 < 1.5) w *= .12;          // hậu cảnh mờ không tràn ngược vào chủ thể đang nét
      acc += texture2D(src, uvS).rgb * w; wsum += w;
    }
    gl_FragColor = linearToOutputTexel(vec4(acc/max(wsum,1e-3), 1.)); }` }));

// ---------- hậu kỳ retro (look có res_div > 1 hoặc color_bits — retro90/psx) ----------
// cảnh → rtLow (1/res_div) → lượng tử: mã hoá sRGB, color_bits bit/kênh + Bayer 4×4 theo pixel THẤP (đen tuyền không dither
// → nền vẫn #000) → rtQ (lọc bilinear | nearest) → phóng lên rtColor (+ vi_blur kiểu bộ lọc VI của N64) → chữ trong cảnh
// vẽ lại ở độ phân giải đầy đủ (text_hd: vật khác chỉ ghi depth để che đúng) → ink/grade/DOF như mọi look.
const RETRO = RETRO_ON ? (() => {
  const div = Math.max(1, LK.res_div || 1), lw = Math.max(16, Math.round(W / div)), lh = Math.max(16, Math.round(H / div));
  const near = LK.upscale === 'nearest', filt = near ? THREE.NearestFilter : THREE.LinearFilter;
  const low = new THREE.WebGLRenderTarget(lw, lh, { samples: LK.aa ? 4 : 0, type: THREE.HalfFloatType });
  const q = new THREE.WebGLRenderTarget(lw, lh, { type: THREE.HalfFloatType, depthBuffer: false, minFilter: filt, magFilter: filt });
  const vs = `varying vec2 vUv; void main(){ vUv=uv; gl_Position=vec4(position.xy,0.,1.); }`;
  const qScene = fs(new THREE.ShaderMaterial({ uniforms: { src: { value: low.texture }, bits: { value: LK.color_bits || 8 }, dither: { value: LK.dither ?? 0 } },
    vertexShader: vs, depthTest: false, depthWrite: false,
    fragmentShader: `uniform sampler2D src; uniform float bits, dither; varying vec2 vUv;
    const float BY[16] = float[16](0.,8.,2.,10.,12.,4.,14.,6.,3.,11.,1.,9.,15.,7.,13.,5.);
    vec3 enc(vec3 c){ return mix(pow(c, vec3(.41666))*1.055 - .055, c*12.92, vec3(lessThanEqual(c, vec3(.0031308)))); }
    vec3 dec(vec3 c){ return mix(pow((c + .055)/1.055, vec3(2.4)), c/12.92, vec3(lessThanEqual(c, vec3(.04045)))); }
    void main(){
      vec3 c = clamp(enc(max(texture2D(src, vUv).rgb, 0.)), 0., 1.);
      float lv = exp2(bits) - 1.; ivec2 p = ivec2(mod(gl_FragCoord.xy, 4.));
      float d = (BY[p.x + p.y*4] + .5)/16. - .5, amt = dither * smoothstep(0., 2./lv, max(c.r, max(c.g, c.b)));
      gl_FragColor = vec4(dec(clamp(floor(c*lv + .5 + d*amt)/lv, 0., 1.)), 1.); }` }));
  const upScene = fs(new THREE.ShaderMaterial({ uniforms: { src: { value: q.texture }, texel: { value: new THREE.Vector2(1 / lw, 1 / lh) },
    blur: { value: near ? 0 : (LK.vi_blur ?? 0) } }, vertexShader: vs, depthTest: false, depthWrite: false,
    fragmentShader: `uniform sampler2D src; uniform vec2 texel; uniform float blur; varying vec2 vUv;
    void main(){ vec3 c = texture2D(src, vUv).rgb;
      if (blur > 0.) { vec2 o = texel*.5; vec3 s = texture2D(src, vUv+o).rgb + texture2D(src, vUv-o).rgb
        + texture2D(src, vUv+vec2(o.x,-o.y)).rgb + texture2D(src, vUv+vec2(-o.x,o.y)).rgb; c = mix(c, s*.25, blur); }
      gl_FragColor = vec4(c, 1.); }` }));
  if (GU) GU.uSnapRes.value.set(lw / Math.max(0.25, LK.wobble || 1), lh / Math.max(0.25, LK.wobble || 1));
  inkU.grainRes.value.set(lw, lh); inkU.grainQ.value = 1;
  return { lw, lh, low, q, qScene, upScene, textHd: LK.text_hd !== false, depthOnly: new THREE.MeshBasicMaterial({ colorWrite: false }) };
})() : null;
const isText = (o) => o.userData.text !== undefined;
/** text_hd: chữ trong cảnh (mesh có userData.text) vẽ đè ở độ phân giải đầy đủ; vật đục khác chỉ ghi depth (che đúng). */
const textHdPass = () => {
  let n = 0; scene.traverse((o) => { if (o.isMesh && o.visible && isText(o)) n++; });
  if (!n) return;
  const swap = [];
  scene.traverse((o) => {
    if (!o.isMesh || isText(o)) return;
    swap.push([o, o.material, o.visible]);
    if (o.material.transparent || o.userData.billboard || o.userData.ndSkip) o.visible = false; else o.material = RETRO.depthOnly;
  });
  const sm = renderer.shadowMap.autoUpdate; renderer.shadowMap.autoUpdate = false; renderer.autoClear = false;
  renderer.clearDepth(); renderer.render(scene, camera);
  renderer.autoClear = true; renderer.shadowMap.autoUpdate = sm;
  for (const [o, m, v] of swap) { o.material = m; o.visible = v; }
};

// ---------- hậu kỳ thêm bằng pmndrs/postprocessing (vendor/postprocessing, Zlib) — TUỲ CHỌN theo style ----------
// world.look3d.post: {smaa: true | "ultra" (khử răng cưa nét ink), ca: 0.0015 (lệch màu ống kính, mép khung),
//                     bloom: {intensity, threshold, radius} (bloom mipmap mềm hơn bloom theo mip của ink pass)}
// Mọi hiệu ứng ở đây tất định (không nhiễu theo thời gian).
// Mặc định {smaa: true} cho MỌI look (mép nét ink mượt hơn, nền không đổi); style tắt bằng "post": false.
const ANIMATIC = Boolean(JOB.animatic);
const POST = (ANIMATIC || LK.post === false) ? null : { smaa: true, ...(typeof LK.post === 'object' ? LK.post : {}) };
let PPC = null;
if (POST) {
  window.stage = 'post';
  const PP = await import('../../vendor/postprocessing/postprocessing.js');
  PPC = new PP.EffectComposer(renderer, { frameBufferType: THREE.HalfFloatType, depthBuffer: false });
  if (POST.smaa) {
    const smaa = new PP.SMAAEffect({ preset: POST.smaa === 'ultra' ? PP.SMAAPreset.ULTRA : PP.SMAAPreset.HIGH,
      edgeDetectionMode: PP.EdgeDetectionMode.COLOR });
    PPC.addPass(new PP.EffectPass(camera, smaa));
    // ảnh tra cứu SMAA nạp bất đồng bộ → chờ xong rồi mới "ready", nếu không frame đầu mỗi worker sẽ khác frame sau
    for (let i = 0; i < 200 && !(smaa.weightsMaterial.searchTexture && smaa.weightsMaterial.areaTexture); i++) await new Promise((r) => setTimeout(r, 10));
  }
  const fx = [];
  if (POST.bloom) fx.push(new PP.BloomEffect({ mipmapBlur: true, intensity: POST.bloom.intensity ?? 0.6,
    luminanceThreshold: POST.bloom.threshold ?? 0.8, luminanceSmoothing: 0.15, radius: POST.bloom.radius ?? 0.4 }));
  if (POST.ca) fx.push(new PP.ChromaticAberrationEffect({ offset: new THREE.Vector2(POST.ca, POST.ca * 0.6),
    radialModulation: true, modulationOffset: 0.3 }));
  if (fx.length) PPC.addPass(new PP.EffectPass(camera, ...fx));
  PPC.setSize(RW, RH, false);
}

const swapForNd = (on) => {
  scene.traverse((o) => {
    if (!o.isMesh) return;
    if (on) {
      o.userData.mat0 = o.material;
      if (o.userData.ndSkip || !o.visible) { o.userData.vis0 = o.visible; o.visible = false; return; }
      o.material = o.userData.nd || ndMat;
    } else {
      o.material = o.userData.mat0; if (o.userData.vis0 !== undefined) { o.visible = o.userData.vis0; delete o.userData.vis0; }
    }
  });
};

// ---------- cảnh ----------
const ctx = { THREE: T3, MO, P, CAST, PROPS, scene, world, camera, add, group, tbox, mat, toon, flat, C, glow, textPlane, textTexture,
  job: JOB, params: JOB.params || {}, N: JOB.frames, fps: JOB.fps || 30, rx, key, rim, hemi, look3d: LK, RAPIER: null,
  lookTex, texPx: LK.tex_px ?? 256, labelFont: 'LabelMono', renderer };
ctx.pbr = (name, o = {}) => getMaterial(ctx, name, o);
if (needsPhysics(JOB.params)) { window.stage = 'physics'; ctx.RAPIER = await loadRapier(); }   // Rapier chỉ nạp khi cảnh cần
window.stage = 'scene';
const mod = await import(`./scenes/${JOB.scene}.js`);
const S = await mod.build(ctx, JOB.params || {});
if (LK.film_day) {
  applyFilmDayLook(ctx, JOB.params || {});
  // E1: HDRI CC0 Poly Haven tải cục bộ (assets/lib/3d/polyhaven/hdri, gitignore) → IBL thật qua RGBELoader + PMREM.
  // Không có file / nạp lỗi → giữ env "studio" dựng bằng code ở trên (không chặn render).
  if (JOB.hdri) {
    try {
      const { RGBELoader } = await import('../../vendor/three/addons/loaders/RGBELoader.js');
      const hdr = await new RGBELoader().loadAsync(JOB.hdri);
      hdr.mapping = THREE.EquirectangularReflectionMapping;
      const pm = new THREE.PMREMGenerator(renderer);
      scene.environment = pm.fromEquirectangular(hdr).texture; pm.dispose(); hdr.dispose();
      window.meta_hdri = JOB.hdri;
    } catch (e) { window.meta_hdri_error = String(e && e.message || e); }
  }
}
// WP-X: hậu kỳ 3D theo look 2D (pixel/halftone/misregister/paper) + lớp overlay 2D bám prop 3D trong CÙNG trang
const flatLK = (JOB.params && JOB.params.flat_moment)
  ? { ...LK, post: { paper: 0.72, posterize: 5, halftone: 5, misregister: 1.2 } }
  : LK;
const POST2D = make3DPost2D(flatLK, ST, W, H);
const OVERLAY2D = S.overlay2d ? makeOverlay2D(ctx, S.overlay2d, W, H) : null;
let compCanvas = null, compCtx = null;
if (POST2D || OVERLAY2D) {
  compCanvas = document.createElement('canvas'); compCanvas.width = W; compCanvas.height = H;
  compCanvas.style.cssText = 'position:fixed;inset:0;width:100vw;height:100vh;pointer-events:none;z-index:2;';
  document.body.appendChild(compCanvas);
  compCtx = compCanvas.getContext('2d');
}
window.outCanvas = compCanvas || canvas;

window.meta = { cues: S.cues || [], texts: S.texts || [], frames: JOB.frames, scene: JOB.scene, physics: S.physics || null,
  animatic: ANIMATIC,
  memory: renderer && renderer.info && renderer.info.memory ? {
    geometries: renderer.info.memory.geometries,
    textures: renderer.info.memory.textures,
  } : null,
  hybrid: { post2d: POST2D ? POST2D.info : null, overlay2d: Boolean(OVERLAY2D) } };
// Vòng 28 (WP-5a): dọn GPU memory khi đổi set / kết thúc take (ý tưởng từ iart-ai/webgl-animation-skills/threejs-animation, MIT)
window.disposeScene = () => {
  scene.traverse((o) => {
    if (o.geometry && typeof o.geometry.dispose === 'function') o.geometry.dispose();
    const mats = Array.isArray(o.material) ? o.material : (o.material ? [o.material] : []);
    for (const m of mats) {
      for (const k of ['map', 'normalMap', 'roughnessMap', 'metalnessMap', 'emissiveMap', 'alphaMap']) {
        if (m[k] && typeof m[k].dispose === 'function') m[k].dispose();
      }
      if (typeof m.dispose === 'function') m.dispose();
    }
  });
  return renderer && renderer.info && renderer.info.memory
    ? { geometries: renderer.info.memory.geometries, textures: renderer.info.memory.textures }
    : { geometries: 0, textures: 0 };
};
if (ANIMATIC) {
  renderer.shadowMap.enabled = false;
  scene.traverse((o) => {
    if (!o.isMesh || o.userData.text !== undefined) return;
    const c = o.material && o.material.color ? o.material.color.clone() : new THREE.Color(0x8892a4);
    o.material = new THREE.MeshLambertMaterial({ color: c });
  });
}
const VISUAL_FIX_A = Boolean(JOB.visual_fix_a || (JOB.params && JOB.params.visual_fix_a));
function _findHeroObj() {
  if (typeof S.heroObject === 'function') {
    const h = S.heroObject();
    if (h) return h;
  }
  const props = (JOB.params && Array.isArray(JOB.params.props)) ? JOB.params.props : [];
  if (typeof S.objectOf === 'function' && props.length) {
    if (VISUAL_FIX_A) {
      const picked = pickHeroProp(props, JOB.vo || '', true);
      if (picked) {
        const pid = picked.id || `${picked.type}${props.indexOf(picked)}`;
        const obj = S.objectOf(pid);
        if (obj) {
          obj.updateMatrixWorld(true);
          const b = new THREE.Box3().setFromObject(obj);
          if (!b.isEmpty() && !isThinDecorativeBox(b)) return obj;
        }
      }
      // Fallback: nhân vật hoặc prop đầu tiên không mảnh
      for (let i = 0; i < props.length; i++) {
        const p = props[i];
        if (!p || p.frame === false || NON_HERO_TYPES.has(String(p.type || '').toLowerCase())) continue;
        const o = S.objectOf(p.id || `${p.type}${i}`);
        if (!o) continue;
        o.updateMatrixWorld(true);
        const b = new THREE.Box3().setFromObject(o);
        if (!b.isEmpty() && !isThinDecorativeBox(b)) return o;
      }
      return null;
    }
    const pri = props.find((p) => p && (p.role === 'hero' || p.role === 'answer' || p.hero === true) && p.frame !== false);
    if (pri && pri.id) { const o = S.objectOf(pri.id); if (o) return o; }
    const acc = props.find((p) => p && p.role === 'accent' && p.frame !== false && !NON_HERO_TYPES.has(p.type));
    if (acc && acc.id) { const o = S.objectOf(acc.id); if (o) return o; }
    const first = props.find((p) => p && p.frame !== false && !NON_HERO_TYPES.has(p.type) && p.id);
    if (first) { const o = S.objectOf(first.id); if (o) return o; }
  }
  return null;
}
const FILM_LOOK_ON = Boolean(JOB.film_look || (JOB.params && JOB.params.film_look));
const FF_STABLE = { on: Boolean(JOB.story_film || (JOB.params && JOB.params.story_film)), sampling: false, samples: [], k: null };
function _applyFrameFill(st, c) {
  const ffOn = !!(JOB.frame_fill || (JOB.params && JOB.params.frame_fill));
  if (!ffOn || (JOB.params && JOB.params.face_react)) return;
  const hero = _findHeroObj();
  if (!hero) return;
  hero.updateMatrixWorld(true);
  const box = new THREE.Box3().setFromObject(hero);
  if (box.isEmpty()) return;
  const P = JOB.params || {};
  const props = Array.isArray(P.props) ? P.props : [];
  // PHẦN A2: giữ cả nhân vật (trừ edge_foreground) trong hộp bao vùng an toàn 9:16
  if (VISUAL_FIX_A && typeof S.objectOf === 'function') {
    for (let i = 0; i < props.length; i++) {
      const p = props[i];
      if (!p || !isCharacterProp(p) || p.frame === false || p.edge_foreground || p.foreground_edge) continue;
      const co = S.objectOf(p.id || `${p.type}${i}`);
      if (!co || !co.visible) continue;
      co.updateMatrixWorld(true);
      const cb = new THREE.Box3().setFromObject(co);
      if (!cb.isEmpty()) box.union(cb);
    }
  }
  const sphere = new THREE.Sphere();
  box.getBoundingSphere(sphere);
  if (!(sphere.radius > 1e-4)) return;

  const camSpec = (P.camera && !Array.isArray(P.camera)) ? P.camera : {};
  // tuần 27: shot khai rõ điểm nhìn (`camera.look`, hoặc `organ` + `dist`) = bố cục có chủ đích (vd. cận ĐẦU ngón của một vật dài) →
  // frame_fill không lùi máy cho lọt cả hộp bao và không kéo tâm nhìn về tâm hộp (chỉ khi visual_fix_a bật).
  if (VISUAL_FIX_A && (Array.isArray(camSpec.look) || (camSpec.organ && camSpec.dist !== undefined))) return;
  const mvSpec = (JOB.camera_moves && JOB.camera_moves.moves && JOB.camera_moves.moves[camSpec.move]) || {};   // E3: dữ liệu
  const isMacro = Boolean(mvSpec.ecu) || P.shot_size === 'ecu' || st.shotSize === 'ecu'
    || props.some((p) => p && p.detail === 'macro');
  let targetFill;
  if (P.fill !== undefined && P.fill !== null) {
    targetFill = Math.max(0.45, Math.min(0.90, Number(P.fill)));
  } else if (isMacro) {
    targetFill = 0.85;
  } else if (JOB.beat === 'hook') {
    targetFill = 0.70;
  } else {
    targetFill = 0.55;
  }

  let ndc = projectBoxNDC(box, camera, THREE);
  if (VISUAL_FIX_A && Array.isArray(P.overlay2d) && P.overlay2d.length) {
    ndc = includeOverlaysInNDC(ndc, P.overlay2d, S.objectOf, camera, THREE, W, H);
  }
  const aabbH = Math.max(0.02, Math.min(2.0, (ndc.maxY - ndc.minY) * 0.5));
  const lookV = new THREE.Vector3(...c.look);
  const posV = new THREE.Vector3(...c.pos);
  // Nếu nhân vật / vật chính lệch biên mạnh làm bị cắt ở mép trái/phải → kéo tâm nhìn về tâm hộp bao
  if (VISUAL_FIX_A && !FF_STABLE.on && (ndc.minX < -0.88 || ndc.maxX > 0.88)) {
    const center = box.getCenter(new THREE.Vector3());
    lookV.lerp(center, 0.75);
  }
  const dir = posV.clone().sub(lookV);
  const dist = dir.length();
  if (!(dist > 1e-4)) return;
  const halfFovRad = (camera.fov * Math.PI / 180) * 0.5;
  const distToSphere = Math.max(0.05, posV.distanceTo(sphere.center));
  const sphereH = Math.max(0.02, Math.min(2.0, sphere.radius / (distToSphere * Math.tan(halfFovRad))));
  const hFrac = 0.6 * aabbH + 0.4 * sphereH;

  let desiredDist = dist * (hFrac / targetFill);
  if (VISUAL_FIX_A) {
    // Đảm bảo cả bề ngang (X) + overlay nằm gọn trong [-0.86, 0.86]
    const wSpan = Math.max(0.02, (ndc.maxX - ndc.minX) * 0.5);
    const maxAbsX = Math.max(Math.abs(ndc.minX), Math.abs(ndc.maxX));
    if (wSpan > 0.84) desiredDist = Math.max(desiredDist, dist * (wSpan / 0.82));
    if (maxAbsX > 0.88) desiredDist = Math.max(desiredDist, dist * (maxAbsX / 0.84));
  }
  const minSafe = Math.max(sphere.radius * 1.18, dist * 0.14);
  const maxSafe = dist * (VISUAL_FIX_A ? 2.2 : 1.65);
  desiredDist = Math.max(minSafe, Math.min(maxSafe, desiredDist));
  // Vòng 2 tuần 27 (story_film): tỉ lệ lùi/tiến máy KHOÁ một giá trị cho cả shot (trung vị đo ở 5 frame lúc nạp trang) —
  // trước đây tính lại MỖI frame theo hộp bao vật đang xoay/đổi hình → máy co giật, nhảy cỡ ở cuối shot.
  if (FF_STABLE.on) {
    if (FF_STABLE.sampling) { FF_STABLE.samples.push(desiredDist / dist); return; }
    if (FF_STABLE.k !== null) desiredDist = Math.max(minSafe, dist * FF_STABLE.k);
  }
  // KIỂM E: frame fill dời máy dọc trục nhìn → dời theo mặt phẳng nét (trước đây nét giữ khoảng cũ → cận tay nhoè cả khung)
  if (FILM_LOOK_ON && st.dof && st.dof.focus > 0) st.dof = { ...st.dof, focus: Math.max(0.05, st.dof.focus + (desiredDist - dist)) };
  const newPos = lookV.clone().addScaledVector(dir.normalize(), desiredDist);
  camera.position.copy(newPos);
  camera.up.set(0, 1, 0);
  camera.lookAt(lookV);
  camera.rotateZ(rx(c.roll || 0));
  camera.updateMatrixWorld();
}
// Vòng 2 tuần 27 (story_film, S5): chừa dải phụ đề. Nhân vật phủ cả dải trên (y 292–455) lẫn dải dưới (1262–1452) →
// phụ đề không có chỗ né (QA caption_over_subject: 100 % ở shot người đạp xe). Một độ hạ bố cục `lift` (NDC) + hệ số lùi
// máy `k` CỐ ĐỊNH cho cả shot (đo lúc nạp trang) — không đổi theo frame nên không sinh giựt.
const CAP_SAFE = { k: 1, lift: 0 };
function _applyCapSafe(c) {
  if (!FF_STABLE.on || (CAP_SAFE.k === 1 && CAP_SAFE.lift === 0)) return;
  const look = new THREE.Vector3(...c.look);
  const pos = look.clone().add(camera.position.clone().sub(look).multiplyScalar(CAP_SAFE.k));
  const d = pos.distanceTo(look), t = Math.tan((camera.fov * Math.PI / 180) / 2);
  const upV = new THREE.Vector3().setFromMatrixColumn(camera.matrixWorld, 1).normalize();
  const sh = upV.multiplyScalar(CAP_SAFE.lift * d * t);
  camera.position.copy(pos.add(sh));
  camera.up.set(0, 1, 0);
  camera.lookAt(look.add(sh));
  camera.rotateZ(rx(c.roll || 0));
  camera.updateMatrixWorld();
}
const renderOnce = (f, st0 = null) => {
  const st = st0 || S.frame(f) || {};
  const c = st.cam;
  if (ISO_DIORAMA) {
    // PHẦN W2: góc isometric (azim 45°, elev 35.264°), đẩy máy mượt vào vật câu đang nói + bỏ tường trước (cutaway)
    const u = Math.min(1, Math.max(0, f / Math.max(1, (Number(JOB.frames) || 1) - 1)));
    const look = ISO_CFG.look || c.look || [0, 0.6, 0];
    const dist = Number(ISO_CFG.dist || 18);
    const az = rx(Number(ISO_CFG.azim ?? 45)), el = rx(Number(ISO_CFG.elev ?? 35.264));
    const dx = Math.cos(el) * Math.sin(az) * dist;
    const dy = Math.sin(el) * dist;
    const dz = Math.cos(el) * Math.cos(az) * dist;
    const z0 = Number(ISO_CFG.zoom_from ?? 1.0), z1 = Number(ISO_CFG.zoom_to ?? 1.28);
    const zoom = z0 + (z1 - z0) * MO.M.smooth(u);
    const halfH = Number(ISO_CFG.half_h || 3.2) / Math.max(0.2, zoom);
    const halfW = halfH * (W / H);
    camera.left = -halfW; camera.right = halfW; camera.top = halfH; camera.bottom = -halfH;
    camera.position.set(look[0] + dx, look[1] + dy, look[2] + dz);
    camera.up.set(0, 1, 0); camera.lookAt(...look);
    camera.updateProjectionMatrix(); camera.updateMatrixWorld();
    if (ISO_CFG.cutaway !== false) {
      scene.traverse((o) => {
        if (!o.isMesh) return;
        const nm = String(o.name || '').toLowerCase();
        if (o.userData.wall === 'front' || nm.includes('front_wall') || nm.includes('near_wall')) {
          o.visible = false;
        }
      });
    }
    if (rim && rim.intensity < 0.8) {
      rim.color.set(C('accent'));
      rim.intensity = 1.2;
    }
  } else {
    camera.position.set(...c.pos); camera.up.set(0, 1, 0); camera.lookAt(...c.look); camera.rotateZ(rx(c.roll || 0));
    camera.fov = c.fov; camera.updateProjectionMatrix(); camera.updateMatrixWorld();
    _applyFrameFill(st, c);
    _applyCapSafe(c);
  }
  const focus = new THREE.Vector3(...(st.shadowAt || c.look));
  const kd = st.keyDir || L.key_dir || [-0.5, 1.0, 0.8], rd = st.rimDir || L.rim_dir || [0.3, 0.6, -1.0];
  key.position.copy(focus).add(new THREE.Vector3(...kd).normalize().multiplyScalar(20)); key.target.position.copy(focus);
  rim.position.copy(focus).add(new THREE.Vector3(...rd).normalize().multiplyScalar(20)); rim.target.position.copy(focus);
  // Vòng 28 (WP-2): preset ánh sáng có tên (light_rig) ghi đè exposure / fog / hemi / đèn gốc của style
  if (st.lightRig) {
    const lr = st.lightRig;
    if (lr.suppressGlobalKey) { key.intensity = 0; rim.intensity = 0; }
    if (lr.hemi) { hemi.color.set(C(lr.hemi.sky)); hemi.groundColor.set(C(lr.hemi.ground)); hemi.intensity = lr.hemi.intensity; }
    if (lr.exposure !== undefined && !GRADE_LOCK) inkU.expo.value = lr.exposure;
    if (lr.fogExp !== undefined && lr.fogExp > 0) {
      scene.fog = new THREE.FogExp2(C(lr.fogColor || ST.fog || ST.bg || '#04060b'), lr.fogExp);
    }
  }
  if (st.dayLight) {
    const dl = st.dayLight;
    if (dl.keyIntensity !== undefined) key.intensity = dl.keyIntensity;
    if (dl.keyColor) key.color.set(dl.keyColor);
    if (dl.hemiSky) hemi.color.set(dl.hemiSky);
    if (dl.hemiGround) hemi.groundColor.set(dl.hemiGround);
    if (dl.hemiIntensity !== undefined) hemi.intensity = dl.hemiIntensity;
  }
  if (st.fogColor) {
    scene.fog = new THREE.FogExp2(C(st.fogColor), 0.004);
  }
  const sc = key.shadow.camera, ext = st.shadowExt || 4; sc.left = -ext; sc.right = ext; sc.top = ext; sc.bottom = -ext; sc.near = 1; sc.far = 60; sc.updateProjectionMatrix();
  // sau khi đặt camera CỦA FRAME NÀY: billboard + nhóm "facing" (cạnh kính vẽ bằng ống) quay về camera.
  // (Gọi trong scene.frame() thì dùng camera của frame trước → frame đầu mỗi worker sai.)
  const wp = new THREE.Vector3();
  scene.traverse((o) => {
    if (o.userData.billboard) o.quaternion.copy(camera.quaternion);
    if (o.userData.facing) {
      o.rotation.y = 0; o.updateMatrixWorld(true); o.getWorldPosition(wp);
      const pq = new THREE.Quaternion(); if (o.parent) o.parent.getWorldQuaternion(pq);
      const yawParent = new THREE.Euler().setFromQuaternion(pq, 'YXZ').y;
      o.rotation.y = Math.atan2(camera.position.x - wp.x, camera.position.z - wp.z) - yawParent;
    }
  });
  drawActors(st.actors || []);
  if (GU) {                                   // đèn của vật liệu Gouraud: hướng trong hệ camera CỦA FRAME NÀY
    const vm = camera.matrixWorldInverse, amb = LK.ambient ?? 1;
    GU.uKeyDir.value.set(...kd).normalize().transformDirection(vm);
    GU.uRimDir.value.set(...rd).normalize().transformDirection(vm);
    GU.uUp.value.set(0, 1, 0).transformDirection(vm);
    GU.uKeyCol.value.copy(key.color).multiplyScalar(key.intensity); GU.uRimCol.value.copy(rim.color).multiplyScalar(rim.intensity);
    GU.uSky.value.copy(hemi.color).multiplyScalar(hemi.intensity * amb); GU.uGround.value.copy(hemi.groundColor).multiplyScalar(hemi.intensity * amb);
  }
  const bgCol = C(st.bgColor || ST.bg || '#000000');
  if (RETRO) {
    const hid = [];
    if (RETRO.textHd) scene.traverse((o) => { if (o.isMesh && o.visible && isText(o)) { hid.push(o); o.visible = false; } });
    // đặt renderTarget TRƯỚC setClearColor để Three.js (r160) xoá buffer HalfFloat ở không gian tuyến tính, không bị nhân sRGB 2 lần khi EffectComposer tắt autoClear
    renderer.setRenderTarget(RETRO.low); renderer.setClearColor(bgCol, 1); renderer.clear(); renderer.render(scene, camera);
    hid.forEach((o) => { o.visible = true; });
    renderer.setRenderTarget(RETRO.q); renderer.render(RETRO.qScene, fsCam);
    renderer.setRenderTarget(rtColor); renderer.setClearColor(0x000000, 1); renderer.clear(); renderer.render(RETRO.upScene, fsCam);
    if (RETRO.textHd && hid.length) textHdPass();
  } else if (st.twin && st.twin.x > 0 && st.twin.x < 1) {
    // vòng 25 (A7): CÙNG thế giới, CÙNG camera; nửa trái thấy nhóm a, nửa phải (từ đường nối) thấy nhóm b
    const tw = st.twin, vis = (arr, v) => (arr || []).forEach((o) => { if (o) o.visible = v; });
    vis(tw.b, false); vis(tw.a, true);
    renderer.setRenderTarget(rtColor); renderer.setClearColor(bgCol, 1); renderer.clear(); renderer.render(scene, camera);
    vis(tw.a, false); vis(tw.b, true);
    const x0 = Math.round(tw.x * W);
    // scissor của render target (áp khi setRenderTarget); blit MSAA cũng bị scissor cắt → nửa trái giữ nguyên lượt 1
    rtColor.scissor.set(x0, 0, W - x0, H); rtColor.scissorTest = true; renderer.setRenderTarget(rtColor);
    renderer.clear(); renderer.render(scene, camera);
    rtColor.scissorTest = false; renderer.setRenderTarget(rtColor);
    vis(tw.b, false); vis(tw.a, true);
  } else {
    renderer.setRenderTarget(rtColor); renderer.setClearColor(bgCol, 1); renderer.clear(); renderer.render(scene, camera);
  }
  inkU.seamX.value = st.twin && st.twin.x > 0 && st.twin.x < 1 && st.twin.line !== false ? st.twin.x : -1;
  const D = ANIMATIC ? { focus: 5, cinf: 0 } : (st.dof || { focus: 5, cinf: 0 });
  // pass normal/depth chỉ khi có người đọc (nét ink, viền rim, DOF, plate) — look không viền (retro, chrome…) bỏ qua, ảnh y hệt
  if (PLATE_PASS || inkU.px.value > 0.05 || inkU.rimPx.value >= 0.5 || (D.cinf ?? 0) >= 0.5 || window.DEBUG_E) {
    const fog = scene.fog; scene.fog = null; const sm = renderer.shadowMap.enabled; renderer.shadowMap.enabled = false; renderer.shadowMap.autoUpdate = false;
    swapForNd(true); renderer.setRenderTarget(rtNd); renderer.setClearColor(0x000000, 0); renderer.clear(); renderer.render(scene, camera); swapForNd(false);
    scene.fog = fog; renderer.shadowMap.enabled = sm; renderer.shadowMap.autoUpdate = true;
  }
  if (PLATE_PASS) {
    PLATE_PASS.update(f, st);
    renderer.setRenderTarget(rtInk); renderer.render(PLATE_PASS.scene, fsCam);
  } else {
    inkU.flash.value = window.DEBUG_E ? -1 : (st.flash || 0); inkU.seed.value = (f % 97) + 1;
    renderer.setRenderTarget(rtInk); renderer.render(inkScene, fsCam);
  }
  dofU.focus.value = D.focus; dofU.cinf.value = D.cinf; dofU.near.value = D.near ?? 1;
  if (PPC) { renderer.setRenderTarget(PPC.inputBuffer); renderer.render(dofScene, fsCam); PPC.render(1 / (JOB.fps || 30)); }
  else { renderer.setRenderTarget(null); renderer.render(dofScene, fsCam); }
  if (compCtx) {
    compCtx.setTransform(1, 0, 0, 1, 0, 0);
    compCtx.clearRect(0, 0, W, H);
    if (OVERLAY2D) {
      const back = OVERLAY2D.draw(f, JOB.frames, S.objectOf || (() => null), camera, THREE, 'back');
      compCtx.drawImage(back, 0, 0);
    }
    const src = POST2D ? POST2D.apply(canvas) : canvas;
    compCtx.drawImage(src, 0, 0, W, H);
    if (OVERLAY2D) {
      const front = OVERLAY2D.draw(f, JOB.frames, S.objectOf || (() => null), camera, THREE, 'front');
      compCtx.drawImage(front, 0, 0);
    }
    if (GRADE_CFG && Math.abs(Number(GRADE_CFG.temp || 0)) > 0.001) {
      compCtx.save();
      compCtx.globalCompositeOperation = 'source-atop';
      const tp = Number(GRADE_CFG.temp || 0);
      compCtx.fillStyle = tp > 0 ? `rgba(255,205,140,${Math.min(0.08, tp * 0.6)})` : `rgba(140,190,255,${Math.min(0.08, -tp * 0.6)})`;
      compCtx.fillRect(0, 0, W, H);
      compCtx.restore();
    }
  }
  return true;
};
// ---- PHẦN E3: nhoè chuyển động kiểu màn trập (góc 180°) — CHỈ cho frame có chuyển động nhanh trên màn hình
// Đo vận tốc màn hình của vật lớn + máy giữa f−0.5 và f+0.5; vượt ngưỡng → render N khung con đều trong [f−0.25, f+0.25]
// rồi trộn trung bình (2D canvas, running average). Trần thời gian: render_budget.max_sec_per_video_sec → hạ N 6→3.
const BLUR_ON = Boolean(JOB.shutter_blur) && JOB.scene === 'stage';
const RB = JOB.render_budget || {};
const BLUR = { n: Math.max(2, Math.min(16, JOB.motion_blur_subframes || RB.motion_blur_subframes || 6)), thr: JOB.motion_blur_threshold ?? 0.015,
  frames: 0, sub: 0, sec: 0, degraded: false, frameBudget: (Number(RB.max_sec_per_video_sec) || 12) / (JOB.fps || 30) };
const baseOut = window.outCanvas;
let blurCanvas = null, blurCtx = null;
const _bsph = new THREE.Sphere(), _bv = new THREE.Vector3();
const _setCam = (st) => {
  const c = st.cam;
  camera.position.set(...c.pos); camera.up.set(0, 1, 0); camera.lookAt(...c.look); camera.rotateZ(rx(c.roll || 0));
  camera.fov = c.fov; camera.updateProjectionMatrix(); camera.updateMatrixWorld();
  _applyFrameFill(st, c);
  _applyCapSafe(c);
};
const _screenPts = () => {
  scene.updateMatrixWorld(true);
  const out = [];
  scene.traverse((o) => {
    if (!o.isMesh || !o.visible || !o.geometry || o.userData.billboard || o.userData.text !== undefined) return;
    for (let p = o.parent; p; p = p.parent) if (!p.visible) return;
    if (!o.geometry.boundingSphere) o.geometry.computeBoundingSphere();
    if (!o.geometry.boundingSphere) return;
    _bsph.copy(o.geometry.boundingSphere).applyMatrix4(o.matrixWorld);
    _bv.copy(_bsph.center).project(camera);
    if (_bv.z < -1 || _bv.z > 1) return;
    const dist = Math.max(1e-3, _bsph.center.distanceTo(camera.position));
    const rScr = _bsph.radius / (dist * Math.tan((camera.fov * Math.PI) / 360));   // bán kính ≈ tỉ lệ nửa chiều cao khung
    if (rScr < 0.04 || rScr > 4) return;                                        // bỏ hạt nhỏ & nền/sàn khổng lồ
    out.push([o.uuid, _bv.x, _bv.y]);
  });
  return out;
};
/** Vận tốc màn hình lớn nhất (tỉ lệ chiều cao khung / frame) giữa f−0.5 và f+0.5. */
window.screenSpeed = (f) => {
  const a = S.frame(f - 0.5) || {}; _setCam(a); const pa = new Map(_screenPts().map((q) => [q[0], q]));
  const b = S.frame(f + 0.5) || {}; _setCam(b); const pb = _screenPts();
  let v = 0;
  for (const q of pb) { const r = pa.get(q[0]); if (r) v = Math.max(v, Math.hypot((q[1] - r[1]) * (W / H), q[2] - r[2]) / 2); }
  return v;
};
// Vòng 2 tuần 27 (story_film, S5): hộp bao màn hình (px 1080×1920) của vật chính + nhân vật theo khung → phụ đề và chip
// nguồn né vật đang được nói (reviewer: "sub bị đè lên khung ảnh đang nói"). Chỉ định nghĩa khi bật story_film.
if (JOB.story_film || (JOB.params && JOB.params.story_film)) {
  window.subjectBoxes = (step = 3) => {
    const props = (JOB.params && Array.isArray(JOB.params.props)) ? JOB.params.props : [];
    const out = [];
    for (let f = 0; f < (JOB.frames || 1); f += Math.max(1, step)) {
      const st = S.frame(f) || {};
      if (!st.cam) continue;
      _setCam(st);
      const box = new THREE.Box3();
      let hero = _findHeroObj();
      // Cảnh X-quang: thân người phủ kín khung → chủ thể thật là CƠ QUAN đang được nói (focus), không phải cả thân;
      // nếu lấy cả thân thì dải phụ đề nào cũng "đè" 100 % và hệ thống không né được tim/màng bụng.
      const bodyP = props.find((p) => p && p.type === 'body' && p.focus);
      if (hero && bodyP) hero = hero.getObjectByName(`organ_${String(bodyP.focus).toLowerCase()}`) || hero;
      if (hero) {                                  // hero tự khai phần chính (vd. khoang khớp ngón khi X-quang đang bật)
        const fo = hero.getObjectByName('subject_focus');
        let vis = Boolean(fo);
        for (let o = fo; o && vis && o !== hero; o = o.parent) vis = o.visible;
        if (vis) hero = fo;
      }
      // Nhân vật cắt giấy (card2d): tấm thẻ rộng `w` nhưng hình người chỉ chiếm ~60 % bề ngang, phần còn lại trong suốt →
      // hộp bao tấm thẻ báo "chạm mép" giả và làm CAP_SAFE lùi máy quá tay (tickle C01 vòng 2). Co bề ngang quanh tâm.
      const CARD_FX = Number(JOB.card_fill_x ?? 0.6);
      const charBox = (o, p) => {
        const b = new THREE.Box3().setFromObject(o);
        if (b.isEmpty() || String(p.type) !== 'card2d') return b;
        const c = b.getCenter(new THREE.Vector3()), hx = (b.max.x - b.min.x) / 2 * CARD_FX, hz = (b.max.z - b.min.z) / 2 * CARD_FX;
        b.min.x = c.x - hx; b.max.x = c.x + hx; b.min.z = c.z - hz; b.max.z = c.z + hz;
        return b;
      };
      const chars = [];
      if (typeof S.objectOf === 'function') {
        for (let i = 0; i < props.length; i++) {
          const p = props[i];
          if (!p || !isCharacterProp(p) || p.frame === false) continue;
          const co = S.objectOf(p.id || `${p.type}${i}`);
          if (co && co.visible) chars.push([co, p]);
        }
      }
      const heroChar = hero ? chars.find(([o]) => o === hero) : null;
      if (hero && !heroChar) { hero.updateMatrixWorld(true); box.union(new THREE.Box3().setFromObject(hero)); }
      for (const [co, p] of chars) { co.updateMatrixWorld(true); box.union(charBox(co, p)); }
      if (box.isEmpty()) continue;
      const n = projectBoxNDC(box, camera, THREE);
      const cl = (v, a, b) => Math.max(a, Math.min(b, v));
      out.push({ f, box: [cl((n.minX + 1) / 2 * W, 0, W), cl((1 - n.maxY) / 2 * H, 0, H),
        cl((n.maxX + 1) / 2 * W, 0, W), cl((1 - n.minY) / 2 * H, 0, H)].map((v) => Math.round(v)) });
    }
    return out;
  };
}
if (FF_STABLE.on) {
  const nF = Math.max(1, Number(JOB.frames) || 1);
  FF_STABLE.sampling = true;
  for (const u of [0, 0.25, 0.5, 0.75, 1]) { const st = S.frame(Math.round(u * (nF - 1))) || {}; if (st.cam) _setCam(st); }
  FF_STABLE.sampling = false;
  const sm = FF_STABLE.samples.filter((v) => Number.isFinite(v)).sort((a, b) => a - b);
  FF_STABLE.k = sm.length ? sm[Math.floor(sm.length / 2)] : null;
}
if (FF_STABLE.on && typeof window.subjectBoxes === 'function') {
  const nF = Math.max(1, Number(JOB.frames) || 1), TOP_FREE = 480, BOT_FREE = 1238, FLOOR_PX = 1880, K_MAX = 2.2;
  for (let it = 0; it < 10; it++) {
    const bx = window.subjectBoxes(Math.max(1, Math.floor(nF / 6)));
    if (!bx.length) break;
    const top = Math.min(...bx.map((b) => b.box[1])), bot = Math.max(...bx.map((b) => b.box[3]));
    const l = Math.min(...bx.map((b) => b.box[0])), r = Math.max(...bx.map((b) => b.box[2]));
    if ((l <= 6 || r >= W - 6) && CAP_SAFE.k < K_MAX) { CAP_SAFE.k = Math.min(K_MAX, CAP_SAFE.k * 1.12); continue; }   // chạm mép trái/phải
    if (r < 140 || l > 940 || top >= TOP_FREE || bot <= BOT_FREE) break;
    const need = TOP_FREE + 12 - top;
    if (bot + need <= FLOOR_PX) CAP_SAFE.lift += need / (H / 2);
    else if (CAP_SAFE.k < K_MAX) CAP_SAFE.k = Math.min(K_MAX, CAP_SAFE.k * 1.15);
    // hết đường lùi (push_in phóng vật lớn dần): hạ bố cục phần còn được — trước đây kẹt ở k trần, lift 0, phụ đề đè vật
    else { if (bot < FLOOR_PX) CAP_SAFE.lift += (FLOOR_PX - bot) / (H / 2); break; }
  }
}
window.capSafe = CAP_SAFE;   // chẩn đoán: coderender.meta() ghi vào meta.json (k, lift) để soát phụ đề né vật
window.renderStats = null;
window.renderFrame = (f) => {
  const st = S.frame(f) || {};
  if (!BLUR_ON && !st.blur) { window.outCanvas = baseOut; return renderOnce(f, st); }
  const t0 = performance.now();
  const speed = window.screenSpeed(f);
  if (!st.blur && speed <= BLUR.thr) { window.outCanvas = baseOut; return renderOnce(f); }
  if (!blurCanvas) {
    blurCanvas = document.createElement('canvas'); blurCanvas.width = W; blurCanvas.height = H;
    blurCtx = blurCanvas.getContext('2d');
  }
  const n = BLUR.n;
  blurCtx.globalCompositeOperation = 'source-over';
  for (let k = 0; k < n; k++) {
    renderOnce(f - 0.25 + (0.5 * (k + 0.5)) / n);
    blurCtx.globalAlpha = 1 / (k + 1);                          // trung bình chạy: acc = acc·k/(k+1) + mới/(k+1)
    blurCtx.drawImage(baseOut, 0, 0, W, H);
  }
  blurCtx.globalAlpha = 1;
  window.outCanvas = blurCanvas;
  const dt = (performance.now() - t0) / 1000;
  BLUR.frames += 1; BLUR.sub += n; BLUR.sec += dt;
  if (BLUR.frames === 1) BLUR.warm = dt;                         // frame đầu gồm biên dịch shader → không tính vào trần
  const avg = BLUR.frames > 1 ? (BLUR.sec - BLUR.warm) / (BLUR.frames - 1) : 0;
  if (!BLUR.degraded && BLUR.frames >= 4 && avg > BLUR.frameBudget * 1.5 && BLUR.n > 3) {
    BLUR.n = 3; BLUR.degraded = true;                           // vượt trần thời gian → hạ khung con 6 → 3
  }
  window.renderStats = { ...(window.renderStats || {}), motion_blur_frames: BLUR.frames, motion_blur_subframes: BLUR.n,
    motion_blur_sec: +BLUR.sec.toFixed(3), motion_blur_degraded: BLUR.degraded, last_speed: +speed.toFixed(4) };
  return true;
};
// ---- PHẦN E7: path tracer tuỳ chọn cho shot hero (job.pathtrace chỉ có khi cờ bật + shot đánh dấu). Thiếu WebGL2 /
// không nạp được module / quá pathtrace_timeout_sec một frame → render WebGL thường + pathtrace_fallback/reason.
if (JOB.pathtrace) {
  const PT = { frames: 0, sec: 0, fallback: false, reason: '', on: false, lib: null, tracer: null,
    samples: Math.max(1, Number(RB.pathtrace_samples) || 16), timeout: Number(RB.pathtrace_timeout_sec) || 8 };
  const DN = JOB.pathtrace_denoise || { blur_px: 0.6, mix: 0.5 };
  const plan = PTX.ptPlan(JOB, { webgl2: Boolean(renderer.capabilities && renderer.capabilities.isWebGL2) });
  if (!plan.on) { PT.fallback = true; PT.reason = plan.reason; } else {
    const ld = await PTX.ptLoad((p) => import(p), `../../${String(JOB.pathtrace_module || 'vendor/three-gpu-pathtracer/build/index.module.js')}`);
    if (ld.lib) { PT.lib = ld.lib; PT.on = true; } else { PT.fallback = true; PT.reason = ld.reason; }
  }
  let ptCanvas = null, ptCtx = null;
  const stamp = () => { window.renderStats = { ...(window.renderStats || {}), ...PTX.ptStats(PT) }; };
  const fallBack = (reason) => { PT.on = false; PT.fallback = true; PT.reason = reason; };
  stamp();
  const renderFrameBase = window.renderFrame;
  window.renderFrame = (f) => {
    if (!PT.on) { const r = renderFrameBase(f); stamp(); return r; }
    const st = S.frame(f) || {};
    renderOnce(f, st);                                           // đặt máy/đèn như thường (đồng thời là ảnh dự phòng)
    window.outCanvas = baseOut;
    try {
      if (!PT.tracer) {
        PT.tracer = new PT.lib.WebGLPathTracer(renderer);
        if (PT.tracer.tiles && JOB.pathtrace_tiles) PT.tracer.tiles.set(...JOB.pathtrace_tiles);
      }
      PT.tracer.setScene(scene, camera);
    } catch (e) {
      fallBack(`error: ${String((e && e.message) || e).slice(0, 120)}`); renderOnce(f, st); stamp(); return true;
    }
    const res = PTX.ptRun(PT.tracer, { samples: PT.samples, timeoutSec: PT.timeout, now: () => performance.now() });
    PT.sec += res.sec;
    if (!res.ok) { fallBack(res.reason); renderOnce(f, st); stamp(); return true; }
    PT.frames += 1;
    if (!ptCanvas) { ptCanvas = document.createElement('canvas'); ptCanvas.width = W; ptCanvas.height = H; ptCtx = ptCanvas.getContext('2d'); }
    ptCtx.filter = 'none'; ptCtx.globalAlpha = 1; ptCtx.drawImage(renderer.domElement, 0, 0, W, H);
    ptCtx.filter = `blur(${Number(DN.blur_px) || 0.6}px)`; ptCtx.globalAlpha = Number(DN.mix ?? 0.5);   // khử nhiễu nhẹ
    ptCtx.drawImage(renderer.domElement, 0, 0, W, H);
    ptCtx.filter = 'none'; ptCtx.globalAlpha = 1;
    window.outCanvas = ptCanvas;
    stamp();
    return true;
  };
}
if (SS > 1) {                                          // xuất khung đúng cỡ 1080×1920
  const base = window.renderFrame, out = document.createElement('canvas'), o2 = out.getContext('2d');
  out.width = W; out.height = H; o2.imageSmoothingEnabled = true; o2.imageSmoothingQuality = 'high';
  window.renderFrame = (f) => {
    const r = base(f);
    if (window.outCanvas === canvas) { o2.drawImage(canvas, 0, 0, W, H); window.outCanvas = out; }
    return r;
  };
}
// Vòng 28 (WP-2): pass mặt nạ màu phẳng cho vật hero (dùng bởi vidlib/lightcheck.py để đo độ sáng viền rim chính xác)
const maskMat = new THREE.MeshBasicMaterial({ color: 0xffffff, side: THREE.DoubleSide });
window.renderMask = (f) => {
  const st = S.frame(f) || {};
  const c = st.cam;
  camera.position.set(...c.pos); camera.up.set(0, 1, 0); camera.lookAt(...c.look); camera.rotateZ(rx(c.roll || 0));
  camera.fov = c.fov; camera.updateProjectionMatrix(); camera.updateMatrixWorld();
  _applyFrameFill(st, c);
  _applyCapSafe(c);
  const swap = [];
  scene.traverse((o) => {
    if (!o.isMesh) return;
    swap.push([o, o.material, o.visible]);
    if (o.userData.ndSkip || o.userData.billboard || o.userData.text !== undefined || !o.visible) o.visible = false;
    else o.material = maskMat;
  });
  const fog = scene.fog; scene.fog = null;
  const sm = renderer.shadowMap.enabled; renderer.shadowMap.enabled = false;
  renderer.setRenderTarget(null);
  renderer.setClearColor(0x000000, 1);
  renderer.clear();
  renderer.render(scene, camera);
  scene.fog = fog; renderer.shadowMap.enabled = sm;
  for (const [o, m, v] of swap) { o.material = m; o.visible = v; }
  return true;
};
/** Khung bao trên màn hình của mọi chữ trong cảnh (mesh có userData.text + overlay2d) sau renderFrame — cho QA OCR. */
window.textBoxes = () => {
  const out = OVERLAY2D ? [...OVERLAY2D.textBoxes()] : [], v = new THREE.Vector3();
  scene.traverse((o) => {
    if (!o.isMesh || o.userData.text === undefined) return;
    let vis = true; for (let p = o; p; p = p.parent) if (!p.visible) vis = false;
    if (!vis) return;
    o.geometry.computeBoundingBox(); const b = o.geometry.boundingBox; let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9, behind = false;
    for (const x of [b.min.x, b.max.x]) for (const y of [b.min.y, b.max.y]) for (const z of [b.min.z, b.max.z]) {
      v.set(x, y, z).applyMatrix4(o.matrixWorld).project(camera);
      if (v.z > 1 || v.z < -1) behind = true;               // vòng 25: góc sau lưng máy/ngoài tầm → chiếu ngược, bỏ
      const px = (v.x + 1) / 2 * W, py = (1 - v.y) / 2 * H; x0 = Math.min(x0, px); y0 = Math.min(y0, py); x1 = Math.max(x1, px); y1 = Math.max(y1, py);
    }
    const img = o.material && o.material.map && o.material.map.image;          // texture phẳng (canvas) của chữ
    const tex = img && img.toDataURL ? img.toDataURL('image/png') : null;
    if (!behind && x1 > 0 && y1 > 0 && x0 < W && y0 < H) out.push({ text: String(o.userData.text), box: [x0, y0, x1, y1], tex });
  });
  return out;
};
window.glInfo = (() => { const gl = renderer.getContext(); const d = gl.getExtension('WEBGL_debug_renderer_info'); return d ? gl.getParameter(d.UNMASKED_RENDERER_WEBGL) : gl.getParameter(gl.RENDERER); })();
window.ready = true;
