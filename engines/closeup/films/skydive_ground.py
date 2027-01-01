"""Sân khấu C01 (cửa máy bay), C17–C20 (hạ cánh, hai người bạn, đường quê) của phim nhảy dù (D-057)."""
import math

import moves
import numpy as np
import places
import props as Q
import skydive_kit as K
from mathutils import Matrix, Vector
from moves import mood
from props import Kit, col
from skydive_kit import AVA, LEO, SIZE, ease, lerp, path
from skydive_space import SHOULDER, bulky, canopy, hang, pendulum

RIDER = {"build": "woman", "skin": "#cf9a74", "hair": "#2c170e", "hairdo": "bun", "top": "jacket:#e0a020", "bottom": "jeans:#2c3a4e", "shoes": "runners:#eceae4:#12858c", "hat": "bike:#12858c", "gloves": "#22262b"}
FEET = {"ftR": (-0.27, 0.40, 0.52), "ftrR": (78, 14, 0), "ftL": (0.27, 0.40, 0.52), "ftrL": (78, -14, 0)}


# ================================================================ C01: cửa máy bay
def crouched(S, name, f0, keys=(), out=None):
    """Ngồi xổm ở mép cửa, hai tay giữ thành; out = khung ngả ra ngoài (None = ở lại)."""
    grip_ = {"haR": (-0.560, -0.165, 0.665), "hadR": (0.35, -0.75, 0.55), "hapR": (-0.80, -0.20, 0.1), "curlR": 0.85, "elbR": 50, "haL": (0.560, -0.165, 0.665), "hadL": (-0.35, -0.75, 0.55), "hapL": (0.80, -0.20, 0.1), "curlL": 0.85, "elbL": 50}
    base = bulky({**moves.CROUCH, **grip_, "look": (0.5, -2.6, -0.8), **mood("fear", 0.45)})
    toe, seat = Vector((0, 0.0, 0.0)), Matrix.Translation((0, 0.185, 0)) @ Matrix.Scale(SIZE, 4)

    def root(g):
        if out is None or g <= out - 2:
            return seat
        t = (g - out + 2) / 30
        a = min(t / 0.42, 1.0)
        go = max(0.0, t - 0.34)
        m = Matrix.Translation(toe) @ K.turn(x=62 * a * a * (1.5 - 0.5 * a) + 22 * min(1.0, go * 1.2)) @ Matrix.Translation(-toe) @ seat
        return Matrix.Translation((3.6 * go * go, -1.25 * t * min(1, t / 0.3) * 1.15, -4.4 * go * go - 0.25 * t * t)) @ m
    S.person(name, look=AVA, size=1.0, base=base, keys=keys, root=root)
    return root


def c01(S):
    f = lambda w, n=1: S.f("C01", w, n)  # noqa: E731
    go = f("fall")
    fly = {"haR": (-0.62, -0.12, 1.36), "haL": (0.62, -0.12, 1.36), "hadR": (-0.6, -0.2, 0.7), "hadL": (0.6, -0.2, 0.7), "hapR": (0, -1, 0), "hapL": (0, -1, 0), "curlR": 0.1, "curlL": 0.1}
    keys = [(f("fast"), {"look": (0.9, -2.0, -1.6)}, 8), (f("a"), {"look": (0.2, -2.4, 0.4), "ch": (-3, 0, 0), "sp": (4, 0, 0), **mood("fear", 0.3, jaw=0.35)}, 12), (f("skydiver") + 4, {"look": (0.15, -2.2, 0.1), "ch": (12, 0, 0), **mood("focus", 1.0)}, 12),
            (go - 1, {"pel": (0, 0.0, 0.80), "pelr": (16, 0, 0)}, 8), (go + 5, {**fly, "pel": (0, -0.02, 0.955), "pelr": (-8, 0, 0), "sp": (-9, 0, 0), "ch": (-8, 0, 0), "look": (0.1, -2.6, 3.4), **mood("joy", 0.9, jaw=0.6)}, 12), (go + 9, {**FEET}, 14)]
    root = crouched(S, "ava", f(0.0), keys, go)
    S.track("ava", lambda g: root(g) @ Vector((0, 0, 0.9)))
    S.track("leo", lambda g: Vector((9.0 + 0.30 * (g - f(0.0)), -7.5, -30 - 0.9 * (g - f(0.0)))))
    if S.ghost:
        return
    places.plane_door(S)
    K.clear_goggles("ava")
    K.flutter(S, "ava", 0.9, wind=(1, 0, 0.2), on=lambda g: lerp(0.45, 1.6, ease(g, go, go + 10)))
    K.ponytail(S, "ava", lambda g: Vector((1, 0.1, 0.15)).lerp(Vector((0.8, 0.3, 0.7)), ease(g, go + 6, f(1.0))), k=1.3)
    k = Kit()
    orange, dark = col("leo_far", (0.75, 0.20, 0.03), rough=0.8), col("leo_far2", (0.03, 0.035, 0.045), rough=0.8)
    k.ball((0, 0, 0), 0.24, orange, 12, (0.9, 1.5, 0.55)).ball((0, -0.52, 0.02), 0.13, dark, 12)
    for s in (-1, 1):
        k.tube([(s * 0.15, -0.28, 0), (s * 0.45, -0.32, 0.05), (s * 0.52, -0.62, 0.14)], 0.062, orange, n=8).tube([(s * 0.12, 0.30, 0), (s * 0.28, 0.62, 0.06), (s * 0.30, 0.78, 0.36)], 0.078, orange, n=8)
    S.move(k.ob("leo_far"), lambda g: Matrix.Translation(S.tracks["leo"](g)) @ K.turn(z=0.4 * g))
    K.face_light((0.7, -1.7, 0.4), (0, 0, 0.9), 9, 0.7, (1.0, 0.93, 0.85))


