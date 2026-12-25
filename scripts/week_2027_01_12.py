"""Kịch bản 7 video tuần 12/01 – 18/01/2027 (look minimal-studio, brief D-043: mỗi cảnh một câu, 9 cảnh).

  python scripts/week_2027_01_12.py [--only elevator|veins|rain|phone|golf|mile|treadmill]   # ghi projects/<slug>/storyboard.json
Số trên hình phải có trong `claims`; nguồn đã đọc ghi ở `sources`. Sau khi sinh lại phải chạy `scripts/fit_flight.py <slug>`.
"""

import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from scripts.sample_minimal_studio import during  # noqa: E402
from scripts.week_2026_12_29 import CHIP, track  # noqa: E402
from scripts.week_2027_01_05 import MORNING, PACE, WIPE, cut, film, on, scene  # noqa: E402
from vidlib.common import ROOT, save_json  # noqa: E402


def sec(words):
    """Số giây của một câu `words` từ (cùng công thức với `film`): để quãng đường và thời gian rơi khớp tốc độ thật."""
    return words / PACE + 0.15


def w(sid, word, v=None, ease=None, **k):
    """Mốc theo từ (D-047): đổi đúng lúc `word` được đọc trong cảnh `sid`; `offset` = giây lệch, `edge="end"` = lúc đọc xong."""
    return {"shot": sid, "word": word, **({} if v is None else {"v": v}), **({"ease": ease} if ease else {}), **k}


def eased(*keys):
    """Bộ đếm của cơ thể người: mọi đoạn vào và ra đều êm, không gối nào gập đều như máy."""
    return [{"ease": "smooth", **k} for k in track(*keys)]


def feel(*keys):
    """Cảm xúc của nhân vật theo lời: (cảnh, từ | u, tâm trạng, {act, arms, who}?)."""
    return [{"shot": k[0], "word" if isinstance(k[1], str) else "u": k[1], "mood": k[2], **(k[3] if len(k) > 3 else {})} for k in keys]


def chip(pid, a, b, where, of, index, offset, text, roll=None, **kw):
    """Nhãn hiện từ `a` tới `b`; `a` = (cảnh, từ) thì hiện đúng lúc đọc từ đó. `roll` = các mốc số chạy (chữ số trong `text`)."""
    late = isinstance(a[1], str)
    p = during(pid, "label_chip", (a[0], 0 if late else a[1], *b), **{"in": where}, of=of, index=index, anchor_offset=offset, text=text, side="up", **{**CHIP, **kw})
    if late:
        p["keys"][:2] = [w(*a, offset=-0.03, reveal=0, opacity=0, visible=True), w(*a, offset=0.2, reveal=1, opacity=1)]
    return {**p, "values": track(*roll)} if roll else p


def alive(sb, sounds=None, foley=(), **look):
    """Bật "có hồn" (D-048) cho cả phim: `look` = da, tóc, áo của nhân vật chính; `sounds` = nền tiếng riêng của một cảnh;
    `foley` = tiếng động rơi đúng từ đang đọc: (cảnh, từ | u, tên, {gain, pan, dur}?)."""
    take = sb["takes"]["T1"]
    take["soul"] = look or True
    for k, v in (sounds or {}).items():
        take["scenes"][k]["env"]["sound"] = v
    take["foley"] = [{"shot": q[0], "word" if isinstance(q[1], str) else "u": q[1], "name": q[2], **(q[3] if len(q) > 3 else {})} for q in foley]
    return sb


def untitled(sb, *sids):
    """Cảnh cận mà vật chính buộc phải tràn lên dải tiêu đề: bỏ tiêu đề chương ở cảnh đó."""
    for s in sb["shots"]:
        if s["id"] in sids:
            s["story_hud"] = False
    return sb


def elevator():
    drop, brake, stop = 3.3, 0.55, 0.55 / 1.6
    lift = {"id": "lift", "type": "elevator_car", "in": ["car", "shaft", "brake"], "at": [0, 0, 0], "tracks": {
        "ride": track(("C01", 0, 0), ("C01", 0.3, 1.2), ("C01", 1, 1.2), ("C08", 0, 0), ("C08", 0.18, 0.9), ("C08", 1, 0.9), ("C09", 0, -3.2), ("C09", 1, 0)),
        "fall": track(("C01", 0.3, 0), ("C01", 1, 0.7 * sec(8)), ("C02", 0, 0), ("C02", 0.96, drop), ("C02", 1, drop), ("C03", 0, 1.5), ("C03", 1, 1.5 + 0.1 * sec(8)), ("C04", 0, 1.9), ("C05", 1, 1.9 + 0.1 * (sec(8) + sec(7))), ("C06", 0, 2.6), ("C06", 1, 2.6 + 0.1 * sec(8)), ("C07", 0, 2.9), ("C07", 1, 3.0), ("C08", 0, 0), ("C08", 0.18, 0), ("C08", 0.42, brake), ("C08", 1, brake), ("C09", 0, 0)),
        "brake": track(("C08", 0.42, 0), ("C08", 0.72, stop), ("C08", 1, stop + 1.2), ("C09", 0, 0)),
        "lift": track(w("C03", "right", 0, edge="end"), ("C03", 1, 0.2), ("C04", 0, 0.06), ("C04", 1, 0.34), ("C05", 1, 0.5), ("C06", 0, 0.24), w("C06", "rail", 0, edge="end"), w("C07", "you'd", 0), ("C07", 1, 0.42), ("C08", 0, 0)),
        "loose": track(w("C04", "falling", 0), w("C04", "float", 1), ("C05", 1, 1), ("C06", 0, 0.7), ("C06", 0.4, 0), ("C07", 0.3, 0), ("C07", 0.8, 0.45), ("C08", 0, 0)),
        "hold": track(w("C06", "grab", 0), w("C06", "rail", 1), w("C07", "then", 1), w("C07", "you'd", 0), ("C08", 0.2, 0), ("C08", 0.34, 1), ("C08", 1, 1), ("C09", 0, 0)),
        "crouch": eased(w("C01", "falling", 0), w("C01", "elevator", 0.75), ("C02", 0, 0.5), w("C03", "say", 0.15), w("C03", "jump", 1), w("C03", "right", 1), w("C03", "before", 0), ("C04", 0, 0), w("C06", "time", 0), w("C06", "perfectly", 1, edge="end"), ("C07", 0, 1), w("C07", "then", 1), w("C07", "you'd", 0), w("C08", "brakes", 0), w("C08", "grab", 0.7, edge="end"), ("C08", 0.97, 0.05), ("C09", 0, 0)),
        "look": track(("C01", 0.22, 0), ("C01", 0.4, 1), ("C01", 0.7, 0.3), ("C02", 0, 0), ("C08", 0.18, 0), ("C08", 0.3, 0.8), ("C08", 0.6, 0), ("C09", 0, 0)),
    }, "react": feel(("C01", 0, "calm"), ("C01", "jump", "doubt"), ("C01", "falling", "surprise", {"act": "flinch"}), ("C02", 0, "surprise"), ("C02", "seventy-two", "strain"), ("C03", 0, "worry"), ("C03", "say", "doubt", {"act": "glance_r"}), ("C03", "jump", "focus"), ("C03", "crash", "strain"),
        ("C04", 0, "focus"), ("C04", "falling", "worry", {"act": "look_down"}), ("C04", "float", "surprise"), ("C05", "feet", "worry", {"act": "look_down"}), ("C06", "grab", "focus"), ("C06", "perfectly", "strain"), ("C07", "still", "worry"), ("C07", "sixty-five", "surprise", {"arms": "head"}),
        ("C08", 0, "worry"), ("C08", "brakes", "surprise", {"act": "flinch"}), ("C08", "grab", "relief"), ("C09", 0, "relief"), ("C09", "never", "joy", {"act": "shake"}))}  # fmt: skip
    e = on("lift")
    props = [
        lift,
        chip("v72", ("C02", "fifteen"), ("C02", 0.99), "shaft", "lift", "car", [0, 1.98, 0.2], "72 MPH", [("C02", 0, 0), ("C02", 0.96, 72)], hot_color="accent"),
        chip("m7", ("C07", "still"), ("C07", 0.99), "car", "lift", "car", [-0.3, 1.42, 0.8], "STILL 65 MPH", [w("C07", "hit", 72), w("C07", "sixty-five", 65)]),
    ]
    flight = [
        e("C01", 0, "man", dist=5.4, elev=3, azim=24, look_offset=[-0.05, 0.12, 0]),
        e("C01", 0.95, "man", dist=4.7, elev=5, azim=12, look_offset=[-0.05, 0.08, 0]),
        e("C02", 0, "car", dist=10.0, elev=-7, azim=30, look_offset=[0, 0.3, 0]),
        e("C02", 0.95, "car", dist=8.6, elev=-3, azim=18, look_offset=[0, 0.3, 0]),
        e("C03", 0, "car", dist=2.8, elev=2, azim=6, look_offset=[0.12, 0.3, 0], fit=0, subject_index="head"),
        e("C03", 0.78, "car", dist=2.4, elev=1, azim=12, look_offset=[0.12, 0.36, 0], fit=0, subject_index="head"),
        e("C04", 0, "man", dist=4.4, elev=6, azim=20, look_offset=[-0.08, 0.1, 0]),
        e("C04", 0.95, "man", dist=4.0, elev=2, azim=34, look_offset=[-0.08, 0.1, 0]),
        e("C05", 0.35, "feet", dist=2.5, elev=3, azim=26, look_offset=[0, 0.14, 0]),
        e("C05", 0.95, "feet", dist=2.2, elev=2, azim=16, look_offset=[0, 0.12, 0]),
        e("C06", 0, "man", dist=4.1, elev=5, azim=-20, look_offset=[0.1, 0.1, 0]),
        e("C06", 0.95, "man", dist=3.8, elev=5, azim=-10, look_offset=[0.1, 0.0, 0]),
        e("C07", 0.4, "man", dist=4.9, elev=2, azim=12, look_offset=[-0.05, 0.1, 0]),
        e("C07", 0.95, "man", dist=4.6, elev=2, azim=6, look_offset=[-0.05, 0.05, 0]),
        e("C08", 0, "car", dist=5.8, elev=4, azim=40),
        e("C08", 0.38, "shoe", dist=2.7, elev=9, azim=46, look_offset=[-0.12, 0.12, 0]),
        e("C08", 0.95, "shoe", dist=2.3, elev=8, azim=38, look_offset=[-0.1, 0.12, 0]),
        e("C09", 0, "head", dist=2.3, elev=2, azim=8, look_offset=[0, -0.04, 0], fit=0),
        e("C09", 0.34, "head", dist=2.2, elev=2, azim=12, look_offset=[0, -0.04, 0], fit=0),
    ]  # fmt: skip
    return alive(untitled(film(
        "what-if-you-jump-in-a-falling-elevator", "Can a last-second jump save you in a falling elevator",
        ["What If You Jump in a Falling Elevator?", "The Elevator Jump Trick Doesn't Work", "Why You'd Float in a Falling Elevator"],
        "The question everyone asks in an elevator, answered with real speeds and the brake nobody sees.",
        [
            ("hook", "hook", "What if you jump in a falling elevator?", 0, (), "jump"),
            ("setup", "setup", "Fall fifteen stories, and you're doing seventy-two miles an hour.", 0, ("CL1",), "seventy-two"),
            ("setup", "escalate", "So people say: jump right before the crash.", 0, ("CL2",), "jump"),
            ("escalate", "evidence", "But you're falling too, so you just float.", 0, ("CL3",), "float"),
            ("escalate", "rehook", "Your feet can barely find the floor.", 0, ("CL3",), "feet"),
            ("payoff", "mechanism", "So grab the rail, and time it perfectly.", 0, ("CL3",), "rail"),
            ("payoff", "answer", "Even then, you'd still hit at sixty-five.", 0, ("CL2",), "sixty-five"),
            ("twist", "takeaway", "But real elevators have backup brakes that grab the rails.", 0, ("CL4",), "brakes"),
            ("twist", "loop", "So you never need that jump.", 0, ("CL4",), "never"),
        ],
        props, flight,
        {"car": scene("atrium", "lift", 4.2, at=[0, 0, 0]), "shaft": scene("atrium", "lift", 5.0, at=[0, 0, 0]), "brake": scene("atrium", "lift", 4.2, at=[0, 0, 0])},
        cut(("C01", "car"), ("C02", "shaft"), ("C03", "car"), ("C06", "car"), ("C08", "brake"), ("C09", "car")),
        [("C01", "THE JUMP"), ("C02", "THE FALL"), ("C04", "YOU FLOAT"), ("C06", "PERFECT JUMP"), ("C08", "THE BRAKES")],
        [
            ("If I'm on an elevator that breaks loose and plummets down the shaft, can I avoid harm by jumping at the last second?", "West Texas A&M University (C. S. Baird)", 2012, "https://wtamu.edu/~cbaird/sq/2012/12/05/if-im-on-an-elevator-that-breaks-loose-and-plummets-down-the-shaft-can-i-avoid-harm-by-jumping-at-the-last-second/", "org"),
            ("If you're in a falling elevator, can you really save yourself by jumping?", "The Conversation (L. Barnes, Western Sydney University)", 2018, "https://theconversation.com/ive-always-wondered-if-youre-in-a-falling-elevator-can-you-really-save-yourself-by-jumping-99597", "org"),
        ],
        [
            ("After a free fall of 165 feet (about 15 stories) you are moving at about 72 miles per hour.", "S1", 72, "mph"),
            ("Even a perfectly timed jump takes off only about 7 mph, so after a 165-foot fall you still hit at about 65 mph.", "S1", 65, "mph"),
            ("In free fall you and the elevator drop together, so you float and need a handrail to keep contact with the floor.", "S2"),
            ("Elevators have multiple cables and backup brakes that engage automatically, so a car would drop only a few feet.", "S1"),
        ],
        ("Jump at the last second and you land softly.", "C07", ["sixty-five"],
         [("C02", "What if you jump", "Fall 15 stories and you hit 72 mph"), ("C04", "People say jump right before the crash", "You're falling too, so you float"), ("C06", "Your feet can barely find the floor", "Grab the rail and time it")],
         ("C08", "Trust the backup brakes: they grab the rails automatically.", "S1")),
        [
            ("before_disaster", "FALLING ELEVATOR?", "C04", 0.75, "surprise", "A person floating inside a falling glass elevator.", {"zoom": 1.0}),
            ("before_disaster", "DON'T JUMP", "C03", 0.9, "curiosity", "The famous last-second jump."),
            ("big_number", "MPH", "C02", 0.7, "surprise", "How fast the car is going.", {"number": "72"}),
        ],
        ("jump in a falling elevator",
         "What if you jump in a falling elevator? After a 15-story fall you'd be moving at about 72 miles an hour, and a perfect jump takes off only about seven. You'd be floating anyway, because you fall as fast as the floor does. The good news: real elevators have several cables and backup brakes that grab the rails on their own.",
         "Baird (2012), West Texas A&M University; Barnes (2018), The Conversation.",
         ["what if you jump in a falling elevator", "falling elevator", "elevator free fall", "elevator brakes", "free fall physics", "everyday physics", "physics explained"],
         "Be honest: have you ever jumped just as an elevator started moving?",
         "The last-second jump has a problem: you're already floating.", ["physics", "elevator", "whatif", "learnontiktok"], "Did you ever jump in one?", ["Physics", "Science", "Elevator"]),
        universe="E", series="everyday-physics", narrative="myth_fact", lead="elevator_car", angles=("search", "contrast", "curiosity"),
    ), "C05", "C08"), sounds={"car": "lift_car", "shaft": "lift_shaft", "brake": "lift_car"}, foley=[
        ("C01", 0, "ding", {"gain": -6}),
        ("C01", "falling", "snap", {"gain": 0}),
        ("C01", "falling", "rush", {"gain": -5, "dur": 1.6}),
        ("C02", 0, "rush", {"gain": -2, "dur": 3.8}),
        ("C03", "jump", "clothes", {"gain": -4}),
        ("C03", "jump", "gasp", {"gain": -6}),
        ("C04", "float", "rush", {"gain": -9, "dur": 2.0}),
        ("C05", "feet", "clothes", {"gain": -6}),
        ("C06", "grab", "clank", {"gain": -10}),
        ("C06", "time", "breath_in", {"gain": -7}),
        ("C07", "still", "heart", {"gain": -1}),
        ("C07", "hit", "heart", {"gain": 0}),
        ("C07", "sixty-five", "heart", {"gain": 1}),
        ("C08", "brakes", "brake", {"gain": 1, "dur": 1.0}),
        ("C08", "grab", "snap", {"gain": -3}),
        ("C09", "never", "breath_out", {"gain": -5}),
    ], skin="#DDA684", hair="#3A2418", shirt="#D39A3C")  # fmt: skip


