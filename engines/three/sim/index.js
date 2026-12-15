// PHẦN E4 — Mô phỏng thấy được: hạt có va chạm đơn giản cho nước (rót, bắn tóe, giọt, gợn mặt), bọt xà phòng
// (bong bóng InstancedMesh iridescence), hơi nước/khói, lửa nhỏ + tia lửa, bụi.
// Tham số từng loại nằm ở config/sim_kinds.json (nhúng job.sim_kinds) — file này chỉ có bộ tích phân chung và 4 kiểu vẽ.
// bakeSim() tính quỹ đạo MỘT lần theo PRNG tất định từ seed (render song song nhiều worker ra ảnh y hệt; cache dùng lại
// được — F2 "sim_reuse_bake"). Không Math.random().

const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const STRIDE = 8;                        // x, y, z, size, alpha, vx, vy, vz cho mỗi hạt mỗi frame

/** PRNG mulberry32 tất định. */
export function mulberry32(seed) {
  let a = (Number(seed) >>> 0) || 0x9e3779b9;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

/** Spec hiệu lực của một loại sim: mặc định trong bảng + ghi đè của hành động (count, speed, dir, seed…). */
export function resolveSimSpec(kinds, kind, overrides = {}) {
  const base = (kinds && kinds.kinds ? kinds.kinds : kinds || {})[kind] || null;
  if (!base) return null;
  const o = overrides || {};
  const spec = { ...base, ...(o.sim || {}), kind };
  for (const k of ['count', 'speed', 'dir', 'seed', 'color', 'size', 'spread', 'floor', 'rate']) if (o[k] !== undefined) spec[k] = o[k];
  // loại "sustain" (rót, hơi, khói, lửa) phát suốt dur_sec của hành động thay vì một lượt cố định
  if (spec.sustain && o.dur_sec !== undefined && o.count === undefined) {
    spec.count = Math.max(1, Math.min(400, Math.round((spec.rate ?? 30) * Number(o.dur_sec))));
  }
  return spec;
}

const sampleCone = (rnd, dir, coneDeg) => {
  const d = [dir[0] || 0, dir[1] || 0, dir[2] || 0];
  const L = Math.hypot(d[0], d[1], d[2]) || 1;
  const w = [d[0] / L, d[1] / L, d[2] / L];
  const a = Math.abs(w[1]) < 0.9 ? [0, 1, 0] : [1, 0, 0];
  const u = [a[1] * w[2] - a[2] * w[1], a[2] * w[0] - a[0] * w[2], a[0] * w[1] - a[1] * w[0]];
  const ul = Math.hypot(...u) || 1; u[0] /= ul; u[1] /= ul; u[2] /= ul;
  const v = [w[1] * u[2] - w[2] * u[1], w[2] * u[0] - w[0] * u[2], w[0] * u[1] - w[1] * u[0]];
  const th = ((coneDeg || 0) * Math.PI / 180) * Math.sqrt(rnd()), ph = rnd() * Math.PI * 2;
  const s = Math.sin(th), c = Math.cos(th);
  return [0, 1, 2].map((i) => w[i] * c + (u[i] * Math.cos(ph) + v[i] * Math.sin(ph)) * s);
};

/**
 * Nướng sẵn quỹ đạo hạt: trả về { n, frames, data (Float32Array frames × n × STRIDE), impacts [{f, x, z}], dur }.
 * Thời gian tính theo frame CỤC BỘ của hành động (0 = lúc bắt đầu). Gốc phát = (0,0,0) của nhóm sim.
 */
export function bakeSim(spec, totalFrames, fps = 30) {
  const n = Math.max(1, Math.min(400, Math.round(spec.count ?? 30)));
  const rnd = mulberry32((spec.seed ?? 7) * 7919 + n);
  const rate = Math.max(0.1, spec.rate ?? 30);
  const life0 = Math.max(0.05, spec.life ?? 1);
  const frames = Math.max(1, Math.round(totalFrames));
  const data = new Float32Array(frames * n * STRIDE);
  const impacts = [];
  const sub = 2, dt = 1 / (fps * sub);
  const g = (spec.gravity ?? -9.8) + (spec.buoyancy ?? 0);
  const drag = spec.drag ?? 0;
  const floor = spec.floor;
  const spread = spec.spread ?? 0;
  for (let i = 0; i < n; i++) {
    const birth = (i / rate) * fps;                                  // frame cục bộ lúc hạt sinh ra
    const dir = sampleCone(rnd, spec.dir || [0, 1, 0], spec.cone_deg ?? 10);
    const sp = (spec.speed ?? 1) * (0.75 + 0.5 * rnd());
    const sj = 1 + (spec.size_jitter ?? 0.3) * (rnd() - 0.5) * 2;
    const life = life0 * (0.8 + 0.4 * rnd()) * fps;
    const ang = rnd() * Math.PI * 2, rad = spread * Math.sqrt(rnd());
    const ph = [rnd() * 6.283, rnd() * 6.283];
    let x = Math.cos(ang) * rad, y = 0, z = Math.sin(ang) * rad;
    let vx = dir[0] * sp, vy = dir[1] * sp, vz = dir[2] * sp;
    let hit = false, stuck = false, age = 0, first = true;
    for (let f = 0; f < frames; f++) {
      const o = (f * n + i) * STRIDE;
      if (f < birth || age > life) { data[o + 3] = 0; data[o + 4] = 0; if (f >= birth) age += 1; continue; }
      if (first) {                                                    // sinh giữa hai frame: đẩy trước phần lẻ → dòng liền, không vón cục
        const fr = Math.ceil(birth) - birth;
        x += vx * fr / fps; y += vy * fr / fps + 0.5 * g * (fr / fps) ** 2; z += vz * fr / fps; vy += g * fr / fps;
        first = false;
      }
      for (let s = 0; s < sub; s++) {
        if (stuck) break;
        const tSec = (age + s / sub) / fps;
        const turb = spec.turbulence ?? 0;
        vx += Math.sin(tSec * 9.1 + ph[0]) * turb * 4 * dt;
        vz += Math.cos(tSec * 7.3 + ph[1]) * turb * 4 * dt;
        vy += g * dt;
        const k = Math.exp(-drag * dt);
        vx *= k; vy *= k; vz *= k;
        x += vx * dt; y += vy * dt; z += vz * dt;
        if (floor !== undefined && y < floor) {
          y = floor;
          if (!hit && spec.ripple) impacts.push({ f: f + s / sub, x, z });
          hit = true;
          if (spec.stick) { vx = 0; vy = 0; vz = 0; stuck = true; } else {
            vy = -vy * (spec.bounce ?? 0);
            vx *= 1 - (spec.friction ?? 0.5); vz *= 1 - (spec.friction ?? 0.5);
          }
        }
      }
      const t = clamp(age / life);
      const size = ((spec.size ?? 0.02) + ((spec.size_end ?? spec.size ?? 0.02) - (spec.size ?? 0.02)) * t) * sj;
      const fade = Math.min(1, t / 0.08) * (t > 0.7 ? 1 - (t - 0.7) / 0.3 : 1);
      data[o] = x; data[o + 1] = y; data[o + 2] = z; data[o + 3] = size;
      data[o + 4] = (spec.alpha ?? 1) * fade; data[o + 5] = vx; data[o + 6] = vy; data[o + 7] = vz;
      age += 1;
    }
  }
  return { n, frames, data, impacts, fps };
}

const BAKE_CACHE = new Map();
/** Bake có cache theo (spec, frames, fps) — trả {bake, reused}. */
export function bakeCached(spec, totalFrames, fps = 30, reuse = false) {
  // F2 sim_reuse_bake: cùng loại/số hạt/thời lượng dùng chung 1 lần bake (bỏ seed khỏi khoá) để giảm công nướng
  const key = JSON.stringify([reuse ? { ...spec, seed: 0 } : spec, Math.round(totalFrames), fps]);
  if (BAKE_CACHE.has(key)) return { bake: BAKE_CACHE.get(key), reused: true };
  const bake = bakeSim(spec, totalFrames, fps);
  BAKE_CACHE.set(key, bake);
  return { bake, reused: false };
}

/** Số frame cần nướng: thời gian phát (count/rate) + đời hạt dài nhất + 0.8 s cho gợn mặt. */
export function simFrames(spec, fps = 30) {
  const emit = (Math.max(1, spec.count ?? 30) / Math.max(0.1, spec.rate ?? 30));
  return Math.ceil((emit + (spec.life ?? 1) * 1.2 + 0.8) * fps);
}

// ---- Kiểu vẽ -------------------------------------------------------------------------------------------------
const POINTS_VS = `
attribute float aSize; attribute float aAlpha; attribute float aHeat;
uniform float uHalfH;
varying float vAlpha; varying float vHeat;
void main() {
  vec4 mv = modelViewMatrix * vec4(position, 1.0);
  gl_Position = projectionMatrix * mv;
  gl_PointSize = aSize * projectionMatrix[1][1] * uHalfH / max(0.001, -mv.z);
  vAlpha = aAlpha; vHeat = aHeat;
}`;
const POINTS_FS = `
uniform vec3 uColor; uniform vec3 uCore; uniform float uSoft;
varying float vAlpha; varying float vHeat;
void main() {
  float d = length(gl_PointCoord - vec2(0.5));
  float a = smoothstep(0.5, 0.5 * uSoft, d) * vAlpha;
  if (a < 0.003) discard;
  gl_FragColor = vec4(mix(uColor, uCore, vHeat), a);
}`;

function pointsLayer(THREE, spec, n, halfH, additive, soft = 0) {
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.BufferAttribute(new Float32Array(n * 3), 3));
  geo.setAttribute('aSize', new THREE.BufferAttribute(new Float32Array(n), 1));
  geo.setAttribute('aAlpha', new THREE.BufferAttribute(new Float32Array(n), 1));
  geo.setAttribute('aHeat', new THREE.BufferAttribute(new Float32Array(n), 1));
  const mat = new THREE.ShaderMaterial({
    vertexShader: POINTS_VS, fragmentShader: POINTS_FS, transparent: true, depthWrite: false,
    blending: additive ? THREE.AdditiveBlending : THREE.NormalBlending,
    uniforms: { uHalfH: { value: halfH }, uColor: { value: new THREE.Color(spec.color || '#ffffff') },
      uCore: { value: new THREE.Color(spec.color_core || spec.color || '#ffffff') }, uSoft: { value: soft } },
  });
  const pts = new THREE.Points(geo, mat);
  pts.frustumCulled = false;
  pts.userData.ndSkip = true;
  return pts;
}

