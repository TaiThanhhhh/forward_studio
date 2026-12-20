"""PHẦN H1 — Chấm bố cục từng shot trên bản nháp (`vidlib/qa/checks/composition.py`).

Đo trực tiếp trên khung ảnh RGB + mặt nạ vật chính (pass ID hoặc tách tự động từ `lightcheck`):
1. Điểm nhìn (rule-of-thirds hoặc chính giữa có chủ đích).
2. Khoảng trống trên đầu (headroom) & khoảng trống hướng nhìn/chạy (lookroom).
3. Vùng trống phụ đề (Zone C 67%..90% chiều cao).
4. Squint test: thu nhỏ, chuyển xám, làm mờ → vật chính vẫn tách khỏi nền.
5. Một điểm nhìn (saliency): đỉnh phụ ngoài vật chính quá mạnh → VÀNG `competing_focus`.
6. Độ rối nền (edge density ngoài vật chính) → VÀNG `clutter`.
7. Hình bóng (silhouette): vật chính đọc được khi chỉ còn bóng đen.
Hook (C01) dưới ngưỡng → ĐỎ. Mỗi lỗi kèm gợi ý sửa cụ thể tiếng Việt.
"""

import os

import cv2
import numpy as np
from PIL import Image

from ...common import ROOT, load_json
from .. import lightcheck
from ..types import Check

CFG_PATH = os.path.join(ROOT, "config", "art_direction.json")


def composition_cfg():
    data = load_json(CFG_PATH, {}) or {}
    return dict(data.get("composition") or {})


def _load_rgb_mask(img, mask=None):
    if isinstance(img, (str, os.PathLike)):
        im = Image.open(img).convert("RGB")
    else:
        im = img.convert("RGB")
    rgb = np.asarray(im, dtype=np.float32)
    luma = 0.2126 * rgb[..., 0] + 0.7152 * rgb[..., 1] + 0.0722 * rgb[..., 2]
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
        fg = lightcheck._auto_mask(luma)
        mask_src = "auto"
    return rgb, luma, fg, mask_src


def _squint_contrast(luma, fg, cfg):
    sz = cfg.get("squint_size") or [64, 114]
    sw, sh = max(16, int(sz[0])), max(16, int(sz[1]))
    k = int(cfg.get("squint_blur_k") or 5)
    if k % 2 == 0:
        k += 1
    small = cv2.resize(luma.astype(np.float32), (sw, sh), interpolation=cv2.INTER_AREA)
    blurred = cv2.GaussianBlur(small, (k, k), 0)
    fg_s = cv2.resize(fg.astype(np.uint8), (sw, sh), interpolation=cv2.INTER_NEAREST) > 0
    bg_s = ~fg_s
    if not fg_s.any() or not bg_s.any():
        return 0.0
    return float(abs(float(np.mean(blurred[fg_s])) - float(np.mean(blurred[bg_s]))))


def _saliency_and_clutter(rgb, luma, fg):
    h, w = luma.shape
    u8 = np.clip(luma, 0, 255).astype(np.uint8)
    edges = cv2.Canny(u8, 60, 150) > 0
    bg = ~fg
    bg_edge_density = float(edges[bg].mean()) if bg.any() else 0.0

    # Bản đồ độ nổi bật đơn giản: độ tương phản cục bộ + biên + độ bão hoà màu
    blur = cv2.GaussianBlur(luma, (0, 0), sigmaX=max(3.0, min(h, w) * 0.02))
    local_contrast = np.abs(luma - blur)
    mx = np.max(rgb, axis=-1)
    mn = np.min(rgb, axis=-1)
    sat = (mx - mn) / np.maximum(1.0, mx) * 80.0
    edge_blur = cv2.GaussianBlur(edges.astype(np.float32) * 100.0, (0, 0), sigmaX=max(2.0, min(h, w) * 0.01))
    sal = 0.50 * local_contrast + 0.30 * edge_blur + 0.20 * sat
    sal_smooth = cv2.GaussianBlur(sal.astype(np.float32), (0, 0), sigmaX=max(4.0, min(h, w) * 0.025))

    fg_peak = float(np.percentile(sal_smooth[fg], 95)) if fg.any() else 0.0
    bg_peak = float(np.percentile(sal_smooth[bg], 99)) if bg.any() else 0.0
    competing_ratio = (bg_peak / max(1e-3, fg_peak)) if fg_peak > 1e-3 else (1.0 if bg_peak > 5.0 else 0.0)
    return bg_edge_density, competing_ratio


