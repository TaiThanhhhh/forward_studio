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
from vidlib.common import ROOT, pace_cfg, save_json  # noqa: E402


def sec(words):
    """Số giây của một câu `words` từ (cùng công thức với `film`): để quãng đường và thời gian rơi khớp tốc độ thật."""
    return words / PACE + 0.15


def clock(vos):
    """Số giây của từng cảnh, suy ra từ chính câu đọc: t("C03"), t("C03", "C04") = tổng, t() = cả phim. Người chạy, người đi khớp tốc độ thật nhờ số này."""
    d = {f"C{i + 1:02d}": len(v[2].split()) / pace_cfg()["program_wps"] + 0.1 for i, v in enumerate(vos)}
    return lambda *ids: sum(d[i] for i in ids or d)


def by_content(sb, why=""):
    """Độ dài là kết quả của kịch bản (D-050): bỏ khung cố định, giây tính từ số từ thật. `why` = vì sao nội dung cần quá 45 giây."""
    sb.pop("length_profile", None)
    for s in sb["shots"]:
        s["target_sec"] = round(len(s["vo"].split()) / pace_cfg()["program_wps"] + 0.1, 1)
    sb["format"]["target_sec"] = round(sum(s["target_sec"] for s in sb["shots"]))
    if why:
        sb["long_reason"] = why
    return sb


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


