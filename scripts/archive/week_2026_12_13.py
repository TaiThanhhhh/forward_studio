# ruff: noqa: E501  (chuỗi khán giả thấy: mô tả/tiêu đề dài, giữ nguyên câu)
"""Tuần 13–19/12/2026: dựng storyboard.json cho 4 video 2D (html scene) — chạy từ gốc repo.

python <this> [slug…]   (không có slug = cả 4)
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, ".")
from vidlib.common import save_json  # noqa: E402

HTML = "html"


def sc(params, **kw):
    return {"engine": HTML, "scene": kw.pop("beat", "scene"), "params": params}


def shot(i, beat, vo, code, sec, claims, tr="cut", sfx=None, **kw):
    d = {
        "id": f"C{i:02d}",
        "beat": beat,
        "vo": vo,
        "mode": "code",
        "code": code,
        "target_sec": sec,
        "transition_in": tr,
        "beat_recipe": "REVEAL_PHOTO",
        "board": {},
        "claims": claims,
        "hold": False,
    }
    if sfx:
        d["sfx"] = sfx
    d.update(kw)
    return d


def cam(*ks):
    return [dict(zip(("u", "x", "y", "z"), k)) for k in ks]


# ------------------------------------------------------------------ bàn tay (toạ độ icon -1..1, y xuống)
def hand_parts(top=4, upto=None, hot=None, thumb=True, role="ink"):
    """Bàn tay nhìn mu: lòng bàn + `top` ngón phía trên (+ ngón cái). upto = chỉ vẽ tới ngón thứ mấy (vẽ dần)."""
    parts = [{"k": "rect", "x": -0.42, "y": -0.05, "w": 0.84, "h": 0.85, "rad": 0.22, "role": role}]
    shown = top if upto is None else max(0, upto - (1 if thumb else 0))
    if thumb and (upto is None or upto >= 1):
        parts.append({"k": "poly", "pts": [[-0.42, 0.5], [-0.8, 0.12], [-0.7, 0.0], [-0.4, 0.2]], "role": role})
    hs = {4: [0.66, 0.8, 0.74, 0.54], 5: [0.6, 0.76, 0.82, 0.74, 0.54]}[top]
    w = 0.18 if top == 4 else 0.15
    gap = (0.84 - top * w) / (top - 1)
    for i in range(min(shown, top)):
        x = -0.42 + i * (w + gap)
        parts.append(
            {
                "k": "rect",
                "x": round(x, 3),
                "y": round(0.04 - hs[i], 3),
                "w": w,
                "h": hs[i],
                "rad": round(w / 2, 3),
                "role": "hot" if hot == i else role,
            }
        )
    return {"parts": parts}


def finger_tip(top, i, x, y, size):
    hs = {4: [0.66, 0.8, 0.74, 0.54], 5: [0.6, 0.76, 0.82, 0.74, 0.54]}[top]
    w = 0.18 if top == 4 else 0.15
    gap = (0.84 - top * w) / (top - 1)
    fx = -0.42 + i * (w + gap) + w / 2
    fy = 0.04 - hs[i]
    return round(x + fx * size / 2 / 1080, 4), round(y + fy * size / 2 / 1920, 4)


FINGER = {"parts": [{"k": "rect", "x": -0.2, "y": -0.9, "w": 0.4, "h": 1.8, "rad": 0.2, "role": "ink"}]}


def bones(top=5):
    """Khung xương bàn tay (nét mảnh) khớp với hand_parts(top)."""
    hs = {4: [0.66, 0.8, 0.74, 0.54], 5: [0.6, 0.76, 0.82, 0.74, 0.54]}[top]
    w = 0.18 if top == 4 else 0.15
    gap = (0.84 - top * w) / (top - 1)
    parts = []
    for i in range(top):
        cx = -0.42 + i * (w + gap) + w / 2
        y0 = 0.7
        y1 = 0.04 - hs[i] + 0.06
        mid1 = y0 - (y0 - 0.0) * 1.0
        parts.append({"k": "line", "pts": [[round(cx * 0.7, 3), y0], [round(cx, 3), mid1]], "role": "cold"})
        seg = (mid1 - y1) / 3
        for j in range(3):
            a = mid1 - j * seg
            parts.append(
                {
                    "k": "line",
                    "pts": [[round(cx, 3), round(a - 0.02, 3)], [round(cx, 3), round(a - seg + 0.02, 3)]],
                    "role": "cold",
                }
            )
            parts.append({"k": "circle", "x": round(cx, 3), "y": round(a, 3), "r": 0.03, "role": "cold"})
    parts.append({"k": "line", "pts": [[-0.3, 0.7], [-0.6, 0.18]], "role": "cold"})
    parts.append({"k": "line", "pts": [[-0.6, 0.18], [-0.72, 0.04]], "role": "cold"})
    return {"parts": parts}


# ------------------------------------------------------------------ 1. AI vẽ thừa ngón
def ai_fingers():
    H6 = hand_parts(5, hot=3)
    shots = [
        shot(
            1,
            "hook",
            "Ask an AI to draw a hand, and it might give you six fingers.",
            sc(
                {
                    "backdrop": {"kind": "office", "floor": 0.66, "dim": 1.0},
                    "actors": [
                        {"id": "lp", "icon": "laptop", "x": 0.5, "y": 0.56, "size": 560},
                        {
                            "id": "h",
                            "icon": H6,
                            "x": 0.5,
                            "y": 0.5,
                            "size": 150,
                            "keys": [
                                {"u": 0.25, "size": 150, "y": 0.5},
                                {"u": 0.8, "size": 600, "y": 0.4, "z": -0.3, "ease": "easeOut"},
                            ],
                        },
                    ],
                    "labels": [{"text": "six fingers", "of": "h", "u": 0.74, "role": "hot", "size": 58}],
                    "fx": [{"kind": "sparkle", "at": "h", "u": 0.3}],
                    "camera": cam((0, 0.5, 0.5, 0), (1, 0.5, 0.47, 0.1)),
                }
            ),
            4.4,
            ["K1"],
            sfx=["glitch"],
        ),
        shot(
            2,
            "setup",
            "In the photos it learned from, hands are tiny, half hidden, or gripping something.",
            sc(
                {
                    "backdrop": {"kind": "studio", "floor": 0.66, "dim": 1.0},
                    "actors": [
                        {
                            "id": "p",
                            "icon": "rig:casualf:idle",
                            "view": "front",
                            "hold": "cup",
                            "x": 0.36,
                            "y": 0.5,
                            "size": 820,
                        },
                        {"id": "f1", "icon": "image", "x": 0.82, "y": 0.62, "size": 170, "z": 1.5, "verb": "float"},
                    ],
                    "lenses": [
                        {
                            "of": "p.hand",
                            "x": 0.72,
                            "y": 0.3,
                            "r": 0.2,
                            "u": 0.3,
                            "title": "THE HAND",
                            "actors": [
                                {"icon": "hand", "x": 0.42, "y": 0.56, "size": 230},
                                {"icon": "cup", "x": 0.58, "y": 0.58, "size": 330},
                            ],
                        }
                    ],
                    "labels": [{"text": "tiny, half hidden", "of": "p.hand", "u": 0.55, "size": 50}],
                    "camera": cam((0, 0.48, 0.5, 0), (1, 0.52, 0.48, 0.08)),
                }
            ),
            5.6,
            ["K1"],
            tr="whip_match",
        ),
        shot(
            3,
            "escalate",
            "Faces look straight at the camera. Hands almost never do.",
            sc(
                {
                    "backdrop": {"kind": "studio", "floor": 0.66, "dim": 1.0},
                    "actors": [
                        {
                            "id": "f",
                            "icon": "rig:office:idle",
                            "view": "front",
                            "x": 0.3,
                            "y": 0.5,
                            "size": 780,
                            "focus": "head",
                        },
                        {
                            "id": "h1",
                            "icon": "hand",
                            "x": 0.74,
                            "y": 0.32,
                            "size": 190,
                            "rot": 20,
                            "in": 0.48,
                            "keys": [{"u": 0.48, "rot": 20}, {"u": 1, "rot": 50}],
                        },
                        {
                            "id": "h2",
                            "icon": "hand",
                            "x": 0.8,
                            "y": 0.47,
                            "size": 170,
                            "rot": 140,
                            "in": 0.55,
                            "z": 0.6,
                            "keys": [{"u": 0.55, "rot": 140}, {"u": 1, "rot": 110}],
                        },
                        {
                            "id": "h3",
                            "icon": "hand",
                            "x": 0.7,
                            "y": 0.6,
                            "size": 150,
                            "rot": 250,
                            "in": 0.62,
                            "z": 1.2,
                            "keys": [{"u": 0.62, "rot": 250}, {"u": 1, "rot": 280}],
                        },
                    ],
                    "labels": [
                        {"text": "same angle", "of": "f.head", "u": 0.12, "out": 0.5},
                        {"text": "every angle", "of": "h2", "u": 0.66, "role": "hot"},
                    ],
                    "camera": cam((0, 0.42, 0.5, 0), (1, 0.56, 0.49, 0.06)),
                }
            ),
            4.8,
            ["K1"],
        ),
        shot(
            4,
            "escalate",
            "So it learns what a finger looks like. But not how many belong on a hand.",
            sc(
                {
                    "depth": True,
                    "actors": [
                        {"id": "c", "icon": "chip", "x": 0.5, "y": 0.56, "size": 380},
                        *[
                            {"id": f"ph{i}", "icon": "image", "x": x, "y": 0.26, "size": 170, "z": 0.8}
                            for i, x in enumerate((0.22, 0.5, 0.78))
                        ],
                        *[
                            {
                                "id": f"fg{i}",
                                "icon": FINGER,
                                "x": x,
                                "y": 0.26,
                                "size": 120,
                                "in": 0.08 + 0.07 * i,
                                "keys": [
                                    {"u": 0.08 + 0.07 * i, "x": x, "y": 0.26},
                                    {"u": 0.42 + 0.06 * i, "x": 0.44 + 0.04 * i, "y": 0.5, "size": 80, "ease": "easeIn"},
                                ],
                            }
                            for i, x in enumerate((0.22, 0.5, 0.78, 0.36))
                        ],
                    ],
                    "labels": [
                        {"text": "finger: learned", "of": "c", "u": 0.64, "out": 0.82},
                        {"text": "count: never", "of": "c", "u": 0.84, "role": "hot"},
                    ],
                    "camera": cam((0, 0.5, 0.46, 0), (1, 0.5, 0.5, 0.12)),
                }
            ),
            5.2,
            ["K2"],
            tr="whip_match",
        ),
        None,  # C05 dựng bên dưới
        shot(
            6,
            "escalate",
            "Some researchers think it's deeper: it never learned a hand's shape in three dimensions.",
            sc(
                {
                    "backdrop": {"kind": "office", "floor": 0.7, "dim": 1.0},
                    "actors": [
                        {
                            "id": "flat",
                            "icon": H6,
                            "x": 0.5,
                            "y": 0.45,
                            "size": 560,
                            "keys": [
                                {"u": 0, "rot": -6, "alpha": 1},
                                {"u": 0.36, "alpha": 1},
                                {"u": 0.5, "alpha": 0.3},
                                {"u": 1, "rot": 6, "alpha": 0.3},
                            ],
                        },
                        {
                            "id": "bn",
                            "icon": bones(5),
                            "x": 0.5,
                            "y": 0.45,
                            "size": 560,
                            "truth": "hypothesis",
                            "in": 0.38,
                            "keys": [{"u": 0, "rot": -6}, {"u": 1, "rot": 6}],
                        },
                    ],
                    "labels": [
                        {"text": "flat pixels", "of": "flat", "u": 0.12, "out": 0.4},
                        {"text": "a hand in 3D?", "of": "bn", "u": 0.5, "role": "cold"},
                    ],
                    "camera": cam((0, 0.5, 0.47, 0), (1, 0.5, 0.45, 0.1)),
                }
            ),
            5.2,
            ["K3"],
            tr="iris_match",
        ),
        shot(
            7,
            "twist",
            "It can paint a perfect finger. It just can't reliably count to five.",
            sc(
                {
                    "backdrop": {"kind": "office", "floor": 0.66, "dim": 1.0},
                    "actors": [
                        {"id": "lp", "icon": "laptop", "x": 0.5, "y": 0.56, "size": 560},
                        {
                            "id": "h",
                            "icon": H6,
                            "x": 0.5,
                            "y": 0.4,
                            "size": 600,
                            "z": -0.3,
                            "keys": [
                                {"u": 0, "size": 600, "y": 0.4, "z": -0.3},
                                {"u": 0.55, "size": 600, "y": 0.4, "z": -0.3},
                                {"u": 1, "size": 150, "y": 0.5, "z": 0, "ease": "smooth"},
                            ],
                        },
                    ],
                    "labels": [
                        {"text": "perfect finger", "of": "h", "u": 0.08, "out": 0.42},
                        {"text": "count: six", "of": "h", "u": 0.48, "out": 0.85, "role": "hot"},
                    ],
                    "camera": cam((0, 0.5, 0.47, 0.1), (1, 0.5, 0.5, 0)),
                }
            ),
            4.6,
            ["K2"],
        ),
    ]
    # C05 — vẽ dần từng ngón, cây cọ đi qua đầu từng ngón; không có bộ đếm
    X, Y, S = 0.5, 0.5, 520
    stages, brush_keys = [], []
    n = 6  # ngón cái + 5 ngón
    for k in range(n + 1):
        u0 = 0.08 + k * 0.11
        st = {"id": f"s{k}", "icon": hand_parts(5, upto=k, hot=3), "x": X, "y": Y, "size": S, "in": u0 - 0.001 if k else 0}
        if k < n:
            st["out"] = u0 + 0.11
        stages.append(st)
        if k >= 2:
            tx, ty = finger_tip(5, k - 2, X, Y, S)
            brush_keys.append({"u": round(u0, 3), "x": tx + 0.06, "y": ty - 0.03, "ease": "smooth"})
        elif k == 1:
            brush_keys.append({"u": round(u0, 3), "x": X - 0.2, "y": Y - 0.02})
    shots[4] = shot(
        5,
        "payoff",
        "It paints finger after finger, and nothing inside it counts them.",
        sc(
            {
                "backdrop": {"kind": "studio", "floor": 0.7, "dim": 1.0},
                "actors": [
                    {"id": "cv", "icon": "frame", "x": X, "y": Y - 0.01, "size": 760, "role": "dim"},
                    *stages,
                    {"id": "b", "icon": "brush", "x": X - 0.25, "y": Y + 0.05, "size": 170, "keys": brush_keys},
                ],
                "labels": [{"text": "no counter", "of": "b", "u": 0.6, "role": "hot"}],
                "fx": [
                    {
                        "kind": "sparkle",
                        "x": finger_tip(5, 3, X, Y, S)[0],
                        "y": finger_tip(5, 3, X, Y, S)[1],
                        "u": 0.08 + 5 * 0.11,
                    }
                ],
                "camera": cam((0, 0.5, 0.5, 0), (1, 0.5, 0.48, 0.1)),
            }
        ),
        5.4,
        ["K2"],
    )

    return {
        "slug": "why-ai-draws-extra-fingers",
        "topic": "Why AI image generators draw extra fingers: hands are rare, small and hidden in training photos, and the model never counts",
        "title": "Why Can't AI Draw Hands? It Never Counts",
        "series": "behind-the-screen",
        "hook": "Ask an AI to draw a hand, and it might give you six fingers.",
        "truth": "Disputed",
        "universe": "D",
        "style": "sticker-explainer-black",
        "voice": "River",
        "narrative": "mystery",
        "archetype": "forensic_dossier",
        "format_family": "fast_tech_autopsy",
        "assembly": "cuts",
        "length_profile": "explainer",
        "captions": "studio_clean",
        "outro": {"mode": "loop", "bridge_frames": 8},
        "shots": shots,
        "thumbnail": {
            "variants": [
                {
                    "id": "T1",
                    "archetype": "red_circle",
                    "text": "SIX FINGERS?",
                    "frame": {"shot": "C01", "u": 0.95},
                    "circle": "h",
                    "emotion": "curiosity",
                    "why": "Restates the hook: the six-finger hand everyone has seen.",
                },
                {
                    "id": "T2",
                    "archetype": "big_number",
                    "number": "6",
                    "text": "6 FINGERS",
                    "frame": {"shot": "C05", "u": 0.95},
                    "emotion": "disbelief",
                    "why": "One number the video explains.",
                },
                {
                    "id": "T3",
                    "archetype": "split",
                    "text": "HANDS HIDE",
                    "frame": {"shot": "C03", "u": 0.9},
                    "emotion": "curiosity",
                    "why": "Faces vs hands: the data reason in one picture.",
                },
            ]
        },
        "publish": publish(
            "why can't ai draw hands",
            [
                "Why Can't AI Draw Hands? It Never Counts",
                "AI Can Paint a Perfect Finger, Not Five",
                "Why AI Gives Hands Six Fingers",
            ],
            ["search", "contrast", "curiosity"],
            "Why can't AI draw hands? In the photos image generators learn from, hands are small, half hidden or gripping "
            "something, while faces look straight at the camera. The model learns what a finger looks like, not how many belong "
            "on a hand, and nothing inside it counts. Some researchers add that it never learned a hand's 3D shape. "
            "Sources: PetaPixel (2023, Stability AI); BBC Science Focus (2023); The Conversation (2023).",
            ["ai", "aiart", "tech"],
            [
                "why can't ai draw hands",
                "ai hands",
                "ai six fingers",
                "ai extra fingers",
                "ai image generator",
                "how ai images work",
                "stable diffusion hands",
                "ai art explained",
            ],
            "What's the weirdest thing an AI has drawn for you?",
            "AI can paint a perfect finger… it just can't count to five 🖐️ Here's why AI hands get six fingers.",
            ["ai", "aiart", "techtok", "learnontiktok"],
            "why ai can't draw hands",
        ),
        "sources": [
            {
                "id": "S1",
                "title": "Why AI image generators can't get hands right",
                "publisher": "PetaPixel",
                "year": 2023,
                "url": "https://petapixel.com/2023/03/02/why-ai-image-generators-cant-get-hands-right/",
                "kind": "news",
            },
            {
                "id": "S2",
                "title": "Why AI-generated hands are the stuff of nightmares, explained by a scientist",
                "publisher": "BBC Science Focus",
                "year": 2023,
                "url": "https://www.sciencefocus.com/future-technology/why-ai-generated-hands-are-the-stuff-of-nightmares-explained-by-a-scientist",
                "kind": "news",
            },
            {
                "id": "S3",
                "title": "If AI image generators are so smart, why do they struggle to write and count?",
                "publisher": "The Conversation",
                "year": 2023,
                "url": "https://theconversation.com/if-ai-image-generators-are-so-smart-why-do-they-struggle-to-write-and-count-208485",
                "kind": "news",
            },
        ],
        "claims": [
            {
                "id": "K1",
                "text": "In image training data, hands are less visible than faces: often small, partly hidden or holding objects",
                "source": "S1",
                "status": "established",
            },
            {
                "id": "K2",
                "text": "Image generators learn pixel patterns and struggle to count; nothing in them counts fingers",
                "source": "S3",
                "status": "established",
            },
            {
                "id": "K3",
                "text": "A UCL computer scientist argues 2D image generators have no concept of a hand's 3D geometry",
                "source": "S2",
                "status": "disputed",
            },
        ],
    }


def publish(kw, titles, angles, desc, tags3, tags, pinned, tt_caption, tt_tags, tt_query, category="science_tech"):
    return {
        "primary_keyword": kw,
        "titles": titles,
        "description": desc,
        "hashtags": tags3,
        "youtube_shorts": {
            "titles": titles,
            "title_angles": angles,
            "title_why": "Title 1 is the exact phrase people type, keyword first.",
            "description": desc,
            "hashtags": tags3,
            "tags": tags,
            "pinned_comment": pinned,
            "category": category,
        },
        "tiktok": {"caption": tt_caption, "hashtags": tt_tags, "search_query": tt_query, "comment_hook": pinned},
    }


# ------------------------------------------------------------------ 2. cơ run khi tập
def muscle_shake():
    TEAM = "musclefiber"
    tx = [0.2, 0.33, 0.46, 0.59, 0.72, 0.85]

    def teams(dim_at=None, back_at=None, y=0.3, size=150):
        out = []
        for i, x in enumerate(tx):
            a = {
                "id": f"t{i}",
                "icon": TEAM,
                "x": x,
                "y": y,
                "size": size,
                "verb": "heartbeat",
                "args": {"bpm": 96 + 13 * i, "amp": 0.1},
            }
            ks = []
            if dim_at and i in (1, 3, 4):
                ks += [
                    {"u": dim_at + 0.06 * [1, 3, 4].index(i), "alpha": 1},
                    {"u": dim_at + 0.06 * [1, 3, 4].index(i) + 0.08, "alpha": 0.18},
                ]
            if back_at and i in (1, 3, 4):
                ks += [
                    {"u": 0, "alpha": 0.18},
                    {"u": back_at + 0.06 * [1, 3, 4].index(i), "alpha": 0.18},
                    {"u": back_at + 0.06 * [1, 3, 4].index(i) + 0.1, "alpha": 1},
                ]
            if ks:
                a["keys"] = ks
            out.append(a)
        return out

    def rep(y0, y1, jerky=False, u0=0.15, u1=0.85):
        if not jerky:
            return [{"u": u0, "y": y0}, {"u": u1, "y": y1, "ease": "smooth"}]
        ks, n = [], 7
        for j in range(n + 1):
            u = u0 + (u1 - u0) * j / n
            y = y0 + (y1 - y0) * j / n + (0.018 if j % 2 else -0.006) * (0 < j < n)
            ks.append({"u": round(u, 3), "y": round(y, 4), "ease": "easeOut" if j % 2 else "easeIn"})
        return ks

    shots = [
        shot(
            1,
            "hook",
            "Muscle shaking during a workout isn't weakness leaving your body.",
            sc(
                {
                    "backdrop": {"kind": "gym", "floor": 0.68, "dim": 0.95},
                    "actors": [
                        {
                            "id": "l",
                            "icon": "rig:lifter:curl",
                            "view": "side",
                            "x": 0.46,
                            "y": 0.5,
                            "size": 900,
                            "keys": [{"u": 0.35, "verb": "shake", "dur": 2.4, "args": {"amp": 0.03, "freq": 14}}],
                        }
                    ],
                    "labels": [{"text": "last reps", "x": 0.76, "y": 0.4, "u": 0.3, "out": 0.8, "fixed": True}],
                    "camera": cam((0, 0.48, 0.52, 0), (1, 0.52, 0.46, 0.22)),
                }
            ),
            4.6,
            ["K2"],
            sfx=["heartbeat"],
        ),
        shot(
            2,
            "setup",
            "Every muscle runs on teams called motor units, each fired by one nerve cell.",
            sc(
                {
                    "backdrop": {"kind": "gym", "floor": 0.68, "dim": 0.95},
                    "actors": [
                        {
                            "id": "l",
                            "icon": "rig:lifter:curl",
                            "view": "side",
                            "x": 0.3,
                            "y": 0.5,
                            "size": 860,
                            "freeze": 0.05,
                        }
                    ],
                    "lenses": [
                        {
                            "of": "l.arm",
                            "x": 0.68,
                            "y": 0.36,
                            "r": 0.27,
                            "u": 0.12,
                            "title": "ONE TEAM",
                            "actors": [
                                {"icon": "neuron", "x": 0.22, "y": 0.5, "size": 260},
                                {"icon": TEAM, "x": 0.7, "y": 0.5, "size": 380},
                            ],
                            "flow": [
                                {"icon": "dot", "count": 5, "from": [0.3, 0.5], "to": [0.62, 0.5], "size": 26, "speed": 1.2}
                            ],
                        }
                    ],
                    "labels": [{"text": "one nerve, one team", "x": 0.7, "y": 0.58, "u": 0.55, "size": 50, "fixed": True}],
                    "camera": cam((0, 0.45, 0.5, 0), (1, 0.52, 0.47, 0.08)),
                }
            ),
            5.6,
            ["K1"],
            tr="cut",
        ),
        shot(
            3,
            "escalate",
            "Fresh, they fire out of step, so their tugs blur into one smooth pull.",
            sc(
                {
                    "backdrop": {"kind": "gym", "floor": 0.72, "dim": 0.95},
                    "actors": [
                        *teams(),
                        {
                            "id": "d",
                            "icon": "dumbbell",
                            "x": 0.5,
                            "y": 0.62,
                            "size": 260,
                            "marey": {"n": 6, "step": 5, "from": 0.2},
                            "keys": rep(0.62, 0.46),
                        },
                    ],
                    "labels": [
                        {"text": "taking turns", "of": "t2", "u": 0.15, "out": 0.6},
                        {"text": "smooth", "of": "d", "u": 0.7, "role": "cold"},
                    ],
                    "camera": cam((0, 0.5, 0.47, 0), (1, 0.5, 0.48, 0.08)),
                }
            ),
            5.2,
            ["K3"],
        ),
        shot(
            4,
            "escalate",
            "But on the last reps, some teams tire and drop out.",
            sc(
                {
                    "backdrop": {"kind": "gym", "floor": 0.72, "dim": 0.95},
                    "actors": [*teams(dim_at=0.3, y=0.42, size=190)],
                    "labels": [{"text": "teams drop out", "x": 0.5, "y": 0.58, "u": 0.55, "role": "hot"}],
                    "camera": cam((0, 0.5, 0.44, 0), (1, 0.5, 0.44, 0.14)),
                }
            ),
            4.0,
            ["K2"],
            tr="whip_match",
        ),
        shot(
            5,
            "escalate",
            "Fewer teams carry the same bar, and their tugs stop blending.",
            sc(
                {
                    "backdrop": {"kind": "gym", "floor": 0.72, "dim": 0.95},
                    "actors": [
                        *[
                            dict(a, keys=[{"u": 0, "alpha": 0.18}, {"u": 1, "alpha": 0.18}])
                            if a["id"] in ("t1", "t3", "t4")
                            else dict(a, args={"bpm": 150, "amp": 0.2})
                            for a in teams(y=0.42, size=190)
                        ],
                        {"id": "d", "icon": "dumbbell", "x": 0.5, "y": 0.24, "size": 300},
                    ],
                    "arrows": [
                        {"from": "t0", "to": "d", "u": 0.2},
                        {"from": "t2", "to": "d", "u": 0.26},
                        {"from": "t5", "to": "d", "u": 0.32},
                    ],
                    "labels": [{"text": "same weight", "of": "d", "u": 0.4, "out": 0.8}],
                    "camera": cam((0, 0.5, 0.4, 0), (1, 0.5, 0.38, 0.08)),
                }
            ),
            4.8,
            ["K2"],
        ),
        shot(
            6,
            "payoff",
            "The smooth pull breaks into jerky bursts. That's the shake.",
            sc(
                {
                    "backdrop": {"kind": "gym", "floor": 0.72, "dim": 0.95},
                    "actors": [
                        {
                            "id": "d",
                            "icon": "dumbbell",
                            "x": 0.5,
                            "y": 0.62,
                            "size": 260,
                            "marey": {"n": 7, "step": 4, "from": 0.2},
                            "keys": rep(0.62, 0.44, jerky=True),
                        }
                    ],
                    "labels": [{"text": "jerky bursts", "of": "d", "u": 0.5, "role": "hot"}],
                    "camera": cam((0, 0.5, 0.5, 0), (1, 0.5, 0.5, 0.1)),
                }
            ),
            4.6,
            ["K2"],
        ),
        shot(
            7,
            "twist",
            "Rest a minute, the teams come back, and so does the smooth rep.",
            sc(
                {
                    "backdrop": {"kind": "gym", "floor": 0.68, "dim": 0.95},
                    "actors": [
                        *teams(back_at=0.3, y=0.27, size=140),
                        {"id": "l", "icon": "rig:lifter:curl", "view": "side", "x": 0.5, "y": 0.56, "size": 760},
                    ],
                    "labels": [{"text": "one minute later", "x": 0.5, "y": 0.4, "u": 0.1, "out": 0.5}],
                    "camera": cam((0, 0.5, 0.45, 0.1), (1, 0.48, 0.52, 0)),
                }
            ),
            4.8,
            ["K3"],
        ),
    ]
    return {
        "slug": "why-your-muscles-shake-on-the-last-reps",
        "topic": "Why muscles shake during a workout: tired motor units drop out and the rest fire unevenly",
        "title": "Muscle Shaking During Workout, Explained",
        "series": "body-myths",
        "hook": "Muscle shaking during a workout isn't weakness leaving your body.",
        "truth": "True",
        "universe": "B",
        "style": "flat-vector-black",
        "voice": "Eric",
        "narrative": "mystery",
        "archetype": "myth_autopsy",
        "format_family": "illustrated_2d_explainer",
        "assembly": "cuts",
        "length_profile": "explainer",
        "captions": "studio_clean",
        "outro": {"mode": "loop", "bridge_frames": 8},
        "shots": shots,
        "thumbnail": {
            "variants": [
                {
                    "id": "T1",
                    "archetype": "red_circle",
                    "text": "WHY THE SHAKE?",
                    "frame": {"shot": "C01", "u": 0.8},
                    "circle": "l.arm",
                    "emotion": "curiosity",
                    "why": "Everyone who lifts has felt this shake.",
                },
                {
                    "id": "T2",
                    "archetype": "split",
                    "text": "TEAMS DROP OUT",
                    "frame": {"shot": "C04", "u": 0.9},
                    "emotion": "curiosity",
                    "why": "The mechanism in one picture.",
                },
                {
                    "id": "T3",
                    "archetype": "before_disaster",
                    "text": "LAST REPS",
                    "frame": {"shot": "C06", "u": 0.9},
                    "emotion": "curiosity",
                    "why": "The moment the rep turns jerky.",
                },
            ]
        },
        "publish": publish(
            "muscle shaking during workout",
            [
                "Muscle Shaking During Workout, Explained",
                "Why Do My Muscles Shake When I Exercise?",
                "Why the Last Rep Turns Jerky",
            ],
            ["search", "curiosity", "contrast"],
            "Muscle shaking during a workout isn't weakness leaving your body. Each muscle works through motor units, teams of fibers fired by one nerve "
            "cell. Fresh, they fire out of step and blend into a smooth pull; as you tire, some drop out and the rest can't "
            "blend, so the rep turns jerky. Rest brings them back. Sources: Scientific American; Livestrong.",
            ["gym", "fitness", "workout"],
            [
                "why do my muscles shake when i exercise",
                "muscle shaking during workout",
                "muscle shaking after workout",
                "why do muscles shake",
                "motor units",
                "muscle fatigue",
                "last reps",
                "gym science",
            ],
            "Which exercise makes you shake the most?",
            "Muscle shaking during a workout isn't weakness leaving your body 💪 It's your motor units dropping out.",
            ["gym", "fitness", "gymtok", "learnontiktok"],
            "muscle shaking during workout",
            category="education",
        ),
        "sources": [
            {
                "id": "S1",
                "title": "Why do muscles tremble after exercise?",
                "publisher": "Scientific American",
                "year": None,
                "url": "https://www.scientificamerican.com/article/why-do-muscles-tremble-af/",
                "kind": "news",
            },
            {
                "id": "S2",
                "title": "Muscles shaking during a workout? Here's why",
                "publisher": "Livestrong",
                "year": None,
                "url": "https://livestrong.com/article/457739-shaking-muscles-while-you-exercise",
                "kind": "news",
            },
        ],
        "claims": [
            {
                "id": "K1",
                "text": "Muscles contract through motor units: a motor nerve cell and the fibers it fires",
                "source": "S1",
                "status": "established",
            },
            {
                "id": "K2",
                "text": "With fatigue some motor units stop working; fewer units carry the load and the contraction trembles",
                "source": ["S1", "S2"],
                "status": "established",
            },
            {
                "id": "K3",
                "text": "Fresh motor units fire asynchronously so the pull looks smooth; units recover with rest",
                "source": ["S1", "S2"],
                "status": "established",
            },
        ],
    }


# ------------------------------------------------------------------ 3. GPS & tương đối
def gps():
    ORBIT = {"parts": [{"k": "arc", "x": 0, "y": 0, "r": 0.95, "a0": 0, "a1": 6.283, "role": "dim"}]}
    RING = lambda r, role: {"parts": [{"k": "arc", "x": 0, "y": 0, "r": r, "a0": 0, "a1": 6.283, "role": role}]}  # noqa: E731
    shots = [
        shot(
            1,
            "hook",
            "The clocks on GPS satellites run fast, by thirty-eight microseconds a day.",
            sc(
                {
                    "depth": True,
                    "actors": [
                        {"id": "e", "icon": "earth", "x": 0.5, "y": 0.95, "size": 1500, "z": 1.2},
                        {
                            "id": "s",
                            "icon": "satellite",
                            "x": 0.62,
                            "y": 0.3,
                            "size": 160,
                            "z": 2.5,
                            "keys": [
                                {"u": 0, "x": 0.62, "y": 0.3, "z": 2.5},
                                {"u": 0.7, "x": 0.5, "y": 0.4, "size": 420, "z": -0.2, "ease": "easeOut"},
                            ],
                        },
                    ],
                    "labels": [{"text": "+38 µs a day", "of": "s", "u": 0.6, "role": "hot", "size": 58}],
                    "camera": cam((0, 0.5, 0.45, 0), (1, 0.5, 0.42, 0.08)),
                }
            ),
            4.6,
            ["K1"],
            sfx=["whoosh"],
        ),
        shot(
            2,
            "setup",
            "That's Einstein's relativity, twenty thousand kilometers up.",
            sc(
                {
                    "depth": True,
                    "actors": [
                        {"id": "e", "icon": "earth", "x": 0.5, "y": 0.5, "size": 320},
                        {"id": "o", "icon": ORBIT, "x": 0.5, "y": 0.5, "size": 900, "in": 0.1},
                        {
                            "id": "s",
                            "icon": "satellite",
                            "x": 0.5,
                            "y": 0.27,
                            "size": 120,
                            "keys": [{"u": 0, "x": 0.5, "y": 0.27}, {"u": 1, "x": 0.81, "y": 0.4, "ease": "linear"}],
                        },
                    ],
                    "arrows": [{"from": "e", "to": "s", "u": 0.35}],
                    "labels": [{"text": "20,200 km", "x": 0.58, "y": 0.36, "u": 0.45, "size": 54}],
                    "camera": cam((0, 0.5, 0.5, 0.15), (1, 0.5, 0.5, 0)),
                }
            ),
            4.4,
            ["K2"],
            tr="whip_match",
        ),
        shot(
            3,
            "escalate",
            "Weaker gravity up there makes the clocks gain forty-five microseconds a day.",
            sc(
                {
                    "depth": True,
                    "actors": [
                        {"id": "e", "icon": "earth", "x": 0.3, "y": 0.62, "size": 340},
                        {"id": "g1", "icon": RING(0.98, "accent"), "x": 0.3, "y": 0.62, "size": 480, "in": 0.08},
                        {"id": "g2", "icon": RING(0.98, "cold"), "x": 0.3, "y": 0.62, "size": 680, "in": 0.14, "alpha": 0.6},
                        {"id": "g3", "icon": RING(0.98, "dim"), "x": 0.3, "y": 0.62, "size": 900, "in": 0.2, "alpha": 0.35},
                        {
                            "id": "c",
                            "icon": "clock",
                            "x": 0.72,
                            "y": 0.3,
                            "size": 260,
                            "in": 0.35,
                            "verb": "spin_loop",
                            "args": {"rpm": 20},
                        },
                    ],
                    "labels": [
                        {"text": "weaker gravity", "of": "g3", "u": 0.25, "out": 0.6},
                        {"text": "+45 µs a day", "x": 0.64, "y": 0.42, "u": 0.62, "role": "hot", "fixed": True},
                    ],
                    "camera": cam((0, 0.42, 0.52, 0), (1, 0.55, 0.45, 0.08)),
                }
            ),
            5.4,
            ["K1"],
        ),
        shot(
            4,
            "escalate",
            "But their orbital speed takes seven back. Net: thirty-eight fast.",
            {
                "engine": HTML,
                "scene": "counter",
                "params": {
                    "from": 45,
                    "to": 38,
                    "prefix": "+",
                    "unit": "µs a day",
                    "label": "speed takes 7 back",
                    "decimals": 0,
                    "icon": "satellite",
                    "land": 0.7,
                },
            },
            4.6,
            ["K1"],
        ),
        shot(
            5,
            "escalate",
            "Your phone measures distance by timing signals at the speed of light.",
            sc(
                {
                    "backdrop": {"kind": "city", "floor": 0.7, "dim": 0.95},
                    "actors": [
                        {
                            "id": "p",
                            "icon": "rig:casual:idle",
                            "view": "front",
                            "hold": "phone",
                            "x": 0.5,
                            "y": 0.52,
                            "size": 760,
                        },
                        *[
                            {"id": f"s{i}", "icon": "satellite", "x": x, "y": 0.13, "size": 110, "z": 1.0}
                            for i, x in enumerate((0.2, 0.5, 0.8))
                        ],
                    ],
                    "arrows": [{"from": f"s{i}", "to": "p.hand", "u": 0.2 + 0.08 * i} for i in range(3)],
                    "labels": [{"text": "time → distance", "x": 0.76, "y": 0.36, "u": 0.55, "fixed": True}],
                    "camera": cam((0, 0.5, 0.45, 0), (1, 0.5, 0.48, 0.08)),
                }
            ),
            5.0,
            ["K3"],
            tr="whip_match",
        ),
        shot(
            6,
            "payoff",
            "In thirty-eight microseconds, light travels about eleven kilometers.",
            sc(
                {
                    "backdrop": {"kind": "road", "floor": 0.66, "dim": 0.95},
                    "actors": [
                        {"id": "a", "icon": "phone", "x": 0.14, "y": 0.46, "size": 140},
                        {"id": "b", "icon": "dot", "x": 0.86, "y": 0.46, "size": 70, "role": "hot", "in": 0.7},
                        {
                            "id": "ln",
                            "icon": {"parts": [{"k": "line", "pts": [[-1, 0], [1, 0]], "role": "dim"}]},
                            "x": 0.5,
                            "y": 0.46,
                            "size": 780,
                        },
                        {
                            "id": "lt",
                            "icon": "dot",
                            "x": 0.14,
                            "y": 0.46,
                            "size": 46,
                            "role": "accent",
                            "in": 0.12,
                            "marey": {"n": 6, "step": 3, "from": 0.15},
                            "keys": [{"u": 0.12, "x": 0.14}, {"u": 0.68, "x": 0.86, "ease": "linear"}],
                        },
                    ],
                    "labels": [{"text": "≈ 11 km", "of": "ln", "u": 0.72, "role": "hot", "size": 60}],
                    "camera": cam((0, 0.3, 0.46, 0.1), (1, 0.5, 0.46, 0)),
                }
            ),
            4.8,
            ["K4"],
        ),
        shot(
            7,
            "twist",
            "So engineers make the clocks tick slow on purpose, before launch.",
            sc(
                {
                    "backdrop": {"kind": "road", "floor": 0.7, "dim": 0.95},
                    "actors": [
                        {
                            "id": "c",
                            "icon": "clock",
                            "x": 0.3,
                            "y": 0.42,
                            "size": 240,
                            "verb": "spin_loop",
                            "args": {"rpm": 6},
                        },
                        {
                            "id": "r",
                            "icon": "rocket",
                            "x": 0.66,
                            "y": 0.5,
                            "size": 420,
                            "keys": [
                                {"u": 0, "y": 0.5},
                                {"u": 0.55, "y": 0.5},
                                {"u": 1, "y": 0.1, "size": 220, "z": 1.5, "ease": "easeIn"},
                            ],
                        },
                    ],
                    "labels": [{"text": "set slow", "of": "c", "u": 0.1, "out": 0.6, "role": "cold"}],
                    "fx": [{"kind": "smoke", "at": "r", "u": 0.55}],
                    "camera": cam((0, 0.5, 0.5, 0), (1, 0.5, 0.4, 0.06)),
                }
            ),
            4.4,
            ["K5"],
            sfx=["rumble"],
        ),
    ]
    return {
        "slug": "gps-satellite-clocks-run-fast-every-day",
        "topic": "GPS and relativity: satellite clocks gain 38 microseconds a day and are set slow before launch",
        "title": "GPS Relativity: Why Satellite Clocks Run Fast",
        "series": "behind-the-screen",
        "hook": "The clocks on GPS satellites run fast, by thirty-eight microseconds a day.",
        "truth": "True",
        "universe": "D",
        "style": "cosmic-flat-black",
        "voice": "Bella",
        "narrative": "timeline",
        "archetype": "ticking_clock",
        "format_family": "illustrated_2d_explainer",
        "assembly": "cuts",
        "length_profile": "explainer",
        "captions": "studio_clean",
        "outro": {"mode": "loop", "bridge_frames": 8},
        "shots": shots,
        "thumbnail": {
            "variants": [
                {
                    "id": "T1",
                    "archetype": "big_number",
                    "number": "38",
                    "text": "38 µs FAST",
                    "frame": {"shot": "C01", "u": 0.9},
                    "emotion": "curiosity",
                    "why": "The number spoken in the first line.",
                },
                {
                    "id": "T2",
                    "archetype": "red_circle",
                    "text": "CLOCKS RUN FAST",
                    "frame": {"shot": "C03", "u": 0.9},
                    "circle": "c",
                    "emotion": "disbelief",
                    "why": "Time runs faster in orbit.",
                },
                {
                    "id": "T3",
                    "archetype": "split",
                    "text": "11 KM OFF?",
                    "frame": {"shot": "C06", "u": 0.95},
                    "emotion": "shock",
                    "why": "What 38 µs of light means on the ground.",
                },
            ]
        },
        "publish": publish(
            "gps relativity",
            [
                "GPS Relativity: Why Satellite Clocks Run Fast",
                "GPS Clocks Gain 38 Microseconds Every Day",
                "Why Engineers Set GPS Clocks Slow",
            ],
            ["search", "number", "curiosity"],
            "GPS relativity in 30 seconds: clocks on GPS satellites gain about 45 microseconds a day from weaker gravity and lose "
            "about 7 from their speed, so they run 38 microseconds fast. Light covers about 11 km in that time, so engineers "
            "set the clocks slow before launch. Sources: Ohio State University; Penn State GEOG 862.",
            ["gps", "physics", "einstein"],
            [
                "gps relativity",
                "gps and relativity",
                "gps satellite clocks",
                "einstein gps",
                "general relativity",
                "time dilation",
                "how gps works",
                "atomic clock",
                "physics explained",
            ],
            "Did you know your phone uses Einstein every day?",
            "GPS satellite clocks run 38 microseconds fast every day ⏱️ Einstein's relativity, in your pocket.",
            ["gps", "physics", "einstein", "learnontiktok"],
            "gps relativity",
        ),
        "sources": [
            {
                "id": "S1",
                "title": "Real-World Relativity: The GPS Navigation System",
                "publisher": "Ohio State University (R. Pogge)",
                "year": None,
                "url": "https://www.astronomy.ohio-state.edu/pogge.1/Ast162/Unit5/gps",
                "kind": "org",
            },
            {
                "id": "S2",
                "title": "The Satellite Clock",
                "publisher": "Penn State GEOG 862",
                "year": None,
                "url": "https://courses.ems.psu.edu/geog862/node/1714",
                "kind": "org",
            },
        ],
        "claims": [
            {
                "id": "K1",
                "text": "GPS satellite clocks gain ~45 µs/day from weaker gravity and lose ~7 µs/day from orbital speed: net ~38 µs/day fast",
                "value": 38,
                "unit": "µs/day",
                "source": ["S1", "S2"],
                "status": "established",
            },
            {
                "id": "K2",
                "text": "GPS satellites orbit about 20,200 km above Earth",
                "value": 20200,
                "unit": "km",
                "source": "S1",
                "status": "established",
            },
            {
                "id": "K3",
                "text": "Receivers find distance from signal travel time at the speed of light",
                "source": "S2",
                "status": "established",
            },
            {
                "id": "K4",
                "text": "Light travels about 11 km in 38 µs",
                "value": 11.4,
                "unit": "km",
                "source": "S1",
                "status": "established",
            },
            {
                "id": "K5",
                "text": "Satellite clocks are set to 10.22999999543 MHz before launch so they tick at 10.23 MHz in orbit",
                "source": "S2",
                "status": "established",
            },
        ],
    }


# ------------------------------------------------------------------ 4. bánh mì rơi
def toast():
    TOAST = {
        "parts": [
            {"k": "rect", "x": -0.8, "y": -0.1, "w": 1.6, "h": 0.22, "rad": 0.08, "role": "ink"},
            {"k": "rect", "x": -0.72, "y": -0.18, "w": 1.44, "h": 0.09, "rad": 0.045, "role": "accent"},
        ]
    }
    TABLE = {
        "parts": [
            {"k": "rect", "x": -1.0, "y": -0.1, "w": 2.0, "h": 0.1, "rad": 0.02, "role": "ink"},
            {"k": "rect", "x": -0.9, "y": 0.0, "w": 0.08, "h": 1.0, "role": "ink"},
            {"k": "rect", "x": 0.82, "y": 0.0, "w": 0.08, "h": 1.0, "role": "ink"},
        ]
    }
    # bàn: tâm (0.4, 0.5), size 520 → mặt bàn y≈0.486, sàn y≈0.635, mép phải x≈0.64
    FL = 0.635

    def fall_keys(u0=0.12, u1=0.8, x0=0.6, y0=0.474, x1=0.74, r1=180):
        return [
            {"u": u0, "x": x0, "y": y0, "rot": 0},
            {"u": u0 + 0.12, "x": x0 + 0.03, "y": y0 + 0.006, "rot": 28},
            {"u": u1, "x": x1, "y": FL - 0.012, "rot": r1, "ease": "easeIn"},
        ]

    shots = [
        shot(
            1,
            "hook",
            "Why does toast fall butter side down? Blame the table, not the butter.",
            sc(
                {
                    "backdrop": {"kind": "bedroom", "floor": FL, "dim": 0.95},
                    "actors": [
                        {"id": "tb", "icon": TABLE, "x": 0.4, "y": 0.5, "size": 520},
                        {"id": "t", "icon": TOAST, "x": 0.6, "y": 0.474, "size": 300, "keys": fall_keys(0.1, 0.62)},
                    ],
                    "labels": [{"text": "butter down", "of": "t", "u": 0.7, "role": "hot"}],
                    "fx": [{"kind": "shockwave", "x": 0.74, "y": FL - 0.005, "u": 0.62}],
                    "camera": cam((0, 0.5, 0.5, 0), (1, 0.6, 0.54, 0.16)),
                }
            ),
            4.6,
            ["K1"],
            sfx=["thud"],
        ),
        shot(
            2,
            "setup",
            "A layer of butter is far too light to steer a falling slice.",
            sc(
                {
                    "depth": True,
                    "actors": [
                        {
                            "id": "t",
                            "icon": TOAST,
                            "x": 0.5,
                            "y": 0.46,
                            "size": 700,
                            "keys": [{"u": 0, "rot": -4}, {"u": 1, "rot": 4}],
                        },
                        {
                            "id": "w",
                            "icon": "weight",
                            "x": 0.5,
                            "y": 0.3,
                            "size": 200,
                            "truth": "myth",
                            "in": 0.15,
                            "out": 0.62,
                            "keys": [{"u": 0.15, "y": 0.26}, {"u": 0.45, "y": 0.34, "ease": "easeIn"}],
                        },
                    ],
                    "labels": [
                        {"text": "heavy butter?", "of": "w", "u": 0.2, "out": 0.6},
                        {"text": "too light to matter", "of": "t", "u": 0.66, "role": "cold"},
                    ],
                    "camera": cam((0, 0.5, 0.46, 0.1), (1, 0.5, 0.46, 0.18)),
                }
            ),
            4.6,
            ["K2"],
            tr="whip_match",
        ),
        shot(
            3,
            "escalate",
            "As it slides off the edge, it tips, and starts to spin.",
            sc(
                {
                    "backdrop": {"kind": "bedroom", "floor": FL, "dim": 0.95},
                    "actors": [
                        {"id": "tb", "icon": TABLE, "x": 0.4, "y": 0.5, "size": 520},
                        {
                            "id": "t",
                            "icon": TOAST,
                            "x": 0.5,
                            "y": 0.474,
                            "size": 300,
                            "marey": {"n": 5, "step": 5, "from": 0.4},
                            "keys": [
                                {"u": 0, "x": 0.5, "y": 0.474, "rot": 0},
                                {"u": 0.4, "x": 0.6, "y": 0.474, "rot": 0},
                                {"u": 0.75, "x": 0.66, "y": 0.49, "rot": 40, "ease": "easeIn"},
                                {"u": 1, "x": 0.69, "y": 0.52, "rot": 75},
                            ],
                        },
                    ],
                    "labels": [{"text": "tips at the edge", "of": "t", "u": 0.5, "out": 0.95}],
                    "camera": cam((0, 0.56, 0.5, 0.2), (1, 0.62, 0.5, 0.3)),
                }
            ),
            4.4,
            ["K3"],
        ),
        shot(
            4,
            "escalate",
            "But from a normal table, it only has time for about half a turn.",
            sc(
                {
                    "backdrop": {"kind": "bedroom", "floor": FL, "dim": 0.95},
                    "actors": [
                        {"id": "tb", "icon": TABLE, "x": 0.4, "y": 0.5, "size": 520},
                        {
                            "id": "rl",
                            "icon": {
                                "parts": [
                                    {"k": "line", "pts": [[0, -1], [0, 1]], "role": "cold"},
                                    {"k": "line", "pts": [[-0.12, -1], [0.12, -1]], "role": "cold"},
                                    {"k": "line", "pts": [[-0.12, 1], [0.12, 1]], "role": "cold"},
                                ]
                            },
                            "x": 0.86,
                            "y": 0.5605,
                            "size": 286,
                            "in": 0.05,
                        },
                        {
                            "id": "t",
                            "icon": TOAST,
                            "x": 0.6,
                            "y": 0.474,
                            "size": 300,
                            "marey": {"n": 6, "step": 6, "from": 0.15},
                            "keys": fall_keys(0.12, 0.78),
                        },
                    ],
                    "labels": [
                        {"text": "≈ 75 cm", "of": "rl", "u": 0.1, "out": 0.6, "role": "cold"},
                        {"text": "half a turn", "of": "t", "u": 0.8, "role": "hot"},
                    ],
                    "camera": cam((0, 0.5, 0.52, 0), (1, 0.52, 0.53, 0.06)),
                }
            ),
            5.0,
            ["K3", "K4"],
            tr="whip_match",
        ),
        shot(
            5,
            "payoff",
            "Butter up on the table. Half a turn. Butter down on the floor.",
            sc(
                {
                    "backdrop": {"kind": "bedroom", "floor": FL, "dim": 0.95},
                    "actors": [
                        {"id": "tb", "icon": TABLE, "x": 0.4, "y": 0.5, "size": 520},
                        {"id": "t", "icon": TOAST, "x": 0.6, "y": 0.474, "size": 300, "keys": fall_keys(0.3, 0.82)},
                    ],
                    "labels": [
                        {"text": "butter up", "of": "t", "u": 0.05, "out": 0.3, "role": "cold"},
                        {"text": "butter down", "of": "t", "u": 0.84, "role": "hot"},
                    ],
                    "fx": [{"kind": "shockwave", "x": 0.74, "y": FL - 0.005, "u": 0.82}],
                    "camera": cam((0, 0.6, 0.49, 0.35), (0.5, 0.66, 0.54, 0.3), (1, 0.72, 0.6, 0.35)),
                }
            ),
            5.0,
            ["K4"],
            sfx=["thud"],
        ),
        shot(
            6,
            "escalate",
            "Toss it in the air instead, and it's a coin flip.",
            sc(
                {
                    "backdrop": {"kind": "bedroom", "floor": FL, "dim": 0.95},
                    "actors": [
                        {
                            "id": "t",
                            "icon": TOAST,
                            "x": 0.4,
                            "y": 0.56,
                            "size": 260,
                            "marey": {"n": 6, "step": 5, "from": 0.1},
                            "keys": [
                                {"u": 0, "x": 0.36, "y": 0.58, "rot": 0},
                                {"u": 0.35, "x": 0.5, "y": 0.22, "rot": 400, "ease": "easeOut"},
                                {"u": 0.7, "x": 0.62, "y": FL - 0.01, "rot": 900, "ease": "easeIn"},
                            ],
                        },
                        {
                            "id": "c",
                            "icon": "coin",
                            "x": 0.75,
                            "y": 0.34,
                            "size": 200,
                            "in": 0.6,
                            "verb": "spin",
                            "args": {"turns": 2},
                        },
                    ],
                    "labels": [{"text": "50 / 50", "of": "c", "u": 0.72, "role": "accent", "size": 64}],
                    "camera": cam((0, 0.5, 0.46, 0), (1, 0.52, 0.46, 0.08)),
                }
            ),
            4.4,
            ["K5"],
        ),
        shot(
            7,
            "twist",
            "To land butter up, your table would need to be about three meters tall.",
            sc(
                {
                    "backdrop": {"kind": "bedroom", "floor": 0.64, "dim": 0.95},
                    "actors": [
                        {"id": "pp", "icon": "rig:student:idle", "view": "front", "x": 0.14, "y": 0.535, "size": 360},
                        {"id": "tb", "icon": TABLE, "x": 0.36, "y": 0.5645, "size": 290},
                        {
                            "id": "tt",
                            "icon": {
                                "parts": [
                                    {"k": "rect", "x": -0.25, "y": -1.0, "w": 0.5, "h": 0.03, "role": "cold"},
                                    {"k": "rect", "x": -0.23, "y": -0.97, "w": 0.025, "h": 1.97, "role": "cold"},
                                    {"k": "rect", "x": 0.205, "y": -0.97, "w": 0.025, "h": 1.97, "role": "cold"},
                                ]
                            },
                            "x": 0.7,
                            "y": 0.475,
                            "size": 635,
                            "truth": "hypothesis",
                            "in": 0.2,
                        },
                        {
                            "id": "t",
                            "icon": TOAST,
                            "x": 0.8,
                            "y": 0.304,
                            "size": 90,
                            "in": 0.35,
                            "marey": {"n": 8, "step": 4, "from": 0.45},
                            "keys": [
                                {"u": 0.45, "x": 0.8, "y": 0.304, "rot": 0},
                                {"u": 0.92, "x": 0.9, "y": 0.634, "rot": 360, "ease": "easeIn"},
                            ],
                        },
                    ],
                    "labels": [
                        {"text": "≈ 3 m", "of": "tt", "u": 0.3, "role": "cold", "size": 60},
                        {"text": "butter up", "of": "t", "u": 0.93, "role": "cold"},
                    ],
                    "camera": cam((0, 0.5, 0.48, 0), (1, 0.52, 0.46, 0.06)),
                }
            ),
            5.2,
            ["K6"],
            tr="iris_match",
        ),
    ]
    return {
        "slug": "why-toast-falls-butter-side-down",
        "topic": "Why toast falls butter side down: a normal table only gives it time for half a turn",
        "title": "Why Does Toast Fall Butter Side Down?",
        "series": "everyday-physics",
        "hook": "Why does toast fall butter side down? Blame the table, not the butter.",
        "truth": "True",
        "universe": "E",
        "style": "line-boil-black",
        "voice": "Alice",
        "narrative": "mystery",
        "archetype": "editorial_clash",
        "format_family": "illustrated_2d_explainer",
        "assembly": "cuts",
        "length_profile": "explainer",
        "captions": "studio_clean",
        "outro": {"mode": "loop", "bridge_frames": 8},
        "shots": shots,
        "thumbnail": {
            "variants": [
                {
                    "id": "T1",
                    "archetype": "before_disaster",
                    "text": "BUTTER DOWN?",
                    "frame": {"shot": "C01", "u": 0.3},
                    "emotion": "curiosity",
                    "why": "Everyone has watched this happen.",
                },
                {
                    "id": "T2",
                    "archetype": "red_circle",
                    "text": "BLAME THE TABLE",
                    "frame": {"shot": "C04", "u": 0.6},
                    "circle": "t",
                    "emotion": "disbelief",
                    "why": "The real cause is the height, not the butter.",
                },
                {
                    "id": "T3",
                    "archetype": "big_number",
                    "number": "3 m",
                    "text": "3 M TABLE",
                    "frame": {"shot": "C07", "u": 0.9},
                    "emotion": "curiosity",
                    "why": "The table you'd need for butter up.",
                },
            ]
        },
        "publish": publish(
            "why does toast fall butter side down",
            [
                "Why Does Toast Fall Butter Side Down?",
                "Blame the Table, Not the Butter",
                "You'd Need a 3 m Table for Butter Up",
            ],
            ["search", "contrast", "number"],
            "Why does toast fall butter side down? Not because of the butter's weight: as the slice tips off the table edge it "
            "starts to spin, and from a normal table it only has time for about half a turn. Toss it in the air and it's a coin "
            "flip; for butter up, the table would need to be about 3 m tall. Sources: Matthews, European Journal of Physics (1995); "
            "Wikipedia (Buttered toast phenomenon).",
            ["physics", "science", "toast"],
            [
                "why does toast fall butter side down",
                "butter side down",
                "toast physics",
                "murphy's law toast",
                "tumbling toast",
                "everyday physics",
                "physics explained",
                "science facts",
            ],
            "How tall is your kitchen table?",
            "Toast doesn't land butter side down because of the butter 🍞 Blame the table height.",
            ["physics", "science", "learnontiktok", "toast"],
            "why does toast fall butter side down",
            category="education",
        ),
        "sources": [
            {
                "id": "S1",
                "title": "Tumbling toast, Murphy's Law and the fundamental constants",
                "publisher": "European Journal of Physics (R. A. J. Matthews)",
                "year": 1995,
                "url": "https://ui.adsabs.harvard.edu/abs/1995EJPh...16..172M/abstract",
                "kind": "journal",
            },
            {
                "id": "S2",
                "title": "Buttered toast phenomenon",
                "publisher": "Wikipedia",
                "year": None,
                "url": "https://en.wikipedia.org/wiki/Buttered_toast_phenomenon",
                "kind": "encyclopedia",
            },
        ],
        "claims": [
            {
                "id": "K1",
                "text": "Toast sliding off a table more often lands butter side down, set by table height and rotation, not Murphy's law",
                "source": ["S1", "S2"],
                "status": "established",
            },
            {
                "id": "K2",
                "text": "The butter's weight has a negligible effect on the fall (Ian Stewart)",
                "source": "S2",
                "status": "established",
            },
            {
                "id": "K3",
                "text": "The slice starts rotating as it tips over the table edge",
                "source": "S1",
                "status": "established",
            },
            {
                "id": "K4",
                "text": "From usual table heights there is time for about half a turn",
                "value": 0.5,
                "unit": "turn",
                "source": "S2",
                "status": "established",
            },
            {
                "id": "K5",
                "text": "Tossed in the air, toast lands butter down about half the time (BBC Q.E.D., 1991)",
                "source": "S2",
                "status": "established",
            },
            {
                "id": "K6",
                "text": "A table over about 3 m tall would give a full turn, landing butter up",
                "value": 3,
                "unit": "m",
                "source": "S2",
                "status": "estimate",
            },
        ],
    }


BUILD = {
    "why-ai-draws-extra-fingers": ai_fingers,
    "why-your-muscles-shake-on-the-last-reps": muscle_shake,
    "gps-satellite-clocks-run-fast-every-day": gps,
    "why-toast-falls-butter-side-down": toast,
}

if __name__ == "__main__":
    for slug in sys.argv[1:] or list(BUILD):
        sb = BUILD[slug]()
        p = Path("projects") / slug / "storyboard.json"
        save_json(str(p), sb)
        words = sum(len(s["vo"].split()) for s in sb["shots"])
        print(f"{slug}: {len(sb['shots'])} shot · {words} từ · {sum(s['target_sec'] for s in sb['shots']):.1f}s mục tiêu")
    json.dumps({})
