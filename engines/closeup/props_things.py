"""Đồ dùng đời nay (búa cán cao su, cốc thuỷ tinh, cốc giấy, bình thép, đồng hồ thông minh, tai nghe, laptop, lịch…) và đồ theo thời kỳ (D-057). Dùng qua `props`."""
import math
from types import SimpleNamespace as NS

import bmesh
import numpy as np
import rig as R
from mathutils import Matrix, Vector
from props_home import steam
from props_kit import _sq, col, empty, fabric, glass, grain, Kit, mat, pchip, put, shared
from props_ride import roll


def hammer(name="hammer", kind="claw"):
    """Búa dài 33 cm. Gốc: chỗ nắm trên cán; đầu búa ở +z, mặt đập hướng −x. kind = "claw" (cán cao su, đầu thép rèn, móng nhổ đinh) | "moon" (búa nhôm mỏ nhọn 1971)."""
    def claw(n):
        k, st, rub, acc = Kit(), grain("forged", (0.20, 0.20, 0.205), (0.42, 0.42, 0.43), scale=55, axis=(1, 1, 0.3), bump=0.25, dist=0.0006, rough=0.30, metal=1.0), grain("grip_rubber", (0.014, 0.014, 0.015), (0.030, 0.030, 0.032), scale=420, bump=0.5, dist=0.0006, rough=0.75), col("grip_accent", (0.55, 0.13, 0.015), rough=0.55)
        z, w = np.linspace(-0.098, 0.082, 46), pchip([-0.098, -0.090, -0.055, 0.0, 0.045, 0.075, 0.082], [0.0135, 0.0185, 0.0150, 0.0168, 0.0145, 0.0155, 0.0115])
        ring = lambda q, rib=0.0: [((float(w(q)) + rib) * 1.12 * _sq(math.cos(a), 2.6), (float(w(q)) + rib) * 0.80 * _sq(math.sin(a), 2.6), q) for a in np.linspace(0, math.tau, 28, endpoint=False)]
        k.grid([ring(q, -0.0011 if 14 < i < 38 and i % 3 == 0 else 0.0) for i, q in enumerate(z)], lambda c, _i, _j: acc if abs(c[1]) > 0.0098 and -0.075 < c[2] < 0.060 else rub, wrap=True)
        k.add(ring(-0.098), [tuple(range(28))[::-1]], rub).tube([(0, 0, 0.078), (0, 0, 0.13), (0, 0, 0.195)], 0.0098, st, n=16, radii=[1.0, 0.86, 1.05])
        h = 0.212                                                                  # đầu búa: mặt đập, cổ, má, hai móng cong
        k.lathe([(0, -0.062), (0.0135, -0.062), (0.0152, -0.0605), (0.0152, -0.047), (0.0135, -0.044), (0.0100, -0.034), (0.0108, -0.018), (0.0140, -0.012)], st, (0, 0, h), "X", 32)
        k.box((0.034, 0.026, 0.034), (0, 0, h - 0.002), st, 0.006).box((0.022, 0.0268, 0.020), (0, 0, h - 0.002), col("forged_mark", (0.10, 0.10, 0.105), rough=0.5, metal=1.0), 0.004)
        for s in (-1, 1):
            rows = []
            for u in np.linspace(0, 1, 16):
                x, y, zz, wd, th = 0.012 + 0.070 * u, s * (0.0066 + 0.0032 * u), h + 0.004 - 0.030 * u ** 2.0, 0.0058 - 0.0014 * u, 0.0095 * (1 - u) + 0.0012
                rows.append([(x + 0.4 * u * dz, y + dy, zz + dz) for dy, dz in ((-wd, -th), (wd, -th), (wd, th), (-wd, th))])
            k.grid(rows, st, wrap=True, smooth=False)
        k.lathe([(0.0032, 0), (0.0032, 0.0006), (0, 0.0006)], col("grip_hole", (0.002, 0.002, 0.002)), (0, -0.0134, -0.084), "Y", 14)
        return k.mesh(n)

    def moon(n):
        k, al, st = Kit(), grain("alu_worn", (0.34, 0.34, 0.345), (0.56, 0.56, 0.565), scale=70, axis=(1, 1, 0.12), bump=0.15, dist=0.0005, rough=0.42, metal=1.0), grain("tool_steel", (0.14, 0.14, 0.145), (0.32, 0.32, 0.33), scale=40, bump=0.4, dist=0.0008, rough=0.45, metal=1.0)
        k.tube([(0, 0, -0.115), (0, 0, 0.225)], 0.0122, al, n=22).lathe([(0, -0.119), (0.0145, -0.119), (0.0155, -0.112), (0.0122, -0.104)], al, n=22)
        for i in range(17):
            k.lathe([(0.0122, -0.0022), (0.0132, -0.0012), (0.0132, 0.0012), (0.0122, 0.0022)], al, (0, 0, -0.095 + 0.0092 * i), n=22)
        k.box((0.074, 0.032, 0.034), (-0.012, 0, 0.226), st, 0.004).lathe([(0, 0.000), (0.0125, 0.0), (0.0125, 0.010), (0, 0.011)], al, (0, 0, 0.243), n=20)
        sec = lambda x, a, b, z0: [(x, -a, z0 - b), (x, a, z0 - b), (x, a, z0 + b), (x, -a, z0 + b)]
        k.grid([sec(0.022, 0.0155, 0.0165, 0.226), sec(0.060, 0.013, 0.012, 0.223), sec(0.100, 0.010, 0.0055, 0.215), sec(0.118, 0.009, 0.0008, 0.210)], st, smooth=False, wrap=True)
        return k.mesh(n)
    root = empty(name)
    return NS(root=root, body=put(f"{name}_body", shared(f"hammer_{kind}", moon if kind == "moon" else claw), root))


def bottle(color=(0.05, 0.22, 0.30), name="bottle", style="steel"):
    """Bình nước. Gốc: đáy. style = "steel" (bình giữ nhiệt sơn tĩnh điện cao 26 cm, nắp vặn có quai) | "sport" (bình bóp nhựa trong mờ cao 22 cm)."""
    k, lid, st = Kit(), col("bottle_lid", (0.02, 0.02, 0.022), rough=0.5), col("steel_brushed", (0.46, 0.46, 0.465), rough=0.32, metal=1.0)
    if style == "steel":
        b = mat(f"powder{color}", lambda n: R.solid(n, color, rough=0.62, noise=0.25, scale=900))
        k.lathe([(0, 0.0), (0.030, 0.0), (0.0345, 0.002), (0.0360, 0.006, st), (0.0362, 0.010)], st, n=48).lathe([(0.0362, 0.010), (0.0365, 0.012), (0.0365, 0.176), (0.0345, 0.192), (0.0275, 0.206), (0.0258, 0.212)], b, n=48).lathe([(0.0258, 0.212), (0.0250, 0.214), (0.0250, 0.222)], st, n=40)
        k.lathe([(0.0285, 0.219), (0.0292, 0.221), (0.0292, 0.244), (0.0275, 0.248), (0, 0.248)], lid, n=48).tube([(-0.0270, 0, 0.240), (-0.030, 0, 0.262), (-0.016, 0, 0.278), (0.016, 0, 0.278), (0.030, 0, 0.262), (0.0270, 0, 0.240)], 0.0050, lid, n=10, res=5)
        for i in range(24):
            a = i * math.tau / 24
            k.box((0.0014, 0.0024, 0.018), (0.0292 * math.cos(a), 0.0292 * math.sin(a), 0.233), lid, 0.0004, (0, 0, a))
        k.lathe([(0.0098, 0), (0.0098, -0.0004), (0, -0.0004)], st, (0, -0.0364, 0.095), "Y", 32)
    else:
        b = mat(f"squeeze{color}", lambda n: R.solid(n, color, rough=0.35, coat=0.3))
        k.lathe([(0, 0), (0.030, 0), (0.035, 0.006), (0.035, 0.075), (0.031, 0.095), (0.031, 0.115), (0.035, 0.135), (0.035, 0.160), (0.029, 0.176)], b, n=36).lathe([(0.031, 0.172), (0.031, 0.190), (0.020, 0.198), (0.010, 0.200), (0.010, 0.214), (0.006, 0.218), (0, 0.218)], lid, n=28)
    root = empty(name)
    return NS(root=root, body=k.ob(f"{name}_body", root))


