"""Nơi chốn trên cao (D-057): giữa trời, cửa máy bay, quỹ đạo, rìa vũ trụ, trong trạm. Dùng qua `places`."""
import math
from types import SimpleNamespace as NS

import bpy
import numpy as np
import props as Q
import rig as R
from mathutils import Matrix, Vector
from places_in import _cushion
from places_kit import (begin, dome, _dot, fbm, haze, _m, _mix, plane, quads, _scale, scatter, soft, stream, sunlight,
    tiles, toward)
from props import col, fabric, grain, Kit, put


# ================================================================ 8. trên trời, cửa máy bay, rìa vũ trụ, quỹ đạo
def _cloudmat(name="cloud", lit=(0.92, 0.91, 0.90), edge=1.4, glow_=0.10, body=2.4):
    """Mây xốp rẻ: lưới gồ ghề, tán xạ mềm, tan dần ở mép nhìn nghiêng nên không lộ viền cứng."""
    def make(n):
        m = bpy.data.materials.new(n)
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        out, mix, tr, df, tl, two, lw, em, ad = (nt.nodes.new(q) for q in ("ShaderNodeOutputMaterial", "ShaderNodeMixShader", "ShaderNodeBsdfTransparent", "ShaderNodeBsdfDiffuse", "ShaderNodeBsdfTranslucent", "ShaderNodeMixShader", "ShaderNodeLayerWeight", "ShaderNodeEmission", "ShaderNodeAddShader"))
        df.inputs[0].default_value = tl.inputs[0].default_value = em.inputs[0].default_value = (*lit, 1)
        two.inputs[0].default_value, lw.inputs[0].default_value, em.inputs[1].default_value = 0.40, 0.5, glow_
        wisps = R._noise(nt, R._coords(nt), 2.6, 5, 0.65)
        solid_ = _m(nt, "POWER", _m(nt, "SUBTRACT", 1.0, lw.outputs["Facing"]), edge)
        nt.links.new(_m(nt, "MULTIPLY", _m(nt, "MULTIPLY", solid_, body), _m(nt, "MULTIPLY_ADD", wisps, 1.6, -0.12), clamp=True), mix.inputs[0])
        bp = nt.nodes.new("ShaderNodeBump")                                         # nếp phồng nhỏ bắt nắng
        bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 1.0, 0.10
        nt.links.new(R._noise(nt, R._coords(nt), 5.5, 7, 0.62), bp.inputs["Height"])
        for q in (df, tl):
            nt.links.new(bp.outputs[0], q.inputs["Normal"])
        nt.links.new(df.outputs[0], two.inputs[1])
        nt.links.new(tl.outputs[0], two.inputs[2])
        nt.links.new(two.outputs[0], ad.inputs[0])
        nt.links.new(em.outputs[0], ad.inputs[1])
        nt.links.new(tr.outputs[0], mix.inputs[1])
        nt.links.new(ad.outputs[0], mix.inputs[2])
        nt.links.new(mix.outputs[0], out.inputs[0])
        m.cycles.emission_sampling = "NONE"
        return m
    return Q.mat(name, make)


def cloud(seed=1, m=None):
    """Lưới một đám mây tích (bán kính ~1): chùm bóng phồng nhiễu, đáy phẳng. Dùng chung cho mọi bản."""
    def make(n):
        rn, vs, fs, at = np.random.default_rng(seed), [], [], 0
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=1)
        ob = bpy.context.object
        co = np.array([tuple(v.co) for v in ob.data.vertices])
        tri = np.array([tuple(p.vertices) for p in ob.data.polygons])
        bpy.data.objects.remove(ob)
        puffs = []
        for i in range(9):                                                          # khối lớn, rồi chùm nhỏ mọc trên lưng khối lớn (súp lơ)
            a, r = i * 2.4, 0.62 * math.sqrt(i / 9)
            c, s = np.array([r * math.cos(a) * 1.35, r * math.sin(a), 0.12 + 0.28 * (1 - r) * rn.random()]), 0.50 - 0.30 * r + 0.10 * rn.random()
            puffs.append((c, s))
            for _ in range(6):
                d = np.array([rn.normal(), rn.normal(), abs(rn.normal()) + 0.15])
                d /= np.linalg.norm(d)
                puffs.append((c + d * s * 0.86, s * rn.uniform(0.26, 0.46)))
        for c, s in puffs:
            p = c + co * s
            bump = fbm(p[:, 0] * 4.6 + seed * 7 + p[:, 2] * 2.3, p[:, 1] * 4.6 + p[:, 2] * 4.1, seed, 6, 0.60)
            p = c + co * (s * (0.50 + 1.04 * bump))[:, None]
            p[:, 2] = np.where(p[:, 2] < -0.05, -0.05 + (p[:, 2] + 0.05) * 0.25, p[:, 2])
            vs.append(p)
            fs.append(tri + at)
            at += len(p)
        me = quads("tmp", np.concatenate(vs), np.concatenate(fs), m or _cloudmat())
        me.name = n
        return me
    return Q.shared(f"cloud{seed}", make)


