"""Nơi chốn đời thường (D-057): phòng ngủ, ga-ra tập, cầu thang nhà, khối căn hộ cắt đôi, lớp học, phòng sáng chế 1907, phòng làm việc bác sĩ phẫu thuật 1960. Dùng qua `places`."""
import math
from types import SimpleNamespace as NS

import numpy as np
import props as Q
import rig as R
from mathutils import Matrix, Vector
from places_in import _cushion, big_plant, books, curtain, linen, oak, outside, pendant, shell, sofa
from places_kit import asphalt_mat, begin, dome, dust, fbm, grass, haze, lamppost, lawn_mat, plane, planks, plaster, scatter, skyline, soft, sunlight, tiles, trees
from props import col, fabric, grain, Kit, put

SKIRT = ("skirt", (0.60, 0.59, 0.56))


def _lit(at, look, power, color, size, size_y=None, shape=None):
    li = R.area(at, look, power, color, size, shape, size_y=size_y) if shape else R.area(at, look, power, color, size, size_y=size_y)
    li.visible_camera = False
    return li


def mattress(k, x, y, top, w, d, mat, h=0.20):
    """Nệm bọc ga: cạnh bo tròn, ga chun nhăn quanh mép và lún nhẹ chỗ người nằm."""
    a, s = np.linspace(0, math.tau, 220, endpoint=False), np.concatenate([np.linspace(0, 1, 26), np.linspace(1, 2, 14)[1:]])
    A, U = np.meshgrid(a, s, indexing="ij")
    r = 9.0                                                                        # hình chữ nhật bo góc
    c, q = np.cos(A), np.sin(A)
    k_ = (np.abs(c) ** r + np.abs(q) ** r) ** (-1 / r)
    side = np.clip(U - 1, 0, 1)
    edge = np.clip((U - 0.90) / 0.10, 0, 1)
    X, Y = c * k_ * np.minimum(U, 1) * w / 2, q * k_ * np.minimum(U, 1) * d / 2
    n = fbm(X * 2.2 + 3, Y * 2.2, 5, 21) - 0.5
    puck = np.sin(A * 46 + 3 * np.sin(A * 5)) * 0.004
    Z = top - 0.030 * edge ** 2.4 * (side <= 0) + 0.008 * n * (1 - edge) + puck * edge * (side <= 0) - np.where(side > 0, 0.030 + side * (h - 0.03), 0)
    push = np.where(side > 0, 0.014 * np.sin(np.clip(side, 0, 1) * np.pi) + puck * (1 - side), 0)
    k.grid(np.stack([x + X * (1 + push / (w / 2)), y + Y * (1 + push / (d / 2)), Z], 2).transpose(1, 0, 2)[::-1], mat, wrap=True)


# ================================================================ phòng ngủ
def bedroom(S, time="morning", made=True):
    """Phòng ngủ hiện đại: giường đệm vải với chăn nhàu ở bên trái sau gốc, tủ ngăn kéo và gương lớn ở bên phải sau (người đứng ở gốc quay mặt về +y sẽ thấy mình trong gương), cửa sổ lớn bên trái.

    time = "morning" | "night" | "evening". .bed = mép giường để ngồi (cao 0.50), .pillow, .mirror = tâm gương (mặt hướng −y), .dresser = mặt tủ (cao 0.80), .night = mặt tủ đầu giường."""
    dark = time in ("night", "evening")
    begin(S, far=300.0, exposure=0.42 if time == "night" else 0.25 if dark else 0.12)
    outside(S, "city", {"morning": "morning", "night": "night", "evening": "evening"}[time], 3, (-1, 0))
    x0, x1, y0, y1, h = -2.7, 2.5, -4.2, 2.45, 2.65
    w, deep = plaster("bed_wall", (0.60, 0.565, 0.52)), plaster("bed_deep", (0.24, 0.17, 0.135))
    shell(S, x0, x1, y0, y1, h, {"N": deep, "S": w, "E": w, "W": w}, planks("bed_floor", (0.30, 0.20, 0.12), (0.46, 0.335, 0.21)), windows=[("W", -2.6, 0.2, 0.35, 2.35, 2, 0)], doors=[("S", 0.9, 1.8, 2.1)], skirting=col(*SKIRT, rough=0.5), sill=oak("oak_white", (0.38, 0.27, 0.165), (0.56, 0.43, 0.285), "X"))
    k, wood, blk = Kit(), oak("oak_white", (0.38, 0.27, 0.165), (0.56, 0.43, 0.285), "X", 0.5), col("frame_black", (0.022, 0.023, 0.025), rough=0.4)
    curtain(k, y0 + 1.0 - y0 - 0.0, 1.55, 0.02, 2.52, linen("sheer", (0.64, 0.62, 0.57)), Matrix.Translation((x0, y0, 0)) @ Matrix.Rotation(math.pi / 2, 4, "Z"), 6, -0.08)
    curtain(k, 4.45, 5.05, 0.02, 2.52, linen("sheer", (0.64, 0.62, 0.57)), Matrix.Translation((x0, y0, 0)) @ Matrix.Rotation(math.pi / 2, 4, "Z"), 6, -0.08)
    bx, cloth, sheet, duvet = -1.30, linen("bed_frame", (0.30, 0.29, 0.265)), linen("sheet", (0.62, 0.605, 0.57)), linen("duvet", (0.56, 0.52, 0.45))
    k.box((1.66, 2.08, 0.24), (bx, 1.36, 0.20), cloth, 0.05).box((1.72, 0.12, 1.05), (bx, 2.36, 0.62), cloth, 0.05)
    for i in range(5):
        k.box((0.33, 0.05, 0.62), (bx - 0.67 + 0.335 * i, 2.29, 0.78), cloth, 0.024)
    if made:
        k.box((1.60, 2.00, 0.20), (bx, 1.34, 0.40), sheet, 0.06)
    else:
        mattress(k, bx, 1.34, 0.50, 1.60, 2.00, sheet)
    nx, ny = 90, 100                                                               # chăn nhàu: rủ hai bên, hất góc về phía người vừa dậy (made=False: có người nằm, chăn do blanket.py thả)
    us, vs = np.linspace(-1.12, 1.12, nx), np.linspace(0, 1, ny)
    X, V = np.meshgrid(us, vs)
    y = 0.24 + V * 1.42
    fold = 0.34 * np.clip(X - 0.15, 0, 1) * np.clip(V * 1.8 - 0.9, 0, 1)
    z = 0.545 + 0.055 * (fbm(X * 2.6, V * 4.0, 5, 5) - 0.5) * 2 + 0.022 * np.sin(X * 9 + V * 13 + 5 * fbm(X * 1.4, V * 1.6, 9, 3)) - 0.42 * np.clip(np.abs(X) - 0.86, 0, 1) ** 0.8 * 1.2
    z = np.where(V < 0.06, z - 0.33 * (1 - V / 0.06) ** 2, z)
    if made:
        k.grid(np.stack([bx + np.clip(X, -0.93, 0.93) * 0.93 + 0.05 * (X - np.clip(X, -0.93, 0.93)), y - fold, z + fold * 0.25], 2), duvet)
        k.grid(np.stack([bx + np.clip(X, -0.93, 0.93) * 0.93 + 0.05 * (X - np.clip(X, -0.93, 0.93)), y - fold, z + fold * 0.25 - 0.045], 2)[:, ::-1], sheet)
    for x, a, m in ((-0.40, 0.10, sheet), (0.40, -0.06, sheet), (-0.34, 0.0, linen("cush_rust", (0.38, 0.135, 0.055))))[:3 if made else 0]:
        _cushion(k, (bx + x, 2.06 - (0.20 if m is not sheet else 0), 0.62), (0.66 if m is sheet else 0.42, 0.17, 0.42 if m is sheet else 0.30), m, tilt=-0.72 + a * 0.2)
    k.box((0.42, 0.38, 0.42), (-0.16, 2.12, 0.27), wood, 0.008).box((0.40, 0.004, 0.17), (-0.16, 1.927, 0.36), wood, 0.002).tube([(-0.20, 1.915, 0.36), (-0.12, 1.915, 0.36)], 0.005, blk)
    k.lathe([(0, 0), (0.055, 0), (0.060, 0.012), (0.045, 0.10), (0.012, 0.135), (0.010, 0.20)], col("stone_dark", (0.10, 0.12, 0.13), rough=0.4, coat=0.3), (-0.22, 2.18, 0.48), n=32).lathe([(0.075, 0.17), (0.11, 0.17), (0.085, 0.34), (0.083, 0.34), (0.107, 0.172)], col("lamp_cloth", (0.80, 0.70, 0.53), rough=0.9, glow=1.5 if dark else 0.0), (-0.22, 2.18, 0.48), n=40)
    dx = 1.32                                                                      # tủ ngăn kéo, gương tròn đứng dài
    k.box((1.50, 0.46, 0.66), (dx, 2.21, 0.46), wood, 0.008)
    for i in range(2):
        for j in range(3):
            k.box((0.735, 0.012, 0.205), (dx - 0.3725 + 0.745 * i, 1.976, 0.245 + 0.213 * j), wood, 0.003).tube([(dx - 0.44 + 0.745 * i, 1.962, 0.31 + 0.213 * j), (dx - 0.305 + 0.745 * i, 1.962, 0.31 + 0.213 * j)], 0.0045, blk)
    for s in (-1, 1):
        for q in (2.04, 2.38):
            k.tube([(dx + s * 0.66, q, 0.13), (dx + s * 0.69, q, 0)], 0.016, blk, radii=[1, 0.7])
    mir = [(0.44 * Q._sq(math.cos(a), 5), 0.62 * Q._sq(math.sin(a), 5)) for a in np.linspace(0, math.tau, 64, endpoint=False)]
    k.grid([[(dx + a * r, y1 - 0.030 - d, 1.52 + b * r) for a, b in mir] for r, d in ((1.035, -0.02), (1.035, 0.012), (1.0, 0.012), (1.0, 0.0))], blk, wrap=True)
    k.add([(dx + a, y1 - 0.030, 1.52 + b) for a, b in mir], [tuple(range(64))], col("mirror", (0.86, 0.88, 0.88), rough=0.012, metal=1.0), False)
    books(k, dx + 0.34, dx + 0.66, 2.24, 0.79, 4)
    por = col("stoneware", (0.60, 0.575, 0.52), rough=0.35, coat=0.3)
    k.lathe([(0, 0), (0.045, 0), (0.07, 0.06), (0.062, 0.13), (0.028, 0.17), (0.032, 0.19), (0.025, 0.19)], por, (dx - 0.55, 2.26, 0.79), n=32).box((0.20, 0.13, 0.018), (dx - 0.18, 2.16, 0.80), oak("oak_white", axis="Y"), 0.006)
    for i in range(9):
        a = i * 0.7
        k.tube([(dx - 0.55, 2.26, 0.95), (dx - 0.55 + 0.05 * math.cos(a), 2.26 + 0.03 * math.sin(a), 1.14), (dx - 0.55 + 0.13 * math.cos(a), 2.26 + 0.07 * math.sin(a), 1.30 + 0.04 * math.sin(i * 2.0))], 0.0045, col("pampas", (0.52, 0.40, 0.24), rough=1.0), n=6, res=4, radii=[0.3, 0.4, 1.9])
    k.box((0.62, 1.9, 2.25), (x1 - 0.32, -2.2, 1.14), plaster("wardrobe", (0.56, 0.54, 0.50)), 0.006)
    for y in (-3.13, -2.2, -1.27):
        k.box((0.006, 0.004, 2.2), (x1 - 0.632, y, 1.14), blk).tube([(x1 - 0.655, y + 0.06, 0.95), (x1 - 0.655, y + 0.06, 1.25)], 0.006, blk) if y < -1.5 else None
    wool = linen("rug", (0.50, 0.46, 0.39))
    k.box((2.5, 1.9, 0.014), (0.0, -0.30, 0.007), wool, 0.006)
    for i in range(5):
        k.box((2.3, 0.014, 0.001), (0.0, -1.05 + 0.37 * i, 0.0145), linen("rug_line", (0.12, 0.13, 0.125)))
    k.ob("furniture")
    big_plant("ficus", (-2.35, -2.95, 0), 1.35, 15, 7, S=S)
    if time == "morning":
        sunlight((-112, 24), 6.0, (1.0, 0.78, 0.52), 1.0)
        _lit((x0 + 0.1, -1.2, 1.4), (0, 0, 0.9), 120, (0.90, 0.94, 1.0), 2.7, 1.9)
        soft((1.6, -3.2, 2.1), (0, 0, 1.0), 30, (1.0, 0.90, 0.80), 1.8)
        dust(S, (3.6, 4, 2.2), 70, (0.012, 0.01, 0.015), (-0.6, -0.4, 1.2), 0.0014, (1.0, 0.86, 0.62), 1.2)
    else:
        _lit((-0.22, 2.18, 0.98), (-0.3, 1.0, 0.4), 16, (1.0, 0.72, 0.44), 0.16, shape="DISK")
        _lit((-0.22, 1.9, 1.25), (0.2, 0, 0.9), 14, (1.0, 0.74, 0.46), 0.5)
        _lit((x0 + 0.1, -1.2, 1.4), (0, 0, 0.9), 16 if time == "night" else 34, (0.36, 0.52, 1.0) if time == "night" else (0.62, 0.62, 1.0), 2.7, 1.9)
        soft((1.6, -3.2, 2.1), (0, 0, 1.0), 12 if time == "night" else 26, (1.0, 0.82, 0.62), 1.8)
    return NS(bed=Vector((bx + 0.30, 0.36, 0.50)), pillow=Vector((bx + 0.40, 2.0, 0.64)), mirror=Vector((dx, y1 - 0.03, 1.52)), dresser=Vector((dx, 2.15, 0.79)), night=Vector((-0.10, 2.05, 0.48)))


