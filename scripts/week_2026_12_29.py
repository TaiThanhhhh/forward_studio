"""Kịch bản 5 video mới của tuần 29/12/2026 – 04/01/2027 (look minimal-studio, một cú máy liền, D-041).

  python scripts/week_2026_12_29.py [--only hammer|skydive|gains|habit|downhill]   # ghi projects/<slug>/storyboard.json
Số trên hình phải có trong `claims` (linter chặn nếu lệch); nguồn đã kiểm ghi ở `sources`.
"""

import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from scripts.sample_minimal_studio import at, base, during, publish, take_shot  # noqa: E402
from vidlib.common import ROOT, save_json  # noqa: E402

CHIP = {"size": 0.042}
BOLD = {"weight": 2.4}  # mũi tên lực trên nền trời sáng: nét dày hơn mặc định


def track(*keys):
    """Mốc của một bộ đếm trong sa bàn: (cảnh, u, giá trị[, easing lib/motion]); không ghi easing = chạy đều."""
    return [k if isinstance(k, dict) else {"shot": k[0], "u": k[1], "v": k[2], **({"ease": k[3]} if len(k) > 3 else {})} for k in keys]


def reset(sid, u, old, new):
    """Quay lại từ đầu = cắt nhảy trong nửa frame, đặt lúc vật NGOÀI khung hình (không vật nào bay lên hay chạy lùi trước mắt)."""
    return (sid, u, old), (sid, u + 0.004, new)


def world(props, flight, halo_of, **kw):
    return {
        "set": "black",
        "floor": {"y": -0.2, "radius": 13},
        "halo_of": halo_of,
        "props": props,
        "flight": [{"fov": 30, **k} for k in flight],
        "shadow_ext": 5.2,
        **kw,
    }


def loop(flight):
    """Mốc cuối = mốc đầu để video lặp không thấy vết nối."""
    last = max(int(k["shot"][1:]) for k in flight) if flight[-1]["shot"] == "C01" else int(flight[-1]["shot"][1:])
    return [*flight, {**flight[0], "shot": f"C{last:02d}", "u": 1}]


def cuts(**where):
    """C01="moon", C04="museum": từ cảnh đó trở đi chuyện diễn ra ở nơi khác (cắt cảnh); nơi khai trong `scenes`."""
    return [{"shot": s, "scene": n} for s, n in where.items()]


def claim(cid, text, source, value=None, unit=None):
    num = {"value": value, "unit": unit} if value is not None else {}
    return {"id": cid, "text": text, **num, "source": source, "status": "established", "tier": "A"}


def source(sid, title, publisher, year, url, kind="paper"):
    return {"id": sid, "title": title, "publisher": publisher, "year": year, "url": url, "kind": kind}


def thumb(tid, arch, text, sid, u, emotion, why, **kw):
    return {"id": tid, "archetype": arch, "text": text, "frame": {"shot": sid, "u": u}, "emotion": emotion, "why": why, **kw}


MOON, TUBE = [-1.95, 0, 0], [0.3, 0, -3.1]  # hai sa bàn đặt chéo theo chiều sâu
BOOK = [1.62, 0, -2.75]
LAB, GYM, RIG = {"in": "museum"}, {"in": "gym"}, {"in": "lab"}
PARK, HILL, STAIR, SKY = {"in": "park"}, {"in": "trail"}, {"in": "stairs"}, {"in": "sky"}


