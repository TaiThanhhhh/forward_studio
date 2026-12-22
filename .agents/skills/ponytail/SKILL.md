---
name: ponytail
description: Luật chống viết code thừa (thang quyết định 7 bước, MIT từ DietrichGebert/ponytail). Dùng khi thiết kế, thêm hàm hoặc tái cấu trúc code của tool; KHÔNG bật chế độ xoá mạnh, không xoá code sau cờ bật/tắt hay test golden.
---

<!--
Source: https://github.com/DietrichGebert/ponytail
Commit SHA: c01848810e995f356b91dfcf5d1d24fa8c5dda67 (2026-12-14)
License: MIT License (Copyright (c) Dietrich Gebert)
Approval: D-034 (chủ kênh duyệt ngày 20/12/2026, PHẦN P — chỉ lấy luật cốt lõi, tắt chế độ xoá mạnh).
-->

# Ponytail Core Rules — Thang quyết định chống over-engineering

Trước khi viết bất kỳ hàm, lớp hay module mới nào cho `forward_studio`, đi theo đúng 7 bậc từ trên xuống dưới:

1. **Có thật sự cần tồn tại không?** (YAGNI) — Nếu yêu cầu hiện tại không đòi hỏi, không tạo abstraction dự phòng.
2. **Trong repo đã có sẵn chưa?** — Tái dùng `lib/motion`, `lang.phrase_chunks`, `vidlib/core/wav.py`, `vidlib/core/common.py`, các engine và QA check có sẵn.
3. **Thư viện chuẩn Python / Web API chuẩn làm được không?** — Ưu tiên `json`, `pathlib`, `re`, `tomllib`, `urllib`, Canvas/WebGL chuẩn.
4. **Tính năng nền tảng / trình duyệt đã hỗ trợ sẵn chưa?** — Không viết polyfill thừa.
5. **Gói đã cài trong repo giải quyết được chưa?** — Dùng `numpy`, `cv2`, `PIL`, `three`, `d3-geo` đã có trước khi nghĩ tới gói mới.
6. **Viết gọn trong vài dòng rõ nghĩa được không?** — Tránh đẻ class wrapper chỉ bọc 1 lời gọi hàm.
7. **Chỉ lúc đó mới viết lượng code tối thiểu rõ ràng để chạy đúng.**

## Luật bảo vệ bắt buộc trên `forward_studio`
- **KHÔNG BAO GIỜ** cắt bỏ: kiểm tra đầu vào, chuẩn hoá đường dẫn, xử lý lỗi tiếng Việt (`StudioError`), giới hạn an toàn YouTube/TikTok (`--dry-run`, quota, bản quyền `rights/ledger.json`), hay lớp bảo mật.
- **TẮT chế độ xoá mạnh:** không xoá code sau feature flag trong `brand/motion_system.json` (`false` mặc định) và không xoá test golden / `baseline_check` / `visual_regression`.
- Mọi thay đổi đều phải qua 5 cổng `python scripts/gates.py`.
