# Vòng 26 (Handoff) — Master Prompt cho Claude Opus 5.5 (effort `xhigh`)
## Tiếp quản từ giữa WP-4 → hoàn tất WP-4, WP-5, WP-6 → dừng tại Cổng 1

> **Cách chạy trong Claude Code:**
> 1. Mở **phiên mới** ở thư mục `c:\Users\lp\Desktop\forward_studio` (nhánh `round-26-viewer-review-title-hashtags`) để nạp `.claude/agents/harsh-viewer.md`.
> 2. Chọn model **Claude Opus 5.5**, effort **`xhigh`**.
> 3. Gửi đúng câu: `Đọc docs/ROUND26_HANDOFF_PROMPT.md và làm theo.`
>
> Agent đọc file này + `docs/ROUND26_PROMPT.md` (luật gốc vòng 26) + `CLAUDE.md`, chạy tự động liên tục từ phần còn lại của **WP-4 → WP-5 → WP-6**, commit + push nhánh `round-26-viewer-review-title-hashtags`, và **CHỈ DỪNG Ở CỔNG 1** (trước mọi thao tác ghi công khai lên YouTube). Không dừng báo cáo giữa chừng.

---

## 1. Bối cảnh & những gì ĐÃ LÀM XONG (không làm lại)

- **Nhánh hiện tại:** `round-26-viewer-review-title-hashtags` (sạch, **11 commit** trên đỉnh vòng 25 `2cf312b`; `ruff` xanh, **481 unit test** xanh).
- **Mốc thời gian:** Vòng 26 mở ngày `05/12/2026`; hôm nay là **`09/12/2026`**.
- **Các gói công việc đã hoàn thành 100%:**
  - **WP-0 (`88ced67`):** `vidlib/analytics.py` hiển thị view trực tiếp Data API (`⚡`) cho video trong khoảng trễ `< 72h`, cột `%` view từ trang hashtag (`HASHTAGS`), dòng hướng dẫn thí nghiệm hashtag, `brief_block()` sắc nét hơn. Có test `AnalyticsRound26` trong `tests/test_round26.py`.
  - **WP-1 (`7223a0d`, `041af26`):** Ghép 1–2 hashtag cuối tiêu đề YouTube Shorts tại **một điểm duy nhất** `qareport.platform_seo` gọi `seo.title_hashtags` (tôn trọng trần 100 ký tự, lọc `generic` + `brand_blocklist`, bảng viết hoa `config/channel.json → seo.title_hashtags.display`). `seo.checks` vẫn đo tiêu đề gốc; `policy` đếm tổng hashtag tiêu đề + mô tả và cảnh báo nếu cặp hashtag tiêu đề lặp `> 3/7` video gần nhất. Có test `TitleHashtags`.
  - **WP-2 & WP-3 (`e3d18c0` + 7 báo cáo `r1`):** Đã hiệu chỉnh `.claude/agents/harsh-viewer.md` (2 lượt: Lượt 1 mù → Lượt 2 truy nguyên) và chạy xong toàn bộ **7 bản review vòng 1 (`r1`)** tại `qa/round26/review/<slug>-r1.md`.
  - **Sửa lỗi tầng `tool` xuyên suốt WP-3 & WP-4 (8 commit đã vào nhánh, có test trong `tests/test_round26.py`):**
    1. `97aeed8` — Tách numpy audio khỏi `captions.json` của worker `board`; cập nhật fixture `scripts/smoke.py` qua cổng giữ chân vòng 23.
    2. `6cba789` — `facts.CiteChip` chỉ hiện 1 lần mỗi nguồn (~2.6s, trễ sau hook ở `C01`, ưu tiên `short`, cắt ở ranh giới từ); `lang.caps` + `core.js CASE_UNITS` giữ nguyên đơn vị khoa học (`µs`, `km`, `MHz`…); `glyph_safe` bắt ký tự ngoài bảng font; `qareport` lọc tag `*tok`/`learnontiktok` khỏi YouTube/Reels; `retention.cover_image_check` chặn bìa code rỗng.
    3. `0ee7096` — 3D `lightlabel` đặt ngoài bóng vật + kẹp khung + `depthTest: false`; kẹp sàn cinema; bỏ chớp sáng khi đạo cụ sống tiếp đất; bàn phòng khám inox mờ; tô tường đêm HTML; kẹp tần số rung Nyquist (`<= fps/4`); `adapter.stage_cinema_errors` chặn key vô hiệu trên `vector`/`lightlabel`.
    4. `56522cf` — `pairBleed` trong `engines/html/core.js` (tràn 380 px ở 3 cạnh ngoài bù cú chùng zoom 16% của `interp` + `gap/2 + 2` ở khe giáp ô kề); `spine.CALM = ["pan_r", "pan_l"]`; `tremor` tay + `seed` + `tempo` + `fx.sfx`/`fx.kick` cho HTML 2D; `qareport.srt_chunks` chia phụ đề cân đối không rớt từ mồ côi hay tách `số | đơn vị`.
    5. `280e92a` — `render.apply_loop_bridge` hoà 1:1 khi khung cuối khớp khung đầu; `cinema.js` `feline` nhận `spread/crouch/reach` ban đầu, `hailstone` giữ vỏ ngoài băng đục khi `cut < 0.02`, tay áo `hand` dài `1.1 m`; `stage.js` nạp giá trị `o.set` gốc; `cinema_lint` `[D2/D8]` chặn thẻ HTML có tiêu đề trong `measured_cinema`.
    6. `041af26` — Actor có mặt từ `u=0` giữ `kin = 1` ở frame 0 (`beats.js:1750`); vạch dọc `twin` dừng trên Zone C và mờ ở `u < 0.08` / `u > 0.92`; bổ sung từ điển CamelCase hashtag.
    7. `85146dd` — `autocaptions.build_chunks` cân bằng chống rớt 1 từ cuối câu trên phụ đề đốt; `thumbs._geom` gộp toàn bộ actor nổi bật và bỏ dải lật gương `FLIP_TOP_BOTTOM` khi `pad > 0`; `timeline.py` khoá `zoom_base = 1.0` ở shot cuối khi `seamless_loop`; mở rộng từ rào đón trong `facts.HEDGE`.
    8. `8fe25d6` & `3909ad2` — `sbedit.shot_job` gọi `codeshot.take_shot` và `strip_text` lọc `lightlabel` (sửa triệt để lỗi bìa 9:16 của video 3D dùng `takes.T1` bị đen trơn 95%); `stage.js:placeLabel` & `objsOf` kẹp nhãn trong nửa scissor của `twin`; `props.js:fx3d` nhân kích thước hạt `splash` theo `r`; `codeshot.spine_context` + `core.js:rest` thêm `loop_tail` trả camera spine về đúng trạng thái `lf=0` ở cuối shot kết; `beats.js` truyền frame lịch sử `f` cho bóng `marey`; `rig_human.js` vẽ cơ tay trước/cẳng tay khi `curl` thay vì cơ đùi; `thumbs._geom` gộp hộp bao `params.lenses`; `facts.short_name` không lặp năm `(1961)`; `motiongate.py` đo năng lượng chủ thể nổi trên sàn nền tĩnh (`p40`); `cinema.js` nâng vật liệu nước `raindrop` thấu quang xanh băng + màng dù `burst` giãn mờ dần thành 28 hạt nước + bàn tay `hand` 5 ngón thon ướt mưa.

