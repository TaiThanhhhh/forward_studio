"""Nơi chốn thành phố (D-057): phố mưa, tuyết, nắng, đường đua, phố nhà liền kề, thang máy, giếng thang, đường ven sông, công viên tuyết. Dùng qua `places`."""
import math
from types import SimpleNamespace as NS

import bpy
import numpy as np
import props as Q
import rig as R
from mathutils import Matrix, Vector
from places_kit import asphalt_mat, begin, dome, dust, fbm, field, grass, haze, lamppost, lawn_mat, plane, rain, scatter, skyline, snow, soft, spread, sunlight, tiles, TOWN, tower, trees
from places_in import oak, outside
from places_out import traffic
from props import col, fabric, grain, Kit, put

NIGHT = [(0.0, (0.034, 0.036, 0.056)), (0.35, (0.008, 0.011, 0.024)), (1.0, (0.002, 0.004, 0.012))]


def _lit(at, look, power, color, size, size_y=None, gloss=False):
    """Đèn mặt không hiện hình; gloss=True thì có vệt phản chiếu (đèn thật trong cảnh: đèn đường, đèn tiệm)."""
    li = R.area(at, look, power, color, size, size_y=size_y)
    li.visible_camera, li.visible_glossy = False, gloss
    return li


def onlookers(S, name, spots, seed=3, coats=False, cheer=1.0):
    """Đám đông ĐỨNG sau rào (đua, sân vận động): spots = [(x, y, z, hướng rad)], 0 = mặt về −y. coats = áo ấm. Dùng xa ống kính ≥ 4 m; nhún, vẫy theo khung phim."""
    rnd, rows = R.rng(seed), [[] for _ in range(6)]
    for q in spots:
        rows[rnd.randrange(6)].append((*q[:3], q[3] + rnd.uniform(-0.35, 0.35), rnd.uniform(0.90, 1.06)))
    cs = ((0.40, 0.06, 0.03), (0.05, 0.12, 0.30), (0.52, 0.50, 0.44), (0.06, 0.06, 0.07), (0.58, 0.32, 0.04), (0.07, 0.22, 0.16))
    for i, r in enumerate(rows):
        def make(n, i=i):
            k, a, p = Kit(), fabric(f"look{i}", cs[i]), fabric(f"look_leg{i % 3}", ((0.035, 0.045, 0.075), (0.03, 0.03, 0.032), (0.16, 0.13, 0.09))[i % 3])
            sk, h, sh = col(f"look_face{i % 3}", ((0.48, 0.27, 0.18), (0.22, 0.11, 0.065), (0.56, 0.35, 0.25))[i % 3], rough=0.6), col(f"look_hair{i % 2}", ((0.03, 0.018, 0.01), (0.20, 0.10, 0.04))[i % 2], rough=0.7), col("pshoe", (0.55, 0.53, 0.50), rough=0.7)
            fat = 1.18 if coats else 1.0
            k.ball((0, -0.015, 1.60), 0.103, sk, 16, (0.78, 0.92, 1.18)).ball((0, 0.016, 1.64), 0.108, cs and (a if coats and i % 2 else h), 16, (0.88, 0.95, 1.05)).tube([(0, 0.01, 1.38), (0, 0, 1.53)], 0.05, sk)
            k.grid([[(w * fat * Q._sq(math.cos(q), 2.6), d * fat * Q._sq(math.sin(q), 2.4), z) for q in np.linspace(0, math.tau, 18, endpoint=False)] for w, d, z in ((0.02, 0.02, 0.72 if coats else 0.86), (0.165, 0.115, 0.74 if coats else 0.88), (0.160, 0.112, 0.98), (0.155, 0.108, 1.15), (0.182, 0.110, 1.34), (0.12, 0.08, 1.44), (0.045, 0.045, 1.47))], a, wrap=True)
            for s in (-1, 1):
                k.tube([(s * 0.085, 0, 0.92), (s * 0.095, -0.01, 0.48), (s * 0.10, 0, 0.07)], 0.075, p, n=9, radii=[1.1, 0.85, 0.7]).ball((s * 0.10, -0.05, 0.045), 0.05, sh, 10, (0.85, 2.3, 0.8))
                up = i in (1, 4) or (i == 2 and s > 0)
                hand = Vector((s * 0.26, -0.10, 1.86)) if up else Vector((s * 0.05, -0.30, 1.22))
                k.tube([(s * 0.195, 0, 1.37), (s * (0.30 if up else 0.26), -0.05 if up else -0.10, 1.60 if up else 1.12), hand], 0.047 * fat, a, n=8, radii=[1.1, 0.95, 0.72]).ball(hand, 0.045, sk, 10, (0.7, 0.9, 1.3))
            return k.mesh(n)
        c = put(f"{name}{i}", Q.shared(f"onlooker{i}{coats}", make))
        S.move(c, lambda g, i=i: Matrix.Translation((0, 0, 0.030 * cheer * max(0, math.sin(g / 30 * (5.2 + i * 0.4) + i * 1.3)))) @ Matrix.Rotation(0.035 * math.sin(g / 30 * 2.3 + i * 2), 4, "Y"))
        scatter(f"{name}s{i}", c, r)


def _shopfront(k, y0, w, i, lit, rnd):
    """Một gian phố ở vách x = 0 (mặt ra +x): khung nhôm, kính lớn, đồ trưng bày, mái bạt, đèn hắt."""
    frame, sill = col("shop_frame", ((0.020, 0.022, 0.025), (0.16, 0.055, 0.030), (0.035, 0.085, 0.075), (0.42, 0.39, 0.33))[i % 4], rough=0.4), grain("shop_stone", (0.18, 0.175, 0.165), (0.32, 0.31, 0.29), scale=6, bump=0.2, dist=0.003, rough=0.75)
    y1, warm = y0 + w, col(f"shop_wall{i % 3}", ((0.62, 0.47, 0.30), (0.50, 0.50, 0.47), (0.36, 0.24, 0.16))[i % 3], rough=0.8, glow=0.55 if lit else 0.12)
    k.box((0.35, 0.36, 4.0), (-0.10, y0, 2.0), sill, 0.01).box((0.30, w, 0.62), (-0.08, (y0 + y1) / 2, 3.68), frame, 0.01).box((0.34, w, 0.42), (-0.10, (y0 + y1) / 2, 0.21), sill, 0.01)
    k.box((0.06, w, 4.0), (-1.9, (y0 + y1) / 2, 2.0), warm).box((1.9, w, 0.05), (-0.95, (y0 + y1) / 2, 0.40), oak("shop_floor", axis="Y")).box((1.9, w, 0.05), (-0.95, (y0 + y1) / 2, 3.35), warm)
    dy = y0 + (1.05 if i % 2 else w - 1.05)                                          # cửa ra vào
    for y in (y0 + 0.2, *np.linspace(y0 + 0.2, y1 - 0.2, 4)[1:3], y1 - 0.2):
        k.box((0.07, 0.06, 2.95), (0.0, y, 1.9), frame, 0.006)
    k.box((0.07, w - 0.4, 0.07), (0, (y0 + y1) / 2, 2.72), frame, 0.006).box((0.05, 0.95, 2.62), (0.03, dy, 1.36), frame, 0.008).box((0.055, 0.80, 2.40), (0.032, dy, 1.36), Q.clear_glass("shop_glass", (0.90, 0.93, 0.93))).tube([(0.085, dy + 0.34, 0.95), (0.085, dy + 0.34, 1.45)], 0.013, col("steel", (0.50, 0.50, 0.505), rough=0.30, metal=1.0))
    k.add([(0, y0 + 0.2, 0.42), (0, y1 - 0.2, 0.42), (0, y1 - 0.2, 3.36), (0, y0 + 0.2, 3.36)], [(0, 1, 2, 3)], Q.clear_glass("shop_glass", (0.90, 0.93, 0.93)), False)
    lamp = col("shop_lamp", (1.0, 0.82, 0.58), glow=14 if lit else 5)
    for q in range(4):
        k.lathe([(0.055, 0), (0, 0)], lamp, (-0.55, y0 + 0.7 + (w - 1.4) * q / 3, 3.32), n=14)
    for q in range(5):                                                             # đồ trưng bày theo loại cửa hàng
        y, kind = y0 + 0.55 + (w - 1.1) * q / 4, i % 4
        if abs(y - dy) < 0.6:
            continue
        if kind == 0:                                                              # quần áo: ma nơ canh
            m = fabric(f"display{q}", ((0.45, 0.10, 0.05), (0.08, 0.20, 0.26), (0.58, 0.50, 0.36), (0.10, 0.10, 0.12), (0.52, 0.30, 0.06))[q], 500)
            k.tube([(-0.55, y, 1.02), (-0.55, y, 1.30), (-0.55, y, 1.56), (-0.55, y, 1.68)], 0.17, m, n=14, radii=[1.05, 0.85, 1.1, 0.35], res=4).ball((-0.55, y, 1.85), 0.10, col("mannequin", (0.62, 0.60, 0.56), rough=0.4), 16, (0.85, 0.8, 1.15)).tube([(-0.55, y, 1.05), (-0.55, y, 0.44)], 0.10, m, n=12, radii=[1.4, 1.9])
        elif kind == 1:                                                            # tiệm bánh, cà phê: kệ, bánh, đèn thả
            for z in (0.85, 1.25, 1.65):
                k.box((0.42, 0.85, 0.03), (-0.55, y, z), oak("oak_white", axis="Y"), 0.003)
                for e in range(5):
                    k.ball((-0.50, y - 0.32 + 0.16 * e, z + 0.055), 0.062, col("bread", (0.46, 0.24, 0.075), rough=0.7, noise=0.3, scale=40), 10, (1, 0.9, 0.75))
        elif kind == 2:                                                            # hoa, cây
            for e in range(4):
                a = e * 1.7
                k.lathe([(0, 0), (0.09, 0), (0.12, 0.24), (0.11, 0.24)], col("zinc", (0.34, 0.35, 0.36), rough=0.4, metal=0.8), (-0.45 + 0.2 * math.cos(a), y + 0.25 * math.sin(a), 0.43 + 0.22 * (e % 2)), n=16)
                for f in range(9):
                    b = f * 2.4
                    p = Vector((-0.45 + 0.2 * math.cos(a) + 0.10 * math.cos(b), y + 0.25 * math.sin(a) + 0.10 * math.sin(b), 0.98 + 0.22 * (e % 2) + 0.05 * (f % 3)))
                    k.tube([p - Vector((0.05 * math.cos(b), 0.05 * math.sin(b), 0.34)), p], 0.006, col("stem", (0.04, 0.12, 0.03), rough=0.7), n=4).ball(p, 0.045, col(f"bloom{e}", ((0.75, 0.10, 0.10), (0.80, 0.55, 0.08), (0.62, 0.20, 0.42), (0.75, 0.72, 0.66))[e], rough=0.6), 8)
        else:                                                                      # sách
            for z in (0.70, 1.10, 1.50, 1.90):
                k.box((0.26, 0.92, 0.025), (-0.7, y, z), frame, 0.002)
                yy = y - 0.44
                while yy < y + 0.38:
                    t, hh = rnd.uniform(0.02, 0.05), rnd.uniform(0.20, 0.29)
                    k.box((0.16, t - 0.003, hh), (-0.68, yy + t / 2, z + 0.013 + hh / 2), col(f"spine{rnd.randrange(6)}", ((0.46, 0.43, 0.38), (0.10, 0.15, 0.17), (0.36, 0.12, 0.06), (0.06, 0.06, 0.07), (0.30, 0.31, 0.24), (0.50, 0.34, 0.14))[rnd.randrange(6)], rough=0.6))
                    yy += t
    if i % 2 == 0:                                                                 # mái bạt sọc
        a, b = fabric(f"awn{i % 3}", ((0.42, 0.07, 0.045), (0.05, 0.16, 0.15), (0.45, 0.28, 0.05))[i % 3], 500), fabric("awn_w", (0.64, 0.61, 0.54), 500)
        n = int((w - 0.5) / 0.22)
        k.grid([[(0.10 + 1.25 * u, y0 + 0.25 + (w - 0.5) * j / n, 3.30 - 0.62 * u - (0.16 if u == 1.0 and e else 0)) for j in range(n + 1)] for u, e in ((0, 0), (0.5, 0), (1.0, 0), (1.0, 1))], lambda _c, _i, j: a if j % 2 else b, smooth=False)
        k.tube([(1.34, y0 + 0.25, 2.69), (1.34, y1 - 0.25, 2.69)], 0.014, frame)


