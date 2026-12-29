"""Vòng 2 tuần 27 — chế độ phim ngắn (`story_film`): làm êm và liền mạch mọi storyboard ở tầng công cụ.

Chạy trong `storyboard.normalize()` SAU beat_director khi cờ `story_film` bật. Mỗi sửa đổi ghi vào
`sb["_story_film_notes"]` để chủ kênh thấy công cụ đã đổi gì. Sửa đúng các gốc rễ reviewer bắt (17/12/2026):

- Chuyển cảnh: chỉ `cut` / `match` / `fade` (hoà tan ngắn). whip/flash/glitch/iris/tape_stop → cut; zoom_through → fade.
- Không thanh tiền cảnh giả (`edge_foreground`), không `handheld`, `crash_zoom`/`snap_tilt` → `push_in`.
- `orbit_slow` kẹp ≤ 20° cả shot (không "xoay vòng vòng" quanh não/vật).
- Nhân vật giấy (`card2d`) vẽ đủ 30 khung/giây (`anim_step: 1`).
- `pulse` còn lại (người viết tự khai) → một nhịp phồng nhẹ có easing (freq 0.5, amp ≤ 0.04, ≥ 0.8 s).
- `do: squash` trên ngón tay / bàn tay / cơ thể / não → bỏ (vật thật không bóp méo như cao su).
"""

import os
import re

from ..common import ROOT, load_json

STORY_TRANSITIONS = ("cut", "match", "fade", "morph_cut")
TRANSITION_MAP = {"zoom_through": "fade", "dip": "fade"}
SNAP_MOVES = {"crash_zoom", "snap_tilt"}
ORBIT_MAX_DEG = 20
PULSE_MAX_AMP = 0.04
RIGID_TYPES = {"finger", "hand", "body", "brain", "phone", "subpixel_grid", "food_block", "dish", "retina_cones"}


def enabled(sb, ms=None):
    if isinstance(sb, dict) and "story_film" in sb:
        return bool(sb.get("story_film"))
    return bool((ms or {}).get("story_film", False))


def _note(notes, sid, msg):
    notes.append(f"{sid}: {msg}")


def _fix_camera(cam, sid, notes):
    if not isinstance(cam, dict):
        return cam
    mv = str(cam.get("move") or "")
    if mv in SNAP_MOVES:
        cam["move"] = "push_in"
        _note(notes, sid, f"camera {mv} → push_in (không giật máy)")
    if cam.get("handheld"):
        cam["handheld"] = False
        _note(notes, sid, "tắt rung tay máy (handheld)")
    if cam.get("move") == "orbit_slow":
        ang = float(cam.get("angle") or 75)
        if ang > ORBIT_MAX_DEG:
            cam["angle"] = ORBIT_MAX_DEG
            _note(notes, sid, f"orbit {ang:.0f}° → {ORBIT_MAX_DEG}° (không xoay vòng quanh vật)")
    return cam


# Vật tự có nhịp sinh lý trong engine (anatomy.js: tim lub-dub, phổi thở, màng bụng cọ) — động từ "heartbeat/pulse"
# của verb_motion phóng to-thu nhỏ CẢ THÂN → cả khung phồng-xẹp (jitter đo 59 % ở shot tim, vòng 2 tuần 27).
SELF_ANIMATED = {"body", "torso", "anatomy"}
PULSE_VERBS = {"heartbeat", "pulse", "throb", "beat", "breathe"}


