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

import numpy as np
from PIL import Image, ImageDraw

from ..common import ROOT, load_json
from ..qa.types import Check
from . import color_rules

CFG_PATH = os.path.join(ROOT, "config", "art_direction.json")


def _cfg():
    return (load_json(CFG_PATH, {}) or {}).get("color_script") or {}


def _hex_to_rgb(h):
    s = str(h or "#808080").lstrip("#")
    if len(s) != 6:
        return (128, 128, 128)
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))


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


def mean_frame_rgb(img):
    """Tính màu trung bình RGB (0..255) của vùng sáng/chủ thể (bỏ viền đen tuyệt đối)."""
    if isinstance(img, (str, os.PathLike)):
        im = Image.open(img).convert("RGB")
    else:
        im = img.convert("RGB")
    arr = np.asarray(im.resize((90, 160), Image.Resampling.BILINEAR), dtype=np.float32)
    luma = 0.2126 * arr[..., 0] + 0.7152 * arr[..., 1] + 0.0722 * arr[..., 2]
    # Lấy top 50% điểm sáng nhất để phản ánh tông ánh sáng/màu chủ đạo trên nền tối
    thr = float(np.percentile(luma, 50))
    mask = luma >= max(10.0, thr)
    pix = arr[mask] if mask.any() else arr.reshape(-1, 3)
    m = pix.mean(axis=0)
    return (int(round(m[0])), int(round(m[1])), int(round(m[2])))


def render_color_script_strip(plan, out_path, rendered_frames=None):
    """Xuất ảnh dải color script (mỗi shot 1 ô màu kế hoạch + ô màu thật nếu có)."""
    items = list(plan or [])
    if not items:
        return None
    tile_w = 120
    has_real = bool(rendered_frames)
    h = 170 if has_real else 110
    w = max(240, tile_w * len(items))
    im = Image.new("RGB", (w, h), (12, 14, 18))
    dr = ImageDraw.Draw(im)
    fmap = rendered_frames if isinstance(rendered_frames, dict) else {}

    for i, it in enumerate(items):
        x0 = i * tile_w
        x1 = x0 + tile_w - 4
        sw = _hex_to_rgb(it.get("swatch"))
        dr.rectangle([x0 + 2, 26, x1, 86], fill=sw, outline=(36, 40, 50))
        sid = str(it.get("shot_id") or f"C{i + 1:02d}")
        dr.text((x0 + 6, 6), f"{sid} {it.get('phase', '')[:7]}", fill=(235, 240, 248))
        dr.text((x0 + 6, 90), str(it.get("swatch", "")), fill=(170, 180, 196))
        if has_real and sid in fmap:
            real_rgb = mean_frame_rgb(fmap[sid])
            dr.rectangle([x0 + 2, 110, x1, 158], fill=real_rgb, outline=(60, 66, 80))

    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    im.save(out_path, quality=92)
    return out_path


def check_color_script_drift(plan, rendered_frames, max_delta=None):
    """QA VÀNG `color_script_drift`: đo độ lệch sắc độ giữa màu thật của shot và kế hoạch color script."""
    cfg = _cfg()
    lim = float(max_delta if max_delta is not None else cfg.get("drift_delta_max", 48.0))
    if not plan or not rendered_frames:
        return Check(
            id="color_script_drift",
            label_vi="độ khớp bảng màu mạch truyện (color_script_drift)",
            severity="green",
            value="chưa có khung để so",
            limit=f"lệch sắc độ ≤ {lim:.0f}",
            ok=True,
        )
    fmap = rendered_frames if isinstance(rendered_frames, dict) else {}
    drifts = []
    for it in plan:
        sid = str(it.get("shot_id") or "")
        if sid not in fmap:
            continue
        p_rgb = np.asarray(_hex_to_rgb(it.get("swatch")), dtype=np.float32)
        r_rgb = np.asarray(mean_frame_rgb(fmap[sid]), dtype=np.float32)
        # So theo hướng sắc độ chuẩn hoá độ sáng để nền tối không bị phạt oan do exposure
        p_norm = p_rgb / max(1.0, float(p_rgb.mean())) * 128.0
        r_norm = r_rgb / max(1.0, float(r_rgb.mean())) * 128.0
        delta = float(np.linalg.norm(p_norm - r_norm))
        if delta > lim:
            drifts.append(f"{sid} (Δ{delta:.0f})")
    ok = not drifts
    return Check(
        id="color_script_drift",
        label_vi="độ khớp bảng màu mạch truyện (color_script_drift)",
        severity="green" if ok else "yellow",
        value="đạt" if ok else f"{len(drifts)} shot lệch: {', '.join(drifts[:4])}",
        limit=f"Δ sắc độ ≤ {lim:.0f}",
        ok=ok,
        detail=", ".join(drifts),
    )
