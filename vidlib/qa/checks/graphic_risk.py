"""PHẦN F4 (cờ `graphic_gate`) — QA `graphic_risk`: rủi ro hình y khoa/đồ hoạ với kiếm tiền & giới hạn độ tuổi.

Mức mặc định `clinical` (config/graphic_levels.json). Đo:
  - sắc đỏ máu bão hoà (tỉ lệ điểm ảnh) trên khung lấy mẫu của video, khung 0 và ảnh bìa;
  - cận cảnh vết thương (shot có decal vết thương + máy cận ECU/macro) dài > 1,5 s;
  - từ khoá/prop vi phạm (eye puncture, trẻ em bị thương, máu phun/vũng máu) trong storyboard.
Thân video → VÀNG (ok=None). Thumbnail hoặc khung 0 có máu / vết thương / cắt mổ lộ nội tạng → ĐỎ (ok=False, chặn).
"""
import json
import os
import subprocess

import numpy as np

from ...core.common import ROOT
from ..types import Check

LABEL = "rủi ro hình đồ hoạ / y khoa (graphic_risk)"
_CFG = {}


def load_levels():
    if not _CFG:
        with open(os.path.join(ROOT, "config", "graphic_levels.json"), encoding="utf-8") as fh:
            _CFG.update(json.load(fh))
    return _CFG


def level_rules(cfg=None, level=None):
    cfg = cfg or load_levels()
    return (cfg.get("levels") or {}).get(level or cfg.get("default_level") or "clinical") or {}


def enabled(csb, ms_cfg):
    return bool((csb or {}).get("graphic_gate") or (ms_cfg or {}).get("graphic_gate"))


# ------------------------------------------------------------------ đo điểm ảnh
def blood_share(img, cfg=None):
    """Tỉ lệ điểm ảnh đỏ máu bão hoà (HSV) trong khung."""
    cfg = cfg or load_levels()
    bc = cfg.get("blood_color") or {}
    a = np.asarray(img.convert("RGB"), dtype=np.float32) / 255.0
    mx, mn = a.max(axis=2), a.min(axis=2)
    v = mx
    s = np.where(mx > 1e-6, (mx - mn) / np.maximum(mx, 1e-6), 0.0)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    d = np.maximum(mx - mn, 1e-6)
    hue = np.where(mx == r, ((g - b) / d) % 6.0, np.where(mx == g, (b - r) / d + 2.0, (r - g) / d + 4.0)) * 60.0
    dist = np.minimum(hue, 360.0 - hue)
    v0, v1 = bc.get("v_range", [0.15, 0.72])
    m = (dist <= bc.get("hue_deg_max_from_red", 14)) & (s >= bc.get("s_min", 0.6)) & (v >= v0) & (v <= v1)
    return float(m.mean())


def sample_video(video, out_dir, cfg=None):
    """Khung lấy mẫu đều (sample_fps) + khung 0 → (danh sách (t, đường dẫn), đường dẫn khung 0)."""
    cfg = cfg or load_levels()
    w, h = cfg.get("sample_size") or [270, 480]
    os.makedirs(out_dir, exist_ok=True)
    f0 = os.path.join(out_dir, "frame0.jpg")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", video, "-frames:v", "1", "-vf", f"scale={w}:{h}", f0], check=False)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", video, "-vf", f"fps={cfg.get('sample_fps', 2.0)},scale={w}:{h}",
                    os.path.join(out_dir, "s%04d.jpg")], check=False)
    fps = float(cfg.get("sample_fps", 2.0))
    frames = sorted(f for f in os.listdir(out_dir) if f.startswith("s") and f.endswith(".jpg"))
    return [((i + 0.5) / fps, os.path.join(out_dir, f)) for i, f in enumerate(frames)], (f0 if os.path.exists(f0) else None)


# ------------------------------------------------------------------ storyboard
def _params(shot):
    return ((shot or {}).get("code") or {}).get("params") or {}


