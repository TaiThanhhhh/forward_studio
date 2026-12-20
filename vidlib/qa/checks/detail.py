"""PHẦN T8 — Chỉ số QA cho ngôn ngữ thiết kế `detail_set` (dark mode `detail_dark` và bản sáng `detail_bright`).

Đo trực tiếp trên khung ảnh + storyboard:
1. `empty_void` (VÀNG): vùng vừa gần đen (< 14) VỪA không có cạnh/chi tiết (> 35%). Ở dark mode, vùng tối có chi tiết
   tường module vẫn đọc được thì KHÔNG tính là mảng đen trống.
2. `flat_set` / `clutter` (VÀNG): mật độ cạnh nền nằm trong dải [lo, hi] ([0.018, 0.22]).
3. `actor_separation` (VÀNG): tách sáng + tách màu (deltaE) giữa nhân vật và nền (dark mode: nhân vật phải sáng hơn nền).
4. `set_ink` (VÀNG): kiểm có nét mực trên nền set.
5. `crushed_blacks` (VÀNG): vùng shadow bị dìm đen (luma ≤ 4) trên histogram.
6. `floating_actor` (VÀNG): kiểm nhân vật trong storyboard có ít nhất 1 điểm tiếp xúc set + bóng đổ tiếp xúc.
7. So khung mẫu nội bộ `assets/style_frames/detail_set/` bằng H7 với `ignore_brightness=True`.
"""

import os

import cv2
import numpy as np
from PIL import Image

from ...common import ROOT, load_json
from .. import lightcheck
from ..types import Check
from . import style_drift

CFG_PATH = os.path.join(ROOT, "config", "detail_set.json")
DETAIL_STYLE_DIR = os.path.join(ROOT, "assets", "style_frames", "detail_set")


def _thresholds():
    return (load_json(CFG_PATH, {}) or {}).get("qa_thresholds") or {}


