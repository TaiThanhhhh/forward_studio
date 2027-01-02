"""Năm 2002 (C13): hai nhà toán học vẽ đường cong của roi lên bảng phấn, chiếc roi thật vừa mua nằm trên bàn."""
import math

import beats
import belly_water as BW
import bpy
import hammer_kit as H
import moves
import numpy as np
import places
import places_kit as P
import real
import whip_kit as W
from mathutils import Matrix, Vector
from props import Kit, col, grain

IVO = {"build": "man", "skin": "#d6a884", "hair": "#3b2a1d", "hairdo": "curly", "top": "sweater:#2f5a63", "bottom": "jeans:#333c4a", "shoes": "runners:#8a8578", "face": 9}
SAM = {"build": "man", "skin": "#8a5c40", "hair": "#14100d", "hairdo": "short", "beard": True, "top": "shirt_rolled:#b8783a", "bottom": "trousers:#3d3a36", "shoes": "boots:#33241a", "glasses": "#15110e", "face": 4}
BOARD = 1.8845                                                                     # mặt bảng (y)
TABLE = Vector((1.62, 0.52, 0.7625))


def curve(n=240):
    """Đường roi trên bảng: đi ra trước, gập thành vòng, quay ngược lại."""
    r, z0 = 0.105, 1.395
    lo = [(-0.30 + 0.40 * u, z0 + 0.018 * math.sin(u * 3)) for u in np.linspace(0, 1, 40)]
    turn = [(0.10 + r * math.sin(t) * 1.15, z0 + 0.003 + r - r * math.cos(t)) for t in np.linspace(0, math.pi, 40)[1:]]
    back = [(0.10 - 0.34 * u, z0 + 0.003 + 2 * r + 0.030 * math.sin(u * 2.6)) for u in np.linspace(0, 1, 30)[1:]]
    q = np.array(lo + turn + back)
    arc = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))])
    s = np.linspace(0, arc[-1], n)
    return [Vector((float(np.interp(a, arc, q[:, 0])), BOARD - 0.0015, float(np.interp(a, arc, q[:, 1])))) for a in s]


def chart(k, mx):
    """Nét phấn đã có sẵn: roi thon dần, trục, vài công thức, sóng trước vòng roi."""
    chalk, soft, gold = col("chalk", (0.74, 0.74, 0.70), rough=1.0), col("chalk_faint", (0.30, 0.33, 0.30), rough=1.0), col("chalk_yellow", (0.85, 0.58, 0.12), rough=1.0)
    at = lambda x, z: (x + 0.35, 0.0, z - 1.62)  # noqa: E731
    k.tube([at(0.55, 1.05), at(0.55, 1.62)], 0.0028, chalk, n=4, mx=mx).tube([at(0.55, 1.05), at(1.45, 1.05)], 0.0028, chalk, n=4, mx=mx)
    k.tube([at(0.57 + 0.80 * u, 1.08 + 0.46 * (math.exp(2.6 * u) - 1) / (math.exp(2.6) - 1)) for u in np.linspace(0, 1, 30)], 0.0038, gold, n=5, mx=mx)
    for s in (-1, 1):                                                              # thân roi thon dần
        k.tube([at(-2.05 + 1.1 * u, 2.05 + s * (0.045 * (1 - u) + 0.004)) for u in np.linspace(0, 1, 24)], 0.0030, chalk, n=4, mx=mx)
    k.tube([at(-2.05, 2.001), at(-2.05, 2.099)], 0.003, chalk, n=4, mx=mx)
    rnd = np.random.default_rng(12)
    for x0, z0, n in ((-2.1, 1.80, 9), (-2.1, 1.66, 7), (-2.05, 1.50, 10), (0.62, 2.10, 8), (0.62, 1.95, 11), (-0.55, 2.12, 9), (-2.0, 1.24, 8)):   # dòng tính tay
        x = x0
        for _ in range(n):
            w, c = rnd.uniform(0.018, 0.034), rnd.integers(0, 4)
            t = np.linspace(0, 1, 9)
            shape = {0: [(w * u, 0.040 * math.sin(u * math.pi) * (1 - u * 0.3)) for u in t], 1: [(w * 0.5 + w * 0.5 * math.cos(u * 5.6 + 0.5), 0.020 + 0.020 * math.sin(u * 5.6 + 0.5)) for u in t], 2: [(w * u, 0.014 + 0.010 * (u > 0.5)) for u in (0, 0.49, 0.5, 1)], 3: [(w * 0.5 + 0.006 * math.sin(u * 6), 0.055 * (1 - u) - 0.008) for u in t]}[int(c)]
            k.tube([at(x + a, z0 + b) for a, b in shape], 0.0017, chalk if rnd.random() < 0.7 else soft, n=4, mx=mx)
            x += w + 0.016


