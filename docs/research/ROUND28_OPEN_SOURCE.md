# Vòng 28 — Nghiên cứu mã nguồn mở + "bản tham chiếu" (11/12/2026)

Mở trang thật ngày 11/12/2026 (README qua raw.githubusercontent.com, sao/license qua GitHub API). Tài liệu cho người
làm; không có chữ nào ở đây đi vào video. **Chỉ đọc**: không cài skill/plugin nào (luật CLAUDE.md), không chép mã của
repo không có license cho phép dùng thương mại.

## 1. Bảng repo đã xác minh

| Repo | ★ | License | Engine | Có gì đáng học | Dùng được |
|---|---|---|---|---|---|
| Vincentwei1021/video-talkcraft | 2.8k | **PolyForm Noncommercial** | Remotion | 108 "thẻ công thức chuyển động"; keyframe khớp **từng chữ** (đo lệch trung vị 20–40 ms, tệ nhất 200 ms); hệ "7 lớp chống PPT"; mỗi cảnh **chỉ một đường cong camera đẩy/kéo cực chậm**; tắt "thở idle" từ 04/09/2026 (làm giảm thay vì tăng); QA 3 lớp; tờ tiếp xúc 3×4 cho reviewer (giảm token ~4×); làm **1 shot mẫu có tiếng cho duyệt trước** rồi mới làm hết | **Chỉ ý tưởng** (kênh có kiếm tiền → không chép mã) |
| Vincentwei1021/video-shotcraft | 26.5k | Apache-2.0 | Remotion | 124 thẻ / 150 shot chia 10 nhóm (Opening, Camera, Transitions, Typography, Light & Emphasis, Rhythm, Outro…); mỗi thẻ: ý đồ, tham số, **"lỗi đã biết"**; `exploded-view`, `spotlight-sweep`, `axis-rescale-shock`, `paparazzi-flash` | Ý tưởng + có thể chép thuật toán (ghi nguồn Apache) |
| cumalibilgic/cinematic-3d-video | 23 | MIT | **three.js + Chrome headless + ffmpeg** (đúng stack của mình) | `references/cinematography.md` + `looks.md`: **toàn số đo cụ thể** (xem mục 2) | Chép số liệu (MIT, ghi nguồn) |
| artemnovitckii/claude-animation-skills | 2.5k | MIT | three.js/HyperFrames | Đã có trong `vendor/` (vòng 7). 11 skill: 3D cartoon "what if", exploded view `/breakdown` có leader line, map route, PS1 low-poly | Đã rà |
| iart-ai/motion-skills (+ 19 gói) | 2.9k | MIT | Remotion/canvas/three | `animation-principles`, `motion-art-direction`; gói `webgl-animation-skills` (shader-glsl, threejs-animation, particle-system: curl noise, flow field, GPU Points) | Ý tưởng + thuật toán |
| haidrrrry/claude-remotion-skill | 1.8k | MIT | Remotion | 10 luật chuyển động (mục 3) | Ý tưởng |
| deenukhan/animation-styles | 385 | MIT | Remotion SVG/canvas | **39 style, cùng một phim 5 s** vẽ lại 39 lần (whiteboard, ukiyo-e, stained glass, silent film, low-poly, lidar point cloud, hologram…) | Ý tưởng style |
| lumtekvn/lumreels | 729 | không ghi | HTML/SVG/WebGL | **100+ style, mỗi style là MỘT FILE CHỮ** (palette, font, bố cục, nhịp theo beat) mà AI đọc rồi viết cảnh mới; batch 1 nội dung × 12 style; báo glyph thiếu / chữ tràn / chữ nhỏ trước khi dựng; −14 LUFS | Chỉ ý tưởng |
| GODGOD126/opus-5-5-86-styles-in-motion | 133 | không có | HTML | 86 style; quy trình **gợi ý 3 style kèm ảnh → làm mẫu 20 s → duyệt → làm cả phim** | Chỉ ý tưởng |
| WoYun520/codefilm-studio | 85 | không ghi | Canvas + WebGL2 | 33 "style pack" có `style.md` riêng; `03-monochrome-3d-dof` (bokeh đĩa Vogel), `18-liquid-glass-optics` (khúc xạ SDF + caustics) | Chỉ ý tưởng |
| RajaskaJanuardani/motion-craft | 25 | MIT | Remotion | 44 file spec style + 103 storyboard mẫu; QA ghi FAIL/PARTIAL/PASS **chỉ theo kiểm tra thật sự đã chạy**; vùng an toàn đo bằng hình chữ nhật thật, không suy từ waypoint | Ý tưởng |
| zhuyansen/awesome-claude-video-skills | 3.7k | không ghi | — | Danh mục ~180 repo video cho agent, có nhãn an toàn | Danh mục |

