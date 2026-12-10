# Vòng 26 — báo cáo (10/12/2026)

Nhánh `round-26-viewer-review-title-hashtags`. Luật gốc: `docs/ROUND26_PROMPT.md`. Bàn giao: `docs/ROUND26_HANDOFF_PROMPT.md`.
Tiến độ từng WP: `docs/ROUND26_PROGRESS.md`. File này không ghi số view hay % giữ chân của từng video. Số liệu kênh nằm ở
`reports/` (gitignore).

## 1. Kết luận nhanh

- **Hệ thống:**
  - Có người duyệt khó tính chấm hai lượt (mù → truy nguyên).
  - Tiêu đề YouTube có 1–2 hashtag, ghép ở một chỗ.
  - Báo cáo analytics đo được view từ trang hashtag.
  - 11 commit sửa engine/công cụ; 10 commit có unit test, riêng `3909ad2` (vật liệu cinema) kiểm bằng khung hình.
- **7 video tuần 13–19/12:** mỗi video có 3 vòng review, QA 0 đỏ, `policy` 0 lỗi.
  - **Chưa video nào đạt ngưỡng** `overall ≥ 7.5`. Điểm cuối nằm trong khoảng 5–6/10, tăng từ 3.8–5.0 ở `r1`.
  - Phần còn thiếu nằm ở tầng tool và cấu trúc: đoạn giữa đứng yên, hook bằng vật trông như đồ chơi, giọng TTS dự phòng.
  - Các việc này chuyển sang vòng 27 (mục 6).
- **Sau `r3`** (trần 3 vòng) chỉ sửa chỗ sai sự thật hoặc mâu thuẫn giữa hình và lời. Danh sách ở mục 4.
- **Chủ kênh cho đăng** sau khi duyệt/sửa xong (10/12). Lịch 13–19/12, 07:00, đã hẹn giờ bằng `upload-yt --week`.
  Kết quả ghi trong `projects/WEEK_2026-12-13.md`.

## 2. Đã làm theo WP

| WP | Việc | Kết quả |
|---|---|---|
| WP-0 | Analytics | View trực tiếp `⚡` cho video còn trong khoảng trễ 48–72 h; cột % view từ trang hashtag; dòng so sánh tiêu đề có/không hashtag; `brief_block` có độ dài + giây rơi (`88ced67`) |
| WP-1 | Hashtag tiêu đề | `seo.title_hashtags` + `channel.json → seo.title_hashtags`, ghép một lần ở `qareport.platform_seo`; `policy` đếm tag tiêu đề + mô tả, cảnh báo cặp tag lặp (`7223a0d`, `041af26`) |
| WP-2 | `harsh-viewer` | Subagent chỉ đọc, 9 tiêu chí, lượt mù khoá điểm → lượt truy nguyên (`e3d18c0`, `97aeed8`) |
| WP-3 | Review `r1` | 7/7 video (`qa/round26/review/*-r1.md`, gitignore) |
| WP-4 | Sửa + dựng lại + `r2`/`r3` | 11 commit tool (mục 5); 7 video dựng thật bằng `TTS_PROVIDER=edge`, không `--accept-qa` |
| WP-5 | Lịch tuần | `projects/WEEK_2026-12-13.md`: tiêu đề có hashtag, điểm, `--dry-run`, đề xuất tiêu đề lô 05–12/12 (chưa áp) |
| WP-6 | Tài liệu + kiểm | CHANGELOG 4.6.0, `D-026-*`, HUONG_DAN, CLAUDE.md, file này; ruff + unittest + smoke + `policy --all` |

## 3. Điểm `harsh-viewer` (overall · hook / giây 5–7 / đáng tin)

