"""Sân khấu giữa trời: C02–C10, C12 (D-057). Gốc = hông của Ava, cả khung đang rơi; mây và đất trôi lên."""
import math

import moves
import props as Q
import rig as R
import skydive_kit as K
from mathutils import Vector
from moves import mood
from props import Kit, col
from skydive_kit import AVA, ease, LEO, lerp, path, SIZE

V = 54.0                                                                           # m/s, nằm sấp
BELOW = Vector((-2.6, -5.0, -15.0))                                                # Leo so với Ava trước lúc đuổi


def heaven(S, shot, base, **kw):
    a, b = S.f(shot, 0.0), S.f(shot, 1.0)
    return K.air(S, K.fell([(a - 5, V), (b + 5, V)], base), **kw)


def leo_below(S, at=BELOW, keys=(), look=None):
    m = moves.freefall("belly", at=at, yaw=150, seed=9)
    S.person("leo", look=LEO, keys=keys, **(K.gaze(m, look) if look else m))


# ================================================================ C02: ngang mặt · từ dưới lên · qua vai xuống Leo
def c02(S):
    f = lambda w, n=1: S.f("C02", w, n)  # noqa: E731
    m = moves.freefall("belly", size=SIZE, face="joy", seed=2)
    S.person("ava", look=AVA, size=SIZE, keys=[(f(0.0), {"look": (0.1, -3.0, 6.0), **mood("joy", 0.8)}, 6), (f("one"), {"look": (0.3, -4.0, 0.6), **mood("surprise", 0.6)}, 12), (f("miles"), {"look": (0.2, -5.0, 1.0), **mood("joy", 0.9)}, 14)], **m.but("look"))
    leo_below(S)
    S.track("ava", lambda _g: Vector((0, 0, 0)))
    if S.ghost:
        return
    heaven(S, "C02", 0)
    K.dress(S, "ava", tail=True)
    K.dress(S, "leo", cheeks=0)
    K.dial(S, "ava", lambda _g: 0.60)
    K.face_light((0.9, -2.0, -0.9), (0, -0.6, 0), 9)


# ================================================================ C03: đồng hồ trên cổ tay · với tay về phía Leo
def c03(S):
    f = lambda w, n=1: S.f("C03", w, n)  # noqa: E731
    m = moves.freefall("belly", size=SIZE, seed=4, calm=0.8)
    near = ((0.13, -0.36, 1.46), (-0.95, -0.02, 0.28), (0.05, -0.90, -0.42), 0.35)
    away = ((0.40, -0.10, 1.40), (0.3, 0.1, 0.9), (0, -1, 0), 0.15)
    m = K.hand(m, "L", [(f("speeding"), 1, *near), (f("speeding") + 14, 0, *away)], 0.006)
    m = K.hand(m, "R", [(f("stop") + 8, 0, (-0.32, -0.16, 1.45), (0, -0.5, 0.8), (0, -0.8, -0.5), 0.1), (f("speeding") + 10, 1, (-0.24, -0.52, 1.46), (-0.05, -0.93, 0.36), (0.1, -0.36, -0.93), 0.05), (f(1.0), 1, (-0.24, -0.56, 1.48), (-0.05, -0.93, 0.36), (0.1, -0.36, -0.93), 0.28)], 0.007)
    eye = path([(f("stop") + 4, (0.12, -0.55, -0.34)), (f("speeding"), BELOW)])
    m = K.gaze(m, eye)
    S.person("ava", look=AVA, size=SIZE, keys=[(f(0.0), mood("focus", 0.8), 0), (f("stop"), mood("curious", 0.9), 10), (f("speeding") + 4, mood("doubt", 0.9), 12)], **m)
    leo_below(S)

    def lens(k, side, up):
        def fn(g):
            p, n, y = K.dial_at(S, "ava", g)
            return p + (n + y.cross(n).normalized() * side + y * up).normalized() * k
        return fn
    S.track("dial", lambda g: K.dial_at(S, "ava", g)[0])
    S.track("eye", lens(0.36, -0.25, -0.15))
    S.track("near", lens(0.15, 0.55, -0.45))
    S.track("palm", lambda g: S.joint("ava", "handR", g))
    S.track("leo", lambda _g: BELOW)
    if S.ghost:
        return
    heaven(S, "C03", 120)
    K.dress(S, "ava", tail=True)
    K.dress(S, "leo", cheeks=0)
    top = f("stop")
    K.dial(S, "ava", lambda g: 0.60 * (1 - math.exp(-3.4 * max(0.0, (g - f(0.0) + 14)) / (top - f(0.0) + 14))) * 1.034 + 0.003 * math.sin(g * 1.9))
    K.face_light((0.7, -1.2, -0.2), (0.1, -0.5, -0.3), 5, 0.5)