def _ground_far(name, z, sun, size=26000.0, snow_line=False):
    """Mặt đất nhìn từ 3–4 km: ruộng ô, sông, rừng, đường — một tấm phẳng với vật liệu tính sẵn."""
    def make(n):
        m, nt, p = R._nodes(n)
        v = R._coords(nt, (1 / 520.0,) * 3)
        nt.nodes["Mapping"].inputs["Rotation"].default_value = (0, 0, 0.35)
        warp = nt.nodes.new("ShaderNodeTexVoronoi")
        warp.distance, warp.inputs["Randomness"].default_value, warp.inputs["Scale"].default_value = "CHEBYCHEV", 0.85, 1.0
        nt.links.new(v, warp.inputs["Vector"])
        sep = nt.nodes.new("ShaderNodeSeparateColor")
        nt.links.new(warp.outputs["Color"], sep.inputs[0])
        fields = R._ramp(nt, sep.outputs[0], [(0.0, (0.045, 0.080, 0.018)), (0.22, (0.10, 0.13, 0.035)), (0.42, (0.24, 0.20, 0.075)), (0.60, (0.055, 0.095, 0.022)), (0.80, (0.16, 0.115, 0.055)), (1.0, (0.09, 0.14, 0.03))])
        rows = nt.nodes.new("ShaderNodeMix")
        rows.data_type, rows.blend_type, rows.inputs[0].default_value = "RGBA", "MULTIPLY", 1.0
        nt.links.new(fields, rows.inputs[6])
        nt.links.new(R._ramp(nt, warp.outputs["Distance"], [(0.0, (1.1, 1.1, 1.1)), (0.40, (0.95, 0.95, 0.95)), (0.47, (0.55, 0.60, 0.50))]), rows.inputs[7])
        big = R._noise(nt, R._coords(nt, (1 / 2600.0,) * 3), 1.0, 7, 0.6)
        wood = _mix(nt, R._ramp(nt, big, [(0.53, (0, 0, 0)), (0.55, (1, 1, 1))]), rows.outputs[2], (0.022, 0.045, 0.014))
        riv = R._noise(nt, R._coords(nt, (1 / 6400.0, 1 / 3800.0, 1)), 1.0, 4, 0.5)
        line = _m(nt, "LESS_THAN", _m(nt, "ABSOLUTE", _m(nt, "SUBTRACT", riv, 0.5)), 0.0045)
        nt.links.new(_mix(nt, line, wood, (0.035, 0.060, 0.075)), p.inputs["Base Color"])
        nt.links.new(_m(nt, "SUBTRACT", 0.95, _m(nt, "MULTIPLY", line, 0.75)), p.inputs["Roughness"])
        return m
    return plane(name, -size, size, -size, size, Q.mat("farmland", make), z)


def sky(S, time="day", floor=-2600.0, speed=50.0, deck=True, wisps=True, density=1.0):
    """Giữa trời, 3–4 km trên mặt đất: ruộng đồng xa tít, mây tích dưới chân và ngang tầm, mây mỏng vút qua khi người đang rơi. Gốc = người (không có sàn).

    time = "day" | "sunset". speed = tốc độ rơi (m/s, số hoặc hàm(g) → quãng đã rơi m): mây gần trôi LÊN đúng tốc độ đó. .fallen(g) = quãng đã rơi (m)."""
    begin(S, far=60000.0, exposure=0.12)
    S.near = 0.05
    dusk = time == "sunset"
    sun = (-58, 6) if dusk else (-52, 38)
    dome(S, sun=sun, nishita=0.09 if dusk else 0.085, air=(0.70, 0.45, 0.42) if dusk else (0.46, 0.62, 0.86), sunny=(3.2, 1.55, 0.70) if dusk else (1.5, 1.42, 1.30), band=0.20, clouds=0.25, lit=(1.8, 1.05, 0.70) if dusk else (1.25, 1.22, 1.18))
    fallen = speed if callable(speed) else (lambda g: speed * g / 30)
    ground = _ground_far("land", floor, sun)
    S.move(ground, lambda g: Vector((0, 0, fallen(g))))
    white = _cloudmat("cloud", (0.98, 0.80, 0.68) if dusk else (0.92, 0.92, 0.93), glow_=0.12)
    kinds, rnd = [put(f"cumulus{i}", cloud(i + 1, white)) for i in range(4)], R.rng(14)
    low, near = [[] for _ in kinds], [[] for _ in kinds]
    if deck:
        for i in range(int(520 * density)):
            a, r = rnd.uniform(0, 6.28), 900 + 19000 * rnd.random() ** 0.80
            low[i % 4].append((r * math.cos(a), r * math.sin(a), rnd.uniform(-1700, -1250), rnd.uniform(0, 6.28), rnd.uniform(110, 430) * (1 + r / 9000)))
        for i in range(int(22 * density)):                                          # vài toà mây gần ngang tầm, có khoảng trống quanh gốc
            a, r = i * 2.4 + rnd.uniform(-0.3, 0.3), rnd.uniform(2600, 9500)
            near[i % 4].append((r * math.cos(a), r * math.sin(a), rnd.uniform(-1050, -620), rnd.uniform(0, 6.28), rnd.uniform(0.10, 0.17) * r))
    for tag_, rows in (("deck", low), ("tower", near)):
        for i, r in enumerate(rows):
            ob = scatter(f"{tag_}{i}", kinds[i], r, still=True)
            if ob:
                S.move(ob, lambda g: Vector((0, 0, fallen(g))))
    if wisps:                                                                       # cụm mây mỏng lướt qua người: lặp theo quãng rơi
        H = 340.0
        thin = _cloudmat("cloud_thin", (0.95, 0.82, 0.74) if dusk else (0.95, 0.96, 0.98), 3.4, 0.22, 0.42)
        g0, g1 = fallen(S.film[0]), fallen(S.film[-1])
        n0, n1 = math.floor(g0 / H) - 1, math.ceil(g1 / H) + 1
        for i in range(7):
            q = R.rng(900 + i)
            a, r, z0, s = i * 2.4 + 0.6, q.uniform(26, 80), q.uniform(0, H), q.uniform(7.0, 16.0)
            rows = [(r * math.cos(a + k * 1.3), r * math.sin(a + k * 1.3), z0 - H * k, q.uniform(0, 6.28), s) for k in range(n0, n1 + 1)]
            c = put(f"wisp_src{i}", Q.shared(f"wisp{i % 3}", lambda n, i=i: _copy(cloud(5 + i % 3, thin), n)))
            ob = scatter(f"wisp{i}", c, rows, still=True)
            S.move(ob, lambda g: Vector((0, 0, fallen(g))))
            ob.visible_shadow = False
    sunlight(sun, 4.6 if not dusk else 4.0, (1.0, 0.95, 0.88) if not dusk else (1.0, 0.56, 0.28), 0.6)
    soft((2.2, -3.2, -2.2), (0, 0, 0), 60, (0.80, 0.88, 1.0) if not dusk else (1.0, 0.70, 0.55), 3.0)   # trời và mây hắt sáng từ dưới lên
    haze(S, 600, 21000, 0.94)
    return NS(fallen=fallen, sun=sun, ground=ground, clouds=kinds)


