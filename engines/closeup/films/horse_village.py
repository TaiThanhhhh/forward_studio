"""Làng đích của phim `horse`: lối làng xứ Wales dưới chân đồi, nhà đá mái đá phiến, dây rào, dây cờ, cổng FINISH; và góc phố cho C19."""
import math

import bpy
import horse_land as L
import numpy as np
import places_city
import places_kit as P
import props as Q
import rig as R
from mathutils import Matrix, Vector
from props import Kit

V3, tau = Vector, math.tau


def _up(y):
    u = np.clip((np.asarray(y, float) - 17) / 190, 0, 1)
    return 52 * u * u * (3 - 2 * u)


class Vale(L.Hill):
    """Lối làng phẳng, sau làng (+y) dốc đồi dâng lên, lối mòn lượn lên đồi."""

    def way(self, y):
        y = np.asarray(y, float)
        return 15 * np.sin((y - 22) * 0.030) * np.clip((y - 22) / 40, 0, 1)

    def zs(self, x, y, rough=True):
        x, y = np.asarray(x, float), np.asarray(y, float)
        d = abs(x - self.way(y))
        h = _up(y) + np.clip((np.hypot(x, y) - 90) / 300, 0, 1) * P.fbm(x * 0.006, y * 0.006, 12, 4) * 60
        h = h + (P.fbm(x * 0.05, y * 0.05, 3, 4) - 0.5) * 2.6 * np.clip((y - 20) / 30, 0, 1) * np.clip((d - 2.5) / 6, 0, 1)
        return h + ((P.fbm(x * 2.0, y * 2.0, 6, 3) - 0.5) * 0.020 if rough else 0)


VALE = Vale(0.0)


def _walls():
    t = (math.pi / 2, 0, 0)
    return (P.tiles("cott_stone", (0.30, 0.275, 0.225), (0.19, 0.175, 0.145), (0.38, 0.17), 0.95, turn=t), Q.grain("cott_white", (0.56, 0.54, 0.49), (0.70, 0.68, 0.62), scale=3, bump=0.25, dist=0.01, rough=0.9),
            P.tiles("cott_grey", (0.235, 0.235, 0.24), (0.145, 0.145, 0.15), (0.30, 0.13), 0.95, turn=t), Q.grain("cott_ochre", (0.50, 0.36, 0.19), (0.62, 0.47, 0.27), scale=3, bump=0.25, dist=0.01, rough=0.9))


def cottage(k, x, y, yaw, w, d, h, wall, door, *, z=0.0):
    """Nhà đá hai tầng mái đá phiến: cửa sổ trắng, cửa màu, ống khói, bồn hoa; mặt tiền nhìn về −y của nhà."""
    slate, trim, pane = Q.grain("slate", (0.055, 0.060, 0.072), (0.135, 0.145, 0.165), scale=7, axis=(1, 5, 5), bump=0.8, dist=0.02, rough=0.7), Q.col("cott_trim", (0.66, 0.65, 0.60), rough=0.55), Q.col("cott_pane", (0.030, 0.038, 0.046), rough=0.05, coat=1.0)
    M, rise = Matrix.Translation((x, y, z)) @ Matrix.Rotation(yaw, 4, "Z"), w * 0.0 + d * 0.42
    k.box((w, d, h + 1.0), (0, d / 2, h / 2 - 0.5), wall, 0.02, mx=M)
    k.add([(-w / 2, 0, h), (-w / 2, d, h), (-w / 2, d / 2, h + rise), (w / 2, 0, h), (w / 2, d, h), (w / 2, d / 2, h + rise)], [(0, 2, 1), (3, 4, 5)], wall, False, mx=M)
    a, ln = math.atan2(rise, d / 2), math.hypot(rise, d / 2 + 0.28)
    for s in (-1, 1):
        k.box((w + 0.40, ln, 0.13), (0, d / 2 + s * (d / 4 + 0.10), h + rise / 2 - 0.02), slate, 0.01, (-s * a, 0, 0), mx=M)
    for s in (-1, 1):
        k.box((0.72, 0.62, 1.5), (s * (w / 2 - 0.45), d / 2, h + rise + 0.25), wall, 0.02, mx=M)
        for j in (-0.16, 0.16):
            k.lathe([(0.11, 0), (0.09, 0.32), (0.075, 0.32), (0.08, 0.02)], Q.col("chimpot", (0.42, 0.19, 0.10), rough=0.8), (s * (w / 2 - 0.45) + j, d / 2, h + rise + 1.0), n=14, mx=M)
    dx = w * 0.08
    k.box((1.12, 0.14, 2.18), (dx, -0.02, 1.09), trim, 0.01, mx=M).box((0.90, 0.16, 2.02), (dx, -0.035, 1.01), door, 0.012, mx=M).ball((dx + 0.34, -0.13, 1.02), 0.028, Q.col("brass", (0.62, 0.42, 0.14), rough=0.25, metal=1.0), 10, mx=M)
    k.box((1.5, 0.5, 0.14), (dx, -0.22, 0.05), wall, 0.02, mx=M)
    for q in (-0.31, 0.34):
        for zz in (1.38, h - 0.95):
            X = q * w
            k.box((1.16, 0.12, 1.24), (X, -0.02, zz), trim, 0.008, mx=M).box((1.00, 0.14, 1.08), (X, -0.03, zz), pane, 0.0, mx=M).box((0.045, 0.15, 1.08), (X, -0.04, zz), trim, mx=M).box((1.0, 0.15, 0.04), (X, -0.04, zz), trim, mx=M).box((1.34, 0.26, 0.09), (X, -0.07, zz - 0.66), trim, 0.01, mx=M)
        if zz:
            k.box((1.10, 0.24, 0.20), (q * w, -0.20, 0.86), Q.col("windowbox", (0.16, 0.085, 0.045), rough=0.8), 0.01, mx=M)
            for i in range(22):
                c = ((0.62, 0.05, 0.06), (0.70, 0.38, 0.05), (0.60, 0.50, 0.58))[i % 3]
                k.ball((q * w - 0.50 + i * 0.047, -0.22 + 0.05 * math.sin(i * 2.1), 1.00 + 0.04 * math.sin(i * 3.7)), 0.040, Q.col(f"bloom{i % 3}", c, rough=0.8) if i % 2 else Q.col("bloomleaf", (0.035, 0.095, 0.020), rough=0.8), 7, mx=M)


