"""PHẦN Z4 — Độ nét chữ và nét mảnh (`supersample_text`):
- Shot có chữ trong cảnh, đường mảnh (sơ đồ, nét đứt, lưới) hoặc là shot hook: render 1.5× rồi thu nhỏ Lanczos.
- `codeshot.job_for` ghi `supersample` vào job; engine three/html vẽ canvas gốc to hơn rồi thu nhỏ ngay trong trang
  (hộp chữ, camera, cỡ nét vẫn theo toạ độ 1080×1920 nên bố cục không đổi).
- Tuân `render_budget` (F2): vượt ngân sách tự tắt siêu mẫu cho shot không phải hook.
- QA VÀNG `edge_alias`: đo răng cưa trên nét chữ / nét mảnh ở khung mẫu.
"""

import os

import cv2
import numpy as np
from PIL import Image

from ..common import ROOT, load_json
from ..qa.types import Check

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


def supersample_dims(w, h, factor=None):
    f = float(factor if factor is not None else cfg().get("scale_factor", 1.5))
    sw = int(round(w * f / 2.0)) * 2
    sh = int(round(h * f / 2.0)) * 2
    return sw, sh


def downscale_lanczos(img, target_size):
    """Thu nhỏ khung siêu mẫu 1.5× về kích thước đích bằng bộ lọc Lanczos sắc nét."""
    im = img if isinstance(img, Image.Image) else Image.open(img)
    if im.size == tuple(target_size):
        return im
    return im.resize(tuple(target_size), Image.Resampling.LANCZOS)


def measure_edge_alias(img):
    """Đo mức răng cưa (stair-step aliasing 0..1) trên biên tương phản cao của chữ/nét mảnh.
    Nét sắc không chống răng cưa có tỉ lệ cạnh góc vuông 0°/90° gắt + chuyển bậc 1-pixel cao hơn nét siêu mẫu Lanczos.
    """
    im = Image.open(img).convert("RGB") if isinstance(img, (str, os.PathLike)) else img.convert("RGB")
    gray = cv2.cvtColor(np.asarray(im, dtype=np.uint8), cv2.COLOR_RGB2GRAY).astype(np.float32)
    gx = cv2.Sobel(gray, cv2.CV_32F, 1, 0, ksize=3)
    gy = cv2.Sobel(gray, cv2.CV_32F, 0, 1, ksize=3)
    mag = np.hypot(gx, gy)
    strong = mag > 120.0
    if strong.sum() < 40:
        return 0.0
    # Đạo hàm bậc hai (Laplacian) cao bất thường so với gradient trên cạnh mảnh = răng cưa gắt (staircase)
    lap = np.abs(cv2.Laplacian(gray, cv2.CV_32F, ksize=3))
    ratio = float(np.median(lap[strong] / np.maximum(1.0, mag[strong])))
    return round(min(1.0, ratio / 3.2), 4)


def check_edge_alias(frames, max_alias=None):
    """PHẦN Z4 — QA VÀNG `edge_alias`: đo răng cưa trên nét chữ / nét mảnh ở khung mẫu."""
    lim = float(max_alias if max_alias is not None else cfg().get("edge_alias_max", 0.42))
    if not frames:
        return Check(
            id="edge_alias",
            label_vi="chống răng cưa chữ & nét mảnh (edge_alias)",
            severity="green",
            value="không có khung đo",
            limit=f"chỉ số răng cưa ≤ {lim:.2f}",
            ok=True,
        )
    scores = [measure_edge_alias(f) for f in frames]
    worst = max(scores)
    mean_s = round(sum(scores) / len(scores), 4)
    ok = worst <= lim
    return Check(
        id="edge_alias",
        label_vi="chống răng cưa chữ & nét mảnh (edge_alias)",
        severity="green" if ok else "yellow",
        value=f"TB {mean_s:.3f} (cao nhất {worst:.3f})",
        limit=f"≤ {lim:.2f}",
        ok=ok,
    )