def table_whip():
    """Roi mới mua: cuộn hai vòng trên bàn, cán quay ra phía ống kính."""
    z, a = TABLE.z + 0.011, np.linspace(0.3, math.tau * 2.25, 46)
    c = Vector((TABLE.x + 0.13, TABLE.y + 0.02, 0))
    ring = [(c.x + (0.150 - 0.006 * t) * 1.25 * math.cos(-t + 2.9), c.y + (0.095 - 0.004 * t) * math.sin(-t + 2.9), z + 0.0026 * t) for t in a]
    return W.Lay([(TABLE.x - 0.36, TABLE.y - 0.085, z + 0.008), (TABLE.x - 0.24, TABLE.y - 0.070, z + 0.005), (TABLE.x - 0.12, TABLE.y - 0.045, z + 0.002), *ring], length=2.3, fat=1.35, n=2200)


def study(S):
    f = lambda w, n=1: S.f("C13", w, n)  # noqa: E731
    f0, two, say, tap, end = f(0), f("two"), f("mathematicians"), f("loop"), f("its")
    pts = curve()
    n = len(pts) - 1
    draw = lambda g: 0.40 + 0.60 * beats.ease((g - f0 + 6) / (end - f0))  # noqa: E731
    nib = lambda g: pts[int(round(min(1.0, draw(g)) * n))]  # noqa: E731
    away = lambda g: beats.ease((g - end - 2) / 16)  # noqa: E731
    bend = pts[int(n * 0.62)]
    knock = beats.stroke(tap, up=9, hold=5, down=10, hard=0.5)
    at = lambda g: nib(g) + (Vector((0.02, -0.16, -0.02)) * away(g)).lerp(bend - nib(g), knock(g))  # noqa: E731
    sam = moves.stand("curious", seed=8, at=(-0.43, 1.40, 0), yaw=156, arms=True)
    to = lambda m, v, g: tuple(m["root"](g).to_3x3().inverted() @ Vector(v))  # noqa: E731
    off = Vector((-0.045, -0.075, -0.020))
    m = sam.but("R", **moves.hand_on(lambda g: at(g) + off, "R", had=lambda g: to(sam, (0.42, 0.80, 0.42), g), hap=lambda g: to(sam, (0.52, 0.30, -0.80), g), root=sam["root"], body=sam.pose, curl=0.66, out=0.6))
    point = beats.stroke(f("passing") + 6, up=12, hold=60, down=None, hard=0.2)
    w = lambda g: beats.ease(point(g))  # noqa: E731
    ivo = moves.stand("waiting", seed=12, at=(0.72, 1.18, 0), yaw=168, arms=True)
    ivo = ivo.plus({"+pelr": lambda g: (1.0, (0.0, -22 * w(g), 0.0)), "+sp": lambda g: (1.0, (0.0, -18 * w(g), 0.0)), "+ch": lambda g: (1.0, (0.0, -28 * w(g), 0.0))})
    ivo = moves.gesture(ivo, "chin", f0 - 30, int(tap - f0 + 8), "R")
    lash = lambda g: Vector((TABLE.x - 0.2, TABLE.y, 0.80))  # noqa: E731
    there = lambda g: Vector((0.98, 0.86, 1.08))  # noqa: E731
    ivo = ivo.but(**moves.hand_on(there, "L", had=lambda g: to(ivo, (0.75, -0.50, -0.42), g), hap=lambda g: to(ivo, (-0.30, 0.15, -0.94), g), root=ivo["root"], body=ivo.pose, curl=0.22, out=0.5, w=w, hold=False))
    S.track("nib", lambda g: at(g))
    S.track("bend", lambda _g: bend)
    S.track("table", lambda _g: TABLE.copy())
    whip = table_whip()
    S.track("hilt", lambda _g: Vector(whip.p[150]))
    S.person("sam", look=SAM, seed=8, keys=[(f0, {"look": sam.own(nib(f0)), **moves.mood("focus", 0.9)}, 6), (say, {"look": sam.own(nib(say)), **moves.mood("think", 0.8)}, 8), (end + 2, {"look": sam.own((0.72, 1.18, 1.6)), **moves.mood("curious", 1.0)}, 9), (tap - 6, {"look": sam.own(bend), **moves.mood("focus", 0.9)}, 7), (f("passing") + 8, {"look": sam.own(lash(0)), **moves.mood("joy", 0.5)}, 12)], **m)
    S.person("ivo", look=IVO, seed=12, size=1.0, keys=[(f0, {"look": ivo.own(bend), **moves.mood("doubt", 0.7)}, 6), (two + 20, {"look": ivo.own(bend), **moves.mood("think", 0.8)}, 8), (tap + 3, {"look": ivo.own(bend), **moves.mood("surprise", 0.7)}, 6), (f("passing"), {"look": ivo.own(lash(0)), **moves.mood("joy", 0.8)}, 9)], **ivo)
    if S.ghost:
        return
    places.classroom(S, cannon=False, chart=chart)
    chalk = grain("chalk_line", (0.58, 0.58, 0.55), (0.86, 0.86, 0.82), scale=700, bump=0.6, dist=0.0004, rough=1.0)
    W.marks(S, "chalk_curve", pts, draw, 0.0048, chalk, lift=(0, -1, 0))
    for i in range(3):                                                             # ba nét sóng trước vòng roi, vẽ sau khi gõ vào vòng
        g0, r = tap + 6 + 7 * i, 0.150 + 0.032 * i
        arc = [Vector((0.10 + r * 1.12 * math.cos(a), BOARD - 0.0015, pts[0].z + 0.108 + r * math.sin(a))) for a in np.linspace(0.85, -0.85, 30)]
        W.marks(S, f"chalk_wave{i}", arc, lambda g, g0=g0: beats.ease((g - g0) / 9), 0.0030, col("chalk_yellow", (0.85, 0.58, 0.12), rough=1.0), lift=(0, -1, 0))
    stick = Kit().tube([(0, 0, 0), (0.055, 0, 0)], 0.0052, chalk, n=12, radii=[0.8, 1.0]).ob("chalk_stick")

    def hold(g):
        d = (H.fist(S, "sam", "R", g).translation + Vector((0.0, 0.0, 0.03)) - at(g)).normalized()
        return Matrix.Translation(at(g)) @ d.to_track_quat("X", "Z").to_matrix().to_4x4()
    S.move(stick, hold)
    rnd, k = np.random.default_rng(5), 130                                          # bụi phấn rơi dưới đầu phấn
    t0 = f0 + rnd.uniform(-10, tap - f0 + 10, k)
    p0 = np.array([tuple(at(t)) for t in t0]) + rnd.normal(0, 0.003, (k, 3)) * (1, 0.3, 1)

    def motes(g):
        t = (g - t0) / 30
        return p0 + np.stack([0.012 * np.sin(t * 4 + t0), -0.02 * np.minimum(t, 1), -0.20 * np.maximum(t, 0)], 1), 0.0006 * ((t > 0) & (t < 2.2)), np.tile((0, 0, -0.01), (k, 1))
    BW.beads(S, "chalk_dust", motes, col("chalk_dust_grain", (0.80, 0.80, 0.76), rough=1.0), 1)
    W.skin(S, "study_whip", whip, seg=32, carve=True, two=(0.9, 0.25), tuft=60, still=True)
    tag = Kit().box((0.060, 0.036, 0.0009), (0, 0, 0), col("price_tag", (0.78, 0.74, 0.62), rough=0.9), 0.0004).tube([(-0.026, 0, 0.0006), (-0.05, 0.012, 0.004), (-0.085, 0.030, 0.008)], 0.0006, col("tag_string", (0.55, 0.45, 0.30), rough=0.9), n=5, res=5).ob("price_tag")
    tag.matrix_world = Matrix.Translation(Vector(whip.p[190]) + Vector((0.085, -0.050, -0.0085))) @ Matrix.Rotation(-0.35, 4, "Z")
    P.soft((1.0, -0.6, 2.1), (0.2, 1.5, 1.4), 30, (1.0, 0.92, 0.82), 1.2)
    real.mood(bpy.context.scene, Vector((0.2, 1.35, 1.58)))


STAGES = {"study": study}