---

## 2. Bảng trạng thái chính xác của 7 video tuần 13–19/12 (ngay lúc bàn giao)

Tất cả file review nằm ở `qa/round26/review/` (gitignore) và danh sách việc đã sửa nằm ở `qa/_review/<slug>/r<N>/prev.json`.
Nhắc lại điều kiện đạt WP-4: verdict `SHIP`, không còn `must`, `hook ≥ 7`, `hold_5_7s ≥ 7`, `overall ≥ 7.5`, qua cổng QA không dùng `--accept-qa` (`0 đỏ`), `python studio.py policy <slug>` không đỏ. **Tối đa 3 vòng `harsh-viewer` mỗi video**; quá 3 vòng chưa đạt ngưỡng thì dừng gọi reviewer cho video đó, nhưng **bắt buộc không để sai sự thật trên hình/lời** và ghi rõ điểm + phần còn lại cho chủ kênh ở WP-5/WP-6.

| # | Slug (Ngày đăng · Engine) | Điểm review đã có | Trạng thái bản dựng trên đĩa | Việc cụ thể cần làm tiếp ở WP-4 |
|---|---|---|---|---|
| 1 | `cats-survive-higher-falls-better-or-do-they`<br>(T3 15/12 · 3D `cinema3d-night`) | `r1 = 4.4`<br>`r2 = chưa chấm` | **Đã dựng xong bản `r2`** (`07/12 00:17`), QA **VÀNG (`0 đỏ`)**, đã có bìa 3D mới (`shot_job`), bỏ thẻ HTML `C02` thay bằng đếm trên ban công 3D, sửa dáng mèo xoè dù + rào đón câu `C01`. Có sẵn `r2/prev.json`. | **Gọi ngay `harsh-viewer` vòng 2 (`r2`)**. Nếu đạt `SHIP` → xong; nếu còn `must` / dưới ngưỡng → sửa + dựng + chấm **`r3`** (tối đa vòng 3). |
| 2 | `how-does-hail-form-it-falls-up-first`<br>(T5 17/12 · 3D `cinema3d-night`) | `r1 = 3.8`<br>`r2 = chưa chấm` | **Đã dựng xong bản `r2`** (`07/12 00:17`), QA **VÀNG (`0 đỏ`)**, đã có bìa 3D mới, vỏ ngoài băng đục khi `cut < 0.02`, góc hook cận 3/4 + mưa tuyết ma rơi xuống đối lập viên đá bay lên (`wow`), sửa `vW` `value`, bỏ chớp trắng. Có sẵn `r2/prev.json`. | **Gọi ngay `harsh-viewer` vòng 2 (`r2`)**. Nếu đạt `SHIP` → xong; nếu chưa → sửa + dựng + chấm **`r3`**. |
| 3 | `why-toast-falls-butter-side-down`<br>(T7 19/12 · 2D `line-boil-black`) | `r1 = 5.0`<br>`r2 = 6.0`<br>`r3 = chưa chấm` | **Đã dựng xong bản `r3`** (`07/12 00:14`), QA **VÀNG (`0 đỏ`)**, camera bám mọi cú rơi, `thud` đúng frame chạm sàn, tách đôi lát bánh `C06`, cú lia bàn 75 cm → 3 m lật đủ 360° (`wow`), nền `lab` đêm. Có sẵn `r3/prev.json`. | **Gọi ngay `harsh-viewer` vòng 3 (`r3`)** (vòng cuối theo trần 3 vòng). |
| 4 | `gps-satellite-clocks-run-fast-every-day`<br>(T6 18/12 · 2D `cosmic-flat-black`) | `r1 = 4.1`<br>`r2 = 6.3`<br>`r3 = chưa chấm` | Storyboard `r3` + `r3/prev.json` **đã viết xong & qua lint/facts/policy** (có `wow` **Frequency Lock** `10.22999999543 MHz → 10.23000000000 MHz`, mốc `0/5/10 km` gắn world-space, `C05` góc nghiêng không đâm mũi tên qua cổ, đủ `/day`, `loop_tail`). Lần render vừa rồi chỉ vướng **1 lỗi đỏ QA duy nhất**: `C07 '10.22999999543 MHz' 67%; 'in orbit: on time' 65%` đè lên đồng hồ `c` / tên lửa. | Dời 4 nhãn `fixed` ở `C07` sang vùng trống bên trái (`x: 0.34, y: 0.14 / 0.21`) hoặc hạ nhẹ `c.y`, chạy `--from code --look-ok --yes --no-open` (RESUME chỉ dựng lại `C07`, ~30s) để QA về **0 đỏ**, rồi **gọi `harsh-viewer` vòng 3 (`r3`)**. |
| 5 | `why-raindrops-don-t-kill-us`<br>(CN 13/12 · 3D `cinema3d-night`) | `r1 = 4.2`<br>`r2 = 4.3`<br>`r3 = chưa làm` | **3/4 lỗi `must` cấp `tool` của `r2` đã sửa & commit ở `8fe25d6` + `3909ad2`** (`sbedit.shot_job` bìa 3D, `placeLabel` kẹp biên scissor `twin`, hạt `splash` nhỏ theo `r`, nước thấu quang xanh băng, màng dù vỡ 28 hạt `bag breakup`, bàn tay 5 ngón ướt thon). Bản `final.mp4` trên đĩa là bản `r2` cũ (`05/12 16:34`), chưa dựng lại với mã mới. | Sửa các điểm `level: video` còn lại trong `takes.T1` của `storyboard.json` (xem Mục 3.2 dưới đây), ghi `r3/prev.json`, dựng `--from voice --look-ok --yes --no-open`, kiểm `0 đỏ` QA, rồi **gọi `harsh-viewer` vòng 3 (`r3`)**. |
| 6 | `why-ai-draws-extra-fingers`<br>(T2 14/12 · 2D `sticker-explainer-black`) | `r1 = 4.5`<br>`r2 = 5.7`<br>`r3 = 5.5` (đã đủ 3 vòng review) | Bản trên đĩa (`05/12 16:38`, QA vàng) dựng **trước** bản vá `loop_tail` (`8fe25d6`). Quan trọng nhất: `r3` phát hiện **lỗi sai sự thật trên hình (`F1`/`F2` `must`)**: mẫu bàn tay "người chuẩn" đang vẽ **1 ngón cái + 5 ngón thẳng = 6 ngón**, nên bàn tay AI gắn thêm ngón đỏ thành **7 ngón** trong khi chữ đếm `1 2 3 4 5` / `6?` và VO nói `"six fingers"`. | **Không cần gọi vòng review thứ 4** (đúng trần 3 vòng WP-4), NHƯNG theo luật **"Sự thật thắng"**, bắt buộc sửa hình bàn tay về đúng **5 ngón chuẩn (1 cái + 4 thẳng) / 6 ngón AI (+1 đỏ)** + sửa `C06` co ngang `sx` thay que nhiệt kế + `"cite": false` ở `C01`, render lại `--from code` (~2 phút, ăn luôn `loop_tail`), tự trích frame kiểm bằng mắt `Read` để chắc chắn đúng 5/6 ngón và bìa chuẩn. |
| 7 | `why-your-muscles-shake-on-the-last-reps`<br>(T4 16/12 · 2D `flat-vector-black`) | `r1 = 4.2`<br>`r2 = 5.5`<br>`r3 = 5.6` (đã đủ 3 vòng review) | Bản trên đĩa (`05/12 16:22`, QA vàng) dựng **trước** commit `8fe25d6` — trong khi 3/4 lỗi `must` của `r3` chính là lỗi `tool` đã được sửa ở `8fe25d6` (X-quang đỏ cơ tay thay vì cơ đùi khi `curl`, truyền `f` lịch sử cho `marey`, `loop_tail` chống bóng ma hai đầu, hộp bao `lenses` trên bìa 9:16, không lặp năm `"1961 (1961)"`). | **Không cần gọi vòng review thứ 4**, nhưng hãy sửa nhẹ `storyboard.json` (bỏ `freeze: 0.5` làm tay xuôi bên hông lúc đọc `"Rep twelve, jerky"`, đẩy cận `C01` vào `l.arm` với nhãn `rep 12` ở `u: 0.08`, đồng bộ `publish.titles[0]` = `"Why Your Muscles Shake on the Last Reps"`, bỏ năm thừa trong `sources[].short`, thêm sóng lực tổng phẳng vs răng cưa ở `C03/C05` nếu gọn), render lại `--from code` (~2 phút) để sản phẩm giao chủ kênh sạch hoàn toàn, tự trích frame xác nhận. |