def veins():
    gym = {"id": "lifter", "type": "gym_lift", "in": "gym", "at": [0, 0, 0], "tracks": {
        "rep": track(("C01", 0, 0), ("C01", 1, 1.25), ("C08", 0, 0.1), ("C08", 1, 1.6), ("C09", 0, -1.0), ("C09", 1, 0)),
        "load": track(("C01", 0, 2)), "veins": track(w("C01", "veins", 0.35), w("C01", "out", 1, "smooth", edge="end"), ("C08", 0, 0.6), ("C08", 0.25, 0.6), ("C08", 0.75, 1, "smooth"), ("C09", 0.3, 1), ("C09", 1, 0.35, "smooth")),
    }, "react": feel(("C01", 0, "strain"), ("C01", "pop", "surprise", {"act": "look_down"}), ("C08", 0, "strain"), ("C08", "set", "tired"), ("C08", "normal", "relief", {"act": "nod"}), ("C09", "didn't", "doubt", {"act": "shake"}), ("C09", "pushed", "joy"))}  # fmt: skip
    arm = {"id": "arm", "type": "arm_vein", "in": "lab", "skin": "#B9784F", "at": [0, 0, 0], "tracks": {
        "press": track(w("C02", "push", 0), w("C02", "hundred", 1, edge="end"), ("C05", 0, 0.85), ("C07", 1, 0.6)),
        "leak": track(w("C03", "squeezes", 0), w("C03", "out", 1, "smooth"), ("C04", 1, 1), ("C06", 0.5, 0.6)),
        "swell": track(w("C04", "soaks", 0), w("C04", "swells", 0.5, "smooth", edge="end"), w("C07", "swollen", 0.5), w("C07", "shoves", 0.62), w("C07", "up", 1, "smooth", edge="end")),
        "vein": track(w("C05", "veins", 0.2), w("C05", "aren't", 1, "smooth")), "dial": track(("C02", 0, 1), ("C02", 1, 1), ("C03", 0, 0)),
    }}  # fmt: skip
    a, g = on("arm"), on("lifter")
    props = [
        gym, arm,
        chip("p400", ("C02", "push"), ("C02", 0.99), "lab", "arm", "gauge", [-0.42, 0.34, 0], "400 MMHG", [w("C02", "push", 120), w("C02", "hundred", 400, edge="end")], hot_color="danger"),
        chip("ooze", ("C03", "fluid"), ("C03", 0.99), "lab", "arm", "vein", [0, 0.3, 0], "FLUID LEAKS OUT"),
        chip("ves", ("C06", "between"), ("C06", 0.99), "lab", "arm", "vein", [0, 0.26, 0], "VEIN"),
    ]  # fmt: skip
    flight = [
        g("C01", 0, "lifter", dist=4.6, elev=4, azim=24, look_offset=[0, 0.18, 0]),
        g("C01", 0.95, "arm", dist=2.7, elev=3, azim=30, look_offset=[-0.1, -0.02, 0]),
        a("C02", 0, "arm", dist=5.0, elev=10, azim=-26, look_offset=[0.12, 0.28, 0]),
        a("C02", 0.95, "arm", dist=4.1, elev=7, azim=-12, look_offset=[0.14, 0.32, 0]),
        a("C03", 0, "muscle", dist=2.4, elev=4, azim=-6, look_offset=[0.05, 0.12, 0]),
        a("C03", 0.95, "muscle", dist=2.0, elev=4, azim=4, look_offset=[0.05, 0.16, 0]),
        a("C04", 0.4, "arm", dist=3.5, elev=16, azim=26, look_offset=[0, 0.05, 0]),
        a("C04", 0.95, "arm", dist=3.3, elev=18, azim=34, look_offset=[0, 0.05, 0]),
        a("C05", 0.35, "skin", dist=3.0, elev=38, azim=28, look_offset=[0, -0.1, 0]),
        a("C05", 0.95, "skin", dist=2.7, elev=42, azim=16, look_offset=[0, -0.1, 0]),
        a("C06", 0.35, "vein", dist=2.0, elev=10, azim=8, look_offset=[0, -0.14, 0]),
        a("C06", 0.95, "vein", dist=1.8, elev=10, azim=-2, look_offset=[0, -0.12, 0]),
        a("C07", 0.3, "vein", dist=2.7, elev=22, azim=-24, look_offset=[0, -0.2, 0]),
        a("C07", 0.95, "vein", dist=2.4, elev=26, azim=-34, look_offset=[0, -0.18, 0]),
        g("C08", 0, "lifter", dist=2.2, elev=2, azim=-14, look_offset=[0, 0.62, 0], fit=0),
        g("C08", 0.4, "lifter", dist=2.1, elev=3, azim=-10, look_offset=[0, 0.62, 0], fit=0),
        g("C08", 0.95, "arm", dist=2.5, elev=6, azim=-22, look_offset=[0, -0.05, 0]),
        g("C09", 0, "lifter", dist=5.0, elev=5, azim=40, look_offset=[0, 0.18, 0]),
    ]  # fmt: skip
    return alive(film(
        "why-your-veins-pop-out-when-you-work-out", "Why arm veins bulge during a hard set",
        ["Why Do Your Veins Pop Out When You Work Out?", "Your Veins Don't Grow When You Lift", "What Really Pushes Your Veins Out"],
        "A thing every lifter sees in the mirror, with a cause most people get backwards.",
        [
            ("hook", "hook", "Why do veins pop out when you lift?", 0, (), "veins"),
            ("setup", "setup", "One heavy lift can push blood pressure past four hundred.", 0, ("CL1",), "four hundred"),
            ("setup", "escalate", "That squeezes fluid out of your tiniest blood vessels.", 0, ("CL2",), "fluid"),
            ("escalate", "evidence", "The muscle soaks it up and swells.", 0, ("CL2",), "swells"),
            ("escalate", "rehook", "But the veins themselves aren't growing.", 0, ("CL3",), "aren't"),
            ("payoff", "mechanism", "They lie between the muscle and your skin.", 0, ("CL3",), "between"),
            ("payoff", "answer", "So the swollen muscle shoves them up against your skin.", 0, ("CL3",), "shoves"),
            ("twist", "takeaway", "After a hard set, that's completely normal.", 0, ("CL4",), "normal"),
            ("twist", "loop", "Your veins didn't pop, the muscle pushed.", 0, ("CL3",), "pushed"),
        ],
        props, flight,
        {"gym": scene("gym", "lifter", 3.6), "lab": scene("sportlab", "arm", at=[0, 0, 0])},
        cut(("C01", "gym"), ("C02", "lab"), ("C03", "lab"), ("C08", "gym", WIPE, -1)),
        [("C01", "THE PUMP"), ("C02", "THE PRESSURE"), ("C04", "THE SWELL"), ("C05", "THE VEINS"), ("C07", "THE PUSH"), ("C08", "NORMAL")],
        [
            ("Why do veins pop out when exercising, and is that good or bad?", "Scientific American (M. A. W. Andrews)", 2006, "https://www.scientificamerican.com/article/why-do-veins-pop-out-when/", "org"),
            ("Why do veins pop out while lifting weights?", "Healthline", 2019, "https://www.healthline.com/health/fitness-exercise/lifting-veins-pop", "org"),
        ],
        [
            ("Systolic blood pressure can exceed 400 mmHg during heavy weight lifting, against about 120 at rest.", "S1", 400, "mmHg"),
            ("Higher pressure forces plasma fluid out of the capillaries into the muscle, which swells and hardens.", "S1"),
            ("The swollen muscle pushes the veins near the skin toward the surface, where they flatten and seem to bulge.", "S1"),
            ("Bulging veins during a workout are a normal response, neither good nor bad.", "S1"),
        ],
        ("Your veins get bigger from more blood.", "C07", ["shoves", "swollen"],
         [("C02", "Why do your veins pop out", "Blood pressure passes 400"), ("C04", "Fluid squeezes out of tiny vessels", "The muscle soaks it up and swells"), ("C06", "The veins aren't growing", "They lie between muscle and skin")],
         ("C08", "Bulging veins after a hard set are a normal response.", "S1")),
        [
            ("before_disaster", "VEINS POP OUT?", "C01", 0.9, "recognition", "A lifter's forearm with raised veins.", {"zoom": 1.0}),
            ("before_disaster", "NOT GROWING", "C07", 0.8, "surprise", "Veins pushed up under the skin."),
            ("big_number", "MMHG", "C02", 0.8, "surprise", "The pressure in one heavy lift.", {"number": "400"}),
        ],
        ("veins pop out when you work out",
         "Why do your veins pop out when you work out? A heavy lift can push blood pressure past 400, and that squeezes fluid out of your smallest vessels and into the muscle. The muscle swells and pushes the veins up against your skin. The veins aren't growing. If a vein stays swollen, hurts or feels hot, ask a doctor.",
         "Andrews (2006), Scientific American; Healthline (2019).",
         ["why do veins pop out when you work out", "veins when lifting", "muscle pump", "vascularity", "arm veins", "gym science", "body science"],
         "Where do yours show up first: forearms, biceps or hands?",
         "Your veins aren't growing. Something is pushing them.", ["gymtok", "musclepump", "veins", "learnontiktok"], "Forearms, biceps or hands?", ["Gym", "Fitness", "Science"]),
        universe="A", series="body-myths", narrative="mystery", lead="gym_lift", angles=("search", "contrast", "curiosity"),
    ), sounds={"lab": "body"}, foley=[
        ("C01", "veins", "breath_out", {"gain": -5}),
        ("C01", "lift", "clank", {"gain": -7}),
        ("C02", "lift", "heart", {"gain": -1}),
        ("C02", "blood", "heart", {"gain": 0}),
        ("C02", "past", "heart", {"gain": 1}),
        ("C02", "hundred", "heart", {"gain": 2}),
        ("C03", "squeezes", "squeeze", {"gain": -3, "dur": 1.2}),
        ("C04", "soaks", "squeeze", {"gain": -5, "dur": 1.0}),
        ("C05", "veins", "heart", {"gain": -3}),
        ("C07", "shoves", "squeeze", {"gain": -1, "dur": 0.8}),
        ("C08", "hard", "clank", {"gain": -5}),
        ("C08", "completely", "breath_out", {"gain": -4}),
        ("C09", "pushed", "heart", {"gain": 0}),
    ], skin="#B9784F", hair="#1C1512", shirt="#B8432F")  # fmt: skip


