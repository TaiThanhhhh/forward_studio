"""Đồ chung của phim `coals`: thảm than hồng, dấu chân nguội rồi đỏ lại, tàn lửa, khói, người trong phim.

Trục: hố than chạy dọc theo y, người đi về phía −y. Mặt than quanh z = 0, đất quanh hố z = 0. Nhiệt nằm trong shader: khe càng sâu càng đỏ,
mặt trên phủ tro xám; mỗi dấu chân làm mặt than sẫm đi lúc chạm (f) rồi đỏ lại từ trong khe ra."""
import math

import belly_water as W
import bpy
import numpy as np
import places_kit as P
import props as Q
import rig as R
from mathutils import noise as mn
from mathutils import Vector
from props import Kit

WALKER = {"build": "man", "skin": "#b07a55", "hair": "#17110d", "hairdo": "short", "top": "shirt_rolled:#d8d2c2", "bottom": "trousers:#3b3630", "shoes": "bare"}
DOC = {"build": "man", "skin": "#dcab8c", "hair": "#6d6257", "hairdo": "short", "top": "shirt:#e4e1d8", "bottom": "trousers:#4a463f", "shoes": "boots:#3a271a", "glasses": True}
PHYS = {"build": "man", "skin": "#d3a07e", "hair": "#8a8178", "hairdo": "short", "beard": True, "top": "shirt_rolled:#5f7891", "bottom": "jeans:#2b3a4e", "shoes": "sneakers:#d5d2ca"}
FRIEND = {"build": "woman", "skin": "#8a5a3c", "hair": "#120c09", "hairdo": "long", "top": "sweater:#7a3b2a", "bottom": "jeans:#26324a", "shoes": "boots:#4a3021"}
BAKER = {"build": "woman", "skin": "#e0b08f", "hair": "#3a2417", "hairdo": "long", "top": "tee:#8fa38a", "bottom": "jeans:#2e3f58", "shoes": "sneakers:#d9d5cc"}
SOLE = 0.0
PRINT = [(-0.030, 0.052, 0.034, 0.036), (0.004, -0.010, 0.022, 0.050), (0.0, -0.092, 0.046, 0.036), (-0.030, -0.140, 0.014, 0.014), (-0.010, -0.146, 0.011, 0.012), (0.009, -0.143, 0.010, 0.011), (0.026, -0.136, 0.009, 0.010), (0.040, -0.126, 0.009, 0.010)]


def st(u):
    u = np.clip(u, 0.0, 1.0)
    return u * u * (3 - 2 * u)


# ================================================================ cục than
def lump(seed, n=10):
    """Một cục than củi: khối gỗ cháy vỡ, mặt nứt thành ô, cạnh sứt. Cỡ khoảng 1 đơn vị."""
    rnd = np.random.RandomState(seed)
    u = np.linspace(-1, 1, n)
    v, f, at = [], [], {}
    for ax in range(3):
        for sg in (-1, 1):
            for i in range(n):
                for j in range(n):
                    q = [0, 0, 0]
                    q[ax], q[(ax + 1) % 3], q[(ax + 2) % 3] = sg, u[i], u[j]
                    key = tuple(round(c, 5) for c in q)
                    if key not in at:
                        at[key] = len(v)
                        v.append(q)
            for i in range(n - 1):
                for j in range(n - 1):
                    c = []
                    for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)):
                        q = [0, 0, 0]
                        q[ax], q[(ax + 1) % 3], q[(ax + 2) % 3] = sg, u[a], u[b]
                        c.append(at[tuple(round(k, 5) for k in q)])
                    f.append(c if sg > 0 else c[::-1])
    v = np.array(v, float)
    r = np.linalg.norm(v, axis=1, keepdims=True)
    p = 9.0                                                                       # khối hộp bo cạnh
    v = v / np.maximum((np.abs(v) ** p).sum(1, keepdims=True) ** (1 / p), 1e-6) * np.minimum(r, 1.0)
    for _ in range(7):                                                             # vài nhát vỡ phẳng
        d = rnd.normal(0, 1, 3)
        d /= np.linalg.norm(d)
        h = rnd.uniform(0.66, 0.98)
        over = np.maximum(v @ d - h, 0)
        v = v - over[:, None] * d
    off = Vector(rnd.uniform(-50, 50, 3))
    for k, q in enumerate(v):
        w = Vector(q)
        crack = mn.voronoi(Vector((w.x * 1.5, w.y * 2.6, w.z * 2.6)) + off)[0]
        groove = max(0.0, 1 - (crack[1] - crack[0]) / 0.16)
        v[k] = q * (1 + 0.075 * mn.fractal(w * 2.6 + off, 0.9, 2.0, 5) - 0.095 * groove)
    return v * np.array([rnd.uniform(0.95, 1.55), rnd.uniform(0.62, 0.90), rnd.uniform(0.46, 0.66)]), np.array(f)