def _fix_props(props, sid, notes):
    for pr in props or []:
        if not isinstance(pr, dict):
            continue
        if pr.get("edge_foreground") or pr.get("foreground_edge"):
            pr.pop("edge_foreground", None)
            pr.pop("foreground_edge", None)
        if pr.get("type") == "card2d" and "anim_step" not in pr:
            pr["anim_step"] = 1
        for pa in pr.get("prop_actions") or []:
            if not isinstance(pa, dict) or str(pa.get("action") or "").lower() != "pulse":
                continue
            amp = float(pa.get("amp", 0.14))
            pa["amp"] = min(amp, PULSE_MAX_AMP)
            pa["freq"] = 0.5
            pa["dur_sec"] = max(float(pa.get("dur_sec", 0.8)), 0.8)
        if pr.get("stationary"):
            # verb_motion đọc "drink as you GO" thành dáng chạy + khoá dời người 2,4 m → người uống nước trượt ra
            # khỏi khung (vòng 2 tuần 27, C09 tim). `stationary: true` là lời tác giả: đứng tại chỗ làm việc của mình.
            keys = [k for k in pr.get("keys") or [] if isinstance(k, dict)]
            ats = [k["at"] for k in keys if isinstance(k.get("at"), (list, tuple))]
            moved = len({tuple(a) for a in ats}) >= 2
            if moved or pr.get("gait"):
                anchor = list(pr.get("at") or (ats[0] if ats else [0, 0, 0]))
                for k in keys:
                    k.pop("at", None)
                pr["keys"] = [k for k in keys if set(k) - {"u", "ease"}]
                if not pr["keys"]:
                    pr.pop("keys")
                pr["at"] = anchor
                pr.pop("gait", None)
                _note(notes, sid, f"{pr.get('id') or pr.get('type')} stationary: bỏ khoá dời vị trí/dáng đi tự sinh")
        if pr.get("type") in SELF_ANIMATED and isinstance(pr.get("do"), list):
            kept = [d for d in pr["do"] if not (isinstance(d, dict) and str(d.get("verb")) in PULSE_VERBS)]
            if len(kept) != len(pr["do"]):
                _note(notes, sid, f"bỏ {len(pr['do']) - len(kept)} nhịp phồng cả khối trên {pr.get('id') or pr.get('type')}"
                                  " (cơ quan tự đập/thở trong engine)")
                pr["do"] = kept
        if pr.get("type") in RIGID_TYPES and isinstance(pr.get("do"), list):
            kept = [d for d in pr["do"] if not (isinstance(d, dict) and str(d.get("verb")) in ("squash", "squash_stretch"))]
            if len(kept) != len(pr["do"]):
                who = pr.get("id") or pr.get("type")
                _note(notes, sid, f"bỏ {len(pr['do']) - len(kept)} cú bóp méo (squash) trên {who}")
                pr["do"] = kept


def brief_block(plan=None):
    """Mục "Story-film v2" cho brief storyboard — chỉ khi cờ bật (plan hoặc brand/motion_system.json)."""
    ms = load_json(os.path.join(ROOT, "brand", "motion_system.json"), {}) or {}
    if not ((plan or {}).get("story_film") or ms.get("story_film")):
        return ""
    p = os.path.join(ROOT, "prompts", "blocks", "story_film.md")
    return open(p, encoding="utf-8").read().strip() if os.path.exists(p) else ""


def _locomotion():
    return load_json(os.path.join(ROOT, "config", "locomotion.json"), {}) or {}


def _verb_motion_keys(keys):
    """Cặp khoá verb_motion._ensure_travel_keys tự sinh khi lời có động từ chạy/đi: u0 → u1 'sine', chỉ đổi x, không gì
    khác — không phải tác giả đặt đường đi (vòng 3 tuần 27: "halfway through a run" làm người chạy rời khung vì máy đứng)."""
    if len(keys) != 2 or set(keys[0]) != {"u", "at"} or set(keys[1]) != {"u", "at", "ease"} or keys[1].get("ease") != "sine":
        return False
    a, b = keys[0].get("at"), keys[1].get("at")
    return (keys[0].get("u") == 0 and keys[1].get("u") == 1 and isinstance(a, list) and isinstance(b, list)
            and len(a) == len(b) == 3
            and a[1:] == b[1:] and a[0] != b[0])