# ================================================================ C04: túi khí đập vào lòng bàn tay
def c04(S):
    f = lambda w, n=1: S.f("C04", w, n)  # noqa: E731
    fast, hard = f("twice"), f("twice", 3)
    v = path([(f(0.0) - 3, 0.017), (fast, 0.017), (f("fast"), 0.036), (f(1.0) + 5, 0.036)])   # mét khí mỗi khung (quay chậm)
    run = K.fell([(f(0.0) - 60, 0.017 * 30), (fast, 0.017 * 30), (f("fast"), 0.036 * 30), (f(1.0) + 8, 0.036 * 30)])
    rnd, hits, g = R.rng(12), [], f(0.0) - 6
    while g < f(1.0) + 6:                                                          # tốc độ gấp đôi thì mỗi nhịp có gấp đôi túi khí chạm tay
        hits.append((g, Vector((rnd.uniform(-0.035, 0.035), rnd.uniform(-0.04, 0.045), 0))))
        g += 5.2 if g < fast else 2.6
    kick = lambda g: sum((0.35 if h < fast else 0.7 if h < hard - 2 else 1.6) * math.exp(-(g - h) / 1.8) * (g >= h) for h, _p in hits)  # noqa: E731
    k = {}
    dent = lambda g: k.setdefault(g, kick(g))  # noqa: E731
    flat = ((-0.40, -0.20, 1.50), (-0.10, -0.06, 1.0), (0.05, -1.0, -0.06), 0.10)     # bàn tay nằm ngang, lòng úp xuống gió
    m = K.hand(moves.freefall("belly", size=SIZE, seed=6, calm=0.5), "R", [(f(0.0) - 3, 1, *flat), (f(1.0) + 3, 1, *flat)], 0.002)
    base = m["drive"]
    m = m.but(haR=lambda g: (1.0, [a + b for a, b in zip(moves.act.flat(base["haR"](g)[1]), (0, 0.012 * dent(g), 0), strict=True)]), curlR=lambda g: (1.0, 0.10 - 0.26 * dent(g) * (0.25 + 0.75 * ease(g, hard - 4, hard + 3))),
              hadR=lambda g: (1.0, [a + b for a, b in zip(moves.act.flat(base["hadR"](g)[1]), (0, 0.16 * dent(g), 0), strict=True)]))
    S.person("ava", look=AVA, size=SIZE, keys=[(f(0.0), {"look": (-0.4, -1.4, 1.5), **mood("curious", 0.8)}, 0), (hard, {"look": (-0.4, -1.4, 1.5), **mood("strain", 0.8)}, 8)], **m.but("look"))

    def palm(g):
        q = S.bone("ava", "handR", g)
        return q @ moves.J["haR"] + (q.to_3x3().normalized() @ Vector((0, -1, 0))) * 0.022
    S.track("palm", palm)
    S.track("ava", lambda _g: Vector((0, 0, 0)))
    if S.ghost:
        return
    heaven(S, "C04", 200)
    K.dress(S, "ava", tail=True, on=lambda g: lerp(0.7, 1.5, ease(g, fast, f("fast"))))
    rows = []
    for h, off in hits:
        out = (Vector((off.x * 1.2, off.y, 0)) + Vector((rnd.uniform(-0.02, 0.02), rnd.uniform(-0.03, 0.01), 0))).normalized()

        def fn(g, h=h, off=off, out=out):
            t, s = g - h, v(g)
            if t < 0:
                return palm(h) + off + Vector((0, 0, t * s - 0.010)), (0, 0, s), min(1.0, max(0.0, (t + 26) / 6))
            snap_ = 1.0 if h < hard - 2 else 1.7
            p = palm(h) + off + out * (0.105 * (1 - math.exp(-t * s * 14 * snap_))) + Vector((0, 0, max(0.0, t * s - 0.05) - 0.012))
            return p, out * s * math.exp(-t * s * 14) + Vector((0, 0, s * min(1, t / 5))), max(0.0, 1 - t * s / 0.42)
        rows.append(fn)
    K.parcels(S, "hit", rows, 0.0115)
    side = [[Vector((x, y, z)) + palm(f(0.0)) for z in (-0.6, -0.3, 0, 0.3, 0.6)] for x, y in ((rnd.uniform(-0.5, 0.5), rnd.uniform(-0.4, 0.5)) for _ in range(40)) if math.hypot(x, y) > 0.13]
    K.parcels(S, "drift", K.rush(side, 46, run, on=lambda g, i: 1.0 if i % 2 else ease(g, fast, f("fast"))), 0.0105)
    big = K.fell([(f(0.0) - 60, 1.3), (fast, 1.3), (f("fast"), 2.8), (f(1.0) + 8, 2.8)])
    K.parcels(S, "body", K.rush([[p + Vector((0, -0.25, 0)) for p in ln] for ln in K.around(0.40, wide=1.55, rings=3, spokes=13, lo=-2.4, hi=1.6, squash=(1.0, 1.25))], 130, big, on=lambda g, i: 1.0 if i % 2 else ease(g, fast, f("fast"))), 0.026)
    K.face_light((0.4, -1.2, -1.2), (-0.2, -0.4, 0), 8, 0.6)
    K.face_light(palm(f(0.0)) + Vector((-0.9, -0.5, -0.7)), palm(f(0.0)), 7, 0.4)      # găng đen cần sáng từ dưới mới thấy rõ các ngón


