---
description: Pipeline YouTube Shorts toàn code (three + html) cho kênh @go-forwardd — ý tưởng → manifest → storyboard → render nháp → QA → đóng gói (không dùng Flow).
argument-hint: "<ý tưởng>" | <slug> [--profile explainer_v2] [--style minimal-studio] [--voice <tên>] [--length short|long|deep] [--dry-run] [--preview-first] [--look-ok]
allowed-tools: Bash(python studio.py:*), Bash(py studio.py:*), Read, Write, Edit, WebSearch
---

Bạn đang điều khiển pipeline dựng video toàn code (`three` + `html`) cho kênh **@go-forwardd**. Trả lời chủ kênh bằng **tiếng Việt**, ngắn gọn; mọi chữ/giọng khán giả thấy hoặc nghe đều là **tiếng Anh tự nhiên**. Làm theo skill `.agents/skills/black-lab-toon/SKILL.md` (và `AGENTS.md`).

> Đường chính duy nhất: `three` + `html` (`flow_share = 0`, KHÔNG sinh/chờ clip Google Flow). Dùng `python studio.py make` làm lệnh chính (hoặc `python studio.py video` cho từng stage cụ thể).

Tham số người dùng: `$ARGUMENTS`

## Quy trình chuẩn
1. **Lập ý tưởng (nếu cần):** `python studio.py ideas "<chủ đề>" [--niche] [--season <id>]` → in bảng 10 ý tưởng → chủ kênh chọn (`--pick N`).
2. **Dựng dự án một lệnh:**
   `python studio.py make $ARGUMENTS --review --preview-first --brief-output`
   (hoặc `python studio.py video $ARGUMENTS --brief-output` khi chạy lại stage cụ thể).
3. **Đọc exit code & xử lý theo stage:**
   - `2` (`need_storyboard`) — Đọc `<project>/brief.md` (đã gọn theo ngân sách K3) và `<project>/manifest.json`, viết `<project>/storyboard.json` với `mode: "code"` (`three` + `html`), đầy đủ `sources` (≥ 2 nguồn mạnh) + `claims`, SEO `primary_keyword` nói trong shot 1–2, một câu một shot (`story_film`). Chạy lại.
   - `3` (`storyboard_invalid` / `lint_failed`) — Đọc lỗi theo đường JSON, sửa đúng chỗ bị báo (không viết lại cả file) rồi chạy lại.
   - `11` (`look_check`) — Mở `<project>/qa/look/sheet.jpg`, soi cắt mép, chữ đè vật chính, độ chi tiết của vật (look `minimal-studio`) → đạt thì chạy tiếp `--look-ok`.
   - `15` (`preview_failed`, F2) — Soi lỗi ĐỎ trên bản nháp (bố cục H1, `shot_match`, `jitter`, `caption_over_subject`), sửa tối đa 2 vòng qua đạo diễn hình rồi chạy lại.
   - `12` (`qa_failed`) — Đọc `<project>/qa/report.md`, sửa hết lỗi ĐỎ; chỉ dùng `--accept-qa` khi chủ kênh đồng ý.
   - `0` (`done`) — Báo gọn: `out/final.mp4`, thời lượng, loudness, QA xanh/vàng/đỏ, `qa/report.html`, `out/post.md`, `out/captions.srt`, `out/cover-9x16.jpg`.
4. **Kiểm tra trước khi đăng (KHÔNG tự đăng thật):**
   - Chỉ chạy `python studio.py upload-yt <slug> --dry-run` và `python studio.py tiktok-post <slug> --dry-run`. Chủ kênh tự chạy lệnh đăng thật sau khi duyệt.

## Flags hữu ích
- `--profile explainer_v2`: bật trọn bộ cờ đề xuất (`story_film`, `line_illustration`, `shot_match`, `motion_director`, `scene_manifest`, `semantic_lookup`, `punch_center_captions`, `chapter_pill`).
- `--style minimal-studio` (mặc định, D-039: một sa bàn chi tiết + một cú máy liền) · `--style cinema3d-night` (video cũ).
- `--dry-run`: chạy nhanh kiểm cấu trúc & nhịp bằng audio/khung giả lập.
- `--from <stage>` / `--only <stage>`: chạy lại đúng một bước (`render`, `compose`, `qa`, `thumbnail`, `deliver`).
