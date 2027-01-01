"""Bên trong của phim `coals`: nhiệt đi từ kim loại vào da, từ than vào da, than và da chạy đua, lõi cục than. C08, C09, C10, C12.

Màu nhiệt chỉ là màu của chính chất đang nóng lên: lạnh giữ màu thật, ấm ngả đỏ sậm rồi cam, vàng. Vùng nóng tiến theo căn bậc hai của
thời gian × độ khuếch tán, đúng kiểu dẫn nhiệt một chiều; than dẫn kém da bốn lần nên trong cùng lúc đi được nửa quãng."""
import math

import belly_water as W
import bpy
import coals_kit as K
import numpy as np
import places_kit as P
import props as Q
import rig as R
from mathutils import noise as mn
from mathutils import Vector
from props import Kit


def _dark(S, *, warm=70, cool=60):
    P.begin(S, far=60.0, exposure=0.1)
    S.inside = True
    P.dome(S, sun=(0, -30), stops=[(0.0, (0.010, 0.012, 0.018)), (1.0, (0.003, 0.004, 0.008))], air=(0.01, 0.012, 0.02))
    P.soft((-2.2, -2.6, 2.2), (0, 0, 0), warm, (1.0, 0.90, 0.80), 1.6)
    P.soft((2.6, -1.4, 1.2), (0, 0, 0), cool, (0.55, 0.72, 1.0), 1.2)
    P.soft((0.2, 1.8, 1.8), (0, 0, 0), warm * 0.8, (1.0, 0.86, 0.72), 1.2)


