# Vòng 25 — Prompt cho Claude Opus 5.5 (effort xhigh)
## "Measured Cinema" cho mọi engine (3D · 2D · 2.5D · board · manim): kể chuyện bằng máy quay · một thế giới liền mạch · chuyển động đúng vật lý · dữ liệu viết bằng chất liệu của thế giới

> Prompt này viết cho **Claude Opus 5.5, effort `xhigh`**, chạy trong Claude Code ở repo `forward_studio` (kênh **forward.**).
> Cách chạy: mở phiên mới → chọn Opus 5.5 + effort xhigh → gõ: `Đọc docs/ROUND25_PROMPT.md và làm theo.`
> Agent đọc trọn file, làm tuần tự WP-0 → WP-9, dừng đúng **2 cổng** ở mục 7, còn lại tự chạy tới khi xong.
>
> **Nguyên tắc nền** (giống các vòng trước): nâng cấp ở tầng **engine / brief / linter / QA** để mọi video sau tự hưởng,
> không vá riêng một video · tương thích ngược (dự án cũ chạy lại không lỗi, video đã đăng ≤ 25/11/2026 không dựng lại) ·
> tất định 100% (không `Math.random`, không đồng hồ thật; frame nào cũng là hàm thuần của số frame) · không thêm engine thứ năm.

---

## 0. Vì sao có vòng này (lời chủ kênh, giữ nguyên ý)

Chủ kênh xem 2 video mới làm hôm 30/11–01/12/2026 và trả lại:

1. **`cats-survive-higher-falls-better-or-do-they`** — con mèo "ok rồi", nhưng **cảnh nó rơi không giống thực tế**.
   Muốn khung cảnh 3D **chuyên nghiệp hơn, đúng bối cảnh** (một con mèo rơi từ toà nhà), không dùng lại bối cảnh chung.
   Visual **2D thì ổn**. Visual **3D + motion** cần nâng lên kiểu các video đang viral: **một dạng storytelling, máy quay
   di chuyển kể chuyện**, chứ không phải nhân vật đi lại trong một khung cảnh cố định. Nhiều vật không có nên tool hiện
   **một cái bảng trắng + thông tin → nhìn rất thiếu chuyên nghiệp**, và nhiều thứ không giống thực tế.
2. **`why-raindrops-don-t-kill-us`** — y hệt các lỗi trên.
3. **Bổ sung cùng ngày:** "sẵn tiện update luôn các engine khác để các video **2D, 2.5D** đều đi theo hướng đó". Nghĩa là
   Measured Cinema là **hướng của cả kênh**, không phải một style 3D. Những gì chủ kênh đã khen ở 2D (nét vẽ, người 2D tả
   thực, đạo cụ chi tiết, chart số liệu) **giữ nguyên chất lượng**; cái phải đổi là **ngữ pháp kể chuyện**: từ "các slide
   nối nhau" sang "một cú máy đi trong một thế giới".

Chủ kênh muốn kênh có **một phong cách hiện đại riêng, phải "wow"**, nhưng **không giống** các video viral ngoài kia
(viral nhưng concept chung chung, na ná nhau). Hai video trên là **dự án thí điểm 3D** của vòng 25 (chưa đăng, được dựng
lại); thêm **một dự án thí điểm 2D/2.5D** mới (WP-8) và bản demo ngắn cho board + manim.

---

## 1. Đọc bắt buộc trước khi sửa

`CLAUDE.md` · `HUONG_DAN.md` (phần 3D) · `engines/three/scenes/stage.js` (schema ở đầu file, preset khung máy quanh dòng
~440, `AUTO_ANGLES`) · `engines/three/{main.js,props.js,creatures.js,physics.js,models.js,hybrid.js,cast.js}` ·
`engines/adapter.py` · `vidlib/{codeshot.py,coderender.py,spine.py,motiongate.py,qagate.py,linter.py,brief.py,styles.py,
facts.py,retention.py,policy.py,motionplan.py}` · `prompts/storyboard_brief.md` · `.claude/commands/video.md` ·
`.claude/skills/black-lab-toon/SKILL.md` · `styles/{lowpoly3d-black,toon3d-lab}.json` · `config/assets3d.json` ·
`docs/PERF.md` · `docs/ROUND21_PROMPT.md` + `docs/ROUND23_PLAN.md` (văn phong và cách nghiệm thu của các vòng trước) ·
cả hai dự án: `projects/<slug>/{storyboard.json,script.md,plan.json,work/facts*,out/final.mp4}`.

Cho 2D / 2.5D / board / manim: `engines/html/{core.js,beats.js,backdrops.js,looks.js,rig_human.js,rig2d.js,post2d.js,
__init__.py}` · `engines/three/hybrid.js` (`card2d`, `multiplane`, `overlay2d`) · `engines/board/{scene.py,camera.py,
sprites.py,vintage.py}` · `vidlib/boardplan.py` · `engines/manim/{scenes.py,__init__.py}` · `lib/motion/` (`motion.js` +
`__init__.py`, API song sinh có test đối chiếu) · `vidlib/{partzoom.py,vcam.py,compiler.py,render.py,fx.py}` ·
`scripts/style_compare.py` · `ideas/falling-things-and-terminal-velocity-myths/ideas.json` (8 ý tưởng còn lại của lô
có 2 video thí điểm).

Trí nhớ chủ kênh (đã chốt, áp dụng ở vòng này): mọi vật phải **nhận ra ngay**; người phải trông **như người thật** (không
ma-nơ-canh/mascot); darkmode = **môi trường đêm có chiều sâu**, không phải khoảng đen trống — kể cả 3D; **không khung lặp**
giữa các video; nhịp **chậm hơn, mỗi shot một ý, không chồng chữ**. `studio.py video <slug> --dry-run` **không phải xem
trước** (nó ghi đè `work/`): xem trước bằng `studio.py status <slug>` hoặc `studio.py sb preview <slug> <shot> --u 0.5`.

---

## 2. Chẩn đoán đã làm (bằng chứng từ khung hình `out/final.mp4`)

**3D** — hai video thí điểm.

Tự dựng lại bằng chứng ở WP-0 trước khi tin bảng này.

| # | Lỗi nhìn thấy | Nguyên nhân ở tầng tool |
|---|---|---|
| D1 | Khoảng **một nửa thời lượng** là vật trôi trong **khoảng đen trống** (`set: "black"`): mèo lơ lửng giữa không trung, giọt nước, mây icon, đồng hồ đo đứng một mình. | `stage` chỉ có 10 set chung (`black, lab, track, stadium, diorama, meadow, tabletop, street, gym, bedroom`); ý tưởng không khớp set nào thì LLM rơi về `black`. Không có khái niệm "thế giới của video". |
| D2 | **Bảng trắng viền dày + chữ**: `7 FLOORS`, `VET`, `NOT COUNTED`, `4 KM`, `600+ MPH`, `20 MPH`, `2 MPH`, `4.5 MM`, `NOT A TEARDROP`. Phòng khám thú y = một cái **cột trắng + bảng "VET"**. | Prop `sign`/`text` là đường thoát mặc định khi thiếu vật hoặc cần hiện số. Brief không cấm, linter không bắt, QA không phát hiện. |
| D3 | **Rơi sai vật lý**: mèo rơi ngửa, 4 chân cứng như đồ chơi, tịnh tiến đều; không có phản xạ lật mình; `do: float` cho một con mèo đang rơi; tiếp đất đứng thẳng không gập chân. Giọt mưa rơi thẳng đều, đứng yên cạnh đồng hồ. | Chuyển động = keyframe `at` nội suy; `creature gait: fall` là một dáng tĩnh. Không có mô hình rơi có lực cản, không có chuỗi chuyển động sinh học. Vật lý Rapier có sẵn nhưng brief không dùng. |
| D4 | **Sai dữ kiện ngay trên hình**: video nói "they're not teardrops" nhưng 4 shot đầu vẽ giọt **hình giọt lệ**; "hamburger bun" chỉ là quả cầu bị bóp dẹt; "parachute" là cái đĩa phẳng. | Prop `drop` là icon giọt lệ. Không có hình giọt nước theo đường kính. Không có kiểm "hình có mâu thuẫn với lời đọc". |
| D5 | **Máy quay đứng, nhân vật đi**: mỗi shot là một khung cố định (`low_hero`, `front`, `tracking_low`…) đẩy nhẹ + quay nhẹ; mèo nhỏ xíu đi ngang con phố tĩnh. Các shot nối bằng cắt cứng, mỗi shot một bối cảnh khác. | Khung máy 3D = preset tự canh theo từng shot. "Một cú máy liền" (`vidlib/spine.py`) chỉ có cho html/manim, chưa có cho three.js. Không có ngữ pháp máy quay kể chuyện. |
| D6 | **Trông như đồ chơi**: nhà khối hộp, cây low-poly, người = robot ma-nơ-canh mặt kính xanh, mèo bằng khối đa giác. | Plan tự chọn `lowpoly3d-black` / `toon3d-lab`; kho 479 mô hình CC0 phần lớn là bộ đồ chơi low-poly. Không có look 3D "điện ảnh". |
| D7 | Âm thanh/thời điểm không bám va chạm thật (không có cú chạm đất, không có slow-mo ở khoảnh khắc vật lý chính). | Không có "đồng hồ câu chuyện" tách khỏi "đồng hồ vật lý" để làm speed ramp / freeze. |

