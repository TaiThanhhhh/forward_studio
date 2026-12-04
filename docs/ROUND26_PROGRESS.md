# Vòng 26 — tiến độ (`docs/ROUND26_PROMPT.md`)

Nhánh: `round-26-viewer-review-title-hashtags`. Cập nhật sau mỗi việc.

| WP | Việc | Trạng thái | Bằng chứng |
|---|---|---|---|
| WP-0 | Kéo số liệu tới 05/12 (`analytics --days 7`) | ✅ | `reports/analytics-2026-12-05.md` (gitignore) |
| WP-0 | Báo cáo: view trực tiếp cho video trong khoảng trễ, cột % view từ hashtag, dòng thí nghiệm hashtag, brief có độ dài + giây rơi | ✅ | `vidlib/analytics.py`, `tests/test_round26.py` (AnalyticsRound26) |
| WP-1 | Hashtag cuối tiêu đề, ghép một lần trong `qareport.platform_seo` (`seo.title_hashtags`) | ✅ | `tests/test_round26.py` (TitleHashtags) |
| WP-1 | `policy`: đếm hashtag tiêu đề + mô tả; cảnh báo cặp hashtag lặp > 3/7 video | ✅ | test `policy_counts_title_tags…` |
| WP-1 | Brief: hashtag viết theo cách hiển thị, không tự chèn `#` vào tiêu đề | ✅ | `prompts/storyboard_brief.md` |
| WP-1 | `post.md` 7 video có tiêu đề mới + `upload-yt --week … --dry-run` | ⏳ | làm ở WP-5 sau khi sửa video |
| WP-2 | Hiệu chỉnh `harsh-viewer` trên video bánh mì | ⏳ | `qa/round26/review/why-toast-falls-butter-side-down-r0.md` |
| WP-3 | Review vòng 1 cả 7 video + bảng quyết định | ⏳ | |
| WP-4 | Sửa tầng tool / từng video, render lại, review lại | ⏳ | |
| WP-5 | Gói tuần + dry-run + đề xuất tiêu đề 8 video đã hẹn giờ | ⏳ | |
| WP-6 | Tài liệu, commit, push | ⏳ | |

## Ghi chú
- `scripts/smoke.py`: cả 5 ca `exit 3 lint_failed` **có sẵn từ trước vòng này** (đã kiểm trên mã trước thay đổi bằng
  `git stash`): storyboard mẫu của smoke chưa qua cổng giữ chân vòng 23 (hook thiếu khoảng trống tò mò, chữ bìa "TEST?!"
  không khớp hook, thiếu re-hook). Sửa ở WP-6.
