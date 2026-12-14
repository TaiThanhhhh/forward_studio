// Vòng 25 — "Measured Cinema": thứ cảnh `stage` cần để quay như phim ban đêm mà vẫn ĐO được.
//   bối cảnh thật:   apartmentNight (mặt tiền chung cư nhiều tầng, cửa sổ có phòng thật bên trong nhờ interior mapping,
//                    ban công, cục nóng, mái hiên, phòng khám tầng trệt có phòng 3D thật sau kính) · rainStreet (phố mưa +
//                    tầng mây) — cả hai có phố ướt, đèn natri (SpotLight + nón sáng), cây, thành phố xa, trăng.
//   nhân vật/vật:    feline (mèo tỉ lệ thật, hai nửa thân xoay lệch pha → phản xạ lật mình, dáng dù, co chân tiếp đất)
//                    raindrop (hình theo đường kính: cầu → đáy dẹt → túi "dù" → vỡ) · hand (bàn tay ngửa)
//   dữ liệu ánh sáng: lightlabel (chữ mảnh + đường dẫn bám vật, viết ra dần) · ruler (thước vạch đúng tỉ lệ) · band (dải
//                    bất định A2) · arc (đường nét đứt — ngã ba dự đoán A6)
//   chất liệu sự thật: ghostify (myth/hypothesis = ma kính phát sáng mép; disputed = nét đứt nhấp nháy) · marey (bóng mờ)
// Tất định tuyệt đối: không Math.random, không đồng hồ — mọi "ngẫu nhiên" là hsh(i, seed).
import { volumetricSpotlight } from './props.js';

const HAS_DOM = typeof document !== 'undefined';
/** Ghép nhiều BufferGeometry (position/normal/uv, có index) thành một — tự viết, không cần import map "three" (chạy được
 *  cả trong node khi test). */
function mergeGeometries(list) {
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
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const sstep = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
const lerp = (a, b, t) => a + (b - a) * t;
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
const emis = (ctx, color, k = 1) => new ctx.THREE.MeshBasicMaterial({ color: new ctx.THREE.Color(ctx.C(color)).multiplyScalar(k), fog: false });

// ---------- texture vẽ bằng code (tất định) ----------
const cv = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return [c, c.getContext('2d')]; };
const texOf = (ctx, canvas, rx = 1, ry = 1, srgb = true) => {
  const t = new ctx.THREE.CanvasTexture(canvas); if (srgb) t.colorSpace = ctx.THREE.SRGBColorSpace;
  t.wrapS = t.wrapT = ctx.THREE.RepeatWrapping; t.repeat.set(rx, ry); t.anisotropy = 8; return t;
};
const rgb = (hex) => { const n = parseInt(hex.replace('#', ''), 16); return [(n >> 16) & 255, (n >> 8) & 255, n & 255]; };
function speckle(g, w, h, seed, n, a, sizeMax = 3) {
  for (let i = 0; i < n; i++) {
    const v = hsh(i, seed) > 0.5 ? 255 : 0;
    g.fillStyle = `rgba(${v},${v},${v},${a * hsh(i, seed + 1)})`;
    const s = 1 + hsh(i, seed + 2) * sizeMax; g.fillRect(hsh(i, seed + 3) * w, hsh(i, seed + 4) * h, s, s);
  }
}
const TEX = {};
function concreteTex(ctx, seed, base) {
  const key = `conc${seed}${base}`; if (TEX[key]) return TEX[key];
  if (!HAS_DOM) return null;
  const [c, g] = cv(512, 512); g.fillStyle = base; g.fillRect(0, 0, 512, 512);
  speckle(g, 512, 512, seed, 2600, 0.07, 3);
  for (let i = 0; i < 40; i++) {                                 // vệt mưa chảy dọc, loang bẩn
    const x = hsh(i, seed + 9) * 512, len = 60 + hsh(i, seed + 8) * 240, y = hsh(i, seed + 7) * 512;
    const gr = g.createLinearGradient(x, y, x, y + len); gr.addColorStop(0, 'rgba(0,0,0,0.10)'); gr.addColorStop(1, 'rgba(0,0,0,0)');
    g.fillStyle = gr; g.fillRect(x, y, 3 + hsh(i, seed + 6) * 8, len);
  }
  g.strokeStyle = 'rgba(0,0,0,0.28)'; g.lineWidth = 2;               // mạch tấm
  for (let k = 0; k <= 4; k++) { g.beginPath(); g.moveTo(0, k * 128); g.lineTo(512, k * 128); g.stroke(); }
  g.beginPath(); g.moveTo(256, 0); g.lineTo(256, 512); g.stroke();
  return (TEX[key] = c);
}
function asphaltCanvas(seed) {
  const [c, g] = cv(512, 512); g.fillStyle = '#1a1b1e'; g.fillRect(0, 0, 512, 512);
  speckle(g, 512, 512, seed, 9000, 0.12, 2);
  return c;
}
function puddleCanvas(seed) {                                      // roughnessMap: vũng nước = trơn (tối) → phản chiếu
  const [c, g] = cv(512, 512); g.fillStyle = '#a0a0a0'; g.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 22; i++) {
    const x = hsh(i, seed) * 512, y = hsh(i, seed + 1) * 512, r = 20 + hsh(i, seed + 2) * 70;
    const gr = g.createRadialGradient(x, y, 0, x, y, r); gr.addColorStop(0, 'rgba(10,10,10,0.95)'); gr.addColorStop(0.7, 'rgba(30,30,30,0.6)'); gr.addColorStop(1, 'rgba(160,160,160,0)');
    g.fillStyle = gr; g.beginPath(); g.ellipse(x, y, r * 1.6, r, hsh(i, seed + 3) * 3, 0, Math.PI * 2); g.fill();
  }
  speckle(g, 512, 512, seed + 5, 4000, 0.15, 2);
  return c;
}
function tileCanvas(seed, base) {
  const [c, g] = cv(256, 256); g.fillStyle = base; g.fillRect(0, 0, 256, 256); speckle(g, 256, 256, seed, 1200, 0.08, 2);
  g.strokeStyle = 'rgba(0,0,0,0.35)'; g.lineWidth = 2;
  for (let k = 0; k <= 4; k++) { g.beginPath(); g.moveTo(0, k * 64); g.lineTo(256, k * 64); g.stroke(); g.beginPath(); g.moveTo(k * 64, 0); g.lineTo(k * 64, 256); g.stroke(); }
  return c;
}
function radialCanvas(rgbStr, soft = 1) {
  const [c, g] = cv(128, 128); const gr = g.createRadialGradient(64, 64, 0, 64, 64, 64);
  gr.addColorStop(0, `rgba(${rgbStr},1)`); gr.addColorStop(0.25 * soft, `rgba(${rgbStr},0.5)`); gr.addColorStop(1, `rgba(${rgbStr},0)`);
  g.fillStyle = gr; g.fillRect(0, 0, 128, 128); return c;
}

// ---------- cửa sổ có phòng bên trong (interior mapping, instanced) ----------
// Mỗi cửa sổ là một mặt phẳng; shader bắn tia vào một hộp phòng ảo phía sau kính → thấy tường/sàn/trần + đèn trần +
// rèm, đổi phối cảnh đúng khi máy di chuyển (thứ làm mặt tiền "thật" khi camera bay dọc toà nhà).
// iData = (seed, lit 0/1, tông 0..1: ấm → TV lạnh, rèm 0..1)
function windowMaterial(ctx, { w, h, depth = 3.2, fog = 0.012, fogCol = '#05070c', kind = 'home' }) {
  const { THREE } = ctx;
  return new THREE.ShaderMaterial({
    uniforms: { uSize: { value: new THREE.Vector2(w, h) }, uDepth: { value: depth }, uFogD: { value: fog },
      uFogCol: { value: new THREE.Color(ctx.C(fogCol)) }, uClinic: { value: kind === 'clinic' ? 1 : 0 } },
    vertexShader: `attribute vec4 iData; varying vec3 vO; varying vec3 vCam; varying vec4 vData; varying float vDist;
      void main(){
        mat4 m = modelMatrix;
        #ifdef USE_INSTANCING
          m = modelMatrix * instanceMatrix;
        #endif
        vec4 wp = m * vec4(position, 1.);
        vO = position; vCam = (inverse(m) * vec4(cameraPosition, 1.)).xyz; vData = iData;
        vec4 mv = viewMatrix * wp; vDist = -mv.z; gl_Position = projectionMatrix * mv; }`,
    fragmentShader: `uniform vec2 uSize; uniform float uDepth, uFogD, uClinic; uniform vec3 uFogCol;
      varying vec3 vO; varying vec3 vCam; varying vec4 vData; varying float vDist;
      float h1(float n){ return fract(sin(n*127.1)*43758.5453); }
      void main(){
        vec3 o = vO; vec3 d = normalize(o - vCam); d.z = min(d.z, -1e-3);
        vec2 hs = uSize * .5;
        vec3 rmin = vec3(-hs.x*1.9, -hs.y*1.55, -uDepth), rmax = vec3(hs.x*1.9, hs.y*1.35, 0.);
        vec3 t1 = (rmin - o) / d, t2 = (rmax - o) / d, tf = max(t1, t2);
        float t = min(min(tf.x, tf.y), tf.z); vec3 p = o + d * t;
        float seed = vData.x, lit = vData.y, tint = vData.z, cur = vData.w;
        vec3 warm = mix(vec3(1., .58, .27), vec3(1., .80, .60), tint);
        if (tint > .86) warm = vec3(.50, .66, 1.);
        if (uClinic > .5) warm = vec3(.86, .95, 1.);
        vec3 col;
        if (tf.z <= min(tf.x, tf.y)) {
          col = mix(vec3(.58,.53,.47), vec3(.42,.40,.38), h1(seed*3.1));
          if (uClinic > .5) col = vec3(.62,.72,.72);
          vec2 q = p.xy;
          if (abs(q.x - (h1(seed) - .5) * hs.x) < hs.x * .18 && abs(q.y - hs.y * .3) < hs.y * .12) col *= .72;   // tranh nhỏ
          if (q.y < rmin.y + hs.y * .55 && abs(q.x - (h1(seed*5.) - .5) * hs.x) < hs.x * 1.1) col = vec3(.16,.12,.10) + h1(seed*7.) * .08; // sofa
        } else if (tf.y <= tf.x) {
          col = p.y < 0. ? vec3(.30,.21,.15) : vec3(.78,.75,.70);
          if (uClinic > .5 && p.y < 0.) col = vec3(.55,.6,.6);
        } else {
          col = vec3(.50,.46,.42) * .8;
        }
        vec3 L = vec3((h1(seed*2.)-.5)*hs.x, rmax.y - .05, -uDepth * .45);
        float att = 1. / (1. + 1.8 * dot(p - L, p - L));
        col *= lit > .5 ? warm * (.30 + 2.9 * att) : vec3(.018, .022, .03);
        float cx = abs(o.x) / hs.x;
        float curtain = step(.15, cur) * smoothstep(.62 - cur * .35, .66 - cur * .35, cx);
        col = mix(col, (lit > .5 ? warm * vec3(.95, .72, .55) * .62 : vec3(.025)), curtain * .93);
        float fr = pow(1. - abs(d.z), 4.);
        vec3 refl = mix(vec3(.015, .02, .035), vec3(.07, .08, .11), clamp(o.y / hs.y * .5 + .5, 0., 1.));
        col = mix(col, refl, .10 + .75 * fr);
        float fg = 1. - exp(-uFogD * uFogD * vDist * vDist);
        gl_FragColor = vec4(mix(col, uFogCol, fg), 1.);
      }`,
  });
}
function instanced(ctx, geo, mat, list, parent, cast = true) {
  const { THREE } = ctx;
  const im = new THREE.InstancedMesh(geo, mat, list.length), o = new THREE.Object3D();
  list.forEach((t, i) => {
    o.position.set(t[0], t[1], t[2]); o.rotation.set(t[3] || 0, t[4] || 0, t[5] || 0); o.scale.set(t[6] ?? 1, t[7] ?? 1, t[8] ?? 1);
    o.updateMatrix(); im.setMatrixAt(i, o.matrix);
  });
  im.instanceMatrix.needsUpdate = true; im.castShadow = cast; im.receiveShadow = true; parent.add(im); return im;
}

