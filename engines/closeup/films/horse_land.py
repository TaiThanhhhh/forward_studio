"""Đồi cỏ xứ Wales của phim `horse`: sống đồi có lối mòn đất, ruộng chia ô ở thung lũng, tường đá, cừu, cây táo gai; năm kiểu trời; người chạy bám đúng mặt đất."""
import math
from functools import lru_cache

import downhill_kit as DK
import events
import horse_gait as G
import numpy as np
import places_kit as P
import props as Q
import rig as R
from mathutils import Matrix, Vector
from props import Kit

V3, tau = Vector, math.tau
RUN = {"build": "man", "skin": "#cf9a74", "hair": "#3a2415", "hairdo": "short", "beard": "stubble", "top": "tank_covered:#c42a1a:#f2ede2", "bottom": "shorts:#18203a", "shoes": "runners:#f0ece2:#ff7a1a", "socks": "#f2efe8", "watch": "#15171a", "face": 11}
RIDE = {"build": "woman", "skin": "#d8a583", "hair": "#4a2c16", "hairdo": "bun", "top": "jacket:#1f4a63", "bottom": "leggings:#b89f78", "shoes": "boots:#2a1810", "hat": "bike:#14161a", "gloves": "#2a1c14", "face": 5}
SKY = {
    "noon": dict(sun=(-52, 40), nishita=0.095, air=(0.64, 0.74, 0.86), sunny=(1.5, 1.42, 1.25), clouds=0.50, key=4.4, tone=(1.0, 0.94, 0.84), ang=0.6, haze=(60, 1500), exp=0.05),
    "hot": dict(sun=(-38, 52), nishita=0.085, air=(0.92, 0.86, 0.72), sunny=(2.0, 1.75, 1.35), clouds=0.12, key=5.4, tone=(1.0, 0.90, 0.70), ang=0.6, haze=(20, 520), exp=0.10),
    "grey": dict(sun=(-60, 34), nishita=0.030, air=(0.46, 0.50, 0.54), sunny=(0.52, 0.54, 0.56), clouds=1.0, key=1.1, tone=(0.86, 0.93, 1.0), ang=22, haze=(25, 420), exp=0.45),
    "fair": dict(sun=(48, 30), nishita=0.080, air=(0.66, 0.72, 0.80), sunny=(1.3, 1.22, 1.1), clouds=0.75, key=3.2, tone=(1.0, 0.95, 0.88), ang=2.0, haze=(50, 1100), exp=0.15),
    "dusk": dict(sun=(-64, 9), nishita=0.10, air=(1.05, 0.62, 0.38), sunny=(3.4, 1.75, 0.72), clouds=0.45, key=4.0, tone=(1.0, 0.62, 0.34), ang=1.2, haze=(40, 900), exp=0.30),
}


class Hill(DK.Slope):
    """Lối mòn rộng chạy dọc sống đồi về phía −y. slope nhỏ để bước chạy tự nhiên."""

    def __init__(self, slope=0.045, flat=False):
        super().__init__(slope)
        self.flat = flat

    def way(self, y):
        y = np.asarray(y, float)
        return 2.6 * np.sin(y * 0.042) * np.clip((abs(y) - 5) / 25, 0, 1)

    def zs(self, x, y, rough=True):
        x, y = np.asarray(x, float), np.asarray(y, float)
        d = x - self.way(y)
        side = np.clip(abs(d) - 2.3, 0, None)
        h = self.slope * 60 * np.tanh(y / 60) + 0.5 * np.sin(y * 0.05) * np.clip(abs(y) / 30, 0, 1)
        h = h + np.where(d > 0, 9.0 * (1 - np.exp(-side / 34)), -46.0 * (1 - np.exp(-(side / 62) ** 1.25))) * (0.15 if self.flat else 1)
        far = np.clip((np.hypot(x, y) - 70) / 260, 0, 1)
        h = h + (P.fbm(x * 0.0046, y * 0.0046, 31, 4, 0.5) - 0.40) * 150 * far ** 1.2 + (P.fbm(x * 0.10, y * 0.10, 4, 4) - 0.5) * 1.5 * np.clip(side / 6, 0, 1)
        h = h - 0.05 * (np.exp(-((d - 0.72) / 0.34) ** 2) + np.exp(-((d + 0.62) / 0.34) ** 2))
        return h + ((P.fbm(x * 2.0, y * 2.0, 6, 3) - 0.5) * 0.035 if rough else 0)

    @lru_cache(None)  # noqa: B019 — vài mặt đất, sống suốt một lần dựng
    def _z(self, x, y):
        return float(self.zs(np.array([x]), np.array([y]))[0])

    def z(self, x, y):
        return self._z(round(float(x), 3), round(float(y), 3))

    def line(self, dx, y0=0.0):
        """Đường cho horse_gait.Pace: s mét đi về phía −y kể từ y0, lệch ngang dx so với giữa lối."""
        def fn(s):
            y = y0 - s
            a = math.atan2(-(float(self.way(y - 0.4)) - float(self.way(y + 0.4))), 0.8)
            return V3((float(self.way(y)) + dx, y, 0)), -a
        return fn


