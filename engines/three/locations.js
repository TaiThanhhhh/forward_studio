// PHẦN B8 — Bộ dựng nơi chốn thống nhất theo thuộc tính (dữ liệu từ config/locations/presets.json hoặc manifest).
// Nơi chốn mới (park_track, beehive, submarine, roman_arena, v.v.) chỉ cần dữ liệu, không thêm if/else tên preset.
// Preset lạ không rơi về workshop: đánh dấu `location_approx: true` và dựng shell trung tính phù hợp.

export const SUPPORTED_SHELLS = [
  'interior', 'street', 'outdoor', 'space', 'macro', 'inside_object', 'inside_body',
];

export function resolveLocationSpec(ctx, nameOrSpec, opts = {}) {
  const presets = (ctx.job && ctx.job.location_presets && ctx.job.location_presets.presets)
    || (ctx.job && ctx.job.location_presets) || {};
  if (nameOrSpec && typeof nameOrSpec === 'object') {
    const baseName = nameOrSpec.preset || nameOrSpec.id;
    const base = (baseName && presets[baseName]) ? presets[baseName] : {};
    return {
      spec: {
        ...base,
        ...nameOrSpec,
        dimensions: { ...(base.dimensions || {}), ...(nameOrSpec.dimensions || {}) },
        palette: { ...(base.palette || {}), ...(nameOrSpec.palette || {}) },
        features: { ...(base.features || {}), ...(nameOrSpec.features || {}) },
      },
      presetName: baseName || nameOrSpec.shell || 'custom',
      approx: false,
    };
  }
  const key = String(nameOrSpec || '').trim().toLowerCase();
  if (key && presets[key]) {
    const base = presets[key];
    return {
      spec: {
        ...base,
        dimensions: { ...(base.dimensions || {}), ...(opts.dimensions || {}) },
        palette: { ...(base.palette || {}), ...(opts.palette || {}) },
        features: { ...(base.features || {}), ...(opts.features || {}) },
        ...opts,
      },
      presetName: key,
      approx: false,
    };
  }
  // Preset lạ: KHÔNG rơi về workshop; tạo shell trung tính theo opts.shell và báo location_approx
  return {
    spec: {
      shell: opts.shell || 'interior',
      time_of_day: opts.time_of_day || 'night',
      dimensions: { w: 8.0, h: 3.8, d: 7.0, ...(opts.dimensions || {}) },
      palette: { wall: '#20242c', floor: '#181b21', door: '#2f3540', accent: '#f2a33a', lamp: '#ffd699', ...(opts.palette || {}) },
      features: { ...(opts.features || {}) },
      signs: opts.signs || [],
    },
    presetName: key || 'unknown',
    approx: true,
  };
}

