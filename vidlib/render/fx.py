"""Hiệu ứng khung hình: zoom/punch-in, rung (trauma + noise), transition (flash, whip, glitch, fade ≤4f)."""

import numpy as np
from PIL import Image

from ..common import H, W, channel, ease_out


def _hblur(arr, px):
    px = int(min(px, 90))
    if px < 2:
        return arr
    acc = np.zeros(arr.shape, np.float32)
    steps = 7
    for i in range(steps):
        acc += np.roll(arr, int(px * (i / (steps - 1) - 0.5)), axis=1)
    return (acc / steps).astype(np.uint8)


def _apply_ca(arr, shift_px):
    """PHẦN G2: lệch màu (chromatic aberration) nhẹ theo trục ngang khi whip/crash_zoom (0 khi đứng yên)."""
    sh = int(round(shift_px))
    if sh < 1:
        return arr
    out = arr.copy()
    out[..., 0] = np.roll(arr[..., 0], sh, axis=1)
    out[..., 2] = np.roll(arr[..., 2], -sh, axis=1)
    return out


def _procedural_light_leak(prev, img, p):
    """PHẦN G2: dải lóe sáng ấm tạo thủ tục (không file stock), quét mượt qua khung theo tiến độ p ∈ [0, 1]."""
    p_rgb = prev.convert("RGB")
    n_rgb = img.convert("RGB")
    if p_rgb.size != n_rgb.size:
        p_rgb = p_rgb.resize(n_rgb.size, Image.Resampling.BILINEAR)
    a0 = np.asarray(p_rgb, dtype=np.float32)
    a1 = np.asarray(n_rgb, dtype=np.float32)
    h, w = a0.shape[:2]
    base = a0 * (1.0 - p) + a1 * p
    # Dải ánh sáng hổ phách-vàng di chuyển từ trái sang phải, đạt đỉnh ở giữa (p = 0.5)
    env = float(np.sin(np.pi * p)) ** 1.3
    xx = np.linspace(0.0, 1.0, w, dtype=np.float32)[None, :]
    yy = np.linspace(0.0, 1.0, h, dtype=np.float32)[:, None]
    beam = np.exp(-((xx - p) / 0.24) ** 2) * (0.65 + 0.35 * np.exp(-((yy - 0.38) / 0.45) ** 2))
    warm = np.zeros_like(base)
    warm[..., 0] = 255.0
    warm[..., 1] = 178.0
    warm[..., 2] = 68.0
    gain = np.clip(beam[..., None] * env * 0.72, 0.0, 0.85)
    out = np.clip(base + warm * gain, 0.0, 255.0).astype(np.uint8)
    return Image.fromarray(out)


def transition(img, prev, kind, i, ca=False):
    """Áp transition vào frame thứ i của shot mới (prev = frame sạch cuối của shot trước)."""
    tc = channel()["transitions"]
    if prev is None or kind in ("cut", "match"):
        return img
    if kind == "flash":
        nf, dec = tc["flash_frames"], tc["flash_decay_frames"]
        if i < nf:
            return Image.blend(img, Image.new("RGB", (W, H), (255, 255, 255)), 0.92)
        if i < nf + dec:
            return Image.blend(img, Image.new("RGB", (W, H), (255, 255, 255)), 0.6 * (1 - (i - nf + 1) / (dec + 1)))
        return img
    if kind in ("whip", "whip_long"):
        n = max(8, min(12, int(tc.get("whip_long_frames", 10)))) if kind == "whip_long" else int(tc["whip_frames"])
        if i >= n:
            return img
        p = ease_out((i + 1) / (n + 1))
        p_im = prev if prev.size == img.size else prev.resize(img.size, Image.Resampling.BILINEAR)
        a_prev, a_new = np.asarray(p_im), np.asarray(img)
        w = a_new.shape[1]
        off = max(1, min(w - 1, int(p * w)))
        comp = np.empty_like(a_new)
        comp[:, : w - off] = a_prev[:, off:]
        comp[:, w - off:] = a_new[:, :off]
        speed_env = 1.0 - abs(2.0 * p - 1.0)
        blurred = _hblur(comp, (135 if kind == "whip_long" else 110) * speed_env + 12)
        if ca or kind == "whip_long":
            blurred = _apply_ca(blurred, max(1, round(5.0 * speed_env)))
        return Image.fromarray(blurred)
    if kind == "light_leak":
        n = max(6, min(12, int(tc.get("light_leak_frames", 8))))
        if i >= n:
            return img
        p = ease_out((i + 1) / (n + 1))
        return _procedural_light_leak(prev, img, p)
    if kind == "glitch":
        if i >= tc["glitch_frames"]:
            return img
        a = np.asarray(img).copy()
        sh = 18 - i * 5
        a[..., 0] = np.roll(a[..., 0], sh, axis=1)
        a[..., 2] = np.roll(a[..., 2], -sh, axis=1)
        rng = np.random.default_rng(i)
        for _ in range(5):
            y = int(rng.integers(0, H - 80))
            h = int(rng.integers(10, 80))
            a[y:y + h] = np.roll(a[y:y + h], int(rng.integers(-50, 50)), axis=1)
        return Image.fromarray(a)
    if kind == "fade":
        n = min(4, tc["max_crossfade_frames"])
        return Image.blend(prev, img, (i + 1) / (n + 1)) if i < n else img
    if kind == "dip":
        # chuyển êm qua một nhịp tối nhẹ (4 frame) — làm mượt khi đổi giữa 2D html nền đen ↔ 3D three.js
        n = min(4, tc["max_crossfade_frames"])
        if i >= n:
            return img
        p = ease_out((i + 1) / (n + 1))
        blended = Image.blend(prev, img, p)
        dark = Image.new("RGB", (W, H), (8, 9, 12))
        dip = 0.42 * (1.0 - abs(2.0 * p - 1.0))
        return Image.blend(blended, dark, dip)
    if kind == "morph_cut":
        # PHẦN H6: chuyển cảnh biến hình — khớp vị trí/cỡ hình bóng (silhouette) giữa prev và img rồi hoà nhanh
        n = max(4, int(tc.get("morph_frames", 8)))
        if i >= n:
            return img
        p = ease_out((i + 1) / (n + 1))
        return _morph_silhouette_blend(prev, img, p)
    return img


