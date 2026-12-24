"""PHẦN H2 — Bảng màu theo mạch truyện (color script) từ `question_arc` + loại câu V1.

- Mở đầu (hook/context): trung tính lạnh dịu.
- Căng thẳng / hiểu lầm (myth/escalate): ấm/đỏ dần.
- Cú lật (twist): đổi tông rõ.
- Đáp án (answer): bật accent kênh `#F2A33A`.
- Takeaway: dịu lại (`#9FB4FF`).
Gắn `color_plan` (light_tint, rim_mult, grade) vào từng shot, xuất ảnh dải color script (`qa/color_script.jpg`),
và kiểm QA VÀNG `color_script_drift` khi màu thật lệch kế hoạch.
"""

import os


from ..common import ROOT, load_json
from . import color_rules

CFG_PATH = os.path.join(ROOT, "config", "art_direction.json")


def _cfg():
    return (load_json(CFG_PATH, {}) or {}).get("color_script") or {}


def _infer_phase(sh, idx, total, qarc):
    sid = str(sh.get("id") or f"C{idx + 1:02d}")
    ans_shot = str((qarc or {}).get("answer_shot") or "")
    tk_shot = str(((qarc or {}).get("takeaway") or {}).get("shot") or "")
    twist_shot = str((qarc or {}).get("twist_shot") or "")

    if idx == 0 or sid == "C01":
        return "hook"
    if ans_shot and sid == ans_shot:
        return "answer"
    if tk_shot and sid == tk_shot:
        return "takeaway"
    if twist_shot and sid == twist_shot:
        return "twist"

    role = str(sh.get("role") or sh.get("intent_type") or "").lower()
    vo = str(sh.get("vo") or "").lower()
    if role in ("myth", "misconception") or any(w in vo for w in ("myth", "actually wrong", "people think", "sounds like")):
        return "myth"
    if role in ("twist", "pivot", "contrast") or vo.lstrip().startswith(("but ", "yet ", "instead")):
        return "twist"
    if role in ("answer", "reveal"):
        return "answer"
    if role in ("evidence", "study", "data", "proof"):
        return "evidence"
    if role in ("takeaway", "tip", "action", "conclusion") or idx == total - 1:
        return "takeaway"
    if role in ("mechanism", "process", "anatomy", "cause"):
        return "mechanism"
    if idx < max(2, total // 3):
        return "context"
    return "escalate"


def plan_color_script(sb, apply_to_shots=True):
    """Lập bảng màu cho toàn bộ shot trong storyboard; trả danh sách entry theo thứ tự shot."""
    cfg = _cfg()
    phases = cfg.get("phases") or {}
    shots = [s for s in (sb.get("shots") or []) if isinstance(s, dict)]
    qarc = sb.get("question_arc") or {}
    total = max(1, len(shots))
    plan = []
    halo = color_rules.rules().get("halo_by_phase") if color_rules.applies(sb) else None      # M5: chỉ quầng đổi theo mạch

    for idx, sh in enumerate(shots):
        sid = str(sh.get("id") or f"C{idx + 1:02d}")
        phase = _infer_phase(sh, idx, total, qarc)
        pdef = phases.get(phase) or phases.get("context") or {
            "mood": "neutral",
            "swatch": "#7B8CA6",
            "light_tint": "#E6EEF8",
            "rim_mult": 1.0,
            "grade": {"temp": 0.0, "sat": 1.0, "exposure": 1.0},
        }
        entry = {
            "shot_id": sid,
            "phase": phase,
            "mood": pdef.get("mood", phase),
            "swatch": pdef.get("swatch", "#7B8CA6"),
            "light_tint": pdef.get("light_tint", "#E6EEF8"),
            "rim_mult": float(pdef.get("rim_mult", 1.0)),
            "grade": dict(pdef.get("grade") or {}),
        }
        if halo:
            entry.update(light_tint=None, rim_mult=1.0, grade={}, **(halo.get(phase) or halo.get("context") or {}))
        plan.append(entry)
        if apply_to_shots:
            sh["color_plan"] = entry
            code = sh.get("code")
            if isinstance(code, dict):
                params = code.setdefault("params", {})
                if isinstance(params, dict):
                    params["color_plan"] = entry
    if apply_to_shots and isinstance(sb, dict):
        sb["color_script"] = plan
    return plan
