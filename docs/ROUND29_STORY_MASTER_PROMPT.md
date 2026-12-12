# MASTER PROMPT — VÒNG 29: STORY-FIRST DOCUMENTARY CINEMA (LỊCH SỬ · CON NGƯỜI · BỐI CẢNH · CẤM THẺ UI TRỐNG)

> **Trạng thái:** Bản thiết kế chờ chủ kênh duyệt **TRƯỚC KHI VIẾT CODE HOẶC DỰNG VIDEO**.
> **Nhánh làm việc:** `round-28-keyframe-grade` (hoặc tách `round-29-story-cinema` khi chủ kênh duyệt).
> **Dự án kiểm chứng đầu tiên:** `projects/the-1901-centennial-light-story` (video hoàn chỉnh **54–60 giây**, có câu chuyện lịch sử đầy đủ, nhân vật người, bối cảnh thật, vật lý thật, **0 thẻ UI trống kiểu slide**, mục tiêu **≥ 8.0 / 10** thật trên mọi tiêu chí `harsh-viewer`).

---

## 0. Chẩn đoán thẳng thắn từ 5 ảnh góp ý của chủ kênh

Bản dựng thử trước (`why-a-1901-light-bulb-still-burns`, 38.8 s) tuy qua cổng QA kỹ thuật (0 đỏ) nhưng bị lỗi **tư duy đạo diễn** rõ rệt: trông như *"một cái bóng đèn xoay đi xoay lại kẹp giữa vài cái thẻ chữ SaaS"*, thiếu hẳn câu chuyện con người và bối cảnh lịch sử. Cụ thể 7 lỗi đã xác định từ 5 ảnh chủ kênh gửi:

| # | Vấn đề chủ kênh chỉ ra | Nguyên nhân gốc | Luật sửa vĩnh viễn ở Vòng 29 |
|---|---|---|---|
| 1 | Thiếu câu chuyện lịch sử (125 năm từ lúc nào, ở đâu, do ai làm, ai tặng, ai phát hiện?) | Cắt cụt câu chuyện để ép vừa 35 s | Đưa đủ tuyến nhân vật & mốc lịch sử thật: **Adolphe Chaillet** (Shelby, Ohio, ~1890s) → **Dennis Bernal** tặng Trạm cứu hoả Livermore (**1901**) → phóng viên **Mike Dunstan** điều tra phát hiện (**1972**) → cắt dây, **cảnh sát hộ tống** 22 phút (**1976**) → **Phoebus Cartel** (Geneva, **1924**). |
| 2 | Thiếu bối cảnh lịch sử; bị gò bó cứng nhắc vào 30 s | Ép kịch bản giàu chuyện vào `short` | Dùng `length_profile: "long"` (**54–60 s**, 11–12 cảnh) với **3 thế giới bối cảnh thật**: (A) Trạm cứu hoả đêm 1901 & phố 1976, (B) Phòng họp Geneva 1924 / Xưởng đèn, (C) Phòng thí nghiệm & căn phòng đêm có người đọc sách. |
| 3 | **Ảnh 1 (`lift3d` card):** Thẻ chữ đứng trơ trên nền đen — khó chịu, không thu hút | Lạm dụng Remotion card thay cho hình kể chuyện | **LUẬT CẤM THẺ UI TRỐNG (`NO-NAKED-CARDS`):** Không dùng card chữ toàn màn hình để kể nội dung. Thay Ảnh 1 bằng **cảnh phòng họp đêm 1924 (người thật `rig_human` đóng dấu hợp đồng `1,000 HOURS`)** nối tiếp **cân vật lý 3D (`scale`)** nghiêng giữa Độ sáng và Tuổi thọ. |
| 4 | **Ảnh 2 (`explode`):** Phân tách yếu, khó hiểu, 2 đường `BASE` và `GLASS` cắt chéo nhau thành chữ X | `bulb()` không gom nhóm theo cấu tạo; `explode` neo nhãn vào `(0,0,0)` thay vì tâm bounding-box của từng bộ phận | **Nâng cấp engine 3D (`WP-1`):** Gom `bulb` thành **3 cụm con sạch** từ trên xuống (`glass_dome`, `filament_assembly`, `brass_base`), tách dọc trục **Y** rõ từng tầng, neo leader-line đúng **tâm bounding-box thế giới**, kẻ ngang sang 2 bên **tuyệt đối không cắt chéo nhau**. |
| 5 | **Ảnh 3 (`stat_card` `2,500 °C`):** Tự nhiên ném ra cái card số, không có đối chiếu trực quan | Dùng thẻ số thay vì ẩn dụ vật lý | Thay bằng **cảnh so sánh vật lý trực diện**: **Dung nham núi lửa (~1.200 °C, đỏ cam)** bên trái vs **Dây tóc vonfram (2.500 °C, trắng loá — nóng gấp đôi dung nham!)** bên phải trên cùng một thước nhiệt thực. |
| 6 | **Ảnh 4 (`air_jet`):** Có ngọn lửa vàng bắn ra khỏi đỉnh bóng đèn — vô lý vật lý | Dùng hạt `air_jet` thay vì mô phỏng bức xạ vật đen | **Nâng cấp engine 3D (`WP-2`):** Bỏ hẳn `air_jet`/`flame`. Thêm 4 kênh vật lý thật cho `bulb`: **`temp`** (chuyển màu blackbody: đỏ sẫm → cam → vàng trắng → trắng loá), **`flicker`** (nhấp nháy bất ổn), **`darken`** (sạm kính do hơi vonfram bám — chuẩn NIST), và **`snap`** (điểm nóng thắt dây → chớp hồ quang 2 frame → đứt đôi nguội dần về đen). |
| 7 | **Ảnh 5 (`depth_layers` 3 card):** Tự nhiên hiện 3 thanh chữ vô hồn | Tóm tắt bằng danh sách chữ thay vì cho xem kết quả thật | Thay bằng **cảnh chia 3 vầng sáng trong căn phòng đêm có nhân vật người (`rig_human`) đang đọc sách**: dưới đèn **4W Carbon (1901)** tối mờ phải nheo mắt → dưới **60W Tungsten** sáng rực nhưng nóng đốt dây → dưới **9W LED** sáng mát, không có dây đốt nóng! |

