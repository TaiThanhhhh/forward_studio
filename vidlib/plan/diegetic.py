"""PHẦN T3 + T4 — Lập kế hoạch chữ/màn hình trong cảnh (diegetic text) và dàn nhân vật bám set.

- T3: Mỗi nơi chốn có: nhãn tên nhân vật trên đồ, 1 biển cá nhân hoá, 1 đồ gợi cảm xúc, và màn hình nhỏ hiện
  đúng con số của câu đang nói lấy từ `facts` / `sources`. Sai nguồn số liệu → lỗi ĐỎ (`diegetic_unverified_number`).
  Kiểm ngôn ngữ en-US, cỡ chữ tối thiểu ở 1080, không đè Zone C, không chứa tên kênh/thương hiệu cấm (`brand_blocklist`).
- T4: Cỡ nhân vật (shot trung 35–60% khung; hook/twist cận mặt), ít nhất 1 điểm tiếp xúc với set + bóng đổ tiếp xúc,
  biểu cảm theo loại câu V1, phù hiệu vai do kênh tự thiết kế (`FWD-LAB`, `F.01`).
"""

import os
import re
import zlib

from ..common import ROOT, channel, load_json

CFG_PATH = os.path.join(ROOT, "config", "detail_set.json")
NUM_UNIT_RE = re.compile(
    r"\b\d+(?:\.\d+)?\s*(?:%|°C|°F|ppm|km/h|mph|m/s|ms|sec|min|hr|hours?|days?|kg|g|mm|cm|m|Hz|dB|x)\b", re.I,
)
NON_ASCII_BAD_RE = re.compile(r"[^\x20-\x7E°±×÷–—'\"%°]")


def cfg():
    return load_json(CFG_PATH, {}) or {}


def enabled(sb, ms=None):
    if isinstance(sb, dict) and "detail_set" in sb:
        return bool(sb.get("detail_set"))
    if ms is None:
        ms = load_json(os.path.join(ROOT, "brand", "motion_system.json"), {}) or {}
    return bool((ms or {}).get("detail_set", False))


def _brand_blocklist():
    ch = channel() or {}
    bl = ch.get("brand_blocklist") or []
    return [str(w).strip().lower() for w in bl if str(w).strip()]


def _verified_numbers_pool(sb):
    """Tập hợp mọi con số hợp lệ xuất hiện trong `facts`, `claims`, hoặc `sources` của storyboard."""
    pool = set()
    blobs = []
    for key in ("facts", "claims", "sources"):
        val = sb.get(key)
        if isinstance(val, list):
            for it in val:
                blobs.append(str(it))
        elif isinstance(val, dict):
            blobs.append(str(val))
    qarc = sb.get("question_arc")
    if isinstance(qarc, dict):
        blobs.append(str(qarc))
    for b in blobs:
        for m in re.findall(r"\d+(?:\.\d+)?", b):
            pool.add(m)
    return pool


def plan_diegetic_and_grounding(sb, ms=None):
    """Áp T3 (chữ/màn hình trong cảnh) + T4 (nhân vật bám set, biểu cảm V1, phù hiệu kênh) lên storyboard."""
    if not isinstance(sb, dict) or not enabled(sb, ms=ms):
        return sb
    c = cfg()
    dt_cfg = c.get("diegetic_text") or {}
    cf_cfg = c.get("character_framing") or {}
    expr_map = cf_cfg.get("intent_to_expr") or {}
    badges = cf_cfg.get("channel_badges") or [{"id": "forward_patch", "label": "FWD-LAB", "color": "#F2A33A"}]
    min_px = int(dt_cfg.get("min_font_px_1080", 22))
    verified = _verified_numbers_pool(sb)

    # Lấy tên nhân vật chính từ manifest/story nếu có
    lead_name = "CREW 01"
    man = sb.get("manifest") or {}
    chars = man.get("characters") if isinstance(man, dict) else None
    if isinstance(chars, list) and chars and isinstance(chars[0], dict):
        lead_name = str(chars[0].get("role") or chars[0].get("id") or "CREW 01").upper()[:16]

    loc_seen = set()
    outdoor_sets = {"street", "track", "park", "outdoor", "field", "road", "trail", "beach", "mountain", "sky"}
    for idx, sh in enumerate(sb.get("shots") or []):
        if not isinstance(sh, dict):
            continue
        code = sh.get("code")
        if not isinstance(code, dict) or (code.get("engine") or "three") != "three":
            continue
        P = code.setdefault("params", {})
        P["detail_set"] = True
        loc = str(sh.get("location") or P.get("set") or "lab")
        loc_low = loc.lower()
        is_outdoor = loc_low in outdoor_sets or str(P.get("shell") or "").lower() == "outdoor"
        kit = _kit_for_location(loc)
        if not is_outdoor and P.get("greeble_wall") is not False and not P.get("inside_view") and loc_low != "black":
            P.setdefault("greeble_wall", {"kit": kit, "seed": zlib.crc32(str(loc).encode()) % 997 + 1})

        # T3: sinh diegetic items gắn lên tường/set (bỏ qua auto-sign trên hook/ngoài trời không có tường hộp)
        dieg = list(P.get("diegetic") or [])
        if loc not in loc_seen and not is_outdoor and not P.get("inside_view") and loc_low != "black":
            loc_seen.add(loc)
            if not any(d.get("kind") == "char_nametag" for d in dieg):
                dieg.append({
                    "kind": "char_nametag", "header": "UNIT ID", "text": lead_name,
                    "font_px": max(min_px, 28), "y_norm": 0.34,
                })
            if not any(d.get("kind") == "custom_sign" for d in dieg):
                dieg.append({
                    "kind": "custom_sign", "header": "SECTOR", "text": f"{kit.replace('_', ' ').upper()} BAY",
                    "font_px": max(min_px, 26), "y_norm": 0.24,
                })
            if not any(d.get("kind") == "emotional_prop" for d in dieg):
                dieg.append({
                    "kind": "emotional_prop", "header": "NOTE", "text": "CHECK LOG",
                    "font_px": max(min_px, 24), "y_norm": 0.42,
                })

        # Màn hình nhỏ hiện con số của câu đang nói (nếu con số có trong facts/sources)
        vo = str(sh.get("vo") or "")
        m_num = NUM_UNIT_RE.search(vo)
        if m_num and not any(d.get("kind") == "data_screen" for d in dieg):
            num_txt = m_num.group(0).strip()
            bare = re.search(r"\d+(?:\.\d+)?", num_txt)
            if bare and (not verified or bare.group(0) in verified):
                dieg.append({
                    "kind": "data_screen", "header": "MEASURED", "text": num_txt,
                    "font_px": max(min_px, 34), "y_norm": 0.28, "verified": True,
                })
        P["diegetic"] = dieg

        # T4: nhân vật đứng bám set + biểu cảm theo loại câu V1 + phù hiệu kênh
        role = str(sh.get("role") or sh.get("intent_type") or ("hook" if idx == 0 else "mechanism")).lower()
        target_expr = expr_map.get(role)
        for pr in P.get("props") or []:
            if not isinstance(pr, dict):
                continue
            pt = str(pr.get("type") or "").lower()
            if pt in ("creature", "adult", "kid", "mannequin", "human3d"):
                if target_expr and not pr.get("expr"):
                    pr["expr"] = target_expr
                if not pr.get("contact") and not pr.get("ride_of"):
                    pr["contact"] = "floor"
                    pr.setdefault("contact_shadow", True)
                if not pr.get("badge"):
                    pr["badge"] = badges[idx % len(badges)]["id"]
        if role in set(cf_cfg.get("closeup_roles") or ("hook", "twist", "pivot")):
            fr = P.setdefault("frame", {}) if isinstance(P.get("frame"), dict) else {}
            fr.setdefault("shot_size", "closeup")
            P["frame"] = fr
    return sb


