// D-055: đưa cảnh three.js đang chạy sang Blender. Cảnh ở đây vẫn là khung xương (vị trí, dáng người, máy quay, mốc từ);
// Blender chỉ vẽ lại hình. Bật bằng `takes.T1.blender`; không bật thì tệp này không được nạp.
const near = (a, b) => Math.abs(a - b) < 0.012;
const b64 = (a) => { const u = new Uint8Array(a.buffer, a.byteOffset, a.byteLength), q = []; for (let i = 0; i < u.length; i += 32768) q.push(String.fromCharCode.apply(null, u.subarray(i, i + 32768))); return btoa(q.join('')); };
const flat = (at) => { const n = at.count, k = at.itemSize, o = new Float32Array(n * k), g = ['getX', 'getY', 'getZ', 'getW']; for (let i = 0; i < n; i++) for (let j = 0; j < k; j++) o[i * k + j] = at[g[j]](i); return o; };
const lin = (c) => (c ? c.toArray() : null);

/** Người dựng từ `mannequin`: nhận ra bằng đúng tỉ lệ khung xương, không cần sa bàn khai báo gì. */
function people(scene) {
  const men = [];
  scene.traverse((fo) => {
    const kn = fo.parent, hi = kn && kn.parent, root = hi && hi.parent;
    if (!root || !fo.isGroup || !near(fo.position.y, -0.39) || !near(kn.position.y, -0.4) || Math.abs(hi.position.x) > 0.12) return;
    let m = men.find((x) => x.root === root); if (!m) { m = { root, J: { root } }; men.push(m); }
    const q = hi.position.x > 0 ? 'L' : 'R'; Object.assign(m.J, { [`hip${q}`]: hi, [`knee${q}`]: kn, [`foot${q}`]: fo });
  });
  for (const m of men) m.root.traverse((o) => {
    if (!o.isGroup || !o.parent.isGroup) return;
    if (near(o.position.y, -0.26) && Math.abs(o.parent.position.x) > 0.15) { const q = o.parent.position.x > 0 ? 'L' : 'R'; Object.assign(m.J, { [`el${q}`]: o, [`sh${q}`]: o.parent, torso: o.parent.parent }); }
    if (o.position.y > 0.44 && o.position.y < 0.53 && Math.abs(o.position.x) < 0.01 && !m.J.head) m.J.head = o;
  });
  return men.filter((m) => m.J.torso && m.J.elL && m.J.elR && m.J.kneeL && m.J.kneeR);
}