def alive(sb, sounds=None, foley=(), place=True, **look):
    """Bật "có hồn" (D-048) và phông bậc cao (D-049, `place`) cho cả phim: `look` = da, tóc, áo của nhân vật chính; `sounds` = nền tiếng riêng của một cảnh;
    `foley` = tiếng động rơi đúng từ đang đọc: (cảnh, từ | u, tên, {gain, pan, dur}?)."""
    take = sb["takes"]["T1"]
    take["soul"] = {**look, **({"place": True} if place else {})} or True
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
        a("C05", 0.35, "vein", dist=2.5, elev=14, azim=32, look_offset=[0, -0.12, 0]),
        a("C05", 0.95, "vein", dist=2.1, elev=12, azim=20, look_offset=[0, -0.1, 0]),
        a("C06", 0.35, "vein", dist=2.0, elev=10, azim=8, look_offset=[0, -0.14, 0]),
        a("C06", 0.95, "vein", dist=1.8, elev=10, azim=-2, look_offset=[0, -0.12, 0]),
        a("C07", 0.3, "vein", dist=2.6, elev=12, azim=-14, look_offset=[0, -0.1, 0]),
        a("C07", 0.95, "vein", dist=2.5, elev=10, azim=-24, look_offset=[0, -0.06, 0]),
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
    vos = [
        ("hook", "hook", "Why should you run in the rain?", 0, (), "rain"),
        ("setup", "setup", "It feels wrong, because you run straight into the drops.", 0, (), "straight into"),
        ("setup", "escalate", "So two weathermen tried it in a downpour: one ran, one walked.", 0, ("CL1",), "downpour"),
        ("escalate", "evidence", "In that one test, the runner soaked up forty percent less.", 0, ("CL1",), "forty percent"),
        ("escalate", "rehook", "Here's why: rain gets you in two ways.", 0, ("CL2",), "two ways"),
        ("escalate", "mechanism", "Your head and shoulders catch drops every second you're out there.", 0, ("CL2",), "every second"),
        ("escalate", "rehook", "But your front works differently.", 0, ("CL3",), "front"),
        ("payoff", "mechanism", "It sweeps up every drop between you and the door.", 0, ("CL3",), "every drop"),
        ("payoff", "mechanism", "Walk or sprint, that number stays the same.", 0, ("CL3",), "the same"),
        ("payoff", "answer", "So running can't save your front, but it saves your head.", 0, ("CL2", "CL3"), "head"),
        ("twist", "evidence", "One exception: with the wind behind you, just match its speed.", 0, ("CL4",), "wind behind"),
        ("twist", "takeaway", "Caught without an umbrella, a run beats a walk.", 0, ("CL1",), "run"),
        ("twist", "loop", "You still get wet, just less.", 0, ("CL1",), "less"),
    ]
    t, v, walk = clock(vos), 2.7, 1.4
    man = {"id": "man", "type": "rain_lane", "in": "street", "run": True, "at": [0, 0, 0], "tracks": {
        "x": track(("C01", 0, -2.0), ("C01", 1, -2.0 + v * t("C01")), ("C12", 0, -7.0), ("C12", 1, -7.0 + v * t("C12")), ("C13", 0, -2.0 - v * t("C13")), ("C13", 1, -2.0)),
        "rain": track(("C01", 0, 0), ("C13", 1, t())), "wet": track(("C01", 0.25, 0.3), ("C01", 0.75, 0.5), ("C12", 0, 0.5), ("C12", 0.3, 0.55), ("C12", 0.75, 0.75), ("C13", 0, 0.15), ("C13", 1, 0.3)),
    }, "react": feel(("C01", 0, "cold"), ("C01", "run", "strain"), ("C01", "rain", "worry", {"act": "look_up"}), ("C12", 0, "surprise", {"act": "look_up"}), ("C12", "umbrella", "worry"), ("C12", "run", "focus"), ("C12", "beats", "joy"), ("C13", "wet", "tired"), ("C13", "just", "joy"))}  # fmt: skip
    face = {"id": "face", "type": "rain_lane", "in": "rush", "run": True, "at": [0, 0, 0], "from": -7, "to": 7, "n": 620, "tracks": {
        "x": track(("C02", 0, -6.0), ("C02", 1, -6.0 + v * t("C02"))), "rain": track(("C02", 0, 0), ("C02", 1, t("C02"))),
        "wet": track(("C02", 0, 0.5), ("C02", 1, 0.7)), "front": track(w("C02", "straight", 0), w("C02", "into", 1)),
    }, "react": feel(("C02", 0, "strain"), ("C02", "wrong", "doubt", {"act": "shake"}), ("C02", "straight", "surprise"), ("C02", "drops", "cold", {"act": "flinch"}))}  # fmt: skip
    lane = {"rig": True, "from": -5, "to": 5, "cut": -0.3, "n": 900, "suit": "#a9adb6"}
    dry, c8 = t("C03", "C04", "C05", "C06"), -0.3 - 0.3 * walk * t("C07")  # mưa rơi thật tới 1/3 câu 8 rồi dừng hình
    still = dry + 0.3 * t("C07")
    fall = track(("C03", 0, 0), ("C06", 1, dry), ("C07", 0.3, still), ("C09", 1, still), ("C11", 1, still + t("C10", "C11")))
    walker = {"id": "walker", "type": "rain_lane", "in": "lab", "at": [0, 0, -0.62], **lane, "tracks": {
        "x": track(("C03", 0, -3.6), w("C03", "walked", -3.6), ("C03", 1, -3.6 + 0.5 * walk), ("C04", 0, 3.4), ("C04", 1, 3.4), ("C05", 0, -4.4), ("C06", 1, -4.4 + walk * t("C05", "C06")),
            ("C07", 0, c8), ("C07", 1, c8 + walk * t("C07")), ("C08", 0, 0.9), ("C08", 1, 1.6), ("C09", 0, 1.6), ("C09", 1, 1.6 + 0.6 * walk * t("C09")), ("C10", 0, -3.4), ("C10", 1, -3.4 + walk * t("C10")), ("C11", 0, 14), ("C11", 1, 14)),
        "go": track(w("C03", "walked", 0), w("C03", "walked", 1, offset=0.25), ("C03", 1, 1), ("C04", 0, 0), ("C04", 1, 0), ("C05", 0, 1)),
        "rain": fall, "wet": track(w("C03", "tried", 0), w("C03", "downpour", 0.2, edge="end"), ("C04", 0, 0.95), ("C04", 1, 0.95), ("C05", 0, 0.3), ("C06", 1, 0.9), ("C10", 1, 1)),
        "top": track(w("C05", "gets", 0), w("C05", "you", 1), w("C07", "your", 1), w("C07", "front", 0), w("C10", "saves", 0), w("C10", "head", 1)),
        "front": track(w("C05", "two", 0), w("C05", "ways", 1), ("C06", 0, 1), ("C06", 0.12, 0), w("C07", "front", 0), w("C07", "works", 1), ("C09", 1, 1), ("C10", 0, 0), w("C10", "save", 0), w("C10", "front", 1), w("C10", "but", 1), w("C10", "saves", 0)),
    }, "react": feel(("C03", 0, "calm"), ("C03", "tried", "doubt", {"act": "look_up"}), ("C03", "downpour", "cold", {"act": "flinch"}), ("C03", "ran", "surprise", {"act": "glance_l"}), ("C03", "walked", "calm"), ("C04", 0, "tired", {"act": "look_down"}), ("C04", "forty", "surprise", {"act": "glance_l"}),
        ("C05", "rain", "cold", {"act": "look_up"}), ("C05", "two", "doubt"), ("C06", 0, "worry"), ("C06", "catch", "cold", {"act": "flinch"}), ("C06", "every", "tired", {"act": "look_up"}),
        ("C07", "front", "surprise", {"act": "look_down"}), ("C07", "differently", "doubt"), ("C09", 0, "calm"), ("C09", "same", "surprise"), ("C10", "can't", "worry"), ("C10", "front", "cold", {"act": "look_down"}), ("C10", "head", "surprise", {"act": "look_up"}))}  # fmt: skip
    runner = {"id": "runner", "type": "rain_lane", "in": "lab", "run": True, "at": [0, 0, 0.62], **lane, "n": 560, "cut": -5, "suit": "#6f86b8", "tracks": {
        "x": track(("C03", 0, -3.6), w("C03", "ran", -3.6), ("C03", 1, -3.6 + 1.2 * v), ("C04", 0, 3.4), ("C04", 1, 3.4), ("C05", 0, -14), ("C07", 1, -14), ("C08", 0, -3.4), ("C08", 1, -3.4 + 0.42 * v * t("C08")),
            ("C09", 0, -3.4 + 0.42 * v * t("C08")), ("C09", 1, -3.4 + 0.42 * v * t("C08", "C09")), ("C10", 0, -4.4), ("C10", 1, -4.4 + v * t("C10")), ("C11", 0, -5.4), ("C11", 1, -5.4 + v * t("C11"))),
        "go": track(w("C03", "ran", 0), w("C03", "ran", 1, offset=0.25), ("C03", 1, 1), ("C04", 0, 0), ("C04", 1, 0), ("C05", 0, 1)),
        "rain": fall, "wind": track(w("C11", "exception", 0), w("C11", "wind", v, "smooth", edge="end")),
        "wet": track(w("C03", "tried", 0), w("C03", "downpour", 0.15, edge="end"), ("C04", 0, 0.4), ("C11", 1, 0.5)),
        "front": track(("C07", 1, 0), ("C08", 0, 0), w("C08", "sweeps", 1), ("C09", 1, 1), ("C10", 0, 0), w("C10", "save", 0), w("C10", "front", 1), w("C10", "but", 1), w("C10", "saves", 0)), "top": track(w("C10", "saves", 0), w("C10", "head", 1), ("C11", 0, 0)),
    }, "react": feel(("C03", 0, "focus"), ("C03", "downpour", "cold", {"act": "look_up"}), ("C03", "ran", "strain"), ("C04", 0, "relief"), ("C04", "soaked", "doubt", {"act": "look_down"}), ("C04", "less", "joy"), ("C08", 0, "focus"), ("C08", "every", "worry"), ("C08", "door", "strain"), ("C09", "sprint", "strain"), ("C09", "same", "doubt"),
        ("C10", "front", "worry", {"act": "look_down"}), ("C10", "head", "joy", {"act": "nod"}), ("C11", 0, "strain"), ("C11", "wind", "surprise", {"act": "glance_l"}), ("C11", "match", "relief"), ("C11", "speed", "joy"))}  # fmt: skip
    m, k, r, f = on("man"), on("walker"), on("runner"), on("face")
    props = [
        man, face, walker, runner,
        chip("less", ("C04", "soaked"), ("C04", 0.99), "lab", "runner", "head", [0, 0.44, 0], "40% LESS WATER", [w("C04", "soaked", 0), w("C04", "forty", 40, edge="end")]),
        chip("top", ("C06", "every"), ("C06", 0.99), "lab", "walker", "head", [0, 0.44, 0], "TIME MATTERS"),
        chip("front", ("C09", "same"), ("C09", 0.99), "lab", "runner", "head", [0, 0.56, 0], "SAME DROPS"),
        chip("tail", ("C11", "match"), ("C11", 0.99), "lab", "runner", "head", [0, 0.44, 0], "MATCH THE WIND"),
    ]  # fmt: skip
    flight = [
        m("C01", 0, "man", dist=5.8, elev=6, azim=38, look_offset=[0.1, 0.05, 0]),
        m("C01", 0.95, "man", dist=4.6, elev=4, azim=22, look_offset=[0.1, 0.1, 0]),
        f("C02", 0, "man", dist=3.7, elev=4, azim=74, look_offset=[0.1, 0.16, 0]),
        f("C02", 0.95, "head", dist=2.5, elev=2, azim=60, look_offset=[0.06, -0.12, 0], fit=0),
        k("C03", 0, "man", dist=4.8, elev=3, azim=62, look_offset=[0, 0.25, 0.62]),
        k("C03", 0.95, "man", dist=5.4, elev=7, azim=48, look_offset=[0.1, 0.25, 0.62]),
        r("C04", 0, "man", dist=5.6, elev=4, azim=66, look_offset=[0, 0.25, -0.62]),
        r("C04", 0.95, "man", dist=5.0, elev=4, azim=58, look_offset=[0, 0.3, -0.62]),
        k("C05", 0, "man", dist=4.8, elev=10, azim=58, look_offset=[0.1, 0.2, 0]),
        k("C05", 0.95, "man", dist=4.2, elev=9, azim=66, look_offset=[0.12, 0.2, 0]),
        k("C06", 0.4, "head", dist=3.0, elev=10, azim=40, look_offset=[0, -0.1, 0], fit=0),
        k("C06", 0.95, "head", dist=2.7, elev=14, azim=26, look_offset=[0, -0.06, 0], fit=0),
        k("C07", 0, "front", dist=4.8, elev=6, azim=26, look_offset=[0.1, -0.1, 0]),
        k("C07", 0.95, "front", dist=4.6, elev=4, azim=8, look_offset=[0.1, -0.1, 0]),
        r("C08", 0, "man", dist=3.7, elev=5, azim=14, look_offset=[0.1, 0.12, 0]),
        r("C08", 0.95, "man", dist=4.3, elev=5, azim=6, look_offset=[-0.1, 0.12, 0]),
        r("C09", 0, "man", dist=6.0, elev=16, azim=44, look_offset=[0, 0.1, -0.5]),
        r("C09", 0.95, "man", dist=5.6, elev=18, azim=32, look_offset=[0, 0.1, -0.5]),
        k("C10", 0, "man", dist=5.0, elev=12, azim=30, look_offset=[0.1, 0.25, 0]),
        k("C10", 0.95, "head", dist=3.4, elev=16, azim=16, look_offset=[0, -0.12, 0]),
        r("C11", 0, "man", dist=5.0, elev=5, azim=12, look_offset=[0.1, 0.12, 0]),
        r("C11", 0.95, "man", dist=4.4, elev=4, azim=24, look_offset=[0.1, 0.15, 0]),
        m("C12", 0, "head", dist=2.3, elev=2, azim=58, look_offset=[0.05, -0.08, 0], fit=0),
        m("C12", 0.35, "head", dist=2.5, elev=3, azim=50, look_offset=[0.05, -0.1, 0], fit=0),
        m("C12", 0.95, "man", dist=5.0, elev=6, azim=26, look_offset=[0.1, 0.1, 0]),
        m("C13", 0, "man", dist=6.6, elev=8, azim=56, look_offset=[0.1, 0.05, 0]),
    ]  # fmt: skip
    return alive(by_content(film(
        "why-you-should-run-in-the-rain", "Does running in the rain keep you drier than walking",
        ["Why You Should Run in the Rain, Not Walk", "Walk or Run in the Rain? Two Scientists Tried It", "Rain Gets You Wet in Two Ways"],
        "An argument everyone has had on a wet street, settled by two weathermen in sweatsuits.",
        vos,
        props, flight,
        {"street": scene("street_rain", "man", 4.6, at=[0, 0, 0]), "rush": scene("street_rain", "face", 4.6, at=[0, 0, 0]), "lab": scene("tunnel", "walker", 6.0, at=[-2.4, 0, 0], horn=False)},
        cut(("C01", "street"), ("C02", "rush"), *((f"C{i:02d}", "lab") for i in (3, 4, 5, 7, 8, 9, 10, 11)), ("C12", "street", WIPE, 1), ("C13", "street")),
        [("C01", "RUN OR WALK?"), ("C02", "INTO THE DROPS"), ("C03", "THE TEST"), ("C04", "THE RESULT"), ("C05", "TWO WAYS"), ("C06", "FROM ABOVE"), ("C07", "FROM THE FRONT"), ("C10", "THE ANSWER"), ("C11", "WIND BEHIND YOU"), ("C12", "JUST RUN")],
        [
            ("Stand still or run? Which one will leave you better off in the rain? (reports the Peterson and Wallis experiment)", "ScienceABC (A. Kulkarni)", 2020, "https://www.scienceabc.com/eyeopeners/stand-still-or-run-in-rain.html", "org"),
            ("Mystery of the rain: run or walk? (reports F. Bocci, European Journal of Physics)", "NBC News / Life's Little Mysteries (N. Wolchover)", 2012, "https://www.nbcnews.com/id/wbna48289836", "org"),
        ],
        [
            ("Over about 100 meters in heavy rain, the walker's sweatsuit absorbed about 7.5 ounces of water and the runner's about 4.5, roughly 40 percent less.", "S1", 40, "%"),
            ("The water that lands on your head and shoulders depends on how long you are in the rain, so moving faster cuts it.", "S1"),
            ("The water that hits your front depends on the distance, not on your speed.", "S1"),
            ("When the wind blows the way you are going, the best pace is the speed of the wind.", "S2"),
        ],
        ("Running makes you hit more drops, so walking is just as good.", "C10", ["saves"],
         [("C03", "Why should you run in the rain", "Two weathermen tested it in a downpour"), ("C04", "One ran, one walked", "The runner soaked up 40 percent less"), ("C05", "The runner soaked up 40 percent less", "Rain gets you in two ways"), ("C07", "Your head catches drops every second", "Your front works differently"), ("C08", "Your front works differently", "It sweeps up every drop on the way"), ("C10", "The number stays the same", "Running saves your head, not your front")],
         ("C12", "Caught without an umbrella, a run beats a walk.", "S1")),
        [
            ("before_disaster", "RUN IN RAIN?", "C01", 0.6, "recognition", "A person sprinting past umbrellas in the rain.", {"zoom": 1.0}),
            ("before_disaster", "FROZEN RAIN", "C08", 0.5, "curiosity", "A runner carving a tunnel through hanging drops."),
            ("big_number", "LESS WET", "C04", 0.7, "surprise", "The result of the sweatsuit test.", {"number": "40%"}),
        ],
        ("running in the rain",
         "Why should you run in the rain? Two climate scientists put on cotton sweatsuits and covered about 100 meters in a downpour. The runner's suit took in about 40 percent less water. Rain on your head depends on time, so a run cuts it. Rain on your front depends on distance, so nothing cuts it. It was one test by two people, but the physics points the same way unless a strong wind is at your back.",
         "Peterson & Wallis rain test, reported by ScienceABC (2020); NBC News (2012) on Bocci, Eur. J. Phys.",
         ["run or walk in the rain", "running in the rain", "do you get wetter running in the rain", "rain physics", "everyday physics", "physics explained", "weather science"],
         "Team run or team walk: which one are you when it pours?",
         "Two scientists got soaked so you don't have to.", ["physics", "rain", "running", "learnontiktok"], "Run or walk?", ["Physics", "Rain", "Science"]),
        universe="E", series="everyday-physics", narrative="versus", lead="rain_lane", angles=("search", "curiosity", "contrast"),
    ), "Lời giải có hai cơ chế ngược nhau (trên đầu tính theo thời gian, phía trước tính theo quãng đường), một thí nghiệm và một ngoại lệ về gió."), sounds={"lab": "rain_rig"}, foley=[
        ("C01", "rain", "shiver", {"gain": -7}),
        ("C02", "straight", "whoosh", {"gain": -6}),
        ("C03", "downpour", "rush", {"gain": -8, "dur": 1.2}),
        ("C03", "ran", "whoosh", {"gain": -5}),
        ("C04", "soaked", "drip", {"gain": -3}),
        ("C06", "catch", "drip", {"gain": -3}),
        ("C06", "drops", "drip", {"gain": -3, "pan": 0.4}),
        ("C09", "sprint", "whoosh", {"gain": -6}),
        ("C11", "wind", "rush", {"gain": -3, "dur": 1.6}),
        ("C06", "every", "drip", {"gain": -3, "pan": -0.4}),
        ("C07", "front", "clothes", {"gain": -6}),
        ("C08", "sweeps", "whoosh", {"gain": -5, "dur": 0.8}),
        ("C12", 0, "gasp", {"gain": -5}),
        ("C12", "run", "whoosh", {"gain": -5}),
        ("C13", "just", "breath_out", {"gain": -7}),
    ], skin="#D9A27E", hair="#17120F", shirt="#E3AC2C", shorts="#2C3A52")  # fmt: skip