// ---------- mặt tiền ----------
/**
 * Mặt tiền nhiều tầng. Toạ độ: mặt trước tại z = o.z, tâm bề ngang x = o.x, sàn đường y = 0.
 * Tầng k (1 = trệt) có mặt sàn y = floorY(k): trệt 0, tầng k ≥ 2: gh + (k-2)·fh. Ban công ở các bay `balcony_bays`.
 */
export function facade(ctx, parent, o = {}) {
  const { THREE } = ctx;
  const seed = o.seed ?? 3, floors = o.floors ?? 10, fh = o.fh ?? 3.0, gh = o.gh ?? 4.2, bays = o.bays ?? 5, bw = o.bay_w ?? 3.4;
  const W = bays * bw, H = gh + (floors - 1) * fh + (o.parapet === false ? 0 : 0.9), z0 = o.z ?? 0, x0 = (o.x ?? 0) - W / 2;
  const root = new THREE.Group(); parent.add(root);
  const floorY = (k) => (k <= 1 ? 0 : gh + (k - 2) * fh);
  const bayX = (b) => x0 + (b + 0.5) * bw;
  const wallCol = o.color || ['#4b4640', '#3f4246', '#5a4a3e', '#3c3a37'][seed % 4];
  const ct = concreteTex(ctx, seed, wallCol);
  const wallMat = pmat(ctx, ct ? '#ffffff' : wallCol, { roughness: 0.93, ...(ct ? { map: texOf(ctx, ct, W / 6, H / 6) } : {}) });
  const depth = o.depth ?? 12;
  const box = (w, h, d, x, y, z) => { if (w <= 0 || h <= 0) return; const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), wallMat); m.position.set(x, y, z); m.castShadow = true; m.receiveShadow = true; root.add(m); };
  if (o.clinic) {                                    // chừa lỗ cho phòng khám 3D thật: tấm mặt tiền 0.4 m quanh lỗ + khối sau phòng
    const hx = x0 + (o.clinic.bay + 0.5) * bw, hw = bw - 0.4, hh = 2.85, t = 0.4;
    box(hx - hw / 2 - x0, H, t, (x0 + hx - hw / 2) / 2, H / 2, z0 - t / 2);
    box(x0 + W - (hx + hw / 2), H, t, (hx + hw / 2 + x0 + W) / 2, H / 2, z0 - t / 2);
    box(hw, H - hh, t, hx, hh + (H - hh) / 2, z0 - t / 2);
    box(W, H, depth - 4.2, x0 + W / 2, H / 2, z0 - 4.2 - (depth - 4.2) / 2);
  } else box(W, H, depth, x0 + W / 2, H / 2, z0 - depth / 2);
  const trim = pmat(ctx, '#2a2a2b', { roughness: 0.6, metalness: 0.4 });
  const ledge = pmat(ctx, '#6a645c', { roughness: 0.85 });
  // gờ sàn giữa các tầng + mái
  const bands = [];
  for (let k = 2; k <= floors; k++) bands.push([x0 + W / 2, floorY(k) - 0.08, z0 + 0.07]);
  bands.push([x0 + W / 2, H - 0.12, z0 + 0.1]);
  instanced(ctx, new THREE.BoxGeometry(W + 0.2, 0.16, 0.16), ledge, bands, root);
  const balcB = new Set(o.balcony_bays ?? [1, 3]);
  const wins = [], doors = [], frames = [], sills = [], acs = [];
  const ww = o.win_w ?? 1.5, wh = o.win_h ?? 1.7;
  for (let k = 2; k <= floors; k++) {
    for (let b = 0; b < bays; b++) {
      const id = k * 31 + b * 7 + seed * 101;
      const lit = hsh(id, 1) < (o.lit ?? 0.45) ? 1 : 0;
      const data = [hsh(id, 2) * 100, lit, hsh(id, 3), hsh(id, 4)];
      if (balcB.has(b)) {
        const dw = 1.2, dh = 2.25;
        doors.push({ t: [bayX(b), floorY(k) + dh / 2 + 0.05, z0 + 0.012], d: data, w: dw, h: dh });
        frames.push([bayX(b), floorY(k) + dh / 2 + 0.05, z0 + 0.03, 0, 0, 0, dw / ww, dh / wh, 1]);
      } else {
        wins.push({ t: [bayX(b), floorY(k) + 0.95 + wh / 2, z0 + 0.012], d: data });
        frames.push([bayX(b), floorY(k) + 0.95 + wh / 2, z0 + 0.03, 0, 0, 0, 1, 1, 1]);
        sills.push([bayX(b), floorY(k) + 0.9, z0 + 0.08]);
        if (hsh(id, 5) < (o.ac ?? 0.3)) acs.push([bayX(b) + (hsh(id, 6) > 0.5 ? 0.5 : -0.5) * ww, floorY(k) + 0.45, z0 + 0.26]);
      }
    }
  }
  const mkWins = (list, w, h, kind = 'home') => {
    if (!list.length) return;
    const geo = new THREE.PlaneGeometry(w, h);
    const arr = new Float32Array(list.length * 4); list.forEach((x, i) => arr.set(x.d, i * 4));
    geo.setAttribute('iData', new THREE.InstancedBufferAttribute(arr, 4));
    const m = windowMaterial(ctx, { w, h, fog: o.fog ?? 0.012, kind });
    const im = instanced(ctx, geo, m, list.map((x) => x.t), root, false); im.receiveShadow = false;
    im.userData.ndInstanced = true;
  };
  mkWins(wins, ww, wh); mkWins(doors, 1.2, 2.25);
  // khung cửa (4 thanh + đố giữa)
  const fw = 0.07;
  const fgeo = mergeGeometries([
    new THREE.BoxGeometry(ww + fw * 2, fw, 0.08).translate(0, wh / 2, 0), new THREE.BoxGeometry(ww + fw * 2, fw, 0.08).translate(0, -wh / 2, 0),
    new THREE.BoxGeometry(fw, wh, 0.08).translate(-ww / 2, 0, 0), new THREE.BoxGeometry(fw, wh, 0.08).translate(ww / 2, 0, 0),
    new THREE.BoxGeometry(0.04, wh, 0.05).translate(0, 0, 0)]);
  instanced(ctx, fgeo, trim, frames, root);
  if (sills.length) instanced(ctx, new THREE.BoxGeometry(ww + 0.25, 0.07, 0.2), ledge, sills, root);
  if (acs.length) {
    const acMat = pmat(ctx, '#8c8f92', { roughness: 0.5, metalness: 0.3 });
    instanced(ctx, new THREE.BoxGeometry(0.8, 0.55, 0.32), acMat, acs, root);
    instanced(ctx, new THREE.CylinderGeometry(0.2, 0.2, 0.02, 20).rotateX(Math.PI / 2), pmat(ctx, '#2c2e30', { roughness: 0.6 }),
      acs.map((a) => [a[0] + 0.12, a[1], a[2] + 0.165]), root, false);
  }
  // ban công: bản sàn + lan can thanh đứng
  const slabs = [], rails = [];
  const bd = o.balcony_d ?? 1.15, bwid = o.balcony_w ?? 2.6;
  for (let k = 2; k <= floors; k++) for (const b of balcB) {
    slabs.push([bayX(b), floorY(k) - 0.06, z0 + bd / 2]);
    rails.push([bayX(b), floorY(k), z0 + bd]);
  }
  if (slabs.length) {
    instanced(ctx, new THREE.BoxGeometry(bwid, 0.14, bd), ledge, slabs, root);
    const n = 15, parts = [new THREE.BoxGeometry(bwid, 0.05, 0.05).translate(0, 1.05, 0)];
    for (let i = 0; i <= n; i++) parts.push(new THREE.BoxGeometry(0.022, 1.0, 0.022).translate(-bwid / 2 + i * bwid / n, 0.52, 0));
    for (const s of [-1, 1]) {
      parts.push(new THREE.BoxGeometry(0.05, 0.05, bd).translate(s * bwid / 2, 1.05, -bd / 2));
      for (let i = 1; i < 6; i++) parts.push(new THREE.BoxGeometry(0.022, 1.0, 0.022).translate(s * bwid / 2, 0.52, -i * bd / 6));
    }
    instanced(ctx, mergeGeometries(parts), pmat(ctx, '#1c1d1f', { roughness: 0.35, metalness: 0.75 }), rails, root);
  }
  // tầng trệt: cửa hàng kính sáng + mái hiên vải
  const shops = [], shutters = [];
  if (o.storefront !== false) {
    for (let b = 0; b < bays; b++) {
      if (o.clinic && o.clinic.bay === b) continue;
      const id = b * 13 + seed * 7;
      if (hsh(id, 9) < (o.shop_open ?? 0.25)) shops.push({ t: [bayX(b), 1.75, z0 + 0.012], d: [hsh(id, 2) * 100, 1, 0.1 + hsh(id, 3) * 0.3, 0.6] });
      else shutters.push([bayX(b), 1.45, z0 + 0.03]);
    }
    mkWins(shops, bw - 0.6, 2.6);
    if (shutters.length) {                                          // cửa cuốn kim loại gợn ngang (đêm: cửa hàng đã đóng)
      let st = null;
      if (HAS_DOM) {
        const [c, g] = cv(64, 256); g.fillStyle = '#5b5e62'; g.fillRect(0, 0, 64, 256);
        for (let y = 0; y < 256; y += 8) { g.fillStyle = 'rgba(255,255,255,0.10)'; g.fillRect(0, y, 64, 2); g.fillStyle = 'rgba(0,0,0,0.28)'; g.fillRect(0, y + 5, 64, 3); }
        speckle(g, 64, 256, seed + 3, 500, 0.12, 2); st = texOf(ctx, c, 3, 6);
      }
      instanced(ctx, new THREE.PlaneGeometry(bw - 0.5, 2.9), pmat(ctx, st ? '#ffffff' : '#55585c', { roughness: 0.55, metalness: 0.6, ...(st ? { map: st } : {}) }), shutters, root, false);
      instanced(ctx, new THREE.BoxGeometry(bw - 0.3, 0.32, 0.3), pmat(ctx, '#3a3c3f', { roughness: 0.5, metalness: 0.6 }), shutters.map((t) => [t[0], 3.02, z0 + 0.15]), root);
    }
    const awn = pmat(ctx, ['#3a1d1d', '#1d2a22', '#22283a'][seed % 3], { roughness: 0.9, side: THREE.DoubleSide, sheen: 0.4 });
    const ag = new THREE.PlaneGeometry(bw - 0.3, 1.3).rotateX(-Math.PI / 2 + 0.45);
    instanced(ctx, ag, awn, shops.map((s) => [s.t[0], 3.45, z0 + 0.6]), root);
  }
  // phòng khám (tầng trệt): phòng 3D thật sau kính + biển đèn gắn tường
  let clinic = null;
  if (o.clinic) clinic = clinicRoom(ctx, root, { x: bayX(o.clinic.bay), z: z0, w: bw - 0.4, text: o.clinic.text || 'VET' });
  // ống thoát nước dọc mép
  const pipe = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.06, H, 10), trim);
  pipe.position.set(x0 + 0.25, H / 2, z0 + 0.12); root.add(pipe);
  return { root, W, H, x0, z0, floorY, bayX, clinic, top: H };
}

