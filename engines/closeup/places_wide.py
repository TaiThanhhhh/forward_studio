"""Nơi chốn rộng của các phim tháng Một (D-057): bãi cỏ làng, thảo nguyên, bãi biển và bờ kè, nhà thi đấu / xưởng thử, tháp rơi không trọng lượng, cung kính 1854, sân vận động 1908. Dùng qua `places`."""
import math
from types import SimpleNamespace as NS

import numpy as np
import props as Q
import rig as R
from mathutils import Matrix, Vector
from places_city import onlookers
from places_kit import (asphalt_mat, begin, dome, dust, fbm, field, grass, haze, hills, lamppost, lawn_mat, planks, plane, rain, scatter, soft, spread, stands, sunlight, tiles, trees)
from places_play import _graph
from props import col, fabric, grain, Kit, put


def _lit(at, look, power, color, size, size_y=None, gloss=False):
    """Đèn mặt không hiện hình; gloss=True thì có vệt phản chiếu (đèn thật trong cảnh: đèn đường, đèn tiệm)."""
    li = R.area(at, look, power, color, size, size_y=size_y)
    li.visible_camera, li.visible_glossy = False, gloss
    return li


def village_green(S, time="winter", people=True, stalls=True):
    """Bãi cỏ làng cạnh hội chợ: cỏ ngắn, vòng người đứng xem, nhà gạch và đá có khói bếp, nhà thờ tháp nhọn, quầy gỗ, dây cờ. Gốc giữa bãi; dây kéo co nằm dọc x (từ −4 tới 4) hoặc dọc y đều thoáng.

    time = "winter" (trời lạnh, nắng thấp, cây trơ) | "summer". Khán giả đứng ở |y| ≥ 4.6 phía sau (+y) và hai đầu."""
    cold = time == "winter"
    sun = (-44, 12) if cold else (-50, 34)
    begin(S, far=900.0, exposure=0.12)
    dome(S, sun=sun, nishita=0.090, air=(0.74, 0.68, 0.66) if cold else (0.68, 0.76, 0.84), sunny=(2.3, 1.45, 0.88) if cold else (1.5, 1.4, 1.2), clouds=0.42, lit=(1.5, 1.15, 0.92))
    xs, ys = spread(9, 0.4, 300, 1.12), spread(9, 0.4, 300, 1.12)
    X, Y = np.meshgrid(xs, ys)
    z = lambda x, y: (fbm(x * 0.05, y * 0.05, 4, 4) - 0.5) * 1.4 * np.clip((np.hypot(x, y) - 12) / 40, 0, 1)
    one = lambda x, y: float(z(np.array([x], float), np.array([y], float))[0])
    field("green", xs, ys, z(X, Y), lawn_mat("lawn_w", (0.045, 0.065, 0.020), (0.135, 0.145, 0.050)) if cold else lawn_mat("lawn", (0.030, 0.062, 0.013), (0.09, 0.145, 0.030)))
    grass(S, "turf", (-9, 9, -7, 10), 130, 0.045, falloff=7, colors=((0.055, 0.080, 0.022), (0.21, 0.205, 0.085)) if cold else ((0.030, 0.082, 0.014), (0.115, 0.20, 0.036)), wind=3)
    rnd = R.rng(41)
    k = Kit()                                                                      # nhà làng: gạch, đá, mái ngói, ống khói, cửa sổ sáng
    path = grain("gravel", (0.16, 0.135, 0.10), (0.36, 0.31, 0.24), scale=18, bump=0.6, dist=0.01, rough=0.95)
    k.box((120, 3.0, 0.06), (0, 21, 0.01), path)
    walls = (tiles("cot_brick", (0.33, 0.165, 0.105), (0.20, 0.13, 0.095), (0.22, 0.07), 0.9, turn=(math.pi / 2, 0, 0)), grain("cot_render", (0.52, 0.49, 0.42), (0.66, 0.63, 0.56), scale=2, bump=0.2, dist=0.01, rough=0.9), tiles("cot_stone", (0.36, 0.32, 0.25), (0.21, 0.19, 0.155), (0.40, 0.19), 0.95, turn=(math.pi / 2, 0, 0)))
    roof, trim, pane, lit = grain("cot_roof", (0.10, 0.055, 0.038), (0.24, 0.13, 0.085), scale=6, axis=(1, 5, 5), bump=0.8, dist=0.02, rough=0.85), col("row_trim", (0.56, 0.54, 0.48), rough=0.6), col("pane_dark", (0.03, 0.04, 0.05), rough=0.05, coat=1.0), col("row_lit", (1.0, 0.70, 0.40), glow=2.4)
    for i in range(9):
        x, w, h, d = -52 + 12.2 * i + rnd.uniform(-1, 1), rnd.uniform(7.5, 10), rnd.uniform(4.4, 5.2), 7.0
        y, m = 27 + rnd.uniform(0, 3), walls[i % 3]
        k.box((w, d, h), (x, y + d / 2, h / 2), m).add([(x - w / 2, y, h), (x - w / 2, y + d, h), (x - w / 2, y + d / 2, h + 3), (x + w / 2, y, h), (x + w / 2, y + d, h), (x + w / 2, y + d / 2, h + 3)], [(0, 1, 2), (4, 3, 5)], m, False)
        for s in (-1, 1):
            k.box((w + 0.7, 5.0, 0.20), (x, y + d / 2 + s * 1.92, h + 1.42), roof, 0.01, (-s * 0.71, 0, 0))
        k.box((0.95, 0.75, 2.6), (x + w / 2 - 1.3, y + d / 2, h + 3.0), walls[0])
        k.box((1.15, 0.10, 2.25), (x - 0.4, y - 0.02, 1.12), trim, 0.01).box((0.92, 0.12, 2.05), (x - 0.4, y - 0.04, 1.03), col(f"row_door{i % 4}", ((0.05, 0.13, 0.20), (0.33, 0.045, 0.03), (0.04, 0.11, 0.075), (0.42, 0.26, 0.04))[i % 4], rough=0.3, coat=0.5), 0.01)
        for q in (-0.32, 0.30):
            for zz in (1.35, 3.45):
                k.box((1.25, 0.10, 1.15), (x + q * w, y - 0.02, zz), trim, 0.01).box((1.08, 0.12, 0.98), (x + q * w, y - 0.03, zz), lit if (i + int(zz)) % 3 == 0 and cold else pane).box((0.05, 0.13, 1.0), (x + q * w, y - 0.035, zz), trim).box((1.1, 0.13, 0.04), (x + q * w, y - 0.035, zz), trim)
    cx, cy = 21, 56                                                                # nhà thờ đá, tháp nhọn
    k.box((8, 20, 7.5), (cx, cy, 3.7), walls[2]).box((5.4, 5.4, 15), (cx, cy - 11, 7.5), walls[2], 0.05).lathe([(3.9, 15), (0.05, 27)], roof, (cx, cy - 11, 0), n=4, mx=None).box((1.4, 0.1, 3.0), (cx, cy - 13.75, 10.4), pane)
    for s in (-1, 1):
        k.box((5.6, 20.6, 0.25), (cx + s * 2.2, cy, 9.0), roof, 0, (0, s * 0.80, 0))
    k.ob("village")
    if stalls:
        k, wood = Kit(), grain("stall_wood", (0.20, 0.115, 0.06), (0.38, 0.245, 0.14), scale=4, axis=(9, 9, 0.6), bump=0.35, dist=0.003, rough=0.75)
        for i, x in enumerate((-17.5, -12.2, 12.4, 17.8)):
            y, c = 13.5 + 0.8 * (i % 2), ((0.42, 0.06, 0.04), (0.05, 0.16, 0.14), (0.46, 0.29, 0.05))[i % 3]
            k.box((3.4, 0.10, 1.0), (x, y - 1.0, 0.5), wood, 0.006).box((3.7, 0.60, 0.05), (x, y - 1.05, 1.03), wood, 0.006).box((3.4, 0.06, 2.3), (x, y + 1.0, 1.15), wood)
            for s in (-1, 1):
                k.box((0.08, 2.0, 2.3), (x + s * 1.7, y, 1.15), wood).box((4.0, 1.42, 0.05), (x, y + s * 0.62, 2.72), fabric(f"stall_top{i % 3}", c, 300), 0, (-s * 0.55, 0, 0))
            for j in range(7):
                k.ball((x - 1.5 + 0.5 * j, y - 1.3, 2.28), 0.035, col("fairy", (1.0, 0.66, 0.32), glow=12), 7).box((0.24, 0.2, 0.18), (x - 1.5 + 0.5 * j, y - 1.02, 1.14), col(f"goods{(i + j) % 4}", ((0.45, 0.22, 0.08), (0.52, 0.06, 0.04), (0.60, 0.52, 0.36), (0.06, 0.20, 0.16))[(i + j) % 4], rough=0.6), 0.03)
        k.ob("stalls")
    k, iron = Kit(), col("post_iron", (0.020, 0.022, 0.024), rough=0.4, metal=0.5)   # dây cờ tam giác trên cột
    poles = [(-9, 9.5), (0, 11), (9, 9.5), (13.5, -2), (-13.5, -2)]
    for x, y in poles:
        k.tube([(x, y, 0), (x, y, 4.0)], 0.04, iron, n=8)
    flags = [Kit() for _ in range(3)]
    for (ax, ay), (bx, by) in zip([poles[4], *poles[:3]], poles[:4]):
        p, q = Vector((ax, ay, 3.95)), Vector((bx, by, 3.95))
        n = int((q - p).length / 0.42)
        pts = [p.lerp(q, u) - Vector((0, 0, 2.6 * u * (1 - u))) for u in np.linspace(0, 1, n + 1)]
        k.tube(pts, 0.006, iron, n=4)
        d = (q - p).normalized() * 0.13
        for i, c in enumerate(pts[1:-1]):
            flags[i % 3].add([c - d, c + d, c + Vector((0, 0.03 * math.sin(i), -0.30))], [(0, 1, 2)], fabric(f"bunting{i % 3}", ((0.50, 0.06, 0.04), (0.62, 0.58, 0.48), (0.05, 0.19, 0.24))[i % 3], 300), False)
    k.ob("poles")
    for i, f in enumerate(flags):
        f.ob(f"bunting{i}")
    season = "bare" if cold else "summer"
    trees(S, "oaks", [(x, y, one(x, y) - 0.05, rnd.uniform(1.0, 1.5)) for x, y in ((-22, 19), (24, 18), (-34, 23), (36, 23), (-8, 40), (7, 44), (-26, 44), (40, 46), (-18, -14), (19, -15), (3, -22), (-30, -8), (31, -5), (-44, 38))], "oak", season, variants=2)
    trees(S, "hedge", [(-60 + 2.1 * i, 24.4, 0, rnd.uniform(1.0, 1.4)) for i in range(58) if i % 6], "bush", "summer", variants=2, wind=0)
    hills("downs", lawn_mat("downs", (0.050, 0.065, 0.025), (0.13, 0.135, 0.060), 0.3), y=190, height=30, width=1100, depth=160)
    if people:
        spots = [(x + rnd.uniform(-0.15, 0.15), 4.9 + 0.65 * (i % 2) + 0.012 * x * x + rnd.uniform(-0.1, 0.1), 0, 0.06 * x) for i, x in enumerate(np.arange(-7.6, 7.7, 0.58))]
        spots += [(s * (8.6 + 0.6 * (i % 2)), -2.6 + 0.62 * i, 0, s * 1.3) for s in (-1, 1) for i in range(11)]
        onlookers(S, "villagers", spots, coats=cold)
        for i, (x, y, v) in enumerate(((-8, 21, 1.2), (10, 20.4, -1.1))):
            Q.bystander(S, lambda g, x=x, y=y, v=v: (x + v * (g - S.total / 2) / 30, y, 90 if v > 0 else -90, abs(v) * g / 30), "walk", shirt=((0.30, 0.06, 0.04), (0.08, 0.12, 0.17))[i], seed=i, name=f"stroller{i}")
    for i in range(3):
        Q.steam(S, (-52 + 12.2 * (2 * i + 2) + 2.6, 30.5, 9.4), 4.5, 0.7, strength=0.5, name=f"chimney{i}").visible_shadow = False
    sunlight(sun, 4.4, (1.0, 0.80, 0.56) if cold else (1.0, 0.93, 0.80), 0.7)
    soft((2.2, -4.6, 2.4), (0, 0, 1.0), 85, (1.0, 0.90, 0.80), 2.6)
    _lit((-2.4, 3.8, 3.0), (0, 0, 1.0), 70, (0.72, 0.85, 1.0), 1.6)
    haze(S, 20, 260)
    return NS(z=one)