function buildInteriorShell(ctx, spec) {
  const { THREE } = ctx;
  const dim = spec.dimensions || {};
  const pal = spec.palette || {};
  const feat = spec.features || {};
  const W = Number(spec.w ?? dim.w ?? 8.5);
  const H = Number(spec.h ?? dim.h ?? 4.0);
  const D = Number(spec.d ?? dim.d ?? 7.5);
  const wallCol = spec.wall || pal.wall || '#252930';
  const floorCol = spec.floor || pal.floor || '#1d1f23';
  const doorCol = spec.door || pal.door || '#363b42';
  const lampCol = spec.lamp || pal.lamp || '#ffbe6e';
  const isDay = spec.time_of_day === 'day';

  const root = new THREE.Group();
  root.name = `loc_interior_${spec.id || ''}`;
  ctx.world.add(root);

  const wallM = new THREE.MeshStandardMaterial({ color: wallCol, roughness: 0.88, metalness: 0.08 });
  const floorM = new THREE.MeshStandardMaterial({ color: floorCol, roughness: 0.62, metalness: 0.12 });
  const trimM = new THREE.MeshStandardMaterial({ color: '#14171d', roughness: 0.78, metalness: 0.25 });
  const doorM = new THREE.MeshStandardMaterial({ color: doorCol, roughness: 0.72, metalness: 0.18 });

  const floor = new THREE.Mesh(new THREE.PlaneGeometry(W, D), floorM);
  floor.rotation.x = -Math.PI / 2;
  floor.receiveShadow = true;
  root.add(floor);
  const backW = new THREE.Mesh(new THREE.BoxGeometry(W, H, 0.2), wallM);
  backW.position.set(0, H / 2, -D / 2);
  backW.receiveShadow = true;
  root.add(backW);
  for (const s of [-1, 1]) {
    const sw = new THREE.Mesh(new THREE.BoxGeometry(0.2, H, D), wallM);
    sw.position.set(s * W / 2, H / 2, 0);
    sw.receiveShadow = true;
    root.add(sw);
  }
  const ceil = new THREE.Mesh(new THREE.PlaneGeometry(W, D), trimM);
  ceil.rotation.x = Math.PI / 2;
  ceil.position.y = H;
  root.add(ceil);

  if (feat.bayDoor || spec.bayDoor) {
    const dw = W * 0.44, dh = H * 0.72;
    const frame = new THREE.Mesh(new THREE.BoxGeometry(dw + 0.24, dh + 0.16, 0.16), trimM);
    frame.position.set(-W * 0.14, dh / 2, -D / 2 + 0.12);
    root.add(frame);
    const door = new THREE.Mesh(new THREE.BoxGeometry(dw, dh, 0.12), doorM);
    door.position.set(-W * 0.14, dh / 2, -D / 2 + 0.14);
    root.add(door);
    for (let i = -1; i <= 1; i++) {
      const pane = new THREE.Mesh(new THREE.PlaneGeometry(dw * 0.24, dh * 0.18), new THREE.MeshBasicMaterial({ color: '#394b6e' }));
      pane.position.set(-W * 0.14 + i * dw * 0.29, dh * 0.76, -D / 2 + 0.21);
      root.add(pane);
    }
  }
  if (feat.window || spec.window) {
    const wf = new THREE.Mesh(new THREE.BoxGeometry(3.4, 1.8, 0.12), trimM);
    wf.position.set(0, H * 0.58, -D / 2 + 0.12);
    root.add(wf);
    const wg = new THREE.Mesh(new THREE.PlaneGeometry(3.15, 1.56), new THREE.MeshBasicMaterial({ color: isDay ? '#b8d8f0' : '#263859' }));
    wg.position.set(0, H * 0.58, -D / 2 + 0.19);
    root.add(wg);
  }
  if (feat.pole || spec.pole) {
    const poleM = new THREE.MeshStandardMaterial({ color: '#d8b468', roughness: 0.25, metalness: 0.85 });
    const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.055, 0.055, H, 16), poleM);
    pole.position.set(W * 0.26, H / 2, -D * 0.18);
    pole.castShadow = true;
    root.add(pole);
  }
  if (feat.rack || spec.rack) {
    const cabM = new THREE.MeshStandardMaterial({ color: '#8f241d', roughness: 0.5, metalness: 0.25 });
    const cab = new THREE.Mesh(new THREE.BoxGeometry(1.1, 1.7, 0.45), cabM);
    cab.position.set(W * 0.34, 0.85, -D / 2 + 0.35);
    cab.castShadow = true;
    root.add(cab);
    const hose = new THREE.Mesh(new THREE.TorusGeometry(0.28, 0.055, 10, 24), new THREE.MeshStandardMaterial({ color: '#c9a675', roughness: 0.8 }));
    hose.position.set(W * 0.34, 1.18, -D / 2 + 0.62);
    root.add(hose);
  }
  if (feat.bench || spec.bench) {
    const top = new THREE.Mesh(new THREE.BoxGeometry(2.6, 0.08, 0.85), new THREE.MeshStandardMaterial({ color: '#4a3525', roughness: 0.78 }));
    top.position.set(W * 0.22, 0.84, -D / 2 + 0.6);
    top.receiveShadow = true;
    root.add(top);
  }
  if (feat.table || spec.table) {
    const tb = new THREE.Mesh(new THREE.BoxGeometry(2.8, 0.08, 1.2), new THREE.MeshStandardMaterial({ color: '#3b2b1e', roughness: 0.65 }));
    tb.position.set(0, 0.76, -0.4);
    tb.receiveShadow = true;
    root.add(tb);
  }
  if (feat.monitors || spec.monitors) {
    for (let i = -1; i <= 1; i++) {
      const scr = new THREE.Mesh(new THREE.BoxGeometry(0.9, 0.52, 0.05), new THREE.MeshBasicMaterial({ color: '#2b557a' }));
      scr.position.set(i * 1.15, 1.35, -D / 2 + 0.45);
      root.add(scr);
    }
  }
  if (feat.portholes) {
    const n = Math.max(1, Math.min(5, Number(feat.portholes) || 3));
    const brass = new THREE.MeshStandardMaterial({ color: '#a88a4c', roughness: 0.35, metalness: 0.75 });
    const glass = new THREE.MeshBasicMaterial({ color: '#144c68' });
    for (let i = 0; i < n; i++) {
      const x = ((i + 0.5) / n - 0.5) * (W * 0.72);
      const ring = new THREE.Mesh(new THREE.TorusGeometry(0.32, 0.045, 10, 24), brass);
      ring.position.set(x, H * 0.56, -D / 2 + 0.14);
      const pane = new THREE.Mesh(new THREE.CircleGeometry(0.29, 20), glass);
      pane.position.set(x, H * 0.56, -D / 2 + 0.13);
      root.add(ring, pane);
    }
  }
  if (feat.hull_ribs) {
    const ribM = new THREE.MeshStandardMaterial({ color: '#19232b', roughness: 0.5, metalness: 0.5 });
    for (let z = -D * 0.36; z <= D * 0.36; z += D * 0.24) {
      const rib = new THREE.Mesh(new THREE.TorusGeometry(Math.min(W, H) * 0.56, 0.07, 8, 28, Math.PI), ribM);
      rib.position.set(0, H * 0.38, z);
      root.add(rib);
    }
  }
  if (feat.pipes) {
    const pipeM = new THREE.MeshStandardMaterial({ color: '#6b7b85', roughness: 0.35, metalness: 0.65 });
    const p1 = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.06, W * 0.9, 12), pipeM);
    p1.rotation.z = Math.PI / 2;
    p1.position.set(0, H * 0.86, -D / 2 + 0.22);
    root.add(p1);
  }

  // Đèn trần có lý do
  const cord = new THREE.Mesh(new THREE.CylinderGeometry(0.015, 0.015, 0.9, 8), trimM);
  cord.position.set(0, H - 0.45, -0.4);
  root.add(cord);
  const shade = new THREE.Mesh(new THREE.ConeGeometry(0.28, 0.18, 18, 1, true), trimM);
  shade.position.set(0, H - 0.92, -0.4);
  root.add(shade);
  const bulbMesh = new THREE.Mesh(new THREE.SphereGeometry(0.08, 16, 12), new THREE.MeshBasicMaterial({ color: lampCol }));
  bulbMesh.position.set(0, H - 1.0, -0.4);
  root.add(bulbMesh);

  const mainLight = new THREE.PointLight(lampCol, isDay ? 14.0 : 11.5, 22, 1.15);
  mainLight.position.set(0, H - 1.05, 0.4);
  mainLight.castShadow = true;
  mainLight.shadow.mapSize.set(1024, 1024);
  mainLight.shadow.bias = -0.0005;
  root.add(mainLight);
  const fillLight = new THREE.PointLight('#8ab0eb', isDay ? 5.0 : 3.8, 20, 1.3);
  fillLight.position.set(-W * 0.32, H * 0.68, D * 0.32);
  root.add(fillLight);
  root.add(new THREE.HemisphereLight('#94aee0', '#4f3322', isDay ? 1.7 : 1.35));

  return { root, base: 0, info: { shell: 'interior', W, H, D }, frame: { elev: 8, margin: 1.1 } };
}

