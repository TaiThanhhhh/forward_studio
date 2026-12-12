# Vòng 26 — Prompt cho Claude Opus 5.5 (effort xhigh)
## Người xem khó tính nhất duyệt từng video · hashtag trong tiêu đề · tuần 13–19/12 làm theo số liệu kênh

> Prompt này viết cho **Claude Opus 5.5, effort `xhigh`**, chạy trong Claude Code ở repo `forward_studio` (kênh **forward.**).
> Cách chạy: mở phiên mới (để Claude Code nạp subagent `.claude/agents/harsh-viewer.md`) → chọn Opus 5.5 + effort xhigh →
> gõ: `Đọc docs/ROUND26_PROMPT.md và làm theo.` Agent đọc trọn file, làm tuần tự WP-0 → WP-6, chỉ dừng ở **một cổng**
> (mục 6), còn lại tự chạy tới khi xong.
>
> **Nối tiếp vòng 25** ("Measured Cinema", `docs/ROUND25_PROMPT.md`, `docs/VISUAL_BIBLE.md`): hướng hình ảnh, nhóm dấu hiệu
> A1–A7 / B1–B9 và các luật ⚙ giữ nguyên. Vòng này **không** đổi hướng; vòng này nâng chất lượng từng video bằng một người
> duyệt khó tính, sửa ở tầng tool khi lỗi lặp lại, và thêm hashtag vào tiêu đề.

---

## 0. Lời chủ kênh (05/12/2026, giữ nguyên ý)

1. Tạo một **subagent đóng vai người khán giả khó tính nhất quả đất** để review các video làm cho tuần sau. **Không phải
   khán giả bắt lỗi**: phải thấy chỗ nào **chưa hay, chưa tốt, có thể enhance/update thêm**, và thấy là **cứ làm**.
2. Thêm **1–2 hashtag vào chính tiêu đề** để tăng SEO.
3. **Kéo số liệu kênh tới hôm nay** để biết khán giả thế nào, dùng để làm tuần sau tốt hơn.
4. Chuẩn mã nguồn **big agency / media team / corp**: clean code, cẩn trọng **Big-O**, **security**, hạn chế viết hàm mới,
   **ưu tiên tái sử dụng** code có sẵn.
5. Xong việc thì stage + commit + push.

---

## 1. Trạng thái khi bắt đầu vòng này

- **7 video tuần 13–19/12 đã dựng, qua cổng QA (vàng), chưa đăng/hẹn giờ**, chờ chủ kênh duyệt. Lịch + kịch bản:
  `projects/WEEK_2026-12-13.md` (gitignore, chỉ có trên máy).

  | Ngày (07:00) | Slug | Engine | Series |
  |---|---|---|---|
  | CN 13/12 | `why-raindrops-don-t-kill-us` | 3D cinema | Everyday Physics Myths |
  | T2 14/12 | `why-ai-draws-extra-fingers` | 2D sticker | Behind the Screen |
  | T3 15/12 | `cats-survive-higher-falls-better-or-do-they` | 3D cinema | Everyday Physics Myths |
  | T4 16/12 | `why-your-muscles-shake-on-the-last-reps` | 2D flat-vector | Body Myths |
  | T5 17/12 | `how-does-hail-form-it-falls-up-first` | 3D cinema | Everyday Physics Myths |
  | T6 18/12 | `gps-satellite-clocks-run-fast-every-day` | 2D cosmic | Behind the Screen |
  | T7 19/12 | `why-toast-falls-butter-side-down` | 2D line-boil | Everyday Physics Myths |

- **8 video đã hẹn giờ 05–12/12** trên YouTube: **không dựng lại** (luật kênh). Chỉ được đổi metadata, và chỉ sau cổng 1.
- Subagent đã có: **`.claude/agents/harsh-viewer.md`** (người xem khó tính: xem mù như khán giả trước, rồi mới truy nguyên ra
  shot + đòn bẩy; trả markdown + khối JSON theo khung cố định). Được chỉnh rubric nếu hiệu chỉnh ở WP-2 cho thấy cần.
