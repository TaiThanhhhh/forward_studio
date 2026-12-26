"""Kịch bản 7 video tuần 05/01 – 11/01/2027 (look minimal-studio, brief D-043: 25–31 giây, 8–9 cảnh, mỗi cảnh một câu).

  python scripts/week_2027_01_05.py [--only dizzy|skater|arms|tug|foot|bike|cramp]   # ghi projects/<slug>/storyboard.json
Số trên hình phải có trong `claims`; nguồn đã đọc ghi ở `sources`. Sau khi sinh lại phải chạy `scripts/fit_flight.py <slug>`.
"""

import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from scripts.sample_minimal_studio import at, base, during, publish, take_shot  # noqa: E402
from scripts.week_2026_12_29 import CHIP, claim, loop, reset, source, thumb, track, world  # noqa: E402
from vidlib.common import ROOT, save_json  # noqa: E402

WIPE = "wipe"
PACE = 2.35  # từ mỗi giây đo được trên video đã dựng (gồm khoảng nghỉ)
MORNING = {  # công viên buổi sáng: trời xanh, nắng cao, để khác hẳn công viên chiều của video đi bộ
    "sky": {"top": "#2F6FB5", "mid": "#7FB2DE", "horizon": "#DCEBF2", "low": "#A9BBB4", "sun": "#FFF3D0", "sun_az": 60, "sun_el": 38, "clouds": 0.55},
    "sun": {"color": "#FFF1D6", "intensity": 2.0, "az": 60, "el": 42},
    "fog": {"color": "#C9D8E0", "density": 0.011},
    "hemi": {"sky": "#BFD6F2", "ground": "#66704A", "intensity": 0.9},
}


def cut(*where):
    """("C01", "home"), ("C08", "home", WIPE, 1): từ cảnh đó trở đi chuyện diễn ra ở nơi khác; WIPE = cắt giấu sau vật lướt qua ống kính."""
    return [{"shot": w[0], "scene": w[1], **({"via": w[2], "dir": w[3]} if len(w) > 2 else {})} for w in where]


def scene(kind, halo, ext=3.6, **env):
    return {"env": {"kind": kind, **env}, "halo_of": halo, "shadow_ext": ext}


def film(slug, topic, titles, why, vos, props, flight, scenes, where, steps, sources, claims, arc, thumbs, pub, *, universe, series, narrative, lead, angles=("search", "curiosity", "number"), take=None):
    """Ghép một video: `vos` = (nhịp, chuyện, câu đọc, _, [claim], từ khoá), giây tính từ số từ; `arc` = (đoán sai, cảnh đáp án, từ khoá, móc nối, mẹo dùng)."""
    hook = vos[0][2]
    sb = base(slug, topic, titles[0], hook, length_profile="short", universe=universe, series=series, narrative=narrative, story={"lead": lead, "world": "studio", "places": ["studio"]})
    sb["format"]["target_sec"] = 29
    first = where[0]["scene"]
    sb["takes"] = {"T1": world(props, loop(flight), scenes[first]["halo_of"], floor={"y": -0.2, "radius": 15}, scenes=scenes, cuts=where, **(take or {}))}
    sb["story_hud"]["steps"] = [{"shot": s, "text": t} for s, t in steps]
    sb["sources"] = [source(f"S{i + 1}", *s[:4], kind=s[4]) for i, s in enumerate(sources)]
    sb["claims"] = [claim(f"CL{i + 1}", *c) for i, c in enumerate(claims)]
    wrong, answer, keys, micro, use = arc
    sb["question_arc"] = {"question": hook, "wrong_guess": wrong, "answer_shot": answer, "answer_keywords": keys, "micro": [{"shot": s, "closes": a, "opens": b} for s, a, b in micro], "takeaway": {"shot": use[0], "text": use[1], "source": use[2]}}
    sb["thumbnail"] = {"variants": [thumb(f"T{i + 1}", *t[:6], **(t[6] if len(t) > 6 else {})) for i, t in enumerate(thumbs)]}
    kw, desc, src, tags, pin, cap, ttags, ask, tags3 = pub
    sb["publish"] = publish(kw, titles, list(angles), why, desc, src, tags, pin, cap, ttags, hook.rstrip("?").lower(), ask, tags3)
    sb["shots"] = [take_shot(f"C{i + 1:02d}", *v[:3], round(len(v[2].split()) / PACE + 0.15, 1), list(v[4]) if len(v) > 4 else (), v[5] if len(v) > 5 else None) for i, v in enumerate(vos)]
    return sb


def on(prop):
    """Máy bám một điểm của sa bàn: on('man')('C01', 0, 'head', dist=…)."""
    return lambda sid, u, ix, **k: at(sid, u, **{"subject": prop, "subject_index": ix, "of": prop, "index": ix, "look_offset": [0, 0, 0], **k})


