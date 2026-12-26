"""D-055 — phim một cú máy liền dựng bằng Blender, viết lại từ kịch bản đã duyệt. Lời, nguồn, tiêu đề giữ nguyên; chỉ đổi cách kể bằng hình.

    python scripts/blender_films.py [--only foot]      ghi projects/<slug>-3d/storyboard.json (bản cũ không bị đụng)
    python scripts/blender_film.py <slug>-3d           xem nháp
    python studio.py video <slug>-3d --yes --no-open --look-ok

Một phim mới cần: vật và dáng người (tracks), đường máy (`eye`), và các kênh nhìn xuyên của `blender` (xem engines/closeup/inside.py)."""
import argparse
import math
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from scripts import week_2027_01_05 as jan05  # noqa: E402
from scripts.relive import upgrade  # noqa: E402
from vidlib.common import save_json  # noqa: E402

during = jan05.during


def eye(sid, when, pos, look, lens=36, subject="foot"):
    """Một mốc máy bằng toạ độ thật (mét, y lên, người quay mặt về +z). `when` = u trong câu, hoặc từ đang đọc."""
    d = [p - q for p, q in zip(pos, look, strict=True)]
    dist = math.hypot(*d)
    return {"shot": sid, **({"word": when} if isinstance(when, str) else {"u": when}), "subject": "man", "subject_index": subject, "look": list(look), "dist": round(dist, 4),
            "elev": round(math.degrees(math.asin(d[1] / dist)), 3), "azim": round(math.degrees(math.atan2(d[0], d[2])), 3), "fov": round(math.degrees(2 * math.atan(18 / lens)), 2)}


def chan(*rows):
    """Mốc giá trị: (cảnh, từ đang đọc hoặc u, giá trị[, "smooth"])."""
    return [{"shot": s, **({"word": w} if isinstance(w, str) else {"u": w}), "v": v, **({"ease": e[0]} if e else {})} for s, w, v, *e in rows]


def one_take(sb, *, env, props, flight, blender, covers=(), **take):
    """Đổi phim nhiều nơi, nhiều nhát cắt thành một không gian, một cú máy. covers = [(câu, u, độ phóng)] cho bìa T1, T2, T3."""
    for v, (sid, u, zoom) in zip(sb["thumbnail"]["variants"], covers, strict=False):
        v.update(frame={"shot": sid, "u": u}, zoom=zoom)
    t = sb["takes"]["T1"]
    react = {p["id"]: p["react"] for p in t["props"] if p.get("react")}
    for k in ("scenes", "cuts", "closeups"):
        t.pop(k, None)
    for p in props:
        if p["id"] in react:
            p.setdefault("react", react[p["id"]])
    sb.pop("story_hud", None)                                              # máy đi khắp khung: tiêu đề đứng yên ở đỉnh sẽ đè mặt và nhãn
    t.update(env=env, halo_of=props[0]["id"], props=props, flight=flight, glide=True, blender=blender, **take)
    sb["slug"] += "-3d"
    return sb


def at(sid, when):
    return {"shot": sid, **({"word": when} if isinstance(when, str) else {"u": when})}


def cam(stage, *keys, **kw):
    """Một góc máy: (câu, từ hoặc u, chỗ đặt máy, chỗ nhìn, ống kính[, thêm]). Máy lướt êm qua các mốc rồi cắt sang góc sau."""
    return {"stage": stage, "keys": [{**at(s, w), "pos": list(p), "look": list(q), "lens": lens, **(more[0] if more else {})} for s, w, p, q, lens, *more in keys], **kw}


def do(sid, when, pose, dur=14, late=0):
    """Từ `when`, người chuyển sang tư thế trong `dur` khung (0 = đổi ngay, dùng khi máy đang ở chỗ khác). late = chờ thêm mấy khung."""
    return {**at(sid, when), "pose": pose, "dur": dur, "late": late}


def mood(**kw):
    """Nét mặt đầy đủ: thứ không ghi thì về 0."""
    return {**dict.fromkeys(("brow", "tilt", "knit", "skew", "shut", "squint", "smile", "sad", "grin", "jaw", "lift"), 0.0), **kw}


