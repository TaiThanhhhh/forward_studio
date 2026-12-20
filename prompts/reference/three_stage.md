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