---

## 3. Lộ trình thực thi từng bước (chạy một mạch tới Cổng 1)

### Bước 3.1 — Kéo số liệu mới nhất ngày hôm nay (`09/12`) & phóng song song 2 review sẵn sàng
1. Chạy `python studio.py analytics --days 7` để cập nhật `reports/analytics-2026-12-09.md` (xem thêm các video hẹn giờ 05–09/12 vừa lên sóng có số liệu trực tiếp `⚡` và cột `%` hashtag ra sao).
2. Gọi **song song** 3 subagent `harsh-viewer` mới cho 3 video đã dựng xong và qua cổng QA:
   - `cats-survive-higher-falls-better-or-do-they` — vòng **2 (`r2`)**, thư mục tạm `qa/_review/cats-survive-higher-falls-better-or-do-they/r2/`, lưu `qa/round26/review/cats-survive-higher-falls-better-or-do-they-r2.md`.
   - `how-does-hail-form-it-falls-up-first` — vòng **2 (`r2`)**, thư mục tạm `qa/_review/how-does-hail-form-it-falls-up-first/r2/`, lưu `qa/round26/review/how-does-hail-form-it-falls-up-first-r2.md`.
   - `why-toast-falls-butter-side-down` — vòng **3 (`r3`)**, thư mục tạm `qa/_review/why-toast-falls-butter-side-down/r3/`, lưu `qa/round26/review/why-toast-falls-butter-side-down-r3.md`.
   *(Nhắc trong prompt mỗi subagent: đọc `reports/analytics-*.md` mới nhất; Lượt 1 mù tuyệt đối — chỉ lấy khối tiêu đề của `out/post.md`, chưa mở `storyboard.json` hay `prev.json`; viết xong điểm Lượt 1 mới sang Lượt 2 mở `storyboard.json` + `prev.json` để xác nhận từng mục đã sửa thật; chỉ ghi file tạm vào `qa/_review/<slug>/r<N>/`.)*

