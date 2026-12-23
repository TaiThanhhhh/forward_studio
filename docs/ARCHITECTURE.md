# Kiến trúc & bản đồ thư mục

Đọc file này trước khi sửa code. Chi tiết từng module: bảng "Bản đồ code" trong `CLAUDE.md`.

## Bốn tầng

```
┌──────────────────────────────────────────────────────────────────────────────────────┐
│ 1. Giao diện       ui/ (web, python studio.py ui)  ·  studio.py (CLI)  ·  /video (Claude Code) │
├──────────────────────────────────────────────────────────────────────────────────────┤
│ 2. Pipeline        vidlib/  — stage idea → … → qa, idempotent theo dấu vân tay (work/state.json) │
├──────────────────────────────────────────────────────────────────────────────────────┤
│ 3. Engine dựng     engines/adapter.py → three · html · manim · board · remotion (+ Google Flow) │
├──────────────────────────────────────────────────────────────────────────────────────┤
│ 4. Dữ liệu/cấu hình config/ · styles/ · prompts/ · brand/ · assets/   (một nguồn sự thật)         │
└──────────────────────────────────────────────────────────────────────────────────────┘
```

Quy tắc phụ thuộc: tầng trên gọi tầng dưới, không ngược lại. UI không tự làm việc của pipeline — nó chạy
`studio.py` như job và đọc file pipeline đã ghi. Engine không đọc storyboard — chỉ nhận `job.json` (ShotSpec).

## Bản đồ thư mục

```
studio/
├── studio.py              CLI một lệnh (video, ideas, ui, styles, voices, narratives, status…)
├── video.bat · ui.bat     nháy đúp trên Windows: pipeline / giao diện web
│
├── ui/                    GIAO DIỆN WEB — xem ui/README.md
│   ├── server/            backend Python thuần (API, job, SSE, file an toàn)
│   └── web/               frontend ES module thuần (tokens → components → features)
│
├── vidlib/                PIPELINE (Python) — storyboard, timeline, giọng (Z1), âm thanh không gian (Z2),
│   ├── core/              common, config_cache (mtime cache Y1), security (Y4), assets3d, asset_ingest (Meshy v2), motion_assets
│   ├── plan/              brief, story_lint, visual_intent (V1), svg_gen (V5), recipe_llm (X2), color_script (H2),
│   │                      art_direction (H8), diegetic (T3/T4), camera_momentum (G3), season (S1–S3), niche (N1–N3)
│   ├── render/            shotdeps + shotcomp + shotstore + timeline_lock (PHẦN U: chỉ làm lại shot bị sửa), composer/compose, fx (morph_cut/light_leak/whip_long), grade_lut (Z3), supersample (Z4), autocaptions (T7)
│   └── qa/                runner, lightcheck, checks/{composition,style_drift,detail,shot_match,jitter,manifest_qa,…}
├── engines/               ENGINE DỰNG SHOT CODE — chung một giao diện engines/adapter.py
│   ├── adapter.py         ShotSpec → Clip; chọn engine; hash mã engine cho RESUME
│   ├── three/             three.js trong Edge headless: main.js (minimal_studio/cinema/plate), minimal_studio.js, flight_camera.js,
│   │                      materials.js, hero.js, lightrigs.js, creatures.js (H4 spring/eyes), physics.js, scenes/{stage.js,stage_env.js}
│   ├── html/              motion graphics 2D Canvas: 25 look × 25 beat (gồm ui_mock, checklist, invisible_fx, geo_map) × geomap.js
│   ├── manim/             sơ đồ Manim CE (experimental)
│   ├── board/             evidence board + phim câm (experimental)
│   └── remotion/          engine thử nghiệm (Node + Remotion 4.0.286, giấy phép pending)
├── .agents/skills/        Skill dùng chung Gemini + Claude Code (black-lab-toon, 6 skill theo vùng, story-film, season-theme,
│                          niche-research, ponytail MIT, 6 skill Remotion chính thức)
├── .gemini/               Cấu hình riêng Gemini CLI: settings.json (hooks), commands/*.toml (7 lệnh), agents/{director,harsh-viewer,fact-checker}.md
├── lib/motion/            thư viện chuyển động dùng chung JS + Python (cùng API, test đối chiếu)
│
├── config/                channel.json (kênh, nhịp, QA…), voice.json, mix.json, narratives.json, flow-models.json
├── styles/                <id>.json = một style (chữ, palette, world/look3d cho three.js, html look, flow prompt…)
│                          <id>.md = thẻ sinh tự động (studio.py styles --cards)
├── prompts/               brief cho LLM (storyboard, ý tưởng) + schema
├── brand/                 style bible kênh + font fallback
├── assets/                fonts/ (mọi font), sfx/, brand/, tessdata/ (OCR), user/ (ảnh người dùng tự đưa)
│
├── projects/<slug>/       MỖI VIDEO MỘT THƯ MỤC (gitignore): storyboard.json (nguồn sự thật), clips/, work/, out/,
│                          thumbnails/, qa/, publish.md
├── ideas/<lô>/            lô 10 ý tưởng (brief.md + ideas.json)
├── qa/                    ảnh soát chung: props3d/, html/, icons/, styles/, smoke.md
│
├── tests/                 unittest (python -m unittest discover -s tests -t .)
├── scripts/               công cụ: smoke.py, props3d_sheet.py, icon_sheet.py, html_sheet.py, style_compare.py,
│                          vendor_fetch.py
├── docs/                  ARCHITECTURE (file này), CHANGELOG, PERF, STYLE_AUDIT, CREDITS, BLENDER_MCP, CLEANUP_PLAN
│                          · archive/ = tài liệu lịch sử không còn bảo trì (chỉ mục: docs/archive/README.md)
└── vendor/                mã bên thứ ba: three/ (r160), cartoon-short-kit, claude-animated-shorts (+ repo tham khảo
                           chỉ-đọc, dựng lại bằng scripts/vendor_fetch.py)
```

