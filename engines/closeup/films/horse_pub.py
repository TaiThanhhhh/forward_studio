"""Quán rượu làng của phim `horse` (C04, C05): quầy gỗ tối, tay kéo bia, kệ chai, lò sưởi, dầm gỗ; hai người cãi nhau, chủ quán lau ly, con ngựa gặm cỏ ngoài cửa sổ."""
import math

import beats
import belly_water as W
import bpy
import events
import horse_gait as G
import horse_hill as HH
import horse_land as L
import moves
import numpy as np
import places_in as PI
import places_kit as P
import props as Q
import real
import rig as R
from mathutils import Matrix, Vector
from props import Kit

V3, tau = Vector, math.tau
GUY = {"build": "man", "age": "old", "skin": "#cf9c7c", "hair": "#a9a49a", "hairdo": "short", "beard": "beard", "top": "sweater:#4c5a3a", "bottom": "trousers:#3a342c", "shoes": "boots:#3a2414", "hat": "flatcap:#5b4a34", "face": 21}
PAL = {"build": "man", "skin": "#c98f6c", "hair": "#2a180e", "hairdo": "short", "beard": "moustache", "top": "shirt_rolled:#8a3b22", "bottom": "jeans:#33475e", "shoes": "boots:#4a2e1a", "belt": "#1e130c", "face": 9}
HOST = {"build": "man", "skin": "#d8a98a", "hair": "#5b4632", "hairdo": "bald", "beard": "stubble", "top": "shirt_rolled:#dcd6c6", "tie": "#5a1a1c", "bottom": "trousers:#22201e", "shoes": "boots:#1a1410", "face": 17}
BAR_Z, BAR_Y = 1.08, 0.62                                                          # mặt quầy; mép quầy phía khách
WIN = ("E", -2.75, -1.05, 0.86, 2.08)                                              # cửa sổ mở ra đồi


def mats():
    return dict(oak=Q.grain("pub_oak", (0.045, 0.020, 0.009), (0.135, 0.062, 0.027), scale=4, axis=(8, 8, 0.6), bump=0.25, dist=0.001, rough=0.34, coat=0.35), top=Q.grain("pub_top", (0.060, 0.024, 0.010), (0.170, 0.076, 0.031), scale=3, axis=(0.5, 8, 8), bump=0.15, dist=0.0006, rough=0.16, coat=0.8),
                brass=Q.col("pub_brass", (0.60, 0.38, 0.12), rough=0.22, metal=1.0), cream=P.plaster("pub_wall", (0.56, 0.43, 0.26)), glass=Q.clear_glass("pub_glass", (0.93, 0.95, 0.94)), ale=Q.glass("pub_ale", (0.72, 0.30, 0.06), 1.33), foam=Q.grain("pub_foam", (0.66, 0.58, 0.44), (0.82, 0.76, 0.64), scale=300, bump=0.5, dist=0.001, rough=0.8),
                china=Q.col("pub_china", (0.72, 0.69, 0.62), rough=0.18, coat=0.8), black=Q.col("pub_black", (0.018, 0.017, 0.016), rough=0.4), stone=P.tiles("pub_stone", (0.25, 0.215, 0.17), (0.13, 0.115, 0.095), (0.34, 0.17), 0.95, turn=(math.pi / 2, 0, 0)))


def pint(m, name, full=0.82, at=None):
    """Ly pint đầy bia nâu có bọt. Gốc: đáy ly."""
    root, k = Q.empty(name, at or (0, 0, 0)), Kit()
    k.lathe([(0.0, 0.0), (0.030, 0.0), (0.033, 0.010), (0.0445, 0.148), (0.0425, 0.150), (0.0405, 0.146), (0.0300, 0.012), (0.0, 0.012)], m["glass"], n=36)
    if full:
        h = 0.012 + 0.128 * full
        k.lathe([(0.0, 0.0125), (0.0296, 0.0125), (0.0300 + 0.0100 * full, h), (0.0, h)], m["ale"], n=32).lathe([(0.0300 + 0.0100 * full, h), (0.0302 + 0.0102 * full, h + 0.009), (0.02, h + 0.012), (0, h + 0.011)], m["foam"], n=28)
    k.ob(f"{name}_g", root)
    return root


