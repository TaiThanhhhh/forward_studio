# VISUAL BIBLE — forward. · Measured Cinema (vòng 25)

> Kênh khác minh hoạ. forward. **đo**, và cho người xem **nhìn thấy** điều gì đúng, điều gì sai, điều gì chưa ai chắc.
> Áp cho MỌI engine (3D three.js · 2D html · 2.5D · board · manim) — mỗi look giữ bút vẽ và bảng màu riêng, chỉ ngữ pháp
> là chung. Chủ kênh chốt bộ dấu hiệu ngày 02/12/2026. Phác thảo bằng hình + nguồn: https://claude.ai/artifact/22aS66Uvx3CykiufbpeXRF
> Luật đánh ⚙ được kiểm tự động (`vidlib/cinema_lint.py`, chạy trong `linter.lint`; style có `"direction": "measured_cinema"`
> → lỗi chặn, style cũ → cảnh báo).

## 1. Dấu hiệu nhận diện — nhóm A (mỗi video ≥ 4)

| Mã | Tên | Trên màn hình | Luật dựng | Cơ sở |
|---|---|---|---|---|
| A1 | Truth Material | Đặc, có khối = đã kiểm chứng · kính ma sáng mép = lầm tưởng/giả định · nét đứt nhấp nháy = tranh cãi. Lầm tưởng biến hình thành sự thật trước mắt. | ⚙ lầm tưởng hiện **một lần**, mờ, ngắn, không ở khung đầu/bìa · không dấu X, không chữ "MYTH" | Fazio 2015 (lặp lại làm câu sai nghe đúng) · Debunking Handbook 2020 |
| A2 | Uncertainty, visible | Claim tranh cãi → chùm bản ma trải đúng khoảng ước lượng (`band` + vật ma) | Độ rộng lấy từ nguồn · ⚙ ~1 chữ rào đón / 3 câu | van der Bles 2020 · Kay 2016 · Fernandes 2018 · Hullman 2015 |
| A3 | Marey Trails | Chuỗi bóng mờ cách đều thời gian; khoảng cách = vận tốc | ⚙ ≤ 8 bóng, bước đều; không dùng cho chuyển động đều | Tversky 2002 (gián tiếp) |
| A4 | True Scale | Thước vạch đúng tỉ lệ, thanh tỉ lệ đổi theo zoom + **một** phép so sánh đời thường. Kỹ thuật kèm: World → Graph (vật thật nắn thành đồ thị) | Mỗi số chính có thước + so sánh có nguồn | Barrio 2016 · Riederer 2018 · Fyfe 2014 |
| A5 | Labels live on things | Chữ sát vật, hiện đúng lúc lời đọc nhắc, đi theo vật. Không tiêu đề đầu khung, không băng dính headline | ⚙ ≤ 4 từ, có neo · ⚙ không `sign`/`text` trôi nổi (biển gắn tường thật ghi `diegetic: true`) | Ginns 2006 (phân tích gộp 50 nghiên cứu) |
| A6 | Prediction Fork | Thời gian dừng trước kết quả; hai tương lai A/B dạng ma; thực tế chọn một | 1 lần/video, trong 5 s đầu, dừng ~1 s, không "WAIT FOR IT" | Brod 2018 · Gruber 2014 |
| A7 | Controlled Twin | Cùng cảnh, cùng đồng hồ, khác đúng một biến; đường nối sáng quét qua ("air ON \| air OFF") | ⚙ đúng một biến · ≤ 2 lần · không "VS", không hai nền màu | Alfieri 2013 (gộp 57 thí nghiệm) · Gentner 2003 · Schwartz & Bransford 1998 · Chen & Klahr 1999 |

Đã xét, không dùng: The Probe (vật đo thương hiệu — chủ kênh bỏ), Data you can hear (sonification — để vòng sau).

## 2. Tay nghề — nhóm B (chuẩn tối thiểu cho mọi video)

B1 một cú máy, cắt chỉ trên chuyển động · B2 cửa/cổng = ranh giới ý (⚙ đi xuyên chỉ ở điểm đổi ý) · B3 Time Scalpel
≤ 2 (⚙) · B4 hook có vật lao về ống kính trong 1 s đầu · B5 có nhân vật, có nhân quả · B6 wow phải là nội dung (không bloom/
rung/hạt trang trí ở 3 s đầu) · B7 đếm bằng lưới biểu tượng ("9 out of 10") · B8 một mạch, không mẩu rời · B9 đêm thật +
khung cuối khớp khung đầu.

## 3. Mẫu cấm (mặc định quen tay của AI — tự soi sau mỗi lần dựng)

Đồ chơi low-poly/CC0 làm vật chính · bảng/thẻ/khung chữ trôi nổi · vật trên khoảng đen vô định (trừ "lab void" có thiết kế
ánh sáng, ≤ 10%) · máy đứng hoặc quay vòng/rung liên tục vô cớ · ma-nơ-canh/mascot thay người · hình 2D phẳng dán lên cảnh
3D (nhân vật 2D chỉ được vào thế giới 3D dưới dạng giấy cắt có độ dày, nhận đèn và đổ bóng theo `config/hybrid_grammar.json`) ·
cận cảnh siêu thực ghê rợn · rơi tịnh tiến đều · bloom chói, nhạc "epic" chung chung · (2D) tiêu đề slide,
băng dính headline, so sánh trái–phải trên nền trống, lia giữa các ô.
- **Ngoại lệ có kiểm soát (PHẦN C4 — `chapter_pill`):** nhãn chương `story_hud` kiểu `{"kind": "chapter", "style": "pill"}` đặt trong Zone A (`y 260–310`, nền đen alpha 0,72, viền 2 px `#9FB4FF` đổi sang `#F2A33A` từ `answer_shot`, tối đa 2–4 từ in hoa, không đè vật chính) là ngoại lệ duy nhất được phép của luật "không tiêu đề đầu khung".

