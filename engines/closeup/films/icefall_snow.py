"""Trên tuyết của phim `icefall`: lăn rồi bò về theo dấu chân mình (C16), và tay áo ướt đông cứng vào băng (C18)."""
import math

import beats
import belly_body as B
import belly_water as W
import bpy
import icefall_air as A
import icefall_kit as K
import icefall_man as H
import moves
import numpy as np
import places_kit as P
import props as Q
import rig as R
from icefall_edge import BITE
from icefall_lake import floes, lit
from mathutils import Vector

BOX = (-1.25, 1.25, 2.0, 5.2)                                                      # mảng tuyết sống: lõm dần theo người lăn, bò
ARMS = ("ha", "had", "hap", "pol", "curl", "on", "elb")


def _patch(S, dent):
    """Mảng tuyết có vệt lõm lớn dần: dent(X, Y, khung) → 0..1."""
    xs, ys = np.arange(BOX[0], BOX[1] + 0.001, 0.02), np.arange(BOX[2], BOX[3] + 0.001, 0.02)
    X, Y = np.meshgrid(xs, ys)
    Z0 = K.height(xs, ys)
    edge = np.clip(np.minimum.reduce([X - BOX[0], BOX[1] - X, Y - BOX[2], BOX[3] - Y]) / 0.34, 0, 1)
    edge = edge * edge * (3 - 2 * edge)
    deep = (np.maximum(Z0, 0.016) + 0.010) * edge + Z0 * (1 - edge)
    rough = 0.008 * (P.fbm(X * 14, Y * 14, 6, 4) - 0.5)

    def fn(g):
        d = dent(X, Y, g)
        ridge = np.clip(1 - np.abs(d - 0.25) / 0.22, 0, 1) * 0.014 * (d > 0.02)
        return np.stack([X, Y, deep * (1 - 0.80 * d) + rough * d + ridge], -1).reshape(-1, 3)
    W.morph(S, "lake_snow_live", fn, W.grid_faces(len(ys), len(xs), False), K.snow_mat())


def _marks(S):
    return S.f("C16", 0), S.f("C16", "then"), S.f("C16", "crawl"), S.f("C17", 0)


def _lane(X, Y):
    """Bề ngang vệt lăn: bằng chiều dài cả người duỗi tay."""
    return np.clip((1.02 - np.abs(X - 0.02 * np.sin(Y * 9) + 0.05)) / 0.10, 0, 1) * np.clip((Y - 2.18) / 0.07, 0, 1)


def roll(S):
    """Lăn ngang ra xa hố, tay duỗi quá đầu, để lại vệt lăn rộng trên tuyết."""
    f0, then, _c, _e = _marks(S)
    ang = B.path([(f0 - 20, 0), (f0 + 4, 24), (f0 + 20, 205), (f0 + 34, 372), (then + 2, 535), (then + 14, 560)])
    y = lambda g: 2.35 + 0.0031 * ang(g)  # noqa: E731                                # chu vi người áo dày ≈ 1,1 m mỗi vòng
    tilt = lambda g: math.sin(math.radians(ang(g)))  # noqa: E731
    lie = H.body(lambda g: Vector((-0.10, y(g), 0.230 + 0.085 * abs(tilt(g)))), 90, yaw=90, roll=ang, quake=0.2, gasp=(0.4, 1.0), legs=lambda g, x: (Vector((x * (0.085 + 0.02 * tilt(g)), 0.03, 0.10)), (60, -x * 4, 0)))
    pose = B.arms(lie["base"], 0.10, 0.10, 1.0, bend=0.90, curl=0.25)
    m = lie.but("arms", base={k: v for k, v in pose.items() if k[:-1] in ARMS})
    H.hero(S, m, [(f0 - 4, moves.mood("effort", 0.8), 2)])
    S.track("man", lambda g: Vector((-0.1, y(g), 0.15)))
    if S.ghost:
        return
    K.lake(S, "day", bite=BITE, patch=BOX)
    _patch(S, lambda X, Y, g: _lane(X, Y) * np.clip((y(g) + 0.06 - Y + 0.03 * np.sin(X * 11)) / 0.07, 0, 1))
    floes(S, [(0.55, 0.10, 0.30, 0.4, 2), (-0.52, 0.55, 0.30, 1.9, 5)])
    H.wet(S)
    frost(S)
    lit(S, "day", (0.2, 3.0, 0.2), (2.0, 5.0, 2.4))


