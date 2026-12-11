# Cinema 3D Night (Measured Cinema) (`cinema3d-night`)

Vòng 25 — Measured Cinema: nơi chốn thật lúc đêm (chung cư, phố mưa) dựng bằng code, vật liệu vật lý, đèn natri + trăng, phố ướt phản chiếu, sương mũ. Máy quay kể chuyện (bám, rơi cùng, quay quanh khoảnh khắc đông cứng); số liệu viết bằng ánh sáng bám vật; lầm tưởng là chất liệu ma; vật rơi theo vật lý có lực cản.

- **Engine:** `three` · toàn bộ bằng code (không cần Flow)
- **Hợp chủ đề (tags):** fall, falling, gravity, drop, rain, raindrop, weather, cat, animal, terminal velocity, physics, speed, impact, city, night, height, storm, collision, survive
- **Nền đen tối thiểu:** 35% khung hình (QA đo)

## Nó KHÔNG phải là

- không bảng/thẻ chữ trôi nổi — số liệu là chữ ánh sáng bám vật
- không khoảng đen trống — luôn có nơi chốn đêm
- không đồ chơi low-poly, không ma-nơ-canh
- không máy đứng — máy kể chuyện có lý do

## Bảng màu (nền đen + tối đa 2–3 màu)

- `ink` #F2F4F8
- `a` #F2A33A
- `b` #9FB4FF
- `c` #E8EEFF
- `bg` #000000

## Chữ (text_fx / thumbnail)

- font `Inter-Bold.otf` · cỡ 104 · chữ thường · vào bằng `fade` (8 frame) · số `#F2A33A`

## Luật nhịp

- **fps:** full
- **easing:** mượt, có quán tính
- **bounce:** không
- **camera:** máy kể chuyện: bám/rơi cùng vật, cẩu, lùi để lộ, quay quanh khoảnh khắc đông cứng
- **cut_rule:** một cú máy; cắt chỉ trên chuyển động hoặc đi xuyên cửa ở ranh giới ý

## Luật chuyển động & ánh sáng (`motion` — khoá look cho agent)

- **Họ easing:** `sine` · **stagger:** 0.22 s
- **Camera ưa dùng:** macro_slide, push_in, rack, orbit_slow
- **Light rig mặc định:** `rim_macro` · **bloom/fog:** bloom_subtle + fog_exp_0.04
- **Số màu nhấn tối đa:** 2

## Dấu (mũi tên / vòng / nhãn)

- **arrow:** đường dẫn sáng mảnh
- **circle:** vòng sáng mảnh
- **label:** chữ ánh sáng bám vật (LabelMono)

## Chuyển cảnh · âm thanh · giọng · thumbnail

- chuyển cảnh: cut, zoom_through
- gói SFX (cue chung → âm): pop→tick, hit→thud, whoosh→whoosh, tick→tick, ding→ting
- nhạc: low cinematic pulse, soft piano, distant rain ambience · 84 BPM
- persona giọng: người kể chuyện điềm tĩnh, tò mò, như phim tài liệu đêm
- thumbnail: một khoảnh khắc vật lý đông cứng giữa phố đêm: vật thật sắc nét, một con số viết bằng ánh sáng hổ phách bám vào nó, nền bokeh đèn natri

## Cho Flow (khi style này dùng clip Flow)

- image_style: Cinematic 3D render, night city — Realistic physically based night scene: wet asphalt reflecting sodium streetlights, apartment facades with warm lit windows, light fog, shallow depth of field, deep blacks
- video_motion: motivated camera moves: follow, crane, slow orbit around a frozen moment

## Nguồn

- studio — engine three.js (look3d cinema + engines/three/cinema.js) — https://github.com/mrdoob/three.js @ `None` · license: MIT
- lấy từ: engines/three/main.js → LOOK3D.cinema · engines/three/cinema.js (bối cảnh, mèo, giọt nước, chữ ánh sáng)
- cách chuyển: toàn bộ bằng code; docs/VISUAL_BIBLE.md là luật hình
