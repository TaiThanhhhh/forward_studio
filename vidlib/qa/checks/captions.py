"""Kiểm QA Mục 5.3 — chuẩn phụ đề (Netflix ≤ 20 ký tự/giây) và không đè vật chính."""
from ..types import Check

MAX_CPS = 20.0


def check_caption_cps(chunks, max_cps=MAX_CPS):
    """Mỗi cụm phụ đề có tốc độ đọc (số ký tự / thời gian hiện) <= max_cps (20 ký tự/giây)."""
    bad = []
    worst = 0.0
    for ch in chunks or []:
        words = ch.get("words") or []
        txt = " ".join(str(w.get("w") or "").strip() for w in words).strip()
        if not txt:
            continue
        dur = max(0.05, float(ch.get("end", 0.0)) - float(ch.get("start", 0.0)))
        cps = len(txt) / dur
        worst = max(worst, cps)
        if cps > max_cps + 1e-6:
            bad.append(f"'{txt}' ({cps:.1f} cps)")
    ok = len(bad) == 0
    return Check(
        id="caption_cps",
        label_vi="tốc độ đọc phụ đề (≤ 20 ký tự/giây)",
        severity="green" if ok else "red",
        value=f"đạt (tối đa {worst:.1f} cps)" if ok else f"{len(bad)} cụm vượt {max_cps:g} cps: {'; '.join(bad[:3])}",
        limit=f"≤ {max_cps:g} cps",
        ok=ok,
    )


def _iou_overlap(box_a, box_b):
    ax0, ay0, ax1, ay1 = box_a
    bx0, by0, bx1, by1 = box_b
    ix0, iy0 = max(ax0, bx0), max(ay0, by0)
    ix1, iy1 = min(ax1, bx1), min(ay1, by1)
    return max(0.0, ix1 - ix0) * max(0.0, iy1 - iy0)


def check_caption_overlap(caption_boxes, object_boxes, safe_band=(1150, 1520)):
    """Kiểm tra phụ đề nằm trong vùng an toàn `safe_band` (y0, y1) và không đè hộp vật chính."""
    y_min, y_max = safe_band
    bad = []
    for cb in caption_boxes or []:
        x0, y0, x1, y1 = cb["box"]
        if y0 < y_min - 2 or y1 > y_max + 2:
            bad.append(f"ngoài vùng an toàn y=[{int(y0)},{int(y1)}]")
            continue
        area = max(1.0, (x1 - x0) * (y1 - y0))
        for ob in object_boxes or []:
            if ob.get("frame") is not None and cb.get("frame") is not None and ob["frame"] != cb["frame"]:
                continue
            ov = _iou_overlap(cb["box"], ob["box"])
            if ov / area > 0.12:
                bad.append(f"đè vật {ob.get('id', '?')} ({ov / area * 100:.0f}%)")
                break
    ok = len(bad) == 0
    return Check(
        id="caption_overlap",
        label_vi="phụ đề đè vật chính / ngoài vùng an toàn",
        severity="green" if ok else "red",
        value="đạt" if ok else f"{len(bad)} vi phạm: {'; '.join(bad[:3])}",
        limit=f"y trong [{y_min}, {y_max}], không đè vật",
        ok=ok,
    )
