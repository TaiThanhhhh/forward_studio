"""Lên khỏi hố trong phim `icefall`: trườn sấp (C13), nằm im (C14), lăn rồi bò (C16), và phương án giữ tay trên băng (C17–C18)."""
import math

import beats
import belly_body as B
import belly_water as W
import events
import icefall_air as A
import icefall_beasts as Z
import icefall_kit as K
import icefall_man as H
import moves
import numpy as np
import places_kit as P
import props as Q
import rig as R
from icefall_edge import BITE
from icefall_lake import floes, hat, icy, lit
from mathutils import Matrix, Vector

LOW = 0.215                                                                        # giữa ngực cách mặt băng bao nhiêu khi nằm sấp (áo dày + tuyết)
DONE = -2.05                                                                       # ngực dừng ở đâu sau khi trườn hết cả người lên


def grips(rows, lift=0.10):
    """Đường tay khi trườn: [(khung đặt, khung nhấc, x, y)] — đứng yên trên băng lúc kéo, rồi nhấc vòng lên phía trước."""
    pts = []
    for f0, f1, x, y in rows:
        if pts:
            g = pts[-1][0]
            p = pts[-1][1]
            pts.append(((g + f0) / 2, ((p[0] + x) / 2 * 1.12, (p[1] + y) / 2, 0.05 + lift)))
        pts += [(f0, (x, y, 0.108)), (f1, (x, y, 0.108))]
    return B.path(pts)


# ================================================================ C13: vừa đạp vừa kéo, trườn lên như hải cẩu
def slide(S):
    f0, pull, go, out, end = S.f("C13", 0), S.f("C13", "pull"), S.f("C13", "slide"), S.f("C13", "belly"), S.f("C14", 0)
    f0 = f0 - 2
    y = B.path([(f0 - 6, -0.30), (pull - 6, -0.36), (pull + 7, -0.66), (go - 6, -0.74), (go + 8, -1.16), (go + 18, -1.27), (out - 2, -1.66), (out + 14, -1.90), (end + 90, DONE)])
    z = B.path([(f0 - 6, -0.085), (pull - 6, -0.075), (pull + 7, 0.145), (go - 6, 0.225), (go + 8, 0.235), (go + 18, 0.220), (out, LOW + 0.008), (out + 14, LOW), (end + 90, LOW)])
    pitch = B.path([(f0 - 6, 80), (pull - 6, 76), (pull + 7, 64), (go - 6, 68), (go + 8, 80), (go + 18, 84), (out, 87.5), (end + 90, 88)])
    hands = {"R": {"at": grips([(f0 - 8, pull + 6, -0.32, -0.96), (go - 8, go + 14, -0.34, -1.36), (go + 26, out + 4, -0.35, -1.84), (out + 16, end + 90, -0.38, -2.42)])},
             "L": {"at": grips([(f0 - 8, pull + 14, 0.32, -0.98), (go, go + 24, 0.34, -1.52), (out - 8, out + 12, 0.35, -2.10), (out + 24, end + 90, 0.38, -2.50)])}}
    for q, x in H.SIDES.items():
        hands[q] |= {"out": 1.0, "down": (x, 0.25, 0.10), "curl": 0.35, "had": (-x * 0.30, -0.95, 0.0)}
    amp = lambda g: 0.21 - 0.15 * beats.ease((g - go - 6) / 40) - 0.05 * beats.ease((g - out) / 20)  # noqa: E731
    sway = lambda g: 5.0 * math.sin((g - f0) * 0.16) * (1 - beats.ease((g - out) / 20))  # noqa: E731   — người uốn qua lại khi kéo từng tay
    m = H.body(lambda g: Vector((0.02 * math.sin((g - f0) * 0.16), y(g), z(g))), pitch, yaw=sway, turned=True, hands=hands, look=lambda g: (0.05, y(g) - 2.6, 0.26), quake=0.3, gasp=(0.5, 1.4),
               legs=H.flutter(amp, 0.58, back=lambda g: 0.10 - 0.05 * beats.ease((g - go) / 50), bend=lambda g: 0.10 * (1 - beats.ease((g - go) / 40)), point=62.0), arch=lambda g: 15 * (1 - beats.ease((g - go) / 50)) + 2)
    H.hero(S, m, [(f0, moves.mood("strain", 1.0), 2), (go + 24, moves.mood("effort", 1.0), 8), (out + 14, moves.mood("tired", 0.8, jaw=0.4), 12)])
    sp = events.happen(S, "splash", pull - 2, H.TURN @ Vector((0.05, 0.30, K.WATER)), 1.0)
    S.track("man", lambda g: S.joint("man", "chest", g))
    S.track("head", lambda g: S.joint("man", "head", g))
    S.track("glide", lambda g: H.TURN @ Vector((0, B.path([(f0, -0.62), (end, -1.75)])(g), 0.12)))
    if S.ghost:
        return
    wave = A.splash(S, sp, (0.25, 0.30), speed=3.0, n=1600)
    churn = lambda X, Y, g: 0.020 * np.sin(X * 17 + g * 0.5) * np.sin(Y * 14 - g * 0.62) * np.exp(-((X / 0.35) ** 2) - ((Y - 0.55) / 0.45) ** 2) * (1 - beats.ease((g - go) / 50))  # noqa: E731
    K.lake(S, "day", bite=BITE, waves=(wave, churn), calm=0.006)
    flood(S, go - 16, out + 10)
    floes(S, [(0.60, 0.30, 0.30, 0.4, 2), (-0.58, 0.42, 0.34, 1.9, 5), (-0.50, -0.02, 0.24, 0.6, 8)], kick=lambda g: 3 * (1 - beats.ease((g - go) / 50)))
    K.cracks(S, "crack_lip", (0.02, 1.58), f0 - 300, n=5, far=1.2, grow=9, wide=0.0040, arc=(0.0, math.pi), seed=9)
    H.wet(S)
    icy(S)
    A.breath(S, A.panting(f0 + 6, end, 22, 18), strength=0.36)
    A.veil(S, "C13", "in", "water", (0, -1))
    lit(S, "day", (0, 2.2, 0.2), (2.2, 4.8, 1.7))


