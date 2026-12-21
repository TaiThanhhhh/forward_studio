// GENERAL data-driven code scene — works for ANY new idea, no JavaScript needed.
// Storyboard: "code": {"scene": "stage", "params": {set, props[], fx[], camera[]?, kicks[], cues[], flash[], dof, frame}}
// decals[] (E2, needs living_materials/film_look): {kind dirt|burn|wet|cut|inflammation, of, center?, at|u0, end_at|u1,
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
import { ICONS, iconFor } from '../../html/icons.js';
import { simulate } from '../physics.js';
import * as CR from '../creatures.js';
import * as MODELS from '../models.js';
import * as HYBRID from '../hybrid.js';
import * as CIN from '../cinema.js';
import { buildLightRig } from '../lightrigs.js';
import { getMaterial } from '../materials.js';
import { makeRecipeProp } from '../recipe.js';
import { makeBodyProp } from '../anatomy.js';
import { buildLocation } from '../locations.js';
import { applyPropActions } from '../prop_actions.js';
import { attachDecals } from '../decals.js';
import { attachReveals } from '../reveals.js';
import { buildGreebleWall } from '../greeble.js';
import * as CM from '../camera_moves.js';

export function isInsideShotSpec(P) {
  if (!P || typeof P !== 'object') return false;
  const fr = (P.frame && typeof P.frame === 'object') ? P.frame : {};
  const shell = String(P.shell || '').toLowerCase();
  if (P.void_ok || P.cutaway || P.explode || P.inside_view || fr.dive) return true;
  if (shell === 'inside_body' || shell === 'inside_object') return true;
  const props = Array.isArray(P.props) ? P.props : [];
  return props.some((pr) => pr && (
    String(pr.look || '').toLowerCase() === 'xray'
    || String(pr.type || '').toLowerCase() === 'body'
  ));
}

export function estimatePropSizeM(pr, realSizes = {}) {
  if (!pr || typeof pr !== 'object') return null;
  if (typeof pr.h === 'number' && Number.isFinite(pr.h) && pr.h > 0) return pr.h;
  if (typeof pr.size === 'number' && Number.isFinite(pr.size) && pr.size > 0) return pr.size;
  const keys = Object.keys(realSizes || {});
  const candidates = [];
  if (pr.type) {
    const t = String(pr.type).toLowerCase();
    candidates.push(t.startsWith('model:') ? t.slice(6) : t);
  }
  if (pr.species) candidates.push(String(pr.species).toLowerCase());
  if (pr.draw && String(pr.draw).toLowerCase().startsWith('rig:')) candidates.push(String(pr.draw).slice(4).toLowerCase());
  for (const cand of candidates) {
    if (realSizes[cand] !== undefined) return Number(realSizes[cand]);
    const sorted = keys.filter((k) => cand.includes(k)).sort((a, b) => b.length - a.length);
    if (sorted.length) return Number(realSizes[sorted[0]]);
  }
  if (typeof pr.r === 'number' && Number.isFinite(pr.r) && pr.r > 0) return pr.r * 2;
  return null;
}

