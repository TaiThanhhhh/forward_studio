# MASTER PROMPT — VÒNG 2 TUẦN 27/12: "MỖI VIDEO LÀ MỘT PHIM NGẮN + GIẢI THÍCH" (STORY-FILM)

> **Ngày lập:** 17/12/2026 · **Nhánh:** `feat/story-world` (không merge `main`, không đăng YouTube/TikTok)
> **Đầu vào:** review của chủ kênh cho 7/7 video tuần 27/12 (bản ngày 17/12, `docs/WEEK27_REMAKE_MASTER_PROMPT.md`) +
> ảnh chụp `Screenshot 2026-12-17 222359.png` (phụ đề + chip nguồn đè lên chân 3 nhân vật, thanh đen tiền cảnh bên trái).
> **Nguyên tắc của vòng này:** mọi lỗi reviewer bắt được phải sửa **ở tầng công cụ** (engine / planner / QA / brief) để
> mọi video sau tự đúng — không vá tay riêng từng video. Lỗi nào thấy được bằng mắt phải thành **cổng ĐỎ chặn render**,
> không phải ghi chú VÀNG (chủ kênh không đọc báo cáo QA).
> **Thứ tự bắt buộc:** §1 chẩn đoán → §2 ngữ pháp phim → §3 gói việc S0–S9 (mỗi gói 1 lần chạy 5 cổng) → §4 kịch bản v2 →
> §5 sản xuất + chấm mù → §6 báo cáo.

---

## 0. Reviewer nói gì — gom theo gốc rễ (35 ý → 12 gốc)

| # | Gốc rễ (tầng công cụ) | Ý review (video) | Bằng chứng đo được 17/12 | Gói |
|---|---|---|---|---|
| G1 | **Giựt toàn bộ video** | "giựt giựt" ở cả 7 video; "nhân vật cứ giật giật"; "chuyển cảnh giựt" | (a) `engines/three/hybrid.js → makeCard2D.drawFrame`: `look 'cutout' → step = 2` ⇒ nhân vật giấy **vẽ 15 khung/giây** trong khi máy quay 30 khung (ảnh dải 8 khung C01 side stitch: cặp khung 1–2, 3–4… trùng tư thế). (b) `vidlib/plan/beat_director.py` bước 3–4 tự chèn `pulse` (= `scale_wave` **2 chu kỳ trong 0,45 s, biên độ 8–14 %**) cứ ~1,5 s để qua luật "dead air" ⇒ đo hiệu khung `knuckles` thấy dao động chu kỳ 4 khung (≈ 7,5 Hz) ở **mọi** shot. (c) `do: squash` trên ngón tay. (d) `whip_match` / `zoom_through` / `flash` giữa hai bối cảnh không liên quan. (e) `orbit_slow` quanh não/vật = "xoay vòng vòng". | S1 |
| G2 | **Không có câu chuyện liền mạch** | "muốn một câu chuyện/bộ phim"; "ghép đại mấy object rồi chuyển cảnh" | Mỗi shot là một bối cảnh mới (`tabletop` → `bedroom` → `black` → …); không có nhân vật chính xuyên suốt; mỗi shot máy bắt đầu lại từ đầu | S2 |
| G3 | **Động tác không giống thật** | bẻ khớp không thấy bàn tay làm gì; cù = nách; người chạy tại chỗ; cưỡi ngựa không giống cưỡi, không tiến tới; robot đứng yên; "big drink" chỉ đưa cái bình | `verb_motion` chỉ đổi tư thế, không có **di chuyển trong không gian**; nhân vật/robot được nhắc trong lời nhưng 0 key; `hand`/`finger` không có tư thế "kéo/bẻ ngón" | S3 |
| G4 | **Bối cảnh sơ sài / sai chỗ** | "thêm nhiều bối cảnh, chi tiết đặc sắc"; lab đạp xe thành phòng gym; cưỡi ngựa trên sân vận động; "khung cảnh bên ngoài trống trơn" | `gym` dùng cho phòng thí nghiệm; `track` cho cưỡi ngựa; preset nơi chốn chỉ 4–8 vật, sau lưng là nền trống | S4 |
| G5 | **"Cây" giữa màn hình** | heart rate C02, side stitch (2 lần), ảnh chụp | `stage.js` ~dòng 720: thanh hộp đen `0.08 × 0.9 m` (`placeFg`) dán theo máy khi `edge_foreground`/`place_layers` — không phải vật thật, rơi vào 25–40 % chiều ngang | S1 |
| G6 | **Phụ đề + chip nguồn đè lên vật đang nói** | knuckles #5, ảnh chụp | `autocaptions._choose_cy`: phụ đề **cố định 1330–1455 px** (69–76 %), chỉ nhích ±45 px theo độ "bận" của ảnh, không biết vật chính ở đâu; engine không xuất hộp bao vật chính | S5 |
| G7 | **Vật sai vật lý / sai hình** | điện thoại "lún dưới bàn"; "màn hình không giống điện thoại"; hộp thay vì món ăn; phân tử sơ sài | Điện thoại lún nửa thân dưới mặt `tabletop`; màn hình là tấm vàng trơn; "nón" võng mạc là **hình nón kem**; `food_block` là hộp | S6 |
| G8 | **Não / tế bào không chuyên nghiệp** | "não xoay vòng vòng rồi hình là xong, không chi tiết từng tế bào" | `brain` = cụm cầu hồng; không rãnh, không tiểu não thật, không zoom xuống neuron | S6 |
| G9 | **Kịch bản khó hiểu, thiếu phong cách viral** | "không hiểu", "bắt người xem động não"; "mất phong cách kịch bản viral, thông tin rồi thôi"; "chưa đủ kích thích ở lại" | 7 shot × ~4 s nhồi 1 khái niệm/shot, không ví von, không nhân vật, không "you"; đáp án là một câu thuật ngữ ("metamerism") | S7 |
| G10 | **Không có giải pháp** | "giải thích xong không đưa giải pháp — kênh giáo dục mà?" (cả 7 video) | Brief cấm mọi thứ sau `bonus`; không có beat `takeaway` | S7 |
| G11 | **Dẫn chứng có trong lời nhưng không có trên hình** | ngón tay: "tình nguyện viên" không xuất hiện; khớp: "ông bác sĩ" chỉ là thẻ giấy ngồi | Không có luật "lời nhắc nghiên cứu → hình phải diễn nghiên cứu" | S7 |
| G12 | **Một phong cách cho mọi video; 3D 100 %** | màn hình #2: "nhiều phong cách lên"; vi sóng #3: "đoạn nào dùng 2D thì cứ dùng" | `channel.json → styles.default` duy nhất; `hybrid_grammar` cấm `html_shot_between_three` (`card_share = 0 %`) | S8 |

