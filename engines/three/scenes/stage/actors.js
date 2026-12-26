// Bảng prop/nhân vật và danh sách vật trong cảnh — tách từ stage.js (PHẦN F2), chạy đúng một lần lúc dựng cảnh.
import * as CIN from '../../cinema.js';
import * as HYBRID from '../../hybrid.js';
import * as CR from '../../creatures.js';
import * as MODELS from '../../models.js';
import { makeRecipeProp } from '../../recipe.js';
import { makeBodyProp } from '../../anatomy.js';
import { makeInvisibleFxProp } from '../stage_env.js';
import { isDataviz, makeDataviz } from '../../dataviz.js';
import { trafficRing } from '../../props/traffic.js';
import { roadRing } from '../../props/road_model.js';
import { DIORAMAS } from '../../props/dioramas.js';
import { withReact } from '../../props/react.js';
import { cannon, throwField } from '../../props/field_model.js';
import { ICONS, iconFor } from '../../../html/icons.js';

// Bảng `type` → hàm dựng prop, rồi dựng mọi prop của shot
export function buildActors({ PROPS, ctx, THREE, FPS, BASE, P, IS_INSIDE_SHOT, fOf, realF }) {
  const mkMannequin = (defPose) => (p) => {
    const m = PROPS.mannequin(ctx, { color: p.color || (ctx.look3d && ctx.look3d.studio_body ? 'group_1' : 'white'), accent: p.accent || 'accent', pose: p.pose || defPose });
    if (p.value !== undefined) m.setValue(p.value);
    if (p.hot !== undefined) m.setHot(p.hot);
    if (p.heat !== undefined && m.setHeat) m.setHeat(p.heat);
    if (p.armL) m.setArmL(p.armL);
    if (p.armR) m.setArmR(p.armR);
    const out = {
      g: m.g,
      tick: (f) => m.update(f),
      ...(m.bind ? { bind: m.bind } : {}), ...(m.slots ? { slots: m.slots } : {}),
      set: {
        pose: (v) => m.setPose(v),
        value: (v) => m.setValue(v),
        hot: (v) => m.setHot(v),
        heat: (v) => m.setHeat && m.setHeat(v),
        armL: (v) => m.setArmL(v),
        armR: (v) => m.setArmR(v),
      },
    };
    return p.react && m.joints ? withReact(ctx, out, [{ J: m.joints }], onTime(p)) : out;      // D-050: người khai kiểu cũ cũng có mắt và nét mặt
  };
  const wrapVal = (fn) => (p) => {
    const o = fn(ctx, p);
    if (p.value !== undefined && o.setValue) o.setValue(p.value);
    return { g: o.g, set: { ...(o.set || {}), ...(o.setValue ? { value: (v) => o.setValue(v) } : {}), ...(o.setWater ? { water: (v) => o.setWater(v) } : {}), ...(o.setTilt ? { tilt: (v) => o.setTilt(v) } : {}) } };
  };

  const mk = {
    ball: (p) => { const b = PROPS.ball(ctx, { r: p.r ?? 0.08 }); b.setHot(p.hot ?? 0); return { g: b.g, set: { hot: (v) => b.setHot(v) } }; },
    ice: (p) => ({ g: PROPS.iceCube(ctx, { s: p.s ?? 0.1 }).g }),
    glass: (p) => ({ g: PROPS.glass(ctx, { r: p.r ?? 0.3, h: p.h ?? 0.8, water: p.water ?? 0.6 }).g }),
    scale: (p) => { const s = PROPS.scale(ctx, { span: p.span ?? 0.4 }); s.setTilt(p.tilt ?? 0); return { g: s.g, set: { tilt: (v) => s.setTilt(v) }, scaleObj: s }; },
    thermometer: (p) => {
      const t = PROPS.thermometer(ctx, { lo: p.lo ?? -10, hi: p.hi ?? 30, step: p.step ?? 10, highlight: p.highlight ?? p.value ?? 0, h: p.h ?? 1.2, w: p.w ?? 0.24 });
      t.setValue(p.value ?? 0); return { g: t.g, set: { value: (v) => t.setValue(v) } };
    },
    gauge: (p) => { const q = PROPS.gauge(ctx, { r: p.r ?? 0.2, labels: p.labels || ['0', '50', '100'], unit: p.unit || '' }); q.setValue(p.value ?? 0); return { g: q.g, set: { value: (v) => q.setValue(v) } }; },
    chamber: (p) => ({ g: PROPS.chamber(ctx, { r: p.r ?? 0.35, h: p.h ?? 1.2 }).g }),
    sign: (p) => { const s = PROPS.sign(ctx, { text: p.text || '', w: p.w ?? 1, h: p.h ?? 0.3, color: p.color || 'label', face: p.face || 'board', px: p.px ?? 160 }); return { g: s.g, set: { text: (v) => s.text.userData.setText(v) } }; },
    text: (p) => { const g = ctx.group(ctx.world); const m = ctx.textPlane({ text: p.text || '', px: p.px ?? 180, color: p.color || 'label', w: 1024, h: Math.round(1024 * (p.h ?? 0.25) / (p.w ?? 1)) }, p.w ?? 1, p.h ?? 0.25, g); return { g, set: { text: (v) => m.userData.setText(v) } }; },
    box: (p) => { const g = ctx.group(ctx.world); const [w, h, d] = p.size || [0.3, 0.3, 0.3]; ctx.add(new THREE.BoxGeometry(w, h, d), p.color || 'white', 0, h / 2, 0, g); return { g }; },
    sphere: (p) => { const g = ctx.group(ctx.world); ctx.add(new THREE.SphereGeometry(p.r ?? 0.15, 32, 20), p.color || 'white', 0, 0, 0, g); return { g }; },
    cylinder: (p) => { const g = ctx.group(ctx.world); ctx.add(new THREE.CylinderGeometry(p.r ?? 0.1, p.r2 ?? p.r ?? 0.1, p.h ?? 0.4, 32), p.color || 'white', 0, (p.h ?? 0.4) / 2, 0, g); return { g }; },
    cone: (p) => { const g = ctx.group(ctx.world); ctx.add(new THREE.ConeGeometry(p.r ?? 0.15, p.h ?? 0.4, 32), p.color || 'white', 0, (p.h ?? 0.4) / 2, 0, g); return { g }; },
    torus: (p) => { const g = ctx.group(ctx.world); const m = ctx.add(new THREE.TorusGeometry(p.r ?? 0.2, p.tube ?? 0.04, 12, 48), p.color || 'white', 0, 0, 0, g); m.rotation.x = Math.PI / 2; return { g }; },
    feather: (p) => {
      const g = ctx.group(ctx.world), s = new THREE.Shape(); s.moveTo(0, -0.17);
      s.bezierCurveTo(0.07, -0.08, 0.06, 0.1, 0, 0.17); s.bezierCurveTo(-0.05, 0.1, -0.07, -0.06, 0, -0.17);
      ctx.add(new THREE.ShapeGeometry(s, 16), ctx.toon(p.color || 'white', { side: THREE.DoubleSide }), 0, 0, 0, g);
      ctx.add(new THREE.CylinderGeometry(0.004, 0.004, 0.36, 6), 'grey', 0, -0.02, 0.002, g); return { g };
    },
    hammer: (p) => { const g = ctx.group(ctx.world); ctx.add(new THREE.BoxGeometry(0.035, 0.32, 0.035), p.color || 'grey', 0, 0, 0, g); ctx.add(new THREE.BoxGeometry(0.16, 0.06, 0.06), 'metal', 0, 0.16, 0, g); return { g }; },
    bowling: (p) => { const g = ctx.group(ctx.world); ctx.add(new THREE.SphereGeometry(p.r ?? 0.09, 32, 20), p.color || 'iron', 0, 0, 0, g); return { g }; },
    glow: (p) => { const g = ctx.group(ctx.world); const m = ctx.glow(p.color || 'danger', p.size ?? 0.4, g, 0, 0, 0, p.opacity ?? 0.8); return { g, set: { opacity: (v) => { m.material.opacity = v; } } }; },
    character: () => ({ g: null, card: true }),
    // Nhân vật 3D khớp nối
    mannequin: mkMannequin('idle'),
    human3d: mkMannequin('idle'),
    scientist3d: mkMannequin('idle'),
    runner3d: mkMannequin('run'),
    runner: mkMannequin('run'),
    lifter3d: mkMannequin('lift'),
    lifter: mkMannequin('lift'),
    // Vũ trụ A (Running & Body)
    shoe: wrapVal(PROPS.shoe),
    bottle: wrapVal(PROPS.bottle),
    stopwatch: wrapVal(PROPS.stopwatch),
    heart: wrapVal(PROPS.heart),
    lungs: wrapVal(PROPS.lungs),
    brain: wrapVal(PROPS.brain),
    cell: wrapVal(PROPS.cell),
    bloodcell: wrapVal(PROPS.cell),
    medal: wrapVal(PROPS.medal),
    trophy: wrapVal(PROPS.trophy),
    track: wrapVal(PROPS.track),
    // Vũ trụ B (Strength & Fitness)
    dumbbell: wrapVal(PROPS.dumbbell),
    barbell: wrapVal(PROPS.barbell),
    kettlebell: wrapVal(PROPS.kettlebell),
    weightplate: wrapVal(PROPS.weightplate),
    shaker: wrapVal(PROPS.shaker),
    muscle: wrapVal(PROPS.muscle),
    // Vũ trụ C (AI Visual & Motion)
    camera: wrapVal(PROPS.camera),
    clapper: wrapVal(PROPS.clapper),
    screen: wrapVal(PROPS.screen),
    frame: wrapVal(PROPS.screen),
    waveform: wrapVal(PROPS.waveform),
    // Vũ trụ D (Developer Tech & AI Tools)
    laptop: wrapVal(PROPS.laptop),
    terminal: wrapVal(PROPS.laptop),
    code: wrapVal(PROPS.laptop),
    server: wrapVal(PROPS.server),
    bug: wrapVal(PROPS.bug),
    database: wrapVal(PROPS.database),
    phone: (p) => ((p.detail || p.material || p.hero) ? PROPS.HERO.phone(ctx, p) : wrapVal(PROPS.phone)(p)),
    hero_phone: (p) => PROPS.HERO.phone(ctx, p),
    battery: wrapVal(PROPS.battery),
    chip: wrapVal(PROPS.chip),
    cpu: wrapVal(PROPS.chip),
    lock: wrapVal(PROPS.lock),
    key: wrapVal(PROPS.key),
    // Phòng thí nghiệm & Khoa học / Tự nhiên / Vũ trụ
    beaker: wrapVal(PROPS.beaker),
    flask: wrapVal(PROPS.flask),
    burner: wrapVal(PROPS.burner),
    syringe: wrapVal(PROPS.syringe),
    anvil: wrapVal(PROPS.anvil),
    pendulum: wrapVal(PROPS.pendulum),
    flame: wrapVal(PROPS.flame),
    fire: wrapVal(PROPS.flame),
    drop: wrapVal(PROPS.drop),
    magnet: wrapVal(PROPS.magnet),
    rocket: wrapVal(PROPS.rocket),
    planet: wrapVal(PROPS.planet),
    earth: wrapVal(PROPS.planet),
    clock: wrapVal(PROPS.clock),
    hourglass: wrapVal(PROPS.hourglass),
    // Tổ hợp 3D & Hạt FX 3D & Công thức recipe (B4) & Cơ thể cắt bổ (B5)
    parts: (p) => PROPS.partsProp(ctx, p),
    recipe: (p) => makeRecipeProp(ctx, p),
    body: (p) => makeBodyProp(ctx, p),
    // PHẦN T5 (tách sang stage_env.js theo Y1): lớp hiện cái vô hình
    invisible_fx: (p) => makeInvisibleFxProp(ctx, p, FPS),
    svgicon: (p) => wrapVal(PROPS.icon3d)({ ...p, icon: { parts: p.icon_parts || [] } }),   // "svg:<tên>" (tool đổi khi dựng job)
    fx: (p) => { const f = PROPS.fx3d(ctx, p); return { g: f.g, tick: (fr) => f.update(fr, p.value), set: { value: (v) => f.setValue(v) } }; },
    // Con vật + người 3D (engines/three/creatures.js) · thiên nhiên nhỏ
    creature: (p) => mkCreature(p, p.species),
    flower: (p) => ({ g: PROPS.flower(ctx, { h: p.h ?? 0.2, color: p.color, center: p.center }).g }),
    tuft: (p) => ({ g: PROPS.tuft(ctx, { h: p.h ?? 0.12, color: p.color, seed: p.seed ?? 1 }).g }),
    grass: (p) => ({ g: PROPS.tuft(ctx, { h: p.h ?? 0.12, color: p.color, seed: p.seed ?? 1 }).g }),
    rock: (p) => ({ g: PROPS.rock(ctx, { r: p.r ?? 0.12, color: p.color, seed: p.seed ?? 3 }).g }),
    tree: (p) => ({ g: PROPS.tree(ctx, { h: p.h ?? 1.4, color: p.color }).g }),
    bush: (p) => ({ g: PROPS.bush(ctx, { r: p.r ?? 0.22, color: p.color }).g }),
    // vòng 25 — Measured Cinema
    feline: (p) => CIN.feline(ctx, p),
    cat3d: (p) => CIN.feline(ctx, p),
    raindrop: (p) => CIN.raindrop(ctx, p),
    hailstone: (p) => CIN.hailstone(ctx, p),
    hand: (p) => CIN.hand(ctx, p),
    lightlabel: (p) => CIN.lightlabel(ctx, p),
    fork: (p) => {
      const g = ctx.group(ctx.world);
      const aTxt = String((p.a && p.a.label) || p.a || 'A').split(/\s+/).slice(0, 4).join(' ');
      const bTxt = String((p.b && p.b.label) || p.b || 'B').split(/\s+/).slice(0, 4).join(' ');
      const la = CIN.lightlabel(ctx, { lines: [`(A) ${aTxt}`], color: '#F2F4F8', size: 0.085 });
      const lb = CIN.lightlabel(ctx, { lines: [`(B) ${bTxt}`], color: '#F2F4F8', size: 0.085 });
      if (la.g) { la.g.position.set(-0.42, 0.95, 0); g.add(la.g); }
      if (lb.g) { lb.g.position.set(0.42, 0.95, 0); g.add(lb.g); }
      return { g, worldSpace: false };
    },
    vector: (p) => CIN.vectorArrow(ctx, p),
    ruler: (p) => CIN.ruler(ctx, { ...p, from: p.from && [p.from[0], p.from[1] + BASE, p.from[2]], to: p.to && [p.to[0], p.to[1] + BASE, p.to[2]] }),
    band: (p) => CIN.band(ctx, p),
    arc: (p) => CIN.arc(ctx, { ...p, points: (p.points || []).map((q) => [q[0], q[1] + BASE, q[2]]) }),
    // Hybrid 2D trong 3D (WP-X)
    card2d: (p) => HYBRID.makeCard2D(ctx, p),
    multiplane: (p) => HYBRID.makeMultiplane(ctx, p),
    // Vòng 28 (WP-1) — vật hero thủ tục chi tiết cao cho macro (detail: far|mid|macro, material: tên trong materials3d.json)
    tire: (p) => PROPS.HERO.tire(ctx, p),
    bolt: (p) => PROPS.HERO.bolt(ctx, p),
    coin: (p) => PROPS.HERO.coin(ctx, p),
    bulb: (p) => PROPS.HERO.bulb(ctx, p),
    ice_cube: (p) => PROPS.HERO.ice_cube(ctx, p),
    water_drop: (p) => PROPS.HERO.water_drop(ctx, p),
    muscle_fiber: (p) => PROPS.HERO.muscle_fiber(ctx, p),
    bone_section: (p) => PROPS.HERO.bone_section(ctx, p),
    finger: (p) => PROPS.HERO.finger(ctx, p),
    subpixel_grid: (p) => PROPS.HERO.subpixel_grid(ctx, p),
    food_block: (p) => PROPS.HERO.food_block(ctx, p),
    brain_v2: (p) => PROPS.HERO.brain_v2(ctx, p),
    dish: (p) => PROPS.HERO.dish(ctx, p),
    water_molecules: (p) => PROPS.HERO.water_molecules(ctx, p),
    retina_cones: (p) => PROPS.HERO.retina_cones(ctx, p),
    throw_field: (p) => throwField(ctx, p),                              // D-039: sân đẩy tạ
    cannon: (p) => cannon(ctx, p.fire ? { ...p, f0: fOf(p.fire) } : p),
    road_ring: (p) => roadRing(ctx, p),                                  // D-039: sa bàn đường vòng
    traffic_ring: (p) => { const at = (k) => ({ ...k, f: fOf(k) }), w = p.fewer; return trafficRing(ctx, { ...p, sim: p.sim && p.sim.map(at), fewer: w && { ...w, sim: w.sim.map(at), f0: fOf(w.from), f1: fOf(w.to), ...(w.back ? { b0: fOf(w.back[0]), b1: fOf(w.back[1]) } : {}) } }); },                              // PHẦN M8: xe chạy vòng tự sinh kẹt xe
  };
  // D-041: sa bàn có đồng hồ riêng — `tracks: {tên: [{shot, u, v, ease}]}` đổi sang frame của cả cú máy rồi giao cho sa bàn
  // D-047: `react: [{shot, u|word, mood, act, arms}]` — người trong sa bàn (ghi vào ctx.cast lúc dựng) đổi nét mặt, dáng theo lời
  const onTime = (p) => ({ ...p, react: (p.react || []).map((q) => ({ ...q, f: fOf(q) })), tracks: Object.fromEntries(Object.entries(p.tracks || {}).map(([k, v]) => [k, v.map((q) => ({ ...q, f: fOf(q) }))])) });
  for (const [type, make] of Object.entries(DIORAMAS)) mk[type] = (p) => { const q = onTime(p), cast = ctx.cast = []; try { return withReact(ctx, make(ctx, q), cast, q); } finally { ctx.cast = null; } };
  function mkCreature(p, species) {
    const c = CR.creature(ctx, { ...p, species });
    return { g: c.g, tick: (f, env) => c.update(f, { ...env, base: BASE }), bind: c.bind, set: c.set, creature: c };
  }
  for (const [alias, sp] of Object.entries(CR.ALIASES)) if (!mk[alias]) mk[alias] = (p) => mkCreature(p, p.species || sp);

  const resolveMake = (p) => {
    if (mk[p.type]) return mk[p.type];
    if (isDataviz(p.type)) return (q) => makeDataviz(ctx, q);                   // PHẦN M3/M4: lớp số liệu trong không gian
    if (MODELS.isModelType(p.type)) return (q) => MODELS.makeModel(ctx, q);   // "model:<tên>" (kho glTF, WP-A)
    if (p.parts && Array.isArray(p.parts)) return mk.parts;
    // B6 + X1: khi scene_manifest hoặc manifest_build có mặt, tắt hẳn đường tra tên mờ sang icon 2D ép nổi
    if ((ctx.job && (ctx.job.scene_manifest || ctx.job.manifest_build)) || P.scene_manifest) return null;
    if (ICONS[p.type]) return (q) => wrapVal(PROPS.icon3d)({ ...q, icon: p.type });
    const mapped = iconFor(p.type || '');
    if (mapped && mapped !== 'dot' && ICONS[mapped]) return (q) => wrapVal(PROPS.icon3d)({ ...q, icon: mapped });
    return null;
  };

  // ---- dựng prop + chuẩn hoá keyframe
  const TRUTHS = ['myth', 'hypothesis', 'disputed'];
  const items = P.props.map((p, i) => {
    const make = resolveMake(p);
    if (!make) throw new Error(`stage: prop type '${p.type}' không có (có: ${Object.keys(mk).join(', ')})`);
    const o = make(p);
    // Vòng 28 (WP-1): prop thường có `"material": "<tên>"` → áp vật liệu PBR từ config/materials3d.json
    const isHeroType = Boolean(PROPS.HERO && PROPS.HERO.HEROES && (PROPS.HERO.HEROES[p.type] || p.type === 'hero_phone'));
    if (p.material && !isHeroType && o.g && ctx.pbr) {
      const pm = ctx.pbr(p.material, { ...(p.color ? { color: p.color } : {}), ...(p.role ? { role: p.role } : {}), seed: p.seed ?? i + 7 });
      o.g.traverse((ch) => {
        if (ch.isMesh && !ch.userData.ndSkip && !ch.userData.billboard && ch.userData.text === undefined) {
          ch.material = pm;
        }
      });
    }
    if (p.truth && TRUTHS.includes(p.truth) && o.g) o.ghost = CIN.ghostify(ctx, o.g, p.truth, { opacity: p.truth_opacity, color: p.truth_color });
    // Vòng 2 tuần 27 (story_film, S6 ground_contact): vật dựng quanh tâm (điện thoại, hộp…) đặt `at` y = 0 trên mặt bàn/sàn
    // bị lún nửa thân ("màn hình bị lún dưới bàn") → dời nội dung lên để ĐÁY hộp bao chạm mặt đỡ. Bỏ qua: cảnh bên trong
    // / nền đen (vật lơ lửng có chủ đích), `floating`, nhân vật, vật đặt cao hơn mặt (y ≠ 0), `ground_snap: false`.
    // Không snap: vật "mọc" từ mặt đỡ (ngón tay/bàn tay cắm xuống mặt bàn) và shot khai điểm nhìn cố định `camera.look`
    // (bố cục theo toạ độ gốc — snap nâng ngón tay lên 3–4 cm, máy chui vào đầu ngón thành một khối màu da).
    const camLook = P.camera && !Array.isArray(P.camera) && Array.isArray(P.camera.look);
    if (P.story_film && o.g && p.ground_snap !== false && !p.floating && !IS_INSIDE_SHOT && !camLook
        && !['finger', 'hand', 'knuckle', 'knuckles'].includes(String(p.type))
        && !['black', 'inside_body'].includes(String(P.set || '')) && p.type !== 'card2d' && !p.ride_of
        && Math.abs(Number((p.at || [0, 0, 0])[1]) || 0) < 1e-6) {
      o.g.updateMatrixWorld(true);
      const gb = new THREE.Box3().setFromObject(o.g);
      const lift = gb.isEmpty() ? 0 : o.g.position.y - gb.min.y;
      if (lift > 0.002 && lift < 5) o.g.children.forEach((ch) => { ch.position.y += lift; });
    }
    // Đồ bày biện (config/set_dressing.json) KHÔNG được lấn hành lang hành động: cụm cây/nhà to (bán kính vài mét) đặt
    // ở z = -3 vẫn tràn ra trước người chạy → máy bám thấy tán cây che kín nhân vật (render vòng 2: "chỉ thấy đôi giày").
    // Lùi vật ra sau để mép gần nhất (bán kính ngang lớn nhất, tính cả khi xoay) ≤ `clear_z` (mặc định -0.9 m).
    // Mặt bàn (tabletop) có thang đo cm — đồ trên bàn đã được bố trí tay trong config, không áp quy tắc này.
    if (p.role === 'dressing' && o.g && Array.isArray(p.at) && Number(p.at[2]) < 0 && String(P.set || '') !== 'tabletop') {
      o.g.updateMatrixWorld(true);
      const db = new THREE.Box3().setFromObject(o.g);
      if (!db.isEmpty()) {
        const ox = o.g.position.x, oz = o.g.position.z;
        const r = Math.max(Math.abs(db.min.x - ox), Math.abs(db.max.x - ox), Math.abs(db.min.z - oz), Math.abs(db.max.z - oz));
        const clear = Number(P.dress_clear_z ?? -0.9);
        if (Number(p.at[2]) + r > clear) p.at = [p.at[0], p.at[1], clear - r];
      }
    }
    const base = { at: p.at || [0, 0, 0], rot: p.rot || [0, 0, 0], scale: p.scale ?? 1, value: p.value, hot: p.hot, heat: p.heat, tilt: p.tilt,
      pose: p.pose, text: p.text, visible: p.visible ?? true, opacity: p.opacity, expr: p.expr, armL: p.armL, armR: p.armR,
      ...(p.offset ? { offset: p.offset } : {}) };
    for (const k of Object.keys(o.set || {})) if (p[k] !== undefined && base[k] === undefined) base[k] = p[k];
    const keys = [{ f: 0, fr: 0, ...base }, ...(p.keys || []).map((k) => ({ ...k, f: fOf(k), fr: realF(k) }))].sort((a, b) => a.f - b.f);
    const keysR = [...keys].sort((a, b) => a.fr - b.fr);     // kênh trình bày (hiện/ẩn, viết chữ, độ mờ) chạy theo GIỜ MÀN HÌNH
    // A3 vệt Marey: n bản sao mờ của chính prop, mỗi bản ở frame câu chuyện lùi `step`
    const ghosts = [];
    if (p.marey && o.g) {
      const n = Math.max(1, Math.min(10, p.marey.n ?? 6)), op = p.marey.opacity ?? 0.5;
      for (let k = 1; k <= n; k++) {
        const o2 = make(p);
        if (p.truth && TRUTHS.includes(p.truth)) CIN.ghostify(ctx, o2.g, p.truth, { opacity: (p.truth_opacity ?? 1) * 0.7 });
        CIN.mareyify(o2.g, op * (1 - (k - 1) / (n + 0.5)));
        ghosts.push({ o: o2, k });
      }
    }
    return { p, o, keys, keysR, ghosts, id: p.id || `${p.type}${i}` };
  });
  return { items };
}
