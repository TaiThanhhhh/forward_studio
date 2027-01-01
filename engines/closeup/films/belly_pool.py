"""Bể bơi ngoài trời của phim `belly`: Max trượt chân, bàn tay ấn vào nước, thả lỏng như búp bê vải, bể sâu, một đầu ngón tay. C03, C04, C09 (trên mặt nước), C11, C20, C22.

Mặt sân z = 0, mép bể y = 0, nước z = −0,10 về phía −y. Max đứng ở mép quay mặt xuống nước."""
import math

import belly_body as B
import belly_water as W
import bpy
import moves
import numpy as np
import places_kit as P
import props as Q
import rig as R
from mathutils import Matrix, Vector
from moves import mood
from moves_core import _pose, trunk
from props import col, Kit

LEVEL = -0.10
SUN = (-128, 47)


def tile(name, a, b, size=0.10, rough=0.16):
    return P.tiles(name, a, b, (size, size), rough, 0.0)


def basin(S, deep=1.35, x=(-6.5, 6.5), y=(-13.0, 0.0), caustic=1.2, lanes=True, clock=None):
    """Lòng bể lát gạch xanh, vạch làn, vệt nắng đáy bể."""
    fl, wl, dark = tile("pool_tile", (0.24, 0.62, 0.72), (0.50, 0.74, 0.78)), P.tiles("wall_tile", (0.20, 0.56, 0.68), (0.48, 0.72, 0.76), (0.10, 0.10), 0.16, 0.0, turn=(math.pi / 2, 0, 0)), col("lane_navy", (0.012, 0.055, 0.17), rough=0.25)
    P.plane("pool_bed", x[0], x[1], y[0], y[1], fl, -deep)
    k = Kit()
    for yy in y:
        k.grid([[(x[0], yy, -deep), (x[1], yy, -deep)], [(x[0], yy, 0.0), (x[1], yy, 0.0)]], wl, False)
    for xx in x:
        k.grid([[(xx, y[0], -deep), (xx, y[1], -deep)], [(xx, y[0], 0.0), (xx, y[1], 0.0)]], P.tiles("side_tile", (0.20, 0.56, 0.68), (0.48, 0.72, 0.76), (0.10, 0.10), 0.16, 0.0, turn=(math.pi / 2, 0, math.pi / 2)), False)
    if lanes:
        for i in range(-2, 3):
            k.box((0.25, y[1] - y[0] - 3.0, 0.004), (i * 2.5, (y[0] + y[1]) / 2, -deep + 0.003), dark)
    k.ob("basin")
    for m in (fl, wl, dark):
        W.caustic(S, m, caustic, 2.3, clock=clock)


def lounger(k, at, yaw, cloth, frame):
    mx = Matrix.Translation(at) @ Matrix.Rotation(math.radians(yaw), 4, "Z")
    for s in (-1, 1):
        k.tube([(s * 0.30, -0.95, 0.32), (s * 0.30, 0.30, 0.32), (s * 0.30, 0.92, 0.72)], 0.018, frame, n=8, mx=mx)
        for y in (-0.80, 0.25):
            k.tube([(s * 0.30, y, 0.32), (s * 0.30, y, 0.0)], 0.018, frame, n=8, mx=mx)
    k.grid([[(-0.29, y, z), (0.29, y, z)] for y, z in ((-0.94, 0.335), (-0.4, 0.322), (0.30, 0.335), (0.60, 0.53), (0.91, 0.73))], cloth, mx=mx)