def phone():
    vos = [
        ("hook", "hook", "Why does your phone shut off in the cold?", 0, (), "shut off"),
        ("setup", "setup", "Below thirty-two degrees, your phone may just switch off.", 0, ("CL1",), "thirty-two"),
        ("setup", "rehook", "But the charge is still in there.", 0, ("CL2",), "still"),
        ("escalate", "evidence", "Inside, tiny charged particles swim through a liquid.", 0, ("CL3",), "swim"),
        ("escalate", "mechanism", "As long as they keep moving, your phone has power.", 0, ("CL5",), "keep moving"),
        ("escalate", "rehook", "But cold thickens the liquid, and they slow to a crawl.", 0, ("CL3",), "crawl"),
        ("payoff", "escalate", "Then your phone needs a quick burst of power.", 0, ("CL4",), "burst"),
        ("payoff", "answer", "The battery can't deliver, so the phone shuts itself off.", 0, ("CL4",), "shuts itself off"),
        ("payoff", "evidence", "It does that on purpose, to protect its parts.", 0, ("CL6",), "on purpose"),
        ("twist", "takeaway", "Warm it in your pocket, and it comes back.", 0, ("CL2",), "pocket"),
        ("twist", "loop", "It wasn't dead, just cold.", 0, ("CL2",), "cold"),
    ]
    t, walk = clock(vos), 1.3
    man = {"id": "man", "type": "snow_phone", "in": "street", "coat": "#2F6484", "at": [0, 0, 0], "tracks": {
        "x": track(("C01", 0, 0), ("C01", 1, walk * t("C01")), ("C10", 0, -3.0), ("C10", 1, -3.0 + walk * t("C10")), ("C11", 0, -walk * t("C11")), ("C11", 1, 0)),
        "on": track(w("C01", "shut", 1, offset=0.05), w("C01", "shut", 0, offset=0.3), ("C10", 0, 0), ("C11", 0, 0), w("C11", "dead", 0), w("C11", "dead", 1, offset=0.07), ("C11", 1, 1)),
        "tap": track(("C01", 0, 1), ("C10", 0, 0), w("C11", "dead", 0), w("C11", "just", 1), ("C11", 1, 1)),
        "pocket": track(w("C10", "in", 0), w("C10", "pocket", 1, edge="end"), ("C10", 1, 1), ("C11", 0, 0)),
    }, "react": feel(("C01", 0, "calm"), ("C01", "shut", "surprise", {"act": "flinch"}), ("C01", "cold", "cold"), ("C10", 0, "cold"), ("C10", "pocket", "focus"), ("C10", "comes", "relief", {"act": "look_down"}), ("C10", "back", "joy"), ("C11", 0, "worry"), ("C11", "dead", "surprise"), ("C11", "just", "joy", {"act": "nod"}))}  # fmt: skip
    cell = {"id": "cell", "type": "battery_cell", "in": "chip", "at": [0, 0, 0], "tracks": {
        "cold": track(("C02", 0, 0.05), w("C02", "degrees", 0.85, edge="end"), ("C03", 1, 0.85), ("C04", 0, 0), ("C05", 1, 0), w("C06", "cold", 0), w("C06", "liquid", 0.85, edge="end"), w("C06", "crawl", 1), ("C09", 1, 1)),
        "use": track(("C02", 0, 1), w("C02", "off", 1), w("C02", "off", 0.12, offset=0.15), ("C03", 1, 0.12), ("C04", 0, 1), w("C08", "shuts", 1), w("C08", "off", 0.1), ("C09", 1, 0.1)),
        "on": track(w("C02", "off", 1), w("C02", "off", 0, offset=0.25), ("C03", 1, 0), ("C04", 0, 1), w("C06", "slow", 1), w("C06", "crawl", 0.5, edge="end"), w("C07", "burst", 0.5), w("C07", "burst", 1, offset=0.25), w("C08", "deliver", 1), w("C08", "phone", 0.7), w("C08", "shuts", 0.7), w("C08", "off", 0), ("C09", 1, 0)),
    }}  # fmt: skip
    m, c = on("man"), on("cell")
    props = [
        man, cell,
        chip("f32", ("C02", 0.02), ("C02", 0.99), "chip", "cell", "phone", [0, -0.47, 0.1], "32\u00b0F", [("C02", 0, 60), w("C02", "degrees", 32, edge="end")], hot_color="#9FB4FF", size=0.047),
        chip("full", ("C03", "still"), ("C03", 0.99), "chip", "cell", "left", [0, 0.72, 0.3], "STILL CHARGED"),
        chip("ion", ("C04", "charged"), ("C04", 0.99), "chip", "cell", "ions", [0, 0.72, 0.3], "CHARGED PARTICLES"),
        chip("pow", ("C05", "power"), ("C05", 0.99), "chip", "cell", "phone", [0, -0.47, 0.1], "POWER ON"),
        chip("slow", ("C06", "crawl"), ("C06", 0.99), "chip", "cell", "ions", [0, 0.72, 0.3], "THEY CRAWL"),
        chip("safe", ("C09", "purpose"), ("C09", 0.99), "chip", "cell", "phone", [0, -0.47, 0.1], "SAFETY SHUTDOWN"),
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
        c("C05", 0, "ions", dist=4.4, elev=4, azim=-18, look_offset=[0, 0.3, 0]),
        c("C05", 0.95, "phone", dist=3.6, elev=3, azim=-8, look_offset=[0, -0.35, 0]),
        c("C06", 0, "ions", dist=2.7, elev=8, azim=28, look_offset=[0.05, 0, 0]),
        c("C06", 0.95, "ions", dist=3.7, elev=6, azim=14, look_offset=[0, 0.15, 0]),
        c("C07", 0, "phone", dist=2.9, elev=2, azim=16, look_offset=[0, -0.12, 0]),
        c("C07", 0.95, "phone", dist=2.5, elev=2, azim=6, look_offset=[0, -0.1, 0]),
        c("C08", 0, "cell", dist=5.4, elev=6, azim=22, look_offset=[0, 0.08, 0]),
        c("C08", 0.95, "phone", dist=3.8, elev=3, azim=2, look_offset=[0, -0.3, 0]),
        c("C09", 0, "phone", dist=3.0, elev=10, azim=-34, look_offset=[0, -0.16, 0]),
        c("C09", 0.95, "phone", dist=3.4, elev=7, azim=-22, look_offset=[0, -0.2, 0]),
        m("C10", 0, "man", dist=4.6, elev=5, azim=-22, look_offset=[0.05, 0.1, 0]),
        m("C10", 0.95, "chest", dist=3.2, elev=4, azim=-8, look_offset=[0, 0.02, 0]),
        m("C11", 0, "head", dist=2.1, elev=3, azim=52, look_offset=[0.06, -0.14, 0], fit=0),
        m("C11", 0.4, "head", dist=2.2, elev=4, azim=48, look_offset=[0.06, -0.14, 0], fit=0),
    ]  # fmt: skip
    return alive(untitled(by_content(film(
        "why-your-phone-dies-in-the-cold", "Why a phone with charge left shuts off outside in winter",
        ["Why Does Your Phone Shut Off in the Cold?", "Your Dead Phone Isn't Empty. It's Cold.", "What Cold Does Inside a Phone Battery"],
        "January is when it happens, and warming the phone in a pocket really does bring it back.",
        vos,
        props, flight,
        {"street": scene("street_snow", "man", 4.2, at=[0, 0, 0]), "chip": scene("circuit", "cell", at=[0, 0, 0])},
        cut(("C01", "street"), *((f"C{i:02d}", "chip") for i in (2, 4, 5, 6, 7, 8, 9)), ("C10", "street"), ("C11", "street")),
        [("C01", "DEAD PHONE?"), ("C02", "TOO COLD"), ("C04", "THE SWIM"), ("C06", "THICK LIQUID"), ("C08", "NO POWER"), ("C09", "ON PURPOSE"), ("C10", "WARM IT UP")],
        [
            ("If your iPhone or iPad gets too hot or too cold", "Apple Support", 2026, "https://support.apple.com/en-us/118431", "org"),
            ("iPhone battery and performance", "Apple Support", 2026, "https://support.apple.com/en-us/101575", "org"),
            ("New electrolyte can help EV batteries withstand the cold", "IEEE Spectrum (P. Patel)", 2023, "https://spectrum.ieee.org/electric-vehicle-range", "org"),
            ("Science 101: Batteries", "Argonne National Laboratory", 2026, "https://www.anl.gov/science-101/batteries", "gov"),
        ],
        [
            ("Apple's lower limit for using an iPhone is 32 degrees Fahrenheit (0 Celsius); below that the device might turn off.", "S1", 32, "°F"),
            ("The loss of battery life in the cold is temporary and returns to normal once the battery warms up.", "S1"),
            ("Freezing temperatures thicken the liquid electrolyte in a lithium-ion battery, so the ions move slower.", "S3"),
            ("In the cold a battery's resistance rises and it might not supply the peak power, which can cause an unexpected shutdown.", "S2"),
            ("As long as lithium ions move between the two sides of the battery, a steady flow of electrons powers the device.", "S4"),
            ("When the battery cannot support the phone, the system shuts down on purpose to preserve its electronic components.", "S2"),
        ],
        ("The battery ran out.", "C08", ["deliver"],
         [("C02", "Why does your phone shut off in the cold", "Below 32 degrees it may switch off"), ("C04", "The charge is still in there", "Charged particles swim through a liquid"), ("C06", "Moving particles give power", "Cold thickens the liquid"), ("C07", "They slow to a crawl", "The phone needs a burst of power")],
         ("C10", "Warm the phone in a pocket and its battery recovers.", "S1")),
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
    )), "C03", "C04", "C05", "C06"), foley=[
        ("C01", "shut", "power_down", {"gain": 0}),
        ("C01", "cold", "shiver", {"gain": -4}),
        ("C02", "off", "power_down", {"gain": 0}),
        ("C04", "swim", "squeeze", {"gain": -8, "dur": 1.0}),
        ("C06", "thickens", "squeeze", {"gain": -5, "dur": 0.9}),
        ("C06", "crawl", "squeeze", {"gain": -6, "dur": 1.0}),
        ("C07", "burst", "power_up", {"gain": -4}),
        ("C08", "shuts", "power_down", {"gain": 1}),
        ("C10", "pocket", "clothes", {"gain": -2}),
        ("C10", "comes", "breath_out", {"gain": -7}),
        ("C11", "dead", "power_up", {"gain": 1}),
    ], skin="#E3B090", hair="#5A3420", shirt="#2F6484")  # fmt: skip


