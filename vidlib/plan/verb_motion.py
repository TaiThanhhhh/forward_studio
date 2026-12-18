"""PHẦN A3 — Gắn hành động cho nhân vật (3D creature + 2D card2d) từ động từ trong lời đọc (config/verb_actions.json)."""
import copy
import json
import math
import os
import re

from ..common import ROOT

VERB_CONFIG_PATH = os.path.join(ROOT, "config", "verb_actions.json")

_CREATURE_TYPES = frozenset({
    "creature", "adult", "kid", "child", "horse", "dog", "cat", "fox", "wolf",
    "bear", "rabbit", "pig", "cow", "sheep", "chicken", "bird", "duck",
    "penguin", "fish", "frog", "turtle", "dino", "dinosaur",
})
_HUMAN_3D_TYPES = frozenset({"adult", "kid", "child", "mannequin", "human3d", "runner3d", "runner"})
_ROAD_SETS = frozenset({"track", "stadium", "street", "rain_street", "meadow", "diorama"})


def load_verb_table():
    if not os.path.exists(VERB_CONFIG_PATH):
        return []
    with open(VERB_CONFIG_PATH, encoding="utf-8") as fh:
        return (json.load(fh) or {}).get("verbs") or []


def detect_verbs(vo_text):
    """Trả về danh sách entry động từ khớp trong lời đọc (ưu tiên theo thứ tự trong config/verb_actions.json)."""
    low = str(vo_text or "").lower()
    if not low.strip():
        return []
    hits = []
    for entry in load_verb_table():
        kws = entry.get("keywords") or []
        for kw in kws:
            if re.search(rf"(?<![a-z0-9]){re.escape(str(kw).lower())}(?![a-z0-9])", low):
                hits.append(entry)
                break
    return hits


def _is_inside_params(p):
    fr = p.get("frame") if isinstance(p.get("frame"), dict) else {}
    shell = str(p.get("shell") or "").lower()
    if p.get("void_ok") or p.get("cutaway") or p.get("explode") or p.get("inside_view") or fr.get("dive"):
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


def _has_position_motion(pr):
    pts = []
    if isinstance(pr.get("at"), list) and len(pr["at"]) >= 3:
        pts.append([float(x) for x in pr["at"][:3]])
    for k in pr.get("keys") or []:
        if isinstance(k, dict) and isinstance(k.get("at"), list) and len(k["at"]) >= 3:
            pts.append([float(x) for x in k["at"][:3]])
    if len(pts) < 2:
        return False
    return any(math.dist(a, b) > 0.08 for a, b in zip(pts, pts[1:]))


def _ensure_travel_keys(pr, dist_m, y_override=None):
    if _has_position_motion(pr) or dist_m <= 0:
        return
    base = pr.get("at") if isinstance(pr.get("at"), list) and len(pr["at"]) >= 3 else [0.0, 0.0, 0.0]
    x0, y0, z0 = float(base[0]), float(base[1] if y_override is None else y_override), float(base[2])
    half = round(dist_m * 0.5, 3)
    pr["at"] = [round(x0 - half, 3), round(y0, 3), round(z0, 3)]
    keys = list(pr.get("keys") or [])
    keys.append({"u": 0.0, "at": [round(x0 - half, 3), round(y0, 3), round(z0, 3)]})
    keys.append({"u": 1.0, "at": [round(x0 + half, 3), round(y0, 3), round(z0, 3)], "ease": "sine"})
    pr["keys"] = keys


def _is_card2d_char(pr):
    if str(pr.get("type") or "").lower() != "card2d":
        return False
    draw = str(pr.get("draw") or pr.get("icon") or "").lower()
    return draw.startswith("rig:") or draw == "human" or bool(pr.get("rig_human"))


def _is_creature_char(pr):
    pt = str(pr.get("type") or "").lower()
    return pt in _CREATURE_TYPES or bool(pr.get("species"))


