"""Dưới mặt nước của phim `belly`: người nhảy cầu chui vào nước gọn, khoang khí khép sau bàn chân, bóng người nằm sấp phủ kín, nước lõm rồi dội lại. C05–C07, C09, C21.

Mặt nước z = 0, đáy z = −3,6. Người nhảy đi dọc +x và xuống; máy ở phía −y nhìn vào."""
import math

import belly_body as B
import belly_pool as BP
import belly_water as W
import bpy
import moves
import numpy as np
import places_kit as P
import rig as R
from mathutils import Matrix, Vector
from moves import mood
from props import Kit

LONG = 2.30                                                                        # từ đầu ngón tay tới đầu ngón chân
TIP = 1.19                                                                         # hông tới đầu ngón tay khi duỗi người
STATION = [(0, 0.030), (0.08, 0.052), (0.22, 0.058), (0.45, 0.078), (0.60, 0.115), (0.78, 0.130), (0.92, 0.205), (1.05, 0.200), (1.30, 0.175), (1.50, 0.172), (1.75, 0.130), (2.00, 0.085), (2.25, 0.050), (LONG, 0.040)]


def sea(S, *, floor=-3.6, wall=8.5, sun=(-150, 58), glow=0.0):
    """Khối nước bể bơi: đáy và tường lát gạch, vạch làn, trời nắng phía trên. Gọi `finish` sau cùng."""
    P.begin(S, far=200.0, exposure=0.10 + glow)
    P.dome(S, sun=sun, nishita=0.12, air=(0.70, 0.82, 0.92), sunny=(1.7, 1.6, 1.4), clouds=0.25)
    P.sunlight(sun, 5.0, (0.93, 1.0, 0.95), 0.6)
    BP.basin(S, -floor, (-9, 9), (-7, wall), 1.5)


def finish(S, who=(), **kw):
    for n in who:
        for m in bpy.data.materials:
            if m.name.startswith(f"{n}:") and m.use_nodes and not any(q in m.name for q in ("eye", "iris", "sclera", "lash", "brow", "tooth", "gum")):
                W.caustic(S, m, 0.55, 4.5)
    W.murk(S, **kw)


def shell(S, name="lid", hole=None, ripple=0.35, size=14.0):
    """Mặt nước nhìn từ dưới; hole = (x0, x1, y0, y1) chừa cho mặt nước động."""
    mat = W.surface(S, "lid", (0.90, 0.99, 1.0), ripple=ripple, scale=2.4)
    k = Kit()
    if hole is None:
        k.grid([[(x, y, 0.0) for x in (-size, size)] for y in (-size, size)], mat)
    else:
        x0, x1, y0, y1 = hole
        for a, b, c, d in ((-size, x0, -size, size), (x1, size, -size, size), (x0, x1, -size, y0), (x0, x1, y1, size)):
            k.grid([[(x, y, 0.0) for x in (a, b)] for y in (c, d)], mat)
    W.calm_water(k.ob(name))
    return mat


# ================================================================ cú vào nước gọn
def entry(S, who, look, reach, *, steep=62.0, yaw=90.0, at=(0, 0, 0), keys=(), size=1.0):
    """Người chui nước: reach(khung) = quãng đầu ngón tay đã đi dưới nước, dọc hướng lao. Trả về (hướng lao, hàm điểm trên trục)."""
    a, y = math.radians(steep), math.radians(yaw)
    way = Vector((math.sin(y) * math.cos(a), -math.cos(y) * math.cos(a), -math.sin(a)))
    at = Vector(at)
    root = B.hung(lambda g: at + way * (reach(g) - TIP * size), 90 + steep, yaw)
    m = moves.Move(B.spear(), {}, root)
    sway = lambda g: B.ease(reach(g), 1.4, 2.6)  # noqa: E731                      # vào hết nước thì chân bắt đầu quẫy nhẹ
    m = m.plus({"+ftR": lambda g: (sway(g), (0, 0.06 * math.sin(g / 30 * 5), 0)), "+ftL": lambda g: (sway(g), (0, -0.06 * math.sin(g / 30 * 5), 0))})
    S.person(who, look=look, size=size, keys=keys, **m)
    S.track("tip", lambda g: at + way * reach(g))
    S.track("entry", lambda _g: at)
    return way, (lambda d: at + way * d)