def _ecu_moves():
    try:
        with open(os.path.join(ROOT, "config", "camera_moves.json"), encoding="utf-8") as fh:
            return {k for k, v in (json.load(fh).get("moves") or {}).items() if v.get("ecu")}
    except (OSError, ValueError):
        return set()


def _shot_text(shot):
    prm = _params(shot)
    bits = [str(shot.get("vo") or ""), str(shot.get("text") or "")]
    for p in prm.get("props") or []:
        if isinstance(p, dict):
            bits += [str(p.get(k) or "") for k in ("type", "id", "label", "text", "recipe_name")]
            bits += [str(a.get("action") or "") for a in p.get("prop_actions") or [] if isinstance(a, dict)]
    bits += [str(d.get("kind") or "") for d in prm.get("decals") or [] if isinstance(d, dict)]
    return " ".join(bits).lower()


def shot_issues(shot, cfg=None, rules=None, ecu=None):
    """Vấn đề của một shot: (danh sách mô tả VÀNG, có-hình-đồ-hoạ-cho-bìa?)."""
    cfg = cfg or load_levels()
    rules = rules or level_rules(cfg)
    ecu = _ecu_moves() if ecu is None else ecu
    prm = _params(shot)
    out = []
    text = _shot_text(shot)
    for key, terms in (cfg.get("forbidden_terms") or {}).items():
        flag = "forbid_blood_pool_or_spray" if key in ("blood_spray", "blood_pool") else f"forbid_{key}"
        if rules.get(flag, True) is False:
            continue
        hit = next((t for t in terms if t in text), None)
        if hit:
            out.append(f"cấm '{key}' ('{hit}')")
    wound = [d for d in prm.get("decals") or [] if isinstance(d, dict)
             and d.get("kind") in set(cfg.get("wound_decal_kinds") or [])]
    cam = prm.get("camera")
    close = ((isinstance(cam, dict) and cam.get("move") in ecu) or shot.get("shot_size") in cfg.get("closeup_shot_sizes", [])
             or prm.get("shot_size") in cfg.get("closeup_shot_sizes", []))
    sec = float(shot.get("target_sec") or 0)
    if wound and close and sec > float(rules.get("wound_closeup_max_sec", 1.5)):
        out.append(f"cận cảnh vết thương {sec:.1f}s > {rules.get('wound_closeup_max_sec', 1.5)}s")
    if rules.get("forbid_injured_child", True) and wound:
        kids = {str(p.get("id")) for p in prm.get("props") or [] if isinstance(p, dict)
                and (str(p.get("type") or "").lower() in set(cfg.get("child_types") or [])
                     or str(p.get("age_band") or "").lower() == "child")}
        if kids and any(str(d.get("of")) in kids for d in wound):
            out.append("trẻ em bị thương thấy rõ (decal vết thương trên nhân vật trẻ em)")
    graphic = (any(d.get("kind") in set(cfg.get("cover_graphic_decal_kinds") or []) for d in wound)
               or any(r.get("type") in set(cfg.get("cover_graphic_reveals") or []) for r in prm.get("reveals") or []
                      if isinstance(r, dict))
               or any(prm.get(k) for k in cfg.get("cover_graphic_params") or [])
               or bool(out and any(s.startswith("cấm") for s in out)))
    return out, graphic


def cover_shot_id(csb):
    """Shot nguồn của bìa chính (thumbnail.variants[].frame.shot) — None nếu bìa không lấy từ shot."""
    from ..retention import cover_pick  # noqa: PLC0415
    v, _ = cover_pick(csb or {})
    fr = (v or {}).get("frame") if isinstance(v, dict) else None
    return fr.get("shot") if isinstance(fr, dict) else None