def crawl(S):
    """Bò bốn chi về phía bờ, hai bên là dấu chân lúc đi ra."""
    f0, then, c, end = _marks(S)
    v, T, far = 0.0125, 40.0, 2 * K.MID[1]                                         # mét mỗi khung; một chu kỳ 40 khung
    y = lambda g: 3.95 + v * (g - c)  # noqa: E731
    ph = lambda g, q: ((g - c) / T + q) % 1.0  # noqa: E731
    turn = lambda g, q: math.sin(math.tau * ph(g, q))  # noqa: E731

    def gait(g, q, duty=0.68):                                                     # (độ dời dọc đường so với thân, độ nhấc)
        u, half = ph(g, q), v * T * duty / 2
        if u < duty:
            return half - v * T * u, 0.0
        w = (u - duty) / (1 - duty)
        return -half + 2 * half * beats.ease(w), math.sin(math.pi * w)
    hands = {}
    for q, x, o in (("R", -1, 0.0), ("L", 1, 0.5)):                                # viết trong hệ quay mặt −y rồi xoay cả người về phía bờ
        hands[q] = {"at": (lambda g, x=x, o=o: (x * (0.20 + 0.04 * gait(g, o)[1]), far - (y(g) + 0.36 + gait(g, o)[0]), 0.145 + 0.10 * gait(g, o)[1])),
                    "had": (-x * 0.10, -0.95, -0.12), "out": 0.5, "curl": 0.20, "down": (x * 0.3, 0.6, -0.5)}

    def legs(g, x):
        s, up = gait(g, 0.5 if x < 0 else 0.0)
        return Vector((x * 0.13, -0.420 + 0.05 * up, 0.455 + s * 0.95)), (88, x * 6, 0)
    m = H.body(lambda g: Vector((0.03 * turn(g, 0.1), far - y(g), 0.615 + 0.012 * math.sin(2 * math.tau * ph(g, 0.2)))), lambda g: 80 + 2 * math.sin(2 * math.tau * ph(g, 0)),
               roll=lambda g: 4 * turn(g, 0.1), yaw=lambda g: 3.5 * turn(g, 0.0), turned=True, hands=hands, legs=legs, quake=0.5, gasp=(0.35, 1.4), look=lambda g: (0.1, far - y(g) - 2.2, 0.25), arch=4)
    H.hero(S, m, [(f0 - 4, moves.mood("effort", 0.7), 2), (end - 20, moves.mood("relief", 0.5, jaw=0.25), 16)])
    S.track("man", lambda g: Vector((0, y(g), 0.45)))
    if S.ghost:
        return
    K.lake(S, "day", bite=BITE, patch=BOX)
    knees = lambda X, Y, g: np.exp(-((np.abs(X) - 0.14) / 0.060) ** 4) * np.clip((y(g) - 0.35 - Y) / 0.06, 0, 1) * np.clip((Y - 3.55) / 0.05, 0, 1) * 0.9  # noqa: E731
    _patch(S, lambda X, Y, g: np.maximum(_lane(X, Y) * np.clip((3.60 - Y) / 0.07, 0, 1), knees(X, Y, g)))
    floes(S, [(0.55, 0.10, 0.30, 0.4, 2), (-0.52, 0.55, 0.30, 1.9, 5)])
    H.wet(S)
    frost(S)
    A.breath(S, A.panting(then, end, 24, 26), strength=0.36)
    A.veil(S, "C16", "out", "dusk")
    lit(S, "day", (0, 4.6, 0.6), (2.2, 6.6, 2.0))