# ================================================================ C05: đệm khí dày lên bốn nấc
def c05(S):
    f = lambda w, n=1: S.f("C05", w, n)  # noqa: E731
    pops = [f("push"), f("four") + 1, f("times") - 1, f("times") + 5]
    push = lambda g: sum(math.exp(-(g - p) / 5) * math.sin(min(math.pi, (g - p) * 0.5)) * (g > p) * (0.5 if i == 0 else 1.0) for i, p in enumerate(pops))  # noqa: E731
    rise = path([(f(0.0) - 2, 0.0), *[(p, 0.05 * i) for i, p in enumerate(pops)], (pops[-1] + 6, 0.21), (f(1.0) + 3, 0.23)])
    m = moves.freefall("belly", size=SIZE, seed=5).ride(lambda g: K.Matrix.Translation((0, 0, rise(g) + 0.02 * push(g))))
    m = m.plus({"+headr": lambda g: (1.0, (-9 * push(g), 0, 0)), "+ch": lambda g: (1.0, (-4 * push(g), 0, 0))})
    S.person("ava", look=AVA, size=SIZE, keys=[(f(0.0), {"look": (0.2, -4.0, 2.4), **mood("curious", 0.8)}, 0), (f("four"), {"look": (0.4, -3.0, 3.0), **mood("surprise", 1.0)}, 5)], **m.but("look"))
    S.track("ava", lambda g: Vector((0, 0, 0)))
    if S.ghost:
        return
    heaven(S, "C05", 260)
    K.dress(S, "ava", tail=True, on=lambda g: 1.0 + 0.8 * ease(g, f("four"), f("bigger")))
    for i, p in enumerate(pops):                                                   # mỗi lớp = một lần sức đẩy; bốn lớp bằng nhau
        m_, val = K._veil(f"pad{i}", (0.24, 0.66, 1.0), 1.25, edge=1.3, core=0.10)
        prof = [(0, 0.0), (0.18, 0.004), (0.33, 0.018), (0.42, 0.040), (0.445, 0.058), (0.42, 0.072), (0.33, 0.058), (0.18, 0.044), (0, 0.040)]
        ob = Kit().lathe(prof, m_, n=72).ob(f"pad{i}")
        ob.visible_shadow = False
        S.value(val, "default_value", lambda g, p=p: ease(g, p - 1, p + 3) * (1.0 + 0.7 * math.exp(-max(0, g - p) / 4)))
        S.move(ob, lambda g, i=i, p=p: K.Matrix.Translation((0, -0.24, rise(g) - 0.235 - 0.135 * i - 0.10 * (1 - ease(g, p - 1, p + 4)))) @ K.Matrix.Diagonal((*(2 * [0.7 + 0.3 * ease(g, p - 2, p + 4) + 0.04 * push(g)]), 1.0, 1)) @ K.Matrix.Diagonal((0.95, 1.22, 1, 1)), scale=True)
    run = K.fell([(f(0.0) - 60, 1.6), (pops[1], 1.6), (pops[3], 4.6), (f(1.0) + 8, 4.6)])
    lines = [[p + Vector((0, -0.24, -0.35)) for p in ln] for ln in K.around(0.44, wide=1.5, rings=3, spokes=15, lo=-1.7, hi=1.9, squash=(1.0, 1.22))]
    K.parcels(S, "pile", K.rush(lines, 150, run, on=lambda g, i: 1.0 if i % 4 == 0 else ease(g, pops[i % 4], pops[i % 4] + 6)), 0.021)
    K.face_light((0.9, -1.7, -0.9), (0, -0.55, 0), 11)