**2D / 2.5D** — bằng chứng từ `you-finish-a-long-run-shorter-than-you-started` (look iso) và `why-muscles-grow-in-your-sleep`
(paper-cutout). Hai video này đã đăng/đã hẹn giờ: **chỉ dùng làm bằng chứng, không dựng lại**.

| # | Lỗi nhìn thấy | Nguyên nhân ở tầng tool |
|---|---|---|
| D8 | **Tiêu đề kiểu slide** ở đỉnh khung (`A FEW MM SHORTER`, `1986 STUDY`, `-3.25 MM`, `FLUID SQUEEZED OUT`) hoặc **băng dính headline** (`GROWTH HORMONE PULSE`, `SAME CALORIES`, `55% LESS FAT LOST`): chữ nằm ngoài thế giới, đọc như slide. | Beat có ô tiêu đề cố định; brief khuyến khích mỗi shot một "headline". |
| D9 | **So sánh trái–phải trên nền trống**: 2 bát mì, 2 cụm mỡ, 2 khối cơ, 2 đĩa đệm `BEFORE / AFTER` đặt cạnh nhau giữa khoảng đen — lặp ở nhiều video. | `compare`/`scene` mặc định xếp đối xứng; shot số liệu/"bên trong cơ thể" bỏ `backdrop` → về nền trơn. |
| D10 | **Chuyển shot = lia giữa các ô slide**: khung chuyển tiếp thấy nửa ô này nửa ô kia trên nền đen. Mỗi shot vẫn là một bố cục đóng. | "Một cú máy liền" (`vidlib/spine.py`) nối các **ô** trên một canvas lớn, các ô không có quan hệ không gian; chưa phải đi trong **một thế giới**. |
| D11 | **Máy đứng, người tạo dáng**: người đứng cạnh nhau đổi dáng tại chỗ; kính lúp/zoom bộ phận tốt, phần còn lại là bố cục tĩnh trôi nhẹ. | Camera của beat `scene` là key tay tuỳ chọn; brief/plan không bắt viết camera script. |
| D12 | **Bối cảnh lặp giữa video**: `track`, `bedroom`, `gym` cùng `floor: 0.66` dùng lại nhiều lần. | `backdrops.js` có 8 bối cảnh chung; seed ít ảnh hưởng tới bố cục. |
| D13 | **2.5D gần như bỏ không**: `multiplane`/`card2d`/chiều sâu 2D chỉ là nền thị sai, không có máy đi xuyên lớp. | Không có ngữ pháp máy cho 2.5D; brief không gợi ý khi nào dùng. |

---

## 3. Định hướng sáng tạo: **forward. — Measured Cinema**

**Một câu:** *mỗi video là một cú máy quay ban đêm đi xuyên qua một thế giới thật, và mọi con số trên màn hình là một
phép đo được viết bằng chất liệu của chính thế giới đó* — ánh sáng ở 3D, nét vẽ bám vật ở 2D, phấn/mực/dây đỏ trên bảng,
ký hiệu trong sơ đồ. Đây là **hướng của cả kênh**; mỗi look giữ bút vẽ và bảng màu riêng, chỉ ngữ pháp là chung (mục 3.3).

Kênh là kênh "thí nghiệm" (nhãn True / Disputed / Hypothetical). Thứ các kênh 3D viral không có là **độ đúng**: họ
minh hoạ, còn forward. **đo**. Phong cách riêng phải sinh ra từ chính điểm đó, không phải từ một bộ lọc màu.

### 3.1 Dấu hiệu nhận diện — nhóm A (bản sắc) và nhóm B (tay nghề)

Phác thảo bằng hình + nguồn: trang "forward. Measured Cinema" (https://claude.ai/artifact/22aS66Uvx3CykiufbpeXRF — trang
riêng của chủ kênh; nếu không mở được thì dùng mô tả dưới đây, đủ để làm). Mỗi dấu hiệu có **luật dựng rút từ nghiên cứu**;
luật đánh dấu ⚙ phải thành kiểm tra tự động (linter/QA) ở WP-5/WP-7, không chỉ là lời khuyên.

**Nhóm A — bản sắc.** Kênh khác không làm vì muốn làm phải có số liệu đúng. Mỗi video mới dùng **≥ 4 dấu hiệu nhóm A**.
A1–A7 đều bắt buộc có trong tool (chủ kênh chốt ngày 02/12/2026).

- **A1 · Truth Material (chất liệu sự thật).** Đặc, có khối, đổ bóng = đã kiểm chứng · khung dây/kính ma = lầm tưởng hoặc
  giả định · nét đứt nhấp nháy = đang tranh cãi. Lầm tưởng biến hình thành sự thật trước mắt (giọt lệ ma → giọt đáy dẹt).
  *Cơ sở:* lặp lại làm câu sai nghe đúng hơn, kể cả với người biết đáp án (Fazio 2015); bác bỏ có tác dụng nhưng tin sai rất
  dai — nói sự thật trước, nhắc lầm tưởng một lần kèm cảnh báo, kết bằng sự thật (Debunking Handbook 2020).
  *Luật:* ⚙ prop/actor cờ `myth` xuất hiện **một lần**, ngắn, mờ, không bao giờ trong bìa/thumbnail/khung đầu · sự thật là
  hình đặc và ở lại lâu nhất · không dấu X đỏ, không chữ "MYTH".
- **A2 · Uncertainty, visible (độ bất định hiện hình).** Claim còn tranh cãi → vật tách thành chùm bản mờ trải đúng khoảng
  ước lượng (biểu đồ chấm rời làm bằng chính vật thể: dải tầng 5–9 với nhiều con mèo mờ).
  *Cơ sở:* khoảng số chỉ giảm tin tưởng chút ít, rào đón bằng lời giảm nhiều hơn (van der Bles 2020, PNAS); quantile
  dotplot giúp ước lượng/quyết định tốt hơn mật độ hay chữ (Kay 2016; Fernandes 2018); chiếu lần lượt từng khả năng (HOPs)
  tốt hơn thanh sai số khi so nhiều đại lượng (Hullman 2015).
  *Luật:* độ rộng chùm lấy từ nguồn trong sổ dữ kiện · ⚙ lời đọc tối đa ~1 chữ rào đón (may/might/could/maybe) mỗi 3 câu,
  phần còn lại để hình nói (kịch bản mèo hiện có 6 chữ trong 7 câu).
- **A3 · Marey Trails (vệt chụp liên hoàn).** Chuyển động để lại chuỗi bóng mờ cách đều nhau về thời gian; khoảng cách giữa
  bóng = vận tốc (Marey từng chụp liên hoàn một con mèo rơi — kiểm nguồn trước khi nói trên màn hình).
  *Cơ sở:* người ta hiểu sự kiện theo bước rời; hoạt hình liên tục hay quá nhanh để nắm (Tversky 2002) — gián tiếp.
  *Luật:* ⚙ ≤ 8 bóng, bước thời gian đều · không dùng cho chuyển động đều.
