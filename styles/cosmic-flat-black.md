# Cosmic Flat Black (`cosmic-flat-black`)

Hoạt hình vector phẳng khoa học/vũ trụ giàu chiều sâu trên nền đêm sâu (thể loại flat-vector science explainer): hình khối hình học sắc nét, bầu trời sao tinh tế, cyan + hổ phách + san hô có kiểm soát, vào cảnh nảy đàn hồi so le, zoom xuyên bộ phận nhân vật/vật thể để chuyển cảnh.

- **Engine:** `html` · toàn bộ bằng code (không cần Flow)
- **Hợp chủ đề (tags):** science, space, cosmos, universe, galaxy, evolution, immune, biology, cell, earth, energy, explainer, future, planet, body, health
- **Nền đen tối thiểu:** 55% khung hình (QA đo)

## Nó KHÔNG phải là

- không dùng icon 1 màu nhàm chán hay khung PowerPoint
- không rung lắc nét vẽ (giữ nét hình học phẳng sạch sẽ)
- không nhồi câu chữ dài lên sân khấu hình

## Bảng màu (nền đen + tối đa 2–3 màu)

- `bg` #070B1A
- `ink` #F6F7FB
- `a` #FF5E5B
- `b` #38BDF8
- `c` #FFB703
- nền đêm vũ trụ sâu + trắng sao + san hô rực + cyan quang học + vàng hổ phách

## Chữ (text_fx / thumbnail)

- font `Baloo2-Variable.ttf` · cỡ 118 · chữ thường · vào bằng `pop` (7 frame) · số `#FFB703`

## Luật nhịp

- **fps:** 30 fps mượt (ones)
- **easing:** bounce đàn hồi (overshoot nhẹ, dừng dứt khoát)
- **bounce:** có
- **stagger_frames:** 3
- **cut_rule:** zoom nối mạch hoặc trượt sang vật thể kế tiếp
- **rule:** một điểm nhìn chủ đạo mỗi khung hình, hình học phẳng rõ khối, không nhồi chữ

## Luật chuyển động & ánh sáng (`motion` — khoá look cho agent)

- **Họ easing:** `easeOut` · **stagger:** 0.16 s
- **Camera ưa dùng:** push_in, pull_out
- **Light rig mặc định:** `three_point` · **bloom/fog:** none
- **Số màu nhấn tối đa:** 2

## Dấu (mũi tên / vòng / nhãn)

- **arrow:** mũi tên vector bo tròn phát sáng nhẹ
- **circle:** vòng quỹ đạo mảnh màu nhấn
- **label:** thẻ viên thuốc nổi gọn gàng, chữ tương phản cao

## Chuyển cảnh · âm thanh · giọng · thumbnail

- chuyển cảnh: iris_match, whip_match, cut
- gói SFX (cue chung → âm): pop→pop, hit→thud, whoosh→whoosh_soft, tick→tick, ding→ding
- nhạc: synth ambient khoa học giàu cảm hứng kiểu vũ trụ, 112 BPM · 112 BPM
- persona giọng: người dẫn khoa học trầm ấm, tò mò, truyền cảm hứng lớn
- thumbnail: hình minh hoạ 2D phẳng rực rỡ giữa bầu trời đêm sâu + 2–3 từ chữ đậm sạch sẽ

## Cho Flow (khi style này dùng clip Flow)

- image_style: Flat geometric 2D science vector illustration — Vibrant geometric 2D vector art on deep cosmic navy-black background with clean silhouettes, glowing cyan and amber accents, and layered atmospheric depth
- video_motion: elastic staggered pop-ins, smooth orbital motion, crisp scale transitions

## Nguồn

- studio — engine html (vòng 19) — engines/html/looks.js · styles/cosmic-flat-black.json @ `—` · license: mã của kênh; font Baloo2 / RobotoMono (OFL-1.1)
- lấy từ: 2D flat-vector science explainer genre (deep-space dark mode)
- cách chuyển: look `cosmic` trên engine html: nền vũ trụ sâu, vòng quỹ đạo & sao tinh tế, khối vector phẳng đa sắc nảy đàn hồi
