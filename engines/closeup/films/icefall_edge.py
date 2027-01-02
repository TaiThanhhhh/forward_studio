"""Mép sau của hố trong phim `icefall`: quay lại phía dấu chân (C09–C10), thử leo thẳng rồi vỡ băng (C11)."""
import math

import beats
import belly_body as B
import events
import icefall_air as A
import icefall_kit as K
import icefall_man as H
import moves
from icefall_lake import floes, hat, icy, lit
from mathutils import Matrix, Vector

BITE = 0.24                                                                        # băng vỡ thêm bao sâu khi leo thẳng
YARD = (1.9, 3.6, 1.7)                                                             # đèn mềm phía bờ, chiếu vào mặt người đã quay lại


# ================================================================ C09 (nửa sau) + C10: ngón tay không khép nổi, rồi xoay người
def turn(S):
    f9, stop, f10, end = S.f("C09", "stop"), S.f("C09", "listening"), S.f("C10", 0), S.f("C11", 0)
    a, b = S.f("C10", "turn") - 2, S.f("C10", "behind") + 4
    go = lambda g, lag=0.0: beats.ease((g - a - lag) / (b - a))  # noqa: E731
    yaw = lambda g: 180.0 * go(g)  # noqa: E731
    ctr = B.path([(f9 - 30, (0, -0.20, -0.10)), (a, (0, -0.20, -0.10)), ((a + b) / 2, (0.02, 0.34, -0.16)), (b + 2, (0, 0.97, -0.10)), (end + 40, (0, 0.985, -0.10))])
    rows = {"R": [(a - 2, (-0.27, -0.80, 0.047)), (a + 12, (-0.34, -0.50, 0.13)), (a + 0.38 * (b - a), (0.30, -0.24, -0.02)), (a + 0.66 * (b - a), (0.74, 0.62, 0.02)), (b - 4, (0.44, 1.36, 0.22)), (b + 7, (0.27, 1.62, 0.047))],
            "L": [(a - 2, (0.27, -0.80, 0.047)), (a + 8, (0.46, -0.42, 0.11)), (a + 0.40 * (b - a), (0.56, 0.50, -0.03)), (a + 0.66 * (b - a), (0.10, 1.00, 0.04)), (b - 9, (-0.20, 1.40, 0.21)), (b + 1, (-0.27, 1.62, 0.047))]}
    spin = lambda g, v: Matrix.Rotation(math.radians(yaw(g)), 3, "Z") @ Vector(v)  # noqa: E731

    def curl(g):                                                                   # cố nắm lại: nhích từng nấc, run, rồi bung ra
        u = beats.ease((g - f9 - 2) / 20) * 0.30 + beats.ease((g - stop + 4) / 14) * 0.16 - beats.ease((g - stop - 14) / 14) * 0.30
        return 0.20 + u + 0.018 * math.sin(g * 1.7) * (g < f10)
    hands = {}
    for q, x in H.SIDES.items():
        p = B.path(rows[q])
        hands[q] = {"at": p, "had": lambda g, x=x: spin(g, (-x * 0.45, -0.9, -0.02 + 0.25 * math.sin(math.pi * go(g)))), "curl": curl if q == "R" else 0.22, "down": (x * 0.9, 0.2, -0.4)}
    eye = B.path([(f9 - 30, (-0.35, -1.0, 0.02)), (f10 - 2, (-0.30, -1.1, 0.05)), (a + 10, (2.4, -0.6, 0.30)), (a + 0.45 * (b - a), (2.0, 2.6, 0.35)), (b - 4, (0.1, 4.6, 0.30)), (end, (0.05, 4.8, 0.25))])
    m = H.body(ctr, lambda g: 11 - 5 * math.sin(math.pi * go(g)), yaw=yaw, hands=hands, look=eye, legs=H.flutter(lambda g: 0.11 + 0.07 * math.sin(math.pi * go(g)), 0.17), quake=0.7, gasp=(0.16, 2.2))
    H.hero(S, m, [(f9 - 30, moves.mood("worry", 0.9), 2), (f10 + 4, moves.mood("focus", 0.8), 10), (S.f("C10", "ice"), moves.mood("surprise", 0.35, jaw=0.12), 10), (S.f("C10", "held"), moves.mood("focus", 0.9), 10)])
    S.track("hand", lambda g: S.bone("man", "handR", g) @ moves.J["haR"])
    S.track("man", lambda g: Vector(ctr(g)) + Vector((0, 0, 0.32)))
    S.track("lip", lambda _g: Vector((0.0, 1.22, -0.04)))
    if S.ghost:
        return
    import numpy as np  # noqa: PLC0415

    def wash(X, Y, g):                                                             # nước xoáy theo thân người đang xoay
        c = ctr(g)
        d = np.hypot(X - c[0], Y - c[1])
        k = math.sin(math.pi * go(g)) + 0.15
        return 0.013 * k * np.sin(d * 24 - g * 0.55) * np.exp(-d * 2.2)
    K.lake(S, "day", waves=(wash,), calm=0.005)
    floes(S, [(0.56, 0.15, 0.26, 0.4, 2), (-0.56, 0.62, 0.28, 1.9, 5)], kick=lambda g: 2.5 * math.sin(math.pi * go(g)))
    hat(S, lambda g: (-0.52, 0.20, K.WATER + 0.03 + 0.005 * math.sin(g * 0.17)))
    H.wet(S)
    icy(S)
    A.breath(S, A.panting(f9 - 20, end, 34, 30), dur=36, strength=0.36)
    face = (0, 1.05, 0.28)
    lit(S, "day", face, YARD)


