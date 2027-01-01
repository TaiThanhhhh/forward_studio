"""Nơi chốn thể thao, đồng quê (D-057): đường mòn, đồng cỏ, đường quê, sân vận động, sân bóng. Dùng qua `places`."""
import math
from types import SimpleNamespace as NS

import bpy
import numpy as np
import props as Q
import rig as R
from mathutils import Matrix, Vector
from places_kit import (asphalt_mat, begin, dome, dust, fbm, field, grass, haze, hills, lawn_mat, _leafmat, _m, _mix,
    plane, scatter, soft, spread, stands, sunlight, trees)
from props import col, fabric, grain, Kit, put


# ================================================================ 10. núi, đồng, đường quê
def mountain_trail(S, sun=(-46, 34), slope=0.20, people=True, town=True):
    """Đường mòn dốc xuống: chạy dọc trục y, thấp dần về phía −y (người chạy xuống mặt về −y, tới máy quay). Đất, sỏi, cỏ khô, bụi, thông, dãy núi xanh mờ và thị trấn dưới thung lũng ở phía −y.

    .z(x, y) = cao độ mặt đường (gốc: 0), .slope = độ dốc (m/m), .way(y) = tim đường. Đặt chân người theo .z."""
    begin(S, far=9000.0, exposure=0.15)
    dome(S, sun=sun, nishita=0.10, air=(0.60, 0.70, 0.82), sunny=(1.7, 1.45, 1.15), clouds=0.42, lit=(1.35, 1.25, 1.10))
    way = lambda y: 1.5 * np.sin(np.asarray(y, float) * 0.075) * np.clip((abs(np.asarray(y, float)) - 3) / 14, 0, 1)

    def z(x, y, rough=True):
        x, y = np.asarray(x, float), np.asarray(y, float)
        d = x - way(y)
        base = slope * y + 1.1 * np.sin(y * 0.045) * np.clip(abs(y) / 30, 0, 1)
        side = np.clip((abs(d) - 0.85) / 5, 0, None)
        h = base + np.where(d > 0, 1.25 * side ** 1.15, -1.55 * side ** 1.1) + (fbm(x * 0.16, y * 0.16, 4, 5) - 0.5) * 2.0 * np.clip(side, 0, 1) - 0.05 * np.exp(-(d / 0.55) ** 2)
        far_ = np.hypot(x, y)
        h = np.where(far_ > 90, h * np.clip(1 - (far_ - 90) / 500, 0.0, 1) - np.clip((far_ - 90) / 500, 0, 1) * 60, h)
        return h + ((fbm(x * 2.2, y * 2.2, 6, 4) - 0.5) * 0.075 + (fbm(x * 11, y * 11, 7, 2) - 0.5) * 0.018 if rough else 0)
    xs, ys = spread(3.2, 0.055, 520, 1.055), spread(6.5, 0.055, 520, 1.055)
    X, Y = np.meshgrid(xs, ys)

    def soil(n):
        m, nt, p = R._nodes(n)
        v = R._coords(nt)
        dirt = R._ramp(nt, R._noise(nt, v, 5, 8, 0.65), [(0.35, (0.105, 0.066, 0.038)), (0.55, (0.215, 0.150, 0.092)), (0.70, (0.30, 0.225, 0.150))])
        turf = R._ramp(nt, R._noise(nt, v, 1.1, 7, 0.65), [(0.35, (0.050, 0.070, 0.018)), (0.52, (0.120, 0.120, 0.038)), (0.68, (0.235, 0.190, 0.080))])
        at = nt.nodes.new("ShaderNodeAttribute")
        at.attribute_name = "trail"
        edge = _m(nt, "ADD", at.outputs["Fac"], _m(nt, "MULTIPLY_ADD", R._noise(nt, v, 3.0, 5, 0.6), 0.9, -0.45))
        nt.links.new(_mix(nt, R._ramp(nt, edge, [(0.40, (0, 0, 0)), (0.62, (1, 1, 1))]), turf, dirt), p.inputs["Base Color"])
        p.inputs["Roughness"].default_value = 0.97
        R._bump(nt, p, R._noise(nt, v, 38, 6, 0.7), 0.8, 0.012)
        return m
    land = field("slope", xs, ys, z(X, Y), Q.mat("soil", soil))
    land.data.attributes.new("trail", "FLOAT", "POINT").data.foreach_set("value", np.clip(1.6 - abs(X - way(Y)) / 0.75, 0, 1).reshape(-1).astype(np.float32))
    one = lambda x, y: float(z(np.array([x]), np.array([y]))[0])
    rn, stone = np.random.default_rng(8), grain("stone", (0.12, 0.105, 0.09), (0.30, 0.275, 0.24), scale=9, bump=0.7, dist=0.006, rough=0.9)
    for i in range(3):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=1)
        ob = bpy.context.object
        co = np.array([tuple(v.co) for v in ob.data.vertices])
        w = 0.60 + 0.8 * fbm(co[:, 0] * 1.4 + 4 * i, co[:, 1] * 1.4 + co[:, 2] * 1.7, 30 + i, 4)
        ob.data.vertices.foreach_set("co", (co * w[:, None] * (1.0, 0.8, 0.62)).reshape(-1))
        ob.data.polygons.foreach_set("use_smooth", [True] * len(ob.data.polygons))
        ob.data.materials.append(stone)
        n = 900
        y = rn.normal(0, 7, n)
        x = way(y) + rn.normal(0, 0.75, n)
        s = 0.006 + 0.022 * rn.random(n) ** 3
        big = rn.random(n) < 0.05
        x, s = np.where(big, way(y) + np.sign(rn.normal(size=n)) * rn.uniform(1.0, 6, n), x), np.where(big, rn.uniform(0.08, 0.42, n), s)
        scatter(f"stones{i}", ob, np.stack([x, y, z(x, y) - s * 0.15, rn.uniform(0, 6.28, n), s], 1))
    off = lambda x, y: abs(x - way(y)) > 0.72 + 0.25 * np.sin(y * 3.1 + x)
    grass(S, "drygrass", (-8, 8, -8, 14), 60, 0.17, off, falloff=8, z=z, colors=((0.10, 0.105, 0.028), (0.36, 0.29, 0.115)), wind=8)
    rnd = R.rng(5)
    pines = [(s * rnd.uniform(5.5, 46), rnd.uniform(-46, 80)) for s in (-1, 1, 1) for _ in range(26)]
    trees(S, "pines", [(x, y, one(x, y) - 0.2, rnd.uniform(0.6, 1.25)) for x, y in pines if math.hypot(x, y) > 7], "pine", variants=2)
    shrubs = [(s * rnd.uniform(1.7, 9), rnd.uniform(-14, 34)) for s in (-1, 1) for _ in range(24)]
    trees(S, "scrub", [(x + float(way(y)), y, one(x + float(way(y)), y) - 0.05, rnd.uniform(0.4, 0.95)) for x, y in shrubs if math.hypot(x, y) > 2.2], "bush", "dry", 2)
    k, wood = Kit(), grain("post_wood", (0.10, 0.07, 0.045), (0.26, 0.19, 0.125), scale=4, axis=(8, 8, 0.8), bump=0.5, dist=0.004, rough=0.9)   # cọc mốc, vạch sơn chỉ đường
    for y in (6.5, 19, -9):
        x = float(way(y)) - 1.05
        k.box((0.09, 0.09, 1.15), (x, y, one(x, y) + 0.5), wood, 0.012).box((0.094, 0.094, 0.10), (x, y, one(x, y) + 0.92), col("blaze", (0.72, 0.60, 0.05), rough=0.6), 0.004)
    k.ob("posts")
    blue = [lawn_mat(f"range{i}", c, tuple(q * 1.7 for q in c), 0.05) for i, c in enumerate(((0.020, 0.036, 0.020), (0.030, 0.045, 0.040), (0.05, 0.065, 0.08)))]
    for i, (y, h, sc) in enumerate(((620, 170, 0.0034), (1500, 420, 0.0016), (3200, 900, 0.0008))):
        hills(f"range{i}", blue[i], y=y, height=h, width=y * 3.4, seed=5 + i, scale=sc, depth=y * 0.45, base=-90, ridge=True)
        ob = hills(f"range_s{i}", blue[i], y=y, height=h * 0.75, width=y * 3.4, seed=15 + i, scale=sc, depth=y * 0.45, base=-140, ridge=True)
        ob.rotation_euler = (0, 0, math.pi)
    valley = lawn_mat("valley", (0.035, 0.060, 0.018), (0.10, 0.12, 0.04), 0.02)
    plane("valley", -4000, 4000, -4000, 4000, valley, -92)
    if town:                                                                        # thị trấn mái ngói dưới thung lũng (phía −y)
        roof, wall_ = col("roof_tile", (0.32, 0.11, 0.06), rough=0.8), col("town_wall", (0.55, 0.50, 0.42), rough=0.8)
        k = Kit().box((9, 12, 6), (0, 0, 3), wall_).box((6.2, 12.6, 0.4), (-2.4, 0, 7.4), roof, 0, (0, -0.62, 0)).box((6.2, 12.6, 0.4), (2.4, 0, 7.4), roof, 0, (0, 0.62, 0))
        h = k.ob("house")
        scatter("town", h, [(rnd.gauss(-20, 90), -330 + rnd.gauss(0, 55), -92, rnd.uniform(0, 6.28), rnd.uniform(0.8, 1.5)) for _ in range(150)])
        h.hide_render = True
        Kit().box((7, 7, 26), (-10, -335, -79), wall_).lathe([(5.4, 0), (0, 15)], roof, (-10, -335, -66), n=4).ob("church")
    if people:
        climb = lambda y0, v, dx: (lambda g: (float(way(y0 + v * (g - S.total / 2) / 30)) + dx, y0 + v * (g - S.total / 2) / 30, 180, v * g / 30))
        for i, (y0, dx) in enumerate(((11.0, 0.62), (12.4, 0.75))):                   # người leo núi đi lên, đeo ba lô
            p = climb(y0, 0.55, dx)
            o = Q.bystander(S, p, "walk", shirt=((0.45, 0.10, 0.04), (0.06, 0.20, 0.28))[i], pants=(0.10, 0.09, 0.07), seed=i, name=f"hiker{i}")
            lift = Q.empty(f"hiker_up{i}")
            o.root.parent = lift
            S.move(lift, lambda g, p=p: Vector((0, 0, one(p(g)[0], p(g)[1]))))
            put("pack", Q.shared("hikepack", lambda n: Kit().box((0.30, 0.20, 0.52), (0, 0.20, 1.18), fabric("pack_cloth", (0.45, 0.20, 0.03), 500), 0.07).lathe([(0, -0.20), (0.065, -0.20), (0.065, 0.20), (0, 0.20)], fabric("mat_roll", (0.05, 0.10, 0.12), 500), (0, 0.20, 1.50), "X", 14).mesh(n)), o.root)
    sunlight(sun, 4.9, (1.0, 0.88, 0.70), 0.6)
    soft((2.6, -4.2, 1.8 - 4 * slope), (0, 0, 1.1), 70, (1.0, 0.88, 0.74), 2.8)
    dust(S, (6, 8, 3), 80, (0.08, 0.02, 0.03), (0, 0, 1.4), 0.003, (1.0, 0.90, 0.70), 0.9)
    haze(S, 30, 1100)
    return NS(z=one, way=lambda y: float(way(y)), slope=slope)


