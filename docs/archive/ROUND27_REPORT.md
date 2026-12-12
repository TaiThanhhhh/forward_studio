# Vòng 27 — Báo cáo (11/12/2026)

Mục tiêu chủ kênh: video "từ 8 điểm trở lên" (`harsh-viewer`), học cách các kênh Shorts viral làm, rồi lên lịch 7 video
tuần 20–26/12. Master prompt: `docs/ROUND27_MASTER_PROMPT.md` · nghiên cứu: `docs/RESEARCH_VIRAL_SHORTS.md`.

## 1. Kết quả thật: chưa video nào đạt 8.0

Điểm overall /10 của `harsh-viewer` (hook / vách 5–7 s / đáng tin). Báo cáo đầy đủ: `qa/round26/review/<slug>-rN.md`
(thư mục `qa/` không commit).

| Ngày | Video | Vòng cuối | Điểm | Đã sửa sau vòng cuối |
|---|---|---|---|---|
| 20/12 | Earth drop (38 phút) | r3 | **6.5** | — |
| 21/12 | Wagon-wheel | r3 | **6.2** (6/7/7) | Chiều quay đúng mũi tên (r2 bắt lỗi dấu rpm), nhãn "frozen" chỉ hiện đúng lúc bánh đứng, "This video takes thirty snapshots" |
| 22/12 | Crunches / belly fat | r1 | **4.6** (3/4/7) | "stronger abs" → "more endurance" (nghiên cứu đo sức bền), rào "in a small study", bỏ bìa "0 lost" |
| 23/12 | Ice slippery | r1 | **3.8** (4/4/6) | "Near freezing" cho lớp nước bề mặt, bỏ tạ (đã bị bác) khỏi cảnh "several at once", bìa "ICE: NOT YOUR WEIGHT" |
| 24/12 | Muscle → fat | r1 | **4.6** (3/4/7) | "from heavy overload" (nghiên cứu chuột, không phải tập), sợi cơ teo thì mỏng đi chứ không dài ra, nhân hiện ra trên hình |
| 25/12 | Recorded voice | r1 | **4.5** (3/4/5) | X-quang sáng đầu thay vì cột sống, hai bàn tay bịt tai ở cảnh "plug your ears", "much closer to what others hear" |
| 26/12 | 24 vs 60 fps | r1 | **4.6** (4/4/6) | "Games aim for sixty", "without added blur, a game frame is a frozen instant" (nhiều game có motion blur giả lập) |

Mọi video: QA 0 đỏ, `policy` 0 lỗi, dữ kiện có nguồn đã mở trang. Video chỉ sửa sau r1 (5/7) chưa được chấm lại: điểm thật có
thể nhích lên ở mục "đáng tin", nhưng hook / hình vẫn là phần kéo điểm xuống.

## 2. Vì sao còn xa 8.0 — cùng một gốc ở mọi video

1. **Hình phẳng, nhân vật đứng thở.** Rig 2D không có động tác đúng chủ đề (gập bụng, trượt băng, bịt tai, nói) → hook
   0–1 s là người đứng yên. Reviewer lướt ở giây 1.5–2.
2. **Cảnh "slide":** vòng tròn/thanh/cột thay cho vật nhận ra được (lưới phân tử, sợi cơ, biểu đồ tần số không trục).
3. **Cú bay spine giữa ô có `camera.z` khác nhau** lộ nửa nhân vật / khoảng đen đúng vách 5–7 s.
4. **Giọng Edge ~3.1 từ/giây**, ít nghỉ; reviewer muốn 2.5–2.8.

Sửa ở storyboard không vượt được các giới hạn này → chuyển thành việc tool vòng 28 (mục 4).

## 3. Thay đổi tool vòng 27

Xem `docs/CHANGELOG.md` 4.7.0 và `docs/DECISIONS.md` D-027-1…5. Tóm tắt: cổng "đoạn chết", bìa phải có từ chủ đề, một
hashtag + `#Shorts`, nhãn an toàn dưới HUD trên spine, nền ô spine mờ dần, actor `ground`, `spin_loop` tăng tốc
(`rpm_to`/`ramp`, `rpm > 0` = chiều kim đồng hồ), `spine: false`, chip nguồn ưu tiên nguồn gốc, chấm thương hiệu tắt.

## 4. Việc tool vòng 28 (để chạm 8.0)

| Ưu tiên | Việc | Gặp ở |
|---|---|---|
| 1 | Rig 2D: động tác `crunch`, `leg_ext`, `plug_ears`, `talk` (miệng), `skate/slip`; organ `skull`/`inner_ear`; xray giữ sắc da | crunches, voice, ice, muscle |
| 2 | Lint chặn hook khi nhân vật chỉ đứng/thở mà lời có động từ vận động | 4/7 video |
| 3 | `spine.py`: không bay xuyên actor tiền cảnh, ẩn nhãn `fixed` trước khi bay, nền liền giữa ô; QA đo chữ bị cắt mép | ice, voice |
| 4 | `spin_loop` nhận `hold_at` / keyframe rpm; nhãn `at: "alias_zero"` tự canh | wheel |
| 5 | Trần tốc độ lời 2.8 từ/giây + nghỉ 0.3 s trước twist cho Edge | mọi video |
| 6 | `ground` vẽ kéo tới mép dưới (bỏ 40% khung trống) | ice, crunches |
| 7 | motiongate: vàng khi < 10% khung chuyển động nhanh | muscle |

## 5. Bìa Shorts

Không gửi bìa tuỳ chỉnh (D-027-1): bìa tuỳ chỉnh cho Shorts chỉ dành cho kênh trong YPP. Tool vẫn sinh
`out/cover-9x16.jpg` để đặt tay khi đủ điều kiện.
