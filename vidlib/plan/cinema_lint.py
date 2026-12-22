"""Vòng 25 — luật ⚙ của "Measured Cinema" (docs/ROUND25_PROMPT.md mục 3.1) thành kiểm tra tự động trên storyboard.

Áp cho style có `"direction": "measured_cinema"` (styles/<id>.json). Style cũ: chỉ cảnh báo (không chặn) để dự án cũ
chạy lại y hệt. Mỗi lỗi nói rõ sửa gì (tiếng Việt). Mã luật trong ngoặc vuông khớp mục 3.1: A1…A7, B1…B9, D1…D13.
"""

import copy
import json
import math
import os
import re

from .. import textstyle
from ..common import ROOT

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
        # [D1] khoảng đen trống (shot có dive / cutaway / explode tự được void_ok)
        fr_d = p.get("frame") if isinstance(p.get("frame"), dict) else {}
        auto_void_ok = bool(p.get("void_ok") or p.get("cutaway") or p.get("explode") or fr_d.get("dive"))
        if strict and p.get("set", "black") == "black" and not auto_void_ok:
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
    out.extend(lint_physics_sanity(sb))
    return out


_FLOOR_SETS = frozenset({
    "tabletop", "lab", "apartment_night", "rain_street", "street", "gym", "bedroom",
    "track", "stadium", "meadow", "diorama", "fire_station", "workshop",
    "meeting_room", "newsroom", "garage",
})
_AIR_EXEMPT = frozenset({
    "lightlabel", "ruler", "arc", "band", "sign", "text", "glow", "fx",
    "raindrop", "hailstone", "planet", "rocket", "bulb", "lamp", "clock", "waveform",
    "heart", "brain", "lungs", "cell", "water_drop",
    # PHẦN M3/M4: lớp số liệu trong không gian (engines/three/dataviz.js) không phải vật thật
    "trajectory", "aperture_ring", "dimension", "angle_arc", "arrow_thin", "label_chip", "name_chip",
    "focus_ring", "run_trail",
})


def _supports(st):
    """Mặt đỡ hợp lệ (y, toạ độ storyboard): mặt bàn 0; set tabletop còn có SÀN PHÒNG -0.76 (BASE mặt bàn 0.76) —
    vòng 2 tuần 27: tự-sửa "lún sàn" kéo người đứng dưới sàn bếp/phòng khám lên đứng trên mặt bàn."""
    return (0.0, -0.76) if st == "tabletop" else (0.0,)


def lookup_real_size(model_name):
    """Tra cỡ thật (mét) từ config/real_sizes.json theo từ khoá tên model."""
    p = os.path.join(ROOT, "config", "real_sizes.json")
    if not os.path.exists(p):
        return None
    with open(p, encoding="utf-8") as fh:
        tbl = (json.load(fh) or {}).get("sizes_m") or {}
    low = str(model_name or "").lower()
    if low.startswith("model:"):
        low = low[6:]
    for kw in sorted(tbl.keys(), key=len, reverse=True):
        if kw in low:
            return float(tbl[kw])
    return None


def _prop_positions(pr):
    pts = []
    if isinstance(pr.get("at"), list) and len(pr["at"]) >= 3:
        pts.append((0.0, [float(pr["at"][0]), float(pr["at"][1]), float(pr["at"][2])], None))
    for k in pr.get("keys") or []:
        if isinstance(k, dict) and isinstance(k.get("at"), list) and len(k["at"]) >= 3:
            u = float(k.get("u", 0.0) if k.get("u") is not None else 0.0)
            pts.append((u, [float(k["at"][0]), float(k["at"][1]), float(k["at"][2])], k))
    return pts


def _sim_tables():
    def rd(name):
        p = os.path.join(ROOT, "config", name)
        if not os.path.exists(p):
            return {}
        with open(p, encoding="utf-8") as fh:
            return json.load(fh)
    return rd("sim_kinds.json"), (rd("prop_actions.json").get("actions") or {})