def savanna(S, time="golden", water=True, herd=True):
    """Thảo nguyên vàng: cỏ khô cao, cây keo tán dẹt, vũng nước ở (0, 7) bán kính ~5 m, linh dương xa, núi mờ. Gốc: bờ vũng nước phía máy quay; con vật chính (đạo diễn dựng) đứng quanh (0…2, 1).

    time = "golden" | "sunrise" (đồng cỏ khô lúc mặt trời mọc: dùng cho bãi hạ cánh, đặt water=False)."""
    rise = time == "sunrise"
    sun = (30, 5) if rise else (-38, 13)
    begin(S, far=4000.0, exposure=0.22 if rise else 0.05)
    dome(S, sun=sun, nishita=0.095, air=(0.86, 0.60, 0.42), sunny=(3.0, 1.55, 0.65), clouds=0.30, lit=(1.7, 1.08, 0.72), shade=(0.56, 0.46, 0.46))
    xs, ys = spread(9, 0.35, 1500, 1.11), spread(12, 0.35, 1500, 1.11)
    X, Y = np.meshgrid(xs, ys)
    pool = lambda x, y: np.hypot(x / 6.4, (y - 7) / 4.6) + 0.10 * np.sin(np.arctan2(y - 7, x) * 3 + 1)

    def z(x, y):
        x, y = np.asarray(x, float), np.asarray(y, float)
        h = (fbm(x * 0.012, y * 0.012, 5, 5) - 0.5) * 9 * np.clip((np.hypot(x, y) - 18) / 90, 0, 1) + (fbm(x * 0.6, y * 0.6, 3, 4) - 0.5) * 0.10
        return h - 0.45 * np.clip(1.15 - pool(x, y), 0, 0.5) * 2 if water else h
    one = lambda x, y: float(z(np.array([x]), np.array([y]))[0])
    soil = grain("dry_soil", (0.22, 0.140, 0.065), (0.46, 0.330, 0.170), scale=1.6, bump=0.8, dist=0.03, rough=1.0)
    field("plain", xs, ys, z(X, Y), soil)
    dry = ((0.24, 0.150, 0.045), (0.62, 0.43, 0.165))
    keep = (lambda x, y: (pool(x, y) > 1.32) & (np.hypot(x, y) > 1.5)) if water else (lambda x, y: np.hypot(x, y) > 1.1)
    grass(S, "gold", (-16, 16, -9, 30), 26, 0.42, keep, falloff=16, z=z, colors=dry, wind=9)
    grass(S, "short", (-10, 10, -8, 13), 60, 0.10, (lambda x, y: pool(x, y) > 1.10) if water else None, falloff=9, z=z, colors=dry, wind=5, seed=9)
    if water:
        wm = Q.mat("waterhole", lambda n: R.solid(n, (0.055, 0.050, 0.030), rough=0.05, coat=0.6))
        plane("waterhole", -9, 9, 1, 13, wm, -0.14)
    rnd = R.rng(5)
    trees(S, "acacia", [(x, y, one(x, y) - 0.1, rnd.uniform(1.0, 1.7)) for x, y in ((-13, 26), (17, 34), (-34, 52), (6, 74), (38, 66), (-60, 90), (60, 110), (-20, 130), (28, 150), (-90, 160), (95, 170), (-26, -18), (22, -26), (0, 210), (-140, 230), (130, 240))], "oak", "summer", variants=2)
    trees(S, "scrub", [(rnd.uniform(-60, 60), rnd.uniform(20, 120), 0, rnd.uniform(0.7, 1.4)) for _ in range(40)], "bush", "autumn", variants=2, wind=0)
    k, hide = Kit(), grain("antelope", (0.22, 0.115, 0.050), (0.42, 0.250, 0.120), scale=8, rough=0.8)
    k.tube([(0, 0.46, 0.92), (0, 0.15, 0.94), (0, -0.30, 0.96), (0, -0.52, 1.10)], 0.19, hide, n=14, radii=[0.75, 1.0, 1.05, 0.55]).tube([(0, -0.48, 1.05), (0, -0.62, 1.28), (0, -0.66, 1.42)], 0.075, hide, n=10).ball((0, -0.76, 1.42), 0.07, hide, 12, (0.75, 1.75, 0.85))
    for s in (-1, 1):
        k.tube([(s * 0.03, -0.70, 1.48), (s * 0.06, -0.64, 1.66), (s * 0.04, -0.68, 1.80)], 0.012, col("horn", (0.03, 0.025, 0.02), rough=0.5), radii=[1, 0.8, 0.3]).tube([(s * 0.10, -0.38, 0.85), (s * 0.10, -0.40, 0.42), (s * 0.10, -0.37, 0.0)], 0.034, hide, radii=[1.4, 0.8, 0.7]).tube([(s * 0.10, 0.42, 0.85), (s * 0.11, 0.50, 0.44), (s * 0.10, 0.44, 0.0)], 0.036, hide, radii=[1.8, 0.8, 0.7])
    a = k.ob("antelope")
    if herd:
        scatter("herd", a, [(rnd.uniform(-26, 26), rnd.uniform(26, 58), 0.0, rnd.uniform(0, 6.28), rnd.uniform(0.85, 1.1)) for _ in range(24)])
        flock = Kit().tube([(0, -0.16, 0), (0, 0, 0.02), (0, 0.16, 0)], 0.045, col("bird", (0.10, 0.09, 0.08), rough=0.7), radii=[0.3, 1, 0.3]).ob("bird_body")
        for i in range(9):                                                         # chim bay qua chầm chậm
            b = put(f"bird{i}", Q.shared("bird_wing", lambda n: Kit().grid([[(x, -0.10 + 0.05 * abs(x), 0.0), (x, 0.10 - 0.10 * abs(x), 0.0)] for x in np.linspace(-0.55, 0.55, 9)], col("bird", (0.10, 0.09, 0.08), rough=0.7)).mesh(n)))
            S.move(b, lambda g, i=i: Matrix.Translation((-22 + 5.2 * (g - S.total / 2) / 30 + 1.6 * i, 34 + 2.2 * (i % 3), 9 + 0.7 * (i % 4))) @ Matrix.Rotation(-math.pi / 2, 4, "Z") @ Matrix.Rotation(0.5 * math.sin(g / 30 * 9 + i * 1.7), 4, "Y"))
        flock.hide_render = True
    else:
        a.hide_render = True
    hills("mesa", grain("mesa", (0.17, 0.12, 0.10), (0.30, 0.22, 0.17), scale=0.02, rough=1.0), y=1300, height=210, width=4200, scale=0.0018, depth=500, ridge=True)
    sunlight(sun, 4.8, (1.0, 0.70, 0.40), 0.7)
    soft((2.6, -4.8, 2.4), (0, 0, 1.2), 80, (1.0, 0.84, 0.66), 2.8)
    dust(S, (9, 10, 3), 110, (0.10, 0.03, 0.02), (0, 2, 1.4), 0.0024, (1.0, 0.82, 0.55), 1.0)
    haze(S, 26, 620)
    return NS(z=one, pool=Vector((0, 7, -0.14)), herd=a)


