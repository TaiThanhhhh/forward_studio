// Hero chất: đá, nước, thức ăn — tách từ engines/three/hero.js (PHẦN F2); hero.js vẫn là cửa vào và re-export.
import { getMaterial, hsh, resolveRoleColor } from '../materials.js';
import { clamp, detailTier, lathe, pattern, wear } from './kit.js';

/**
 * 6. `ice_cube` — Khối băng bo góc tan nhẹ (wear + bevel) + bọt khí mắc kẹt bên trong + PBR `ice` (IOR 1.31).
 */
export function ice_cube(ctx, p = {}) {
  const { THREE } = ctx;
  const tier = detailTier(p.detail);
  const s = p.s ?? 0.22;
  const seed = p.seed ?? 61;
  const g = ctx.group(ctx.world);
  const iceMat = getMaterial(ctx, p.material || 'ice', { ...(p.color ? { color: p.color } : {}), seed });

  // Khối lập phương chia lưới mịn → chiếu lên khối bo tròn liên tục (không bị cạnh sắc/vỡ đường nối như ExtrudeGeometry)
  const seg = [10, 16, 24][tier];
  const geo = new THREE.BoxGeometry(s, s, s, seg, seg, seg);
  const pos = geo.attributes.position;
  const half = s * 0.5, rad = s * 0.16, inner = half - rad;
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i), y = pos.getY(i), z = pos.getZ(i);
    const cx = clamp(x, -inner, inner), cy = clamp(y, -inner, inner), cz = clamp(z, -inner, inner);
    const dx = x - cx, dy = y - cy, dz = z - cz;
    const dl = Math.hypot(dx, dy, dz);
    if (dl > 1e-6) {
      const k = rad / dl;
      pos.setXYZ(i, cx + dx * k, cy + dy * k, cz + dz * k);
    }
  }
  pos.needsUpdate = true;
  wear(ctx, geo, { amount: s * 0.014, freq: 14 / s, seed });
  const cube = new THREE.Mesh(geo, iceMat);
  cube.castShadow = true; cube.receiveShadow = true;
  g.add(cube);

  // Bọt khí nhỏ li ti kẹt trong lõi băng
  const bubN = [12, 32, 72][tier];
  const bubMat = new THREE.MeshPhysicalMaterial({ color: '#eef8ff', roughness: 0.1, transmission: 0.5, opacity: 0.55, transparent: true });
  const bubGeo = new THREE.SphereGeometry(s * 0.018, 8, 6);
  const xfs = [];
  for (let i = 0; i < bubN; i++) {
    const px = (hsh(i, seed + 1) - 0.5) * s * 0.64;
    const py = (hsh(i, seed + 2) - 0.5) * s * 0.64;
    const pz = (hsh(i, seed + 3) - 0.5) * s * 0.64;
    const sc = 0.35 + hsh(i, seed + 4) * 1.1;
    xfs.push({ pos: [px, py, pz], scale: [sc, sc * (0.8 + hsh(i, seed + 5) * 0.6), sc] });
  }
  g.add(pattern(ctx, bubGeo, xfs, bubMat, { castShadow: false, receiveShadow: false }));

  return {
    g,
    set: {
      value: (v) => {
        const k = clamp(v, 0, 1);
        cube.scale.set(1 + k * 0.06, 1 - k * 0.22, 1 + k * 0.06);
        if (iceMat.clearcoat !== undefined) iceMat.clearcoat = 0.55 + k * 0.45;
      },
    },
  };
}

/**
 * 7. `water_drop` — Giọt nước tròn xoay mềm mượt (lathe) PBR `water` (IOR 1.333, transmission 0.96).
 */
export function water_drop(ctx, p = {}) {
  const { THREE } = ctx;
  const r = p.r ?? 0.11;
  const g = ctx.group(ctx.world);
  const mat = getMaterial(ctx, p.material || 'water', { ...(p.color ? { color: p.color } : {}), seed: p.seed ?? 71 });
  const prof = [
    [0.001, -r * 0.92],
    [r * 0.62, -r * 0.85],
    [r * 0.98, -r * 0.42],
    [r * 0.96, r * 0.12],
    [r * 0.68, r * 0.68],
    [r * 0.30, r * 1.18],
    [r * 0.08, r * 1.52],
    [0.001, r * 1.66],
  ];
  const mesh = new THREE.Mesh(lathe(ctx, prof, { detail: p.detail }), mat);
  mesh.castShadow = true; mesh.receiveShadow = true;
  g.add(mesh);

  return {
    g,
    set: {
      value: (v) => {
        const k = clamp(v, 0, 1);
        mesh.scale.set(1 + k * 0.28, 1 - k * 0.3, 1 + k * 0.28);
      },
    },
  };
}