# ================================================================ C17: ngước nhìn vòm dù · lướt qua hàng rào · chạm đất, chạy ba bước
def c17up(S):
    f = lambda w, n=1: S.f("C17", w, n)  # noqa: E731
    a, b = f(0.0), f("so")
    chute, root = pendulum(lambda _g: Vector((0, 0, 0)), lambda g: 3.5 * math.sin((g - a) / 30 * math.tau * 0.36 + 0.6), SIZE)
    S.person("ava", look=AVA, size=SIZE, base=hang(look=(0.2, -2.0, 3.0), **mood("relief", 1.0)), keys=[(f("you"), {"look": (0.4, -2.6, -0.6), **mood("joy", 0.9)}, 12)],
             drive={"+ftR": lambda g: (1.0, (0, 0.035 * math.sin(g / 9), 0)), "+ftL": lambda g: (1.0, (0, 0.035 * math.sin(g / 9 + 1.2), 0))}, root=root)
    S.track("ava", lambda _g: Vector((0, 0, 0)))
    if S.ghost:
        return
    K.air(S, K.fell([(a - 5, 5.0), (b + 5, 5.0)], 260))
    S.exposure += 0.15
    canopy(S, chute, lambda _g: (1.0, 1.0, 1.0))
    K.dress(S, "ava", tail=True, on=lambda _g: 0.22, cheeks=0.0)
    lines = []
    for i in range(26):                                                            # khí tràn lên, dồn vào từng ô vải rồi tràn ra hai mép
        x, y = lerp(-4.2, 4.2, (i % 13) / 12), (-1.9, -1.0)[i // 13]
        zc = 4.75 - 5.4 * (1 - math.cos(math.asin(max(-0.95, min(0.95, x / 5.4)))))
        side = 1 if x > 0 else -1
        lines.append([Vector((x * 0.62, y - 0.4, -4.0)), Vector((x * 0.80, y - 0.2, -1.0)), Vector((x * 0.94, y, 2.0)), Vector((x, y + 0.5, zc - 0.55)), Vector((x + side * 0.4, y + 1.1, zc - 0.25)), Vector((x + side * 1.3, y + 1.7, zc - 0.55)), Vector((x + side * 1.9, y + 2.0, zc + 0.4))])
    lines = [[Vector(p) for p in np.stack([np.interp(np.linspace(0, 6, 30), range(7), [q[k_] for q in ln]) for k_ in range(3)], 1)] for ln in lines]
    run = K.fell([(a - 60, 4.2), (b + 5, 4.2)])
    K.parcels(S, "fill", K.rush(lines, 120, run, seed=6), 0.050)
    K.ribbons(S, "lift", [[p + Vector((0.22, 0.10, 0)) for p in ln] for ln in lines[::2]], run, w=0.005, on=lambda _g: 0.40, gap=1.1)
    K.face_light((0.8, -1.8, -0.4), (0, 0, 0.1), 16)


def dog(S, at, yaw, f0):
    """Chó chăn cừu nhỏ ở xa: sủa, vẫy đuôi."""
    fur, white_, dark = Q.grain("dog_fur", (0.020, 0.016, 0.014), (0.055, 0.042, 0.034), scale=60, rough=0.95), col("dog_white", (0.62, 0.58, 0.52), rough=0.95), col("dog_nose", (0.01, 0.01, 0.01), rough=0.4)
    root = Q.empty("dog", at)
    root.rotation_euler = (0, 0, math.radians(yaw))
    k = Kit().tube([(0, -0.24, 0.47), (0, -0.10, 0.45), (0, 0.10, 0.45), (0, 0.27, 0.47)], 0.115, fur, n=14, radii=[0.85, 1.15, 0.95, 0.8], res=5).ball((0, -0.25, 0.43), 0.10, white_, 14, (0.85, 0.7, 1.1))
    for s in (-1, 1):
        for y in (-0.22, 0.24):
            k.tube([(s * 0.065, y, 0.42), (s * 0.070, y + (0.03 if y > 0 else 0), 0.22), (s * 0.070, y, 0.03)], 0.033, fur if y > 0 else white_, n=8, res=4).ball((s * 0.070, y - 0.02, 0.022), 0.032, white_, 10, (0.9, 1.4, 0.7))
    k.ob("dog_body", root)
    h = Kit().tube([(0, 0.05, -0.10), (0, 0, 0.02)], 0.075, fur, n=12).ball((0, -0.04, 0.08), 0.085, fur, 16, (0.9, 1.1, 0.95)).tube([(0, -0.10, 0.06), (0, -0.20, 0.045)], 0.040, white_, n=10, radii=[1, 0.75]).ball((0, -0.215, 0.055), 0.015, dark, 8)
    for s in (-1, 1):
        h.ball((s * 0.075, 0.0, 0.09), 0.045, fur, 10, (0.35, 0.8, 1.2))
    head = h.ob("dog_head", root)
    S.move(head, lambda g: Matrix.Translation((0, -0.27, 0.60)) @ K.turn(x=-22 - 16 * max(0.0, math.sin((g - f0) / 30 * math.tau * 2.3))))
    tail = Kit().tube([(0, 0, 0), (0, 0.12, 0.09), (0, 0.17, 0.22)], 0.030, fur, n=8, radii=[0.8, 1.1, 0.3], res=5).ob("dog_tail", root)
    S.move(tail, lambda g: Matrix.Translation((0, 0.30, 0.50)) @ K.turn(z=32 * math.sin(g / 30 * math.tau * 3.1)))


def c17over(S):
    f = lambda w, n=1: S.f("C17", w, n)  # noqa: E731
    a = f("so")
    at = path([(a - 3, (1.2, 20.5, 8.6)), (f("ten") + 3, (0.6, 14.2, 5.6))])
    chute, root = pendulum(lambda g: at(g), lambda g: -4 + 2.0 * math.sin(g / 14), SIZE)
    S.person("ava", look=AVA, size=SIZE, base=hang(look=(0, -4, -0.6), **mood("joy", 0.9)), root=root)
    S.track("ava", at)
    if S.ghost:
        return
    places.meadow(S, "day")
    canopy(S, chute, lambda _g: (1.0, 1.0, 1.0), k=0.6)
    dog(S, (1.2, 25.4, 0.0), 0, a)
    arm = Kit().tube([(0, 0, 0), (0, -0.30, 0.14), (0, -0.56, 0.34)], 0.045, Q.fabric("kid_sleeve", (0.70, 0.45, 0.05)), n=10, radii=[1.1, 0.9, 0.7], res=4).ball((0, -0.60, 0.37), 0.045, col("kid_hand", (0.42, 0.23, 0.15), rough=0.5), 10)
    for i, (x, z, k) in enumerate(((4.05, 0.90, 0.66), (2.12, 0.79, 0.58), (3.32, 1.30, 0.96))):   # cả nhà chỉ tay lên trời
        S.move(Q.put(f"arm{i}", arm.mesh(f"arm{i}")), lambda g, x=x, z=z, k=k, i=i: Matrix.Translation((x, 24.8, z)) @ K.turn(x=-8 + 5 * math.sin(g / 7 + i), z=10 * (i - 1)) @ Matrix.Scale(k, 4), scale=True)


def c17(S):
    f = lambda w, n=1: S.f("C17", w, n)  # noqa: E731
    a, td, b = f("under"), f("ten") + 3, f(1.0)
    stop = td + 24
    legs = moves.run(3.3 / SIZE, frm=(0, 0.6 / SIZE), to=(0, -1.9 / SIZE), start=td - 8, stop=stop, arms="hold", face="joy")
    legs["root"] = lambda g, r=legs["root"]: Matrix.Scale(SIZE, 4) @ r(g)          # bước chạy tính ở cỡ 1 rồi thu nhỏ cả đường chạy: chân không trượt
    on = lambda g: ease(g, td - 6, td + 1)  # noqa: E731
    high = path([(td - 40, 3.15), (td - 22, 1.35), (td - 10, 0.36), (td - 3, 0.05), (td + 1, 0.0), (b + 3, 0.0)])

    def root(g):
        m = legs["root"](max(g, td - 8))
        back = Vector((0, 4.1 * max(0.0, td - g) / 30 * 1.0, high(g)))
        return Matrix.Translation(back) @ m
    h = hang()
    brake = path([(a - 3, 0.0), (td - 16, 0.0), (td - 3, 1.0), (td + 6, 0.7), (td + 20, 0.0), (b + 3, 0.0)])
    drv = {}
    for k, fn in legs["drive"].items():
        if k[0] == "+" or k == "look":
            continue
        drv[k] = (lambda g, k=k, fn=fn: (on(g) * fn(g)[0], fn(g)[1])) if k in h else (lambda g, fn=fn: (on(g) * fn(g)[0], fn(g)[1]))
    for q, x in (("R", -1), ("L", 1)):                                             # kéo vòng lái xuống để hãm rồi thả tay ăn mừng
        drv[f"ha{q}"] = lambda g, x=x: (1.0, list(Vector((x * 0.245, -0.12, 1.66)).lerp(Vector((x * 0.30, -0.16, 1.02)), brake(g)).lerp(Vector((x * 0.44, -0.16, 1.78 + 0.04 * math.sin(g * 0.8))), ease(g, stop - 6, stop + 8))))
        drv[f"had{q}"] = lambda g, x=x: (1.0, list(Vector((-x * 0.05, 0.1, 1.0)).lerp(Vector((x * 0.1, -0.75, 0.5)), brake(g)).lerp(Vector((x * 0.1, 0, 1)), ease(g, stop - 6, stop + 8))))
    S.person("ava", look=AVA, size=SIZE, base={**h, "look": (0, -4, -0.4), **mood("focus", 0.9)}, drive=drv, keys=[(td + 2, mood("surprise", 0.7), 4), (td + 12, {"look": (-1.4, -3, 1.4), **mood("joy", 1.0)}, 10)], root=root)
    leo = moves.gesture(moves.run(3.7, frm=(-4.9, -4.2), to=(-1.05, -1.55), start=a - 20, stop=None, effort=0.1, face="joy"), "cheer", a + 4, 200)
    S.person("leo", look=LEO, **leo)
    S.track("ava", lambda g: root(g) @ Vector((0, 0, 1.0)))
    if S.ghost:
        return
    places.meadow(S, "day")
    fold_ = path([(a - 3, 0.0), (td + 2, 0.0), (td + 14, 34.0), (td + 28, 84.0), (b + 3, 96.0)])
    air = path([(a - 3, 1.0), (td + 4, 1.0), (td + 18, 0.72), (td + 32, 0.40), (b + 3, 0.34)])
    pull = path([(a - 3, 0.0), (td, 0.0), (td + 30, 0.7), (b + 3, 0.9)])

    def chute(g):
        p = root(g) @ SHOULDER
        return Matrix.Translation(p + Vector((0, pull(g), -0.55 * ease(g, td + 10, td + 34)))) @ K.turn(x=-fold_(g))
    canopy(S, chute, lambda g: (lerp(1.0, 0.86, 1 - air(g)), 1.0, lerp(0.93, 1.0, air(g))), k=1.0)
    K.dress(S, "ava", tail=True, on=lambda _g: 0.15, cheeks=0.0)
    K.clear_goggles("leo")
    dog(S, (1.2, 24.6, 0.0), 0, a)
    K.face_light((-1.6, -4.0, 1.5), (0, -1.2, 1.3), 26, 0.9)


# ================================================================ C18: hai người bạn · ba ký ức trên trời: cùng cô, cùng trọng lực, khác chỗ chắn khí
def heap(at, seed=3):
    """Vòm dù xẹp thành đống vải trên cỏ."""
    a, b = Q.fabric("heap_teal", (0.02, 0.30, 0.33), 90), Q.fabric("heap_gold", (0.88, 0.50, 0.03), 90)
    xs, ys = np.linspace(-2.6, 2.6, 90), np.linspace(-1.1, 1.1, 44)
    X, Y = np.meshgrid(xs, ys)
    edge = np.clip((1 - (X / 2.6) ** 2 - (Y / 1.1) ** 2) * 2.2, 0, 1)
    Z = edge * (0.16 + 0.42 * places.fbm(X * 1.6, Y * 1.9, seed, 5) + 0.10 * np.sin(X * 7 + 2 * np.sin(Y * 4)))
    return Kit().grid(np.stack([X + at[0], Y + at[1], Z + at[2] - 0.02], 2), lambda _c, _i, j: a if (j // 10) % 2 else b).ob("heap")


def c18(S):
    f = lambda w, n=1: S.f("C18", w, n)  # noqa: E731
    a = f(0.0)
    m = moves.stand(kind="tired", seed=3, at=(0.36, 0, 0), yaw=-38, size=SIZE)
    m = m.plus({"+sp": lambda g: (1.0, (9 * (1 - ease(g, f("you"), f("gravity"))) + 2.2 * math.sin(g * 0.95), 0, 0)), "+headr": lambda g: (1.0, (7 * sum(math.exp(-(g - h) / 3.5) * (g >= h) for h in slaps), 0, 0))}) if (slaps := (a + 6, a + 15)) else m
    top = lambda g: S.bone("ava", "head", g) @ Vector((-0.02, -0.06, 1.665))  # noqa: E731
    S.person("ava", look=AVA, size=SIZE, keys=[(a, mood("joy", 1.0), 0), (f("same", 2), mood("surprise", 0.5), 12), (f("more"), mood("joy", 0.9), 12)], **K.gaze(m, path([(a, (-0.5, -0.4, 1.60)), (f("you") + 8, (-0.5, -0.5, 1.60)), (f("same", 2) + 4, (-0.9, -5.0, 6.0)), (f(1.0) + 3, (-0.9, -5.0, 6.4))])))
    n = moves.stand(kind="relaxed", seed=8, at=(-0.40, 0, 0), yaw=34)
    hop = lambda g: 0.10 * max(0.0, math.cos((g - a - 6) / 9 * math.pi)) if g < a + 22 else 0.0  # noqa: E731
    fs = [a - 2, a, a + 6, a + 10, a + 15, a + 19, a + 32, f(1.0) + 3]
    w = dict(zip(fs, (1, 1, 1, 1, 1, 1, 0, 0), strict=True))
    n = K.hand(n, "L", [(g, w[g], (0, 0, 0), (0.80, -0.30, -0.30), (0.15, 0.1, -1), 0.1) for g in fs], 0.0, world=lambda g: top(g) + Vector((-0.105, 0.01, -0.012 + (0.14 - 1.4 * hop(g) if g < a + 22 else 0.05))))
    S.person("leo", look=LEO, keys=[(a, mood("joy", 1.0), 0), (f("same", 2), mood("curious", 0.8), 12)], **K.gaze(n, path([(a, (0.4, -0.3, 1.55)), (f("you") + 10, (0.4, -0.4, 1.5)), (f("same", 2) + 8, (-0.6, -5.0, 6.0)), (f(1.0) + 3, (-0.6, -5.0, 6.4))])))
    S.track("mid", lambda _g: Vector((0, 0, 1.45)))
    if S.ghost:
        return
    places.meadow(S, "day", family=False)
    heap((0.6, 3.2, 0.0))
    for who in ("ava", "leo"):
        K.clear_goggles(who)
    K.ponytail(S, "ava", (0.35, 0.25, -0.9), k=0.6)
    K.face_light((-0.6, -2.0, 1.7), (0, 0, 1.5), 22, 0.8)


def c18mem(S):
    f = lambda w, n=1: S.f("C18", w, n)  # noqa: E731
    rows = (("dart", 3.05, "headdown", 0.26), ("star", 5.55, "belly", 0.60), ("ava", 8.55, None, 1.75))
    for i, (name, z, kind, _r) in enumerate(rows):
        if kind:
            m = moves.freefall(kind, at=(0, 0, z), size=SIZE, seed=3 + i, yaw=28 if kind == "belly" else 60, calm=0.7)
            S.person(name, look=AVA, size=SIZE, keys=[(f("you"), mood("joy", 0.6), 0)], **m)
    chute, root = pendulum(lambda _g: Vector((0, 0, 8.55)), lambda g: 3.0 * math.sin(g / 13), SIZE, 4.75 * 0.62)
    S.person("ava", look=AVA, size=SIZE, base=hang(look=(-0.3, -3, 0.2), **mood("joy", 0.9)), root=lambda g: root(g) @ K.turn(z=20))
    S.track("mid", lambda _g: Vector((0, 0, 5.6)))
    if S.ghost:
        return
    places.meadow(S, "day", family=False)
    small = lambda g: chute(g) @ Matrix.Scale(0.62, 4)  # noqa: E731
    canopy(S, small, lambda _g: (1.0, 1.0, 1.0), k=0.5)
    for i, (name, z, _k, r) in enumerate(rows):
        K.clear_goggles(name)
        K.flutter(S, name, 1.0 if i < 2 else 0.2, cheeks=0)
        grow = lambda g, i=i: ease(g, f("gravity") - 6 + 3 * i, f("gravity") + 6 + 3 * i)  # noqa: E731
        base = Vector((0.62 if i == 0 else 0.86 if i == 1 else 0.62, -0.1, z + 0.20))
        K.arrow(S, f"weight{i}", lambda _g, base=base: base, lambda g, grow=grow: 0.95 * grow(g) + 0.02, False, r=0.055, color=(1.0, 0.34, 0.03), power=1.35, on=grow)
        t0 = f("more") + 5 * i
        lit = lambda g, t0=t0: ease(g, t0 - 8, t0 + 4)  # noqa: E731
        low, sq = {0: z - 1.10, 1: z - 0.34, 2: z + 2.05}[i], ((1.55, 0.8) if r > 1 else (1, 1.15))
        rd = K.R.rng(40 + i)                                                       # không khí đụng vào người: diện tích càng lớn, càng nhiều vệt bị chặn lại
        ln = []
        for _ in range(14):
            q, a = math.sqrt(rd.random()) * r, rd.uniform(0, math.tau)
            x, y = q * math.cos(a) * sq[0], q * math.sin(a) * sq[1] - (0.1 if r < 1 else 0)
            ln.append([Vector((x, y, low - 1.5)), Vector((x, y, low - 0.7)), Vector((x, y, low - 0.12)), Vector((x * 1.25, y * 1.25, low)), Vector((x * 1.25 + 0.3 * math.cos(a), y * 1.25 + 0.3 * math.sin(a), low + 0.10))])
        K.parcels(S, f"block{i}", K.rush(ln, (12, 46, 190)[i], K.fell([(f("more") - 60, 2.6), (f(1.0) + 8, 2.6)]), on=lambda g, _i, lit=lit: lit(g), seed=5 + i), 0.05, power=1.3)
    K.face_light((-2.6, -6.0, 3.5), (0, 0, 5.5), 240, 2.2)


# ================================================================ C19–C20: đạp xe về, co người lại · dừng xe, ngước nhìn, cửa máy bay
def tractor(S, at, f0):
    """Máy kéo ngoài ruộng, người lái giơ tay chào. Xa máy ≥ 9 m."""
    green, yel, blk, gl = col("tractor_green", (0.030, 0.16, 0.045), rough=0.3, coat=0.7), col("tractor_rim", (0.72, 0.48, 0.03), rough=0.4), col("tractor_black", (0.02, 0.02, 0.022), rough=0.7), Q.clear_glass("tractor_glass")
    root = Q.empty("tractor")
    k = Kit().box((0.72, 1.75, 0.62), (0, -1.05, 1.18), green, 0.10).box((0.60, 0.10, 0.50), (0, -1.93, 1.15), blk, 0.03).box((1.50, 1.25, 0.12), (0, 0.45, 1.02), blk, 0.03).box((0.62, 1.2, 0.42), (0, 0.35, 0.86), blk, 0.05)
    k.tube([(0.26, -1.0, 1.45), (0.26, -1.0, 2.25)], 0.035, blk)
    for s in (-1, 1):
        k.box((0.46, 1.05, 0.05), (s * 0.80, 0.72, 1.66), green, 0.02).box((0.46, 0.05, 0.42), (s * 0.80, 0.20, 1.45), green, 0.02).ball((s * 0.24, -1.99, 1.28), 0.06, col("tractor_lamp", (1.0, 0.9, 0.7), glow=6), 12, (1, 0.4, 1))
        for y in (-0.12, 1.08):
            k.tube([(s * 0.66, y, 1.05), (s * 0.60, y + 0.03, 2.55)], 0.032, blk, n=8)
        k.grid([[(s * 0.665, y, 1.10), (s * 0.605, y, 2.50)] for y in (-0.10, 1.06)], gl)
        for y, r, w in ((0.72, 0.84, 0.44), (-1.45, 0.50, 0.28)):
            x = s * (0.80 if r > 0.6 else 0.72)
            k.lathe([(r * 0.52, -w / 2), (r * 0.93, -w / 2), (r, -w * 0.36), (r, w * 0.36), (r * 0.93, w / 2), (r * 0.52, w / 2)], blk, (x, y, r), "X", 40).lathe([(0, -w * 0.18), (r * 0.54, -w * 0.30), (r * 0.54, w * 0.30), (0, w * 0.18)], yel, (x, y, r), "X", 30)
            for i in range(22):
                t = i * math.tau / 22
                k.box((w * 0.5, 0.05, 0.06), (x + (w * 0.22 if i % 2 else -w * 0.22), y + r * math.cos(t), r + r * math.sin(t)), blk, 0.008, (t, 0, 0.4 if i % 2 else -0.4))
    k.box((1.42, 1.40, 0.07), (0, 0.48, 2.58), green, 0.03)
    skin, shirt, hat = col("farmer_skin", (0.42, 0.24, 0.15), rough=0.55), Q.fabric("farmer_shirt", (0.34, 0.06, 0.05)), col("farmer_hat", (0.42, 0.33, 0.16), rough=0.9)
    k.tube([(0, 0.62, 1.10), (0, 0.60, 1.35), (0, 0.56, 1.72)], 0.19, shirt, n=16, radii=[0.9, 1.0, 0.72], res=4).ball((0, 0.53, 1.95), 0.115, skin, 16, (0.85, 1, 1.15)).lathe([(0.21, 2.00), (0.13, 2.02), (0.12, 2.10), (0, 2.13)], hat, (0, 0.54, 0), n=26).tube([(-0.18, 0.56, 1.66), (-0.32, 0.32, 1.42), (-0.14, 0.05, 1.42)], 0.050, shirt, n=8, res=4)
    k.ob("tractor_body", root)
    arm = Kit().tube([(0, 0, 0), (0.17, -0.06, 0.12), (0.22, -0.12, 0.42)], 0.050, shirt, n=8, res=4).ball((0.225, -0.13, 0.50), 0.060, skin, 12, (0.8, 0.5, 1.2)).ob("farmer_arm", root)
    S.move(arm, lambda g: Matrix.Translation((0.18, 0.56, 1.66)) @ K.turn(y=-30 + 30 * ease(g, f0, f0 + 10) + 12 * math.sin(g * 0.55) * ease(g, f0 + 6, f0 + 12)))
    S.move(root, lambda g: Matrix.Translation(Vector(at) + Vector((0, -1.6 * (g - f0) / 30, 0.012 * math.sin(g * 1.1)))) @ K.turn(z=8))
    return root


def rider(S, dist, tuck, *, face=(), look=None, extra=None, sway=0.0):
    """Ava trên xe đạp: tuck = hàm(khung) 0 ngồi thẳng .. 1 cúi thấp."""
    m = moves.cycle(dist=dist, size=SIZE, steer=(lambda g: sway * math.sin(g * 0.21)) if sway else None, seed=4)
    up = lambda g: 1 - tuck(g)  # noqa: E731
    m = m.plus({"+pelr": lambda g: (1.0, (-11 * up(g) + 17 * tuck(g), 0, 0)), "+sp": lambda g: (1.0, (-8 * up(g) + 14 * tuck(g), 0, 0)), "+ch": lambda g: (1.0, (-7 * up(g) + 7 * tuck(g), 0, 0)), "+headr": lambda g: (1.0, (-16 * tuck(g), 0, 0)),
                "+pel": lambda g: (1.0, (0, 0.03 * tuck(g), 0.008 * math.sin(g * 0.9)))})
    if extra:
        m = extra(m)
    if look:
        m = m.but("look", look=look)
    S.person("ava", look=RIDER, size=SIZE, keys=face, **m)
    S.track("bike", lambda g: Vector((0, -dist(g), 0)))
    return m


def evening_road(S, m, dist):
    places.meadow(S, "evening", road=True)
    xe = Q.bicycle((0.02, 0.24, 0.26))
    S.move(xe.root, m.bike, scale=True)
    xe.ride(S, m.dist, m.steer)
    return xe


def c19(S):
    f = lambda w, n=1: S.f("C19", w, n)  # noqa: E731
    a, b = f(0.0), f(1.0)
    dist = K.fell([(a - 6, 2.5), (f("in"), 2.7), (f("wind"), 4.3), (b + 6, 6.2)])
    tuck = lambda g: ease(g, f("tuck") + 1, f("small") + 2)  # noqa: E731
    m = rider(S, dist, tuck, face=[(a, mood("strain", 0.9, squint=0.7), 0), (f("small"), mood("focus", 0.9), 10), (f("pushes"), mood("joy", 1.0), 12)], look=lambda g: (1.0, (0.1 * math.sin(g / 20), -9, lerp(0.9, 0.7, tuck(g)))), sway=2.2)
    if S.ghost:
        return
    evening_road(S, m, dist)
    tractor(S, (-12.5, -dist(f("wind")) - 1.0, 0.0), f("small") + 4)
    puff = lambda g: (1 - tuck(g)) * (0.85 + 0.15 * math.sin(g * 1.3))  # noqa: E731
    for ob in K.parts("ava", ":jacket", ":top"):                                   # áo khoác căng phồng như buồm, cúi xuống thì xẹp
        K._group(ob, "sail", lambda x: np.clip((x[:, 1] + 0.03) / 0.10, 0, 1) * np.clip((x[:, 2] - 0.90) / 0.10, 0, 1) * np.clip((1.40 - x[:, 2]) / 0.08, 0, 1) * np.clip((0.22 - np.abs(x[:, 0])) / 0.05, 0, 1))
        n = ob.modifiers.new("sail", "DISPLACE")
        n.vertex_group, n.mid_level = "sail", 0.0
        S.value(n, "strength", lambda g: 0.055 * puff(g))
        K._group(ob, "flap", lambda x: 0.35 + 0.65 * np.clip((np.abs(x[:, 0]) - 0.17) / 0.05, 0, 1))
        K._ripple(S, ob, "flapA", "flap", 0.075, 0.022, 1.7, (0, 1, 0), lambda g: 0.3 + puff(g))
    top0 = K.supple([(-2.6, 0.0), (-0.75, 0.0), (-0.36, 0.55), (-0.10, 1.0), (0.25, 0.98), (0.8, 0.55), (1.6, 0.35), (3.0, 0.22)], 0.16)
    top1 = K.supple([(-2.6, 0.0), (-0.95, 0.0), (-0.55, 0.60), (-0.20, 1.0), (0.20, 0.96), (0.7, 0.45), (1.6, 0.12), (3.0, 0.02)], 0.20)
    rnd = K.R.rng(6)

    def flow(prof, crown, wake):
        out = []
        for i in range(20):                                                        # 13 sợi rẽ sang hai bên người, 7 sợi vượt qua đầu hoặc lưng: không sợi nào cắt ngang mặt
            top, ph = i >= 13, rnd.uniform(0, 6.28)
            x = rnd.uniform(-0.20, 0.20) if top else (1 if i % 2 else -1) * rnd.uniform(0.06, 0.34)
            h = crown - rnd.uniform(0.02, 0.24) if top else rnd.uniform(0.78, crown - 0.22)
            over, out_ = (crown + 0.04 + 0.05 * (i % 4) - h, x) if top else (0.05, math.copysign(0.36 + 0.45 * abs(x), x))
            pts = []
            for y in np.linspace(-2.4, 2.8, 110):
                k = prof(y)
                curl = wake * max(0.0, y - 0.25) * 0.10
                pts.append(Vector((lerp(x, out_, k), y, h + over * k + curl * math.sin(y * 5 + ph))))
            out.append(pts)
        return out
    run = K.fell([(a - 60, 5.4), (f("in"), 5.4), (b + 6, 8.6)])
    r0 = K.ribbons(S, "hit", flow(top0, 1.72, 1.0), run, on=lambda g: 0.62 * (1 - tuck(g)), w=0.0030, gap=0.60, color=(1.0, 0.90, 0.78))
    r1 = K.ribbons(S, "slip", flow(top1, 1.40, 0.10), run, on=lambda g: 0.75 * tuck(g), w=0.0028, gap=0.75, color=(1.0, 0.90, 0.78))
    for r in (r0, r1):
        S.move(r, lambda g: Vector((0, -dist(g), 0)))
    lamp = K.face_light((0, 0, 0), (0, 0, -1), 16, 0.8, (1.0, 0.80, 0.62))
    S.move(lamp, lambda g: (lambda p, q: Matrix.Translation(p) @ (q - p).to_track_quat("-Z", "Y").to_matrix().to_4x4())(Vector((1.0, -2.3 - dist(g), 1.35)), Vector((0, -0.3 - dist(g), 1.35))))


def plane_ends(k, skin, red, dark, x0=-2.6, x1=2.4, r=0.75):
    """Mũi (−x) và đuôi (+x) của máy bay nhảy dù, khớp với khoang của places.plane_door."""
    sec = lambda x, s, cz: [(x, 0.62 + r * s * math.sin(a), cz + r * 0.985 * s * math.cos(a)) for a in np.linspace(math.pi, -math.pi, 49)]  # noqa: E731
    k.grid([sec(x, s, z) for x, s, z in ((x1, 1.04, 0.66), (3.2, 0.90, 0.70), (4.4, 0.60, 0.79), (5.6, 0.34, 0.88), (6.7, 0.16, 0.95), (6.9, 0.02, 0.96))], lambda c, _i, _j: red if abs(c[2] - 0.62 - 0.05 * (c[0] - 2.4)) < 0.07 and c[0] < 5.8 else skin)
    k.grid([sec(x, s, z) for x, s, z in ((x0, 1.04, 0.66), (-3.0, 0.97, 0.62), (-3.5, 0.80, 0.52), (-4.3, 0.66, 0.46), (-4.75, 0.50, 0.44), (-4.95, 0.20, 0.44), (-5.0, 0.02, 0.44))], lambda c, _i, _j: dark if c[2] > 0.80 and -3.4 < c[0] < -2.7 else red if abs(c[2] - 0.45) < 0.06 else skin)
    fin = lambda a, b, ca, cb, t: [[a.lerp(b, u) + Vector((lerp(ca, cb, u) * v, 0, 0)) + t * (math.sin(math.pi * min(1, v ** 0.6)) * lerp(0.05, 0.02, u)) for v in np.linspace(0, 1, 9)] for u in (0, 0.5, 1)]  # noqa: E731
    for s in (-1, 1):
        k.grid(fin(Vector((5.6, 0.62, 1.0)), Vector((6.35, 0.62, 2.35)), 1.25, 0.70, Vector((0, s, 0))), red)
        for q in (-1, 1):
            k.grid(fin(Vector((5.75, 0.62, 0.98)), Vector((6.05, 0.62 + q * 1.75, 0.98)), 1.0, 0.65, Vector((0, 0, s))), skin)
    k.lathe([(0.0, -0.22), (0.10, -0.10), (0.13, 0.0)], dark, (-5.02, 0.62, 0.44), "X", 20)


def c20(S):
    f = lambda w, n=1: S.f("C20", w, n)  # noqa: E731
    a, b = f(0.0), f(1.0)
    halt = a + 9
    dist = path([(a - 6, 0.0), (a, 0.28), (halt, 0.55), (b + 6, 0.55)])
    foot = lambda g: ease(g, a - 4, a + 5)  # noqa: E731
    jump = path([(a - 6, Vector((46, 150, 78))), (b + 8, Vector((-20, 172, 84)))])
    palm = f("you") - 4

    def more(m):
        old = {k: m["drive"][k] for k in ("ftL", "ftrL")}
        m = m.but(ftL=lambda g: (1.0, list(Vector(old["ftL"](g)[1]).lerp(Vector((0.235, -0.05, 0.102 + 0.022)), foot(g)))), ftrL=lambda g: (1.0, list(Vector(old["ftrL"](g)[1]).lerp(Vector((0, 14, 0)), foot(g)))))
        m = m.plus({"+headr": lambda g: (1.0, (-20 * ease(g, a - 2, a + 12), 0, 0)), "+pelr": lambda g: (1.0, (-6 * foot(g), 0, 0))})
        push = lambda g: 0.03 * math.sin((g - palm) * 0.55) + 0.05 * ease(g, palm + 12, palm + 22)  # noqa: E731
        return K.hand(m, "R", [(a, 0, (-0.30, -0.42, 1.30), (0, 0, 1), (0, -1, 0), 0.1), (palm, 0, (-0.30, -0.42, 1.30), (0, 0, 1), (0, -1, 0), 0.1), (palm + 11, 1, (-0.27, -0.50, 1.47), (-0.10, 0.02, 1), (0, -1, 0.02), 0.03), (palm + 22, 1, (-0.27, -0.45, 1.47), (-0.10, 0.26, 1), (0, -1, 0.26), 0.0), (b + 3, 1, (-0.27, -0.46, 1.47), (-0.10, 0.22, 1), (0, -1, 0.2), 0.02)], 0.002), push
    hold = {}

    def extra(m):
        out, hold["push"] = more(m)
        return out
    m = rider(S, dist, lambda _g: 0.0, face=[(a, mood("tired", 0.5), 0), (a + 10, mood("relief", 0.8), 10), (f("up"), mood("joy", 0.7), 10)], extra=extra)
    man = S.people["ava"]
    look = lambda g: (1.0, man.root(g).inverted() @ (Vector((0.3, -8, 1.2)).lerp(Vector((-6, -30, 26)), ease(g, a - 4, a + 10))))  # noqa: E731
    man.drive["look"] = look
    S.track("jump", lambda g: Vector((-jump(g).x * 0.25 - 3, -jump(g).y, jump(g).z)))
    S.track("palm", lambda g: S.joint("ava", "handR", g))
    if S.ghost:
        return
    evening_road(S, m, dist)
    skin, red, dark = col("far_white", (0.70, 0.70, 0.69), rough=0.4), col("far_red", (0.45, 0.02, 0.015), rough=0.4), col("far_dark", (0.02, 0.02, 0.022), rough=0.6)
    k = Kit()
    plane_ends(k, skin, red, dark)
    k.grid([[(x, 0.62 + 0.78 * math.sin(t), 0.66 + 0.77 * math.cos(t)) for t in np.linspace(math.pi, -math.pi, 33)] for x in (-2.6, 2.4)], skin).box((1.55, 13.6, 0.13), (-1.0, 0.62, 1.60), skin, 0.05).box((1.3, 0.04, 1.24), (0, -0.15, 0.60), dark)
    S.move(k.ob("far_plane"), lambda g: Matrix.Translation(S.tracks["jump"](g)) @ K.turn(x=-6, z=8) @ Matrix.Scale(1.25, 4), scale=True)
    dots = Kit().ball((0, 0, 0), 0.75, dark, 10, (0.8, 1.2, 0.6)).mesh("dot")
    for i, t0 in enumerate((a + 14, a + 26)):
        S.move(Q.put(f"dot{i}", dots), lambda g, t0=t0: S.tracks["jump"](min(g, t0)) + Vector((-1.2 * max(0, g - t0) / 30, -1.0, -1.0 - 0.5 * 9.8 * (max(0.0, g - t0) / 30) ** 2 * 1.4)))
    K.face_light((1.1, -2.2, 1.3), (0, -0.5, 1.5), 15, 0.8, (1.0, 0.80, 0.62))


def c20door(S):
    f = lambda w, n=1: S.f("C20", w, n)  # noqa: E731
    crouched(S, "ava", f(0.0), [(f("up"), {"look": (0.9, -2.0, -1.6)}, 6)])
    if S.ghost:
        return
    places.plane_door(S)
    K.clear_goggles("ava")
    K.flutter(S, "ava", 0.8, wind=(1, 0, 0.2), on=lambda _g: 0.6)
    K.ponytail(S, "ava", (1, 0.1, 0.15), k=1.3)
    skin, red, dark = Q.mats_get("plane_white"), Q.mats_get("plane_red"), col("plane_glass", (0.015, 0.02, 0.03), rough=0.05, coat=1.0)
    k = Kit()
    plane_ends(k, skin, red, dark)
    k.ob("plane_ends")
    disc, val = K._veil("prop_disc", (0.75, 0.80, 0.88), 0.5, edge=0.4, core=0.05)
    Kit().lathe([(0.0, 0), (1.05, 0.01)], disc, (-5.12, 0.62, 0.44), "X", 60).ob("prop_disc").visible_shadow = False
    K.face_light((0.7, -1.7, 0.4), (0, 0, 0.9), 9, 0.7, (1.0, 0.93, 0.85))


STAGES = {"c01": c01, "c17up": c17up, "c17over": c17over, "c17": c17, "c18": c18, "c18mem": c18mem, "c19": c19, "c20": c20, "c20door": c20door}
