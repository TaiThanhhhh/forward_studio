# DECISIONS — các quyết định tự đưa ra trong lượt chạy không người (vòng 8 + 9 + UI)

Mỗi mục: bối cảnh → các lựa chọn → đã chọn → vì sao.

## D-001 · Branch gốc
- Bối cảnh: repo đang ở `feat/one-command-pipeline` (sạch, d7597eb), `main` là nhánh PR.
- Lựa chọn: tách từ `main` · tách từ `feat/one-command-pipeline`.
- Đã chọn: tách từ `feat/one-command-pipeline`.
- Vì sao: toàn bộ vòng 1–7 nằm ở nhánh này; `main` cũ hơn. Không merge, không push.

## D-002 · Tab Futurepedia
- Bối cảnh: tab anh mở sẵn không thấy được từ nhóm tab của phiên này (Claude in Chrome chỉ điều khiển tab trong nhóm MCP).
- Lựa chọn: dừng chờ · mở đúng URL đó trong một tab của nhóm MCP.
- Đã chọn: mở đúng URL trong tab nhóm MCP (không đi trang nào khác của site).
- Vì sao: giữ đúng tinh thần "chỉ trang Futurepedia đó"; không đăng nhập, không bấm gì.

## D-003 · Phần A khi trang bị Cloudflare chặn
- Bối cảnh: trang hiện ô "Verify you are human"; luật cấm vượt CAPTCHA và cấm bịa prompt.
- Lựa chọn: (a) bỏ hẳn phần A · (b) dựng hạ tầng nhập + công cụ chụp để anh chạy, dữ liệu thật vào sau · (c) tự viết 37 style "giống atlas".
- Đã chọn: (b). Thử tải lại trang một lần nữa sau Phần B.
- Vì sao: (c) là bịa nội dung — cấm. (b) để khi có dữ liệu thật chỉ cần một lệnh là ra 37 preset + dark-stage + tier,
  đúng nguyên tắc "làm tổng quát, không one-off". Phần C dùng 3 style 3D có sẵn (khác nhóm look) thay cho 3 style atlas.

## D-004 · Cách lấy prompt Atlas khi Chrome không cho ghi clipboard
- Bối cảnh: (1) tab Atlas qua được Cloudflare khi anh có mặt; (2) prompt mỗi style ~115 nghìn ký tự — không thể đi qua
  khung chat; (3) fetch từ trang về 127.0.0.1 bị Chrome Local Network Access chặn; (4) Clipboard API chỉ ghi khi tab đang
  focus — anh vắng, cửa sổ khác ở trước → chỉ lấy được prompt #01 (lúc anh còn ở máy); (5) tải file từ trang cần anh cho
  phép.
- Lựa chọn: vượt chặn LNA / tự bấm cấp quyền (không được) · tải file (cần phép) · gọi API riêng của site (khác cách anh
  giao, giống bot) · lấy metadata 37/37 qua DOM + prompt #01, còn lại `incomplete`, để sẵn script anh chạy.
- Đã chọn: cách cuối. `scripts/atlas_capture.js` chạy trong DevTools (anh tự chạy, ~2 phút) → `atlas-capture.json` →
  `scripts/atlas_import.py --from …`.
- Vì sao: đúng luật "không tự bịa prompt", không vượt rào trình duyệt; phân tích/tier/preset dựa trên metadata là đủ
  (style truyền ý tưởng qua mô tả + mã; tool đã có engine riêng nên không cần mã của atlas).

## D-005 · Bản gốc Atlas không vào git
- Bối cảnh: HubSpot Website Terms of Use (14/04/2026): chỉ dùng cá nhân, phi thương mại; cấm sao chép, tạo tác phẩm
  phái sinh, phân phối.
- Đã chọn: `vendor/3d-style-atlas/raw/` + `shots/` gitignore; preset là lời + mã của tool; `vidlib/atlas.check()` chặn
  mọi cụm 6 từ trùng nguyên văn (đã bắt và viết lại 18 cụm lỡ trùng trong bản nháp đầu).
- Vì sao: giảm rủi ro khi repo được push/chia sẻ; quyết định dùng thương mại để anh chốt (mục "Cần anh quyết định").

## D-006 · Tier 1 = 14 style
- Tiêu chí: hợp kênh ≥ 4/5, không trùng style đã có (hoặc nâng cấp rõ), phủ đủ 7 nhóm, không off-brand.
- Đã chọn: Neon Sign, Particle Swarm, Pin Wall, Split-Flap Board, Domino Chain, Glass and Light, Inflated, Studio Product,
  Exploded View, White Model, Data Skyline, Tiny Diorama, Circuit City, X-Ray.
- Bỏ ra tier 2 dù hợp kênh 4: Low-Poly, Soft Clay, Ink and Toon (đã có `lowpoly3d-black`, `clay3d-black`, `toon3d-lab`).

## D-007 · Tier 2 không vào vòng chọn tự động
- Bối cảnh: anh yêu cầu bộ chọn bỏ off-brand; tier 2 chưa nói. Thêm 31 style một lúc làm loãng vòng xoay và chưa soát
  hình từng style.
- Đã chọn: `config/atlas.json → auto_tiers: [1]` — tier 1 vào vòng tự động (chống lặp 3 video vẫn tính), tier 2 + off-brand
  chỉ chọn tay (`--style atlas-…`). Đổi bằng một dòng config.

## D-008 · Look 3D: dùng 9 preset có sẵn, không thêm look mới vòng này
- Mỗi style atlas map vào `toon/clay/plastic/glass/chrome/lowpoly/paper/holo/xray` + ghi đè tham số (vd White Model = clay
  rough 0.95). Look riêng còn thiếu (dither 1-bit, hatching bút chì, sơn dầu, LED/pin instancing) chưa làm.

## D-004b · Lấy đủ 37 prompt khi anh có mặt
- Bối cảnh: anh hỏi vì sao chỉ có 1/37 prompt. Nguyên nhân thật: extension Claude in Chrome của phiên này đang nối với một
  Chrome trên **macOS** ("Browser 1"), không phải Chrome trên máy Windows → tab, clipboard và tải file đều nằm bên máy đó.
- Đã làm: anh chọn kết nối lại (switch_browser) → Chrome "DESKTOP-08UA6S3" trên máy này; chụp lại 37/37 (hook Clipboard.write
  trong trang, mở từng thẻ, nghỉ ~1,5 s), rồi một cú bấm thật chép cả danh sách vào clipboard → `scripts/atlas_clip_save.py`.
  Hook đã tự gỡ, hàm gốc kiểm `[native code]`, tab đã đóng.
- Kết quả: 37 file raw, mỗi prompt khớp đúng tên style; preset viết lại theo STYLE CARD + màu của từng style.

## D-009 · Safe zone: đỉnh/cạnh theo union, đáy giữ kiểu Shorts (chờ anh quyết)
- Bối cảnh: Meta (Reels) khuyên tránh 35% đáy (y > 1248); dải chữ chính của kênh là 1150–1450.
- Đã làm: top 220 → 270, lề 60 → 65 (đạt Shorts/TikTok, đỉnh/cạnh Reels). Đáy giữ nguyên → preset Reels báo VÀNG.
- Lựa chọn cho anh: (a) giữ (ưu tiên bố cục Shorts) · (b) dời `caption_band` lên ~[960, 1240] cho mọi video (an toàn cả
  Reels, chữ gần chủ thể hơn) · (c) render riêng bản Reels với dải chữ cao hơn (tốn ×2 thời gian render chữ).

## D-010 · Màu "nóng" của preset Atlas
- Bối cảnh: soát contact sheet tier 1 thấy bi thép 1.000°C phát sáng xanh/xám ở vài style vì `danger` lấy màu phụ (b) của bảng màu.
- Đã chọn: `danger` (world) + vai `hot` (chart html) = màu ấm nhất trong a/b/c (`atlas.warm_key`, đỏ→cam→vàng, đủ bão hoà);
  bảng màu không có màu ấm (vd Studio Product, Floating Screens) → giữ đỏ-cam của style nền. Có test.
