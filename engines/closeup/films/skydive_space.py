"""Sân khấu C13–C16 của phim nhảy dù (D-057): rìa vũ trụ, người rơi nhanh hơn âm thanh (kính kín, không bao giờ thấy mặt), không khí dày dần, chiếc dù bung."""
import math

import bpy
import moves
import moves_core
import numpy as np
import places
import props as Q
import skydive_kit as K
from mathutils import Matrix, Vector
from moves import mood
from props import Kit, col
from skydive_kit import AVA, SIZE, ease, lerp, path

SUIT = {"build": "man", "suit": "astronaut", "visor": "down"}
G0 = 9.7                                                                           # gia tốc rơi ở 39 km, gần như chân không


def white(S, who="man"):
    """Bộ áo áp suất trắng: kính tráng gương bạc, ống dẫn xám (không phải áo Mặt Trăng 1971)."""
    for name, c in (("goldvisor", (0.74, 0.79, 0.86)), ("hose_red", (0.09, 0.095, 0.10)), ("hose_blue", (0.09, 0.095, 0.10))):
        for m in bpy.data.materials:
            if m.name.startswith(f"{who}:") and name in m.name:
                m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*c, 1)


def bulky(pose):
    """Tay dang ra khỏi thân: áo dày."""
    return {**pose, "onR": 0.0, "onL": 0.0}


def edge(S, light=0.0):
    out = places.edge_of_space(S)
    S.exposure += light
    K.face_light((1.9, -3.0, 1.6), (0, 0, 0.9), 34, 1.6, (0.88, 0.94, 1.0))        # mây trắng bên dưới hắt sáng lên mặt trước bộ áo
    return out


# ================================================================ C13: khoang nhỏ dưới bóng khí cầu · đứng trên bậc cửa
def on_step(**kw):
    p = {**moves.STAND, "haR": (-0.585, 0.02, 1.16), "hadR": (-0.12, -0.45, 0.88), "hapR": (0.55, -0.80, -0.2), "curlR": 0.8, "elbR": 55, "haL": (0.585, 0.02, 1.16), "hadL": (0.12, -0.45, 0.88), "hapL": (-0.55, -0.80, -0.2), "curlL": 0.8, "elbL": 55, "look": (0, -3.0, -0.5)}
    return bulky({**p, **kw})


def c13(S):
    f = lambda w, n=1: S.f("C13", w, n)  # noqa: E731
    S.person("man", look=SUIT, base=on_step(), at=(0, 0.13, 0), keys=[(f("one"), {"look": (0.6, -3, 0.6)}, 24), (f("faster"), {"look": (0, -2.2, -1.2), "sp": (9, 0, 0), "ch": (5, 0, 0)}, 26)])
    S.track("man", lambda _g: Vector((0, 0, 1.0)))
    if S.ghost:
        return
    edge(S, 0.15)
    white(S)


# ================================================================ C14: ngả người, rơi · nhìn thẳng xuống · túi khí thưa dần rồi hết
def leap(S, f0):
    """Ngả quanh mũi giày rồi rơi tự do theo g: hàm(khung) → (hông, độ cúi)."""
    off = f0 + 17                                                                  # mũi giày rời bậc

    def lean(g):
        t = max(0.0, (g - f0) / (off - f0))
        return 34 * min(t, 1.0) ** 2.2 + (34 * 2.2 / (off - f0)) * max(0.0, min(g - off, 14)) * (1 - 0.32 * max(0.0, min(g - off, 14)) / 14)

    def root(g):
        a = lean(min(g, off))
        toe = Vector((0, -0.07, 0.0))
        m = Matrix.Translation(toe) @ K.turn(x=a) @ Matrix.Translation(-toe) @ Matrix.Translation((0, 0.08, 0))
        if g <= off:
            return m
        t = (g - off) / 30
        hip = m @ Vector((0, 0, 1.0))
        p = hip + Vector((0, -0.95 * t, -0.55 * t - 0.5 * G0 * t * t))
        return Matrix.Translation(p) @ K.turn(x=lean(g)) @ Matrix.Translation((0, 0, -1.0))
    return root, off


