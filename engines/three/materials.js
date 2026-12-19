// Vòng 28 (WP-1) — Thư viện vật liệu PBR & micro-texture thủ tục tất định cho engine three.js.
// Nguồn số liệu vật lý (IOR, F0, roughness): config/materials3d.json (physicallybased.info).
// Mọi texture (normalMap + roughnessMap) được sinh bằng hàm thuần theo seed — không Math.random().

const HAS_DOM = typeof document !== 'undefined';

export const hsh = (i, s = 0) => {
  const x = Math.sin(i * 127.1 + s * 311.7) * 43758.5453123;
  return x - Math.floor(x);
};

const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));

// Nhiễu 2D mượt tuần hoàn (tileable) theo kích thước lưới P×P để texture lát liền mạch không đường nối.
function tileNoise(x, y, P, seed) {
  const fx = x * P, fy = y * P;
  const x0 = Math.floor(fx), y0 = Math.floor(fy);
  const tx = fx - x0, ty = fy - y0;
  const sx = tx * tx * (3 - 2 * tx), sy = ty * ty * (3 - 2 * ty);
  const g = (ix, iy) => hsh(((ix % P) + P) % P * 73 + ((iy % P) + P) % P * 151, seed);
  const a = g(x0, y0), b = g(x0 + 1, y0), c = g(x0, y0 + 1), d = g(x0 + 1, y0 + 1);
  return (a + (b - a) * sx) + ((c + (d - c) * sx) - (a + (b - a) * sx)) * sy;
}

function fbmTile(u, v, baseP, octaves, seed) {
  let sum = 0, amp = 0.5, norm = 0, P = baseP;
  for (let o = 0; o < octaves; o++) {
    sum += amp * tileNoise(u, v, P, seed + o * 19);
    norm += amp;
    amp *= 0.5;
    P *= 2;
  }
  return sum / norm;
}

/** Sinh bản đồ độ cao (Float32Array 0..1) theo loại bề mặt vi mô. */
function makeHeightField(kind, N, seed) {
  const h = new Float32Array(N * N);
  for (let y = 0; y < N; y++) {
    const v = y / N;
    for (let x = 0; x < N; x++) {
      const u = x / N;
      let val = 0.5;
      if (kind === 'grain') {
        // Hạt cao su vi mô: nhiễu tần số cao + vân đúc nhẹ
        val = 0.55 * fbmTile(u, v, 16, 3, seed) + 0.45 * hsh(x * 13 + y * 37, seed + 7);
      } else if (kind === 'wear') {
        // Cao su mòn: hạt mịn + mảng trầy xước định hướng
        const base = fbmTile(u, v, 8, 3, seed);
        const scuff = fbmTile(u * 0.5, v * 3.0, 12, 2, seed + 41);
        val = 0.45 * base + 0.35 * scuff + 0.2 * hsh(x * 11 + y * 29, seed + 3);
      } else if (kind === 'puddle') {
        // Nhựa đường ướt: vũng phẳng xen lẫn hạt đá thô
        const mac = fbmTile(u, v, 4, 3, seed);
        const grit = hsh(x * 17 + y * 53, seed + 5);
        val = mac < 0.44 ? 0.12 + 0.08 * grit : 0.55 + 0.45 * grit;
      } else if (kind === 'brushed') {
        // Thép xước định hướng (anisotropic streaks dọc u)
        val = 0.72 * fbmTile(u * 0.25, v * 4.0, 16, 2, seed) + 0.28 * tileNoise(u, v, 64, seed + 13);
      } else if (kind === 'ice_fracture') {
        // Vân nứt băng: ridge noise |2n - 1|
        const n1 = Math.abs(2 * fbmTile(u, v, 6, 3, seed) - 1);
        const n2 = Math.abs(2 * fbmTile(u, v, 12, 2, seed + 23) - 1);
        val = clamp(1 - Math.pow(Math.min(n1, n2 * 1.2), 0.45) * 0.85, 0, 1);
      } else if (kind === 'pores') {
        // Lỗ chân lông da mềm
        const cells = tileNoise(u, v, 24, seed);
        val = 0.65 * fbmTile(u, v, 12, 2, seed + 9) + 0.35 * (cells > 0.78 ? 0.15 : 0.75);
      } else if (kind === 'weave') {
        // Dệt sợi vải đan chéo
        const wx = Math.sin(u * Math.PI * 32), wy = Math.sin(v * Math.PI * 32);
        const chk = (Math.floor(u * 16) + Math.floor(v * 16)) & 1;
        val = 0.5 + 0.32 * (chk ? wx : wy) + 0.18 * (hsh(x * 5 + y * 19, seed) - 0.5);
      } else if (kind === 'fiber') {
        // Sợi giấy mịn ngẫu nhiên
        val = 0.6 * fbmTile(u, v, 10, 3, seed) + 0.4 * fbmTile(u * 2, v * 0.5, 16, 2, seed + 17);
      } else if (kind === 'striated') {
        // Vân cơ vân ngang + bó sợi dọc
        const bundle = 0.5 + 0.5 * Math.sin(u * Math.PI * 16 + fbmTile(u, v, 4, 2, seed) * 2.5);
        const stria = 0.5 + 0.5 * Math.sin(v * Math.PI * 48);
        val = 0.65 * bundle + 0.35 * stria;
      } else if (kind === 'wrinkle') {
        // E2: nếp nhăn mềm của mô ướt (ridge noise kéo giãn + gợn nhỏ) — cho organ_wet / mucosa
        const r1 = 1 - Math.abs(2 * fbmTile(u, v * 0.6, 5, 3, seed) - 1);
        const r2 = 1 - Math.abs(2 * fbmTile(u * 1.7, v, 9, 2, seed + 31) - 1);
        val = 0.55 * Math.pow(r1, 1.6) + 0.3 * Math.pow(r2, 2.2) + 0.15 * fbmTile(u, v, 24, 2, seed + 5);
      } else if (kind === 'porous') {
        // Lỗ xốp xương tự nhiên
        const p = fbmTile(u, v, 10, 3, seed);
        val = p < 0.35 ? 0.15 : 0.55 + 0.45 * p;
      } else {
        // micro (nhựa mờ, crôm)
        val = 0.65 * fbmTile(u, v, 12, 2, seed) + 0.35 * hsh(x * 7 + y * 23, seed + 1);
      }
      h[y * N + x] = clamp(val, 0, 1);
    }
  }
  return h;
}

