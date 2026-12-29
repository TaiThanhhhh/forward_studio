"""Nơi chốn trong nhà (D-057): bộ dựng phòng và đồ nội thất, bếp, phòng khách, phòng tập, buồng chân không. Dùng qua `places`."""
import math
from types import SimpleNamespace as NS

import bpy
import numpy as np
import props as Q
import rig as R
from mathutils import Matrix, Vector
from places_kit import (asphalt_mat, begin, dome, dust, fbm, haze, imported, lawn_mat, _m, plane, planks, plaster,
    scatter, _shaft_mat, snow, soft, sunlight, tiles, tower, trees)
from props import col, grain, Kit, put


# ================================================================ phòng ốc: tường, cửa sổ, đồ nội thất hiện đại
def wall(k, p0, p1, h, m, holes=(), t=0.14, z0=0.0):
    """Tường từ p0 tới p1 (xy) có lỗ cửa holes = [(x0, x1, z0, z1)] tính dọc tường. Trả về ma trận: x dọc tường, y = ra sau tường, z lên."""
    a, b = Vector((*p0, z0)), Vector((*p1, z0))
    d, ln = (b - a).normalized(), (b - a).length
    mx = Matrix.Translation(a) @ Matrix.Rotation(math.atan2(d.y, d.x), 4, "Z")
    xs, zs = sorted({0, ln, *[q for o in holes for q in o[:2]]}), sorted({0, h, *[q for o in holes for q in o[2:4]]})
    for x0, x1 in zip(xs, xs[1:]):
        run = None
        for q0, q1 in [*zip(zs, zs[1:]), (None, None)]:
            solid = q0 is not None and not any(o[0] - 1e-6 <= x0 and x1 <= o[1] + 1e-6 and o[2] - 1e-6 <= q0 and q1 <= o[3] + 1e-6 for o in holes)
            if solid:
                run = (run[0], q1) if run else (q0, q1)
            elif run:
                k.box((x1 - x0, t, run[1] - run[0]), ((x0 + x1) / 2, t / 2, (run[0] + run[1]) / 2), m, mx=mx)
                run = None
    return mx


def window(k, mx, hole, frame, panes=2, bars=0, sill=None, t=0.14, clear=True):
    """Khung cửa sổ nhôm mảnh + kính, đặt trong một lỗ tường."""
    x0, x1, z0, z1 = hole
    w = 0.045
    for x in np.linspace(x0, x1, panes + 1):
        k.box((w, 0.07, z1 - z0), (min(max(x, x0 + w / 2), x1 - w / 2), t * 0.6, (z0 + z1) / 2), frame, 0.004, mx=mx)
    for z in np.linspace(z0, z1, bars + 2):
        k.box((x1 - x0, 0.07, w), ((x0 + x1) / 2, t * 0.6, min(max(z, z0 + w / 2), z1 - w / 2)), frame, 0.004, mx=mx)
    if clear:
        k.add([(x0, t * 0.6, z0), (x1, t * 0.6, z0), (x1, t * 0.6, z1), (x0, t * 0.6, z1)], [(0, 1, 2, 3)], Q.glass("window_glass", (0.93, 0.95, 0.95)), False, mx)
    if sill:
        k.box((x1 - x0 + 0.08, 0.20, 0.03), ((x0 + x1) / 2, -0.03, z0 - 0.015), sill, 0.006, mx=mx)


def shell(S, x0, x1, y0, y1, h, wall_m, floor_m, windows=(), doors=(), ceiling=None, skirting=None, frame=None, sill=None):
    """Căn phòng kín: windows = [(cạnh, từ, tới, z0, z1, số cánh, đố ngang)], doors = [(cạnh, từ, tới, cao)]; cạnh N (+y) S (−y) W (−x) E (+x), từ–tới tính theo toạ độ thế giới."""
    k, frame = Kit(), frame or col("frame_black", (0.022, 0.023, 0.025), rough=0.4)
    k.box((x1 - x0 + 0.3, y1 - y0 + 0.3, 0.1), ((x0 + x1) / 2, (y0 + y1) / 2, -0.05), floor_m)
    k.box((x1 - x0 + 0.3, y1 - y0 + 0.3, 0.1), ((x0 + x1) / 2, (y0 + y1) / 2, h + 0.05), ceiling or plaster("ceiling", (0.72, 0.71, 0.68)))
    side = {"N": ((x0, y1), (x1, y1), lambda v: v - x0), "S": ((x1, y0), (x0, y0), lambda v: x1 - v), "W": ((x0, y0), (x0, y1), lambda v: v - y0), "E": ((x1, y1), (x1, y0), lambda v: y1 - v)}
    for name, (a, b, to) in side.items():
        wins = [(*sorted((to(q[1]), to(q[2]))), *q[3:]) for q in windows if q[0] == name]
        drs = [(*sorted((to(q[1]), to(q[2]))), 0.0, q[3]) for q in doors if q[0] == name]
        mx = wall(k, a, b, h, wall_m[name] if isinstance(wall_m, dict) else wall_m, [w[:4] for w in wins] + drs)
        for w in wins:
            window(k, mx, w[:4], frame, *(w[4:6] or (2, 0)), sill=sill if w[2] > 0.3 else None)
        if skirting:
            ln, cuts = math.dist(a, b), sorted([d[:2] for d in drs] + [w[:2] for w in wins if w[2] < 0.1])
            at = 0.0
            for c0, c1 in [*cuts, (ln, ln)]:
                if c0 > at:
                    k.box((c0 - at, 0.016, 0.09), ((at + c0) / 2, -0.008, 0.045), skirting, 0.003, mx=mx)
                at = c1
        for d in drs:
            for x in d[:2]:
                k.box((0.07, 0.18, d[3] + 0.07), (x, 0.06, (d[3] + 0.07) / 2), skirting or frame, 0.004, mx=mx)
            k.box((d[1] - d[0] + 0.07, 0.18, 0.07), ((d[0] + d[1]) / 2, 0.06, d[3] + 0.035), skirting or frame, 0.004, mx=mx)
    return k.ob("shell")


def curtain(k, x0, x1, z0, z1, m, mx=None, folds=9, y=-0.06):
    """Rèm vải buông thành nếp."""
    us = np.linspace(0, 1, folds * 10)
    k.grid([[(x0 + (x1 - x0) * u, y - 0.035 * math.sin(u * folds * math.tau) * (0.75 + 0.5 * v), z1 + (z0 - z1) * v) for u in us] for v in np.linspace(0, 1, 5)], m, mx=mx)
    k.tube([(x0 - 0.05, y, z1 + 0.02), (x1 + 0.05, y, z1 + 0.02)], 0.011, col("frame_black", (0.022, 0.023, 0.025), rough=0.4), mx=mx)


def outside(S, view="city", time="day", floor=4, side=(0, 1), clear=180):
    """Cảnh ngoài cửa sổ: city = phố nhìn từ tầng `floor`, garden = sân vườn sát đất. side = hướng nhìn ra."""
    look = {"morning": ((-35, 14), 0.10, (0.82, 0.78, 0.72), 0.12), "day": ((-35, 34), 0.10, (0.72, 0.77, 0.83), 0.05), "evening": ((30, 5), 0.06, (0.58, 0.42, 0.42), 0.55)}.get(time)
    if look:
        dome(S, sun=look[0], nishita=look[1], air=look[2], clouds=0.4)
    else:
        dome(S, sun=(-30, 20), stops=[(0.0, (0.030, 0.034, 0.055)), (0.35, (0.006, 0.010, 0.024)), (1.0, (0.002, 0.004, 0.012))], air=(0.040, 0.040, 0.060), sunny=(0.05, 0.05, 0.07), stars=0.4)
    a, drop, rnd = math.atan2(-side[0], side[1]), -3.1 * floor if view == "city" else -0.05, R.rng(4)
    turn = lambda x, y: (x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a))
    if view == "city":
        kinds = [put(f"out{i}", tower(20 + i, 5 + i, 7 + 3 * i, 12, look[3] if look else 0.42, w, st)) for i, (w, st) in enumerate((((0.40, 0.36, 0.32), "flat"), ((0.30, 0.16, 0.11), "brick"), ((0.10, 0.11, 0.12), "glass")))]
        rows = [[], [], []]
        for i in range(24):
            x, y = -75 + 150 * ((i * 0.618) % 1), 24 + 5.5 * i
            rows[i % 3].append((*turn(x, y), drop, a + rnd.uniform(-0.08, 0.08), rnd.uniform(0.9, 1.2)))
        for i, r in enumerate(rows):
            scatter(f"outs{i}", kinds[i], r)
        k = Kit().box((400, 400, 0.1), (0, 0, drop - 0.05), asphalt_mat())
        k.ob("street")
        trees(S, "street_tree", [(*turn(-40 + 7 * i, 15), drop, 1.1) for i in range(12)], "oak", variants=1)
    else:
        plane("garden", -60, 60, -60, 60, lawn_mat(), drop)
        trees(S, "garden_tree", [(*turn(rnd.uniform(-14, 14), rnd.uniform(6.5, 22)), drop, rnd.uniform(0.7, 1.1)) for _ in range(12)], "oak", variants=2)
        trees(S, "garden_bush", [(*turn(-8 + 1.6 * i, 5.0 + rnd.uniform(-0.6, 0.9)), drop, rnd.uniform(0.8, 1.5)) for i in range(11)], "bush", variants=1)
    haze(S, 20, clear)
    return look