def cavity(S, way, at, reach, *, name="cavity", ages=70, seg=56, size=1.0):
    """Khoang khí hẹp mở theo thân người rồi thắt lại sau bàn chân; miệng khoang nối liền mặt nước."""
    xs, ys = np.array([q[0] for q in STATION]) * size, np.array([q[1] for q in STATION]) * size
    widest = np.maximum.accumulate(ys)
    ln = LONG * size

    def rad(s):
        body = np.interp(s, xs, ys)
        wake = np.interp(s, xs, widest)
        open_ = np.maximum(body * 1.05 + 0.014, wake * 0.98 + 0.020 * W.s1(s, 0.1, 0.8))
        shut = np.exp(-np.maximum(s - ln, 0) / 0.42) * (1 - W.s1(s, ln + 0.15, ln + 1.15))
        tip = W.s1(s, 0.0, 0.05)
        return np.where(s < ln, open_ * tip, (0.205 * size * 0.98 + 0.02) * shut)
    side = Vector((way.x, way.y, 0)).normalized()
    a = np.arange(seg) / seg * W.TAU
    lean = 1 / max(0.3, abs(way.z))
    ring_ = np.outer(np.cos(a) * lean, (side.x, side.y, 0)) + np.outer(np.sin(a), (-side.y, side.x, 0))
    u = np.linspace(0, 1, ages) ** 1.15
    c0, w = np.array(at(0)), np.array(way)
    lump = 1 + 0.035 * np.sin(5 * a[None] + 9 * u[:, None]) + 0.02 * np.sin(11 * a[None] - 17 * u[:, None])

    def tube(g):
        d = max(1e-3, reach(g))
        z = u * d
        r = np.maximum(rad(d - z), 1e-4)[:, None] * lump
        r[0] = r[0] / lump[0]
        return ((c0 + z[:, None] * w)[:, None] + r[..., None] * ring_[None]).reshape(-1, 3)
    faces = W.grid_faces(ages, seg, True)
    W.calm_water(W.morph(S, name, tube, faces, W.air_wall()))
    lid = W.surface(S, "lid_near", (0.90, 0.99, 1.0), ripple=0.35, scale=2.4)
    q = np.linspace(0, 1, 46)[:, None] ** 1.5
    big = 1.6

    def plate(g):                                                                  # mặt nước quanh miệng khoang: vành trong bám đúng miệng
        d = reach(g)
        r0 = float(np.maximum(rad(np.array([max(1e-3, d)])), 1e-3)[0]) if d > 0 else 1e-3
        t = max(0.0, d) / 2.2
        r = r0 + (big - r0) * q
        flat = big * np.stack([np.cos(a), np.sin(a)], 1)
        inner = r0 * ring_[:, :2]
        k = ((r - r0) / (big - r0))
        xy = inner[None] * (1 - k[..., None]) + flat[None] * k[..., None]
        zz = W.ring(np.hypot(xy[..., 0], xy[..., 1]), t, speed=0.8, size=0.028, wave=0.26, front=0.12, fade=1.8) * W.s1(k, 0.0, 0.12) * (1 - W.s1(k, 0.8, 1.0))
        return np.concatenate([xy + c0[:2], zz[..., None]], -1).reshape(-1, 3)
    W.calm_water(W.morph(S, "lid_near", plate, W.grid_faces(46, seg, True), lid))
    n = 160                                                                        # nối vành tròn với mặt nước lớn
    b = np.arange(n) / n * W.TAU
    out = 14 / np.maximum(np.abs(np.cos(b)), np.abs(np.sin(b)))
    Kit_ = Kit().grid([[(c0[0] + rr * math.cos(q_), c0[1] + rr * math.sin(q_), 0.0) for q_, rr in zip(b, row, strict=True)] for row in (np.full(n, big * 0.999), out)], lid, wrap=True)
    W.calm_water(Kit_.ob("lid_far"))


