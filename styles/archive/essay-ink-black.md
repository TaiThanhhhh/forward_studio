# Essay Ink Black (`essay-ink-black`)

Minh hoạ 2D tâm lý & triết lý tối giản trầm ấm (thể loại animated psychology essay): nền giấy than ấm dịu mắt, nhân vật 2D biểu cảm gần gũi, đất nung + xanh xô thơm + vàng kem, chuyển động điềm tĩnh nhiều khoảng thở, bong bóng suy nghĩ/lời nói gắn đầu nhân vật.

- **Engine:** `html` · toàn bộ bằng code (không cần Flow)
- **Hợp chủ đề (tags):** psychology, mind, habit, emotion, relationship, philosophy, anxiety, focus, behavior, mental, stress, decision, memory, story, lesson, feelings
- **Nền đen tối thiểu:** 55% khung hình (QA đo)

## Nó KHÔNG phải là

- không hiệu ứng chớp nhoáng, rung lắc hay neon chói mắt
- không dùng font hoạt hình quá trẻ con
- không nhồi nhiều biểu đồ kỹ thuật dày đặc

## Bảng màu (nền đen + tối đa 2–3 màu)

- `bg` #101012
- `ink` #F4ECE1
- `a` #E07A5F
- `b` #81B29A
- `c` #F2CC8F
- nền giấy than ấm + trắng ngà + đất nung (ấm) + xanh sage (dịu) + vàng cát

## Chữ (text_fx / thumbnail)

- font `Montserrat-Variable.ttf` · cỡ 106 · chữ thường · vào bằng `fade` (9 frame) · số `#F2CC8F`

## Luật nhịp

- **fps:** 30 fps êm ái
- **easing:** smooth — trượt vào dịu mắt, dừng nhẹ nhàng, tuyệt đối không giật hay rung
- **bounce:** không
- **stagger_frames:** 4
- **cut_rule:** chuyển cảnh mềm theo mạch suy nghĩ, giữ khoảng thở cho người xem ngẫm
- **rule:** một nhân vật hoặc ẩn dụ thị giác rõ ràng trong không gian thoáng, chữ ngắn gọn trang nhã

## Luật chuyển động & ánh sáng (`motion` — khoá look cho agent)

- **Họ easing:** `easeOut` · **stagger:** 0.16 s
- **Camera ưa dùng:** push_in, pull_out
- **Light rig mặc định:** `three_point` · **bloom/fog:** none
- **Số màu nhấn tối đa:** 2

## Dấu (mũi tên / vòng / nhãn)

- **arrow:** nét mảnh đầu chấm tròn thanh lịch
- **circle:** vòng gạch nhẹ màu vàng cát
- **label:** khung viền mảnh góc bo nhẹ trên nền than

## Chuyển cảnh · âm thanh · giọng · thumbnail

- chuyển cảnh: cut, dip, iris_match
- gói SFX (cue chung → âm): pop→pop, hit→thud, whoosh→whoosh_soft, tick→tick, ding→ding
- nhạc: piano mộc / lo-fi trầm ấm suy tư, 88 BPM · 88 BPM
- persona giọng: người trò chuyện sâu sắc, điềm tĩnh, thấu cảm
- thumbnail: nhân vật 2D tối giản trên nền than ấm + 2–3 từ đánh trúng tâm lý

## Cho Flow (khi style này dùng clip Flow)

- image_style: Calm editorial 2D psychology illustration — Warm minimalist 2D illustration on soft dark charcoal paper with ivory, muted terracotta, sage green, and warm gold accents, clean thin ink outlines
- video_motion: gentle unhurried entrances, subtle character breathing, calm dissolves

## Nguồn

- studio — engine html (vòng 19) — engines/html/looks.js · styles/essay-ink-black.json @ `—` · license: mã của kênh; font Montserrat / RobotoMono (OFL-1.1)
- lấy từ: 2D minimalist psychology & philosophy essay explainer genre
- cách chuyển: look `essay` trên engine html: nền than giấy ấm, viền mực mảnh, màu đất nung/xanh sage dịu, nhịp smooth không giật
