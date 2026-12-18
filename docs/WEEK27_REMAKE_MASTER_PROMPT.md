# MASTER PROMPT — LÀM LẠI TUẦN 27/12/2026 – 02/01/2027 BẰNG STORY-WORLD (A–F)

> **Ngày lập:** 17/12/2026 · **Nhánh:** `feat/story-world` (không merge `main`, không đăng YouTube/TikTok)
> **Phạm vi:** làm lại 7/7 video + viết lại kịch bản của `projects/WEEK_2026-12-27.md`.
> **Thứ tự bắt buộc:** Dữ liệu → Review code & lookdev → (tài liệu này) → WP-0..WP-4 (engine) → Pilot 1 video → 6 video còn lại → QA + chấm mù → báo cáo.

---

## 0. Dữ liệu khán giả hiện tại (`reports/analytics-2026-12-17.md`, 28 ngày, kéo lúc 17/12)

| Tín hiệu | Số liệu | Hệ quả cho tuần này |
|---|---|---|
| View 28 ngày | 6.968 (28 ngày trước: 195) · 7 sub mới | Kênh đã được feed đẩy — giữ nhịp 1 video/ngày |
| Nguồn view | **92% feed Shorts**, 6% tìm kiếm | Hook + 6 giây đầu quyết định; SEO là phụ |
| Thắng lớn | *Penny From a Skyscraper Can't Kill You* (30 s, **88%** xem TB, 1.323 view) · *Last 5 Reps Build Almost All Your Muscle* (40 s, **92%**) · *Running Makes You Shorter* (1.292 view) · *Why Your Muscles Shake on the Last Reps* (946 view trong 48 giờ) | Tiêu đề/hook dạng **khẳng định trái trực giác** thắng tiêu đề "Why X?" trơn. Video ~30 s giữ tốt nhất |
| Chỗ rơi người xem | Trung vị **giây 6**; **6/6** video rơi ở beat `setup` (C02) — đều là câu dẫn "researchers measured…", "People think…" | **C02 phải là hình mới + con số gắn lên vật trong 1 s**, không có câu "People assume…" |
| Series | `body-myths` / `inside-your-run` được phân phối nhiều nhất; `behind-the-screen` giữ tốt nhất (58%) | Giữ cơ cấu 3 nhóm như lịch cũ |
| Hook yếu | *Human Can Outrun a Horse* (giữ ở giây 3: 92% vs trung vị 111%) | Câu hỏi dài, không có hình sự kiện ở frame 0 |
| Quốc gia | 80% view từ VN | Không tự xem/chia sẻ trong nhóm quen (YouTube học sai đối tượng) |

**Luật rút ra cho 7 video (áp dụng cả 7):**
1. Độ dài **28–33 s**, 7 shot, ~75–82 từ, Edge/ElevenLabs ≤ 2,8 từ/giây, có ngắt thở.
2. Câu 1 = câu hỏi tiêu đề (≤ 2,5 s, kiểm bằng `title_spoken`); **câu 2 là một sự thật gây sốc có con số**, không phải "mọi người nghĩ…".
3. C02 đổi chỗ/đổi cỡ/đổi vật, con số dính lên vật ≤ 1 s sau khi vào shot.
4. Re-hook ở 10–14 s ("But here's the weird part…", "So what's the pop?").
5. Đáp án ở 65–85% thời lượng, là **sự kiện vật lý trên hình** đúng từ khoá; 1 câu bonus ≤ 16 từ; `loop_frame`.

---

## 1. Review code & lookdev (17/12) — những gì thật sự chạy được

