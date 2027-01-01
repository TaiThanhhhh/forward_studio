"""Phim `twitch`: phòng ngủ rơi thành giếng không đáy (C01, C09, C10, C15). Gốc toạ độ = giữa mặt nệm; sàn nhà ở z = −0.50."""
import math

import blanket
import bpy
import moves
import numpy as np
import places_home as PH
import places_in as PI
import places_kit as P
import props as Q
import rig as R
import twitch_kit as T
from mathutils import Matrix, Vector
from moves import mood
from moves_life import seat_pose
from places_kit import plaster
from props import col, fabric, Kit

X0, X1, Y0, Y1, STEP = -2.15, 2.15, -2.35, 1.35, 3.0                               # lòng giếng = đúng căn phòng; mỗi tầng cao STEP
FLOOR = -0.50
HIP, PIL = (0.02, -0.29, 0.0), (0.02, 0.53, 0.0)
MAT = (0.0, 0.0, 0.0, 1.60, 2.00)


# ================================================================ giếng phòng ngủ
def _storey(i):
    """Một tầng giếng: tường dán giấy, len gỗ, cửa sổ đêm, tranh, đèn tường, cửa ra vào. i đổi cách bày."""
    k = Kit()
    walls = [plaster("void_deep", (0.215, 0.150, 0.120)), plaster("void_cream", (0.50, 0.455, 0.40)), plaster("void_teal", (0.085, 0.150, 0.165)), plaster("void_cream", (0.50, 0.455, 0.40))]
    skirt, wood, blk = col("void_skirt", (0.58, 0.555, 0.51), rough=0.5), PI.oak("oak_white", (0.38, 0.27, 0.165), (0.56, 0.43, 0.285), "Z", 0.5), col("frame_black", (0.022, 0.023, 0.025), rough=0.4)
    night, warm = col("void_night", (0.055, 0.105, 0.23), glow=1.5), col("void_bulb", (1.0, 0.66, 0.34), glow=9.0)
    shade = col("void_shade", (0.95, 0.62, 0.36), glow=1.1)
    sides = (((X0 + X1) / 2, Y1, X1 - X0, 0.0), (X1, (Y0 + Y1) / 2, Y1 - Y0, -math.pi / 2), ((X0 + X1) / 2, Y0, X1 - X0, math.pi), (X0, (Y0 + Y1) / 2, Y1 - Y0, math.pi / 2))
    for j, (x, y, w, a) in enumerate(sides):                                       # mặt tường nhìn vào −y cục bộ
        mx = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(a, 4, "Z")
        k.box((w + 0.2, 0.10, STEP), (0, 0.05, STEP / 2), walls[(j + i) % 4 if i else j], mx=mx)
        k.box((w, 0.030, 0.14), (0, -0.015, 0.07), skirt, 0.004, mx=mx).box((w, 0.045, 0.07), (0, -0.022, STEP - 0.035), skirt, 0.006, mx=mx)
        what = (i * 3 + j) % 5
        if what in (0, 3):                                                         # cửa sổ đêm có đố, rèm vải hai bên
            c = (-0.35, 0.40)[what == 3]
            k.box((1.10, 0.012, 1.40), (c, -0.004, 1.55), night, mx=mx)
            for q in (-0.56, 0.0, 0.56):
                k.box((0.050, 0.05, 1.50), (c + q, -0.02, 1.55), skirt, 0.004, mx=mx)
            for q in (0.83, 1.55, 2.27):
                k.box((1.17, 0.05, 0.05), (c, -0.02, q), skirt, 0.004, mx=mx)
            lin = fabric("void_drape", (0.46, 0.40, 0.33), 240)
            PI.curtain(k, c - 0.85, c - 0.50, 0.55, 2.42, lin, mx, 5, -0.07)
            PI.curtain(k, c + 0.50, c + 0.85, 0.55, 2.42, lin, mx, 5, -0.07)
            k.tube([(c - 0.95, -0.08, 2.44), (c + 0.95, -0.08, 2.44)], 0.012, blk, n=8, mx=mx)
        elif what == 1:                                                            # cửa ra vào
            k.box((0.86, 0.04, 2.05), (0.5, -0.012, 1.03), wood, 0.004, mx=mx).box((0.98, 0.030, 0.07), (0.5, -0.016, 2.10), skirt, 0.004, mx=mx)
            for q in (0.03, 0.97):
                k.box((0.07, 0.030, 2.12), (q, -0.016, 1.06), skirt, 0.004, mx=mx)
            k.tube([(0.16, -0.03, 1.02), (0.16, -0.075, 1.02), (0.28, -0.075, 1.02)], 0.010, blk, n=8, mx=mx)
        for q in ((-1.15, 1.35) if what in (1, 4) else (1.45,) if what == 0 else ()):  # đèn tường
            k.tube([(q, -0.01, 1.55), (q, -0.10, 1.55), (q, -0.10, 1.62)], 0.008, blk, n=8, mx=mx).ball((q, -0.10, 1.66), 0.030, warm, 14, mx=mx)
            k.lathe([(0.055, 0), (0.090, -0.13)], shade, (q, -0.10, 1.76), n=24, mx=mx)
    return k.ob(f"storey{i}").data