# ================================================================ ga-ra tập tạ
def garage(S, time="morning", street=True):
    """Ga-ra nhà phố biến thành góc tập: cửa cuốn mở toang ở +y nhìn ra sân xe, phố nắng; tường bảng đục lỗ treo đồ nghề, kệ thùng, khung tạ, thảm cao su. Gốc: giữa thảm.

    time = "morning" | "evening". .bench cao 0.43 ở (1.35, 0.3), .door = mép cửa (y = 3.0)."""
    even = time == "evening"
    begin(S, far=600.0, exposure=0.20)
    sun = (112, 9) if even else (122, 33)
    dome(S, sun=sun, nishita=0.09, air=(0.74, 0.54, 0.46) if even else (0.70, 0.76, 0.84), sunny=(2.6, 1.35, 0.65) if even else (1.6, 1.42, 1.2), clouds=0.4, lit=(1.6, 1.0, 0.7) if even else (1.3, 1.24, 1.14))
    x0, x1, y0, y1, h = -3.0, 3.1, -4.6, 3.0, 2.85
    wal, blk, st = plaster("garage_wall", (0.52, 0.51, 0.48)), col("powder_black", (0.020, 0.021, 0.023), rough=0.42), col("chrome_soft", (0.52, 0.52, 0.53), rough=0.22, metal=1.0)
    shell(S, x0, x1, y0, y1, h, wal, grain("garage_floor", (0.17, 0.165, 0.155), (0.34, 0.33, 0.31), scale=2.2, bump=0.15, dist=0.002, rough=0.45, coat=0.2), doors=[("N", -2.3, 2.4, 2.35)], skirting=blk)
    k, mat_, red = Kit(), grain("rubber_floor", (0.016, 0.016, 0.017), (0.045, 0.045, 0.047), scale=9, bump=0.25, dist=0.002, rough=0.72), col("gym_accent", (0.60, 0.14, 0.02), rough=0.45)
    for i in range(3):
        for j in range(3):
            k.box((0.995, 0.995, 0.014), (-1.0 + i, -1.0 + j, 0.007), mat_, 0.003)
    for i in range(5):                                                             # cửa cuốn đã kéo lên trần
        k.box((4.6, 0.50, 0.045), (0.05, 2.55 - 0.52 * i, 2.62), plaster("door_panel", (0.60, 0.59, 0.56)), 0.008)
    for s in (-1, 1):
        k.box((0.05, 2.7, 0.05), (0.05 + s * 2.38, 1.6, 2.56), st).box((0.05, 0.05, 2.4), (0.05 + s * 2.38, 2.92, 1.2), st)
    board = grain("hardboard", (0.24, 0.16, 0.09), (0.34, 0.24, 0.145), scale=30, bump=0.05, rough=0.7)
    k.box((0.018, 2.1, 1.05), (x0 + 0.012, 0.9, 1.62), board, 0.002)
    hole = put("peg", Kit().lathe([(0.0032, 0), (0, 0)], col("peg_hole", (0.01, 0.008, 0.006)), axis="X", n=6).mesh(Q.tagged("peg")))
    scatter("pegs", hole, [(x0 + 0.0216, -0.10 + 0.05 * i, 1.12 + 0.05 * j, 0, 1) for i in range(41) for j in range(21)])
    for i in range(6):                                                             # cờ lê theo cỡ, tua vít, cuộn dây, cưa
        y, ln = 0.02 + 0.085 * i, 0.12 + 0.022 * i
        k.box((0.007, 0.014, ln), (x0 + 0.032, y, 1.95 - ln / 2), st, 0.002).lathe([(0.009, -0.004), (0.018, -0.004), (0.018, 0.004), (0.009, 0.004), (0.009, -0.004)], st, (x0 + 0.032, y, 1.95), "X", 20).lathe([(0.010, -0.004), (0.017, -0.004), (0.017, 0.004), (0.010, 0.004), (0.010, -0.004)], st, (x0 + 0.032, y, 1.95 - ln), "X", 20)
        k.tube([(x0 + 0.045, 0.75 + 0.07 * i, 1.94), (x0 + 0.045, 0.75 + 0.07 * i, 1.85)], 0.012, red if i % 2 else col("grip_blue", (0.02, 0.10, 0.30), rough=0.5), n=10).tube([(x0 + 0.045, 0.75 + 0.07 * i, 1.85), (x0 + 0.045, 0.75 + 0.07 * i, 1.74 - 0.01 * i)], 0.003, st, n=6)
    for i in range(7):
        k.tube([(x0 + 0.05 + 0.006 * (i % 3), 1.55 + (0.13 + 0.008 * i) * math.cos(a), 1.72 + (0.13 + 0.008 * i) * math.sin(a)) for a in np.linspace(0, math.tau, 40)], 0.0045, col("cord_orange", (0.62, 0.18, 0.02), rough=0.6), n=5)
    k.box((0.012, 0.42, 0.11), (x0 + 0.034, 0.35, 1.38), st, 0.002).box((0.03, 0.12, 0.13), (x0 + 0.036, 0.62, 1.38), oak(axis="Z"), 0.02)
    ham = Q.hammer("wall_hammer")
    ham.root.matrix_basis = Matrix.Translation((x0 + 0.05, 1.15, 1.40)) @ Matrix.Rotation(math.pi / 2, 4, "Z")
    k.box((0.62, 2.2, 0.045), (x0 + 0.33, 0.9, 0.92), oak("bench_oak", (0.24, 0.155, 0.085), (0.42, 0.29, 0.17), "Y"), 0.006).box((0.52, 0.55, 0.84), (x0 + 0.32, 1.65, 0.46), red, 0.01).box((0.06, 0.06, 0.90), (x0 + 0.56, -0.12, 0.45), blk).box((0.06, 0.06, 0.90), (x0 + 0.08, -0.12, 0.45), blk)
    for i in range(4):
        k.box((0.004, 0.50, 0.185), (x0 + 0.582, 1.65, 0.16 + 0.2 * i), red, 0.002).tube([(x0 + 0.60, 1.50, 0.22 + 0.2 * i), (x0 + 0.60, 1.80, 0.22 + 0.2 * i)], 0.006, st)
    rnd = R.rng(6)
    for lv in range(4):                                                            # kệ thép bên phải với thùng nhựa, thùng giấy
        z = 0.12 + 0.62 * lv
        k.box((0.46, 1.9, 0.03), (x1 - 0.27, 1.6, z), st, 0.004)
        y = 0.72
        while y < 2.35 and lv < 4:
            w = rnd.uniform(0.30, 0.52)
            m = rnd.choice((col("carton", (0.36, 0.24, 0.13), rough=0.9, noise=0.2, scale=40), col("tub_grey", (0.16, 0.17, 0.18), rough=0.5), col("tub_blue", (0.03, 0.10, 0.20), rough=0.45)))
            hh = rnd.uniform(0.24, 0.40)
            k.box((0.38, w - 0.03, hh), (x1 - 0.27, y + w / 2, z + 0.017 + hh / 2), m, 0.012).box((0.40, w - 0.01, 0.025), (x1 - 0.27, y + w / 2, z + 0.017 + hh), m, 0.006)
            y += w
    for y in (0.66, 2.54):
        for x in (x1 - 0.49, x1 - 0.05):
            k.box((0.035, 0.035, 2.2), (x, y, 1.1), st)
    bx, by = 1.35, 0.3
    k.box((0.29, 1.18, 0.075), (bx, by, 0.392), col("vinyl", (0.022, 0.022, 0.024), rough=0.38), 0.03).box((0.293, 1.183, 0.004), (bx, by, 0.383), red).box((0.06, 1.05, 0.05), (bx, by, 0.33), blk, 0.008)
    for s in (-1, 1):
        k.box((0.46, 0.06, 0.05), (bx, by + s * 0.50, 0.03), blk, 0.01).box((0.06, 0.06, 0.30), (bx, by + s * 0.46, 0.18), blk, 0.008)
    for i, p in enumerate((20, 20, 15, 10)):
        Q._plate(k, 0, {20: 0.225, 15: 0.205, 10: 0.165}[p], 0.05, col(f"plate{p}", Q.RUBBERS[p], rough=0.55), st, Matrix.Translation((x1 - 0.12 - 0.06 * i, -0.4, 0.23 if p == 20 else 0.21 if p == 15 else 0.17)) @ Matrix.Rotation(0.10, 4, "Y"))
    for y in (-2.6, 0.4):
        k.box((1.4, 0.10, 0.05), (0.2, y, h - 0.03), blk, 0.01).box((1.36, 0.07, 0.01), (0.2, y, h - 0.058), col("led_strip", (1.0, 0.92, 0.80), glow=9.0))
    k.ob("garage_kit")
    if street:                                                                     # sân xe, vỉa hè, phố, nhà đối diện
        k = Kit().box((5.4, 9.0, 0.06), (0, y1 + 4.5 + 0.1, -0.05), grain("driveway", (0.30, 0.29, 0.27), (0.44, 0.43, 0.40), scale=6, bump=0.3, dist=0.003, rough=0.9))
        k.box((120, 1.8, 0.07), (0, y1 + 9.8, -0.04), grain("sidewalk", (0.34, 0.33, 0.31), (0.48, 0.47, 0.44), scale=8, bump=0.3, dist=0.003, rough=0.9)).box((120, 7.5, 0.04), (0, y1 + 14.6, -0.08), asphalt_mat())
        for i in range(12):
            k.box((2.4, 0.12, 0.003), (-34 + 6 * i, y1 + 14.6, -0.058), col("line_white", (0.62, 0.61, 0.57), rough=0.7))
        k.ob("drive")
        plane("lawn", -80, 80, y1 + 0.2, 90, lawn_mat("lawn", (0.030, 0.062, 0.013), (0.09, 0.145, 0.030)), -0.085)
        grass(S, "yard", (-9, 9, y1 + 0.4, y1 + 9), 45, 0.08, lambda x, _y: abs(x) > 2.75, falloff=30, colors=((0.032, 0.078, 0.013), (0.125, 0.20, 0.038)), wind=3)
        c = Q.car("teal", "suv", 0, name="parked")
        c.root.location, c.root.rotation_mode, c.root.rotation_euler = (3.9, y1 + 12.0, -0.06), "XYZ", (0, 0, math.pi / 2)
        house = Kit().box((11, 8, 5.4), (0, 4, 2.7), tiles("siding", (0.48, 0.47, 0.43), (0.24, 0.235, 0.215), (4.0, 0.18), 0.7, 0.0, turn=(math.pi / 2, 0, 0)))
        roof = grain("shingle", (0.055, 0.055, 0.060), (0.13, 0.128, 0.13), scale=12, bump=0.8, dist=0.01, rough=0.9)
        for s in (-1, 1):
            house.box((6.4, 9.2, 0.16), (s * 2.75, 4, 6.75), roof, 0.02, (0, s * 0.48, 0))
        house.add([(-5.5, 0, 5.4), (5.5, 0, 5.4), (0, 0, 8.15)], [(0, 1, 2)], col("gable", (0.48, 0.47, 0.43), rough=0.7), False)
        for x, z in ((-3.6, 3.9), (0, 3.9), (3.6, 3.9), (-3.6, 1.4)):
            house.box((1.5, 0.08, 1.35), (x, -0.02, z), col("trim_white", (0.66, 0.65, 0.61), rough=0.6), 0.01).box((1.3, 0.05, 1.15), (x, -0.05, z), col("pane_dark", (0.03, 0.04, 0.05), rough=0.05, coat=1.0))
        house.box((1.0, 0.08, 2.1), (0.2, -0.04, 1.05), col("door_red", (0.30, 0.04, 0.03), rough=0.4), 0.01).box((2.9, 0.08, 2.3), (3.3, -0.04, 1.15), col("trim_white", (0.66, 0.65, 0.61)), 0.01)
        ob = house.ob("house")
        scatter("houses", ob, [(-15.5, y1 + 23, -0.05, 0, 1), (0.8, y1 + 22, -0.05, 0, 1.0), (17, y1 + 23.5, -0.05, 0, 1.05)])
        trees(S, "street_trees", [(-5.2, y1 + 7.6, 0, 1.0), (6.6, y1 + 8.2, 0, 1.1), (-13, y1 + 20, 0, 1.3), (9, y1 + 33, 0, 1.5), (-6, y1 + 34, 0, 1.6), (25, y1 + 30, 0, 1.5)], "oak", variants=2)
        Q.bystander(S, lambda g: (-7 + 1.25 * (g - S.total / 2) / 30, y1 + 9.8, 90, 1.25 * g / 30), "walk", shirt=(0.50, 0.30, 0.08), pants=(0.05, 0.07, 0.12), seed=3, name="neighbour")
        haze(S, 14, 220)
    sunlight(sun, 5.2 if not even else 4.2, (1.0, 0.88, 0.70) if not even else (1.0, 0.58, 0.30), 0.7)
    _lit((0.05, y1 - 0.1, 1.3), (0, 0, 0.8), 150 if not even else 90, (0.92, 0.95, 1.0) if not even else (1.0, 0.72, 0.52), 4.5, 2.2)
    _lit((0.2, 0.4, h - 0.1), (0.2, 0.4, 0), 55, (1.0, 0.92, 0.80), 1.4, 0.2)
    soft((-1.7, -3.4, 2.3), (0, 0, 1.1), 85, (1.0, 0.88, 0.74), 1.8)
    dust(S, (4, 5, 2.4), 90, (0.015, 0.02, 0.02), (0, 0.4, 1.3), 0.0016, (1.0, 0.88, 0.66), 1.1)
    return NS(bench=Vector((bx, by, 0.43)), door=y1)


