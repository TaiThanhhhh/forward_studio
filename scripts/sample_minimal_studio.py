"""PHẦN M8 — hai video mẫu của look minimal-studio: "45 Degrees" (quỹ đạo) và "Phantom Traffic Jams" (nhìn từ trên cao).

  python scripts/sample_minimal_studio.py            # ghi projects/<slug>/storyboard.json (không dựng, không đăng)
Số trong đường bay tính từ công thức ở engine; số trên hình phải có trong `claims` (linter chặn nếu lệch).
"""

import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from vidlib.common import ROOT, save_json  # noqa: E402
from vidlib.plan.dataviz_facts import projectile  # noqa: E402

SC = 0.36  # 1 m thật = 0,36 đơn vị cảnh
LOW = {"v0": 13.7, "angle": 38, "h0": 2.15}
HIGH = {"v0": 13.44, "angle": 45, "h0": 2.23}
MAN = 1.12 * SC  # vận động viên cao ~1,9 m cùng tỉ lệ với đường bay
RELEASE = [-3.4, 0, 0]
LAND_HIGH, LAND_LOW = (RELEASE[0] + SC * projectile(p["v0"], p["angle"], p["h0"])["range"] for p in (HIGH, LOW))


def shot(sid, beat, story, vo, sec, props, camera, claims=(), tr="cut", **params):
    word = params.pop("anchor", vo.rstrip(".?!").split()[-1])
    p = {"props": props, "camera": camera, **params}
    return {
        "id": sid,
        "beat": beat,
        "story_beat": story,
        "vo": vo,
        "target_sec": sec,
        "mode": "code",
        "transition_in": tr,
        "claims": list(claims),
        "anchor_word": word,
        "accent_on": "",
        "text_fx": [],
        "sfx": [],
        "code": {"engine": "three", "scene": "stage", "params": p},
    }


def path(pid, spec, color, u0, u1, z=0.0, text=None, side="up", apex=None, mark_offset=None, **kw):
    marks = ([{"at": "apex", "text": apex, "side": "up"}] if apex else []) + (
        [{"at": "land", "text": text, "side": side, "offset": mark_offset or [0, 0]}] if text else []
    )
    return {
        "id": pid,
        "type": "trajectory",
        "from": [RELEASE[0], 0, z],
        "scale": SC,
        "color": color,
        "ghost": True,
        "head": {"r": 0.05},
        "reveal": 0,
        "markers": marks,
        "label_size": 0.03,
        "keys": [{"u": u0, "reveal": 0}, {"u": u1, "reveal": 1, "ease": "linear"}],
        **spec,
        **kw,
    }


def thrower(pid="man", at=(0, 0, 0), scale=1.0, u0=0.1, u1=0.6, rot=90, **kw):
    return {
        "id": pid,
        "type": "mannequin",
        "pose": "throw",
        "at": list(at),
        "rot": [0, rot, 0],
        "scale": scale,
        "value": 0,
        "keys": [
            {"u": u0, "value": 0},
            {"u": round(u0 + (u1 - u0) * 0.72, 3), "value": 0.72, "ease": "easeIn"},
            {"u": u1, "value": 1, "ease": "easeOut"},  # đà tay hãm dần, không khựng
        ],
        **kw,
    }


def shot_ball(of="man", r=0.06, gone=None):
    out = {"keys": [{"u": 0, "visible": True}, {"u": gone, "visible": False}]} if gone else {}
    return {
        **out,
        "id": "ball",
        "type": "sphere",
        "r": r,
        "color": "iron",
        "at": [0, 1, 0],
        "attach": {"to": of, "slot": "hand_r"},
    }


def fly(spec, color, u0=0.62, far=0.45, **kw):
    """Quả tạ rời tay ở góc vừa đo rồi bay ra khỏi khung (đường thật, cùng thước với người ném cỡ 1)."""
    k = SC / MAN
    return {
        "id": "shot_path",
        "type": "trajectory",
        **spec,
        "from_of": "ball",
        "scale": k,
        "color": color,
        "ghost": False,
        "head": {"r": 0.06},
        "reveal": 0,
        "opacity": 0,
        "label_size": 0.03,
        "keys": [
            {"u": u0, "reveal": 0, "opacity": 0},
            {"u": u0 + 0.01, "reveal": 0.01, "opacity": 1},
            {"u": 1, "reveal": far, "opacity": 1, "ease": "linear"},
        ],
        **kw,
    }