def lane_mat(wet=0.0):
    return P.asphalt_mat("lane_wet" if wet else "lane_dry", wet, (0.060, 0.058, 0.055), (0.155, 0.150, 0.140))


def town(S, sky, *, wet=0.0, flags=True, gate=True, close=False, people=True, seed=3, banner=(0.55, 0.05, 0.035), coats=False, cheer=1.0, word="FINISH", ropes=True):
    """Cả ngôi làng dưới chân đồi. Vạch đích ở y = 0, người và ngựa chạy về −y."""
    K = L.SKY[sky]
    sun = L.moor(S, sky, VALE, grass=False, trees=False, walls=False, flock=False, near=16.0)
    hill = next(o for o in bpy.data.objects if o.name.startswith(f"{S.name}|moor") or o.name.endswith("moor"))
    a = hill.data.attributes["trail"].data
    co = np.empty(len(hill.data.vertices) * 3, np.float32)
    hill.data.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    a.foreach_set("value", (np.clip(1.6 - abs(co[:, 0] - VALE.way(co[:, 1])) / 1.5, 0, 1) * (co[:, 1] > 14)).astype(np.float32))
    ys = np.linspace(-60, 19, 60)
    P.field("lane", np.array((-2.55, -1.3, 0, 1.3, 2.55)), ys, np.tile(np.array((0.010, 0.030, 0.040, 0.030, 0.010)), (60, 1)) + 0.012, lane_mat(wet))
    k, rnd = Kit(), R.rng(seed)
    kerb = Q.grain("kerb", (0.20, 0.19, 0.17), (0.42, 0.40, 0.36), scale=9, bump=0.5, dist=0.008, rough=0.9)
    pave = P.tiles("pavement", (0.30, 0.29, 0.265), (0.17, 0.165, 0.15), (0.62, 0.42), 0.9)
    for s in (-1, 1):
        for i in range(66):
            k.box((0.16, 1.16, 0.20), (s * 2.66, -58 + 1.17 * i, 0.03), kerb, 0.015)
        k.box((3.2, 78, 0.12), (s * 4.34, -20, 0.045), pave)
    doors = ((0.05, 0.14, 0.21), (0.36, 0.045, 0.03), (0.04, 0.12, 0.08), (0.44, 0.28, 0.04), (0.20, 0.07, 0.16))
    walls, n = _walls(), 0
    for s in (-1, 1):
        y = -46.0 + (3 if s > 0 else 0)
        while y < 13:
            w, h = rnd.uniform(6.6, 9.0), rnd.uniform(4.6, 5.3)
            cottage(k, s * 6.0, y + w / 2, -s * math.pi / 2, w, 6.0, h, walls[n * 3 % 4], Q.col(f"cott_door{n % 5}", doors[n % 5], rough=0.3, coat=0.5))
            y += w + (0.0 if n % 3 else 1.6)
            n += 1
    for x, y, yaw in ((-16, 27, 0.5), (19, 30, -0.7), (-27, 40, 0.2), (31, 46, -0.3)):
        cottage(k, x, y, yaw, 8.5, 6.5, 4.9, walls[int(abs(x)) % 4], Q.col("cott_door1", doors[1], rough=0.3), z=VALE.z(x, y) - 0.6)
    k.ob("cottages")
    P.trees(S, "lanetrees", [(x, y, VALE.z(x, y) - 0.1, s) for x, y, s in ((-9.5, 20, 1.0), (11, 21, 1.1), (-21, 31, 1.0), (25, 37, 1.2), (-13, 48, 1.0), (4, 62, 0.9), (-34, 55, 1.2), (38, 62, 1.2), (14, 75, 0.9), (-8, 84, 0.9), (30, 96, 1.0))], "oak", "summer", 2)
    P.trees(S, "lanehedge", [(float(VALE.way(y)) + s * 4.6, y, VALE.z(float(VALE.way(y)) + s * 4.6, y) - 0.1, 0.75) for s in (-1, 1) for y in np.arange(22, 120, 2.0)], "bush", "summer", 2, wind=0)
    if gate:
        arch(S, word, banner)
    if ropes:
        k, post, rope = Kit(), Q.col("stake", (0.62, 0.60, 0.55), rough=0.6), Q.grain("rope", (0.28, 0.20, 0.11), (0.50, 0.39, 0.24), scale=90, axis=(1, 1, 6), bump=0.6, dist=0.002, rough=0.9)
        for s in (-1, 1):
            for y in np.arange(-13, 15, 2.0):
                k.tube([(s * 2.35, y, 0), (s * 2.35, y, 1.02)], 0.020, post, n=10)
                pts = [(s * 2.35, y + 2 * u, 0.96 - 0.30 * u * (1 - u)) for u in np.linspace(0, 1, 9)]
                k.tube(pts, 0.011, rope, n=6)
        k.ob("ropes")
    if flags:
        bunting(S)
    if people:
        spots = [(s * (2.95 + 0.62 * r + rnd.uniform(-0.12, 0.12)), y + rnd.uniform(-0.15, 0.15), 0.10, s * math.pi / 2 + 0.0) for s in (-1, 1) for r in range(2) for y in np.arange(-11.5, 14, 0.62) if not (close and abs(y) < 3 and r == 0)]
        places_city.onlookers(S, "fans", [(x, y, z, -a) for x, y, z, a in spots], seed, coats=coats, cheer=cheer)
    del K
    return sun