# ── 05/01 ───────────────────────────────────────────────────────────────────────────────────────────────────────────────
def dizzy():
    man = {"id": "man", "type": "seat_person", "in": "home", "at": [0, 0, 0], "clips": ["stand_up"], "tracks": {
        "rise": track(("C01", 0, 0.14), ("C01", 0.52, 1), *reset("C05", 0.5, 1, 0), ("C08", 0.16, 0), ("C08", 0.72, 1), ("C09", 0.3, 1), ("C09", 1, 0.14)),
        "sway": track(("C01", 0.5, 0), ("C01", 0.72, 1, "smooth"), ("C05", 0.5, 0)),
        "hand": track(("C01", 0.55, 0), ("C01", 0.85, 1, "smooth"), ("C05", 0.5, 0)),
    }}  # fmt: skip
    body = {"id": "body", "type": "blood_body", "in": "lab", "at": [0, 0, 0], "tracks": {
        "pool": track(("C02", 0.12, 0), ("C02", 0.85, 0.95, "smooth"), ("C06", 0.35, 0.95), ("C07", 0.6, 0.06, "smooth")),
        "brain": track(("C03", 0.6, 1), ("C04", 0.55, 0.12, "smooth"), ("C06", 0.6, 0.12), ("C07", 0.75, 1, "smooth")),
        "alarm": track(("C05", 0.12, 0), ("C05", 0.45, 1, "smooth"), ("C06", 1, 1), ("C07", 0.6, 0, "smooth")),
        "rate": track(("C06", 0.05, 1.1), ("C06", 0.5, 2.3, "smooth"), ("C07", 0.4, 2.3), ("C07", 1, 1.4)),
    }}  # fmt: skip
    lab = {"in": "lab"}
    props = [
        man, body,
        during("pint", "label_chip", ("C02", 0.4, "C02", 0.99), **lab, of="body", index="legs", anchor_offset=[0.3, 0.2, 0.1], text="OVER 1 PINT", side="up", **CHIP),
        during("pull", "arrow_thin", ("C02", 0.12, "C02", 0.99), **lab, of="body", index="legs", anchor_offset=[-0.42, 0.42, 0], dir=[0, -1, 0], len=0.62, weight=4, color="accent"),
        during("sens", "label_chip", ("C05", 0.35, "C05", 0.99), **lab, of="body", index="neck", anchor_offset=[0, 0.36, 0], text="PRESSURE SENSORS", side="up", **CHIP),
    ]  # fmt: skip
    m, b = on("man"), on("body")
    flight = [
        m("C01", 0, "man", dist=4.9, elev=5, azim=34, look_offset=[0, 0.06, 0]),
        m("C01", 0.5, "man", dist=4.3, elev=5, azim=20),
        m("C01", 0.95, "head", dist=2.5, elev=3, azim=6, look_offset=[0, -0.12, 0]),
        b("C02", 0, "head", dist=2.5, elev=3, azim=6, look_offset=[0, -0.14, 0]),
        b("C02", 0.55, "man", dist=5.3, elev=4, azim=-14),
        b("C02", 0.95, "man", dist=5.1, elev=5, azim=-26),
        b("C03", 0.55, "heart", dist=2.15, elev=2, azim=-10, look_offset=[0, 0.17, 0]),
        b("C03", 0.95, "heart", dist=2.0, elev=2, azim=2, look_offset=[0, 0.16, 0]),
        b("C04", 0.55, "head", dist=1.35, elev=4, azim=22),
        b("C04", 0.95, "head", dist=1.3, elev=6, azim=30),
        b("C05", 0.5, "neck", dist=2.0, elev=0, azim=-6, look_offset=[0, 0.05, 0]),
        b("C05", 0.95, "neck", dist=1.8, elev=-2, azim=-14, look_offset=[0, 0.05, 0]),
        b("C06", 0.55, "man", dist=5.2, elev=4, azim=10),
        b("C06", 0.95, "man", dist=4.8, elev=5, azim=18),
        b("C07", 0.6, "head", dist=2.0, elev=3, azim=-4, look_offset=[0, -0.12, 0]),
        b("C07", 0.95, "head", dist=1.8, elev=3, azim=-10, look_offset=[0, -0.1, 0]),
        m("C08", 0, "man", dist=5.6, elev=7, azim=-34),
        m("C08", 0.95, "man", dist=4.9, elev=6, azim=-16),
        m("C09", 0.3, "man", dist=4.7, elev=5, azim=22),
    ]  # fmt: skip
    return film(
        "why-you-get-dizzy-when-you-stand-up", "Why standing up fast makes you dizzy",
        ["Why Do You Get Dizzy When You Stand Up?", "Your Blood Can't Keep Up When You Stand", "Over 1 Pint of Blood Drops When You Stand"],
        "The exact question people search, about something nearly everyone has felt.",
        [
            ("hook", "hook", "Why do you get dizzy when you stand up?", 2.4, (), "dizzy"),
            ("setup", "setup", "Gravity pulls over one pint of blood toward your belly and legs.", 3.9, ("CL1",), "pint"),
            ("setup", "escalate", "So less of it gets back to your heart.", 2.7, ("CL1",), "heart"),
            ("escalate", "rehook", "Blood pressure dips, and your brain notices first.", 2.9, ("CL2",), "brain"),
            ("escalate", "evidence", "But sensors in your neck feel the drop.", 2.6, ("CL3",), "sensors"),
            ("payoff", "mechanism", "So your heart speeds up, and your blood vessels squeeze.", 3.3, ("CL3",), "squeeze"),
            ("payoff", "answer", "That dizzy moment is the gap before they catch up.", 3.2, ("CL2", "CL3"), "gap"),
            ("twist", "takeaway", "So sit for a moment first, then stand up slowly.", 3.2, ("CL4",), "slowly"),
            ("twist", "loop", "Your legs were ready, but your blood wasn't.", 2.6, (), "blood"),
        ],
        props, flight,
        {"home": scene("home", "man", spot="rug", at=[0, 0, 0]), "lab": scene("sportlab", "body", at=[0, 0, 0])},
        cut(("C01", "home"), ("C02", "lab"), ("C08", "home", WIPE, 1)),
        [("C01", "STANDING UP"), ("C02", "BLOOD DROPS"), ("C04", "BRAIN FIRST"), ("C05", "THE ALARM"), ("C07", "THE GAP"), ("C08", "SIT, THEN STAND")],
        [
            ("Orthostatic hypotension: a practical approach", "American Family Physician 105(1):39", 2022, "https://www.aafp.org/pubs/afp/issues/2022/0100/p39.html", "journal"),
            ("Orthostatic hypotension", "StatPearls, NCBI Bookshelf NBK448192", 2023, "https://www.ncbi.nlm.nih.gov/books/NBK448192/", "book"),
        ],
        [
            ("When a person stands, about 500 to 1,000 mL of blood (over 1 US pint) pools in the belly and legs, so less returns to the heart.", "S1", 1, "pint"),
            ("A brief fall in blood pressure on standing lowers blood flow to the brain and can cause dizziness.", "S1"),
            ("Pressure sensors (baroreceptors) in the neck arteries and aorta trigger a faster heart rate and tighter blood vessels.", "S2"),
            ("Standing up slowly, after sitting first, is standard advice for reducing dizziness on standing.", "S1"),
        ],
        ("You stood up too fast for your legs.", "C07", ["gap", "catch"],
         [("C02", "Why do you get dizzy when you stand up", "Over one pint of blood drops"), ("C03", "Blood drops to the belly and legs", "Less gets back to the heart"), ("C04", "Less gets back to the heart", "Your brain notices first"), ("C05", "The brain runs short", "Sensors in your neck feel it"), ("C06", "The sensors feel the drop", "Your heart speeds up")],
         ("C08", "Sit for a moment first, then stand up slowly.", "S1")),
        [
            ("before_disaster", "DIZZY STANDING UP?", "C01", 0.85, "recognition", "The hand on the head everyone recognises.", {"zoom": 1.25, "focus": [0.5, 0.35]}),
            ("before_disaster", "IT'S YOUR BLOOD", "C02", 0.85, "surprise", "Blood dropping into glass legs."),
            ("big_number", "OF BLOOD DROPS", "C06", 0.7, "surprise", "One clear number on a glass body.", {"number": "1+ PINT"}),
        ],
        ("dizzy when you stand up",
         "Why do you get dizzy when you stand up? Gravity pulls over a pint of blood toward your belly and legs. Your neck feels the pressure drop and calls your heart for help, but that takes a moment. That moment is the dizziness. If it happens often, or you faint, talk to a doctor.",
         "American Family Physician 105(1):39 (2022); StatPearls NBK448192.",
         ["dizzy when standing up", "why do i get dizzy when i stand up", "head rush", "orthostatic hypotension", "blood pressure", "body myths", "human body facts"],
         "Does the head rush get you more in the morning or after a long time on the couch?",
         "That head rush has a surprisingly simple cause.", ["headrush", "humanbody", "bodyfacts", "learnontiktok"], "When does it hit you most?", ["HumanBody", "BodyFacts", "Science"]),
        universe="A", series="body-myths", narrative="mystery", lead="seat_person",
    )  # fmt: skip


# ── 06/01 ───────────────────────────────────────────────────────────────────────────────────────────────────────────────
def skater():
    ice = {"id": "ice", "type": "ice_spin", "in": "rink", "at": [0, 0, 0], "rev": 0.72, "tracks": {
        "arm": track(("C01", 0, 1), ("C01", 0.2, 1), ("C01", 0.75, 0, "smooth"), ("C04", 0.05, 0), ("C04", 0.45, 1, "smooth"), ("C05", 0.25, 1), ("C05", 0.85, 0, "smooth"), ("C09", 0.35, 0), ("C09", 0.9, 1, "smooth")),
        "ring": track(("C04", 0.45, 0), ("C04", 0.75, 1, "smooth"), ("C06", 0.5, 1), ("C06", 0.9, 0, "smooth")),
    }}  # fmt: skip
    seat = {"id": "seat", "type": "ice_spin", "in": "home", "seat": True, "at": [0, 0, 0], "rev": 0.36, "tracks": {"arm": track(("C08", 0.45, 1), ("C08", 0.8, 0, "smooth"))}}  # fmt: skip
    rk = {"in": "rink"}
    props = [
        ice, seat,
        during("rec", "label_chip", ("C02", 0.35, "C02", 0.99), **rk, of="ice", index="head", anchor_offset=[0, 0.5, 0], text="342 PER MINUTE", side="up", **CHIP),
        during("small", "label_chip", ("C05", 0.62, "C05", 0.99), **rk, of="ice", index="man", anchor_offset=[0, 1.0, 0], text="SMALLER CIRCLE", side="up", **CHIP),
    ]  # fmt: skip
    m, s = on("ice"), on("seat")
    flight = [
        m("C01", 0, "man", dist=5.9, elev=5, azim=12, look_offset=[0, 0.02, 0]),
        m("C01", 0.9, "man", dist=4.7, elev=4, azim=-12),
        m("C02", 0.5, "man", dist=4.6, elev=3, azim=-34),
        m("C02", 0.95, "man", dist=4.2, elev=5, azim=-46),
        m("C03", 0.6, "man", dist=8.6, elev=12, azim=-10),
        m("C03", 0.95, "man", dist=8.0, elev=11, azim=0),
        m("C04", 0.55, "man", dist=5.8, elev=16, azim=18, look_offset=[0, 0.1, 0]),
        m("C04", 0.95, "man", dist=5.6, elev=24, azim=22, look_offset=[0, 0.15, 0]),
        m("C05", 0.35, "man", dist=5.2, elev=40, azim=12, look_offset=[0, 0.2, 0]),
        m("C05", 0.95, "man", dist=4.4, elev=42, azim=-8, look_offset=[0, 0.2, 0]),
        m("C06", 0.55, "head", dist=3.4, elev=8, azim=-20, look_offset=[0, -0.28, 0]),
        m("C06", 0.95, "head", dist=3.0, elev=5, azim=-28, look_offset=[0, -0.28, 0]),
        m("C07", 0.55, "man", dist=5.0, elev=2, azim=24),
        m("C07", 0.95, "man", dist=4.4, elev=2, azim=36),
        s("C08", 0, "man", dist=5.4, elev=9, azim=24, look_offset=[0, 0.05, 0]),
        s("C08", 0.95, "man", dist=4.4, elev=14, azim=-6, look_offset=[0, 0.05, 0]),
        m("C09", 0, "man", dist=4.6, elev=4, azim=-24),
    ]  # fmt: skip
    return film(
        "how-figure-skaters-spin-so-fast", "How figure skaters speed up a spin without a push",
        ["How Do Figure Skaters Spin So Fast?", "Nobody Pushes a Spinning Skater. So Why Speed Up?", "How a Skater Hits 342 Spins a Minute"],
        "A plain question people ask during winter sport season, with a visible answer.",
        [
            ("hook", "hook", "How do skaters spin so fast?", 2.3, (), "spin"),
            ("setup", "setup", "The record is three hundred forty-two spins a minute.", 3.2, ("CL1",), "record"),
            ("setup", "escalate", "But nobody pushes them once the spin starts.", 2.7, ("CL2",), "pushes"),
            ("escalate", "rehook", "The trick starts with arms stretched out wide.", 2.7, ("CL2",), "wide"),
            ("payoff", "mechanism", "When they pull their arms in, their hands travel a smaller circle.", 4.0, ("CL2",), "smaller"),
            ("payoff", "evidence", "But the spin they started with can't just disappear.", 3.1, ("CL2",), "disappear"),
            ("payoff", "answer", "So their whole body has to turn faster.", 2.6, ("CL2",), "faster"),
            ("twist", "takeaway", "Try it in a swivel chair: hold two books, then pull them in.", 4.1, ("CL3",), "chair"),
            ("twist", "loop", "No extra push, just a smaller circle.", 2.5, ("CL2",), "circle"),
        ],
        props, flight,
        {"rink": scene("rink", "ice", at=[0, 0, 0]), "home": scene("home", "seat", spot="rug", at=[0, 0, 0])},
        cut(("C01", "rink"), ("C08", "home"), ("C09", "rink")),
        [("C01", "THE SPIN"), ("C02", "THE RECORD"), ("C04", "ARMS OUT"), ("C05", "ARMS IN"), ("C07", "FASTER"), ("C08", "TRY IT")],
        [
            ("Fastest spin ice skating", "Guinness World Records", 2015, "https://guinnessworldrecords.com/world-records/fastest-spin-ice-skating", "org"),
            ("Physics of Olympian feats: spinning figure skater", "University of Nebraska–Lincoln", 2014, "https://news.unl.edu/article/physics-of-olympian-feats-spinning-figure-skater", "org"),
            ("Bring science home: swiveling science", "Scientific American", 2012, "https://www.scientificamerican.com/article/bring-science-home-spinning-chair/", "org"),
        ],
        [
            ("The fastest spin on ice skates is 342 revolutions per minute (Olivia Oliver, Warsaw, 19 January 2015).", "S1", 342, "per minute"),
            ("Pulling the arms in moves mass closer to the axis; angular momentum is conserved, so the skater turns faster without a push.", "S2"),
            ("Holding weights on a swivel chair and pulling them in makes you spin faster.", "S3"),
        ],
        ("They keep pushing off the ice.", "C07", ["faster"],
         [("C02", "How do skaters spin so fast", "The record is 342 a minute"), ("C03", "They must be pushing", "Nobody pushes them"), ("C04", "No push", "The trick starts with arms out"), ("C05", "Arms out wide", "Pull them in, a smaller circle"), ("C06", "The hands travel a smaller circle", "The spin can't just disappear")],
         ("C08", "Sit in a swivel chair, hold two books out, then pull them in.", "S3")),
        [
            ("before_disaster", "SPIN SO FAST?", "C01", 0.12, "curiosity", "A skater mid-spin with arms wide.", {"zoom": 1.1}),
            ("before_disaster", "SMALLER CIRCLE", "C05", 0.8, "surprise", "The ring that explains it from above."),
            ("big_number", "SPINS A MINUTE", "C07", 0.8, "surprise", "The record as one big number.", {"number": "342"}),
        ],
        ("figure skaters spin",
         "How do figure skaters spin faster without a single push? Pull your arms in and your hands travel a smaller circle, but the spin you started with has to go somewhere, so your whole body turns faster. You can feel it in a swivel chair with two books (clear some space first).",
         "Guinness World Records (342 rpm, 2015); University of Nebraska–Lincoln; Scientific American, Swiveling Science.",
         ["how do figure skaters spin so fast", "figure skating spin", "angular momentum", "physics of figure skating", "everyday physics", "ice skating science", "spinning chair experiment"],
         "Would you try the swivel chair test, or do you get dizzy just watching?",
         "Nobody pushes them. They just get smaller.", ["figureskating", "physics", "iceskating", "learnontiktok"], "Would you try the chair test?", ["FigureSkating", "Physics", "Science"]),
        universe="B", series="everyday-physics", narrative="mystery", lead="ice_spin",
    )  # fmt: skip