/** Phòng khám tầng trệt: hộp phòng thật (thấy cả người/vật đặt bên trong), kính trong, đèn trần, bàn khám, biển hộp đèn. */
function clinicRoom(ctx, parent, { x, z, w, text }) {
  const { THREE } = ctx;
  const g = new THREE.Group(); g.position.set(x, 0, z); parent.add(g);
  const D = 3.6, H = 3.2;
  const inner = pmat(ctx, '#8fa3a3', { roughness: 0.85, side: THREE.BackSide });
  const room = new THREE.Mesh(new THREE.BoxGeometry(w, H, D), inner); room.position.set(0, H / 2, -D / 2 - 0.01); room.receiveShadow = true; g.add(room);
  // cắt mặt trước của hộp: thay bằng kính → che mặt trước của BackSide bằng cách đẩy hộp ra sau (mặt trước nằm sau kính)
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(w, D), pmat(ctx, '#8b9495', { roughness: 0.35 }));
  floor.rotation.x = -Math.PI / 2; floor.position.set(0, 0.01, -D / 2); floor.receiveShadow = true; g.add(floor);
  const table = new THREE.Group(); table.position.set(0.2, 0, -1.6); g.add(table);
  // inox xước, ít phản chiếu: kim loại bóng (0.85) soi môi trường ấm của phố đêm thành mặt bàn nâu đỏ và bóng tiếp xúc
  // dưới con mèo đọc thành vũng máu (vòng 26) — giữ bàn khám xám lạnh dưới đèn phòng khám
  const steel = pmat(ctx, '#c4ccd1', { roughness: 0.45, metalness: 0.3, envMapIntensity: 0.45 });
  const top = new THREE.Mesh(new THREE.BoxGeometry(1.4, 0.06, 0.7), steel); top.position.y = 0.88; top.castShadow = true; top.receiveShadow = true; table.add(top);
  for (const sx of [-0.6, 0.6]) for (const sz of [-0.28, 0.28]) {
    const l = new THREE.Mesh(new THREE.CylinderGeometry(0.025, 0.025, 0.86, 10), steel); l.position.set(sx, 0.43, sz); table.add(l);
  }
  const lamp = new THREE.Mesh(new THREE.CylinderGeometry(0.35, 0.45, 0.12, 24), emis(ctx, '#e8f4ff', 3)); lamp.position.set(0.2, H - 0.1, -1.6); g.add(lamp);
  const pl = new THREE.PointLight('#dbeaff', 6, 0, 2); pl.position.set(0.2, H - 0.4, -1.4); pl.castShadow = true; pl.shadow.mapSize.set(512, 512); g.add(pl);
  const glass = new THREE.Mesh(new THREE.PlaneGeometry(w, 2.7), pmat(ctx, '#ffffff', { roughness: 0.04, transmission: 0.92, thickness: 0.02,
    ior: 1.5, transparent: true, opacity: 0.35, envMapIntensity: 1.4 }));
  glass.position.set(0, 1.4, 0.02); g.add(glass);
  const fr = pmat(ctx, '#202224', { roughness: 0.4, metalness: 0.6 });
  for (const sx of [-w / 2, w / 2]) { const b = new THREE.Mesh(new THREE.BoxGeometry(0.08, 2.8, 0.1), fr); b.position.set(sx, 1.4, 0.04); g.add(b); }
  const tb = new THREE.Mesh(new THREE.BoxGeometry(w, 0.1, 0.1), fr); tb.position.set(0, 2.78, 0.04); g.add(tb);
  // biển hộp đèn gắn tường (thuộc bối cảnh → hợp lệ; KHÔNG phải bảng chữ trôi nổi)
  const sign = new THREE.Group(); sign.position.set(0, 3.55, 0.18); g.add(sign);
  const box = new THREE.Mesh(new THREE.BoxGeometry(1.9, 0.62, 0.22), pmat(ctx, '#15181a', { roughness: 0.5 })); sign.add(box);
  if (ctx.textPlane) {
    const tp = ctx.textPlane({ text, px: 180, color: '#dff6ff', w: 1024, h: 320, weight: '700', font: ctx.labelFont || ctx.job.font_family }, 1.6, 0.5, sign, 0.18, 0, 0.115);
    tp.material.color.setScalar(2.2); tp.material.fog = false;
    delete tp.userData.text;                                         // biển bối cảnh: không thuộc chữ cần đọc của QA
  }
  const cross = new THREE.Group(); cross.position.set(-0.62, 0, 0.115); sign.add(cross);
  const cm = emis(ctx, '#53e0a6', 2.6);
  cross.add(new THREE.Mesh(new THREE.PlaneGeometry(0.34, 0.11), cm)); cross.add(new THREE.Mesh(new THREE.PlaneGeometry(0.11, 0.34), cm));
  if (ctx.glow) ctx.glow('#bff0ff', 2.4, sign, 0, 0, 0.3, 0.35);
  return { g, table: { x: x + 0.2, y: 0.91, z: z - 1.6 }, door: { x, z: z + 0.3 } };
}

// ---------- phố ----------
/** Vỉa hè (z: z0 → z0+sw), lề, mặt đường ướt (→ z0+sw+rd), vỉa hè đối diện. Đèn natri ở `lamps` (toạ độ x). */
export function street(ctx, parent, o = {}) {
  const { THREE } = ctx;
  const seed = o.seed ?? 5, x0 = o.x0 ?? -40, x1 = o.x1 ?? 40, z0 = o.z ?? 0, sw = o.sidewalk ?? 3.2, rd = o.road ?? 7.5, L = x1 - x0;
  const root = new THREE.Group(); parent.add(root);
  const tc = HAS_DOM ? tileCanvas(seed, '#5d5a55') : null;
  const swMat = pmat(ctx, tc ? '#9a9690' : '#3e3c39', { roughness: 0.55, ...(tc ? { map: texOf(ctx, tc, L / 2.4, sw / 2.4) } : {}) });
  const swalk = new THREE.Mesh(new THREE.BoxGeometry(L, 0.15, sw), swMat); swalk.position.set((x0 + x1) / 2, 0.075, z0 + sw / 2); swalk.receiveShadow = true; root.add(swalk);
  const curb = new THREE.Mesh(new THREE.BoxGeometry(L, 0.17, 0.25), pmat(ctx, '#77736d', { roughness: 0.6 })); curb.position.set((x0 + x1) / 2, 0.085, z0 + sw); curb.receiveShadow = true; root.add(curb);
  const ac = HAS_DOM ? asphaltCanvas(seed) : null, pc = HAS_DOM ? puddleCanvas(seed) : null;
  const road = new THREE.Mesh(new THREE.PlaneGeometry(L, rd + 40), pmat(ctx, ac ? '#ffffff' : '#18191c', {
    roughness: 0.42, clearcoat: o.wet === false ? 0 : 0.75, clearcoatRoughness: 0.08,
    ...(ac ? { map: texOf(ctx, ac, L / 6, (rd + 40) / 6) } : {}), ...(pc ? { roughnessMap: texOf(ctx, pc, L / 9, (rd + 40) / 9, false) } : {}) }));
  road.rotation.x = -Math.PI / 2; road.position.set((x0 + x1) / 2, 0, z0 + sw + (rd + 40) / 2); road.receiveShadow = true; root.add(road);
  const dash = []; for (let x = x0; x < x1; x += 6) dash.push([x, 0.005, z0 + sw + rd / 2, -Math.PI / 2, 0, 0]);
  instanced(ctx, new THREE.PlaneGeometry(3, 0.14), pmat(ctx, '#bdb7a8', { roughness: 0.6 }), dash, root, false);
  // đèn đường natri
  const lamps = [];
  const lampCol = o.lamp_color || '#ffad5e';
  const pole = pmat(ctx, '#1b1c1e', { roughness: 0.45, metalness: 0.7 });
  const glowT = HAS_DOM ? texOf(ctx, radialCanvas('255,190,120'), 1, 1) : null;
  (o.lamps || [-14, 0, 14]).forEach((lx, i) => {
    const lz = z0 + sw - 0.45, hgt = 6.2;
    const pm = new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.1, hgt, 12), pole); pm.position.set(lx, hgt / 2, lz); pm.castShadow = true; root.add(pm);
    const arm = new THREE.Mesh(new THREE.BoxGeometry(0.08, 0.08, 1.5), pole); arm.position.set(lx, hgt - 0.05, lz + 0.7); root.add(arm);
    const head = new THREE.Mesh(new THREE.BoxGeometry(0.42, 0.14, 0.7), pole); head.position.set(lx, hgt - 0.12, lz + 1.35); root.add(head);
    const lens = new THREE.Mesh(new THREE.PlaneGeometry(0.34, 0.6), emis(ctx, lampCol, 4.5)); lens.rotation.x = Math.PI / 2; lens.position.set(lx, hgt - 0.2, lz + 1.35); root.add(lens);
    const sp = new THREE.SpotLight(lampCol, o.lamp_intensity ?? 110, 0, 0.95, 0.65, 2);
    sp.position.set(lx, hgt - 0.25, lz + 1.35); sp.target.position.set(lx, 0, lz + 1.6); root.add(sp); root.add(sp.target);
    sp.castShadow = i < (o.lamp_shadows ?? 2); sp.shadow.mapSize.set(1024, 1024); sp.shadow.bias = -0.0004; sp.shadow.radius = 4;
    if (ctx.glow) ctx.glow(lampCol, 1.6, root, lx, hgt - 0.28, lz + 1.35, 0.85);
    volumetricSpotlight(ctx, { parent: root, x: lx, y: 0, z: lz + 1.5, rTop: 0.16, rBot: 2.3, h: hgt - 0.3, color: lampCol, opacity: o.cone ?? 0.05, pool: true });
    if (glowT) {                                               // vệt phản chiếu trên mặt đường ướt (kéo dài về phía máy)
      const rm = new THREE.Mesh(new THREE.PlaneGeometry(1.1, 6.5), new THREE.MeshBasicMaterial({ map: glowT, color: new THREE.Color(lampCol).multiplyScalar(0.9),
        transparent: true, opacity: 0.55, depthWrite: false, blending: THREE.AdditiveBlending, fog: false }));
      rm.rotation.x = -Math.PI / 2; rm.position.set(lx, 0.012, lz + 4.6); rm.userData.ndSkip = true; root.add(rm);
    }
    lamps.push({ x: lx, y: hgt, z: lz + 1.35 });
  });
  // cây trên vỉa hè (bóng tối, ánh đèn hắt)
  const leaf = pmat(ctx, '#1a2619', { roughness: 0.95 }), bark = pmat(ctx, '#20170f', { roughness: 0.95 });
  (o.trees || []).forEach((tx, i) => {
    const t = new THREE.Group(); t.position.set(tx, 0, z0 + sw - 1.1); root.add(t);
    const tr = new THREE.Mesh(new THREE.CylinderGeometry(0.09, 0.14, 3.2, 8), bark); tr.position.y = 1.6; tr.castShadow = true; t.add(tr);
    for (let k = 0; k < 7; k++) {
      const r = 0.7 + hsh(i * 9 + k, seed) * 0.6;
      const m = new THREE.Mesh(new THREE.IcosahedronGeometry(r, 1), leaf);
      m.position.set((hsh(k, i + 1) - 0.5) * 1.6, 3.4 + hsh(k, i + 2) * 1.4, (hsh(k, i + 3) - 0.5) * 1.4); m.castShadow = true; t.add(m);
    }
  });
  return { root, lamps, top: z0 + sw };
}

