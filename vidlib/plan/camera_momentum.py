"""PHẦN G3 — Quán tính máy quay 3D qua điểm cắt (`camera_momentum`):
- Khi hai shot liền nhau cùng nơi chốn hoặc là match cut (không phải hard cut có chủ đích, `zoom_through`, hay đổi nơi chốn),
  tính vận tốc máy quay (vị trí + hướng nhìn) ở cuối shot A → truyền sang đầu shot B, giảm dần bằng lò xo giảm chấn tới hạn
  (critically damped spring) trong 8–14 frame rồi chuyển mượt sang `camera.move` của shot B.
- Kẹp biên độ tối đa `max_offset_m` để vật chính không rời vùng an toàn (`frame_fill` và `cut_jump` không tăng).
"""

import math
import os

from ..common import ROOT, load_json

EXCLUDED_TRANSITIONS = {"zoom_through", "tape_stop", "flash", "glitch"}
MATCH_TRANSITIONS = {"match", "morph_cut", "iris_match", "whip_match"}


def enabled(sb=None, ms=None):
    if isinstance(sb, dict) and "camera_momentum" in sb:
        return bool(sb.get("camera_momentum"))
    if ms is None:
        ms = load_json(os.path.join(ROOT, "brand", "motion_system.json"), {}) or {}
    return bool((ms or {}).get("camera_momentum", False))


def _end_camera_velocity(shot, fps=30):
    """Ước lượng vận tốc vị trí (m/s) và hướng nhìn (m/s) ở cuối shot từ camera keys hoặc camera.move."""
    P = ((shot.get("code") or {}).get("params") or {})
    cam = P.get("camera")
    dur = max(0.5, float(shot.get("duration") or shot.get("dur") or 2.5))

    if isinstance(cam, list) and len(cam) >= 2:
        k0, k1 = cam[-2], cam[-1]
        if isinstance(k0, dict) and isinstance(k1, dict):
            p0, p1 = k0.get("pos"), k1.get("pos")
            l0, l1 = k0.get("look"), k1.get("look")
            dt = max(1.0 / fps, float(k1.get("u", 1.0) - k0.get("u", 0.0)) * dur)
            if isinstance(p0, (list, tuple)) and isinstance(p1, (list, tuple)) and len(p0) >= 3 and len(p1) >= 3:
                vp = [(float(p1[i]) - float(p0[i])) / dt for i in range(3)]
                vl = ([(float(l1[i]) - float(l0[i])) / dt for i in range(3)]
                      if isinstance(l0, (list, tuple)) and isinstance(l1, (list, tuple)) and len(l0) >= 3 and len(l1) >= 3
                      else [0.0, 0.0, 0.0])
                return vp, vl

    if isinstance(cam, dict):
        mv = str(cam.get("move") or "").lower()
        if mv == "push_in":
            return [0.0, 0.0, -0.35], [0.0, 0.0, 0.0]
        if mv == "pull_out":
            return [0.0, 0.0, 0.35], [0.0, 0.0, 0.0]
        if mv == "orbit_slow":
            return [0.22, 0.0, 0.0], [0.0, 0.0, 0.0]
        if mv == "crane_down":
            return [0.0, -0.25, 0.0], [0.0, -0.10, 0.0]
        if mv == "macro_slide":
            return [0.18, 0.0, 0.0], [0.12, 0.0, 0.0]
    return [0.0, 0.0, 0.0], [0.0, 0.0, 0.0]


def eval_critically_damped_carry(v0_vec, frame_idx, *, carry_frames=10, fps=30, max_offset_m=0.35):
    """Tính độ dời và vận tốc tức thời của lò xo giảm chấn tới hạn tại frame `frame_idx` (0..carry_frames):
      x(t) = v0 * t * exp(-omega * t)
      v(t) = v0 * (1 - omega * t) * exp(-omega * t)
    Tại t=0: x(0)=0 (không nhảy vị trí qua điểm cắt → cut_jump không tăng) và v(0)=v0 (liền vận tốc không khựng!).
    """
    n = max(8, min(14, int(carry_frames)))
    if frame_idx < 0 or frame_idx > n:
        return [0.0, 0.0, 0.0], [0.0, 0.0, 0.0]
    t = float(frame_idx) / max(1.0, float(fps))
    dur = float(n) / max(1.0, float(fps))
    # omega chọn sao cho tại t=dur độ dời đã tắt gần hết (exp(-4.5) ≈ 0.011)
    omega = 4.5 / max(1e-4, dur)
    decay = math.exp(-omega * t)
    # Cửa sổ tắt êm về 0 đúng ở frame cuối n
    env = 1.0 if frame_idx < n else 0.0
    dx = [float(v) * t * decay * env for v in v0_vec]
    mag = math.sqrt(sum(c * c for c in dx))
    if mag > max_offset_m and mag > 1e-9:
        sc = max_offset_m / mag
        dx = [c * sc for c in dx]
    vel = [float(v) * (1.0 - omega * t) * decay * env for v in v0_vec]
    return dx, vel


def apply_camera_momentum(sb, fps=30, carry_frames=10, max_offset_m=0.35):
    """Áp quán tính máy quay 3D cho các cặp shot đủ điều kiện trong storyboard."""
    if not isinstance(sb, dict):
        return sb
    shots = [s for s in (sb.get("shots") or []) if isinstance(s, dict)]
    n_frames = max(8, min(14, int(carry_frames)))
    for i in range(1, len(shots)):
        a, b = shots[i - 1], shots[i]
        if ((a.get("code") or {}).get("engine") or "three") != "three":
            continue
        if ((b.get("code") or {}).get("engine") or "three") != "three":
            continue
        tr = str(b.get("transition_in") or "cut").lower()
        if tr in EXCLUDED_TRANSITIONS or b.get("hard_cut"):
            continue
        loc_a = a.get("location") or ((a.get("code") or {}).get("params") or {}).get("set")
        loc_b = b.get("location") or ((b.get("code") or {}).get("params") or {}).get("set")
        same_loc = bool(loc_a and loc_b and loc_a == loc_b)
        is_match = tr in MATCH_TRANSITIONS or bool(b.get("match_cut_of"))
        if not (same_loc or is_match):
            continue
        vp, vl = _end_camera_velocity(a, fps=fps)
        speed = math.sqrt(sum(c * c for c in vp) + sum(c * c for c in vl))
        if speed < 1e-4:
            continue
        P = b.setdefault("code", {}).setdefault("params", {})
        P["camera_carry"] = {
            "v_pos": [round(c, 4) for c in vp],
            "v_look": [round(c, 4) for c in vl],
            "frames": n_frames,
            "max_offset_m": float(max_offset_m),
            "from_shot": a.get("id", f"C{i:02d}"),
        }
    return sb