# ── 07/01 ───────────────────────────────────────────────────────────────────────────────────────────────────────────────
def arms():
    walk = {"id": "walk", "type": "arm_walk", "in": "park", "swing": 0.8, "at": [0, 0, 0], "tracks": {
        "x": track(("C01", 0, 0), ("C01", 1, 3.1), *reset("C04", 0.5, 3.1, -13.6), ("C06", 0, -13.5), ("C06", 1, -9.2), ("C07", 1, -4.0), ("C08", 1, 0)),
        "hold": track(*reset("C04", 0.5, 0, 1), ("C07", 0.02, 1), ("C07", 0.3, 0, "smooth")),
        "ring": track(("C07", 0.3, 0), ("C07", 0.45, 1, "smooth"), ("C08", 0.1, 1), ("C08", 0.4, 0, "smooth")),
        "arms": track(("C07", 0.42, 0), ("C07", 0.6, 1, "smooth"), ("C08", 0.1, 1), ("C08", 0.4, 0, "smooth")),
    }}  # fmt: skip
    belt = {"id": "belt", "type": "arm_walk", "in": "lab", "swing": 0.8, "belt": True, "at": [-0.15, 0, 0], "tracks": {
        "x": track(("C02", 0, 0), ("C05", 1, 16.5)),
        "hold": track(("C02", 0.05, 0), ("C02", 0.3, 1, "smooth"), ("C03", 0.05, 1), ("C03", 0.35, 0, "smooth"), ("C05", 0.0, 0), ("C05", 0.2, 1, "smooth")),
        "ring": track(("C04", 0.15, 0), ("C04", 0.4, 1, "smooth"), ("C05", 1, 1)),
    }}  # fmt: skip
    lab = {"in": "lab"}
    props = [
        walk, belt,
        during("extra", "label_chip", ("C02", 0.5, "C02", 0.99), **lab, of="belt", index="head", anchor_offset=[0, 0.3, 0], text="+12% ENERGY", side="up", **CHIP),
        during("stiff", "label_chip", ("C06", 0.3, "C06", 0.99), **{"in": "park"}, of="walk", index="head", anchor_offset=[0, 0.3, 0], text="ARMS LOCKED", side="up", **CHIP),
        during("hips", "label_chip", ("C04", 0.4, "C04", 0.99), **lab, of="belt", index="hips", anchor_offset=[0.0, 0.92, 0], text="HIPS TWIST", side="up", **CHIP),
    ]  # fmt: skip
    w, b = on("walk"), on("belt")
    flight = [
        w("C01", 0, "man", dist=5.2, elev=5, azim=24),
        w("C01", 0.95, "man", dist=4.3, elev=4, azim=4),
        b("C02", 0, "man", dist=5.4, elev=6, azim=-32, look_offset=[0, 0.08, 0]),
        b("C02", 0.95, "man", dist=4.8, elev=8, azim=-44, look_offset=[0, 0.1, 0]),
        b("C03", 0.55, "man", dist=4.2, elev=4, azim=50),
        b("C03", 0.95, "man", dist=3.9, elev=4, azim=62),
        b("C04", 0.55, "hips", dist=3.6, elev=30, azim=20, look_offset=[0, 0.1, 0]),
        b("C04", 0.95, "hips", dist=3.2, elev=34, azim=8, look_offset=[0, 0.1, 0]),
        b("C05", 0, "man", dist=5.4, elev=12, azim=-20, look_offset=[0, 0.12, 0]),       # cả người và vòng xoắn; đi xa hơn −45° là máy chui vào tủ
        b("C05", 0.95, "man", dist=4.9, elev=7, azim=-40, look_offset=[0, 0.1, 0]),
        w("C06", 0, "man", dist=6.0, elev=7, azim=24),
        w("C06", 0.95, "man", dist=5.0, elev=6, azim=8),
        w("C07", 0.5, "man", dist=4.9, elev=20, azim=38, look_offset=[0, 0.08, 0]),
        w("C07", 0.95, "man", dist=4.5, elev=18, azim=44, look_offset=[0, 0.08, 0]),
        w("C08", 0.45, "hand", dist=3.0, elev=4, azim=6, look_offset=[0, 0.25, 0]),
    ]  # fmt: skip
    return film(
        "why-we-swing-our-arms-when-we-walk", "Why your arms swing when you walk",
        ["Why Do We Swing Our Arms When We Walk?", "Your Arms Aren't Just Along for the Walk", "Walk Without Your Arms: 12% More Energy"],
        "A question about something you did today without noticing.",
        [
            ("hook", "hook", "Why do we swing our arms when we walk?", 0, (), "arms"),
            ("setup", "setup", "Hold your arms still, and walking burns twelve percent more energy.", 0, ("CL1",), "twelve"),
            ("setup", "escalate", "So swinging them isn't just a habit.", 0, ("CL1",), "swinging"),
            ("escalate", "rehook", "Because each step twists your hips one way.", 0, ("CL2",), "twists"),
            ("escalate", "evidence", "With your arms still, your feet have to fight that twist.", 0, ("CL2",), "feet"),
            ("payoff", "evidence", "Try ten steps with your arms locked, and you'll feel it.", 0, ("CL2",), "locked"),
            ("payoff", "answer", "But free arms swing the other way, and cancel part of that twist.", 0, ("CL2",), "cancel"),
            ("twist", "loop", "So let your arms swing: they steady every step.", 0, ("CL2",), "steady"),
        ],
        props, flight,
        {"park": scene("park", "walk", 8, scale=1, at=[0, 0, 0]), "lab": scene("sportlab", "belt", at=[0, 0, 0])},
        cut(("C01", "park"), ("C02", "lab"), ("C06", "park", WIPE, -1)),
        [("C01", "THE SWING"), ("C02", "ARMS STILL"), ("C04", "THE TWIST"), ("C05", "FEET FIGHT IT"), ("C06", "TRY IT"), ("C07", "THE CANCEL")],
        [("Dynamic arm swinging in human walking", "Proc. R. Soc. B 276:3679 (Collins, Adamczyk, Kuo)", 2009, "https://pmc.ncbi.nlm.nih.gov/articles/PMC2817299/", "journal")],
        [
            ("Walking with the arms held still used 12 percent more metabolic energy than normal arm swing.", "S1", 12, "percent"),
            ("Without arm swing, the twisting moment on the ground rose by 63 percent; arms swinging opposite to the legs reduce it.", "S1"),
        ],
        ("It's just a habit.", "C07", ["cancel"],
         [("C02", "Why do we swing our arms when we walk", "Holding them still costs twelve percent more"), ("C03", "Twelve percent more energy", "It isn't just a habit"), ("C04", "Not a habit", "Each step twists your hips"), ("C05", "The hips twist", "Your feet have to fight it"), ("C06", "The feet fight the twist", "Lock your arms and feel it")],
         ("C08", "Let your arms swing when you walk.", "S1")),
        [
            ("before_disaster", "WHY ARMS SWING", "C01", 0.42, "curiosity", "A walk everyone does without thinking.", {"zoom": 1.2, "focus": [0.5, 0.4]}),
            ("before_disaster", "HIDDEN TWIST", "C07", 0.8, "surprise", "Two rings turning in opposite directions."),
            ("big_number", "MORE ENERGY", "C02", 0.8, "surprise", "What holding your arms still costs.", {"number": "+12%"}),
        ],
        ("swing our arms",
         "Why do we swing our arms when we walk? Each step twists your hips one way, and your arms swing the other way to cancel part of it. Hold them still and walking takes about 12% more energy.",
         "Collins, Adamczyk & Kuo (2009), Proc. R. Soc. B 276:3679.",
         ["why do we swing our arms when we walk", "arm swing walking", "walking science", "biomechanics", "body facts", "walking tips", "human body"],
         "Ten steps with your arms locked: did your hips or your shoulders feel weird first?",
         "You did this today and never noticed.", ["walking", "humanbody", "biomechanics", "learnontiktok"], "Did you try the ten steps?", ["Walking", "HumanBody", "Science"]),
        universe="A", series="body-myths", narrative="mystery", lead="arm_walk",
    )  # fmt: skip