# ================================================================ C11: chống tay leo thẳng lên → mép băng gãy, rơi lại
def climb(S):
    f0, up, hit, end = S.f("C11", 0), S.f("C11", "climb"), S.f("C11", "straight"), S.f("C12", 0)
    z = B.path([(f0 - 8, -0.10), (f0 + 6, -0.165), (up - 8, -0.150), (up + 2, 0.02), (hit - 5, 0.155), (hit, 0.165), (hit + 5, 0.02), (hit + 11, -0.235), (hit + 22, -0.145), (end + 6, -0.17)])
    y = B.path([(f0 - 8, -0.255), (up - 8, -0.225), (up + 2, -0.27), (hit, -0.31), (hit + 11, 0.08), (end + 6, 0.18)])
    pitch = B.path([(f0 - 8, 11), (up - 8, 15), (hit, 27), (hit + 9, 2), (hit + 24, 7), (end + 6, 8)])
    fall = lambda g: beats.ease((g - hit) / 8)  # noqa: E731
    hands = {}
    for q, x in H.SIDES.items():
        on = B.path([(f0 - 8, (x * 0.27, -0.885, 0.074)), (f0 + 4, (x * 0.27, -0.80, 0.13)), (f0 + 15, (x * 0.29, -0.665, 0.074)), (hit, (x * 0.29, -0.665, 0.074)), (hit + 6, (x * 0.38, -0.44, 0.16)), (hit + 14, (x * 0.36, -0.18, 0.06)), (hit + 26, (x * 0.32, -0.10, 0.02)), (end + 6, (x * 0.32, -0.06, 0.02))])
        hands[q] = {"at": on, "had": lambda g, x=x: (-x * (0.45 - 0.9 * fall(g)), -0.9 + 0.3 * fall(g), 0.35 * fall(g)), "out": 0.9, "down": (x * 1.0, 0.35, 0.10), "curl": lambda g: 0.10 + 0.25 * fall(g)}
    ck = events.happen(S, "crack", hit - 1, H.TURN @ Vector((0.0, -0.66, 0.0)), 1.0)
    sp = events.happen(S, "splash", hit + 9, H.TURN @ Vector((0.0, -0.10, K.WATER)), 0.9)
    m = H.body(lambda g: Vector((0, y(g), z(g))), pitch, turned=True, hands=hands, look=lambda g: (0.02, -2.4, 0.05 + 0.5 * fall(g)), legs=H.flutter(lambda g: 0.10 + 0.10 * fall(g), 0.34), quake=0.6, gasp=(0.3, 2.0), arch=lambda g: 7 * beats.ease((g - up) / 16) * (1 - fall(g)))
    m = events.struck(m, sp, (0, -0.4, 1))
    H.hero(S, m, [(f0 - 6, moves.mood("focus", 0.9), 2), (up - 8, moves.mood("strain", 1.0), 8), (hit, moves.mood("panic", 1.0), 4), (hit + 11, moves.mood("wince", 1.0), 4), (hit + 24, moves.mood("pain", 0.6, jaw=0.35), 8)])
    S.track("lip", lambda _g: Vector((0.0, 1.22, -0.04)))
    S.track("man", lambda g: S.joint("man", "chest", g))
    if S.ghost:
        return
    wave = A.splash(S, sp, (0.30, 0.25), speed=2.9, n=1300)
    K.lake(S, "day", bite=BITE, waves=(wave, events.ripples(ck, size=0.014)), calm=0.005)
    slab, c = K.chunk(BITE)

    def tip(g):                                                                    # mảng mép băng bập xuống, lật úp, rồi chòng chành trên mặt nước
        t = g - hit
        if t <= 0:
            return Matrix.Translation((0, 0, -0.001))
        a = math.radians(-183) * beats.ease(t / 24) + 0.16 * math.sin(t * 0.30) * math.exp(-t / 26)
        down = -0.10 * beats.ease(t / 7) + 0.045 * beats.ring(t - 7, 1.1, 14)
        back = Vector((0.30 * beats.ease(t / 34), -0.22 * beats.ease(t / 30), down - 0.050 * beats.ease((t - 10) / 14)))
        return Matrix.Translation(c + back + Vector((0, 0, 0.004 * math.sin(t * 0.2)))) @ Matrix.Rotation(0.7 * beats.ease(t / 40), 4, "Z") @ Matrix.Rotation(a, 4, "X") @ Matrix.Translation(-c)
    S.move(slab, tip)
    K.cracks(S, "crack_lip", (0.02, 1.34), hit - 5, n=7, far=1.15, grow=9, wide=0.0030, arc=(-0.1, math.pi + 0.1), seed=9)
    events.puff(S, "chips", ck, (0.80, 0.88, 0.92), n=420, r=(0.0006, 0.0060), wide=0.16, up=1.3, floor=0.0)
    floes(S, [(0.56, 0.15, 0.26, 0.4, 2), (-0.56, 0.42, 0.28, 1.9, 5)], kick=lambda g: 3 * math.exp(-max(0, g - hit - 9) / 20) * (g > hit + 8))
    H.wet(S)
    A.breath(S, [f0 + 8, hit + 20, hit + 34], strength=0.40)
    lit(S, "day", (0, 1.05, 0.30), YARD)


STAGES = {"turn": turn, "climb": climb}
