# Tăng trưởng & kiếm tiền cho kênh Shorts — số liệu đã kiểm (29/11/2026)

Ghi lại để không ra quyết định theo bài quảng bá trên mạng (vd "10 prompt ra $10k/tháng" — kênh trong bài là kênh
**video dài**: 416.900 giờ xem / 5,8 triệu view; doanh thu đó đến từ quảng cáo video dài, Shorts trả thấp hơn nhiều
trên mỗi view).

## Điều kiện YouTube Partner Program (YPP)

| | Hiện tại | Kênh mới xin từ **01/02/2027** |
|---|---|---|
| Đường video dài | 1.000 sub + 4.000 giờ xem hợp lệ / 12 tháng | 1.000 sub + **8.000** giờ / 365 ngày |
| Đường Shorts | 1.000 sub + 10 triệu view Shorts hợp lệ / 90 ngày | 1.000 sub + **20 triệu** view Shorts / 90 ngày |

- Giờ xem từ feed Shorts **không** tính vào ngưỡng giờ xem video dài.
- View Shorts hợp lệ = người xem ở lại quá vài giây đầu, **không tính lượt lặp** → kết thúc nối vòng là lựa chọn kể
  chuyện, không phải cách tăng view kiếm tiền.
- Kênh đã trong YPP không bị ảnh hưởng bởi thay đổi 2027.
- Tầng thấp hơn (fan funding, Shopping, Creator Partnerships): 500 sub + 3.000 giờ / năm hoặc 3 triệu view Shorts / 90 ngày.

## Bìa (thumbnail) cho Shorts

- Bìa tự tải lên cho Shorts: từ 07/2026 cho kênh trong YPP; API nhận bìa dọc cho Shorts từ 03/11/2026, sau khi video xử lý
  xong ([thumbnails.set](https://developers.google.com/youtube/v3/docs/thumbnails/set),
  [lịch sử API](https://developers.google.com/youtube/v3/revision_history)). Tool tự gửi rồi kiểm lại ảnh dọc. Không có A/B
  test cho bìa Shorts.
- Bìa hiện ở trang chủ và tab Home/Shorts của kênh — **không hiện trong feed lướt** (feed tự phát video).
- Nếu YouTube không nhận bìa: chọn một khung hình có sẵn trong video → tool cho bìa chính khớp câu mở đầu và lấy khoảnh khắc trong
  3 shot đầu, để khung bạn chọn trên YouTube giống bìa TikTok/Reels.
- Kích thước YouTube khuyên: 9:16, 2160×3840 (tối thiểu cao 640 px). Tool xuất 1080×1920.

## API đăng video (upload-yt)

- Dự án API chưa kiểm định **không** bị khoá private (audit chỉ để xin thêm hạn mức).
- Hạn mức mặc định: 100 lượt `videos.insert`/ngày + 10.000 điểm/ngày cho lệnh khác (`captions.insert` 400,
  `playlistItems.insert` 50, `playlists.insert` 50, `videos.update` 50).
- App OAuth ở chế độ Testing: refresh token hết hạn sau 7 ngày.

## Số liệu lấy được qua API (YouTube Analytics API v2, kiểm 11/2026)

- Có: views, engagedViews, phút xem, thời lượng / % xem trung bình, sub được/mất, like/share/comment theo video;
  đường giữ chân 100 điểm/video (`audienceWatchRatio`, `relativeRetentionPerformance` — phải lọc từng video); nguồn view
  `insightTrafficSourceType` (SHORTS = lướt feed, YT_SEARCH + từ khoá đã gõ, HASHTAGS, PLAYLIST…); `creatorContentType`
  (SHORTS / VIDEO_ON_DEMAND); quốc gia, tuổi/giới. Quyền: `yt-analytics.readonly` (+ `youtube.readonly`).
- Không có: "viewed vs swiped away", lượt hiển thị/CTR của Shorts (chỉ trong YouTube Studio); doanh thu cần YPP.
- Trễ 48–72 giờ. Từ 16/11/2026 view tính cả xem chung (co-view).
- TikTok (Display API `video.list`) và Instagram (Graph API insights Reels) cũng có số liệu cho chính tài khoản, nhưng
  cần app nhà phát triển riêng được duyệt — chưa nối vào tool.

## Cách tool áp dụng (vòng 24)

- Nhận diện kênh + series: `config/channel.json → identity`, chèn vào mọi brief (`vidlib/identity.py`).
- Từ khoá thật: gợi ý tìm kiếm YouTube (`vidlib/keywords.py`, `studio.py keywords`) — không dùng "lượng tìm kiếm" AI đoán.
- Lịch: ý tưởng vai trò `search` / `viral`, `identity.search_share` = 40% search.
- Bìa khớp hook: `retention.cover_check` (chặn đỏ), `lean.cover` lấy biến thể đầu tiên khớp.

## Nguồn

- YouTube Partner Program overview & eligibility — https://support.google.com/youtube/answer/72851?hl=en
- Thay đổi ngưỡng YPP 2027 — https://support.google.com/youtube/answer/12843009?hl=en
- What are qualified watch hours and Shorts views (YouTube blog, 12/08/2026) —
  https://blog.youtube/news-and-events/youtube-monetization-qualified-watch-hours-shorts-views/
- Add custom thumbnails on YouTube — https://support.google.com/youtube/answer/72431?hl=en
- Tubefilter (24/07/2026) — https://www.tubefilter.com/?p=193294 · PPC Land —
  https://ppc.land/youtube-ends-2-year-wait-for-shorts-thumbnails-but-blocks-a-b-testing/
- YouTube Analytics API: metrics — https://developers.google.com/youtube/analytics/metrics · dimensions —
  https://developers.google.com/youtube/analytics/dimensions · channel reports —
  https://developers.google.com/youtube/analytics/channel_reports
- YouTube Data API: videos.insert — https://developers.google.com/youtube/v3/docs/videos/insert · quota —
  https://developers.google.com/youtube/v3/determine_quota_cost · audits —
  https://developers.google.com/youtube/v3/guides/quota_and_compliance_audits
- OAuth refresh token expiration — https://developers.google.com/identity/protocols/oauth2