def oak(name="oak", dark=(0.27, 0.175, 0.095), light=(0.46, 0.33, 0.19), axis="X", rough=0.45):
    a = {"X": (0.7, 14, 14), "Y": (14, 0.7, 14), "Z": (14, 14, 0.7)}[axis]
    return grain(f"{name}{axis}", dark, light, scale=3.2, axis=a, bump=0.12, dist=0.0015, rough=rough, coat=0.1)


def books(k, x0, x1, y, z, seed=1, deep=0.16, mx=None):
    rnd, x = R.rng(seed), x0
    inks = [col(f"spine{i}", c, rough=0.6) for i, c in enumerate(((0.46, 0.43, 0.38), (0.10, 0.15, 0.17), (0.36, 0.12, 0.06), (0.06, 0.06, 0.07), (0.30, 0.31, 0.24), (0.50, 0.34, 0.14)))]
    while x < x1 - 0.05:
        w, h = rnd.uniform(0.018, 0.045), rnd.uniform(0.19, 0.27)
        if rnd.random() < 0.9:
            tilt = rnd.uniform(-0.16, 0.0) if rnd.random() < 0.1 else 0.0
            k.box((w, deep * rnd.uniform(0.85, 1.0), h), (x + w / 2, y, z + h / 2 + 0.002), rnd.choice(inks), 0.0025, (0, tilt, 0), mx=mx)
        x += w + 0.002


def big_plant(name="monstera", at=(0, 0, 0), h=1.35, leaves=17, seed=3, pot=(0.62, 0.60, 0.56), S=None):
    """Cây lá to trong chậu gốm (cây cảnh trong nhà): lá cong có gân, lay rất nhẹ."""
    rnd, k = R.rng(seed), Kit()
    leaf, stem, clay, soil = col("plant_leaf", (0.022, 0.085, 0.030), rough=0.34, coat=0.25), col("plant_stem", (0.06, 0.12, 0.03), rough=0.6), col(f"pot{pot}", pot, rough=0.55, noise=0.1, scale=80), col("soil", (0.02, 0.013, 0.008), rough=1.0)
    k.lathe([(0, 0), (0.13, 0), (0.165, 0.03), (0.185, 0.30), (0.178, 0.305), (0.165, 0.27)], clay, n=36).lathe([(0.167, 0.27), (0, 0.275)], soil, n=24)
    for i in range(leaves):
        a, r, z = i * 2.4 + rnd.uniform(-0.3, 0.3), rnd.uniform(0.18, 0.52), h * (0.45 + 0.55 * i / leaves) * rnd.uniform(0.9, 1.05)
        c, s = math.cos(a), math.sin(a)
        tip = Vector((c * r, s * r, z))
        k.tube([(0.02 * c, 0.02 * s, 0.27), (c * r * 0.35, s * r * 0.35, z * 0.7), tip], 0.0055, stem, n=5, res=4)
        w, ln, g = rnd.uniform(0.10, 0.15), rnd.uniform(0.24, 0.34), []
        out, side = Vector((c, s, 0)), Vector((-s, c, 0))
        for u in np.linspace(0, 1, 12):
            mid = tip + out * ln * u + Vector((0, 0, 0.05 * math.sin(u * 2.2) - 0.20 * u * u * ln / 0.3))
            q = w * math.sin(math.pi * min(1.0, 0.10 + 0.90 * u) ** 0.72) + 0.002
            g.append([mid + side * q * e + Vector((0, 0, 0.30 * q * abs(e) - 0.006 * math.cos(e * 14))) for e in np.linspace(-1, 1, 9)])
        k.grid(g, leaf)
    ob = k.ob(name, None, at)
    if S:
        S.move(ob, lambda g: Matrix.Translation(at) @ Matrix.Rotation(0.006 * math.sin(g / 30 * 0.9 + seed), 4, "X"))
    return ob


def sofa(k, x, y, w=2.3, m=None, yaw=0.0):
    """Sofa vải lanh thấp: nệm rời phồng, tay mỏng, chân kim loại. Ngồi mặt về −y, mặt ngồi cao 0.43 m."""
    m = m or linen("linen", (0.42, 0.39, 0.34))
    mx = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(yaw, 4, "Z")
    st, h = col("frame_black", (0.022, 0.023, 0.025), rough=0.4), w / 2
    k.box((w, 0.92, 0.17), (0, 0, 0.205), m, 0.035, mx=mx)
    for s in (-1, 1):
        k.box((0.13, 0.92, 0.36), (s * (h - 0.065), 0, 0.42), m, 0.045, mx=mx)
        _cushion(k, (s * (h - 0.13) / 2, -0.09, 0.365), ((h - 0.14), 0.74, 0.17), m, mx)
        _cushion(k, (s * (h - 0.13) / 2, 0.30, 0.63), ((h - 0.15), 0.19, 0.46), m, mx, tilt=-0.16)
        for d in (-0.38, 0.38):
            k.tube([(s * (h - 0.10), d, 0.13), (s * (h - 0.08), d, 0.0)], 0.011, st, mx=mx)
    k.box((w, 0.13, 0.42), (0, 0.42, 0.49), m, 0.045, mx=mx)


def _cushion(k, at, size, m, mx=None, tilt=0.0):
    """Gối nệm phồng: khối bo tròn với mặt hơi vồng và đường may quanh viền."""
    t = (mx or Matrix.Identity(4)) @ Matrix.Translation(at) @ Matrix.Rotation(tilt, 4, "X")
    a = np.linspace(0, math.tau, 40, endpoint=False)
    ax = [i for i in range(3) if i != int(np.argmin(size))]
    thin = int(np.argmin(size))
    rows = []
    for v in np.linspace(-1, 1, 13):
        r = (1 - abs(v) ** 3.2) ** 0.45 if abs(v) < 1 else 0.0
        r = 0.0 if abs(v) == 1 else 0.60 + 0.40 * r
        row = []
        for q in a:
            p = [0, 0, 0]
            p[ax[0]], p[ax[1]] = size[ax[0]] / 2 * Q._sq(math.cos(q), 7) * r, size[ax[1]] / 2 * Q._sq(math.sin(q), 7) * r
            p[thin] = size[thin] / 2 * math.copysign(abs(v) ** 0.6, v)
            row.append(p)
        rows.append(row)
    k.grid(rows, m, wrap=True, mx=t)


def linen(name, color):
    """Vải lanh dệt thô: sợi ngang dọc, sáng tối lẫn nhau."""
    def make(n):
        m, nt, p = R._nodes(n)
        a, b = R._noise(nt, R._coords(nt, (900, 60, 60)), 1.0, 2, 0.6), R._noise(nt, R._coords(nt, (60, 900, 900)), 1.0, 2, 0.6)
        w = _m(nt, "MULTIPLY", _m(nt, "ADD", a, b), 0.5)
        nt.links.new(R._ramp(nt, w, [(0.35, tuple(c * 0.72 for c in color)), (0.65, tuple(min(1, c * 1.12) for c in color))]), p.inputs["Base Color"])
        p.inputs["Roughness"].default_value, p.inputs["Sheen Weight"].default_value = 0.95, 0.3
        R._bump(nt, p, w, 0.35, 0.0012)
        return m
    return Q.mat(name, make)


def pendant(k, x, y, z, h, color=(0.03, 0.03, 0.032), r=0.19, power=0.0):
    """Đèn thả chụp vòm. Trả về đèn thật nếu power > 0."""
    m, inner, bulb = col(f"shade{color}", color, rough=0.35), col("shade_in", (0.80, 0.66, 0.42), rough=0.4, glow=1.4), col("bulb", (1.0, 0.80, 0.52), glow=16)
    k.tube([(x, y, h), (x, y, z + r * 0.9)], 0.0035, m, n=5).lathe([(0.02, r * 0.9), (r * 0.42, r * 0.80), (r * 0.80, r * 0.48), (r, 0)], m, (x, y, z), n=36).lathe([(r * 0.985, 0.002), (r * 0.78, r * 0.46), (r * 0.40, r * 0.77), (0, r * 0.84)], inner, (x, y, z), n=36)
    k.ball((x, y, z + r * 0.30), 0.042, bulb, 12)
    if power:
        li = R.area((x, y, z - 0.02), (x, y, 0), power, (1.0, 0.78, 0.52), r * 1.6, "DISK")
        li.visible_camera = False
        return li
    return None


