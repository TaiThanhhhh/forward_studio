"""Cú tiếp nước của anh nhảy tháp (phim `belly`): bóng mờ lao đầu, thân phẳng ép cả bể nước tràn ra, rồi ngồi dậy giữa bể gần cạn. C16–C19."""
import math

import belly_body as B
import belly_fair as F
import belly_water as W
import moves
import numpy as np
import places_kit as P
import rig as R
from mathutils import Matrix, Vector
from moves import mood
from moves_core import _pose, trunk

WATER, RIM, RAD, V0 = F.WATER, F.RIM, F.RAD, F.V0
DEEP = 0.195                                                                       # quãng dừng: bụng cách đáy hơn một gang tay
ACC = V0 ** 2 / (2 * DEEP)
STOP = V0 / ACC


def ghostly(who, color=(0.05, 0.27, 0.95), power=1.1):
    """Biến cả người thành bóng mờ: cảnh "nếu như"."""
    import bpy  # noqa: PLC0415
    m = R.ghost(f"{who}_ghost", color, power, 0.75)
    for ob in bpy.data.objects:
        if ob.name.startswith(f"{who}:"):
            for q in ob.material_slots:
                q.material = m
            ob.visible_shadow = False


# ================================================================ C16: nếu lao đầu
def c16(S):
    f = lambda w, n=1: S.f("C16", w, n)  # noqa: E731
    tip = B.path([(f(0.0) - 3, 1.55), (f("in"), 0.92), (f("hit"), 0.24), (f("bottom") + 2, 0.055), (f(1.0) + 3, 0.05)])
    pose = B.spear()
    root = B.hung(lambda g: Vector((0, 0.05, tip(g) + 1.27)), 176)
    S.person("ace", look=B.ACE, **moves.Move(pose, {}, root))
    S.track("tip", lambda g: Vector((0, 0.05, tip(g))))
    if S.ghost:
        return
    F.fair(S, n=120, inner=6.4, gap=lambda x, y: x > 1.5, mown=F.FRONT)
    enter = f("hit") - 6
    F.pool(S, cut=0.42, h=lambda X, Y, g: WATER + W.ring(np.hypot(X, Y - 0.05), max(0, (g - enter) / 60), speed=1.3, size=0.030, wave=0.22), res=0.025)
    ghostly("ace")
    P.soft((3.6, -1.6, 2.2), (0, 0, 0.8), 40, (1.0, 0.94, 0.86), 2.2)


# ================================================================ C17: nằm phẳng, cả bể nước là một cái phanh
def under(t):
    """Cao độ bụng của anh ấy sau t giây chạm nước."""
    if t <= 0:
        return WATER - V0 * t
    if t < STOP:
        return WATER - V0 * t + ACC / 2 * t * t
    return WATER - DEEP + 0.045 * (1 - math.exp(-(t - STOP) / 0.10))