- Số liệu kênh mới nhất: `reports/analytics-2026-12-05.md` + `.json` (gitignore). Giọng đọc vẫn là Edge TTS (ElevenLabs hết
  quota) — đổi lời ⇒ đọc lại bằng Edge, giữ giọng trong `plan.json`.

---

## 2. Khán giả nói gì (số liệu tới 05/12/2026)

Đọc bản đầy đủ ở `reports/analytics-<ngày mới nhất>.md` (chạy lại ở WP-0). **Repo này công khai**: không chép bảng số liệu
chi tiết từng video vào file được commit; trong docs chỉ ghi kết luận và khoảng số. Cỡ mẫu nhỏ (khoảng 15 video công khai,
đa số < 200 view) → mọi kết luận dưới đây là **định hướng**, không phải chân lý.

| # | Thấy gì | Thành luật cho vòng này |
|---|---|---|
| H1 | Người xem rời mạnh nhất ở **giây ~5–7**, đúng lúc vào phần giải thích. Video số học máy tính rơi ở 7.0 s, đúng shot C02 là một **câu dẫn dắt** ("That's not a bug in Python…"). | Shot 2 phải **trả ngay** một con số hoặc một hình đổi mạnh; câu dẫn dắt/định nghĩa không được nằm ở giây 4–8. Người duyệt chấm riêng mục "qua vách 5–7 s". |
| H2 | Giữ chân tốt (xem trung bình ~70–90%) đều **30–41 s**, mở bằng **vật thật + con số bất ngờ** (đồng xu rơi, 5 rep cuối, chữ "strawberry", 0.1+0.1+0.1). Kém (~30–45%) phần lớn là video chạy bộ/body myth **38–54 s**; video lịch sử phần mềm 44 s mở bằng bối cảnh cũng kém. | Giữ 28–36 s. Không thêm chủ đề chạy bộ vào tuần 13–19/12 (lịch hiện tại đã đúng). |
| H3 | **Behind the Screen** đang lên: video số học máy tính có ~1/5 view từ tìm kiếm; video "Animating on Twos" tăng nhanh ngay ngày đầu (số trực tiếp của Data API, Analytics chưa có). | Hai video Behind the Screen của tuần (bàn tay AI, GPS) là ứng viên tìm kiếm: tiêu đề phải trùng câu người ta gõ. |
| H4 | Tìm kiếm chỉ **~5%** tổng view; ~92% từ feed Shorts. | Hashtag trong tiêu đề (WP-1) là **thí nghiệm**: đo bằng nguồn `HASHTAGS` + `YT_SEARCH` theo từng video ở các báo cáo sau, không tuyên bố thắng sớm. |
| H5 | Tương tác gần như **bằng không** (rất ít thích, 1 bình luận toàn kênh, 0 chia sẻ). | Mỗi video cần một **lý do để gửi cho bạn** (một khoảnh khắc/con số đáng kể lại) và bình luận ghim là một **câu hỏi dự đoán thật**, không câu kéo tương tác (luật `policy`). |
| H6 | ~84% view từ VN trong khi kênh nói tiếng Anh; Analytics trễ 48–72 giờ. | Không chia sẻ cho người quen xem thử. Báo cáo phải hiện view trực tiếp cho video còn trong khoảng trễ (WP-0). |

---

## 3. Chuẩn kỹ thuật "agency" (áp cho mọi dòng code của vòng này)

**Tái sử dụng trước, viết mới sau.** Trước khi thêm hàm, tìm chỗ đã làm việc tương tự và mở rộng nó. Chỉ thêm hàm mới
khi không hàm nào có thể chứa logic đó mà không làm nó rối; mỗi hàm mới phải là hàm thuần nhỏ, có docstring tiếng Việt,
có test. Các điểm tái sử dụng chính:

| Việc | Dùng lại |
|---|---|
| Gói SEO theo nền tảng (một nguồn duy nhất cho upload, `post.md`, deliver) | `qareport.platform_seo`, `qareport._clean_tags`, `YT_ONLY_TAGS` / `TIKTOK_ONLY_TAGS` |
| Quy tắc tiêu đề, từ khoá, tên thương hiệu cấm | `seo.words` / `_stem` / `covers` / `primary_keyword` / `brand_hits` / `checks` / `title_issues` / `lint`, `channel.json → seo` |
| Đếm hashtag chống spam, so với video trước | `policy` (`hashtags_max`, `history()`) |
| Nhu cầu tìm kiếm thật của một cụm | `vidlib/keywords.py` (`demand` / `expand`, có cache) |
| Payload upload, hẹn giờ cả tuần, dry-run | `ytupload.build_payload`, `schedule_week`, `parse_week` |
| `post.md` gọn | `vidlib/lean.py` |
| Số liệu kênh | `analytics.collect` (đã lấy `stats` của Data API và nguồn view theo video) / `analyze` / `report_md` / `brief_block` |
| Ghi JSON, config | `common.save_json`, `common.channel()` |

**Big-O và quota.** Mọi bước tuyến tính theo số video/shot/hashtag; không vòng lặp lồng dự án × dự án (cần lịch sử thì dùng
`policy.history()` một lần rồi dựng `set`/`dict`). Không gọi thêm API khi dữ liệu đã có trong kết quả hiện tại (`stats`
của `channel_videos`, nguồn view theo video). Không thêm lệnh nào tốn quota upload; mọi thao tác YouTube chạy `--dry-run`
trước.

**Bảo mật.** Token OAuth / `.env` / `config/yt_*.json` không bao giờ vào log, docs hay commit. `reports/`, `projects/`, `qa/`
giữ gitignore (repo công khai). Hashtag là dữ liệu người/LLM nhập rồi đi vào tiêu đề công khai → **lọc theo danh sách cho
phép** (chữ ASCII + số, bắt đầu bằng chữ, giới hạn độ dài), loại tên kênh/thương hiệu trong `seo.brand_blocklist`, không
cho ký tự điều khiển, `<`, `>`, khoảng trắng hay dấu `#` lặp. Không `shell=True`; đường dẫn từ slug đi qua kiểm traversal
sẵn có.

**Chất lượng.** `python -m ruff check .` sạch · `python -m unittest discover -s tests -t .` xanh · `python scripts/smoke.py`
xanh · snapshot prompt chỉ cập nhật khi thay đổi là chủ ý. Trước mỗi commit: tự review diff theo các mục correctness, reuse,
Big-O, security (đọc lại như reviewer của một team lớn), sửa xong mới commit. Commit nhỏ theo WP, kiểu Conventional Commits
(`feat(seo): …`, `feat(analytics): …`, `chore(agents): …`), làm trên nhánh `round-26-viewer-review-title-hashtags` tách từ
nhánh hiện tại; push nhánh, **không merge vào `main`**.

---

## 4. Ràng buộc không đổi

Mọi luật trong `CLAUDE.md` và `docs/ROUND25_PROMPT.md` mục 4 vẫn áp dụng: khán giả thấy/nghe = tiếng Anh tự nhiên, báo cáo =
tiếng Việt · mọi số/khẳng định mới → `claims` + `sources` (đã mở trang) · không tên kênh khác · không ảnh người thật tự tải ·
không cảnh thương tích · tất định 100% · không engine thứ năm · `--dry-run` **không phải** xem trước (dùng `studio.py status`
hoặc `studio.py sb preview`) · video đã đăng/đã hẹn giờ không dựng lại · không đăng/hẹn giờ/đổi metadata trên YouTube trước
cổng 1.

---

## 5. Gói việc

### WP-0 — Số liệu tới ngày làm việc + vá khoảng trống của báo cáo
- Chạy `python studio.py analytics --days 7` (tuần này so với tuần trước). Đọc báo cáo, cập nhật mục 1 của
  `projects/WEEK_2026-12-13.md` (file gitignore, được ghi số chi tiết).