Phát hiện thêm khi dựng vòng 25: mặt cửa hàng phẳng sáng ở gần trông như **bảng trắng** → tầng trệt ban đêm dùng cửa cuốn
đóng, chỉ vài cửa hàng sáng mờ · đèn bám vật đi theo nhân vật xuống đất làm khung cuối tối đen → luôn có đèn tĩnh ở nơi
máy quay về (vòng lặp) · nhãn ánh sáng tràn mép → `side` + offset theo trục màn hình.

## 3.5. Ngữ pháp hybrid (4 lớp cố định — `config/hybrid_grammar.json`)

Mọi video của kênh dùng chung một ngữ pháp 4 lớp (bật qua cờ `hybrid_grammar` + `grade_lock`), không tự đổi chất giấy hay nét bút giữa các video:

| Lớp | Chất liệu | Chứa gì | Luật cố định |
|---|---|---|---|
| **Thế giới** | 3D (`three`) | Nơi chốn đêm, ánh sáng có lý do, vật hero, vật làm số liệu | Lấp đầy khung, luôn có nơi chốn 3 lớp |
| **Nhân vật** | 2D giấy cắt (`card2d`) trong 3D | Người (`rig_human`), con vật (`rig2d`) | `thickness > 0`, `cut_edge: true`, `look: "cutout"`, nhận đèn & đổ bóng thật |
| **Mực** | 2D phẳng trên cùng (`overlay2d`) | Nhãn, mũi tên, vòng khoanh, bộ đếm, phụ đề | Một bút duy nhất (`paletteFromWorld`), luôn neo vào vật 3D bằng `of` |
| **Khoảnh khắc dẹt** | 3D dẹt thành bản vẽ 2D (`post2d` / World → Graph) | Giải thích cơ chế | Một chuyển cảnh cố định (`paper_flatten`), tối đa 2 lần/video |

## 4. Ánh sáng, ống kính, màu (look `cinema`)

- Một nguồn sáng chính có lý do (đèn natri `#ffad5e`, trăng `#9fb4ff`, đèn phòng khám `#e6f3ff`) + đèn phụ bám nhân vật
  (`lights: [{follow}]`, ấm phía trước, lạnh phía sau) để nhân vật đọc được trong đêm. Đèn tĩnh ở mọi nơi máy dừng lâu.
- Ống kính: fov 30–34 (cận/macro) · 38–42 (bám) · 44–50 (toàn). DOF `dof: {of, cinf, switch}` tự lấy nét theo vật.
- Màu: nền đêm xanh đen, hổ phách `#F2A33A` cho con số chính, băng `#E8EEFF` cho chữ thường, đỏ `#FF6B5E` chỉ cho "tắt
  không khí"/nguy hiểm. Chữ ánh sáng font LabelMono (Roboto Mono), 2.6% chiều cao khung.

## 5. Bảng chuyển ngữ engine (tóm tắt — đầy đủ ở docs/ROUND25_PROMPT.md mục 3.3)

| | 3D `three` (stage) | 2D `html` (scene) | board | manim |
|---|---|---|---|---|
| A1 | `truth` → kính ma fresnel | `truth` → mờ, khử màu, sáng; disputed nhấp nháy | mực đặc / bút chì mờ | nét liền / đứt |
| A3 | `marey {n, step}` | `marey {n, step, from}` | dải phim | vệt quỹ đạo |
| A4/A5 | `lightlabel`, `ruler`, `vector`, `readout` | `labels[].of`, `lenses` | phấn, dây đỏ | trục, ký hiệu |
| A7 | `twin {a, b, seam}` (render kéo đôi theo scissor) | `twin {a, b, seam}` (clip theo đường nối) | hai thẻ, dây đỏ chỉ chỗ khác | hai bản sơ đồ |
| B1 | `takes` + `clock` (nhiều shot, một đồng hồ) | spine (một cú máy html) | `board_spine` | camera trên sơ đồ lớn |
| B3 | `time [{u, rate}]` (story clock) | `freeze` | tua chậm/freeze | — |

## 6. Cơ sở (nguồn)

Fazio et al. 2015 (PubMed 26301795) · Debunking Handbook 2020 (open.bu.edu/handle/2144/43031) · van der Bles et al. 2020
PNAS (PMC7149229) · Hullman et al. 2015 PLOS ONE (PMC4646698) · Kay et al. 2016 CHI · Fernandes et al. 2018 CHI · Tversky et
al. 2002 IJHCS · Barrio et al. 2016 CHI · Riederer et al. 2018 CHI · Ginns 2006 (doi 10.1016/j.learninstruc.2006.10.001) ·
Brod et al. 2018 · Gruber et al. 2014 Neuron (PMC4252494) · Alfieri et al. 2013 Educ Psychol · Gentner et al. 2003 J Educ
Psychol · Schwartz & Bransford 1998 · Chen & Klahr 1999 · Fyfe et al. 2014 · Smith & Henderson 2008 (doi
10.16910/jemr.2.2.6) · Radvansky & Zacks (PMC5734104) · Swallow et al. 2009 (PMC2819197) · Franconeri & Simons 2003 ·
Dahlstrom 2014 PNAS (PMC4183170) · Rey 2012 / Harp & Mayer 1998 · Galesic et al. 2009 (PMC2775772) · Borkin et al. 2013.
Phần lớn đọc qua tóm tắt — nói thận trọng, không phóng đại cỡ mẫu/hiệu ứng.