def shaft(S, down, *, below=15, above=1):
    """Giếng cao tít; down(khung) = quãng đã rơi (m)."""
    root = Q.empty(Q.tagged("shaft"))
    kinds = []
    for i in range(5):
        me = _storey(i)
        kinds.append(me)
        for ob in [q for q in bpy.data.objects if q.data == me]:
            bpy.data.objects.remove(ob)
    for n in range(-below, above + 1):
        i = 0 if n == 0 else 1 + (n * 7) % 4
        Q.put(f"storey_{n}", kinds[i], root, (0, 0, FLOOR + n * STEP))
        if n and n % 2 and (i * 3 + 3) % 5 not in (0, 3, 1):
            fr = P.imported("hanging_picture_frame_01", 0.62, (X0 + 0.03, -0.9 + 0.3 * (n % 3), FLOOR + n * STEP + 1.2), math.pi / 2)
            fr.parent = root
        if n and n % 3 == 0:
            ck = P.imported("wall_clock", 0.34, (0.9, Y1 - 0.04, FLOOR + n * STEP + 1.6))
            ck.parent = root
    P.plane("shaft_end", X0 - 1, X1 + 1, Y0 - 1, Y1 + 1, col("shaft_dark", (0.0, 0.0, 0.0)), FLOOR - below * STEP).parent = root
    S.move(root, lambda g: Vector((0, 0, down(g))))
    return root


def floor(S, gone, *, spin=1.0, keep=None):
    """Sàn gỗ vỡ thành từng mảng rồi rơi trước. gone(khung) = giây từ lúc sàn bắt đầu sụp (âm: còn nguyên). keep(x, y) → mảng còn lại."""
    m = P.grain("void_floor", (0.30, 0.20, 0.12), (0.46, 0.335, 0.21), scale=3.2, axis=(0.7, 14, 14), bump=0.12, dist=0.0015, rough=0.42, coat=0.15)
    rnd = np.random.RandomState(4)
    nx, ny = 5, 13
    w, d = (X1 - X0) / nx, (Y1 - Y0) / ny
    for i in range(nx):
        for j in range(ny):
            c = Vector((X0 + (i + 0.5 + 0.5 * (j % 2) - 0.25) * w, Y0 + (j + 0.5) * d, FLOOR - 0.02))
            if keep and not keep(c.x, c.y):
                continue
            ob = Kit().box((w - 0.004, d - 0.004, 0.04), (0, 0, 0), m, 0.004).ob(f"board_{i}_{j}")
            t0, ax, sp, vx = 0.02 + 0.16 * rnd.rand() + 0.05 * math.hypot(c.x, c.y), Vector(rnd.normal(size=3)).normalized(), rnd.uniform(1.0, 3.2) * spin, Vector((*(rnd.normal(0, 0.25, 2)), 0))

            def at(g, c=c, t0=t0, ax=ax, sp=sp, vx=vx):
                t = max(0.0, gone(g) - t0)
                return Matrix.Translation(c + vx * t + Vector((0, 0, -4.2 * t * t))) @ Matrix.Rotation(sp * t, 4, ax)
            S.move(ob, at)


