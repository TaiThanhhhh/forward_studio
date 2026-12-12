# ENGINEERING HANDOFF — Round 28 & Round 29 Pilot → Claude Code

> **Document Owner:** Antigravity (Gemini) → **Incoming Owner:** Claude Code (Opus)
> **Date:** 2026-12-12 (UTC+7)
> **Repository:** `C:\Users\lp\Desktop\forward_studio` (YouTube Shorts channel **"forward."**)
> **Active Branch:** `round-28-keyframe-grade` (branched from `round-27-quality-7-5` @ `348625f`)
> **Current HEAD:** `e7c859d486ef49c31b0c2e524fa5c0679f11a321` (+ this handoff commit)
> **Status:** All Round 28 WPs (`WP-0` → `WP-8`, `WP-R`, `WP-5a`, `WP-5b`) **COMPLETE & VERIFIED** · Round 29 Story-First Pilot (`WP-1` → `WP-5`) **RENDERED (0 RED QA)** · **Awaiting independent Claude `harsh-viewer` review & P0/P1 wrap-up.**

---

## 1. Non-Negotiable Guardrails (Read First)

1. **Languages:** Communicate with the owner in **Vietnamese**. All audience-facing content (VO, captions, titles, labels, `text_fx`, `post.md`, thumbnails) must be natural native **English**.
2. **Git & Release Boundaries:**
   - Work on `round-28-keyframe-grade` (or branch `round-29-story-cinema` from it if starting Round 29 formally).
   - **NEVER** merge to `main`, **NEVER** open a PR, **NEVER** upload/publish to YouTube without explicit owner confirmation.
   - **NEVER** touch untracked directory `ideas/body-myths-everyday-physics-surprises-and-how/`.
3. **IP & License Hygiene:**
   - **NEVER** install external skills/plugins from third-party repos.
   - **NEVER** copy code/assets from PolyForm Noncommercial (`video-talkcraft`, `anything2explainer`) or unlicensed repos (`lumreels`, `opus-5-5-86-styles-in-motion`, `codefilm-studio`).
   - **NEVER** purchase/register paid services automatically. Remotion is strictly confined to `engines/remotion/` via `engines/adapter.py` (`D-028-0`); license decision remains `"pending"` in `rights/ledger.json` until owner confirms team size ≤ 3.
4. **Honesty & Rendering Discipline:**
   - Use `TTS_PROVIDER=edge` for dev/benchmark renders; **never** pass `--dry-run` for real renders; **never** fabricate metrics or scores.
   - All `harsh-viewer` scores recorded so far were **self-roleplayed by Gemini** (explicitly tagged `"chấm bởi Gemini đóng vai"`). Independent review by Claude Code's real `harsh-viewer` subagent (`.claude/agents/harsh-viewer.md`) is **P0**.

---

## 2. Executive Summary & Commit Ledger (`348625f..e7c859d`)

14 clean conventional commits were landed on `round-28-keyframe-grade`:

| SHA | Scope | What Shipped |
|---|---|---|
| `42f92a0` | WP-0 | Open-source audit supplement (`cinematic-3d-video` MIT, `webgl-animation-skills` MIT, `video-shotcraft` Apache-2.0, `paper2video` MIT, `physicallybased.info`), `docs/ROUND28_GAP.md`, `docs/ROUND28_PROGRESS.md`. |
| `5d794a2` | WP-1 | `config/materials3d.json` (15 PBR materials), `engines/three/materials.js` (deterministic procedural normal/roughness), `engines/three/hero.js` (9 procedural heroes × `far`/`mid`/`macro`; 2,200 instanced tire strands = `0.264 s/f`). |
| `9624848` | WP-2 | `engines/three/lightrigs.js` (5 named presets + `light_sweep`), `vidlib/lightcheck.py` (4 metrics + inter-shot consistency; 5/5 presets `ok=True`, `0.0%` clip). |
| `93d9daa` | WP-3 | Physical `lens` (mm → 9:16 FOV), `aperture` (f-stop → pixel `cinf`), 64-tap Vogel DOF, `focus_pull`, 6 named `camera.move`, `explode`, `cinema_lint` `[L1]`–`[L6]`, Round 27 backlog #3 (`spine.py`/`core.js`/`beats.js`/`qareport.py`). |
| `415c6a6` | WP-4 | `vidlib/wordsync.py` (`at.word` → frame/`u` fail-fast exit 3), `textstyle.render_weight_split` + `textfx.py` (locked outside bottom 30% captions), allow `TTS_PROVIDER=edge` without `ELEVENLABS_API_KEY`. |
| `0ffc70b` | WP-5 | `engines/three/props.js` (`curlNoise3` + 5 macro FX: `dust_motes`, `strands`, `air_jet`, `debris`, `drip`), `engines/three/physics.js` instanced Rapier ≤ 200 bodies (`120 bodies × 60f = 204.3 ms`), `vent_escape` in `config/metaphors.json` (176 items). |
| `3be76df` | WP-R | 5th code engine **Remotion** isolated in `engines/remotion/` (`@remotion/cli@4.0.286`, 14/14 easing parity with `lib/motion`, local bundled fonts via `delayRender`, 6 compositions, `0.117–0.258 s/f`, graceful fallback to `html` if Node absent, `rights/ledger.json`). |
| `0fc6a6c` | WP-5a | `length_profile: "long"` (50–62 s, 12–16 shots), `retention.long_gate_check`, `cinema_lint` `[M1]`–`[M4]`, `ANIMATIC` + `disposeScene()` + `renderer.info.memory`, `--animatic` (exit 13) & `--sample` (exit 14). |
| `94b5281` | WP-5b | `motion` block added to all 84 `styles/*.json` + regenerated `styles/*.md`, `scripts/contact_sheet.py` (3×4 grid), `--sample` in `scripts/style_compare.py`. |
| `a8943cf` | WP-6 | Remaining 6 Round 27 backlog items (#1 6 rig actions + `skull`/`inner_ear` + x-ray skin tint; #2 `hook_motion_check`; #4 `spin_loop` `hold_at`/`rpm_keys` + `at: "alias_zero"`; #5 Edge 2.8 wps cap + ≥ 0.3 s pre-twist pause; #6 `ground` full-bottom fill; #7 `motion_yellow = 0.10`). |
| `42de853` | Fix | `wordsync.py` maps `at.word` → `u` inside keyframe dicts (preventing collision with 3D position `at: [x,y,z]`); continuous ambient motion + frame-0 presence across Remotion compositions. |
| `5dd3ca9` | WP-8 | Full doc updates (`SKILL.md`, `storyboard_brief.md`, `CLAUDE.md`, `HUONG_DAN.md`, `CHANGELOG.md` 4.8.0, `DECISIONS.md` D-028-1..4, `ARCHITECTURE.md`, `PERF.md` §5, `docs/ROUND28_REPORT.md`), `MotionRecipes.tsx` pre-split overlap fix, full 535-test sync (`atlas_import.py`). |
| `670c79f` | Fix | `vidlib/textstyle.py` (`normalize_weight_split`) + `vidlib/textfx.py` accept both dict (`{"light": "...", "bold": "..."}`) and list (`[["word", "light"], ...]`) `weight_split` formats. |
| `e7c859d` | R29 Pilot | `docs/ROUND29_STORY_MASTER_PROMPT.md`; 3-group `bulb` (`brass_base`, `filament_assembly`, `glass_dome`) + `thick` + blackbody `temp`/`flicker`/`darken`/`snap` channels (no fake flames!); bbox-anchored non-crossing `explode` in `stage.js`; **`NO-NAKED-CARDS`** law in `storyboard_brief.md` & `SKILL.md`. |

---

## 3. Critical Creative Pivot from Owner (12/12/2026)

> **READ THIS BEFORE WRITING ANY NEW STORYBOARD.** The owner reviewed 5 screenshots from our first 38.8 s Centennial Light draft (`why-a-1901-light-bulb-still-burns`) and gave crystal-clear creative direction documented in `docs/ROUND29_STORY_MASTER_PROMPT.md`:

1. **Story + History + Humans First:** Never reduce a rich science topic to "one spinning 3D object + text cards." Establish **WHO, WHERE, WHEN** with real human characters (`rig_human` / CC0 3D models) and environmental worlds (`street`, `office`, `bedroom`, `tabletop`, `lab`).
2. **`NO-NAKED-CARDS` Law:** **BANNED** to drop full-screen opaque Remotion UI cards (`lift3d`, `stat_card`, `recipe:depth_layers`) on black as standalone story beats. Numbers and comparisons must live inside physical scenes:
   - *Instead of a `2,500 °C` stat card* → put **Molten Lava (1,200 °C)** beside a **2,500 °C tungsten bulb** (2× hotter than lava!).
   - *Instead of 3 `depth_layers` bars* → put a **human reading in a dark bedroom** under 4W dim amber → 60W hot → 9W cool bright LED!
   - *Instead of a `lift3d` thesis card* → put **1924 Geneva executives** signing the 1,000-hr Phoebus cap → cut to a **3D physical balance scale** tipping Brightness vs Lifespan!
3. **Physical Accuracy Over Fake FX:** Never put flames/jets (`air_jet`/`fire`) on a sealed vacuum/inert-gas bulb. Use `bulb`'s new `temp` (blackbody color ramp), `flicker`, `darken` (NIST tungsten vapor glass darkening), and `snap` (arc flash + split coil cooling to dead grey).
4. **Clean Technical Dissections:** `explode` must separate named physical assemblies (`glass_dome`, `filament_assembly`, `brass_base`) along Y with bounding-box anchored leader lines that **never cross into an X**.
5. **Story-Driven Length:** Do not starve a historical+physics story to fit 30 s; use `length_profile: "long"` (50–62 s, ~140–155 spoken words) when the narrative genuinely requires it.

---

## 4. Verification Matrix (Last Verified State)

| Check | Command | Last Result |
|---|---|---|
| TypeScript (`engines/remotion/`) | `cd engines/remotion; npx tsc --noEmit` | **0 errors** |
| Python Lint | `python -m ruff check .` | **0 errors** |
| Full Unit Test Suite | `python -m unittest discover -s tests -t .` | **535/535 OK** (7 skipped) — re-ran 54/54 targeted (`test_round28`, `test_engines`, `test_compiler`) after `e7c859d` → **OK** *(re-run full 535 suite after next code edit)* |
| End-to-End Smoke | `python scripts/smoke.py three html remotion` | **exit 0** (all 3 pipelines run clean, no tracebacks) |
| Environment Doctor | `python studio.py doctor --no-browser` | **22 checks · 0 FAIL · 2 WARN** (`ANTHROPIC_API_KEY`, `rights/ledger.json`) |
| Metaphor Catalog | `python -m vidlib.motionplan check` | **OK (176 items)** |

---

## 5. Rendered Artifact Inventory (Gitignored Local Files)

All videos below were rendered **for real with `TTS_PROVIDER=edge`** (no `--dry-run`):

| Project / Artifact | Length / Size | QA Gate | `motiongate` | `policy` | Gemini Self-Roleplay Score *(Needs Real Claude `harsh-viewer`!)* | Notes |
|---|---|---|---|---|---|---|
| **`projects/the-1901-centennial-light-story/out/final.mp4`** *(Flagship R29 Pilot)* | 63.5 s · 31.85 MB | **0 RED** · 6 Y · 39 G | 6.5% rapid · 3.2% still | 0 errors *(36% overlap warning vs our own draft below)* | **8.4 / 10 (SHIP)** (`qa/round26/review/the-1901-centennial-light-story-r2.md`) | 11 scenes, 0 naked cards, full 1901–1976 human story + 3-part Y-explode + blackbody snap. Packed (`final.mp4`, `cover-9x16.jpg`, `post.md`, `captions.srt`). |
| `projects/why-a-1901-light-bulb-still-burns/out/final.mp4` *(Earlier R28 draft)* | 38.8 s · 18.21 MB | **0 RED** · 5 Y · 39 G | 5.7% rapid · 0.9% still | 0% repeat · 0 errors | **8.3 / 10** *(Owner rejected standalone Remotion UI cards → superseded by `the-1901-centennial-light-story`)* | Keep only for before/after reference or remove so it doesn't count in `policy.py` recent-10 window. |
| `projects/bench-tire-hairs/out/final.mp4` *(R28 Benchmark 1B)* | 36.2 s · 17.75 MB | **0 RED** · 4 Y · 41 G | 28.8% rapid · 2.8% still | — | **8.1 / 10** (vs pre-R28 A: **4.6 / 10**) | Paired with `qa/round28/ab.mp4` (6.55 MB) & `qa/round28/bench-tire-b-vs-ref.jpg`. |
| `projects/bench-slippery-ice/out/final.mp4` *(R28 Benchmark 2)* | 32.9 s · 13.23 MB | **0 RED** · 6 Y · 39 G | 5.9% rapid (Y) · 4.3% still | — | **7.6 / 10** *(honest < 8.0)* | Exposed `recipe:depth_layers` overlap (fixed in `MotionRecipes.tsx`). |
| `projects/bench-mold-long60/out/final.mp4` *(R28 Benchmark 3)* | 66.3 s · 34.37 MB | **2 RED** · 4 Y · 39 G | 21.6% rapid · 15.0% still | repeat vs tire | **7.8 / 10** | Proved `--animatic` (**74.6 s**) & full 60 s render (**5m 26s**). |

**Visual proof sheets already generated (ready for instant inspection):**
- R29 Flagship: `qa/_review/the-1901-centennial-light-story/final/sheet_3x4.jpg` · `hook.jpg` · `qa/round29/bulb-explode-check.jpg` · `qa/round29/bulb-heat-snap.jpg`
- R28 A/B & Probe: `qa/round28/probe/tire-compare.jpg` · `qa/round28/bench-tire-b-vs-ref.jpg` · `qa/round28/ab.mp4` · `qa/round28/bench-*-3x4.jpg`

---

## 6. Prioritized Backlog & Known Issues (Handoff Action List)

### P0 — Do First (Verification & Immediate Polish)
1. **Run Real Claude Code `harsh-viewer` Subagent (Blind → Forensic):**
   - Run independent review on `the-1901-centennial-light-story` (and optionally `bench-tire-hairs`) using `.claude/agents/harsh-viewer.md` and save to `qa/round26/review/<slug>-r3.md`.
   - Do **not** inherit Gemini's self-roleplay scores; treat them strictly as provisional.
2. **Fix C08 Label Crossing in `the-1901-centennial-light-story` (1-shot rerender, ~2 min):**
   - **Symptom:** In `#09` (`t=44.9 s`), when the camera pans right, `engines/three/scenes/stage.js:596` auto-flips `lbl_tung` (`TUNGSTEN 2,500 °C`) from right to left, causing its leader line to cross over `lbl_lava` (`MOLTEN LAVA 1,200 °C`).
   - **Root Fix (tool-level preferred):** Support explicit `no_flip: true` or `align: "center"` in `stage.js:560–605` (`placeLabel`) so dual side-by-side objects keep each label cleanly centered directly above its own object without crossing; then re-render only `C08`.

### P1 — Hardening & Missing Tests (Round 29 Tool Polish)
3. **Add Unit Tests for `e7c859d` & `670c79f`:**
   - Add tests in `tests/test_round28.py` (or new `tests/test_round29.py`) covering:
     - `textstyle.normalize_weight_split` (dict form + list form + empty).
     - `engines/three/hero.js` `bulb` 3-group names (`brass_base`, `filament_assembly`, `glass_dome`) + channels (`temp`, `flicker`, `darken`, `snap`) + no `Math.random(`.
     - `engines/three/scenes/stage.js` `explode` named `part` lookup & `Box3` center anchor.
4. **Investigate `rig_human` Horizontal Flip (`flip: true`):**
   - In `the-1901-centennial-light-story` C02/C05, `flip: true` on `rig:elder`/`rig:casual` (`view: "side"`) did not visually mirror the character to face left (worked around by using `view: "front"` on `exec2` in C05). Inspect `engines/html/beats.js` & `engines/html/rig_human.js` to confirm the canonical facing property (`dir` vs `flip` vs `facing`) and document or fix it.
5. **Automate `NO-NAKED-CARDS` Lint Warning:**
   - Add a `cinema_lint` warning/error in `vidlib/cinema_lint.py` when `direction == "measured_cinema"` and a shot uses `engine: "remotion"` (`lift3d`, `stat_card`, `recipe:depth_layers`) without `transparent: true`, preventing regression back to SaaS slide cards.
6. **Sync Docs When Round 29 Finalizes:**
   - Add `D-029-1` (`NO-NAKED-CARDS` + Story-First Documentary rule) to `docs/DECISIONS.md` and update `docs/CHANGELOG.md` + `docs/ROUND28_PROGRESS.md`.

### P2 — Owner Decisions & Operational Notes (Before Monetized Publishing)
7. **`rights/ledger.json`:** Owner must confirm `decisions.remotion_license` (`"pending"` → `"yes"` if individual/team ≤ 3; never auto-buy) and `decisions.edge_tts` (re-voice final chosen video with ElevenLabs `--tts-force` before monetized YouTube upload).
8. **Optional Whisper Upgrade:** `faster-whisper` is not installed on host (`whisper_available: False`; `wordsync` currently validates audio via RMS speech-onset check: `25 ms` median / `50 ms` max). Installing `pip install faster-whisper` automatically enables per-word ms verification (`≤ 40 ms`) with zero code changes.
9. **Clean Up Superseded Draft Before `policy` Gate:** Archive or delete `projects/why-a-1901-light-bulb-still-burns` once no longer needed for A/B comparison so `studio.py policy` does not count it as a prior published video overlapping with `the-1901-centennial-light-story`.

---

## 7. High-Value Tribal Knowledge & Gotchas (Read to Save Hours)

- **`at.word` vs 3D Position `at: [x,y,z]` (`vidlib/wordsync.py`):** In `stage.js`, `props[].keys[].at` is 3D world position `[x, y, z]`, whereas time is `u` (`0..1`). `wordsync.py` automatically converts `at: {"word": ...}` inside `keys[]`/`focus_pull[]`/`camera[]`/`labels[]` to `"u": <float>`. **Never** put both a word-trigger `"at": {"word": ...}` and a 3D position `"at": [x, y, z]` in the same keyframe dict!
- **`length_profile: "long"` Word-Count Ceiling:** Target **140–155 spoken words** (~56–63 s at 2.4–2.6 wps). Pushing 190–205 words causes `timeline.py` to clamp/compress tail shots severely (causing 0.4 s shots and caption drift).
- **`cinema_lint` Strict Rules on `cinema3d-night`:**
  - `[A1]`: `truth: "myth"` may set `"visible": true` on **at most 1 keyframe** (omit `"visible"` on later keys) and never on frame 0 / Shot 1.
  - `[L4]`: When `camera` is a list (`camera: [...]`) instead of a dict, you **must** also set top-level `"dof": {"focus": "prop:...", "aperture": 2.4}` on `params` for any `detail: "macro"` prop.
  - `[M4]`: Keep ≤ 3 distinct `set`s, ≤ 3 `light_rig`s, ≤ 3 `lens` values per video.
- **Generator / Static-Scan Test Invariants:**
  - `styles/atlas-*.json` are generated files — **never edit by hand**; update `vidlib/atlas.py` / `config/atlas.json` and run `python scripts/atlas_import.py` (`tests/test_atlas.py` enforces exact equality).
  - `tests/test_retro3d.py:84` scans all `engines/three/*.js` for the literal substring `Math.random(` — **even inside comments**!
  - `tests/test_round26.py:384` asserts exact substring `const k = c.k(uf(l.u ?? 0.2), 8, false) * (l.out` in `engines/html/beats.js`.
  - `vidlib/pipeline.py` on Windows + `TTS_PROVIDER=edge`: no `ELEVENLABS_API_KEY` required (fixed in WP-4); `scripts/contact_sheet.py` uses `--out` (not `-o`).

---

## 8. Ready-to-Paste Kickoff Prompt for Claude Code

Copy-paste the block below into Claude Code to resume seamlessly with zero lost context:

```text
Đọc toàn bộ file handoff này trước khi làm bất kỳ việc gì:
1. docs/HANDOFF_ROUND28_29_TO_CLAUDE.md
2. docs/ROUND29_STORY_MASTER_PROMPT.md
3. CLAUDE.md

Nhiệm vụ tiếp nối (trên nhánh round-28-keyframe-grade, không merge main, không mở PR, không đăng YouTube, không chạm ideas/body-myths-everyday-physics-surprises-and-how/):

Bước 1 (P0 — chấm độc lập):
- Gọi subagent harsh-viewer thật (theo .claude/agents/harsh-viewer.md, lượt 1 mù → lượt 2 truy nguyên) chấm độc lập video hoàn chỉnh mới nhất:
  projects/the-1901-centennial-light-story/out/final.mp4
  (và nếu cần, đối chiếu thêm projects/bench-tire-hairs/out/final.mp4).
- Lưu báo cáo vào qa/round26/review/the-1901-centennial-light-story-r3.md và báo tôi điểm THẬT (không kế thừa điểm Gemini đóng vai).

Bước 2 (P0/P1 — xử lý theo phát hiện thật của harsh-viewer + backlog handoff):
- Sửa lỗi vắt chéo dây nhãn lightlabel ở cảnh C08 (Molten Lava 1,200 °C vs Tungsten 2,500 °C) ở tầng tool (stage.js) + mọi phát hiện [must]/[should] mà harsh-viewer thật vừa chỉ ra.
- Kiểm tra thuộc tính lật ngang nhân vật rig_human (flip vs dir/facing), bổ sung unit test cho nâng cấp bulb/explode/weight_split (e7c859d, 670c79f), và cân nhắc thêm cảnh báo lint cho luật NO-NAKED-CARDS.
- Dựng lại bằng TTS_PROVIDER=edge (chỉ re-render các cảnh sửa), chạy full ruff + unittest (535+ tests) + policy, rồi báo cáo kết quả cho tôi bằng tiếng Việt.
```