FLY = {"haR": (-0.52, -0.10, 1.02), "hadR": (-0.45, -0.25, -0.75), "hapR": (0.6, -0.7, 0.1), "haL": (0.52, -0.10, 1.02), "hadL": (0.45, -0.25, -0.75), "hapL": (-0.6, -0.7, 0.1), "curlR": 0.35, "curlL": 0.35, "elbR": 45, "elbL": 45,
       "ftR": (-0.20, 0.12, 0.17), "ftrR": (34, 8, 0), "ftL": (0.20, 0.06, 0.14), "ftrL": (30, -8, 0), "sp": (4, 0, 0), "ch": (2, 0, 0)}


def c14(S):
    f = lambda w, n=1: S.f("C14", w, n)  # noqa: E731
    root, off = leap(S, f("jumped") - 7)
    S.person("man", look=SUIT, base=on_step(look=(0, -2.2, -1.2)), keys=[(off - 9, {"haR": (-0.50, -0.12, 1.10), "haL": (0.50, -0.12, 1.10), "hadR": (-0.5, -0.4, -0.5), "hadL": (0.5, -0.4, -0.5)}, 8), (off + 2, {**FLY, "look": (0, -3, 0.2)}, 26)], root=root)
    S.track("man", lambda g: root(g) @ Vector((0, 0, 1.0)))
    if S.ghost:
        return
    edge(S, 0.15)
    white(S)


def drifting(S, pitch, roll=lambda _g: 0.0, yaw=0.0, wob=1.0):
    return K.laid(lambda g: Vector((0.02 * moves.wob(g / 30, 1), 0.02 * moves.wob(g / 30, 2), 0.02 * moves.wob(g / 34, 3))) * wob, pitch, yaw, roll)


def c14b(S):
    f = lambda w, n=1: S.f("C14", w, n)  # noqa: E731
    root = drifting(S, lambda g: 62 + 8 * ease(g, f("where"), f(1.0)), lambda g: 3 * moves.wob(g / 30, 5))
    S.person("man", look=SUIT, base=bulky({**moves.STAND, **FLY, "look": (0.2, -3, 1.4)}), keys=[(f("two"), {"look": (0.9, -2.6, 1.9)}, 20)], root=root)
    S.track("head", lambda g: S.bone("man", "head", g) @ Vector((0, -0.08, 1.548)))
    if S.ghost:
        return
    edge(S, 0.10)
    white(S)
    far_capsule(S, lambda g: 60 + 2.2 * (g - f("where")))
    rnd = K.R.rng(17)
    rows, stop = [], f(1.0) - 24                                                   # hạt cuối cùng trôi qua kính rồi hết: chỉ còn trời đen
    for i in range(34):
        x, y, z0, gone = rnd.uniform(-0.75, 0.75), rnd.uniform(-1.05, 0.10), rnd.uniform(-0.9, 0.9), lerp(f("air") + 4, f("times") + 6, (i / 33) ** 0.8)
        if abs(x) < 0.24 and y > -0.75:
            x += 0.30 if x > 0 else -0.30

        def fn(g, x=x, y=y, z0=z0, gone=gone):
            z = (z0 + 0.9 + 0.022 * (g - f("where"))) % 1.8 - 0.9
            return Vector((x, y - 0.25, z)), (0, 0, 0.022), min(1.0, (0.9 - abs(z)) * 8) * (1 - ease(g, gone, gone + 7))
        rows.append(fn)
    lone = path([(f("two"), (0.16, -0.78, -0.95)), (f("thinner"), (0.12, -0.74, -0.42)), (stop, (0.20, -0.72, 0.16)), (f(1.0) + 3, (0.26, -0.68, 0.55))])
    rows.append(lambda g: (lone(g), lone(g + 1) - lone(g), 1.25 * ease(g, f("two"), f("two") + 6) * (1 - ease(g, stop + 4, stop + 18))))
    K.parcels(S, "air", rows, 0.022, power=2.2)