# ================================================================ C06: hai lực bằng nhau, nằm yên như trên giường
def c06(S):
    f = lambda w, n=1: S.f("C06", w, n)  # noqa: E731
    lock = f("as")
    m = moves.freefall("belly", size=SIZE, seed=7, calm=0.55)
    rest = lambda q, x: [(f("gravity") - 4, 0, (x * 0.30, -0.10, 1.55), (-x * 0.3, 0, 0.9), (0, -1, 0), 0.2), (f("pulls") - 2, 1, (x * 0.085, -0.200, 1.490), (-x * 0.86, -0.02, 0.30), (0.05 * x, 0.45, 0.85), 0.45), (f(1.0) + 2, 1, (x * 0.085, -0.200, 1.490), (-x * 0.86, -0.02, 0.30), (0.05 * x, 0.45, 0.85), 0.45)]  # noqa: E731
    m = K.hand(K.hand(m, "R", rest("R", -1), 0.002), "L", rest("L", 1), 0.002, 4)
    S.person("ava", look=AVA, size=SIZE, keys=[(f(0.0), {"look": (0.3, -3.0, 3.0), **mood("strain", 0.6)}, 0), (lock, {"look": (0.8, -3.0, 4.6), **mood("relief", 0.9)}, 10), (f("pulls"), {"look": (1.7, -2.6, 4.0), **mood("joy", 0.75)}, 10)], **m.but("look"))
    S.track("ava", lambda _g: Vector((0, 0, 0)))
    if S.ghost:
        return
    heaven(S, "C06", 60, density=1.15)
    K.dress(S, "ava", tail=True, on=lambda g: lerp(1.3, 0.45, ease(g, lock - 6, lock + 6)))
    full = 0.92
    grow = path([(f(0.0) - 3, 0.24), (f("it"), 0.34), (f("up"), 0.66), (lock, full), (f(1.0) + 3, full)])
    glow = lambda g: 1.0 + 0.9 * math.exp(-max(0, g - lock) / 5) * (g >= lock)  # noqa: E731
    K.arrow(S, "push", lambda _g: Vector((0, -0.30, -0.17)), lambda g: grow(g) + 0.012 * math.sin(g * 2.2) * (g < lock), r=0.062, color=(0.16, 0.58, 1.0), power=1.15, on=glow)
    K.arrow(S, "weight", lambda _g: Vector((0, 0.17, -0.14)), lambda _g: full, False, r=0.062, color=(1.0, 0.34, 0.03), power=1.35, on=glow)
    run = K.fell([(f(0.0) - 60, 2.4), (f(1.0) + 8, 2.4)])
    K.ribbons(S, "lift", [[p + Vector((0, -0.24, 0)) for p in ln] for ln in K.around(0.40, wide=1.5, rings=3, spokes=13, lo=-1.5, hi=1.5, squash=(1, 1.2), keep=lambda c, s: s > -0.55)], run, w=0.0032, on=lambda g: 0.25 + 0.55 * grow(g) / full, gap=0.8)
    K.face_light((1.4, -1.6, -0.5), (0, -0.55, 0), 13)