def _copy(me, name):
    q = me.copy()
    q.name = name
    return q


def streaks(S, n=420, speed=22.0, box=(2.6, 2.6, 6.0), up=True, center=(0, 0, 0), r=0.0022, color=(0.90, 0.95, 1.0), glow_=1.6):
    """Vệt gió trắng mảnh vút qua người (không khí nhìn thấy được): up = từ dưới lên khi rơi; up=False = từ trước (−y) ra sau (+y)."""
    m = col("streak", color, glow=glow_, rough=0.6)
    b = box if up else (box[0], box[2], box[1])
    return stream(S, "streaks", m, b, n, (0, 0, speed) if up else (0, speed, 0), "streak", r, 0.02, seed=31, center=center)


def plane_door(S, speed=48.0):
    """Trong khoang máy bay nhảy dù nhỏ, cửa hông mở toang: gốc ở mép cửa, người ngồi mặt về −y nhìn ra trời; khoang tối ở +y. Mép sàn cửa: y = −0.05, z = 0; dưới là 4 km không khí.

    Vỏ máy bay (xy): x từ −2.6 tới 2.2, y từ −0.1 tới 1.5; cửa x −0.65…0.65, cao 1.25. Máy bay bay về −x; mây, mặt đất trôi về +x."""
    out = sky(S, "day", speed=lambda _g: 0.0, wisps=False)
    for ob in [q for q in bpy.data.objects if q.name.startswith(("land", "deck", "tower"))]:
        if ob.animation_data:
            ob.animation_data_clear()
        S.move(ob, lambda g: Vector((speed * g / 30, 0, 0)))
    skin, inner, rib, red, black = col("plane_white", (0.72, 0.72, 0.71), rough=0.25, coat=0.6), col("plane_inner", (0.22, 0.225, 0.22), rough=0.6, metal=0.3), col("plane_rib", (0.34, 0.345, 0.34), rough=0.45, metal=0.6), col("plane_red", (0.45, 0.02, 0.015), rough=0.25, coat=0.6), col("plane_black", (0.015, 0.015, 0.016), rough=0.6)
    k = Kit()
    sec = lambda x, g=0.0: [(0.62 + (0.75 + g) * math.sin(a) * (0.96 if abs(math.sin(a)) > 0.9 else 1.0), 0.66 + (0.74 + g) * math.cos(a)) for a in np.linspace(math.pi, -math.pi, 61)]
    xs = sorted({*np.linspace(-2.6, 2.4, 41), -0.655, -0.645, 0.645, 0.655})
    hole = lambda c: abs(c[0]) < 0.65 and c[1] < 0.35 and -0.03 < c[2] < 1.24
    for g, m in ((0.03, None), (0.0, inner)):
        k.grid([[(x, y, z) for y, z in sec(x, g)] for x in xs], lambda c, i, j, m=m: None if hole(c) else m or (red if 0.18 < c[2] < 0.30 else skin))
    fl = grain("cabin_rubber", (0.030, 0.031, 0.033), (0.080, 0.082, 0.086), scale=60, bump=0.25, dist=0.0008, rough=0.62)
    k.box((4.9, 1.42, 0.05), (-0.1, 0.66, -0.030), fl)
    for i in range(38):                                                            # gân cao su chống trượt, nẹp nhôm bắt vít
        k.box((4.86, 0.014, 0.004), (-0.1, 0.02 + 0.036 * i, -0.0035), fl, 0.0015)
    for x in (-1.55, 0.0, 1.45):
        k.box((0.045, 1.38, 0.003), (x, 0.68, -0.0005), rib, 0.001)
        for i in range(8):
            k.lathe([(0.006, 0.001), (0.004, 0.003), (0, 0.003)], black, (x, 0.10 + 0.17 * i, 0), n=8)
    for x in np.linspace(-2.4, 2.3, 9):                                             # khung sườn, đinh tán
        if abs(x) > 0.68:
            k.tube([(x, y, z) for y, z in sec(x, -0.025)], 0.020, rib, n=6)
    for s in (-1, 1):
        k.box((0.05, 0.10, 1.30), (s * 0.67, -0.07, 0.62), rib, 0.012).tube([(s * 0.60, 0.05, 0.25), (s * 0.58, 0.03, 0.30), (s * 0.58, 0.03, 1.00), (s * 0.60, 0.05, 1.05)], 0.014, col("grab", (0.72, 0.42, 0.02), rough=0.5), n=10)
    k.box((1.32, 0.10, 0.05), (0, -0.03, 1.27), rib, 0.012).box((1.30, 0.10, 0.045), (0, -0.05, -0.022), rib, 0.010).box((1.30, 0.03, 0.01), (0, -0.03, 0.003), Q.mats_get("grab") or rib)
    k.tube([(-1.9, -0.04, 1.33), (1.6, -0.04, 1.33)], 0.012, rib).tube([(-0.55, -0.35, -0.42), (0.55, -0.35, -0.42)], 0.022, black).tube([(-0.45, 0.0, -0.05), (-0.45, -0.35, -0.42)], 0.016, black).tube([(0.45, 0.0, -0.05), (0.45, -0.35, -0.42)], 0.016, black)
    k.box((2.0, 0.34, 0.06), (1.35, 1.05, 0.36), black, 0.02).box((1.6, 0.34, 0.06), (-1.6, 1.05, 0.36), black, 0.02)
    for x in (-1.9, -1.3, 1.0, 1.6):                                                # dây an toàn cam, đèn xanh báo nhảy
        k.tube([(x, 1.25, 0.60), (x + 0.05, 1.02, 0.41), (x + 0.02, 0.88, 0.30)], 0.013, col("strap", (0.55, 0.16, 0.02), rough=0.8), res=4)
    k.box((0.05, 0.03, 0.09), (0.80, 0.02, 1.16), black, 0.006).ball((0.80, -0.0, 1.175), 0.016, col("go_light", (0.05, 1.0, 0.25), glow=14), 12)
    wing = [[(-1.75 + c * 1.55, y, 1.62 + 0.085 * math.sin(math.pi * min(1, c ** 0.6)) * t - 0.02) for c in np.linspace(0, 1, 12)] for y in (0.5, -5.8) for t in (1, -0.6)]
    k.grid([wing[0], wing[2]], skin).grid([wing[1], wing[3]], skin).tube([(-1.0, -0.06, 0.15), (-1.0, -3.2, 1.60)], 0.035, skin)   # cánh trên và thanh chống
    k.ob("aircraft")
    li = R.area((0.4, 1.2, 1.25), (0, 0, 0.6), 30, (1.0, 0.85, 0.7), 0.7)
    li.visible_camera = False
    R.area((0, -1.6, 0.8), (0, 1.0, 0.6), 85, (0.85, 0.92, 1.0), 1.6).visible_camera = False
    haze(S)
    return NS(door=Vector((0, -0.05, 0)), sun=out.sun)