def frost(S, who="man"):
    """Tuyết dính trên quần áo ướt sau khi lăn."""
    for ob in [o for o in bpy.data.objects if o.type == "MESH" and f"{who}:" in o.name and any(k in o.name for k in ("parka", "jeans"))]:
        for m in (s.material for s in ob.material_slots if s.material and s.material.use_nodes and not s.material.get("frosted")):
            m["frosted"] = True
            p = next((q for q in m.node_tree.nodes if q.type == "BSDF_PRINCIPLED"), None)
            if p is None:
                continue
            nt = m.node_tree
            v = R._coords(nt, kind="rest") if ob.data.attributes.get("rest") else R._coords(nt)
            k = P._m(nt, "MULTIPLY", P._m(nt, "SUBTRACT", P._m(nt, "ADD", R._noise(nt, v, 9, 6, 0.7), P._m(nt, "MULTIPLY", R._noise(nt, v, 60, 4, 0.6), 0.22)), 0.66), 9.0, clamp=True)
            src, r = p.inputs["Base Color"], p.inputs["Roughness"]
            old = src.links[0].from_socket if src.links else tuple(src.default_value)[:3]
            nt.links.new(P._mix(nt, k, old, (0.84, 0.88, 0.94)), src)
            if not r.links:
                nt.links.new(P._m(nt, "MAXIMUM", k, r.default_value), r)


# ================================================================ C18: sợi vải ướt đóng băng (1 đơn vị = 1 cm)
def _high(y):
    """Mặt tay áo cong lên từ chỗ chạm băng."""
    return 0.02 + 1.9 * np.clip((y + 0.55) / 2.6, 0, 1) ** 0.55 * (y > -0.55)


def _weave(step=0.092, ring=7):
    """Vải dệt thật: từng sợi dọc, sợi ngang đan lên xuống nhau."""
    co, faces = [], []

    def yarn(pts, r=0.041):
        p = np.asarray(pts)
        t = np.gradient(p, axis=0)
        t /= np.linalg.norm(t, axis=1, keepdims=True)
        side = np.cross(t, (0, 0, 1.0))
        side /= np.maximum(np.linalg.norm(side, axis=1, keepdims=True), 1e-6)
        nor, a = np.cross(side, t), np.arange(ring) / ring * math.tau
        b = sum(len(c) for c in co)
        co.append((p[:, None] + r * (np.cos(a)[None, :, None] * side[:, None] + 0.75 * np.sin(a)[None, :, None] * nor[:, None])).reshape(-1, 3))
        faces.append(np.asarray(W.grid_faces(len(p), ring, True)) + b)
    ys = -0.55 + 2.9 * np.linspace(0, 1, 420) ** 1.25
    zs = _high(ys)
    arc = np.concatenate([[0], np.cumsum(np.hypot(np.diff(ys), np.diff(zs)))])
    wave = lambda v: 0.030 * np.sin(v * math.pi / step)  # noqa: E731
    fold = lambda x: 0.05 * np.sin(x * 1.3) + 0.03 * np.sin(x * 3.1)  # noqa: E731
    for i in range(-44, 45):
        x = i * step
        yarn(np.stack([x + 0.006 * np.sin(arc * 7 + i), ys + 0.02 * np.sin(x * 2), zs + fold(x) * np.clip(ys + 0.55, 0, 1) + wave(arc) * (1 if i % 2 else -1)], 1))
    xs = np.linspace(-4.1, 4.1, 380)
    for j in range(int(arc[-1] / step)):
        d = (j + 0.5) * step
        y, z = np.interp(d, arc, ys), np.interp(d, arc, zs)
        yarn(np.stack([xs, y + 0.02 * np.sin(xs * 2), z + fold(xs) * np.clip(y + 0.55, 0, 1) + wave(xs + step / 2) * (1 if j % 2 else -1)], 1))
    wool = Q.grain("yarn_wet", (0.150, 0.070, 0.006), (0.44, 0.235, 0.028), scale=6, bump=0.9, dist=0.010, rough=0.30, coat=0.7)
    P.put("sleeve_weave", P.quads("sleeve_weave", np.concatenate(co), np.concatenate(faces), wool))


