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
from ..types import Check


def _is_three_shot(s):
    c = s.get("code") or {}
    eng = c.get("engine")
    sc = c.get("scene")
    if eng == "three":
        return True
    return eng is None and sc == "stage"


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


def check_place_missing(csb):
    """VIỆC 3 — QA VÀNG `place_missing`: shot 3D phải có `place` hoặc `set` khác `black`."""
    shots = [s for s in (csb or {}).get("shots") or [] if isinstance(s, dict)]
    three_shots = [s for s in shots if _is_three_shot(s)]
    from .minimal import applies as _minimal  # noqa: PLC0415  (PHẦN M7: sân khấu trống là chủ ý của look tối giản)
    if not three_shots or _minimal((csb or {}).get("style_resolved") or (csb or {}).get("style")):
        return Check(
            id="place_missing",
            label_vi="nơi chốn 3 lớp (place_missing)",
            severity="green",
            value="không có shot 3D cần kiểm",
            limit="mọi shot 3D có place/set thực (trừ cảnh cắt bổ/dive)",
            ok=True,
        )
    missing = []
    for s in three_shots:
        if _is_inside_shot(s):
            continue
        p = (s.get("code") or {}).get("params") or {}
        place = str(s.get("place") or p.get("place") or "").strip().lower()
        st = str(p.get("set") or "black").strip().lower()
        has_place = (bool(place) and place != "black") or (bool(st) and st != "black")
        if not has_place:
            missing.append(s.get("id", "?"))
    if missing:
        return Check(
            id="place_missing",
            label_vi="nơi chốn 3 lớp (place_missing)",
            severity="yellow",
            value=f"{len(missing)}/{len(three_shots)} shot 3D thiếu nơi chốn (nền đen trống): {', '.join(missing[:4])}",
            limit="mọi shot 3D có place/set thực",
            ok=None,
        )
    return Check(
        id="place_missing",
        label_vi="nơi chốn 3 lớp (place_missing)",
        severity="green",
        value=f"đạt ({len(three_shots)}/{len(three_shots)} shot 3D có nơi chốn)",
        limit="mọi shot 3D có place/set thực",
        ok=True,
    )


CARD_SCENES = frozenset({
    "fact", "callout", "hero_stat", "dossier", "meter", "title",
    "textcard", "stat_card", "lift3d", "recipe:depth_layers",
})


def _is_card_shot(s):
    if str(s.get("mode") or "").lower() == "textcard":
        return True
    c = s.get("code") or {}
    sc = str(c.get("scene") or "").strip().lower()
    if sc in CARD_SCENES or sc.startswith("recipe:"):
        return True
    return False


def check_card_share(csb, tl=None, max_share=0.15, max_beats=1):
    """VIỆC 4 — QA VÀNG `card_share`: tổng thời lượng thẻ chữ/dashboard ≤ 15% và tối đa 1 beat/video."""
    shots = [s for s in (csb or {}).get("shots") or [] if isinstance(s, dict)]
    if not shots:
        return Check(
            id="card_share",
            label_vi="hạn mức thẻ chữ (card_share)",
            severity="green",
            value="0% (0 thẻ)",
            limit=f"≤ {max_share:.0%} thời lượng · tối đa {max_beats} thẻ",
            ok=True,
        )
    seg_dur = {}
    total_dur = 0.0
    if tl and tl.get("segments"):
        for seg in tl["segments"]:
            sid = seg.get("sid")
            d = float(seg.get("dur") or 0.0)
            if sid and sid != "OUTRO":
                seg_dur[sid] = d
                total_dur += d
    if total_dur <= 0.0:
        for s in shots:
            d = float(s.get("target_sec") or 3.0)
            seg_dur[s.get("id", "")] = d
            total_dur += d
    total_dur = max(total_dur, 0.1)

    card_ids = []
    card_dur = 0.0
    for s in shots:
        if _is_card_shot(s):
            sid = s.get("id", "?")
            card_ids.append(sid)
            card_dur += float(seg_dur.get(sid, s.get("target_sec") or 3.0))
    share = card_dur / total_dur
    bad = (share > max_share + 1e-6) or (len(card_ids) > max_beats)
    ids_str = f" ({', '.join(card_ids[:4])})" if card_ids else ""
    return Check(
        id="card_share",
        label_vi="hạn mức thẻ chữ (card_share)",
        severity="yellow" if bad else "green",
        value=f"{share:.0%} · {len(card_ids)} thẻ{ids_str}",
        limit=f"≤ {max_share:.0%} thời lượng · tối đa {max_beats} thẻ",
        ok=None if bad else True,
    )


