---
name: html-engine
description: Luật làm việc cho engine 2D Canvas HTML. Dùng khi sửa engines/html/** (beats.js, looks.js, icons.js, rig2d.js, backdrops.js, svgimport.js, media.js).
---

# Luật vùng code: `engines/html/`

- **Tách beat khỏi look:** beat (`beats.js`) diễn đạt ngữ pháp giải thích, còn nét vẽ/tiêu đề/thẻ/nhãn đi qua `c.K` (`looks.js`). Không hardcode màu; luôn dùng `c.col('ink'|'hot'|'cold'|'accent'|'dim'|'bg')`.
- **Dữ liệu điều khiển:** thêm beat phải khai báo `PARAMS` và `LAYOUTS` trong `engines/html/__init__.py`; thêm backdrop/set dressing đưa vào dữ liệu `config/*.json`, không viết nhánh cứng theo tên video.
- **Vùng an toàn 9:16:** giữ hình ảnh và nhãn trong Zone B (`layout_grid.stage`: y `390–1240`), tránh đè dải phụ đề Zone C (`1340–1460`) và cột icon phải (`x > 940, y > 700`).
- **Tái sử dụng hàm chuẩn:** easing dùng `lib/motion`; chuyển động nhỏ lặp lại (ngoáy tay/cù lét) ≤ 3.5 Hz để không kích hoạt cảnh báo `jitter` (D-031).
- **Chữ & font:** mọi chuỗi hiển thị là tiếng Anh tự nhiên; tránh ký tự ngoài bộ glyph của font style (bị `lint_glyphs` chặn).
- **Tất định & offline:** render thuần theo số frame `c.f` / `c.N` (không `Math.random()`, không gọi mạng khi render).
- **Kiểm sau sửa:** chạy `python scripts/visual_regression.py` và `python scripts/gates.py`.