def measure_detail_frame(img, mask=None, *, mode="detail_dark", cfg=None):
    """Đo toàn bộ chỉ số T8 cho 1 khung hình."""
    th = dict(_thresholds())
    if cfg:
        th.update(cfg)
    if isinstance(img, (str, os.PathLike)):
        im = Image.open(img).convert("RGB")
    else:
        im = img.convert("RGB")
    rgb = np.asarray(im, dtype=np.float32)
    u8 = np.clip(rgb, 0, 255).astype(np.uint8)
    luma = 0.2126 * rgb[..., 0] + 0.7152 * rgb[..., 1] + 0.0722 * rgb[..., 2]
    h, w = luma.shape

    if mask is not None:
        if isinstance(mask, (str, os.PathLike)):
            mask = Image.open(mask).convert("L")
        if isinstance(mask, Image.Image):
            mask = mask.convert("L").resize((w, h), Image.Resampling.NEAREST)
        m_arr = np.asarray(mask)
        fg = (m_arr > 127) if m_arr.ndim == 2 else (m_arr.mean(axis=-1) > 127)
    else:
        fg = lightcheck._auto_mask(luma)
    bg = ~fg

    # Cạnh chi tiết (dùng ngưỡng nhạy đủ đọc chi tiết tường ở dark mode)
    gray = cv2.cvtColor(u8, cv2.COLOR_RGB2GRAY)
    edges = cv2.Canny(gray, 28, 85) > 0
    # Vùng lân cận có chi tiết (giãn cạnh 9×9 px để vùng tường module tối có nét không bị đếm là void)
    ker = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))
    near_detail = cv2.dilate(edges.astype(np.uint8), ker) > 0

    void_luma = float(th.get("empty_void_luma_max", 14.0))
    empty_void_ratio = float(((luma < void_luma) & (~near_detail)).mean())

    bg_edge_density = float(edges[bg].mean()) if bg.any() else float(edges.mean())

    # Nét mực trên set: cạnh mạnh tại các điểm tối hơn lân cận
    blur_g = cv2.GaussianBlur(gray.astype(np.float32), (5, 5), 0)
    dark_stroke = (gray.astype(np.float32) < blur_g - 5.0) & edges
    set_ink_ratio = float(dark_stroke[bg].mean()) if bg.any() else float(dark_stroke.mean())

    # Tách sáng & DeltaE (CIE Lab) giữa nhân vật và nền
    lab = cv2.cvtColor(u8, cv2.COLOR_RGB2LAB).astype(np.float32)
    fg_luma = float(np.median(luma[fg])) if fg.any() else 0.0
    bg_luma = float(np.median(luma[bg])) if bg.any() else 0.0
    luma_delta = fg_luma - bg_luma
    if fg.any() and bg.any():
        fg_lab = np.median(lab[fg], axis=0)
        bg_lab = np.median(lab[bg], axis=0)
        delta_e = float(np.linalg.norm(fg_lab - bg_lab))
    else:
        delta_e = 0.0

    # Vùng shadow bị dìm đen (crushed blacks) trên histogram
    crushed_thr = float(th.get("crushed_black_luma_max", 4.0))
    crushed_ratio = float((luma <= crushed_thr).mean())

    is_dark = str(mode or "detail_dark").lower() != "detail_bright"
    void_ok = empty_void_ratio <= float(th.get("empty_void_max_ratio", 0.35))
    lo_edge = float(th.get("bg_edge_density_min", 0.018))
    hi_edge = float(th.get("bg_edge_density_max", 0.22))
    flat_set = bg_edge_density < lo_edge
    clutter = bg_edge_density > hi_edge
    sep_luma_min = float(th.get("actor_bg_luma_delta_min", 14.0))
    sep_de_min = float(th.get("actor_bg_delta_e_min", 12.0))
    actor_sep_ok = (
        (luma_delta >= sep_luma_min and delta_e >= sep_de_min)
        if is_dark else (abs(luma_delta) >= sep_luma_min * 0.7 or delta_e >= sep_de_min)
    )
    ink_ok = set_ink_ratio >= float(th.get("set_ink_edge_min", 0.012))
    crushed_ok = crushed_ratio <= float(th.get("crushed_black_max_ratio", 0.14))

    return {
        "mode": mode,
        "empty_void_ratio": round(empty_void_ratio, 4),
        "empty_void_ok": void_ok,
        "bg_edge_density": round(bg_edge_density, 4),
        "flat_set": flat_set,
        "clutter": clutter,
        "fg_luma": round(fg_luma, 1),
        "bg_luma": round(bg_luma, 1),
        "luma_delta": round(luma_delta, 1),
        "delta_e": round(delta_e, 1),
        "actor_separation_ok": actor_sep_ok,
        "set_ink_ratio": round(set_ink_ratio, 4),
        "set_ink_ok": ink_ok,
        "crushed_black_ratio": round(crushed_ratio, 4),
        "crushed_black_ok": crushed_ok,
    }


def check_floating_actors(csb):
    """PHẦN T4 + T8: QA VÀNG `floating_actor` khi shot có nhân vật nhưng thiếu điểm tiếp xúc set + bóng đổ."""
    valid_contacts = set((load_json(CFG_PATH, {}) or {}).get("character_framing", {}).get("valid_contacts") or (
        "handrail", "strap", "chair", "wall_pod", "floor", "desk", "bench", "counter", "bed", "ground",
    ))
    floating = []
    for sh in (csb or {}).get("shots") or []:
        if not isinstance(sh, dict):
            continue
        sid = sh.get("id", "?")
        P = ((sh.get("code") or {}).get("params") or {})
        if P.get("inside_view") or str(P.get("set") or "") in ("black", "inside_body"):
            continue
        for pr in P.get("props") or []:
            if not isinstance(pr, dict) or pr.get("role") == "dressing":
                continue
            pt = str(pr.get("type") or "").lower()
            if pt not in ("creature", "adult", "kid", "mannequin", "human3d"):
                continue
            contact = str(pr.get("contact") or "").lower()
            has_contact = (
                contact in valid_contacts
                or bool(pr.get("ride_of"))
                or bool(pr.get("on"))
                or bool(pr.get("attach"))
            )
            has_shadow = pr.get("contact_shadow", True) is not False
            if not has_contact or not has_shadow:
                floating.append(f"{sid}/{pr.get('id') or pt}")
    ok = not floating
    return Check(
        id="floating_actor",
        label_vi="nhân vật bám set & bóng tiếp xúc (floating_actor)",
        severity="green" if ok else "yellow",
        value="đạt" if ok else f"{len(floating)} nhân vật lơ lửng: {', '.join(floating[:4])}",
        limit="≥ 1 điểm tiếp xúc set + bóng tiếp xúc",
        ok=ok,
        detail=", ".join(floating),
    )