LAND = Hill()


def _turf(name, rut, dry):
    def make(n):
        m, nt, p = R._nodes(n)
        v = R._coords(nt)
        a = (0.040, 0.082, 0.016), (0.085, 0.145, 0.028), (0.160, 0.195, 0.050)
        if dry:
            a = (0.085, 0.100, 0.022), (0.190, 0.185, 0.050), (0.330, 0.270, 0.095)
        green = R._ramp(nt, R._noise(nt, v, 1.1, 7, 0.62), [(0.34, a[0]), (0.54, a[1]), (0.72, a[2])])
        earth = R._ramp(nt, R._noise(nt, v, 42, 6, 0.65), [(0.34, (0.120, 0.078, 0.045)), (0.52, (0.215, 0.148, 0.088)), (0.68, (0.33, 0.25, 0.16))])
        at = nt.nodes.new("ShaderNodeAttribute")
        at.attribute_name = "trail"
        edge = P._m(nt, "ADD", at.outputs["Fac"], P._m(nt, "MULTIPLY_ADD", R._noise(nt, v, 4.0, 5, 0.65), 0.9, -0.45))
        near = P._mix(nt, R._ramp(nt, edge, [(0.44, (0, 0, 0)), (0.62, (1, 1, 1))]), green, earth)
        vo = nt.nodes.new("ShaderNodeTexVoronoi")                                  # ruộng đồng xa: từng thửa một màu, bờ rào cây sẫm
        vo.inputs["Scale"].default_value = 0.0125
        wob = nt.nodes.new("ShaderNodeVectorMath")
        wob.operation = "MULTIPLY"
        wob.inputs[1].default_value = (1.0, 0.62, 0.0)
        nt.links.new(v, wob.inputs[0])
        nt.links.new(wob.outputs[0], vo.inputs["Vector"])
        ve = nt.nodes.new("ShaderNodeTexVoronoi")
        ve.feature = "DISTANCE_TO_EDGE"
        ve.inputs["Scale"].default_value = 0.0125
        nt.links.new(wob.outputs[0], ve.inputs["Vector"])
        sep = nt.nodes.new("ShaderNodeSeparateColor")
        nt.links.new(vo.outputs["Color"], sep.inputs[0])
        k = 1.35 if dry else 1.0
        plots = R._ramp(nt, sep.outputs[0], [(0.0, (0.055 * k, 0.105, 0.020)), (0.3, (0.100 * k, 0.165, 0.030)), (0.55, (0.150 * k, 0.185, 0.045)), (0.75, (0.075 * k, 0.130, 0.028)), (1.0, (0.27, 0.235, 0.090))])
        grain = P._mix(nt, P._m(nt, "MULTIPLY", R._noise(nt, v, 0.35, 7, 0.65), 0.55), plots, (0.030, 0.055, 0.014))
        hedge = P._mix(nt, R._ramp(nt, P._m(nt, "ADD", ve.outputs["Distance"], P._m(nt, "MULTIPLY_ADD", R._noise(nt, v, 0.20, 4, 0.6), 0.05, -0.025)), [(0.018, (1, 1, 1)), (0.034, (0, 0, 0))]), grain, (0.012, 0.026, 0.008))
        ln = nt.nodes.new("ShaderNodeVectorMath")
        ln.operation = "LENGTH"
        nt.links.new(v, ln.inputs[0])
        nt.links.new(P._mix(nt, R._ramp(nt, P._m(nt, "DIVIDE", ln.outputs["Value"], 300.0), [(0.16, (0, 0, 0)), (0.34, (1, 1, 1))]), near, hedge), p.inputs["Base Color"])
        p.inputs["Roughness"].default_value, p.inputs["Specular IOR Level"].default_value = 0.94, 0.25
        R._bump(nt, p, P._m(nt, "ADD", R._noise(nt, v, 55, 6, 0.7), P._m(nt, "MULTIPLY", R._noise(nt, v, 9, 4, 0.6), 1.5)), 0.7, 0.014)
        return m
    return Q.mat(name, make)