# ================================================================ 20. buồng chân không khổng lồ
def vacuum_chamber(S, motes=1.0, crate=True, rig_z=16.0, door=True):
    """Buồng thử không gian khổng lồ bằng nhôm, cao 30 m: vách tấm có gân, vòm đèn, giàn treo, cửa thép dày, cửa kính phòng điều khiển, thùng mút hứng ở gốc.

    motes = lượng bụi còn trong không khí (0 = đã hút sạch); .motes trả về hai vật bụi để ẩn dần. .rig = điểm treo vật (0, 0, rig_z), .foam = cao độ mặt mút, .window = tâm cửa kính người xem."""
    begin(S, far=200.0, exposure=0.25)
    S.sky((0.004, 0.005, 0.006), 1.0)
    al, al2, dark, yel = grain("alu_panel", (0.30, 0.305, 0.31), (0.46, 0.465, 0.47), scale=1.3, axis=(1, 1, 0.25), bump=0.15, dist=0.01, rough=0.36, metal=0.9), col("alu_rib", (0.42, 0.43, 0.44), rough=0.32, metal=1.0), col("steel_dark", (0.045, 0.048, 0.052), rough=0.45, metal=0.7), col("hazard", (0.72, 0.42, 0.02), rough=0.5)
    r, h, k = 12.0, 22.0, Kit()
    n = 48
    ang = lambda i: i * math.tau / n
    gate = lambda a: door and abs(((a - math.radians(62)) + math.pi) % math.tau - math.pi) < 0.40     # cửa lớn ở phía phải sau
    for j in range(11):                                                            # vách: từng tấm nhôm cong, khe nối
        z0, z1 = j * 2.0, j * 2.0 + 1.965
        for i in range(n):
            a0, a1 = ang(i) + 0.003, ang(i + 1) - 0.003
            if gate((a0 + a1) / 2) and j < 5:
                continue
            k.add([(r * math.sin(a), r * math.cos(a), z) for a, z in ((a0, z0), (a1, z0), (a1, z1), (a0, z1))], [(0, 1, 2, 3)], al, False)
        if j % 2 == 0:
            k.tube([(r * 0.988 * math.sin(a), r * 0.988 * math.cos(a), z0) for a in np.linspace(0, math.tau, 73) if not (gate(a) and 0 < j < 5)], 0.10, al2, n=6)
    k.lathe([(r + 0.15, 0), (r + 0.15, h)], dark, n=48)
    for i in range(0, n, 3):
        if not gate(ang(i)):
            k.box((0.16, 0.30, h), (r * 0.985 * math.sin(ang(i)), r * 0.985 * math.cos(ang(i)), h / 2), al2, 0.02, (0, 0, -ang(i)))
    k.lathe([(r, h), (r * 0.96, h + 2.6), (r * 0.80, h + 5.2), (r * 0.5, h + 7.1), (r * 0.18, h + 7.9), (0, h + 8.0)], al, n=48)
    for i in range(12):
        a = i * math.tau / 12
        k.tube([(q * math.sin(a), q * math.cos(a), z) for q, z in ((r * 0.99, h), (r * 0.95, h + 2.55), (r * 0.79, h + 5.1), (r * 0.49, h + 7.0), (r * 0.17, h + 7.8))], 0.09, al2, n=6)
    floor = tiles("alu_floor", (0.115, 0.118, 0.122), (0.04, 0.04, 0.04), (2.4, 2.4), 0.30, 0.0)
    k.box((r * 2.1, r * 2.1, 0.1), (0, 0, -0.05), floor)
    for a in np.linspace(0, math.tau, 40, endpoint=False):                          # vạch vàng đen quanh vùng thả
        k.box((0.30, 0.10, 0.006), (2.6 * math.sin(a), 2.6 * math.cos(a), 0.004), yel, 0, (0, 0, -a))
    k.ob("chamber")
    if door:                                                                       # cánh cửa thép dày 1.2 m hé mở, sáng lạnh từ hành lang
        k = Kit()
        mx = Matrix.Rotation(-math.radians(62), 4, "Z") @ Matrix.Translation((0, r + 0.2, 0))
        k.box((9.6, 0.6, 10.2), (0, 0.9, 5.1), col("corridor", (0.62, 0.74, 0.85), glow=1.1), mx=mx)
        k.box((0.5, 1.3, 10.4), (-4.9, 0.2, 5.2), al2, 0.05, mx=mx).box((0.5, 1.3, 10.4), (4.9, 0.2, 5.2), al2, 0.05, mx=mx).box((10.3, 1.3, 0.5), (0, 0.2, 10.3), al2, 0.05, mx=mx)
        leaf = mx @ Matrix.Translation((4.6, -0.3, 0)) @ Matrix.Rotation(1.9, 4, "Z")
        k.box((9.4, 1.0, 9.9), (-4.7, 0, 5.0), al, 0.08, mx=leaf)
        for i in range(4):
            k.box((9.2, 0.35, 0.30), (-4.7, 0.6, 1.4 + 2.4 * i), al2, 0.04, mx=leaf).box((9.2, 0.35, 0.30), (-4.7, -0.6, 1.4 + 2.4 * i), al2, 0.04, mx=leaf)
        k.ob("door")
        li = R.area(tuple(mx @ Vector((0, 0.3, 5))), (0, 0, 1), 900, (0.70, 0.84, 1.0), 9, size_y=9)
        li.visible_camera = False
    k = Kit()                                                                      # giàn treo: dầm hộp ba thanh, tời, bốn cáp, bàn kẹp
    for s in (-1, 1):
        for y, z in ((0, 0), (0.8, 0), (0.4, 0.7)):
            k.tube([(-9.6, y - 0.4 + s * 2.2, rig_z + 2.6 + z), (9.6, y - 0.4 + s * 2.2, rig_z + 2.6 + z)], 0.05, al2, n=8)
        for i in range(24):
            x = -9.6 + 0.8 * i
            k.tube([(x, -0.4 + s * 2.2, rig_z + 2.6), (x + 0.4, s * 2.2, rig_z + 3.3), (x + 0.8, 0.4 + s * 2.2, rig_z + 2.6)], 0.022, al2, n=5)
    k.box((2.6, 4.9, 0.14), (0, 0, rig_z + 2.45), dark, 0.03).box((0.9, 0.7, 0.55), (0, 0.3, rig_z + 2.75), yel, 0.05)
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.tube([(sx * 0.62, sy * 0.38, rig_z + 2.4), (sx * 0.62, sy * 0.38, rig_z + 0.36)], 0.009, dark, n=5)
    k.box((1.5, 0.95, 0.07), (0, 0, rig_z + 0.34), al2, 0.015)
    for x in (-0.42, 0.42):
        k.box((0.16, 0.16, 0.12), (x, 0, rig_z + 0.25), dark, 0.02)
        for s in (-1, 1):
            k.box((0.02, 0.10, 0.17), (x + s * 0.07, 0, rig_z + 0.14), yel, 0.005, (0, s * 0.25, 0))
    k.ob("rig")
    foam = 0.92
    if crate:
        k, net, bead = Kit(), oak("pine_crate", (0.36, 0.24, 0.12), (0.55, 0.40, 0.23), "X", 0.7), col("foam_bead", (0.72, 0.72, 0.70), rough=0.8)
        for s in (-1, 1):
            for z in (0.12, 0.36, 0.60, 0.84):
                k.box((2.24, 0.03, 0.21), (0, s * 1.10, z), net, 0.004).box((0.03, 2.24, 0.21), (s * 1.10, 0, z), net, 0.004)
            for t in (-1, 1):
                k.box((0.09, 0.09, 0.98), (s * 1.06, t * 1.06, 0.49), net, 0.006)
        k.box((2.16, 2.16, 0.5), (0, 0, foam - 0.32), bead)
        k.ob("crate")
        rn = np.random.default_rng(4)
        m = 5200
        x, y = rn.uniform(-1.06, 1.06, m), rn.uniform(-1.06, 1.06, m)
        z = foam - 0.07 + 0.07 * fbm(x * 2.2, y * 2.2, 3, 2) + rn.uniform(-0.03, 0.02, m)
        b = R.ball((0, 0, 0), 0.026, bead, 10)
        scatter("beads", b, np.stack([x, y, z, x * 0, rn.uniform(0.7, 1.2, m)], 1))
        b.hide_render = True
    k, cons = Kit(), col("pane_warm", (1.0, 0.82, 0.60), glow=0.55)                  # phòng điều khiển sau kính dày, bên trái
    mx = Matrix.Rotation(math.radians(52), 4, "Z") @ Matrix.Translation((0, r - 0.35, 0))
    k.box((3.4, 0.5, 1.7), (0, 0, 2.6), al2, 0.06, mx=mx).box((3.0, 0.2, 1.3), (0, -0.2, 2.6), dark, 0.03, mx=mx).box((2.9, 0.02, 1.2), (0, -0.31, 2.6), cons, mx=mx)
    k.add([(-1.45, -0.36, 2.0), (1.45, -0.36, 2.0), (1.45, -0.36, 3.2), (-1.45, -0.36, 3.2)], [(0, 1, 2, 3)], Q.glass("thick_glass", (0.70, 0.86, 0.84), 1.9), False, mx)
    for i in range(18):
        a = i / 18 * math.tau
        k.lathe([(0.035, 0), (0.035, 0.03), (0, 0.03)], dark, mx=mx @ Matrix.Translation((1.60 * Q._sq(math.cos(a), 5), -0.25, 2.6 + 0.75 * Q._sq(math.sin(a), 5))) @ Matrix.Rotation(math.pi / 2, 4, "X"), n=6)
    k.ob("control")
    lamp, lit = Kit(), col("hall_lamp", (1.0, 0.93, 0.82), glow=22)
    for i in range(12):
        a = i * math.tau / 12 + 0.26
        x, y = 8.6 * math.sin(a), 8.6 * math.cos(a)
        lamp.lathe([(0.10, 0.5), (0.26, 0.30), (0.42, 0)], dark, (x, y, h + 1.2), n=20).lathe([(0.40, 0.01), (0, 0.02)], lit, (x, y, h + 1.2), n=20)
    lamp.ob("lamps")
    for a, p, c in ((0.6, 5200, (1.0, 0.92, 0.80)), (2.7, 4200, (1.0, 0.90, 0.76)), (4.6, 5200, (0.86, 0.93, 1.0))):
        li = bpy.data.lights.new("beam", "SPOT")
        li.energy, li.color, li.spot_size, li.spot_blend, li.shadow_soft_size = p * 3.2, c, 0.62, 0.7, 0.35
        ob = put("beam", li, None, (8.2 * math.sin(a), 8.2 * math.cos(a), h + 1.0))
        R.aim(ob, (0, 0, 2.0))
    cone, shaft = Kit(), _shaft_mat("beam_air", (1.0, 0.94, 0.84), 0.05 * motes)
    for a in (0.6, 2.7, 4.6):
        top, d = Vector((8.2 * math.sin(a), 8.2 * math.cos(a), h + 1.0)), Vector((0, 0, 0))
        s = Vector((math.cos(a), -math.sin(a), 0))
        cone.grid([[top - s * 0.3, top + s * 0.3], [d - s * 3.4, d + s * 3.4]], shaft)
    if motes:
        ob = cone.ob("beams")
        ob.visible_shadow = ob.visible_diffuse = ob.visible_glossy = False
    air = [dust(S, (7, 7, 6), int(700 * motes), (0.02, 0.015, 0.06), (0, 0, 2.6), 0.0040, (1.0, 0.94, 0.84), 2.2)] if motes else []
    soft((-3.2, -5.0, 3.0), (0, 0, 1.0), 240, (1.0, 0.90, 0.78), 3.0)
    R.area((0, 0, h - 1), (0, 0, 0), 1500, (0.80, 0.90, 1.0), 9).visible_camera = False
    return NS(rig=Vector((0, 0, rig_z)), foam=foam, motes=air, window=mx @ Vector((0, -0.4, 2.6)), beam=shaft)