/**
 * Dựng lớp vẽ cho một bake. Trả { g, mesh, update(localF), kind, render }.
 * drops/bubbles → InstancedMesh (bubbles có iridescence); puffs/sparks/flame → Points mềm (flame/sparks cộng sáng).
 */
export function makeSimFx(ctx, spec, bake) {
  const { THREE } = ctx;
  const g = new THREE.Group();
  g.name = `sim_${spec.kind}`;
  const n = bake.n, render = spec.render || 'drops';
  const halfH = ((ctx.job && ctx.job.height) || 1920) / 2;
  let mesh = null, ring = null;
  const dum = new THREE.Object3D(), up = new THREE.Vector3(0, 1, 0), vel = new THREE.Vector3();
  if (render === 'drops' || render === 'bubbles') {
    const geo = new THREE.SphereGeometry(1, render === 'bubbles' ? 18 : 10, render === 'bubbles' ? 14 : 8);
    const mat = render === 'bubbles'
      ? new THREE.MeshPhysicalMaterial({ color: spec.color || '#ffffff', roughness: 0.0, metalness: 0, transmission: 1.0, thickness: 0.0006,
        ior: 1.33, iridescence: 1.0, iridescenceIOR: 1.33, iridescenceThicknessRange: [250, 900], clearcoat: 1, clearcoatRoughness: 0,
        envMapIntensity: 1.6, transparent: true })
      : new THREE.MeshPhysicalMaterial({ color: spec.color || '#9fd3ff', roughness: 0.04, metalness: 0, transmission: 0.85, thickness: 0.02,
        ior: 1.333, clearcoat: 1, clearcoatRoughness: 0.02, envMapIntensity: 1.2 });
    mesh = new THREE.InstancedMesh(geo, mat, n);
    mesh.frustumCulled = false;
    g.add(mesh);
    if (bake.impacts.length) {
      const rg = new THREE.TorusGeometry(1, 0.035, 6, 28);
      rg.rotateX(Math.PI / 2);
      ring = new THREE.InstancedMesh(rg, new THREE.MeshBasicMaterial({ color: '#ffffff', transparent: true, opacity: 0.3,
        blending: THREE.AdditiveBlending, depthWrite: false }), bake.impacts.length);
      ring.instanceColor = new THREE.InstancedBufferAttribute(new Float32Array(bake.impacts.length * 3), 3);
      ring.frustumCulled = false;
      ring.userData.ndSkip = true;
      g.add(ring);
    }
  } else {
    mesh = pointsLayer(THREE, spec, n, halfH, render === 'sparks', render === 'flame' ? 0.25 : (render === 'sparks' ? 0.05 : 0.0));
    g.add(mesh);
  }
  const update = (lf) => {
    const f = Math.max(0, Math.min(bake.frames - 1, Math.floor(lf)));
    const live = lf >= 0 && lf < bake.frames;
    const D = bake.data;
    if (mesh.isInstancedMesh) {
      for (let i = 0; i < n; i++) {
        const o = (f * n + i) * STRIDE, s = live ? D[o + 3] * (D[o + 4] > 0.01 ? 1 : 0) : 0;
        dum.position.set(D[o], D[o + 1], D[o + 2]);
        vel.set(D[o + 5], D[o + 6], D[o + 7]);
        const sp = vel.length();
        if (render === 'drops' && sp > 0.05) {
          dum.quaternion.setFromUnitVectors(up, vel.multiplyScalar(1 / sp));
          dum.scale.set(s, s * Math.min(3, 1 + sp * 0.6), s);         // giọt kéo dài theo vận tốc
        } else {
          dum.quaternion.identity();
          dum.scale.set(s, s, s);
        }
        dum.updateMatrix();
        mesh.setMatrixAt(i, dum.matrix);
      }
      mesh.instanceMatrix.needsUpdate = true;
      if (ring) {
        bake.impacts.forEach((im, k) => {
          const age = (lf - im.f) / bake.fps;
          const on = live && age >= 0 && age < 0.7;
          const r = on ? 0.006 + age * 0.06 : 0;
          dum.position.set(im.x, (spec.floor ?? 0) + 0.001, im.z); dum.quaternion.identity(); dum.scale.set(r, r, r); dum.updateMatrix();
          ring.setMatrixAt(k, dum.matrix);
          const c = on ? (1 - age / 0.7) * 0.8 : 0;
          ring.instanceColor.setXYZ(k, c, c, c);
        });
        ring.instanceMatrix.needsUpdate = true;
        ring.instanceColor.needsUpdate = true;
      }
    } else {
      const P = mesh.geometry.attributes.position, S = mesh.geometry.attributes.aSize;
      const A = mesh.geometry.attributes.aAlpha, Hh = mesh.geometry.attributes.aHeat;
      for (let i = 0; i < n; i++) {
        const o = (f * n + i) * STRIDE;
        P.setXYZ(i, D[o], D[o + 1], D[o + 2]);
        S.setX(i, live ? D[o + 3] * 2 : 0);
        A.setX(i, live ? D[o + 4] : 0);
        Hh.setX(i, clamp(1 - D[o + 1] / Math.max(0.02, spec.heat_h ?? 0.08)));      // lửa: lõi vàng ở chân, cam ở ngọn
      }
      P.needsUpdate = true; S.needsUpdate = true; A.needsUpdate = true; Hh.needsUpdate = true;
    }
  };
  update(-1);
  return { g, mesh, ring, update, kind: spec.kind, render };
}