def hammer():
    moon = {
        "id": "moon",
        "type": "moon_drop",
        "in": "moon",
        "bare": True,
        "at": MOON,
        "tracks": {
            "t": track(
                ("C01", 0, 0.18),
                ("C01", 0.5, 1.4),
                *reset("C02", 0.42, 2.4, -0.3),
                ("C03", 0.18, 0),
                ("C03", 0.7, 1.3),
                *reset("C05", 0.5, 3.0, -0.3),
                ("C10", 0.9, -0.05),
                ("C10", 1, 0.18),
            )
        },
    }
    tube = {
        "id": "tube",
        "type": "air_tube",
        "in": "museum",
        "at": TUBE,
        "tracks": {
            "t": track(
                ("C04", 0.5, -0.15),
                ("C04", 0.6, 0),
                ("C05", 1, 2.1),
                ("C06", 0, 0.12),
                ("C06", 1, 0.3),
                ("C07", 0.8, 0.66),
                ("C07", 1, 0.78),
                ("C08", 0, -0.1),
                ("C08", 0.57, -0.1),
                ("C08", 0.6, 0),
                ("C08", 0.85, 0.64),
                ("C09", 0.3, 1.4),
            ),
            "air": track(("C08", 0.08, 1), ("C08", 0.4, 0, "smooth")),
        },
    }
    book = {
        "id": "book",
        "type": "book_drop",
        "in": "home",
        "hands": True,
        "at": BOOK,
        "tracks": {"t": track(("C09", 0.66, -0.1), ("C09", 0.68, 0), ("C09", 0.94, 0.88))},
    }
    props = [
        moon,
        tube,
        book,
        during("apollo", "label_chip", ("C02", 0.3, "C03", 0.05), **{"in": "moon"}, of="moon", index="astro", anchor_offset=[0, 1.05, 0], text="APOLLO 15, 1971", side="up", **CHIP),
        during("push_f", "arrow_thin", ("C06", 0.35, "C07", 0.04), **LAB, of="tube", index="feather", anchor_offset=[0, 0.06, 0], dir=[0, 1, 0], len=0.42, color="mean_a"),
        during("push_h", "arrow_thin", ("C06", 0.45, "C07", 0.04), **LAB, of="tube", index="hammer", anchor_offset=[0, 0.06, 0], dir=[0, 1, 0], len=0.42, color="mean_a"),
    ]  # fmt: skip
    tx, _, tz = TUBE
    drop = {"fit": 0, "subject": "moon", "of": "moon", "index": "astro"}  # lấy trọn phi hành gia, búa và lông rơi hết đường trên phụ đề
    flight = loop(
        [
            at("C01", 0, **drop, look_offset=[0, -0.29, 0], dist=7.2, elev=5, azim=10),
            at("C01", 0.75, **drop, look_offset=[0, -0.29, 0], dist=7.0, elev=7, azim=-14),
            at("C02", 0.4, fit=0, of="moon", index="helmet", look_offset=[0, 0.01, 0], dist=2.15, elev=3, azim=-24),
            at("C02", 0.52, fit=0, of="moon", index="helmet", look_offset=[0, 0.01, 0], dist=2.25, elev=3, azim=-27),
            at("C02", 0.95, **drop, subject_index="helmet", look_offset=[0, -0.29, 0], dist=7.4, elev=8, azim=-32),
            at("C03", 0.2, **drop, look_offset=[0, -0.29, 0], dist=7.2, elev=6, azim=-18),
            at("C03", 0.8, **drop, look_offset=[0, -0.29, 0], dist=7.0, elev=9, azim=2),
            at("C04", 0, subject="tube", look=[tx, 1.05, tz], dist=9.4, elev=11, azim=-30),
            at("C04", 0.8, subject="tube", look=[tx, 1.1, tz], dist=7.6, elev=9, azim=-14),
            at("C05", 0.95, subject="tube", look=[tx, 1.1, tz], dist=6.9, elev=7, azim=8),
            at("C06", 0, of="tube", index="mid", look_offset=[0, 0.12, 0], dist=2.9, elev=0, azim=10),
            at("C06", 0.95, of="tube", index="mid", look_offset=[0, 0.12, 0], dist=3.0, elev=3, azim=26),
            at("C07", 0.85, subject="tube", subject_index="mid", look=[tx, 1.1, tz], dist=7.0, elev=7, azim=10),
            at("C08", 0, fit=0, subject="tube", subject_index="gauge", of="tube", index="gauge", look_offset=[0.0, -0.05, 0], dist=1.15, elev=12, azim=16),
            at("C08", 0.36, fit=0, subject="tube", subject_index="gauge", of="tube", index="gauge", look_offset=[0.0, -0.05, 0], dist=1.3, elev=12, azim=13),
            at("C08", 0.5, subject="tube", look=[tx, 1.1, tz], dist=7.6, elev=7, azim=-4),
            at("C08", 0.92, subject="tube", look=[tx, 1.0, tz], dist=7.0, elev=8, azim=-2),
            at("C09", 0, subject="book", look=[BOOK[0], 0.95, BOOK[2] - 0.2], dist=6.2, elev=8, azim=24),
            at("C09", 0.6, subject="book", look=[BOOK[0], 0.92, BOOK[2] - 0.1], dist=4.6, elev=8, azim=10),
            at("C09", 0.95, subject="book", look=[BOOK[0], 0.62, BOOK[2]], dist=4.3, elev=15, azim=0),
            at("C10", 0, **drop, look_offset=[0, 0.1, 0], dist=9.5, elev=9, azim=-22),
            at("C10", 0.6, **drop, look_offset=[0, -0.29, 0], dist=7.5, elev=8, azim=-4),
        ]
    )
    sb = base(
        "why-a-hammer-and-feather-fall-together",
        "Why a hammer and a feather fall together without air",
        "Why a Hammer and Feather Fall Together",
        "Why does this feather fall as fast as a hammer?",
        narrative="versus",
        story={"lead": "moon_drop", "world": "studio", "places": ["studio"]},
    )
    sb["takes"] = {
        "T1": world(
            props,
            flight,
            "moon",
            scenes={
                "moon": {"env": {"kind": "moon", "at": MOON}, "halo_of": "moon"},
                "museum": {"env": {"kind": "museum"}, "halo_of": "tube"},
                "home": {"env": {"kind": "home", "spot": "rug", "at": BOOK}, "halo_of": "book"},
            },
            cuts=cuts(C01="moon", C04="museum", C06="museum", C08="museum", C09="home", C10="moon"),
        )
    }
    sb["story_hud"]["steps"] = [
        {"shot": "C01", "text": "THE MOON DROP"},
        {"shot": "C04", "text": "ON EARTH, WITH AIR"},
        {"shot": "C06", "text": "AIR PUSHES BACK"},
        {"shot": "C08", "text": "NO AIR"},
        {"shot": "C09", "text": "TRY IT"},
    ]
    sb["sources"] = [
        source("S1", "The Apollo 15 Hammer-Feather Drop", "NASA NSSDC", 1971, "https://nssdc.gsfc.nasa.gov/planetary/lunar/apollo_15_feather_drop.html", "gov"),
        source("S2", "Apollo 15 Hammer-Feather Drop", "NASA Science", 1971, "https://science.nasa.gov/resource/the-apollo-15-hammer-feather-drop/", "gov"),
        source("S3", "Book and Paper Drop (1C20.11)", "Simon Fraser University Physics", 2020, "https://www.sfu.ca/physics/demos/demos-experiments/book-paper-surrey.html", "edu"),
    ]  # fmt: skip
    sb["claims"] = [
        claim("CL1", "In 1971, Apollo 15 commander David Scott dropped a hammer and a feather on the Moon and they hit the ground together.", "S1", 1971, "year"),
        claim("CL2", "With almost no atmosphere, both objects fell at the same rate; mass did not matter.", "S2"),
        claim("CL3", "A sheet of paper lying on top of a book falls at the same rate as the book, because the book pushes the air out of the way.", "S3"),
    ]  # fmt: skip
    sb["question_arc"] = {
        "question": "Do heavier things fall faster?",
        "wrong_guess": "Heavy things just fall faster.",
        "answer_shot": "C08",
        "answer_keywords": ["pump the air out", "together again"],
        "micro": [
            {"shot": "C03", "closes": "Why does this feather fall as fast as a hammer", "opens": "They hit the dust at the same moment"},
            {"shot": "C04", "closes": "They hit the dust at the same moment", "opens": "But on Earth, the feather loses badly"},
            {"shot": "C06", "closes": "Heavy things fall faster", "opens": "But it's the air"},
        ],
        "takeaway": {"shot": "C09", "text": "Lay a sheet of paper on a book and drop both: they land together.", "source": "S3"},
    }  # fmt: skip
    sb["thumbnail"] = {
        "variants": [
            thumb("T1", "before_disaster", "FEATHER VS HAMMER", "C03", 0.27, "curiosity", "Two objects, one obvious but wrong answer.", zoom=1.35, focus=[0.5, 0.45]),
            thumb("T2", "before_disaster", "SAME SPEED", "C01", 0.3, "disbelief", "A feather keeping up with a hammer looks wrong.", zoom=1.0),
            thumb("T3", "big_number", "ON THE MOON", "C02", 0.7, "surprise", "A real test from 1971.", number="1971", zoom=1.0),
        ]
    }  # fmt: skip
    sb["publish"] = publish(
        "hammer and feather",
        ["Why a Hammer and Feather Fall Together", "Do Heavy Things Really Fall Faster?", "This Feather Kept Up With a Hammer"],
        ["search", "curiosity", "story"],
        "Names the famous experiment people search for, and the video answers why.",
        "Drop a hammer and feather on the Moon, and they land together. Here on Earth, they don't. The difference isn't weight, it's air. Try the book and paper test at home.",
        "NASA NSSDC, The Apollo 15 Hammer-Feather Drop; NASA Science; Simon Fraser University Physics, Book and Paper Drop.",
        ["hammer and feather", "hammer feather drop moon", "apollo 15 hammer feather", "do heavier objects fall faster", "free fall", "air resistance", "gravity", "everyday physics"],
        "Did you try the book and paper drop? Tell me what happened.",
        "A feather that keeps up with a hammer. The trick is what's missing.",
        ["physics", "moon", "gravity", "learnontiktok"],
        "do heavier things fall faster",
        "What did you think would land first?",
        ["Physics", "Moon", "Gravity"],
    )  # fmt: skip
    sb["shots"] = [
        take_shot("C01", "hook", "hook", "Why does this feather fall as fast as a hammer?", 2.8, anchor="feather"),
        take_shot("C02", "setup", "setup", "In nineteen seventy-one, an astronaut dropped both on the Moon.", 3.7, ["CL1"], "Moon"),
        take_shot("C03", "setup", "evidence", "They hit the dust at the same moment.", 2.7, ["CL1"], "same"),
        take_shot("C04", "escalate", "rehook", "But on Earth, the feather loses badly.", 2.7, anchor="loses"),
        take_shot("C05", "escalate", "escalate", "You'd guess heavy things fall faster.", 2.5, anchor="heavy"),
        take_shot("C06", "escalate", "mechanism", "But it's the air, pushing back on both.", 2.8, ["CL2"], "air"),
        take_shot("C07", "escalate", "mechanism", "The hammer shoves through, but the feather can't.", 3.0, ["CL2"], "through"),
        take_shot("C08", "payoff", "answer", "Pump the air out, and they land together again.", 3.4, ["CL2"], "together"),
        take_shot("C09", "twist", "takeaway", "Try it: put paper on a book, then drop both.", 3.4, ["CL3"], "drop"),
        take_shot("C10", "twist", "loop", "The feather wasn't slow, just stuck in the air.", 3.1, anchor="slow"),
    ]
    return sb


