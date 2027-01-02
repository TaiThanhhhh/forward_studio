"""Trường đua phẳng của phim `horse`: cửa xuất phát bật mở, ngựa phi vọt đi (C07); mười lăm phút sau ngựa hụt hơi, từ phi xuống chạy kiệu (C08)."""
import math

import bpy
import downhill_kit as DK
import horse_gait as G
import horse_hill as HH
import horse_land as L
import horse_tack as T
import horse_village as HV
import joins
import moves
import numpy as np
import places_kit as P
import props as Q
import real
import rig as R
from mathutils import Matrix, Vector
from props import Kit

V3, tau = Vector, math.tau
SAND = (0.36, 0.255, 0.160)


class Dirt(DK.Slope):
    """Đường chạy cát phẳng, thẳng tắp về −y."""

    def __init__(self):
        super().__init__(0.0)

    def way(self, y):
        return np.asarray(y, float) * 0

    def zs(self, x, y, rough=True):
        x, y = np.asarray(x, float), np.asarray(y, float)
        return (P.fbm(x * 1.3, y * 1.3, 6, 3) - 0.5) * 0.030 + (P.fbm(x * 7, y * 7, 9, 2) - 0.5) * 0.012

    z = L.Hill.z
    _z = L.Hill._z
    line = L.Hill.line


DIRT = Dirt()


def sand_mat(name="racesand"):
    def make(n):
        m, nt, p = R._nodes(n)
        v = R._coords(nt)
        c = R._ramp(nt, R._noise(nt, v, 5, 8, 0.66), [(0.32, (0.205, 0.135, 0.078)), (0.52, (0.330, 0.230, 0.140)), (0.70, (0.45, 0.335, 0.220))])
        nt.links.new(c, p.inputs["Base Color"])
        p.inputs["Roughness"].default_value = 0.97
        R._bump(nt, p, P._m(nt, "ADD", R._noise(nt, v, 26, 6, 0.7), P._m(nt, "MULTIPLY", R._noise(nt, v, 6, 4, 0.6), 2.0)), 0.9, 0.022)
        return m
    return Q.mat(name, make)


def course(S, late=False, gate=None):
    """Trường đua: cát, rào trắng hai bên, bãi cỏ, hàng cây, khán đài xa. late = nắng thấp và nhiều bụi hơn."""
    sun = (-58, 17) if late else (-46, 38)
    P.begin(S, far=1500, exposure=0.10)
    P.dome(S, sun=sun, nishita=0.085, air=(0.95, 0.74, 0.52) if late else (0.74, 0.78, 0.82), sunny=(2.6, 1.7, 0.95) if late else (1.6, 1.45, 1.2), clouds=0.35)
    P.sunlight(sun, 4.6, (1.0, 0.76, 0.48) if late else (1.0, 0.94, 0.82), 0.8)
    xs, ys = P.spread(5.5, 0.08, 9, 1.05), P.spread(10, 0.09, 420, 1.06)
    X, Y = np.meshgrid(xs, ys)
    P.field("dirt", xs, ys, DIRT.zs(X, Y), sand_mat())
    turf = P.lawn_mat("infield", (0.050, 0.080, 0.018), (0.150, 0.190, 0.050))
    for s in (-1, 1):
        P.plane(f"infield{s}", *sorted((s * 8.8, s * 420)), -420, 420, turf, -0.01)
    k, white = Kit(), Q.col("rail_white", (0.74, 0.73, 0.69), rough=0.35, coat=0.3)
    for s in (-1, 1):
        k.tube([(s * 5.9, -160, 1.12), (s * 5.9, 200, 1.12)], 0.040, white, n=12)
        for y in np.arange(-80, 160, 2.6):
            k.tube([(s * 5.9, y, 1.10), (s * 6.0, y, 0.55), (s * 6.35, y, 0.0)], 0.028, white, n=8)
    k.ob("rails")
    P.trees(S, "coursetrees", [(s * (26 + 5 * (i % 3)), -70 + 13 * i, 0, 1.1 + 0.15 * (i % 2)) for s in (-1, 1) for i in range(16)], "oak", "summer", 2)
    P.hills("coursehills", P.lawn_mat("coursefar", (0.060, 0.085, 0.030), (0.150, 0.170, 0.070), 0.3), y=330, height=46, width=1500, depth=160)
    grand(S)
    if gate is not None:
        stalls(S, gate)
    P.haze(S, 14 if late else 30, 240 if late else 620)