/**
 * 12. `food_block` — Khối thức ăn cắt đôi (mặt cắt hướng +z về máy), cỡ mặc định 18 × 12 × 16 cm (khối đồ ăn đông lạnh lớn — đủ dày để còn lõi lạnh).
 *   Mặt cắt tô màu theo độ sâu tính từ bề mặt: lớp vỏ dày `shell_in` inch (mặc định 1.25) nóng cam, lõi xanh lạnh.
 *   Kênh keyable: heat 0..1 — lớp vỏ nóng dần (vi sóng chỉ vào ~1–1,5 inch); conduct 0..1 — nhiệt lan dần vào lõi
 *   (crust_heat 0..1 tuỳ chọn: vỏ ngoài ấm theo heat; mặc định 0)
 *   (dẫn nhiệt), 1 = chín đều. Vỏ ngoài + mặt dưới màu thức ăn (`color`), mặt cắt đọc nhiệt.
 */
export function food_block(ctx, p = {}) {
  const { THREE } = ctx;
  const g = ctx.group(ctx.world);
  const [W, H, D] = p.size || [0.18, 0.12, 0.16];
  const shell = (p.shell_in ?? 1.25) * 0.0254;
  const crust = new THREE.Color(p.color || '#6e4127');
  const cold = new THREE.Color(p.cold || '#5d8fc9'), raw = new THREE.Color(p.raw || '#c9a27c');
  const hot = new THREE.Color(p.hot || '#ff7a1f');
  const bodyMat = new THREE.MeshStandardMaterial({ color: crust.clone(), roughness: 0.78 });
  const crustHeat = clamp(p.crust_heat ?? 0);
  const half = new THREE.Mesh(new THREE.BoxGeometry(W, H, D / 2, 1, 1, 1), bodyMat);
  half.position.z = -D / 4; half.castShadow = true; half.receiveShadow = true; g.add(half);
  // mặt cắt: lưới mịn, màu đỉnh theo khoảng cách tới mép (x, y) — đáy nằm trên đĩa nên mép dưới cũng tính
  const N = 48;
  const faceGeo = new THREE.PlaneGeometry(W * 0.998, H * 0.998, N, Math.round(N * H / W));
  const cols = new Float32Array(faceGeo.attributes.position.count * 3);
  faceGeo.setAttribute('color', new THREE.BufferAttribute(cols, 3));
  const faceMat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.62 });
  const face = new THREE.Mesh(faceGeo, faceMat); face.position.z = 0.0005; g.add(face);
  const S = { heat: 0, conduct: 0 };
  const c = new THREE.Color();
  const apply = () => {
    const pos = faceGeo.attributes.position, Hh = clamp(S.heat), Cc = clamp(S.conduct);
    const maxDepth = Math.min(W, H) / 2;
    const front = shell + (maxDepth - shell + 0.004) * Cc;          // biên nóng lan vào trong theo `conduct`
    for (let i = 0; i < pos.count; i++) {
      const x = pos.getX(i), y = pos.getY(i);
      const depth = Math.min(W / 2 - Math.abs(x), H / 2 - Math.abs(y));
      const t = Hh * (1 - THREE.MathUtils.smoothstep(depth, front - 0.006, front + 0.006));
      c.copy(cold).lerp(raw, Math.min(1, Cc * 0.6)).lerp(hot, t);
      const grain = 0.94 + 0.12 * hsh(i, 41);                       // vân hạt thức ăn, tất định
      cols[i * 3] = c.r * grain; cols[i * 3 + 1] = c.g * grain; cols[i * 3 + 2] = c.b * grain;
    }
    faceGeo.attributes.color.needsUpdate = true;
    // crust_heat (tuỳ chọn, mặc định 0 = vỏ giữ màu cũ): vỏ ngoài ấm dần theo heat để "mép nóng" đọc được từ bên ngoài
    if (crustHeat > 0) bodyMat.color.copy(crust).lerp(hot, Hh * crustHeat);
  };
  if (p.heat !== undefined) S.heat = p.heat;
  if (p.conduct !== undefined) S.conduct = p.conduct;
  apply();
  return {
    g,
    set: {
      heat: (v) => { S.heat = v; apply(); },
      conduct: (v) => { S.conduct = v; apply(); },
    },
  };
}