Repo khác cùng stack three.js để tham khảo thêm (chưa đọc kỹ): `SunandBean/paper2video` (MIT, explainer three.js +
TTS cục bộ), `Moessif/code-video-showcase` (MIT, three.js + nhạc numpy), `PHANTOMTONYT/motion-design-skills` (MIT, 3D toy /
kinetic type / sơ đồ), `Bajanpunkw/reverse-engineer-video` (dựng lại style một video bằng three.js).

Không tìm thấy: con số "56 skill" của iart-ai đúng là "56+ skills across 19 packs" (README); "109 thẻ" của talkcraft hiện
là **108**.

## 2. "Bản tham chiếu" (gói trả phí trong ảnh) — làm gì thật

Trang sản phẩm + bài hướng dẫn 3D của họ (đọc 11/12/2026): engine là **Remotion**; điểm bán là *"every scene animated on
the exact word"*, *"captions that follow every spoken word"*, *"your look is saved once and used every time"*; mặc định
**chỉ có giọng, không nhạc**. Video 10 triệu view của họ dùng **CSS 3D nhấc một vật lên đúng chữ "invisible" ở 14.6 s**,
không phải engine 3D. Bài của họ nói điểm yếu người dùng hay gặp là **camera và ánh sáng → "đưa số cho Claude thay vì tính
từ"**. Kết luận: cái làm họ khác "Claude alone" không phải công nghệ, mà là (1) đồng bộ theo từ, (2) look được khoá sẵn,
(3) số liệu ánh sáng/camera cụ thể, (4) một khoảnh khắc 3D đúng chữ.

## 3. Best practice rút ra (đã gộp, có số) → việc trong tool

