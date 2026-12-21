"""PHẦN D7 — Luật chọn chuyển cảnh theo câu và kiểm QA VÀNG `cut_jump` (lệch vị trí vật chính ≤ 15% cùng nơi chốn)."""

import copy
import os
import re

from ..common import ROOT, load_json
from ..qa.types import Check

PIVOT_START_RE = re.compile(r"^\s*(?:\[[^\]]+\]\s*)?(but|yet|instead)\b", re.I)
ART_CFG_PATH = os.path.join(ROOT, "config", "art_direction.json")


def _is_inside_shot(sh):
    params = ((sh.get("code") or {}).get("params") or {})
    if params.get("inside_view") or params.get("cutaway") or str(params.get("shell") or "").lower() == "inside_body":
        return True
    return any(isinstance(pr, dict) and pr.get("type") == "body" for pr in (params.get("props") or []))


def _primary_prop_pos(sh):
    """Ước lượng toạ độ (x, y) của vật chính trong shot để đo nhảy vị trí qua cắt cảnh."""
    params = ((sh.get("code") or {}).get("params") or {})
    for pr in params.get("props") or []:
        if not isinstance(pr, dict):
            continue
        if pr.get("frame") is False:
            continue
        pt = str(pr.get("type") or "").lower()
        if pt in ("lightlabel", "ruler", "arc", "band", "sign", "text", "glow", "fx", "vector"):
            continue
        at = pr.get("at")
        if isinstance(at, (list, tuple)) and len(at) >= 2:
            return float(at[0]), float(at[1])
        keys = pr.get("keys") or []
        if keys and isinstance(keys[0], dict) and isinstance(keys[0].get("at"), (list, tuple)):
            return float(keys[0]["at"][0]), float(keys[0]["at"][1])
    return None


def guard_flashes(shots, max_flashes_per_sec=3, min_light_leak_gap_sec=10.0):
    """PHẦN G2 — Bảo vệ an toàn nhấp nháy (WCAG 2.3.1 ≤ 3 flash/giây) và giới hạn tối đa 1 `light_leak` mỗi 10 giây."""
    t_cur = 0.0
    flash_times = []
    last_leak_t = -1e9
    downgraded = []
    for sh in shots or []:
        if not isinstance(sh, dict):
            continue
        tr = str(sh.get("transition_in") or "cut").lower()
        sid = sh.get("id", "?")
        if tr == "light_leak":
            if (t_cur - last_leak_t) < float(min_light_leak_gap_sec):
                sh["transition_in"] = "whip_long"
                downgraded.append(f"{sid}: light_leak → whip_long (khoảng cách < {min_light_leak_gap_sec:.0f}s)")
            else:
                last_leak_t = t_cur
        elif tr == "flash":
            flash_times = [ft for ft in flash_times if (t_cur - ft) < 1.0]
            if len(flash_times) >= int(max_flashes_per_sec):
                sh["transition_in"] = "cut"
                downgraded.append(f"{sid}: flash → cut (vượt ngưỡng WCAG {max_flashes_per_sec}/s)")
            else:
                flash_times.append(t_cur)
        t_cur += max(0.3, float(sh.get("duration") or sh.get("dur") or 2.5))
    return downgraded


TIME_JUMP_RE = re.compile(
    r"\b(later|years? ago|centur(?:y|ies)|minutes? later|hours? later|meanwhile|next day|back in \d{4})\b", re.I,
)


def apply_transition_rules(sb, flags=None):
    """Áp luật chọn chuyển cảnh D7 + PHẦN G2 (`transition_plus`):
      - Câu mở đầu But/Yet/Instead → whip_match (hoặc tape_stop nếu lật myth)
      - Đi vào bên trong (inside_view, body, cutaway) → zoom_through
      - Gọi lại triệu chứng cũ (callback_of) → match cut giữ nguyên camera & bố cục shot cũ
      - Khi `transition_plus` bật: đổi nơi / nhảy thời gian → `whip_long` / `light_leak` (≤ 1 leak/10s)
      - Còn lại → cut
    """
    if not isinstance(sb, dict):
        return sb
    fl = flags if isinstance(flags, dict) else {}
    tplus = bool(fl.get("transition_plus", sb.get("transition_plus", False)))
    shots = [s for s in (sb.get("shots") or []) if isinstance(s, dict)]
    by_id = {s.get("id"): s for s in shots if s.get("id")}

    for i, sh in enumerate(shots):
        if i == 0:
            continue
        vo = str(sh.get("vo") or "")
        prev = shots[i - 1]
        cb_id = sh.get("callback_of")
        if cb_id and cb_id in by_id:
            orig = by_id[cb_id]
            sh["transition_in"] = "cut"
            sh["match_cut_of"] = cb_id
            orig_p = ((orig.get("code") or {}).get("params") or {})
            cur_p = ((sh.get("code") or {}).setdefault("params", {}))
            if "camera" in orig_p and "camera" not in cur_p:
                cur_p["camera"] = copy.deepcopy(orig_p["camera"])
            if "frame" in orig_p and "frame" not in cur_p:
                cur_p["frame"] = copy.deepcopy(orig_p["frame"])
            continue
        if sh.get("transition_in") and sh["transition_in"] != "auto":
            continue
        if _is_inside_shot(sh) and not _is_inside_shot(prev):
            sh["transition_in"] = "zoom_through"
        elif PIVOT_START_RE.search(vo):
            sh["transition_in"] = "tape_stop" if "myth" in vo.lower() or "wrong" in vo.lower() else "whip_match"
        elif tplus:
            loc_a = prev.get("location") or ((prev.get("code") or {}).get("params") or {}).get("set")
            loc_b = sh.get("location") or ((sh.get("code") or {}).get("params") or {}).get("set")
            if TIME_JUMP_RE.search(vo):
                sh["transition_in"] = "light_leak"
            elif loc_a and loc_b and loc_a != loc_b:
                sh["transition_in"] = "whip_long"
            else:
                sh["transition_in"] = "cut"
        else:
            sh["transition_in"] = "cut"
    if tplus:
        guard_flashes(shots)
    return sb