def heat_mat(S, name="embers", prints=(), hot=1.0, wind=1.0, hold=26, soak=0.24):
    """Than cháy: đen, tro xám phủ mặt trên, khe nứt và kẽ sâu đỏ cam, ánh đỏ thở chậm. prints = số dấu chân có thuộc tính p0, p1…"""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    a = lambda k: _attr(nt, k)  # noqa: E731
    tick = W._clock(S, nt, lambda g: g / 30 * 0.55 * wind)
    pos = R._coords(nt, (1, 1, 1))
    slow = W._noise4(nt, pos, tick, 7.0, 3, 0.55)
    fine = R._noise(nt, pos, 95, 5, 0.65)
    ashy = R._noise(nt, pos, 26, 5, 0.6)
    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.feature, vor.inputs["Scale"].default_value = "DISTANCE_TO_EDGE", 62
    nt.links.new(pos, vor.inputs["Vector"])
    crack = P._m(nt, "SUBTRACT", 1.0, P._m(nt, "MULTIPLY", vor.outputs[0], 9.0, clamp=True), clamp=True)   # 1 = ngay khe nứt
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    up = P._m(nt, "MULTIPLY", P._dot(nt, geo.outputs["Normal"], (0, 0, 1)), 1.0, clamp=True)
    deep = a("deep")                                                               # 1 = kẽ sâu giữa các cục
    warm = P._m(nt, "MULTIPLY", P._m(nt, "ADD", a("heat"), P._m(nt, "MULTIPLY", P._m(nt, "SUBTRACT", slow, 0.5), 1.5)), hot, clamp=True)
    cool = None
    for i, f0 in enumerate(prints):                                                # sẫm ngay khi chân chạm, đỏ lại sau khoảng 2–4 giây
        w = W._clock(S, nt, lambda g, f0=f0: float(st((g - f0) / 2.5) * (1 - 0.92 * st((g - f0 - hold) / 95))))
        one = P._m(nt, "MULTIPLY", a(f"p{i}"), w)
        cool = one if cool is None else P._m(nt, "MAXIMUM", cool, one)
    if cool is not None:
        warm = P._m(nt, "MULTIPLY", warm, P._m(nt, "SUBTRACT", 1.0, P._m(nt, "MULTIPLY", cool, 0.97), clamp=True))
    ash = P._m(nt, "MULTIPLY", P._m(nt, "MULTIPLY", up, P._m(nt, "MULTIPLY", P._m(nt, "SUBTRACT", ashy, 0.43), 4.5, clamp=True)), P._m(nt, "SUBTRACT", 1.0, P._m(nt, "MULTIPLY", crack, 0.7)))
    base = P._mix(nt, ash, P._mix(nt, fine, (0.006, 0.0055, 0.005), (0.030, 0.027, 0.025)), P._mix(nt, fine, (0.085, 0.078, 0.072), (0.33, 0.31, 0.295)))
    nt.links.new(base, p.inputs["Base Color"])
    p.inputs["Roughness"].default_value, p.inputs["Specular IOR Level"].default_value = 0.92, 0.15
    # độ nóng nhìn thấy: khe và kẽ sâu mạnh, mặt phủ tro yếu
    seen = P._m(nt, "ADD", P._m(nt, "MULTIPLY", deep, 1.35), P._m(nt, "MULTIPLY", crack, 0.62))
    seen = P._m(nt, "ADD", seen, P._m(nt, "MULTIPLY", P._m(nt, "SUBTRACT", 1.0, ash), 0.62))
    seen = P._m(nt, "ADD", seen, soak)                                            # đỏ thấu qua cả lớp tro: nhờ vậy dấu chân sẫm mới đọc được
    glow = P._m(nt, "MULTIPLY", P._m(nt, "MULTIPLY", seen, warm), P._m(nt, "ADD", 0.55, P._m(nt, "MULTIPLY", fine, 0.9)), clamp=True)
    c = R._ramp(nt, glow, [(0.0, (0.0, 0.0, 0.0)), (0.16, (0.10, 0.004, 0.0)), (0.42, (0.85, 0.075, 0.004)), (0.72, (1.0, 0.26, 0.022)), (1.0, (1.0, 0.56, 0.13))])
    nt.links.new(c, p.inputs["Emission Color"])
    nt.links.new(P._m(nt, "MULTIPLY", P._m(nt, "POWER", glow, 1.7), 9.0), p.inputs["Emission Strength"])
    R._bump(nt, p, P._m(nt, "SUBTRACT", fine, P._m(nt, "MULTIPLY", crack, 0.8)), 0.65, 0.0016)
    m.cycles.emission_sampling = "NONE"
    return m