# ================================================================ cầu thang trong nhà
def stairs_home(S, time="day", steps=15):
    """Cầu thang gỗ sồi trong nhà hiện đại: bậc đầu tiên bắt đầu ở y = 0.35, đi lên về phía +y (người đi xuống mặt về −y). Rộng 1.1 m, tim x = 0; tường trái, lan can thanh đen bên phải.

    .step(i) = giữa mặt bậc i (i = 0 là sàn dưới, i = steps là sàn trên), .rise 0.175, .run 0.27; .rail(i) = điểm nắm tay vịn."""
    even = time in ("evening", "night")
    begin(S, far=300.0, exposure=0.28 if even else 0.15)
    outside(S, "garden", {"day": "day", "morning": "morning", "evening": "evening", "night": "night"}[time], 1, (1, 0))
    rise, run, y0 = 0.175, 0.27, 0.35
    wal, tread, white = plaster("hall_wall", (0.61, 0.59, 0.55)), oak("tread_oak", (0.32, 0.215, 0.125), (0.50, 0.37, 0.23), "X", 0.38), col("riser", (0.62, 0.61, 0.58), rough=0.55)
    top, h = rise * steps, 5.6
    shell(S, -0.75, 3.6, -4.8, y0 + run * steps + 2.0, h, {"W": wal, "E": wal, "S": wal, "N": plaster("hall_deep", (0.15, 0.185, 0.195))}, planks("hall_floor", (0.30, 0.20, 0.12), (0.47, 0.34, 0.215)), windows=[("E", 0.4, 3.6, 0.5, 4.9, 2, 2)], doors=[("S", 0.3, 1.3, 2.15), ("E", -3.4, -2.4, 2.15)], skirting=col(*SKIRT, rough=0.5))
    k, blk = Kit(), col("frame_black", (0.022, 0.023, 0.025), rough=0.4)
    for i in range(steps):
        y, z = y0 + run * i, rise * (i + 1)
        k.box((1.22, run + 0.035, 0.040), (0, y + run / 2 - 0.0175, z - 0.020), tread, 0.007).box((1.16, 0.018, rise - 0.04), (0, y + 0.02, z - 0.04 - (rise - 0.04) / 2), white)
        k.box((1.16, run, 0.02), (0, y + run / 2, z - 0.10), white)
        for q in (0.25, 0.75):                                                     # song lan can thép đen
            zz = z + (rise * (q - 0.5) * 0)
            k.box((0.012, 0.012, 0.90 + rise * q), (0.555, y + run * q, zz + (0.90 + rise * q) / 2 - 0.01), blk, 0.002)
    ys, sl = y0 + run * steps, rise / run
    k.grid([[(0.60, y0, -0.05), (0.60, y0, 0.14)], [(0.60, ys, top - 0.34), (0.60, ys, top)]], white, smooth=False).grid([[(0.62, y0, -0.05), (0.62, y0, 0.14)], [(0.62, ys, top - 0.34), (0.62, ys, top)]], white, smooth=False)
    a = math.atan2(top, run * steps)
    k.box((0.045, math.hypot(top, run * steps) + 0.2, 0.055), (0.555, (y0 + ys) / 2, top / 2 + 0.99), tread, 0.012, (a, 0, 0)).box((0.05, 0.05, 1.12), (0.555, y0 - 0.03, 0.56), blk, 0.004)
    k.tube([(-0.68, y0 + 0.1, 0.98), (-0.68, ys, top + 0.92)], 0.021, tread, n=14)
    for i in range(5):
        y = y0 + 0.3 + (ys - y0 - 0.4) * i / 4
        k.tube([(-0.75, y, 0.92 + (y - y0) * sl), (-0.70, y, 0.92 + (y - y0) * sl), (-0.68, y, 0.965 + (y - y0) * sl)], 0.007, blk, res=3)
    k.box((4.3, 2.1, 0.22), (1.42, ys + 1.05, top - 0.11), white).box((4.3, 2.05, 0.02), (1.42, ys + 1.06, top - 0.002), planks("hall_floor", (0.30, 0.20, 0.12), (0.47, 0.34, 0.215)))   # sàn trên
    for i in range(24):
        k.box((0.012, 0.012, 0.95), (0.66 + 0.125 * i, ys + 0.03, top + 0.475), blk, 0.002)
    k.box((3.0, 0.045, 0.055), (2.1, ys + 0.03, top + 0.97), tread, 0.012)
    for i, (y, z, w, hh, c) in enumerate(((1.15, 1.75, 0.42, 0.56, (0.40, 0.19, 0.08)), (1.85, 2.30, 0.36, 0.36, (0.10, 0.19, 0.21)), (2.55, 2.70, 0.42, 0.56, (0.48, 0.42, 0.32)), (3.3, 3.25, 0.36, 0.46, (0.20, 0.24, 0.17)))):    # khung tranh leo theo bậc
        k.box((0.022, w, hh), (-0.738, y, z), blk, 0.002).box((0.024, w - 0.03, hh - 0.03), (-0.737, y, z), col("mat_paper", (0.66, 0.64, 0.59), rough=0.8)).box((0.026, w * 0.55, hh * 0.55), (-0.736, y, z), grain(f"photo{i}", tuple(q * 0.35 for q in c), c, scale=5, axis=(1, 1, 2.5), bump=0, rough=0.4))
    wood = oak("oak_white", (0.38, 0.27, 0.165), (0.56, 0.43, 0.285), "Y", 0.5)                                                        # tủ giày, móc áo ở sảnh
    k.box((0.36, 1.25, 0.46), (3.40, -0.9, 0.25), wood, 0.006).box((0.40, 1.28, 0.06), (3.40, -0.9, 0.51), linen("linen", (0.42, 0.39, 0.34)), 0.025).box((0.03, 1.2, 0.10), (3.575, -0.9, 1.65), wood, 0.004)
    for i in range(5):
        k.tube([(3.56, -1.4 + 0.25 * i, 1.65), (3.51, -1.4 + 0.25 * i, 1.65), (3.50, -1.4 + 0.25 * i, 1.68)], 0.006, blk)
    for y, c in ((-1.15, (0.06, 0.10, 0.14)), (-0.65, (0.36, 0.17, 0.05))):          # áo khoác treo
        m = fabric(f"coat{c}", c, 700)
        k.grid([[(3.47 - 0.055 * _w * math.cos(q), y + 0.21 * _w * math.sin(q) * (0.75 + 0.35 * v), 1.64 - 0.92 * v) for q in np.linspace(0, math.tau, 40, endpoint=False) for _w in (max(0.12, min(1, 0.25 + v * 5)) * (1 + 0.10 * math.sin(q * 7 + v * 3)),)] for v in np.linspace(0, 1, 14)], m, wrap=True)
    k.ob("staircase")
    Q.backpack((0.05, 0.12, 0.16)).root.location = (3.40, -0.42, 0.90)
    big_plant("ficus", (3.05, 0.75, 0), 1.9, 21, 11, S=S)
    k = Kit()
    for i, (x, y, z) in enumerate(((1.9, 1.9, 3.3), (2.25, 2.2, 2.75), (1.7, 2.4, 2.2))):
        pendant(k, x, y, z, h, ((0.03, 0.03, 0.032), (0.36, 0.16, 0.05), (0.03, 0.03, 0.032))[i], 0.14, 26 if even else 8)
    k.ob("pendants")
    if even:
        _lit((3.4, 2.0, 2.8), (0, 1.5, 1.0), 40, (0.42, 0.55, 1.0), 3.0, 4.0)
        soft((1.6, -3.6, 2.3), (0, 0.6, 1.1), 42, (1.0, 0.82, 0.62), 1.8)
    else:
        sunlight((78, 36), 5.0, (1.0, 0.90, 0.74), 0.9)
        _lit((3.45, 2.0, 2.8), (0, 1.5, 1.0), 210, (0.90, 0.95, 1.0), 3.0, 4.2)
        soft((1.4, -3.8, 2.3), (0, 0.6, 1.1), 60, (1.0, 0.91, 0.82), 2.0)
    dust(S, (3, 5, 4), 70, (0.012, 0.01, 0.015), (0.8, 1.2, 1.8), 0.0015, (1.0, 0.90, 0.70), 1.0)
    return NS(step=lambda i: Vector((0, y0 + run * (i - 0.5) if i < steps else ys + 0.4, rise * i)) if i else Vector((0, 0, 0)), rail=lambda i: Vector((0.555, y0 + run * (i - 0.5), rise * i + 0.93)), rise=rise, run=run, y0=y0, steps=steps, top=top)