# ================================================================ C07: Leo ngửa mặt vẫy tay · Ava bơi mà không gần thêm
def c07(S):
    f = lambda w, n=1: S.f("C07", w, n)  # noqa: E731
    high = Vector((1.1, 2.2, 13.0))
    wave = lambda q, x, ph: [0.34 * x + 0.10 * math.sin(ph) * x, -0.40, 1.50 + 0.06 * math.cos(ph)]  # noqa: E731
    pose = {**moves.STAND, "pel": (0, -0.02, 0.955), "pelr": (4, 0, 0), "sp": (8, 0, 0), "ch": (8, 0, 0), "ftR": (-0.24, -0.42, 0.50), "ftrR": (24, 12, 0), "ftL": (0.22, -0.30, 0.38), "ftrL": (30, -12, 0), "splayR": 26, "splayL": 26, "look": (0.2, -6, 2.4),
            "hadR": (-0.1, -0.86, 0.45), "hapR": (0.1, 0.45, 0.88), "hadL": (0.1, -0.86, 0.45), "hapL": (-0.1, 0.45, 0.88), "curlR": 0.08, "curlL": 0.08, "elbR": 40, "elbL": 40, "onR": 0, "onL": 0, **mood("joy", 1.0)}
    ph = lambda g: (g - f(0.0)) / 30 * math.tau * 2.1  # noqa: E731
    drv = {"haR": lambda g: (1.0, wave("R", -1, ph(g))), "haL": lambda g: (1.0, wave("L", 1, ph(g) + 0.5)), "+ftR": lambda g: (1.0, (0, 0.03 * moves.wob(g / 10, 3), 0.03 * moves.wob(g / 9, 4))), "+ftL": lambda g: (1.0, (0, 0.03 * moves.wob(g / 11, 5), 0.03 * moves.wob(g / 8, 6)))}
    S.person("leo", look=LEO, base=pose, drive=drv, root=K.laid((0, 0, 0), lambda g: -78 + 4 * moves.wob(g / 20, 2), 180, lambda g: 6 * moves.wob(g / 24, 8)))
    m = moves.freefall("belly", at=high, size=SIZE, seed=2, yaw=0, calm=1.2)
    idea = f("friend") + 6
    row = []
    for i in range(9):                                                             # bơi sải ếch: vô ích
        g = f(0.0) - 6 + i * 9
        if g > idea - 6:
            break
        row += [(g, 0.9, (0.30, -0.28, 1.72) if i % 2 == 0 else (0.52, -0.12, 1.20), (0.2, -0.3, 0.9), (0, -1, -0.2), 0.05)]
    row += [(idea, 0.7, (0.46, -0.16, 1.40), (0.7, -0.5, 0.5), (0, -1, 0), 0.1), (f(1.0) + 3, 0.7, (0.46, -0.20, 1.42), (0.7, -0.5, 0.5), (0, -1, 0), 0.1)]
    flip = lambda r: (r[0], r[1], *[(-v[0], v[1], v[2]) for v in r[2:5]], r[5])  # noqa: E731
    m = K.hand(K.hand(m, "L", row), "R", [flip(r) for r in row], seed=5)
    root = m["root"]
    aim = path([(f(0.0), Vector((0, 0, 0))), (f("a"), Vector((0.4, 0.3, 0))), (f("friend"), high + Vector((0.75, -0.55, -0.12))), (f("below"), high + Vector((-0.75, -0.5, -0.15))), (f("you"), high + Vector((0.25, -1.6, -0.5))), (f(1.0) + 2, high + Vector((0.15, -1.6, -0.6)))])
    S.person("ava", look=AVA, size=SIZE, keys=[(f(0.0), mood("focus", 1.0), 0), (f("a"), mood("doubt", 1.0), 6), (f("below") + 3, mood("curious", 1.0), 5), (f("you") + 3, mood("joy", 0.7), 7)], **K.gaze(m, aim))
    del root
    S.track("ava", lambda _g: high)
    S.track("leo", lambda _g: Vector((0, 0, 0)))
    if S.ghost:
        return
    heaven(S, "C07", 100)
    K.dress(S, "ava", tail=True)
    K.dress(S, "leo")
    K.face_light((0.7, -1.3, 1.1), (0, -0.55, 0.1), 7)
    K.face_light(high + Vector((0.9, -1.6, -0.8)), high + Vector((0, -0.55, 0)), 9)


