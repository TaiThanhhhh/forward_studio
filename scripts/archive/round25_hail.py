# ruff: noqa: E501  (chuỗi khán giả thấy: mô tả/tiêu đề dài, giữ nguyên câu)
"""Video mưa đá (3D Measured Cinema, một cú máy): python <this> — chạy từ gốc repo.

Thế giới: set rain_street, cột dông ở x = 4.3, z = 4.6 (dưới đèn đường x = 4). Độ cao nén 40 m/km (thước ghi km thật):
chân mây 1.5 km = 60 m, đỉnh dông ~12 km = 480 m. Viên đá rơi bằng mô hình lực cản (v_t 46 m/s ≈ 103 mph — NSSL: đá > 4 in có
thể > 100 mph); đồng hồ câu chuyện tăng tốc khi rơi rồi chậm lại sát mặt đường để thấy cú chạm.
"""

import json
import math
import os
import sys

sys.path.insert(0, ".")
from vidlib.common import save_json  # noqa: E402

SLUG = "how-does-hail-form-it-falls-up-first"
KM = 40.0
X, Z = 4.3, 4.6
VT, G = 46.0, 9.81
TOP = 470.0


def K(shot, u, **kw):
    return {"shot": shot, "u": u, **kw}


def durations():
    """Thời lượng thật từng shot (giây) sau bước assemble, nếu đã có; không thì ước lượng."""
    p = os.path.join("projects", SLUG, "work", "timeline.json")
    est = {"C01": 4.6, "C02": 4.6, "C03": 5.0, "C04": 4.4, "C05": 4.0, "C06": 4.4, "C07": 5.2}
    if not os.path.exists(p):
        return est, False
    tl = json.load(open(p, encoding="utf-8"))
    segs = tl.get("segments") or tl.get("shots") or []
    out = {}
    for s in segs:
        sid = s.get("sid") or s.get("id") or s.get("shot")
        d = s.get("dur") or s.get("duration") or ((s.get("end") or 0) - (s.get("start") or 0))
        if sid and d:
            out[sid] = float(d)
    return ({**est, **out}, bool(out))


def fall_time(h):
    return VT / G * math.acosh(math.exp(h * G / VT**2))


def segs_of():
    p = os.path.join("projects", SLUG, "work", "timeline.json")
    if not os.path.exists(p):
        return None
    tl = json.load(open(p, encoding="utf-8"))
    sg = {s["sid"]: s for s in tl["segments"]}
    t0 = min(int(s["start_f"]) for s in sg.values())
    return {k: (int(v["start_f"]) - t0, int(v["n"])) for k, v in sg.items()}


def story_integral(time_keys, segs, fa, fb):
    """Đúng như stage.js: rate nội suy tuyến tính giữa các khoá, tích phân trung điểm từng frame."""

    def rf(k):
        if "shot" in k:
            s0, n = segs[k["shot"]]
            return s0 + k.get("u", 0) * max(0, n - 1)
        return k.get("u", 0) * (sum(n for _, n in segs.values()) - 1)

    TK = sorted(({"f": rf(k), "rate": max(0.0, k.get("rate", 1))} for k in time_keys), key=lambda q: q["f"])

    def rate(F):
        if F <= TK[0]["f"]:
            return TK[0]["rate"]
        for x, y in zip(TK, TK[1:]):
            if F <= y["f"]:
                return x["rate"] + (y["rate"] - x["rate"]) * (F - x["f"]) / max(1e-6, y["f"] - x["f"])
        return TK[-1]["rate"]

    def S(F):
        tot, i = 0.0, 1
        while i <= int(F):
            tot += rate(i - 0.5)
            i += 1
        fr = F - int(F)
        return tot + fr * rate(int(F) + 0.5)

    return S(fb) - S(fa), rf


def time_keys(rate_fast, slow_u0, land_u, rate_slow):
    return [
        {"u": 0, "rate": 1},
        K("C05", 0.35, rate=1),
        K("C05", 0.45, rate=0.0),
        K("C05", 0.9, rate=0.0),
        K("C05", 1.0, rate=1),
        K("C06", 0.62, rate=1),
        K("C06", 0.75, rate=rate_fast),
        K("C07", slow_u0 - 0.02, rate=rate_fast),
        K("C07", slow_u0, rate=rate_slow),
        K("C07", land_u + 0.06, rate=rate_slow),
        K("C07", land_u + 0.14, rate=1),
    ]