def lido(S, *, sun=SUN, evening=False, people=True, deep=1.35, water=True, clock=None, ripple=0.30, hole=None):
    """Bể bơi khu nghỉ: sân đá sáng, ghế nằm, ô sọc, chòi cứu hộ, hàng rào cây, người thật ở phía sau."""
    P.begin(S, far=400.0, exposure=0.10 if evening else -0.08)
    if evening:
        P.dome(S, sun=(-118, 9), nishita=0.10, air=(0.92, 0.62, 0.46), sunny=(2.9, 1.5, 0.7), clouds=0.35, lit=(1.7, 1.05, 0.72), shade=(0.55, 0.42, 0.50))
        P.sunlight((-118, 12), 4.2, (1.0, 0.66, 0.36), 1.0)
    else:
        P.dome(S, sun=sun, nishita=0.10, air=(0.66, 0.78, 0.90), sunny=(1.5, 1.4, 1.25), clouds=0.35, lit=(1.25, 1.22, 1.16), shade=(0.56, 0.62, 0.72))
        P.sunlight(sun, 4.6, (1.0, 0.94, 0.84), 0.6)
    stone, cop = P.tiles("deck_stone", (0.62, 0.57, 0.49), (0.40, 0.37, 0.32), (0.60, 0.40), 0.55), Q.grain("coping", (0.60, 0.58, 0.53), (0.74, 0.72, 0.67), scale=30, bump=0.15, dist=0.001, rough=0.5)
    for n, x0, x1, y0, y1 in (("n", -30, 30, 0.34, 30), ("s", -30, 30, -40, -13.34), ("w", -30, -6.84, -13.34, 0.34), ("e", 6.84, 30, -13.34, 0.34)):
        P.plane(f"deck_{n}", x0, x1, y0, y1, stone, -0.004)
    k = Kit()
    for i in range(23):
        k.box((0.592, 0.40, 0.07), (-6.6 + 0.6 * i, 0.15, -0.031), cop, 0.018).box((0.592, 0.40, 0.07), (-6.6 + 0.6 * i, -13.15, -0.031), cop, 0.018)
    for i in range(22):
        for s in (-1, 1):
            k.box((0.40, 0.592, 0.07), (s * 6.65, -0.36 - 0.6 * i, -0.031), cop, 0.018)
    k.ob("coping")
    basin(S, deep, clock=clock)
    if water:
        mat = W.surface(S, "lido_water", (0.84, 0.97, 0.98), ripple=ripple, scale=2.6, clock=clock)
        k = Kit().grid([[(x, y, LEVEL) for x in (-6.5, 6.5)] for y in (-13.0, 0.0)], mat) if hole is None else Kit()
        if hole is not None:                                                       # chừa chỗ cho mặt nước động ở giữa
            x0, x1, y0, y1 = hole
            for a, b, c, d in ((-6.5, x0, -13, 0), (x1, 6.5, -13, 0), (x0, x1, -13, y0), (x0, x1, y1, 0)):
                k.grid([[(x, y, LEVEL) for x in (a, b)] for y in (c, d)], mat)
        W.calm_water(k.ob("lido_water"))
    k, white, teal, wood = Kit(), col("alu_white", (0.68, 0.68, 0.66), rough=0.35, coat=0.3), Q.fabric("sling_teal", (0.03, 0.26, 0.30), 300), Q.grain("teak", (0.22, 0.12, 0.06), (0.40, 0.25, 0.14), scale=6, axis=(9, 9, 0.6), rough=0.6)
    cream, coral = Q.fabric("umb_cream", (0.74, 0.70, 0.60), 200), Q.fabric("umb_coral", (0.70, 0.17, 0.09), 200)
    for i, x in enumerate((-5.6, -4.4, -1.5, 0.0, 3.0, 4.3, 5.6)):
        lounger(k, (x, 3.7 + 0.12 * math.sin(i * 2), 0), 180 + 5 * math.sin(i * 3), (teal, cream)[i % 2], white)
        if i % 2:
            k.box((0.50, 0.7, 0.03), (x, 3.2, 0.345), (coral, cream)[i % 3 == 0], 0.012)
    for i, x in enumerate((-5.0, -0.75, 3.7)):                                     # ô sọc
        k.lathe([(0.24, 0), (0.24, 0.06), (0.03, 0.09), (0.025, 2.45), (0, 2.47)], white, (x, 4.7, 0), n=14)
        for j in range(16):
            a, b = math.tau * j / 16, math.tau * (j + 1) / 16
            m = (cream, (coral, teal, coral)[i])[j % 2]
            p = lambda q, r, z, x=x: (x + r * math.cos(q), 4.7 + r * math.sin(q), z)  # noqa: E731
            k.add([p(a, 1.35, 2.02), p(b, 1.35, 2.02), p(b, 0.7, 2.30), p(a, 0.7, 2.30)], [(0, 1, 2, 3)], m, False).add([p(a, 0.7, 2.30), p(b, 0.7, 2.30), (x, 4.7, 2.44)], [(0, 1, 2)], m, False).add([p(a, 1.35, 2.02), p(b, 1.35, 2.02), p(b, 1.36, 1.86), p(a, 1.36, 1.86)], [(0, 1, 2, 3)], m, False)
    for s in (-0.34, 0.34):                                                        # chòi cứu hộ
        k.tube([(-3.1 + s * 1.25, 1.35, 0), (-3.1 + s, 1.70, 1.75)], 0.035, white, n=8).tube([(-3.1 + s * 1.25, 2.35, 0), (-3.1 + s, 2.05, 1.75)], 0.035, white, n=8)
    for i in range(5):
        k.tube([(-3.1 - 0.40 + 0.01 * i, 1.42 + 0.065 * i, 0.32 * (i + 1)), (-3.1 + 0.40 - 0.01 * i, 1.42 + 0.065 * i, 0.32 * (i + 1))], 0.016, white, n=8)
    k.box((0.72, 0.50, 0.05), (-3.1, 1.88, 1.74), wood, 0.01).box((0.72, 0.05, 0.60), (-3.1, 2.12, 2.05), wood, 0.01)
    P.imported("lifebuoy", 0.74, (-3.1, 1.30, 0.74))
    P.imported("medical_box", 0.46, (-2.42, 2.35, 0), 0.5)
    P.imported("plastic_crate_01", 0.42, (-3.95, 2.30, 0), 0.3)
    P.imported("WetFloorSign_01", 0.63, (1.15, 1.75, 0), 0.4)
    for i, (x, y, q) in enumerate(((-0.05, 5.35, 0.5), (-1.55, 5.15, -0.6), (4.55, 5.40, 0.3), (-5.75, 5.35, 0.2))):
        P.imported("plastic_monobloc_chair_01", 0.88, (x, y, 0), q + 0.1 * i)
    for s in (-1, 1):                                                              # thang inox xuống bể
        k.tube([(4.6 + s * 0.24, 0.55, 0.0), (4.6 + s * 0.24, 0.50, 0.80), (4.6 + s * 0.24, 0.10, 0.92), (4.6 + s * 0.24, -0.10, 0.55), (4.6 + s * 0.24, -0.08, -1.0)], 0.021, col("steel_rail", (0.62, 0.63, 0.64), rough=0.16, metal=1.0), n=10, res=6)
    for y in (0.0, 9.3):
        k.box((7.0, 0.12, 3.0), (-9.5, 11 + y * 0.1, 1.5), wood, 0.02)
    k.ob("lounge")
    P.trees(S, "hedge", [(-14 + 0.75 * i, 8.2 + 0.2 * math.sin(i * 2.3), 0, 0.85 + 0.1 * (i % 3)) for i in range(38)], "bush", variants=2)
    P.trees(S, "shade", [(-11, 13, 0, 1.0), (-5.5, 12.5, 0, 0.9), (0.8, 14.5, 0, 1.1), (6.2, 12.6, 0, 0.95), (12, 14, 0, 1.1), (-13, -16, 0, 1.0), (-4, -19, 0, 1.1), (6, -18, 0, 1.0), (14, -15, 0, 1.1), (15, -2, 0, 1.0), (-15, -3, 0, 1.0)], "oak", variants=2)
    if people:
        rows = (("a", "man", "#c89070", "tee:#e8e4da", "shorts:#2f4f4a", (1.7, 5.2, 0), 25, "stand"), ("b", "woman", "#a8714c", "tee:#d9674a", "shorts:#e8e0d0", (2.5, 5.0, 0), -40, "phone"), ("c", "woman", "#e0b090", "polo:#c8321f", "shorts:#c8321f", (-2.2, 2.6, 0), 10, "watch"),
                ("d", "kid", "#c98f6a", "tee:#3f8fb0", "shorts:#e6b730", (-0.9, 6.3, 0), 60, "cheer"))
        for n, b, sk, t, bt, at, yaw, act_ in rows:
            m = moves.extras_cycle(act_, 0.11 + 0.21 * len(n + b), at=at, yaw=yaw, size={"kid": 0.68, "woman": 0.94}.get(b, 1.0))
            S.person(f"guest_{n}", look={"build": b, "skin": sk, "hair": "#2a1a10", "top": t, "bottom": bt, "shoes": "sneakers"}, extra=True, **m)
        m = moves.extras_cycle("sit", 0.7, at=(4.3, 3.35, 0), yaw=0, seat=0.36)
        S.person("guest_e", look={"build": "man", "skin": "#8a5a3c", "hair": "#120d0a", "top": "tee:#5a7052", "bottom": "shorts:#d8cfb8", "shoes": "sneakers", "hat": "cap:#e8e4da"}, extra=True, **m)


