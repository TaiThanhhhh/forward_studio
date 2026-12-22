// Vật liệu và texture dùng chung của cinema — tách từ engines/three/cinema.js (PHẦN F2); cinema.js vẫn là cửa vào và re-export.


export const HAS_DOM = typeof document !== 'undefined';
/** Ghép nhiều BufferGeometry (position/normal/uv, có index) thành một — tự viết, không cần import map "three" (chạy được
 *  cả trong node khi test). */
export function mergeGeometries(list) {
  let BG = list[0].constructor; while (BG && BG.name !== 'BufferGeometry') BG = Object.getPrototypeOf(BG);
  const attrs = ['position', 'normal', 'uv'].filter((a) => list.every((g) => g.attributes[a]));
  const out = new (BG || list[0].constructor)(), idx = [];
  const arr = Object.fromEntries(attrs.map((a) => [a, []]));
  let off = 0;
  for (const g0 of list) {
    const g = g0;
    const n = g.attributes.position.count;
    for (const a of attrs) arr[a].push(...g.attributes[a].array);
    if (g.index) for (let i = 0; i < g.index.count; i++) idx.push(g.index.getX(i) + off);
    else for (let i = 0; i < n; i++) idx.push(i + off);
    off += n;
  }
  for (const a of attrs) out.setAttribute(a, new list[0].attributes[a].constructor(new Float32Array(arr[a]), list[0].attributes[a].itemSize));
  out.setIndex(idx);
  return out;
}
export const hsh = (i, s = 0) => { const x = Math.sin(i * 127.1 + s * 311.7) * 43758.5453; return x - Math.floor(x); };
export const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const sstep = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
export const lerp = (a, b, t) => a + (b - a) * t;
export const isCinema = (ctx) => Boolean(ctx.look3d && (ctx.look3d.kind === 'cinema' || ctx.look3d.cinema));

// ---------- vật liệu ----------
const PHYS_KEYS = ['roughness', 'metalness', 'sheen', 'sheenRoughness', 'sheenColor', 'clearcoat', 'clearcoatRoughness', 'transmission',
  'ior', 'thickness', 'attenuationColor', 'attenuationDistance', 'iridescence', 'iridescenceIOR', 'envMapIntensity', 'roughnessMap',
  'specularIntensity'];
/** Vật liệu vật lý ở look cinema; look khác → chất liệu của look (bỏ tham số chỉ vật lý mới hiểu). */
export function pmat(ctx, color, o = {}) {
  const { THREE } = ctx;
  if (isCinema(ctx)) {
    return new THREE.MeshPhysicalMaterial({ color: new THREE.Color(ctx.C(color)), roughness: 0.75, metalness: 0,
      envMapIntensity: ctx.look3d.env ?? 1, ...o });
  }
  const rest = {}; for (const [k, v] of Object.entries(o)) if (!PHYS_KEYS.includes(k)) rest[k] = v;
  return ctx.toon(color, rest);
}
export const emis = (ctx, color, k = 1) => new ctx.THREE.MeshBasicMaterial({ color: new ctx.THREE.Color(ctx.C(color)).multiplyScalar(k), fog: false });

// ---------- texture vẽ bằng code (tất định) ----------
export const cv = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return [c, c.getContext('2d')]; };
export const texOf = (ctx, canvas, rx = 1, ry = 1, srgb = true) => {
  const t = new ctx.THREE.CanvasTexture(canvas); if (srgb) t.colorSpace = ctx.THREE.SRGBColorSpace;
  t.wrapS = t.wrapT = ctx.THREE.RepeatWrapping; t.repeat.set(rx, ry); t.anisotropy = 8; return t;
};
export const rgb = (hex) => { const n = parseInt(hex.replace('#', ''), 16); return [(n >> 16) & 255, (n >> 8) & 255, n & 255]; };
export function speckle(g, w, h, seed, n, a, sizeMax = 3) {
  for (let i = 0; i < n; i++) {
    const v = hsh(i, seed) > 0.5 ? 255 : 0;
    g.fillStyle = `rgba(${v},${v},${v},${a * hsh(i, seed + 1)})`;
    const s = 1 + hsh(i, seed + 2) * sizeMax; g.fillRect(hsh(i, seed + 3) * w, hsh(i, seed + 4) * h, s, s);
  }
}
export const TEX = {};
export function radialCanvas(rgbStr, soft = 1) {
  const [c, g] = cv(128, 128); const gr = g.createRadialGradient(64, 64, 0, 64, 64, 64);
  gr.addColorStop(0, `rgba(${rgbStr},1)`); gr.addColorStop(0.25 * soft, `rgba(${rgbStr},0.5)`); gr.addColorStop(1, `rgba(${rgbStr},0)`);
  g.fillStyle = gr; g.fillRect(0, 0, 128, 128); return c;
}
export function instanced(ctx, geo, mat, list, parent, cast = true) {
  const { THREE } = ctx;
  const im = new THREE.InstancedMesh(geo, mat, list.length), o = new THREE.Object3D();
  list.forEach((t, i) => {
    o.position.set(t[0], t[1], t[2]); o.rotation.set(t[3] || 0, t[4] || 0, t[5] || 0); o.scale.set(t[6] ?? 1, t[7] ?? 1, t[8] ?? 1);
    o.updateMatrix(); im.setMatrixAt(i, o.matrix);
  });
  im.instanceMatrix.needsUpdate = true; im.castShadow = cast; im.receiveShadow = true; parent.add(im); return im;
}
export const smoothPts = (xs, ys, x) => {                                    // nội suy Catmull-Rom 1D qua điểm điều khiển
  if (x <= xs[0]) return ys[0];
  if (x >= xs[xs.length - 1]) return ys[ys.length - 1];
  let i = 0; while (x > xs[i + 1]) i++;
  const t = (x - xs[i]) / (xs[i + 1] - xs[i]);
  const p0 = ys[Math.max(0, i - 1)], p1 = ys[i], p2 = ys[i + 1], p3 = ys[Math.min(ys.length - 1, i + 2)];
  return 0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t * t * t);
};
