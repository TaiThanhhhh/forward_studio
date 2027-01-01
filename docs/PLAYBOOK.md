# PLAYBOOK — kịch bản, máy quay, đóng gói (25/12/2026)

Căn cứ của `prompts/blocks/story_film.md`, `vidlib/plan/script_craft.py` và `engines/three/cinematography.js` (D-043).
Mức tin: **[đo]** = số của chính kênh hoặc đo trực tiếp · **[nghiên cứu]** = bài báo khoa học · **[chính thức]** = YouTube ·
**[kinh nghiệm]** = lời người làm kênh, chỉ là giả thuyết. Chỉ phân tích kỹ thuật, không chép lời, hình hay tên kênh khác.

## 1. Kênh mình nói gì [đo]
Nguồn: `reports/analytics-2026-12-25.json`, 39 video công khai.
- Người xem rời đi ở giây ~5 = **cảnh 2**, đúng ở 12/13 video đủ lượt xem.
- Trong 11 video có từ 60 lượt xem (mẫu nhỏ, chỉ là giả thuyết), tỉ lệ xem trung bình đi cùng: **cảnh ngắn** (rho −0,66),
  **câu mở ngắn** (−0,57), nói liền mạch hơn (+0,54), con số xuất hiện **sau** câu mở (+0,57). Độ khó đọc: chưa thấy rõ.
