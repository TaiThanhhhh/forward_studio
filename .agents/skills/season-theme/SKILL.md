---
name: season-theme
description: Thiết kế và áp theme theo mùa lễ (PHẦN S, cờ seasonal_theme) cho kênh @go-forwardd. Dùng khi làm config/seasons.json, áp theme theo lịch đăng, hoặc chạy studio.py season preview.
---

# season-theme — Lớp nhận diện theo mùa (không đổi bản sắc kênh)

Theme mùa là **lớp phụ** giúp video trong một đợt lễ trông như cùng bộ sưu tập, trong khi khán giả vẫn nhận ra ngay kênh **forward.**.

## Nguyên tắc bất biến
- **Giữ nguyên trục nhận diện:** màu nhấn chính `#F2A33A` và nền tối của kênh **KHÔNG ĐỔI**; theme chỉ bổ sung một màu phụ `accent2`, sắc ánh sáng nhẹ `light_tint`, hạt mật độ thấp (`particles`), và vật trang trí nền/tiền cảnh (`set_dressing`, tối đa **10–20%** diện tích khung, không đè vật chính).
- **Thế tục & an toàn bản quyền:** chỉ dùng đồ trang trí chung chung (lá thu, bí ngô, tuyết, đèn dây, đèn lồng giấy…); cấm nhân vật, biểu tượng hay nhạc có thương hiệu/bản quyền chưa có phép.
- **Bảo vệ 2 giây đầu:** không áp theme lên shot hook nếu chủ đề video không liên quan tới mùa; áp rõ hơn ở outro, bìa (`thumbs.py`) và thẻ `badge`.

## Vận hành & kiểm thử
- Dữ liệu 10 đợt lễ en-US nằm ở `config/seasons.json` (có mức `subtle | medium`, `topic_seeds` cho `ideas_brief.md`).
- Pipeline tự chọn đợt theo ngày dự kiến đăng (`--schedule` / lịch upload); storyboard ghi đè bằng `"season": "none" | "<id>"`.
- Duyệt trước khi đợt bắt đầu: `python studio.py season preview <id>` → xem `qa/season/<id>.jpg` (film_day, night_stage, cover, outro) và bộ gợi ý banner/avatar ở `out/season_kit/` (chủ kênh tự tải lên).
- QA VÀNG: `season_contrast` (đủ tương phản chữ/vật chính) và `season_clutter` (trang trí không vượt diện tích).
