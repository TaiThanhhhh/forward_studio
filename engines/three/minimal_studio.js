// PHẦN M1 — sân khấu tối giản: sàn tối tan vào nền than, vẽ được nét chủ đề (lưới, sân, đường vòng) + quầng ấm mềm luôn nằm
// SAU LƯNG vật chính theo vị trí của nó trên màn hình. Số liệu ở config/minimal_studio.json (job.minimal) — không bảng cứng ở đây.
import { screenColor } from './dataviz.js';
import { channel } from './flight_camera.js';

const radialAlpha = (ctx, inner, outer) => {
  const c = document.createElement('canvas'); c.width = c.height = 512; const g = c.getContext('2d');
  const r = g.createRadialGradient(256, 256, 256 * inner, 256, 256, 256 * outer);
  for (let i = 0; i <= 12; i++) { const t = i / 12, v = Math.round(255 * (1 - t * t * (3 - 2 * t))); r.addColorStop(t, `rgb(${v},${v},${v})`); }
  g.fillStyle = '#000'; g.fillRect(0, 0, 512, 512); g.fillStyle = r; g.beginPath(); g.arc(256, 256, 256 * outer, 0, Math.PI * 2); g.fill();
  return new ctx.THREE.CanvasTexture(c);
};

/** Nét trên sàn khai bằng dữ liệu, toạ độ mét (x phải, z về phía máy): line | rect | circle | arc | grid | dashes */
function drawMarks(g, marks, px, S, colorOf) {
  const X = (x) => S / 2 + x * px, Y = (z) => S / 2 + z * px;
  for (const m of marks || []) {
    g.strokeStyle = colorOf(m.color); g.globalAlpha = m.alpha ?? 0.5; g.lineWidth = Math.max(1.5, (m.w ?? 0.02) * px); g.setLineDash((m.dash || []).map((d) => d * px));
    g.beginPath();
    if (m.k === 'line') { g.moveTo(X(m.a[0]), Y(m.a[1])); g.lineTo(X(m.b[0]), Y(m.b[1])); }
    else if (m.k === 'rect') g.rect(X(m.c[0] - m.size[0] / 2), Y(m.c[1] - m.size[1] / 2), m.size[0] * px, m.size[1] * px);
    else if (m.k === 'circle') g.arc(X(m.c[0]), Y(m.c[1]), m.r * px, 0, Math.PI * 2);
    else if (m.k === 'arc') g.arc(X(m.c[0]), Y(m.c[1]), m.r * px, m.a0 * Math.PI / 180, m.a1 * Math.PI / 180);
    else if (m.k === 'grid') for (let v = -m.half; v <= m.half + 1e-6; v += m.step) { g.moveTo(X(v), Y(-m.half)); g.lineTo(X(v), Y(m.half)); g.moveTo(X(-m.half), Y(v)); g.lineTo(X(m.half), Y(v)); }
    g.stroke();
  }
  g.globalAlpha = 1; g.setLineDash([]);
}