def rain():
    v, walk = 2.36, 1.25
    man = {"id": "man", "type": "rain_lane", "in": "street", "run": True, "at": [0, 0, 0], "tracks": {
        "x": track(("C01", 0, -2.0), ("C01", 1, -2.0 + v * sec(7)), ("C08", 0, -7.0), ("C08", 1, -7.0 + v * sec(9)), ("C09", 0, -2.0 - v * sec(6)), ("C09", 1, -2.0)),
        "rain": track(("C01", 0, 0), ("C09", 1, 32)), "wet": track(("C01", 0.25, 0.3), ("C01", 0.75, 0.5), ("C08", 0, 0.5), ("C08", 0.3, 0.55), ("C08", 0.75, 0.75), ("C09", 0, 0.15), ("C09", 1, 0.3)),
    }, "react": feel(("C01", 0, "cold"), ("C01", "run", "strain"), ("C01", "rain", "worry", {"act": "look_up"}), ("C08", 0, "surprise", {"act": "look_up"}), ("C08", "umbrella", "worry"), ("C08", "run", "focus"), ("C08", "beats", "joy"), ("C09", "wet", "tired"), ("C09", "just", "joy"))}  # fmt: skip
    lane = {"rig": True, "from": -5, "to": 5, "cut": -0.3, "n": 900, "suit": "#a9adb6"}
    wet_rain = track(("C02", 0, 0), ("C05", 0, sec(11) + sec(6) + sec(8)), ("C05", 0.3, sec(11) + sec(6) + sec(8) + 0.3 * sec(5)), ("C06", 1, sec(11) + sec(6) + sec(8) + 0.3 * sec(5)), ("C07", 1, sec(11) + sec(6) + sec(8) + 0.3 * sec(5) + sec(11)))
    c5 = -0.3 - 0.3 * walk * sec(5)
    walker = {"id": "walker", "type": "rain_lane", "in": "lab", "at": [0, 0, -0.62], **lane, "tracks": {
        "x": track(("C02", 0, -4.7), ("C02", 1, -4.7 + walk * sec(11)), ("C03", 0, -2.4), ("C04", 1, -2.4 + walk * (sec(6) + sec(8))), ("C05", 0, c5), ("C06", 1, c5 + walk * (sec(5) + sec(9))), ("C07", 0, -3.4), ("C07", 1, -3.4 + walk * sec(11))),
        "rain": wet_rain, "wet": track(("C02", 0, 0), ("C02", 1, 0.75), ("C07", 1, 1)),
        "top": track(w("C03", "hits", 0), w("C03", "you", 1), w("C05", "your", 1), w("C05", "front", 0), w("C07", "saves", 0), w("C07", "head", 1)),
        "front": track(w("C03", "two", 0), w("C03", "ways", 1), ("C04", 0, 1), ("C04", 0.12, 0), w("C05", "front", 0), w("C05", "works", 1), ("C07", 0, 0), w("C07", "save", 0), w("C07", "front", 1), w("C07", "but", 1), w("C07", "saves", 0)),
    }, "react": feel(("C02", 0, "calm"), ("C02", "runner", "doubt", {"act": "glance_l"}), ("C02", "forty", "tired"), ("C03", "rain", "cold", {"act": "look_up"}), ("C03", "two", "doubt"), ("C04", 0, "worry"), ("C04", "catch", "cold", {"act": "flinch"}), ("C04", "every", "tired"),
        ("C05", "front", "surprise", {"act": "look_down"}), ("C05", "differently", "doubt"), ("C07", "can't", "worry"), ("C07", "front", "cold", {"act": "look_down"}), ("C07", "head", "surprise", {"act": "look_up"}))}  # fmt: skip
    runner = {"id": "runner", "type": "rain_lane", "in": "lab", "run": True, "at": [0, 0, 0.62], **lane, "n": 560, "cut": -5, "suit": "#6f86b8", "tracks": {
        "x": track(("C02", 0, -5.2), ("C02", 1, -5.2 + v * sec(11)), ("C03", 0, -14), ("C05", 1, -14), ("C06", 0, -3.2), ("C06", 1, -3.2 + 0.55 * v * sec(9)), ("C07", 0, -4.4), ("C07", 1, -4.4 + v * sec(11))),
        "rain": wet_rain, "wet": track(("C02", 0, 0), ("C02", 1, 0.4), ("C07", 1, 0.5)),
        "front": track(("C05", 1, 0), ("C06", 0, 0), w("C06", "sweeps", 1), ("C06", 1, 1), ("C07", 0, 0), w("C07", "save", 0), w("C07", "front", 1), w("C07", "but", 1), w("C07", "saves", 0)), "top": track(w("C07", "saves", 0), w("C07", "head", 1)),
    }, "react": feel(("C02", 0, "focus"), ("C02", "soaked", "strain"), ("C02", "less", "joy"), ("C06", 0, "focus"), ("C06", "same", "worry"), ("C06", "any", "strain"), ("C07", "front", "worry", {"act": "look_down"}), ("C07", "head", "joy", {"act": "nod"}))}  # fmt: skip
    m, k, r = on("man"), on("walker"), on("runner")
    props = [
        man, walker, runner,
        chip("less", ("C02", "soaked"), ("C02", 0.99), "lab", "runner", "head", [0, 0.4, 0], "40% LESS WATER", [w("C02", "soaked", 0), w("C02", "forty", 40, edge="end")]),
        chip("top", ("C04", "every"), ("C04", 0.99), "lab", "walker", "head", [0, 0.44, 0], "TIME MATTERS"),
        chip("front", ("C06", "same"), ("C06", 0.99), "lab", "runner", "head", [0, 0.56, 0], "SAME DROPS"),
    ]  # fmt: skip
    flight = [
        m("C01", 0, "man", dist=5.8, elev=6, azim=38, look_offset=[0.1, 0.05, 0]),
        m("C01", 0.95, "man", dist=4.6, elev=4, azim=22, look_offset=[0.1, 0.1, 0]),
        r("C02", 0, "man", dist=6.6, elev=9, azim=52, look_offset=[-0.3, 0.2, 0]),
        r("C02", 0.95, "man", dist=5.8, elev=8, azim=34, look_offset=[-0.3, 0.25, 0]),
        k("C03", 0, "man", dist=4.8, elev=10, azim=58, look_offset=[0.1, 0.2, 0]),
        k("C03", 0.95, "man", dist=4.2, elev=9, azim=66, look_offset=[0.12, 0.2, 0]),
        k("C04", 0.45, "head", dist=3.0, elev=10, azim=40, look_offset=[0, -0.1, 0], fit=0),
        k("C04", 0.95, "head", dist=2.7, elev=14, azim=26, look_offset=[0, -0.06, 0], fit=0),
        k("C05", 0, "front", dist=4.8, elev=6, azim=26, look_offset=[0.1, -0.1, 0]),
        k("C05", 0.95, "front", dist=4.6, elev=4, azim=8, look_offset=[0.1, -0.1, 0]),
        r("C06", 0, "man", dist=3.7, elev=5, azim=14, look_offset=[0.1, 0.12, 0]),
        r("C06", 0.95, "man", dist=4.3, elev=5, azim=6, look_offset=[-0.1, 0.12, 0]),
        k("C07", 0, "man", dist=5.0, elev=12, azim=30, look_offset=[0.1, 0.25, 0]),
        k("C07", 0.95, "head", dist=3.4, elev=16, azim=16, look_offset=[0, -0.12, 0]),
        m("C08", 0, "head", dist=2.3, elev=2, azim=58, look_offset=[0.05, -0.08, 0], fit=0),
        m("C08", 0.35, "head", dist=2.5, elev=3, azim=50, look_offset=[0.05, -0.1, 0], fit=0),
        m("C08", 0.95, "man", dist=5.0, elev=6, azim=26, look_offset=[0.1, 0.1, 0]),
        m("C09", 0, "man", dist=6.6, elev=8, azim=56, look_offset=[0.1, 0.05, 0]),
    ]  # fmt: skip
    return alive(film(
        "why-you-should-run-in-the-rain", "Does running in the rain keep you drier than walking",
        ["Why You Should Run in the Rain, Not Walk", "Walk or Run in the Rain? Two Scientists Tried It", "Rain Gets You Wet in Two Ways"],
        "An argument everyone has had on a wet street, settled by two weathermen in sweatsuits.",
        [
            ("hook", "hook", "Why should you run in the rain?", 0, (), "rain"),
            ("setup", "setup", "Two scientists tried it once: the runner soaked up forty percent less.", 0, ("CL1",), "forty percent"),
            ("setup", "escalate", "Because rain hits you two ways.", 0, ("CL2",), "two ways"),
            ("escalate", "evidence", "Your head and shoulders catch drops every second.", 0, ("CL2",), "second"),
            ("escalate", "rehook", "But your front works differently.", 0, ("CL3",), "front"),
            ("payoff", "mechanism", "It sweeps up the same drops at any speed.", 0, ("CL3",), "same drops"),
            ("payoff", "answer", "So running can't save your front, but it saves your head.", 0, ("CL2", "CL3"), "head"),
            ("twist", "takeaway", "Caught without an umbrella, a run beats a walk.", 0, ("CL1",), "run"),
            ("twist", "loop", "You still get wet, just less.", 0, ("CL1",), "less"),
        ],
        props, flight,
        {"street": scene("street_rain", "man", 4.6, at=[0, 0, 0]), "lab": scene("tunnel", "walker", 6.0, at=[-2.4, 0, 0], horn=False)},
        cut(("C01", "street"), ("C02", "lab"), ("C03", "lab"), ("C05", "lab"), ("C06", "lab"), ("C07", "lab"), ("C08", "street", WIPE, 1)),
        [("C01", "RUN OR WALK?"), ("C02", "THE TEST"), ("C03", "TWO WAYS"), ("C04", "FROM ABOVE"), ("C05", "FROM THE FRONT"), ("C07", "THE ANSWER"), ("C08", "JUST RUN")],
        [
            ("Stand still or run? Which one will leave you better off in the rain? (reports the Peterson and Wallis experiment)", "ScienceABC (A. Kulkarni)", 2020, "https://www.scienceabc.com/eyeopeners/stand-still-or-run-in-rain.html", "org"),
            ("Mystery of the rain: run or walk? (reports F. Bocci, European Journal of Physics)", "NBC News / Life's Little Mysteries (N. Wolchover)", 2012, "https://www.nbcnews.com/id/wbna48289836", "org"),
        ],
        [
            ("Over about 100 meters in heavy rain, the walker's sweatsuit absorbed about 7.5 ounces of water and the runner's about 4.5, roughly 40 percent less.", "S1", 40, "%"),
            ("The water that lands on your head and shoulders depends on how long you are in the rain, so moving faster cuts it.", "S1"),
            ("The water that hits your front depends on the distance, not on your speed.", "S1"),
        ],
        ("Running makes you hit more drops, so walking is just as good.", "C07", ["saves"],
         [("C02", "Why should you run in the rain", "The runner soaked up 40 percent less"), ("C04", "Rain hits you two ways", "Your head catches drops every second"), ("C06", "Your front works differently", "It sweeps the same drops at any speed")],
         ("C08", "Caught without an umbrella, a run beats a walk.", "S1")),
        [
            ("before_disaster", "RUN IN RAIN?", "C01", 0.6, "recognition", "A person sprinting past umbrellas in the rain.", {"zoom": 1.0}),
            ("before_disaster", "FROZEN RAIN", "C06", 0.5, "curiosity", "A runner carving a tunnel through hanging drops."),
            ("big_number", "LESS WET", "C02", 0.7, "surprise", "The result of the sweatsuit test.", {"number": "40%"}),
        ],
        ("running in the rain",
         "Why should you run in the rain? Two climate scientists put on cotton sweatsuits and covered about 100 meters in a downpour. The runner's suit took in about 40 percent less water. Rain on your head depends on time, so a run cuts it. Rain on your front depends on distance, so nothing cuts it. It was one test by two people, but the physics points the same way unless a strong wind is at your back.",
         "Peterson & Wallis rain test, reported by ScienceABC (2020); NBC News (2012) on Bocci, Eur. J. Phys.",
         ["run or walk in the rain", "running in the rain", "do you get wetter running in the rain", "rain physics", "everyday physics", "physics explained", "weather science"],
         "Team run or team walk: which one are you when it pours?",
         "Two scientists got soaked so you don't have to.", ["physics", "rain", "running", "learnontiktok"], "Run or walk?", ["Physics", "Rain", "Science"]),
        universe="E", series="everyday-physics", narrative="versus", lead="rain_lane", angles=("search", "curiosity", "contrast"),
    ), sounds={"lab": "rain_rig"}, foley=[
        ("C01", "rain", "shiver", {"gain": -7}),
        ("C02", "runner", "whoosh", {"gain": -7}),
        ("C04", "catch", "drip", {"gain": -3}),
        ("C04", "drops", "drip", {"gain": -3, "pan": 0.4}),
        ("C04", "every", "drip", {"gain": -3, "pan": -0.4}),
        ("C05", "front", "clothes", {"gain": -6}),
        ("C06", "sweeps", "whoosh", {"gain": -5, "dur": 0.8}),
        ("C08", 0, "gasp", {"gain": -5}),
        ("C08", "run", "whoosh", {"gain": -5}),
        ("C09", "just", "breath_out", {"gain": -7}),
    ], skin="#D9A27E", hair="#17120F", shirt="#E3AC2C", shorts="#2C3A52")  # fmt: skip


