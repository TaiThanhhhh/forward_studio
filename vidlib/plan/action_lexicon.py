"""PHẦN D2 — Từ điển động tác (`config/action_lexicon.json`) và kiểm QA VÀNG `clip_fallback`."""

import os
import re

from ..common import ROOT, load_json
from ..qa.types import Check

LEXICON_PATH = os.path.join(ROOT, "config", "action_lexicon.json")


def load_lexicon():
    return (load_json(LEXICON_PATH, {}) or {}).get("actions") or {}


def available_mixamo_clips(mixamo_dir=None):
    """Quét thư mục cục bộ `assets/lib/mixamo/` (gitignore, chủ kênh tự tải — không bao giờ commit)."""
    base = mixamo_dir or os.path.join(ROOT, "assets", "lib", "mixamo")
    if not os.path.isdir(base):
        return {}
    found = {}
    for dp, _dn, fn in os.walk(base):
        for f in fn:
            if f.lower().endswith((".glb", ".gltf", ".fbx")):
                stem = re.sub(r"[^a-z0-9]+", "", os.path.splitext(f)[0].lower())
                found[stem] = os.path.join(dp, f)
    return found


def lookup_actions_in_text(text):
    """Trả về danh sách tên động tác khớp trong câu lời đọc (theo `config/action_lexicon.json`)."""
    low = str(text or "").lower()
    acts = load_lexicon()
    hits = []
    for name, spec in acts.items():
        kws = spec.get("keywords") or [name]
        if any(re.search(rf"\b{re.escape(str(kw).lower())}\b", low) for kw in kws):
            hits.append(name)
    return hits


def resolve_action(action_name, mixamo_clips=None):
    """Giải một động tác: ưu tiên clip Mixamo cục bộ → dự phòng gait/cử chỉ thủ tục (báo `clip_fallback`)."""
    acts = load_lexicon()
    spec = acts.get(str(action_name or "").lower())
    if not spec:
        return None
    clips = available_mixamo_clips() if mixamo_clips is None else mixamo_clips
    m_name = str(spec.get("mixamo_clip") or "")
    m_key = re.sub(r"[^a-z0-9]+", "", m_name.lower())
    clip_path = clips.get(m_key) if m_key else None
    return {
        "action": action_name,
        "mixamo_clip": m_name,
        "clip_path": clip_path,
        "use_mixamo": bool(clip_path),
        "clip_fallback": not bool(clip_path),
        "procedural_gait": spec.get("procedural_gait") or "idle",
        "pose": spec.get("pose"),
        "gesture": spec.get("gesture"),
        "rig2d_action": spec.get("rig2d_action") or "idle",
        "stride_m": float(spec.get("stride_m") or 0.0),
    }


def stride_matched_distance(stride_m, dur_sec, cadence_hz=1.8):
    """Tính quãng đường tịnh tiến khớp độ dài bước của clip/gait để chân không trượt."""
    if stride_m <= 0 or dur_sec <= 0:
        return 0.0
    return round(float(stride_m) * float(cadence_hz) * float(dur_sec), 3)


def check_clip_fallback(csb, mixamo_clips=None):
    """QA VÀNG `clip_fallback`: báo các hành động 3D đang dùng gait/cử chỉ thủ tục do chưa có file Mixamo cục bộ."""
    clips = available_mixamo_clips() if mixamo_clips is None else mixamo_clips
    fallbacks = []
    for sh in (csb or {}).get("shots") or []:
        sid = sh.get("id", "?")
        for act in lookup_actions_in_text(sh.get("vo") or ""):
            r = resolve_action(act, mixamo_clips=clips)
            if r and r["clip_fallback"]:
                fallbacks.append(f"{sid}:{act}")
    ok = not fallbacks
    return Check(
        id="clip_fallback",
        label_vi="clip Mixamo dự phòng thủ tục (clip_fallback)",
        severity="green" if ok else "yellow",
        value="đủ clip Mixamo" if ok else f"{len(fallbacks)} động tác dùng thủ tục: {', '.join(fallbacks[:4])}",
        limit="có clip Mixamo cục bộ trong assets/lib/mixamo/ (không bắt buộc)",
        ok=ok,
        detail=", ".join(fallbacks),
    )
