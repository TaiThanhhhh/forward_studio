---
name: config-rules
description: Luật quản lý cấu hình và cờ tính năng. Dùng khi sửa config/**, brand/**, styles/**, rights/ledger.json.
---

# Luật vùng code: `config/`, `brand/`, `styles/`, `rights/`

- **Mọi tính năng mới sau cờ mặc định `false`:** đặt cờ trong `brand/motion_system.json` (mặc định `false`) để `baseline_check.py` luôn đạt và storyboard cũ không có trường mới vẫn chạy bình thường.
- **Dữ liệu hoá:** mọi quy tắc màu sắc, ngữ pháp hình, mùa, đạo cụ nền, âm thanh, giọng đọc đều nằm ở `config/*.json` và `styles/*.json`, không hardcode trong Python/JS.
- **Nhận diện thống nhất (D-029):** không xoay style ngẫu nhiên mỗi video (`styles.avoid_recent = 0`, `flow_share = 0`); màu nhấn chính `#F2A33A` và nền tối của kênh là trục nhận diện.
- **Không đọc nguyên file lớn vào context:** với `config/assets3d.json` (~1 MB) và `config/set_dressing.json`, dùng CLI `python studio.py assets search` / `python studio.py dressing list` / `python studio.py config get` thay vì mở cả file.
- **Bí mật & bản quyền:** tuyệt đối không commit `config/yt_client_secret.json`, `config/yt_token.json`, `.env*` hay file tài sản lớn. Mọi tài sản/nguồn bên ngoài phải ghi rõ giấy phép và trạng thái thương mại trong `rights/ledger.json`.
- **Thư mục `vendor/`:** chỉ để đọc tham khảo hoặc lưu thư viện public domain/ISC/MIT đã duyệt kèm `SOURCES.json`; không tự cài skill/plugin từ `vendor/`.