def bed(S, fn=None):
    """Giường: khung vải, tấm đầu giường, nệm bọc ga, hai cái gối; fn(khung) → Matrix của cả giường."""
    k, cloth = Kit(), PH.linen("bed_frame", (0.30, 0.29, 0.265))
    k.box((1.66, 2.08, 0.24), (0, 0.02, -0.30), cloth, 0.05).box((1.72, 0.12, 1.05), (0, 1.02, 0.12), cloth, 0.05)
    for i in range(5):
        k.box((0.33, 0.05, 0.62), (-0.67 + 0.335 * i, 0.95, 0.28), cloth, 0.024)
    PH.mattress(k, 0, 0, 0, 1.60, 2.00, PH.linen("sheet", (0.62, 0.605, 0.57)))
    for x in (-0.74, 0.74):
        for y in (-0.92, 0.92):
            k.lathe([(0.022, FLOOR), (0.026, -0.42)], col("frame_black", (0.022, 0.023, 0.025), rough=0.4), (x, y, 0), n=14)
    obs = [k.ob("bed"), T.pillow("pillow_a", PIL, 0.05), T.pillow("pillow_b", (-0.56, 0.64, 0), 0.25, dent=0.0, size=(0.60, 0.42, 0.17))]
    if fn:
        root = Q.empty(Q.tagged("bedroot"))
        for ob in obs:
            ob.parent = root
        S.move(root, fn)
    return obs


def tumble(S, name, ob, at, t, *, v=(0, 0, 0), g_=4.2, ax=(1, 0.3, 0.2), sp=1.6, z0=0.0, yaw=0.0):
    """Một món đồ bị hất lên rồi rơi theo, xoay chậm."""
    a = Vector(ax).normalized()

    def fn(g):
        s = max(0.0, t(g) - z0)
        return Matrix.Translation(Vector(at) + Vector(v) * s + Vector((0, 0, -g_ * s * s))) @ Matrix.Rotation(sp * s, 4, a) @ Matrix.Rotation(yaw, 4, "Z")
    ob.name = name
    S.move(ob, fn)


def lights(night=1.0):
    P.soft((1.5, 0.9, 1.5), (0, 0, 0), 26 * night, (1.0, 0.72, 0.46), 0.9)
    P.soft((-1.7, -1.6, 2.0), (0, -0.2, 0), 34 * night, (0.48, 0.64, 1.0), 1.5)
    P.soft((0.0, 0.0, -5.5), (0, 0, 0), 42 * night, (0.42, 0.56, 1.0), 2.4)


def falling_pose(k=1.0):
    """Rơi ngửa: lưng võng, tay chân bị gió hất lên trên, ngón tay xoè."""
    s = T.supine("side")
    s |= {"ftR": (-0.24, -0.46 * k, 0.24), "ftrR": (12, 8, 0), "ftL": (0.20, -0.30 * k, 0.13), "ftrL": (24, -8, 0), "sp": (-7 * k, 0, 0), "ch": (-8 * k, 0, 2), "look": (0.35, -2.4, 0.9)}
    from moves_core import _hang  # noqa: PLC0415
    s = _hang(s, R={"flex": 58 * k, "abd": 46, "elbow": 24, "inward": 10, "pro": 40, "wrist": -14}, L={"flex": 46 * k, "abd": 58, "elbow": 32, "inward": 16, "pro": 30, "wrist": -18})
    return {**s, "curlR": 0.10, "curlL": 0.14}


def flutter(k):
    """Tay chân bị luồng gió giật; k(khung) 0..1."""
    n = lambda i, g, hz=1.0: moves.wob(g / 30 * hz, 3.0 + i)  # noqa: E731
    d = {f"+ha{q}": (lambda g, i=i: (k(g), (0.05 * n(i, g, 2.4), 0.05 * n(i + 2, g, 2.8), 0.05 * n(i + 4, g, 2.1)))) for i, q in enumerate("RL")}
    d |= {f"+ft{q}": (lambda g, i=i: (k(g), (0.03 * n(i + 6, g, 1.9), 0.07 * n(i + 8, g, 2.2), 0.04 * n(i + 9, g, 1.7)))) for i, q in enumerate("RL")}
    return {**d, "+headr": lambda g: (k(g), (5 * n(11, g, 2.2), 6 * n(12, g, 1.8), 3 * n(13, g, 2.0)))}


