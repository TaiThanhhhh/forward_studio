# Danh sách luật đang cài trong tools (để chủ kênh duyệt / chỉnh)

Lập ngày 19/12/2026 từ code + cấu hình hiện tại trên `main`. Cột **Chỉnh ở đâu** là nơi sửa ngưỡng/luật.
Mức: **ĐỎ** = chặn xuất bản (qa_failed, exit 12) · **LỖI** = dừng pipeline trước render (lint_failed, exit 3) · **VÀNG** = cảnh báo.

---

## 1. Cấp kênh (AGENTS.md + config/channel.json)

| Luật | Giá trị hiện tại | Chỉnh ở đâu |
|---|---|---|
| Ngôn ngữ | Nội dung khán giả: tiếng Anh · giao diện làm việc: tiếng Việt | AGENTS.md §1 |
| Độ dài mặc định | `short` 24–36 s (mục tiêu 30); `explainer` 30–45 s (mục tiêu 38); `long` 50–62 s; `deep` 65–90 s (chỉ khi `--length`) | `channel.json → duration_profiles` |
| Nhịp shot (short) | TB 3.0–4.5 s, tối đa 5.5 s/shot, code shot ≤ 6.0 s | `duration_profiles.short` |
| Nhịp shot (explainer) | TB 3.6–5.8 s, tối đa 6.5 s, hook ≤ 5.6 s | `duration_profiles.explainer` |
| Nhịp chung (`pacing`) | hook ≤ 2.2 s · đổi hình mỗi ≤ 1.8 s · shot TB 2.2–3.8 s · tối đa 4.8 s | `channel.json → pacing` |
| Camera ảo hậu kỳ | upscale ≤ 112 %, creep 0,5–1,5 %/s, kick roll ±2° | `pacing.vcam_*` |
| Phong cách | một style chữ ký, không xoay ngẫu nhiên (`styles.default`); Measured Cinema A1–A7 | `channel.json → styles`, `brand/motion_system.json` |
| Outro | `loop_frame` 1,2 s, nối về khung đầu, không thẻ "follow" | `channel.json → outro` |
| Bìa | chỉ 9:16 (`cover-9x16.jpg`), tối đa 3 từ | `channel.json → thumbnail` |
| Đầu ra lean | chỉ `final.mp4`, `cover-9x16.jpg`, `captions.srt`, `post.md` | `channel.json → output.lean` |
| Hashtag mặc định | science, experiment, physics, whathappensif, shorts | `channel.json → hashtags` |
| An toàn YouTube | upload mặc định `private`; mọi lệnh ghi có `--dry-run` + hỏi xác nhận; không sửa hàng loạt; đổi tiêu đề tối đa 1 lần sau ≥ 3 ngày công khai; 1 bình luận mồi/video, không lặp 20 bình luận gần nhất, không link, không xin like/sub | AGENTS.md §4.2, `vidlib/publish/ytupload.py` |
| An toàn TikTok (mới) | chỉ đăng `SELF_ONLY` (app chưa audit); không gửi lại video đã có `publish_id`; ~15 bài/24 h | `vidlib/publish/tiktok_api.py` |
| Cổng bắt buộc sau mỗi sửa code | ruff · unittest · smoke · visual_regression · baseline_check | AGENTS.md §4.4 |
| Video đã đăng ≤ 25/11/2026 | đóng băng, không dựng lại | memory `posted-videos-frozen` |

## 2. Kịch bản & lời đọc (linter — `vidlib/plan/linter.py`, `config/channel.json → script/vo/lint`)

