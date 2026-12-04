# Vòng 25 — Báo cáo: Measured Cinema

Ngày 02/12/2026 · chạy không người (chủ kênh giao toàn quyền) · nhánh `round-21-23-lean-retention-cast` · **chưa commit, chưa đăng**.

## 1. Kết quả để xem ngay

| Thứ | Ở đâu |
|---|---|
| Video mèo (bản mới) | `projects/cats-survive-higher-falls-better-or-do-they/out/final.mp4` (+ cover, captions, post.md) |
| Video mưa (bản mới) | `projects/why-raindrops-don-t-kill-us/out/final.mp4` (+ cover, captions, post.md) |
| So sánh trước/sau | `qa/round25/compare/cats-before-after.jpg`, `rain-before-after.jpg`, `compare-why-raindrops-don-t-kill-us.mp4` |
| Luật hình của kênh | `docs/VISUAL_BIBLE.md` · phác thảo: https://claude.ai/artifact/22aS66Uvx3CykiufbpeXRF |
| Khung thử từng phần | `qa/round25/test1/`, `qa/round25/cattake/`, `qa/round25/raintake/`, `qa/round25/engines/` (2D) |

Cả hai video qua cổng QA (**vàng, 0 đỏ**) và xuất gọn (4 file). Giọng: Edge TTS như trước (ElevenLabs hết quota).

## 2. Đã làm (theo gói việc)

- **WP-0** — `scripts/round25_metrics.py` + số đo/contact sheet 5 video "trước" (`qa/round25/before/`).
- **WP-1** — `docs/VISUAL_BIBLE.md`; look 3D `cinema` (vật liệu vật lý, env map đêm dựng bằng code, sương mũ, bloom ngưỡng
  cao, grain, không nét ink); style `cinema3d-night` (`direction: measured_cinema`, vào vòng xoay chủ đề rơi/mưa/con vật).
- **WP-2** — máy quay kể chuyện cho `stage`: `takes` + `clock` (nhiều shot, một đồng hồ, nối khít frame), đồng hồ câu chuyện
  `time` (slow-mo, đứng hình máy vẫn chạy; hiện/ẩn theo giờ màn hình), khoá camera `follow | orbit | look_at` + đường bám
  làm mượt, DOF tự lấy nét theo vật, đèn bám vật; timeline không chèn punch-in vào take.
- **WP-3** — bối cảnh đêm thật: `apartment_night` (tháp 20 tầng, cửa sổ có phòng bên trong nhờ interior mapping, ban công,
  cục nóng, cửa cuốn, phòng khám 3D sau kính với biển đèn, phố ướt phản chiếu, đèn natri có nón sáng, cây, thành phố xa,
  trăng) · `rain_street` (mưa hai tầng, 8 lớp mây).
- **WP-4** — `feline`: thân liền một khối, xoắn nửa trước/nửa sau lệch pha + gập eo (phản xạ lật mình), dáng dù, co chân
  tiếp đất, lông vỏ · `raindrop` theo đường kính (cầu → đáy dẹt → túi màng mỏng ánh giao thoa → vỡ) · `hand` · `fall`: rơi
  theo lực cản (v_t² / g · ln cosh), tiếp đất tự sinh âm, rung máy, chớp, bụi.
- **WP-5** — dữ liệu bằng ánh sáng: `lightlabel` (cỡ cố định trên màn hình, tự lật bên khi sắp tràn mép, `readout` = vận tốc
  sống đọc từ mô hình rơi), `ruler`, `vector` (lực cản ∝ v²), `band`, `arc`; chất liệu ma `truth`; `marey`; `twin` (render
  kéo đôi theo scissor + đường nối sáng). Luật ⚙ thành lỗi chặn trong linter (`vidlib/cinema_lint.py`).
- **WP-6 (một phần)** — html `scene` có `truth`, `marey`, `twin`.
- **WP-7** — brief có khối MEASURED CINEMA; adapter kiểm tham chiếu/dạng dữ liệu mới.
- **WP-8** — dựng lại 2 video thí điểm (mục 3).
- **WP-9** — CHANGELOG 4.5.0, CLAUDE.md, HUONG_DAN.md, DECISIONS D-025-1…7, `tests/test_round25.py` (14 test). Toàn bộ
  repo: 452 test qua (7 bỏ qua), ruff sạch.

## 3. Hai video thí điểm

**Mèo** — một take trong một thế giới: hook nhìn từ dưới lên ban công tầng 18, mèo trượt và rơi về phía máy (B4); slow-mo,
vệt Marey cho thấy nửa trước xoay trước rồi nửa sau (A3); cảnh 2D "132 cats" giữ nguyên như chủ kênh duyệt; máy lùi ra thấy
thước tầng (A4) và **dải bất định tầng 13→9** có mèo ma rải đều kèm chữ "studies disagree" (A2), đúng lúc lời đọc nói
"after about seven floors"; quay vòng bên dưới mèo khi gần đứng hình, mèo ma "vets' idea: relax + spread" (A1, B3); tiếp đất
cắt bằng chớp; máy đi dọc phố tới phòng khám thú y có mèo trên bàn khám; lùi ra thấy mèo ma "never reached a vet?" ngoài
vùng sáng (A1/A5); cẩu ngược lên ban công trống, khung cuối khớp khung đầu (B9).