function buildOutdoorShell(ctx, spec) {
  const { THREE } = ctx;
  const dim = spec.dimensions || {};
  const pal = spec.palette || {};
  const feat = spec.features || {};
  const W = Number(dim.w ?? 18.0);
  const D = Number(dim.d ?? 14.0);
  const isDay = spec.time_of_day !== 'night';
  const root = new THREE.Group();
  root.name = `loc_outdoor_${spec.id || ''}`;
  ctx.world.add(root);

  // Vòm trời ban ngày / ban đêm
  const skyTop = new THREE.Color(pal.sky_top || (isDay ? '#88bce8' : '#0b1020'));
  const skyBot = new THREE.Color(pal.sky_bot || (isDay ? '#e4f1fb' : '#1b2235'));
  const skyGeo = new THREE.SphereGeometry(32, 24, 16);
  const skyMat = new THREE.ShaderMaterial({
    uniforms: { uTop: { value: skyTop }, uBot: { value: skyBot } },
    vertexShader: 'varying vec3 vP; void main(){ vP = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }',
    fragmentShader: 'uniform vec3 uTop, uBot; varying vec3 vP; void main(){ float h = clamp(vP.y * 0.8 + 0.35, 0.0, 1.0); gl_FragColor = vec4(mix(uBot, uTop, smoothstep(0.0, 1.0, h)), 1.0); }',
    side: THREE.BackSide,
    depthWrite: false,
  });
  const sky = new THREE.Mesh(skyGeo, skyMat);
  sky.userData.noFrame = true;
  root.add(sky);

  // Mặt đất
  const floor = new THREE.Mesh(
    new THREE.PlaneGeometry(W, D),
    new THREE.MeshStandardMaterial({ color: pal.floor || '#4a7a42', roughness: 0.92 }),
  );
  floor.rotation.x = -Math.PI / 2;
  floor.receiveShadow = true;
  floor.userData.noFrame = true;
  root.add(floor);

  // Đường chạy công viên hoặc đường mòn đất
  if (feat.running_lanes) {
    const lanes = Math.max(2, Number(feat.running_lanes) || 4);
    const trackD = lanes * 0.72;
    const track = new THREE.Mesh(
      new THREE.PlaneGeometry(W * 0.95, trackD),
      new THREE.MeshStandardMaterial({ color: pal.track || '#a84432', roughness: 0.84 }),
    );
    track.rotation.x = -Math.PI / 2;
    track.position.y = 0.005;
    track.receiveShadow = true;
    track.userData.noFrame = true;
    root.add(track);
    const lineM = new THREE.MeshBasicMaterial({ color: '#f4f0e8' });
    for (let i = 0; i <= lanes; i++) {
      const z = (i - lanes / 2) * 0.72;
      const ln = new THREE.Mesh(new THREE.PlaneGeometry(W * 0.95, 0.045), lineM);
      ln.rotation.x = -Math.PI / 2;
      ln.position.set(0, 0.009, z);
      ln.userData.noFrame = true;
      root.add(ln);
    }
  } else if (feat.dirt_path) {
    const path = new THREE.Mesh(
      new THREE.PlaneGeometry(W * 0.92, 2.4),
      new THREE.MeshStandardMaterial({ color: pal.track || '#9c7c54', roughness: 0.95 }),
    );
    path.rotation.x = -Math.PI / 2;
    path.position.y = 0.005;
    path.userData.noFrame = true;
    root.add(path);
  }

  // Cây nền đơn giản (bị loại khỏi bounding box canh khung)
  if (feat.trees) {
    const nTrees = Math.min(10, Number(feat.trees) || 4);
    const trunkM = new THREE.MeshStandardMaterial({ color: '#5c4028', roughness: 0.9 });
    const leafM = new THREE.MeshStandardMaterial({ color: '#2f5f32', roughness: 0.85 });
    for (let i = 0; i < nTrees; i++) {
      const x = ((i + 0.5) / nTrees - 0.5) * (W * 0.82);
      const z = -D * 0.32 - (i % 2) * 1.1;
      const tr = new THREE.Mesh(new THREE.CylinderGeometry(0.14, 0.2, 1.6, 8), trunkM);
      tr.position.set(x, 0.8, z);
      tr.userData.noFrame = true;
      const cr = new THREE.Mesh(new THREE.SphereGeometry(0.95, 12, 10), leafM);
      cr.position.set(x, 2.1, z);
      cr.userData.noFrame = true;
      root.add(tr, cr);
    }
  }

  // Đấu trường (tường đá cong + vòm)
  if (feat.arena_wall) {
    const stoneM = new THREE.MeshStandardMaterial({ color: pal.wall || '#a88f68', roughness: 0.88 });
    const wall = new THREE.Mesh(new THREE.CylinderGeometry(W * 0.46, W * 0.46, 4.6, 32, 1, true, Math.PI * 0.55, Math.PI * 0.9), stoneM);
    wall.material.side = THREE.DoubleSide;
    wall.position.y = 2.3;
    wall.userData.noFrame = true;
    root.add(wall);
  }

  const sun = new THREE.DirectionalLight(pal.lamp || (isDay ? '#fff6e5' : '#9fb4ff'), isDay ? 2.4 : 0.9);
  sun.position.set(6, 11, 7);
  sun.castShadow = true;
  root.add(sun);
  root.add(new THREE.HemisphereLight(isDay ? '#d4e8ff' : '#425578', pal.floor || '#3a4a35', isDay ? 1.45 : 0.75));
  if (ctx.scene) ctx.scene.background = skyBot;

  return { root, base: 0, info: { shell: 'outdoor', W, D }, frame: { elev: 10, margin: 1.12 } };
}

