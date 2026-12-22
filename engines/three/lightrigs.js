// Vòng 28 (WP-2) — Preset ánh sáng có tên (light_rig) + dải sáng quét (light_sweep) cho cảnh `stage`.
// Số liệu xuất phát (key/rim/env/fog/exposure) học từ `cumalibilgic/cinematic-3d-video` (MIT, `references/looks.md`
// & `cinematography.md`, SHA 78c664d7fb69) và ý tưởng `sheen-sweep`/`spotlight-sweep` từ `Vincentwei1021/video-shotcraft`
// (Apache-2.0, SHA 24243efc76d8), viết lại theo trục camera + vật hero của engine `forward_studio`.
// 100% tất định: vị trí đèn & góc quay rim là hàm thuần theo (cam, target, u).

import { volumetricSpotlight } from './props.js';

export const LIGHT_RIG_NAMES = [
  'three_point',
  'rim_macro',
  'product_soft',
  'practical_night',
  'silhouette',
  'detail_dark',
  'detail_bright',
  'minimal_studio',
];

const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));

// Cấu hình từng preset: tỉ lệ key:fill thật, nhiệt màu, hai rim màu bù quay chậm, sương chiều sâu & exposure.
export const LIGHT_RIGS = {
  three_point: {
    ratio: '4:1',
    key: { color: '#fff3e2', intensity: 6.2, pos: [0.78, 0.95, 0.72], shadow: true, angle: 40, penumbra: 0.68 },
    fill: { color: '#9abaff', intensity: 1.55, pos: [-0.90, 0.42, 0.78] },
    rimA: { color: '#ff9640', intensity: 5.2, pos: [0.68, 0.62, -0.95], orbitDeg: 18 },
    rimB: { color: '#38c4dc', intensity: 3.8, pos: [-0.78, 0.44, -0.88], orbitDeg: -16 },
    hemi: { sky: '#3e527a', ground: '#0b0c10', intensity: 0.30 },
    env: 0.60,
    fogExp: 0.034,
    fogColor: '#05070d',
    exposure: 0.96,
    volumetric: false,
  },
  rim_macro: {
    ratio: '8:1',
    // Đèn chủ/rim ấm ngược sáng từ phía sau-trên (đổ bóng dài về phía máy + đốt sáng viền sợi cao su)
    key: { color: '#ff9230', intensity: 8.4, pos: [0.18, 0.68, -1.08], shadow: true, angle: 36, penumbra: 0.72 },
    // Fill lạnh dịu từ phía trước-trên (tỉ lệ ~8:1): giữ khối gai cao su màu than chì thật (không bị bệt cam)
    fill: { color: '#b4ceff', intensity: 1.05, pos: [-0.45, 0.88, 0.92] },
    // Hai rim bổ trợ quay chậm: cam ấm rọi thấp bên phải + xanh mát tách cạnh phía trái
    rimA: { color: '#ff7e22', intensity: 6.4, pos: [0.88, 0.38, -0.82], orbitDeg: 16 },
    rimB: { color: '#64b8f0', intensity: 3.2, pos: [-0.90, 0.56, -0.45], orbitDeg: -14 },
    hemi: { sky: '#384c72', ground: '#08090e', intensity: 0.24 },
    env: 0.48,
    fogExp: 0.040,
    fogColor: '#04060b',
    exposure: 0.92,
    volumetric: true,
    volColor: '#ff9438',
    volOpacity: 0.026,
  },
  product_soft: {
    ratio: '3:1',
    key: { color: '#f6f7fa', intensity: 6.4, pos: [-0.62, 1.08, 0.82], shadow: true, angle: 44, penumbra: 0.82 },
    fill: { color: '#c4d8ff', intensity: 2.1, pos: [0.85, 0.45, 0.76] },
    rimA: { color: '#ffe0b8', intensity: 4.8, pos: [0.76, 0.65, -0.90], orbitDeg: 14 },
    rimB: { color: '#bcd6ff', intensity: 3.8, pos: [-0.78, 0.55, -0.86], orbitDeg: -14 },
    hemi: { sky: '#526484', ground: '#101218', intensity: 0.34 },
    env: 0.82,
    fogExp: 0.028,
    fogColor: '#080a10',
    exposure: 0.94,
    volumetric: false,
  },
  practical_night: {
    ratio: '6:1',
    key: { color: '#ffad58', intensity: 7.2, pos: [0.62, 0.85, 0.48], shadow: true, angle: 42, penumbra: 0.75 },
    fill: { color: '#789be0', intensity: 1.2, pos: [-0.88, 0.48, 0.72] },
    rimA: { color: '#ff8a36', intensity: 5.0, pos: [0.82, 0.48, -0.85], orbitDeg: 12 },
    rimB: { color: '#7ea8ff', intensity: 3.4, pos: [-0.72, 0.68, -0.92], orbitDeg: -10 },
    hemi: { sky: '#324268', ground: '#0a0808', intensity: 0.24 },
    env: 0.48,
    fogExp: 0.038,
    fogColor: '#05070d',
    exposure: 0.95,
    volumetric: true,
    volColor: '#ffad58',
    volOpacity: 0.030,
  },
  silhouette: {
    ratio: '12:1',
    key: { color: '#a8c2f8', intensity: 0.75, pos: [-0.35, 0.62, 1.05], shadow: false, angle: 50, penumbra: 0.9 },
    fill: { color: '#5874ad', intensity: 0.45, pos: [0.65, 0.35, 0.9] },
    rimA: { color: '#ff8a30', intensity: 9.6, pos: [0.62, 0.55, -1.05], orbitDeg: 20 },
    rimB: { color: '#3cc8e0', intensity: 7.6, pos: [-0.66, 0.48, -1.02], orbitDeg: -20 },
    hemi: { sky: '#1e2a44', ground: '#040406', intensity: 0.14 },
    env: 0.28,
    fogExp: 0.044,
    fogColor: '#03050a',
    exposure: 0.92,
    volumetric: true,
    volColor: '#ff9640',
    volOpacity: 0.035,
  },
  // PHẦN T1 (D-033): dark mode đầy đủ nguồn sáng thực tế (đèn trần dải, màn hình, rim tách nhân vật #F2A33A/#9FB4FF)
  detail_dark: {
    ratio: '3:1',
    key: { color: '#DCE8FF', intensity: 5.4, pos: [0.65, 1.05, 0.85], shadow: true, angle: 48, penumbra: 0.78 },
    fill: { color: '#7D97C8', intensity: 1.95, pos: [-0.88, 0.55, 0.82] },
    rimA: { color: '#F2A33A', intensity: 6.2, pos: [0.72, 0.58, -0.92], orbitDeg: 10 },
    rimB: { color: '#9FB4FF', intensity: 5.0, pos: [-0.75, 0.52, -0.88], orbitDeg: -10 },
    hemi: { sky: '#495C82', ground: '#181E2C', intensity: 0.58 },
    env: 0.78,
    fogExp: 0.018,
    fogColor: '#141A26',
    exposure: 1.06,
    volumetric: false,
  },
  // PHẦN T1: biến thể sáng (key lớn mềm, fill mạnh, set kem/xám nhạt)
  detail_bright: {
    ratio: '2:1',
    key: { color: '#FFF7EC', intensity: 6.8, pos: [0.55, 1.15, 0.92], shadow: true, angle: 54, penumbra: 0.88 },
    fill: { color: '#D8E4F8', intensity: 3.4, pos: [-0.85, 0.65, 0.88] },
    rimA: { color: '#F2A33A', intensity: 4.4, pos: [0.70, 0.62, -0.90], orbitDeg: 8 },
    rimB: { color: '#FFFFFF', intensity: 3.6, pos: [-0.72, 0.58, -0.86], orbitDeg: -8 },
    hemi: { sky: '#DDE6F4', ground: '#8E99AC', intensity: 0.88 },
    env: 1.05,
    fogExp: 0.012,
    fogColor: '#CFD8E4',
    exposure: 1.10,
    volumetric: false,
  },
  // PHẦN M1: một đèn chính lớn, mềm; đèn phụ thấp để khối vẫn tròn; rim trắng rất nhẹ; độ phơi sáng cố định mọi shot
  minimal_studio: {
    ratio: '4:1',
    key: { color: '#FFF4E6', intensity: 6.0, pos: [0.62, 1.2, 0.78], shadow: true, angle: 52, penumbra: 0.95 },
    fill: { color: '#CBD3E2', intensity: 1.25, pos: [-0.95, 0.4, 0.8] },
    rimA: { color: '#FFF1DE', intensity: 2.6, pos: [-0.7, 0.75, -0.9], orbitDeg: 0 },
    rimB: { color: '#D5DBE8', intensity: 1.4, pos: [0.85, 0.5, -0.8], orbitDeg: 0 },
    hemi: { sky: '#C9CEDA', ground: '#2B2723', intensity: 0.5 },
    env: 0.5,
    fogExp: 0.006,
    fogColor: '#17191E',
    exposure: 1.0,
    volumetric: false,
  },
};

