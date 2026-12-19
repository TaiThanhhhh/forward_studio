// PHẦN E5 — Nhìn xuyên & đi vào bên trong NGAY TẠI CHỖ (cờ in_place_reveals / film_look), lời đọc không cắt:
//   xray_reveal — vỏ/da của vật đang trong khung mờ dần theo vùng tròn quanh `focus` (viền Fresnel giữ dáng), bên trong
//                 (B5 body / B4 parts_inside / prop `inside`) hiện ra đúng chỗ, rồi máy đẩy vào;
//   cut_reveal  — mặt phẳng cắt chạy (kèm dao/kéo/kính lúp), mép cắt có độ dày, mặt trong phủ chất liệu sống E2;
//   micro_zoom  — đẩy liên tục người → micro qua 2–3 tầng dựng thủ tục (config/micro_kits.json), thước tỉ lệ ở góc.
// Tham số mặc định: config/reveals.json (job.reveals_cfg); tầng micro: job.micro_kits. Mọi trạng thái là hàm của frame.

const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const REVEAL_TYPES = ['xray_reveal', 'cut_reveal', 'micro_zoom'];

/** PRNG tất định (mulberry32). */
function rng(seed) {
  let a = (Number(seed) >>> 0) || 0x9e3779b9;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

// ---- shader chung cho xray + cut (một bộ uniform cho mỗi vật đích, mọi mesh của vật dùng chung) -----------------------
export function makeRevealUniforms(THREE) {
  return {
    uRvOn: { value: 0 }, uRvC: { value: new THREE.Vector3() }, uRvR: { value: 0 }, uRvSoft: { value: 0.05 },
    uRvMin: { value: 0.06 }, uRvRim: { value: new THREE.Color('#9fe6ff') },
    uCutOn: { value: 0 }, uCutN: { value: new THREE.Vector3(0, 0, 1) }, uCutD: { value: 1e6 }, uCutW: { value: 0.012 },
    uCutEdge: { value: new THREE.Color('#f3d2c0') }, uCutIn: { value: new THREE.Color('#b8434e') }, uCutInRough: { value: 0.25 },
  };
}

const GLSL_HEAD = `
uniform float uRvOn, uRvR, uRvSoft, uRvMin, uCutOn, uCutD, uCutW, uCutInRough;
uniform vec3 uRvC, uRvRim, uCutN, uCutEdge, uCutIn;
varying vec3 vRvW;
`;

/** Chèn mã reveal vào shader của material chuẩn three (MeshStandard/Physical/Lambert/Phong/Toon/Basic). */
export function injectRevealShader(shader, U) {
  Object.assign(shader.uniforms, U);
  shader.vertexShader = shader.vertexShader
    .replace('#include <common>', `#include <common>\nvarying vec3 vRvW;`)
    .replace('#include <project_vertex>', `#include <project_vertex>
#ifdef USE_INSTANCING
  vRvW = (modelMatrix * instanceMatrix * vec4(transformed, 1.0)).xyz;
#else
  vRvW = (modelMatrix * vec4(transformed, 1.0)).xyz;
#endif`);
  const fs = shader.fragmentShader;
  const hasLit = fs.includes('vViewPosition') && fs.includes('#include <normal_fragment_begin>');
  let out = fs.replace('#include <common>', `#include <common>\n${GLSL_HEAD}`)
    .replace('#include <clipping_planes_fragment>', `#include <clipping_planes_fragment>
  if (uCutOn > 0.5 && dot(vRvW, uCutN) - uCutD > 0.0) discard;`)
    .replace('#include <color_fragment>', `#include <color_fragment>
  if (uCutOn > 0.5) {
    if (!gl_FrontFacing) diffuseColor.rgb = uCutIn;
    else diffuseColor.rgb = mix(diffuseColor.rgb, uCutEdge, smoothstep(-uCutW, -uCutW * 0.35, dot(vRvW, uCutN) - uCutD));
  }`)
    .replace('#include <roughnessmap_fragment>', `#include <roughnessmap_fragment>
  if (uCutOn > 0.5 && !gl_FrontFacing) roughnessFactor = uCutInRough;`);
  const xray = hasLit
    ? `float rvFr = pow(1.0 - abs(dot(normalize(normal), normalize(vViewPosition))), 2.0);`
    : 'float rvFr = 0.0;';
  out = out.replace('#include <opaque_fragment>', `if (uRvOn > 0.5) {
    float rvK = smoothstep(uRvR - uRvSoft, uRvR, distance(vRvW, uRvC));
    ${xray}
    float rvBand = (1.0 - abs(rvK * 2.0 - 1.0)) * step(0.001, uRvR);
    diffuseColor.a *= mix(uRvMin + rvFr * 0.45, 1.0, rvK);
    outgoingLight = mix(outgoingLight, uRvRim, clamp((1.0 - rvK) * rvFr * 0.6 + rvBand * 0.35, 0.0, 1.0));
  }
  #include <opaque_fragment>`);
  shader.fragmentShader = out;
  return shader;
}

/** Clone material của mọi mesh dưới `root` (trừ nhánh bị loại) để tiêm reveal; giữ tiêm trước đó (decal E2, rim). */
function instrument(THREE, root, U, skip, cut) {
  const mats = [];
  root.traverse((o) => {
    if (!o.isMesh || !o.material || o.userData.ndSkip || o.userData.text !== undefined) return;
    for (let p = o; p; p = p.parent) if (skip.has(p)) return;
    const one = (m) => {
      if (!m || m.isShaderMaterial) return m;
      if (m.userData && m.userData.rvU === U) return m;
      const c = m.clone();
      const prev = m.onBeforeCompile, prevKey = m.customProgramCacheKey;
      c.onBeforeCompile = function onReveal(shader, renderer) {
        if (typeof prev === 'function') prev.call(this, shader, renderer);
        injectRevealShader(shader, U);
      };
      c.customProgramCacheKey = () => `reveal_${typeof prevKey === 'function' ? prevKey.call(m) : ''}`;
      c.userData = { ...(m.userData || {}), rvU: U, rvBase: { transparent: m.transparent, depthWrite: m.depthWrite, side: m.side } };
      if (cut) c.side = THREE.DoubleSide;
      mats.push(c);
      return c;
    };
    o.material = Array.isArray(o.material) ? o.material.map(one) : one(o.material);
  });
  return mats;
}

// ---- tầng micro -----------------------------------------------------------------------------------------------
function radialAlphaTex(THREE) {
  if (typeof document === 'undefined') return null;
  const c = document.createElement('canvas');
  c.width = c.height = 128;
  const g = c.getContext('2d');
  const gr = g.createRadialGradient(64, 64, 0, 64, 64, 64);
  gr.addColorStop(0, '#fff'); gr.addColorStop(0.62, '#fff'); gr.addColorStop(1, '#000');
  g.fillStyle = gr; g.fillRect(0, 0, 128, 128);
  const t = new THREE.CanvasTexture(c);
  return t;
}

/** Dựng một tầng micro theo dữ liệu (đơn vị khung: chiều cao khung = 1). Trả { g, mats }. */
export function buildMicroLevel(ctx, level, matOf) {
  const { THREE } = ctx;
  const g = new THREE.Group();
  g.name = 'micro_level';
  const mats = [];
  const mk = (name, color, extra = {}) => {
    const m = matOf(name, color);
    Object.assign(m, extra);
    m.transparent = true;
    mats.push(m);
    return m;
  };
  const bd = level.backdrop || {};
  const bm = mk(bd.material, bd.color || '#d9a58a', { depthTest: true, depthFunc: THREE.AlwaysDepth, depthWrite: true });
  const alpha = radialAlphaTex(THREE);
  if (alpha) { bm.alphaMap = alpha; }
  const back = new THREE.Mesh(new THREE.CircleGeometry(3, 64), bm);
  back.renderOrder = 0;
  back.userData.rvBackdrop = true;
  g.add(back);
  const dum = new THREE.Object3D();
  (level.elements || []).forEach((el, ei) => {
    const R = rng((el.seed ?? ei + 1) * 977 + 13);
    const n = Math.max(1, Math.min(200, Math.round(el.count ?? 10)));
    const [s0, s1] = Array.isArray(el.size) ? el.size : [el.size ?? 0.05, el.size ?? 0.05];
    const th = el.thick ?? s0 * 0.3;
    const shape = String(el.shape || 'sphere');
    const mat = mk(el.material, el.color || '#ffffff');
    let geo;
    if (shape === 'capsule') geo = new THREE.CapsuleGeometry(0.5, 1, 6, 12);
    else if (shape === 'disc') geo = new THREE.CircleGeometry(0.5, 20);
    else if (shape === 'ring') geo = new THREE.TorusGeometry(0.5, 0.11, 12, 40);
    else if (shape === 'crease') geo = new THREE.PlaneGeometry(1, 1);
    else if (shape === 'strand') geo = new THREE.CylinderGeometry(0.5, 0.5, 1, 8, 1);
    else geo = new THREE.SphereGeometry(0.5, 20, 14);
    const links = shape === 'chain' ? Math.max(2, el.links ?? 4) : 1;
    const inst = new THREE.InstancedMesh(geo, mat, n * (shape === 'cell' ? 2 : links));
    let k = 0;
    for (let i = 0; i < n; i++) {
      const rr = (el.region ?? 0.8) * Math.sqrt(R()), a = R() * Math.PI * 2;
      const x = Math.cos(a) * rr, y = Math.sin(a) * rr, s = s0 + (s1 - s0) * R(), rot = R() * Math.PI;
      const z = el.z ?? 0.01;
      if (shape === 'chain') {
        for (let j = 0; j < links; j++) {
          dum.position.set(x + Math.cos(rot) * s * 0.92 * j, y + Math.sin(rot) * s * 0.92 * j, z + s * 0.4);
          dum.rotation.set(0, 0, 0); dum.scale.setScalar(s); dum.updateMatrix(); inst.setMatrixAt(k++, dum.matrix);
        }
        continue;
      }
      dum.position.set(x, y, z);
      dum.rotation.set(0, 0, 0);
      if (shape === 'capsule') { dum.rotation.set(0, 0, rot); dum.scale.set(th, s, th); dum.position.z = z + th * 0.4; }
      else if (shape === 'disc') { dum.scale.set(s, s, 1); }
      else if (shape === 'ring') { dum.scale.set(s, s, s * 0.5); }
      else if (shape === 'strand') { dum.rotation.set(el.tilt ?? 1.2, 0, rot); dum.scale.set(th, s, th); dum.position.z = z + s * 0.25; }
      else if (shape === 'crease') { dum.rotation.set(0, 0, rot); dum.scale.set(th, s, 1); }
      else if (shape === 'blob') { dum.scale.set(s, s * (0.75 + 0.4 * R()), s * 0.45); dum.position.z = z + s * 0.12; }
      else { dum.scale.setScalar(s); dum.position.z = z + s * 0.35; }
      dum.updateMatrix();
      inst.setMatrixAt(k++, dum.matrix);
      if (shape === 'cell') {                      // nhân tế bào: một hình cầu nhỏ đậm màu lệch tâm
        dum.position.set(x + s * 0.12, y + s * 0.05, z + s * 0.5);
        dum.scale.setScalar(s * 0.36);
        dum.updateMatrix();
        inst.setMatrixAt(k++, dum.matrix);
        inst.setColorAt(k - 1, new THREE.Color(el.color2 || '#8f4d6b'));
        inst.setColorAt(k - 2, new THREE.Color(el.color || '#ffffff'));
      }
    }
    inst.count = k;
    if (shape === 'cell') { inst.instanceColor.needsUpdate = true; mat.color.set('#ffffff'); }
    inst.frustumCulled = false;
    inst.renderOrder = 1;
    g.add(inst);
  });
  return { g, mats };
}

/** Định dạng độ dài thật cho thước tỉ lệ: bậc 1–2–5, đơn vị nm/µm/mm/m (kiểu thước khoa học: 10 mm chứ không 1 cm). Trả { value_m, label }. */
export function niceScale(rawM) {
  if (!(rawM > 0)) return { value_m: 0, label: '' };
  const p = Math.pow(10, Math.floor(Math.log10(rawM)));
  const m = rawM / p;
  const step = m >= 5 ? 5 : m >= 2 ? 2 : 1;
  const v = step * p;
  const units = [[1, 'm'], [1e-3, 'mm'], [1e-6, 'µm'], [1e-9, 'nm']];
  const [u, name] = units.find(([uu]) => v >= uu * 0.999) || units[units.length - 1];
  const num = v / u;
  const txt = num >= 10 ? String(Math.round(num)) : String(Math.round(num * 10) / 10).replace(/\.0$/, '');
  return { value_m: v, label: `${txt} ${name}` };
}

/** Khung thân của vật đích = khối mesh lớn nhất (thân áo/thân người) — hình học chung, không dựa tên khớp. */
function torsoFrame(THREE, g, skip) {
  let best = null, bestV = 0;
  g.updateMatrixWorld(true);
  g.traverse((o) => {
    if (!o.isMesh || !o.geometry || o.userData.ndSkip) return;
    for (let p = o; p; p = p.parent) if (skip.has(p)) return;
    if (!o.geometry.boundingBox) o.geometry.computeBoundingBox();
    const b = o.geometry.boundingBox.clone().applyMatrix4(o.matrixWorld);
    const sz = b.getSize(new THREE.Vector3()), v = sz.x * sz.y * sz.z;
    if (v > bestV) { bestV = v; best = b; }
  });
  if (!best) return null;
  const c = best.getCenter(new THREE.Vector3()), sz = best.getSize(new THREE.Vector3());
  return { bottom: best.min.y, top: best.max.y, height: Math.max(0.05, sz.y), cx: c.x, cz: c.z, width: Math.max(sz.x, sz.z) };
}

/** Đặt vật "inside" có cơ quan (B5 body) khớp vào thân nhân vật: cơ quan lấp từ hông tới vai, tâm theo slot_inside. */
function fitInsideToTorso(THREE, R, boxOfMeshes) {
  const tf = torsoFrame(THREE, R.it.o.g, R.skip);
  if (!tf) return;
  for (const x of R.insideIts) {
    const organs = Object.values(x.o.organs || {}).map((e) => e && e.g).filter(Boolean);
    if (!organs.length) continue;
    if (!x._rvBase) x._rvBase = { s: x.o.g.scale.clone() };
    x.o.g.scale.copy(x._rvBase.s);
    x.o.g.updateMatrixWorld(true);
    const ob = boxOfMeshes(organs);
    if (ob.isEmpty()) continue;
    const sz = ob.getSize(new THREE.Vector3()), oc = ob.getCenter(new THREE.Vector3());
    const k = Math.min((tf.height * 0.92) / Math.max(1e-3, sz.y), (tf.width * 0.95) / Math.max(1e-3, sz.x, sz.z));
    const gp = x.o.g.getWorldPosition(new THREE.Vector3());
    // tâm khối cơ quan sau khi nhân k quanh gốc nhóm → dời gốc để tâm trùng tâm thân
    const nc = gp.clone().add(oc.clone().sub(gp).multiplyScalar(k));
    const target = new THREE.Vector3(tf.cx, tf.bottom + tf.height / 2, tf.cz);
    const shift = target.sub(nc);
    x.o.g.scale.copy(x._rvBase.s).multiplyScalar(k);
    const parent = x.o.g.parent;
    const wp = gp.add(shift);
    x.o.g.position.copy(parent ? parent.worldToLocal(wp) : wp);
    x.o.g.updateMatrixWorld(true);
    // vỏ thân riêng của B5 trùng với da nhân vật → ẩn (da nhân vật đã mờ theo vùng tròn)
    if (R.r.inside_shell !== true && !x._rvShellHidden) {
      const keep = new Set(organs);
      x.o.g.traverse((o) => {
        if (!o.isMesh) return;
        for (let p = o; p; p = p.parent) if (keep.has(p)) return;
        o.visible = false;
      });
      x._rvShellHidden = true;
    }
  }
}

// ---- bộ điều phối ---------------------------------------------------------------------------------------------
/**
 * Dựng mọi reveal của shot. env = { byIdItem, items, fOf, camAtF(F), ease(name), cfg (reveals.json), kits (micro_kits.json),
 *   matOf(name, color) }. Trả { list, update(fs, F, cam) → { dofFocus, noDof } } hoặc null.
 */
export function attachReveals(ctx, specs, env) {
  const { THREE } = ctx;
  const cfg = env.cfg || {};
  const E = (n) => (env.ease && env.ease(n)) || ((t) => t * t * (3 - 2 * t));
  const list = [];
  const uniformsOf = new Map();
  const tmpBox = new THREE.Box3(), tmpV = new THREE.Vector3();
  const boxOfMeshes = (roots) => {
    tmpBox.makeEmpty();
    for (const g of roots) {
      g.updateMatrixWorld(true);
      g.traverse((o) => {
        if (!o.isMesh || !o.visible || o.userData.ndSkip || !o.geometry) return;
        if (!o.geometry.boundingBox) o.geometry.computeBoundingBox();
        tmpBox.union(o.geometry.boundingBox.clone().applyMatrix4(o.matrixWorld));
      });
    }
    return tmpBox.clone();
  };
  const boxOf = (g) => boxOfMeshes([g]);
  const skipSetOf = (it, insideIts) => {
    const s = new Set();
    const pi = it.o.g.getObjectByName && it.o.g.getObjectByName('parts_inside');
    if (pi) s.add(pi);
    for (const e of Object.values(it.o.organs || {})) if (e && e.g) s.add(e.g);
    insideIts.forEach((x) => x.o.g && s.add(x.o.g));
    return s;
  };
  const focusWorld = (r, it, insideIts) => {
    const fc = r.focus;
    if (Array.isArray(fc)) return ctx.world.localToWorld(new THREE.Vector3(fc[0], fc[1], fc[2]));
    if (typeof fc === 'string') {
      const key = fc.toLowerCase();
      for (const x of [...insideIts, it]) {
        if (x.o.organs && x.o.organs[key] && x.o.getOrganWorldPos) return x.o.getOrganWorldPos(key);
      }
      const part = it.o.parts && it.o.parts[fc];
      if (part && part.getWorldPosition) return part.getWorldPosition(new THREE.Vector3());
      const cr = it.o.creature || it.o;
      const j = (cr.joints && cr.joints[fc]) || (cr.slots && cr.slots[fc]);
      if (j && j.getWorldPosition) return j.getWorldPosition(new THREE.Vector3());
      const other = env.byIdItem[fc];
      if (other && other.o.g) return boxOf(other.o.g).getCenter(new THREE.Vector3());
    }
    const b = boxOf(insideIts.length ? insideIts[0].o.g : it.o.g);
    return b.isEmpty() ? it.o.g.getWorldPosition(new THREE.Vector3()) : b.getCenter(new THREE.Vector3());
  };
  const span = (r, def) => {
    const [u0, u1] = Array.isArray(r.u) ? r.u : def.u || [0.15, 0.75];
    const f0 = env.fOf({ u: u0, shot: r.shot }), f1 = Math.max(f0 + 4, env.fOf({ u: u1, shot: r.shot }));
    return [f0, f1];
  };
  const setActive = (mats, on, depthWrite) => {
    mats.forEach((m) => {
      const b = m.userData.rvBase || {};
      const tr = on ? true : !!b.transparent;
      const dw = on ? depthWrite : (b.depthWrite ?? true);
      if (m.transparent !== tr || m.depthWrite !== dw) { m.transparent = tr; m.depthWrite = dw; m.needsUpdate = true; }
    });
  };

  for (const raw of specs || []) {
    if (!raw || typeof raw !== 'object') continue;
    const type = String(raw.type || raw.kind || '').toLowerCase();
    if (!REVEAL_TYPES.includes(type)) continue;
    const r = { ...(cfg[type] || {}), ...raw };
    const it = (r.of && env.byIdItem[r.of]) || null;
    const insideIts = [].concat(r.inside || []).map((id) => env.byIdItem[id]).filter((x) => x && x.o && x.o.g);
    const [f0, f1] = span(r, cfg[type] || {});
    if (type === 'xray_reveal' || type === 'cut_reveal') {
      if (!it || !it.o || !it.o.g) continue;
      let U = uniformsOf.get(it);
      const fresh = !U;
      if (fresh) { U = makeRevealUniforms(THREE); uniformsOf.set(it, U); }
      const mats = instrument(THREE, it.o.g, U, skipSetOf(it, insideIts), type === 'cut_reveal');
      if (type === 'xray_reveal') {
        U.uRvMin.value = r.min_alpha ?? 0.06;
        U.uRvRim.value.set(r.rim_color || '#9fe6ff');
        const fm = f0 + (f1 - f0) * (r.fade_share ?? 0.55);
        list.push({ type, r, it, insideIts, f0, f1, fm, mats, U, skip: skipSetOf(it, insideIts) });
      } else {
        const living = (ctx.job && ctx.job.materials3d_living && ctx.job.materials3d_living.presets) || {};
        const inMat = living[r.interior] || {};
        U.uCutIn.value.set(r.interior_color || inMat.color || '#b8434e');
        U.uCutInRough.value = inMat.roughness ?? 0.25;
        U.uCutEdge.value.set(r.edge_color || '#f3d2c0');
        U.uCutW.value = r.edge_w ?? 0.012;
        let tool = null;
        const parts = (cfg.tools || {})[r.tool] || [];
        if (parts.length) {
          tool = new THREE.Group();
          tool.name = `cut_tool_${r.tool}`;
          for (const pt of parts) {
            let geo;
            if (pt.k === 'torus') geo = new THREE.TorusGeometry(pt.r ?? 0.02, pt.tube ?? 0.004, 10, 32);
            else if (pt.k === 'cylinder') geo = new THREE.CylinderGeometry(pt.r ?? 0.01, pt.r ?? 0.01, pt.h ?? 0.05, 24);
            else geo = new THREE.BoxGeometry(...(pt.size || [0.01, 0.05, 0.01]));
            const m = new THREE.Mesh(geo, env.matOf(pt.material, pt.color));
            m.position.set(...(pt.at || [0, 0, 0]));
            if (pt.rot) m.rotation.set(...pt.rot);
            m.castShadow = true;
            tool.add(m);
          }
          tool.visible = false;
          ctx.world.add(tool);
        }
        list.push({ type, r, it, insideIts, f0, f1, mats, U, tool, n: null });
      }
      continue;
    }
    // micro_zoom
    const kits = env.kits || {};
    const names = Array.isArray(r.levels) ? r.levels : ((kits.kits || {})[r.kit] || []);
    const levels = names.map((nm) => ({ name: nm, ...((kits.levels || {})[nm] || {}) })).filter((l) => l.backdrop || l.elements);
    if (!levels.length) continue;
    const root = new THREE.Group();
    root.name = 'micro_zoom';
    root.visible = false;
    ctx.world.add(root);
    const built = levels.map((lv, k) => {
      const b = buildMicroLevel(ctx, lv, env.matOf);
      b.g.traverse((o) => { if (o.isMesh) o.renderOrder = 1000 + k * 10 + (o.renderOrder || 0); });
      root.add(b.g);
      return { ...b, lv };
    });
    let bar = null;
    if (ctx.textPlane && r.scale_bar !== false) {
      const bg = new THREE.Group();
      bg.name = 'micro_scale_bar';
      const line = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ color: '#ffffff', depthTest: false,
        transparent: true }));
      line.renderOrder = 3000;
      bg.add(line);
      const tp = ctx.textPlane({ text: levels[0].bar_hint || '', color: '#ffffff', outline: '#000000', outlineW: 10, align: 'left',
        weight: '700', px: 110, w: 512, h: 128 }, 1, 0.25, bg);
      tp.material.depthTest = false;
      tp.renderOrder = 3001;
      bg.visible = false;
      ctx.world.add(bg);
      bar = { g: bg, line, tp };
    }
    list.push({ type, r, f0, f1, it, insideIts, root, built, bar, levels });
  }
  if (!list.length) return null;

  const _q = new THREE.Quaternion(), _m = new THREE.Matrix4(), _up = new THREE.Vector3(0, 1, 0);
  const toLocal = (v) => ctx.world.worldToLocal(v.clone());

  const update = (fs, F, cam) => {
    const res = {};
    for (const R of list) {
      const { r, f0, f1 } = R;
      if (R.type === 'xray_reveal') {
        const on = fs >= f0;
        R.insideIts.forEach((x) => { x.o.g.visible = on; });
        setActive(R.mats, on, false);
        R.U.uRvOn.value = on ? 1 : 0;
        if (!on) continue;
        if (r.fit_inside !== false) fitInsideToTorso(THREE, R, boxOfMeshes);
        const c = focusWorld(r, R.it, R.insideIts);
        const tb = boxOf(R.insideIts.length ? R.insideIts[0].o.g : R.it.o.g);
        const ext = tb.isEmpty() ? 0.3 : Math.max(...tb.getSize(tmpV).toArray());
        const rad = r.radius ?? clamp(ext * (r.radius_k ?? 0.6), 0.06, 0.7);
        const t = E(r.ease || 'sine')(clamp((fs - f0) / Math.max(1, R.fm - f0)));
        R.U.uRvC.value.copy(c);
        R.U.uRvR.value = rad * t;
        R.U.uRvSoft.value = rad * (r.soft_k ?? 0.35);
        const pt = E('smooth')(clamp((fs - R.fm) / Math.max(1, f1 - R.fm)));
        const push = (r.push ?? 0.35) * pt;
        if (push > 0 && cam && cam.pos && cam.look) {
          cam.look = cam.look.map((v, i) => v + (c.getComponent(i) - v) * pt);
          cam.pos = cam.pos.map((v, i) => v + (c.getComponent(i) - v) * push);
          res.dofFocus = Math.hypot(cam.pos[0] - c.x, cam.pos[1] - c.y, cam.pos[2] - c.z);
        }
      } else if (R.type === 'cut_reveal') {
        const on = fs >= f0;
        R.U.uCutOn.value = on ? 1 : 0;
        if (R.tool) R.tool.visible = on && fs <= f1 + 8;
        if (!on) continue;
        const b = boxOf(R.it.o.g);
        if (b.isEmpty()) continue;
        if (!R.n) {
          // pháp tuyến cắt: theo trục cho sẵn, hoặc hướng về máy tại thời điểm bắt đầu (tất định: camAtF(f0))
          const cen0 = b.getCenter(new THREE.Vector3());
          if (Array.isArray(r.axis)) R.n = new THREE.Vector3(...r.axis).normalize();
          else if (r.axis === 'x' || r.axis === 'y' || r.axis === 'z') R.n = new THREE.Vector3(r.axis === 'x' ? 1 : 0, r.axis === 'y' ? 1 : 0, r.axis === 'z' ? 1 : 0);
          else {
            const c0 = env.camAtF ? env.camAtF(f0) : null;
            const p = c0 && c0.pos ? new THREE.Vector3(...c0.pos) : new THREE.Vector3(0, cen0.y, 5);
            R.n = p.sub(cen0).setY(0);
            if (R.n.lengthSq() < 1e-8) R.n.set(0, 0, 1);
            R.n.normalize();
          }
        }
        const corners = [];
        for (let i = 0; i < 8; i++) corners.push(new THREE.Vector3(i & 1 ? b.max.x : b.min.x, i & 2 ? b.max.y : b.min.y, i & 4 ? b.max.z : b.min.z));
        const ds = corners.map((p) => p.dot(R.n));
        const hi = Math.max(...ds), lo = Math.min(...ds);
        const t = E(r.ease || 'smooth')(clamp((fs - f0) / Math.max(1, f1 - f0)));
        const d = hi + 0.002 - (hi - lo) * (r.depth ?? 0.5) * t;
        R.U.uCutN.value.copy(R.n);
        R.U.uCutD.value = d;
        if (R.tool) {
          // dụng cụ chạy dọc mép cắt từ trên xuống, ngay trên mặt phẳng cắt
          const cen = b.getCenter(new THREE.Vector3());
          const onPlane = cen.clone().addScaledVector(R.n, d - cen.dot(R.n));
          const y = b.max.y + 0.02 - (b.max.y - b.min.y) * 0.9 * clamp((fs - f0) / Math.max(1, f1 - f0));
          onPlane.y = y;
          const side = new THREE.Vector3().crossVectors(_up, R.n).normalize();
          R.tool.position.copy(toLocal(onPlane.addScaledVector(side, 0.0)));
          R.tool.quaternion.setFromRotationMatrix(_m.lookAt(new THREE.Vector3(), side.clone(), _up));
          R.tool.rotation.x += 0.35;
        }
      } else {
        const on = fs >= f0;
        R.root.visible = on;
        if (R.bar) R.bar.g.visible = false;
        if (!on || !cam || !cam.pos) continue;
        const L = R.built.length;
        const q = 1 / Math.max(2, (env.kits && env.kits.push_ratio) || 8);
        const dA = r.d_start ?? 0.8, fov = r.fov ?? 40;
        const unit = 2 * dA * Math.tan((fov * Math.PI) / 360);           // chiều cao khung tại dA = 1 đơn vị khung
        if (!R.dir) {
          const c0 = env.camAtF ? env.camAtF(f0) : cam;
          const cf = focusWorld(r, R.it || { o: { g: ctx.world } }, R.insideIts);
          R.c0 = cf;
          R.dir = new THREE.Vector3(...c0.pos).sub(cf);
          if (R.dir.lengthSq() < 1e-8) R.dir.set(0, 0, 1);
          R.dir.normalize();
          _m.lookAt(R.dir, new THREE.Vector3(), _up);
          R.quat = new THREE.Quaternion().setFromRotationMatrix(_m);
        }
        const c = R.c0;
        const T = clamp((fs - f0) / Math.max(1, f1 - f0));
        const aShare = r.approach_share ?? 0.22;
        let d, lvl = 0, lt = 0, camFov = fov;
        if (T < aShare) {
          const ta = E('smooth')(T / aShare);
          const p0 = new THREE.Vector3(...cam.pos), l0 = new THREE.Vector3(...cam.look);
          const p1 = c.clone().addScaledVector(R.dir, dA);
          const pp = p0.lerp(p1, ta), ll = l0.lerp(c, ta);
          cam.pos = pp.toArray(); cam.look = ll.toArray(); camFov = cam.fov + (fov - cam.fov) * ta; cam.fov = camFov;
          d = pp.distanceTo(c);
          lt = 0;
          R.built.forEach((b, k) => {
            b.g.visible = k === 0;
            b.mats.forEach((m) => { m.opacity = k === 0 ? clamp((ta - 0.45) / 0.5) : 0; });
          });
        } else {
          const tz = (T - aShare) / (1 - aShare);
          const span = tz * L;
          lvl = Math.min(L - 1, Math.floor(span));
          lt = span - lvl;
          const lastStop = 0.35;                                             // tầng cuối chỉ đẩy một phần (còn nhìn rõ)
          const ee = E('sine')(lt);
          const k = lvl === L - 1 ? ee * lastStop : ee;
          d = dA * Math.pow(q, k);
          cam.pos = c.clone().addScaledVector(R.dir, d).toArray();
          cam.look = c.toArray();
          cam.fov = fov;
          cam.roll = 0;
          R.built.forEach((b, j) => {
            const vis = j === lvl || (j === lvl + 1 && lt > 0.55);
            b.g.visible = vis;
            const op = j === lvl ? 1 : clamp((lt - 0.55) / 0.4);
            b.mats.forEach((m) => { m.opacity = vis ? op : 0; });
          });
        }
        R.built.forEach((b, j) => {
          const s = unit * (j === lvl ? 1 : j === lvl + 1 ? q : 1 / q);
          b.g.position.copy(toLocal(c));
          b.g.quaternion.copy(R.quat);
          b.g.scale.setScalar(s);
        });
        res.dofFocus = d;
        res.noDof = true;
        if (R.bar && (T >= aShare * 0.6)) {
          const lv = R.built[lvl].lv;
          const viewH = (lv.view_h_m ?? 0.01) * (d / dA);                       // chiều cao thật đang thấy
          const viewW = viewH * 9 / 16;
          const ns = niceScale(viewW * (r.bar_frac ?? 0.16));
          const fracW = ns.value_m / viewW;
          const dS = 0.2, hh = dS * Math.tan((cam.fov * Math.PI) / 360), ww = hh * 9 / 16;
          const P = new THREE.Vector3(...cam.pos), Lk = new THREE.Vector3(...cam.look);
          _m.lookAt(P, Lk, _up);
          _q.setFromRotationMatrix(_m);
          const fwd = Lk.clone().sub(P).normalize(), right = new THREE.Vector3(1, 0, 0).applyQuaternion(_q);
          const up = new THREE.Vector3(0, 1, 0).applyQuaternion(_q);
          const x0 = -ww * 0.82, y0 = hh * 0.74;
          const len = fracW * 2 * ww;
          const pos = P.clone().addScaledVector(fwd, dS).addScaledVector(right, x0 + len / 2).addScaledVector(up, y0);
          R.bar.g.visible = true;
          R.bar.g.position.copy(toLocal(pos));
          R.bar.g.quaternion.copy(_q);
          R.bar.g.scale.setScalar(1);
          R.bar.line.scale.set(len, hh * 0.012, 1);
          R.bar.tp.scale.setScalar(ww * 0.5);
          R.bar.tp.position.set(-len / 2 + ww * 0.25, hh * 0.05, 0);
          if (R.bar.tp.userData.setText) R.bar.tp.userData.setText(ns.label);
          res.scaleBar = ns.label;
        }
      }
    }
    return res;
  };
  return { list, update };
}