def far_capsule(S, up):
    """Khoang và khí cầu đã ở trên cao: up = hàm(khung) → mét."""
    for ob in K.fresh():
        if ob.name.split(".")[0] in ("capsule", "balloon"):
            S.move(ob, lambda g: Vector((0, 0, up(g))))


# ================================================================ C15: rơi trong im lặng, khoang thu lại thành một chấm
def c15(S):
    f = lambda w, n=1: S.f("C15", w, n)  # noqa: E731
    a, b = f(0.0), f(1.0)
    pitch = path([(a - 3, 112), (f("passed"), 128), (f("eight"), 138), (b + 3, 118)])
    spin = path([(a - 3, -8), (f("passed"), 4), (f("eight"), 10), (f("miles"), 34), (b + 3, 78)])
    root = drifting(S, pitch, spin)
    S.person("man", look=SUIT, base=bulky({**moves.STAND, **FLY, "haR": (-0.44, 0.02, 0.92), "haL": (0.44, 0.02, 0.92), "look": (0, -3, 2.0)}), keys=[(f("miles"), {"haR": (-0.60, -0.10, 1.16), "haL": (0.50, -0.05, 0.98)}, 16)], root=root)
    S.track("man", lambda _g: Vector((0, 0, 0)))
    S.track("head", lambda g: S.bone("man", "head", g) @ Vector((0, -0.08, 1.548)))
    S.track("shoulder", lambda g: S.bone("man", "chest", g) @ (moves.J["shL"] + Vector((0.05, -0.02, 0.06))))
    if S.ghost:
        return
    edge(S, 0.15)
    white(S)
    far_capsule(S, path([(a - 3, 70), (f("pushing"), 90), (f("he"), 120), (f("passed"), 190), (f("passed") + 14, 700), (f("eight"), 2600), (b + 3, 5200)]))
    skin = S.tracks["shoulder"]
    slip = path([(a - 3, (0.10, -0.10, -0.62)), (f("so"), (0.05, -0.05, -0.24)), (f("little"), (0.00, -0.02, -0.055)), (f("pushing"), (0.10, 0.03, 0.05)), (f("back"), (0.17, 0.10, 0.45)), (f("he"), (0.18, 0.12, 0.95)), (b + 3, (0.2, 0.12, 6.0))])
    K.parcels(S, "one", [lambda g: (skin(g) + slip(g), slip(g + 1) - slip(g), 1.0 * (1 - ease(g, f("back"), f("he"))))], 0.024, power=2.4)
    head = S.tracks["head"]
    blink = lambda g: ease(g, f("eight") - 4, f("eight") + 3) * (1 - ease(g, f("an"), f(1.0))) * (0.62 + 0.38 * math.sin(g * 2.7) * math.sin(g * 1.1))  # noqa: E731
    for i, (r0, r1, ln, k) in enumerate(((0.06, 0.62, 1.25, 0.60), (0.16, 0.95, 1.70, 0.30))):   # nón sương mỏng ôm sau vai lúc vượt tốc độ âm thanh
        m, val = K._veil(f"cone{i}", (0.80, 0.90, 1.0), 1.5, "fade", edge=2.6, core=0.0)
        prof = [(r0 + (r1 - r0) * u ** 0.85, ln * u) for u in np.linspace(0, 1, 26)]
        ob = Kit().lathe(prof, m, n=96).ob(f"cone{i}")
        ob.visible_shadow = False
        ob.data.attributes.new("fade", "FLOAT", "POINT").data.foreach_set("value", np.repeat([math.sin(math.pi * u ** 0.55) ** 1.6 for u in np.linspace(0, 1, 26)], 96).astype(np.float32))
        S.value(val, "default_value", lambda g, k=k: k * blink(g))
        S.move(ob, lambda g, i=i: Matrix.Translation(head(g) + Vector((0, 0, -0.24 - 0.14 * i))))