def _drop(S, a, b, t0, *, slow=1.0, faces=(), side="up", more=None):
    """Cảnh rơi dùng chung cho C01, C10: a, b = khung đầu, cuối; t0 = khung bắt đầu sụp; slow < 1 = quay chậm."""
    t = lambda g: (g - t0) / 30 * slow  # noqa: E731
    s = lambda g: max(0.0, t(g))  # noqa: E731
    fall = lambda g: 5.5 * s(g) ** 2 if s(g) < 0.9 else 5.5 * 0.81 + 9.9 * (s(g) - 0.9)  # noqa: E731    # tường vút lên
    w = lambda g: T.st((s(g) - 0.05) / 0.55)  # noqa: E731
    base, fly = T.supine(side), falling_pose()
    tip = lambda g: -90 + 13 * T.st(s(g) / 1.4)  # noqa: E731
    root = T.lying(lambda g: Vector(HIP) + Vector((0, 0, 0.10 * T.st(s(g) / 0.6) + 0.04 * math.sin(s(g) * 3))), lambda g: 9 * T.st((s(g) - 0.2) / 1.5), lambda g: 7 * math.sin(1.7 * s(g)), tip)
    m = moves.Move(base, T.B.merge(base, fly, w), root).plus(T.breath(0.8), flutter(w), more or {})
    S.person("noa", look=T.NOA, keys=list(faces), **m)
    S.track("mid", lambda g: S.joint("noa", "chest", g))
    if S.ghost:
        return
    P.begin(S, far=200.0, exposure=0.25)
    S.sky((0.010, 0.014, 0.026), 1.0)
    shaft(S, fall)
    floor(S, lambda g: t(g))
    down = lambda g: -4.0 * max(0.0, s(g) - 0.04) ** 2  # noqa: E731
    bed(S, lambda g: Matrix.Translation((0.10 * s(g), -0.05 * s(g), down(g))) @ Matrix.Rotation(0.16 * s(g) ** 1.4, 4, (0.4, 1, 0.3)))
    tumble(S, "night_stand", P.imported("ClassicNightstand_01", 0.56), (1.22, 0.78, FLOOR), s, v=(-0.10, 0, 0.5), z0=0.10, sp=0.9, ax=(0.3, 1, 0.1), g_=3.0)
    tumble(S, "lamp", P.imported("Lantern_01", 0.27), (1.24, 0.80, FLOOR + 0.56), s, v=(-0.35, -0.10, 1.4), z0=0.06, sp=2.6, ax=(1, 0.5, 0), g_=2.6)
    tumble(S, "clock", P.imported("wall_clock", 0.30, lay=(-90, 0)), (-1.35, -0.55, FLOOR + 0.02), s, v=(0.15, -0.1, 1.9), z0=0.12, sp=2.2, ax=(0.2, 1, 0.4), g_=2.4)
    tumble(S, "plant", P.imported("potted_plant_04", 0.55), (-1.70, 0.90, FLOOR), s, v=(0.05, 0, 1.0), z0=0.16, sp=1.3, ax=(1, 0.2, 0.3), g_=2.9)
    x, y = T.duvet()
    blanket.cover(S, "noa", a - 3, b + 4, x, bed=MAT, at=(0, -0.68), size=(2.05, 1.76), under=y, drop=0.45, gust=(-14, -42), lift=lambda g: 1.0 if t(g) < 0 else 1.0 - 1.32 * T.st(s(g) / 0.25) * slow)
    lights()


# ================================================================ C01: gần ngủ thì hẫng một cái
def c01(S):
    f = lambda w, n=1: S.f("C01", w, n)  # noqa: E731
    t0 = f("but") - 1
    _drop(S, f(0.0), f(1.0), t0, faces=[(-30, mood("relief", 0.0, shut=1.2, jaw=0.05), 0), (t0 + 7, mood("panic", 1.0), 5)])