def phone():
    walk = 1.15
    man = {"id": "man", "type": "snow_phone", "in": "street", "coat": "#2F6484", "at": [0, 0, 0], "tracks": {
        "x": track(("C01", 0, 0), ("C01", 1, walk * sec(8)), ("C08", 0, -3.0), ("C08", 1, -3.0 + walk * sec(9)), ("C09", 0, -walk * sec(5)), ("C09", 1, 0)),
        "on": track(w("C01", "shut", 1, offset=0.05), w("C01", "shut", 0, offset=0.3), ("C08", 0, 0), ("C09", 0, 0), w("C09", "dead", 0), w("C09", "dead", 1, offset=0.07), ("C09", 1, 1)),
        "tap": track(("C01", 0, 1), ("C08", 0, 0), w("C09", "dead", 0), w("C09", "just", 1), ("C09", 1, 1)),
        "pocket": track(w("C08", "in", 0), w("C08", "pocket", 1, edge="end"), ("C08", 1, 1), ("C09", 0, 0)),
    }, "react": feel(("C01", 0, "calm"), ("C01", "shut", "surprise", {"act": "flinch"}), ("C01", "cold", "cold"), ("C08", 0, "cold"), ("C08", "pocket", "focus"), ("C08", "comes", "relief", {"act": "look_down"}), ("C08", "back", "joy"), ("C09", 0, "worry"), ("C09", "dead", "surprise"), ("C09", "just", "joy", {"act": "nod"}))}  # fmt: skip
    cell = {"id": "cell", "type": "battery_cell", "in": "chip", "at": [0, 0, 0], "tracks": {
        "cold": track(("C02", 0, 0.05), w("C02", "degrees", 0.85, edge="end"), ("C03", 1, 0.85), ("C04", 0, 0), ("C04", 1, 0), w("C05", "cold", 0), w("C05", "thick", 0.9, edge="end"), w("C06", "crawl", 1)),
        "use": track(("C02", 0, 1), w("C02", "off", 1), w("C02", "off", 0.12, offset=0.15), ("C03", 1, 0.12), ("C04", 0, 1), w("C07", "shuts", 1), w("C07", "off", 0.1)),
        "on": track(w("C02", "off", 1), w("C02", "off", 0, offset=0.25), ("C03", 1, 0), ("C04", 0, 1), w("C06", "battery", 1), w("C06", "power", 0.5), w("C07", "burst", 0.5), w("C07", "burst", 1, offset=0.25), w("C07", "shuts", 1), w("C07", "off", 0)),
    }}  # fmt: skip
    m, c = on("man"), on("cell")
    props = [
        man, cell,
        chip("f32", ("C02", 0.02), ("C02", 0.99), "chip", "cell", "phone", [0, -0.47, 0.1], "32\u00b0F", [("C02", 0, 60), w("C02", "degrees", 32, edge="end")], hot_color="#9FB4FF", size=0.047),
        chip("full", ("C03", "still"), ("C03", 0.99), "chip", "cell", "left", [0, 0.72, 0.3], "STILL CHARGED"),
        chip("ion", ("C04", "charged"), ("C04", 0.99), "chip", "cell", "ions", [0, 0.72, 0.3], "CHARGED PARTICLES"),
        chip("slow", ("C06", "crawl"), ("C06", 0.99), "chip", "cell", "phone", [0, -0.47, 0.1], "THEY CRAWL"),
    ]  # fmt: skip
    flight = [
        m("C01", 0, "man", dist=5.0, elev=5, azim=34, look_offset=[0.08, 0.1, 0]),
        m("C01", 0.95, "phone", dist=2.5, elev=16, azim=58, look_offset=[-0.12, 0.14, 0]),
        c("C02", 0, "cell", dist=6.0, elev=8, azim=-24, look_offset=[0, 0.05, 0]),
        c("C02", 0.95, "cell", dist=5.0, elev=5, azim=-10, look_offset=[0, 0.1, 0]),
        c("C03", 0.3, "left", dist=3.7, elev=6, azim=-32, look_offset=[0.2, 0.13, 0]),
        c("C03", 0.95, "left", dist=2.9, elev=6, azim=-24, look_offset=[0.22, 0.22, 0]),
        c("C04", 0, "ions", dist=3.9, elev=5, azim=16, look_offset=[0, 0.15, 0]),
        c("C04", 0.95, "ions", dist=3.4, elev=5, azim=6, look_offset=[0, 0.15, 0]),
        c("C05", 0.4, "ions", dist=2.6, elev=8, azim=26, look_offset=[0.05, 0, 0]),
        c("C05", 0.95, "ions", dist=2.4, elev=8, azim=20, look_offset=[0.05, 0, 0]),
        c("C06", 0, "cell", dist=5.2, elev=6, azim=22, look_offset=[0, 0.08, 0]),
        c("C06", 0.95, "cell", dist=4.8, elev=5, azim=12, look_offset=[0, 0.08, 0]),
        c("C07", 0.35, "phone", dist=4.0, elev=2, azim=2, look_offset=[0, -0.35, 0]),
        c("C07", 0.95, "phone", dist=3.2, elev=2, azim=-8, look_offset=[0, -0.25, 0]),
        m("C08", 0, "man", dist=4.6, elev=5, azim=-22, look_offset=[0.05, 0.1, 0]),
        m("C08", 0.95, "chest", dist=3.2, elev=4, azim=-8, look_offset=[0, 0.02, 0]),
        m("C09", 0, "head", dist=2.1, elev=3, azim=52, look_offset=[0.06, -0.14, 0], fit=0),
        m("C09", 0.4, "head", dist=2.2, elev=4, azim=48, look_offset=[0.06, -0.14, 0], fit=0),
    ]  # fmt: skip
    return alive(untitled(film(
        "why-your-phone-dies-in-the-cold", "Why a phone with charge left shuts off outside in winter",
        ["Why Does Your Phone Shut Off in the Cold?", "Your Dead Phone Isn't Empty. It's Cold.", "What Cold Does Inside a Phone Battery"],
        "January is when it happens, and warming the phone in a pocket really does bring it back.",
        [
            ("hook", "hook", "Why does your phone shut off in the cold?", 0, (), "shut off"),
            ("setup", "setup", "Below thirty-two degrees, your phone may just switch off.", 0, ("CL1",), "thirty-two"),
            ("setup", "escalate", "But the charge is still in there.", 0, ("CL2",), "still"),
            ("escalate", "evidence", "Inside, tiny charged particles swim through a liquid.", 0, ("CL3",), "swim"),
            ("escalate", "rehook", "And cold makes that liquid thick.", 0, ("CL3",), "thick"),
            ("payoff", "mechanism", "So they crawl, and the battery can't deliver enough power.", 0, ("CL3", "CL4"), "crawl"),
            ("payoff", "answer", "When your phone needs a burst, it just shuts off.", 0, ("CL4",), "shuts off"),
            ("twist", "takeaway", "Warm it in your pocket, and it comes back.", 0, ("CL2",), "pocket"),
            ("twist", "loop", "It wasn't dead, just cold.", 0, ("CL2",), "cold"),
        ],
        props, flight,
        {"street": scene("street_snow", "man", 4.2, at=[0, 0, 0]), "chip": scene("circuit", "cell", at=[0, 0, 0])},
        cut(("C01", "street"), ("C02", "chip"), ("C04", "chip"), ("C06", "chip"), ("C08", "street", WIPE, 1)),
        [("C01", "DEAD PHONE?"), ("C02", "TOO COLD"), ("C04", "THE SWIM"), ("C05", "THICK LIQUID"), ("C07", "NO POWER"), ("C08", "WARM IT UP")],
        [
            ("If your iPhone or iPad gets too hot or too cold", "Apple Support", 2026, "https://support.apple.com/en-us/118431", "org"),
            ("iPhone battery and performance", "Apple Support", 2026, "https://support.apple.com/en-us/101575", "org"),
            ("New electrolyte can help EV batteries withstand the cold", "IEEE Spectrum (P. Patel)", 2023, "https://spectrum.ieee.org/electric-vehicle-range", "org"),
        ],
        [
            ("Apple's lower limit for using an iPhone is 32 degrees Fahrenheit (0 Celsius); below that the device might turn off.", "S1", 32, "°F"),
            ("The loss of battery life in the cold is temporary and returns to normal once the battery warms up.", "S1"),
            ("Freezing temperatures thicken the liquid electrolyte in a lithium-ion battery, so the ions move slower.", "S3"),
            ("In the cold a battery's resistance rises and it might not supply the peak power, which can cause an unexpected shutdown.", "S2"),
        ],
        ("The battery ran out.", "C07", ["burst"],
         [("C02", "Why does your phone shut off in the cold", "Below 32 degrees it may switch off"), ("C04", "The charge is still in there", "Charged particles swim through a liquid"), ("C06", "Cold makes the liquid thick", "They crawl, and power drops")],
         ("C08", "Warm the phone in a pocket and its battery recovers.", "S1")),
        [
            ("before_disaster", "PHONE SHUTS OFF?", "C01", 0.5, "recognition", "A bundled-up walker staring at a phone in the snow.", {"zoom": 1.0}),
            ("before_disaster", "NOT EMPTY", "C06", 0.6, "surprise", "Particles crawling through a frosted battery."),
            ("big_number", "PHONE LIMIT", "C02", 0.7, "curiosity", "Where a phone's comfort zone ends.", {"number": "32\u00b0F"}),
        ],
        ("phone shut off in the cold",
         "Why does your phone shut off in the cold? A phone that dies outside in winter usually still has charge. Freezing air thickens the liquid inside the battery, the charged particles crawl, and the battery can't deliver a burst of power, so the phone switches off. Apple's lower limit for an iPhone is 32 degrees Fahrenheit. Warm it in an inside pocket, not on a heater, and the battery comes back.",
         "Apple Support (2026); IEEE Spectrum (2023).",
         ["why does my phone die in the cold", "phone battery cold", "phone shuts off in cold weather", "lithium ion battery cold", "winter phone tips", "phone battery", "tech explained"],
         "What's the coldest place your phone ever quit on you?",
         "Your phone isn't dead. It's cold.", ["tech", "phonetips", "winter", "learnontiktok"], "Has yours ever quit?", ["Phone", "Tech", "Winter"]),
        universe="E", series="behind-the-screen", narrative="mystery", lead="snow_phone", angles=("search", "contrast", "curiosity"),
    ), "C03", "C04", "C05"), foley=[
        ("C01", "shut", "power_down", {"gain": 0}),
        ("C01", "cold", "shiver", {"gain": -4}),
        ("C02", "off", "power_down", {"gain": 0}),
        ("C04", "swim", "squeeze", {"gain": -8, "dur": 1.0}),
        ("C05", "thick", "squeeze", {"gain": -5, "dur": 0.9}),
        ("C06", "crawl", "squeeze", {"gain": -6, "dur": 1.2}),
        ("C07", "shuts", "power_down", {"gain": 1}),
        ("C08", "pocket", "clothes", {"gain": -2}),
        ("C08", "comes", "breath_out", {"gain": -7}),
        ("C09", "dead", "power_up", {"gain": 1}),
    ], skin="#E3B090", hair="#5A3420", shirt="#2F6484")  # fmt: skip