| Luật | Ngưỡng | Mức |
|---|---|---|
| Tốc độ lời | **2,3 từ/giây video thành phẩm ±25 %** (`pace.program_wps`; video cũ: 3,0) | VÀNG (lời dày/thưa) |
| Độ dài câu | 7–14 từ; > 20 từ cảnh báo, tách đôi | VÀNG / info |
| Số trong lời đọc | viết bằng chữ ("one thousand") | VÀNG |
| Văn nói | dùng dạng rút gọn it's / don't | info |
| Không tả lại thứ người xem đang thấy | | VÀNG |
| Cấu trúc | hook → setup → escalate ×3 → payoff → twist → outro; thiếu `twist` cảnh báo | VÀNG |
| Hook | nghịch lý nói như sự thật, câu đầu nói xong ≤ `pace.hook_sec` = 2,5 s | info/VÀNG |
| Shot dài > tối đa | | **LỖI** |
| Mỗi shot đủ 4 block prompt, giới hạn từ (video ≤ 175 từ, cảnh 10–70 từ) | | LỖI/VÀNG |
| Giữ chân (vòng 23, `retention.py`, **chặn TRƯỚC render**) | hook ≤ 16 từ + có khoảng trống tò mò, không mở chậm ("In this video", "Today we"…); không câu độn; không xin tương tác; câu ≤ 24 từ; có câu re-hook giữa video; câu cuối ≤ 16 từ hoặc nối về mở đầu; thời lượng 20–75 s | **ĐỎ** (`retention_script`) |
| Nhịp thấy được | không quá 3,5 s không có sự kiện hình; "vách" 4,5–8 s tối đa 2 s trống | ĐỎ/VÀNG |
| Sổ dữ kiện (`facts.py`) | số liệu có claim + nguồn; số trong tiêu đề phải được nói | **ĐỎ** (`facts_ledger`) |

## 3. Luật chặn trước render — story_film (`vidlib/plan/story_lint.py`, chỉ khi cờ `story_film` bật)

| Luật | Ý nghĩa |
|---|---|
| `takeaway` | giải thích xong phải có lời khuyên/đáp án có nguồn, nằm sau shot đáp án |
| `evidence_visual` | nhắc nghiên cứu/bác sĩ/phòng lab thì shot phải có người |
| `named_actor_idle` | người/vật được gọi tên mà đứng yên |
| `in_place_locomotion` | chạy/đi/đạp mà không di chuyển trong không gian |
| `continuity` | > 3 bối cảnh "ngoài đời" trong một video |
| `story_lead` | thiếu nhân vật chính, hoặc xuất hiện < 50 % shot đời thường (VÀNG) |
| `jargon_gate` | thuật ngữ không được giải nghĩa (VÀNG) |
| **`one_line_per_shot`** (vòng 3) | mỗi shot đúng **một** câu lời đọc |
| **`shot_variety`** (vòng 3) | hai shot liền nhau không được cùng engine + bối cảnh + vật chính + khung máy (dolly 2D tính là khác) |
| **`idle_extra`** (vòng 3) | nhân vật chỉ đứng/chỉ trỏ/vẫy mà câu không nhắc tới → loại |
| **`hook_clean`** (19/12) | shot hook không có nhãn rời (VÀNG) |

Quy tắc viết cho tác giả storyboard: `prompts/blocks/story_film.md` ("STORY-FILM v3", 8 luật), `prompts/storyboard_brief.md`.

## 4. Cinema (Measured Cinema) — `vidlib/plan/cinema_lint.py` (VÀNG ở style cũ, LỖI ở `measured_cinema`)

Mã luật theo `docs/archive/ROUND25_PROMPT.md §3.1`: A1 (lầm tưởng chỉ một lần, không ở khung đầu) · A2 (không chữ rào đón) · A3 (Marey ≤ 8 bóng) · A5 (nhãn phải neo vào vật, `of`) · B3 (Time Scalpel ≤ 2 đoạn rate ≤ 0.1) · D1 (khoảng đen trống) · D2/D8 (không tiêu đề slide ở đầu khung) · D3 (rơi tuyến tính bằng khoá) · D5 (máy đứng) · L5 (ease `back` ≤ 2/cảnh) · L6 (explode ≤ 4 nhãn). Chi tiết còn lại đọc thẳng trong file (681 dòng).