# ================================================================ C09: ngồi mép giường nhìn xuống vực
def c09(S):
    """Sàn biến mất: người ngồi mép giường, chân thõng, cúi nhìn giếng phòng ngủ sâu hút dưới chân."""
    f = lambda w, n=1: S.f("C09", w, n)  # noqa: E731
    a, g1 = f(0.0), f("guess")
    base = seat_pose(0.50, 0.0, look=(0.1, -1.5, 0.3), hands="hang")
    base |= {"ftR": (-0.12, -0.36, 0.055), "ftrR": (26, 4, 0), "ftL": (0.13, -0.40, 0.075), "ftrL": (20, -4, 0)}
    low = {**base, "sp": (15, 0, 0), "ch": (13, 0, 0), "pelr": (4, 0, 0), "look": (0.05, -0.75, -2.6)}
    m = moves.Move(base, T.B.merge(base, low, lambda g: T.ease(g, a + 4, g1 + 10)), T.B.stay(Matrix.Translation((0.60, -0.15, FLOOR + 0.045)) @ Matrix.Rotation(math.pi / 2, 4, "Z")))
    r = m["root"]
    m = m.plus({"+ftR": lambda g: (1.0, (0, 0.035 * math.sin(g * 0.075), 0.008 * math.sin(g * 0.075))), "+ftL": lambda g: (1.0, (0, 0.030 * math.sin(g * 0.066 + 1.7), 0.0))})
    for q, y in (("R", -0.42), ("L", 0.16)):                                       # hai tay bấu mép nệm
        m = m.but(q, **moves.hand_on(lambda _g, y=y: Vector((0.77, y, 0.045)), q, had=(0, -0.80, -0.60), hap=(0, 0.45, -0.89), root=r, curl=0.75, down=(-0.5 if q == "R" else 0.5, 0.7, -0.3), body=m.pose))
    S.person("noa", look=T.NOA, keys=[(a - 20, mood("doubt", 0.6), 0), (g1, mood("fear", 0.55), 8), (f("stranger"), mood("awe", 0.7), 8)], **m)
    S.track("face", lambda g: S.joint("noa", "head", g))
    if S.ghost:
        return
    P.begin(S, far=200.0, exposure=0.30)
    S.sky((0.010, 0.014, 0.026), 1.0)
    shaft(S, lambda _g: 0.0)
    floor(S, lambda _g: -1.0, keep=lambda x, y: x < -0.75 or (y > 0.95 and x < 1.7) or (x > 1.75 and y < -1.6))
    bed(S)
    x, y = T.duvet()
    blanket.cover(S, "noa", a - 3, f(1.0) + 4, x, bed=MAT, at=(-0.62, -0.42), size=(1.25, 1.60), under=y, drop=0.30, name="aside")
    lights()
    P.soft((1.7, -1.9, 1.3), (0.6, -0.1, 0.4), 20, (0.55, 0.70, 1.0), 1.0)


# ================================================================ C10: cơ lỏng ra, não tưởng đang rơi
def c10(S):
    f = lambda w, n=1: S.f("C10", w, n)  # noqa: E731
    t0, go = f("think") + 3, f("loose")
    more = {"+headr": lambda g: (1.0, (0, 3 - 9 * T.st((g - go + 4) / 9), 0))}   # cổ mềm ra, đầu ngoẹo sang bên
    _drop(S, f(0.0), f(1.0), t0, slow=0.50, faces=[(f(0.0) - 30, mood("relief", 0.0, shut=1.2, jaw=0.05), 0), (t0 + 16, mood("panic", 0.85), 9)], more=more)


# ================================================================ C15: vẫn trên giường, tay nắm chặt chăn
def c15(S):
    f = lambda w, n=1: S.f("C15", w, n)  # noqa: E731
    a, hit, c, b = f(0.0), f("made"), f("catch"), f(1.0)
    m = moves.Move(T.supine("up"), {}, T.lying(HIP)).plus(T.breath(0.8), T.kick(hit - 4, 0.45, "L"))
    grab = lambda g: T.st((g - hit + 3) / 4) * (1 - T.st((g - c - 16) / 14))  # noqa: E731
    m = m.but(curlL=lambda g: (grab(g), 1.0), curlR=lambda g: (grab(g), 0.95))
    sleep = mood("relief", 0.0, shut=1.2, jaw=0.05)
    S.person("noa", look=T.NOA, keys=[(a - 30, sleep, 0), (hit - 2, mood("surprise", 0.55), 4), (hit + 12, mood("relief", 0.8), 10), (c + 8, mood("joy", 0.30, shut=1.2), 10), (b - 14, sleep, 10)], **m)
    S.track("fist", lambda g: S.joint("noa", "wristL", g))
    if S.ghost:
        return
    P.begin(S, far=200.0, exposure=0.25)
    S.sky((0.010, 0.014, 0.026), 1.0)
    shaft(S, lambda _g: 0.0, below=2)
    floor(S, lambda _g: -1.0)
    bed(S)
    P.imported("ClassicNightstand_01", 0.56, (1.22, 0.78, FLOOR))
    P.imported("Lantern_01", 0.27, (1.24, 0.80, FLOOR + 0.56))
    P.imported("wall_clock", 0.30, (-1.35, -0.55, FLOOR + 0.02), lay=(-90, 0))
    P.imported("potted_plant_04", 0.55, (-1.70, 0.90, FLOOR))
    x, y = T.duvet()
    blanket.cover(S, "noa", a - 3, b + 4, x, bed=MAT, at=(0, -0.68), size=(2.05, 1.76), under=y, drop=0.45)
    lights()


STAGES = {"void": c01, "edge": c09, "slowfall": c10, "catch": c15}
_ = (np, R, Vector)