def bottles(k, x0, x1, y, z, seed=2):
    rnd, x = R.rng(seed), x0
    cs = ((0.045, 0.090, 0.030), (0.13, 0.055, 0.016), (0.55, 0.57, 0.55), (0.17, 0.090, 0.020), (0.035, 0.050, 0.095))
    while x < x1:
        i, h = rnd.randrange(5), rnd.uniform(0.24, 0.32)
        r = rnd.uniform(0.032, 0.041)
        m = Q.col(f"pub_bottle{i}", cs[i], rough=0.07, coat=1.0)
        k.lathe([(0, 0), (r, 0), (r, h * 0.58), (r * 0.72, h * 0.68), (r * 0.32, h * 0.76), (r * 0.30, h), (r * 0.36, h), (0, h)], m, (x, y, z), n=20)
        k.lathe([(r + 0.0006, h * 0.18), (r + 0.0006, h * 0.46)], Q.col(f"pub_label{(i + int(x * 50)) % 4}", ((0.62, 0.55, 0.40), (0.40, 0.05, 0.035), (0.06, 0.05, 0.045), (0.60, 0.44, 0.12))[(i + int(x * 50)) % 4], rough=0.6), (x, y, z), n=20)
        x += r * 2 + rnd.uniform(0.010, 0.026)


def outside(S, horse=True):
    """Ngoài cửa sổ: bãi cỏ dốc nhẹ, rào gỗ, đồi, con ngựa cúi gặm cỏ rồi ngẩng nhìn vào."""
    P.dome(S, sun=(70, 34), nishita=0.085, air=(0.62, 0.70, 0.78), sunny=(1.3, 1.25, 1.1), clouds=0.8)
    P.sunlight((70, 34), 3.4, (1.0, 0.94, 0.84), 1.2)
    xs, ys = np.concatenate([np.arange(3.95, 14, 0.12), np.geomspace(14, 400, 60)]), P.spread(8, 0.14, 300, 1.08) - 1.9
    X, Y = np.meshgrid(xs, ys)
    z = lambda x, y: -0.10 + 0.045 * (np.asarray(x, float) - 4) + 42 * np.clip((np.asarray(x, float) - 40) / 260, 0, 1) ** 1.3 + (P.fbm(np.asarray(x, float) * 0.05, np.asarray(y, float) * 0.05, 7, 4) - 0.5) * 1.6 * np.clip((np.asarray(x, float) - 9) / 20, 0, 1)  # noqa: E731
    one = lambda x, y: float(z(np.array([x]), np.array([y]))[0])  # noqa: E731
    f = P.field("paddock", xs, ys, z(X, Y), L._turf("turf", 0, False))
    f.data.attributes.new("trail", "FLOAT", "POINT")
    P.grass(S, "paddockgrass", (4.0, 15, -8, 4), 130, 0.075, None, center=(6, -1.9), falloff=7, z=z)
    P.trees(S, "paddocktrees", [(16, 5, one(16, 5) - 0.1, 0.9), (22, -9, one(22, -9) - 0.1, 1.1), (30, 3, one(30, 3) - 0.1, 1.2), (19, -3.5, one(19, -3.5) - 0.1, 0.8), (44, -14, one(44, -14) - 0.1, 1.2), (52, 8, one(52, 8) - 0.1, 1.2)], "oak", "summer", 2)
    P.trees(S, "paddockhedge", [(13.5, y, one(13.5, y) - 0.1, 0.8) for y in np.arange(-22, 18, 1.5)], "bush", "summer", 2, wind=0)
    return one


GRAZE = (7.3, -1.9)