# ── 08/01 ───────────────────────────────────────────────────────────────────────────────────────────────────────────────
def tug():
    line = {"gap": 0.95, "step": 0.8}
    ice = {"id": "ice", "type": "tug_line", "in": "rink", "at": [0, 0, 0], **line, "ice": True, "a": [1.05, 1.09, 1.06], "b": [0.72, 0.69, 0.74], "tracks": {
        "shift": track(("C01", 0, 0), ("C01", 1, -0.42), ("C02", 1, -0.95), ("C03", 1, -1.05), *reset("C04", 0.5, -1.05, -0.15), ("C05", 0, -0.18), ("C05", 1, -0.7), ("C06", 1, -1.3), *reset("C08", 0.5, -1.3, 0.42), ("C09", 0, 0.4), ("C09", 1, 0)),
        "slip": track(("C01", 0, 1)),
    }}  # fmt: skip
    grass = {"id": "grass", "type": "tug_line", "in": "field", "at": [0, 0, 0], **line, "a": [1.05, 1.09, 1.06], "b": [1.0, 1.04, 1.02], "tracks": {
        "shift": track(("C04", 0, 0), ("C04", 1, 0.06), ("C07", 0, 0.08), ("C07", 1, 0.8), ("C08", 1, 1.5)),
        "slip": track(("C04", 0, 0)),
    }}  # fmt: skip
    rk, fd = {"in": "rink"}, {"in": "field"}
    props = [
        ice, grass,
        during("left", "arrow_thin", ("C03", 0.25, "C03", 0.99), **rk, of="ice", index="flag", anchor_offset=[-0.1, 0.16, 0.05], dir=[-1, 0, 0], len=0.4, weight=9, color="accent"),
        during("right", "arrow_thin", ("C03", 0.25, "C03", 0.99), **rk, of="ice", index="flag", anchor_offset=[0.1, 0.16, 0.05], dir=[1, 0, 0], len=0.4, weight=9, color="mean_a"),
        during("same", "label_chip", ("C03", 0.3, "C03", 0.99), **rk, of="ice", index="flag", anchor_offset=[0, 0.36, 0], text="SAME PULL", side="up", **CHIP),
        during("push", "arrow_thin", ("C07", 0.3, "C07", 0.99), ("C08", 0.4, "C08", 0.99), **fd, of="grass", index="footA", anchor_offset=[0.14, 0.12, 0.12], dir=[1, -0.08, 0], len=0.62, weight=9, color="accent"),
    ]  # fmt: skip
    i, g = on("ice"), on("grass")
    flight = [
        i("C01", 0, "flag", dist=9.2, elev=9, azim=-56, look_offset=[0, -0.05, 0]),
        i("C01", 0.95, "flag", dist=8.6, elev=8, azim=-48, look_offset=[0.1, -0.05, 0]),
        i("C02", 0.5, "teamB", dist=5.2, elev=4, azim=-38, look_offset=[0, 0.05, 0]),
        i("C02", 0.95, "teamB", dist=4.7, elev=5, azim=-46, look_offset=[0, 0.05, 0]),
        i("C03", 0.45, "flag", dist=3.7, elev=5, azim=-4, look_offset=[0, 0.06, 0]),
        i("C03", 0.95, "flag", dist=3.4, elev=6, azim=6, look_offset=[0, 0.06, 0]),
        g("C04", 0, "handA", dist=4.5, elev=6, azim=30, look_offset=[-0.85, -0.05, 0]),
        g("C04", 0.95, "handA", dist=4.0, elev=5, azim=22, look_offset=[-0.8, -0.02, 0]),
        i("C05", 0, "footA", dist=3.6, elev=4, azim=8, look_offset=[-0.2, 0.35, 0]),
        i("C05", 0.95, "footA", dist=2.9, elev=3, azim=-6, look_offset=[-0.15, 0.3, 0]),
        i("C06", 0.5, "teamB", dist=6.0, elev=9, azim=-24, look_offset=[-0.1, 0.0, 0]),
        i("C06", 0.95, "teamB", dist=5.6, elev=8, azim=-34, look_offset=[-0.1, 0.0, 0]),
        g("C07", 0, "footA", dist=2.8, elev=5, azim=36, look_offset=[-0.05, 0.2, 0]),
        g("C07", 0.6, "teamA", dist=6.0, elev=6, azim=42, look_offset=[0.3, -0.1, 0]),
        g("C07", 0.95, "teamA", dist=5.8, elev=5, azim=36, look_offset=[0.3, -0.1, 0]),
        g("C08", 0, "teamA", dist=4.8, elev=4, azim=18, look_offset=[0.1, 0.0, 0]),
        g("C08", 0.95, "teamA", dist=4.3, elev=3, azim=4, look_offset=[0.1, 0.0, 0]),
        i("C09", 0, "footA", dist=3.4, elev=4, azim=40, look_offset=[-0.1, 0.35, 0]),
        i("C09", 0.35, "footA", dist=3.8, elev=4, azim=44, look_offset=[-0.1, 0.35, 0]),
    ]  # fmt: skip
    return film(
        "can-the-stronger-team-lose-at-tug-of-war", "Why feet, not arms, win a tug of war",
        ["Can the Stronger Team Lose at Tug of War?", "Tug of War Isn't Won With Your Arms", "How 3 Kids Can Beat 3 Adults at Tug of War"],
        "Turns over what everyone believes about a game they have played.",
        [
            ("hook", "hook", "Can the stronger team lose at tug of war?", 0, (), "stronger"),
            ("setup", "setup", "Yes, three strong adults can lose to three kids.", 0, ("CL2",), "kids"),
            ("setup", "escalate", "Because the rope pulls both teams equally hard.", 0, ("CL1",), "equally"),
            ("escalate", "rehook", "So strong arms alone can't win it.", 0, ("CL1",), "alone"),
            ("escalate", "evidence", "Put the adults on ice, and their shoes just slide.", 0, ("CL3",), "slide"),
            ("payoff", "mechanism", "But the kids stand on rubber, so they walk away with it.", 0, ("CL3",), "rubber"),
            ("payoff", "answer", "Whoever pushes harder on the ground wins.", 0, ("CL2",), "ground"),
            ("twist", "takeaway", "So next time, lean back, stay low, and dig in.", 0, ("CL2",), "low"),
            ("twist", "loop", "You don't win it with your arms, but with your shoes.", 0, ("CL2",), "shoes"),
        ],
        props, flight,
        {"rink": scene("rink", "ice", 5.2, at=[0, 0, 0]), "field": scene("stadium", "grass", 5.2, scale=1, at=[0, 0, 0])},
        cut(("C01", "rink"), ("C04", "field"), ("C05", "rink"), ("C07", "field"), ("C09", "rink")),
        [("C01", "TUG OF WAR"), ("C03", "SAME ROPE"), ("C04", "NOT THE ARMS"), ("C05", "ON ICE"), ("C07", "THE FEET"), ("C08", "HOW TO WIN")],
        [
            ("Tug of war: who wins?", "How Everything Works (Louis A. Bloomfield, University of Virginia)", 2010, "https://howeverythingworks.org/?p=1683", "org"),
            ("Tug of war demonstration", "Colorado State University, Little Shop of Physics", 2015, "https://www.physics.colostate.edu/?p=9122", "org"),
        ],
        [
            ("Ignoring the rope's own mass, the two teams always exert equal forces on one another.", "S1"),
            ("The winning team is the one that gets more friction from the ground than it needs, so 3 strong adults can lose to 3 kids with better grip.", "S1", 3, "people"),
            ("With less grip on the floor, the stronger side loses its advantage.", "S2"),
        ],
        ("The stronger arms always win.", "C07", ["ground"],
         [("C02", "Can the stronger team lose at tug of war", "Three adults can lose to three kids"), ("C03", "Adults can lose to kids", "The rope pulls both teams equally"), ("C04", "The rope pulls both equally", "Strong arms alone can't win it"), ("C05", "It isn't the arms", "On ice the shoes just slide"), ("C06", "The adults slide", "The kids stand on rubber")],
         ("C08", "Lean back, stay low and dig your feet in.", "S1")),
        [
            ("vs", "STRONGER TEAM LOSES?", "C01", 0.3, "surprise", "Adults sliding toward a team of kids."),
            ("before_disaster", "SAME PULL", "C03", 0.75, "curiosity", "Two equal arrows on one rope."),
            ("before_disaster", "WATCH THE SHOES", "C05", 0.6, "surprise", "The feet that lose the game."),
        ],
        ("tug of war",
         "Tug of war isn't won with your arms. The rope pulls both teams equally hard, so the winner is whoever pushes harder on the ground. Put the strong team on ice and the kids on rubber, and the kids walk away with the rope.",
         "How Everything Works (Univ. of Virginia); Colorado State University physics demonstration.",
         ["tug of war", "how to win tug of war", "tug of war physics", "friction", "newton's third law", "everyday physics", "physics myths"],
         "Who's the strongest puller you know, and how would they do on ice?",
         "Put the strong team on ice and watch what happens.", ["tugofwar", "physics", "friction", "learnontiktok"], "Who would you put at the back of the rope?", ["TugOfWar", "Physics", "Science"]),
        universe="B", series="everyday-physics", narrative="versus", lead="tug_line", angles=("search", "contrast", "number"),
    )  # fmt: skip