### Bước 3.2 — Trong lúc chờ 3 subagent trên, hoàn thiện & dựng lại 4 video còn lại
*(Dựng thật bằng `TTS_PROVIDER=edge python studio.py video <slug> --from <stage> --look-ok --yes --no-open`; **cấm** `--dry-run`, **cấm** `--accept-qa`.)*

1. **(Tuỳ chọn tinh chỉnh `tool` nhỏ 10 dòng nếu giúp sạch cả lô 2D, kèm test):**
   - Trong `engines/html/beats.js`: khi `P.twin` bật và `twinX !== null`, thêm dải dọc `[twinX - 20, 0, twinX + 20, c.H]` vào danh sách vật cản đặt nhãn để nhãn không-`fixed` không bao giờ đè vạch chia đôi (`ai-hands-r3 F5`).
   - Trong `vidlib/thumbs.py`: cho phép màu chữ nổi / số lớn trên bìa dọc lấy màu nhấn ấm/nóng từ `palette` của style (tránh chữ xanh dương `#1849F7` đè lạc tông trên video bảng màu vàng/đỏ như `muscles-r3 F4` và `ai-hands-r3 F2`).
2. **`gps-satellite-clocks-run-fast-every-day` (`r3`):**
   - Đọc `qa/round26/review/gps-satellite-clocks-run-fast-every-day-r2.md` để nắm bối cảnh (lưu ý: `F9` đề nghị bỏ hashtag tiêu đề **bị từ chối** vì xung đột trực tiếp với thí nghiệm WP-1 của chủ kênh — nhớ đưa quyết định từ chối có lý do này vào bảng quyết định ở `docs/ROUND26_REPORT.md`; ta đã đổi thứ tự sang `#GPS #Relativity` gọn và sát tìm kiếm hơn).
   - Sửa toạ độ nhãn `C07` để hết đè `c` / `r`, chạy `--from code --look-ok --yes --no-open` → xác nhận QA **0 đỏ** → gọi `harsh-viewer` **`r3`** (`qa/round26/review/gps-satellite-clocks-run-fast-every-day-r3.md`).
