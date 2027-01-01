# AGENTS.md — Nguồn hướng dẫn duy nhất cho AI (forward_studio)

`forward_studio` là pipeline dựng YouTube Shorts khoa học và vật lý cơ thể hoàn toàn bằng code cho kênh **@go-forwardd** ("forward.").

## 1. Quy ước ngôn ngữ và nhận diện
- **Nội dung khán giả thấy/nghe** (VO, `text_fx`, nhãn trên hình, phụ đề `.srt`, thumbnail, tiêu đề, mô tả, hashtag): **tiếng Anh tự nhiên**.
- **Giao diện người làm** (trả lời, `scripts.html`, log, báo cáo QA): **tiếng Việt**.
- **Đường chính (duy nhất được ưu tiên chạy, test và tối ưu):**
  `ý tưởng → storyboard → giọng (ElevenLabs / Edge) → dựng code (three + html) → chữ & âm thanh → QA → đăng`.
- **Engine chính:** `engines/three` (cảnh 3D, vật lý, cơ thể, ánh sáng) và `engines/html` (số liệu, quy trình, chữ động, nhân vật 2D).
- **Experimental (không tự chọn trong chế độ mặc định):** Google Flow (`flow_share = 0`).
- **Độ dài theo nội dung (D-050):** không gán sẵn số câu hay số giây; câu nào xoá đi mà người xem không mất gì thì bỏ. Phần đông phim rơi vào 30–42 giây; quá 45 giây phải ghi `long_reason`. `--length short|long|deep` chỉ dùng khi chủ kênh yêu cầu.
- **Phim dài và ngắn xen kẽ (D-056, chủ kênh chốt 26/12/2026):** phim ngắn khoảng 45–55 giây, phim dài khoảng 70–85 giây; phim nào cũng đi thêm một tầng "vì sao" có nguồn. Thêm nội dung thật, không kéo giãn.
- **Nhịp đăng (D-069, chủ kênh chốt 01/01/2027; thay D-062; phim hẹn tới hết 07/01/2027 vẫn theo lịch cũ 07:00 và 20:00 (D-058)):** từ 08/01 tới 21/01/2027 **mỗi ngày 1 video, không để trống ngày nào**, lúc **07:00 giờ VN (`+07:00`)** (= 19:00 giờ New York hôm trước); xen kẽ phim dài và phim ngắn. Đo lại 22/01/2027.
- **Phong cách:** thống nhất theo `brand/motion_system.json` và style chữ ký đặt ở `config/channel.json → styles.default` (không xoay style ngẫu nhiên mỗi video).

## 2. Lệnh thường dùng
- **Tạo ý tưởng:** `python studio.py ideas "<chủ đề>"` → `python studio.py ideas <slug> --pick N`
- **Chạy pipeline một video:**
  `python studio.py video <ý tưởng|slug> [--from STAGE] [--only STAGE] [--style ID] [--voice NAME] [--length short|long|deep] [--look-ok] [--accept-qa] [--dry-run]`
- **Sửa vài shot (không dựng lại cả video, D-036):**
  `python studio.py dirty <slug>` (shot nào phải làm lại, vì sao) · `python studio.py redo <slug> C05 [C07…] [--frames 30-60] [--draft] [--keep-others]`
  · `python studio.py shot <slug> [C05…] [--approve | --fix "lỗi" | --unpin]`
- **So sánh phong cách:** `python scripts/style_compare.py --styles plate-night,cinema3d-night`
- **Giao diện web:** `python studio.py ui [--port 8765] [--no-open]`
- **Kiểm tra môi trường & dự án:** `python studio.py doctor` · `python studio.py status <slug>` · `python studio.py styles` · `python studio.py voices`
- **Đăng và đo YouTube:**
  - `python studio.py upload-yt <slug> [--dry-run] [--schedule "DD/MM HH:MM"]` (từ 08/01/2027: `07:00` `+07:00`, mỗi ngày một video, D-069; lô trước đó giữ `07:00` và `20:00`)
  - `python studio.py retitle-yt <slug> --title-idx N | --title "..." [--dry-run]`
  - `python studio.py comment-yt <slug> [--dry-run]`
  - `python studio.py analytics [--days 28]`

## 3. Luồng stage và exit code
`projects/<slug>/storyboard.json` là nguồn sự thật duy nhất của một dự án.
Exit code: `0` done · `2` need_storyboard · `3` storyboard_invalid/lint_failed · `4` confirm_map · `5` need_ideas · `6` pick_idea · `10` waiting_clips · `11` look_check (`--look-ok`) · `12` qa_failed (`--accept-qa`) · `13` animatic_check (`--animatic`) · `14` sample_check (`--sample`).

## 4. Quy tắc bắt buộc khi sửa code
1. **Không viết lại hàm đã có:** easing chỉ dùng `lib/motion`; chia cụm chữ chỉ dùng `lang.phrase_chunks`; ghi WAV dùng `vidlib/core/wav.py`.
2. **An toàn kênh YouTube (bắt buộc):**
   - Mặc định upload ở chế độ `private`. Mọi lệnh gọi API ghi phải có `--dry-run`, in số đơn vị quota dự kiến và hỏi xác nhận trước khi gửi thật.
   - Không có lệnh nào sửa hàng loạt nhiều video cùng lúc (chỉ được đọc hàng loạt).
   - Mỗi video chỉ đổi tiêu đề tối đa **1 lần**, sau khi công khai ít nhất **3 ngày**.
   - Mỗi video chỉ đăng **1 bình luận mồi** riêng, không lặp lại 20 bình luận gần nhất, không xin like/sub, không chứa link.
   - Tiêu đề gây tò mò nhưng phải đúng sự thật nội dung video.
3. **Bản quyền & bí mật:**
   - Không commit API key, token hay file âm thanh thương mại (`assets/sfx/*.wav`, `assets/sfx/*.mp3`, `assets/sfx/_src/`, `assets/music/` nằm trong `.gitignore`). Dùng biến môi trường.
   - Không cài skill/plugin từ `vendor/`; thư mục `vendor/` chỉ để đọc tham khảo.
4. **Cổng kiểm bắt buộc sau mỗi thay đổi (hoặc chạy gọn `python scripts/gates.py`):**
   - `python -m ruff check .`
   - `python -m unittest discover -s tests -t .`
   - `python scripts/smoke.py`
   - `python scripts/visual_regression.py`
   - `python scripts/baseline_check.py` (khi tái cấu trúc: lệch thời lượng ≤ 1 frame, ΔLUFS ≤ 0.3, SSIM contact sheet ≥ 0.98).

## 5. Tài liệu tham khảo thêm
- Kiến trúc & bản đồ thư mục: `docs/ARCHITECTURE.md`
- Các quyết định kỹ thuật & phân giải mâu thuẫn: `docs/DECISIONS.md`
- Chuẩn hình ảnh & nhân vật: `docs/VISUAL_BIBLE.md`
- Kịch bản, máy quay, đóng gói (có số đo): `docs/PLAYBOOK.md`
- Rủi ro chính sách YouTube: `docs/YOUTUBE_RISK.md`
- Hướng dẫn cho người vận hành: `HUONG_DAN.md`
- Spec viết storyboard: `prompts/storyboard_brief.md`
- Dựng và soi phim Blender (đọc trước khi sửa `engines/closeup/**`, `scripts/films/**`): `.agents/skills/blender-film/SKILL.md`
