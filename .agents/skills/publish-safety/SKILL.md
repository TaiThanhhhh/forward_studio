---
name: publish-safety
description: Luật an toàn kênh YouTube, TikTok và bản quyền khi đăng hoặc đọc analytics. Dùng khi sửa vidlib/publish/** hoặc chạy upload-yt, retitle-yt, comment-yt, tiktok-post, analytics.
---

# Luật vùng code: `vidlib/publish/` (An toàn kênh — BẮT BUỘC)

- **Nhịp đăng chuẩn (D-058):** **2 video / ngày** lúc **`07:00`** và **`20:00` giờ VN (`+07:00`)** (= `00:00Z` / `13:00Z` UTC); ưu tiên phim dài `07:00`, phim ngắn `20:00`.
- **Upload mặc định riêng tư:** YouTube upload mặc định `private`; TikTok API đăng `SELF_ONLY`. Không bao giờ tự đăng công khai hay gửi thật khi chủ kênh chưa xác nhận.
- **`--dry-run` bắt buộc cho mọi lệnh ghi:** mọi lệnh gọi API ghi (`upload-yt`, `retitle-yt`, `comment-yt`, `tiktok-post`) phải hỗ trợ `--dry-run`, in rõ số đơn vị quota dự kiến / payload sẽ gửi, và hỏi xác nhận trước khi gửi thật.
- **Cấm sửa hàng loạt:** không viết lệnh sửa hàng loạt nhiều video cùng lúc (chỉ được đọc hàng loạt như `analytics` hoặc chuẩn bị kit offline).
- **Giới hạn tiêu đề & bình luận:**
  - Mỗi video đổi tiêu đề tối đa **1 lần**, chỉ sau khi công khai ít nhất **3 ngày**; tiêu đề phải đúng sự thật nội dung.
  - Mỗi video tối đa **1 bình luận mồi** riêng, không lặp 20 bình luận gần nhất, không xin like/sub/comment spam, không chứa link.
  - Tiêu đề ghép hashtag duy nhất một chỗ ở `qareport.platform_seo` (D-026-1); không gắn tên kênh khác (`seo.brand_blocklist`).
- **Nhãn AI & sức khoẻ (D-054):** YouTube mặc định `altered_content = false`, TikTok `tiktok_aigc = true` (quyết riêng); video có cảnh trông như quay thật thì hỏi chủ kênh và ghi `publish.youtube_shorts.altered_content = true`; video sức khoẻ kèm `"Educational content, not medical advice."`, không xưng chuyên gia hay kê liều.
- **Bìa YouTube (D-041):** mặc định đặt bìa 9:16, nhưng chỉ SAU khi YouTube xử lý xong video và phải kiểm lại đã thành ảnh dọc; tắt bằng `--no-cover`, đặt lại bằng `--cover-only`.
- **Bảo mật token:** không in API key/OAuth token ra log; không bao giờ sửa hoặc commit `config/yt_token.json`, `*client_secret*.json`, `.env*`.