### 1.1 Lỗi tìm thấy khi review (sửa trong WP-0)
| # | Lỗi | Bằng chứng | Trạng thái |
|---|---|---|---|
| R1 | `studio.py analytics` **chết** khi một dự án không có `production.json` (F3 gọi `load_json(path, None)` — `None` nghĩa là *bắt buộc có file*) | Lần chạy đầu 17/12: `✖ Thiếu file projects\why-your-muscles-shake-on-the-last-reps\production.json` | Đã sửa `vidlib/publish/analytics.py` |
| R2 | Nơi chốn chỉ bằng dữ liệu (B8: `kitchen_counter`, `park_track`, `inside_body`, `beehive`…) bị **bộ kiểm Python từ chối** dù `stage.js` dựng được | `sb check` → `set 'kitchen_counter' không có` | Đã sửa `engines/adapter.py → data_location_sets()` |
| R3 | Màng bụng (`peritoneum`, B5) dựng bằng 2 ống trụ hở độ mờ 0,56 → **trông như cái hũ**; mảng ma sát là quả cầu nằm ngoài vỏ thân | Lookdev C01 (`projects/_lookdev_w27/work/preview/C01.jpg`) | WP-2 |
| R4 | `hand` không có tham số nếp nhăn → video "ngón tay nhăn" không thể cho thấy ngón tay nhăn | Lookdev C02 | WP-1 |
| R5 | `film_day` + `hands_ecu` của KIỂM E dùng tay của `creature adult` = **khối cầu**; xà phòng là cục trắng | `scratch/verify_e/b_1.jpg` | Không dùng `film_look` tuần này (ghi nợ kỹ thuật) |
| R6 | `make` (B1) không có API thì dùng **lời đọc viết cứng** cho 2 chủ đề (side stitch, honeybee) | `vidlib/pipeline/make.py:_default_vo_lines_for_prompt` | Ghi nợ; không dùng `make` để sản xuất — storyboard viết tay theo brief |
| R7 | `park_track`, `meadow_trail`, `kitchen_counter` là cảnh **ban ngày** | `config/locations/presets.json` | Dùng `track`, `meadow`, `tabletop`, `bedroom`, `gym` (đêm) |
| R8 | `pathtrace` thiếu module (`three-gpu-pathtracer` chưa vendor) | `scratch/verify_e/README.md` | Tắt |
| R9 | `body.cut: "front"` mở khe ở **hông +x**, không phải mặt trước (lathe: x = sin φ, z = cos φ; khe cũ căn giữa φ = π/2) → hai viền xanh nằm bên phải thân | Lookdev C01 | Sửa trong WP-2, **chỉ khi `visual_fix_a`** (job cũ giữ y hệt) |
| R10 | `frame_fill` lùi máy cho lọt **cả hộp bao** vật dài và kéo tâm nhìn về tâm hộp → không thể cận ĐẦU ngón / một vùng bụng dù shot khai `camera.look` | Lookdev C02 (thấy ống tay áo thay vì ngón) | `visual_fix_a` + `camera.look` (hoặc `organ` + `dist`) → bỏ qua frame_fill |

### 1.2 Lookdev đạt (dùng được ngay)
- Người chạy cắt giấy `card2d rig:*` chạy thật trên `track` đêm (A3 `verb_motion`).
- Lò vi sóng `model:vintage-microwave` (Poly Haven, PBR) trên `tabletop` đêm.
- Thân người cắt bổ `type: "body"` thấy xương sườn/phổi/dạ dày (sau WP-2 mới dùng cho shot đáp án).
- Bàn tay `hand` đọc rõ 5 ngón khi máy đặt phía đầu ngón (−z), từ trên xuống.

### 1.3 Cờ bật cho 7 video (đặt trong từng `storyboard.json`, **không** đổi `brand/motion_system.json` → baseline giữ nguyên)
| Bật | Lý do |
|---|---|
| `visual_fix_a` | Không lưới cửa sổ trong cảnh bên trong; canh khung theo vật được nói; người làm đúng động từ |
| `motion_director` | Mỗi câu có sự kiện, `dead_air` ≤ 5%, SFX theo động tác |
| `title_spoken`, `clue_arc`, `static_share_gate` | QA vòng câu hỏi / manh mối / khung đứng yên |
| `living_materials` | Da, mô ướt có clearcoat/sheen |
| `in_place_reveals`, `sim_fx` | Chỉ ở shot thật sự dùng (micro, hơi nước, nước) |
| `shot_match`, `preview_first`, `graphic_gate`, `flag_experiments` | Cổng chặn ĐỎ trước khi render đủ; ghi `production.json` để học từ số liệu |

