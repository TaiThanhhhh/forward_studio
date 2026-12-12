# Vòng 28 — MASTER PROMPT cho Gemini 4 Neon (High)
## Từ "Claude alone" lên "with Keyframes": cảnh 3D macro, ánh sáng thật, chuyển cảnh khớp từng chữ của lời đọc

> Dán nguyên file này cho **Gemini 4 Neon (High)** làm việc trong repo `forward_studio` (kênh Shorts tiếng Anh **forward.**).
> Viết ngày 11/12/2026, sau vòng 27 (`docs/ROUND27_REPORT.md`: 7 video, điểm `harsh-viewer` 3.8–6.5, chưa video nào ≥ 8.0).
> Một agent điều phối đọc trọn file và chạy **WP-0 → WP-8** theo thứ tự ở mục 4. Báo cáo cho chủ kênh bằng **tiếng Việt**;
> mọi thứ khán giả thấy/nghe bằng **tiếng Anh**.

---

## 0. Ảnh tham chiếu và việc phải làm

Chủ kênh gửi ảnh quảng cáo của một gói skill trả phí cho Claude Code (tên gói và tên người làm KHÔNG được ghi vào bất cứ
thứ gì khán giả thấy, cũng không ghi vào code/config; trong tài liệu nội bộ gọi là **"bản tham chiếu"**). Cùng câu lệnh
*"Make a short vertical video that explains why new tires have little hairs"*:

| | Bên trái ("Claude alone") | Bên phải ("bản tham chiếu") |
|---|---|---|
| Hình | Lốp xe vẽ SVG phẳng, xám, bố cục kiểu poster, tiêu đề cam to "VENT SPEWS" | Cận cảnh **macro 3D** mặt gai lốp; những sợi "râu" cao su nhỏ **phát sáng cam ở viền** trên nền tối |
| Ánh sáng | Không có — tô màu phẳng | Rim light ấm từ sau, fill rất yếu, **nền đen sâu nhưng có hình khối**, sương mờ chiều sâu |
| Ống kính | Góc chính diện, không chiều sâu | Góc thấp sát mặt vật, **DOF nông** (tiền cảnh/hậu cảnh nhoè), cảm giác vật thật |
| Chữ | Tiêu đề lớn + chú thích nhỏ đè lên hình | Một cụm chữ ngắn lơ lửng **trong không gian cảnh**, tương phản độ đậm: `that` (mảnh, xám) + `escaped.` (đậm, trắng) |
| Nhịp | Tĩnh | Camera trôi chậm có động cơ; chữ hiện đúng lúc giọng đọc nói từ đó |

### 0.1 Thử thật ngày 11/12 — engine hiện tại đứng ở đâu

Đã dựng thử cảnh "mặt gai lốp + râu cao su" bằng `stage` hiện có (`python scripts/round25_frames.py
qa/round28/probe/tire-probe.json`). Ảnh: `qa/round28/probe/tire-probe-now.jpg`; ảnh tham chiếu:
`qa/round28/probe/reference-ad.jpg`. Kết quả:

| Lớp | Đã đạt | Còn thiếu (phải làm trong vòng này) |
|---|---|---|
| Nền tối + spot ấm + bóng đổ | ✅ đẹp ngay (cinema3d-night) | — |
| Hình vật | ❌ "râu" là trụ thẳng to như khúc gỗ; lốp = torus + hộp | Sợi **thon dần, cong** (TubeGeometry theo CatmullRom, bán kính giảm về ngọn, đầu tròn), mảnh cỡ 1/40 chiều cao khung; lốp dựng từ **profile LatheGeometry + hoa văn gai lặp theo chu vi + rãnh + vai lốp bo tròn** |
| Chất liệu | ❌ cao su trông như nhựa/gỗ | Normal/roughness vi mô thủ tục cho cao su (hạt mịn, mòn), sợi có `sheen`/rim sáng hơn thân lốp |
| Ống kính | ❌ DOF có trong engine (`dof.of`, `cinf`) nhưng giá trị thử không thấy nhoè | **Preset macro có số** (focus vào sợi gần, tiền/hậu cảnh nhoè rõ), lens dài, camera sát bề mặt, bụi bắt sáng |
| Chuyển động | ❌ chưa có | Sợi **mọc ra / thoát ra** theo từng sợi lệch pha (instanced, tất định), camera trượt sát mặt gai |
| Chữ | ❌ chưa có | Cụm chữ tương phản độ đậm lơ lửng trong cảnh, hiện theo từ (WP-4) |

Kết luận: **ánh sáng và nền đã đủ; khoảng cách nằm ở mô hình vật hero, chất liệu vi mô, preset ống kính macro và
chuyển động theo sợi.** WP-1, WP-3, WP-5 phải đóng các dòng ❌ trên, và WP-7 dùng chính ảnh này làm mốc "trước".
Lưu ý thêm: ảnh quảng cáo là **một khung đẹp nhất** của họ; tiêu chí của mình là cả video ≥ 8.0, không chỉ một khung.

**Mục tiêu vòng 28:** đưa công cụ của kênh lên ngang "bản tham chiếu" ở 4 lớp — (1) mô hình vật thật bằng code, (2) ánh
sáng + vật liệu PBR + ống kính, (3) hạt/vật lý, (4) keyframe và chữ khớp mốc thời gian từng chữ của lời đọc — bằng các
engine đã có **cộng Remotion làm engine thứ năm** (WP-R), không mua gói skill.

---

## 1. Luật cứng (vi phạm = dừng lại hỏi chủ kênh)