def sheep(S, spots, seed=4):
    """Cừu gặm cỏ ở xa (từ 12 m trở ra)."""
    wool, face = Q.grain("wool", (0.42, 0.39, 0.33), (0.72, 0.69, 0.61), scale=16, bump=1.0, dist=0.03, rough=0.95), Q.col("sheep_face", (0.035, 0.030, 0.028), rough=0.8)
    rnd = R.rng(seed)
    for v, head in enumerate(((0, -0.72, 0.18), (0, -0.66, 0.80))):
        k = Kit().ball((0, 0, 0.62), 0.33, wool, 20, (0.86, 1.45, 0.92)).ball((0, -0.36, 0.70), 0.22, wool, 16)
        k.tube([(0, -0.44, 0.72), V3(head).lerp(V3((0, -0.44, 0.72)), 0.3), head], 0.075, face, n=10, radii=[1.25, 1.1, 0.72])
        for s in (-1, 1):
            k.ball((s * 0.10, head[1] + 0.10, head[2] + 0.06), 0.045, face, 8, (1.6, 0.6, 0.6))
            for y in (-0.30, 0.34):
                k.tube([(s * 0.13, y, 0.45), (s * 0.13, y, 0.0)], 0.032, face, n=7)
        c = k.ob(f"sheep{v}")
        S.move(c, lambda g, v=v: Matrix.Rotation(0.02 * math.sin(g * 0.05 + v), 4, "X"))
        P.scatter(f"sheep{v}s", c, [(x, y, LAND.z(x, y) - 0.02, rnd.uniform(0, tau), rnd.uniform(0.9, 1.1)) for x, y in spots[v::2]])


def wall(land, dx=-4.6, y=(-26, 60), h=1.05, seed=6):
    """Tường đá xếp khan chạy dọc lối mòn."""
    rnd = np.random.default_rng(seed)
    stone = [Q.grain(f"drystone{i}", tuple(c * q for c in (0.16, 0.15, 0.13)), tuple(c * q for c in (0.40, 0.38, 0.33)), scale=7, bump=0.8, dist=0.02, rough=0.95) for i, q in enumerate((0.8, 1.0, 1.25))]
    ys, rows, step = np.arange(y[0], y[1], 0.42), 5, h / 5
    for i, m in enumerate(stone):
        k = Kit()
        for r in range(rows):
            for y_ in ys[(r + i) % 3::3]:
                yy = y_ + rnd.uniform(-0.05, 0.05) + 0.2 * (r % 2)
                x = float(land.way(yy)) + dx + rnd.uniform(-0.04, 0.04)
                z = land.z(x, yy) + step * (r + 0.45) - 0.05
                w = 0.44 - 0.035 * r
                k.box((w, rnd.uniform(0.36, 0.50), step * rnd.uniform(0.92, 1.12)), (x, yy, z), m, 0.035, (rnd.uniform(-0.05, 0.05), rnd.uniform(-0.06, 0.06), rnd.uniform(-0.12, 0.12)))
        k.ob(f"drywall{i}")