| # | Luật | Nguồn | Vào đâu trong repo |
|---|---|---|---|
| 1 | Mỗi cảnh **một vật chính, một ý**; vật chiếm **1/3–1/2 chiều cao khung** | cinematic-3d-video | `cinema_lint` (đo bbox vật hero) |
| 2 | Camera **luôn chuyển động chậm**: push-in + orbit 60–120° cả clip, `inOutSine`; 3–4 keyframe/clip; **một đường cong camera mỗi cảnh** | cinematic-3d-video, talkcraft | `stage.camera.move`, lint ≤ 1 move/beat |
| 3 | FOV **30–40°** = điện ảnh; ≥ 60° = trông như game | cinematic-3d-video | `lens` mặc định 35–50 mm, lint FOV > 55° vàng |
| 4 | Ánh sáng 3 nguồn: key có bóng (~2), **2 rim màu bù** sau/bên (orange+teal…), env 0.3–0.8; rim **quay chậm** để highlight trượt trên vật; phẳng → giảm env, tăng rim, tối nền; cháy → giảm exposure 0.7–0.9 trước | cinematic-3d-video | `light_rig` preset + `lightcheck` |
| 5 | Vật liệu: kim loại `metalness 1, roughness .15–.3, clearcoat 1` (cần env để phản chiếu); kính `transmission 1, thickness .5–2, ior 1.45`; nhựa mờ `roughness .6–.8`; sàn tối bóng `roughness .2–.35, metalness .8`; phát sáng = màu HDR ×4 + bloom; mặt cong cần đủ segment | cinematic-3d-video | `config/materials3d.json` |
| 6 | Bloom `strength .6–1.0, radius .5–.8, threshold .8–.9` (> 1.2 thành sương mờ); fog `FogExp2` .03–.06 cùng màu nền; nền **đen ngả xanh** giàu hơn đen tuyền; ≤ 2 màu nhấn | cinematic-3d-video | `LOOK3D` kiểm lại giá trị |
| 7 | Lớp chi tiết: bụi 500–2000 `Points` additive size .02–.05, quay rất chậm; **light sweep** một lần lúc lộ tiêu đề; **DOF nhẹ** kéo nét về vật hero | cinematic-3d-video | `fx: dust_motes`, `light_sweep`, `focus_pull` |
| 8 | Không nội suy tuyến tính (trừ quay đều); vào cảnh động 2–3 thuộc tính cùng lúc; **stagger 0.15–0.3 s**; ra cảnh nhanh hơn vào; một họ easing mỗi clip; `outBack` chỉ cho scale, 1–2 lần/clip | claude-remotion-skill, cinematic-3d-video | linter keyframe |
| 9 | Không khung đứng yên > ~1 s; 0.5 s đầu đã có chuyển động; mỗi shot ≥ 2 s | cinematic-3d-video | đã có (freeze QA) — giữ |
| 10 | Chữ ≤ 6 từ/thẻ, hiện sau khi vật "đáp", giữ ≥ 2 s; vùng UI che **~15% dưới, ~10% trên** khung dọc | cinematic-3d-video | `textfx`, safe-zone đã có |
| 11 | **Mọi beat neo vào một chữ của lời**; lệch mục tiêu ≤ 40 ms trung vị | talkcraft, bản tham chiếu | `wordsync.py` (WP-4) |
| 12 | **Look khoá một lần** = một file chữ (palette, font, bố cục, nhịp); AI đọc file rồi viết cảnh mới, không dùng template cứng | lumreels, codefilm, bản tham chiếu | đã có `styles/<id>.json` → thêm `motion_rules` + `light_rig` mặc định |
| 13 | **Mẫu trước, phim sau**: 1 shot (hoặc 20 s) có tiếng cho duyệt → mới dựng hết | talkcraft, GODGOD126, cinematic-3d-video | stage mới `sample` trước `render` (tuỳ chọn) |
| 14 | Reviewer xem **tờ tiếp xúc 3×4** thay vì từng frame | talkcraft | `harsh-viewer` + contact sheet |
| 15 | Thẻ công thức có mục **"lỗi đã biết / tự kiểm vị trí"**, chép vào storyboard khi dùng | talkcraft, shotcraft | `config/metaphors.json` + brief |
| 16 | QA chỉ ghi PASS cho kiểm tra **đã chạy thật**; vùng an toàn đo bằng hình chữ nhật trên frame | motion-craft | `qagate` |
| 17 | Một khoảnh khắc 3D ngắn đúng chữ khoá (nhấc/lật/tách lớp) đủ tạo "wow" trong video 2D | bản tham chiếu | html `scene` + `card2d`/`hybrid.js` |
| 18 | "Exploded view" có leader line + nhãn từng bộ phận là kiểu shot cơ chế mạnh | claude-animation-skills `/breakdown`, shotcraft | `stage` move `explode` |

## 4. Video 60 s nhiều cảnh — làm sao không vỡ chất lượng (tra 11/12/2026)