def _subject_bbox_and_mask(im):
    arr = np.asarray(im.convert("RGB"), dtype=np.float32)
    luma = 0.2126 * arr[..., 0] + 0.7152 * arr[..., 1] + 0.0722 * arr[..., 2]
    thr = max(24.0, float(np.percentile(luma, 72)))
    m = luma >= thr
    ys, xs = np.where(m)
    if len(xs) < 16:
        h, w = luma.shape
        return (w * 0.5, h * 0.5, w * 0.4, h * 0.4), m.astype(np.float32)
    cx = float(xs.min() + xs.max()) * 0.5
    cy = float(ys.min() + ys.max()) * 0.5
    bw = max(16.0, float(xs.max() - xs.min()))
    bh = max(16.0, float(ys.max() - ys.min()))
    return (cx, cy, bw, bh), m.astype(np.float32)


def _affine_align(im, src_box, dst_box, t):
    sx, sy, sw, sh = src_box
    dx, dy, dw, dh = dst_box
    tx = sx + (dx - sx) * t
    ty = sy + (dy - sy) * t
    tw = max(16.0, sw + (dw - sw) * t)
    th = max(16.0, sh + (dh - sh) * t)
    scale_x = tw / max(16.0, sw)
    scale_y = th / max(16.0, sh)
    inv_sx = 1.0 / max(0.35, min(2.8, scale_x))
    inv_sy = 1.0 / max(0.35, min(2.8, scale_y))
    # Ánh xạ ngược (dst → src) cho PIL.Image.transform(AFFINE)
    a = inv_sx
    c = sx - tx * inv_sx
    e = inv_sy
    f = sy - ty * inv_sy
    return im.transform(im.size, Image.Transform.AFFINE, (a, 0.0, c, 0.0, e, f), resample=Image.Resampling.BILINEAR)


def _morph_silhouette_blend(prev, img, p):
    """Khớp vị trí/cỡ hình bóng giữa 2 khung rồi trộn theo mặt nạ hình bóng (tất định)."""
    p_rgb = prev.convert("RGB")
    n_rgb = img.convert("RGB")
    if p_rgb.size != n_rgb.size:
        p_rgb = p_rgb.resize(n_rgb.size, Image.Resampling.BILINEAR)
    b0, m0 = _subject_bbox_and_mask(p_rgb)
    b1, m1 = _subject_bbox_and_mask(n_rgb)
    p_warp = _affine_align(p_rgb, b0, b1, p)
    n_warp = _affine_align(n_rgb, b1, b0, 1.0 - p)
    a0 = np.asarray(p_warp, dtype=np.float32)
    a1 = np.asarray(n_warp, dtype=np.float32)
    sil = np.clip((1.0 - p) * m0 + p * m1, 0.0, 1.0)[..., None]
    # Vùng hình bóng hoà sớm và đậm hơn vùng nền để mắt bám đúng hình biến đổi
    w_fg = np.clip(p * 1.15 - 0.08, 0.0, 1.0)
    alpha = sil * w_fg + (1.0 - sil) * p
    out = np.clip(a0 * (1.0 - alpha) + a1 * alpha, 0, 255).astype(np.uint8)
    return Image.fromarray(out)
