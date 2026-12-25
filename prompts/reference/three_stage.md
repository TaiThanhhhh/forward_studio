# Three.js `stage` Reference

Read `engines/three/scenes/stage.js` header or inspect via `python studio.py dressing list` and `python studio.py assets search <term>` when authoring complex 3D shots.

## Core `stage` fields
- `set`: night environment (`apartment_night`, `rain_street`, `tabletop`, `street`, `track`, `gym`, `bedroom`, `fire_station`, `workshop`, ...). Avoid `black` unless `void_ok: true` (inside/cutaway/macro).
- `place` + `foreground`: 3-layer staging (background setting + edge prop); `set_opts` overrides set geometry.
- `light_rig`: `rim_macro` (8:1 hook/macro), `three_point` (4:1 mechanism), `product_soft` (3:1 hardware), `practical_night` (6:1 night scene), `silhouette` (12:1 reveal). Optional `light_sweep: true`.
- `lens` (mm, e.g. 50/85/100; FOV ≤ 55°), `aperture` (1.8–4.0 for DOF; capped in `story_film`), `focus: "prop:<id>"`, `focus_pull[]`.
- `props[]`: `{id, type, at, rot, scale, material, detail: "far"|"mid"|"macro", keys[], do[], body, fall, prop_actions[]}`.
  - Procedural heroes: `tire`, `bolt`, `coin`, `phone`, `bulb`, `ice_cube`, `water_drop`, `muscle_fiber`, `bone_section`, `finger`, `subpixel_grid`, `food_block`, `brain_v2`, `dish`, `water_molecules`, `retina_cones`.
  - Library models: `"type": "model:<name>"` (lookup with `python studio.py assets search "<term>" --limit 10`).
  - Characters: `card2d` or `creature` (`species`, `role`, `era`, `action`).
  - Data in light: `lightlabel`, `ruler`, `vector`, `band`, `arc`, `sign`, `text`.
- `camera`: `{move: "push_in"|"pull_out"|"orbit_slow"|"crane_down"|"rack"|"macro_slide", target: "prop:<id>"}` or `keys[]` (`{u|at, pos, look|look_at|follow|orbit}`).
- `frame`: `{preset: "ecu_macro"|"low_hero"|"tracking_low"|"over_shoulder"|"dolly_zoom", dive: {of, part}}`.
- `cutaway`: `{of, plane: "x"|"y"|"z", u: [0.15, 0.78]}`; `explode`: `{of, labels[]}`.
- `fx[]`: `dust_motes`, `strands`, `air_jet`, `debris`, `drip`, plus `time: [{u, rate}]` (story clock).
- Word sync: `"at": {"word": "<word>", "offset_frames": -2}` (fail-fast exit 3 if word missing from VO).

