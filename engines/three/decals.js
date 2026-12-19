// PHẦN E2 — Lớp decal phủ lên bề mặt (bẩn, bỏng, ướt, vết cắt, đỏ viêm) lan dần theo thời gian.
// Dữ liệu loại decal: config/materials3d.json → decals.kinds (nhúng vào job.materials3d_living.decals khi cờ bật).
// Cách làm: tiêm shader vào vật liệu (bản clone riêng) của mọi mesh thuộc prop đích `of`; mặt nạ tính theo toạ độ thế giới
// nên decal bám theo prop khi prop di chuyển/xoay. Bán kính lan nội suy theo frame (tất định, không Math.random()).
//
// Spec trong `stage.params.decals[]`:
//   { kind: "dirt"|"burn"|"wet"|"cut"|"inflammation", of: "<prop id>", organ?: "<cơ quan B5>",
//     center?: [fx, fy, fz] (0..1 trong hộp bao prop, mặc định [0.5, 0.6, 1.0] = mặt trước),
//     at | u0: mốc bắt đầu (u 0..1; `at: {"word": ...}` được wordsync đổi sang u), end_at | u1: mốc lan xong,
//     spread_from, spread_to: bán kính theo tỉ lệ cạnh lớn nhất của prop (spread_to < spread_from = tan dần),
//     ease?: tên easing lib/motion, dir?: [x,y,z] hướng vết cắt (shape line), seed?: số }

export const MAX_DECALS = 4;
const SHAPES = { blob: 0, line: 1 };

const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const fract = (x) => x - Math.floor(x);
const hash3 = (x, y, z) => fract(Math.sin(x * 12.9898 + y * 78.233 + z * 37.719) * 43758.5453);
const smooth = (a, b, x) => { const t = clamp((x - a) / Math.max(1e-6, b - a)); return t * t * (3 - 2 * t); };

/** Nhiễu giá trị 3D mượt (bản JS khớp từng phép với hàm GLSL `decalNoise`). */
export function valueNoise3(x, y, z) {
  const ix = Math.floor(x), iy = Math.floor(y), iz = Math.floor(z);
  const fx = x - ix, fy = y - iy, fz = z - iz;
  const ux = fx * fx * (3 - 2 * fx), uy = fy * fy * (3 - 2 * fy), uz = fz * fz * (3 - 2 * fz);
  const h = (a, b, c) => hash3(ix + a, iy + b, iz + c);
  const lx = (a, b) => a + (b - a) * ux;
  const y0 = lx(h(0, 0, 0), h(1, 0, 0)) + (lx(h(0, 1, 0), h(1, 1, 0)) - lx(h(0, 0, 0), h(1, 0, 0))) * uy;
  const y1 = lx(h(0, 0, 1), h(1, 0, 1)) + (lx(h(0, 1, 1), h(1, 1, 1)) - lx(h(0, 0, 1), h(1, 0, 1))) * uy;
  return y0 + (y1 - y0) * uz;
}

/** Bán kính decal (đơn vị thế giới) tại frame câu chuyện f — thuần, dùng chung cho render và test. */
export function decalRadius(d, f, ease = null) {
  const f0 = d.f0 ?? 0, f1 = Math.max(f0 + 1, d.f1 ?? f0 + 1);
  if (f < f0) return Math.max(0, d.r0);               // trước mốc: giữ cỡ ban đầu (vết bẩn có sẵn rồi mới tan)
  const t = clamp((f - f0) / (f1 - f0));
  const e = typeof ease === 'function' ? ease(t) : t * t * (3 - 2 * t);
  return Math.max(0, (d.r0 + (d.r1 - d.r0) * e));
}

/**
 * Độ phủ decal (0..1) tại điểm thế giới p — bản JS của shader (test "lan dần theo frame" đo diện tích phủ bằng hàm này).
 * k = tham số loại decal từ config (edge, noise, shape); c = tâm; r = bán kính; dir = hướng vết cắt.
 */