# ================================================================ 7. bếp
def kitchen(S, time="morning", season="winter", table=True, chart=None):
    """Bếp căn hộ hiện đại: tủ xanh xám và gỗ sồi trắng, gạch men, cửa sổ lớn, máy pha cà phê, tủ lạnh thép, đèn thả, cây xanh.

    time = "dawn" (trời tối, đèn bếp bật) | "morning" | "day"; season = winter (tuyết ngoài cửa) | spring. table: bàn đảo thấp bên phải gốc (.top cao 0.90, tâm .island).
    Trả về .counter (cao 0.92; mép trước y = 1.95), .machine (vòi máy pha), .calendar (tâm tờ lịch trên tường phải, mặt hướng −x), .kettle."""
    begin(S, far=300.0, exposure=0.15 if time != "dawn" else 0.45)
    outside(S, "garden", {"dawn": "night", "morning": "morning", "day": "day"}[time])
    paint, floor, stone = plaster("kit_wall", (0.62, 0.60, 0.555)), planks("kit_floor", (0.31, 0.215, 0.13), (0.47, 0.35, 0.225)), grain("quartz_top", (0.58, 0.57, 0.545), (0.70, 0.69, 0.665), scale=7, bump=0.0, rough=0.16, coat=0.3)
    x0, x1, y0, y1, h = -2.5, 2.7, -4.6, 2.6, 2.75
    shell(S, x0, x1, y0, y1, h, paint, floor, windows=[("N", -0.55, 1.15, 1.10, 2.25, 2, 0), ("W", -2.6, -0.6, 0.25, 2.35, 2, 0)], doors=[("S", -0.6, 0.4, 2.1)], skirting=col("skirt", (0.60, 0.59, 0.56), rough=0.5), sill=stone)
    cab, wood, st, blk = col("cab_sage", (0.115, 0.150, 0.140), rough=0.42), oak("oak_white", (0.40, 0.29, 0.18), (0.58, 0.45, 0.30), "Z", 0.5), col("steel", (0.50, 0.50, 0.505), rough=0.30, metal=1.0), col("matt_black", (0.016, 0.016, 0.017), rough=0.45)
    k, yf, top = Kit(), 1.97, 0.92
    k.box((4.35, 0.62, 0.04), (-0.32, 2.29, top - 0.02), stone, 0.006).box((4.3, 0.55, 0.10), (-0.34, 2.32, 0.05), blk)
    for i in range(7):                                                             # tủ dưới: cánh phẳng, khe 3 mm, tay nắm thanh
        w = 0.62 if i != 3 else 0.60
        x = -2.18 + 0.62 * i
        if i == 5:                                                                 # lò nướng âm
            k.box((0.60, 0.03, 0.58), (x, yf + 0.005, 0.50), col("oven_glass", (0.008, 0.008, 0.009), rough=0.06, coat=1.0), 0.004).box((0.60, 0.032, 0.115), (x, yf + 0.004, 0.845), st, 0.004).tube([(x - 0.24, yf - 0.045, 0.745), (x + 0.24, yf - 0.045, 0.745)], 0.009, st)
            for q in (-0.2, -0.1, 0.1, 0.2):
                k.lathe([(0.017, 0), (0.015, -0.022), (0, -0.022)], blk, (x + q, yf - 0.012, 0.845), "Y", 18)
            k.box((0.10, 0.002, 0.03), (x, yf - 0.0125, 0.845), col("oven_led", (0.25, 0.8, 1.0), glow=2.0))
            continue
        for z0_, z1_ in ((0.11, 0.875),) if i % 3 else ((0.11, 0.36), (0.363, 0.615), (0.618, 0.875)):
            k.box((w - 0.004, 0.02, z1_ - z0_), (x, yf, (z0_ + z1_) / 2), cab, 0.0025)
            k.tube([(x - 0.10, yf - 0.032, z1_ - 0.045), (x + 0.10, yf - 0.032, z1_ - 0.045)], 0.0052, col("brass", (0.55, 0.38, 0.16), rough=0.3, metal=1.0), n=8)
    k.box((4.3, 0.56, 0.78), (-0.34, 2.32, 0.49), cab)
    tile = tiles("zellige", (0.60, 0.60, 0.56), (0.42, 0.41, 0.385), (0.13, 0.13), 0.12, 0.0, turn=(math.pi / 2, 0, 0))
    k.box((1.87, 0.012, 0.55), (-1.52, 2.594, 1.195), tile).box((1.40, 0.012, 0.55), (1.90, 2.594, 1.195), tile).box((1.75, 0.012, 0.15), (0.30, 2.594, 0.995), tile)
    for z in (1.47, 1.84):                                                         # kệ gỗ mở bên trái cửa sổ
        k.box((1.62, 0.25, 0.034), (-1.55, 2.47, z), oak("oak_white", (0.40, 0.29, 0.18), (0.58, 0.45, 0.30), "X", 0.5), 0.004)
    k.box((1.05, 0.34, 0.86), (1.98, 2.43, 1.95), wood, 0.004).box((0.003, 0.002, 0.84), (1.98, 2.258, 1.95), blk)
    por, clay, gls = col("stoneware", (0.60, 0.575, 0.52), rough=0.35, coat=0.3), col("stone_dark", (0.10, 0.12, 0.13), rough=0.4, coat=0.3), Q.glass("jar_glass", (0.90, 0.93, 0.92))
    for i in range(6):                                                             # chén bát, lọ kính trên kệ
        x = -2.22 + 0.21 * i
        k.lathe([(0, 0), (0.028, 0), (0.036, 0.02), (0.040, 0.085), (0.037, 0.085), (0.032, 0.02), (0, 0.012)], por if i % 3 else clay, (x, 2.46, 1.857), n=24)
        if i < 3:
            for j in range(4 - i):
                k.lathe([(0.03, 0), (0.068, 0.028), (0.072, 0.034), (0.06, 0.028), (0, 0.006)], por if i != 1 else clay, (-2.17 + 0.19 * i, 2.46, 1.487 + 0.013 * j), n=28)
        else:
            k.lathe([(0, 0.002), (0.044, 0.002), (0.044, 0.15), (0.040, 0.16)], gls, (-1.55 + 0.13 * (i - 3), 2.46, 1.487), n=24).lathe([(0.044, 0.16), (0.044, 0.178), (0, 0.178)], oak("oak_white", axis="Z"), (-1.55 + 0.13 * (i - 3), 2.46, 1.487), n=24)
            k.lathe([(0, 0.004), (0.041, 0.004), (0.041, 0.10), (0, 0.105)], col(f"grain{i}", ((0.20, 0.10, 0.05), (0.62, 0.52, 0.34), (0.35, 0.18, 0.08))[i - 3], rough=0.9, noise=0.8, scale=160), (-1.55 + 0.13 * (i - 3), 2.46, 1.487), n=20)
    k.box((0.56, 0.42, 0.012), (0.30, 2.26, top + 0.001), st, 0.004).box((0.50, 0.36, 0.006), (0.30, 2.26, top + 0.005), blk, 0.002)   # chậu rửa, vòi cong
    k.tube([(0.30, 2.50, top), (0.30, 2.50, top + 0.26), (0.30, 2.45, top + 0.36), (0.30, 2.34, top + 0.37), (0.30, 2.28, top + 0.29)], 0.012, blk, n=12, res=6).tube([(0.36, 2.50, top + 0.05), (0.42, 2.47, top + 0.09)], 0.007, blk)
    k.box((0.58, 0.50, 0.006), (0.92, 2.26, top + 0.003), col("oven_glass", (0.008, 0.008, 0.009)), 0.002)   # bếp từ
    for dx, dy, r in ((-0.14, -0.10, 0.085), (0.14, -0.10, 0.07), (-0.14, 0.12, 0.07), (0.14, 0.12, 0.09)):
        k.lathe([(r, 0.0065), (r - 0.003, 0.0068), (r - 0.003, 0.0065)], col("ring_grey", (0.18, 0.18, 0.18)), (0.92 + dx, 2.26 + dy, top), n=32)
    kx, ky = 1.06, 2.38
    k.lathe([(0, 0.008), (0.082, 0.008), (0.090, 0.02), (0.078, 0.13), (0.045, 0.165), (0.012, 0.17), (0.012, 0.185), (0, 0.187)], blk, (kx, ky, top), n=32)
    k.tube([(kx + 0.07, ky, top + 0.05), (kx + 0.13, ky, top + 0.10), (kx + 0.16, ky, top + 0.165)], 0.009, blk, res=4).tube([(kx - 0.05, ky, top + 0.15), (kx - 0.115, ky, top + 0.17), (kx - 0.115, ky, top + 0.08)], 0.009, oak("oak_white", axis="Z"), res=4)
    mx = Matrix.Translation((-1.28, 2.30, top))                                      # máy pha cà phê espresso
    k.box((0.29, 0.33, 0.045), (0, 0, 0.026), st, 0.008, mx=mx).box((0.29, 0.13, 0.30), (0, 0.10, 0.19), st, 0.010, mx=mx).box((0.29, 0.31, 0.105), (0, 0.0, 0.355), st, 0.014, mx=mx).box((0.25, 0.16, 0.006), (0, -0.07, 0.052), blk, 0.001, mx=mx)
    for i in range(9):
        k.box((0.23, 0.004, 0.003), (0, -0.14 + 0.017 * i, 0.0565), st, mx=mx)
    k.lathe([(0.036, 0.0), (0.036, 0.045), (0.028, 0.055)], blk, (0, -0.075, 0.255), n=28, mx=mx).lathe([(0.032, -0.020), (0.034, 0.0)], st, (0, -0.075, 0.255), n=28, mx=mx).tube([(0, -0.10, 0.245), (0, -0.215, 0.232)], 0.012, blk, radii=[0.8, 1.2], mx=mx)
    for s in (-1, 1):
        k.tube([(s * 0.004, -0.075, 0.238), (s * 0.016, -0.075, 0.222), (s * 0.016, -0.075, 0.205)], 0.005, st, mx=mx, res=3)
    k.lathe([(0.026, 0), (0.026, -0.005), (0.023, -0.008), (0, -0.008)], blk, (-0.085, -0.157, 0.355), "Y", 28, mx).box((0.002, 0.002, 0.016), (-0.082, -0.1665, 0.361), col("red_needle", (0.7, 0.03, 0.01)), mx=mx)
    for i in range(3):
        k.lathe([(0.011, 0), (0.011, -0.006), (0, -0.006)], st, (0.0 + 0.037 * i, -0.156, 0.355), "Y", 18, mx)
    k.lathe([(0.0035, -0.0062), (0, -0.0064)], col("led_white", (0.8, 0.95, 1.0), glow=5), (0.0, -0.1565, 0.355), "Y", 10, mx)
    k.tube([(0.125, -0.09, 0.30), (0.135, -0.12, 0.20), (0.13, -0.13, 0.11)], 0.0045, st, mx=mx, res=4).lathe([(0.05, 0.0), (0.075, 0.09), (0.075, 0.12), (0, 0.13)], gls, (0, 0.06, 0.41), n=24, mx=mx)
    k.box((0.36, 0.24, 0.022), (-0.72, 2.27, top + 0.011), oak("oak_white", axis="X"), 0.008, (0, 0, 0.12)).box((0.72, 0.68, 1.86), (2.30, 1.35, 0.95), st, 0.012)          # thớt, tủ lạnh hai cửa
    k.box((0.02, 0.012, 1.80), (1.945, 1.35, 0.95), blk).tube([(1.90, 1.30, 0.75), (1.90, 1.30, 1.55)], 0.009, st).tube([(1.90, 1.40, 0.75), (1.90, 1.40, 1.55)], 0.009, st)
    k.ob("units")
    imported("lemon", None, (-0.66, 2.26, top + 0.022), 0.4)
    imported("food_avocado_01", None, (-0.80, 2.29, top + 0.022), 1.4)
    plant = imported("potted_plant_04", 0.36, (-0.42, 2.44, top), 0.7)
    big_plant("ficus", (-2.05, 0.75, 0), 1.45 if season == "spring" else 1.15, 19, S=S)
    k = Kit()
    if table:                                                                      # đảo bếp gỗ sồi, ghế đẩu
        k.box((0.75, 1.50, 0.045), (1.62, -0.75, 0.878), stone, 0.006).box((0.62, 1.36, 0.80), (1.66, -0.75, 0.45), wood, 0.004).box((0.60, 1.30, 0.08), (1.66, -0.75, 0.04), blk)
        for j in range(18):
            k.box((0.012, 0.050, 0.78), (1.345, -1.40 + 0.0765 * j, 0.46), wood, 0.004)
        for y in (-1.15, -0.35):
            k.lathe([(0, 0.62), (0.17, 0.62), (0.175, 0.635), (0.17, 0.655), (0, 0.65)], wood, (1.02, y, 0), n=32)
            for i in range(4):
                a = i * math.pi / 2 + 0.785
                k.tube([(1.02 + 0.10 * math.cos(a), y + 0.10 * math.sin(a), 0.62), (1.02 + 0.19 * math.cos(a), y + 0.19 * math.sin(a), 0)], 0.010, blk)
            k.tube([(1.02 + 0.158 * math.cos(a), y + 0.158 * math.sin(a), 0.20) for a in np.linspace(0, math.tau, 25)], 0.006, blk, n=6)
        k.box((0.215, 0.305, 0.017), (1.60, -0.42, 0.91), col("alu", (0.36, 0.365, 0.37), rough=0.35, metal=0.9), 0.006, (0, 0, 0.25))
    for y in (-1.15, -0.35):
        pendant(k, 1.62, y, 1.72, h, (0.115, 0.150, 0.140), 0.155, 32 if time == "dawn" else 10)
    k.ob("island")
    if table:
        imported("wooden_bowl_02", 0.27, (1.70, -1.12, 0.90))
        for i, (n_, dx, dy, dz) in enumerate((("food_apple_01", 0.05, 0.02, 0.05), ("food_pears_asian_01", -0.05, 0.03, 0.045), ("food_apple_01", -0.01, -0.06, 0.05), ("food_lime_01", 0.01, 0.07, 0.06))):
            imported(n_, 0.078, (1.70 + dx, -1.12 + dy, 0.90 + dz), i * 1.3)
    cal = Vector((2.695, -0.35, 1.62))
    if chart:
        chart(S, cal)
    if season == "winter":                                                          # cây ngoài vườn trơ cành, tuyết phủ
        g = bpy.data.objects.get("garden")
        if g:
            g.data.materials[0] = grain("garden_snow", (0.55, 0.60, 0.70), (0.78, 0.82, 0.88), scale=2, bump=0.4, dist=0.02, rough=0.9)
        for ob in bpy.data.objects:
            if ob.name.startswith(("garden_tree_l", "garden_bush_l")):
                ob.hide_render = True
        snow(S, (7, 5, 5), 420, 0.8, (0, 5.4, 2.0), 0.008, 2)
        haze(S)
    if time == "dawn":
        for p, e, c in (((0.30, 1.6, 2.55), 45, (1.0, 0.80, 0.56)), ((-1.5, 2.2, 1.44), 9, (1.0, 0.78, 0.5))):
            R.area(p, (p[0], p[1] + 0.2, 0), e, c, 1.4, size_y=0.12).visible_camera = False
        R.area((-2.6, -1.6, 1.4), (0, -1.2, 0.9), 26, (0.40, 0.55, 1.0), 1.9, size_y=2.0).visible_camera = False
        soft((-1.6, -3.4, 2.3), (0, 0, 1.0), 34, (1.0, 0.82, 0.62), 1.6)
    else:
        warm = (1.0, 0.76, 0.50) if time == "morning" else (1.0, 0.93, 0.84)
        sunlight((-128, 24) if time == "morning" else (-120, 42), 6.0, warm, 1.0)       # nắng xiên vào cửa trái, đổ dài trên sàn
        R.area((-2.62, -1.6, 1.35), (0, -1.0, 0.9), 85, (0.86, 0.92, 1.0) if season == "winter" else (1.0, 0.95, 0.85), 1.9, size_y=2.0).visible_camera = False
        R.area((0.30, 2.70, 1.7), (0.1, 0, 0.9), 46, (0.86, 0.93, 1.0), 1.6, size_y=1.1).visible_camera = False
        soft((1.6, -3.6, 2.3), (0, 0, 1.0), 30, (1.0, 0.90, 0.78), 2.0)
        dust(S, (3.6, 4, 2.4), 80, (0.015, 0.01, 0.02), (-0.6, -0.4, 1.3), 0.0016, (1.0, 0.88, 0.66), 1.2)
    return NS(counter=top, front=yf, machine=Vector((-1.28, 2.225, top + 0.205)), island=Vector((1.62, -0.75, 0.90)), top=0.90, calendar=cal, kettle=Vector((kx, ky, top)), plant=plant)