def grazer(S, one=None, *, look=None):
    """Con ngựa ngoài cửa sổ: đứng ngang khung cửa, gặm cỏ; look(khung) 0..1 = ngẩng đầu nhìn vào quán."""
    u = look or (lambda _g: 0.0)
    go = G.Rest(GRAZE, -168, ground=(lambda _x, _y: 0.05) if one is None else one, pose=lambda g: (2.05 - 1.85 * u(g) + 0.05 * math.sin(g * 0.21), -0.10 - 0.55 * u(g), 0.35 - 0.35 * u(g) + 0.05 * math.sin(g * 0.45) * (1 - u(g))), cocked="HL")
    solve = G.tracks(S, go, "grazer")
    return go, solve


def room(S, m, later=False):
    """Căn phòng và quầy. later = nhiều năm sau: tường đông treo ảnh thay cho huy hiệu đồng (horse_wall)."""
    floor = P.planks("pub_floor", (0.085, 0.045, 0.022), (0.20, 0.115, 0.058), 0.15, 1.5, 0.45, 0.1, "X")
    k = Kit()
    PI.shell(S, -3.7, 3.7, -3.9, 3.3, 2.55, m["cream"], floor, windows=[(*WIN, 1, 0)], ceiling=P.plaster("pub_ceiling", (0.42, 0.33, 0.21)), skirting=m["oak"], frame=m["oak"], sill=m["oak"])
    for o in [q for q in bpy.data.objects if q.name.endswith("window_glass")]:
        o.hide_render = True
    for x in (-2.7, -0.9, 0.9, 2.7):                                               # dầm trần
        k.box((0.17, 7.2, 0.19), (x, -0.3, 2.47), m["oak"], 0.015)
    for z0, x0, y in ((0.52, -3.68, -0.3), (0.52, 3.68, 1.0)):   # ván ốp chân tường
        k.box((0.03, 4.0 if x0 > 0 else 7.0, 1.04), (x0, y, z0), m["oak"], 0.004).box((0.06, 4.0 if x0 > 0 else 7.0, 0.05), (x0, y, 1.06), m["oak"], 0.006)
    L_, cx = 5.6, -0.75
    k.box((L_, 0.10, BAR_Z - 0.06), (cx, BAR_Y + 0.14, (BAR_Z - 0.06) / 2), m["oak"], 0.006)
    for i in range(9):
        k.box((0.52, 0.03, 0.62), (cx - L_ / 2 + 0.36 + 0.61 * i, BAR_Y + 0.085, 0.56), m["oak"], 0.012)
        k.box((0.40, 0.03, 0.50), (cx - L_ / 2 + 0.36 + 0.61 * i, BAR_Y + 0.075, 0.56), m["oak"], 0.02)
    k.box((L_ + 0.10, 0.62, 0.055), (cx, BAR_Y + 0.31, BAR_Z - 0.0275), m["top"], 0.016)
    k.tube([(cx - L_ / 2, BAR_Y - 0.03, 0.20), (cx + L_ / 2, BAR_Y - 0.03, 0.20)], 0.021, m["brass"], n=14)
    for i in range(6):
        k.tube([(cx - L_ / 2 + 0.2 + 1.04 * i, BAR_Y - 0.03, 0.20), (cx - L_ / 2 + 0.2 + 1.04 * i, BAR_Y + 0.09, 0.24)], 0.010, m["brass"], n=8)
    for i, x in enumerate((-2.10, -1.93, -1.76)):                                  # tay kéo bia bằng sứ
        k.lathe([(0.035, 0), (0.035, 0.02), (0.018, 0.04), (0.016, 0.14), (0.022, 0.15), (0.017, 0.17), (0.026, 0.25), (0.022, 0.33), (0.012, 0.36), (0, 0.362)], m["china"], (x, BAR_Y + 0.40, BAR_Z), n=22)
        k.lathe([(0.0228, 0.145), (0.0228, 0.152)], m["brass"], (x, BAR_Y + 0.40, BAR_Z), n=20).box((0.07, 0.012, 0.085), (x, BAR_Y + 0.355, BAR_Z + 0.10), Q.col(f"clip{i}", ((0.45, 0.05, 0.03), (0.04, 0.16, 0.08), (0.55, 0.40, 0.08))[i], rough=0.4, coat=0.4), 0.008)
    k.box((0.62, 0.22, 0.008), (-0.10, BAR_Y + 0.20, BAR_Z + 0.004), Q.fabric("bar_towel", (0.30, 0.045, 0.035), 300), 0.003)
    k.box((4.6, 0.34, 0.92), (-0.9, 3.10, 0.46), m["oak"], 0.01)                    # tủ sau quầy, gương và kệ chai
    k.box((4.7, 0.38, 0.04), (-0.9, 3.09, 0.94), m["top"], 0.008)
    for z in (1.34, 1.74, 2.12):
        k.box((4.5, 0.20, 0.028), (-0.9, 3.17, z), m["oak"], 0.005)
    for x in (-3.12, -1.64, -0.16, 1.32):
        k.box((0.07, 0.22, 1.42), (x, 3.16, 1.66), m["oak"], 0.008)
    k.box((4.4, 0.012, 1.25), (-0.9, 3.275, 1.60), Q.col("bar_mirror", (0.30, 0.27, 0.22), rough=0.10, metal=1.0), 0.0)
    for i, z in enumerate((0.962, 1.356, 1.756)):
        bottles(k, -3.0, 1.24, 3.13, z, 2 + i)
    for i in range(13):                                                            # ca sứ, ca thiếc treo dưới dầm quầy
        x = -3.2 + 0.36 * i
        mm = (m["china"], m["brass"], Q.col("pewter", (0.36, 0.36, 0.37), rough=0.3, metal=1.0))[i % 3]
        k.tube([(x, 1.50, 2.34), (x, 1.50, 2.26), (x + 0.025, 1.50, 2.24)], 0.003, m["brass"], n=6).lathe([(0, 0), (0.040, 0), (0.046, 0.05), (0.040, 0.10), (0.037, 0.10), (0.042, 0.05), (0.036, 0.006), (0, 0.006)], mm, (x + 0.075, 1.50, 2.14), n=20).tube([(x + 0.034, 1.50, 2.22), (x + 0.004, 1.50, 2.22), (x + 0.004, 1.50, 2.165), (x + 0.036, 1.50, 2.16)], 0.005, mm, n=7, res=3)
    k.box((5.2, 0.16, 0.16), (-0.9, 1.50, 2.42), m["oak"], 0.01)
    for x in () if later else (1.25, 1.62, 1.95, 2.2):                                # huy hiệu đồng trên dây da
        k.box((0.05, 0.008, 0.52), (3.66, x, 1.72), m["black"], 0.002)
        for j in range(4):
            k.tube([(3.645, x + 0.030 * math.cos(a), 1.90 - 0.12 * j + 0.030 * math.sin(a)) for a in np.linspace(0, tau, 20)], 0.005, m["brass"], n=6)
    for x, y in ((-2.5, -1.9), (2.35, -0.25), (-2.9, 0.0)):                          # bàn ghế
        k.lathe([(0.24, 0), (0.25, 0.02), (0.05, 0.06), (0.045, 0.66), (0.10, 0.69), (0, 0.69)], m["black"], (x, y, 0), n=24).lathe([(0, 0.70), (0.36, 0.70), (0.37, 0.715), (0.36, 0.735), (0, 0.735)], m["top"], (x, y, 0), n=44)
        for a in (0.6, 2.9, 4.6):
            px, py = x + 0.62 * math.cos(a), y + 0.62 * math.sin(a)
            k.lathe([(0, 0.43), (0.165, 0.43), (0.175, 0.45), (0.16, 0.475), (0, 0.475)], m["oak"], (px, py, 0), n=26)
            for b in range(4):
                k.tube([(px + 0.10 * math.cos(b * 1.57), py + 0.10 * math.sin(b * 1.57), 0.44), (px + 0.15 * math.cos(b * 1.57), py + 0.15 * math.sin(b * 1.57), 0)], 0.015, m["oak"], n=7)
    hx = -3.55                                                                     # lò sưởi đá bên trái
    k.box((0.34, 1.9, 2.55), (hx, -2.6, 1.27), m["stone"], 0.02).box((0.30, 0.95, 0.85), (hx + 0.08, -2.6, 0.45), m["black"], 0.0).box((0.46, 2.05, 0.13), (hx + 0.06, -2.6, 1.22), m["oak"], 0.012)
    k.ob("pubroom")
    lamps = Kit()
    shade = Q.col("pub_shade", (1.0, 0.56, 0.22), glow=3.2)
    for x, y in ((-3.60, 0.9), (1.75, 3.20), (-3.45, 3.0), (3.6, 0.55)):
        lamps.lathe([(0.055, 0.0), (0.085, 0.10), (0.080, 0.10), (0.050, 0.0)], shade, (x, y, 1.86), n=20).tube([(x, y, 1.80), (x, y, 1.90)], 0.008, m["brass"], n=8)
    lamps.ob("sconces")
    P.soft((-0.2, -0.2, 2.35), (0, 0.5, 1.0), 26, (1.0, 0.68, 0.38), 0.7)
    P.soft((-0.9, 2.5, 2.3), (-0.9, 1.6, 1.2), 24, (1.0, 0.70, 0.40), 1.6, 0.4)
    P.soft((-2.9, -2.5, 0.8), (-1.0, -1.0, 1.0), 9, (1.0, 0.42, 0.13), 0.5)
    P.soft((3.35, -1.9, 1.6), (0.0, 0.2, 1.1), 70, (0.86, 0.94, 1.0), 1.3)
    P.dust(S, (5, 4, 2.2), 70, center=(0.3, -0.8, 1.3), r=0.0012)