/** Thành phố xa: khối nhà có cửa sổ sáng (emissive) mờ trong sương + trăng. */
export function skyline(ctx, parent, o = {}) {
  const { THREE } = ctx;
  const seed = o.seed ?? 8, z = o.z ?? -90, x0 = o.x0 ?? -120, x1 = o.x1 ?? 120;
  const root = new THREE.Group(); parent.add(root);
  let winTex = null;
  if (HAS_DOM) {
    const [c, g] = cv(256, 512); g.fillStyle = '#000'; g.fillRect(0, 0, 256, 512);
    for (let r = 0; r < 64; r++) for (let k = 0; k < 16; k++) if (hsh(r * 17 + k, seed) < 0.22) {
      const a = 0.4 + hsh(r * 3 + k, seed + 1) * 0.6; g.fillStyle = `rgba(255,${170 + Math.round(hsh(r + k, seed + 2) * 60)},110,${a})`; g.fillRect(k * 16 + 4, r * 8 + 2, 7, 4);
    }
    winTex = texOf(ctx, c, 1, 1);
  }
  let x = x0, i = 0;
  while (x < x1 && i < 80) {
    const w = 8 + hsh(i, seed) * 14, h = 20 + hsh(i, seed + 3) * 70, d = 10 + hsh(i, seed + 5) * 10;
    const mat = new THREE.MeshStandardMaterial({ color: '#07080b', roughness: 0.9, ...(winTex ? { emissive: '#ffffff', emissiveMap: winTex, emissiveIntensity: 0.9 } : {}) });
    if (winTex) { mat.emissiveMap = winTex.clone(); mat.emissiveMap.repeat.set(w / 16, h / 32); mat.emissiveMap.offset.set(hsh(i, seed + 7), hsh(i, seed + 8)); mat.emissiveMap.needsUpdate = true; }
    const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat); b.position.set(x + w / 2, h / 2, z - hsh(i, seed + 9) * 40); root.add(b);
    x += w + hsh(i, seed + 11) * 3; i++;
  }
  if (o.moon !== false && ctx.glow) {
    const mp = o.moon || [-30, 70, z - 60];
    const disc = new THREE.Mesh(new THREE.CircleGeometry(3.2, 32), emis(ctx, '#e9eefc', 1.6)); disc.position.set(...mp); disc.userData.billboard = true; root.add(disc);
    ctx.glow('#9fb4ff', 30, root, mp[0], mp[1], mp[2] + 1, 0.4);
  }
  return { root };
}

// ---------- mưa + mây ----------
/** Trường mưa: các vệt thẳng (LineSegments) rơi theo frame trong hộp `box` [[x0,y0,z0],[x1,y1,z1]]. update(f). */
export function rainField(ctx, parent, o = {}) {
  const { THREE } = ctx;
  const [[ax, ay, az], [bx, by, bz]] = o.box || [[-10, 0, -2], [10, 20, 14]];
  const n = o.n ?? 2500, len = o.len ?? 0.55, v = o.speed ?? 9, fps = ctx.fps || 30;
  const pos = new Float32Array(n * 6), base = [];
  for (let i = 0; i < n; i++) base.push([ax + hsh(i, 1) * (bx - ax), hsh(i, 2), az + hsh(i, 3) * (bz - az), 0.8 + hsh(i, 4) * 0.4]);
  const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  const m = new THREE.LineBasicMaterial({ color: new THREE.Color(o.color || '#c9d8ff').multiplyScalar(o.bright ?? 1.1), transparent: true, opacity: o.opacity ?? 0.38, depthWrite: false });
  const ls = new THREE.LineSegments(geo, m); ls.frustumCulled = false; ls.userData.ndSkip = true; parent.add(ls);
  const H = by - ay;
  const update = (f) => {
    const t = f / fps;
    for (let i = 0; i < n; i++) {
      const [x, ph, z, k] = base[i];
      const y = ay + ((((ph * H) - t * v * k) % H) + H) % H;
      pos.set([x, y, z, x - 0.02, y - len * k, z], i * 6);
    }
    geo.attributes.position.needsUpdate = true;
  };
  update(0);
  return { ls, update };
}
/** Tầng mây: các mặt phẳng ngang nhiễu fbm (alpha), mặt dưới hắt ánh cam của thành phố. */
export function cloudDeck(ctx, parent, o = {}) {
  const { THREE } = ctx;
  if (!HAS_DOM) return { root: new THREE.Group() };
  const root = new THREE.Group(); parent.add(root);
  const y0 = o.y ?? 140, layers = o.layers ?? 8, span = o.span ?? 400, seed = o.seed ?? 4;
  for (let l = 0; l < layers; l++) {
    const [c, g] = cv(512, 512); const img = g.createImageData(512, 512);
    const noise = (x, y, s) => { const xi = Math.floor(x), yi = Math.floor(y), xf = x - xi, yf = y - yi;
      const a = hsh(xi * 57 + yi * 131, s), b = hsh((xi + 1) * 57 + yi * 131, s), cc = hsh(xi * 57 + (yi + 1) * 131, s), d = hsh((xi + 1) * 57 + (yi + 1) * 131, s);
      const u = xf * xf * (3 - 2 * xf), v = yf * yf * (3 - 2 * yf); return lerp(lerp(a, b, u), lerp(cc, d, u), v); };
    for (let y = 0; y < 512; y++) for (let x = 0; x < 512; x++) {
      let a = 0, amp = 0.5, fq = 4 / 512;
      for (let k = 0; k < 5; k++) { a += amp * noise(x * fq, y * fq, seed + l * 7 + k); amp *= 0.5; fq *= 2; }
      const al = sstep(0.38, 0.78, a) * 0.85; const i = (y * 512 + x) * 4;
      img.data[i] = 255; img.data[i + 1] = 255; img.data[i + 2] = 255; img.data[i + 3] = Math.round(al * 255);
    }
    g.putImageData(img, 0, 0);
    const t = texOf(ctx, c, 2, 2);
    const under = new THREE.Color(o.under || '#ff9a5a').multiplyScalar(0.035 + 0.012 * (layers - l));
    const m = new THREE.MeshBasicMaterial({ map: t, color: under.add(new THREE.Color('#151a26')), transparent: true, opacity: 0.55, depthWrite: false, side: THREE.DoubleSide, fog: true });
    const p = new THREE.Mesh(new THREE.PlaneGeometry(span, span), m); p.rotation.x = -Math.PI / 2; p.rotation.z = l * 0.7;
    p.position.set((l % 3 - 1) * 13, y0 + l * (o.gap ?? 4), -20 + (l % 2) * 9); p.userData.ndSkip = true; root.add(p);
  }
  return { root };
}

// ---------- bộ bối cảnh cho stage ----------
/** set "apartment_night": chung cư + hàng xóm + phố + thành phố xa. Trả {root, base, info} cho stage.js. */
export function apartmentNight(ctx, o = {}) {
  const { THREE } = ctx;
  const root = new THREE.Group(); ctx.world.add(root);
  const floors = o.floors ?? 10, bays = o.bays ?? 5, bw = o.bay_w ?? 3.4;
  const main = facade(ctx, root, { x: 0, z: 0, floors, bays, bay_w: bw, seed: o.seed ?? 3, lit: o.lit ?? 0.45, balcony_bays: o.balcony_bays ?? [1, 3], fog: o.fog });
  const W = main.W;
  facade(ctx, root, { x: -W / 2 - 9, z: -0.4, floors: floors - 2, bays: 5, bay_w: 3.6, seed: (o.seed ?? 3) + 4, lit: 0.35, balcony_bays: [], fog: o.fog });
  const right = facade(ctx, root, { x: W / 2 + 8.5, z: -0.2, floors: Math.max(4, floors - 4), bays: 5, bay_w: 3.4, seed: (o.seed ?? 3) + 9, lit: 0.4,
    balcony_bays: [2], fog: o.fog, clinic: o.clinic ? (typeof o.clinic === 'object' ? o.clinic : { bay: o.clinic_bay ?? 1, text: o.clinic_text || 'VET' }) : null });
  const st = street(ctx, root, { x0: -60, x1: 60, z: 0, lamps: o.lamps || [-15, -2, 11, 24, 37], trees: o.trees || [-9, 6, 30], seed: o.seed ?? 5 });
  skyline(ctx, root, { z: -70, seed: 8 });
  // dãy nhà đối diện (sau lưng máy khi quay ngược) — thấp hơn, tối hơn
  // vòng 26: `opposite: false` bỏ dãy đối diện — cho góc lùi xa nhìn trọn mặt tiền (dãy này luôn sau lưng máy, chỉ che)
  if (o.opposite !== false) {
    const opp = facade(ctx, root, { x: 0, z: 14.5, floors: 6, bays: 12, bay_w: 3.5, seed: 21, lit: 0.3, balcony_bays: [], fog: o.fog, storefront: true });
    opp.root.rotation.y = Math.PI; opp.root.position.set(0, 0, 14.5 * 2 + 0.0);
  }
  const rain = o.rain ? rainField(ctx, root, { box: o.rain.box || [[-12, 0, -1], [12, 32, 12]], n: o.rain.n ?? 2600, speed: 9, len: 0.5, opacity: o.rain.opacity ?? 0.32 }) : null;
  const info = { floorY: main.floorY, bayX: main.bayX, height: main.H, W, clinic: right.clinic };
  return { root, base: 0, info, tick: (f) => { if (rain) rain.update(f); }, frame: { elev: 6, margin: 1.1 } };
}
/** set "rain_street": phố mưa ban đêm (một mặt tiền thấp) + tầng mây ở độ cao `cloud_y` + mưa. */
export function rainStreet(ctx, o = {}) {
  const { THREE } = ctx;
  const root = new THREE.Group(); ctx.world.add(root);
  facade(ctx, root, { x: 0, z: 0, floors: o.floors ?? 6, bays: 8, bay_w: 3.4, seed: o.seed ?? 12, lit: 0.42, balcony_bays: [2, 5], fog: o.fog });
  street(ctx, root, { x0: -60, x1: 60, z: 0, lamps: o.lamps || [-10, 4, 18], trees: [-4, 12], seed: o.seed ?? 6 });
  skyline(ctx, root, { z: -60, seed: 4, moon: false });
  const clouds = cloudDeck(ctx, root, { y: o.cloud_y ?? 160, layers: o.cloud_layers ?? 5, gap: o.cloud_gap ?? 4, span: 600 });
  const rain = rainField(ctx, root, { box: o.rain_box || [[-9, 0, -1], [9, o.rain_top ?? 40, 12]], n: o.rain_n ?? 3200, speed: o.rain_speed ?? 9, len: 0.6, opacity: 0.36 });
  const rainHigh = o.high_rain === false ? null : rainField(ctx, root, { box: [[-14, 40, -6], [14, o.cloud_y ?? 160, 16]], n: 2600, speed: 9, len: 1.2, opacity: 0.26 });
  // luồng gió bốc lên trong mây dông (mưa đá): vệt sáng đi LÊN (speed âm), đuôi ở dưới — set_opts.updraft {box, n, speed, len, opacity}
  const U = o.updraft;
  const up = U ? rainField(ctx, root, { box: U.box || [[-6, o.cloud_y ?? 160, -4], [6, (o.cloud_y ?? 160) + 300, 10]], n: U.n ?? 4000,
    speed: -(U.speed ?? 14), len: U.len ?? 2.2, opacity: U.opacity ?? 0.3, color: U.color || '#b9c9ff' }) : null;
  return { root, base: 0, info: { cloudY: o.cloud_y ?? 160 }, tick: (f) => { rain.update(f); if (rainHigh) rainHigh.update(f); if (up) up.update(f); }, frame: { elev: 6 }, clouds };
}