export function buildMinimalStudio(ctx, P, BASE) {
  const { THREE } = ctx, cfg = (ctx.job && ctx.job.minimal) || {}, F = { ...(cfg.floor || {}), ...(P.floor || {}) }, H = { ...(cfg.halo || {}), ...(P.halo || {}) };
  const root = new THREE.Group(); root.userData.noFrame = true; ctx.world.add(root);
  const flag = (me) => { me.userData.noFrame = true; me.castShadow = false; return me; };
  if (F.show !== false) {
    const r = F.radius ?? 9, fl = flag(new THREE.Mesh(new THREE.CircleGeometry(r, 96),
      new THREE.MeshStandardMaterial({ color: ctx.C(F.color || '#1b1d22'), roughness: 0.96, metalness: 0, envMapIntensity: 0.25, transparent: true, depthWrite: false,
        alphaMap: radialAlpha(ctx, F.fade_from ?? 0.3, 1) })));
    fl.rotation.x = -Math.PI / 2; fl.position.y = BASE + (F.y ?? 0); fl.receiveShadow = true; fl.renderOrder = -4; root.add(fl);
    const marks = F.marks || (cfg.floor_themes || {})[P.floor_theme || F.theme || 'plain'];
    if (!marks) throw new Error(`minimal_studio: floor_theme '${P.floor_theme}' không có (có: ${Object.keys(cfg.floor_themes || {}).join(', ')})`);
    if (marks.length) {
      const S = 3072, c = document.createElement('canvas'); c.width = c.height = S; const g = c.getContext('2d'), span = F.span ?? r * 2;
      drawMarks(g, marks, S / span, S, (k) => ctx.C(k || F.line || '#7d828c'));
      const rg = g.createRadialGradient(S / 2, S / 2, S * 0.5 * (F.line_fade_from ?? 0.55), S / 2, S / 2, S * 0.5);
      rg.addColorStop(0, 'rgba(0,0,0,1)'); rg.addColorStop(1, 'rgba(0,0,0,0)'); g.globalCompositeOperation = 'destination-in'; g.fillStyle = rg; g.fillRect(0, 0, S, S);
      const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 16;
      const ln = flag(new THREE.Mesh(new THREE.PlaneGeometry(span, span), new THREE.MeshBasicMaterial({ map: t, transparent: true, depthWrite: false, fog: false })));
      ln.rotation.x = -Math.PI / 2; ln.position.y = BASE + (F.y ?? 0) + 0.003; ln.renderOrder = -3; ln.userData.ndSkip = true; root.add(ln);
    }
  }
  let halo = null;
  if (H.show !== false) {
    // độ ấm/độ sáng quầng: nơi DUY NHẤT màu theo mạch truyện (color script H2) được đổi trong look này
    const plan = P.color_plan && typeof P.color_plan === 'object' ? P.color_plan : {}, warm = Math.max(0, Math.min(1, plan.halo_warm ?? H.warm ?? 0.5));
    const col = screenColor(ctx, H.cool || '#3a3f49').lerp(screenColor(ctx, H.color || '#6a5238'), warm).multiplyScalar((H.strength ?? 1) * (plan.halo ?? 1));
    halo = flag(new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.ShaderMaterial({
      uniforms: { uC: { value: col }, uP: { value: H.falloff ?? 2.1 } },
      vertexShader: 'varying vec2 vU; void main(){ vU = uv*2.-1.; gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.); }',
      // nhiễu nửa mức xám: quầng rất tối mà mịn → không có vạch bậc màu sau khi nén video
      fragmentShader: 'uniform vec3 uC; uniform float uP; varying vec2 vU; float h(vec2 p){ return fract(sin(dot(p, vec2(12.9898,78.233)))*43758.5453); } void main(){ float r = clamp(length(vU), 0., 1.); float a = pow(1.-r*r, uP); gl_FragColor = vec4(uC*a*(1.+(h(gl_FragCoord.xy)-.5)*.05), 0.); }',
      blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, transparent: true, depthWrite: false, fog: false })));
    halo.userData.ndSkip = true; halo.userData.billboard = true; halo.renderOrder = -6; halo.frustumCulled = false; root.add(halo);
  }
  const v = new THREE.Vector3(), f = new THREE.Vector3(), r = new THREE.Vector3(), u = new THREE.Vector3();
  /** gọi SAU khi máy đã chốt vị trí (frame_fill, chừa phụ đề): quầng nằm đúng sau vật chính trên màn hình */
  const TR = Array.isArray(P.halo_track) && P.halo_track.length > 1 && P.halo_track.every((k) => k.warm !== null && k.warm !== undefined) ? P.halo_track : null;
  const cool = screenColor(ctx, H.cool || '#3a3f49'), hot = screenColor(ctx, H.color || '#6a5238');
  const onCamera = (cam, center, radius, F = 0) => {
    if (!halo) return;
    if (TR) {                                                // một cú máy liền: độ ấm/độ sáng trôi theo mạch truyện
      const at = (k) => channel(TR.map((q) => q.f), TR.map((q) => q[k]), F)[0];
      halo.material.uniforms.uC.value.copy(cool).lerp(hot, at('warm')).multiplyScalar((H.strength ?? 1) * at('halo'));
    }
    const far = H.distance ?? 60, tV = Math.tan(cam.fov * Math.PI / 360);
    cam.matrixWorld.extractBasis(r, u, f); f.negate(); v.copy(center).sub(cam.position);
    const z = Math.max(0.1, v.dot(f)), lim = H.max_shift ?? 0.45, nx = Math.max(-lim, Math.min(lim, v.dot(r) / (z * tV * cam.aspect))), ny = Math.max(-lim, Math.min(lim, v.dot(u) / (z * tV)));
    const sz = Math.max(H.min_size ?? 0.9, Math.min(H.max_size ?? 1.5, (radius / (z * tV)) * (H.spread ?? 2.2)));
    halo.position.copy(cam.position).addScaledVector(f, far).addScaledVector(r, nx * far * tV * cam.aspect).addScaledVector(u, (ny + (H.lift ?? 0.04)) * far * tV);
    halo.quaternion.copy(cam.quaternion); halo.scale.setScalar(2 * far * tV * sz);
  };
  return { onCamera, tick: null };
}