def trail(S, at, reach, frames, *, n=700, size=1.0, sec=1 / 30):
    """Dải bọt mảnh ở lại dọc đường đi: sinh khi khoang khí thắt lại phía sau bàn chân."""
    fs = np.arange(int(frames[0]), int(frames[1]) + 1)
    ds = np.array([reach(g) for g in fs])
    ln = LONG * size

    def seeds(u):
        d = 0.05 + u * 2.9
        g = float(np.interp(d + ln + 0.30, ds, fs, right=1e6))
        return at(d), g * sec
    W.fizz(S, "trail", seeds, lambda g: g * sec, W.bubble_mat(), n=n, r=(0.003, 0.017), rise=0.10, spread=0.10, swirl=0.02, life=6.0)

    def early(u):                                                                  # bọt nhỏ trào ở mép khoang ngay lúc người đang vào
        d = 0.05 + u * 1.6
        g = float(np.interp(d + 0.5 + 1.2 * u, ds, fs, right=1e6))
        return at(d) + Vector((0, -0.13, 0.0)), g * sec
    W.fizz(S, "early", early, lambda g: g * sec, W.bubble_mat("early"), n=int(n * 0.4), r=(0.002, 0.009), rise=0.07, spread=0.11, swirl=0.02, seed=9, life=6.0)


def clean(S):
    """C05 + C06 liền mạch: đầu ngón tay, cánh tay, đầu, thân, rồi khoang khí khép lại."""
    f = S.f
    reach = B.path([(f("C05", 0.0) - 3, -0.16), (f("C05", "time"), -0.05), (f("C05", "fingertips"), 0.02), (f("C05", "then"), 0.24), (f("C05", "arms"), 0.40), (f("C05", "head"), 0.74), (f("C05", 1.0), 1.00), (f("C06", "opens"), 1.45), (f("C06", "little"), 1.95), (f("C06", "time"), 2.75), (f("C06", 1.0) + 4, 3.55)])
    way, at = entry(S, "diver", B.DIVER, reach, keys=[(S.film[0], mood("calm"), 0)], size=0.94)
    S.track("body", lambda g: at(reach(g) - 0.9))
    if S.ghost:
        return
    sea(S)
    cavity(S, way, at, reach, size=0.94)
    trail(S, at, reach, (f("C05", 0.0) - 3, f("C06", 1.0) + 4), size=0.94)
    W.rays(S, 10, 4.0, 3.6)
    P.soft((0.6, -2.6, -1.0), (0.4, 0, -0.5), 30, (0.80, 0.97, 1.0), 1.6)
    finish(S, ("diver",))


def c21(S):
    """Max vào nước gọn rồi lướt qua ống kính."""
    f = lambda w, n=1: S.f("C21", w, n)  # noqa: E731
    reach = B.path([(f(0.0) - 3, -0.10), (f("first"), 0.45), (f("let"), 1.35), (f("open"), 2.35), (f("you"), 3.30), (f(1.0) + 4, 4.30)])
    way, at = entry(S, "max", B.MAX, reach, steep=40.0, yaw=38.0, at=(-1.2, 2.2, 0), keys=[(S.film[0], mood("joy", 0.4), 0)])
    S.track("body", lambda g: at(reach(g) - 0.8))
    if S.ghost:
        return
    sea(S)
    cavity(S, way, at, reach)
    trail(S, at, reach, (f(0.0) - 3, f(1.0) + 4))
    W.rays(S, 10, 4.0, 3.6)
    P.soft((1.6, -1.6, -0.8), (0, 1.2, -1.0), 34, (0.80, 0.97, 1.0), 1.6)
    finish(S, ("max",))