// ---------- mèo (feline) ----------
// Trục: đầu về +x, lưng +y. Hai nửa thân (trước/sau) xoay quanh trục sống lưng độc lập → phản xạ lật mình đúng mô tả
// (nửa trước xoay trước với chân trước co, chân sau duỗi; rồi nửa sau theo) + gập eo (bend) + đuôi quay bù.
function tabbyCanvas(seed, base, stripe, belly) {
  const [c, g] = cv(512, 256);
  const [br, bg, bb] = rgb(base), [sr, sg, sb] = rgb(stripe), [lr, lg, lb] = rgb(belly);
  const img = g.createImageData(512, 256);
  for (let y = 0; y < 256; y++) for (let x = 0; x < 512; x++) {
    const u = x / 512, v = y / 256;                               // u quanh thân (0.5 = lưng), v dọc sống lưng
    const dors = Math.cos((u - 0.5) * Math.PI * 2) * 0.5 + 0.5;   // 1 ở lưng, 0 ở bụng
    const wav = Math.sin(v * 42 + Math.sin(u * 18 + seed) * 1.6 + hsh(Math.floor(v * 40), seed) * 2.0);
    const st = sstep(0.35, 0.8, wav) * sstep(0.25, 0.65, dors);
    const n = (hsh(x * 7 + y * 13, seed) - 0.5) * 18;
    const k = sstep(0.15, 0.45, dors);
    const i = (y * 512 + x) * 4;
    img.data[i] = clamp(lerp(lr, lerp(br, sr, st), k) + n, 0, 255);
    img.data[i + 1] = clamp(lerp(lg, lerp(bg, sg, st), k) + n, 0, 255);
    img.data[i + 2] = clamp(lerp(lb, lerp(bb, sb, st), k) + n, 0, 255);
    img.data[i + 3] = 255;
  }
  g.putImageData(img, 0, 0); return c;
}
function eyeCanvas() {
  const [c, g] = cv(128, 128);
  const gr = g.createRadialGradient(64, 64, 4, 64, 64, 64); gr.addColorStop(0, '#f6d36a'); gr.addColorStop(0.7, '#c88a2c'); gr.addColorStop(1, '#5a3a12');
  g.fillStyle = gr; g.fillRect(0, 0, 128, 128);
  g.fillStyle = '#050505'; g.beginPath(); g.ellipse(64, 64, 11, 40, 0, 0, Math.PI * 2); g.fill();
  return c;
}
function furCanvas(seed) {                                            // sợi lông: chấm nhỏ dày, alpha theo độ cao (alphaTest)
  const [c, g] = cv(256, 256); const img = g.createImageData(256, 256);
  for (let i = 0; i < 256 * 256; i++) { const v = Math.round(255 * Math.pow(hsh(i, seed), 0.8)); img.data.set([v, v, v, 255], i * 4); }
  g.putImageData(img, 0, 0); return c;
}
const smoothPts = (xs, ys, x) => {                                    // nội suy Catmull-Rom 1D qua điểm điều khiển
  if (x <= xs[0]) return ys[0];
  if (x >= xs[xs.length - 1]) return ys[ys.length - 1];
  let i = 0; while (x > xs[i + 1]) i++;
  const t = (x - xs[i]) / (xs[i + 1] - xs[i]);
  const p0 = ys[Math.max(0, i - 1)], p1 = ys[i], p2 = ys[i + 1], p3 = ys[Math.min(ys.length - 1, i + 2)];
  return 0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t * t * t);
};
/**
 * Mèo tỉ lệ thật (dài ~0.5 m). Thân là MỘT ống liền dọc sống lưng, biến dạng mỗi frame:
 *   xoắn θ(x) nội suy giữa nửa sau (twist_rear) và nửa trước (twist_front) — đúng mô tả phản xạ lật mình (mỗi nửa thân xoay
 *   quanh trục riêng) — rồi gập eo (bend, gập về phía bụng). Chân/đầu/đuôi gắn vào khung của thân tại x của chúng.
 * Look cinema: lông vỏ nhiều lớp (shell fur) + sheen + vân mướp. Kênh: righting 0..1 (tự sinh cả chuỗi), twist_front,
 * twist_rear, bend, tuck_front, tuck_rear, reach, spread, flex, tail, tail_swing, head_turn, ears_back, crouch.
 */