def golf():
    tee = {"id": "golfer", "type": "golfer", "in": "tee", "at": [0, 0, 0], "tracks": {
        "swing": track(("C01", 0, -0.35), ("C01", 1, -0.35 + sec(6)), ("C09", 0, -0.5), ("C09", 1, -0.35)),
        "waggle": track(("C09", 0, 1), ("C09", 0.8, 1), ("C09", 0.98, 0)),
    }, "react_body": False, "react": feel(("C01", 0, "focus"), ("C01", "dimples", "surprise"), ("C09", 0, "calm"), ("C09", "dents", "doubt"), ("C09", "twice", "joy", {"act": "look_up"}))}  # fmt: skip
    vet = {"id": "vet", "type": "golfer", "in": "old", "ball": "old", "shirt": "#a85f2b", "at": [0, 0, 0], "tracks": {
        "swing": track(("C03", 0, -1.1), ("C03", 2.36 / sec(9), 1.26), ("C03", 1, -1.1 + sec(9))), "waggle": track(("C03", 0, 1), ("C03", 0.22, 0)),
    }, "react_body": False, "react": feel(("C03", 0, "focus"), ("C03", "flew", "surprise"), ("C03", "farther", "joy"))}  # fmt: skip
    shots = {"id": "shots", "type": "golf_flight", "in": ["sky", "sky2"], "at": [0, 0, 0], "tracks": {
        "a": track(("C02", 0.02, 0), ("C02", 0.94, 5.21), ("C02", 1, 5.21), ("C08", 0, 0), ("C08", 0.95, 5.21)),
        "b": track(("C02", 0.02, 0), ("C02", 0.5, 2.73), ("C02", 1, 2.73), ("C08", 0, 0), ("C08", 0.5, 2.73)),
    }}  # fmt: skip
    ball = {"id": "ball", "type": "golf_ball", "in": "air", "at": [0, 0, 0], "tracks": {
        "dimple": track(("C04", 0, 0), w("C06", "add", 0), w("C06", "dimples", 1, "smooth", edge="end")),
        "drag": track(w("C05", "leaves", 0), w("C05", "drags", 1, "smooth"), ("C05", 1, 1), ("C06", 0, 0), w("C07", "clings", 0), w("C07", "longer", 1, "smooth", edge="end")),
        "wind": track(("C04", 0, 1.6)),
    }}  # fmt: skip
    g, v, s, b = on("golfer"), on("vet"), on("shots"), on("ball")
    props = [
        tee, vet, shots, ball,
        chip("half", ("C02", "half"), ("C02", 0.99), "sky", "shots", "smooth", [0, 7.5, 0], "SMOOTH: HALF AS FAR"),
        chip("early", ("C04", "breaks"), ("C04", 0.99), "air", "ball", "skin", [0, 0.42, 0], "AIR BREAKS AWAY"),
        chip("wake", ("C05", "big"), ("C05", 0.99), "air", "ball", "wake", [0, 0.62, 0], "BIG WAKE"),
        chip("drag", ("C07", "drag"), ("C07", 0.99), "air", "ball", "wake", [0, 0.62, 0], "DRAG 50%", [w("C07", "drag", 100, edge="end"), w("C07", "half", 50)]),
    ]  # fmt: skip
    flight = [
        g("C01", 0, "man", dist=5.2, elev=6, azim=16, look_offset=[0.3, 0.1, 0]),
        g("C01", 0.95, "man", dist=5.4, elev=5, azim=28, look_offset=[0.2, 0.25, 0]),
        s("C02", 0, "mid", dist=86, elev=5, azim=4, look_offset=[0, 2, 0]),
        s("C02", 0.95, "mid", dist=78, elev=9, azim=-5, look_offset=[0, 1, -10]),
        v("C03", 0, "ball", dist=1.15, elev=9, azim=44, look_offset=[-0.04, 0.05, 0]),
        v("C03", 0.36, "ball", dist=1.0, elev=8, azim=50, look_offset=[-0.04, 0.05, 0]),
        v("C03", 0.95, "head", dist=3.0, elev=2, azim=104, look_offset=[0.05, -0.06, 0], fit=0),
        b("C04", 0, "ball", dist=5.4, elev=6, azim=66, look_offset=[0, 0, -0.25]),
        b("C04", 0.95, "ball", dist=5.0, elev=5, azim=78, look_offset=[0, 0, -0.35]),
        b("C05", 0.4, "ball", dist=5.2, elev=4, azim=90, look_offset=[0, 0, -0.38]),
        b("C05", 0.95, "ball", dist=5.0, elev=4, azim=98, look_offset=[0, 0, -0.4]),
        b("C06", 0.3, "ball", dist=2.6, elev=10, azim=48, look_offset=[0, 0.02, 0]),
        b("C06", 0.95, "ball", dist=2.4, elev=12, azim=40, look_offset=[0, 0.02, 0]),
        b("C07", 0.35, "ball", dist=5.2, elev=5, azim=84, look_offset=[0, 0, -0.38]),
        b("C07", 0.95, "ball", dist=5.0, elev=5, azim=92, look_offset=[0, 0, -0.4]),
        s("C08", 0, "mid", dist=70, elev=20, azim=-26, look_offset=[0, 0, 10]),
        s("C08", 0.95, "mid", dist=80, elev=16, azim=-14, look_offset=[0, 0, 0]),
        g("C09", 0, "ball", dist=0.8, elev=7, azim=40, look_offset=[-0.03, -0.05, 0], fit=0),
        g("C09", 0.42, "ball", dist=0.7, elev=8, azim=34, look_offset=[-0.03, -0.05, 0], fit=0),
    ]  # fmt: skip
    return alive(untitled(film(
        "why-golf-balls-have-dimples", "How dents help a golf ball fly farther",
        ["Why Do Golf Balls Have Dimples?", "A Smooth Golf Ball Flies Only Half as Far", "Golfers Found This Secret in Old Balls"],
        "An object everyone knows with a secret on its skin, and a result that sounds backwards.",
        [
            ("hook", "hook", "Why do golf balls have dimples?", 0, (), "dimples"),
            ("setup", "setup", "Without them, your ball would fly only half as far.", 0, ("CL1",), "half"),
            ("setup", "escalate", "Golfers noticed it first: old, beat-up balls flew farther.", 0, ("CL2",), "beat-up"),
            ("escalate", "evidence", "On a smooth ball, the air breaks away early.", 0, ("CL3",), "early"),
            ("escalate", "rehook", "But that leaves a big wake that drags it back.", 0, ("CL3",), "wake"),
            ("payoff", "mechanism", "Now add dimples, and they stir up the air.", 0, ("CL3",), "stir"),
            ("payoff", "answer", "So it clings longer, and the drag drops by half.", 0, ("CL4",), "half"),
            ("twist", "takeaway", "Smooth isn't always faster, sometimes rough wins.", 0, ("CL1",), "rough"),
            ("twist", "loop", "Those tiny dents carry it twice as far.", 0, ("CL1",), "dents"),
        ],
        props, flight,
        {
            "tee": scene("golf", "golfer", 4.4, at=[0, 0, 0]), "sky": scene("golf", "shots", 30, at=[0, 0, 0]), "sky2": scene("golf", "shots", 30, at=[0, 0, 0]),
            "old": scene("golf", "vet", 4.4, at=[0, 0, 0]), "air": scene("tunnel", "ball", at=[0, 0, 0]),
        },
        cut(("C01", "tee"), ("C02", "sky"), ("C03", "old"), ("C04", "air"), ("C08", "sky2", WIPE, 1), ("C09", "tee")),
        [("C01", "THE DIMPLES"), ("C02", "HALF AS FAR"), ("C03", "THE CLUE"), ("C04", "SMOOTH BALL"), ("C06", "ADD DIMPLES"), ("C08", "ROUGH WINS")],
        [
            ("How do dimples in golf balls affect their flight?", "Scientific American (T. Veilleux & V. Simonds)", 2005, "https://www.scientificamerican.com/article/how-do-dimples-in-golf-ba/", "org"),
            ("Probing question: How do dimples make golf balls travel farther?", "Penn State University (M. Shelton)", 2007, "https://www.psu.edu/news/research/story/probing-question-how-do-dimples-make-golf-balls-travel-farther", "org"),
        ],
        [
            ("A smooth golf ball hit by a professional would travel only about half as far as one with dimples.", "S1"),
            ("Early golfers noticed that old, beat-up balls flew farther than new smooth ones.", "S2"),
            ("Dimples create a thin turbulent layer of air that clings to the ball longer and leaves a smaller wake.", "S1"),
            ("A dimpled ball has about half (50 percent of) the drag of a smooth ball.", "S1", 50, "%"),
        ],
        ("Dimples are there for grip or looks.", "C07", ["clings", "drag"],
         [("C02", "Why do golf balls have dimples", "Without them it flies half as far"), ("C03", "It flies half as far", "Old, beat-up balls flew farther"), ("C04", "Beat-up balls flew farther", "On a smooth ball the air breaks away early"), ("C06", "The wake pulls the ball back", "Dimples stir up the air")],
         ("C08", "Smooth isn't always faster: a rough skin can cut drag.", "S1")),
        [
            ("before_disaster", "GOLF DIMPLES?", "C06", 0.95, "curiosity", "A giant golf ball covered in dimples in smoke streams.", {"zoom": 1.0}),
            ("before_disaster", "ROUGH WINS", "C02", 0.95, "surprise", "Two shots, one lands at half the distance."),
            ("big_number", "AS FAR", "C02", 0.8, "surprise", "What a smooth ball loses.", {"number": "HALF"}),
        ],
        ("golf balls have dimples",
         "Why do golf balls have dimples? A smooth ball would fly only about half as far. Golfers noticed that old, beat-up balls went farther than new ones. The dents stir up a thin layer of air that clings to the ball longer, so the wake behind it shrinks and the drag drops by about half.",
         "Veilleux & Simonds (2005), Scientific American; Shelton (2007), Penn State.",
         ["why do golf balls have dimples", "golf ball dimples", "golf ball aerodynamics", "drag physics", "everyday physics", "physics explained", "how things work"],
         "What everyday object should we take apart next?",
         "The dents aren't decoration.", ["golf", "physics", "golftok", "learnontiktok"], "Did you know this one?", ["Golf", "Physics", "Science"]),
        universe="E", series="everyday-physics", narrative="mystery", lead="golf_ball", angles=("search", "number", "curiosity"),
    ), "C03", "C09"), foley=[
        ("C01", 1.61 / sec(6), "golf_hit", {"gain": 1}),
        ("C02", 0.02, "rush", {"gain": -9, "dur": 1.8}),
        ("C03", 2.36 / sec(9), "golf_hit", {"gain": 1}),
        ("C03", "farther", "whoosh", {"gain": -7}),
        ("C04", "breaks", "whoosh", {"gain": -6}),
        ("C05", "drags", "rush", {"gain": -7, "dur": 1.2}),
        ("C06", "stir", "whoosh", {"gain": -6}),
        ("C08", 0, "golf_hit", {"gain": 0}),
        ("C08", "rough", "cheer", {"gain": -9, "dur": 1.8}),
        ("C09", "twice", "cheer", {"gain": -7, "dur": 1.6}),
    ], skin="#D79A72", hair="#6B4526", shirt="#D24A3A", shorts="#B59668")  # fmt: skip