def sim_sanity_issues(pid, pr):
    """E4 — [P5] mô phỏng (prop_actions kind sim) phải có hướng rơi/tốc độ/tỉ lệ hợp lý (mức VÀNG): loại rơi (nước,
    tia lửa) cần trọng lực âm ~9.8 m/s² ±50%; hơi/khói/lửa phải bốc lên; tốc độ, cỡ hạt, số hạt trong trần."""
    acts = pr.get("prop_actions") or []
    if not acts:
        return []
    kinds, table = _sim_tables()
    lim = kinds.get("limits") or {}
    out = []
    for a in acts:
        if not isinstance(a, dict):
            continue
        name = str(a.get("action") or a.get("name") or a.get("verb") or "").lower()
        d = {**(table.get(name) or {}), **a}
        sk = d.get("sim_kind") or name
        if str(d.get("kind") or name).lower() != "sim" and not d.get("sim_kind"):
            continue
        base = (kinds.get("kinds") or {}).get(sk)
        if not base:
            continue
        spec = {**base, **(a.get("sim") or {}), **{k: a[k] for k in ("speed", "dir", "size", "count") if k in a}}
        gmin, gmax = (lim.get("gravity_range") or [-14.7, -4.9])
        g = float(spec.get("gravity", -9.8))
        if sk in (lim.get("falls") or []) and not (gmin <= g <= gmax):
            out.append(f"[P5] '{pid}' mô phỏng {sk}: trọng lực {g:+.1f} m/s² sai (cần {gmin}…{gmax}, rơi xuống).")
        if sk in (lim.get("rises") or []):
            lift = float(spec.get("buoyancy", 0)) + g
            dy = (spec.get("dir") or [0, 1, 0])[1]
            if lift <= 0 or dy < 0:
                out.append(f"[P5] '{pid}' mô phỏng {sk}: hơi/khói/lửa phải bốc lên (lực nâng {lift:+.2f}, dir.y {dy:+.2f}).")
        mx = float(lim.get("max_speed", 4.0))
        if float(spec.get("speed", 0)) > mx:
            out.append(f"[P5] '{pid}' mô phỏng {sk}: tốc độ {spec.get('speed')} m/s quá nhanh (≤ {mx}).")
        ms = float(lim.get("max_size_m", 0.25))
        if max(float(spec.get("size", 0)), float(spec.get("size_end", 0))) > ms:
            out.append(f"[P5] '{pid}' mô phỏng {sk}: hạt quá to (> {ms} m).")
        mc = int(lim.get("max_count", 400))
        if int(spec.get("count", 0)) > mc:
            out.append(f"[P5] '{pid}' mô phỏng {sk}: {spec.get('count')} hạt vượt trần {mc}.")
    return out


def lint_physics_sanity(sb):
    """VIỆC 8 — Mở rộng cinema_lint (mức VÀNG) bắt vật lý sai:
    (a) quỹ đạo ném lên rồi rơi / dừng lơ lửng giữa không trung không có fall/body;
    (b) vật đứng yên lệch mặt sàn > 3 cm (lơ lửng hoặc lún);
    (c) vật di chuyển > 1 m dùng ease smooth không ghi lý do;
    (d) model:* thiếu size/h.
    """
    out = []
    for s in (sb or {}).get("shots") or []:
        if not isinstance(s, dict):
            continue
        p = _stage_params(sb, s)
        if not p:
            continue
        where = s.get("id", "?")
        st = str(p.get("set") or "black").lower()
        for pr in p.get("props") or []:
            if not isinstance(pr, dict):
                continue
            if pr.get("role") == "dressing":
                continue    # story_film S4: đồ bày biện từ config/set_dressing.json (cỡ thật, toạ độ theo mặt đỡ)
            pid = pr.get("id") or pr.get("type") or "?"
            pt = str(pr.get("type") or "").lower()
            has_phys = bool(pr.get("body") or pr.get("fall"))
            exempt_air = (
                pt in _AIR_EXEMPT
                or bool(
                    pr.get("on") or pr.get("hanging") or pr.get("floating")
                    or pr.get("wall") or pr.get("ceiling")
                )
            )

            out.extend(_issue("warn", where, m) for m in sim_sanity_issues(pid, pr))

            if pt.startswith("model:") and pr.get("size") is None and pr.get("h") is None:
                tbl = lookup_real_size(pt)
                hint = f" (cỡ gợi ý từ bảng: {tbl} m)" if tbl else ""
                out.append(_issue(
                    "warn", where,
                    f"[P4] '{pid}' ({pt}) thiếu size/h — sẽ dùng sai tỉ lệ gốc glTF{hint}.",
                ))

            pts = _prop_positions(pr)
            if not pts:
                continue

            if not has_phys and not exempt_air and len(pts) >= 3:
                ys = [q[1][1] for q in pts]
                went_up = False
                up_down = False
                for y0, y1 in zip(ys, ys[1:]):
                    if y1 - y0 > 0.25:
                        went_up = True
                    elif went_up and y0 - y1 > 0.25:
                        up_down = True
                        break
                if up_down:
                    out.append(_issue(
                        "warn", where,
                        f"[P1] '{pid}' có quỹ đạo ném lên-xuống nhưng thiếu body/fall — sẽ trôi không có trọng lực.",
                    ))
            if not has_phys and not exempt_air and st in _FLOOR_SETS and len(pts) >= 2:
                mid_hover = any(
                    a[1][1] > 0.15 and abs(b[1][1] - a[1][1]) < 0.02
                    and a[2] is not None and b[2] is not None
                    for a, b in zip(pts, pts[1:])
                )
                if mid_hover:
                    out.append(_issue(
                        "warn", where,
                        f"[P1] '{pid}' dừng lơ lửng giữa không trung (> 15 cm) không có body/fall.",
                    ))

            ys_all = [q[1][1] for q in pts]
            is_static_y = (max(ys_all) - min(ys_all)) < 0.01
            if not has_phys and not exempt_air and st in _FLOOR_SETS and is_static_y:
                y0 = ys_all[0]
                if min(abs(y0 - v) for v in _supports(st)) > 0.03:
                    kind_err = "lơ lửng" if y0 > 0 else "lún sàn"
                    out.append(_issue(
                        "warn", where,
                        f"[P2] '{pid}' đứng yên bị {kind_err} (y={y0:+.2f} m, lệch > 3 cm so với sàn).",
                    ))

            if not has_phys and not pr.get("ease_reason"):
                for (_u0, p0, _k0), (_u1, p1, k1) in zip(pts, pts[1:]):
                    if k1 is None:
                        continue
                    dist = math.dist(p0, p1)
                    ease = k1.get("ease")
                    if dist > 1.0 and ease in (None, "smooth"):
                        out.append(_issue(
                            "warn", where,
                            f"[P3] '{pid}' di chuyển {dist:.1f} m dùng ease '{ease or 'smooth'}' — "
                            "dùng easeIn/easeOut có gia tốc hoặc body.",
                        ))
                        break
    return out


