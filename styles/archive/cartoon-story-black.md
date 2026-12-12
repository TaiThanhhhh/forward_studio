# Cartoon Story Black (`cartoon-story-black`)

Hoạt hình kể chuyện 2D viền đen sắc nét trên nền dark-mode (cảm hứng kênh ammedia9192): nhân vật đầu tròn biểu cảm, khung cảnh chân trời chạng vạng tối giản, hộp banner chữ đen bo tròn nhấn vàng và phụ đề capcut_box.

- **Engine:** `html` · toàn bộ bằng code (không cần Flow)
- **Hợp chủ đề (tags):** story, mindset, habit, fitness, running, training, human, life, discipline, motivation, workout, recovery, cartoon
- **Nền đen tối thiểu:** 45% khung hình (QA đo)

## Nó KHÔNG phải là

- không nền sáng chói toàn màn — giữ nền tối dark-mode chạng vạng
- không tô bóng 3D thực tế nặng nề — giữ nét hoạt hình phẳng, viền đen rõ

## Bảng màu (nền đen + tối đa 2–3 màu)

- `bg` #0B0D12
- `ink` #F8F5EE
- `a` #E84D3D
- `b` #2EBFA5
- `c` #F9C74F
- nền chạng vạng dark-mode + kem sáng + đỏ san hô + xanh ngọc áo hoodie + vàng nhấn

## Chữ (text_fx / thumbnail)

- font `BeVietnamPro-ExtraBold.ttf` · cỡ 112 · chữ thường · vào bằng `pop` (7 frame) · số `#F9C74F`

## Luật nhịp

- **fps:** 30 fps mượt, chuyển động nhân vật rõ ràng
- **easing:** bounce — bật nảy vui mắt nhẹ nhàng
- **bounce:** có
- **cut_rule:** trượt khung sang cảnh kế tiếp (pan/truck) như đọc truyện tranh cuộn
- **rule:** mọi nhân vật đứng trên mặt đất rõ ràng trong bối cảnh tối giản, không trơ trọi trong hư không

## Luật chuyển động & ánh sáng (`motion` — khoá look cho agent)

- **Họ easing:** `sine` · **stagger:** 0.2 s
- **Camera ưa dùng:** push_in, orbit_slow, macro_slide
- **Light rig mặc định:** `three_point` · **bloom/fog:** subtle
- **Số màu nhấn tối đa:** 2

## Dấu (mũi tên / vòng / nhãn)

- **arrow:** mũi tên đậm viền đen
- **circle:** vòng nhấn vàng đậm
- **label:** hộp banner đen bo tròn viền trắng + thanh nhấn vàng

## Chuyển cảnh · âm thanh · giọng · thumbnail

- chuyển cảnh: cut, dip
- gói SFX (cue chung → âm): pop→pop, hit→thud, whoosh→whoosh_soft, tick→tick, ding→ding
- nhạc: lo-fi upbeat acoustic + synth kể chuyện truyền cảm hứng, 110 BPM · 110 BPM
- persona giọng: người kể chuyện gần gũi, truyền năng lượng tích cực, gãy gọn
- thumbnail: nhân vật hoạt hình 2D viền đen đậm trong khung cảnh tương phản mạnh, hộp tiêu đề đen chữ trắng-vàng 2–3 từ

## Cho Flow (khi style này dùng clip Flow)

- image_style: Clean 2D bold-outline cartoon storytelling — Expressive round-headed 2D cartoon characters with crisp thick black outlines and flat cel fills inside a moody twilight dark-mode park or running track panel
- video_motion: snappy 2D character poses, clean side-scrolling camera pans, expressive reactions

## Nguồn

- studio — engine html + three (vòng 11) — engines/html/looks.js · styles/cartoon-story-black.json @ `—` · license: mã của kênh; font Baloo2 / BeVietnamPro (OFL-1.1)
- lấy từ: phong cách 2D cartoon storytelling viền đen đậm + caption banner trên nền dark-mode
- cách chuyển: look `story` mới với viền đen 5px, nền chạng vạng tối giản, hộp thoại banner đen và world 3D toon đồng bộ
