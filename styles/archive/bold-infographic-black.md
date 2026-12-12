# Bold Infographic Black (`bold-infographic-black`)

Đồ hoạ giải thích 2D tốc độ cao viền đậm sắc nét (thể loại bold-outline infographic explainer): nền tối sọc biên tập, khối vector viền đen dứt khoát, cobalt + đỏ nhấn + vàng, thẻ số liệu và so sánh trực diện dễ hiểu ngay lập tức.

- **Engine:** `html` · toàn bộ bằng code (không cần Flow)
- **Hợp chủ đề (tags):** history, military, survival, versus, comparison, facts, hypothetical, danger, extreme, war, scenario, money, speed, infographic
- **Nền đen tối thiểu:** 52% khung hình (QA đo)

## Nó KHÔNG phải là

- không mờ nhạt hay chuyển động lờ đờ
- không dùng icon trừu tượng khó đoán thay cho vật thể/nhân vật thật
- không đặt chữ tràn vào vùng đáy 20% của màn hình điện thoại

## Bảng màu (nền đen + tối đa 2–3 màu)

- `bg` #0B1018
- `ink` #F8FAFC
- `a` #EF4444
- `b` #3B82F6
- `c` #FACC15
- nền navy than đậm + trắng tinh + đỏ báo động + xanh cobalt + vàng nhấn

## Chữ (text_fx / thumbnail)

- font `BeVietnamPro-ExtraBold.ttf` · cỡ 114 · IN HOA · vào bằng `pop` (6 frame) · số `#FACC15`

## Luật nhịp

- **fps:** 30 fps sắc nét
- **easing:** snap — trượt vào nhanh rồi khoá đứng chính xác, không lê thê
- **bounce:** không
- **stagger_frames:** 2
- **cut_rule:** whip_match hoặc cắt dứt khoát sang dữ kiện/so sánh kế tiếp
- **rule:** mỗi khung hình là 1 tấm poster so sánh hoặc sự kiện trực quan với số liệu lớn rõ ràng

## Luật chuyển động & ánh sáng (`motion` — khoá look cho agent)

- **Họ easing:** `easeOut` · **stagger:** 0.16 s
- **Camera ưa dùng:** push_in, pull_out
- **Light rig mặc định:** `three_point` · **bloom/fog:** none
- **Số màu nhấn tối đa:** 2

## Dấu (mũi tên / vòng / nhãn)

- **arrow:** mũi tên đậm góc vuông sắc nét
- **circle:** vòng đỏ/vàng khoanh mục tiêu dứt khoát
- **label:** thẻ góc bo vừa, thanh màu nhấn bên trái, chữ in đậm dễ đọc trên mobile

## Chuyển cảnh · âm thanh · giọng · thumbnail

- chuyển cảnh: whip_match, tape_stop, cut
- gói SFX (cue chung → âm): pop→pop, hit→hit, whoosh→whoosh, tick→tick, ding→ding
- nhạc: nhịp điều tra/hành động hiện đại gãy gọn, 122 BPM · 122 BPM
- persona giọng: người dẫn tin sắc bén, giàu năng lượng, nhấn nhá rõ số liệu
- thumbnail: hai vật thể/nhân vật 2D viền đậm đối đầu + con số lớn vàng/đỏ tương phản mạnh

## Cho Flow (khi style này dùng clip Flow)

- image_style: Bold-outline 2D infographic animation — Crisp illustrated 2D vector characters and diagrams with bold dark outlines on deep navy-black background, cobalt blue, crimson red, and gold accents
- video_motion: snappy linear-out slides, bold counter reveals, sharp split comparisons

## Nguồn

- studio — engine html (vòng 19) — engines/html/looks.js · styles/bold-infographic-black.json @ `—` · license: mã của kênh; font BeVietnamPro / RobotoMono (OFL-1.1)
- lấy từ: 2D illustrated fast-paced infographic explainer genre (dark mode)
- cách chuyển: look `bold` trên engine html: nền navy đậm kẻ trục, vector viền đậm 3.5px, thanh so sánh & thẻ nhãn mạnh mẽ, easing snap