def grand(S):
    """Khán đài mái che ở xa, có người."""
    k, con, roof = Kit(), Q.grain("stand_con", (0.34, 0.33, 0.31), (0.50, 0.49, 0.46), scale=2, bump=0.2, dist=0.01, rough=0.9), Q.col("stand_roof", (0.62, 0.62, 0.60), rough=0.4)
    spots, rnd = [], R.rng(7)
    for i in range(9):
        k.box((1.0, 62, 0.55), (-15.5 - 1.0 * i, 34, 0.27 + 0.45 * i), con)
        for y in np.arange(5, 63, 0.95):
            if rnd.random() < 0.72:
                spots.append((-15.4 - 1.0 * i, y, 0.62 + 0.45 * i, math.pi / 2 + rnd.uniform(-0.2, 0.2)))
    k.box((13, 64, 0.30), (-20.5, 34, 8.2), roof, 0.02, (0, 0.06, 0))
    for y in np.arange(4, 66, 10):
        k.tube([(-25.2, y, 0), (-25.2, y, 8.1)], 0.16, roof, n=10)
    k.ob("grandstand")
    P.crowd("punters", spots, S=S, cheer=1.0)


def stalls(S, f_open):
    """Dãy cửa xuất phát bằng thép xanh, hai cánh mỗi ô bật ra ở khung f_open."""
    k, green, pad, yel = Kit(), Q.col("gate_green", (0.030, 0.120, 0.070), rough=0.4, metal=0.3, coat=0.3), Q.col("gate_pad", (0.020, 0.022, 0.026), rough=0.7), Q.col("gate_yellow", (0.70, 0.46, 0.04), rough=0.45)
    y0, xs = 2.2, [-3.6 + 1.2 * i for i in range(7)]
    for x in xs:
        k.box((0.16, 2.7, 1.9), (x, y0 + 1.5, 1.05), pad, 0.05).tube([(x, y0, 0), (x, y0, 2.9)], 0.055, green, n=12).tube([(x, y0 + 2.9, 0), (x, y0 + 2.9, 2.9)], 0.055, green, n=12)
    k.box((7.5, 0.30, 0.55), (0, y0, 3.05), green, 0.03).box((7.5, 3.2, 0.10), (0, y0 + 1.5, 2.95), green, 0.02)
    for i in range(6):
        k.box((0.36, 0.02, 0.36), (xs[i] + 0.6, y0 - 0.16, 3.05), yel, 0.01)
    k.ob("stallframe")
    for i in range(6):
        HV.sign(str(i + 1), (xs[i] + 0.6, y0 - 0.175, 3.05), 0.27, (0.02, 0.02, 0.02), name=f"stall{i}")
    d = Kit()
    d.box((0.50, 0.06, 1.25), (0.27, 0, 1.35), green, 0.03).box((0.40, 0.05, 1.05), (0.27, -0.035, 1.35), pad, 0.03)
    me = d.mesh("stalldoor")
    for i in range(6):
        for s in (-1, 1):
            ob = Q.put(f"stalldoor{i}{s}", me)
            swing = lambda g, s=s: 1.75 * (1 - math.exp(-max(0.0, g - f_open) / 2.2) * math.cos(max(0.0, g - f_open) * 0.7))  # noqa: E731
            S.move(ob, lambda g, i=i, s=s, sw=swing: Matrix.Translation((xs[i] + (0.06 if s < 0 else 1.14), y0 - 0.02, 0)) @ Matrix.Rotation(-sw(g) if s < 0 else math.pi + sw(g), 4, "Z"))


def far_of(rows, a, b):
    """Quãng đường từ bảng (khung, tốc độ m/s)."""
    fs = np.arange(a - 60, b + 60, 0.5)
    v = np.interp(fs, [r[0] for r in rows], [r[1] for r in rows])
    s = np.concatenate([[0], np.cumsum((v[1:] + v[:-1]) / 2 * 0.5 / 30)])
    z = float(np.interp(a, fs, s))
    return lambda g: float(np.interp(g, fs, s)) - z


def dash(S):
    a, no, b = S.f("C07", 0), S.f("C07", "its"), S.f("C07", 1.0)
    go = G.Pace("gallop", DIRT.line(0.62, 1.1), far_of(((a - 10, 7.5), (a + 20, 11.0), (b, 16.0)), a, b), ground=DIRT.z, neck=(0.30, 0, -0.12))
    solve = G.tracks(S, go)
    ride = T.rider(go, solve, look=(0, -9, 1.4))
    S.person("ride", look=L.RIDE, keys=[(0, moves.mood("focus", 0.9), 0)], **ride)
    man = DK.runner(DIRT, y0=1.0, f0=a, speed=7.6, cadence=232, dx=-0.62, back=-7.0, sink=0.010, look=(0.1, -8, 1.3), arms="free", effort=1.0, y1=-34.0)
    S.person("run", look=L.RUN, keys=[(0, {**moves.mood("strain", 1.0), "jaw": 0.2}, 0), (no + 8, {**moves.mood("surprise", 0.7), "look": (1.2, -7, 1.7)}, 7)], **man)
    S.track("run", man.at)
    S.track("gatehoof", lambda g: V3((0.62, (solve(g)["body"] @ V3((0, -0.2, 0))).y, 0.25)))
    hits = L.kicks(S, "burst", go, a - 1, b, land=DIRT, n=190, color=SAND, wide=0.13, up=1.7, size=0.0022)
    if S.ghost:
        return
    S.shutter = 0.22
    course(S, gate=a - 3)
    HH.mount(S, go, ride, coat="bay", wet=lambda _g: 0.15)
    HH.dust(S, hits, a, b, r=0.42, k=0.50, color=SAND, per=4, back=2.6, life=1.4)
    DK.cloth(S, "run", man)
    DK.squash(S, "run", man)
    DK.spray(S, man, a, b, chips=7, puffs=3, r=0.16)
    HH.face_light(S, man, 44, at=(-1.7, -2.1, 2.2))
    joins.gust(S, "C07", "out", dusty(), n=520, size=(0.002, 0.012))
    HH.shade_sheet(S, "C07", "out", color=(0.33, 0.235, 0.145), dense=0.985, span=12)
    real.mood(bpy.context.scene, man.at((a + b) / 2) + V3((0, 0, 1.6)), world=0.8)


