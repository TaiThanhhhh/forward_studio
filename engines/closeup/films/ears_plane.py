"""Khoang máy bay của phim `ears`: ghế, cửa sổ bầu dục, hộc hành lý, cánh và thành phố ngoài cửa sổ. Khách quay mặt về −y (mũi máy bay); cửa sổ của hàng ghế chính ở phía +x."""
import math

import numpy as np
import places_kit as P
import props as Q
import rig as R
from golf_kit import airliner_wing
from mathutils import Matrix, Vector

MID, PITCH, SEAT = -1.45, 0.82, 0.45                                               # giữa lối đi, khoảng cách hàng ghế, cao mặt ghế
NEAR = (0.0, -0.47, -0.94)                                                         # cửa sổ, giữa, sát lối đi
FAR = tuple(2 * MID - x for x in NEAR)
WALL, PANE = 0.43, 0.51                                                            # vách ở ngang vai, khoảng cách cửa sổ
LOW, HIGH, EYE = 0.70, 1.50, 1.11                                                  # mảng vách có cửa sổ, tâm cửa sổ


def emit(name, color, power):
    return R.solid(name, color, rough=0.5, glow=power)


def wall_x(z):
    """Vách cong theo thân máy bay."""
    return WALL + 0.035 - 0.20 * np.clip((np.asarray(z, float) - 1.0) / 1.2, -1, 1) ** 2 * (1 + 0.6 * (np.asarray(z, float) > 1.0))


def _mats():
    return {"wall": Q.col("cabin_wall", (0.70, 0.69, 0.66), rough=0.45), "trim": Q.col("cabin_trim", (0.52, 0.53, 0.54), rough=0.35), "dark": Q.col("cabin_dark", (0.05, 0.055, 0.065), rough=0.5),
            "cloth": Q.fabric("seat_cloth", (0.050, 0.095, 0.165), 420), "head": Q.fabric("head_cloth", (0.60, 0.58, 0.54), 620), "shell": Q.col("seat_shell", (0.30, 0.31, 0.33), rough=0.42), "belt": Q.fabric("belt_web", (0.10, 0.11, 0.13), 900),
            "steel": Q.col("seat_steel", (0.62, 0.63, 0.64), rough=0.28, metal=0.9), "carpet": Q.fabric("cabin_carpet", (0.055, 0.065, 0.090), 260), "paper": Q.col("paper_card", (0.80, 0.78, 0.72), rough=0.6)}


def seat_mesh(k, m):
    """Một ghế: nệm, lưng ngả nhẹ, tựa đầu có cánh và khăn phủ, tay vịn, bàn gập và túi báo sau lưng."""
    back = Matrix.Translation((0, 0.115, 0.43)) @ Matrix.Rotation(math.radians(-13), 4, "X")
    k.box((0.44, 0.47, 0.13), (0, -0.165, 0.383), m["cloth"], 0.045).box((0.445, 0.44, 0.03), (0, -0.165, 0.305), m["shell"], 0.010)
    rows = []                                                                      # lưng ghế: mặt trước lõm đỡ lưng, hai bên gờ ôm
    for z in np.linspace(0, 0.80, 26):
        w = 0.215 - 0.030 * BKs(z, 0.50, 0.80)
        th = 0.052 + 0.020 * math.exp(-((z - 0.16) / 0.10) ** 2) + 0.022 * math.exp(-((z - 0.66) / 0.09) ** 2)
        row = []
        for a in np.linspace(0, math.tau, 44, endpoint=False):
            c, s = math.cos(a), math.sin(a)
            x = w * math.copysign(abs(c) ** 0.42, c)
            y = math.copysign(abs(s) ** 0.60, s) * th * (1 + (0.45 * abs(x / w) ** 3 if s < 0 else 0))
            row.append((x, y, z + 0.012 * (1 - abs(c)) * (z > 0.77)))
        rows.append(row)
    k.grid(rows, m["cloth"], wrap=True, mx=back)
    k.box((0.37, 0.115, 0.04), (0, 0, 0.805), m["cloth"], 0.019, mx=back)
    k.box((0.27, 0.010, 0.20), (0, -0.082, 0.665), m["head"], 0.004, mx=back).box((0.27, 0.085, 0.010), (0, -0.030, 0.832), m["head"], 0.004, mx=back)
    k.box((0.40, 0.022, 0.62), (0, 0.070, 0.43), m["shell"], 0.010, mx=back)       # vỏ sau lưng, bàn gập, khoá, túi báo
    k.box((0.37, 0.016, 0.235), (0, 0.090, 0.485), m["trim"], 0.008, mx=back).box((0.050, 0.014, 0.020), (0, 0.103, 0.62), m["steel"], 0.004, mx=back)
    k.box((0.36, 0.030, 0.19), (0, 0.092, 0.20), m["cloth"], 0.012, mx=back).box((0.14, 0.004, 0.20), (-0.06, 0.094, 0.255), m["paper"], 0.001, (0, 0.05, 0), mx=back)
    k.box((0.21, 0.012, 0.125), (0, 0.086, 0.70), m["dark"], 0.006, mx=back)
    for sd in (-1, 1):                                                             # tay vịn
        k.box((0.045, 0.36, 0.032), (0.235 * sd, -0.06, 0.655), m["dark"], 0.014).box((0.030, 0.055, 0.25), (0.235 * sd, 0.09, 0.53), m["shell"], 0.010)
    for sd in (-1, 1):
        k.tube([(0.16 * sd, -0.02, 0.30), (0.165 * sd, -0.03, 0.12), (0.17 * sd, -0.06, 0.0)], 0.018, m["steel"], n=10)
    return k