def mile():
    v = 2.35
    man = {"id": "man", "type": "belt_runner", "in": "road", "at": [0, 0, 0], "wind": False, "tracks": {"x": track(("C01", 0, 0), ("C01", 1, v * sec(7)), ("C09", 0, -v * sec(6)), ("C09", 1, 0))}, "react": feel(("C01", 0, "focus"), ("C01", "mile", "strain"), ("C01", "hardest", "tired"), ("C09", 0, "tired"), ("C09", "not", "doubt", {"act": "shake"}), ("C09", "start", "joy"))}
    slow = {"id": "slow", "type": "belt_runner", "in": "road2", "at": [0, 0, 0], "wind": False, "tracks": {"x": track(("C08", 0, -4.4), ("C08", 0.5, -4.4 + 0.84 * sec(10)), ("C08", 1, -4.4 + 1.92 * sec(10))), "go": track(w("C08", "slow", 0.62), w("C08", "time", 1, "smooth"))}, "react": feel(("C08", 0, "focus"), ("C08", "slow", "relief", {"act": "nod"}), ("C08", "catch", "joy"))}
    pack = [{"id": f"p{i}", "type": "belt_runner", "in": "race", "at": [x, 0, z], "ph": ph, "shirt": c, "skin": ("#8E5A3E", "#D9A27E", "#5F3B28", "#B9784F", "#E0B08E")[i % 5], "wind": False, "tracks": {"x": track(("C06", 0, -5.0), ("C06", 0.35, -5.0 + (2.6 + dv) * 0.35 * sec(9)), ("C06", 0.7, -5.0 + (2.6 * 0.7 + dv * 0.1) * sec(9)), ("C06", 1, -5.0 + 2.6 * sec(9)))}, "react": feel(("C06", 0, "focus"), ("C06", "fall", "strain" if i else "worry"), ("C06", "behind", "tired" if dv < 0.3 else "worry"), ("C06", "not", "focus"), ("C06", "long", "joy" if i % 2 == 0 else "relief"))} for i, (x, z, ph, c, dv) in enumerate([(0, 0, 0, "#c9b04a", 0), (-1.0, -1.0, 0.5, "#a85f2b", 0.35), (0.7, -1.9, 0.2, "#3f7a5c", -0.3), (-2.0, -1.6, 1.1, "#8a4256", 0.4), (1.7, -1.1, 0.8, "#4c6a86", -0.25)])]
    body = {"id": "body", "type": "belt_runner", "belt": True, "ghost": True, "in": "lab", "at": [0, 0, 0], "wind": False, "tracks": {
        "x": track(("C02", 0, 0), ("C05", 1, 2.2 * (sec(10) + sec(9) + sec(8) + sec(7))), ("C07", 0, 40), ("C07", 1, 40 + 2.2 * sec(10))),
        "o2": track(("C02", 0, 0.3), w("C02", "short", 0.3), w("C02", "oxygen", 0.05, "smooth", edge="end"), w("C03", "lungs", 0.05), w("C03", "slow", 0.14), ("C05", 1, 0.42), w("C07", "oxygen", 0.45), w("C07", "up", 1, "smooth", edge="end")),
        "fuel": track(w("C04", "burn", 1), w("C04", "fuel", 0.35, edge="end"), ("C05", 1, 0.25), ("C07", 0, 0.2)),
    }}  # fmt: skip
    m, q, k, p = on("man"), on("slow"), on("body"), on("p0")
    props = [
        man, slow, *pack, body,
        chip("two", ("C02", 0.04), ("C02", 0.99), "lab", "body", "head", [0, 0.36, 0], "2:00", [("C02", 0.04, 0), w("C02", "minutes", 120, edge="end")]),
        chip("slowair", ("C03", "slow"), ("C03", 0.99), "lab", "body", "head", [0, 0.42, 0], "LUNGS LAG"),
        chip("fuel", ("C04", "stored"), ("C04", 0.99), "lab", "body", "legs", [0.42, 0.3, 0.2], "STORED FUEL"),
        chip("o2", ("C07", "catches"), ("C07", 0.99), "lab", "body", "head", [0, 0.36, 0], "OXYGEN CATCHES UP"),
    ]  # fmt: skip
    flight = [
        m("C01", 0, "man", dist=5.6, elev=5, azim=40, look_offset=[0.1, 0.08, 0]),
        m("C01", 0.95, "head", dist=2.7, elev=2, azim=48, look_offset=[0.08, -0.16, 0], fit=0),
        k("C02", 0, "man", dist=5.4, elev=6, azim=-34, look_offset=[0, 0.05, 0]),
        k("C02", 0.95, "man", dist=4.6, elev=5, azim=-46, look_offset=[0, 0.05, 0]),
        k("C03", 0.3, "chest", dist=2.9, elev=6, azim=-56, look_offset=[0, 0.02, 0]),
        k("C03", 0.87, "chest", dist=2.6, elev=5, azim=-48, look_offset=[0, 0.02, 0]),
        k("C04", 0.14, "legs", dist=2.9, elev=5, azim=38, look_offset=[0, 0.05, 0]),
        k("C04", 0.95, "legs", dist=2.6, elev=5, azim=52, look_offset=[0, 0.05, 0]),
        k("C05", 0.35, "man", dist=4.6, elev=4, azim=66, look_offset=[0, 0.1, 0]),
        k("C05", 0.95, "man", dist=4.3, elev=4, azim=76, look_offset=[0, 0.1, 0]),
        p("C06", 0, "man", dist=6.8, elev=7, azim=44, look_offset=[0.1, 0.1, 0]),
        p("C06", 0.95, "man", dist=5.8, elev=5, azim=30, look_offset=[0.1, 0.1, 0]),
        k("C07", 0, "man", dist=5.2, elev=6, azim=44, look_offset=[0, 0.05, 0]),
        k("C07", 0.95, "man", dist=4.4, elev=5, azim=30, look_offset=[0, 0.05, 0]),
        q("C08", 0, "head", dist=2.4, elev=2, azim=56, look_offset=[0.08, -0.1, 0], fit=0),
        q("C08", 0.3, "head", dist=2.5, elev=2, azim=50, look_offset=[0.08, -0.1, 0], fit=0),
        q("C08", 0.95, "man", dist=5.2, elev=6, azim=30, look_offset=[0.1, 0.1, 0]),
        m("C09", 0, "man", dist=6.6, elev=7, azim=58, look_offset=[0.1, 0.08, 0]),
    ]  # fmt: skip
    return alive(film(
        "why-the-first-mile-is-the-hardest", "Why the start of a run feels so heavy",
        ["Why Is the First Mile the Hardest?", "Why the Start of Every Run Feels Awful", "Your Legs Start Before Your Lungs Do"],
        "Every runner has asked it, and the answer tells you to start slower.",
        [
            ("hook", "hook", "Why is the first mile the hardest?", 0, (), "hardest"),
            ("setup", "setup", "For about two minutes, your legs run short on oxygen.", 0, ("CL1",), "two minutes"),
            ("setup", "escalate", "Your legs start fast, but your lungs start slow.", 0, ("CL2",), "slow"),
            ("escalate", "evidence", "So your muscles burn their own stored fuel.", 0, ("CL2",), "stored fuel"),
            ("escalate", "rehook", "But that's not a sign you're unfit.", 0, ("CL3",), "unfit"),
            ("payoff", "mechanism", "Even trained runners fall behind, just not for long.", 0, ("CL3",), "trained"),
            ("payoff", "answer", "Once the oxygen catches up, the same pace feels easier.", 0, ("CL2",), "easier"),
            ("twist", "takeaway", "So start slow, and give it time to catch up.", 0, ("CL4",), "slow"),
            ("twist", "loop", "It's not you, it's the start.", 0, ("CL2",), "start"),
        ],
        props, flight,
        {
            "road": scene("park", "man", 4.6, scale=1, at=[0, 0, 0], **MORNING), "road2": scene("park", "slow", 4.6, scale=1, at=[0, 0, 0], **MORNING),
            "lab": scene("sportlab", "body", at=[0, 0, 0]), "race": scene("stadium", "p0", 6.5, scale=1, at=[-6, 0, -17.4]),
        },
        cut(("C01", "road"), ("C02", "lab"), ("C06", "race"), ("C07", "lab"), ("C08", "road2", WIPE, -1), ("C09", "road")),
        [("C01", "MILE ONE"), ("C02", "OXYGEN LAG"), ("C04", "BACKUP FUEL"), ("C05", "NOT JUST YOU"), ("C07", "CATCHING UP"), ("C08", "START SLOW")],
        [
            ("Why the start of your run feels so difficult", "The Conversation (R. Taylor, Coventry University)", 2026, "https://theconversation.com/why-the-start-of-your-run-feels-so-difficult-291307", "org"),
            ("Oxygen uptake kinetics: implications for endurance running success", "R. L. Hughson & A. Faisal, Journal of Applied Sports Science 1(1)", 2011, "https://journals.ekb.eg/article_84893.html", "journal"),
        ],
        [
            ("At the start of moderate exercise a fit athlete's oxygen uptake takes up to about 2 minutes to reach a steady level.", "S2", 2, "minutes"),
            ("At the start of a run the oxygen system lags behind, so muscles rely on energy already stored inside them.", "S1"),
            ("Trained athletes still start with a lag, but their oxygen uptake rises faster.", "S1"),
            ("A gradual warm-up or a slightly slower start gives the oxygen system time to catch up.", "S1"),
        ],
        ("You're just out of shape.", "C07", ["easier"],
         [("C02", "Why is the first mile the hardest", "Your legs run short on oxygen"), ("C04", "Your lungs start slow", "Your muscles burn stored fuel"), ("C06", "It's not a sign you're unfit", "Trained runners fall behind too")],
         ("C08", "Start a little slower so your oxygen supply can catch up.", "S1")),
        [
            ("before_disaster", "FIRST MILE?", "C08", 0.36, "recognition", "A morning runner at the very start.", {"zoom": 1.0}),
            ("before_disaster", "NOT JUST YOU", "C06", 0.6, "surprise", "A trained pack going through the same lag."),
            ("big_number", "MINUTES", "C02", 0.7, "curiosity", "How long the oxygen lag lasts.", {"number": "2"}),
        ],
        ("first mile the hardest",
         "Why is the first mile the hardest? Your legs go to full speed right away, but your heart and lungs need a couple of minutes to deliver enough oxygen. Until then your muscles burn fuel stored inside them. Trained runners go through it too, they just catch up faster. Start a little slower and the same pace soon feels easier.",
         "Taylor (2026), The Conversation; Hughson & Faisal (2011), J. Appl. Sports Sci.",
         ["why is the first mile the hardest", "first mile running", "start of a run feels hard", "running warm up", "oxygen debt running", "inside your run", "running science"],
         "How long until your run starts to feel good: one mile, two, or never?",
         "Your legs start before your lungs do.", ["running", "runtok", "firstmile", "learnontiktok"], "One mile, two, or never?", ["Running", "Runners", "Science"]),
        universe="A", series="inside-your-run", narrative="mystery", lead="belt_runner", angles=("search", "story", "curiosity"),
    ), sounds={"lab": "body"}, foley=[
        ("C01", "hardest", "breath_out", {"gain": -2, "dur": 0.8}),
        ("C02", "two", "heart", {"gain": -1}),
        ("C02", "legs", "heart", {"gain": 0}),
        ("C02", "oxygen", "heart", {"gain": 1}),
        ("C03", "lungs", "breath_in", {"gain": -2, "dur": 0.9}),
        ("C04", "burn", "squeeze", {"gain": -6}),
        ("C06", "trained", "cheer", {"gain": -5, "dur": 2.0}),
        ("C07", "catches", "breath_in", {"gain": -2, "dur": 0.8}),
        ("C07", "easier", "breath_out", {"gain": -2, "dur": 0.9}),
        ("C09", "start", "breath_out", {"gain": -5}),
    ], skin="#8E5A3E", hair="#14100E", shirt="#2F6FD0")  # fmt: skip