def meadow(S, time="day", road=False, wind=True, fence=True, family=True, mown=None):
    """Đồng cỏ hạ cánh (road=False) hoặc đường quê giữa ruộng lúa mì (road=True, chạy dọc y, lúa nghiêng theo gió ngược +y).

    mown(x, y) → True ở chỗ cỏ đã cắt sát (máy đặt thấp, cỏ không che vật chính). time = "day" | "evening". Đường: rộng 3.6 m, tim x = 0. Có hàng cây, trang trại đỏ, cuộn rơm, đồi xa."""
    begin(S, far=5000.0, exposure=0.15 if time == "day" else 0.32)
    even = time == "evening"
    sun = (-50, 7) if even else (-55, 40)
    dome(S, sun=sun, nishita=0.10, air=(0.76, 0.52, 0.46) if even else (0.66, 0.74, 0.84), sunny=(2.9, 1.45, 0.65) if even else (1.6, 1.42, 1.2), clouds=0.45, lit=(1.7, 1.0, 0.72) if even else (1.3, 1.24, 1.14), shade=(0.50, 0.40, 0.48) if even else (0.52, 0.58, 0.68))
    xs, ys = spread(8, 0.5, 700, 1.12), spread(10, 0.5, 700, 1.12)
    X, Y = np.meshgrid(xs, ys)
    z = lambda x, y: (fbm(x * 0.02, y * 0.02, 6, 4) - 0.5) * 5.0 * np.clip((np.hypot(x, y) - 12) / 60, 0, 1) * (np.clip((abs(x) - 3) / 12, 0, 1) if road else 1)
    one = lambda x, y: float(z(np.array([x], float), np.array([y], float))[0])
    ground = lawn_mat("meadow", (0.035, 0.070, 0.014), (0.105, 0.150, 0.035)) if not road else lawn_mat("stubble", (0.085, 0.060, 0.022), (0.24, 0.165, 0.06))
    field("meadow", xs, ys, z(X, Y) - (0.05 * (abs(X) < 2.2) if road else 0), ground)
    if road:
        k = Kit()
        k.grid([[(-1.8, y, 0.0), (1.8, y, 0.0)] for y in np.linspace(-160, 420, 50)], asphalt_mat())
        for s in (-1, 1):
            k.box((0.08, 580, 0.003), (s * 1.62, 130, 0.004), col("line_white", (0.62, 0.61, 0.57), rough=0.7))
        for i in range(26):                                                        # cọc tiêu có phản quang
            for s in (-1, 1):
                k.box((0.09, 0.05, 0.95), (s * 2.35, -60 + 16 * i, 0.47), col("marker", (0.66, 0.65, 0.62), rough=0.5), 0.01).box((0.092, 0.052, 0.12), (s * 2.35, -60 + 16 * i, 0.80), col("marker_red", (0.50, 0.05, 0.02), rough=0.3), 0.004)
        k.ob("road")
        rn = np.random.default_rng(6)                                              # lúa mì: thân, bông, nghiêng theo gió
        for v in range(3):
            k, m, ear = Kit(), _leafmat("wheat", (0.30, 0.18, 0.045), (0.62, 0.42, 0.13)), _leafmat("wheat_ear", (0.45, 0.28, 0.08), (0.74, 0.52, 0.19))
            for _ in range(15):
                a, r, h = rn.uniform(0, 6.28), 0.15 * math.sqrt(rn.random()), rn.uniform(0.68, 0.92)
                p = Vector((r * math.cos(a), r * math.sin(a), 0))
                tip = p + Vector((rn.uniform(-0.04, 0.04), 0.16 + rn.uniform(-0.03, 0.05), h))
                k.tube([p, p.lerp(tip, 0.5) - Vector((0, 0.03, 0)), tip], 0.0022, m, n=3).tube([tip, tip + Vector((0, 0.035, 0.045)), tip + Vector((0, 0.085, 0.055))], 0.0085, ear, n=5, radii=[0.6, 1.0, 0.3])
            c = k.ob(f"wheat{v}")
            S.move(c, lambda g, v=v: Matrix.Rotation(-(0.16 + 0.11 * math.sin(g / 30 * 2.3 + v * 2.0) + 0.05 * math.sin(g / 30 * 5.7 + v)) * (1 if wind else 0.3), 4, "X"))
            n = 5200
            x, y = rn.uniform(2.75, 17, n) * np.sign(rn.normal(size=n)), rn.uniform(-14, 48, n)
            scatter(f"wheats{v}", c, np.stack([x, y, z(x, y) - 0.02, rn.uniform(-0.4, 0.4, n), rn.uniform(0.85, 1.15, n)], 1))
        grass(S, "verge", (-2.8, 2.8, -9, 16), 120, 0.11, lambda x, y: (abs(x) > 1.86) & (abs(x) < 2.75), falloff=10, colors=((0.05, 0.085, 0.015), (0.20, 0.22, 0.05)), wind=9)
        far_wheat = lawn_mat("wheatfar", (0.26, 0.165, 0.050), (0.46, 0.32, 0.105), 2)
        for s in (-1, 1):
            plane(f"wheatfar{s}", s * 16, s * 120, -120, 260, far_wheat, 0.72)
    else:
        grass(S, "grass", (-11, 11, -9, 18), 70, 0.13, (lambda x, y: ~mown(x, y)) if mown else None, falloff=9, z=z, colors=((0.035, 0.080, 0.014), (0.16, 0.22, 0.045)), wind=8)
    rnd = R.rng(31)
    trees(S, "line", [(x, y, one(x, y) - 0.1, rnd.uniform(0.9, 1.5)) for x, y in [(-60 + 5.5 * i + rnd.uniform(-1, 1), 74 + rnd.uniform(-3, 9)) for i in range(24)] + [(-40 - rnd.uniform(0, 30), rnd.uniform(-70, 60)) for _ in range(20)] + [(-70 + 7 * i, -85 + rnd.uniform(-5, 5)) for i in range(20)] if not road or abs(x) > 6], "oak", variants=2)
    k, red, white, roof = Kit(), grain("barn_red", (0.19, 0.030, 0.022), (0.30, 0.055, 0.038), scale=3, axis=(8, 8, 0.4), bump=0.4, dist=0.008, rough=0.8), col("trim_white", (0.66, 0.65, 0.61), rough=0.6), grain("barn_roof", (0.11, 0.115, 0.12), (0.20, 0.205, 0.21), scale=2, axis=(8, 0.3, 0.3), bump=0.4, dist=0.02, rough=0.55, metal=0.4)
    k.box((11, 16, 5.2), (0, 0, 2.6), red)
    k.add([(-5.5, -8, 5.2), (5.5, -8, 5.2), (0, -8, 9.2), (-5.5, 8, 5.2), (5.5, 8, 5.2), (0, 8, 9.2)], [(0, 1, 2), (4, 3, 5)], red, False)
    for s in (-1, 1):
        k.box((7.1, 17, 0.16), (s * 2.9, 0, 7.2), roof, 0, (0, s * 0.63, 0)).box((0.18, 0.1, 5.2), (s * 5.4, -8.05, 2.6), white).tube([(s * 1.7, -8.06, 0.1), (-s * 0.0, -8.06, 1.9), (s * 1.7, -8.06, 3.7)], 0.07, white, n=4)
    k.box((3.6, 0.1, 3.8), (0, -8.02, 1.9), white).box((3.4, 0.12, 3.6), (0, -8.03, 1.9), red).box((1.0, 0.1, 1.0), (0, -8.05, 6.6), white)
    k.ob("barn", None, (34, 88, one(34, 88))).rotation_euler = (0, 0, 0.5)
    Kit().lathe([(2.0, 0), (2.0, 11), (1.75, 12.2), (1.0, 13.1), (0, 13.4)], col("silo", (0.45, 0.46, 0.47), rough=0.35, metal=0.8), n=28).ob("silo", None, (44, 84, one(44, 84)))
    hay = Kit().lathe([(0, -0.62), (0.70, -0.62), (0.75, -0.57), (0.75, 0.57), (0.70, 0.62), (0, 0.62)], grain("hay", (0.30, 0.20, 0.07), (0.58, 0.42, 0.17), scale=26, axis=(1, 0.15, 1), bump=1.0, dist=0.03, rough=1.0), (0, 0, 0.74), "Y", 32).ob("hay")
    scatter("bales", hay, [(x, y, one(x, y), rnd.uniform(0, 3.1), 1) for x, y in ((-14, 32), (-22, 41), (-9, 50), (16, 36), (24, 47), (-30, 26), (11, 58), (20, -30), (-18, -38))] if not road else [(-60, 90, 0, 0, 1)])
    if fence and not road:
        k, post = Kit(), grain("cedar", (0.13, 0.075, 0.042), (0.30, 0.19, 0.115), scale=3.4, axis=(9, 9, 0.7), bump=0.35, dist=0.004, rough=0.8)
        for i in range(24):
            x = -34 + 2.8 * i
            k.box((0.11, 0.11, 1.25), (x, 24, one(x, 24) + 0.55), post, 0.01)
            for zz in (0.45, 0.95):
                k.box((2.8, 0.035, 0.11), (x + 1.4, 24, one(x + 1.4, 24) + zz), post, 0.004)
        k.ob("fence")
    if family and not road:
        for i, (x, s) in enumerate(((2.6, 1.0), (3.5, 0.96), (4.2, 0.66), (2.0, 0.58))):
            Q.bystander(S, lambda g, x=x: (x, 24.8, 0, 0), "stand", shirt=((0.45, 0.10, 0.05), (0.62, 0.58, 0.50), (0.70, 0.45, 0.05), (0.08, 0.28, 0.42))[i], pants=(0.05, 0.07, 0.12), seed=i, size=s, name=f"family{i}")
    hills("farhills", lawn_mat("farhill", (0.030, 0.050, 0.020), (0.085, 0.105, 0.045), 0.1), y=700, height=120, width=3200, seed=8, scale=0.0028, depth=500)
    ob = hills("farhills2", Q.mats_get("farhill"), y=700, height=90, width=3200, seed=12, scale=0.0028, depth=500)
    ob.rotation_euler = (0, 0, math.pi)
    sunlight(sun, 4.6 if not even else 3.9, (1.0, 0.90, 0.76) if not even else (1.0, 0.54, 0.27), 0.7)
    soft((2.6, -4.4, 2.6), (0, 0, 1.0), 70, (1.0, 0.90, 0.80) if not even else (1.0, 0.72, 0.52), 2.8)
    haze(S, 30, 620 if not even else 420)
    return NS(z=one)


