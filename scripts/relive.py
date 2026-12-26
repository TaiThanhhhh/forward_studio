"""Áp mọi kiến thức mới cho kịch bản viết trước đó (D-050): một lớp chạy SAU khi sinh storyboard, không sửa tay từng vật.

    sb = remake(sb, look={...}, new=[...], edit={...}, moods={...}, foley=[...], sounds={...})

Tự làm cho mọi phim: độ dài theo lời đọc (bỏ khung giây cố định), da thật + phông bậc cao (D-048, D-049), nhãn và mũi tên hiện đúng từ
đang đọc (D-047), nét mặt của nhân vật theo vai trò của câu. `new` chèn câu mới rồi tự đánh số lại mọi mốc máy quay, vật, nguồn."""

import copy
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from scripts import closeup_cuts  # noqa: E402
from scripts.sample_minimal_studio import take_shot  # noqa: E402
from vidlib.plan import wordsync  # noqa: E402

# vai trò của câu → tâm trạng của người trong cảnh; `moods` của từng phim ghi đè chỗ nào nội dung đòi khác
MOOD = {"hook": "doubt", "setup": "calm", "evidence": "focus", "escalate": "worry", "rehook": "surprise", "mechanism": "focus", "answer": "relief", "takeaway": "joy", "loop": "joy"}
ACT = {"rehook": "glance_l", "answer": "nod", "takeaway": "nod"}
# sa bàn có người thấy mặt; False = tay đang cầm/bám vật nên chỉ đổi đầu và mặt
FACES = {"gym_lift": False, "book_drop": False, "seat_person": True, "hill_run": True, "stair_walk": False, "wind_rider": False, "morning_desk": False, "arm_walk": True,
         "tug_line": False, "cramp_runner": True, "ice_spin": False, "habit_path": True, "elevator_car": True, "new_face": False, "mannequin": False}  # fmt: skip
SID = re.compile(r"^C\d\d$")


def renumber(node, to):
    """Đổi mã cảnh ở mọi nơi trong storyboard (khoá máy quay, vật, nguồn, bìa)."""
    if isinstance(node, dict):
        return {to.get(k, k): renumber(v, to) for k, v in node.items()}
    if isinstance(node, list):
        return [renumber(v, to) for v in node]
    return to.get(node, node) if isinstance(node, str) and SID.match(node) else node


def insert(sb, new):
    """Chèn câu: new = [(mã cảnh MỚI, nhịp, chuyện, câu đọc, [claim], từ khoá)], mã đã tính theo thứ tự sau khi chèn."""
    fresh = {n[0] for n in new}
    ids = [s["id"] for s in sb["shots"]]
    slots = [f"C{i + 1:02d}" for i in range(len(ids) + len(new))]
    to = dict(zip(ids, [s for s in slots if s not in fresh]))
    sb = renumber(sb, to)
    by = {s["id"]: s for s in sb["shots"]} | {n[0]: take_shot(n[0], n[1], n[2], n[3], 3, list(n[4]), n[5]) for n in new}
    sb["shots"] = [by[s] for s in slots]
    for p in sb["takes"]["T1"]["props"]:  # nhãn tắt ở đầu cảnh kế: tắt ngay đầu câu mới, không kéo dài qua cả câu đó
        ks = p.get("keys") or []
        for a, b in zip(ks, ks[1:]):
            gap = slots.index(b["shot"]) - slots.index(a["shot"])
            if gap > 1 and b.get("u", 1) <= 0.13 and b.get("reveal") is None:
                b["shot"] = slots[slots.index(a["shot"]) + 1]
    return sb


