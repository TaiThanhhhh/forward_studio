"""Nơi chốn ngoài trời (D-057): mặt trăng, xa lộ, đường thử, công viên, sân sau. Dùng qua `places`."""
import math
from types import SimpleNamespace as NS

import bpy
import numpy as np
import props as Q
import rig as R
from mathutils import Euler, Matrix, Vector
from places_in import oak, wall, window
from places_kit import (asphalt_mat, begin, dome, dust, fbm, field, grass, haze, hills, lamppost, lawn_mat, LEAF,
    _leafmat, _m, _mix, plane, quads, scatter, _shaft_mat, skyline, soft, spread, sunlight, tiles, toward, trees)
from props import col, fabric, grain, Kit, put


# ================================================================ 1. mặt trăng
def _regolith(name="regolith"):
    return grain(name, (0.085, 0.083, 0.080), (0.175, 0.170, 0.163), scale=34, bump=0.9, dist=0.010, rough=1.0)


def _boot(x, y, px, py, yaw, right):
    """Độ lún của một dấu giày phi hành gia (đế gai ngang) tại các điểm x, y."""
    c, s = math.cos(yaw), math.sin(yaw)
    u, v = (x - px) * s - (y - py) * c, (x - px) * c + (y - py) * s              # u = dọc giày, mũi hướng −y khi yaw = 0
    v = v * (1 if right else -1)
    wide = 0.056 + 0.012 * np.sin(np.clip((u + 0.17) / 0.34, 0, 1) * math.pi * 1.35 - 0.6) + 0.006 * np.sign(v) * np.clip(u / 0.17, 0, 1)
    r = np.maximum(abs(u) / 0.170, 0) ** 3.2 + (abs(v) / np.maximum(wide, 0.02)) ** 3.2
    inside = 1 / (1 + np.exp(np.clip((r - 1) * 9, -30, 30)))
    ridge = 0.5 + 0.5 * np.tanh(4 * np.sin(u * math.tau / 0.036))
    return -inside * (0.030 - 0.011 * ridge) + 0.010 * np.exp(-((r - 1.45) / 0.42) ** 2)