# ================================================================ 12. sân vận động, sân bóng
def _track(k, z=0.0, lanes=8):
    """Đường chạy đỏ 400 m: hai đoạn thẳng dọc x, nằm quanh sân cỏ."""
    red, white = grain("tartan", (0.26, 0.050, 0.028), (0.38, 0.082, 0.046), scale=160, bump=0.7, dist=0.003, rough=0.85), col("line_white", (0.62, 0.61, 0.57), rough=0.7)
    path = lambda r, a: ((42.2 if math.cos(a) > 0 else -42.2) + r * math.cos(a), 36.5 + r * math.sin(a))
    ang = np.concatenate([np.linspace(-math.pi / 2, math.pi / 2 - 1e-4, 40), np.linspace(math.pi / 2 + 1e-4, 1.5 * math.pi, 40)])
    ring = lambda r0, r1, m, h: k.grid([[(*path(r, a), h) for r in (r0, r1)] for a in [*ang, ang[0]]], m)
    ring(36.5, 36.5 + 1.22 * lanes + 0.6, red, z + 0.004)
    for i in range(lanes + 1):
        ring(36.8 + 1.22 * i, 36.85 + 1.22 * i, white, z + 0.007)
    return path


def stadium(S, time="day", field_="throw", people=True, full=0.75):
    """Sân điền kinh: vòng đẩy tạ bê tông ở gốc (đường kính 2.135 m, có bệ chắn trắng phía −y), hình quạt vạch trắng mở về −y… nhưng máy quay thường nhìn +y nên sau lưng người là đường chạy đỏ, khán đài đông người, giàn đèn.

    time = "day" | "evening" | "night". field_ = "throw" | "none" (sân trống, vẽ thêm tuỳ phim). full = tỉ lệ ghế có người (0.12 cho sân trường). .ring_r = 1.0675, .turf(y) cao 0."""
    look = {"day": ((-50, 44), 0.10, (0.66, 0.73, 0.82), (1.5, 1.38, 1.2), 4.7, (1.0, 0.93, 0.82), False), "evening": ((-52, 9), 0.09, (0.74, 0.52, 0.46), (2.7, 1.45, 0.72), 3.9, (1.0, 0.60, 0.32), True), "night": ((-40, 12), 0, (0.030, 0.034, 0.050), (0.045, 0.045, 0.06), 0, (1, 1, 1), True)}[time]
    sun, ni, air, sunny, power, tint, lamps = look
    begin(S, far=1500.0, exposure=0.15 if time == "day" else 0.32)
    dome(S, sun=sun, nishita=ni, stops=None if ni else [(0.0, (0.022, 0.028, 0.048)), (0.3, (0.004, 0.007, 0.018)), (1.0, (0.001, 0.002, 0.007))], air=air, sunny=sunny, clouds=0.42 if ni else 0.0, lit=tuple(q * 1.3 for q in tint), stars=0.0 if ni else 0.25)
    turf = grain("turf", (0.030, 0.075, 0.014), (0.075, 0.140, 0.028), scale=6, bump=0.8, dist=0.02, rough=1.0)
    k = Kit()
    for i in range(24):                                                            # cỏ cắt sọc
        k.grid([[(-96 + 8 * i, y, 0.0), (-88 + 8 * i, y, 0.0)] for y in (-130, 82)], turf if i % 2 else grain("turf2", (0.038, 0.092, 0.018), (0.092, 0.170, 0.035), scale=6, bump=0.8, dist=0.02, rough=1.0))
    white, conc = col("line_white", (0.62, 0.61, 0.57), rough=0.7), grain("ring_conc", (0.20, 0.195, 0.185), (0.34, 0.33, 0.31), scale=30, bump=0.35, dist=0.002, rough=0.8)
    mx = Matrix.Translation((0, -51.0, 0))
    q = Kit()
    _track(q)
    q.ob("track", None, mx.translation)
    if field_ == "throw":
        k.lathe([(0, 0.006), (1.0675, 0.006)], conc, n=72).lathe([(1.0675, 0.0), (1.0675, 0.022), (1.074, 0.026), (1.080, 0.022), (1.080, 0.0)], col("ring_steel", (0.55, 0.55, 0.54), rough=0.35, metal=0.9), n=96)
        k.lathe([(1.08, 0.012), (1.75, 0.010), (1.76, 0)], grain("ring_apron", (0.24, 0.045, 0.028), (0.34, 0.075, 0.045), scale=120, bump=0.6, dist=0.003, rough=0.85), n=72)
        bow = [[(r * math.sin(a), -r * math.cos(a), z) for r, z in ((1.076, 0.006), (1.076, 0.100), (1.082, 0.106), (1.190, 0.106), (1.198, 0.100), (1.198, 0.006))] for a in np.linspace(-0.56, 0.56, 24)]
        k.grid(bow, col("toe_board", (0.68, 0.67, 0.64), rough=0.45, coat=0.2), smooth=False)
        for s in (-1, 1):
            a = math.radians(17.46) * s
            k.box((0.05, 28, 0.004), (15.2 * math.sin(a), -15.2 * math.cos(a), 0.008), white, 0, (0, 0, a)).box((0.75, 0.05, 0.006), (s * 1.46, 0, 0.014), white)
        for r in (8, 12, 16, 20):
            k.grid([[(q_ * math.sin(a), -q_ * math.cos(a), 0.006) for q_ in (r - 0.025, r + 0.025)] for a in np.linspace(-0.305, 0.305, 20)], white)
        for i in range(3):                                                         # giá để tạ, bảng khoảng cách trơn, ghế
            Kit().ball((0, 0, 0.0), 0.0605, grain("cast_iron", (0.022, 0.021, 0.021), (0.12, 0.115, 0.11), scale=60, bump=0.5, dist=0.0015, rough=0.5, metal=0.75), 28).ob(f"spare{i}", None, (2.55 + 0.17 * i, 1.7, 0.42))
        k.box((0.75, 0.24, 0.03), (2.72, 1.7, 0.345), col("rack_red", (0.45, 0.03, 0.02), rough=0.4), 0.006).box((0.03, 0.22, 0.34), (2.40, 1.7, 0.17), col("rack_red", (0.45, 0.03, 0.02))).box((0.03, 0.22, 0.34), (3.04, 1.7, 0.17), col("rack_red", (0.45, 0.03, 0.02)))
        for r in (8, 12, 16, 20):
            k.box((0.42, 0.03, 0.30), (-(r * 0.31 + 0.6), -r * 0.95, 0.24), white, 0.01).box((0.36, 0.034, 0.24), (-(r * 0.31 + 0.6), -r * 0.95, 0.24), col("board_blue", (0.02, 0.08, 0.26), rough=0.5), 0.01)
    k.ob("field")
    bare = (lambda x, y: np.hypot(x, y) > 1.78) if field_ == "throw" else None
    grass(S, "turfgrass", (-8, 8, -9, 7), 150, 0.038, bare, falloff=6, colors=((0.030, 0.080, 0.014), (0.105, 0.185, 0.035)), wind=2)
    back = stands("main", lambda u: ((-78 + 156 * u, 36.0), (0, 1)), rows=20, S=S, fill=full, people=people, seat=(0.05, 0.12, 0.32))
    stands("curve_l", lambda u: ((-92.0, -52 + 75 * u), (-1, 0)), rows=12, S=S, fill=full, people=people, seat=(0.05, 0.12, 0.32), seed=8)
    stands("curve_r", lambda u: ((92.0, 23 - 75 * u), (1, 0)), rows=12, S=S, fill=full, people=people, seat=(0.05, 0.12, 0.32), seed=9)
    k, st, roof = Kit(), col("mast_steel", (0.35, 0.36, 0.37), rough=0.4, metal=0.9), col("roof_white", (0.60, 0.61, 0.62), rough=0.5)
    k.grid([[(x, 36 + y, z) for y, z in ((2.0, 16.4), (8.0, 15.6), (18.5, 14.2))] for x in np.linspace(-80, 80, 20)], roof)          # mái che cong, giàn, cột
    k.box((160, 0.3, 1.0), (0, 54.5, 7), roof)
    for i in range(17):
        x = -80 + 10 * i
        k.tube([(x, 54.4, 0), (x, 54.4, 14.3), (x, 38, 16.4)], 0.16, st, n=8)
    lit = col("flood", (1.0, 0.97, 0.90), glow=30.0 if lamps else 1.0)
    for x, y in ((-88, 46), (88, 46), (-104, -70), (104, -70)):                    # cột đèn cao áp LED
        k.tube([(x, y, 0), (x, y, 34)], 0.45, st, n=10, radii=[1.3, 0.6])
        a = math.atan2(-x, y + 14)
        t = Matrix.Translation((x, y, 34)) @ Matrix.Rotation(a, 4, "Z")
        k.box((7.4, 0.25, 4.4), (0, 0, 0.8), st, 0.05, mx=t)
        for i in range(6):
            for j in range(4):
                k.box((0.95, 0.12, 0.72), (-2.9 + 1.16 * i, -0.24, -0.85 + 1.08 * j), lit, 0.03, mx=t)
        if lamps:
            li = bpy.data.lights.new("floodlight", "SPOT")
            li.energy, li.color, li.spot_size, li.spot_blend, li.shadow_soft_size = 420000 if time == "night" else 130000, (1.0, 0.96, 0.90), 1.1, 0.6, 1.5
            ob = put("floodlight", li, None, (x, y, 35))
            R.aim(ob, (0, 10, 0))
    k.box((22, 0.8, 9), (0, 55.5, 20.5), st, 0.1).box((21, 0.2, 8.2), (0, 55.05, 20.5), col("big_screen", (0.02, 0.10, 0.20), glow=1.4), 0.02)   # màn hình lớn: chỉ có vệt sáng, không chữ
    for i in range(7):
        k.box((2.0, 0.06, 1.0 + 0.8 * i % 5), (-7.5 + 2.5 * i, 54.9, 17.4 + (1.0 + 0.8 * i % 5) / 2), col("screen_bar", (0.20, 0.65, 0.95), glow=3.0), 0.02)
    k.ob("structures")
    ads = Kit()
    for i in range(24):                                                            # băng rôn màu trơn quanh đường chạy
        ads.box((5.8, 0.12, 0.9), (-72 + 6.1 * i, 34.4, 0.45), col(f"ad{i % 4}", ((0.02, 0.10, 0.28), (0.55, 0.54, 0.50), (0.42, 0.05, 0.03), (0.03, 0.16, 0.13))[i % 4], rough=0.5), 0.02)
    ads.ob("boards")
    if people:                                                                     # vận động viên khởi động, trọng tài đứng xa
        Q.bystander(S, lambda g: (-26 + 4.6 * (g - S.total / 2) / 30, 24.2, 90, 4.6 * g / 30), "run", shirt=(0.65, 0.30, 0.02), pants=(0.03, 0.03, 0.05), seed=1, name="lane_runner")
        Q.bystander(S, lambda g: (-30 + 4.2 * (g - S.total / 2) / 30, 27.9, 90, 4.2 * g / 30), "run", shirt=(0.04, 0.28, 0.20), pants=(0.03, 0.03, 0.05), seed=3, name="lane_runner2")
        for i, (x, y, a) in enumerate(((3.6, 9.5, -20), (4.6, 10.0, 10), (-7.5, 11, 25))):
            Q.bystander(S, lambda g, x=x, y=y, a=a: (x, y, a, 0), "stand", shirt=((0.62, 0.60, 0.55), (0.62, 0.60, 0.55), (0.05, 0.13, 0.36))[i], pants=(0.05, 0.05, 0.06), seed=i, name=f"official{i}")
    trees(S, "outside", [(-150 + 15 * i, 84 + (i * 7) % 12, 0, 1.6) for i in range(21)], "oak", variants=2, wind=0)
    if power:
        sunlight(sun, power, tint, 0.6)
    if lamps:
        R.area((-10, -9, 9), (0, 0, 1), 1500 if time == "night" else 500, (1.0, 0.95, 0.88), 2.0).visible_camera = False
        R.area((9, 10, 8), (0, 0, 1), 1700 if time == "night" else 500, (0.72, 0.84, 1.0), 1.6).visible_camera = False
    soft((2.6, -4.6, 2.4), (0, 0, 1.1), 65, (1.0, 0.90, 0.80), 2.8)
    haze(S, 40, 520)
    return NS(ring_r=1.0675, stands=back)


