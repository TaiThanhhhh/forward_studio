"""PHẦN C7 — Đo tỉ lệ khung đứng yên (`static_share`, VÀNG khi > 0.10) và quãng dead_air (> 1.5 s, dùng chung cho D4).

Lấy mẫu 4 khung/giây ở cỡ 36×64 (W×H), loại bỏ dải phụ đề (Zone C), đo tỉ lệ cặp khung liên tiếp
có sai khác trung bình ≤ 1/255 (≤ 1.0 trên thang 0..255).
"""

import cv2
import numpy as np

from ..types import Check

SAMPLE_W = 36
SAMPLE_H = 64
SUBTITLE_Y0_FRAC = 0.66
SUBTITLE_Y1_FRAC = 0.82


def _prep_small_gray(frame_bgr_or_rgb):
    arr = np.asarray(frame_bgr_or_rgb)
    if arr.ndim == 3 and arr.shape[2] >= 3:
        arr = arr[:, :, :3].mean(axis=2)
    arr = arr.astype(np.float32)
    small = cv2.resize(arr, (SAMPLE_W, SAMPLE_H), interpolation=cv2.INTER_AREA)
    # Bỏ dải phụ đề (Zone C) để chữ nhấp nháy không che mất cảnh đứng yên
    r0 = int(round(SAMPLE_H * SUBTITLE_Y0_FRAC))
    r1 = int(round(SAMPLE_H * SUBTITLE_Y1_FRAC))
    keep = np.concatenate([small[:r0, :], small[r1:, :]], axis=0)
    return keep


def sample_video_frames(video_path, sample_fps=4.0):
    """Đọc các khung lấy mẫu ở `sample_fps` (mặc định 4 khung/giây) từ file video."""
    cap = cv2.VideoCapture(str(video_path))
    if not cap.isOpened():
        return []
    src_fps = float(cap.get(cv2.CAP_PROP_FPS) or 30.0)
    step = max(1, int(round(src_fps / max(0.5, float(sample_fps)))))
    frames = []
    idx = 0
    try:
        while True:
            ok, fr = cap.read()
            if not ok:
                break
            if idx % step == 0:
                frames.append(fr)
            idx += 1
    finally:
        cap.release()
    return frames


def measure_frames(frames, sample_fps=4.0, diff_thresh=1.0, dead_air_sec=1.5):
    """Đo `static_share` và `dead_air_share` (quãng đứng yên > `dead_air_sec`) trên danh sách khung hình."""
    if not frames or len(frames) < 2:
        return {
            "pairs": 0,
            "static_pairs": 0,
            "static_share": 0.0,
            "dead_air_spans": [],
            "dead_air_sec": 0.0,
            "dead_air_share": 0.0,
        }
    prepped = [_prep_small_gray(f) for f in frames]
    diffs = []
    is_static = []
    for i in range(len(prepped) - 1):
        d = float(np.mean(np.abs(prepped[i + 1] - prepped[i])))
        diffs.append(d)
        is_static.append(d <= float(diff_thresh) + 1e-6)

    n_pairs = len(is_static)
    n_static = sum(is_static)
    share = n_static / max(1, n_pairs)

    # Tìm các quãng liên tiếp đứng yên > dead_air_sec (dùng chung cho D4 dead_air)
    dt = 1.0 / max(0.5, float(sample_fps))
    spans = []
    run_start = None
    for i, st in enumerate(is_static):
        if st and run_start is None:
            run_start = i
        elif not st and run_start is not None:
            dur = (i - run_start) * dt
            if dur > dead_air_sec:
                spans.append((round(run_start * dt, 2), round(i * dt, 2), round(dur, 2)))
            run_start = None
    if run_start is not None:
        dur = (n_pairs - run_start) * dt
        if dur > dead_air_sec:
            spans.append((round(run_start * dt, 2), round(n_pairs * dt, 2), round(dur, 2)))

    total_sec = n_pairs * dt
    dead_sec = sum(sp[2] for sp in spans)
    return {
        "pairs": n_pairs,
        "static_pairs": n_static,
        "static_share": round(share, 4),
        "mean_diff": round(float(np.mean(diffs)), 3) if diffs else 0.0,
        "dead_air_spans": spans,
        "dead_air_sec": round(dead_sec, 2),
        "dead_air_share": round(dead_sec / max(0.1, total_sec), 4),
    }


def measure_video(video_path, sample_fps=4.0, diff_thresh=1.0, dead_air_sec=1.5):
    frames = sample_video_frames(video_path, sample_fps=sample_fps)
    return measure_frames(frames, sample_fps=sample_fps, diff_thresh=diff_thresh, dead_air_sec=dead_air_sec)


def check_static_share(video_or_frames, max_share=0.10, sample_fps=4.0):
    """QA C7: id `static_share`, VÀNG khi tỉ lệ cặp khung đứng yên > 0.10."""
    m = (
        measure_video(video_or_frames, sample_fps=sample_fps)
        if isinstance(video_or_frames, (str, bytes))
        else measure_frames(video_or_frames, sample_fps=sample_fps)
    )
    share = float(m.get("static_share") or 0.0)
    ok = share <= max_share + 1e-9
    return Check(
        id="static_share",
        label_vi="tỉ lệ khung đứng yên (static_share)",
        severity="green" if ok else "yellow",
        value=f"{share * 100:.1f}% ({m['static_pairs']}/{m['pairs']} cặp)",
        limit=f"≤ {max_share * 100:.0f}%",
        ok=ok,
        detail=f"mean_diff={m.get('mean_diff', 0):.2f} dead_air={m.get('dead_air_sec', 0):.2f}s",
    )
