"""Vòng 28 (WP-2) — Đo chất lượng ánh sáng trên frame đã dựng (`vidlib/lightcheck.py`).

Đo 4 chỉ số thật từ ảnh RGB (+ mặt nạ vật hero từ pass id/màu phẳng của engine three.js nếu có):
1. Độ tối nền (`bg_black_ratio`, `bg_luma_median`) — kiểm đạt `black_min` của style.
2. Độ tương phản vật hero / nền (`hero_bg_contrast`, `hero_luma_p75`).
3. Độ sáng viền rim (`rim_luma`, `rim_lift`) đo đúng trên dải viền mặt nạ vật hero.
4. Vùng cháy sáng (`clipped_pct` — % điểm ảnh ≥ 250 cả 3 kênh).

Vào `qareport` mức VÀNG (cảnh báo, không chặn cứng xuất bản).
"""
import json
import os

import cv2
import numpy as np
from PIL import Image

from .. import textstyle
from ..common import ffbin
from .types import Check


def _subtitle_keep_mask(h, w):
    """Mặt nạ bỏ dải phụ đề dưới khung (67%–90% chiều cao) khi đo độ đầy khung."""
    keep = np.ones((h, w), dtype=bool)
    y0, y1 = int(round(h * 0.67)), int(round(h * 0.90))
    if y1 > y0:
        keep[y0:y1, :] = False
    return keep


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


def _edge_clip_ratio(fg, ignore_subtitle_band=True):
    """Đo tỉ lệ hàng vùng thân (15%..67% chiều cao) mà foreground dính sát biên trái/phải (bị cắt mép)."""
    h, w = fg.shape
    y0 = int(round(h * 0.15))
    y1 = int(round(h * (0.67 if ignore_subtitle_band else 0.90)))
    if y1 <= y0 or w < 8:
        return 0.0
    band = fg[y0:y1, :]
    left_touch = band[:, :3].any(axis=1)
    right_touch = band[:, -3:].any(axis=1)
    # Chỉ coi là cắt mép nhân vật/vật chính khi không phủ tràn toàn màn hình (không phải nền sáng toàn khung)
    row_cov = band.mean(axis=1)
    left_clip = left_touch & (row_cov < 0.85)
    right_clip = right_touch & (row_cov < 0.85)
    return float(max(left_clip.mean(), right_clip.mean()))