def soccer_field(S, time="evening", people=True):
    """Sân bóng khu phố buổi tối: gốc ở đường biên (vạch trắng chạy theo x tại y = 0), sân ở phía −y, khung thành ở (−30, −32); sau lưng (+y) là hàng rào lưới, đèn, cây, vài khán giả sau người ném biên."""
    even = time != "day"
    sun = (-52, 6) if even else (-50, 40)
    begin(S, far=900.0, exposure=0.35 if even else 0.15)
    dome(S, sun=sun, nishita=0.09, air=(0.66, 0.46, 0.44) if even else (0.66, 0.74, 0.84), sunny=(2.6, 1.3, 0.6) if even else (1.5, 1.4, 1.2), clouds=0.4, lit=(1.6, 0.98, 0.72) if even else (1.3, 1.24, 1.14))
    k, white = Kit(), col("line_white", (0.68, 0.68, 0.65), rough=0.8)
    for i in range(18):
        k.grid([[(-72 + 8 * i, y, 0.0), (-64 + 8 * i, y, 0.0)] for y in (-90, 60)], grain(f"turf{i % 2}", *(((0.030, 0.078, 0.014), (0.078, 0.145, 0.028)), ((0.040, 0.096, 0.018), (0.096, 0.176, 0.036)))[i % 2], scale=6, bump=0.8, dist=0.02, rough=1.0))
    k.box((100, 0.12, 0.003), (0, 0, 0.004), white).box((0.12, 64, 0.003), (-30, -32, 0.004), white).box((0.12, 64, 0.003), (18, -32, 0.004), white)
    ring = [[(18 + r * math.cos(a), -32 + r * math.sin(a), 0.004) for r in (9.09, 9.21)] for a in np.linspace(0, math.tau, 80)]
    k.grid(ring, white)
    st = col("fence_steel", (0.10, 0.11, 0.115), rough=0.5, metal=0.6)
    for i in range(26):                                                            # rào lưới thép sau đường biên
        k.tube([(-50 + 4 * i, 9, 0), (-50 + 4 * i, 9, 3.6)], 0.035, st, n=7)
    for z in (0.08, 1.8, 3.58):
        k.tube([(-50, 9, z), (50, 9, z)], 0.022, st, n=6)
    for i in range(300):
        x = -24 + 0.16 * i
        k.tube([(x, 9, 0.05), (x + 1.8, 9, 3.58)], 0.0028, st, n=3).tube([(x + 1.8, 9, 0.05), (x, 9, 3.58)], 0.0028, st, n=3)
    for x in (-46, -16, 16, 46):                                                    # cột đèn sân
        k.tube([(x, 11, 0), (x, 11, 12)], 0.13, st, n=10, radii=[1.3, 0.8]).box((2.2, 0.2, 0.7), (x, 10.8, 12.2), st, 0.03, (0.5, 0, 0)).box((2.0, 0.04, 0.55), (x, 10.68, 12.1), col("flood", (1.0, 0.97, 0.90), glow=26 if even else 1), 0.01, (0.5, 0, 0))
        if even:
            li = R.area((x, 10.4, 12), (x * 0.5, -6, 0), 2600, (1.0, 0.95, 0.86), 1.6, size_y=0.6)
            li.visible_camera = False
    for s in (-1, 1):                                                              # khung thành nhỏ bên trái xa
        k.tube([(-30, -32 + s * 3.66, 0), (-30, -32 + s * 3.66, 2.44)], 0.06, white, n=12)
    k.tube([(-30, -35.66, 2.44), (-30, -28.34, 2.44)], 0.06, white, n=12)
    k.box((3.4, 0.5, 0.05), (6.5, 6.4, 0.44), col("dug_seat", (0.30, 0.31, 0.32), rough=0.4), 0.01).box((0.05, 0.4, 0.44), (5.2, 6.4, 0.22), st).box((0.05, 0.4, 0.44), (7.8, 6.4, 0.22), st)
    k.ob("pitch")
    grass(S, "turfgrass", (-7, 7, -8, 8), 150, 0.035, falloff=6, colors=((0.030, 0.082, 0.014), (0.110, 0.195, 0.036)), wind=2)
    rnd = R.rng(2)
    trees(S, "behind", [(-60 + 6 * i, 18 + rnd.uniform(0, 14), 0, rnd.uniform(0.9, 1.4)) for i in range(21)], "oak", variants=2)
    trees(S, "far_side", [(-80 + 8 * i, -100 + rnd.uniform(-8, 0), 0, rnd.uniform(1.0, 1.5)) for i in range(21)], "oak", variants=1, wind=0)
    trees(S, "hedge", [(-52 + 1.5 * i, 12.6 + rnd.uniform(-0.5, 0.5), 0, rnd.uniform(1.5, 2.2)) for i in range(70)], "bush", variants=2, wind=1)
    trees(S, "wood", [(-110 + 5.6 * i, 44 + rnd.uniform(0, 26), 0, rnd.uniform(1.2, 1.9)) for i in range(40)], "oak", variants=1, wind=0)
    if people:
        for i, x in enumerate((-3.2, -2.4, 2.8, 3.7, 9.0)):
            Q.bystander(S, lambda g, x=x, i=i: (x, 10.2 + 0.3 * (i % 2), 0, 0), "stand", shirt=((0.45, 0.08, 0.05), (0.55, 0.52, 0.45), (0.06, 0.16, 0.30), (0.60, 0.40, 0.05), (0.10, 0.10, 0.11))[i], seed=i, name=f"fan{i}")
        for i, (x, y, v) in enumerate(((-9, -13, 2.6), (8, -17, 2.2), (-14, -24, 2.9), (3, -28, 2.4))):
            Q.bystander(S, lambda g, x=x, y=y, v=v: (x + v * (g - S.total / 2) / 30 * (1 if v > 2.5 else -1), y, 90 if v > 2.5 else -90, v * g / 30), "run", shirt=(0.03, 0.32, 0.12) if i % 2 else (0.60, 0.58, 0.54), pants=(0.02, 0.02, 0.025), seed=i, name=f"player{i}")
    sunlight(sun, 3.6 if even else 4.7, (1.0, 0.54, 0.28) if even else (1.0, 0.93, 0.82), 0.8)
    soft((2.6, -4.4, 2.5), (0, 0, 1.2), 85, (1.0, 0.92, 0.82), 2.4)
    haze(S, 30, 300)
    return NS(line=0.0)
