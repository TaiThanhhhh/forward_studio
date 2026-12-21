"""PHẦN Z3 — Một màu cho cả video (`unified_grade`):
- Sinh LUT 3D `.cube` thủ tục từ bảng màu kênh cho `night_stage` và `film_day` (không dùng LUT thương mại bên ngoài).
- Áp chung cho mọi shot (`three`, `html`, `remotion`) trong bước compose + dither nhẹ chống banding nền tối.
- QA VÀNG `grade_jump`: hai shot liền cùng nơi chốn lệch độ sáng hoặc sắc độ quá ngưỡng.
- Đo banding trên vùng gradient tối (`measure_dark_banding`).
"""

import os

import numpy as np
from PIL import Image, ImageFilter

from ..common import ROOT, load_json
from ..qa.types import Check

CFG_PATH = os.path.join(ROOT, "config", "studio_polish.json")
_CFG_CACHE = None
_LUT_CACHE = {}
_PIL_LUT_CACHE = {}
_DITHER_TILE_CACHE = {}


def cfg():
    global _CFG_CACHE
    if _CFG_CACHE is None:
        _CFG_CACHE = (load_json(CFG_PATH, {}) or {}).get("unified_grade") or {}
    return _CFG_CACHE


def enabled(sb=None, ms=None):
    if isinstance(sb, dict) and "unified_grade" in sb:
        return bool(sb.get("unified_grade"))
    if ms is None:
        ms = load_json(os.path.join(ROOT, "brand", "motion_system.json"), {}) or {}
    return bool((ms or {}).get("unified_grade", False))


def build_channel_lut_table(mode="night_stage", size=17):
    """Tạo bảng LUT 3D kích thước (size, size, size, 3) float32 [0..1] từ bảng màu kênh."""
    key = (str(mode), int(size))
    if key in _LUT_CACHE:
        return _LUT_CACHE[key]
    modes = cfg().get("modes") or {}
    m = modes.get(mode) or modes.get("night_stage") or {
        "shadow_tint": [-0.015, -0.005, 0.025],
        "highlight_tint": [0.025, 0.010, -0.012],
        "contrast": 1.04,
        "sat": 1.03,
    }
    st = np.asarray(m.get("shadow_tint") or [0.0, 0.0, 0.0], dtype=np.float32)
    ht = np.asarray(m.get("highlight_tint") or [0.0, 0.0, 0.0], dtype=np.float32)
    contrast = float(m.get("contrast", 1.03))
    sat = float(m.get("sat", 1.02))

    lin = np.linspace(0.0, 1.0, int(size), dtype=np.float32)
    # Bố trí trục (r, g, b)
    rr, gg, bb = np.meshgrid(lin, lin, lin, indexing="ij")
    rgb = np.stack([rr, gg, bb], axis=-1)
    luma = (0.2126 * rr + 0.7152 * gg + 0.0722 * bb)[..., None]

    # Tương phản nhẹ quanh điểm giữa (S-curve êm)
    rgb = np.clip((rgb - 0.5) * contrast + 0.5, 0.0, 1.0)
    # Tông shadow (xanh đêm dịu) & highlight (hổ phách ấm nhẹ của kênh #F2A33A)
    sh_w = (1.0 - luma) ** 1.6 * np.clip(luma * 8.0, 0.0, 1.0)  # giữ đen tuyền sạch
    hi_w = luma ** 1.4
    rgb = np.clip(rgb + st * sh_w + ht * hi_w, 0.0, 1.0)
    # Bão hoà nhẹ
    l2 = (0.2126 * rgb[..., 0] + 0.7152 * rgb[..., 1] + 0.0722 * rgb[..., 2])[..., None]
    rgb = np.clip(l2 + (rgb - l2) * sat, 0.0, 1.0).astype(np.float32)
    _LUT_CACHE[key] = rgb
    return rgb