def heated(S, name, base, front, *, rough=0.6, metal=0.0, bump=None, sss=0.0, peak=1.0, axis=2, flip=1.0, z0=0.0, soft=0.30, glow=2.2):
    """Vật liệu nóng dần: base(nt, vị trí) → màu nguội. front(khung) = độ sâu vùng nóng tính từ mặt z0 theo hướng flip·trục."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    pos, geo = W._pos(nt)
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geo.outputs["Position"], sep.inputs[0])
    rag = R._noise(nt, pos, 6.5, 4, 0.6)
    d = P._m(nt, "MULTIPLY", P._m(nt, "SUBTRACT", sep.outputs[axis], z0), flip)
    d = P._m(nt, "ADD", d, P._m(nt, "MULTIPLY", P._m(nt, "SUBTRACT", rag, 0.5), 0.10))
    F = W._clock(S, nt, lambda g: max(0.0005, float(front(g))))
    u = P._m(nt, "DIVIDE", d, F)
    t = P._m(nt, "MULTIPLY", P._m(nt, "POWER", 2.71828, P._m(nt, "MULTIPLY", P._m(nt, "MULTIPLY", u, u), -1.0 / (2 * soft))), peak, clamp=True)   # dạng chuông của dẫn nhiệt
    t = P._m(nt, "MULTIPLY", t, P._m(nt, "GREATER_THAN", F, 0.001))
    c = base(nt, pos)
    nt.links.new(c, p.inputs["Base Color"]) if not isinstance(c, tuple) else setattr(p.inputs["Base Color"], "default_value", (*c, 1))
    p.inputs["Roughness"].default_value, p.inputs["Metallic"].default_value = rough, metal
    if sss:
        p.inputs["Subsurface Weight"].default_value, p.inputs["Subsurface Scale"].default_value = sss, 0.05
    bw = nt.nodes.new("ShaderNodeRGBToBW")                                           # chỗ vật liệu sáng thì rực hơn: vân, vách, hạt vẫn thấy khi nóng
    if not isinstance(c, tuple):
        nt.links.new(c, bw.inputs[0])
    lum = bw.outputs[0]
    hot = R._ramp(nt, t, [(0.0, (0, 0, 0)), (0.18, (0.16, 0.005, 0.002)), (0.45, (0.80, 0.060, 0.006)), (0.75, (1.0, 0.20, 0.018)), (1.0, (1.0, 0.40, 0.065))])
    nt.links.new(hot, p.inputs["Emission Color"])
    nt.links.new(P._m(nt, "MULTIPLY", P._m(nt, "MULTIPLY", P._m(nt, "POWER", t, 1.2), P._m(nt, "ADD", 0.25, P._m(nt, "MULTIPLY", rag, 1.5))), P._m(nt, "ADD", 0.35, P._m(nt, "MULTIPLY", lum, glow))), p.inputs["Emission Strength"])
    if bump:
        bump(nt, p, pos)
    m.cycles.emission_sampling = "NONE"
    return m


# ================================================================ các chất
def metal_block(S, name, x0, x1, top, front, *, depth=0.75, high=1.0, z0=None, flip=-1.0):
    """Khối thép khuôn bánh cắt đôi: hạt tinh thể thấy rõ ở mặt cắt, mặt trên xước."""
    def base(nt, pos):
        v = nt.nodes.new("ShaderNodeTexVoronoi")
        v.inputs["Scale"].default_value = 7.5
        nt.links.new(pos, v.inputs["Vector"])
        s = nt.nodes.new("ShaderNodeSeparateColor")
        nt.links.new(v.outputs["Color"], s.inputs[0])
        return P._mix(nt, s.outputs[0], (0.26, 0.26, 0.265), (0.62, 0.62, 0.63))

    def bump(nt, p, pos):
        e = nt.nodes.new("ShaderNodeTexVoronoi")
        e.feature, e.inputs["Scale"].default_value = "DISTANCE_TO_EDGE", 7.5
        nt.links.new(pos, e.inputs["Vector"])
        R._bump(nt, p, P._m(nt, "ADD", P._m(nt, "MULTIPLY", e.outputs[0], 6.0, clamp=True), P._m(nt, "MULTIPLY", R._noise(nt, pos, 60, 4, 0.6), 0.25)), 0.35, 0.012)
    m = heated(S, f"{name}_m", base, front, rough=0.34, metal=0.85, bump=bump, z0=top if z0 is None else z0, flip=flip, soft=0.8, peak=0.55, glow=0.9)
    return Kit().box((x1 - x0, depth, high), ((x0 + x1) / 2, depth / 2, top - high / 2), m, 0.012).ob(name)


def coal_block(S, name, x0, x1, z0_, z1_, front, *, cell=0.052, depth=0.55, hot0=None, flip=-1.0, seed=3, peak=1.0):
    """Than gỗ cắt ngang: tổ ong ống mạch rỗng đầy khí, vách mỏng, vòng gỗ sớm gỗ muộn, vài ống to và khe nứt."""
    rnd = np.random.RandomState(seed)
    nx, nz = int((x1 - x0) / cell), int((z1_ - z0_) / (cell * 0.866))
    k = Kit()
    m = heated(S, f"{name}_m", lambda nt, pos: P._mix(nt, R._noise(nt, pos, 34, 5, 0.62), (0.010, 0.009, 0.009), (0.075, 0.068, 0.064)), front, rough=0.78,
               bump=lambda nt, p, pos: R._bump(nt, p, R._noise(nt, pos, 90, 4, 0.6), 0.5, 0.004), z0=z1_ if hot0 is None else hot0, flip=flip, peak=peak, glow=14.0)
    big = [(rnd.uniform(x0 + 0.1, x1 - 0.1), rnd.uniform(z0_ + 0.1, z1_ - 0.1), rnd.uniform(1.4, 2.1)) for _ in range(int((x1 - x0) * (z1_ - z0_) * 7))]
    for i in range(nx):
        for j in range(nz):
            cx, cz = x0 + (i + 0.5 + 0.5 * (j % 2)) * cell, z0_ + (j + 0.5) * cell * 0.866
            if cx > x1 - cell * 0.4:
                continue
            cx, cz = cx + rnd.normal(0, 0.05) * cell, cz + rnd.normal(0, 0.05) * cell
            ring = 0.5 + 0.5 * math.sin(cz * 9 + 0.8 * math.sin(cx * 2))               # vòng năm: vách dày rồi mỏng
            hole = 0.60 + 0.26 * ring
            for bx, bz, bk in big:
                d = math.hypot(cx - bx, cz - bz) / (cell * bk)
                if d < 1.0:
                    hole = 0.95
            n, y0 = 6, rnd.uniform(-0.012, 0.012)
            a = [math.pi / 6 + math.tau * q / n for q in range(n)]
            o = [(cx + cell * 0.585 * math.cos(t), cz + cell * 0.585 * math.sin(t)) for t in a]
            w = [(cx + cell * 0.5 * hole * math.cos(t) * rnd.uniform(0.92, 1.08), cz + cell * 0.5 * hole * math.sin(t) * rnd.uniform(0.92, 1.08)) for t in a]
            back = depth * rnd.uniform(0.35, 1.0)
            v = [(x, y0, z) for x, z in o] + [(x, y0 + 0.004, z) for x, z in w] + [(x * 0.94 + cx * 0.06, back, z * 0.94 + cz * 0.06) for x, z in w]
            f = [(q, (q + 1) % n, n + (q + 1) % n, n + q) for q in range(n)] + [(n + q, n + (q + 1) % n, 2 * n + (q + 1) % n, 2 * n + q) for q in range(n)] + [tuple(range(2 * n, 3 * n))]
            k.add(v, f, m, False)
    k.box((x1 - x0, 0.02, z1_ - z0_), ((x0 + x1) / 2, depth, (z0_ + z1_) / 2), m)
    return k.ob(name)


def skin_block(S, name, x0, x1, low, front, *, depth=0.75, high=1.15, ridges=7, flip=1.0, z0=None, peak=1.0):
    """Da cắt đôi: lớp sừng, biểu bì lượn sóng, hạ bì hồng có mao mạch; mặt dưới là vân tay."""
    xs = np.linspace(x0, x1, 170)
    wave = lambda x: 0.040 * abs(math.sin(math.pi * ridges * (x - x0) / (x1 - x0))) ** 0.8  # noqa: E731
    lv = [("horn", lambda x: low - wave(x) + 0.040, lambda x: low + 0.115, (0.62, 0.42, 0.29), 0.45), ("epi", lambda x: low + 0.115, lambda x: low + 0.27 + 0.055 * math.sin(x * 19) * math.sin(x * 7 + 1), (0.50, 0.225, 0.15), 0.5),
          ("derm", lambda x: low + 0.27 + 0.055 * math.sin(x * 19) * math.sin(x * 7 + 1), lambda x: low + high, (0.56, 0.165, 0.125), 0.45)]
    z_ = low if z0 is None else z0
    for nm, a, b, c, rough in lv:
        dark = tuple(q * 0.62 for q in c)
        m = heated(S, f"{name}_{nm}", lambda nt, pos, c=c, dark=dark, nm=nm: _tissue(nt, nm, dark, c), front, rough=rough, sss=0.12, z0=z_, flip=flip, peak=peak,
                   bump=lambda nt, p, pos, nm=nm: R._bump(nt, p, _relief(nt, nm), 0.8, 0.018))
        k = Kit()
        n = 14
        k.grid([[(x, -0.004 * (nm == "horn"), a(x) + (b(x) - a(x)) * q / n) for x in xs] for q in range(n + 1)], m)
        if nm == "horn":
            k.grid([[(x, y, a(x)) for x in xs] for y in np.linspace(depth, 0, 8)], m)
        if nm == "derm":
            k.grid([[(x, y, b(x)) for x in xs] for y in np.linspace(0, depth, 4)], m)
        k.ob(f"{name}_{nm}")
    red = R.solid(Q.tagged(f"{name}_vessel"), (0.42, 0.012, 0.012), rough=0.25, coat=0.5)
    k, rnd = Kit(), np.random.RandomState(8)
    zt = low + min(high * 0.66, 0.74)                                              # mạng mạch nằm ngang, quai nhỏ chui lên nhú bì
    k.tube([(x, -0.006 + 0.012 * math.sin(x * 9), zt + 0.045 * math.sin(x * 6.1 + 1) + 0.020 * math.sin(x * 17)) for x in np.linspace(x0, x1, 40)], 0.021, red, n=12, res=2)
    n = int((x1 - x0) * 6)
    for i in range(n):
        x, w, t = x0 + (i + 0.5) * (x1 - x0) / n + rnd.uniform(-0.04, 0.04), rnd.uniform(0.018, 0.034), low + rnd.uniform(0.335, 0.40)
        z = zt + 0.045 * math.sin(x * 6.1 + 1)
        s = lambda q: rnd.uniform(-0.022, 0.022) * q  # noqa: E731
        k.tube([(x - w * 0.6, -0.004, z), (x - w * 1.2 + s(1), -0.012, z * 0.66 + t * 0.34), (x - w + s(0.6), -0.014, z * 0.25 + t * 0.75), (x + s(0.3), -0.014, t), (x + w + s(0.6), -0.014, z * 0.28 + t * 0.72), (x + w * 1.3 + s(1), -0.012, z * 0.7 + t * 0.3), (x + w * 0.7, -0.004, z)], 0.0068, red, n=9, res=6)
    if high > 1.3:
        for j in range(3):
            zz = zt + 0.32 * (j + 1)
            k.tube([(x, -0.004, zz + 0.05 * math.sin(x * 5 + j * 2) + 0.02 * math.sin(x * 14 + j)) for x in np.linspace(x0, x1, 30)], 0.014 + 0.006 * j, red, n=12, res=2)
    k.ob(f"{name}_vessels")
    if peak and z0 is None:
        nerve = R.solid(Q.tagged(f"{name}_nerve"), (0.72, 0.60, 0.28), rough=0.4, coat=0.3)
        k = Kit()
        for i in range(3):
            x = x0 + (i + 0.95) * (x1 - x0) / 3.6
            k.tube([(x, -0.015, low + high), (x + 0.03, -0.015, low + 0.62), (x - 0.02, -0.015, low + 0.36), (x + 0.01, -0.014, low + 0.22)], 0.0085, nerve, n=8, radii=[1.2, 1, 0.8, 0.4], res=6)
        k.ob(f"{name}_nerves")


def _tissue(nt, nm, dark, c):
    """Màu mô cắt ngang: lớp sừng xếp lá, biểu bì là tế bào có nhân, hạ bì là bó sợi."""
    if nm == "horn":
        return P._mix(nt, R._noise(nt, R._coords(nt, (1, 1, 9)), 9, 5, 0.65), dark, c)
    if nm == "derm":
        return P._mix(nt, _relief(nt, nm), tuple(q * 0.45 for q in dark), c)
    v = nt.nodes.new("ShaderNodeTexVoronoi")
    v.inputs["Scale"].default_value = 24
    nt.links.new(R._coords(nt, (1, 0.35, 1.25)), v.inputs["Vector"])
    nucleus = P._m(nt, "MULTIPLY", P._m(nt, "SUBTRACT", 0.27, v.outputs[0]), 14.0, clamp=True)
    body = P._mix(nt, _relief(nt, nm), tuple(q * 0.40 for q in dark), c)
    return P._mix(nt, nucleus, body, (0.13, 0.035, 0.085))


def _relief(nt, nm):
    if nm == "horn":
        return R._noise(nt, R._coords(nt, (1, 1, 11)), 11, 5, 0.65)
    if nm == "epi":
        e = nt.nodes.new("ShaderNodeTexVoronoi")
        e.feature, e.inputs["Scale"].default_value = "DISTANCE_TO_EDGE", 24
        nt.links.new(R._coords(nt, (1, 0.35, 1.25)), e.inputs["Vector"])
        return P._m(nt, "MULTIPLY", e.outputs[0], 5.0, clamp=True)
    w = nt.nodes.new("ShaderNodeTexWave")
    w.inputs["Scale"].default_value, w.inputs["Distortion"].default_value, w.inputs["Detail"].default_value, w.inputs["Detail Scale"].default_value = 3.2, 9.0, 4.0, 1.6
    nt.links.new(R._coords(nt, (0.8, 1, 1.5)), w.inputs["Vector"])
    return w.outputs["Fac"]


def root_time(S, shot, word, rate, *, lag=0):
    """Vùng nóng sau khi chạm: rate·√(giây)."""
    g0 = S.f(shot, word) + lag
    return lambda g: rate * math.sqrt(max(0.0, (g - g0) / 30))


def air_gap(S, x0, x1, z, n=26):
    """Vài hạt tro bay ở khe tiếp xúc."""
    P.dust(S, (x1 - x0, 0.5, 0.6), n, (0.02, 0.0, 0.05), ((x0 + x1) / 2, -0.25, z), 0.0035, (1.0, 0.75, 0.55), 0.6)


# ================================================================ C08: kim loại dồn hết nhiệt trong một lần
def slam(S):
    if S.ghost:
        return
    _dark(S)
    heat = root_time(S, "C08", 0.0, 0.62, lag=8)
    metal_block(S, "steel", -1.05, 1.05, 0.0, lambda g: 3.0, high=1.1)
    skin_block(S, "finger", -0.95, 0.95, 0.002, heat)
    air_gap(S, -1, 1, 0.1)


# ================================================================ C09: than nhả nhiệt từng chút
def comb(S):
    if S.ghost:
        return
    _dark(S, warm=90)
    a = S.f("C09", 0.0)
    edge = lambda g: 0.30 + 0.20 * math.sqrt(max(0.0, g - a) / 30)  # noqa: E731
    coal_block(S, "comb", -1.35, 1.35, -1.25, 1.25, edge, hot0=-1.25, flip=1.0, cell=0.058)
    air_gap(S, -1.2, 1.2, 0.0, 40)


# ================================================================ C10: than chạy đua với da
def race(S):
    if S.ghost:
        return
    _dark(S)
    go = root_time(S, "C10", 0.0, 1.0, lag=10)
    coal_block(S, "slow", -1.12, -0.04, -1.0, 1.0, lambda g: 0.24 * go(g), hot0=-1.0, flip=1.0, cell=0.050)
    skin_block(S, "fast", 0.04, 1.12, -1.0, lambda g: 0.48 * go(g), high=2.0, ridges=4)
    plate = R.solid(Q.tagged("hot_plate"), (1.0, 0.24, 0.03), rough=0.5, glow=1.3)
    Kit().box((2.4, 0.8, 0.10), (0, 0.36, -1.08), plate, 0.02).ob("plate")


# ================================================================ C12: lõi còn đỏ, mặt ngoài đã xám
def core(S):
    if S.ghost:
        return
    f = lambda w, n=1: S.f("C12", w, n)  # noqa: E731
    _dark(S, warm=95, cool=70)
    v, fs = K.lump(77, 56)
    v = v * 1.15
    cut = v[:, 1] < 0.0
    r = np.linalg.norm(v / np.abs(v).max(0), axis=1)
    out = v.copy()
    out[cut, 1] = 0.0
    me = bpy.data.meshes.new("half")
    faces = [q for q in fs.tolist() if not all(cut[i] for i in q)]
    me.from_pydata([tuple(q) for q in out], [], faces)
    me.polygons.foreach_set("use_smooth", np.ones(len(faces), bool))
    me.attributes.new("rad", "FLOAT", "POINT").data.foreach_set("value", np.clip(r, 0, 1.2).astype(np.float32))
    rim = {}                                                                       # viền mặt cắt theo góc → nắp phẳng
    for i in np.nonzero(~cut & (v[:, 1] < 0.09))[0]:
        a = round(math.atan2(v[i, 2], v[i, 0]) / math.tau * 96) % 96
        d = math.hypot(v[i, 0], v[i, 2])
        rim[a] = max(rim.get(a, 0), d)
    ang = np.arange(96)
    known = np.array(sorted(rim))
    R_ = np.interp(ang, known, [rim[q] for q in known], period=96)
    creep = lambda g: 0.52 + 0.30 * K.st((g - f("time") + 8) / 40)  # noqa: E731
    shell = _core_mat(S, "coal_shell", creep, False)
    me.materials.append(shell)
    Q.put("half", me)
    face = _core_mat(S, "coal_face", creep, True)
    rows, rad = [], []
    for u in np.linspace(0.001, 1.0, 60):
        row = []
        for a in range(96):
            t = a / 96 * math.tau
            q = Vector((R_[a] * u * math.cos(t), 0, R_[a] * u * math.sin(t)))
            q.y = 0.012 - 0.030 * max(0.0, mn.fractal(Vector((q.x * 5, q.z * 5, 3.0)), 0.8, 2.0, 5)) * min(1.0, (1 - u) * 6)
            row.append(q)
            rad.append(u)
        rows.append(row)
    k = [tuple(q) for row in rows for q in row]
    fc = [(i * 96 + j, (i + 1) * 96 + j, (i + 1) * 96 + (j + 1) % 96, i * 96 + (j + 1) % 96) for i in range(59) for j in range(96)]
    mf = bpy.data.meshes.new("cutface")
    mf.from_pydata(k, [], fc)
    mf.polygons.foreach_set("use_smooth", np.ones(len(fc), bool))
    mf.attributes.new("rad", "FLOAT", "POINT").data.foreach_set("value", np.array(rad, np.float32))
    mf.materials.append(face)
    Q.put("cutface", mf)
    P.dust(S, (2.6, 1.2, 2.2), 60, (0.03, 0.0, 0.16), (0, -0.5, 0.2), 0.004, (1.0, 0.45, 0.16), 6.0)


def _core_mat(S, name, creep, inner):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    co = R._coords(nt, (1, 1, 1))
    a, b = R._noise(nt, co, 5.5, 5, 0.6), R._noise(nt, co, 42, 5, 0.65)
    vo = nt.nodes.new("ShaderNodeTexVoronoi")
    vo.feature, vo.inputs["Scale"].default_value = "DISTANCE_TO_EDGE", 26 if inner else 4.2
    nt.links.new(co, vo.inputs["Vector"])
    crack = P._m(nt, "SUBTRACT", 1.0, P._m(nt, "MULTIPLY", vo.outputs[0], 7.0 if inner else 11.0, clamp=True), clamp=True)
    rr = P._m(nt, "ADD", K._attr(nt, "rad"), P._m(nt, "MULTIPLY", P._m(nt, "SUBTRACT", a, 0.5), 0.42))
    c = W._clock(S, nt, lambda g: float(creep(g)) if inner else 0.42 + 0.5 * (float(creep(g)) - 0.52))
    t = P._m(nt, "MULTIPLY", P._m(nt, "ADD", P._m(nt, "SUBTRACT", c, rr), 0.20), 2.3, clamp=True) if inner else P._m(nt, "MULTIPLY", P._m(nt, "MULTIPLY", crack, c), P._m(nt, "ADD", a, 0.1), clamp=True)
    glow = P._m(nt, "MULTIPLY", t, P._m(nt, "ADD", 0.52, P._m(nt, "MULTIPLY", P._m(nt, "ADD", b, P._m(nt, "MULTIPLY", crack, 0.5)), 0.62)), clamp=True)
    ash = P._mix(nt, b, (0.10, 0.095, 0.09), (0.46, 0.44, 0.42)) if not inner else P._mix(nt, b, (0.012, 0.011, 0.010), (0.090, 0.082, 0.076))
    if inner:                                                                       # vỏ tro mỏng sát mép
        ash = P._mix(nt, P._m(nt, "MULTIPLY", P._m(nt, "SUBTRACT", rr, 0.88), 9.0, clamp=True), ash, (0.36, 0.34, 0.325))
    nt.links.new(ash, p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = 0.88
    nt.links.new(R._ramp(nt, glow, [(0.0, (0, 0, 0)), (0.16, (0.10, 0.004, 0.0)), (0.42, (0.85, 0.075, 0.004)), (0.72, (1.0, 0.19, 0.016)), (1.0, (1.0, 0.40, 0.07))]), p.inputs["Emission Color"])
    nt.links.new(P._m(nt, "MULTIPLY", P._m(nt, "POWER", glow, 1.6), 1.15), p.inputs["Emission Strength"])
    R._bump(nt, p, P._m(nt, "SUBTRACT", b, P._m(nt, "MULTIPLY", crack, 0.9)), 0.8, 0.02)
    m.cycles.emission_sampling = "NONE"
    return m


STAGES = {"slam": slam, "comb": comb, "race": race, "core": core}