def check_detail_frames(frames, *, csb=None, mode="detail_dark", style_dir=None):
    """Chạy toàn bộ cổng QA T8 cho danh sách khung + storyboard → `(checks: list[Check], metrics: list[dict])`."""
    metrics = [measure_detail_frame(f, mode=mode) for f in (frames or [])]
    if not metrics:
        return ([check_floating_actors(csb)] if csb else []), []

    void_bad = [i for i, m in enumerate(metrics) if not m["empty_void_ok"]]
    flat_bad = [i for i, m in enumerate(metrics) if m["flat_set"]]
    sep_bad = [i for i, m in enumerate(metrics) if not m["actor_separation_ok"]]
    ink_bad = [i for i, m in enumerate(metrics) if not m["set_ink_ok"]]
    crush_bad = [i for i, m in enumerate(metrics) if not m["crushed_black_ok"]]

    mean_void = round(sum(m["empty_void_ratio"] for m in metrics) / len(metrics), 3)
    mean_edge = round(sum(m["bg_edge_density"] for m in metrics) / len(metrics), 4)
    mean_de = round(sum(m["delta_e"] for m in metrics) / len(metrics), 1)
    mean_crush = round(sum(m["crushed_black_ratio"] for m in metrics) / len(metrics), 3)

    checks = [
        Check(
            id="empty_void",
            label_vi="mảng đen trống không chi tiết (empty_void)",
            severity="green" if not void_bad else "yellow",
            value=f"TB {mean_void * 100:.1f}%",
            limit="≤ 35% (vùng tối có chi tiết set không tính)",
            ok=not void_bad,
        ),
        Check(
            id="flat_set",
            label_vi="mật độ chi tiết nền set (flat_set)",
            severity="green" if not flat_bad else "yellow",
            value=f"cạnh nền TB {mean_edge * 100:.2f}%",
            limit="trong dải [1.8%, 22%]",
            ok=not flat_bad,
        ),
        Check(
            id="actor_separation",
            label_vi="tách sáng & màu nhân vật khỏi nền (actor_separation)",
            severity="green" if not sep_bad else "yellow",
            value=f"ΔE TB {mean_de:.1f}",
            limit="ΔE ≥ 12 và nhân vật sáng hơn nền ở dark mode",
            ok=not sep_bad,
        ),
        Check(
            id="set_ink",
            label_vi="nét mực trên bề mặt set (set_ink)",
            severity="green" if not ink_bad else "yellow",
            value="đạt" if not ink_bad else f"{len(ink_bad)} khung thiếu nét mực set",
            limit="có nét mực phân lớp trên set",
            ok=not ink_bad,
        ),
        Check(
            id="crushed_blacks",
            label_vi="shadow dìm đen (crushed_blacks)",
            severity="green" if not crush_bad else "yellow",
            value=f"TB {mean_crush * 100:.1f}%",
            limit="≤ 14% điểm ảnh luma ≤ 4",
            ok=not crush_bad,
        ),
    ]
    if csb is not None:
        checks.append(check_floating_actors(csb))

    # H7 so ngôn ngữ thiết kế với khung mẫu detail_set (bỏ qua chênh độ sáng sáng↔tối)
    sd_chk = style_drift.check_style_drift(
        frames[:4],
        frames_dir=style_dir or DETAIL_STYLE_DIR,
        ignore_brightness=True,
    )
    checks.append(sd_chk)
    return checks, metrics