def skydive():
    pair = {
        "id": "pair",
        "type": "freefall_pair",
        "streaks": 40,
        "streak_opacity": 0.24,
        "far_opacity": 0.05,
        "in": "sky",
        "at": [0, 0, 0],
        "tracks": {
            "pose": track(("C01", 0.12, 0), ("C01", 0.5, 1, "smooth"), *reset("C03", 0.2, 1, 0), ("C05", 0.25, 0), ("C05", 0.8, 1, "smooth"), *reset("C09", 0.5, 1, 0)),
            "vb": track(("C01", 0.15, 120), ("C01", 0.9, 180, "smooth"), *reset("C03", 0.2, 180, 120), ("C05", 0.45, 120), ("C06", 0.85, 180, "smooth"), ("C07", 0.05, 180), ("C07", 0.6, 330, "smooth"), *reset("C08", 0.05, 330, 128), ("C08", 0.95, 150), *reset("C09", 0.5, 150, 120)),
            "slow": track(("C01", 0, 0.045), ("C01", 0.9, 0.045), ("C02", 0.4, 0.07), ("C05", 0.3, 0.07), ("C05", 0.8, 0.035), ("C06", 0.9, 0.035), ("C07", 0.5, 0.06), *reset("C08", 0.05, 0.06, 0.03), *reset("C09", 0.5, 0.03, 0.07)),
            "lock": track(*reset("C03", 0.2, 0, 1), *reset("C09", 0.5, 1, 0)),
            "scene": track(*reset("C03", 0.2, 0, 1), *reset("C08", 0.05, 1, 2), *reset("C09", 0.5, 2, 3)),
        },
    }  # fmt: skip
    rider = {
        "id": "rider",
        "type": "wind_rider",
        "in": "tunnel",
        "at": [0, 0, 0],
        "tracks": {"tuck": track(("C09", 0.42, 0), ("C09", 0.72, 1, "smooth")), "v": track(("C09", 0, 20))},
    }
    ba, bb = {"of": "pair", "index": "a"}, {"of": "pair", "index": "b"}
    props = [
        pair,
        rider,
        during("v120", "label_chip", ("C02", 0.35, "C03", 0.06), **ba, **SKY, anchor_offset=[0, 0.75, 0], text="120 MPH", side="up", **CHIP),
        during("pull", "arrow_thin", ("C03", 0.1, "C04", 0.05), **ba, **SKY, anchor_offset=[0, -0.3, 0], dir=[0, -1, 0], len=0.75, **BOLD, color="accent"),
        during("push", "arrow_thin", ("C03", 0.02, "C04", 0.05), **ba, **SKY, anchor_offset=[0, 0.3, 0], dir=[0, 1, 0], len=0.75, **BOLD, color="mean_a"),
        during("wide", "aperture_ring", ("C08", 0.3, "C09", 0.02), **ba, **SKY, anchor_offset=[0, -0.35, 0], axis=[0, 1, 0], r=0.74, color="mean_a"),
        during("slim", "aperture_ring", ("C08", 0.42, "C09", 0.02), **bb, **SKY, anchor_offset=[0, -1.0, 0], axis=[0, 1, 0], r=0.29, color="accent"),
        during("v180", "label_chip", ("C06", 0.5, "C07", 0.12), **bb, **SKY, anchor_offset=[0, 1.0, 0], text="UP TO 180 MPH", side="up", offset=[-3, 0], **CHIP),
        during("v330", "label_chip", ("C07", 0.4, "C07", 0.97), **bb, **SKY, anchor_offset=[0, 1.0, 0], text="330+ MPH", side="up", offset=[-3, 0], **CHIP),
    ]  # fmt: skip
    flight = loop(
        [
            at("C01", 0, subject="pair", look=[0, -0.1, 0], dist=8.6, elev=46, azim=52),
            at("C01", 0.75, fit=0, subject="pair", subject_index="b", look=[0.04, -0.45, -0.14], dist=8.6, elev=36, azim=38),
            at("C02", 0.55, fit=0, subject="pair", subject_index="a", **ba, look_offset=[0, 0.22, 0], dist=5.7, elev=10, azim=20),
            at("C03", 0.6, subject="pair", subject_index="a", **ba, look_offset=[0, 0.05, 0], dist=5.6, elev=5, azim=-14),
            at("C04", 0.7, subject="pair", look=[0, 0.0, 0], dist=8.8, elev=16, azim=-54),
            at("C05", 0.65, fit=0, subject="pair", subject_index="b", **bb, look_offset=[0, -0.05, 0], dist=6.6, elev=10, azim=-10),
            at("C06", 0.65, fit=0, subject="pair", subject_index="b", **bb, look_offset=[0, -0.05, 0], dist=6.6, elev=4, azim=22),
            at("C07", 0.55, fit=0, subject="pair", subject_index="b", **bb, look_offset=[0, -0.05, 0], dist=6.4, elev=-8, azim=46),
            at("C08", 0.06, fit=0, subject="pair", subject_index="b", **bb, look_offset=[0, -0.05, 0], dist=6.6, elev=-2, azim=56),
            at("C08", 0.55, fit=0, subject="pair", subject_index="b", look=[-0.06, -0.24, -0.03], dist=11, elev=20, azim=64),
            at("C08", 1, fit=0, subject="pair", subject_index="b", look=[-0.06, 0.08, -0.03], dist=11.8, elev=20, azim=68),  # người nằm sấp trôi lên: máy lên theo, chừa tiêu đề
            at("C09", 0, subject="rider", look=[0, 1.05, 0], dist=7.2, elev=12, azim=80),
            at("C09", 0.95, subject="rider", look=[0, 1.0, 0], dist=5.9, elev=8, azim=54),
            at("C10", 0, subject="pair", look=[0, -0.1, 0], dist=10.5, elev=34, azim=78),
        ]
    )  # fmt: skip
    sb = base(
        "how-fast-do-skydivers-fall",
        "How fast skydivers fall and why head first is faster",
        "How Fast Do Skydivers Fall? It Depends on This",
        "How do you fall faster without gaining weight?",
        narrative="mystery",
        story={"lead": "freefall_pair", "world": "studio", "places": ["studio"]},
    )
    sb["takes"] = {"T1": world(props, flight, "pair", floor={"show": False}, scenes={"sky": {"env": {"kind": "skyfall"}, "halo_of": "pair"}, "tunnel": {"env": {"kind": "tunnel"}, "halo_of": "rider"}}, cuts=cuts(C01="sky", C09="tunnel", C10="sky"))}
    sb["story_hud"]["steps"] = [
        {"shot": "C01", "text": "FREE FALL"},
        {"shot": "C02", "text": "BELLY DOWN"},
        {"shot": "C05", "text": "HEAD DOWN"},
        {"shot": "C07", "text": "THE FASTEST"},
        {"shot": "C08", "text": "SAME WEIGHT"},
        {"shot": "C09", "text": "TRY IT"},
    ]
    sb["sources"] = [
        source("S1", "Speed Skydiving: how it works", "World Air Sports Federation (FAI)", 2025, "https://www-2025.fai.org/node/204481", "org"),
        source("S2", "Speed skydiving", "Wikipedia", 2025, "https://en.wikipedia.org/wiki/Speed_skydiving", "encyclopedia"),
        source("S3", "Skydiving records", "FAI International Skydiving Commission", 2025, "https://www.fai.org/page/isc-records", "org"),
    ]  # fmt: skip
    sb["claims"] = [
        claim("CL1", "In a belly-to-earth position, terminal velocity is about 120 mph (200 km/h).", "S1", 120, "mph"),
        claim("CL2", "In a stable head-down position, skydivers reach about 150 to 180 mph (240 to 290 km/h).", "S2", 180, "mph"),
        claim("CL3", "Speed skydivers in a streamlined head-down position pass 330 mph; the world record is above 345 mph.", "S3", 330, "mph"),
        claim("CL4", "At terminal velocity, air drag balances weight; a smaller frontal area gives less drag at the same speed.", "S2"),
    ]  # fmt: skip
    sb["question_arc"] = {
        "question": "How do you fall faster without gaining weight?",
        "wrong_guess": "You'd need more weight.",
        "answer_shot": "C08",
        "answer_keywords": ["smaller", "shape"],
        "micro": [
            {"shot": "C03", "closes": "Belly down, they top out near one hundred twenty", "opens": "Air pushes up as hard as gravity pulls"},
            {"shot": "C05", "closes": "You'd think you'd need more weight", "opens": "But watch them tip head down"},
            {"shot": "C07", "closes": "They speed up again", "opens": "The fastest pass three hundred thirty"},
        ],
        "takeaway": {"shot": "C09", "text": "On a bike, tuck in and the wind pushes less on you.", "source": "S2"},
    }  # fmt: skip
    sb["thumbnail"] = {
        "variants": [
            thumb("T1", "before_disaster", "FALL FASTER", "C01", 0.35, "thrill", "A diver tipping toward the ground stops the scroll.", zoom=1.0),
            thumb("T2", "vs", "WHO FALLS FASTER?", "C08", 0.6, "curiosity", "Two bodies, two shapes, one question.", zoom=1.0),
            thumb("T3", "big_number", "FALLING AT", "C06", 0.8, "surprise", "A speed people can picture.", number="180 MPH", zoom=1.0),
        ]
    }  # fmt: skip
    sb["publish"] = publish(
        "how fast do skydivers fall",
        ["How Fast Do Skydivers Fall? It Depends on This", "Skydivers Fall Faster Head First. Here's Why", "Some Skydivers Pass 330 MPH"],
        ["search", "curiosity", "number"],
        "Opens with the exact search phrase, then promises a twist.",
        "How fast do skydivers fall? Belly down, about 120 mph. Head down, up to about 180. Nothing about their weight changed, only the shape the air runs into.",
        "FAI, Speed Skydiving; FAI International Skydiving Commission records; Wikipedia, Speed skydiving.",
        ["how fast do skydivers fall", "skydiving", "terminal velocity", "head down skydiving", "speed skydiving", "air resistance", "drag", "everyday physics"],
        "Belly down or head first: which one would you dare to try?",
        "Same person, same sky, way faster. One small change does it.",
        ["physics", "skydiving", "gravity", "learnontiktok"],
        "how fast do skydivers fall",
        "Would you go head first?",
        ["Physics", "Skydiving", "Gravity"],
    )  # fmt: skip
    sb["shots"] = [
        take_shot("C01", "hook", "hook", "How do you fall faster without gaining weight?", 2.8, anchor="faster"),
        take_shot("C02", "setup", "setup", "Belly down, they top out near one hundred twenty miles an hour.", 4.0, ["CL1"], "twenty"),
        take_shot("C03", "setup", "evidence", "There, air pushes up as hard as gravity pulls.", 3.2, ["CL4", "CL1"], "air"),
        take_shot("C04", "escalate", "escalate", "You'd think you'd need more weight.", 2.3, anchor="weight"),
        take_shot("C05", "escalate", "rehook", "But watch them tip head down.", 2.3, anchor="tip"),
        take_shot("C06", "escalate", "evidence", "And they speed up again, to as much as one eighty.", 3.5, ["CL2"], "eighty"),
        take_shot("C07", "escalate", "escalate", "The fastest skydivers pass three hundred thirty.", 3.2, ["CL3", "CL2"], "fastest"),
        take_shot("C08", "payoff", "answer", "Head down, the air hits a smaller shape, so it pushes less.", 4.0, ["CL4"], "smaller"),
        take_shot("C09", "twist", "takeaway", "Tuck in on a bike, and the wind pushes less too.", 3.3, ["CL4"], "bike"),
        take_shot("C10", "twist", "loop", "Same weight, same gravity, new shape.", 2.8, anchor="shape"),
    ]
    return sb