| Video | Dựng | r1 | r2 | r3 | Lướt ở (r3, lượt mù) |
|---|---|---|---|---|---|
| `why-raindrops-don-t-kill-us` | 3D cinema | 4.2 · 3/4/5 | 4.3 · 3/4/5 | **5.7** · 5/6/7 | 16.5 s |
| `why-ai-draws-extra-fingers` | 2D sticker | 4.5 · 4/4/5 | 5.7 · 6/6/6 | **5.5** · 6/6/3 | 2.8 s |
| `cats-survive-higher-falls-better-or-do-they` | 3D cinema | 4.4 · 5/3/5 | 4.5 · 4/3/6 | **5.0** · 6/3/6 | 5.5 s |
| `why-your-muscles-shake-on-the-last-reps` | 2D flat | 4.2 · 4/4/4 | 5.5 · 5/6/6 | **5.6** · 5/7/6 | 21.5 s |
| `how-does-hail-form-it-falls-up-first` | 3D cinema | 3.8 · 3/3/4 | 4.6 · 4/4/6 | **4.4** · 4/3/6 | 6.0 s |
| `gps-satellite-clocks-run-fast-every-day` | 2D cosmic | 4.1 · 3/5/6 | 6.3 · 6/7/7 | **5.3** · 5/5/7 | 6.5 s |
| `why-toast-falls-butter-side-down` | 2D line-boil | 5.0 · 5/3/7 | 6.0 · 6/5.5/7 | **5.3** · 6/5/4 | 15.0 s |

- Bốn video tụt điểm từ `r2` sang `r3`: toast, gps, ai-hands, hail.
  - Mỗi vòng là một subagent mới nhìn bằng mắt mới, nên điểm dao động.
  - Lượt `r3` bắt thêm lỗi sự thật trên hình: thước bánh mì chia sai vạch, ngón tay đếm sai, đồng hồ chạy khác nhịp, đá
    mưa đá trôi xuống lúc lời nói "falls up".
  - Các lỗi đó đã sửa sau `r3` (mục 4). Không review lại vì đã chạm trần.
- Mỗi video có ít nhất một khoảnh khắc `wow`:
  - **raindrops:** giọt lệ "drawn shape" biến thành giọt "real shape" hình bánh hamburger.
  - **ai-hands:** cửa sổ "patch ok" trượt qua bàn tay và sinh ra ngón thứ 6, trong khi "total count: —" vẫn trống.
  - **cats:** đường cong chấn thương vẽ trên mặt tiền, đuôi gạch đỏ "uncounted falls?".
  - **muscles:** twin "rep 1 · smooth | rep 12 · jerky" có vệt Marey.
  - **hail:** bổ đôi viên đá thấy lớp như củ hành; cú chạm đất quay chậm với số đo "102 mph" sống.
  - **gps:** tần số "10.22999999543 MHz" khoá về "10.23000000000 MHz".
  - **toast:** máy ngẩng từ bàn 75 cm lên bàn 3 m, theo trọn vòng 360° "full turn · butter up".

## 4. Video chạm trần 3 vòng — vá hậu-`r3` (chỉ sự thật / mâu thuẫn)

| Video | Vá sau `r3` | Kiểm lại |
|---|---|---|
| toast | Lát bánh nhìn nghiêng đúng tỉ lệ; bàn 3 m = 4× bàn 75 cm; thước 0–3 m chia vạch 1/3 (trước chia 1/4 nên vạch 0.75/1.5/2.25 m lệch nhãn); nhãn dời trái thước; khói thu nhỏ (`fx.s`); nhãn không mất chữ khi zoom (`aa7bf2c`) | QA 0 đỏ, `policy` 0 lỗi, soát khung |
| gps | Hai đồng hồ cùng nhịp (38 µs/ngày mắt không thấy); "on time" kim trùng đồng hồ ma; điện thoại cầm trong tay; máy C06 giữ cả thước; bỏ nhãn "same speed to the eye" bị che | QA 0 đỏ, `policy` 0 lỗi, soát khung |
| muscles | "rep 12" đủ chữ dưới kính lúp (giữ nhãn khi zoom) | QA 0 đỏ, `policy` 0 lỗi |
| ai-hands | Đếm ngón đúng: người 5 ngón / AI 6 ngón ở mọi shot; kính lúp lộ 2 ngón + 3 ngón sau cốc; xương 5 ngón | QA 0 đỏ, `policy` 0 lỗi |
| raindrops | Nhãn B "hits at 600+ mph" (tốc độ chạm đất, không phải lúc đang ngang giọt A); bỏ Marey B (chỉ một bóng bị cắt); giọt trên tay 14 → 6 mm, tia bắn thu theo; bình luận ghim một câu | QA 0 đỏ, `policy` 0 lỗi, soát khung |
| cats | C01: nhãn sống "falling · N mph" bám mèo + máy thấp nhìn lên (trước đó máy nhìn xuống làm mèo như đứng trên lan can, ngược với "past seven floors"); C03 "still falling · N mph"; mô tả bỏ câu "stops speeding up after about seven floors" (7 tầng mới ≈ 2/3 vận tốc cuối); claim C03 = K3; tiêu đề `#Cats #Science`; nhãn C02/C04 dời khỏi phụ đề, bỏ hàng nhà đối diện ở cảnh toàn | Dựng lại: QA vàng 0 đỏ, policy 0 lỗi; soát khung C01/C03/C04 |
| hail | Lúc nói "falls up" đá đi LÊN trong khung, có từ khung 0 (máy bám không trễ; trước đó trễ làm đá trôi xuống, khung 1–22 trống); máy C05 quay vào mặt bổ múi nên thấy vòng băng trong/đục (trước đó nhìn mặt kín); bỏ nhãn "pea size"/"golf ball size" (trên hình đá chỉ to ~1.6×, thật ~7×); đồng hồ truyện về bình thường ngay sau cú chạm (tia bắn không trễ ~1 s); nhãn cuối bám vào đá "hit at 102 mph / updraft 110+ mph" (trước đó "held up by" cạnh viên đá đã nằm dưới đất); bỏ thước thành tấm trắng | Dựng lại: QA vàng 0 đỏ, policy 0 lỗi; soát khung C01/C05/C07 |