# ================================================================ C16: không khí dày lên · giật tay cầm · dù bung, nối sang dù của Ava
def hang(**kw):
    """Treo trong đai dù: tay nắm vòng lái ngang vai, chân thả lỏng."""
    p = {**moves.STAND, "pel": (0, 0, 0.965), "pelr": (4, 0, 0), "sp": (3, 0, 0), "ch": (2, 0, 0), "ftR": (-0.115, -0.09, 0.175), "ftrR": (26, 6, 0), "ftL": (0.115, 0.03, 0.155), "ftrL": (32, -6, 0), "splayR": 8, "splayL": 8, "look": (0, -3, 1.0),
         "haR": (-0.245, -0.12, 1.66), "hadR": (0.05, 0.10, 1), "hapR": (0.3, -0.95, 0), "curlR": 0.85, "elbR": 50, "haL": (0.245, -0.12, 1.66), "hadL": (-0.05, 0.10, 1), "hapL": (-0.3, -0.95, 0), "curlL": 0.85, "elbL": 50}
    return bulky({**p, **kw})


SHOULDER = Vector((0, 0.03, 1.36))


def pendulum(at, deg, size=1.0, top=4.75):
    """Người và dù đung đưa quanh tâm vòm: hàm(khung) → (Matrix của dù, Matrix của người). at = chỗ hai vai."""
    chute = lambda g: Matrix.Translation(Vector(at(g)) + Vector((0, 0, top))) @ K.turn(x=deg(g)) @ Matrix.Translation((0, 0, -top))  # noqa: E731
    return chute, lambda g: chute(g) @ Matrix.Scale(size, 4) @ Matrix.Translation(-SHOULDER)


def bloom(f0, f1):
    """Vòm dù: dải vải → phình từng nấc → căng, vọt nhẹ rồi lắng. hàm(khung) → (ngang, sâu, cao)."""
    w = path([(f0 - 40, 0.03), (f0, 0.05), (lerp(f0, f1, 0.35), 0.16), (lerp(f0, f1, 0.62), 0.42), (f1, 1.05), (f1 + 6, 0.97), (f1 + 12, 1.0), (f1 + 60, 1.0)])
    d = path([(f0 - 40, 0.10), (f0, 0.16), (lerp(f0, f1, 0.45), 0.55), (f1, 1.03), (f1 + 8, 1.0), (f1 + 60, 1.0)])
    return lambda g: (w(g), d(g), 1.0 + 0.06 * (1 - w(g)))


def canopy(S, chute, open_, a=(0.02, 0.30, 0.33), b=(0.88, 0.50, 0.03), name="chute", k=1.0):
    out = Q.parachute(a, b, name)
    S.move(out.root, lambda g: chute(g) @ Matrix.Diagonal((*open_(g), 1)), scale=True)
    K._group(out.body, "cloth", lambda x: np.clip((x[:, 2] - 3.2) / 0.8, 0, 1))
    K._ripple(S, out.body, "cells", "cloth", 0.55, 0.16 * k, 4.5, (0, 1, 0.4), lambda g: 0.35 + 1.6 * (1 - min(1.0, open_(g)[0])))
    slider = Kit().box((0.46, 0.34, 0.006), (0, 0, 0), Q.fabric(f"{name}_slider", (0.05, 0.05, 0.055), 200)).ob(f"{name}_slider")
    S.move(slider, lambda g: chute(g) @ Matrix.Translation((0, 0, lerp(4.3, 1.05, K.st((open_(g)[0] - 0.1) / 0.9)))))
    return out


