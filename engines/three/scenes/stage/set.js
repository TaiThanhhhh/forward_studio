// Bối cảnh, ánh sáng nơi chốn, nền sáng ban ngày — tách từ stage.js (PHẦN F2), chạy đúng một lần lúc dựng cảnh.
import * as CIN from '../../cinema.js';
import { buildLocation } from '../../locations.js';
import { buildInsideBackdrop } from './inside.js';

// Dựng bối cảnh, nền trong cơ thể, tiền cảnh và ánh sáng ban ngày
export function buildSet({ isLocSpec, ctx, P, SO, isDataPreset, isUnknownManifestSet, isCinSet, PROPS, THREE, N, items, pose, boxNoFx,
  useInsideBackdrop, PLACE_LAYERS, IS_INSIDE_SHOT, BASE, BODY_BRIGHT, OUTDOOR_DAY_SETS }) {
  // ---- bối cảnh black/track/stadium/diorama/meadow/tabletop/street: tự vừa vùng đặt prop (đo theo keyframe, chưa tính vật lý)
  let SET = null;
  if (ctx.look3d && ctx.look3d.studio) SET = null;                   // PHẦN M1: sân khấu tối giản tự dựng sàn, không bối cảnh
  else if (isLocSpec) SET = buildLocation(ctx, P.location_spec, SO, { buildInsideBackdrop, cinemaBuilders: CIN.SET_BUILDERS });
  else if (isDataPreset || isUnknownManifestSet) SET = buildLocation(ctx, P.set, SO, { buildInsideBackdrop, cinemaBuilders: CIN.SET_BUILDERS });
  else if (isCinSet) SET = CIN.SET_BUILDERS[P.set](ctx, SO);
  else if (PROPS.setScene && ['black', 'track', 'stadium', 'diorama', 'meadow', 'tabletop', 'street', 'gym', 'bedroom'].includes(P.set)) {
    const eb = new THREE.Box3(), tb = new THREE.Box3();
    for (const u of [0, 0.5, 1]) {
      const f = Math.round(u * (N - 1));
      items.forEach((it) => {
        // vòng 29: bỏ vật toạ-độ-thế-giới (lightlabel/vector: gốc nhóm phải ở 0) — trước đây vòng đo này dời gốc nhóm nhãn
        // lên BASE (0.76 m với tabletop) và không ai đặt lại → nhãn bay khỏi khung (C06 BRIGHTNESS/LIFESPAN biến mất)
        if (it.p.frame === false || it.o.worldSpace) return;
        const ps = pose(it, f);
        if (!it.o.g) { eb.expandByPoint(new THREE.Vector3(ps.at[0], ps.at[1], ps.at[2])); return; }
        it.o.g.position.set(...ps.at); it.o.g.scale.set(...ps.sc); it.o.g.updateMatrixWorld(true);
        boxNoFx(it.o.g, tb); if (!tb.isEmpty()) eb.union(tb);
      });
    }
    const ext = eb.isEmpty() ? { cx: 0, cz: 0, sx: 1, sz: 1 }
      : { cx: (eb.min.x + eb.max.x) / 2, cz: (eb.min.z + eb.max.z) / 2, sx: eb.max.x - eb.min.x, sz: eb.max.z - eb.min.z };
    SET = PROPS.setScene(ctx, P.set, SO, ext);
  }
  // VIỆC 3 (place_layers): bổ sung ánh sáng có lý do (cửa sổ đèn vàng/trăng) + tiền cảnh mờ ở 1 mép khung
  // PHẦN A1 (visual_fix_a): cảnh bên trong dùng nền gradient mô + bụi + vệt sáng nhẹ, không cửa sổ, không phố
  let placeFg = null;
  if (useInsideBackdrop) {
    SET = buildInsideBackdrop(ctx, P);
  } else if (PLACE_LAYERS && !IS_INSIDE_SHOT) {
    const bgGrp = ctx.group(ctx.world);
    bgGrp.userData.noFrame = true;
    if (P.set === 'tabletop' || P.set === 'lab') {
      // Cửa sổ đêm đèn vàng mờ phía sau mặt bàn gỗ cho cảnh vật nhỏ/macro
      const winFrame = new THREE.Mesh(
        new THREE.BoxGeometry(1.75, 1.35, 0.06),
        new THREE.MeshStandardMaterial({ color: 0x10141d, roughness: 0.85, metalness: 0.1 }),
      );
      winFrame.position.set(0.35, BASE + 0.72, -1.65);
      winFrame.userData.noFrame = true;
      bgGrp.add(winFrame);
      const winGlow = new THREE.Mesh(
        new THREE.PlaneGeometry(1.52, 1.12),
        new THREE.MeshBasicMaterial({ color: 0x8c6234, transparent: true, opacity: 0.92 }),
      );
      winGlow.position.set(0.35, BASE + 0.72, -1.61);
      winGlow.userData.noFrame = true;
      bgGrp.add(winGlow);
      // 2 bokeh đèn phố ấm ngoài cửa sổ
      for (const [bx, by, br, col] of [[-0.08, BASE + 0.88, 0.16, 0xffb866], [0.68, BASE + 0.56, 0.13, 0x9fb4ff]]) {
        const bk = new THREE.Mesh(
          new THREE.CircleGeometry(br, 24),
          new THREE.MeshBasicMaterial({ color: col, transparent: true, opacity: 0.55 }),
        );
        bk.position.set(bx, by, -1.59);
        bk.userData.noFrame = true;
        bgGrp.add(bk);
      }
      const warmWin = new THREE.PointLight(0xffbe72, 6.8, 12.0, 1.25);
      warmWin.position.set(0.55, BASE + 1.15, 0.85);
      bgGrp.add(warmWin);
      const moonFill = new THREE.DirectionalLight(0x9fb8f0, 1.25);
      moonFill.position.set(-2.5, BASE + 2.8, 2.2);
      bgGrp.add(moonFill);
      const roomHemi = new THREE.HemisphereLight(0x88a4dc, 0x4b3424, 1.15);
      bgGrp.add(roomHemi);
    }
    // Vật tiền cảnh mờ (depth-of-field framing) ở sát mép khung.
    // story_film: KHÔNG dựng thanh hộp đen giả (reviewer: "cái cây giữa màn hình") — tiền cảnh chỉ là vật thật khai báo.
  }
  // Vòng 3 tuần 27 (story_film): reviewer "nhân vật 2D nằm bên trong object 3D — video nào cũng vậy" — thẻ người giấy
  // đặt toạ độ tay xuyên qua quầy bếp/bàn/ghế. Mỗi thẻ nhân vật đứng yên (không travel/ride_of) được dời ra khỏi khối
  // vật nó xuyên qua: vật thấp (bàn, quầy ≤ 55 % chiều cao người) → người đứng SAU mép sau của vật (như người đứng sau
  // quầy); vật cao → người đứng TRƯỚC mép trước. Đồ bày biện (role dressing) xuyên người thì ẩn đi. Sàn/tường/vật rộng
  // > 3 m không tính. Chỉ khi story_film → baseline không đổi.
  if (P.story_film && !IS_INSIDE_SHOT) {
    const cards = items.filter((it) => it.p.type === 'card2d' && it.o.g && !it.p.travel && !it.p.ride_of && !it.p.no_clear
      && (it.p.role === 'character' || String(it.p.draw || '').startsWith('rig:')));
    if (cards.length) {
      ctx.world.updateMatrixWorld(true);
      const cardSet = new Set(cards.map((c) => c.o.g));
      const inCard = (obj) => { for (let q = obj; q; q = q.parent) if (cardSet.has(q)) return true; return false; };
      const solids = [];                                   // khối đặc: con trực tiếp của world/nhóm set, kèm prop khai báo
      const pushSolid = (obj, item) => {
        if (!obj || inCard(obj) || obj.userData.noFrame === true && !item) return;
        const b = new THREE.Box3().setFromObject(obj);
        if (b.isEmpty()) return;
        const sx = b.max.x - b.min.x, sz = b.max.z - b.min.z, sy = b.max.y - b.min.y;
        if (sx > 3 || sz > 3 || sy < 0.03) return;          // sàn, tường, vật rộng (nền) không phải "đồ vật"
        solids.push({ obj, item, b });
      };
      for (const it of items) {
        if (cardSet.has(it.o.g) || !it.o.g || it.p.frame === false || it.p.ride_of || ['glow', 'fx'].includes(it.p.type) || it.o.worldSpace) continue;
        const ps0 = pose(it, 0);
        it.o.g.position.set(...ps0.at); it.o.g.scale.set(...ps0.sc); it.o.g.updateMatrixWorld(true);
        pushSolid(it.o.g, it);
      }
      for (const c of cards) { const ps0 = pose(c, 0); c.o.g.position.set(...ps0.at); c.o.g.updateMatrixWorld(true); }
      const itemGs = new Set(items.map((it) => it.o.g).filter(Boolean));
      for (const top of ctx.world.children) {
        if (itemGs.has(top) || cardSet.has(top) || top.isLight || top.isCamera) continue;
        const kids = top.children && top.children.length ? top.children : [top];
        for (const k of kids) if (!k.isLight) pushSolid(k, null);
      }
      for (const c of cards) {
        const ps = pose(c, 0);
        const at = ps.at, w = Number(c.p.w ?? 1.2) * (ps.sc ? ps.sc[0] : 1), h = Number(c.p.h ?? 2.0) * (ps.sc ? ps.sc[1] : 1);
        const vol = new THREE.Box3(new THREE.Vector3(at[0] - w * 0.3, at[1] + 0.05, at[2] - 0.12), new THREE.Vector3(at[0] + w * 0.3, at[1] + h * 0.9, at[2] + 0.12));
        let dz = 0;
        for (const s of solids) {
          if (!s.b.intersectsBox(vol)) continue;
          if (!s.item && s.obj.userData && s.obj.userData.role === 'dressing') { s.obj.visible = false; continue; }
          if (s.item && s.item.p.role === 'dressing') { s.obj.visible = false; continue; }
          const low = (s.b.max.y - at[1]) <= h * 0.55;
          const want = low ? (s.b.min.z - 0.14) - at[2] : (s.b.max.z + 0.14) - at[2];
          if (Math.abs(want) > Math.abs(dz)) dz = want;
        }
        if (Math.abs(dz) > 1e-3 && Math.abs(dz) < 2.5) {
          const shift = (k) => { if (Array.isArray(k.at)) k.at = [k.at[0], k.at[1], k.at[2] + dz]; };
          c.keys.forEach(shift);                            // keysR là cùng các object (bản sắp xếp lại) → không dời hai lần
          c.p.at = [at[0], at[1] - BASE, at[2] + dz];
          c.cleared_dz = dz;
        }
      }
    }
  }
  if (PLACE_LAYERS && !IS_INSIDE_SHOT && !useInsideBackdrop && !P.story_film) {
    const fgSide = (String(P.foreground || '').toLowerCase().includes('right')) ? 1 : -1;
    placeFg = ctx.group(ctx.world);
    placeFg.userData.noFrame = true;
    const fgMat = new THREE.MeshStandardMaterial({ color: 0x161c28, roughness: 0.88, metalness: 0.08 });
    const fgBar = new THREE.Mesh(new THREE.BoxGeometry(0.08, 0.9, 0.06), fgMat);
    fgBar.userData.noFrame = true;
    fgBar.userData.ndSkip = true;
    placeFg.add(fgBar);
    placeFg.userData.fgSide = fgSide;
  }

  // PHẦN A4 (body_bright): nền ban ngày cho cảnh người chạy ngoài trời + nền sáng ấm cho cảnh bên trong/cơ thể
  let brightBgColor = null;
  let brightFogColor = null;
  let brightDayLight = null;
  if (BODY_BRIGHT && (useInsideBackdrop || IS_INSIDE_SHOT)) {
    brightBgColor = (P.inside_colors && P.inside_colors.mid) || '#f3e6e2';
    brightFogColor = brightBgColor;
    brightDayLight = { keyIntensity: 2.35, keyColor: '#fffaf2', hemiSky: '#fff6f0', hemiGround: '#e6cfc9', hemiIntensity: 1.55 };
  } else if (BODY_BRIGHT && OUTDOOR_DAY_SETS.has(String(P.set || '').toLowerCase())) {
    const dayGrp = ctx.group(ctx.world);
    dayGrp.userData.noFrame = true;
    const dayMat = new THREE.ShaderMaterial({
      uniforms: {
        uTop: { value: new THREE.Color('#b8daf5') },
        uHor: { value: new THREE.Color('#eef5fa') },
        uBot: { value: new THREE.Color('#d7e2db') },
      },
      vertexShader: 'varying vec3 vP; void main(){ vP = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }',
      fragmentShader: 'uniform vec3 uTop, uHor, uBot; varying vec3 vP; void main(){ float h = vP.y; vec3 c = h >= 0. ? mix(uHor, uTop, pow(clamp(h, 0., 1.), 0.6)) : mix(uHor, uBot, clamp(-h * 3., 0., 1.)); gl_FragColor = vec4(c, 1.); }',
      side: THREE.BackSide,
      depthWrite: false,
      fog: false,
    });
    const dayDome = new THREE.Mesh(new THREE.SphereGeometry(140, 20, 12), dayMat);
    dayDome.userData.ndSkip = true;
    dayDome.userData.noFrame = true;
    dayDome.renderOrder = -10;
    dayGrp.add(dayDome);
    brightBgColor = '#e2eff8';
    brightFogColor = '#e6f0f7';
    brightDayLight = { keyIntensity: 2.65, keyColor: '#fff5e4', hemiSky: '#e8f3ff', hemiGround: '#b8a995', hemiIntensity: 1.65 };
  }
  return { SET, placeFg, brightBgColor, brightFogColor, brightDayLight };
}