def flood(S, f0, f1, at=(0.0, 1.75), long=1.5, wide=0.62):
    """Nước theo người trào lên mặt băng thành vũng mỏng loang dần."""
    n, k = 96, 10
    a = np.arange(n) / n * math.tau
    lump = 1 + 0.30 * (P.fbm(np.cos(a) * 2 + 4, np.sin(a) * 2, 5, 4) - 0.5) * 2

    def fn(g):
        u = beats.ease((g - f0) / (f1 - f0))
        co = []
        for j in range(k):
            r = (j / (k - 1)) * (0.02 + 0.98 * u)
            co.append(np.stack([at[0] + np.cos(a) * r * wide * lump, at[1] - 0.25 + (np.sin(a) * 0.5 + 0.35 * u) * r * long * lump, np.full(n, 0.0035 * (u > 0) * (1 - (j / (k - 1)) ** 6) - 0.002)], 1))
        return np.concatenate(co)
    m = R.solid("water_film", (0.030, 0.085, 0.095), rough=0.03, coat=1.0, alpha=0.62)
    W.morph(S, "water_film", fn, W.grid_faces(k, n, True)[:, ::-1], m)


def seal(S):
    """Cùng khung hình, cùng hướng: con hải cẩu trườn lên tảng băng trôi giữa biển xanh."""
    f0, end = S.f("C13", "like"), S.f("C14", 0)
    hop = lambda g: (g - f0 + 14) / 17.0  # noqa: E731
    along = lambda g: 0.98 - 0.62 * (hop(g) - 0.16 * math.sin(math.tau * hop(g)))  # noqa: E731
    up = lambda g: B.path([(f0 - 14, -0.30), (f0 + 2, -0.02), (f0 + 12, 0.0), (end, 0.0)])(g)  # noqa: E731
    nose = lambda g: math.radians(B.path([(f0 - 14, 26), (f0 + 2, 15), (f0 + 14, 1), (end, 0)])(g))  # noqa: E731
    root = lambda g: Matrix.Translation((0, along(g), up(g) + 0.02 * max(0.0, math.sin(math.tau * hop(g))))) @ Matrix.Rotation(-nose(g), 4, "X")  # noqa: E731
    S.track("seal", lambda g: root(g) @ Vector((0, -0.35, 0.22)))
    S.track("seal_eye", lambda g: root(g) @ Vector((0, -0.80, 0.25)))
    if S.ghost:
        return
    P.begin(S, far=900, exposure=0.0)
    P.dome(S, sun=(-46, 30), nishita=0.10, air=(0.60, 0.78, 0.95), sunny=(1.4, 1.4, 1.3), clouds=0.45)
    ice = Q.grain("floe_snow", (0.62, 0.70, 0.80), (0.90, 0.93, 0.97), scale=5, bump=0.6, dist=0.02, rough=0.8)
    n, k_ = 260, Q.Kit()
    a = np.arange(n) / n * math.tau
    far = 2.6 + 0.55 * (P.fbm(np.cos(a) * 2, np.sin(a) * 2, 7, 4) - 0.5) * 2
    lip = np.stack([np.cos(a) * far * 1.15, -1.75 + np.sin(a) * far], 1)
    c = np.array((0, -1.75))
    ring = lambda r, z: np.column_stack([c + (lip - c) * np.broadcast_to(r, n)[:, None], np.broadcast_to(z, n)])  # noqa: E731
    bump = lambda r: 0.05 * (P.fbm(np.cos(a) * r * 3, np.sin(a) * r * 3, 3, 4) - 0.5) * np.clip(r * 1.0, 0, 1)  # noqa: E731
    top = [ring(r, (-0.012 + bump(r)) * (r > 0.45)) for r in (0.001, 0.2, 0.4, 0.6, 0.75, 0.88, 0.96)] + [ring(1.0, -0.03)]
    k_.add(np.concatenate(top).tolist(), W.grid_faces(len(top), n, True)[:, ::-1].tolist(), ice)
    wall = [ring(1.0, -0.03)] + [ring(1 + 0.012 * (P.fbm(a * 9, a * 0 + j, 4, 3) - 0.5) * 4 - 0.03 * j, -0.03 - 0.08 * j) for j in range(1, 6)]
    k_.add(np.concatenate(wall).tolist(), W.grid_faces(len(wall), n, True)[:, ::-1].tolist(), K.cut_mat(), smooth=False)
    k_.ob("floe_ice")
    sea = Q.grain("polar_water", (0.004, 0.038, 0.066), (0.010, 0.070, 0.105), scale=3.5, bump=0.5, dist=0.05, rough=0.07)
    ax = P.spread(4, 0.08, 400, 1.25)
    X, Y = np.meshgrid(ax, ax)
    P.field("water_sea", ax, ax, -0.20 + 0.03 * np.sin(X * 2.1 + Y) * np.sin(Y * 2.7), sea)
    for i, (x, y, s) in enumerate(((-5, -9, 2.0), (6, -13, 3.0), (-9, 6, 2.4), (3.5, 9, 1.6), (12, -3, 3.2), (-14, -16, 4.0))):
        fl = K.slab(f"pack{i}", (s * 1.6, s * 1.2), i + 20, 0.5)
        fl.location = (x, y, -0.05)
    wave = lambda g, i: 0.20 * math.sin(math.tau * (hop(g) - 0.17 * i)) * (0.5 if i == 0 else 1)  # noqa: E731
    Z.seal(S, root, wave)
    sp = events.happen(S, "splash", f0 - 4, Vector((0, 0.95, -0.18)), 0.8)
    rim, out = W.oval(0, 0.95, 0.34, 0.26, -0.20, 120)
    t = lambda g: (g - sp.f) / 30  # noqa: E731
    _o, at, _f = W.crown(S, "spray_seal", rim, out, t, W.spray_mat("spray_s"), speed=2.6, rise=0.9, life=0.10, ages=20, ragged=0.5, z0=-0.22)
    W.shower(S, "spray_seal_drops", at, rim, out, t, W.drop_mat("drops_s"), 900, life=0.10, r=(0.002, 0.010), spread=0.3, z0=-0.2)
    sp.done |= {"matter", "surface"}
    P.sunlight((-46, 30), 3.4, (1.0, 0.95, 0.86), 0.9)
    P.haze(S, 30, 260)