def _attr(nt, k):
    n = nt.nodes.new("ShaderNodeAttribute")
    n.attribute_name = k
    return n.outputs["Fac"]


def print_field(x, y, at, yaw, side):
    """Độ phủ 0–1 của một dấu bàn chân trần: gót, mép ngoài, đệm chân, năm ngón. at = giữa bàn chân; yaw = hướng mũi chân (0 = −y)."""
    c, s = math.cos(yaw), math.sin(yaw)
    dx, dy = x - at[0], y - at[1]
    u, v = (dx * c + dy * s) * (1 if side == "L" else -1), -dx * s + dy * c
    out = np.zeros_like(x)
    for px, py, rx, ry in ((0.0, 0.088, 0.031, 0.036), (0.014, 0.020, 0.022, 0.060), (0.0, -0.058, 0.046, 0.036), *PRINT[3:]):
        d = np.sqrt(((u - px) / rx) ** 2 + ((v - py) / ry) ** 2)
        out = np.maximum(out, 1 - st((d - 0.98) / 0.50))
    return out


def bed(S, x=(-0.62, 0.62), y=(-2.2, 2.2), *, prints=(), size=0.030, seed=4, hot=1.0, name="embers", keep=None, layers=2, near=None, hold=26, soak=0.24):
    """Thảm than: vài nghìn cục chồng hai lớp, nén phẳng ở giữa. prints = [(khung chạm, (x, y), yaw, "R"|"L")]. near = (x, y, bán kính): vùng sát ống kính dùng cục nhiều chi tiết."""
    rnd = np.random.RandomState(seed)
    kinds = {n: [lump(seed * 31 + i, n) for i in range(9)] for n in ((4, 6, 10) if near else (4, 6))}
    VV, FF, deep, heat, n0 = [], [], [], [], 0
    for lay in range(layers):
        gap = size * (1.36 if lay == layers - 1 else 1.25)
        for ix in range(int((x[1] - x[0]) / gap) + 1):
            for iy in range(int((y[1] - y[0]) / gap) + 1):
                cx = x[0] + (ix + (iy % 2) * 0.5) * gap + rnd.normal(0, gap * 0.20)
                cy = y[0] + iy * gap + rnd.normal(0, gap * 0.20)
                ex, ey = (cx - (x[0] + x[1]) / 2) / (x[1] - x[0]) * 2, (cy - (y[0] + y[1]) / 2) / (y[1] - y[0]) * 2
                edge = abs(ex) ** 6 + abs(ey) ** 14
                if edge > rnd.uniform(0.75, 1.15) or (keep and not keep(cx, cy)):
                    continue
                close = near and math.hypot(cx - near[0], cy - near[1]) < near[2]
                v, f = kinds[4 if lay < layers - 1 else 10 if close else 6][rnd.randint(9)]
                k = size * rnd.uniform(0.52, 1.0) * (0.75 if edge > 0.6 else 1)
                q = _turn(rnd)
                w = (v * k) @ q.T
                top = -size * 0.95 * (layers - 1 - lay) - rnd.uniform(0, 0.35) * size + 0.004 * math.sin(cx * 9) * math.sin(cy * 5)
                w = w + np.array([cx, cy, top - w[:, 2].max()])
                VV.append(w)
                FF.append(f + n0)
                n0 += len(w)
                h = float(np.clip(1.05 + 0.40 * mn.noise(Vector((cx * 3.1, cy * 3.1, seed))) + rnd.normal(0, 0.12) - 0.75 * st((edge - 0.35) / 0.6), 0, 1.25))
                heat.append(np.full(len(w), h))
                deep.append(st((-w[:, 2] - size * 0.26) / (size * 0.62)))
    VV, FF = np.concatenate(VV), np.concatenate(FF)
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(VV))
    me.vertices.foreach_set("co", VV.astype(np.float32).ravel())
    me.loops.add(FF.size)
    me.loops.foreach_set("vertex_index", FF.ravel())
    me.polygons.add(len(FF))
    me.polygons.foreach_set("loop_start", np.arange(len(FF)) * 4)
    me.polygons.foreach_set("use_smooth", np.ones(len(FF), bool))
    me.update(calc_edges=True)
    rows = {"deep": np.concatenate(deep), "heat": np.concatenate(heat)}
    for i, (_f, at, yaw, side) in enumerate(prints):
        rows[f"p{i}"] = print_field(VV[:, 0], VV[:, 1], at, yaw, side) * (VV[:, 2] > -size * 2.2)
    for k, w in rows.items():
        me.attributes.new(k, "FLOAT", "POINT").data.foreach_set("value", np.asarray(w, np.float32))
    me.materials.append(heat_mat(S, f"{name}_mat", [q[0] for q in prints], hot, hold=hold, soak=soak))
    ob = Q.put(name, me)
    under = Q.mat(f"{name}_under", lambda n: R.solid(n, (1.0, 0.11, 0.006), rough=1.0, glow=0.12 * hot))           # lớp than chìm phía dưới: kẽ nào nhìn sâu cũng đỏ
    under.cycles.emission_sampling = "NONE"
    nt = under.node_tree                                                            # vụn than lổn nhổn chứ không phải tấm cam phẳng nhìn thấy qua kẽ
    p = nt.nodes["Principled BSDF"]
    co = R._coords(nt, (1, 1, 1))
    lump_ = P._m(nt, "MULTIPLY", P._m(nt, "SUBTRACT", R._noise(nt, co, 0.9 / size, 5, 0.7), 0.50), 5.0, clamp=True)
    p.inputs["Base Color"].default_value = (0.020, 0.012, 0.009, 1)
    nt.links.new(P._m(nt, "MULTIPLY", lump_, 0.75 * hot), p.inputs["Emission Strength"])
    R._bump(nt, p, lump_, 1.0, size * 0.4)
    P.plane(f"{name}_floor", x[0] + 0.10, x[1] - 0.10, y[0] + 0.12, y[1] - 0.12, under, -size * 2.3)
    return ob