## 5. Lỗi tầng `tool` đã sửa (mọi video sau tự hưởng)

| Lỗi review thấy | Sửa ở | Commit | Test (`tests/test_round26.py`) |
|---|---|---|---|
| Chip nguồn đè hook, lặp, cắt giữa từ | `vidlib/facts.py` | `6cba789` | `test_chip_once_per_source_short_and_never_cut_mid_word` |
| "3 m" → "3 M", "µs" → "ΜS" khi viết hoa | `vidlib/lang.py`, `engines/html/core.js` | `6cba789` | `test_caps_keeps_units_in_python_and_js_lists_match` |
| Tag TikTok lọt sang Reels/YouTube | `vidlib/qareport.py` | `6cba789` | `test_reels_and_youtube_drop_tiktok_only_tags` |
| Bìa rơi về nền code trống | `vidlib/retention.py`, `vidlib/pipeline.py` | `6cba789` | `test_cover_without_image_blocks_the_gate` |
| Lia spine lộ dải đen; lia dọc như vuốt Shorts | `vidlib/spine.py`, `engines/html/beats.js` | `0ee7096`, `56522cf` | `test_calm_spine_has_no_vertical_swipes` |
| Nhãn 3D bị vật nuốt / ra ngoài khung; khoá bị engine bỏ qua lặng lẽ | `engines/three/scenes/stage.js`, `engines/adapter.py` | `0ee7096`, `e24c9f7` | `test_placed_info_layer_rejects_silently_ignored_keys` + soát khung |
| Rung 18 Hz bị răng cưa ở 30 fps | `lib/motion` | `0ee7096` | `test_shake_frequency_never_above_quarter_fps` |
| Phụ đề cắt số/đơn vị, cụm mồ côi | `vidlib/lang.py`, `vidlib/autocaptions.py`, `vidlib/qareport.py` | `56522cf`, `85146dd`, `e24c9f7` | `test_srt_chunks_…`, `test_autocaptions_rebalances_…`, `test_burned_captions_share_srt_phrase_rules` |
| Loop cuối→đầu bị zoom ma | `vidlib/render.py`, `vidlib/timeline.py` | `280e92a`, `85146dd` | `test_matched_loop_bridge_does_not_zoom_warp` |
| Cú bay spine xé ngang shot twin | `vidlib/spine.py` | `280e92a` | `test_spine_breaks_around_twin_shots` |
| Thẻ chữ html trong video cinema | `vidlib/cinema_lint.py` | `280e92a` | `test_cinema_lint_blocks_titled_html_card_in_measured_cinema` |
| Diễn viên "bật" ở khung 0; đường twin cắt phụ đề | `engines/html/beats.js`, `vidlib/spine.py` | `041af26`, `8fe25d6` | soát khung |
| Bìa 3D không lấy đúng khung take; số trên bìa lạc màu | `vidlib/thumbs.py`, `vidlib/codeshot.py` | `8fe25d6`, `e24c9f7` | `test_cover_number_uses_style_warm_accent` + soát khung |
| Giọt mưa đục, túi dù vỡ cứng, tay thô | `engines/three/cinema.js` | `3909ad2` | soát khung |
| Nhãn html mất chữ khi zoom / ra khỏi khung | `engines/html/beats.js` | `e24c9f7`, `aa7bf2c` | `test_scene_label_fades_instead_of_truncating_when_camera_zooms` |
| Khói/hạt quá to khi zoom | `engines/html/beats.js`, `engines/html/__init__.py` | `e24c9f7` | `test_scene_fx_size_factor_validated_and_applied` |
| Cảnh toàn mặt tiền bị hàng nhà đối diện che | `engines/three/cinema.js` | `e24c9f7` | `test_apartment_set_can_drop_the_opposite_row` |
| Board worker crash khi có phụ đề | `engines/board/render.py` | `97aeed8` | `test_render_full_writes_only_word_timings` |

