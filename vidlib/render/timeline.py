"""Dòng thời gian dựng: thời lượng shot (khớp VO), điểm cắt (snap beat), punch-in tự động, transition an toàn."""
import math

import numpy as np

from ..common import FPS, channel


def shot_durations(sb, vo):
    """Thời lượng từng shot (giây). Có VO: mỗi câu phủ các shot của nó, co/giãn tỉ lệ cho khớp câu."""
    durs = [float(s["target_sec"]) for s in sb["shots"]]
    if not vo:
        return durs, []
    notes = []
    lines = vo["lines"]
    # điểm cắt đặt 0–3 frame TRƯỚC câu VO mới (phản ứng hình ảnh luôn đi trước lời)
    vo_cfg = channel()["vo"]
    lead = min(3, max(0, vo_cfg.get("react_lead_default", 2))) / FPS
    tail_pad = max(0.35, float(vo_cfg.get("keep_silence_ms", 140)) / 1000.0 + 0.21)
    for k, ln in enumerate(lines):
        start = 0.0 if k == 0 else max(0.0, ln["start"] - lead)
        if k + 1 < len(lines):
            end = max(0.0, lines[k + 1]["start"] - lead)
        else:
            end = max(ln["end"] + tail_pad, float(vo.get("duration") or 0.0))
        span = max(0.4, end - start)
        planned = sum(durs[i] for i in ln["shots"])
        for i in ln["shots"]:
            durs[i] = durs[i] * span / max(planned, 1e-6)
    # shot đứng TRƯỚC câu VO đầu tiên (không có lời) giữ nguyên
    pacing = channel()["pacing"]
    mx_flow = pacing["shot_max_sec"]
    mx_code = pacing.get("code_shot_max_sec", mx_flow)
    for i, d in enumerate(durs):
        s = sb["shots"][i]
        is_code = (s.get("mode_resolved") or s.get("mode")) == "code" or bool((s.get("code") or {}).get("scene"))
        mx = mx_code if is_code else mx_flow
        if d > mx + 0.6:
            notes.append(f"{s['id']}: dài {d:.1f}s sau khi khớp lời đọc (> {mx}s) — "
                         "tách câu VO hoặc thêm shot.")
    return durs, notes


def snap_to_beats(cuts, beats, max_frames):
    """Dời mỗi điểm cắt tới beat gần nhất nếu lệch ≤ max_frames."""
    if beats is None or not len(beats):
        return cuts
    tol = max_frames / FPS
    out = []
    for c in cuts:
        j = int(np.argmin(np.abs(beats - c)))
        out.append(float(beats[j]) if abs(beats[j] - c) <= tol else c)
    return out


def _onscreen_times(s, scale):
    return sorted(float(o.get("t", 0)) * scale for o in s.get("onscreen") or []
                  if o.get("kind") != "caption")


def punch_plan(s, dur, scale, idx, every=None):
    """Danh sách (t, scale) — punch-in xen kẽ để mỗi ≤ change_every giây có một thay đổi thị giác.
    every: ghi đè change_every_sec (profile 'explainer' của vòng 22: shot code tự chuyển động → punch thưa hoặc tắt)."""
    p = channel()["pacing"]
    lo, hi = p["punch_in_scale"]
    every = p["change_every_sec"] if every is None else every
    events = [0.0] + _onscreen_times(s, scale)
    punches = [float(t) * scale for t in s.get("punch_in") or []]
    events += punches
    events = sorted(set(round(t, 3) for t in events if 0 <= t < dur))
    auto = []
    if not s.get("hold"):
        bounds = events + [dur]
        for a, b in zip(bounds, bounds[1:]):
            gap = b - a
            if gap > every:
                n = int(math.ceil(gap / every)) - 1
                for k in range(1, n + 1):
                    auto.append(a + gap * k / (n + 1))
    allp = sorted(punches + auto)
    out, level = [], 1.0
    for k, t in enumerate(allp):
        level = (lo + (hi - lo) * ((k + idx) % 2)) if level == 1.0 else 1.0
        out.append((round(t, 3), round(level, 3)))
    return out, len(auto)


def guard_flashes(trans, starts):
    """Không quá max_flashes_per_sec flash trong mọi cửa sổ 1 giây (WCAG 2.3.1)."""
    mx = channel()["transitions"]["max_flashes_per_sec"]
    out, recent, dropped = [], [], []
    for tr, t in zip(trans, starts):
        if tr == "flash":
            recent = [x for x in recent if t - x < 1.0]
            if len(recent) >= mx:
                out.append("cut")
                dropped.append(t)
                continue
            recent.append(t)
        out.append(tr)
    return out, dropped