def beach(S, time="dawn", weather="calm", promenade=False, crowd=True):
    """Bờ biển hiện đại: sóng cuộn vào liên tục, cát ướt bóng, biển tới chân trời. Biển ở phía +y, mép nước quanh y = 4.5; gốc trên cát.

    promenade=True: gốc trên lối dạo lát đá cạnh bờ kè (dọc x), lan can thép ở y = 1.9, cột cờ phần phật, sóng đập kè. weather = "calm" | "storm" (trời nặng, mưa xiên gần ngang theo +x). time = "dawn" | "day" | "evening". crowd = vận động viên và khán giả xa; .shore(x, g) = mép nước."""
    storm = weather == "storm"
    sun = {"dawn": (20, 4), "day": (-46, 38), "evening": (-26, 7)}[time]
    begin(S, far=4000.0, exposure=0.18 if not storm else 0.10)
    if storm:
        dome(S, sun=(-20, 25), stops=[(0.0, (0.50, 0.55, 0.60)), (0.3, (0.30, 0.34, 0.39)), (1.0, (0.16, 0.19, 0.23))], air=(0.48, 0.53, 0.58), sunny=(0.58, 0.62, 0.66), clouds=0.8, lit=(0.70, 0.73, 0.76), shade=(0.24, 0.27, 0.31), speed=6)
    else:
        dome(S, sun=sun, nishita=0.10 if time == "day" else 0.085, air=(0.70, 0.78, 0.86) if time == "day" else (0.72, 0.56, 0.54), sunny=(1.5, 1.4, 1.2) if time == "day" else (2.8, 1.45, 0.75), clouds=0.45, lit=(1.6, 1.10, 0.85))
    top = -2.6 if promenade else 0.0                                                 # mặt cát hạ thấp khi đứng trên kè
    shore0 = 4.5 if not promenade else 9.0
    shore = lambda x, g: shore0 + 0.5 * math.sin(x * 0.11) - 0.9 * math.sin(g / 30 * 0.9 + x * 0.05)
    xs, ys = spread(10, 0.30, 600, 1.12), np.concatenate([np.linspace(-60, -9, 24), np.arange(-8.6, 16, 0.22), np.linspace(16.5, 60, 20)])
    X, Y = np.meshgrid(xs, ys)
    sand = Q.mat("sand", _sand)
    Z = top - 0.075 * (Y - shore0) * (Y > shore0 - 8) + 0.6 * (Y <= shore0 - 8) + (fbm(X * 0.8, Y * 0.8, 3, 5) - 0.5) * 0.14 * np.clip((shore0 - Y) / 3, 0, 1)
    field("sand", xs, ys, Z - (0.0 if promenade else 0.35 * (Y > shore0 - 8)), sand)
    sea = Q.mat("surf_sea", _sea)
    X2, Y2 = np.meshgrid(spread(16, 0.35, 2600, 1.14), np.concatenate([np.arange(shore0 - 1.6, 26, 0.16), 26 + 0.3 * 1.075 ** np.arange(120)]))
    amp = (0.42 if not storm else 0.85) * np.clip((Y2 - shore0) / 7, 0.02, 1)
    layers = []
    for v in range(2):                                                              # hai lớp sóng chạy ngược pha: mặt nước không bao giờ đứng
        ph = v * 2.1
        crest = np.maximum(0, np.sin(Y2 * 0.62 + 0.6 * np.sin(X2 * 0.07 + v) + ph)) ** 4
        Zs = top - 0.42 + amp * (0.95 * crest + 0.35 * (fbm(X2 * 0.35, Y2 * 0.5, 11 + v, 4) - 0.5)) - 0.05 * v
        o = field(f"sea{v}", X2[0], Y2[:, 0], Zs, sea)
        S.move(o, lambda g, v=v: Vector((0, -0.55 * math.sin(g / 30 * 0.9 + v * 0.4), 0.10 * math.sin(g / 30 * 0.9 + 1.2 + v * math.pi))))
        layers.append(o)
    foam = Kit()                                                                   # viền bọt chạy theo mép nước
    rn = np.random.default_rng(2)
    fm = col("foam", (0.80, 0.82, 0.83), rough=0.6)
    for _ in range(2600):
        x, r = rn.uniform(-26, 26), rn.uniform(0.012, 0.055)
        foam.ball((x, 0.5 * math.sin(x * 0.11) + abs(rn.normal()) * 0.45, 0.0), r, fm, 5, (1.6, 1.3, 0.35))
    fo = foam.ob("foam")
    zf = lambda g: top - (0.075 * (shore(0, g) - shore0)) - (0.0 if promenade else 0.35) + 0.03
    S.move(fo, lambda g: Vector((0, shore(0, g), zf(g))))
    if promenade:
        k, stone, st = Kit(), grain("quay_stone", (0.25, 0.245, 0.235), (0.40, 0.39, 0.37), scale=5, bump=0.4, dist=0.005, rough=0.45 if storm else 0.85), col("rail_dark", (0.05, 0.053, 0.058), rough=0.4, metal=0.7)
        k.box((240, 7.0, 0.3), (0, -1.2, -0.15), tiles("prom_slabs", (0.36, 0.34, 0.31), (0.16, 0.155, 0.145), (0.90, 0.60), 0.20 if storm else 0.75, 0.5)).box((240, 0.55, 0.5), (0, 2.25, -0.08), stone, 0.03).box((240, 0.8, 4.5), (0, 2.3, -2.5), stone).box((240, 9, 0.2), (0, -9.2, -0.22), asphalt_mat("asphalt_prom", wet=0.6 if storm else 0.0))
        for i in range(61):
            k.tube([(-90 + 3 * i, 1.9, 0), (-90 + 3 * i, 1.9, 1.1)], 0.028, st, n=8)
        for z_ in (0.35, 0.72, 1.10):
            k.tube([(-90, 1.9, z_), (90, 1.9, z_)], 0.022 if z_ > 1 else 0.012, st, n=8)
        for i in range(24):                                                        # nhà ven biển sau lưng
            c = ((0.60, 0.55, 0.46), (0.42, 0.50, 0.54), (0.62, 0.42, 0.33), (0.52, 0.53, 0.44))[i % 4]
            k.box((8.6, 9, 9 + 2.4 * (i * 7 % 3)), (-104 + 9 * i, -22, 4.5 + 1.2 * (i * 7 % 3)), col(f"sea_house{i % 4}", c, rough=0.8), 0.04)
            for q in range(9):
                k.box((1.2, 0.12, 1.6), (-106.6 + 9 * i + 2.6 * (q % 3), -17.45, 2.0 + 3.0 * (q // 3)), col("pane_dark", (0.03, 0.04, 0.05), rough=0.05, coat=1.0))
        k.ob("promenade")
        lp = put("lamp", lamppost(4.6, storm, "road"))
        scatter("lamps", lp, [(-60 + 15 * i + 4, 1.5, 0, -math.pi / 2, 1) for i in range(9)])
        for i in range(6):                                                         # cờ vải phần phật căng theo gió +x
            x = -17 + 7.5 * i
            Kit().tube([(x, 1.55, 0), (x, 1.55, 6.4)], 0.035, col("steel", (0.50, 0.50, 0.505), rough=0.30, metal=1.0), n=8).ob(f"flagpole{i}")
            f = put(f"flag{i}", Q.shared(f"prom_flag{i % 3}", lambda n, i=i: Kit().grid([[(1.7 * u, 0.10 * u * math.sin(u * 9 + i), 6.3 - 0.95 * v) for v in np.linspace(0, 1, 5)] for u in np.linspace(0, 1, 20)], fabric(f"bunting{i % 3}", ((0.50, 0.06, 0.04), (0.62, 0.58, 0.48), (0.05, 0.19, 0.24))[i % 3], 300)).mesh(n)))
            S.move(f, lambda g, x=x, i=i: Matrix.Translation((x, 1.55, 0)) @ Matrix.Rotation(0.16 * math.sin(g / 30 * 13 + i), 4, "Z") @ Matrix.Rotation(0.05 * math.sin(g / 30 * 17 + i), 4, "Y"))
    if storm:
        rain(S, n=1100, wind=7.0)
    if crowd and not promenade:                                                     # cổng hơi, phao, lều, khán giả sau dây
        k = Kit()
        for s in (-1, 1):
            k.tube([(s * 4.2 + 9, -5, 0), (s * 4.2 + 9, -5, 4.6)], 0.55, col("arch", (0.60, 0.22, 0.03), rough=0.45), n=18)
        k.tube([(4.8, -5, 4.6), (13.2, -5, 4.6)], 0.62, col("arch", (0.60, 0.22, 0.03)), n=18)
        for x in (-15, -20.5):
            k.box((4.4, 4.4, 0.06), (x, -3, 2.5), col("tent_white", (0.66, 0.65, 0.62), rough=0.7)).lathe([(3.1, 2.5), (0.05, 3.9)], col("tent_white", (0.66, 0.65, 0.62)), (x, -3, 0), n=4, mx=None)
            for a in (-2.1, 2.1):
                for b in (-2.1, 2.1):
                    k.tube([(x + a, -3 + b, -0.1), (x + a, -3 + b, 2.5)], 0.03, col("steel", (0.50, 0.50, 0.505)), n=8)
        for i in range(4):
            k.lathe([(0, 0), (0.7, 0.1), (0.85, 0.6), (0.5, 1.3), (0, 1.5)], col("buoy", (0.75, 0.25, 0.02), rough=0.4), (-24 + 16 * i, 34 + 9 * (i % 2), top - 0.5), n=20)
        k.ob("race_kit")
        rnd = R.rng(8)
        onlookers(S, "supporters", [(-9 + 0.62 * i * (1 if i < 14 else -1) - (0 if i < 14 else -8.4), -8.2 - 0.6 * (i % 2) + rnd.uniform(-0.1, 0.1), 0.45, math.pi) for i in range(28)] + [(-12 - 0.55 * (i % 9), 0.4 + 0.7 * (i // 9), 0.0, -0.9 + rnd.uniform(-0.3, 0.3)) for i in range(18)], coats=True)
    if not storm:
        sunlight(sun, 4.4 if time == "day" else 3.4, (1.0, 0.94, 0.84) if time == "day" else (1.0, 0.62, 0.36), 0.7)
    soft((2.2, -4.4, 2.4), (0, 0, 1.1), 70, (1.0, 0.90, 0.80), 2.6)
    _lit((-2.4, 3.6, 2.8), (0, 0, 1.1), 65, (0.72, 0.86, 1.0), 1.6)
    haze(S, 30, 700 if not storm else 170)
    return NS(shore=shore, sea=layers)


def _sand(n):
    """Cát: khô sáng ở trên, ướt tối và bóng dần về phía nước (theo thuộc tính toạ độ y)."""
    m, nt, p = R._nodes(n)
    from places_kit import _m, _mix  # noqa: PLC0415
    v = R._coords(nt)
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(v, sep.inputs[0])
    wet = _m(nt, "MULTIPLY_ADD", _m(nt, "ADD", sep.outputs["Y"], _m(nt, "MULTIPLY", R._noise(nt, v, 0.5, 4, 0.6), 2.2)), 0.42, -1.25, clamp=True)
    dry = R._ramp(nt, R._noise(nt, v, 5, 8, 0.7), [(0.3, (0.36, 0.265, 0.160)), (0.7, (0.60, 0.480, 0.325))])
    nt.links.new(_mix(nt, wet, dry, (0.155, 0.110, 0.070)), p.inputs["Base Color"])
    nt.links.new(_m(nt, "MULTIPLY_ADD", wet, -0.80, 0.95), p.inputs["Roughness"])
    R._bump(nt, p, R._noise(nt, v, 9, 8, 0.7), 0.6, 0.03)
    return m


def _sea(n):
    m, nt, p = R._nodes(n)
    from places_kit import _mix  # noqa: PLC0415
    v = R._coords(nt)
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geo.outputs["Normal"], sep.inputs[0])
    froth = R._ramp(nt, R._noise(nt, R._coords(nt, (0.5, 1.6, 1)), 1.3, 9, 0.72), [(0.56, (0, 0, 0)), (0.66, (0.85, 0.85, 0.85))])
    steep = R._ramp(nt, sep.outputs["Z"], [(0.86, (1, 1, 1)), (0.985, (0.10, 0.10, 0.10))])
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    nt.links.new(froth, mul.inputs[0])
    nt.links.new(steep, mul.inputs[1])
    nt.links.new(_mix(nt, mul.outputs[0], (0.018, 0.070, 0.082), (0.78, 0.81, 0.82)), p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = 0.12
    R._bump(nt, p, R._noise(nt, v, 1.8, 7, 0.65), 0.5, 0.10)
    return m


def sports_hall(S, kind="hall", people=True, time="day"):
    """Nhà thi đấu / phòng thử lớn 26 × 34 m cao 9 m, cửa sổ dài sát mái, thang tường, thảm cuộn. Gốc giữa sàn.

    kind = "hall" (trường đại học: sàn gỗ/cao su, xe đẩy laptop, sinh viên mặc áo hoodie, màn đồ thị) | "contest" (thêm khán đài hai bên và thảm cao su dài dọc x cho kéo co) | "warehouse" (xưởng bê tông, dàn phun nước trần, làn chạy kẻ vạch dọc y; mở nước: .sprinkle = rain đang rơi trong làn)."""
    ware = kind == "warehouse"
    begin(S, far=200.0, exposure=0.12)
    S.sky((0.62, 0.72, 0.86), 1.0)
    x0, x1, y0, y1, h = -13.0, 13.0, -12.0, 22.0, 9.0
    k, st, frame = Kit(), col("beam_steel", (0.16, 0.17, 0.18) if not ware else (0.24, 0.10, 0.04), rough=0.5, metal=0.4), col("frame_black", (0.022, 0.023, 0.025), rough=0.4)
    floor = planks("court", (0.42, 0.28, 0.15), (0.60, 0.43, 0.26), 0.07, 2.2, 0.26, 0.5, "Y") if not ware else grain("shop_conc", (0.20, 0.20, 0.195), (0.36, 0.355, 0.34), scale=1.4, bump=0.08, dist=0.003, rough=0.35, coat=0.2)
    wall_ = tiles("hall_block", (0.56, 0.55, 0.52), (0.36, 0.355, 0.34), (0.40, 0.20), 0.8, 0.5, turn=(math.pi / 2, 0, 0)) if not ware else grain("cladding_in", (0.30, 0.31, 0.32), (0.42, 0.43, 0.44), scale=1.2, axis=(7, 7, 0.15), bump=0.6, dist=0.02, rough=0.6)
    k.box((x1 - x0, y1 - y0, 0.1), (0, (y0 + y1) / 2, -0.05), floor)
    for y in (y0, y1):
        k.box((x1 - x0, 0.2, h - 2.2), (0, y, (h - 2.2) / 2), wall_).box((x1 - x0, 0.06, 2.2), (0, y, h - 1.1), col("hall_glow", (0.80, 0.90, 1.0), glow=1.5))
    side = tiles("hall_block_s", (0.56, 0.55, 0.52), (0.36, 0.355, 0.34), (0.40, 0.20), 0.8, 0.5, turn=(math.pi / 2, 0, math.pi / 2)) if not ware else wall_
    for x in (x0, x1):
        k.box((0.2, y1 - y0, h - 2.2), (x, (y0 + y1) / 2, (h - 2.2) / 2), side).box((0.06, y1 - y0, 2.2), (x, (y0 + y1) / 2, h - 1.1), col("hall_glow", (0.80, 0.90, 1.0), glow=1.5))
        for i in range(12):
            k.box((0.10, 0.07, 2.2), (x, y0 + 1.5 + 2.8 * i, h - 1.1), frame)
    k.box((x1 - x0, y1 - y0, 0.1), (0, (y0 + y1) / 2, h + 1.05), col("hall_roof", (0.36, 0.37, 0.38), rough=0.8))
    for i in range(7):                                                             # vì kèo thép, đèn LED tròn
        y = y0 + 2.5 + 4.9 * i
        k.box((x1 - x0, 0.16, 0.10), (0, y, h + 0.85), st).box((x1 - x0, 0.12, 0.08), (0, y, h - 0.05), st)
        for j in range(20):
            x = x0 + 0.65 + 1.3 * j
            k.tube([(x - 0.65, y, h - 0.05), (x, y, h + 0.85), (x + 0.65, y, h - 0.05)], 0.028, st, n=5)
        for x in (-8, 0, 8):
            k.lathe([(0.24, 0.0), (0.26, 0.10), (0.10, 0.20), (0, 0.20)], frame, (x, y, h - 0.42), n=28).lathe([(0.225, 0.004), (0, 0.004)], col("high_bay", (1.0, 0.96, 0.88), glow=16), (x, y, h - 0.42), n=28)
    if not ware:                                                                   # vạch sân, thang tường, ghế dài, bóng rổ, thảm cuộn
        for c, w, d, x, y in (((0.60, 0.60, 0.57), 0.06, 26, -7.2, 4), ((0.60, 0.60, 0.57), 0.06, 26, 7.2, 4), ((0.04, 0.16, 0.32), 0.06, 26, -4.4, 4), ((0.04, 0.16, 0.32), 0.06, 26, 4.4, 4), ((0.60, 0.60, 0.57), 14.4, 0.06, 0, 4, ), ((0.60, 0.60, 0.57), 14.4, 0.06, 0, 17)):
            k.box((w, d, 0.001), (x, y, 0.0012), col(f"court{c[0]:.2f}", c, rough=0.3, coat=0.4))
        bar = grain("bar_wood", (0.40, 0.25, 0.13), (0.60, 0.42, 0.24), scale=8, rough=0.45)
        for i in range(6):
            x = -11 + 1.05 * i
            for z_ in np.linspace(0.25, 2.7, 13):
                k.tube([(x, y1 - 0.25, z_), (x + 0.95, y1 - 0.25, z_)], 0.019, bar, n=8)
            for q in (0, 0.95):
                k.box((0.05, 0.16, 2.8), (x + q, y1 - 0.2, 1.4), bar, 0.006)
        k.box((1.8, 0.05, 1.05), (4.5, y1 - 1.2, 3.55), Q.clear_glass("backboard", (0.93, 0.95, 0.95)), 0.01).tube([(4.5, y1 - 0.1, 3.5), (4.5, y1 - 1.2, 3.4)], 0.05, frame).tube([(4.5 + 0.225 * math.cos(a), y1 - 1.5 + 0.225 * math.sin(a), 3.05) for a in np.linspace(0, math.tau, 25)], 0.010, col("hoop", (0.60, 0.16, 0.02), rough=0.4), n=8)
        for i in range(4):
            k.lathe([(0, -0.9), (0.24, -0.9), (0.24, 0.9), (0, 0.9)], col(f"mat_roll{i % 2}", ((0.04, 0.14, 0.30), (0.32, 0.05, 0.04))[i % 2], rough=0.6), (9.4 + 0.5 * (i % 3), y1 - 1.3, 0.25 + 0.44 * (i // 3)), "X", 28)
        for y in (6.5, 9.2):
            k.box((0.34, 2.3, 0.045), (x1 - 0.9, y, 0.44), bar, 0.01).box((0.30, 0.06, 0.42), (x1 - 0.9, y - 0.9, 0.21), frame).box((0.30, 0.06, 0.42), (x1 - 0.9, y + 0.9, 0.21), frame)
    if kind == "hall":                                                             # bàn máy, màn đồ thị di động, hộp nhôm
        _graph(k, Matrix.Translation((-3.1, 6.6, 1.55)) @ Matrix.Rotation(0.35, 4, "Z"), 1.55, 0.88, 5)
        k.box((0.06, 0.06, 1.2), (-3.1, 6.66, 0.6), frame).box((1.0, 0.6, 0.04), (-3.1, 6.7, 0.06), frame, 0.01)
        k.box((1.8, 0.8, 0.04), (3.6, 6.2, 0.75), bar, 0.006)
        for sx in (-0.8, 0.8):
            k.box((0.04, 0.7, 0.74), (3.6 + sx, 6.2, 0.37), frame)
        for i, x in enumerate((3.15, 4.0)):
            _graph(k, Matrix.Translation((x, 6.3, 1.03)) @ Matrix.Rotation(-0.2 * i, 4, "Z"), 0.52, 0.32, 30 + i, i)
            k.box((0.05, 0.03, 0.12), (x, 6.33, 0.82), frame)
        alu = col("case_alu", (0.48, 0.49, 0.50), rough=0.35, metal=0.9)
        for x, y, w, z_ in ((5.6, 5.6, 1.1, 0), (5.7, 5.7, 0.7, 0.42), (-5.4, 7.4, 1.2, 0)):
            k.box((w, 0.55, 0.40), (x, y, z_ + 0.21), alu, 0.02).box((w + 0.012, 0.562, 0.02), (x, y, z_ + 0.27), frame)
    if kind == "contest":
        k.box((22, 1.15, 0.012), (0, 0, 0.006), grain("pull_mat", (0.016, 0.018, 0.020), (0.05, 0.055, 0.06), scale=60, bump=0.4, dist=0.001, rough=0.75), 0.003)
        for x in (-2, 0, 2):
            k.box((0.05, 1.15, 0.002), (x, 0, 0.0132), col("mat_line", (0.68, 0.66, 0.60), rough=0.6))
    if ware:                                                                       # ống phun nước, làn kẻ vạch, kệ hàng, cửa cuốn
        red = col("sprinkler_red", (0.42, 0.035, 0.02), rough=0.4)
        for x in (-1.8, 0, 1.8):
            k.tube([(x, y0, 5.4), (x, y1, 5.4)], 0.04, red, n=10)
            for i in range(17):
                k.tube([(x, y0 + 1 + 2 * i, 5.4), (x, y0 + 1 + 2 * i, 5.22)], 0.014, red, n=8).lathe([(0.03, 0), (0.035, 0.008), (0, 0.012)], col("steel", (0.50, 0.50, 0.505), rough=0.30, metal=1.0), (x, y0 + 1 + 2 * i, 5.20), n=16)
        for s in (-1, 1):
            k.box((0.08, 26, 0.002), (s * 1.1, 5, 0.0015), col("lane_yellow", (0.68, 0.46, 0.03), rough=0.5))
        for i in range(5):
            y = -6 + 5.2 * i
            for z_ in (0.12, 1.7, 3.3):
                k.box((1.1, 4.6, 0.10), (-11.6, y, z_), col("rack_orange", (0.55, 0.18, 0.02), rough=0.45), 0.01)
                for j in range(3):
                    k.box((0.95, 1.15, 0.85 + 0.25 * ((i + j) % 2)), (-11.6, y - 1.5 + 1.5 * j, z_ + 0.52), col(f"carton{(i + j) % 2}", ((0.38, 0.25, 0.14), (0.46, 0.33, 0.20))[(i + j) % 2], rough=0.85), 0.012)
            for q in (-2.3, 2.3):
                k.box((0.09, 0.09, 4.6), (-11.05, y + q, 2.3), col("rack_blue", (0.03, 0.10, 0.28), rough=0.45))
        k.box((5, 0.1, 4.8), (5.5, y1 - 0.15, 2.4), grain("roller", (0.32, 0.33, 0.34), (0.44, 0.45, 0.46), scale=1, axis=(0.1, 0.1, 13), bump=0.8, dist=0.03, rough=0.45, metal=0.5))
    k.ob("hall")
    if kind == "contest":
        for n, c in (("back", lambda u: ((-11 + 22 * u, 7.2), (0, 1))), ("front", lambda u: ((11 - 22 * u, -7.4), (0, -1)))):
            stands(f"seats_{n}", c, rows=5, S=S, fill=0.85, seat=(0.05, 0.12, 0.26), seed=ord(n[0]), base=0.5)
    if kind == "hall":
        lap = Q.laptop("hall_laptop")
        lap.root.location, lap.root.rotation_mode, lap.root.rotation_euler = (3.55, 5.95, 0.77), "XYZ", (0, 0, 0.1)
    if people and kind != "contest":
        for i, (x, y, a) in enumerate(((2.6, 5.2, 15), (-2.0, 5.6, -20), (4.6, 5.3, 40), (-3.9, 5.2, -45)) if not ware else ((-3.4, 6.0, -20), (-4.2, 5.2, -35))):
            Q.bystander(S, lambda _g, x=x, y=y, a=a: (x, y, a, 0), "stand", shirt=((0.12, 0.13, 0.15), (0.40, 0.09, 0.05), (0.46, 0.44, 0.38), (0.05, 0.20, 0.24))[i], pants=(0.05, 0.06, 0.09), seed=i, name=f"student{i}")
    drops = None
    if ware:
        drops = rain(S, box=(4.2, 14, 5.2), center=(0, 2.0, 2.6), n=900, wind=0.0)
    for y in (-6, 3, 12):
        _lit((0, y, h - 0.3), (0, y, 0), 620, (1.0, 0.96, 0.89), 14, 3.0)
    _lit((x0 + 0.3, 3, h - 1.1), (2, 3, 0), 700, (0.80, 0.90, 1.0), 2.0, 26)
    soft((2.4, -4.6, 2.6), (0, 0, 1.1), 95, (1.0, 0.90, 0.80), 2.4)
    _lit((-2.6, 4.2, 3.0), (0, 0, 1.2), 70, (0.78, 0.88, 1.0), 1.4)
    dust(S, (9, 9, 4), 80, (0.015, 0.01, 0.01), (0, 1, 1.8), 0.0018, (1.0, 0.95, 0.86), 0.8)
    haze(S, 18, 260)
    return NS(rain=drops, size=(x0, x1, y0, y1, h))


def drop_tower(S, depth=132.0, people=True):
    """Tháp rơi không trọng lượng: giếng thép trắng tròn đường kính 8.7 m, vòng đèn cách nhau 6 m chạy sâu hút, sàn thao tác có lan can ở z = 0, thùng hứng hạt xốp trắng ở đáy.

    Gốc: tâm giếng, ngang mặt sàn. .car = Empty mang khoang thử bạc (đáy khoang ở gốc Empty, cao 2.4 m): S.move(place.car, fn) để thả rơi; .box = tâm hộp thí nghiệm có cửa kính trong khoang (toạ độ địa phương); .bin = z miệng thùng hứng."""
    begin(S, far=400.0, exposure=0.10)
    S.sky((0.05, 0.055, 0.06), 1.0)
    r, st, white = 4.35, col("steel", (0.50, 0.50, 0.505), rough=0.30, metal=1.0), grain("shaft_white", (0.46, 0.48, 0.49), (0.60, 0.62, 0.63), scale=1.2, axis=(1, 1, 0.4), bump=0.06, dist=0.004, rough=0.38, coat=0.2)
    k, led, dark = Kit(), col("ring_white", (0.90, 0.96, 1.0), glow=9.0), col("steel_dark", (0.045, 0.048, 0.052), rough=0.45, metal=0.7)
    zs = np.arange(-depth, 9.01, 3.0)
    k.grid([[(r * math.cos(a), r * math.sin(a), z) for a in np.linspace(0, math.tau, 72, endpoint=False)] for z in zs], white, wrap=True)
    n = int(depth // 6)
    for i in range(-1, n):                                                         # vành gân, vòng đèn, hàng bu lông
        z = -6.0 * i - 3
        k.lathe([(r, z - 0.10), (r - 0.10, z - 0.10), (r - 0.10, z + 0.10), (r, z + 0.10)], st, n=72).lathe([(r - 0.02, z + 0.16), (r - 0.05, z + 0.16), (r - 0.05, z + 0.24), (r - 0.02, z + 0.24)], led, n=72)
        if i < 5:
            for j in range(36):
                a = j * math.tau / 36
                k.ball(((r - 0.105) * math.cos(a), (r - 0.105) * math.sin(a), z), 0.022, dark, 7)
    for a in (0.4, 2.5, 4.4):                                                      # máng cáp, thang
        x, y = (r - 0.07) * math.cos(a), (r - 0.07) * math.sin(a)
        k.tube([(x, y, -depth), (x, y, 9)], 0.05, dark, n=6)
    grate = tiles("deck_grate", (0.16, 0.165, 0.17), (0.02, 0.02, 0.02), (0.05, 0.03), 0.5, 0.5)
    k.grid([[(q * math.cos(a), q * math.sin(a), 0.0) for q in (2.05, r)] for a in np.linspace(0, math.tau, 60)], grate).lathe([(2.05, 0.02), (2.0, 0.02), (2.0, -0.18), (2.05, -0.18)], col("hazard", (0.72, 0.42, 0.02), rough=0.5), n=60)
    for z in (0.55, 1.08):
        k.tube([(2.12 * math.cos(a), 2.12 * math.sin(a), z) for a in np.linspace(-1.2, 4.35, 60)], 0.018, col("hazard", (0.72, 0.42, 0.02)), n=8)
    for i in range(12):
        a = -1.2 + i * 5.55 / 11
        k.tube([(2.12 * math.cos(a), 2.12 * math.sin(a), 0), (2.12 * math.cos(a), 2.12 * math.sin(a), 1.08)], 0.018, col("hazard", (0.72, 0.42, 0.02)), n=8)
    for i in range(3):                                                             # tủ điều khiển trên sàn, cẩu
        a = 0.9 + 0.55 * i
        t = Matrix.Translation((3.85 * math.cos(a), 3.85 * math.sin(a), 0)) @ Matrix.Rotation(a - math.pi / 2, 4, "Z")
        k.box((0.85, 0.45, 1.75), (0, 0.05, 0.88), col("rack_lab", (0.15, 0.155, 0.165), rough=0.4, metal=0.4), 0.015, mx=t)
        _graph(k, t @ Matrix.Translation((0, -0.20, 1.30)), 0.62, 0.38, 50 + i, i)
        for q in range(6):
            k.lathe([(0.016, -0.004), (0.014, -0.018), (0, -0.018)], col(f"rack_led{q % 3}", ((0.1, 1.0, 0.4), (0.15, 0.5, 1.0), (1.0, 0.4, 0.05))[q % 3], glow=5.0), (-0.28 + 0.11 * q, -0.18, 0.92), "Y", 14, t)
    k.box((0.35, 2 * r, 0.45), (0, 0, 6.6), col("crane_yellow", (0.66, 0.40, 0.02), rough=0.45), 0.03).box((0.9, 0.8, 0.6), (0, 0, 6.2), dark, 0.05)
    bz = -depth + 7.0                                                              # thùng hứng: vành thép và hạt xốp
    k.lathe([(3.3, bz - 7), (3.3, bz), (3.42, bz), (3.42, bz - 7)], st, n=60)
    k.ob("tower")
    xs = np.linspace(-3.3, 3.3, 90)
    X, Y = np.meshgrid(xs, xs)
    inside = np.hypot(X, Y) < 3.3
    field("beads", xs, xs, bz - 0.55 + 0.35 * fbm(X * 0.8, Y * 0.8, 3, 4), grain("beads", (0.60, 0.61, 0.62), (0.82, 0.83, 0.83), scale=120, bump=1.0, dist=0.02, rough=0.7), lambda x, y: np.hypot(x, y) < 3.32) if inside.any() else None
    car = Q.empty("drop_car")
    k, silver = Kit(), col("car_silver", (0.60, 0.605, 0.61), rough=0.28, metal=1.0)
    k.lathe([(0, 0.0), (0.22, 0.04), (0.55, 0.42), (0.62, 0.62)], silver, n=48)
    for z in (0.62, 1.42, 2.22):
        k.lathe([(0.62, z), (0.64, z), (0.64, z + 0.06), (0, z + 0.06), (0, z)], silver, n=48)
    for i in range(6):
        a = i * math.tau / 6 + 0.52
        k.tube([(0.58 * math.cos(a), 0.58 * math.sin(a), 0.62), (0.58 * math.cos(a), 0.58 * math.sin(a), 2.25)], 0.022, silver, n=10)
        b = a + math.tau / 6
        if i != 4:
            k.tube([(0.58 * math.cos(a), 0.58 * math.sin(a), 0.70), (0.58 * math.cos(b), 0.58 * math.sin(b), 1.40)], 0.010, silver, n=6)
    k.tube([(0, 0, 2.28), (0, 0, 2.62)], 0.035, silver).lathe([(0.10, 2.60), (0.10, 2.68), (0, 2.70)], dark, n=20)
    c = Vector((0, 0, 1.82))                                                       # hộp thí nghiệm: khung nhôm, cửa kính trước (−y), đèn trong
    for sx in (-1, 1):
        for sz in (-1, 1):
            k.box((0.02, 0.50, 0.02), (sx * 0.27, 0, c.z + sz * 0.27), dark).box((0.02, 0.02, 0.56), (sx * 0.27, sz * 0.24, c.z), dark)
        k.box((0.54, 0.02, 0.02), (0, -0.24, c.z + sx * 0.27), dark)
    k.box((0.54, 0.01, 0.54), (0, 0.245, c.z), col("box_back", (0.05, 0.10, 0.14), rough=0.6)).box((0.54, 0.48, 0.01), (0, 0, c.z - 0.27), dark).box((0.40, 0.03, 0.012), (0, -0.10, c.z + 0.262), led).box((0.09, 0.12, 0.07), (0.18, 0.12, c.z - 0.22), dark, 0.01)
    k.add([(-0.26, -0.245, c.z - 0.26), (0.26, -0.245, c.z - 0.26), (0.26, -0.245, c.z + 0.26), (-0.26, -0.245, c.z + 0.26)], [(0, 1, 2, 3)], Q.clear_glass("box_glass", (0.96, 0.97, 0.97)), False)
    k.box((0.42, 0.40, 0.34), (0.10, 0.05, 0.98), dark, 0.02).box((0.24, 0.26, 0.22), (-0.24, 0.0, 0.86), col("batt", (0.05, 0.18, 0.32), rough=0.5), 0.015).box((0.7, 0.012, 0.05), (0, -0.60, 0.80), col("car_stripe", (0.62, 0.22, 0.02), rough=0.4))
    k.ob("drop_vehicle", car)
    li = R.area((0, -0.05, c.z + 0.25), (0, 0, c.z), 5, (0.92, 0.97, 1.0), 0.35)
    li.visible_camera, li.parent = False, car
    if people:
        for i, a in enumerate((1.75, 2.35, 0.35)):
            x, y = 2.75 * math.cos(a), 2.75 * math.sin(a)
            q = Q.bystander(S, lambda _g, x=x, y=y, a=a: (x, y, math.degrees(a) - 90, 0), "stand", shirt=((0.60, 0.60, 0.57), (0.06, 0.16, 0.28), (0.58, 0.28, 0.03))[i], pants=(0.05, 0.06, 0.09), seed=i, name=f"engineer{i}")
            Kit().lathe([(0.135, 1.665), (0.128, 1.70), (0.105, 1.79), (0.05, 1.835), (0, 1.84)], col("hardhat", (0.70, 0.68, 0.62), rough=0.3, coat=0.4), n=28).ob(f"hardhat{i}", q.root)
    for i in range(0, 5):
        _lit((0, 0, -6.0 * i - 2.4), (0, 0, -6.0 * i - 9), 170, (0.90, 0.96, 1.0), 6.0)
    _lit((0, 0, 8.4), (0, 0, 0), 520, (1.0, 0.95, 0.87), 5.0)
    soft((1.6, -3.2, 2.6), (0, 0, 1.4), 55, (1.0, 0.90, 0.80), 1.4)
    _lit((0, 0, bz + 9), (0, 0, bz), 500, (0.92, 0.97, 1.0), 4.0)
    haze(S, 30, 170)
    return NS(car=car, box=c, bin=bz, radius=r)


def crystal_palace(S, hoist=True, crowd_=True):
    """Cung kính 1854: nhà sắt và kính khổng lồ, nắng xuyên nghìn ô kính, ban công hai tầng, cờ, đám đông mũ chóp và mũ bonnet; bục nâng gỗ giữa hai trụ có răng khoá.

    Gốc: chỗ đứng của nhân vật trong đám đông; bục ở (0, 7.5). .platform = Empty mặt sàn bục (S.move để rơi; đang ở z = 5.2), .rope = điểm treo dây, .teeth = bước răng."""
    begin(S, far=600.0, exposure=0.12)
    sun = (-40, 42)
    dome(S, sun=sun, nishita=0.11, air=(0.80, 0.80, 0.78), sunny=(1.8, 1.6, 1.25), clouds=0.4, lit=(1.4, 1.25, 1.05))
    iron, pale, glassy = col("cast_green", (0.30, 0.37, 0.34), rough=0.5), col("cast_cream", (0.56, 0.53, 0.45), rough=0.55), Q.clear_glass("hall_glass", (0.90, 0.95, 0.93))
    k = Kit()
    k.box((60, 120, 0.1), (0, 25, -0.05), planks("hall_boards", (0.20, 0.125, 0.07), (0.36, 0.24, 0.145), 0.18, 3.0, 0.6, 0.0, "Y"))
    W, H = 11.0, 9.0                                                                # nửa gian giữa, chân vòm
    for i in range(16):
        y = -26 + 6.4 * i
        arch = [(W * math.sin(a), y, H + 7.5 * math.cos(a)) for a in np.linspace(-math.pi / 2, math.pi / 2, 25)]
        k.tube(arch, 0.11, iron, n=6)
        k.tube([(q[0] * 0.93, q[1], H + (q[2] - H) * 0.92) for q in arch], 0.06, iron, n=5)
        for q in range(1, 24, 1):
            k.tube([arch[q], (arch[q][0] * 0.93, y, H + (arch[q][2] - H) * 0.92)], 0.025, iron, n=4)
        for s in (-1, 1):
            for x in (W, W + 7):
                k.lathe([(0, 0), (0.30, 0), (0.30, 0.25), (0.17, 0.40), (0.14, 0.6), (0.12, H - 0.7), (0.20, H - 0.35), (0.28, H)], pale, (s * x, y, 0), n=16)
            for z in (4.3, 8.8):                                                   # dầm ban công, lan can hoa sắt
                k.box((7, 0.18, 0.30), (s * (W + 3.5), y, z), iron)
    for s in (-1, 1):
        for z in (4.5, 9.0):
            k.box((7.2, 104, 0.12), (s * (W + 3.6), 22, z), col("gallery_boards", (0.20, 0.13, 0.075), rough=0.8)).box((0.08, 104, 0.07), (s * W, 22, z + 1.05), pale).box((0.14, 104, 0.34), (s * W, 22, z - 0.05), pale)
            for i in range(200):
                k.box((0.025, 0.025, 1.0), (s * W, -29 + 0.52 * i, z + 0.52), pale)
    for a in np.linspace(-math.pi / 2, math.pi / 2, 25)[:-1]:   # đố kính dọc
        x, z = W * math.sin(a), H + 7.5 * math.cos(a)
        k.box((0.04, 104, 0.05), (x, 22, z), iron)
    k.grid([[(W * 1.004 * math.sin(a), y, H + 7.53 * math.cos(a)) for a in np.linspace(-math.pi / 2, math.pi / 2, 25)] for y in (-30, 74)], glassy)
    for i in range(80):
        y = -29.5 + 1.28 * i
        k.tube([(W * 1.002 * math.sin(a), y, H + 7.52 * math.cos(a)) for a in np.linspace(-math.pi / 2, math.pi / 2, 25)], 0.018, iron, n=3)
    for s in (-1, 1):                                                              # vách kính ngoài
        k.add([(s * (W + 7.2), -30, 0), (s * (W + 7.2), 74, 0), (s * (W + 7.2), 74, 12), (s * (W + 7.2), -30, 12)], [(0, 1, 2, 3)], col("outer_glass", (0.80, 0.86, 0.88), glow=1.1), False)
        for i in range(82):
            k.box((0.06, 0.05, 12), (s * (W + 7.1), -30 + 1.28 * i, 6), iron)
        for z in np.arange(1.5, 12, 1.5):
            k.box((0.06, 104, 0.05), (s * (W + 7.1), 22, z), iron)
    k.lathe([(17, 0), (0, 0)], col("end_glass", (0.84, 0.88, 0.88), glow=1.3), mx=Matrix.Translation((0, 74, 7)) @ Matrix.Rotation(math.pi / 2, 4, "X"), n=48)
    for i in range(13):
        k.box((0.12, 0.12, 20), (-12 + 2 * i, 73.6, 8), iron)
    k.ob("palace")
    k = Kit()                                                                      # cờ vải treo, gian trưng bày, thùng hàng
    for i in range(10):
        for s in (-1, 1):
            c = ((0.45, 0.05, 0.035), (0.60, 0.55, 0.42), (0.05, 0.10, 0.24))[(i + (s > 0)) % 3]
            k.grid([[(s * (W - 0.25 - 0.05 * math.sin(u * 7)), -20 + 6.4 * i + 1.1 * (u - 0.5), 8.6 - 2.6 * v) for v in np.linspace(0, 1, 6)] for u in np.linspace(0, 1, 10)], fabric(f"drape{(i + (s > 0)) % 3}", c, 300))
    k.ob("drapes")
    plat = None
    if hoist:
        k, wood, blk = Kit(), grain("timber", (0.17, 0.10, 0.052), (0.36, 0.235, 0.135), scale=4, axis=(8, 8, 0.5), bump=0.4, dist=0.004, rough=0.75), grain("wrought", (0.018, 0.018, 0.019), (0.055, 0.053, 0.050), scale=26, bump=0.5, dist=0.0015, rough=0.6, metal=0.9)
        y = 7.5
        for s in (-1, 1):
            k.box((0.26, 0.26, 10.6), (s * 1.62, y, 5.3), wood, 0.015).box((0.05, 0.10, 10.0), (s * 1.465, y, 5.1), blk)
            for i in range(66):                                                    # răng khoá vát
                k.add([(s * 1.44, y - 0.05, 0.2 + 0.15 * i), (s * 1.36, y - 0.05, 0.30 + 0.15 * i), (s * 1.44, y - 0.05, 0.32 + 0.15 * i), (s * 1.44, y + 0.05, 0.2 + 0.15 * i), (s * 1.36, y + 0.05, 0.30 + 0.15 * i), (s * 1.44, y + 0.05, 0.32 + 0.15 * i)], [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2)], blk, False)
            for d in (-1, 1):
                k.tube([(s * 1.62, y, 3.2), (s * 1.62, y + d * 2.2, 0)], 0.09, wood, n=4)
        k.box((3.9, 0.34, 0.34), (0, y, 10.7), wood, 0.02).lathe([(0, -0.05), (0.26, -0.05), (0.30, -0.06), (0.27, 0), (0.30, 0.06), (0.26, 0.05), (0, 0.05)], blk, (0, y, 10.35), "Y", 32)
        k.ob("hoist_frame")
        plat = Q.empty("platform", (0, y, 5.2))
        k = Kit()
        for i in range(12):
            k.box((0.215, 1.9, 0.05), (-1.21 + 0.22 * i, 0, 0), wood, 0.005)
        for e in (-0.8, 0.8):
            k.box((2.66, 0.14, 0.14), (0, e, -0.10), wood, 0.01)
        for s in (-1, 1):
            k.box((0.13, 0.13, 2.4), (s * 1.27, 0, 1.2), wood, 0.01)
        k.box((2.66, 0.16, 0.16), (0, 0, 2.42), wood, 0.01).tube([(-1.30, 0, 2.52), (-0.6, 0, 2.62), (0, 0, 2.70), (0.6, 0, 2.62), (1.30, 0, 2.52)], 0.028, blk, n=8)
        for x, y_, w, z in ((-0.85, 0.5, 0.62, 0), (-0.78, 0.52, 0.45, 0.62), (0.90, 0.55, 0.55, 0)):
            k.box((w, w * 0.9, w), (x, y_, z + w / 2 + 0.025), wood, 0.01)
        k.lathe([(0, 0), (0.22, 0), (0.28, 0.35), (0.22, 0.72), (0, 0.72)], wood, (0.95, -0.35, 0.025), n=24)
        k.ob("platform_deck", plat)
    if crowd_:
        rnd, rows = R.rng(54), [[] for _ in range(6)]
        for i in range(330):
            x, y = rnd.uniform(-9.5, 9.5), rnd.uniform(-9, 24)
            if math.hypot(x, y) > 1.3 and not (abs(x) < 2.6 and 5.0 < y < 10) and not (abs(x) < 1.6 and y < 0):
                rows[i % 6].append((x, y, 0, math.atan2(x, 7.5 - y) + math.pi + rnd.uniform(-0.2, 0.2), rnd.uniform(0.93, 1.05)))
        for s in (-1, 1):
            for i in range(60):
                rows[(i * 5 + (s > 0)) % 6].append((s * (W + 0.6), -14 + 0.72 * i, 4.56, s * math.pi / 2, rnd.uniform(0.93, 1.05)))
        for i, r in enumerate(rows):
            c = put(f"victorian{i}", Q.shared(f"victorian{i}", lambda n, i=i: _victorian(n, i)))
            S.move(c, lambda g, i=i: Matrix.Rotation(0.018 * math.sin(g / 30 * (1.0 + 0.13 * i) + i * 2), 4, "Y"))
            scatter(f"gentry{i}", c, r)
    sunlight(sun, 4.6, (1.0, 0.90, 0.72), 0.6)
    soft((2.2, -4.0, 2.8), (0, 0, 1.3), 80, (1.0, 0.90, 0.78), 2.2)
    dust(S, (12, 14, 8), 220, (0.02, 0.01, 0.01), (0, 5, 4), 0.0032, (1.0, 0.88, 0.66), 1.4)
    haze(S, 16, 130)
    return NS(platform=plat, rope=Vector((0, 7.5, 7.9)), top=Vector((0, 7.5, 10.1)), teeth=0.15)


def _victorian(n, i):
    """Người thời 1854 nhìn xa: đàn ông áo choàng, mũ chóp; phụ nữ váy phồng, mũ bonnet."""
    k, lady = Kit(), i % 2 == 1
    c = ((0.035, 0.033, 0.035), (0.30, 0.07, 0.055), (0.10, 0.075, 0.05), (0.07, 0.15, 0.17), (0.055, 0.06, 0.075), (0.36, 0.29, 0.17))[i]
    a, sk = fabric(f"vict{i}", c, 400), col(f"look_face{i % 3}", ((0.48, 0.27, 0.18), (0.22, 0.11, 0.065), (0.56, 0.35, 0.25))[i % 3], rough=0.6)
    if lady:
        k.lathe([(0.02, 0.0), (0.56, 0.0), (0.55, 0.06), (0.46, 0.45), (0.28, 0.85), (0.135, 1.03), (0.13, 1.08), (0.17, 1.28), (0.12, 1.38), (0.05, 1.42)], a, n=28).ball((0, -0.01, 1.53), 0.10, sk, 14, (0.78, 0.92, 1.15)).ball((0, 0.035, 1.56), 0.125, fabric("bonnet", (0.55, 0.50, 0.40), 400), 16, (0.95, 1.0, 1.05))
    else:
        k.grid([[(w * Q._sq(math.cos(q), 2.4), d * Q._sq(math.sin(q), 2.4), z) for q in np.linspace(0, math.tau, 18, endpoint=False)] for w, d, z in ((0.20, 0.15, 0.45), (0.19, 0.14, 0.85), (0.165, 0.12, 1.08), (0.195, 0.125, 1.38), (0.12, 0.09, 1.49), (0.05, 0.05, 1.52))], a, wrap=True).ball((0, -0.015, 1.65), 0.103, sk, 14, (0.78, 0.92, 1.18))
        k.lathe([(0.165, 1.715), (0.165, 1.725), (0.095, 1.725), (0.092, 1.92), (0.10, 1.94), (0, 1.94)], col("topper", (0.012, 0.012, 0.013), rough=0.35, coat=0.3), n=24)
        for s in (-1, 1):
            k.tube([(s * 0.085, 0, 0.6), (s * 0.095, 0, 0.05)], 0.07, fabric("vict_leg", (0.09, 0.085, 0.08), 400), n=8).ball((s * 0.095, -0.05, 0.04), 0.05, col("boot_black", (0.012, 0.011, 0.011), rough=0.3), 9, (0.9, 2.2, 0.8))
    for s in (-1, 1):
        up = i == 2 and s > 0
        k.tube([(s * 0.18, 0, 1.36), (s * 0.27, -0.04, 1.12 if not up else 1.45), (s * 0.13, -0.22, 1.02) if not up else (s * 0.22, -0.16, 1.80)], 0.048, a, n=8, radii=[1.1, 0.95, 0.75]).ball((s * 0.13, -0.23, 1.02) if not up else (s * 0.22, -0.17, 1.84), 0.042, sk, 8)
    return k.mesh(n)


def olympic_1908(S, people=True):
    """Sân vận động London 1908: sân xỉ than sẫm và cỏ, khán đài gỗ lộ thiên, đám đông mũ lưỡi trai, cột cờ, trời đục. Gốc trên đường chạy xỉ; hai đội kéo co dọc x."""
    begin(S, far=1200.0, exposure=0.10)
    dome(S, sun=(-36, 34), nishita=0.10, air=(0.74, 0.74, 0.71), sunny=(1.7, 1.45, 1.1), clouds=0.62, lit=(1.25, 1.14, 1.0), shade=(0.50, 0.52, 0.56))
    cinder = grain("cinder", (0.055, 0.045, 0.038), (0.17, 0.140, 0.115), scale=26, bump=0.9, dist=0.008, rough=1.0)
    plane("infield", -90, 90, -90, -3.4, lawn_mat("lawn", (0.034, 0.060, 0.015), (0.095, 0.130, 0.034)), 0.0)
    plane("cinder", -120, 120, -3.4, 14, cinder, 0.004)
    k, wood, white = Kit(), grain("old_boards", (0.13, 0.085, 0.052), (0.30, 0.215, 0.145), scale=4, axis=(0.6, 9, 9), bump=0.4, dist=0.004, rough=0.85), col("lime_line", (0.60, 0.59, 0.54), rough=1.0)
    for y in (-3.4, 3.2, 14):
        k.box((240, 0.10, 0.006), (0, y, 0.006), white)
    k.box((240, 0.06, 0.95), (0, 14.4, 0.48), wood)
    for i in range(60):
        k.box((0.10, 0.10, 1.05), (-90 + 3.05 * i, 14.3, 0.52), wood, 0.006)
    for i in range(12):                                                            # cột cờ dọc khán đài
        x = -66 + 12 * i
        k.tube([(x, 33.5, 8), (x, 33.5, 17)], 0.06, white, n=8)
    k.ob("ground")
    grass(S, "edge", (-9, 9, -11, -3.5), 90, 0.05, falloff=8, colors=((0.034, 0.080, 0.016), (0.13, 0.18, 0.045)), wind=3)
    for i in range(12):
        x = -66 + 12 * i
        f = put(f"flag{i}", Q.shared(f"old_flag{i % 3}", lambda n, i=i: Kit().grid([[(2.0 * u, 0.12 * u * math.sin(u * 8 + i), 16.8 - 1.2 * v) for v in np.linspace(0, 1, 5)] for u in np.linspace(0, 1, 16)], fabric(f"drape{i % 3}", ((0.45, 0.05, 0.035), (0.60, 0.55, 0.42), (0.05, 0.10, 0.24))[i % 3], 300)).mesh(n)))
        S.move(f, lambda g, x=x, i=i: Matrix.Translation((x, 33.5, 0)) @ Matrix.Rotation(0.4 + 0.2 * math.sin(g / 30 * 3.1 + i), 4, "Z"))
    if people:                                                                     # khán đài gỗ dốc và người mũ dạ
        rnd, rows, kk = R.rng(19), [[] for _ in range(6)], Kit()
        for r in range(22):
            y, z = 16 + 0.78 * r, 1.0 + 0.34 * r
            kk.box((200, 0.78, 0.06), (0, y, z - 0.03), wood).box((200, 0.03, 0.34), (0, y - 0.39, z - 0.17), wood)
            for i in range(250):
                x = -80 + 0.64 * i + rnd.uniform(-0.12, 0.12)
                if rnd.random() < 0.90 and abs(x) < 80:
                    rows[rnd.randrange(6)].append((x, y, z, rnd.uniform(-0.25, 0.25), rnd.uniform(0.92, 1.06)))
        kk.ob("bleachers")
        for i, r in enumerate(rows):
            c = put(f"edward{i}", Q.shared(f"edward{i}", lambda n, i=i: _edwardian(n, i)))
            S.move(c, lambda g, i=i: Matrix.Translation((0, 0, 0.025 * max(0, math.sin(g / 30 * (4.2 + i * 0.3) + i * 1.7)))) @ Matrix.Rotation(0.03 * math.sin(g / 30 * 1.7 + i * 2), 4, "Y"))
            scatter(f"spectators{i}", c, r)
        for i, (x, y, a) in enumerate(((-6.5, 4.6, -15), (6.8, 4.9, 20), (3.1, 5.6, 5))):
            c = put(f"official{i}", Q.shared(f"edward{(i * 2) % 6}", lambda n, i=i: _edwardian(n, (i * 2) % 6)))
            c.location, c.rotation_mode, c.rotation_euler = (x, y, 0), "XYZ", (0, 0, math.radians(a))
    sunlight((-36, 34), 3.6, (1.0, 0.90, 0.74), 1.2)
    soft((2.4, -4.6, 2.5), (0, 0, 1.1), 85, (1.0, 0.90, 0.80), 2.6)
    dust(S, (8, 6, 2.4), 150, (0.10, 0.02, 0.03), (0, 0, 0.9), 0.0026, (0.85, 0.74, 0.60), 0.7)
    haze(S, 16, 170)
    return NS(lane=(-3.4, 3.2))


def _edwardian(n, i):
    k, lady = Kit(), i == 5
    a = fabric(f"edw{i}", ((0.040, 0.038, 0.040), (0.115, 0.085, 0.055), (0.085, 0.09, 0.095), (0.16, 0.135, 0.10), (0.055, 0.050, 0.060), (0.58, 0.55, 0.47))[i], 400)
    sk, cap = col(f"look_face{i % 3}", ((0.48, 0.27, 0.18), (0.22, 0.11, 0.065), (0.56, 0.35, 0.25))[i % 3], rough=0.6), fabric(f"edw_cap{i % 2}", ((0.12, 0.10, 0.075), (0.045, 0.045, 0.05))[i % 2], 400)
    if lady:
        k.lathe([(0.02, 0.0), (0.34, 0.0), (0.24, 0.6), (0.125, 1.03), (0.17, 1.28), (0.05, 1.42)], a, n=20).lathe([(0.0, 1.70), (0.10, 1.69), (0.12, 1.62), (0.27, 1.61), (0.27, 1.60), (0, 1.60)], cap, n=24)
    else:
        k.grid([[(w * Q._sq(math.cos(q), 2.4), d * Q._sq(math.sin(q), 2.4), z) for q in np.linspace(0, math.tau, 16, endpoint=False)] for w, d, z in ((0.185, 0.135, 0.72), (0.16, 0.115, 1.05), (0.19, 0.12, 1.36), (0.12, 0.09, 1.46), (0.05, 0.05, 1.50))], a, wrap=True)
        for s in (-1, 1):
            k.tube([(s * 0.085, 0, 0.8), (s * 0.095, 0, 0.05)], 0.075, a, n=7)
        k.ball((0, 0.0, 1.725), 0.128, cap, 12, (1.0, 1.08, 0.42)).box((0.16, 0.09, 0.012), (0, -0.125, 1.70), cap, 0.004, (0.25, 0, 0)) if i % 3 else k.lathe([(0.15, 1.70), (0.15, 1.71), (0.10, 1.715), (0.098, 1.79), (0.06, 1.83), (0, 1.835)], cap, n=18)
    k.ball((0, -0.015, 1.52 if lady else 1.62), 0.10, sk, 12, (0.78, 0.92, 1.15))
    for s in (-1, 1):
        up = i in (1, 3) and s > 0
        k.tube([(s * 0.18, 0, 1.33), (s * 0.27, -0.05, 1.10 if not up else 1.48), (s * 0.12, -0.24, 1.10) if not up else (s * 0.24, -0.12, 1.84)], 0.046, a, n=6, radii=[1.1, 0.95, 0.75])
    return k.mesh(n)
