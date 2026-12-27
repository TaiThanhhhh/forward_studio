"""Phim kẹt xe ma: trong dây thần kinh, ba xa lộ, cầu kiến, về nhà (C06 giữa, C12, C14, C17)."""
import math

import bpy
import inside
import moves
import numpy as np
import places
import places_city
import props as Q
import rig as R
from mathutils import Matrix, Vector
from traffic_kit import Cars, DAN, DANIEL, FAMILY, FPS, Road, TAU, Y0, beams, cockpit, crew, ease, fill, fleet, flow, gut, highway, real_car, shoe_light, st, thin


# ================================================================ C06 giữa: xung sáng nhảy dọc bó sợi thần kinh
def c06nerve(S):
    """Bên trong dây thần kinh: xung nhảy từ eo này sang eo kia của bao myelin, máy bay theo giữa bó sợi."""
    S.inside, S.near, S.far = True, 0.02, 60.0
    f0 = S.f("C06", "about")
    head = lambda g: 2.7 + (g - f0) / FPS * 8.0
    S.track("spark", lambda g: Vector((0, head(g), 0)))
    if S.ghost:
        return
    S.sky((0.050, 0.014, 0.010), 0.5)

    def glow(n, base, hot, wide, peak, late):
        m = R.flesh(n, tuple(c * 0.55 for c in base), base, scale=9, bump=0.35, dist=0.012, sss_scale=0.05, wet=0.8, glow=hot)
        nt = m.node_tree
        q = inside.Nodes(nt)
        pos, sep, at = nt.nodes.new("ShaderNodeNewGeometry"), nt.nodes.new("ShaderNodeSeparateXYZ"), nt.nodes.new("ShaderNodeValue")
        nt.links.new(pos.outputs["Position"], sep.inputs[0])
        S.value(at.outputs[0], "default_value", lambda g: head(g) - late)
        gap = q.op("SUBTRACT", sep.outputs["Y"], at.outputs[0])
        wrap = q.op("ABSOLUTE", q.op("SUBTRACT", q.op("FRACT", q.op("ADD", q.op("DIVIDE", gap, 9.0), 100.5)), 0.5))
        nt.links.new(q.op("MULTIPLY", q.op("SUBTRACT", 1.0, q.step(wrap, 0.0, wide), clamp=True), peak), nt.nodes["Principled BSDF"].inputs["Emission Strength"])
        return m
    rnd, tone = R.rng(8), [(0.42, 0.27, 0.23), (0.34, 0.19, 0.18), (0.46, 0.33, 0.27)]
    mats = [(glow(f"sheath{v}", tone[v], (1.0, 0.22, 0.05), 0.055, 4.5, late), glow(f"node{v}", (0.90, 0.60, 0.40), (1.0, 0.50, 0.14), 0.075, 34.0, late)) for v, late in enumerate((0.0, 2.6, 5.4))]
    spots = [(0.34 * math.cos(a), 0.34 * math.sin(a) - 0.05, 0.10) for a in (3.9, 5.5)]
    for ring, n in ((0.72, 8), (1.10, 13), (1.52, 18)):
        spots += [(ring * math.cos(q) * rnd.uniform(0.92, 1.08), ring * math.sin(q) * rnd.uniform(0.92, 1.08), rnd.uniform(0.11, 0.165)) for q in (math.tau * (j + rnd.uniform(-0.2, 0.2)) / n for j in range(n))]
    kits = [Q.Kit() for _ in range(3)]
    for j, (x, z, r) in enumerate(spots):
        v, ph = (0 if j < 2 else j % 3), rnd.uniform(0, 6)
        way = lambda y, x=x, z=z, ph=ph: Vector((x + 0.07 * math.sin(y * 0.8 + ph), y, z + 0.06 * math.cos(y * 0.65 + ph * 2)))
        y, sheath, node = -3.0 + rnd.uniform(0, 2.0), mats[v][0], mats[v][1]
        while y < 24:
            ln = rnd.uniform(1.7, 2.2)
            us = (0.0, 0.03, 0.08, 0.2, 0.4, 0.6, 0.8, 0.92, 0.97, 1.0)
            kits[v].tube([way(y + ln * u) for u in us], 1.0, sheath, n=18, radii=[r * w for w in (0.42, 0.82, 0.97, 1.0, 1.0, 1.0, 1.0, 0.97, 0.82, 0.42)])
            kits[v].tube([way(y + ln + e) for e in (-0.05, 0.05, 0.14, 0.22)], 1.0, node, n=12, radii=[r * 0.40] * 4)
            y += ln + 0.17
    for v, k in enumerate(kits):
        k.ob(f"bundle{v}")
    web = R.flesh("glia", (0.24, 0.07, 0.06), (0.52, 0.22, 0.17), scale=5, bump=0.4, dist=0.02, sss_scale=0.06, wet=0.7)
    k = Q.Kit().grid([[((2.0 + 0.12 * math.sin(a * 5 + y)) * math.cos(a), y, (2.0 + 0.12 * math.sin(a * 5 + y)) * math.sin(a)) for a in np.linspace(0, math.tau, 48)] for y in np.arange(-3, 26, 0.5)], web)
    for _ in range(70):
        a, y, q = rnd.uniform(0, 6.28), rnd.uniform(0, 20), rnd.uniform(0.8, 1.6)
        p = Vector((q * math.cos(a), y, q * math.sin(a)))
        k.tube([p, p + Vector((rnd.uniform(-0.3, 0.3), 0.25, rnd.uniform(-0.3, 0.3))), p + Vector((rnd.uniform(-0.6, 0.6), rnd.uniform(0.3, 0.8), rnd.uniform(-0.6, 0.6)))], 0.012, web, n=6)
    k.ob("glia")
    li = bpy.data.lights.new("spark", "POINT")
    li.energy, li.color, li.shadow_soft_size = 9, (1.0, 0.42, 0.14), 0.25
    S.move(Q.put("spark", li), lambda g: Vector((0.05, head(g) + 0.3, -0.10)))