# ── 09/01 ───────────────────────────────────────────────────────────────────────────────────────────────────────────────
def foot():
    man = {"id": "man", "type": "seat_person", "in": "home", "at": [0, 0, 0], "clips": ["stand_up"], "tracks": {
        "cross": track(("C01", 0, 1), ("C01", 0.38, 1), ("C01", 0.78, 0, "smooth"), *reset("C04", 0.5, 0, 1), ("C06", 0.05, 1), ("C06", 0.45, 0, "smooth"), *reset("C07", 0.5, 0, 0.6), ("C08", 0, 0.6), ("C08", 0.35, 0, "smooth"), ("C09", 0.35, 0), ("C09", 0.85, 1, "smooth")),
        "prick": track(("C01", 0, 0.35), ("C01", 0.8, 1), ("C06", 0.1, 0.35), ("C06", 0.6, 1), ("C08", 0.3, 1), ("C08", 0.95, 0.12), ("C09", 0.4, 0), ("C09", 1, 0.35)),
        "tap": track(("C06", 0.5, 0), ("C06", 0.65, 1, "smooth"), ("C07", 0.4, 1), ("C07", 0.6, 0), ("C08", 0.4, 0), ("C08", 0.55, 1, "smooth"), ("C08", 0.95, 1), ("C09", 0.1, 0, "smooth")),
    }}  # fmt: skip
    nerve = {"id": "nerve", "type": "nerve_press", "in": "lab", "at": [0, 0, 0], "tracks": {
        "press": track(("C03", 0.2, 0), ("C03", 0.85, 1, "smooth"), ("C05", 0.15, 1), ("C05", 0.55, 0, "smooth")),
        "fuzz": track(("C05", 0.4, 0), ("C05", 0.85, 0.5, "smooth"), ("C07", 0.1, 0.6), ("C07", 0.4, 1, "smooth")),
    }}  # fmt: skip
    lab = {"in": "lab"}
    props = [
        man, nerve,
        during("speed", "label_chip", ("C02", 0.55, "C02", 0.99), **lab, of="nerve", index="brain", anchor_offset=[0, 0.46, 0], text="ABOUT 100 MPH", side="up", **CHIP),
        during("cut", "label_chip", ("C04", 0.35, "C04", 0.99), **lab, of="nerve", index="brain", anchor_offset=[0, 0.58, 0], text="NO SIGNAL", side="up", **CHIP),
        during("noise", "label_chip", ("C07", 0.5, "C07", 0.99), **lab, of="nerve", index="brain", anchor_offset=[0, 0.42, 0], text="RANDOM SIGNALS", side="up", **CHIP),
    ]  # fmt: skip
    m, n = on("man"), on("nerve")
    flight = [
        m("C01", 0, "foot", dist=5.4, elev=6, azim=36, look_offset=[0.24, 0.68, 0]),
        m("C01", 0.9, "foot", dist=4.4, elev=8, azim=24, look_offset=[0, 0.54, 0]),
        n("C02", 0, "mid", dist=6.9, elev=8, azim=28, look_offset=[0, 0.38, 0]),
        n("C02", 0.95, "mid", dist=6.2, elev=5, azim=8, look_offset=[0, 0.42, 0]),
        n("C03", 0.5, "clamp", dist=4.4, elev=6, azim=-8, look_offset=[0, 0.33, 0]),
        n("C03", 0.95, "clamp", dist=4.0, elev=5, azim=-18, look_offset=[0, 0.31, 0]),
        n("C04", 0.5, "brain", dist=3.4, elev=6, azim=8, look_offset=[0, -0.3, 0]),
        n("C04", 0.95, "brain", dist=2.8, elev=6, azim=22, look_offset=[0, -0.24, 0]),
        n("C05", 0.45, "clamp", dist=4.3, elev=8, azim=-24, look_offset=[0, 0.33, 0]),
        n("C05", 0.95, "clamp", dist=4.0, elev=7, azim=-12, look_offset=[0, 0.31, 0]),
        m("C06", 0, "foot", dist=5.0, elev=7, azim=34, look_offset=[0.22, 0.62, 0]),
        m("C06", 0.95, "foot", dist=4.3, elev=9, azim=14, look_offset=[0, 0.53, 0]),
        n("C07", 0, "brain", dist=3.6, elev=8, azim=-24, look_offset=[0, -0.3, 0]),
        n("C07", 0.5, "brain", dist=2.0, elev=4, azim=2, look_offset=[0, 0.02, 0]),
        n("C07", 0.95, "brain", dist=1.75, elev=4, azim=-8, look_offset=[0, 0.03, 0]),
        m("C08", 0, "foot", dist=5.0, elev=6, azim=-28, look_offset=[0, 0.62, 0]),
        m("C08", 0.95, "foot", dist=4.4, elev=7, azim=-8, look_offset=[0, 0.54, 0]),
        m("C09", 0.4, "foot", dist=5.0, elev=7, azim=14, look_offset=[0, 0.62, 0]),
    ]  # fmt: skip
    return film(
        "why-your-foot-falls-asleep", "Why your foot falls asleep and tingles",
        ["Why Does Your Foot Fall Asleep?", "Your Foot Isn't Asleep. The Line Is Down", "Your Foot Talks at 100 MPH, Until You Sit On It"],
        "A question everyone has asked with one numb foot in the air.",
        [
            ("hook", "hook", "Why does your foot fall asleep?", 0, (), "asleep"),
            ("setup", "setup", "Your foot talks to your brain at about one hundred miles an hour.", 0, ("CL1",), "hundred"),
            ("setup", "escalate", "But when you cross your legs, you squash that line.", 0, ("CL2",), "squash"),
            ("escalate", "rehook", "So the messages stop, and your foot goes quiet.", 0, ("CL2",), "stop"),
            ("escalate", "mechanism", "Then you move your leg, and the nerve wakes back up.", 0, ("CL3",), "wakes"),
            ("payoff", "escalate", "That's when you feel pins and needles.", 0, ("CL3",), "needles"),
            ("payoff", "answer", "But nothing is poking you: the nerve is firing at random.", 0, ("CL3",), "random"),
            ("twist", "takeaway", "Uncross your legs, and give it two minutes.", 0, ("CL4",), "minutes"),
            ("twist", "loop", "Your foot wasn't asleep, the line was down.", 0, ("CL2",), "line"),
        ],
        props, flight,
        {"home": scene("home", "man", spot="rug", at=[0, 0, 0]), "lab": scene("sportlab", "nerve", at=[0, 0, 0])},
        cut(("C01", "home"), ("C02", "lab"), ("C06", "home"), ("C07", "lab"), ("C08", "home", WIPE, 1)),
        [("C01", "NUMB FOOT"), ("C02", "THE LINE"), ("C03", "THE SQUEEZE"), ("C04", "SILENCE"), ("C05", "WAKING UP"), ("C07", "FALSE ALARM"), ("C08", "TWO MINUTES")],
        [
            ("Peroneal nerve motor conduction to the extensor digitorum brevis (242 people)", "American Journal of Physical Medicine & Rehabilitation 78:S26 (Buschbacher)", 1999, "https://pubmed.ncbi.nlm.nih.gov/10573094/", "journal"),
            ("When should you worry about pins and needles?", "Cleveland Clinic", 2022, "https://health.clevelandclinic.org/worry-pins-needles", "org"),
            ("Paresthesia", "National Institute of Neurological Disorders and Stroke", 2024, "https://www.ninds.nih.gov/health-information/disorders/paresthesia", "gov"),
        ],
        [
            ("In 242 healthy people a leg nerve carried signals at 44 to 49 metres per second on average, about 100 miles per hour.", "S1", 100, "mph"),
            ("Sustained pressure on a limb, such as sitting with crossed legs, blocks the pathways for nerve signals.", "S2"),
            ("When the pressure is released, tingling 'pins and needles' follows as the nerve recovers.", "S3"),
            ("The feeling gradually goes away after a couple of minutes.", "S2", 2, "minutes"),
        ],
        ("Your foot ran out of blood.", "C07", ["random", "firing"],
         [("C02", "Why does your foot fall asleep", "It talks to your brain at a hundred miles an hour"), ("C03", "Foot to brain", "You squash that line"), ("C04", "The line is squashed", "The messages stop"), ("C05", "Your foot goes quiet", "Then the nerve wakes back up"), ("C06", "The nerve wakes up", "You feel pins and needles")],
         ("C08", "Uncross your legs and wait a couple of minutes.", "S2")),
        [
            ("before_disaster", "FOOT ASLEEP?", "C01", 0.6, "recognition", "The numb foot everyone knows.", {"zoom": 1.1}),
            ("before_disaster", "LINE IS DOWN", "C03", 0.9, "surprise", "A nerve squeezed flat in a clamp."),
            ("big_number", "FOOT TO BRAIN", "C02", 0.8, "surprise", "How fast your foot talks.", {"number": "100 MPH"}),
        ],
        ("foot fall asleep",
         "Why does your foot fall asleep? Cross your legs and you squash the nerve that lets your foot talk to your brain. The messages stop, the foot goes quiet, and when the nerve wakes up it fires at random: pins and needles. If numbness is frequent or doesn't go away, talk to a doctor.",
         "Cleveland Clinic; NINDS (Paresthesia); Buschbacher (1999), Am J Phys Med Rehabil 78:S26 (leg nerve speed 44–49 m/s).",
         ["why does your foot fall asleep", "foot asleep", "pins and needles", "numb foot", "nerves", "body myths", "human body facts"],
         "Which falls asleep on you more: a foot, an arm, or a hand?",
         "Your foot isn't asleep. The line is down.", ["humanbody", "bodyfacts", "nerves", "learnontiktok"], "Foot, arm or hand: which one gets you?", ["HumanBody", "BodyFacts", "Science"]),
        universe="A", series="body-myths", narrative="mystery", lead="seat_person",
    )  # fmt: skip


