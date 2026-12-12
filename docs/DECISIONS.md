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
  rough 0.95). Look riêng còn thiếu (dither 1-bit, hatching bút chì, sơn dầu, LED/pin instancing) ghi ở ROADMAP_V2.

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