def dusty():
    return Q.grain("lensdust", (0.25, 0.170, 0.100), (0.42, 0.305, 0.195), scale=40, bump=0.6, dist=0.002, rough=0.95)


def _tired(S, kind, rows, f0, f1, *, tired, breath, stride, name):
    """Con ngựa đã chạy mười lăm phút, ướt đẫm, mũi phập phồng."""
    go = G.Pace(kind, DIRT.line(0.25, 0.6), far_of(rows, f0, f1), ground=DIRT.z, neck=(0.24 + 0.25 * tired, 0, -0.10), tired=tired, stride=stride)
    solve = G.tracks(S, go)
    ride = T.rider(go, solve, look=(0, -5, 1.2))
    S.person("ride", look=L.RIDE, keys=[(0, moves.mood("focus", 0.8), 0)], **ride)
    S.track("nose", lambda g: solve(g)["head"] @ V3((0, *G.B._h(-1.43, 1.60))))
    S.track("feet", lambda g: V3((0.25, (solve(g)["body"] @ V3((0, 0.05, 0))).y, 0.42)))
    hits = L.kicks(S, name, go, f0 - 2, f1, land=DIRT, n=120, color=SAND, wide=0.12, up=1.1, size=0.0018)
    if S.ghost:
        return go, solve
    S.shutter = 0.20
    course(S, late=True)
    h = HH.mount(S, go, ride, coat="bay", wet=lambda _g: 1.0, breath=breath, fur=110000)
    HH.lather(S, h)
    HH.dust(S, hits, f0, f1, r=0.30, k=0.34, color=SAND, per=3, back=1.6, life=1.2)
    snort(S, solve, f0, f1, breath[0])
    P.soft((-2.2, -3.6, 2.6), (0.2, -1, 1.8), 40, (1.0, 0.80, 0.58), 1.4)
    key = R.area((0, 0, 0), (0, 0, -1), 46, (1.0, 0.84, 0.64), 1.2)
    key.visible_camera = key.visible_glossy = False
    S.move(key, lambda g: Matrix.Translation((solve(g)["head"] @ V3((0, -1.2, 1.8))) + V3((-1.5, -1.2, 0.9))) @ V3((1.5, 1.2, -0.9)).to_track_quat("-Z", "Y").to_matrix().to_4x4())
    real.mood(bpy.context.scene, V3((0.25, -1.0, 2.0)), world=0.8)
    return go, solve


def snort(S, solve, f0, f1, hz):
    """Hơi thở và nước bọt phì ra từ hai lỗ mũi theo đúng nhịp thở."""
    spots, rnd = [], R.rng(5)
    for i in range(int((f1 - f0 + 60) / 30 * hz) + 1):
        g = f0 - 30 + (i + 0.45) * 30 / hz
        for s in (-1, 1):
            m = solve(g)["head"]
            p = m @ V3((s * 0.045, *G.B._h(-1.475, 1.525)))
            for j in range(3):
                spots.append((g + 1.3 * j, p, m.to_3x3() @ V3((s * 0.5, -0.9, -0.9)) + V3((0, -2.6, rnd.uniform(-0.1, 0.2))), 0.085 + 0.03 * j))
    DK.cloud(S, spots, lambda g: g, name="snort", mat=HH.heat_mat("snort", 0.20), life=0.55)


def spent(S):
    a, cant = S.f("C08", 0), S.f("C08", "cant")
    _tired(S, "canter", ((a, 7.4), (cant, 6.2)), a, cant + 12, tired=0.5, breath=(2.4, 1.3), stride=3.2, name="spent")
    if S.ghost:
        return
    joins.gust(S, "C08", "in", dusty(), n=520, size=(0.002, 0.012))
    HH.shade_sheet(S, "C08", "in", color=(0.33, 0.235, 0.145), dense=0.985, span=12)


def fade(S):
    hold, b = S.f("C08", "cant"), S.f("C08", 1.0)
    _tired(S, "trot", ((hold - 10, 4.0), (hold + 30, 3.1), (b, 2.4)), hold - 6, b, tired=0.9, breath=(2.2, 1.5), stride=2.3, name="fade")


STAGES = {"dash": dash, "spent": spent, "fade": fade}