/**
 * 14. `dish` — Bát sứ thật (tròn xoay, vành dày, đáy kê) đựng món hầm/lasagna: mặt trên gồ ghề có lớp sốt + phô mai.
 *     `cut: true` cắt đôi để thấy mặt cắt: lớp ngoài ~`shell_in` inch nóng trước (`heat`), rồi nóng lan vào trong bằng dẫn
 *     nhiệt (`conduct`) — cùng kênh với food_block. `food`: "stew" | "lasagna" | "soup".
 */
export function dish(ctx, p = {}) {
  const { THREE } = ctx;
  const R = p.r ?? 0.085, Hb = p.h ?? 0.07, wall = R * 0.08;
  const g = ctx.group(ctx.world);
  const ceramic = getMaterial(ctx, 'plastic_matte', { color: p.color || '#efe9df', roughness: 0.32, clearcoat: 0.8, clearcoatRoughness: 0.15, seed: 77 });
  const outer = [[R * 0.52, 0], [R * 0.56, Hb * 0.04], [R * 0.6, Hb * 0.06], [R * 0.82, Hb * 0.3], [R * 0.97, Hb * 0.75], [R, Hb]];
  const inner = [[R - wall, Hb * 0.98], [R * 0.86, Hb * 0.62], [R * 0.66, Hb * 0.25], [R * 0.4, Hb * 0.12], [0.0001, Hb * 0.11]];
  const prof = [...outer, ...inner];
  const cut = Boolean(p.cut);
  // cắt đôi: giữ nửa sau (z ≤ 0) để mặt cắt z = 0 quay về phía máy
  const phiStart = cut ? Math.PI / 2 : 0, phiLength = cut ? Math.PI : Math.PI * 2;
  const bowl = new THREE.Mesh(lathe(ctx, prof, { detail: p.detail ?? 'mid', smooth: false, phiStart, phiLength }), ceramic);
  bowl.material.side = THREE.DoubleSide; bowl.castShadow = true; bowl.receiveShadow = true; g.add(bowl);
  // lòng bát ở độ cao y → bán kính trong
  const innerR = (y) => {
    for (let i = 0; i < inner.length - 1; i++) {
      const [r0, y0] = inner[i + 1], [r1, y1] = inner[i];
      if (y >= y0 && y <= y1) return r0 + (r1 - r0) * (y - y0) / Math.max(1e-6, y1 - y0);
    }
    return y > inner[0][1] ? inner[0][0] : 0;
  };
  const food = String(p.food || 'stew');
  const fill = Hb * (p.fill ?? 0.82), yBot = Hb * 0.11;
  const sauce = new THREE.Color(food === 'lasagna' ? '#b8401f' : food === 'soup' ? '#c9822d' : '#8f3f1d');
  const cheese = new THREE.Color(food === 'lasagna' ? '#f0c75e' : '#d98a3a');
  // mặt trên món ăn: đĩa lưới gồ ghề tô màu theo vệt
  const topR = innerR(fill) * 0.995;
  // lưới vuông dày, đỉnh ngoài vòng tròn kéo về mép (không dùng CircleGeometry: chỉ có tia → vệt "nan quạt")
  const tg = new THREE.PlaneGeometry(2 * topR, cut ? topR : 2 * topR, 80, cut ? 40 : 80);
  tg.rotateX(-Math.PI / 2);
  if (cut) tg.translate(0, 0, -topR / 2);
  { const pos = tg.attributes.position, cols = new Float32Array(pos.count * 3), c = new THREE.Color();
    for (let i = 0; i < pos.count; i++) {
      let x = pos.getX(i), z = pos.getZ(i);
      const L = Math.max(Math.abs(x), Math.abs(z)) / topR, rr0 = Math.hypot(x, z) / topR;
      if (rr0 > 1e-6) { const sc = L / rr0; x *= sc; z *= sc; pos.setX(i, x); pos.setZ(i, z); }   // vuông → tròn
      const rr = Math.hypot(x, z) / topR;
      const bump = (Math.sin(x * 160 + Math.sin(z * 120)) * Math.sin(z * 140 + Math.sin(x * 90)) * 0.5 + 0.5);
      pos.setY(i, fill + bump * Hb * 0.06 * (1 - rr * rr));
      const k = clamp(bump * 1.2 - 0.2);
      c.copy(sauce).lerp(cheese, food === 'soup' ? 0.2 * k : k);
      cols[i * 3] = c.r; cols[i * 3 + 1] = c.g; cols[i * 3 + 2] = c.b;
    }
    tg.setAttribute('color', new THREE.BufferAttribute(cols, 3)); tg.computeVertexNormals(); }
  const topMat = new THREE.MeshPhysicalMaterial({ vertexColors: true, roughness: 0.45, clearcoat: 0.5, clearcoatRoughness: 0.35 });
  const top = new THREE.Mesh(tg, topMat); top.receiveShadow = true; g.add(top);
  const S = { heat: p.heat ?? 0, conduct: p.conduct ?? 0 };
  let apply = () => {};
  if (cut) {
    // mặt cắt (mặt phẳng z = 0, x ∈ [-r(y), r(y)]) — lưới dày, đỉnh ngoài biên kéo về biên bát
    const N = 64, M = 32;
    const fg = new THREE.PlaneGeometry(2, 1, N, M);
    const pos = fg.attributes.position;
    for (let i = 0; i < pos.count; i++) {
      const u = pos.getX(i) / 2 + 0.5, v = pos.getY(i) + 0.5, y = yBot + (fill - yBot) * v;
      pos.setXYZ(i, (u * 2 - 1) * innerR(y) * 0.995, y, 0.0004);
    }
    const cols = new Float32Array(pos.count * 3);
    fg.setAttribute('color', new THREE.BufferAttribute(cols, 3));
    const face = new THREE.Mesh(fg, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.6, side: THREE.DoubleSide }));
    face.rotation.y = 0; g.add(face);
    const cold = new THREE.Color(p.cold || '#5d8fc9'), raw = new THREE.Color(food === 'lasagna' ? '#d9a066' : '#a9603a');
    const hot = new THREE.Color(p.hot || '#ff7a1f'), c = new THREE.Color();
    const shell = (p.shell_in ?? 0.8) * 0.0254;
    apply = () => {
      const Hh = clamp(S.heat), Cc = clamp(S.conduct), maxD = Math.max(R * 0.5, fill - yBot);
      const front = shell + (maxD - shell + 0.004) * Cc;
      for (let i = 0; i < pos.count; i++) {
        const x = pos.getX(i), y = pos.getY(i);
        const depth = Math.min(innerR(y) - Math.abs(x), fill - y, y - yBot + 0.004);
        const t = Hh * (1 - THREE.MathUtils.smoothstep(depth, front - 0.005, front + 0.005));
        const layer = food === 'lasagna' ? (Math.sin(y / (Hb * 0.11) * Math.PI) > 0.6 ? 0.88 : 1.04) : (0.94 + 0.12 * hsh(i, 41));
        c.copy(cold).lerp(raw, Math.min(1, Cc * 0.6 + 0.25)).lerp(hot, t);
        cols[i * 3] = c.r * layer; cols[i * 3 + 1] = c.g * layer; cols[i * 3 + 2] = c.b * layer;
      }
      fg.attributes.color.needsUpdate = true;
    };
    apply();
  }
  if (p.steam !== false && !cut) {
    // hơi nóng: vài dải mờ trong suốt (tĩnh theo hình, động theo `heat` qua độ mờ — không nhấp nháy)
    const sm = new THREE.MeshBasicMaterial({ color: '#ffffff', transparent: true, opacity: 0, depthWrite: false });
    for (let k = 0; k < 3; k++) {
      const c3 = new THREE.CatmullRomCurve3([0, 1, 2, 3].map((j) => new THREE.Vector3((k - 1) * R * 0.35 + Math.sin(j * 1.7 + k) * R * 0.12, fill + Hb * 0.1 + j * Hb * 0.55, Math.cos(j + k) * R * 0.08)));
      const st = new THREE.Mesh(new THREE.TubeGeometry(c3, 24, R * 0.05, 8, false), sm); g.add(st);
    }
    const prev = apply;
    apply = () => { prev(); sm.opacity = 0.22 * clamp(S.heat); };
    apply();
  }
  return { g, set: { heat: (v) => { S.heat = Number(v) || 0; apply(); }, conduct: (v) => { S.conduct = Number(v) || 0; apply(); } } };
}