- **A4 · True Scale (thước thật).** Số gắn vào hình học thật: thước có vạch đúng tỉ lệ, thanh tỉ lệ kiểu kính hiển vi đổi
  theo zoom (1 m → 1 cm → 1 mm), cộng **một** phép so sánh đời thường. Khác khung HUD neon trôi nổi (mẫu đại trà).
  Kỹ thuật kèm theo: **World → Graph** — vật thật nắn dần thành dạng lý tưởng rồi thành đồ thị trong một mạch (vệt rơi
  của mèo thành đường v(t), lưới cửa sổ thành lưới chấm); đi từ cụ thể tới trừu tượng có tổng quan hệ thống ủng hộ
  (Fyfe, McNeil, Son & Goldstone 2014).
  *Cơ sở:* câu so sánh giúp nhớ số, ước lượng và phát hiện số sai (Barrio 2016, > 3.200 người), hiệu quả còn sau 6 tuần
  (Riederer 2018).
  *Luật:* ⚙ mỗi con số chính có thước + so sánh, cả hai có nguồn · vạch thước khớp tỉ lệ thật của cảnh.
- **A5 · Labels live on things (nhãn bám vật).** Không tiêu đề đầu khung, không băng dính headline; chữ sát vật, hiện đúng lúc
  lời đọc nhắc, đi theo vật. Mọi engine.
  *Cơ sở:* phân tích gộp 50 nghiên cứu — đặt thông tin liên quan gần nhau về chỗ và thời điểm giúp hiểu tốt hơn (Ginns 2006).
  *Luật:* ⚙ nhãn ≤ 4 từ, có neo (`of`), bắt đầu 0–3 frame trước từ khoá · ⚙ không lặp nguyên văn câu VO (phụ đề đã làm).
- **A6 · Prediction Fork (ngã ba dự đoán).** Thời gian dừng ngay trước kết quả; hai tương lai hiện thành bóng ma A/B; người
  xem tự chọn; thực tế chọn một (nhánh đúng đặc lại = A1).
  *Cơ sở:* đoán trước rồi mới xem giúp học tốt hơn, phản ứng bất ngờ chỉ có khi đã đoán (Brod 2018); tò mò làm nhớ tốt hơn
  (Gruber 2014).
  *Luật:* ⚙ tối đa 1 lần/video, trong 5 s đầu, dừng ~1 s · không chữ "WAIT FOR IT" · chỉ dùng khi đáp án gây bất ngờ.
- **A7 · Controlled Twin (hai thế giới, một biến số).** Cùng một cảnh, cùng đồng hồ, cùng seed, chỉ khác **đúng một**
  biến số; một đường nối sáng quét qua khung hình như gạt công tắc biến đó (không chia đôi khung tĩnh kiểu "VS"). Bên giả
  định dùng chất liệu ma (A1); vệt Marey (A3) hai bên dùng chung bước thời gian để khác biệt hiện ra bằng mắt.
  *Cơ sở:* học bằng so sánh hai trường hợp hiệu quả mức vừa, gộp 57 thí nghiệm (Alfieri, Nokes-Malach & Schunn 2013);
  so hai ví dụ cạnh nhau tốt hơn học riêng từng cái (Gentner, Loewenstein & Thompson 2003); cặp đối chiếu giúp nhận ra
  khác biệt, sau đó lời giải thích mới hiệu quả (Schwartz & Bransford 1998); kiểm soát biến số là chiến lược cốt lõi của
  thí nghiệm, dạy được và nhớ lâu (Chen & Klahr 1999).
  *Luật:* ⚙ khối `twin` khai `vary: {<tham số>: [a, b]}` đúng **một** tham số; engine dựng hai lần cùng seed/đồng hồ/thước,
  chỉ đổi tham số đó · khác biệt hiện ra trước, VO gọi tên nguyên lý ngay sau · ⚙ ≤ 2 lần/video · không chữ "VS", không hai
  nền màu khác nhau. Ví dụ: có/không không khí (giọt mưa, búa–lông vũ) · chân co/duỗi (mèo) · bàn thường/bàn rất cao (bánh
  mì) · ngủ 8.5 h/5.5 h cùng chế độ ăn (đúng thiết kế nghiên cứu).
  *Đã xét, không chọn làm A7:* The Probe (vật đo thương hiệu — chủ kênh bỏ ngày 02/12/2026) · World → Graph → **gộp vào A4**
  · Data you can hear (sonification: nghe được xu hướng nhưng kém hình về độ chính xác, nghiên cứu còn nhỏ — Nees & Walker
  2008) → để vòng sau, có thể thành luật âm thanh nhóm B.

**Nhóm B — tay nghề.** Kênh khác cũng làm được nên không tạo bản sắc, nhưng là chuẩn tối thiểu cho mọi video.

- **B1 · Một cú máy (One Take).** Một thế giới liên tục đúng bối cảnh; máy kể chuyện (theo vật, rơi cùng, cẩu, lùi ra để lộ,
  xuyên cửa); cắt chỉ trên chuyển động hoặc không cắt. *Cơ sở:* cắt đúng luật liên tục, nhất là trên chuyển động, thường
  không bị nhận ra (Smith & Henderson 2008).
- **B2 · Cửa là ranh giới ý.** Máy đi qua cửa/cửa sổ/cổng zoom **đúng lúc đổi ý**, không giữa một ý; vật quan trọng đặt ngay
  ranh giới. *Cơ sở:* bộ nhớ chia theo ranh giới sự kiện (Radvansky & Zacks); vật có mặt ở ranh giới được nhớ tốt hơn
  (Swallow 2009); đánh dấu ranh giới trong phim giúp nhớ. ⚙ `pass_through`/`scale_portal`/`zoom_through` chỉ ở điểm nối
  giữa hai shot khác ý (khác `beat`).
- **B3 · Time Scalpel.** Chậm → đứng → máy quay vòng → chạy tiếp, chỉ ở khoảnh khắc vật lý chính, ⚙ ≤ 2 lần/video.
- **B4 · Hook lao tới.** ⚙ Trong 1 s đầu có vật lao về ống kính hoặc máy lao tới vật (đo từ `camera_track` + quỹ đạo);
  không mở bằng cảnh lùi xa. *Cơ sở:* vật chuyển động/lao tới hút chú ý, vật lùi xa thì không (Franconeri & Simons 2003;
  có tranh luận về nguyên nhân).
- **B5 · Có nhân vật, có nhân quả.** Vật chính là nhân vật có hành trình; mỗi shot là hệ quả của shot trước. *Cơ sở:*
  Dahlstrom 2014 (nhân quả, thời gian, nhân vật).
- **B6 · Wow phải là nội dung.** Hiệu ứng không mang ý thì bỏ, nhất là ở đầu video. *Cơ sở:* phân tích gộp về seductive
  details (Rey 2012; Harp & Mayer 1998 — hại nhất khi đặt sớm). ⚙ không `fx`/bloom/rung trang trí trong 3 s đầu nếu không
  gắn với vật chính.
- **B7 · Đếm bằng hình.** Tỉ lệ nói bằng tần số + lưới biểu tượng ("9 out of 10 cats") — chart 2D chủ kênh đã khen, giữ.
  *Cơ sở:* Galesic 2009.
- **B8 · Một mạch, không mẩu rời.** Một video là một sự kiện liền. *Cơ sở:* gián tiếp, nghiên cứu còn non (npj Science of
  Learning 2025 về video ngắn và trí nhớ sự kiện).
- **B9 · Đêm thật + kết vòng lặp.** Nơi chốn thật lúc đêm, một nguồn sáng chính có lý do, mặt ướt phản chiếu, đen vẫn là đen
  (`black_min`); khung cuối khớp khung đầu. Kinh nghiệm nghề, chưa có nghiên cứu.

Nguồn đầy đủ (link) nằm ở trang phác thảo; chép danh sách vào `docs/VISUAL_BIBLE.md` mục "Cơ sở". Các con số nghiên cứu
(cỡ mẫu, số nghiên cứu) đã được đọc qua tóm tắt — nói thận trọng, không phóng đại.

### 3.2 Lấy gì từ video viral, và từ chối gì

Lấy **ngữ pháp**: hook bằng hình trong 1–2 giây đầu; máy quay động có lý do; cắt trên chuyển động; một khoảnh khắc "wow"
ở giữa; kết vòng lặp. Từ chối **bề ngoài chung chung**. Opus dễ rơi về vài mặc định quen tay — **tránh cụ thể những mẫu sau**:

- Khối low-poly / bộ mô hình đồ chơi CC0 làm **vật chính** (chỉ được làm hậu cảnh xa, đã qua look mới).
- Bảng/thẻ/khung chữ trôi nổi; chữ trong hộp viền trắng; nhãn đặt chính giữa màn hình như slide.
- Vật đặt trên khoảng đen vô định không có nơi chốn (khoảng tối có chủ đích chỉ khi đó là "lab void" có thiết kế ánh
  sáng, tối đa ~10% thời lượng).
- Máy quay đứng / chỉ đẩy chậm + xoay nhẹ quanh vật; hoặc ngược lại: quay vòng, trôi, giật zoom, rung tay **liên tục không
  lý do**.
- Ma-nơ-canh, robot, mascot mắt to thay cho người thật; nhân vật kiểu "Pixar-lite" cận mặt với biểu cảm dán lên.
- Kiểu "nhân vật 2D trong thị trấn 3D vẽ tay + máy lướt" (đang thành mẫu đại trà vì có skill công khai làm sẵn).
- Kiểu cận cảnh siêu thực ghê rợn, góc POV "you" cho mọi chủ đề.
- Rơi tịnh tiến đều, vật "float" khi đáng ra đang rơi, va chạm không có phản lực.
- Bloom chói, phát sáng ngẫu nhiên, sai tỉ lệ, nhạc "epic" chung chung — dấu hiệu "AI slop" mà YouTube đang siết.
- (2D) Tiêu đề slide ở đỉnh khung / băng dính headline cho mỗi shot; bố cục so sánh trái–phải trên nền trống; chuyển cảnh
  bằng lia giữa các ô; mỗi shot một bố cục đóng đặt giữa khung.

Sau lần dựng đầu, tự soi xem mình đã rơi vào mặc định nào khác và bổ sung danh sách này trong `docs/VISUAL_BIBLE.md`.

### 3.3 Một hướng — năm chất liệu (bảng chuyển ngữ cho từng engine)

| Dấu hiệu | 3D `three` | 2D `html` | 2.5D (`multiplane`, `card2d`, chiều sâu 2D của `scene`) | `board` (bảng bằng chứng, phim câm) | `manim` (sơ đồ) |
|---|---|---|---|---|---|
| B1 One Take | `world` + đường máy toàn cục | **thế giới 2D liên tục** (toạ độ thế giới lớn; nơi chốn nối nhau: phố → cửa sổ → trong phòng → trong cơ thể); shot = một trạm trong thế giới; spine bay **trong** thế giới thay vì lia giữa ô | máy truck/dolly **xuyên** các lớp, tiền cảnh lướt qua (khung cửa, lá, mưa), `pass_through` qua lớp | `board_spine` vốn là một cú máy — mỗi lần di chuyển phải có động cơ (theo dây đỏ, theo vật, theo ánh mắt) | một camera chạy trên một sơ đồ lớn; sơ đồ con là vùng của nó |
| B3 Time Scalpel | `time_remap` + `orbit_freeze` | đứng hình + đẩy/nghiêng máy + đổi thị sai lớp (giả xoay) | xoay quanh trục bằng thị sai các lớp | tua nhanh/chậm kiểu máy quay tay, freeze-frame + iris | `time_remap` trên biến thời gian, slow-mo đúng khoảnh khắc |
| A3 Marey Trails | bóng mờ các frame quá khứ | vẽ lại actor ở frame quá khứ, alpha giảm dần | như 2D, mỗi lớp riêng | dải phim liên hoàn (film strip) | vệt quỹ đạo + bản sao mờ |
| A4 + A5 Dữ liệu trong chất liệu thế giới | chữ ánh sáng, thước laser, `trail_graph` | nét vector mảnh bám vật, viết ra theo nét; số đọc trên dụng cụ có trong cảnh; chart vẽ lên tường/sàn/bầu trời của nơi chốn; theo bút của look | nhãn nằm trên lớp có độ sâu, bị lớp trước che | phấn, mực, dây đỏ, nhãn băng dính, con dấu (≤ 2) — đã đúng chất liệu, giữ | trục, ký hiệu, mũi tên của chính sơ đồ |
| A1 Truth Material | đặc / khung dây ma / nét đứt nhấp nháy | tô đặc / chỉ viền mờ / nét đứt nhấp nháy | như 2D, lớp "ma" ở z riêng | mực đặc / bút chì mờ / dấu hỏi phấn (không thêm con dấu) | nét liền / nét đứt / nhấp nháy |
| B9 Night Realism + Loop | `worlds.js` | bối cảnh 2D **theo chủ đề** (world kit 2D, thay 8 backdrop chung) | lớp đêm nhiều tầng, tiền cảnh tối | bảng đen + đèn bàn như cũ | nền tối của style + một đèn nhấn |
| A2 Độ bất định hiện hình | chùm bản ma 3D trải theo khoảng, dải sáng trên bối cảnh | chùm actor viền mờ (chấm rời bằng chính vật), dải tô nhạt | chùm trên lớp riêng | nhiều mảnh giấy ghim chồng lệch, phấn khoanh khoảng | dải tin cậy + các đường mẫu mờ |
| A6 Ngã ba dự đoán | `time_remap` dừng + hai nhánh ma | đứng hình + hai nhánh nét đứt | hai nhánh ở hai lớp z | hai thẻ A/B ghim cạnh nhau, dây đỏ chọn một | hai quỹ đạo nét đứt |
| A7 Controlled Twin | dựng cùng `world` hai lần (cùng seed/đồng hồ), chỉ đổi một tham số, ghép bằng đường nối quét | vẽ `scene` hai lần khác một tham số, cắt theo đường nối | đường nối xuyên mọi lớp | hai thẻ giống hệt, dây đỏ chỉ đúng chỗ khác | hai bản sơ đồ chạy cùng biến thời gian, khác một tham số |
| Chuyển động thật | Rapier / giải tích có lực cản | mô hình giải tích chung trong `lib/motion` (rơi có lực cản, ném xiên, lộn vòng theo mô-men, nảy có hệ số phục hồi) | như 2D | như 2D cho sprite | như 2D |

Quy tắc chung: một **world spec** cấp video (nơi chốn, giờ, nguồn sáng chính: hướng + màu, mốc nhận diện, seed) do mọi
engine đọc → video **trộn engine** vẫn ở cùng một nơi, cùng ánh sáng ở hai bên điểm nối. Chuyển engine giữa chừng bằng
match-cut hình/chuyển động, cổng zoom (`partzoom`), hoặc chiếu frame 2D lên một bề mặt trong thế giới 3D (cửa sổ, màn hình,
sương) nếu khả thi — tự đánh giá và chọn.

---

## 4. Ràng buộc không đổi (và lý do)

- Không Blender / Remotion / HyperFrames / engine thứ năm (`CLAUDE.md`, `docs/STYLE_AUDIT.md`). Mọi thứ trong three.js
  (`engines/three/`) + hậu kỳ Python. Nếu thật sự chạm trần của three.js, ghi vào `docs/DECISIONS.md` và hỏi ở cổng 1.
- Tất định: mô phỏng chạy một lần trong `build`, quỹ đạo lưu theo frame; motion blur (nếu có) bằng gộp sub-frame của chính
  hàm thuần → worker nào cũng ra y hệt; `coderender` RESUME vẫn đúng.
- 1080×1920, 30 fps, vùng an toàn phụ đề (Zone C) giữ trống như cũ.
- Ngân sách render: hiện ~0.03 s/frame (RTX 4070, `docs/PERF.md`). Look mới được phép tới **≤ 0.4 s/frame wall** trên GPU
  (một video 30 s ≈ 6 phút). Đo và ghi vào `docs/PERF.md`.
- Khán giả thấy/nghe = tiếng Anh tự nhiên; giao diện/báo cáo = tiếng Việt. Không tên kênh khác trong bất cứ chữ nào khán
  giả thấy hoặc prompt hình (`seo.brand_blocklist`) — kể cả tên các kênh 3D viral dùng làm tham chiếu.
- Mọi con số/khẳng định mới → `claims` + `sources` (đã mở trang). Không bịa nguồn. Lầm tưởng/giả định phải rào đón trong VO.
- Không tự tải ảnh người thật; bạo lực/thương tích chỉ gợi bằng ánh sáng/bụi/cắt — **không cảnh mèo bị thương**.
- Video đã đăng ≤ 25/11/2026 và 12 video đã hẹn giờ không dựng lại. Không đăng/hẹn giờ YouTube trong vòng này.
- Nét vẽ 2D chủ kênh đã duyệt (`rig_human`, `icons_detail`, 20 look) không được xấu đi: golden 2D hiện có của
  `scripts/visual_regression.py` phải giữ; chỉ cập nhật golden đổi có chủ đích, ghi lý do. Luật board (đỏ `#d0312d` chỉ cho
  ý nghĩa, ≤ 2 con dấu, thời gian đọc) giữ nguyên. Manim vẫn chậm → chỉ cho shot sơ đồ.