TV, FOOT = (0.5, -2.6, 0.95), (-0.24, -0.55, 0.20)
ACT = {
    "CROSS": {"pel": (0.012, 0.025, 0.505), "pelr": (-11, -7, -3), "sp": (6, 4, 2), "ch": (5, 0, 0), "ftR": (-0.045, -0.435, 0.096), "ftrR": (0, -4, 0), "splayR": 0,
              "ftL": (-0.235, -0.475, 0.262), "ftrL": (27, -22, 6), "splayL": -34, "toeL": 0.12},
    "OVER": {"ftL": (-0.02, -0.72, 0.55), "ftrL": (12, -8, 0), "splayL": -12, "pel": (0.0, 0.03, 0.505), "pelr": (-17, -3, -4), "ch": (8, 0, 0)},
    "OUT": {"ftL": (0.050, -0.665, 0.112), "ftrL": (-34, -4, 0), "splayL": 4, "toeL": -0.25, "pel": (0.0, 0.03, 0.505), "pelr": (-13, 2, 0), "sp": (8, 0, 0)},
    "FLAT": {"ftL": (0.115, -0.46, 0.096), "ftrL": (0, 9, 0), "splayL": 7, "toeL": 0, "ftR": (-0.115, -0.44, 0.096), "ftrR": (0, -9, 0), "splayR": 7, "pel": (0, 0.02, 0.505), "pelr": (-9, 0, 0),
             "sp": (5, 0, 0), "ch": (5, 0, 0)},
}