def _turn(rnd):
    a, b, c = rnd.uniform(0, math.tau), rnd.normal(0, 0.30), rnd.normal(0, 0.30)
    ca, sa, cb, sb, cc, sc = math.cos(a), math.sin(a), math.cos(b), math.sin(b), math.cos(c), math.sin(c)
    return np.array([[ca, -sa, 0], [sa, ca, 0], [0, 0, 1]]) @ np.array([[1, 0, 0], [0, cb, -sb], [0, sb, cb]]) @ np.array([[cc, 0, sc], [0, 1, 0], [-sc, 0, cc]])


def fireglow(S, x=(-0.5, 0.5), y=(-2.0, 2.0), power=60, n=3, seed=2, z=0.10):
    """Ánh đỏ hắt từ thảm than lên người: vài tấm đèn nằm sát mặt than, lập loè nhẹ."""
    ys = np.linspace(y[0], y[1], 2 * n + 1)[1::2]
    for i, q in enumerate(ys):
        d = P.soft(((x[0] + x[1]) / 2, q, z), ((x[0] + x[1]) / 2, q, 3.0), power / n, (1.0, 0.33, 0.085), x[1] - x[0], (y[1] - y[0]) / n)
        d.visible_camera = False
        S.value(d.data, "energy", lambda g, i=i: power / n * (1 + 0.10 * math.sin(g * 0.31 + i * 2.1) + 0.07 * math.sin(g * 0.83 + i + seed)))