- Lint: `python -m ruff check .` · Test: `python -m unittest discover -s tests -t .` · `python scripts/smoke.py` phải xanh
  sau mỗi WP. Snapshot prompt chỉ cập nhật khi thay đổi prompt là chủ ý.

---

## 5. Gói việc

### WP-0 — Bằng chứng "trước" + kiểm kê
- Dựng `qa/round25/before/`: contact sheet mỗi giây của 2 video thí điểm + 3 video 2D gần nhất (chỉ đọc `out/final.mp4`)
  + danh sách lỗi theo mã frame (bám D1–D13, thêm lỗi mới nếu thấy). Đo các chỉ số nền sẽ dùng làm nghiệm thu: % thời lượng
  khoảng đen trống, số frame có bảng chữ, số frame có tiêu đề slide, % thời lượng máy quay đứng/chỉ đẩy nhẹ, số shot đổi
  bối cảnh, số chuyển cảnh kiểu lia giữa ô.
- Kiểm kê tài sản 3D: prop/creature/mô hình nào đạt "cao cấp", cái nào chỉ là đồ chơi → `docs/round25/ASSET_AUDIT.md`.
- **Nghiệm thu:** số liệu nền có file, tái lập bằng một lệnh (`python scripts/round25_metrics.py <slug>` hoặc tương đương,
  dùng lại cho WP-8).

### WP-1 — Visual bible (mọi engine) + look 3D "cinema"
- `docs/VISUAL_BIBLE.md` (tiếng Việt, thuật ngữ tiếng Anh): dấu hiệu nhóm A/B ở mục 3.1 (kèm cơ sở nghiên cứu + luật ⚙), bảng ống kính (24/35/50/85/100 macro tương
  đương), quy tắc ánh sáng (key có lý do + rim + bounce; nhiệt độ màu), bảng màu đêm, quy tắc chữ ánh sáng, Truth Material,
  danh sách mẫu cấm, bảng chuyển ngữ 3.3 chi tiết cho từng engine + chất liệu chữ của từng look 2D (bút sketch → chú thích
  bút chì, `hud` → số đọc của dụng cụ, `sticker` → nhãn dán lên vật thật…), và **6–8 khung tham chiếu tự dựng** cho 3D +
  4–6 cho 2D/2.5D (không dùng ảnh của kênh khác).