## 5. Cổng QA sau render (`config/channel.json → qa.blocking` = ĐỎ chặn)

| Id | Đo gì | Ngưỡng hiện tại |
|---|---|---|
| dimensions, fps, codec, pix_fmt, color_bt709, faststart, audio_48khz, audio_tracks, corrupt_file | chuẩn file | cố định |
| loudness / true_peak | -14 LUFS, true peak ≤ -1,0 dBTP | `qa.true_peak_max` |
| freeze / duplicate_frame / black_frame | khung đứng > 0,4 s; khung đen ≥ 99,7 % điểm tối | `freeze_max_sec`, `black_pic_th` |
| video_brightness | trung bình ≥ 8/255 | cố định trong code |
| motion | cặp khung chuyển động nhanh < **4,5 %** → ĐỎ "như slide"; < 10 % VÀNG; > 25 % cặp đứng yên → ĐỎ | `qa.motion_red/yellow` |
| dead_air | > 1,5 s đứng yên | `static_share.py` |
| hook | frame 0 ≥ 15 % điểm sáng; có chuyển động frame 0→6; câu khẳng định đầu ≤ 2,5 s; chữ hook ≤ 6 từ ≥ 2 s; SFX đầu ≤ 0,5 s | `qa/checks/hook.py` |
| hook_frame_fill | khung hook trống ≤ **60 %**, chủ thể ≥ 20 % | `visual_craft.py` |
| text_on_object | chữ không được đè lên vật chính | `visual_craft.py` |
| text_spelling / text_overlap / ocr_readable | chính tả, chữ đè nhau, OCR đọc được | |
| caption_over_subject | phụ đề không đè vật chính (Netflix ≤ 20 ký tự/giây) | `checks/captions.py` |
| question_arc | câu hỏi hook được trả lời; khoảng cách micro ≤ 8 s; câu hỏi hook xong ≤ 2,5 s | `checks/question_arc.py` |
| shot_match | hình khớp lời từng shot (hook shot → ĐỎ nếu lệch) | `checks/shot_match.py` |
| **jitter** | rung chu kỳ ≤ 8 %, vẽ bước (on twos) ≤ 2 %, giật = 0; bỏ khung đầu shot và khung bay giữa ô 2D | `checks/jitter.py` (ĐỎ khi `story_film`) |
| graphic_risk | máu/vết thương/nội tạng trong thumbnail hoặc khung 0 → ĐỎ; trong thân video → VÀNG | `checks/graphic_risk.py` |
| cast | vai nhân vật khớp lời đọc | |
| retention_script | xem mục 2 | |
| seo_shorts | từ khoá/tiêu đề/mô tả/hashtag đạt điểm | `publish/seo.py` |
| rights_forbidden | âm thanh/hình không có quyền | `publish/rights.py` |
| platform_metadata | metadata nền tảng | |

VÀNG (không chặn): static_share > 10 %, beat_coverage, verb_motion (động từ mà người đứng yên), place_missing, card_share (thẻ chữ > 15 %), hybrid_grammar, cast_match, inside_missing, manifest_drift/coverage, title_spoken (≥ 60 % từ tiêu đề có trong câu đầu), accent_reveal, pathtrace_fallback, lightcheck (độ tối nền, tương phản, rim, cháy sáng), loop (khung cuối ↔ khung 0 SSIM ≥ 0,6), audio_library.

## 6. Rủi ro chính sách YouTube (`vidlib/qa/policy.py`, `docs/YOUTUBE_RISK.md`)