# ================================================================ C12: ba xa lộ, cùng một vệt đỏ
def three(kind):
    """Cùng máy, cùng vệt đỏ, cùng đồng hồ: tuyết giữa rừng thông · bờ biển nắng · thành phố đêm."""
    def stage(S):
        f0, mid = S.f("C12", 0), 24
        road = Road(S, [(f0, mid * TAU - 1.6, 1.9)], ref=flow(mid, mid * TAU + 6)[0])
        S.track("mid", lambda _g: Vector((14, Y0, 0)))
        if S.ghost:
            return
        near = {"snow": lambda n, q, _k: ([(x, y + 0.0, z, w * 1.15) for x, y, z, w in q], "pine", "snowy"), "coast": lambda n, q, k: ([p for p in q if p[0] < 0], k, "summer"),
                "night": lambda n, q, k: ([p for p in q if p[0] < 0 and n == "shrub"], k, "summer")}[kind]
        p = highway(S, kind, wild=near, city=False, gantry=False, clouds=0.45)
        fleet(S, road, span=(-110, 260), near=26, first=6, last=60)
        if kind == "snow":
            white = Q.grain("road_snow", (0.50, 0.55, 0.64), (0.80, 0.83, 0.88), scale=2.5, bump=0.5, dist=0.02, rough=0.9)
            for n in ("bank0", "bank1", "farhills"):
                for ob in [o for o in bpy.data.objects if o.name.startswith(n)]:
                    ob.data.materials.clear()
                    ob.data.materials.append(white)
            rn = np.random.default_rng(4)
            places.trees(S, "deep_fir", [(x, y, p.z(x, y) - 0.1, rn.uniform(1.0, 1.7)) for x, y in zip(rn.uniform(27, 74, 120), rn.uniform(60, 420, 120), strict=True)], "pine", "snowy", variants=1)
            k = Q.Kit()
            for x, w in ((20.9, 0.75), (8.1, 0.45), (6.0, 0.45)):                       # tuyết ủi dồn hai mép
                ys = np.arange(20, 420, 1.2)
                hh = 0.35 + 0.30 * places.fbm(ys * 0.5, ys * 0 + x, 6, 4)
                k.grid([[(x - w * math.cos(a), y, h * w * 1.3 * math.sin(a)) for a in np.linspace(0, math.pi, 9)] for y, h in zip(ys, hh, strict=True)], white)
            k.ob("plough")
            places.snow(S, box=(34, 60, 16), n=1500, speed=1.3, center=(14, Y0 - 12, 7), r=0.030, layers=2)
        if kind == "coast":
            for n in ("bank1", "farhills"):
                for ob in [o for o in bpy.data.objects if o.name.startswith(n)]:
                    bpy.data.objects.remove(ob)
            xs, ys = 22.4 + np.linspace(0, 1, 40) ** 1.3 * 30, np.linspace(-40, 520, 260)
            X, Y = np.meshgrid(xs, ys)
            d = np.clip((X - 22.6) / 16, 0, 1)
            z = -9.5 * d ** 0.8 + (places.fbm(X * 0.22, Y * 0.22, 9) - 0.5) * 5.0 * np.clip((X - 23.4) / 5, 0, 1) - 0.04
            places.field("cliff", xs, ys, z, Q.grain("cliff", (0.19, 0.145, 0.095), (0.44, 0.35, 0.24), scale=0.7, bump=0.8, dist=0.15, rough=0.9))
            sea = Q.grain("sea", (0.004, 0.075, 0.115), (0.012, 0.150, 0.185), scale=0.9, axis=(1, 2.2, 1), bump=0.7, dist=0.16, rough=0.34)
            sea.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.22
            places.plane("sea", 24, 2600, -300, 2600, sea, -8.0)
            foam = Q.col("foam", (0.86, 0.90, 0.90), rough=0.9)
            k = Q.Kit()
            rn = np.random.default_rng(6)
            for x0, lift in ((37.0, 0.05), (39.6, 0.04), (43.5, 0.03)):
                yy = np.arange(-20, 500, 1.5)
                ww = 0.5 + 1.1 * places.fbm(yy * 0.12, yy * 0 + x0, 5)
                xx = x0 + 3.4 * (places.fbm(yy * 0.05, yy * 0 + x0, 8) - 0.5)
                k.grid([[(x, y, -8.0 + lift), (x + w, y, -8.0 + lift)] for x, y, w in zip(xx, yy, ww, strict=True)], foam)
            sail = Q.col("sail", (0.86, 0.84, 0.78), rough=0.7)
            for _ in range(7):
                x, y, h = rn.uniform(90, 330), rn.uniform(260, 700), rn.uniform(9, 14)
                k.add([(x, y, -7), (x + h * 0.45, y, -7), (x, y, h - 7)], [(0, 1, 2)], sail, False).box((h * 0.75, 1.6, 1.0), (x + 0.6, y, -7.6), sail, 0.2)
            k.ob("shore")
            places.hills("cape", Q.grain("capehill", (0.10, 0.13, 0.06), (0.26, 0.24, 0.13), scale=0.05, bump=0.3, dist=0.5, rough=0.95), y=640, height=70, width=420, seed=7, scale=0.012, depth=160, base=-9, x=-90)
        if kind == "night":
            for ob in [o for o in bpy.data.objects if o.name.startswith(("bank1", "farhills"))]:
                ob.hide_render = True
            places.plane("deck", 22.6, 260, -40, 520, places.plaster("deck", (0.05, 0.05, 0.055)), -0.4)
            for i in range(9):
                st_, wall = (("glass", (0.10, 0.12, 0.15)), ("flat", (0.30, 0.27, 0.24)), ("glass", (0.16, 0.13, 0.12)))[i % 3]
                put = lambda n, at, yaw, i=i, st_=st_, wall=wall: Q.put(n, places.tower(70 + i % 5, 9, (15, 22, 12, 27, 18)[i % 5], 14, 0.20, wall, st_, 2.2, 3.1), None, at, (0, 0, yaw))
                put(f"tw_r{i}", (30.5 + 5 * (i % 2), 24 + 31 * i, -0.4), -math.pi / 2)
                put(f"tw_l{i}", (-20.0 - 6 * (i % 2), 10 + 33 * i, -0.4), math.pi / 2)
            places.skyline("core", y=430, n=26, width=300, lit=0.30, tall=(18, 52), x=10)
            for i in range(9):                                                          # quầng sáng đèn đường
                li = bpy.data.lights.new("lampglow", "SPOT")
                li.energy, li.color, li.spot_size, li.spot_blend, li.shadow_soft_size = 5200, (1.0, 0.62, 0.32), math.radians(118), 0.9, 0.3
                Q.put("lampglow", li, None, (12.5, 48 + 36 * (i - 1), 9.6))
        places.haze(S)
        if kind == "coast":
            thin(S)
    return stage


