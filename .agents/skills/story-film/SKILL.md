---
name: story-film
description: Chế độ phim ngắn liền mạch (story_film v2/v3, D-030–D-032). Dùng khi viết, sửa hoặc kiểm duyệt storyboard/code có bật cờ story_film.
---

# story-film — Mỗi video là một phim ngắn liền mạch

Kích hoạt khi `storyboard.story_film = true` hoặc `brand/motion_system.json → story_film = true`.

## Luật bắt buộc (`story_lint` chặn ĐỎ)
1. **Một câu = một shot (`one_line_per_shot`):** tách câu giữ `Dr.` và số thập phân; mỗi câu nói tương ứng một cảnh hình mới.
2. **Đổi hình thật sự (`shot_variety`):** hai shot liền nhau phải khác nơi chốn, vật chính, cỡ cảnh hoặc bố cục (không đứng nguyên chỗ chỉ đổi nhẹ camera).
3. **Không người thừa (`idle_extra`):** nhân vật trên hình phải đang làm đúng hành động câu nói hoặc được nhắc trực tiếp trong VO; cấm nhân vật phụ đứng nói/vẫy tay "cho có chuyển động".
   - **Có hồn (D-048):** phim mới luôn bật `takes.T1.soul` (da, tóc, áo của nhân vật chính), có ít nhất một cảnh cận mặt ở câu cảm xúc, và `foley` rơi đúng từ; nền tiếng và bước chân tool tự thêm.
   - **Phông bậc cao (D-049):** phim mới bật thêm `takes.T1.soul.place: true` (bóng nắng thật, kính và nước soi trời, nhà có khối, lá bay, hơi nước, bóng tiếp đất). Dựng nơi mới thì soát đủ 8 mục ở `prompts/reference/three_stage.md`.
   - **Nhịp theo từ (D-047):** trong cùng một nơi, mỗi câu phải có ít nhất một thay đổi bám đúng chữ đang đọc: vật (`{shot, word, v}`), số chạy (`label_chip.values`) hoặc cảm xúc nhân vật (`react`).
   - **Mỗi cụm từ một hình (D-051):** phim mới khai 3–10 cận cảnh trong `scripts/closeup_cuts.py`: câu nhắc vật hay bộ phận nào thì cắt sang đúng vật đó. Thứ tự: giọng → `scripts/closeups.py --film <slug>` → `fit_flight.py` → dựng. Nhãn chữ của cảnh không được hiện trong lúc cận cảnh che khung.
   - **Phim bằng Blender (D-055):** viết hàm trong `scripts/blender_films.py` (mẫu: `foot`): `foot_cams` = 12–15 góc `cam(...)` (sát sàn, toàn, cận mặt, macro, và các góc chui hẳn vào trong cơ thể `nerve`, `press`, `axon`), không để một máy lượn qua lượn lại; `foot_acting` = các động tác `do(...)` với đích bàn chân, bàn tay thật; hiệu ứng là kênh `chan(...)` bám từ đang đọc. Mỗi câu phải có một thay đổi thấy được trong hình (sóng nhìn xuyên, tay, nét mặt, tín hiệu); mặt nhân vật có mặt trong khung ở đầu, giữa và cuối phim. Xem `--stills 4` trước khi dựng đủ khung.
4. **Hook sạch (`hook_clean`):** câu đầu hành động đúng tiêu đề ≤ 2.5 s (theo `vidlib/plan/pace.py`), không nhãn rời đè chủ thể.
5. **Giải pháp cuối video (`question_arc.takeaway`):** bắt buộc có `{shot, text, source}` ≤ 18 từ có nguồn; chủ đề sức khoẻ chỉ cung cấp thông tin, không kê toa.
6. **Liền mạch thế giới (`story`):** khai `{"lead", "world", "places": [≤ 3 sets]}`; chuyển cảnh chỉ `cut`, `match`, `fade`; không `handheld`, không `orbit > 20°`, không thanh tiền cảnh giả, không nhịp phồng-xẹp giả.

## Kỹ thuật hình & nhịp
- **Hợp đồng nhịp một nguồn (`vidlib/plan/pace.py`):** đọc `config/channel.json → pace` (`hook_sec: 2.5`, `program_wps: 2.7`, `shot_max: 6.5/7.0`).
- **Không mờ & né phụ đề:** kẹp `dof.cinf ≤ 2.2`, `CAP_SAFE` cố định cả shot (không giựt zoom), góc quanh `card2d ≤ ±30°`, nhân vật giấy vẽ 30 fps (`anim_step: 1`) và không đứng xuyên đồ nội thất.
- **Giải thích bằng 2D, hành động bằng 3D:** cơ chế vi mô/biểu đồ dùng `html` `scene` + icon chi tiết; hành động không gian/cơ thể dùng `three` `stage` có `set_dressing` ≥ 12 món/nơi (`python studio.py dressing list`).
- **Di chuyển thật:** động từ di chuyển tự gắn tốc độ từ `config/locomotion.json` + máy `follow_lock` (dùng `stationary: true` chỉ khi ở máy chạy/xe đạp tại chỗ).
