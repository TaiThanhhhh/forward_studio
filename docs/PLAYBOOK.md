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
- Hai video trong một ngày thì cả hai đều thấp → mỗi ngày một video. *(Cập nhật **D-058, 27/12/2026**: chủ kênh chốt đăng **2 video / ngày lúc `07:00` và `20:00` giờ VN**, cách nhau 11–13 giờ để tách hai múi giờ khán giả, ưu tiên xen kẽ phim dài `07:00` và phim ngắn `20:00`.)*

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
- **Phim dài và ngắn xen kẽ, 2 video / ngày (D-056 + D-058).** Nhịp đăng chuẩn của kênh là **2 video / ngày lúc `07:00` và `20:00` giờ VN (`+07:00`)**, ưu tiên ghép 1 phim dài (`07:00`, 70–85 s) + 1 phim ngắn (`20:00`, 45–55 s). Chỉ chọn đề tài có đủ chất liệu, rồi dựng theo năm chặng: câu hỏi (0–3 s) → cơ chế (tới ~20 s) → **câu "vì sao" thứ hai**
  (~20–35 s) → **cú lật** hoặc trường hợp cực đoan (~35–50 s) → việc làm được ngay, rồi câu kết nối về câu đầu. Móc giữ người xem ở ~20 s và ~48 s; mỗi chặng một nơi chốn khác.
  Phép thử: bỏ một chặng mà phim vẫn đủ nghĩa thì đề tài đó chỉ đáng 30–40 giây.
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
- `#Shorts` trong tiêu đề hoặc mô tả giúp hệ thống nhận ra Short ([trợ giúp](https://support.google.com/youtube/answer/10059070));
  quá 60 hashtag thì YouTube bỏ qua tất cả ([trợ giúp](https://support.google.com/youtube/answer/6390658)).
- Lượt xem Short tính mỗi lần bắt đầu hoặc phát lại, còn kiếm tiền tính theo *engaged views*
  ([trợ giúp](https://support.google.com/youtube/answer/12220281)) → khép vòng là để kể chuyện, không phải mẹo tăng tiền.
- Bìa: ≤ 4 chữ, có danh từ chủ đề, đúng điều video trả lời ([trợ giúp](https://support.google.com/youtube/answer/12340300)).
- Điều kiện kiếm tiền và API: `docs/GROWTH.md`. Rủi ro chính sách: `docs/YOUTUBE_RISK.md`.

## 6. Đo lại mỗi tuần
`python studio.py analytics` trước khi lên lịch tuần mới; `python scripts/peers.py` mỗi tháng (khoảng 140 trên 10.000 đơn vị hạn mức đọc).
Xem: giây rơi trung vị có lùi khỏi giây 5 không · tỉ lệ xem trung bình của video viết theo brief mới so với trung vị 47 %.