def _auto_travel(params, sid, notes):
    """Nhân vật chạy/đi/cưỡi/đạp chưa khai travel/path/stationary → tự đi tới với tốc độ thật + máy bám theo."""
    lc = _locomotion()
    speeds = lc.get("speeds_mps") or {}
    if str(params.get("set") or "") in set(lc.get("never_auto_travel_sets") or []):
        return
    movers = []
    for pr in params.get("props") or []:
        if not isinstance(pr, dict) or pr.get("ride_of") or pr.get("stationary") or pr.get("path"):
            continue
        act = str(pr.get("action") or pr.get("gait") or "").lower()
        if act not in speeds:
            continue
        keys = [k for k in pr.get("keys") or [] if isinstance(k, dict)]
        if (pr.get("ease_reason") or _verb_motion_keys(keys)) and not pr.get("travel"):
            # verb_motion (A3) tự sinh keyframe đi ~1 m cả shot (ngựa phi 0,26 m/s = chạy tại chỗ) → thay bằng tốc độ thật
            first = next((k["at"] for k in keys if isinstance(k.get("at"), (list, tuple))), pr.get("at"))
            for k in keys:
                k.pop("at", None)
            pr["keys"] = [k for k in keys if set(k) - {"u", "ease"}] or [{"u": 0}]
            if first is not None:
                pr["at"] = list(first)
            pr.pop("ease_reason", None)
            keys = pr["keys"]
        if len({tuple(k["at"]) for k in keys if isinstance(k.get("at"), (list, tuple))}) >= 2:
            continue                       # tác giả đã tự cho nhân vật đi bằng keyframe
        if not pr.get("travel"):
            pr["travel"] = speeds[act]
            _note(notes, sid, f"{pr.get('id') or pr.get('type')} {act} → đi tới {speeds[act]} m/s (không chạy tại chỗ)")
        movers.append(pr)
    cam = params.get("camera")
    if movers and movers[0].get("id") and (cam is None or (isinstance(cam, dict) and cam.get("move") != "follow_lock")):
        base = dict(cam) if isinstance(cam, dict) else {}
        base.update(lc.get("follow_camera") or {"move": "follow_lock"})
        base["of"] = movers[0]["id"]
        for k in ("angle", "dist", "look"):     # khoảng cách cũ tính cho máy đứng yên → để follow tự đo theo cả người + ngựa
            base.pop(k, None)
        if movers[0].get("type") == "card2d":
            # nhân vật giấy là tấm phẳng hướng +z: máy bám ngang gần vuông góc (follow_lock mặc định lệch 18°+28° làm
            # tấm giấy bị xiên); lấy cả người + ngựa, không cận vào một bộ phận
            base["azim"], base["elev"] = base.get("azim", 6), base.get("elev", 6)
            params.setdefault("fill", 0.5)
        params["camera"] = base
        _note(notes, sid, f"máy bám theo {movers[0]['id']} (follow_lock)")


CARD_AZIM_MAX = 30.0


def _card_angle(params, sid, notes):
    """Vòng 3 tuần 27: nhân vật giấy (card2d) là tấm phẳng — máy nhìn lệch > 30° thấy tấm xiên thành bóng mờ / cạnh giấy
    (review: "nhân vật biến mất", shot nhìn từ phía trước người chạy). Kẹp góc máy quanh nhân vật giấy về ±30°."""
    cam = params.get("camera")
    if not isinstance(cam, dict) or not cam.get("of"):
        return
    tgt = next((pr for pr in params.get("props") or [] if isinstance(pr, dict) and pr.get("id") == cam["of"]), None)
    if not tgt or tgt.get("type") != "card2d" or not isinstance(cam.get("azim"), (int, float)):
        return
    az = float(cam["azim"])
    if abs(az) > CARD_AZIM_MAX:
        cam["azim"] = CARD_AZIM_MAX if az > 0 else -CARD_AZIM_MAX
        _note(notes, sid, f"góc máy {az:.0f}° → {cam['azim']:.0f}° (nhân vật giấy nhìn xiên thành cạnh)")


def _dressing():
    return load_json(os.path.join(ROOT, "config", "set_dressing.json"), {}) or {}


def dress_variant(params, cfg=None):
    """Biến thể bày biện cho một shot: params.dress → chữ trong params.place → mặc định theo set. None = không bày."""
    cfg = cfg or _dressing()
    var = cfg.get("variants") or {}
    want = params.get("dress")
    if want is False:
        return None
    if isinstance(want, str) and want in var:
        return want
    place = str(params.get("place") or "").lower()
    for pat, name in cfg.get("keywords") or []:
        if place and re.search(pat, place) and name in var and var[name].get("set") == params.get("set"):
            return name
    name = (cfg.get("defaults_by_set") or {}).get(str(params.get("set") or ""))
    return name if name in var else None