def arc(where, a1, text, color, r=0.4, u0=0.15, u1=0.5, **kw):
    return {
        "id": f"arc{a1}",
        "type": "angle_arc",
        **{k: v for k, v in (where if isinstance(where, dict) else {"at": where}).items() if v is not None},
        "a0": 0,
        "a1": a1,
        "r": r,
        "text": text,
        "color": color,
        "reveal": 0,
        "keys": [{"u": u0, "reveal": 0}, {"u": u1, "reveal": 1, "ease": "smooth"}],
        **kw,
    }


def publish(kw, titles, angles, why, desc, src, tags, pin, cap, ttags, query, hook, hashtags):
    return {
        "primary_keyword": kw,
        "youtube_shorts": {
            "titles": titles,
            "title_angles": angles,
            "title_why": why,
            "description": f"{desc}\n\nSources: {src}",
            "hashtags": hashtags,
            "tags": tags,
            "pinned_comment": pin,
            "category": "education",
        },
        "tiktok": {"caption": cap, "hashtags": ttags, "search_query": query, "comment_hook": hook},
        "titles": titles[:1],
        "description": desc,
        "hashtags": hashtags,
    }


def base(slug, topic, title, hook, **kw):
    return {
        "slug": slug,
        "version": 16,
        "universe": "E",
        "style": "minimal-studio",
        "voice": "auto",
        "language": "en",
        "captions": "minimal_key",
        "assembly": "auto",
        "format": {"aspect": "9:16", "fps": 30, "target_sec": 38},
        "length_profile": "explainer",
        "series": "everyday-physics",
        "topic": topic,
        "title": title,
        "hook": hook,
        "truth": "True",
        "story_hud": {"kind": "chapter", "style": "title"},
        "outro": {"enabled": True, "mode": "loop_frame", "loop_frame_sec": 1.0, "loop": True},
        **kw,
    }