export function feline(ctx, p = {}) {
  const { THREE } = ctx;
  const cin = isCinema(ctx);
  const root = new THREE.Group(); ctx.world.add(root);
  const body = new THREE.Group(); root.add(body);
  body.scale.setScalar(p.size ?? 1);
  const col = { base: '#9a8c7c', stripe: '#463b31', belly: '#e9dfcf', ...(typeof p.color === 'object' ? p.color : {}) };
  if (typeof p.color === 'string') col.base = ctx.C(p.color);
  const tt = HAS_DOM ? texOf(ctx, tabbyCanvas(p.seed ?? 3, col.base, col.stripe, col.belly), 1, 1) : null;
  if (tt) { tt.wrapS = THREE.RepeatWrapping; tt.wrapT = THREE.ClampToEdgeWrapping; }
  const sheenC = new THREE.Color('#d9ccb8');
  const FUR = { roughness: 0.95, sheen: 0.55, sheenRoughness: 0.85, sheenColor: sheenC, envMapIntensity: 0.6 };
  const fur = pmat(ctx, tt ? '#ffffff' : col.base, { ...FUR, ...(tt ? { map: tt } : {}) });
  const furPlain = pmat(ctx, col.base, FUR);
  const furLight = pmat(ctx, col.belly, { ...FUR, sheenColor: new THREE.Color('#ffffff') });
  const furDark = pmat(ctx, col.stripe, FUR);
  const pink = pmat(ctx, '#c98a86', { roughness: 0.45 });
  const mesh = (geo, m, parent, x = 0, y = 0, z = 0) => { const me = new THREE.Mesh(geo, m); me.position.set(x, y, z); me.castShadow = true; me.receiveShadow = true; parent.add(me); return me; };

  // ---- thân: ống tham số dọc x
  const NR = 46, NSg = 30, X0 = -0.215, X1 = 0.215;
  const PX = [-0.215, -0.2, -0.165, -0.125, -0.07, -0.01, 0.05, 0.1, 0.145, 0.185, 0.215];
  const PRY = [0.0, 0.058, 0.088, 0.097, 0.09, 0.084, 0.095, 0.1, 0.082, 0.056, 0.044];
  const PRZ = [0.0, 0.054, 0.077, 0.084, 0.077, 0.071, 0.077, 0.079, 0.066, 0.047, 0.039];
  const PYO = [0.0, 0.006, 0.012, 0.014, 0.006, -0.004, -0.004, -0.004, 0.012, 0.036, 0.052];
  const nv = NR * (NSg + 1), base = new Float32Array(nv * 3), uv = new Float32Array(nv * 2);
  for (let i = 0; i < NR; i++) {
    const v = i / (NR - 1), x = X0 + (X1 - X0) * v;
    const ry = Math.max(0, smoothPts(PX, PRY, x)), rz = Math.max(0, smoothPts(PX, PRZ, x)), yo = smoothPts(PX, PYO, x);
    for (let j = 0; j <= NSg; j++) {
      const a = (j / NSg) * Math.PI * 2, cy = Math.cos(a), sz = Math.sin(a);
      const k = i * (NSg + 1) + j, bellyK = cy < 0 ? 0.9 : 1;
      base.set([x, yo + ry * cy * bellyK, rz * sz], k * 3);
      uv.set([(0.5 + a / (Math.PI * 2)) % 1 + (j === NSg ? 1 : 0) * 0, v], k * 2);
    }
  }
  for (let i = 0; i < NR; i++) uv[(i * (NSg + 1) + NSg) * 2] = 1.5;      // đường nối UV cuối vòng (u = 0.5 + 1)
  const idx = [];
  for (let i = 0; i < NR - 1; i++) for (let j = 0; j < NSg; j++) {
    const a = i * (NSg + 1) + j, b = a + NSg + 1;
    idx.push(a, b, a + 1, b, b + 1, a + 1);
  }
  const torsoGeo = new THREE.BufferGeometry();
  const pos = new Float32Array(base);
  torsoGeo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  torsoGeo.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); torsoGeo.setIndex(idx); torsoGeo.computeVertexNormals();
  const torso = mesh(torsoGeo, fur, body); torso.frustumCulled = false;
  // lông vỏ (chỉ look cinema): K lớp đẩy theo pháp tuyến, alphaTest tăng dần → ngọn lông thưa
  const shells = [];
  if (cin && HAS_DOM && p.fur !== false) {
    const ft = texOf(ctx, furCanvas(p.seed ?? 3), 6, 3, false);
    const K = 6, H = p.fur_len ?? 0.012;
    for (let k = 1; k <= K; k++) {
      const g2 = new THREE.BufferGeometry();
      g2.setAttribute('position', new THREE.BufferAttribute(new Float32Array(pos.length), 3)); g2.setAttribute('uv', torsoGeo.attributes.uv);
      g2.setAttribute('normal', torsoGeo.attributes.normal); g2.setIndex(idx);
      const m2 = new THREE.MeshStandardMaterial({ map: tt, color: tt ? '#ffffff' : col.base, alphaMap: ft, alphaTest: 0.25 + 0.6 * (k / K), transparent: false,
        roughness: 0.9, envMapIntensity: ctx.look3d.env ?? 1 });
      m2.color.multiplyScalar(0.92 + 0.08 * k / K);
      const sm = new THREE.Mesh(g2, m2); sm.castShadow = false; sm.receiveShadow = true; sm.frustumCulled = false; sm.userData.ndSkip = true; body.add(sm);
      shells.push({ sm, off: H * k / K });
    }
  }

  // ---- khung biến dạng: xoắn θ(x) rồi gập φ(x) quanh gốc
  const st = { tf: 0, tr: 0, beta: 0 };
  const thetaAt = (x) => { const s = sstep(-0.075, 0.075, x); return (st.tr + (st.tf - st.tr) * s) * Math.PI / 180; };
  const phiAt = (x) => -(st.beta * Math.PI / 180) / 2 * clamp(x / 0.09, -1, 1);
  const xf = (x, y, z, out) => {                                          // điểm thân-cục bộ → thân đã biến dạng
    const th = thetaAt(x), c = Math.cos(th), s = Math.sin(th);
    const y1 = y * c - z * s, z1 = y * s + z * c;
    const ph = phiAt(x), cp = Math.cos(ph), sp = Math.sin(ph);
    out[0] = x * cp - y1 * sp; out[1] = x * sp + y1 * cp; out[2] = z1; return out;
  };
  const qTmp = new THREE.Quaternion(), qx = new THREE.Quaternion(), qz = new THREE.Quaternion(), AX = new THREE.Vector3(1, 0, 0), AZ = new THREE.Vector3(0, 0, 1);
  const anchors = [];
  const anchor = (x, y, z) => { const g = new THREE.Group(); body.add(g); anchors.push({ g, x, y, z }); return g; };
  const placeAnchors = () => {
    const o = [0, 0, 0];
    for (const a of anchors) {
      xf(a.x, a.y, a.z, o); a.g.position.set(o[0], o[1], o[2]);
      qx.setFromAxisAngle(AX, thetaAt(a.x)); qz.setFromAxisAngle(AZ, phiAt(a.x)); a.g.quaternion.copy(qTmp.copy(qz).multiply(qx));
    }
  };
  const deformTorso = () => {
    const o = [0, 0, 0];
    for (let k = 0; k < nv; k++) { xf(base[k * 3], base[k * 3 + 1], base[k * 3 + 2], o); pos.set(o, k * 3); }
    torsoGeo.attributes.position.needsUpdate = true; torsoGeo.computeVertexNormals();
    if (shells.length) {
      const n = torsoGeo.attributes.normal.array;
      for (const sh of shells) {
        const a = sh.sm.geometry.attributes.position.array;
        for (let k = 0; k < nv * 3; k++) a[k] = pos[k] + n[k] * sh.off;
        sh.sm.geometry.attributes.position.needsUpdate = true;
      }
    }
  };

  // ---- đầu
  const headA = anchor(0.2, 0.05, 0);
  const J = { head: new THREE.Group() }; J.head.position.set(0.055, 0.028, 0); headA.add(J.head);
  J.head.scale.setScalar(0.88);
  const skull = new THREE.SphereGeometry(0.052, 36, 24); skull.scale(1.05, 0.9, 1.0);
  mesh(skull, furPlain, J.head);
  const fore = new THREE.SphereGeometry(0.03, 20, 14); fore.scale(1.2, 0.6, 1.3); mesh(fore, furDark, J.head, 0.006, 0.03, 0);   // "chữ M" trán mướp
  for (const z of [-0.027, 0.027]) mesh(new THREE.SphereGeometry(0.031, 24, 16), furPlain, J.head, 0.02, -0.016, z);
  const muz = new THREE.SphereGeometry(0.024, 24, 16); muz.scale(1.0, 0.8, 1.15); mesh(muz, furLight, J.head, 0.045, -0.021, 0);
  mesh(new THREE.SphereGeometry(0.0072, 14, 10), pink, J.head, 0.067, -0.009, 0).scale.set(0.9, 0.7, 1.35);
  const chin = new THREE.SphereGeometry(0.016, 16, 12); mesh(chin, furLight, J.head, 0.036, -0.04, 0);
  J.ears = [];
  for (const sz of [-1, 1]) {
    const e = new THREE.Group(); e.position.set(-0.008, 0.038, sz * 0.027); J.head.add(e);
    const cg = new THREE.ConeGeometry(0.023, 0.05, 20, 1, false); cg.scale(1, 1, 0.42); cg.translate(0, 0.022, 0);
    mesh(cg, furPlain, e);
    const ig = new THREE.ConeGeometry(0.015, 0.035, 16); ig.scale(1, 1, 0.25); ig.translate(0.006, 0.018, 0); mesh(ig, pink, e);
    J.ears.push({ e, sz });
  }
  const et = HAS_DOM ? texOf(ctx, eyeCanvas(), 1, 1) : null;
  const eyeM = pmat(ctx, et ? '#ffffff' : '#d9a23a', { roughness: 0.06, clearcoat: 1, clearcoatRoughness: 0.02, ...(et ? { map: et } : {}) });
  for (const sz of [-1, 1]) {
    const eg = new THREE.SphereGeometry(0.0128, 24, 16); eg.rotateY(-Math.PI / 2);
    const em = mesh(eg, eyeM, J.head, 0.041, 0.007, sz * 0.023); em.rotation.y = sz * 0.5; em.scale.set(1, 0.92, 1);
    const lid = new THREE.SphereGeometry(0.0138, 20, 12, 0, Math.PI * 2, 0, Math.PI * 0.42); mesh(lid, furPlain, J.head, 0.04, 0.008, sz * 0.023).rotation.set(0, sz * 0.5, -0.35);
  }
  if (HAS_DOM) {
    const pts = [];
    for (const sz of [-1, 1]) for (let k = 0; k < 3; k++) {
      pts.push(new THREE.Vector3(0.056, -0.022 + k * 0.004, sz * 0.017), new THREE.Vector3(0.075 + k * 0.004, -0.018 - k * 0.008, sz * (0.055 + k * 0.004)));
    }
    const wl = new THREE.LineSegments(new THREE.BufferGeometry().setFromPoints(pts), new THREE.LineBasicMaterial({ color: '#d9d4ca', transparent: true, opacity: 0.35 }));
    wl.userData.ndSkip = true; J.head.add(wl);
  }

  // ---- chân: thon dần, đùi sau to (cơ), khớp tròn, bàn tròn
  // đoạn chân thon, hai đầu tròn (lathe: nửa cầu r0 → thân → nửa cầu r1), treo từ 0 xuống −len
  const seg = (r0, r1, len) => {
    const pts = [];
    for (let i = 0; i <= 8; i++) { const a = Math.PI / 2 - (i / 8) * Math.PI / 2; pts.push(new THREE.Vector2(r1 * Math.cos(a), -len - r1 * Math.sin(a))); }
    for (let i = 0; i <= 8; i++) { const a = (i / 8) * Math.PI / 2; pts.push(new THREE.Vector2(r0 * Math.cos(a), r0 * Math.sin(a))); }
    pts.sort((m, n) => m.y - n.y); pts[0].x = 0; pts[pts.length - 1].x = 0;
    return new THREE.LatheGeometry(pts, 20);
  };
  const LEG = p.legs || { f: [0.074, 0.072], r: [0.082, 0.074, 0.046] };
  const mkLeg = (x, y, z, front) => {
    const a = anchor(x, y, z);
    const hip = new THREE.Group(); a.add(hip);
    if (front) { const sb = new THREE.SphereGeometry(0.04, 20, 14); sb.scale(1.1, 1.3, 0.72); sb.translate(0, -0.012, 0); mesh(sb, fur, hip); mesh(seg(0.031, 0.02, LEG.f[0]), fur, hip); }
    else { const th = new THREE.SphereGeometry(0.047, 22, 16); th.scale(0.98, 1.3, 0.74); th.translate(0, -0.028, 0); mesh(th, fur, hip); mesh(seg(0.034, 0.02, LEG.r[0]), fur, hip); }
    const knee = new THREE.Group(); knee.position.set(0, -(front ? LEG.f[0] : LEG.r[0]), 0); hip.add(knee);
    mesh(seg(front ? 0.02 : 0.019, front ? 0.015 : 0.0135, front ? LEG.f[1] : LEG.r[1]), fur, knee);
    const ankle = new THREE.Group(); ankle.position.set(0, -(front ? LEG.f[1] : LEG.r[1]), 0); knee.add(ankle);
    if (!front) { mesh(seg(0.0135, 0.0125, LEG.r[2]), furPlain, ankle); }
    const pawG = new THREE.Group(); pawG.position.set(0, front ? 0 : -LEG.r[2], 0); ankle.add(pawG);
    const paw = new THREE.SphereGeometry(0.0165, 18, 12); paw.scale(1.35, 0.55, 1.0); paw.translate(0.008, -0.005, 0);
    mesh(paw, furLight, pawG);
    return { hip, knee, ankle, front };
  };
  J.legs = [mkLeg(0.1, -0.058, 0.047, true), mkLeg(0.1, -0.058, -0.047, true), mkLeg(-0.13, -0.045, 0.052, false), mkLeg(-0.13, -0.045, -0.052, false)];

  // ---- đuôi: ống mượt dọc đường cong (dựng lại khi dáng đổi)
  const tailA = anchor(-0.205, 0.035, 0);
  const tailM = new THREE.Mesh(new THREE.BufferGeometry(), furPlain); tailM.castShadow = true; tailA.add(tailM);
  const tipM = new THREE.Mesh(new THREE.SphereGeometry(0.0105, 14, 10), furDark); tipM.castShadow = true; tailA.add(tipM);
  let tailKey = '';
  const buildTail = (curl, swing) => {
    const k = `${curl.toFixed(2)}|${swing.toFixed(2)}`; if (k === tailKey) return; tailKey = k;
    const pts = []; let x = 0, y = 0, z = 0, ang = 0.2, yaw = 0;       // ang: góc ngẩng so với hướng −x (lên = +)
    for (let i = 0; i <= 8; i++) {
      pts.push(new THREE.Vector3(x, y, z));
      ang += curl * 0.16; yaw += swing * 0.12;
      const L = 0.036;
      x += -L * Math.cos(ang) * Math.cos(yaw); y += L * Math.sin(ang); z += L * Math.cos(ang) * Math.sin(yaw);
    }
    const curve = new THREE.CatmullRomCurve3(pts);
    const g = new THREE.TubeGeometry(curve, 40, 0.0135, 12, false);
    const prs = g.attributes.position, nrm = g.attributes.normal, P0 = new THREE.Vector3();
    for (let i = 0; i < prs.count; i++) {                                // thon dần về ngọn
      const t = Math.floor(i / 13) / 40, r = 1 - 0.38 * t;
      const cpt = curve.getPointAt(Math.min(1, t)); P0.set(prs.getX(i), prs.getY(i), prs.getZ(i)).sub(cpt).multiplyScalar(r).add(cpt);
      prs.setXYZ(i, P0.x, P0.y, P0.z);
    }
    g.computeVertexNormals(); void nrm;
    tailM.geometry.dispose(); tailM.geometry = g; tipM.position.copy(curve.getPointAt(1));
  };

  // ---- trạng thái + áp dáng (đọc giá trị khởi tạo từ tham số prop p: spread, crouch, reach… hoạt động ngay từ frame 0)
  const S = { righting: p.righting ?? null, twist_front: p.twist_front ?? 0, twist_rear: p.twist_rear ?? 0, bend: p.bend ?? 0,
    tuck_front: p.tuck_front ?? 0, tuck_rear: p.tuck_rear ?? 0, reach: p.reach ?? 0, spread: p.spread ?? 0, flex: p.flex ?? 0,
    tail: p.tail ?? 0.6, tail_swing: p.tail_swing ?? 0, head_turn: p.head_turn ?? 0, ears_back: p.ears_back ?? 0, crouch: p.crouch ?? 0 };
  const apply = () => {
    let { twist_front: tf, twist_rear: tr, bend, tuck_front: tkf, tuck_rear: tkr, reach, spread, flex, tail, tail_swing: tsw } = S;
    let reachF = reach, reachR = reach, ears = S.ears_back;
    if (S.righting !== null && S.righting !== undefined && S.righting >= 0) {   // < 0 = chưa bật (dùng twist_*)
      const r = clamp(S.righting);
      const a = sstep(0.06, 0.46, r), b = sstep(0.4, 0.84, r);
      tf = 180 * (1 - a); tr = 180 * (1 - b) + 14 * Math.sin(Math.PI * clamp(r / 0.46)) * (1 - b);
      tkf = Math.max(tkf, Math.sin(Math.PI * clamp((r - 0.04) / 0.5)) * 0.95);
      tkr = Math.max(tkr, Math.sin(Math.PI * clamp((r - 0.38) / 0.5)) * 0.9);
      reachR = Math.max(reachR, (1 - tkr) * sstep(0.02, 0.2, r) * (1 - sstep(0.85, 1, r)) + sstep(0.82, 1, r));
      reachF = Math.max(reachF, sstep(0.42, 0.7, r));
      bend = Math.max(bend, 34 * Math.sin(Math.PI * clamp(r / 0.9)));
      tsw = tsw + 1.4 * Math.sin(Math.PI * 2 * clamp(r / 0.9));
      ears = Math.max(ears, 0.6);
    }
    st.tf = tf; st.tr = tr; st.beta = bend;
    deformTorso(); placeAnchors();
    J.head.rotation.set(0, S.head_turn * Math.PI / 180, -0.15 + 0.2 * flex);
    J.ears.forEach(({ e, sz }) => { e.rotation.set(sz * (-0.22 - 0.5 * ears), 0, -0.85 * ears); });
    J.legs.forEach((L, i) => {
      const side = i % 2 ? -1 : 1;
      const tuck = L.front ? tkf : tkr, rc = L.front ? reachF : reachR;
      const relax = (1 - spread) * (1 - tuck);
      const swing = L.front ? (0.12 * rc + 1.15 * tuck + 0.75 * spread - 0.25 * flex)
        : (0.32 * relax - 0.1 * rc + 1.0 * tuck - 0.85 * spread + 0.35 * flex);
      L.hip.rotation.set(-side * (1.2 * spread + 0.05), 0, swing);
      const bendK = L.front ? (-2.1 * tuck - 0.45 * flex) : -(2.0 * tuck + 0.9 * flex + 0.5 * relax * (1 - 0.6 * rc));
      L.knee.rotation.set(0, 0, bendK);
      L.ankle.rotation.set(0, 0, L.front ? -0.3 * spread + 0.35 * flex : (0.95 * tuck + 0.6 * flex + 0.32 * relax));
    });
    buildTail(tail, tsw);
    body.position.y = -0.06 * (S.crouch + flex * 0.6);
  };
  apply();
  const set = {}; for (const k of Object.keys(S)) set[k] = (v) => { S[k] = v; };
  return { g: root, set, tick: () => apply(), joints: { headMesh: J.head } };
}