/**
 * Tạo một mô phỏng hoàn chỉnh (kèm lớp phụ như tia lửa của lửa). kinds = job.sim_kinds.
 * Trả { g, update(localF), frames, reused, parts[] } hoặc null nếu loại không có.
 */
export function createSim(ctx, kinds, kind, overrides = {}, fps = 30) {
  const spec = resolveSimSpec(kinds, kind, overrides);
  if (!spec) return null;
  const { THREE } = ctx;
  const g = new THREE.Group();
  g.name = `sim_${kind}`;
  const parts = [];
  const add = (sp) => {
    const { bake, reused } = bakeCached(sp, simFrames(sp, fps), fps, Boolean(ctx.job && ctx.job.sim_reuse_bake));
    const fx = makeSimFx(ctx, sp, bake);
    g.add(fx.g);
    parts.push({ fx, bake, reused });
  };
  add(spec);
  if (spec.sparks) {
    const sp = resolveSimSpec(kinds, 'sparks', { count: spec.sparks, seed: (spec.seed ?? 7) + 101 });
    if (sp) add(sp);
  }
  return {
    g, spec, parts,
    frames: Math.max(...parts.map((p) => p.bake.frames)),
    reused: parts.every((p) => p.reused),
    update: (lf) => parts.forEach((p) => p.fx.update(lf)),
  };
}