3. **`why-raindrops-don-t-kill-us` (`r3`):**
   - Đọc `qa/round26/review/why-raindrops-don-t-kill-us-r2.md`. Giữ nguyên kịch bản 4 bước, cặp chuyển hình `C05–C06` và tiêu đề search số 1 (mục "Giữ nguyên").
   - Cập nhật `storyboard.takes.T1`:
     - `C01`/`C07`: thu nhỏ giọt chạm tay `H.r` (và giọt lặp cuối `C07` nếu có) về `~0.014` (`fx_r: 0.05`); dời `set_opts.lamps` khỏi `x=4` (vd `[-10, 12, 22]`) để đèn cam không choán 60% ống kính lúc máy ngẩng lên; làm mốc đỉnh thước đọc rõ ở cuối `C01`.
     - `C02`: rút gọn `lB.lines` thành `["air OFF", ["600+ mph", "red"]]` (`side: "right"`); cho giọt chân không `B` lao nhanh kèm vệt `marey` thưa dài vượt hẳn giọt `A` (`14 mph`).
     - `C03`: giảm `vG.length` & `vD.length` từ `0.26` xuống `0.18` và chỉnh `camera` để mũi tên `"gravity"` nằm trọn phía trên Zone C (`y < 1260`).
     - `C04` (`must`): cho `S0` (`fall.v_t: 8.95` ≈ `20 mph`) và `S3` (`r: 0.055`, `2 mph`) bắt đầu rơi sớm từ `C03` (nâng `at[1]`) để ngay khi vào `C04` đồng hồ sống đã hiện đúng `20 mph` khớp lời `"around twenty miles an hour"`.
     - `C07` (`wow`): giữ máy bám theo cú vỡ túi dù 28 hạt mới của `cinema.js` (`burst: 0 → 1`) tới khoảng `u = 0.78` rồi mới lia xuống bàn tay khép vòng lặp.
   - Ghi `qa/_review/why-raindrops-don-t-kill-us/r3/prev.json`, dựng `--from voice --look-ok --yes --no-open`, kiểm QA **0 đỏ**, rồi gọi `harsh-viewer` **`r3`** (`qa/round26/review/why-raindrops-don-t-kill-us-r3.md`).