# ================================================================ tàn lửa, tro, khói
def sparks(S, f0, at, n=60, *, name="sparks", up=1.5, wide=0.55, seed=3, r=0.0016, life=(16, 46), g=2.0):
    """Tàn lửa bật lên quanh điểm chạm: bay cong, rung theo hơi nóng, tắt dần. at = (x, y, z)."""
    rnd = np.random.RandomState(seed)
    m = Q.mat("spark_hot", lambda nm: R.solid(nm, (1.0, 0.42, 0.10), rough=0.5, glow=30.0))
    m.cycles.emission_sampling = "NONE"
    bit = Q.shared("spark_bit", lambda nm: Kit().ball((0, 0, 0), 1.0, m, 6).mesh(nm))
    for i in range(n):
        a, sp = rnd.uniform(0, math.tau), rnd.uniform(0.15, 1.0)
        v = np.array([math.cos(a) * sp * wide, math.sin(a) * sp * wide, up * rnd.uniform(0.35, 1.0)])
        L, w, b = rnd.uniform(*life), rnd.uniform(4, 9), f0 + rnd.uniform(0, 5)
        p0 = np.array(at) + np.array([math.cos(a), math.sin(a), 0]) * rnd.uniform(0.02, 0.07)
        q = Q.put(f"{name}{i}", bit)
        q.visible_shadow = False

        k0 = r * rnd.uniform(0.5, 1.4)

        def go(f, v=v, L=L, w=w, b=b, p0=p0, k=k0):
            t = max(0.0, f - b) / 30
            u = (f - b) / L
            drag = (1 - math.exp(-2.2 * t)) / 2.2
            c = p0 + v * drag + np.array([0.02 * math.sin(w * t), 0.02 * math.cos(w * 0.8 * t), -0.5 * g * t * t * 0.35])
            s = 0.0 if u < 0 or u > 1 else k * (1 - u) ** 0.5
            return tuple(c), max(s, 1e-6)
        S.value(q, "location", lambda f, go=go: go(f)[0][0], 0)
        S.value(q, "location", lambda f, go=go: go(f)[0][1], 1)
        S.value(q, "location", lambda f, go=go: go(f)[0][2], 2)
        for c in range(3):
            S.value(q, "scale", lambda f, go=go: go(f)[1], c)


def drift(S, box, n=70, seed=5, name="drift", r=0.0013):
    """Tàn lửa nhỏ bay lơ lửng khắp hố, lên chậm theo khí nóng."""
    m = Q.mat("spark_hot", lambda nm: R.solid(nm, (1.0, 0.42, 0.10), rough=0.5, glow=30.0))
    m.cycles.emission_sampling = "NONE"
    P.stream(S, name, m, box, n, (0.05, -0.03, 0.55), "flake", r, 0.12, seed, (0, 0, box[2] / 2))


def smoke(S, name, at, *, h=1.1, r=0.16, dens=0.55, color=(0.75, 0.68, 0.62), rate=0.55, on=None):
    """Sợi khói mỏng bốc lên từ một điểm (khối thể tích thật, trôi theo khung). on(g) = độ đậm 0–1."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out, vol = nt.nodes.new("ShaderNodeOutputMaterial"), nt.nodes.new("ShaderNodeVolumePrincipled")
    vol.inputs["Color"].default_value, vol.inputs["Anisotropy"].default_value = (*color, 1), 0.35
    tc, sep = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    t = W._clock(S, nt, lambda g: -g / 30 * rate)
    mp = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(sep.outputs["X"], mp.inputs[0])
    nt.links.new(sep.outputs["Y"], mp.inputs[1])
    nt.links.new(P._m(nt, "ADD", P._m(nt, "MULTIPLY", sep.outputs["Z"], 0.55), t), mp.inputs[2])
    n = W._noise4(nt, mp.outputs[0], W._clock(S, nt, lambda g: g / 30 * 0.3), 1.0 / r * 0.55, 4, 0.6)
    z = P._m(nt, "DIVIDE", sep.outputs["Z"], h, clamp=True)
    wide = P._m(nt, "ADD", r * 0.30, P._m(nt, "MULTIPLY", z, r * 0.62))
    d = P._m(nt, "DIVIDE", P._m(nt, "SQRT", P._m(nt, "ADD", P._m(nt, "MULTIPLY", sep.outputs["X"], sep.outputs["X"]), P._m(nt, "MULTIPLY", sep.outputs["Y"], sep.outputs["Y"]))), wide)
    core = P._m(nt, "SUBTRACT", 1.0, d, clamp=True)
    k = P._m(nt, "MULTIPLY", P._m(nt, "MULTIPLY", core, P._m(nt, "SUBTRACT", n, 0.42), clamp=True), P._m(nt, "SUBTRACT", 1.0, P._m(nt, "POWER", z, 1.6)))
    k = P._m(nt, "MULTIPLY", k, dens * 60)
    if on:
        k = P._m(nt, "MULTIPLY", k, W._clock(S, nt, on))
    nt.links.new(k, vol.inputs["Density"])
    nt.links.new(vol.outputs[0], out.inputs["Volume"])
    ob = Kit().box((2 * r, 2 * r, h), (0, 0, h / 2), m).ob(name)
    ob.location = at
    ob.visible_shadow = False
    return ob