def _apply_dressing(params, sid, notes):
    """S4: nơi chốn đầy đủ đồ vật thật (≥ 12 món) thay diorama trống; lặp dọc quãng đường nếu nhân vật đi xa."""
    if params.get("_dressed") or _inside(params):
        return
    cfg = _dressing()
    name = dress_variant(params, cfg)
    if not name:
        return
    v = cfg["variants"][name]
    so = params.setdefault("set_opts", {})
    for k, val in (v.get("set_opts") or {}).items():
        if k == "colors" and isinstance(val, dict):
            so["colors"] = {**val, **(so.get("colors") or {})}
        else:
            so.setdefault(k, val)
    rp = cfg.get("repeat") or {}
    sec = float(rp.get("assume_shot_sec", 8.0))
    spd = max([float(pr["travel"]) for pr in params.get("props") or []
               if isinstance(pr, dict) and isinstance(pr.get("travel"), (int, float))] or [0.0])
    half = max(float(rp.get("min_half_span_m", 6.0)), spd * sec / 2 + float(rp.get("margin_m", 5.0)))
    out = []
    for k, it in enumerate(v.get("items") or []):
        x0, y0, z0 = (list(it.get("at") or [0, 0, 0]) + [0, 0, 0])[:3]
        xs = [x0]
        if it.get("repeat"):
            step = float(it["repeat"])
            n = int(half // step)
            xs = [x0 + i * step for i in range(-n, n + 1)]
        for j, x in enumerate(xs):
            if len(out) >= int(rp.get("max_items", 60)):
                break
            cyc = it.get("cycle") or [it["type"]]
            jit = float(it.get("jitter") or 0)
            dx = (((k * 7 + j * 13) % 11) / 10.0 - 0.5) * jit
            pr = {"type": cyc[j % len(cyc)], "at": [round(x + dx, 3), y0, z0], "frame": False, "role": "dressing",
                  "auto_actions": False, "ground_snap": False, "id": f"dress_{k}_{j}"}
            for key in ("h", "rot", "anim", "colors"):
                if key in it:
                    pr[key] = it[key]
            out.append(pr)
    params["props"] = list(params.get("props") or []) + out
    params["_dressed"] = name
    _note(notes, sid, f"bày biện '{name}' ({len(out)} món) — nơi chốn thật, không diorama trống")


def _inside(params):
    s = str(params.get("set") or "")
    return s in ("black", "inside_body") or bool(params.get("inside_view")) or bool(params.get("location_spec"))


def apply_story_film(sb):
    """Áp chế độ phim lên storyboard đã normalize (idempotent)."""
    if not isinstance(sb, dict):
        return sb
    notes = []
    blender_film = any(isinstance(t, dict) and t.get("blender") for t in (sb.get("takes") or {}).values())
    allowed_tr = (*STORY_TRANSITIONS, "iris_match", "whip_match") if blender_film else STORY_TRANSITIONS
    for sh in sb.get("shots") or []:
        if not isinstance(sh, dict):
            continue
        sid = sh.get("id", "?")
        tr = sh.get("transition_in")
        if tr and tr not in allowed_tr and tr != "auto":
            new = TRANSITION_MAP.get(tr, "cut")
            sh["transition_in"] = new
            _note(notes, sid, f"chuyển cảnh {tr} → {new}")
        if sh.pop("edge_foreground", None):
            _note(notes, sid, "bỏ thanh tiền cảnh giả (edge_foreground)")
        code = sh.get("code")
        if not isinstance(code, dict):
            continue
        params = code.get("params")
        if not isinstance(params, dict):
            continue
        if params.pop("edge_foreground", None):
            _note(notes, sid, "bỏ thanh tiền cảnh giả (edge_foreground)")
        cam = params.get("camera")
        if isinstance(cam, dict):
            _fix_camera(cam, sid, notes)
        elif isinstance(cam, list):
            for k in cam:
                if isinstance(k, dict) and k.get("handheld"):
                    k["handheld"] = False
        _fix_props(params.get("props"), sid, notes)
        _auto_travel(params, sid, notes)
        _card_angle(params, sid, notes)
        _apply_dressing(params, sid, notes)
    if notes:
        prev = [n for n in sb.get("_story_film_notes") or [] if n not in notes]
        sb["_story_film_notes"] = prev + notes
    return sb