def is_seamless_loop(sb):
    """True khi outro chạy chế độ vòng lặp liền mạch (không thẻ outro tĩnh)."""
    o = (sb or {}).get("outro") or {}
    if o.get("enabled") is False:
        return bool(o.get("loop"))
    return o.get("mode") == "loop" or (o.get("mode") == "loop_frame" and flight_loops(sb))


def flight_loops(sb):
    """Cả video là một cú máy bay liền (take có `flight`): mốc cuối = mốc đầu nên hình tự khép vòng, không cần cảnh kết."""
    shots = (sb or {}).get("shots") or []
    ends = {((s.get("code") or {}).get("params") or {}).get("take") for s in shots[:1] + shots[-1:]}
    return len(ends) == 1 and bool((((sb or {}).get("takes") or {}).get(ends.pop()) or {}).get("flight"))


def build(sb, vo=None, beats=None, outro_sec=0.0):
    from ..common import duration_profile  # noqa: PLC0415
    prof = duration_profile(sb)
    durs, notes = shot_durations(sb, vo)
    starts, t = [], 0.0
    for d in durs:
        starts.append(t)
        t += d
    cuts = snap_to_beats(starts[1:] + [t], beats, channel()["audio"]["beat_snap_frames"]) if beats is not None \
        else starts[1:] + [t]
    bounds = [0.0] + cuts
    fb = [int(round(x * FPS)) for x in bounds]
    for i in range(1, len(fb)):  # mỗi shot tối thiểu 6 frame
        fb[i] = max(fb[i], fb[i - 1] + 6)
    trans = [("cut" if i == 0 else s.get("transition_in", "cut")) for i, s in enumerate(sb["shots"])]
    trans, dropped = guard_flashes(trans, [f / FPS for f in fb[:-1]])
    if dropped:
        notes.append(f"Bỏ {len(dropped)} flash để không vượt {channel()['transitions']['max_flashes_per_sec']} flash/giây.")
    seamless_loop = is_seamless_loop(sb)
    segs, autos = [], 0
    n_shots = len(sb["shots"])
    for i, s in enumerate(sb["shots"]):
        n = fb[i + 1] - fb[i]
        dur = n / FPS
        scale = dur / max(float(s["target_sec"]), 1e-6)
        code_every = prof.get("code_change_every_sec") if s.get("mode_resolved", s.get("mode")) == "code" else None
        punches, na = punch_plan(s, dur, scale, i, every=code_every)
        base = 1.0 if i % 2 == 0 else 1.04
        if (((s.get("code") or {}).get("params")) or {}).get("take"):   # vòng 25: shot thuộc một take = một cú máy liền →
            punches, na, base = [], 0, 1.0                                # không zoom số/không đổi mức zoom ở điểm nối
        elif seamless_loop and i == n_shots - 1:                          # vòng 26: shot cuối khớp zoom 1.0 shot đầu
            punches, na, base = [], 0, 1.0
        autos += na
        continuing = i > 0 and (s.get("start_frame", {}).get("seed_from") or trans[i] == "match")
        if continuing:  # shot nối liền: giữ đúng mức zoom cuối của shot trước, không nhảy khung
            prev = segs[-1]
            base = min(1.2, prev["zoom_base"] * (prev["punches"][-1][1] if prev["punches"] else 1.0))
            punches = [(t, lv) for t, lv in punches if t > 0.4]
        segs.append({"sid": s["id"], "index": i, "start_f": fb[i], "n": n, "dur": round(dur, 4), "scale": round(scale, 4),
                     "transition": trans[i], "punches": punches, "zoom_base": round(base, 4),
                     "shake": s.get("beat") in ("payoff",) and trans[i] == "flash"})
    total_f = fb[-1]
    bridge_frames = int(((sb or {}).get("outro") or {}).get("bridge_frames") or 8) if seamless_loop else 0
    if flight_loops(sb):  # máy đang bay đúng về khung đầu: cắt thẳng là liền, hoà hình hay tối dần chỉ làm lộ mối nối
        bridge_frames = 0
    if outro_sec > 0 and not seamless_loop:
        n = int(round(outro_sec * FPS))
        segs.append({"sid": "OUTRO", "index": len(segs), "start_f": total_f, "n": n, "dur": n / FPS, "scale": 1.0,
                     "transition": "whip", "punches": [], "zoom_base": 1.0, "shake": False})
        total_f += n
    return {"fps": FPS, "frames": total_f, "duration": round(total_f / FPS, 3), "segments": segs,
            "auto_punches": autos, "notes": notes, "beats_used": beats is not None,
            "seamless_loop": seamless_loop, "loop_bridge_frames": bridge_frames}
