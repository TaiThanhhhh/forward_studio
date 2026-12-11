# Vòng 28 — Nhật ký tiến độ (`ROUND28_PROGRESS.md`)

> Nhánh: `round-28-keyframe-grade` (tách từ `round-27-quality-7-5`, HEAD gốc `348625f`).
> Nguyên tắc: cập nhật sau mỗi WP để bất kỳ phiên nào cũng có thể nối tiếp ngay.

## Trạng thái tổng quan

| WP | Nội dung | Trạng thái | Kiểm tra (ruff / unittest / smoke) | Commit |
|---|---|---|---|---|
| **WP-0** | Nghiên cứu bổ sung + bản đồ khoảng trống `docs/ROUND28_GAP.md` + nhánh mới | ✅ Xong (11/12/2026) | `ruff`: 0 lỗi · `unittest`: 511 OK (7 skip) · `smoke`: exit 0 (5/5 ca chạy trọn pipeline dry-run) | xem git log |
| **WP-1** | Thư viện vật liệu PBR (`config/materials3d.json`, ≥ 12) + `engines/three/hero.js` (≥ 8 hero 3 mức chi tiết) + vòng look-dev | ✅ Xong (11/12/2026) | `ruff`: 0 lỗi · `test_round28` + `test_engines` OK · 2200 sợi macro = 0.264 s/f wall (RTX 4070) · 9/9 tờ look-dev `qa/round28/hero/*.jpg` | xem git log |
| **WP-2** | `engines/three/lightrigs.js` (5 preset + `light_sweep`) + `vidlib/lightcheck.py` | ✅ Xong (11/12/2026) | `ruff`: 0 lỗi · `test_round28` (7/7) + `test_engines` + `test_compiler` OK · 5/5 preset đạt `lightcheck` (`qa/round28/wp2/lightrigs-sheet.jpg`, cháy 0.0%) | xem git log |
| **WP-3** | Ngữ pháp ống kính (`lens`, `focus_pull`, `move`, `explode`, sửa DOF `cinf`), `cinema_lint`, sửa `spine.py` (vòng 27 #3) | ✅ Xong (11/12/2026) | `ruff`: 0 lỗi · `unittest`: 522/522 OK (7 skip) · `smoke three html`: exit 0 (2/2 trọn pipeline, không traceback) · `qa/round28/wp3/wp3-lens-explode.jpg` | xem git log |
| **DỪNG 1** | Dựng lại `qa/round28/probe/tire-probe-after.jpg` đặt cạnh `tire-probe-now.jpg` và `reference-ad.jpg` | ✅ Đã duyệt (12/12/2026) | `lightcheck`: ok=True (nền đen 74%, tương phản 107, rim 64, cháy 0.0%) · `qa/round28/probe/tire-compare.jpg` | — |
| **WP-4** | `vidlib/wordsync.py` (`at.word`), đo lệch Edge↔whisper ≤ 40 ms, `weight_split` chữ trong cảnh | ✅ Xong (12/12/2026) | `ruff`: 0 lỗi · `unittest`: 525/525 OK (7 skip) · Edge WordBoundary thật: biên âm 25 ms trung vị / 50 ms tối đa (`whisper_available=False`) · `qa/round28/wp4/weight-split-preview.jpg` | xem git log |
| **WP-5** | Hạt cận cảnh (`strands`, `dust_motes`, `air_jet`, `debris`, `drip`, curl noise), Rapier instanced ≤ 200, recipe `vent/escape` | ✅ Xong (12/12/2026) | `ruff`: 0 lỗi · `motionplan check`: OK (176 mục) · `test_round28`: 15/15 OK · Rapier 120 vật = **204.3 ms** · `qa/round28/wp5/wp5-particles-physics.jpg` | xem git log |
| **WP-R** | Engine thứ năm Remotion (`engines/remotion/`, `adapter.py`, `kinetic_words`, `lift3d`, ≥ 3 thẻ công thức Apache-2.0, `rights/ledger.json`) | ✅ Xong (12/12/2026) | `tsc --noEmit` 0 lỗi · `ruff` 0 lỗi · `test_remotion_engine` 6/6 OK · `doctor` 0 FAIL · `smoke remotion` exit 0 · 30f `kinetic_words` = **0.258 s/f** · `qa/round28/wp-r/remotion-beats.jpg` | xem git log |
| **WP-5a** | Video 55–60 s (profile `long`, ≤ 3 thế giới, phân hạng A/B/C, stage `animatic`, `dispose()`, đồng nhất ánh sáng/ống kính) | ✅ Xong (12/12/2026) | `ruff`: 0 lỗi · `test_round28`: 16/16 OK · `retention.long_gate_check` + `cinema_lint` `[M1]`–`[M4]` + `disposeScene` / `renderer.info.memory` + `--animatic` (exit 13) | xem git log |
| **WP-5b** | Style `motion` block, `--sample` (hook có tiếng + tờ tiếp xúc 3×4), `scripts/contact_sheet.py` | ✅ Xong (12/12/2026) | `ruff`: 0 lỗi · `test_round28`: 17/17 OK · 84 `styles/*.json` có khối `motion` + đã sinh lại `styles/*.md` | xem git log |
| **WP-6** | Backlog vòng 27 (#1, #2, #4, #5, #6, #7) | ✅ Xong (12/12/2026) | `ruff`: 0 lỗi · `test_round28` + `test_motion_lib` + `test_round27`: 41/41 OK | xem git log |
| **DỪNG 2** | Một video 30 s hoàn chỉnh có giọng Edge + chữ khớp từng từ (`projects/bench-tire-hairs/out/final.mp4`) | ✅ Đã dựng & chạy thẳng WP-7/8 (chủ kênh miễn dừng) | 36.2 s · Edge 2.49 wps · `-14.26 LUFS / -1.77 dBTP` · **0 đỏ QA** · `motiongate` 28.8% nhanh / 2.8% đứng yên | — |
| **WP-7** | Benchmark A/B (`bench-tire-hairs`, bài 2 `bench-slippery-ice`, bài 3 `bench-mold-long60` 66 s) + `qa/round28/ab.mp4` + chấm mù | ✅ Xong (12/12/2026) | 3 video render thật (Edge, không `--dry-run`) + `ab.mp4` (6.87 MB) + `bench-tire-b-vs-ref.jpg` · điểm tự chấm (Gemini đóng vai): 4.6 → **8.1**, **7.6**, **7.8** | `42de853` |
| **WP-8** | Cập nhật SKILL, brief, CLAUDE.md, HUONG_DAN, CHANGELOG (4.8.0), DECISIONS, ARCHITECTURE, PERF, `docs/ROUND28_REPORT.md` | ✅ Xong (12/12/2026) | `tsc` 0 lỗi · `ruff` 0 lỗi · `unittest` 535/535 OK (7 skip) · `smoke three html remotion` exit 0 | xem git log |

---

## Ghi chú từng WP

### WP-0 (11/12/2026)
- Đã đọc đủ tài liệu bắt buộc (`docs/ROUND28_GEMINI_PROMPT.md`, `CLAUDE.md`, `docs/research/ROUND28_OPEN_SOURCE.md`, `docs/DECISIONS.md` D-028-0, 2 ảnh `reference-ad.jpg` & `tire-probe-now.jpg`, cùng các module 3D/timing/text/QA/lint cốt lõi).
- Đã tạo nhánh `round-28-keyframe-grade` từ `round-27-quality-7-5` (`348625f`), giữ nguyên không đụng `ideas/body-myths-everyday-physics-surprises-and-how/`.
- Đã đọc trực tiếp qua GitHub API / `raw.githubusercontent.com` 4 repo bổ sung (ghi SHA + license vào `docs/research/ROUND28_OPEN_SOURCE.md` mục 5 và `docs/STYLE_AUDIT.md` mục 8):
  - `cumalibilgic/cinematic-3d-video` (MIT, `78c664d7fb69`) — đủ 6 look + contract.
  - `iart-ai/webgl-animation-skills` (MIT, `e4430a8537db`) — `particle-system` (curl noise) + `threejs-animation` (`dispose()`).
  - `Vincentwei1021/video-shotcraft` (Apache-2.0, `24243efc76d8`) — nhóm Camera (`exploded-view`, `graze-face-tour`, `depth-layer-moves`, `crash-zoom-punch`, …) và Light & Emphasis (`sheen-sweep`, `spotlight-sweep`, `spotlight-hero-card`).
  - `SunandBean/paper2video` (MIT, `e16e5e65f548`) — `mechanism-scenes.md`.
- Đã mở nguồn `physicallybased.info` lấy bảng IOR/metalness/F0/roughness cho 12 vật liệu PBR.
- **Phát hiện kỹ thuật quan trọng từ mã nguồn:** trong `engines/three/main.js:463–466`, pass DOF đĩa Vogel 48 mẫu tính `cinf` theo **pixel** và early-return khi `c0 < 0.6`. File thử `qa/round28/probe/tire-probe.json` đặt `cinf: 0.6` nên `c0` luôn < 0.6 → **0 pixel bị nhoè**. WP-3 sẽ quy đổi vật lý `lens` (mm) + `aperture` (f-stop) sang `cinf` pixel để macro DOF hoạt động thật.
- Đã viết `docs/ROUND28_GAP.md` (12 dòng khoảng trống kèm `file:dòng`, luật nghiên cứu và phụ lục nguồn).
- Baseline: `python -m ruff check .` = 0 lỗi · `python -m unittest discover -s tests -t .` = 511/511 OK (7 skip) · `python scripts/smoke.py` = exit 0 (5/5 ca dry-run hoàn tất dựng `flowday`, `board`, `three`, `manim`, `html`). Môi trường máy: Python 3.13.5, Node v22.16.0.

### WP-1 (11/12/2026)
- Tạo `config/materials3d.json` (15 vật liệu PBR có nguồn `physicallybased.info`: `rubber_new`, `rubber_worn`, `rubber_hair`, `asphalt_wet`, `steel_brushed`, `chrome`, `plastic_matte`, `glass`, `ice`, `water`, `skin`, `fabric`, `paper`, `muscle_tissue`, `bone_ivory`) + `engines/three/materials.js` sinh normalMap + roughnessMap thủ tục tất định theo seed (không `Math.random()`).
- Tạo `engines/three/hero.js` (nạp từ `props.js`, đăng ký trong `stage.js`, kiểm dữ liệu trong `engines/adapter.py`):
  - 5 hình học dùng chung: `strand` (sợi thon cong đầu tròn bán cầu, instanced ≥ 2.000 sợi), `lathe` (có hàn pháp tuyến đường nối kinh tuyến), `pattern` (InstancedMesh), `bevel` (bo cạnh + chuẩn hoá UV 0..1), `wear` (biến dạng vi mô theo seed).
  - 9 vật hero (`tire`, `bolt`, `coin`, `phone`, `bulb`, `ice_cube`, `water_drop`, `muscle_fiber`, `bone_section`) đều có 3 mức `far`/`mid`/`macro` và vai màu `hot`/`cold`/`ink`.
- Chạy vòng look-dev 2 lượt (`scripts/hero_lookdev.py` → `qa/round28/hero/<tên>.jpg`): phát hiện và sửa 7 lỗi hình thật (scale âm đảo mặt gai lốp, khối băng tách cạnh chuyển sang hộp bo tròn liên tục, bầu kính bóng đèn dùng kính Fresnel mỏng thấy rõ dây tóc, cắt mở ống xương hướng về camera, chuẩn hoá UV khối bevel, hàn seam lathe, thân sau điện thoại mờ).
- Benchmark thật `tire` macro **2.200 sợi instanced**: 30 frame 1080×1920 trong 7.92 s (**0.264 s/frame** wall trên RTX 4070, trong ngân sách `docs/PERF.md`).

### WP-2 (11/12/2026)
- Tạo `engines/three/lightrigs.js` (5 preset có tên: `three_point` 4:1, `rim_macro` 8:1, `product_soft` 3:1, `practical_night` 6:1, `silhouette` 12:1 + `light_sweep` tuyến tính 1 lần) đặt vị trí tương đối theo trục camera + vật hero, tự chuẩn hoá cường độ theo `dist²`, 2 rim màu bù quay chậm theo `u`, kèm nguồn MIT (`cinematic-3d-video`) và Apache-2.0 (`video-shotcraft`).
- Nối `light_rig` + `light_sweep` vào `stage.js`, `main.js` (kèm pass mặt nạ phẳng `window.renderMask`), `adapter.py` và `prompts/storyboard_brief.md`.
- Tạo `vidlib/lightcheck.py` đo 4 chỉ số (nền đen so với `black_min`, tương phản vật/nền, độ sáng viền rim trên mặt nạ hero `id_pass`/`auto`, vùng cháy sáng) nối vào `vidlib/pipeline.py` ở mức QA VÀNG.
- Contact sheet thật `qa/round28/wp2/lightrigs-sheet.jpg`: cả 5/5 preset đều `ok=True` (nền đen 60–74%, tương phản 43–64, rim 38–76, cháy sáng 0.0%).

### WP-3 + DỪNG 1 (11/12/2026)
- `engines/three/scenes/stage.js` + `engines/three/main.js`:
  - `lens` (mm → FOV 9:16 theo cảm biến dọc 24 mm), `aperture` (f-stop → `cinf` pixel vật lý), `focus` (`prop:<id>` hoặc mét), `focus_pull` (kéo nét theo keyframe dùng easing `lib/motion`).
  - Nâng cấp shader DOF `dofScene` lên đĩa Vogel 64 mẫu mềm có xử lý tiền cảnh mờ (hết lỗi vệt chấm và hết early-return `cinf < 0.6`).
  - 6 `camera.move` có tên (`push_in`, `pull_out`, `orbit_slow`, `crane_down`, `rack`, `macro_slide`) dùng easing `sine` (`inOutSine`); move `explode` (tách lớp theo trục + tối đa 4 nhãn leader line ở 2 bên); tắt thở idle cho card trong look cinema/khi `idle: false`.
- `vidlib/cinema_lint.py` + `engines/adapter.py`: thêm luật `[L1]`–`[L6]` (FOV > 55°, ≤ 4 khoá camera/cảnh, cấm đổi `lens` giữa shot trừ `dolly_zoom`, macro phải có DOF, luật easing #8, `explode` ≤ 4 nhãn).
- Sửa backlog vòng 27 #3: `vidlib/spine.py` ngắt chuỗi khi `camera.z` lệch ≥ 0.35 và không `dive`/zoom xuyên actor tiền cảnh lớn; `engines/html/core.js` + `beats.js` ẩn mượt nhãn `fixed` trước khi bay + nền ô blur tràn liền mạch; `vidlib/qareport.py` kiểm `chữ không bị cắt mép`.
- **DỪNG 1:** dựng `qa/round28/probe/tire-probe-after.jpg` + `qa/round28/probe/tire-compare.jpg` (đặt cạnh `tire-probe-now.jpg` và `reference-ad.jpg`). `lightcheck`: **ok=True** (nền đen 74%, tương phản 107, rim 64, cháy sáng 0.0%). **Chủ kênh đã duyệt OK (12/12/2026).**

### WP-4 (12/12/2026)
- Tạo `vidlib/wordsync.py`: `resolve(at, shot, marks) -> frame`, `resolve_u`, `resolve_shot_params`, `lint_storyboard`, `measure_vo_accuracy` + `verdict`. Không tìm thấy từ → ném `WordSyncError` (exit 3), không tự rơi về `u`.
- Nối vào `vidlib/codeshot.py` (đổi mọi `at: {"word": ...}` thành số `u`/frame TRƯỚC khi ghi `job.json`), `vidlib/linter.py`, `vidlib/vo.py`, và `vidlib/pipeline.py` (gồm sửa cho phép `TTS_PROVIDER=edge` chạy khi không có `ELEVENLABS_API_KEY`, thu SFX cue theo từ, và xuất `độ lệch mốc từ (wordsync)` vào `qa/report.md`).
- Tạo `textstyle.render_weight_split` (tương phản đậm thật bằng `Montserrat-Variable.ttf` Light vs Bold) + hỗ trợ `weight_split` từng từ theo mốc VO trong `vidlib/textfx.py`, neo vào cảnh và khóa ngoài 30% đáy (vùng phụ đề). Preview xác nhận trực quan: `qa/round28/wp4/weight-split-preview.jpg`.
- Kiểm thử thật với `TTS_PROVIDER=edge`: `Edge TTS WordBoundary timestamps`, `wordsync.measure_vo_accuracy` báo trung thực `whisper_available=False` + kiểm biên âm đầu câu **trung vị 25.0 ms, tối đa 50.0 ms**. `ruff` 0 lỗi, `unittest` 525/525 OK (7 skip).

### WP-5 (12/12/2026)
- Mở rộng `engines/three/props.js` (`fx3d` + trường lực tất định `curlNoise3`, nguồn ý tưởng MIT `iart-ai/webgl-animation-skills`, SHA `e4430a8537db`): thêm 5 hệ hạt cận cảnh theo `detail` (`dust_motes` 500–2000 điểm additive bắt rim light, `strands` sợi instanced cong theo curl, `air_jet` luồng khí có nhiễu curl, `debris` mảnh vỡ đạn đạo, `drip` giọt kéo dài trọng lực).
- Mở rộng `engines/three/physics.js` + `stage.js`: hỗ trợ thân vật lý Rapier cho `InstancedMesh` nhỏ (chặn ≤ 200 vật, tất định 100% theo seed, đo `build_ms`). Benchmark thật 120 vật trong 60 frame: **204.3 ms** (`qa/round28/wp5/wp5-particles-physics.jpg`, 4/4 ô đạt trực quan).
- Thêm recipe cơ chế chung `vent_escape` (kèm `known_pitfalls` & `self_check` theo luật #15) vào `config/metaphors.json`, cập nhật từ vựng đầu file `stage.js` → `python -m vidlib.motionplan check` **OK (176 mục)**.

### WP-R (12/12/2026)
- Tạo engine thứ năm Remotion hoàn toàn gọn trong `engines/remotion/` (tuân D-028-0): `package.json` + `package-lock.json` khoá bản `4.0.286`, `src/motion.ts` (test đối chiếu 14/14 easing khớp 6 chữ số thập phân với `lib/motion`), `src/theme.ts` (đọc token từ `styles/<id>.json`, nạp font cục bộ từ `assets/fonts/` qua `delayRender`, không tải mạng), 6 composition tất định (`kinetic_words`, `lift3d`, `stat_card`, và 3 thẻ công thức port ý tưởng từ `Vincentwei1021/video-shotcraft` Apache-2.0 SHA `24243efc76d8`: `recipe:sheen_sweep`, `recipe:spotlight_hero`, `recipe:depth_layers`).
- Tạo `engines/remotion/__init__.py` tuân thủ `adapter.py` (gọi `@remotion/cli` bằng `subprocess` list args, không `shell=True`, hỗ trợ alpha PNG, dùng Edge cài sẵn, RESUME theo hash) + đăng ký vào `adapter.py`, `codeshot.py` (tự rơi về `html` khi thiếu Node), `storyboard.py`, `doctor.py`, `enginebench.py`, `scripts/smoke.py`, `.gitignore`, `config/channel.json` (`remotion_workers: 2`), và ghi `remotion_license: "pending"` vào `rights/ledger.json`.
- Kiểm thật: `tsc --noEmit` 0 lỗi, `ruff` 0 lỗi, `test_remotion_engine` 6/6 OK, `studio.py doctor --no-browser` 0 FAIL, `smoke remotion` exit 0 (`remotion+three`), 30 frame 1080×1920 `kinetic_words` hết **7.75 s (0.258 s/frame wall)**, 4/4 ô trong `qa/round28/wp-r/remotion-beats.jpg` sắc nét.

### WP-5a (12/12/2026)
- Thêm profile `long` (50–62 s, 12–16 shot, shot 3.5–5 s) vào `config/channel.json` + cổng đỏ `long_gate_check` trong `vidlib/retention.py` cho video > 45 s (yêu cầu `length_profile: "long"`, `long_reason`, đổi hình ≤ 5 s, re-hook mỗi ~15 s).
- Thêm luật `[M1]`–`[M4]` vào `vidlib/cinema_lint.py` (≤ 3 thế giới/set, coverage đổi cỡ/trục máy giữa shot liền nhau, phân hạng `assets: {A,B,C}` với A ≤ 2 & macro chỉ dùng A/B, ≤ 3 light_rig & ≤ 3 lens) + `measure_shot_consistency` trong `vidlib/lightcheck.py` nối vào `pipeline.py`.
- Nâng `engines/three/main.js` thêm `ANIMATIC` (vật liệu phẳng, tắt post/shadow/DOF), `window.disposeScene()` và ghi `renderer.info.memory` vào `window.meta`; thêm `--animatic` (exit 13) và `--sample` (exit 14) vào `pipeline.py` & `studio.py`. `ruff` 0 lỗi, `test_round28` 16/16 OK.

### WP-5b (12/12/2026)
- Bổ sung khối `motion` (`ease_family`, `stagger_sec`, `camera_pref`, `default_light_rig`, `bloom_fog`, `accent_colors_max`) cho toàn bộ 84 file `styles/*.json` + cập nhật `vidlib/styles.py` (`card_md`) và chạy `python studio.py styles --cards` sinh lại `styles/*.md`.
- Tạo `scripts/contact_sheet.py` (tờ tiếp xúc 3×4 / 12 khung hình kèm mốc giây cho `harsh-viewer` giảm token), thêm cờ `--sample` cho `scripts/style_compare.py` (so nhanh shot hook ≤ 6 s trên nhiều style), giữ nguyên luồng `--look-ok`. `ruff` 0 lỗi, `test_round28` 17/17 OK.

### WP-6 (12/12/2026)
- (#1) `engines/html/rig2d.js` + `rig_human.js`: thêm 6 động tác (`crunch`, `leg_ext`, `plug_ears`, `talk`, `skate`, `slip`), 2 cơ quan (`skull`, `inner_ear`), giữ sắc da khi x-ray (`fade` giảm mờ da 0.36× thay vì 0.66×).
- (#2) `vidlib/retention.py`: thêm `hook_motion_check` chặn hook khi nhân vật 2D chỉ đứng/thở mà lời có động từ vận động.
- (#4) `lib/motion/motion.js` + `verbs.py` + `engines/html/beats.js`: thêm `hold_at` và `rpm_keys` cho `spin_loop` (khớp đối chiếu JS↔Python) + nhãn `at: "alias_zero"` tự tính đúng frame aliasing.
- (#5) `vidlib/tts.py` + `vidlib/voices.py` + `config/voice.json`: trần tốc độ lời **2.8 từ/giây** cho Edge TTS + nghỉ tối thiểu **0.3 s** trước twist/payoff.
- (#6) `engines/html/beats.js`: actor `ground` kéo kín xuống tận mép dưới khung.
- (#7) `vidlib/motiongate.py` + `config/channel.json`: nâng ngưỡng cảnh báo vàng `motion_yellow = 0.10` (< 10% khung chuyển động nhanh trả `None` → vàng thật trên cổng QA). `ruff` 0 lỗi, 41/41 test OK.

### WP-7 + DỪNG 2 (12/12/2026)
- Chủ kênh chỉ thị miễn dừng ở DỪNG 2 để chạy trọn tới báo cáo cuối cùng.
- Sửa 2 lỗi lộ ra khi render thật (`42de853`): `wordsync.py` tách `at.word` thành `u` trong keyframe dict (không ghi đè toạ độ 3D `at: [x,y,z]`), và thêm hiện diện từ frame 0 + chuyển động nền liên tục cho các composition Remotion (giảm tỷ lệ khung đứng yên từ 54% → **2.8%**).
- Render thật (Edge TTS, không `--dry-run`) đủ 3 benchmark + bản A (`348625f`):
  - **1A (`bench-tire-hairs-a`, trước R28):** 35.7 s · QA **3 đỏ** (8 freeze, 6 black, 44.6% đứng yên) · điểm tự chấm (Gemini đóng vai) **4.6 / 10**.
  - **1B (`bench-tire-hairs`, bản 30 s chính):** 36.2 s · Edge 2.49 wps · `-14.26 LUFS / -1.77 dBTP` · QA **0 đỏ** · rapid **28.8%** / still **2.8%** · 3m 31s · điểm tự chấm **8.1 / 10**. Ghép `qa/round28/ab.mp4` (6.87 MB) & `qa/round28/bench-tire-b-vs-ref.jpg`.
  - **2 (`bench-slippery-ice`):** 32.9 s · Edge 2.68 wps · QA **0 đỏ** · rapid **5.9%** (dính cảnh báo vàng < 10%) · 3m 04s · điểm tự chấm thật **7.6 / 10** (< 8.0, phát hiện chữ chồng trước từ khoá ở `recipe:depth_layers` → vá ngay trong `MotionRecipes.tsx`).
  - **3 (`bench-mold-long60`, đa cảnh 66.3 s):** `--animatic` = **74.6 s (1m 15s)** (≤ 2 phút ✓), bản cuối 1080×1920 = **326.3 s (5m 26s)** (≤ 25 phút ✓) · điểm tự chấm thật **7.8 / 10** (thua bản 36 s, đúng dữ liệu kênh).

### WP-8 (12/12/2026)
- Cập nhật đầy đủ `.claude/skills/black-lab-toon/SKILL.md`, `prompts/storyboard_brief.md`, `CLAUDE.md`, `HUONG_DAN.md`, `docs/CHANGELOG.md` (4.8.0), `docs/DECISIONS.md` (D-028-1 → D-028-4), `docs/ARCHITECTURE.md`, `docs/PERF.md` (§5), và viết báo cáo hoàn chỉnh `docs/ROUND28_REPORT.md`.
- Xử lý triệt để 4 lỗi phát hiện khi chạy trọn bộ 535 unit test (`atlas_import.py` đồng bộ 37 preset atlas có `motion` từ base style, `props.js` comment, `beats.js` giữ nguyên biểu thức `const k = ...`, `test_motion_variety.py` cập nhật kỳ vọng vàng `None` cho WP-6 #7).
