"""Story HUD clock interpolation & PHẦN C4 chapter pill helpers."""

import os

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

from ..common import ASSETS_DIR, ROOT, load_json
from lib import motion as _M


def _chapter_pill_enabled(sb=None):
    if isinstance(sb, dict) and sb.get("chapter_pill") is not None:
        return bool(sb.get("chapter_pill"))
    ms = load_json(os.path.join(ROOT, "brand", "motion_system.json"), {}) or {}
    return bool(ms.get("chapter_pill", False))


def resolve_chapter_step(sb, hud, shot_id):
    """Chọn nhãn chương đang hiệu lực cho `shot_id` từ `hud['steps']` và trạng thái đã tới answer_shot chưa."""
    steps = [st for st in (hud or {}).get("steps") or [] if isinstance(st, dict) and st.get("text")]
    shots = [s.get("id") for s in (sb or {}).get("shots") or [] if isinstance(s, dict) and s.get("id")]
    idx_map = {sid: i for i, sid in enumerate(shots)}
    cur_idx = idx_map.get(shot_id, 0)

    active_text = str((hud or {}).get("text") or "").strip()
    changed_here = False
    best_idx = -1
    for st in steps:
        st_sid = str(st.get("shot") or "").strip()
        st_idx = idx_map.get(st_sid, -1)
        if st_idx != -1 and st_idx <= cur_idx and st_idx >= best_idx:
            best_idx = st_idx
            active_text = str(st["text"]).strip()
            changed_here = (st_idx == cur_idx)

    ans_shot = str(((sb or {}).get("question_arc") or {}).get("answer_shot") or "").strip()
    ans_idx = idx_map.get(ans_shot, -1) if ans_shot else -1
    is_answer = bool(ans_idx != -1 and cur_idx >= ans_idx)
    here = (sb or {}).get("shots") or []
    if any(isinstance(s, dict) and s.get("id") == shot_id and s.get("story_hud") is False for s in here):
        active_text = ""  # cảnh cận tắt tiêu đề: không vẽ nên cũng không tính là đè hình
    return {
        "text": active_text.upper(),
        "changed": changed_here,
        "is_answer": is_answer,
        "border_color": "#F2A33A" if is_answer else "#9FB4FF",
    }