- Video giữ chân tốt nhất (108 %, 25 giây): lớp 3,3 · 7,2 từ mỗi câu · câu mở 4 từ, rồi phủ định ngay niềm tin quen.
- **Mỗi ngày một video, 07:00 giờ VN (D-069, từ 08/01/2027; thay D-062).** Từ 14/11 tới 28/12/2026: cả 6 phim đăng 20:00 đều dưới 216 lượt xem, 13 trên 35 phim đăng 07:00 vượt 400 (trung vị 90 so với 52). Phim 20:00 luôn là phim thứ hai trong ngày nên chưa tách được hai nguyên nhân; phim kẹt xe đăng 20:00 ngày 30/12 lại được 1.268.
- **Phim nào cũng chỉ sống 1–3 ngày rồi dừng ở khoảng 1.000–1.400 lượt (đo 31/12/2026).** Mức giữ người xem so với phim cùng độ dài trên YouTube là 0,35–0,64 (0,5 = mức giữa), tức là trung bình. Chỗ rơi mạnh nhất vẫn là giây 5–10.
- **Người xem ở Việt Nam ở lại 27 %, nước khác khoảng 50 %** (engagedViews / views); Việt Nam chiếm khoảng một nửa lượt xem → 3 giây đầu phải hiểu được khi không nghe rõ tiếng Anh.
- Khoảng 1.000–1.300 lượt xem là mức giữa của kênh Shorts mới, không phải bị phạt ([vidIQ, 367.243 kênh: trung vị 1.344](https://vidiq.com/research/youtube-first-10-videos-study/)). Trong 40 phim của kênh, lượt xem không đi theo tỉ lệ giữ chân hay độ dài.

## 2. Kênh cùng thể loại nói gì [đo]
`python scripts/peers.py` — 869 Short (≤ 62 giây, đăng trước 11/12/2026) của 12 kênh khoa học, so với **trung vị của chính kênh đó**.
Khoảng tin 90 %; chưa khử tuổi video nên đọc như xu hướng.

| Tiêu đề | Lượt xem so với bài không có |
|---|---|
| Có "you / your" | ×1,31 (1,00–1,54) |
| Phá niềm tin (not, never, doesn't, wrong, can't…) | ×1,30 (1,07–1,91) |
| Mở bằng "Why" | ×1,24 (1,06–1,43) |
| Mở bằng "How" · có emoji · dưới 5 chữ | ×1,00 · ×1,02 · ×0,88, chưa rõ khác biệt |
| Mở bằng "This / These" | ×0,73 (0,53–0,89) |
| Mở bằng "What if" | ×1,31 (0,88–1,65), mới 23 bài: hứa hẹn, chưa chắc |

Độ dài 18–62 giây không quyết định lượt xem, nên để nội dung quyết định (D-050); trên kênh mình phim 25–40 giây giữ chân tốt hơn phim từ 43 giây. So trong cùng kênh, bài ≥ 45 giây vượt gấp ba mức giữa ở 19 %
số bài, bài ≤ 40 giây 13 % (chênh −1…+11 điểm): chưa đủ chắc để kéo dài video. Bài vượt trội thường là **cơ thể người, tình huống cực đoan có thật, niềm tin bị lật**;
bài yếu là quy trình xa đời sống ("cách họ làm X"), tiêu đề nêu tên hiệu ứng hay thuật ngữ, và bài quảng bá.

## 3. Kịch bản
- **Phim dài và ngắn xen kẽ, mỗi ngày 1 video (D-056 + D-069).** Lúc `07:00` giờ VN, một phim dài (70–85 s) rồi tới một phim ngắn (45–55 s). Chỉ chọn đề tài có đủ chất liệu, rồi dựng theo năm chặng: câu hỏi (0–3 s) → cơ chế (tới ~20 s) → **câu "vì sao" thứ hai**
  (~20–35 s) → **cú lật** hoặc trường hợp cực đoan (~35–50 s) → việc làm được ngay, rồi câu kết nối về câu đầu. Móc giữ người xem ở ~20 s và ~48 s; mỗi chặng một nơi chốn khác.
  Phép thử: bỏ một chặng mà phim vẫn đủ nghĩa thì đề tài đó chỉ đáng 30–40 giây.
- **Hai chỗ mất khách (D-059).** *Giây 0–3:* điều lạ phải thấy bằng mắt ngay khung đầu, tắt tiếng vẫn hiểu; không mở bằng cảnh giới thiệu nơi chốn. *Giây 4–7:* cú bất ngờ thứ hai, khác hẳn cỡ cảnh và nơi chốn, có một con số hoặc một chi tiết trái với điều vừa đoán; **chưa giải thích ở đây**.
- **Không ép độ dài.** So trong cùng kênh, phim 46–60 giây bùng nổ nhiều hơn 15 % so với phim 21–30 giây, phim 31–45 giây như nhau ([1of10](https://1of10.com/research/youtube-shorts-length)); lời khuyên “cắt còn 15–25 giây” và “lặp vô tận để được đẩy” chưa có số liệu.
- Viết **câu cuối trước**, rồi câu mở, rồi thân bài; nối bằng *but / therefore*, không *and then*; kết ngay khi trả xong lời hứa;
  viết ở mức lớp 5 trở xuống. [kinh nghiệm: Jenny Hoyos, kênh chuyên Shorts](https://creatorscience.com/podcast/jenny-hoyos/)
- Để người xem **đoán trước** khi thấy đáp án làm họ tò mò hơn, và tò mò cao thì nhớ tốt hơn.
  [nghiên cứu: Brod & Breitwieser 2019](https://link.springer.com/article/10.1038/s41539-019-0056-y)
- Nêu ý sai rồi phá nó giúp học tốt hơn là chỉ nói điều đúng.
  [nghiên cứu: luận án của Derek Muller, theo Scientific American](https://www.scientificamerican.com/article/how-youtube-star-derek-muller-of-veritasium-is-challenging-scientific/)
- Ẩn dụ hình ảnh và cách chuyển ý được nghĩ ngay sau kịch bản, trước khi vẽ. [quy trình của Kurzgesagt](https://kurzgesagt.org/youtube/)

## 4. Máy quay
- Dựng phim tốt khiến mọi người nhìn cùng một chỗ, **nhưng không bảo đảm họ hiểu** → hình phải nói đúng câu đang đọc.
  [nghiên cứu: Loschky và cộng sự 2015](https://doaj.org/article/ba3cabb1432346b98486af93cf52489e)
- Máy chuyển động tăng cảm giác *có mặt trong cảnh*, không tự tạo cảm xúc → chỉ di máy khi câu chuyện cần.
  [nghiên cứu, 44 người: Yilmaz và cộng sự 2023](https://www.frontiersin.org/articles/10.3389/fnins.2023.1160843/full)
- Phần lớn điểm cắt không được người xem để ý; cắt lúc đang chuyển động mạnh thì càng ẩn → ba kiểu cắt: *dive*, *match*, *hidden cut*.
  [nghiên cứu: Cognitive Research 2019](https://link.springer.com/article/10.1186/s41235-019-0157-4)
- Máy ảo cần độ trễ và độ trôi của người cầm máy mới giống thật. [Unity Cinemachine](https://docs.unity3d.com/Packages/com.unity.cinemachine@2.3/manual/CinemachineOverview.html)

| Kỹ thuật | Bật thế nào | Số liệu |
|---|---|---|
| Tay máy trôi nhẹ | tự động với cú máy liền | `config/minimal_studio.json → cinema.operator` |
| Màn trập 180° | tự động, chỉ ở khung lướt nhanh | `cinema.shutter` |
| Cắt giấu sau vật lướt qua | `cuts: [{shot, scene, via: "wipe", dir: 1 hoặc -1}]` | `cinema.wipe` |
| Lao vào / lùi ra (dive) | mốc cuối nơi A và mốc đầu nơi B cùng nhìn sát một vật | `flight` |
| Quay chậm | `takes.T1.time: [{shot, u, rate}]` | cảnh cần nhìn rõ |
| Tắt hết | `takes.T1.cinema: false` | |

## 5. Phân phối và bìa [chính thức]
- **Không để `#Shorts` trong tiêu đề (D-059):** trong 916.086 Shorts tiếng Anh năm 2026, tiêu đề có nó bùng nổ ít hơn 9 % so với phim cùng kênh ([1of10](https://1of10.com/research/youtube-shorts-length)). Để trong mô tả thì được;
  quá 60 hashtag thì YouTube bỏ qua tất cả ([trợ giúp](https://support.google.com/youtube/answer/6390658)).
- Lượt xem Short tính mỗi lần bắt đầu hoặc phát lại, còn kiếm tiền tính theo *engaged views*
  ([trợ giúp](https://support.google.com/youtube/answer/12220281)) → khép vòng là để kể chuyện, không phải mẹo tăng tiền.
- Bìa: ≤ 4 chữ, có danh từ chủ đề, đúng điều video trả lời ([trợ giúp](https://support.google.com/youtube/answer/12340300)).
- Điều kiện kiếm tiền và API: `docs/GROWTH.md`. Rủi ro chính sách: `docs/YOUTUBE_RISK.md`.

## 6. Đo lại mỗi tuần
`python studio.py analytics` trước khi lên lịch tuần mới; `python scripts/peers.py` mỗi tháng (khoảng 140 trên 10.000 đơn vị hạn mức đọc).
Xem: giây rơi trung vị có lùi khỏi giây 5 không · tỉ lệ xem trung bình của video viết theo brief mới so với trung vị 47 %.
