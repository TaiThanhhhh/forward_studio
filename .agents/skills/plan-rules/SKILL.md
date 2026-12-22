---
name: plan-rules
description: Luật cho tầng lập kế hoạch, brief, storyboard, linter, resolver và wordsync. Dùng khi sửa vidlib/plan/** và prompts/**.
---

# Luật vùng code: `vidlib/plan/` và `prompts/`

- **Một nguồn sự thật:** `projects/<slug>/storyboard.json` là nguồn sự thật của dự án; mọi sửa tự động ở `normalize()` phải ghi rõ ghi chú để chủ kênh soát.
- **Hàm dùng chung bắt buộc:** chia cụm chữ chỉ dùng `lang.phrase_chunks`; tách câu dùng `story_lint.sentences` (giữ `Dr.`, số thập phân); phân giải `at: {"word": ...}` chỉ qua `vidlib/plan/wordsync.py` (fail-fast exit 3 khi thiếu từ, không âm thầm fallback mốc cứng — D-028-1).
- **Hợp đồng nhịp (D-032):** khi `story_film` bật, đọc từ `vidlib/plan/pace.py` và `config/channel.json → pace`; giữ nguyên hành vi cũ cho video không bật cờ.
- **Sổ dữ kiện (`facts.py`):** mọi số liệu/khẳng định đi qua `claims` + `sources` có hạng nguồn A/B/C/D; nguồn D cảnh báo/loại; claim `disputed`/`hypothetical` phải có từ rào đón trong VO.
- **Ngân sách brief:** `vidlib/plan/brief.py` chỉ nhúng khối phù hợp với video hiện tại; phần tĩnh đặt trước phần động để tối ưu token caching; phần tham khảo dài để trong `prompts/reference/`.
- **Resolver không đoán bừa:** `asset_resolve.py` tuyệt đối không âm thầm thay đồ vật bằng vật khác nghĩa.
- **Kiểm sau sửa:** `python -m unittest discover -s tests/unit/plan -t .` và `python scripts/gates.py`.