- Vá báo cáo bằng dữ liệu **đã có** trong kết quả `collect` (không thêm lệnh gọi API):
  - Video còn trong khoảng trễ 48–72 giờ (không có hàng Analytics) hiện **view trực tiếp** từ `stats.viewCount` và ghi rõ
    "số trực tiếp, chưa có giữ chân". Hiện nay các video 03–04/12 biến mất khỏi bảng.
  - Cột **% view từ hashtag** theo video (nguồn `HASHTAGS` đã nằm trong `sources` theo video) để đo thí nghiệm WP-1.
  - `brief_block()` (bài học đưa vào brief ý tưởng) phản ánh H1–H5.
- **Nghiệm thu:** test chạy trên JSON mẫu, không gọi mạng; báo cáo mới hiện đủ video công khai, kể cả video < 72 giờ.

### WP-1 — 1–2 hashtag trong tiêu đề YouTube
**Hành vi:** tiêu đề đăng lên = tiêu đề gốc (đã qua mọi luật SEO hiện có) + **1–2 hashtag ở cuối**, ví dụ
`Why Raindrops Don't Kill Us #Physics #Rain`.
- **Một điểm ghép duy nhất:** ghép trong `qareport.platform_seo` (nơi upload, `post.md`, deliver đều đọc) để không có hai
  phiên bản tiêu đề. Giữ được tiêu đề gốc cho các kiểm SEO: `seo.checks` (từ khoá trong 40 ký tự đầu, 30–60 ký tự) và
  `seo.title_issues` đo trên **tiêu đề gốc**; thêm kiểm tổng độ dài sau khi ghép ≤ giới hạn của API (100) và ≤ ngưỡng
  hiển thị trong config.
- **Chọn hashtag (tất định, không gọi LLM):** lấy từ `publish.youtube_shorts.hashtags` đã có (2–4 hashtag tập trung), ưu
  tiên hashtag **cụ thể** hơn hashtag rộng; bỏ hashtag trùng một từ đã có trong tiêu đề nếu còn lựa chọn khác; không dùng
  `#Shorts` (YouTube tự nhận Shorts, tốn chỗ). Viết CamelCase cho cụm nhiều từ (`#EverydayPhysics`), đọc được bằng trình
  đọc màn hình. Ghi đè từng video: `publish.youtube_shorts.title_hashtags` (danh sách, hoặc `[]` để tắt).
- **Config, không hard-code:** `channel.json → seo.title_hashtags` {`count` (mặc định 2), `max_total_chars`, `enabled`}.
  Hết chỗ thì tự hạ còn 1 rồi 0, không bao giờ cắt cụt tiêu đề gốc.
- **Mô tả:** giữ dòng hashtag trong mô tả như cũ. Khi tiêu đề đã có hashtag, YouTube không còn đưa 3 hashtag đầu của mô
  tả lên trên tiêu đề, nhưng hashtag trong mô tả vẫn có giá trị tìm kiếm. `policy` đếm hashtag **cả tiêu đề lẫn mô tả** cho
  ngưỡng spam; hashtag trong tiêu đề qua cùng bộ lọc `brand_blocklist`.
- **Chống lặp kiểu template:** linter cảnh báo nếu cặp hashtag tiêu đề giống hệt ở > 3 trong 7 video gần nhất (dùng
  `policy.history()`, một lượt).
- **Bảy video tuần 13–19/12:** tạo lại phần publish (`post.md`) **không render lại**, giống cách vòng 25 đã làm cho video
  mèo/mưa. Kiểm `python studio.py upload-yt --week projects/WEEK_2026-12-13.md --time 07:00 --dry-run` in ra tiêu đề có
  hashtag.
- **8 video đã hẹn giờ 05–12/12:** chuẩn bị bản đề xuất tiêu đề mới (dry-run, không gọi `videos.update`), đưa vào cổng 1
  cho chủ kênh quyết.