def take(D):
    # đồng hồ câu chuyện: rơi bắt đầu ở C06 u=0.62, chạm đất ở C07 u≈0.72 (screen). Trước khi chạm: tốc độ R; sát đất: chậm 0.06.
    t_land = fall_time(TOP - 0.0)
    slow_u0, land_u = 0.6, 0.72
    scr_fast = D["C06"] * (1 - 0.62) + D["C07"] * slow_u0
    scr_slow = D["C07"] * (land_u - slow_u0)
    rate_slow = 0.06
    rate_fast = max(0.5, (t_land - scr_slow * rate_slow) / scr_fast)
    segs = segs_of()
    if segs:  # giải đúng: chạm đất đúng C07 u = land_u (cùng phép tích phân của engine)
        lo, hi = 0.5, 12.0
        for _ in range(40):
            mid = (lo + hi) / 2
            tk = time_keys(mid, slow_u0, land_u, rate_slow)
            dS, rf = story_integral(tk, segs, None or 0, 0)
            fa = rf(K("C06", 0.62))
            fb = rf(K("C07", land_u))
            dS, _ = story_integral(tk, segs, fa, fb)
            if dS / 30.0 < t_land:
                lo = mid
            else:
                hi = mid
        rate_fast = (lo + hi) / 2
    props = [
        {
            "id": "st",
            "type": "hailstone",
            "r": 0.06,
            "layers": 6,
            "grow": 0.35,
            "at": [X, 196, Z],
            "marey": {"n": 6, "step": 5, "opacity": 0.35, "shot": "C01", "from": 0.1, "to": 1.0},
            "fall": {**K("C06", 0.62), "v_t": VT, "g": G, "floor": 0.06, "sfx": "impact", "fx": "splash", "fx_r": 0.25},
            "keys": [
                K("C01", 0.0, at=[X, 196, Z]),
                K("C01", 1.0, at=[X, 212.35, Z], ease="easeOut"),
                K("C02", 0.0, at=[X, 212, Z]),
                K("C02", 1.0, at=[X, 262, Z], ease="linear"),
                K("C03", 0.0, at=[X, 330, Z]),
                K("C03", 1.0, at=[X, 331, Z]),
                K("C04", 0.0, grow=0.35),
                K("C04", 0.3, grow=0.45, ease="easeOut"),
                K("C04", 0.55, grow=0.55, ease="easeOut"),
                K("C04", 0.8, grow=0.68, ease="easeOut"),
                K("C04", 1.0, at=[X, 332, Z]),
                K("C05", 0.05, cut=0.0),
                K("C05", 0.4, cut=1.0, ease="smooth"),
                K("C05", 1.0, cut=1.0, at=[X, 332, Z]),
                K("C06", 0.0, at=[X, TOP - 6, Z], cut=0.0, grow=0.7),
                K("C06", 0.45, at=[X, TOP, Z], grow=1.0, ease="easeOut"),
            ],
        },
        {
            "id": "ruler",
            "type": "ruler",
            "from": [X + 5, 60, Z - 1.5],
            "to": [X + 5, 480, Z - 1.5],
            "ticks": 21,
            "size": 1.0,
            "labels": {"0": "1.5 km", "5": "4.5 km", "10": "7 km", "15": "10 km", "21": "12 km"},
            "side": [1, 0, 0],
            "visible": False,
            "reveal": 0,
            "keys": [
                K("C02", 0.1, visible=True, reveal=0),
                K("C02", 0.6, reveal=1, ease="easeOut"),
                K("C03", 0.0, visible=False),
            ],
        },
        {
            "id": "l1",
            "type": "lightlabel",
            "of": "st",
            "offset": [0.14, 0.16, 0],
            "lines": [["hailstone, rising", "amber"]],
            "visible": False,
            "reveal": 0,
            "keys": [K("C01", 0.3, visible=True, reveal=0), K("C01", 0.5, reveal=1), K("C02", 0.0, visible=False)],
        },
        {
            "id": "l2",
            "type": "lightlabel",
            "of": "st",
            "offset": [0.07, 0.08, 0],
            "lines": ["updraft", ["over 20 mph", "amber"]],
            "visible": False,
            "reveal": 0,
            "keys": [K("C02", 0.35, visible=True, reveal=0), K("C02", 0.55, reveal=1), K("C03", 0.0, visible=False)],
        },
    ]
    drops = [(-0.16, 0.05, 0.06), (0.14, 0.1, -0.05), (0.05, -0.15, 0.1), (-0.1, -0.08, -0.12), (0.18, -0.02, 0.12)]
    for i, (dx, dy, dz) in enumerate(drops):
        y0 = 330.5
        hit = 0.18 + 0.2 * i if i < 4 else 0.9
        d = {
            "id": f"d{i}",
            "type": "raindrop",
            "shape": "sphere",
            "r": 0.011,
            "at": [X + dx, y0 + dy, Z + dz],
            "visible": False,
            "keys": [
                K("C03", 0.12 + 0.06 * i, visible=True),
                K("C03", 1.0, at=[X + dx * 0.95, y0 + dy * 0.95, Z + dz * 0.95]),
            ],
        }
        if i < 4:
            d["keys"] += [
                K("C04", max(0.0, hit - 0.16), at=[X + dx * 0.9, 331.5 + dy * 0.9, Z + dz * 0.9]),
                K("C04", hit, at=[X + dx * 0.25, 331.5 + dy * 0.25, Z + dz * 0.25], ease="easeIn"),
                K("C04", hit + 0.02, visible=False),
            ]
        else:
            d["keys"] += [K("C04", 0.0, visible=False)]
        props.append(d)
    props += [
        {
            "id": "l3",
            "type": "lightlabel",
            "of": "d1",
            "offset": [0.12, 0.12, 0],
            "lines": ["supercooled drop", ["liquid below 0 °C", "ice"]],
            "visible": False,
            "reveal": 0,
            "keys": [K("C03", 0.4, visible=True, reveal=0), K("C03", 0.62, reveal=1), K("C04", 0.0, visible=False)],
        },
        {
            "id": "l4",
            "type": "lightlabel",
            "of": "st",
            "offset": [0.05, 0.05, 0],
            "lines": [["pea size", "amber"]],
            "visible": False,
            "keys": [K("C04", 0.05, visible=True), K("C04", 0.5, visible=False)],
        },
        {
            "id": "l5",
            "type": "lightlabel",
            "of": "st",
            "offset": [0.05, 0.05, 0],
            "lines": [["golf ball size", "amber"]],
            "visible": False,
            "keys": [K("C04", 0.72, visible=True), K("C05", 0.0, visible=False)],
        },
        {
            "id": "l6",
            "type": "lightlabel",
            "of": "st",
            "offset": [-0.05, 0.05, 0],
            "side": "left",
            "lines": ["clear ice", ["cloudy ice", "#aeb8d6"]],
            "visible": False,
            "reveal": 0,
            "keys": [K("C05", 0.45, visible=True, reveal=0), K("C05", 0.7, reveal=1), K("C06", 0.0, visible=False)],
        },
        {
            "id": "vU",
            "type": "vector",
            "of": "st",
            "dir": [0, 1, 0],
            "length": 0.22,
            "gap": 0.09,
            "width": 0.008,
            "color": "ice",
            "visible": False,
            "keys": [K("C06", 0.05, visible=True), K("C06", 0.62, visible=False)],
        },
        {
            "id": "vW",
            "type": "vector",
            "of": "st",
            "dir": [0, -1, 0],
            "length": 0.12,
            "gap": 0.09,
            "width": 0.008,
            "color": "amber",
            "visible": False,
            "keys": [
                K("C06", 0.12, visible=True, scale=1),
                K("C06", 0.5, scale=2.2, ease="easeIn"),
                K("C06", 0.62, visible=False),
            ],
        },
        {
            "id": "l7",
            "type": "lightlabel",
            "of": "st",
            "offset": [-0.07, 0.06, 0],
            "side": "left",
            "lines": ["softball size", ["too heavy", "amber"]],
            "visible": False,
            "reveal": 0,
            "keys": [K("C06", 0.2, visible=True, reveal=0), K("C06", 0.45, reveal=1), K("C06", 0.66, visible=False)],
        },
        {
            "id": "l8",
            "type": "lightlabel",
            "of": "st",
            "offset": [0.22, 0.18, 0],
            "lines": ["falling", ["0 mph", "amber"]],
            "readout": {"of": "st", "unit": "mph", "line": 1},
            "visible": False,
            "keys": [K("C06", 0.7, visible=True), K("C07", 0.66, visible=False)],
        },
    ]
    camera = [
        # C01: viên đá lao LÊN về phía ống kính (máy ở trên nhìn xuống)
        K("C01", 0.0, pos=[X + 0.2, 212.95, Z + 0.45], look=[X, 203, Z], fov=40),
        K("C01", 1.0, pos=[X + 0.22, 212.9, Z + 0.42], look=[X, 211.6, Z], fov=40, ease="smooth"),
        # C02: bám theo từ bên, nhìn lên dọc cột gió
        K("C02", 0.0, follow="st", offset=[0.3, -0.25, 0.55], look_offset=[0, 0.15, 0], fov=46, lag=0.0),
        K("C02", 1.0, follow="st", offset=[0.6, -0.5, 1.1], look_offset=[0.2, 0.6, 0], fov=52, lag=0.0),
        # C03–C05: quay quanh viên đá giữa các giọt quá lạnh
        K("C03", 0.0, orbit={"of": "st", "r": 0.75, "az": -30, "el": 8}, fov=36),
        K("C03", 1.0, orbit={"of": "st", "r": 0.6, "az": 10, "el": 6}, fov=36),
        K("C04", 0.0, orbit={"of": "st", "r": 0.6, "az": 10, "el": 6}, fov=36),
        K("C04", 1.0, orbit={"of": "st", "r": 0.55, "az": 45, "el": 4}, fov=36),
        K("C05", 0.0, orbit={"of": "st", "r": 0.5, "az": 45, "el": 4}, fov=34),
        K("C05", 1.0, orbit={"of": "st", "r": 0.42, "az": 95, "el": 12}, fov=34),
        K("C06", 0.0, orbit={"of": "st", "r": 0.8, "az": 30, "el": 2}, fov=38),
        K("C06", 0.6, orbit={"of": "st", "r": 0.9, "az": 15, "el": 4}, fov=40),
        K("C06", 1.0, follow="st", offset=[0.4, 0.3, 1.0], look_offset=[0, -0.2, 0], fov=46, lag=0.0),
        # C07: rơi theo viên đá xuyên mây → mặt phố; sát đất máy đứng ở phố nhìn cú chạm
        K("C07", 0.0, follow="st", offset=[0.4, 0.3, 1.0], look_offset=[0, -0.2, 0], fov=46, lag=0.0),
        K("C07", 0.5, follow="st", offset=[0.5, 0.35, 1.2], look_offset=[0, -0.45, 0], fov=50, lag=0.0),
        K("C07", 0.6, pos=[X + 1.3, 0.55, Z + 1.9], look=[X, 0.5, Z], fov=44),
        K("C07", 1.0, pos=[X + 1.15, 0.5, Z + 1.7], look=[X, 0.35, Z], fov=44, ease="smooth"),
    ]
    time = time_keys(rate_fast, slow_u0, land_u, rate_slow)
    lights = [
        {"type": "point", "follow": "st", "offset": [0.35, 0.3, 0.5], "color": "#cfe0ff", "intensity": 1.4},
        {"type": "point", "follow": "st", "offset": [-0.4, -0.3, -0.35], "color": "#ffb06b", "intensity": 1.6},
        {"type": "point", "at": [X + 0.5, 2.0, Z + 0.6], "color": "#ffb36b", "intensity": 2.5},
    ]
    return {
        "set": "rain_street",
        "set_opts": {
            "floors": 6,
            "cloud_y": 60,
            "cloud_layers": 9,
            "cloud_gap": 46,
            "lamps": [-10, 4, 18],
            "rain_box": [[-4, 0, 1.5], [12, 40, 12]],
            "rain_n": 2600,
            "rain_top": 40,
            "high_rain": False,
            "updraft": {
                "box": [[X - 7, 70, Z - 6], [X + 7, 480, Z + 7]],
                "n": 9000,
                "speed": 18,
                "len": 2.4,
                "opacity": 0.32,
            },
        },
        "props": props,
        "camera": camera,
        "time": time,
        "lights": lights,
        "dof": {"of": "st", "cinf": 4, "switch": [K("C03", 0.35, of="d1"), K("C03", 0.7, of="st")]},
        "flash": [K("C02", 0.3, frames=3)],
        "cues": [
            K("C01", 0.05, sfx="whoosh"),
            K("C02", 0.3, sfx="rumble"),
            K("C04", 0.18, sfx="tick"),
            K("C04", 0.38, sfx="tick"),
            K("C04", 0.58, sfx="tick"),
            K("C04", 0.78, sfx="tick"),
            K("C05", 0.4, sfx="riser"),
            K("C06", 0.62, sfx="whoosh"),
        ],
        "shadow_ext": 5,
    }, rate_fast