def talk(f0, f1, k=0.34, seed=0.0):
    """Miệng đang nói: mở khép theo âm tiết."""
    on = lambda g: beats.ease((g - f0) / 4) * (1 - beats.ease((g - f1) / 5))  # noqa: E731
    return {"+jaw": lambda g: (1.0, k * on(g) * abs(math.sin(g * 0.62 + seed)) * (0.55 + 0.45 * math.sin(g * 0.23 + seed))), "+funnel": lambda g: (1.0, 0.25 * on(g) * max(0.0, math.sin(g * 0.41 + seed)))}


def wiping(S, m, g0=0.0):
    """Chủ quán lau ly: tay trái giữ ly, tay phải xoáy khăn trong miệng ly."""
    cup = lambda g: m["root"](g) @ V3((0.050, -0.330, 1.205 + 0.008 * math.sin(g * 0.10)))  # noqa: E731
    th = lambda g: g * 0.34  # noqa: E731
    rag = lambda g: cup(g) + m["root"](g).to_3x3() @ V3((-0.045 + 0.022 * math.cos(th(g)), 0.022 * math.sin(th(g)), 0.100 + 0.010 * math.sin(th(g) * 0.5)))  # noqa: E731
    m = m.but("L", **moves.hand_on(cup, "L", had=(-0.75, -0.55, 0.25), hap=(-0.45, 0.65, 0.25), root=m["root"], body=m.pose, curl=0.62))
    m = m.but("R", **moves.hand_on(rag, "R", had=lambda g: V3((0.62 + 0.1 * math.cos(th(g)), -0.35, -0.60)), hap=(0.55, 0.30, -0.55), root=m["root"], body=m.pose, curl=0.60))
    return m, cup, rag