---

## 1. Dữ kiện lịch sử & khoa học đã kiểm chứng (100% từ nguồn thật)

Mọi chi tiết đưa vào lời đọc và hình ảnh đều bám đúng các nguồn đã kiểm chứng (không bịa mốc năm, không bịa nhân vật):

1. **Chế tạo (~1890s · Shelby, Ohio):** Kỹ sư gốc Pháp **Adolphe Chaillet** phát minh & **Shelby Electric Company** thổi tay bầu thuỷ tinh, dùng **dây tóc carbon dày** hơn nhiều so với dây vonfram hiện đại.
2. **Lắp đặt (1901 · Livermore, California):** **Dennis Bernal** (chủ công ty điện nước Livermore Power & Water Co.) tặng bóng đèn cho **Sở cứu hoả Livermore** năm **1901**, treo trong nhà xe vòi rồng phố L Street để lính cứu hoả nhìn thấy xe khi có báo cháy ban đêm (đến năm 2026 tròn **125 năm**).
3. **Phát hiện lịch sử (1972):** Suốt hơn 70 năm gần như chỉ người địa phương biết, cho đến năm **1972** phóng viên trẻ **Mike Dunstan** (*Tri-Valley Herald*) lần hỏi các nhân chứng cao tuổi, xác minh nguồn gốc năm 1901 và gửi hồ sơ tới *Guinness World Records*.
4. **Chuyến di dời có cảnh sát hộ tống (1976):** Khi trạm cứu hoả chuyển sang Trạm số 6, vì sợ vặn tháo làm vỡ bóng đèn cổ, họ **cắt thẳng dây điện**, đặt vào hộp đệm chuyên dụng, chở bằng **xe cứu hoả có cảnh sát hộ tống** — cả chuyến đi chỉ tắt đèn đúng **22 phút** rồi cắm lại sáng liên tục đến nay (ngoại trừ vài lần mất điện ngắn).
5. **Hiệp ước bóng đèn (23/12/1924 · Geneva, Thụy Sĩ):** **Phoebus Cartel** (Osram, Philips, GE…) họp tại Geneva và đặt chuẩn giới hạn tuổi thọ bóng sợi đốt phổ thông ở **1.000 giờ** (trước đó nhiều bóng đạt 1.500–2.500 giờ).
6. **Vật lý bức xạ vật đen & bay hơi vonfram:**
   - Bóng 1901 hiện chỉ chạy quanh **4 watt** (như đèn ngủ mờ, nhiệt độ dây thấp → nguyên tử carbon gần như không bay hơi).
   - Bóng 60W hiện đại phải đốt dây vonfram tới **~2.500 °C** — **nóng hơn gấp đôi dung nham núi lửa (~1.200 °C)** — để bức xạ vật đen dịch mạnh vào vùng ánh sáng trắng nhìn thấy (năng lượng bức xạ tỉ lệ với $T^4$, nhưng ~90% vẫn thất thoát dạng nhiệt).
   - Ở 2.500 °C, nguyên tử vonfram thăng hoa/bay hơi khỏi bề mặt dây, bám lên thành kính nguội làm **sạm đen bóng đèn** (*bulb darkening*, nguồn NIST), khiến chỗ mảnh nhất ngày càng nóng hơn, nhấp nháy rồi đứt.
   - Đèn **LED** dùng bán dẫn phát quang điện tử (*electroluminescence*), **không cần đốt nóng dây kim loại**, nên chỉ tốn ~9W mà vẫn sáng tương đương 60W và bền **25.000+ giờ** (gấp tới 25 lần, nguồn U.S. DOE).