def treadmill():
    v = 2.35
    mill = {"id": "mill", "type": "belt_runner", "belt": True, "in": ["gym", "gym2"], "at": [0, 0, 0], "tracks": {
        "x": track(("C01", 0, 0), ("C01", 1, v * sec(7)), ("C03", 0, 20), ("C03", 1, 20 + v * sec(9)), ("C06", 0, 40), ("C08", 1, 40 + v * (sec(9) + sec(6) + sec(11))), ("C09", 0, -v * sec(6)), ("C09", 1, 0)),
        "air": track(w("C06", "gym", 0), w("C06", "around", 1), w("C07", "work", 1), w("C07", "disappears", 0, edge="end")),
        "tilt": track(w("C08", "it", 0), w("C08", "fast", 1, "smooth"), ("C08", 1, 1), ("C09", 0, 0)),
        "level": track(("C08", 0.04, 0), ("C08", 0.14, 1), ("C08", 1, 1), ("C09", 0, 0)),
    }, "react": feel(("C01", 0, "focus"), ("C01", "treadmill", "doubt", {"act": "glance_r"}), ("C01", "easier", "joy"), ("C03", "not", "doubt", {"act": "shake"}), ("C03", "belt", "worry", {"act": "look_down"}), ("C06", 0, "focus"), ("C06", "air", "doubt", {"act": "look_up"}), ("C06", "still", "relief"),
        ("C07", 0, "strain"), ("C07", "just", "surprise"), ("C07", "disappears", "joy"), ("C08", 0, "focus"), ("C09", 0, "focus"), ("C09", "no", "relief"), ("C09", "wind", "joy"))}  # fmt: skip
    road = {"id": "road", "type": "belt_runner", "in": "road", "at": [0, 0, 0], "tracks": {
        "x": track(("C02", 0, -5.0), ("C02", 1, -5.0 + v * sec(12)), ("C04", 0, -6.0), ("C05", 1, -6.0 + v * (sec(8) + sec(10)))),
        "air": track(w("C04", "can't", 0), w("C04", "see", 0.3), w("C05", "shove", 0.3), w("C05", "aside", 1)),
    }, "react": feel(("C02", 0, "focus"), ("C02", "costs", "strain"), ("C02", "climb", "tired"), ("C04", 0, "focus"), ("C04", "missing", "doubt", {"act": "glance_l"}), ("C04", "can't", "worry", {"act": "glance_r"}), ("C05", 0, "focus"), ("C05", "shove", "strain"), ("C05", "stride", "tired"))}  # fmt: skip
    g, r = on("mill"), on("road")
    props = [
        mill, road,
        chip("one", ("C02", "one"), ("C02", 0.99), "road", "road", "head", [0, 0.36, 0], "LIKE A 1% CLIMB"),
        chip("belt", ("C03", "not"), ("C03", 0.99), "gym", "mill", "legs", [0, 0.02, -0.5], "NOT THE BELT", size=0.036),
        chip("air", ("C05", "shove"), ("C05", 0.99), "road", "road", "head", [0, 0.36, 0], "PUSHING AIR"),
        chip("still", ("C06", "still"), ("C06", 0.99), "gym", "mill", "head", [0, 0.36, 0], "STILL AIR"),
        chip("tilt", ("C08", "it"), ("C08", 0.99), "gym2", "mill", "deck", [0, 0.3, -0.16], "TILT 1.0%", [w("C08", "it", 0), w("C08", "fast", 1, "smooth")]),
    ]  # fmt: skip
    flight = [
        g("C01", 0, "man", dist=5.4, elev=5, azim=34, look_offset=[0, 0.08, 0]),
        g("C01", 0.95, "man", dist=4.6, elev=4, azim=50, look_offset=[0, 0.08, 0]),
        r("C02", 0, "man", dist=6.4, elev=7, azim=46, look_offset=[0.1, 0.1, 0]),
        r("C02", 0.95, "man", dist=5.2, elev=5, azim=28, look_offset=[0.1, 0.1, 0]),
        g("C03", 0, "legs", dist=3.3, elev=8, azim=62, look_offset=[0, 0.0, 0]),
        g("C03", 0.95, "legs", dist=3.0, elev=6, azim=76, look_offset=[0, 0.0, 0]),
        r("C04", 0, "head", dist=2.5, elev=2, azim=54, look_offset=[0.08, -0.1, 0], fit=0),
        r("C04", 0.95, "head", dist=2.3, elev=2, azim=46, look_offset=[0.08, -0.08, 0], fit=0),
        r("C05", 0.3, "man", dist=5.0, elev=6, azim=4, look_offset=[0.05, 0.1, 0]),
        r("C05", 0.95, "man", dist=4.8, elev=6, azim=16, look_offset=[0.05, 0.1, 0]),
        g("C06", 0, "man", dist=5.0, elev=5, azim=-50, look_offset=[0, 0.08, 0]),
        g("C06", 0.95, "man", dist=4.6, elev=5, azim=-38, look_offset=[0, 0.08, 0]),
        g("C07", 0.4, "man", dist=4.2, elev=4, azim=-16, look_offset=[0, 0.14, 0]),
        g("C07", 0.95, "head", dist=2.4, elev=2, azim=-22, look_offset=[0, -0.08, 0], fit=0),
        g("C08", 0, "deck", dist=2.2, elev=5, azim=70, look_offset=[-0.1, 0.12, 0.0], fit=0),
        g("C08", 0.36, "deck", dist=1.9, elev=4, azim=74, look_offset=[-0.1, 0.12, 0.0], fit=0),
        g("C08", 0.95, "man", dist=5.0, elev=5, azim=56, look_offset=[0, 0.08, 0]),
        g("C09", 0, "man", dist=6.2, elev=7, azim=18, look_offset=[0, 0.08, 0]),
    ]  # fmt: skip
    return alive(untitled(film(
        "why-running-on-a-treadmill-is-easier", "Why the same pace costs less on a treadmill",
        ["Why Is Running on a Treadmill Easier?", "It's Not the Belt That Makes It Easier", "What the Treadmill Takes Away"],
        "Everyone who runs in winter wonders about it, and most people blame the belt.",
        [
            ("hook", "hook", "Why is running on a treadmill easier?", 0, (), "easier"),
            ("setup", "setup", "At a fast pace, a flat road costs as much as a one percent climb.", 0, ("CL1",), "one percent"),
            ("setup", "escalate", "And it's not because the belt pulls your legs.", 0, ("CL2",), "belt"),
            ("escalate", "evidence", "The missing piece is something you can't see.", 0, ("CL2",), "can't see"),
            ("escalate", "rehook", "On the road, you shove air aside with every stride.", 0, ("CL2",), "air"),
            ("payoff", "mechanism", "But in the gym, the air around you stands still.", 0, ("CL2",), "still"),
            ("payoff", "answer", "So that extra work just disappears.", 0, ("CL2",), "disappears"),
            ("twist", "takeaway", "Tilt it one percent, and a fast run matches the road.", 0, ("CL1",), "tilt"),
            ("twist", "loop", "Same legs, same pace, no wind.", 0, ("CL2",), "no wind"),
        ],
        props, flight,
        {"gym": scene("gym", "mill", 3.6), "gym2": scene("gym", "mill", 3.6), "road": scene("riverside", "road", 4.6, at=[0, 0, 0])},
        cut(("C01", "gym"), ("C02", "road"), ("C03", "gym"), ("C04", "road"), ("C06", "gym"), ("C08", "gym2"), ("C09", "gym")),
        [("C01", "THE TREADMILL"), ("C02", "THE ROAD"), ("C03", "NOT THE BELT"), ("C04", "THE AIR"), ("C06", "IN THE GYM"), ("C08", "TILT IT")],
        [
            ("A 1% treadmill grade most accurately reflects the energetic cost of outdoor running", "Journal of Sports Sciences 14:321 (A. M. Jones & J. H. Doust)", 1996, "https://pubmed.ncbi.nlm.nih.gov/8887211/", "journal"),
        ],
        [
            ("Running on a treadmill set to a 1 percent grade costs the same energy as running outdoors on the flat at 2.92 to 5.0 meters per second.", "S1", 1, "%"),
            ("Indoors at the same speed, the lack of air resistance lowers the energy cost compared with running outside.", "S1"),
        ],
        ("The moving belt does part of the work.", "C07", ["extra", "disappears"],
         [("C02", "Why is a treadmill easier", "The road costs like a 1 percent climb"), ("C04", "It's not the belt", "The missing piece is invisible"), ("C06", "On the road you shove air aside", "In the gym the air stands still")],
         ("C08", "Set a treadmill to one percent for faster runs.", "S1")),
        [
            ("before_disaster", "TREADMILL RUNNING EASIER?", "C01", 0.5, "recognition", "A runner on a gym treadmill.", {"zoom": 1.0}),
            ("before_disaster", "NOT THE BELT", "C05", 0.7, "surprise", "Air streaming around a runner outside."),
            ("big_number", "TILT", "C08", 0.8, "curiosity", "The tiny tilt that brings the road back.", {"number": "1%"}),
        ],
        ("running on a treadmill easier",
         "Why is running on a treadmill easier? It isn't the belt. Outside, you spend energy pushing air out of the way. On a treadmill you stay in place, so that work disappears. In a study of trained runners, a one percent tilt made the treadmill cost the same as a flat road. At an easy jog the difference is small.",
         "Jones & Doust (1996), Journal of Sports Sciences 14:321.",
         ["why is running on a treadmill easier", "treadmill vs outside running", "treadmill 1 percent incline", "treadmill running", "running science", "inside your run", "air resistance running"],
         "Winter choice: treadmill or freezing road?",
         "It's not the belt. It's something you can't see.", ["running", "treadmill", "runtok", "learnontiktok"], "Treadmill or road?", ["Running", "Treadmill", "Science"]),
        universe="A", series="inside-your-run", narrative="mystery", lead="belt_runner", angles=("search", "contrast", "curiosity"),
    ), "C03", "C08"), foley=[
        ("C01", "easier", "breath_out", {"gain": -7}),
        ("C02", "climb", "breath_out", {"gain": -4}),
        ("C03", "belt", "whoosh", {"gain": -6}),
        ("C04", "missing", "rush", {"gain": -7, "dur": 1.6}),
        ("C05", "shove", "whoosh", {"gain": -2, "dur": 0.7}),
        ("C05", "aside", "rush", {"gain": -4, "dur": 1.4}),
        ("C07", "disappears", "breath_out", {"gain": -3, "dur": 0.9}),
        ("C08", "it", "ding", {"gain": -12}),
        ("C08", "fast", "whoosh", {"gain": -6}),
        ("C09", "wind", "breath_out", {"gain": -5}),
    ], skin="#C98A64", hair="#2B1D15", shirt="#2F8F8B")  # fmt: skip


VIDEOS = {"elevator": elevator, "veins": veins, "rain": rain, "phone": phone, "golf": golf, "mile": mile, "treadmill": treadmill}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--only", choices=tuple(VIDEOS))
    a = ap.parse_args(argv)
    for name, fn in VIDEOS.items():
        if a.only in (None, name):
            sb = fn()
            p = os.path.join(ROOT, "projects", sb["slug"], "storyboard.json")
            os.makedirs(os.path.dirname(p), exist_ok=True)
            save_json(p, sb)
            print(p)


if __name__ == "__main__":
    main()