**Mưa** — giọt nước rơi về phía máy, chạm lòng bàn tay dưới đèn natri; máy bay ngược theo đường giọt nước lên chân mây với
thước 0–4 km (A4); **Controlled Twin** "air ON | air OFF" (A7) — bên trái giọt có không khí đạt ~18 mph rồi đều, bên phải
giọt ma trong chân không tăng tốc mãi với vệt Marey và số đo sống; vector trọng lực/lực cản lớn dần tới khi bằng nhau đúng câu
"when the push equals the pull" (A4/A5); bốn cỡ giọt rơi song song với số đo sống "big ~20 mph / drizzle ~2 mph"; đứng hình
quay quanh giọt lệ ma biến thành giọt đáy dẹt (A1, B3); túi dù phồng (màng mỏng ánh giao thoa); vỡ; máy lao về bàn tay, khung
cuối khớp khung đầu.

## 4. Số đo trước/sau và độ tin

Số đo khung hình (`scripts/round25_metrics.py`) **không đáng tin cho cảnh đêm của bản mới**: nó đếm tường đêm tối là
"khoảng đen", đếm chữ ánh sáng cạnh khung cửa sổ là "bảng chữ", và không bắt được máy bám theo vật trên nền tối. Vì vậy bằng
chứng chính là:

- **Trên storyboard (linter, chắc chắn):** bản mới 0 prop `sign`/`text` trôi nổi, 0 shot `set: black`, 100% shot 3D có
  đường máy, 0 vật rơi bằng khoá tuyến tính, 1–2 đoạn đứng hình mỗi video. Bản cũ: video mưa có 6 bảng chữ trôi + 4 vật rơi
  tuyến tính; video mèo có 3 bảng chữ ("7 FLOORS", "VET" dạng cột trắng, "NOT COUNTED").
- **Bằng mắt:** contact sheet trước/sau trong `qa/round25/compare/`.
- Số đo khung hình: xem `qa/round25/before/metrics.md` và `qa/round25/after/metrics.md` (giữ để tham khảo, không dùng làm
  nghiệm thu).

## 5. Chưa đạt / bỏ qua (và vì sao)

- **Thí điểm 2D/2.5D thứ ba (bánh mì)** — chưa làm. Ưu tiên đưa hai video 3D lên chất lượng phát được; 2D mới có tính năng
  (`truth`, `marey`, `twin` trong html `scene`) và một demo ở `qa/round25/engines/`.
- **WP-6 còn lại** — thế giới 2D liên tục thay "ô" của spine, world kit 2D theo chủ đề, bỏ tiêu đề slide trong beat html,
  máy đi xuyên lớp cho 2.5D, board/manim, prompt Flow theo world spec.
- **Ngã ba dự đoán (A6)** — có công cụ (`arc` + `time` + `truth`) nhưng chưa dùng trong hai video (lời đọc hiện tại không có
  câu hỏi đoán trước).
- **QA khung hình thành cổng đỏ** — chưa nối, vì bộ đo còn sai như mục 4.
- **Motion blur sub-frame** — chưa làm (không cần cho nhịp hiện tại; cú máy nhanh vẫn đọc được).
- Kiểm tất định đạt: cùng frame render 1 vs 3 worker, thứ tự khác → khác biệt điểm ảnh = 0.
- **Video mèo gốc** bị bước `pack` đè khi chạy lại (D-025-7); chỉ còn contact sheet + số đo.

## 6. Rủi ro còn lại

- **Giọng Edge TTS** chưa có giấy phép thương mại công khai — nạp lại ElevenLabs và đọc lại trước khi bật kiếm tiền.
- **Hiệu năng**: 0,07–0,24 s/frame/worker (GPU RTX 4070), một video 30 s ≈ 3–4 phút render — trong ngân sách 0,4 s/frame.
- **Mèo** vẫn hơi "đồ chơi" khi cận cảnh (chân là khối thon ghép, lông vỏ đơn giản); ở cỡ điện thoại đọc ổn.
- **Mây** là các lớp mặt phẳng nhiễu, nhìn gần vẫn lộ là lớp.
- Vận tốc cuối của mèo (27 m/s) khiến vật lý không "dừng tăng tốc sau 7 tầng" — video thể hiện claim bằng dải bất định, không
  bằng số đo vận tốc (D-025-6).

## 7. Đề xuất vòng sau

1. Hoàn tất WP-6: thế giới 2D liên tục cho spine html + world kit 2D (bếp, phố, phòng ngủ theo chủ đề) + bỏ tiêu đề slide.
2. Làm thí điểm bánh mì (2D + 2.5D) để chứng minh hướng chạy trên engine 2D, dùng A6 ngã ba dự đoán ở hook.
3. Viết lại bộ đo khung hình: "khoảng đen" theo lưới ô có/không có cấu trúc; "bảng chữ" dựa vào meta chữ của engine thay vì OCR.
4. Mèo v3: chân liền thân (skinning), mặt có lông vỏ, đi bộ/ngồi để dùng ở nhiều chủ đề con vật.
5. Nạp ElevenLabs, đọc lại hai video thí điểm trước khi đăng.