def measure_frame(img, mask=None, black_min=0.35, max_void=0.60, ignore_subtitle_band=False):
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
    if ignore_subtitle_band:
        keep = _subtitle_keep_mask(h, w)
        void_ratio = float(((luma < 40.0) & bg)[keep].mean())
        fill_hero_area = float(fg[keep].mean())
    else:
        void_ratio = float(((luma < 40.0) & bg).mean())
        fill_hero_area = hero_area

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
    edge_clip = _edge_clip_ratio(fg, ignore_subtitle_band=ignore_subtitle_band)

    return {
        "mask_source": mask_src,
        "bg_black_ratio": round(dark_px, 3),
        "black_min": round(float(black_min), 3),
        "max_void": round(float(max_void), 3),
        "void_ratio": round(void_ratio, 3),
        "fill_hero_area": round(fill_hero_area, 3),
        "edge_clip_ratio": round(edge_clip, 3),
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
    if mask_im is not None and mask_im.size != rgb_im.size:       # Z4 siêu mẫu: mặt nạ lấy từ canvas gốc to hơn
        mask_im = mask_im.resize(rgb_im.size, Image.Resampling.LANCZOS)
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
        rgb_im.save(os.path.join(out_dir, f"f{frame:04d}_beauty.jpg"), quality=94)
        if mask_im is not None:
            mask_im.save(os.path.join(out_dir, f"f{frame:04d}_mask.png"))
    return rgb_im, mask_im


def _sid_at_time(t_sec, segments, fps=30.0):
    if not segments:
        return None
    for seg in segments:
        t0 = float(seg.get("start_f", 0)) / fps
        t1 = t0 + float(seg.get("n", 0)) / fps
        if t0 - 1e-6 <= t_sec <= t1 + 1e-6:
            return seg.get("sid")
    return segments[-1].get("sid")


def measure_video(mp4_path, style=None, sample_fps=0.5, segments=None, black_min_override=None):
    """Lấy mẫu khung hình đều từ MP4 cuối rồi tính trung vị các chỉ số ánh sáng & độ đầy khung cho qareport."""
    import subprocess  # noqa: PLC0415

    black_min = 0.35
    max_void = 0.60
    hero_min = 0.20          # PHẦN M7: look tối giản khai `hero_min` thấp hơn trong style (khoảng trống là chủ ý)
    if style:
        try:
            st = textstyle.load_style(style) or {}
            black_min = float(st.get("black_min") or 0.35)
            max_void = float(st.get("max_void") or 0.60)
            hero_min = float(st.get("hero_min") or 0.20)
        except Exception:  # noqa: BLE001
            black_min = 0.35
            max_void = 0.60
    if black_min_override is not None:
        black_min = float(black_min_override)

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
    by_shot = {}
    for i in range(n):
        arr = np.frombuffer(raw[i * stride:(i + 1) * stride], np.uint8).reshape(h, w, 3)
        r = measure_frame(
            Image.fromarray(arr, "RGB"), mask=None,
            black_min=black_min, max_void=max_void, ignore_subtitle_band=True,
        )
        t_sec = (i + 0.5) / max(sample_fps, 1e-6)
        sid = _sid_at_time(t_sec, segments) or f"@{t_sec:.1f}s"
        r["sid"] = sid
        rows.append(r)
        by_shot.setdefault(sid, []).append(r)

    med = lambda k: round(float(np.median([r[k] for r in rows])), 3)  # noqa: E731
    hero_areas = [r["fill_hero_area"] for r in rows]
    low_hero_share = round(float(np.mean([a < hero_min * 0.6 for a in hero_areas])), 3)

    shot_scores = []
    for sid, srows in by_shot.items():
        sv = float(np.median([x["void_ratio"] for x in srows]))
        sh = float(np.median([x["fill_hero_area"] for x in srows]))
        ec = float(np.median([x.get("edge_clip_ratio", 0.0) for x in srows]))
        shot_scores.append({"sid": sid, "void_ratio": round(sv, 3), "hero_area": round(sh, 3), "edge_clip": round(ec, 3)})
    shot_scores.sort(key=lambda x: (-x["void_ratio"], x["hero_area"]))

    first_sid = (segments[0].get("sid") if segments else None) or (rows[0].get("sid") if rows else None)
    hook_rows = by_shot.get(first_sid, []) if first_sid else []
    hook_metrics = None
    if hook_rows:
        hook_metrics = {
            "sid": first_sid,
            "void_ratio": round(float(np.median([x["void_ratio"] for x in hook_rows])), 3),
            "hero_area": round(float(np.median([x["fill_hero_area"] for x in hook_rows])), 3),
            "edge_clip": round(float(np.median([x.get("edge_clip_ratio", 0.0) for x in hook_rows])), 3),
        }

    return {
        "samples": n,
        "black_min": black_min,
        "max_void": max_void,
        "hero_min": hero_min,
        "bg_black_ratio": med("bg_black_ratio"),
        "void_ratio": med("void_ratio"),
        "hero_area": round(float(np.median(hero_areas)), 3),
        "low_hero_share": low_hero_share,
        "worst_shots": shot_scores[:3],
        "hook_metrics": hook_metrics,
        "bg_luma_median": round(float(np.median([r["bg_luma_median"] for r in rows])), 1),
        "hero_bg_contrast": round(float(np.median([r["hero_bg_contrast"] for r in rows])), 1),
        "rim_luma": round(float(np.median([r["rim_luma"] for r in rows])), 1),
        "rim_lift": round(float(np.median([r["rim_lift"] for r in rows])), 1),
        "clipped_pct": round(float(np.max([r["clipped_pct"] for r in rows])), 4),
    }


def frame_fill_check(m):
    """Kiểm QA `frame_fill` (mức VÀNG, chưa chặn):
    - Trung vị void_ratio > max_void (mặc định 60%)
    - HOẶC trung vị hero_area < 20%
    - HOẶC > 30% số khung có hero_area < 12%
    """
    if not m:
        return Check(
            id="frame_fill",
            label_vi="độ đầy khung (frame_fill)",
            severity="yellow",
            value="không đo được",
            limit="khoảng trống ≤ 60% · vật chính ≥ 20% khung",
            ok=None,
        )
    void_r = float(m.get("void_ratio", 0.0))
    max_v = float(m.get("max_void", 0.60))
    hero_a = float(m.get("hero_area", m.get("fill_hero_area", 0.0)))
    low_share = float(m.get("low_hero_share", 0.0))
    h_min = float(m.get("hero_min", 0.20))
    bad = (void_r > max_v + 1e-6) or (hero_a < h_min - 1e-6) or (low_share > 0.30 + 1e-6)
    worst = m.get("worst_shots") or []
    worst_str = ""
    if worst:
        worst_str = " · tệ nhất: " + ", ".join(
            f"{w['sid']} ({w['void_ratio']:.0%} trống/{w['hero_area']:.0%} vật)" for w in worst[:3]
        )
    val = f"khoảng trống {void_r:.0%} (giới hạn {max_v:.0%}) · vật chính {hero_a:.0%} khung{worst_str}"
    return Check(
        id="frame_fill",
        label_vi="độ đầy khung (frame_fill)",
        severity="yellow" if bad else "green",
        value=val,
        limit=f"khoảng trống ≤ {max_v:.0%} · vật chính ≥ {h_min:.0%} khung · ≤ 30% khung < {h_min * 0.6:.0%}",
        ok=None if bad else True,
    )


def _hook_allows_edge_fg(csb):
    shots = (csb or {}).get("shots") or []
    if not shots or not isinstance(shots[0], dict):
        return False
    s0 = shots[0]
    p = (s0.get("code") or {}).get("params") or {}
    if s0.get("edge_foreground") or p.get("edge_foreground"):
        return True
    return any(
        isinstance(pr, dict) and (pr.get("edge_foreground") or pr.get("foreground_edge"))
        for pr in (p.get("props") or [])
    )


def subject_edge_clip(work_dir, sid, width=1080, pad=6):
    """Tỉ lệ khung mà hộp bao NHÂN VẬT/VẬT CHÍNH (engine `subject_boxes`, story_film) chạm mép trái/phải; None khi thiếu.

    Vòng 2 tuần 27: mặt nạ Otsu trên video cuối coi cả phố có đèn/cây bày biện là "vật chính" → báo cắt mép 42–80 %
    trong khi người chạy nằm gọn giữa khung. Có hộp bao thật từ engine thì đo trên hộp bao."""
    mp = os.path.join(work_dir or "", "code", str(sid), "meta.json")
    if not work_dir or not os.path.exists(mp):
        return None
    try:
        with open(mp, encoding="utf-8") as fh:
            boxes = [b.get("box") for b in (json.load(fh).get("subject_boxes") or []) if isinstance(b, dict)]
    except (OSError, ValueError):
        return None
    boxes = [b for b in boxes if isinstance(b, list) and len(b) == 4]
    if not boxes:
        return None
    return round(sum(1 for b in boxes if b[0] <= pad or b[2] >= width - pad) / len(boxes), 3)


def hook_frame_fill_check(m, csb=None, blocking=False):
    """PHẦN A2 — Kiểm riêng shot hook (C01): frame_fill và nhân vật bị cắt mép ở hook thành ĐỎ khi bật visual_fix_a."""
    hm = (m or {}).get("hook_metrics")
    if not hm:
        return Check(
            id="hook_frame_fill",
            label_vi="độ đầy khung & nhân vật shot hook (hook_frame_fill)",
            severity="green",
            value="không có mẫu shot hook",
            limit="shot hook: trống ≤ 60% · vật chính ≥ 20% · không cắt mép nhân vật",
            ok=True,
        )
    max_v = float(m.get("max_void", 0.60))
    vr = float(hm.get("void_ratio", 0.0))
    ha = float(hm.get("hero_area", 0.0))
    ec = float(hm.get("edge_clip", 0.0))
    h_min = float(m.get("hero_min", 0.20))
    allow_edge = _hook_allows_edge_fg(csb)
    issues = []
    if vr > max_v + 1e-6:
        issues.append(f"trống {vr:.0%} > {max_v:.0%}")
    if ha < h_min - 1e-6:
        issues.append(f"vật chính {ha:.0%} < {h_min:.0%}")
    if not allow_edge and ec >= 0.25:
        issues.append(f"nhân vật/vật chính chạm cắt mép ({ec:.0%})")
    sid = hm.get("sid", "C01")
    if issues:
        val = f"{sid}: " + " · ".join(issues)
        return Check(
            id="hook_frame_fill",
            label_vi="độ đầy khung & nhân vật shot hook (hook_frame_fill)",
            severity="red" if blocking else "yellow",
            value=val,
            limit=f"shot hook: trống ≤ {max_v:.0%} · vật chính ≥ {h_min:.0%} · mép cắt < 25%",
            ok=False if blocking else None,
        )
    return Check(
        id="hook_frame_fill",
        label_vi="độ đầy khung & nhân vật shot hook (hook_frame_fill)",
        severity="green",
        value=f"{sid}: đạt (trống {vr:.0%} · vật chính {ha:.0%} · mép {ec:.0%})",
        limit=f"shot hook: trống ≤ {max_v:.0%} · vật chính ≥ {h_min:.0%} · mép cắt < 25%",
        ok=True,
    )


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