/**
 * Xây hệ đèn preset cho cảnh `stage` + tuỳ chọn `light_sweep`.
 * spec: chuỗi tên preset ("rim_macro") hoặc object {name, target, exposure, fog_exp, volumetric, key_mult, rim_mult...}
 */
export function buildLightRig(ctx, spec, sweepSpec) {
  const { THREE } = ctx;
  const cfgObj = typeof spec === 'string' ? { name: spec } : (spec && typeof spec === 'object' ? spec : null);
  const name = cfgObj && cfgObj.name ? cfgObj.name : null;
  const preset = name ? LIGHT_RIGS[name] : null;
  if (name && !preset) {
    throw new Error(`lightrigs: preset '${name}' không có (có: ${LIGHT_RIG_NAMES.join(', ')})`);
  }

  const root = new THREE.Group();
  ctx.world.add(root);

  let keyLight = null, fillLight = null, rimA = null, rimB = null, volCone = null;
  if (preset) {
    const kCol = ctx.C(cfgObj.key_color || preset.key.color);
    keyLight = new THREE.SpotLight(
      kCol,
      preset.key.intensity,
      0,
      ((cfgObj.key_angle ?? preset.key.angle) * Math.PI) / 180,
      cfgObj.key_penumbra ?? preset.key.penumbra,
      2,
    );
    keyLight.castShadow = cfgObj.shadow !== undefined ? Boolean(cfgObj.shadow) : Boolean(preset.key.shadow);
    if (keyLight.castShadow) {
      keyLight.shadow.mapSize.set(2048, 2048);
      keyLight.shadow.bias = -0.0004;
      keyLight.shadow.normalBias = 0.015;
      keyLight.shadow.radius = 3;
    }
    root.add(keyLight);
    root.add(keyLight.target);

    fillLight = new THREE.PointLight(ctx.C(cfgObj.fill_color || preset.fill.color), preset.fill.intensity, 0, 2);
    root.add(fillLight);

    rimA = new THREE.PointLight(ctx.C(cfgObj.rim_a_color || preset.rimA.color), preset.rimA.intensity, 0, 2);
    rimB = new THREE.PointLight(ctx.C(cfgObj.rim_b_color || preset.rimB.color), preset.rimB.intensity, 0, 2);
    root.add(rimA);
    root.add(rimB);

    const wantVol = cfgObj.volumetric !== undefined ? Boolean(cfgObj.volumetric) : Boolean(preset.volumetric);
    if (wantVol && volumetricSpotlight) {
      volCone = volumetricSpotlight(ctx, {
        parent: root,
        x: 0, y: 0, z: 0,
        rTop: 0.14, rBot: 0.95, h: 1.8,
        color: ctx.C(cfgObj.vol_color || preset.volColor || preset.rimA.color),
        opacity: cfgObj.vol_opacity ?? preset.volOpacity ?? 0.03,
        pool: false,
      });
    }
  }

  // Dải sáng quét 1 lần qua vật hero (ý tưởng sheen-sweep / spotlight-sweep, tuyến tính theo u)
  let sweepLight = null;
  const sw = sweepSpec && typeof sweepSpec === 'object' ? sweepSpec : (cfgObj && cfgObj.sweep ? cfgObj.sweep : null);
  if (sw) {
    sweepLight = new THREE.SpotLight(
      ctx.C(sw.color || '#ffe0a8'),
      0,
      0,
      ((sw.angle ?? 16) * Math.PI) / 180,
      sw.penumbra ?? 0.78,
      2,
    );
    sweepLight.castShadow = false;
    root.add(sweepLight);
    root.add(sweepLight.target);
  }

  const fwd = new THREE.Vector3();
  const rgt = new THREE.Vector3();
  const up = new THREE.Vector3();
  const worldUp = new THREE.Vector3(0, 1, 0);
  const tmp = new THREE.Vector3();

  const placeRel = (target, rel, dist, orbitRad = 0) => {
    // rel = [rx, ry, rz] trong hệ camera (+z hướng về máy, -z phía sau vật hero)
    const ca = Math.cos(orbitRad), sa = Math.sin(orbitRad);
    const rx = rel[0] * ca - rel[2] * sa;
    const rz = rel[0] * sa + rel[2] * ca;
    const ry = rel[1];
    tmp.set(target[0], target[1], target[2])
      .addScaledVector(rgt, rx * dist)
      .addScaledVector(up, ry * dist)
      .addScaledVector(fwd, -rz * dist);
    return tmp;
  };

  /**
   * Cập nhật vị trí/cường độ đèn theo camera & mục tiêu ở khung hình hiện tại.
   * Cường độ đèn nhân theo `dist^2` để ánh sáng đồng đều bất kể hero cỡ 0.1 m hay 1.5 m.
   */
  const update = (cam, targetPos, u = 0, radius = 0.4) => {
    const t = targetPos || cam.look || [0, 0, 0];
    fwd.set(t[0] - cam.pos[0], t[1] - cam.pos[1], t[2] - cam.pos[2]);
    const camDist = Math.max(0.25, fwd.length());
    fwd.normalize();
    rgt.crossVectors(fwd, worldUp);
    if (rgt.lengthSq() < 1e-5) rgt.set(1, 0, 0);
    else rgt.normalize();
    up.crossVectors(rgt, fwd).normalize();

    const dist = Math.max(0.55, Math.min(camDist * 1.45, Math.max(radius * 3.6, camDist * 0.95)));
    const d2 = dist * dist;

    if (preset) {
      const kMult = cfgObj.key_mult ?? 1.0;
      const fMult = cfgObj.fill_mult ?? 1.0;
      const rMult = cfgObj.rim_mult ?? 1.0;

      keyLight.position.copy(placeRel(t, preset.key.pos, dist * 1.15, 0));
      keyLight.target.position.set(t[0], t[1], t[2]);
      keyLight.intensity = preset.key.intensity * d2 * 1.32 * kMult;

      fillLight.position.copy(placeRel(t, preset.fill.pos, dist * 1.05, 0));
      fillLight.intensity = preset.fill.intensity * d2 * 1.1 * fMult;

      const orbA = (((cfgObj.orbit_deg ?? preset.rimA.orbitDeg) * (u - 0.5)) * Math.PI) / 180;
      const orbB = (((cfgObj.orbit_deg !== undefined ? -cfgObj.orbit_deg : preset.rimB.orbitDeg) * (u - 0.5)) * Math.PI) / 180;
      rimA.position.copy(placeRel(t, preset.rimA.pos, dist * 0.95, orbA));
      rimA.intensity = preset.rimA.intensity * d2 * 0.95 * rMult;

      rimB.position.copy(placeRel(t, preset.rimB.pos, dist * 0.98, orbB));
      rimB.intensity = preset.rimB.intensity * d2 * 0.95 * rMult;

      if (volCone && volCone.g) {
        const vp = placeRel(t, [0.15, -0.55, -1.15], dist * 0.72, orbA * 0.5);
        volCone.g.position.copy(vp);
        volCone.g.scale.setScalar(Math.max(0.35, dist * 0.65));
      }
    }

    if (sweepLight && sw) {
      const [u0, u1] = sw.u || [0.22, 0.58];
      const span = Math.max(1e-4, u1 - u0);
      if (u >= u0 && u <= u1) {
        const p = clamp((u - u0) / span, 0, 1); // tuyến tính theo luật spotlight-sweep
        const envFade = Math.min(clamp(p / 0.12), clamp((1 - p) / 0.12));
        const sweepX = (p - 0.5) * 2.4;
        sweepLight.position.copy(placeRel(t, [sweepX, 0.55, 0.85], dist * 1.1, 0));
        sweepLight.target.position.set(
          t[0] + rgt.x * (p - 0.5) * radius * 2.2,
          t[1] + up.y * 0.05 * radius,
          t[2] + rgt.z * (p - 0.5) * radius * 2.2,
        );
        sweepLight.intensity = (sw.intensity ?? 4.2) * d2 * envFade;
      } else {
        sweepLight.intensity = 0;
      }
    }

    if (!preset) return null;
    return {
      exposure: cfgObj.exposure ?? preset.exposure,
      fogExp: cfgObj.fog_exp ?? preset.fogExp,
      fogColor: cfgObj.fog_color || preset.fogColor,
      hemi: preset.hemi,
      suppressGlobalKey: cfgObj.keep_global_lights !== true,
      envMult: cfgObj.env ?? preset.env,
    };
  };

  return {
    name,
    preset,
    targetId: (cfgObj && cfgObj.target) || (sw && sw.of) || null,
    update,
  };
}
