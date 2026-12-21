"""Kiểm QA Mục 5.2 — 5 luật đo hook trong 2 giây đầu trên final.mp4, VO và SFX."""
import cv2
import numpy as np

from ...core.common import hook_sec
from ..types import Check


def _read_frame(mp4_path, idx):
    cap = cv2.VideoCapture(mp4_path)
    try:
        cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
        ok, frame = cap.read()
        return frame if ok else None
    finally:
        cap.release()


def check_hook(mp4_path, csb, vo=None, sfx_cues=None, motion_thr=9.0):
    """Trả về 5 Check đo hook 2 giây đầu:
    1. hook_frame0_luma: frame 0 có >= 15% điểm ảnh luma > 20% (51/255)
    2. hook_motion: chênh lệch trung bình frame 0 ↔ frame 6 vượt ngưỡng chuyển động
    3. hook_claim_timing: câu khẳng định đầu tiên kết thúc <= 2.5s
    4. hook_text_2s: có chữ hook <= 6 từ hiện >= 2.0s từ frame 0
    5. hook_first_sfx: cue SFX đầu tiên <= 0.5s
    """
    out = []

    f0 = _read_frame(mp4_path, 0) if mp4_path else None
    f6 = _read_frame(mp4_path, 6) if mp4_path else None

    if f0 is not None:
        g0 = cv2.cvtColor(f0, cv2.COLOR_BGR2GRAY)
        bright_ratio = float(np.mean(g0 > 51))
        ok0 = bright_ratio >= 0.15
        out.append(Check(
            id="hook_frame0_luma",
            label_vi="hook frame 0 đủ sáng (≥ 15% điểm ảnh luma > 20%)",
            severity="green" if ok0 else "red",
            value=f"{bright_ratio * 100:.1f}%",
            limit="≥ 15%",
            ok=ok0,
        ))
    else:
        out.append(Check(
            id="hook_frame0_luma",
            label_vi="hook frame 0 đủ sáng (≥ 15% điểm ảnh luma > 20%)",
            severity="yellow",
            value="không đọc được frame 0",
            limit="≥ 15%",
            ok=None,
        ))

    if f0 is not None and f6 is not None:
        g0 = cv2.cvtColor(f0, cv2.COLOR_BGR2GRAY).astype(np.float32)
        g6 = cv2.cvtColor(f6, cv2.COLOR_BGR2GRAY).astype(np.float32)
        diff = float(np.mean(np.abs(g6 - g0)))
        ok_m = diff >= float(motion_thr) * 0.25
        out.append(Check(
            id="hook_motion",
            label_vi="hook chuyển động ngay (frame 0 ↔ 6)",
            severity="green" if ok_m else "red",
            value=f"Δ={diff:.2f}",
            limit=f"≥ {motion_thr * 0.25:.2f}",
            ok=ok_m,
        ))
    else:
        out.append(Check(
            id="hook_motion",
            label_vi="hook chuyển động ngay (frame 0 ↔ 6)",
            severity="yellow",
            value="thiếu frame 0/6",
            limit=f"≥ {motion_thr * 0.25:.2f}",
            ok=None,
        ))

    # 3. Câu khẳng định đầu kết thúc <= 2.5s
    first_end = None
    lines = (vo or {}).get("lines") or []
    if lines:
        words = lines[0].get("words") or []
        if words:
            first_end = float(words[-1].get("end", 0.0))
        elif lines[0].get("end") is not None:
            first_end = float(lines[0]["end"])
    if first_end is not None:
        ok_t = first_end <= hook_sec() + 1e-6
        out.append(Check(
            id="hook_claim_timing",
            label_vi=f"hook câu khẳng định đầu ≤ {hook_sec():g}s",
            severity="green" if ok_t else "red",
            value=f"{first_end:.2f}s",
            limit=f"≤ {hook_sec():g}s",
            ok=ok_t,
        ))
    else:
        out.append(Check(
            id="hook_claim_timing",
            label_vi=f"hook câu khẳng định đầu ≤ {hook_sec():g}s",
            severity="yellow",
            value="không có mốc từ VO",
            limit=f"≤ {hook_sec():g}s",
            ok=None,
        ))

    # 4. Chữ hook <= 6 từ hiện >= 2.0s từ frame 0
    shot0 = ((csb or {}).get("shots") or [{}])[0]
    tfx = shot0.get("text_fx") or []
    if isinstance(tfx, dict):
        tfx = [tfx]
    hook_ok = False
    hook_desc = "không có text_fx hook"
    for ev in tfx:
        txt = str(ev.get("text") or "").strip()
        n_words = len(txt.split())
        t0 = float(ev.get("at", ev.get("start", 0.0)) or 0.0)
        dur = float(ev.get("dur", ev.get("duration", 2.0)) or 0.0)
        if txt and n_words <= 6 and t0 <= 0.25 and dur >= 2.0:
            hook_ok = True
            hook_desc = f"'{txt}' ({n_words} từ, {dur:.1f}s)"
            break
        elif txt:
            hook_desc = f"'{txt}' ({n_words} từ, t0={t0:.2f}s, dur={dur:.1f}s)"
    out.append(Check(
        id="hook_text_2s",
        label_vi="hook có chữ ≤ 6 từ hiện ≥ 2.0s từ frame 0",
        severity="green" if hook_ok else "red",
        value=hook_desc,
        limit="≤ 6 từ, t0 ≤ 0.25s, dur ≥ 2.0s",
        ok=hook_ok,
    ))

    # 5. Cue SFX đầu tiên <= 0.5s
    cues = list(sfx_cues or [])
    first_sfx = min((float(c.get("t", c.get("at", 99.0))) for c in cues), default=None)
    if first_sfx is not None:
        ok_s = first_sfx <= 0.5
        out.append(Check(
            id="hook_first_sfx",
            label_vi="hook có cue SFX đầu tiên ≤ 0.5s",
            severity="green" if ok_s else "red",
            value=f"{first_sfx:.2f}s",
            limit="≤ 0.5s",
            ok=ok_s,
        ))
    else:
        out.append(Check(
            id="hook_first_sfx",
            label_vi="hook có cue SFX đầu tiên ≤ 0.5s",
            severity="red",
            value="không có cue SFX",
            limit="≤ 0.5s",
            ok=False,
        ))

    return out