def _kit_for_location(loc):
    low = str(loc or "").lower()
    for key in ("space_station", "hospital", "kitchen", "lab", "factory", "classroom", "office", "apartment"):
        if key in low or key.split("_")[0] in low:
            return key
    if "space" in low or "orbit" in low or "iss" in low:
        return "space_station"
    if "clinic" in low or "doctor" in low:
        return "hospital"
    return "lab"


def lint_diegetic_text(sb):
    """PHẦN T3 — Kiểm chữ/màn hình trong cảnh:
    - Con số trên `data_screen` không khớp `facts`/`sources` (khi storyboard có facts/sources) → ĐỎ.
    - Chữ không phải tiếng Anh (non-ASCII), cỡ < min_font_px_1080, đè Zone C, hoặc trúng brand_blocklist → ĐỎ.
    """
    c = cfg()
    dt_cfg = c.get("diegetic_text") or {}
    min_px = int(dt_cfg.get("min_font_px_1080", 22))
    cap_y0, cap_y1 = (dt_cfg.get("caption_zone_y") or [0.67, 0.90])[:2]
    blocklist = _brand_blocklist()
    verified = _verified_numbers_pool(sb)
    has_ledger = bool(sb.get("facts") or sb.get("claims") or sb.get("sources"))

    issues = []
    for sh in sb.get("shots") or []:
        if not isinstance(sh, dict):
            continue
        sid = sh.get("id", "?")
        P = ((sh.get("code") or {}).get("params") or {})
        for idx, d in enumerate(P.get("diegetic") or []):
            if not isinstance(d, dict):
                continue
            txt = str(d.get("text") or "").strip()
            kind = str(d.get("kind") or "sign")
            if not txt:
                continue
            if NON_ASCII_BAD_RE.search(txt):
                issues.append({
                    "level": "error", "where": f"{sid}/diegetic_lang_{idx}",
                    "msg": f"Chữ trong cảnh '{txt}' không phải tiếng Anh chuẩn (en-US).",
                })
            low = txt.lower()
            for bad in blocklist:
                if bad and bad in low:
                    issues.append({
                        "level": "error", "where": f"{sid}/diegetic_brand_{idx}",
                        "msg": f"Chữ trong cảnh '{txt}' chứa từ bị chặn brand_blocklist ('{bad}').",
                    })
            fpx = int(d.get("font_px") or min_px)
            if fpx < min_px:
                issues.append({
                    "level": "error", "where": f"{sid}/diegetic_size_{idx}",
                    "msg": f"Cỡ chữ trong cảnh ({fpx}px) nhỏ hơn ngưỡng tối thiểu {min_px}px ở 1080.",
                })
            yn = d.get("y_norm")
            if yn is not None and float(cap_y0) <= float(yn) <= float(cap_y1):
                issues.append({
                    "level": "error", "where": f"{sid}/diegetic_caption_zone_{idx}",
                    "msg": f"Chữ trong cảnh '{txt}' (y={yn}) đè vào vùng phụ đề Zone C.",
                })
            if kind == "data_screen" and has_ledger:
                nums = re.findall(r"\d+(?:\.\d+)?", txt)
                missing = [n for n in nums if n not in verified]
                if missing:
                    issues.append({
                        "level": "error", "where": f"{sid}/diegetic_unverified_number",
                        "msg": f"Màn hình '{txt}' chứa số liệu {', '.join(missing)} không có trong facts/sources.",
                    })
    return issues