def on_words(sb):
    """Nhãn, mũi tên của phim cũ đặt theo phần trăm cảnh: dời về đúng đầu từ gần nhất, có giọng thật thì khớp theo giọng."""
    marks = {s["id"]: (wordsync.guess_marks(s["vo"], s["target_sec"]), s["target_sec"]) for s in sb["shots"]}
    for p in sb["takes"]["T1"]["props"]:
        ks = p.get("keys") or []
        for a, b in zip(ks, ks[1:]):
            if a.get("visible") is not True or "u" not in a or "u" not in b or not 0.04 < a["u"] < 0.9 or a["shot"] != b["shot"]:
                continue
            m, sec = marks[a["shot"]]
            i = min(range(len(m)), key=lambda j: abs(m[j]["start"] - a["u"] * sec))
            word = m[i]["w"].strip(".,:;?!").lower()
            nth = sum(q["w"].strip(".,:;?!").lower() == word for q in m[: i + 1])
            for k, off in ((a, -0.03), (b, 0.2)):
                k.pop("u")
                k.update({"word": word, "offset": off, **({"nth": nth} if nth > 1 else {})})
    return sb


def faces(sb, moods):
    """Nét mặt theo câu cho mọi sa bàn có người; `moods` = {mã cảnh: (từ | u, tâm trạng, {act…}?) | [nhiều mốc] | None}."""
    take = sb["takes"]["T1"]
    for p in take["props"]:
        if p["type"] == "mannequin":  # khai kiểu cũ, không ghi màu: nhận da thật như mọi người khác
            p.setdefault("color", "white")
    lead = {}
    for p in take["props"]:
        if p["type"] in FACES and not p.get("react"):
            lead.setdefault(p["type"] + str(p.get("in")), []).append(p)
    keys = []
    for s in sb["shots"]:
        story = s.get("story_beat") or ""
        own = moods.get(s["id"], ...)
        if own is None:
            continue
        if own is ...:
            own = (0.15, MOOD.get(story, "calm"), {"act": ACT[story]} if story in ACT else {})
        for q in own if isinstance(own, list) else [own]:
            keys.append({"shot": s["id"], "word" if isinstance(q[0], str) else "u": q[0], "mood": q[1], **(q[2] if len(q) > 2 else {})})
    for group in lead.values():
        for p in group:
            p["react"] = copy.deepcopy(keys)
            if not FACES[p["type"]]:
                p["react_body"] = False
    return sb


def remake(sb, *, look, new=(), edit=None, moods=None, foley=(), sounds=None, keys=None, props=(), flight=(), claims=(), sources=(), untitle=(), scene=None, why="", place=True, micro=()):
    """`edit` = {mã cảnh: (câu mới, từ khoá, [claim]?)}; `keys` = {"vật.bộ_đếm": [mốc thêm cho cảnh mới]}; `flight` = mốc máy của cảnh mới. Mã cảnh đều tính sau khi chèn.
    `micro` = [(cảnh, câu hỏi khép, câu hỏi mở)]. Cận cảnh D-051 lấy từ scripts/closeup_cuts.py."""
    from scripts.week_2027_01_12 import alive, by_content, untitled  # noqa: PLC0415 — file đó dùng lại hàm của các tuần trước

    sb = insert(sb, new) if new else sb
    sb["claims"] += list(claims)
    sb["sources"] += list(sources)
    for s in sb["shots"]:
        if s["id"] in (edit or {}):
            vo, anchor, *cl = edit[s["id"]]
            s.update(vo=vo, anchor_word=anchor, **({"claims": list(cl[0])} if cl else {}))
    take, order = sb["takes"]["T1"], {s["id"]: i for i, s in enumerate(sb["shots"])}
    arc = sb["question_arc"]
    arc["micro"] = sorted([*arc.get("micro", []), *({"shot": a, "closes": b, "opens": c} for a, b, c in micro)], key=lambda m: order[m["shot"]])
    span = lambda k: (order[k["shot"]], k.get("u", 0.5))  # noqa: E731
    for name, more in (keys or {}).items():
        pid, tr = name.split(".")
        p = next(q for q in take["props"] if q["id"] == pid)
        p["tracks"][tr] = sorted([*(k for k in p["tracks"].get(tr, []) if k["shot"] not in {m["shot"] for m in more}), *more], key=span)
    take["props"] += list(props)
    if scene:  # (tên, cấu hình nơi, cảnh bắt đầu, cảnh quay lại, nơi quay lại)
        name, spec, a, b, back = scene
        take["scenes"][name] = spec
        take["cuts"] = sorted([c for c in take["cuts"] if c["shot"] not in (a, b)] + [{"shot": a, "scene": name}, {"shot": b, "scene": back}], key=lambda c: c["shot"])
    if flight:
        end = take["flight"][-1]
        mine = {k["shot"] for k in flight}
        take["flight"] = [*sorted([*(k for k in take["flight"][:-1] if k["shot"] not in mine), *({"fov": 30, **k} for k in flight)], key=span), end]
    sb = faces(on_words(by_content(sb, why)), moods or {})
    return closeup_cuts.apply(untitled(alive(sb, sounds=sounds, foley=foley, place=place, **look), *untitle))