# ================================================================ phòng khách căn hộ hiện đại
def flat(S, time="evening", tv=False, coffee=True):
    """Phòng khách hiện đại: sofa vải lanh, sàn sồi, thảm len, kệ sách, cây lớn, đèn cây vòm, cửa kính nhìn ra phố. Gốc ở giữa thảm (chỗ trống 2 × 2 m trước sofa).

    time = "evening" (đèn ấm, phố lên đèn) | "night" | "day" | "morning". .sofa = điểm ngồi (0, 1.25, 0.43), .table = mặt bàn trà bên phải (1.25, −0.1, 0.36)."""
    begin(S, far=400.0, exposure=0.25 if time in ("evening", "night") else 0.1)
    outside(S, "city", {"evening": "evening", "night": "night", "day": "day", "morning": "morning"}[time], 5, (-1, 0))
    x0, x1, y0, y1, h = -3.0, 3.1, -4.4, 2.35, 2.75
    wal, feat = plaster("flat_wall", (0.60, 0.575, 0.53)), plaster("flat_deep", (0.17, 0.205, 0.195))
    shell(S, x0, x1, y0, y1, h, {"N": feat, "S": wal, "E": wal, "W": wal}, planks("flat_floor", (0.33, 0.22, 0.13), (0.49, 0.36, 0.23)), windows=[("W", -3.3, 1.5, 0.04, 2.5, 3, 0)], doors=[("S", 1.2, 2.1, 2.1), ("E", -3.6, -2.7, 2.1)], skirting=col("skirt", (0.58, 0.565, 0.53), rough=0.5))
    k, st, wood = Kit(), col("frame_black", (0.022, 0.023, 0.025), rough=0.4), oak("oak_white", (0.38, 0.27, 0.165), (0.56, 0.43, 0.285), "X", 0.5)
    mx = Matrix.Translation((x0, 0, 0)) @ Matrix.Rotation(math.pi / 2, 4, "Z")
    sheer = linen("sheer", (0.66, 0.64, 0.59))
    curtain(k, -3.75, -3.0, 0.02, 2.62, sheer, mx, 7, 0.0 - 0.10)
    curtain(k, 1.22, 1.95, 0.02, 2.62, sheer, mx, 7, 0.0 - 0.10)
    sofa(k, 0.0, 1.55, 2.35)
    rust, sage, cream = linen("cush_rust", (0.38, 0.135, 0.055)), linen("cush_sage", (0.18, 0.22, 0.17)), linen("cush_cream", (0.60, 0.56, 0.48))
    for x, m, a in ((-0.84, rust, 0.22), (0.80, sage, -0.18), (0.52, cream, 0.05)):
        _cushion(k, (x, 1.56, 0.67), (0.43, 0.14, 0.43), m, tilt=-0.25 + a * 0.1)
    vs, w = [], 0.52                                                                # khăn len vắt tay ghế
    prof = [(-1.02, 0.12), (-1.19, 0.30), (-1.205, 0.60), (-1.17, 0.625), (-1.06, 0.625), (-1.035, 0.55), (-1.00, 0.475), (-0.85, 0.47)]
    for u in np.linspace(0, len(prof) - 1, 40):
        i = min(int(u), len(prof) - 2)
        a, b = Vector((prof[i][0], 0, prof[i][1])), Vector((prof[i + 1][0], 0, prof[i + 1][1]))
        q = a.lerp(b, u - i)
        vs.append([(q.x - 0.004 * math.sin(v * 40), 1.30 + v * w + 0.01 * math.sin(u), q.z + 0.004 + 0.006 * math.sin(v * 24 + u * 0.4)) for v in np.linspace(-0.5, 0.5, 24)])
    k.grid(vs, linen("throw", (0.52, 0.40, 0.24)))
    k.ob("sofa")
    k, wool = Kit(), linen("rug", (0.50, 0.46, 0.39))
    k.box((2.9, 2.3, 0.016), (0.05, -0.12, 0.008), wool, 0.006)
    line = linen("rug_line", (0.12, 0.13, 0.125))
    for i in range(7):                                                             # hoạ tiết kẻ mảnh kiểu Bắc Âu
        k.box((2.7, 0.018, 0.0012), (0.05, -1.05 + 0.31 * i, 0.0163), line)
    for s in (-1, 1):
        for i in range(56):
            k.tube([(0.05 + s * 1.45, -1.24 + 0.0405 * i, 0.010), (0.05 + s * 1.50, -1.24 + 0.0405 * i + 0.004 * math.sin(i * 3.0), 0.004)], 0.0035, wool, n=4)
    cx, cy = 1.30, -0.10                                                            # bàn trà bo tròn
    k.grid([[(cx + 0.33 * Q._sq(math.cos(a), 3) * r, cy + 0.52 * Q._sq(math.sin(a), 3) * r, z) for a in np.linspace(0, math.tau, 64, endpoint=False)] for r, z in ((0.02, 0.36), (0.985, 0.36), (1.0, 0.354), (1.0, 0.334), (0.98, 0.328), (0.02, 0.328))], wood, wrap=True)
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.tube([(cx + sx * 0.20, cy + sy * 0.34, 0.33), (cx + sx * 0.25, cy + sy * 0.42, 0)], 0.016, wood, radii=[1.1, 0.7])
    k.box((0.24, 0.17, 0.012), (cx + 0.02, cy - 0.26, 0.366), col("mag1", (0.52, 0.47, 0.40), rough=0.35), 0.001, (0, 0, 0.3)).box((0.22, 0.16, 0.020), (cx + 0.03, cy - 0.25, 0.382), col("mag2", (0.08, 0.15, 0.17), rough=0.5), 0.001, (0, 0, 0.1))
    k.box((0.055, 0.17, 0.016), (cx + 0.16, cy + 0.12, 0.368), st, 0.006, (0, 0, -0.3))
    x, y = 1.72, 1.95                                                               # đèn cây vòm
    k.lathe([(0, 0), (0.15, 0), (0.15, 0.02), (0.02, 0.026)], st, (x, y, 0), n=36).tube([(x, y, 0.02), (x, y, 1.25), (x - 0.10, y - 0.14, 1.72), (x - 0.36, y - 0.38, 1.88), (x - 0.56, y - 0.56, 1.76)], 0.0095, st, res=7)
    k.lathe([(0.02, 0.135), (0.10, 0.12), (0.155, 0.06), (0.165, 0)], st, (x - 0.56, y - 0.56, 1.63), n=36).lathe([(0.162, 0.002), (0.10, 0.11), (0, 0.125)], col("shade_in", (0.80, 0.66, 0.42), rough=0.4, glow=1.4), (x - 0.56, y - 0.56, 1.63), n=32).ball((x - 0.56, y - 0.56, 1.68), 0.04, col("bulb", (1.0, 0.80, 0.52), glow=16), 12)
    for i in range(5):                                                             # kệ hở khung thép, gỗ, bên phải
        k.box((0.32, 1.7, 0.028), (2.92, 1.10, 0.18 + 0.44 * i), oak("oak_white", (0.38, 0.27, 0.165), (0.56, 0.43, 0.285), "Y", 0.5), 0.003)
        rot = Matrix.Translation((2.93, 1.10, 0)) @ Matrix.Rotation(-math.pi / 2, 4, "Z")
        if i < 4:
            books(k, *((-0.80, -0.10), (0.10, 0.72), (-0.62, 0.05), (0.25, 0.80))[i], 0.0, 0.194 + 0.44 * i, 3 + i, 0.17, rot)
    for y in (0.26, 1.94):
        for x in (2.775, 3.065):
            k.box((0.022, 0.022, 1.98), (x, y, 0.99), st, 0.002)
    clay = col("stoneware", (0.60, 0.575, 0.52), rough=0.35, coat=0.3)
    k.lathe([(0, 0), (0.05, 0), (0.085, 0.07), (0.075, 0.15), (0.03, 0.21), (0.036, 0.235), (0.028, 0.235)], clay, (2.92, 1.55, 0.634), n=32).lathe([(0, 0), (0.035, 0), (0.05, 0.05), (0.05, 0.11), (0.044, 0.11)], col("stone_dark", (0.10, 0.12, 0.13), rough=0.4, coat=0.3), (2.92, 0.62, 1.514), n=28)
    for x, z, w, hh, c in ((-0.55, 1.75, 0.62, 0.82, (0.50, 0.24, 0.10)), (0.17, 1.62, 0.44, 0.56, (0.12, 0.22, 0.24)), (0.17, 2.14, 0.44, 0.30, (0.55, 0.48, 0.36))):   # tranh trừu tượng khung sồi
        k.box((w, 0.028, hh), (x, y1 - 0.014, z), wood, 0.003).box((w - 0.036, 0.030, hh - 0.036), (x, y1 - 0.016, z), col("mat_paper", (0.66, 0.64, 0.59), rough=0.8), 0.001)
        k.lathe([(min(w, hh) * 0.27, -0.0006), (0, -0.0006)], col(f"art{c}", c, rough=0.8, noise=0.3, scale=30), (x + 0.03, y1 - 0.0315, z + hh * 0.08), "Y", 48).box((w * 0.55, 0.0008, hh * 0.16), (x - 0.02, y1 - 0.0313, z - hh * 0.20), col("art_ink", (0.05, 0.055, 0.06), rough=0.8))
    if tv:
        k.box((1.45, 0.03, 0.82), (0.2, y0 + 0.05, 1.25), col("tv", (0.004, 0.004, 0.005), rough=0.08, coat=1.0), 0.006).box((1.8, 0.40, 0.34), (0.2, y0 + 0.22, 0.32), wood, 0.004)
    k.ob("furniture")
    big_plant("ficus", (-2.45, 1.75, 0), 1.75, 23, 5, S=S)
    big_plant("small_fern", (2.92, 0.72, 0.634), 0.34, 9, 8).scale = (0.42,) * 3
    if coffee:
        Q.cup(S, (0.17, 0.21, 0.20), True, "tea").root.location = (cx - 0.08, cy + 0.16, 0.36)
    if time in ("evening", "night"):
        a = soft((-1.9, -3.0, 1.9), (0, -0.1, 0.8), 46, (1.0, 0.80, 0.58), 1.3)
        lamp = R.area((1.16, 1.39, 1.62), (0.6, 0.4, 0.3), 42, (1.0, 0.74, 0.46), 0.30, "DISK")
        lamp.visible_camera = False
        R.area((2.55, 1.1, 2.55), (2.95, 1.1, 0.9), 16, (1.0, 0.74, 0.46), 1.3, size_y=0.2).visible_camera = False
        R.area((-0.3, 2.0, 2.6), (-0.3, 2.35, 1.4), 15, (1.0, 0.76, 0.5), 1.6, size_y=0.15).visible_camera = False
        R.area((-2.92, -0.9, 1.4), (0, -0.4, 0.9), 34 if time == "evening" else 20, (0.62, 0.62, 1.0) if time == "evening" else (0.38, 0.52, 1.0), 4.4, size_y=2.3).visible_camera = False
        soft((1.8, -3.6, 2.4), (0.2, 0, 0.6), 24, (1.0, 0.84, 0.66), 2.0)
    else:
        a = soft((1.9, -3.2, 2.2), (0, 0, 0.9), 36, (1.0, 0.90, 0.80), 2.0)
        sunlight((-112, 26), 5.5, (1.0, 0.80, 0.56) if time == "morning" else (1.0, 0.93, 0.84), 1.0)
        R.area((-2.92, -0.9, 1.4), (0, -0.4, 0.9), 150, (0.88, 0.94, 1.0), 4.4, size_y=2.3).visible_camera = False
    dust(S, (4, 4, 2.4), 60, (0.012, 0.01, 0.015), (0, -0.2, 1.2), 0.0014, (1.0, 0.86, 0.62), 1.0)
    return NS(sofa=Vector((0, 1.25, 0.43)), table=Vector((cx, cy, 0.36)), key=a, shelf=Vector((2.92, 1.1, 1.0)))