def apply_physics_sanity(sb):
    """VIỆC 8 — Khi cờ `physics_sanity: true`, tự sửa các lỗi vật lý trong bản biên dịch storyboard."""
    out = copy.deepcopy(sb)
    for s in out.get("shots") or []:
        if not isinstance(s, dict):
            continue
        c = s.get("code") or {}
        if c.get("scene") != "stage":
            continue
        p = c.get("params") or {}
        st = str(p.get("set") or "black").lower()
        dur = max(0.5, float(s.get("target_sec") or 4.0))
        for pr in p.get("props") or []:
            if not isinstance(pr, dict):
                continue
            pt = str(pr.get("type") or "").lower()
            exempt_air = (
                pt in _AIR_EXEMPT
                or bool(
                    pr.get("on") or pr.get("hanging") or pr.get("floating")
                    or pr.get("wall") or pr.get("ceiling")
                )
            )

            if pt.startswith("model:") and pr.get("size") is None and pr.get("h") is None:
                tbl = lookup_real_size(pt)
                if tbl is not None:
                    pr["h"] = tbl

            if pr.get("body") or pr.get("fall"):
                continue

            pts = _prop_positions(pr)
            if not pts:
                continue

            if not exempt_air and len(pts) >= 3:
                ys = [q[1][1] for q in pts]
                went_up = False
                up_down = False
                for y0, y1 in zip(ys, ys[1:]):
                    if y1 - y0 > 0.25:
                        went_up = True
                    elif went_up and y0 - y1 > 0.25:
                        up_down = True
                        break
                if up_down:
                    u0, a0, _ = pts[0]
                    u1, a1, _ = pts[1]
                    dt = max(0.2, (u1 - u0) * dur)
                    vx = round((a1[0] - a0[0]) / dt, 2)
                    vy = round(max(2.5, (a1[1] - a0[1]) / dt + 0.5 * 9.81 * dt), 2)
                    vz = round((a1[2] - a0[2]) / dt, 2)
                    pr["body"] = {"kind": "dynamic", "release": round(u0, 3), "v": [vx, vy, vz]}
                    continue

            if not exempt_air and len(pts) >= 2:
                dropped = any(a[1][1] - b[1][1] > 1.0 for a, b in zip(pts, pts[1:]))
                if dropped:
                    u0 = pts[0][0]
                    pr["fall"] = {"u": round(u0, 3), "v_t": 12.0, "floor": 0.0}
                    continue

            ys_all = [q[1][1] for q in pts]
            if not exempt_air and st in _FLOOR_SETS and (max(ys_all) - min(ys_all)) < 0.01 \
                    and pr.get("role") != "dressing":
                sup = min(_supports(st), key=lambda v: abs(ys_all[0] - v))
                if abs(ys_all[0] - sup) > 0.03:
                    if isinstance(pr.get("at"), list) and len(pr["at"]) >= 3:
                        pr["at"][1] = sup
                    for k in pr.get("keys") or []:
                        if isinstance(k, dict) and isinstance(k.get("at"), list) and len(k["at"]) >= 3:
                            k["at"][1] = sup

            keys = [k for k in pr.get("keys") or [] if isinstance(k, dict) and isinstance(k.get("at"), list)]
            if len(keys) >= 2 and not pr.get("ease_reason"):
                total_d = sum(math.dist(a["at"][:3], b["at"][:3]) for a, b in zip(keys, keys[1:]))
                if total_d > 1.0 and any(k.get("ease") in (None, "smooth") for k in keys[1:]):
                    if len(keys) == 2:
                        k0, k1 = keys[0], keys[1]
                        u0, u1 = float(k0.get("u", 0.0)), float(k1.get("u", 1.0))
                        mid = copy.deepcopy(k0)
                        mid["u"] = round((u0 + u1) * 0.5, 3)
                        mid["at"] = [round((k0["at"][i] + k1["at"][i]) * 0.5, 3) for i in range(3)]
                        mid["ease"] = "easeIn"
                        k1["ease"] = "easeOut"
                        pr["keys"] = [k0, mid, k1]
                    else:
                        keys[1]["ease"] = "easeIn"
                        for km in keys[2:-1]:
                            if km.get("ease") in (None, "smooth"):
                                km["ease"] = "linear"
                        keys[-1]["ease"] = "easeOut"
                    pr["ease_reason"] = "accel_brake_max_3mps2"
    return out