## Trộn nhiều loại chuyển động trong một video

Mỗi shot tự chọn engine (`codeshot.engine_of`): `code.engine` ghi rõ → engine đó; không thì theo tên cảnh (cảnh của
three.js → 3D; beat html → 2D; trùng tên như `scale`/`outro` → theo params); style chỉ quyết định engine mặc định.
Mọi engine lấy màu/font của style video (three.js: `world` + `look3d`; manim: palette html, tự nâng độ sáng màu tối),
nên một video có thể: hook bằng 3D → số liệu bằng chart 2D → cơ chế bằng `scene`/`process` hoặc vector Manim →
payoff bằng 3D. Shot 2D liền nhau bay liền một cú máy (`vidlib/spine.py`); ranh giới engine dùng chuyển cảnh.

## Thêm một thứ mới

| Muốn thêm | Làm ở | Kiểm tra |
|---|---|---|
| Style | `styles/<id>.json` (+ `PREFERENCE` trong `vidlib/styles.py`) → `studio.py styles --cards` | `tests/test_hybrid.py`, `scripts/props3d_sheet.py <id>` |
| Look 3D | một mục trong `LOOK3D` (`engines/three/main.js`) → `world.look3d` của style | `scripts/props3d_sheet.py` |
| Đạo cụ 3D | hàm trong `engines/three/props.js` + mục `mk` trong `scenes/stage.js` | `scripts/props3d_sheet.py` |
| Beat 2D | hàm trong `engines/html/beats.js` + `PARAMS` trong `engines/html/__init__.py` | `scripts/html_sheet.py` |
| Beat Remotion | composition trong `engines/remotion/src/compositions/` + đăng ký `Root.tsx` & `engines/remotion/__init__.py` | `npx tsc --noEmit` + `tests/test_remotion_engine.py` |
| Màn hình UI | `ui/web/app/features/<tên>/view.js` + `define()` trong `main.js` | `tests/test_ui.py` |
| API UI | hàm `@route` trong `ui/server/app.py`, logic ở `ui/server/services/` | `tests/test_ui.py` |
