"""Vòng 28 (WP-2) — Đo chất lượng ánh sáng trên frame đã dựng (`vidlib/lightcheck.py`).

Đo 4 chỉ số thật từ ảnh RGB (+ mặt nạ vật hero từ pass id/màu phẳng của engine three.js nếu có):
1. Độ tối nền (`bg_black_ratio`, `bg_luma_median`) — kiểm đạt `black_min` của style.
2. Độ tương phản vật hero / nền (`hero_bg_contrast`, `hero_luma_p75`).
3. Độ sáng viền rim (`rim_luma`, `rim_lift`) đo đúng trên dải viền mặt nạ vật hero.
4. Vùng cháy sáng (`clipped_pct` — % điểm ảnh ≥ 250 cả 3 kênh).

Vào `qareport` mức VÀNG (cảnh báo, không chặn cứng xuất bản).
"""
import os

import cv2
import numpy as np
from PIL import Image

from .. import textstyle
from ..common import ffbin


def _luma(rgb):
    return 0.2126 * rgb[..., 0] + 0.7152 * rgb[..., 1] + 0.0722 * rgb[..., 2]


def _auto_mask(luma):
    """Tách mặt nạ tiền cảnh khi không có pass mask phẳng từ engine (dùng ngưỡng nền + Otsu)."""
    u8 = np.clip(luma, 0, 255).astype(np.uint8)
    thr, _ = cv2.threshold(u8, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    cut = max(22, int(thr * 0.7))
    mask = (u8 >= cut).astype(np.uint8)
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, k)
    return mask > 0


def measure_frame(img, mask=None, black_min=0.35):
    """Đo 1 ảnh PIL / đường dẫn ảnh (+ mặt nạ hero PIL/ndarray tuỳ chọn) → dict số liệu thật."""
    if isinstance(img, (str, os.PathLike)):
        img = Image.open(img).convert("RGB")
    else:
        img = img.convert("RGB")
    rgb = np.asarray(img, dtype=np.float32)
    luma = _luma(rgb)
    h, w = luma.shape

    if mask is not None:
        if isinstance(mask, (str, os.PathLike)):
            mask = Image.open(mask).convert("L")
        if isinstance(mask, Image.Image):
            mask = mask.convert("L").resize((w, h), Image.Resampling.NEAREST)
        m_arr = np.asarray(mask)
        fg = (m_arr > 127) if m_arr.ndim == 2 else (m_arr.mean(axis=-1) > 127)
        mask_src = "id_pass"
    else:
        fg = _auto_mask(luma)
        mask_src = "auto"

    bg = ~fg
    dark_px = float((luma < 32.0).mean())
    bg_luma_med = float(np.median(luma[bg])) if bg.any() else float(np.median(luma))
    hero_area = float(fg.mean())

    if fg.any():
        hero_luma = luma[fg]
        hero_med = float(np.median(hero_luma))
        hero_p75 = float(np.percentile(hero_luma, 75))
        # Dải viền rim: vành biên rộng ~6 px quanh ranh giới mặt nạ vật hero
        fg_u8 = fg.astype(np.uint8)
        bw = max(3, int(round(min(h, w) * 0.008)))
        ker = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (bw * 2 + 1, bw * 2 + 1))
        ero = cv2.erode(fg_u8, ker)
        dil = cv2.dilate(fg_u8, ker)
        rim_band = ((fg_u8 - ero) > 0) | ((dil - fg_u8) > 0)
        interior = ero > 0
        rim_luma = float(np.percentile(luma[rim_band], 80)) if rim_band.any() else hero_p75
        int_luma = float(np.median(luma[interior])) if interior.any() else hero_med
        rim_lift = rim_luma - int_luma
    else:
        hero_med, hero_p75, rim_luma, int_luma, rim_lift = 0.0, 0.0, 0.0, 0.0, 0.0

    contrast = max(0.0, hero_p75 - bg_luma_med)
    clipped = float(((rgb[..., 0] >= 250) & (rgb[..., 1] >= 250) & (rgb[..., 2] >= 250)).mean())

    return {
        "mask_source": mask_src,
        "bg_black_ratio": round(dark_px, 3),
        "black_min": round(float(black_min), 3),
        "bg_luma_median": round(bg_luma_med, 1),
        "hero_area": round(hero_area, 3),
        "hero_luma_median": round(hero_med, 1),
        "hero_luma_p75": round(hero_p75, 1),
        "hero_bg_contrast": round(contrast, 1),
        "rim_luma": round(rim_luma, 1),
        "rim_lift": round(rim_lift, 1),
        "clipped_pct": round(clipped, 4),
    }