const PROC_CACHE = new Map();

/** Tạo cặp {normalMap, roughnessMap} từ trường độ cao tất định; dùng cache theo (kind, seed, repeat). */
export function proceduralMaps(ctx, proc, seed = 1) {
  if (!HAS_DOM || !proc || !proc.kind) return null;
  const rep = proc.repeat || [4, 4];
  const rr = proc.roughRange || [0.4, 0.8];
  const key = `${proc.kind}|${seed}|${rep[0]}x${rep[1]}|${rr[0]}-${rr[1]}|${proc.contrast ?? 0.35}`;
  if (PROC_CACHE.has(key)) return PROC_CACHE.get(key);

  const N = proc.size || 256;
  const hf = makeHeightField(proc.kind, N, seed);
  const strength = 2.2 * (proc.contrast ?? 0.35);

  const cN = document.createElement('canvas'); cN.width = N; cN.height = N;
  const gN = cN.getContext('2d');
  const imgN = gN.createImageData(N, N);

  const cR = document.createElement('canvas'); cR.width = N; cR.height = N;
  const gR = cR.getContext('2d');
  const imgR = gR.createImageData(N, N);

  const at = (x, y) => hf[(((y % N) + N) % N) * N + (((x % N) + N) % N)];
  for (let y = 0; y < N; y++) {
    for (let x = 0; x < N; x++) {
      const dx = (at(x + 1, y) - at(x - 1, y)) * strength;
      const dy = (at(x, y + 1) - at(x, y - 1)) * strength;
      let nx = -dx, ny = -dy, nz = 1.0;
      const inv = 1 / Math.hypot(nx, ny, nz);
      nx *= inv; ny *= inv; nz *= inv;
      const i = (y * N + x) * 4;
      imgN.data[i] = Math.round((nx * 0.5 + 0.5) * 255);
      imgN.data[i + 1] = Math.round((ny * 0.5 + 0.5) * 255);
      imgN.data[i + 2] = Math.round((nz * 0.5 + 0.5) * 255);
      imgN.data[i + 3] = 255;

      const rv = Math.round(clamp(rr[0] + (rr[1] - rr[0]) * hf[y * N + x], 0, 1) * 255);
      imgR.data[i] = rv;
      imgR.data[i + 1] = rv;
      imgR.data[i + 2] = rv;
      imgR.data[i + 3] = 255;
    }
  }
  gN.putImageData(imgN, 0, 0);
  gR.putImageData(imgR, 0, 0);

  const mkTex = (cv) => {
    const t = new ctx.THREE.CanvasTexture(cv);
    t.wrapS = t.wrapT = ctx.THREE.RepeatWrapping;
    t.repeat.set(rep[0], rep[1]);
    t.anisotropy = 4;
    t.needsUpdate = true;
    return t;
  };
  const pair = { normalMap: mkTex(cN), roughnessMap: mkTex(cR) };
  PROC_CACHE.set(key, pair);
  return pair;
}

