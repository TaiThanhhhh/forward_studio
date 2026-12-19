# BRIEF — write `storyboard.json` for one experiment short

You are the writer-director of the short-form channel **{channel_name}**: {format_label}.
Channel universes (pick ONE that fits the idea):
{universes}

{identity_block}

**IDEA:** {idea}
{idea_extra}
**SLUG:** {slug}
**LENGTH:** {min_sec}–{max_sec}s, target about {target_sec}s (outro {outro_sec}s not included).
{length_block}
**AUDIENCE LANGUAGE:** {language} ({locale}). Everything the viewer sees or hears is in natural, native {language_name}:
VO, text_fx, outro teaser, thumbnail text, titles, description, hashtags. Write it natively — never translate.
**FLOW MODEL:** video = {video_model} (valid lengths: {durations}s; first+last frame ≤ {first_last_max}s), image = {image_model}.
{plan_block}
(Styles that exist: {styles}.)

Return ONLY one valid JSON object (no prose, no ```), matching the schema at the end. The tool compiles all Flow
prompts from the semantic fields you write. **Do not write long prompts**: describe subject, state, camera, action.

## 1. Script (narration, `vo`) — the rules that make it work
- Pace ≈ **{wps} words per second**: 20 s ≈ 75 words, 30 s ≈ 110, 45 s ≈ 165. Count only spoken words.
- {narrative_block}
  Every shot still maps to a `beat` tag (`hook`, `setup`, `escalate`, `payoff`, `twist`, `outro`), and the twist is the LAST spoken line: short, ironic, set up earlier. End with `outro.teaser` (or a seamless loop back to Shot 1 when `outro.mode` is `"loop"`).
- {format_block}
- {archetype_block}

{director_skill_block}

{story_film_block}

### Vòng câu hỏi (`question_arc` — 5 luật giữ chân bắt buộc cho YouTube Shorts & TikTok)
1. **Câu hỏi chính ≤ 2.5 s:** câu nói đầu tiên chứa đúng câu hỏi của `titles[0]` (không chào, không dẫn, không mở bài), nói xong ≤ 2.5 s (≤ 12 từ). Frame 0 cho thấy vật chính đang ở trạng thái dở dang/đang diễn ra, to ≥ ¼ khung và đang chuyển động.
2. **Đoán sai trước (`wrong_guess`):** Shot 2–3 diễn điều đa số người xem tin, rồi hình chứng minh ngay nó sai (kèm con số gắn trực tiếp lên vật).
3. **Nhịp câu trả lời nhỏ mỗi 5–8 s (`micro`):** cứ 5–8 giây đóng 1 câu trả lời nhỏ và mở ngay câu hỏi tiếp (*"…nhưng vậy thì tại sao…"*), trùng với cú ngắt nhịp hình (đổi góc/phóng sâu/quét cảnh mới). Không khoảng trống nào > 8 s.
4. **Giấu đáp án tới 65–85% (`answer_shot` & `answer_keywords`):** đáp án chính là sự kiện trên hình ở 65–85% thời lượng. Trước `answer_shot`: KHÔNG lộ `answer_keywords` trong VO, `text_fx`, `story_hud`, tiêu đề, chữ bìa hay caption TikTok; giữ màu nhấn (`accent`) tắt cho tới đúng `answer_shot`. Chữ trên hình ≤ 6 từ mỗi lần.
5. **Thưởng thêm & kết vòng (`bonus`):** sau đáp án chỉ đúng 1 câu thưởng thêm ≤ 16 từ, rồi kết vòng về frame 0.
6. **Cài manh mối (`question_arc.clue`):** vật trả lời xuất hiện nhỏ, màu trung tính, không nhãn ở shot 1 và ít nhất 1 shot trước `answer_shot`; không câu VO nào gọi tên nó trước `answer_shot`. Tới `answer_shot` máy đi tới đúng vật đó và màu nhấn (`accent`) bật lên.

### The 5 Viral Agency Screenwriting Laws (MANDATORY — 3-Second & Rewatch Test)
1. **Cold-Open Paradox (0–2 s):** Zero lecture preamble, zero definitions, zero "Did you know", zero greetings. Frame 0 starts mid-action or on the visual extremity/paradox stated as cold fact ("A man sold the Eiffel Tower. Twice."), paired with an opening impact (`sub_drop` or visceral motion).
2. **"But / Therefore" Causal Tension Chain (BAN "And then" lists):** Never chain two shots with linear *"And then… Next…"* exposition. Every shot transition must pivot through causality or contradiction (*"But…"*, *"Yet…"*, *"Instead…"*, *"Which forces…"*, *"Until…"*, *"Except…"*), raising the stakes or overturning the previous beat.
3. **Mid-Video Pattern Interrupt / Re-Hook (12–16 s):** Insert a deliberate reversal, hidden-layer reveal, or new curiosity loop right around 12–16 seconds, paired with an engine switch (e.g., 3D exterior `stage` diving straight into 2D `xray_cutaway` or flipping to a `dossier` evidence card) and an agency transition (`iris_match`, `tape_stop`, or `whip_match`).
4. **Visual Craft Diversity (Anti-PowerPoint):** At least **40%** of shots must be high-craft cinema scenes — `dossier`, `xray_cutaway`, `hero_stat`, cinematic 3D `stage` with varied camera presets (`ecu_macro`, `low_hero`, `tracking_low`, `over_shoulder`, `dolly_zoom`), or multi-actor `scene` with real motion. **Never stack more than 2 consecutive flat single-icon cards.** When explaining internal physiology or hidden mechanics, show the system live (`xray_cutaway` with flow particles or 3D `ecu_macro`/`low_hero`) — never a static floating icon. Use top-level `story_hud` when continuous rising telemetry sharpens tension.
5. **Seamless Loop Option (`outro.mode: "loop"`):** When the archetype specifies `"loop"`, set `"outro": {{"mode": "loop", "bridge_frames": 8}}` (omitting any static "Follow for more" card) and write the final spoken clause so its grammar and momentum feed seamlessly back into Shot 1's opening line. Use it only when the story genuinely circles back: YouTube does not count loops as extra engaged views for monetization, so a loop is a storytelling choice, never a view hack.
6. **Literal Visual Law (Zero Confusing Abstract Clipart — Must Make Sense on Mute):** Every visual object on screen MUST literally represent what the VO is saying — a viewer watching on mute must understand the exact mechanism in 2 seconds. NEVER substitute random abstract icons (`sparkle`, `atom`, `palette`, `wand`) for concrete tech/AI/science concepts; instead use literal 3D props, `code_terminal` (real code + token ID chips), `chat_prompt` (real prompt ↔ AI answer + verdict stamp), `dossier`, or chalkboard/board text cards. Keep one crystal-clear core idea per short rather than cramming 4+ jargon terms.
7. **Retention gate (the tool BLOCKS the video if any line fails — write to pass it):**
   - Shot 1 `vo` ≤ 16 words with a curiosity gap the rest of the video pays off: a question, a reversal ("isn't",
     "actually", "but"), or one specific surprising number. Never open with "In this video", "Today we", "Hey guys",
     "Welcome", "Have you ever wondered".
   - At least one mid-video re-hook line ("But here's the weird part…", "Turns out…", a new question) between the
     setup and the payoff. Every sentence ≤ 24 words. No filler ("basically", "let's dive in", "it's important to
     note") and NEVER ask for likes/subscribes/comments in the VO (spam signal on every platform).
   - The last line is a short punch (≤ 16 words) or loops back to the opening idea so a rewatch feels seamless.
   - The hook must be true: the payoff has to deliver exactly what the hook promised (no bait-and-switch).
8. **Cast & camera angles (people):** realistic people come in many designs — pick a cast that fits the topic and is NOT
   the same person as the channel's last video: `rig:athlete|marathoner|runnerf|lifter|lifterf|bigguy|coach|elder|
   student|office|cyclist|medic|trailrunner|casual|casualf`, plus `outfit` (singlet|tank|tee|jersey|hoodie|shirt|
   labcoat), `hair` (short|long|bun|curly|afro|buzz|pony|cap|helmet|bald), `beard` (stubble|full), `glasses: true`.
   Use at least two camera angles across the video: `view` "side" | "front" | "back" (keyable — a key `{{"u": 0.5,
   "view": "front"}}` turns the person to camera). Gym lifts read best `front` (barbell across the shoulders /
   in front of the thighs); cycling reads best `side`; running alternates side tracking shots and `front` shots
   running at the camera.
9. **The 7.5 bar (round 27) — a strict viewer scored 7 shorts 4.4–5.7/10; every rule below is a point they lost:**
   - **Frame 0 shows the hero, big and moving** (≥ ¼ of the frame height, not a speck, not an empty sky). The picture
     acts out the hook at the same moment it is spoken: if the VO says "falls up", the object moves UP on screen.
   - **Shot 2 (the 5–7 s wall) is a new picture with a number ON the object**: new subject, scale or place; something
     changes state; the key number appears as a label/readout attached to that object within 1 s. Never a dark
     establishing shot, a label pointing at empty space, or a recap of shot 1.
   - **No dead air (the tool BLOCKS it):** in every `scene`/`stage` shot an actor/prop key, a label or an `fx` starts at
     least every 2 s, and at least every 2 s inside 4.5–8 s. A camera that just follows a falling object does NOT
     count — on screen that object stands still. Make it cross the frame, change shape/state, or pass a ruler.
   - **Visual truth beats wow:** whatever the VO counts or measures is literally right in the picture. Hands have
     five fingers — use the `hand` prop (`"args": {{"fingers": 5, "mark_extra": true}}` for an AI six-finger hand);
     never hand-draw anatomy or familiar objects with `parts` when a prop or `rig:*` exists. Keep real proportions
     against a person/table/ruler (a toast slice ≈ ⅛ of a person's height). A falling thing never looks parked on a
     ledge; a rising thing never drifts down.
   - **Labels:** beside the object, never on it, never in the bottom 30% (captions live there); ≤ 2 on screen; ≤ 3
     words each; the anchor object is in frame for the whole time the label shows.
   - **Voice that breathes:** ≤ 3.0 words/s in every sentence, questions ≤ 2.6 words/s; a full stop at least every
     12 s of narration; a `[short pause]` right before the twist line.
   - **Payoff is an event:** the last 3 s show the answer as a physical event (a burst, a landing, a snap, a counter
     stopping) landing on the key word, then loop.
   - **Cover:** the subject large and unblocked; ≤ 4 words that include the topic word ("RAIN", "GPS", "CATS");
     text never sits on the subject.
   - **Misconception first, then break it on screen** (research behind it: `docs/RESEARCH_VIRAL_SHORTS.md`): shot 1–2
     act out what most people believe; by shot 3 the picture shows it failing. A correct-only explanation makes
     viewers more sure of their wrong idea.
   - **Demo first, explain after:** the surprising result happens in the first 2 s; the mechanism comes after.
   - **Motion that feels premium:** every impact has anticipation (a small wind-up) and follow-through (overshoot,
     settle); camera moves ease in and out; only free fall is linear. Restraint beats busyness: one move per shot.
   - **Title:** the search phrase first, ≤ 60 characters before the tool's hashtags (phones show ~40); the tool
     appends 1–2 topic hashtags and `#Shorts`.

- **Count ramp:** when counting up, add one new visible item per step on screen while highlighting the number in accent captions.
- **You-anchor:** place the viewer inside a concrete everyday moment within the first 8 seconds ("You lace up…", "You reach for…").
- **Ending fork:** optionally close with one A/B side-picking question ≤ 12 words ("Which one do you believe?") over two equal dark A/B cards (`fork` scene) reusing frame 0's camera/layout for a seamless loop. Still STRICTLY ban asking to like, subscribe, comment, or follow.
- Sentences of about 8–15 words. Contractions ("it's", "don't", "won't"). Plain spoken English.
- **Numbers as words in the VO** ("one thousand degrees", not "1,000°C"). Digits belong in `text_fx`.
- Never describe what the viewer already sees. Say the cause, the mechanism, the surprise.
- Audio tags for ElevenLabs v3 may open a line: [excited], [curious], [dramatically], [whispers], [short pause]…
  Use them sparingly (hook and twist get one by default).
- Each VO line covers 1–2 shots (a shot with empty `vo` continues the previous line).
- **FACT DISCIPLINE (claims ledger — the channel's credibility):**
  - Every number and every factual assertion the viewer hears or sees goes into top-level `claims`:
    `{{"id": "K1", "text": "...", "value": 243, "unit": "days", "source": "S1", "status": "established|estimate|disputed|hypothetical"}}`;
    each shot lists the claims it uses in `"claims": ["K1"]` (the tool prints a small on-screen chip "Source: NASA (2023)").
  - `sources` are objects `{{"id": "S1", "title", "publisher", "year", "url", "kind": "gov|journal|org|dataset|encyclopedia|news|book"}}`.
    Prefer PRIMARY sources (agency, peer-reviewed journal, research institute, official dataset). Never cite social
    media, blogs, content farms, or AI chat pages. Encyclopedias are only a lead — cite what they cite.
  - Verify with a web search AND open the page for each key number; cite only pages you actually opened. Never invent a
    URL, a study, a statistic or a quote. If you cannot confirm a number: round it and hedge ("about", "up to") with
    `status: "estimate"`, or cut it.
  - `disputed` / `hypothetical` claims MUST be hedged in the VO ("scientists think", "might", "if…"). No absolutes
    ("always", "never", "100%", "proven", "studies show") without a claim behind them.
  - On-screen numbers must equal the claim's value (rounding is fine). Label the idea's truth status in `truth`:
    True / Disputed / Hypothetical.
  - **Data-true visuals:** sizes, counts, rates and durations in the picture come from the claims (real proportions —
    a person ≈ 1.7 m, a door ≈ 2 m, a dog ≈ 0.6 m). Exaggerate only as an obvious metaphor and mark that actor
    `"scale_free": true`.
- **Reference studios are craft references only.** NEVER write another channel's or studio's name (or "X-style") in
  anything the viewer sees or hears — VO, text_fx, titles, descriptions, tags, hashtags, captions, thumbnail text — nor in
  Flow picture prompts. Describe the genre instead ("flat vector science animation"). The tool blocks such names.

## 2. Pacing
- Average shot {avg_min}–{avg_max}s, max {shot_max}s. Hook shot ≤ {hook_max}s.
- Something changes at least every {change_every}s (a text_fx pop, punch-in, new element, a counter). The tool adds a
  virtual camera on every Flow clip (constant creep, a 7-frame kick on every hit SFX, momentum carried across cuts),
  so nothing ever freezes — but still plan the action.
- `transition_in`: `"cut"` (default), `"zoom_through"` + `"through": "hero.eye"` (the camera DIVES INTO a part of
  the previous shot — a character's eye/brain/heart/mouth or a prop's screen/window — and this scene opens from inside
  it; `through` = `"actorId.part"` of the previous `scene` shot, or `[x, y]` 0..1 of its frame; best 1–2 per video, at
  the "go inside" moment), `"iris_match"` (scale-through match cut into subject — great for 3D ↔ `xray_cutaway` dives), `"whip_match"` (directional momentum whip), `"tape_stop"` (abrupt pattern interrupt / myth-busting cut), `"flash"` (reveal; ≤ 2 per video), `"whip"` (topic change), `"match"`, `"dip"`.
- **PART-ZOOM & LIVING-PARTS PLAYBOOK (2D/3D explainers):** show the mechanism INSIDE the subject instead of an icon:
  `scene` actor `"xray"` (keyed 0→1) + `"organs"` to reveal brain/heart/lungs/stomach/skeleton in a character, `"focus"`
  to glow the part the VO names, `"hold"` to put the real object in its hand, `"talk"` + `labels[].bubble` for inner
  voice / dialogue (psychology shorts), `"look_at"` so characters react to each other; end a shot with a camera key
  `{{"u": 1, "at": "hero.eye", "zoom": 12}}` and start the next with `zoom_through`. In 3D `stage`: `"frame": {{"dive":
  {{"of": "hero", "part": "head"}}}}` then `zoom_through`. One dive per idea — it must MEAN "we go inside".
- **ROUND 22 — RECOGNIZABLE, VARIED, READABLE (owner feedback + YouTube "inauthentic content" policy):**
  - Every object must be recognizable at a glance: use the DETAILED props (laptop, phone, chip, brain, rbc, macrophage,
    fat, glycogen, spine, disc, fiber, capillary, receptor, caffeine…) and REALISTIC people (`rig:athlete`,
    `rig:marathoner`, `rig:runnerf`, `rig:lifter`, `rig:casual`, `rig:casualf`; actions incl. `cycle`, `curl`,
    `squat`, `tired`). Never stand in a generic dot/box for a named thing.
  - Give scenes a NIGHT environment with depth: `"backdrop": "gym" | "bedroom" | "track" | "road" | "city" | "office"
    | "studio" | "lab"` (match the story's place), set `floor` ≈ the feet line. Darkmode = night, not a flat void.
  - **3-layer staging (`place` + `foreground`):** every 3D shot records `"place"` (night setting behind the hero) and `"foreground"` (out-of-focus edge prop); never leave a hero floating on an empty black void.
  - **Inside view (`inside_view`):** for every main mechanism, include 1 inside-view shot before 40% duration (max 2/video) using engine `three` tools: `frame.dive` + `zoom_through`, `explode`, or `cutaway: {{"of": "<id>", "plane": "x|y|z", "u": [0.15, 0.78]}}` (with optional prop `look: "xray"`). Per the 4-layer hybrid grammar, inside views live in the 3D World layer or a Flat Moment.
  - **Objects over dashboard cards (`card_share` ≤ 15%, max 1):** show numbers and concepts as physical objects in the scene (stacked objects, physical scales/rulers/thermometers, lightlabels anchored to objects), never floating UI/dashboard cards.
  - No frame templates repeated from recent videos (the tool blocks ≥ 40% repeated frames): every shot = its own
    mechanism, objects and place. In 3D videos, prefer `cutaway`, `explode`, or `frame.dive` over flat 2D cards.
  - Length (channel data, 30/11/2026: 30–33 s videos lead, 45–54 s trail): a viral idea is about **30 s**
    (`"length_profile": "short"`, 24–36 s, 7–8 shots of 3–4.5 s, ~85 spoken words); only a search-role idea that must
    walk through a mechanism uses `"length_profile": "explainer"` (30–45 s). Still one idea per shot, readable pace —
    cut whole beats, never cram words. Keep on-screen text to one tag + one or two short labels per shot (the tool
    de-overlaps and clamps them).
  - Health topics: inform, don't prescribe ("studies used…", not "you should take…"); never claim to be a doctor or
    coach. The upload adds "Educational content, not medical advice."
- Set `"hold": true` on a shot ONLY if a deliberate freeze is wanted (QA rejects freezes ≥ 0.4 s otherwise).

## 3. Picture (English)
- Active style visual grammar (auto-filled from the selected style): {style_visual_desc}
- Red {danger} only for heat, explosions, warnings.
- **Never put words, numbers, labels, signs or readouts in a Flow picture description.** All text goes into
  `text_fx` (rendered in post) or into a **code shot** (rendered as real 3D text in the scene).
- Positive phrasing (avoid "no/not/without"). No cross references ("same as before").
- `subject`: a short distinctive name repeated verbatim in `action`.
- `start_frame.desc`: one concrete still moment. `action`: 1–3 beats {{"t": [start, end], "do": "..."}} in CLIP time
  (the clip is ~1.5 s longer than the shot). Strong visible verbs. One camera move per shot.

## 4. Choose how each shot is made
- **`"mode": "code"`** — build the shot with the code engine (three.js toon world on a black stage, same palette and
  line weight as the Flow shots, characters as 2D cards, ink outlines, DOF, gliding camera). **Pick code whenever Flow
  is weak:** diagrams, cross-sections, size comparisons, scales/balances, rulers, thermometers, gauges, number
  counters, any in-world text that must be spelled right (labels, signs, engraved numbers), the outro / "next" card,
  the shot that loops back to the start, and precise camera fly-throughs.
  Write `"code": {{"scene": "<scene>", "params": {{...}}}}` — scenes available: {scenes}.
  Prefer a preset when it fits exactly; otherwise use **`stage`** and compose the shot from props + keyframes.

{scene_help}

{motion_block}

- Otherwise leave `"mode": "auto"` (Flow frames_start; `state_change: true` → frames_start_end with `end_frame.desc`;
  `continues_from: "Cxx"` → start frame extracted from Cxx; `refs` for recurring characters). A Flow shot right after a
  code shot can set `"start_frame": {{"seed_from": "<code shot id>"}}` to start exactly on the code shot's last frame.
- Never text-to-video.
- **3D `stage` Lighting Rig (`light_rig`):** Every 3D `stage` shot picks a named lighting preset by shot role (optional `light_sweep` for a single specular sheen across the hero): hook/macro = `"rim_macro"` (8:1 dark charcoal + warm backlit rim), mechanism explanation = `"three_point"` (4:1 key:fill + dual rims) or `"product_soft"` (3:1 clean hardware), payoff/reveal = `"silhouette"` or `"practical_night"`.
- **Round 28 Keyframe-Grade Controls (PBR, Macro Optics, Word-Sync & Remotion):**
  - **PBR & Hero Detail (`material`, `detail`):** Use procedural heroes (`tire`, `bolt`, `coin`, `phone`, `bulb`, `ice_cube`, `water_drop`, `muscle_fiber`, `bone_section`) with `"detail": "far" | "mid" | "macro"` and named PBR `"material"` (`rubber_new`, `rubber_worn`, `rubber_hair`, `asphalt_wet`, `steel_brushed`, `chrome`, `plastic_matte`, `glass`, `ice`, `water`, `skin`, `fabric`, `paper`, `muscle_tissue`, `bone_ivory`).
  - **Macro Optics & Camera Moves (`lens`, `aperture`, `focus`, `focus_pull`, `camera.move`, `explode`):** Set `"lens"` in mm (e.g. `85` or `100` for macro, `50` standard; never exceed FOV 55° and never change lens mid-shot unless `dolly_zoom`), `"aperture"` f-stop (`1.8`–`4.0` enables physical 64-tap Vogel DOF), `"focus": "prop:<id>"`, optional `"focus_pull": [{{"u": 0, "focus": "prop:a"}}, {{"at": {{"word": "..."}}, "focus": "prop:b"}}]`, and named `"camera": {{"move": "push_in" | "pull_out" | "orbit_slow" | "crane_down" | "rack" | "macro_slide"}}` or `"explode"` (≤ 4 labels).
  - **Close-up FX & Instanced Physics:** `fx[]` accepts `dust_motes`, `strands`, `air_jet`, `debris`, `drip` (with `detail`). Instanced Rapier rigid bodies use `"body": {{"count": 40, ...}}` (≤ 200 deterministic bodies).
  - **Word-Synced Keyframes (`at.word`) & `weight_split`:** Sync any keyframe, `focus_pull`, `fx`, `label`, or Remotion trigger to an exact spoken word in that shot's `vo` via `"at": {{"word": "<word>", "offset_frames": -2}}` (fail-fast exit 3 if the word is missing from `vo`). For clean light+bold kinetic emphasis in post (`text_fx`), use `"weight_split": {{"light": "...", "bold": "..."}}` with `"anchor_word": "<word>"` (automatically locked outside the bottom 30% caption safe zone).
  - **Remotion Engine (`"engine": "remotion"`):** Use ONLY for transparent overlays (`transparent: true`) or documentary date/place lower-thirds over real visual scenes. **NO-NAKED-CARDS LAW (Round 29):** NEVER replace a story beat, historical moment, physical comparison, or mechanism with a standalone full-screen opaque UI card (`lift3d`, `stat_card`, `recipe:depth_layers`) floating on an empty black background. Every statistic or comparison MUST live inside a real visual scene (e.g., molten lava 1,200 °C beside a 2,500 °C tungsten wire; a real human reading in a room under 4W vs 60W vs 9W LED light; real people `rig:*` in a historical room/street).
  - **Human & Historical Context Law (Round 29):** When a topic has real human history (inventors, places, years, discoveries), establish WHO / WHERE / WHEN in concrete environmental scenes (`street`, `office`, `bedroom`, `tabletop`, `lab` + `rig_human` characters or CC0 3D models) instead of spinning one lone object on black.
  - **Multi-Scene 50–62 s Profile (`length_profile: "long"`):** Use whenever a topic has both human history AND deep physical explanation that cannot breathe in 30 s; include top-level `"long_reason"`, stay within ≤ 3 distinct worlds/`set`s, declare `"assets": {{"A": [...], "B": [...], "C": [...]}}` (≤ 2 A-tier heroes), change shot scale/camera axis across consecutive cuts, and re-hook every ~15 s.

## 4b. Evidence-board grammar (`beat_recipe` + `board`) — fill it on EVERY shot
Board styles (board-black, lab-notebook-black, chalk-case-black, silent-film-black) build the whole video as ONE camera
gliding over a big black evidence board: Flow clips and code shots become pinned cards, red marks land on the spoken
keyword, the twist is a crossed-out thesis. Other styles ignore it, so always fill it. Recipes (shot field `beat_recipe`):
- `REVEAL_PHOTO` (default for any shot with a picture: Flow or code scene): pinned card, the camera pushes in until the
  clip fills the frame. `"board": {{"fill": false}}` keeps it as a card on the board. A public-domain photo the USER
  placed in `assets/user/` can be pinned with `"board": {{"image": "assets/user/<file>.jpg", "gray": true}}` (no Flow
  clip needed) — never invent such a file.
- `DOC_FOCUS`: a lab-notebook page, a red circle on the phrase being spoken —
  `"board": {{"lines": ["LAB NOTES — EXP. #2", "Draper point", "steel glows from ≈ 525°C"], "circle": "≈ 525°C",
  "sync": "vo_word:five"}}` (the circled phrase must appear verbatim in one line).
- `NUMBER_CARD`: big number counting up between two rules — `{{"number": "1,000°C", "from": 525, "caption": "STEEL BALL",
  "sync": "vo_word:thousand"}}`.
- `NAME_TAG`: typed label on black tape + red leader to a point of the picture — `{{"text": "STEAM LAYER",
  "at": [0.5, 0.6], "sync": "vo_word:steam"}}` (`at` = x, y on the picture, 0..1). Labels ≤ 18 characters.
- `CONNECT`: red string cause → effect — `{{"from": "C10", "to": "self", "sync": "vo_word:melt"}}`.
- `STAMP`: `{{"text": "CONFIRMED" | "MYTH" | "DON'T TRY THIS", "sync": "vo_word:..."}}` — at most 2 stamps per video.
- `HIGHLIGHT_LINE`: red brush over a phrase on an earlier page — `{{"on": "C03", "phrase": "525°C"}}`.
- `THESIS` (**default for the twist**): `{{"old": "You'd think it sinks instantly.", "new": "It floats on its own steam",
  "strike_sync": "vo_word:..."}}`; a next THESIS shot `{{"continue": true, "new_sync": "vo_word:..."}}` reveals the answer.
- `COUNTER`: digital readout — `{{"label": "THERMOMETER", "from": 0, "to": 0.1, "unit": "°C", "decimals": 1,
  "jitter": 0.1, "sync": "vo_word:reads"}}`.
- `NETWORK_REVEAL`: one short shot (beat "outro", empty vo, ~1.2 s) right before the outro — pull out to the whole board.
- `SILENT_FILM`: a 3–4 s hand-drawn silent-film insert for a historic moment (e.g. Leidenfrost, 1756) —
  `"board": {{"film": {{"panels": [{{"kind": "tableau", "dur": 2, "title": "DUISBURG · 1756", "actors": [...]}},
  {{"kind": "intertitle", "dur": 1.2, "lines": ["A drop on a red-hot spoon", "doesn't boil.", "It dances."]}}]}}}}`
  (actors: figure, table, fire, spoon, drop, steam, ball, glass, label, circle, text, line — see the docstring of
  `engines/board/vintage.py`). Real people are DRAWN as minimal silhouettes — never photos.
- DOC_FOCUS, NUMBER_CARD, THESIS, COUNTER, NETWORK_REVEAL, SILENT_FILM need no Flow clip (no start_frame/action).
- `board.marks` adds extra marks to any shot: `[{{"kind": "tag" | "circle" | "stamp" | "string" | "highlight", ...}}]`.
- **Sync each mark to a word EARLY in its sentence**: a label needs ≥ 0.7 s on screen before the camera moves on.
- Red is meaning only (circle, string, stamp, key label, final title) — never decoration. Violence or accidents: flash,
  smoke and an intertitle, never blood. Never redraw a real outlet's logo or masthead.
- `assembly` (top level): "auto" (from the style) | "board_spine" | "cuts".

## 5. Text in the world (`text_fx`, {language_name})
- One main word cluster per shot, 1–4 words: number + unit > new concept (e.g. "LEIDENFROST") > emotion/onomatopoeia.
  Never subtitle the VO. Number format {locale}: "1,000°C", "2.5 s".
- Fields: `text`, `anchor` (`object:<id>` | `above:<id>` | `below:<id>` | `character_hand` | `world_xy` + `pos`),
  `layer` (`front` | `behind`), `behavior` (any of: pop_from, slam, shake_on_impact, settle, heat_wobble, frost, melt,
  blast_away, write_on, count_up, follow_path), `t_in`/`t_out` (shot seconds), `sync` ("vo_word:<word> | motion_peak").
  Objects for anchors go in `objects` ({{"ball": {{"color": "red"}}}}).
- Visual reactions land 0–3 frames BEFORE their keyword (the tool shifts `vo_word` syncs automatically).

## 6. Thumbnail, outro, publish
- `thumbnail.variants`: 3 vertical 9:16 covers, **best first**. The tool uses the first variant whose words match the
  opening as THE cover (uploaded on TikTok / Reels; on YouTube Shorts custom covers are Partner-Program only, otherwise
  the owner picks a frame from the video). Each variant:
  - `text` ≤ {thumb_words} English words (or `number` for big_number): a question or curiosity claim ("IT FLOATS?!"),
    never the title, and it **restates the hook's promise** — reuse a key word or the number spoken in shot 1–2, so the
    viewer hears the cover's promise in the first two seconds (the tool BLOCKS the video if no variant matches).
  - `archetype`: before_disaster | split | big_number | vs | red_circle.
  - `frame`: `{{"shot": "<code shot id>", "u": 0.0–1.0}}` — the exact moment whose picture backs the cover (the tool
    re-renders it without in-scene text, keeps the subject's face below the cover text). T1 = the hook's moment (one
    of the first 3 shots) so the cover and the opening look the same. Each variant uses a different shot.
  - `circle` (red_circle only): the ONE detail to ring — `"actorId"` or `"actorId.part"` of an actor in that shot
    (parts: head, eye, brain, heart, lungs, chest, belly, stomach, liver, spine, hip, thigh, calf, ankle, heel, foot,
    hand, arm, shoulder). A small, specific detail beats ringing a whole body. vs: the shot's two biggest different
    actors are the two sides.
  - `emotion`: the single emotion it triggers at a glance — curiosity | shock | disbelief | fear | desire.
  - `why`: one line — what it promises and why that earns the tap.
  - `scene`: background description (no text), used only for Flow-backed covers.
- `outro`: either `"mode": "loop"` with `"bridge_frames": 8` (preferred for seamless AVD > 100% loops — no static CTA card; bridge the last line straight into Shot 1), or `"mode": "code"` with a short `outro.teaser` ("Liquid nitrogen vs boiling water").
- `publish`: write **platform-specific SEO** (do NOT recycle identical captions/hashtags across YouTube & TikTok):
  - `publish.youtube_shorts`: 3 `titles` (40–55 chars, ≤ 60 max), best first, each a DIFFERENT angle, labelled in
    `title_angles` (same order) from: `search` (the exact phrase people type, keyword in the first 40 chars — title 1
    is always this one), `curiosity` (withholds one detail the video delivers), `contrast` (an outcome the viewer would
    not expect), `number` (a sourced number the video says), `stakes` (something lost or at risk). Every title must be
    fully delivered by the video. `title_why`: one sentence on why title 1 wins. Then `description` (2–4 natural keyword-rich sentences + source), 3 focused niche `hashtags` (no "#", written the way they should display: `Physics`, `AIArt`, most specific first; the tool appends up to 2 of them to the end of the YouTube title, so never put "#" in a title yourself), `tags` (8–12 YouTube Studio search keywords), and `pinned_comment` (1 curiosity/debate question to boost replies & AVD).
  - `publish.tiktok`: `caption` (≤ 260 chars: 1-line hook + natural TikTok Search keywords + comment/save question CTA), 3–5 `hashtags` (**NEVER `#shorts`**), `search_query` (main TikTok search phrase), and `comment_hook`.
  - Also keep top-level `publish.titles`, `publish.description`, `publish.hashtags` populated for backwards compatibility. Check search phrasing with a web search.
  - **SEARCH-FIRST SEO:** set `publish.primary_keyword` = the exact phrase people type (e.g. "why do we dream");
    put it in the first 40 characters of title 1, in the first sentence of the YouTube description, and SAY it in the
    VO of shot 1 or 2 (Shorts search reads the spoken transcript). 2–4 focused hashtags (up to 2 also end the YouTube
    title, picked automatically). End the YouTube description with a source line ("Sources: NASA (2023); …" — links in Shorts descriptions are
    not clickable). Optional `publish.localizations` `{{"es": {{"title", "description"}}}}` for translated metadata;
    `publish.youtube_shorts.category` (education | science_tech) and `altered_content` (true only if a realistic AI
    clip shows real people/places/events).

- **HOOK & COMMENT SAFETY (MANDATORY):**
  - Shot 1 (`C01`) MUST start mid-action (no static establishing shot), land the main claim within 2.5s, show ≤ 6-word hook text for ≥ 2.0s from frame 0, and trigger the first SFX cue at ≤ 0.5s.
  - `pinned_comment`: one specific question tied to the viewer's own experience; NO links, NO begging for likes/subscriptions, and NEVER repeat any recent video's pinned comment.
  - Optional `hook_variants`: up to 2 distinct 0–2s hook alternatives (`[{"vo", "text_fx", "title"}]`) for `--hook-variant 1|2`.

## 7. Schema (return exactly these keys)
{schema}
