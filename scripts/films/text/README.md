# Lời của phim Blender: mỗi phim một file `<key>.json`

Nguồn sự thật của lời đọc, nguồn dẫn, tiêu đề. `scripts/films/build.py` ghép file này vào storyboard cũ thành `projects/<slug>-3d/`.

```jsonc
{
  "key": "hammer", "old_slug": "why-a-hammer-and-feather-fall-together", "length": "long",      // long = 70–85 s, short = 45–55 s (chủ kênh chốt 26/12/2026)
  "long_reason": "…",                                   // phim trên 45 s: vì sao đề tài cần chừng đó (tiếng Việt)
  "topic": "…", "titles": ["…", "…", "…"],              // tiêu đề 0 là tiêu đề đăng; tiếng Anh, đúng sự thật
  "description": "…", "pinned_comment": "…",            // tiếng Anh; không link, không xin like/sub
  "question_arc": {"question": "…", "wrong_guess": "…", "answer_shot": "C07", "answer_keywords": ["…"], "micro": [{"shot": "C04", "question": "…"}]},
  "thumbnails": [{"text": "≤ 4 WORDS", "shot": "C05", "why": "…"}, …3 cái],
  "sources": [{"id": "S1", "title": "…", "publisher": "…", "year": 2020, "url": "https://…", "kind": "journal"}],
  "claims": [{"id": "CL1", "text": "…", "value": 12, "unit": "%", "source": "S1", "status": "established", "tier": "A"}],
  "shots": [{
    "id": "C01", "beat": "hook", "story_beat": "hook",   // beat lấy từ storyboard cũ: hook setup evidence escalate rehook mechanism answer takeaway loop
    "vo": "…", "claims": ["CL1"], "anchor_word": "…",
    "chip": {"text": "120 MPH", "word": "twenty"},       // nhãn số trên hình, ≤ 18 ký tự, hiện từ chữ `word`; null nếu không cần
    "place": "moon",                                     // nơi quay, tên ngắn, dùng lại được
    "picture": "…"                                       // người xem thấy gì theo từng cụm từ: ai làm gì, vật gì chuyển động ra sao, 1–3 góc máy (kể cả chui vào trong)
  }]
}
```
