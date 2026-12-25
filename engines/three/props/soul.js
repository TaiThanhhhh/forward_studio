// "Có hồn" (D-048): bật từng video bằng `takes.T1.soul` (true hoặc {skin, hair, shirt, shorts, shoe, grade…}), số liệu nền ở
// config/minimal_studio.json → cinema.soul. Gồm: da và tóc người thật thay thạch cao, mắt sống (lòng trắng, tròng, mí, ánh mắt đảo),
// lồng ngực thở, bụi/phấn lơ lửng trong nắng, đèn ven mạnh theo màu mặt trời. Không bật thì mọi thứ y như cũ. Hàm thuần theo frame.
const isObj = (v) => v && typeof v === 'object' && !Array.isArray(v);
const hsh = (i, k = 0) => { const s = Math.sin(i * 127.1 + k * 311.7) * 43758.5453; return s - Math.floor(s); };
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), mix = (a, b, t) => a + (b - a) * t, smooth = (t) => { const x = clamp(t); return x * x * (3 - 2 * x); };

/** Bộ số của video này: config + phần ghi đè ở storyboard; null = không bật. */
export function soulOf(job) {
  const want = job && job.params && job.params.soul, base = job && job.minimal && job.minimal.cinema && job.minimal.cinema.soul;
  if (!want || !base) return null;
  const out = { ...base }; if (isObj(want)) for (const [k, v] of Object.entries(want)) out[k] = isObj(v) && isObj(base[k]) ? { ...base[k], ...v } : v;
  out.place = out.place ? { ...(job.minimal.cinema.place_fx || {}), ...(isObj(out.place) ? out.place : {}) } : null;      // D-049: phông nền bậc cao, tắt sẵn
  return out;
}

/** Màu da: nhám vừa, ửng đỏ nhẹ từ bên trong (giả tán xạ dưới da) nên phần tối không xám như thạch cao. */
export function skin(ctx, m, tone) {
  const s = ctx.soul, c = ctx.C(tone || s.skin); m.color.set(c); m.roughness = 0.58; m.envMapIntensity = 0.5;
  if (m.emissive) { m.emissive.set(ctx.C(s.flush || '#7a2a16')); m.emissiveIntensity = s.flush_k ?? 0.09; } return m;
}

/** Mắt sống: nhãn cầu xoay theo ánh nhìn, tròng + con ngươi, đốm sáng, hai mí khép mở. Trả {update(open, yaw, pitch)}. */
export function eyes(ctx, head, skinM, { iris = '#5a3a22' } = {}) {
  const { THREE } = ctx, S = (r, a, b) => new THREE.SphereGeometry(r, 28, 18, 0, Math.PI * 2, a, b), std = (c, o) => new THREE.MeshStandardMaterial({ color: ctx.C(c), roughness: 0.22, envMapIntensity: 0.7, ...o });
  const white = std('#f1ece4'), col = std(iris), pupil = std('#0b0a0c', { roughness: 0.1 }), lash = std('#1a1412', { roughness: 0.8 }), glint = new THREE.MeshBasicMaterial({ color: 0xffffff, fog: false }), R = 0.0225;
  const pair = [-1, 1].map((s) => {
    const g = new THREE.Group(); g.position.set(s * 0.0365, 0.1665, 0.0868); g.rotation.y = s * 0.16; head.add(g);
    const put = (geo, m, par) => { const o = new THREE.Mesh(geo, m); par.add(o); return o; }, ball = new THREE.Group(); g.add(ball); put(S(R, 0, Math.PI), white, ball);
    const front = (r, a, m) => { const o = put(S(r, 0, a), m, ball); o.rotation.x = Math.PI / 2; return o; }; front(R * 1.012, 0.52, col); front(R * 1.022, 0.27, pupil);
    const spark = put(new THREE.SphereGeometry(0.0027, 10, 8), glint, g); spark.position.set(-0.0055, 0.0065, R * 0.985);
    const up = new THREE.Group(), low = new THREE.Group(); g.add(up, low); put(S(R * 1.07, 0, Math.PI / 2), skinM, up); const l = put(S(R * 1.07, 0, Math.PI / 2), skinM, low); l.rotation.x = Math.PI;
    const rim = put(new THREE.TorusGeometry(R * 1.07, 0.0014, 8, 40), lash, up); rim.rotation.x = Math.PI / 2; return { g, ball, up, low };
  });
  return (open, yaw, pitch) => { for (const e of pair) { e.ball.rotation.set(pitch, yaw, 0); e.up.rotation.x = mix(0.3, -0.52, open); e.low.rotation.x = mix(0.26, 0.5, clamp(open)); } };
}