/** Màu vai chuẩn theo palette style: hot | cold | ink | accent → hex. */
export function resolveRoleColor(ctx, roleOrHex, fallback) {
  if (!roleOrHex) return fallback;
  const ds = (ctx.job && ctx.job.design_system) || {};
  const map = {
    hot: ds.hot || ctx.C('danger') || '#FF6B5E',
    cold: ds.actor_a || ctx.C('water') || '#9FB4FF',
    ink: ds.actor_neutral || ctx.C('white') || '#F2F4F8',
    accent: ds.actor_b || ctx.C('accent') || '#F2A33A',
  };
  return map[roleOrHex] || ctx.C(roleOrHex);
}

/**
 * Tạo vật liệu PBR theo tên trong `config/materials3d.json` (được nhúng vào `ctx.job.materials3d`) hoặc object tuỳ chỉnh.
 * Tôn trọng look 3D của style: look vật lý/standard dùng MeshPhysicalMaterial thật (kèm normal/roughness thủ tục);
 * look đặc biệt (toon/wire/xray/gouraud) giữ bản sắc của look bằng cách rơi về `ctx.toon(...)`.
 */
/** E2: bảng vật liệu hiệu lực — preset sống (job.materials3d_living, chỉ có khi cờ bật) ghi đè bảng gốc cùng tên. */
export function materialLibrary(ctx) {
  const base = (ctx.job && ctx.job.materials3d) || {};
  const liv = ctx.job && ctx.job.materials3d_living && ctx.job.materials3d_living.presets;
  return liv ? { ...base, ...liv } : base;
}

/** E2: tên vật liệu của cơ quan B5 khi bật chất liệu sống (anatomy_map: soft_tissue → organ_wet …); tắt cờ → giữ nguyên. */
export function livingName(ctx, name) {
  const lv = ctx.job && ctx.job.materials3d_living;
  return (lv && lv.anatomy_map && lv.anatomy_map[name]) || name;
}

/**
 * E2: tham số vật lý "sống" suy ra từ preset (thuần, test được trong Node):
 * wetness 0..1 → clearcoat ≥ wetness, clearcoatRoughness tiến về 0.06, roughness giảm tới 50%.
 */
export function wetParams(spec, overrides = {}) {
  const w = clamp(Number(overrides.wetness ?? spec.wetness ?? 0), 0, 1);
  const rough = Number(overrides.roughness ?? spec.roughness ?? 0.6);
  const cc = overrides.clearcoat ?? spec.clearcoat;
  const ccr = overrides.clearcoatRoughness ?? spec.clearcoatRoughness ?? 0.1;
  if (w <= 0) return { wetness: 0, roughness: rough, clearcoat: cc, clearcoatRoughness: ccr };
  return {
    wetness: w,
    roughness: rough * (1 - 0.5 * w),
    clearcoat: Math.max(Number(cc ?? 0), w),
    clearcoatRoughness: ccr + (0.06 - ccr) * w,
  };
}