def key(sid, u, v, ease=None):
    return {"shot": sid, "u" if not isinstance(u, str) else "word": u, "v": v, **({"ease": ease} if ease else {})}


def _hammer():
    from scripts.sample_minimal_studio import at, during  # noqa: PLC0415
    from scripts.week_2026_12_29 import CHIP, claim, source  # noqa: PLC0415

    lab = {"in": "museum"}
    down = lambda pid, ix, n: during(pid, "arrow_thin", ("C06", 0.45, "C07", 0.99), **lab, of="tube", index=ix, anchor_offset=[0, -0.08, 0], dir=[0, -1, 0], len=n, weight=6, color="accent")  # noqa: E731
    return {
        "look": {"skin": "#D9A583", "hair": "#3a2417", "shirt": "#3F7D6E"},
        "new": [
            ("C06", "escalate", "evidence", "And gravity does pull the hammer harder.", ["CL9"], "harder"),
            ("C07", "escalate", "mechanism", "But a heavier thing is harder to get moving, so it evens out.", ["CL9"], "evens"),
        ],
        "edit": {"C08": ("So what's left is the air, pushing back on both.", "air")},
        "sources": [source("S9", "Free Falling Objects", "NASA Glenn Research Center", 2024, "https://www.nasa.gov/aeronautics/aeronautics-stem/bga/free-falling-objects", "gov")],
        "claims": [claim("CL9", "A heavier object feels a larger gravitational pull but needs proportionally more force to accelerate, so without air every object falls with the same acceleration.", "S9")],
        "keys": {"tube.t": [key("C05", 1, 2.1), key("C06", 0, 0.02), key("C06", 1, 0.12), key("C07", 0, 0.12), key("C07", 0.5, 0.17), key("C07", 1, 0.26)]},
        "props": [
            down("pull_h", "hammer", 0.4),
            down("pull_f", "feather", 0.11),
            during("lazy", "label_chip", ("C07", 0.35, "C07", 0.99), **lab, of="tube", index="hammer", anchor_offset=[0.04, 0.2, 0], text="HARDER TO MOVE", side="up", **CHIP),
        ],
        "flight": [
            at("C06", 0, of="tube", index="hammer", look_offset=[0.1, -0.12, 0], dist=2.7, elev=2, azim=-22),
            at("C06", 0.95, of="tube", index="hammer", look_offset=[0.1, -0.14, 0], dist=2.5, elev=2, azim=-10),
            at("C07", 0.3, of="tube", index="hammer", look_offset=[0.1, 0.04, 0], dist=3.1, elev=2, azim=4),
            at("C07", 0.95, of="tube", index="hammer", look_offset=[0.1, 0.08, 0], dist=3.0, elev=2, azim=14),
        ],
        "micro": [("C06", "heavy things fall faster", "gravity does pull the hammer harder")],
        "moods": {"C11": [(0.1, "focus"), ("drop", "surprise"), (0.92, "joy", {"act": "nod"})]},
        "foley": [("C05", 0.1, "clank", {"gain": -6}), ("C10", 0.02, "power_down", {"gain": -8}), ("C10", 0.86, "clank", {"gain": -3}), ("C11", "drop", "clothes", {"gain": -8}), ("C11", 0.94, "snap", {"gain": -4})],
    }