# ================================================================ 4. phòng tập
def gym(S, time="evening", mirror="W", people=True, rack=True):
    """Phòng tập nhỏ hiện đại buổi tối: sàn cao su, gương lớn, giá tạ tay, khung gánh tạ với đòn và bánh cao su, máy kéo cáp, máy chạy màn lớn, dải LED trần, phố ngoài kính.

    Gốc: khoảng sàn trống giữa phòng. Tường sau: giá tạ tay (.dumbbells = [Vector từng quả hàng trên]). Trái: gương (mirror=None để bỏ). .bench = ghế tập phẳng bên phải (cao 0.43)."""
    begin(S, far=300.0, exposure=0.22)
    outside(S, "city", {"evening": "evening", "night": "night", "day": "day", "morning": "morning"}[time], 1, (1, 0))
    x0, x1, y0, y1, h = -3.4, 4.2, -5.0, 3.6, 3.3
    wal, rub = plaster("gym_wall", (0.115, 0.118, 0.125)), grain("rubber_floor", (0.016, 0.016, 0.017), (0.045, 0.045, 0.047), scale=9, bump=0.25, dist=0.002, rough=0.72)
    shell(S, x0, x1, y0, y1, h, {"N": tiles("gym_brick", (0.20, 0.19, 0.18), (0.11, 0.105, 0.10), (0.24, 0.075), 0.75, turn=(math.pi / 2, 0, 0)), "S": wal, "E": wal, "W": wal}, rub, windows=[("E", -4.2, 3.0, 0.15, 2.9, 4, 1)], doors=[("S", 1.4, 2.4, 2.2)], ceiling=col("gym_ceiling", (0.035, 0.036, 0.040), rough=0.8))
    rn = np.random.default_rng(5)
    fleck = Kit().box((0.007, 0.005, 0.0004), (0, 0, 0), col("fleck", (0.16, 0.24, 0.30), rough=0.8)).ob("fleck")   # hạt EPDM lấm tấm
    n = 5200
    scatter("flecks", fleck, np.stack([rn.uniform(x0, x1, n), rn.uniform(y0, y1, n), np.full(n, 0.0005), rn.uniform(0, 6.28, n), rn.uniform(0.5, 1.5, n)], 1))
    k, blk, st, red = Kit(), col("powder_black", (0.020, 0.021, 0.023), rough=0.42), col("chrome_soft", (0.52, 0.52, 0.53), rough=0.22, metal=1.0), col("gym_accent", (0.60, 0.14, 0.02), rough=0.45)
    for x in np.arange(x0 + 1, x1, 1.0):                                             # mép tấm thảm cao su ghép
        k.box((0.004, y1 - y0, 0.0006), (x, (y0 + y1) / 2, 0.0004), col("seam", (0.004, 0.004, 0.004)))
    for y in np.arange(y0 + 1, y1, 1.0):
        k.box((x1 - x0, 0.004, 0.0006), ((x0 + x1) / 2, y, 0.0004), col("seam", (0.004, 0.004, 0.004)))
    if mirror:
        for i in range(4):
            k.box((0.012, 1.55, 2.25), (x0 + 0.012, -3.0 + 1.56 * i, 1.32), col("mirror", (0.86, 0.88, 0.88), rough=0.012, metal=1.0), 0.002)
    led = col("led_strip", (1.0, 0.86, 0.70), glow=9.0)
    cool = col("led_cool", (0.45, 0.70, 1.0), glow=7.0)
    for pts, m in (([(-2.4, -3.6), (-0.9, -1.2), (-2.4, 1.4), (-0.6, 3.0)], led), ([(0.9, -3.9), (2.6, -1.6), (0.9, 0.6), (2.6, 2.9)], led), ([(-0.9, -1.2), (0.9, 0.6)], cool), ([(-0.9, -1.2), (0.9, -3.9)], cool)):   # đèn LED gấp khúc
        for a, b in zip(pts, pts[1:]):
            d = Vector((b[0] - a[0], b[1] - a[1], 0))
            k.box((d.length, 0.045, 0.030), ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, h - 0.28), m, 0, (0, 0, math.atan2(d.y, d.x))).box((d.length + 0.03, 0.065, 0.025), ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, h - 0.252), blk, 0, (0, 0, math.atan2(d.y, d.x)))
    for x in (-2.6, 3.2):
        k.tube([(x, y0, h - 0.16), (x, y1, h - 0.16)], 0.13, col("duct", (0.10, 0.105, 0.11), rough=0.5, metal=0.4), n=18)
    spots = []                                                                      # giá tạ tay ba tầng sát tường sau
    for s in (-1, 1):
        k.box((0.06, 0.52, 0.05), (-0.55 + s * 1.30, 3.22, 0.03), blk, 0.008).box((0.06, 0.07, 1.10), (-0.55 + s * 1.30, 3.34, 0.55), blk, 0.008, (0.18, 0, 0))
    for lv, (z, y, kg) in enumerate(((0.95, 3.32, 6), (0.62, 3.22, 14), (0.28, 3.12, 24))):
        for q in (-0.10, 0.10):
            k.box((2.66, 0.05, 0.045), (-0.55, y + q, z - 0.05 - 0.035 * (q < 0)), blk, 0.006, (0.3, 0, 0))
        cnt = (11, 9, 7)[lv]
        me = Q._dumbbell_mesh(kg)
        for i in range(cnt):
            p = Vector((-0.55 - 1.17 + 2.34 * i / (cnt - 1), y, z + 0.018 + 0.0165 * kg ** 0.5 * 0.8))
            if lv == 0:
                spots.append(p)
            put(f"db{lv}_{i}", me, None, p, (0.30, 0, math.pi / 2))
    if rack:                                                                       # khung gánh tạ, đòn trên móc, giá bánh tạ
        cx, cy = 2.55, 1.9
        for sx in (-1, 1):
            for y in (cy - 0.55, cy + 0.55):
                k.box((0.075, 0.075, 2.35), (cx + sx * 0.58, y, 1.175), blk, 0.006)
                for i in range(26):
                    k.lathe([(0.0125, 0), (0.0125, -0.0385), (0, -0.0385)], st, (cx + sx * 0.58, y, 0.25 + 0.075 * i), "Y", 10)
            k.box((0.075, 1.20, 0.075), (cx + sx * 0.58, cy, 2.31), blk, 0.006).box((0.075, 1.20, 0.075), (cx + sx * 0.58, cy, 0.04), blk, 0.006).box((0.09, 0.13, 0.13), (cx + sx * 0.58, cy - 0.62, 1.36), red, 0.012)
            for z in (0.55, 0.95):
                k.lathe([(0.025, 0), (0.025, 0.24), (0, 0.24)], st, (cx + sx * 0.62, cy + 0.55, z), "X" if sx > 0 else "X", 14)
        k.tube([(cx - 0.58, cy - 0.55, 2.31), (cx + 0.58, cy - 0.55, 2.31)], 0.017, st, n=12).box((1.16, 0.075, 0.075), (cx, cy + 0.55, 2.31), blk, 0.006)
        put("rack_bar", Q.barbell_mesh((25, 20)), None, (cx, cy - 0.66, 1.43))
        for i, p_ in enumerate((20, 15, 25, 10, 20)):
            Q._plate(k, 0, {25: 0.225, 20: 0.225, 15: 0.205, 10: 0.165}[p_], 0.05, col(f"plate{p_}", Q.RUBBERS[p_], rough=0.55), st, Matrix.Translation((3.72, 2.35 + 0.10 * i, 0.24)) @ Matrix.Rotation(math.pi / 2 + 0.08, 4, "Z"))
        k.box((0.45, 0.62, 0.05), (3.72, 2.55, 0.03), blk, 0.01)
    bx, by = 1.55, 0.15                                                              # ghế tập phẳng, đường may, đinh tán
    k.box((0.29, 1.18, 0.075), (bx, by, 0.392), col("vinyl", (0.022, 0.022, 0.024), rough=0.38), 0.03).box((0.293, 1.183, 0.004), (bx, by, 0.383), red).box((0.06, 1.05, 0.05), (bx, by, 0.33), blk, 0.008)
    for s in (-1, 1):
        k.box((0.46, 0.06, 0.05), (bx, by + s * 0.50, 0.03), blk, 0.01).box((0.06, 0.06, 0.30), (bx, by + s * 0.46, 0.18), blk, 0.008, (s * 0.12, 0, 0))
    tx, ty = -2.55, 3.05                                                            # máy kéo cáp đôi
    for s in (-1, 1):
        x = tx + s * 0.55 + 0.2
        k.box((0.24, 0.20, 2.15), (x, ty, 1.075), blk, 0.01).box((0.17, 0.012, 1.35), (x, ty - 0.106, 0.80), col("stack_dark", (0.006, 0.006, 0.007)))
        for i in range(15):
            k.box((0.155, 0.10, 0.040), (x, ty - 0.07, 0.16 + 0.046 * i), col("stack", (0.12, 0.122, 0.128), rough=0.4, metal=0.7), 0.004)
        k.tube([(x, ty - 0.13, 0.86), (x, ty - 0.13, 2.05)], 0.0035, st, n=5).tube([(x + s * -0.0, ty - 0.20, 1.45), (x, ty - 0.13, 1.62), (x, ty - 0.13, 2.05)], 0.003, blk, n=5)
        k.lathe([(0.045, -0.012), (0.05, 0), (0.045, 0.012)], st, (x, ty - 0.17, 1.60), "X", 20).tube([(x - 0.06, ty - 0.21, 1.41), (x + 0.06, ty - 0.21, 1.41)], 0.014, blk).box((0.10, 0.05, 0.012), (x, ty - 0.13, 0.42), red, 0.003)
    k.box((1.35, 0.14, 0.12), (tx + 0.2, ty, 2.18), blk, 0.01)
    mat_ = col("yoga", (0.06, 0.16, 0.17), rough=0.85, noise=0.3, scale=300)
    k.box((0.62, 1.75, 0.008), (-1.95, 0.9, 0.004), mat_, 0.002, (0, 0, 0.08)).lathe([(0.0, -0.31), (0.058, -0.31), (0.058, 0.31), (0, 0.31)], mat_, (3.85, -3.9, 0.06), "Y", 20)
    for i in range(3):
        c = ((0.60, 0.14, 0.02), (0.03, 0.06, 0.16), (0.02, 0.02, 0.022))[i]
        k.ball((3.75, 0.3 + 0.62 * i, 0.10 + 0.008 * i), 0.105, col(f"kb{i}", c, rough=0.5), 24, (1, 1, 0.92)).tube([(3.68, 0.3 + 0.62 * i, 0.17), (3.675, 0.3 + 0.62 * i, 0.27), (3.75, 0.3 + 0.62 * i, 0.295), (3.825, 0.3 + 0.62 * i, 0.27), (3.82, 0.3 + 0.62 * i, 0.17)], 0.0165, col("kb_handle", (0.03, 0.03, 0.03), rough=0.5, metal=0.5), res=5)
    k.ob("gear")
    for i in range(2):
        Q.treadmill(f"gym_tm{i}", (3.3, -3.1 + 1.35 * i, 0), 90)
    if people:                                                                     # người tập phía xa, giữ phòng có hơi thở
        Q.bystander(S, lambda g: (3.3, -1.75, -90, 2.4 * g / 30), "run", shirt=(0.10, 0.28, 0.30), pants=(0.03, 0.03, 0.035), seed=2, name="runner").root.location.z = 0.18
        Q.bystander(S, lambda g: (-2.2, 2.35, 180, 0), "stand", shirt=(0.45, 0.42, 0.36), pants=(0.04, 0.05, 0.08), seed=5, name="cable_man")
    soft((-1.7, -3.2, 2.6), (0, 0, 1.15), 95, (1.0, 0.84, 0.66), 1.3)
    R.area((0.0, 0.0, h - 0.32), (0, 0.2, 0), 70, (1.0, 0.86, 0.70), 3.2, size_y=4.5).visible_camera = False
    R.area((1.9, 2.9, 2.6), (0.1, 0, 1.2), 95, (0.45, 0.66, 1.0), 0.8, size_y=1.8).visible_camera = False
    R.area((-0.55, 2.4, 2.9), (-0.55, 3.6, 1.0), 42, (1.0, 0.80, 0.58), 2.4, size_y=0.2).visible_camera = False
    if time in ("day", "morning"):
        R.area((4.1, -0.6, 1.6), (0, 0, 1.0), 200, (0.95, 0.96, 1.0), 6.5, size_y=2.6).visible_camera = False
        sunlight((100, 28), 4.5, (1.0, 0.86, 0.66), 1.0)
    dust(S, (5, 5, 2.6), 70, (0.02, 0.01, 0.02), (0, 0, 1.3), 0.0015, (1.0, 0.88, 0.70), 0.9)
    return NS(dumbbells=spots, bench=Vector((bx, by, 0.43)), mirror=x0 + 0.02, rack=Vector((2.55, 1.24, 1.43)))