def c16(S):
    f = lambda w, n=1: S.f("C16", w, n)  # noqa: E731
    a = f(0.0)
    root = drifting(S, lambda g: 78 + 5 * moves.wob(g / 9, 3), lambda g: 5 * moves.wob(g / 8, 4))
    knob = Vector((-0.165, -0.245, 1.085))                                         # tay cầm bung dù trên đai ngực phải
    grab, yank = f("parachute") - 7, f("parachute") + 5
    reach = path([(a - 3, (-0.52, -0.08, 1.16)), (grab - 14, (-0.50, -0.14, 1.14)), (grab, tuple(knob + Vector((-0.075, -0.035, -0.045)))), (yank, tuple(knob + Vector((-0.08, -0.045, -0.05)))), (yank + 6, (-0.44, -0.33, 1.26)), (yank + 30, (-0.52, -0.25, 1.30))])
    grip_ = lambda g: ease(g, grab - 5, grab)  # noqa: E731
    buf = lambda g, i: 0.020 * math.sin(g * 2.6 + i) * lerp(0.4, 1.0, ease(g, a, f("slowed")))  # noqa: E731
    base = bulky({**moves.STAND, **FLY, **{k: v for k, v in moves_core._belly().items() if k[:2] == "ft"}, "haL": (0.56, -0.02, 1.20), "hadL": (0.7, -0.3, 0.5), "hapL": (0, -1, -0.2), "look": (0.1, -3, 3.0)})
    drv = {"haR": lambda g: (1.0, [q + buf(g, i) * (1 - grip_(g)) for i, q in enumerate(reach(g))]), "hadR": lambda g: (1.0, list(Vector((-0.6, -0.3, 0.4)).lerp(Vector((0.80, -0.30, 0.45)), grip_(g)))), "hapR": lambda g: (1.0, list(Vector((0, -1, -0.2)).lerp(Vector((0.25, 0.95, 0.1)), grip_(g)))),
           "curlR": lambda g: (1.0, 0.2 + 0.7 * grip_(g)), "+haL": lambda g: (1.0, [buf(g, i + 3) for i in range(3)]), "+ftR": lambda g: (1.0, [buf(g, i + 5) for i in range(3)]), "+ftL": lambda g: (1.0, [buf(g, i + 8) for i in range(3)])}
    S.person("man", look=SUIT, base=base, drive=drv, keys=[(grab - 16, {"look": (-0.4, -1.4, 0.9)}, 10)], root=root)
    S.track("man", lambda _g: Vector((0, 0, 0)))
    S.track("knob", lambda g: S.bone("man", "chest", g) @ knob)
    if S.ghost:
        return
    K.air(S, K.fell([(a - 5, 95.0), (f("slowed"), 70.0), (f("down"), 58.0), (f("did"), 56.0)], 0), light=-0.35)
    white(S)
    K.flutter(S, "man", 1.0, on=lambda g: lerp(0.2, 1.5, ease(g, a, f("slowed"))), cheeks=0)
    grow = lambda g: ease(g, f("thicker") - 6, f("slowed"))  # noqa: E731
    run = K.fell([(a - 60, 5.0), (f("did") + 5, 5.0)])
    lines = [[p + Vector((0, -0.25, -0.05)) for p in ln] for ln in K.around(0.46, wide=1.6, rings=3, spokes=15, lo=-2.0, hi=1.8, squash=(1.0, 1.2))]
    K.parcels(S, "rush", K.rush(lines, 190, run, on=lambda g, i: 1.0 if i < 5 else ease(g, a + 26 * i / 190, a + 26 * i / 190 + 7)), 0.023)
    K.ribbons(S, "wind", [[Vector((p.x * 1.12, p.y * 1.1 - 0.02, p.z)) for p in ln] for ln in lines[::2]], run, on=lambda g: 0.60 * grow(g), w=0.0030, gap=0.7)
    ring = [knob + Vector((0.034 * math.cos(t) - 0.02, -0.012, 0.034 * math.sin(t) - 0.018)) for t in np.linspace(0, math.tau, 24)]
    steel, red = col("dring", (0.70, 0.70, 0.72), rough=0.2, metal=1.0), col("handle_red", (0.60, 0.035, 0.02), rough=0.45)
    k = Kit().tube(ring, 0.0062, steel, n=10).box((0.036, 0.014, 0.024), knob + Vector((0.026, -0.004, 0.008)), red, 0.004)
    pull = path([(yank, 0.0), (yank + 6, 0.24), (yank + 30, 0.30)])
    out = path([(yank, (0, 0, 0)), (yank + 6, (-0.27, -0.09, 0.17)), (yank + 30, (-0.35, -0.02, 0.21))])
    S.move(k.ob("dring"), lambda g: S.bone("man", "chest", g) @ Matrix.Translation(out(g)))
    S.move(Kit().tube([(0, 0, 0), (0, 0, 1)], 0.0022, steel, n=6).ob("ripcord"), lambda g: (lambda m, p, q: Matrix.Translation(m @ p) @ Vector((0, 0, 1)).rotation_difference(m @ q - m @ p).to_matrix().to_4x4() @ Matrix.Diagonal((1, 1, max(1e-3, (q - p).length), 1)))(S.bone("man", "chest", g), knob + Vector((0.03, 0.01, 0.01)), knob + Vector((0.03, 0.01, 0.01)) + out(g) + Vector((0, 0, 0.0001 + 0 * pull(g)))), scale=True)
    K.face_light((-1.3, -1.3, -0.9), (0, -0.5, 0), 11, 0.7)