def BKs(x, a, b):  # noqa: N802
    u = min(1.0, max(0.0, (x - a) / (b - a)))
    return u * u * (3 - 2 * u)


def belt(k, m, x=0.0, y=0.0):
    """Dây an toàn đã cài, vắt ngang bụng người ngồi ở (x, y)."""
    pts = [(x - 0.205, y + 0.02, SEAT + 0.03), (x - 0.175, y - 0.10, SEAT + 0.135), (x - 0.09, y - 0.185, SEAT + 0.175), (x, y - 0.205, SEAT + 0.180), (x + 0.09, y - 0.185, SEAT + 0.175), (x + 0.175, y - 0.10, SEAT + 0.135), (x + 0.205, y + 0.02, SEAT + 0.03)]
    c = [Vector(P_) for P_ in zip(*[np.interp(np.linspace(0, 6, 50), range(7), [p[j] for p in pts]) for j in range(3)], strict=True)]
    k.grid([[tuple(p + Vector((0, 0, h))) for p in c] for h in (-0.022, 0.022)], m["belt"]).grid([[tuple(p + Vector((0, -0.0025, h))) for p in c] for h in (0.022, -0.022)], m["belt"])
    k.box((0.062, 0.012, 0.050), (x, y - 0.212, SEAT + 0.180), m["steel"], 0.005)


def _oval(a, sy, sz, e=3.0):
    c, s = math.cos(a), math.sin(a)
    q = (abs(c) ** e + abs(s) ** e) ** (-1 / e)
    return sy * c * q, sz * s * q