def wet_look(who, k=0.55):
    """Áo quần, tóc ướt: sẫm và bóng hơn."""
    for m in bpy.data.materials:
        if m.name.startswith(f"{who}:") and m.use_nodes and any(s in m.name for s in ("top", "bottom", "cloth", "fabric", "tee", "short", "hair")):
            for p in (n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"):
                if not p.inputs["Roughness"].links:
                    p.inputs["Roughness"].default_value = 0.34
                p.inputs["Coat Weight"].default_value = max(p.inputs["Coat Weight"].default_value, 0.35 * k)


# ================================================================ C03: trượt chân
def c03(S):
    f = lambda w, n=1: S.f("C03", w, n)  # noqa: E731
    a, slip, end = f(0.0), f("yours"), f("pool")
    at = B.path([(a - 3, (0, 0.17, 0.915)), (slip, (0, 0.17, 0.915)), (slip + 9, (0, 0.03, 0.88)), (slip + 22, (0, -0.52, 0.66)), (f("side"), (0, -0.95, 0.30)), (end, (0, -1.13, 0.125)), (f(1.0), (0, -1.15, 0.108)), (f(1.0) + 6, (0, -1.15, 0.105))])
    pitch = B.path([(a - 3, 0.0), (slip, 1.0), (slip + 9, 14.0), (slip + 22, 56.0), (f("side"), 79.0), (end, 85.0), (f(1.0) + 6, 86.0)])
    roll = B.path([(slip, 0.0), (slip + 14, 7.0), (end, 2.0)])
    root = B.hung(at, pitch, 0.0, roll, pivot=Vector((0, -0.02, 0.915)))
    stand = moves.bases(0.0)["STAND"]
    proud = {**stand, **moves.arm_fk(trunk(stand)[2], "R", flex=6, abd=16, elbow=40)}
    w = B.path([(slip - 2, 0.0), (slip + 8, 0.35), (slip + 24, 0.95), (end, 1.0), (end + 5, 1.0)])
    m = moves.Move(stand, B.merge(proud, B.splat(), w, 0), root)
    skid = lambda g: B.ease(g, slip - 2, slip + 7) * (1 - B.ease(g, slip + 8, slip + 20))  # noqa: E731
    m = m.plus({"+ftR": lambda g: (skid(g), (0, 0.16, 0.03)), "+haR": lambda g: (skid(g), (-0.12, -0.20, 0.30)), "+haL": lambda g: (skid(g), (0.18, 0.10, 0.34))})
    look = B.path([(a, (0.3, -5, 1.3)), (slip + 4, (0.0, -2.0, 0.5)), (end, (0.0, -1.6, 2.4)), (end + 9, (0, -1.6, 2.5))])
    m = m.but("look", look=lambda g: (1.0, look(g)))
    S.person("max", look=B.MAX, keys=[(a, mood("joy", 0.7), 0), (slip + 2, mood("surprise", 0.9), 5), (f("side"), mood("fear", 1.0), 8)], **m)
    S.track("max", lambda g: at(g))
    if S.ghost:
        return
    lido(S)
    P.soft((1.6, -4.4, 1.6), (0, -0.6, 0.6), 46, (1.0, 0.95, 0.88), 1.8)
    drops = W.drop_mat()                                                           # vệt nước trơn trên mép, vài giọt văng theo gót chân
    wet = R.solid(Q.tagged("wet_stone"), (0.24, 0.22, 0.19), rough=0.06, coat=1.0)
    Kit().add([(0.42 * math.cos(q) * (1 + 0.2 * math.sin(3 * q)), 0.20 + 0.16 * math.sin(q) * (1 + 0.15 * math.cos(2 * q)), 0.0062) for q in np.linspace(0, math.tau, 40)[:-1]], [tuple(range(39))], wet, False).ob("wet_patch")
    rnd = np.random.RandomState(3)
    v, r = np.stack([rnd.normal(0, 0.5, 60), rnd.uniform(0.3, 1.5, 60), rnd.uniform(0.5, 2.0, 60)], 1), rnd.uniform(0.002, 0.006, 60)

    def kick(g):
        t = max(0.0, (g - slip) / 60)
        p = np.array([0.0, 0.2, 0.01]) + v * t - np.array([0, 0, W.G / 2]) * t * t
        return p, r * (t > 0) * (p[:, 2] > 0)
    W.beads(S, "kick", kick, drops)


# ================================================================ C04: bàn tay ấn từ từ
def reach_down(S, point, *, at=(0.0, 0.22, 0.045), yaw=0.0, had=(0.05, -0.95, -0.30), hap=(0, -0.25, -0.97), curl=0.10, look=None, face="curious", person="max", finger=False):
    """Max quỳ ở mép bể, tay phải với xuống nước. point(khung) = chỗ lòng bàn tay (hoặc cổ tay khi finger)."""
    s = _pose((0.0, 0.10, 0.40), (80, 0, 0), (22, 0, 0), (10, -4, 0), feet={"R": (-0.13, 0.0, 0, 0), "L": (0.13, 0.0, 0, 0)}, sole=0.0, look=(0, -0.8, -0.1), splay=(12, 12))
    for q, x in (("R", -1), ("L", 1)):
        s |= {f"ft{q}": (x * 0.13, 0.46, 0.150), f"ftr{q}": (84, 0, 0), f"mtp{q}": 20.0}
    s |= {"haL": (0.24, -0.16, 0.045), "hadL": (0.0, -0.9, -0.3), "hapL": (0, 0.2, -0.98), "onL": 0.0, "polL": Vector((0.9, 0.5, -0.2)), "curlL": 0.3}
    m = moves.Move(s, {}, B.stay(moves.place(at, yaw)))
    m = m.but("R", **moves.hand_on(point, "R", had=had, hap=hap, root=m["root"], body=m.pose, curl=curl, down=(-0.6, 0.4, -0.2), hold=not finger))
    m = m.plus(moves.idle("curious", 3, arms=False, shift=False, look=False))
    if look:
        m = m.but("look", look=lambda g: (1.0, m["root"](g).inverted() @ Vector(look(g))))
    S.person(person, look=B.MAX, keys=[(S.film[0], mood(face, 0.8), 0)], **m)
    return m


def c04(S):
    f = lambda w, n=1: S.f("C04", w, n)  # noqa: E731
    touch, deep = f("soft"), f("move")
    x0, y0 = -0.20, -0.52
    z = B.path([(f(0.0) - 3, 0.085), (f("is"), 0.040), (touch, 0.014), (f("as"), 0.004), (f("time"), -0.028), (deep, -0.060), (f(1.0) + 3, -0.075)])
    p = lambda g: Vector((x0, y0, LEVEL + z(g)))  # noqa: E731
    reach_down(S, p, look=p, face="calm")
    S.track("palm", p)
    if S.ghost:
        return
    fr = lambda g: max(0.0, (g - touch) / 30)  # noqa: E731
    near = (-1.6, 1.2, -1.8, -0.001)
    lido(S, hole=near, ripple=0.10)

    def h(X, Y, g):
        b = 0 * X
        for i, (dx, dy) in enumerate(((0, -0.10), (0.03, -0.09), (-0.03, -0.09), (0, 0.0))):
            r = np.hypot(X - x0 - dx, Y - y0 - dy)
            b += W.ring(r, fr(g) - 0.05 * i, speed=0.30, size=0.0052, wave=0.075, front=0.05, fade=2.2)
        r = np.hypot((X - x0) / 1.0, (Y - y0 + 0.03) / 1.7)
        dip = max(0.0, 0.010 - max(0.0, z(g) - 0.004)) if g > touch else 0.0
        return LEVEL + b - dip * 0.9 * np.exp(-(r / 0.050) ** 2) + dip * 0.35 * np.exp(-((r - 0.085) / 0.03) ** 2)
    W.pond(S, "near_water", np.concatenate([np.arange(near[0], -0.55, 0.05), np.arange(-0.55, 0.15, 0.006), np.arange(0.15, near[1] + 0.01, 0.05)]), np.concatenate([np.arange(near[2], -0.95, 0.05), np.arange(-0.95, -0.10, 0.006), np.linspace(-0.10, near[3], 4)]), h, W.surface(S, "touch_water", (0.86, 0.97, 0.98), ripple=0.06, scale=2.6))
    P.soft((-0.9, -1.8, 0.8), (x0, y0, 0), 7, (1.0, 0.95, 0.88), 0.7)


# ================================================================ C09 (trên mặt nước): nước đánh trả
def slap(S):
    f = lambda w, n=1: S.f("C09", w, n)  # noqa: E731
    hit = f("fast") + 6
    t = W.slow([(f("that"), -0.045), (hit, 0.0), (f("shoves"), 0.060), (f(1.0), 0.230)])
    v0, stop, deep = 4.4, 0.075, 0.165
    under = lambda s: LEVEL - v0 * s if s <= 0 else LEVEL - deep * math.sin(min(1.0, s / stop) * math.pi / 2) + 0.03 * W.s1(s, stop, 0.2)  # noqa: E731
    root = B.hung(lambda g: Vector((0, -1.6, under(t(g)) + 0.118)), 88)
    give = lambda g: B.st(t(g) / 0.05)  # noqa: E731
    m = moves.Move(B.splat(), {}, root).plus({"+haR": lambda g: (give(g), (0, 0.10, 0.02)), "+haL": lambda g: (give(g), (0, 0.10, 0.02)), "+ftR": lambda g: (give(g), (0, 0.12, 0.05)), "+headr": lambda g: (give(g), (-9, 0, 0))})
    S.person("max", look=B.MAX, keys=[(f(0.0), mood("fear", 1.0), 0), (hit, mood("pain", 1.0), 5)], **m)
    S.track("max", lambda g: Vector((0, -1.6, under(t(g)) + 0.1)))
    if S.ghost:
        return
    near = (-2.2, 2.2, -4.2, -0.001)
    lido(S, hole=near)
    far, rim, out = B.outline(S, "max", hit, z=LEVEL + 0.004)
    memo = {}

    def h(X, Y, g):
        d = memo.setdefault(X.shape, far(X, Y))
        s = t(g)
        if s <= 0:
            return LEVEL + 0 * X
        heap = 0.10 * W.s1(s, 0, 0.05) * np.exp(-((d - 0.06 - 1.5 * s) / (0.07 + 0.55 * s)) ** 2) - 0.03 * W.s1(s, 0.03, 0.12) * np.exp(-((d - 0.42 - 1.9 * s) / 0.22) ** 2)
        rough = 0.010 * W.s1(s, 0.01, 0.08) * np.exp(-np.maximum(d, 0) / 0.4) * (np.sin(21 * X + 14 * s) * np.sin(18 * Y - 9 * s) + 0.6 * np.sin(37 * X - 11 * Y))
        top = LEVEL + heap + rough
        return top + (min(LEVEL, under(s) - 0.004) - top) * W.s1(-d, -0.03, 0.035)
    W.pond(S, "near_water", np.arange(near[0], near[1] + 0.01, 0.030), np.linspace(near[2], near[3], 142), h, W.surface(S, "slap_water", (0.84, 0.97, 0.98), ripple=0.22, scale=5.0, clock=lambda g: t(g) * 8))
    _o, at, _f = W.crown(S, "sheet", rim, out, t, W.spray_mat(), speed=6.0, rise=0.95, life=0.10, ages=28, ragged=0.45, z0=LEVEL - 0.02)
    W.shower(S, "sheet_drops", at, rim, out, t, W.drop_mat(), 3600, life=0.10, r=(0.002, 0.007), spread=0.30, z0=LEVEL)
    P.soft((1.8, -4.8, 1.3), (0, -1.7, 0.1), 34, (1.0, 0.95, 0.88), 1.6)


# ================================================================ C11: thả lỏng như búp bê vải
def c11(S):
    f = lambda w, n=1: S.f("C11", w, n)  # noqa: E731
    go = f("go")
    m = moves.real("s_Depressed_FW", f(0.0) - 4, cut=(115, 208), at=(0.10, 1.55, 0), yaw=4, sole=0.0, curl=0.12, head=False, look=(0.25, -4.0, 1.15))      # rũ người đi tới thật: vai xuôi, tay buông thõng, mắt vẫn thấy được
    S.person("max", look=B.MAX, keys=[(f(0.0), mood("wince", 0.6), 0), (go, mood("doubt", 1.0), 6)], **m)
    if S.ghost:
        return
    lido(S)
    wet_look("max")
    k = moves.extras_cycle("stand", 0.4, at=(-0.95, 1.7, 0), yaw=38, size=0.68)
    S.person("kid", look={"build": "kid", "skin": "#c98f6a", "hair": "#3a2415", "top": "tee:#3f8fb0", "bottom": "shorts:#d9674a", "shoes": "bare"}, extra=True, **k.but("look", base={"look": (1.0, -2.0, 1.9), **mood("surprise", 0.8)}))
    P.soft((1.5, -2.6, 2.0), (0, 0.8, 1.3), 34, (1.0, 0.94, 0.86), 1.5).visible_glossy = True


# ================================================================ C20: bể sâu
def lettering(text, m, at, h, rot=(math.pi / 2, 0, 0)):
    """Chữ sơn trên gạch (vạch độ sâu của bể)."""
    cu = bpy.data.curves.new(f"text_{text}", "FONT")
    cu.body, cu.size, cu.align_x, cu.align_y, cu.extrude, cu.offset = text, h, "CENTER", "CENTER", 0.0006, 0.004 * h / 0.1
    cu.materials.append(m)
    ob = P.put(f"text_{text}", cu, None, at)
    ob.rotation_euler = rot
    return ob


def depth_mark(x=0.0):
    white, ink = col("mark_tile", (0.80, 0.80, 0.77), rough=0.12, coat=0.6), col("mark_ink", (0.01, 0.035, 0.12), rough=0.3)
    k = Kit()
    for i in range(4):
        k.box((0.148, 0.148, 0.006), (x - 0.225 + 0.15 * i, 0.43, 0.001), white, 0.002)
    k.ob("mark_tiles")
    lettering("12 FT", ink, (x, 0.43, 0.0048), 0.155, (0, 0, 0))


def c20feet(S):
    """Chân trần bước tới mép, vạch 12 FT ngay cạnh."""
    f = lambda w, n=1: S.f("C20", w, n)  # noqa: E731
    m = moves.walk(1.0, frm=(0.52, 1.75), to=(0.52, 0.30), start=f(0.0) - 14, stop=f("and"), sole=0.0)
    S.person("max", look=B.MAX, **m)
    S.track("mark", lambda _g: Vector((0.0, 0.43, 0.0)))
    if S.ghost:
        return
    lido(S, deep=3.7)
    depth_mark()
    P.soft((-1.4, -1.8, 1.3), (0.2, 0.4, 0.1), 14, (1.0, 0.94, 0.86), 1.0)


def c20(S):
    """Chắp tay lên cao, hít sâu, sẵn sàng."""
    f = lambda w, n=1: S.f("C20", w, n)  # noqa: E731
    s = moves.bases(0.0)["STAND"]
    ready = {**B.arms(s, -0.18, 0.10, 1.0, curl=0.05, elbow=(0.9, 0.35, 0.0)), "sp": (2, 0, 0), "ch": (-3, 0, 0)}
    low = {**B.arms(s, 0.10, 0.02, -1.0, had=(0.05, -0.1, -1), hap=(-1, 0, 0), bend=0.97, curl=0.3)}
    w = lambda g: B.ease(g, f("find") - 6, f("water") + 4)  # noqa: E731
    m = moves.Move(s, B.merge(low, ready, w, 2), B.stay(moves.place((0, 0.02, 0)))).plus({"+ch": lambda g: (1.0, (-3.5 * B.ease(g, f("deep"), f(1.0)), 0, 0)), "+pel": lambda g: (1.0, (0, 0, -0.004 * math.sin(g / 9)))})
    m = m.but("look", look=lambda g: (1.0, (0.15, -3.4, 0.7)))
    S.person("max", look=B.MAX, keys=[(f("and"), mood("focus", 0.7), 0), (f("deep"), mood("joy", 0.75), 10)], **m)
    if S.ghost:
        return
    lido(S, deep=3.7)
    depth_mark()
    P.soft((1.6, -3.2, 1.8), (0, 0, 1.3), 40, (1.0, 0.94, 0.86), 1.7).visible_glossy = True


# ================================================================ C22: một đầu ngón tay
def c22(S):
    f = lambda w, n=1: S.f("C22", w, n)  # noqa: E731
    touch = f("one") + 2
    x0, y0 = -0.10, -0.62
    z = B.path([(f(0.0) - 3, 0.060), (touch, 0.0), (touch + 7, -0.004), (touch + 20, 0.020), (f("opens"), 0.075), (f(1.0) + 3, 0.105)])
    tip = lambda g: Vector((x0, y0, LEVEL + z(g)))  # noqa: E731
    had = Vector((0.10, -0.62, -0.78)).normalized()
    wrist = lambda g: tip(g) - had * 0.172  # noqa: E731                          # đầu ngón trỏ cách cổ tay 17 cm
    with B.one_finger("R"):
        reach_down(S, wrist, at=(0.05, 0.20, 0.045), had=tuple(had), hap=(0.05, 0.78, -0.62), curl=0.85, look=tip, face="calm", finger=True)
    S.track("tip", lambda _g: Vector((x0, y0, LEVEL)))
    if S.ghost:
        return
    near = (-2.2, 2.0, -2.8, -0.001)
    lido(S, evening=True, hole=near, ripple=0.05)
    sec = lambda g: max(0.0, (g - touch) / 30)  # noqa: E731

    def h(X, Y, g):
        r = np.hypot(X - x0, Y - y0)
        return LEVEL + W.ring(r, sec(g), speed=0.52, size=0.0075, wave=0.085, front=0.06, fade=2.6) + W.ring(r, sec(g) - 0.55, speed=0.52, size=0.0045, wave=0.085, front=0.06, fade=2.6)
    W.pond(S, "near_water", np.arange(near[0], near[1] + 0.001, 0.014), np.linspace(near[2], near[3], 200), h, W.surface(S, "door_water", (0.86, 0.97, 0.98), ripple=0.03, scale=2.6))


STAGES = {"slip": c03, "palm": c04, "slap": slap, "floppy": c11, "deepfeet": c20feet, "deepend": c20, "finger": c22}