| Tắt | Lý do |
|---|---|
| `film_look`, `film_day_look`, `pathtrace` | R5, R8 |
| `chapter_pill`, `punch_center_captions` | Chủ kênh đã chê chữ chồng chữ (≤ 2 dòng nhãn); chưa có số liệu |
| `story_fork` | Kênh dùng `loop_frame` |
| `body_bright` | Nhận diện kênh = đêm |
| `scene_manifest` | Bật thử ở pilot; nếu manifest compile làm lệch bố cục thì tắt cho 6 video sau (ghi rõ trong báo cáo) |

---

## 2. Gói việc engine (mỗi gói một commit, cờ/tham số mặc định tắt → `baseline_check` không đổi)
- **WP-0** — R1 + R2 (đã sửa) + test hồi quy cho cả hai.
- **WP-1** — `hand` (cinema): `wrinkle` 0..1 keyable (rãnh dọc đầu ngón + da tái), `curl`, `pull`, `arm_len` (ống tay ngắn cho cận). Lưới/vật liệu đầu ngón chỉ đổi khi shot dùng `wrinkle`. **Hero mới `finger`** (ngón macro dựng đứng, đệm hướng máy, móng, nếp khớp; `neighbors`): `wrinkle`, `xray` (lộ xương đốt + bao khớp MCP có dịch), `gap` (kéo tách khớp), `bubble` (bọt khí). Lookdev: `wrinkle` đọc ra "ngón ngâm nước" ở cận 70 mm; khớp + bọt đọc rõ. → dùng cho video ngón tay **và** bẻ khớp (thay `joint` của WP-3).
- **WP-2** — `peritoneum` dựng lại: hai vỏ mỏng (mảnh cầu hở trên/dưới) ôm thành bụng, trượt ngược pha; mảnh ma sát mềm (alpha hướng tâm) nằm giữa hai lớp ở hông phải; hai lớp ửng đỏ dần. R9 sửa khe cắt trước (cờ `visual_fix_a`). Lookdev: ở tầm trung đọc được sườn + màng + dạ dày có dịch; **cận quá thì vỡ** → shot đáp án dùng tầm trung + nhãn.
- **WP-3** — Không làm bằng `parts` được (khối toon không phát sáng → lưới RGB thành khối màu chết). Thay bằng 2 hero nhỏ: `subpixel_grid` (`r`/`g`/`b` keyable, vạch tắt vẫn mờ 8%) và `food_block` (mặt cắt đọc nhiệt: `heat` = vỏ 1,25 inch nóng, `conduct` = nhiệt lan vào lõi; mặc định 18 × 12 × 16 cm để còn lõi lạnh). R10 sửa trong `main.js`.
- **WP-4** — Test: `tests/unit/...` cho R1, R2, WP-1, WP-2; 5 cổng (ruff, unittest, smoke, visual_regression, baseline_check `--slugs bench-tire-hairs`).

---

## 3. Bảy kịch bản mới (VO tiếng Anh; số đọc bằng chữ; nguồn đã mở/kiểm)

Lịch giữ nguyên ngày và slug; tiêu đề đổi theo luật §0.

