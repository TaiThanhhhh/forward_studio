---
name: qa-rules
description: Luật hệ thống cổng QA và kiểm thử hình/âm thanh. Dùng khi sửa vidlib/qa/** (runner.py, qagate.py, checks/*) hoặc scripts/visual_regression.py, scripts/baseline_check.py.
---

# Luật vùng code: `vidlib/qa/`

- **ID tiếng Anh cố định (D-029):** mọi cổng kiểm phải dùng `Check(id, label_vi, severity, value, limit, ok, detail)`. Luật chặn trong `config/channel.json → qa.blocking` chỉ đọc `id` tiếng Anh, KHÔNG dựa trên chuỗi nhãn tiếng Việt.
- **Một nguồn cho ngưỡng nhịp (D-032):** kiểm `hook`, `question_arc`, `title_spoken` đọc `common.hook_sec()` và `vidlib/plan/pace.py`, không viết cứng `2.5` hay độ dài shot rải rác.
- **Cờ mới mặc định `false`:** mọi cổng QA mới chỉ chạy (hoặc nâng mức ĐỎ) khi cờ tương ứng trong `brand/motion_system.json` hoặc storyboard bật, để không phá `baseline_check` của video cũ.
- **Báo trung thực:** khi thiếu công cụ tuỳ chọn (vd `faster-whisper`, `open-clip-torch`), báo rõ trạng thái `available: False` trong báo cáo, không bịa số đo (D-028-3).
- **Chính sách đồ hoạ (`graphic_risk`):** giữ nguyên chuẩn `clinical` (`config/graphic_levels.json`): khung 0 và bìa tuyệt đối không có máu/vết thương/cắt mổ lộ nội tạng.
- **Kiểm sau sửa:** `python -m unittest discover -s tests/unit/qa -t .` và đủ 5 cổng qua `python scripts/gates.py`.