def apply_verb_motion(sb):
    """Khi cờ `visual_fix_a` bật: gắn hành động, gait, chuyển động và đường chạy theo động từ trong lời đọc."""
    out = copy.deepcopy(sb)
    for s in out.get("shots") or []:
        if not isinstance(s, dict):
            continue
        c = s.get("code") or {}
        if c.get("scene") != "stage" or c.get("engine") not in (None, "three"):
            continue
        p = c.setdefault("params", {})
        if _is_inside_params(p):
            continue
        vo = str(s.get("vo") or "")
        verbs = detect_verbs(vo)
        if not verbs:
            continue
        props = p.setdefault("props", [])
        # Lời nhắc tới nhiều động từ ("riders and runners") → động từ khớp hành động tác giả đã ghi cho nhân vật thắng
        # (vòng 2 tuần 27: C05 "what do riders and runners have in common?" từng đặt người chạy lên lưng ngựa tự sinh).
        authored = {str(pr.get("action") or "").lower() for pr in props
                    if isinstance(pr, dict) and pr.get("type") == "card2d" and pr.get("action")}
        v = next((e for e in verbs if str(e.get("action2d") or e.get("verb") or "").lower() in authored), verbs[0])
        verb_name = v.get("verb")
        dist = float(v.get("move_dist_m") or 0.0)

        # Đường chạy / mặt đất cho cảnh chạy hoặc cưỡi ngựa
        cur_set = str(p.get("set") or "black").lower()
        if v.get("needs_road") and cur_set not in _ROAD_SETS and v.get("suggested_set"):
            p["set"] = v["suggested_set"]
            s["place"] = v["suggested_set"]

        if verb_name == "ride":
            mount_sp = v.get("mount_species") or "horse"
            horse = next(
                (pr for pr in props if isinstance(pr, dict) and (
                    str(pr.get("type") or "").lower() == mount_sp
                    or str(pr.get("species") or "").lower() == mount_sp
                    # tuần 27 (R12): ngựa cắt giấy `card2d rig:horse` cũng là con ngựa — trước đây bị bỏ qua nên tool
                    # thêm ngựa 3D thứ hai và lấy nhầm chính con ngựa 2D làm "người cưỡi" (nhấc lên y = 1,18 m)
                    or (_is_card2d_char(pr) and str(pr.get("draw") or "").lower() == f"rig:{mount_sp}")
                )),
                None,
            )
            authored_rider = next(
                (pr for pr in props if isinstance(pr, dict) and pr is not horse and (
                    _is_card2d_char(pr) or str(pr.get("type") or "").lower() in _HUMAN_3D_TYPES)),
                None,
            )
            seated = authored_rider is not None and (
                str(authored_rider.get("action") or authored_rider.get("gait") or "").lower() in ("sit", "ride")
                or "seat_y" in authored_rider)
            if horse is not None and authored_rider is not None and (
                    horse.get("keys") or authored_rider.get("keys") or seated):
                # Tác giả đã tự dựng ngựa + người (có khoá/ngồi sẵn) → giữ nguyên bố cục; chỉ ghim người ĐANG NGỒI lên
                # lưng ngựa (stage.js `ride_of` + `seat_y`), người đứng/chạy cạnh ngựa thì để yên
                if seated:
                    authored_rider.setdefault("ride_of", horse.get("id", "mount_horse"))
                continue
            if horse is None:
                horse = {"id": "mount_horse", "type": mount_sp, "gait": v.get("mount_gait", "trot"), "at": [-1.0, 0.0, 0.0]}
                props.append(horse)
            else:
                if not horse.get("gait") or horse.get("gait") == "idle":
                    horse["gait"] = v.get("mount_gait", "trot")
            _ensure_travel_keys(horse, dist)
            seat_y = float(v.get("rider_seat_y") or 1.18)
            rider = next(
                (pr for pr in props if isinstance(pr, dict) and pr is not horse and (
                    _is_card2d_char(pr) or str(pr.get("type") or "").lower() in _HUMAN_3D_TYPES
                )),
                None,
            )
            if rider is None:
                rider = {"id": "rider", "type": "adult", "gait": "sit", "at": [-1.0, seat_y, 0.0]}
                props.append(rider)
            if _is_card2d_char(rider):
                rider["action"] = v.get("action2d", "ride")
            else:
                rider["gait"] = v.get("gait", "sit")
            # Đồng bộ quỹ đạo người cưỡi trên lưng ngựa
            rider["at"] = [horse["at"][0], seat_y, horse["at"][2]]
            rider["keys"] = [
                {**copy.deepcopy(k), "at": [k["at"][0], seat_y, k["at"][2]]}
                for k in (horse.get("keys") or [])
                if isinstance(k, dict) and isinstance(k.get("at"), list)
            ]
            rider.setdefault("ride_of", horse.get("id", "mount_horse"))
            continue

        # Các động từ khác: gán gait / action2d + di chuyển cho nhân vật
        for pr in props:
            if not isinstance(pr, dict):
                continue
            if _is_card2d_char(pr):
                if not pr.get("action") or pr.get("action") == "idle":
                    pr["action"] = v.get("action2d") or "run"
                if v.get("expr") and not pr.get("expr"):
                    pr["expr"] = v["expr"]
                _ensure_travel_keys(pr, dist)
            elif _is_creature_char(pr):
                if not pr.get("gait") or pr.get("gait") == "idle":
                    pr["gait"] = v.get("gait") or "run"
                if v.get("expr") and not pr.get("expr"):
                    pr["expr"] = v["expr"]
                _ensure_travel_keys(pr, dist)
            elif str(pr.get("type") or "").lower() in _HUMAN_3D_TYPES:
                if not pr.get("pose") or pr.get("pose") == "idle":
                    pr["pose"] = "run" if verb_name == "run" else v.get("gait", "walk")
                _ensure_travel_keys(pr, dist)
    return out