def towel(S, rag):
    """Khăn lau vò trong tay, mép thõng xuống."""
    n, c = 22, Q.fabric("glass_towel", (0.66, 0.63, 0.56), 420)
    u, v = np.meshgrid(np.linspace(-1, 1, n), np.linspace(0, 1, n))

    def fn(g):
        p = np.array(rag(g))
        sw = 0.02 * math.sin(g * 0.34 - 1.0)
        x = u * (0.030 + 0.050 * v) + sw * v * v
        y = 0.016 * np.sin(u * 9 + 2) * (0.3 + v) + 0.02 * np.cos(u * 4)
        z = 0.045 - 0.27 * v * (1 - 0.25 * u * u) + 0.010 * np.sin(u * 11)
        return np.stack([p[0] - 0.03 + x, p[1] - 0.045 + y, p[2] + z], -1).reshape(-1, 3)
    i = (np.arange(n - 1)[:, None] * n + np.arange(n - 1)[None]).ravel()
    W.morph(S, "glasstowel", fn, np.stack([i, i + 1, i + n + 1, i + n], 1), c, shadow=True)


def crowd(S, at=None, laugh=None):
    """Khách quen ở bàn: quay lại và cười khi có tiếng đập quầy."""
    rows = [(-1.95, -1.35, 62, 0), (-2.85, -2.35, 130, 1), (1.85, -0.95, -46, 2), (2.55, 0.42, -76, 3), (-2.55, 0.35, 74, 4)]
    looks = ({"build": "woman", "skin": "#dcae8e", "hair": "#8a4a22", "hairdo": "long", "top": "halfzip:#a5652a", "bottom": "jeans:#3c4d63", "shoes": "boots:#3a2414"}, {"build": "man", "skin": "#cf9c7c", "hair": "#6a645c", "hairdo": "short", "top": "overshirt:#6a2c22", "bottom": "trousers:#3a342c", "shoes": "boots:#2c1c10", "hat": "flatcap:#3d3a34"},
             {"build": "man", "skin": "#d8a98a", "hair": "#c8a060", "hairdo": "curly", "top": "sweater:#b98a2c", "bottom": "jeans:#26364a", "shoes": "boots:#4a2e1a"}, {"build": "woman", "skin": "#c98f6c", "hair": "#1c120c", "hairdo": "bob", "top": "shirt:#3f6a62", "bottom": "trousers:#4c3a2c", "shoes": "boots:#2c1c10"},
             {"build": "man", "skin": "#cf9a74", "hair": "#1c120c", "hairdo": "short", "top": "polo:#31506a", "bottom": "jeans:#3a4a5c", "shoes": "sneakers:#cfc8b8"})
    for i, (x, y, yaw, j) in enumerate(rows):
        m = moves.stand("relaxed", seed=i + 31, at=(x, y, 0), yaw=yaw, look=(0.3, -2.0, 1.3))
        if at:
            m = events.notice(m, at, seed=i + 1.0, hold=200)
        keys = [(0, moves.mood("calm"), 0)]
        if laugh is not None:
            f = laugh + 5 * (i % 3)
            keys.append((f, moves.mood("laugh", 0.9), 6))
            m = m.plus({"+ch": lambda g, f=f, i=i: (1.0, (3.5 * beats.ease((g - f) / 6) * math.sin(g * 1.05 + i), 0, 0)), "+headr": lambda g, f=f, i=i: (1.0, (-7 * beats.ease((g - f) / 8) + 2.5 * beats.ease((g - f) / 6) * math.sin(g * 1.05 + i + 0.7), 0, 0))})
        S.person(f"guest{i}", look=looks[j], extra=j in (1, 4), keys=keys, **m)


