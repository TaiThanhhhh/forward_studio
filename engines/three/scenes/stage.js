// GENERAL data-driven code scene — works for ANY new idea, no JavaScript needed.
// Storyboard: "code": {"scene": "stage", "params": {set, props[], fx[], camera[]?, kicks[], cues[], flash[], dof, frame}}
// decals[] (E2, needs living_materials): {kind dirt|burn|wet|cut|inflammation, of, center?, at|u0, end_at|u1,
//          spread_from, spread_to (× prop size), organ?, dir?, ease?} — a stain/burn/cut that spreads on the prop over time.
// Units: metres, y up, +z toward the camera. A character card is 2.25 m × s tall; a 3D mannequin is ~1.7 m × s tall.
// set:     "black" (empty black stage, default) | "lab" (dark lab bench, top at 0.92 m; prop y is measured from the top)
//          | "track" (miniature Atlas stadium running track diorama: tartan lanes, checkered finish, grass infield, stands, floodlights)
//          | "stadium" (wider stadium track diorama) | "diorama" (Futurepedia Tiny Diorama floating soil/grass slab + trail + trees)
//          | "meadow" (floating grass island: tufts, flowers, rocks, far hills — every edge fades into black)
//          | "tabletop" (wooden table + room corner, top at 0.76 m; prop y from the top)
//          | "street" (a low-poly street: road at y=0, sidewalk, buildings, lamp)
//          | "gym" (NIGHT gym: rubber floor, windows onto a lit city, squat rack, dumbbell rack, hanging lamps + light pools)
//          | "bedroom" (NIGHT bedroom: wood floor, window with moon + stars, moonbeam, bedside lamp). Sets auto-size to the props.
//          set_opts: {r (meadow radius m), w, d, top, seed, grass, flowers, rocks, hills, buildings, wall, corner, lamp,
//          trees, colors: {grass, flower, dirt, hill, wood, wall, asphalt, brick…}} · blob: 0.5 = round contact shadow
//          under every prop (default on in the 90s looks retro90/psx, which have no shadow maps; false = off)
// props[]: {id, type, at:[x,y,z], rot:[x,y,z deg], scale (number|[x,y,z]), color, ...type params, keys:[...]}
//   3D actors: mannequin{pose: idle|run|sprint|walk|squat|lift|curl|press|point|cheer|fall, armL, armR, color, accent, hot, heat}
//              (aliases: human3d, runner3d, lifter3d, scientist3d) · character{s,expr,armL,armR,prop: tongs|clipboard,look:[x,y]} (2D card)
//   3D animals & people (procedural, face painted on texture, run in every 3D look):
//     creature{species: dog|dachshund|cat|fox|wolf|bear|rabbit|mouse|pig|cow|horse|sheep|chicken|bird|duck|penguin|fish|frog
//              |turtle|dino|kid|adult, gait: auto|idle|walk|trot|run|sniff|sit|jump|hop|wag|eat|sleep|fall|swim,
//              expr: neutral|happy|shock|sad|angry|sleepy|sniff|love|wink, look:[x,y,z] world point | "camera", heat: 0..1,
//              color: token/hex (body) or {body, belly, snout, ear, paw, shirt, pants, hair, skin…}, hair (kid/adult):
//              short|bob|pony|spiky|curly|bald, face: path|fixed}  — aliases: type = dog, puppy, dachshund, cat, kitten,
//              fox, wolf, bear, rabbit, bunny, rat, pig, cow, horse, sheep, chicken, hen, duck, penguin, fish, frog, turtle,
//              dino, dinosaur, kid, child, adult. Moving it with `at` keys = it walks there (gait auto picks walk/trot/run by
//              speed, legs match the distance, it turns to face the path); keys may switch gait/expr/look at any u
//              (gaits blend). jump/fall play once from their key; hop repeats. 1 m ≈ a big dog; scale to taste.
//   nature: flower{h,color,center} · tuft{h,color} (grass) · rock{r} · tree{h,color} · bush{r,color}
//   running & body (A): shoe{value} · bottle{r,h,water} · stopwatch{r,value} · heart{r,value} · lungs{r,value}
//                       brain{r,value} · cell{r,value} · medal{r} · trophy{h} · track{w,d}
//   strength & fitness (B): dumbbell{w,r} · barbell{w,r,value} · kettlebell{r} · weightplate{r} · shaker{r,h,water} · muscle{r,value}
//   AI visual & motion (C): camera{s} · clapper{w,h,value} · screen{w,h,text} · waveform{w,h,bars,value}
//   developer tech & AI (D): laptop{w,d,value} · server{w,h,d} · bug{r} · database{r,h} · phone{w,h} · battery{r,h,value}
//                            chip{w} · lock{r,value} · key{len}
//   lab & science: ball{r,hot 0..1 glow} · ice{s} · glass{r,h,water 0..1} · beaker{r,h,water} · flask{r,h,water}
//                  burner{r,h,value} · syringe{r,h,value} · scale{span,tilt deg, + = left side down}
//                  thermometer{value °C,lo,hi,step,h,w,highlight} · gauge{value 0..1,labels[],unit} · chamber{r,h}
//                  anvil{s} · pendulum{h,r,value} · flame{r,h,value} · drop{r} · magnet{r} · rocket{r,h} · planet{r}
//                  clock{r,value} · hourglass{r,h,value} · feather · hammer · bowling{r}
//   primitives & custom: box{size:[w,h,d]} · sphere{r} · cylinder{r,r2,h} · cone{r,h} · torus{r,tube}
//                        parts{parts:[{k: box|sphere|cylinder|cone|torus|rod, at:[x,y,z], rot:[x,y,z], size, r, h, color}]}
//                        sign{text,w,h,color,face} · text{text,w,h,color} · glow{color,size,opacity}
//                        fx{kind: steam|smoke|sparks|burst|splash|bubbles|shockwave|fire, r, color, value}
//                        OR ANY of the 189 channel icon names (auto-extruded into 3D geometry via icon3d!)
//                        OR "svg:<name>" = an SVG the owner imported (`studio.py svg`), extruded the same way (holes kept)
//                        OR "model:<name>" = a CC0 glTF model from the asset library (`studio.py assets search <word>`):
//                          {anim (clip name, e.g. walk|run|idle|cheer), anim_speed, anim_offset s, anim_blend s, anim_loop,
//                          h (height m, default = real size) | size (largest side m), colors: palette|keep|<color>, color}
//                          — keys may switch anim at any u ({u, anim}); 400+ models: food, furniture, kitchen, nature,
//                          buildings, street, vehicles, tech, space, people with 76 animations (knight, mage, rogue…)
//   hybrid 2D ↔ 3D:
//     card2d{draw: icon|"rig:<species>"|"text", text, look: flat|pixel16|sprite8|halftone|comic|cutout|silhouette,
//            w, h, thickness, cut_edge, billboard, two_sided, action, expr} (2D dynamic CanvasTexture in 3D space)
//     multiplane{layers:[{draw, z, x, y, w, h, thickness, look}]} (multi-layer paper cutout with real parallax & shadows)
//     overlay2d[]: [{text, icon, of:"propId", offset:[dx,dy], x, y, u0, u1, z:"front"|"back", color, bg, arrow}]
//     do[]: [{u|t|f, verb, dur, args, stagger}] on ANY prop — runs shared `lib/motion` verbs (pop, drop_bounce, squash,
//           heartbeat, breathe, float, wag, fly_off…) composed onto the prop's pose.
//   colors: white grey water accent accent_hi danger iron metal glass_line chalk board label dial orange (style palette)
//   expr:   neutral shock grin worried stern excited smug · arms: hang hip wave up point hold shrug cheer think present
//   keys:  [{t (s) | u (0..1 of the shot — preferred, shots are re-timed to the voice), at, rot, scale, value, hot, heat,
//            tilt, pose, text, visible, opacity, expr, armL, armR, ease: smooth|easeOut|easeIn|back|anticip|linear|spring
//            |bounceOut|elastic|expoOut|circOut|sine|backIn|steps}]
// fx[]:    [{kind: steam|smoke|sparks|burst|splash|bubbles|shockwave|fire|dust_motes|strands|air_jet|debris|drip,
//           at:[x,y,z], of:"propId", u:[u0,u1], start_at, end_at, r, n, color, detail, seed, dir, size, spread, once}]
// VÒNG 28 — PBR + Hero + Light Rigs + Macro Optics + Instanced Physics:
//   props[].detail: far|mid|macro · props[].material: rubber_new|rubber_worn|rubber_hair|asphalt_wet|steel_brushed|chrome
//                   |plastic_matte|glass|ice|water|skin|fabric|paper|muscle_tissue|bone_ivory
//   hero types: tire · bolt · coin · phone{screen_color, screen_gain, value} · bulb · ice_cube · water_drop · muscle_fiber · bone_section
//               · finger{wrinkle, xray, gap, bubble 0..1 keyable, neighbors, skin} (ngón tay macro dựng đứng, đệm hướng máy)
//               · subpixel_grid{cols, rows, pitch, r, g, b 0..1 keyable} (lưới điểm ảnh RGB phát sáng)
//               · food_block{size, shell_in, heat, conduct 0..1 keyable, crust_heat} (khối thức ăn cắt đôi, mặt cắt đọc nhiệt)
//   light_rig: three_point|rim_macro|product_soft|practical_night|silhouette · light_sweep: {u:[u0,u1], color, width, intensity}
//   void_ok: bool · idle: bool · explode: {of, axis: x|y|z, u:[u0,u1], spread, hold, stagger_sec, reassemble, labels:[{text,part,color}]}
//   camera (dict hoặc key): {move: push_in|pull_out|orbit_slow|crane_down|rack|macro_slide, of, lens (mm), aperture (f-stop), focus, dolly_zoom}
//   focus_pull[]: [{u|at, focus, ease}] · body.count (≤ 200 instanced rigid bodies, spread, r, seed)
// frame.dive: {of: propId, part: head|eye|brain|top|chest|heart|belly|center|thigh|feet, u (start 0.05..0.95, default 0.62),
//           dist m, fov} — the auto camera DIVES into that part from u to the end (pair with the next shot's
//           transition_in "zoom_through" for a seamless "fly into the head/eye/chest" cut). Ignored with explicit camera[].
// camera[]: [{t|u, pos, look, fov, roll, ease, path}] — LEAVE EMPTY to auto-frame every prop for 9:16 (safe margin,
//           slow push-in + small orbit, never static). frame: {elev deg, azim deg, margin 1.15, push 0.08, orbit 6,
//           headroom 0.16, footroom 0.28 = bottom Zone C kept empty for auto-captions}. Backdrop props → "frame": false
// kicks[]: [{t|u, a≈0.07}] 7-frame impact shake · cues[]: [{t|u, sfx}] · flash[]: [{t|u, frames}] · dof: {focus, cinf}
// VÒNG 25 — "Measured Cinema" (engines/three/cinema.js):
//   set: "apartment_night" (chung cư 10 tầng, ban công bay 1·3, phòng khám tầng trệt nhà bên phải, phố ướt, đèn natri)
//        set_opts {floors, bays, bay_w, lit, balcony_bays, clinic_bay, clinic_text, lamps:[x], trees:[x], rain:{box,n},
//        opposite: false (bỏ dãy nhà đối diện sau lưng máy — góc lùi xa nhìn trọn mặt tiền)}.
//        Mặt tiền tại z = 0 hướng +z; tầng k có sàn y = 0 (k=1) | 4.2 + (k-2)·3.0; bay b ở x = (b + 0.5 − bays/2)·bay_w.
//      | "rain_street" (phố mưa + tầng mây ở set_opts.cloud_y, mặc định 160 m)
//   props: feline{righting 0..1, twist_front, twist_rear, bend, tuck_front, tuck_rear, reach, spread, flex, tail, head_turn,
//          ears_back, crouch} (mèo tỉ lệ thật; aliases cat3d) · hailstone{r, layers, grow 0..1, cut 0..1 (mở múi thấy lớp)}
//          · raindrop{r (m hiển thị), d (mm), bag 0..1, burst 0..1,
//          shape: tear|sphere} · hand{curl, skin, sleeve} · lightlabel{of, anchor, offset, lines:[txt|[txt,color]], size, reveal,
//          side: auto|left|right|up (up = chữ canh giữa thẳng trên vật, dây dọc — hai vật cạnh nhau)}
//          · ruler{from, to, ticks, labels{i: txt}, side, size, reveal} · band{x:[x0,x1], y:[y0,y1], z, color}
//          · arc{points, dash, width, color, reveal}
//   mọi prop: on: "<scale id>.left|right" | {scale, pan, lift} (vật NẰM trên đĩa cân, theo tilt; bỏ qua at) ·
//          truth: "myth"|"hypothesis"|"disputed" (chất liệu ma, A1) · marey: {n, step (frame), from (u), opacity} (A3)
//            · fall: {u|t, v_t m/s, g, floor, sfx} (rơi có lực cản giải tích từ khoá đó; tiếp đất tự sinh cue + kick)
//   camera key: {u, pos, look} | {u, follow: id, offset, look_offset, lag} | {u, orbit: {of, r, az, el, look_offset}}
//               | {u, pos, look_at: id} — trộn được, nội suy giữa các key theo ease. dof: {of: id, cinf} = tự lấy nét.
//   flight: [{shot, u, look | of (+ index), look_offset, dist, elev, azim, lens|fov}] — thay camera: một cú máy lướt liền (flight_camera.js)
//   time: [{u, rate}] — đồng hồ câu chuyện (rate 0 = đứng hình, máy vẫn chạy = bullet-time). Khoá u của PROP tính theo
//         thời gian thật trên màn hình rồi đổi qua đồng hồ câu chuyện (đừng đặt khoá prop bên trong đoạn đứng hình).
//   clock: {offset, total, shots: {sid: [start, n]}} — do tool đặt cho shot thuộc một take (storyboard.takes): mọi u/t
//          tính trên CẢ take, key có thể ghi {shot: "C03", u} → các shot render riêng nhưng nối khít (một cú máy).
//   twin: {a: [ids], b: [ids], seam: [{u, x 0..1}] | x, line} — A7: cùng thế giới, nửa phải đường nối thấy nhóm b.
// sfx: whoosh pop hit boom impact thud tick click riser ding thunk rumble crash scrape ting sting creak snap splash
//      sizzle bubbles glitch sparkle heartbeat
// PHYSICS (optional, real rigid bodies — Rapier, deterministic): drops, bounces, throws, collisions, toppling stacks look
//   real, and every impact auto-adds its SFX cue + camera kick (+ fx puff) on the exact contact frame. Add "body" to a prop:
//   body: {kind: dynamic (default) | fixed (static collider) | kinematic (follows its keys, shoves dynamic props),
//          material: plastic|rubber|wood|metal|stone|glass|ice|foam|paper|feather (sets density, bounce, friction, air drag),
//          shape: auto|ball|box|cylinder|capsule|hull|mesh (auto = from the prop's own 3D shape; mesh = concave, fixed only),
//          mass kg, bounce 0..1, friction, drag (terminal speed ≈ 9.81/drag m/s), v:[m/s] launch velocity, spin:[deg/s],
//          release: u (follows its keys until then, then flies on with the key velocity = throw/drop),
//          hit_u: u (auto-times the release so its FIRST impact lands exactly there — put it on the VO keyword),
//          push: [{u, v:[m/s]}], sfx: name|false, fx: burst|smoke|splash|sparks|shockwave (puff at its impacts)}
//   physics: {gravity -9.81 (moon -1.62, 0 = space), floor true, slowmo: [{u:[u0,u1], rate 0.25}], settle s, fx, sfx, kicks}
//   After release a dynamic prop ignores its at/rot keys (value/hot/visible/scale keys still apply). Origins: box/cylinder/
//   cone sit on y (bottom centre), ball/sphere/bowling are centred → a stack of 0.2 m boxes uses y = 0, 0.2, 0.4…
// PHẦN M — look minimal-studio: `floor_theme`, `spotlight`, traffic_ring và lớp số liệu (trajectory, angle_arc, dimension,
//   arrow_thin, aperture_ring, label_chip, name_chip, focus_ring, run_trail): cú pháp ở prompts/reference/three_stage.md.
import * as CIN from '../cinema.js';
import * as HYBRID from '../hybrid.js';
import * as CR from '../creatures.js';
import * as MODELS from '../models.js';
import * as CM from '../camera_moves.js';
import { operator } from '../cinematography.js';
import { flightAt } from '../flight_camera.js';
import { makeRecipeProp } from '../recipe.js';
import { makeBodyProp } from '../anatomy.js';
import { makeInvisibleFxProp, buildShellDustMotes, buildRealForegroundProp } from './stage_env.js';
import { ICONS, iconFor } from '../../html/icons.js';
import { attachDecals } from '../decals.js';
import { attachReveals } from '../reveals.js';
import { buildLocation } from '../locations.js';
import { getMaterial } from '../materials.js';
import { simulate } from '../physics.js';
import { applyPropActions } from '../prop_actions.js';
import { buildLightRig } from '../lightrigs.js';
import { isDataviz, makeSpotlight } from '../dataviz.js';
import { buildMinimalStudio } from '../minimal_studio.js';
import { buildEnv } from '../env/index.js';
import { motes } from '../props/soul.js';
import { buildInsideBackdrop, estimatePropSizeM, isInsideShotSpec } from './stage/inside.js';
import { buildActors } from './stage/actors.js';
import { buildSet } from './stage/set.js';
import { makeLabelPlacer } from './stage/overlay.js';
import { buildReveals } from './stage/reveal.js';
import { planCamera } from './stage/camera.js';
export { isInsideShotSpec, estimatePropSizeM, buildInsideBackdrop } from './stage/inside.js';