# ------------------------------------------------------------------ kiểm chính
def check_graphic_risk(csb, samples=None, frame0=None, cover_images=None, cfg=None, level=None):
    """samples: [(t, ảnh)] của video; frame0: ảnh khung 0; cover_images: ảnh bìa. Ảnh = đường dẫn hoặc PIL.Image."""
    from PIL import Image  # noqa: PLC0415
    cfg = cfg or load_levels()
    rules = level_rules(cfg, level)
    ecu = _ecu_moves()

    def _img(x):
        return Image.open(x) if isinstance(x, str) else x

    reds, yellows = [], []
    shots = [s for s in (csb or {}).get("shots") or [] if isinstance(s, dict)]
    cov_sid = cover_shot_id(csb)
    wound_kinds = set(cfg.get("wound_decal_kinds") or [])

    def _has_wound(sh):
        return any(isinstance(d, dict) and d.get("kind") in wound_kinds for d in _params(sh).get("decals") or [])

    hook_wound = bool(shots) and _has_wound(shots[0])
    cover_wound = any(_has_wound(s) for s in shots if cov_sid and s.get("id") == cov_sid)
    for i, sh in enumerate(shots):
        iss, graphic = shot_issues(sh, cfg, rules, ecu)
        yellows += [f"{sh.get('id')}: {x}" for x in iss]
        if rules.get("forbid_graphic_on_frame0_or_thumbnail", True) and graphic:
            if i == 0:
                reds.append(f"khung 0 ({sh.get('id')}) có vết thương/cắt mổ/hình cấm")
            if cov_sid and sh.get("id") == cov_sid:
                reds.append(f"bìa lấy từ {cov_sid} có vết thương/cắt mổ/hình cấm")
    body_max = float(cfg.get("blood_share_body_yellow", 0.18))
    cover_max = float(cfg.get("blood_share_cover_red", 0.03))
    worst = (0.0, None)
    for t, im in samples or []:
        b = blood_share(_img(im), cfg)
        if b > worst[0]:
            worst = (b, t)
    if worst[0] > body_max:
        yellows.append(f"đỏ máu {worst[0]:.0%} khung tại {worst[1]:.1f}s (> {body_max:.0%})")
    # Màu đỏ thẫm một mình chưa chắc là máu (tường/tim cách điệu) → VÀNG "soi bằng mắt"; kèm decal vết thương ở đúng
    # shot khung 0 / shot làm bìa → ĐỎ.
    if frame0 is not None:
        b0 = blood_share(_img(frame0), cfg)
        if b0 > cover_max:
            msg = f"khung 0 đỏ máu {b0:.1%} (> {cover_max:.0%})"
            (reds if hook_wound else yellows).append(msg + ("" if hook_wound else " — soi bằng mắt"))
    for p in cover_images or []:
        bc = blood_share(_img(p), cfg)
        if bc > cover_max:
            msg = f"bìa {os.path.basename(p) if isinstance(p, str) else 'ảnh'} đỏ máu {bc:.1%} (> {cover_max:.0%})"
            (reds if cover_wound else yellows).append(msg + ("" if cover_wound else " — soi bằng mắt"))
    if reds:
        ok, val = False, "; ".join(reds[:3])
    elif yellows:
        ok, val = None, "; ".join(yellows[:4])
    else:
        ok, val = True, f"đạt (mức {level or cfg.get('default_level', 'clinical')}, đỏ máu tối đa {worst[0]:.1%})"
    return Check(id="graphic_risk", label_vi=LABEL, severity="green" if ok else ("red" if ok is False else "yellow"),
                 value=val, limit="thân video VÀNG; thumbnail/khung 0 có hình đồ hoạ → ĐỎ",
                 detail=" | ".join(reds + yellows), ok=ok)


def cover_paths(proj, thumbs=None):
    """Ảnh bìa: out/cover-9x16.jpg + mọi đường dẫn ảnh có thật trong kết quả thumbs.make_all()."""
    out = []
    p = os.path.join(proj, "out", "cover-9x16.jpg")
    if os.path.exists(p):
        out.append(p)
    for row in thumbs or []:
        if isinstance(row, dict):
            for v in row.values():
                if isinstance(v, str) and v.lower().endswith((".jpg", ".png")) and os.path.exists(v) and v not in out:
                    out.append(v)
    return out