> **Mâu thuẫn với quy tắc cũ — quyết định của vòng này (ghi vào `docs/DECISIONS.md`):**
> 1. `AGENTS.md` "không xoay style ngẫu nhiên" + nhận diện "Measured Cinema" (02/12) **giữ chữ ký** (nhãn neo vật, nguồn,
>    tỉ lệ thật) nhưng **cho mỗi series một "look" riêng** (S8) — không ngẫu nhiên, mà theo series.
> 2. `hybrid_grammar.forbidden: html_shot_between_three` **bỏ** cho beat giải thích trừu tượng (phổ ánh sáng, phân tử,
>    tín hiệu thần kinh): chèn 1–2 **đoạn 2D động** (S8) có chuyển cảnh khớp hình (match cut), không phải thẻ dashboard.
> 3. Luật "dead air ≤ 1,5 s → tự chèn pulse" **bỏ**: chuyển động liên tục đến từ nhân vật đi trong không gian + máy quay
>    bám theo, không từ vật phồng xẹp.
> 4. Độ dài: dùng profile có sẵn **`explainer` (30–45 s, mục tiêu ~40 s)** thay cho 28–33 s, vì cần thêm 1 cảnh dẫn
>    chứng + 1 câu giải pháp. Không dùng `long` (dữ liệu 30/11: video 40–54 s kém nhất).

---

## 1. Ngữ pháp "phim ngắn + giải thích" (chuẩn của các studio short khoa học đang viral)