def _silhouette_readability(fg, cfg):
    h, w = fg.shape
    area = float(fg.mean())
    if area < 1e-4:
        return 0.0, 0.0
    u8 = (fg.astype(np.uint8) * 255)
    cnts, _ = cv2.findContours(u8, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not cnts:
        return 0.0, 0.0
    main = max(cnts, key=cv2.contourArea)
    c_area = float(cv2.contourArea(main))
    perim = float(cv2.arcLength(main, True))
    compactness = (4.0 * np.pi * c_area) / max(1.0, perim * perim)
    # Tỉ lệ phần chính so với tổng foreground (hình bóng rõ = 1 khối mạch lạc, không vụn)
    coherence = c_area / max(1.0, float(fg.sum()))
    min_a = float(cfg.get("silhouette_min_area") or 0.025)
    max_a = float(cfg.get("silhouette_max_area") or 0.78)
    min_c = float(cfg.get("silhouette_compactness_min") or 0.08)
    ok_area = min_a <= area <= max_a
    score = 0.0
    if ok_area:
        score = min(1.0, 0.5 * min(1.0, compactness / max(0.05, min_c * 2.0)) + 0.5 * coherence)
    return round(float(score), 3), round(float(compactness), 3)


def measure_composition(
    img,
    mask=None,
    *,
    shot_id="C01",
    center_ok=True,
    facing_dir=0,
    is_hook=False,
    cfg=None,
):
    """Đo bố cục 1 khung ảnh → dict điểm, cờ lỗi và gợi ý sửa cụ thể."""
    c = dict(composition_cfg())
    if cfg:
        c.update(cfg)
    rgb, luma, fg, mask_src = _load_rgb_mask(img, mask=mask)
    h, w = luma.shape
    issues = []

    ys, xs = np.where(fg)
    if len(xs) == 0:
        return {
            "shot_id": shot_id,
            "mask_source": mask_src,
            "score": 0.0,
            "is_hook": bool(is_hook),
            "focal_xy": [0.5, 0.5],
            "headroom": 1.0,
            "lookroom": 0.5,
            "caption_overlap": 0.0,
            "squint_contrast": 0.0,
            "competing_ratio": 1.0,
            "bg_edge_density": 0.0,
            "silhouette_score": 0.0,
            "issues": [{
                "code": "empty_subject",
                "severity": "red" if is_hook else "yellow",
                "msg": "không tìm thấy vật chính trên khung",
                "fix_hint": "đưa vật chính vào khung hoặc tăng ánh sáng/rim tách nền",
            }],
        }

    cx = float(np.mean(xs)) / max(1, w)
    cy = float(np.mean(ys)) / max(1, h)
    top_y = float(np.min(ys)) / max(1, h)
    left_x = float(np.min(xs)) / max(1, w)
    right_x = float(np.max(xs)) / max(1, w)

    # 1. Điểm nhìn: 1/3 (0.333, 0.667) hoặc chính giữa có chủ đích
    thirds_tol = float(c.get("thirds_tol") or 0.12)
    center_tol = float(c.get("center_tol") or 0.08)
    on_thirds = min(abs(cx - 1 / 3), abs(cx - 2 / 3)) <= thirds_tol or min(abs(cy - 1 / 3), abs(cy - 2 / 3)) <= thirds_tol
    on_center = abs(cx - 0.5) <= center_tol and abs(cy - 0.45) <= 0.16
    focal_ok = on_thirds or (center_ok and on_center)
    if not focal_ok:
        issues.append({
            "code": "focal_placement",
            "severity": "yellow",
            "msg": f"điểm nhìn ({cx:.2f}, {cy:.2f}) lệch quy tắc 1/3 và tâm có chủ đích",
            "fix_hint": "dời máy nhẹ để đưa vật chính về trục 1/3 hoặc tâm khung",
        })

    # 2. Headroom & Lookroom
    headroom = top_y
    hr_min = float(c.get("headroom_min") or 0.06)
    hr_max = float(c.get("headroom_max") or 0.30)
    if headroom < hr_min:
        issues.append({
            "code": "tight_headroom",
            "severity": "yellow",
            "msg": f"headroom quá sát ({headroom * 100:.0f}% < {hr_min * 100:.0f}%)",
            "fix_hint": "nâng góc máy hoặc lùi máy 10% để chừa khoảng thở trên đầu",
        })
    elif headroom > hr_max:
        issues.append({
            "code": "excess_headroom",
            "severity": "yellow",
            "msg": f"headroom quá thừa ({headroom * 100:.0f}% > {hr_max * 100:.0f}%)",
            "fix_hint": "hạ góc máy hoặc đổi lens dài hơn để nhân vật đầy khung",
        })

    lookroom = 1.0 - right_x if facing_dir > 0 else (left_x if facing_dir < 0 else min(left_x, 1.0 - right_x))
    lr_min = float(c.get("lookroom_min") or 0.14)
    if facing_dir != 0 and lookroom < lr_min:
        side = "phải" if facing_dir > 0 else "trái"
        issues.append({
            "code": "tight_lookroom",
            "severity": "yellow",
            "msg": f"thiếu khoảng trống hướng nhìn phía {side} ({lookroom * 100:.0f}%)",
            "fix_hint": f"pan máy về phía {side} để mở hướng nhìn/chạy cho nhân vật",
        })

    # 3. Vùng trống phụ đề (Zone C)
    band = c.get("caption_band_y") or [0.67, 0.90]
    y0, y1 = int(round(h * float(band[0]))), int(round(h * float(band[1])))
    cap_overlap = float(fg[y0:y1, :].mean()) if y1 > y0 else 0.0
    cap_max = float(c.get("caption_overlap_max") or 0.12)
    if cap_overlap > cap_max:
        issues.append({
            "code": "caption_band_crowded",
            "severity": "yellow",
            "msg": f"vật chính tràn vùng phụ đề ({cap_overlap * 100:.0f}%)",
            "fix_hint": "nâng vị trí vật chính hoặc tăng footroom để vùng phụ đề thoáng",
        })

    # 4. Squint test
    squint = _squint_contrast(luma, fg, c)
    sq_min = float(c.get("squint_contrast_min") or 18.0)
    if squint < sq_min:
        issues.append({
            "code": "squint_fail",
            "severity": "red" if is_hook else "yellow",
            "msg": f"squint test thấp ({squint:.1f} < {sq_min:.0f})",
            "fix_hint": "thêm đèn rim sáng hoặc tăng tách sáng giữa vật chính và nền",
        })

    # 5 & 6. Saliency (competing_focus) + Clutter
    bg_edge, comp_ratio = _saliency_and_clutter(rgb, luma, fg)
    comp_max = float(c.get("competing_focus_ratio") or 0.85)
    clutter_max = float(c.get("clutter_bg_edge_max") or 0.18)
    if comp_ratio > comp_max:
        issues.append({
            "code": "competing_focus",
            "severity": "yellow",
            "msg": f"đỉnh nổi bật phụ ngoài vật chính mạnh ({comp_ratio:.2f} > {comp_max:.2f})",
            "fix_hint": "giảm sáng/tương phản vật nền và kéo điểm nhấn về vật chính",
        })
    if bg_edge > clutter_max:
        issues.append({
            "code": "clutter",
            "severity": "yellow",
            "msg": f"nền rối quá nhiều cạnh ({bg_edge * 100:.1f}% > {clutter_max * 100:.0f}%)",
            "fix_hint": "bớt vật nền phía sau vật chính hoặc tăng độ mờ hậu cảnh (DOF)",
        })

    # 7. Silhouette
    sil_score, sil_comp = _silhouette_readability(fg, c)
    if sil_score < 0.35:
        issues.append({
            "code": "weak_silhouette",
            "severity": "yellow",
            "msg": f"hình bóng khó đọc (silhouette={sil_score:.2f})",
            "fix_hint": "đổi góc máy 3/4 hoặc tách tay/đồ vật khỏi thân để hình bóng rõ",
        })

    # Tổng hợp điểm 0..1
    penalties = {
        "focal_placement": 0.12,
        "tight_headroom": 0.12,
        "excess_headroom": 0.10,
        "tight_lookroom": 0.12,
        "caption_band_crowded": 0.12,
        "squint_fail": 0.25,
        "competing_focus": 0.15,
        "clutter": 0.15,
        "weak_silhouette": 0.15,
    }
    score = max(0.0, round(1.0 - sum(penalties.get(i["code"], 0.1) for i in issues), 3))
    hook_min = float(c.get("hook_score_min") or 0.65)
    shot_min = float(c.get("shot_score_min") or 0.55)
    if is_hook and score < hook_min:
        issues.append({
            "code": "hook_composition_low",
            "severity": "red",
            "msg": f"bố cục hook {shot_id} dưới ngưỡng ({score:.2f} < {hook_min:.2f})",
            "fix_hint": "dời máy cận/rõ hơn, thêm rim sáng và dọn sạch nền quanh vật chính",
        })

    return {
        "shot_id": shot_id,
        "mask_source": mask_src,
        "score": score,
        "threshold": hook_min if is_hook else shot_min,
        "ok": score >= (hook_min if is_hook else shot_min),
        "is_hook": bool(is_hook),
        "focal_xy": [round(cx, 3), round(cy, 3)],
        "headroom": round(headroom, 3),
        "lookroom": round(lookroom, 3),
        "caption_overlap": round(cap_overlap, 3),
        "squint_contrast": round(squint, 1),
        "competing_ratio": round(comp_ratio, 3),
        "bg_edge_density": round(bg_edge, 4),
        "silhouette_score": sil_score,
        "silhouette_compactness": sil_comp,
        "issues": issues,
    }


def check_composition_frames(frame_items, cfg=None):
    """Chạy chấm bố cục cho danh sách shot:
    `frame_items`: list[{shot_id, img, mask?, is_hook?, center_ok?, facing_dir?}].
    Trả về `(checks: list[Check], reports: list[dict])`.
    """
    reports = []
    competing_shots, clutter_shots, hook_fails, low_shots = [], [], [], []
    for idx, it in enumerate(frame_items or []):
        sid = str(it.get("shot_id") or f"C{idx + 1:02d}")
        is_hook = bool(it.get("is_hook", idx == 0 or sid == "C01"))
        rep = measure_composition(
            it["img"],
            mask=it.get("mask"),
            shot_id=sid,
            center_ok=bool(it.get("center_ok", True)),
            facing_dir=int(it.get("facing_dir", 0)),
            is_hook=is_hook,
            cfg=cfg,
        )
        reports.append(rep)
        codes = {i["code"] for i in rep["issues"]}
        if "competing_focus" in codes:
            competing_shots.append(sid)
        if "clutter" in codes:
            clutter_shots.append(sid)
        if is_hook and (not rep["ok"] or any(i["severity"] == "red" for i in rep["issues"])):
            hook_fails.append(f"{sid} ({rep['score']:.2f})")
        elif not rep["ok"]:
            low_shots.append(f"{sid} ({rep['score']:.2f})")

    avg_score = round(sum(r["score"] for r in reports) / max(1, len(reports)), 3) if reports else 1.0
    checks = [
        Check(
            id="composition",
            label_vi="bố cục & squint test (composition)",
            severity="red" if hook_fails else ("yellow" if low_shots else "green"),
            value=f"TB {avg_score:.2f}" + (f" · hook lỗi: {', '.join(hook_fails)}" if hook_fails else ""),
            limit="hook ≥ 0.65 (ĐỎ), shot ≥ 0.55 (VÀNG)",
            ok=not hook_fails and not low_shots,
            detail="; ".join(
                f"{r['shot_id']}: {r['issues'][0]['fix_hint']}"
                for r in reports if r["issues"]
            )[:300],
        ),
        Check(
            id="competing_focus",
            label_vi="một điểm nhìn (competing_focus)",
            severity="green" if not competing_shots else "yellow",
            value="đạt" if not competing_shots else f"{len(competing_shots)} shot: {', '.join(competing_shots[:4])}",
            limit="đỉnh nổi bật chính trùng vật chính",
            ok=not competing_shots,
            detail=", ".join(competing_shots),
        ),
        Check(
            id="clutter",
            label_vi="độ rối nền (clutter)",
            severity="green" if not clutter_shots else "yellow",
            value="đạt" if not clutter_shots else f"{len(clutter_shots)} shot: {', '.join(clutter_shots[:4])}",
            limit="mật độ cạnh nền ≤ ngưỡng",
            ok=not clutter_shots,
            detail=", ".join(clutter_shots),
        ),
    ]
    return checks, reports
