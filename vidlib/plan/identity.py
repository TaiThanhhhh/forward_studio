"""Nhận diện kênh (`config/channel.json → identity`): định vị, giọng điệu, khán giả, tỉ lệ chủ đề lõi/phụ, series.

Là brief sáng tạo mà MỌI quyết định sản xuất tham chiếu: khối `block()` được chèn vào brief ý tưởng và brief storyboard;
`ideas.best` cân vai trò search/viral + nhóm chủ đề theo `search_share` / `mix`; `post.md` ghi series → playlist.
Series có công thức tiêu đề nhưng KHÔNG ép vào tiêu đề (từ khoá tìm kiếm luôn đứng đầu; tiêu đề khuôn giống hệt nhau giữa
các video là tín hiệu "nội dung lặp" — docs/YOUTUBE_RISK.md); series sống ở playlist + bình luận ghim.
"""
from ..common import channel


def cfg():
    return channel().get("identity") or {}


def series_list():
    return [s for s in cfg().get("series") or [] if isinstance(s, dict) and s.get("id")]


def series(sid):
    return next((s for s in series_list() if s["id"] == sid), None)


def mix():
    """Nhóm universe → tỉ lệ mục tiêu, vd {"E": 0.4, "CD": 0.3, "AB": 0.3}. Cấu hình cũ (core_universes + core_share)
    → {lõi: share, phần còn lại: 1 − share}."""
    c = cfg()
    if isinstance(c.get("mix"), dict) and c["mix"]:
        return {str(k): float(v) for k, v in c["mix"].items()}
    core = str(c.get("core_universes") or "")
    if not core:
        return {}
    rest = "".join(u for u in str(channel().get("universe") or "") if u not in core)
    share = float(c.get("core_share", 0.75))
    return {core: share, **({rest: round(1 - share, 3)} if rest else {})}


def lane(universe):
    """Nhóm của một universe trong mix (None nếu không thuộc nhóm nào)."""
    return next((k for k in mix() if universe and universe in k), None)


def search_share():
    return float(cfg().get("search_share", 0.4))


def block():
    """Khối tiếng Anh cho brief (rỗng nếu chưa khai báo identity)."""
    c = cfg()
    if not c.get("positioning"):
        return ""
    lines = ["**CHANNEL IDENTITY (every decision references this):**",
             f"- Positioning: {c['positioning']}",
             f"- Voice: {', '.join(c.get('tone') or [])}. Avoid: {c.get('avoid_tone', '')}",
             f"- Core viewer: {c.get('viewer', '')}"]
    m = mix()
    if m:
        lines.append("- Topic mix (share of videos): " + ", ".join(f"universes {'/'.join(k)} ≈ {round(v * 100)}%"
                                                                for k, v in m.items()))
    lines.append("- Length: about 30 seconds (24–36 s) for a viral idea; up to 45 s only when a search-role idea needs "
                 "the mechanism walked through. Shorter wins on this channel (30–33 s videos lead; 45–54 s trail).")
    ss = series_list()
    if ss:
        lines.append("- Recurring series (pick the one that fits, or none; set it in `series`):")
        lines += [f"  - `{s['id']}` **{s.get('name', s['id'])}** — {s.get('premise', '')} "
                  f"Title pattern (optional, keyword still first): {s.get('title_formula', '—')}" for s in ss]
    return "\n".join(lines)