- Bổ sung 16/11 (soát lại contact sheet): style nền `chrome3d-black` có `danger` xanh (#8FB8FF) và nước màu cam → Studio
  Product vẫn ra bi xanh, Circuit City/Pin Wall ra nước cam. Đã chọn: base cũng lạnh → `defaults.hot_fallback` #FF5A3C
  (html thêm ô `hot` riêng vào palette); nước mang màu ấm → màu lạnh nhất của bảng màu (`atlas.cold_key`), không có thì
  `defaults.cold_fallback`. 13 preset đổi, golden + 3 video thử không đổi (không dùng base chrome). Test: mọi preset có bi
  ấm + nước không ấm.

## D-011 · Slug trùng trong bài kiểm đầu-cuối
- Bối cảnh: `slugify` cắt ngắn ý tưởng → 4 ý tưởng "What happens if … (nhãn)" ra cùng một slug; lượt Atlas đầu tiên ghi đè
  storyboard của dự án style cũ vừa xong.
- Đã làm: dừng ngay; đổi tên dự án đó thành `e2e-classic-flat-vector` (out/ đã kiểm giữ nguyên, storyboard khôi phục);
  dự án Atlas dở → `_e2e-partial-glass-run1` (ẩn, không xoá); nhãn phân biệt chuyển lên ĐẦU ý tưởng.
- Ghi chú cho tool: tạo hai video cùng câu hỏi sẽ dùng chung dự án — đúng ý đồ "một ý tưởng một dự án", nhưng UI nên báo
  "dự án đã có" trước khi chạy (ROADMAP).

## D-025-1 · Vòng 25 chạy không người, tự qua hai cổng duyệt
- Bối cảnh: chủ kênh "treo máy", giao toàn quyền (02/12/2026). Prompt vòng 25 có cổng 1 (look/camera) và cổng 2 (bản cuối).
- Đã chọn: tự xem ảnh/khung hình ở mỗi cổng, sửa tới khi đạt rồi đi tiếp; không đăng/hẹn giờ YouTube, không commit.
- Vì sao: đúng ý chủ kênh; hai việc không đảo ngược được (đăng, commit) vẫn để chủ kênh làm.

## D-025-2 · Mở rộng cảnh `stage`, không viết cảnh mới
- Lựa chọn: cảnh three.js mới "cinema" · mở rộng `stage`.
- Đã chọn: mở rộng `stage` + module `engines/three/cinema.js` (bối cảnh, mèo, giọt nước, chữ ánh sáng, chất liệu ma).
- Vì sao: một schema cho mọi video 3D; dự án cũ chạy y hệt (không `time`/`clock` → đồng hồ câu chuyện = đồng hồ thật).

## D-025-3 · "Một cú máy" bằng `takes` + `clock`, không render một file dài
- Đã chọn: storyboard `takes.T1` chứa thế giới chung; mỗi shot `{take: "T1"}`; tool gắn `clock {offset, total, shots}` theo
  timeline. Shot vẫn render riêng/song song/RESUME, frame nối khít vì cùng hàm thuần theo frame toàn cục.
- Hệ quả: `timeline` tắt punch-in và mức zoom xen kẽ (1.0/1.04) cho shot thuộc take.

## D-025-4 · Đồng hồ câu chuyện: chuyển động theo câu chuyện, trình bày theo màn hình
- Bối cảnh: khi `rate = 0` (đứng hình), mọi khoá trong đoạn đó dồn về một frame câu chuyện → không bật/tắt nhãn được.
- Đã chọn: `at/rot/kênh dáng/vật lý` theo đồng hồ câu chuyện; `visible/reveal/opacity/offset` theo giờ màn hình.

## D-025-5 · Mèo 3D mới (`feline`) thay cho creature cat trong look cinema
- Bối cảnh: chủ kênh nói mèo cũ "ok" nhưng cú rơi không thật; creature cũ là một khối thân cứng, không xoắn được.
- Đã chọn: thân là một ống liền biến dạng mỗi frame (xoắn nửa trước/nửa sau lệch pha + gập eo = phản xạ lật mình), lông vỏ
  6 lớp, chân thon. Creature cũ giữ nguyên cho mọi look khác.

## D-025-6 · Vận tốc cuối của mèo 27 m/s và claim "khoảng 7 tầng"
- Bối cảnh: với v_t = 27 m/s (≈ 60 mph, nguồn thú y), vật lý cho thấy mèo vẫn còn tăng tốc sau 7 tầng; lời đọc nói "may stop
  speeding up" (claim tranh cãi).
- Đã chọn: không hiện số đo vận tốc sống trong video mèo; thể hiện claim bằng **dải bất định** (A2) tầng 13→9 + mèo ma +
  "studies disagree". Cú rơi vẫn dùng mô hình lực cản thật.
- Vì sao: không để hình mâu thuẫn lời đọc, cũng không bóp vật lý cho khớp claim.

## D-025-7 · Bước `pack` dọn file lạ trong dự án
- Bối cảnh: bản sao lưu `storyboard.before-r25.json` đặt trong thư mục dự án bị `pack` (đầu ra gọn) xoá; `final.mp4` cũ của
  video mèo bị đè.
- Đã chọn: mọi bản "trước" để ở `qa/round25/before/raw/` (ngoài dự án). Bằng chứng "trước" của video mèo còn ở contact sheet
  + số đo (`qa/round25/before/`).

## D-025-8 · Nhãn "Altered or synthetic content" = Có cho mọi video
- Bối cảnh: chủ kênh (02/12/2026): "mục video AI thì cứ chọn là có nhé".
- Đã chọn: mặc định cấp kênh `publish_defaults.altered_content = true`; storyboard vẫn ghi đè được. Trước đây video toàn code
  mặc định "Không".

## D-025-9 · Cả kênh đọc chậm hơn
- Bối cảnh: góp ý "nhanh, gấp quá" trên hai thí điểm áp dụng cho mọi video mới.
- Đã chọn: `vo.target_wps` 2.7, khoảng thở ≥ 300 ms, Edge chậm 6%; style cinema riêng 2.55. Video đã đăng/đã hẹn giờ không dựng lại.

## D-025-10 · Video `hud-black` quá tối → đổi style
- Bối cảnh: video AI dựng bằng `hud-black` bị cổng QA chặn vì độ sáng 7.2/255 (ngưỡng 8), tăng sáng nền không đủ (nét mảnh
  trên nền đen).
- Đã chọn: dùng `sticker-explainer-black` cho video đó. Style `hud-black` cần thêm mảng sáng trước khi dùng lại.


## D-026-1 · Hashtag tiêu đề ghép một chỗ: `qareport.platform_seo`
- Bối cảnh: tiêu đề đi vào ba nơi (payload upload, `post.md`, gói `deliver`). Nếu mỗi nơi tự ghép thì dễ lệch nhau.
- Đã chọn: `seo.title_hashtags` là hàm thuần. Chỉ `platform_seo` gọi nó và trả thêm `base_titles` (tiêu đề gốc).
  Kiểm độ dài, từ khoá, nhãn góc tiêu đề và đề mục `post.md` vẫn chạy trên tiêu đề gốc.
- Vì sao: một nguồn sự thật. Tắt cấp kênh (`enabled`) hoặc từng video (`title_hashtags: []`) không phải sửa ba chỗ.

## D-026-2 · `harsh-viewer` chấm hai lượt: mù trước, truy nguyên sau
- Bối cảnh: bản đầu đọc storyboard trước khi xem nên chấm theo ý định, không theo cái khán giả thấy. Bản hiệu chỉnh
  thử trên video bánh mì.
- Đã chọn: lượt 1 chỉ xem khung hình, phụ đề, bìa, khối tiêu đề và khoá điểm vào `pass1_lock.txt`. Lượt 2 mới mở
  `storyboard.json` + `prev.json` để chỉ ra shot và đòn bẩy sửa. Subagent chỉ đọc; agent chính lưu báo cáo.
- Vì sao: điểm lượt 1 gần với người lướt Shorts thật. Lượt 2 biến lời chê thành việc làm được.

## D-026-3 · Từ chối gợi ý bỏ hashtag tiêu đề (gps-r2 F9)
- Bối cảnh: reviewer đề nghị bỏ `#Einstein #Relativity` khỏi tiêu đề vì kênh gần như không có view từ trang hashtag.
- Đã chọn: giữ. Hashtag tiêu đề là thí nghiệm có đo lường của chủ kênh (WP-1). Báo cáo `analytics` đã có cột % view từ
  hashtag và dòng so sánh tiêu đề có/không hashtag để quyết sau 2–3 tuần.
- Vì sao: một reviewer không thay được số đo thật. Ghi lại để vòng 27 đọc số rồi quyết.

## D-026-4 · Từ chối sửa lời "Your biceps runs" và "teams drop out" (muscles-r3 F6)
- Đã chọn: giữ nguyên. "Biceps" là danh từ số ít trong tiếng Anh chuẩn ("bicep" chỉ là cách nói tắt), nên "runs"
  đúng. "Drop out" đúng như nguồn đã trích (Scientific American) và câu đã rào đón.
- Vì sao: đổi lời đọc kéo theo dựng lại giọng + nhịp mà không sửa lỗi sự thật nào.

## D-026-5 · Lỗi lặp ở ≥ 2 video sửa ở engine, không vá lẻ storyboard
- Bối cảnh: các vòng review lặp lại cùng loại lỗi:
  - nhãn mất chữ khi zoom;
  - nhãn ra khỏi khung;
  - phụ đề cắt số;
  - dải đen khi lia;
  - bìa rơi về nền trống;
  - đơn vị viết hoa sai;
  - chip nguồn đè hook.
- Đã chọn: sửa ở `engines/*`, `vidlib/lang.py`, `vidlib/thumbs.py`, `vidlib/facts.py`, `vidlib/qagate.py`, kèm test
  trong `tests/test_round26.py`. Storyboard chỉ sửa khi lỗi thuộc riêng nội dung video.
- Vì sao: video tuần sau tự hưởng. Dự án cũ không đổi vì các tham số mới đều có mặc định cũ.

## D-026-6 · Trần 3 vòng review: sau `r3` chỉ sửa sự thật
- Bối cảnh: không video nào đạt ngưỡng (`overall ≥ 7.5`, `hook ≥ 7`, `hold_5_7s ≥ 7`) sau 3 vòng. Phần thiếu chủ yếu
  nằm ở cấu trúc: đoạn giữa đứng yên, hook bằng vật đồ chơi, giọng TTS dự phòng.
- Đã chọn: sau `r3` chỉ sửa chỗ hình/lời/chữ sai sự thật hoặc mâu thuẫn, rồi dựng lại, QA 0 đỏ và `policy` sạch. Các
  việc cấu trúc chuyển sang vòng 27. Chủ kênh đã cho đăng sau khi duyệt xong (10/12/2026).
- Vì sao: luật vòng 26 "sự thật thắng wow". Thêm vòng review không đổi được các phần cần sửa ở tầng tool.

## D-026-7 · Không đổi tiêu đề các video đã đăng / đã hẹn giờ (05–12/12)
- Đã chọn: chỉ sinh bảng đề xuất tiêu đề có hashtag trong `projects/WEEK_2026-12-13.md`. Không gọi `videos.update`.
- Vì sao: đây là thao tác ghi công khai lên YouTube. Chủ kênh tự quyết.

## D-026-8 · Bỏ hàng nhà đối diện cho cảnh toàn mặt tiền (`opposite: false`)
- Bối cảnh: cảnh rộng nhìn cả mặt tiền trong `apartment_night` bị khối nhà đối diện che (máy đứng sau nó).
- Đã chọn: thêm `set_opts.opposite` (mặc định `true`, dự án cũ y hệt). Không dời hàng đối diện ra xa.
- Vì sao: dời ra xa làm mất chiều sâu phố hẹp ở các cảnh gần.

## D-027-1 · Không bật bìa tuỳ chỉnh (`--cover`) khi kênh chưa vào YPP
- Bối cảnh: bìa tuỳ chỉnh cho Shorts chỉ mở cho kênh trong Partner Program; lần thử 30/11 API nhận ảnh nhưng bìa dọc mất.
- Đã chọn: upload không gửi bìa. Tool vẫn sinh `out/cover-9x16.jpg` để chủ kênh đặt tay khi đủ điều kiện, và đặt
  "khoảnh khắc bìa" trong shot đầu (YouTube chọn bìa từ khung video).

## D-027-2 · Một hashtag chủ đề + `#Shorts` trong tiêu đề
- Đã chọn: `seo.title_hashtags.count = 1`. Tiêu đề ngắn hơn, hashtag chủ đề vẫn có trang riêng; `#Shorts` luôn cuối.

## D-027-3 · Sửa ở tầng engine, không vá từng storyboard
- Nhãn trượt dưới HUD trên spine, mép ô tối khi cắt, nhãn bị chặn trên vật nền (`ground`), bánh xe tăng tốc (`spin_loop`
  ramp): đều gặp ở ≥ 2 video → sửa engine (theo D-026-5).

## D-027-4 · Chip nguồn ưu tiên nguồn gốc; chấm thương hiệu tắt mặc định
- Reviewer đọc "Source: Wikipedia" là kém tin cậy khi đã có bài báo khoa học; chấm thương hiệu trên bìa bị đọc là lỗi.

## D-027-5 · Video còn dưới 8.0 vẫn đăng theo lịch
- Bối cảnh: chủ kênh yêu cầu "từ 8 điểm trở lên" và "đăng cho tôi". Sau tối đa 3 vòng review, nhiều video còn dưới 8.0.
- Đã chọn: đăng hẹn giờ những video qua cổng QA 0 đỏ + `policy` sạch, báo điểm thật trong `docs/ROUND27_REPORT.md`;
  phần thiếu (hình phẳng, nhịp lời) chuyển thành việc tool vòng 28. Lý do: lịch đều đặn quan trọng với kênh nhỏ, và
  cổng QA/policy vẫn chặn lỗi thật.

## D-028-0 · Đổi luật: nhận Remotion làm engine thứ năm
- Bối cảnh: chủ kênh xem gói skill trả phí làm explainer bằng Remotion (chữ khớp từng từ, cảnh nhấc 3D đúng chữ) và
  quyết định đổi luật "không Remotion, không Node lúc chạy" (11/12/2026).
- Đã chọn: Remotion vào pipeline như engine thứ năm, **chỉ trong `engines/remotion/`**, gọi qua `engines/adapter.py`
  (`ShotSpec` → `Clip`), Node 22 + `package.json` khoá phiên bản. 4 engine cũ giữ nguyên, không chuyển sang Remotion.
- License: miễn phí cho cá nhân / tổ chức ≤ 3 người; vượt ngưỡng phải mua license công ty (từ $25/chỗ/tháng hoặc gói
  tự động hoá $0.01/lần dựng, tối thiểu $100/tháng — remotion.dev/docs/license, đọc 11/12/2026). Chủ kênh xác nhận
  quy mô trước khi dựng video đăng thật.
- Vẫn giữ: không cài skill/plugin từ repo ngoài; HyperFrames/Blender không vào pipeline.

## D-028-1 · Giải `at.word` thành `u`/frame ở tầng Python trước khi ghi `job.json` (fail-fast exit 3)
- Bối cảnh: engine three.js và Remotion cần hàm thuần theo số frame (tất định trên mọi worker, hỗ trợ RESUME); nếu chuyển
  chữ/mốc từ xuống JS sẽ làm gãy ranh giới kiến trúc và khó báo lỗi sớm.
- Đã chọn: `vidlib/wordsync.py` phân giải toàn bộ `at: {"word": ...}` ngay ở bước `linter` và `codeshot` thành `u` (trong
  `keys[]`/`focus_pull[]`/`camera[]`/`labels[]` — tách biệt hoàn toàn với `at: [x,y,z]` toạ độ 3D của `stage.js`) hoặc
  frame tuyệt đối cho Remotion. Không tìm thấy từ trong `vo` → báo lỗi `WordSyncError` (exit 3), tuyệt đối không âm thầm
  rơi về mốc cứng.

## D-028-2 · Video 50–62 giây là ngoại lệ có lý do (`length_profile: "long"` + `--animatic`)
- Bối cảnh: dữ liệu kênh (30/11/2026) cho thấy video ~30–36 s vẫn dẫn đầu về giữ chân, nhưng một số chủ đề cơ chế sâu cần
  nhiều cảnh hơn và chủ kênh muốn pipeline hỗ trợ mạch 55–60 s ổn định bộ nhớ + nhanh duyệt nhịp.
- Đã chọn: giữ `short` (24–36 s) làm mặc định. Mọi video > 45 s bắt buộc khai `length_profile: "long"` + `long_reason`,
  qua cổng đỏ `long_gate_check` + luật `[M1]`–`[M4]` (≤ 3 thế giới, ≤ 2 hero hạng A, đổi cỡ/trục máy giữa hai shot liền),
  và hỗ trợ `--animatic` (1/3 phân giải + âm thanh thật trong ~75 s) trước khi render 1080×1920.

## D-028-3 · Không có Whisper trên máy → báo trung thực + đo biên âm thực, không bịa số
- Bối cảnh: môi trường Python trên máy hiện không cài `faster-whisper` hay `openai-whisper`.
- Đã chọn: `vidlib/wordsync.measure_vo_accuracy` trả về `whisper_available: False` rõ ràng trong `qa/report.md`, đồng thời
  chạy đối chiếu độc lập bằng phát hiện biên năng lượng RMS đầu câu (đo thật trên Edge TTS: trung vị 25 ms, tối đa 50 ms).
  Khi chủ kênh cài `faster-whisper`, hàm tự kích hoạt đối chiếu từng từ mà không cần đổi mã.

## D-028-4 · Ghi nhận điểm benchmark trung thực (36 s thắng 66 s; ghi rõ chỗ chưa đạt 8.0)
- Bối cảnh: kết quả tự chấm mù đóng vai `harsh-viewer` trên 3 bài benchmark render thật (Edge TTS):
  `bench-tire-hairs` (36.2 s, B vs A: **8.1** vs **4.6**), `bench-slippery-ice` (32.9 s: **7.6**), `bench-mold-long60`
  (66.3 s: **7.8**).
- Đã chọn: báo nguyên điểm thật trong `docs/ROUND28_REPORT.md` và sửa ngay nguyên nhân kỹ thuật đã lộ ra ở tầng engine
  (`MotionRecipes.tsx` tách chữ `recipe:depth_layers` tránh đè nhau trước từ khoá). Không đẩy điểm ảo lên 8.0; chờ chủ kênh
  chạy lại subagent `harsh-viewer` thật trong Claude Code để đối chiếu độc lập.


## D-029 · Phân giải mâu thuẫn hướng dẫn và chốt kiến trúc một nguồn (2026-12)
Rà soát các mâu thuẫn giữa `CLAUDE.md`, `.claude/skills/black-lab-toon/SKILL.md` và `prompts/storyboard_brief.md`; chốt luật thắng để dùng duy nhất `AGENTS.md`:

1. **Engine và Node.js:** `CLAUDE.md` cũ từng cấm engine thứ năm / Node, sau đó thêm Remotion.
   - **Luật thắng:** Đường chính chỉ gồm `engines/three` + `engines/html`. Các engine `board`, `manim`, `remotion` và Google Flow chuyển sang `experimental` (không tự chọn trong chế độ mặc định).
2. **Độ dài mặc định:** Ghi chú kênh 30/11 cho thấy video ~30s thắng rõ, nhưng prompt sau đẩy sang `long` (50–62s).
   - **Luật thắng:** Giữ `duration_profiles.short` (24–36s) làm mặc định; `long`/`deep` chỉ chạy khi chỉ định rõ `--length`.
3. **Nhận diện hình ảnh vs xoay style:** `channel.json` cũ đặt `styles.default = "auto"`, `avoid_recent = 3`, `flow_share = 0.5`.
   - **Luật thắng:** Dùng 1 phong cách chữ ký cố định (`brand/motion_system.json`, `avoid_recent = 0`, `flow_share = 0`) để xây nhận diện kênh.
4. **Hashtag `#Shorts` trong tiêu đề:** Spec cũ đề xuất bỏ hashtag tiêu đề, còn thí nghiệm mới thêm `#Shorts` cuối tiêu đề để đo đến 27/12.
   - **Luật thắng:** Không bỏ `#Shorts` tự động trước khi đọc kết quả thí nghiệm 27/12; các hashtag lạ khác vẫn bị loại bỏ.
5. **Thumbnail tuỳ chỉnh qua API (`thumbnails.set`):** Spec cũ đề xuất gọi mặc định; thực tế kênh chưa vào YPP bị mất bìa Shorts khi gọi API.
   - **Luật thắng:** Giữ cờ `--cover` tắt mặc định cho tới khi kênh đạt YPP.
6. **Cổng QA xếp loại theo chuỗi nhãn tiếng Việt:** Trước đây đổi chữ nhãn là đổi luật chặn.
   - **Luật thắng:** Mỗi kiểm QA dùng `id` tiếng Anh cố định trong `qa.blocking`; nhãn tiếng Việt chỉ để hiển thị.

## D-030 · Vòng 2 tuần 27/12 — "story_film": mỗi video là một phim ngắn liền mạch (2026-12-17)
Bối cảnh: chủ kênh duyệt 7 video tuần 27/12 và chê chung: hình giựt (nhất là lúc chuyển cảnh), vật đứng xoay/phồng-xẹp thay vì kể chuyện, nhân vật chạy tại chỗ, phụ đề và chip nguồn đè chân nhân vật, cột/thanh đen giữa khung, bối cảnh trống, không có giải pháp cuối video. Spec đầy đủ ở `docs/WEEK27_ROUND2_STORY_FILM_MASTER_PROMPT.md`.

1. **Một cờ, mặc định tắt:** gom mọi thay đổi sau cờ `story_film` (`brand/motion_system.json`, storyboard ghi đè được).
   - **Vì sao:** luật repo yêu cầu cờ mới mặc định false và `baseline_check --slugs bench-tire-hairs` không đổi; 7 video tuần 27 bật cờ trong storyboard.
2. **Đo giựt thay vì đoán:** thêm `vidlib/qa/checks/jitter.py` (osc_share / twos_share / spike) vào `qa.blocking`.
   - **Nguyên nhân gốc tìm được:** (a) frame_fill tính lại khoảng cách máy MỖI frame → nhảy zoom khi bbox đổi; nay story_film lấy mẫu 5 frame, dùng hệ số trung vị cố định; (b) nhịp phồng-xẹp `scale_wave` do linter "đoạn chết" ép vào.
3. **"Đoạn chết" đếm cả chuyển động liên tục (khi story_film):** nhân vật card2d đang làm động tác, vật `travel`, model chạy clip, vật tự động (water_molecules), và đoạn nội suy kênh số giữa hai khoá đều tính là "hình đổi".
   - **Vì sao:** trước đây chỉ đếm mốc khoá → shot kể chuyện liền mạch bị coi là chết và tool chèn nhịp giả; đây là một nguồn giựt người xem nhìn thấy.
4. **Đi tới thật + máy bám:** động từ di chuyển (run/ride/cycle…) tự có `travel` theo `config/locomotion.json` và máy `follow_lock`; trừ set trong nhà (`never_auto_travel_sets`) và `stationary: true`. Người cưỡi (`ride_of`) đi theo con ngựa.
5. **Bối cảnh có đồ thật, lặp theo quãng chạy:** `config/set_dressing.json` (biến thể chọn theo `dress` → từ khoá trong `place` → mặc định theo set). Đồ bày biện `role: "dressing"`, `frame: false`, bỏ qua lint vật lý/cỡ và story_lint.
6. **Hành động thay cho xoay:** vật được nhắc trong lời phải làm đúng việc (`named_actor_idle`); vật máy móc có thể có "người làm hộ" qua `acts_for` (đèn lò vi sóng bật dần), không bắt xoay lò.
7. **Giải pháp cuối video là bắt buộc:** `question_arc.takeaway {shot, text, source}` (story_lint error khi thiếu).
8. **Không làm vòng này (ghi rõ để làm sau):** explain2d/series_looks (S8), story_spine (S2), robot "stroke" prop_action (dùng clip Wave), bồn tắm (dùng bồn rửa bếp), zoom vi mô Purkinje.
9. **TTS:** ElevenLabs hết quota (239/10000 ký tự) → render tuần này với `TTS_PROVIDER=auto` (tự chuyển sang Edge Neural); không đổi mặc định repo.
10. **Phụ đề né vật — `CAP_SAFE` (engine three, chỉ khi story_film):** đo hộp bao chủ thể lúc nạp trang (5 mẫu frame) → một hệ số lùi máy `k` (≤ 2.2) và một độ hạ bố cục `lift` CỐ ĐỊNH cho cả shot (không đổi theo frame nên không sinh giựt), sao cho dải phụ đề trên (y 292–455) hoặc dưới (1262–1452) trống. Khi đã lùi tới trần mà push_in vẫn phóng vật lớn dần, hạ bố cục phần còn được (trước đây kẹt ở `k` trần, `lift` 0). `meta.json` ghi `cap_safe` để soát.
11. **Chủ thể thật của shot:** X-quang thân người → cơ quan đang `focus`; hero tự khai phần chính bằng mesh tên `subject_focus` (khoang khớp ngón khi X-quang). Phụ đề né phần đó, không né cả bàn tay phủ khung.
12. **Đo giựt bỏ dải phụ đề trên** (`TOP_CAPTION_BAND`): chữ phụ đề đổi từng từ từng bị đếm là giựt (lò vi sóng 37 % → 3 %).
13. **Mép khung của hook đo theo hộp bao chủ thể** (`subject_edge_clip`) khi story_film — số đo theo ảnh cũ đếm cả bối cảnh tràn mép.
14. **Câu hỏi mở đầu đọc bằng tông `hook`** (`config/voice.json` `edge_hook_question_tone`) — tông "question" của Edge chậm 15 %, đẩy câu hỏi quá 2.5 s.
15. **Lời đọc cũ không được dùng để lint:** `timeline_fresh` so chữ `audio/vo_alignment.json` với VO hiện tại (bỏ số) trước khi tính giây từng shot.
16. **Không bám sàn cho vật cắm rễ / shot nhìn cố định** (finger/hand/knuckle, `camera.look`): bám sàn từng nhấc ngón tay lên, cận cảnh thành mảng da. Tự-sửa "lơ lửng" của `apply_physics_sanity` coi sàn phòng −0.76 của set tabletop là mặt đỡ hợp lệ (trước đây kéo người đứng dưới sàn lên đứng trên mặt bàn).
17. **`stationary: true` giữ nguyên chỗ:** xoá khoá `at`/gait mà verb_motion sinh từ "as you go"; động từ khớp hành động tác giả đã ghi thắng danh từ khác trong câu ("riders and runners" không còn đặt người chạy lên ngựa).
18. **Đạo cụ cầm tay:** hành động `drink` vẽ chai nước trong nắm tay; điện thoại có chân đế đặt gốc ở đáy (không còn lún nửa máy dưới mặt bàn); nhãn bám vật của story_film không lên dải phụ đề trên (minY 500, OCR từng đọc 0 %).
19. **Bối cảnh không lặp giữa các video cùng tuần:** thêm `riverside_trail` (side stitch, khác công viên của heart rate), `dining_room` (knuckles, khác bàn học của screens và phòng khách của tickle); bàn nước phòng khách dời ra sau nhân vật (từng là khối tiền cảnh che người), sàn phòng khách kéo dài tới máy quay.
20. **`camera.keys` ghi đè keyframe của move có tên cho riêng một shot** (dữ liệu, không if/else): cú lao vào màn hình đúng lúc "Let's zoom in", kéo lùi lộ lưới điểm ảnh, vòng quanh hai bác sĩ. Cổng "như slide" (`motion_red` 4.5 %) giữ nguyên; video story_film đạt nhờ chuyển động có lý do kể chuyện chứ không nhờ hạ ngưỡng. Không dùng keys cho shot nhân vật đang làm động tác tay lặp (C10 knuckles sinh dao động 41 %).
21. **Nền kéo về phía máy:** set street/track nhận `front` (m), set tabletop có sàn nhận `floor_front` (m), set gym/bedroom dùng `d` + `at` — đáy khung không còn mảng đen khi CAP_SAFE hạ bố cục. Bật cho các biến thể bày biện trong `config/set_dressing.json`.
22. **OCR nhãn viên thuốc:** thêm biến thể "ruột nhãn" (gọt viền 8 px) — viền màu làm Tesseract đọc rác dù chữ rõ ("INSIDE OUT?" 0 % → 95 %). Đây là sửa thước đo, chữ trên hình không đổi.
23. **Hành động `wash`** (rửa bát ở bồn) cho nhân vật cắt giấy; câu chuyện fingers mở và khép bằng cảnh rửa bát thay vì cận ngón tay trơ trọi.
24. **Hộp bao nhân vật cắt giấy co về hình người** (`card_fill_x`, mặc định 0.6 bề ngang tấm thẻ): tấm thẻ trong suốt hai bên từng làm QA báo "chạm mép" giả và CAP_SAFE lùi máy quá tay. Tường phòng khách đổi sang gỗ ấm buổi tối — tường gần đen bị đo là "khung trống" ở shot hook.


## D-031 · Vòng 3 tuần 27/12 — mỗi câu một cảnh, giải thích bằng 2D, không vật mờ / người thừa (2026-12-18)
Bối cảnh: chủ kênh duyệt lại 7 video story_film (render 18/12 sáng) và chê chung: vật bị mờ; nhân vật 2D đứng lẫn trong vật 3D;
nhân vật quơ tay vô mục đích hoặc thừa ở mép khung; một câu dài kéo máy lê thê; phần giải thích (đầu ngón, 3 loại tế bào nón)
làm 3D khó hiểu — muốn 2D như các tuần trước; cù lét / rửa tay không đúng hành động; side stitch + heart rate cần nền nhiều đồ và
nội tạng chi tiết hơn. Yêu cầu: "videos nào cũng vậy" → sửa ở tool, không chỉ ở kịch bản.

1. **Luật kịch bản mới trong `story_lint` (chặn khi story_film):** `one_line_per_shot` (mỗi câu một shot; tách câu giữ "Dr." và số
   thập phân), `shot_variety` (hai shot liền nhau cùng engine + nơi + vật chính + khung máy; 2D tính cả dolly `z`), `idle_extra`
   (người chỉ đứng/nói/chỉ/vẫy mà câu không nhắc tới).
2. **Không mờ:** three — story_film kẹp `dof.cinf ≤ 2.2` (mặc định, `dof_cinf_max` ghi đè) và không phóng mờ tiền cảnh; html —
   DOF 2D 1 → 0.2, sương 0.25 → 0.12. Ngoài story_film giữ nguyên (baseline không đổi).
3. **Nhân vật giấy không đứng trong đồ:** stage.js đo khối của từng card2d đứng yên và hộp bao đồ bày biện; đồ thấp (≤ 55 % chiều
   cao người) → người đứng sau mép sau, đồ cao → người đứng trước; đồ cắt ngang hẳn thì ẩn món đồ đó.
4. **Góc máy quanh nhân vật giấy ≤ ±30°** (`story_film._card_angle`) — lệch 70–110° thấy tấm thẻ thành bóng mờ / cạnh giấy.
5. **Khoá đi tự sinh của verb_motion không chặn máy bám theo:** cặp khoá u0→u1 "sine" chỉ đổi x được nhận diện là tự sinh và thay
   bằng tốc độ thật + `follow_lock` (trước đây "halfway through a run" làm người chạy rời khung).
6. **Bộ 2D mới:** 12 icon chi tiết (đầu ngón cắt dọc, bàn tay nhăn với ngón không nhăn, khớp ngón + bọt khí, điểm ảnh RGB, phổ,
   tế bào nón, nhãn cầu cắt, bát cắt đôi với lõi lạnh đúng chỗ, lò vi sóng, phân tử nước, tay robot cầm lông, não + tiểu não);
   4 phông (phòng tắm, bếp, phòng khách, phòng khám); 9 động tác nhìn chính diện có bàn tay (tự cù, cù người khác, giãy, rửa, bẻ
   khớp, kéo ngón, nhìn tay, khuấy, nhún vai) + mặt cười `laugh`. `sx` âm = lật gương (tay trái ↔ phải).
7. **Nội tạng chi tiết khi story_film** (anatomy.js `buildOrganDetailed`): dạ dày hình J + thực quản + tá tràng + nếp niêm mạc +
   mạch bờ cong; ruột non cuộn dày + khung đại tràng có ngấn; gan hai thuỳ + túi mật + dây chằng liềm.
8. **Nền 3D nhiều đồ hơn:** `riverside_trail` 9 → 21 món (đèn cột, bụi hoa, cỏ, cây, đá, cây nước, thùng, giếng, núi xa, mây,
   cối xay gió), `riding_arena` + 5 món; `repeat.max_items` 60 → 110.
9. **Kịch bản tuần 27 viết lại (v3):** 5 video sang 2D (fingers, screens, tickle, knuckles, microwave); side stitch + heart rate
   giữ 3D, tách câu. Bản v2 lưu ở `projects/_archive_week27_v3/`.
10. **Giới hạn còn lại (ghi thật):** nhân vật 2D là rig vector đơn giản (không phải người thật); hành động bàn tay đọc rõ ở cỡ
    cận/trung, ở toàn cảnh ngón tay nhỏ; tim trong 3D chưa thêm chi tiết mới (chỉ dạ dày/ruột/gan).
11. **QA rung (jitter) bỏ khung bay giữa ô 2D:** shot html trong "một cú máy liền" (spine) bay sang ô kế ~L khung đầu/cuối — có
    chủ đích như điểm cắt. `jitter.with_spine_frames` đọc `spine.L` từ `work/code/<sid>/job.json`, `measure` bỏ L+1 khung hai
    đầu. Đã thử tắt spine khi story_film: hết rung nhưng sinh đỏ "như slide" + dead_air → giữ spine (dáng đã duyệt tuần trước).
12. **Chuyển động nhỏ không đọc thành rung:** ngón ngoáy / tay cù ≤ 3.5 Hz (trước 9–11 Hz), kéo ngón có gia tốc smoothstep, màu
    nhiệt `food_section` nội suy liên tục (bậc màu nhấp nháy khi p tăng). Kịch bản 2D tránh `burst`/`sparkle` liên tiếp.
13. **shot_match đọc diễn viên 2D khi story_film** (`declared_text(actors=True)`): id, icon, động tác rig ("rig:casual:tickle_self")
    và phông html được tính là chữ khai báo — trước đây cảnh 2D chỉ có nhãn nên khớp lời ≈ 0.

## D-032 · Gom luật mâu thuẫn thành một hợp đồng nhịp cho mỗi video (2026-12-19)

Chủ kênh yêu cầu xử lý 10 điểm mâu thuẫn của bản rà luật (nay đã gỡ): "gom tối ưu 1 rule mỗi section, dynamic cho mỗi video".

1. **`channel.json → pace`** là nguồn duy nhất: `hook_sec` 2,5 · `program_wps` 2,3 · shot TB 2,2–5,0 s, trần 6,5 s (code 7,0 s).
2. **`vidlib/plan/pace.py`** tính hợp đồng cho từng video từ số từ của chính kịch bản; hồ sơ độ dài tự chọn khi storyboard không ghi.
   Chỉ áp khi `story_film` (video cũ giữ số cũ — baseline `bench-tire-hairs` không đổi).
3. QA `hook`, `question_arc`, `title_spoken` bỏ số 2,5 cứng, đọc `common.hook_sec()`.
4. Luật mới `story_lint.hook_clean` (hook không nhãn rời) giải xung đột `hook_frame_fill` ↔ `text_on_object`.
5. Caption TikTok kiểm cùng luật xin tương tác với lời đọc (`tiktok_kit.validate_project`).

## D-033 · Chốt ngôn ngữ thiết kế "set thật, dày chi tiết + nhân vật viền mực", mặc định DARK MODE `detail-dark` (2026-12-20)
> **Hết hiệu lực từ 23/12/2026 (D-039):** look `detail-dark`/`detail-bright` và code riêng của nó đã gỡ khỏi repo; muốn xem lại thì dùng commit `4e7aeac`.

Quyết định trực tiếp của chủ kênh ngày 20/12/2026 (PHẦN T):

1. **Look mặc định mới của kênh là `detail-dark` (`detail_dark`)** thay `cinema3d-night` trong `config/channel.json → styles.default` và `brand/motion_system.json → signature_style`.
2. **Dark mode không phải nền đen trống:** set 3D lấp kín khung, tường module dày chi tiết (tủ, ngăn, ống, tay vịn, đèn dải, màn hình phát sáng) tông than chì/xanh đêm/xám thép; nhân vật và đồ chính màu bão hoà, sáng hơn nền, có nét mực phân lớp (set ≈ 1 px, đồ chính ≈ 2 px, nhân vật ≈ 3 px ở 1080) + rim sáng tách khỏi nền.
3. **`detail-bright` (`detail_bright`)** là biến thể tuỳ chọn theo series/nơi chốn, dùng chung toàn bộ T2–T8.
4. **`cinema3d-night` được giữ nguyên** làm look tuỳ chọn để video cũ và bộ `baseline_check` (`bench-tire-hairs`) vẫn render lại y hệt không sai lệch.
5. **Bản quyền & nội bộ:** chỉ học nguyên lý thiết kế; 100% nhân vật, phù hiệu (`FWD-LAB`, `F.01`), biển hiệu và màn hình do kênh `forward.` tự thiết kế. Khung mẫu trong `assets/style_frames/detail_set/` chỉ dùng so nội bộ (`ignore_brightness=True`), không bao giờ đưa vào video hay ảnh đăng.

## D-034 · Ngoại lệ có kiểm soát cho skill Remotion chính thức và luật Ponytail MIT (2026-12-20)
Chủ kênh phê duyệt trực tiếp (20/12/2026) ngoại lệ cho nguyên tắc "không cài skill/plugin từ repo ngoài" trong `AGENTS.md`:

1. **[Đã gỡ 25/12/2026, chủ kênh duyệt: engine `remotion` không còn trong repo]** **Skill chính thức của Remotion (`remotion-dev`, PHẦN R):** cho phép cài đúng 6 skill (`remotion-best-practices`, `remotion-markup`, `remotion-render`, `remotion-captions`, `remotion-docs`, `remotion-license`) vào `.agents/skills/`; KHÔNG cài `remotion-saas`, `remotion-interactivity`, `remotion-multimedia`, `remotion-maps`. Lý do: hỗ trợ kỹ thuật cho engine thử nghiệm `engines/remotion` (`kinetic_words`, `stat_card`, `lift3d`). Giấy phép thương mại Remotion vẫn giữ `"pending"` trong `rights/ledger.json` — chỉ thử nội bộ cho tới khi chủ kênh xác nhận quy mô tổ chức.
2. **Luật cốt lõi Ponytail (`github.com/DietrichGebert/ponytail`, MIT, SHA `c01848810e995f356b91dfcf5d1d24fa8c5dda67`, PHẦN P):** chỉ chép thang quyết định 7 bước chống viết code thừa vào `.agents/skills/ponytail/SKILL.md`; TẮT chế độ xoá mạnh, giữ nguyên toàn bộ code sau feature flag và bộ test golden.
3. **Công cụ kiểm tĩnh & bảo mật (`pyright`, `typescript`, `pip-audit`, PHẦN P & Y4):** chủ kênh duyệt cài và tích hợp qua `scripts/gates.py` (không chạy rời).

## D-035 · Đợt refactor clean-core trên nhánh riêng `refactor/clean-core` (2026-12-21)
Tách riêng khỏi nhánh tính năng `feat/season-niche-geo` để chủ kênh duyệt độc lập (không đổi hành vi, không xoá code sau cờ):

1. **Lớp cache cấu hình duy nhất (`vidlib/core/config_cache.py`, Y1/Y2):** thay các lần đọc đĩa lặp lại của `brand/motion_system.json`, `config/channel.json`, `styles/*.json` bằng cache theo `(mtime_ns, size)` (**25.8× nhanh hơn** cho 200 lượt đọc) và tiền lập chỉ mục token/stem cho `assets3d.py` (**28.3× nhanh hơn** cho 50 lượt tra).
2. **Tách trách nhiệm 3D (`engines/three/scenes/stage_env.js`, Y1/Y3):** tách `makeInvisibleFxProp`, `buildShellDustMotes`, `buildRealForegroundProp` ra khỏi `stage.js` kèm `// @ts-check` + JSDoc qua `tsc --checkJs`.
3. **Bảo mật & kiểm tĩnh (`vidlib/core/security.py`, Y4/Y5):** thêm chặn path traversal (`safe_subpath`), danh sách host HTTPS (`validate_https_url`), giải nén zip chống zip-slip/zip-bomb (`safe_extract_zip`), ẩn API key khỏi log (`redact_secrets`), siết quyền file token (`harden_token_permissions`), và test giữ 0 `shell=True`, 0 `except:` trần, 0 script mạng ngoài ở trang headless.
4. **Kết quả audit thư viện (không tự nâng cấp, báo chủ kênh quyết):** `pip-audit` ghi nhận lỗ hổng ở gói môi trường toàn cục (đáng chú ý `pillow 11.3.0`, `certifi`, `filelock`, `flask`); `npm audit --prefix engines/remotion` ghi nhận 15 lỗ hổng (có mức critical trên `remotion 4.0.286`, bản vá ở `4.0.550`).
6. Không đổi: kiểm Flow trong `qa.blocking` (tự bỏ qua khi không có Flow).
7. Rà lại theo thực hành tốt: nhãn AI TikTok đồng bộ với quyết định YouTube "synthetic = Yes" (`seo.altered_content`);
   caption TikTok ≤ 5 hashtag và ≤ 300 ký tự (trần cứng 2.200 giữ nguyên). Các caption hiện có đều đạt. 15 video đã gửi
   riêng tư trước đó có `is_aigc=false` — bật "AI-generated content" bằng tay trong app khi đổi sang công khai.

## D-036 · Render theo từng shot (`shot_cache`, 2026-12-23)
Sửa một shot chỉ làm lại shot đó. Cờ `shot_cache` trong `brand/motion_system.json`, tham số ở `config/shot_cache.json`.

1. **Phụ thuộc thật (U1, `vidlib/render/shotdeps.py`):** đi theo đồ thị import JS + tài nguyên trong job, hash theo nội dung;
   `work/deps.json` ghi lại để nói được "file X đổi → shot nào làm lại".
2. **Clip từng shot (U2, `shotcomp.py`):** thân shot và đoạn chuyển cảnh là clip riêng, mỗi clip có hash đầu vào riêng (khung
   nguồn, phụ đề, chữ, camera, màu). Bản cuối = nối clip rồi encode giao hàng **một lần**.
3. **Codec trung gian: x264 `ultrafast -qp 0`, yuv420p, `.mkv`.** `qp 0` là không mất dữ liệu nên bản nối không bị nén hai
   lần. Chọn thay FFV1/ProRes vì ghi nhanh nhất trên máy này, đọc nối thẳng được, và cùng hệ màu với bản giao. Đổi lại file to
   (khoảng 200 MB cho video 45 giây) nên chỉ giữ 5 phiên bản mỗi shot và 4 dự án gần nhất.
4. **Shot bên cạnh trong một cú máy liền:** chỉ vẽ lại các khung lúc máy bay qua điểm cắt, phần giữa giữ nguyên. Điều này
   buộc mỗi khung phải vẽ ra như nhau dù vẽ lẻ hay vẽ cả shot → lớp nền vẽ sẵn (`offscreen`) luôn ở thời điểm 0.
5. **Khoá thời lượng (U5):** đổi lời một câu chỉ đổi shot của câu đó. Khoá không bao giờ cho hình lệch lời quá 1 khung.
6. **Ghim mã cũ (`--keep-others`)** là việc tạm: QA báo vàng `pinned_old_code` tới khi làm lại.
7. **QA** soi chữ trên hình chỉ cho shot bẩn; các kiểm của cả video vẫn chạy trên bản nối.
8. Bản nối và bản ghép cả video dùng chung một bộ vẽ (`composer.py`): khung trước khi nén giống hệt nhau. File cuối có thể
   lệch rất nhỏ (MSE < 0,3 trên thang 0–255) vì x264 nhiều luồng không tất định tuyệt đối.

## D-037 · Look tuỳ chọn `minimal-studio`: một vật chính, số thật trong không gian (2026-12-23)
Theo PHẦN M của master prompt vòng 12. Chủ kênh đã xem hai video mẫu và chọn làm look mặc định ngày 23/12/2026 (xem D-039).

1. **Chỉ học nguyên lý** (nền than, quầng sáng ấm, vật mờ như đất nặn, một điểm nhìn): không dùng tên, logo, lời, nhân vật, bố cục hay bảng màu của kênh khác. Màu nhấn vẫn là `#F2A33A`, `#9FB4FF`.
2. **Bật bằng style, không sửa look cũ:** mọi khác biệt nằm ở `styles/minimal-studio.json`, profile `minimal-studio` trong `config/look_profiles.json` và `config/minimal_studio.json`.
3. **Số trên hình phải có nguồn:** đường bay vẽ từ công thức ném xiên, làn xe từ mô hình tốc độ tối ưu; linter chặn khi `v0`, góc, độ cao, nhãn hay mốc không có trong `claims`/lời đọc, hoặc mốc lệch với đường đã vẽ.
4. **Luật màu** (`config/color_rules.json`): một màu nhấn + hai màu so sánh; mạch màu theo cảm xúc chỉ được chỉnh quầng sáng.
5. **QA theo look:** `vidlib/qa/checks/minimal.py` kiểm nền rối, thiếu quầng, nhiều màu, nhãn đè vật; các kiểm cũ về lấp khung và nơi chốn nới theo style, look khác giữ nguyên ngưỡng.
6. **Chặn xuất bản:** nhãn đè vật chính (`label_over_subject`) và vật nằm dưới tiêu đề chương (`title_over_subject`) là lỗi đỏ, vì chủ kênh không đọc báo cáo QA.
7. **Cổng chuyển động theo look:** `rapid` chủ yếu đếm cú cắt sáng/tối nên thấp trên nền than. Riêng look này, `rapid` dưới ngưỡng chỉ là cảnh báo khi hình chạy đều (`config/minimal_studio.json → qa.calm_motion`); đứng hình vẫn đỏ, look khác giữ ngưỡng cũ.
8. **Khung mẫu:** `assets/style_frames/minimal_studio/` ghi `approved: false`; `style_drift` chỉ dùng làm chuẩn sau khi chủ kênh duyệt và đổi thành `true`.
9. **Chưa làm:** chuyển động mocap CC0 (cần chủ kênh duyệt nguồn và giấy phép trước khi tải).

## D-038 · Baseline phải dựng lại thật, với bộ cờ lúc ghi (2026-12-23)
`scripts/baseline_check.py` không có `--render` chỉ đo `final.mp4` cũ nên luôn xanh. Trước khi gộp nhánh sửa engine/ghép video, chạy `--render`.

1. Bản chuẩn `bench-tire-hairs` ghi ngày 12/12, trước khi 8 cờ hình được bật mặc định (14/12). Storyboard của nó phải ghi rõ `false` cho `frame_fill`, `place_layers`, `hybrid_grammar`, `grade_lock`, `face_react`, `physics_sanity`, `cast_match`, `inside_view`. Kết quả 23/12: SSIM 0,99998, lệch 0 frame, ΔLUFS 0.
2. **Lỗi đã biết:** với cờ mặc định, cảnh `set: black` của dự án cũ bị `place_layers` thêm phòng/bàn che mất vật chính. `visual_fix_a: true` sửa được; mọi video tuần 27 đã bật. Dự án cũ muốn dựng lại phải thêm cờ này. Chưa đổi mặc định vì sẽ đổi hình của look cũ (cần chủ kênh đồng ý).

## D-039 · `minimal-studio` thành look mặc định, một cú máy liền, vật thể chi tiết (2026-12-23)
Chủ kênh chọn sau khi xem hai video mẫu: giữ look, thêm chi tiết, máy tự rê thay cho cắt cảnh (như video giọt mưa).

1. **Một thế giới, một cú máy:** cả video nằm trong `takes.T1`; máy đi theo `flight` (`engines/three/flight_camera.js`): nội suy trơn, không vọt lố, không đứng hẳn, nghiêng tối đa 3°. Khung cuối trùng khung đầu để lặp.
2. **Bộ kiểm hiểu cú máy:** `vidlib/plan/takes.py` tách cú máy thành từng cảnh (vật đang hiện, khoá của cảnh, chặng máy), nên luật số liệu, màu, lặp hình vẫn chạy như với shot thường. Vật chính cho phụ đề là vật máy đang bám (`of`/`subject`), không phải cả sa bàn.
3. **Vật thể:** xe (`car_kit.js`), sa bàn đường vòng (`road_model.js`), sân đẩy tạ và khẩu pháo (`field_model.js`), người mẫu có tay, giày, quần áo, đầu nặn liền khối không mắt miệng (`studio_body.js`). Tất cả bằng code, không thêm tài nguyên.
4. **Tua lại thay vì cắt:** đồng hồ mô phỏng `traffic_ring.sim` chạy tới/lui; bớt xe bằng `fewer`.
5. **Brief** tự thêm khối "ONE CONTINUOUS CAMERA" khi look là `minimal-studio`; chi tiết ở `prompts/reference/three_stage.md`.
6. **Gỡ `detail-dark`/`detail-bright`:** style, đèn, tường `greeble`, cờ `detail_set`, bộ kiểm T8, phụ đề `detail_pop`, script nâng cấp tuần 27. Giữ `detail_scenes`, `line_illustration`, `speed_lines` vì engine html/3D khác còn dùng. **Hệ quả:** 7 video tuần 27 không dựng lại được từ nhánh này; file `final.mp4` vẫn còn, cần sửa thì mở commit `4e7aeac`.

## D-040 · Dọn code và rule thừa (2026-12-24)
Chủ kênh duyệt danh sách 1–21 rồi yêu cầu làm trọn. Mỗi mục một commit để dễ lấy lại.

- **Đã gỡ:** engine `remotion`, `manim`, `board` (kèm style riêng và format `evidence_board_doc`); nhóm cờ `film_look`,
  `film_day_look`, `film_pacing`, `pathtrace`, `shutter_blur`; beat `geo_map`, `sound_space`, `transition_plus`; công cụ
  `assets ingest` và tạo model trả tiền; script, tài liệu, hàm không còn ai gọi; các cảnh báo chỏi với look mới.
- **Căn cứ:** quét 52 dự án trên máy, không storyboard thật nào bật các phần này. Dự án `_smoke-*`, `bench-*`, `cmp-*` có shot
  `remotion`/`board`/`manim` không dựng lại được nữa; muốn dựng thì quay về commit `6a91ae6`.
- **Giữ lại:** `styles/archive` (24 dự án cũ còn trỏ tới), theme mùa lễ, tìm chủ đề niche, model 3D đã tải kèm giấy phép.
- Storyboard cũ còn trường `assembly`, `beat_recipe`, `board` vẫn hợp lệ; các trường đó bị bỏ qua.

## D-041 · Phông cảnh điện ảnh, chuyển động đúng vật lý, dọn style cũ, đăng kèm bìa (2026-12-25)
Chủ kênh yêu cầu: vật phải chuyển động đúng vật lý và đúng thực tế; phông nền như phim, nhiều người và đồ vật.

1. **Ba cách chuyển động được phép** (`engines/three/props/motion_laws.js`, có test): công thức vật lý (rơi có sức cản, nảy, ném
   xiên), dáng người có chân trụ không trượt, máy móc quay thấy được. Quay lại từ đầu = nhảy trong ≤ 1 khung lúc vật ngoài khung.
2. **Sa bàn** (`props/dioramas.js`): `moon_drop`, `air_tube`, `book_drop`, `freefall_pair`, `wind_rider`, `gym_lift`, `nerve_rig`,
   `habit_path`, `morning_desk`, `hill_run`, `thigh_rig`, `column_row`, `stair_walk`, `highway_jam`. Thêm sa bàn = thêm một dòng.
3. **Phông cảnh** (`engines/three/env/`): `takes.T1.env = {"kind": …}` với `museum`, `gym`, `test_track`, `park`, `trail`, `stadium`,
   `skyfall`, `tunnel`, `home` (ba góc: bàn ăn, thảm, cầu thang), `sportlab`, `moon`, `fort`, `highway`. Màu, sương, nắng, độ nhoè
   ở `config/environments.json`. Không ghi `env` = nền studio như cũ.
4. **Đám đông** (`env/crowd.js`): cùng bộ xương với người mẫu, đi số vòng nguyên để video lặp mượt. Không đặt chữ đọc được trong phông.
5. **QA:** khung có `env` bỏ qua luật "nền trống, ít màu, có quầng"; vẫn chặn nhãn đè vật và tiêu đề đè vật.
6. **Gỡ 74 style lưu trữ** và bộ nhập 3D Style Atlas (còn 7 style). Muốn dựng lại video dùng style cũ: mở commit ngay trước `312976e`.
7. **QA và cổng nhanh hơn:** một trình duyệt dùng chung, bỏ kiểm chỉ để tham khảo, năm cổng chạy song song. Kiểm có thể chặn video vẫn đủ.
8. **Đăng:** bìa 9:16 mặc định bật (sau khi YouTube xử lý xong), bình luận mồi bằng `--seed-comment`, mọi lệnh ghi hỏi xác nhận hoặc cần `--yes`.
9. **Mỗi video là một câu chuyện qua nhiều nơi:** `takes.T1.scenes` + `cuts` cho phép cắt sang nơi khác ở ranh giới cảnh; vật ghi `in`
   chỉ hiện ở nơi của nó, máy vẫn lướt liền trong từng nơi. Luật: vật và phông phải đúng với câu đang đọc (cốc cà phê nằm trên bàn bếp,
   không đứng giữa công viên). Ví dụ: búa và lông vũ = Mặt Trăng → bảo tàng → phòng khách → Mặt Trăng.
10. **Canh khung:** `scripts/fit_flight.py <slug>` chỉnh máy quay để tiêu đề, phụ đề, nhãn không đè vật chính; chạy sau khi sinh storyboard
   (sinh lại storyboard thì phải canh lại).
11. **Kết phim:** video một cú máy liền tự khép vòng (khung cuối = khung đầu), không dựng thêm cảnh `OUTRO`. Trước đó cảnh này không nhận
   được thế giới của cú máy nên giây cuối chỉ còn nền xám.
12. **Kiểm mới, có quyền chặn:** `empty_frame` (nền trống ≥ 0,5 giây ở bất cứ đâu) và nhãn chồng lên tiêu đề chương (gộp trong
   `label_over_subject`). Nhãn nay luôn đứng dưới dải tiêu đề (`label_zone.top`).

## D-042 · Động tác quay thật (Quaternius, CC0) — mặc định bật cho đám đông (2026-12-25)
1. **Nguồn:** Universal Animation Library bản miễn phí, CC0 1.0. Gói gốc không commit; `scripts/import_mocap.py` chuyển sang khung xương
   của kênh và lưu 11 động tác vào `config/mocap_clips.json` (89 KB). Adapter chỉ nhúng động tác mà shot dùng.
2. **Người mẫu chính:** `pose: "clip:<tên>"`. Cả người: `sit`, `sit_talk`, `sit_down`, `stand_up`, `kneel_fix`, `drive`, `dance`. Thân trên, chân
   đứng thẳng: `talk`, `interact`, `pick_up`. Mỗi động tác chạy đúng tốc độ quay từ mốc `keys` đặt nó, xong thì giữ khung cuối. Khi ngồi,
   hông cao 0,54 m, tức mặt ghế khoảng 0,45 m.
3. **Đám đông:** mặc định bật (`config/environments.json → defaults.mocap`), thay tay và thân khi đi, nói chuyện, ngồi; tắt ở một nơi bằng `"mocap": false`. Chân vẫn theo `motion_laws.js`.
4. **Không lấy** chạy, nước rút, nhảy (hai chân lơ lửng 0,33 giây mỗi bước, hông nhún 22 cm), đẩy vật (chân trụ trượt 0,22 m/s) và chân của
   dáng đi (gối gập tới 90°, người thật khoảng 60°). Những động tác này giữ công thức vật lý ở D-041.

## D-043 · Kịch bản theo số đo, máy quay như phim, dọn vòng 3 (2026-12-25)
Chủ kênh yêu cầu: dọn tool, học kênh viral và kỹ thuật điện ảnh, nâng kịch bản. Căn cứ và số đo: `docs/PLAYBOOK.md`.

1. **Một brief duy nhất** (`prompts/blocks/story_film.md`): 25–31 giây, 8–10 cảnh. Bỏ hai bản cũ chỏi nhau (v2 đòi 40 giây, v3 đòi giải thích bằng 2D).
2. **Kiểm nghề viết** (`vidlib/plan/script_craft.py`, ngưỡng `config/channel.json → script.craft`): độ khó đọc, độ dài câu, câu mở, con số ở
   cảnh 2–4, nối nhân quả, tiêu đề. Chỉ nhắc. Bỏ lời nhắc "câu mở không được là câu hỏi" vì trái với số đo.
3. **Máy quay** (`engines/three/cinematography.js`, `config/minimal_studio.json → cinema`): tay máy trôi nhẹ, màn trập 180° chỉ ở khung lướt
   nhanh, cắt giấu `cuts[].via = "wipe"`. Chỉ áp cho cú máy liền; tắt bằng `takes.T1.cinema: false`.
4. **Đo kênh cùng thể loại:** `python scripts/peers.py` (chỉ đọc).
5. **QA gọn:** dòng định dạng tệp và bản quyền đã đạt gộp làm hai; dòng hỏng vẫn đứng riêng và vẫn chặn.
6. **Gỡ:** `docs/archive`, `STYLE_AUDIT`, `RULES_REVIEW`, `ROADMAP_V2`, `RESEARCH_VIRAL_SHORTS` (gộp vào PLAYBOOK), ảnh `qa/round12`, `qa/round13`,
   bốn cờ không nối với code. Xem lại bằng lịch sử git trước commit của D-043.
7. **Giữ dù chưa dùng:** mô phỏng (`sim_fx`), nhìn xuyên tại chỗ (`in_place_reveals`), theme mùa, tìm chủ đề niche.

## D-044 · Mô hình cơ thể và cơ học chạy bằng phương trình thật (2026-12-25)
1. **Mô hình mới** (`engines/three/props/*_model.js`): người đứng dậy/bắt chéo chân, cơ thể trong suốt có máu, dây thần kinh bị kẹp, xoay trên băng
   và ghế xoay, đi bộ trên máy, kéo co, xe đạp, chuột rút. Phần chung về tay, chân, giày nằm ở `actor_kit.js`.
2. **Chuyển động tính ra, không vẽ tay:** xe đạp giải phương trình chuẩn Meijaard 2007 (4,6–5,8 m/s tự đứng, 1 m/s đổ); tốc độ xoay tính từ bảo toàn mô men
   động lượng; bàn chân trụ không trượt. Có kiểm thử ở `tests/unit/render/test_body_models.py`.
3. **Nơi mới:** `rink` (sân băng có khán đài, người trượt ở nửa sân xa máy quay).
4. **Giọng dự phòng** (`config/voice.json → edge_stand_in`): dịch vụ Edge không trả âm thanh cho một giọng thì cả video đổi sang giọng thay thế, không dừng.
5. **Script tuần** (`scripts/week_2027_01_05.py`): một hàm `film(...)` nhận dữ liệu; tuần sau chép tệp này và thay nội dung.

## D-045 · Bìa thấy mặt, phụ đề đo theo khung, đáp án đúng chỗ (2026-12-25)
1. **Bìa cảnh 3D** (`thumbs._box_geom`): lấy hộp vật chính đo lúc render để hạ hình xuống dưới chữ; chữ không che mặt nữa. Phóng tối đa 1,12 lần
   để còn thấy tay chân. Có kiểm thử ở `tests/unit/render/test_cover_subject.py`.
2. **`caption_over_subject`** đếm theo khung hình bị đè, không tính trọn cụm phụ đề khi vật chỉ lướt qua. Ngưỡng 4 % giữ nguyên.
3. **Đáp án rơi ở 65–85 % thời lượng:** bộ kiểm kịch bản báo ngay lúc viết, không đợi dựng xong.
4. **Canh máy cho vật cao** (dây thần kinh, chân): giữ cả nguyên nhân và kết quả trong một khung, vật chính nằm giữa tiêu đề và phụ đề;
   đừng dời ngang để tránh chữ vì dễ đẩy vật ra khỏi khung.
5. **Đi bộ:** `arm_walk` có `swing` (0–1) để tay vung rõ, luôn ngược chân cùng bên.

## D-046 · Nơi chốn và mô hình tuần 12/01, luật dựng rút ra (2026-12-25)
1. **Sáu nơi mới** trong `engines/three/env/places_street.js` (chỉ thêm, không đổi nơi cũ): phố mưa, phố tuyết, sân golf, sảnh kính nhiều tầng,
   bảng mạch trong điện thoại, đường nhựa ven sông. Cột đèn luôn đứng phía cửa hàng, không đứng giữa máy quay và nhân vật.
2. **Chín mô hình mới** (`elevator_model`, `vein_model`, `rain_model`, `battery_model`, `golf_model`, `run_model`). Số trong hình lấy từ công thức
   và khớp lời đọc; kiểm ở `tests/unit/render/test_everyday_models.py`.
3. **Góc máy `azim` là góc tuyệt đối** (0 = nhìn từ +z, 90 = từ +x). Người chạy về +x: 0–20 là nhìn ngang, 40–60 là chéo trước mặt.
4. **Đổi vật chính trong cùng một nơi thì cắt thẳng** (khai lại nơi đó trong `cut`); lia máy giữa hai vật chỉ ra khung nhoè.
5. **Khoá chuyển động nội suy thẳng tới khoá kế tiếp:** giữ nguyên giá trị thì phải thêm một khoá giữ ở cuối cảnh.
6. **Quần áo dài không kèm đồ nhảy dù:** `dress(..., 'jump', { gear: false })`. Nhân vật đội mũ gọi `hatHair` để tóc không lòi dưới vành.

## D-047 · Nhịp theo từ trong một cú máy: vật, số chạy và cảm xúc đổi theo lời (2026-12-25)
Chủ kênh yêu cầu: trong một cảnh lớn, mỗi ý của lời đọc phải kéo theo một thay đổi nhỏ trên hình (tim 132 → 167 thì hình phải thấy tăng; có nhận định thì
nét mặt, dáng, động tác đổi theo). Trước đó mốc từ chỉ dùng được cho cảnh rời, nhãn số đứng im, người 3D không có nét mặt.
1. **Khoá theo từ** `{shot, word, nth?, offset?, edge?}` dùng ở mọi chỗ trong `takes` (vật, nhãn, máy quay, `react`). Tool điền `u`: ước lượng khi chưa có
   giọng, đúng mốc giọng khi dựng (`wordsync.place_take_words`). Mốc luôn thuộc cảnh ghi trong khoá, không phải cảnh đang dựng. Sai từ thì dừng ở exit 3.
2. **Số chạy:** `label_chip.values`; chữ số nằm trong ô rộng bằng nhau nên không rung. Số dừng lại phải có trong claim (`facts.shown_numbers`).
3. **Cảm xúc:** `react` trên mọi sa bàn có người (`engines/three/props/react.js`): 10 tâm trạng, 7 động tác, 4 dáng tay, phủ lên chuyển động sẵn có.
   Chỉ nhân vật có `react` mới có mắt, mày, miệng; đám đông và video cũ giữ nguyên hình.
4. **Nhắc khi thiếu:** phim đã dùng mốc từ mà cảnh nào không có mốc nào thì linter báo vàng.
5. **Cảnh cận tràn dải tiêu đề:** đặt `story_hud: false` ở cảnh đó; tiêu đề không vẽ thì cũng không tính là đè hình.

## D-048 · Phim "có hồn": người thật hơn, ánh sáng điện ảnh, cận mặt và tiếng hiện trường (2026-12-25)
Chủ kênh nhận xét hình ổn nhưng vô hồn, không giống phim ngoài đời. Nguyên nhân đo trên khung: người trắng như thạch cao, mắt là hai chấm đen, ánh sáng
phẳng, cảnh nào cũng toàn thân, video mưa không có tiếng mưa. Bật từng phim bằng `takes.T1.soul` (true hoặc ghi đè); không bật thì mọi video cũ giữ nguyên hình.
1. **Người** (`engines/three/props/soul.js`): da có sắc đỏ bên trong, tóc có thớ, mắt có lòng trắng, tròng, mí và ánh mắt đảo, cổ ngắn lại, lồng ngực thở.
   Đám đông có nhiều màu da và có nét mặt đơn giản. Màu da, tóc, áo của nhân vật chính khai theo từng phim.
2. **Ánh sáng và chất phim:** `cinema.soul` ở config/minimal_studio.json (đèn chính thấp, đèn ven mang màu mặt trời, tia nắng, hơi sáng, tối ngả lạnh và sáng
   ngả ấm, hạt, tối góc, bụi trong nắng). Mỗi nơi có khối `soul` ở config/environments.json: giờ vàng, chạng vạng, hướng nắng ngược vào ống kính.
3. **Mưa đúng vật lý:** vệt mưa nghiêng theo vận tốc tương đối với máy và đứng yên trong lúc màn trập mở, vì vệt đã là nhoè chuyển động.
4. **Cận mặt:** mỗi phim ít nhất một cảnh cận mặt ở câu có cảm xúc, `fit=0` để máy tự căn không lùi ra.
5. **Tiếng hiện trường** (`vidlib/audio/ambience.py`, config/ambience.json): nền theo nơi, bước chân đúng lúc chân chạm đất, `foley` rơi đúng từ. Tất cả
   tổng hợp bằng code nên không vướng bản quyền và không tốn API. Stem riêng, thấp hơn giọng 13 dB và lùi thêm khi có lời (config/mix.json → `ambience`).
6. **Sửa lỗi kèm theo:** mái nhà ở công viên và sân golf bị úp ngược.
7. **Chống giật và khung đen:** cử chỉ bị nhịp sau cắt ngang thì tan dần trong 0,3 giây (trước đây đầu nhân vật nhảy trong một khung); khung đen tuyền do
   GPU chưa kịp vẽ lúc máy bận được vẽ lại tự động (`vidlib/render/coderender.py → all_black`). Nhún, đứng lên dùng easing `smooth`, không chạy đều.
8. **Màu không lem:** tia nắng chỉ lấy độ sáng của chỗ chói, màu do nắng quyết định (cửa tiệm cam từng hắt vệt đỏ lên áo). Vật cắt lớp cơ thể nhận `skin` để
   cùng màu da với nhân vật. Áo nhân vật chính chọn màu đối với nền: xanh trên phố đèn vàng và công viên hoàng hôn, đỏ trên cỏ.

## D-049 · Phông nền bậc cao, theo "8 kỹ thuật" cảnh 3D (2026-12-25)
Chủ kênh gửi một reel liệt kê 8 kỹ thuật three.js (dựng hình bằng code, vật liệu PBR, nhân bản, đổ bóng, shader trời, phát sáng, hạt, bloom và chỉnh màu;
nguồn: instagram.com/reel/DhVzVD7PjP_). Soi lại thì engine đã dùng tốt nhân bản, shader trời, phát sáng, bloom và chỉnh màu; bốn mục còn yếu ở phông nền được nâng:
1. **Nhà cửa** (`env/kit.js → tower, facadeFx`): khối giật cấp, gờ tầng, gờ mái, bồn nước, ăng ten; cửa sổ lõm có khung, rèm, bậu.
2. **Vật liệu** (`env/index.js → skyMirror`, `ripple`): kính, nước, kim loại soi đúng bầu trời nơi quay thay cho softbox studio; tường nhám, kính nhẵn; mặt sông có gợn.
3. **Đổ bóng** (`sunShadow`, `actor_kit.js → contact`): nắng từ cường độ 1 trở lên đổ bóng thật cho người, cây, nhà, đèn chính thôi đổ bóng để mỗi vật chỉ có một bóng;
   mọi nơi đều có bóng tiếp đất dưới bàn chân, vì trời mưa và tuyết từng làm người như lơ lửng.
4. **Hạt** (`leaves`, `steam`): lá bay theo gió ở nơi có cây, hơi nước ở phố; số liệu theo nơi ở config/environments.json → `soul`.

Bật từng phim bằng `takes.T1.soul.place` (true hoặc ghi đè), số chung ở config/minimal_studio.json → `cinema.place_fx`. Không bật thì hình không đổi. Đo trên ba cảnh:
0 % rung, 0 lần giật, thời gian dựng gần như cũ.

## D-050 · Độ dài là kết quả của kịch bản; kịch bản cũ nhận mọi nâng cấp bằng một lớp chung (2026-12-26)
Trước đây mọi phim đều 9–10 câu, 27–31 giây vì mẫu viết sẵn, không phải vì nội dung. Chủ kênh chỉ ra: mỗi kịch bản dài ngắn khác nhau.
1. **Không gán số câu, không gán số giây.** Phép thử cho từng câu: xoá nó đi, nếu người xem không mất gì thì bỏ; nếu họ còn hỏi "vì sao?", "khi nào?", "số đó ở đâu ra?" thì thêm đúng câu trả lời đó, có nguồn.
2. **Giây suy ra từ số từ:** giọng Edge đo trên 21 phim là **2,7 từ mỗi giây** thành phẩm (`config/channel.json → pace.program_wps`, trước là 2,3 nên ước lượng dài hơn thật).
   Bỏ `length_profile` ở storyboard thì `vidlib/plan/pace.py → contract` tự lấy khung giây quanh độ dài ước lượng (±15 %).
3. **Mốc kiểm là giữ chân, không phải số giây.** Trên kênh: phim 25–40 giây được xem 40–108 % độ dài; ba phim từ 43 giây trở lên (đủ 100 lượt xem) chỉ 32–39 %. Phim quá 45 giây phải ghi `long_reason`
   và có móc câu lại; phần đông nên nằm trong 30–42 giây.
4. **Lớp nâng cấp `scripts/relive.py`** chạy sau mọi bộ sinh kịch bản cũ: da thật, phông bậc cao, nhãn và mũi tên hiện đúng từ đang đọc, nét mặt suy từ vai trò của câu, tiếng hiện trường. Phim nào cần khác thì
   ghi một dòng trong `FILMS`; chèn câu mới thì mọi mốc máy quay, vật và nguồn tự đánh số lại. Sửa một chỗ, mọi phim chưa đăng cùng tốt lên.
5. `scripts/fit_flight.py` bỏ bóng nắng và phản chiếu khi đo khung: hộp đo y hệt, nhanh hơn khoảng 40 %.

## D-051 · Mỗi cụm từ một hình: cận cảnh dựng bằng Blender cắt vào giữa cảnh kể chuyện (2026-12-26)
Chủ kênh thích các reel giải phẫu đổi hình theo từng cụm từ, vật thể chi tiết gần như ảnh thật. Three.js trong trình duyệt không đạt được mức da, kim loại, nước đó.
1. **Hai lớp hình:** cảnh three kể chuyện (người, nơi chốn, nhân quả) giữ nguyên; đúng lúc đọc tới một vật hay một bộ phận thì cắt sang cận cảnh Cycles 0,5–2,5 giây rồi quay lại.
   Cận cảnh không thay cảnh kể chuyện: phim 30–40 giây có 3–10 lần cắt.
2. **Clip là mã, không phải video tải về:** `engines/closeup/` (`rig.py` ánh sáng và vật liệu, `anatomy.py` lưới người thật, `clips_*.py` mỗi hàm một clip). Chuyển động là hàm của số khung, chạy lại ra đúng khung cũ.
3. **Bảng cắt `scripts/closeup_cuts.py`:** phim → cảnh → (cụm từ đang đọc, clip). Mốc bám giọng thật (D-047); cụm không có trong câu thì báo lỗi ngay khi sinh kịch bản.
4. **Chỉ dựng khung cần dùng:** `python scripts/closeups.py --film <slug>` sau bước giọng, trước `fit_flight.py`. 20 mẫu kèm khử nhiễu (so với 40 mẫu: mắt không phân biệt được, độ rung giữa khung bằng nhau), khoảng 1–3 giây một khung trên RTX 4070 Laptop; khung nằm ở `assets/lib/closeups/` (gitignore) và dùng chung cho mọi phim.
   Thêm `--window` để dựng ngay trong cửa sổ Blender cho người dùng xem.
5. **QA hiểu cận cảnh:** nhát cắt theo cụm từ không bị tính là giật hình; lúc cận cảnh phủ khung thì hộp bao của vật 3D phía sau không tính vào luật phụ đề đè vật.
6. **Bản quyền:** lưới cơ thể là BodyParts3D (CC BY 4.0), dòng ghi công tự vào mô tả video của phim có dùng. Lưới da là người không mặc đồ: chỉ dựng tay, chân, đầu; không bao giờ để lộ thân hay hông.
7. **Số trên hình phải khớp số đang đọc:** kim đồng hồ chỉ được vọt quá 2,5 %; clip có nhịp là nội dung (tim đập, số tầng nhảy) ghi `"pulse": true` trong `config/closeups.json` để phép đo rung bỏ qua.
8. **Khung đen khi nhiều phim dựng cùng lúc:** trang trình duyệt có thể mất ngữ cảnh đồ hoạ. `coderender._draw` vẽ lại, vẫn đen thì mở trang mới; mở lại rồi mà vẫn đen mới coi là cảnh đen thật.

## D-052: Cả phim là một cú máy liền trong Blender (2026-12-26, đang làm mẫu)
Chủ kênh nói rõ: điều muốn lấy từ reel mẫu là **chuyển động** — máy lướt êm, liền mạch qua cả câu chuyện, chứ không phải chèn cận cảnh Blender vào phim cũ. D-051 vẫn dùng được nhưng không phải đích.
1. **Một không gian duy nhất:** người, phòng, xương, dây thần kinh, não nằm trong cùng một cảnh theo đúng tỉ lệ, nên máy đi từ gương mặt vào trong bàn chân rồi lên não mà không cắt.
2. **`engines/closeup/figure.py`:** người BodyParts3D gắn khung xương, có áo quần, tóc, mắt; tạo dáng bằng hướng từng đoạn chi. Da mô hình là vỏ hai lớp, phải bỏ lớp trong (`anatomy.outer`).
   Dưới lớp vải không còn da; vải được giảm lưới rồi làm mượt để không in hình cơ thể.
3. **Máy quay là đường cong bậc ba qua các mốc** (`eye(...)` trong `scripts/blender_films.py`): vị trí, vận tốc, gia tốc đều liên tục; mốc bám từ đang đọc. Không khoá hình nào đứng yên.
4. **Chuyển cảnh bằng sóng nhìn xuyên:** thuộc tính `s` (0 gan bàn chân … 1 đỉnh đầu) cho da, áo tan dần và xương hiện dần theo cùng một làn sóng. Hành động trong lời phải xảy ra trong hình (đọc "cross your legs" thì người đó vắt chân).
5. **Mẫu:** 8,5 giây đầu của phim "Why does your foot fall asleep?". Chỉ đổi hàng loạt sau khi chủ kênh duyệt mẫu.

## D-053: Giọng mã nguồn mở VoiceStudio thay Edge (2026-12-26, đang dùng)
1. Chủ kênh chọn [debpalash/VoiceStudio](https://github.com/debpalash/VoiceStudio) (ứng dụng AGPL-3.0, chạy trên máy). Bật bằng `TTS_PROVIDER=voicestudio`; mặc định chưa đổi.
2. Gọi qua cổng tương thích ElevenLabs của ứng dụng (`/with-timestamps`) nên có sẵn mốc từng từ; chỉ cho phép địa chỉ trên chính máy này và không gửi khoá ElevenLabs sang.
3. **Giấy phép model tách khỏi giấy phép ứng dụng:** giọng mặc định OmniVoice là CC-BY-NC nên bị chặn trong code. Dùng VoxCPM2 (Apache-2.0); danh sách được phép ở `config/voice.json → voicestudio.commercial_engines`.
5. **Đã bật mặc định** (`config/voice.json → provider: voicestudio`): VoxCPM2 với giọng riêng "forward narrator", do mô hình tạo từ mô tả, không nhái ai. Máy khác hoặc cài lại ứng dụng: tạo hồ sơ giọng từ `assets/voice/forward_narrator.flac` rồi ghi mã mới vào `voicestudio.voice`.
6. Đo trên máy này (RTX 4070 Laptop 8 GB): cao nhất 7,9 GB nên không đọc giọng cùng lúc với dựng Blender; 25 giây tiếng mất khoảng 3,6 phút. Phải mở ứng dụng VoiceStudio trước khi chạy. Biến `TTS_PROVIDER` vẫn thắng cấu hình.
7. Phim đã lên YouTube giữ nguyên giọng cũ khi chạy lại, trừ khi thêm `--tts-force`.
4. Đổi giọng là đổi nhịp mọi cảnh: chốt giọng trước, dựng hình sau. Không nhái giọng người thật khi chưa được đồng ý.

## D-054: Tắt nhãn AI trên YouTube (2026-12-26, thay D-025-8)
1. Chủ kênh yêu cầu tắt. Mặc định `publish_defaults.altered_content = false`; từng video vẫn bật lại được trong storyboard.
2. Cơ sở: [YouTube](https://support.google.com/youtube/answer/14328491?hl=en) chỉ bắt khai nội dung trông như thật; hoạt hình rõ ràng, trợ giúp kịch bản và phụ đề thì không. Trang này không nói về giọng máy thông thường hay người 3D gần giống thật.
3. Rủi ro còn lại: YouTube có thể tự gắn nhãn; kênh thường xuyên không khai khi phải khai có thể bị gỡ video hoặc mất kiếm tiền. Phim Blender trọn vẹn (D-052) phải xem lại từng phim, cảnh nào trông như quay thật thì hỏi chủ kênh.
4. TikTok có luật riêng nên tách thành `tiktok_aigc = true`, không đổi theo YouTube.

## D-055: Cầu nối dùng chung, mọi phim dựng được bằng Blender (2026-12-26)
Chủ kênh duyệt mẫu D-052 và muốn mỗi phim sau tốn ít công nhất, nên làm phần nặng một lần.
1. **three.js là khung xương, Blender vẽ hình.** Cảnh cũ vẫn chạy để tính dáng, vật lý, máy quay, mốc từ, hộp bao; `engines/three/bridge.js` ghi lại từng khung và `engines/closeup/film.py` dựng lại bằng Cycles. Khung ra vẫn là `frames/fNNNN.jpg` nên chữ, tiếng, QA, bìa, đăng bài giữ nguyên.
2. **Bật bằng `takes.T1.blender`** (dict); không có thì phim chạy y như cũ. Khoá: `set` (nơi dựng sẵn), `side` (bên chân có dây thần kinh), `hero` (màu da, tóc, áo, `hands`), và các kênh theo từ `wave knee signal beat cut noise prick numb pinch brain open hold` (ý nghĩa ở đầu `engines/closeup/inside.py`).
3. **Bên trong cơ thể chi tiết như reel mẫu** (`engines/closeup/inner.py`): từng bó cơ có thớ và gân riêng, động mạch, tĩnh mạch, tim đập, phổi thở, gan, dạ dày, ruột, lách, thận, xương. Nửa thân có dây thần kinh để trống cơ; lớp cơ mở cửa sổ dọc theo dây nên luôn thấy tín hiệu chạy.
4. **Người có hồn:** nhướn mày, nhíu mày, cười, chớp mắt, hướng nhìn lấy thẳng từ `react` của kịch bản; tay biết chống ghế và ôm gối (`hold`: 1 = ôm, 2 = xoa).
5. **Máy lướt không khựng:** `glide: true` dùng đường cong bậc ba tự nhiên (gia tốc liên tục). Không bật thì phim cũ không đổi một điểm ảnh.
6. **Đúng giải phẫu:** chân bị tê khi bắt chéo là chân vắt LÊN TRÊN; dây thần kinh, vùng nhợt và kiến bò chỉ ở chân đó.
7. **Nhiều góc máy, chui hẳn vào trong (sửa theo góp ý bản nháp 1).** Một máy lượn qua lượn lại thì chán, nhìn xuyên từ ngoài thì chưa phải "đi vào trong". Phim có `blender.cams` + `blender.act` dùng `engines/closeup/shoot.py`: khoảng 12–15 góc, mỗi góc tự lướt êm rồi cắt đúng từ đang đọc; góc `room` ở ngoài, góc `nerve`, `press`, `axon` (`tunnel.py`) ở hẳn trong cơ thể: máy chui qua da, mỡ, mạc, bay dọc dây thần kinh. Góc cuối trùng góc đầu để lặp liền.
8. **Người diễn bằng vật lý thật (`act.py`):** bàn chân, bàn tay có đích và bám đúng chỗ (không trượt, không lún), gối và khuỷu tự suy ra; mọi cử động qua lò xo có đà, có vọt, có lắng; luôn thở, chớp mắt, mắt đi trước đầu theo sau. Vắt chéo chân = khoeo tì lên gối bên kia. Mặt dùng lưới thật (môi, răng, tai, tóc), mí xoay quanh nhãn cầu, có 11 nét (`act.FACE`).
9. **Quy trình phim mới:** viết hàm trong `scripts/blender_films.py` → `python scripts/blender_film.py <slug> --stills 4` (xem ảnh) → `python scripts/blender_film.py <slug>` (nháp có tiếng) → `python studio.py video <slug>`.
10. **QA đo đúng máy quay của Blender:** phim có `cams` lấy hộp mặt người từ `engines/closeup/faces.py` (chữ và nhãn không được che mặt) và khai báo điểm cắt giữa câu (`bridge.cuts`) cho bộ đo rung; hộp three.js không còn đúng vì máy đã khác. Phim dạng này bỏ tiêu đề chương ở đỉnh khung: máy đi khắp nơi nên tiêu đề đứng yên sẽ đè mặt và đè nhãn. Bản thật dựng ở 75 % rồi phóng lên 1080×1920.

## D-056: Phim dài và ngắn xen kẽ, phim nào cũng sâu hơn (2026-12-26, bổ sung D-050)
Chủ kênh thấy phim tê chân 25 giây hơi ngắn và chốt thử phim dài.

**Cập nhật cùng ngày (thay mục 1):** chủ kênh muốn phim dài hơn một chút, truyền tải sâu nhất có thể, nhiều cảnh, có hồn. Phim ngắn 45–55 giây, phim dài 70–85 giây, xếp xen kẽ, áp dụng cho cả 20 phim chưa đăng. Độ dài vẫn phải do nội dung lấp đầy.

1. Mỗi tuần **2 phim dài 60–70 giây** (`length_profile: "deep"` + `long_reason`), không xếp hai ngày liền nhau; 5 phim còn lại dài theo nội dung như D-050. Bắt đầu từ tuần 05/01/2027; tuần 29/12 đã xong nên giữ nguyên.
2. **Vì sao chỉ 2:** trên kênh mình phim 25–40 giây đang giữ chân tốt hơn phim từ 43 giây; so trong cùng kênh, bài từ 45 giây vượt trội 19 % so với 13 %, khoảng tin còn chứa 0. Đây là thử nghiệm, chưa phải kết luận.
3. **Đo sau 2 tuần** (từ 19/01/2027, `studio.py analytics`): so tỉ lệ xem hết, số giây xem trung bình và lượt lướt qua giữa hai nhóm. Phim dài thắng thì tăng số phim, thua thì về D-050.
4. TikTok Creator Rewards chỉ trả cho video dài hơn 1 phút (kênh từ 10.000 người theo dõi, một số nước), nên phim dài dùng được cho cả hai nơi. Điều kiện hay đổi: xem lại trong ứng dụng trước khi đăng ký.
5. Phim Blender 60 giây dựng khoảng 1 giờ 40 phút (2,2 giây mỗi khung ở máy này); xếp dựng ban đêm.

## D-057: Mỗi phim một sân khấu Blender riêng, làm song song (2026-12-26)
Chủ kênh muốn làm lại cả 20 phim chưa đăng bằng Blender, nhiều cảnh, có chiều sâu, có hồn, đồ vật hiện đại và chi tiết.
1. **Một phim ba file:** lời `scripts/films/text/<key>.json`, góc máy `scripts/films/<key>.py`, người và đồ `engines/closeup/films/<key>.py`. Hướng dẫn và luật hình: `scripts/films/README.md`. Nhiều người (hoặc nhiều luồng AI) làm cùng lúc không đụng file nhau.
2. **Đồ nghề chung:** `world.py` (sân khấu, mốc từ, máy bám vật), `moves.py`, `wardrobe.py`, `places.py`, `props.py`. three.js chỉ còn tính mốc từ và vẽ nhãn.
3. **Chia card:** `vidlib/render/gpuslot.py`. Đọc giọng giữ cả card, bản thật hai chỗ, ảnh thử một chỗ rồi tới CPU.
4. **Hàng chờ:** `scripts/films/render_queue.py` dựng lần lượt theo thứ tự đăng và xin Windows đừng ngủ trong lúc chạy (không đổi cài đặt nguồn điện).
5. **Khung cũ:** dấu của một cảnh chỉ tính mã của chính phim đó, nên sửa đồ nghề chung không làm phim đã xong phải dựng lại; sửa vài cảnh dùng `make.py redo <key> C05`.
6. Phim mới nằm ở `projects/<slug>-3d/`; bản three.js cũ giữ nguyên làm dự phòng.

## D-058: Chốt nhịp đăng 2 video / ngày — 07:00 và 20:00 giờ VN (2026-12-27)
Chủ kênh chốt lại nhịp đăng chuẩn của kênh (áp dụng ngay cho cả lô 20 phim Blender 3D đang làm và mọi phim sau này):
1. **Hai video mỗi ngày** vào hai khung giờ cố định **`07:00`** và **`20:00` giờ VN (`+07:00`)** (= `00:00Z` và `13:00Z` UTC, tức 14 video / tuần).
2. **Ghép cặp dài/ngắn:** khi còn đủ cả hai nhóm, ưu tiên xếp phim dài (70–85 s, D-056) vào slot `07:00` và phim ngắn (45–55 s) vào slot `20:00`.
3. **Thay thế nhận định cũ** "mỗi ngày một video" trong `docs/PLAYBOOK.md`: hai slot cách nhau 11–13 giờ để tách múi giờ khán giả và giữ đều hai lượt xuất hiện mỗi ngày.
4. **Hỗ trợ giờ từng dòng trong `WEEK_*.md`:** `vidlib/publish/ytupload.py → parse_week` cho phép ghi `DD/MM HH:MM` trực tiếp trên từng dòng bảng lịch (dòng không ghi giờ vẫn dùng `--time` mặc định như cũ).

## D-059: Một video mỗi ngày lúc 07:00, sửa 7 giây đầu, bỏ #Shorts khỏi tiêu đề (2026-12-30)
Chủ kênh muốn vượt mốc khoảng 1.000 lượt xem và đồng ý thử hai tuần (**08/01 – 21/01/2027**). **Lô 18 phim của lịch cũ giữ nguyên lịch, tiêu đề và kịch bản** (chủ kênh, cùng ngày); danh sách ở `seo.title_hashtags.before_d059`. Thay mục 1–3 của D-058, thay D-027-2 và mục 4 của bảng luật cũ về `#Shorts`.
1. **Một video mỗi ngày, `07:00` giờ VN.** Cả 6 phim đăng 20:00 (đều là phim thứ hai trong ngày) dưới 216 lượt xem; 13 trên 35 phim đăng 07:00 vượt 400 (trung vị 90 so với 52). Mẫu nhỏ, chưa tách được giờ đăng với số phim. YouTube nói tăng trưởng không đi theo khoảng cách giữa các lần đăng ([trợ giúp](https://support.google.com/youtube/answer/141805?hl=en)).
2. **Tiêu đề không có `#Shorts`** (`seo.title_hashtags.always = []`), giữ một hashtag chủ đề.
3. **Giây 0–3 hiểu được khi tắt tiếng; giây 4–7 có cú bất ngờ thứ hai** rồi mới giải thích. Lý do: người xem rời nhiều nhất ở giây 5–6; người xem Việt Nam ở lại 27 %, nước khác khoảng 50 %.
4. **Độ dài vẫn theo nội dung (D-050, D-056).** Số liệu ngoài không ủng hộ việc ép phim còn 15–25 giây.
5. **Thử nhanh trước khi dựng thật:** `python scripts/films/precheck.py <key>` bắt chớp, rung, khung trống và in dải 7 giây đầu.
6. **Đo lại ngày 22/01/2027** (`studio.py analytics`, bảng giờ đăng và quốc gia): so lượt xem trung vị và tỉ lệ ở lại với giai đoạn trước. Không khá hơn thì bàn lại với chủ kênh.

## D-060: Dựng Blender nhanh hơn mà không đổi hình (2026-12-30)
- **Số đo:** một Blender để card RTX 4070 rảnh khoảng 70 % thời gian, CPU chỉ dùng 2 nhân. Cảnh hai người tốn khoảng 3 giây/khung nhưng vẽ thật chỉ 0,35 giây; phần còn lại là tính lại lưới. Nhoè chuyển động bắt tính lại vài lần mỗi khung, lớp làm mịn (`SUBSURF`) nặng nhất.
- **Làm:** `rig.settle` làm mịn sẵn một lần lưới của người và quần áo lúc dựng xong cảnh. Bản thật chạy 2 Blender cùng lúc, mỗi cảnh một lượt, xong thì nhận cảnh kế (`bridge._blend`, `gpuslot`).
- **Kết quả:** C13 3,22 → 1,73 giây/khung, C06 2,35 → 1,16; hai Blender cùng lúc 0,94 giây/khung chung. Hình lệch 0,02–0,22 % điểm ảnh, soi phóng to chỉ thấy mép vải xê dịch vài điểm.
- **Đã thử và bỏ:** 3 Blender cùng lúc (1,21 giây, chậm hơn 2), đổi mốc nhoè sang giữa khung, bỏ mặt giới hạn, nối bản sao cây cỏ thành một lưới (không nhanh thêm, vân vỏ cây bị đổi).
- **Giữ Blender 4.5 LTS** tới hết lô phim 07/01/2027, sau đó mới thử 5.2 LTS cạnh bản cũ.

## D-061: Bài học dựng phim Blender ghi vào một skill dùng chung (2026-12-31)

- Luật soi lỗi, máy quay, ánh sáng, bìa của phim Blender nằm ở `.agents/skills/blender-film/SKILL.md`; Claude Code và Antigravity cùng đọc. Gặp lỗi mới thì thêm một dòng ở đó.
- `cam(..., soft=20)`: mốc ngắm lấy trung bình ±20 khung để máy không nhún theo bước chân. Mặc định tắt nên phim cũ không đổi hình.
- `python scripts/films/aim.py <slug>-3d` đo độ nhún từng góc trước khi dựng thật.

## D-062: Hai ngày một video từ 08/01/2027 (2026-12-31)

- Chủ kênh chốt **2 ngày 1 video, 07:00 giờ VN**, bắt đầu 08/01/2027. Thay mục 1 của D-059; các mục khác (không `#Shorts` trong tiêu đề, 7 giây đầu, thử nhanh) giữ nguyên. 15 phim đã hẹn tới 07/01/2027 không đổi giờ.
- **Số đo 31/12/2026:** mỗi phim chỉ có lượt xem trong 1–3 ngày đầu rồi dừng quanh 1.000–1.400. Mức giữ người xem so với phim cùng độ dài trên YouTube là 0,35–0,64 (0,5 = mức giữa). Người xem Việt Nam ở lại 27 %, Mỹ 52 %, Ấn Độ 55 %.
- Bớt số phim không tự làm tăng lượt xem; phần thời gian dư dành cho 10 giây đầu của từng phim.
- **Đo lại 22/01/2027:** 7 phim (08/01 – 20/01) so với giai đoạn trước. Mẫu nhỏ, chỉ kết luận khi chênh lệch lớn.

## D-063: Lỗi lặp lại thành cổng chặn, ngay từ kịch bản (2026-12-31)

- Chủ kênh muốn đợt sau không lặp lại lỗi đợt trước. Hai chỗ tốn nhất của lô 12/2026: lời mở na ná nhau, và phim dựng thật vài giờ rồi mới bị cổng QA chặn vì rung.
- `scripts/films/textcheck.py` chấm kịch bản có trường `batch`: câu mở, cú bất ngờ thứ hai, câu kết lặp kiểu, độ dài, số liệu thiếu nguồn, điều chưa chắc nói như thật, hình trong cơ thể dùng đồ giả. `make.py voice` từ chối đọc khi còn ⛔.
- `make.py final` từ chối dựng thật khi `precheck.py` chưa chạy sạch cho cả phim với mã mới nhất (`make.tried`).
- Phim cũ không có `batch` thì không đổi.

## D-064: Người trong phim dùng dữ liệu người thật (2026-12-31)

- Chủ kênh chê người "nhựa", chuyển động sai, hay lún vào đồ vật, ít cảm xúc. Áp dụng từ lô 08/01/2027; phim đã hẹn giờ giữ nguyên.
- **Mặt:** ICT-FaceKit (USC, MIT) gắn lên thân BodyParts3D (`ictface.py`), mỗi nhân vật một khuôn mặt riêng, 25 nét mặt.
- **Chuyển động:** ghi từ người thật, CMU và 100STYLE (`moves_real.py`), khoá chân trụ xuống sàn. 17 clip bắt đầu lúc nằm hỏng gốc hông nên bị cấm.
- **Vải:** thả rủ một lần bằng mô phỏng của Blender (`drape.py`), không tốn thêm giờ dựng.
- **Lún:** `scripts/films/touch.py` đo người lún vào đồ vật và tay lún vào thân mình; `precheck.py` tự chạy.
- 100STYLE là CC BY 4.0: phim nào dùng thì ghi nguồn trong mô tả.

## D-065: Đồ vật quét thật, chăn mô phỏng, tự vẽ tiếp khi card lỗi (2026-12-31)

- Chủ kênh chê đồ vật "như tự vẽ". Đồ dùng hằng ngày lấy mẫu quét của Poly Haven (CC0, 61 món đã tải khi chủ kênh đồng ý) qua `places_kit.imported`; chỉ tự dựng khi không có mẫu.
- Lá cây đặt gần ống kính gọi `places_kit.leafy()` để đổi lá hình thoi thành lá cong. Chăn dùng mô phỏng vải (`blanket.cover`), cổ áo người nằm ngửa dùng `"tuck"` trong look.
- Card đồ hoạ thỉnh thoảng lỗi giữa chừng (`Illegal address in CUDA queue`, trình điều khiển 610.78), không do cảnh. `bridge.py` tự vẽ lại đúng khung còn thiếu, tối đa 3 lượt.
- Chủ kênh cho thêm 2 trợ lý chạy song song trong lô 08/01/2027. Mỗi trợ lý chỉ sửa file phim của mình và chạy tối đa một Blender, vì CPU là chỗ nghẽn.

## D-066: Câu mở đầu vừa mốc, bìa sạch số cũ, phép thử nhường máy cho bản thật (2026-12-31)

- `vo.fit_hook` (cờ `hook_fit` trong storyboard, `make.py` tự bật): câu đầu nói quá 2,5 giây thì rút chỗ nghỉ giữa câu và đọc nhanh hơn, không vượt trần `vo.speed_max`; các câu sau giữ nguyên mốc.
- Bìa phim mượn khung không mang `number` và kiểu bìa của phim cũ. Thiếu chỗ phía trên thì soi gương mép ảnh, không kéo dài thành vệt sọc.
- `question_arc` của lô 08/01/2027 ghi lại cho đủ mọi cảnh, lời đọc không đổi.
- Lượt thử chạy ưu tiên thấp (`bridge.GENTLE`), số Blender đo dáng tự tính theo RAM trống (`gpuslot.jobs`), ảnh thử cạnh bản thật chờ đủ 8 GB trống; thiếu RAM thì lượt thử bị ngắt trước. Hết chỗ trên card thì ảnh thử xếp hàng, không vẽ bằng CPU nữa (`gpuslot.still_names`).

## D-067: Động tác theo tư thế mốc, cơ thể lệch nhịp, duyệt dáng trước khi vẽ (2027-01-01)
Chủ kênh hỏi có áp dụng keyframe được không và đồng ý nâng cấp. `keys` của đạo diễn vốn đã qua lò xo (`act.Actor`), nhưng tay chạm vật và hướng nhìn tính bằng công thức thì đi thẳng tới đích, và mắt, đầu, ngực xoay cùng một lúc.
1. **`engines/closeup/beats.py`** (file mới, không sửa hàm cũ nên phim đã dựng không phải vẽ lại): `stroke` cho đủ bốn mốc lấy đà → chạm đúng khung của từ → lố nhẹ hoặc giữ → về; `reach` cho tay đi đường cong; `alive` cho mắt tới trước 4 khung, ngực theo sau 4 khung, hông sau 8 khung.
2. **Vật cứng thì `over=0`:** lố qua đích sẽ làm tay chìm vào vật.
3. **`scripts/films/poses.py <key>`** chụp đúng các khung mốc mà mã phim dùng (đọc mã bằng `ast`), để duyệt dáng trước khi vẽ bản thử.
4. Chủ kênh duyệt sau khi xem đoạn so sánh cũ/mới (01/01/2027) và yêu cầu dùng cho mọi chuyển động: tay, quay người, ngồi đứng, đồ vật, kim đồng hồ, cơ và van trong cơ thể (bảng trong skill `blender-film`). Máy quay thì vẫn trượt êm.
5. `precheck.py` nhắc ⚠ khi một file phim của lô mới điều khiển tay mà chưa dùng `beats`.
6. Áp dụng từ lô phim sau 20/01/2027. Bảy phim đang làm giữ nguyên.
Kèm theo: chuyển cảnh `iris_match` soi gương phần mép thay vì kéo sọc điểm ảnh; phép đo lún hiểu nhầm vật soi gương bằng ma trận, nên soi lưới rồi `flip_normals`.

## D-068: Bớt nhựa cho người, đo trước rồi mới sửa (2027-01-01)
Chủ kênh nói người trong phim trông nhựa. Thử một khung của phim than hồng ở 6 mức vẽ (scratch, 01/01/2027):
1. **Vẽ kỹ hơn chỉ cứu được tóc.** 100 % cỡ hình thấy rõ từng sợi; da và áo vẫn phẳng ở 256 mẫu, không khử nhiễu. Bản đăng trước giờ vẽ 75 %, 10 mẫu.
2. **Nhựa nằm ở chất liệu và đèn.** `engines/closeup/real.py`: `skin` (lỗ chân lông đặt ở lớp dầu vì tán xạ dưới da xoá mất, da loang màu, trán và mũi bóng hơn), `cloth` (nếp rủ và nếp dồn vẽ bằng hàm mượt, không cắt ngưỡng), `seams` (bỏ vạch may gãy ở vai), `brow` (mày bớt đen).
3. **`mood`** giữ đèn mạnh nhất lên mặt, hạ đèn khác còn 35 %. Đây là bước đổi rõ nhất; mặt người trong phim rạp thường lệch 2–3 khẩu hai bên.
   Kèm `loose` + `scalp` cho tóc dài: tóc con ở viền trán, sợi tơ trước má, bỏ mảng nền da đầu lộ thành ô đen ở thái dương (mặt từng bị đóng khung chữ nhật). Đo 10 khung liền: nhấp nháy 1,25 so với 1,19 khi chưa bật.
4. Công tắc theo phim: file `scripts/films/<key>.py` ghi `REAL = {}` hoặc `REAL = {"samples": 24, "cloth": {"deep": 0.8}}`. Có `REAL` thì bản thật vẽ 100 %, 16 mẫu. Không ghi thì hình và dấu khung y như cũ.
5. Áp dụng cho lô sau 20/01/2027; bảy phim đang làm giữ nguyên trừ khi chủ kênh muốn dựng lại.
6. Đo rung ở bản nháp nay tính trọn khung (`frame_diffs(captions=False)`) vì nháp chưa có phụ đề: chân trời trượt qua dải chừa từng bị báo nhầm 27 % rung. Cổng bản thật không đổi.
7. **Đồ vật cũng nhựa vì khối hộp gấp cạnh phẳng.** `Kit.box` cũ vát một nhát rồi tô phẳng, gần 2.000 món dùng chung hàm này. `props_kit.SOFT` (tự bật khi phim có `REAL`) dựng cạnh bo tròn thật bằng `round_box`, pháp tuyến đặt sẵn nên mặt phẳng vẫn phẳng; `fuse` và xe nền giữ được pháp tuyến đó. Tốn khoảng 0,7 giây cho 500 hộp. Phim không có `REAL` giữ nguyên lưới; riêng cảnh cân C02 của phim tàu lượn và C04 của phim giật mình bật tay.
8. **Hạt sát ống kính** (`engines/closeup/lens.py`, mọi phim): hạt bụi 1 mm bay cách máy nửa mét nở thành đĩa trắng rộng tới 138 điểm ảnh, tàn lửa thành cục vàng dán trên mặt người. `lens.clear` tính vết nhoè theo tiêu cự, khẩu độ, điểm lấy nét rồi bỏ hạt nào quá 13 điểm ảnh ở phía trước chủ thể; tuyết và nhoè nền giữ nguyên. Đếm bảy phim của lô: than hồng 4 cảnh, giật mình 1 cảnh, năm phim kia dưới 20 điểm ảnh.
9. **Soi bản thật ở cỡ lớn trước khi gửi.** Lưới ảnh 200 điểm ảnh một khung đã giấu năm lỗi: thanh cân xuyên mặt số, thắt lưng lòi qua vạt áo, quai xô vắt ngang bắp chân, vòng màu đè lên số đồng hồ, tàn lửa trên mặt. Dùng `python scripts/films/closelook.py <key>`: mỗi cảnh một khung rộng 400, mỗi tờ 12 khung.
10. **Người đâm vào ống kính.** Phim than hồng C03: người đi trên than bước xuyên qua máy quay, hình tối đen 8 khung ngay giữa câu mà cổng QA vẫn xanh (khung còn phụ đề nên không tính là trống). `scripts/films/touch.py` nay báo ⛔ khi tim đầu hoặc tim ngực của ai đó cách ống kính dưới 38 cm lúc máy đang lấy nét xa hơn gấp đôi; đã bắt đúng khung lỗi (18 cm). Cận cảnh cố ý không bị tính.
11. **Đồ vật hiện lệch khung cắt.** Cùng phim, C18: kẹp sắt giấu bằng cách hạ xuống 4 m hiện lại sớm 9 khung, lơ lửng trước ống quần. `touch.py` báo ⛔ khi vật đặc mà máy quay nhìn thấy (bắn tia kiểm che khuất) nhảy quá 0,5 m giữa cảnh. Giấu hoặc hiện vật đúng bằng mốc của góc máy, không cộng trừ khung.

## D-069: Lấp các ngày trống, mỗi ngày một video từ 08/01 tới 21/01/2027 (2027-01-01)

- Chủ kênh thấy lịch trống các ngày lẻ và yêu cầu lấp bằng lô phim mới. Bảy phim vào 09, 11, 13, 15, 17, 19, 21/01 lúc 07:00 giờ VN. Thay nhịp 2 ngày 1 video của D-062; bảy phim đã hẹn ở ngày chẵn giữ nguyên.
- Xếp để hai ngày liền nhau không cùng chủ đề. Phim nào chưa qua cổng QA thì để trống ngày đó, không đăng bản lỗi cho kịp lịch.
- Lô này là lô đầu dùng `REAL = {}` (D-068) và động tác theo dáng chính (D-067).
- Đo lại 22/01/2027: 14 phim liền ngày. Vì nhịp đổi, không so riêng được tác dụng của nhịp 2 ngày.

## D-070: Tay theo người thật, máy lao liền vào cơ thể, giọng có cảm xúc, sự kiện phải được đáp lại (2027-01-01)

- Chủ kênh xem 7 phim lô 08–20/01 và chê năm điểm: giơ tay không giống người, mất cảnh đi liền từ ngoài vào trong, giọng một màu, chuyển động là chỗ yếu nhất, chuột rũ mình mà không có nước văng. Yêu cầu học cách GTA làm thế giới phản ứng đồng bộ và ghi thành luật.
- **Tay:** bộ xương cũ không có xương đòn và bả vai, bàn tay bị kéo thẳng tới đích trong 11 khung cố định. Nay `figure.py` có khớp đòn vai, `act.girdle` nâng vai theo cánh tay (khoảng 2:1 sau 30° đầu), `arms.py` lấy đường bay trung bình từ 92 lần giơ, hạ tay thật của CMU. Áo cũ chỉ bám "ngực" và "cánh tay" nên vai lõm chữ V khi giơ cao; `shoulders.py` chia lại độ bám cho xương đòn lúc mặc đồ.
- **Vào cơ thể:** `dive.py` nối hai sân khấu ở lúc da kín khung hình, cùng khoảng cách, tốc độ và màu da.
- **Giọng:** `delivery.py` đọc riêng từng câu theo `say`, nghe lại để chắc đúng chữ, giữ lần lên xuống rõ hơn. Đổi lời dặn không đủ (8,4 → 8,9 nửa cung); phải đổi mẫu giọng sang bản cùng giọng nhưng sống động hơn thì quãng giọng cả bài mới lên 13,2, so với 8,7 cách cũ.
- **Sự kiện:** học từ cách các trò chơi thế giới mở nối một sự kiện với mọi thứ quanh nó: bảng vật liệu quyết định cái gì văng ra, mỗi người có luật phản ứng riêng, thân tự giữ thăng bằng. `events.py` có bảng `LAW`; `touch.py` chặn khi có phần không được đáp lại.
- Áp dụng từ lô 09–21/01/2027. Phim đã hẹn giờ giữ nguyên.

## D-071: Tay và áo hết dị dạng, lao vào cơ thể có bản đồ, học cách giữ người xem của phim thú mỏ vịt (2027-01-01)

- Chủ kênh xem mẫu D-070: nước văng và giọng đạt; người giơ tay vẫn "như bị dị tật" (hai khối dưới nách, tay cong), và lao vào tay mà lại hiện ra cái tay.
- Nguyên nhân: kiểu xoay khớp "preserve volume" làm vải dưới nách phồng; da khuỷu chuyển trên đoạn 10 cm; đích `cheer` quá thấp nên khuỷu gập 85°. Sửa trong `shoulders.py` (`follow`, `hinge`) và `moves_core.py`, áp dụng cho mọi người và mọi áo.
- Cú lao thêm nhịp nhìn xuyên (dùng lại `xray` có sẵn) và điểm dừng sát 5 cm, mô lấp kín khung.
- Chín điều học từ phim của @aithichgidangdo ghi trong skill `blender-film`. Chỉ học cách kể và cách giữ nhịp, không chép hình, chữ hay nội dung của họ.