def _gains():
    from scripts.sample_minimal_studio import at  # noqa: PLC0415
    from scripts.week_2026_12_29 import claim  # noqa: PLC0415

    return {
        "look": {"skin": "#A86F4C", "hair": "#1d1410", "shirt": "#2F7F8C"},
        "new": [("C08", "escalate", "rehook", "After three to five weeks, muscle growth takes the lead.", ["CL8", "CL9"], "growth")],
        "edit": {"C09": ("So your nerves learned first, and size comes later.", "nerves")},
        "claims": [
            claim("CL8", "In that 8-week study, muscle growth (hypertrophy) became the dominant factor after the first 3 to 5 weeks.", "S1", 3, "weeks"),
            claim("CL9", "Hypertrophy was the dominant factor in strength gain after about 5 weeks at the latest.", "S1", 5, "weeks"),
        ],
        "keys": {"rig.girth": [key("C08", 0.3, 1), key("C08", 0.95, 1.17, "smooth"), key("C09", 0, 1.17), key("C09", 0.75, 1.32, "smooth")]},
        "flight": [at("C08", 0.1, of="rig", index="muscle", look_offset=[0, 0.12, 0], dist=3.3, elev=3, azim=-18), at("C08", 0.95, of="rig", index="muscle", look_offset=[0, 0.12, 0], dist=3.0, elev=5, azim=-4)],
        "moods": {"C01": [(0, "strain"), ("but", "doubt", {"act": "look_down"})], "C02": (0.1, "strain"), "C03": [(0, "tired"), ("wrong", "worry", {"act": "shake"})], "C10": [(0, "strain"), ("mirror", "joy", {"act": "glance_r"})], "C11": (0.1, "joy", {"act": "nod"})},
        "foley": [("C01", 0.05, "clank", {"gain": -6}), ("C01", 0.1, "breath_out", {"gain": -8}), ("C02", 0.5, "clank", {"gain": -8}), ("C05", "weak", "heart", {"gain": -8}), ("C06", "faster", "power_up", {"gain": -8}), ("C07", "harder", "squeeze", {"gain": -5}), ("C08", "growth", "squeeze", {"gain": -7}), ("C10", 0.2, "clank", {"gain": -7}), ("C10", 0.5, "breath_out", {"gain": -9})],
    }


def _habit():
    from scripts.sample_minimal_studio import at, during  # noqa: PLC0415
    from scripts.week_2026_12_29 import CHIP, claim, source  # noqa: PLC0415
    from scripts.week_2027_01_12 import feel  # noqa: PLC0415

    room, clinic = {"in": "clinic"}, [0, 0, 0]
    return {
        "look": {"skin": "#E2B08C", "hair": "#4a2c1a", "shirt": "#3B6FA8"},
        "new": [
            ("C02", "setup", "setup", "The famous answer is twenty-one days.", ["CL8"], "twenty-one"),
            ("C03", "setup", "escalate", "But that came from a plastic surgeon, watching patients get used to a new face.", ["CL8"], "surgeon"),
        ],
        "edit": {"C04": ("And when ninety-six people really tried, twenty-one days usually wasn't enough.", "ninety-six")},
        "sources": [source("S9", "Busting the 21 days habit formation myth", "UCL Health Behaviour Research blog", 2012, "https://blogs.ucl.ac.uk/bsh/2012/06/29/busting-the-21-days-habit-formation-myth/", "edu")],
        "claims": [claim("CL8", "The 21-day figure goes back to a 1960 book by plastic surgeon Maxwell Maltz, who wrote that patients take about 21 days to get used to a new face; it was not a study of habits.", "S9", 21, "days")],
        "props": [
            {"id": "visit", "type": "new_face", "clips": ["stand_up"], **room, "at": clinic, "tracks": {"mirror": [key("C03", 0.1, 0), key("C03", "patients", 1, "smooth")]}, "react": feel(("C03", 0, "worry"), ("C03", "patients", "surprise"), ("C03", "new", "relief", {"act": "glance_l"}), ("C03", 0, "focus", {"who": 1}), ("C03", "watching", "joy", {"who": 1, "act": "nod"})), "react_body": False},
            during("maltz", "label_chip", ("C03", 0.35, "C03", 0.99), **room, of="visit", index="mid", anchor_offset=[0.42, 0.72, 0], text="1960 BOOK", side="up", **CHIP),
        ],
        "scene": ("clinic", {"env": {"kind": "sportlab", "at": clinic}, "halo_of": "visit", "shadow_ext": 3.4}, "C03", "C04", "park"),
        "flight": [
            at("C02", 0.1, subject="way", subject_index=21, of="way", index=21, look_offset=[0, 0.5, 0], dist=2.6, elev=6, azim=-120),
            at("C02", 0.95, subject="way", subject_index=21, of="way", index=21, look_offset=[0, 0.52, 0], dist=2.2, elev=5, azim=-132),
            at("C03", 0, subject="visit", subject_index="patient", of="visit", index="mid", look_offset=[0, 0.05, 0], dist=4.6, elev=5, azim=-22),
            at("C03", 0.95, subject="visit", subject_index="patient", of="visit", index="mid", look_offset=[0.06, 0.06, 0], dist=3.5, elev=4, azim=-6),
        ],
        "micro": [("C03", "The famous answer is twenty-one days", "But that came from a plastic surgeon")],
        "moods": {"C03": None, "C05": [(0, "tired"), ("lazy", "relief", {"act": "nod"})], "C10": [(0, "calm"), ("coffee", "joy", {"act": "look_down"})]},
        "foley": [("C03", "new", "breath_out", {"gain": -10}), ("C10", "coffee", "ding", {"gain": -12}), ("C11", 0.05, "snap", {"gain": -6})],
    }


