"""PHẦN Z4 — Độ nét chữ và nét mảnh (`supersample_text`):
- Shot có chữ trong cảnh, đường mảnh (sơ đồ, nét đứt, lưới) hoặc là shot hook: render 1.5× rồi thu nhỏ Lanczos.
- `codeshot.job_for` ghi `supersample` vào job; engine three/html vẽ canvas gốc to hơn rồi thu nhỏ ngay trong trang
  (hộp chữ, camera, cỡ nét vẫn theo toạ độ 1080×1920 nên bố cục không đổi).
- Tuân `render_budget` (F2): vượt ngân sách tự tắt siêu mẫu cho shot không phải hook.
- QA VÀNG `edge_alias`: đo răng cưa trên nét chữ / nét mảnh ở khung mẫu.
"""

import os


from ..common import ROOT, load_json

CFG_PATH = os.path.join(ROOT, "config", "studio_polish.json")


def cfg():
    return (load_json(CFG_PATH, {}) or {}).get("supersample_text") or {}


def enabled(sb=None, ms=None):
    if isinstance(sb, dict) and "supersample_text" in sb:
        return bool(sb.get("supersample_text"))
    if ms is None:
        ms = load_json(os.path.join(ROOT, "brand", "motion_system.json"), {}) or {}
    return bool((ms or {}).get("supersample_text", False))


def should_supersample(shot, idx=0, *, budget_exceeded=False):
    """Quyết định shot có cần render siêu mẫu 1.5× không; tuân F2 render_budget (vượt thì chỉ giữ cho hook)."""
    is_hook = idx == 0 or str((shot or {}).get("id") or "") == "C01"
    if is_hook:
        return True
    if budget_exceeded:
        return False
    c = cfg()
    thin_beats = set(c.get("text_or_thin_beats") or (
        "process", "graph", "xray_cutaway", "dossier", "ui_mock", "checklist", "code_terminal", "invisible_fx",
    ))
    code = (shot or {}).get("code") or {}
    scene = str(code.get("scene") or "").lower()
    params = code.get("params") or {}
    if scene in thin_beats:
        return True
    if params.get("diegetic") or params.get("overlay2d") or (shot or {}).get("text_fx"):
        return True
    return False