4. **`why-ai-draws-extra-fingers` (bản vá sự thật hậu-`r3`):**
   - Đọc `qa/round26/review/why-ai-draws-extra-fingers-r3.md`.
   - Sửa toàn bộ bàn tay chuẩn ở `C02, C03, C04, C05 (h5)` và bộ xương `C06 (bn)` về đúng **5 ngón (1 ngón cái + 4 ngón thẳng)**; bàn tay lỗi AI ở `C01, C05 (h6), C06 (flat), C07` về đúng **6 ngón (1 cái + 4 trắng + 1 đỏ `hot`)**; căn số `1` trên ngón cái, `2 3 4 5` trên 4 ngón trắng, `6?` trên ngón đỏ ở `C01`; đặt `"cite": false` ở `C01` (để `K2` hiện nguồn ở `C04`), nâng nhẹ `p.y` ở `C02` tránh `CiteChip`; ở `C05` làm mờ bàn tay nền (`dim`) và hạ cửa sổ `pw` (`patch ok`) xuống ôm đúng kẽ 2 ngón (`wow`); ở `C06` cho chính bàn tay `flat` ép co ngang mượt (`sx: 1.0 → 0.16`) thay cho thanh `edge` giống nhiệt kế.
   - Render lại `--from code --look-ok --yes --no-open`, kiểm QA **0 đỏ**, xuất ảnh kiểm tra bằng mắt (`Read`) ở `0.5s`, `C05`, `C06`, `cover-9x16.jpg`, và 8 frame cuối để xác nhận đúng 5/6 ngón và hết bóng ma loop.