def write_cube_lut(out_path, mode="night_stage", size=17):
    """Xuất file LUT 3D chuẩn `.cube` (Adobe/FFmpeg lut3d) từ bảng LUT kênh."""
    table = build_channel_lut_table(mode=mode, size=size)
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    lines = [
        f"# forward_studio procedural channel LUT ({mode})",
        "DOMAIN_MIN 0.0 0.0 0.0",
        "DOMAIN_MAX 1.0 1.0 1.0",
        f"LUT_3D_SIZE {size}",
    ]
    # Chuẩn .cube: R tăng nhanh nhất, rồi G, rồi B
    for b in range(size):
        for g in range(size):
            for r in range(size):
                vr, vg, vb = table[r, g, b]
                lines.append(f"{vr:.6f} {vg:.6f} {vb:.6f}")
    with open(out_path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    return out_path


def _pil_lut(mode="night_stage", size=17):
    """Tạo và cache PIL ImageFilter.Color3DLUT (nội suy trilinear C thuần, nhanh hơn ~20-40x numpy)."""
    key = (str(mode), int(size))
    lut = _PIL_LUT_CACHE.get(key)
    if lut is None:
        table = build_channel_lut_table(mode=mode, size=size)
        # Pillow Color3DLUT: R tăng nhanh nhất → transpose (B, G, R, 3)
        flat = table.transpose(2, 1, 0, 3).reshape(-1, 3)
        lut = ImageFilter.Color3DLUT(int(size), flat.flatten().tolist())
        _PIL_LUT_CACHE[key] = lut
    return lut


def _dither_tile(strength):
    """Tạo và cache tile nhiễu triangular PDF 256x256 để chống sọc banding nhanh ở 30fps."""
    key = round(float(strength), 4)
    tile = _DITHER_TILE_CACHE.get(key)
    if tile is None:
        rng = np.random.default_rng(20261221)
        n1 = rng.uniform(-0.5, 0.5, (256, 256, 3))
        n2 = rng.uniform(-0.5, 0.5, (256, 256, 3))
        tile = np.rint((n1 + n2) * float(strength)).astype(np.int16)
        _DITHER_TILE_CACHE[key] = tile
    return tile


def apply_lut_image(img, mode="night_stage", dither=True, seed=0):
    """Áp LUT 3D kênh bằng Pillow Color3DLUT (C trilinear) + dither nhẹ chống sọc banding trên nền tối."""
    c = cfg()
    size = int(c.get("lut_size", 17))
    rgb_img = img if img.mode == "RGB" else img.convert("RGB")
    graded = rgb_img.filter(_pil_lut(mode=mode, size=size))
    if not dither:
        return graded
    strength = float(c.get("dither_strength", 0.65))
    if strength <= 0:
        return graded
    tile = _dither_tile(strength)
    arr = np.asarray(graded, dtype=np.int16)
    h, w = arr.shape[:2]
    # Static spatial dither (khong doi pha theo frame) chong banding muot va khong gay temporal jitter
    ty = np.arange(h) & 255
    tx = np.arange(w) & 255
    out = np.clip(arr + tile[ty[:, None], tx[None, :]], 0, 255).astype(np.uint8)
    return Image.fromarray(out)


def measure_dark_banding(img):
    """Đo nguy cơ sọc màu (banding) trên vùng tối (luma 6..64): tỉ lệ hàng/cột có bước nhảy bậc thang đều."""
    arr = np.asarray(img.convert("RGB"), dtype=np.float32)
    luma = 0.2126 * arr[..., 0] + 0.7152 * arr[..., 1] + 0.0722 * arr[..., 2]
    dark_mask = (luma >= 6.0) & (luma <= 64.0)
    if dark_mask.mean() < 0.05:
        return 0.0
    dy = np.abs(luma[1:, :] - luma[:-1, :])
    dm = dark_mask[1:, :] & dark_mask[:-1, :]
    if not dm.any():
        return 0.0
    vals = dy[dm]
    # Vùng gradient bị banding có rất nhiều điểm Δ=0 kèm các vạch nhảy rời rạc Δ∈[1.5, 6]
    zero_share = float((vals < 0.15).mean())
    step_share = float(((vals >= 1.5) & (vals <= 6.0)).mean())
    score = round(zero_share * min(1.0, step_share * 12.0), 4)
    return score


def check_grade_jump(shot_frames, csb=None, max_luma=None, max_chroma=None):
    """PHẦN Z3 — QA VÀNG `grade_jump`: hai shot liền cùng location lệch độ sáng hoặc sắc độ quá ngưỡng."""
    c = cfg()
    lim_l = float(max_luma if max_luma is not None else c.get("grade_jump_luma_max", 26.0))
    lim_c = float(max_chroma if max_chroma is not None else c.get("grade_jump_chroma_max", 22.0))
    shots = [s for s in ((csb or {}).get("shots") or []) if isinstance(s, dict)]
    fmap = shot_frames if isinstance(shot_frames, dict) else {}
    jumps = []
    for i in range(1, len(shots)):
        a, b = shots[i - 1], shots[i]
        loc_a = a.get("location") or ((a.get("code") or {}).get("params") or {}).get("set")
        loc_b = b.get("location") or ((b.get("code") or {}).get("params") or {}).get("set")
        if not loc_a or loc_a != loc_b:
            continue
        sa, sb_id = a.get("id"), b.get("id")
        if sa not in fmap or sb_id not in fmap:
            continue
        fa_v, fb_v = fmap[sa], fmap[sb_id]
        im_a = Image.open(fa_v).convert("RGB") if isinstance(fa_v, (str, os.PathLike)) else fa_v.convert("RGB")
        im_b = Image.open(fb_v).convert("RGB") if isinstance(fb_v, (str, os.PathLike)) else fb_v.convert("RGB")
        aa = np.asarray(im_a.resize((90, 160)), dtype=np.float32)
        bb = np.asarray(im_b.resize((90, 160)), dtype=np.float32)
        la = float((0.2126 * aa[..., 0] + 0.7152 * aa[..., 1] + 0.0722 * aa[..., 2]).mean())
        lb = float((0.2126 * bb[..., 0] + 0.7152 * bb[..., 1] + 0.0722 * bb[..., 2]).mean())
        dl = abs(lb - la)
        ma, mb = aa.mean(axis=(0, 1)), bb.mean(axis=(0, 1))
        na = ma / max(1.0, float(ma.mean())) * 128.0
        nb = mb / max(1.0, float(mb.mean())) * 128.0
        dc = float(np.linalg.norm(nb - na))
        if dl > lim_l or dc > lim_c:
            jumps.append(f"{sa}->{sb_id} (ΔL={dl:.0f}, ΔC={dc:.0f})")
    ok = not jumps
    return Check(
        id="grade_jump",
        label_vi="đồng nhất màu cùng bối cảnh (grade_jump)",
        severity="green" if ok else "yellow",
        value="đạt" if ok else f"{len(jumps)} cú nhảy màu: {', '.join(jumps[:4])}",
        limit=f"ΔL ≤ {lim_l:.0f}, ΔC ≤ {lim_c:.0f} trong cùng location",
        ok=ok,
        detail=", ".join(jumps),
    )
