# Hướng dẫn vận hành `forward_studio`

Công cụ tạo YouTube Shorts khoa học và vật lý cơ thể hoàn toàn bằng code cho kênh **@go-forwardd**.

## 1. Cài đặt nhanh
1. Cài Python 3.10+, FFmpeg và Edge/Chromium (Playwright).
2. Cài thư viện: `pip install -r requirements.txt -r requirements-dev.txt`.
3. Tạo file `.env` cục bộ (không commit) với `ELEVENLABS_API_KEY` (tuỳ chọn; không có thì đặt `TTS_PROVIDER=edge`).
4. Kiểm tra môi trường: `python studio.py doctor`.

## 2. Làm một video mới
1. **Tạo ý tưởng:**
   `python studio.py ideas "running biomechanics"`
   Xem danh sách trong `ideas/<slug>/ideas.json`, rồi chọn ý tưởng:
   `python studio.py ideas <slug> --pick 1`
2. **Dựng video:**
   `python studio.py video <slug>`
   - Nếu dừng ở `look_check` (exit 11): mở `projects/<slug>/qa/look/sheet.jpg` xem trước, đạt thì chạy tiếp với `--look-ok`.
   - Nếu dừng ở `qa_failed` (exit 12): mở `projects/<slug>/qa/report.html` xem lỗi đỏ để sửa, hoặc thêm `--accept-qa` nếu tự duyệt.
3. **Thành phẩm:** nằm gọn trong `projects/<slug>/out/`: `final.mp4`, `cover-9x16.jpg`, `captions.srt`, `post.md`.

## 3. Sửa một chỗ, không dựng lại cả video
- Xem shot nào phải làm lại và vì sao (vài giây, không vẽ gì): `python studio.py dirty <slug>`
- Chỉ làm lại vài shot rồi nối lại bản cuối: `python studio.py redo <slug> C05 C07`
- Chỉ vẽ lại một khoảng khung trong shot: `python studio.py redo <slug> C05 --frames 30-60`
- Xem nháp nhanh nửa cỡ, không đụng bản cuối: `python studio.py redo <slug> C05 --draft`
- Ghi lỗi, duyệt hoặc xem trạng thái một shot: `python studio.py shot <slug> C05 --fix "nhãn che mặt"` · `--approve` · (không cờ = xem)
- Vừa sửa mã dựng hình mà chưa muốn đổi các shot đã ưng: thêm `--keep-others` vào `redo`. Trước khi đăng nên dựng lại hết một lần.

## 4. Âm thanh thật (SFX & Nhạc)
- Giải nén gói âm thanh bản quyền rõ (Sonniss GDC, Kenney Interface Sounds) vào `assets/sfx/_src/<tên-gói>/` (đã gitignore).
- Chạy `python scripts/sound_import.py` để cắt khoảng lặng, chuẩn hoá −1 dBTP sang `assets/sfx/<cue>.wav` và ghi nguồn vào `rights/ledger.json`.
- Nhạc nền đặt theo mood vào `assets/music/<mood>/` và khai báo trong `config/music_pack.json`.

## 5. Đăng YouTube và theo dõi số liệu
- Kiểm tra trước khi gửi: `python studio.py upload-yt <slug> --dry-run`
- Tải lên chế độ riêng tư: `python studio.py upload-yt <slug>` (chủ kênh tự duyệt công khai trong YouTube Studio).
- Đăng và hẹn giờ theo bảng lịch (mặc định kênh: từ 08/01/2027 **mỗi ngày 1 video lúc `07:00` giờ VN `+07:00`**, D-069; bảng `WEEK_*.md` hỗ trợ ghi `DD/MM HH:MM` từng dòng, kèm bìa 9:16, phụ đề): `python studio.py upload-yt --week projects/WEEK_<ngày>.md --time 07:00` (thêm `--dry-run` để xem trước)
- Đặt lại bìa cho video đã tải lên: `python studio.py upload-yt <slug> --cover-only`
- Đăng bình luận mồi cho các video vừa công khai: `python studio.py upload-yt --seed-comment`
- Đổi tiêu đề (tối đa 1 lần sau ≥ 3 ngày công khai): `python studio.py retitle-yt <slug> --title-idx 2`
- Đọc số liệu Analytics: `python studio.py analytics --days 28`

## 6. Giao diện web
Chạy `python studio.py ui` để quản lý dự án, xem trước và chạy pipeline trên trình duyệt.
