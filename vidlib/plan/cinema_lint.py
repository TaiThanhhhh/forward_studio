"""Vòng 25 — luật ⚙ của "Measured Cinema" (docs/ROUND25_PROMPT.md mục 3.1) thành kiểm tra tự động trên storyboard.

Áp cho style có `"direction": "measured_cinema"` (styles/<id>.json). Style cũ: chỉ cảnh báo (không chặn) để dự án cũ
chạy lại y hệt. Mỗi lỗi nói rõ sửa gì (tiếng Việt). Mã luật trong ngoặc vuông khớp mục 3.1: A1…A7, B1…B9, D1…D13.
"""

import math
import re

from .. import textstyle

HEDGES = re.compile(r"\b(may|might|maybe|could|perhaps|possibly)\b", re.I)
FLOAT_TEXT = ("sign", "text")
TRUTH_GHOST = ("myth", "hypothesis", "disputed")


def lens_to_fov(mm):
    """Đổi tiêu cự ống kính mm (chuẩn cảm biến dọc 24 mm) sang FOV dọc độ — khớp stage.js."""
    f = max(10.0, min(300.0, float(mm)))
    return max(10.0, min(72.0, 2.0 * math.degrees(math.atan(24.0 / (2.0 * f)))))


def _issue(level, where, msg):
    return {"level": level, "where": where, "msg": msg}


def is_direction(style):
    try:
        return (textstyle.load_style(style) or {}).get("direction") == "measured_cinema"
    except Exception:  # noqa: BLE001
        return False


def _stage_params(sb, s):
    """Params thật của shot stage (take: params chung của storyboard.takes)."""
    c = s.get("code") or {}
    p = c.get("params") or {}
    if c.get("scene", "stage") != "stage" or (c.get("engine") not in (None, "three")):
        return None
    if p.get("take"):
        t = ((sb.get("takes") or {}).get(p["take"])) or {}
        return {**t, **{k: v for k, v in p.items() if k != "take"}}
    return p if c.get("scene") == "stage" else None


def _key_time(k):
    return (k.get("shot") or "", k.get("u", k.get("t", 0)))