## Look `minimal-studio` (default, D-039) — one detailed model world, one continuous camera
Style `minimal-studio`: a finely detailed tabletop model on a charcoal stage with a soft warm halo. The camera never cuts: it glides from idea to idea, and that move IS the transition.
- **One take:** put the whole world in `takes: {"T1": {"set": "black", "floor": {"y": -0.14, "radius": 13}, "halo_of": "<main prop>", "props": [...], "flight": [...]}}`; every shot is `{"engine": "three", "scene": "stage", "params": {"take": "T1"}}`. Every key names its shot: `{"shot": "C03", "u": 0.4, ...}`.
- **Flight:** `flight: [{shot, u, look: [x,y,z] | of: "<id>" + index, look_offset, dist, elev, azim, subject: "<id>", fov: 30}]`. Arrive near `u` 0.4, drift slowly until `u` 0.95, then travel during the next shot's first third. `azim` adds up (go past 360, never jump back). Alternate close (`dist` 1.5–2.5), wide (9–17) and top views (`elev` 75–80). End on the first frame's camera so the Short loops.
- **Subject:** name what the camera looks at (`of` or `subject`); captions and checks follow it. Name a part with `subject_index` (an anchor of that model) when the shot is about that part. Keep it above y 1455.
- **Labels in a take:** start with `visible: false`, then key `visible`/`opacity` on and off; only what a sentence needs may be on screen, and its numbers must be in that shot's `claims`.
- **Replaying an event:** jump the track back within one frame while the thing is OUT of frame, or exactly at a cut (last value at `u: 1`, new value at the next shot's `u: 0`). Nothing may drift backward, float up or slide in view.
- **Real motion only:** things move by physics (`motion_laws.js`: drag, bounce, projectile), by human gait with a planted foot, or by visible machinery. No bobbing, pulsing or floating.
- **Backdrop:** give every take a real place: `"env": {"kind": "museum|gym|test_track|park|trail|stadium|skyfall|tunnel|home|sportlab|moon|fort|highway|rink"}` (crowds, trees, sky, buildings; settings in `config/environments.json`). Pick the place where the event really happens. Never put readable text in it.
- **Story places (cut, don't cram):** every object and backdrop must belong to the line being said. If a beat happens somewhere else, cut there: `"scenes": {"moon": {"env": {"kind": "moon"}, "halo_of": "drop"}, "home": {"env": {"kind": "home", "spot": "rug"}}}`, `"cuts": [{"shot": "C01", "scene": "moon"}, {"shot": "C09", "scene": "home"}]`, and tag props `"in": "moon"` (or a list; no tag = everywhere). The camera glides inside one place and cuts at the shot boundary, so give each place its own `flight` key at `u: 0`. Listing the same scene again makes a plain cut. A cup and a checklist belong on a kitchen table, never standing in a park. End where you began so the loop closes. `home` has spots `table|rug|stairs`.
- **Cuts between places (D-043):** *dive* (last key pushes into the thing, next place opens close on it), *match* (same shape, size, direction), or one *hidden cut* per film: `{"shot": "C08", "scene": "home", "via": "wipe", "dir": 1}`. Operator drift and the 180° shutter are automatic; `"cinema": false` in the take turns them off. `time: [{shot, u, rate}]` = slow motion.
- **Detail:** build the place, not one lonely object: ground with wear marks, edges, fences, trees, lamps, people for scale. Ready worlds: `road_ring` + `traffic_ring` (`sim: [{shot,u,t}]`, `fewer: {n, from, to, back}`), `throw_field {from, unit}`, `cannon {fire: {shot,u}}`; people `mannequin` (clothes, hands, shoes). Science models: `moon_drop`, `air_tube`, `book_drop`, `freefall_pair`, `wind_rider`, `gym_lift`, `nerve_rig`, `habit_path`, `morning_desk`, `hill_run`, `thigh_rig`, `column_row`, `seat_person` (stand up / cross legs / numb foot), `blood_body`, `nerve_press`, `ice_spin` (`seat: true` = swivel chair), `arm_walk` (`belt: true` = treadmill), `tug_line`, `ghost_bike` (`rider`, `belt`, `v`, `kick`; real bicycle equations), `skate_bike`, `cramp_runner`, `calf_rig` (tracks and anchors are listed at the top of each `engines/three/props/*_model.js`).
- **Framing:** subject 30–50% of the frame height, between y 430 and 1300 px (title above, captions below). Give `camera.look` + `camera.dist`: the engine then keeps your framing exactly.
- **Floor:** `floor_theme`: `plain|grid|throw_sector|court|ring_road|table|lanes`; `floor: {radius, span}`.
- **People:** `mannequin` poses add `throw`, `kick`, `sit` (use `value` 0→1 to play the move). Real recorded moves (D-042), set with `keys: [{shot, u, pose}]`; each plays at its real speed from that key: once and hold `clip:sit_down` (1.3 s), `clip:stand_up` (1.1 s), `clip:kneel_fix` (5.3 s), `clip:interact` (2 s), `clip:pick_up` (0.9 s); looping `clip:sit|sit_talk|talk|drive|dance`. Seats are 0.45 m high. The crowd uses recorded arms by default (`env.mocap: false` turns it off). Hold things with `attach: {to: "man", slot: "hand_r"}`.
- **Numbers in space** (every number must be in the shot's `claims` or `vo`; the linter blocks the rest):
  - `trajectory {v0 m/s, angle, h0 m, scale (units per metre), from, ghost, head:{r}, markers:[{at: apex|land|0..1, text, side}]}` drawn from the real formula; keys on `reveal`. Or `trajectory {of: "<prop>", from_u, fade}` to trace a moving prop. Two paths in one shot must share `scale`.
  - `angle_arc {at|of, a0, a1, r, text}` · `dimension {from, to, text, tick_dir, unit_m}` · `arrow_thin {of|at, dir, len, text}` · `aperture_ring {at, r, axis}` · `label_chip {of|at, text, side}`.
  - Show angles side-on (`azim` within ±10°), or they look wrong.
- **From above:** `camera.move`: `tactical_top` or `tactical_high`, with `focus_ring {of, r}`, `name_chip {of, text}`, `run_trail {of, sec}`, and `spotlight: [{u, ids, dim}]` to dim everyone else.
- **Traffic:** `traffic_ring {n, length_m, t0, t1 (simulated seconds), brake_at, mark:[car]}`; overlays anchor with `of: "ring", index: 0` or `index: "jam"`, `radial` = metres in/out.
- **Colours:** one accent plus `mean_a` / `mean_b`; everything else ivory or grey (`config/color_rules.json`).
- **Title:** `story_hud: {kind: "chapter", style: "title", steps: [{shot, text}]}`; captions `minimal_key`.