def check_cut_jump(csb, max_jump_frac=0.15, frame_span_m=4.0):
    """QA VÀNG `cut_jump`: cảnh báo khi vật chính nhảy > 15% khung giữa 2 shot liên tiếp cùng nơi chốn."""
    shots = [s for s in (csb or {}).get("shots") or [] if isinstance(s, dict)]
    jumps = []
    for i in range(1, len(shots)):
        a, b = shots[i - 1], shots[i]
        loc_a = a.get("location") or ((a.get("code") or {}).get("params") or {}).get("set")
        loc_b = b.get("location") or ((b.get("code") or {}).get("params") or {}).get("set")
        if not loc_a or loc_a != loc_b:
            continue
        pa = _primary_prop_pos(a)
        pb = _primary_prop_pos(b)
        if pa is None or pb is None:
            continue
        dx = abs(pb[0] - pa[0]) / max(0.5, float(frame_span_m))
        dy = abs(pb[1] - pa[1]) / max(0.5, float(frame_span_m))
        frac = max(dx, dy)
        if frac > max_jump_frac + 1e-6:
            jumps.append(f"{a.get('id', '?')}->{b.get('id', '?')} ({frac * 100:.0f}%)")
    ok = not jumps
    return Check(
        id="cut_jump",
        label_vi="độ lệch vị trí qua cắt cảnh (cut_jump)",
        severity="green" if ok else "yellow",
        value="đạt" if ok else f"{len(jumps)} cú nhảy > 15%: {', '.join(jumps[:4])}",
        limit=f"≤ {max_jump_frac * 100:.0f}% khung giữa 2 shot cùng nơi chốn",
        ok=ok,
        detail=", ".join(jumps),
    )


def _entity_motion_dir(sh):
    """Trích hướng di chuyển ngang (-1 trái, +1 phải, 0 đứng yên) cho từng thực thể (id/ref) trong shot."""
    params = ((sh.get("code") or {}).get("params") or {})
    out = {}
    for pr in params.get("props") or []:
        if not isinstance(pr, dict) or pr.get("role") == "dressing":
            continue
        eid = str(pr.get("manifest_ref") or pr.get("ref") or pr.get("id") or pr.get("species") or "").strip().lower()
        if not eid:
            continue
        dx = 0.0
        tv = pr.get("travel")
        if isinstance(tv, (int, float)) and abs(float(tv)) > 1e-4:
            dx = float(tv)
        elif isinstance(tv, dict):
            spd = float(tv.get("speed") or tv.get("mps") or 0.0)
            d = tv.get("dir")
            if isinstance(d, (list, tuple)) and len(d) >= 1 and abs(spd) > 1e-4:
                dx = float(d[0]) * spd
        if abs(dx) <= 1e-4:
            keys = [k for k in (pr.get("keys") or []) if isinstance(k, dict) and isinstance(k.get("at"), (list, tuple))]
            if len(keys) >= 2:
                dx = float(keys[-1]["at"][0]) - float(keys[0]["at"][0])
            elif len(keys) == 1 and isinstance(pr.get("at"), (list, tuple)):
                dx = float(keys[0]["at"][0]) - float(pr["at"][0])
        if abs(dx) > 0.05:
            out[eid] = 1 if dx > 0 else -1
    return out