def foot_acting():
    """Xem TV, vắt chân; chân tê, chọc thử không thấy gì; nhấc chân xuống, kiến bò nhăn mặt; đặt chân bằng, xoa bắp chân, thở ra; rồi quen thói vắt lại."""
    grab = {"onL": 1, "atL": (1, 1, 0.20, 0.055, 0.052), "hadL": (-0.35, -0.55, -0.75), "hapL": (-0.85, 0.2, 0.1), "curlL": 0.55,
            "onR": 1, "atR": (1, 1, 0.34, 0.055, -0.050), "hadR": (0.35, -0.55, -0.75), "hapR": (0.85, 0.2, 0.1), "curlR": 0.55}
    rest = {"onL": 1, "atL": (1, 0, 0.66, 0.098, 0.012), "hadL": (-0.18, -1, -0.30), "hapL": (-0.05, 0, -1), "curlL": 0.28, "onR": 1, "atR": (-1, 0, 0.66, 0.098, -0.012),
            "hadR": (0.18, -1, -0.30), "hapR": (0.05, 0, -1), "curlR": 0.28}
    lap = {"onL": 1, "atL": (1, 0, 0.50, 0.100, -0.010), "hadL": (-0.75, -0.75, -0.20), "hapL": (-0.05, 0, -1), "onR": 1, "atR": (1, 0, 0.74, 0.092, -0.030), "hadR": (0.80, -0.65, -0.15), "hapR": (0.05, 0, -1)}
    return [
        do("C01", "does", {"look": FOOT, **mood(tilt=0.7, knit=0.25, brow=0.2), "headr": (4, 0, 5), "toeL": 0.45}, 12),
        do("C01", "asleep", {"toeL": -0.05, "ftrL": (20, -22, 2)}, 10),
        do("C02", "talks", {**ACT["FLAT"], **rest, "look": TV, "headr": (0, 0, 0), **mood(smile=0.30)}, 0),
        do("C03", 0, {"look": TV, "headr": (0, 0, -4), **mood(smile=0.55, brow=0.15), "ch": (8, 0, 0)}, 12),
        do("C03", "when", {**ACT["OVER"], "atL": (1, 0, 0.50, 0.100, 0.0), "atR": (-1, 0, 0.45, 0.10, 0.0)}, 13),
        do("C03", "when", {**ACT["CROSS"], **lap, "headr": (0, 0, 3)}, 16, late=13),
        do("C04", 0, {"look": FOOT, **mood(knit=0.4, tilt=0.4)}, 14),
        do("C04", "messages", {"sp": (20, 6, 4), "ch": (20, 6, 2), "pelr": (-4, -5, -3), "atR": (1, 1, 0.90, 0.085, -0.02), "hadR": (0.30, -0.45, -0.85), "hapR": (0.2, 0.9, -0.3), "curlR": 0.15, "headr": (4, 0, 4)}, 18),
        do("C04", "foot", {"atR": (1, 1, 0.97, 0.070, -0.02), "ftrL": (31, -20, 6)}, 5),
        do("C04", "goes", {"atR": (1, 1, 0.92, 0.120, -0.02), "ftrL": (27, -22, 6), **mood(tilt=0.9, brow=0.7, sad=0.35)}, 7),
        do("C04", "quiet", {"atR": (1, 1, 0.97, 0.070, -0.02), "ftrL": (31, -20, 6)}, 5),
        do("C05", 0, {**grab, "sp": (13, 3, 2), "ch": (12, 2, 0), "pelr": (-8, -4, -2), "headr": (2, 0, 0), **mood(knit=0.6, squint=0.3)}, 9),
        do("C05", "you", {**ACT["OVER"], "sp": (6, 0, 0), "ch": (6, 0, 0)}, 13, late=5),
        do("C05", "you", {**ACT["OUT"], "ch": (12, 0, 0), "ftR": (-0.105, -0.44, 0.096), "splayR": 6, **mood(knit=0.7, squint=0.5, grin=0.35)}, 17, late=18),
        do("C06", 0, {"look": (0.05, -0.75, 0.15), "atL": (1, 0, 0.80, 0.090, 0.030), "hadL": (-0.30, -0.8, -0.6), "atR": (1, 0, 0.62, 0.095, -0.040), "hadR": (0.5, -0.8, -0.4), "curlL": 0.5, "curlR": 0.5, "headr": (0, 0, 4)}, 14),
        do("C06", "you", {"toeL": 1.0, "ftrL": (-22, -8, 0), "sp": (12, 0, 0), "ch": (13, 0, 0), "elbL": 52, "elbR": 52, "headr": (-3, 4, -7), **mood(grin=1.0, squint=0.95, knit=1.0, lift=0.7)}, 6),
        do("C06", "pins", {"look": (0.30, -1.5, 1.12), "headr": (-5, 0, 8), "sp": (9, 0, 0), "ch": (8, 0, 0)}, 7),
        do("C06", "and", {"toeL": -0.55, "ftrL": (-40, -2, 0), "headr": (2, -6, -6), "curlL": 0.75, "curlR": 0.75}, 7),
        do("C07", 0, {"look": (0.05, -0.75, 0.15), "toeL": 0.25, "ftrL": (-30, -5, 0), "sp": (16, 0, 0), "ch": (17, 0, 0), "headr": (2, 0, 6), **mood(tilt=0.6, brow=0.7, jaw=0.15)}, 16),
        do("C07", "poking", {"toeL": -0.35, "ftrL": (-36, 4, 0)}, 12),
        do("C08", 0, {**ACT["FLAT"], "ftL": (0.090, -0.50, 0.200), "ftrL": (8, 4, 0), "look": (0.15, -0.6, 0.3), **mood(squint=0.35, knit=0.2)}, 0),
        do("C08", 0, {**ACT["FLAT"], "atL": (1, 0, 0.80, 0.088, 0.055), "hadL": (0.0, -0.75, -0.65), "hapL": (-0.5, 0.2, -0.85), "atR": (1, 0, 0.55, 0.098, -0.030), "hadR": (0.6, -0.75, -0.2)}, 15, late=1),
        do("C08", "and", {"ftL": (0.115, -0.46, 0.121), "ftrL": (16, 9, 0), "atR": (1, 0, 0.86, 0.088, -0.030)}, 8),
        do("C08", "give", {"ftL": (0.115, -0.46, 0.096), "ftrL": (0, 9, 0), "atR": (1, 0, 0.55, 0.098, -0.030), **mood(smile=0.25, tilt=0.2)}, 7),
        do("C08", "two", {"ftL": (0.115, -0.46, 0.121), "ftrL": (16, 9, 0), "atR": (1, 0, 0.86, 0.088, -0.030), "look": TV, "pelr": (-13, 0, 0), "ch": (1, 0, 0)}, 8),
        do("C08", "minutes", {"ftL": (0.115, -0.46, 0.096), "ftrL": (0, 9, 0), "headr": (-4, 0, 3), **mood(smile=0.65, squint=0.15)}, 8),
        do("C09", 0, {**ACT["FLAT"], **rest, "look": (0.0, -2.4, 0.95), "headr": (0, 0, 0), **mood(smile=0.5, brow=0.2)}, 0),
        do("C09", "asleep", {**ACT["OVER"], "look": TV, **mood(smile=0.7), "atL": (1, 0, 0.50, 0.100, 0.0), "atR": (-1, 0, 0.45, 0.10, 0.0)}, 12),
        do("C09", "asleep", {**ACT["CROSS"], **lap, **mood()}, 15, late=12),
    ]  # fmt: skip


