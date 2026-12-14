"""PHẦN D7 — Luật chọn chuyển cảnh theo câu và kiểm QA VÀNG `cut_jump` (lệch vị trí vật chính ≤ 15% cùng nơi chốn)."""

import copy
import re

from ..qa.types import Check

PIVOT_START_RE = re.compile(r"^\s*(?:\[[^\]]+\]\s*)?(but|yet|instead)\b", re.I)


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


def apply_transition_rules(sb):
    """Áp luật chọn chuyển cảnh D7 (không thêm kiểu mới):
      - Câu mở đầu But/Yet/Instead → whip_match (hoặc tape_stop nếu lật myth)
      - Đi vào bên trong (inside_view, body, cutaway) → zoom_through
      - Gọi lại triệu chứng cũ (callback_of) → match cut giữ nguyên camera & bố cục shot cũ
      - Còn lại → cut
    """
    if not isinstance(sb, dict):
        return sb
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
        else:
            sh["transition_in"] = "cut"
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