def half(k, m, y0, y1, *, shade=()):
    """Nửa khoang phía +x: vách có cửa sổ, hộc hành lý, sàn, trần. shade = {số cửa sổ: phần che kéo xuống}."""
    an = np.linspace(0, math.tau, 96, endpoint=False) + math.tau / 192
    n0, n1 = math.floor((y0 + 0.2) / PANE), math.ceil((y1 + 0.2) / PANE)
    half_z = (HIGH - LOW) / 2
    shades = dict(shade)
    for i in range(n0, n1 + 1):
        yc = -0.20 + PANE * i

        def ring(sy, sz, e, off, yc=yc):
            out = []
            for a in an:
                y, z = _oval(a, sy, sz, e)
                zz = (EYE + z) if e < 20 else float(np.clip((LOW + HIGH) / 2 + z, LOW, HIGH))
                out.append((float(wall_x(zz)) + off, yc + y, zz))
            return out
        k.grid([ring(PANE / 2, half_z, 60, 0), ring(0.150, 0.205, 3.0, 0), ring(0.146, 0.201, 3.0, -0.008), ring(0.134, 0.189, 3.0, -0.008), ring(0.126, 0.181, 3.0, 0.004), ring(0.112, 0.166, 2.8, 0.055), ring(0.112, 0.166, 2.8, 0.075)], m["wall"], wrap=True)
        h = shades.get(i, 0.05)
        zs = np.linspace(EYE + 0.19, EYE + 0.19 - 0.38 * h, 6)
        k.grid([[(float(wall_x(z)) + 0.030, yc + y, float(z)) for y in (-0.125, 0.125)] for z in zs], m["trim"])
        k.box((0.010, 0.10, 0.014), (float(wall_x(zs[-1])) + 0.026, yc, float(zs[-1])), m["trim"], 0.004)
    a, b = -0.20 + PANE * (n0 - 0.5), -0.20 + PANE * (n1 + 0.5)
    for zs in (np.linspace(0, LOW, 8), np.linspace(HIGH, 1.66, 5)):
        k.grid([[(float(wall_x(z)), y, float(z)) for y in np.linspace(a, b, 12)] for z in zs], m["wall"])
    prof = [(0.36, 1.60), (0.20, 1.565), (-0.10, 1.575), (-0.26, 1.60), (-0.335, 1.68), (-0.33, 1.82), (-0.24, 1.97), (-0.10, 2.06), (0.10, 2.09)]
    ys = np.arange(a, b + 0.01, 0.02)
    gap = np.array([0.004 * (abs((y - a + 0.51) % 1.02 - 0.51) < 0.011) for y in ys])           # khe giữa các hộc hành lý
    cx = np.interp(np.linspace(0, len(prof) - 1, 60), range(len(prof)), [p[0] for p in prof])
    cz = np.interp(np.linspace(0, len(prof) - 1, 60), range(len(prof)), [p[1] for p in prof])
    cx, cz = (np.convolve(np.pad(q, 3, mode="edge"), np.ones(7) / 7, "valid") for q in (cx, cz))
    k.grid([[(float(x + g), float(y), float(z + g)) for y, g in zip(ys, gap, strict=True)] for x, z in zip(cx, cz, strict=True)], m["wall"])
    k.grid([[(float(x), y, float(z)) for y in (a, b)] for x, z in ((-0.10, 2.06), (-0.5, 2.17), (-1.0, 2.22), (MID, 2.23))], m["wall"])
    k.grid([[(x, y, 0.0) for y in (a, b)] for x in (0.55, MID)], m["carpet"])
    for y in np.arange(a + 0.25, b, PITCH):                                        # cụm đèn đọc, lỗ gió, nút gọi dưới đáy hộc
        k.box((0.60, 0.20, 0.018), (0.02, y, 1.566), m["trim"], 0.006)
        for x in (-0.18, 0.02, 0.22):
            k.lathe([(0, -0.016), (0.016, -0.016), (0.024, -0.006), (0.026, 0.004)], m["dark"], (x, y + 0.045, 1.560), n=18).lathe([(0, -0.010), (0.014, -0.008), (0.020, 0.0)], m["steel"], (x, y - 0.045, 1.558), n=18)
    return a, b


