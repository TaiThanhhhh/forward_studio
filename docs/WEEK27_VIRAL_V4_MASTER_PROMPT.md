# WEEK 27 VIRAL REMAKE V4 — BIGTECH PRODUCTION MASTER PROMPT & SPECIFICATION

> **Document ID:** `FWD-SPEC-W27-V4` · **Date:** 2026-12-21 · **Branch:** `feat/week27-viral-v4`  
> **Owner:** `@go-forwardd` ("forward.") · **Scope:** Full visual, pacing, art-direction, audio, and QA remake of all **7 Week-27 Shorts** using the newly merged `K–Y` studio stack (`detail-dark` D-033, `line_illustration`, `detail_scenes`, `detail_set`, `art_direction`, `voice_chain`, `unified_grade`, `camera_momentum`).  
> **Cost & Safety Guardrail:** Preserve verified VO scripts (`audio/vo.mp3` + `vo_alignment.json`) → **\$0 additional TTS/API cost**, **0 live uploads** (all outputs local `out/final.mp4` + `qa/report.html` + `out/cover-9x16.jpg`), legacy v3 storyboards backed up to `projects/_archive_week27_v4_pre/`.

---

## 1. Executive Problem Diagnosis (Root Cause Analysis from V3 Audit)

Auditing all 7 existing v3 projects revealed why they passed basic technical lint (`0 RED`) yet failed viral retention & studio-polish bars:

| Root Cause | Quantitative Evidence (V3 Baseline) | Viral Impact | V4 Engineering Fix |
|---|---|---|---|
| **RC-1 · Pitch-black void backdrops** | 5/7 HTML videos used `backdrop.dim = 0.90–0.95` → `frame_fill` empty void **66%–79%** (worst shots **82%–86% empty**). | Looks like floating clipart on dead black screen; viewers swipe in < 1.5 s. | Switch to **D-033 `detail-dark`** (`#151B27`), drop `dim` to `0.30–0.44`, load layered `config/set_dressing_2d.json` + W4 `ambient` motion (`steam`, `sun_dust`, `screen_flicker`). |
| **RC-2 · Zero visual beat variety** | 5 HTML videos = 100% `html:scene` (`11/11`, `12/12`, `14/14`, `12/12`, `13/13`); 2 3D videos = 100% `three:stage` (`13/13`). | Visual fatigue after second 5–7 (the #1 retention cliff in channel analytics). | Mix purposeful **W3 + T5 viral beats**: `scene` (story/action) → `compare stack_tb` (myth vs reality) → `dossier` (verified study proof) → `invisible_fx` / `xray_cutaway` (mechanism) → `checklist` (actionable takeaway). |
| **RC-3 · Legacy `cinema3d-night` look & license warning** | All 7 videos ran `cinema3d-night` (empty black stage + `style:3d-style-atlas` non-commercial yellow warning). | Crushed blacks (`38.5%`), weak actor separation, non-commercial style warning. | Migrate all 7 to **D-033 `detail-dark`**: dense `InstancedMesh` `greeble_wall` (T2), layered ink pass (1/2/3 px), verified diegetic screens (T3), `#F2A33A` / `#9FB4FF` practical rims. |
| **RC-4 · Flat emotional color & audio polish** | Zero `color_script` arc, zero `morph_cut`, zero `speed_lines` punch, raw un-EQ'd VO, no cross-engine LUT. | 2D & 3D color mismatch; climax/answer doesn't visually pop; voice lacks studio crispness. | Enable `art_direction` (H2 color script turning `#F2A33A` at answer, H4 spring/eyes, H5 shell atmosphere, H6 `morph_cut`), `voice_chain` (Z1), `unified_grade` (Z3 3D LUT + dither), `camera_momentum` (G3). |
| **RC-5 · Missing manifests & minor cast/inside warnings** | `has_manifest = False` across 7/7; `cast_match` warning on microwave C01; `inside_missing` warning on tickle. | Breaks strict manifest consistency & leaves preventable QA warnings. | Author clean `manifest.json` per video; fix `cast_match` & `inside_view`/`xray_cutaway` triggers directly in storyboards. |

---

## 2. BigTech Viral Retention Architecture (SLAs & Design Contract)

Every single video in the Week-27 V4 batch MUST satisfy this engineering contract:

1. **0–2.5 s Scroll-Stopper Hook (`C01`):**
   - Full-frame layered environment (`detail-dark` or rich `set_dressing_2d` with `dim ≤ 0.35`, NEVER black void).
   - Main subject fills **40–60%** of Zone B (`squint_contrast ≥ 25`), already in motion on frame 0, zero detached labels (`hook_clean`).
   - Exact question from title spoken immediately (`title_spoken`).
2. **5–7 s Cliff Breaker (Pattern Shift):**
   - Visual grammar MUST shift beat/format between Hook (`C01–C02`), Myth/Contrast (`compare stack_tb` or dramatic `scene`), and Verified Study Evidence (`dossier` with exact source stat & `VERIFIED` stamp or 3D lab with T3 diegetic screen).
3. **Mechanism Clarity (No Brain-Strain, No Jargon-First):**
   - Invisible forces (heat waves, cavitation gas bubble, nerve vessel constriction, cerebellum prediction signal, RGB cone excitation, parietal peritoneum friction, cardiac drift blood volume) rendered via **T5 `invisible_fx`** (translucent ink-outlined flows/bubbles + animated `#F2A33A` directional arrows) or **`xray_cutaway`** / 3D detailed anatomy.
   - Exactly **1 signature `morph_cut` (H6)** per video linking setup/evidence into the mechanism reveal.
4. **Climax / Payoff Punch (Color Script + Comic Emphasis):**
   - H2 `color_script` shifts emotional lighting from neutral cool (hook) → warm tension (myth/escalate) → cyan/indigo pivot (twist) → **`#F2A33A` channel accent pop** (answer shot) → calm `#9FB4FF` resolve (takeaway).
   - 3D payoff/twist shots may deploy **T6 `speed_lines` + subtle Dutch tilt** (max 1–2/video, masked off face & Zone C).
5. **Actionable Takeaway & Seamless Loop:**
   - Dedicated **`html:checklist`** beat (W3) on the takeaway shot with animated `#F2A33A` ticks + source citation (zero clickbait, 100% grounded in `sources`).
   - Final shot returns visually to `C01` setting for loop closure (`loop_frame` outro).
6. **Studio Audio, Color & Subtitle Discipline:**
   - **Z1 `voice_chain`:** 80 Hz HPF → 3.2 kHz presence (+2.4 dB) → 6.8 kHz de-ess (-2.8 dB) → 2.2:1 gentle comp → master `-14 LUFS`, `TP ≤ -1.0 dBTP`.
   - **Z3 `unified_grade`:** channel 3D `.cube` LUT (`night_stage`) + triangular anti-banding dither across every `three` & `html` frame.
   - **Subtitles:** `punch_center` / `detail_pop` (1–3 word chunks, `#F2F4F8` white + `#F2A33A` answer accent, Zone C clear of subject `caption_over_subject ≤ 4%`).
7. **Hard QA Acceptance Gate (Zero-Defect SLA):**
   - **RED = 0** on ALL 7 videos (`jitter`, `shot_match`, `caption_over_subject`, `hook_clean`, `takeaway`, `diegetic_unverified_number`, `story_lint`, `encode`, `loudness`, `black_frame`, `freeze`).
   - `frame_fill` empty ratio reduced substantially vs v3; zero `style:3d-style-atlas` warning; zero `cast_match` or `inside_missing` warnings.
   - Contact sheets & key frames inspected visually on every rendered video.

---

## 3. Seven-Video Viral V4 Shot Architecture Matrix

| # | Slug | Primary Engine | Signature Viral Beats Added (W3 / T2–T6 / H6) | Key Visual Upgrade |
|---|---|---|---|---|
| 1 | `do-microwaves-cook-from-the-inside-out` | `html` (rich kitchen + lab) | `C01` rich kitchen (`dim:0.34`, `steam`) · `C03` `dossier` (FDA 1-inch limit) · `C04` `compare stack_tb` (Hot Edge vs Cold Middle) · `C06` `morph_cut` → `invisible_fx` (heat agitation) · `C08` `invisible_fx` (conduction inward `#F2A33A`) · `C09` `checklist` (3-min standing time) | Eliminates 66–82% black void, fixes `cast_match`, adds tactile steam/card finish & conduction arrows. |
| 2 | `what-causes-a-side-stitch-when-running` | `three` `detail-dark` + 2D cutaways | `C01–C02` `detail-dark` riverside runner (`art_direction`, `camera_momentum`) · `C04` `html:dossier` (`62%` horse riders survey) · `C09` `morph_cut` → detailed 3D stomach/peritoneum + `invisible_fx` (friction arrows) · `C11` `speed_lines` twist · `C12` `html:checklist` (skip big drinks 2h before) | Upgrades black void to `detail-dark` + ink + rim; adds `62%` study dossier + `invisible_fx` + checklist. |
| 3 | `why-easy-runs-make-your-heart-rate-climb` | `three` `detail-dark` + 2D cutaways | `C01–C03` `detail-dark` runner + `camera_momentum` · `C04–C05` dense `lab` `greeble_wall` + T3 diegetic screens (`13 MEN · 1 HR`, `134 -> 148 BPM`) · `C08` `morph_cut` → 3D heart + `invisible_fx` (reduced blood refill) · `C10` `speed_lines` (`CARDIAC DRIFT`) · `C11–C12` `html:checklist` (drink as you go, 81% sweat) | Replaces generic gym with modular `detail-dark` physiology lab + verified diegetic BPM screen + `invisible_fx`. |
| 4 | `why-knuckles-crack-not-bones-rubbing` | `html` (living room + MRI clinic) | `C01` rich living room (`dim:0.35`, `sun_dust`) · `C03–C04` `dossier` (50-year doctor self-test, 0 arthritis) · `C05` `compare stack_tb` (215 adults: Crackers vs Non-Crackers) · `C07` `morph_cut` → `xray_cutaway` (MRI joint drop) · `C09` `invisible_fx` (gas cavity pop `#F2A33A`) · `C11` `checklist` (harmless unless pain/swelling) | Crushes 79–86% void to dense layered scenes + MRI cutaway + cavitation bubble `invisible_fx`. |
| 5 | `why-screens-make-yellow-without-yellow-pixels` | `html` (living room + optics lab) | `C01–C02` rich living room (`dim:0.36`, `screen_flicker`) · `C04` `morph_cut` → zoomed RGB subpixel grid · `C07` `compare stack_tb` (Real Lemon vs Phone Screen) · `C09–C10` `xray_cutaway` (RGB eye cones) · `C11` `invisible_fx` (Red+Green cone signal `#F2A33A`) · `C12` `checklist` (water-drop home test) | Eliminates 77–86% void; makes metamerism effortless on mute with side-by-side lemon vs screen + cone cutaway. |
| 6 | `why-you-cant-tickle-yourself` | `html` (living room + neuro lab) | `C01–C03` rich living room (`dim:0.35`, `sun_dust`) · `C05` `dossier` (Blakemore 1998 robot-palm study) · `C06` `compare stack_tb` (Self-Steered vs Robot Alone) · `C08` `morph_cut` → `xray_cutaway` (cerebellum copy signal — fixes `inside_missing`!) · `C10` `invisible_fx` (signal cancelled `#F2A33A`) · `C11` `checklist` (feather palm home test) | Fixes `inside_missing` warning + crushes 77–84% void with neuro lab cutaway & cerebellum signal flow. |
| 7 | `why-your-fingers-wrinkle-in-water` | `html` (bathroom + nerve clinic) | `C01–C02` warm steamy bathroom (`dim:0.34`, `steam`) · `C04` `dossier` (1977 nerve-injury study) · `C06` `compare stack_tb` (Healthy Nerve vs Cut Nerve) · `C08` `morph_cut` → `xray_cutaway` (fingertip vessels tightening) · `C09` `invisible_fx` (blood pad shrinks → skin buckles `#F2A33A`) · `C11–C12` `checklist` (clinical nerve test) | Crushes 66–76% void; turns clinical 1977 proof + blood-vessel mechanism into high-contrast visual beats. |

---

## 4. Execution Protocol (Autonomous Overnight/Gym Run)

1. **Backup V3:** Copy all 7 current `storyboard.json` to `projects/_archive_week27_v4_pre/` (never lose prior state).
2. **Build & Validate V4 Storyboards + Manifests:**
   - Author upgraded `storyboard.json` + `manifest.json` for all 7 slugs using a clean reproducible builder script (`scripts/upgrade_week27_v4.py` or direct JSON updates), preserving exact VO strings so `audio/vo.mp3` & `vo_alignment.json` stay 100% synced (`$0` TTS spend).
   - Validate all 7 via `storyboard.validate()` + `story_lint.lint()` + `diegetic.lint_diegetic_text()` → **0 errors before rendering**.
3. **Full Render & QA Pipeline (All 7 Videos):**
   - Run `python studio.py video <slug> --look-ok --brief-output` (starting from clean render stages so `vo.mp3` is kept while `voice_chain` Z1 runs in audio stage, all frames re-render under `detail-dark` + V4 beats, `compose` applies Z3 3D LUT + `morph_cut`, and `qa` verifies all gates).
   - If ANY video produces a **RED** QA item, diagnose root cause, fix immediately, and re-render that video until **RED = 0**!
4. **Visual Spot-Check & Final Verification:**
   - Inspect rendered frames / contact sheets (`qa/look/sheet.jpg` or key frames) for visual quality across all 7 videos.
   - Commit the master prompt & upgraded tool/config docs on `feat/week27-viral-v4` (remember: `projects/` is gitignored; commit master prompt + any tool fixes cleanly).
   - Run `python scripts/gates.py --fast` to confirm zero regressions across the repo, then present a crisp Vietnamese summary table of all 7 videos (duration, QA verdict, R/Y/G counts, `frame_fill`, `shot_match`, `jitter`, and clickable `file:///` paths to every `final.mp4` and `qa/report.html`).