/** Máy đi liền qua mọi mốc: đường cong Hermite đều nhịp thay cho làm mềm từng đoạn (máy khựng ở mỗi mốc giữa). */
export function throughKeys(keys, step = 3) {
  const ks = (keys || []).filter((k) => k && Array.isArray(k.pos) && Array.isArray(k.look));
  if (ks.length < 3 || ks.length !== keys.length || keys.some((k) => k.follow || k.orbit || k.look_at)) return keys;
  const vec = (k) => [...k.pos, ...k.look, k.fov ?? 38], V = ks.map(vec), F = ks.map((k) => k.f), n = ks.length;
  const slope = (i, q) => { const a = Math.max(0, i - 1), b = Math.min(n - 1, i + 1); return (V[b][q] - V[a][q]) / Math.max(1, F[b] - F[a]); };
  const out = [];
  for (let i = 0; i < n - 1; i++) {
    const L = Math.max(1, F[i + 1] - F[i]);
    for (let f = F[i]; f < F[i + 1]; f += step) {
      const t = (f - F[i]) / L, t2 = t * t, t3 = t2 * t;
      const v = V[i].map((a, q) => a * (2 * t3 - 3 * t2 + 1) + slope(i, q) * L * (t3 - 2 * t2 + t) + V[i + 1][q] * (3 * t2 - 2 * t3) + slope(i + 1, q) * L * (t3 - t2));
      out.push({ ...(f === F[i] ? ks[i] : {}), f, pos: v.slice(0, 3), look: v.slice(3, 6), fov: v[6], ease: 'linear' });
    }
  }
  out.push({ ...ks[n - 1], ease: 'linear' });
  return out;
}

/** Hộp chiếu NDC ôm sát hình: gộp hộp của từng lưới đang thấy (bỏ nét số liệu, nhãn), không lấy hộp bao cả nhóm. */
export function tightNDC(objs, camera, THREE) {
  const v = new THREE.Vector3(), m = new THREE.Matrix4(), r = { minX: 1e9, maxX: -1e9, minY: 1e9, maxY: -1e9, parts: [] };
  camera.updateMatrixWorld(true);
  const one = (b, mat) => {
    const q = { minX: 1e9, maxX: -1e9, minY: 1e9, maxY: -1e9 };
    for (let i = 0; i < 8; i++) {
      v.set(i & 1 ? b.max.x : b.min.x, i & 2 ? b.max.y : b.min.y, i & 4 ? b.max.z : b.min.z).applyMatrix4(mat).applyMatrix4(camera.matrixWorldInverse);
      if (v.z > -0.05) return;                                   // có góc ở sau máy: không đo được, bỏ
      v.applyMatrix4(camera.projectionMatrix);
      q.minX = Math.min(q.minX, v.x); q.maxX = Math.max(q.maxX, v.x); q.minY = Math.min(q.minY, v.y); q.maxY = Math.max(q.maxY, v.y);
    }
    if (q.maxX < -1 || q.minX > 1 || q.maxY < -1 || q.minY > 1) return;      // ngoài khung
    r.parts.push(q);
    r.minX = Math.min(r.minX, q.minX); r.maxX = Math.max(r.maxX, q.maxX); r.minY = Math.min(r.minY, q.minY); r.maxY = Math.max(r.maxY, q.maxY);
  };
  const walk = (o) => {
    if (!o.visible) return;
    if (o.isMesh && !o.userData.ndSkip && !o.userData.noFrame && o.geometry && !(o.material && o.material.opacity < 0.2)) {
      if (!o.geometry.boundingBox) o.geometry.computeBoundingBox();
      const b = o.geometry.boundingBox;
      if (o.isInstancedMesh) for (let i = 0; i < o.count; i++) { o.getMatrixAt(i, m); one(b, m.premultiply(o.matrixWorld)); }
      else one(b, o.matrixWorld);
    }
    o.children.forEach(walk);
  };
  for (const o of objs) { o.updateMatrixWorld(true); walk(o); }
  return r.minX < r.maxX ? r : null;
}