def gains():
    gym, rig = [-1.95, 0, 0.4], [0.35, 0, -2.75]
    lifter = {
        "id": "gym",
        "type": "gym_lift",
        "in": "gym",
        "at": gym,
        "smooth": ["rep"],
        "tracks": {
            "rep": track(("C01", 0, 0.35), ("C01", 0.55, 1.0), ("C02", 1, 3.0), ("C09", 0.2, 3.0), ("C10", 0.42, 5.0), ("C10", 1, 5.35)),
            "load": track(*reset("C01", 0.55, 1, 3), *reset("C10", 0.42, 3, 1)),
        },
    }  # fmt: skip
    nerve = {
        "id": "rig",
        "type": "nerve_rig",
        "in": "lab",
        "at": rig,
        "tracks": {
            "on": track(("C05", 0.9, 0.24), ("C06", 0.75, 0.97, "smooth"), ("C09", 0.3, 0.97), ("C10", 0.3, 0.24, "smooth")),
            "rate": track(("C05", 0.9, 1.6), ("C06", 0.75, 6, "smooth"), ("C09", 0.3, 6), ("C10", 0.3, 1.6, "smooth")),
            "girth": track(("C08", 0.12, 1), ("C08", 0.75, 1.32, "smooth"), *reset("C10", 0.42, 1.32, 1)),
        },
    }  # fmt: skip
    props = [
        lifter,
        nerve,
        during("same", "label_chip", ("C01", 0.45, "C02", 0.12), **GYM, of="gym", index="arm", anchor_offset=[0.12, 0.2, 0], text="SAME SIZE", side="up", **CHIP),
        during("weeks", "label_chip", ("C02", 0.4, "C03", 0.02), **GYM, of="gym", index="lifter", anchor_offset=[0, 0.95, 0], text="8 WEEKS", side="up", **CHIP),
        during("weak", "label_chip", ("C05", 0.25, "C06", 0.08), **RIG, of="rig", index="nerve", anchor_offset=[0.1, 0.3, 0], text="WEAK SIGNAL", color="mean_a", side="up", **CHIP),
        during("four", "label_chip", ("C06", 0.3, "C07", 0.05), **RIG, of="rig", index="nerve", anchor_offset=[0.1, 0.3, 0], text="AFTER 4 WEEKS", side="up", **CHIP),
        during("lift", "arrow_thin", ("C07", 0.2, "C08", 0.02), **RIG, of="rig", index="weight", anchor_offset=[0.34, 0.1, 0.05], dir=[0, 1, 0], len=0.42, color="accent"),
    ]  # fmt: skip
    man = {"subject": "gym", "subject_index": "arm", "of": "gym"}  # mắt nhìn cánh tay có thước dây, máy lấy trọn người
    flight = loop(
        [
            at("C01", 0, **man, index="lifter", look_offset=[0, 0.12, 0], dist=5.6, elev=7, azim=18),
            at("C01", 0.48, fit=1, of="gym", index="arm", look_offset=[-0.1, 0.1, 0], dist=2.35, elev=3, azim=2),
            at("C01", 0.66, fit=1, of="gym", index="arm", look_offset=[-0.1, 0.1, 0], dist=2.4, elev=3, azim=-1),
            at("C02", 0.3, **man, index="lifter", look_offset=[0, 0.12, 0], dist=5.9, elev=8, azim=-9),
            at("C02", 0.75, **man, index="lifter", look_offset=[0, 0.12, 0], dist=6.4, elev=10, azim=-12),
            at("C03", 0.6, **man, index="lifter", look_offset=[0, 0.3, 0], dist=4.2, elev=5, azim=-24),
            at("C04", 0, subject="rig", look=[rig[0] - 0.1, 1.3, rig[2]], dist=8.6, elev=9, azim=-32),
            at("C04", 0.8, subject="rig", subject_index="muscle", look=[rig[0] - 0.1, 1.5, rig[2]], dist=5.6, elev=6, azim=-16),
            at("C05", 0.6, of="rig", index="nerve", look_offset=[0.16, -0.12, 0], dist=4.2, elev=4, azim=-20),
            at("C06", 0.5, of="rig", index="muscle", look_offset=[-0.16, 0.08, 0], dist=3.2, elev=2, azim=2),
            at("C07", 0.6, subject="rig", subject_index="muscle", of="rig", index="weight", look_offset=[0.05, 0.56, 0], dist=6.0, elev=5, azim=26),
            at("C08", 0.65, of="rig", index="muscle", look_offset=[0, 0.14, 0], dist=4.1, elev=6, azim=8),
            at("C09", 0, **man, index="lifter", look_offset=[0, 0.12, 0], dist=6.8, elev=9, azim=-30),
            at("C09", 0.7, of="gym", index="bar", look_offset=[0, 0.05, 0], dist=4.4, elev=8, azim=-14),
            at("C10", 0.38, fit=1, of="gym", index="arm", look_offset=[-0.1, 0.1, 0], dist=2.35, elev=3, azim=-2),
            at("C10", 0.5, fit=1, of="gym", index="arm", look_offset=[-0.1, 0.1, 0], dist=2.4, elev=3, azim=1),
        ]
    )
    sb = base(
        "why-you-get-stronger-before-you-get-bigger",
        "Why beginners get stronger before their muscles grow",
        "Beginner Gains: Why You Get Stronger Before Bigger",
        "Why are you stronger, but not bigger?",
        universe="B",
        series="body-myths",
        narrative="mystery",
        story={"lead": "nerve_rig", "world": "studio", "places": ["studio"]},
    )
    sb["takes"] = {
        "T1": world(
            props,
            flight,
            "gym",
            scenes={"gym": {"env": {"kind": "gym"}}, "lab": {"env": {"kind": "sportlab", "at": rig}, "halo_of": "rig"}},
            cuts=cuts(C01="gym", C04="lab", C09="gym"),
        )
    }
    sb["story_hud"]["steps"] = [
        {"shot": "C01", "text": "STRONGER, SAME SIZE"},
        {"shot": "C04", "text": "LOOK INSIDE"},
        {"shot": "C06", "text": "LOUDER SIGNAL"},
        {"shot": "C08", "text": "SIZE COMES LATER"},
        {"shot": "C09", "text": "TRACK THIS"},
    ]
    sb["sources"] = [
        source("S1", "Neural factors versus hypertrophy in the time course of muscle strength gain", "American Journal of Physical Medicine 58:115 (Moritani & deVries)", 1979, "https://pubmed.ncbi.nlm.nih.gov/453338/"),
        source("S2", "The increase in muscle force after 4 weeks of strength training is mediated by adaptations in motor unit recruitment and rate coding", "The Journal of Physiology 597:1873 (Del Vecchio et al.)", 2019, "https://www.pubmed.gov/30727028/"),
    ]  # fmt: skip
    sb["claims"] = [
        claim("CL1", "In an 8-week training study, neural factors made up the larger share of the first strength gains, and muscle growth took over later.", "S1", 8, "weeks"),
        claim("CL2", "After 4 weeks of strength training, motor units were recruited at lower force and fired faster, with stronger maximal force.", "S2", 4, "weeks"),
    ]  # fmt: skip
    sb["question_arc"] = {
        "question": "Why are you stronger, but not bigger?",
        "wrong_guess": "You must be doing it wrong.",
        "answer_shot": "C08",
        "answer_keywords": ["nerves"],
        "micro": [
            {"shot": "C02", "closes": "Stronger, but not bigger", "opens": "The first gains weren't mostly muscle"},
            {"shot": "C04", "closes": "You'd think you were doing it wrong", "opens": "But inside, muscle only pulls when it's told to"},
            {"shot": "C06", "closes": "At first, that signal is weak", "opens": "After four weeks, it fires faster"},
        ],
        "takeaway": {"shot": "C09", "text": "In the first weeks, track the weight you lift, not only the mirror.", "source": "S1"},
    }  # fmt: skip
    sb["thumbnail"] = {
        "variants": [
            thumb("T1", "before_disaster", "STRONGER. SAME SIZE.", "C09", 0.3, "relief", "Every beginner has looked in the mirror and doubted.", zoom=1.4, focus=[0.5, 0.3]),
            thumb("T2", "before_disaster", "IT'S NOT THE MUSCLE", "C06", 0.7, "surprise", "The answer isn't the muscle.", zoom=1.0),
            thumb("T3", "big_number", "WHAT CHANGES IN", "C07", 0.6, "curiosity", "A time people can check on themselves.", number="4 WEEKS", zoom=1.0),
        ]
    }  # fmt: skip
    sb["publish"] = publish(
        "beginner gains",
        ["Beginner Gains: Why You Get Stronger Before Bigger", "Stronger, But Your Muscles Look the Same?", "Your First Gains Aren't Muscle"],
        ["search", "contrast", "curiosity"],
        "Starts with the gym phrase beginners search for.",
        "Beginner gains start in your nerves. You often get stronger before you look any bigger. Early on, most of the change is in how your nerves drive the muscle. Size comes later.",
        "Moritani & deVries (1979), Am. J. Phys. Med. 58:115; Del Vecchio et al. (2019), J. Physiol. 597:1873.",
        ["beginner gains", "newbie gains", "why am i getting stronger but not bigger", "strength training", "muscle growth", "nervous system", "body myths", "gym science"],
        "How many weeks did it take before you noticed your first strength jump?",
        "Stronger but not bigger? That's how it's supposed to start.",
        ["gym", "beginnergains", "science", "learnontiktok"],
        "beginner gains",
        "What went up first for you?",
        ["Gym", "BeginnerGains", "Science"],
    )  # fmt: skip
    sb["shots"] = [
        take_shot("C01", "hook", "hook", "Why are you stronger, but not bigger?", 2.5, anchor="stronger"),
        take_shot("C02", "setup", "setup", "Over eight weeks of lifting, the first gains weren't mostly muscle.", 3.8, ["CL1"], "gains"),
        take_shot("C03", "setup", "escalate", "You'd think you were doing it wrong.", 2.4, anchor="wrong"),
        take_shot("C04", "escalate", "rehook", "But inside, muscle only pulls when it's told to.", 3.1, ["CL2"], "inside"),
        take_shot("C05", "escalate", "mechanism", "At first, that signal is weak.", 2.3, ["CL2"], "weak"),
        take_shot("C06", "escalate", "mechanism", "After four weeks, it fires faster and wakes fibers sooner.", 3.8, ["CL2"], "faster"),
        take_shot("C07", "escalate", "mechanism", "So the same muscle pulls harder.", 2.4, ["CL2"], "harder"),
        take_shot("C08", "payoff", "answer", "Your nerves learned first, and size comes later.", 3.2, ["CL1", "CL2"], "nerves"),
        take_shot("C09", "twist", "takeaway", "So track the weight you lift, not just the mirror.", 3.4, ["CL1"], "weight"),
        take_shot("C10", "twist", "loop", "Stronger comes first, bigger comes later.", 2.9, anchor="first"),
    ]  # fmt: skip
    return sb