def render_with_mask(job_path, frame=0, out_dir=None):
    """Dựng 1 frame ảnh thật + mặt nạ phẳng vật hero (window.renderMask) bằng Edge headless để đo rim chính xác."""
    from playwright.sync_api import sync_playwright  # noqa: PLC0415

    from .. import coderender  # noqa: PLC0415

    c = coderender.cfg()
    with coderender.serve() as port:
        url = coderender.url_for(port, job_path)
        with sync_playwright() as pw:
            b, pg, _gl = coderender._open(pw, url, c["channel"], c["gpu"])
            try:
                pg.evaluate(f"window.renderFrame({int(frame)})")
                rgb_b64 = pg.evaluate("window.outCanvas.toDataURL('image/png').split(',')[1]")
                has_mask = pg.evaluate("typeof window.renderMask === 'function'")
                mask_b64 = None
                if has_mask:
                    pg.evaluate(f"window.renderMask({int(frame)})")
                    mask_b64 = pg.evaluate("document.getElementById('c').toDataURL('image/png').split(',')[1]")
            finally:
                b.close()

    import base64  # noqa: PLC0415
    import io  # noqa: PLC0415

    rgb_im = Image.open(io.BytesIO(base64.b64decode(rgb_b64))).convert("RGB")
    mask_im = Image.open(io.BytesIO(base64.b64decode(mask_b64))).convert("L") if mask_b64 else None
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
        rgb_im.save(os.path.join(out_dir, f"f{frame:04d}_beauty.jpg"), quality=94)
        if mask_im is not None:
            mask_im.save(os.path.join(out_dir, f"f{frame:04d}_mask.png"))
    return rgb_im, mask_im