def _globe(S, r, at, spin=0.0, night=0.0, name="planet", fine=4.0):
    """Trái Đất nhìn từ không gian: biển, lục địa, mây, viền khí quyển, đèn thành phố ở phía đêm."""
    def make(n):
        m, nt, p = R._nodes(n)
        v = R._coords(nt, (fine / r,) * 3)
        base = R._noise(nt, v, 1.5, 13, 0.58)
        desert = R._noise(nt, v, 2.4, 7, 0.6)
        land = _mix(nt, R._ramp(nt, desert, [(0.42, (0, 0, 0)), (0.60, (1, 1, 1))]), (0.030, 0.060, 0.022), (0.20, 0.135, 0.065))
        coast = R._ramp(nt, base, [(0.515, (0, 0, 0)), (0.522, (1, 1, 1))])
        surface = _mix(nt, coast, _mix(nt, R._ramp(nt, base, [(0.44, (0, 0, 0)), (0.515, (1, 1, 1))]), (0.004, 0.016, 0.055), (0.012, 0.062, 0.115)), land)
        cv = R._coords(nt, (fine / r, fine / r, 1.7 * fine / r))
        curl = nt.nodes.new("ShaderNodeTexNoise")
        curl.inputs["Scale"].default_value, curl.inputs["Detail"].default_value, curl.inputs["Roughness"].default_value, curl.inputs["Distortion"].default_value = 1.7, 14, 0.66, 1.1
        nt.links.new(cv, curl.inputs["Vector"])
        cover = R._ramp(nt, curl.outputs["Fac"], [(0.53, (0, 0, 0)), (0.76, (0.9, 0.9, 0.9))])
        nt.links.new(_mix(nt, cover, surface, (0.42, 0.435, 0.46)), p.inputs["Base Color"])
        nt.links.new(_m(nt, "MULTIPLY_ADD", _m(nt, "MAXIMUM", coast, cover), 0.6, 0.28), p.inputs["Roughness"])
        lw, geo = nt.nodes.new("ShaderNodeLayerWeight"), nt.nodes.new("ShaderNodeNewGeometry")
        lw.inputs[0].default_value = 0.35
        lit = _m(nt, "MULTIPLY_ADD", _dot(nt, geo.outputs["Normal"], toward(S_sun)), 2.6, 0.25, clamp=True)
        rim = _m(nt, "MULTIPLY", _m(nt, "MULTIPLY", _m(nt, "POWER", lw.outputs["Facing"], 5.0), 0.30), lit)
        col_ = _scale(nt, _mix(nt, 0.0, (0.16, 0.42, 1.0), (0, 0, 0)), 1.0)
        n = nt.nodes.new("ShaderNodeVectorMath")
        n.operation = "SCALE"
        nt.links.new(col_, n.inputs[0])
        nt.links.new(rim, n.inputs["Scale"])
        glow_ = n.outputs[0]
        if night:
            vo = nt.nodes.new("ShaderNodeTexVoronoi")
            vo.inputs["Scale"].default_value = 330
            nt.links.new(v, vo.inputs["Vector"])
            towns = R._ramp(nt, R._noise(nt, v, 11, 8, 0.75), [(0.52, (0, 0, 0)), (0.70, (1, 1, 1))])
            on = _m(nt, "MULTIPLY", _m(nt, "MULTIPLY", _m(nt, "POWER", _m(nt, "MAXIMUM", _m(nt, "SUBTRACT", 1.0, _m(nt, "MULTIPLY", vo.outputs["Distance"], 2.6)), 0.0), 3.0), towns), _m(nt, "MULTIPLY", coast, _m(nt, "SUBTRACT", 1.0, _m(nt, "ADD", lit, _m(nt, "MULTIPLY", cover, 0.7), clamp=True))))
            c2 = nt.nodes.new("ShaderNodeVectorMath")
            c2.operation, c2.inputs[0].default_value = "SCALE", (1.0, 0.62, 0.26)
            nt.links.new(_m(nt, "MULTIPLY", on, 5.0 * night), c2.inputs["Scale"])
            ad = nt.nodes.new("ShaderNodeVectorMath")
            nt.links.new(glow_, ad.inputs[0])
            nt.links.new(c2.outputs[0], ad.inputs[1])
            glow_ = ad.outputs[0]
        nt.links.new(glow_, p.inputs["Emission Color"])
        p.inputs["Emission Strength"].default_value = 1.0
        m.cycles.emission_sampling = "NONE"
        m["haze"] = True
        return m
    S_sun = S.sun_dir
    ob = R.ball(at, r, Q.mat(f"{name}_mat", make), 256)
    ob.name = name
    ob.rotation_mode = "XYZ"
    ob.rotation_euler = (0.55, 0.35, 0.0)
    if spin:
        S.value(ob, "rotation_euler", lambda g: g / 30 * spin, 0)
    air = bpy.data.materials.new(f"{S.name}|{name}_air")                            # quầng khí quyển mỏng ngoài mép
    air.use_nodes = True
    nt = air.node_tree
    nt.nodes.clear()
    out, add, tr, em, lw, geo = (nt.nodes.new(q) for q in ("ShaderNodeOutputMaterial", "ShaderNodeAddShader", "ShaderNodeBsdfTransparent", "ShaderNodeEmission", "ShaderNodeLayerWeight", "ShaderNodeNewGeometry"))
    lw.inputs[0].default_value = 0.5
    face = _m(nt, "SUBTRACT", 1.0, lw.outputs["Facing"])
    lit = _m(nt, "MULTIPLY_ADD", _dot(nt, geo.outputs["Normal"], toward(S_sun)), 2.2, 0.35, clamp=True)
    em.inputs[0].default_value = (0.20, 0.48, 1.0, 1)
    edge = 0.154                                                                     # cos góc nhìn đúng ở mép hành tinh: ngoài mép tắt dần, trong đĩa mỏng theo bề dày khí quyển
    thick = _m(nt, "MULTIPLY", _m(nt, "POWER", _m(nt, "MINIMUM", _m(nt, "DIVIDE", face, edge), 1.0), 2.2), _m(nt, "POWER", _m(nt, "DIVIDE", edge, _m(nt, "MAXIMUM", face, edge)), 1.9))
    nt.links.new(_m(nt, "MULTIPLY", _m(nt, "MULTIPLY", thick, 0.95), lit), em.inputs[1])
    nt.links.new(tr.outputs[0], add.inputs[0])
    nt.links.new(em.outputs[0], add.inputs[1])
    nt.links.new(add.outputs[0], out.inputs[0])
    air.cycles.emission_sampling, air["haze"] = "NONE", True
    halo = R.ball(at, r * 1.012, air, 256)
    halo.name = f"{name}_air"
    halo.visible_shadow = halo.visible_diffuse = halo.visible_glossy = False
    return ob


