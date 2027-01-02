"""Cánh cửa trong tai của phim `ears`: màng nhĩ phồng rồi về phẳng (C08, C09), lõm sâu (C11), khe ống bật mở, bị hút chặt, hé ra khi nuốt (C08, C09, C11, C13)."""
import math

import beats
import body_kit as BK
import ears_join as J
import ears_kit as E
import ears_tube as T
import numpy as np
import props as Q
from ears_inside import DARK, _cap, backdrop, chamber, glow, rake
from mathutils import Matrix, Vector

# ================================================================ C08, C09: khí đẩy ra, cửa bật mở, màng nhĩ về phẳng
def bulge(S):
    """Nhìn từ ống tai: màng nhĩ phồng dần về phía ống kính."""
    f0, little = S.f("C08", 0), S.f("C08", "room")
    S.track("drum", lambda _g: Vector((0.0, -0.06, 0.0)))
    if S.ghost:
        return
    b = lambda g: -0.62 - 0.38 * _cap(g, f0, little) + 0.02 * math.sin(g * 0.5) * _cap(g, little - 10, little)  # noqa: E731
    BK.dark(S, DARK, exposure=0.75)
    rake()
    E.canal(1.0, J.HER_SKIN, hairs=0)
    E.drum(S, b)
    E.bones(S, b)
    glow(S, (0.2, 0.60, -0.30), (0, 0, 0), 0.8, (1.0, 0.50, 0.32), 0.4)


SEE = 0.34                                                                         # chỗ máy đứng trong ống ở C08, C09


def push(S):
    f8, out = S.f("C08", "pushes"), S.f("C08", 1.0)
    f9, snap, end = S.f("C09", 0), S.f("C09", "snapping"), S.f("C09", 1.0)
    at = lambda g: 0.03 + (SEE - 0.03) * _cap(g, f8 - 2, out) + 0.13 * _cap(g, f9, snap)  # noqa: E731
    S.track("eye", lambda g: T.point(at(g)))
    S.track("ahead", lambda g: T.point(min(1.3, at(g) + 0.40)))
    if S.ghost:
        return
    go = lambda g: 0.10 + 0.58 * _cap(g, f8, out + 6)  # noqa: E731
    pop = lambda g: 0.0 if g < snap else min(1.0, ((g - snap) / 2.5) ** 1.3) * (1 + 0.28 * beats.ring(g - snap - 2.5, 3.2, 4.5))  # noqa: E731
    strain = lambda g: _cap(g, f9, snap)  # noqa: E731

    def wide(s, g):
        front = go(g) + 0.05 * strain(g)
        flutter = 0.05 * np.sin(14 * s - 0.9 * g) * np.exp(-((s - front) / 0.10) ** 2) * (1 - pop(g))
        o = (0.52 + 0.20 * strain(g)) * (1 - BK.sm(s, front - 0.14, front + 0.05)) + flutter + 0.05 * strain(g) * np.exp(-((s - front - 0.08) / 0.07) ** 2)
        return np.maximum(0.0, o + (1.05 - o) * min(1.35, pop(g)) * (1 if pop(g) > 0 else 0))
    BK.dark(S, DARK, exposure=0.55)
    backdrop()
    T.tube(S, wide, shake=lambda g: 0.004 * math.sin(g * 1.3) * (0.3 + strain(g)) * (1 - min(1, pop(g))))
    T.threads(S, wide, [(s, v, 1.5 * r) for s, v, r in zip((0.74, 0.78, 0.82, 0.86, 0.90, 0.76, 0.95, 0.84), (0.4, -0.3, 0.6, 0.05, -0.55, 0.15, 0.3, -0.1), (0.014, 0.018, 0.010, 0.013, 0.012, 0.008, 0.012, 0.007), strict=True)], snap=0.45)
    T.spray(S, snap + 1, 0.80, 110, rate=1 / 60)
    glow(S, tuple(T.point(1.0) + Vector(T.axes(1.0)[0]) * 0.35), tuple(T.point(1.0) + Vector(T.axes(1.0)[0]) * 2.0), 1.3, (1.0, 0.74, 0.58), 0.5)
    T.mist(S, lambda g: go(g) - 0.02 + 0.06 * math.sin(g * 0.10) + 2.2 * max(0.0, (g - snap) / 30), span=0.62, wide=wide, seed=3, eye=at)
    t, _s, up = T.axes(1.0)
    lit = glow(S, tuple(T.point(1.0) + Vector(t) * 0.9 + Vector(up) * 0.25), tuple(T.point(0.7)), 2.2, (1.0, 0.55, 0.40), 0.8)      # mở ra là sáng từ họng ùa vào
    S.value(lit.data, "energy", lambda g: 0.04 + 0.26 * min(1.0, pop(g)))
    _ = end