def c17(S):
    f = lambda w, n=1: S.f("C17", w, n)  # noqa: E731
    hit = f("he")
    t = W.slow([(f(0.0), -0.050), (hit, 0.0), (f("water"), 0.012), (f("one"), 0.030), (f("brake"), 0.085), (f(1.0), 0.21)])
    pose = B.flat(knee=0.06, arch=2)
    give = lambda g: B.st((t(g) - 0.004) / 0.03)  # noqa: E731                      # tay chân oằn lên khi thân bị hãm
    root = B.hung(lambda g: Vector((0, 0.06, under(t(g)) + 0.118)), 90)
    m = moves.Move(pose, {}, root).plus({"+ftR": lambda g: (give(g), (0, 0.10, 0.02)), "+ftL": lambda g: (give(g), (0, 0.13, 0.02)), "+haR": lambda g: (give(g), (0, 0.07, -0.02)), "+haL": lambda g: (give(g), (0, 0.06, -0.02))})
    S.person("ace", look=B.ACE, **m)
    S.track("ace", lambda g: Vector((0, 0.06, under(t(g)) + 0.1)))
    if S.ghost:
        return
    F.fair(S, n=110, inner=6.4, gap=lambda x, y: x > 1.2, mown=F.FRONT)
    far, rim, out = B.outline(S, "ace", hit, z=WATER + 0.01)
    dist = {}

    def h(X, Y, g):
        k = X.shape + (float(X.ravel()[0]),)
        d = dist.setdefault(k, far(X, Y))
        s = t(g)
        if s <= 0:
            return WATER + 0 * X
        r = np.hypot(X, Y)
        reach = 0.05 + 4.2 * s                                                     # sóng dồn chạy ra thành bể
        heap = 0.17 * W.s1(s, 0, 0.03) * np.exp(-((d - reach * 0.55) / (0.10 + 1.0 * s)) ** 2)
        edge = 0.13 * W.s1(s, 0.03, 0.10) * W.s1(r, 0.8, RAD)
        rough = 0.018 * W.s1(s, 0.01, 0.06) * (np.sin(17 * X + 40 * s) * np.sin(14 * Y - 30 * s) + 0.6 * np.sin(31 * X - 9 * Y + 60 * s))
        top = WATER + heap + edge + rough
        low = min(WATER, under(s) - 0.006)
        return top + (low - top) * W.s1(-d, -0.035, 0.03)
    F.pool(S, cut=0.42, h=h, res=0.022, clock=lambda g: t(g) * 6)
    spray, drops = W.spray_mat(), W.drop_mat()
    keep = rim[:, 0] < 0.40
    _ob, at, _f = W.crown(S, "jet", rim, out, t, spray, speed=7.5, rise=0.50, life=0.045, ages=26, ragged=0.42, z0=WATER - 0.05)
    W.shower(S, "jet_drops", at, rim, out, t, drops, 2600, life=0.045, r=(0.004, 0.016), spread=0.30)
    a = np.linspace(math.acos(0.42 / RAD), math.tau - math.acos(0.42 / RAD), 190)
    ring_, way = np.stack([RAD * 0.985 * np.cos(a), RAD * 0.985 * np.sin(a), 0 * a + RIM + 0.05], 1), np.stack([np.cos(a), np.sin(a), 0 * a], 1)
    spill = lambda g: t(g) - 0.050  # noqa: E731
    _ob, at2, _f = W.crown(S, "spill", ring_, way, spill, spray, speed=4.6, rise=0.42, life=0.30, ages=22, ragged=0.5, seed=8, wrap=False, z0=0.0, thin=1.0)
    W.shower(S, "spill_drops", at2, ring_, way, spill, drops, 1800, life=0.20, r=(0.004, 0.018), seed=9, spread=0.3)
    del keep
    P.soft((3.6, -1.6, 2.2), (0, 0, 0.5), 40, (1.0, 0.94, 0.86), 2.2)