Mức tin: **[quan sát]** = phân tích khung hình các short khoa học/cơ thể 3D đang viral 2025–2026 (dạng "điều gì xảy ra
trong cơ thể khi…", "phim ngắn 3D một nhân vật", hoạt hình khoa học 2D phẳng); **[nghiên cứu]** = nguồn học thuật trong
`docs/RESEARCH_VIRAL_SHORTS.md`. Chỉ lấy kỹ thuật, **không** chép tên/nhân vật/hình của kênh khác.

| # | Luật | Vì sao | Công cụ kiểm |
|---|---|---|---|
| F1 | **Một nhân vật chính, một tình huống đời thường, xuyên suốt** ("Bạn" / một người cụ thể đang làm việc thật: chạy buổi tối, quay lò vi sóng, nằm bồn tắm). Mọi shot giải thích **bắt đầu từ chính người/vật đó** (đi vào trong, cắt bổ, phóng to tại chỗ) rồi **trở về** họ. | [quan sát] short giữ chân tốt kể bằng nhân vật; [nghiên cứu] "you-anchor" trong brief | `story_spine` (S2): ≥ 70 % shot có `cast.lead` hoặc `continues_from` |
| F2 | **Liền mạch không gian**: tối đa **3 bối cảnh**/video; đổi bối cảnh chỉ bằng *match cut* (cùng hình dạng/vị trí), *xray/dive* tại chỗ, hoặc cắt theo động tác (cut on action). Cấm whip/flash/zoom_through giữa hai nơi không liên quan. | Chuyển cảnh "giựt" là lỗi #1 reviewer | `continuity` (S2, ĐỎ) |
| F3 | **Chuyển động liên tục mà êm**: nhân vật **đi trong không gian** (chạy tiến, cưỡi ngựa đi qua cảnh, tay với lấy cốc); máy quay bám theo (`follow_lock`/`track`) với gia tốc êm; vật **không** phồng xẹp để "có chuyển động". Hoạt hình 30 khung/giây đều. | [nghiên cứu] 12 nguyên lý hoạt hình: easing, follow-through; "sang = kiềm chế" | `jitter` (S1, ĐỎ) |
| F4 | **Diễn đúng đời thật**: cù = vùng nách/sườn của người khác; bẻ khớp = kéo/gập ngón đến khi "rắc"; uống = đưa bình lên miệng, ngửa đầu; cưỡi ngựa = người ngồi giữa lưng, nhún theo nhịp trot, ngựa đi tới | Reviewer bắt từng chỗ | `named_actor_idle`, `in_place_locomotion` (S3, ĐỎ) |
| F5 | **Mỗi cơ chế = một chuỗi nhân–quả nhìn thấy được**, ≤ 3 bước, mỗi bước một hình; khi trừu tượng (phổ, phân tử, tín hiệu) → **2D động** gọn, rõ hơn 3D | [quan sát] short khoa học 2D phẳng giải thích bằng ví von + sơ đồ động | S8 |
| F6 | **Ví von đời thường cho mọi thuật ngữ** (ví dụ "tiểu não = trợ lý đoán trước"; "màng bụng = hai lớp ni lông trơn"). Thuật ngữ chỉ đọc **sau** khi hình đã giải thích nó | Reviewer: "bắt người xem phải động não" | `jargon_gate` (S7) |
| F7 | **Dẫn chứng là một cảnh**: nhắc "nghiên cứu / tình nguyện viên / bác sĩ / phòng lab" → hình phải có người thật làm thí nghiệm đó, trong bối cảnh đúng (lab sinh lý gắng sức ≠ phòng gym) | Reviewer ngón tay #3, heart rate #2 | `evidence_visual` (S7, ĐỎ) |
| F8 | **Kết bằng giải pháp/việc làm được** ("Vậy lần sau: …") có nguồn, ≤ 18 từ, rồi mới vòng lặp | Kênh giáo dục; reviewer #4 heart rate | `takeaway` (S7, ĐỎ) |
| F9 | **Chữ không bao giờ đè vật đang được nói**; phụ đề tự đổi vùng (dưới ↔ trên) theo hộp bao vật chính; máy quay chừa "dải phụ đề" | Reviewer knuckles #5 | `caption_over_subject` (S5, ĐỎ) |
| F10 | **Bối cảnh "như ngoài đời"**: ≥ 12 vật bày trí đúng nơi (đồ thật, lớp xa – giữa – gần), không có vật vô nghĩa giữa khung | Reviewer knuckles #6, side stitch #2 | `set_density`, `center_clutter` (S4/S1) |

**Cấu trúc kịch bản v2 (~40 s, 9–11 shot, 95–115 từ, ≤ 2,7 từ/giây):**

| Nhịp | Giây | Việc | Ví dụ (ngón tay) |
|---|---|---|---|
| ① Hook hành động | 0–2,5 | Nhân vật đang làm việc đời thường + câu hỏi tiêu đề | Cô gái ngâm bồn tắm, giơ tay lên: ngón nhăn. "Why do your fingers wrinkle in water?" |
| ② Ngộ nhận | 2,5–7 | Điều ai cũng tin, **diễn ra trên hình** | Tay phồng như bọt biển hút nước (ghost "myth") |
| ③ Dẫn chứng = cảnh | 7–15 | Người thật trong thí nghiệm thật + con số dính lên vật | Bác sĩ thử ngâm tay bệnh nhân bị đứt dây thần kinh: một ngón **không** nhăn |
| ④ Re-hook | 15–17 | "So if it's not water… what is it?" | Máy đi vào trong đầu ngón |
| ⑤ Cơ chế (≤ 3 bước, có ví von) | 17–30 | Mỗi bước một hình, 2D nếu trừu tượng | Não ra lệnh → mạch máu co → đệm xẹp, da gấp nếp ("như vỏ bọc ghế khi rút bớt bông") |
| ⑥ Đáp án = sự kiện | 30–34 | Accent bật, sự kiện vật lý đúng từ khoá | Đệm ngón xẹp, nếp nhăn sâu đúng chữ "ridges" |
| ⑦ Giải pháp / dùng được | 34–39 | "So next time…" có nguồn | "Doctors use this: if one finger stays smooth, they check that nerve." |
| ⑧ Vòng lặp | 39–40 | Về khung 0 | Tay lại chìm xuống nước |

---

## 2. (Ghi chú) Cờ & tương thích
- Tất cả thay đổi engine nằm sau **một cờ mới `story_film`** trong `brand/motion_system.json` (mặc định `false`) và
  được bật trong từng `storyboard.json` của tuần này ⇒ `baseline_check --slugs bench-tire-hairs` phải giữ
  `Δdur = 0, ΔLUFS = 0, SSIM = 1.0, red = 0, yellow = 4`. Ngoại lệ có chủ đích (sửa lỗi thật, không phải đổi phong cách):
  thanh tiền cảnh giả (G5) và vật lún sàn (G7) — sửa cho mọi job nhưng chỉ khi job có `place_layers`/`physics_sanity`
  (baseline không dùng) → hash baseline không đổi.
- `job_hash`: chỉ nhúng trường mới vào `job.json` khi `story_film` bật.
- Mọi bảng mới (vị trí, động tác, look series, luật QA) là JSON trong `config/`, không `if/else` tên mới trong JS.

---

## 3. Gói việc (mỗi gói: code + test + 5 cổng; làm đúng thứ tự)

### S0 — Đo trước khi sửa (công cụ đo giựt)
- `vidlib/qa/checks/jitter.py` (id `jitter`, **ĐỎ khi `story_film`**, VÀNG khi không):
  1. **Dao động tỉ lệ/vị trí** — chuỗi hiệu khung (108 × 192, bỏ dải phụ đề 60–86 %) trong từng shot; tìm đoạn ≥ 6 khung
     mà hiệu khung đổi chiều liên tục với chu kỳ 3–6 khung và biên độ ≥ 2× nền ⇒ "rung/phồng xẹp".
  2. **Hoạt hình bước** — tỉ lệ cặp khung (i, i+1) gần trùng (hiệu < 0,15× trung vị) xen kẽ đều ⇒ "on twos".
  3. **Giật điểm cắt** — hiệu khung > 45 ở giữa shot (không phải điểm cắt).
  Ghi `work/jitter.json` (từng shot: `osc_share`, `twos_share`, `spikes`) + thêm vào `qa/report.md`.
- Chạy trên 7 video hiện tại để có số **trước**; mục tiêu **sau**: `osc_share ≤ 2 %`, `twos_share = 0`, 0 spike.

### S1 — Êm (G1, G5)
1. `config/hybrid_grammar.json → paper.anim_step` (mặc định `2` để baseline cũ y hệt; `story_film` → `1`):
   `makeCard2D.drawFrame` đọc `ctx.job.card_anim_step`.
2. `beat_director.direct_beats`: khi `story_film` — **không** tự chèn `pulse`/`squash` để lấp chỗ trống; vật được
   nhắc tên chỉ được `glow_on` mềm (1 lần/vật/shot); `pulse` còn lại (do người viết khai) bị ép `freq ≤ 1`,
   `amp ≤ 0.04` (một nhịp phồng nhẹ có easing). Bỏ `do: squash` tự sinh trên ngón tay/body.
3. `vidlib/plan/transitions.py`: khi `story_film` — chỉ cho `cut`, `match_cut`, `dissolve` (≤ 8 khung, dùng cho nhảy
   thời gian), `xray`/`dive` tại chỗ; `whip_match`, `zoom_through`, `flash`, `iris_match`, `tape_stop` ⇒ đổi về `cut`
   (ghi `notes`). `vcam` punch/kick tắt cho mọi nguồn (`timeline.punch_plan` trả `[]`).
4. Camera: `orbit_slow` khi `story_film` bị kẹp ≤ 20° cả shot; `push_in` bắt đầu ở vận tốc khớp shot trước (không giật
   tốc độ ở điểm cắt) — dùng `lib/motion` easing có sẵn.
5. **G5:** bỏ thanh đen `placeFg` giả. `foreground` chỉ nhận vật thật khai báo (`{"model": "plant-pot", "side": "left"}`)
   và bị đẩy ra **ngoài 18 % mép** khung, mờ DOF. QA `center_clutter` (ĐỎ khi `story_film`): vật tối/đen chiếm
   > 6 % diện tích trong cột giữa 20–80 % mà không phải vật được nhắc.

### S2 — Xương sống câu chuyện (G2)
- Trường storyboard mới: `story: {lead: "<id nhân vật>", world: "<set chính>", places: [≤ 3 set], arc: [...]}`.
- `vidlib/plan/story_spine.py`: (a) mỗi shot không khai `set` thì kế thừa `story.world`; (b) nhân vật `lead` tự có mặt
  ở shot "đời thường" với cùng `rig/outfit/hair`; (c) shot `inside_view` gắn `continues_from` shot trước (máy xuất phát
  từ đúng vị trí cơ quan trên người đó — dùng `getOrganWorldPos`), (d) tính `transition_in` theo F2.
- QA `continuity` (ĐỎ khi `story_film`): > 3 bối cảnh; đổi bối cảnh không qua match/xray/dive/cut-on-action;
  `lead` đổi diện mạo giữa các shot.

### S3 — Diễn đúng đời thật (G3)
- `config/verb_actions.json` thêm **di chuyển**: `run`, `walk`, `ride`, `cycle` có `travel_mps` (chạy bộ dễ 2,8 m/s, trot
  3,5 m/s…) ⇒ `stage.js` dời nhân vật theo trục đường + máy `follow_lock` bám, nền/đường kẻ trôi đúng tốc độ
  (parallax). Đạp xe trong lab dùng `stationary: true` (ergometer) — chỉ trường hợp này được đứng yên.
- `ride` (2D rig + 3D): người ngồi **giữa** lưng ngựa (`seat` theo khung xương ngựa), chân ôm hai bên, thân nhún
  đúng pha bước trot (2 nhịp/chu kỳ), ngựa đi tới. Bỏ đĩa vàng dưới yên.
- Động tác tay mới (dữ liệu `config/gestures.json` + `hand`/`finger` pose): `pull_finger` (tay kia nắm và kéo đốt),
  `bend_knuckles` (đan tay ép ra), `tickle` (ngón tay ngọ nguậy ở vùng nách/sườn của người khác, người kia co rúm),
  `drink` (đưa bình lên miệng, ngửa đầu, nuốt — dùng cả 2D và 3D), `reach_take`.
- Robot/cánh tay máy: `prop_actions.stroke` (đầu cọ lông vũ đi lại theo đường cong trên da) — `model:robot` không được
  đứng yên khi được nhắc.
- QA `named_actor_idle` (ĐỎ khi `story_film`): người/vật được gọi tên trong câu của shot mà 0 key/động tác/di chuyển.
  QA `in_place_locomotion` (ĐỎ): động từ chạy/đi/cưỡi mà vị trí thế giới của nhân vật không đổi và nền không trôi.

### S4 — Bối cảnh thật, dày chi tiết (G4)
- `config/locations/presets.json` thêm preset **đêm & ngày** (dữ liệu, mỗi preset ≥ 12 vật, 3 lớp xa/giữa/gần, ánh
  sáng có lý do): `exercise_lab` (ergometer, xe đẩy đo khí thở, màn hình ECG, bàn lab, người mặc blouse),
  `riding_arena` (hàng rào gỗ, cát, đèn chiếu, chuồng ngựa xa), `bathroom_tub` (bồn, gạch men, kệ chai, hơi nước),
  `home_kitchen` (bếp, lò vi sóng, kệ, đèn treo), `living_room` (sofa, đèn sàn, TV, cây), `clinic_room`,
  `neuro_lab` (ghế, bàn, cánh tay robot, máy tính), `city_park_path` (đường chạy công viên, đèn, ghế, cây hai bên —
  **không** cây giữa khung).
- `vidlib/plan/locations.py`: chọn preset theo **động từ + danh từ** (ride horse → `riding_arena`, lab + cyclist →
  `exercise_lab`); cấm `gym` cho "lab", cấm `track` cho "horse".
- QA `set_density` (VÀNG): < 12 vật nhìn thấy hoặc > 45 % khung là nền trống ở shot có nơi chốn.

### S5 — Chữ không đè vật (G6)
- Engine three ghi `meta.subject_boxes`: mỗi 3 khung một hộp NDC của vật/nhân vật chính (đã có logic chọn vật ở
  `frame_fill.js`) — chỉ khi `story_film`.
- `autocaptions._choose_cy`: chọn trong 3 dải **dưới 70–76 %**, **dưới thấp 82–86 %**, **trên 17–23 %** dải không giao
  hộp vật chính (+ lề 24 px), giữ nguyên dải trong cả một cụm chữ (không nhảy giữa cụm). Chip nguồn đi theo phụ đề.
- Máy quay khi `story_film`: `frame_fill` đặt vật chính trong khung 12–66 % chiều cao (chừa dải phụ đề dưới).
- QA `caption_over_subject` (ĐỎ khi `story_film`): > 4 % thời lượng có phụ đề/chip giao hộp vật chính.

### S6 — Vật đúng hình, đúng vật lý (G7, G8)
- **Chạm sàn:** `physics_sanity` hạ vật theo **đáy hộp bao** (không theo gốc toạ độ) ⇒ điện thoại không lún.
- **Điện thoại thật:** `phone` có viền bo, camera, `screen_image` (vẽ hình quả chanh / ảnh bất kỳ lên màn hình phát
  sáng) + `screen_zoom` để nối vào `subpixel_grid` bằng match cut.
- **Võng mạc:** hero `retina_cones` (tế bào nón thật: thân thuôn, đoạn ngoài xếp đĩa, sợi trục; 3 loại S/M/L với phổ
  hấp thụ nhô dần) — bỏ hình nón kem.
- **Não:** `brain` v2 — hai bán cầu có rãnh/hồi (displacement theo nhiễu), tiểu não có lá (folia) ở dưới-sau, thân
  não; `focus: "cerebellum"` sáng đúng vùng; `micro_zoom` (E5) xuống **tế bào Purkinje** (cây đuôi gai) có xung
  điện chạy — không xoay tròn quanh não.
- **Món ăn thật:** `food_block` → `dish` (`kind: "lasagna" | "soup_bowl" | "rice_plate"`) có mặt cắt nhiệt như cũ.
- **Phân tử nước:** `water_molecules` — mô hình cầu-que H₂O (O đỏ, H trắng, lưỡng cực), trường điện quay ⇒ phân tử
  xoay theo, va nhau, nóng lên (màu) — hoặc 2D động (S8).
- **Khớp ngón:** `finger` + tay thứ hai kéo thật (S3) và X-quang bao khớp có bọt khí.
- QA `ground_contact` (ĐỎ): vật có `rests_on` mà đáy hộp bao thấp hơn mặt đỡ > 1 cm.

### S7 — Kịch bản v2 (G9, G10, G11)
- `prompts/storyboard_brief.md` thêm mục **"Story-film v2"** (bảng §1) + luật: ví von cho mọi thuật ngữ, dẫn chứng là
  cảnh, beat `takeaway` bắt buộc trước vòng lặp, cấm "thông tin rồi thôi".
- `question_arc` thêm `takeaway: {shot, text, source}`; linter `vidlib/plan/linter.py`:
  - `takeaway` thiếu / không có `source` ⇒ ĐỎ.
  - Câu có `study|studies|lab|volunteers|participants|researchers|doctor|patients` mà shot không có nhân vật người ⇒
    ĐỎ (`evidence_visual`).
  - Thuật ngữ trong `config/jargon.json` (metamerism, cardiac drift, peritoneum, cerebellum, …) đọc ra trước khi có
    một câu ví von/giải nghĩa ⇒ VÀNG (`jargon_gate`).
- Độ dài: `length_profile: "explainer"`.

### S8 — Đa phong cách theo series + 2D khi cần (G12)
- `config/series_looks.json`: mỗi series một look (palette, ánh sáng, grade, kiểu chữ nhãn, set mặc định):
  `body-myths` → "clinic warm" (ấm, sáng vừa, da thật); `inside-your-run` → "dusk city" (hoàng hôn/đêm thành phố);
  `everyday-physics` → "home kitchen daylight"; `behind-the-screen` → "neon macro" (tối, màn hình phát sáng).
  `storyboard.series` tự chọn look; `styles.default` chỉ là fallback.
- `hybrid_grammar`: thêm lớp `explain2d` (html engine: sơ đồ động, phổ, phân tử 2D, đường tín hiệu) — tối đa 2
  shot/video, chỉ ở beat cơ chế, vào/ra bằng match cut từ vật 3D. Bỏ `html_shot_between_three` khỏi `forbidden`
  khi `story_film`.

### S9 — Cổng & chấm mù
- Thêm vào `qa.blocking` (chỉ khi `story_film`): `jitter`, `continuity`, `named_actor_idle`, `in_place_locomotion`,
  `caption_over_subject`, `ground_contact`, `center_clutter`, `takeaway`, `evidence_visual`.
- Test đơn vị cho từng check + fixture `tests/fixtures/story_film_storyboard.json`.
- 5 cổng: `ruff`, `unittest`, `smoke`, `visual_regression`, `baseline_check --slugs bench-tire-hairs`.

---

## 4. Bảy kịch bản v2 (VO tiếng Anh; nguồn đã kiểm ở vòng 1 — `docs/WEEK27_REMAKE_MASTER_PROMPT.md §3, §6.1`)

> Nhân vật chính, bối cảnh và giải pháp được chọn để sửa đúng từng ý review. Câu giải pháp chỉ dùng điều nguồn nói.

### 4.1 `why-easy-runs-make-your-heart-rate-climb` · Inside Your Run · look "dusk city"
- **Lead:** người chạy nữ (`rig:runnerf`), chạy **tiến** trên đường công viên ven sông lúc chạng vạng, đồng hồ tay.
- **Nơi chốn:** `city_park_path` → `exercise_lab` (dẫn chứng) → bên trong ngực cô ấy (xray tại chỗ) → `city_park_path`.
- **Cảnh dẫn chứng:** lab sinh lý gắng sức: người đạp **ergometer**, mặt nạ đo khí thở, màn hình ECG `134 → 148`.
- **Cơ chế (≤ 3 bước):** nóng lên + đổ mồ hôi → máu "loãng nước" ít đi (2D: ống nghiệm huyết tương vơi) → tim đập
  nhanh hơn để giữ lưu lượng → "cardiac drift" (thuật ngữ đọc **sau** hình).
- **Giải pháp (S2 Montain & Coyle 1992):** "So on long runs, sip early: replacing most of your sweat kept the drift
  smallest." + hình cô ấy uống bình nước **đang chạy** (động tác `drink`).
- Bỏ "cây" giữa khung; nhân vật luôn tiến tới.

### 4.2 `do-microwaves-cook-from-the-inside-out` · Everyday Physics Myths · look "home kitchen"
- **Lead:** người hâm **đĩa lasagna** trong bếp nhà; lấy ra, cắn: mép bỏng, giữa lạnh (phản ứng mặt).
- **Cơ chế:** sóng vào ~1 inch (thước trên mặt cắt lasagna) → **2D động**: phân tử nước cầu-que xoay theo trường đổi
  chiều, cọ nhau nóng lên → lõi chỉ ấm nhờ **dẫn nhiệt** (mặt cắt 3D chuyển cam dần vào trong).
- **Giải pháp (USDA/UNL):** "Stir it halfway, then let it stand three minutes — the middle keeps cooking."
  Hình: khuấy, đồng hồ 3:00 chạy.

### 4.3 `why-your-fingers-wrinkle-in-water` · Body Myths · look "clinic warm"
- **Lead:** cô gái trong **bồn tắm** (`bathroom_tub`), giơ tay ra khỏi nước, nhìn ngón nhăn.
- **Dẫn chứng = cảnh:** phòng khám, bác sĩ ngâm tay bệnh nhân có **dây thần kinh bị đứt** — một vùng ngón **không**
  nhăn (nhãn `NERVE CUT`), tay kia nhăn bình thường.
- **Cơ chế:** dây thần kinh giao cảm phát lệnh → mạch dưới đầu ngón co (xray tại chỗ) → đệm ngón xẹp, da gấp nếp
  ("như vỏ gối rút bớt bông").
- **Thí nghiệm bi ướt** (Kareklas 2013 vs Haseleu 2014): tay nhặt bi ướt chuyển hộp — "one study: faster; another: no
  difference".
- **Giải pháp (PubMed 907018, test nhăn ngón):** "Doctors use it as a nerve test: a finger that won't wrinkle can mean
  a damaged nerve."

### 4.4 `why-screens-make-yellow-without-yellow-pixels` · Behind the Screen · look "neon macro"
- **Lead:** người cầm **điện thoại thật** (viền, camera) đang xem ảnh quả chanh, phòng tối ánh màn hình.
- **Match cut:** màn hình → phóng tới khi thấy **subpixel R/G/B** (đỏ + xanh lá sáng, **xanh dương tắt từ từ đúng chữ
  "off"** — sửa #4) → phổ ánh sáng (**2D**): chỉ 2 vạch đỏ + lục, không vạch vàng.
- **Cơ chế:** đi vào mắt → **võng mạc thật** (tế bào nón S/M/L) → ánh sáng vàng thật và đỏ+lục kích nón L/M **cùng tỉ
  lệ** (2D: hai cột đo giống nhau) → não đọc "vàng".
- **Ví von:** "Your eye doesn't see light. It reads three meters — and two different mixes can give the same reading."
- **Giải pháp/tự thử:** "Try it: put a water drop on your screen — it magnifies the red, green and blue dots."
  (hình: giọt nước trên màn hình thấy subpixel). Bỏ đọc thuật ngữ "metamerism" như đáp án.

### 4.5 `what-causes-a-side-stitch-when-running` · Inside Your Run · look "dusk city"
- **Lead:** người chạy nam chạy **tiến** trên đường công viên, chậm lại, ôm hông.
- **Dẫn chứng:** người cưỡi ngựa thật trong **`riding_arena`** (đúng tư thế, ngựa đi trot tiến), nhãn `62% OF RIDERS`.
- **Cơ chế:** nhịp nảy kéo nội tạng (2D: dây treo dạ dày dao động) → dạ dày đầy sóng sánh (xray tại chỗ trên người
  chạy) → hai lớp màng bụng cọ nhau đỏ lên ("như hai lớp ni lông ướt chà vào nhau").
- **Giải pháp (Morton & Callister 2015):** "Skip big drinks in the two hours before a run; if it hits, slow down."
  — câu "slow down" phải có nguồn, nếu không thì bỏ. Hình: **uống ngụm nhỏ** thay vì tu cả bình (động tác `drink`).

### 4.6 `why-knuckles-crack-not-bones-rubbing` · Body Myths · look "clinic warm"
- **Lead:** người ngồi bàn làm việc buổi tối, **đan tay ép ra / kéo từng ngón**: "rắc" (ECU bàn tay thật, động tác
  `pull_finger`).
- **Dẫn chứng = cảnh:** ông bác sĩ thật (3D/2D cắt giấy chuyển động mượt) bẻ tay **trái** mỗi ngày, tay phải không,
  lịch đếm năm chạy tới "50+"; hai phim X-quang tay cạnh nhau: cả hai không viêm khớp.
- **Cơ chế:** kéo khớp ra → áp suất dịch khớp giảm → **bọt khí hình thành** (xray khớp MCP, `gap` + `bubble`) — tiếng
  rắc là bọt **sinh ra**, không phải xương cọ.
- **Giải pháp (deWeber 2011 + an toàn chung):** "Cracking itself looks harmless. But if a joint hurts or swells, get it
  checked."
- Phụ đề không bao giờ đè bàn tay (S5).

### 4.7 `why-you-cant-tickle-yourself` · Everyday Physics Myths · look "living room"
- **Lead:** hai anh em trên sofa: anh cù **nách/sườn** em → em cười co rúm; em tự cù nách mình → mặt tỉnh bơ.
- **Dẫn chứng = cảnh:** `neuro_lab`, **cánh tay robot thật sự di chuyển** cây cọ trên lòng bàn tay tình nguyện viên
  (khi tự điều khiển vs. robot tự làm) — robot không đứng yên.
- **Cơ chế:** não gửi lệnh vận động + **bản sao dự đoán** → tiểu não so khớp → giảm cảm giác ("như tự đọc spoiler").
  Hình: **não v2** cắt nghiêng, tiểu não sáng đúng chỗ, zoom xuống tế bào Purkinje có xung chạy — không xoay vòng.
- **Twist + tự thử (Blakemore 1999):** "Add a split-second delay, and your own touch tickles more." → "Try it: tickle
  your palm with a feather, then let a friend do it."

---

## 5. Sản xuất & cổng chất lượng
1. Lưu storyboard cũ vào `projects/_archive_week27_v2/` (chỉ JSON/MD).
2. Viết `storyboard.json` mới theo §4 + `story_film: true` + `length_profile: "explainer"`; `sb check` = 0 lỗi.
3. Preview từng shot (`studio.py sb preview`) → soi mắt: chuyển động, bối cảnh, chữ né vật.
4. Render; cổng QA **0 đỏ** gồm các check S0–S9; `jitter.osc_share ≤ 2 %`, `twos_share = 0`.
5. Chấm mù `harsh-viewer` mỗi video (song song); < 7,5/10 → sửa và render lại (tối đa 2 vòng).
6. Cập nhật `projects/WEEK_2026-12-27.md`: bảng trước/sau theo **từng ý review** (35 ý), điểm chấm mù.

## 6. Báo cáo cuối cho chủ kênh (tiếng Việt, trung thực)
- Ý review nào đã sửa ở tầng công cụ (tự đúng cho video sau), ý nào chỉ sửa trong kịch bản tuần này, ý nào **chưa** làm
  được và vì sao (ví dụ: mô hình 3D chưa đủ đẹp → dùng 2D thay thế).
- Số đo `jitter` trước/sau cho 7 video.
- Không đăng, không hẹn giờ, không merge `main`.