5. **`why-your-muscles-shake-on-the-last-reps` (bản dựng lại hậu-`r3` nhận 4 bản vá `tool` `8fe25d6`):**
   - Đọc `qa/round26/review/why-your-muscles-shake-on-the-last-reps-r3.md`.
   - Trong `storyboard.json`: bỏ `freeze: 0.5` ở `C01`, `C06 (lb)` và `C07` (căn `seed`/pha để tay đang gồng cuốn giữa chừng và rung mạnh `tremor: 9` đúng lúc đọc `"Rep twelve"` / `"Rep twelve, jerky"`); đẩy camera `C01` & cuối `C07` cận thân trên/cánh tay hơn và đặt nhãn `"rep 12"` ở `u: 0.08` để không lọt vào cầu nối loop; sửa `sources` (`S3.short = "J Appl Physiol"`, `S4.short = "Buchthal"`); đưa `"Why Your Muscles Shake on the Last Reps"` lên `publish.titles[0]` và `publish.youtube_shorts.titles[0]`; thêm đường sóng lực tổng (`smooth` ở `C03` vs răng cưa ở `C05`, `wow` `F10`) bằng primitive `line` trong beat `scene`. *(Nếu sửa ngữ pháp `"Your bicep runs"` ở `C02` như `F6` thì chạy `--from voice`, không đổi lời thì `--from code`.)*
   - Dựng lại `--look-ok --yes --no-open`, kiểm QA **0 đỏ**, trích frame kiểm tra bằng mắt (`C01` cơ tay đỏ, `C06` vệt Marey trên tay phải, `cover-9x16.jpg` trọn vòng kính `ONE TEAM`, cuối `C07` không bóng ma).

### Bước 3.3 — Vòng 3 cho `cats` hoặc `hail` (chỉ khi `r2` chưa đạt `SHIP`)
- Khi 2 subagent `cats-r2` và `hail-r2` trả kết quả: nếu video nào đã đạt `SHIP` (`hook ≥ 7`, `hold_5_7s ≥ 7`, `overall ≥ 7.5`, `0 must`) thì khoá video đó! Video nào chưa đạt thì làm 1 vòng sửa mục tiêu → render thật → gọi `harsh-viewer` **`r3`** (đảm bảo mỗi video có ≥ 1 ý `wow` đã thực hiện).
- Cuối WP-4: chạy `python studio.py policy --all` xác nhận toàn bộ 21 dự án `0 lỗi`.

### Bước 3.4 — WP-5: Đóng gói lịch tuần để chủ kênh duyệt
1. Chạy `python studio.py upload-yt --week projects/WEEK_2026-12-13.md --time 07:00 --dry-run` (**chỉ `--dry-run`**) để lấy đúng danh sách tiêu đề có hashtag, giờ hẹn, playlist.
2. Cập nhật `projects/WEEK_2026-12-13.md` (file gitignore):
   - Tóm tắt số liệu mới nhất (`reports/analytics-2026-12-09.md`, đối chiếu thêm với `2026-12-05`).
   - Bảng lịch 7 video tuần 13–19/12 với **tiêu đề mới có 1–2 hashtag**, thời lượng mới, trạng thái QA, **điểm `harsh-viewer` trước (`r1`) → sau (`r2`/`r3`)** (ghi rõ cả 2 video chạm trần 3 vòng + bản vá sự thật/tool hậu-`r3` nếu có), các nâng cấp chính & khoảnh khắc `wow` đã làm, việc còn lại cho chủ kênh quyết (vd lồng lại ElevenLabs trước khi bật kiếm tiền).
   - Dán nguyên văn khối kết quả `upload-yt --week … --dry-run`.
   - **Bảng đề xuất tiêu đề gắn hashtag cho lô 05–12/12** (`projects/WEEK_2026-11-28.md`): tách rõ 5 video `05–09/12` đã qua giờ lên sóng công khai và 3 video `10–12/12` còn đang hẹn giờ (`caffeine-can-make-the-finish-move`, `why-ice-baths-can-kill-your-gains`, `why-running-slow-makes-you-faster`), sinh tiêu đề đề xuất bằng đúng `seo.title_hashtags`, kèm cảnh báo rõ: *đổi tiêu đề video đã đăng hoặc đã hẹn giờ đều là thao tác ghi công khai trên YouTube API (`videos.update`), chưa thực hiện trước khi chủ kênh duyệt ở Cổng 1*.