| Kiểm | Ngưỡng |
|---|---|
| `repeat` khung lặp giữa 10 video gần nhất | ≥ 25 % VÀNG, ≥ 40 % **ĐỎ** |
| `inner` một khuôn dùng quá nhiều trong cùng video | > 2 lần |
| `persona` lời khuyên mệnh lệnh / liều lượng / tự xưng chuyên gia (video sức khoẻ) + mô tả phải có "Educational content, not medical advice." | |
| `promise` số trong tiêu đề/thumbnail phải có trong lời đọc | |
| `shock` từ giật gân (kill, deadly, destroy, insane…) | nhắc, không chặn |
| `spam` hashtag > 15, mô tả chép từ video khác (độ giống ≥ 0,8), câu kéo tương tác | |
| `kids` chữ nhắm trẻ em | |
| Tiêu đề: không lặp quá 3 hashtag giống nhau trong 7 video gần nhất | `title_tags_*` |

## 7. Âm thanh

| Luật | Giá trị | Chỉnh ở đâu |
|---|---|---|
| Giọng | `TTS_PROVIDER=auto`; ElevenLabs trước, Edge dự phòng; atempo tự tính = target_wps / nhịp thật, kẹp 0,88–1,08 | `config/voice.json`, `channel.json → vo` |
| Nhịp | cắt lặng > 260 ms còn 140 ms; nghỉ trước payoff 520 ms; khoảng giữa câu ≥ 300 ms | `vo` |
| SFX | theo đỉnh VO: hit −5, boom −4, whoosh −10, pop −16, tick −15 dB… | `channel.json → audio.sfx_db` |
| Nhạc | −20 dB, ducking 6 dB (attack 40 ms, release 300 ms) | `audio` |
| Âm lượng | −14 LUFS, true peak −1 dBTP, 48 kHz | `audio` |
| Flash | ≤ 3 lần/giây (WCAG 2.3.1) | `channel.json → transitions` |

## 8. Chữ trên hình

| Luật | Giá trị |
|---|---|
| Vùng an toàn 9:16 | trên 270 px, dưới 384 px, trái 65 px, cột icon phải từ x=940; dải phụ đề 1150–1450 |
| Phụ đề | preset `studio_clean`, ≤ 4 từ / 26 ký tự mỗi cụm, tắt khi có chữ beat |
| Chữ hook | ≤ 6 từ, hiện ≥ 2,0 s từ frame 0 |
| Nhãn | phải bám vật (`of`), không đè lên vật chính, tiêu đề slide ở đầu khung bị cấm trong Measured Cinema |

## 9. Đăng bài (TikTok / YouTube)

| Luật | Giá trị |
|---|---|
| Caption TikTok | ≤ 2200 ký tự (UTF-16); cấm "#shorts", "subscribe", "youtube"; hashtag mặc định kết thúc bằng `#learnontiktok` |
| Lịch tiktok-kit | 19:00 +07, 1 video/ngày, tối đa 2/ngày |
| Nhãn AI TikTok | theo `rights.py` (BẮT BUỘC / nên bật / không bắt buộc) |
| Giới hạn API TikTok | ~15 bài/24 h; app chưa audit: chỉ riêng tư, tài khoản phải để riêng tư lúc đăng, tối đa 5 người dùng |

---

## 10. Đã gom: MỘT luật cho mỗi mục (vòng 19/12/2026, `docs/DECISIONS.md` D-032)

Nguyên tắc (theo cách các studio/agency viral làm việc): **mỗi video có một "hợp đồng nhịp" tính từ chính kịch bản của nó**
(`vidlib/plan/pace.py`, cấu hình ở `channel.json → pace`), không phải một bộ số chung cho cả kênh. Mọi bước (linter, QA, đăng bài)
đọc cùng một hợp đồng. Chỉ áp khi `story_film` bật; video cũ giữ số cũ nên baseline không đổi.

