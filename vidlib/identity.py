"""Nhận diện kênh (`config/channel.json → identity`): định vị, giọng điệu, khán giả, tỉ lệ chủ đề lõi/phụ, series.

Là brief sáng tạo mà MỌI quyết định sản xuất tham chiếu: khối `block()` được chèn vào brief ý tưởng và brief storyboard;
`ideas.best` cân vai trò search/viral + chủ đề lõi theo `search_share` / `core_share`; `post.md` ghi series → playlist.
Series có công thức tiêu đề nhưng KHÔNG ép vào tiêu đề (từ khoá tìm kiếm luôn đứng đầu; tiêu đề khuôn giống hệt nhau giữa
các video là tín hiệu "nội dung lặp" — docs/YOUTUBE_RISK.md); series sống ở playlist + bình luận ghim.
"""
from .common import channel


def cfg():
    return channel().get("identity") or {}


def series_list():
    return [s for s in cfg().get("series") or [] if isinstance(s, dict) and s.get("id")]


def series(sid):
    return next((s for s in series_list() if s["id"] == sid), None)


def core_universes():
    return str(cfg().get("core_universes") or "")


def core_share():
    return float(cfg().get("core_share", 0.75))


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
    cu = core_universes()
    if cu:
        lines.append(f"- Topic mix: universes {', '.join(cu)} are the core (≥ {round(core_share() * 100)}% of videos); "
                     f"{c.get('secondary', 'others are occasional')}")
    ss = series_list()
    if ss:
        lines.append("- Recurring series (pick the one that fits, or none; set it in `series`):")
        lines += [f"  - `{s['id']}` **{s.get('name', s['id'])}** — {s.get('premise', '')} "
                  f"Title pattern (optional, keyword still first): {s.get('title_formula', '—')}" for s in ss]
    return "\n".join(lines)
