"""Các kiểm QA chất lượng hình ảnh & ngữ pháp hybrid (nhánh feat/frame-fill — tất cả mức VÀNG, chưa chặn):
- VIỆC 3: place_missing — shot 3D thiếu nơi chốn phía sau (chỉ có nền đen trống)
- VIỆC 4: card_share — tỉ lệ beat thẻ chữ/dashboard > 15% hoặc > 1 beat
- VIỆC 5: hybrid_grammar — vi phạm 4 lớp hybrid cố định (config/hybrid_grammar.json)
- VIỆC 9: cast_match — vai nhân vật / bối cảnh trong lời đọc không khớp với hình
- VIỆC 10: inside_missing — lời đọc giải thích cơ chế bên trong nhưng thiếu shot dive/cutaway/explode
"""
import copy
import json
import os
import re

from ...common import ROOT


def _is_inside_shot(s):
    p = (s.get("code") or {}).get("params") or {}
    fr = p.get("frame") if isinstance(p.get("frame"), dict) else {}
    shell = str(p.get("shell") or s.get("shell") or "").lower()
    if p.get("cutaway") or p.get("explode") or fr.get("dive") or p.get("void_ok") or p.get("inside_view"):
        return True
    if shell in ("inside_body", "inside_object"):
        return True
    for pr in p.get("props") or []:
        if isinstance(pr, dict) and (
            str(pr.get("look") or "").lower() == "xray"
            or str(pr.get("type") or "").lower() == "body"
        ):
            return True
    return False


CARD_SCENES = frozenset({
    "fact", "callout", "hero_stat", "dossier", "meter", "title",
    "textcard", "stat_card", "lift3d", "recipe:depth_layers",
})


def _load_hybrid_grammar():
    p = os.path.join(ROOT, "config", "hybrid_grammar.json")
    if not os.path.exists(p):
        return {}
    with open(p, encoding="utf-8") as fh:
        return json.load(fh)


FACE_REACT_EXPRS = ("shock", "angry", "sleepy", "happy", "sad")


def build_face_react_shot(sid, draw="rig:casual", expr="shock", dur=0.9, place="apartment_night",
                          outfit=None, hair=None, vo=""):
    """VIỆC 7 — Tạo shot cận mặt `face_react` (0.6–1.2s, mặt ≥ 35% bề ngang khung, cấm ma-nơ-canh)."""
    low = str(draw or "").lower()
    if "mannequin" in low or low in ("human3d", "runner3d", "lifter3d"):
        raise ValueError("face_react cấm ma-nơ-canh thay người — dùng nhân vật card2d có mặt và biểu cảm.")
    if expr not in FACE_REACT_EXPRS:
        expr = "shock"
    dur_clamped = max(0.6, min(1.2, float(dur)))
    prop = {
        "id": f"react_{sid.lower()}",
        "type": "card2d",
        "draw": draw if str(draw).startswith("rig:") else f"rig:{draw}",
        "view": "front",
        "expr": expr,
        "face_zoom": True,
        "look": "cutout",
        "thickness": 0.025,
        "cut_edge": True,
        "w": 1.2,
        "h": 1.4,
        "at": [0, 0, 0],
    }
    if outfit:
        prop["outfit"] = outfit
    if hair:
        prop["hair"] = hair
    return {
        "id": sid,
        "beat": "face_react",
        "shot_type": "face_react",
        "face_react": True,
        "target_sec": round(dur_clamped, 2),
        "place": place,
        "vo": vo,
        "mode": "code",
        "code": {
            "engine": "three",
            "scene": "stage",
            "params": {
                "set": place,
                "face_react": True,
                "props": [prop],
            },
        },
    }


def _load_cast_roles():
    p = os.path.join(ROOT, "config", "cast_roles.json")
    if not os.path.exists(p):
        return {"roles": {}, "places": {}}
    with open(p, encoding="utf-8") as fh:
        return json.load(fh) or {"roles": {}, "places": {}}


def _match_keywords(text, kws):
    low = str(text or "").lower()
    for kw in kws or []:
        k = str(kw or "").strip().lower()
        if not k:
            continue
        if re.search(rf"(?<![a-z0-9]){re.escape(k)}(?![a-z0-9])", low):
            return k
    return None


def _detect_roles_and_places(vo_text, cfg):
    roles_found = []
    for role, spec in (cfg.get("roles") or {}).items():
        kws = list(spec.get("keywords_en") or []) + list(spec.get("keywords_vi") or [])
        if _match_keywords(vo_text, kws):
            roles_found.append(role)
    places_found = []
    for pl, spec in (cfg.get("places") or {}).items():
        kws = list(spec.get("keywords_en") or []) + list(spec.get("keywords_vi") or [])
        if _match_keywords(vo_text, kws):
            places_found.append(pl)
    return roles_found, places_found


