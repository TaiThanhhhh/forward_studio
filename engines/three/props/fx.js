// Hạt và hiệu ứng 3D — tách từ engines/three/props.js (PHẦN F2); props.js vẫn là cửa vào và re-export.
import { _hash01, _pot3 } from './kit.js';

export function curlNoise3(x, y, z, seed = 1) {
  const e = 0.04;
  const px1 = _pot3(x + e, y, z, seed), px0 = _pot3(x - e, y, z, seed);
  const py1 = _pot3(x, y + e, z, seed), py0 = _pot3(x, y - e, z, seed);
  const pz1 = _pot3(x, y, z + e, seed), pz0 = _pot3(x, y, z - e, seed);
  const inv = 0.5 / e;
  return [
    (py1[2] - py0[2] - (pz1[1] - pz0[1])) * inv,
    (pz1[0] - pz0[0] - (px1[2] - px0[2])) * inv,
    (px1[1] - px0[1] - (py1[0] - py0[0])) * inv,
  ];
}
function _softDotTex(THREE) {
  if (typeof document === 'undefined') return null;
  const c = document.createElement('canvas'); c.width = 64; c.height = 64;
  const g = c.getContext('2d');
  const grad = g.createRadialGradient(32, 32, 2, 32, 32, 31);
  grad.addColorStop(0, 'rgba(255,255,255,1)');
  grad.addColorStop(0.35, 'rgba(255,244,225,0.65)');
  grad.addColorStop(1, 'rgba(255,240,210,0)');
  g.fillStyle = grad; g.fillRect(0, 0, 64, 64);
  const tex = new THREE.CanvasTexture(c);
  tex.needsUpdate = true;
  return tex;
}