def throwing():
    # nhìn chếch theo hướng bay: người ném ở gần, điểm rơi ở xa → khung dọc chứa trọn 21 m
    along = {"move": "orbit_slow", "look": [-0.3, 0.7, 0], "dist": 18.5, "elev": 10, "azim": -65}
    floor = {"radius": 14}
    man = thrower(at=[RELEASE[0] - 0.12, 0, 0], scale=MAN, u0=0.0, u1=0.16)
    hand = {"of": "ball", "at": None}
    duo = [path("p45", HIGH, "mean_a", 0.0, 0.8, z=-0.12), path("p38", LOW, "accent", 0.0, 0.8, z=0.12)]
    shots = [
        shot(
            "C01",
            "hook",
            "hook",
            "Does forty-five degrees throw farthest?",
            2.9,
            [
                thrower(u0=0.0, u1=0.26),
                shot_ball(gone=0.6),
                arc(hand, 45, "45°", "mean_a", u0=0.24, u1=0.45),
                fly(HIGH, "mean_a", 0.6),
            ],
            {"move": "push_in", "look": [0.45, 0.95, 0], "dist": 10.4, "elev": 2, "azim": 8},
            anchor="farthest",
            claims=["CL1", "CL4"],
        ),
        shot(
            "C02",
            "setup",
            "setup",
            "Your physics class said yes.",
            2.0,
            [man, path("p45", HIGH, "mean_a", 0.05, 0.85)],
            along,
            claims=["CL4"],
            floor_theme="grid",
            floor=floor,
        ),
        shot(
            "C03",
            "setup",
            "evidence",
            "But top shot putters release at around thirty-eight.",
            3.2,
            [
                thrower(u0=0.0, u1=0.28),
                shot_ball(gone=0.66),
                arc(hand, 38, "38°", "accent", u0=0.28, u1=0.5, r=0.42),
                fly(LOW, "accent", 0.66),
            ],
            {"move": "push_in", "look": [0.45, 0.8, 0], "dist": 9.6, "elev": -3, "azim": 6},
            claims=["CL2"],
        ),
        shot(
            "C04",
            "escalate",
            "rehook",
            "So who's wrong, the textbook or the athletes?",
            2.8,
            [man, *duo],
            {**along, "azim": -73, "elev": 16},
            claims=["CL2", "CL4"],
            floor_theme="grid",
            floor=floor,
        ),
        shot(
            "C05",
            "escalate",
            "mechanism",
            "The math treats your arm like a cannon.",
            2.8,
            [
                {
                    "id": "gun",
                    "type": "parts",
                    "at": [-0.3, 0, 0],
                    "keys": [  # nổ → giật lùi rồi lăn về
                        {"u": 0.33, "at": [-0.3, 0, 0]},
                        {"u": 0.4, "at": [-0.62, 0, 0], "ease": "easeOut"},
                        {"u": 0.8, "at": [-0.4, 0, 0], "ease": "smooth"},
                    ],
                    "parts": [
                        {
                            "k": "cylinder",
                            "r": 0.16,
                            "h": 1.2,
                            "at": [0.2, 0.6, 0],
                            "rot": [0, 0, -45],
                            "color": "grey",
                        },
                        {
                            "k": "cylinder",
                            "r": 0.33,
                            "h": 0.09,
                            "at": [0.02, 0.33, 0.21],
                            "rot": [90, 0, 0],
                            "color": "group_1",
                        },
                        {
                            "k": "cylinder",
                            "r": 0.33,
                            "h": 0.09,
                            "at": [0.02, 0.33, -0.3],
                            "rot": [90, 0, 0],
                            "color": "group_1",
                        },
                    ],
                },
                {
                    "id": "b1",
                    "type": "sphere",
                    "r": 0.12,
                    "color": "iron",
                    "at": [0.32, 1.02, 0],
                    "ground_snap": False,
                    "blob": False,
                    "visible": False,
                    "keys": [
                        {"u": 0.34, "at": [0.32, 1.02, 0], "visible": True},
                        {"u": 0.7, "at": [2.6, 3.3, 0], "ease": "linear"},
                    ],
                },
                {"id": "tr", "type": "trajectory", "of": "b1", "from_u": 0.34, "color": "mean_a", "fade": True},
            ],
            {"move": "push_in", "look": [0.15, 0.75, 0], "dist": 8.2, "elev": 4, "azim": 8},
            anchor="cannon",
        ),
        shot(
            "C06",
            "escalate",
            "mechanism",
            "But the steeper you push, the slower the ball leaves your hand.",
            3.9,
            [
                thrower(u0=0.0, u1=0.3),
                shot_ball(),
                {
                    "id": "v",
                    "type": "arrow_thin",
                    "of": "ball",
                    "dir": [0.79, 0.61, 0],
                    "len": 0.9,
                    "color": "accent",
                    "text": "SPEED",
                    "side": "right",
                    "reveal": 0,
                    "keys": [
                        {"u": 0.3, "reveal": 0, "value": 1},
                        {"u": 0.45, "reveal": 1, "value": 1},
                        {"u": 0.6, "value": 1},
                        {"u": 0.95, "value": 0.55},
                    ],
                },
            ],
            {"move": "push_in", "look": [0.5, 0.88, 0], "dist": 10.6, "elev": 3, "azim": -6},
            claims=["CL3"],
            anchor="slower",
        ),
        shot(
            "C07",
            "payoff",
            "answer",
            "So a lower throw leaves faster, and that speed wins.",
            3.6,
            [man, path("p45", HIGH, "mean_a", 0.05, 0.86, z=-0.12), path("p38", LOW, "accent", 0.05, 0.8, z=0.12)],
            {**along, "azim": -68, "elev": 7},
            claims=["CL2", "CL4"],
            floor_theme="grid",
            floor=floor,
            anchor="speed",
            tr="fade",
        ),
        shot(
            "C08",
            "payoff",
            "evidence",
            "In one model, the lower throw lands about two feet farther.",
            3.8,
            [
                path("p45", HIGH, "mean_a", 0.0, 0.3, z=0, text="20.4 m", side="left", mark_offset=[-1.1, 1.5]),
                path("p38", LOW, "accent", 0.0, 0.3, z=0, text="21.0 m", side="up", mark_offset=[1.0, 2.0]),
                {
                    "id": "gap",
                    "type": "dimension",
                    "from": [LAND_HIGH, 0, 0.12],
                    "to": [LAND_LOW, 0, 0.12],
                    "tick_dir": [0, 0, 1],
                    "tick": 0.03,
                    "text": "2 FEET",
                    "side": "down",
                    "reveal": 0,
                    "keys": [{"u": 0.45, "reveal": 0}, {"u": 0.65, "reveal": 1}],
                },
            ],
            {"move": "push_in", "look": [4.0, 0.12, 0], "dist": 2.1, "elev": 22, "azim": -14},
            claims=["CL2", "CL4"],
            floor_theme="grid",
            floor=floor,
            anchor="farther",
        ),
        shot(
            "C09",
            "twist",
            "takeaway",
            "For a heavy throw, aim a little lower and push hard.",
            3.6,
            [
                thrower(u0=0.05, u1=0.36),
                shot_ball(gone=0.62),
                arc(hand, 38, "38°", "accent", u0=0.34, u1=0.52),
                fly(LOW, "accent", 0.62),
            ],
            {"move": "push_in", "look": [0.45, 0.82, 0], "dist": 9.8, "elev": 6, "azim": 10},
            claims=["CL2"],
            anchor="lower",
        ),
        shot(
            "C10",
            "twist",
            "loop",
            "Forty-five is perfect, if you forget the human.",
            3.2,
            [
                thrower(u0=0.0, u1=0.28),
                shot_ball(gone=0.55),
                arc(hand, 45, "45°", "mean_a", u0=0.28, u1=0.45),
                fly(HIGH, "mean_a", 0.55),
            ],
            {"move": "pull_out", "look": [0.45, 0.8, 0], "dist": 10.0, "elev": 2, "azim": 8},
            claims=["CL1", "CL4"],
            anchor="human",
        ),
    ]
    steps = [
        {"shot": "C01", "text": "THE TEXTBOOK"},
        {"shot": "C03", "text": "THE ATHLETES"},
        {"shot": "C05", "text": "THE ARM"},
        {"shot": "C07", "text": "SPEED WINS"},
    ]
    sb = base(
        "why-45-degrees-isnt-the-best-throwing-angle",
        "Why shot putters release below 45 degrees",
        "Why 45 Degrees Isn't the Best Throwing Angle",
        "Does forty-five degrees throw farthest?",
        narrative="versus",
        archetype="versus_test",
        story={"lead": "mannequin", "world": "studio", "places": ["studio"]},
    )
    sb["story_hud"]["steps"] = steps
    sb["sources"] = [
        {
            "id": "S1",
            "title": "The optimal angle of release in shot put",
            "publisher": "arXiv:1007.3689 (Lenz & Rappl)",
            "year": 2010,
            "url": "https://arxiv.org/abs/1007.3689",
            "kind": "paper",
        },
        {
            "id": "S2",
            "title": "Optimum release angle in the shot put",
            "publisher": "Journal of Sports Sciences 19:359-372 (Linthorne)",
            "year": 2001,
            "url": "https://sponet.de/sponet/Record/4005730?lng=en",
            "kind": "paper",
        },
    ]
    sb["claims"] = [
        {
            "id": "CL1",
            "text": "The simplest projectile model gives 45 degrees as the angle of longest range.",
            "value": 45,
            "unit": "degrees",
            "source": "S1",
            "status": "established",
            "tier": "A",
        },
        {
            "id": "CL2",
            "text": "Top shot putters release at around 38 degrees; 1972 Olympic averages: 13.7 m/s, "
            "height 2.15 m, 38 degrees, "
            "which gives a range of 21.0 m without air drag.",
            "value": 38,
            "unit": "degrees",
            "source": "S1",
            "status": "established",
            "tier": "A",
        },
        {
            "id": "CL3",
            "text": "Release speed falls as the release angle rises.",
            "source": "S2",
            "status": "established",
            "tier": "A",
        },
        {
            "id": "CL4",
            "text": "In the Lenz-Rappl model the same athlete at 45 degrees releases at 13.44 m/s from 2.23 m, "
            "landing at 20.4 m "
            "instead of 21.0 m: about 2 feet shorter.",
            "value": 20.4,
            "unit": "m",
            "source": "S1",
            "status": "estimate",
            "tier": "A",
        },
    ]
    sb["question_arc"] = {
        "question": "Does 45 degrees throw farthest?",
        "wrong_guess": "Forty-five degrees, like the textbook.",
        "answer_shot": "C08",
        "answer_keywords": ["two feet farther", "2 feet"],
        "micro": [
            {"shot": "C03", "closes": "Top shot putters release at around thirty-eight", "opens": "So who's wrong?"},
            {"shot": "C04", "closes": "", "opens": "So who's wrong, the textbook or the athletes?"},
            {"shot": "C06", "closes": "The math treats your arm like a cannon", "opens": ""},
            {"shot": "C07", "closes": "A lower throw leaves faster", "opens": ""},
        ],
        "takeaway": {"shot": "C09", "text": "For a heavy throw, aim a bit lower and push for speed.", "source": "S2"},
    }
    sb["thumbnail"] = {
        "variants": [
            {
                "id": "T1",
                "archetype": "big_number",
                "number": "45°",
                "text": "NOT THE BEST",
                "accent": "#9FB4FF",
                "zoom": 1.0,
                "focus": [0.5, 0.5],
                "frame": {"shot": "C02", "u": 0.85},
                "emotion": "disbelief",
                "why": "Breaks a rule people learned at school.",
            },
            {
                "id": "T2",
                "archetype": "vs",
                "text": "38° BEATS 45°",
                "frame": {"shot": "C04", "u": 0.9},
                "emotion": "curiosity",
                "why": "Two paths, one winner.",
            },
            {
                "id": "T3",
                "archetype": "before_disaster",
                "text": "AIM LOWER",
                "zoom": 1.0,
                "frame": {"shot": "C08", "u": 0.8},
                "emotion": "surprise",
                "why": "A short order that goes against intuition.",
            },
        ]
    }
    sb["publish"] = publish(
        "best throwing angle",
        [
            "Best Throwing Angle? It Isn't 45 Degrees",
            "Why Shot Putters Never Aim at 45 Degrees",
            "The Textbook Throwing Angle Is Too High",
        ],
        ["search", "curiosity", "contrast"],
        "Starts with the search phrase and answers it honestly.",
        "Physics class says 45 degrees throws farthest. Top shot putters release at around 38, "
        "because the arm pushes slower as the angle "
        "gets steeper. This applies to shot put, not every sport.",
        "Lenz & Rappl (2010), arXiv:1007.3689; Linthorne (2001), J Sports Sci.",
        [
            "best throwing angle",
            "45 degrees",
            "projectile motion",
            "shot put physics",
            "shot put angle",
            "sports science",
            "physics of throwing",
            "release angle",
        ],
        "What angle did your physics teacher tell you?",
        "Physics class said 45 degrees. Shot putters use about 38. Here's why.",
        ["physics", "shotput", "sportsscience", "learnontiktok"],
        "what is the best angle to throw",
        "What angle would you pick?",
        ["Physics", "ShotPut", "Science"],
    )
    sb["shots"] = shots
    return sb