# ================================================================ C14: kiến trên lối mòn, xe hơi phóng to 100 lần
ROUND = 1.55                                                                       # bán kính cành cây làm cầu


def ant_kit():
    """Một con kiến dài 0,55 (tỉ lệ 100:1): thân một lưới, sáu chân rời (gốc ở khớp háng)."""
    shell = Q.mat("ant_shell", lambda n: R.flesh(n, (0.16, 0.040, 0.013), (0.52, 0.17, 0.055), scale=6, bump=0.25, dist=0.002, sss=0.25, sss_scale=0.02, wet=0.95, rough=0.30))
    dark = Q.mat("ant_dark", lambda n: R.flesh(n, (0.060, 0.018, 0.009), (0.25, 0.080, 0.030), scale=7, bump=0.25, dist=0.002, sss=0.15, sss_scale=0.02, wet=1.0, rough=0.24))
    eye = Q.col("ant_eye", (0.004, 0.004, 0.005), rough=0.08, coat=1.0)
    k = Q.Kit()
    k.ball((0, 0.205, 0.150), 1.0, dark, 28, (0.082, 0.125, 0.078))                    # bụng
    for i, w in enumerate((0.0815, 0.0795, 0.064)):                                    # ngấn đốt bụng
        k.tube([(w * math.cos(a), 0.180 + 0.045 * i, 0.150 + 0.955 * w * math.sin(a)) for a in np.linspace(0, math.tau, 30)], 0.0032, shell, n=6)
    k.ball((0, 0.066, 0.128), 1.0, shell, 14, (0.018, 0.020, 0.030))                   # cuống
    k.ball((0, 0.000, 0.132), 1.0, shell, 24, (0.036, 0.062, 0.038)).ball((0, -0.062, 0.146), 1.0, shell, 24, (0.043, 0.050, 0.044))
    k.ball((0, -0.158, 0.146), 1.0, shell, 28, (0.066, 0.064, 0.054)).ball((0, -0.118, 0.146), 1.0, shell, 14, (0.020, 0.030, 0.020))
    for s in (-1, 1):
        k.ball((s * 0.056, -0.166, 0.160), 1.0, eye, 14, (0.012, 0.018, 0.018))
        k.tube([(s * 0.026, -0.206, 0.130), (s * 0.036, -0.236, 0.118), (s * 0.018, -0.258, 0.114), (s * 0.003, -0.262, 0.114)], 1.0, dark, n=8, radii=[0.013, 0.013, 0.009, 0.004])
    rnd = R.rng(4)
    hair = Q.col("ant_hair", (0.42, 0.26, 0.12), rough=0.5)
    for _ in range(46):
        a, b = rnd.uniform(0.3, 2.84), rnd.uniform(-0.8, 0.95)
        n = Vector((math.cos(a) * math.sqrt(1 - b * b), b, math.sin(a) * math.sqrt(1 - b * b)))
        for c, sz in (((0, 0.205, 0.150), (0.082, 0.125, 0.078)), ((0, -0.158, 0.146), (0.066, 0.064, 0.054))):
            q = Vector(c) + Vector((n.x * sz[0], n.y * sz[1], n.z * sz[2]))
            k.tube([q, q + n * 0.014, q + n * 0.024 + Vector((0, 0.010, 0))], 1.0, hair, n=4, radii=[0.0011, 0.0008, 0.0002])
    body = k.ob("ant0").data
    legs, spots = [], []
    for y, reach, fy in ((-0.058, 0.185, -0.150), (-0.014, 0.205, 0.015), (0.026, 0.215, 0.185)):
        for s in (-1, 1):
            hip = Vector((s * 0.034, y, 0.118))
            foot = Vector((s * reach, y + fy * 0.62, 0.0)) - hip
            knee = Vector((s * reach * 0.50, fy * 0.36, 0.085))
            shin = knee.lerp(foot, 0.62) + Vector((s * 0.018, 0, 0.012))
            q = Q.Kit().tube([(0, 0, 0), (s * 0.016, 0, 0.012), knee * 0.6 + Vector((0, 0, 0.016)), knee], 1.0, shell, n=9, radii=[0.013, 0.0145, 0.0125, 0.0075])
            q.tube([knee, knee.lerp(shin, 0.5) + Vector((s * 0.006, 0, 0.006)), shin], 1.0, dark, n=8, radii=[0.0085, 0.0085, 0.0055])
            q.tube([shin, shin.lerp(foot, 0.7), foot, foot + Vector((s * 0.014, -0.010, 0.001))], 1.0, dark, n=6, radii=[0.0050, 0.0042, 0.0040, 0.0022])
            ob = q.ob("antleg0")
            legs.append(ob.data)
            spots.append(hip)
            bpy.data.objects.remove(ob)
    feel = []
    for s in (-1, 1):
        ob = Q.Kit().tube([(0, 0, 0), (s * 0.040, -0.050, 0.055), (s * 0.052, -0.066, 0.064)], 1.0, shell, n=8, radii=[0.0055, 0.0062, 0.0060]).tube(
            [(s * 0.052, -0.066, 0.064), (s * 0.058, -0.110, 0.040), (s * 0.050, -0.160, 0.004)], 1.0, dark, n=8, radii=[0.0050, 0.0062, 0.0085]).ob("antfeel0")
        feel.append(ob.data)
        bpy.data.objects.remove(ob)
    bpy.data.objects.remove(bpy.data.objects[body.name] if body.name in bpy.data.objects else next(o for o in bpy.data.objects if o.data == body))
    return body, legs, spots, feel