def table_pints(m):
    for i, (x, y, z, full) in enumerate(((-2.35, -1.75, 0.735, 0.7), (-2.62, -2.02, 0.735, 0.4), (2.22, -0.38, 0.735, 0.8), (2.50, -0.16, 0.735, 0.5), (-2.78, 0.1, 0.735, 0.6), (-1.35, BAR_Y + 0.30, BAR_Z, 0.0), (-1.24, BAR_Y + 0.33, BAR_Z, 0.0), (1.55, BAR_Y + 0.25, BAR_Z, 0.9))):
        pint(m, f"pint{i}", full, (x, y, z))


def argue(S):
    """C04: hai người chỉ tay cãi nhau, chủ quán vừa lau ly vừa đưa mắt nhìn qua nhìn lại; cuối câu người thứ nhất vung tay."""
    a, started, arg, pub, b = S.f("C04", 0), S.f("C04", "started"), S.f("C04", "argument"), S.f("C04", "pub"), S.f("C04", 1.0)
    slap = S.f("C05", 0) + 2
    guy = moves.stand("relaxed", seed=4, at=(0.56, 0.20, 0), yaw=-58, look=(0.0, -1.3, 1.62))
    guy = moves.gesture(guy, "point", started + 6, 26, "R")
    guy = moves.gesture(guy, "shrug", arg - 24, 20, "L")
    guy = slap_arm(guy, slap)
    guy = guy.plus(talk(started, started + 46), talk(arg + 12, b, 0.4, 2.0))
    S.person("guy", look=GUY, keys=[(0, moves.mood("focus", 0.7), 0), (arg + 8, moves.mood("strain", 0.45), 8)], **guy)
    pal = moves.stand("relaxed", seed=9, at=(-0.62, 0.16, 0), yaw=56, look=(0.0, -1.3, 1.62))
    pal = moves.gesture(pal, "point", arg - 8, 30, "L")
    pal = moves.gesture(pal, "wave", S.f("C04", "nineteen"), 14, "R")
    pal = pal.plus(talk(S.f("C04", "nineteen"), arg + 14, 0.34, 1.0))
    S.person("pal", look=PAL, keys=[(0, moves.mood("doubt", 0.8), 0), (arg - 10, moves.mood("smirk", 0.9), 8), (pub, moves.mood("laugh", 0.6), 8)], **pal)
    host(S, a)
    crowd(S)
    go, solve = grazer(S)
    S.track("bar", lambda _g: V3((0.0, 0.45, 1.35)))
    if S.ghost:
        return
    build(S, go, solve, "C04")
    HH.shade_sheet(S, "C04", "in", span=13)
    real.mood(bpy.context.scene, V3((0.3, 0.1, 1.55)), world=0.9)


