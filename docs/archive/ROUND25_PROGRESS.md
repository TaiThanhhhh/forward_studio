# Vòng 25 — tiến độ (Measured Cinema)

Chủ kênh giao toàn quyền (02/12/2026, "treo máy"): agent tự quyết hai cổng duyệt, ghi lý do ở `docs/DECISIONS.md` (D-025-*).
Không đăng/hẹn giờ YouTube, không commit trong vòng này.

## WP-0 — bằng chứng "trước" ✅
- `scripts/round25_metrics.py` → `qa/round25/before/metrics.md` + contact sheet 5 video. Video mưa gốc sao lưu ở
  `qa/round25/before/raw/` (video mèo gốc đã bị bước `pack` đè — chỉ còn contact sheet + số đo, xem D-025-7).
- Độ tin: "bảng chữ" dựa OCR, bỏ sót biển 3D font mảnh → ước lượng thấp; "máy di chuyển rõ" tính cả cú bay giữa ô html.

## WP-1 — Visual bible + look cinema ✅
- `docs/VISUAL_BIBLE.md` · LOOK3D `cinema` (vật liệu vật lý, env đêm, sương mũ, bloom ngưỡng cao, không nét ink) · style
  `styles/cinema3d-night.json` (`direction: measured_cinema`) · khung thử `qa/round25/test1/`, `qa/round25/cattake/`, `qa/round25/raintake/`.

## WP-2 — Story camera ✅ (3D) · một phần (2D)
- `stage`: `takes`+`clock` (`codeshot.take_shot`, timeline tắt punch-in cho take), `time` (đồng hồ câu chuyện; trình bày theo
  giờ màn hình), camera `follow|orbit|look_at` + đường bám làm mượt, `dof {of, switch}`, `lights` bám vật.
- 2D: spine html sẵn có; chưa chuyển "ô" thành "thế giới 2D liên tục" (để vòng sau).

## WP-3 — World kit 3D ✅
- `apartment_night` (mặt tiền 20 tầng, cửa sổ interior mapping, ban công, cục nóng, cửa cuốn, phòng khám 3D sau kính, phố
  ướt, đèn natri + nón sáng, cây, thành phố xa, trăng, nhà đối diện) · `rain_street` (mưa 2 tầng + 8 lớp mây).

## WP-4 — Nhân vật/vật đúng thực tế ✅
- `feline` (thân liền xoắn lệch pha + gập eo = phản xạ lật mình; dáng dù; co chân tiếp đất; lông vỏ) · `raindrop` (hình
  theo đường kính, túi màng mỏng ánh giao thoa, vỡ) · `hand` · `fall` (lực cản giải tích, cue/kick/chớp/bụi tự sinh).

## WP-5 — Diệt bảng trắng + cổng chặn ✅ (storyboard) · một phần (frame)
- `lightlabel` (cỡ cố định trên màn hình, tự lật bên, `readout` số đo sống), `ruler`, `vector` (`drag_of`), `band`, `arc`,
  chất liệu ma (`truth`), `marey`, `twin`. Luật ⚙ trong `vidlib/cinema_lint.py` (chạy trong `linter.lint`).
- QA trên frame: `scripts/round25_metrics.py` (khoảng đen, bảng chữ, tiêu đề slide, máy di chuyển rõ) — chưa nối vào
  `qagate` thành cổng đỏ (để vòng sau, vì OCR bảng chữ còn bỏ sót).

## WP-6 — 2D / 2.5D / board / manim ⚠ một phần
- html `scene`: `truth`, `marey`, `twin` (demo `qa/round25/engines/toast-twin-2d-*.jpg`).
- Chưa làm: world kit 2D theo chủ đề, bỏ tiêu đề slide trong beat html, 2.5D multiplane camera, board/manim, Flow prompt.

## WP-7 — Brief/linter ✅
- Khối MEASURED CINEMA trong brief (`vidlib/brief.py → cinema_help`), luật ⚙ trong linter.

## WP-8 — Thí điểm
- ✅ `cats-survive-higher-falls-better-or-do-they` (một take, 20 tầng, slow-mo + lật mình + Marey, dải bất định, mèo ma giả
  định, phòng khám, mèo "không được đếm", vòng lặp) — QA vàng, 0 đỏ.
- ✅ `why-raindrops-don-t-kill-us` (tay dưới mưa, máy bay ngược 4 km có thước, twin air ON|OFF + số đo sống, vector lực,
  bốn cỡ giọt, giọt lệ ma → đáy dẹt, túi dù, vỡ, vòng lặp) — QA vàng, 0 đỏ.
- ⏳ Thí điểm 2D/2.5D (bánh mì) — chưa làm (xem báo cáo mục 5).
- So sánh: `qa/round25/compare/` (contact sheet trước/sau hai video + video mưa đặt cạnh nhau).

## WP-9 — Đo, tài liệu, báo cáo
- ✅ CHANGELOG 4.5.0 · CLAUDE.md · HUONG_DAN.md · DECISIONS (D-025-1…7) · tests/test_round25.py (14 test) · ruff sạch.
- ✅ kiểm tất định: cùng frame (30, 300, 420 của take mèo) render bằng 1 worker và 3 worker, thứ tự khác nhau → khác biệt
  điểm ảnh = 0 (`qa/round25/det1` vs `det2`).
- ✅ `docs/ROUND25_REPORT.md` · số đo "sau" (`qa/round25/after/`, kèm cảnh báo độ tin) · so sánh `qa/round25/compare/`.
- ✅ toàn bộ test repo: 452 test, 0 lỗi (7 bỏ qua) · ruff sạch. (Đã sửa: `cinema.js` không còn nhập BufferGeometryUtils vì
  node không có import map `three` khi test.)