function buildInsideObjectShell(ctx, spec) {
  const { THREE } = ctx;
  const dim = spec.dimensions || {};
  const pal = spec.palette || {};
  const feat = spec.features || {};
  const W = Number(dim.w ?? 4.2);
  const H = Number(dim.h ?? 3.4);
  const D = Number(dim.d ?? 4.0);
  const root = new THREE.Group();
  root.name = `loc_inside_obj_${spec.id || ''}`;
  ctx.world.add(root);

  const wallM = new THREE.MeshStandardMaterial({ color: pal.wall || '#7a521a', roughness: 0.72, metalness: 0.05 });
  const back = new THREE.Mesh(new THREE.PlaneGeometry(W * 1.4, H * 1.4), wallM);
  back.position.set(0, H * 0.45, -D * 0.45);
  back.userData.noFrame = true;
  root.add(back);

  if (feat.hex_wall) {
    const waxM = new THREE.MeshStandardMaterial({
      color: pal.wax || '#e0a526',
      roughness: 0.45,
      emissive: new THREE.Color(pal.honey || '#b35c0a'),
      emissiveIntensity: 0.16,
    });
    const cellGeo = new THREE.CylinderGeometry(0.18, 0.18, 0.18, 6, 1, true);
    cellGeo.rotateX(Math.PI / 2);
    const cols = 9, rows = 7;
    for (let r = 0; r < rows; r++) {
      for (let c = 0; c < cols; c++) {
        const x = (c - (cols - 1) / 2) * 0.34 + (r % 2) * 0.17;
        const y = 0.25 + r * 0.30;
        const m = new THREE.Mesh(cellGeo, waxM);
        m.position.set(x, y, -D * 0.36);
        m.userData.noFrame = true;
        root.add(m);
      }
    }
  }

  const key = new THREE.PointLight(pal.lamp || '#ffd77a', 9.0, 14, 1.1);
  key.position.set(0.6, H * 0.75, 1.5);
  root.add(key);
  root.add(new THREE.HemisphereLight(pal.lamp || '#ffe4a8', pal.floor || '#52300b', 1.35));
  if (ctx.scene) ctx.scene.background = new THREE.Color(pal.floor || '#3d2408');

  return { root, base: 0, info: { shell: 'inside_object', W, H, D }, frame: { elev: 8, margin: 1.1 } };
}