### 3.1 CN 27/12 — `why-easy-runs-make-your-heart-rate-climb` · Inside Your Run · True (cơ chế còn tranh luận → hedge)
**Title 1:** *Why Heart Rate Climbs on Easy Runs* · từ khoá: `heart rate climbs on easy runs` / `cardiac drift`
| Shot | Beat | VO | Hình (vật chính → sự kiện) |
|---|---|---|---|
| C01 | hook | Why does heart rate climb on easy runs? | Người chạy đêm, đồng hồ tay cận cảnh, số nhịp tim nhảy lên |
| C02 | setup | In one lab test, effort never changed. Heart rate still rose from one thirty-four to one forty-eight. | Người đạp xe trên máy tập (đúng nghiên cứu), màn số `134 → 148 BPM` gắn trên máy |
| C03 | escalate | So the legs aren't the problem. | Cắt về chân đạp đều, nhịp không đổi (bác bỏ "chân mỏi") |
| C04 | escalate | But here's the weird part: you're slowly losing blood volume. Sweat pulls water out of it. | Inside: mạch máu, huyết tương vơi, giọt mồ hôi trên da |
| C05 | payoff (answer) | Less blood comes back to the heart, so each beat pushes out less. | Tim cắt bổ: mỗi nhịp bơm ít hơn (`stroke volume ↓`) |
| C06 | twist | To keep up, the heart beats faster. That's cardiac drift. | Đồng hồ nhịp tăng đúng từ "drift", accent bật |
| C07 | bonus | In one study, drinking enough to replace sweat kept the drift smallest. | Bình nước, vòng về frame 0 |
**Nguồn:** Laginestra et al. 2023, Am J Physiol Regul Integr Comp Physiol (β1-blockade; `pubmed 37306400`: 134 → 148 bpm, phút 10–60, 57% VO2max); Montain & Coyle 1992 J Appl Physiol (`pubmed 1447078`: tăng nhịp tim tỉ lệ thuận mức mất nước, r = 0,99; uống nhiều nhất → trôi ít nhất); Coyle & González-Alonso 2001 (`pubmed 11337829`).

### 3.2 T2 28/12 — `do-microwaves-cook-from-the-inside-out` · Everyday Physics Myths · True
**Title 1:** *Do Microwaves Cook From the Inside Out? No.*
| C01 | hook | Do microwaves cook from the inside out? | Lò vi sóng đêm, đĩa xoay, hơi nước bốc từ mép thức ăn |
| C02 | setup | No. The waves only reach about one inch into the food. | Khối thức ăn cắt đôi, thước `1–1.5 IN` gắn trên vỏ ngoài phát sáng cam |
| C03 | escalate | That's why the edges scorch while the middle stays icy. | Mép sủi, lõi xanh lạnh, nhiệt kế ở lõi đứng yên thấp |
| C04 | escalate | They shake water molecules near the surface, and that makes heat. | Macro: phân tử nước lắc trong lớp ngoài |
| C05 | payoff | So how does the center ever get hot? | Re-hook: máy đẩy vào lõi lạnh |
| C06 | answer | Conduction. Heat creeps inward from the hot outer layer. | Sóng nhiệt lan dần vào lõi, lõi chuyển cam đúng từ "Conduction" |
| C07 | bonus | That's why it says let it stand: the middle is still cooking. | Đồng hồ `3 MIN`, vòng về frame 0 |
**Nguồn:** FDA *Microwave Ovens* ("do not cook food from the inside out"); Univ. Nebraska–Lincoln *Microwave Safety* (trích USDA: "penetrates food 1 to 1 ½ inches", "standing time of at least 3 minutes"); USDA FSIS *Cooking Safely in the Microwave* (bản lưu trữ: phần giữa chín nhờ dẫn nhiệt).