# ── 10/01 ───────────────────────────────────────────────────────────────────────────────────────────────────────────────
def bike():
    v = 5.4  # m/s = 12 dặm/giờ: nằm trong khoảng tự đứng của xe đạp chuẩn
    ghost = {"type": "ghost_bike", "v": v, "kick": 0.85, "at": [0, 0, 0]}
    roll = {**ghost, "id": "roll", "in": "path", "tracks": {"t": track(("C01", 0, -0.12), ("C01", 1, 0.98), *reset("C05", 0.5, 1.0, -1.25), ("C09", 0, -1.22), ("C09", 1, -0.12))}}
    push = {**ghost, "id": "push", "in": "lawn", "tracks": {"t": track(("C02", 0, -0.35), ("C02", 1, 0.95))}}
    fork = {**ghost, "id": "fork", "in": "lane", "trail": True, "tracks": {"t": track(("C06", 0, -0.08), ("C06", 1, 0.55), ("C07", 1, 1.35))}}
    slow = {**ghost, "id": "slow", "in": "gate", "v": 1.0, "kick": 0.3, "tracks": {"t": track(("C03", 0, -0.1), ("C03", 0.85, 1.65))}}
    ride = {**ghost, "id": "ride", "in": "road", "kick": 0.55, "rider": True, "tracks": {"t": track(("C08", 0, -0.2), ("C08", 1, 1.35))}}
    belt = {**ghost, "id": "belt", "in": "lab", "belt": True, "kicks": [[0.1, 0.5], [0.6, -0.5]], "tracks": {"t": track(("C04", 0, 0), ("C04", 1, 3.0))}}
    skate = {"id": "skate", "type": "skate_bike", "in": "bench", "v": 5, "kicks": [[0.1, 0.5], [0.6, -0.5]], "at": [0, 0, 0], "tracks": {"t": track(("C05", 0, 0), ("C05", 1, 3.6))}}
    slowmo = [("C01", 0, 0.45), ("C02", 1, 0.45), ("C03", 0, 0.75), ("C03", 1, 0.75), ("C04", 0, 1), ("C05", 1, 1), ("C06", 0, 0.22), ("C06", 1, 0.22), ("C07", 0.2, 0.3), ("C07", 1, 0.3), ("C08", 0, 0.45), ("C09", 1, 0.45)]  # fmt: skip
    props = [
        roll, push, fork, slow, ride, belt, skate,
        during("nudge", "arrow_thin", ("C02", 0.16, "C02", 0.62), **{"in": "lawn"}, of="push", index="bars", anchor_offset=[0.62, -0.02, -0.2], dir=[-1, 0, 0], len=0.5, weight=4, color="accent"),
        during("mph", "label_chip", ("C04", 0.3, "C04", 0.99), **{"in": "lab"}, of="belt", index="bike", anchor_offset=[0, 0.72, 0], text="12 MPH", side="up", **CHIP),
        during("spin", "label_chip", ("C05", 0.25, "C05", 0.99), **{"in": "bench"}, of="skate", index="bike", anchor_offset=[0, 0.62, 0], text="SPIN CANCELLED", side="up", **CHIP),
        during("tip", "arrow_thin", ("C03", 0.3, "C03", 0.85), **{"in": "gate"}, of="slow", index="bars", anchor_offset=[-0.1, 0.1, 0], dir=[-1, -0.3, 0], len=0.42, weight=5, color="mean_a"),
        during("again", "arrow_thin", ("C09", 0.2, "C09", 0.55), **{"in": "path"}, of="roll", index="bars", anchor_offset=[-0.1, 0.12, 0.1], dir=[-1, 0, 0], len=0.4, weight=4, color="mean_a"),
        during("caught", "arrow_thin", ("C09", 0.45, "C09", 0.9), **{"in": "path"}, of="roll", index="front", anchor_offset=[-0.06, -0.2, 0.36], dir=[-1, 0, 0.35], len=0.4, weight=4, color="accent"),
        during("under", "arrow_thin", ("C07", 0.35, "C07", 0.95), **{"in": "lane"}, of="fork", index="ground", anchor_offset=[-0.08, 0.02, 0.5], dir=[-1, 0, 0.35], len=0.4, weight=5, color="accent"),
        during("go", "arrow_thin", ("C08", 0.4, "C08", 0.99), **{"in": "road"}, of="ride", index="ground", anchor_offset=[0.5, 0.05, -0.2], dir=[0, 0, 1], len=0.75, weight=5, color="accent"),
        during("steer", "label_chip", ("C06", 0.4, "C06", 0.99), **{"in": "lane"}, of="fork", index="front", anchor_offset=[0, 0.76, 0], text="STEERS IN", side="up", **CHIP),
        during("fall", "arrow_thin", ("C06", 0.12, "C06", 0.5), **{"in": "lane"}, of="fork", index="bars", anchor_offset=[-0.1, 0.12, 0.1], dir=[-1, 0, 0], len=0.34, weight=4, color="mean_a"),
        during("turn", "arrow_thin", ("C06", 0.42, "C06", 0.99), **{"in": "lane"}, of="fork", index="front", anchor_offset=[-0.06, -0.2, 0.36], dir=[-1, 0, 0.35], len=0.32, weight=4, color="accent"),
    ]  # fmt: skip
    r, p, f, s, d, b, k = (on(x) for x in ("roll", "push", "fork", "slow", "ride", "belt", "skate"))
    flight = [
        r("C01", 0, "bike", dist=4.4, elev=6, azim=44),
        r("C01", 0.95, "bike", dist=4.2, elev=5, azim=22),
        p("C02", 0, "bike", dist=4.6, elev=9, azim=-20, look_offset=[0, 0.1, 0]),
        p("C02", 0.95, "bike", dist=3.6, elev=6, azim=-4, look_offset=[0, 0.05, 0]),
        s("C03", 0, "bike", dist=5.0, elev=7, azim=34),
        s("C03", 0.95, "bike", dist=5.0, elev=12, azim=24, look_offset=[0, 0.1, 0]),
        b("C04", 0, "bike", dist=5.6, elev=9, azim=36, look_offset=[0, 0.1, 0]),
        b("C04", 0.95, "bike", dist=4.8, elev=8, azim=18, look_offset=[0, 0.1, 0]),
        k("C05", 0, "bike", dist=4.2, elev=8, azim=56),
        k("C05", 0.95, "bike", dist=3.6, elev=7, azim=34),
        f("C06", 0, "front", dist=3.6, elev=7, azim=16, look_offset=[0, 0.2, 0]),
        f("C06", 0.95, "front", dist=3.0, elev=5, azim=4, look_offset=[0, 0.2, 0]),
        f("C07", 0.45, "bike", dist=5.0, elev=34, azim=150),
        f("C07", 0.95, "bike", dist=4.8, elev=42, azim=170),
        d("C08", 0, "bike", dist=6.0, elev=5, azim=-42),
        d("C08", 0.95, "bike", dist=4.8, elev=4, azim=-24),
        r("C09", 0, "bike", dist=6.4, elev=8, azim=62),
    ]  # fmt: skip
    park = lambda halo, x, z, **o: scene("park", halo, 6.5, scale=1, at=[x, 0, z], **MORNING, **o)  # noqa: E731
    return film(
        "how-do-bikes-stay-up", "How a moving bike keeps itself up",
        ["How Do Bikes Stay Up Without a Rider?", "A Bike Doesn't Need You to Stay Up", "Push an Empty Bike at 12 MPH and Watch"],
        "Five plain words everyone has wondered, with an answer that surprises engineers too.",
        [
            ("hook", "hook", "How do bikes stay up?", 0, (), "bikes"),
            ("setup", "setup", "Push an empty one, and it can steady itself.", 0, ("CL1",), "itself"),
            ("setup", "escalate", "But go too slow, and it tips over.", 0, ("CL1",), "slow"),
            ("escalate", "evidence", "In computer models, twelve miles an hour is enough.", 0, ("CL1",), "twelve"),
            ("escalate", "rehook", "It's not just spinning wheels, because engineers cancelled that and it still worked.", 0, ("CL2",), "engineers"),
            ("payoff", "mechanism", "The trick: when it leans, the front wheel steers into the fall.", 0, ("CL3",), "steers"),
            ("payoff", "answer", "So the wheels roll back under the weight.", 0, ("CL3",), "under"),
            ("twist", "takeaway", "So if you wobble, roll a little faster.", 0, ("CL1",), "faster"),
            ("twist", "loop", "It isn't balancing, it's catching itself, again and again.", 0, ("CL3",), "catching"),
        ],
        props, flight,
        {
            "path": park("roll", 0, 0), "lawn": park("push", 9, 2), "lane": park("fork", -8, 3), "gate": park("slow", 4, -3), "road": park("ride", -3, 1),
            "lab": scene("sportlab", "belt", at=[0, 0, 0]), "bench": scene("sportlab", "skate", at=[1.6, 0, 0]),
        },
        cut(("C01", "path"), ("C02", "lawn"), ("C03", "gate"), ("C04", "lab"), ("C05", "bench"), ("C06", "lane"), ("C08", "road"), ("C09", "path")),
        [("C01", "NO RIDER"), ("C03", "TOO SLOW"), ("C04", "FAST ENOUGH"), ("C05", "NOT THE WHEELS"), ("C06", "THE TRICK"), ("C08", "ROLL FASTER")],
        [
            ("Linearized dynamics equations for the balance and steer of a bicycle", "Proc. R. Soc. A 463:1955 (Meijaard, Papadopoulos, Ruina, Schwab)", 2007, "https://repository.tudelft.nl/record/uuid:6fc18003-1029-4b55-8437-8a2d04756028", "journal"),
            ("A bicycle can be self-stable without gyroscopic or caster effects", "Science 332:339 (Kooijman et al.); Cornell Chronicle", 2011, "https://news.cornell.edu/index.php/node/270218", "org"),
        ],
        [
            ("The benchmark bicycle model steadies itself between about 4.3 and 6.0 metres per second; 12 miles per hour is inside that range. Slower, it tips over.", "S1", 12, "mph"),
            ("Engineers built a bicycle that cancels the gyroscopic effect of spinning wheels and the trail effect; it was still stable on its own.", "S2"),
            ("A self-stable bicycle turns its handlebars in the direction of a fall.", "S2"),
        ],
        ("The spinning wheels hold it up.", "C07", ["under", "weight"],
         [("C02", "How do bikes stay up", "An empty one can steady itself"), ("C03", "It steadies itself", "Too slow and it tips over"), ("C04", "Too slow tips over", "Twelve miles an hour is enough"), ("C05", "Fast enough", "It's not just the spinning wheels"), ("C06", "Not the wheels", "The front wheel steers into the fall")],
         ("C08", "If you wobble, roll a little faster.", "S1")),
        [
            ("before_disaster", "BIKES STAY UP?", "C01", 0.6, "curiosity", "An empty bike rolling on its own."),
            ("before_disaster", "NO RIDER", "C02", 0.35, "surprise", "The bike leans and nobody is on it."),
            ("big_number", "RIDES ITSELF", "C02", 0.8, "surprise", "The speed that keeps it up.", {"number": "12 MPH"}),
        ],
        ("how do bikes stay up",
         "How do bikes stay up? Push an empty one and it can steady itself. When it leans, the front wheel steers into the fall and rolls back under the weight. It isn't just the spinning wheels: engineers cancelled that effect and the bike still stayed up.",
         "Meijaard et al. (2007), Proc. R. Soc. A 463:1955; Kooijman et al. (2011), Science 332:339 via Cornell Chronicle.",
         ["how do bikes stay up", "bicycle physics", "self stable bicycle", "why bikes don't fall over", "gyroscopic effect", "everyday physics", "cycling science"],
         "How old were you when a bike finally caught itself under you?",
         "It isn't balancing. It's catching itself.", ["cycling", "physics", "bike", "learnontiktok"], "When did you learn to ride?", ["Cycling", "Physics", "Science"]),
        universe="B", series="everyday-physics", narrative="mystery", lead="ghost_bike",
        take={"time": [{"shot": a, "u": u, "rate": q} for a, u, q in slowmo]},
    )  # fmt: skip