def c14(S):
    f0, pace = S.f("C14", 0), S.f("C14", "pacing")
    SPEED, STRIDE = 1.15, 0.40
    lanes = ((-0.50, 1, 0.98, 0.0), (0.03, -1, 1.05, 0.4), (0.53, 1, 1.02, 0.7))
    t = lambda g: (g - f0) / FPS

    def slow(k, g):
        """Làn giữa: con dẫn (k=0) khựng nhẹ, con sau nhường dần từng chút, không ai dừng. Trả về quãng hụt."""
        if k < 0:
            return 0.0
        late, cutv, wide = 0.12 + 0.55 * k, 0.62 * 0.52 ** k, 0.45 + 0.30 * k
        x = (g - pace + 16) / FPS - late
        return SPEED * cutv * wide * (ease(x / (2 * wide)) * 2 * wide - 0.0) if x > 0 else 0.0

    def spot(j, k, g):
        x, way, gap, off = lanes[j]
        far = SPEED * t(g) - (slow(k, g) if j == 1 else 0.0) + 0.05 * math.sin(t(g) * 2.1 + k * 2.4 + j)
        y = (off + gap * k + far) if way > 0 else (3.2 + off + gap * k - far)
        return x + 0.05 * math.sin(k * 1.9 + j) + 0.030 * math.sin(y * 2.2 + k), y, far

    def mat(j, k, g):
        x, y, _far = spot(j, k, g)
        a = math.asin(x / ROUND)
        turn = (0 if lanes[j][1] < 0 else math.pi) + 0.10 * math.sin(y * 2.2 + k)
        return Matrix.Translation((x, y, ROUND * math.cos(a) - ROUND)) @ Matrix.Rotation(a, 4, "Y") @ Matrix.Rotation(turn, 4, "Z") @ Matrix.Translation((0, 0, 0.004 + 0.004 * math.sin(spot(j, k, g)[2] / STRIDE * math.tau * 2)))
    S.track("her", lambda g: mat(1, 1, g).translation)
    S.track("flow", lambda g: Vector((0, 1.2 + 0.55 * t(g), 0)))
    if S.ghost:
        return
    S.near, S.far = 0.01, 400.0
    places.dome(S, sun=(-38, 24), nishita=0.09, air=(0.50, 0.60, 0.36), sunny=(1.9, 1.5, 0.8), clouds=0.2)
    places.sunlight((-38, 24), 4.6, (1.0, 0.78, 0.50), 1.5)
    bark = Q.grain("twig_bark", (0.085, 0.048, 0.024), (0.36, 0.235, 0.135), scale=3.2, axis=(3.2, 0.35, 3.2), bump=0.9, dist=0.045, rough=0.82)
    ys, aa = np.arange(-7, 34, 0.14), np.linspace(-math.pi, math.pi, 72)
    A, Y = np.meshgrid(aa, ys)
    rough = (places.fbm(A * 7.0 + 30, Y * 0.55, 3) - 0.62) * 0.16 * np.clip(np.abs(A) * 0.9 - 0.28, 0.12, 1.0)
    rr = ROUND + rough - 0.006
    k = Q.Kit().grid([[(r * math.sin(a), y, r * math.cos(a) - ROUND) for a, r in zip(aa, row, strict=True)] for y, row in zip(ys, rr, strict=True)], bark)
    rnd = R.rng(9)
    lichen, moss = Q.grain("lichen", (0.24, 0.28, 0.20), (0.50, 0.54, 0.40), scale=9, bump=0.9, dist=0.02, rough=0.95), Q.grain("moss", (0.045, 0.085, 0.012), (0.17, 0.25, 0.045), scale=14, bump=1.0, dist=0.03, rough=0.95)
    for _ in range(60):
        a, y = rnd.choice((-1, 1)) * rnd.uniform(0.75, 1.5), rnd.uniform(-4, 26)
        k.ball((ROUND * math.sin(a), y, ROUND * math.cos(a) - ROUND), 1.0, rnd.choice((lichen, moss, moss)), 12, (rnd.uniform(0.07, 0.20), rnd.uniform(0.10, 0.34), rnd.uniform(0.04, 0.10)))
    k.ob("twig")
    leaf = Q.mat("big_leaf", lambda n: R.flesh(n, (0.030, 0.095, 0.010), (0.12, 0.27, 0.035), scale=2, bump=0.3, dist=0.05, sss=0.4, sss_scale=0.3, wet=0.4))
    k = Q.Kit()
    for _ in range(95):                                                                # cỏ và lá khổng lồ phía sau
        x, y = rnd.choice((-1, 1)) * rnd.uniform(3.6, 17), rnd.uniform(-2, 44)
        h, bend, turn, w = rnd.uniform(5, 15), rnd.uniform(-4, 4), rnd.uniform(-0.6, 0.6), rnd.uniform(0.35, 1.1)
        k.grid([[(x + s * w * (1 - u) ** 0.6 * math.cos(turn) + bend * u * u, y + s * w * (1 - u) ** 0.6 * math.sin(turn), -7 + h * u - 0.12 * w * (1 - s * s)) for s in (-1, 0, 1)] for u in np.linspace(0, 1, 12)], leaf)
    k.ob("blades")
    places.plane("floor", -300, 300, -80, 500, moss, -7.0)
    body, legs, hips, feel = ant_kit()
    crumb = Q.grain("crumb", (0.55, 0.42, 0.24), (0.88, 0.76, 0.52), scale=30, bump=0.9, dist=0.006, rough=0.9)
    for j, (_x, way, gap, _off) in enumerate(lanes):
        for n in range(-3 if way > 0 else -4, int(13 / gap)):
            ob = Q.put(f"ant{j}_{n}", body)
            S.move(ob, lambda g, j=j, n=n: mat(j, n, g))
            if way < 0 and n % 2 == 0:                                                 # con đi về ngậm vụn đường
                Q.Kit().ball((0, -0.292, 0.126), 1.0, crumb, 7, (0.036, 0.030, 0.031)).ob(f"crumb{n}", ob)
            for q in range(6):
                pair, side = divmod(q, 2)
                phase = 0.0 if (pair + side) % 2 else 0.5
                leg = Q.put(f"leg{j}_{n}_{q}", legs[q], ob, hips[q])

                def step(g, j=j, n=n, q=q, side=side, phase=phase):
                    u = (spot(j, n, g)[2] / STRIDE + phase) % 1.0
                    reach = STRIDE * 0.5 / 0.19 * 0.52                                  # biên độ quét để bàn chân đứng yên trên cành
                    a = reach * (1 - 4 * u) / 2 * 2 if u < 0.5 else -reach + 2 * reach * st((u - 0.5) / 0.5)
                    up = 0.0 if u < 0.5 else 0.30 * math.sin((u - 0.5) * math.tau)
                    s = -1 if side == 0 else 1
                    return Matrix.Translation(hips[q]) @ Matrix.Rotation(-s * a * 0.62, 4, "Z") @ Matrix.Rotation(-s * up, 4, "Y")
                S.move(leg, step)
            for q, s in enumerate((-1, 1)):
                fe = Q.put(f"feel{j}_{n}_{q}", feel[q], ob, (s * 0.022, -0.206, 0.166))
                S.move(fe, lambda g, n=n, j=j, s=s: Matrix.Translation((s * 0.022, -0.206, 0.166)) @ Matrix.Rotation(0.22 * math.sin(t(g) * 13 + n * 2 + s + j), 4, "Z") @ Matrix.Rotation(0.20 * math.sin(t(g) * 9 + n * 3 - s), 4, "X"))
    R.area((-2.5, -1.5, 2.6), (0, 1.2, 0.1), 90, (0.86, 0.93, 1.0), 2.2).visible_camera = False
    places.haze(S, start=3.0, depth=45.0)