export function decalMask(p, c, r, k, dir = [1, 0, 0], seed = 0) {
  if (r <= 1e-6) return 0;
  const dx = p[0] - c[0], dy = p[1] - c[1], dz = p[2] - c[2];
  const edge = clamp(k.edge ?? 0.3, 0.02, 0.95), nAmp = k.noise ?? 0.4;
  const n = valueNoise3(p[0] * 7.0 / r + seed, p[1] * 7.0 / r, p[2] * 7.0 / r) - 0.5;
  if ((SHAPES[k.shape] ?? 0) === SHAPES.line) {
    const dl = Math.hypot(dir[0], dir[1], dir[2]) || 1;
    const ux = dir[0] / dl, uy = dir[1] / dl, uz = dir[2] / dl;
    const t = dx * ux + dy * uy + dz * uz;
    const px = dx - ux * t, py = dy - uy * t, pz = dz - uz * t;
    const w = r * 0.07;
    const perp = Math.hypot(px, py, pz) + n * w * nAmp;
    return (1 - smooth(w * (1 - edge), w, perp)) * (1 - smooth(r * 0.85, r, Math.abs(t)));
  }
  const dist = Math.hypot(dx, dy, dz) + n * r * nAmp;
  return 1 - smooth(r * (1 - edge), r, dist);
}

const GLSL_COMMON = `
varying vec3 vDecalW;
uniform int uDecN;
uniform vec3 uDecC[${MAX_DECALS}];
uniform float uDecR[${MAX_DECALS}];
uniform vec3 uDecCol[${MAX_DECALS}];
uniform float uDecMix[${MAX_DECALS}];
uniform float uDecRough[${MAX_DECALS}];
uniform vec3 uDecEmi[${MAX_DECALS}];
uniform float uDecEmiCore[${MAX_DECALS}];
uniform vec3 uDecRim[${MAX_DECALS}];
uniform float uDecRimW[${MAX_DECALS}];
uniform float uDecEdge[${MAX_DECALS}];
uniform float uDecNoise[${MAX_DECALS}];
uniform float uDecShape[${MAX_DECALS}];
uniform vec3 uDecDir[${MAX_DECALS}];
uniform float uDecSeed[${MAX_DECALS}];
float decalHash(vec3 q) { return fract(sin(q.x * 12.9898 + q.y * 78.233 + q.z * 37.719) * 43758.5453); }
float decalNoise(vec3 q) {
  vec3 i = floor(q), f = fract(q), u = f * f * (3.0 - 2.0 * f);
  float a = decalHash(i), b = decalHash(i + vec3(1, 0, 0)), c = decalHash(i + vec3(0, 1, 0)), d = decalHash(i + vec3(1, 1, 0));
  float e = decalHash(i + vec3(0, 0, 1)), g = decalHash(i + vec3(1, 0, 1)), h = decalHash(i + vec3(0, 1, 1)), k = decalHash(i + vec3(1, 1, 1));
  float y0 = mix(a, b, u.x) + (mix(c, d, u.x) - mix(a, b, u.x)) * u.y;
  float y1 = mix(e, g, u.x) + (mix(h, k, u.x) - mix(e, g, u.x)) * u.y;
  return mix(y0, y1, u.z);
}
float decalMaskAt(int i, out float rimK) {
  rimK = 0.0;
  float r = uDecR[i];
  if (r <= 1e-6) return 0.0;
  vec3 d = vDecalW - uDecC[i];
  float edge = clamp(uDecEdge[i], 0.02, 0.95);
  float n = decalNoise(vec3(vDecalW.x * 7.0 / r + uDecSeed[i], vDecalW.y * 7.0 / r, vDecalW.z * 7.0 / r)) - 0.5;
  float m;
  if (uDecShape[i] > 0.5) {
    vec3 u = normalize(uDecDir[i]);
    float t = dot(d, u);
    float w = r * 0.07;
    float perp = length(d - u * t) + n * w * uDecNoise[i];
    m = (1.0 - smoothstep(w * (1.0 - edge), w, perp)) * (1.0 - smoothstep(r * 0.85, r, abs(t)));
    rimK = (1.0 - smoothstep(w, w * (1.0 + uDecRimW[i] * 4.0), perp)) * (1.0 - m) * (1.0 - smoothstep(r * 0.85, r, abs(t)));
  } else {
    float dist = length(d) + n * r * uDecNoise[i];
    m = 1.0 - smoothstep(r * (1.0 - edge), r, dist);
    rimK = (1.0 - smoothstep(r, r * (1.0 + uDecRimW[i]), dist)) * (1.0 - m);
  }
  return m;
}
`;

