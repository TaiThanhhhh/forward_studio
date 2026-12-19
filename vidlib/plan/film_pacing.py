"""PHẦN E6 — Nhịp và nguyên nhân–hậu quả kiểu phim (cờ `film_pacing` hoặc `film_look`).

Chạy trong storyboard.normalize sau beat_director (D4) và segment_look (E1):
  - Shot đoạn `film_day`: gợi ý độ dài 1.5–3.0 s (`pace_hint_sec` khi lệch) và đánh dấu `cut_on_action: true`
    (hành động bắt đầu trước khi cắt vào và tiếp sau khi cắt ra) khi shot có hành động.
  - Động từ nguyên nhân trong câu VO (config/film_pacing.json → causes: chà, rửa, rót, đốt, chạm, uống, chạy…) →
    shot NGAY SAU phải có hậu quả thấy được (đổi trạng thái, decal lan, cơ quan đổi màu, sim bọt/nước, nhân vật phản
    ứng, hoặc reveal). Thiếu → tự điền theo `auto` của động từ, ghi vào `storyboard["auto_beats"]`.
  - QA VÀNG `effect_missing` (đăng ký trong vidlib/qa/runner.py khi cờ bật): còn nguyên nhân nào không có hậu quả.
Toàn bộ động từ / hậu quả là dữ liệu trong config; ở đây chỉ có luật chung.
"""

import os
import re

from ..common import ROOT, load_json
from ..qa.types import Check

CFG_PATH = os.path.join(ROOT, "config", "film_pacing.json")
CHAR_TYPES = ("creature", "card2d", "mannequin", "human3d", "runner3d", "adult", "kid", "horse", "dog", "cat")


def load_config():
    return load_json(CFG_PATH, {}) or {}


def _sim_actions():
    acts = (load_json(os.path.join(ROOT, "config", "prop_actions.json"), {}) or {}).get("actions") or {}
    return {k for k, v in acts.items() if isinstance(v, dict) and (v.get("kind") == "sim" or v.get("sim_kind"))}


def _params(sh):
    code = sh.get("code") if isinstance(sh, dict) else None
    return code.get("params") if isinstance(code, dict) and isinstance(code.get("params"), dict) else None


def _is_char(pr):
    return isinstance(pr, dict) and str(pr.get("type") or "").lower() in CHAR_TYPES


def find_causes(vo_text, cfg=None):
    """[(cause_name, word)] theo thứ tự xuất hiện trong câu VO."""
    cfg = cfg or load_config()
    toks = re.findall(r"[a-z']+", str(vo_text or "").lower())
    out, seen = [], set()
    for t in toks:
        for name, spec in (cfg.get("causes") or {}).items():
            if name in seen:
                continue
            if t in [str(w).lower() for w in spec.get("words") or []]:
                out.append((name, t))
                seen.add(name)
    return out


def visible_effects(sh, cfg=None, sim_names=None):
    """Tập loại hậu quả thấy được trong một shot: state | decal | organ | sim | reaction | reveal."""
    cfg = cfg or load_config()
    sim_names = sim_names if sim_names is not None else _sim_actions()
    p = _params(sh)
    if not p:
        return set()
    eff = set()
    state_keys = set(cfg.get("state_keys") or [])
    if p.get("decals"):
        eff.add("decal")
    if p.get("reveals"):
        eff.add("reveal")
    for pr in p.get("props") or []:
        if not isinstance(pr, dict):
            continue
        for a in pr.get("prop_actions") or []:
            if isinstance(a, dict) and str(a.get("action") or a.get("name") or "").lower() in sim_names:
                eff.add("sim")
        keys = [k for k in pr.get("keys") or [] if isinstance(k, dict)]
        if str(pr.get("type") or "").lower() == "body" and (keys or pr.get("organ_color") or pr.get("state")):
            eff.add("organ")
        if _is_char(pr) and (any("expr" in k for k in keys) or pr.get("gestures")):
            eff.add("reaction")
        if any(state_keys & set(k) for k in keys[1:]) or pr.get("do"):
            eff.add("state")
    return eff


def _auto_fill(sh, cause, spec, sid):
    """Điền hậu quả mặc định của động từ vào shot; trả mô tả auto_beat hoặc None nếu shot không có gì để gắn."""
    p = _params(sh)
    if p is None:
        return None
    props = p.get("props") if isinstance(p.get("props"), list) else []
    chars = [pr for pr in props if _is_char(pr)]
    objs = [pr for pr in props if isinstance(pr, dict) and not _is_char(pr)]
    a = spec.get("auto") or {}
    kind = a.get("kind")
    u = 0.12
    beat = {"shot": sid, "kind": "effect_auto", "cause": cause, "u": u, "reason": "cause verb needs a visible effect"}
    if kind == "reaction":
        if not chars:
            kind = "prop_action"
            a = {"action": "pulse"}
        else:
            ch = chars[0]
            ch.setdefault("keys", []).append({"u": u, "expr": a.get("expr", "shock"), "hold_frames": 7})
            if a.get("gesture"):
                ch.setdefault("gestures", []).append({"name": a["gesture"], "u": u, "hold_frames": 7})
            return {**beat, "target": ch.get("id", "char"), "action": f"react_{a.get('expr', 'shock')}"}
    target = (objs or chars or [None])[0]
    if target is None:
        return None
    tid = target.get("id")
    if kind == "decal":
        if not tid:
            return None
        d = {"kind": a.get("decal", "dirt"), "of": tid, "u0": u, "u1": min(0.9, u + 0.6)}
        if a.get("mode") == "dissolve":                         # vết có sẵn rồi tan dần (rửa sạch)
            d.update(spread_from=0.35, spread_to=0.0)
        else:                                                   # vết lan ra (cháy, bẩn bám)
            d.update(spread_from=0.0, spread_to=0.35)
        p.setdefault("decals", []).append(d)
        if a.get("also"):
            target.setdefault("prop_actions", []).append({"action": a["also"], "u": u})
        return {**beat, "target": tid, "action": f"decal_{d['kind']}"}
    if kind == "reveal":
        if not tid:
            return None
        rv = {"type": a.get("type", "cut_reveal"), "of": tid, "u": [u, 0.8]}
        if a.get("tool"):
            rv["tool"] = a["tool"]
        p.setdefault("reveals", []).append(rv)
        return {**beat, "target": tid, "action": rv["type"]}
    target.setdefault("prop_actions", []).append({"action": a.get("action", "pulse"), "u": u})
    return {**beat, "target": tid or target.get("type", "prop"), "action": a.get("action", "pulse")}