export function getMaterial(ctx, nameOrSpec, overrides = {}) {
  const { THREE } = ctx;
  const lib = materialLibrary(ctx);
  const spec = typeof nameOrSpec === 'string'
    ? (lib[nameOrSpec] || null)
    : (nameOrSpec && typeof nameOrSpec === 'object' ? nameOrSpec : null);
  if (!spec) {
    const col = resolveRoleColor(ctx, overrides.color || nameOrSpec || 'white', '#cccccc');
    return ctx.toon(col, overrides);
  }

  const baseColor = resolveRoleColor(ctx, overrides.color || overrides.role, spec.color || '#888888');
  const lkMat = (ctx.look3d && ctx.look3d.mat) || 'toon';
  if (lkMat !== 'physical' && lkMat !== 'standard') {
    return ctx.toon(baseColor, {
      ...(overrides.side !== undefined ? { side: overrides.side } : {}),
      ...(overrides.transparent !== undefined ? { transparent: overrides.transparent } : {}),
      ...(overrides.opacity !== undefined ? { opacity: overrides.opacity } : {}),
    });
  }

  const seed = overrides.seed ?? 7;
  const maps = spec.proc ? proceduralMaps(ctx, spec.proc, seed) : null;
  const envBase = (ctx.look3d && ctx.look3d.env) ?? 0.85;
  const wet = wetParams(spec, overrides);
  const matOpts = {
    color: new THREE.Color(baseColor),
    roughness: maps ? (wet.wetness > 0 ? 1.0 - 0.5 * wet.wetness : 1.0) : wet.roughness,
    metalness: overrides.metalness ?? spec.metalness ?? 0.0,
    ior: overrides.ior ?? spec.ior ?? 1.5,
    envMapIntensity: (overrides.envMapIntensity ?? spec.envMapIntensity ?? 1.0) * envBase,
  };
  if (wet.clearcoat !== undefined) {
    matOpts.clearcoat = wet.clearcoat;
    matOpts.clearcoatRoughness = wet.clearcoatRoughness;
  }
  // E2: màng mỏng giao thoa (bọt xà phòng) — iridescence của MeshPhysicalMaterial
  const iri = overrides.iridescence ?? spec.iridescence;
  if (iri !== undefined) {
    matOpts.iridescence = iri;
    matOpts.iridescenceIOR = overrides.iridescenceIOR ?? spec.iridescenceIOR ?? 1.3;
    matOpts.iridescenceThicknessRange = overrides.iridescenceThicknessRange ?? spec.iridescenceThicknessRange ?? [100, 400];
  }
  if (spec.sheen !== undefined || overrides.sheen !== undefined) {
    matOpts.sheen = overrides.sheen ?? spec.sheen;
    matOpts.sheenRoughness = overrides.sheenRoughness ?? spec.sheenRoughness ?? 0.7;
    if (overrides.sheenColor || spec.sheenColor) {
      matOpts.sheenColor = new THREE.Color(ctx.C(overrides.sheenColor || spec.sheenColor));
    }
  }
  if (spec.transmission !== undefined || overrides.transmission !== undefined) {
    matOpts.transmission = overrides.transmission ?? spec.transmission;
    matOpts.thickness = overrides.thickness ?? spec.thickness ?? 0.5;
    if (spec.attenuationColor || overrides.attenuationColor) {
      matOpts.attenuationColor = new THREE.Color(ctx.C(overrides.attenuationColor || spec.attenuationColor));
      matOpts.attenuationDistance = overrides.attenuationDistance ?? spec.attenuationDistance ?? 1.0;
    }
  }
  if (maps) {
    matOpts.roughnessMap = maps.roughnessMap;
    const ns = overrides.normalScale ?? spec.normalScale ?? 0.35;
    if (ns > 0) {
      matOpts.normalMap = maps.normalMap;
      matOpts.normalScale = new THREE.Vector2(ns, ns);
    }
  }
  if (overrides.side !== undefined) matOpts.side = overrides.side;
  if (overrides.transparent !== undefined) matOpts.transparent = overrides.transparent;
  if (overrides.opacity !== undefined) matOpts.opacity = overrides.opacity;
  else if (spec.opacity !== undefined && spec.opacity < 1) { matOpts.opacity = spec.opacity; matOpts.transparent = true; }
  const emi = overrides.emissive ?? spec.emissive;
  if (emi !== undefined) matOpts.emissive = new THREE.Color(ctx.C(emi));
  const emiI = overrides.emissiveIntensity ?? spec.emissiveIntensity;
  if (emiI !== undefined) matOpts.emissiveIntensity = emiI;

  const mat = new THREE.MeshPhysicalMaterial(matOpts);

  // Ánh viền mảnh tán xạ theo góc nhìn (cho sợi cao su/lông ngược sáng — chỉ sáng ở viền grazing, không phát sáng đều)
  const rg = overrides.rimGlow || spec.rimGlow;
  if (rg && rg.strength > 0) {
    const rCol = new THREE.Color(ctx.C(rg.color || '#ff9840'));
    const rPow = rg.power ?? 2.4;
    const rStr = rg.strength ?? 0.8;
    mat.onBeforeCompile = (shader) => {
      shader.uniforms.uRimCol = { value: rCol };
      shader.uniforms.uRimPow = { value: rPow };
      shader.uniforms.uRimStr = { value: rStr };
      shader.fragmentShader = shader.fragmentShader
        .replace(
          '#include <common>',
          `#include <common>\nuniform vec3 uRimCol; uniform float uRimPow; uniform float uRimStr;`,
        )
        .replace(
          '#include <dithering_fragment>',
          `{
            vec3 vDir = normalize(vViewPosition);
            float ndv = clamp(abs(dot(normalize(normal), vDir)), 0.0, 1.0);
            float rimF = pow(1.0 - ndv, uRimPow);
            float litGate = clamp(dot(outgoingLight, vec3(0.299, 0.587, 0.114)) * 2.4 + 0.18, 0.0, 1.0);
            gl_FragColor.rgb += uRimCol * (rimF * uRimStr * litGate);
          }
          #include <dithering_fragment>`,
        );
    };
    mat.customProgramCacheKey = () => `rimGlow_${rCol.getHexString()}_${rPow}_${rStr}`;
  }

  return mat;
}