def host(S, a):
    m = moves.stand("relaxed", seed=14, at=(-0.02, 1.62, 0), yaw=0, look=(0.5, -1.3, 1.5))
    m, cup, rag = wiping(S, m)
    eyes = lambda g: V3((0.55 * math.sin((g - a) * 0.055), -1.3, 1.45))  # noqa: E731
    m = m.but(look=lambda g: (1.0, eyes(g)))
    S.person("host", look=HOST, keys=[(0, moves.mood("smirk", 0.7), 0)], **m)
    S.track("cup", cup)
    S.rag, S.cup = rag, cup


def build(S, go, solve, _shot):
    P.begin(S, far=900, exposure=0.35)
    m = mats()
    room(S, m)
    outside(S)
    G.build(S, go, "grazer", "chestnut", blaze=0.028, voxel=0.008)
    table_pints(m)
    g = pint(m, "hostglass", 0.0)
    S.move(g, lambda f: Matrix.Translation(S.cup(f) + V3((0, 0, -0.075))) @ Matrix.Rotation(0.18, 4, "X") @ Matrix.Rotation(f * 0.05, 4, "Z"))
    towel(S, S.rag)
    return m


SPOT = V3((0.42, BAR_Y + 0.13, BAR_Z + 0.004))                                     # chỗ bàn tay đập xuống


def slap_arm(m, hit, side="L"):
    """Vung tay lên rồi đập phẳng xuống mặt quầy, để nguyên ở đó."""
    go = beats.stroke(hit, up=9, hold=60, down=20, hard=0.9, wind=0.10)
    rise = lambda g: beats.ease((g - hit + 24) / 14)  # noqa: E731
    low = lambda g: m["root"](g) @ V3((0.25, -0.24, 1.10))  # noqa: E731
    top = lambda g: V3((0.50, 0.44, 1.56))  # noqa: E731
    pre = lambda g: V3(low(g)).lerp(top(g), rise(g))  # noqa: E731
    inv = lambda g: m["root"](g).to_3x3().inverted()  # noqa: E731
    pt = beats.reach(pre, lambda _g: SPOT + V3((0, 0, 0.018)), go, arc=(0, 0, 1), bulge=0.05)
    k = lambda g: min(1.0, max(0.0, go(g)))  # noqa: E731
    return m.but(side, **moves.hand_on(pt, side, had=lambda g: inv(g) @ V3((-0.10, 0.75 * k(g) + 0.25, 0.9 * (1 - k(g)) + 0.02)), hap=lambda g: inv(g) @ V3((0.0, 0.45 * (1 - k(g)), -1.0)), root=m["root"], body=m.pose, curl=lambda g: 0.10 + 0.25 * (1 - k(g)), w=lambda g: beats.ease((g - hit + 26) / 8), out=0.5))