| # | Trước (mâu thuẫn) | Bây giờ (một luật) | Động theo video? |
|---|---|---|---|
| 1 | Tốc độ đọc 3,0 / 2,7 / 2,2 | **`pace.program_wps` = 2,3 từ/giây video thành phẩm** (đã gồm khoảng nghỉ). Nhịp nói thuần của giọng do `vo.speed_auto` tự chỉnh, không còn là "luật". Lời dày/thưa = ±25 % quanh số này | ✔ ước lượng từ/giây của chính video |
| 2 | Hook 2,2 / 2,5 / 2,5 / 5,6 s | **`pace.hook_sec` = 2,5 s: câu hook nói xong trước mốc này.** QA hook, question_arc, title_spoken, linter cùng đọc một khoá; hook shot được giữ thêm 1,5 s cho hình | — (một mốc cho kênh) |
| 3 | Ba dải độ dài shot | **Mỗi shot = một câu; trần duy nhất 6,5 s (code 7,0 s), TB 2,2–5,0 s** | ✔ shot đi theo độ dài câu |
| 4 | Mặc định 24–36 s nhưng video 38–44 s | **Hồ sơ tự chọn theo số từ ÷ 2,3:** ≤ 36 s `short` · ≤ 45 s `explainer` · còn lại `long` (`deep` chỉ khi ghi rõ `--length`) | ✔ |
| 5 | Jitter đỏ vs bay ô 2D | **Chuyển ô (spine) là chủ ý → không tính rung.** Rung/vẽ bước/giật vẫn đỏ ở thân shot | ✔ đọc `spine.L` từng job |
| 6 | Hook phải phóng to vs nhãn đè vật | **Hook = hình + lời + phụ đề, không nhãn rời** (`story_lint hook_clean`; nhãn dời sang shot sau) | ✔ |
| 7 | (Hook ≤ 16 từ vs chữ ≤ 6 từ) | **Một khái niệm:** hook là câu nói xong ≤ `hook_sec`; chữ hook chính là phụ đề cháy của câu đó | ✔ |
| 8 | Caption TikTok chưa bị kiểm xin tương tác | **Một luật xin tương tác dùng chung** cho lời đọc và caption (`retention.ENGAGE_BAIT` + `policy.BAIT`): được hỏi **một câu hỏi mở**, cấm xin like/follow/tag (`tiktok_kit.validate_project` chặn) | — |
| 9 | Kiểm Flow còn trong `qa.blocking` | **Không đổi** — các kiểm này tự bỏ qua khi video không có clip Flow nên không gây hại; để nguyên cho tới khi bỏ hẳn Flow | — |
| 10 | YouTube "synthetic = Yes" nhưng TikTok `is_aigc` = false | **Một quyết định cho mọi nền tảng:** `seo.altered_content` (chủ kênh chốt "có" ngày 02/12) cũng quyết nhãn AI TikTok (`tiktok-post` đặt `is_aigc`, kit ghi "nên bật") | — |
| 11 | Caption TikTok không có giới hạn thực hành | **≤ 5 hashtag và ≤ 300 ký tự** (dữ liệu 2026: ít hashtag + caption ngắn được xem nhiều hơn; 2.200 chỉ là trần cứng) — `tiktok_kit.validate_project` chặn | — |

Khi mở video mới, linter in một dòng **"Hợp đồng nhịp: profile … · N từ ≈ X s ở 2,3 từ/giây · hook ≤ 2,5 s · shot ≤ 6,5 s"**
— chính là mục tiêu của video đó để biên kịch/dựng bám vào, thay vì nhớ nhiều bảng số.

## 11. Cách chỉnh

- Ngưỡng số: sửa `config/channel.json` (qa / pacing / vo / script / policy / duration_profiles) — không cần sửa code.
- Mở/tắt chặn: thêm/bớt id trong `qa.blocking` (ĐỎ ↔ VÀNG).
- Luật storyboard: `vidlib/plan/story_lint.py`, `linter.py`, `cinema_lint.py`; luật viết cho AI: `prompts/blocks/story_film.md`, `prompts/storyboard_brief.md`.
- Sau mỗi thay đổi chạy đủ 5 cổng (AGENTS.md §4.4).