def arch(S, word, color):
    """Cổng đích: hai cột sắt, băng vải có chữ, vạch trắng trên đường."""
    k, iron, white = Kit(), Q.col("gate_iron", (0.10, 0.10, 0.11), rough=0.4, metal=0.7), Q.col("gate_white", (0.70, 0.69, 0.66), rough=0.7)
    for s in (-1, 1):
        k.tube([(s * 2.30, 0.10, 0), (s * 2.30, 0.10, 3.75)], 0.045, iron, n=12).box((0.50, 0.50, 0.10), (s * 2.30, 0.10, 0.08), iron, 0.01)
    k.tube([(-2.30, 0.10, 3.72), (2.30, 0.10, 3.72)], 0.035, iron, n=10)
    k.box((4.66, 0.26, 0.006), (0, 0, 0.056), white)
    k.ob("gate")
    c = Q.fabric(f"gate_cloth{color}", color, 300)
    xs, zs = np.linspace(-2.2, 2.2, 60), np.linspace(2.98, 3.66, 10)
    k = Kit().grid([[(x, 0.02 + 0.025 * math.sin(x * 5 + z * 3), z) for x in xs] for z in zs], c)
    k.ob("gatecloth")
    sign(f"{word}", (0, -0.015, 3.31), 0.56)


def sign(text, at, size, color=(0.80, 0.78, 0.72), yaw=0.0, glow=0.0, name="sign"):
    """Chữ in đậm trên băng vải, biển."""
    cu = bpy.data.curves.new(Q.tagged(f"{name}_{text}"), "FONT")
    for path in ("C:/Windows/Fonts/arialbd.ttf",):
        cu.font = bpy.data.fonts.load(path, check_existing=True)
    cu.body, cu.size, cu.align_x, cu.align_y, cu.extrude = text, size, "CENTER", "CENTER", 0.002
    cu.materials.append(Q.col(f"{name}_paint{color}{glow}", color, rough=0.6, glow=glow))
    ob = Q.put(f"{name}_{text}", cu)
    ob.location, ob.rotation_euler = at, (math.pi / 2, 0, yaw)
    return ob


def bunting(S, ys=(-9, -3.5, 4.5, 10.5), z=4.0):
    """Dây cờ tam giác bắc ngang lối làng, phất nhẹ."""
    line, rnd = Q.col("bunt_line", (0.5, 0.5, 0.48), rough=0.8), R.rng(8)
    k, sets = Kit(), [Kit() for _ in range(4)]
    cs = ((0.60, 0.05, 0.035), (0.72, 0.69, 0.60), (0.04, 0.26, 0.10), (0.62, 0.42, 0.05))
    for y in ys:
        a, b = V3((-5.7, y, z + 0.3)), V3((5.7, y + rnd.uniform(-1, 1), z + 0.3))
        pts = [a.lerp(b, u) - V3((0, 0, 3.0 * u * (1 - u))) for u in np.linspace(0, 1, 30)]
        k.tube(pts, 0.006, line, n=4)
        for i, c in enumerate(pts[1:-1]):
            w = V3((0.12, 0, 0))
            sets[i % 4].add([c - w, c + w, c + V3((0, 0.06 * math.sin(i * 1.7), -0.30))], [(0, 1, 2)], Q.fabric(f"bunt{i % 4}", cs[i % 4], 300), False)
    k.ob("buntlines")
    for i, q in enumerate(sets):
        q.ob(f"bunting{i}")


__all__ = ["Matrix"]