- **Nghiệm thu:** test cho ghép tiêu đề (đủ chỗ / hết chỗ / ghi đè / tắt / hashtag bẩn bị lọc / brand bị chặn / không có
  hashtag nào), cho `seo.checks` vẫn đo tiêu đề gốc, cho `policy` đếm hashtag tiêu đề; `post.md` của 7 video hiện tiêu đề mới.

### WP-2 — Hiệu chỉnh subagent `harsh-viewer`
- Chạy thử trên **một** video (gợi ý `why-toast-falls-butter-side-down`, 2D). Kiểm: lượt 1 có thật sự "mù" (không trích ý
  đồ trong storyboard), mọi nhận xét có giây + khung hình, có đòn bẩy cụ thể, JSON đúng khung, không đề xuất trái luật kênh,
  không bới lỗi QA đã bắt.
- Thấy rubric lệch (khen dễ, chê chung chung, bỏ sót vách 5–7 s, đề xuất vô lý) thì sửa `.claude/agents/harsh-viewer.md`,
  ghi lý do vào `docs/DECISIONS.md`. Subagent mới/sửa chỉ được nạp ở phiên mới: nếu sửa giữa phiên, dán nội dung file vào
  prompt của Agent (kiểu `general-purpose`) thay cho tên subagent.
- **Nghiệm thu:** một bản review hiệu chỉnh ở `qa/round26/review/<slug>-r0.md` (gitignore) và ghi chú hiệu chỉnh.

### WP-3 — Review vòng 1: cả 7 video
- Gọi `harsh-viewer` **song song**, mỗi video một subagent (việc độc lập, đúng chỗ dùng subagent). Prompt cho mỗi subagent:
  slug, thư mục làm việc `qa/_review/<slug>/r1/`, vòng số mấy, nhắc đọc báo cáo analytics mới nhất. Lưu kết quả vào
  `qa/round26/review/<slug>-r1.md`.
- **Gộp** (agent chính làm, không giao lại): bảng điểm 7 video; nhóm phát hiện theo `lever` + nội dung. Phát hiện cùng một
  nguyên nhân ở ≥ 2 video, hoặc có `level: tool` → **sửa ở tầng tool** (engine, brief, linter, style, QA), không vá từng
  video.
- **Xét từng phát hiện như team lớn xét review:** chấp nhận / từ chối (kèm lý do: trái luật kênh, sai sự thật, chi phí lớn
  hơn lợi ích, ý kiến khẩu vị không có bằng chứng) / hoãn sang vòng sau. Bảng quyết định nằm trong báo cáo. Người duyệt
  không phải lúc nào cũng đúng; sự thật và luật kênh thắng.

### WP-4 — Nâng cấp và review lại tới khi đạt
- Làm theo bảng quyết định: sửa tầng tool trước (có test), rồi sửa từng video (storyboard/VO/text_fx/nhịp/nhạc/bìa/tiêu đề/
  bình luận ghim). Đổi lời ⇒ cập nhật `claims` nếu có số mới, đọc lại giọng. Dựng bằng pipeline thật
  (`python studio.py video <slug> --from <stage> --look-ok --yes --no-open`, môi trường `TTS_PROVIDER=edge`), không
  `--dry-run`, không `--accept-qa`.
- Review lại bằng một subagent **mới** (để lượt 1 vẫn mù). Danh sách việc đã sửa ghi vào `qa/_review/<slug>/r<N>/prev.json`;
  prompt dặn subagent chỉ mở file đó **sau** khi viết xong lượt 1, để xác nhận từng việc đã sửa thật.
- **Điều kiện đạt của một video:** verdict `SHIP`, không còn `must`, hook ≥ 7, qua vách 5–7 s ≥ 7, tổng ≥ 7.5, vẫn qua cổng
  QA và `python studio.py policy <slug>` không đỏ. Tối đa **3 vòng** mỗi video; quá 3 vòng chưa đạt thì dừng video đó và
  ghi rõ còn thiếu gì cho chủ kênh quyết.
