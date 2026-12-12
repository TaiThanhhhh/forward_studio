"""Kiểm QA Mục 5.10 — kiểm khớp bố cục vòng lặp (frame cuối ↔ frame 0 SSIM >= 0.6)."""
import cv2

from ... import visreg
from ..types import Check


def check_loop_match(mp4_path, loop_enabled=True, min_ssim=0.6):
    if not loop_enabled:
        return Check(
            id="loop_match",
            label_vi="khớp vòng lặp (frame cuối ↔ frame 0)",
            severity="green",
            value="tắt loop",
            limit=f"SSIM ≥ {min_ssim}",
            ok=True,
        )
    cap = cv2.VideoCapture(mp4_path)
    try:
        total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
        if total < 2:
            return Check(
                id="loop_match",
                label_vi="khớp vòng lặp (frame cuối ↔ frame 0)",
                severity="yellow",
                value="video quá ngắn",
                limit=f"SSIM ≥ {min_ssim}",
                ok=None,
            )
        cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
        ok0, f0 = cap.read()
        cap.set(cv2.CAP_PROP_POS_FRAMES, total - 1)
        ok1, f1 = cap.read()
    finally:
        cap.release()
    if not ok0 or not ok1:
        return Check(
            id="loop_match",
            label_vi="khớp vòng lặp (frame cuối ↔ frame 0)",
            severity="yellow",
            value="không đọc được frame đầu/cuối",
            limit=f"SSIM ≥ {min_ssim}",
            ok=None,
        )
    a = cv2.resize(f0, visreg.SIZE, interpolation=cv2.INTER_AREA)
    b = cv2.resize(f1, visreg.SIZE, interpolation=cv2.INTER_AREA)
    s = visreg.ssim(a, b)
    ok = s >= min_ssim
    return Check(
        id="loop_match",
        label_vi="khớp vòng lặp (frame cuối ↔ frame 0)",
        severity="green" if ok else "yellow",
        value=f"SSIM {s:.3f}",
        limit=f"≥ {min_ssim}",
        ok=ok,
    )