export function buildInsideBackdrop(ctx, P = {}) {
  const { THREE } = ctx;
  const grp = ctx.group(ctx.world);
  grp.userData.noFrame = true;
  const bright = Boolean(P.body_bright || (ctx.job && ctx.job.body_bright));
  const ic = (P.inside_colors && typeof P.inside_colors === 'object') ? P.inside_colors : {};
  const cTop = ic.top || (bright ? '#f7ebe6' : '#1b0d11');
  const cMid = ic.mid || (bright ? '#f0d8d8' : '#12080d');
  const cBot = ic.bot || (bright ? '#e6c8ca' : '#080508');
  const domeMat = new THREE.ShaderMaterial({
    uniforms: {
      uTop: { value: new THREE.Color(cTop) },
      uMid: { value: new THREE.Color(cMid) },
      uBot: { value: new THREE.Color(cBot) },
    },
    vertexShader: 'varying vec3 vP; void main(){ vP = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }',
    fragmentShader: 'uniform vec3 uTop, uMid, uBot; varying vec3 vP; void main(){ float h = clamp(vP.y * 0.5 + 0.5, 0., 1.); vec3 c = h > 0.5 ? mix(uMid, uTop, (h - 0.5) * 2.) : mix(uBot, uMid, h * 2.); gl_FragColor = vec4(c, 1.); }',
    side: THREE.BackSide,
    depthWrite: false,
    fog: false,
  });
  const dome = new THREE.Mesh(new THREE.SphereGeometry(48, 20, 14), domeMat);
  dome.userData.ndSkip = true;
  dome.userData.noFrame = true;
  dome.renderOrder = -10;
  grp.add(dome);
  // Hạt bụi mô nhẹ tất định (không Math.random) + vệt sáng ấm
  const nPts = 96;
  const posArr = new Float32Array(nPts * 3);
  let sd = 918273;
  const rnd = () => { sd = (sd * 1103515245 + 12345) & 0x7fffffff; return sd / 0x7fffffff; };
  for (let i = 0; i < nPts; i++) {
    posArr[i * 3] = (rnd() - 0.5) * 6.5;
    posArr[i * 3 + 1] = (rnd() - 0.35) * 5.2;
    posArr[i * 3 + 2] = -0.8 - rnd() * 5.5;
  }
  const pGeo = new THREE.BufferGeometry();
  pGeo.setAttribute('position', new THREE.BufferAttribute(posArr, 3));
  const pMat = new THREE.PointsMaterial({
    color: bright ? '#d89b9e' : '#ffbfa3',
    size: 0.032,
    transparent: true,
    opacity: bright ? 0.32 : 0.24,
    depthWrite: false,
    fog: false,
  });
  const dust = new THREE.Points(pGeo, pMat);
  dust.userData.ndSkip = true;
  dust.userData.noFrame = true;
  grp.add(dust);
  // Vệt sáng nền mềm (không cửa sổ, không phố)
  const streakMat = new THREE.MeshBasicMaterial({
    color: bright ? '#fff5ec' : '#592930',
    transparent: true,
    opacity: bright ? 0.25 : 0.14,
    depthWrite: false,
    fog: false,
    side: THREE.DoubleSide,
  });
  for (const [sx, sy, sz, rz] of [[-1.2, 1.4, -4.5, 0.32], [1.4, 0.8, -5.2, -0.25]]) {
    const st = new THREE.Mesh(new THREE.PlaneGeometry(0.65, 5.5), streakMat);
    st.position.set(sx, sy, sz);
    st.rotation.z = rz;
    st.userData.ndSkip = true;
    st.userData.noFrame = true;
    grp.add(st);
  }
  const warmKey = new THREE.DirectionalLight(bright ? '#fffaf4' : '#ffd8c2', bright ? 2.1 : 1.45);
  warmKey.position.set(-2.2, 3.2, 3.6);
  grp.add(warmKey);
  const softFill = new THREE.HemisphereLight(bright ? '#fff2ec' : '#a86e7a', bright ? '#e8c4c0' : '#26141a', bright ? 1.55 : 0.95);
  grp.add(softFill);
  return { root: grp, dust, insideBackdrop: true, tick: (fs) => { dust.position.y = Math.sin(fs * 0.015) * 0.06; } };
}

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
  const mkMannequin = (defPose) => (p) => {
    const m = PROPS.mannequin(ctx, { color: p.color || 'white', accent: p.accent || 'accent', pose: p.pose || defPose });
    if (p.value !== undefined) m.setValue(p.value);
    if (p.hot !== undefined) m.setHot(p.hot);
    if (p.heat !== undefined && m.setHeat) m.setHeat(p.heat);
    if (p.armL) m.setArmL(p.armL);
    if (p.armR) m.setArmR(p.armR);
    return {
      g: m.g,
      tick: (f) => m.update(f),
      set: {
        pose: (v) => m.setPose(v),
        value: (v) => m.setValue(v),
        hot: (v) => m.setHot(v),
        heat: (v) => m.setHeat && m.setHeat(v),
        armL: (v) => m.setArmL(v),
        armR: (v) => m.setArmR(v),
      },
    };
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
    // PHẦN T5: Lớp hiện cái vô hình (khí, nhiệt, âm thanh, dòng chảy, lực) — bong bóng/luồng trong suốt có viền mực + mũi tên accent
    invisible_fx: (p) => {
      const g = ctx.group(ctx.world);
      const kind = String(p.kind || 'air').toLowerCase();
      const rad = Number(p.r || 0.45);
      const tint = kind === 'heat' ? '#FF7A45' : (kind === 'sound' ? '#9FB4FF' : '#8AD8FF');
      const shellMat = new THREE.MeshPhysicalMaterial({
        color: ctx.C(p.color || tint), transparent: true, opacity: 0.28, roughness: 0.2,
        transmission: 0.35, depthWrite: false, side: THREE.DoubleSide,
      });
      const inkWireMat = new THREE.MeshBasicMaterial({ color: ctx.C('#101522'), wireframe: true, transparent: true, opacity: 0.45 });
      const bubble = new THREE.Mesh(new THREE.SphereGeometry(rad, 16, 12), shellMat);
      const bubbleInk = new THREE.Mesh(new THREE.SphereGeometry(rad * 1.015, 10, 8), inkWireMat);
      g.add(bubble, bubbleInk);
      const arrows = [];
      const arrowMat = new THREE.MeshStandardMaterial({
        color: ctx.C(p.arrow_color || '#F2A33A'), emissive: ctx.C('#F2A33A'), emissiveIntensity: 0.35, roughness: 0.4,
      });
      const arrowCount = Math.min(5, Math.max(2, Number(p.arrows || 3)));
      for (let ai = 0; ai < arrowCount; ai++) {
        const ag = new THREE.Group();
        const shaft = new THREE.Mesh(new THREE.CylinderGeometry(0.028, 0.028, rad * 0.72, 8), arrowMat);
        shaft.rotation.z = -Math.PI * 0.5;
        const head = new THREE.Mesh(new THREE.ConeGeometry(0.068, 0.14, 8), arrowMat);
        head.rotation.z = -Math.PI * 0.5;
        head.position.x = rad * 0.42;
        ag.add(shaft, head);
        ag.userData = { idx: ai, baseY: (ai - (arrowCount - 1) * 0.5) * rad * 0.48 };
        ag.position.set(0, ag.userData.baseY, rad * 0.65);
        g.add(ag);
        arrows.push(ag);
      }
      return {
        g,
        tick: (f) => {
          const ts = f / Math.max(1, FPS);
          bubble.scale.setScalar(1 + Math.sin(ts * 2.4) * 0.04);
          arrows.forEach((ag) => {
            const ph = (ts * 0.9 + ag.userData.idx * 0.33) % 1;
            ag.position.x = (ph - 0.5) * rad * 1.1;
          });
        },
        set: {},
      };
    },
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
  };
  function mkCreature(p, species) {
    const c = CR.creature(ctx, { ...p, species });
    return { g: c.g, tick: (f, env) => c.update(f, { ...env, base: BASE }), bind: c.bind, set: c.set, creature: c };
  }
  for (const [alias, sp] of Object.entries(CR.ALIASES)) if (!mk[alias]) mk[alias] = (p) => mkCreature(p, p.species || sp);

  const resolveMake = (p) => {
    if (mk[p.type]) return mk[p.type];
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
  const byIdItem = Object.fromEntries(items.map((it) => [it.id, it]));
  // PHẦN E2: decal lan dần (bẩn/bỏng/ướt/cắt/viêm) — chỉ khi job có khối chất liệu sống (cờ living_materials/film_look)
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

  // ---- bối cảnh black/track/stadium/diorama/meadow/tabletop/street: tự vừa vùng đặt prop (đo theo keyframe, chưa tính vật lý)
  let SET = null;
  if (isLocSpec) SET = buildLocation(ctx, P.location_spec, SO, { buildInsideBackdrop, cinemaBuilders: CIN.SET_BUILDERS });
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

  // ---- bóng tròn dưới vật (blob — máy thời 90 không có shadow map): look retro90/psx bật sẵn, params.blob ghi đè
  const blobK = P.blob === false ? 0 : (typeof P.blob === 'number' ? P.blob : (ctx.look3d && ctx.look3d.blob) || 0);
  const kdir = ((ctx.job.world || {}).lights || {}).key_dir || [-0.5, 1, 0.8];
  const kxz = [-kdir[0], -kdir[2]].map((v) => v / Math.max(1e-3, Math.hypot(kdir[0], kdir[2])));   // bóng lệch ra sau đèn key
  if (blobK > 0 && ctx.P && ctx.P.blob && typeof document !== 'undefined') {
    const bt = ctx.P.tex(ctx.P.blob(64));
    items.forEach((it) => {
      if (!it.o.g || it.p.frame === false || it.p.blob === false) return;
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
  const placeLabel = (it, o, f, env = {}) => {
    const tgt = it.p.of && byIdItem[it.p.of];
    const ao = it.p.anchor_offset || [0, 0, 0];
    const a = tgt ? posOf(tgt, f) : (() => { const v = valueAt(it.keys, 'at', f); return [v[0], v[1] + BASE, v[2]]; })();
    const anc = [a[0] + ao[0], a[1] + ao[1], a[2] + ao[2]];
    if (o.kind === 'vector') {
      // drag_of: độ dài = (v/v_t)² — lực cản tăng theo bình phương vận tốc, bằng trọng lực (1) khi đạt vận tốc cuối
      const dg = it.p.drag_of && byIdItem[it.p.drag_of] && fallOf(byIdItem[it.p.drag_of]);
      if (dg) { const v = f <= dg.f0 ? 0 : f >= dg.fLand ? 0 : CIN.fallSpeed((f - dg.f0) / FPS, dg.vt, dg.g); o.set.value(Number.isFinite(dg.vt) ? (v / dg.vt) ** 2 : 0); }
      o.place(anc); return;
    }
    // số đo sống: readout {of, unit mph|kmh|ms, prefix, dec, line} — vận tốc rơi đọc từ mô hình (cùng mô hình máy dùng để vẽ)
    const rd = it.p.readout;
    if (rd && o.setLine && byIdItem[rd.of]) {
      const fc = fallOf(byIdItem[rd.of]);
      let v = 0;
      if (fc && f > fc.f0) v = f >= fc.fLand ? 0 : CIN.fallSpeed((f - fc.f0) / FPS, fc.vt, fc.g);
      const k2 = { mph: 2.23694, kmh: 3.6, ms: 1 }[rd.unit || 'mph'] ?? 1, un = { mph: 'mph', kmh: 'km/h', ms: 'm/s' }[rd.unit || 'mph'] || rd.unit;
      o.setLine(rd.line ?? 0, `${rd.prefix ?? ''}${(v * k2).toFixed(rd.dec ?? 0)} ${un}`);
    }
    let off = (env.F !== undefined && TK.length ? valueAt(it.keysR, 'offset', env.F, 'fr') : valueAt(it.keys, 'offset', f)) || [0.35, 0.3, 0], k = 1;
    if (it.p.screen !== false && env.cam) {
      // chữ ánh sáng giữ CỠ TRÊN MÀN HÌNH (mặc định 2.6% chiều cao khung); offset tính theo trục MÀN HÌNH (phải/lên/sâu của
      // máy) và co theo cùng tỉ lệ; nhãn sắp tràn mép phải → tự lật sang trái (chữ canh phải tại điểm dẫn).
      const c = env.cam.pos, lk = env.cam.look;
      const fw = [lk[0] - c[0], lk[1] - c[1], lk[2] - c[2]], fl = Math.hypot(...fw) || 1; fw.forEach((v, i) => { fw[i] = v / fl; });
      let rt = [fw[2] * 0 - fw[1] * 0, 0, 0]; rt = [-fw[2], 0, fw[0]]; const rl = Math.hypot(...rt) || 1; rt = rt.map((v) => v / rl);
      const up = [rt[1] * fw[2] - rt[2] * fw[1], rt[2] * fw[0] - rt[0] * fw[2], rt[0] * fw[1] - rt[1] * fw[0]];
      const rel = [anc[0] - c[0], anc[1] - c[1], anc[2] - c[2]], dz = Math.max(0.05, rel[0] * fw[0] + rel[1] * fw[1] + rel[2] * fw[2]);
      const tanV = Math.tan(((env.cam.fov || 38) * Math.PI / 180) / 2), tanH = tanV * (ctx.job.width || 1080) / (ctx.job.height || 1920);
      k = (2 * dz * tanV * (it.p.screen ?? 0.031)) / (it.p.size ?? 0.12);   // vòng 25b: chữ to hơn (2.6% → 3.1% khung)
      const xN = (rel[0] * rt[0] + rel[1] * rt[1] + rel[2] * rt[2]) / (dz * tanH);
      let ox = off[0];
      // vòng 26 (khán giả: "pea size" chỉ còn "size", "golf ball size" còn "ll size"): chữ bắt đầu NGOÀI mép vật neo —
      // vật lớn dần (grow) không che nhãn của chính nó; `clear: false` tắt
      if (tgt && tgt.o.g && it.p.clear !== false) {
        tgt.o.g.updateMatrixWorld(true); boxNoFx(tgt.o.g, _lb);
        if (!_lb.isEmpty()) { _lb.getSize(_lv); const r = Math.max(_lv.x, _lv.y, _lv.z) / 2; ox = Math.sign(ox || 1) * Math.max(Math.abs(ox), (r * 1.15) / k); }
      }
      const wN = (Math.abs(ox) * k + (o.width || 0) * k) / (dz * tanH);
      const tw = P.twin, twA = new Set(tw ? tw.a || [] : []), twB = new Set(tw ? tw.b || [] : []);
      const inA = tw && (twA.has(it.id) || (it.p.of && twA.has(it.p.of))), inB = tw && (twB.has(it.id) || (it.p.of && twB.has(it.p.of)));
      const seamX = (inA || inB) && tw ? ((tw.seam && tw.seam.length ? tw.seam[tw.seam.length - 1].x : tw.x) ?? 0.5) : null;
      const minXN = inB && seamX !== null ? seamX * 2 - 1 + 0.05 : -0.92;
      const maxXN = inA && seamX !== null ? seamX * 2 - 1 - 0.05 : 0.92;
      let shift = null;
      // vòng 29 (C08 lava/tungsten: hai dây dẫn vắt chéo thành chữ X): `side: "up"` = nhãn thẳng đứng trên vật, chữ canh
      // giữa, dây dẫn dọc — hai vật cạnh nhau không bao giờ chéo dây; offset x âm = nhãn bên trái → chữ CANH PHẢI tại điểm
      // dẫn (trước đây chữ vẫn chạy sang phải, đè lên vật bên cạnh); `side: "right"` khoá không tự lật.
      const center = it.p.side === 'up' || it.p.side === 'center';
      if (center) { ox = 0; shift = [0, 1, 2].map((q) => -0.5 * rt[q] + up[q] * (0.9 * (it.p.size ?? 0.12)) / (o.width || 1)); }
      else if (it.p.side === 'left' || (it.p.side !== 'right' && (ox < 0 || (ox > 0 && xN + wN > maxXN && xN - wN >= minXN)))) { ox = -Math.abs(ox); shift = rt.map((v) => -v); }
      const ow = [0, 1, 2].map((q) => (rt[q] * ox + up[q] * off[1] + fw[q] * (off[2] || 0)) * k);
      // kẹp cả khối chữ trong khung (và trong nửa scissor của twin) — không còn nhãn cụt ở mép hay đường nối twin
      const yN = (rel[0] * up[0] + rel[1] * up[1] + rel[2] * up[2]) / (dz * tanV);
      // vòng 26 (khán giả hail-r2 F4): neo ra ngoài khung / sau máy → nhãn mờ dần rồi ẩn, KHÔNG kẹp vào mép (dây chỉ ra ngoài)
      if (o.set && o.set.opacity) {
        const dzRaw = rel[0] * fw[0] + rel[1] * fw[1] + rel[2] * fw[2];
        const outN = dzRaw <= 0.05 ? 1 : Math.max(Math.abs(xN) - 1, Math.abs(yN) - 1, 0);
        const base = (env.F !== undefined && TK.length ? valueAt(it.keysR, 'opacity', env.F, 'fr') : valueAt(it.keys, 'opacity', f)) ?? it.p.opacity ?? 1;
        o.set.opacity(base * Math.max(0, Math.min(1, 1 - outN / 0.15)));
      }
      const txN = (Math.abs(ox) * k) / (dz * tanH), twN = ((o.width || 0) * k) / (dz * tanH);
      const [x0, x1] = center ? [xN - twN / 2, xN + twN / 2] : shift ? [xN - txN - twN, xN - txN] : [xN + txN, xN + txN + twN];
      const hN = ((it.p.size ?? 0.12) * k) / (dz * tanV), nL = Math.max(1, (it.p.lines || [0]).length);
      const yTop = yN + (off[1] * k) / (dz * tanV) + hN / 2, yBot = yTop - hN * (1 + 1.15 * (nL - 1));
      const dxN = x1 > maxXN ? maxXN - x1 : x0 < minXN ? minXN - x0 : 0, dyN = yTop > 0.86 ? 0.86 - yTop : yBot < -0.86 ? -0.86 - yBot : 0;
      for (let q = 0; q < 3; q++) ow[q] += rt[q] * dxN * dz * tanH + up[q] * dyN * dz * tanV;
      o.place(anc, [anc[0] + ow[0], anc[1] + ow[1], anc[2] + ow[2]], k, shift);
      return;
    }
    o.place(anc, [anc[0] + off[0], anc[1] + off[1], anc[2] + off[2]], k);
  };
  const PRESENT = new Set(['reveal', 'opacity']);
  const apply = (f, env = {}) => {
    const actors = [], byId = {}, labels = [];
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

  // VIỆC 10 (inside_view): chất liệu viền sáng Fresnel X-ray cho từng prop (`look: "xray"`) và mặt cắt bổ (`cutaway: {of, plane, u}`)
  const applyXrayLook = (root, colHex) => {
    const xCol = new THREE.Color(colHex || '#5cd6ff');
    const xMat = new THREE.ShaderMaterial({
      uniforms: { uCol: { value: xCol } },
      vertexShader: 'varying vec3 vN, vV; void main(){ vec4 mv = modelViewMatrix * vec4(position,1.); vN = normalize(normalMatrix * normal); vV = normalize(-mv.xyz); gl_Position = projectionMatrix * mv; }',
      fragmentShader: 'uniform vec3 uCol; varying vec3 vN, vV; void main(){ float f = pow(1. - abs(dot(normalize(vN), normalize(vV))), 2.1); gl_FragColor = vec4(uCol * (0.35 + f * 1.4), clamp(0.14 + f * 0.78, 0.12, 0.92)); }',
      transparent: true,
      depthWrite: false,
      side: THREE.DoubleSide,
    });
    root.traverse((o) => {
      if (!o.isMesh) return;
      if (o.userData && (o.userData.isFilament || o.userData.isCore)) return;
      o.material = xMat;
      o.castShadow = false;
    });
  };
  items.forEach((it) => {
    if (it.o.g && it.p && String(it.p.look || '').toLowerCase() === 'xray') {
      applyXrayLook(it.o.g, it.p.xray_color || '#5cd6ff');
    }
  });

  let CUTAWAY = null;
  if (P.cutaway && typeof P.cutaway === 'object') {
    const cw = P.cutaway;
    const tgt = (cw.of && byIdItem[cw.of]) || items.find((x) => x.o.g && !x.o.worldSpace);
    if (tgt && tgt.o.g) {
      const ax = cw.plane === 'x' ? 'x' : cw.plane === 'y' ? 'y' : 'z';
      const nVec = ax === 'x' ? new THREE.Vector3(-1, 0, 0) : ax === 'y' ? new THREE.Vector3(0, -1, 0) : new THREE.Vector3(0, 0, -1);
      const plane = new THREE.Plane(nVec, 10.0);
      const [u0, u1] = Array.isArray(cw.u) ? cw.u : [0.12, 0.78];
      const f0 = fOf({ u: u0, shot: cw.shot }), f1 = Math.max(f0 + 4, fOf({ u: u1, shot: cw.shot }));
      const capCol = new THREE.Color(cw.color || '#F2A33A');
      tgt.o.g.traverse((o) => {
        if (!o.isMesh || !o.material) return;
        const mats = Array.isArray(o.material) ? o.material : [o.material];
        const cloned = mats.map((m) => {
          const cm = m.clone();
          cm.clippingPlanes = [plane];
          cm.clipShadows = true;
          cm.side = THREE.DoubleSide;
          return cm;
        });
        o.material = Array.isArray(o.material) ? cloned : cloned[0];
      });
      // Vòng mặt cắt tô màu sáng ngay tại mặt phẳng cắt để thấy rõ ranh giới vỏ ↔ bên trong
      const sliceRing = new THREE.Mesh(
        new THREE.TorusGeometry(0.18, 0.012, 12, 48),
        new THREE.MeshBasicMaterial({ color: capCol, side: THREE.DoubleSide }),
      );
      if (ax === 'x') sliceRing.rotation.y = Math.PI / 2;
      else if (ax === 'y') sliceRing.rotation.x = Math.PI / 2;
      sliceRing.userData.noFrame = true;
      ctx.world.add(sliceRing);
      CUTAWAY = { tgt, ax, plane, f0, f1, sliceRing };
    }
  }
  const applyCutaway = (fs) => {
    if (!CUTAWAY) return;
    const { tgt, ax, plane, f0, f1, sliceRing } = CUTAWAY;
    tgt.o.g.updateMatrixWorld(true);
    const box = new THREE.Box3().setFromObject(tgt.o.g);
    if (box.isEmpty()) return;
    const sz = box.getSize(new THREE.Vector3());
    const cen = box.getCenter(new THREE.Vector3());
    const t = Math.max(0, Math.min(1, (fs - f0) / Math.max(1, f1 - f0)));
    const e = MO.M.sine(t);
    const hi = ax === 'x' ? box.max.x : ax === 'y' ? box.max.y : box.max.z;
    const lo = ax === 'x' ? cen.x : ax === 'y' ? cen.y : cen.z;
    const pos = hi + (lo - hi) * e;
    plane.constant = pos;
    const rad = Math.max(0.05, (ax === 'y' ? Math.min(sz.x, sz.z) : ax === 'x' ? Math.min(sz.y, sz.z) : Math.min(sz.x, sz.y)) * 0.48);
    sliceRing.scale.setScalar(rad / 0.18);
    sliceRing.position.set(ax === 'x' ? pos : cen.x, ax === 'y' ? pos : cen.y, ax === 'z' ? pos : cen.z);
    sliceRing.visible = t > 0.02;
  };

  // Move `explode` (exploded view, luật #18: tách lớp theo trục, tối đa 4 nhãn leader line ở 2 bên ngoài vật)
  let EXPLODE = null;
  if (P.explode && typeof P.explode === 'object') {
    const ex = P.explode;
    const axisIdx = ex.axis === 'x' ? 0 : ex.axis === 'z' ? 2 : 1;
    const [u0, u1] = ex.u || [0.15, 0.88];
    const f0 = fOf({ u: u0, shot: ex.shot }), f1 = Math.max(f0 + 4, fOf({ u: u1, shot: ex.shot }));
    const hold = ex.hold ?? 0.55;
    const spread = ex.spread ?? 0.22;
    const staggerF = Math.max(1, Math.round((ex.stagger_sec ?? 0.18) * FPS));
    let parts = [];
    if (Array.isArray(ex.of)) {
      parts = ex.of.map((id) => byIdItem[id] && byIdItem[id].o.g).filter(Boolean);
    } else {
      const targetIt = (ex.of && byIdItem[ex.of]) || items.find((it) => it.o.g && it.p.frame !== false);
      if (targetIt && targetIt.o.g) {
        const root = targetIt.o.g.children.length === 1 && targetIt.o.g.children[0].children.length > 1
          ? targetIt.o.g.children[0] : targetIt.o.g;
        parts = [...root.children];
      }
    }
    const basePos = parts.map((ch) => [ch.position.x, ch.position.y, ch.position.z]);
    const resolvePartIdx = (partRef, fallback) => {
      if (typeof partRef === 'string') {
        const found = parts.findIndex((ch) => ch && ch.name === partRef);
        if (found >= 0) return found;
      }
      return Math.min(Math.max(0, Number(partRef ?? fallback) || 0), Math.max(0, parts.length - 1));
    };
    const exLabels = (ex.labels || []).slice(0, 4).map((lb, li) => {
      const explicitSide = lb.side === 'left' || lb.side === -1 ? -1 : (lb.side === 'right' || lb.side === 1 ? 1 : null);
      const side = explicitSide ?? (li % 2 === 0 ? 1 : -1);
      const ll = CIN.lightlabel(ctx, { lines: [lb.text || ''], color: lb.color || '#F2A33A', size: lb.size || 0.075 });
      return { lb, ll, side, explicitSide, partIdx: resolvePartIdx(lb.part, li) };
    });
    EXPLODE = { parts, basePos, axisIdx, f0, f1, hold, spread, staggerF, exLabels, reassemble: ex.reassemble !== false };
  }
  const applyExplode = (fs, cam) => {
    if (!EXPLODE || !EXPLODE.parts.length) return;
    const { parts, basePos, axisIdx, f0, f1, hold, spread, staggerF, exLabels, reassemble } = EXPLODE;
    const nP = parts.length;
    const durIn = Math.max(6, (f1 - f0) * (reassemble ? 0.34 : 0.65));
    const fOut = f0 + (f1 - f0) * Math.max(0.45, Math.min(0.85, hold));
    const durOut = Math.max(4, f1 - fOut); // ra cảnh nhanh hơn vào (luật #8)
    for (let i = 0; i < nP; i++) {
      const ch = parts[i], b = basePos[i];
      const rank = i - (nP - 1) / 2;
      const tIn = MO.M.easeOut(Math.max(0, Math.min(1, (fs - (f0 + i * staggerF)) / durIn)));
      let k = tIn;
      if (reassemble && fs > fOut) {
        const rev = (nP - 1 - i) * Math.max(1, Math.round(staggerF * 0.6));
        const tOut = MO.M.easeIn(Math.max(0, Math.min(1, (fs - (fOut + rev)) / durOut)));
        k = Math.max(0, tIn * (1 - tOut));
      }
      ch.position.set(
        b[0] + (axisIdx === 0 ? rank * spread * k : 0),
        b[1] + (axisIdx === 1 ? rank * spread * k : 0),
        b[2] + (axisIdx === 2 ? rank * spread * k : 0),
      );
    }
    if (exLabels.length && cam) {
      // Vòng 29 (WP-1): neo nhãn vào TÂM BOUNDING-BOX THẾ GIỚI của từng bộ phận & kéo ngang ra mép ngoài,
      // tuyệt đối không neo vào gốc (0,0,0) gây hai đường leader-line cắt chéo chữ X!
      const wp = new THREE.Vector3(), sz = new THREE.Vector3(), bb = new THREE.Box3();
      const cPos = cam.pos, cLk = cam.look;
      const fw = [cLk[0] - cPos[0], cLk[1] - cPos[1], cLk[2] - cPos[2]];
      const fl = Math.hypot(...fw) || 1; fw[0] /= fl; fw[1] /= fl; fw[2] /= fl;
      let rt = [-fw[2], 0, fw[0]]; const rl = Math.hypot(...rt) || 1; rt = rt.map((v) => v / rl);
      // Tính tâm chung toàn vật để khi tách trục X chọn đúng phía ngoài không cắt chéo
      const wholeBox = new THREE.Box3();
      parts.forEach((p0) => { if (p0) { p0.updateMatrixWorld(true); wholeBox.expandByObject(p0); } });
      const wholeCen = wholeBox.getCenter(new THREE.Vector3());
      exLabels.forEach(({ lb, ll, side: defSide, explicitSide, partIdx }, li) => {
        const ch = parts[partIdx];
        if (!ch) return;
        ch.updateMatrixWorld(true);
        bb.setFromObject(ch);
        if (bb.isEmpty()) { ch.getWorldPosition(wp); sz.set(0.1, 0.1, 0.1); }
        else { bb.getCenter(wp); bb.getSize(sz); }
        let side = defSide;
        if (explicitSide === null && axisIdx === 0) {
          const dxCam = (wp.x - wholeCen.x) * rt[0] + (wp.z - wholeCen.z) * rt[2];
          if (Math.abs(dxCam) > 0.015) side = dxCam >= 0 ? 1 : -1;
        }
        const tRev = Math.max(0, Math.min(1, (fs - (f0 + (li + 1) * staggerF)) / Math.max(4, FPS * 0.3)));
        const tHide = reassemble && fs > fOut - 4 ? Math.max(0, 1 - (fs - (fOut - 4)) / 6) : 1;
        ll.g.visible = tRev * tHide > 0.02;
        if (ll.set && ll.set.reveal) ll.set.reveal(tRev);
        if (ll.set && ll.set.opacity) ll.set.opacity(tHide);
        const halfR = Math.min(0.18, Math.max(0.03, Math.max(sz.x, sz.z) * 0.42));
        const anc = [wp.x + rt[0] * halfR * side, wp.y, wp.z + rt[2] * halfR * side];
        const lat = (lb.dist ?? Math.max(0.11, halfR * 0.7 + 0.065)) * side;
        const dy = lb.dy ?? 0.0;
        const off = [anc[0] + rt[0] * lat, anc[1] + dy, anc[2] + rt[2] * lat];
        ll.place(anc, off, lb.scale ?? 0.30, side < 0 ? rt.map((v) => -v) : null);
      });
    }
  };

  // ---- camera: mảng khoá, object có tên `move` (WP-3), hoặc tự căn khung dọc quanh mọi prop
  let camDist = 3, camFov = 38;
  let camLensMm = null, camAperture = null, camFocusSpec = null, camFocusPull = null;
  let keys;
  const CAM_OBJ = P.camera && !Array.isArray(P.camera) && typeof P.camera === 'object' ? P.camera : null;
  const CAM_TABLE = (ctx.job && ctx.job.camera_moves) || null;
  let CAM_BLUR = null, CAM_HH = null;              // E3: cửa sổ nhoè bắt buộc (crash_zoom) + lớp rung tay
  if (Array.isArray(P.camera) && P.camera.length) {
    keys = P.camera.map((k) => ({ ...k, f: realF(k), pos: k.pos && [k.pos[0], k.pos[1] + BASE, k.pos[2]], look: k.look && [k.look[0], k.look[1] + BASE, k.look[2]],
      fov: fovOfKey(k, 38), lens: k.lens, path: k.path && k.path.map((q) => [q[0], q[1] + BASE, q[2]]) })).sort((a, b) => a.f - b.f);
    const k0 = keys[0];
    camDist = k0.pos && k0.look ? Math.hypot(...k0.pos.map((v, i) => v - k0.look[i])) : (k0.orbit ? k0.orbit.r ?? 2 : Math.hypot(...(k0.offset || [0, 0.3, 1.5])));
    camFov = k0.fov;
    camLensMm = k0.lens ?? null;
  } else if (CAM_OBJ) {
    // Object camera: { move (config/camera_moves.json: push_in…macro_slide, pov, over_shoulder, hands_ecu, follow_lock, crash_zoom,
    //   handheld, snap_tilt), of, from, lens, aperture, focus, focus_pull, ease, dist, elev, azim, angle, span, handheld }
    const tgtIt = (CAM_OBJ.of && byIdItem[CAM_OBJ.of]) || items.find((it) => it.o.g && it.p.frame !== false) || null;
    const tb = new THREE.Box3(), tc = new THREE.Vector3(0, BASE, 0), tsz = new THREE.Vector3(0.5, 0.5, 0.5);
    if (tgtIt && tgtIt.o.g) {
      apply(S(OFF)); ctx.world.updateMatrixWorld(true);
      boxNoFx(tgtIt.o.g, tb);
      if (!tb.isEmpty()) { tb.getCenter(tc); tb.getSize(tsz); }
      // B5: mục tiêu là prop `body` → nhắm tâm cơ quan focus (hoặc camera.organ), không nhắm hộp bao vỏ thân (đỉnh đầu)
      const organName = CAM_OBJ.organ || tgtIt.p.focus;
      const organPos = organName && tgtIt.o.getOrganWorldPos ? tgtIt.o.getOrganWorldPos(organName) : null;
      if (organPos) {
        const oe = tgtIt.o.organs && tgtIt.o.organs[String(organName).toLowerCase()];
        const ob = new THREE.Box3();
        if (oe && oe.g) boxNoFx(oe.g, ob);
        tc.copy(organPos);
        if (!ob.isEmpty()) { ob.getSize(tsz); tb.copy(ob); } else tb.makeEmpty();
      }
    }
    const lookC = CAM_OBJ.look ? [CAM_OBJ.look[0], CAM_OBJ.look[1] + BASE, CAM_OBJ.look[2]] : [tc.x, tc.y, tc.z];
    // PHẦN E3: move có tên đọc từ config/camera_moves.json (job.camera_moves) — không if/else theo tên move ở đây
    // `camera.keys` (tuỳ chọn) thay keyframe tương đối của move có tên cho riêng shot này — vd. "Let's zoom in" = đẩy chậm
    // rồi lao vào màn hình đúng cuối câu (vòng 2 tuần 27). Không khai keys = giữ nguyên move trong config.
    const MV0 = CM.moveSpec(CAM_TABLE, CAM_OBJ.move);
    const MV = Array.isArray(CAM_OBJ.keys) && CAM_OBJ.keys.length ? { ...MV0, mode: MV0.mode || 'orbit', keys: CAM_OBJ.keys } : MV0;
    const filmDay = String(P.segment_look || '').toLowerCase() === 'film_day' && Boolean(P.film_look);
    camLensMm = CAM_OBJ.lens ?? CM.lensFor(MV, filmDay);
    camFov = CAM_OBJ.fov ?? lensToFov(camLensMm);
    camAperture = CAM_OBJ.aperture ?? MV.aperture ?? (filmDay ? 2.4 : null);
    camFocusSpec = CAM_OBJ.focus ?? (CAM_OBJ.of ? `prop:${CAM_OBJ.of}` : null);
    camFocusPull = Array.isArray(CAM_OBJ.focus_pull) ? CAM_OBJ.focus_pull : null;
    const ease = CAM_OBJ.ease || 'sine'; // luật #2: inOutSine mặc định
    const spanR = Math.max(0.15, Math.max(tsz.x, tsz.y, tsz.z));
    // Luật #1: vật hero chiếm 1/3–1/2 chiều cao khung dọc → tính khoảng cách mặc định theo FOV
    const vt = Math.tan((camFov * Math.PI) / 360);
    const dAuto = (Math.max(tsz.y, tsz.x * 1.4, 0.2) / (0.42 * 2 * vt)) + spanR * 0.4;
    const d0 = CAM_OBJ.dist ?? dAuto;
    const az0 = CAM_OBJ.azim ?? 18, el0 = CAM_OBJ.elev ?? MV.elev ?? 14;
    const ptAt = (az, el, dd, c = lookC) => [
      c[0] + dd * Math.sin(deg(az)) * Math.cos(deg(el)),
      c[1] + dd * Math.sin(deg(el)),
      c[2] + dd * Math.cos(deg(az)) * Math.cos(deg(el)),
    ];
    const fromIt = CAM_OBJ.from ? byIdItem[CAM_OBJ.from] : (MV.mode === 'rig' ? items.find((it) => it.o.creature || it.o.joints) : null);
    const centerAt = (Fs) => {
      if (!tgtIt || !tgtIt.o.g) return lookC;
      apply(S(Fs)); ctx.world.updateMatrixWorld(true);
      const bb = new THREE.Box3(); boxNoFx(tgtIt.o.g, bb);
      const cc = bb.isEmpty() ? new THREE.Vector3(...lookC) : bb.getCenter(new THREE.Vector3());
      return [cc.x, cc.y, cc.z];
    };
    const built = CM.buildKeys(MV, {
      THREE, lookC, tb, spanR, d0, az0, el0, camFov, OFF, N, ease, CAM: CAM_OBJ, ptAt, centerAt,
      rig: MV.mode === 'rig' ? CM.rigAnchors(THREE, fromIt, lookC) : null, fallback: CAM_TABLE && CAM_TABLE.fallback,
    });
    keys = built.keys;
    if (built.focus !== undefined && CAM_OBJ.focus === undefined) camFocusSpec = built.focus;   // macro: nét ngay mặt trượt
    CAM_BLUR = CM.blurWindow(MV, keys);
    CAM_HH = CM.handheldSpec(CAM_TABLE, MV, CAM_OBJ);
    camDist = d0;
  } else {
    const box = new THREE.Box3(), tmp = new THREE.Box3(), cards = [];
    const samples = physOn ? [0, 0.25, 0.5, 0.75, 1] : [0, 0.5, 1];      // vật lý: vật bay/nảy giữa shot cũng phải lọt khung
    for (const f of samples.map((s) => S(OFF + Math.round(s * (N - 1))))) {
      apply(f).forEach((a) => cards.push(a));
      ctx.world.updateMatrixWorld(true);
      items.forEach((it) => { if (it.p.frame !== false && it.o.g && it.o.g.visible) { boxNoFx(it.o.g, tmp); if (!tmp.isEmpty()) box.union(tmp); } });
    }
    for (const a of cards) box.union(new THREE.Box3(new THREE.Vector3(a.x - 0.45 * a.s * 2.25 / 2, a.y, a.z - 0.1), new THREE.Vector3(a.x + 0.45 * a.s * 2.25 / 2, a.y + a.s * 2.25, a.z + 0.1)));
    if (box.isEmpty()) box.set(new THREE.Vector3(-0.5, BASE, -0.5), new THREE.Vector3(0.5, BASE + 1, 0.5));
    const PRESETS = {
      three_quarter: { elev: 18, azim: 32, orbit: 6 },
      diorama: { elev: 25, azim: 34, orbit: 7 },
      side: { elev: 12, azim: 52, orbit: 4 },
      hero_low: { elev: 7, azim: -20, orbit: 5 },
      front: { elev: 10, azim: 0, orbit: 6 },
      ecu_macro: { elev: 8, azim: 18, orbit: 4, margin: 0.82, fov: 32, push: 0.14 },
      low_hero: { elev: 4, azim: -24, orbit: 10, margin: 1.04, fov: 35, push: 0.12 },
      tracking_low: { elev: 7, azim: 42, orbit: 5, margin: 0.94, fov: 36, push: 0.10 },
      over_shoulder: { elev: 12, azim: -48, orbit: 6, margin: 1.0, fov: 36, push: 0.10 },
      dolly_zoom: { elev: 11, azim: 14, orbit: 5, margin: 1.02, fov: 30, fovEnd: 44, push: 0.22 },
    };
    const PF = P.frame || {};
    const pr = (PF.preset && PRESETS[PF.preset]) || {};
    // Nếu không ép preset/azim/elev → luân phiên góc máy điện ảnh tất định theo thứ tự shot (ctx.job.index / shot)
    let autoVar = {};
    if (!PF.preset && PF.azim === undefined && PF.elev === undefined) {
      const rawIdx = ctx.job && ctx.job.index;
      let idx = null;
      if (typeof rawIdx === 'number' && Number.isFinite(rawIdx)) idx = Math.abs(Math.floor(rawIdx));
      else if (Array.isArray(rawIdx) && typeof rawIdx[0] === 'number') idx = Math.abs(Math.floor(rawIdx[0]));
      else if (ctx.job && typeof ctx.job.shot === 'string') {
        const m = ctx.job.shot.match(/(\d+)/);
        if (m) idx = parseInt(m[1], 10);
      }
      if (idx !== null) {
        const AUTO_ANGLES = ['low_hero', 'three_quarter', 'tracking_low', 'over_shoulder', 'ecu_macro', 'diorama'];
        autoVar = PRESETS[AUTO_ANGLES[idx % AUTO_ANGLES.length]] || {};
      }
    }
    // Nếu nhân vật chạy dọc trục -Z (quay lưng khỏi máy) và chưa ép góc → tự xoay 3/4 để thấy dáng + mặt thay vì nhìn lưng
    let smartAz = {};
    if (PF.azim === undefined && !pr.azim && !autoVar.azim && !((SET && SET.frame) || {}).azim) {
      const away = items.some((it) => {
        if (!it.o.creature || it.keys.length < 2) return false;
        const a = pose(it, 0).at, b = pose(it, N - 1).at;
        return (b[2] - a[2]) < -0.5 && Math.abs(b[0] - a[0]) < 0.6;
      });
      if (away) smartAz = { azim: 34, elev: 16 };
    }
    // Tôn trọng Grid 3 tầng (Zone C phụ đề ở đáy 9:16): tự tăng footroom khi captions bật để chân nhân vật/bệ diorama ở trên y = 1280
    const captionsOn = ctx.job.captions_on !== false;
    const gridStage = (ctx.job.layout_grid && ctx.job.layout_grid.stage) || [390, 1240];
    const Href = ctx.job.height || 1920;
    const defFoot = captionsOn ? Math.max(0.22, Math.min(0.32, (Href - (gridStage[1] || 1240)) / Href - 0.06)) : 0;
    const defHead = captionsOn ? 0.16 : 0.2;
    const F = { elev: 10, azim: 0, margin: 1.15, push: 0.08, orbit: 6, fov: 38, headroom: defHead, footroom: defFoot,
      ...((SET && SET.frame) || {}), ...autoVar, ...smartAz, ...pr, ...PF };
    const hr = Math.max(0, Math.min(0.4, F.headroom || 0));
    const fr = Math.max(0, Math.min(0.4, F.footroom || 0));
    if (hr + fr > 0) {
      const hgt = box.max.y - box.min.y;
      const denom = Math.max(0.35, 1 - hr - fr);
      box.max.y += hgt * hr / denom;
      box.min.y -= hgt * fr / denom;
    }
    const c = box.getCenter(new THREE.Vector3()), sz = box.getSize(new THREE.Vector3());
    const vt = Math.tan(F.fov * Math.PI / 360), ht = vt * 9 / 16;
    const d = Math.max((sz.x / 2) / ht, (sz.y / 2) / vt) * F.margin + sz.z / 2;
    const followIt = F.follow ? items.find((it) => it.id === F.follow) : null;
    const c0 = followIt ? new THREE.Vector3(...pose(followIt, 0).at).setY(c.y) : c;
    const c1 = followIt ? new THREE.Vector3(...pose(followIt, N - 1).at).setY(c.y - sz.y * 0.02) : new THREE.Vector3(c.x, c.y - sz.y * 0.02, c.z);
    const at = (center, az, dd) => [center.x + dd * Math.sin(deg(az)) * Math.cos(deg(F.elev)), center.y + dd * Math.sin(deg(F.elev)), center.z + dd * Math.cos(deg(az)) * Math.cos(deg(F.elev))];
    const fovEnd = F.fovEnd !== undefined ? F.fovEnd : (F.fov - 1);
    keys = [{ f: OFF, pos: at(c0, F.azim - F.orbit / 2, d), look: [c0.x, c0.y, c0.z], fov: F.fov },
      { f: OFF + N - 1, pos: at(c1, F.azim + F.orbit / 2, d * (1 - F.push)), look: [c1.x, c1.y, c1.z], fov: fovEnd, ease: 'smooth' }];
    camDist = d; camFov = F.fov;
    // ---- vòng 21 + B5: frame.dive {of, part, u, dist, fov} hoặc inside_view nhắm vào cơ quan focus của prop `body`
    const bodyFocusIt = !F.dive && P.inside_view ? items.find((it) => it.o && it.o.getOrganWorldPos && it.p.focus) : null;
    const DV = F.dive || (bodyFocusIt ? { of: bodyFocusIt.id, part: bodyFocusIt.p.focus, u: 0.45, dist: 0.52, fov: 30 } : null);
    const diveIt = DV && DV.of ? items.find((it) => it.id === DV.of) : null;
    if (diveIt && diveIt.o.g) {
      const fEnd = OFF + N - 1, fStart = OFF + Math.round(Math.max(0.05, Math.min(0.95, DV.u ?? 0.62)) * (N - 1));
      apply(S(fEnd)); ctx.world.updateMatrixWorld(true);
      const bb = new THREE.Box3(); boxNoFx(diveIt.o.g, bb);
      if (!bb.isEmpty() && fEnd > fStart) {
        const part = DV.part || 'head', cc = bb.getCenter(new THREE.Vector3()), sz = bb.getSize(new THREE.Vector3());
        const FR = { head: 0.86, eye: 0.88, top: 0.98, brain: 0.92, chest: 0.66, heart: 0.64, belly: 0.5, center: 0.5, thigh: 0.3, feet: 0.05 };
        let P0 = new THREE.Vector3(cc.x, bb.min.y + sz.y * (FR[part] ?? 0.5), cc.z);
        const organPos = diveIt.o.getOrganWorldPos ? diveIt.o.getOrganWorldPos(part) : null;
        if (organPos) P0.copy(organPos);
        const headish = !organPos && ['head', 'eye', 'brain', 'top'].includes(part);
        const hm = diveIt.o.joints && diveIt.o.joints.headMesh;       // con vật/người thủ tục: đầu thật (không đoán theo hộp)
        let rH = sz.y * 0.09;                                          // bán kính đầu ≈ 1/11 chiều cao (người nộm)
        if (hm && headish) { hm.getWorldPosition(P0); const hb = new THREE.Box3().setFromObject(hm), hs = hb.getSize(new THREE.Vector3()); if (!hb.isEmpty()) rH = Math.max(hs.x, hs.y, hs.z) / 2; }
        const endPos = new THREE.Vector3(...keys[keys.length - 1].pos), dir = endPos.clone().sub(P0).normalize();
        if (part === 'eye') P0.add(dir.clone().multiplyScalar(rH * 0.85));   // mắt nằm trên mặt đầu hướng về máy
        const fovEnd = DV.fov ?? Math.max(18, F.fov * 0.72), lens = Math.tan(13.5 * Math.PI / 180) / Math.tan(fovEnd * Math.PI / 360);
        const unit = headish ? rH : sz.y * 0.12;                      // thân: theo chiều cao vật (ngực ≈ nửa thân trên lọt khung)
        const mult = { eye: 3.0, head: 5.5, brain: 5.0, top: 5.5, chest: 4.0, heart: 3.5, belly: 4.0, center: 6.0, thigh: 3.2, feet: 4.0 }[part] ?? 5;
        const dist = DV.dist ?? Math.max(0.05, unit * mult * lens);
        const pos = P0.clone().add(dir.multiplyScalar(dist)), mid = MO.camFromKeys(keys, fStart, { creep: 0 });
        keys = [keys[0], { f: fStart, pos: [...mid.pos], look: [...mid.look], fov: mid.fov, ease: 'smooth' },
          { f: fEnd, pos: [pos.x, pos.y, pos.z], look: [P0.x, P0.y, P0.z], fov: fovEnd, ease: 'easeIn' }];
      }
    }
  }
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
    .map((p) => p.text).concat((P.overlay2d || []).map((o) => o.text))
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
  // PHẦN T2 + T3: Dựng tường module dày chi tiết (InstancedMesh) + màn hình/biển trong cảnh khi `greeble_wall` hoặc `detail_set` bật
  const GREEBLE_SPEC = P.greeble_wall || ((P.detail_set && !IS_INSIDE_SHOT && String(P.set || '') !== 'black')
    ? { kit: P.set || 'lab', seed: 42 } : null);
  const GREEBLE_RES = GREEBLE_SPEC
    ? buildGreebleWall(ctx, {
      ...(typeof GREEBLE_SPEC === 'object' ? GREEBLE_SPEC : { kit: String(GREEBLE_SPEC) }),
      baseY: BASE,
      diegetic: P.diegetic || [],
      cfg: ctx.job && ctx.job.greeble_sets,
    })
    : null;
  // ---- vòng 28 (WP-2) + PHẦN H2/H5/T1: preset ánh sáng có tên + color script (H2) + khí quyển theo shell (H5) + detail_dark/bright (T1)
  const AD_CFG = (ctx.job && ctx.job.art_direction) || null;
  const SHELL_KEY = String(P.shell || (P.location_spec && P.location_spec.shell) || '').toLowerCase();
  const SHELL_ATMO = (AD_CFG && SHELL_KEY && AD_CFG.atmosphere_by_shell && AD_CFG.atmosphere_by_shell[SHELL_KEY]) || null;
  let effectiveRigSpec = P.light_rig || null;
  if (!effectiveRigSpec && (GREEBLE_RES || (ctx.look && (ctx.look.kind === 'detail_dark' || ctx.look.kind === 'detail_bright')))) {
    effectiveRigSpec = (ctx.look && ctx.look.kind === 'detail_bright') ? 'detail_bright' : 'detail_dark';
  }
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
  const LIGHT_RIG = (effectiveRigSpec || P.light_sweep) ? buildLightRig(ctx, effectiveRigSpec, P.light_sweep) : null;
  // PHẦN H5: tự bật hạt bụi trong luồng sáng (W4) + tiền cảnh thật từ đồ set dressing (không phải thanh giả)
  const atmoDust = [];
  if (SHELL_ATMO && SHELL_ATMO.dust_motes > 0) {
    const dustG = new THREE.Group();
    const dMat = new THREE.MeshBasicMaterial({
      color: ctx.C(SHELL_ATMO.shaft_color || '#FFE8C2'), transparent: true, opacity: 0.42, depthWrite: false,
    });
    const dGeo = new THREE.SphereGeometry(0.014, 6, 6);
    const dn = Math.min(32, Number(SHELL_ATMO.dust_motes) || 14);
    for (let di = 0; di < dn; di++) {
      const m = new THREE.Mesh(dGeo, dMat);
      const sx = ((Math.sin(di * 12.9898) * 43758.5453) % 1);
      const sy = ((Math.sin(di * 78.233) * 43758.5453) % 1);
      const sz = ((Math.sin(di * 39.425) * 43758.5453) % 1);
      m.userData = { bx: (sx - 0.5) * 3.2, by: BASE + 0.4 + Math.abs(sy) * 2.2, bz: (sz - 0.5) * 2.6, ph: di * 0.7 };
      m.position.set(m.userData.bx, m.userData.by, m.userData.bz);
      dustG.add(m);
      atmoDust.push(m);
    }
    ctx.world.add(dustG);
  }
  if (!placeFg && AD_CFG && P.foreground_prop && !IS_INSIDE_SHOT) {
    // Tiền cảnh thật (khung cửa / lá cây / mép bàn / cột đèn) đặt lệch góc trên-bên, không che vật chính & Zone C
    const fgKind = String(P.foreground_prop);
    const fgG = new THREE.Group();
    const fgCol = fgKind.includes('leaf') || fgKind.includes('branch')
      ? '#1E3A24' : (fgKind.includes('desk') ? '#3A2A1E' : '#181E2B');
    const fgMat = new THREE.MeshStandardMaterial({
      color: ctx.C(fgCol), roughness: 0.85, metalness: 0.1, transparent: true, opacity: 0.82,
    });
    if (fgKind.includes('leaf') || fgKind.includes('branch')) {
      for (let li = 0; li < 3; li++) {
        const leaf = new THREE.Mesh(new THREE.SphereGeometry(0.11, 8, 6), fgMat);
        leaf.scale.set(1.5, 0.45, 0.22);
        leaf.position.set(li * 0.08 - 0.06, 0.16 - li * 0.06, 0);
        leaf.rotation.z = -0.35 + li * 0.28;
        fgG.add(leaf);
      }
    } else {
      const post = new THREE.Mesh(new THREE.BoxGeometry(0.12, 0.72, 0.08), fgMat);
      post.position.set(0, 0.12, 0);
      fgG.add(post);
    }
    fgG.userData = { fgSide: P.foreground_side === 'right' ? 1 : -1, realForeground: true };
    ctx.world.add(fgG);
    placeFg = fgG;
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
  const camAt = (F) => {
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
      greeble: GREEBLE_RES ? GREEBLE_RES.stats : null,
      isInsideShot: IS_INSIDE_SHOT,
      bodyBright: BODY_BRIGHT,
      bgColor: brightBgColor,
    },
    objectOf: (id) => { const it = items.find((x) => x.id === id); return it && it.o.g; },   // test/công cụ: group 3D của prop
    overlay2d: effectiveOverlay2D,
    texts,
    frame(f) {
      const F = OFF + f, fs = S(F);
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
      let flash = 0;
      for (const k of flashes) { const d = f - k.f; if (d >= 0 && d < k.n) flash = 0.9; else if (d >= k.n && d < k.n + 3) flash = Math.max(flash, 0.6 * (1 - (d - k.n + 1) / 4)); }
      let dof = P.dof ? { ...P.dof } : { focus: camDist, cinf: 0 };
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
      if (P.story_film && dof && dof.cinf > 0) dof = { ...dof, cinf: Math.min(dof.cinf, Number(P.dof_cinf_max ?? 2.2)), near: Math.min(dof.near ?? 1, 1) };
      const sx = twinSeam(F);
      const twin = sx === null ? null : { x: sx, a: objsOf(P.twin.a), b: objsOf(P.twin.b), line: P.twin.line };
      return { cam, actors, flash, dof, twin, lightRig, ...(CAM_BLUR && F >= CAM_BLUR[0] && F <= CAM_BLUR[1] ? { blur: true } : {}),
        bgColor: brightBgColor, fogColor: brightFogColor, dayLight: brightDayLight,
        shadowAt: P.shadow_at ? [P.shadow_at[0], P.shadow_at[1] + BASE, P.shadow_at[2]] : cam.look,
        shadowExt: P.shadow_ext ?? Math.max(3, camDist) };
    },
  };
}