/**
 * 15. `water_molecules` — lưới phân tử H₂O (O đỏ r 0.152 Å : H trắng r 0.12 Å, góc 104.5°) trong món ăn; `field` (-1..1)
 *     = hướng điện trường vi ba: mỗi phân tử (lưỡng cực) xoay theo trường với trễ ngẫu nhiên nhỏ; `heat` (0..1) = dao động
 *     nhiệt hỗn loạn tăng dần. Instanced (≤ 400 phân tử). Kích thước toàn khối `size` (m, cảnh cận vi mô).
 */
export function water_molecules(ctx, p = {}) {
  const { THREE } = ctx;
  const n = Math.max(8, Math.min(400, Math.round(p.count ?? 90)));
  const size = p.size ?? 0.5, rO = size * 0.045, rH = rO * 0.62, bond = rO * 1.55, ang = 104.5 * Math.PI / 180;
  const g = ctx.group(ctx.world);
  const mO = new THREE.InstancedMesh(new THREE.SphereGeometry(rO, 24, 16), new THREE.MeshPhysicalMaterial({ color: resolveRoleColor(ctx, p.o_color || 'danger', '#e0473a'), roughness: 0.35, clearcoat: 0.6 }), n);
  const mH = new THREE.InstancedMesh(new THREE.SphereGeometry(rH, 20, 14), new THREE.MeshPhysicalMaterial({ color: '#f4f6fa', roughness: 0.35, clearcoat: 0.6 }), n * 2);
  mO.castShadow = mH.castShadow = true;
  g.add(mO, mH);
  const base = [];
  const cols = Math.ceil(Math.cbrt(n * 2)), rowsY = Math.ceil(n / (cols * Math.ceil(cols / 2)));
  for (let i = 0; i < n; i++) {
    const ix = i % cols, iz = Math.floor(i / cols) % Math.ceil(cols / 2), iy = Math.floor(i / (cols * Math.ceil(cols / 2)));
    base.push({
      x: (ix / Math.max(1, cols - 1) - 0.5) * size + (hsh(i, 3) - 0.5) * size * 0.08,
      y: (iy / Math.max(1, rowsY)) * size * 0.6 + size * 0.06 + (hsh(i, 5) - 0.5) * size * 0.05,
      z: (iz / Math.max(1, Math.ceil(cols / 2) - 1) - 0.5) * size * 0.5 + (hsh(i, 7) - 0.5) * size * 0.08,
      a0: hsh(i, 11) * Math.PI * 2, lag: hsh(i, 13) * 0.6, ph: hsh(i, 17) * Math.PI * 2,
    });
  }
  const S = { field: p.field ?? 0, heat: p.heat ?? 0, f: 0 };
  const M4 = new THREE.Matrix4(), Q = new THREE.Quaternion(), E = new THREE.Euler(), V = new THREE.Vector3(), one = new THREE.Vector3(1, 1, 1);
  const hOff = [new THREE.Vector3(Math.sin(ang / 2) * bond, -Math.cos(ang / 2) * bond, 0), new THREE.Vector3(-Math.sin(ang / 2) * bond, -Math.cos(ang / 2) * bond, 0)];
  const apply = () => {
    const fps = ctx.fps || 30, t = S.f / fps, F = clamp(S.field, -1, 1), Hh = clamp(S.heat);
    base.forEach((b, i) => {
      // góc lưỡng cực: nghiêng về hướng trường (F>0: O lên trên; F<0: O xuống) — trễ theo lag; nhiệt thêm rung chậm 0.7 Hz
      const align = F * (1 - b.lag * 0.5);
      const rz = (1 - Math.abs(align)) * b.a0 + (align >= 0 ? 0 : Math.PI) * Math.abs(align) + Hh * 0.5 * Math.sin(t * 0.7 * Math.PI * 2 + b.ph);
      const ry = b.a0 * 0.7 + Hh * 0.4 * Math.sin(t * 0.55 * Math.PI * 2 + b.ph * 1.3);
      E.set(0, ry, rz); Q.setFromEuler(E);
      const jx = Hh * size * 0.012 * Math.sin(t * 0.9 * Math.PI * 2 + b.ph), jy = Hh * size * 0.012 * Math.cos(t * 0.8 * Math.PI * 2 + b.ph * 0.7);
      V.set(b.x + jx, b.y + jy, b.z); M4.compose(V, Q, one); mO.setMatrixAt(i, M4);
      hOff.forEach((h, k) => { const hp = h.clone().applyQuaternion(Q).add(V); M4.compose(hp, Q, one); mH.setMatrixAt(i * 2 + k, M4); });
    });
    mO.instanceMatrix.needsUpdate = true; mH.instanceMatrix.needsUpdate = true;
  };
  apply();
  return { g, tick: (f) => { S.f = f; apply(); }, set: { field: (v) => { S.field = Number(v) || 0; apply(); }, heat: (v) => { S.heat = Number(v) || 0; apply(); } } };
}