def sleeve(S):
    f0, frz, end = S.f("C18", 0), S.f("C18", "freeze"), S.f("C19", 0)
    S.track("seam", lambda g: Vector((-0.9 + 1.5 * beats.ease((g - f0) / (end - f0)), -0.55, 0.16)))
    if S.ghost:
        return
    A.veil(S, "C18", "out", "frost")
    S.sky((0.10, 0.12, 0.22), 0.7)
    S.far, S.near, S.exposure, S.inside, S.unit = 200.0, 0.01, 0.30, True, 100.0
    _weave()
    a = np.linspace(-9, 9, 160)
    X, Y = np.meshgrid(a, a)
    P.field("ice_ground", a, a, 0.03 * P.fbm(X, Y, 3, 4) - 0.03, K.ice_mat("macro_ice", 0.9, (0.020, 0.050, 0.075), (0.09, 0.16, 0.21)))
    _crystals(S, f0, frz)
    P.field("water_film", np.linspace(-5, 5, 60), np.linspace(-1.5, 0.3, 30), np.full((30, 60), 0.030), R.solid("water_film", (0.20, 0.30, 0.36), rough=0.04, coat=1.0, alpha=0.30))
    P.soft((-2.6, -3.4, 2.6), (0, 0, 0.3), 900, (0.66, 0.76, 1.0), 2.0)
    P.soft((3.6, 2.0, 2.2), (0, 0, 0.3), 620, (1.0, 0.62, 0.50), 1.2)
    P.soft((0.5, 4.5, 3.5), (0, 0, 0.5), 500, (0.55, 0.65, 1.0), 2.0)


def _crystals(S, f0, frz, n=2600):
    """Kim băng sáu cạnh mọc từ chỗ tay áo chạm băng, leo dần lên các sợi vải rồi ghì chặt vào nhau."""
    rnd = np.random.default_rng(5)
    x, up, front = rnd.uniform(-3.4, 3.4, n), rnd.exponential(0.42, n), rnd.uniform(0, 1, n) < 0.42      # up = cách đường chạm bao xa
    y = np.where(front, -0.55 - 0.45 * up, -0.55 + np.minimum(up, 1.9))
    base = np.stack([x, y, np.where(front, 0.0, _high(y) + 0.03)], 1)
    lean = np.stack([rnd.normal(0, 0.9, n), np.where(front, 0.35, -0.75) + rnd.normal(0, 0.45, n), 0.55 + rnd.uniform(0, 0.8, n)], 1)
    lean /= np.linalg.norm(lean, axis=1, keepdims=True)
    size, thick = 0.06 + 0.30 * rnd.uniform(0, 1, n) ** 2.4, rnd.uniform(0.045, 0.10, n)
    born = f0 - 14 + (frz - f0 + 26) * np.clip(up / 1.5, 0, 1) + rnd.uniform(0, 22, n)
    side = np.cross(lean, (0.3, 0.2, 1.0))
    side /= np.linalg.norm(side, axis=1, keepdims=True)
    nor, a = np.cross(lean, side), np.arange(6) / 6 * math.tau
    hexa = np.cos(a)[None, :, None] * side[:, None] + np.sin(a)[None, :, None] * nor[:, None]
    quad = np.array([(i, (i + 1) % 6, 6 + (i + 1) % 6, 6 + i) for i in range(6)] + [(6 + i, 6 + (i + 1) % 6, 12 + (i + 1) % 6, 12 + i) for i in range(6)])
    faces = (quad[None] + np.arange(n)[:, None, None] * 18).reshape(-1, 4)

    def fn(g):
        u = np.clip((g - born) / 30, 0, 1)
        u = (u * (2 - u))[:, None, None]
        ln, r = size[:, None, None] * u, (size * thick)[:, None, None] * np.sqrt(u)
        b, d = base[:, None] - 0.02 * lean[:, None], lean[:, None]
        return np.concatenate([b + hexa * r, b + hexa * r * 0.85 + d * ln * 0.82, b + hexa * r * 0.03 + d * ln], 1).reshape(-1, 3)
    ob = W.morph(S, "ice_needles", fn, faces, R.solid("ice_needle", (0.66, 0.80, 0.94), rough=0.10, coat=1.0, alpha=0.62, glow=0.05))
    ob.data.polygons.foreach_set("use_smooth", [False] * len(ob.data.polygons))


STAGES = {"roll": roll, "crawl": crawl, "sleeve": sleeve}