function buildSpaceShell(ctx, spec) {
  const { THREE } = ctx;
  const root = new THREE.Group();
  root.name = 'loc_space';
  ctx.world.add(root);
  const starPos = [];
  for (let i = 0; i < 180; i++) {
    const a = (i * 2.39996) % (Math.PI * 2);
    const el = ((i * 73) % 100) / 100 * Math.PI - Math.PI / 2;
    const r = 18 + (i % 7);
    starPos.push(Math.cos(a) * Math.cos(el) * r, Math.sin(el) * r, -Math.abs(Math.sin(a) * Math.cos(el) * r) - 4);
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(starPos, 3));
  const pts = new THREE.Points(geo, new THREE.PointsMaterial({ color: '#e6eeff', size: 0.08 }));
  pts.userData.noFrame = true;
  root.add(pts);
  if (ctx.scene) ctx.scene.background = new THREE.Color('#04060d');
  return { root, base: 0, info: { shell: 'space' }, frame: { elev: 8, margin: 1.15 } };
}

function buildMacroShell(ctx, spec) {
  const { THREE } = ctx;
  const pal = spec.palette || {};
  const dim = spec.dimensions || {};
  const W = Number(dim.w ?? 3.4);
  const D = Number(dim.d ?? 2.0);
  const root = new THREE.Group();
  root.name = `loc_macro_${spec.id || ''}`;
  ctx.world.add(root);
  const top = new THREE.Mesh(
    new THREE.BoxGeometry(W, 0.12, D),
    new THREE.MeshStandardMaterial({ color: pal.floor || '#a69c8e', roughness: 0.55 }),
  );
  top.position.set(0, -0.06, 0);
  top.receiveShadow = true;
  top.userData.noFrame = true;
  root.add(top);
  const back = new THREE.Mesh(
    new THREE.PlaneGeometry(W * 1.6, 2.8),
    new THREE.MeshStandardMaterial({ color: pal.wall || '#d8d4cc', roughness: 0.85 }),
  );
  back.position.set(0, 1.3, -D * 0.5);
  back.userData.noFrame = true;
  root.add(back);
  root.add(new THREE.HemisphereLight('#ffffff', '#776d60', 1.5));
  return { root, base: 0, info: { shell: 'macro', W, D }, frame: { elev: 12, margin: 1.08 } };
}