export function build(ctx, params) {
  const { THREE, MO, PROPS, CAST } = ctx;
  const N = ctx.N, FPS = ctx.fps || 30;
  const P = { set: 'black', props: [], fx: [], kicks: [], cues: [], flash: [], frame: {}, ...params };
  const pal = ctx.job.cast_palette || {};
  // VIỆC 3 (cờ place_layers, mặc định tắt): không để shot 3D trôi trên nền đen trống — luôn có nơi chốn 3 lớp
  const PLACE_LAYERS = Boolean(P.place_layers);
  const VISUAL_FIX_A = Boolean(P.visual_fix_a || (ctx.job && ctx.job.visual_fix_a));
  const BODY_BRIGHT = Boolean(P.body_bright || (ctx.job && ctx.job.body_bright));
  const IS_INSIDE_SHOT = (VISUAL_FIX_A || BODY_BRIGHT) && isInsideShotSpec(P);
  const OUTDOOR_DAY_SETS = new Set(['track', 'stadium', 'meadow', 'street', 'rain_street', 'diorama']);
  const FACE_REACT = Boolean(P.face_react);
  if (FACE_REACT && Array.isArray(P.props)) {
    const validExprs = new Set(['shock', 'angry', 'sleepy', 'happy', 'sad', 'neutral']);
    for (const pr of P.props) {
      if (pr && pr.type === 'card2d') {
        pr.face_zoom = true;
        pr.view = 'front';
        pr.billboard = true;
        if (!pr.expr || !validExprs.has(pr.expr)) pr.expr = 'shock';
        pr.thickness = Math.max(Number(pr.thickness || 0), 0.025);
        pr.look = pr.look || 'cutout';
        pr.cut_edge = pr.cut_edge !== false;
        pr.w = Math.max(Number(pr.w || 0.9), 1.15);
        pr.h = Math.max(Number(pr.h || 1.2), 1.35);
      }
    }
    if (!P.camera || (Array.isArray(P.camera) && !P.camera.length)) {
      const target = P.props.find((pr) => pr && pr.type === 'card2d');
      const at = (target && Array.isArray(target.at)) ? target.at : [0, 0, 0];
      const ty = (at[1] || 0) + ((target && target.h) || 1.35) * 0.56;
      P.camera = [
        { u: 0.0, pos: [at[0], ty, (at[2] || 0) + 1.12], look: [at[0], ty, at[2] || 0], fov: 36 },
        { u: 1.0, pos: [at[0], ty + 0.02, (at[2] || 0) + 0.96], look: [at[0], ty, at[2] || 0], fov: 34 },
      ];
    }
  }
  let useInsideBackdrop = false;
  if (PLACE_LAYERS && (!P.set || P.set === 'black')) {
    if (IS_INSIDE_SHOT) {
      P.set = 'black';
      useInsideBackdrop = true;
    } else {
      const reqPlace = String(P.place || '').trim();
      const validSets = new Set([...(PROPS.SETS || []), ...Object.keys(CIN.SET_BUILDERS)]);
      validSets.delete('black');
      if (reqPlace && validSets.has(reqPlace)) {
        P.set = reqPlace;
      } else if (VISUAL_FIX_A) {
        const realSizes = (ctx.job && ctx.job.real_sizes) || {};
        const NON_SIZE_TYPES = new Set(['lightlabel', 'ruler', 'arc', 'band', 'sign', 'text', 'glow', 'fx', 'vector']);
        const hasSmallHero = (P.props || []).some((pr) => {
          if (!pr || NON_SIZE_TYPES.has(pr.type) || pr.frame === false) return false;
          if (pr.detail === 'macro') return true;
          const sz = estimatePropSizeM(pr, realSizes);
          return sz !== null && sz < 0.4;
        });
        P.set = hasSmallHero ? 'tabletop' : 'apartment_night';
      } else {
        const hasSmallHero = (P.props || []).some((pr) => pr && (pr.detail === 'macro' || ['bulb', 'tire', 'coin', 'bolt', 'phone', 'water_drop', 'ice_cube', 'bone_section', 'muscle_fiber', 'heart', 'brain', 'glass', 'beaker', 'flask', 'thermometer'].includes(pr.type)));
        P.set = hasSmallHero ? 'tabletop' : 'apartment_night';
      }
    }
  } else if (IS_INSIDE_SHOT && (!P.set || P.set === 'black')) {
    useInsideBackdrop = true;
  }
  // ---- vòng 25: take (một cú máy qua nhiều shot) + đồng hồ câu chuyện (time_remap)
  const TAKE = P.clock && P.clock.total ? P.clock : null;
  const NT = TAKE ? Math.max(1, Math.round(TAKE.total)) : N, OFF = TAKE ? Math.round(TAKE.offset || 0) : 0;
  const realF = (k) => {                                   // frame THẬT (toàn take) của một khoá
    if (k.shot && TAKE && TAKE.shots && TAKE.shots[k.shot]) { const [s0, n] = TAKE.shots[k.shot]; return s0 + (k.u ?? 0) * Math.max(0, n - 1); }
    return k.u !== undefined ? k.u * (NT - 1) : (k.t ?? 0) * FPS;
  };
  const TK = (P.time || []).map((k) => ({ f: realF(k), rate: Math.max(0, k.rate ?? 1) })).sort((a, b) => a.f - b.f);
  const rateAt = (F) => {
    if (F <= TK[0].f) return TK[0].rate;
    for (let i = 0; i < TK.length - 1; i++) { const a = TK[i], b = TK[i + 1]; if (F <= b.f) return a.rate + (b.rate - a.rate) * (F - a.f) / Math.max(1e-6, b.f - a.f); }
    return TK[TK.length - 1].rate;
  };
  const STab = new Float64Array(NT + 1);
  if (TK.length) for (let F = 1; F <= NT; F++) STab[F] = STab[F - 1] + rateAt(F - 0.5);
  const S = (F) => { if (!TK.length) return F; const c = Math.max(0, Math.min(NT, F)), i = Math.floor(c); return i >= NT ? STab[NT] : STab[i] + (STab[i + 1] - STab[i]) * (c - i); };
  const SInv = (sf) => { if (!TK.length) return sf; let lo = 0, hi = NT; for (let k = 0; k < 40; k++) { const m = (lo + hi) / 2; if (S(m) < sf) lo = m; else hi = m; } return hi; };
  const NS = TK.length ? Math.ceil(S(NT - 1)) + 1 : NT;    // số frame câu chuyện
  const fOf = (k) => S(realF(k));                          // khoá prop/vật lý/fx → frame câu chuyện
  const locPresets = (ctx.job && ctx.job.location_presets && ctx.job.location_presets.presets) || {};
  const isLocSpec = Boolean(P.location_spec && typeof P.location_spec === 'object');
  const isDataPreset = Boolean(P.set && locPresets[P.set] && !CIN.SET_BUILDERS[P.set] && !(PROPS.SETS || []).includes(P.set));
  const isCinSet = Boolean(CIN.SET_BUILDERS[P.set]);
  const isUnknownManifestSet = Boolean(ctx.job && ctx.job.scene_manifest && P.set && !isCinSet && !isDataPreset && !(PROPS.SETS || []).includes(P.set));
  if (!isLocSpec && !isDataPreset && !isUnknownManifestSet && PROPS.SETS && !PROPS.SETS.includes(P.set) && !isCinSet) {
    throw new Error(`stage: set '${P.set}' không có (có: ${PROPS.SETS.concat(Object.keys(CIN.SET_BUILDERS)).join(', ')})`);
  }
  const SO = P.set_opts || {};
  const BASE = (isCinSet || isLocSpec || isDataPreset || isUnknownManifestSet) ? 0 : PROPS.setBase ? PROPS.setBase(P.set, SO) : P.set === 'lab' ? 0.92 : 0;
  const CAM_MIN_Y = P.camera_min_y ?? ((isCinSet || isLocSpec || isDataPreset || isUnknownManifestSet) ? 0.3 : null);     // bối cảnh điện ảnh có mặt đất y = 0
  if (P.set === 'lab') PROPS.bench(ctx, { w: 3.4, d: 1.2, top: 0.92 });

  const deg = (v) => (v || 0) * Math.PI / 180;
  // Bảng `type` → hàm dựng prop, rồi dựng mọi prop của shot (stage/actors.js)
  const { items } = buildActors({ PROPS, ctx, THREE, FPS, BASE, P, IS_INSIDE_SHOT, fOf, realF });
  const byIdItem = Object.fromEntries(items.map((it) => [it.id, it]));
  // PHẦN E2: decal lan dần (bẩn/bỏng/ướt/cắt/viêm) — chỉ khi job có khối chất liệu sống (cờ living_materials)
  const DECALS = Array.isArray(P.decals) && P.decals.length && ctx.job && ctx.job.materials3d_living
    ? attachDecals(ctx, P.decals, byIdItem, { fOf, NS, ease: (n) => MO.M && MO.M[n] }) : null;
  // E5: nhìn xuyên / cắt mở / zoom micro ngay tại chỗ — chỉ khi job có bảng reveals_cfg (adapter nhúng khi shot dùng reveals[])
  const REVEALS = Array.isArray(P.reveals) && P.reveals.length && ctx.job && ctx.job.reveals_cfg
    ? attachReveals(ctx, P.reveals, {
      byIdItem, items, fOf, camAtF: (Fx) => camAt(Fx), ease: (n) => MO.M && MO.M[n], cfg: ctx.job.reveals_cfg,
      kits: ctx.job.micro_kits || {},
      matOf: (name, color) => {
        const base = name && ctx.pbr ? ctx.pbr(name, color ? { color } : {}) : null;
        const m = base ? base.clone() : new THREE.MeshStandardMaterial({ color: color || '#cccccc', roughness: 0.55 });
        if (color && m.color) m.color.set(color);
        return m;
      },
    }) : null;

  const lerpV = (a, b, t) => (Array.isArray(a) ? a.map((v, i) => MO.lerp(v, Array.isArray(b) ? b[i] : b, t)) : MO.lerp(a, b, t));
  // giá trị của thuộc tính tại frame f: nội suy giữa 2 key gần nhất CÓ thuộc tính đó (số/vector); chuỗi đổi bậc
  const valueAt = (keys, prop, f, fld = 'f') => {
    const ks = keys.filter((k) => k[prop] !== undefined).map((k) => (fld === 'f' ? k : { ...k, f: k[fld] }));
    if (!ks.length) return undefined;
    if (f <= ks[0].f) {                                   // nhiều khoá cùng frame đầu (khoá gốc của prop + khoá u:0 của
      let j = 0;                                          // kịch bản) → khoá viết SAU thắng: {u:0, visible:false} ẩn thật
      while (j + 1 < ks.length && ks[j + 1].f === ks[0].f) j++;   // từ frame 0, không loé 1 frame
      return ks[j][prop];
    }
    for (let i = 0; i < ks.length - 1; i++) {
      const a = ks[i], b = ks[i + 1];
      if (f <= b.f) {
        if (typeof a[prop] === 'string' || typeof a[prop] === 'boolean') return f < b.f ? a[prop] : b[prop];
        const e = MO.M[b.ease || 'smooth'] || MO.M.smooth;
        const t = b.ease === 'spring' ? MO.M.spring((f - a.f) / FPS) : e((f - a.f) / Math.max(1e-6, b.f - a.f));
        const sa = typeof a[prop] === 'number' && Array.isArray(b[prop]) ? [a[prop], a[prop], a[prop]] : a[prop];
        return lerpV(sa, b[prop], t);
      }
    }
    return ks[ks.length - 1][prop];
  };
  // Vòng 2 tuần 27 (story_film, S3): `travel` = di chuyển thật trong không gian (reviewer: "người chạy tại chỗ",
  // "cưỡi ngựa mà không chạy tiến tới"). travel: số m/s (hướng +x) | {speed, dir: [x, z], from_u, to_u, anchor: mid|start}.
  // Mặc định `anchor: mid` — nhân vật đi QUA vị trí đã khai ở giữa shot, nên bố cục cũ vẫn đúng ở u = 0.5.
  const travelOf = (it) => {
    if (it.travelC !== undefined) return it.travelC;
    const tv = it.p.travel;
    const spd = typeof tv === 'number' ? tv : Number(tv && (tv.speed ?? tv.mps) || 0);
    if (!tv || !(Math.abs(spd) > 1e-6)) return (it.travelC = null);
    const d = (tv && Array.isArray(tv.dir)) ? tv.dir : [1, 0];
    const dl = Math.hypot(d[0], d[d.length > 2 ? 2 : 1]) || 1;
    const dir = [d[0] / dl, d.length > 2 ? d[2] / dl : d[1] / dl];
    const f0 = Math.round(Number(tv.from_u ?? 0) * (N - 1)), f1 = Math.round(Number(tv.to_u ?? 1) * (N - 1));
    const total = spd * Math.max(0, f1 - f0) / FPS;
    const start = (tv.anchor === 'start') ? 0 : -total / 2;
    return (it.travelC = { spd, dir, f0, f1, start });
  };
  const travelAt = (it, f) => {
    const tc = travelOf(it);
    if (!tc) return null;
    const ff = Math.max(tc.f0, Math.min(tc.f1, f));
    const s = tc.start + tc.spd * (ff - tc.f0) / FPS;
    return [tc.dir[0] * s, tc.dir[1] * s];
  };
  const pose = (it, f) => {
    const at = valueAt(it.keys, 'at', f), rot = valueAt(it.keys, 'rot', f), sc = valueAt(it.keys, 'scale', f);
    const vis = valueAt(it.keys, 'visible', f);
    const tv = it.p.travel ? travelAt(it, f) : null;
    const x = tv ? at[0] + tv[0] : at[0], z = tv ? at[2] + tv[1] : at[2];
    return { at: [x, at[1] + BASE, z], rot, sc: Array.isArray(sc) ? sc : [sc, sc, sc], vis: vis !== false };
  };
  // nhân vật: bảng pha/tốc độ/hướng/dáng tính MỘT LẦN từ keyframe (hàm thuần theo frame, worker nào cũng như nhau)
  items.forEach((it) => {
    if (it.o.bind) it.o.bind(it.keys, (f) => pose(it, f));
    it.ghosts.forEach((gh) => { if (gh.o.bind) gh.o.bind(it.keys, (f) => pose(it, f)); });
  });
  // ---- rơi có lực cản (giải tích, cinema.js fallDist): từ khoá `fall` y giảm theo (v_t²/g)·ln cosh(g·t/v_t) tới `floor`
  const fallOf = (it) => {
    if (it.fallC !== undefined) return it.fallC;
    const fl = it.p.fall;
    if (!fl) return (it.fallC = null);
    const f0 = fOf(fl), vt = fl.v_t ?? fl.vt ?? Infinity, g = fl.g ?? 9.81, y0 = pose(it, f0).at[1], floor = (fl.floor ?? 0) + BASE;
    const tLand = CIN.fallTime(Math.max(0, y0 - floor), vt, g);
    return (it.fallC = { f0, vt, g, y0, floor, fLand: f0 + tLand * FPS, vLand: CIN.fallSpeed(tLand, vt, g), sfx: fl.sfx, kick: fl.kick });
  };
  // vòng 26: sinh vật rơi KHÔNG chớp trắng lúc chạm đất (đọc thành va đập bạo lực — luật kênh); vật vô tri vẫn được
  const LIVING = new Set(['feline', 'mannequin', 'runner3d', 'lifter3d', 'hand']);
  const it_flash = (fc) => items.some((it) => it.fallC === fc && it.p.fall && it.p.fall.flash && !it.o.creature && !LIVING.has(it.p.type));
  const fallY = (it, f) => {
    const fc = fallOf(it); if (!fc || f <= fc.f0) return null;
    return Math.max(fc.floor, fc.y0 - CIN.fallDist((f - fc.f0) / FPS, fc.vt, fc.g));
  };

  const _nb = new THREE.Box3(), _lb = new THREE.Box3(), _lv = new THREE.Vector3();
  const boxNoFx = (root, out) => {
    out.makeEmpty();
    root.traverse((o) => {
      if (!o.visible || (o.userData && o.userData.noFrame)) return;
      if (o.isInstancedMesh && o.count > 0 && typeof o.computeBoundingBox === 'function') {
        o.computeBoundingBox();
        if (o.boundingBox && !o.boundingBox.isEmpty()) {
          _nb.copy(o.boundingBox).applyMatrix4(o.matrixWorld);
          out.union(_nb);
        }
      } else if (o.isMesh && o.geometry) {
        if (!o.geometry.boundingBox) o.geometry.computeBoundingBox();
        _nb.copy(o.geometry.boundingBox).applyMatrix4(o.matrixWorld);
        out.union(_nb);
      }
    });
    return out;
  };

  // Dựng bối cảnh, nền trong cơ thể, tiền cảnh và ánh sáng ban ngày (stage/set.js)
  const _buildSet = buildSet({ isLocSpec, ctx, P, SO, isDataPreset, isUnknownManifestSet, isCinSet, PROPS, THREE, N, items, pose, boxNoFx,
    useInsideBackdrop, PLACE_LAYERS, IS_INSIDE_SHOT, BASE, BODY_BRIGHT, OUTDOOR_DAY_SETS });
  const { SET, brightBgColor, brightFogColor, brightDayLight } = _buildSet;
  let { placeFg } = _buildSet;
  // PHẦN M1: look tối giản → sàn tan dần + quầng sau lưng vật chính, thay cho mọi bối cảnh
  // D-041: `env` = phông cảnh thật quanh sa bàn (bảo tàng, phòng tập, công viên…) → thay sàn tan và quầng
  const ENV = P.env ? buildEnv(ctx, P, { dur: NT / FPS, base: BASE }) : null;
  const MOTES = ENV && ENV.motes ? motes(ctx, ENV.motes) : null;                 // D-048: bụi/phấn hoa trong nắng
  const STUDIO = ctx.look3d && ctx.look3d.studio && !ENV ? buildMinimalStudio(ctx, P, BASE) : null;
  const SPOT = makeSpotlight(ctx, P, items, fOf);

  // ---- bóng tròn dưới vật (blob — máy thời 90 không có shadow map): look retro90/psx bật sẵn, params.blob ghi đè
  const blobK = P.blob === false ? 0 : (typeof P.blob === 'number' ? P.blob : (ctx.look3d && ctx.look3d.blob) || 0);
  const kdir = ((ctx.job.world || {}).lights || {}).key_dir || [-0.5, 1, 0.8];
  const kxz = [-kdir[0], -kdir[2]].map((v) => v / Math.max(1e-3, Math.hypot(kdir[0], kdir[2])));   // bóng lệch ra sau đèn key
  if (blobK > 0 && ctx.P && ctx.P.blob && typeof document !== 'undefined') {
    const bt = ctx.P.tex(ctx.P.blob(64));
    items.forEach((it) => {
      if (!it.o.g || it.p.frame === false || it.p.blob === false || it.o.dataviz || it.o.noBlob) return;
      const m = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: bt, transparent: true, depthWrite: false, opacity: blobK,
        polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }));
      m.rotation.x = -Math.PI / 2; m.renderOrder = 1; m.castShadow = false; m.receiveShadow = false; m.userData.ndSkip = true;
      ctx.world.add(m); it.blob = m;
    });
  }
  const blobBox = new THREE.Box3();
  const placeBlob = (it) => {
    const b = it.blob, g = it.o.g;
    if (!g.visible) { b.visible = false; return; }
    g.updateMatrixWorld(true); boxNoFx(g, blobBox);
    if (blobBox.isEmpty()) { b.visible = false; return; }
    const hgt = Math.max(0.05, blobBox.max.y - blobBox.min.y), lift = Math.max(0, blobBox.min.y - BASE);
    const k = Math.max(0, 1 - lift / (hgt * 1.5 + 0.3));
    b.visible = k > 0.02; b.material.opacity = blobK * k;
    const off = Math.min(hgt, 1.2) * 0.12 + lift * 0.3;
    b.position.set((blobBox.min.x + blobBox.max.x) / 2 + kxz[0] * off, BASE + 0.004, (blobBox.min.z + blobBox.max.z) / 2 + kxz[1] * off);
    const s = 1.45 * (0.6 + 0.4 * k);
    b.scale.set(Math.max(0.05, blobBox.max.x - blobBox.min.x) * s, Math.max(0.05, blobBox.max.z - blobBox.min.z) * s, 1);
  };

  // ---- vật lý (Rapier, engines/three/physics.js): mô phỏng MỘT LẦN ở đây → quỹ đạo từng frame; frame(f) chỉ đọc lại
  const instPhysProps = [];
  for (const it of items) {
    if (it.p.body && typeof it.p.body === 'object' && Number(it.p.body.count) > 1 && it.o.g) {
      const cnt = Math.min(200, Math.max(2, Math.round(Number(it.p.body.count))));
      const r0 = Math.max(0.008, Number(it.p.body.r ?? 0.035));
      const shape = it.p.body.shape || 'box';
      const geo = shape === 'ball' ? new THREE.SphereGeometry(r0, 12, 10)
        : shape === 'cylinder' ? new THREE.CylinderGeometry(r0 * 0.8, r0 * 0.8, r0 * 2, 10)
          : new THREE.BoxGeometry(r0 * 2, r0 * 1.7, r0 * 2);
      const mat = it.p.material ? getMaterial(ctx, it.p.material, { color: it.p.color }) : ctx.toon(it.p.color || 'accent');
      const im = new THREE.InstancedMesh(geo, mat, cnt);
      im.castShadow = true; im.receiveShadow = true; im.frustumCulled = false;
      it.o.g.clear();
      it.o.g.add(im);
      it.o.instMesh = im;
      const p0 = pose(it, 0);
      instPhysProps.push({ id: it.id, mesh: im, count: cnt, body: it.p.body, origin: p0.at });
    }
  }
  const instIds = new Set(instPhysProps.map((x) => x.id));
  const physOn = Boolean(P.physics) || items.some((it) => it.p.body);
  let phys = null;
  if (physOn) {
    if (!ctx.RAPIER) throw new Error('stage: physics/body cần Rapier — main.js nạp vendor/rapier khi params có physics hoặc body');
    const cards = items.filter((it) => it.p.body && !it.o.g).map((it) => it.id);
    if (cards.length) throw new Error(`stage: body không dùng được cho nhân vật card 2D (${cards.join(', ')}) — dùng mannequin`);
    phys = simulate(ctx.RAPIER, THREE, { N: NS, fps: FPS, set: P.set, base: BASE, fOf, opts: P.physics || {}, table: SET && SET.table,
      bodies: items.filter((it) => it.p.body && !instIds.has(it.id)).map((it) => ({ id: it.id, p: it.p, g: it.o.g, pose: (f) => pose(it, f) })),
      instanced: instPhysProps });
  }
  const tracks = phys ? phys.tracks : {};
  const instTracks = phys && phys.instTracks ? phys.instTracks : {};
  const _instDum = new THREE.Object3D();

  // ---- hệ hạt / FX 3D cấp cảnh (P.fx[]) + hạt lúc va chạm do vật lý sinh (toạ độ thế giới, một đợt)
  const fxItems = (P.fx || []).map((fx) => {
    const kind = fx.kind || fx.type || fx.k || 'steam';
    const inst = PROPS.fx3d(ctx, {
      kind, r: fx.r ?? 0.45, color: fx.color, n: fx.n ?? 12, once: Boolean(fx.once),
      detail: fx.detail || 'mid', seed: fx.seed ?? 1, dir: fx.dir, size: fx.size, spread: fx.spread,
    });
    const u0 = fx.start_at !== undefined ? fx.start_at : (fx.at !== undefined && typeof fx.at === 'number' ? fx.at : (fx.u ? fx.u[0] : 0));
    const u1 = fx.end_at !== undefined ? fx.end_at : (fx.u ? fx.u[1] : 1);
    const a = fOf({ u: u0, shot: fx.shot }), b = fOf({ u: u1, shot: fx.shot });
    return { fx, inst, f0: a, f1: Math.max(a + 1, b) };
  }).concat((phys ? phys.fx : []).map((h) => ({
    fx: { kind: h.kind, world: true, at: h.at },
    inst: PROPS.fx3d(ctx, { kind: h.kind, r: h.r, color: h.color, n: 14, once: true }), f0: h.f0, f1: h.f1,
  })));

  // vòng 29 (chủ kênh: "bóng đèn treo lơ lửng dưới đĩa cân, đồng hồ cát bị đòn xuyên qua"): vật đặt LÊN đĩa cân —
  // `on: "bal.left"` | {scale: "bal", pan: "left|right", lift} → mỗi frame vị trí = mặt đĩa (theo tilt của cân) + nửa
  // chiều cao đáy vật; `at` của vật bị bỏ qua (chỉ còn rot/scale/kênh riêng). Không còn toạ độ tay lệch khỏi đĩa.
  const onSpec = (p) => {
    const o = p.on; if (!o) return null;
    if (typeof o === 'string') { const [id, pan] = o.split('.'); return { id, pan: pan || 'left', lift: 0 }; }
    return { id: o.scale || o.id, pan: o.pan || 'left', lift: o.lift || 0 };
  };
  const _onV = new THREE.Vector3();
  const onBottom = (it) => {                                  // khoảng từ gốc vật tới đáy hộp bao (toạ độ cục bộ, scale 1)
    if (it.onB !== undefined) return it.onB;
    const g = it.o.g; if (!g) return (it.onB = 0);
    const [pp, pr, pq, psc] = [g.position.clone(), g.rotation.clone(), g.quaternion.clone(), g.scale.clone()];
    g.position.set(0, 0, 0); g.rotation.set(0, 0, 0); g.scale.set(1, 1, 1); g.updateMatrixWorld(true);
    boxNoFx(g, _lb); it.onB = _lb.isEmpty() ? 0 : -_lb.min.y;
    g.position.copy(pp); g.quaternion.copy(pq); g.rotation.copy(pr); g.scale.copy(psc); g.updateMatrixWorld(true);
    return it.onB;
  };
  const onPos = (it, f) => {
    const sp = onSpec(it.p); const si = sp && byIdItem[sp.id];
    if (!si || !si.o.scaleObj) return null;
    const q = pose(si, f), g = si.o.g;
    g.position.set(...q.at); g.rotation.set(deg(q.rot[0]), deg(q.rot[1]), deg(q.rot[2])); g.scale.set(...q.sc); g.updateMatrixWorld(true);
    si.o.scaleObj.setTilt(valueAt(si.keys, 'tilt', f) ?? si.p.tilt ?? 0);
    _onV.set(...si.o.scaleObj.panTop(sp.pan === 'right' ? 1 : 0)); g.localToWorld(_onV);
    const sy = pose(it, f).sc[1] ?? 1;
    return [_onV.x, _onV.y + onBottom(it) * sy + sp.lift, _onV.z];
  };
  items.forEach((it) => {
    const sp = onSpec(it.p); if (!sp) return;
    const si = byIdItem[sp.id];
    if (!si || si.p.type !== 'scale') throw new Error(`stage: prop "${it.id}" on: "${sp.id}" — không có prop scale tên đó`);
    if (!['left', 'right'].includes(sp.pan)) throw new Error(`stage: prop "${it.id}" on.pan phải là left|right`);
  });

  /** Vị trí thật của prop ở frame câu chuyện f (khoá + vật lý + rơi giải tích) — camera bám, nhãn neo, tiêu điểm DOF. */
  const posOf = (it, f) => {
    if (it.p.on) { const op = onPos(it, f); if (op) return op; }
    const ps = pose(it, f), tr = tracks[it.id];
    if (tr) { const j = Math.max(0, Math.min(NS - 1, Math.round(f))) * 7; return [tr[j], tr[j + 1], tr[j + 2]]; }
    const fy = fallY(it, f);
    return fy === null ? ps.at : [ps.at[0], fy, ps.at[2]];
  };
  // Đặt nhãn, vector, thước theo vật neo (stage/overlay.js)
  const { placeLabel } = makeLabelPlacer({ byIdItem, posOf, valueAt, BASE, fallOf, FPS, TK, ctx, boxNoFx, _lb, _lv, P });
  const PRESENT = new Set(['reveal', 'opacity']);
  const _vb = new THREE.Box3();
  const boxOf = (it) => { if (!it.o.g) return null; it.o.g.updateMatrixWorld(true); boxNoFx(it.o.g, _vb); return _vb.isEmpty() ? null : _vb; };
  const apply = (f, env = {}) => {
    const actors = [], byId = {}, labels = [], viz = [];
    items.forEach((it, i) => {
      const ps = pose(it, f);
      const tr = tracks[it.id];
      if (tr) { const j = Math.max(0, Math.min(NS - 1, Math.round(f))) * 7; ps.at = [tr[j], tr[j + 1], tr[j + 2]]; ps.q = [tr[j + 3], tr[j + 4], tr[j + 5], tr[j + 6]]; }
      else if (it.p.on) { const op = onPos(it, f); if (op) ps.at = op; }
      else { const fy = fallY(it, f); if (fy !== null) ps.at = [ps.at[0], fy, ps.at[2]]; }
      if (it.p.ride_of && byIdItem[it.p.ride_of]) {
        const mPos = posOf(byIdItem[it.p.ride_of], f);
        const bob = Math.abs(Math.sin((f / FPS) * Math.PI * 2.6)) * 0.045;
        ps.at = [mPos[0] + (it.p.seat_x ?? 0), mPos[1] + (it.p.seat_y ?? 1.18) + bob, mPos[2] + (it.p.seat_z ?? 0)];   // R17: seat_x/z (mặc định 0 = như cũ)
      }
      if (env.F !== undefined && TK.length) {                  // vòng 25: hiện/ẩn theo giờ màn hình (đứng hình vẫn hiện/ẩn được)
        const vr = valueAt(it.keysR, 'visible', env.F, 'fr'); if (vr !== undefined) ps.vis = vr !== false;
      }
      byId[it.id] = ps;
      // A3: bản sao Marey ở các frame lùi `step`
      it.ghosts.forEach((gh) => {
        const mp = it.p.marey, step = mp.step ?? Math.round(FPS * 0.12), fk = f - gh.k * step;
        const from = mp.from !== undefined ? fOf({ u: mp.from, shot: mp.shot }) : 0;
        const to = mp.to !== undefined ? fOf({ u: mp.to, shot: mp.shot }) : Infinity;
        const gg = gh.o.g;
        if (fk < from || f > to || !ps.vis) { gg.visible = false; return; }
        const q = pose(it, fk); const fy = fallY(it, fk);
        gg.visible = q.vis; gg.position.set(q.at[0], fy === null ? q.at[1] : fy, q.at[2]); gg.scale.set(...q.sc);
        gg.rotation.set(deg(q.rot[0]), deg(q.rot[1]), deg(q.rot[2]));
        for (const [kk, fn] of Object.entries(gh.o.set || {})) { const v = valueAt(it.keys, kk, fk); if (v !== undefined) fn(v); }
        if (gh.o.tick) gh.o.tick(fk, env);
      });
      if (it.o.card) {
        if (!ps.vis) return;
        const noIdle = P.idle === false || CIN.isCinema(ctx);
        const id = noIdle ? { bob: 0, tilt: 0, headTilt: 0 } : MO.idle(f, i + 2);
        const s = ps.sc[0] * (it.p.s ?? 0.8);
        const o = { expr: valueAt(it.keys, 'expr', f) || 'neutral', armL: valueAt(it.keys, 'armL', f) || 'hang',
          armR: valueAt(it.keys, 'armR', f) || 'hang', prop: it.p.prop, look: it.p.look || [0, 0], wave: (f % 24) / 24,
          blink: MO.blinkAt(f, i + 3), bob: id.bob, tilt: id.tilt, headTilt: id.headTilt, pal,
          ol: CAST.olFor(Math.max(1.5, camDist) / s, camFov, 8), rimW: CAST.olFor(Math.max(1.5, camDist) / s, camFov, 3.5) };
        actors.push({ key: CAST.keyOf(o), draw: (g) => CAST.scientist(g, o), x: ps.at[0], y: ps.at[1], z: ps.at[2], s, ground: ps.at[1] });
        return;
      }
      const g = it.o.g; g.visible = ps.vis;
      if (it.o.instMesh && instTracks[it.id]) {
        const itrk = instTracks[it.id];
        const fi = Math.max(0, Math.min(NS - 1, Math.round(f)));
        const baseOff = fi * itrk.count * 7;
        g.position.set(0, 0, 0); g.rotation.set(0, 0, 0); g.scale.set(1, 1, 1);
        for (let k = 0; k < itrk.count; k++) {
          const j = baseOff + k * 7;
          _instDum.position.set(itrk.data[j], itrk.data[j + 1], itrk.data[j + 2]);
          _instDum.quaternion.set(itrk.data[j + 3], itrk.data[j + 4], itrk.data[j + 5], itrk.data[j + 6]);
          _instDum.scale.set(1, 1, 1);
          _instDum.updateMatrix();
          it.o.instMesh.setMatrixAt(k, _instDum.matrix);
        }
        it.o.instMesh.instanceMatrix.needsUpdate = true;
        return;
      }
      if (it.o.dataviz) {                                  // PHẦN M3: lớp số liệu — đặt sau khi mọi vật vào tư thế
        for (const [k, fn] of Object.entries(it.o.set || {})) { const v = valueAt(it.keys, k, f); if (v !== undefined) fn(v); }
        if (ps.vis) viz.push(it);
        return;
      }
      if (it.o.place) {                                    // chữ ánh sáng: toạ độ thế giới tuyệt đối (neo theo vật)
        for (const [k, fn] of Object.entries(it.o.set || {})) {
          const pres = PRESENT.has(k) && env.F !== undefined && TK.length;
          const v = pres ? valueAt(it.keysR, k, env.F, 'fr') : valueAt(it.keys, k, f); if (v !== undefined) fn(v);
        }
        if (ps.vis) labels.push(it);                         // vòng 26: đặt SAU khi mọi vật đã vào tư thế frame này
        return;
      }
      g.position.set(...ps.at); g.scale.set(...ps.sc);
      if (ps.q) g.quaternion.set(...ps.q); else g.rotation.set(deg(ps.rot[0]), deg(ps.rot[1]), deg(ps.rot[2]));
      // WP-X: nối động từ chuyển động (`do: [{u|t|f, verb, dur, args}]`) từ lib/motion vào prop 3D
      if (Array.isArray(it.p.do) && it.p.do.length && typeof MO.play === 'function' && typeof MO.threeDelta === 'function') {
        const vd = MO.threeDelta(MO.play(it.p.do, f, NS, FPS, i, items.length), it.p.h || 1);
        g.position.x += vd.dx; g.position.y += vd.dy; g.position.z += vd.dz;
        g.scale.x *= vd.sx; g.scale.y *= vd.sy; g.scale.z *= vd.sz;
        g.rotation.z += vd.rotZ;
        if (vd.alpha <= 0.01) g.visible = false;
      }
      for (const [k, fn] of Object.entries(it.o.set || {})) { const v = valueAt(it.keys, k, f); if (v !== undefined) fn(v); }
      if (Array.isArray(it.p.prop_actions) && it.p.prop_actions.length) {
        applyPropActions(ctx, it, it.p.prop_actions, f, FPS, NS, fOf);
      }
      if (it.o.tick) it.o.tick(f, env);
      if (it.blob) placeBlob(it);
    });
    // PHẦN D1: gắn prop/nhân vật theo slot xương/khớp (`attach: {to: "char:id"|"obj:id"|"id", slot, offset, pose}`)
    const _attW = new THREE.Vector3(), _attQ = new THREE.Quaternion(), _attOff = new THREE.Vector3();
    items.forEach((it) => {
      const att = it.p.attach;
      if (!att || !att.to || !it.o.g) return;
      const rawTo = String(att.to).replace(/^(?:char|obj):/, '');
      const parent = byIdItem[rawTo] || byIdItem[att.to] || items.find((x) => x.p.manifest_ref === att.to);
      if (!parent || !parent.o || !parent.o.g) return;
      parent.o.g.updateMatrixWorld(true);
      const slotName = String(att.slot || 'top').toLowerCase();
      const slotsMap = parent.o.slots || (parent.o.creature && parent.o.creature.slots) || {};
      const slotNode = slotsMap[slotName] || parent.o.g;
      if (slotNode.getWorldPosition) {
        slotNode.getWorldPosition(_attW);
        slotNode.getWorldQuaternion(_attQ);
      } else {
        parent.o.g.getWorldPosition(_attW);
        parent.o.g.getWorldQuaternion(_attQ);
      }
      const off = Array.isArray(att.offset) ? att.offset : [0, 0, 0];
      _attOff.set(off[0] || 0, off[1] || 0, off[2] || 0).applyQuaternion(_attQ);
      _attW.add(_attOff);
      // Nếu là tư thế cưỡi (ride): nhấp nhô theo pha gait của con vật bên dưới và xoay cùng hướng
      if (String(att.pose || it.p.pose || '').toLowerCase() === 'ride') {
        const gaitBob = Math.abs(Math.sin((f / FPS) * Math.PI * 2.8)) * 0.032;
        _attW.y += gaitBob;
        it.o.g.quaternion.copy(_attQ);
      } else if (att.follow_rot !== false && (slotName === 'hand_r' || slotName === 'hand_l')) {
        it.o.g.quaternion.copy(_attQ);
      }
      it.o.g.position.copy(_attW);
      if (byId[it.id]) byId[it.id].at = [_attW.x, _attW.y, _attW.z];
      if (it.blob) placeBlob(it);
    });
    labels.forEach((it) => placeLabel(it, it.o, f, env));
    if (SPOT) SPOT(f);
    const vEnv = { cam: env.cam || { pos: [0, BASE + 1, 5], look: [0, BASE + 1, 0], fov: 38 }, BASE, fps: FPS, fOf, byId: byIdItem, posOf, boxOf };
    viz.forEach((it) => it.o.update(f, vEnv));
    fxItems.forEach(({ fx, inst, f0, f1 }) => {
      if (f < f0 || f > f1) { inst.g.visible = false; return; }
      inst.g.visible = true;
      const ref = fx.of && byId[fx.of] ? byId[fx.of].at : null;
      const at = fx.world ? fx.at : fx.at ? [fx.at[0], fx.at[1] + BASE, fx.at[2]] : (ref || [0, BASE, 0]);
      inst.g.position.set(...at);
      inst.update(f, (f - f0) / Math.max(1, f1 - f0));
    });
    return actors;
  };

  // ---- vòng 28 (WP-3): ngữ pháp ống kính (lens mm → fov 9:16, aperture f-stop → cinf px, move có tên, focus_pull, explode)
  const lensToFov = (mm) => {
    const f = Math.max(10, Math.min(300, Number(mm) || 35));
    return Math.max(10, Math.min(72, (2 * Math.atan(24 / (2 * f)) * 180) / Math.PI));
  };
  const fovOfKey = (k, def = 38) => (k && k.fov !== undefined ? k.fov : (k && k.lens !== undefined ? lensToFov(k.lens) : def));
  const apertureToCinf = (lensMm, aperture, focusDist) => {
    if (!aperture || aperture <= 0) return 0;
    const fMm = Math.max(14, Number(lensMm) || 50);
    const dMm = Math.max(fMm * 1.4, (Number(focusDist) || 1) * 1000);
    const cocMm = (fMm * fMm) / (Number(aperture) * Math.max(40, dMm - fMm));
    const hPx = ctx.job.height || 1920;
    return Math.max(1.2, Math.min(20, (cocMm / 24) * hPx * 0.14));
  };
  const parseFocusProp = (v) => (typeof v === 'string' ? (v.startsWith('prop:') ? v.slice(5) : v) : null);

  // X-ray, mặt cắt bổ và exploded view (stage/reveal.js)
  const { applyExplode, applyCutaway } = buildReveals({ THREE, items, P, byIdItem, fOf, ctx, MO, FPS });

  // Khoá camera của shot (stage/camera.js)
  const { camDist, camFov, keys, CAM_HH, camFocusPull, camAperture, camLensMm, camFocusSpec, CAM_BLUR } = planCamera({ P, ctx, realF, BASE, fovOfKey, byIdItem, items, THREE, apply, S, OFF, boxNoFx, lensToFov, deg, N, physOn, SET, pose,
    MO });
  // kick/flash/cue theo frame THẬT; vật lý + tiếp đất (frame câu chuyện) đổi ngược qua SInv. Cue trả về theo frame CỦA SHOT
  // (take: chỉ giữ cue nằm trong shot này).
  const fallLands = items.map((it) => fallOf(it)).filter((fc) => fc && fc.y0 - fc.floor > 0.2);
  items.forEach((it) => {                                    // bụi/nước bắn tại chỗ tiếp đất (fall.fx), toạ độ thế giới
    const fc = fallOf(it); if (!fc || !it.p.fall.fx) return;
    const at = pose(it, fc.fLand).at;
    fxItems.push({ fx: { kind: it.p.fall.fx, world: true, at: [at[0], fc.floor - (it.p.fall.fx_drop ?? 0.2), at[2]] },
      inst: PROPS.fx3d(ctx, { kind: it.p.fall.fx, r: it.p.fall.fx_r ?? 0.6, n: 16, once: true }), f0: fc.fLand, f1: fc.fLand + FPS * 0.9 });
  });
  const kicks = P.kicks.map((k) => ({ f: Math.round(realF(k)), a: k.a ?? 0.07 }))
    .concat((phys ? phys.kicks : []).map((k) => ({ ...k, f: Math.round(SInv(k.f)) })))
    .concat(fallLands.filter((fc) => fc.kick !== false).map((fc) => ({ f: Math.round(SInv(fc.fLand)), a: Math.min(0.12, 0.03 + fc.vLand * 0.004) })));
  const flashes = P.flash.map((k) => ({ f: Math.round(realF(k)) - OFF, n: k.frames ?? 2 }))
    .concat(items.map((it) => fallOf(it)).filter((fc) => fc && fc.y0 - fc.floor > 0.2 && it_flash(fc)).map((fc) => ({ f: Math.round(SInv(fc.fLand)) - OFF, n: 2 })));
  const texts = P.props.filter((p) => p.type === 'sign' || p.type === 'text' || (p.type === 'card2d' && p.text))
    .map((p) => p.text).concat(P.props.filter((p) => isDataviz(p.type)).flatMap((p) => [p.text, ...(p.markers || []).map((m) => m.text)]))
    .concat((P.overlay2d || []).map((o) => o.text))
    .concat(P.props.filter((p) => p.type === 'lightlabel').flatMap((p) => (p.lines || [p.text]).map((l) => (Array.isArray(l) ? l[0] : l))))
    .filter(Boolean);
  const inShot = (c) => c.f >= 0 && c.f <= N - 1;
  const cuesAll = P.cues.map((k) => ({ f: Math.round(realF(k)) - OFF, name: k.sfx || k.name }))
    .concat((phys ? phys.cues : []).map((c) => ({ ...c, f: Math.round(SInv(c.f)) - OFF })))
    .concat(fallLands.filter((fc) => fc.sfx !== false).map((fc) => ({ f: Math.round(SInv(fc.fLand)) - OFF, name: fc.sfx || 'thud' })));
  // ---- đèn của cảnh (vòng 25): point/spot cố định hoặc BÁM vật (đèn phụ như quay phim thật — nhân vật đọc được trong đêm)
  const LIGHTS = (P.lights || []).map((L) => {
    const col = ctx.C(L.color || '#ffd2a0');
    const lt = L.type === 'spot' ? new THREE.SpotLight(col, L.intensity ?? 30, L.distance ?? 0, deg(L.angle ?? 35), L.penumbra ?? 0.7, 2)
      : new THREE.PointLight(col, L.intensity ?? 4, L.distance ?? 0, 2);
    lt.castShadow = Boolean(L.shadow); if (lt.castShadow) { lt.shadow.mapSize.set(1024, 1024); lt.shadow.bias = -0.0005; }
    ctx.world.add(lt); if (lt.target) ctx.world.add(lt.target);
    return { L, lt };
  });
  const placeLights = (fs) => {
    for (const { L, lt } of LIGHTS) {
      const o = L.offset || [0, 0, 0];
      const p0 = L.follow && byIdItem[L.follow] ? add3(posOf(byIdItem[L.follow], fs), o) : [(L.at || [0, 2, 0])[0], (L.at || [0, 2, 0])[1] + BASE, (L.at || [0, 2, 0])[2]];
      lt.position.set(...p0);
      if (lt.target) {
        const t = L.look_at && byIdItem[L.look_at] ? posOf(byIdItem[L.look_at], fs) : L.follow && byIdItem[L.follow] ? posOf(byIdItem[L.follow], fs) : [p0[0], p0[1] - 1, p0[2]];
        lt.target.position.set(...t);
      }
    }
  };
  // ---- vòng 28 (WP-2) + PHẦN H2/H5: preset ánh sáng có tên + color script (H2) + khí quyển theo shell (H5)
  const AD_CFG = (ctx.job && ctx.job.art_direction) || null;
  const SHELL_KEY = String(P.shell || (P.location_spec && P.location_spec.shell) || '').toLowerCase();
  const SHELL_ATMO = (AD_CFG && SHELL_KEY && AD_CFG.atmosphere_by_shell && AD_CFG.atmosphere_by_shell[SHELL_KEY]) || null;
  let effectiveRigSpec = P.light_rig || null;
  if (!effectiveRigSpec && ctx.look3d && ctx.look3d.light_rig) effectiveRigSpec = ctx.look3d.light_rig;
  if (P.color_plan || SHELL_ATMO) {
    const baseSpec = typeof effectiveRigSpec === 'string'
      ? { name: effectiveRigSpec }
      : (effectiveRigSpec && typeof effectiveRigSpec === 'object' ? { ...effectiveRigSpec } : { name: 'three_point' });
    if (P.color_plan && typeof P.color_plan === 'object') {
      if (P.color_plan.light_tint && !baseSpec.key_color) baseSpec.key_color = P.color_plan.light_tint;
      if (P.color_plan.rim_mult && baseSpec.rim_mult === undefined) baseSpec.rim_mult = P.color_plan.rim_mult;
    }
    if (SHELL_ATMO) {
      if (baseSpec.fog_exp === undefined && SHELL_ATMO.fog_exp !== undefined) baseSpec.fog_exp = SHELL_ATMO.fog_exp;
      if (!baseSpec.fog_color && SHELL_ATMO.fog_color) baseSpec.fog_color = SHELL_ATMO.fog_color;
      if (baseSpec.volumetric === undefined && SHELL_ATMO.volumetric_shaft) {
        baseSpec.volumetric = true;
        baseSpec.vol_color = baseSpec.vol_color || SHELL_ATMO.shaft_color;
        baseSpec.vol_opacity = baseSpec.vol_opacity ?? SHELL_ATMO.shaft_opacity;
      }
      if (SHELL_ATMO.backlight_boost) {
        baseSpec.rim_mult = (baseSpec.rim_mult ?? 1.0) * Number(SHELL_ATMO.backlight_boost);
      }
    }
    effectiveRigSpec = baseSpec;
  }
  if (ENV && ENV.rig) effectiveRigSpec = { ...(typeof effectiveRigSpec === 'string' ? { name: effectiveRigSpec } : effectiveRigSpec || { name: 'minimal_studio' }), ...ENV.rig };
  const LIGHT_RIG = (effectiveRigSpec || P.light_sweep) ? buildLightRig(ctx, effectiveRigSpec, P.light_sweep) : null;
  // PHẦN H5 (tách sang stage_env.js theo Y1): hạt bụi trong luồng sáng + tiền cảnh thật
  const atmoDust = buildShellDustMotes(ctx, SHELL_ATMO, BASE);
  if (!placeFg && AD_CFG && P.foreground_prop && !IS_INSIDE_SHOT) {
    placeFg = buildRealForegroundProp(ctx, String(P.foreground_prop), P.foreground_side || 'left');
  }
  const rigTargetItem = LIGHT_RIG && LIGHT_RIG.targetId ? byIdItem[LIGHT_RIG.targetId] : (items.find((it) => it.o.g && it.p.frame !== false) || null);
  const _rigBox = new THREE.Box3(), _rigSz = new THREE.Vector3(), _rigCen = new THREE.Vector3();
  // ---- camera kể chuyện (vòng 25): khoá bám/quay quanh vật + đường bám làm mượt (lag giây) tính sẵn theo frame thật
  const storyCam = Boolean(TAKE || TK.length || (Array.isArray(P.camera) && P.camera.some((k) => k.follow || k.orbit || k.look_at)));
  const trackCache = {};
  const tgtPos = (id, F, lag = 0.1) => {
    const it = byIdItem[id];
    if (!it) throw new Error(`stage: camera/dof tham chiếu prop '${id}' không có`);
    const key = `${id}|${lag}`;
    if (!trackCache[key]) {
      const arr = new Float64Array(NT * 3), a = lag > 0 ? 1 - Math.exp(-1 / (lag * FPS)) : 1;
      let pv = null;
      for (let FF = 0; FF < NT; FF++) {
        const r = posOf(it, S(FF));
        pv = pv ? [pv[0] + (r[0] - pv[0]) * a, pv[1] + (r[1] - pv[1]) * a, pv[2] + (r[2] - pv[2]) * a] : [...r];
        arr.set(pv, FF * 3);
      }
      trackCache[key] = arr;
    }
    const arr = trackCache[key], c = Math.max(0, Math.min(NT - 1, F)), i = Math.floor(c), j = Math.min(NT - 1, i + 1), t = c - i;
    return [0, 1, 2].map((q) => arr[i * 3 + q] + (arr[j * 3 + q] - arr[i * 3 + q]) * t);
  };
  const add3 = (a, b) => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];
  const resolveKey = (k, F) => {
    let pos, look;
    if (k.orbit) {
      const ob = k.orbit, c = add3(tgtPos(ob.of, F, ob.lag ?? 0.08), ob.look_offset || [0, 0, 0]);
      const az = deg(ob.az ?? 0), el = deg(ob.el ?? 10), r = ob.r ?? 2;
      pos = [c[0] + r * Math.sin(az) * Math.cos(el), c[1] + r * Math.sin(el), c[2] + r * Math.cos(az) * Math.cos(el)]; look = c;
    } else if (k.follow) {
      const c = tgtPos(k.follow, F, k.lag ?? 0.1);
      pos = add3(c, k.offset || [0, 0.3, 1.5]); look = add3(c, k.look_offset || [0, 0, 0]);
    } else {
      pos = k.pos; look = k.look_at ? add3(tgtPos(k.look_at, F, k.lag ?? 0.12), k.look_offset || [0, 0, 0]) : k.look;
    }
    return { f: k.f, pos, look, fov: k.fov ?? 38, roll: k.roll || 0, ease: k.ease, path: k.path };
  };
  let haloF = OFF;
  const FLIGHT = Array.isArray(P.flight) && P.flight.length ? P.flight.map((k) => ({ ...k, f: realF(k), fov: fovOfKey(k, 34) })).sort((a, b) => a.f - b.f) : null;
  const CINEMA = (P.cinema !== false && ctx.job && ctx.job.minimal && ctx.job.minimal.cinema) || {};
  const flightLook = (k, F) => {                             // vật có anchorAt (vd. một xe trong vòng) → bám đúng chiếc đó
    const it = k.of ? byIdItem[k.of] : null, o = k.look_offset || [0, 0, 0];
    if (k.of && !it) throw new Error(`stage: flight tham chiếu prop '${k.of}' không có`);
    if (it && k.index !== undefined && it.o.anchorAt) return add3(add3(posOf(it, S(F)), it.o.anchorAt(k.index, S(F), k.radial || 0).at), o);
    return it ? add3(tgtPos(k.of, F, k.lag ?? 0.12), o) : [k.look[0], k.look[1] + BASE, k.look[2]];
  };
  /** Vật máy đang bám ở khung F: {id} = cả vật · {at, r} = một phần vật (một xe trong vòng). Rời chặng quá 20 % → đã là vật sắp tới (`before` = vật vừa rời,
   *  dùng khi vật sắp tới còn to hơn cả khung hình). null = mọi vật trong khung. */
  const subjectOf = (k, F) => {
    const ix = k.subject_index ?? k.index, it = byIdItem[k.subject || k.of];
    if (it && ix !== undefined && it.o.anchorAt) return { at: add3(posOf(it, S(F)), it.o.anchorAt(ix, S(F), 0).at), r: k.subject_r ?? (ix === 'jam' ? 0.3 : 0.13) };
    return k.subject || k.of ? { id: k.subject || k.of } : null;
  };
  const flightSubject = (f) => {
    if (!FLIGHT) return null;
    const F = OFF + f, i = FLIGHT.findIndex((q) => q.f > F), a = FLIGHT[i < 0 ? FLIGHT.length - 1 : Math.max(0, i - 1)], b = i < 0 ? a : FLIGHT[i];
    const next = F - a.f > 0.2 * (b.f - a.f), now = subjectOf(next ? b : a, F);
    return now && { ...now, before: subjectOf(next ? a : b, F) };
  };
  const camAt = (F) => {
    if (FLIGHT) return MO.camFromKeys([operator(flightAt(FLIGHT, F, flightLook, { glide: Boolean(P.glide) }), F, NT, FPS, CINEMA.operator)], F, { creep: 0, kicks });
    if (!storyCam) return MO.camFromKeys(keys, F, { creep: 0.0015, kicks });
    let i = keys.findIndex((k) => k.f > F); if (i === -1) i = keys.length;
    const a = keys[Math.max(0, i - 1)], b = keys[Math.min(keys.length - 1, i)];
    if (a !== b && a.orbit && b.orbit && a.orbit.of === b.orbit.of) {
      const t = (MO.M[b.ease || 'smooth'] || MO.M.smooth)((F - a.f) / Math.max(1e-6, b.f - a.f)), L = (x, y, d) => (x ?? d) + ((y ?? d) - (x ?? d)) * t;
      const ob = { of: a.orbit.of, r: L(a.orbit.r, b.orbit.r, 2), az: L(a.orbit.az, b.orbit.az, 0), el: L(a.orbit.el, b.orbit.el, 10),
        lag: a.orbit.lag, look_offset: [0, 1, 2].map((q) => L((a.orbit.look_offset || [0, 0, 0])[q], (b.orbit.look_offset || [0, 0, 0])[q], 0)) };
      return MO.camFromKeys([{ ...resolveKey({ orbit: ob, fov: L(a.fov, b.fov, 38), roll: L(a.roll, b.roll, 0) }, F), f: F }], F, { creep: 0, kicks });
    }
    return MO.camFromKeys(a === b ? [resolveKey(a, F)] : [resolveKey(a, F), resolveKey(b, F)], F, { creep: 0, kicks });
  };
  const twinSeam = (F) => {
    const tw = P.twin; if (!tw) return null;
    const ks = (tw.seam || [{ u: 0, x: tw.x ?? 0.5 }]).map((k) => ({ f: realF(k), x: k.x })).sort((a, b) => a.f - b.f);
    if (F <= ks[0].f) return ks[0].x;
    for (let i = 0; i < ks.length - 1; i++) { const a = ks[i], b = ks[i + 1]; if (F <= b.f) return a.x + (b.x - a.x) * MO.M.smooth((F - a.f) / Math.max(1e-6, b.f - a.f)); }
    return ks[ks.length - 1].x;
  };
  const objsOf = (ids) => {
    const s = new Set(ids || []);
    return items.filter((it) => s.has(it.id) || (it.p.of && s.has(it.p.of)))
      .flatMap((it) => [it.o.g, ...it.ghosts.map((g) => g.o.g)]).filter((o) => o && o.visible);
  };
  // PHẦN T6: Tia tốc độ truyện tranh + góc nghiêng Dutch tilt + ống kính rộng cận (chỉ ở cú lật/punchline)
  const SPEED_LINES = P.speed_lines ? (typeof P.speed_lines === 'object' ? P.speed_lines : { of: null }) : null;
  const effectiveOverlay2D = (() => {
    const base = Array.isArray(P.overlay2d) ? [...P.overlay2d] : [];
    if (SPEED_LINES) {
      base.unshift({
        kind: 'speed_lines',
        z: 'front',
        of: SPEED_LINES.of || null,
        color: SPEED_LINES.color || '#F2F4F8',
        accent: SPEED_LINES.accent || '#F2A33A',
        count: SPEED_LINES.count ?? 44,
        face_mask_radius: SPEED_LINES.face_mask_radius ?? 0.24,
        caption_y_min: SPEED_LINES.caption_y_min ?? 0.66,
      });
    }
    return base.length ? base : null;
  })();
  return {
    cues: cuesAll.filter(inShot),
    physics: phys ? phys.info : null,
    stageInfo: {
      set: P.set,
      insideBackdrop: useInsideBackdrop,
      isInsideShot: IS_INSIDE_SHOT,
      bodyBright: BODY_BRIGHT,
      bgColor: brightBgColor,
    },
    onCamera: STUDIO ? (camera) => {                          // main.js gọi sau khi máy chốt chỗ: quầng bám vật chính
      const it = (P.halo_of && byIdItem[P.halo_of]) || items.find((x) => x.o.g && !x.o.dataviz && !x.o.place && x.p.frame !== false && x.o.g.visible);
      const b = it && boxOf(it), c = new THREE.Vector3(), z = new THREE.Vector3();
      if (b) { b.getCenter(c); b.getSize(z); } else c.set(0, BASE + 0.8, 0);
      STUDIO.onCamera(camera, c, b ? Math.max(z.x, z.y, z.z) / 2 : 0.8, haloF);
    } : null,
    flightSubject,
    objectOf: (id) => { const it = items.find((x) => x.id === id); return it && it.o.g; },   // test/công cụ: group 3D của prop
    overlay2d: effectiveOverlay2D,
    texts,
    frame(f) {
      const F = OFF + f, fs = S(F);
      haloF = F;
      CIN.ghostTick(fs);
      const cam = CAM_HH ? CM.applyHandheld(camAt(F), F, CAM_HH, FPS, kicks.map((k) => k.f)) : camAt(F);   // E3: + rung tay
      // PHẦN G3: Quán tính máy quay 3D qua điểm cắt (lò xo giảm chấn tới hạn trong 8–14 frame, kẹp max_offset_m)
      if (P.camera_carry && typeof P.camera_carry === 'object') {
        const cc = P.camera_carry;
        const cf = Math.max(8, Math.min(14, Number(cc.frames || 10)));
        if (f >= 0 && f < cf) {
          const tSec = f / Math.max(1, FPS);
          const durSec = cf / Math.max(1, FPS);
          const omega = 4.5 / Math.max(1e-4, durSec);
          const decay = Math.exp(-omega * tSec);
          const maxOff = Number(cc.max_offset_m ?? 0.35);
          const addCarry = (base, vel) => {
            if (!Array.isArray(base) || !Array.isArray(vel)) return base;
            let dx = vel[0] * tSec * decay, dy = vel[1] * tSec * decay, dz = vel[2] * tSec * decay;
            const mag = Math.hypot(dx, dy, dz);
            if (mag > maxOff && mag > 1e-6) { const sc = maxOff / mag; dx *= sc; dy *= sc; dz *= sc; }
            return [base[0] + dx, base[1] + dy, base[2] + dz];
          };
          cam.pos = addCarry(cam.pos, cc.v_pos);
          cam.look = addCarry(cam.look, cc.v_look);
        }
      }
      if (SPEED_LINES) {
        cam.roll = (cam.roll || 0) + Number(SPEED_LINES.dutch_deg ?? 7.5);
        cam.fov = Number(SPEED_LINES.wide_fov ?? 52);
      }
      // vòng 26: máy không chui xuống dưới mặt đất của bối cảnh có sàn (cú quay quanh el < 0 từng lộ mặt dưới sàn)
      if (CAM_MIN_Y !== null && cam.pos && cam.pos[1] < CAM_MIN_Y) cam.pos = [cam.pos[0], CAM_MIN_Y, cam.pos[2]];
      const actors = apply(fs, { cam, F });
      if (DECALS) DECALS.update(fs);
      applyExplode(fs, cam);
      applyCutaway(fs);
      const RV = REVEALS ? REVEALS.update(fs, F, cam) : null;                // E5: có thể đẩy máy vào focus (sửa cam tại chỗ)
      if (SET && SET.tick) SET.tick(fs);
      placeLights(fs);
      let lightRig = null;
      if (LIGHT_RIG) {
        let tPos = cam.look || [0, BASE, 0], tRad = 0.45;
        if (rigTargetItem && rigTargetItem.o.g) {
          rigTargetItem.o.g.updateMatrixWorld(true);
          boxNoFx(rigTargetItem.o.g, _rigBox);
          if (!_rigBox.isEmpty()) {
            _rigBox.getSize(_rigSz);
            _rigBox.getCenter(_rigCen);
            tRad = Math.max(0.12, Math.max(_rigSz.x, _rigSz.y, _rigSz.z) * 0.5);
            // Nếu camera đang nhìn vào một phần cụ thể của vật lớn (macro trên đỉnh lốp), đặt tâm đèn quanh điểm camera đang nhìn
            tPos = cam.look || [_rigCen.x, _rigCen.y, _rigCen.z];
          }
        }
        lightRig = LIGHT_RIG.update(cam, tPos, f / Math.max(1, N - 1), tRad);
      }
      if (ENV) { ENV.tick(F / FPS, cam, F); lightRig = ENV.light(lightRig, F / FPS); }
      if (MOTES) MOTES(F / FPS, cam.look);
      let flash = 0;
      for (const k of flashes) { const d = f - k.f; if (d >= 0 && d < k.n) flash = 0.9; else if (d >= k.n && d < k.n + 3) flash = Math.max(flash, 0.6 * (1 - (d - k.n + 1) / 4)); }
      let dof = P.dof ? { ...P.dof } : ENV && ENV.cfg.dof ? { focus: Math.hypot(...cam.pos.map((v, i) => v - cam.look[i])), ...ENV.cfg.dof } : { focus: camDist, cinf: 0 };
      const resolveFocusDist = (spec) => {
        if (typeof spec === 'number' && Number.isFinite(spec)) return Math.max(0.05, spec);
        const pid = parseFocusProp(spec);
        if (pid && byIdItem[pid]) {
          const tp = tgtPos(pid, F, 0.05);
          return Math.max(0.05, Math.hypot(cam.pos[0] - tp[0], cam.pos[1] - tp[1], cam.pos[2] - tp[2]));
        }
        return camDist;
      };
      // focus_pull (WP-3): nội suy mượt khoảng lấy nét & khẩu độ theo keyframe (dùng easing lib/motion)
      const fpKeys = (P.dof && Array.isArray(P.dof.focus_pull) ? P.dof.focus_pull : camFocusPull);
      if (fpKeys && fpKeys.length) {
        const sorted = fpKeys.map((k) => ({ ...k, f: realF(k) })).sort((a, b) => a.f - b.f);
        let fd = resolveFocusDist(sorted[0].focus ?? sorted[0].of), ap = sorted[0].aperture ?? (P.dof && P.dof.aperture) ?? camAperture ?? 2.8;
        if (F >= sorted[sorted.length - 1].f) {
          const last = sorted[sorted.length - 1];
          fd = resolveFocusDist(last.focus ?? last.of);
          ap = last.aperture ?? ap;
        } else {
          for (let i = 0; i < sorted.length - 1; i++) {
            const a = sorted[i], b = sorted[i + 1];
            if (F >= a.f && F <= b.f) {
              const e = MO.M[b.ease || 'sine'] || MO.M.sine;
              const t = e((F - a.f) / Math.max(1e-6, b.f - a.f));
              fd = MO.lerp(resolveFocusDist(a.focus ?? a.of), resolveFocusDist(b.focus ?? b.of), t);
              const apA = a.aperture ?? (P.dof && P.dof.aperture) ?? camAperture ?? 2.8;
              const apB = b.aperture ?? apA;
              ap = MO.lerp(apA, apB, t);
              break;
            }
          }
        }
        const lm = (P.dof && P.dof.lens) ?? camLensMm ?? (12 / Math.tan((cam.fov * Math.PI) / 360));
        dof = { ...dof, focus: fd, cinf: (P.dof && P.dof.cinf !== undefined) ? P.dof.cinf : apertureToCinf(lm, ap, fd), near: dof.near ?? 1.5 };
      } else {
        let dofOf = (P.dof && P.dof.of) || parseFocusProp((P.dof && P.dof.focus) ?? camFocusSpec);
        if (P.dof && Array.isArray(P.dof.switch)) for (const sw of P.dof.switch) if (realF(sw) <= F) dofOf = sw.of;
        if (dofOf && byIdItem[dofOf]) {
          dof.focus = resolveFocusDist(`prop:${dofOf}`);
        } else if (typeof camFocusSpec === 'number') {
          dof.focus = camFocusSpec;
        }
        const effAp = (P.dof && P.dof.aperture) ?? camAperture;
        if (effAp && !(P.dof && P.dof.cinf !== undefined)) {
          const lm = (P.dof && P.dof.lens) ?? camLensMm ?? (12 / Math.tan((cam.fov * Math.PI) / 360));
          dof.cinf = apertureToCinf(lm, effAp, dof.focus);
          dof.near = dof.near ?? 1.5;
        }
      }
      if (atmoDust.length) {
        const ts = F / FPS;
        for (const m of atmoDust) {
          const d = m.userData;
          m.position.set(
            d.bx + Math.sin(ts * 0.55 + d.ph) * 0.08,
            d.by + Math.cos(ts * 0.42 + d.ph) * 0.06,
            d.bz + Math.sin(ts * 0.35 + d.ph * 1.3) * 0.05,
          );
        }
      }
      if (placeFg) {
        const fwd = new THREE.Vector3(cam.look[0] - cam.pos[0], cam.look[1] - cam.pos[1], cam.look[2] - cam.pos[2]).normalize();
        const right = new THREE.Vector3().crossVectors(fwd, new THREE.Vector3(0, 1, 0)).normalize();
        const side = placeFg.userData.fgSide || -1;
        const dFg = Math.max(0.38, Math.min(0.85, camDist * 0.28));
        placeFg.position.set(cam.pos[0], cam.pos[1], cam.pos[2])
          .addScaledVector(fwd, dFg)
          .addScaledVector(right, side * dFg * 0.58);
        placeFg.position.y += placeFg.userData.realForeground ? dFg * 0.16 : -dFg * 0.18;
        placeFg.lookAt(cam.pos[0], cam.pos[1], cam.pos[2]);
        if (!P.dof && !(dof.cinf > 0)) {
          dof = { focus: camDist, cinf: 6, near: 1.8 };
        }
      }
      if (RV && RV.dofFocus) dof = { ...dof, focus: RV.dofFocus, ...(RV.noDof ? { cinf: 0 } : {}) };
      // Vòng 3 tuần 27 (story_film): reviewer "object bị mờ" ở 4/7 video — khẩu độ macro f/2.8 làm nhoè cả vật chính lẫn
      // bối cảnh. Story-film kẹp vòng nhoè (cinf, px) ở mức "nền hơi mềm": vật và bối cảnh luôn đọc được.
      if (P.story_film && !ENV && dof && dof.cinf > 0) dof = { ...dof, cinf: Math.min(dof.cinf, Number(P.dof_cinf_max ?? 2.2)), near: Math.min(dof.near ?? 1, 1) };
      const sx = twinSeam(F);
      const twin = sx === null ? null : { x: sx, a: objsOf(P.twin.a), b: objsOf(P.twin.b), line: P.twin.line };
      return { cam, actors, flash, dof, twin, lightRig, ...(ENV && ENV.sun ? ENV.sun : {}), ...(CAM_BLUR && F >= CAM_BLUR[0] && F <= CAM_BLUR[1] ? { blur: true } : {}),
        bgColor: brightBgColor, fogColor: brightFogColor, dayLight: brightDayLight,
        shadowAt: P.shadow_at ? [P.shadow_at[0], P.shadow_at[1] + BASE, P.shadow_at[2]] : cam.look,
        shadowExt: P.shadow_ext ?? Math.max(3, camDist) };
    },
  };
}