# ================================================================ C17: về nhà, một cú chạm phanh
class Home(Cars):
    """Xe Daniel lăn chậm vào chỗ đậu trước nhà."""
    y0 = 0.0

    def __init__(self, spans, tap):
        self.spans, self.tap = spans, tap

    def at(self, lane, i, g):
        t, q = self.clock(g), self.tap
        x = max(0.0, t - q)
        n = min(x, 1.5)
        v = 2.0 - 1.15 * ease(n / 1.5)
        return Vector((0, self.y0 + 2.0 * (t - q) - 1.15 * 1.5 * (lambda w: w * w * w * w * (2.5 - 3 * w + w * w))(n / 1.5) - 1.15 * max(0.0, x - 1.5), 0)), v, (-1.15 * 30 * (n / 1.5) ** 2 * (1 - n / 1.5) ** 2 / 1.5) if 0 < n < 1.5 else 0.0

    def lamp(self, lane, i, g):
        q = (self.clock(g) - self.tap) * FPS
        return 0.40 + 3.2 * st(q / 3) - 2.9 * st((q - 14) / 18)


def c17(S):
    f0, cut, tap = S.f("C17", 0), S.f("C17", "just"), S.f("C17", "tap")
    road = Home([(f0, 0.0, 1.0)], (tap - f0) / FPS)
    mat = lambda g: road.body("A", DAN, g)
    S.track("cab", lambda g: mat(g) @ Vector((0, 0, 0)))
    S.track("lamp", lambda g: mat(g) @ Vector((0.60, 2.36, 0.98)))
    house = 10.6
    room = Matrix.Translation((0.35, house + 0.95, 0.78))
    hop = lambda g: 0.16 * abs(math.sin((g - f0) / FPS * math.pi * 1.9))
    kid = moves.gesture(moves.stand("curious", seed=4, at=(0, 0, 0), yaw=0, look=(0, -8, 0.6), face="joy"), "wave", f0 - 30, 200, "R")
    S.person("kid", look=FAMILY["kid"], seed=4, **kid.ride(lambda g: room @ Matrix.Translation((0, 0, hop(g))) @ Matrix.Scale(0.68, 4)))
    m = crew(S, "dan", DANIEL, mat, taps=[(tap - 5, 200, 0.45)], face="joy", keys=[(f0 + 8, {"look": (0.1, -14, 0.75)}, 8)])
    if S.ghost:
        return
    places_city.city_street(S, "dry", "night", on="road", style="rowhouse", people=0, cars=False)
    k = Q.Kit()
    brick, trim, warm = places.tiles("home_brick", (0.36, 0.19, 0.13), (0.30, 0.27, 0.24), (0.23, 0.072), 0.85, turn=(math.pi / 2, 0, 0)), Q.col("home_trim", (0.72, 0.70, 0.66), rough=0.6), Q.col("home_wall", (0.80, 0.62, 0.44), rough=0.9)
    hole = (6.05, 8.65, 0.95, 2.62)                                                    # cửa sổ phòng khách, tính từ góc trái
    mx = places.wall(k, (-7.0, house), (7.0, house), 5.8, brick, [hole, (9.6, 10.6, 0.0, 2.15)])
    places.window(k, mx, hole, trim, panes=2)
    k.box((1.0, 0.06, 2.15), (3.1, house + 0.05, 1.075), Q.col("home_door", (0.045, 0.14, 0.12), rough=0.4, coat=0.5), 0.01)
    k.add([(-7.5, house - 0.5, 5.7), (7.5, house - 0.5, 5.7), (7.5, house + 4, 8.6), (-7.5, house + 4, 8.6)], [(0, 1, 2, 3)], Q.grain("home_roof", (0.050, 0.048, 0.052), (0.11, 0.105, 0.11), scale=6, bump=0.6, dist=0.02, rough=0.9))
    k.box((2.9, 0.22, 0.06), (0.35, house - 0.06, 0.92), trim, 0.01).box((1.7, 1.0, 0.16), (3.1, house - 0.5, 0.0), trim, 0.02)
    x0, x1 = -1.9, 2.6                                                                 # căn phòng sáng đèn
    k.box((x1 - x0, 0.1, 2.9), ((x0 + x1) / 2, house + 3.4, 1.45), warm).box((0.1, 3.4, 2.9), (x0, house + 1.8, 1.45), warm).box((0.1, 3.4, 2.9), (x1, house + 1.8, 1.45), warm)
    k.box((x1 - x0, 3.4, 0.1), ((x0 + x1) / 2, house + 1.8, 2.9), warm).box((x1 - x0, 3.4, 0.1), ((x0 + x1) / 2, house + 1.8, 0.30), Q.mats_get("home_trim"))
    k.box((0.9, 0.04, 0.62), (1.55, house + 3.33, 1.75), Q.col("home_pic", (0.10, 0.22, 0.26), rough=0.6), 0.01)
    k.ob("house")
    k = Q.Kit()
    places.sofa(k, 0, 0, 2.3)
    Q.put("home_sofa", k.ob("sofa_src").data, None, (0.35, house + 1.25, 0.34))
    bpy.data.objects.remove(bpy.data.objects["sofa_src"])
    k = Q.Kit()
    for i, (x, z, c) in enumerate(((-0.70, 2.10, (0.85, 0.09, 0.07)), (-0.42, 2.32, (0.95, 0.62, 0.06)), (-0.86, 2.42, (0.06, 0.38, 0.62)), (1.20, 2.22, (0.90, 0.24, 0.36)), (1.48, 2.42, (0.10, 0.50, 0.32)), (1.52, 2.02, (0.95, 0.62, 0.06)))):
        k.ball((x, house + 0.55 + 0.1 * (i % 3), z), 1.0, Q.col(f"balloon{i}", c, rough=0.22, coat=0.6), 24, (0.135, 0.135, 0.165)).tube([(x, house + 0.6, z - 0.165), (x + 0.03, house + 0.62, z - 0.6), (x - 0.02, house + 0.6, z - 1.0)], 0.003, trim, n=4)
    k.ob("balloons")
    crown = Q.col("paper_crown", (0.95, 0.60, 0.05), rough=0.6, glow=0.25)
    pts = np.linspace(0, math.tau, 41)
    ring = Q.Kit().grid([[(0.104 * math.cos(a), 0.118 * math.sin(a), (0 if row == 0 else 0.050 + 0.050 * (1 - abs((i % 8) / 4 - 1)))) for i, a in enumerate(pts)] for row in (0, 1)], crown, smooth=False).ob("crown")
    S.move(ring, lambda g: S.bone("kid", "head", g) @ Matrix.Translation((0, -0.060, 1.665)), scale=True)
    li = R.area((0.35, house + 1.7, 2.75), (0.35, house + 1.5, 0.5), 150, (1.0, 0.70, 0.42), 1.9)
    li.visible_camera = False
    R.area((0.35, house + 0.35, 2.5), (0.35, house + 1.3, 1.4), 26, (1.0, 0.76, 0.52), 0.8).visible_camera = False
    places.trees(S, "home_bush", [(-3.6, house - 1.0, 0, 0.9), (-5.4, house - 1.2, 0, 1.1), (5.2, house - 1.1, 0, 1.0)], "bush", variants=1)
    car = real_car(S, road, "A", DAN, "green", "suv", 0)
    gut(car.body)
    cockpit(S, car, m.wheel, brake=m.brake, gas=m.gas, speed=lambda g: road.at("A", DAN, g)[1] * 2.237, cake=lambda g: 0.0)
    if S.film[0] >= cut - 2 or S.film[-1] > cut:
        shoe_light(car, 6.0, (1.0, 0.78, 0.58))
    fill(car, 1.6, color=(1.0, 0.72, 0.48))
    beams(S, road, DAN, car, 420)