def _load_hybrid_grammar():
    p = os.path.join(ROOT, "config", "hybrid_grammar.json")
    if not os.path.exists(p):
        return {}
    with open(p, encoding="utf-8") as fh:
        return json.load(fh)


def check_hybrid_grammar(csb, jobs=None):
    """VIỆC 5 — QA VÀNG `hybrid_grammar`: kiểm 4 lớp hybrid cố định theo config/hybrid_grammar.json."""
    cfg = _load_hybrid_grammar()
    paper = cfg.get("paper") or {}
    min_thick = float(paper.get("min_thickness", 0.01))
    req_look = str(paper.get("look", "cutout"))
    max_flat = int(((cfg.get("layers") or {}).get("flat_moment") or {}).get("max_per_video", 2))

    shots = [s for s in (csb or {}).get("shots") or [] if isinstance(s, dict)]
    if not shots:
        return Check(
            id="hybrid_grammar",
            label_vi="ngữ pháp hybrid (hybrid_grammar)",
            severity="green",
            value="đạt (không có shot)",
            limit="4 lớp cố định theo config/hybrid_grammar.json",
            ok=True,
        )

    violations = []
    engines_seq = []
    flat_moments = 0

    for s in shots:
        sid = s.get("id", "?")
        c = s.get("code") or {}
        eng = c.get("engine") or ("three" if c.get("scene") == "stage" else None)
        engines_seq.append((sid, eng))
        p = c.get("params") or {}

        # Khoảnh khắc dẹt (post2d paper/posterize hoặc cờ flat_moment)
        if p.get("flat_moment") or s.get("flat_moment"):
            flat_moments += 1

        # Kiểm đạo cụ trong shot 3D
        for pr in (p.get("props") or []):
            if not isinstance(pr, dict):
                continue
            pt = str(pr.get("type") or "").lower()
            if pt == "character":
                violations.append(f"{sid}: nhân vật 2D phẳng 'character' không độ dày/bóng (dùng card2d)")
            if pt in ("robot", "mascot") or str(pr.get("icon") or "").lower() in ("robot", "mascot"):
                violations.append(f"{sid}: dùng mascot/robot bị cấm ({pt})")
            if pt == "card2d":
                thick = float(pr.get("thickness") or 0.0)
                if thick < min_thick:
                    violations.append(f"{sid}: card2d '{pr.get('id', '?')}' thiếu thickness ≥ {min_thick}")
                if pr.get("lit") is False or pr.get("cast") is False:
                    violations.append(f"{sid}: card2d '{pr.get('id', '?')}' tắt đèn/bóng")
                if pr.get("look") and str(pr.get("look")) != req_look:
                    violations.append(f"{sid}: card2d look '{pr.get('look')}' khác chuẩn '{req_look}'")

        # Kiểm lớp Mực (overlay2d phải có neo `of`)
        for ov in (p.get("overlay2d") or []):
            if isinstance(ov, dict) and not ov.get("of"):
                violations.append(f"{sid}: overlay2d thiếu neo 'of' (trôi nổi)")

    # Cấm shot html toàn khung chen giữa video three
    has_three = any(e == "three" for _, e in engines_seq)
    if has_three:
        for i, (sid, eng) in enumerate(engines_seq):
            if eng == "html":
                prev_three = any(e == "three" for _, e in engines_seq[:i])
                next_three = any(e == "three" for _, e in engines_seq[i + 1:])
                if prev_three and next_three:
                    violations.append(f"{sid}: shot toàn 2D (html) chen giữa video three")

    if flat_moments > max_flat:
        violations.append(f"{flat_moments} khoảnh khắc dẹt > giới hạn {max_flat}")

    # Kiểm thêm job three nếu có
    for _sid, j in (jobs or {}).items():
        if not isinstance(j, dict):
            continue
        post = ((j.get("world") or {}).get("look3d") or {}).get("post") or {}
        if isinstance(post, dict) and (post.get("paper") or post.get("posterize")):
            flat_moments += 1

    if violations:
        return Check(
            id="hybrid_grammar",
            label_vi="ngữ pháp hybrid (hybrid_grammar)",
            severity="yellow",
            value=f"{len(violations)} vi phạm: " + "; ".join(violations[:3]),
            limit="4 lớp cố định theo config/hybrid_grammar.json",
            detail="; ".join(violations),
            ok=None,
        )
    return Check(
        id="hybrid_grammar",
        label_vi="ngữ pháp hybrid (hybrid_grammar)",
        severity="green",
        value="đạt (đúng 4 lớp hybrid cố định)",
        limit="4 lớp cố định theo config/hybrid_grammar.json",
        ok=True,
    )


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


