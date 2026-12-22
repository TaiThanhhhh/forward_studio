"""PHẦN H7 — So phong cách video mới với khung mẫu đã duyệt (`assets/style_frames/`) → QA VÀNG `style_drift`.

Hỗ trợ hai chế độ:
- Đầy đủ (mặc định): màu (biểu đồ HSV/Lab) + cấu trúc biên (+ OpenCLIP khi `open_clip` đã cài).
- `ignore_brightness=True` (dùng cho PHẦN T8): chỉ so cấu trúc/cạnh + độ bão hoà/sắc độ, bỏ qua chênh độ sáng
  (để so bản dark mode `detail_dark` với khung mẫu bản sáng).
"""

import os

import cv2
import numpy as np
from PIL import Image

from ...common import ROOT, load_json
from ..types import Check

STYLE_FRAMES_DIR = os.path.join(ROOT, "assets", "style_frames")
CFG_PATH = os.path.join(ROOT, "config", "art_direction.json")


def _openclip_embed(pil_img):
    """Trả vector OpenCLIP (L2-normalized) nếu `open_clip` có sẵn, None khi offline."""
    if os.environ.get("OPENCLIP_ENABLED", "1") == "0":
        return None
    try:
        import open_clip  # noqa: PLC0415
        import torch  # noqa: PLC0415
    except ImportError:
        return None
    try:
        model, _, preprocess = open_clip.create_model_and_transforms("ViT-B-32", pretrained="laion2b_s34b_b79k")
        model.eval()
        with torch.no_grad():
            x = preprocess(pil_img).unsqueeze(0)
            feat = model.encode_image(x)
            feat = feat / feat.norm(dim=-1, keepdim=True)
        return feat.squeeze(0).cpu().numpy().astype(np.float32)
    except Exception:
        return None


def _to_pil(img):
    if isinstance(img, (str, os.PathLike)):
        return Image.open(img).convert("RGB")
    return img.convert("RGB")