def measure_video(mp4_path, style=None, sample_fps=0.5):
    """Lấy mẫu khung hình đều từ MP4 cuối rồi tính trung vị các chỉ số ánh sáng cho qareport."""
    import subprocess  # noqa: PLC0415

    black_min = 0.35
    if style:
        try:
            black_min = float((textstyle.load_style(style) or {}).get("black_min") or 0.35)
        except Exception:  # noqa: BLE001
            black_min = 0.35

    w, h = 270, 480
    raw = subprocess.run(
        [ffbin("ffmpeg"), "-v", "error", "-i", mp4_path, "-vf", f"fps={sample_fps},scale={w}:{h}",
         "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
        capture_output=True,
    ).stdout
    stride = w * h * 3
    n = len(raw) // stride
    if n < 1:
        return None
    rows = []
    for i in range(n):
        arr = np.frombuffer(raw[i * stride:(i + 1) * stride], np.uint8).reshape(h, w, 3)
        rows.append(measure_frame(Image.fromarray(arr, "RGB"), mask=None, black_min=black_min))
    med = lambda k: round(float(np.median([r[k] for r in rows])), 3)  # noqa: E731
    return {
        "samples": n,
        "black_min": black_min,
        "bg_black_ratio": med("bg_black_ratio"),
        "bg_luma_median": round(float(np.median([r["bg_luma_median"] for r in rows])), 1),
        "hero_bg_contrast": round(float(np.median([r["hero_bg_contrast"] for r in rows])), 1),
        "rim_luma": round(float(np.median([r["rim_luma"] for r in rows])), 1),
        "rim_lift": round(float(np.median([r["rim_lift"] for r in rows])), 1),
        "clipped_pct": round(float(np.max([r["clipped_pct"] for r in rows])), 4),
    }


def verdict(m):
    """(chuỗi mô tả tiếng Việt, đạt?) — vào qareport mức VÀNG khi có vấn đề ánh sáng."""
    if not m:
        return ("không đo được", None)
    issues = []
    if m["bg_black_ratio"] < m.get("black_min", 0.35):
        issues.append(f"nền đen {m['bg_black_ratio']:.0%} < {m['black_min']:.0%}")
    if m["hero_bg_contrast"] < 24.0:
        issues.append(f"tương phản vật/nền thấp ({m['hero_bg_contrast']:.0f}/255)")
    if m["rim_luma"] < 28.0:
        issues.append(f"viền rim tối ({m['rim_luma']:.0f}/255)")
    if m["clipped_pct"] > 0.04:
        issues.append(f"cháy sáng {m['clipped_pct']:.1%}")
    summary = (
        f"nền đen {m['bg_black_ratio']:.0%} · tương phản {m['hero_bg_contrast']:.0f} · "
        f"rim {m['rim_luma']:.0f} (nâng {m['rim_lift']:+.0f}) · cháy {m['clipped_pct']:.1%}"
    )
    if issues:
        return ("; ".join(issues) + f" — ({summary})", False)
    return (f"đạt — {summary}", True)


def measure_shot_consistency(mp4_path, segments):
    """Vòng 28 (WP-5a): đo lệch độ sáng trung bình và nhiệt màu (R/B) giữa các shot liền nhau."""
    import subprocess  # noqa: PLC0415

    if not segments or len(segments) < 2:
        return None
    w, h = 160, 284
    stats = []
    for seg in segments:
        if seg.get("sid") == "OUTRO":
            continue
        t_mid = (float(seg.get("start_f", 0)) + float(seg.get("n", 30)) * 0.5) / 30.0
        raw = subprocess.run(
            [ffbin("ffmpeg"), "-v", "error", "-ss", f"{t_mid:.3f}", "-i", mp4_path,
             "-frames:v", "1", "-vf", f"scale={w}:{h}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
            capture_output=True,
        ).stdout
        if len(raw) < w * h * 3:
            continue
        arr = np.frombuffer(raw[:w * h * 3], np.uint8).reshape(h, w, 3).astype(np.float32)
        luma = float(np.mean(0.2126 * arr[..., 0] + 0.7152 * arr[..., 1] + 0.0722 * arr[..., 2]))
        lit = arr[(arr.max(axis=-1) > 18)]
        warmth = float(np.mean((lit[:, 0] - lit[:, 2]) / (lit.sum(axis=-1) + 1.0))) if len(lit) >= 20 else 0.0
        stats.append({"sid": seg["sid"], "luma": round(luma, 1), "warmth": round(warmth, 3)})
    jumps = []
    for a, b in zip(stats, stats[1:]):
        dl = abs(b["luma"] - a["luma"])
        dw = abs(b["warmth"] - a["warmth"])
        if dl > 55.0 or dw > 0.35:
            jumps.append({"pair": f"{a['sid']}→{b['sid']}", "dluma": round(dl, 1), "dwarmth": round(dw, 3)})
    return {"shots": stats, "jumps": jumps, "ok": not jumps}


def consistency_verdict(c):
    if not c:
        return ("không đủ shot", None)
    if c.get("jumps"):
        top = ", ".join(f"{j['pair']} (ΔL={j['dluma']}, ΔT={j['dwarmth']})" for j in c["jumps"][:3])
        return (f"{len(c['jumps'])} cặp shot nhảy sáng/nhiệt màu: {top}", None)
    return (f"đồng nhất ({len(c['shots'])} shot)", True)