def storyboard():
    D, real = durations()
    tk, rf = take(D)
    vos = [
        ("hook", "[curious] How does hail form? A hailstone falls up before it ever falls down.", ["K1"]),
        ("setup", "Inside a storm, air rushes upward at more than twenty miles an hour.", ["K2"]),
        ("escalate", "It lifts a frozen speck into drops colder than ice that haven't frozen yet.", ["K1"]),
        ("escalate", "But every drop it hits freezes on, and the stone grows.", ["K1", "K6"]),
        ("payoff", "Clear layers, cloudy layers, like the rings of an onion.", ["K3"]),
        ("escalate", "It falls only when the updraft can't hold its weight anymore.", ["K4", "K6"]),
        ("twist", "The biggest ones can hit the ground at over a hundred miles an hour.", ["K5"]),
    ]
    shots = []
    for i, (beat, vo, cl) in enumerate(vos):
        shots.append(
            {
                "id": f"C{i + 1:02d}",
                "beat": beat,
                "vo": vo,
                "mode": "code",
                "target_sec": D[f"C{i + 1:02d}"],
                "code": {"engine": "three", "scene": "stage", "params": {"take": "T1"}},
                "transition_in": "cut",
                "claims": cl,
                "hold": False,
            }
        )
    print(f"thời lượng {'thật' if real else 'ước lượng'}: {D} · tốc đồng hồ khi rơi ×{rf:.2f}")
    return {
        "slug": SLUG,
        "topic": "How hail forms: updrafts lift ice through supercooled drops that freeze on in layers until it is too heavy",
        "title": "How Does Hail Form? It Falls Up First",
        "series": "everyday-physics",
        "hook": "How does hail form? A hailstone falls up before it ever falls down.",
        "truth": "True",
        "universe": "E",
        "style": "cinema3d-night",
        "voice": "Sarah",
        "narrative": "journey",
        "archetype": "one_object_odyssey",
        "format_family": "cinema_3d_film",
        "assembly": "cuts",
        "length_profile": "explainer",
        "captions": "studio_clean",
        "outro": {"mode": "loop", "bridge_frames": 8},
        "takes": {"T1": tk},
        "shots": shots,
        "thumbnail": {
            "variants": [
                {
                    "id": "T1",
                    "archetype": "red_circle",
                    "text": "FALLS UP?",
                    "frame": {"shot": "C01", "u": 0.7},
                    "circle": "st",
                    "emotion": "curiosity",
                    "why": "The hook: hail rises before it falls.",
                },
                {
                    "id": "T2",
                    "archetype": "split",
                    "text": "ONION LAYERS",
                    "frame": {"shot": "C05", "u": 0.8},
                    "emotion": "curiosity",
                    "why": "The cut-open stone shows its history.",
                },
                {
                    "id": "T3",
                    "archetype": "big_number",
                    "number": "100 MPH",
                    "text": "100 MPH",
                    "frame": {"shot": "C07", "u": 0.66},
                    "emotion": "shock",
                    "why": "The impact speed of the biggest stones.",
                },
            ]
        },
        "publish": {
            "primary_keyword": "how does hail form",
            "titles": [
                "How Does Hail Form? It Falls Up First",
                "Hail Grows in Layers Like an Onion",
                "The Biggest Hail Hits at 100+ MPH",
            ],
            "description": "How does hail form? Inside a thunderstorm, an updraft of more than 20 mph lifts a frozen speck through "
            "drops colder than ice that haven't frozen yet. Each drop it hits freezes on in clear and cloudy layers "
            "until the updraft can't hold its weight. The biggest stones can fall at over 100 mph. "
            "Sources: NOAA National Severe Storms Laboratory; Penn State METEO 3.",
            "hashtags": ["weather", "physics", "science"],
            "youtube_shorts": {
                "titles": [
                    "How Does Hail Form? It Falls Up First",
                    "Hail Grows in Layers Like an Onion",
                    "The Biggest Hail Hits at 100+ MPH",
                ],
                "title_angles": ["search", "curiosity", "number"],
                "title_why": "Title 1 is the exact phrase people type, keyword first.",
                "description": "How does hail form? Inside a thunderstorm, an updraft of more than 20 mph lifts a frozen speck "
                "through drops colder than ice that haven't frozen yet. Each drop it hits freezes on in clear and "
                "cloudy layers until the updraft can't hold its weight. The biggest stones can fall at over 100 mph. "
                "Sources: NOAA National Severe Storms Laboratory; Penn State METEO 3.",
                "hashtags": ["weather", "physics", "science"],
                "tags": [
                    "how does hail form",
                    "how hail forms",
                    "hail",
                    "hailstorm",
                    "supercooled water",
                    "updraft",
                    "weather science",
                    "thunderstorm",
                    "physics explained",
                ],
                "pinned_comment": "What's the biggest hail you've ever seen?",
                "category": "education",
            },
            "tiktok": {
                "caption": "Hail falls UP before it falls down 🧊 How hail forms, layer by layer.",
                "hashtags": ["weather", "science", "hail", "learnontiktok"],
                "search_query": "how does hail form",
                "comment_hook": "What's the biggest hail you've ever seen?",
            },
        },
        "sources": [
            {
                "id": "S1",
                "title": "Severe Weather 101: Hail Basics",
                "publisher": "NOAA National Severe Storms Laboratory",
                "year": None,
                "url": "https://nssl.noaa.gov/education/svrwx101/hail",
                "kind": "gov",
            },
            {
                "id": "S2",
                "title": "METEO 3: Introductory Meteorology — hail",
                "publisher": "Penn State",
                "year": None,
                "url": "https://courses.ems.psu.edu/meteo3/node/2029",
                "kind": "org",
            },
        ],
        "claims": [
            {
                "id": "K1",
                "text": "Hail grows inside thunderstorm updrafts by colliding with supercooled water drops that freeze onto it",
                "source": "S1",
                "status": "established",
            },
            {
                "id": "K2",
                "text": "Hail needs updrafts of at least about 10–15 m/s (more than 20 mph)",
                "value": 20,
                "unit": "mph",
                "source": "S2",
                "status": "established",
            },
            {
                "id": "K3",
                "text": "Hailstones have layers of clear and cloudy ice from different temperature and liquid water conditions",
                "source": ["S1", "S2"],
                "status": "established",
            },
            {
                "id": "K4",
                "text": "Hail falls when the updraft can no longer support its weight",
                "source": "S1",
                "status": "established",
            },
            {
                "id": "K5",
                "text": "Very large hailstones (over 4 in) can fall at over 100 mph",
                "value": 100,
                "unit": "mph",
                "source": "S1",
                "status": "established",
            },
            {
                "id": "K6",
                "text": "Hail sizes are compared to everyday objects: pea, golf ball, softball",
                "source": "S1",
                "status": "established",
            },
        ],
    }


if __name__ == "__main__":
    sb = storyboard()
    save_json(os.path.join("projects", SLUG, "storyboard.json"), sb)
    print("ghi storyboard", sum(len(s["vo"].split()) for s in sb["shots"]), "từ")