# ================================================================ C08: tưởng tượng bao cát · đổi dáng
def bag(name="bag"):
    canvas, rope = Q.fabric("bagcloth", (0.34, 0.24, 0.13), 240), col("bagrope", (0.45, 0.36, 0.22), rough=0.9)
    prof = [(0, 0.0), (0.075, 0.004), (0.102, 0.035), (0.108, 0.10), (0.100, 0.17), (0.075, 0.215), (0.032, 0.238), (0.028, 0.250), (0.050, 0.275), (0.046, 0.285), (0, 0.262)]
    k = Kit().lathe([(r, z - 0.36) for r, z in prof], canvas, n=28).tube([(0.034 * math.cos(a), 0.034 * math.sin(a), -0.115) for a in [i * math.tau / 16 for i in range(17)]], 0.006, rope, n=6).tube([(0, 0, -0.10), (0.004, 0, 0.0)], 0.005, rope, n=6)
    k.box((0.004, 0.11, 0.13), (0.104, 0, -0.26), col("bagpatch", (0.10, 0.11, 0.12), rough=0.8), 0.002)
    return k.mesh(name)


def c08dream(S):
    f = lambda w, n=1: S.f("C08", w, n)  # noqa: E731
    sink = path([(f(0.0) - 3, 0.0), (f(0.0) + 6, -0.05), (f("help"), -1.15), (f("but") + 4, -2.9)])
    m = moves.freefall("belly", size=SIZE, seed=3, calm=1.3).ride(lambda g: K.Matrix.Translation((0, 0, sink(g))))
    S.person("ava", look=AVA, size=SIZE, keys=[(f(0.0), {"look": (0.5, -2.6, 4.0), **mood("curious", 0.8)}, 0), (f("weight"), {"look": (0.7, -1.4, 5.0), **mood("surprise", 1.0)}, 5)], **m.but("look"))
    leo_below(S)
    S.track("ava", lambda g: Vector((0, 0, sink(g))))
    if S.ghost:
        return
    heaven(S, "C08", 180)
    K.dress(S, "ava", tail=True, k=1.3)
    K.dress(S, "leo", cheeks=0)
    me = bag()
    for i, (bone, p) in enumerate((("chest", (-0.15, -0.14, 1.16)), ("chest", (0.15, -0.14, 1.16)), ("pelvis", (-0.16, -0.08, 0.92)), ("pelvis", (0.16, -0.08, 0.92)))):
        ob = Q.put(f"bag{i}", me)
        swing = lambda g, i=i: K.turn(9 * moves.wob(g / 14, i), 9 * moves.wob(g / 12, i + 4), 40 * i)  # noqa: E731
        S.move(ob, lambda g, bone=bone, p=p, swing=swing: K.Matrix.Translation(S.bone("ava", bone, g) @ Vector(p)) @ swing(g))
    K.face_light((0.8, -1.6, -0.9), (0, -0.55, -0.4), 10)




def tipping(S):
    return moves.freefall("to_headdown", f0=S.f("C08", "your") - 6, f1=S.f("C08", 1.0) + 26, size=SIZE, seed=3, calm=0.8)


def c08(S):
    f = lambda w, n=1: S.f("C08", w, n)  # noqa: E731
    m = tipping(S)
    shake = lambda g: 13 * math.sin((g - f("but")) * 0.62) * ease(g, f("but"), f("but") + 4) * (1 - ease(g, f("a") - 2, f("quicker")))  # noqa: E731
    m = m.plus({"+headr": lambda g: (1.0, (0, shake(g), 0))})
    fold_ = lambda x: [(f("trick"), 0, (x * 0.36, -0.10, 1.30), (0, 0, 1), (0, -1, 0), 0.2), (f("your"), 0.9, (x * 0.27, -0.10, 0.98), (x * 0.1, -0.1, -1), (-x, 0, 0), 0.3), (f(1.0) + 3, 1.0, (x * 0.24, 0.02, 0.84), (x * 0.08, 0, -1), (-x, 0, 0), 0.3)]  # noqa: E731
    m = K.hand(K.hand(m, "L", fold_(1)), "R", fold_(-1), seed=6)
    aim = path([(f("but"), Vector((0.5, -2.0, 0.0))), (f("a"), Vector((0.4, -2.0, -0.2))), (f("quicker") + 4, BELOW * 0.6), (f(1.0) + 3, BELOW)])
    S.person("ava", look=AVA, size=SIZE, keys=[(f("help"), mood("joy", 0.9), 0), (f("quicker"), mood("focus", 1.0), 8), (f("shape"), mood("joy", 0.5), 8)], **K.gaze(m, aim))
    leo_below(S)
    S.track("ava", lambda _g: Vector((0, 0, 0)))
    if S.ghost:
        return
    heaven(S, "C08", 230)
    K.dress(S, "ava", tail=True)
    K.dress(S, "leo", cheeks=0)
    K.dial(S, "ava", lambda _g: 0.60)
    K.face_light((0.7, -1.7, -0.6), (0, -0.55, 0), 9)