# ── 11/01 ───────────────────────────────────────────────────────────────────────────────────────────────────────────────
def cramp():
    man = {"id": "man", "type": "cramp_runner", "in": "field", "at": [0, 0, 0], "tracks": {
        "x": track(("C01", 0, -1.75), ("C01", 0.36, -0.25), ("C01", 0.56, 0), *reset("C04", 0.5, 0, 0), ("C08", 1, 0), *reset("C08", 0.999, 0, 0), ("C09", 0.12, -7.8), ("C09", 0.13, -7.8), ("C09", 1, -1.75)),
        "go": track(("C01", 0.3, 1), ("C01", 0.56, 0), ("C08", 0.99, 0), ("C08", 1, 1)),
        "grab": track(("C01", 0.5, 0), ("C01", 0.86, 1, "smooth"), ("C04", 0.5, 1), ("C05", 0.5, 0)),
        "stretch": track(("C07", 0.5, 0), ("C08", 0.02, 0), ("C08", 0.5, 1, "smooth"), ("C08", 0.99, 1), ("C08", 1, 0)),
        "sweat": track(("C01", 0.5, 0), ("C01", 0.9, 1), ("C04", 0.5, 1), ("C04", 0.6, 0)),
    }}  # fmt: skip
    pack = [{"id": f"p{i}", "type": "cramp_runner", "in": "track", "at": [x, 0, z], "ph": ph, "shirt": c, "tracks": {"x": track(("C03", 0, -4.6), ("C04", 1, 7.4))}} for i, (x, z, ph, c) in enumerate([(-0.5, -1.0, 0.5, "#a85f2b"), (0.75, -1.9, 0.15, "#3f7a5c"), (-1.7, -1.7, 1.1, "#8a4256"), (1.5, -0.75, 0.8, "#7a6a45")])]  # fmt: skip
    hurt = {"id": "hurt", "type": "cramp_runner", "in": "track", "at": [0.3, 0, 0], "tracks": {
        "x": track(("C03", 0, -4.6), ("C04", 0.1, 1.5), ("C04", 0.3, 2.2), ("C04", 0.42, 2.35)),
        "go": track(("C04", 0.12, 1), ("C04", 0.42, 0)),
        "grab": track(("C04", 0.36, 0), ("C04", 0.7, 1, "smooth")),
    }}  # fmt: skip
    calf = {"id": "calf", "type": "calf_rig", "in": "lab", "at": [0, 0, 0], "rot": [0, 90, 0], "tracks": {
        "rate": track(("C05", 0.3, 2), ("C06", 0.2, 3), ("C06", 0.7, 13)),
        "lock": track(("C06", 0.45, 0), ("C06", 0.95, 0.8, "smooth"), ("C07", 0.3, 1)),
        "foot": track(("C06", 0.6, 0), ("C07", 0.35, -1, "smooth")),
    }}  # fmt: skip
    tk, lab = {"in": "track"}, {"in": "lab"}
    props = [
        man, *pack, hurt, calf,
        during("many", "label_chip", ("C03", 0.35, "C03", 0.99), **tk, of="hurt", index="head", anchor_offset=[0, 0.36, 0], text="210 RACERS", side="up", **CHIP),
        during("same", "label_chip", ("C04", 0.6, "C04", 0.99), **tk, of="hurt", index="head", anchor_offset=[-0.2, 0.42, 0], text="NOT MORE DEHYDRATED", side="up", **CHIP),
        during("tired", "label_chip", ("C05", 0.4, "C05", 0.99), **lab, of="calf", index="nerve", anchor_offset=[0.0, 0.36, 0.36], text="TIRED NERVE", side="up", **CHIP),
    ]  # fmt: skip
    m, h, c = on("man"), on("hurt"), on("calf")
    flight = [
        m("C01", 0, "man", dist=5.0, elev=5, azim=26),
        m("C01", 0.6, "man", dist=4.4, elev=5, azim=10),
        m("C01", 0.95, "calf", dist=3.4, elev=5, azim=-6, look_offset=[0.3, 0.3, 0]),
        m("C02", 0.55, "head", dist=2.1, elev=2, azim=24, look_offset=[0, -0.08, 0]),
        m("C02", 0.95, "head", dist=1.9, elev=2, azim=32, look_offset=[0, -0.1, 0]),
        h("C03", 0, "man", dist=7.4, elev=7, azim=42, look_offset=[0.1, 0.1, 0]),
        h("C03", 0.95, "man", dist=6.2, elev=5, azim=28, look_offset=[0.1, 0.1, 0]),
        h("C04", 0.5, "man", dist=5.0, elev=5, azim=10),
        h("C04", 0.95, "man", dist=4.2, elev=5, azim=-4),
        c("C05", 0, "nerve", dist=2.0, elev=4, azim=14, look_offset=[0, -0.1, 0]),
        c("C05", 0.95, "nerve", dist=2.4, elev=4, azim=4, look_offset=[0.1, -0.2, 0]),
        c("C06", 0.5, "calf", dist=3.1, elev=3, azim=-10, look_offset=[0, 0.1, 0]),
        c("C06", 0.95, "calf", dist=2.7, elev=3, azim=-18, look_offset=[0, 0.05, 0]),
        c("C07", 0.5, "calf", dist=4.3, elev=5, azim=8, look_offset=[0.1, -0.2, 0], fit=1),
        c("C07", 0.95, "calf", dist=3.9, elev=5, azim=16, look_offset=[0.1, -0.2, 0], fit=1),
        m("C08", 0, "man", dist=4.8, elev=6, azim=-30),
        m("C08", 0.95, "calf", dist=3.2, elev=5, azim=-14, look_offset=[0.25, 0.25, 0]),
        m("C09", 0.13, "man", dist=6.4, elev=6, azim=50),
    ]  # fmt: skip
    again = {**man, "id": "again", "in": "field2", "tracks": {"x": track(("C09", 0, -9.0), ("C09", 1, -1.75))}}
    man["tracks"]["x"] = track(("C01", 0, -1.75), ("C01", 0.36, -0.25), ("C01", 0.56, 0))
    man["tracks"]["go"] = track(("C01", 0.3, 1), ("C01", 0.56, 0))
    man["tracks"]["stretch"] = track(("C08", 0.02, 0), ("C08", 0.5, 1, "smooth"))
    props.insert(1, again)
    flight[-1] = on("again")("C09", 0, "man", dist=6.4, elev=6, azim=50)
    sb = film(
        "why-do-muscles-cramp", "What really makes a muscle cramp",
        ["Why Do Muscles Cramp? It May Not Be Sweat", "Your Cramp May Not Be Thirsty", "210 Ironman Racers and the Cramp Myth"],
        "Four words runners type mid-cramp, answered with a real race.",
        [
            ("hook", "hook", "Why do muscles cramp?", 2.0, (), "cramp"),
            ("setup", "setup", "Most people blame sweat and salt.", 2.3, ("CL1",), "sweat"),
            ("setup", "escalate", "But scientists followed two hundred ten Ironman racers.", 3.4, ("CL1",), "Ironman"),
            ("escalate", "evidence", "The ones who cramped weren't any more dehydrated.", 3.1, ("CL1",), "dehydrated"),
            ("escalate", "rehook", "So the leading idea now is a tired nerve.", 2.8, ("CL2",), "nerve"),
            ("payoff", "mechanism", "When a muscle wears out, its nerve can keep shouting: squeeze.", 3.9, ("CL2",), "squeeze"),
            ("payoff", "answer", "So the muscle locks, and it can't hear the word relax.", 3.0, ("CL2",), "locks"),
            ("twist", "takeaway", "That's why a slow stretch helps: it tells the muscle to let go.", 4.0, ("CL3",), "stretch"),
            ("twist", "loop", "It may not be thirsty, it's stuck on go.", 2.7, ("CL2",), "stuck"),
        ],
        props, flight,
        {
            "field": scene("stadium", "man", 4.6, scale=1, at=[0, 0, 0]), "field2": scene("stadium", "again", 8, scale=1, at=[0, 0, 0]),
            "track": scene("stadium", "hurt", 6.5, scale=1, at=[-9, 0, 5]), "lab": scene("sportlab", "calf", at=[0, 0, 0]),
        },
        cut(("C01", "field"), ("C03", "track"), ("C05", "lab"), ("C08", "field", WIPE, -1), ("C09", "field2")),
        [("C01", "THE CRAMP"), ("C02", "THE BLAME"), ("C03", "THE TEST"), ("C05", "THE NERVE"), ("C07", "LOCKED"), ("C08", "SLOW STRETCH")],
        [
            ("Increased running speed and previous cramps rather than dehydration or serum sodium changes predict exercise-associated muscle cramping", "British Journal of Sports Medicine 45:650 (Schwellnus et al.)", 2011, "https://pubmed.ncbi.nlm.nih.gov/21148567/", "journal"),
            ("A narrative review of exercise-associated muscle cramps", "Muscle & Nerve 54:177 (Nelson & Churilla)", 2016, "https://pubmed.ncbi.nlm.nih.gov/27159592/", "journal"),
        ],
        [
            ("In 210 Ironman triathletes, those who cramped showed no significant difference in weight loss or blood salts from those who did not.", "S1", 210, "racers"),
            ("Evidence points to neuromuscular fatigue: too much 'contract' drive and too little 'relax' signal to the nerve cells of the muscle.", "S2"),
            ("The most successful treatment for an acute exercise cramp is stretching.", "S2"),
        ],
        ("You sweated out too much salt.", "C07", ["locks", "relax"],
         [("C02", "Why do muscles cramp", "Most people blame sweat and salt"), ("C04", "Scientists followed 210 racers", "The crampers weren't more dehydrated"), ("C06", "The leading idea is a tired nerve", "It keeps shouting squeeze")],
         ("C08", "Stretch the cramped muscle slowly and gently.", "S2")),
        [
            ("before_disaster", "MUSCLE CRAMP?", "C01", 0.95, "recognition", "The grab every runner knows.", {"zoom": 1.0}),
            ("before_disaster", "STUCK ON GO", "C07", 0.6, "surprise", "A locked calf glowing with signals."),
            ("big_number", "RACERS", "C03", 0.7, "curiosity", "A real race, a real count.", {"number": "210"}),
        ],
        ("muscles cramp",
         "Why do muscles cramp? Most people blame sweat and salt. But in a study of 210 Ironman racers, the ones who cramped weren't more dehydrated. The leading idea is a tired nerve that keeps telling the muscle to squeeze, and a slow stretch helps it let go. If cramps are frequent or happen at rest, talk to a doctor.",
         "Schwellnus et al. (2011), Br J Sports Med 45:650; Nelson & Churilla (2016), Muscle & Nerve 54:177.",
         ["why do muscles cramp", "muscle cramps", "calf cramp", "leg cramps running", "cramp stretch", "inside your run", "running science"],
         "Where do your cramps hit first: calf, foot, or hamstring?",
         "The salt story has a problem: 210 racers.", ["running", "runtok", "musclecramps", "learnontiktok"], "Calf, foot or hamstring?", ["Running", "Runners", "Science"]),
        universe="A", series="inside-your-run", narrative="myth_fact", lead="cramp_runner", angles=("search", "contrast", "number"),
    )  # fmt: skip
    sb["takes"]["T1"]["flight"][-1].update(of="again", subject="again")  # khung cuối = khung đầu, nhưng người ở nơi "field2"
    return sb


VIDEOS = {"dizzy": dizzy, "skater": skater, "arms": arms, "tug": tug, "foot": foot, "bike": bike, "cramp": cramp}


def main(argv=None):
    from scripts.relive import upgrade  # noqa: PLC0415 — lớp nâng cấp dùng lại hàm của chính file này

    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--only", choices=tuple(VIDEOS))
    a = ap.parse_args(argv)
    for name, fn in VIDEOS.items():
        if a.only in (None, name):
            sb = upgrade(fn())
            p = os.path.join(ROOT, "projects", sb["slug"], "storyboard.json")
            os.makedirs(os.path.dirname(p), exist_ok=True)
            save_json(p, sb)
            print(p)


if __name__ == "__main__":
    main()
