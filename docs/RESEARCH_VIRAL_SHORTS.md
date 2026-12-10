# Nghiên cứu: Shorts khoa học viral — SEO, bìa, kịch bản, chuyển động (vòng 27, 11/12/2026)

Mục đích: đưa video của kênh lên **≥ 8/10** theo `harsh-viewer` và giữ người xem qua 2–3 giây đầu.
Mức tin: **[chính thức]** = trang trợ giúp/blog của YouTube; **[nghiên cứu]** = công trình học thuật hoặc trích dẫn
học thuật; **[thực hành]** = blog nhà cung cấp/creator, chỉ là giả thuyết để đo lại bằng `studio.py analytics`.
Không chép tên kênh khác vào chữ khán giả thấy/nghe; ở đây chỉ phân tích kỹ thuật.

## 1. Phân phối & SEO

| Phát hiện | Mức tin | Tool làm gì |
|---|---|---|
| Thêm **#Shorts vào tiêu đề hoặc mô tả** giúp hệ thống gợi ý Short | [chính thức] [Get started creating YouTube Shorts](https://support.google.com/youtube/answer/10059070) | `seo.title_hashtags.always = ["Shorts"]`: mọi tiêu đề kết bằng `#Shorts` (vòng 27) |
| Tối đa ~3 hashtag "hấp dẫn nhất" hiện cạnh tiêu đề; **> 60 hashtag thì bỏ qua tất cả** | [chính thức] [Hashtags on YouTube](https://support.google.com/youtube/answer/6390658) | `policy` đã chặn > 15 hashtag; giữ 1–2 tag chủ đề + `#Shorts` |
| Hashtag trong tiêu đề: blog chia hai phe (tốn chỗ vs. khớp tìm kiếm) | [thực hành] [vidIQ titles](https://vidiq.com/blog/post/youtube-shorts-titles/), [Miraflow](https://miraflow.ai/blog/youtube-shorts-seo-2026-how-to-rank-shorts-in-search) | Giữ thí nghiệm vòng 26 và đọc cột "Hashtag" ~27/12; tiêu đề gốc ≤ 60 ký tự để phần đọc được trên điện thoại (~40 ký tự) chứa đủ cụm tìm kiếm |
| Từ 31/03/2025, lượt xem Shorts tính mỗi lần **bắt đầu hoặc phát lại**; YPP và chia doanh thu tính theo **engaged views** | [chính thức] [Understand your content performance](https://support.google.com/youtube/answer/12220281), [TechCrunch](https://techcrunch.com/2025/03/26/youtube-is-changing-how-youtube-shorts-views-are-counted) | Vòng lặp là lựa chọn kể chuyện, không phải mẹo tăng view (brief đã ghi); đo bằng "Viewed vs. swiped away" |
| "Viewed vs. swiped away" là thước đo hook; YouTube không công bố ngưỡng | [chính thức] trang trên · [thực hành] mục tiêu < 30% lướt đi trong 3 s: [Opus](https://www.opus.pro/blog/youtube-shorts-hook-formulas) | `analytics` báo chỉ số này; mục tiêu kênh: tỉ lệ xem > trung vị kênh |
| Mô tả Shorts được Google + YouTube lập chỉ mục | [thực hành] [Hollyland](https://www.hollyland.com/blog/topics/youtube-shorts-seo-best-practices) | Câu đầu mô tả nhắc lại cụm tìm kiếm (đã có ở `seo.py`) |

## 2. Bìa (thumbnail)

| Phát hiện | Mức tin | Tool làm gì |
|---|---|---|
| Bìa tuỳ chỉnh cho Shorts mở từ **24/07/2026, chỉ cho kênh YPP**, chỉ trên YouTube Studio máy tính; có giới hạn số lần đặt/ngày | [thực hành, nhiều nguồn trùng nhau] [nextwatch](https://nextwatchaitool.com/articles/youtube-shorts-custom-thumbnails-are-live-who-can-upload-them-and-how), [Reap](https://reap.video/blog/how-to-add-custom-thumbnail-youtube-shorts) · sự cố của kênh 30/11/2026 (API nhận ảnh nhưng mất bìa dọc) | **Không bật `--cover`** khi chưa YPP. Bìa chỉ được chọn trong 3 khung YouTube gợi ý → tool đặt "khoảnh khắc bìa" ngay trong shot đầu (vật to, có chữ chủ đề) |
| Bìa là "biển quảng cáo": đơn giản, màu/bố cục mạnh nhưng không rối, hiện nhỏ trên điện thoại | [chính thức] [Thumbnail & title tips](https://support.google.com/youtube/answer/12340300), [Thumbnails: your video's billboard](https://blog.youtube/news-and-events/thumbnails-your-videos-billboard-on/) | `retention.cover_topic` (bìa phải có từ chủ đề); ≤ 4 chữ; chữ không đè vật chính |
| Gói (bìa + tiêu đề) đặt kỳ vọng, video phải trả đúng lời hứa ngay phút đầu | [thực hành, tài liệu nội bộ bị lộ của một studio lớn] [Tubefilter](https://www.tubefilter.com/2024/09/17/mrbeast-internal-production-guide-leaked-key-points/), [Simon Willison](https://simonwillison.net/2024/Sep/15/how-to-succeed-in-mrbeast-production/) | `cover_check`: chữ bìa phải xuất hiện trong 2 câu đầu (đã chặn đỏ) |

## 3. Kịch bản & giữ chân

| Phát hiện | Mức tin | Tool làm gì |
|---|---|---|
| Người xem quyết định trong **1–2 s**; mở giữa hành động; hook chỉ bằng chữ không đủ, cần chuyển động + hình mạnh | [thực hành] [Opus hooks](https://www.opus.pro/blog/youtube-shorts-hook-formulas), [vidIQ](https://vidiq.com/blog/post/get-more-views-youtube-shorts/) | Brief luật 9: khung 0 có vật chính to, đang chuyển động, diễn đúng câu hook |
| **Khoảng trống thông tin** (Loewenstein): tò mò sinh ra khi thấy rõ một câu hỏi cụ thể; khoảng trống quá rộng = câu kéo, quá hẹp = chán; phải đóng trong video | [nghiên cứu] [Golman & Loewenstein, CMU](https://www.cmu.edu/dietrich/sds/docs/golman/the-demand-for__and-avoidance-of__information.pdf) · [thực hành] [Descript](https://www.descript.com/blog/article/the-youtubers-guide-to-the-curiosity-gap-how-to-keep-your-audiences-interest) | Hook = MỘT câu hỏi cụ thể; payoff trả lời đúng câu đó (`retention.hook_check` + luật "hook must be true") |
| **Nêu ngộ nhận trước, rồi phá nó**: video chỉ nói đúng làm người xem tự tin hơn vào ý sai; nêu ý sai trước làm họ học và chú ý hơn | [nghiên cứu] luận án Derek Muller (ĐH Sydney 2008) — [Scientific American](https://www.scientificamerican.com/article/how-youtube-star-derek-muller-of-veritasium-is-challenging-scientific/), [Wikipedia](https://en.wikipedia.org/wiki/Derek_Muller) | Brief: shot 1–2 nói/diễn điều ai cũng tin, shot 2–3 cho nó vỡ trên hình (vật đổi trạng thái) |
| **Trình diễn trước, giải thích sau** + "kỳ vọng bị phá" là cò súng mạnh nhất của Shorts vật lý | [thực hành] [FluxNote physics](https://fluxnote.io/guides/viral-physics-youtube-shorts-ideas-2026) | Ý tưởng phải có một kết quả trình diễn được trong 2 s đầu (`ideas_brief`) |
| Độ dài: thử 15–35 s rồi đọc dữ liệu riêng | [thực hành] [Opus length](https://www.opus.pro/blog/ideal-youtube-shorts-length-format-retention) | Dữ liệu kênh: 30–40 s dẫn đầu → giữ 26–34 s, 7 shot |
| Hoạt hình chuyển động là định dạng mạnh nhất ở mảng khoa học/lịch sử; 3D chỉ đáng khi cần chiều sâu/cấu trúc ẩn | [thực hành] [Virlo](https://virlo.ai/agents/science-history-reels-mzcm5y), [ShortsFast 3D](https://shortsfast.com/blog/3d-animation-style-for-science-explainers-examples-and-production-choices/) | Chọn engine theo cơ chế: 3D cho va chạm/không gian, 2D cho số/quy trình |

## 4. Chuyển động & hiệu ứng

| Phát hiện | Mức tin | Tool làm gì |
|---|---|---|
| **Easing** bỏ cảm giác máy móc; **anticipation** báo trước; **follow-through/overshoot** cho cú dừng có trọng lượng; sang trọng = kiềm chế, chậm, chính xác | [thực hành, 12 nguyên lý Disney] [IBM Design](https://www.ibm.com/design/language/animation/classic-principles), [IxDF](https://ixdf.org/literature/article/ui-animation-how-to-apply-disney-s-12-principles-of-animation-to-ui-design) | `lib/motion` có sẵn `anticip`, `back`, `spring`; brief: mọi cú chạm dùng anticipation + overshoot, chuyển động máy êm (`spine.CALM`), không `linear` trừ rơi tự do |
| Mỗi giây phải dễ hiểu hơn, không phải nhiều hơn | [thực hành] [FluxNote strategy](https://fluxnote.io/guides/youtube-shorts-science-strategy) | ≤ 2 nhãn, ≤ 3 chữ/nhãn; một ý/shot |

## 5. Không làm (rủi ro)
- "Brainrot"/quá tải giác quan: hợp TikTok giải trí, phạt độ tin của kênh khoa học, gần ranh "nội dung lặp/không chân thực".
- Hashtag nhồi, câu kéo sai sự thật: rủi ro chính sách (`policy.py`) và mất niềm tin.
- Bật bìa tuỳ chỉnh trước YPP: đã làm mất ảnh Shorts (30/11/2026).

## 6. Đo lại (sau 14 ngày, `studio.py analytics`)
Viewed vs. swiped away · giây rơi trung vị (mục tiêu lùi khỏi 5–7 s) · % xem trung bình · nguồn YT_SEARCH · cột Hashtag.
