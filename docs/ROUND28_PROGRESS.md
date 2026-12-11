# Vòng 28 — Nhật ký tiến độ (`ROUND28_PROGRESS.md`)

> Nhánh: `round-28-keyframe-grade` (tách từ `round-27-quality-7-5`, HEAD gốc `348625f`).
> Nguyên tắc: cập nhật sau mỗi WP để bất kỳ phiên nào cũng có thể nối tiếp ngay.

## Trạng thái tổng quan

| WP | Nội dung | Trạng thái | Kiểm tra (ruff / unittest / smoke) | Commit |
|---|---|---|---|---|
| **WP-0** | Nghiên cứu bổ sung + bản đồ khoảng trống `docs/ROUND28_GAP.md` + nhánh mới | ✅ Xong (11/12/2026) | `ruff`: 0 lỗi · `unittest`: 511 OK (7 skip) · `smoke`: exit 0 (5/5 ca chạy trọn pipeline dry-run) | xem git log |
| **WP-1** | Thư viện vật liệu PBR (`config/materials3d.json`, ≥ 12) + `engines/three/hero.js` (≥ 8 hero 3 mức chi tiết) + vòng look-dev | ⬜ Chờ duyệt kế hoạch | — | — |
| **WP-2** | `engines/three/lightrigs.js` (5 preset + `light_sweep`) + `vidlib/lightcheck.py` | ⬜ Chưa | — | — |
| **WP-3** | Ngữ pháp ống kính (`lens`, `focus_pull`, `move`, `explode`, sửa DOF `cinf`), `cinema_lint`, sửa `spine.py` (vòng 27 #3) | ⬜ Chưa | — | — |
| **DỪNG 1** | Dựng lại `qa/round28/probe/tire-probe-after.jpg` đặt cạnh `tire-probe-now.jpg` và `reference-ad.jpg` — chờ chủ kênh duyệt | ⏸ Bắt buộc | — | — |
| **WP-4** | `vidlib/wordsync.py` (`at.word`), đo lệch Edge↔whisper ≤ 40 ms, `weight_split` chữ trong cảnh | ⬜ Chưa | — | — |
| **WP-5** | Hạt cận cảnh (`strands`, `dust_motes`, `air_jet`, `debris`, `drip`, curl noise), Rapier instanced ≤ 200, recipe `vent/escape` | ⬜ Chưa | — | — |
| **WP-R** | Engine thứ năm Remotion (`engines/remotion/`, `adapter.py`, `kinetic_words`, `lift3d`, ≥ 3 thẻ công thức Apache-2.0, `rights/ledger.json`) | ⬜ Chưa | — | — |
| **WP-5a** | Video 55–60 s (profile `long`, ≤ 3 thế giới, phân hạng A/B/C, stage `animatic`, `dispose()`, đồng nhất ánh sáng/ống kính) | ⬜ Chưa | — | — |
| **WP-5b** | Style `motion` block, `--sample` (hook có tiếng + tờ tiếp xúc 3×4), `scripts/contact_sheet.py` | ⬜ Chưa | — | — |
| **WP-6** | Backlog vòng 27 (#1, #2, #4, #5, #6, #7) | ⬜ Chưa | — | — |
| **DỪNG 2** | Một video 30 s hoàn chỉnh có giọng Edge + chữ khớp từng từ — chờ chủ kênh duyệt | ⏸ Bắt buộc | — | — |
| **WP-7** | Benchmark A/B (`bench-tire-hairs`, bài 2 băng trơn, bài 3 55–60 s) + `qa/round28/ab.mp4` + chấm mù (đóng vai `harsh-viewer`) | ⬜ Chưa | — | — |
| **WP-8** | Cập nhật SKILL, brief, CLAUDE.md, HUONG_DAN, CHANGELOG (4.8.0), DECISIONS, STYLE_AUDIT, ARCHITECTURE, `docs/ROUND28_REPORT.md` | ⬜ Chưa | — | — |

---

## Ghi chú từng WP

### WP-0 (11/12/2026)
- Đã đọc đủ tài liệu bắt buộc (`docs/ROUND28_GEMINI_PROMPT.md`, `CLAUDE.md`, `docs/research/ROUND28_OPEN_SOURCE.md`, `docs/DECISIONS.md` D-028-0, 2 ảnh `reference-ad.jpg` & `tire-probe-now.jpg`, cùng các module 3D/timing/text/QA/lint cốt lõi).
- Đã tạo nhánh `round-28-keyframe-grade` từ `round-27-quality-7-5` (`348625f`), giữ nguyên không đụng `ideas/body-myths-everyday-physics-surprises-and-how/`.
- Đã đọc trực tiếp qua GitHub API / `raw.githubusercontent.com` 4 repo bổ sung (ghi SHA + license vào `docs/research/ROUND28_OPEN_SOURCE.md` mục 5 và `docs/STYLE_AUDIT.md` mục 8):
  - `cumalibilgic/cinematic-3d-video` (MIT, `78c664d7fb69`) — đủ 6 look + contract.
  - `iart-ai/webgl-animation-skills` (MIT, `e4430a8537db`) — `particle-system` (curl noise) + `threejs-animation` (`dispose()`).
  - `Vincentwei1021/video-shotcraft` (Apache-2.0, `24243efc76d8`) — nhóm Camera (`exploded-view`, `graze-face-tour`, `depth-layer-moves`, `crash-zoom-punch`, …) và Light & Emphasis (`sheen-sweep`, `spotlight-sweep`, `spotlight-hero-card`).
  - `SunandBean/paper2video` (MIT, `e16e5e65f548`) — `mechanism-scenes.md`.
- Đã mở nguồn `physicallybased.info` lấy bảng IOR/metalness/F0/roughness cho 12 vật liệu PBR.
- **Phát hiện kỹ thuật quan trọng từ mã nguồn:** trong `engines/three/main.js:463–466`, pass DOF đĩa Vogel 48 mẫu tính `cinf` theo **pixel** và early-return khi `c0 < 0.6`. File thử `qa/round28/probe/tire-probe.json` đặt `cinf: 0.6` nên `c0` luôn < 0.6 → **0 pixel bị nhoè**. WP-3 sẽ quy đổi vật lý `lens` (mm) + `aperture` (f-stop) sang `cinf` pixel để macro DOF hoạt động thật.
- Đã viết `docs/ROUND28_GAP.md` (12 dòng khoảng trống kèm `file:dòng`, luật nghiên cứu và phụ lục nguồn).
- Baseline: `python -m ruff check .` = 0 lỗi · `python -m unittest discover -s tests -t .` = 511/511 OK (7 skip) · `python scripts/smoke.py` = exit 0 (5/5 ca dry-run hoàn tất dựng `flowday`, `board`, `three`, `manim`, `html`). Môi trường máy: Python 3.13.5, Node v22.16.0.