export function buildLocation(ctx, nameOrSpec, opts = {}, delegates = {}) {
  const { spec, presetName, approx } = resolveLocationSpec(ctx, nameOrSpec, opts);
  const shell = String(spec.shell || 'interior').toLowerCase();

  if (shell === 'inside_body' && delegates.buildInsideBackdrop) {
    const res = delegates.buildInsideBackdrop(ctx, spec);
    return { ...res, info: { ...(res.info || {}), preset: presetName, shell, location_approx: approx } };
  }
  if (spec.cinema_builder && delegates.cinemaBuilders && delegates.cinemaBuilders[spec.cinema_builder]) {
    const res = delegates.cinemaBuilders[spec.cinema_builder](ctx, opts);
    return { ...res, info: { ...(res.info || {}), preset: presetName, shell, location_approx: approx } };
  }
  let res;
  if (shell === 'outdoor') res = buildOutdoorShell(ctx, spec);
  else if (shell === 'inside_object') res = buildInsideObjectShell(ctx, spec);
  else if (shell === 'space') res = buildSpaceShell(ctx, spec);
  else if (shell === 'macro') res = buildMacroShell(ctx, spec);
  else res = buildInteriorShell(ctx, spec);

  res.info = { ...(res.info || {}), preset: presetName, shell, location_approx: approx };
  return res;
}
