"""Vòng 2 tuần 27 (story_film, S5): bản đồ hộp bao vật chính theo thời gian → phụ đề và chip nguồn chọn dải không đè vật.

Nguồn dữ liệu: `work/code/<shot>/meta.json → subject_boxes` (engine three ghi khi cờ `story_film` bật; mỗi 3 khung một hộp
px 1080×1920 của vật chính + nhân vật). Không có dữ liệu → mọi truy vấn trả dải mặc định `bottom` (hành vi cũ).

Hai dải (Shorts có nút/tiêu đề ở đáy ~ y ≥ 1560 và thanh tìm kiếm ở đỉnh ~ y ≤ 220, nên không dùng hai mép đó):
- `bottom`: phụ đề tâm y 1395, chip nguồn tâm y 1290 (chiếm 1262–1452);
- `top`:    phụ đề tâm y 330,  chip nguồn tâm y 425  (chiếm 292–455).
Chọn `bottom` nếu vật chính chiếm ≤ 4 % dải đó (trong cột chữ x 140–940), không thì dải ít bị đè hơn.
Quyết định theo cả một cụm chữ / một lần hiện chip → chữ không nhảy giữa chừng.
"""
import os

from ..common import FPS, load_json

BANDS = {
    "bottom": {"cap": 1395, "chip": 1290, "span": (1262, 1452)},
    "top": {"cap": 330, "chip": 425, "span": (292, 455)},
}
# PHẦN M6: mép trên đã có tiêu đề chương → phụ đề không bao giờ lên đó; dải duy nhất nằm dưới chân vật (≤ y 1560),
# chip nguồn đứng ngay trên tiêu đề (y 206–246), không chạm hình.
TITLE_BANDS = {"low": {"cap": 1500, "chip": 226, "span": (1455, 1545)}}
TEXT_X = (140, 940)
MARGIN = 24
FREE_SHARE = 0.04


def _overlap_share(box, span, xr=TEXT_X, margin=MARGIN):
    x0, y0, x1, y1 = box
    y0, y1 = y0 - margin, y1 + margin
    ox = max(0.0, min(x1, xr[1]) - max(x0, xr[0]))
    oy = max(0.0, min(y1, span[1]) - max(y0, span[0]))
    return (ox * oy) / float((xr[1] - xr[0]) * (span[1] - span[0]))


class SubjectMap:
    def __init__(self, segments, boxes_by_shot, fps=FPS, bands=None):
        self.fps = fps
        self.bands = bands or BANDS
        self.items = []          # (t_abs, box)
        self.chips = []          # (t_abs, box) nhãn của phim Blender: chữ không được chồng lên chữ
        for seg in segments or []:
            sid = seg.get("sid")
            bxs = boxes_by_shot.get(sid) or []
            if not bxs:
                continue
            t0 = float(seg["start_f"]) / fps
            n = int(seg.get("n") or 0)
            for b in bxs:
                f = int(b.get("f", 0))
                if n and f >= n:
                    continue
                self.items.append((t0 + f / fps, [float(v) for v in b["box"]]))
                if b.get("solid"):
                    self.chips += [(t0 + f / fps, [float(v) for v in q["box"]]) for q in b.get("labels") or []]
        self.items.sort(key=lambda x: x[0])
        self._cache = {}

    def __bool__(self):
        return bool(self.items)

    def boxes_between(self, t0, t1):
        return [b for t, b in self.items if t0 - 0.05 <= t <= t1 + 0.05]

    def scores(self, t0, t1):
        bxs = self.boxes_between(t0, t1)
        if not bxs:
            return {k: 0.0 for k in self.bands}
        out = {k: max(_overlap_share(b, v["span"]) for b in bxs) for k, v in self.bands.items()}
        for k, v in self.bands.items():
            if any(_overlap_share(b, v["span"], margin=0) > 0 for t, b in self.chips if t0 - 0.05 <= t <= t1 + 0.05):
                out[k] += 1.0
        return out

    def band(self, t0, t1):
        key = (round(t0, 2), round(t1, 2))
        if key in self._cache:
            return self._cache[key]
        sc = self.scores(t0, t1)
        first = next(iter(self.bands))
        name = first if sc[first] <= FREE_SHARE else min(sc, key=lambda k: (sc[k], k != first))
        self._cache[key] = name
        return name

    def overlap_share(self, t0, t1, band):
        sc = self.scores(t0, t1)
        return sc.get(band, 0.0)

    def covered_share(self, t0, t1, band, limit):
        """Tỉ lệ khung trong [t0, t1] mà vật chính che dải quá `limit` (vật lướt qua vài khung không tính cả cụm)."""
        bxs = self.boxes_between(t0, t1)
        span = self.bands[band]["span"]
        return sum(_overlap_share(b, span) > limit for b in bxs) / len(bxs) if bxs else 0.0


def title_on_top(sb):
    """Storyboard có tiêu đề chương chữ trần ở mép trên (story_hud chapter/title, hoặc cờ chapter_title của look)."""
    h = (sb or {}).get("story_hud") or {}
    style = h.get("style")
    return h.get("kind") == "chapter" and (style == "title" or bool(style == "pill" and sb.get("chapter_title")))


def load(proj, segments, sb=None):
    """SubjectMap từ meta.json của các shot code (rỗng nếu không shot nào có `subject_boxes`)."""
    from . import codeshot  # noqa: PLC0415
    boxes = {}
    for seg in segments or []:
        sid = seg.get("sid")
        if not sid or sid == "OUTRO":
            continue
        m = load_json(os.path.join(codeshot.code_dir(proj, sid), "meta.json"), {}) or {}
        if m.get("subject_boxes"):
            boxes[sid] = m["subject_boxes"]
    return SubjectMap(segments, boxes, bands=TITLE_BANDS if title_on_top(sb) else None)