export function bridge({ THREE, scene, camera, state, draw, W, H }) {
  const renderFrame = (f) => { const st = state(f); draw(f, st); return st.cam; }, inEnv = (o) => { for (let p = o; p; p = p.parent) if (p.userData.env) return true; return false; };
  const seen = (o) => { for (let p = o; p; p = p.parent) if (!p.visible) return false; return true; };
  const label = (o) => o.userData.billboard && o.userData.text !== undefined;
  const pics = new Map();
  const picture = (t) => {                                                        // ảnh vân: canvas hoặc ảnh, kèm cách lặp
    const im = t && t.image; if (!im || !im.width) return null;
    const key = `${t.uuid}:${t.version}`; if (pics.has(key)) return key;
    const k = Math.min(1, 1024 / Math.max(im.width, im.height)), cv = document.createElement('canvas'); cv.width = Math.max(1, im.width * k); cv.height = Math.max(1, im.height * k); cv.getContext('2d').drawImage(im, 0, 0, cv.width, cv.height);
    pics.set(key, { url: cv.toDataURL('image/png'), repeat: t.repeat.toArray(), offset: t.offset.toArray(), clamp: t.wrapS === THREE.ClampToEdgeWrapping, srgb: t.colorSpace === THREE.SRGBColorSpace }); return key;
  };
  const material = (m) => ({ type: m.type, name: m.name, color: lin(m.color), rough: m.roughness ?? null, metal: m.metalness ?? 0, emis: lin(m.emissive), glow: m.emissiveIntensity ?? 0, alpha: m.opacity, clear: m.transparent, add: m.blending === THREE.AdditiveBlending,
    vcol: Boolean(m.vertexColors), map: picture(m.map), amap: picture(m.alphaMap), emap: picture(m.emissiveMap), fog: m.fog !== false, trans: m.transmission ?? 0 });
  const tint = (m) => [...(m.color ? m.color.toArray() : [1, 1, 1]), m.opacity, ...(m.emissive ? m.emissive.toArray() : [0, 0, 0]), m.emissiveIntensity ?? 0];

  /** Toàn bộ cảnh ở các khung `frames`: hình khối một lần, còn lại chỉ ghi thứ đổi theo khung. */
  window.bridgeGrab = (frames) => {
    renderFrame(frames[0]); scene.updateMatrixWorld(true);
    const men = people(scene), owner = (o) => { for (let p = o; p; p = p.parent) { const i = men.findIndex((m) => m.root === p); if (i >= 0) return i; } return -1; };
    const objs = [], lights = [], labels = [], mats = [], geos = {}, id = new Map();
    const matOf = (m) => { if (!id.has(m)) { id.set(m, mats.length); mats.push({ ref: m, ...material(m) }); } return id.get(m); };
    const geoOf = (g) => { const at = g.attributes, key = `${g.uuid}:${at.position.version}`; if (!geos[key]) geos[key] = { p: b64(flat(at.position)), n: at.normal ? b64(flat(at.normal)) : null, uv: at.uv ? b64(flat(at.uv)) : null, c: at.color ? b64(flat(at.color)) : null, cs: at.color ? at.color.itemSize : 0, i: g.index ? b64(new Uint32Array(g.index.array)) : null, groups: g.groups.length > 1 ? g.groups.map((q) => [q.start, q.count, q.materialIndex]) : null, draw: [g.drawRange.start, Number.isFinite(g.drawRange.count) ? g.drawRange.count : -1] }; return key; };
    scene.traverse((o) => {
      if (label(o)) labels.push(o);
      else if (o.isMesh && o.geometry && o.geometry.attributes.position) {
        const ms = [].concat(o.material); let sky = null;
        if (ms[0].type === 'ShaderMaterial') { const u = ms[0].uniforms; if (!u || !u.uHor) return; sky = Object.fromEntries(['uTop', 'uMid', 'uHor', 'uLow', 'uSunC', 'uSun', 'uK'].map((k) => [k, u[k].value.toArray()])); }
        objs.push({ ref: o, sky, geo: sky ? null : [], m: sky ? null : ms.map(matOf), man: owner(o), env: inEnv(o), name: o.name || '', inst: o.isInstancedMesh ? { n: o.count, m: [], c: o.instanceColor ? b64(new Float32Array(o.instanceColor.array.slice(0, o.count * 3))) : null } : null });
      } else if (o.isLight) lights.push({ ref: o, type: o.type, dist: o.distance ?? 0, angle: o.angle ?? 0, soft: o.penumbra ?? 0, shadow: Boolean(o.castShadow) });
    });
    const crowd = men.map((m) => inEnv(m.root)), F = frames.length, M = new Float32Array(F * objs.length * 16), vis = new Uint8Array(F * objs.length), T = new Float32Array(F * mats.length * 8), J = men.map(() => []), cam = [], tags = [], L = [], fog = [], mood = [];
    frames.forEach((f, k) => {
      const eye = renderFrame(f);
      scene.updateMatrixWorld(true);
      objs.forEach((q, i) => {
        const o = q.ref, on = seen(o); vis[k * objs.length + i] = on ? 1 : 0; M.set(o.matrixWorld.elements, (k * objs.length + i) * 16);
        if (q.sky || !on) return;
        const g = geoOf(o.geometry), last = q.geo[q.geo.length - 1]; if (!last || last[1] !== g) q.geo.push([k, g]);
        if (q.inst) { const v = `${o.instanceMatrix.version}`; if (q.ver !== v) { q.ver = v; q.inst.m.push([k, b64(new Float32Array(o.instanceMatrix.array.slice(0, o.count * 16))), o.count]); } }
      });
      mats.forEach((m, i) => T.set(tint(m.ref), (k * mats.length + i) * 8));
      mood.push(men.map((m) => m.root.userData.mood || null));
      men.forEach((m, i) => J[i].push(Object.fromEntries(Object.entries(m.J).map(([n, o]) => [n, [...o.matrixWorld.elements]]))));
      cam.push({ w: [...camera.matrixWorld.elements], fov: camera.fov, look: eye.look });
      L.push(lights.map((l) => ({ on: seen(l.ref), color: l.ref.color.toArray(), ground: l.ref.groundColor ? l.ref.groundColor.toArray() : null, k: l.ref.intensity, at: [...l.ref.matrixWorld.elements.slice(12, 15)], to: l.ref.target ? [...l.ref.target.matrixWorld.elements.slice(12, 15)] : null })));
      fog.push(scene.fog ? { c: scene.fog.color.toArray(), d: scene.fog.density ?? 0, near: scene.fog.near ?? 0, far: scene.fog.far ?? 0 } : null);
      const e = camera.projectionMatrix.elements, v = new THREE.Vector3(), row = [];
      for (const o of labels) {
        if (!seen(o) || o.material.opacity < 0.01) continue;
        v.setFromMatrixPosition(o.matrixWorld).applyMatrix4(camera.matrixWorldInverse); if (v.z > -0.05) continue;
        const x = v.x * e[0] / -v.z, y = v.y * e[5] / -v.z, hx = o.scale.x / 2 * e[0] / -v.z, hy = o.scale.y / 2 * e[5] / -v.z;
        row.push({ pic: picture(o.material.map), a: o.material.opacity, box: [(x - hx + 1) / 2 * W, (1 - y - hy) / 2 * H, (x + hx + 1) / 2 * W, (1 - y + hy) / 2 * H], z: o.renderOrder });
      }
      tags.push(row);
    });
    const bare = (q) => { const { ref, ver, ...rest } = q; return rest; };
    return { frames, objs: objs.map(bare), mats: mats.map(bare), geos, lights: lights.map(bare), M: b64(M), vis: b64(vis), T: b64(T), men: J, mood, crowd, cam, light: L, fog, tags, pics: Object.fromEntries(pics) };
  };
}