def glass_mug(S=None, fill=0.72, tint=(0.050, 0.018, 0.006), hot=True, name="glass_mug"):
    """Cốc thuỷ tinh hai lớp trong suốt cao 10 cm có quai (thấy cà phê bên trong). Gốc: đáy; quai hướng −x. fill = mức đầy 0–1."""
    g, cof = glass("mug_glass", (0.94, 0.965, 0.96)), col("coffee_in", tint, rough=0.06, coat=1.0)
    k, top = Kit(), 0.012 + 0.078 * fill
    k.lathe([(0, 0), (0.036, 0), (0.0400, 0.004), (0.0410, 0.05), (0.0415, 0.098), (0.0400, 0.100), (0.0385, 0.098), (0.0375, 0.05), (0.0350, 0.012), (0, 0.010)], g, n=48).lathe([(0, 0.0112), (0.0345, 0.0132), (0.0371, 0.05 if top > 0.05 else top), (0.0378, top), (0, top)], cof, n=40)
    k.lathe([(0.0378, top), (0.0360, top + 0.0012), (0.0340, top)], col("crema", (0.36, 0.17, 0.055), rough=0.5), n=40).tube([(-0.040, 0, 0.082), (-0.066, 0, 0.082), (-0.072, 0, 0.052), (-0.062, 0, 0.026), (-0.0395, 0, 0.024)], 0.0050, g, n=12, res=6)
    root = empty(name)
    return NS(root=root, body=k.ob(f"{name}_body", root), steam=steam(S, (0, 0, top + 0.004), parent=root, name=f"steam_{name}") if S and hot else None)


def paper_cup(S=None, sleeve=(0.30, 0.19, 0.105), lid=True, name="paper_cup"):
    """Cốc giấy mang đi cao 12 cm, nắp đen, ống giấy sóng quanh thân. Gốc: đáy."""
    k, white, dark, kraft = Kit(), col("cup_paper", (0.66, 0.65, 0.61), rough=0.6), col("cup_lid", (0.018, 0.018, 0.019), rough=0.38), mat(f"kraft{sleeve}", lambda n: R.solid(n, sleeve, rough=0.9, noise=0.35, scale=260))
    k.lathe([(0, 0.004), (0.028, 0.004), (0.0285, 0.0), (0.0295, 0.0), (0.0400, 0.110), (0.0418, 0.1115), (0.0418, 0.1140), (0.0395, 0.1140)], white, n=48)
    n, r = 144, lambda z: 0.0295 + 0.0105 * z / 0.110 + 0.0012
    k.grid([[((r(z) + 0.0005 * math.cos(24 * a)) * math.cos(a), (r(z) + 0.0005 * math.cos(24 * a)) * math.sin(a), z) for a in np.linspace(0, math.tau, n, endpoint=False)] for z in (0.030, 0.0305, 0.084, 0.0845)], kraft, wrap=True)
    if lid:
        k.lathe([(0.0425, 0.1085), (0.0432, 0.1100), (0.0430, 0.1165), (0.0405, 0.1180), (0.0395, 0.1260), (0.0375, 0.1275), (0.0355, 0.1262), (0.0345, 0.1195), (0, 0.1190)], dark, n=48).box((0.010, 0.0035, 0.0006), (0, -0.0366, 0.1278), col("cup_slot", (0.001, 0.001, 0.001)), 0.0002)
    root = empty(name)
    return NS(root=root, body=k.ob(f"{name}_body", root), steam=steam(S, (0, -0.036, 0.128), h=0.18, r=0.02, parent=root, name=f"steam_{name}") if S else None)


def smartwatch(name="watch", band=(0.02, 0.022, 0.026), lit=(0.10, 0.85, 0.45), wrist=0.029):
    """Đồng hồ thông minh. Gốc: tâm cổ tay, cẳng tay nằm dọc z, mặt đồng hồ ở −y. .screen: vật liệu sáng (vòng tập, vạch nhịp, không chữ)."""
    k, al, face, strap = Kit(), col("watch_case", (0.12, 0.125, 0.13), rough=0.28, metal=1.0), col("watch_glass", (0.003, 0.003, 0.004), rough=0.03, coat=1.0), mat(f"band{band}", lambda n: R.solid(n, band, rough=0.62))
    y = -wrist - 0.0045
    k.grid([[(0.0195 * _sq(math.cos(a), 4.2) * q, y + d, 0.0225 * _sq(math.sin(a), 4.2) * q) for a in np.linspace(0, math.tau, 48, endpoint=False)] for d, q in ((0.004, 0.80), (0.003, 0.96), (0, 1.0), (-0.004, 1.0), (-0.0058, 0.95))], al, wrap=True)
    k.grid([[(0.0195 * _sq(math.cos(a), 4.2) * q, y + d, 0.0225 * _sq(math.sin(a), 4.2) * q) for a in np.linspace(0, math.tau, 48, endpoint=False)] for d, q in ((-0.0058, 0.95), (-0.0066, 0.86), (-0.0068, 0.5), (-0.0068, 0.01))], face, wrap=True)
    k.lathe([(0.0032, 0), (0.0032, 0.0024), (0.0028, 0.0029), (0, 0.0029)], al, (0.0192, y - 0.001, 0.007), "X", 20).box((0.0012, 0.0025, 0.010), (0.0198, y - 0.001, -0.007), al, 0.0005)
    k.grid([[((wrist + 0.0022 + e) * math.sin(a) * 1.04, -(wrist + 0.0022 + e) * math.cos(a), z * (1 - 0.18 * (1 - math.cos(a)) / 2)) for e, z in ((-0.0009, -0.0105), (0.0011, -0.0100), (0.0011, 0.0100), (-0.0009, 0.0105), (-0.0009, -0.0105))] for a in np.linspace(0.42, math.tau - 0.42, 60)], strap)
    scr = mat(f"{name}_ui", lambda n: R.solid(n, (0.01, 0.01, 0.01), glow=2.6))
    scr.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (*lit, 1)
    scr.cycles.emission_sampling = "NONE"
    for r, a1, m in ((0.0115, 5.0, scr), (0.0086, 3.6, col("watch_ui2", (1.0, 0.35, 0.10), glow=2.4))):
        k.tube([(r * math.sin(a), y - 0.0070, r * math.cos(a) + 0.003) for a in np.linspace(0, a1, 40)], 0.0009, m, n=5)
    k.box((0.016, 0.0003, 0.0016), (0, y - 0.0069, -0.0135), col("watch_ui3", (0.8, 0.85, 0.9), glow=1.6))
    root = empty(name)
    return NS(root=root, body=k.ob(f"{name}_body", root), screen=scr)