def moon(S, sun=(-62, 17), lander=True, earth=True, flag=True, prints=True):
    """Mặt trăng: đất xám đầy hố và dấu giày, trời đen, tàu đổ bộ, Trái Đất trên cao, nắng gắt không khí. .z(x, y) = cao độ đất; .land = chỗ tàu."""
    begin(S, far=900.0, exposure=0.25)
    S.sky((0.0, 0.0, 0.0), 0.0)
    rnd = R.rng(19)
    pits = [(rnd.uniform(-60, 60), rnd.uniform(-20, 130), rnd.uniform(1.2, 9.0)) for _ in range(46)] + [(rnd.uniform(-9, 9), rnd.uniform(-7, 14), rnd.uniform(0.12, 0.75)) for _ in range(95)] + [(-6.5, 9.0, 3.2), (11, 26, 8.5)]
    pits = [p for p in pits if math.hypot(p[0], p[1]) > p[2] * 1.7 + 1.0 and math.hypot(p[0] - 5.5, p[1] - 15) > p[2] * 1.3 + 3.2]
    spot, steps = Vector((5.5, 15.0)), []
    if prints:                                                                     # lối đi từ tàu ra chỗ đứng, rồi quanh quẩn
        way = [Vector(p) for p in ((4.2, 11.5), (3.4, 8.6), (2.2, 5.6), (1.0, 2.6), (0.15, 0.55), (-0.9, -1.6), (-2.6, -2.7))]
        for w0, w1 in zip(way, way[1:]):
            n = max(1, round((w1 - w0).length / 0.62))
            for i in range(n):
                p, d = w0.lerp(w1, i / n), (w1 - w0).normalized()
                r = (len(steps) % 2) * 2 - 1
                steps.append((p.x + d.y * 0.11 * r, p.y - d.x * 0.11 * r, math.atan2(d.x, -d.y) + rnd.uniform(-0.12, 0.12), r > 0))
        steps += [(rnd.uniform(-1.9, 1.9), rnd.uniform(-2.0, 1.6), rnd.uniform(0, 6.28), i % 2 == 0) for i in range(15)]

    def z(x, y, fine=True):
        x, y = np.asarray(x, float), np.asarray(y, float)
        d = np.hypot(x, y)
        h = (fbm(x * 0.05, y * 0.05, 3, 4) - 0.5) * 3.2 * np.clip((d - 3) / 22, 0, 1) + (fbm(x * 0.7, y * 0.7, 5, 4) - 0.5) * 0.16 * np.clip((d - 0.5) / 4, 0.12, 1)
        for px, py, r in pits:
            q = np.hypot(x - px, y - py) / r
            h = h + np.where(q < 2.2, np.where(q < 1, (q * q - 1) * 0.30 * r + 0.055 * r, 0.055 * r * np.exp(-((q - 1) / 0.42) ** 2)), 0)
        if fine:
            h = h + (fbm(x * 9, y * 9, 8, 3) - 0.5) * 0.020 + (fbm(x * 34, y * 34, 9, 2) - 0.5) * 0.007
            for p in steps:
                near = (abs(x - p[0]) < 0.36) & (abs(y - p[1]) < 0.36)
                if near.any():
                    h[near] += _boot(x[near], y[near], *p)
        return h
    xs, ys = spread(2.4, 0.0125, 420, 1.055), spread(2.4, 0.0125, 420, 1.055)
    ys = ys[ys > -60]
    X, Y = np.meshgrid(xs, ys)
    grey = _regolith()
    field("regolith", xs, ys, z(X, Y), grey)
    hills("rim", grey, y=300, height=46, width=1000, seed=9, scale=0.006, depth=150, base=-6)
    rocks, rn = [], np.random.default_rng(6)
    a, r = rn.uniform(0, 6.28, 420), 1.4 + 34 * rn.random(420) ** 1.6
    for x, y, sc in zip(r * np.cos(a), r * np.sin(a) + 3, 0.02 + 0.30 * rn.random(420) ** 5):
        if math.hypot(x - 5.5, y - 15) > 3.5 and math.hypot(x, y) > 1.3:
            rocks.append((x, y, 0, rn.uniform(0, 6.28), sc))
    rocks = np.array(rocks)
    rocks[:, 2] = z(rocks[:, 0], rocks[:, 1]) - rocks[:, 4] * 0.18
    for i in range(3):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=1)
        ob = bpy.context.object
        co = np.array([tuple(v.co) for v in ob.data.vertices])
        w = 0.62 + 0.75 * fbm(co[:, 0] * 1.6 + 5 * i, co[:, 1] * 1.6 + co[:, 2] * 1.3, 20 + i, 5)
        ob.data.vertices.foreach_set("co", (co * w[:, None] * (1.0, 0.8, 0.62)).reshape(-1))
        ob.data.polygons.foreach_set("use_smooth", [True] * len(ob.data.polygons))
        ob.data.materials.append(grey)
        scatter(f"rock{i}", ob, rocks[i::3])
    land = (spot.x, spot.y, float(z([spot.x], [spot.y], False)[0]))
    if lander:
        ship = _lander().ob("lander", None, land)
        ship.rotation_euler = (0, 0, 0.35)
    if flag:
        k, pole = Kit(), col("pole", (0.6, 0.6, 0.6), rough=0.25, metal=1.0)
        k.tube([(0, 0, -0.1), (0, 0, 2.05)], 0.012, pole).tube([(0, 0, 2.04), (1.12, 0, 2.05)], 0.008, pole)
        red, white, blue = fabric("flag_red", (0.40, 0.012, 0.018), 300), fabric("flag_white", (0.72, 0.71, 0.68), 300), fabric("flag_blue", (0.012, 0.022, 0.14), 300)
        us, vs = np.linspace(0, 1, 60), np.linspace(0, 1, 27)
        ripple = lambda u, v: 0.035 * math.sin(u * 9 + v * 2) * (0.4 + 0.6 * v) + 0.018 * math.sin(u * 21 - v * 3)
        k.grid([[(1.10 * u, ripple(u, v), 2.04 - 0.70 * v - 0.015 * math.sin(u * 14)) for u in us] for v in vs], lambda c, i, j: blue if i < 14 and j < 24 else red if (i // 2) % 2 == 0 else white)
        for i in range(5):
            for j in range(6 if i % 2 == 0 else 5):
                u, v = 0.035 + 0.066 * (j + (0 if i % 2 == 0 else 0.5)), 0.05 + 0.10 * i
                k.ball((1.10 * u, ripple(u, v) - 0.004, 2.04 - 0.70 * v), 0.011, white, 6, (1, 0.2, 1))
        k.ob("flag", None, (-2.9, 6.2, float(z([-2.9], [6.2])[0]))).rotation_euler = (0, 0, -0.25)
    if earth:
        def blue_marble(n):
            m, nt, p = R._nodes(n)
            v = R._coords(nt, (1, 1, 1))
            nt.nodes["Mapping"].inputs["Rotation"].default_value = (0.5, 0.3, 1.1)
            land_ = R._ramp(nt, R._noise(nt, v, 1.5 / 14, 7, 0.55), [(0.51, (0.006, 0.026, 0.10)), (0.54, (0.10, 0.095, 0.04)), (0.62, (0.16, 0.11, 0.06))])
            cv = R._noise(nt, R._coords(nt, (1, 1, 2.4)), 2.1 / 14, 9, 0.62)
            nt.links.new(_mix(nt, R._ramp(nt, cv, [(0.50, (0, 0, 0)), (0.66, (1, 1, 1))]), land_, (0.85, 0.87, 0.90)), p.inputs["Base Color"])
            p.inputs["Roughness"].default_value = 0.55
            lw = nt.nodes.new("ShaderNodeLayerWeight")
            lw.inputs[0].default_value = 0.35
            p.inputs["Emission Color"].default_value = (0.10, 0.30, 1.0, 1)
            nt.links.new(_m(nt, "MULTIPLY", _m(nt, "POWER", lw.outputs["Facing"], 2.5), 0.9), p.inputs["Emission Strength"])
            m.cycles.emission_sampling = "NONE"
            return m
        ball = R.ball((-78, 420, 205), 14, Q.mat("earth", blue_marble), 96)
        S.value(ball, "rotation_euler", lambda g: g / 30 * 0.004, 2)
    sunlight(sun, 8.5, (1.0, 0.97, 0.92), 0.5)
    ob = soft((2.6, -3.4, 0.5), (0, 0, 1.0), 26, (0.92, 0.93, 1.0), 2.4)              # đất trăng hắt sáng lên mặt người
    return NS(z=lambda x, y: float(z([x], [y])[0]), land=Vector(land), fill=ob)


def _lander():
    """Tàu đổ bộ kiểu Apollo cao 6.4 m: tầng dưới bọc giấy vàng nhăn, bốn chân, thang; tầng trên xám gấp khúc."""
    k = Kit()

    def foil(name, c, rough=0.24):
        def make(n):
            m, nt, p = R._nodes(n)
            p.inputs["Base Color"].default_value, p.inputs["Metallic"].default_value, p.inputs["Roughness"].default_value = (*c, 1), 1.0, rough
            vo = nt.nodes.new("ShaderNodeTexVoronoi")
            vo.inputs["Scale"].default_value = 7.0
            nt.links.new(R._coords(nt), vo.inputs["Vector"])
            R._bump(nt, p, vo.outputs["Distance"], 0.9, 0.035)
            return m
        return Q.mat(name, make)
    gold, amber, grey, dark, white = foil("foil_gold", (0.72, 0.40, 0.10)), foil("foil_amber", (0.42, 0.20, 0.055)), col("lm_grey", (0.30, 0.30, 0.31), rough=0.45, metal=0.5), col("lm_dark", (0.018, 0.018, 0.020), rough=0.5), col("lm_white", (0.55, 0.54, 0.52), rough=0.6)
    octo = lambda r, z, cut=0.62: [(x * r, y * r, z) for x, y in ((1, cut * 0.72), (cut * 0.72, 1), (-cut * 0.72, 1), (-1, cut * 0.72), (-1, -cut * 0.72), (-cut * 0.72, -1), (cut * 0.72, -1), (1, -cut * 0.72))]
    k.grid([octo(1.9, 1.35), octo(2.05, 1.42), octo(2.05, 2.02), octo(2.08, 2.05), octo(2.05, 2.90), octo(1.85, 2.98)], lambda c, i, j: amber if (i * 3 + j) % 4 == 1 else dark if (i + j * 3) % 7 == 0 else gold, smooth=False, wrap=True)
    k.add(octo(1.86, 2.98), [tuple(range(8))], amber, False).add(octo(1.9, 1.35), [tuple(range(7, -1, -1))], gold, False)
    k.lathe([(0.22, 1.40), (0.32, 1.10), (0.55, 0.72), (0.66, 0.42), (0.63, 0.42), (0.50, 0.72), (0.2, 1.2)], dark, n=36)
    for i in range(4):
        a = i * math.pi / 2
        t = Matrix.Rotation(a, 4, "Z")
        foot = Vector((0, -4.0, 0.0))
        k.tube([(0, -1.95, 2.55), (0, -3.1, 1.35), foot + Vector((0, 0, 0.18))], 0.085, gold, n=10, radii=[1, 1, 0.75], mx=t).lathe([(0, 0.12), (0.18, 0.12), (0.46, 0.05), (0.48, 0.0), (0, -0.04)], gold, foot, "Z", 28, t)
        for s in (-1, 1):
            k.tube([(s * 1.0, -1.98, 1.45), (0, -3.25, 1.15)], 0.045, amber, mx=t).tube([(s * 1.1, -1.98, 2.7), (0, -2.9, 1.60)], 0.045, gold, mx=t)
        if i:
            k.tube([foot, foot + Vector((0.1, -0.15, -0.6))], 0.012, grey, mx=t)
    for s in (-1, 1):                                                              # thang và bệ bước ở chân trước
        k.tube([(s * 0.21, -2.28, 2.62), (s * 0.21, -3.62, 0.72)], 0.022, white)
    for i in range(9):
        k.tube([(-0.21, -2.28 - 0.149 * i, 2.62 - 0.211 * i), (0.21, -2.28 - 0.149 * i, 2.62 - 0.211 * i)], 0.016, white)
    k.box((0.95, 0.75, 0.05), (0, -2.35, 2.72), grey, 0.01)
    up = lambda r, z, dy=0.0, sx=1.0: [(x * r * sx, y * r + dy, z) for x, y in ((0.95, 0.35), (0.55, 0.95), (-0.55, 0.95), (-0.95, 0.35), (-1, -0.35), (-0.62, -0.92), (0.62, -0.92), (1, -0.35))]
    k.grid([up(1.05, 3.02), up(1.42, 3.25), up(1.52, 3.9), up(1.50, 4.6), up(1.22, 5.10, 0.05), up(0.75, 5.35, 0.1)], lambda c, i, j: lm if (lm := dark if (i * 5 + j * 3) % 11 == 0 else None) else white if (i + j) % 3 == 0 else grey, smooth=False, wrap=True)
    k.add(up(0.75, 5.35, 0.1), [tuple(range(8))], grey, False)
    for s in (-1, 1):                                                              # hai cửa sổ tam giác nhìn xuống
        k.add([(s * 0.18, -1.47, 4.55), (s * 0.78, -1.40, 4.62), (s * 0.40, -1.48, 4.02)], [(0, 1, 2)], dark, False)
        k.lathe([(0.52, -0.55), (0.62, -0.3), (0.62, 0.3), (0.52, 0.55), (0, 0.62)], grey, (s * 1.55, 0.25, 4.0), "Y", 20).lathe([(0, -0.62), (0.52, -0.55)], grey, (s * 1.55, 0.25, 4.0), "Y", 20)
        for y in (-1.25, 1.35):
            c = Vector((s * 1.55, y, 4.35))
            k.box((0.24, 0.24, 0.24), c, grey, 0.03).tube([c, (s * 1.0, y * 0.75, 4.2)], 0.04, dark)
            for d in ((0, 0, 1), (0, 0, -1), (s, 0, 0), (0, math.copysign(1, y), 0)):
                q = Vector(d)
                k.tube([c + q * 0.12, c + q * 0.20, c + q * 0.36], 0.045, dark, n=10, radii=[0.7, 1.0, 1.9])
    k.box((0.82, 0.08, 0.82), (0, -1.46, 3.55), dark, 0.03).box((0.70, 0.08, 0.70), (0, -1.50, 3.55), grey, 0.03)
    k.lathe([(0.42, 5.3), (0.42, 5.62), (0.36, 5.66), (0, 5.66)], grey, (0, 0.2, 0), "Z", 28)
    k.tube([(0.9, 0.7, 5.1), (1.25, 0.9, 5.9)], 0.03, white)
    k.lathe([(0.02, 0.0), (0.30, 0.09), (0.42, 0.22), (0.43, 0.22), (0.30, 0.07)], white, mx=Matrix.Translation((1.27, 0.9, 5.95)) @ Euler((-0.9, 0.35, 0)).to_matrix().to_4x4(), n=28)
    k.tube([(-0.6, 0.9, 5.2), (-0.7, 1.0, 6.6)], 0.010, white, n=5)
    return k


# ================================================================ 2. xa lộ
def traffic(S, lanes, name="flow", span=(-110, 330), seed=3, kinds=("sedan", "suv", "hatch", "sedan", "suv"), wave=None):
    """Dòng xe nền: lanes = [(x, chiều ±1, tốc độ m/s, khoảng cách m)]. chiều −1 = chạy về phía −y. wave(y, t) → bù quãng (m), để dồn ứ. Xe lặp vô tận, đúng theo khung phim."""
    tint, out = ("silver", "white", "black", "gray", "blue", "red", "white", "gray", "teal", "beige"), []
    t0, t1 = S.film[0] / 30, S.film[-1] / 30
    for n, (x, way, v, gap) in enumerate(lanes):
        k0 = math.floor((span[0] - max(way * v * t0, way * v * t1)) / gap) - 1
        k1 = math.ceil((span[1] - min(way * v * t0, way * v * t1)) / gap) + 1
        for k in range(k0, k1 + 1):
            rnd = R.rng(seed * 1009 + n * 97 + k)
            y0, dx = k * gap + rnd.uniform(-0.22, 0.22) * gap, rnd.uniform(-0.25, 0.25)
            y = lambda t, y0=y0, way=way, v=v: y0 + way * v * t + (wave(y0, t) if wave else 0.0)
            if max(y(t0), y(t1)) < span[0] or min(y(t0), y(t1)) > span[1]:
                continue
            slow = bool(wave) and rnd.random() < 0.65
            ob = Q.car_far(rnd.choice(tint), rnd.choice(kinds), braking=slow, name=f"{name}_{n}_{k}")
            turn = Matrix.Rotation(0 if way < 0 else math.pi, 4, "Z")
            S.move(ob, lambda g, y=y, x=x + dx, turn=turn: Matrix.Translation((x, y(g / 30), 0)) @ turn)
            out.append(ob)
    return out


def guardrail(k, x, y0, y1, side=1):
    st = col("rail_zinc", (0.42, 0.43, 0.44), rough=0.42, metal=0.9)
    prof = [(0.0, 0.44), (0.055, 0.47), (0.055, 0.53), (0.0, 0.58), (0.0, 0.62), (0.055, 0.67), (0.055, 0.73), (0.0, 0.76)]
    k.grid([[(x - side * a, y, z) for a, z in prof] for y in (y0, y1)], st)
    for i in range(int((y1 - y0) / 4)):
        k.box((0.10, 0.12, 0.74), (x + side * 0.08, y0 + 4 * i, 0.37), st)


def highway(S, sun=(-24, 9), flow="free", cars=True, lanes=3, city=True, gantry=True, clouds=0.45):
    """Xa lộ sáu làn lúc nắng vàng, chạy dọc trục y. Làn của ta (xe chạy về −y): x = −3.6, 0, 3.6; làn ngược ở x = 10.4, 14, 17.6.

    flow = "free" (25 m/s) | "dense" (14 m/s, xe sát nhau) | "jam" (ì ạch 1.5 m/s, đèn phanh đỏ rực). cars=False: đường trống để tự đặt xe bằng props.car.
    Làn giữa quanh gốc luôn trống 14 m mỗi đầu khi cars=True. Trả về .lanes (x), .cars."""
    begin(S, far=1400.0, exposure=0.0)
    dome(S, sun=sun, nishita=0.10, air=(0.80, 0.60, 0.44), sunny=(3.0, 1.75, 0.85), clouds=clouds, lit=(1.7, 1.15, 0.75), shade=(0.42, 0.36, 0.42), cloud_scale=0.8, band=0.20)
    road, white, yellow = asphalt_mat(), col("line_white", (0.62, 0.61, 0.57), rough=0.7), col("line_yellow", (0.60, 0.36, 0.03), rough=0.7)
    y0, y1 = -160, 900
    ys = np.linspace(y0, y1, 60)
    k = Kit()
    k.grid([[(-9.4, y, 0), (22.6, y, 0)] for y in ys], road)
    worn = grain("asphalt_worn", (0.045, 0.044, 0.043), (0.095, 0.092, 0.088), scale=70, bump=0.5, dist=0.004, rough=0.7)
    ours, theirs = (-3.6, 0.0, 3.6)[:lanes], (10.4, 14.0, 17.6)[:lanes]
    for x in (*ours, *theirs):
        for s in (-0.78, 0.78):
            k.grid([[(x + s - 0.24, y, 0.003), (x + s + 0.24, y, 0.003)] for y in (y0, y1)], worn)
    for x in (-5.45, 8.55, 19.45):
        k.box((0.15, y1 - y0, 0.004), (x, (y0 + y1) / 2, 0.005), white)
    k.box((0.15, y1 - y0, 0.004), (5.45, (y0 + y1) / 2, 0.005), yellow)
    for x in (-1.8, 1.8, 12.2, 15.8):
        for i in range(48):
            k.box((0.14, 3.0, 0.004), (x, -60 + 9 * i, 0.005), white)
            if i % 2 == 0:
                k.box((0.10, 0.10, 0.02), (x, -55.5 + 9 * i, 0.012), col("cat_eye", (1.0, 0.85, 0.5), glow=1.5))
    conc = grain("jersey", (0.14, 0.135, 0.13), (0.26, 0.25, 0.235), scale=5, bump=0.3, dist=0.006, rough=0.85)
    prof = [(0.32, 0), (0.32, 0.08), (0.16, 0.33), (0.09, 0.86), (-0.09, 0.86), (-0.16, 0.33), (-0.32, 0.08), (-0.32, 0)]
    for i in range(70):                                                            # dải phân cách ghép từng đoạn bê tông, khe hở nhìn rõ
        k.grid([[(7.0 + a, -80 + 6 * i + e, z) for a, z in prof] for e in (0.02, 5.96)], conc, smooth=False)
    guardrail(k, -8.6, y0, 520)
    guardrail(k, 21.8, y0, 520, -1)
    k.ob("road")
    lawn = lawn_mat("verge", (0.040, 0.045, 0.012), (0.13, 0.115, 0.035), 3)

    def bank(x, y):
        d = np.where(x < 7, -9.4 - x, x - 22.6)
        return np.clip(d / 9, 0, 1) ** 1.5 * 2.6 + (fbm(x * 0.06, y * 0.05, 3) - 0.45) * np.clip(d / 12, 0, 1) * 5 - 0.03
    for side, xs in ((0, -9.4 - np.linspace(0, 1, 34) ** 1.6 * 130), (1, 22.6 + np.linspace(0, 1, 34) ** 1.6 * 130)):
        xs = np.sort(xs)
        yy = np.linspace(y0, 700, 120)
        X, Y = np.meshgrid(xs, yy)
        field(f"bank{side}", xs, yy, bank(X, Y), lawn)
    zz = lambda x, y: float(bank(np.array([x]), np.array([y]))[0])
    grass(S, "roadgrass", (-13.5, -9.0, -9, 22), 34, 0.22, falloff=14, center=(-9, 0), z=bank, colors=((0.055, 0.075, 0.015), (0.22, 0.20, 0.06)), wind=7)
    rnd = R.rng(12)
    rows = [(s, y + rnd.uniform(-5, 5)) for y in range(-30, 420, 11) for s in (-1, 1)]
    spots = [((-17 - rnd.uniform(0, 16)) if s < 0 else (31 + rnd.uniform(0, 16)), y) for s, y in rows]
    trees(S, "wayside", [(x, y, zz(x, y) - 0.1, rnd.uniform(0.75, 1.25)) for x, y in spots[::2]], "oak", variants=2)
    trees(S, "waypine", [(x, y, zz(x, y) - 0.1, rnd.uniform(0.7, 1.3)) for x, y in spots[1::3]], "pine", variants=1)
    trees(S, "shrub", [((-11.5 - rnd.uniform(0, 4)), y, 0.5, rnd.uniform(0.7, 1.4)) for y in range(4, 160, 7)], "bush", variants=1)
    post = put("roadpost", lamppost(9.5, True, "road"))
    scatter("roadposts", post, [(7.0, y, 0.8, a, 1.0) for y in range(-24, 420, 36) for a in (0, math.pi)])
    if gantry:                                                                     # giá long môn: bảng xanh trơn, chỉ có mũi tên
        k, st, green = Kit(), col("post_steel", (0.30, 0.31, 0.32), rough=0.45, metal=0.8), col("sign_green", (0.010, 0.115, 0.060), rough=0.45)
        for x in (-9.0, 6.6):
            k.box((0.35, 0.35, 7.2), (x, 58, 3.6), st, 0.03)
        for z in (6.3, 7.1):
            k.box((15.8, 0.16, 0.16), (-1.2, 58, z), st)
        for i in range(12):
            k.tube([(-8.8 + 1.3 * i, 58, 6.3 + 0.8 * (i % 2)), (-7.5 + 1.3 * i, 58, 7.1 - 0.8 * (i % 2))], 0.04, st, n=6)
        for x in ours:
            k.box((3.1, 0.08, 2.0), (x, 57.7, 6.6), white, 0.03).box((3.0, 0.08, 1.9), (x, 57.68, 6.6), green, 0.03).box((0.16, 0.03, 0.75), (x, 57.62, 6.75), white)
            k.add([(x - 0.34, 57.61, 6.42), (x + 0.34, 57.61, 6.42), (x, 57.61, 5.95)], [(0, 1, 2)], white, False)
        k.ob("gantry")
    far = lawn_mat("farhill", (0.030, 0.045, 0.014), (0.090, 0.095, 0.035), 0.4)
    hills("farhills", far, y=480, height=60, width=1700, seed=4, scale=0.006, depth=260)
    if city:
        skyline("downtown", y=560, n=30, width=420, lit=0.35, tall=(12, 40), x=-60)
    fleet = []
    if cars:
        v, gap = {"free": (25.0, 42.0), "dense": (14.0, 17.0), "jam": (1.5, 7.6)}[flow]
        wave = (lambda y, t: 1.4 * math.sin(t * 0.55 + y * 0.05)) if flow == "jam" else None
        rows = [(x, -1, v * (1 + 0.06 * i), gap) for i, x in enumerate(ours)] + [(x, 1, 25.0 * (1 - 0.05 * i), 46.0) for i, x in enumerate(theirs)]
        for i, r in enumerate(rows):
            fleet += traffic(S, [r], f"flow{i}", span=(-70, 230 if flow == "free" else 130) if r[1] < 0 else (-60, 260), seed=3 + i, wave=wave if r[1] < 0 else None)
    sunlight(sun, 5.0, (1.0, 0.60, 0.30), 1.0)
    soft((-4.5, -6.5, 3.6), (0, 0, 1.0), 260, (1.0, 0.80, 0.60), 4.0)
    haze(S, 25, 300)
    return NS(lanes=ours, back=theirs, cars=fleet, z=zz)


# ================================================================ 3. đường thử vòng tròn, 22 xe
def ring_flow(n=22, length=230.0, seconds=60.0, warm=0.0, vmax=9.4, fps=30):
    """Kẹt xe ma thật: mô hình lái theo xe trước (vận tốc tối ưu + chênh lệch vận tốc). Trả về s[khung, xe] = quãng đường (m), v[khung, xe]. Từ đều tăm tắp, một nhịp phanh nhỏ lớn dần thành sóng dừng chạy ngược."""
    gap0, kappa, lam, dt = length / n, 1.05, 0.25, 1 / fps / 4
    V = lambda h: vmax / 2 * (np.tanh((h - gap0) / 3.0) + math.tanh(gap0 / 3.0))
    s, v = -np.arange(n) * gap0, np.full(n, float(V(gap0)))
    s = s + 0.12 * np.sin(np.arange(n) * 2.4)
    s[0] -= 1.0
    out_s, out_v = [], []
    for i in range(int((warm + seconds) / dt)):
        if i % 4 == 0 and i * dt >= warm:
            out_s.append(s.copy())
            out_v.append(v.copy())
        lead, lv = np.roll(s, 1), np.roll(v, 1)
        lead[0] += length
        h = lead - s
        a = np.clip(kappa * (V(h) - v) + lam * (lv - v), -6.0, 2.2)
        a = np.where(h < 5.2, np.minimum(a, -4.0), a)
        v = np.clip(v + a * dt, 0, None)
        s = s + v * dt
    return np.array(out_s), np.array(out_v)


def test_track(S, sun=(-55, 26), cars=22, jam=True, warm=0.0, radius=36.6, hero=0, people=True):
    """Đường thử hình tròn trên sân bê tông rộng, 22 xe chạy vòng (thí nghiệm kẹt xe ma). Tâm vòng ở (0, radius): gốc toạ độ nằm trên làn xe, cạnh gần máy quay nhất.

    jam=True: xe tự dồn thành sóng dừng chạy ngược; warm = số giây đã chạy trước khung 0 của phim (0 = còn đều, 40 = bắt đầu dồn, 80 = kẹt hẳn). hero = số xe dựng đủ nội thất, người lái (xe 0…hero−1).
    Trả về .cars, .pose(xe, g) → (Vector, hướng độ), .speed(xe, g) m/s, .center. Nhìn từ trên: máy ở (0, radius, 75) nhìn thẳng xuống."""
    begin(S, far=1200.0)
    dome(S, sun=sun, nishita=0.10, air=(0.66, 0.68, 0.72), sunny=(1.7, 1.35, 1.0), clouds=0.5, lit=(1.25, 1.12, 0.98))
    L, c = math.tau * radius, Vector((0, radius, 0))
    slab = tiles("apron", (0.27, 0.262, 0.248), (0.10, 0.098, 0.094), (6.0, 6.0), 0.85, 0.0)
    plane("apron", -140, 140, -90, 190, slab)
    k, road, white, red = Kit(), asphalt_mat(), col("line_white", (0.62, 0.61, 0.57), rough=0.7), col("cone", (0.75, 0.13, 0.02), rough=0.5)
    ring = lambda r0, r1, z, m, n=180: k.grid([[(c.x + r * math.sin(a), c.y - r * math.cos(a), z) for r in (r0, r1)] for a in np.linspace(0, math.tau, n + 1)], m)
    ring(radius - 2.7, radius + 2.7, 0.006, road)
    ring(radius - 0.95, radius - 0.55, 0.009, grain("rubbered", (0.012, 0.012, 0.012), (0.035, 0.034, 0.033), scale=40, bump=0.3, rough=0.6))
    ring(radius + 0.55, radius + 0.95, 0.009, Q.mats_get("rubbered"))
    ring(radius - 2.35, radius - 2.22, 0.010, white)
    ring(radius + 2.22, radius + 2.35, 0.010, white)
    for i in range(48):
        a = i * math.tau / 48
        p = (c.x + (radius - 3.6) * math.sin(a), c.y - (radius - 3.6) * math.cos(a), 0)
        k.lathe([(0.19, 0), (0.19, 0.03), (0.125, 0.035), (0.095, 0.20)], red, p, n=14).lathe([(0.095, 0.20), (0.070, 0.33)], white, p, n=14).lathe([(0.070, 0.33), (0.030, 0.62), (0, 0.63)], red, p, n=14)
    k.ob("ring")
    k, st, lit = Kit(), col("mast_steel", (0.35, 0.36, 0.37), rough=0.4, metal=0.9), col("mast_cam", (0.02, 0.02, 0.022), rough=0.4)
    k.tube([(0, 0, 0), (0, 0, 9.0)], 0.10, st, n=12, radii=[1.4, 0.7]).lathe([(0.9, 0), (0.9, 0.25), (0, 0.25)], slab, n=24)   # cột giữa vòng có camera 360°
    for i in range(3):
        a = i * math.tau / 3
        k.tube([(0, 0, 6), (2.6 * math.cos(a), 2.6 * math.sin(a), 0.05)], 0.02, st, n=6)
    k.lathe([(0, 8.9), (0.22, 8.95), (0.24, 9.2), (0.12, 9.35), (0, 9.38)], lit, n=24).ob("mast", None, c)
    k, awn, wood = Kit(), fabric("tent", (0.70, 0.69, 0.66), 60), col("table_top", (0.60, 0.58, 0.54), rough=0.4)
    for s in (0, 1):                                                               # lều kỹ thuật: bàn, màn hình, ghế
        x = c.x - 7 + 8 * s
        for a, b in ((-1.5, -1.5), (1.5, -1.5), (-1.5, 1.5), (1.5, 1.5)):
            k.tube([(x + a, c.y + 5 + b, 0), (x + a, c.y + 5 + b, 2.2)], 0.025, st)
        k.grid([[(x + 1.6 * a, c.y + 5 + 1.6 * b, 2.2 + 0.75 * (1 - max(abs(a), abs(b)))) for a in (-1, -0.5, 0, 0.5, 1)] for b in (-1, -0.5, 0, 0.5, 1)], awn)
        k.box((2.0, 0.7, 0.04), (x, c.y + 5, 0.74), wood, 0.01).box((0.62, 0.03, 0.38), (x - 0.4, c.y + 5.1, 1.0), lit, 0.01).box((0.58, 0.004, 0.34), (x - 0.4, c.y + 5.083, 1.0), col("tent_screen", (0.10, 0.45, 0.60), glow=1.2))
        for q in (-0.9, 0.9):
            k.box((0.04, 0.6, 0.74), (x + q, c.y + 5, 0.37), st)
    k.ob("tents")
    far, rnd = lawn_mat("farhill", (0.030, 0.045, 0.014), (0.090, 0.095, 0.035), 0.4), R.rng(8)
    k = Kit()
    for i in range(22):                                                            # hàng rào và nhà xưởng hiện đại phía xa
        k.box((0.06, 0.06, 2.4), (-130 + 12 * i, 150, 1.2), st)
    k.box((262, 0.02, 2.3), (0, 150, 1.2), Q.glass("fence_mesh", (0.72, 0.74, 0.75)))
    hall, blue = grain("hall", (0.42, 0.43, 0.44), (0.52, 0.53, 0.54), scale=2, axis=(9, 9, 0.1), bump=0.3, dist=0.02, rough=0.5, metal=0.2), col("hall_blue", (0.03, 0.10, 0.20), rough=0.4)
    for x, w, h in ((-62, 60, 11), (8, 46, 9), (70, 54, 12)):
        k.box((w, 26, h), (x, 184, h / 2), hall, 0.1).box((w + 0.4, 26.4, 1.0), (x, 184, h - 0.4), blue, 0.05)
        for j in range(int(w / 9)):
            k.box((5.4, 0.3, 5.0), (x - w / 2 + 6 + 9 * j, 170.95, 2.5), Q.mats_get("mast_cam") if j % 2 else white, 0.05)
    k.ob("works")
    plane("outfield", -700, 700, 190, 420, far, -0.1)
    hills("farhills", far, y=330, height=44, width=1500, seed=11, scale=0.007, depth=200)
    trees(S, "edge", [(rnd.uniform(-160, 160), rnd.uniform(205, 250), 0, rnd.uniform(0.9, 1.5)) for _ in range(60)], "oak", variants=2, wind=0)
    dist, vel = ring_flow(cars, L, (S.total + 60) / 30, warm) if jam else (np.array([[(g / 30) * 8.33 - i * L / cars for i in range(cars)] for g in range(S.total + 60)]), np.full((S.total + 60, cars), 8.33))
    fix = lambda g: int(np.clip(round(g), 0, len(dist) - 1))
    off = -float(dist[0][0])

    def pose(i, g):
        """Xe chạy ngược chiều kim đồng hồ nhìn từ trên; ở gốc toạ độ xe chạy về +x."""
        a = (dist[fix(g)][i] + off) / radius
        return Vector((c.x + radius * math.sin(a), c.y - radius * math.cos(a), 0)), math.degrees(a) + 90
    fleet, tint = [], ("white", "silver", "blue", "white", "gray", "red", "black", "silver", "teal", "white", "orange")
    acc = np.gradient(vel, axis=0) * 30
    for i in range(cars):
        kind = ("sedan", "hatch", "suv", "sedan", "hatch")[i % 5]
        lamp = lambda g, i=i: 10.0 if acc[fix(g)][i] < -0.45 or vel[fix(g)][i] < 0.25 else 0.6
        if i < hero:
            o = Q.car(tint[i % len(tint)], kind, name=f"track{i}")
            o.drive(S, lambda g, i=i: (*pose(i, g)[0][:2], pose(i, g)[1], dist[fix(g)][i]), lamp)
            fleet.append(o)
            continue
        ob = Q.car_far(tint[i % len(tint)], kind, name=f"track{i}")
        red_ = R.solid(f"{S.name}|tail_track{i}", (1.0, 0.035, 0.012), rough=0.2, glow=0.6)
        red_.cycles.emission_sampling = "NONE"
        for q in ob.material_slots:
            if q.material and "|tail_" in q.material.name:
                q.material = red_
        S.value(Q.glow(red_), "default_value", lamp)
        S.move(ob, lambda g, i=i: Matrix.Translation(pose(i, g)[0]) @ Matrix.Rotation(math.radians(pose(i, g)[1]), 4, "Z"))
        fleet.append(NS(root=ob, body=ob))
    if people:
        for i, (x, y, a) in enumerate(((c.x - 6.2, c.y + 3.9, 170), (c.x + 1.6, c.y + 3.6, 200), (c.x - 1.2, c.y - 1.5, 10), (c.x + 3.0, c.y - 2.2, -20))):
            Q.bystander(S, lambda g, x=x, y=y, a=a: (x, y, a, 0), "stand", shirt=((0.75, 0.32, 0.03), (0.05, 0.14, 0.25), (0.6, 0.6, 0.56), (0.30, 0.05, 0.04))[i], seed=i, name=f"crew{i}")
    sunlight(sun, 4.4, (1.0, 0.86, 0.68), 0.6)
    haze(S, 40, 420)
    return NS(cars=fleet, pose=pose, speed=lambda i, g: float(vel[fix(g)][i]), center=c, radius=radius)


# ================================================================ 6. công viên
def park(S, time="morning", people=True, benches=True, shafts=True, path=3.4):
    """Công viên thành phố: lối đi lát uốn nhẹ dọc trục y, hàng cây lá thật, cỏ, ghế gỗ hiện đại, đèn LED, người chạy bộ và dạo ở xa, chung cư sau tán cây.

    time = "morning" | "evening" | "autumn". Trả về .bench (chỗ ngồi gần nhất: Vector, hướng độ), .way(y) = x giữa lối đi."""
    look = {"morning": NS(sun=(-48, 21), power=4.6, color=(1.0, 0.80, 0.55), sky=0.10, air=(0.70, 0.76, 0.80), sunny=(2.2, 1.65, 1.0), leaf="summer", on=False),
            "evening": NS(sun=(38, 7), power=3.6, color=(1.0, 0.50, 0.24), sky=0.09, air=(0.66, 0.46, 0.42), sunny=(2.6, 1.25, 0.55), leaf="summer", on=True),
            "autumn": NS(sun=(-40, 15), power=4.8, color=(1.0, 0.72, 0.44), sky=0.09, air=(0.78, 0.68, 0.56), sunny=(2.6, 1.75, 0.95), leaf="autumn", on=False)}[time]
    begin(S, far=700.0, exposure=0.10 if time != "evening" else 0.35)
    dome(S, sun=look.sun, nishita=look.sky, air=look.air, sunny=look.sunny, clouds=0.42, lit=tuple(c * 1.3 for c in look.color), shade=(0.45, 0.46, 0.52))
    way = lambda y: 1.7 * math.sin(np.clip(y, 0, 400) * 0.045) * min(1.0, max(0.0, y) / 12)
    ways = np.vectorize(way)
    pave = tiles("paving", (0.34, 0.315, 0.28), (0.13, 0.12, 0.105), (0.40, 0.20), 0.75)
    edge, k = col("kerb", (0.30, 0.295, 0.28), rough=0.8), Kit()
    ys = np.concatenate([np.linspace(-120, 0, 20), np.linspace(2, 260, 90)])
    k.grid([[(way(y) - path / 2, y, 0.0), (way(y) + path / 2, y, 0.0)] for y in ys], pave)
    for s in (-1, 1):
        k.grid([[(way(y) + s * (path / 2 + a), y, z) for a, z in ((0, 0.0), (0, 0.035), (0.08, 0.035), (0.08, -0.05))] for y in ys], edge, smooth=False)
    k.ob("path")
    lawn = lawn_mat("lawn", (0.026, 0.055, 0.011), (0.085, 0.135, 0.028)) if time != "autumn" else lawn_mat("lawn", (0.045, 0.058, 0.014), (0.13, 0.135, 0.035))
    z = lambda x, y: (fbm(x * 0.06, y * 0.06, 7) - 0.5) * 2.4 * np.clip((abs(x - ways(y)) - path / 2 - 0.3) / 9, 0, 1) - 0.012 * (abs(x - ways(y)) < path / 2 + 0.1)
    xs, yy = spread(5, 0.4, 160, 1.12), np.concatenate([np.linspace(-130, -47, 24), np.linspace(-45, 30, 90), np.linspace(32, 260, 60)])
    X, Y = np.meshgrid(xs, yy)
    field("lawn", xs, yy, z(X, Y) - 0.03 * (abs(X - ways(Y)) < path / 2 + 0.3), lawn)
    one = lambda x, y: float(z(np.array([x]), np.array([y]))[0])
    off = lambda x, y: abs(x - ways(y)) > path / 2 + 0.10
    grass(S, "grass", (-9, 9, -7, 15), 95, 0.075, off, falloff=7, z=z, colors=((0.030, 0.075, 0.012), (0.125, 0.20, 0.035)) if time != "autumn" else ((0.055, 0.075, 0.014), (0.21, 0.19, 0.045)))
    rnd, spots = R.rng(21), []
    for y in range(-14, 150, 8):                                       # hai hàng cây dọc lối đi rồi rừng thưa phía sau
        for s in (-1, 1):
            spots.append((way(y) + s * (path / 2 + 2.9 + rnd.uniform(0, 0.8)), y + rnd.uniform(-1, 1)))
    spots = [q for q in spots if math.hypot(q[0], q[1]) > 4.0 and not (abs(q[0]) < 6.5 and -9 < q[1] < -1.5)]
    wild = [(s * rnd.uniform(13, 70), rnd.uniform(-5, 170)) for s in (-1, 1) for _ in range(34)] + [(rnd.uniform(-45, 45), -rnd.uniform(16, 90)) for _ in range(36)]
    trees(S, "avenue", [(x, y, one(x, y) - 0.05, rnd.uniform(0.85, 1.15)) for x, y in spots], "oak", look.leaf, 3, leaves=24000)
    trees(S, "birch", [(x, y, one(x, y) - 0.05, rnd.uniform(0.9, 1.3)) for x, y in wild[::3]], "birch", look.leaf if time == "autumn" else "spring", 2)
    trees(S, "wood", [(x, y, one(x, y) - 0.05, rnd.uniform(0.9, 1.5)) for x, y in [q for i, q in enumerate(wild) if i % 3]], "oak", look.leaf, 2)
    trees(S, "hedge", [(s * rnd.uniform(6.5, 9.5) + way(y), y, one(s * 8 + way(y), y) - 0.05, rnd.uniform(0.8, 1.5)) for y in [*range(-60, -9, 6), *range(6, 90, 5)] for s in (-1, 1)], "bush", look.leaf if time == "autumn" else "summer", 2)
    if benches:
        b = put("bench", Q.bench_mesh())
        scatter("benches", b, [(way(y) - path / 2 - 0.75, y, 0, math.pi / 2, 1) for y in (4.2, 20, 36)] + [(way(y) + path / 2 + 0.75, y, 0, -math.pi / 2, 1) for y in (12, 28, 44)])
    bins = Kit().box((0.42, 0.42, 0.95), (0, 0, 0.475), col("bin", (0.045, 0.05, 0.052), rough=0.45, metal=0.4), 0.02).box((0.30, 0.44, 0.12), (0, 0, 0.78), col("bin_slot", (0.005, 0.005, 0.005)), 0.01).ob("bin")
    scatter("bins", bins, [(way(5.8) - path / 2 - 0.7, 5.8, 0, 0, 1), (way(30) + path / 2 + 0.7, 30, 0, 0, 1)])
    p = put("post", lamppost(4.2, look.on))
    scatter("posts", p, [(way(y) + (path / 2 + 0.45) * s, y, 0, 0, 1) for i, y in enumerate(range(8, 130, 14)) for s in ((-1) ** i,)])
    if look.on:
        for y in (8, 22):
            i = (y - 8) // 14
            li = R.area((way(y) + (path / 2 + 0.45) * (-1) ** i, y, 4.15), (way(y), y, 0), 130, (1.0, 0.72, 0.42), 0.5)
            li.visible_camera = False
    skyline("blocks", y=230, n=20, width=360, lit=0.10 if time != "evening" else 0.5, tall=(7, 20), x=20)
    skyline("blocks2", y=-200, n=12, width=300, lit=0.10 if time != "evening" else 0.5, tall=(7, 16), deep=40)
    if people:
        jog = [((0.12, 0.40, 0.42), (0.02, 0.02, 0.025), "run", 2.9, 26, -1, -0.5), ((0.50, 0.12, 0.05), (0.03, 0.035, 0.05), "run", 2.7, 44, 1, 0.7), ((0.45, 0.42, 0.36), (0.05, 0.07, 0.12), "walk", 1.3, 19, -1, 0.8),
               ((0.05, 0.06, 0.08), (0.18, 0.15, 0.11), "walk", 1.25, 19.4, -1, 1.35), ((0.30, 0.06, 0.10), (0.05, 0.05, 0.06), "walk", 1.35, 33, 1, -0.9)]
        for i, (a, b, gait, v, y0, d, x) in enumerate(jog):
            def go(g, v=v, y0=y0, d=d, x=x):
                y = y0 + d * v * (g - S.total / 2) / 30 * 0.8
                y = max(9.5, y) if d < 0 else y
                e = 0.4
                return way(y) + x, y, math.degrees(math.atan2(way(y + e) - way(y - e), 2 * e)) * -1 + (0 if d < 0 else 180), v * g / 30
            Q.bystander(S, go, gait, shirt=a, pants=b, seed=i, name=f"stroll{i}")
    if time == "autumn":
        lf = _leafmat("leaf_autumn", *LEAF["autumn"])
        leaf = put("fallen", quads("fallen", np.array([[0, -0.045, 0], [0.028, 0, 0.012], [0, 0.05, 0.004], [-0.028, 0, 0.010]]), np.array([[0, 1, 2, 3]]), lf, False))
        rn = np.random.default_rng(3)
        x, y = rn.uniform(-9, 9, 5200), rn.uniform(-6, 26, 5200)
        scatter("litter", leaf, np.stack([x, y, z(x, y) + 0.012, rn.uniform(0, 6.28, 5200), rn.uniform(0.7, 1.4, 5200), rn.uniform(-0.3, 0.3, 5200), rn.uniform(-0.3, 0.3, 5200)], 1))
        for i in range(26):                                                        # lá rơi xoay tròn
            q = R.rng(300 + i)
            o, x0, y0, t0, v = put(f"fall{i}", leaf.data), q.uniform(-4, 4), q.uniform(-1.5, 11), q.uniform(0, 9), q.uniform(0.6, 1.0)
            S.move(o, lambda g, x0=x0, y0=y0, t0=t0, v=v, i=i: Matrix.Translation((x0 + 0.5 * math.sin(g / 30 * 1.6 + i), y0 + 0.3 * math.cos(g / 30 * 1.1 + i), max(0.02, 5.5 - ((g / 30 + t0) % (5.5 / v)) * v))) @ Euler((g / 30 * 2.1 + i, 0.8 * math.sin(g / 30 * 1.7 + i), g / 30 * 1.3 + i)).to_matrix().to_4x4())
    if shafts and time != "evening":                                                # nắng xiên qua tán lá: vệt sáng mỏng, mép mềm
        m = _shaft_mat("sunshaft", look.color, 0.16)
        k, d = Kit(), toward(look.sun)
        for _ in range(9):
            a = Vector((rnd.uniform(-7, 7), rnd.uniform(7, 24), 0))
            w = rnd.uniform(0.25, 0.8)
            side = d.cross(Vector((0, 1, 0))).normalized() * w
            top = a + d * 13
            k.grid([[a - side * 1.4, a + side * 1.4], [top - side, top + side]], m)
        ob = k.ob("shafts")
        ob.visible_shadow = ob.visible_diffuse = ob.visible_glossy = False
    sunlight(look.sun, look.power, look.color, 0.8)
    soft((2.6, -4.2, 2.6), (0, 0, 1.15), 60 if time != "evening" else 90, (1.0, 0.86, 0.70) if time != "evening" else (1.0, 0.70, 0.46), 2.6)
    if time != "autumn":
        dust(S, (9, 12, 4), 130, (0.10, 0.03, 0.02), (0, 4, 1.8), 0.0032, (1.0, 0.92, 0.70), 1.0)
    haze(S, 16, 210)
    return NS(bench=(Vector((way(4.2) - path / 2 - 0.75, 4.2, 0)), 90.0), way=way, z=one)


# ================================================================ sân sau nhà
def backyard(S, sun=(64, 25), porch=True, laundry=True, stuff=True):
    """Sân sau nhà ngoại ô chiều muộn: cỏ thật, hàng rào gỗ đứng, hiên gỗ đang đóng dở (bên trái, x ≈ −3), xưởng cưa nhỏ, dây phơi nhà hàng xóm bay sau rào, mái nhà và cây phía sau.

    .steps = [Vector mặt từng bậc hiên, thấp → cao], .deck = mặt sàn hiên, .fence = y của hàng rào sau."""
    begin(S, far=500.0, exposure=0.30)
    dome(S, sun=sun, nishita=0.10, air=(0.78, 0.68, 0.58), sunny=(2.6, 1.75, 1.0), clouds=0.4, lit=(1.5, 1.18, 0.88), shade=(0.46, 0.44, 0.50))
    new, old, dark = oak("pine_new", (0.42, 0.27, 0.13), (0.62, 0.45, 0.25), "X", 0.6), grain("cedar", (0.13, 0.075, 0.042), (0.30, 0.19, 0.115), scale=3.4, axis=(9, 9, 0.7), bump=0.35, dist=0.004, rough=0.8), col("bracket", (0.30, 0.31, 0.32), rough=0.4, metal=0.9)
    ground = lawn_mat("yard", (0.028, 0.055, 0.012), (0.095, 0.13, 0.03))
    xs, ys = spread(7, 0.35, 60, 1.2), spread(9, 0.35, 90, 1.2)
    X, Y = np.meshgrid(xs, ys)
    lift = lambda x, y: (fbm(x * 0.35, y * 0.35, 5, 3) - 0.5) * 0.07 * np.clip((np.hypot(x, y) - 0.6) / 2, 0.1, 1)
    field("yard", xs, ys, lift(X, Y) - 0.004, ground)
    deckx, path = -3.35, lambda x, y: (abs(y + 1.9 + 0.25 * np.sin(x)) < 0.48) & (x > -3.4)
    grass(S, "lawn", (-3.4, 6.5, -6.5, 6.6), 150, 0.060, lambda x, y: ~path(x, y) & ~((x < -2.25) & (y > -0.4) & (y < 1.6)), falloff=7, z=lift)
    slab, k = grain("paver", (0.22, 0.21, 0.195), (0.36, 0.345, 0.32), scale=9, bump=0.3, dist=0.004, rough=0.9), Kit()
    for i in range(14):                                                            # lối đi đá phiến
        x = -3.1 + 0.72 * i
        k.box((0.62, 0.78, 0.05), (x, -1.9 - 0.25 * math.sin(x), 0.004), slab, 0.012, (0, 0, 0.12 * math.sin(i * 2.1)))
    rnd = R.rng(9)
    for i in range(96):                                                            # hàng rào sau và phải
        h = 1.82 + rnd.uniform(-0.012, 0.012)
        if i < 62:
            k.box((0.136, 0.020, h), (-3.3 + 0.146 * i, 6.9, h / 2 + 0.03), old, 0.003, (rnd.uniform(-0.01, 0.01), rnd.uniform(-0.006, 0.006), 0))
        k.box((0.020, 0.136, h), (5.9, 6.8 - 0.146 * i, h / 2 + 0.03), old, 0.003, (rnd.uniform(-0.006, 0.006), 0, 0))
    for i in range(5):
        k.box((0.10, 0.10, 2.0), (-3.3 + 2.3 * i, 6.97, 1.0), old, 0.006).box((0.10, 0.10, 2.0), (5.97, 6.8 - 2.8 * i, 1.0), old, 0.006)
    for z in (0.45, 1.45):
        k.box((9.3, 0.04, 0.09), (1.25, 6.94, z), old, 0.004).box((0.04, 13.6, 0.09), (5.94, 0.0, z), old, 0.004)
    k.ob("fence")
    steps, deck = [], None
    if porch:                                                                      # nhà vách gỗ trắng ngà, cửa kính lùa, hiên đang làm dở
        k, side, trim = Kit(), col("siding", (0.52, 0.50, 0.45), rough=0.7), col("trim_white", (0.66, 0.65, 0.61), rough=0.6)
        hole = [(4.2, 6.6, 0.62, 2.75), (8.2, 9.4, 1.35, 2.55)]
        mx = wall(k, (-6.1, -5.5), (-6.1, 8.5), 3.4, side, hole)
        for i in range(17):
            for a, b in ((0, 4.15), (6.65, 8.15), (9.45, 14)) if 0.6 < 0.19 * i + 0.1 < 2.75 else ((0, 14),):
                k.box((b - a, 0.026, 0.185), ((a + b) / 2, -0.012, 0.19 * i + 0.09), side, 0.004, (0.07, 0, 0), mx=mx)
        window(k, mx, hole[0], trim, 2, 0)
        window(k, mx, hole[1], trim, 2, 1, trim)
        k.box((2.0, 14.6, 0.06), (-5.4, 1.5, 3.42), trim, 0.01).box((6, 14.6, 0.10), (-8.6, 1.5, 4.5), grain("shingle", (0.055, 0.050, 0.048), (0.12, 0.11, 0.105), scale=8, axis=(1, 0.3, 1), bump=0.8, dist=0.02, rough=0.95), 0, (0, -0.45, 0))
        k.box((0.02, 2.2, 2.0), (-6.9, 0.0, 1.7), col("room_glow", (1.0, 0.70, 0.42), glow=0.9))
        k.tube([(-5.98, 2.6, 2.4), (-5.80, 2.6, 2.4)], 0.02, col("frame_black", (0.022, 0.023, 0.025))).ball((-5.76, 2.6, 2.34), 0.06, col("porch_lamp", (1.0, 0.78, 0.5), glow=6), 12)
        for i in range(17):                                                        # ván sàn hiên, chỗ chưa đóng còn hở khung
            x = -5.98 + 0.147 * i
            ln = 5.6 if i < 12 else 5.6 - 0.9 * (i - 11) * 0.55
            k.box((0.139, ln, 0.028), (x, 1.0 - (5.6 - ln) / 2, 0.546), oak("pine_new", axis="Y"), 0.004)
        for y in np.linspace(-1.7, 3.7, 10):
            k.box((2.6, 0.045, 0.14), (-4.65, y, 0.46), new, 0.003)
        for y in (-1.76, 0.6, 3.76):
            k.box((0.10, 0.10, 0.54), (-3.45, y, 0.27), new, 0.004)
        for y in (-1.76, 3.76):
            k.box((0.09, 0.09, 1.02), (-3.45, y, 1.02), new, 0.004).box((0.09, 0.09, 1.02), (-5.95, y, 1.02), new, 0.004).box((2.5, 0.04, 0.09), (-4.7, y, 1.50), new, 0.004)
            for i in range(9):
                k.box((0.032, 0.032, 0.86), (-5.75 + 0.26 * i, y, 1.03), oak("pine_new", axis="Z"), 0.003)
        for i in range(3):                                                         # ba bậc gỗ, dầm hở
            z, x = 0.18 * (i + 1) - 0.02, deckx + 0.29 * (2.55 - i)
            if i < 2:
                k.box((0.30, 1.5, 0.036), (x, 0.6, z), oak("pine_new", axis="Y"), 0.004)
            steps.append(Vector((x, 0.6, z + 0.018)))
        for y in (-0.08, 0.6, 1.28):
            k.box((0.90, 0.04, 0.24), (deckx + 0.42, y, 0.19), new, 0.003, (0, 0.56, 0))
        for i in range(26):
            k.lathe([(0.0045, 0.0), (0.0045, 0.002), (0, 0.002)], dark, (-5.98 + 0.147 * (i % 13), 1.0 + (0.5 if i > 12 else -0.6), 0.5605), n=8)
        deck = Vector((-4.6, 0.6, 0.56))
        k.ob("porch")
    if stuff:                                                                      # ván chờ đóng, giá cưa, thùng gỗ, xô đinh, cuộn dây
        k = Kit()
        for y in (3.6, 4.6):
            for s in (-1, 1):
                k.box((0.06, 0.03, 0.80), (2.6 + s * 0.28, y, 0.38), new, 0.003, (0, s * 0.30, 0))
            k.box((0.90, 0.085, 0.045), (2.6, y, 0.76), new, 0.004)
        for i in range(4):
            k.box((0.14, 2.4, 0.034), (2.32 + 0.155 * i, 4.05, 0.80 + 0.036 * (i % 2)), oak("pine_new", axis="Y"), 0.004, (0, 0, 0.02 * (i - 1.5)))
        for i in range(7):
            k.box((0.14, 3.0, 0.034), (4.7 + 0.15 * (i % 3), 2.3, 0.05 + 0.036 * (i // 3)), oak("pine_new", axis="Y"), 0.004, (0, 0, 0.01 * i))
        for s in range(3):
            for d, a in (((0.44, 0.016, 0.085), 0), ((0.016, 0.34, 0.085), 1)):
                for q in (-1, 1):
                    k.box(d, (-1.75 + (q * 0.215 if a else 0), 2.75 + (0 if a else q * 0.17), 0.065 + 0.115 * s), old, 0.003)
        k.box((0.46, 0.36, 0.018), (-1.75, 2.75, 0.37), old, 0.003)
        k.lathe([(0.11, 0), (0.14, 0.24), (0.145, 0.24), (0.115, 0.004), (0, 0.004)], col("zinc", (0.42, 0.43, 0.44), rough=0.35, metal=0.9), (1.7, 3.3, 0), n=28)
        k.tube([(0.9 + 0.20 * math.cos(i * 0.4), 6.72, 0.95 + 0.20 * math.sin(i * 0.4)) for i in range(48)], 0.010, col("hose", (0.02, 0.16, 0.07), rough=0.4), n=7)
        k.ob("workshop")
        trees(S, "border", [(-2.6 + 0.85 * i, 6.35, 0, 0.55 + 0.1 * (i % 3)) for i in range(10)], "bush", variants=2)
        fl = col("petal", (0.65, 0.20, 0.28), rough=0.6)
        R.dots("flowers", [((rnd.uniform(-3, 5.4), rnd.uniform(6.0, 6.5), rnd.uniform(0.28, 0.62)), rnd.uniform(0.014, 0.024)) for _ in range(150)], fl)
    if laundry:                                                                    # ga trải giường, áo bay trên dây nhà bên
        for i, (x, w, h, c) in enumerate(((-1.6, 1.5, 1.15, (0.62, 0.61, 0.58)), (0.35, 0.62, 0.62, (0.10, 0.22, 0.34)), (1.25, 0.62, 0.58, (0.55, 0.16, 0.10)), (2.7, 1.6, 1.15, (0.58, 0.55, 0.47)))):
            sheet = Kit().grid([[(u * w, 0.05 * math.sin(u * 7 + i) * v + 0.10 * v * math.sin(v * 2.5), -v * h) for u in np.linspace(-0.5, 0.5, 26)] for v in np.linspace(0, 1, 16)], fabric(f"wash{i}", c, 300)).ob(f"wash{i}")
            S.move(sheet, lambda g, x=x, i=i: Matrix.Translation((x, 9.4, 2.62)) @ Matrix.Rotation(0.20 + 0.16 * math.sin(g / 30 * 1.9 + i * 0.8) + 0.05 * math.sin(g / 30 * 5.1 + i), 4, "X"))
        Kit().tube([(-6, 9.4, 2.72), (0.5, 9.4, 2.62), (7, 9.4, 2.72)], 0.004, col("cord", (0.5, 0.5, 0.48)), res=4).ob("cord")
    roofs, brick = Kit(), tiles("house_brick", (0.36, 0.17, 0.11), (0.30, 0.28, 0.25), (0.22, 0.07), 0.85, turn=(math.pi / 2, 0, 0))
    for x, y, w in ((-5, 22, 9), (8.5, 24, 10), (22, 21, 9), (-19, 26, 10)):       # nhà hàng xóm
        roofs.box((w, 8, 5.4), (x, y + 4, 2.7), brick if x > 0 else col("siding_blue", (0.20, 0.26, 0.30), rough=0.8))
        for s in (-1, 1):
            roofs.box((w + 0.8, 5.2, 0.14), (x, y + 4 + s * 2.2, 6.4), Q.mats_get("shingle") or brick, 0, (-s * 0.55, 0, 0))
            roofs.box((1.2, 0.1, 1.4), (x + s * w * 0.24, y - 0.02, 4.0), Q.mats_get("trim_white") or brick, 0.01).box((1.05, 0.1, 1.25), (x + s * w * 0.24, y - 0.05, 4.0), col("pane", (0.014, 0.020, 0.027), rough=0.04, coat=1.0))
        roofs.box((0.7, 0.7, 1.6), (x + w * 0.3, y + 4, 8.0), brick)
    roofs.ob("neighbours")
    trees(S, "shade", [(2.6, 12.5, 0, 1.0), (-3.0, 11.5, 0, 0.9), (13, 19, 0, 1.2), (-12, 16, 0, 1.2), (1.5, 17, 0, 1.0), (9, -9, 0, 1.0), (-9, -14, 0, 1.3), (3, -18, 0, 1.2), (16, -9, 0, 1.1)], "oak", variants=2)
    sunlight(sun, 4.8, (1.0, 0.72, 0.44), 0.8)
    soft((2.8, -4.4, 2.8), (0, 0, 1.0), 70, (1.0, 0.86, 0.70), 2.8)
    dust(S, (6, 7, 3), 90, (0.06, 0.02, 0.03), (0, 1.5, 1.4), 0.0026, (1.0, 0.90, 0.65), 1.0)
    haze(S, 16, 260)
    return NS(steps=steps, deck=deck, fence=6.9, z=lambda x, y: float(lift(np.array([x]), np.array([y]))[0]))
