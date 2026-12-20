# Flow Mode Reference (only when `uses_flow: true`)

- **FLOW MODEL:** video = `{video_model}` (valid lengths: `{durations}s`; first+last frame ≤ `{first_last_max}s`), image = `{image_model}`.
- **Never put words, numbers, labels, signs or readouts in a Flow picture description.** All text goes into `text_fx` (post) or into a `code` shot.
- Positive phrasing (avoid "no/not/without"). No cross-references ("same as before").
- `subject`: short distinctive name repeated verbatim in `action`.
- `start_frame.desc`: one concrete still moment. `action`: 1–3 beats `{{"t": [start, end], "do": "..."}}` in CLIP time (clip is ~1.5 s longer than shot). Strong visible verbs, one camera move per shot.
- Mode selection: `"mode": "auto"` (Flow `frames_start`; `state_change: true` → `frames_start_end` with `end_frame.desc`; `continues_from: "Cxx"` → start frame from Cxx; `refs` for recurring characters; `"start_frame": {{"seed_from": "<code shot id>"}}` after a code shot). Never text-to-video.