# ================================================================ C09: ngôi sao thu lại thành mũi tên
BODY = [(-1.6, 0.0), (-0.93, 0.0), (-0.86, 0.10), (-0.72, 0.135), (-0.58, 0.13), (-0.45, 0.24), (-0.25, 0.245), (0.0, 0.21), (0.35, 0.17), (0.75, 0.13), (0.93, 0.12), (1.12, 0.04), (1.4, 0.0), (2.4, 0.0)]


def c09(S):
    f = lambda w, n=1: S.f("C09", w, n)  # noqa: E731
    m = tipping(S)
    S.person("ava", look=AVA, size=SIZE, keys=[(f(0.0), {"look": (0.1, -3, 3.4), **mood("focus", 0.9)}, 0), (f("pushes"), {"look": (0.3, -3, 2.6), **mood("joy", 0.8)}, 14)], **m)
    leo_below(S, BELOW * 0.8)
    S.track("ava", lambda _g: Vector((0, 0, 0)))
    if S.ghost:
        return
    K.air(S, K.fell([(f(0.0) - 5, V), (f("down"), V), (f(1.0) + 5, 70.0)], 60))
    down, thin = f("down") + 8, lambda g: ease(g, f("head"), f("down") + 8)
    K.dress(S, "ava", tail=True, on=lambda g: lerp(1.1, 0.22, ease(g, f("head"), f("so"))))
    K.dress(S, "leo", cheeks=0)
    star = moves.freefall("belly", size=SIZE, seed=3, calm=0)
    wide = [star["root"](0) @ Vector(star.pose(0)[k]) for k in ("haR", "haL", "ftR", "ftL")] + [Vector((0, -0.72, 0)), Vector((0.3, -0.2, 0)), Vector((-0.3, -0.2, 0))]
    K.hull_ring(S, "wide", wide, -0.28, pad=0.09, on=lambda g: 0.85 * ease(g, f(0.0) - 6, f(0.0) + 3) * lerp(1, 0.30, thin(g)) * (1 - ease(g, f("smaller") + 4, f("target"))), color=(0.62, 0.86, 1.0))
    slim = [Vector((0.25, 0, 0)), Vector((-0.25, 0, 0)), Vector((0, 0.13, 0)), Vector((0, -0.15, 0)), Vector((0.2, 0.09, 0)), Vector((-0.2, 0.09, 0)), Vector((0.2, -0.1, 0)), Vector((-0.2, -0.1, 0))]
    K.hull_ring(S, "slim", [p + Vector((-0.02, 0.10, 0)) for p in slim], -0.80, pad=0.05, on=lambda g: ease(g, down - 8, down) * (1 - ease(g, f("smaller") + 4, f("target"))), w=0.005)
    run = K.fell([(f(0.0) - 60, 2.6), (f("down"), 2.6), (f(1.0) + 8, 4.2)])
    seen = f("smaller") - 1                                                        # nhìn thẳng từ dưới lên thì sợi khí chụm lại thành rối: chỉ hiện từ góc bên
    K.ribbons(S, "slip", K.sheath(BODY, lo=-1.8, hi=2.3), run, on=lambda g: 0.95 * (g >= seen), w=0.0030, gap=0.85)
    K.parcels(S, "nose", K.rush(K.sheath(BODY, (0.015, 0.05, 0.10), spokes=9, lo=-1.9, hi=0.6), 60, run, on=lambda g, _i: ease(g, f(0.0) + 10, f("down")) * (1 - ease(g, f("so"), f("pushes")))), 0.014)
    K.face_light((0.9, 1.4, -1.3), (0, 0.1, -0.7), 9)


# ================================================================ C10: lao xuống, xoè người phanh lại, nắm tay nhau
LEO_AT = Vector((0, -1.60, 0))