def earbud(name="earbud", side=1):
    """Một tai nghe không dây trắng. Gốc: lỗ tai; thân máy quay ra ngoài (x·side), cuống chúc xuống −z, hơi ra trước (−y)."""
    w, dark = col("bud_white", (0.70, 0.70, 0.69), rough=0.18, coat=0.8), col("bud_mesh", (0.02, 0.02, 0.02), rough=0.6)
    k = Kit().ball((side * 0.004, 0, 0), 0.0082, w, 24, (0.95, 1.0, 1.05)).ball((side * -0.004, 0.001, 0.001), 0.0058, col("bud_tip", (0.55, 0.55, 0.54), rough=0.7), 18, (1.1, 1, 1))
    k.tube([(side * 0.0070, -0.002, 0.001), (side * 0.0088, -0.004, -0.009), (side * 0.0088, -0.0065, -0.026)], 0.0031, w, n=14, res=6).box((0.0008, 0.0026, 0.007), (side * 0.0119, -0.0046, -0.012), dark, 0.0002)
    root = empty(name)
    return NS(root=root, body=k.ob(f"{name}_body", root))


def laptop(name="laptop", angle=112.0, chart=True):
    """Laptop nhôm 14 inch đang mở. Gốc: tâm mặt dưới thân máy (z = 0 là mặt bàn); người dùng ngồi phía −y, màn hình ở +y. .screen: vật liệu màn hình."""
    k, al, key, blk = Kit(), col("alu_space", (0.24, 0.245, 0.255), rough=0.36, metal=1.0), col("keycap", (0.012, 0.012, 0.013), rough=0.55), col("bezel", (0.004, 0.004, 0.005), rough=0.08, coat=1.0)
    k.box((0.312, 0.221, 0.0105), (0, 0, 0.0062), al, 0.004).box((0.272, 0.104, 0.0006), (0, 0.040, 0.01155), key, 0.0002).box((0.125, 0.078, 0.0004), (0, -0.063, 0.01155), col("trackpad", (0.20, 0.205, 0.215), rough=0.28, metal=0.9), 0.0001)
    for r in range(6):
        n, h, y = 14, 0.0155 if r else 0.0085, 0.0845 - 0.0178 * r
        for i in range(n):
            if r == 5 and 4 <= i <= 8:
                if i == 4:
                    k.box((0.090, h, 0.0016), (-0.0055, y, 0.0126), key, 0.0006)
                continue
            k.box((0.0168, h, 0.0016), (-0.1255 + 0.0193 * i, y, 0.0126), key, 0.0006)
    t = Matrix.Translation((0, 0.1085, 0.0110)) @ Matrix.Rotation(-math.radians(angle - 90), 4, "X")
    k.box((0.312, 0.0045, 0.214), (0, 0, 0.107), al, 0.002, mx=t).box((0.306, 0.0006, 0.206), (0, -0.0024, 0.108), blk, 0.0002, mx=t)
    scr = mat(f"{name}_screen", lambda n: R.solid(n, (0.01, 0.012, 0.015), glow=1.0))
    scr.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (0.045, 0.075, 0.11, 1)
    scr.cycles.emission_sampling = "NONE"
    k.box((0.298, 0.0002, 0.192), (0, -0.0029, 0.1085), scr, mx=t)
    if chart:                                                                      # cửa sổ, đường biểu đồ, khối màu: không chữ
        a, b, c = col("ui_line", (0.20, 0.85, 0.75), glow=2.4), col("ui_panel", (0.10, 0.15, 0.21), glow=0.8), col("ui_warm", (1.0, 0.48, 0.14), glow=2.0)
        k.box((0.180, 0.0002, 0.120), (-0.045, -0.0032, 0.120), b, mx=t).box((0.080, 0.0002, 0.055), (0.095, -0.0032, 0.1525), b, mx=t).box((0.080, 0.0002, 0.055), (0.095, -0.0032, 0.0875), b, mx=t)
        k.tube([(-0.128 + 0.166 * u, -0.0036, 0.095 + 0.045 * u ** 1.6 + 0.006 * math.sin(u * 19)) for u in np.linspace(0, 1, 40)], 0.0007, a, n=4, mx=t).tube([(-0.128 + 0.166 * u, -0.0036, 0.128 - 0.040 * u) for u in np.linspace(0, 1, 6)], 0.0007, c, n=4, mx=t)
        for i in range(6):
            k.box((0.007, 0.0002, 0.012 + 0.005 * (i * 5 % 7)), (0.066 + 0.0115 * i, -0.0035, 0.068 + (0.012 + 0.005 * (i * 5 % 7)) / 2), a if i % 3 else c, mx=t)
        for i in range(4):
            k.box((0.10 - 0.018 * (i % 3), 0.0002, 0.0035), (-0.085 + 0.0 * i, -0.0032, 0.044 - 0.008 * i), col("ui_text", (0.45, 0.52, 0.60), glow=0.8), mx=t)
    root = empty(name)
    return NS(root=root, body=k.ob(f"{name}_body", root), screen=scr)