def orbit(S, sun=(-70, 18), night=1.0, spin=0.004, planet=True):
    """Quỹ đạo thấp: Trái Đất cong khổng lồ choán phía dưới (tâm rất xa ở −z), rìa khí quyển xanh, đèn thành phố ở nửa đêm, sao. Vật đặt quanh gốc, trôi không trọng lượng.

    sun = hướng nắng; độ cao âm (ví dụ (-40, -14)) = đang bay trên phía đêm. spin = tốc độ đất trôi bên dưới (rad/s)."""
    begin(S, far=60000.0, exposure=0.15)
    S.near, S.sun_dir = 0.02, sun
    dome(S, sun=(0, 5), stops=[(0.0, (0, 0, 0)), (1.0, (0, 0, 0))], air=(0, 0, 0), sunny=(0, 0, 0), stars=0.5)
    ob = _globe(S, 12000.0, (0, 3600, -12650), spin, night) if planet else None
    sunlight(sun, 7.0, (1.0, 0.97, 0.92), 0.5)
    soft((2.0, -3.5, -2.6), (0, 0, 0), 40, (0.45, 0.62, 1.0), 3.0)
    return NS(earth=ob)


def edge_of_space(S, capsule=True, balloon=True):
    """Rìa vũ trụ 39 km: trời đen giữa trưa, đường chân trời cong xanh, dưới là mây như bản đồ; khoang trắng treo dưới bóng khí cầu trong suốt khổng lồ.

    Gốc = mép bậc cửa khoang (người đứng ở gốc, mặt về −y, phía trước là khoảng không); thân khoang ở +y, đường kính 2.4 m."""
    begin(S, far=90000.0, exposure=0.15)
    S.near, S.sun_dir = 0.03, (-48, 42)
    dome(S, sun=S.sun_dir, stops=[(0.0, (0.16, 0.34, 0.80)), (0.035, (0.020, 0.060, 0.22)), (0.13, (0.0025, 0.007, 0.030)), (0.35, (0, 0, 0.001)), (1.0, (0, 0, 0))], air=(0.42, 0.62, 1.0), sunny=(0.9, 1.0, 1.25), band=0.022, dip=10.9)
    globe = _globe(S, 120000.0, (0, 0, -122200), 0.0001, fine=13.0)
    if capsule:
        k, white, dark, foil, st = Kit(), grain("capsule_white", (0.60, 0.60, 0.585), (0.72, 0.715, 0.70), scale=5, bump=0.05, rough=0.42, coat=0.2), col("capsule_dark", (0.02, 0.021, 0.023), rough=0.5), col("capsule_foil", (0.62, 0.62, 0.60), rough=0.25, metal=1.0, noise=0.6, scale=9), col("steel", (0.50, 0.50, 0.505), rough=0.30, metal=1.0)
        c = Vector((0, 1.50, 0))
        door = lambda q: q[1] < 0.75 and abs(q[0]) < 0.48 and 0.02 < q[2] < 1.78
        prof = [(0.6, -0.35), (1.05, -0.28), (1.20, -0.05), (1.20, 0.5), (1.19, 1.1), (1.12, 1.55), (0.96, 1.95), (0.70, 2.22), (0.36, 2.36), (0.0, 2.40)]
        zz = np.linspace(-0.35, 2.40, 56)
        rad = Q.pchip([q[1] for q in prof], [q[0] for q in prof])
        for dr, m in ((0.0, white), (-0.06, dark)):
            k.grid([[(c.x + (float(rad(z)) + dr) * math.sin(a), c.y - (float(rad(z)) + dr) * math.cos(a), z) for a in np.linspace(0, math.tau, 96, endpoint=False)] for z in zz], lambda q, i, j, m=m: None if door(q) else m, wrap=True)
        rim = [(x, 1.50 - math.sqrt(max(0, float(rad(np.clip(z, -0.3, 2.3))) ** 2 - x * x)), z) for x, z in [(0.48 * Q._sq(math.cos(a), 6), 0.90 + 0.88 * Q._sq(math.sin(a), 6)) for a in np.linspace(0, math.tau, 61)]]
        k.tube(rim, 0.034, st, n=8).box((0.92, 0.42, 0.035), (0, 0.16, -0.018), tiles("step_grip", (0.10, 0.10, 0.105), (0.03, 0.03, 0.03), (0.04, 0.02), 0.6, 0.5), 0.006)
        for s in (-1, 1):
            k.tube([(s * 0.56, 0.40, 0.55), (s * 0.60, 0.22, 0.60), (s * 0.60, 0.22, 1.45), (s * 0.56, 0.44, 1.50)], 0.017, col("hand_red", (0.55, 0.04, 0.02), rough=0.4), res=5).tube([(s * 0.42, 0.33, -0.02), (s * 0.55, 0.60, -0.26)], 0.014, st)
            k.lathe([(0.30, 0.0), (0.30, 0.05), (0.24, 0.06)], st, mx=Matrix.Translation((s * 1.02, 0.86, 1.15)) @ Matrix.Rotation(s * -1.0, 4, "Z") @ Matrix.Rotation(math.pi / 2, 4, "X"), n=36).lathe([(0.25, 0.045), (0, 0.055)], col("porthole", (0.02, 0.03, 0.04), rough=0.04, coat=1.0), mx=Matrix.Translation((s * 1.02, 0.86, 1.15)) @ Matrix.Rotation(s * -1.0, 4, "Z") @ Matrix.Rotation(math.pi / 2, 4, "X"), n=36)
        for i in range(3):
            k.box((0.30, 0.02, 0.012), (0.0, 2.35, 0.7 + 0.22 * i), col("inner_led", (0.7, 0.85, 1.0), glow=5))
        k.box((0.52, 0.55, 0.50), (0, 1.70, 0.10), foil, 0.05).box((0.50, 0.14, 0.95), (0, 1.98, 0.75), dark, 0.05, (-0.15, 0, 0)).box((0.70, 0.12, 0.42), (0, 1.28, 1.62), foil, 0.03)
        for a in range(8):
            t = a * math.tau / 8 + 0.39
            p = c + Vector((1.10 * math.sin(t), 1.10 * math.cos(t), -0.30))
            k.tube([p, c + Vector((1.55 * math.sin(t), 1.55 * math.cos(t), -0.62))], 0.024, st).tube([c + Vector((1.55 * math.sin(t), 1.55 * math.cos(t), -0.62)), c + Vector((1.55 * math.sin(t + 0.785), 1.55 * math.cos(t + 0.785), -0.62))], 0.024, st)
            k.tube([c + Vector((0.90 * math.sin(t), 0.90 * math.cos(t), 2.02)), c + Vector((0, 0, 8.0))], 0.006, st, n=5)
        k.ob("capsule")
        R.area((0, 2.1, 1.5), (0, 0, 1.2), 14, (0.75, 0.88, 1.0), 0.5).visible_camera = False
    if balloon:                                                                    # vỏ khí cầu trong suốt cao 100 m, đường nối dọc
        film = Q.glass("balloon_film", (0.90, 0.93, 0.96), 1.22)
        pr = [(0.05, 0), (3.0, 7), (9.0, 17), (18, 30), (27, 44), (33, 60), (33, 76), (27, 90), (16, 99), (6, 102.5), (0, 103)]
        k = Kit().lathe([(r, z) for r, z in pr], film, (0, 1.5, 46), n=64)
        for i in range(32):
            a = i * math.tau / 32
            k.tube([(r * 1.002 * math.sin(a), 1.5 + r * 1.002 * math.cos(a), 46 + z) for r, z in pr], 0.05, col("gore", (0.7, 0.74, 0.8), rough=0.4), n=4, res=2)
        k.tube([(0, 1.5, 8), (0, 1.5, 46)], 0.05, col("gore", (0.7, 0.74, 0.8)))
        k.ob("balloon").visible_shadow = False
    sunlight(S.sun_dir, 7.0, (1.0, 0.97, 0.93), 0.5)
    soft((1.8, -3.4, -1.4), (0, 0, 0.9), 55, (0.60, 0.76, 1.0), 3.0)
    return NS(earth=globe, step=Vector((0, 0, 0)))