def during(pid, kind, *spans, fade=0.12, **kw):
    """Vật chỉ hiện trong vài cảnh của cú máy: spans = (cảnh vào, u vào, cảnh ra, u ra); hiện dần, tắt dần."""
    keys = []
    for s0, u0, s1, u1 in spans:
        keys += [
            {"shot": s0, "u": max(0, u0 - 0.001), "reveal": 0, "opacity": 0, "visible": True},
            {"shot": s0, "u": u0 + fade, "reveal": 1, "opacity": 1},
            {"shot": s1, "u": max(0, u1 - 0.06), "opacity": 1},
            {"shot": s1, "u": u1, "opacity": 0},
            {"shot": s1, "u": min(1, u1 + 0.001), "visible": False},
        ]
    return {"id": pid, "type": kind, "visible": False, "reveal": 0, "opacity": 0, "keys": keys, **kw}


def at(sid, u, **kw):
    return {"shot": sid, "u": u, **kw}


def take_shot(sid, beat, story, vo, sec, claims=(), anchor=None):
    s = shot(sid, beat, story, vo, sec, [], None, claims=claims, anchor=anchor or vo.rstrip(".?!").split()[-1])
    s["code"]["params"] = {"take": "T1"}
    return s


def traffic_take():
    """Một thế giới, một cú máy (D-039): sa bàn đường vòng; đồng hồ mô phỏng tua tới/lui, máy bay qua từng ý."""
    clock = [
        at("C01", 0, t=36),
        at("C02", 0, t=40.5),
        at("C02", 0.9, t=43),
        at("C03", 0.45, t=0),
        at("C04", 0, t=1.4),
        at("C04", 1, t=4.0),
        at("C05", 0.15, t=5.5),
        at("C05", 1, t=22),
        at("C06", 0.3, t=3.0),
        at("C06", 1, t=5.4),
        at("C07", 0.2, t=6.0),
        at("C07", 1, t=7.4),
        at("C08", 0.12, t=9),
        at("C08", 1, t=24),
        at("C09", 0, t=26),
        at("C09", 1, t=39),
        at("C10", 1, t=54),
        at("C11", 0.4, t=30),
        at("C12", 0.0, t=30),
        at("C12", 1, t=36),
    ]
    cars = {
        "id": "ring",
        "type": "traffic_ring",
        "at": [0, 0, 0],
        "n": 22,
        "length_m": 230,
        "brake_at": 4,
        "car_scale": 0.94,
        "mark": [0],
        "mark_on": 0,
        "sim": clock,
        "fewer": {
            "n": 16,
            "brake_at": 4,
            "from": at("C11", 0.02),
            "to": at("C11", 0.3),
            "back": [at("C12", 0.05), at("C12", 0.45)],
            "sim": [at("C11", 0, t=0), at("C11", 0.3, t=3.0), at("C11", 1, t=13)],
        },
        "keys": [
            at("C06", 0.1, mark_on=0),
            at("C06", 0.3, mark_on=1),
            at("C08", 0.0, mark_on=1),
            at("C08", 0.2, mark_on=0),
        ],
    }
    chip = {"size": 0.042}
    props = [
        {"id": "road", "type": "road_ring", "at": [0, 0, 0], "frame": False},
        cars,
        *(
            {
                "id": f"crew{i}",
                "type": "mannequin",
                "pose": "stand",
                "at": [x, 0, z],
                "rot": [0, ry, 0],
                "scale": 0.15,
                "frame": False,
            }
            for i, (x, z, ry) in enumerate(((0.26, 0.1, -60), (-0.2, 0.24, 140)))
        ),
        during("n22", "label_chip", ("C03", 0.45, "C04", 0.1), at=[0, 0.75, 0], text="22 CARS", side="center", **chip),
        during("r0", "focus_ring", ("C06", 0.3, "C07", 0.15), of="ring", index=0, r=0.27, color="accent"),
        during(
            "t0",
            "name_chip",
            ("C06", 0.36, "C07", 0.12),
            of="ring",
            index=0,
            text="BRAKES",
            color="accent",
            side="up",
            offset=[0, 3.6],
            **chip,
        ),
        during("r21", "focus_ring", ("C07", 0.2, "C08", 0.06), of="ring", index=21, r=0.27, color="mean_b"),
        during(
            "t21",
            "name_chip",
            ("C07", 0.4, "C08", 0.04),
            of="ring",
            index=21,
            text="BRAKES HARDER",
            color="mean_b",
            side="up",
            offset=[0, 3.6],
            **chip,
        ),
        during(
            "back",
            "arrow_thin",
            ("C09", 0.3, "C10", 0.05),
            of="ring",
            index="jam",
            radial=-0.62,
            dir="back",
            len=1.1,
            color="mean_b",
        ),
        during(
            "mph",
            "label_chip",
            ("C09", 0.55, "C10", 0.05),
            at=[0, 0.75, 0],
            text="12 MPH BACKWARD",
            color="mean_b",
            side="center",
            **chip,
        ),
        during("r9", "focus_ring", ("C10", 0.15, "C10", 0.99), of="ring", index=9, r=0.27, color="mean_a"),
        during(
            "space", "label_chip", ("C11", 0.3, "C12", 0.02), at=[0, 0.75, 0], text="MORE SPACE", side="center", **chip
        ),
    ]
    mid = [0, 0, 0.35]
    flight = [
        at("C01", 0, of="ring", index="jam", look_offset=[0, 0.02, 0], dist=1.35, elev=9, azim=58),
        at("C01", 0.85, of="ring", index="jam", look_offset=[0, 0.0, 0], dist=2.0, elev=17, azim=30),
        at("C02", 0.6, look=[0, 0, 0.5], dist=11, elev=33, azim=-14),
        at("C03", 0.45, look=mid, dist=17.5, elev=79, azim=-42),
        at("C03", 0.95, look=mid, dist=17, elev=76, azim=-52),
        at("C04", 0.45, of="ring", index=17, look_offset=[0, 0.05, 0], dist=1.6, elev=14, azim=-78),
        at("C04", 0.92, of="ring", index=17, look_offset=[0, 0.05, 0], dist=1.9, elev=17, azim=-60),
        at("C05", 0.5, look=mid, dist=13.5, elev=48, azim=-20),
        at("C05", 0.95, look=mid, dist=15, elev=58, azim=2),
        at("C06", 0.4, of="ring", index=0, look_offset=[0, 0.1, 0], dist=1.6, elev=20, azim=40),
        at("C06", 0.95, of="ring", index=0, look_offset=[0, 0.1, 0], dist=1.8, elev=22, azim=56),
        at("C07", 0.35, of="ring", index=21, look_offset=[0, 0.1, 0], dist=1.7, elev=18, azim=74),
        at("C07", 0.95, of="ring", index=21, look_offset=[0, 0.1, 0], dist=1.9, elev=22, azim=90),
        at("C08", 0.5, look=[0, 0, 0.5], dist=11.5, elev=32, azim=120),
        at("C08", 0.95, look=mid, dist=13.5, elev=48, azim=140),
        at("C09", 0.35, look=mid, dist=17.5, elev=79, azim=170),
        at("C09", 0.95, look=mid, dist=17, elev=75, azim=182),
        at("C10", 0.4, of="ring", index=9, look_offset=[0, 0.12, 0], dist=2.6, elev=20, azim=206),
        at("C10", 0.95, of="ring", index=9, look_offset=[0, 0.12, 0], dist=3.4, elev=26, azim=226),
        at("C11", 0.35, look=mid, dist=14, elev=54, azim=290),
        at("C11", 0.92, look=mid, dist=15, elev=60, azim=310),
        at("C12", 0.6, of="ring", index="jam", look_offset=[0, 0.0, 0], dist=1.9, elev=15, azim=392),
        at("C12", 1, of="ring", index="jam", look_offset=[0, 0.02, 0], dist=1.35, elev=9, azim=418),
    ]
    return {
        "set": "black",
        "floor": {"y": -0.14, "radius": 13},
        "halo_of": "ring",
        "props": props,
        "flight": [{"fov": 30, **k} for k in flight],
        "shadow_ext": 4.6,
    }