def flat(S):
    """Cùng góc với `bulge`: màng nhĩ giật về phẳng đúng chữ "open", rung vài nhịp."""
    opens = S.f("C09", "open")
    S.track("drum", lambda _g: Vector((0.0, -0.02, 0.0)))
    if S.ghost:
        return
    b = lambda g: -1.0 * (1 - beats.stroke(opens, up=3, hold=900, wind=0.0, hard=0.8)(g)) + 0.26 * beats.ring(g - opens, 4.0, 5.0)  # noqa: E731
    BK.dark(S, DARK, exposure=0.75)
    rake()
    E.canal(1.0, J.HER_SKIN, hairs=0)
    E.drum(S, b)
    E.bones(S, b)
    glow(S, (0.2, 0.60, -0.30), (0, 0, 0), 0.8, (1.0, 0.62, 0.42), 0.4)
    J.cloud(S, "C09", "out")


# ================================================================ C11: lõm dần, cửa bị ép chặt
def dent(S):
    f0, back, door = S.f("C11", 0), S.f("C11", "back"), S.f("C11", "and")
    S.track("drum", lambda _g: Vector((0.0, 0.16, 0.0)))
    if S.ghost:
        return
    b = lambda g: 0.50 + 0.25 * _cap(g, f0, back) + 0.27 * beats.stroke(back + 4, up=12, hold=900, wind=0.0)(g) + 0.012 * E.breathe(g)  # noqa: E731
    BK.dark(S, DARK, exposure=0.75)
    rake()
    E.canal(1.0, J.HER_SKIN, hairs=0)
    E.drum(S, b)
    E.bones(S, b)
    glow(S, (0.1, 0.62, -0.35), (0, 0.1, 0), 0.4, (0.80, 0.45, 0.42), 0.4)
    _ = door


def palate(S, lift, mat):
    """Vòm miệng mềm và lưỡi gà ở dưới khung: nuốt thì nhấc lên."""
    t, side, up = (Vector(q) for q in T.axes(1.0))
    c = T.point(1.0)
    k = Q.Kit()
    rows = []
    for i, q in enumerate(np.linspace(-1, 1, 40)):
        ring = []
        for a in np.linspace(0, math.tau, 40, endpoint=False):
            drop = 0.42 * math.exp(-((q + 0.05) / 0.16) ** 2) * max(0.0, -math.sin(a)) ** 2
            ring.append((1.9 * q, 0.62 * math.cos(a) * (1 - 0.3 * q * q), 0.26 * math.sin(a) * (1 - 0.2 * q * q) - drop + 0.22 * q * q + 0.02 * math.sin(9 * q + i)))
        rows.append(ring)
    k.grid(rows, mat, wrap=True)
    ob = k.ob(Q.tagged("soft_palate"))
    base = Matrix((side, t, up)).transposed().to_4x4()
    S.move(ob, lambda g: Matrix.Translation(c + t * (0.95 - 0.10 * lift(g)) + up * (-1.02 + 0.40 * lift(g))) @ base @ Matrix.Rotation(-0.55 * lift(g), 4, "X"))
    return ob