1. **Remotion được phép — chỉ trong `engines/remotion/`** (chủ kênh đổi luật 11/12/2026, `docs/DECISIONS.md` D-028-0).
   Node 22 chỉ chạy trong thư mục đó; Python vẫn điều phối mọi thứ; Remotion là **engine thứ năm** đi qua
   `engines/adapter.py` như 4 engine kia. **Không** chuyển engine cũ sang Remotion, không thêm engine thứ sáu,
   HyperFrames/Blender vẫn ngoài pipeline. Phân vai ở WP-R.
2. **Mã nguồn mở bên ngoài chỉ để đọc kỹ thuật.** Không cài skill/plugin của bất kỳ repo nào, không chạy script cài
   đặt, không `npx skills add`, không gọi skill `kaz-documentary`. Danh sách repo đã xác minh + license nằm ở
   **`docs/research/ROUND28_OPEN_SOURCE.md`** (đọc trước). Theo license:
   - **MIT / Apache-2.0** (cinematic-3d-video, claude-animation-skills, iart-ai/*, claude-remotion-skill, animation-styles,
     motion-craft, video-shotcraft): được chép **số liệu/thuật toán** viết lại bằng mã của mình, ghi nguồn trong comment
     + `docs/STYLE_AUDIT.md`.
   - **PolyForm Noncommercial** (video-talkcraft) hoặc **không ghi license** (lumreels, codefilm-studio, 86-styles):
     **chỉ học ý tưởng**, không chép một dòng mã/asset nào (kênh có kiếm tiền = dùng thương mại).
   - Repo mới thêm: mở trang thật, ghi license + SHA vào `docs/STYLE_AUDIT.md`; không tìm thấy thì ghi "không xác minh
     được", tuyệt đối không bịa nội dung.
3. **Không làm lại video của "bản tham chiếu".** Chủ đề "lốp xe mới có râu" chỉ được dùng làm **bài benchmark nội bộ**
   (mục WP-7), không đăng, không đưa vào lịch tuần, không dùng câu chữ "that escaped." của họ.
4. **Tất định 100%:** không `Math.random()`, không đồng hồ thật; mọi chuyển động là hàm thuần theo frame (worker nào cũng
   ra y hệt). Vật lý chỉ qua Rapier tất định đã có (`engines/three/physics.js`).
5. **Tương thích ngược:** mọi dự án cũ, `tests/` hiện có, `ruff check .` = 0 lỗi. Video ≤ 25/11/2026 và các lô đã
   đăng/hẹn giờ (05–26/12) **không dựng lại, không đổi tiêu đề**.
6. **Nền tối:** đen `#000` hoặc nền tối sâu có chiều sâu môi trường; grain nhân theo độ sáng (đã có trong `LOOK3D`).
7. **Không key/API trong repo** (`.env` gitignored), không commit `projects/`, `qa/`, `reports/`, `config/yt_*.json`,
   không chép số view/giữ chân từng video vào file được commit. Không gửi thông tin cá nhân chủ kênh ra dịch vụ ngoài.
8. **Không đăng YouTube, không `upload-yt` thật** trong vòng này. Không merge `main`.
9. Sự thật thắng wow: mọi số/khẳng định có `claims` + `sources` đã mở trang. Không ghi tên kênh/studio/sản phẩm khác vào
   chữ khán giả thấy/nghe hoặc prompt hình (`seo.brand_blocklist`).
10. Dùng `common.save_json` để ghi JSON; Python 3.10+, không `shell=True`.
11. **Giọng đọc:** dựng bằng `TTS_PROVIDER=edge` (gói ElevenLabs chưa được chủ kênh duyệt). Mốc từ của Edge thô hơn
    ElevenLabs → WP-4 phải đo độ lệch thật bằng whisper, không giả định. Không tự đăng ký/nâng gói dịch vụ trả phí nào.
12. **`harsh-viewer` là subagent của Claude Code**, Gemini không gọi được trực tiếp. Cách làm: Gemini đọc
    `.claude/agents/harsh-viewer.md` và **tự đóng vai đúng theo file đó trong một lượt riêng, mù** (chỉ xem `final.mp4` +
    tờ tiếp xúc + bìa + tiêu đề, không đọc storyboard/code trước khi chấm), ghi báo cáo `qa/round26/review/<slug>-rN.md`
    như cũ và **ghi rõ "chấm bởi Gemini đóng vai"**. Điểm cuối dùng để quyết định khoá video thì để chủ kênh chạy lại
    `harsh-viewer` thật trong Claude Code — ghi lệnh cần chạy vào báo cáo cuối.

---

## 2. Đọc bắt buộc trước khi sửa code

0. **`docs/research/ROUND28_OPEN_SOURCE.md`** — 12 repo đã xác minh, bản tham chiếu làm gì thật, và **18 best practice
   có số đo** (mục 3) kèm chỗ đưa vào tool. Mọi WP dưới đây phải trỏ về số thứ tự luật trong bảng đó.
1. `CLAUDE.md`, `docs/ARCHITECTURE.md`, `docs/VISUAL_BIBLE.md` (hướng Measured Cinema, chữ ký A1–A7), `docs/ROUND27_REPORT.md`
   (backlog vòng 28 ở mục 4), `docs/RESEARCH_VIRAL_SHORTS.md`, `docs/DECISIONS.md`.
2. 3D: `engines/three/main.js` (`LOOK3D`, đèn key + rim + hemi, ACES, bloom, DOF, grain), `engines/three/scenes/stage.js`
   (schema ở đầu file: props, keyframe, `lights`, `takes`, `clock`, camera `follow|orbit|look_at`, `dof.switch`),
   `engines/three/cinema.js` (set `apartment_night`/`rain_street`, chất liệu vật lý, `volumetricSpotlight`, `lightlabel`),
   `engines/three/props.js`, `engines/three/physics.js`, `engines/three/creatures.js`.
3. Thời gian & lời đọc: `vidlib/tts.py` (timestamp ký tự ElevenLabs), `vidlib/timing.py` (mốc từ: ElevenLabs → whisper →
   khoảng lặng), `vidlib/timeline.py`, `vidlib/boardplan.py` (engine board đã neo dấu đỏ theo từ khoá — mẫu để học),
   `vidlib/codeshot.py`, `vidlib/coderender.py`.
4. Chữ: `vidlib/textfx.py`, `vidlib/textstyle.py`, `vidlib/track.py` (chữ neo vật, occlusion).
5. Kiểm: `vidlib/linter.py`, `vidlib/cinema_lint.py`, `vidlib/retention.py`, `vidlib/motiongate.py`, `vidlib/qagate.py`,
   `.claude/agents/harsh-viewer.md`.
6. Skill: `.claude/skills/black-lab-toon/SKILL.md`, `.claude/commands/video.md`, `prompts/storyboard_brief.md`.

Trước khi viết bất cứ dòng nào, ghi `docs/ROUND28_GAP.md`: bảng "lớp của bản tham chiếu → thứ đã có trong repo (file:dòng)
→ thiếu gì → WP nào làm". Không làm lại thứ đã có.

---

## 3. Năm nút thắt (đo từ vòng 27 + so với ảnh tham chiếu)

| # | Triệu chứng | Gốc trong tool | Cái cần có |
|---|---|---|---|
| 1 | Vật chính là hình học thô (trụ, hộp, vòng) → trông "slide" | `props.js` thiên về đạo cụ toon đơn giản; không có mức chi tiết "hero" cho cận cảnh | **Vật hero dựng thủ tục** chi tiết cao cho macro (gai, rãnh, sợi, vết mòn), chất liệu PBR theo thư viện |
| 2 | Ánh sáng chung một kiểu cho mọi cảnh | `main.js` key + rim + hemi cố định theo look; `stage` có `lights` rời nhưng không có preset có tên | **Preset ánh sáng có tên** (3 điểm, rim macro, product, practical đêm) + đo tỉ lệ key:fill và độ tách viền |
| 3 | Camera không có ngữ pháp macro; DOF ít dùng | Camera `follow/orbit/look_at` đủ, nhưng brief không bắt chọn ống kính / tiêu cự / kéo nét | **Ngữ pháp ống kính**: `lens` (24/35/50/100 macro), `focus_pull` tới vật/khi nói từ, một chuyển động có động cơ mỗi beat |
| 4 | Keyframe theo `u` (0–1 của shot), không theo lời | `codeshot` không nhận mốc từ; chỉ engine board neo theo từ khoá | **Keyframe theo từ:** `"at": {"word": "escaped", "nth": 1, "offset": -0.08}` cho `stage`, html `scene`, chữ trong cảnh |
| 5 | Nhân vật đứng thở, hook tĩnh, giọng Edge nhanh (~3.1 từ/s) | Backlog vòng 27 mục 4 (rig 2D thiếu động tác, lint hook, trần tốc độ lời) | Làm hết bảng backlog vòng 27, ưu tiên 1, 2, 5 |

---

## 4. Gói việc

Mỗi WP: code tổng quát ở tầng engine/brief/linter/QA (không vá riêng một video) + unit test trong
`tests/test_round28.py` (hoặc file test theo module) + một contact sheet/ảnh trong `qa/round28/<wp>/` để chủ kênh xem.

### WP-0 · Nghiên cứu + bản đồ khoảng trống (không sửa code)
- Phần repo đã làm sẵn (`docs/research/ROUND28_OPEN_SOURCE.md`); không làm lại, chỉ **bổ sung**: đọc kỹ
  `cumalibilgic/cinematic-3d-video` (`SKILL.md`, `references/contract.md`, `looks.md` đủ 6 look), `iart-ai/webgl-animation-skills`
  (`particle-system`, `threejs-animation`), `video-shotcraft` nhóm *Camera* + *Light & Emphasis* (đọc mô tả thẻ, Apache-2.0),
  `SunandBean/paper2video` (three.js explainer). Ghi thêm vào file nghiên cứu, cùng định dạng bảng.
- WebSearch + mở trang thật: giá trị PBR có nguồn cho cao su/da/băng/nước (IOR, roughness), DOF trong three.js
  (pmndrs `DepthOfFieldEffect` đã có trong `vendor/postprocessing`).
- Đầu ra: `docs/ROUND28_GAP.md` (mục 2) + phụ lục nguồn. Mỗi kết luận → một luật đo được hoặc ghi "chỉ tham khảo".

### WP-1 · Vật hero + thư viện vật liệu PBR
- `config/materials3d.json`: ≥ 12 vật liệu có tên (`rubber_new`, `rubber_worn`, `asphalt_wet`, `steel_brushed`,
  `chrome`, `plastic_matte`, `glass`, `ice`, `water`, `skin`, `fabric`, `paper`) — mỗi cái: color, roughness, metalness,
  clearcoat, sheen, transmission/IOR khi cần, bump/normal thủ tục (canvas, tất định theo seed), **nguồn** cho số liệu.
  Prop `stage` nhận `"material": "<tên>"`; look 3D vẫn được ghi đè màu theo palette style.
- `engines/three/hero.js` (mới, nạp từ `props.js`): vật hero thủ tục mức chi tiết cao cho cận cảnh, tham số hoá, ví dụ
  `tire` (gai, rãnh, chữ nổi để trống, **`vent_hairs` dạng instanced** có thể gãy/rụng), `bolt`, `coin`, `phone`,
  `bulb`, `ice_cube`, `water_drop`, `muscle_fiber`, `bone_section`. Mỗi vật có `detail: "far"|"mid"|"macro"` (số
  polygon/texture theo khoảng cách camera) và vai màu `hot/cold/ink`.
- Hình học bắt buộc có (dùng chung cho mọi hero): `strand` (sợi thon + cong + lệch pha, instanced, ≥ 2000 sợi vẫn trong
  ngân sách), `lathe` (vật tròn xoay từ profile), `pattern` (lặp chi tiết theo chu vi/lưới), `bevel` (bo cạnh — cạnh sắc
  là dấu hiệu "đồ hoạ lập trình"), `wear` (mòn/bẩn thủ tục theo seed).
- **Vòng look-dev bắt buộc cho mỗi hero**: dựng 3 still (xa / vừa / macro) → so cạnh ảnh tham chiếu (người dùng đưa vào
  `assets/user/ref/`, chỉ để so, không đưa vào video) → sửa → lặp ≤ 3 lần; lưu tờ so sánh vào `qa/round28/hero/<tên>.jpg`.
- Test: mọi vật liệu hợp lệ, mỗi hero dựng được ở 3 mức chi tiết dưới ngân sách frame của `docs/PERF.md`.

### WP-2 · Preset ánh sáng có tên + kiểm đo
- Giá trị xuất phát (luật 4–7 của file nghiên cứu, rồi tinh chỉnh bằng frame thật): key có bóng ~2; **hai rim màu bù**
  (cam + teal) đặt sau/bên, quay chậm để highlight trượt trên vật; env 0.3–0.8; bloom strength .6–1.0 / radius .5–.8 /
  threshold .8–.9; `FogExp2` .03–.06 cùng màu nền; nền đen ngả xanh; ≤ 2 màu nhấn. Ảnh phẳng → giảm env, tăng rim, tối
  nền; cháy → giảm exposure (0.7–0.9) trước khi đụng từng đèn. Thêm `light_sweep` (một dải sáng quét qua vật hero một
  lần, neo theo từ).
- `stage` nhận `"light_rig": "three_point" | "rim_macro" | "product_soft" | "practical_night" | "silhouette"` (+ ghi đè
  từng đèn). Định nghĩa trong `engines/three/lightrigs.js`: vị trí tương đối theo camera + vật hero, tỉ lệ key:fill
  (vd 4:1 cho `three_point`, 8:1 cho `rim_macro`), nhiệt màu, bóng, nón sáng thể tích tuỳ chọn, sương chiều sâu.
- `vidlib/lightcheck.py`: đo trên frame đã dựng — độ sáng nền (vẫn đạt `black_min` của style), độ tương phản vật/nền,
  **độ sáng viền** (rim) trên mặt nạ vật hero (dùng mask từ pass id/màu phẳng), vùng cháy sáng. Vào `qareport` mức vàng.
- Brief (`prompts/storyboard_brief.md`): mỗi shot code 3D chọn `light_rig` theo vai shot (hook = `rim_macro`, giải thích
  cơ chế = `three_point`, payoff = `silhouette`/`practical_night`).

### WP-3 · Ngữ pháp ống kính + nhịp camera
- `stage.camera` thêm `lens` (mm → fov theo khung 9:16), `focus` (`"prop:<id>"` | khoảng cách), `aperture`,
  `focus_pull` (keyframe nét), `move` có tên: `push_in`, `pull_out`, `orbit_slow`, `crane_down`, `rack`, `macro_slide`
  (trượt sát bề mặt), dùng easing của `lib/motion` (không easing tự chế).
- Luật trong `cinema_lint.py` (vàng, đỏ với style `measured_cinema`): **một đường cong camera mỗi cảnh** (push-in/orbit
  60–120° cả clip, `inOutSine`, 3–4 keyframe); FOV mặc định 30–40° (> 55° vàng); vật hero chiếm 1/3–1/2 chiều cao khung
  (đo bbox); shot `detail: macro` phải có DOF nhẹ kéo nét về vật hero; không đổi `lens` giữa chừng trừ `dolly_zoom`.
- Luật keyframe (luật 8): không nội suy tuyến tính trừ quay đều; vào cảnh động 2–3 thuộc tính cùng lúc; stagger
  0.15–0.3 s; ra cảnh nhanh hơn vào; một họ easing mỗi clip; `outBack` chỉ cho scale, ≤ 2 lần/clip.
- **Không bật lại "thở idle"** cho vật/nhân vật để chống đứng hình: dùng camera creep. (Repo tham chiếu đã bỏ idle vì làm
  hình rối; khớp với chữ ký Measured Cinema.)
- Move `explode` (exploded view: tách lớp theo trục, leader line + nhãn từng bộ phận, tối đa 4 nhãn) — kiểu shot cơ chế
  mạnh nhất trong các repo tham chiếu.
- Sửa backlog vòng 27 mục 3 (`spine.py` không bay xuyên actor tiền cảnh, ẩn nhãn `fixed` trước khi bay, nền liền).

### WP-4 · Keyframe khớp từng chữ của lời đọc (lớp quan trọng nhất)
- Nguồn mốc: `work/` timing hiện có (ElevenLabs ký tự → từ; Edge/whisper → từ). Viết `vidlib/wordsync.py`:
  `resolve(at, shot, marks) -> frame` với `at = {"word": str, "nth": int=1, "offset": float=0, "edge": "start"|"end"}`;
  không tìm thấy từ → lỗi lint rõ ràng (exit 3), không âm thầm rơi về `u`.
- `codeshot.py` đổi mọi `at` dạng từ thành `u`/frame **trước** khi ghi job.json (engine vẫn chỉ thấy số; không mốc thời
  gian nào nằm trong mã engine — giống `boardplan.py`). Áp cho: keyframe prop/camera của `stage`, `fx[]`, `body.release`,
  actor/nhãn của html `scene`, `text_fx`.
- Luật thời điểm (lấy từ luật engine board): hình/nhãn bắt đầu **0–3 frame trước** từ khoá và còn ≥ 0.7 s đọc; cue SFX
  hit trùng frame chạm. Test với mốc giả lập và với một dự án thật đã có timing.
- Đo độ chính xác mốc từ: đọc lại audio bằng whisper (đã có trong `timing.py`), so với mốc gốc → mục tiêu **lệch trung
  vị ≤ 40 ms, tệ nhất ≤ 200 ms** (mức repo tham chiếu đã đo được). Ghi số vào `qa/report.md`.
- Brief: **mỗi beat hình phải nêu "từ neo"** của nó; shot không có từ neo → linter vàng. Một video phải có ít nhất một
  "khoảnh khắc 3D đúng chữ" (nhấc/lật/tách lớp vật đúng lúc nói từ khoá) — đây là đòn của video tham chiếu 10 triệu view.
- **Chữ trong cảnh tương phản độ đậm** (kiểu `textstyle`): `"weight_split": [["that", "light"], ["escaped.", "bold"]]`,
  từng từ hiện đúng mốc của nó, neo vào vật/khoảng trống cảnh (dùng `track.py` + occlusion), ngoài 30% dưới (phụ đề).
  Đây là kỹ thuật chung, câu chữ do brief viết mới cho từng video.

### WP-5 · Hạt + vật lý cho cận cảnh
- `fx[]` thêm: `strands` (sợi mảnh instanced, cong theo gió/ruột lực), `debris`, `air_jet` (luồng khí có hạt nhỏ đi theo
  đường cong), `dust_motes` (bụi lơ lửng bắt rim light — tạo chiều sâu), `drip`. Tham số kích thước theo `detail`.
- Ví dụ cơ chế dùng được nhiều chủ đề: khí bị đẩy qua lỗ nhỏ → cao su chảy vào lỗ → thành sợi (nguyên lý lỗ thoát khí của
  khuôn) — viết như một **recipe** trong `config/metaphors.json` (cơ chế "vent/escape"), không gắn riêng chủ đề lốp.
- Vật lý Rapier: hỗ trợ `body` cho instanced nhỏ (≤ 200 vật) vẫn tất định; đo thời gian build.
- Số xuất phát cho `dust_motes`: 500–2000 điểm, additive, size .02–.05, seed tất định, quay rất chậm. Trường lực cho
  sợi/khói: curl noise tính sẵn theo seed (ý tưởng từ `iart-ai/webgl-animation-skills/particle-system`, MIT).

### WP-R · Engine thứ năm: Remotion (làm sau WP-4, trước WP-5a)
**Vai — Remotion làm phần nó mạnh hơn, không làm lại phần đã tốt:**
| Việc | Engine |
|---|---|
| Cảnh 3D macro, vật lý Rapier, nhân vật 3D, set đêm | three.js `stage` (giữ — đã đẹp ở ánh sáng/nền, xem mục 0.1) |
| **Chữ động khớp từng từ** (tương phản độ đậm, nảy theo từ), phụ đề kiểu reels, thẻ số | **Remotion** |
| **Khoảnh khắc 2.5D/CSS-3D** (nhấc/lật/tách lớp một vật phẳng đúng chữ — kiểu video 10 triệu view của bản tham chiếu) | **Remotion** |
| Thẻ công thức chuyển động (transition, typography, light & emphasis) — port ý tưởng từ `video-shotcraft` (Apache-2.0, ghi nguồn) | **Remotion** |
| Chart/sơ đồ/"một cú máy liền" spine | html (giữ) · Manim (giữ) |
| Cảnh 3D cần React (`@remotion/three`) | chỉ khi three.js `stage` không làm được — ghi lý do vào DECISIONS |

**Cấu trúc:**
- `engines/remotion/`: `package.json` + `package-lock.json` **khoá phiên bản** (`remotion`, `@remotion/cli`,
  `@remotion/renderer`, `@remotion/three` khi cần), `src/Root.tsx` đăng ký composition theo **beat** (giống html:
  `kinetic_words`, `lift3d`, `stat_card`, `recipe:<tên>`…), `src/theme.ts` sinh từ `styles/<id>.json` (không màu/easing
  viết tay trong component), `src/motion.ts` = cùng easing với `lib/motion` (test đối chiếu như JS/Python hiện có).
- `engines/remotion/__init__.py`: `job()` ghi `props.json` (dữ liệu shot + mốc từ đã đổi sang frame bởi `wordsync.py`) →
  `render()` gọi `npx remotion render` bằng `subprocess` (list args, không `shell=True`), `--props`, `--frames`,
  `--concurrency` theo `config/channel.json → code_render.remotion_workers`, xuất PNG sequence hoặc MP4 → `meta.json`
  + frame đầu/cuối + `text_crops` cho OCR. Kết quả theo hợp đồng `Clip` của `adapter.py`.
- `codeshot.engine_of`: thêm `code.engine: "remotion"` + `code_engine` của style; beat không có → rơi về html như luật cũ.
- Font: dùng font đã bundle trong repo, chờ `delayRender` tới khi font nạp xong (không tải font từ mạng lúc dựng).
- Tất định: không `Math.random()`/`Date.now()`; mọi thứ theo `useCurrentFrame()`; `random(seed)` của Remotion nếu cần.
- Nối với video: shot Remotion là shot riêng, cắt cứng/`zoom_through` hậu kỳ như cặp khác engine (`partzoom.py`); với
  spine html là "ô ma" giống Manim. Nền: đen theo style, có kênh alpha khi dùng làm lớp phủ (ProRes 4444/WebM alpha).
- `studio.py doctor`: kiểm Node ≥ 22, `node_modules` đã cài (`npm ci` trong `engines/remotion/`, không cài toàn cục),
  headless browser của Remotion. `ui/` danh sách trắng lệnh nếu UI gọi tới.
- `.gitignore`: `engines/remotion/node_modules/`, `engines/remotion/out/`.

**License (bắt buộc ghi trong báo cáo):** Remotion miễn phí cho cá nhân / tổ chức ≤ 3 người; vượt ngưỡng phải mua license
công ty. Ghi vào `rights/ledger.json` mục "chờ chủ kênh xác nhận quy mô" — **không** tự mua, tự đăng ký.

**Kiểm:** `tests/test_remotion_engine.py` (job/props hợp lệ, engine_of, chọn rơi về html khi thiếu Node); `scripts/smoke.py`
thêm đường Remotion; `perf engines` đo s/frame Remotion cạnh html/three/manim vào `docs/PERF.md`; visual regression có
golden cho 2 beat Remotion. Một shot `kinetic_words` + một shot `lift3d` dùng trong bài benchmark WP-7.

### WP-5a · Video dài (tới 60 s) và nhiều cảnh — không vỡ chất lượng
Căn cứ: `docs/research/ROUND28_OPEN_SOURCE.md` mục 4. **Dữ liệu kênh: 30–33 s dẫn đầu, 40–54 s chỉ 2–47 view/ngày** →
60 s là ngoại lệ có lý do, không phải mặc định.

1. **Cổng độ dài** (`vidlib/retention.py`): storyboard > 45 s chỉ qua khi `length_profile: "long"` + brief ghi lý do
   (cơ chế ≥ 4 bước) + mỗi đoạn ≤ 5 s có **một thay đổi hình mới** (vật mới / góc máy mới / trạng thái đổi) + re-hook mỗi
   ~15 s. Thiếu → đỏ. Thêm profile `long` vào `config/channel.json` (50–62 s, 12–16 shot, shot 3.5–5 s).
2. **Ít thế giới, nhiều góc máy (coverage)**: video 60 s dùng **tối đa 3 "thế giới"** (set + hero), mỗi thế giới cho 4–6
   shot bằng góc máy khác nhau (toàn / trung / macro / chèn chi tiết / bay xuyên) qua `storyboard.takes` đã có. Brief +
   linter: > 3 set khác nhau → vàng; shot liền nhau cùng set phải đổi cỡ cảnh hoặc trục máy (tránh "nhảy hình").
3. **Phân hạng asset** (ghi trong storyboard `assets: {A: [...], B: [...], C: [...]}`):
   - **A — hero** (1, tối đa 2/video): dựng thủ tục WP-1, look-dev đủ 3 vòng, xuất hiện ở hook + twist + payoff.
   - **B — phụ** (2–4): hero có sẵn ở mức `mid` hoặc model CC0 trong `config/assets3d.json` (479 model đã có) + vật liệu WP-1.
   - **C — nền/đạo cụ xa**: icon3d, model CC0, `detail: far`, nằm trong vùng nhoè DOF.
   Linter: hạng A > 2 → vàng (không đủ công look-dev); shot macro chỉ được dùng hạng A/B.
4. **Animatic trước, look-dev sau**: stage tuỳ chọn `animatic` = dựng **toàn video** ở 1/3 độ phân giải, chất liệu phẳng, không
   hậu kỳ, có VO + phụ đề, ≤ 2 phút máy cho 60 s → tờ tiếp xúc + MP4 → duyệt nhịp, rồi mới làm look thật. Gộp chung cơ chế
   dừng-chờ với `--sample` (WP-5b).
5. **Trộn engine theo vai** (giữ luật đã có): 3D macro cho hook / twist / payoff + 1–2 shot cơ chế; số liệu → html; sơ đồ →
   html `scene`/Manim. Mục tiêu 60 s: 3D ≈ 50–70% thời lượng, không bắt mọi shot là macro.
6. **Kỹ thuật dựng**: mỗi shot một tiến trình như hiện nay; trong một take nhiều shot, dọn `dispose()` khi đổi set, ghi
   `renderer.info.memory` vào `meta.json`; cache theo vân tay shot (đã có) để sửa một shot chỉ dựng lại shot đó; đo và
   ghi thời gian máy cho 60 s vào `docs/PERF.md` (mục tiêu: animatic ≤ 2 phút, bản cuối ≤ 25 phút trên máy này).
7. **Đồng nhất qua nhiều cảnh**: cả video dùng một `light_rig` gốc + tối đa 2 biến thể, **bộ 2–3 ống kính cố định**
   (vd 24 mm toàn, 50 mm trung, 100 mm macro), một "color script" theo hồi (mở – cơ chế – twist – payoff), cùng họ easing.
   Lint đo lệch nhiệt màu/độ sáng trung bình giữa các shot liền nhau.
8. **WP-7 thêm bài thứ ba dài 55–60 s** (vẫn không đăng) để chứng minh mục 1–7; báo điểm thật, kể cả khi 60 s thua 30 s.

### WP-5b · Style là "file chữ khoá look" + làm mẫu trước
- Đã có `styles/<id>.json`. Thêm khối `motion` (họ easing, độ dài stagger, kiểu camera ưa dùng, `light_rig` mặc định,
  mức bloom/fog, số màu nhấn) để agent **đọc luật rồi viết cảnh mới**, không dùng template cứng (cách các repo 39 / 86 /
  100+ style làm). `styles --cards` sinh thêm mục này vào `styles/<id>.md`.
- Stage tuỳ chọn `sample` (cờ `--sample`): dựng **shot hook có tiếng** (≤ 6 s) + tờ tiếp xúc 3×4 của cả storyboard →
  dừng chờ duyệt (exit code mới, ghi vào CLAUDE.md), rồi mới dựng hết. Không phá luồng `--look-ok` hiện có.
- `harsh-viewer` đọc **tờ tiếp xúc 3×4** thay vì từng frame rời (giảm token); thêm script `scripts/contact_sheet.py`
  nếu chưa có.
- `scripts/style_compare.py` (đã có) chạy được với `--sample` để so cùng hook trên 3 style trước khi chọn.

### WP-6 · Backlog vòng 27 (bắt buộc làm, vì đang kéo điểm xuống)
Theo `docs/ROUND27_REPORT.md` mục 4: (1) rig 2D `crunch`, `leg_ext`, `plug_ears`, `talk`, `skate/slip`, organ
`skull`/`inner_ear`, x-ray giữ sắc da · (2) lint chặn hook khi nhân vật chỉ đứng/thở mà lời có động từ vận động ·
(4) `spin_loop` `hold_at`/keyframe rpm · (5) trần tốc độ lời 2.8 từ/giây + nghỉ 0.3 s trước twist cho Edge ·
(6) `ground` kéo tới mép dưới · (7) motiongate vàng khi < 10% khung chuyển động nhanh. (Mục 3 nằm ở WP-3.)

### WP-7 · Benchmark A/B "trước / sau" (không đăng)
- Dự án nội bộ `bench-tire-hairs` (thêm vào `.gitignore` nếu cần; không vào lịch, không `upload-yt`). Dựng 2 bản cùng
  một storyboard: **A** = tool trước vòng 28 (checkout commit `348625f` vào worktree riêng), **B** = tool sau vòng 28.
- Đo: `harsh-viewer` (mỗi bản một lượt mù), `lightcheck`, tỉ lệ khung có DOF, tỉ lệ khung chuyển động nhanh
  (`motiongate`), độ lệch trung bình chữ↔từ (ms), thời gian render/frame. Ghép `qa/round28/ab.mp4` (2 bản cạnh nhau).
- Mốc "trước" có sẵn: `qa/round28/probe/tire-probe-now.jpg`. Bản B phải có một khung macro đặt cạnh
  `reference-ad.jpg` mà người xem không phân biệt được bên nào "Claude alone" (hỏi `harsh-viewer` lượt mù: chấm hình ≥ 8).
- Thêm một bài thứ hai **khác hẳn chủ đề** (ví dụ vì sao băng trơn — làm lại cảnh macro bề mặt băng + lớp nước) để chứng
  minh nâng cấp là tổng quát.
- Tiêu chí đạt: bản B `harsh-viewer` overall **≥ 8.0** (hook ≥ 8, hình ≥ 8) ở cả 2 bài, QA 0 đỏ. Không đạt thì báo điểm
  THẬT và nêu nút thắt còn lại; không làm đẹp số.

### WP-8 · Tài liệu chuẩn cho agent (để lần sau Claude/Gemini tự viết cảnh 3D đúng chuẩn)
- `.claude/skills/black-lab-toon/SKILL.md` thêm 5 mục ngắn, mỗi mục có ví dụ JSON `stage` thật đã chạy được:
  **chia phân cảnh** (1 ý/shot, 4–6.5 s, vai: hook / cơ chế / số / twist / payoff), **ánh sáng 3 điểm & preset**,
  **vật liệu PBR**, **hạt / vật lý**, **nhịp camera + keyframe theo từ**.
- Cập nhật `prompts/storyboard_brief.md` (khối chọn `light_rig`, `lens`, `material`, `at.word`), `CLAUDE.md` (mục vòng 28,
  một đoạn ngắn kiểu các vòng trước), `HUONG_DAN.md`, `docs/CHANGELOG.md` (4.8.0), `docs/DECISIONS.md` (D-028-*),
  `docs/STYLE_AUDIT.md` (repo đã xác minh), `docs/ARCHITECTURE.md` (thêm engine Remotion vào bản đồ tầng; CLAUDE.md đã có
dòng luật D-028-0, chỉ cần thêm `engines/remotion/` vào bảng "Bản đồ code"), `styles/<id>.md` qua `python studio.py styles --cards` nếu đổi style JSON.
- Snapshot prompt: chỉ `UPDATE_SNAPSHOTS=1 python -m unittest tests.test_compiler` khi thay đổi prompt là chủ ý.

---

## 5. Thứ tự, nhánh, commit

1. Nhánh mới `round-28-keyframe-grade` tách từ `round-27-quality-7-5` (HEAD `348625f`). Không đụng thư mục chưa theo dõi
   `ideas/body-myths-…` của chủ kênh.
2. Thứ tự: WP-0 → WP-1 + WP-2 (song song được) → WP-3 → WP-4 → WP-5 → WP-R → WP-5a → WP-5b → WP-6 → WP-7 → WP-8.
   **Hai điểm dừng chờ chủ kênh** (vòng này lớn, không chạy một mạch):
   - **Dừng 1** sau WP-0 → WP-3: dựng lại đúng cảnh `qa/round28/probe/tire-probe.json` bằng hero/vật liệu/đèn/ống kính
     mới → ảnh `qa/round28/probe/tire-probe-after.jpg` đặt cạnh ảnh "trước" và ảnh tham chiếu. Chủ kênh chưa duyệt khung
     này thì không làm tiếp (nếu nền móng hình chưa đạt, làm phần còn lại là phí).
   - **Dừng 2** sau WP-4 → WP-6: một video 30 s hoàn chỉnh có giọng + chữ khớp từ → chủ kênh xem rồi mới làm WP-7, WP-8.
3. Sau mỗi WP: `python -m ruff check .` · `python -m unittest discover -s tests -t .` · `python scripts/smoke.py` ·
   `python scripts/visual_regression.py` (chỉ `--update` golden khi thay đổi hình là chủ ý, ghi lý do vào DECISIONS).
4. Commit kiểu Conventional Commits, mỗi WP ≥ 1 commit, ví dụ `feat(three): named light rigs and rim check`.
   Không ghi dòng `Co-Authored-By: Claude …` (các vòng trước do Claude làm; vòng này do Gemini làm) — ghi đúng tên
   agent đang chạy hoặc để trống, theo quy ước của chính công cụ Gemini.
   Push nhánh; **không merge `main`, không mở PR nếu chủ kênh chưa bảo**.
5. Ghi tiến độ vào `docs/ROUND28_PROGRESS.md` sau mỗi WP (để phiên khác nối tiếp được nếu hết ngữ cảnh).

---

## 6. Định nghĩa "xong"

- [ ] `docs/ROUND28_GAP.md` có bảng lớp → đã có → thiếu → WP, kèm nguồn đã mở trang.
- [ ] ≥ 12 vật liệu PBR có nguồn, ≥ 8 vật hero 3 mức chi tiết, 5 preset ánh sáng, `lightcheck` trong QA.
- [ ] Mọi dòng ❌ trong bảng 0.1 thành ✅, có ảnh trước/sau cùng góc máy.
- [ ] `stage` nhận `lens`/`focus`/`focus_pull`/`move`; lint ngữ pháp ống kính.
- [ ] `at: {"word": …}` chạy cho `stage`, html `scene`, `fx`, `text_fx`; lệch chữ↔từ trung bình ≤ 2 frame (đo, có test).
- [ ] Chữ tương phản độ đậm theo từng từ, neo trong cảnh, né phụ đề.
- [ ] Mốc từ: lệch trung vị ≤ 40 ms (đo bằng whisper đọc lại); mỗi beat có từ neo; ≥ 1 khoảnh khắc 3D đúng chữ/video.
- [ ] Engine Remotion chạy qua `adapter.py` (`kinetic_words`, `lift3d`, ≥ 3 thẻ công thức), `doctor`/smoke/test/perf/golden
      xanh, license ghi vào `rights/ledger.json` chờ chủ kênh xác nhận.
- [ ] Video 55–60 s: cổng độ dài, ≤ 3 thế giới, phân hạng A/B/C, animatic ≤ 2 phút máy, bản cuối ≤ 25 phút, đo trong
      `docs/PERF.md`; điểm thật của bài 60 s so với bài 30 s.
- [ ] Style có khối `motion`; `--sample` dựng hook có tiếng + tờ tiếp xúc 3×4 rồi dừng chờ duyệt.
- [ ] Mỗi luật lấy từ repo ngoài có ghi nguồn + license trong `docs/STYLE_AUDIT.md`; không dòng mã nào từ repo
      PolyForm/không license.
- [ ] 6 hạng mục backlog vòng 27 đã làm (WP-6) + mục 3 trong WP-3.
- [ ] A/B 2 bài: bảng số đo + điểm `harsh-viewer` thật + `qa/round28/ab.mp4`.
- [ ] Skill/brief/CLAUDE.md/HUONG_DAN/CHANGELOG/DECISIONS/STYLE_AUDIT cập nhật; ruff 0, unittest xanh, smoke xanh.
- [ ] `docs/ROUND28_REPORT.md` (tiếng Việt): đã làm gì, số đo trước/sau, điểm thật, việc còn lại cho vòng 29.

## 7. Báo cáo cuối cho chủ kênh (tiếng Việt, ngắn)
1. Điểm `harsh-viewer` A vs B của 2 bài benchmark (số thật). 2. Ba ảnh trước/sau đáng xem nhất (đường dẫn trong
`qa/round28/`). 3. Những gì KHÔNG làm được và vì sao. 4. Lệnh để chủ kênh tự thử: một ví dụ `stage` JSON ngắn dùng
`hero` + `material` + `light_rig` + `lens` + `at.word`.