def cabin(S, *, rows=(0, 1, 2, 3), front=True, taken=(), y0=-1.5, light="dusk", shade=(), far_shade=None, lamps=True):
    """Dựng khoang máy bay. rows = số hàng ghế (0 = hàng chính, 1.. = phía sau). light: dusk | night | day. taken = chỗ có người, để cài dây an toàn."""
    m = _mats()
    y1 = PITCH * max(rows) + 0.9
    k = Q.Kit()
    half(k, m, y0, y1, shade=shade)
    k.ob("cabin_near")
    k = Q.Kit()
    half(k, m, y0, y1, shade=shade if far_shade is None else far_shade)
    other = k.ob("cabin_far")
    other.matrix_world = Matrix.Translation((2 * MID, 0, 0)) @ Matrix.Diagonal((-1, 1, 1, 1))
    chair = seat_mesh(Q.Kit(), m).mesh(Q.tagged("seat"))
    for r in rows:
        for i, x in enumerate((*NEAR, *FAR)):
            Q.put(f"seat{r}_{i}", chair, None, (x, PITCH * r, 0))
    k = Q.Kit()
    for x, y in taken:
        belt(k, m, x, y)
    if taken:
        k.ob("belts")
    if front:                                                                      # vách ngăn phía trước và phía sau
        k = Q.Kit()
        for y in (y0 - 0.06, y1 + 0.30):
            for x in (0.0, 2 * MID):
                k.box((1.75, 0.05, 2.25), (x - 0.34 if x == 0 else x + 0.34, y, 1.12), m["wall"], 0.01)
        k.ob("bulkhead")
    for sd in (0, 1):
        for i in range(math.floor((y0 + 0.2) / PANE), math.ceil((y1 + 0.2) / PANE) + 1):
            x, y = WALL + 0.085, -0.20 + PANE * i
            g = Q.Kit().grid([[(x, y + a, EYE + b) for a in (-0.13, 0.13)] for b in (-0.18, 0.18)], Q.clear_glass("window_glass", (0.96, 0.97, 0.98)), False).ob(f"window_glass{sd}_{i}")
            g.visible_shadow = False
            if sd:
                g.location.x = 2 * (MID - x)
    _lights(S, light, y0, y1, lamps)
    return m


def _lights(S, light, y0, y1, lamps):
    """Đèn trần dọc khoang (dải hắt từ nóc hộc hành lý), đèn đọc; ngày hay đêm khác màu."""
    c, p = {"dusk": ((1.0, 0.80, 0.60), 9.0), "night": ((0.34, 0.46, 1.0), 2.2), "day": ((1.0, 0.95, 0.88), 15.0)}[light]
    k, glow = Q.Kit(), Q.mat(f"cove_{light}", lambda n: emit(n, c, 2.2 if light != "night" else 1.0))
    for x in (-0.20, 2 * MID + 0.20):
        k.box((0.05, y1 - y0, 0.012), (x, (y0 + y1) / 2, 2.075), glow)
    k.ob("cove_lights")
    if not lamps:
        return
    for y in np.arange(y0 + 0.5, y1 + 0.4, 1.1):
        li = R.area((MID, float(y), 2.16), (MID, float(y), 0), p, c, 1.5, size_y=0.5)
        li.visible_camera = li.visible_glossy = False


def sign(k, at, *, lit=True, mx=None, size=0.10):
    """Đèn báo thắt dây an toàn: hình hai đầu khoá và dây, kiểu thật trên trần máy bay."""
    w = size
    k.box((w * 1.25, 0.010, w), at, Q.col("sign_plate", (0.030, 0.032, 0.038), rough=0.3, coat=0.4), 0.004, mx=mx)
    ink = Q.mat("sign_ink", lambda n: emit(n, (1.0, 0.66, 0.22), 7.0 if lit else 0.15))
    x, y, z = at[0], at[1] - 0.0062, at[2]
    for sd in (-1, 1):
        k.tube([(x + sd * w * 0.52, y, z - w * 0.30), (x + sd * w * 0.40, y, z - w * 0.08), (x + sd * w * 0.20, y, z)], w * 0.045, ink, n=8, res=4, mx=mx)
    k.box((w * 0.30, 0.002, w * 0.26), (x - w * 0.12, y, z), ink, 0.0008, mx=mx).box((w * 0.18, 0.002, w * 0.13), (x + w * 0.16, y, z), ink, 0.0008, mx=mx)
    return ink