### 3.3 T3 29/12 — `why-your-fingers-wrinkle-in-water` · Body Myths · True (chức năng: Disputed)
**Title 1:** *Why Fingers Wrinkle in Water (It's Not Soaking)*
| C01 | hook | Why do fingers wrinkle in water? | Đầu ngón tay trong bồn nước đêm, nếp nhăn hiện dần (WP-1) |
| C02 | setup | If the nerve to a finger is cut, that finger stays smooth. | Hai bàn tay, một ngón trơn nhẵn, nhãn `NERVE CUT` |
| C03 | escalate | So it's not water soaking in like a sponge. | Miếng bọt biển phồng (ghost "myth") bị gạch |
| C04 | escalate | But here's the weird part: your nervous system does it on purpose. | Đường thần kinh sáng chạy từ cổ tay tới đầu ngón |
| C05 | answer | It squeezes the blood vessels under your fingertips. | Inside đầu ngón: mạch máu co lại |
| C06 | twist | The pad shrinks, and the skin folds into ridges. | Đệm ngón xẹp, nếp nhăn sâu đúng từ "ridges" |
| C07 | bonus | One study found wrinkly fingers grip wet marbles faster. Another found no difference. | Viên bi ướt, vòng về frame 0 |
**Nguồn:** *Comparison of the finger wrinkling test…* (PubMed 907018: 24 bệnh nhân tổn thương thần kinh hoàn toàn không nhăn); Wilder-Smith & Chow 2003 (Microvascular Research 66(1):68–72; PubMed 12826076); Kareklas, Nettle & Smulders 2013 (Biol Lett; PubMed 23302867 — vật chìm được chuyển nhanh hơn; KHÔNG dùng con số "12%": chưa kiểm được trong abstract); Haseleu et al. 2014 (PubMed 24416318: không ảnh hưởng).

### 3.4 T4 30/12 — `why-screens-make-yellow-without-yellow-pixels` · Behind the Screen · True
**Title 1:** *How Screens Make Yellow With No Yellow Pixels*
| C01 | hook | How do screens make yellow? | Điện thoại đêm hiển thị quả chanh vàng |
| C02 | setup | Zoom in on this lemon. Only red, green and blue lights. | Macro lưới subpixel R/G/B, nhãn `NO YELLOW` |
| C03 | escalate | No yellow light ever leaves the screen. | Phổ ánh sáng: chỉ 2 vạch đỏ + lục |
| C04 | escalate | So why does your brain see yellow? | Re-hook: máy đi vào mắt |
| C05 | answer | Your red and green cones both fire, in the same ratio real yellow light makes. | Hai loại nón võng mạc sáng đúng tỉ lệ, accent |
| C06 | twist | To your eyes, the fake and the real one match. | Chanh thật cạnh chanh trên màn hình giống hệt |
| C07 | bonus | Every color on this screen is just three lights. | Vòng về frame 0 |
**Nguồn:** LaValle, *Virtual Reality* (Cambridge UP), mục "Yellow = Green + Red" (lavalle.pl/vr/node182.html); Durand, MIT CSAIL *Computational Photography* — "Human and animal vision and color" (metamer). Bỏ câu "ong phân biệt màu giả" (không có nguồn).

### 3.5 T5 31/12 — `what-causes-a-side-stitch-when-running` · Inside Your Run · Disputed
**Title 1:** *What Causes a Side Stitch? Horse Riders Get It Too*
| C01 | hook | What causes a side stitch? | Người chạy đêm ôm hông (`hand_to_side`), vùng dưới sườn đỏ nhẹ |
| C02 | setup | Sixty-two percent of horse riders get them, and they barely breathe hard. | Người cưỡi ngựa trot đêm trên đồng cỏ, nhãn `62% OF RIDERS` |
| C03 | escalate | So it's not your lungs running out of air. | Body cutaway: phổi thở đều (ghost "myth") |
| C04 | escalate | What riders and runners share is the jolt. Every bounce tugs your gut. | Người chạy ↔ người cưỡi nhấp nhô cùng nhịp |
| C05 | escalate | A full stomach sloshes with each step. | Dạ dày có nước sóng sánh theo bước (có tiếng) |
| C06 | answer | The leading suspect is your abdominal lining, two thin layers that rub and get irritated. | WP-2: hai lớp màng trượt, đỏ dần đúng từ "rub" |
| C07 | bonus | In studies, big drinks two hours before exercise raised the risk. | Vòng về frame 0 |
**Nguồn:** Morton & Callister 2000, MSSE 32(2):432–438 (PubMed 10694128: 62% cưỡi ngựa, 69% chạy bộ, n = 965); Morton & Callister 2015, Sports Med (PMC4281377: giả thuyết kích thích phúc mạc thành; đồ uống ưu trương/lượng lớn).

### 3.6 T6 01/01 — `why-knuckles-crack-not-bones-rubbing` · Body Myths · True (n = 1 → hedge)
**Title 1:** *Does Cracking Your Knuckles Cause Arthritis?*
| C01 | hook | Does cracking your knuckles cause arthritis? | Cận bàn tay kéo ngón, ngón cong lại (WP-1 pose) |
| C02 | setup | One doctor cracked only his left hand, every day, for over fifty years. | Ông lão (`rig:elder`) bên bàn đêm, nhãn `LEFT HAND · 50+ YEARS` |
| C03 | escalate | His right hand was the control. Neither hand got arthritis. | Hai bàn tay cạnh nhau, dấu ✓ cả hai |
| C04 | escalate | So what's the pop? It's not bones grinding. | Re-hook: X-quang khớp, hai đầu xương không chạm (ghost "myth") |
| C05 | answer | Pulling the joint apart drops the pressure in its fluid, and a gas bubble forms. | Hero `finger` xray: `gap` → `bubble` bung ra đúng từ "bubble", tiếng "pop" |
| C06 | twist | That sudden bubble is the crack. | Bọt đứng lại trong khớp |
| C07 | bonus | It lingers, so that knuckle can't crack again for about twenty minutes. | Đồng hồ `~20 MIN`, vòng về frame 0 |
**Nguồn:** Unger 1998, *Arthritis & Rheumatism* 41(5):949–950 (Ig Nobel Y học 2009, improbable.com); Kawchuk et al. 2015, PLOS ONE e0119470 (PMC4398549: khoang khí hình thành khi tách khớp; giai đoạn trơ ~20 phút). Bỏ "300 ms" (sai — nguồn ghi < 310 ms là thời gian cả cú bẻ, không phải lực "xé").

### 3.7 T7 02/01 — `why-you-cant-tickle-yourself` · Everyday Physics Myths · True
**Title 1:** *Why You Can't Tickle Yourself*
| C01 | hook | Why can't you tickle yourself? | Bàn tay tự cù lòng bàn chân, mặt không phản ứng |
| C02 | setup | In a lab, the same touch felt ticklier when a robot did it. | Cánh tay robot vuốt lòng bàn tay, nhãn `ROBOT: TICKLIER` |
| C03 | escalate | Your skin felt the exact same thing both times. | Hai vệt chạm giống hệt nhau |
| C04 | escalate | So the difference is in your head. | Re-hook: máy đi vào đầu |
| C05 | answer | Your cerebellum predicts the touch from your own move and turns the feeling down. | Tiểu não sáng, tín hiệu cảm giác bị giảm |
| C06 | twist | Your brain saw it coming. | Mặt người bình thản |
| C07 | bonus | Add a split-second delay to the robot, and your own touch starts to tickle. | Vòng về frame 0 |
**Nguồn:** Blakemore, Wolpert & Frith 1998, Nat Neurosci (PubMed 10196573); Blakemore, Frith & Wolpert 1999, J Cogn Neurosci 11(5):551–559 (trễ tăng → nhột hơn); Blakemore et al. 2000, NeuroReport (PubMed 10943682). Bỏ "200 ms" (không xác nhận được).

---

## 4. Quy trình sản xuất & cổng chất lượng
1. Sao lưu storyboard/script/post cũ vào `projects/_archive_week27_v1/` (chỉ JSON/MD).
2. Viết `storyboard.json` theo `prompts/storyboard_brief.md` + §0–§3; `python studio.py sb check <slug>` = 0 lỗi.
3. `python studio.py policy <slug>` (0% lặp khung).
4. Preview từng shot `studio.py sb preview` → soi bằng mắt → sửa.
5. `python studio.py video <slug>` (giọng ElevenLabs nếu đủ quota — free tier 10.000 ký tự; dự phòng Edge).
6. Cổng QA: **0 đỏ**, −14 LUFS, `shot_match` xanh ở C01, `static_share` ≤ 0,10, `dead_air` ≤ 5%.
7. Chấm mù `harsh-viewer` mỗi video; < 7,5/10 → sửa và render lại (tối đa 2 vòng).
8. Cập nhật `projects/WEEK_2026-12-27.md` (bảng mới + điểm chấm), `post.md`, bìa 9:16.

## 5. Không làm
- Không đăng, không hẹn giờ, không đổi tiêu đề video đã đăng, không merge `main`.
- Không bật cờ mặc định trong `brand/motion_system.json`.
- Không commit file trong `projects/` (gitignore) hay file tài sản 3D.

---

## 6. Nhật ký thực thi 17/12 (bổ sung sau khi làm — đọc trước khi làm lại)

### 6.1 Sửa nguồn & kịch bản so với §3
| Video | Đã sửa | Vì sao |
|---|---|---|
| Nhịp tim | Tác giả S1 = **Laginestra** et al. 2023 (không phải "Fujii"); bỏ chuỗi "ít máu về tim → mỗi nhát bóp ít hơn → tim đập nhanh" | S1 và Coyle 2001 nói **ngược chiều**: nhịp tim tăng mới làm thể tích nhát bóp giảm (nhóm chẹn β1: HR không trôi, SV tăng 13%). Kịch bản mới: số 134 → 148 (lab, đạp xe) → nóng lên + mất nước → càng nóng/khô tim càng nhanh (Montain & Coyle) → "cardiac drift" → uống bù ~81% mồ hôi thì tăng ít nhất |
| Nhịp tim | PMID Montain & Coyle trong storyboard cũ (1400058) là bài vasopressin → đúng là **1447078** | Kiểm bằng NCBI esummary |
| Ngón tay | Wilder-Smith & Chow ở *Microvascular Research*, không phải *Muscle Nerve*; bỏ "12%" | Kiểm bằng NCBI efetch |
| Màn hình | Nguồn: LaValle *Virtual Reality* node182 ("Yellow = Green + Red", metamerism) + node181 (ba loại nón) + Stockman & Sharpe 2000 (PMID 10814758). Bỏ trang MIT OCW chung chung. Thêm "almost any screen" | Một số TV từng có điểm ảnh vàng (hedge) |
| Khớp ngón | Thêm deWeber 2011 (PMID 21383216, n = 215) để n = 1 của Unger có chỗ dựa; twist = "tiếng rắc là bọt **hình thành**, không phải vỡ" (Kawchuk 2015 CL4); 20 phút = Kawchuk 2015 phần Introduction | Ig Nobel (improbable.com) trả 403 → dùng BBC + Wikipedia ref cho chi tiết "left hand, 50+ years" |
| Tự cù | PMID NeuroReport đúng là **10943682** (storyboard cũ ghi 10620382 = bài giáo dục học) | NCBI esummary |

### 6.2 Sửa pipeline R11–R24 (mặc định giữ hành vi cũ; test `tests/unit/plan/test_week27_pipeline_fixes.py`)
| # | Chỗ | Sửa |
|---|---|---|
| R11 | `sbedit._preview_marks` | preview lấy mốc từ VO/nháp → `at: {word}` không vỡ khi chưa có giọng |
| R12 | `verb_motion` | không thêm ngựa 3D khi đã vẽ ngựa 2D + người cưỡi |
| R13 | `beat_director._counts_prop` | đếm prop đúng loại |
| R14 | `action_sfx` | import `mix.cfg` đúng tên |
| R15 | `beat_director` | sfx fill_level = `splash` (không có `water_slosh`) |
| R16 | `sbedit.strip_text` | bỏ cả `overlay2d` → khung bìa sạch nhãn |
| R17 | `stage.js` ride_of | `seat_x/seat_y/seat_z` (người cưỡi ngồi lưng ngựa; quầng sáng bám thân người chạy) |
| R18 | `visual_craft._shot_has_inside_view` | nhận `inside_view` / prop `body` → không gắn ống kính cắt lớp nhầm shot |
| R19 | `anatomy.js` | `focus_tint` 0..1 (mặc định 1 = như cũ) |
| R20 | `beat_director` | prop `body` dùng `pulse` thay `glow_on` (tim/thân không bị nhuộm vàng) |
| R21 | `storyboard._alias_prop_key_pos` | key prop viết `pos` bị engine bỏ qua im lặng → đổi sang `at` (khi `at` không phải mốc từ) |
| R22 | `beat_director` | câu ngắn: neo vào từ thật, không thì `{u}`; `auto_actions: false` tắt hành động tự sinh |
| R23 | `policy._icons_of` | khung lặp tính cả `draw` rig, cơ quan `show`/`focus`, `set:` → rig/set/cơ quan khác ≠ cùng khung |
| R24 | `text.build_loop_frame_outro` | outro loop_frame bỏ prop_actions/gestures/do; chỉ bỏ `at` khi là mốc từ |
| R25 | `hero.js` phone | `screen_color` / `screen_gain` tuỳ chọn (mặc định vai `cold` như cũ) |
| R26 | `hero.js` food_block | `crust_heat` 0..1 tuỳ chọn: vỏ ngoài ấm theo `heat` (mặc định 0 = vỏ giữ màu cũ) — để nhãn "HOT EDGE" chỉ vào chỗ trông nóng |
| R27 | `voices.vo_cfg` | `vo_overrides` trong storyboard (chỉ khoá `*_ms`/`pad_all_lines`): chỉnh khoảng thở, ví dụ `pre_payoff_pause_ms`, mà không đổi lời nên không phải đọc lại giọng. Không khai báo thì giữ như cũ |

### 6.3 Bài học dàn cảnh (đọc trước khi viết storyboard tuần sau)
- **Một key không thể vừa có `at` mốc từ vừa có `at` toạ độ** (dict Python giữ cái sau) → dời vị trí theo `u`.
- `physics_sanity` hạ prop xuống sàn (y = 0): vật lơ lửng (lông vũ, quầng sáng) cần `floating: true`.
- `camera.look` tắt frame_fill (khi visual_fix_a) — dùng cho cận macro; vật rộng (lò vi sóng) trong khung 9:16 → máy key tay `camera: [{u,pos,look}]` để không bị dolly tự động cắt mép.
- Set đêm có cột/đèn tiền cảnh ở mép → `edge_foreground: true` ở shot hook khi nhân vật chính không bị cắt (đã soi preview).
- `cast_match: false` khi chủ thể là vật (lò vi sóng, ngón tay) — tránh chèn đầu bếp/nhân vật khổng lồ.
- `shot_match` dự phòng so danh từ trong lời với thứ shot **khai báo** → thêm `label` mô tả ("yellow screen", "knuckles hand") cho prop hero.
- Hook: luật QA bắt câu hỏi nói xong ≤ 2,5 s; reviewer + linter muốn mở bằng sự thật → **lời = câu hỏi, nhãn trên hình = con số/sự thật** (không lặp phụ đề).
- Ba shot X-quang khớp dùng set `black` + `rim_macro` (khác mặt bàn video ngón tay) → không lặp khung giữa các video.
- `apply_inside_view` tự gắn `cutaway` vào shot stage sớm nhất khi lời có "inside/nerve…" mà không shot nào khai báo inside view → ngón tay thành vỏ rỗng. Video không cần X-quang: đặt cờ `inside_view: false` ở storyboard.
- Prop `hand` (lòng bàn tay ngửa + ống tay áo rỗng) không dùng được ở cự ly cận — thay bằng `finger` (có `neighbors`, `xray/gap/bubble`).
- Quầng "tim" bám `rig:marathoner` (h 2.0): `ride_of` + `seat_x 0.15, seat_y 1.33, seat_z 0.12` = ngực trước (1.08 = bụng, 1.45 = cổ).
- Giọng trong storyboard cũ phải có trong `config/voice.json → pools` (Natasha đã bị bỏ → video tự cù dùng Matilda).
- Đối chiếu nguồn từng nhãn: "NEVER" (Unger: tay phải bẻ "rarely") và "3 CONES" (3 **loại** nón) là hai lỗi reviewer bắt được ở vòng 1.
- **Credit ElevenLabs:** giọng được tổng hợp nguyên bài một lần, khoá cache = toàn bộ lời. Đổi một chữ là đọc lại cả bài (khoảng 350–450 credit). Gói 10 000 credit đã cạn sau khoảng 3 vòng × 7 video. Khi đã hết credit thì có hai cách không tốn thêm: (1) dời câu giữa hai shot liền nhau mà chuỗi nối không đổi (tag âm thanh chỉ gắn ở beat hook/twist), để đẩy mốc đáp án; (2) dùng `vo_overrides.pre_payoff_pause_ms`.
