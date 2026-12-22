# Tham khảo kỹ thuật — `black-lab-toon`

Tài liệu phụ (chỉ đọc khi cần chi tiết engine/QA; nguồn chính là `SKILL.md`).

## 1. Engine `three` (`engines/three/`)
- **Cảnh tổng quát `stage`:** dựng từ dữ liệu (`set`, `place`, `foreground`, `light_rig`, `lens`, `aperture`, `focus`, `props[]`, `camera`, `frame`, `cutaway`, `explode`, `fx[]`, `time[]`). Không viết JS cho từng video.
- **5 preset `light_rig`:** `rim_macro` (8:1 hook/macro), `three_point` (4:1 cơ chế), `product_soft` (3:1 sản phẩm), `practical_night` (6:1 hiện trường đêm), `silhouette` (12:1 reveal). Tuỳ chọn `light_sweep: true`.
- **15 vật liệu PBR (`config/materials3d.json`):** `rubber_new`, `rubber_worn`, `rubber_hair`, `asphalt_wet`, `steel_brushed`, `chrome`, `plastic_matte`, `glass`, `ice`, `water`, `skin`, `fabric`, `paper`, `muscle_tissue`, `bone_ivory`.
- **Hero thủ tục (`hero.js`, `detail: far|mid|macro`):** `tire`, `bolt`, `coin`, `phone`, `bulb`, `ice_cube`, `water_drop`, `muscle_fiber`, `bone_section`, `finger`, `subpixel_grid`, `food_block`, `brain_v2`, `dish`, `water_molecules`, `retina_cones`.
- **Vật lý Rapier (`physics.js`):** gắn `body` cho prop rơi/nảy/va chạm (`hit_u` đúng từ khoá VO → tự sinh SFX + kick + hạt); instanced rigid body `body.count ≤ 200`.
- **Hạt curl-noise (`fx[]`):** `dust_motes`, `strands`, `air_jet`, `debris`, `drip`.
- **Khung dọc 9:16:** ở khoảng cách `d = 4 m`, `fov = 40°` → nửa bề ngang nhìn thấy ≈ ±0.8 m.

## 2. Engine `html` (`engines/html/`)
- **Kiến trúc:** `look` (flat, boil, iso, hud, synth, sticker, swiss, spy, picto, zoom, flow, sketch, gallery) × `beat` (`title`, `drop`, `counter`, `compare`, `graph`, `process`, `scale`, `callout`, `fact`, `scene`, `dossier`, `xray_cutaway`, `hero_stat`, `chat_prompt`, `code_terminal`, `fork`, `outro`) × `icon`.
- **Cảnh hành động 2D `scene`:** nhiều actor có keyframe theo `u`, `backdrop`, `rig:*` (góc `side|front|back`), `xray` + `organs`, `hold`, `look_at`, `labels`, `arrows`, `fx`.
- **Tài sản người dùng (`assets/user/`):** `icon: "svg:<tên>"` (nhập bằng `studio.py svg`), `lottie: "<tên>"`, `rive: "<tên>"`.
- **Một cú máy liền:** các shot `html` liền nhau bay mượt qua `vidlib/render/spine.py`.

## 3. Âm thanh & Mix
- `audio.py` xuất stems (`voice`, `music`, `sfx`); `mix.py` khoá mức theo gated RMS (`config/mix.json`: ducking mặc định, master tuyến tính −14 LUFS, true peak −1 dBTP, 48 kHz).
- Giọng đọc: `config/voice.json`, ElevenLabs `eleven_v3` hoặc Edge Neural (khi quota hết / dry-run), tự tính `atempo` theo `vo.speed_auto` + `target_wps`.
- Payoff/twist: nhạc dừng, hit trầm `sting_low`.

## 4. Cổng QA bắt buộc (`vidlib/qa/`)
- Chặn đỏ theo `config/channel.json → qa.blocking`: kích thước, fps, codec, loudness, true peak, freeze ≥ 0.4 s (trừ `hold: true`), black frame, BT.709, faststart, 48 kHz, OCR đọc được, chính tả, chồng chữ, `facts_ledger`, `seo_shorts`, `hook`, `cast`, `retention_script`, `question_arc`, `video_brightness`, `dead_air`, `hook_frame_fill`, `shot_match`, `graphic_risk`, `jitter`, `caption_over_subject`.
- Công cụ soát nhanh: `python studio.py styles --gallery`, `python scripts/props3d_sheet.py <style>`, `python scripts/html_sheet.py <style>`, `python scripts/icon_sheet.py`.