# ================================================================ C07: bóng người phủ kín
def c07(S):
    f = lambda w, n=1: S.f("C07", w, n)  # noqa: E731
    z = B.path([(f(0.0) - 3, 1.45), (f("belly"), 1.20), (f("asks"), 0.86), (f("all"), 0.52), (f("once"), 0.22), (f(1.0) + 3, 0.125)])
    root = B.hung(lambda g: Vector((0, 0.10, z(g) + 0.05)), 88)
    m = moves.Move(B.splat(1.1), {}, root).plus(B.buffet(0.5))
    S.person("max", look=B.MAX, keys=[(S.film[0], mood("fear", 1.0), 0)], **m)
    S.track("max", lambda g: Vector((0, 0.10, z(g))))
    if S.ghost:
        return
    sea(S, glow=0.1)
    shell(S, ripple=0.22)
    W.rays(S, 8, 2.6, 3.0, y=(-1.5, 2.5))
    P.soft((0.5, -0.8, -0.35), (0, 0, 0.5), 10, (0.85, 0.97, 1.0), 1.0)
    finish(S, depth=9.0)


# ================================================================ C09: nước lõm xuống theo thân người
def dent(S):
    f = lambda w, n=1: S.f("C09", w, n)  # noqa: E731
    hit = f("can't") + 4
    t = W.slow([(f(0.0), -0.018), (hit, 0.0), (f("aside"), 0.022), (f("so") + 4, 0.085)])
    v0, stop, deep = 4.4, 0.075, 0.19
    under = lambda s: -v0 * s if s <= 0 else -deep * math.sin(min(1.0, s / stop) * math.pi / 2)  # noqa: E731
    root = B.hung(lambda g: Vector((0, 0.10, under(t(g)) + 0.118)), 88)
    give = lambda g: B.st(t(g) / 0.05)  # noqa: E731
    m = moves.Move(B.splat(1.1), {}, root).plus({"+haR": lambda g: (give(g), (0, 0.08, 0.02)), "+haL": lambda g: (give(g), (0, 0.08, 0.02)), "+ftR": lambda g: (give(g), (0, 0.10, 0.04))})
    S.person("max", look=B.MAX, keys=[(S.film[0], mood("fear", 1.0), 0)], **m)
    S.track("max", lambda g: Vector((0, 0.10, under(t(g)))))
    if S.ghost:
        return
    sea(S)
    near = (-1.9, 1.9, -1.9, 2.1)
    lid = shell(S, hole=near)
    far, rim, out = B.outline(S, "max", hit, z=0.0)
    memo = {}

    def h(X, Y, g):
        d = memo.setdefault(X.shape, far(X, Y))
        s = t(g)
        if s <= 0:
            return 0 * X
        low = under(s) - 0.012 - 0.012 * np.sin(23 * X + 3) * np.sin(19 * Y) * W.s1(s, 0, 0.03)
        heap = 0.05 * np.exp(-((d - 0.10 - 1.2 * s) / 0.10) ** 2) * W.s1(s, 0, 0.04)
        return heap + (low - heap) * W.s1(-d, -0.055, 0.035)
    W.pond(S, "lid_near", np.linspace(near[0], near[1], 150), np.linspace(near[2], near[3], 158), h, lid)
    rnd = np.random.RandomState(4)
    n = 1500
    i = rnd.randint(0, len(rim), n)
    p0 = rim[i] + rnd.normal(0, 0.035, (n, 3)) * (1, 1, 0)
    way, size, born = out[i] * rnd.uniform(0.2, 1.6, (n, 1)), rnd.uniform(0, 1, n) ** 2.6 * 0.015 + 0.0022, rnd.uniform(0.002, 0.05, n)
    down = rnd.uniform(0.3, 1.7, n)

    def fizz(g):                                                                   # khí bị kẹt trào thành chùm bọt quanh mép người
        s = np.maximum(t(g) - born, 0)
        p = p0 + way * (0.9 * s)[:, None]
        p[:, 2] = under(max(0.0, t(g))) * 0.75 - down * s * 1.9 * np.exp(-s * 6) - 0.012
        return p, size * W.s1(s, 0, 0.006)
    W.beads(S, "caught", fizz, W.bubble_mat(), sub=3)
    W.rays(S, 9, 3.0, 3.2)
    P.soft((0.9, -1.4, -0.9), (0, 0.1, -0.1), 26, (0.82, 0.97, 1.0), 1.4)
    finish(S, ("max",))


STAGES = {"clean": clean, "cleanmax": c21, "shade": c07, "dent": dent}
_ = (Matrix, R)