# ================================================================ sau cú rơi
def crawl(name):
    """Ba dáng giữa bể cạn: chống tay · quỳ thẳng · quỳ, tay phải ôm gáy."""
    feet = {"R": (-0.13, 0.0, 0, 0), "L": (0.13, 0.0, 0, 0)}
    if name == "four":
        s = _pose((0, 0.26, 0.50), (70, 0, 0), (8, 0, 0), (10, 0, 0), feet=feet, sole=0.0, look=(0, -1.4, -0.6), splay=(8, 8))
        fy = 0.68
    else:
        s = _pose((0, 0.06, 0.475), (10, 0, 0), (12, 0, 0), (12, 0, 0), feet=feet, sole=0.0, look=(0, -1.2, 0.1), splay=(14, 14))
        fy = 0.36
    for q, x in (("R", -1), ("L", 1)):
        s |= {f"ft{q}": (x * 0.13, fy, 0.190), f"ftr{q}": (84, 0, 0), f"mtp{q}": 20.0, f"kpl{q}": (x * 0.12, -0.55, -1.0)}                 # gối tì đáy bể, hướng xuống trước
        if name == "four":
            s |= {f"ha{q}": (x * 0.21, -0.27, 0.10), f"had{q}": (x * 0.15, -0.95, -0.25), f"hap{q}": (0, -0.25, -0.95), f"pol{q}": Vector((x * 0.7, 0.8, 0.2)), f"curl{q}": 0.05, f"on{q}": 0.0}
        else:
            s |= {f"ha{q}": (x * 0.17, -0.13, 0.44), f"had{q}": (-x * 0.25, -0.85, -0.35), f"hap{q}": (0, 0.2, -0.98), f"pol{q}": Vector((x * 0.9, 0.5, -0.4)), f"curl{q}": 0.3, f"on{q}": 0.0}
    if name == "nape":
        c = trunk(s)[2]
        r = c.to_3x3()
        s |= {"haR": c @ Vector((-0.125, 0.035, 1.395)), "hadR": r @ Vector((0.86, 0.10, 0.42)), "hapR": r @ Vector((0.10, -0.98, 0.0)), "polR": Vector((-0.9, -0.55, 0.55)), "curlR": 0.42}
    return s


def shallow(S, sec, wave=1.0, level=0.17):
    """Bể gần cạn, nước còn sóng sánh."""
    def h(X, Y, g):
        s = sec(g)
        k = 0.035 * wave * math.exp(-max(0, s) / 1.6)
        return level + 0.10 * math.exp(-max(0, s) / 0.35) + k * (np.sin(3.1 * X + 5.2 * s) * np.cos(2.3 * Y - 4.1 * s) + 0.6 * np.sin(6.3 * Y + 7.0 * s + X)) + 0.007 * np.sin(19 * X - 9 * s) * np.sin(17 * Y + 8 * s)
    return F.pool(S, h=h, res=0.03, clock=lambda g: sec(g) * 1.2)


def soaked(S):
    """Đất quanh bể ướt loáng, vũng nước."""
    m = P._m
    del m
    wet = R.solid(P.Q.tagged("wet_grass"), (0.030, 0.050, 0.014), rough=0.12, coat=0.6, noise=0.5, scale=22)
    k, rnd = P.Kit(), R.rng(3)
    for i in range(26):
        a, r = i * 2.4, RAD + 0.25 + rnd.uniform(0, 1.3)
        w = rnd.uniform(0.16, 0.42)
        pts = [(r * math.cos(a) + w * (1 + 0.25 * math.sin(3 * b + i)) * math.cos(b), r * math.sin(a) + w * 0.7 * (1 + 0.2 * math.sin(4 * b)) * math.sin(b), 0.012 + 0.0005 * i) for b in np.linspace(0, math.tau, 26)[:-1]]
        k.add(pts, [tuple(range(25))], wet, False)
    k.ob("puddles")