## 6. Xét từng gợi ý của reviewer

| Gợi ý | Quyết định | Vì sao |
|---|---|---|
| Bỏ hashtag khỏi tiêu đề (gps-r2 F9) | **Từ chối** | Thí nghiệm có đo của chủ kênh (WP-1); đo bằng cột "Hashtag" trong `analytics` (`D-026-3`) |
| "Your biceps runs", "teams drop out" (muscles-r3 F6) | **Từ chối** | "Biceps" là số ít; "drop out" đúng nguồn, đã rào đón (`D-026-4`) |
| Cats: dẫn JAVMA 1987 cho mẫu "7 tầng" | **Sửa khác** | Tóm tắt JAVMA 1987 không nói mẫu 7 tầng → giữ PetMD (disputed) + lời rào "seemed"; chip bách khoa bỏ năm truy cập |
| Bỏ hàng nhà đối diện để thấy cả mặt tiền | **Làm ở tool** | `set_opts.opposite: false`, dự án cũ không đổi (`D-026-8`) |
| Lỗi lặp ≥ 2 video (nhãn, phụ đề, bìa, chip…) | **Làm ở tool** | Mục 5 (`D-026-5`) |
| Đoạn giữa đứng yên 10–13 s (raindrops-r3 F1) | **Hoãn → vòng 27** | Cần đổi cấu trúc shot + linter; quá trần 3 vòng |
| Hook bằng tay đồ chơi, hạt bắn màu kem (raindrops-r3 F6) | **Hoãn → vòng 27** (đã vá tỉ lệ giọt) | Vật liệu tay/hạt là việc của engine |
| Phụ đề tách số đọc bằng chữ "two and / a half miles" (raindrops-r3 F7) | **Hoãn → vòng 27** | Bộ chia cụm mới chỉ giữ số viết bằng chữ số |
| Marey chỉ hiện một bóng bị cắt (raindrops-r3 F5) | **Hoãn → vòng 27** (đã bỏ ở B) | Cần linter đếm bóng trong vùng an toàn theo camera thật |
| Cats C02: hàng 10 mèo cùng khung, sáng hơn, nhãn "132" neo vào mèo (cats-r3 F1) | **Hoãn → vòng 27** | Dựng lại cả cảnh, quá trần; ứng viên mẫu cho "shot 2 có số thành hình" |
| Hail C02: vệt gió bốc lên trông như mưa rơi, đá chỉ là chấm (hail-r3 F3) | **Hoãn → vòng 27** | Vệt gió 18 m/s vẫn nhanh hơn đá ~10 m/s nên không sai vật lý; cần vệt kiểu sao chổi ở `cinema.js` |
| Nhãn 3D bị vật neo che / tự lật đè lên chữ (hail-r3 F5) | **Hoãn → vòng 27** (đã dời tay từng nhãn) | Engine cần đặt nhãn ngoài bán kính chiếu của vật + chặn đường dẫn cắt chữ |
| Đá mưa đá như nhựa, mèo khớp tròn (hail-r3 F8, cats-r3 F11) | **Hoãn → vòng 27** | Vật liệu/da nhân vật ở `cinema.js` |
| Câu hỏi "Who brings a cat to a vet?" đọc 5.5 từ/giây (cats-r3 F4) | **Hoãn** | Cần lồng lại giọng; gộp vào lượt ElevenLabs |
| Phụ đề tách tính từ / danh từ ("a falling / cat") (cats-r3 F9) | **Hoãn → vòng 27** | Mở rộng luật của `lang.phrase_chunks` |
| Đường nối twin chỉnh tinh | **Hoãn** | Đã sửa phần cắt phụ đề; phần còn lại là thẩm mỹ |
| Đổi tiêu đề các video 05–12/12 | **Chủ kênh quyết** | Thao tác ghi công khai (`D-026-7`); bảng đề xuất ở file lịch tuần |
| Lồng lại giọng ElevenLabs | **Chủ kênh quyết** | Edge TTS chưa có giấy phép thương mại rõ; làm trước khi bật kiếm tiền |