def habit():
    desk = [2.95, 0, -4.05]
    way = {
        "id": "way",
        "type": "habit_path",
        "in": "park",
        "at": [0, 0, 0],
        "smooth": ["day", "day2", "day3"],
        "miss": 30,
        "tracks": {
            "day": track(("C01", 0, 14.2), ("C01", 0.85, 20.4), ("C02", 0.15, 21), ("C03", 0.1, 21), ("C03", 1, 23.4), ("C04", 1, 28), ("C05", 0.35, 29), ("C09", 0.05, 29), ("C09", 0.8, 33.6), *reset("C09", 0.9, 33.8, 14.2)),
            "day2": track(("C01", 0, 52), ("C05", 0.7, 52), ("C07", 0.55, 66), *reset("C08", 0.6, 66, 52)),
            "day3": track(("C06", 0, 244), ("C06", 0.9, 253.6), *reset("C08", 0.6, 253.6, 244)),
            "lit": track(*reset("C02", 0.12, 0, 21), ("C02", 0.8, 45, "smooth"), ("C03", 0, 45), ("C03", 0.3, 21.7, "smooth"), *reset("C03", 0.31, 21.7, 0), *reset("C05", 0.35, 0, 29), ("C05", 0.85, 45, "smooth"), ("C07", 0.08, 45), ("C07", 0.5, 66, "smooth"), *reset("C08", 0.6, 66, 0)),
            "flag21": track(("C01", 0, 1)),
            "flag66": track(("C07", 0.2, 0), ("C07", 0.5, 1, "smooth"), *reset("C08", 0.6, 1, 0)),
            "flag18": track(("C06", 0.02, 0), ("C06", 0.3, 1, "smooth"), *reset("C08", 0.6, 1, 0)),
            "flag254": track(("C06", 0.45, 0), ("C06", 0.8, 1, "smooth"), *reset("C08", 0.6, 1, 0)),
            "miss": track(("C08", 0.85, 0), ("C09", 0.12, 1, "smooth"), *reset("C09", 0.96, 1, 0)),
        },
    }  # fmt: skip
    table = {"id": "desk", "type": "morning_desk", "in": "kitchen", "at": desk, "tracks": {"check": track(("C08", 0.5, 7), ("C08", 0.56, 8))}}
    props = [
        way,
        table,
        during("avg", "label_chip", ("C07", 0.35, "C07", 0.97), **PARK, of="way", index=66, anchor_offset=[0, 1.0, 0], text="AVERAGE: 66 DAYS", side="up", **CHIP),
        during("fast", "label_chip", ("C06", 0.2, "C07", 0.05), **PARK, of="way", index=18, anchor_offset=[0, 0.95, 0], text="18 DAYS", color="mean_a", side="up", **CHIP),
        during("slow", "label_chip", ("C06", 0.55, "C07", 0.05), **PARK, of="way", index=254, anchor_offset=[0, 0.95, 0], text="254 DAYS", color="mean_a", side="up", **CHIP),
        during("skip", "label_chip", ("C09", 0.1, "C09", 0.66), **PARK, of="way", index=30, anchor_offset=[0, 1.15, 0], text="ONE MISSED DAY", side="up", **CHIP),
    ]  # fmt: skip
    wide = {"look": [0, 0.3, 0], "elev": 38}
    flight = loop(
        [
            at("C01", 0, subject="way", subject_index=21, of="way", index=21, look_offset=[0, 0.42, 0], dist=4.0, elev=10, azim=-106),
            at("C01", 0.8, subject="way", subject_index="walker", of="way", index=21, look_offset=[0, 0.4, 0], dist=3.6, elev=12, azim=-126),
            at("C02", 0.65, subject="way", subject_index=21, **{**wide, "look": [0, 0.35, 0]}, dist=14.5, azim=-150),
            at("C03", 0.5, subject="way", subject_index="walker", of="way", index="walker", look_offset=[0, 0.05, 0], dist=3.6, elev=10, azim=-112),
            at("C04", 0.7, subject="way", subject_index="walker", of="way", index="walker", look_offset=[0, 0.0, 0], dist=4.4, elev=16, azim=-70),
            at("C05", 0.65, subject="way", subject_index="walker", look=[0, 0.55, 0], dist=12.0, elev=19, azim=-158),
            at("C06", 0.35, subject="way", look=[0, 0.3, 0], dist=15.5, elev=44, azim=-140),
            at("C06", 0.88, subject="way", look=[0, 0.3, 0], dist=15.0, elev=38, azim=-104),
            at("C07", 0.55, subject="way", subject_index=66, of="way", index=66, look_offset=[0, 0.4, 0], dist=4.6, elev=15, azim=-24),
            at("C08", 0, fit=0, subject="desk", subject_index="book", look=[desk[0], 0.74, desk[2]], dist=6.9, elev=13, azim=20),
            at("C08", 0.8, fit=0, subject="desk", subject_index="book", look=[desk[0], 0.76, desk[2]], dist=6.2, elev=17, azim=4),
            at("C09", 0, subject="way", subject_index="walker", of="way", index=30, look_offset=[0, 0.35, 0], dist=5.2, elev=11, azim=-40),
            at("C09", 0.42, subject="way", subject_index="walker", of="way", index=30, look_offset=[0, 0.35, 0], dist=4.4, elev=13, azim=-54),
        ]
    )  # fmt: skip
    sb = base(
        "how-long-does-it-take-to-form-a-habit",
        "How long it takes to form a habit, not 21 days",
        "How Long to Form a Habit? Not 21 Days",
        "How long does a habit really take?",
        universe="B",
        series="body-myths",
        narrative="myth_fact",
        story={"lead": "habit_path", "world": "studio", "places": ["studio"]},
    )
    # bàn của sa bàn là mặt bàn ăn thật: cả căn nhà phóng 2,3 lần để cốc và sổ đúng cỡ so với người
    kitchen = {"env": {"kind": "home", "spot": "table", "scale": 2.3, "at": desk}, "halo_of": "desk", "shadow_ext": 2.2}
    PLACES = {"park": {"env": {"kind": "park"}}, "kitchen": kitchen}
    sb["takes"] = {"T1": world(props, flight, "way", floor={"y": -0.2, "radius": 15}, shadow_ext=5.6, scenes=PLACES, cuts=cuts(C01="park", C08="kitchen", C09="park"))}
    sb["story_hud"]["steps"] = [
        {"shot": "C01", "text": "THE 21-DAY MYTH"},
        {"shot": "C02", "text": "THE REAL TEST"},
        {"shot": "C04", "text": "HOW IT BUILDS"},
        {"shot": "C06", "text": "FAST AND SLOW"},
        {"shot": "C07", "text": "THE REAL AVERAGE"},
        {"shot": "C08", "text": "MAKE IT STICK"},
    ]
    sb["sources"] = [
        source("S1", "How long does it take to form a habit?", "UCL News (Lally et al., European Journal of Social Psychology)", 2009, "https://www.ucl.ac.uk/news/2009/aug/how-long-does-it-take-form-habit", "edu"),
        source("S2", "How to form a habit", "British Psychological Society Research Digest", 2009, "https://bps.org.uk/research-digest/how-form-habit", "org"),
    ]  # fmt: skip
    sb["claims"] = [
        claim("CL1", "96 people repeated a daily behaviour; on average it took 66 days to become automatic.", "S1", 66, "days"),
        claim("CL2", "The time ranged from 18 days to a predicted 254 days.", "S2", 18, "days"),
        claim("CL3", "The predicted longest time was 254 days.", "S2", 254, "days"),
        claim("CL4", "Automaticity rose quickly at first and then levelled off.", "S2"),
        claim("CL5", "Missing one opportunity did not significantly affect habit formation.", "S1"),
        claim("CL6", "Participants tied the new behaviour to a daily cue, such as after breakfast.", "S1"),
        claim("CL7", "The study followed 96 people.", "S1", 96, "people"),
    ]  # fmt: skip
    sb["question_arc"] = {
        "question": "How long does a habit really take?",
        "wrong_guess": "Twenty-one days.",
        "answer_shot": "C07",
        "answer_keywords": ["sixty-six", "66"],
        "micro": [
            {"shot": "C02", "closes": "How long does a habit really take", "opens": "Twenty-one days usually wasn't enough"},
            {"shot": "C03", "closes": "Twenty-one days usually wasn't enough", "opens": "If day twenty-two still feels hard, you're not lazy"},
            {"shot": "C04", "closes": "If day twenty-two still feels hard, you're not lazy", "opens": "Each repeat makes it more automatic"},
            {"shot": "C06", "closes": "Then it levels off", "opens": "But it ranged from eighteen days"},
        ],
        "takeaway": {"shot": "C08", "text": "Tie the new habit to something you already do every day.", "source": "S1"},
    }  # fmt: skip
    sb["thumbnail"] = {
        "variants": [
            thumb("T1", "before_disaster", "NOT 21 DAYS", "C03", 0.5, "surprise", "Breaks the number everyone has heard.", zoom=1.18, focus=[0.45, 0.3]),
            thumb("T2", "before_disaster", "21-DAY MYTH", "C01", 0.7, "disbelief", "Calls out a rule people trust.", zoom=1.0),
            thumb("T3", "before_disaster", "MISSED A DAY?", "C09", 0.4, "relief", "The moment most people quit.", zoom=1.0),
        ]
    }  # fmt: skip
    sb["publish"] = publish(
        "how long does it take to form a habit",
        ["How Long to Form a Habit? Not 21 Days", "Missed a Day? Your Habit Is Fine", "The 21-Day Habit Rule Is Wrong"],
        ["search", "story", "number"],
        "The question people type on New Year's Day, with the myth corrected in the title.",
        "How long does it take to form a habit? Not 21 days. In a study of 96 people, a new habit took 66 days on average, from 18 days to a predicted 254. Missing one day barely mattered.",
        "Lally et al. (2010), European Journal of Social Psychology, via UCL News; BPS Research Digest.",
        ["how long does it take to form a habit", "21 day habit myth", "66 days habit", "habit formation", "new year resolution", "how to build a habit", "psychology", "body myths"],
        "What's the one habit you're starting this year?",
        "Day 22 and it still feels hard? Good news.",
        ["habits", "newyear", "psychology", "learnontiktok"],
        "how long does it take to form a habit",
        "Which day are you on?",
        ["Habits", "NewYear", "Psychology"],
    )  # fmt: skip
    sb["shots"] = [
        take_shot("C01", "hook", "hook", "How long does a habit really take?", 2.4, anchor="habit"),
        take_shot("C02", "setup", "evidence", "When ninety-six people tried, twenty-one days usually wasn't enough.", 4.0, ["CL7", "CL1"], "twenty-one"),
        take_shot("C03", "setup", "escalate", "So if day twenty-two still feels hard, you're not lazy.", 3.4, ["CL1"], "hard"),
        take_shot("C04", "escalate", "mechanism", "Each repeat makes it a little more automatic.", 3.0, ["CL4"], "repeat"),
        take_shot("C05", "escalate", "mechanism", "The early days count most, then it levels off.", 3.1, ["CL4"], "early"),
        take_shot("C06", "escalate", "rehook", "But it ranged from eighteen days to a predicted two hundred fifty-four.", 4.6, ["CL2", "CL3"], "eighteen"),
        take_shot("C07", "payoff", "answer", "On average, it took sixty-six.", 2.6, ["CL1", "CL2", "CL3"], "sixty-six"),
        take_shot("C08", "twist", "takeaway", "So tie it to something you already do, like morning coffee.", 3.8, ["CL6"], "coffee"),
        take_shot("C09", "twist", "loop", "Miss a day, and you're still not back at day one.", 3.1, ["CL5"], "one"),
    ]  # fmt: skip
    return sb


