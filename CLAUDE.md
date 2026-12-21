@AGENTS.md

## Ghi chú thiết yếu cho Claude Code
- Luôn trả lời chủ kênh bằng **tiếng Việt**, ngắn gọn; mọi chữ/giọng khán giả thấy hoặc nghe đều là **tiếng Anh tự nhiên**.
- Không làm trực tiếp trên `main`, không merge vào `main`, không xoá `.gemini/` hay `.agents/`.
- Nội dung dùng chung đặt ở `AGENTS.md` và `.agents/skills/`; cấu hình riêng Claude Code nằm ở `.claude/`.
- Sau mỗi commit chạy 5 cổng qua một lệnh gọn: `python scripts/gates.py`.
- Không tự cài gói, không đăng thật lên YouTube/TikTok và không tăng chi phí API khi chủ kênh chưa xác nhận.
- Không đọc thẳng file dữ liệu khổng lồ (`config/assets3d.json`, `config/set_dressing.json`, `vendor/`); dùng lệnh tra cứu ngắn trong `studio.py`.