| # | Phát hiện | Nguồn | Mức tin |
|---|---|---|---|
| 1 | Không có nghiên cứu công khai nào đo "số cảnh / độ dài shot" của Shorts 60 s với giữ chân. Lời khuyên thực hành: video dài hơn cần **một nhịp mới (hình hoặc ý) mỗi 5–7 s** | [Opus](https://www.opus.pro/blog/ideal-youtube-shorts-length-format-retention) | thực hành, không phải nghiên cứu |
| 2 | Shorts ≥ 60 s thường cần giữ chân 80–90% mới đẩy tốt; Short trung bình 2026 ≈ 33 s | [Toptal](https://www.toptal.com/creator/post/youtube-shorts-length) | thực hành |
| 3 | Khảo sát 507 creator: 46% cho rằng < 30 s tốt nhất | [Adobe Express](https://www.adobe.com/express/learn/blog/youtube-shorts-length-study) | ý kiến, không phải số đo |
| 4 | **Dữ liệu chính kênh** (30/11/2026): 30–33 s dẫn đầu, 40–54 s chỉ 2–47 view/ngày | `config/channel.json → _doc_duration_30_11` | số thật của kênh |
| 5 | **Animatic trước 3D**: chỗ rẻ nhất để sửa nhịp, kiểm thời lượng từng cảnh trước khi làm hình thật | [GarageFarm](https://garagefarm.net/blog/3d-animation-workflow-your-complete-beginners-guide-to-animation-production), [Blue Carrot](https://bluecarrot.io/blog/how-to-create-an-animation-pipeline/), [Moonb](https://www.moonb.io/blog/guide-to-the-animation-process) | thực hành studio |
| 6 | Explainer ngắn: **tái dùng** (template, thư viện asset, rig), giữ cảnh gọn; một cảnh 30–60 s chất lượng cao mất 3–6 tuần với đội nhỏ, lâu hơn khi **nhiều cảnh / nhân vật riêng / vật lý** | [Programming Insider](https://programminginsider.com/from-idea-to-impact-using-3d-animation-in-your-startup/), [Prolific](https://prolificstudio.co/blog/ai-animation-to-create-a-3d-explainer-video/) | thực hành studio |
| 7 | three.js: chỉ giữ **scene đang dựng** trong bộ nhớ, `dispose()` geometry/material/texture trước khi nạp cảnh sau, theo dõi `renderer.info.memory`; LOD của three.js giữ mọi mức trong GPU → tự làm LOD theo cảnh; instancing cần chung material | [three.js cleanup](https://threejs.org/manual/pages/cleanup.html), [forum multi-scene](https://discourse.threejs.org/t/multiple-scenes-slow-down-renderer/90604), [forum LOD](https://discourse.threejs.org/t/when-is-it-actually-beneficial-to-use-lod-in-three-js-for-performance/87697) | tài liệu chính thức + diễn đàn |
| 8 | Thư viện CC0 dùng thương mại không ghi công: Poly Haven (HDRI, texture, model), ambientCG (vật liệu PBR), Kenney, Quaternius (không được bán lại file gốc) | [Poly Haven license](https://polyhaven.com/license), [awesome-cc0](https://www.github.com/madjin/awesome-cc0) | trang license chính chủ |

Kết luận cho kênh: **60 s là ngoại lệ, không phải mặc định** — chỉ khi chủ đề thật sự cần (cơ chế nhiều bước) và brief
chứng minh được một nhịp mới mỗi ≤ 5 s. Còn lại nhiều cảnh giải quyết bằng **ít thế giới, nhiều góc máy** (coverage), phân
hạng asset, animatic trước, và dựng từng shot riêng có dọn bộ nhớ.

## 5. Bổ sung WP-0 — Đọc sâu 4 repo + số liệu PBR + DOF (11/12/2026)

Xác minh trực tiếp qua GitHub API / `raw.githubusercontent.com`, `physicallybased.info` và mã `vendor/postprocessing/postprocessing.js` (chỉ đọc, không cài skill/plugin).

### 5.1 Bốn repo bổ sung (SHA + license + số liệu rút ra)

| Repo | ★ | License | SHA (main) | File đã đọc thật | Số liệu / kỹ thuật rút ra | Áp dụng |
|---|---|---|---|---|---|---|
| `cumalibilgic/cinematic-3d-video` | 23 | MIT | `78c664d7fb69` | `SKILL.md`, `references/contract.md`, `references/looks.md` (đủ 6 look: Neon night, Dark studio, Bright minimal, Golden hour, Deep space, Bold pop) | 6 bảng tham số đầy đủ: **Dark studio** (`bg #0b0c0f`, `env 0.8`, `bloom 0.25/0.4/1.4`, `fogExp2 0.03`, `exposure 0.9`, `fov 30`, `key 2.2`, 2 rim ấm/lạnh `40/40`); **Golden hour** (`bg #120c08`, `env 0.35`, `bloom 0.5/0.6/1.0`, `fogExp2 0.05`, `key #ffb070 2.4` đặt thấp `(6,2,3)`, rim teal `#2fb6c4 40` + cam `#ff7a3c 30`); **Deep space** (`bg #03020a`, `env 0.2`, `bloom 1.0/0.8/0.8`, `dust 2000 pts size 0.035`); **Neon night** (`bg #04050a`, `env 0.3`, `bloom 0.6/0.4/1.1`, `fogExp2 0.045`, `key 1.6`, 2 rim `60/60`); **Bright minimal** / **Bold pop** (chỉ tham khảo vì nền sáng). Hợp đồng `--check` + `--stills --sheet --qa` duyệt tờ tiếp xúc trước khi render cả video. | Luật đo được → WP-2 (`lightrigs.js`), WP-5b (`--sample`) |
| `iart-ai/webgl-animation-skills` | 86 | MIT | `e4430a8537db` | `skills/particle-system/SKILL.md`, `references/particle-recipes.md`, `skills/threejs-animation/SKILL.md` | Semi-implicit Euler (`v += a*dt`, `x += v*dt`) với `dt` cố định; **curl noise** không phân kỳ bằng sai phân hữu hạn `(dN/dy, -dN/dx)` (tính sẵn theo seed để tất định 100%); GPU `Points` + `InstancedMesh` cho hàng nghìn phần tử; bắt buộc `dispose()` geometry/material/texture khi chuyển cảnh. | Luật đo được → WP-5 (`strands`, `dust_motes`, curl field), WP-5a (`dispose()`) |
| `Vincentwei1021/video-shotcraft` | 26.5k | Apache-2.0 | `24243efc76d8` | `references/shots/camera/{basic-3d-scene,crash-zoom-punch,cursor-flyover,depth-layer-moves,graze-face-tour,space-camera-moves,tension-camera-moves}.md`, `references/shots/effects/{light-play-moves,spotlight-sweep-moves}.md`, `references/shots/opening/spotlight-hero-card.md` | Nhóm *Camera*: **exploded-view** (5 lớp lệch pha 5 f dọc trục, xoay trục đo `54°/-34°`, hợp thể có nhịp lún nhẹ + sweep ánh sáng; nhãn ở 2 cột ngoài vật để đường dẫn không cắt qua lớp khác); **graze-face-tour** (góc rất thấp sát mặt vật + DOF nông); **depth-layer-moves** (tỉ lệ tốc độ thị sai 0.35× / 0.7× / 1.4×, mờ tiền/hậu cảnh); **crash-zoom-punch** (dự bị lùi 3–4% trong 6–8 f trước khi đẩy 6 f). Nhóm *Light & Emphasis*: **sheen-sweep** (dải sáng nghiêng 115° quét 1 lần qua vật hero); **spotlight-sweep** (độ tương phản vùng tối ~0.07 vs vùng sáng 1.0, chuyển động tuyến tính `linear` để đọc như đèn pha quét thật). | Luật đo được → WP-2 (`light_sweep`), WP-3 (`explode`, `macro_slide`), WP-R (thẻ công thức Remotion, ghi nguồn Apache-2.0) |
| `SunandBean/paper2video` | 64 | MIT | `e16e5e65f548` | `README.md`, `references/mechanism-scenes.md` | Phân tích 147 video explainer three.js: cảnh cơ chế mạnh nhất có **trung vị 0 số đọc trong cảnh** (9% nói ≥ 3 số), cảnh yếu nhất có trung vị 4 số (66% nói ≥ 3 số); 4 yếu tố làm cảnh cơ chế rõ: (1) một ví dụ cụ thể trước công thức (49%), (2) một biến đổi/tương phản nhìn thấy được (44%), (3) ít thuật ngữ (41%), (4) hình khớp lời (36%). | Chỉ tham khảo → ghi vào brief WP-8 |

### 5.2 Giá trị vật liệu PBR có nguồn (`physicallybased.info`)

Mở nguồn `physicallybased.info` (cơ sở dữ liệu đo quang phổ của Anton Palmqvist) ngày 11/12/2026:
- **Điện môi (dielectric, `metalness = 0`)**:
  - Cao su lốp xe (`rubber_new` / `rubber_worn`): IOR **1.50–1.52**, albedo tuyến tính rất tối (~0.02, hex sRGB `#1c1d20`–`#282a2e`), roughness cao **0.65–0.90** (phá đều bằng normal/roughness map vi mô hạt mịn).
  - Nhựa đường (`asphalt_wet`): IOR **~1.60**, albedo tối (~0.04–0.05), roughness khô 0.75–0.90, vùng ướt `clearcoat 0.7–0.85, roughness 0.08–0.18`.
  - Nước (`water`): IOR **1.333**, `transmission 0.92–1.0`, roughness 0.02–0.06.
  - Băng (`ice`): IOR **1.310**, `transmission 0.65–0.85`, `roughness 0.10–0.28` (+ bump/vân nứt vi mô).
  - Kính (`glass`): IOR **1.50–1.52** (soda-lime/borosilicate), `transmission 0.92–1.0`, roughness 0.02–0.06.
  - Da người (`skin`): IOR **1.400**, roughness **0.35–0.58**, `sheen 0.25–0.4`.
  - Nhựa mờ (`plastic_matte`): IOR **1.49** (acrylic) / **1.54** (PVC), roughness **0.55–0.75**.
  - Giấy (`paper`): IOR **1.50**, roughness **0.85–0.95**, albedo cao (~0.80–0.88).
  - Vải (`fabric`): IOR **1.50**, roughness **0.85–0.95**, `sheen 0.6–0.9, sheenRoughness 0.7–0.85`.
- **Kim loại (conductor, `metalness = 1.0`, không dùng IOR điện môi — dùng F0/Base Color)**:
  - Crôm (`chrome`): F0 RGB `[0.654, 0.685, 0.701]` (sRGB `#d4dadf`), roughness **0.05–0.18**.
  - Thép xước (`steel_brushed`): F0 RGB `[0.669, 0.639, 0.598]` (sRGB `#d6d1ca`), roughness **0.22–0.42** kèm vân xước định hướng.

### 5.3 DOF trong three.js và phát hiện nguyên nhân lỗi ở `tire-probe-now.jpg`

- Kiểm trực tiếp `engines/three/main.js` (dòng 460–472): engine hiện có pass DOF đĩa Vogel 48 mẫu (`dofScene`), tham số `cinf` tính bằng **pixel** (bán kính vòng mờ ở vô cực), và dòng 466 có ngưỡng bỏ qua `if (cinf < .5 || c0 < .6) return`.
- Trong `qa/round28/probe/tire-probe.json`, giá trị thử là `"cinf": 0.6` → với mọi điểm có `d > focus`, `c0 = cinf * (1 - focus/d) < 0.6` nên shader thoát sớm, **không nhoè một pixel nào**. Để có DOF macro thật trên khung 1080×1920, `cinf` cần khoảng **16–40 px** (hoặc tính tự động từ công thức thấu kính mỏng theo `lens` mm + `aperture` f-stop ở WP-3).
- Đồng thời `vendor/postprocessing/postprocessing.js` (dòng 5380–5462) đã có sẵn `DepthOfFieldEffect` (tách lớp near/far bokeh, tham số `focusDistance`, `focusRange`, `bokehScale`), tuy nhiên `PPC` hiện khởi tạo `depthBuffer: false` (vì nhận ảnh đã qua `inkScene`/`dofScene` dạng texture). Giữ DOF đĩa Vogel 48 mẫu trên `rtNd` (đã có độ sâu thật cho từng pixel kể cả `InstancedMesh` từ `ndMat` dòng 223–228) và bổ sung tính `cinf` vật lý theo `lens` + `aperture` + tiền cảnh mềm ở WP-3 là đường sạch nhất, không phá golden hiện có và không tốn thêm render pass scene.