// ---------- giọt nước theo đường kính ----------
// d (mm): < 1 → cầu; 1–4.5 → đáy dẹt dần ("bánh hamburger"); bag 0..1 → phồng thành túi dù (màng mỏng + vành dày);
// burst 0..1 → túi biến mất, vành vỡ thành giọt con văng ra. shape: "tear" = hình giọt lệ (chỉ dùng làm lầm tưởng).
function dropProfile(THREE, d, bag, shape) {
  const pts = [];
  if (shape === 'tear') {
    for (let i = 0; i <= 40; i++) {
      const t = i / 40, th = -Math.PI / 2 + t * Math.PI;                  // từ đáy lên
      const r = t < 0.62 ? Math.cos(th) : Math.cos(th) * (1 - sstep(0.62, 1, t) * 0.55);
      const y = t < 0.62 ? Math.sin(th) : Math.sin(th) + sstep(0.62, 1, t) * 1.1;
      pts.push(new THREE.Vector2(Math.max(0, r * (1 - sstep(0.85, 1, t))), y));
    }
    pts[pts.length - 1].x = 0; return pts;
  }
  const k = clamp((d - 1) / 3.5);                                          // 0 cầu → 1 bánh dẹt
  if (bag <= 0.001) {
    for (let i = 0; i <= 48; i++) {
      const th = -Math.PI / 2 + (i / 48) * Math.PI;
      let x = Math.cos(th) * (1 + 0.12 * k), y = Math.sin(th) * (th > 0 ? 1 - 0.18 * k : 1 - 0.72 * k);
      if (th < 0 && Math.abs(x) < 0.75) y += 0.18 * k * (1 - (x / 0.75) ** 2) * sstep(0.6, 1, k + 0.4);   // đáy lõm nhẹ
      pts.push(new THREE.Vector2(Math.max(0, x), y));
    }
    pts[0].x = 0; pts[pts.length - 1].x = 0; return pts;
  }
  // túi: vỏ mỏng (ngoài lên → trong xuống) + vành dày ở đáy
  const w = 1.15 + 0.9 * bag, hgt = 0.35 + 2.1 * bag, th = 0.05 + 0.12 * (1 - bag);
  const n = 32;
  pts.push(new THREE.Vector2(w * 0.8, -0.18));
  pts.push(new THREE.Vector2(w * 1.02, -0.05));
  for (let i = 0; i <= n; i++) { const a = (i / n) * Math.PI / 2; pts.push(new THREE.Vector2(Math.max(0.0, w * Math.cos(a)), hgt * Math.sin(a))); }
  for (let i = n; i >= 0; i--) { const a = (i / n) * Math.PI / 2; pts.push(new THREE.Vector2(Math.max(0.0, (w - th) * Math.cos(a)), (hgt - th) * Math.sin(a))); }
  pts.push(new THREE.Vector2(w * 0.72, 0.02));
  pts.push(new THREE.Vector2(w * 0.8, -0.18));
  return pts;
}
export function raindrop(ctx, p = {}) {
  const { THREE } = ctx;
  const root = new THREE.Group(); ctx.world.add(root);
  const r = p.r ?? 0.1;
  const water = pmat(ctx, 'water', isCinema(ctx) ? { color: new THREE.Color('#d9eeff'), roughness: 0.04, transmission: 0.72, ior: 1.333,
    thickness: r * 1.6, attenuationColor: new THREE.Color('#9cd3ff'), attenuationDistance: r * 5, clearcoat: 1, clearcoatRoughness: 0.02,
    sheen: 0.85, sheenColor: new THREE.Color('#a8dcff'), envMapIntensity: 3.2, specularIntensity: 1, side: THREE.DoubleSide,
    iridescence: 0, emissive: new THREE.Color('#19446e'), emissiveIntensity: 0.65 } : {});
  const domeMat = water.clone ? water.clone() : water;
  const mesh = new THREE.Mesh(new THREE.SphereGeometry(r, 32, 20), domeMat); mesh.castShadow = false; root.add(mesh);
  const kids = [];
  for (let i = 0; i < 28; i++) {
    const fine = i >= 14, kr = r * (fine ? 0.05 + 0.05 * hsh(i, 4) : 0.11 + 0.12 * hsh(i, 3));
    const m = new THREE.Mesh(new THREE.SphereGeometry(kr, 16, 12), water); m.visible = false; root.add(m);
    kids.push({ m, fine, a: ((i % 14) / 14) * Math.PI * 2 + hsh(i, 1) * 0.45, v: (fine ? 1.35 : 0.85) + hsh(i, 2) * 0.85, dy: hsh(i, 5) });
  }
  const S = { d: p.d ?? 2, bag: p.bag ?? 0, burst: p.burst ?? 0, shape: p.shape || null, wobble: p.wobble ?? 0 };
  let key = '';
  const rebuild = () => {
    const kk = `${S.shape}|${Math.round(S.d * 20)}|${Math.round(S.bag * 40)}`;
    if (kk === key) return; key = kk;
    const prof = dropProfile(THREE, S.shape === 'sphere' ? 0.5 : S.d, S.shape ? 0 : S.bag, S.shape);
    const gg = new THREE.LatheGeometry(prof, 48); gg.scale(r, r, r); gg.computeVertexNormals();
    mesh.geometry.dispose(); mesh.geometry = gg;
  };
  const tick = (f) => {
    rebuild();
    const b = clamp(S.burst);
    if (isCinema(ctx) && domeMat.isMeshPhysicalMaterial) {             // túi phồng = màng nước mỏng; vỡ dần 0..0.32 thay vì tắt phụp 1 frame
      domeMat.thickness = r * (1.6 - 1.45 * clamp(S.bag)); domeMat.iridescence = 0.85 * clamp(S.bag); domeMat.iridescenceIOR = 1.33;
      domeMat.transparent = true; domeMat.opacity = 1 - sstep(0.02, 0.32, b);
    }
    mesh.visible = b < 0.32;
    const wob = S.wobble ? 1 + 0.04 * S.wobble * Math.sin(f * 0.9) : 1, str = 1 + b * 1.25;
    mesh.scale.set(wob * str, (2 - wob) * (1 + b * 0.45), wob * str);
    const ring = r * (1.15 + 0.9 * clamp(S.bag + 0.5));
    kids.forEach((k) => {
      k.m.visible = b >= 0.03;
      if (!k.m.visible) return;
      const rr = ring * ((k.fine ? 0.45 : 1.0) + 1.8 * b * k.v);
      const yOff = k.fine ? r * (0.9 - 2.6 * b * (0.4 + k.dy)) : -r * (0.18 + 2.0 * b * b * (0.55 + k.dy));
      k.m.position.set(Math.cos(k.a) * rr, yOff, Math.sin(k.a) * rr);
    });
  };
  tick(0);
  const set = {}; for (const k of Object.keys(S)) set[k] = (v) => { S[k] = v; };
  return { g: root, set, tick };
}

// ---------- mưa đá (hailstone) ----------
// Các vỏ băng lồng nhau như củ hành: vỏ chẵn = băng đục (bọt khí, trắng), vỏ lẻ = băng trong. grow 0..1 = viên lớn dần (vỏ ngoài
// cùng phồng từ bán kính vỏ trong ra bán kính của nó); cut 0..1 = mở một múi (tới 120°) để thấy các lớp. Mặt ngoài sần (nhiễu
// theo hướng, tất định). r = bán kính hiển thị khi grow = 1.
export function hailstone(ctx, p = {}) {
  const { THREE } = ctx;
  const root = new THREE.Group(); ctx.world.add(root);
  const r = p.r ?? 0.1, n = Math.max(2, Math.min(9, p.layers ?? 6));
  const clear = pmat(ctx, '#e9f3ff', isCinema(ctx) ? { roughness: 0.12, transmission: 0.92, ior: 1.31, thickness: r * 0.5, clearcoat: 1,
    clearcoatRoughness: 0.08, envMapIntensity: 2.0, side: THREE.DoubleSide, emissive: new THREE.Color('#0a1424') } : {});
  // vòng 26 (khán giả hail-r2 F7): lớp đục phải TRẮNG ĐỤC thật (không truyền sáng) để mặt cắt đọc ra vòng đục/trong như lát hành
  const milky = pmat(ctx, '#f6f8ff', isCinema(ctx) ? { roughness: 0.9, transmission: 0.0, sheen: 0.8,
    sheenColor: new THREE.Color('#ffffff'), envMapIntensity: 0.9, side: THREE.DoubleSide, emissive: new THREE.Color('#2e3545') } : {});
  const shells = [];
  for (let i = 0; i < n; i++) {
    const m = new THREE.Mesh(new THREE.SphereGeometry(1, 8, 6), (n - 1 - i) % 2 ? clear : milky); m.castShadow = i === n - 1; root.add(m);
    shells.push({ m, R: r * (0.16 + 0.84 * (i + 1) / n) * (i === n - 1 ? 1 : 0.94), key: '' });   // vỏ ngoài cùng = băng đục
  }
  const S = { grow: p.grow ?? 1, cut: p.cut ?? 0 };
  const geo = (sh, i, cut) => {
    const k = `${Math.round(cut * 40)}`;
    if (sh.key === k) return; sh.key = k;
    const open = clamp(cut) * Math.PI * 0.67;
    const gg = new THREE.SphereGeometry(1, 56, 36, open / 2, Math.PI * 2 - open);
    const pa = gg.attributes.position, v = new THREE.Vector3();
    for (let j = 0; j < pa.count; j++) {                                   // sần: nhiễu theo hướng (mạnh hơn ở vỏ ngoài)
      v.fromBufferAttribute(pa, j);
      const nz = Math.sin(v.x * 7.1 + i * 1.7) * Math.sin(v.y * 6.3 + i) * Math.sin(v.z * 5.7 + 2 * i);
      const outer = i === n - 1;                                          // chỉ vỏ ngoài sần; vỏ trong tròn, nằm gọn bên trong
      const bump = outer ? 1 + 0.03 + 0.03 * nz + 0.012 * Math.sin(v.x * 17 + v.z * 13 + i) : 1;
      pa.setXYZ(j, v.x * bump, v.y * bump, v.z * bump);
    }
    gg.computeVertexNormals(); sh.m.geometry.dispose(); sh.m.geometry = gg;
  };
  const tick = () => {
    const sN = clamp(S.grow) * n;
    let topVis = 0;
    shells.forEach((sh, i) => {
      geo(sh, i, S.cut);
      const prevR = i ? shells[i - 1].R : r * 0.08;
      const fr = clamp(sN - i);                                            // 0 = chưa có lớp này, 1 = đủ
      sh.m.visible = fr > 0.001 || i === 0;
      if (sh.m.visible) topVis = i;
      const rr = i === 0 ? Math.max(r * 0.05, sh.R * Math.max(0.3, fr)) : prevR + (sh.R - prevR) * fr;
      sh.m.scale.setScalar(rr);
    });
    // vòng 26: khi chưa bổ múi (cut ≈ 0), vỏ đang lộ ngoài cùng luôn là băng đục sần (không nhấp nháy trắng/thuỷ tinh như mắt kính)
    shells.forEach((sh, i) => { sh.m.material = S.cut < 0.02 && i === topVis ? milky : ((n - 1 - i) % 2 ? clear : milky); });
  };
  tick();
  return { g: root, set: { grow: (v) => { S.grow = v; }, cut: (v) => { S.cut = v; } }, tick };
}