// once = một đợt duy nhất (bụi/tia lúc va chạm của vật lý): mọi hạt xuất phát cùng lúc từ tâm, u 0→1 bay ra rồi tắt;
// mặc định là nguồn phát liên tục (pha hạt lệch nhau, lặp theo u).
export function fx3d(ctx, {
  parent = ctx.world, x = 0, y = 0, z = 0, kind = 'steam', color = null, r = 0.45, n = 12,
  once = false, detail = 'mid', seed = 1, dir = null, size = null, spread = null,
} = {}) {
  const { THREE } = ctx, g = ctx.group(parent, x, y, z);
  const dScale = detail === 'macro' ? 0.45 : detail === 'far' ? 1.55 : 1.0;

  // 1) dust_motes — 500..2000 điểm bụi bắt rim light, additive, size 0.02..0.05, quay rất chậm
  if (kind === 'dust_motes') {
    const cnt = Math.max(500, Math.min(2000, Math.round(n >= 100 ? n : (detail === 'macro' ? 900 : 650))));
    const pos = new Float32Array(cnt * 3);
    const base = new Float32Array(cnt * 3);
    const rad = Math.max(0.25, r * 2.2);
    for (let i = 0; i < cnt; i++) {
      const a = _hash01(i, seed + 1) * Math.PI * 2;
      const rr = Math.pow(_hash01(i, seed + 2), 0.55) * rad;
      const yy = (_hash01(i, seed + 3) - 0.5) * rad * 1.4;
      base[i * 3] = Math.cos(a) * rr;
      base[i * 3 + 1] = yy;
      base[i * 3 + 2] = Math.sin(a) * rr;
      pos[i * 3] = base[i * 3]; pos[i * 3 + 1] = base[i * 3 + 1]; pos[i * 3 + 2] = base[i * 3 + 2];
    }
    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
    const pSize = Math.max(0.015, Math.min(0.06, size ?? (0.032 * dScale)));
    const mat = new THREE.PointsMaterial({
      color: new THREE.Color(ctx.C ? ctx.C(color || '#F4D8A8') : (color || '#F4D8A8')),
      size: pSize, map: _softDotTex(THREE), transparent: true, opacity: 0.62,
      blending: THREE.AdditiveBlending, depthWrite: false, sizeAttenuation: true,
    });
    const pts = new THREE.Points(geo, mat);
    pts.userData.noFrame = true; pts.userData.ndSkip = true;
    g.add(pts);
    const update = (f = 0, u = null) => {
      const tt = (u !== null && u !== undefined ? u * 3.0 : f / 30);
      const arr = geo.attributes.position.array;
      for (let i = 0; i < cnt; i++) {
        const bx = base[i * 3], by = base[i * 3 + 1], bz = base[i * 3 + 2];
        const cv = curlNoise3(bx * 0.9 + tt * 0.14, by * 0.9, bz * 0.9 - tt * 0.11, seed);
        arr[i * 3] = bx + cv[0] * 0.045 * r;
        arr[i * 3 + 1] = by + (cv[1] * 0.045 + tt * 0.025) * r;
        arr[i * 3 + 2] = bz + cv[2] * 0.045 * r;
      }
      geo.attributes.position.needsUpdate = true;
      pts.rotation.y = f * 0.0022;
    };
    update(0, 0);
    return { g, update, setValue: (v) => update(0, v) };
  }

  // 2) strands — sợi mảnh instanced cong theo trường lực curl noise (cận cảnh)
  if (kind === 'strands') {
    const cnt = Math.max(24, Math.min(600, Math.round(n >= 24 ? n : (detail === 'macro' ? 160 : 80))));
    const len = Math.max(0.03, (size ?? 0.14) * dScale);
    const rad0 = len * 0.032;
    const segs = 7;
    const geo = new THREE.CylinderGeometry(rad0 * 0.4, rad0, len, 6, segs, false);
    geo.translate(0, len * 0.5, 0);
    const pa = geo.attributes.position;
    for (let i = 0; i < pa.count; i++) {
      const ty = pa.getY(i) / len;
      pa.setX(i, pa.getX(i) + Math.pow(ty, 1.8) * len * 0.22);
    }
    geo.computeVertexNormals();
    const mat = ctx.toon ? ctx.toon(color || '#D98E46') : new THREE.MeshStandardMaterial({ color: color || '#D98E46', roughness: 0.72 });
    const im = new THREE.InstancedMesh(geo, mat, cnt);
    im.castShadow = false; im.userData.noFrame = true;
    g.add(im);
    const meta = [];
    for (let i = 0; i < cnt; i++) {
      const a = _hash01(i, seed + 11) * Math.PI * 2;
      const rr = Math.sqrt(_hash01(i, seed + 12)) * r;
      meta.push({
        x: Math.cos(a) * rr, y: (_hash01(i, seed + 13) - 0.5) * r * 0.15, z: Math.sin(a) * rr,
        yaw: _hash01(i, seed + 14) * Math.PI * 2,
        tilt: 0.12 + _hash01(i, seed + 15) * 0.36,
        sc: 0.65 + _hash01(i, seed + 16) * 0.7,
        ph: _hash01(i, seed + 17) * 0.55,
      });
    }
    const dum = new THREE.Object3D();
    const update = (f = 0, u = null) => {
      const t = u !== null && u !== undefined ? u : (f % 60) / 60;
      for (let i = 0; i < cnt; i++) {
        const m = meta[i];
        const cv = curlNoise3(m.x * 2.5 + t * 0.8, m.y * 2.5, m.z * 2.5, seed);
        const grow = once ? Math.max(0.02, Math.min(1, (t - m.ph * 0.45) / 0.45)) : 1.0;
        dum.position.set(m.x, m.y, m.z);
        dum.rotation.set(m.tilt + cv[0] * 0.18, m.yaw, cv[2] * 0.18);
        dum.scale.set(m.sc, m.sc * grow, m.sc);
        dum.updateMatrix();
        im.setMatrixAt(i, dum.matrix);
      }
      im.instanceMatrix.needsUpdate = true;
    };
    update(0, 0);
    return { g, update, setValue: (v) => update(0, v) };
  }

  // 3) air_jet — luồng khí có hạt nhỏ đi theo đường cong + nhiễu curl (cơ chế lỗ thoát khí / vòi phun)
  if (kind === 'air_jet') {
    const cnt = Math.max(40, Math.min(400, Math.round(n >= 40 ? n : (detail === 'macro' ? 180 : 110))));
    const dVec = Array.isArray(dir) && dir.length === 3 ? dir : [0, 1, 0];
    const dLen = Math.hypot(...dVec) || 1;
    const dx = dVec[0] / dLen, dy = dVec[1] / dLen, dz = dVec[2] / dLen;
    const geo = new THREE.CapsuleGeometry(Math.max(0.004, (size ?? 0.012) * dScale), Math.max(0.015, (size ?? 0.04) * dScale), 4, 6);
    const mat = new THREE.MeshBasicMaterial({
      color: new THREE.Color(ctx.C ? ctx.C(color || '#9ED8FF') : (color || '#9ED8FF')),
      transparent: true, opacity: 0.72, blending: THREE.AdditiveBlending, depthWrite: false,
    });
    const im = new THREE.InstancedMesh(geo, mat, cnt);
    im.userData.noFrame = true; im.userData.ndSkip = true;
    g.add(im);
    const dum = new THREE.Object3D();
    const sp = spread ?? (r * 0.38);
    const update = (f = 0, u = null) => {
      const t = u !== null && u !== undefined ? u : (f % 45) / 45;
      for (let i = 0; i < cnt; i++) {
        const ph = once ? Math.min(1, t * (0.75 + 0.45 * _hash01(i, seed + 21))) : (t * 2.2 + i / cnt) % 1;
        const dist = ph * r * 2.4;
        const ang = _hash01(i, seed + 22) * Math.PI * 2;
        const cone = (0.06 + ph * ph * 0.94) * sp * Math.sqrt(_hash01(i, seed + 23));
        const px = dx * dist + Math.cos(ang) * cone;
        const py = dy * dist + Math.sin(ang) * cone * (Math.abs(dy) < 0.9 ? 1 : 0.25);
        const pz = dz * dist + Math.sin(ang) * cone;
        const cv = curlNoise3(px * 2.2, py * 2.2 - t * 2.0, pz * 2.2, seed + 5);
        dum.position.set(px + cv[0] * ph * 0.06 * r, py + cv[1] * ph * 0.06 * r, pz + cv[2] * ph * 0.06 * r);
        dum.rotation.set(Math.atan2(dz, dy), ang, -Math.atan2(dx, dy));
        const sc = Math.sin(ph * Math.PI) * (0.5 + 0.7 * _hash01(i, seed + 24));
        dum.scale.set(sc, sc * (1.2 + ph * 1.4), sc);
        dum.updateMatrix();
        im.setMatrixAt(i, dum.matrix);
      }
      im.instanceMatrix.needsUpdate = true;
    };
    update(0, 0);
    return { g, update, setValue: (v) => update(0, v) };
  }

  // 4) debris — mảnh vỡ / hạt vụn bay đạn đạo + xoay tất định
  if (kind === 'debris') {
    const cnt = Math.max(24, Math.min(240, Math.round(n >= 24 ? n : (detail === 'macro' ? 96 : 60))));
    const geo = new THREE.OctahedronGeometry(Math.max(0.006, (size ?? 0.022) * dScale), 0);
    const mat = ctx.toon ? ctx.toon(color || '#9A8E80') : new THREE.MeshStandardMaterial({ color: color || '#9A8E80', roughness: 0.8 });
    const im = new THREE.InstancedMesh(geo, mat, cnt);
    im.castShadow = false; im.userData.noFrame = true;
    g.add(im);
    const dum = new THREE.Object3D();
    const update = (f = 0, u = null) => {
      const t = u !== null && u !== undefined ? u : (f % 45) / 45;
      for (let i = 0; i < cnt; i++) {
        const ph = once ? Math.min(1, t * (0.85 + 0.35 * _hash01(i, seed + 31))) : (t + i / cnt) % 1;
        const a = _hash01(i, seed + 32) * Math.PI * 2;
        const vHor = (0.35 + _hash01(i, seed + 33) * 1.25) * r * 1.9;
        const vUp = (0.6 + _hash01(i, seed + 34) * 1.4) * r * 2.1;
        const px = Math.cos(a) * vHor * ph;
        const py = Math.max(-r * 0.4, vUp * ph - 2.6 * r * ph * ph);
        const pz = Math.sin(a) * vHor * ph;
        dum.position.set(px, py, pz);
        dum.rotation.set(ph * (3 + _hash01(i, seed + 35) * 6), ph * (2 + _hash01(i, seed + 36) * 5), a);
        const sc = Math.max(0.02, (1 - ph * 0.65) * (0.5 + 0.9 * _hash01(i, seed + 37)));
        dum.scale.set(sc * 1.2, sc * 0.8, sc);
        dum.updateMatrix();
        im.setMatrixAt(i, dum.matrix);
      }
      im.instanceMatrix.needsUpdate = true;
    };
    update(0, 0);
    return { g, update, setValue: (v) => update(0, v) };
  }

  // 5) drip — giọt chất lỏng kéo dài khi rơi theo trọng lực (cận cảnh băng tan / lỗ thoát)
  if (kind === 'drip') {
    const cnt = Math.max(8, Math.min(96, Math.round(n >= 8 ? n : (detail === 'macro' ? 28 : 16))));
    const geo = new THREE.SphereGeometry(Math.max(0.008, (size ?? 0.024) * dScale), 12, 10);
    const mat = new THREE.MeshPhysicalMaterial({
      color: new THREE.Color(ctx.C ? ctx.C(color || '#B8E0FF') : (color || '#B8E0FF')),
      roughness: 0.06, metalness: 0.0, clearcoat: 1.0, transparent: true, opacity: 0.85,
    });
    const im = new THREE.InstancedMesh(geo, mat, cnt);
    im.userData.noFrame = true;
    g.add(im);
    const dum = new THREE.Object3D();
    const update = (f = 0, u = null) => {
      const t = u !== null && u !== undefined ? u : (f % 54) / 54;
      for (let i = 0; i < cnt; i++) {
        const ph = once ? Math.min(1, t * (0.8 + 0.4 * _hash01(i, seed + 41))) : (t + i / cnt) % 1;
        const a = _hash01(i, seed + 42) * Math.PI * 2;
        const rr = Math.sqrt(_hash01(i, seed + 43)) * r * 0.45;
        const fall = ph < 0.25 ? 0.04 * (ph / 0.25) : 0.04 + Math.pow((ph - 0.25) / 0.75, 2) * r * 2.3;
        dum.position.set(Math.cos(a) * rr, -fall, Math.sin(a) * rr);
        dum.rotation.set(0, 0, 0);
        const swell = ph < 0.25 ? (0.35 + 0.65 * (ph / 0.25)) : Math.max(0.25, 1 - (ph - 0.25) * 0.45);
        const stretch = ph < 0.25 ? (1 + ph * 1.4) : (1.35 + (ph - 0.25) * 1.6);
        dum.scale.set(swell * 0.85, swell * stretch, swell * 0.85);
        dum.updateMatrix();
        im.setMatrixAt(i, dum.matrix);
      }
      im.instanceMatrix.needsUpdate = true;
    };
    update(0, 0);
    return { g, update, setValue: (v) => update(0, v) };
  }

  const col = color || (kind === 'sparks' || kind === 'burst' || kind === 'fire' ? 'danger' : kind === 'splash' || kind === 'bubbles' ? 'water' : kind === 'shockwave' ? 'accent' : 'white');
  const meshes = [];
  if (kind === 'shockwave' || kind === 'ring') {
    const tr = ctx.add(new THREE.TorusGeometry(r, 0.026, 12, 48), col, 0, 0.04, 0, g, { cast: false });
    tr.rotation.x = Math.PI / 2;
    meshes.push(tr);
  } else {
    const dropR = kind === 'splash' || kind === 'drops' ? Math.min(0.038, Math.max(0.004, r * 0.12)) : 0.055;
    const geo = kind === 'sparks' || kind === 'burst' ? new THREE.ConeGeometry(0.035, 0.14, 8) : new THREE.SphereGeometry(dropR, 14, 10);
    for (let i = 0; i < n; i++) meshes.push(ctx.add(geo, col, 0, 0, 0, g, { cast: false }));
  }
  const update = (f = 0, u = null) => {
    const t = u !== null && u !== undefined ? u : (f % 36) / 36;
    if (kind === 'shockwave' || kind === 'ring') {
      const m = meshes[0], sc = 0.2 + t * 2.4;
      m.scale.set(sc, sc, Math.max(0.1, 1 - t * 0.8));
      m.visible = t > 0.01 && t < 0.99;
      return;
    }
    meshes.forEach((m, i) => {
      const ph = once ? Math.min(1, t * (0.8 + 0.4 * ((i * 0.618) % 1))) : (t + i / meshes.length) % 1;
      m.visible = !once || (t > 0 && ph < 0.98);
      const a = i * 2.39996;
      if (once && (kind === 'steam' || kind === 'smoke')) {    // bụi va chạm: vòng bụi loang sát sàn rồi tan
        const e = 1 - (1 - ph) * (1 - ph), rad = (0.15 + 0.85 * e) * r * 1.6;
        m.position.set(Math.cos(a) * rad, (0.15 + ((i * 0.37) % 1) * 0.5) * e * r, Math.sin(a) * rad);
        const sc = (0.6 + 0.9 * e) * (1 - ph) * 1.4;
        m.scale.set(sc, sc * 0.8, sc);
        return;
      }
      if (kind === 'steam' || kind === 'smoke') {
        const rad = (0.06 + ph * 0.28) * r * 2;
        m.position.set(Math.cos(a + f * 0.05) * rad, ph * r * 2.2, Math.sin(a + f * 0.05) * rad);
        const sc = Math.sin(ph * Math.PI) * (kind === 'smoke' ? 1.6 : 1.1);
        m.scale.set(sc, sc, sc);
      } else if (kind === 'sparks' || kind === 'burst') {
        const d = ph * r * 2.2;
        m.position.set(Math.cos(a) * d, Math.sin(ph * Math.PI) * r * 1.4 - ph * ph * 0.35, Math.sin(a) * d);
        const sc = Math.max(0.05, 1 - ph);
        m.scale.set(sc, sc, sc);
      } else if (kind === 'splash' || kind === 'drops') {
        const d = (0.15 + ph * 0.85) * r * 1.8;
        m.position.set(Math.cos(a) * d, 4 * ph * (1 - ph) * r * 1.6, Math.sin(a) * d);
        const sc = Math.max(0.1, 1 - ph * 0.6);
        m.scale.set(sc, sc, sc);
      } else if (kind === 'bubbles') {
        const rad = 0.18 * r;
        m.position.set(Math.cos(a + ph * 6) * rad, ph * r * 1.8, Math.sin(a + ph * 6) * rad);
        const sc = 0.4 + 0.6 * Math.sin(ph * Math.PI);
        m.scale.set(sc, sc, sc);
      } else {
        m.position.set(Math.cos(a) * 0.18 * r, ph * r * 1.5, Math.sin(a) * 0.18 * r);
        const sc = Math.max(0.1, 1 - ph);
        m.scale.set(sc, sc * 1.6, sc);
      }
    });
  };
  update(0, 0);
  return { g, update, setValue: (v) => update(0, v) };
}