- Look mới trong `LOOK3D` (`engines/three/main.js`), ví dụ `cinema`: PBR thật (`MeshPhysicalMaterial`), env map đêm dựng
  bằng code, tone map ACES/AgX, sương theo độ cao + tia sáng thể tích giả (light shaft), mặt ướt phản chiếu, bloom theo
  ngưỡng, DOF vật lý (bokeh theo khẩu độ), grain nhân theo độ sáng (đen vẫn #000), vignette nhẹ, motion blur sub-frame.
- Style mới (một hoặc hai), ví dụ `cinema3d-night` (+ biến thể `cinema3d-macro` nếu cần) trong `styles/*.json` với đủ trường
  vòng 7 (`tags`, `not`, `pacing`, `palette`, `sfx_pack`, `voice_persona`, `thumbnail`…); vào vòng xoay `styles.plan()` cho
  chủ đề vật lý đời thường; `styles --cards` sinh `.md`.
- **Nghiệm thu:** `python scripts/round25_frames.py` (hoặc tương đương) dựng khung tham chiếu ra `qa/round25/styleframes/`.

### WP-2 — Story Camera: ngữ pháp máy quay chung, cài cho three.js trước
- **Tầng chung trước, engine sau:** schema + kiểm (lỗi tiếng Việt) trong `vidlib/storyboard.py`; hàm thuần (đường máy theo
  u, lò xo bám vật, `time_remap`, lấy mẫu Marey, mã Truth Material) trong `lib/motion` — **JS + Python song sinh**, có test
  đối chiếu như các hàm easing hiện có. WP-6 dùng lại nguyên tầng này cho html/board/manim, không viết lại.
- Thế giới cấp video: storyboard có khối `world` (world spec chung của mục 3.3 + phần riêng từng engine, ví dụ
  `world.three`: set + prop dùng chung + đường máy toàn cục); shot chỉ khai **đoạn**
  của đường máy và hành động trong đoạn đó. Mỗi shot vẫn render riêng (song song, RESUME) nhưng dùng cùng thế giới + đồng hồ
  toàn cục → nối frame cuối/đầu khít nhau (giống tinh thần `vidlib/spine.py` của html). `assembly` mới, ví dụ `one_take`.
- Từ vựng chuyển động máy (dữ liệu, không viết JS): `follow` (lò xo giảm chấn tới hạn + nhìn trước), `fall_with`,
  `crane_up/down`, `dolly_in/out`, `truck`, `orbit_freeze` (bullet-time), `rack_focus`, `reveal_pullout`, `pass_through`
  (xuyên cửa sổ/khe), `scale_portal` (macro ↔ micro), `whip` (đảo nhanh có motion blur làm điểm nối). Mỗi chuyển động có
  tham số ống kính, độ cao, ease.
- **Đồng hồ câu chuyện tách khỏi đồng hồ vật lý**: `time_remap` [{u, rate}] cho speed ramp / freeze / chạy tiếp; máy quay
  vẫn chạy khi thời gian đứng (đó là bullet-time).
- Máy quay **có lý do**: linter cảnh báo chuyển động máy không gắn vào hành động/lời đọc; QA chặn máy đứng quá lâu trong
  shot 3D (mở rộng `motiongate`). Engine ghi `camera_track` (vị trí, hướng, tiêu cự theo frame) vào `meta.json`.
- **Nghiệm thu:** clip thử 8–10 s ở `qa/round25/camera_test.mp4` đi qua ≥ 4 loại chuyển động + 1 bullet-time + 1 scale
  portal, nối 2 shot render riêng mà không thấy điểm nối (so sai khác frame nối ≤ mức một frame thường).

### WP-3 — World spec + World Kit 3D: bối cảnh đúng chủ đề, dựng bằng code
- World spec (nơi chốn, giờ, nguồn sáng chính, mốc nhận diện, seed) là dữ liệu **không phụ thuộc engine**; engine nào
  cũng đọc được (WP-6 làm phần 2D/2.5D/board/manim).
- Bộ dựng bối cảnh 3D theo dữ liệu (module mới, ví dụ `engines/three/worlds.js`), mỗi bối cảnh là **nơi chốn thật** có nhiều
  lớp chiều sâu, đủ chi tiết ở mọi khoảng cách máy đi qua:
  - `apartment_night`: mặt tiền chung cư nhiều tầng có số tầng, ban công lan can, cục nóng điều hoà, cửa sổ sáng có nội thất
    mờ phía trong, mái hiên, cây, vỉa hè và mặt đường ướt phản chiếu, xe đỗ, đèn đường natri, thành phố xa thành bokeh.
  - `storm_column`: chân mây nhiều lớp thể tích giả, màn mưa theo độ cao, chớp xa, các tầng khí quyển, xuống tới phố đêm.
  - `vet_clinic`: mặt tiền phòng khám có biển đèn thật gắn tường (biển hiệu **thuộc bối cảnh** thì hợp lệ), bên trong có
    bàn khám, đèn khám.
  - Một "lab void" có thiết kế ánh sáng cho cảnh cần tách nền.
- Mô hình CC0 trong `config/assets3d.json` chỉ dùng làm hậu cảnh, qua look mới. Tham số hoá theo seed để video sau không
  ra cùng một khung (giữ luật chống khung lặp của `vidlib/policy.py`).
- **Nghiệm thu:** mỗi bối cảnh có contact sheet 6 góc máy (rộng / trung / cận / macro / từ trên / từ dưới) không lộ mép,
  không lộ khoảng trống vô lý.

### WP-4 — Nhân vật & vật chính đúng thực tế
- **Mèo 3D v2** (`engines/three/creatures.js` hoặc module riêng): tỉ lệ mèo nhà thật (thân, đuôi dài, tai, đệm chân), cột
  sống khớp nối đủ để **xoắn**, lông bằng shell texturing (tất định), mắt phản quang. Chuỗi **phản xạ lật mình** dựng từ cơ
  sinh học có nguồn (đọc tối thiểu: Wikipedia "Cat righting reflex" + "Falling cat problem", mô hình Kane & Scher 1969,
  ảnh liên hoàn của Marey 1894): nửa trước và nửa sau xoay lệch pha, chân trước thu – chân sau duỗi rồi đảo, đuôi phụ hoạ;
  sau khi đạt tốc độ ổn định thì **duỗi chân ngang kiểu dù**; trước chạm đất **co chân hấp thụ lực**. Ghi các pha + nguồn
  vào sổ dữ kiện; điều gì chưa chắc thì video rào đón.
- **Quỹ đạo rơi thật**: rơi có lực cản (giải tích `v = v_t·tanh(g·t/v_t)` hoặc Rapier `drag`), `v_t` theo nguồn (mèo duỗi
  chân ≈ 97 km/h theo tài liệu thú y — kiểm lại). Linter **chặn** vật rơi > 1 m bằng keyframe tuyến tính ở mọi style đã
  theo hướng mới. Các mô hình giải tích (rơi có lực cản, ném xiên, lộn vòng theo mô-men, nảy có hệ số phục hồi) đặt trong
  `lib/motion` để 2D / board / manim dùng chung.
- **Giọt nước v2**: hình theo **đường kính** (nhỏ = cầu; lớn = đáy dẹt "bánh hamburger"; quá ngưỡng ≈ 4.5 mm = phồng thành
  túi "dù" rồi vỡ thành nhiều giọt con), vật liệu nước khúc xạ (`transmission`, IOR 1.333) phản chiếu đèn phố, dao động bề
  mặt nhẹ; vận tốc cuối theo đường kính từ số liệu đo (Gunn & Kinzer 1949 hoặc nguồn NASA GPM đã có trong sổ). Hình giọt lệ
  chỉ được xuất hiện dưới dạng **Truth Material "lầm tưởng"**.
- **Người**: không ma-nơ-canh. Hoặc dựng người 3D tỉ lệ thật đạt chuẩn "nhận ra là người thật" (dáng, quần áo, tóc, tay),
  hoặc **chỉ quay phần dựng được đẹp** (bàn tay hứng mưa, chiếc ô, bóng người sau cửa kính sáng). Quy tắc chọn ghi vào bible.
- **Nghiệm thu:** contact sheet chuỗi lật mình (12 pha), so với mô tả trong nguồn; đồ thị v(t) xuất từ quỹ đạo khớp công
  thức; sheet 5 cỡ giọt nước đúng hình; ảnh cận người/bàn tay.

### WP-5 — Diệt "bảng trắng": lớp dữ liệu ánh sáng + cổng chặn
- Prop mới (tên gợi ý): `lightlabel` (chữ sáng mảnh bám vật, đường dẫn, bị che theo chiều sâu, viết ra bằng nét sáng),
  `ruler` (thước laser theo trục/thẳng đứng dọc toà nhà, vạch có số), `trail_graph` (quỹ đạo để lại đồ thị), `readout` (số
  đọc chiếu lên bề mặt/sương), `ghost` (Truth Material cho lầm tưởng/giả định), `marey` (vệt liên hoàn cho mọi prop/creature).
  Chữ đi qua cùng hệ thống OCR/khung chữ đang có để QA đọc được.
- `sign`/`text` trôi nổi (và tiêu đề slide ở 2D) bị **linter chặn** ở mọi style đã theo hướng mới (vẫn chạy cho dự án cũ). Biển hiệu là một phần của bối cảnh
  (gắn tường, có đèn) thì được, khai bằng cờ rõ ràng.
- Thiếu vật ⇒ **không bao giờ** dựng bảng thay thế: engine/linter báo lỗi tiếng Việt nêu tên vật thiếu và cách thêm
  (dựng thủ tục, mô hình CC0, hoặc SVG ép khối). Đường lui im lặng nào hiện có thì gỡ.
- QA mới (Python + OpenCV, vào `qagate` với mức đỏ/vàng). Chạy trên frame nên áp cho **mọi engine**: **placeholder
  detector** (hình chữ nhật sáng, phẳng, có chữ OCR bên trong) · **slide-heading detector** (khối chữ ở dải trên khung đứng
  yên suốt shot, không bám vật nào) · **void ratio** (tỉ lệ khung gần như toàn đen không có bối cảnh) · **camera-driven
  ratio** (từ `camera_track`; engine nào cũng ghi vào `meta.json`) · **contradiction check** đơn giản: prop/actor gắn cờ
  "lầm tưởng" không được hiện như sự thật. Đỏ ở style đã theo hướng mới, vàng ở style cũ.
- **Luật ⚙ của mục 3.1 thành kiểm tra tự động** (linter trên storyboard + QA trên frame/meta): lầm tưởng chỉ một lần và
  không có trong bìa/thumbnail/khung đầu (A1) · đếm chữ rào đón trong VO (A2) · số chính có thước + so sánh có nguồn (A4) ·
  nhãn ≤ 4 từ, có neo, đúng thời điểm, không lặp nguyên văn VO (A5) · ngã ba ≤ 1 lần trong 5 s đầu (A6) · twin đúng một tham số khác, cùng seed/đồng hồ, ≤ 2 lần (A7) · Marey ≤ 8 bóng
  bước đều (A3) · Time Scalpel ≤ 2 (B3) · cổng/xuyên cửa chỉ ở ranh giới ý (B2) · hook lao tới trong 1 s đầu (B4) · không
  hiệu ứng trang trí trong 3 s đầu (B6). Mỗi luật có test; báo lỗi tiếng Việt nói rõ sửa gì.
- **Nghiệm thu:** chạy QA mới trên các video "trước" → bắt được D1/D2/D5 (3D) và D8/D9/D10 (2D); trên video mới → xanh.

### WP-6 — Measured Cinema cho 2D, 2.5D, board, manim (+ Flow)
Cài bảng 3.3 vào từng engine bằng tầng chung của WP-2/WP-4 — không viết lại logic máy/thời gian/vật lý trong từng engine.
- **html (2D):**
  - **Thế giới 2D liên tục** theo world spec: nơi chốn đặt trong toạ độ thế giới, beat là "trạm" vẽ **trong** nơi đó.
    `vidlib/spine.py` bay giữa các trạm trong thế giới (hết cảnh ô trên nền đen); giữ ngữ pháp bay hiện có (`portal`,
    `CALM`, kiểu bay theo look ∩ dạng kịch bản) nhưng điểm đến là vị trí thật.
  - World kit 2D theo chủ đề (`backdrops.js` hoặc module mới): tối thiểu các nơi của 3 dự án thí điểm (mặt tiền chung cư
    đêm, cột mưa → phố, bếp đêm) + làm lại các nơi kênh hay dùng (gym, phòng ngủ, đường chạy) với seed đổi bố cục thật.
  - Từ vựng máy + `time_remap` + Marey + Truth Material cho `scene` và các beat còn lại; giữ `freeze`, `lenses`, zoom bộ phận.
  - Bỏ tiêu đề slide/băng dính headline: nhãn bám vật hoặc số đọc trên dụng cụ có trong cảnh. `compare` có bố cục kể chuyện
    (cùng một nơi trước → sau theo thời gian, hoặc hai làn trong cùng không gian) thay cho trái–phải trên nền trống.
    `title`/`outro` vẫn được là typographic nhưng chữ nằm trong thế giới (trên tường, sương, mặt đường…).
  - Chart số liệu (chủ kênh khen) giữ nét vẽ nhưng sống trong nơi chốn (lưới cửa sổ thành lưới chấm, vệt quỹ đạo thành đồ thị…).
- **2.5D:** ngữ pháp máy cho `multiplane`/`card2d` (three) và chiều sâu 2D của `scene`: dolly xuyên lớp, tiền cảnh lướt qua,
  orbit bằng thị sai cho Time Scalpel. Brief biết khi nào chọn 2.5D (chủ đề đời thường cần cảm giác thủ công, ấm; hoặc làm
  cầu nối giữa đoạn 2D và 3D).
- **board:** `board_spine` có động cơ cho mỗi lần máy đi (theo dây đỏ / vật / chữ đang viết), Marey dạng dải phim, Truth
  Material bằng mực/bút chì, Time Scalpel bằng tua chậm/freeze kiểu phim câm. Luật đỏ + ≤ 2 con dấu giữ.
- **manim:** một camera chạy trên sơ đồ lớn, `time_remap`, vệt quỹ đạo, nét đứt cho giả định; palette từ style như cũ.
- **Flow (clip AI):** `vidlib/compiler.py` viết prompt Flow từ cùng world spec + camera script (nơi, giờ, nguồn sáng, chuyển
  động máy) để clip Flow khớp thế giới; vẫn không để Flow vẽ chữ.
- **Điểm nối khác engine:** QA "seam" so độ sáng/tông màu trung bình và hướng chuyển động hai bên điểm nối; lệch quá ngưỡng → vàng.
- **Ma trận style:** mỗi style trong `styles/*.json` mang được những dấu hiệu A1–A7 nào sau WP-6 → `docs/round25/STYLE_MATRIX.md`.
  Style không mang được ≥ 4 dấu hiệu nhóm A **đề xuất** rút khỏi vòng xoay auto (`special: true`, dự án cũ vẫn chạy) — chủ kênh chốt ở cổng 1.
- **Nghiệm thu:** `qa/round25/engines/` có clip 8–12 s cho mỗi engine (html 2D, 2.5D, board, manim) kể **cùng một khoảnh
  khắc** (giọt mưa đạt vận tốc cuối) theo bảng 3.3, dựng bằng `scripts/style_compare.py` hoặc tương đương; mỗi clip qua QA
  mới (0 bảng trôi, 0 tiêu đề slide, máy có động cơ). Golden 2D cũ không đổi ngoài ý muốn.

### WP-7 — Brief, linter, kế hoạch: dạy LLM viết theo ngữ pháp mới (mọi engine)
- `prompts/storyboard_brief.md` + `vidlib/brief.py`: với mọi style đã theo hướng mới, brief yêu cầu viết **world** (world
  spec), **camera script** (từng đoạn máy đi gắn với câu VO), **realism notes** (vật nào rơi/bay theo mô hình nào, nguồn),
  và chọn Time Scalpel / Marey / Truth Material ở đâu. Khối MOTION MIX cập nhật từ vựng thật của từng engine.
- Trộn engine theo bảng 3.3: chart 2D (chủ kênh khen) vẫn dùng cho số liệu thuần, nhưng nằm trong thế giới hoặc nối bằng
  match-cut/portal có lý do, không cắt khô.
- `vidlib/styles.py`: chủ đề rơi/bay/va chạm/thời tiết/động vật ưu tiên style cinema 3D; `plan()` chọn cả hỗn hợp engine;
  `motionplan` chống lặp chuyển động máy, world và bố cục giữa các video. `HUONG_DAN.md` + `CLAUDE.md` (mục đường dựng +
  bản đồ code) cập nhật.
- **Nghiệm thu:** hai storyboard sinh mới từ brief (một 3D, một 2D/2.5D; ý tưởng thử, không phải dự án thí điểm) đi qua
  linter không lỗi và mỗi cái dùng ≥ 4 dấu hiệu nhóm A.

### WP-8 — Dựng 3 video thí điểm
- **2 video 3D:** giữ kịch bản và các claim hiện có (chủ kênh không phàn nàn phần lời); được sửa tối đa 2 câu mỗi video nếu hình mới cần, mọi
  dữ kiện mới qua sổ dữ kiện. Đổi lời ⇒ đọc lại giọng; giữ giọng đã chọn trong `plan.json`.
- Kịch bản máy quay gợi ý ở mục 6 — là điểm xuất phát, được làm tốt hơn.
- Chạy pipeline thật (`studio.py video <slug> --from storyboard` hoặc stage phù hợp), không `--dry-run`.
- **Thí điểm 2D/2.5D (mới):** `python studio.py ideas falling-things-and-terminal-velocity-myths --pick 4` (gợi ý *Why Toast
  Lands Butter-Side Down*, nhãn True; được chọn ý khác trong lô nếu hợp hơn, nói lý do) → pipeline `/video` với một style 2D
  đã theo hướng mới, có ít nhất một đoạn 2.5D. Dữ kiện tra mới, có nguồn; số trong mục 6 chỉ là gợi ý cần kiểm.
- **Nghiệm thu:** 3 `out/final.mp4` mới qua cổng QA; `qa/round25/compare-<slug>.mp4` (trước | sau, cạnh nhau, cùng mốc VO)
  cho 2 video 3D; video 2D/2.5D có contact sheet + chỉ số so với 3 video 2D "trước" của WP-0.

### WP-9 — Đo, tài liệu, báo cáo
- Chạy lại chỉ số WP-0 cho bản mới, ghi bảng trước/sau. `docs/PERF.md` thêm số đo look cinema. `docs/CHANGELOG.md`
  (4.5.0 · Vòng 25), `docs/DECISIONS.md`, `HUONG_DAN.md`, `CLAUDE.md` (gọn, đúng kiểu các mục hiện có).
- Test mới cho: dữ liệu `world`/`time_remap`/camera moves (Python validate), hàm mới của `lib/motion` (đối chiếu JS ↔ Python),
  tính tất định (render cùng frame 2 lần ở 2 worker → giống hệt, cho three + html), linter chặn `sign` trôi + rơi tuyến tính
  + tiêu đề slide, QA placeholder/slide-heading/void/seam. `visual_regression.py --update` chỉ cho
  golden 3D mới, có ghi lý do.
- `docs/ROUND25_REPORT.md` (tiếng Việt) theo mục 8.

---

## 6. Kịch bản máy quay gợi ý cho 3 video thí điểm

Thời điểm bám VO hiện có (dịch lại theo timeline thật). Chữ trên màn hình bằng tiếng Anh, viết bằng ánh sáng.

### `cats-survive-higher-falls-better-or-do-they` (~27 s, narrative `mystery`)
1. **Hook (C01)** — Đêm, ban công tầng cao, lan can ướt dưới đèn natri. Máy macro ở đệm chân mèo trượt khỏi lan can →
   `whip` xuống → `fall_with`: máy rơi cùng con mèo, mặt tiền chung cư trôi lên phía sau, số tầng sơn trên tường lướt qua.
   *"Cats that survive higher falls may actually get hurt less."*
2. **Số liệu (C02, 2D html giữ nguyên tinh thần)** — nối bằng match-cut: các ô cửa sổ sáng của mặt tiền thu nhỏ thành lưới
   132 chấm → chart 2D. (Hoặc làm chart ngay trên mặt tiền bằng cửa sổ sáng nếu đẹp hơn — tự quyết.)
3. **Time Scalpel (C03)** — quay lại thế giới 3D đang rơi: thời gian chậm → đứng; máy `orbit_freeze` 180° quanh con mèo;
   **Marey trails** hiện chuỗi lật mình; `ruler` laser dọc mặt tiền đếm tầng, `trail_graph` v(t) phẳng dần sau khoảng tầng 7.
   *"After about seven floors, a falling cat may stop speeding up."*
4. **Dù lông (C04)** — thời gian chạy lại; máy chui xuống dưới nhìn ngược lên: mèo duỗi chân ngang thành dáng dù, bóng đen
   trên nền trăng, vệt gió. Đây là **giả thuyết** của bác sĩ thú y → nhãn sáng có nét "disputed".
   *"Vets think it might then relax and spread out like a furry parachute."*
5. **Bước ngoặt (C05)** — gần chạm đất: cắt trên chuyển động bằng chớp sáng/bụi (không cảnh thương tích) → máy `crane_up`
   rồi `truck` dọc con phố đêm tới phòng khám thú y sáng đèn; `pass_through` qua cửa kính: bên trong vài con mèo trên bàn khám.
   *"But here's the catch: who brings a cat to the vet after a fall?"*
6. **Thiên lệch sống sót (C06)** — `reveal_pullout` ra phố: ngoài vùng sáng của phòng khám là những con mèo **Truth Material
   "ma"** không bao giờ tới được cửa; bộ đếm sáng ở cửa chỉ đếm con đi vào.
   *"Critics think the cats that died may never have reached a vet, so the data missed them."*
7. **Kết vòng lặp (C07)** — `crane_up` dọc mặt tiền trở lại ban công, lan can trống, giọt nước nhỏ trên lan can — khớp
   khung đầu. *"So higher may not be safer. It may just hide the worst falls."*

### `why-raindrops-don-t-kill-us` (~31 s, narrative `journey`)
1. **Hook (C01)** — Macro: một giọt mưa chạm lòng bàn tay dưới đèn đường, vương miện nước nở chậm. Máy **lùi ngược quỹ đạo**:
   bay vọt lên theo đường giọt nước đã rơi, xuyên màn mưa, qua các tầng sương, tới chân mây; thước laser độ cao đếm tới 4 km.
   *"A raindrop can fall four kilometers to reach you, and you barely feel it."*
2. **Giả định chân không (C02)** — ở chân mây: một giọt **"ma" khung dây** (giả định, không có không khí) tăng tốc lao xuống để
   lại vệt đỏ; giọt thật bên cạnh — dựng thành **A7 Controlled Twin** (đường nối quét "air ON | air OFF", cùng bước
   thời gian). *"With no air, it would hit at over six hundred miles an hour. So why don't raindrops kill us?"*
3. **Cân bằng lực (C03)** — `fall_with` cạnh giọt thật: dòng khí uốn quanh giọt, hai vector sáng (trọng lực, lực cản) dài ra
   tới khi bằng nhau; `trail_graph` v(t) phẳng lại. *"Air pushes back harder… the speed stops climbing."*
4. **So cỡ (C04)** — `reveal_pullout` thấy cả cột giọt nhiều cỡ thật rơi song song với tốc độ khác nhau, vạch tốc độ sáng
   cạnh từng giọt. *"…the biggest drops top out around twenty miles an hour. Small ones, about two."*
5. **Time Scalpel (C05)** — thời gian đứng; `orbit_freeze` quanh một giọt lớn: giọt lệ "ma" khung dây **biến hình** thành
   giọt thật đáy dẹt, nước khúc xạ ánh đèn. *"And they're not teardrops. Air flattens the bottom into a hamburger bun."*
6. **Dù nước (C06)** — macro: giọt quá cỡ phồng thành túi "dù" có vành, **Marey trails** ghi chuỗi biến dạng.
   *"Past four and a half millimeters, a big drop stretches out like a parachute."*
7. **Vỡ + vòng lặp (C07)** — túi vỡ thành nhiều giọt con; máy theo một giọt con rơi xuống… chạm đúng lòng bàn tay ở khung đầu.
   *"Then it tears itself apart, long before it's fast enough to hurt."*

### Thí điểm 2D/2.5D — gợi ý *Why Toast Lands Butter-Side Down* (~30 s, html 2D + một đoạn 2.5D)
Lời đọc do pipeline viết; dữ kiện phải tra (điểm xuất phát: bài của Robert Matthews về bánh mì lộn vòng, *European Journal of
Physics*, 1995 — kiểm lại chiều cao bàn, số vòng quay, mọi con số trước khi dùng).
1. **Hook** — bếp lúc đêm, chỉ ánh tủ lạnh hắt ra. Macro sát sàn: lát bánh nằm úp mặt bơ. Máy **tua ngược** theo vệt Marey
   của cú lộn: bánh bay ngược lên mép bàn (2.5D: chân ghế, quai cốc ở lớp tiền cảnh lướt qua).
2. **Time Scalpel** — bánh chìa quá mép bàn, đứng hình; máy nghiêng quanh điểm tựa, nét vẽ cung quay + điểm tựa hiện ra theo
   nét; thước đo chiều cao vẽ dọc chân bàn (dữ liệu trong chất liệu thế giới, không tiêu đề).
3. **Cú lộn thật** — thời gian chạy lại; vệt Marey cho thấy chưa kịp quay đủ một vòng thì chạm sàn.
4. **Giả định (Truth Material "ma")** — một chiếc bàn cao gấp nhiều lần dựng bằng nét viền mờ; bánh "ma" kịp lật lại và đáp
   mặt khô — dựng thành **A7 Controlled Twin** (bàn thường | bàn rất cao). Rào đón trong lời đọc vì là tính toán giả định.
5. **Kết vòng lặp** — máy hạ xuống sàn, về đúng khung macro đầu tiên.

---

## 7. Cách làm việc, cổng dừng, cập nhật tiến độ

- Giữ checklist trong `docs/ROUND25_PROGRESS.md` (WP, việc con, trạng thái, bằng chứng) và cập nhật sau mỗi việc — để
  công việc sống sót qua nén ngữ cảnh. Cuối mỗi WP: test + lint + smoke + **render thật** phần vừa làm và tự xem ảnh.
- Tự xem kết quả bằng mắt (đọc ảnh contact sheet) trước khi tuyên bố đạt; so với visual bible và danh sách mẫu cấm.
- Thấy cách tốt hơn gợi ý trong prompt mà vẫn đạt nghiệm thu → làm, ghi lý do vào `docs/DECISIONS.md`.
- Dùng subagent chỉ cho việc độc lập chạy song song được (ví dụ tra nguồn vật lý, viết bộ QA detector); việc lõi engine
  tự làm để giữ nhất quán.
- **Chỉ dừng ở 2 cổng**, còn lại tự chạy tiếp, không dừng để "báo cáo giữa chừng" hay hỏi những quyết định không chặn việc:
  - **Cổng 1 — Look & camera (sau WP-1 + phần đầu WP-2/WP-3/WP-4/WP-6):** gửi chủ kênh `qa/round25/styleframes/` (≥ 6 khung
    cho mỗi video 3D + ≥ 4 khung 2D/2.5D cho thí điểm thứ ba, đúng kịch bản mục 6) + `qa/round25/camera_test.mp4` + một
    clip thử 2D/2.5D + bản nháp ma trận style (style nào đề xuất rút khỏi vòng xoay) + 3 dòng tóm tắt hướng look. Chờ duyệt
    trước khi dựng hàng loạt.
  - **Cổng 2 — Bản cuối (sau WP-8):** gửi 3 `final.mp4` + video so sánh + clip từng engine (`qa/round25/engines/`) + bảng
    chỉ số trước/sau. Không đăng YouTube.
- Nói ngắn gọn khi làm: đang làm gì, vừa thấy gì. Báo cáo bằng tiếng Việt.

---

## 8. Định nghĩa "xong" + báo cáo

Xong khi tất cả đúng:
- Ba video thí điểm qua cổng QA (không cờ `--accept-qa`), và theo `scripts/round25_metrics.py`:
  frame có bảng chữ trôi = **0** · frame có tiêu đề slide = **0** · khoảng đen trống ≤ **10%** thời lượng (trừ "lab void"
  có chủ đích) · ≥ **70%** thời lượng là máy quay động có lý do (theo `camera_track`, mọi engine) · 0 chuyển cảnh kiểu lia
  giữa ô · mỗi video ≥ **4** dấu hiệu nhóm A + đạt mọi luật ⚙ của nhóm B · không hình nào mâu thuẫn lời đọc (giọt lệ chỉ ở dạng "ma") · cú
  chạm/tiếp đất lệch từ khoá VO ≤ 3 frame.
- Rơi/bay của vật chính dùng mô hình vật lý (Rapier hoặc giải tích có lực cản trong `lib/motion`), có đồ thị kiểm.
- Clip từng engine ở `qa/round25/engines/` (html 2D, 2.5D, board, manim) qua QA mới; ma trận style xong và chủ kênh đã chốt.
- Đạt mọi luật ⚙ ở mục 3.1 (kiểm tự động), không rơi vào mẫu nào ở mục 3.2 (tự kiểm bằng contact sheet, liệt kê trong báo cáo).
- Render ≤ 0.4 s/frame wall; tất định (test 2 worker giống hệt); dự án cũ + smoke + test + ruff xanh.
- Tài liệu cập nhật: `VISUAL_BIBLE.md`, `HUONG_DAN.md`, `CLAUDE.md`, `CHANGELOG.md`, `PERF.md`, `DECISIONS.md`.

`docs/ROUND25_REPORT.md` gồm: đã làm gì (theo WP), bảng chỉ số trước/sau (3D và 2D), ma trận style đã chốt, đường dẫn
các file để xem, những gì **chưa** đạt
hoặc bỏ qua và vì sao, rủi ro còn lại (hiệu năng, giới hạn three.js, giọng Edge TTS chưa có giấy phép thương mại trước khi
bật kiếm tiền), và 3–5 đề xuất cho vòng sau.