def image_descriptor(img, ignore_brightness=False):
    """Trích đặc trưng màu (HSV) + cấu trúc biên (edge grid) tất định cho 1 ảnh."""
    pil = _to_pil(img).resize((180, 320), Image.Resampling.BILINEAR)
    rgb = np.asarray(pil, dtype=np.uint8)
    hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)

    if ignore_brightness:
        # Chỉ dùng Hue + Saturation (bỏ kênh Value để so sáng↔tối cùng ngôn ngữ thiết kế)
        hist_h = cv2.calcHist([hsv], [0], None, [18], [0, 180]).flatten()
        hist_s = cv2.calcHist([hsv], [1], None, [12], [0, 256]).flatten()
        color_vec = np.concatenate([hist_h, hist_s]).astype(np.float32)
    else:
        hist_h = cv2.calcHist([hsv], [0], None, [18], [0, 180]).flatten()
        hist_s = cv2.calcHist([hsv], [1], None, [10], [0, 256]).flatten()
        hist_v = cv2.calcHist([hsv], [2], None, [10], [0, 256]).flatten()
        color_vec = np.concatenate([hist_h, hist_s, hist_v]).astype(np.float32)
    color_vec /= max(1e-6, float(np.linalg.norm(color_vec)))

    gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    # Chuẩn hoá độ tương phản cục bộ trước khi dò cạnh nếu ignore_brightness
    if ignore_brightness:
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(4, 4))
        gray = clahe.apply(gray)
    edges = (cv2.Canny(gray, 55, 145) > 0).astype(np.float32)
    # Chia lưới 4×6 đo mật độ biên theo vùng (đại diện cho bố cục & độ chi tiết set)
    eh, ew = edges.shape
    grid = []
    for r in range(6):
        for c in range(4):
            patch = edges[r * eh // 6:(r + 1) * eh // 6, c * ew // 4:(c + 1) * ew // 4]
            grid.append(float(patch.mean()))
    edge_vec = np.asarray(grid, dtype=np.float32)
    edge_norm = float(np.linalg.norm(edge_vec))
    if edge_norm > 1e-6:
        edge_vec /= edge_norm

    return {"color": color_vec, "edge": edge_vec, "clip": _openclip_embed(pil)}


def style_distance(desc_a, desc_b, weights=None):
    """Khoảng cách phong cách 0..1 giữa 2 descriptor (0 = giống hệt, 1 = lệch hoàn toàn)."""
    w = weights or {"clip": 0.55, "color": 0.30, "edge": 0.15}
    c_sim = float(np.dot(desc_a["color"], desc_b["color"]))
    e_sim = float(np.dot(desc_a["edge"], desc_b["edge"]))
    c_dist = max(0.0, min(1.0, 1.0 - c_sim))
    e_dist = max(0.0, min(1.0, 1.0 - e_sim))
    if desc_a.get("clip") is not None and desc_b.get("clip") is not None:
        clip_sim = float(np.dot(desc_a["clip"], desc_b["clip"]))
        clip_dist = max(0.0, min(1.0, (1.0 - clip_sim) * 0.5))
        return round(w["clip"] * clip_dist + w["color"] * c_dist + w["edge"] * e_dist, 4)
    tot = max(1e-6, w["color"] + w["edge"])
    return round((w["color"] * c_dist + w["edge"] * e_dist) / tot, 4)


def load_style_frames(frames_dir=None, look=None, shell=None):
    """Đọc danh sách khung mẫu đã duyệt từ `assets/style_frames/` (chỉ ảnh thật tồn tại trên đĩa)."""
    d = frames_dir or STYLE_FRAMES_DIR
    idx = load_json(os.path.join(d, "index.json"), {}) or {}
    out = []
    for entry in idx.get("frames") or []:
        if not isinstance(entry, dict) or not entry.get("file"):
            continue
        if entry.get("approved") is False:                   # khung đề xuất, chủ kênh chưa duyệt
            continue
        p = entry["file"] if os.path.isabs(entry["file"]) else os.path.join(d, entry["file"])
        if not os.path.isfile(p):
            continue
        if look and entry.get("look") and entry["look"] != look:
            continue
        if shell and entry.get("shell") and entry["shell"] != shell:
            continue
        out.append({**entry, "path": p})
    # Nếu lọc theo look/shell không có mẫu riêng, rơi về toàn bộ ảnh có trong thư mục
    if not out and os.path.isdir(d):
        for fn in sorted(os.listdir(d)):
            if fn.lower().endswith((".png", ".jpg", ".jpeg", ".webp")):
                out.append({"id": os.path.splitext(fn)[0], "path": os.path.join(d, fn)})
    return out


def check_style_drift(
    sample_frames,
    *,
    frames_dir=None,
    look=None,
    shell=None,
    ignore_brightness=False,
    max_distance=None,
):
    """So khung chính của video mới với khung mẫu gần nhất → Check VÀNG `style_drift` khi lệch xa."""
    cfg = (load_json(CFG_PATH, {}) or {}).get("style_drift") or {}
    limit = float(max_distance if max_distance is not None else cfg.get("max_distance", 0.38))
    refs = load_style_frames(frames_dir=frames_dir, look=look, shell=shell)
    if not refs or not sample_frames:
        return Check(
            id="style_drift",
            label_vi="độ lệch phong cách so khung mẫu (style_drift)",
            severity="green",
            value="chưa có khung mẫu trong assets/style_frames/" if not refs else "không có khung đo",
            limit=f"khoảng cách ≤ {limit:.2f}",
            ok=True,
        )

    weights = {
        "clip": float(cfg.get("clip_weight", 0.55)),
        "color": float(cfg.get("color_weight", 0.30)),
        "edge": float(cfg.get("edge_weight", 0.15)),
    }
    if ignore_brightness:
        weights = {"clip": 0.45, "color": 0.15, "edge": 0.40}

    ref_descs = [(r, image_descriptor(r["path"], ignore_brightness=ignore_brightness)) for r in refs]
    dists = []
    for idx, frm in enumerate(sample_frames):
        d_new = image_descriptor(frm, ignore_brightness=ignore_brightness)
        best_r, best_d = min(
            ((r, style_distance(d_new, rd, weights=weights)) for r, rd in ref_descs),
            key=lambda x: x[1],
        )
        dists.append({"idx": idx, "nearest": best_r.get("id", "ref"), "distance": best_d})

    mean_d = round(sum(x["distance"] for x in dists) / len(dists), 4)
    worst = max(dists, key=lambda x: x["distance"])
    ok = mean_d <= limit
    return Check(
        id="style_drift",
        label_vi="độ lệch phong cách so khung mẫu (style_drift)",
        severity="green" if ok else "yellow",
        value=f"TB {mean_d:.3f} (lệch nhất {worst['distance']:.3f} so {worst['nearest']})",
        limit=f"≤ {limit:.2f}" + (" (so ngôn ngữ thiết kế, bỏ độ sáng)" if ignore_brightness else ""),
        ok=ok,
        detail=", ".join(f"#{x['idx']}:{x['distance']:.2f}({x['nearest']})" for x in dists[:6]),
    )