const COLOR_INJECT = `
  float decalRoughK = 0.0; float decalRoughT = 0.0; vec3 decalEmi = vec3(0.0);
  for (int i = 0; i < ${MAX_DECALS}; i++) {
    if (i >= uDecN) break;
    float rimK; float m = decalMaskAt(i, rimK);
    diffuseColor.rgb = mix(diffuseColor.rgb, uDecRim[i], rimK * 0.85);
    diffuseColor.rgb = mix(diffuseColor.rgb, uDecCol[i], m * uDecMix[i]);
    if (uDecRough[i] >= 0.0) { decalRoughK = max(decalRoughK, m); decalRoughT = uDecRough[i]; }
    decalEmi += uDecEmi[i] * (m * uDecEmiCore[i] + rimK * 0.9);
  }
`;

/** Tiêm decal vào shader (thuần với object `shader` {vertexShader, fragmentShader, uniforms}); trả về true nếu tiêm được. */
export function injectDecalShader(shader, uniforms) {
  const vs = shader.vertexShader, fs = shader.fragmentShader;
  if (!vs.includes('#include <project_vertex>') || !fs.includes('#include <color_fragment>')) return false;
  Object.assign(shader.uniforms, uniforms);
  shader.vertexShader = vs
    .replace('#include <common>', '#include <common>\nvarying vec3 vDecalW;')
    .replace('#include <project_vertex>', '#include <project_vertex>\n  vDecalW = (modelMatrix * vec4(transformed, 1.0)).xyz;');
  let out = fs
    .replace('#include <common>', `#include <common>\n${GLSL_COMMON}`)
    .replace('#include <color_fragment>', `#include <color_fragment>\n${COLOR_INJECT}`);
  if (out.includes('#include <roughnessmap_fragment>')) {
    out = out.replace('#include <roughnessmap_fragment>',
      '#include <roughnessmap_fragment>\n  roughnessFactor = mix(roughnessFactor, decalRoughT, decalRoughK);');
  }
  if (out.includes('#include <emissivemap_fragment>')) {
    out = out.replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\n  totalEmissiveRadiance += decalEmi;');
  }
  shader.fragmentShader = out;
  return true;
}

function decalUniforms(THREE) {
  const vecs = () => Array.from({ length: MAX_DECALS }, () => new THREE.Vector3());
  const nums = (v = 0) => Array.from({ length: MAX_DECALS }, () => v);
  return {
    uDecN: { value: 0 }, uDecC: { value: vecs() }, uDecR: { value: nums() }, uDecCol: { value: vecs() },
    uDecMix: { value: nums() }, uDecRough: { value: nums(-1) }, uDecEmi: { value: vecs() }, uDecEmiCore: { value: nums() }, uDecRim: { value: vecs() },
    uDecRimW: { value: nums() }, uDecEdge: { value: nums(0.3) }, uDecNoise: { value: nums(0.4) },
    uDecShape: { value: nums() }, uDecDir: { value: vecs() }, uDecSeed: { value: nums() },
  };
}

function patchMaterial(mat, uniforms, tag) {
  if (!mat || mat.userData.__decalPatched) return mat;
  const m = mat.clone();
  const prev = mat.onBeforeCompile, prevKey = mat.customProgramCacheKey;
  m.onBeforeCompile = function onDecal(shader, renderer) {
    if (typeof prev === 'function') prev.call(this, shader, renderer);
    injectDecalShader(shader, uniforms);
  };
  m.customProgramCacheKey = () => `decal_${tag}_${typeof prevKey === 'function' ? prevKey.call(mat) : ''}`;
  m.userData.__decalPatched = true;
  return m;
}

/**
 * Gắn decal của shot vào các prop đích. Trả về { list, update(f) } — gọi update mỗi frame câu chuyện (sau khi prop vào tư thế).
 * opts: { fOf(k) → frame câu chuyện, NS: số frame, kinds: bảng loại decal, ease: (name) → fn }
 */