def lint(sb):
    style = sb.get("style_resolved") or sb.get("style")
    strict = is_direction(style)
    lvl = "error" if strict else "warn"
    out = []
    seen_takes = set()
    shots = sb.get("shots") or []
    first_id = shots[0]["id"] if shots else None
    for s in shots:
        if s.get("mode_resolved", s.get("mode")) != "code":
            continue
        c = s.get("code") or {}
        if c.get("engine") == "html" and c.get("scene") == "scene" and strict:  # 2D cùng ngữ pháp (cảnh báo, không chặn)
            hp = c.get("params") or {}
            if hp.get("title") or hp.get("kicker"):
                out.append(_issue("warn", s["id"], "[D8] tiêu đề slide ở đầu khung — đưa thành nhãn bám vật (labels[].of)."))
            for lb in hp.get("labels") or []:
                if isinstance(lb, dict) and not lb.get("of") and not lb.get("bubble"):
                    out.append(_issue("warn", s["id"], f"[A5] nhãn '{lb.get('text', '')}' không neo vào vật nào (thêm of)."))
            continue
        if c.get("engine") == "html" and c.get("scene") not in ("scene", "outro") and strict:
            hp = c.get("params") or {}
            if hp.get("title") or hp.get("kicker"):
                out.append(_issue(
                    lvl, s["id"],
                    f"[D2/D8] thẻ html '{c.get('scene')}' có tiêu đề đầu khung trong measured_cinema — "
                    "dựng trong thế giới thật (stage + lightlabel) hoặc bỏ tiêu đề slide.",
                ))
            continue
        p = _stage_params(sb, s)
        if p is None:
            continue
        tid = (((s.get("code") or {}).get("params")) or {}).get("take")
        if tid:
            if tid in seen_takes:
                continue
            seen_takes.add(tid)
        where = f"take {tid}" if tid else s["id"]
        props = [pr for pr in (p.get("props") or []) if isinstance(pr, dict)]
        # [D1] khoảng đen trống
        if strict and p.get("set", "black") == "black" and not p.get("void_ok"):
            out.append(
                _issue(
                    lvl,
                    where,
                    "[D1] set 'black' = khoảng đen trống. Dùng bối cảnh đêm thật (apartment_night | rain_street |"
                    " gym | bedroom…) hoặc ghi void_ok: true nếu đây là 'lab void' có thiết kế ánh sáng.",
                )
            )
        # [A5/D2] bảng/thẻ chữ trôi nổi
        for pr in props:
            if pr.get("type") in FLOAT_TEXT and not pr.get("diegetic"):
                out.append(
                    _issue(
                        lvl,
                        where,
                        f"[A5] prop '{pr.get('id') or pr['type']}' là {pr['type']} trôi nổi (bảng chữ). Dùng "
                        "lightlabel bám vật (of) hoặc ruler; biển gắn tường thật thì ghi diegetic: true.",
                    )
                )
            if pr.get("type") == "lightlabel":
                for ln in pr.get("lines") or [pr.get("text") or ""]:
                    t = ln[0] if isinstance(ln, list) else str(ln)
                    if len(t.split()) > 4 and not pr.get("readout"):
                        out.append(
                            _issue(
                                "warn",
                                where,
                                f"[A5] nhãn '{t}' > 4 từ — nhãn bám vật nên ≤ 4 từ (phụ đề đã nói phần còn lại).",
                            )
                        )
        # [A1] lầm tưởng: một lần, không ở khung đầu
        for pr in props:
            if pr.get("truth") != "myth":
                continue
            ons = [k for k in pr.get("keys") or [] if k.get("visible") is True]
            if len(ons) > 1:
                out.append(
                    _issue(
                        lvl,
                        where,
                        f"[A1] lầm tưởng '{pr.get('id')}' hiện {len(ons)} lần — chỉ một lần "
                        "(lặp lại làm câu sai nghe đúng hơn).",
                    )
                )
            starts_visible = pr.get("visible", True) is not False
            if starts_visible and (not tid or (s["id"] == first_id)):
                out.append(
                    _issue(
                        lvl,
                        where,
                        f"[A1] lầm tưởng '{pr.get('id')}' hiện ngay từ đầu (khung đầu/bìa). "
                        "Đặt visible: false rồi bật bằng khoá.",
                    )
                )
        # [A3] Marey ≤ 8 bóng
        for pr in props:
            mp = pr.get("marey")
            if isinstance(mp, dict) and (mp.get("n") or 6) > 8:
                out.append(_issue("warn", where, f"[A3] marey của '{pr.get('id')}' có {mp['n']} bóng — tối đa 8, bước đều."))
        # [B3] Time Scalpel ≤ 2 (đoạn rate ≤ 0.1)
        tk = [k for k in p.get("time") or [] if isinstance(k, dict)]
        frozen, inside = 0, False
        for k in tk:
            slow = (k.get("rate", 1) or 0) <= 0.1
            if slow and not inside:
                frozen += 1
            inside = slow
        if frozen > 2:
            out.append(
                _issue(lvl, where, f"[B3] {frozen} đoạn đứng/chậm sâu (rate ≤ 0.1) — tối đa 2 để giữ giá trị khoảnh khắc.")
            )
        # [D3] rơi tuyến tính bằng khoá
        for pr in props:
            if pr.get("fall") or pr.get("body"):
                continue
            ys = [(k, (k.get("at") or [None, None])[1]) for k in pr.get("keys") or [] if isinstance(k.get("at"), list)]
            for (_k0, y0), (k1, y1) in zip(ys, ys[1:]):
                if y0 is not None and y1 is not None and y0 - y1 > 1.0 and (k1.get("ease") in (None, "linear", "smooth")):
                    out.append(
                        _issue(
                            lvl,
                            where,
                            f"[D3] '{pr.get('id')}' rơi {y0 - y1:.1f} m bằng khoá ({k1.get('ease') or 'smooth'}) — "
                            "vật rơi phải dùng fall {v_t} (lực cản) hoặc body (vật lý).",
                        )
                    )
                    break
        # [D5] máy đứng
        if strict and not tid and not p.get("camera") and not (p.get("frame") or {}).get("dive"):
            out.append(
                _issue(
                    "warn",
                    where,
                    "[D5] shot 3D không có đường máy (camera tự canh = đẩy nhẹ). Viết camera kể chuyện "
                    "(follow/orbit/look_at hoặc move có tên) hoặc dùng take.",
                )
            )
        # ---- vòng 28 (WP-3): ngữ pháp ống kính, một đường cong camera, DOF macro, luật keyframe (#2, #3, #8, #18)
        cam = p.get("camera")
        cam_keys = cam if isinstance(cam, list) else ([cam] if isinstance(cam, dict) else [])
        if not tid and isinstance(cam, list) and len(cam) > 4:
            out.append(
                _issue(
                    lvl,
                    where,
                    f"[L2] camera có {len(cam)} keyframe (> 4) — mỗi cảnh chỉ nên giữ 1 đường cong camera 3–4 khoá.",
                )
            )
        lenses = []
        dolly_zoom = (p.get("frame") or {}).get("preset") == "dolly_zoom" or bool(p.get("dolly_zoom"))
        for ck in cam_keys:
            if not isinstance(ck, dict):
                continue
            fov = ck.get("fov")
            if fov is None and ck.get("lens") is not None:
                fov = lens_to_fov(ck["lens"])
            if isinstance(fov, (int, float)) and fov > 55:
                out.append(
                    _issue(
                        "warn",
                        where,
                        f"[L1] FOV {fov:.1f}° (> 55°) làm hình trông như game — giữ mặc định 30–40° (lens 35–50 mm).",
                    )
                )
            if ck.get("lens") is not None:
                lenses.append(float(ck["lens"]))
        if len(set(lenses)) > 1 and not dolly_zoom:
            out.append(
                _issue(
                    lvl,
                    where,
                    f"[L3] đổi tiêu cự lens giữa shot ({lenses}) không phải dolly_zoom — giữ 1 ống kính mỗi cảnh.",
                )
            )
        has_macro = any(pr.get("detail") == "macro" for pr in props)
        if has_macro:
            dof = p.get("dof") or {}
            has_dof = (
                (isinstance(dof, dict) and ((dof.get("cinf") or 0) >= 2 or dof.get("aperture") or dof.get("focus_pull")))
                or (isinstance(cam, dict) and (cam.get("aperture") or cam.get("focus_pull")
                                               or cam.get("move") == "macro_slide"))
            )
            if not has_dof:
                out.append(
                    _issue(
                        lvl,
                        where,
                        "[L4] shot có prop detail='macro' nhưng thiếu DOF — thêm camera.aperture hoặc dof.",
                    )
                )
        # Luật #8 keyframe: không linear cho at/scale (chỉ cho rot/spin); outBack (`back`) chỉ cho scale và ≤ 2 lần/clip
        back_count = 0
        for pr in props:
            for kk in pr.get("keys") or []:
                if not isinstance(kk, dict):
                    continue
                ea = kk.get("ease")
                if ea == "linear" and (kk.get("at") is not None or kk.get("scale") is not None) and kk.get("rot") is None:
                    out.append(
                        _issue(
                            "warn",
                            where,
                            f"[L5] prop '{pr.get('id') or pr.get('type')}' dùng ease='linear' cho vị trí/cỡ — "
                            "chỉ dùng linear cho quay đều (rot/spin), vị trí dùng sine/smooth/easeOut.",
                        )
                    )
                if ea == "back":
                    back_count += 1
                    if kk.get("scale") is None:
                        out.append(
                            _issue(
                                "warn",
                                where,
                                f"[L5] prop '{pr.get('id') or pr.get('type')}' dùng ease='back' ngoài scale — "
                                "outBack chỉ nên dùng cho scale (luật #8).",
                            )
                        )
        if back_count > 2:
            out.append(_issue("warn", where, f"[L5] dùng ease='back' {back_count} lần (> 2/cảnh) — giảm để tránh rối mắt."))
        ex = p.get("explode")
        if isinstance(ex, dict) and len(ex.get("labels") or []) > 4:
            out.append(_issue(lvl, where, f"[L6] explode có {len(ex['labels'])} nhãn (> 4) — tối đa 4 nhãn leader line."))
    # [A2] chữ rào đón trong lời đọc
    sents = [x for s in shots for x in re.split(r"(?<=[.!?])\s+", s.get("vo") or "") if x.strip()]
    hedges = sum(len(HEDGES.findall(x)) for x in sents)
    if sents and hedges > max(1, len(sents) // 3 + 1):
        out.append(
            _issue(
                "warn",
                "script",
                f"[A2] {hedges} chữ rào đón (may/might/could…) trong {len(sents)} câu — rào đón bằng lời làm "
                "giảm tin tưởng hơn khoảng số; giữ ~1 chữ mỗi 3 câu, phần còn lại cho hình nói (dải bất định).",
            )
        )
    # ---- vòng 28 (WP-5a): video dài & nhiều cảnh (≤ 3 thế giới, coverage, phân hạng A/B/C, đồng nhất đèn/ống kính)
    sets_used, rigs_used, lenses_used = set(), set(), set()
    prev_sig = None
    assets = sb.get("assets") if isinstance(sb.get("assets"), dict) else {}
    tier_a = [str(x) for x in (assets.get("A") or [])]
    tier_c = {str(x).lower() for x in (assets.get("C") or [])}
    if len(tier_a) > 2:
        out.append(
            _issue(
                "warn",
                "assets",
                f"[M3] Hạng A (hero) có {len(tier_a)} vật (> 2/video) — không đủ công look-dev, hạ bớt sang hạng B.",
            )
        )
    for s in shots:
        c = s.get("code") or {}
        if c.get("scene") != "stage" or c.get("engine") not in (None, "three"):
            prev_sig = None
            continue
        p = c.get("params") or {}
        st_name = str(p.get("set") or "black")
        sets_used.add(st_name)
        if p.get("light_rig"):
            rigs_used.add(str(p["light_rig"]))
        cam = p.get("camera")
        cam_lens = None
        cam_move = None
        if isinstance(cam, dict):
            cam_lens = cam.get("lens")
            cam_move = cam.get("move")
        elif isinstance(cam, list) and cam and isinstance(cam[0], dict):
            cam_lens = cam[0].get("lens")
        if cam_lens is not None:
            lenses_used.add(float(cam_lens))
        # [M2] shot liền nhau cùng set không thuộc take phải đổi cỡ cảnh/ống kính hoặc hướng move (tránh nhảy hình)
        sig = (st_name, cam_lens, cam_move, bool(p.get("take")))
        if prev_sig and not sig[3] and not prev_sig[3] and sig[:3] == prev_sig[:3] and cam_lens is not None:
            out.append(
                _issue(
                    "warn",
                    s.get("id", "?"),
                    f"[M2] Shot liền nhau cùng set '{st_name}' và cùng cỡ/ống kính ({cam_lens}mm, {cam_move}) — "
                    "đổi cỡ cảnh (toàn/trung/macro) hoặc trục máy để tránh nhảy hình.",
                )
            )
        prev_sig = sig
        # [M3] shot macro không được dùng asset hạng C
        if tier_c:
            is_macro = (
                any(isinstance(pr, dict) and pr.get("detail") == "macro" for pr in (p.get("props") or []))
                or cam_move == "macro_slide"
                or (isinstance(cam_lens, (int, float)) and cam_lens >= 85)
            )
            if is_macro:
                for pr in p.get("props") or []:
                    if not isinstance(pr, dict):
                        continue
                    pid = str(pr.get("id") or "").lower()
                    ptype = str(pr.get("type") or "").lower()
                    if pid in tier_c or ptype in tier_c:
                        out.append(
                            _issue(
                                "warn",
                                s.get("id", "?"),
                                f"[M3] Shot macro dùng asset hạng C ('{pr.get('id') or pr.get('type')}') — "
                                "macro chỉ nên dùng asset hạng A hoặc B.",
                            )
                        )
    if len(sets_used) > 3:
        out.append(
            _issue(
                "warn",
                "sets",
                f"[M1] Video dùng {len(sets_used)} thế giới/set ({', '.join(sorted(sets_used))}) > 3 — "
                "giữ tối đa 3 thế giới và đổi góc máy (coverage).",
            )
        )
    if len(rigs_used) > 3:
        out.append(
            _issue(
                "warn",
                "light",
                f"[M4] Video dùng {len(rigs_used)} preset light_rig ({', '.join(sorted(rigs_used))}) > 3 — "
                "giữ 1 preset gốc + tối đa 2 biến thể để đồng nhất.",
            )
        )
    if len(lenses_used) > 3:
        out.append(
            _issue(
                "warn",
                "lens",
                f"[M4] Video dùng {len(lenses_used)} tiêu cự lens ({sorted(lenses_used)}) > 3 — "
                "khóa bộ 2–3 ống kính cố định (vd 24/50/85 mm).",
            )
        )
    return out