def moor(S, sky="noon", land=LAND, *, grass=True, trees=True, walls=True, flock=True, center=(0, 0), dim=None, tall=0.085, near=9.0):
    """Dựng cả quả đồi. dim(khung) = hệ số nắng (bóng mây). Trả về đèn mặt trời."""
    K = SKY[sky]
    dry = sky in ("hot", "dusk")
    P.begin(S, far=3000, exposure=K["exp"])
    P.dome(S, sun=K["sun"], nishita=K["nishita"], air=K["air"], sunny=K["sunny"], clouds=K["clouds"], band=0.14, **({"lit": (0.62, 0.66, 0.70), "shade": (0.34, 0.37, 0.41)} if sky == "grey" else {"lit": (1.7, 0.95, 0.55), "shade": (0.55, 0.38, 0.40)} if sky == "dusk" else {}))
    sun = P.sunlight(K["sun"], K["key"], K["tone"], K["ang"])
    xs, ys = P.spread(4.2, 0.07, 1500, 1.055), P.spread(near, 0.08, 1500, 1.055) + center[1]
    X, Y = np.meshgrid(xs, ys)
    ob = P.field("moor", xs, ys, land.zs(X, Y), _turf("turf_dry" if dry else "turf_wet" if sky == "grey" else "turf", 0, dry))
    d = X - land.way(Y)
    ruts = np.exp(-((d - 0.72) / 0.42) ** 2) + np.exp(-((d + 0.62) / 0.42) ** 2) + 0.35 * np.exp(-(d / 1.5) ** 4)
    ob.data.attributes.new("trail", "FLOAT", "POINT").data.foreach_set("value", np.clip(ruts, 0, 1).reshape(-1).astype(np.float32))
    if grass:
        keep = lambda x, y: (abs(x - land.way(y) - 0.72) > 0.40 + 0.18 * np.sin(y * 3)) & (abs(x - land.way(y) + 0.62) > 0.40 + 0.18 * np.sin(y * 2.3 + 1))  # noqa: E731
        c = ((0.085, 0.085, 0.022), (0.36, 0.30, 0.10)) if dry else ((0.028, 0.070, 0.012), (0.135, 0.21, 0.040))
        P.grass(S, "sward", (center[0] - 9, center[0] + 9, center[1] - 10, center[1] + 15), 62, tall, keep, c, 7.0, center, lambda x, y: land.zs(x, y))
    if trees:
        row = [(6.5, 13, 0.55), (9.5, 24, 0.8), (-9, 30, 0.7), (13, 6, 0.75), (12, -9, 0.7), (-13, 12, 0.6), (18, 38, 0.9), (-7.5, 52, 0.8), (7, 48, 0.75), (-16, -14, 0.6)]
        P.trees(S, "thorn", [(x + center[0], y + center[1], land.z(x + center[0], y + center[1]) - 0.1, s) for x, y, s in row], "oak", "summer", 2)
        P.trees(S, "gorse", [(x + center[0], y + center[1], land.z(x + center[0], y + center[1]) - 0.1, s) for x, y, s in ((4.6, 9, 0.5), (5.6, 10.5, 0.7), (-3.9, 17, 0.5), (5.2, -6, 0.5), (7.4, 17, 0.8), (4.4, 28, 0.6), (8.5, 2.0, 0.6))], "bush", "summer", 2, wind=0)
    if walls:
        wall(land)
    if flock:
        sheep(S, [(8, 15), (10.5, 17.5), (9.2, 21), (13, 14), (15, 22), (-9, 21), (-11, 25), (17, 29), (12, 31), (-13, 34), (19, 12), (16, 4), (14, -4), (22, 18)])
    P.haze(S, *K["haze"])
    if dim:
        S.value(sun.data, "energy", lambda g: K["key"] * dim(g))
    return sun


def man(land=LAND, *, y0, f0, speed=3.9, dx=-0.62, seed=2, look=(0.2, -7, 1.2), cadence=172, effort=0.35, **kw):
    """Người chạy: nghiêng nhẹ ra trước, tay đánh theo sải."""
    return DK.runner(land, y0=y0, f0=f0, speed=speed, cadence=cadence, dx=dx, back=-3.0, sink=0.018, look=look, arms="free", effort=effort, seed=seed, **kw)


def steed(land=LAND, *, y0, f0, speed=3.9, dx=0.78, kind="trot", dist=None, **kw):
    """Nhịp của con ngựa trên cùng lối: tới y0 đúng khung f0."""
    return G.Pace(kind, land.line(dx, y0), dist or (lambda g: speed * (g - f0) / 30), ground=land.z, **kw)


def kicks(S, name, go, a, b, *, land=LAND, n=150, color=(0.20, 0.135, 0.080), wide=0.10, up=1.0, feet="all", size=0.0011):
    """Mỗi lần móng chạm đất: đất khô bắn lên. Gắn vào events để cổng kiểm biết sự kiện `step` có phản ứng."""
    out, hit = [], []
    for q in G.LEGS:
        if feet != "all" and q not in feet:
            continue
        last = None
        for g in np.arange(a - 8, b, 0.25):
            on = go.phase(g) - go.off[q]
            k = math.floor(on)
            if last is not None and k != last:
                m = go.foot(g, q)[0]
                hit.append((g, q, m.translation.copy()))
            last = k
    for i, (g, _q, p) in enumerate(sorted(hit, key=lambda r: r[0])):
        ev = events.happen(S, "step", g, p + V3((0, 0, 0.01)), 0.8)
        events.puff(S, f"{name}_kick{i}", ev, color, n=n, r=(size * 0.08, size * 1.6), wide=wide, up=up, floor=p.z, push=(0, 0.9, 0)) if not S.ghost else None
        out.append(ev)
    return hit


__all__ = ["tau"]