def pharynx(S, wide, lift, *, purse=None, shake=None):
    """Họng mũi nhìn vào miệng ống: gờ vòi hình móng ngựa, khe ở giữa."""
    BK.dark(S, DARK, exposure=0.95)
    m = E.tissue("throat_mucosa", (0.40, 0.075, 0.070), (0.84, 0.34, 0.28), amount=0.9, scale=2.8, wet=1.0, rough=0.20, bump=0.45, sss=0.10, fine=1.9)
    T.tube(S, wide, purse=purse, shake=shake, mat=m)
    palate(S, lift, m)
    T.plug()
    t, side, up = (Vector(q) for q in T.axes(1.0))
    c = T.point(1.0)
    glow(S, tuple(c + t * 1.3 + up * 1.1 - side * 1.0), tuple(c), 3.2, (1.0, 0.86, 0.74), 0.6).visible_glossy = True
    glow(S, tuple(c + t * 1.5 - up * 0.6 + side * 1.4), tuple(c), 1.0, (0.62, 0.74, 1.0), 0.8)


def _stand(S, name="slot"):
    t, side, up = (Vector(q) for q in T.axes(1.0))
    c = T.point(1.0)
    S.track(name, lambda _g: c + t * 0.12)
    S.track("eye", lambda _g: c + t * 1.9 + side * 0.25 + up * 0.10)


def stuck(S):
    """Từ họng nhìn vào: mép cửa bị hút tụt, run lên mà không hé."""
    a, wont, op, own = S.f("C11", "and"), S.f("C11", "wont"), S.f("C11", "open"), S.f("C11", "itself")
    _stand(S)
    if S.ghost:
        return
    tug = lambda g: max(beats.stroke(f, up=8, hold=5, down=10, wind=0.0)(g) for f in (wont, op + 2, own))  # noqa: E731
    pharynx(S, lambda s, g: np.zeros_like(s) + 0.05 * tug(g) * np.exp(-((s - 0.94) / 0.05) ** 2) * 0, lambda g: 0.04 * E.breathe(g), purse=lambda g: 0.35 + 0.25 * _cap(g, a, wont) + 0.40 * tug(g), shake=lambda g: 0.006 * tug(g) * math.sin(g * 1.9))
    J.flesh_sheet(S, "C11", "out")


# ================================================================ C13: nuốt, cửa hé ra, khí lùa lên
def throat(S):
    f0, swallow, opens = S.f("C13", 0), S.f("C13", "swallow"), S.f("C13", "opens")
    _stand(S)
    if S.ghost:
        return
    lift = lambda g: beats.stroke(opens - 1, up=max(8, int(opens - swallow + 3)), hold=16, down=22, wind=0.05)(g)  # noqa: E731
    gape = lambda g: max(0.0, beats.stroke(opens + 2, up=5, hold=24, down=18, wind=0.0, hard=0.7)(g)) * (1 + 0.16 * beats.ring(g - opens - 2, 3.0, 5.0))  # noqa: E731
    wide = lambda s, g: 1.15 * gape(g) * (0.75 + 0.25 * s)  # noqa: E731
    pharynx(S, wide, lift, purse=lambda g: 0.45 * (1 - _cap(g, opens - 6, opens + 2)))
    T.threads(S, wide, [(0.95, 0.4, 0.016), (0.97, -0.35, 0.018), (0.93, 0.0, 0.010), (0.98, 0.62, 0.010)], snap=0.6)
    T.mist(S, lambda g: 2.05 - 1.9 * max(0.0, (g - opens) / 30), span=0.9, n=1100, wide=lambda s, g: np.maximum(0.5, wide(s, g)), seed=5, power=1.6)
    J.milk(S, "C13", "in")
    _ = f0


def rise(S):
    """Trong khoang tai: khí tới, màng nhĩ đang lõm bung thẳng, xương búa bật theo."""
    f, end = S.f("C13", "moment"), S.f("C13", 1.0)
    S.track("ossicles", lambda _g: Vector((0.02, 0.24, 0.12)))
    if S.ghost:
        return
    b = lambda g: 1.0 - 1.0 * beats.stroke(f, up=7, hold=900, wind=0.03, hard=0.7)(g) + 0.10 * beats.ring(g - f, 3.4, 6.0)  # noqa: E731
    chamber(S, b)
    J.flesh_sheet(S, "C13", "out")
    _ = end


STAGES = {"bulge": bulge, "push": push, "flat": flat, "dent": dent, "stuck": stuck, "throat": throat, "rise": rise}