def city_street(S, weather="dry", time="morning", on="sidewalk", style="shops", event=None, people=7, cars=True):
    """Phố hiện đại chạy dọc trục y, máy quay nhìn +y theo phố. Gốc: giữa vỉa hè (on = "sidewalk": cửa hàng cách 2.6 m bên trái, lòng đường bên phải) hoặc giữa lòng đường (on = "road").

    weather = "dry" | "rain" | "frozen" (mưa đứng yên giữa trời) | "snow"; time = "dawn" | "morning" | "day" | "evening" | "night".
    style = "shops" (cửa hàng, mái bạt, bàn cà phê) | "rowhouse" (nhà gạch liền kề có bậc thềm). event = "race" (cấm xe, rào thép, đám đông cổ vũ hai bên).
    Trả về .curb (x mép vỉa hè), .road (x tim đường), .awning (chỗ trú mưa), .drops (vật mưa)."""
    wet, before = weather in ("rain", "frozen"), {q.name for q in bpy.data.objects}
    low = time in ("evening", "night", "dawn")
    begin(S, far=900.0, exposure={"night": 0.42, "dawn": 0.40, "evening": 0.36, "morning": 0.42}.get(time, 0.32) + (0.10 if wet and not low else 0))
    if wet or weather == "snow":
        gloom = {"night": 0.10, "evening": 0.24, "dawn": 0.26}.get(time, 0.72)
        tint = (0.70, 0.78, 1.0) if low else (0.90, 0.95, 1.0)
        dome(S, sun=(-20, 20), stops=[(0.0, tuple(gloom * c for c in tint)), (0.4, tuple(gloom * 0.72 * c for c in tint)), (1.0, tuple(gloom * 0.55 * c for c in tint))], air=tuple(gloom * 0.95 * c for c in tint), sunny=tuple(gloom * 1.05 * c for c in tint), clouds=0.0)
        sun = None
    elif time == "night":
        dome(S, sun=(-30, 20), stops=NIGHT, air=(0.050, 0.046, 0.062), sunny=(0.06, 0.055, 0.07), stars=0.2)
        sun = None
    else:
        sun, ni, air, hot = {"dawn": ((6, 3), 0.055, (0.34, 0.38, 0.50), (0.95, 0.62, 0.42)), "morning": ((6, 17), 0.10, (0.78, 0.74, 0.70), (2.0, 1.45, 0.95)), "day": ((26, 50), 0.10, (0.68, 0.76, 0.85), (1.5, 1.4, 1.2)), "evening": ((5, 8), 0.080, (0.74, 0.52, 0.42), (2.6, 1.30, 0.55))}[time]
        dome(S, sun=sun, nishita=ni, air=air, sunny=hot, clouds=0.42, lit=(1.4, 1.1, 0.9))
    lit = low or wet
    ox = 0.0 if on == "sidewalk" else -6.9                                           # dịch cả phố để gốc nằm giữa lòng đường
    X = lambda x: x + ox
    wallx, curb, far_curb, far_wall = X(-2.6), X(2.5), X(11.3), X(16.2)
    pave = tiles("pavers", (0.30, 0.295, 0.285), (0.12, 0.12, 0.115), (0.60, 0.40), 0.24 if wet else 0.72, 0.5)
    road = asphalt_mat("asphalt_street", wet=0.62 if wet else 0.0)
    snowy = weather == "snow"
    white = grain("street_snow", (0.52, 0.57, 0.66), (0.78, 0.82, 0.88), scale=3, bump=0.5, dist=0.012, rough=0.9) if snowy else None
    k, stone = Kit(), grain("curb_stone", (0.26, 0.255, 0.245), (0.40, 0.39, 0.37), scale=9, bump=0.3, dist=0.003, rough=0.45 if wet else 0.85)
    k.box((curb - wallx + 0.3, 460, 0.12), ((curb + wallx) / 2 - 0.15, 160, -0.06), white or pave).box((far_wall - far_curb + 0.3, 460, 0.12), ((far_wall + far_curb) / 2 + 0.15, 160, -0.06), white or pave)
    k.box((far_curb - curb, 460, 0.1), ((curb + far_curb) / 2, 160, -0.18), road)
    for x in (curb, far_curb):
        k.box((0.16, 460, 0.16), (x, 160, -0.075), stone, 0.012)
    line = col("line_white", (0.62, 0.61, 0.57), rough=0.35 if wet else 0.7)
    if not snowy:
        for i in range(90):
            k.box((0.12, 2.2, 0.004), ((curb + far_curb) / 2, -40 + 5 * i, -0.128), line)
        for i in range(9):                                                         # vạch qua đường
            k.box((0.55, 3.2, 0.004), (curb + 0.65 + 0.94 * i, 21.5, -0.127), line)
    else:
        rn = np.random.default_rng(3)
        for x in (curb + 0.45, far_curb - 0.45):                                     # tuyết dồn mép đường, vệt bánh xe
            ys = np.linspace(-40, 150, 420)
            prof = np.linspace(0, math.pi, 11)
            hh = 0.24 + 0.22 * fbm(ys * 0.5, ys * 0 + x, 6, 4)
            k.grid([[(x - 0.55 * math.cos(a) * (0.8 + 0.4 * h), y, -0.13 + h * math.sin(a) + 0.03 * math.sin(y * 9 + a * 5)) for a in prof] for y, h in zip(ys, hh)], white)
        for x in (3.0, 4.6, 6.6, 8.2):
            for j in range(3):
                k.box((0.16, 300, 0.004), (curb - 1.0 + x + 0.10 * j - 0.1, 100, -0.128), grain("slush", (0.20, 0.215, 0.24), (0.42, 0.45, 0.50), scale=20, bump=0.6, dist=0.004, rough=0.5))
        for i in range(60):                                                        # dấu chân trên vỉa hè
            k.ball((X(0.9 + 0.13 * (-1) ** i + 0.05 * rn.normal()), -9 + 0.62 * i, -0.004), 0.11, grain("foot_snow", (0.34, 0.39, 0.50), (0.48, 0.53, 0.63), scale=20, bump=0.4), 10, (0.42, 1.25, 0.05))
    k.ob("street")
    rnd = R.rng(12)
    if style == "shops":
        k = Kit()
        for i in range(9):
            _shopfront(k, -13.0 + 6.4 * i, 6.4, i + 1, lit, rnd)
        k.ob("shops").location = (wallx, 0, 0)
        for i in range(5):                                                         # tầng trên
            st, c = (("brick", (0.32, 0.17, 0.115)), ("flat", (0.44, 0.40, 0.34)), ("brick", (0.40, 0.27, 0.19)), ("glass", (0.10, 0.11, 0.12)))[i % 4]
            put(f"upper{i}", tower(30 + i % 4, 5, 5 + i % 3, 10, 0.40 if low else 0.10, c, st, 2.56), None, (wallx - 0.02, -6.6 + 12.8 * i, 3.98), (0, 0, math.pi / 2))
    else:
        k, brick, trim, iron = Kit(), tiles("row_brick", (0.30, 0.15, 0.10), (0.17, 0.10, 0.075), (0.24, 0.075), 0.8, turn=(math.pi / 2, 0, math.pi / 2)), col("row_trim", (0.50, 0.47, 0.41), rough=0.6), col("rail_iron", (0.014, 0.014, 0.015), rough=0.45, metal=0.5)
        doors = ((0.05, 0.13, 0.20), (0.33, 0.045, 0.03), (0.04, 0.11, 0.075), (0.42, 0.26, 0.04))
        for i in range(12):                                                        # nhà liền kề: bậc thềm, cửa màu, cửa sổ thụt, gờ mái
            y0, w = -14 + 5.2 * i, 5.2
            m = brick if i % 3 else tiles("row_brick2", (0.42, 0.33, 0.24), (0.26, 0.21, 0.16), (0.24, 0.075), 0.8, turn=(math.pi / 2, 0, math.pi / 2))
            k.box((0.4, w, 9.6), (-0.2, y0 + w / 2, 4.8), m).box((0.62, w, 0.42), (-0.02, y0 + w / 2, 9.55), trim, 0.03).box((0.46, 0.05, 9.4), (-0.2, y0, 4.7), trim)
            dy = y0 + 1.15
            for s in range(4):
                k.box((0.30 * (4 - s), 1.35, 0.18), (0.15 * (4 - s), dy, 0.09 + 0.18 * s), trim, 0.012)
            k.box((0.10, 1.25, 2.55), (0.0, dy, 0.72 + 1.27), trim, 0.01).box((0.12, 0.98, 2.10), (0.01, dy, 0.72 + 1.05), col(f"row_door{i % 4}", doors[i % 4], rough=0.25, coat=0.6), 0.01).ball((0.085, dy + 0.36, 1.72), 0.030, col("brass", (0.55, 0.38, 0.16), rough=0.3, metal=1.0), 12).box((0.125, 0.98, 0.28), (0.01, dy, 3.02), col("fan_light", (1.0, 0.72, 0.40), glow=2.2 if low and i % 3 else 0.0, rough=0.2))
            for e in (-0.62, 0.62):
                k.tube([(1.12, dy + e, 0.0), (1.12, dy + e, 0.95), (0.10, dy + e, 1.68)], 0.020, iron).ball((1.12, dy + e, 1.0), 0.04, iron, 10)
                for q in range(4):
                    k.tube([(0.98 - 0.26 * q, dy + e, 0.1 + 0.18 * q), (0.98 - 0.26 * q, dy + e, 1.03 + 0.186 * q)], 0.009, iron, n=5)
            for z, col_ in ((1.75, (3.55,)), (4.75, (1.15, 3.55)), (7.55, (1.15, 3.55))):
                for q in col_:
                    on_ = rnd.random() < (0.32 if low else 0.05)
                    k.box((0.06, 1.18, 1.72), (0.0, y0 + q, z), trim, 0.01).box((0.08, 1.0, 1.55), (0.0, y0 + q, z), col("row_lit" if on_ else "pane_dark", (1.0, 0.70, 0.40) if on_ else (0.03, 0.04, 0.05), rough=0.05, coat=1.0, glow=1.5 if on_ else 0.0)).box((0.10, 1.05, 0.05), (0.0, y0 + q, z), trim).box((0.10, 0.05, 1.6), (0.0, y0 + q, z), trim).box((0.22, 1.3, 0.10), (0.05, y0 + q, z - 0.90), trim, 0.01)
            if i % 2:                                                              # bồn hoa cửa sổ, thùng cây
                k.box((0.22, 1.1, 0.18), (0.16, y0 + 3.55, 0.98), col("planter", (0.20, 0.12, 0.06), rough=0.8), 0.01)
                for f in range(16):
                    k.ball((0.16 + 0.05 * math.sin(f * 3), y0 + 3.05 + 0.066 * f, 1.12 + 0.04 * math.sin(f * 5)), 0.055, col(f"bloom{f % 3}", ((0.75, 0.10, 0.10), (0.05, 0.14, 0.035), (0.05, 0.14, 0.035))[f % 3], rough=0.7), 7)
        k.ob("rowhouses").location = (wallx, 0, 0)
    for i in range(7):                                                             # dãy nhà bên kia đường, thấp cao xen kẽ
        st, c = (("flat", (0.42, 0.37, 0.31)), ("brick", (0.34, 0.18, 0.12)), ("glass", (0.10, 0.11, 0.12)), ("flat", (0.30, 0.31, 0.31)))[i % 4]
        put(f"far_side{i}", tower(40 + i % 4, 5, (6, 4, 11, 8)[i % 4] if style == "shops" else 3, 11, 0.42 if low else 0.10, c, st, 3.0, shop=True), None, (far_wall, -10 + 15.2 * i, 0), (0, 0, -math.pi / 2))
    for i in range(5):
        st, c = (("flat", (0.36, 0.33, 0.30)), ("glass", (0.12, 0.13, 0.14)))[i % 2]
        put(f"left_far{i}", tower(50 + i % 3, 6, (9, 14, 7)[i % 3] if style == "shops" else 3, 12, 0.40 if low else 0.08, c, st, 3.0, shop=True), None, (wallx, 54 + 18.4 * i, 0), (0, 0, math.pi / 2))
    skyline("downtown", y=170, n=12, width=190, lit=0.42 if low else 0.06, tall=(9, 30), x=X(7), deep=60)
    season = "bare" if snowy or (weather == "dry" and time == "dawn") else "summer"
    trees(S, "street_trees", [(X(1.85), 7 + 9.5 * i, 0, 0.72) for i in range(9)] + [(X(12.1), 3 + 9.5 * i, 0, 0.72) for i in range(10)], "oak", season, variants=2)
    k, st, gr = Kit(), col("street_steel", (0.10, 0.105, 0.11), rough=0.45, metal=0.7), col("grate", (0.03, 0.03, 0.032), rough=0.5, metal=0.6)
    for i in range(9):
        k.box((0.95, 0.95, 0.012), (X(1.85), 7 + 9.5 * i, 0.002), gr, 0.002)
    for y in (3.4, 5.0, 24.4, 26.0):                                                  # trụ chắn xe, thùng rác, giá xe đạp
        k.lathe([(0, 0), (0.055, 0), (0.055, 0.82), (0.045, 0.88), (0, 0.89)], st, (X(2.18), y, 0), n=18).lathe([(0.0565, 0.70), (0.0565, 0.76)], col("reflect", (0.7, 0.7, 0.68), rough=0.3), (X(2.18), y, 0), n=18)
    k.lathe([(0, 0), (0.24, 0), (0.25, 0.02), (0.25, 0.82), (0.22, 0.90), (0.10, 0.92)], st, (X(2.05), 12.2, 0), n=28).box((0.02, 0.26, 0.12), (X(1.80), 12.2, 0.72), gr, 0.004)
    if style == "shops" and not wet and not snowy:                                  # bàn cà phê vỉa hè
        for y in (6.4, 8.2):
            k.lathe([(0, 0.72), (0.31, 0.72), (0.31, 0.745), (0, 0.745)], oak("oak_white", axis="Y"), (X(-1.55), y, 0), n=32).tube([(X(-1.55), y, 0.72), (X(-1.55), y, 0.02)], 0.022, st).lathe([(0, 0), (0.22, 0), (0.22, 0.015), (0, 0.03)], st, (X(-1.55), y, 0), n=28)
            for s in (-1, 1):
                t = Matrix.Translation((X(-1.55), y + s * 0.62, 0)) @ Matrix.Rotation(math.pi if s < 0 else 0, 4, "Z")
                k.box((0.40, 0.38, 0.025), (0, 0, 0.45), st, 0.01, mx=t).box((0.38, 0.02, 0.30), (0, 0.20, 0.74), st, 0.008, (-0.12, 0, 0), mx=t)
                for a in (-0.17, 0.17):
                    k.tube([(a, -0.16, 0.44), (a, -0.18, 0)], 0.010, st, mx=t).tube([(a, 0.17, 0.44), (a, 0.20, 0)], 0.010, st, mx=t)
            k.lathe([(0, 0.746), (0.028, 0.746), (0.038, 0.82), (0.036, 0.82)], col("stoneware", (0.60, 0.575, 0.52), rough=0.35, coat=0.3), (X(-1.48), y + 0.08, 0), n=20)
    k.ob("furniture")
    lamp = put("lamp", lamppost(5.6, low or wet, "road"))
    scatter("lamps", lamp, [(X(2.15), 1.5 + 19 * i, 0, 0, 1) for i in range(-1, 8)] + [(X(11.7), 11 + 19 * i, 0, math.pi, 1) for i in range(-1, 8)])
    if low or (wet and time != "day"):
        for y in (1.5, 20.5):
            _lit((X(3.6), y, 5.5), (X(3.0), y, 0), 260, (1.0, 0.78, 0.52), 0.7, gloss=True)
        _lit((wallx + 0.3, 1.0, 2.5), (X(0.6), 0.6, 0.8), 95 if style == "shops" else 20, (1.0, 0.78, 0.52), 0.4, 6.0, gloss=True)
        _lit((wallx + 0.3, 9.0, 2.5), (X(0.8), 9.0, 0.5), 90 if style == "shops" else 20, (1.0, 0.78, 0.52), 0.4, 6.0, gloss=True)
    race = event == "race"
    if cars and not race:
        y_ = iter((4.6, 10.2, 16.0, 30.0, 36.5, 43.0))
        for i, y in enumerate(y_):                                                 # xe đỗ sát lề, xe chạy hai chiều
            c = Q.car_far(("white", "gray", "teal", "black", "red", "silver")[i], ("suv", "hatch", "sedan")[i % 3], lamps=False, name=f"parked{i}")
            c.location, c.rotation_mode, c.rotation_euler = (X(3.55), y + 1.4, -0.13), "XYZ", (0, 0, math.pi)
            if snowy:
                Kit().ball((0, 0.25, 1.30 if i % 3 else 1.52), 0.9, white, 24, (0.72, 1.55, 0.17)).ob("snowcap", c)
        v = 7.0 if not snowy else 5.0
        for ob in traffic(S, [(X(5.9), 1, v, 23), (X(9.4), -1, v * 1.1, 26)], "city_flow", (-30, 150), 5):
            ob.delta_location = (0, 0, -0.13)
    if race:
        bar = Kit()                                                                # rào thép, băng vải trơn
        bar.tube([(0, -1.2, 0.18), (0, -1.2, 1.08), (0, -1.12, 1.12), (0, 1.12, 1.12), (0, 1.2, 1.08), (0, 1.2, 0.18), (0, -1.2, 0.18)], 0.018, col("steel", (0.50, 0.50, 0.505), rough=0.30, metal=1.0), n=8)
        for i in range(19):
            bar.tube([(0, -1.08 + 0.12 * i, 0.18), (0, -1.08 + 0.12 * i, 1.12)], 0.007, col("steel", (0.50, 0.50, 0.505)), n=5)
        for y in (-0.9, 0.9):
            bar.box((0.60, 0.04, 0.02), (0, y, 0.01), col("steel", (0.50, 0.50, 0.505)), 0.004).tube([(0, y, 0.02), (0, y, 0.2)], 0.014, col("steel", (0.50, 0.50, 0.505)))
        b = bar.ob("barrier")
        sides = [(curb + 0.35, -1), (far_curb - 0.35, 1)]
        scatter("barriers", b, [(x, -14 + 2.45 * i, -0.13, 0, 1) for x, _s in sides for i in range(38)])
        cloth = Kit()
        for x, s in sides:
            for i in range(0, 38, 2):
                cloth.box((0.012, 2.1, 0.62), (x - s * 0.03, -14 + 2.45 * i, 0.55), col(f"banner{i % 3}", ((0.03, 0.16, 0.24), (0.55, 0.20, 0.03), (0.55, 0.53, 0.48))[i % 3], rough=0.7))
        cloth.ob("banners")
        spots = []
        for x, s in sides:
            for row in range(3):
                for i in range(105):
                    if rnd.random() < 0.80:
                        spots.append((x + s * (0.45 + 0.55 * row) + rnd.uniform(-0.1, 0.1), -14 + 0.68 * i + rnd.uniform(-0.2, 0.2), 0.0 if abs(x + s * (0.45 + 0.55 * row) - (curb if s < 0 else far_curb)) and (x + s * (0.45 + 0.55 * row) < curb or x + s * (0.45 + 0.55 * row) > far_curb) else -0.13, math.pi / 2 if s < 0 else -math.pi / 2))
        onlookers(S, "crowd", spots, coats=time == "dawn")
    if people and not race:                                                        # người đi bộ hai chiều trên hè, có ô khi mưa
        for i in range(people):
            q = R.rng(70 + i)
            way, side = -1 if i % 3 else 1, i % 4 == 3
            x, y0, v = (X(13.2) if side else X((-0.9, 0.55, 1.25)[i % 3])), 9.0 + 5.0 * i, q.uniform(1.15, 1.45)
            tone = ((0.10, 0.12, 0.16), (0.36, 0.20, 0.09), (0.45, 0.43, 0.38), (0.30, 0.05, 0.04), (0.06, 0.17, 0.19), (0.05, 0.05, 0.055), (0.48, 0.34, 0.10))[i % 7]
            path = lambda g, x=x, y0=y0, v=v, way=way: (x, y0 + way * v * g / 30 * (0.0 if weather == "frozen" else 1), 0 if way < 0 else 180, v * g / 30 * (0.0 if weather == "frozen" else 1))
            o = Q.bystander(S, path, "walk", shirt=tone, pants=(0.035, 0.04, 0.06), seed=i, name=f"walker{i}")
            if wet and i % 2 == 0:
                u = Q.umbrella(((0.02, 0.022, 0.026), (0.36, 0.02, 0.016), (0.03, 0.12, 0.16), (0.55, 0.40, 0.06))[(i // 2) % 4], name=f"brolly{i}")
                u.root.parent, u.root.location = o.root, (-0.18, -0.16, 1.18)
    drops = None
    if weather == "rain":
        drops = rain(S, center=(0, 2.0, 3), n=1100)
        ring = Kit()                                                               # vòng nước loé trên mặt đường
        ring.lathe([(0.030, 0.0), (0.032, 0.0035), (0.034, 0.0)], col("splash", (0.70, 0.78, 0.90), rough=0.05, glow=0.25, alpha=0.6), n=16)
        for i in range(6):
            ring.tube([(0.012 * math.cos(i), 0.012 * math.sin(i), 0.0), (0.02 * math.cos(i * 1.05), 0.02 * math.sin(i * 1.05), 0.028)], 0.0012, col("splash", (0.70, 0.78, 0.90)), n=4)
        me = ring.mesh(Q.tagged("splash_ring"))
        rn = np.random.default_rng(9)
        for i in range(5):
            c = put(f"splash{i}", me)
            S.move(c, lambda g, i=i: Matrix.Scale(max(0.02, ((g * 1.0 + i * 1.6) % 8) / 8 * 1.6 if (g + i * 1.6) % 8 < 6 else 0.02), 4), scale=True)
            n = 420
            x, y = rn.uniform(X(-2.4), X(11), n), rn.uniform(-3.5, 13, n)
            scatter(f"splashes{i}", c, np.stack([x, y, np.where((x > curb) & (x < far_curb), -0.125, 0.004), x * 0, rn.uniform(0.5, 1.3, n)], 1))
    elif weather == "frozen":
        k = Kit().ball((0, 0, 0), 0.0042, col("drop_water", (0.72, 0.84, 0.96), rough=0.02, coat=1.0, alpha=0.50, glow=0.18), 14, (1, 1, 0.80))
        d = k.ob("drop")
        rn = np.random.default_rng(9)
        n = 13000
        p = np.stack([rn.uniform(-3.2, 3.2, n), rn.uniform(-4, 8, n), rn.uniform(0.02, 3.6, n), rn.uniform(0, 6, n), 0.45 + 0.9 * rn.random(n) ** 2], 1)
        m = 7000                                                                   # dày hơn quanh người để giọt nào cũng thấy được
        p = np.concatenate([p, np.stack([rn.uniform(-1.3, 1.3, m), rn.uniform(-2.0, 1.4, m), rn.uniform(0.02, 2.6, m), rn.uniform(0, 6, m), 0.6 + 0.8 * rn.random(m) ** 2], 1)])
        p = p[np.hypot(p[:, 0], p[:, 1]) > 0.34]
        drops = scatter("drops", d, p)
    elif snowy:
        drops = snow(S)
    if sun:
        sunlight(sun, {"dawn": 1.2, "morning": 5.0, "day": 4.8, "evening": 4.6}[time], {"dawn": (1.0, 0.70, 0.50), "morning": (1.0, 0.84, 0.62), "day": (1.0, 0.94, 0.84), "evening": (1.0, 0.56, 0.28)}[time], 0.7)
        dust(S, (6, 9, 3), 70, (0.03, 0.02, 0.02), (0, 1, 1.5), 0.002, (1.0, 0.86, 0.62), 0.8)
    if low:
        _lit((-1.6, 3.2, 3.2), (0, 0, 1.3), 60, (0.55, 0.70, 1.0), 1.4)
        soft((1.8, -4.2, 2.4), (0, 0, 1.2), 55, (1.0, 0.86, 0.70), 2.2)
    else:
        soft((2.0, -4.4, 2.5), (0, 0, 1.2), 95 if wet or snowy else 80, (1.0, 0.92, 0.84), 2.6)
        _lit((-2.0, 3.4, 3.4), (0, 0, 1.3), 90, (0.80, 0.90, 1.0), 1.6)
    haze(S, 14, 210 if wet or snowy or time == "dawn" else 420)
    if on == "road":                                                               # nâng cả phố lên 13 cm để mặt đường đúng z = 0
        for ob in [q for q in bpy.data.objects if q.parent is None and q.name not in before]:
            ob.delta_location.z += 0.13
    return NS(curb=curb, road=(curb + far_curb) / 2, wall=wallx, awning=Vector((wallx + 0.75, 1.0, 0)), drops=drops, sun=sun)


# ================================================================ thang máy, giếng thang
def elevator(S, view="office", floor=18, front=True, time="day"):
    """Buồng thang máy 2.0 × 1.8 × 2.45 m. Gốc: giữa sàn. Vách thép xước, tay vịn gỗ, gương ở vách sau (+y), bảng nút bên cạnh cửa, trần LED. Cửa ở phía −y (máy quay thường đứng ở cửa: front=False thì bỏ vách trước).

    view = "office" (gương sau, kín) | "glass" (vách sau và hai bên bằng kính, nhìn ra thành phố từ tầng `floor`). Trả về .doors(S, fn(g) → 0 đóng … 1 mở), .lamps (đèn trần để nhấp nháy: S.value(l.data, "energy", …)), .panel (tâm bảng nút), .rail (cao 0.92), .shell (gốc buồng để rung)."""
    glassy = view == "glass"
    begin(S, far=700.0 if glassy else 120.0, exposure=0.12)
    if glassy:
        outside(S, "city", time, floor, (0, 1), 480)
    else:
        S.sky((0.20, 0.195, 0.185), 1.0)
    w, d, h = 2.0, 1.8, 2.45
    st, rail, dark = grain("lift_steel", (0.44, 0.44, 0.445), (0.58, 0.58, 0.585), scale=60, axis=(0.6, 0.6, 40), bump=0.06, dist=0.0004, rough=0.38, metal=0.55), oak("rail_oak", (0.27, 0.15, 0.075), (0.46, 0.29, 0.16), "X", 0.35), col("lift_dark", (0.02, 0.021, 0.023), rough=0.4)
    root, k = Q.empty("lift"), Kit()
    k.box((w + 0.1, d + 0.1, 0.05), (0, 0, -0.025), grain("lift_floor", (0.035, 0.036, 0.04), (0.10, 0.10, 0.108), scale=240, bump=0.1, dist=0.0006, rough=0.35, coat=0.3)).box((w + 0.1, d + 0.1, 0.06), (0, 0, h + 0.03), col("lift_ceiling", (0.10, 0.10, 0.105), rough=0.4, metal=0.6))
    for x, y, n, a in ((-w / 2, 0, d, math.pi / 2), (w / 2, 0, d, -math.pi / 2), (0, d / 2, w, 0.0)):
        t = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(a, 4, "Z")
        if glassy:
            k.add([(-n / 2, 0.02, 0.12), (n / 2, 0.02, 0.12), (n / 2, 0.02, h - 0.10), (-n / 2, 0.02, h - 0.10)], [(0, 1, 2, 3)], Q.clear_glass("lift_glass", (0.90, 0.94, 0.94)), False, t)
            for z in (0.06, h - 0.05):
                k.box((n, 0.05, 0.12), (0, 0.02, z), st, 0.004, mx=t)
            for q in (-n / 2, n / 2):
                k.box((0.05, 0.05, h), (q, 0.02, h / 2), st, 0.004, mx=t)
        else:
            m = 3
            for i in range(m):
                k.box((n / m - 0.006, 0.03, h - 0.14), (-n / 2 + n / m * (i + 0.5), 0.015, h / 2 + 0.05), st, 0.003, mx=t)
            k.box((n, 0.05, 0.10), (0, 0.0, 0.05), dark, 0.003, mx=t)
            if y > 0:
                k.box((n - 0.16, 0.006, 1.25), (0, -0.004, 1.68), col("mirror", (0.86, 0.88, 0.88), rough=0.012, metal=1.0), 0.002, mx=t)
        k.tube([(-n / 2 + 0.08, -0.055, 0.92), (n / 2 - 0.08, -0.055, 0.92)], 0.020, rail, n=16, mx=t)
        for q in (-n / 2 + 0.22, 0, n / 2 - 0.22):
            k.tube([(q, 0.0, 0.88), (q, -0.045, 0.88), (q, -0.055, 0.905)], 0.007, col("steel", (0.50, 0.50, 0.505), rough=0.30, metal=1.0), res=3, mx=t)
    lit = col("lift_led", (1.0, 0.95, 0.86), glow=7.0)
    for sx in (-0.5, 0.5):
        k.box((0.10, d - 0.3, 0.012), (sx, 0, h - 0.008), lit, 0.002)
    k.box((0.65, 0.65, 0.01), (0, 0.1, h - 0.006), col("hatch", (0.16, 0.16, 0.168), rough=0.4, metal=0.7), 0.002)
    px = w / 2 - 0.30                                                              # bảng nút: chấm sáng, vạch tầng, không chữ
    if front:
        for s in (-1, 1):
            k.box((0.40, 0.06, h), (s * (w / 2 - 0.20), -d / 2, h / 2), st, 0.004)
        k.box((w, 0.06, 0.35), (0, -d / 2, h - 0.175), st, 0.004)
    t = Matrix.Translation((px + 0.10, -d / 2 + 0.034, 1.25)) @ Matrix.Rotation(math.pi, 4, "Z") if front else Matrix.Translation((w / 2 - 0.004, -0.55, 1.25)) @ Matrix.Rotation(-math.pi / 2, 4, "Z")
    k.box((0.17, 0.010, 0.86), (0, 0, 0), col("panel_steel", (0.42, 0.42, 0.425), rough=0.22, metal=1.0), 0.004, mx=t).box((0.12, 0.004, 0.10), (0, -0.006, 0.33), col("tm_glass", (0.004, 0.005, 0.006), rough=0.05, coat=1.0), 0.002, mx=t)
    for i in range(5):
        k.box((0.010, 0.002, 0.012 + 0.010 * i), (-0.030 + 0.015 * i, -0.009, 0.318 + 0.005 * i), col("panel_led", (1.0, 0.36, 0.08), glow=5.0), mx=t)
    ring, cap = col("btn_ring", (0.85, 0.90, 1.0), glow=2.0), col("btn_cap", (0.55, 0.55, 0.555), rough=0.25, metal=1.0)
    for i in range(10):
        q = (-0.036 if i % 2 else 0.036, 0, 0.20 - 0.072 * (i // 2))
        k.lathe([(0.0185, -0.006), (0.0165, -0.008), (0.0160, -0.006)], ring if i != 7 else col("btn_on", (1.0, 0.42, 0.10), glow=6.0), q, "Y", 24, t).lathe([(0.0158, -0.0065), (0.014, -0.0085), (0, -0.009)], cap, q, "Y", 24, t)
        k.lathe([(0.0026, -0.0094), (0, -0.0095)], dark, q, "Y", 10, t)
    k.lathe([(0.021, -0.006), (0.021, -0.012), (0, -0.013)], col("btn_red", (0.55, 0.03, 0.02), rough=0.35), (0, 0, -0.27), "Y", 24, t)
    k.ob("lift_car", root)
    leaf = []
    if front:
        for s in (-1, 1):
            q = Q.empty(f"door{s}", (s * 0.30, -d / 2 - 0.045, 0), root)
            Kit().box((0.60, 0.035, 2.10), (0, 0, 1.05), st, 0.003).box((0.012, 0.037, 2.10), (-s * 0.294, 0, 1.05), dark).ob(f"leaf{s}", q)
            leaf.append((s, q))
        Kit().box((2.6, 0.02, 0.06), (0, -d / 2 - 0.05, -0.03), col("steel", (0.50, 0.50, 0.505)), 0.002).ob("sill", root)
    lamps = [_lit((sx, 0, h - 0.02), (sx, 0, 0), 46, (1.0, 0.93, 0.83), 0.10, d - 0.3) for sx in (-0.5, 0.5)]
    fill = _lit((0, -d / 2 + 0.1 if front else -1.7, 1.9), (0, 0.2, 1.2), 14 if front else 42, (1.0, 0.92, 0.82), 0.9)
    for li in (*lamps, fill):
        li.parent = root
    if glassy and time in ("day", "morning"):
        sunlight((-40, 22), 4.0, (1.0, 0.84, 0.62), 0.8)
    haze(S)

    def doors(S, fn):
        for s, q in leaf:
            S.move(q, lambda g, s=s: Vector((s * (0.30 + 0.62 * fn(g)), -d / 2 - 0.045, 0)))
    return NS(shell=root, doors=doors, lamps=lamps, panel=t @ Vector((0, -0.02, 0)), rail=0.92, size=(w, d, h), mirror=d / 2)


def lift_shaft(S, floors=16, cable=True):
    """Giếng thang máy bê tông sâu: ray dẫn thép, dầm, cửa tầng đóng có vạch sơn, đèn tường từng tầng, cáp. Gốc: giữa giếng ở cao độ 0; giếng chạy từ z = −3.3·floors tới +3.3·3.

    .car = buồng thang (Empty ở giữa đáy buồng): S.move(place.car, fn) để rơi hoặc chạy; .floor = 3.3 m mỗi tầng; .buffer = z của lò xo dưới đáy."""
    begin(S, far=200.0, exposure=0.70)
    S.sky((0.040, 0.046, 0.058), 1.0)
    w, d, H, z0, z1 = 2.7, 2.5, 3.3, -3.3 * floors, 3.3 * 3
    conc = grain("shaft_conc", (0.19, 0.187, 0.18), (0.36, 0.355, 0.34), scale=1.6, axis=(1, 1, 0.5), bump=0.5, dist=0.012, rough=0.88)
    st, dark, yel = col("rail_steel", (0.40, 0.405, 0.41), rough=0.28, metal=1.0), col("steel_dark", (0.045, 0.048, 0.052), rough=0.45, metal=0.7), col("hazard", (0.72, 0.42, 0.02), rough=0.5)
    k = Kit()
    for x, y, sx, sy in ((-w / 2 - 0.15, 0, 0.3, d + 0.6), (w / 2 + 0.15, 0, 0.3, d + 0.6), (0, d / 2 + 0.15, w + 0.6, 0.3)):
        k.box((sx, sy, z1 - z0), (x, y, (z0 + z1) / 2), conc)
    k.box((w + 0.6, d + 0.6, 0.4), (0, 0, z0 - 0.2), conc)
    for f in range(-floors, 3):
        z = H * f
        for x in (-1, 1):                                                          # vách trước có cửa tầng
            k.box((w / 2 - 0.62, 0.3, H), (x * (w / 4 + 0.31), -d / 2 - 0.15, z + H / 2), conc)
        k.box((1.24, 0.3, H - 2.15), (0, -d / 2 - 0.15, z + 2.15 + (H - 2.15) / 2), conc).box((1.24, 0.06, 2.15), (0, -d / 2 - 0.12, z + 1.075), col("door_back", (0.20, 0.205, 0.21), rough=0.42, metal=0.8), 0.004).box((0.012, 0.07, 2.15), (0, -d / 2 - 0.10, z + 1.075), dark)
        k.box((0.5, 0.02, 0.10), (0.92, -d / 2 + 0.008, z + 1.7), yel).box((0.10 + 0.06 * (f % 5), 0.02, 0.10), (0.92, -d / 2 + 0.008, z + 1.52), col("stencil", (0.62, 0.61, 0.57), rough=0.7))
        for y in (d / 2 - 0.03,):
            k.box((w, 0.16, 0.18), (0, y, z), dark, 0.01)
        k.lathe([(0.075, 0), (0.085, 0.02), (0.06, 0.085), (0, 0.10)], col("shaft_lamp", (1.0, 0.76, 0.46), glow=16), (-w / 2 + 0.01, 0.55, z + 2.4), "X", 20)
        k.tube([(-w / 2 + 0.03, 0.55, z), (-w / 2 + 0.03, 0.55, z + H)], 0.012, dark, n=6)
        for x in (-1, 1):
            k.box((0.10, 0.20, 0.05), (x * (w / 2 - 0.05), 0, z + 0.4), dark, 0.005)
    for x in (-1, 1):                                                              # ray chữ T
        k.box((0.012, 0.09, z1 - z0), (x * (w / 2 - 0.08), 0, (z0 + z1) / 2), st).box((0.065, 0.012, z1 - z0), (x * (w / 2 - 0.115), 0, (z0 + z1) / 2), st)
    for x in (-0.55, 0.55):
        k.tube([(x + 0.03 * math.cos(q * 1.05), 0.1 + 0.07 * math.sin(q * 1.05), z0 + 0.02 * q) for q in range(48)], 0.016, yel, n=8)
    k.ob("shaft")
    car = Q.empty("lift_car")
    k = Kit().box((2.05, 1.85, 2.55), (0, 0, 1.28), grain("lift_steel", (0.44, 0.44, 0.445), (0.58, 0.58, 0.585), scale=60, axis=(0.6, 0.6, 40), bump=0.06, dist=0.0004, rough=0.38, metal=0.55), 0.02)
    for z in (0.02, 2.56):
        k.box((2.35, 0.16, 0.14), (0, 0, z), dark, 0.01)
    for x in (-1, 1):
        k.box((0.09, 0.16, 2.6), (x * 1.10, 0, 1.28), dark, 0.01)
        for z in (-0.02, 2.62):
            k.lathe([(0.055, -0.02), (0.06, 0), (0.055, 0.02)], st, (x * 1.18, 0.05, z), "Y", 20).box((0.10, 0.14, 0.10), (x * 1.14, 0, z), yel, 0.01)
    k.box((0.5, 0.4, 0.25), (-0.5, 0.3, 2.72), dark, 0.02).box((0.012, 0.03, 1.9), (0.0, -0.94, 1.1), dark).box((1.0, 0.02, 2.05), (0, -0.93, 1.06), col("door_back", (0.20, 0.205, 0.21), rough=0.42, metal=0.8), 0.004)
    if cable:
        for i in range(5):
            k.tube([(-0.10 + 0.05 * i, 0.02, 2.62), (-0.10 + 0.05 * i, 0.02, 60)], 0.008, col("cable_steel", (0.22, 0.22, 0.225), rough=0.35, metal=1.0), n=6)
    k.ob("lift_box", car)
    for f in range(-floors, 3):                                                    # đèn thật thưa để rẻ: cứ hai tầng một
        if f % 2 == 0:
            _lit((-w / 2 + 0.16, 0.55, H * f + 2.4), (0.6, -0.3, H * f + 1.4), 62, (1.0, 0.78, 0.52), 0.25)
    _lit((0.9, 0.9, 7.5), (0, 0, -4), 70, (0.55, 0.72, 1.0), 0.8)
    dust(S, (2.4, 2.2, 8), 140, (0.01, 0.01, 0.05), (0, 0, 0), 0.002, (1.0, 0.84, 0.6), 1.2)
    haze(S)
    return NS(car=car, floor=H, buffer=z0 + 0.95, width=w, depth=d, bottom=z0)


# ================================================================ đường ven sông, công viên tuyết
def river_path(S, time="morning", bench=True, people=True, oaks=True):
    """Đường dạo ven sông: lối lát gạch chạy dọc y, lan can thép và mặt nước rộng bên phải (+x), hàng cây và ghế bên trái, cầu dây văng, phố bên kia sông. Gốc: giữa lối đi.

    .bench = điểm ngồi (−1.75, 0.55, 0.45), ghế quay mặt ra sông (+x) — đổi bằng .seat_root. time = "dawn" | "morning" | "evening"."""
    sun, ni, air, hot, pw, tint = {"dawn": ((24, 3), 0.055, (0.42, 0.42, 0.52), (1.3, 0.80, 0.50), 2.0, (1.0, 0.66, 0.42)), "morning": ((34, 16), 0.10, (0.78, 0.76, 0.74), (1.9, 1.5, 1.05), 4.8, (1.0, 0.84, 0.62)), "evening": ((30, 6), 0.075, (0.76, 0.54, 0.46), (2.5, 1.3, 0.6), 4.2, (1.0, 0.56, 0.28))}[time]
    begin(S, far=1600.0, exposure=0.28 if time != "morning" else 0.16)
    dome(S, sun=sun, nishita=ni, air=air, sunny=hot, clouds=0.45, lit=(1.5, 1.1, 0.85))
    k, stone = Kit(), grain("quay_stone", (0.25, 0.245, 0.235), (0.40, 0.39, 0.37), scale=5, bump=0.4, dist=0.005, rough=0.85)
    k.box((4.6, 460, 0.12), (0, 150, -0.06), tiles("pavers", (0.34, 0.325, 0.30), (0.15, 0.145, 0.135), (0.30, 0.15), 0.72, 0.5)).box((0.55, 460, 0.40), (2.55, 150, 0.0), stone, 0.02).box((0.4, 460, 4.0), (2.65, 150, -2.0), stone)
    st = col("rail_dark", (0.05, 0.053, 0.058), rough=0.4, metal=0.7)
    for i in range(110):
        y = -50 + 2.0 * i
        k.box((0.05, 0.012, 0.95), (2.55, y, 0.66), st, 0.002)
    for z in (0.45, 0.65, 0.85):
        k.tube([(2.55, -60, z), (2.55, 180, z)], 0.0055, col("steel", (0.50, 0.50, 0.505), rough=0.30, metal=1.0), n=6)
    k.box((0.09, 240, 0.035), (2.55, 60, 1.14), oak("rail_oak", (0.27, 0.15, 0.075), (0.46, 0.29, 0.16), "Y", 0.45), 0.008)
    k.ob("quay")

    def water(n):
        m, nt, p = R._nodes(n)
        p.inputs["Base Color"].default_value, p.inputs["Roughness"].default_value = (0.012, 0.030, 0.034, 1), 0.06
        p.inputs["Specular IOR Level"].default_value = 0.6
        R._bump(nt, p, R._noise(nt, R._coords(nt, (0.55, 0.16, 1)), 1.0, 6, 0.62), 0.55, 0.12)
        nt.nodes["Mapping"].name = "flow"
        return m
    wm = Q.mat("river", water)
    plane("river", 2.8, 150, -200, 900, wm, -1.6)
    S.value(wm.node_tree.nodes["flow"].inputs["Location"], "default_value", lambda g: g / 30 * 0.10, 1)
    plane("bank", -120, -2.3, -200, 500, lawn_mat("lawn", (0.030, 0.062, 0.013), (0.09, 0.145, 0.030)), -0.01)
    plane("far_bank", 150, 500, -200, 900, lawn_mat(), -0.6)
    grass(S, "verge", (-9, -2.35, -7, 14), 60, 0.10, falloff=14, colors=((0.030, 0.075, 0.012), (0.125, 0.20, 0.038)), wind=4)
    rnd = R.rng(8)
    if oaks:
        trees(S, "row", [(-4.6 + rnd.uniform(-0.4, 0.4), -14 + 8.2 * i, 0, rnd.uniform(0.95, 1.2)) for i in range(18)] + [(-13 - rnd.uniform(0, 10), -10 + 9 * i, 0, rnd.uniform(1.0, 1.4)) for i in range(14)], "oak", variants=2)
    k = Kit()                                                                      # cầu dây văng
    y, white = 150, col("bridge_white", (0.60, 0.61, 0.62), rough=0.5)
    k.box((240, 12, 1.4), (75, y, 9.5), white)
    for x in (38, 112):
        for s in (-1, 1):
            k.tube([(x, y + s * 7, -2), (x, y + s * 4.5, 26), (x, y, 48)], 1.1, white, n=8, radii=[1.3, 1.0, 0.7])
        for i in range(1, 9):
            for e in (-1, 1):
                k.tube([(x, y, 46 - 2.2 * (8 - i) * 0.6), (x + e * 4.3 * i, y, 10)], 0.10, white, n=4)
    for x in (10, 70, 140):
        k.box((3, 9, 12), (x, y, 3), stone, 0.1)
    k.ob("bridge")
    skyline("far_city", y=210, n=24, width=320, lit=0.35 if time != "morning" else 0.05, tall=(8, 30), x=90, deep=90)
    side = [put(f"bank_city{i}", tower(60 + i, 6, 6 + 3 * i, 12, 0.30 if time != "morning" else 0.06, c, s_), None, (175 + 6 * i, 0, -0.6), (0, 0, -math.pi / 2)) for i, (c, s_) in enumerate((((0.40, 0.36, 0.31), "flat"), ((0.33, 0.18, 0.12), "brick"), ((0.10, 0.11, 0.12), "glass")))]
    for i, ob in enumerate(side):
        ob.location = (0, 0, 0)
        scatter(f"bank_row{i}", ob, [(160 + rnd.uniform(0, 20), -80 + 22 * (3 * j + i), -0.6, 0, rnd.uniform(0.9, 1.2)) for j in range(6)])
    lp = put("lamp", lamppost(4.0, time != "morning", "park"))
    scatter("lamps", lp, [(-2.15, 6 + 14 * i, 0, 0, 1) for i in range(-2, 10)])
    b, seat = None, Vector((-1.75, 0.55, 0.45))
    if bench:
        b = Q.bench("river_bench")
        b.root.location, b.root.rotation_mode, b.root.rotation_euler = (-1.80, 0.55, 0), "XYZ", (0, 0, math.pi / 2)
        q = Q.bench("river_bench2")
        q.root.location, q.root.rotation_mode, q.root.rotation_euler = (-1.80, 14.0, 0), "XYZ", (0, 0, math.pi / 2)
    if people:
        for i, (x, y0, v, gait) in enumerate(((0.9, 16, -2.7, "run"), (-0.6, 20, 1.2, "walk"), (1.2, 30, -1.25, "walk"), (0.2, 46, -2.6, "run"))):
            Q.bystander(S, lambda g, x=x, y0=y0, v=v: (x, y0 + v * (g - S.total / 2) / 30, 0 if v < 0 else 180, abs(v) * g / 30), gait, shirt=((0.55, 0.14, 0.03), (0.10, 0.12, 0.16), (0.45, 0.42, 0.36), (0.05, 0.24, 0.26))[i], pants=(0.04, 0.045, 0.06), seed=i, name=f"stroller{i}")
        boat = Kit()                                                               # hai thuyền chèo trôi trên sông
        boat.grid([[(1.0 * s_ * (1 - u * u) ** 0.5 * 0.32, 4.2 * u, 0.22 - 0.30 * (1 - abs(s_)) * (1 - u * u)) for s_ in np.linspace(-1, 1, 9)] for u in np.linspace(-0.999, 0.999, 30)], col("scull", (0.60, 0.58, 0.52), rough=0.25, coat=0.6))
        bo = boat.ob("boat")
        for i, (x, y0, v) in enumerate(((26, 30, 2.6), (44, 70, -2.2))):
            o = put(f"boat{i}", bo.data)
            S.move(o, lambda g, x=x, y0=y0, v=v: Vector((x, y0 + v * (g - S.total / 2) / 30, -1.62)))
        bo.hide_render = True
    sunlight(sun, pw, tint, 0.7)
    _lit((-1.8, 3.4, 3.0), (0, 0, 1.2), 60, (0.70, 0.84, 1.0), 1.5)
    soft((1.6, -4.4, 2.3), (0, 0, 1.1), 65, (1.0, 0.90, 0.80), 2.4)
    dust(S, (6, 8, 3), 60, (0.04, 0.02, 0.02), (0, 1, 1.4), 0.002, (1.0, 0.86, 0.62), 0.8)
    haze(S, 24, 480 if time == "morning" else 330)
    return NS(bench=seat, seat_root=b.root if b else None, rail=2.55)


def snowy_park(S, time="golden", stall=True, people=True, falling=True):
    """Công viên thành phố phủ tuyết: thảm tuyết có dấu chân, cây trơ cành, đèn dây ấm, quầy ca cao gỗ bốc hơi bên trái sau, trẻ con đứng chơi, đồi trượt, nhà phố xa.

    time = "golden" (nắng thấp) | "dusk" (đèn dây sáng) | "day". .z(x, y) = cao độ tuyết, .stall = quầy (mặt quầy cao 1.05)."""
    dusk = time == "dusk"
    begin(S, far=900.0, exposure=0.42 if dusk else 0.18)
    sun = (-34, 15) if time == "golden" else (-40, 28)
    if dusk:
        dome(S, sun=(-34, 1), nishita=0.045, air=(0.22, 0.25, 0.40), sunny=(0.75, 0.46, 0.40), clouds=0.3, stars=0.15)
    else:
        dome(S, sun=sun, nishita=0.085, air=(0.76, 0.62, 0.58) if time == "golden" else (0.74, 0.80, 0.88), sunny=(2.4, 1.35, 0.75) if time == "golden" else (1.5, 1.4, 1.25), clouds=0.35, lit=(1.4, 1.0, 0.8))
    white = grain("park_snow", (0.50, 0.55, 0.65), (0.74, 0.78, 0.85), scale=2.2, bump=0.45, dist=0.010, rough=0.88)
    prints = [(0.55 + 0.11 * (-1) ** i + 0.25 * math.sin(i * 0.21), -6 + 0.55 * i) for i in range(40)] + [(-6 + 0.5 * i, 3.4 + 0.10 * (-1) ** i + 0.3 * math.sin(i * 0.3)) for i in range(26)]

    def z(x, y):
        x, y = np.asarray(x, float), np.asarray(y, float)
        r = np.hypot(x, y)
        h = (fbm(x * 0.10, y * 0.10, 3, 4) - 0.5) * 1.1 * np.clip((r - 3) / 12, 0, 1) + (fbm(x * 1.4, y * 1.4, 5, 4) - 0.5) * 0.07
        return h + 5.5 * np.exp(-(((x - 24) / 13) ** 2 + ((y - 34) / 11) ** 2))
    xs, ys = spread(3.6, 0.045, 260, 1.07), spread(5.0, 0.045, 260, 1.07)
    X, Y = np.meshgrid(xs, ys)
    Z = z(X, Y)
    for px, py in prints:
        m = (abs(X - px) < 0.3) & (abs(Y - py) < 0.3)
        q = ((X[m] - px) / 0.055) ** 2 + ((Y[m] - py) / 0.145) ** 2
        Z[m] += -0.050 * np.exp(-q ** 2) + 0.013 * np.exp(-(np.sqrt(q) - 1.35) ** 2 / 0.05)
    field("snowfield", xs, ys, Z, white)
    one = lambda x, y: float(z(np.array([x]), np.array([y]))[0])
    rnd = R.rng(21)
    trees(S, "winter", [(x, y, one(x, y) - 0.05, rnd.uniform(0.9, 1.35)) for x, y in [(-7, 11), (-11, 17), (5.6, 13), (9, 9.5), (-15, 9), (1.5, 24), (-5, 27), (14, 22), (-20, 26), (8, 38), (-12, 40), (30, 24), (-26, 14), (7, -9), (-8, -10), (-15, -4), (15, -5), (2, -16)]], "oak", "bare", variants=3)
    trees(S, "firs", [(x, y, one(x, y) - 0.1, rnd.uniform(0.8, 1.3)) for x, y in ((-9.5, 22), (11.5, 27), (-18, 34), (19, 14), (-24, 38), (4, 44), (-13, -14), (12, -14))], "pine", "snowy", variants=2)
    k, wood, iron = Kit(), grain("stall_wood", (0.20, 0.115, 0.06), (0.38, 0.245, 0.14), scale=4, axis=(9, 9, 0.6), bump=0.35, dist=0.003, rough=0.75), col("post_iron", (0.020, 0.022, 0.024), rough=0.4, metal=0.5)
    sx, sy = -3.4, 6.2
    if stall:                                                                      # quầy gỗ mái dốc phủ tuyết, nồi, cốc, đèn
        for i in range(15):
            k.box((0.165, 0.035, 1.02), (sx - 1.20 + 0.172 * i, sy - 0.80, 0.51 + (0.004 if i % 2 else 0)), wood, 0.004)
        k.box((2.75, 0.55, 0.05), (sx, sy - 0.85, 1.05), oak("counter_oak", (0.32, 0.20, 0.10), (0.50, 0.35, 0.20), "X"), 0.008).box((2.6, 0.05, 2.3), (sx, sy + 0.85, 1.15), wood).box((0.05, 1.7, 2.3), (sx - 1.28, sy, 1.15), wood).box((0.05, 1.7, 2.3), (sx + 1.28, sy, 1.15), wood)
        for s in (-1, 1):
            k.box((0.09, 0.09, 2.45), (sx + s * 1.27, sy - 0.98, 1.22), wood, 0.008).box((3.2, 1.40, 0.06), (sx, sy + s * 0.62, 2.72), wood, 0.004, (-s * 0.52, 0, 0)).box((3.24, 1.42, 0.13), (sx, sy + s * 0.64, 2.83), white, 0.055, (-s * 0.52, 0, 0))
        st = col("steel", (0.50, 0.50, 0.505), rough=0.30, metal=1.0)
        k.lathe([(0, 0), (0.17, 0), (0.175, 0.01), (0.175, 0.30), (0.185, 0.305), (0.185, 0.315), (0.15, 0.335), (0.02, 0.35), (0.02, 0.38), (0, 0.38)], st, (sx - 0.55, sy - 0.72, 1.075), n=36)
        for i in range(7):
            k.lathe([(0, 0), (0.028, 0), (0.038, 0.095), (0.036, 0.095)], col(f"cocoa_cup{i % 3}", ((0.55, 0.05, 0.03), (0.62, 0.60, 0.55), (0.04, 0.17, 0.15))[i % 3], rough=0.5), (sx + 0.15 + 0.11 * i, sy - 0.80 + 0.05 * (i % 2), 1.075), n=20)
        for i in range(3):
            k.box((2.3, 0.26, 0.03), (sx, sy + 0.70, 1.25 + 0.40 * i), wood, 0.003)
            for j in range(9):
                k.lathe([(0, 0), (0.05, 0), (0.05, 0.15), (0.035, 0.17), (0, 0.17)], col(f"jar{(i + j) % 4}", ((0.30, 0.13, 0.05), (0.55, 0.50, 0.40), (0.40, 0.06, 0.03), (0.10, 0.16, 0.12))[(i + j) % 4], rough=0.35, coat=0.4), (sx - 0.95 + 0.235 * j, sy + 0.68, 1.27 + 0.40 * i), n=16)
        k.box((2.4, 0.03, 0.03), (sx, sy - 0.9, 2.30), col("led_warm", (1.0, 0.80, 0.55), glow=8.0))
    k.ob("stall")
    bulbs, wire = Kit(), Kit()                                                      # dây đèn giữa các cột
    poles = [(-5.6, 3.0), (-1.4, 9.4), (4.6, 7.2), (8.6, 14.5), (1.4, 17)]
    for x, y in poles:
        wire.tube([(x, y, one(x, y)), (x, y, 3.7)], 0.045, iron, n=10)
    for a, b in ((0, 1), (1, 2), (2, 3), (1, 4), (4, 3)):
        p, q = Vector((*poles[a], 3.65)), Vector((*poles[b], 3.65))
        pts = [p.lerp(q, u) - Vector((0, 0, 0.75 * 4 * u * (1 - u) * (p - q).length / 8)) for u in np.linspace(0, 1, 25)]
        wire.tube(pts, 0.008, iron, n=4)
        for c in pts[1:-1]:
            bulbs.ball(c - Vector((0, 0, 0.06)), 0.040, col("fairy", (1.0, 0.66, 0.32), glow=22 if dusk else 9), 8)
    wire.ob("wires")
    bulbs.ob("bulbs")
    lp = put("lamp", lamppost(4.0, dusk, "park"))
    scatter("lamps", lp, [(3.4, 15, one(3.4, 15), 0, 1), (-6, 33, one(-6, 33), 0, 1), (12, 34, one(12, 34), 0, 1)])
    if stall:
        ob = Q.steam(S, (sx - 0.55, sy - 0.72, 1.45), 0.8, 0.13, strength=0.8, name="cocoa_steam")
        ob.visible_shadow = False
    if people:
        for i, (x, y, a, s) in enumerate(((-3.0, 4.7, 180, 1.0), (-2.3, 4.6, 165, 0.94), (-4.1, 4.4, 200, 0.70), (5.2, 11.5, 30, 0.62), (6.1, 11.9, -40, 0.66), (7.6, 17, 10, 1.0))):
            q = Q.bystander(S, lambda g, x=x, y=y, a=a: (x, y, a, 0), "stand", shirt=((0.30, 0.05, 0.035), (0.06, 0.12, 0.20), (0.62, 0.36, 0.04), (0.05, 0.30, 0.28), (0.50, 0.10, 0.20), (0.12, 0.10, 0.09))[i], pants=(0.05, 0.05, 0.07), hair=((0.35, 0.05, 0.04), (0.50, 0.48, 0.42), (0.06, 0.18, 0.24))[i % 3], seed=i, size=s, name=f"parkgoer{i}")
            lift = Q.empty(f"snow{i}", (0, 0, one(x, y)))
            q.root.parent = lift
        sled = Kit().box((0.34, 0.95, 0.05), (0, 0, 0.12), col("sled", (0.52, 0.05, 0.03), rough=0.35, coat=0.5), 0.02).tube([(-0.15, -0.55, 0.16), (-0.15, -0.42, 0.03), (-0.15, 0.48, 0.02)], 0.016, wood, res=4).tube([(0.15, -0.55, 0.16), (0.15, -0.42, 0.03), (0.15, 0.48, 0.02)], 0.016, wood, res=4)
        sled.ball((0, 0.05, 0.62), 0.12, fabric("sled_hat", (0.62, 0.40, 0.05), 300), 14).tube([(0, 0.12, 0.15), (0, 0.10, 0.52)], 0.15, fabric("sled_coat", (0.05, 0.25, 0.42), 300), n=12, radii=[1.1, 0.7]).tube([(0.08, 0.05, 0.20), (0.09, -0.38, 0.24)], 0.06, fabric("sled_leg", (0.05, 0.05, 0.07), 300)).tube([(-0.08, 0.05, 0.20), (-0.09, -0.38, 0.24)], 0.06, fabric("sled_leg", (0.05, 0.05, 0.07), 300))
        so = sled.ob("sled")

        def ride(g):                                                               # trượt đồi, lặp mỗi 4 giây
            u = ((g / 30) % 4) / 4
            x, y = 24 - 15 * u ** 1.4, 33 - 14 * u ** 1.4
            zz = one(x, y)
            return Matrix.Translation((x, y, zz)) @ Matrix.Rotation(-0.82, 4, "Z") @ Matrix.Rotation(-0.25 * (1 - u), 4, "X")
        S.move(so, ride)
    skyline("park_city", y=105, n=24, width=300, lit=0.40 if dusk else 0.14, tall=(3, 7), deep=50, sort=TOWN)
    if falling:
        snow(S, n=420, speed=0.8)
    if not dusk:
        sunlight(sun, 4.6 if time == "golden" else 4.4, (1.0, 0.60, 0.34) if time == "golden" else (1.0, 0.93, 0.82), 0.7)
        _lit((-2.4, 3.6, 2.6), (0, 0, 1.1), 50, (0.66, 0.80, 1.0), 1.5)
        soft((2.0, -4.4, 2.3), (0, 0, 1.1), 48, (1.0, 0.86, 0.76), 2.4)
    else:
        _lit((-2.0, 3.0, 3.2), (0, 0, 1.0), 62, (1.0, 0.72, 0.44), 0.9)
        soft((2.0, -4.0, 2.3), (0, 0, 1.1), 40, (1.0, 0.80, 0.60), 2.0)
    if stall:
        _lit((sx, sy - 0.75, 2.25), (sx, sy - 0.6, 0.8), 55 if dusk else 22, (1.0, 0.76, 0.48), 2.2, 0.15)
    haze(S, 18, 240)
    return NS(z=one, stall=Vector((sx, sy - 0.85, 1.075)), prints=prints)
