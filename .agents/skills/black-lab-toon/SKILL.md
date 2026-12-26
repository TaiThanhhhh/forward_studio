---
name: black-lab-toon
description: Làm YouTube Shorts khoa học và vật lý cơ thể hoàn toàn bằng code (three + html) cho kênh @go-forwardd theo quy trình studio.py make và studio.py video. Dùng cho mọi yêu cầu tạo ý tưởng, viết kịch bản, dựng và kiểm QA video trong repo này.
---

# black-lab-toon — Pipeline Shorts toàn code cho kênh `forward.`

Kênh **@go-forwardd** ("forward.") dựng Shorts khoa học/vật lý cơ thể (~24–36 s mặc định) hoàn toàn bằng code (`engines/three` + `engines/html`). Khán giả nghe/thấy **tiếng Anh tự nhiên**; giao diện/báo cáo cho chủ kênh là **tiếng Việt**. Không dùng Google Flow (`flow_share = 0`) hay skill dựng video ngoài repo (`hyperframes`, `lemo-opuscar`, `mg-styles`, `kaz-documentary`, `anything2explainer`, `zach-d-films`).

## Quy trình chính (`studio.py make` & `studio.py video`)
1. **Ý tưởng (10 ý tưởng có nhãn `True | Disputed | Hypothetical`):**
   - `python studio.py ideas "<chủ đề>"` → viết `ideas/<slug>/ideas.json` (đủ `question`, `wrong_guess`, `answer`, `hook`, `twist`, `role: search|viral`) → `--pick N` hoặc `--auto-pick`.
2. **Dựng từ prompt một lệnh (`studio.py make`):**
   - `python studio.py make "<prompt>" --review` → lập `manifest.json` → chạy resolver 7 bước → xuất sheet duyệt `qa/manifest/<slug>.jpg` → sau khi chủ kênh duyệt chạy `--resume <slug> --render`.
3. **Hoặc chạy theo dự án (`studio.py video <slug>`):**
   - Đọc `brief.md`, kiểm chứng mọi con số bằng tìm kiếm nguồn gốc (ghi `claims` + `sources` vào `storyboard.json`, kiểm `python studio.py facts <slug>`).
   - Chọn engine theo ý nghĩa từng shot (`three` cho hành động 3D/vật lý/cơ thể; `html` cho sơ đồ, biểu đồ, giải thích 2D, `dossier`, `xray_cutaway`, `hero_stat`).
   - Dừng ở `look_check` (`qa/look/sheet.jpg`) để tự soát hình → `--look-ok` → render → QA (`qa/report.html`).
4. **Độ dài & phong cách:**
   - Độ dài là kết quả của kịch bản (D-050): không ghi `length_profile`, không gán số câu; xoá câu nào mà người xem không mất gì thì bỏ. Thường ra 30–42 s; quá 45 s phải có `long_reason`. `long`/`deep` chỉ khi có `--length`.
   - Mỗi tuần **2 phim dài 60–70 s** (D-056): `length_profile: "deep"` + `long_reason`, chọn đề tài đủ 3 tầng "vì sao"; cách viết ở `docs/PLAYBOOK.md` mục 3.
   - Thống nhất phong cách chữ ký theo `brand/motion_system.json` và `config/channel.json → styles.default` (không xoay style ngẫu nhiên).

## Quy tắc viết kịch bản & dựng cốt lõi
- **Lời đọc tiếng Anh:** nhịp ~2.7–3.0 wps (`story_film` dùng `pace.py` 2.3 wps thành phẩm), câu 7–14 từ, dạng rút gọn, **số viết bằng chữ trong VO** (`one thousand degrees`, không `1,000°C`), câu đầu là hook ≤ 2.5 s, kết bằng twist + takeaway.
- **Vòng câu hỏi (`question_arc`):** câu hỏi chính ≤ 2.5 s → diễn `wrong_guess` và bẻ gãy bằng số gắn trên vật → micro-answer mỗi 5–8 s → giấu đáp án & tắt `accent` tới 65–85% → thưởng ngắn + loop.
- **Sổ dữ kiện & chính sách:** mọi con số phải gắn `claims` + nguồn hạng A/B; không tên kênh khác (`brand_blocklist`); sức khoẻ chỉ cung cấp thông tin, không kê toa.
- **Mốc từ (`at.word`):** đồng bộ chuyển động/nhãn bằng `"at": {"word": "<từ>", "offset_frames": -2}` (fail-fast exit 3 nếu thiếu từ).
- **Tránh thẻ trống (`NO-NAKED-CARDS`):** không thay cảnh kể chuyện bằng thẻ UI đặc trên nền đen trống; đặt số liệu trực tiếp trong cảnh thật có bối cảnh 3 lớp (`place` + `foreground`).

## Kiểm tra & tài liệu tham khảo
- Chi tiết kỹ thuật engine `three`, `html`, ánh sáng, PBR, vật lý Rapier, QA và âm thanh: xem [REFERENCE.md](./REFERENCE.md).
- Tra tài sản không cần đọc JSON lớn: `python studio.py assets search "<từ>" --limit 10`, `python studio.py dressing list`, `python studio.py config get <khoá>`.
- Chạy 5 cổng bắt buộc sau sửa code: `python scripts/gates.py`.