def c18(S):
    f = lambda w, n=1: S.f("C18", w, n)  # noqa: E731
    a, b = f(0.0), f(1.0)
    sec = W.slow([(a, 0.30), (b, 2.1)])
    low = {**crawl("four"), "pel": (0, 0.22, 0.27), "pelr": (84, 0, 0), "sp": (3, 0, 0), "ch": (0, 0, 0), "look": (0, -1.4, -0.3), "ftR": (-0.13, 1.03, 0.19), "ftL": (0.13, 1.01, 0.19)}
    up = B.path([(a - 3, 0.0), (f("slap"), 0.05), (f("hurts") + 4, 1.0), (f("is"), 1.12), (f("him") + 6, 2.0), (b + 3, 2.0)])
    one, two = B.merge(low, crawl("four"), lambda g: min(1.0, up(g))), B.merge(crawl("four"), crawl("kneel"), lambda g: max(0.0, up(g) - 1))
    drv = {k: (lambda g, k=k: one[k](g) if up(g) < 1 else two[k](g)) for k in one}
    m = moves.Move(crawl("kneel"), drv).plus({"+ch": lambda g: (1.0, (2.5 * math.sin(g / 30 * 7.5), 0, 0)), "+headr": lambda g: (1.0, (3 * math.sin(g / 30 * 7.5 + 1), 0, 0))})
    S.person("ace", look=B.ACE, **m)
    S.track("ace", lambda g: Vector((0, 0.05, 0.35 + 0.20 * min(2.0, up(g)))))
    if S.ghost:
        return
    F.fair(S, cheer=int(f("saves")) - 14, n=150, tower=False)
    shallow(S, sec)
    soaked(S)
    spray, drops = W.spray_mat(white=0.45), W.drop_mat()
    a_ = np.arange(220) / 220 * math.tau
    ring_, way = np.stack([RAD * 1.0 * np.cos(a_), RAD * 1.0 * np.sin(a_), 0 * a_ + RIM + 0.03], 1), np.stack([np.cos(a_), np.sin(a_), 0 * a_], 1)
    _o, at, _f = W.crown(S, "fall", ring_, way, lambda g: sec(g) - 0.05, spray, speed=1.5, rise=0.30, life=0.9, ages=26, ragged=0.55, seed=12, thin=1.3, z0=0.0)
    W.shower(S, "rain", at, ring_, way, lambda g: sec(g) + 0.10, drops, 1500, life=1.1, r=(0.003, 0.012), spread=0.5, seed=4)
    P.soft((-2.0, 2.4, 2.4), (0, 0, 0.7), 34, (1.0, 0.92, 0.82), 1.8)


def c19(S):
    f = lambda w, n=1: S.f("C19", w, n)  # noqa: E731
    a = f(0.0)
    w = lambda g: B.ease(g, f("isn't") - 4, f("free") + 8)  # noqa: E731
    breath = lambda g: math.sin(g / 30 * 6.4)  # noqa: E731
    m = moves.Move(crawl("nape"), B.merge(crawl("kneel"), crawl("nape"), w, 3)).plus({"+ch": lambda g: (1.0, (2.2 * breath(g), 0, 0)), "+sp": lambda g: (1.0, (1.4 * breath(g), 0, 0)), "+headr": lambda g: (1.0, (5 * B.ease(g, f("eight"), f("concussions") + 8) + 1.6 * breath(g - 4), 0, 0))})
    S.person("ace", look=B.ACE, **m)
    at = Vector((-1.95, -0.62, 0))                                                 # người y tế quỳ sát thành bể, tay đặt lên vai anh
    base = moves.KNEEL
    yaw = 68.0
    med = moves.Move(base, {}, B.stay(moves.place(at, yaw, 0.94)))
    reach = lambda g: S.joint("ace", "chest", g) + Vector((-0.17, 0.0, 0.16))  # noqa: E731
    med = med.but("L", **moves.hand_on(reach, "L", had=(0.2, -0.95, 0.1), hap=(0, 0.1, -1), root=med["root"], body=med.pose, curl=0.25))
    med = med.plus(moves.idle("curious", 4, arms=False, shift=False, look=False))
    eyes = lambda g: S.joint("ace", "head", g)  # noqa: E731
    med = med.but("look", look=lambda g: (1.0, med["root"](g).inverted() @ eyes(g)))
    S.person("medic", look=B.MEDIC, keys=[(a, mood("focus", 0.7), 0), (f("eight"), mood("doubt", 0.9), 10)], **med)
    if S.ghost:
        return
    F.fair(S, n=110, tower=False)
    P.imported("medical_box", 0.50, (-1.74, -1.16, 0.04), -0.65, lay=(-90, 0))
    shallow(S, lambda g: 2.2 + (g - a) / 30, 0.7)
    soaked(S)
    P.soft((1.6, 1.8, 2.0), (-0.3, 0, 0.8), 26, (1.0, 0.92, 0.82), 1.4)


STAGES = {"ghost": c16, "brake": c17, "rise": c18, "after": c19}
_ = Matrix