def apply_cast_match(sb):
    """VIỆC 9 — Khi cờ `cast_match: true`, tự gắn role/era cho diễn viên và đổi set khớp lời đọc."""
    cfg = _load_cast_roles()
    out = copy.deepcopy(sb)
    topic_txt = " ".join([str(out.get("topic") or ""), str(out.get("title") or "")])
    era_m = re.search(r"\b(18\d\d|19[0-5]\d)\b", topic_txt)
    default_era = era_m.group(1) if era_m else None

    for s in out.get("shots") or []:
        if not isinstance(s, dict):
            continue
        c = s.get("code") or {}
        if c.get("scene") != "stage":
            continue
        p = c.setdefault("params", {})
        vo = str(s.get("vo") or "")
        roles_w, places_w = _detect_roles_and_places(vo, cfg)
        shot_era_m = re.search(r"\b(18\d\d|19[0-5]\d)\b", vo)
        era = shot_era_m.group(1) if shot_era_m else default_era

        if places_w:
            p["set"] = places_w[0]
            s["place"] = places_w[0]
        elif roles_w and str(p.get("set") or "black") in ("black", "apartment_night"):
            sug = ((cfg.get("roles") or {}).get(roles_w[0]) or {}).get("suggested_set")
            if sug:
                p["set"] = sug
                s["place"] = sug

        if roles_w:
            want_role = roles_w[0]
            props = p.setdefault("props", [])
            assigned = False
            for pr in props:
                if not isinstance(pr, dict):
                    continue
                pt = str(pr.get("type") or "").lower()
                if pt in ("adult", "kid", "creature", "card2d"):
                    if pt == "card2d":
                        pr["outfit"] = want_role
                        pr["role"] = want_role
                    else:
                        pr["role"] = want_role
                        if era:
                            pr["era"] = era
                    assigned = True
                    break
            if not assigned:
                actor = {"id": f"cast_{want_role}", "type": "adult", "role": want_role, "at": [-0.35, 0, 0]}
                if era:
                    actor["era"] = era
                props.append(actor)
    return out


_INSIDE_VO_RX = re.compile(
    r"\b(inside|how it works|why|filament|internal|core|underneath|microscopic|mechanism|circuit|cell|vessel)\b"
    r"|bên trong|cơ chế|dây tóc|lõi|tại sao",
    re.I,
)


def _shot_has_inside_view(s):
    c = s.get("code") or {}
    sc = str(c.get("scene") or "").lower()
    if sc == "xray_cutaway":
        return True
    p = c.get("params") or {}
    fr = p.get("frame") if isinstance(p.get("frame"), dict) else {}
    if p.get("cutaway") or p.get("explode") or fr.get("dive") or p.get("inside_view"):
        return True
    for pr in p.get("props") or []:
        if not isinstance(pr, dict):
            continue
        if str(pr.get("look") or "").lower() == "xray":
            return True
        # R18: lát cắt giải phẫu (`body`) cũng là cảnh bên trong — không thì kính cutaway bị gắn thừa vào shot khác
        if str(pr.get("type") or "").lower() in ("bone_section", "muscle_fiber", "body"):
            return True
    return False


def apply_inside_view(sb):
    """VIỆC 10 — Khi cờ `inside_view: true` và chưa có cảnh bên trong, tự gắn cutaway vào shot cơ chế sớm (≤ 40%)."""
    out = copy.deepcopy(sb)
    shots = [s for s in out.get("shots") or [] if isinstance(s, dict)]
    if not shots or any(_shot_has_inside_view(s) for s in shots):
        return out
    all_vo = " ".join(str(s.get("vo") or "") for s in shots)
    if not _INSIDE_VO_RX.search(all_vo):
        return out
    # Chọn shot 3D stage sớm (ưu tiên shot 2, nằm trước 40% thời lượng)
    total = sum(float(s.get("target_sec") or 3.0) for s in shots) or 1.0
    t_acc = 0.0
    chosen = None
    for idx, s in enumerate(shots):
        c = s.get("code") or {}
        if c.get("scene") == "stage" and (idx >= 1 or len(shots) == 1) and (t_acc / total) <= 0.45:
            chosen = s
            break
        t_acc += float(s.get("target_sec") or 3.0)
    if chosen is None:
        chosen = next((s for s in shots if (s.get("code") or {}).get("scene") == "stage"), None)
    if chosen is not None:
        p = chosen.setdefault("code", {}).setdefault("params", {})
        props = [pr for pr in (p.get("props") or []) if isinstance(pr, dict) and pr.get("id")]
        tgt_id = props[0]["id"] if props else None
        if tgt_id:
            p["cutaway"] = {"of": tgt_id, "plane": "z", "u": [0.12, 0.78]}
            p["void_ok"] = True
    return out