def _downhill():
    from scripts.week_2026_12_29 import claim  # noqa: PLC0415

    return {
        "look": {"skin": "#C98F6B", "hair": "#2b1d15", "shirt": "#D9622E"},
        "edit": {"C06": ("But one run can protect you for up to six weeks.", "protect", ["CL5", "CL6"])},
        "claims": [claim("CL6", "The protective effect of one downhill run on soreness lasted up to 6 weeks.", "S2", 6, "weeks")],
        "moods": {"C01": [(0, "joy"), ("hurt", "worry", {"act": "look_down"})], "C02": ("harder", "strain"), "C03": ("pounding", "strain"), "C04": [(0, "worry"), ("thighs", "strain", {"act": "look_down"})], "C05": ("peaks", "strain", {"act": "flinch"}), "C06": ("protect", "relief", {"act": "nod"}), "C09": ("gentle", "joy", {"act": "nod"}), "C10": ("Easy", "joy")},
        "foley": [("C02", "hit", "step_track", {"gain": 0}), ("C04", "thighs", "gasp", {"gain": -9}), ("C05", "peaks", "breath_out", {"gain": -8}), ("C08", "stretched", "squeeze", {"gain": -4}), ("C08", "tiny", "snap", {"gain": -9}), ("C09", 0.6, "cheer", {"gain": -10})],
    }