def foot_cams():
    """Mười ba góc máy: sát sàn, chui vào trong, nhìn xuyên cả người, toàn cảnh, chỗ bị ép, bàn chân tê, …; góc cuối trùng góc đầu nên phim lặp liền."""
    first = ((-0.62, -1.18, 0.13), (-0.10, -0.26, 0.56), 31)
    return [
        cam("room", ("C01", 0, *first, {"focus": ["ankleL", 0, -0.05, 0]}), ("C01", "foot", (-0.56, -1.05, 0.16), (-0.18, -0.38, 0.38), 36, {"focus": ["ankleL", 0, -0.05, 0]}),
            ("C01", 1, ["ballL", -0.045, -0.105, 0.075], ["ballL", 0.0, 0.0, 0.03], 50)),
        cam("nerve", ("C02", 0, (-0.98, 0, 0.0), (-0.3, 0, 0), 30, {"fstop": 5.6}), ("C02", "talks", (-0.44, 0.03, 0.09), (0.55, 0, 0), 25, {"fstop": 5.6, "roll": -6}),
            ("C02", "to", (0.20, 0.09, 0.185), (1.15, 0, 0), 23, {"fstop": 5.6, "roll": 8}), ("C02", "about", (1.58, 0.185, 0.10), (2.55, 0, 0), 22, {"fstop": 5.6, "roll": -4})),
        cam("room", ("C02", "about", (0.95, -1.05, 0.30), (0.04, -0.22, 0.42), 33, {"fstop": 5.6}), ("C02", "hundred", (0.86, -1.32, 0.86), (0.0, -0.05, 0.80), 35, {"fstop": 5.6}),
            ("C02", 1, (0.30, -0.98, 1.30), (0.0, -0.06, 1.18), 42, {"fstop": 5.6})),
        cam("room", ("C03", 0, (0.72, -2.05, 0.90), (0.0, -0.10, 0.66), 40), ("C03", "your", (0.22, -1.80, 0.70), (-0.03, -0.22, 0.58), 40), ("C03", "squash", (-0.22, -1.28, 0.52), (-0.12, -0.32, 0.50), 46)),
        cam("press", ("C03", "squash", (1.45, -0.27, 0.12), (2.25, 0, 0.0), 25, {"fstop": 5.6}), ("C04", 0, (1.80, -0.32, 0.05), (2.30, 0, -0.02), 29, {"fstop": 5.6}), ("C04", "stop", (2.30, -0.36, 0.05), (2.36, 0, -0.03), 27, {"fstop": 5.6}),
            ("C04", "and", (2.72, -0.30, 0.09), (2.34, 0, -0.02), 25, {"fstop": 5.6})),
        cam("room", ("C04", "and", (-0.98, -1.02, 0.72), ["ankleL", 0, -0.04, 0.02], 52, {"fstop": 2.2}), ("C04", 1, (-0.70, -1.22, 0.40), ["ankleL", 0, -0.03, 0.06], 50, {"fstop": 2.2})),
        cam("room", ("C05", 0, (1.12, -1.55, 0.98), (0.0, -0.24, 0.58), 36), ("C05", "and", (0.82, -1.62, 0.62), (0.02, -0.34, 0.48), 36)),
        cam("press", ("C05", "and", (2.62, -0.33, 0.12), (2.28, 0, 0.0), 26, {"fstop": 5.6}), ("C05", "wakes", (2.05, -0.36, 0.07), (2.36, 0, 0.0), 27, {"fstop": 5.6}), ("C05", 1, (1.62, -0.25, 0.17), (2.40, 0, 0.02), 24, {"fstop": 5.6})),
        cam("room", ("C06", 0, (0.36, -1.16, 0.075), (0.07, -0.42, 0.36), 27, {"focus": ["ballL", 0, 0, 0], "fstop": 2.0}), ("C06", "pins", (0.20, -1.06, 0.085), (0.05, -0.42, 0.34), 29, {"focus": ["ballL", 0, 0, 0], "fstop": 2.0})),
        cam("room", ("C06", "pins", (0.42, -1.00, 1.10), (0.02, -0.12, 1.10), 52, {"focus": ["eyes", 0, 0, 0], "fstop": 2.4}), ("C06", 1, (0.25, -0.92, 1.12), (0.01, -0.13, 1.12), 56, {"focus": ["eyes", 0, 0, 0], "fstop": 2.4})),
        cam("room", ("C07", 0, ["ballL", 0.22, -0.20, 0.10], ["ballL", 0.0, 0.03, 0.01], 46, {"fstop": 5.6}), ("C07", "you", ["ballL", -0.06, -0.19, 0.17], ["ballL", 0.0, 0.03, 0.0], 48, {"fstop": 5.6})),
        cam("axon", ("C07", "the", (-0.35, 0.02, 0.01), (0.7, 0.0, 0.0), 24, {"fstop": 4, "roll": 0}), ("C07", "firing", (0.75, -0.03, 0.03), (1.8, 0.02, 0.0), 24, {"fstop": 4, "roll": 22}), ("C07", 1, (1.75, 0.03, -0.01), (2.8, 0.0, 0.0), 23, {"fstop": 4, "roll": 40}), lamp=0.45),
        cam("room", ("C08", 0, (-1.05, -1.50, 0.62), (0.0, -0.26, 0.50), 37), ("C08", 1, (-0.55, -1.78, 0.98), (0.0, -0.14, 0.84), 38), chip=[0.5, 0.118]),
        cam("room", ("C09", 0, (0.45, -2.10, 0.92), (0.0, -0.10, 0.68), 40, {"fstop": 5.6}), ("C09", "asleep", (0.10, -1.95, 0.72), (-0.02, -0.16, 0.62), 39, {"fstop": 5.6}), ("C09", 1, *first, {"focus": ["ankleL", 0, -0.05, 0]})),
    ]  # fmt: skip


