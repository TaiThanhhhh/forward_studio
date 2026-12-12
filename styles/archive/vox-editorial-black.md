# Vox Editorial Black (`vox-editorial-black`)

Phong cách báo chí giải thích kiểu Vox phiên bản Dark-Mode: nền than chì tối (#0E1014) có lưới cột và vân giấy mảnh, font Serif báo chí Caladea + Mono chú thích nguồn, bút dạ quang vàng Vox (#F5D547) quẹt ngang từ khóa, chuyển cảnh trượt dứt khoát và phụ đề vox_highlight.

- **Engine:** `html` · toàn bộ bằng code (không cần Flow)
- **Hợp chủ đề (tags):** explainer, science, data, history, economy, policy, climate, health, running, marathon, research, study, news, journalism, map, vox
- **Nền đen tối thiểu:** 48% khung hình (QA đo)

## Nó KHÔNG phải là

- không nền trắng chói toàn màn hình — giữ bản sắc dark-mode của kênh
- không hoạt hình nảy nhí nhảnh — nhịp báo chí dứt khoát, rõ ràng

## Bảng màu (nền đen + tối đa 2–3 màu)

- `bg` #0E1014
- `ink` #F4EFE6
- `a` #E5483B
- `b` #4CA8D8
- `c` #F5D547
- nền than chì tối ấm + kem báo chí + đỏ biên tập + xanh dữ liệu + vàng dạ quang Vox

## Chữ (text_fx / thumbnail)

- font `Caladea-Bold.ttf` · cỡ 108 · chữ thường · vào bằng `write_on` (8 frame) · số `#F5D547`

## Luật nhịp

- **fps:** 30 fps mượt, dừng sắc (snap)
- **easing:** snap — trượt báo chí dứt khoát, không nảy hoạt hình
- **bounce:** không
- **cut_rule:** trượt cột / gạt trang / quẹt dạ quang đúng từ khóa
- **rule:** mọi số liệu đều có ngữ cảnh và dải highlight vàng cho điểm mấu chốt

## Luật chuyển động & ánh sáng (`motion` — khoá look cho agent)

- **Họ easing:** `sine` · **stagger:** 0.2 s
- **Camera ưa dùng:** push_in, orbit_slow, macro_slide
- **Light rig mặc định:** `three_point` · **bloom/fog:** subtle
- **Số màu nhấn tối đa:** 2

## Dấu (mũi tên / vòng / nhãn)

- **arrow:** mũi tên biên tập chấm tròn gốc, đầu nhọn sắc
- **circle:** vòng khoanh vàng dạ quang nét sạch
- **label:** dải bút dạ quang vàng quẹt ngang, chữ đen đậm

## Chuyển cảnh · âm thanh · giọng · thumbnail

- chuyển cảnh: cut, dip
- gói SFX (cue chung → âm): pop→click, hit→thunk, whoosh→whoosh_soft, tick→tick, ding→ding
- nhạc: indie marimba + plucked synth báo chí thông minh, 108 BPM · 108 BPM
- persona giọng: nhà báo khoa học thông minh, rõ ràng, lôi cuốn kiểu Vox Explainer
- thumbnail: biểu đồ/vật thể biên tập sắc nét trên nền than tối, một vệt bút dạ quang vàng Vox làm nổi 2–3 từ serif đậm

## Cho Flow (khi style này dùng clip Flow)

- image_style: Dark-mode editorial motion graphics and photo collage — Warm charcoal dark editorial canvas with crisp paper cutout data cards, serif typography space, subtle film grain, and signature Vox highlighter yellow (#F5D547) accents
- video_motion: crisp decelerating editorial slides, smooth highlighter sweeps, measured data reveals

## Nguồn

- studio — engine html + three (vòng 11) — engines/html/looks.js · styles/vox-editorial-black.json @ `—` · license: mã của kênh; font Caladea (Apache-2.0) + RobotoMono (OFL-1.1)
- lấy từ: ngôn ngữ đồ họa báo chí giải thích (editorial data explainer, dark mode)
- cách chuyển: look `vox` mới trên nền tối ấm + hiệu ứng bút dạ quang + world 3D matte editorial đồng bộ