/** Ánh mắt đảo tự nhiên: nhìn một điểm 0,7–1,6 giây rồi liếc nhanh sang điểm khác. → [xoay, cúi] rad. */
export function gaze(t, seed = 0) {
  let a = 0, i = 0; while (i < 400) { const d = 0.7 + 0.9 * hsh(i, seed + 1); if (a + d > t) break; a += d; i++; }
  const at = (k) => (k < 0 ? [0, 0] : [(hsh(k, seed + 2) - 0.5) * 0.44, (hsh(k, seed + 3) - 0.5) * 0.16]), p = at(i - 1), q = at(i), u = smooth((t - a) / 0.07);
  return [mix(p[0], q[0], u), mix(p[1], q[1], u)];
}

/** Bụi/phấn hoa lơ lửng quanh chủ thể: hạt mềm bắt sáng, trôi rất chậm. `box` = nửa khối (m) quanh tâm máy đang nhìn. */
export function motes(ctx, q) {
  const { THREE } = ctx, n = q.n ?? 90, c = document.createElement('canvas'); c.width = c.height = 64; const g = c.getContext('2d'), r = g.createRadialGradient(32, 32, 0, 32, 32, 32);
  r.addColorStop(0, 'rgba(255,255,255,1)'); r.addColorStop(0.35, 'rgba(255,255,255,0.55)'); r.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = r; g.fillRect(0, 0, 64, 64);
  const geo = new THREE.BufferGeometry(), pos = new Float32Array(n * 3); geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  const m = new THREE.PointsMaterial({ map: new THREE.CanvasTexture(c), color: ctx.C(q.color || '#ffe9c4'), size: q.size ?? 0.028, sizeAttenuation: true, transparent: true, opacity: q.opacity ?? 0.5, depthWrite: false, blending: THREE.AdditiveBlending, fog: false });
  const o = new THREE.Points(geo, m); o.frustumCulled = false; o.userData.noFrame = true; o.userData.ndSkip = true; o.renderOrder = 6; ctx.world.add(o);
  const [bx, by, bz] = q.box || [3.2, 1.9, 3.2], wrap = (x, a) => ((x + a) % (2 * a) + 2 * a) % (2 * a) - a;
  return (t, look) => {                             // hạt đứng yên trong thế giới: máy đi thì chúng trượt qua (thị sai), không dính theo máy
    for (let i = 0; i < n; i++) {
      const x = hsh(i, 1) * 2 * bx + 0.05 * t * (hsh(i, 4) - 0.3) + 0.08 * Math.sin(t * 0.5 + i), y = hsh(i, 2) * 2 * by - 0.035 * t * (0.5 + hsh(i, 5)) + 0.05 * Math.sin(t * 0.7 + i * 2), z = hsh(i, 3) * 2 * bz + 0.08 * Math.cos(t * 0.4 + i * 1.7);
      pos[i * 3] = look[0] + wrap(x - look[0], bx); pos[i * 3 + 1] = look[1] + wrap(y - look[1], by); pos[i * 3 + 2] = look[2] + wrap(z - look[2], bz);
    }
    geo.attributes.position.needsUpdate = true;
  };
}

/** Đèn của nơi quay theo tỉ lệ điện ảnh: đèn phụ thấp đi, đèn ven mạnh lên và mang màu mặt trời, nền trời bớt sáng. */
export function lightCfg(cfg, s) {
  const L = s.light || {}, own = cfg.soul || {}, k = (n) => (own[n] ?? 1) * (L[n] ?? 1), rig = cfg.rig || {}, warm = own.rim_color || (cfg.sun && cfg.sun.color) || '#ffd6a0';
  return { ...cfg, rig: { ...rig, key_mult: (rig.key_mult ?? 1) * k('key'), fill_mult: (rig.fill_mult ?? 1) * k('fill'), rim_mult: (rig.rim_mult ?? 1) * k('rim'), rim_a_color: warm, ...(L.key_pos ? { key_pos: own.key_pos || L.key_pos } : {}), ...(own.key_color ? { key_color: own.key_color } : {}), ...(own.fill_color || L.fill_color ? { fill_color: own.fill_color || L.fill_color } : {}) },
    hemi: cfg.hemi ? { ...cfg.hemi, intensity: (cfg.hemi.intensity ?? 1) * k('hemi') } : cfg.hemi, sun: cfg.sun ? { ...cfg.sun, intensity: (cfg.sun.intensity ?? 0) * k('sun') } : cfg.sun, dof: cfg.dof ? { ...cfg.dof, cinf: (cfg.dof.cinf ?? 0) * k('dof') } : cfg.dof };
}