def golf():
    vos = [
        ("hook", "hook", "Why do golf balls have dimples?", 0, (), "dimples"),
        ("setup", "setup", "Without them, your ball would fly only half as far.", 0, ("CL1",), "half"),
        ("setup", "escalate", "Golfers found out by accident: their old, beat-up balls flew farther.", 0, ("CL2",), "beat-up"),
        ("setup", "evidence", "So they started denting the new ones on purpose.", 0, ("CL5",), "on purpose"),
        ("escalate", "evidence", "On a smooth ball, the air breaks away early.", 0, ("CL3",), "early"),
        ("escalate", "mechanism", "That leaves a big wake that drags it back.", 0, ("CL3",), "wake"),
        ("escalate", "rehook", "But dimples stir up the air, so it clings longer.", 0, ("CL3",), "stir"),
        ("escalate", "evidence", "Each one is only a hundredth of an inch deep.", 0, ("CL7",), "hundredth"),
        ("payoff", "answer", "Yet the wake shrinks, and the drag drops by half.", 0, ("CL4",), "half"),
        ("payoff", "rehook", "They do a second job, too: they help lift the ball.", 0, ("CL6",), "lift"),
        ("twist", "takeaway", "So smooth isn't always faster, sometimes rough wins.", 0, ("CL1",), "rough"),
        ("twist", "loop", "Those tiny dents carry it twice as far.", 0, ("CL1",), "dents"),
    ]
    t = clock(vos)
    tee = {"id": "golfer", "type": "golfer", "in": "tee", "at": [0, 0, 0], "tracks": {
        "swing": track(("C01", 0, -0.35), ("C01", 1, -0.35 + t("C01")), ("C12", 0, -0.5), ("C12", 1, -0.35)),
        "waggle": track(("C12", 0, 1), ("C12", 0.8, 1), ("C12", 0.98, 0)),
    }, "react_body": False, "react": feel(("C01", 0, "focus"), ("C01", "dimples", "surprise"), ("C12", 0, "calm"), ("C12", "dents", "doubt"), ("C12", "twice", "joy", {"act": "look_up"}))}  # fmt: skip
    vet = {"id": "vet", "type": "golfer", "in": "old", "ball": "old", "shirt": "#a85f2b", "at": [0, 0, 0], "tracks": {
        "swing": track(("C03", 0, -1.1), ("C03", 2.36 / t("C03"), 1.26), ("C03", 1, -1.1 + t("C03")), ("C04", 0, -1), ("C04", 1, -1)), "waggle": track(("C03", 0, 1), ("C03", 0.22, 0)),
    }, "react_body": False, "react": feel(("C03", 0, "focus"), ("C03", "flew", "surprise"), ("C03", "farther", "joy"))}  # fmt: skip
    fresh = [{"id": f"new{i}", "type": "golf_ball", "bare": True, "in": "old", "at": q, "tracks": {"dimple": track(w("C04", a, 0), w("C04", b, 1, "smooth", edge="end")), "turn": track(("C04", 0, 0.4 * i), ("C04", 1, 0.4 * i + 0.5))}} for i, (q, a, b) in enumerate([([0.9, 0, 0.7], "started", "denting"), ([0.97, 0, 0.66], "new", "ones"), ([0.96, 0, 0.75], "on", "purpose")])]
    shots = {"id": "shots", "type": "golf_flight", "in": ["sky", "sky2", "sky3"], "at": [0, 0, 0], "tracks": {
        "a": track(("C02", 0.02, 0), ("C02", 0.94, 5.21), ("C02", 1, 5.21), ("C10", 0, 0.15), ("C10", 0.95, 5.21), ("C11", 0, 0), ("C11", 0.95, 5.21)),
        "b": track(("C02", 0.02, 0), ("C02", 0.5, 2.73), ("C02", 1, 2.73), ("C10", 0, 0.15), ("C10", 0.5, 2.73), ("C11", 0, 0), ("C11", 0.5, 2.73)),
    }}  # fmt: skip
    ball = {"id": "ball", "type": "golf_ball", "in": "air", "at": [0, 0, 0], "tracks": {
        "dimple": track(("C05", 0, 0), w("C07", "dimples", 0), w("C07", "stir", 1, "smooth", edge="end")),
        "drag": track(w("C06", "leaves", 0), w("C06", "drags", 1, "smooth"), ("C06", 1, 1), ("C07", 0, 0), w("C09", "Yet", 0), w("C09", "shrinks", 1, "smooth", edge="end")),
        "turn": track(("C08", 0, 0), ("C08", 1, 0.7), ("C09", 0, 0)), "air": track(("C05", 0, 1), ("C07", 1, 1), ("C08", 0, 0.3), ("C08", 1, 0.3), ("C09", 0, 1)),
        "wind": track(("C05", 0, 1.6)),
    }}  # fmt: skip
    g, v, s, b, n = on("golfer"), on("vet"), on("shots"), on("ball"), on("new0")
    props = [
        tee, vet, *fresh, shots, ball,
        chip("half", ("C02", "half"), ("C02", 0.99), "sky", "shots", "smooth", [0, 7.5, 0], "SMOOTH: HALF AS FAR"),
        chip("early", ("C05", "breaks"), ("C05", 0.99), "air", "ball", "skin", [0, 0.42, 0], "AIR BREAKS AWAY"),
        chip("wake", ("C06", "big"), ("C06", 0.99), "air", "ball", "wake", [0, 0.62, 0], "BIG WAKE"),
        chip("drag", ("C09", "drag"), ("C09", 0.99), "air", "ball", "wake", [0, 0.62, 0], "DRAG 50%", [w("C09", "drag", 100, edge="end"), w("C09", "half", 50)]),
        chip("lift", ("C10", "lift"), ("C10", 0.99), "sky3", "shots", "mid", [0, 16, 0], "MORE LIFT"),
        chip("deep", ("C08", "hundredth"), ("C08", 0.99), "air", "ball", "ball", [0, 0.42, 0], "0.010 INCH"),
    ]  # fmt: skip
    flight = [
        g("C01", 0, "man", dist=5.2, elev=6, azim=16, look_offset=[0.3, 0.1, 0]),
        g("C01", 0.95, "man", dist=5.4, elev=5, azim=28, look_offset=[0.2, 0.25, 0]),
        s("C02", 0, "mid", dist=86, elev=5, azim=4, look_offset=[0, 2, 0]),
        s("C02", 0.95, "mid", dist=78, elev=9, azim=-5, look_offset=[0, 1, -10]),
        v("C03", 0, "ball", dist=1.15, elev=9, azim=44, look_offset=[-0.04, 0.05, 0]),
        v("C03", 0.36, "ball", dist=1.0, elev=8, azim=50, look_offset=[-0.04, 0.05, 0]),
        v("C03", 0.95, "head", dist=3.0, elev=2, azim=104, look_offset=[0.05, -0.06, 0], fit=0),
        n("C04", 0, "ball", dist=0.62, elev=18, azim=62, look_offset=[0.045, -0.01, 0], fit=0, subject_r=0.045),
        n("C04", 0.95, "ball", dist=0.44, elev=22, azim=46, look_offset=[0.045, -0.012, 0], fit=0, subject_r=0.045),
        b("C05", 0, "ball", dist=5.4, elev=6, azim=66, look_offset=[0, 0, -0.25]),
        b("C05", 0.95, "ball", dist=5.0, elev=5, azim=78, look_offset=[0, 0, -0.35]),
        b("C06", 0.4, "ball", dist=5.2, elev=4, azim=90, look_offset=[0, 0, -0.38]),
        b("C06", 0.95, "ball", dist=5.0, elev=4, azim=98, look_offset=[0, 0, -0.4]),
        b("C07", 0.3, "ball", dist=3.9, elev=10, azim=48, look_offset=[0, -0.03, 0], fit=0),
        b("C07", 0.95, "ball", dist=3.7, elev=12, azim=40, look_offset=[0, -0.03, 0], fit=0),
        b("C08", 0, "ball", dist=3.8, elev=10, azim=36, look_offset=[0, -0.03, 0], fit=0),
        b("C08", 0.95, "ball", dist=3.6, elev=14, azim=24, look_offset=[0, -0.04, 0], fit=0),
        b("C09", 0.35, "ball", dist=5.2, elev=5, azim=84, look_offset=[0, 0, -0.38]),
        b("C09", 0.95, "ball", dist=5.0, elev=5, azim=92, look_offset=[0, 0, -0.4]),
        s("C10", 0, "mid", dist=120, elev=5, azim=26, look_offset=[0, 6, 20]),
        s("C10", 0.95, "mid", dist=128, elev=6, azim=30, look_offset=[0, 6, 14]),
        s("C11", 0, "mid", dist=70, elev=20, azim=-26, look_offset=[0, 0, 10]),
        s("C11", 0.95, "mid", dist=80, elev=16, azim=-14, look_offset=[0, 0, 0]),
        g("C12", 0, "ball", dist=0.8, elev=7, azim=40, look_offset=[-0.03, -0.05, 0], fit=0, subject_r=0.05),
        g("C12", 0.42, "ball", dist=0.7, elev=8, azim=34, look_offset=[-0.03, -0.05, 0], fit=0, subject_r=0.05),
    ]  # fmt: skip
    return alive(untitled(by_content(film(
        "why-golf-balls-have-dimples", "How dents help a golf ball fly farther",
        ["Why Do Golf Balls Have Dimples?", "A Smooth Golf Ball Flies Only Half as Far", "Golfers Found This Secret in Old Balls"],
        "An object everyone knows with a secret on its skin, and a result that sounds backwards.",
        vos,
        props, flight,
        {
            "tee": scene("golf", "golfer", 4.4, at=[0, 0, 0]), "sky": scene("golf", "shots", 30, at=[0, 0, 0]), "sky2": scene("golf", "shots", 30, at=[0, 0, 0]), "sky3": scene("golf", "shots", 30, at=[0, 0, 0]),
            "old": scene("golf", "vet", 4.4, at=[0, 0, 0]), "air": scene("tunnel", "ball", at=[0, 0, 0]),
        },
        cut(("C01", "tee"), ("C02", "sky"), ("C03", "old"), ("C04", "old"), ("C05", "air"), ("C06", "air"), ("C07", "air"), ("C08", "air"), ("C09", "air"), ("C10", "sky3"), ("C11", "sky2"), ("C12", "tee")),
        [("C01", "THE DIMPLES"), ("C02", "HALF AS FAR"), ("C03", "THE CLUE"), ("C05", "SMOOTH BALL"), ("C07", "ADD DIMPLES"), ("C09", "HALF THE DRAG"), ("C10", "SECOND JOB"), ("C11", "ROUGH WINS")],
        [
            ("How do dimples in golf balls affect their flight?", "Scientific American (T. Veilleux & V. Simonds)", 2005, "https://www.scientificamerican.com/article/how-do-dimples-in-golf-ba/", "org"),
            ("Probing question: How do dimples make golf balls travel farther?", "Penn State University (M. Shelton)", 2007, "https://www.psu.edu/news/research/story/probing-question-how-do-dimples-make-golf-balls-travel-farther", "org"),
        ],
        [
            ("A smooth golf ball hit by a professional would travel only about half as far as one with dimples.", "S1"),
            ("Early golfers noticed that old, beat-up balls flew farther than new smooth ones.", "S2"),
            ("Dimples create a thin turbulent layer of air that clings to the ball longer and leaves a smaller wake.", "S1"),
            ("A dimpled ball has about half (50 percent of) the drag of a smooth ball.", "S1", 50, "%"),
            ("After noticing it, golfers began to pit new balls on purpose to improve their games.", "S2"),
            ("Dimples also help with lift: about half of a golf ball's lift comes from its spin and the other half from the dimples.", "S1"),
            ("A golf ball's dimples are about 0.010 inch deep on average.", "S1", 0.010, "inch"),
        ],
        ("Dimples are there for grip or looks.", "C09", ["shrinks", "drag"],
         [("C02", "Why do golf balls have dimples", "Without them it flies half as far"), ("C03", "It flies half as far", "Old, beat-up balls flew farther"), ("C04", "Beat-up balls flew farther", "So golfers dented new balls on purpose"), ("C05", "They dented new balls on purpose", "On a smooth ball the air breaks away early"), ("C07", "The wake drags the ball back", "Dimples stir up the air"), ("C09", "Dimples stir up the air", "The wake shrinks and the drag halves"), ("C10", "The drag drops by half", "Dimples also help lift the ball")],
         ("C11", "Smooth isn't always faster: a rough skin can cut drag.", "S1")),
        [
            ("before_disaster", "GOLF DIMPLES?", "C07", 0.95, "curiosity", "A giant golf ball covered in dimples in smoke streams.", {"zoom": 1.0}),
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
    )), "C03", "C04", "C08", "C12"), foley=[
        ("C01", 1.61 / t("C01"), "golf_hit", {"gain": 1}),
        ("C02", 0.02, "rush", {"gain": -9, "dur": 1.8}),
        ("C03", 2.36 / t("C03"), "golf_hit", {"gain": 1}),
        ("C03", "farther", "whoosh", {"gain": -7}),
        ("C04", "denting", "clank", {"gain": -10}),
        ("C05", "breaks", "whoosh", {"gain": -6}),
        ("C06", "drags", "rush", {"gain": -7, "dur": 1.2}),
        ("C07", "stir", "whoosh", {"gain": -6}),
        ("C10", 0.02, "golf_hit", {"gain": -4}),
        ("C10", "lift", "whoosh", {"gain": -5, "dur": 0.9}),
        ("C11", 0, "golf_hit", {"gain": 0}),
        ("C11", "rough", "cheer", {"gain": -9, "dur": 1.8}),
        ("C12", "twice", "cheer", {"gain": -7, "dur": 1.6}),
    ], skin="#D79A72", hair="#6B4526", shirt="#D24A3A", shorts="#B59668")  # fmt: skip


def mile():
    vos = [
        ("hook", "hook", "Why is the first mile the hardest?", 0, (), "hardest"),
        ("setup", "setup", "Your legs feel heavy, and you can't catch your breath.", 0, ("CL5",), "heavy"),
        ("setup", "evidence", "For about two minutes, your legs run short on oxygen.", 0, ("CL1",), "two minutes"),
        ("setup", "escalate", "Your legs start fast, but your lungs start slow.", 0, ("CL2",), "slow"),
        ("escalate", "mechanism", "So your muscles burn their own stored fuel.", 0, ("CL2",), "stored fuel"),
        ("escalate", "mechanism", "Meanwhile, your heart speeds up and sends them more blood.", 0, ("CL6",), "heart"),
        ("escalate", "rehook", "And no, that doesn't mean you're unfit.", 0, ("CL3",), "unfit"),
        ("payoff", "evidence", "Even trained runners fall behind at the start.", 0, ("CL3",), "trained"),
        ("payoff", "evidence", "They just catch up as much as sixty percent faster.", 0, ("CL7",), "sixty percent"),
        ("payoff", "answer", "Once the oxygen catches up, the same pace feels easier.", 0, ("CL2",), "easier"),
        ("payoff", "evidence", "For many runners, that takes ten to fifteen minutes.", 0, ("CL8",), "ten to fifteen"),
        ("twist", "takeaway", "So begin with a brisk walk or an easy jog.", 0, ("CL4",), "easy jog"),
        ("twist", "loop", "It's not you, it's the start.", 0, ("CL2",), "start"),
    ]
    t, v = clock(vos), 2.7
    man = {"id": "man", "type": "belt_runner", "in": "road", "at": [0, 0, 0], "wind": False, "tracks": {"x": track(("C01", 0, 0), ("C02", 1, v * t("C01", "C02")), ("C13", 0, -v * t("C13")), ("C13", 1, 0))},
        "react": feel(("C01", 0, "focus"), ("C01", "mile", "strain"), ("C01", "hardest", "tired"), ("C02", "heavy", "tired", {"act": "look_down"}), ("C02", "breath", "strain"), ("C13", 0, "tired"), ("C13", "not", "doubt", {"act": "shake"}), ("C13", "start", "joy"))}  # fmt: skip
    slow = {"id": "slow", "type": "belt_runner", "in": "road2", "at": [0, 0, 0], "wind": False, "tracks": {
        "x": track(("C11", 0, -4.4), ("C11", 1, -4.4 + 2.4 * t("C11")), ("C12", 0, -4.4), ("C12", 0.55, -4.4 + 0.55 * 1.0 * t("C12")), ("C12", 1, -4.4 + (0.55 * 1.0 + 0.45 * 2.1) * t("C12"))), "go": track(("C11", 0, 1), ("C11", 1, 1), ("C12", 0, 0.62), w("C12", "or", 0.62), w("C12", "easy", 1, "smooth"))},
        "react": feel(("C11", 0, "strain"), ("C11", "ten", "relief"), ("C11", "minutes", "joy", {"act": "nod"}), ("C12", 0, "calm"), ("C12", "walk", "relief", {"act": "nod"}), ("C12", "jog", "joy"))}  # fmt: skip
    pack = [{"id": f"p{i}", "type": "belt_runner", "in": "race", "at": [x, 0, z], "ph": ph, "shirt": c, "skin": ("#8E5A3E", "#D9A27E", "#5F3B28", "#B9784F", "#E0B08E")[i % 5], "wind": False, "tracks": {"x": track(("C08", 0, -7.0), ("C08", 1, -7.0 + (v + dv * 0.5) * t("C08")), ("C09", 0, -7.0 + (v + dv * 0.5) * t("C08")), ("C09", 0.7, -7.0 + (v + dv * 0.1) * t("C08") + v * 0.7 * t("C09")), ("C09", 1, -7.0 + v * t("C08", "C09")))}, "react": feel(("C08", 0, "focus"), ("C08", "fall", "strain" if i else "worry"), ("C08", "behind", "tired" if dv < 0.3 else "worry"), ("C09", "catch", "focus"), ("C09", "sixty", "joy" if i % 2 == 0 else "relief"))} for i, (x, z, ph, c, dv) in enumerate([(0, 0, 0, "#c9b04a", 0), (-1.0, -1.0, 0.5, "#a85f2b", 0.35), (0.7, -1.9, 0.2, "#3f7a5c", -0.3), (-2.0, -1.6, 1.1, "#8a4256", 0.4), (1.7, -1.1, 0.8, "#4c6a86", -0.25)])]
    body = {"id": "body", "type": "belt_runner", "belt": True, "ghost": True, "in": "lab", "at": [0, 0, 0], "wind": False, "tracks": {
        "x": track(("C03", 0, 0), ("C07", 1, 2.4 * t("C03", "C04", "C05", "C06", "C07")), ("C10", 0, 60), ("C10", 1, 60 + 2.4 * t("C10"))),
        "o2": track(("C03", 0, 0.3), w("C03", "short", 0.3), w("C03", "oxygen", 0.05, "smooth", edge="end"), w("C04", "lungs", 0.05), w("C04", "slow", 0.12), w("C06", "speeds", 0.12), w("C06", "more", 0.4), ("C07", 1, 0.45), w("C10", "oxygen", 0.45), w("C10", "up", 1, "smooth", edge="end")),
        "fuel": track(w("C05", "burn", 1), w("C05", "fuel", 0.35, edge="end"), ("C07", 1, 0.25), ("C10", 0, 0.2)),
    }}  # fmt: skip
    m, q, k, p = on("man"), on("slow"), on("body"), on("p0")
    props = [
        man, slow, *pack, body,
        chip("two", ("C03", 0.04), ("C03", 0.99), "lab", "body", "head", [0, 0.36, 0], "2:00", [("C03", 0.04, 0), w("C03", "minutes", 120, edge="end")]),
        chip("slowair", ("C04", "slow"), ("C04", 0.99), "lab", "body", "head", [0, 0.42, 0], "LUNGS LAG"),
        chip("fuel", ("C05", "stored"), ("C05", 0.99), "lab", "body", "legs", [0.42, 0.3, 0.2], "STORED FUEL"),
        chip("rate", ("C06", "heart"), ("C06", 0.99), "lab", "body", "head", [0, 0.42, 0], "HEART SPEEDS UP"),
        chip("fit", ("C07", "doesn't"), ("C07", 0.99), "lab", "body", "head", [0, 0.42, 0], "NOT UNFIT"),
        chip("fast", ("C09", "sixty"), ("C09", 0.99), "race", "p0", "head", [0, 0.4, 0], "60% FASTER", [w("C09", "catch", 0), w("C09", "sixty", 60, edge="end")]),
        chip("o2", ("C10", "catches"), ("C10", 0.99), "lab", "body", "head", [0, 0.36, 0], "OXYGEN CATCHES UP"),
        chip("settle", ("C11", "takes"), ("C11", 0.99), "road2", "slow", "head", [0, 0.36, 0], "15:00", [w("C11", "takes", 120), w("C11", "fifteen", 900, edge="end")]),
    ]  # fmt: skip
    flight = [
        m("C01", 0, "man", dist=5.6, elev=5, azim=40, look_offset=[0.1, 0.08, 0]),
        m("C01", 0.95, "man", dist=4.6, elev=4, azim=48, look_offset=[0.08, 0.08, 0]),
        m("C02", 0.35, "legs", dist=3.6, elev=5, azim=56, look_offset=[0.05, 0.05, 0]),
        m("C02", 0.95, "head", dist=2.5, elev=2, azim=50, look_offset=[0.08, -0.14, 0], fit=0),
        k("C03", 0, "man", dist=5.4, elev=6, azim=-34, look_offset=[0, 0.05, 0]),
        k("C03", 0.95, "man", dist=4.6, elev=5, azim=-46, look_offset=[0, 0.05, 0]),
        k("C04", 0.3, "chest", dist=2.9, elev=6, azim=-56, look_offset=[0, 0.02, 0]),
        k("C04", 0.99, "chest", dist=2.6, elev=5, azim=-48, look_offset=[0, 0.02, 0]),
        k("C05", 0.42, "legs", dist=2.9, elev=5, azim=38, look_offset=[0, 0.05, 0]),
        k("C05", 0.95, "legs", dist=2.6, elev=5, azim=52, look_offset=[0, 0.05, 0]),
        k("C06", 0.3, "chest", dist=3.1, elev=4, azim=-44, look_offset=[0, 0.12, 0], fit=0),
        k("C06", 0.95, "chest", dist=2.7, elev=4, azim=-34, look_offset=[0, 0.1, 0], fit=0),
        k("C07", 0.35, "man", dist=4.6, elev=4, azim=66, look_offset=[0, 0.1, 0]),
        k("C07", 0.95, "man", dist=4.3, elev=4, azim=76, look_offset=[0, 0.1, 0]),
        p("C08", 0, "man", dist=6.8, elev=7, azim=44, look_offset=[0.1, 0.1, 0]),
        p("C08", 0.95, "man", dist=5.8, elev=5, azim=30, look_offset=[0.1, 0.1, 0]),
        p("C09", 0, "man", dist=5.4, elev=4, azim=24, look_offset=[0.1, 0.12, 0]),
        p("C09", 0.95, "man", dist=4.9, elev=5, azim=34, look_offset=[0.1, 0.1, 0]),
        k("C10", 0, "man", dist=5.2, elev=6, azim=44, look_offset=[0, 0.05, 0]),
        k("C10", 0.95, "man", dist=4.4, elev=5, azim=30, look_offset=[0, 0.05, 0]),
        q("C11", 0, "head", dist=2.4, elev=2, azim=56, look_offset=[0.08, -0.1, 0], fit=0),
        q("C11", 0.95, "man", dist=4.6, elev=4, azim=44, look_offset=[0.1, 0.12, 0]),
        q("C12", 0, "man", dist=5.0, elev=5, azim=22, look_offset=[0.1, 0.1, 0]),
        q("C12", 0.95, "man", dist=5.4, elev=6, azim=34, look_offset=[0.1, 0.1, 0]),
        m("C13", 0, "man", dist=6.6, elev=7, azim=58, look_offset=[0.1, 0.08, 0]),
    ]  # fmt: skip
    return alive(by_content(film(
        "why-the-first-mile-is-the-hardest", "Why the start of a run feels so heavy",
        ["Why Is the First Mile the Hardest?", "Why the Start of Every Run Feels Awful", "Your Legs Start Before Your Lungs Do"],
        "Every runner has asked it, and the answer tells you to start slower.",
        vos,
        props, flight,
        {
            "road": scene("park", "man", 4.6, scale=1, at=[0, 0, 0], **MORNING), "road2": scene("park", "slow", 4.6, scale=1, at=[0, 0, 0], **MORNING),
            "lab": scene("sportlab", "body", at=[0, 0, 0]), "race": scene("stadium", "p0", 6.5, scale=1, at=[-6, 0, -17.4], joggers=0),
        },
        cut(("C01", "road"), ("C03", "lab"), ("C08", "race"), ("C09", "race"), ("C10", "lab"), ("C11", "road2"), ("C12", "road2"), ("C13", "road")),
        [("C01", "MILE ONE"), ("C03", "OXYGEN LAG"), ("C05", "BACKUP FUEL"), ("C06", "HEART RATE UP"), ("C07", "NOT JUST YOU"), ("C10", "CATCHING UP"), ("C11", "HOW LONG?"), ("C12", "START SLOW")],
        [
            ("Why the start of your run feels so difficult", "The Conversation (R. Taylor, Coventry University)", 2026, "https://theconversation.com/why-the-start-of-your-run-feels-so-difficult-291307", "org"),
            ("Oxygen uptake kinetics: implications for endurance running success", "R. L. Hughson & A. Faisal, Journal of Applied Sports Science 1(1)", 2011, "https://journals.ekb.eg/article_84893.html", "journal"),
        ],
        [
            ("At the start of moderate exercise a fit athlete's oxygen uptake takes up to about 2 minutes to reach a steady level.", "S2", 2, "minutes"),
            ("At the start of a run the oxygen system lags behind, so muscles rely on energy already stored inside them.", "S1"),
            ("Trained athletes still start with a lag, but their oxygen uptake rises faster.", "S1"),
            ("A gradual warm-up or a slightly slower start gives the oxygen system time to catch up.", "S1"),
            ("At the start of a run the legs can feel heavy and breathing disproportionately difficult.", "S1"),
            ("As you start running, heart rate rises and blood flow is redirected towards the working muscles.", "S1"),
            ("Trained endurance athletes raise their oxygen uptake about 40 to 60 percent more rapidly than amateurs.", "S1", 60, "%"),
            ("Many runners notice that things settle around 10 to 15 minutes into a run.", "S1", 15, "minutes"),
        ],
        ("You're just out of shape.", "C10", ["easier"],
         [("C03", "Why is the first mile the hardest", "Your legs run short on oxygen"), ("C05", "Your lungs start slow", "Your muscles burn stored fuel"), ("C06", "Your muscles burn stored fuel", "Your heart sends more blood"), ("C08", "It doesn't mean you're unfit", "Trained runners fall behind too"), ("C10", "Trained runners catch up faster", "Once the oxygen catches up, it feels easier"), ("C11", "The same pace feels easier", "It takes ten to fifteen minutes")],
         ("C12", "Start a little slower so your oxygen supply can catch up.", "S1")),
        [
            ("before_disaster", "FIRST MILE?", "C01", 0.5, "recognition", "A morning runner at the very start.", {"zoom": 1.0}),
            ("before_disaster", "NOT JUST YOU", "C08", 0.6, "surprise", "A trained pack going through the same lag."),
            ("big_number", "MINUTES", "C03", 0.7, "curiosity", "How long the oxygen lag lasts.", {"number": "2"}),
        ],
        ("first mile the hardest",
         "Why is the first mile the hardest? Your legs go to full speed right away, but your heart and lungs need a couple of minutes to deliver enough oxygen. Until then your muscles burn fuel stored inside them. Trained runners go through it too, they just catch up faster. Start a little slower and the same pace soon feels easier.",
         "Taylor (2026), The Conversation; Hughson & Faisal (2011), J. Appl. Sports Sci.",
         ["why is the first mile the hardest", "first mile running", "start of a run feels hard", "running warm up", "oxygen debt running", "inside your run", "running science"],
         "How long until your run starts to feel good: one mile, two, or never?",
         "Your legs start before your lungs do.", ["running", "runtok", "firstmile", "learnontiktok"], "One mile, two, or never?", ["Running", "Runners", "Science"]),
        universe="A", series="inside-your-run", narrative="mystery", lead="belt_runner", angles=("search", "story", "curiosity"),
    )), sounds={"lab": "body"}, foley=[
        ("C01", "hardest", "breath_out", {"gain": -2, "dur": 0.8}),
        ("C03", "two", "heart", {"gain": -1}),
        ("C03", "legs", "heart", {"gain": 0}),
        ("C03", "oxygen", "heart", {"gain": 1}),
        ("C04", "lungs", "breath_in", {"gain": -2, "dur": 0.9}),
        ("C05", "burn", "squeeze", {"gain": -6}),
        ("C02", "breath", "breath_in", {"gain": -1, "dur": 0.8}),
        ("C06", "heart", "heart", {"gain": 0}),
        ("C06", "speeds", "heart", {"gain": 1}),
        ("C06", "sends", "heart", {"gain": 1}),
        ("C06", "blood", "heart", {"gain": 2}),
        ("C08", "trained", "cheer", {"gain": -5, "dur": 2.0}),
        ("C10", "catches", "breath_in", {"gain": -2, "dur": 0.8}),
        ("C10", "easier", "breath_out", {"gain": -2, "dur": 0.9}),
        ("C13", "start", "breath_out", {"gain": -5}),
    ], skin="#8E5A3E", hair="#14100E", shirt="#2F6FD0")  # fmt: skip


def treadmill():
    vos = [
        ("hook", "hook", "Why is running on a treadmill easier?", 0, (), "easier"),
        ("setup", "setup", "At a fast pace, a flat road costs as much as a one percent climb.", 0, ("CL1",), "one percent"),
        ("setup", "escalate", "Most people blame the belt, but it doesn't pull your legs.", 0, ("CL3",), "belt"),
        ("escalate", "rehook", "What's missing is something you can't see.", 0, ("CL2",), "can't see"),
        ("escalate", "evidence", "On the road, you shove air aside with every stride.", 0, ("CL2",), "air"),
        ("escalate", "evidence", "And the faster you run, the harder it pushes back.", 0, ("CL4",), "harder"),
        ("payoff", "mechanism", "But in the gym, the air around you stands still.", 0, ("CL2",), "still"),
        ("payoff", "answer", "So that extra work just disappears.", 0, ("CL2",), "disappears"),
        ("payoff", "rehook", "There's a catch, though: no wind means less cooling, too.", 0, ("CL5",), "less cooling"),
        ("twist", "takeaway", "Tilt it one percent, and a fast run matches the road.", 0, ("CL1",), "tilt"),
        ("twist", "loop", "Same legs, same pace, no wind.", 0, ("CL2",), "no wind"),
    ]
    t, v = clock(vos), 2.7
    x4 = -6.0 + v * t("C04", "C05")
    mill = {"id": "mill", "type": "belt_runner", "belt": True, "in": ["gym", "gym2"], "at": [0, 0, 0], "tracks": {
        "x": track(("C01", 0, 0), ("C01", 1, v * t("C01")), ("C03", 0, 20), ("C03", 1, 20 + v * t("C03")), ("C07", 0, 40), ("C10", 1, 40 + v * t("C07", "C08", "C09", "C10")), ("C11", 0, -v * t("C11")), ("C11", 1, 0)),
        "air": track(w("C07", "gym", 0), w("C07", "around", 1), w("C08", "work", 1), w("C08", "disappears", 0, edge="end")),
        "sweat": track(("C08", 1, 0), ("C09", 0, 0.15), w("C09", "wind", 0.3), w("C09", "cooling", 1), ("C09", 1, 1), ("C10", 0, 0)),
        "tilt": track(w("C10", "it", 0), w("C10", "fast", 1, "smooth"), ("C10", 1, 1), ("C11", 0, 0)),
        "level": track(("C10", 0.04, 0), ("C10", 0.14, 1), ("C10", 1, 1), ("C11", 0, 0)),
    }, "react": feel(("C01", 0, "focus"), ("C01", "treadmill", "doubt", {"act": "glance_r"}), ("C01", "easier", "joy"), ("C03", "belt", "worry", {"act": "look_down"}), ("C03", "doesn't", "doubt", {"act": "shake"}), ("C07", 0, "focus"), ("C07", "air", "doubt", {"act": "look_up"}), ("C07", "still", "relief"),
        ("C08", 0, "strain"), ("C08", "just", "surprise"), ("C08", "disappears", "joy"), ("C09", 0, "doubt"), ("C09", "wind", "worry"), ("C09", "less", "tired"), ("C10", 0, "focus"), ("C11", 0, "focus"), ("C11", "no", "relief"), ("C11", "wind", "joy"))}  # fmt: skip
    road = {"id": "road", "type": "belt_runner", "in": "road", "at": [0, 0, 0], "tracks": {
        "x": track(("C02", 0, -5.0), ("C02", 1, -5.0 + v * t("C02")), ("C04", 0, -6.0), ("C05", 1, x4), ("C06", 0, -6.0), ("C06", 0.3, -6.0 + 0.3 * v * t("C06")), ("C06", 0.65, -6.0 + (0.3 * v + 0.35 * 1.2 * v) * t("C06")), ("C06", 1, -6.0 + (0.3 * v + 0.35 * 1.2 * v + 0.35 * 1.45 * v) * t("C06"))),
        "air": track(w("C04", "can't", 0), w("C04", "see", 0.3), w("C05", "shove", 0.3), w("C05", "aside", 0.8), ("C06", 0, 0.6), w("C06", "faster", 0.6), w("C06", "pushes", 1)),
    }, "react": feel(("C02", 0, "focus"), ("C02", "costs", "strain"), ("C02", "climb", "tired"), ("C04", 0, "focus"), ("C04", "missing", "doubt", {"act": "glance_l"}), ("C04", "can't", "worry", {"act": "glance_r"}), ("C05", 0, "focus"), ("C05", "shove", "strain"), ("C05", "stride", "tired"), ("C06", 0, "focus"), ("C06", "faster", "focus"), ("C06", "harder", "strain"), ("C06", "back", "tired"))}  # fmt: skip
    g, r = on("mill"), on("road")
    props = [
        mill, road,
        chip("one", ("C02", "one"), ("C02", 0.99), "road", "road", "head", [0, 0.36, 0], "LIKE A 1% CLIMB"),
        chip("belt", ("C03", "doesn't"), ("C03", 0.99), "gym", "mill", "legs", [0, 0.02, -0.5], "NOT THE BELT", size=0.036),
        chip("air", ("C05", "shove"), ("C05", 0.99), "road", "road", "head", [0, 0.36, 0], "PUSHING AIR"),
        chip("still", ("C07", "still"), ("C07", 0.99), "gym", "mill", "head", [0, 0.36, 0], "STILL AIR"),
        chip("push", ("C06", "harder"), ("C06", 0.99), "road", "road", "head", [0, 0.36, 0], "MORE DRAG"),
        chip("hot", ("C09", "less"), ("C09", 0.99), "gym", "mill", "head", [0, 0.36, 0], "LESS COOLING"),
        chip("tilt", ("C10", "it"), ("C10", 0.99), "gym2", "mill", "deck", [0, 0.3, -0.16], "TILT 1.0%", [w("C10", "it", 0), w("C10", "fast", 1, "smooth")]),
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
        r("C06", 0, "man", dist=5.6, elev=5, azim=60, look_offset=[0.1, 0.1, 0]),
        r("C06", 0.95, "man", dist=4.6, elev=4, azim=70, look_offset=[0.1, 0.12, 0]),
        g("C07", 0, "man", dist=5.0, elev=5, azim=-50, look_offset=[0, 0.08, 0]),
        g("C07", 0.95, "man", dist=4.6, elev=5, azim=-38, look_offset=[0, 0.08, 0]),
        g("C08", 0.4, "man", dist=4.2, elev=4, azim=-16, look_offset=[0, 0.14, 0]),
        g("C08", 0.95, "head", dist=2.4, elev=2, azim=-22, look_offset=[0, -0.08, 0], fit=0),
        g("C09", 0, "head", dist=2.5, elev=2, azim=24, look_offset=[0, -0.06, 0], fit=0),
        g("C09", 0.95, "head", dist=2.2, elev=2, azim=16, look_offset=[0, -0.04, 0], fit=0),
        g("C10", 0, "deck", dist=2.2, elev=5, azim=70, look_offset=[-0.1, 0.12, 0.0], fit=0),
        g("C10", 0.36, "deck", dist=1.9, elev=4, azim=74, look_offset=[-0.1, 0.12, 0.0], fit=0),
        g("C10", 0.95, "man", dist=5.0, elev=5, azim=56, look_offset=[0, 0.08, 0]),
        g("C11", 0, "man", dist=6.2, elev=7, azim=18, look_offset=[0, 0.08, 0]),
    ]  # fmt: skip
    return alive(untitled(by_content(film(
        "why-running-on-a-treadmill-is-easier", "Why the same pace costs less on a treadmill",
        ["Why Is Running on a Treadmill Easier?", "It's Not the Belt That Makes It Easier", "What the Treadmill Takes Away"],
        "Everyone who runs in winter wonders about it, and most people blame the belt.",
        vos,
        props, flight,
        {"gym": scene("gym", "mill", 3.6), "gym2": scene("gym", "mill", 3.6), "road": scene("riverside", "road", 4.6, at=[0, 0, 0])},
        cut(("C01", "gym"), ("C02", "road"), ("C03", "gym"), ("C04", "road"), ("C06", "road"), ("C07", "gym"), ("C09", "gym"), ("C10", "gym2"), ("C11", "gym")),
        [("C01", "THE TREADMILL"), ("C02", "THE ROAD"), ("C03", "NOT THE BELT"), ("C04", "THE AIR"), ("C07", "IN THE GYM"), ("C09", "THE CATCH"), ("C10", "TILT IT")],
        [
            ("A 1% treadmill grade most accurately reflects the energetic cost of outdoor running", "Journal of Sports Sciences 14:321 (A. M. Jones & J. H. Doust)", 1996, "https://pubmed.ncbi.nlm.nih.gov/8887211/", "journal"),
            ("Is Motorized Treadmill Running Biomechanically Comparable to Overground Running?", "Sports Medicine 50:785 (B. Van Hooren et al.)", 2020, "https://pmc.ncbi.nlm.nih.gov/articles/PMC7069922/", "journal"),
            ("The effects of a systematic increase in relative humidity on responses during prolonged running in the heat", "Temperature 3:455 (A. M. Che Muhamed et al.)", 2016, "https://pmc.ncbi.nlm.nih.gov/articles/PMC5079215/", "journal"),
        ],
        [
            ("Running on a treadmill set to a 1 percent grade costs the same energy as running outdoors on the flat at 2.92 to 5.0 meters per second.", "S1", 1, "%"),
            ("Indoors at the same speed, the lack of air resistance lowers the energy cost compared with running outside.", "S1"),
            ("On a belt that moves at a constant speed, treadmill running is mechanically similar to running over ground; air drag is the difference.", "S2"),
            ("Air resistance rises with running speed, and rises more when the body moves through the air over ground.", "S2"),
            ("A runner moving outdoors gets substantial cooling from the airflow; without that airflow the cooling is lost.", "S3"),
        ],
        ("The moving belt does part of the work.", "C08", ["extra", "disappears"],
         [("C02", "Why is a treadmill easier", "The road costs like a 1 percent climb"), ("C03", "The road costs like a 1 percent climb", "It's not the belt"), ("C04", "It's not the belt", "The missing piece is invisible"), ("C05", "Something you can't see", "You shove air aside with every stride"), ("C07", "Air pushes back harder the faster you go", "In the gym the air stands still"), ("C09", "The extra work disappears", "No wind also means less cooling")],
         ("C10", "Set a treadmill to one percent for faster runs.", "S1")),
        [
            ("before_disaster", "TREADMILL RUNNING EASIER?", "C01", 0.5, "recognition", "A runner on a gym treadmill.", {"zoom": 1.0}),
            ("before_disaster", "NOT THE BELT", "C05", 0.7, "surprise", "Air streaming around a runner outside."),
            ("big_number", "TILT", "C10", 0.8, "curiosity", "The tiny tilt that brings the road back.", {"number": "1%"}),
        ],
        ("running on a treadmill easier",
         "Why is running on a treadmill easier? It isn't the belt. Outside, you spend energy pushing air out of the way. On a treadmill you stay in place, so that work disappears. In a study of trained runners, a one percent tilt made the treadmill cost the same as a flat road. At an easy jog the difference is small.",
         "Jones & Doust (1996), Journal of Sports Sciences 14:321.",
         ["why is running on a treadmill easier", "treadmill vs outside running", "treadmill 1 percent incline", "treadmill running", "running science", "inside your run", "air resistance running"],
         "Winter choice: treadmill or freezing road?",
         "It's not the belt. It's something you can't see.", ["running", "treadmill", "runtok", "learnontiktok"], "Treadmill or road?", ["Running", "Treadmill", "Science"]),
        universe="A", series="inside-your-run", narrative="mystery", lead="belt_runner", angles=("search", "contrast", "curiosity"),
    )), "C03", "C09", "C10"), foley=[
        ("C01", "easier", "breath_out", {"gain": -7}),
        ("C02", "climb", "breath_out", {"gain": -4}),
        ("C03", "belt", "whoosh", {"gain": -6}),
        ("C04", "missing", "rush", {"gain": -7, "dur": 1.6}),
        ("C05", "shove", "whoosh", {"gain": -2, "dur": 0.7}),
        ("C05", "aside", "rush", {"gain": -4, "dur": 1.4}),
        ("C06", "faster", "whoosh", {"gain": -4}),
        ("C06", "pushes", "rush", {"gain": -2, "dur": 1.2}),
        ("C09", "less", "breath_out", {"gain": -1, "dur": 0.9}),
        ("C08", "disappears", "breath_out", {"gain": -3, "dur": 0.9}),
        ("C10", "it", "ding", {"gain": -12}),
        ("C10", "fast", "whoosh", {"gain": -6}),
        ("C11", "wind", "breath_out", {"gain": -5}),
    ], skin="#C98A64", hair="#2B1D15", shirt="#2F8F8B")  # fmt: skip


VIDEOS = {"elevator": elevator, "veins": veins, "rain": rain, "phone": phone, "golf": golf, "mile": mile, "treadmill": treadmill}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--only", choices=tuple(VIDEOS))
    a = ap.parse_args(argv)
    from scripts import closeup_cuts  # noqa: PLC0415 — bảng cắt cận cảnh D-051 dùng chung cho cả ba tuần

    for name, fn in VIDEOS.items():
        if a.only in (None, name):
            sb = closeup_cuts.apply(fn())
            p = os.path.join(ROOT, "projects", sb["slug"], "storyboard.json")
            os.makedirs(os.path.dirname(p), exist_ok=True)
            save_json(p, sb)
            print(p)


if __name__ == "__main__":
    main()
