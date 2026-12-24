"""Khung trống: không nhân vật, không vật, không chữ — chỉ còn nền chuyển màu mượt (vd. cảnh kết dựng hỏng thế giới).

`black_frame` chỉ bắt khung đen và `freeze` bỏ qua cảnh kết, nên một nền xám trống trôi qua cả hai. Đo mức chi tiết
(chênh sáng giữa các điểm ảnh cạnh nhau) 4 lần mỗi giây; trống liền từ nửa giây trở lên là lỗi chặn."""

import subprocess

import numpy as np

from ..types import Check

FPS, W, H = 4, 108, 192
MIN_DETAIL = 1.2  # khung có cảnh: ≥ 1,5; nền trống có quầng: 0,7–0,8
MIN_RUN = 2  # số mẫu liền nhau (0,5 giây) — nháy mờ khi chuyển cảnh thì ngắn hơn


def detail(gray):
    """Chênh sáng trung bình giữa điểm ảnh cạnh nhau của từng khung [n, h, w]."""
    a = np.asarray(gray, np.float32)
    return np.abs(np.diff(a, axis=1)).mean((1, 2)) + np.abs(np.diff(a, axis=2)).mean((1, 2))


def runs(values, limit=MIN_DETAIL, least=MIN_RUN):
    """[(khung đầu, số khung)] các đoạn liền nhau có giá trị dưới `limit`."""
    out, start = [], None
    for i, low in enumerate([*(v < limit for v in values), False]):
        if low and start is None:
            start = i
        elif not low and start is not None:
            if i - start >= least:
                out.append((start, i - start))
            start = None
    return out


def check_empty_frames(video):
    r = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", video, "-vf", f"fps={FPS},scale={W}:{H}:flags=area,format=gray"]
        + ["-f", "rawvideo", "-"],
        capture_output=True, check=False,
    )
    gray = np.frombuffer(r.stdout, np.uint8)
    gray = gray[: len(gray) // (W * H) * W * H].reshape(-1, H, W)
    bad = runs(detail(gray)) if len(gray) else []
    state = "đạt" if len(gray) else "không đọc được"
    return Check(
        id="empty_frame",
        label_vi="khung trống (empty_frame)",
        severity="red" if bad else "green",
        value="; ".join(f"{a / FPS:.1f}s dài {n / FPS:.1f}s" for a, n in bad[:4]) if bad else state,
        limit="không có đoạn nền trống ≥ 0,5 giây",
        ok=not bad if len(gray) else None,
    )