# ================================================================ khối căn hộ cắt đôi như nhà búp bê
def apartment_block(S, time="evening", floors=5, bays=3, people=True):
    """Toà căn hộ bỏ mặt tiền: nhìn thẳng vào từng phòng như nhà búp bê, mỗi phòng một nếp sống. Gốc: vỉa hè trước toà nhà; mặt cắt ở y = 0, phòng sâu 4.2 m về +y.

    Phòng rộng 4.2 m, cao 2.9 m. .room(cột, tầng) = giữa sàn phòng (cột 0 bên trái). Máy quay nên ở y −9 … −24. Phòng (cột, tầng): chẵn lẻ xoay vòng bếp, khách, ngủ, làm việc."""
    night = time in ("evening", "night")
    begin(S, far=800.0, exposure=0.34 if night else 0.15)
    look = {"evening": ((-60, 3), 0.055, (0.46, 0.36, 0.42), (1.5, 0.75, 0.42)), "day": ((-50, 40), 0.10, (0.68, 0.75, 0.84), None), "morning": ((-60, 14), 0.10, (0.80, 0.72, 0.66), None)}.get(time)
    if look:
        dome(S, sun=look[0], nishita=look[1], air=look[2], sunny=look[3], clouds=0.35)
    else:
        dome(S, sun=(-30, 20), stops=[(0.0, (0.030, 0.034, 0.055)), (0.35, (0.006, 0.010, 0.024)), (1.0, (0.002, 0.004, 0.012))], air=(0.040, 0.040, 0.060), sunny=(0.05, 0.05, 0.07), stars=0.4)
    W, H, DP = 4.2, 2.9, 4.2
    conc, cut, wood = grain("slab", (0.36, 0.35, 0.33), (0.50, 0.49, 0.46), scale=5, bump=0.2, dist=0.003, rough=0.85), col("cut_edge", (0.66, 0.64, 0.60), rough=0.7), planks("flat_floor", (0.33, 0.22, 0.13), (0.49, 0.36, 0.23))
    k, x_ = Kit(), -W * bays / 2
    base = 0.55
    k.box((W * bays + 1.0, DP + 0.6, base), (0, DP / 2 + 0.1, base / 2), conc, 0.02)
    paints = [plaster(f"room{i}", c) for i, c in enumerate(((0.52, 0.44, 0.33), (0.17, 0.235, 0.225), (0.56, 0.53, 0.48), (0.36, 0.185, 0.115), (0.24, 0.30, 0.36), (0.50, 0.40, 0.18)))]
    for f in range(floors + 1):
        z = base + H * f
        k.box((W * bays + 0.5, DP + 0.4, 0.22), (0, DP / 2 + 0.05, z - 0.11), conc).box((W * bays + 0.5, 0.012, 0.225), (0, -0.156, z - 0.11), cut)
    for c in range(bays + 1):
        k.box((0.18, DP + 0.3, H * floors), (x_ + W * c, DP / 2 + 0.05, base + H * floors / 2), conc).box((0.185, 0.012, H * floors), (x_ + W * c, -0.106, base + H * floors / 2), cut)
    frame = col("frame_black", (0.022, 0.023, 0.025), rough=0.4)
    sky_ = col("dusk_pane", (0.12, 0.15, 0.27) if night else (0.60, 0.72, 0.86), glow=0.55 if night else 1.1)
    for f in range(floors):
        for c in range(bays):
            cx, z, m = x_ + W * (c + 0.5), base + H * f, paints[(f * 2 + c * 3) % 6]
            k.box((W - 0.18, 0.06, H - 0.22), (cx, DP - 0.03, z + (H - 0.22) / 2), m).box((W - 0.18, DP, 0.012), (cx, DP / 2, z + 0.006), wood)
            for s in (-1, 1):
                k.box((0.012, DP, H - 0.22), (cx + s * (W / 2 - 0.096), DP / 2, z + (H - 0.22) / 2), m)
            wx = cx + (0.85 if (c + f) % 2 else -0.85)
            k.box((1.5, 0.05, 1.35), (wx, DP - 0.07, z + 1.55), frame, 0.01).box((1.4, 0.05, 1.25), (wx, DP - 0.078, z + 1.55), sky_).box((0.04, 0.05, 1.3), (wx, DP - 0.09, z + 1.55), frame)
    for s in (-1, 1):                                                              # ống nước, mái, bồn cây sân thượng
        k.tube([(s * (W * bays / 2 + 0.32), 0.3, 0.1), (s * (W * bays / 2 + 0.32), 0.3, base + H * floors + 0.4)], 0.05, frame)
    zt = base + H * floors
    k.box((W * bays + 0.5, 0.12, 0.75), (0, DP + 0.2, zt + 0.37), conc).box((2.2, 1.6, 2.1), (-W * 0.9, 2.6, zt + 1.05), conc, 0.02).box((1.9, 0.9, 0.5), (W * 0.8, 1.6, zt + 0.25), col("planter", (0.20, 0.12, 0.06), rough=0.8), 0.02)
    for i in range(3):
        k.box((1.5, 0.05, 0.95), (0.2 + 1.7 * i - 1.5, 2.4, zt + 0.62), col("solar_dark", (0.008, 0.018, 0.06), rough=0.1, coat=1.0), 0.01, (-0.6, 0, 0))
    k.ob("building")

    def kitchen_(k):
        cab, topm, st = col("cab_sage", (0.115, 0.150, 0.140), rough=0.42), col("quartz", (0.62, 0.61, 0.58), rough=0.2), col("steel", (0.50, 0.50, 0.505), rough=0.30, metal=1.0)
        k.box((3.2, 0.60, 0.86), (-0.35, 3.80, 0.43), cab, 0.006).box((3.24, 0.64, 0.04), (-0.35, 3.79, 0.88), topm, 0.004).box((0.70, 0.66, 1.85), (1.60, 3.78, 0.93), st, 0.02)
        for i in range(5):
            k.box((0.006, 0.004, 0.80), (-1.95 + 0.64 * (i + 0.5), 3.497, 0.45), frame)
        k.box((1.5, 0.85, 0.04), (0.2, 1.7, 0.74), oak("oak_white", (0.38, 0.27, 0.165), (0.56, 0.43, 0.285), "X"), 0.01)
        for sx in (-1, 1):
            for sy in (-1, 1):
                k.tube([(0.2 + sx * 0.66, 1.7 + sy * 0.34, 0.72), (0.2 + sx * 0.70, 1.7 + sy * 0.38, 0)], 0.02, frame)
            k.box((0.42, 0.42, 0.04), (0.2 + sx * 1.05, 1.7, 0.45), frame, 0.01).box((0.03, 0.40, 0.42), (0.2 + sx * 1.25, 1.7, 0.70), frame, 0.01)
            for q in (-0.17, 0.17):
                k.tube([(0.2 + sx * 1.05 + q, 1.55, 0.44), (0.2 + sx * 1.05 + q, 1.55, 0)], 0.012, frame).tube([(0.2 + sx * 1.05 + q, 1.86, 0.44), (0.2 + sx * 1.05 + q, 1.86, 0)], 0.012, frame)
        k.lathe([(0, 0), (0.05, 0), (0.13, 0.07), (0.125, 0.07), (0.05, 0.012)], col("stoneware", (0.60, 0.575, 0.52), rough=0.35, coat=0.3), (0.2, 1.7, 0.76), n=24)
        for i in range(4):
            k.ball((0.2 + 0.045 * math.cos(i * 1.7), 1.7 + 0.045 * math.sin(i * 1.7), 0.82), 0.035, col("fruit", (0.62, 0.20, 0.03), rough=0.4), 12)

    def living_(k):
        sofa(k, -0.45, 3.45, 2.3, linen("linen_blue", (0.10, 0.16, 0.20)))
        k.box((2.5, 1.7, 0.015), (-0.3, 2.0, 0.008), linen("rug", (0.50, 0.46, 0.39)), 0.005).box((0.95, 0.5, 0.05), (-0.45, 2.2, 0.36), oak("oak_white", axis="X"), 0.02)
        for sx in (-1, 1):
            k.tube([(-0.45 + sx * 0.38, 2.2, 0.34), (-0.45 + sx * 0.42, 2.2, 0)], 0.016, frame)
        for i in range(5):
            k.box((0.80, 0.28, 0.025), (1.55, 3.98, 0.25 + 0.42 * i), oak("oak_white", axis="X"), 0.003)
            if i < 4:
                books(k, 1.18, 1.62 + 0.07 * i, 3.98, 0.265 + 0.42 * i, 5 + i)
        k.tube([(-1.75, 3.3, 0), (-1.75, 3.3, 1.45)], 0.012, frame).lathe([(0.10, 0.30), (0.19, 0), (0.187, 0), (0.098, 0.30)], col("lamp_cloth", (0.80, 0.70, 0.53), rough=0.9, glow=2.2 if night else 0.2), (-1.75, 3.3, 1.42), n=28)

    def bed_(k):
        k.box((1.65, 2.05, 0.26), (-0.75, 3.05, 0.20), linen("bed_frame", (0.30, 0.29, 0.265)), 0.04).box((1.7, 0.10, 1.0), (-0.75, 4.05, 0.62), linen("bed_frame", (0.30, 0.29, 0.265)), 0.04).box((1.62, 1.98, 0.22), (-0.75, 3.03, 0.42), linen("sheet", (0.62, 0.605, 0.57)), 0.07).box((1.74, 1.35, 0.12), (-0.75, 2.66, 0.52), linen("duvet_rust", (0.34, 0.13, 0.06)), 0.055)
        for s in (-1, 1):
            _cushion(k, (-0.75 + s * 0.38, 3.72, 0.62), (0.62, 0.16, 0.40), linen("sheet", (0.62, 0.605, 0.57)), tilt=-0.8)
        k.box((0.42, 0.40, 0.48), (0.42, 3.85, 0.24), oak("oak_white", axis="X"), 0.01).lathe([(0, 0), (0.05, 0), (0.05, 0.012), (0.008, 0.02), (0.008, 0.18)], frame, (0.42, 3.85, 0.48), n=20).lathe([(0.07, 0.32), (0.11, 0.15), (0.108, 0.15), (0.068, 0.32)], col("lamp_cloth", (0.80, 0.70, 0.53), rough=0.9, glow=2.2 if night else 0.2), (0.42, 3.85, 0.48), n=28)
        k.box((0.62, 1.6, 2.1), (1.68, 2.9, 1.05), plaster("wardrobe", (0.56, 0.54, 0.50)), 0.01).box((0.004, 0.006, 2.0), (1.367, 2.9, 1.05), frame)

    def work_(k):
        k.box((1.6, 0.70, 0.035), (-0.7, 3.70, 0.74), oak("oak_white", axis="X"), 0.006)
        for sx in (-1, 1):
            k.box((0.04, 0.62, 0.72), (-0.7 + sx * 0.74, 3.70, 0.36), frame, 0.004)
        k.box((0.72, 0.02, 0.42), (-0.7, 3.90, 1.12), frame, 0.008).box((0.69, 0.004, 0.39), (-0.7, 3.888, 1.12), col("work_screen", (0.16, 0.40, 0.55), glow=2.0)).box((0.06, 0.04, 0.2), (-0.7, 3.92, 0.85), frame)
        k.box((0.50, 0.46, 0.08), (-0.7, 2.95, 0.48), fabric("chair_dark", (0.05, 0.07, 0.085), 500), 0.03).box((0.46, 0.06, 0.55), (-0.7, 2.70, 0.85), fabric("chair_dark", (0.05, 0.07, 0.085), 500), 0.025).tube([(-0.7, 2.95, 0.45), (-0.7, 2.95, 0.10)], 0.03, frame)
        for i in range(5):
            k.tube([(-0.7, 2.95, 0.10), (-0.7 + 0.30 * math.cos(i * 1.257), 2.95 + 0.30 * math.sin(i * 1.257), 0.05)], 0.018, frame)
        k.box((0.62, 1.75, 0.012), (1.1, 1.9, 0.006), col("yoga", (0.06, 0.16, 0.17), rough=0.85), 0.003)
        books(k, 0.35, 1.4, 4.0, 1.62, 9)
        k.box((1.15, 0.24, 0.03), (0.88, 4.0, 1.605), oak("oak_white", axis="X"), 0.003)
    kinds = []
    for i, fn in enumerate((kitchen_, living_, bed_, work_)):
        k = Kit()
        fn(k)
        pendant(k, 0.1, 2.0, 1.85, H - 0.22, ((0.03, 0.03, 0.032), (0.36, 0.16, 0.05), (0.60, 0.57, 0.50), (0.03, 0.03, 0.032))[i], 0.17)
        kinds.append(k.mesh(Q.tagged(f"flat{i}")))
    rnd, dark = R.rng(8), {(2, 0), (0, 3)} if time == "night" else set()
    for f in range(floors):
        for c in range(bays):
            o = Vector((x_ + W * (c + 0.5), 0, base + H * f + 0.012))
            q = put(f"flat_{c}_{f}", kinds[(c + f * 2 + f // 2) % 4], None, o)
            if (c + f) % 3 == 1:
                q.scale, q.location.x = (-1, 1, 1), o.x
            if (c, f) not in dark:
                _lit(o + Vector((0.1, 1.7, H - 0.36)), o + Vector((0.1, 2.0, 0)), rnd.uniform(26, 44) if night else 26, (1.0, rnd.uniform(0.70, 0.86), rnd.uniform(0.42, 0.66)), 1.6)
            if f % 2 == 0 and c % 2 == 0:
                big_plant("small_fern", o + Vector((1.55, 1.0, 0)), 0.9, 9, 8)
    if people:
        acts = (((0, 0), (0.9, 1.2), 200, "stand"), ((1, 1), (-0.3, 1.5), 20, "stand"), ((2, 2), (0.6, 1.3), -60, "stand"), ((0, 3), (0.0, 1.4), 100, "walk"), ((1, 4), (0.8, 1.6), 0, "stand"), ((2, 4), (-0.6, 1.2), 30, "stand"), ((1, 2), (1.1, 1.8), 0, "run"))
        for i, ((c, f), (x, y), a, gait) in enumerate(acts):
            if c < bays and f < floors:
                o = Vector((x_ + W * (c + 0.5), 0, base + H * f + 0.012))
                q = Q.bystander(S, lambda g, x=o.x + x, y=y, a=a, w=gait: (x + (0.5 * math.sin(g / 30 * 0.8) if w == "walk" else 0), y, a, g / 30 * (0 if w == "stand" else 2.2 if w == "run" else 0.6)), gait, shirt=((0.50, 0.20, 0.06), (0.08, 0.22, 0.28), (0.55, 0.52, 0.45), (0.30, 0.06, 0.05))[i % 4], pants=(0.05, 0.06, 0.09), seed=i, name=f"tenant{i}")
                q.root.location.z = o.z
                if q.root.animation_data and q.root.animation_data.action:
                    lift = Q.empty(f"floor{i}", (0, 0, o.z))
                    q.root.parent = lift
    k = Kit().box((80, 3.4, 0.10), (0, -1.9, -0.05), grain("sidewalk", (0.34, 0.33, 0.31), (0.48, 0.47, 0.44), scale=8, bump=0.3, dist=0.003, rough=0.9)).box((80, 9, 0.08), (0, -8.1, -0.10), asphalt_mat())
    k.box((80, 0.18, 0.14), (0, -3.6, -0.05), conc, 0.01)
    k.ob("street")
    plane("ground", -120, 120, -60, 160, lawn_mat(), -0.14)
    trees(S, "street_trees", [(-9.4, -2.7, 0, 1.15), (9.2, -2.6, 0, 1.05), (-13, 6, 0, 1.4), (13.5, 7, 0, 1.4)], "oak", variants=2)
    lp = lamppost(4.6, night, "road")
    lp = getattr(lp, "root", lp)
    if hasattr(lp, "location"):
        lp.location = (-7.4, -3.0, 0)
    skyline("behind", y=60, n=18, width=240, lit=0.35 if night else 0.05, tall=(6, 16), deep=50)
    if not night:
        sunlight((-128, 40) if time == "day" else (-120, 18), 4.4, (1.0, 0.92, 0.80), 0.7)
    soft((-7, -14, 9), (0, 0, 6), 900 if night else 1500, (0.50, 0.62, 1.0) if night else (1.0, 0.95, 0.88), 8.0)
    haze(S, 30, 260)
    return NS(room=lambda c, f: Vector((x_ + W * (c + 0.5), 1.2, base + H * f + 0.012)), width=W, height=H, base=base, top=zt)


# ================================================================ lớp học
def classroom(S, time="day", cannon=True, chart=None):
    """Lớp học: bảng xanh lớn có hình vẽ phấn (ba đường ném cong, không chữ), bàn giáo viên bên phải (đại bác đồng nhỏ, quả địa cầu), thước gỗ treo cạnh bảng, bàn học sinh ở phía −y, cửa sổ lớn bên trái.

    Gốc: chỗ giáo viên đứng trước bảng, mặt về lớp (−y). .board = tâm bảng (mặt y = 1.86), .desk = mặt bàn (1.45, 0.75, 0.76), .cannon NS. chart(k, mx) để tự vẽ phấn (x sang phải, z lên, tâm bảng, đơn vị mét)."""
    begin(S, far=300.0, exposure=0.12)
    outside(S, "garden", "morning" if time == "morning" else "evening" if time == "evening" else "day", 1, (-1, 0))
    x0, x1, y0, y1, h = -3.7, 3.7, -7.0, 1.95, 3.1
    wal, wood, blk = plaster("class_wall", (0.60, 0.575, 0.50)), oak("class_oak", (0.29, 0.185, 0.10), (0.47, 0.33, 0.19), "X", 0.42), col("frame_black", (0.022, 0.023, 0.025), rough=0.4)
    shell(S, x0, x1, y0, y1, h, wal, planks("class_floor", (0.24, 0.155, 0.085), (0.40, 0.28, 0.165)), windows=[("W", -6.2, -4.0, 0.95, 2.75, 2, 1), ("W", -3.5, -1.3, 0.95, 2.75, 2, 1), ("W", -0.8, 1.4, 0.95, 2.75, 2, 1)], doors=[("E", -6.4, -5.4, 2.15)], skirting=oak("class_oak", (0.29, 0.185, 0.10), (0.47, 0.33, 0.19), "X", 0.42), frame=col("trim_white", (0.62, 0.61, 0.57), rough=0.5), sill=wood)
    k, chalk = Kit(), col("chalk", (0.74, 0.74, 0.70), rough=1.0)
    bz, bw, bh = 1.62, 4.2, 1.35
    k.box((bw + 0.12, 0.05, bh + 0.12), (-0.35, y1 - 0.03, bz), wood, 0.008).box((bw, 0.02, bh), (-0.35, y1 - 0.052, bz), grain("board_green", (0.016, 0.045, 0.034), (0.050, 0.095, 0.076), scale=1.4, axis=(1, 1, 2.5), bump=0.03, rough=0.8)).box((bw, 0.10, 0.025), (-0.35, y1 - 0.09, bz - bh / 2 - 0.075), wood, 0.006)
    mx = Matrix.Translation((-0.35, y1 - 0.0635, bz))
    if chart:
        chart(k, mx)
    else:                                                                          # ba đường ném ở ba góc, mặt đất, mũi tên, vài nét tính tay mờ
        k.tube([(-1.85, 0, -0.42), (1.75, 0, -0.42)], 0.0045, chalk, n=5, mx=mx)
        for a, m in ((25, chalk), (43, col("chalk_yellow", (0.85, 0.58, 0.12), rough=1.0)), (65, chalk)):
            t, v2 = math.radians(a), 3.05
            rng = v2 * math.sin(2 * t)
            k.tube([(-1.7 + rng * u, 0.0008 * math.sin(u * 40), -0.42 + rng * u * math.tan(t) - (rng * u) ** 2 / (2 * v2 * math.cos(t) ** 2) * 1.0) for u in np.linspace(0, 1, 40)], 0.0045 if a == 43 else 0.0035, m, n=5, mx=mx)
        k.tube([(-1.7 + 0.42 * math.cos(q), 0, -0.42 + 0.42 * math.sin(q)) for q in np.linspace(0, math.radians(43), 14)], 0.003, chalk, n=4, mx=mx)
        for i in range(13):
            k.tube([(-1.7 + 0.28 * i, 0, -0.45), (-1.7 + 0.28 * i, 0, -0.42)], 0.0025, chalk, n=4, mx=mx)
        k.tube([(1.15, 0, 0.18), (1.15, 0, 0.52), (1.13, 0, 0.47)], 0.0035, chalk, n=4, mx=mx).tube([(1.15, 0, 0.52), (1.17, 0, 0.47)], 0.0035, chalk, n=4, mx=mx).tube([(1.15, 0, 0.18), (1.60, 0, 0.18), (1.55, 0, 0.20)], 0.0035, chalk, n=4, mx=mx)
        k.tube([(1.15 + 0.34 * u, 0, 0.18 + 0.27 * u) for u in (0, 1)], 0.0045, col("chalk_yellow", (0.85, 0.58, 0.12)), n=4, mx=mx)
    rnd = R.rng(3)
    for i in range(5):
        k.lathe([(0, 0), (0.005, 0), (0.005, 0.05 + 0.01 * (i % 3)), (0, 0.05 + 0.01 * (i % 3))], chalk if i != 2 else col("chalk_yellow", (0.85, 0.58, 0.12)), (-1.2 + 0.11 * i, y1 - 0.10, bz - bh / 2 - 0.057), "X", 10)
    k.box((0.13, 0.05, 0.035), (0.6, y1 - 0.095, bz - bh / 2 - 0.045), wood, 0.004).box((0.13, 0.05, 0.018), (0.6, y1 - 0.095, bz - bh / 2 - 0.025), fabric("eraser", (0.10, 0.10, 0.11), 400), 0.004)
    dx, dy = 1.75, 0.75                                                            # bàn giáo viên
    k.box((1.55, 0.75, 0.045), (dx, dy, 0.74), wood, 0.008).box((1.45, 0.03, 0.52), (dx, dy - 0.30, 0.46), wood, 0.004)
    for s in (-1, 1):
        k.box((0.40, 0.62, 0.66), (dx + s * 0.53, dy + 0.02, 0.385), wood, 0.006)
    books(k, dx + 0.36, dx + 0.70, dy + 0.18, 0.762, 11)
    k.box((0.21, 0.297, 0.03), (dx + 0.05, dy + 0.02, 0.778), col("sheet", (0.72, 0.70, 0.64), rough=0.85), 0.001, (0, 0, 0.15))
    c = Vector((dx - 0.62, dy + 0.18, 0.7625))                                       # địa cầu
    k.lathe([(0, 0), (0.075, 0), (0.078, 0.008), (0.02, 0.022), (0.010, 0.05)], col("brass", (0.55, 0.38, 0.16), rough=0.3, metal=1.0), c, n=32).tube([c + Vector((0.135 * math.sin(a), 0, 0.185 - 0.135 * math.cos(a))) for a in np.linspace(0, math.pi, 24)], 0.004, col("brass", (0.55, 0.38, 0.16)), n=6)
    k.ball(c + Vector((0, 0, 0.185)), 0.122, grain("globe_map", (0.04, 0.16, 0.24), (0.46, 0.38, 0.20), scale=1.1, bump=0, rough=0.35, coat=0.4), 40)
    desk = Kit().box((1.15, 0.48, 0.028), (0, 0, 0.72), wood, 0.006).box((1.05, 0.36, 0.10), (0, 0.02, 0.655), col("desk_grey", (0.24, 0.25, 0.26), rough=0.5), 0.006)   # bàn học sinh
    for sx in (-1, 1):
        for sy in (-1, 1):
            desk.tube([(sx * 0.52, sy * 0.19, 0.70), (sx * 0.52, sy * 0.21, 0)], 0.014, blk)
        desk.box((0.40, 0.38, 0.022), (sx * 0.28, -0.52, 0.44), wood, 0.008).box((0.40, 0.018, 0.20), (sx * 0.28, -0.73, 0.74), wood, 0.008, (0.10, 0, 0))
        for q in (-0.17, 0.17):
            desk.tube([(sx * 0.28 + q, -0.36, 0.43), (sx * 0.28 + q, -0.34, 0)], 0.011, blk).tube([(sx * 0.28 + q, -0.74, 0.86), (sx * 0.28 + q, -0.69, 0.43), (sx * 0.28 + q, -0.72, 0)], 0.011, blk)
        desk.box((0.20, 0.27, 0.012 + 0.008 * (sx > 0)), (sx * 0.30, 0.02, 0.742), col(("cover_b", "cover_r")[sx > 0], ((0.05, 0.14, 0.24), (0.42, 0.10, 0.04))[sx > 0], rough=0.5), 0.002, (0, 0, 0.12 * sx))
    d = desk.ob("pupil_desk")
    scatter("desks", d, [(x, y, 0, rnd.uniform(-0.04, 0.04), 1) for y in (-2.6, -4.1, -5.6) for x in (-2.3, 0, 2.3)])
    for i in range(5):                                                             # tường phải: bảng ghim, tủ kính sách, mô hình
        k.box((0.34, 2.3, 0.028), (x1 - 0.18, -0.35 - 0.0, 0.12 + 0.42 * i), wood, 0.003)
        rot = Matrix.Translation((x1 - 0.17, -0.35, 0)) @ Matrix.Rotation(-math.pi / 2, 4, "Z")
        if i < 4:
            books(k, *((-1.08, 0.1), (-0.3, 1.05), (-1.08, -0.2), (0.0, 0.9))[i], 0.0, 0.135 + 0.42 * i, 13 + i, 0.18, rot)
    for y in (-1.52, 0.82):
        k.box((0.34, 0.03, 1.85), (x1 - 0.18, y, 0.92), wood, 0.003)
    k.ob("classroom_kit")
    pr = Q.protractor()
    pr.root.location = (2.28, y1 - 0.012, 1.55)
    clock = Q.wall_clock(S)
    clock.root.location = (2.9, y1 - 0.005, 2.45)
    gun = None
    if cannon:
        gun = Q.cannon("brass_cannon", elevation=30)
        gun.root.scale = (0.13,) * 3
        gun.root.location, gun.root.rotation_mode, gun.root.rotation_euler = (dx - 0.20, dy - 0.10, 0.7625), "XYZ", (0, 0, -1.05)
    warm = {"morning": (1.0, 0.76, 0.50), "evening": (1.0, 0.60, 0.32)}.get(time, (1.0, 0.92, 0.80))
    sunlight((-124, 32 if time == "day" else 16), 5.6, warm, 0.9)
    for y in (-5.1, -2.4, 0.3):
        _lit((x0 + 0.1, y, 1.85), (0, y * 0.6, 0.9), 85, (0.92, 0.95, 1.0), 2.1, 1.7)
    soft((1.8, -4.4, 2.6), (0, 0, 1.2), 75, (1.0, 0.91, 0.80), 2.4)
    dust(S, (5, 6, 2.6), 110, (0.012, 0.012, 0.012), (-0.8, -1.2, 1.5), 0.0016, (1.0, 0.90, 0.70), 1.3)
    return NS(board=Vector((-0.35, y1 - 0.0635, bz)), desk=Vector((dx, dy, 0.7625)), cannon=gun, protractor=pr)


# ================================================================ phòng sáng chế Bern, 1907
def patent_office(S, time="day"):
    """Phòng làm việc của Sở Sáng chế, 1907: bàn gỗ lớn cạnh cửa sổ mở rộng nhìn ra mái ngói dốc của phố cổ, đồng hồ quả lắc, kệ hồ sơ, bản vẽ cuộn, đèn chụp xanh, giá áo.

    Gốc: chỗ ngồi/đứng của nhân viên, mặt về −y, bàn ở phía trước-phải của người (mặt bàn cao 0.78, .desk). Cửa sổ .window ở tường sau lệch trái. .roof = sống mái đối diện (nơi có thể đặt người thợ lợp mái)."""
    even = time == "evening"
    begin(S, far=600.0, exposure=0.22)
    sun = (-30, 12) if even else (-34, 38)
    dome(S, sun=sun, nishita=0.10, air=(0.78, 0.58, 0.46) if even else (0.72, 0.76, 0.80), sunny=(2.3, 1.3, 0.7) if even else (1.5, 1.4, 1.2), clouds=0.45, lit=(1.4, 1.2, 1.0))
    x0, x1, y0, y1, h = -2.7, 2.7, -4.4, 2.2, 3.3
    pap, wood = grain("paper_wall", (0.26, 0.25, 0.17), (0.36, 0.345, 0.24), scale=3, axis=(12, 12, 0.2), bump=0.0, rough=0.85), grain("mahogany", (0.060, 0.024, 0.011), (0.20, 0.092, 0.040), scale=4, axis=(1, 8, 8), bump=0.08, dist=0.001, rough=0.32, coat=0.5)
    shell(S, x0, x1, y0, y1, h, pap, planks("old_floor", (0.13, 0.072, 0.034), (0.27, 0.165, 0.085), width=0.20), windows=[("N", -1.75, -0.25, 0.85, 2.75, 2, 1), ("N", 0.75, 2.0, 0.85, 2.75, 2, 1)], doors=[("S", 0.6, 1.6, 2.3)], skirting=wood, frame=col("sash", (0.52, 0.50, 0.44), rough=0.55), sill=wood)
    k = Kit()
    for side_, ln in (("N", x1 - x0), ("E", y1 - y0), ("W", y1 - y0)):                 # lambri gỗ cao 0.8 m
        t = {"N": Matrix.Translation((x0, y1, 0)), "E": Matrix.Translation((x1, y1, 0)) @ Matrix.Rotation(-math.pi / 2, 4, "Z"), "W": Matrix.Translation((x0, y0, 0)) @ Matrix.Rotation(math.pi / 2, 4, "Z")}[side_]
        k.box((ln, 0.022, 0.80), (ln / 2, -0.011, 0.40), wood, mx=t).box((ln, 0.05, 0.04), (ln / 2, -0.025, 0.82), wood, 0.012, mx=t)
        for i in range(int(ln / 0.55)):
            k.box((0.42, 0.012, 0.50), (0.29 + 0.55 * i, -0.026, 0.42), wood, 0.010, mx=t)
    dx, dy = 1.02, -0.35                                                          # bàn lớn: mặt da, ngăn kéo hai bên
    k.box((1.70, 0.92, 0.05), (dx, dy, 0.755), wood, 0.012).box((1.42, 0.66, 0.003), (dx, dy, 0.7805), col("desk_leather", (0.030, 0.062, 0.034), rough=0.45, noise=0.2, scale=120), 0.001)
    for s in (-1, 1):
        k.box((0.44, 0.80, 0.68), (dx + s * 0.58, dy, 0.39), wood, 0.008)
        for i in range(3):
            for e in (-1, 1):
                k.box((0.38, 0.016, 0.19), (dx + s * 0.58, dy + e * 0.402, 0.19 + 0.215 * i), wood, 0.006).ball((dx + s * 0.58, dy + e * 0.420, 0.19 + 0.215 * i), 0.012, col("brass", (0.55, 0.38, 0.16), rough=0.3, metal=1.0), 12)
    sh, ink = col("old_paper", (0.62, 0.55, 0.40), rough=0.9, noise=0.12, scale=30), col("old_ink", (0.030, 0.028, 0.040), rough=0.8)
    rnd = R.rng(19)
    for i in range(7):                                                             # hồ sơ, bản vẽ bánh răng, bút sắt, lọ mực
        x, y, a = dx + rnd.uniform(-0.55, 0.45), dy + rnd.uniform(-0.25, 0.25), rnd.uniform(-0.4, 0.4)
        t = Matrix.Translation((x, y, 0.7825 + 0.0016 * i)) @ Matrix.Rotation(a, 4, "Z")
        k.box((0.21, 0.30, 0.0012), (0, 0, 0), sh, mx=t)
        if i % 2:
            for r in (0.03, 0.055):
                k.tube([(r * math.cos(q), 0.05 + r * math.sin(q), 0.0010) for q in np.linspace(0, math.tau, 25)], 0.0005, ink, n=3, mx=t)
        for j in range(8):
            k.box((0.15 - 0.03 * (j % 3 == 2), 0.0012, 0.0002), (-0.01, -0.02 - 0.014 * j, 0.0008), ink, mx=t)
    k.lathe([(0, 0), (0.026, 0), (0.028, 0.006), (0.024, 0.034), (0.012, 0.040), (0.013, 0.050), (0.009, 0.050)], Q.glass("ink_glass", (0.30, 0.36, 0.42)), (dx + 0.30, dy + 0.28, 0.7825), n=28).tube([(dx + 0.05, dy - 0.04, 0.796), (dx + 0.20, dy + 0.05, 0.800)], 0.0042, wood, n=8, radii=[0.4, 1.0])
    for lv in range(6):                                                            # tủ hồ sơ sát tường trái: ngăn đầy bìa buộc dây
        z = 0.10 + 0.43 * lv
        k.box((0.36, 2.7, 0.03), (x0 + 0.20, -0.75, z), wood, 0.004)
        if lv < 5:
            y = -2.05
            while y < 0.50:
                w, hh = rnd.uniform(0.035, 0.085), rnd.uniform(0.28, 0.36)
                k.box((0.26, w - 0.004, hh), (x0 + 0.18, y + w / 2, z + 0.016 + hh / 2), rnd.choice((col("folder1", (0.36, 0.24, 0.12), rough=0.9), col("folder2", (0.20, 0.14, 0.09), rough=0.9), col("folder3", (0.45, 0.36, 0.22), rough=0.9), col("folder4", (0.12, 0.15, 0.13), rough=0.9))), 0.003, (0, 0, 0)).box((0.004, w * 0.5, 0.05), (x0 + 0.312, y + w / 2, z + hh * 0.62), sh)
                y += w
    for y in (-2.12, -0.75, 0.62):
        k.box((0.37, 0.035, 2.35), (x0 + 0.20, y, 1.18), wood, 0.004)
    k.lathe([(0, 0), (0.12, 0), (0.13, 0.02), (0.13, 0.42), (0.12, 0.42), (0.12, 0.03)], wood, (2.35, 1.75, 0), n=28)
    for i in range(6):
        a = i * 1.05
        k.tube([(2.35 + 0.05 * math.cos(a), 1.75 + 0.05 * math.sin(a), 0.04), (2.35 + 0.12 * math.cos(a), 1.75 + 0.12 * math.sin(a), 0.80 + 0.04 * (i % 3))], 0.022, sh, n=14)
    k.tube([(2.40, -1.9, 0.02), (2.40, -1.9, 1.85)], 0.022, wood, n=14)              # giá áo, áo choàng, mũ quả dưa
    for i in range(4):
        a = i * math.pi / 2 + 0.4
        k.tube([(2.40, -1.9, 0.30), (2.40 + 0.18 * math.cos(a), -1.9 + 0.18 * math.sin(a), 0.16), (2.40 + 0.26 * math.cos(a), -1.9 + 0.26 * math.sin(a), 0.0)], 0.013, wood, res=5).tube([(2.40, -1.9, 1.70), (2.40 + 0.13 * math.cos(a), -1.9 + 0.13 * math.sin(a), 1.74), (2.40 + 0.17 * math.cos(a), -1.9 + 0.17 * math.sin(a), 1.84)], 0.010, wood, res=5)
    felt = col("felt", (0.014, 0.013, 0.013), rough=0.95)
    k.lathe([(0.145, 0.0), (0.150, 0.012), (0.105, 0.006), (0.100, 0.07), (0.075, 0.115), (0, 0.128)], felt, (2.40, -1.9, 1.84), n=36)
    k.grid([[(2.28 + 0.10 * w * math.cos(q), -1.86 + 0.20 * w * math.sin(q), 1.72 - 1.05 * v) for q in np.linspace(0, math.tau, 40, endpoint=False) for w in (max(0.12, min(1, 0.3 + v * 4)) * (1 + 0.10 * math.sin(q * 6 + v * 2)),)] for v in np.linspace(0, 1, 14)], fabric("overcoat", (0.035, 0.030, 0.026), 600), wrap=True)
    k.ob("office")
    ch = Kit().box((0.46, 0.44, 0.035), (0, 0, 0.455), wood, 0.012)                  # ghế gỗ cong (sau lưng gốc)
    for sx in (-1, 1):
        ch.tube([(sx * 0.20, -0.19, 0.45), (sx * 0.215, -0.21, 0)], 0.016, wood, n=10).tube([(sx * 0.19, 0.20, 0), (sx * 0.20, 0.19, 0.45), (sx * 0.19, 0.26, 0.92)], 0.016, wood, n=10, res=4)
    for z in (0.60, 0.75, 0.90):
        ch.tube([(-0.19, 0.20 + 0.14 * (z - 0.45), z), (0, 0.235 + 0.14 * (z - 0.45), z + 0.01), (0.19, 0.20 + 0.14 * (z - 0.45), z)], 0.014, wood, n=8, res=5)
    chair = ch.ob("chair", None, (0.05, 0.75, 0))
    chair.rotation_euler = (0, 0, -0.35)
    clock = Q.wall_clock(S, style="1907", start=15 * 3600 + 540)
    clock.root.location = (0.25, y1 - 0.004, 2.15)
    lamp = Q.lamp_desk(style="1907", on=even)
    lamp.root.location = (dx - 0.58, dy + 0.28, 0.78)
    k = Kit()                                                                      # phố cổ: mái ngói dốc, ống khói, cửa mái, tháp
    tile = tiles("roof_tiles", (0.30, 0.105, 0.055), (0.13, 0.045, 0.028), (0.18, 0.16), 0.75, 0.5)
    stone = grain("bern_stone", (0.26, 0.27, 0.22), (0.40, 0.41, 0.34), scale=3, bump=0.3, dist=0.01, rough=0.9)
    sash = col("sash", (0.52, 0.50, 0.44), rough=0.55)
    for x, y, w, ridge in ((-7.5, 10.5, 7.5, 5.8), (0.0, 10.0, 7.4, 6.6), (7.8, 10.8, 8.0, 5.6), (-13, 22, 10, 9.0), (-2.0, 24, 11, 8.6), (10, 23, 11, 9.6)):
        ridge -= 1.9                                                               # hạ dãy nhà để thấy trời trên sống mái
        z0 = ridge - 5.4
        k.box((w, 6.2, 14), (x, y + 3.1, z0 - 7.0), stone)
        k.grid([[(x - w / 2 - 0.3, y - 0.45, z0 - 0.25), (x + w / 2 + 0.3, y - 0.45, z0 - 0.25)], [(x - w / 2 - 0.3, y + 3.1, ridge), (x + w / 2 + 0.3, y + 3.1, ridge)], [(x - w / 2 - 0.3, y + 6.6, z0 - 0.25), (x + w / 2 + 0.3, y + 6.6, z0 - 0.25)]], tile, smooth=False)
        for s in (-1, 1):
            k.add([(x + s * w / 2, y, z0), (x + s * w / 2, y + 6.2, z0), (x + s * w / 2, y + 3.1, ridge - 0.1)], [(0, 1, 2)], stone, False)
        k.box((0.75, 0.6, 2.0), (x + w * 0.28, y + 2.4, ridge + 0.2), grain("chimney", (0.24, 0.10, 0.06), (0.36, 0.17, 0.10), scale=10, bump=0.6, dist=0.005, rough=0.95), 0.02).box((0.90, 0.75, 0.12), (x + w * 0.28, y + 2.4, ridge + 1.2), stone, 0.02)
        for q in (-0.22, 0.10):                                                    # cửa sổ mái
            cx, cz = x + w * q, z0 + 1.5
            cy = y - 0.45 + 3.55 * (1.75 / 5.65)
            k.box((0.95, 1.1, 1.05), (cx, cy + 0.32, cz + 0.45), stone, 0.01).box((0.62, 0.05, 0.72), (cx, cy - 0.245, cz + 0.45), sash, 0.01).box((0.52, 0.05, 0.62), (cx, cy - 0.26, cz + 0.45), col("pane_dark", (0.03, 0.04, 0.05), rough=0.05, coat=1.0))
            for s in (-1, 1):
                k.box((0.80, 1.35, 0.06), (cx + s * 0.29, cy + 0.27, cz + 1.18), tile, 0.0, (0, s * 0.72, 0))
    k.box((3.4, 3.4, 16), (4.5, 40, 6), stone, 0.05).lathe([(3.1, 0), (2.2, 1.6), (0.9, 5.2), (0, 11.0)], col("copper", (0.10, 0.23, 0.18), rough=0.6), (4.5, 40, 14), n=8, smooth=False)
    k.ob("old_town")
    sunlight(sun, 5.2, (1.0, 0.86, 0.64) if not even else (1.0, 0.60, 0.32), 0.8)
    _lit((-1.0, y1 - 0.1, 1.8), (0, 0, 0.9), 120, (0.90, 0.95, 1.0), 1.5, 1.8)
    _lit((1.4, y1 - 0.1, 1.8), (0.6, 0, 0.9), 75, (0.90, 0.95, 1.0), 1.2, 1.8)
    if even:
        _lit((dx - 0.58, dy + 0.28, 1.12), (dx - 0.4, dy, 0.7), 14, (1.0, 0.74, 0.44), 0.15, shape="DISK")
    soft((-1.6, -3.4, 2.4), (0, 0, 1.1), 48, (1.0, 0.86, 0.68), 2.0)
    haze(S, 18, 160)
    dust(S, (4, 5, 2.8), 130, (0.010, 0.012, 0.010), (-0.3, 0, 1.6), 0.0016, (1.0, 0.86, 0.60), 1.5)
    return NS(desk=Vector((dx, dy, 0.7825)), window=Vector((-1.0, y1, 1.8)), chair=chair, seat=Vector((0.05, 0.72, 0.475)), clock=clock, roof=Vector((0.0, 13.1, 4.7)))


# ================================================================ phòng làm việc của bác sĩ phẫu thuật, 1960
def surgeon_office(S, time="evening"):
    """Phòng làm việc của bác sĩ phẫu thuật năm 1960: bàn gỗ óc chó ở giữa, ghế da, nắng xuyên rèm lá sách thành vệt, điện thoại quay số, tủ hồ sơ thép, kệ sách, đèn xem phim X-quang.

    Người ngồi SAU bàn, mặt về −y: .seat = (0, 0.62, 0.47); mặt bàn .desk = (0, −0.10, 0.76), sâu 0.85 m. .phone = điện thoại, .lightbox = hộp đèn X-quang trên tường phải."""
    begin(S, far=200.0, exposure=0.25)
    S.sky((0.60, 0.50, 0.40), 1.2)
    x0, x1, y0, y1, h = -2.7, 2.8, -4.2, 2.3, 2.85
    wal, wood = plaster("office_wall", (0.33, 0.36, 0.29)), grain("walnut", (0.090, 0.046, 0.022), (0.26, 0.145, 0.070), scale=3.6, axis=(0.7, 9, 9), bump=0.06, dist=0.0008, rough=0.34, coat=0.4)
    shell(S, x0, x1, y0, y1, h, wal, tiles("lino", (0.30, 0.27, 0.21), (0.17, 0.16, 0.135), (0.30, 0.30), 0.35, 0.0), windows=[("N", -1.9, 0.0, 0.95, 2.45, 2, 0)], doors=[("S", 0.8, 1.7, 2.1)], skirting=wood, sill=wood, frame=col("sash_cream", (0.50, 0.47, 0.38), rough=0.5))
    k, st, green = Kit(), col("steel", (0.50, 0.50, 0.505), rough=0.30, metal=1.0), col("cabinet_green", (0.115, 0.145, 0.115), rough=0.45, metal=0.3)
    slat = col("blind", (0.56, 0.53, 0.44), rough=0.45)
    for i in range(34):                                                            # rèm lá sách nhôm
        k.box((1.96, 0.045, 0.0012), (-0.95, y1 - 0.045, 0.97 + 0.0445 * i), slat, 0, (0.62, 0, 0))
    for x in (-1.65, -0.95, -0.25):
        k.tube([(x, y1 - 0.07, 0.95), (x, y1 - 0.07, 2.48)], 0.0014, slat, n=4)
    k.box((2.0, 0.06, 0.05), (-0.95, y1 - 0.045, 2.50), slat, 0.006)
    k.box((1.75, 0.85, 0.045), (0, -0.10, 0.738), wood, 0.010).box((1.60, 0.025, 0.50), (0, -0.42, 0.46), wood, 0.004)
    for s in (-1, 1):
        k.box((0.42, 0.70, 0.62), (s * 0.60, -0.08, 0.40), wood, 0.006)
        for q in (-0.36, 0.22):
            k.tube([(s * 0.76, q, 0.10), (s * 0.78, q, 0)], 0.016, st)
        for i in range(3):
            k.box((0.37, 0.014, 0.18), (s * 0.60, 0.276, 0.19 + 0.20 * i), wood, 0.004).tube([(s * 0.60 - 0.05, 0.292, 0.19 + 0.20 * i), (s * 0.60 + 0.05, 0.292, 0.19 + 0.20 * i)], 0.005, st)
    k.box((0.62, 0.44, 0.006), (0, 0.02, 0.764), col("blotter", (0.045, 0.080, 0.055), rough=0.9), 0.002).box((0.22, 0.31, 0.012), (-0.04, 0.03, 0.773), col("old_paper", (0.62, 0.55, 0.40), rough=0.9, noise=0.12, scale=30), 0.001, (0, 0, 0.08))
    for j in range(9):
        k.box((0.16 - 0.03 * (j % 4 == 3), 0.0014, 0.0003), (-0.04, 0.13 - 0.022 * j, 0.7793), col("old_ink", (0.030, 0.028, 0.040), rough=0.8), 0, (0, 0, 0.08))
    k.tube([(0.10, 0.00, 0.777), (0.20, 0.10, 0.779)], 0.0045, col("pen_black", (0.01, 0.01, 0.011), rough=0.15, coat=1.0), n=10).tube([(0.185, 0.085, 0.779), (0.20, 0.10, 0.779)], 0.0048, col("brass", (0.55, 0.38, 0.16), rough=0.3, metal=1.0), n=10)
    books(k, -0.78, -0.52, 0.10, 0.762, 21, 0.16)
    lea = grain("chair_leather", (0.060, 0.020, 0.012), (0.13, 0.048, 0.026), scale=70, bump=0.5, dist=0.0015, rough=0.38, coat=0.3)                                    # ghế da xoay
    k.box((0.54, 0.52, 0.12), (0, 0.70, 0.42), lea, 0.045).box((0.52, 0.11, 0.66), (0, 1.00, 0.82), lea, 0.045, (-0.10, 0, 0)).tube([(0, 0.72, 0.36), (0, 0.72, 0.10)], 0.028, st)
    for i in range(3):
        for j in range(3):
            k.ball((-0.15 + 0.15 * i, 0.938 + 0.017 * j, 0.66 + 0.16 * j), 0.009, lea, 10)
    for s in (-1, 1):
        k.box((0.06, 0.40, 0.045), (s * 0.30, 0.72, 0.64), lea, 0.02).tube([(s * 0.30, 0.60, 0.62), (s * 0.29, 0.66, 0.42)], 0.012, st).tube([(s * 0.30, 0.86, 0.62), (s * 0.29, 0.80, 0.42)], 0.012, st)
    for i in range(5):
        a = i * 1.257
        k.tube([(0, 0.72, 0.12), (0.29 * math.cos(a), 0.72 + 0.29 * math.sin(a), 0.055)], 0.017, st).ball((0.29 * math.cos(a), 0.72 + 0.29 * math.sin(a), 0.028), 0.028, col("caster", (0.02, 0.02, 0.02), rough=0.5), 12)
    for i in range(2):                                                             # tủ hồ sơ thép, trên có bàn tay gỗ của hoạ sĩ
        x = 1.05 + 0.50 * i
        k.box((0.47, 0.62, 1.34), (x, y1 - 0.33, 0.67), green, 0.012)
        for j in range(4):
            k.box((0.43, 0.012, 0.31), (x, y1 - 0.645, 0.18 + 0.327 * j), green, 0.005).tube([(x - 0.06, y1 - 0.655, 0.20 + 0.327 * j), (x - 0.05, y1 - 0.675, 0.20 + 0.327 * j), (x + 0.05, y1 - 0.675, 0.20 + 0.327 * j), (x + 0.06, y1 - 0.655, 0.20 + 0.327 * j)], 0.006, st).box((0.09, 0.004, 0.035), (x, y1 - 0.653, 0.27 + 0.327 * j), col("old_paper", (0.62, 0.55, 0.40)))
    books(k, 0.86, 1.40, y1 - 0.30, 1.342, 31, 0.19)
    hand, wx, wz = oak("artist_hand", (0.34, 0.22, 0.11), (0.52, 0.37, 0.21), "Z"), 1.62, 1.34                                                                              # bàn tay gỗ có khớp
    k.lathe([(0, 0), (0.05, 0), (0.05, 0.014), (0.022, 0.02), (0.020, 0.07)], hand, (wx, y1 - 0.32, wz), n=24).box((0.075, 0.030, 0.085), (wx, y1 - 0.32, wz + 0.11), hand, 0.013)
    for i, (dx, l0) in enumerate(((-0.030, 0.030), (-0.010, 0.036), (0.010, 0.034), (0.030, 0.026))):
        p, a = Vector((wx + dx, y1 - 0.32, wz + 0.156)), 0.0
        for q in (1.0, 0.75, 0.6):
            a += 0.10 + 0.05 * i
            n_ = p + Vector((dx * 0.10, -math.sin(a), math.cos(a))) * l0 * q
            k.tube([p, n_], 0.0072, hand, n=10, radii=[1.0, 0.85]).ball(p, 0.0078, hand, 10)
            p = n_
    k.tube([(wx - 0.036, y1 - 0.32, wz + 0.09), (wx - 0.060, y1 - 0.335, wz + 0.12), (wx - 0.066, y1 - 0.35, wz + 0.155)], 0.0085, hand, n=10, res=3)
    for i in range(3):                                                             # bằng khen trơn đóng khung
        x, z, w, hh = 0.55 + 0.48 * i, 1.98 + 0.05 * (i % 2), 0.36, 0.28
        k.box((w, 0.022, hh), (x, y1 - 0.011, z), wood, 0.004).box((w - 0.04, 0.024, hh - 0.04), (x, y1 - 0.012, z), col("old_paper", (0.62, 0.55, 0.40))).lathe([(0.018, -0.0005), (0, -0.0008)], col("seal_red", (0.45, 0.03, 0.02), rough=0.5), (x + 0.09, y1 - 0.024, z - 0.07), "Y", 20)
        for j in range(4):
            k.box((0.18 - 0.04 * (j % 2), 0.0005, 0.004), (x, y1 - 0.0243, z + 0.06 - 0.022 * j), col("old_ink", (0.030, 0.028, 0.040)))
    k.box((0.10, 0.92, 0.50), (x1 - 0.06, 0.35, 1.55), green, 0.01).box((0.012, 0.84, 0.42), (x1 - 0.116, 0.35, 1.55), col("lightbox", (0.80, 0.90, 1.0), glow=1.5))   # hộp đèn X-quang, phim bàn tay
    for y in (0.14, 0.56):
        k.box((0.003, 0.34, 0.40), (x1 - 0.124, y, 1.55), col("film_dark", (0.012, 0.016, 0.022), rough=0.15, glow=0.0))
        bone = col("film_bone", (0.55, 0.66, 0.78), glow=0.7)
        for i in range(5):
            a = -0.55 + 0.27 * i
            for q0, q1 in ((0.0, 0.075), (0.085, 0.125), (0.132, 0.155), (0.161, 0.178)):
                k.tube([(x1 - 0.127, y + q * math.sin(a), 1.47 + q * math.cos(a)) for q in (q0 + 0.01, q1 + 0.01)], 0.0052, bone, n=5)
    k.ob("office")
    ph = Q.telephone()
    ph.root.location, ph.root.rotation_mode, ph.root.rotation_euler = (0.58, 0.05, 0.7605), "XYZ", (0, 0, -0.35 + math.pi)
    lamp = Q.lamp_desk(style="1907", on=time != "day")
    lamp.root.location = (-0.52, -0.22, 0.7605)
    clock = Q.wall_clock(S)
    clock.root.location = (-2.25, y1 - 0.004, 2.15)
    sunlight((-16, 24), 7.0, (1.0, 0.70, 0.40) if time != "day" else (1.0, 0.90, 0.74), 0.35)
    _lit((-0.95, y1 - 0.12, 1.7), (0, 0, 0.9), 30, (1.0, 0.82, 0.60), 1.8, 1.4)
    _lit((-0.52, -0.22, 1.10), (-0.4, 0.0, 0.7), 12, (1.0, 0.76, 0.46), 0.14, shape="DISK")
    _lit((x1 - 0.16, 0.35, 1.55), (0, 0.3, 1.1), 9, (0.80, 0.90, 1.0), 0.8, 0.4)
    soft((-1.5, -3.2, 2.2), (0, 0.4, 1.1), 40, (1.0, 0.84, 0.64), 1.7)
    dust(S, (4, 4.5, 2.4), 150, (0.010, 0.012, 0.010), (-0.4, 0.6, 1.4), 0.0015, (1.0, 0.82, 0.55), 1.6)
    return NS(seat=Vector((0, 0.66, 0.48)), desk=Vector((0, -0.10, 0.7605)), phone=ph, lightbox=Vector((x1 - 0.12, 0.35, 1.55)))