### Bước 3.5 — WP-6: Tài liệu, kiểm thử toàn diện, commit & push
1. Cập nhật tài liệu theo đúng chuẩn repo công khai (**TUYỆT ĐỐI KHÔNG chép số view / % giữ chân cụ thể từng video của kênh vào bất kỳ file nào được commit**; chỉ ghi xu hướng chung và khoảng số; điểm chấm nội bộ của `harsh-viewer` được phép ghi):
   - `docs/CHANGELOG.md`: mục `## 4.6.0 — 09/12/2026 · Vòng 26: người xem khó tính duyệt video · hashtag tiêu đề · sửa lỗi engine hàng loạt`.
   - `docs/DECISIONS.md`: các quyết định `D-026-*` (ghép hashtag một điểm ở `platform_seo`, hiệu chỉnh rubric 2 lượt mù → truy nguyên, từ chối gợi ý bỏ hashtag tiêu đề của reviewer vì WP-1 là thí nghiệm có đo lường của chủ kênh, các quyết định sửa ở tầng engine thay vì vá lẻ từng video…).
   - `HUONG_DAN.md`: mục ngắn hướng dẫn cách gọi subagent `harsh-viewer` và cách cấu hình `channel.json → seo.title_hashtags`.
   - `CLAUDE.md`: thêm một dòng `- Vòng 26: …` trong mục `## Lệnh`.
   - `docs/ROUND26_PROGRESS.md`: đánh dấu `✅` toàn bộ WP-0 → WP-6 kèm bằng chứng.
   - `docs/ROUND26_REPORT.md` (tiếng Việt, súc tích, chuẩn team sản xuất): đã làm gì theo từng WP; bảng điểm `harsh-viewer` `r1 → cuối` của cả 7 video; **bảng quyết định xét review** (chấp nhận / từ chối / hoãn + lý do); danh sách lỗi tầng `tool` đã sửa & file/test tương ứng; video nào dừng ở trần 3 vòng & đã xử lý hậu-`r3` ra sao; **3–5 đề xuất cho vòng 27** kèm chỉ số đo cụ thể trong `studio.py analytics` (`HASHTAGS`, `YT_SEARCH`, điểm rơi giây 5–7…).
2. Chạy đủ bộ kiểm chứng bắt buộc (phải xanh 100%):
   - `python -m ruff check .`
   - `python -m unittest discover -s tests -t .`
   - `python scripts/smoke.py`
   - `python studio.py policy --all`
3. Tự soát `git status` và `git diff`: chắc chắn **không** lọt `.env`, `config/yt_*.json`, `reports/`, `projects/`, `qa/`, hay số liệu thô của kênh vào commit.
4. Commit gọn theo Conventional Commits trên nhánh `round-26-viewer-review-title-hashtags` và chạy:
   `git push -u origin round-26-viewer-review-title-hashtags`
   *(Không gộp vào `main`.)*

---

## 4. CỔNG DỪNG DUY NHẤT — CỔNG 1

Dừng lại hoàn toàn **trước mọi lệnh ghi lên YouTube** (không chạy `upload-yt` bỏ `--dry-run`, không gọi `videos.update`). Báo cáo ngắn gọn bằng tiếng Việt cho chủ kênh gồm:
1. Đường dẫn `projects/WEEK_2026-12-13.md` và `docs/ROUND26_REPORT.md`.
2. Đường dẫn 7 file `projects/<slug>/out/final.mp4` (+ `cover-9x16.jpg`, `post.md`).
3. Bảng điểm `harsh-viewer` trước (`r1`) → sau (`r2`/`r3`) của cả 7 video.
4. Kết quả chạy `upload-yt --week projects/WEEK_2026-12-13.md --time 07:00 --dry-run` và câu hỏi xin phép chủ kênh cho 2 thao tác công khai (hẹn giờ 7 video 13–19/12 + có cập nhật tiêu đề các video còn đang hẹn giờ 10–12/12 hay không).