def station(S):
    """Trong trạm vũ trụ: hành lang vuông 2.2 m dài theo y, bốn mặt là tủ thiết bị trắng, dây cáp, tay vịn xanh, laptop, túi vải, cửa sổ tròn nhìn Trái Đất ở bên phải (+x). Gốc = tâm khoang; không có sàn, mọi thứ lơ lửng."""
    begin(S, far=60000.0, exposure=0.05)
    S.near, S.sun_dir = 0.02, (-70, 28)
    dome(S, sun=(0, 5), stops=[(0.0, (0, 0, 0)), (1.0, (0, 0, 0))], air=(0, 0, 0), sunny=(0, 0, 0), stars=0.3)
    _globe(S, 12000.0, (12800, 1500, -4200), 0.003, 0.0)
    sunlight(S.sun_dir, 7.0, (1.0, 0.97, 0.92), 0.5)                                 # chỉ soi Trái Đất ngoài cửa sổ: vỏ trạm chắn nắng
    white, cream, dark, blue, grey = col("rack_white", (0.60, 0.605, 0.60), rough=0.5), fabric("bag_cream", (0.58, 0.55, 0.47), 400), col("rack_dark", (0.03, 0.032, 0.036), rough=0.45), col("rail_blue", (0.02, 0.13, 0.34), rough=0.35), col("rack_grey", (0.26, 0.27, 0.28), rough=0.45, metal=0.3)
    rnd, k, y0, y1, h = R.rng(17), Kit(), -4.6, 6.4, 1.12
    scr = [col(f"st_screen{i}", c, glow=1.5) for i, c in enumerate(((0.10, 0.45, 0.80), (0.12, 0.60, 0.38), (0.75, 0.42, 0.12)))]
    hole = [(-0.95, 0.35)]
    for face in range(4):                                                          # 0 sàn, 1 phải (+x), 2 trần, 3 trái
        mx = Matrix.Rotation(-math.pi / 2 * face, 4, "Y") @ Matrix.Translation((0, 0, -h))
        for i in range(10):
            y = y0 + 1.1 * i + 0.55
            if face == 1 and hole[0][0] - 0.55 < y < hole[0][1] + 0.55:
                continue
            k.box((1.72, 1.06, 0.06), (0, y, -0.03), white, 0.014, mx=mx).box((1.62, 0.02, 0.02), (0, y + 0.54, 0.0), dark, mx=mx)
            kind = rnd.choice("bpplsvb") if face != 2 else "l"
            if kind == "p":
                for a in (-0.42, 0.42):
                    k.box((0.76, 0.94, 0.05), (a, y, 0.022), rnd.choice((white, grey)), 0.012, mx=mx)
                    for q in range(5):
                        k.lathe([(0.014, 0.048), (0.012, 0.062), (0, 0.062)], dark, (a - 0.28 + 0.14 * q, y + 0.32, 0), n=10, mx=mx)
                    k.box((0.34, 0.24, 0.012), (a, y - 0.05, 0.050), rnd.choice(scr), 0.002, mx=mx).box((0.5, 0.05, 0.02), (a, y - 0.34, 0.052), dark, 0.005, mx=mx)
            elif kind == "b":
                for a in (-0.55, 0.0, 0.55):
                    _cushion(k, (a, y, 0.12), (0.52, 0.80, 0.24), cream if rnd.random() < 0.7 else white, mx)
                    k.box((0.05, 0.84, 0.012), (a, y, 0.245), blue, 0.002, mx=mx)
            elif kind == "v":
                for q in range(9):
                    k.box((1.3, 0.035, 0.02), (0, y - 0.36 + 0.09 * q, 0.012), dark, mx=mx)
            elif kind == "l":
                k.box((1.0 if face == 2 else 0.5, 0.16, 0.035), (0, y, 0.02), col("st_lamp", (0.92, 0.96, 1.0), glow=7), 0.008, mx=mx)
            else:
                k.box((0.7, 0.5, 0.16), (-0.35, y, 0.08), grey, 0.02, mx=mx).box((0.5, 0.7, 0.10), (0.42, y, 0.05), white, 0.02, mx=mx).box((0.12, 0.05, 0.01), (0.42, y + 0.2, 0.104), scr[1], mx=mx)
        for s in (-1, 1):
            k.tube([(s * 0.93, y0, 0.03), (s * 0.93, y1, 0.03)], 0.028, grey, n=8, mx=mx)
            for i in range(6):
                y = y0 + 1.0 + 1.75 * i
                k.tube([(s * 0.86, y - 0.24, 0.05), (s * 0.86, y - 0.21, 0.105), (s * 0.86, y + 0.21, 0.105), (s * 0.86, y + 0.24, 0.05)], 0.012, blue, res=3, mx=mx)
        for c in range(3 if face != 1 else 0):                                       # cáp võng
            y = rnd.uniform(-3, 4)
            k.tube([(rnd.uniform(-0.8, 0.8), y + q * 0.4, 0.06 + 0.035 * math.sin(q * 1.4 + c)) for q in range(5)], 0.008, rnd.choice((dark, blue, col("cable_o", (0.6, 0.18, 0.02), rough=0.5))), n=6, res=5, mx=mx)
    for s in (-1, 1):
        for t in (-1, 1):
            k.box((0.36, y1 - y0, 0.05), (s * 0.99, (y0 + y1) / 2, t * 0.99), white, 0.01, (0, s * t * math.pi / 4, 0))
    c, t = Vector((h, -0.30, 0.0)), Matrix.Rotation(math.pi / 2, 4, "Y")              # cửa sổ tròn dày
    mx = Matrix.Translation(c) @ t
    n = 48
    ring = [[(0.36 * math.cos(a), 0.36 * math.sin(a), 0.0) for a in np.linspace(0, math.tau, n, endpoint=False)], [((1.12 * q[0]), (1.12 * q[1]), 0.0) for q in [(Q._sq(math.cos(a), 40), Q._sq(math.sin(a), 40)) for a in np.linspace(0, math.tau, n, endpoint=False)]]]
    k.grid(ring, white, wrap=True, mx=mx).lathe([(0.36, 0.0), (0.44, -0.02), (0.45, -0.05), (0.35, -0.055), (0.33, 0.0), (0.33, 0.18)], grey, n=48, mx=mx)
    for i in range(16):
        a = i * math.tau / 16
        k.lathe([(0.012, -0.05), (0.012, -0.064), (0, -0.064)], dark, (0.40 * math.cos(a), 0.40 * math.sin(a), 0), n=8, mx=mx)
    k.lathe([(0.335, 0.06), (0, 0.06)], Q.glass("port_glass", (0.96, 0.98, 0.98)), n=40, mx=mx)
    for y in (y0, y1):                                                             # cửa thông hai đầu, có ánh sáng phòng kế
        k.lathe([(1.7, 0), (0.52, 0), (0.50, 0.12), (0.56, 0.16)], grey, mx=Matrix.Translation((0, y, 0)) @ Matrix.Rotation(-math.pi / 2, 4, "X"), n=40)
        k.lathe([(0.54, 0.6), (0, 0.6)], col("next_room", (0.60, 0.66, 0.75), glow=0.35), mx=Matrix.Translation((0, y, 0)) @ Matrix.Rotation(-math.pi / 2 if y > 0 else math.pi / 2, 4, "X"), n=32)
    k.ob("module")
    k = Kit()                                                                      # laptop kẹp tay đỡ, kẹp giấy
    q = Matrix.Translation((-0.62, 1.55, 0.05)) @ Matrix.Rotation(0.9, 4, "Z")
    k.box((0.36, 0.25, 0.018), (0, 0, 0), dark, 0.004, mx=q).box((0.36, 0.012, 0.24), (0, 0.13, 0.125), dark, 0.004, (-0.2, 0, 0), mx=q).box((0.33, 0.004, 0.205), (0, 0.121, 0.125), scr[0], 0, (-0.2, 0, 0), mx=q).tube([(0, 0, -0.01), (-0.12, 0.05, -0.18), (-0.42, 0.0, -0.22)], 0.014, grey, mx=q, res=3)
    k.ob("laptop")
    for i in range(5):
        R.area((0, y0 + 1.4 + 2.1 * i, h - 0.12), (0, y0 + 1.4 + 2.1 * i, 0), 17, (0.92, 0.96, 1.0), 0.9, size_y=0.25).visible_camera = False
    R.area((h - 0.05, -0.20, 0), (0, -0.2, 0), 26, (0.55, 0.74, 1.0), 0.66, "DISK").visible_camera = False
    soft((-0.5, -2.6, 0.6), (0, 0, 0), 14, (1.0, 0.92, 0.84), 0.9)
    return NS(window=c, half=h)