# ================================================================ bên ngoài
def wing(S, *, at=(1.55, 1.15, 0.05), flap=0.0, name="jet_wing"):
    """Cánh máy bay nhìn từ cửa sổ, đèn đầu cánh. flap độ = cánh tà thả xuống lúc hạ cánh."""
    w, _f = airliner_wing(name)
    w.location = at
    k = Q.Kit()
    if flap:
        grey = Q.grain("flap_skin", (0.50, 0.52, 0.54), (0.66, 0.68, 0.70), scale=4, bump=0.05, rough=0.35, metal=0.4)
        mx = Matrix.Rotation(-math.radians(flap), 4, "X")
        for a, b in ((0.7, 3.9), (4.1, 7.6)):
            rows = []
            for x in np.linspace(a, b, 12):
                f = x / 12
                ch, sw, dz = 4.6 - 3.1 * f, 2.8 * f, 0.55 * f
                rows.append([tuple(Vector((x, 0.46 * ch + sw, dz - 0.03)) + mx @ Vector((0, c * 0.30 * ch, t * 0.05))) for c, t in ((0, -1), (0, 1), (0.5, 0.8), (1, 0), (0.5, -0.8))])
            k.grid(rows, grey, wrap=True)
    k.ball((12.05, 2.35, 0.62), 0.05, Q.mat("nav_red", lambda n: emit(n, (1.0, 0.05, 0.03), 30.0)), 14)
    k.ob(f"{name}_more", w)
    return w


def city(S, *, drop=520.0, speed=1.6, seed=3, warm=1.0):
    """Thành phố lên đèn nhìn từ máy bay đang hạ: mặt đất tối, phố ô bàn cờ bằng hàng nghìn chấm đèn, trôi dần ra sau."""
    rnd = np.random.default_rng(seed)
    ground = Q.Kit().grid([[(x, y, -drop - 3) for x in np.linspace(-9000, 26000, 8)] for y in np.linspace(-20000, 20000, 8)], Q.grain("night_land", (0.006, 0.008, 0.013), (0.018, 0.021, 0.030), scale=0.004, bump=0, rough=1.0)).ob("land")
    ground.visible_shadow = False
    tones = (((1.0, 0.55, 0.20), 0.55), ((1.0, 0.76, 0.46), 0.30), ((0.75, 0.86, 1.0), 0.11), ((1.0, 0.16, 0.08), 0.04))
    n = 15000
    r = 500 + 15000 * rnd.random(n) ** 1.7
    th = rnd.uniform(-1.35, 1.35, n)
    x, y = r * np.cos(th), r * np.sin(th)
    step = 150.0
    on = rnd.random(n) < 0.72
    along = rnd.random(n) < 0.5
    x = np.where(on & along, np.round(x / step) * step + rnd.normal(0, 3, n), x)
    y = np.where(on & ~along, np.round(y / (step * 1.5)) * step * 1.5 + rnd.normal(0, 3, n), y)
    dens = np.array([P.fbm(np.array([a / 3000]), np.array([b / 3000]), seed, 3)[0] for a, b in zip(x, y, strict=True)])
    keep = dens > np.quantile(dens, 0.32)
    size = (1.1 + 0.00085 * r) * rnd.uniform(0.6, 1.5, n)
    kind = rnd.choice(4, n, p=[t[1] for t in tones])
    for i, (c, _p) in enumerate(tones):
        s = keep & (kind == i)
        q = np.stack([x[s], y[s], np.full(s.sum(), -drop)], 1)
        d = np.array([(1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0), (0, 0, 1.6)], float)
        co = (q[:, None] + d[None] * size[s][:, None, None]).reshape(-1, 3)
        f = np.array([(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)])
        ob = Q.put(f"city_lights{i}", P.quads(f"city_lights{i}", co, (f[None] + np.arange(len(q))[:, None, None] * 5).reshape(-1, 3), Q.mat(f"lamp{i}", lambda nn, c=c: emit(nn, c, 5.0 * warm))))
        ob.visible_shadow = False
        S.move(ob, lambda g: Vector((0, speed * (g - S.film[0]), 0)))


def dusk(S, sun=(62, 2.5), **kw):
    P.dome(S, sun=sun, **{"nishita": 0.045, "air": (0.16, 0.17, 0.30), "sunny": (1.9, 0.72, 0.28), "clouds": 0.35, "lit": (0.95, 0.45, 0.32), "shade": (0.10, 0.11, 0.20), **kw})