def traffic():
    shots = [
        take_shot("C01", "hook", "hook", "Why does traffic stop for no reason?", 2.9, anchor="traffic"),
        take_shot("C02", "setup", "setup", "You'd blame a crash up ahead.", 2.0, anchor="crash"),
        take_shot(
            "C03", "setup", "evidence", "So scientists put twenty-two cars on a circle.", 3.0, ["CL1"], "twenty-two"
        ),
        take_shot(
            "C04", "setup", "evidence", "No lights, no exits, everyone told to hold one speed.", 3.2, ["CL1"], "speed"
        ),
        take_shot("C05", "escalate", "rehook", "But then a jam appeared out of nowhere.", 2.8, ["CL1"], "jam"),
        take_shot(
            "C06", "escalate", "mechanism", "It can start with one driver tapping the brakes.", 3.0, ["CL2"], "brakes"
        ),
        take_shot(
            "C07",
            "escalate",
            "mechanism",
            "The car behind reacts late, so it brakes a bit harder.",
            3.4,
            ["CL2"],
            "harder",
        ),
        take_shot(
            "C08",
            "escalate",
            "mechanism",
            "Car after car, it grows, until someone stops completely.",
            3.6,
            ["CL2"],
            "stops",
        ),
        take_shot(
            "C09",
            "payoff",
            "answer",
            "The jam is a wave, rolling backward at about twelve miles an hour.",
            4.2,
            ["CL3"],
            "wave",
        ),
        take_shot("C10", "payoff", "evidence", "Every car still drives forward.", 3.0, ["CL3"], "forward"),
        take_shot("C11", "twist", "takeaway", "Leave more space, and that brake fades away.", 3.6, ["CL4"], "space"),
        take_shot("C12", "twist", "loop", "No crash needed, just one tap of the brakes.", 3.2, anchor="brakes"),
    ]
    sb = base(
        "why-do-phantom-traffic-jams-happen",
        "Why phantom traffic jams form without any cause on the road",
        "Why Do Phantom Traffic Jams Happen?",
        "Why does traffic stop for no reason?",
        narrative="mystery",
        archetype="mystery_reveal",
        story={"lead": "traffic_ring", "world": "studio", "places": ["studio"]},
    )
    sb["takes"] = {"T1": traffic_take()}
    sb["story_hud"]["steps"] = [
        {"shot": "C01", "text": "THE GHOST JAM"},
        {"shot": "C03", "text": "THE TEST"},
        {"shot": "C06", "text": "ONE BRAKE"},
        {"shot": "C09", "text": "THE WAVE"},
        {"shot": "C11", "text": "THE FIX"},
    ]
    sb["sources"] = [
        {
            "id": "S1",
            "title": "Traffic jams without bottlenecks: experimental evidence for "
            "the physical mechanism of the formation of a jam",
            "publisher": "New Journal of Physics 10:033001 (Sugiyama et al.)",
            "year": 2008,
            "url": "https://sciencedaily.com/releases/2008/03/080304075707.htm",
            "kind": "paper",
        },
        {
            "id": "S2",
            "title": "Phase transition in traffic jam experiment on a circuit",
            "publisher": "New Journal of Physics 15:103034 (Tadaki et al.)",
            "year": 2013,
            "url": "https://ir.library.osaka-u.ac.jp/repo/ouka/all/93261/NewJPhys_15_103034.pdf",
            "kind": "paper",
        },
    ]
    sb["claims"] = [
        {
            "id": "CL1",
            "text": "22 cars drove a 230 m circular track, asked to hold 30 km/h; a jam formed with no bottleneck.",
            "value": 22,
            "unit": "cars",
            "source": "S1",
            "status": "established",
            "tier": "A",
        },
        {
            "id": "CL2",
            "text": "Small speed fluctuations grow from car to car when traffic is dense enough, until cars stop.",
            "source": "S1",
            "status": "established",
            "tier": "A",
        },
        {
            "id": "CL3",
            "text": "The jam cluster moves backward at about 20 km/h (12 mph), about the same as on real expressways.",
            "value": 12,
            "unit": "mph",
            "source": "S2",
            "status": "established",
            "tier": "A",
        },
        {
            "id": "CL4",
            "text": "Below a critical density of cars, traffic keeps flowing and no jam forms.",
            "source": "S2",
            "status": "established",
            "tier": "A",
        },
    ]
    sb["question_arc"] = {
        "question": "Why does traffic stop for no reason?",
        "wrong_guess": "A crash up ahead.",
        "answer_shot": "C09",
        "answer_keywords": ["wave"],
        "micro": [
            {
                "shot": "C03",
                "closes": "You'd blame a crash up ahead",
                "opens": "So scientists put twenty-two cars on a circle",
            },
            {"shot": "C05", "closes": "A jam appeared", "opens": "Out of nowhere?"},
            {"shot": "C07", "closes": "It can start with one driver tapping the brakes", "opens": ""},
            {"shot": "C08", "closes": "Car after car, it grows", "opens": ""},
        ],
        "takeaway": {
            "shot": "C11",
            "text": "Leave a bigger gap: with more space the same brake fades.",
            "source": "S2",
        },
    }
    sb["thumbnail"] = {
        "variants": [
            {
                "id": "T1",
                "archetype": "before_disaster",
                "text": "TRAFFIC JAM. NO CRASH.",
                "frame": {"shot": "C01", "u": 0.6},
                "emotion": "disbelief",
                "why": "Everyone has sat in one.",
            },
            {
                "id": "T2",
                "archetype": "before_disaster",
                "text": "ONE BRAKE",
                "zoom": 1.0,
                "focus": [0.5, 0.3],
                "frame": {"shot": "C06", "u": 0.45},
                "emotion": "curiosity",
                "why": "One small cause, a big effect.",
            },
            {
                "id": "T3",
                "archetype": "big_number",
                "number": "12 MPH",
                "text": "IT ROLLS BACKWARD AT",
                "zoom": 1.0,
                "frame": {"shot": "C09", "u": 0.6},
                "emotion": "surprise",
                "why": "The jam moves the wrong way.",
            },
        ]
    }
    sb["publish"] = publish(
        "why do phantom traffic jams happen",
        [
            "Why Do Phantom Traffic Jams Happen?",
            "This Traffic Jam Drives Backward",
            "22 Cars, No Crash, and Still a Traffic Jam",
        ],
        ["search", "curiosity", "number"],
        "The exact search phrase; the video answers it with a real experiment.",
        "Traffic can stop with no crash and no roadwork. In a real test, 22 cars on a circle made their own jam. "
        "The animation is a computer "
        "model set up like that test.",
        "Sugiyama et al. (2008), New J. Phys. 10:033001; Tadaki et al. (2013), New J. Phys. 15:103034.",
        [
            "phantom traffic jam",
            "why do phantom traffic jams happen",
            "traffic physics",
            "traffic wave",
            "ghost jam",
            "stop and go traffic",
            "everyday physics",
            "why is there traffic",
        ],
        "Where's the worst phantom jam you've ever sat in?",
        "No crash, no roadwork, still stuck. Here's what makes a phantom traffic jam.",
        ["physics", "traffic", "driving", "learnontiktok"],
        "why do phantom traffic jams happen",
        "Where do you always hit one?",
        ["Physics", "Traffic", "Science"],
    )
    sb["shots"] = shots
    return sb


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--only", choices=("throwing", "traffic"))
    a = ap.parse_args(argv)
    for name, fn in (("throwing", throwing), ("traffic", traffic)):
        if a.only in (None, name):
            sb = fn()
            p = os.path.join(ROOT, "projects", sb["slug"], "storyboard.json")
            os.makedirs(os.path.dirname(p), exist_ok=True)
            save_json(p, sb)
            print(p)


if __name__ == "__main__":
    main()
