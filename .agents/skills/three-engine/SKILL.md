---
name: three-engine
description: Luật làm việc cho engine 3D three.js. Dùng khi sửa engines/three/** (main.js, props.js, hero.js, lightrigs.js, physics.js, scenes/stage.js, looks/*).
---

# Luật vùng code: `engines/three/`

- **Nguồn dữ liệu, không viết cứng:** bảng màu, look3d, vật liệu (`config/materials3d.json`), đạo cụ nền (`config/set_dressing.json`), tốc độ đi (`config/locomotion.json`) đều đọc từ dữ liệu/config, không thêm bảng `if/else` cứng trong JS.
- **Thuần theo frame & tất định:** mọi hàm dựng cảnh (`scenes/*.js`) và nhiễu/hạt phải tất định theo số frame + `seed` (không `Math.random()`) để render song song và RESUME khớp từng frame.
- **Tái sử dụng hàm chuẩn:** easing và camera keyframe chỉ dùng `lib/motion/motion.js` (cùng hợp đồng với Python `lib/motion`).
- **Hợp đồng `job.json`:** engine không đọc `storyboard.json`; chỉ nhận `ShotSpec` qua `?job=<url>` và xuất `window.ready`, `window.renderFrame(f)`, `window.meta`.
- **An toàn `story_film` (D-030 / D-031):**
  - `card2d` vẽ đủ 30 fps (`anim_step: 1`), kẹp góc máy quanh tấm thẻ ≤ ±30°, tự đẩy né đồ bày biện cắt ngang.
  - `dof.cinf ≤ 2.2` khi `story_film`, không thanh tiền cảnh giả (`edge_foreground`), `CAP_SAFE` dùng 1 hệ số `k` và `lift` cố định cả shot (không nhảy zoom từng frame).
  - Không ép `orbit_slow > 20°` hoặc nhịp phồng-xẹp giả.
- **Không tải mạng lúc render:** mọi script/font/tài sản nạp từ máy chủ cục bộ; không gọi CDN khi chạy Edge headless.
- **Kiểm sau sửa:** chạy `python scripts/visual_regression.py` và `python scripts/gates.py`.