def calendar(S=None, crossed=0, circle=None, name="calendar", paper=(0.78, 0.765, 0.71), rows=5):
    """Lịch treo tường 30 × 42 cm. Gốc: lỗ đinh treo ở mép trên, tờ lịch buông xuống −z, mặt hướng −y. crossed = số ô đã gạch chéo đỏ (số hoặc hàm(g), số lẻ = đang gạch); circle = ô có vòng tròn đỏ.

    Ô 0 ở góc trên trái, 7 ô một hàng. .cell(i) = tâm ô trong toạ độ gốc (để đưa bút tới)."""
    k, pg, ink, red, pic = Kit(), mat(f"cal{paper}", lambda n: R.solid(n, paper, rough=0.85, noise=0.05, scale=60)), col("cal_ink", (0.10, 0.11, 0.12), rough=0.8), col("marker_ink", (0.56, 0.012, 0.010), rough=0.45), grain("cal_photo", (0.035, 0.10, 0.13), (0.62, 0.38, 0.19), scale=2.2, axis=(1.2, 1, 4.5), bump=0, rough=0.35, coat=0.3)
    w, h, z0 = 0.30, 0.42, -0.016
    for i in range(4):                                                             # xấp tờ, mép dưới hơi cong ra
        g = [[(x, -0.0008 - 0.0007 * i - 0.010 * max(0, (v - 0.55) / 0.45) ** 2 * (0.4 + 0.2 * i), z0 - v * h) for x in (-w / 2, 0, w / 2)] for v in np.linspace(0, 1, 14)]
        k.grid(g, pg)
    dip = lambda z: -0.0036 - 0.010 * max(0, ((z0 - z) / h - 0.55) / 0.45) ** 2
    k.box((w - 0.024, 0.0006, 0.125), (0, -0.0034, z0 - 0.080), pic, 0).box((0.10, 0.0006, 0.010), (-0.088, -0.0034, z0 - 0.158), ink)
    for i in range(21):
        x = -w / 2 + 0.013 + 0.0137 * i
        k.tube([(x, 0.001, z0 - 0.010), (x, -0.0045, z0 - 0.006), (x, -0.0045, z0 + 0.003), (x, 0.001, z0 + 0.006)], 0.0009, col("cal_wire", (0.03, 0.03, 0.032), rough=0.35, metal=0.8), n=5, res=3)
    k.ball((0, -0.004, 0.0), 0.0035, col("steel", (0.50, 0.50, 0.505), rough=0.30, metal=1.0), 12).tube([(-0.02, -0.001, z0 + 0.004), (0, -0.003, 0.002), (0.02, -0.001, z0 + 0.004)], 0.0008, col("cal_wire", (0.03, 0.03, 0.032)), n=5)
    cw, ch, top = 0.0390, 0.0390, z0 - 0.180
    cell = lambda i: Vector((-3 * cw + cw * (i % 7), dip(top - ch * (i // 7 + 0.5)) - 0.0004, top - ch * (i // 7 + 0.5)))
    for r in range(rows + 1):
        z = top - ch * r
        k.box((7 * cw, 0.0004, 0.0007), (0, dip(z) - 0.0002, z), ink)
    for c in range(8):
        k.tube([(-3.5 * cw + cw * c, dip(z) - 0.0002, z) for z in np.linspace(top, top - rows * ch, 9)], 0.00035, ink, n=4)
    for i in range(7 * rows):
        q = cell(i)
        k.box((0.0035 if i < 9 else 0.0065, 0.0003, 0.0055), (q.x - 0.0135, q.y, q.z + 0.0130), ink)
    if circle is not None:
        q = cell(circle)
        k.tube([q + Vector(((0.0185 + 0.0012 * math.sin(a * 1.5)) * math.cos(a), -0.0006, (0.0170 + 0.0010 * math.cos(a * 1.3)) * math.sin(a))) for a in np.linspace(0.9, 0.9 + math.tau * 1.08, 44)], 0.0011, red, n=5)
    root = empty(name)
    body, marks, fn = k.ob(f"{name}_body", root), [], crossed if callable(crossed) else (lambda _g: crossed)
    peak = max(fn(g) for g in S.film) if S else fn(0)
    for i in range(min(7 * rows, math.ceil(peak))):                                 # mỗi dấu gạch hai nét, nét này xong tới nét kia
        q, j, pair = cell(i), 0.0016 * math.sin(i * 7.3), []
        for s in (-1, 1):
            a, b = Vector((-s * 0.0135 + j, -0.0008, 0.0135)), Vector((s * 0.0135, -0.0008, -0.0130 + j))
            pair.append(Kit().tube([(0, 0, 0), (b - a) * 0.5 + Vector((0.0006 * s, 0, 0.0008)), b - a], 0.00125, red, n=5, res=5, radii=[0.8, 1.1, 0.6]).ob(f"{name}_x", root, q + a))
        marks.append(pair)
        if S and callable(crossed):
            for n, ob in enumerate(pair):
                at = ob.location.copy()
                S.move(ob, lambda g, n=n, i=i, at=at: Matrix.Translation(at) @ Matrix.Scale(max(1e-4, min(1.0, (fn(g) - i) * 2 - n)), 4), scale=True)
    return NS(root=root, body=body, cell=cell, marks=marks)


def altimeter(S=None, metres=None, name="altimeter", wrist=0.031):
    """Đồng hồ độ cao đeo tay của người nhảy dù. Gốc: tâm cổ tay (cẳng tay dọc z), mặt ở −y. metres(g) = độ cao: 0–4000 m là một vòng; vùng dưới 1200 m sơn đỏ."""
    k, shell_, dial, ink = Kit(), col("alti_case", (0.020, 0.021, 0.023), rough=0.45), col("alti_dial", (0.74, 0.74, 0.70), rough=0.5), col("sw_ink", (0.02, 0.02, 0.02), rough=0.7)
    y = -wrist - 0.006
    k.lathe([(0, 0.006), (0.028, 0.006), (0.032, 0.002), (0.033, -0.008), (0.031, -0.0125), (0.0285, -0.0130), (0.0280, -0.0085)], shell_, (0, y, 0), "Y", 56).lathe([(0.0280, -0.0085), (0, -0.0085)], dial, (0, y, 0), "Y", 48)
    arc = lambda a0, a1, r0, r1, m, d: k.grid([[(r * math.sin(a), y - d, r * math.cos(a)) for r in (r0, r1)] for a in np.linspace(a0, a1, 24)], m)
    turn = lambda q: q / 4000 * math.radians(330)
    arc(turn(0), turn(760), 0.0150, 0.0275, col("alti_red", (0.55, 0.02, 0.012), rough=0.5), 0.0088)
    arc(turn(760), turn(1250), 0.0150, 0.0275, col("alti_yellow", (0.72, 0.46, 0.02), rough=0.5), 0.0088)
    for i in range(41):
        a, big = turn(i * 100), i % 10 == 0
        k.box((0.0014 if big else 0.0007, 0.0003, 0.0060 if big else 0.0032), (0, 0, 0.0240), ink, 0, mx=Matrix.Translation((0, y - 0.0090, 0)) @ Matrix.Rotation(a, 4, "Y"))
    k.grid([[((wrist + 0.003 + e) * math.sin(a) * 1.04, -(wrist + 0.003 + e) * math.cos(a), z) for e, z in ((-0.0012, -0.013), (0.0012, -0.0125), (0.0012, 0.0125), (-0.0012, 0.013), (-0.0012, -0.013))] for a in np.linspace(0.30, math.tau - 0.30, 50)], fabric("alti_band", (0.02, 0.02, 0.022), 900))
    root = empty(name)
    body = k.ob(f"{name}_body", root)
    hand = Kit().tube([(0, 0, -0.006), (0, 0, 0.0215)], 0.0011, ink, n=6, radii=[1.5, 0.6]).ball((0, 0, 0), 0.0028, ink, 14, (1, 0.6, 1)).ob(f"{name}_hand", root, (0, y - 0.0102, 0))
    put(f"{name}_lens", Kit().lathe([(0.0285, -0.0126), (0.02, -0.0140), (0, -0.0146)], glass("sw_glass", (0.96, 0.97, 0.97)), (0, y, 0), "Y", 40).mesh(f"{name}_lens"), root)
    if S and metres:
        roll(S, hand, lambda g: turn(metres(g)), hand.location.copy(), "Y")
    else:
        hand.rotation_mode, hand.rotation_euler = "XYZ", (0, turn(3800), 0)
    return NS(root=root, body=body, hand=hand)


def wall_clock(S=None, seconds=None, name="clock", style="modern", start=36600.0):
    """Đồng hồ treo tường đường kính 30 cm. Gốc: tâm mặt sau (áp tường), mặt hướng −y. seconds(g) = số giây cộng vào giờ start. style = "modern" (viền mảnh đen) | "1907" (khung gỗ tròn, con lắc)."""
    old = style == "1907"
    k, ink = Kit(), col("clock_ink", (0.018, 0.018, 0.018), rough=0.6)
    rim = grain("clock_wood", (0.050, 0.022, 0.010), (0.16, 0.075, 0.032), scale=16, axis=(3, 3, 0.8), bump=0.1, dist=0.001, rough=0.35, coat=0.5) if old else col("frame_black", (0.022, 0.023, 0.025), rough=0.4)
    prof = [(0.150, 0), (0.182, -0.004), (0.186, -0.018), (0.170, -0.040), (0.150, -0.046), (0.143, -0.040), (0.140, -0.020)] if old else [(0.146, 0), (0.150, -0.003), (0.150, -0.033), (0.148, -0.035), (0.143, -0.035), (0.142, -0.020)]
    k.lathe(prof, rim, axis="Y", n=72).lathe([(0.143, -0.020), (0, -0.020)], col("clock_face", (0.70, 0.66, 0.55) if old else (0.74, 0.735, 0.71), rough=0.55), axis="Y", n=64)
    for i in range(60):
        big = i % 5 == 0
        k.box((0.0060 if big and not old else 0.0045 if big else 0.0014, 0.0005, 0.024 if big else 0.008), (0, 0, 0.120 if big else 0.128), ink, 0, mx=Matrix.Translation((0, -0.0204, 0)) @ Matrix.Rotation(i * math.tau / 60, 4, "Y"))
    root, hands = empty(name), []
    if old:
        k.box((0.17, 0.085, 0.30), (0, -0.0425, -0.29), rim, 0.010).box((0.125, 0.004, 0.235), (0, -0.0855, -0.29), col("clock_void", (0.010, 0.007, 0.005), rough=0.5), 0.002)
    k.ob(f"{name}_body", root)
    for i, (ln, w, per) in enumerate(((0.074, 0.0048, 43200), (0.110, 0.0034, 3600), (0.118, 0.0011, 60))):
        m = col("clock_second", (0.60, 0.05, 0.015), rough=0.4) if i == 2 and not old else ink
        ob = Kit().box((w * 2, 0.0012, ln + 0.022), (0, 0, ln / 2 - 0.011), m, 0.0004).lathe([(0.007 - 0.0012 * i, 0.001), (0.007 - 0.0012 * i, -0.001), (0, -0.001)], m, axis="Y", n=20).ob(f"{name}_hand{i}", root, (0, -0.0235 - 0.0028 * i, 0))
        fn = lambda g, per=per: (start + (seconds(g) if seconds else g / 30)) / per * math.tau
        if S:
            roll(S, ob, fn, ob.location.copy(), "Y")
        else:
            ob.rotation_euler = (0, fn(0), 0)
        hands.append(ob)
    if old:
        brass = col("brass", (0.55, 0.38, 0.16), rough=0.3, metal=1.0)
        pen = Kit().tube([(0, 0, 0), (0, 0, -0.165)], 0.0016, brass, n=6).lathe([(0.030, 0.004), (0.031, 0), (0.030, -0.004), (0, -0.005)], brass, (0, 0, -0.180), "Y", 32).ob(f"{name}_pendulum", root, (0, -0.0905, -0.205))
        if S:
            roll(S, pen, lambda g: 0.16 * math.sin((seconds(g) if seconds else g / 30) * math.pi), pen.location.copy(), "Y")
    put(f"{name}_lens", Kit().lathe([(0.1425, -0.034), (0, -0.037)], glass("clock_glass", (0.97, 0.98, 0.98)), axis="Y", n=48).mesh(f"{name}_lens"), root)
    return NS(root=root, hands=hands)


def protractor(name="protractor", r=0.25):
    """Thước đo góc gỗ của lớp học (nửa vòng bán kính 25 cm, có tay nắm). Gốc: tâm cạnh thẳng, nửa vòng ở +z, mặt hướng −y."""
    k, wood, ink = Kit(), grain("beech", (0.34, 0.21, 0.10), (0.56, 0.39, 0.21), scale=9, axis=(0.6, 4, 6), bump=0.08, dist=0.0006, rough=0.42, coat=0.35), col("sw_ink", (0.02, 0.02, 0.02), rough=0.7)
    a = np.linspace(0, math.pi, 61)
    for y0, y1, r0, r1 in ((-0.004, -0.004, 0.62, 1.0), (0.004, 0.004, 0.62, 1.0), (-0.004, 0.004, 1.0, 1.0), (-0.004, 0.004, 0.62, 0.62)):
        k.grid([[(r * r0 * math.cos(q), y0, r * r0 * math.sin(q)), (r * r1 * math.cos(q), y1, r * r1 * math.sin(q))] for q in a], wood, smooth=False)
    k.box((2 * r, 0.008, 0.040), (0, 0, -0.018), wood, 0.002).box((0.11, 0.020, 0.018), (0, -0.018, 0.200), wood, 0.007)
    for s in (-1, 1):
        k.box((0.014, 0.016, 0.014), (s * 0.045, -0.010, 0.200), wood, 0.003)
    for i in range(181):
        q, big = math.radians(i), 0.020 if i % 10 == 0 else 0.013 if i % 5 == 0 else 0.007
        k.box((big, 0.0004, 0.0012 if i % 10 == 0 else 0.0006), (r * 0.99 - big / 2, -0.0043, 0), ink, 0, mx=Matrix.Rotation(-q, 4, "Y"))
    k.box((0.030, 0.0004, 0.0012), (0, -0.0043, 0), ink).box((0.0012, 0.0004, 0.030), (0, -0.0043, 0), ink)
    root = empty(name)
    return NS(root=root, body=k.ob(f"{name}_body", root))


# ---------------------------------------------------------------- bóng và vật nặng
def _truncated(r, seam, puff, paint):
    """Quả bóng 32 múi thật: 12 ngũ giác, 20 lục giác, múi phồng, đường may lõm. paint(số cạnh, tâm múi) → vật liệu."""
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0)
    e = bm.edges[:][0].calc_length()
    bmesh.ops.bevel(bm, geom=bm.verts[:], offset=e / 3, offset_type="OFFSET", affect="VERTICES", segments=1)
    k = Kit()
    for f in bm.faces:
        p, c = [v.co.copy() for v in f.verts], f.calc_center_median()
        n = len(p)
        rim = [p[i].lerp(p[(i + 1) % n], j / 7) for i in range(n) for j in range(7)]
        k.grid([[c.lerp(q, t).normalized() * r * (1 + puff * (1 - t ** 6) - (seam if t == 1 else 0)) for q in rim] for t in (0.002, 0.35, 0.65, 0.85, 0.95, 0.985, 1.0)], paint(n, c), wrap=True)
    bm.free()
    return k


def soccer_ball(name="ball", accent=(0.02, 0.16, 0.30)):
    """Bóng đá số 5 (bán kính 11 cm), 32 múi khâu máy. Gốc: tâm bóng."""
    white, dark = grain("ball_white", (0.62, 0.62, 0.60), (0.72, 0.72, 0.70), scale=420, bump=0.35, dist=0.0004, rough=0.42, coat=0.2), mat(f"ball_dark{accent}", lambda n: R.solid(n, accent, rough=0.40, coat=0.25))
    me = shared(f"soccer{accent}", lambda n: _truncated(0.110, 0.006, 0.006, lambda s, _c: dark if s == 5 else white).mesh(n))
    root = empty(name)
    return NS(root=root, body=put(f"{name}_body", me, root), r=0.110)


def medicine_ball(name="med_ball", color=(0.030, 0.032, 0.036)):
    """Bóng tạ da mềm 4 kg (bán kính 14 cm), múi khâu nổi. Gốc: tâm bóng."""
    a, b = grain(f"med{color}", tuple(q * 0.7 for q in color), tuple(q * 1.5 for q in color), scale=260, bump=0.6, dist=0.0008, rough=0.62), col("med_accent", (0.50, 0.12, 0.015), rough=0.6)
    k = Kit()
    for i in range(8):
        k.grid([[Vector((math.sin(v) * math.cos(u), math.sin(v) * math.sin(u), math.cos(v))) * 0.140 * (1 - 0.022 * abs(2 * (u * 8 / math.tau - i) - 1) ** 8) for v in np.linspace(0.001, math.pi - 0.001, 24)] for u in np.linspace(i, i + 1, 9) * math.tau / 8], b if i % 4 == 0 else a)
    for s in (-1, 1):
        k.lathe([(0.028, 0.1385 * s), (0.026, 0.1415 * s), (0, 0.1425 * s)], a, n=28)
    root = empty(name)
    return NS(root=root, body=k.ob(f"{name}_body", root), r=0.140)


def bowling_ball(name="bowling", color=(0.010, 0.035, 0.085)):
    """Bóng bowling (bán kính 10.8 cm, 7 kg), vân đá bóng loáng, ba lỗ ngón tay ở phía trước trên. Gốc: tâm bóng."""
    m, hole = grain(f"bowl{color}", color, tuple(min(1, q * 5 + 0.02) for q in color), scale=11, bump=0, rough=0.06, coat=1.0), col("bowl_hole", (0.001, 0.001, 0.001), rough=0.8)
    k = Kit().ball((0, 0, 0), 0.108, m, 64)
    for az, el, r in ((-0.10, 0.95, 0.0125), (0.10, 0.95, 0.0125), (0.0, 0.50, 0.0145)):
        d = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
        k.lathe([(r * 1.10, 0.1070), (r * 1.04, 0.1083), (r, 0.1080), (0, 0.1078)], hole, n=28, mx=d.to_track_quat("Z", "Y").to_matrix().to_4x4())
    root = empty(name)
    return NS(root=root, body=k.ob(f"{name}_body", root), r=0.108)


def wheelbarrow(load="bricks", name="barrow", color=(0.02, 0.10, 0.055)):
    """Xe cút kít. Gốc: mặt đất dưới trục bánh; bánh ở trước (−y), người đẩy ở +y. load = "bricks" (30 viên gạch) | "sand" | None.

    .grips(nâng) = hai điểm nắm tay (trái, phải) trong toạ độ gốc khi càng nâng `nâng` radian; .lift(S, fn(g) → rad); .wheel để lăn (bán kính .r)."""
    root = empty(name)
    tray, st, rub = mat(f"tray{color}", lambda n: R.solid(n, color, rough=0.42, coat=0.3, noise=0.25, scale=14)), col("tube_grey", (0.16, 0.165, 0.17), rough=0.42, metal=0.8), col("tyre", (0.018, 0.018, 0.019), rough=0.78)
    r, axle = 0.195, Vector((0, 0, 0.195))
    tilt = empty(f"{name}_tilt", axle, root)
    k = Kit()
    for s in (-1, 1):
        k.tube([(s * 0.095, 0, 0), (s * 0.13, 0.30, 0.14), (s * 0.28, 1.02, 0.28), (s * 0.30, 1.42, 0.36)], 0.017, st, n=12, res=6).tube([(s * 0.295, 1.27, 0.330), (s * 0.302, 1.43, 0.362)], 0.0205, col("grip_black", (0.02, 0.02, 0.021), rough=0.7), n=14)
        k.tube([(s * 0.20, 0.62, 0.20), (s * 0.235, 0.80, -0.16), (s * 0.235, 0.92, -0.175), (s * 0.245, 1.00, 0.24)], 0.014, st, n=10, res=4).tube([(s * 0.095, 0, 0), (s * 0.16, 0.10, 0.36)], 0.011, st, n=8)
        k.lathe([(0.020, 0), (0.020, 0.018), (0, 0.020)], st, (s * 0.080, 0, 0), "X", 18)
    sec = lambda y0, y1, w0, w1, z: [(w * _sq(math.cos(a), 5), (y0 + y1) / 2 + (y1 - y0) / 2 * _sq(math.sin(a), 5), z) for a in np.linspace(0, math.tau, 56, endpoint=False) for w in (w0 + (w1 - w0) * (0.5 + 0.5 * _sq(math.sin(a), 5)),)]
    k.grid([sec(0.33, 0.80, 0.02, 0.02, 0.205), sec(0.30, 0.82, 0.18, 0.21, 0.205), sec(0.27, 0.84, 0.20, 0.23, 0.22), sec(0.10, 0.98, 0.27, 0.33, 0.44), sec(0.09, 0.99, 0.28, 0.34, 0.448), sec(0.10, 0.98, 0.27, 0.33, 0.443), sec(0.27, 0.84, 0.198, 0.228, 0.226), sec(0.33, 0.80, 0.02, 0.02, 0.212)], tray, wrap=True)
    k.tube([sec(0.09, 0.99, 0.28, 0.34, 0.446)[i % 56] for i in range(57)], 0.009, tray, n=8)
    if load == "bricks":
        rnd = R.rng(12)
        clay = [grain(f"brick{i}", tuple(q * 0.7 for q in c), c, scale=24, bump=0.8, dist=0.002, rough=0.95) for i, c in enumerate(((0.34, 0.105, 0.055), (0.42, 0.15, 0.080), (0.29, 0.085, 0.050)))]
        for lv in range(3):
            for i in range(5 if lv < 2 else 4):
                for j in range(2):
                    k.box((0.215, 0.1025, 0.065), ((j - 0.5) * 0.222 + rnd.uniform(-0.008, 0.008), 0.34 + 0.108 * i + 0.02 * lv + rnd.uniform(-0.006, 0.006), 0.262 + 0.070 * lv), rnd.choice(clay), 0.004, (rnd.uniform(-0.03, 0.03), 0, rnd.uniform(-0.07, 0.07)))
    elif load == "sand":
        k.grid([[(0.29 * q * _sq(math.cos(a), 4), 0.54 + 0.43 * q * _sq(math.sin(a), 4), 0.40 + 0.17 * (1 - q ** 1.6) + 0.006 * math.sin(a * 9 + q * 20)) for a in np.linspace(0, math.tau, 48, endpoint=False)] for q in np.linspace(0.01, 1, 16)], grain("sand", (0.32, 0.22, 0.12), (0.52, 0.39, 0.23), scale=90, bump=0.9, dist=0.003, rough=1.0), wrap=True)
    body = k.ob(f"{name}_body", tilt)
    k = Kit().lathe([(0.150 + 0.045 * math.cos(a), 0.044 * math.sin(a)) for a in np.linspace(0, math.tau, 21)], rub, axis="X", n=64).lathe([(0.030, -0.034), (0.108, -0.026), (0.116, -0.034), (0.116, 0.034), (0.108, 0.026), (0.030, 0.034), (0.030, -0.034)], col("rim_grey", (0.42, 0.43, 0.44), rough=0.45, metal=0.7), axis="X", n=40)
    for i in range(40):
        a = i * math.tau / 40
        k.box((0.060, 0.016, 0.006), (0, 0, 0.1945), rub, 0.002, mx=Matrix.Rotation(a, 4, "X"))
    k.lathe([(0, -0.095), (0.008, -0.095), (0.008, 0.095), (0, 0.095)], st, axis="X", n=12)
    wheel = k.ob(f"{name}_wheel", root, axle)

    def grips(up=0.0):
        t = Matrix.Translation(axle) @ Matrix.Rotation(up, 4, "X")
        return t @ Vector((-0.299, 1.36, 0.348)), t @ Vector((0.299, 1.36, 0.348))

    def lift(S, fn):
        S.move(tilt, lambda g: Matrix.Translation(axle) @ Matrix.Rotation(fn(g), 4, "X"))
    return NS(root=root, body=body, wheel=wheel, tilt=tilt, grips=grips, lift=lift, r=r, axle=axle)


def cannon(name="cannon", metal="bronze", elevation=12.0):
    """Đại bác thế kỷ 17 trên giá gỗ hai bánh, dài 2.4 m, nòng hướng −y. Gốc: mặt đất dưới trục bánh. Thu nhỏ bằng .root.scale (mô hình đồng để bàn: 0.10).

    .barrel = nòng (xoay quanh ngõng); .aim(S, fn(g) → độ ngẩng); .muzzle(độ) = miệng nòng trong toạ độ gốc."""
    m = grain("bronze", (0.19, 0.10, 0.035), (0.42, 0.25, 0.095), scale=9, bump=0.25, dist=0.002, rough=0.36, metal=1.0) if metal == "bronze" else grain("cast_black", (0.020, 0.020, 0.021), (0.06, 0.058, 0.055), scale=16, bump=0.4, dist=0.002, rough=0.5, metal=0.9)
    oak_, iron = grain("carriage_oak", (0.085, 0.050, 0.026), (0.24, 0.150, 0.080), scale=5, axis=(7, 0.8, 7), bump=0.5, dist=0.003, rough=0.7), grain("wrought", (0.018, 0.018, 0.019), (0.055, 0.053, 0.050), scale=26, bump=0.5, dist=0.0015, rough=0.6, metal=0.9)
    root, pivot, wr = empty(name), Vector((0, -0.10, 0.92)), 0.66
    barrel = empty(f"{name}_barrel", pivot, root)
    k = Kit().lathe([(0, -0.93), (0.045, -0.92), (0.055, -0.885), (0.040, -0.850), (0.075, -0.825), (0.165, -0.80), (0.172, -0.77), (0.160, -0.755), (0.158, -0.42), (0.170, -0.41), (0.170, -0.38), (0.150, -0.37), (0.138, 0.02), (0.148, 0.03), (0.148, 0.055), (0.128, 0.065), (0.104, 0.98),
                     (0.118, 0.99), (0.118, 1.01), (0.110, 1.02), (0.128, 1.10), (0.142, 1.145), (0.138, 1.165), (0.062, 1.168), (0.058, 1.10), (0.058, 0.70), (0, 0.70)], m, axis="Y", n=56, mx=Matrix.Rotation(math.pi, 4, "Z"))
    k.lathe([(0, -0.24), (0.052, -0.24), (0.052, 0.24), (0, 0.24)], m, axis="X", n=28)
    for y in (0.12, -0.14):                                                         # hai quai cá heo
        k.tube([(0, y - 0.09, 0.128), (0, y - 0.05, 0.195), (0, y + 0.05, 0.195), (0, y + 0.09, 0.128)], 0.018, m, n=12, res=6)
    k.ob(f"{name}_tube", barrel)
    k = Kit()
    for s in (-1, 1):
        k.grid([[(s * x, y, z) for y, z in ((-0.36, 0.62), (-0.36, 0.86), (-0.17, 0.90), (-0.03, 0.90), (0.35, 0.80), (1.62, 0.02), (1.80, 0.02), (1.80, 0.13), (0.45, 0.56), (-0.36, 0.62))] for x in (0.185, 0.255)], oak_, smooth=False)
        for x in (0.185, 0.255):
            q = [(-0.36, 0.62), (-0.36, 0.86), (-0.17, 0.90), (-0.03, 0.90), (0.35, 0.80), (1.62, 0.02), (1.80, 0.02), (1.80, 0.13), (0.45, 0.56)]
            k.add([(s * x, a, b) for a, b in q], [(0, 1, 2, 8), (2, 3, 4, 8), (4, 5, 7, 8), (5, 6, 7)], oak_, False)
        k.tube([(s * 0.22, -0.20, 0.905), (s * 0.22, -0.16, 0.975), (s * 0.22, -0.04, 0.975), (s * 0.22, 0.0, 0.905)], 0.012, iron, n=8, res=4)
        t = Matrix.Translation((s * 0.40, 0, wr))
        k.lathe([(0.60, -0.045), (0.655, -0.045), (0.655, 0.045), (0.60, 0.045), (0.60, -0.045)], oak_, axis="X", n=64, mx=t, smooth=False).lathe([(0.656, -0.040), (0.668, -0.038), (0.668, 0.038), (0.656, 0.040)], iron, axis="X", n=64, mx=t).lathe([(0, -0.14), (0.075, -0.14), (0.100, -0.05), (0.100, 0.05), (0.075, 0.14), (0, 0.14)], oak_, axis="X", n=28, mx=t).lathe([(0.086, 0.095), (0.092, 0.11), (0.080, 0.125)], iron, axis="X", n=28, mx=t)
        for i in range(12):
            a = i * math.tau / 12
            k.box((0.050, 0.058, 0.53), (0, 0, 0.345), oak_, 0.012, mx=t @ Matrix.Rotation(a, 4, "X"))
    k.tube([(-0.56, 0, wr), (0.56, 0, wr)], 0.045, oak_, n=14).box((0.44, 0.10, 0.10), (0, 0.75, 0.42), oak_, 0.01).box((0.44, 0.12, 0.10), (0, 1.66, 0.08), oak_, 0.01).tube([(0, 1.76, 0.10), (0, 1.93, 0.13), (0, 1.95, 0.05), (0, 1.80, 0.05)], 0.014, iron, res=4)
    k.ob(f"{name}_carriage", root)
    pose = lambda deg: Matrix.Translation(pivot) @ Matrix.Rotation(-math.radians(deg), 4, "X")
    barrel.matrix_basis = pose(elevation)
    return NS(root=root, barrel=barrel, aim=lambda S, fn: S.move(barrel, lambda g: pose(fn(g))), muzzle=lambda deg: pose(deg) @ Vector((0, -1.17, 0)), wheel_r=wr)


def satellite(name="satellite"):
    """Vệ tinh nhỏ: thân bọc lá vàng nhàu, hai cánh pin mặt trời, chảo và cần đo. Gốc: tâm thân; cánh trải theo x, chảo hướng −z (xuống đất)."""
    k, foil, cell, st, dark = Kit(), grain("mli_gold", (0.48, 0.26, 0.05), (0.80, 0.52, 0.16), scale=7, bump=1.0, dist=0.025, rough=0.24, metal=1.0), mat("solar", _solar), col("sat_white", (0.62, 0.62, 0.60), rough=0.45), col("sat_dark", (0.03, 0.03, 0.034), rough=0.45, metal=0.5)
    k.box((0.92, 0.92, 1.25), (0, 0, 0), foil, 0.03).box((0.80, 0.94, 0.30), (0, 0, 0.30), dark, 0.01).box((0.96, 0.96, 0.05), (0, 0, 0.64), st, 0.01)
    for s in (-1, 1):
        k.tube([(s * 0.46, 0, 0), (s * 0.95, 0, 0)], 0.028, st, n=10)
        for i in range(3):
            x = s * (1.62 + 1.36 * i)
            k.box((1.30, 0.020, 1.08), (x, 0, 0), st, 0.004).box((1.26, 0.004, 1.04), (x, -0.0125, 0), cell)
            k.box((0.05, 0.03, 0.12), (x - s * 0.68, 0, 0.35), dark, 0.004).box((0.05, 0.03, 0.12), (x - s * 0.68, 0, -0.35), dark, 0.004)
    k.lathe([(0.02, -0.76), (0.18, -0.80), (0.34, -0.90), (0.42, -1.00), (0.43, -0.995), (0.34, -0.885), (0.18, -0.785), (0.02, -0.745)], st, n=48).tube([(0, 0, -0.62), (0, 0, -0.76)], 0.05, dark, n=12).tube([(0, 0, -0.76), (0, 0, -1.10)], 0.010, dark).ball((0, 0, -1.10), 0.03, st, 14)
    k.tube([(0.20, 0.2, 0.66), (0.35, 0.3, 1.7)], 0.012, st).lathe([(0.12, -0.14), (0.12, 0.10), (0, 0.10)], dark, (0.25, -0.46, -0.30), "Y", 28).lathe([(0.105, -0.138), (0, -0.130)], col("sat_lens", (0.01, 0.02, 0.05), rough=0.03, coat=1.0), (0.25, -0.46, -0.30), "Y", 28)
    root = empty(name)
    return NS(root=root, body=k.ob(f"{name}_body", root))


def _solar(n):
    m, nt, p = R._nodes(n)
    bt = nt.nodes.new("ShaderNodeTexBrick")
    bt.offset, bt.squash = 0.0, 1.0
    for q, v in (("Color1", (0.006, 0.014, 0.055, 1)), ("Color2", (0.010, 0.022, 0.080, 1)), ("Mortar", (0.36, 0.37, 0.38, 1)), ("Scale", 1.0), ("Brick Width", 0.105), ("Row Height", 0.105), ("Mortar Size", 0.0035)):
        bt.inputs[q].default_value = v
    v = R._coords(nt)
    nt.nodes["Mapping"].inputs["Rotation"].default_value = (math.pi / 2, 0, 0)
    nt.links.new(v, bt.inputs["Vector"])
    nt.links.new(bt.outputs["Color"], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value, p.inputs["Coat Weight"].default_value = 0.16, 1.0
    return m


def lamp_desk(name="desk_lamp", style="modern", on=True):
    """Đèn bàn. Gốc: tâm đế, đầu đèn vươn về −x. style = "modern" (cần LED mảnh) | "1907" (đèn chụp thuỷ tinh xanh, chân đồng). .bulb = vị trí nguồn sáng để đặt R.area ở đó."""
    k, dark = Kit(), col("frame_black", (0.022, 0.023, 0.025), rough=0.4)
    if style == "modern":
        k.lathe([(0, 0), (0.085, 0), (0.088, 0.004), (0.085, 0.014), (0.012, 0.018)], dark, n=48).tube([(0, 0, 0.015), (0, 0, 0.30), (0.01, 0, 0.40)], 0.0062, dark, n=12, res=4).tube([(0.01, 0, 0.40), (-0.36, 0, 0.445)], 0.0052, dark, n=12)
        k.box((0.30, 0.026, 0.011), (-0.26, 0, 0.440), dark, 0.004, (0, 0.12, 0)).box((0.285, 0.018, 0.0015), (-0.2595, 0, 0.4340), col("led_warm", (1.0, 0.86, 0.66), glow=9.0 if on else 0.0), 0, (0, 0.12, 0))
        bulb = Vector((-0.26, 0, 0.425))
    else:
        brass = col("brass", (0.55, 0.38, 0.16), rough=0.3, metal=1.0)
        k.lathe([(0, 0), (0.085, 0), (0.088, 0.010), (0.060, 0.022), (0.022, 0.034), (0.012, 0.055), (0.018, 0.10), (0.010, 0.13), (0.010, 0.33), (0.022, 0.34), (0.010, 0.36)], brass, n=44)
        sh = col("shade_green", (0.010, 0.13, 0.055), rough=0.12, coat=1.0, glow=0.10 if on else 0.0)
        k.grid([[(0.135 * _sq(math.cos(a), 2.4) * q, 0.075 * _sq(math.sin(a), 2.4) * q, 0.42 - 0.075 * q ** 2.4) for a in np.linspace(0, math.tau, 56, endpoint=False)] for q in np.linspace(0.02, 1, 14)], sh, wrap=True)
        k.ball((0, 0, 0.375), 0.022, col("bulb", (1.0, 0.80, 0.52), glow=16 if on else 0), 14)
        bulb = Vector((0, 0, 0.345))
    root = empty(name)
    return NS(root=root, body=k.ob(f"{name}_body", root), bulb=bulb)


def telephone(name="telephone"):
    """Điện thoại bàn quay số nhựa đen (1950–1980). Gốc: tâm đế, mặt số hướng −y."""
    k, blk, ch = Kit(), col("bakelite", (0.008, 0.008, 0.009), rough=0.16, coat=0.9), col("chrome_soft", (0.52, 0.52, 0.53), rough=0.22, metal=1.0)
    k.grid([[(0.105 * _sq(math.cos(a), 5) * w, 0.012 + (0.100 + sh) * _sq(math.sin(a), 5) * w + sh * 0.8, z) for a in np.linspace(0, math.tau, 48, endpoint=False)] for z, w, sh in ((0.004, 0.96, 0), (0.0, 1.0, 0), (0.020, 1.0, 0), (0.060, 0.80, 0.004), (0.092, 0.62, 0.010), (0.100, 0.50, 0.012), (0.101, 0.01, 0.012))], blk, wrap=True)
    t = Matrix.Translation((0, -0.052, 0.062)) @ Matrix.Rotation(0.90, 4, "X")
    k.lathe([(0.046, -0.004), (0.046, 0.006), (0.042, 0.008), (0, 0.008)], ch, n=48, mx=t).lathe([(0.018, 0.0085), (0, 0.0088)], col("dial_paper", (0.62, 0.60, 0.53), rough=0.6), n=28, mx=t)
    for i in range(10):
        a = 0.9 + i * 0.50
        k.lathe([(0.0066, 0.0084), (0, 0.0085)], col("dial_hole", (0.004, 0.004, 0.004)), (0.032 * math.cos(a), 0.032 * math.sin(a), 0), n=18, mx=t)
    for s in (-1, 1):
        k.tube([(s * 0.050, 0.030, 0.095), (s * 0.052, 0.030, 0.118)], 0.010, blk, n=12).lathe([(0, 0.0), (0.027, 0.0), (0.030, 0.012), (0.022, 0.030), (0.010, 0.036)], blk, (s * 0.098, 0.030, 0.108), n=32)
    k.tube([(-0.098, 0.030, 0.136), (-0.055, 0.030, 0.150), (0.055, 0.030, 0.150), (0.098, 0.030, 0.136)], 0.0135, blk, n=16, res=6)
    k.tube([(-0.100 - 0.004 * math.cos(q * 1.9), 0.06 + 0.0022 * q, 0.012 + 0.004 * math.sin(q * 1.9)) for q in range(60)], 0.0018, blk, n=5)
    root = empty(name)
    return NS(root=root, body=k.ob(f"{name}_body", root))