def opening(S, who, look, a, b, *, size=1.0, colors=(), swing=10.0, light=0.0, speed=(56.0, 9.0), base=0.0):
    """Dù bung trên đầu một người, máy ở cùng một chỗ cho cả hai người (nối hình)."""
    burst = bloom(a, b)
    deg = lambda g: swing * math.exp(-max(0, g - b) / 26) * math.cos((g - b) / 30 * math.tau * 0.42) * ease(g, a, b)  # noqa: E731
    drop = path([(a - 4, 0.55), (a + 4, 0.5), (b, -0.10), (b + 6, 0.04), (b + 40, 0.0)])
    chute, root = pendulum(lambda g: Vector((0, 0, drop(g))), deg, size)
    kick = lambda g: math.exp(-max(0.0, g - lerp(a, b, 0.7)) / 6) * (g >= lerp(a, b, 0.7)) * math.sin(min(math.pi, (g - lerp(a, b, 0.7)) * 0.5))  # noqa: E731
    face = {} if who == "man" else mood("strain", 0.8)
    S.person(who, look=look, size=size, base=hang(haR=(-0.40, -0.20, 1.60), haL=(0.40, -0.20, 1.60), curlR=0.3, curlL=0.3, look=(0, -2.6, 2.6), **face), keys=[(b - 4, {**{k: hang()[k] for k in ("haR", "haL", "curlR", "curlL")}, **({} if who == "man" else mood("relief", 1.0))}, 14)],
             drive={"+ftR": lambda g: (1.0, (0, -0.16 * kick(g), 0.05 * kick(g))), "+ftL": lambda g: (1.0, (0, -0.10 * kick(g), 0.04 * kick(g))), "+headr": lambda g: (1.0, (10 * kick(g), 0, 0))}, root=root)
    S.track("man", lambda _g: Vector((0, 0, 0)))
    if S.ghost:
        return
    K.air(S, K.fell([(a - 6, speed[0]), (a + 3, speed[0]), (b, speed[1]), (b + 40, 6.0)], base), light=light)
    canopy(S, chute, burst, *colors, k=1.0)


def c16white(S):
    a, b = S.f("C16", "did") - 4, S.f("C16", 1.0) - 8                              # vòm phình suốt hơn một giây: người chậm dần, không khựng
    opening(S, "man", SUIT, a - 6, b, colors=((0.62, 0.61, 0.58), (0.55, 0.06, 0.03)), light=-0.25)
    if not S.ghost:
        white(S)


def c16ava(S):
    a, b = S.f("C16", "did") - 4, S.f("C16", 1.0) - 8
    opening(S, "ava", AVA, a - 6, b, size=SIZE, light=0.0, base=120)
    if not S.ghost:
        K.dress(S, "ava", tail=True, on=lambda g: lerp(1.2, 0.25, ease(g, a, b)))
        K.face_light((0.9, -1.8, -0.9), (0, 0, 0.1), 12)


STAGES = {"c13": c13, "c14": c14, "c14b": c14b, "c15": c15, "c16": c16, "c16white": c16white, "c16ava": c16ava}