def _primary_start_end_xy(sh):
    """Toạ độ (start_xy, end_xy) của vật chính trong shot để kiểm dẫn mắt (eye-line lead)."""
    params = ((sh.get("code") or {}).get("params") or {})
    for pr in params.get("props") or []:
        if not isinstance(pr, dict) or pr.get("frame") is False or pr.get("role") == "dressing":
            continue
        pt = str(pr.get("type") or "").lower()
        if pt in ("lightlabel", "ruler", "arc", "band", "sign", "text", "glow", "fx", "vector"):
            continue
        base_at = pr.get("at") if isinstance(pr.get("at"), (list, tuple)) and len(pr.get("at")) >= 2 else [0.0, 0.0]
        s_xy = (float(base_at[0]), float(base_at[1]))
        e_xy = s_xy
        keys = [k for k in (pr.get("keys") or []) if isinstance(k, dict) and isinstance(k.get("at"), (list, tuple))]
        if keys:
            k0, k1 = keys[0]["at"], keys[-1]["at"]
            if len(k0) >= 2:
                s_xy = (float(k0[0]), float(k0[1]))
            if len(k1) >= 2:
                e_xy = (float(k1[0]), float(k1[1]))
        return s_xy, e_xy
    return None, None


def check_axis_180(csb):
    """PHẦN H3 — Luật trục 180° qua mọi điểm cắt: nhân vật/vật di chuyển không đảo chiều ngang đột ngột."""
    cfg = (load_json(ART_CFG_PATH, {}) or {}).get("continuity") or {}
    rev_cues = [str(w).lower() for w in (cfg.get("reverse_cues") or (
        "turn back", "reverse", "opposite", "flip", "switch", "return",
    ))]
    shots = [s for s in (csb or {}).get("shots") or [] if isinstance(s, dict)]
    breaks = []
    for i in range(1, len(shots)):
        a, b = shots[i - 1], shots[i]
        vo_b = str(b.get("vo") or "").lower()
        if any(cue in vo_b for cue in rev_cues):
            continue
        da = _entity_motion_dir(a)
        db = _entity_motion_dir(b)
        for eid in set(da).intersection(db):
            if da[eid] * db[eid] < 0:
                breaks.append(f"{a.get('id', '?')}->{b.get('id', '?')} ({eid}: {da[eid]:+d}→{db[eid]:+d})")
    ok = not breaks
    return Check(
        id="axis_break",
        label_vi="luật trục 180° qua điểm cắt (axis_break)",
        severity="green" if ok else "yellow",
        value="đạt" if ok else f"{len(breaks)} lỗi trục: {', '.join(breaks[:4])}",
        limit="giữ hướng di chuyển qua cắt cảnh (trừ khi có shot trung gian / lời đổi hướng)",
        ok=ok,
        detail=", ".join(breaks),
    )


def check_eyeline_lead(csb, max_jump_frac=None, frame_span_m=4.0):
    """PHẦN H3 — Dẫn mắt qua mọi điểm cắt: vị trí cuối shot trước & đầu shot sau lệch ≤ 1/3 khung."""
    cfg = (load_json(ART_CFG_PATH, {}) or {}).get("continuity") or {}
    lim = float(max_jump_frac if max_jump_frac is not None else cfg.get("eyeline_max_jump_frac", 0.333))
    intentional = set(cfg.get("intentional_cut_transitions") or (
        "whip_match", "tape_stop", "zoom_through", "morph_cut", "iris_match",
    ))
    shots = [s for s in (csb or {}).get("shots") or [] if isinstance(s, dict)]
    jumps = []
    for i in range(1, len(shots)):
        a, b = shots[i - 1], shots[i]
        tr = str(b.get("transition_in") or "cut").lower()
        role_b = str(b.get("role") or "").lower()
        if tr in intentional or role_b in ("twist", "pivot", "chapter") or b.get("chapter"):
            continue
        _, ea = _primary_start_end_xy(a)
        sb_xy, _ = _primary_start_end_xy(b)
        if ea is None or sb_xy is None:
            continue
        dx = abs(sb_xy[0] - ea[0]) / max(0.5, float(frame_span_m))
        dy = abs(sb_xy[1] - ea[1]) / max(0.5, float(frame_span_m))
        frac = max(dx, dy)
        if frac > lim + 1e-6:
            jumps.append(f"{a.get('id', '?')}->{b.get('id', '?')} ({frac * 100:.0f}%)")
    ok = not jumps
    return Check(
        id="eyeline_jump",
        label_vi="dẫn mắt qua điểm cắt (eyeline_jump)",
        severity="green" if ok else "yellow",
        value="đạt" if ok else f"{len(jumps)} cú cắt nhảy > {lim * 100:.0f}%: {', '.join(jumps[:4])}",
        limit=f"≤ {lim * 100:.0f}% khung (trừ cú cắt có chủ đích)",
        ok=ok,
        detail=", ".join(jumps),
    )
