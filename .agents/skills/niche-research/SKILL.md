---
name: niche-research
description: Tìm và chấm điểm chủ đề khoa học niche ít người biết nhưng kiểm chứng được (PHẦN N, cờ niche_finder). Dùng khi chạy studio.py ideas --niche hoặc sửa vidlib/plan/niche.py.
---

# niche-research — Tìm kịch bản niche ít người biết, có nguồn gốc

Mục tiêu: tìm chủ đề đúng chất kênh (lật một niềm tin phổ biến, dựng hình rõ được trên màn hình tắt tiếng) còn ít video nói tới nhưng có đủ nguồn kiểm chứng hạng A/B.

## Nguồn dữ liệu được phép
- Chỉ dùng **API chính thức hoặc dữ liệu mở**, tôn trọng `robots.txt` và giới hạn tốc độ:
  - Wikipedia / Wikidata API (bài ít lượt xem nhưng có trích dẫn tốt)
  - Europe PMC / PubMed (tóm tắt nghiên cứu)
  - arXiv, Smithsonian Open Access API, NASA
- **CẤM** cào trang YouTube hay TikTok. Chỉ dùng YouTube Data API `search` chế độ **chỉ đọc** để đo độ phủ (`obscurity`), luôn in rõ số đơn vị quota dự kiến.

## Chấm điểm & lọc
- Chấm đa trục: `obscurity` (ít video YouTube = điểm cao; nếu vai trò `search` vẫn phải có cụm thật qua `keywords.py`), `surprise` (độ mạnh của `wrong_guess`), `showability` (chạy thử resolver B6 dry-run, đếm tỉ lệ rơi giấy cắt), `verifiability` (`facts.tier`), `fit` (khớp `universes` + `identity.mix`), `risk` (lời khuyên y khoa / đồ hoạ F4).
- Loại ứng viên nguồn yếu (hạng D), chủ đề `disputed` không rào đón được, hoặc trùng chủ đề 20 video gần nhất.

## Ràng buộc đầu ra
- Mỗi ứng viên phải có: `wrong_guess`, cơ chế thật, `why_few_know`, `coverage`, và **≥ 2 nguồn mạnh** ghi vào sổ `facts.py`.
- Kịch bản niche thiếu `claims` hoặc `sources` → lint `facts` báo **ĐỎ**.
- Chạy qua: `python studio.py ideas "<chủ đề>" --niche` (tỉ lệ cân bằng `identity.niche_share`, mặc định `0.3`).