def check_cast_match(csb):
    """VIỆC 9 — QA VÀNG `cast_match`: so vai nhân vật & nơi chốn trong VO với props và set trên hình."""
    cfg = _load_cast_roles()
    shots = [s for s in (csb or {}).get("shots") or [] if isinstance(s, dict)]
    mismatches = []
    for s in shots:
        sid = s.get("id", "?")
        vo = str(s.get("vo") or "")
        if not vo.strip():
            continue
        roles_wanted, places_wanted = _detect_roles_and_places(vo, cfg)
        p = (s.get("code") or {}).get("params") or {}
        props = [pr for pr in (p.get("props") or []) if isinstance(pr, dict)]
        cur_roles = set()
        for pr in props:
            for k in ("role", "outfit", "cast_role", "job_role"):
                if pr.get(k):
                    cur_roles.add(str(pr[k]).lower())
            draw = str(pr.get("draw") or "").lower()
            if draw.startswith("rig:"):
                cur_roles.add(draw.split(":")[1])
        for rw in roles_wanted:
            if rw not in cur_roles:
                mismatches.append(f"{sid}: VO nói '{rw}' nhưng thiếu diễn viên có role='{rw}'")
        cur_set = str(p.get("set") or s.get("place") or "black").lower()
        for pw in places_wanted:
            if cur_set != pw:
                mismatches.append(f"{sid}: VO nói '{pw}' nhưng set đang là '{cur_set}'")

    if mismatches:
        return Check(
            id="cast_match",
            label_vi="nhân vật & bối cảnh (cast_match)",
            severity="yellow",
            value=f"{len(mismatches)} lệch: " + "; ".join(mismatches[:3]),
            limit="vai nhân vật và set khớp danh từ trong lời đọc",
            detail="; ".join(mismatches),
            ok=None,
        )
    return Check(
        id="cast_match",
        label_vi="nhân vật & bối cảnh (cast_match)",
        severity="green",
        value="đạt (vai nhân vật và bối cảnh khớp lời đọc)",
        limit="vai nhân vật và set khớp danh từ trong lời đọc",
        ok=True,
    )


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


def check_inside_missing(csb):
    """VIỆC 10 — QA VÀNG `inside_missing`: lời đọc giải thích cơ chế nhưng thiếu shot vào bên trong."""
    shots = [s for s in (csb or {}).get("shots") or [] if isinstance(s, dict)]
    all_vo = " ".join(str(s.get("vo") or "") for s in shots)
    needs_inside = bool(_INSIDE_VO_RX.search(all_vo))
    if not needs_inside:
        return Check(
            id="inside_missing",
            label_vi="cảnh nhìn bên trong (inside_missing)",
            severity="green",
            value="không yêu cầu giải thích bên trong",
            limit="≥ 1 shot dive/cutaway/explode khi VO giải thích cơ chế",
            ok=True,
        )
    inside_ids = [s.get("id", "?") for s in shots if _shot_has_inside_view(s)]
    if not inside_ids:
        return Check(
            id="inside_missing",
            label_vi="cảnh nhìn bên trong (inside_missing)",
            severity="yellow",
            value="VO giải thích cơ chế bên trong nhưng chưa có shot dive/cutaway/explode/xray",
            limit="≥ 1 shot vào bên trong (đặt trước 40% thời lượng, tối đa 2)",
            ok=None,
        )
    return Check(
        id="inside_missing",
        label_vi="cảnh nhìn bên trong (inside_missing)",
        severity="green",
        value=f"đạt ({len(inside_ids)} shot bên trong: {', '.join(inside_ids[:2])})",
        limit="≥ 1 shot vào bên trong (đặt trước 40% thời lượng, tối đa 2)",
        ok=True,
    )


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