# ================================================================ C14: vừa nhổm gối, vết nứt chạy ngay dưới
def prone(S):
    f0, but, dont, up, end = S.f("C14", 0), S.f("C14", "but"), S.f("C14", "dont"), S.f("C14", "stand"), S.f("C15", 0)
    f0 = f0 - 2
    rise = lambda g: beats.ease((g - but + 2) / 16) * (1 - 0.72 * beats.ease((g - up - 5) / 12))  # noqa: E731
    hands = {"R": {"at": B.path([(f0 - 8, (-0.36, -2.42, 0.108)), (but, (-0.36, -2.42, 0.108)), (but + 9, (-0.36, -2.24, 0.18)), (but + 17, (-0.36, -2.05, 0.110)), (end + 8, (-0.36, -2.05, 0.110))])}, "L": {"at": B.path([(f0 - 8, (0.36, -2.50, 0.108)), (but + 6, (0.36, -2.50, 0.108)), (but + 15, (0.36, -2.30, 0.17)), (but + 23, (0.36, -2.10, 0.110)), (end + 8, (0.36, -2.10, 0.110))])}}
    for q, x in H.SIDES.items():
        hands[q] |= {"out": 1.0, "down": (x, 0.3, 0.1), "curl": 0.16, "had": (-x * 0.25, -0.95, 0.0)}
    knee = (-0.32, 0.05, 0.475)

    def legs(g, x):
        p, e = (Vector((0.12, 0.06 - 0.10 * rise(g), 0.185)), (64, -12, 0))
        if x < 0:
            w = rise(g)
            return Vector((-0.11, 0.06, 0.185)).lerp(Vector(knee), w), (64, 12 + 40 * w, 0)
        return p, e
    m = H.body(lambda g: Vector((0.0, DONE + 0.05 * rise(g), LOW + 0.23 * rise(g) + 0.006 * math.sin(g * 0.5))), lambda g: 88 - 11 * rise(g), turned=True, hands=hands, legs=legs, quake=0.4, gasp=(0.48, 1.3),
               look=lambda g: (0.25 - 0.7 * beats.ease((g - up - 2) / 8), DONE - 2.2 + 1.5 * beats.ease((g - up - 2) / 8), 0.30 - 0.24 * beats.ease((g - up - 2) / 8)), arch=lambda g: 3 + 8 * rise(g))
    ck = events.happen(S, "crack", up - 2, lambda g: Vector((*S.joint("man", "kneeR", up - 2).xy, 0.0)), 0.8)
    m = events.struck(m, ck, (0, 0.1, -0.5))
    H.hero(S, m, [(f0, moves.mood("tired", 0.9, jaw=0.45), 2), (but + 4, moves.mood("effort", 0.9), 8), (up, moves.mood("fear", 1.0), 4)])
    S.track("man", lambda g: S.joint("man", "chest", g))
    S.track("head", lambda g: S.joint("man", "head", g))
    S.track("knee", lambda g: Vector((*S.joint("man", "kneeR", dont).xy, 0.05)))
    if S.ghost:
        return
    K.lake(S, "day", bite=BITE)
    flood(S, f0 - 200, f0 - 150)
    k = S.joint("man", "kneeR", up - 2)
    K.cracks(S, "crack_knee", (k.x, k.y), up - 3, n=8, far=1.9, grow=8, wide=0.0060, seed=12, z=0.0045)
    events.puff(S, "chips", ck, (0.80, 0.88, 0.92), n=240, r=(0.0006, 0.0040), wide=0.10, up=0.8, floor=0.0)
    floes(S, [(0.60, 0.30, 0.30, 0.4, 2), (-0.58, 0.42, 0.34, 1.9, 5)])
    H.wet(S)
    icy(S)
    A.breath(S, A.panting(f0 + 2, end, 13, 15), strength=0.42, to=(0.02, -0.40, 0.14))
    lit(S, "day", (0, 3.05, 0.25), (2.0, 5.4, 1.7))