**Nguồn trích dẫn trong `storyboard.json`:**
- `S1`: *Centennial Light Bulb Facts & History* — Livermore-Pleasanton Fire Department (`https://www.centennialbulb.org/facts.htm`, `org`, 2024)
- `S2`: *The Great Lightbulb Conspiracy* — Markus Krajewski, *IEEE Spectrum* (`https://spectrum.ieee.org/the-great-lightbulb-conspiracy`, `journal`, 2014)
- `S3`: *LED Lighting* — U.S. Department of Energy (`https://www.energy.gov/energysaver/led-lighting`, `gov`, 2024)
- `S4`: *Incandescent Filament & Bulb Blackening / Blackbody Physics* — NIST (`https://www.nist.gov`, `gov`, 2024 — chỉ trích con số vật lý đã mở kiểm chứng trực tiếp trước khi viết storyboard).

---

## 2. Best Practices kể chuyện tài liệu khoa học (áp dụng cho cả kênh từ Vòng 29)

Tổng hợp từ nghiên cứu kể chuyện tài liệu ngắn (*Show, Don't Tell* — không nêu tên kênh đối thủ ở nội dung khán giả thấy):

1. **Con người trước, vật lý sau (Human Anchor → Scientific Twist):**
   - Khán giả nhớ **câu chuyện có người thật, địa điểm thật, năm thật** (lính cứu hoả Livermore 1901, phóng viên Mike Dunstan 1972, cuộc hộ tống 22 phút 1976, bàn họp Geneva 1924) lâu gấp nhiều lần sơ đồ trừu tượng.
   - Mỗi mốc năm/địa điểm chỉ in **1 dòng nhỏ gọn góc trên** kiểu phim tài liệu (`LIVERMORE, CA · 1901`, `GENEVA · 1924`) — đặt trực tiếp lên cảnh thật có nhân vật & bối cảnh, **tuyệt đối không cắt sang màn hình thẻ đen**.
2. **Luật "Cấm Thẻ UI Trống" (`NO-NAKED-CARDS`):**
   - Cấm dùng các composition Remotion toàn màn hình (`lift3d`, `stat_card`, `recipe:depth_layers` với nền đặc) làm cả một shot riêng biệt trong video kể chuyện điện ảnh.
   - Mọi con số (`125 years`, `22 min`, `1,000 hrs`, `2,500 °C`, `25,000+ hrs`) phải gắn trực tiếp lên **vật thể thật, cảnh so sánh trực quan, hoặc thước đo vật lý trong thế giới phim** (`lightlabel`, `ruler`, `scale`, `weight_split` nổi trong suốt).
3. **So sánh bằng vật quen thuộc (Concrete Scale Metaphor):**
   - Khán giả không cảm nhận được *"2.500 °C"* nóng cỡ nào trên một cái card → đặt **Dung nham núi lửa 1.200 °C** ngay cạnh **Dây tóc 2.500 °C** → 1 giây tắt tiếng cũng hiểu *"nóng gấp đôi dung nham!"*.
   - Khán giả không cảm nhận được *"4W vs 60W vs 9W LED"* trên 3 thanh chữ → đặt **người thật đang đọc sách trong phòng tối** dưới từng bóng đèn để thấy mắt nheo trong bóng tối vs phòng bừng sáng!
4. **Vật lý chân thực tuyệt đối (Zero Fake FX):**
   - Bóng đèn sợi đốt cháy đứt = **nóng đỏ → cam → trắng loá → nhấp nháy → sạm kính → chớp hồ quang → đứt dây tắt lịm**. Cấm gắn lửa hay khói phun ra ngoài bầu kính kín!
5. **Độ dài phục vụ câu chuyện:**
   - Khi chủ đề có cả **câu chuyện lịch sử + cơ chế vật lý**, cho phép chạy `length_profile: "long"` (**52–60 giây**, 11–12 cảnh, ~140–150 từ tiếng Anh ở tốc độ **2.5–2.65 từ/giây** có khoảng thở rõ) và vẫn giữ nhịp cắt mỗi 4–5 giây + re-hook mỗi ~15 giây để giữ chân xuyên suốt.

---

## 3. Các gói việc kỹ thuật (Work Packages) — Làm đúng thứ tự

### WP-1 · Sửa triệt để `bulb` & `explode` trong 3D Engine (khắc phục Ảnh 2)
- **`engines/three/hero.js` (`bulb`):**
  - Cấu trúc lại thành **3 nhóm con có tên rõ ràng** theo đúng thứ tự từ trên xuống dưới:
    1. `glass_dome` (bầu kính thuỷ tinh Fresnel + viền phản chiếu)
    2. `filament_assembly` (hai cọc dẫn kim loại + cuộn dây tóc carbon/vonfram — giữ thành một khối gắn kết, không rời rạc)
    3. `brass_base` (đui ren xoáy Edison bằng đồng + nút tiếp điểm đáy)
  - Cho phép tham số `thick: true` (dây carbon dày gấp 2.4× cho bóng 1901) vs `thick: false` (dây vonfram mảnh cho bóng hiện đại).
- **`engines/three/scenes/stage.js` (`explode`):**
  - Neo mỗi `lightlabel` vào **tâm bounding-box thế giới thật (`Box3.getCenter`)** của đúng nhóm con thay vì `child.position` `(0,0,0)` → **xóa hoàn toàn lỗi hai đường leader-line cắt chéo chữ X**!
  - Khi `axis: "y"`, đẩy `glass_dome` lên trên (`+spread`), giữ `filament_assembly` ở giữa (`0`), hạ `brass_base` xuống dưới (`-spread`), sắp xếp nhãn so le trái/phải gọn trong vùng an toàn trên phụ đề.
- **Kiểm chứng WP-1:** dựng ảnh test `qa/round29/bulb-explode-check.jpg`, soi bằng mắt xác nhận 3 tầng tách rõ + 3 đường dẫn thẳng không cắt chéo + đọc rõ 100%.

### WP-2 · Bức xạ vật đen, nhấp nháy, sạm kính & đứt dây tóc thật cho `bulb` (khắc phục Ảnh 4)
- **`engines/three/hero.js` (`bulb`):**
  - Thêm 4 kênh keyframe thật:
    - `temp` (`0..1`): nội suy màu bức xạ vật đen thật (`#661200` → `#ff3b08` → `#ff9922` → `#ffe8a0` → `#ffffff`) + cường độ phát sáng HDR tương ứng.
    - `flicker` (`0..1`): dao động bất ổn tất định theo frame (dùng sin đa tần theo seed, không random) mô phỏng dây quá nhiệt sắp đứt.
    - `darken` (`0..1`): phủ lớp tối sạm mặt trong bầu kính (*bulb darkening* do hơi vonfram ngưng tụ).
    - `snap` (`0..1`): khi `snap > 0.5` tách đôi dây tóc ở đỉnh vòm kèm điểm loé trắng hồ quang ngắn rồi tắt nguội về đỏ tối → đen.
- **Kiểm chứng WP-2:** dựng dải 4 khung `qa/round29/bulb-heat-snap.jpg` (`temp=0.25` đỏ cam → `temp=0.75` vàng sáng → `temp=1.0, flicker=0.8, darken=0.6` trắng loá sạm kính → `snap=1.0` đứt dây tắt tối), xác nhận không còn bất kỳ tia lửa giả nào.

### WP-3 · Cập nhật luật kênh (`NO-NAKED-CARDS`) vào `prompts/storyboard_brief.md` & `SKILL.md`
- Ghi rõ quy tắc: trong video kể chuyện tài liệu/khoa học, **không dùng thẻ UI đặc toàn màn hình (`lift3d`, `stat_card`, `recipe:depth_layers`)** để thay cho cảnh kể chuyện; mọi số liệu phải đặt trên bối cảnh/vật thể/so sánh trực quan thật.
- Bổ sung mẫu sử dụng nhân vật người (`rig_human` trong `engines/html/` + `mannequin`/CC0 `model:*` trong `engines/three/`) và bối cảnh lịch sử (`street`, `apartment_night`, `tabletop`, `bedroom`, `lab`, `office` backdrop).

### WP-4 · Dựng kịch bản & sản xuất trọn bộ `the-1901-centennial-light-story` (54–60 s, 12 cảnh, 0 thẻ UI trống)

**Cấu trúc 12 cảnh chi tiết (bối cảnh thật + con người thật + vật lý thật):**

| Shot | Thời gian | Vai trò | Thế giới & Visual thật (KHÔNG thẻ UI trống) | Engine | Lời đọc (VO tiếng Anh — ~142 từ, ~2.55 wps) |
|---|---:|---|---|---|---|
| **C01** | 0–4.5 s | **Hook** | **Trạm cứu hoả đêm 1901 (`lab`/`street` tối):** Cận cảnh bóng đèn 1901 rực cam ấm giữa bụi đêm + mốc nhỏ `LIVERMORE, CA · 1901` + `weight_split` `still burning after 125 YEARS.` | 3D `stage` (macro) | *"In a California fire station, one light bulb has been burning since nineteen oh-one."* |
| **C02** | 4.5–9.5 s | **Nguồn gốc & Con người** | **Xưởng chế tạo Ohio & Trạm cứu hoả 1901 (`scene` 2D đêm có nhân vật tả thực `rig_human`):** Ông **Dennis Bernal** trao bóng đèn thổi tay của kỹ sư **Adolphe Chaillet** treo lên phía trên xe cứu hoả đêm, ánh vàng ấm chiếu xuống người lính cứu hoả. | 2D `html` `scene` (`backdrop: street/lab`, `rig:elder` + `rig:casual`) | *"French inventor Adolphe Chaillet hand-blew it in Ohio, and Dennis Bernal donated it to light fire trucks at night."* |
| **C03** | 9.5–14.5 s | **Phát hiện 1972** | **Tòa soạn / bàn ghi chép đêm (`scene` 2D `office`):** Phóng viên trẻ **Mike Dunstan** (`rig:student` + kính lúp soi sổ ghi chép 1901 → 1972) phát hiện tuổi thật 71 năm của bóng đèn, đóng dấu `GUINNESS RECORD`. | 2D `html` `scene` (`backdrop: office`, `lenses` kính lúp) | *"For seventy years nobody noticed — until young reporter Mike Dunstan traced its history in nineteen seventy-two."* |
| **C04** | 14.5–19.5 s | **Kịch tính 1976 (Re-hook 1)** | **Đường phố đêm 1976 (`set: "street"` 3D):** Xe cứu hoả đỏ (`model:vehicle-truck-red`) + xe cảnh sát (`model:car-police`) chạy đêm hộ tống chiếc hộp đựng bóng đèn (dây bị cắt, đồng hồ bấm giờ `stopwatch` chạy `22 MIN`)! | 3D `stage` (`set: street` + CC0 models + `stopwatch`) | *"When the station moved in nineteen seventy-six, they wouldn't unscrew it — they cut the cord and gave it a police escort for twenty-two minutes."* |
| **C05** | 19.5–24.5 s | **Phản diện 1924 (Thay Ảnh 1)** | **Phòng họp Geneva 1924 (`scene` 2D `office` tối, `GENEVA · 1924`):** Ba lãnh đạo tập đoàn (`rig:office`) quanh bàn họp ký hiệp ước **Phoebus Cartel**, con dấu đỏ đóng xuống `1,000 HOURS` trên bóng đèn hiện đại. | 2D `html` `scene` (`backdrop: office`, 3 nhân vật `rig:office`) | *"So why do your bulbs die fast? In nineteen twenty-four, the Phoebus cartel really did cap bulb life at one thousand hours."* |
| **C06** | 24.5–29.0 s | **Cú bẻ lái Vật lý (Re-hook 2 — Thay Ảnh 1 phần 2)** | **Bàn thí nghiệm 3D (`tabletop`):** Chiếc **cân đĩa 3D (`scale`)** nghiêng mạnh giữa hai đĩa: một bên là bóng đèn rực sáng (`BRIGHTNESS`), bên kia là chiếc đồng hồ cát (`hourglass` — `LIFESPAN`), nhấn mạnh quy luật vật lý bắt buộc phải đánh đổi! | 3D `stage` (`scale` + `bulb` + `hourglass` + `lightlabel`) | *"But here's the twist: even without greed, physics forces the exact same brutal trade."* |
| **C07** | 29.0–34.0 s | **Mổ xẻ cấu tạo chuẩn (Sửa Ảnh 2)** | **Exploded view dọc trục Y chuẩn kỹ thuật:** Bóng 1901 dây carbon dày (`thick: true`) tách thành **3 tầng sạch**: `GLASS DOME` ở trên, `THICK CARBON COIL` ở giữa, `BRASS BASE` ở dưới — 3 đường leader ngang **không cắt chéo**, rõ từng chi tiết! | 3D `stage` (`bulb` + `explode` Y đã nâng cấp WP-1) | *"That nineteen oh-one bulb uses a thick carbon coil running at just four watts — barely a dim orange nightlight."* |
| **C08** | 34.0–39.0 s | **So sánh Dung nham (Thay Ảnh 3)** | **So sánh trực quan 2 vật thật trên thước nhiệt 3D (`lab`):** Bên trái là khối **dung nham núi lửa nóng chảy (`1,200 °C`, đỏ cam)**; bên phải là **dây tóc vonfram (`2,500 °C`, sáng trắng loá — hơn gấp đôi!)** kèm `ruler`/`thermometer` thật. | 3D `stage` (`rock`/`ball` dung nham nóng chảy vs `bulb` `temp=0.95` + `lightlabel`) | *"To actually light a room, tungsten wire must glow at twenty-five hundred Celsius — more than twice as hot as molten lava."* |
| **C09** | 39.0–44.5 s | **Quá nhiệt, nhấp nháy, sạm kính & đứt dây (Sửa Ảnh 4)** | **Cận cảnh macro bóng đèn 3D (`lab`, KHÔNG lửa giả!):** Dây tóc chuyển sắc blackbody đỏ cam → trắng loá, bắt đầu **nhấp nháy (`flicker`)**, mặt kính **sạm tối dần (`darken`)**, rồi **chớp hồ quang và đứt đôi (`snap`)**, nguội đỏ tắt lịm đúng từ `"snaps"`! | 3D `stage` (`bulb` với kênh `temp`/`flicker`/`darken`/`snap` WP-2) | *"At that heat, metal atoms boil off, darkening the glass as the wire thins, flickers, and snaps."* |
| **C10** | 44.5–50.5 s | **3 bóng đèn chiếu sáng người thật (Thay Ảnh 5)** | **Căn phòng đêm có nhân vật người (`rig:casual`) ngồi đọc sách (`scene` 2D `bedroom`/`studio`):** Ánh sáng chuyển qua 3 chế độ trực tiếp trên căn phòng & khuôn mặt nhân vật: (1) **4W Carbon** → vùng sáng cam tí hon, tối om (`125 yrs`), (2) **60W Tungsten** → phòng bừng sáng nhưng bóng rực đỏ ngắn ngủi (`1,000 hrs`), (3) **9W LED** → cả phòng sáng trong trẻo, mát lạnh, không dây đốt (`25,000+ hrs`). | 2D `html` `scene` (`backdrop: bedroom`, `rig:casual` + sách + vùng sáng động 3 mức) | *"Run a wire cool, and you're reading in the dark — until modern LEDs lit rooms without burning wire at all."* |
| **C11** | 50.5–56.0 s | **Chốt câu chuyện & Vòng lặp** | **Quay lại Trạm cứu hoả Livermore đêm nay (`lab`/`street` 3D):** Bóng đèn 1901 vẫn lặng lẽ toả ánh cam êm giữa hạt bụi đêm, `weight_split` `a nightlight in slow motion.`, quỹ đạo máy kéo mượt khớp chính xác khung 0 của C01 (`outro.mode: "loop"`, 8f bridge). | 3D `stage` (macro matching C01 frame 0) | *"[short pause] So the Centennial Light isn't lost genius — it's a nineteenth-century nightlight running in slow motion."* |

### WP-5 · Duyệt nhanh `--animatic` → Render thật Edge TTS → Chấm mù `harsh-viewer` (r1 → r2)
1. Chạy `--animatic` (~70 giây) để duyệt trước nhịp 56 s, góc máy và chữ.
2. Render đầy đủ 1080×1920 bằng `TTS_PROVIDER=edge` (không `--dry-run`), kiểm:
   - Cổng QA: **0 ĐỎ**, loudness **-14 LUFS / ≤ -1 dBTP**, `motiongate` **≥ 10%** (không vàng/đỏ).
   - `studio.py facts`: **SEO 100/100**, đủ nguồn gốc.
   - `studio.py policy`: **0% lặp khung · 0 lỗi · 0 cảnh báo**.
   - Ảnh bìa 9:16 + `post.md` (sửa luôn lỗi lặp `#hashtag` ở TikTok caption).
3. Chấm mù nghiêm khắc (đóng vai `harsh-viewer`, soi từng frame `hook.jpg` + tờ 2fps toàn bộ 56 s + từng ảnh cận của 5 điểm chủ kênh từng chê!). Nếu bất kỳ cảnh nào chưa đạt → sửa và dựng r2 cho đến khi **tổng thể ≥ 8.0 / 10 (SHIP)**, **0 thẻ UI trống**, **0 lỗi vật lý**, **0 lỗi cắt chữ**.

---

## 4. Điểm kiểm soát gửi chủ kênh duyệt

- **Cổng duyệt 0 (hiện tại):** Chủ kênh đọc Master Prompt này (`docs/ROUND29_STORY_MASTER_PROMPT.md`) và xác nhận (hoặc yêu cầu điều chỉnh kịch bản/cảnh nào trước khi làm).
- **Cổng duyệt 1 (sau WP-1 + WP-2):** Gửi 2 ảnh kỹ thuật cận cảnh (`bulb-explode-check.jpg` và `bulb-heat-snap.jpg`) chứng minh đã sửa dứt điểm lỗi Hình 2 và Hình 4 ở tầng engine.
- **Cổng duyệt 2 (sau WP-4 + WP-5):** Gửi trọn bộ video 55–58 s hoàn chỉnh (`final.mp4`, `cover-9x16.jpg`, `post.md`, `captions.srt`, tờ tiếp xúc + phiếu chấm mù r1 → r2).