def downhill():
    rig, home = [1.7, 0, -4.4], [0, 0, 0]
    hill = {
        "id": "hill",
        "type": "hill_run",
        **HILL,
        "bare": True,
        "at": [0, 0, 0],
        "smooth": ["x"],
        "tracks": {"x": track(("C01", 0, 0.25), ("C01", 1, 0.7), ("C02", 0.2, 0.755), ("C02", 1, 0.82), ("C03", 1, 0.9), *reset("C05", 0.5, 0.95, 0.24), ("C06", 0, 0.26), ("C06", 1, 0.72), *reset("C08", 0.5, 0.74, 0), ("C09", 0.1, 0.01), ("C09", 1, 0.09), ("C10", 0.5, 0.15), ("C10", 1, 0.25))},
    }  # fmt: skip
    stairs = {
        "id": "stairs",
        "type": "stair_walk",
        **STAIR,
        "at": home,
        "from": 5,
        "tracks": {"step": track(("C04", 0, 0.12), ("C05", 1, 4.1)), "sore": track(("C04", 0, 0.25), ("C04", 0.7, 1, "smooth"))},
    }  # fmt: skip
    leg = {
        "id": "leg",
        "type": "thigh_rig",
        **RIG,
        "at": rig,
        "tracks": {
            "bend": track(("C07", 0.35, 0.05), ("C07", 0.75, 0.9, "smooth"), ("C08", 0.02, 0.1, "smooth"), ("C08", 0.32, 1, "smooth"), ("C08", 0.52, 0.15, "smooth"), ("C08", 0.82, 1, "smooth")),
            "pull": track(("C07", 0.35, 0.1), ("C07", 0.7, 1, "smooth"), ("C08", 0.9, 1)),
            "damage": track(("C08", 0.5, 0), ("C08", 0.9, 1, "smooth")),
        },
    }  # fmt: skip
    props = [
        hill,
        stairs,
        leg,
        during("hit", "label_chip", ("C02", 0.42, "C03", 0.4), **HILL, of="hill", index="runner", anchor_offset=[0, 0.72, 0], text="+54% IMPACT", side="up", **CHIP),
        during("peak", "label_chip", ("C05", 0.3, "C05", 0.98), **STAIR, of="stairs", index="man", anchor_offset=[0, 0.98, 0], text="DAY 2", side="up", **CHIP),
        during("next", "label_chip", ("C06", 0.35, "C06", 0.98), **HILL, of="hill", index="runner", anchor_offset=[0, 0.72, 0], text="NEXT TIME: LESS SORE", color="mean_a", side="up", **CHIP),
        during("brake", "label_chip", ("C08", 0.12, "C08", 0.98), **RIG, of="leg", index="thigh", anchor_offset=[0, 0.75, 0], text="STRETCH + PULL", side="up", offset=[-3, 0], **CHIP),
    ]  # fmt: skip
    run = {"subject": "hill", "subject_index": "runner", "of": "hill"}
    sore = {"subject": "stairs", "subject_index": "man", "of": "stairs"}
    flight = loop(
        [
            at("C01", 0, **run, index="runner", look_offset=[0.12, 0.05, 0], dist=3.5, elev=7, azim=34),
            at("C01", 0.85, **run, index="runner", look_offset=[0.1, 0.0, 0], dist=3.2, elev=9, azim=16),
            at("C02", 0.5, **run, index="foot", look_offset=[0.0, 0.42, 0], dist=3.4, elev=5, azim=-2),
            at("C02", 0.88, **run, index="foot", look_offset=[0.05, 0.42, 0], dist=3.5, elev=7, azim=-10),
            at("C03", 0.7, **run, index="foot", look_offset=[0.04, 0.3, 0], dist=2.5, elev=4, azim=12),
            at("C04", 0, **sore, index="man", look_offset=[0, 0.0, 0], dist=5.4, elev=5, azim=-38),
            at("C04", 0.8, **sore, index="thigh", look_offset=[0, 0.15, 0], dist=3.3, elev=4, azim=-20),
            at("C05", 0.35, **sore, index="man", look_offset=[0, 0.0, 0], dist=4.6, elev=6, azim=-14),
            at("C05", 0.95, **sore, index="man", look_offset=[0, 0.0, 0], dist=5.2, elev=8, azim=-30),
            at("C06", 0, **run, index="runner", look_offset=[0.1, 0.05, 0], dist=5.2, elev=9, azim=44),
            at("C06", 0.9, **run, index="runner", look_offset=[0.1, 0.0, 0], dist=3.8, elev=8, azim=20),
            at("C07", 0, subject="leg", look=[rig[0], 1.1, rig[2]], dist=7.4, elev=8, azim=18),
            at("C07", 0.7, subject="leg", subject_index="thigh", look=[rig[0], 1.15, rig[2]], dist=5.4, elev=6, azim=46),
            at("C08", 0.35, subject="leg", subject_index="thigh", of="leg", index="thigh", look_offset=[0, -0.1, 0], dist=3.7, elev=4, azim=66),
            at("C08", 0.85, subject="leg", subject_index="thigh", of="leg", index="thigh", look_offset=[0, 0, 0], dist=2.3, elev=7, azim=46),
            at("C09", 0, subject="hill", look=[-1.6, 1.0, 0], dist=11, elev=9, azim=52),
            at("C09", 0.95, **run, index="runner", look_offset=[0.12, 0.0, 0], dist=5.6, elev=9, azim=40),
        ]
    )
    sb = base(
        "why-running-downhill-makes-your-legs-sore",
        "Why running downhill makes your legs hurt days later",
        "Running Downhill: Why Your Legs Hurt Days Later",
        "Why does running downhill hurt later?",
        universe="A",
        series="inside-your-run",
        narrative="timeline",
        story={"lead": "hill_run", "world": "studio", "places": ["studio"]},
    )
    sb["takes"] = {
        "T1": world(
            props,
            flight,
            "hill",
            floor={"y": -0.2, "radius": 15},
            shadow_ext=6.2,
            scenes={
                "trail": {"env": {"kind": "trail"}},
                "stairs": {"env": {"kind": "home", "spot": "stairs", "at": home}, "halo_of": "stairs", "shadow_ext": 3.4},
                "lab": {"env": {"kind": "sportlab", "at": rig}, "halo_of": "leg", "shadow_ext": 3.4},
            },
            cuts=cuts(C01="trail", C04="stairs", C06="trail", C07="lab", C09="trail"),
        )
    }
    sb["story_hud"]["steps"] = [
        {"shot": "C01", "text": "DOWNHILL"},
        {"shot": "C02", "text": "THE LANDING"},
        {"shot": "C04", "text": "THE SORE PART"},
        {"shot": "C05", "text": "TWO DAYS LATER"},
        {"shot": "C07", "text": "YOUR BRAKES"},
        {"shot": "C09", "text": "START SMALL"},
    ]
    sb["sources"] = [
        source("S1", "Ground reaction forces during downhill and uphill running", "Journal of Biomechanics 38:445 (Gottschall & Kram)", 2005, "https://pubmed.ncbi.nlm.nih.gov/15652542/"),
        source("S2", "Muscle soreness and serum creatine kinase following downhill running", "University of Colorado Experts", 1985, "https://experts.colorado.edu/display/pubid_62208"),
        source("S3", "Eccentric exercise, muscle damage and the repeated bout effect", "PubMed Central", 2024, "https://pmc.ncbi.nlm.nih.gov/articles/PMC11209549"),
    ]  # fmt: skip
    sb["claims"] = [
        claim("CL1", "Running down a 9-degree slope raised impact force peaks by 54 percent compared with level running.", "S1", 54, "percent"),
        claim("CL2", "The test slope was 9 degrees.", "S1", 9, "degree"),
        claim("CL3", "Downhill running makes the thigh muscles work while they lengthen, which causes small-scale muscle damage.", "S3"),
        claim("CL4", "Soreness peaked about 2 days (42 hours) after the downhill run.", "S2", 2, "days"),
        claim("CL5", "One bout of downhill running reduced soreness after a repeat bout for up to six weeks.", "S2"),
    ]  # fmt: skip
    sb["question_arc"] = {
        "question": "Why does running downhill hurt later?",
        "wrong_guess": "The pounding on your joints.",
        "answer_shot": "C08",
        "answer_keywords": ["stretched", "tiny damage"],
        "micro": [
            {"shot": "C02", "closes": "Why does running downhill hurt later", "opens": "Landings hit fifty-four percent harder"},
            {"shot": "C04", "closes": "You'd blame the pounding", "opens": "But the sore part is your thighs"},
            {"shot": "C06", "closes": "It peaks around two days later", "opens": "But one run helps protect you from the next"},
        ],
        "takeaway": {"shot": "C09", "text": "Start with one short, gentle hill: it helps protect you from the next one.", "source": "S2"},
    }  # fmt: skip
    sb["thumbnail"] = {
        "variants": [
            thumb("T1", "before_disaster", "RUNNING DOWNHILL HURTS", "C01", 0.05, "recognition", "Every runner knows the stairs two days later.", zoom=1.3, focus=[0.42, 0.3]),
            thumb("T2", "before_disaster", "YOUR BRAKES", "C08", 0.7, "surprise", "Shows where the damage really is.", zoom=1.0),
            thumb("T3", "big_number", "EVERY LANDING", "C03", 0.6, "surprise", "A number with a clear picture.", number="+54%", zoom=1.0),
        ]
    }  # fmt: skip
    sb["publish"] = publish(
        "running downhill",
        ["Running Downhill: Why Your Legs Hurt Days Later", "Downhill Feels Easy. Your Thighs Disagree", "Why You're Sore 2 Days After a Run"],
        ["search", "curiosity", "number"],
        "Uses the phrase runners search for and names the pain they remember.",
        "Downhill feels easy on your lungs, but your thighs brake every step while they're being stretched. That's why you feel it two days later. One gentle hill now helps with the next.",
        "Gottschall & Kram (2005), J. Biomech. 38:445; 1985 downhill running soreness study (Univ. of Colorado); review on eccentric exercise (PMC11209549).",
        ["running downhill", "why are my legs sore after running", "doms", "downhill running", "sore quads", "eccentric exercise", "running tips", "inside your run"],
        "What hurt more the next day: the climb up or the run back down?",
        "The easy part of the run is the part that gets you.",
        ["running", "runtok", "doms", "learnontiktok"],
        "why running downhill makes legs sore",
        "Quads or calves: what hurts most?",
        ["Running", "Runners", "Science"],
    )  # fmt: skip
    sb["shots"] = [
        take_shot("C01", "hook", "hook", "Why does running downhill hurt later?", 2.4, anchor="downhill"),
        take_shot("C02", "setup", "setup", "On one test hill, landings hit fifty-four percent harder.", 3.6, ["CL1", "CL2"], "harder"),
        take_shot("C03", "setup", "escalate", "You'd blame the pounding on your joints.", 2.6, ["CL1"], "pounding"),
        take_shot("C04", "escalate", "rehook", "But the sore part is your thighs.", 2.4, ["CL3"], "thighs"),
        take_shot("C05", "escalate", "evidence", "And it peaks around two days later.", 2.6, ["CL4"], "two"),
        take_shot("C06", "escalate", "rehook", "But one run helps protect you from the next.", 3.1, ["CL5", "CL4"], "protect"),
        take_shot("C07", "escalate", "mechanism", "Here's why: going down, your thighs are the brakes.", 3.2, ["CL3"], "brakes"),
        take_shot("C08", "payoff", "answer", "Each step, they get stretched while they pull, leaving tiny damage.", 4.0, ["CL3"], "stretched"),
        take_shot("C09", "twist", "takeaway", "Start with one short, gentle hill.", 2.7, ["CL5"], "gentle"),
        take_shot("C10", "twist", "loop", "Easy on your lungs, hard on the brakes.", 2.8, anchor="brakes"),
    ]  # fmt: skip
    return sb


VIDEOS = {"hammer": hammer, "skydive": skydive, "gains": gains, "habit": habit, "downhill": downhill}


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