def _effect_shot(shots, i):
    """Shot phải mang hậu quả: shot ngay sau nếu là cảnh 3D có props; shot cuối / sau là cảnh 2D (fork, bảng) → chính nó."""
    if i + 1 < len(shots):
        p = _params(shots[i + 1])
        if p is not None and p.get("props"):
            return shots[i + 1]
    return shots[i]


def apply_film_pacing(sb):
    """Áp nhịp phim + luật nguyên nhân→hậu quả lên storyboard (idempotent).
    Ghi `sb['auto_beats']` và `sb['_effect_report']`."""
    if not isinstance(sb, dict) or sb.get("_film_paced"):
        return sb
    cfg = load_config()
    lo, hi = (cfg.get("shot_sec") or [1.5, 3.0])[:2]
    sims = _sim_actions()
    shots = [s for s in sb.get("shots") or [] if isinstance(s, dict)]
    beats = sb.setdefault("auto_beats", [])
    report = []
    for i, sh in enumerate(shots):
        sid = sh.get("id", "?")
        p = _params(sh)
        # 1. nhịp đoạn film_day
        if p is not None and str(p.get("segment_look") or sh.get("segment_look") or "") == "film_day":
            sec = float(sh.get("target_sec") or 0) or None
            if sec is not None and not (lo <= sec <= hi):
                sh["pace_hint_sec"] = round(min(hi, max(lo, sec)), 2)
                beats.append({"shot": sid, "kind": "pacing", "u": 0.0, "suggest_sec": sh["pace_hint_sec"],
                              "reason": f"film_day shot {sec:.1f}s ngoài {lo}–{hi}s"})
            has_action = any(isinstance(pr, dict) and (pr.get("prop_actions") or pr.get("gestures") or pr.get("gait")
                                                       or len(pr.get("keys") or []) > 1)
                             for pr in p.get("props") or [])
            if cfg.get("cut_on_action", True) and has_action:
                sh["cut_on_action"] = True
        # 2. nguyên nhân trong VO → hậu quả ở shot sau (shot cuối: chính nó)
        causes = find_causes(sh.get("vo"), cfg)
        if not causes:
            continue
        nxt = _effect_shot(shots, i)
        for cause, word in causes:
            eff = visible_effects(nxt, cfg, sims)
            entry = {"shot": sid, "cause": cause, "word": word, "effect_shot": nxt.get("id", "?"), "effects": sorted(eff)}
            if not eff:
                b = _auto_fill(nxt, cause, (cfg.get("causes") or {}).get(cause) or {}, nxt.get("id", "?"))
                if b:
                    b["word"] = word
                    beats.append(b)
                    entry["auto"] = b["action"]
                    entry["effects"] = sorted(visible_effects(nxt, cfg, sims))
            report.append(entry)
    sb["_effect_report"] = report
    sb["_film_paced"] = True
    return sb


def check_effect_missing(csb):
    """QA VÀNG `effect_missing`: mọi động từ nguyên nhân trong VO có hậu quả thấy được ở shot ngay sau."""
    cfg = load_config()
    sims = _sim_actions()
    shots = [s for s in (csb or {}).get("shots") or [] if isinstance(s, dict)]
    missing, total = [], 0
    for i, sh in enumerate(shots):
        causes = find_causes(sh.get("vo"), cfg)
        if not causes:
            continue
        nxt = _effect_shot(shots, i)
        eff = visible_effects(nxt, cfg, sims)
        for _cause, word in causes:
            total += 1
            if not eff:
                missing.append(f"{sh.get('id', '?')}:'{word}'→{nxt.get('id', '?')}")
    ok = not missing
    return Check(
        id="effect_missing",
        label_vi="hậu quả thấy được sau nguyên nhân",
        severity="green" if ok else "yellow",
        value=f"đạt ({total} nguyên nhân)" if ok else f"{len(missing)} nguyên nhân thiếu hậu quả: {', '.join(missing[:4])}",
        limit="động từ nguyên nhân → shot sau có đổi trạng thái / decal / cơ quan / sim / phản ứng / reveal",
        ok=ok,
        detail=", ".join(missing),
    )