export function attachDecals(ctx, specs, byIdItem, opts = {}) {
  const { THREE } = ctx;
  const kinds = opts.kinds || (ctx.job && ctx.job.materials3d_living && ctx.job.materials3d_living.decals) || {};
  const NS = Math.max(1, opts.NS || 1);
  const fOf = opts.fOf || ((k) => (k.u ?? 0) * (NS - 1));
  const groups = new Map();                       // prop id → {uniforms, decals[]}
  const list = [];
  (Array.isArray(specs) ? specs : []).forEach((s, idx) => {
    if (!s || !kinds[s.kind]) return;
    const it = byIdItem[s.of] || null;
    if (!it || !it.o || !it.o.g) return;
    let G = groups.get(s.of);
    if (!G) {
      G = { it, uniforms: decalUniforms(THREE), decals: [] };
      groups.set(s.of, G);
    }
    if (G.decals.length >= MAX_DECALS) return;
    const g = it.o.g;
    g.updateMatrixWorld(true);
    const box = new THREE.Box3().setFromObject(g);
    const size = box.isEmpty() ? new THREE.Vector3(1, 1, 1) : box.getSize(new THREE.Vector3());
    const big = Math.max(size.x, size.y, size.z, 1e-3);
    const cf = Array.isArray(s.center) ? s.center : [0.5, 0.6, 1.0];
    const cw = box.isEmpty() ? g.getWorldPosition(new THREE.Vector3())
      : new THREE.Vector3(box.min.x + size.x * cf[0], box.min.y + size.y * cf[1], box.min.z + size.z * cf[2]);
    const local = g.worldToLocal(cw.clone());
    const u0 = typeof s.at === 'number' ? s.at : (s.u0 ?? 0);
    const u1 = typeof s.end_at === 'number' ? s.end_at : (s.u1 ?? Math.min(1, u0 + 0.35));
    const d = {
      spec: s, kind: s.kind, k: kinds[s.kind], local, big,
      f0: fOf({ u: u0, shot: s.shot }), f1: fOf({ u: Math.max(u0, u1), shot: s.shot }),
      r0: Number(s.spread_from ?? 0) * big, r1: Number(s.spread_to ?? 0.35) * big,
      seed: Number(s.seed ?? idx * 7.31), ease: (opts.ease && s.ease && opts.ease(s.ease)) || null,
      dir: Array.isArray(s.dir) ? s.dir : [1, 0, 0], world: new THREE.Vector3(),
    };
    G.decals.push(d);
    list.push(d);
  });
  groups.forEach((G, id) => {
    G.it.o.g.traverse((m) => {
      if (!m.isMesh || !m.material || m.userData.noDecal) return;
      m.material = Array.isArray(m.material)
        ? m.material.map((x) => patchMaterial(x, G.uniforms, id)) : patchMaterial(m.material, G.uniforms, id);
    });
    const U = G.uniforms;
    U.uDecN.value = G.decals.length;
    G.decals.forEach((d, i) => {
      U.uDecCol.value[i].set(...new THREE.Color(d.k.color || '#000000').toArray());
      U.uDecMix.value[i] = d.k.mix ?? 0.8;
      U.uDecRough.value[i] = d.k.roughness ?? -1;
      U.uDecEmi.value[i].set(...new THREE.Color(d.k.emissive || '#000000').toArray());
      U.uDecEmiCore.value[i] = d.k.emissive_core ?? 0.1;
      U.uDecRim.value[i].set(...new THREE.Color(d.k.rim || '#000000').toArray());
      U.uDecRimW.value[i] = d.k.rim_w ?? 0;
      U.uDecEdge.value[i] = d.k.edge ?? 0.3;
      U.uDecNoise.value[i] = d.k.noise ?? 0.4;
      U.uDecShape.value[i] = SHAPES[d.k.shape] ?? 0;
      U.uDecDir.value[i].set(d.dir[0], d.dir[1], d.dir[2]);
      U.uDecSeed.value[i] = d.seed;
    });
  });
  return {
    list,
    update(f) {
      groups.forEach((G) => {
        const g = G.it.o.g;
        g.updateMatrixWorld(true);
        G.decals.forEach((d, i) => {
          const organ = d.spec.organ && G.it.o.getOrganWorldPos ? G.it.o.getOrganWorldPos(d.spec.organ) : null;
          d.world.copy(organ || g.localToWorld(d.local.clone()));
          d.radius = decalRadius(d, f, d.ease);
          G.uniforms.uDecC.value[i].copy(d.world);
          G.uniforms.uDecR.value[i] = d.radius;
        });
      });
    },
  };
}