def draw_chapter_pill_rgba(frame_rgba, text, frame_in_step=6, is_answer=False, layout_grid=None):
    """Vẽ nhãn chương kiểu pill (PHẦN C4) trong Zone A (y 260–310):
    nền #000000 alpha 0.72, viền 2px #9FB4FF (đổi #F2A33A từ answer_shot), biểu tượng '?' tròn bên trái,
    chữ in hoa Inter-Bold 2–4 từ, trượt-mờ 6 frame bằng lib/motion."""
    lbl = " ".join(str(text or "").strip().upper().split()[:4])
    if not lbl:
        return frame_rgba
    w, h = frame_rgba.size
    scale = h / 1920.0
    t = max(0.0, min(1.0, float(frame_in_step) / 6.0))
    e = _M.ease_out(t) if hasattr(_M, "ease_out") else (1.0 - (1.0 - t) ** 3)
    alpha_mul = max(0.0, min(1.0, e))
    dy = int(round((1.0 - e) * -14 * scale))

    zone_y0, zone_y1 = 260, 310
    if isinstance(layout_grid, dict) and isinstance(layout_grid.get("chapter_pill"), (list, tuple)):
        zone_y0, zone_y1 = layout_grid["chapter_pill"][:2]
    cy = int(round(((zone_y0 + zone_y1) * 0.5) * scale)) + dy
    pill_h = max(32, int(round((zone_y1 - zone_y0) * scale)))

    font_path = os.path.join(ASSETS_DIR, "fonts", "Inter-Bold.otf")
    if not os.path.exists(font_path):
        font_path = os.path.join(ASSETS_DIR, "fonts", "BeVietnamPro-Bold.ttf")
    fsize = max(14, int(round(24 * scale)))
    try:
        font = ImageFont.truetype(font_path, fsize) if os.path.exists(font_path) else ImageFont.load_default()
    except OSError:
        font = ImageFont.load_default()

    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dr = ImageDraw.Draw(overlay)
    tb = dr.textbbox((0, 0), lbl, font=font)
    tw, th = tb[2] - tb[0], tb[3] - tb[1]
    icon_r = max(10, int(round(pill_h * 0.32)))
    pad_x = int(round(18 * scale))
    gap = int(round(12 * scale))
    pill_w = min(int(w * 0.86), pad_x * 2 + icon_r * 2 + gap + tw)
    x0 = (w - pill_w) // 2
    y0 = cy - pill_h // 2
    x1 = x0 + pill_w
    y1 = y0 + pill_h
    rad = pill_h // 2

    border_rgb = (242, 163, 58) if is_answer else (159, 180, 255)
    bg_a = int(round(255 * 0.72 * alpha_mul))
    fg_a = int(round(255 * alpha_mul))
    bw = max(1, int(round(2 * scale)))

    dr.rounded_rectangle([x0, y0, x1, y1], radius=rad, fill=(0, 0, 0, bg_a),
                         outline=(*border_rgb, fg_a), width=bw)
    # Biểu tượng "?" tròn bên trái
    icx = x0 + pad_x + icon_r
    icy = (y0 + y1) // 2
    dr.ellipse([icx - icon_r, icy - icon_r, icx + icon_r, icy + icon_r],
               fill=(*border_rgb, fg_a))
    qb = dr.textbbox((0, 0), "?", font=font)
    dr.text((icx - (qb[2] - qb[0]) // 2 - qb[0], icy - (qb[3] - qb[1]) // 2 - qb[1]),
            "?", font=font, fill=(0, 0, 0, fg_a))
    tx = icx + icon_r + gap
    ty = icy - th // 2 - tb[1]
    dr.text((tx, ty), lbl, font=font, fill=(242, 244, 248, fg_a))
    return Image.alpha_composite(frame_rgba.convert("RGBA"), overlay)

def has_backdrop(sb):
    """Video có phông cảnh thật (`takes.*.env` hoặc `scenes`): nền có thể sáng (mây, trời) nên chữ trắng cần quầng tối."""
    from ..plan.takes import places  # noqa: PLC0415

    takes = (sb or {}).get("takes") if isinstance(sb, dict) else None
    return isinstance(takes, dict) and any(places(t) for t in takes.values())


def glow_under(overlay, box, scale=1.0, strength=0.8):
    """Quầng tối mềm ôm sát nét chữ đã vẽ trong `box` của lớp phủ RGBA (sửa tại chỗ): dễ đọc trên nền sáng."""
    r = max(2, int(round(15 * scale)))
    x0, y0, x1, y1 = (int(v) for v in box)
    x0, y0, x1, y1 = max(0, x0 - 3 * r), max(0, y0 - 3 * r), min(overlay.width, x1 + 3 * r), min(overlay.height, y1 + 3 * r)
    if x1 <= x0 or y1 <= y0:
        return
    ink = overlay.crop((x0, y0, x1, y1))
    alpha = ink.getchannel("A")
    near, far = (alpha.filter(ImageFilter.GaussianBlur(q)) for q in (r * 0.35, r))
    halo = ImageChops.lighter(near.point(lambda v: min(255, int(v * 1.5))), far.point(lambda v: min(255, int(v * 2.2))))
    under = Image.new("RGBA", ink.size, (8, 10, 16, 0))
    under.putalpha(halo.point(lambda v: int(v * strength)))
    under.alpha_composite(ink)
    overlay.paste(under, (x0, y0))


def draw_chapter_title_rgba(frame_rgba, text, frame_in_step=6, layout_grid=None, glow=False):
    """PHẦN M6 — tiêu đề chương kiểu tối giản: chữ hoa đậm màu trắng ở mép trên, không nền (`glow`: thêm quầng tối)."""
    lbl = " ".join(str(text or "").strip().upper().split()[:5])
    if not lbl:
        return frame_rgba
    w, h = frame_rgba.size
    scale = h / 1920.0
    e = _M.ease_out(max(0.0, min(1.0, float(frame_in_step) / 8.0)))
    zone = (layout_grid or {}).get("chapter_title") if isinstance(layout_grid, dict) else None
    cy = int(round((sum(zone[:2]) / 2 if zone else 300) * scale)) - int(round((1.0 - e) * 16 * scale))
    path = os.path.join(ASSETS_DIR, "fonts", "Inter-Bold.otf")
    size = int(round(62 * scale))
    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dr = ImageDraw.Draw(overlay)
    while True:
        font = ImageFont.truetype(path, size) if os.path.exists(path) else ImageFont.load_default()
        tb = dr.textbbox((0, 0), lbl, font=font)
        if tb[2] - tb[0] <= w * 0.82 or size <= 20 or not os.path.exists(path):
            break
        size -= 2
    x, y = (w - (tb[2] - tb[0])) // 2 - tb[0], cy - (tb[3] - tb[1]) // 2 - tb[1]
    a = int(round(255 * e))
    for dy, al in ((2, 0.45), (6, 0.25)):
        dr.text((x, y + int(dy * scale)), lbl, font=font, fill=(0, 0, 0, int(a * al)))
    dr.text((x, y), lbl, font=font, fill=(242, 241, 236, a))
    if glow:
        glow_under(overlay, dr.textbbox((x, y), lbl, font=font), scale)
    return Image.alpha_composite(frame_rgba.convert("RGBA"), overlay)


def _parse_hud_clock(val):
    """Đọc mốc đồng hồ ('MM:SS', 'HH:MM:SS' hoặc số giây) → (seconds, show_hours, is_clock_str) hoặc None."""
    if isinstance(val, (int, float)) and not isinstance(val, bool):
        return float(val), False, False
    if not isinstance(val, str):
        return None
    s = val.strip()
    if ":" in s:
        parts = s.split(":")
        try:
            nums = [float(p) for p in parts]
        except ValueError:
            return None
        if len(nums) == 2:
            return nums[0] * 60.0 + nums[1], False, True
        if len(nums) == 3:
            return nums[0] * 3600.0 + nums[1] * 60.0 + nums[2], True, True
        return None
    try:
        return float(s), False, False
    except ValueError:
        return None


def _fmt_hud_clock(sec, show_hours=False):
    tot = max(0, int(round(sec)))
    h = tot // 3600
    m = (tot % 3600) // 60
    s = tot % 60
    if show_hours or h > 0:
        return f"{h:02d}:{m:02d}:{s:02d}"
    return f"{m:02d}:{s:02d}"


def _hud_decimals(a, b, given=None):
    if given is not None and not isinstance(given, bool):
        try:
            return max(0, min(3, int(given)))
        except (TypeError, ValueError):
            pass

    def _d(v):
        s = str(v)
        return min(2, len(s.split(".")[1])) if "." in s else 0

    return max(_d(a), _d(b))


def interpolate_story_hud(sb, tl, shot, seg):
    """Tính `story_hud` nội suy tuyến tính trên trục nội dung [0..content_end] cho một shot code.
    Trả về None nếu là outro, shot tắt `"story_hud": false`, hoặc cả storyboard lẫn shot đều không khai story_hud."""
    if seg is None or seg.get("sid") == "OUTRO" or not shot or shot.get("beat") == "outro":
        return None
    if shot.get("story_hud") is False:
        return None
    top_hud = sb.get("story_hud") if isinstance((sb or {}).get("story_hud"), dict) else None
    shot_hud = shot.get("story_hud") if isinstance(shot.get("story_hud"), dict) else None
    if not top_hud and not shot_hud:
        return None
    content_segs = [s for s in (tl or {}).get("segments", []) if s.get("sid") != "OUTRO"]
    content_end = max((int(s.get("start_f", 0)) + int(s.get("n", 0)) for s in content_segs), default=1)
    content_end = max(1, content_end)
    p0 = max(0.0, min(1.0, int(seg.get("start_f", 0)) / content_end))
    p1 = max(p0, min(1.0, (int(seg.get("start_f", 0)) + int(seg.get("n", 0))) / content_end))

    out = dict(top_hud or {})
    if shot_hud:
        out.update(shot_hud)
    if str(out.get("kind") or "").lower() == "chapter" and str(out.get("style") or "").lower() == "pill":
        if not _chapter_pill_enabled(sb):
            return None
        info = resolve_chapter_step(sb, out, shot.get("id"))
        out.update({
            "text": info["text"],
            "changed": info["changed"],
            "is_answer": info["is_answer"],
            "border_color": info["border_color"],
            "transition_frames": 6,
            "zone_y": [260, 310],
        })
        return out
    has_shot_range = bool(shot_hud and ("from" in shot_hud or "to" in shot_hud))
    has_shot_prog = bool(shot_hud and ("progress_from" in shot_hud or "progress_to" in shot_hud))

    base_p0 = float((top_hud or {}).get("progress_from", 0.0))
    base_p1 = float((top_hud or {}).get("progress_to", 1.0))
    if not has_shot_prog:
        out["progress_from"] = round(base_p0 + (base_p1 - base_p0) * p0, 4)
        out["progress_to"] = round(base_p0 + (base_p1 - base_p0) * p1, 4)

    if not has_shot_range and top_hud and ("from" in top_hud or "to" in top_hud):
        kind = str(out.get("kind") or "meter").lower()
        raw_a = top_hud.get("from", top_hud.get("to"))
        raw_b = top_hud.get("to", top_hud.get("from"))
        if kind == "clock":
            pa, pb = _parse_hud_clock(raw_a), _parse_hud_clock(raw_b)
            if pa and pb:
                va, hrs_a, str_a = pa
                vb, hrs_b, str_b = pb
                v0 = va + (vb - va) * p0
                v1 = va + (vb - va) * p1
                if str_a or str_b:
                    out["from"] = _fmt_hud_clock(v0, hrs_a or hrs_b)
                    out["to"] = _fmt_hud_clock(v1, hrs_a or hrs_b)
                else:
                    out["from"] = round(v0, 2)
                    out["to"] = round(v1, 2)
        else:
            try:
                va, vb = float(raw_a), float(raw_b)
            except (TypeError, ValueError):
                pass
            else:
                dec = _hud_decimals(raw_a, raw_b, out.get("decimals"))
                if "decimals" not in out:
                    out["decimals"] = dec
                out["from"] = round(va + (vb - va) * p0, max(dec, 2))
                out["to"] = round(va + (vb - va) * p1, max(dec, 2))
    return out


class ChapterPillLayer:
    """PHẦN C4 — vẽ pill chương trong bước ghép cuối (compose) cho shot KHÔNG phải html (3D three, clip, ảnh…).
    Shot html đã tự vẽ pill trong engines/html/core.js (job.story_hud) nên bỏ qua để không vẽ hai lần.
    Trượt-mờ 6 frame ở shot mà nhãn đổi; các shot sau giữ nhãn đứng yên."""

    def __init__(self, sb, tl, fps=30, layout_grid=None):
        self.sb = sb if isinstance(sb, dict) else {}
        hud = self.sb.get("story_hud") if isinstance(self.sb.get("story_hud"), dict) else {}
        self.hud = hud
        style = str(hud.get("style") or "").lower()
        self.title = style == "title" or (style == "pill" and bool(self.sb.get("chapter_title")))   # M6
        self.on = bool(
            str(hud.get("kind") or "").lower() == "chapter"
            and style in ("pill", "title")
            and (self.title or _chapter_pill_enabled(self.sb))
        )
        self.fps = float(fps or 30)
        self.glow = has_backdrop(self.sb)
        self.layout_grid = layout_grid
        self.starts = {s.get("sid"): int(s.get("start_f", 0)) for s in (tl or {}).get("segments", [])}

    @staticmethod
    def _is_html(shot):
        code = (shot or {}).get("code") if isinstance((shot or {}).get("code"), dict) else {}
        return str(code.get("engine") or "").lower() == "html"

    def draw(self, img, t_abs, shot=None):
        if not self.on or not isinstance(shot, dict) or shot.get("story_hud") is False or self._is_html(shot):
            return img
        if shot.get("beat") == "outro" or shot.get("id") == "OUTRO":
            return img
        info = resolve_chapter_step(self.sb, self.hud, shot.get("id"))
        if not info.get("text"):
            return img
        fa = int(round(float(t_abs) * self.fps))
        fin = fa - self.starts.get(shot.get("id"), fa) if info.get("changed") else 6
        if self.title:
            out = draw_chapter_title_rgba(img, info["text"], frame_in_step=fin if info.get("changed") else 8,
                                          layout_grid=self.layout_grid, glow=self.glow)
            return out.convert(img.mode) if out.mode != img.mode else out
        out = draw_chapter_pill_rgba(img, info["text"], frame_in_step=fin, is_answer=info["is_answer"],
                                     layout_grid=self.layout_grid)
        return out.convert(img.mode) if out.mode != img.mode else out


class OverlayChain:
    """Ghép nhiều lớp phủ cuối (pill chương → phụ đề) thành một đối tượng có cùng giao diện `draw(img, t_abs, shot)`."""

    def __init__(self, layers):
        self.layers = [ly for ly in layers if ly is not None]

    def draw(self, img, t_abs, shot=None):
        for ly in self.layers:
            img = ly.draw(img, t_abs, shot=shot)
        return img

    def __getattr__(self, name):          # thuộc tính của lớp phụ đề (vd last_draw_info) cho QA cũ
        if name == "layers" or name.startswith("__"):     # lúc pickle.load chưa có `layers` → tránh gọi lại chính mình
            raise AttributeError(name)
        for ly in self.layers:
            if hasattr(ly, name):
                return getattr(ly, name)
        raise AttributeError(name)


def with_chapter_pill(captions, sb, tl, fps=None):
    """Trả về lớp phủ cuối: phụ đề + pill chương (chỉ khi cờ chapter_pill bật và story_hud kind=chapter style=pill)."""
    from ..core import common as _common  # noqa: PLC0415 — FPS theo định dạng hiện hành

    pill = ChapterPillLayer(sb, tl, fps=fps or _common.FPS)
    if not pill.on:
        return captions
    return OverlayChain([pill, captions])