FILMS = {
    "why-a-hammer-and-feather-fall-together": _hammer,
    "why-you-get-stronger-before-you-get-bigger": _gains,
    "how-long-does-it-take-to-form-a-habit": _habit,
    "why-running-downhill-makes-your-legs-sore": _downhill,
    "how-fast-do-skydivers-fall": {
        "look": {"skin": "#D9A583", "hair": "#2b1d15", "shirt": "#D08A2E"},
        "moods": {"C09": [(0, "focus"), ("Tuck", "strain"), ("less", "joy")]},
        "foley": [("C01", 0, "rush", {"gain": -5, "dur": 2.0}), ("C05", "tip", "whoosh", {"gain": -2}), ("C06", "speed", "rush", {"gain": -3, "dur": 2.6}), ("C07", "fastest", "rush", {"gain": -2, "dur": 2.6}), ("C09", "Tuck", "whoosh", {"gain": -4}), ("C10", 0.1, "rush", {"gain": -7, "dur": 2.0})],
    },
    "why-do-phantom-traffic-jams-happen": {
        "look": {},
        "foley": [("C01", 0.2, "brake", {"gain": -9}), ("C05", "tapping", "brake", {"gain": -5, "dur": 0.4}), ("C06", "brakes", "brake", {"gain": -3}), ("C07", "stops", "brake", {"gain": -5}), ("C09", "brake", "brake", {"gain": -12, "dur": 0.35}), ("C10", "tap", "brake", {"gain": -6, "dur": 0.4})],
    },
    "why-45-degrees-isnt-the-best-throwing-angle": {
        "look": {"skin": "#7C4E34", "hair": "#17110d", "shirt": "#2F6FB5"},
        "flight": [                                                            # bảng phấn đã kể cảnh này: máy ở lại cạnh vận động viên, khỏi lia nhoè
            {"shot": "C02", "u": 0.15, "subject": "man", "look": [-3.3, 0.28, 0.0], "dist": 3.4, "elev": 3, "azim": 6},
            {"shot": "C02", "u": 0.85, "subject": "man", "look": [-3.36, 0.285, 0.0], "dist": 3.1, "elev": 5, "azim": 12},
        ],
        "foley": [("C01", 0.55, "whoosh", {"gain": -4}), ("C03", 0.5, "breath_out", {"gain": -6}), ("C05", "cannon", "snap", {"gain": 0}), ("C06", "steeper", "squeeze", {"gain": -7}), ("C07", "faster", "whoosh", {"gain": -3}), ("C08", "lands", "step_track", {"gain": 1}), ("C09", "push", "breath_out", {"gain": -4}), ("C09", "hard", "cheer", {"gain": -9})],
    },
    # ── tuần 05/01 ──
    "why-you-get-dizzy-when-you-stand-up": {
        "look": {"skin": "#E2B08C", "hair": "#5a3420", "shirt": "#7A5BA6"},
        "moods": {"C01": [(0, "calm"), ("dizzy", "worry", {"act": "flinch"})], "C08": [(0, "tired"), ("moment", "relief"), ("slowly", "focus")], "C09": [("legs", "joy", {"act": "look_down"}), ("blood", "doubt", {"act": "shake"})]},
        "foley": [("C01", 0.2, "clothes", {"gain": -4}), ("C01", "dizzy", "gasp", {"gain": -8}), ("C02", "pulls", "rush", {"gain": -7, "dur": 2.0}), ("C03", "heart", "heart", {"gain": -3}), ("C06", "speeds", "heart", {"gain": 0}), ("C06", "blood", "heart", {"gain": 0}), ("C06", "squeeze", "squeeze", {"gain": -4}), ("C08", "stand", "clothes", {"gain": -5}), ("C08", "slowly", "breath_out", {"gain": -8})],
    },
    "how-figure-skaters-spin-so-fast": {
        "look": {"skin": "#D9A583", "hair": "#2b1d15", "shirt": "#B5305A"},
        "moods": {"C01": (0.1, "focus"), "C02": (0.1, "strain"), "C03": (0.1, "focus"), "C04": ("wide", "joy"), "C05": ("arms", "focus"), "C06": (0.1, "focus"), "C07": ("faster", "strain"), "C08": [(0, "calm"), ("books", "focus"), ("pull", "surprise")], "C09": ("smaller", "joy")},
        "foley": [("C01", 0.3, "whoosh", {"gain": -4}), ("C02", 0.2, "whoosh", {"gain": -5}), ("C04", "arms", "whoosh", {"gain": -6}), ("C05", "pull", "whoosh", {"gain": -2}), ("C07", "faster", "whoosh", {"gain": -1}), ("C08", "pull", "clothes", {"gain": -4}), ("C09", 0.85, "cheer", {"gain": -6})],
    },
    "why-we-swing-our-arms-when-we-walk": {
        "look": {"skin": "#A86F4C", "hair": "#1d1410", "shirt": "#2E8C7E"},
        "moods": {"C02": [("still", "doubt", {"act": "look_down"}), ("twelve", "tired")], "C05": ("fight", "strain"), "C06": [("locked", "worry"), ("feel", "surprise", {"act": "look_down"})], "C07": ("free", "relief"), "C08": ("swing", "joy", {"act": "nod"})},
        "foley": [("C01", "swing", "clothes", {"gain": -8}), ("C02", "more", "breath_out", {"gain": -6}), ("C04", "twists", "clothes", {"gain": -5}), ("C06", 0.6, "clothes", {"gain": -7}), ("C07", "swing", "whoosh", {"gain": -9})],
    },
    "can-the-stronger-team-lose-at-tug-of-war": {
        "look": {},
        "moods": {f"C{i:02d}": (0.1, m) for i, m in enumerate(["strain", "strain", "focus", "strain", "surprise", "joy", "strain", "strain", "worry"], 1)},
        "foley": [("C01", 0.1, "squeeze", {"gain": -6}), ("C02", "lose", "breath_out", {"gain": -6}), ("C05", "slide", "whoosh", {"gain": -4}), ("C06", "walk", "cheer", {"gain": -6}), ("C07", "pushes", "squeeze", {"gain": -4}), ("C08", "dig", "step_track", {"gain": 0}), ("C09", "shoes", "whoosh", {"gain": -6})],
    },
    "why-your-foot-falls-asleep": {
        "look": {"skin": "#C98F6B", "hair": "#2b1d15", "shirt": "#C9902F"},
        "moods": {"C01": [(0, "calm"), ("foot", "doubt", {"act": "look_down"})], "C06": [("pins", "strain", {"act": "flinch"})], "C08": [("Uncross", "focus", {"act": "look_down"}), ("minutes", "relief")], "C09": (0.2, "joy", {"act": "nod"})},
        "foley": [("C02", "miles", "whoosh", {"gain": -7}), ("C03", "squash", "squeeze", {"gain": -4}), ("C04", "stop", "power_down", {"gain": -7}), ("C05", "wakes", "power_up", {"gain": -7}), ("C06", "pins", "snap", {"gain": -11}), ("C06", "needles", "snap", {"gain": -12}), ("C07", "random", "snap", {"gain": -12}), ("C08", "Uncross", "clothes", {"gain": -5})],
    },
    "how-do-bikes-stay-up": {
        "look": {"skin": "#D9A583", "hair": "#3a2417", "shirt": "#D0512F"},
        "foley": [("C02", "Push", "clothes", {"gain": -6}), ("C03", "tips", "whoosh", {"gain": -7}), ("C03", 0.96, "clank", {"gain": -5}), ("C06", "leans", "whoosh", {"gain": -9}), ("C08", "faster", "whoosh", {"gain": -6})],
    },
    "why-do-muscles-cramp": {
        "look": {"skin": "#7C4E34", "hair": "#17110d", "shirt": "#E0B23A"},
        "moods": {"C01": [(0, "focus"), ("cramp", "strain", {"act": "flinch"})], "C02": ("sweat", "tired"), "C03": (0.1, "focus"), "C04": ("cramped", "strain", {"act": "look_down"}), "C08": [(0, "strain"), ("stretch", "focus"), ("let", "relief")], "C09": [(0, "joy"), ("go", "strain")]},
        "foley": [("C01", "cramp", "gasp", {"gain": -5}), ("C02", "sweat", "drip", {"gain": -8}), ("C04", "cramped", "breath_out", {"gain": -5}), ("C06", "shouting", "squeeze", {"gain": -4}), ("C07", "locks", "snap", {"gain": -7}), ("C08", "stretch", "breath_out", {"gain": -6}), ("C08", "let", "breath_out", {"gain": -8})],
    },
}


def upgrade(sb):
    """Gọi ở cuối mỗi bộ sinh kịch bản: phim có tên trong FILMS thì áp lớp mới, phim khác giữ nguyên."""
    q = FILMS.get(sb["slug"])
    return remake(sb, **(q() if callable(q) else copy.deepcopy(q))) if q else sb