## 7. Đề xuất vòng 27 (đo bằng `python studio.py analytics`)

1. **Giây 5–12 không được đứng yên.** Linter chặn shot > 5.5 s mà máy chỉ `follow` vật, không có thay đổi trạng thái.
   Mỗi shot 2 phải có vật đổi trạng thái kèm số.
   - Đo: giây rơi trung vị (mục "Chỗ người xem rời") lùi khỏi 5–7 s; giữ ở giữa video tăng so với trung vị kênh.
2. **Hook vật thật, không đồ chơi.** Vật liệu da/tay, hạt nước dùng chung vật liệu nước có trọng lực, giọt dẹt khi chạm.
   `harsh-viewer` tiêu chí "Chất lượng hình" ≥ 7.
   - Đo: "giữ ở giây 3" ≥ trung vị kênh.
3. **Phụ đề số đọc bằng chữ + cụm danh từ.** Bộ chia cụm giữ nguyên khối "two and a half miles" và "a falling cat".
   Cân nhắc hiện chữ số trên phụ đề trong khi lời vẫn đọc bằng chữ. Nhãn 3D tự né vật neo, không để đường dẫn cắt chữ.
   - Đo: `harsh-viewer` không còn phát hiện "phụ đề cắt số".
4. **Thí nghiệm hashtag tiêu đề đọc kết quả** sau 14 ngày có video gắn tag.
   - Đo: cột "Hashtag" (% view từ trang hashtag) và dòng so sánh có/không hashtag. Nếu nhóm có tag không hơn thì đặt
     `seo.title_hashtags.count = 1` hoặc tắt.
5. **Tìm kiếm.** Tiêu đề vai trò search bắt đầu bằng đúng cụm người ta gõ (`studio.py keywords --check`).
   - Đo: nguồn `YT_SEARCH` và bảng "Từ khoá người ta gõ" có cụm của video tuần 13–19/12.

## 8. Kiểm chứng (11/12/2026)

| Kiểm | Kết quả |
|---|---|
| `python -m unittest discover -s tests -t .` | 490 test, OK (7 bỏ qua) |
| `python -m ruff check .` | All checks passed |
| `python scripts/smoke.py` | exit 0: 5/5 đường dựng (flowday, board, three, manim, html) dựng hết rồi dừng ở cổng QA, đúng như mong đợi (storyboard mẫu không có sổ dữ kiện) |
| `python studio.py policy --all` | 0 lỗi, 0 cảnh báo ở mọi video |
| QA bản cuối của 7 video | VÀNG · 0 đỏ (cảnh báo: giọng Edge dự phòng, quyền giọng) |
| `upload-yt --week projects/WEEK_2026-12-13.md --time 07:00 --dry-run` rồi chạy thật | Hẹn giờ 7/7 (13–19/12, 07:00 +07): private + `publishAt`, phụ đề CC, playlist series, nhãn nội dung tổng hợp. Chủ kênh duyệt đăng ngày 10/12. Kết quả nằm trong `projects/WEEK_2026-12-13.md` (gitignore) |
| Tiêu đề lô 05–12/12 | Không đổi (D-026-7); chỉ có đề xuất trong file lịch tuần |