# ================================================================ C17: không lên được thì đặt tay lên băng và nằm yên
def hold(S):
    f0, lay, ice, still, end = S.f("C17", 0), S.f("C17", "lay"), S.f("C17", "ice"), S.f("C17", "keep"), S.f("C18", 0)
    hands = {}
    for q, x in H.SIDES.items():
        t0 = lay - 6 + (9 if x > 0 else 0)
        hands[q] = {"at": B.path([(f0 - 8, (x * 0.27, -0.84, 0.048)), (t0, (x * 0.27, -0.84, 0.048)), (t0 + 12, (x * 0.24, -1.02, 0.15)), (ice + (8 if x > 0 else 0), (x * 0.17, -1.14, 0.050)), (end + 8, (x * 0.17, -1.14, 0.050))]), "out": 0.5, "curl": 0.14, "had": (-x * 0.12, -0.99, 0.0)}
    rest_ = lambda g: beats.ease((g - ice) / 26)  # noqa: E731
    hush = lambda g: 1 - 0.75 * beats.ease((g - still) / 20)  # noqa: E731
    m = H.body(B.path([(f0 - 8, (0, -0.24, -0.11)), (lay - 8, (0, -0.24, -0.13)), (ice - 6, (0, -0.40, -0.01)), (ice + 20, (0, -0.44, 0.005)), (end + 8, (0, -0.44, 0.003))]), B.path([(f0 - 8, 14), (lay - 8, 16), (ice, 44), (ice + 24, 50), (end + 8, 50)]),
               turned=True, hands=hands, legs=H.flutter(lambda g: 0.11 * (1 - 0.8 * rest_(g)), 0.13), quake=lambda g: 0.8 * hush(g), gasp=(0.15, 1.6), look=lambda g: (0.05 + 0.35 * rest_(g), -2.4, 0.22 - 0.32 * rest_(g)))
    m = m.plus({"+headr": lambda g: (rest_(g), (10, 8, 22))})                       # nghiêng má lên tay áo
    H.hero(S, m, [(f0 - 4, moves.mood("tired", 1.0), 2), (lay, moves.mood("effort", 0.7), 10), (ice + 6, moves.mood("tired", 1.0, shut=0.55, jaw=0.1), 14)])
    S.track("man", lambda g: H.TURN @ Vector((0, -0.62, 0.16)))
    S.track("head", lambda g: S.joint("man", "head", g))
    S.track("cuff", lambda g: S.bone("man", "foreL", g) @ moves.J["elL"].lerp(moves.J["wrL"], 0.62))
    if S.ghost:
        return
    K.lake(S, "dusk", bite=BITE)
    P.snow(S, (5, 4.5, 4), 420, 0.55, (0, 1.2, 1.8), 0.0050, 2)
    hat(S, lambda g: (-0.50, 0.10, K.WATER + 0.03 + 0.004 * math.sin(g * 0.15)))
    floes(S, [(0.55, 0.10, 0.30, 0.4, 2), (-0.52, 0.55, 0.30, 1.9, 5)], rate=0.5)
    H.wet(S)
    icy(S)
    A.breath(S, A.panting(f0 + 6, end, 40, 52), dur=46, strength=0.34)
    A.veil(S, "C17", "in", "dusk")
    lit(S, "dusk", (0, 1.25, 0.30), (-1.9, 3.3, 1.3), 20, (0.74, 0.72, 1.0), haze=(8, 90))


STAGES = {"slide": slide, "seal": seal, "prone": prone, "hold": hold}