// ---------- bàn tay ngửa (người thật, không ma-nơ-canh) ----------
export function hand(ctx, p = {}) {
  const { THREE } = ctx;
  const root = new THREE.Group(); ctx.world.add(root);
  const skin = pmat(ctx, p.skin || '#b98368', { roughness: 0.42, clearcoat: 0.45, clearcoatRoughness: 0.2, sheen: 0.45, sheenRoughness: 0.5, sheenColor: new THREE.Color('#ffd7c2') });
  const sleeve = pmat(ctx, p.sleeve || '#182230', { roughness: 0.88, sheen: 0.4 });
  const palm = new THREE.SphereGeometry(1, 40, 24); palm.scale(0.044, 0.013, 0.05);
  const pm = new THREE.Mesh(palm, skin); pm.castShadow = true; pm.receiveShadow = true; root.add(pm);
  const heel = new THREE.Mesh(new THREE.SphereGeometry(0.028, 24, 16), skin); heel.position.set(0, -0.004, 0.036); heel.scale.set(1.35, 0.55, 1); root.add(heel);
  const fingers = [[-0.032, 0.052, 0.0088, 0.84, 0.06], [-0.011, 0.058, 0.0094, 1, 0.02], [0.01, 0.056, 0.0092, 0.95, -0.02], [0.029, 0.048, 0.008, 0.78, -0.06]];
  const curl = p.curl ?? 0.28;
  fingers.forEach(([x, z0, r, k, sp]) => {
    let parent = root, z = -z0 + 0.008;
    const lens = [0.036 * k, 0.024 * k, 0.017 * k];
    for (let j = 0; j < 3; j++) {
      const jg = new THREE.Group(); jg.position.set(j ? 0 : x, j ? 0 : 0.002, j ? -lens[j - 1] : z);
      jg.rotation.set(curl * (0.22 + 0.24 * j), j ? 0 : sp, 0); parent.add(jg);
      const gg = new THREE.CapsuleGeometry(r * (1 - 0.12 * j), lens[j], 6, 14); gg.rotateX(Math.PI / 2); gg.translate(0, 0, -lens[j] / 2);
      const me = new THREE.Mesh(gg, skin); me.castShadow = true; jg.add(me); parent = jg;
    }
  });
  const th = new THREE.Group(); th.position.set(-0.042, -0.002, 0.018); th.rotation.set(0.28, 0.62, 0.18); root.add(th);
  const tBase = new THREE.CapsuleGeometry(0.012, 0.028, 6, 14); tBase.rotateX(Math.PI / 2); tBase.translate(0, 0, -0.016); th.add(new THREE.Mesh(tBase, skin));
  const tTip = new THREE.CapsuleGeometry(0.0095, 0.024, 6, 14); tTip.rotateX(Math.PI / 2); tTip.translate(0, 0.004, -0.044); th.add(new THREE.Mesh(tTip, skin));
  const arm = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.068, 1.1, 24), sleeve); arm.rotation.x = Math.PI / 2 + 0.08; arm.position.set(0, -0.055, 0.61); root.add(arm);
  const wrist = new THREE.Mesh(new THREE.CylinderGeometry(0.032, 0.036, 0.08, 20), skin); wrist.rotation.x = Math.PI / 2; wrist.position.set(0, -0.004, 0.07); root.add(wrist);
  return { g: root };
}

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

// ---------- VIỆC 9: Bộ dựng nội thất đêm có tham số (fire_station, workshop, meeting_room, newsroom, garage) ----------
const INTERIOR_PRESETS = {
  fire_station: { wall: '#3a1f1c', floor: '#202226', door: '#632620', accent: '#f2a33a', lamp: '#ffba66', w: 9.0, h: 4.4, d: 8.0, pole: true, rack: true, bayDoor: true, sign: 'ENGINE CO. 6' },
  workshop:     { wall: '#252930', floor: '#1d1f23', door: '#363b42', accent: '#f2a33a', lamp: '#ffbe6e', w: 8.5, h: 4.0, d: 7.5, bench: true, shelves: true },
  meeting_room: { wall: '#23262d', floor: '#2a2018', door: '#3d2c1e', accent: '#9fb4ff', lamp: '#ffe0b2', w: 8.0, h: 3.6, d: 7.0, table: true, window: true },
  newsroom:     { wall: '#1b212d', floor: '#1c2028', door: '#2a3240', accent: '#4ea8de', lamp: '#c8ddff', w: 9.0, h: 3.8, d: 7.5, monitors: true, window: true },
  garage:       { wall: '#282b30', floor: '#1b1d20', door: '#3d424a', accent: '#f2a33a', lamp: '#ffd48a', w: 8.8, h: 4.2, d: 8.0, bayDoor: true, bench: true },
};

export function nightInterior(ctx, presetName = 'workshop', o = {}) {
  const { THREE } = ctx;
  const P = { ...(INTERIOR_PRESETS[presetName] || INTERIOR_PRESETS.workshop), ...o };
  const root = new THREE.Group(); ctx.world.add(root);
  const W = P.w, H = P.h, D = P.d;
  const wallM = new THREE.MeshStandardMaterial({ color: P.wall, roughness: 0.88, metalness: 0.08 });
  const floorM = new THREE.MeshStandardMaterial({ color: P.floor, roughness: 0.62, metalness: 0.12 });
  const trimM = new THREE.MeshStandardMaterial({ color: '#14171d', roughness: 0.78, metalness: 0.25 });
  const doorM = new THREE.MeshStandardMaterial({ color: P.door, roughness: 0.72, metalness: 0.18 });

  // Sàn, tường sau, 2 tường bên, trần
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(W, D), floorM);
  floor.rotation.x = -Math.PI / 2; floor.receiveShadow = true; root.add(floor);
  const backW = new THREE.Mesh(new THREE.BoxGeometry(W, H, 0.2), wallM);
  backW.position.set(0, H / 2, -D / 2); backW.receiveShadow = true; root.add(backW);
  for (const s of [-1, 1]) {
    const sw = new THREE.Mesh(new THREE.BoxGeometry(0.2, H, D), wallM);
    sw.position.set(s * W / 2, H / 2, 0); sw.receiveShadow = true; root.add(sw);
  }
  const ceil = new THREE.Mesh(new THREE.PlaneGeometry(W, D), trimM);
  ceil.rotation.x = Math.PI / 2; ceil.position.y = H; root.add(ceil);

  // Cửa gara / cửa lớn phía sau hoặc cửa sổ đêm
  if (P.bayDoor) {
    const dw = W * 0.44, dh = H * 0.72;
    const frame = new THREE.Mesh(new THREE.BoxGeometry(dw + 0.24, dh + 0.16, 0.16), trimM);
    frame.position.set(-W * 0.14, dh / 2, -D / 2 + 0.12); root.add(frame);
    const door = new THREE.Mesh(new THREE.BoxGeometry(dw, dh, 0.12), doorM);
    door.position.set(-W * 0.14, dh / 2, -D / 2 + 0.14); root.add(door);
    // Ô kính nhỏ trên cửa có ánh đèn đêm xuyên qua
    for (let i = -1; i <= 1; i++) {
      const pane = new THREE.Mesh(new THREE.PlaneGeometry(dw * 0.24, dh * 0.18), new THREE.MeshBasicMaterial({ color: '#394b6e' }));
      pane.position.set(-W * 0.14 + i * dw * 0.29, dh * 0.76, -D / 2 + 0.21); root.add(pane);
    }
  }
  if (P.window) {
    const wf = new THREE.Mesh(new THREE.BoxGeometry(3.4, 1.8, 0.12), trimM);
    wf.position.set(0, H * 0.58, -D / 2 + 0.12); root.add(wf);
    const wg = new THREE.Mesh(new THREE.PlaneGeometry(3.15, 1.56), new THREE.MeshBasicMaterial({ color: '#263859' }));
    wg.position.set(0, H * 0.58, -D / 2 + 0.19); root.add(wg);
  }

  // Đạo cụ nền đặc trưng từng preset
  if (P.pole) {
    // Cột trượt đồng của trạm cứu hoả
    const poleM = new THREE.MeshStandardMaterial({ color: '#d8b468', roughness: 0.25, metalness: 0.85 });
    const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.055, 0.055, H, 16), poleM);
    pole.position.set(W * 0.26, H / 2, -D * 0.18); pole.castShadow = true; root.add(pole);
  }
  if (P.rack) {
    // Tủ đỏ + cuộn vòi cứu hoả ở tường phải
    const cabM = new THREE.MeshStandardMaterial({ color: '#8f241d', roughness: 0.5, metalness: 0.25 });
    const cab = new THREE.Mesh(new THREE.BoxGeometry(1.1, 1.7, 0.45), cabM);
    cab.position.set(W * 0.34, 0.85, -D / 2 + 0.35); cab.castShadow = true; root.add(cab);
    const hose = new THREE.Mesh(new THREE.TorusGeometry(0.28, 0.055, 10, 24), new THREE.MeshStandardMaterial({ color: '#c9a675', roughness: 0.8 }));
    hose.position.set(W * 0.34, 1.18, -D / 2 + 0.62); root.add(hose);
  }
  if (P.bench) {
    const top = new THREE.Mesh(new THREE.BoxGeometry(2.6, 0.08, 0.85), new THREE.MeshStandardMaterial({ color: '#4a3525', roughness: 0.78 }));
    top.position.set(W * 0.22, 0.84, -D / 2 + 0.6); top.receiveShadow = true; root.add(top);
  }
  if (P.table) {
    const tb = new THREE.Mesh(new THREE.BoxGeometry(2.8, 0.08, 1.2), new THREE.MeshStandardMaterial({ color: '#3b2b1e', roughness: 0.65 }));
    tb.position.set(0, 0.76, -0.4); tb.receiveShadow = true; root.add(tb);
  }
  if (P.monitors) {
    for (let i = -1; i <= 1; i++) {
      const scr = new THREE.Mesh(new THREE.BoxGeometry(0.9, 0.52, 0.05), new THREE.MeshBasicMaterial({ color: '#2b557a' }));
      scr.position.set(i * 1.15, 1.35, -D / 2 + 0.45); root.add(scr);
    }
  }

  // Đèn treo trần có lý do (chụp đèn + bóng sáng ấm + đèn điểm đổ bóng + đèn phụ lạnh)
  const cord = new THREE.Mesh(new THREE.CylinderGeometry(0.015, 0.015, 0.9, 8), trimM);
  cord.position.set(0, H - 0.45, -0.4); root.add(cord);
  const shade = new THREE.Mesh(new THREE.ConeGeometry(0.28, 0.18, 18, 1, true), trimM);
  shade.position.set(0, H - 0.92, -0.4); root.add(shade);
  const bulbMesh = new THREE.Mesh(new THREE.SphereGeometry(0.08, 16, 12), new THREE.MeshBasicMaterial({ color: P.lamp }));
  bulbMesh.position.set(0, H - 1.0, -0.4); root.add(bulbMesh);

  const mainLight = new THREE.PointLight(P.lamp, 11.5, 22, 1.15);
  mainLight.position.set(0, H - 1.05, 0.4);
  mainLight.castShadow = true; mainLight.shadow.mapSize.set(1024, 1024); mainLight.shadow.bias = -0.0005;
  root.add(mainLight);
  const fillLight = new THREE.PointLight('#8ab0eb', 3.8, 20, 1.3);
  fillLight.position.set(-W * 0.32, H * 0.68, D * 0.32);
  root.add(fillLight);
  const bounceLight = new THREE.HemisphereLight('#94aee0', '#4f3322', 1.35);
  root.add(bounceLight);

  return { root, base: 0, info: { preset: presetName, W, H, D }, frame: { elev: 8, margin: 1.1 } };
}

export const SET_BUILDERS = {
  apartment_night: apartmentNight,
  rain_street: rainStreet,
  fire_station: (ctx, o) => nightInterior(ctx, 'fire_station', o),
  workshop: (ctx, o) => nightInterior(ctx, 'workshop', o),
  meeting_room: (ctx, o) => nightInterior(ctx, 'meeting_room', o),
  newsroom: (ctx, o) => nightInterior(ctx, 'newsroom', o),
  garage: (ctx, o) => nightInterior(ctx, 'garage', o),
};