- Mỗi video phải có ít nhất một ý `wow` được làm (nếu ý nào cũng không khả thi thì ghi lý do).
- **Không đánh đổi sự thật lấy "wow"**, không phá điều người duyệt ghi ở mục "Giữ nguyên".

### WP-5 — Gói tuần để chủ kênh duyệt
- Cập nhật `projects/WEEK_2026-12-13.md`: số liệu mới (WP-0), tiêu đề có hashtag, điểm người duyệt trước/sau từng video,
  thay đổi chính, việc còn lại. Chạy `upload-yt --week … --dry-run` và dán phần in ra (tiêu đề, giờ, playlist) vào file.
- Bảng đề xuất tiêu đề mới cho 8 video đã hẹn giờ (nếu WP-1 cho thấy nên làm), kèm rủi ro: đổi tiêu đề video đã hẹn giờ là
  thao tác công khai trên kênh.

### WP-6 — Tài liệu, commit, push
- `docs/CHANGELOG.md` (4.6.0 · Vòng 26), `docs/DECISIONS.md`, `HUONG_DAN.md` (cách gọi người duyệt, cấu hình hashtag tiêu
  đề), `CLAUDE.md` (một dòng "Vòng 26" ở mục Lệnh + bản đồ code nếu có module đổi vai trò).
- `docs/ROUND26_REPORT.md` (tiếng Việt, **không** chép số liệu chi tiết từng video vì repo công khai): đã làm gì theo WP,
  bảng điểm người duyệt trước/sau (điểm là đánh giá nội bộ, được ghi), bảng quyết định review, sửa ở tầng tool nào, cái chưa
  đạt và vì sao, 3–5 đề xuất cho vòng sau (kèm cách đo bằng analytics).
- Ruff + test + smoke xanh, tự review diff, commit theo WP, push nhánh.

---

## 6. Cổng dừng (chỉ một)

- **Cổng 1 — trước mọi thao tác công khai trên YouTube** (hẹn giờ 7 video tuần 13–19/12, đổi tiêu đề 8 video đã hẹn giờ):
  gửi chủ kênh `projects/WEEK_2026-12-13.md` đã cập nhật + đường dẫn 7 `out/final.mp4` + bảng điểm trước/sau + output
  `--dry-run`. Chờ duyệt. Không tự bỏ `--dry-run`.
- Mọi việc khác (sửa tool, sửa video, render lại, review lại, commit, push nhánh) tự làm, không dừng để báo cáo giữa chừng.
  Giữ checklist ở `docs/ROUND26_PROGRESS.md` (WP, việc con, trạng thái, bằng chứng) để công việc sống sót qua nén ngữ cảnh.
  Nói ngắn khi làm: đang làm gì, vừa thấy gì; báo cáo bằng tiếng Việt.

---

## 7. Định nghĩa "xong"

- Báo cáo analytics mới nhất có đủ video (kể cả < 72 giờ, số trực tiếp) và cột % view từ hashtag; số liệu tuần đã vào
  `projects/WEEK_2026-12-13.md`.
- Tiêu đề YouTube của 7 video có 1–2 hashtag đúng luật WP-1; `seo.checks`, `policy`, linter, upload dry-run đều nhất quán
  với cùng một tiêu đề.
- Cả 7 video đạt điều kiện WP-4 (hoặc được ghi rõ vì sao chưa), vẫn qua cổng QA không `--accept-qa`, `policy` không đỏ.
- Mọi phát hiện `level: tool` được chấp nhận đã sửa ở tầng tool, có test.
- Ruff, test, smoke xanh; không secret, không số liệu chi tiết trong file được commit; tài liệu cập nhật; nhánh đã push.
- Đang chờ chủ kênh ở cổng 1, chưa thao tác công khai nào trên YouTube.