def proud(S):
    """C05: tay đập quầy, ly nảy lên; ông già nói chắc nịch; cả quán quay lại cười; máy lướt qua cửa sổ ra con ngựa ngoài đồi."""
    a, people, horses = S.f("C05", 0), S.f("C05", "people"), S.f("C05", "horses")
    hit = a + 2
    guy = slap_arm(moves.stand("relaxed", seed=4, at=(0.56, 0.20, 0), yaw=-58, look=(-0.1, -1.3, 1.62)), hit)
    guy = moves.gesture(guy, "point", S.f("C05", "over"), 40, "R")
    guy = guy.plus(talk(S.f("C05", "one"), horses + 20, 0.38))
    S.person("guy", look=GUY, keys=[(0, moves.mood("strain", 0.45), 0), (S.f("C05", "over"), {**moves.mood("focus", 0.5), "headr": (-5, 0, 0)}, 9)], **guy)
    ev = events.happen(S, "hit", hit, SPOT, 0.5)
    pal = events.notice(moves.stand("relaxed", seed=9, at=(-0.62, 0.16, 0), yaw=56, look=(0.0, -1.3, 1.62)), ev)
    S.person("pal", look=PAL, keys=[(0, moves.mood("smirk", 0.9), 0), (hit + 5, moves.mood("surprise", 0.5), 4), (people - 8, moves.mood("laugh", 1.0), 8)], **pal)
    ev.done.add("body")                                                            # chính người đập quầy: ngực và vai dồn theo cú đập (beats.stroke)
    host(S, a)
    crowd(S, ev, people - 10)
    go, solve = grazer(S, look=lambda g: beats.ease((g - horses + 6) / 22))
    S.track("slap", lambda _g: SPOT)
    S.track("out", lambda _g: V3((6.1, -1.9, 1.65)))
    if S.ghost:
        return
    m = build(S, go, solve, "C05")
    hop = lambda g, lag, h: h * abs(beats.ring(g - hit - lag, 4.0, 3.2)) if g > hit + lag else 0.0  # noqa: E731
    for i, (x, y, full) in enumerate(((0.20, BAR_Y + 0.20, 0.9), (0.70, BAR_Y + 0.26, 0.55))):
        p = pint(m, f"jump{i}", full)
        S.move(p, lambda g, x=x, y=y, i=i: Matrix.Translation((x, y, BAR_Z + hop(g, i, 0.022))) @ Matrix.Rotation(0.10 * beats.ring(g - hit - i, 3.0, 4.0), 4, "Y"))
    rnd, n = np.random.default_rng(2), 70
    src = np.array([0.20, BAR_Y + 0.20, BAR_Z + 0.16])
    v0, r = np.stack([rnd.normal(0, 0.35, n), rnd.normal(0, 0.35, n), rnd.uniform(0.5, 1.5, n)], 1), rnd.uniform(0.0008, 0.0032, n)

    def spill(g):
        t = max(0.0, (g - hit - 1) / 30)
        q = src + v0 * t
        q[:, 2] = np.maximum(BAR_Z + 0.001, q[:, 2] - 4.9 * t * t)
        return q, r * (t > 0)
    W.beads(S, "spill", spill, m["ale"], 2)
    ev.done.add("matter")
    real.mood(bpy.context.scene, V3((0.3, 0.1, 1.55)), world=0.9)


STAGES = {"argue": argue, "proud": proud}