def foot():
    """Phòng khách tối, một người trên sofa. Máy lượn xuống bàn chân, chạy theo tín hiệu lên não, vòng về gối bị ép, xuống bàn chân tê, rồi lùi ra."""
    chip = jan05.CHIP
    man = {"id": "man", "type": "seat_person", "at": [0, 0, 0], "clips": ["stand_up"], "chair": False, "tracks": {
        "cross": chan(("C01", 0, 1), ("C02", 0, 1), ("C02", "talks", 0), ("C03", "when", 0), ("C03", "legs", 1, "smooth"), ("C05", "Then", 1), ("C05", "leg", 0, "smooth"), ("C09", "asleep", 0), ("C09", 1, 1, "smooth")),
        "tap": chan(("C08", "legs", 0), ("C08", "give", 1, "smooth"), ("C08", 0.9, 1), ("C09", 0.15, 0, "smooth")),
    }}  # fmt: skip
    props = [
        man,
        during("speed", "label_chip", ("C02", 0.55, "C02", 0.99), of="man", index="head", anchor_offset=[0, 0.33, 0], text="ABOUT 100 MPH", side="up", **chip),
        during("quiet", "label_chip", ("C04", 0.35, "C04", 0.99), of="man", index="foot", anchor_offset=[0, 0.30, 0], text="NO SIGNAL", side="up", **chip),
        during("noise", "label_chip", ("C07", 0.55, "C07", 0.99), of="man", index="man", anchor_offset=[0.36, 0.18, 0], text="RANDOM SIGNALS", side="up", **chip),
        during("wait", "label_chip", ("C08", 0.62, "C08", 0.99), of="man", index="foot", anchor_offset=[0.26, 0.14, 0], text="2 MINUTES", side="up", **chip),
    ]  # fmt: skip
    first = ((0.40, 0.50, 1.26), (0.03, 0.53, -0.04), 31)
    flight = [
        eye("C01", 0, *first),
        eye("C01", 0.78, (0.50, 0.28, 1.04), (0.08, 0.30, 0.04), 33),
        eye("C02", 0.08, (0.62, 0.20, 0.70), (0.12, 0.11, 0.12), 40),
        eye("C02", 0.32, (0.92, 0.42, 0.42), (0.10, 0.32, 0.00), 37),
        eye("C02", 0.56, (0.98, 0.84, 0.20), (0.04, 0.66, -0.22), 34, "head"),
        eye("C02", 0.90, (0.76, 1.16, 0.62), (0.0, 0.94, -0.24), 34, "head"),
        eye("C03", 0.22, (0.60, 1.04, 1.20), (0.0, 0.70, -0.14), 32, "head"),
        eye("C03", 0.58, (0.96, 0.78, 1.14), (0.03, 0.52, -0.04), 32),
        eye("C03", 0.98, (0.84, 0.62, 0.66), (0.05, 0.52, 0.06), 42),
        eye("C04", 0.45, (0.92, 0.42, 0.66), (0.08, 0.40, 0.16), 42),
        eye("C04", 0.98, (0.86, 0.30, 0.86), (0.12, 0.30, 0.30), 44),
        eye("C05", 0.45, (0.62, 0.40, 1.02), (0.05, 0.40, 0.18), 40),
        eye("C05", 0.98, (0.12, 0.32, 1.22), (0.02, 0.46, 0.10), 34),
        eye("C06", 0.62, (-0.22, 0.20, 1.22), (0.0, 0.55, 0.02), 29),
        eye("C07", 0.18, (-0.56, 0.42, 1.14), (0.0, 0.54, -0.04), 30),
        eye("C07", 0.62, (-0.72, 0.82, 1.00), (0.0, 0.66, -0.20), 31, "head"),
        eye("C07", 0.98, (-0.36, 1.00, 1.16), (0.0, 0.80, -0.26), 32, "head"),
        eye("C08", 0.45, (0.30, 0.80, 1.44), (0.0, 0.60, -0.10), 30),
        eye("C08", 0.98, (0.06, 0.62, 1.44), (0.0, 0.55, -0.06), 30),
        eye("C09", 0.50, (-0.26, 0.55, 1.36), (0.01, 0.56, -0.06), 30),
        eye("C09", 1, *first),
    ]  # fmt: skip
    blender = {
        "set": "living_room",
        "side": "L",
        "act": {"base": "SIT", "start": ACT["CROSS"] | mood(look=TV), "keys": foot_acting(),
                "dangle": [{"side": "L", "from": at("C01", 0), "to": at("C02", "talks")}, {"side": "L", "from": at("C03", 0.9), "to": at("C05", 0)}, {"side": "L", "from": at("C09", 0.9), "to": at("C09", 1)}]},
        "cams": foot_cams(),
        "door": chan(("C02", 0, 0.0), ("C02", "talks", 1)),
        "wave": chan(("C01", 0, -0.2), ("C02", 0, -0.2), ("C02", "talks", 1.12), ("C02", 1, 1.12), ("C03", 0, -0.2), ("C08", 1, -0.2), ("C09", 0, 1.12), ("C09", "asleep", 1.12), ("C09", "line", -0.2)),
        "signal": chan(("C02", 0, -0.12), ("C02", "about", 0.0), ("C02", "hundred", 1.1), ("C08", 1, 1.1), ("C09", 0, -0.12), ("C09", "asleep", 1.1)),
        "beat": chan(("C02", 0, 6), ("C08", 1, 6), ("C09", 0, 9), ("C09", "line", 9), ("C09", "down", 0)),
        "press": chan(("C03", "legs", 0), ("C03", "squash", 0.10), ("C03", "line", 1, "smooth"), ("C05", "nerve", 1), ("C05", "wakes", 0, "smooth")),
        "cut": chan(("C03", "squash", 0), ("C03", 0.98, 1), ("C05", "nerve", 1), ("C05", "wakes", 0)),
        "noise": chan(("C05", "nerve", 0), ("C05", "back", 0.8), ("C06", 1, 0.8), ("C07", 0, 1), ("C07", 1, 1), ("C08", 0, 0)),
        "numb": chan(("C01", 0, 0.85), ("C02", 0, 0.85), ("C02", 1, 0), ("C04", "and", 0.35), ("C04", "quiet", 1), ("C05", 1, 1), ("C06", "needles", 0.15), ("C07", 1, 0), ("C09", "line", 0), ("C09", 1, 0.85)),
        "prick": chan(("C05", 1, 0), ("C06", "when", 0.25), ("C06", "feel", 1), ("C07", 0.6, 1), ("C08", 0, 0.6), ("C08", "two", 0)),
        "brain": chan(("C02", "about", 0), ("C02", "hundred", 0.9), ("C02", 1, 0.6), ("C09", 0, 0.1), ("C09", "asleep", 0.9), ("C09", "line", 0)),
    }  # fmt: skip
    sb = upgrade(jan05.foot())
    sb["publish"]["youtube_shorts"]["pinned_comment"] = "Be honest: do you wait it out, or try to walk on it anyway?"
    return one_take(sb, env={"kind": "home", "spot": "rug", "at": [0, 0, 0]}, props=props, flight=flight, blender=blender,
                    covers=[("C04", 0.9, 1.0), ("C03", 0.95, 1.0), ("C02", 0.30, 1.0)])  # fmt: skip


FILMS = {"foot": foot}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--only", choices=tuple(FILMS))
    a = ap.parse_args(argv)
    for name, fn in FILMS.items():
        if a.only in (None, name):
            sb = fn()
            p = os.path.join(ROOT, "projects", sb["slug"], "storyboard.json")
            os.makedirs(os.path.dirname(p), exist_ok=True)
            save_json(p, sb)
            print(p)


if __name__ == "__main__":
    main()
