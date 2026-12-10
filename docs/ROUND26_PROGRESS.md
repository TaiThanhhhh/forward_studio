# Vòng 26 — tiến độ (`docs/ROUND26_PROMPT.md` · handoff: `docs/ROUND26_HANDOFF_PROMPT.md`)

Nhánh: `round-26-viewer-review-title-hashtags`. Hoàn tất 11/12/2026. Kết quả: `docs/ROUND26_REPORT.md`.

| WP | Việc | Trạng thái | Bằng chứng |
|---|---|---|---|
| WP-0 | Kéo số liệu kênh (`analytics --days 7`) | ✅ | `reports/analytics-2026-12-05.md` (gitignore; chạy lại ngày 09/12 khi tiếp quản) |
| WP-0 | Báo cáo: view trực tiếp (`⚡`) trong khoảng trễ `< 72h`, cột `%` view từ hashtag, dòng thí nghiệm hashtag, `brief_block` có độ dài + giây rơi | ✅ | `88ced67` (`vidlib/analytics.py`, `tests/test_round26.py::AnalyticsRound26`) |
| WP-1 | Hashtag cuối tiêu đề, ghép một lần trong `qareport.platform_seo` (`seo.title_hashtags`, CamelCase `display`) | ✅ | `7223a0d`, `041af26` (`tests/test_round26.py::TitleHashtags`) |
| WP-1 | `policy`: đếm hashtag tiêu đề + mô tả; cảnh báo cặp hashtag lặp `> 3/7` video | ✅ | `7223a0d` (`test_policy_counts_title_tags…`) |
| WP-1 | Brief: hashtag viết theo cách hiển thị, không tự chèn `#` vào tiêu đề | ✅ | `7223a0d` (`prompts/storyboard_brief.md`) |
| WP-2 | Hiệu chỉnh `harsh-viewer` (2 lượt mù → truy nguyên) | ✅ | `e3d18c0` (`.claude/agents/harsh-viewer.md`) |
| WP-3 | Review vòng 1 (`r1`) cả 7 video tuần 13–19/12 | ✅ | `qa/round26/review/*-r1.md` (7/7 video, gitignore) |
| WP-4 | Sửa lỗi tầng `tool` lặp lại qua các vòng review + unit test | ✅ | `6cba789`, `0ee7096`, `56522cf`, `280e92a`, `041af26`, `85146dd`, `8fe25d6`, `3909ad2` (481 test xanh) |
| WP-4 | Nâng cấp 7 video, render thật (`TTS_PROVIDER=edge`, không `--accept-qa`) và review `r2`/`r3` | ✅ | 7/7 video đủ 3 vòng (`qa/round26/review/*-r3.md`), vá sự thật sau `r3`, QA vàng 0 đỏ, `policy` 0 lỗi; thêm `aa7bf2c` (490 test xanh) — bảng điểm ở `docs/ROUND26_REPORT.md` mục 3 |
| WP-5 | Cập nhật `projects/WEEK_2026-12-13.md` + `upload-yt --dry-run` + đề xuất tiêu đề lô hẹn giờ | ✅ | Dry-run 7/7 dán nguyên văn; chủ kênh duyệt 10/12 → hẹn giờ thật 7/7 (13–19/12 07:00); đề xuất tiêu đề 05–12/12 chưa áp |
| WP-6 | `CHANGELOG.md` (4.6.0), `DECISIONS.md`, `HUONG_DAN.md`, `CLAUDE.md`, `ROUND26_REPORT.md`, ruff + test + smoke xanh, commit & push nhánh | ✅ | ruff sạch · 490 test OK · smoke exit 0 · commit docs + push `round-26-viewer-review-title-hashtags` (không merge `main`) |

## Trạng thái cuối
Cả 7 video đã hẹn giờ trên YouTube. Điểm r1 → r3 và các việc chuyển sang vòng 27: `docs/ROUND26_REPORT.md`.