def docked(S, ava, leo, w, *, grip_z=-0.05):
    """Bốn bàn tay nắm nhau giữa hai người nằm sấp đối đầu. ava, leo = động tác; w = hàm(khung) 0..1."""
    mid = lambda x: Vector((x * 0.27, -0.785, grip_z))  # noqa: E731
    fs = [S.film[0] - 1, *S.film, S.film[-1] + 1]

    def hold(m, q, x, off, up, palm):
        return K.hand(m, q, [(g, w(g), (0, 0, 1), (-x * 0.10, -0.05, 1), palm, 0.15 + 0.38 * w(g)) for g in fs], 0.0, world=lambda g: mid(x) + Vector((0, off, up)))
    for q, x in (("R", -1), ("L", 1)):
        ava = hold(ava, q, x, 0.060, 0.026, (0, -1, 0))
    for q, x in (("R", 1), ("L", -1)):                                             # Leo quay mặt lại nên tay phải của anh ở bên trái cô
        leo = K.hand(leo, q, [(g, w(g), (0, 0, 1), (0.0, -0.05, 1), (0, 1, 0), 0.15 + 0.38 * w(g)) for g in fs], 0.0, world=lambda g, x=x: mid(x) + Vector((0, -0.060, -0.026)))
    return ava, leo


def c10(S):
    f = lambda w, n=1: S.f("C10", w, n)  # noqa: E731
    a, b = f(0.0), f(1.0)
    z = path([(a - 3, 15.8), (a, 15.2), (f("up"), 8.8), (f("to") + 2, 2.9), (f("much"), 1.60), (f("much") + 7, 0.72), (f("one") - 1, 0.36), (f("eighty") + 1, 0.07), (b + 3, 0.01)])   # xoè người là chậm dần: 7 m/s → 1 m/s trước khi chạm tay
    y = path([(a - 3, 1.1), (f("up"), 0.9), (f("one"), 0.10), (f("eighty"), 0.0), (b + 3, 0.0)])
    pos = lambda g: Vector((0.0, y(g), z(g)))  # noqa: E731
    ava = moves.freefall("to_belly", f0=f("to") + 1, f1=f("as", 2), size=SIZE, seed=2, calm=0.6).ride(lambda g: K.Matrix.Translation(pos(g)))
    leo = moves.freefall("belly", at=LEO_AT, yaw=180, seed=9, calm=0.6)
    ava, leo = docked(S, ava, leo, lambda g: ease(g, f("as", 2) - 2, f("eighty")))
    S.person("ava", look=AVA, size=SIZE, keys=[(a, {"look": (0.1, -3, 3.4), **mood("focus", 1.0)}, 0), (f("much"), mood("strain", 0.8), 6), (f("one"), mood("joy", 1.0), 7)], **K.gaze(ava, lambda g: Vector((0, -1.1, 0.0)) if g > f("much") else ava["root"](g) @ Vector((0.1, -3, 3.4))))
    S.person("leo", look=LEO, keys=[(a, mood("curious", 0.8), 0), (f("much"), mood("surprise", 0.8), 6), (f("one"), mood("joy", 1.0), 7)], **K.gaze(leo, lambda g: pos(g) + Vector((0, -0.55, 0))))
    S.track("ava", pos)
    S.track("leo", lambda _g: LEO_AT)
    S.track("half", lambda g: (pos(g) + LEO_AT + Vector((0, 0.4, 0))) / 2)
    if S.ghost:
        return
    K.air(S, K.fell([(a - 5, V), (b + 5, V)], 160))
    K.dress(S, "ava", tail=True, on=lambda g: lerp(0.4, 1.6, ease(g, f("to"), f("much"))))
    K.dress(S, "leo")
    K.dial(S, "ava", lambda _g: 0.86)
    prof = [(q, r * 1.02) for q, r in BODY]
    run = K.fell([(a - 60, 6.0), (b + 8, 6.0)])
    rb = K.ribbons(S, "slip", K.sheath(prof, lo=-1.8, hi=2.6), run, on=lambda g: 0.8 * (1 - ease(g, f("to"), f("much"))), w=0.004)
    S.move(rb, pos)
    K.face_light((1.5, -1.0, -1.0), (0, -0.9, 0), 14, 0.9)


STAGES = {"c02": c02, "c03": c03, "c04": c04, "c05": c05, "c06": c06, "c07": c07, "c08dream": c08dream, "c08": c08, "c09": c09, "c10": c10}
