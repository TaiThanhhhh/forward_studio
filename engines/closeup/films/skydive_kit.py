"""Đồ nghề riêng của phim "How fast can a skydiver fall?" (D-057): Ava, Leo, vải phần phật, tóc bay, đồng hồ tốc độ, không khí nhìn thấy được, chim cắt."""
import math

import bpy
import moves
import numpy as np
import places
import props as Q
import rig as R
import tug_parts as P
from mathutils import Matrix, Vector
from props import Kit, col

TAU, FPS = math.tau, 30.0
AVA = {"build": "woman", "skin": "#cf9a74", "hair": "#2c170e", "hairdo": "bun", "suit": "skydive", "suit_color": "suit:#12858c:#e6a92c", "hat": "sky:#e9ebea", "gloves": "#17191d", "shoes": "runners:#eceae4:#12858c"}
LEO = {"build": "man", "skin": "#a8714c", "hair": "#17100b", "hairdo": "short", "beard": "stubble", "suit": "skydive", "suit_color": "suit:#d8561a:#2a2f38", "hat": "sky:#23272e", "gloves": "#17191d", "shoes": "runners:#30343a:#d8561a"}
SIZE = 0.94
UP = Vector((0, 0, 1))


def st(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def ease(g, a, b):
    """0 → 1 giữa hai khung, vào ra êm."""
    return st((g - a) / max(1e-6, b - a))


def lerp(a, b, u):
    return a + (b - a) * u


def turn(x=0.0, y=0.0, z=0.0):
    return Matrix.Rotation(math.radians(z), 4, "Z") @ Matrix.Rotation(math.radians(y), 4, "Y") @ Matrix.Rotation(math.radians(x), 4, "X")


def path(rows):
    """Đường êm qua các mốc [(khung, giá trị | bộ số)]: hàm(khung) → số | Vector."""
    rows = rows if len(rows) > 1 else [rows[0], (rows[0][0] + 1, rows[0][1])]
    fs = [r[0] for r in rows]
    vs = [tuple(r[1]) if isinstance(r[1], (tuple, list, Vector)) else (r[1],) for r in rows]
    fn = [Q.pchip(fs, [v[i] for v in vs]) for i in range(len(vs[0]))]
    if len(fn) == 1:
        return lambda g: float(fn[0](g))
    return lambda g: Vector([float(q(g)) for q in fn])


def fell(rows, base=0.0):
    """Quãng đã rơi (m) theo khung phim từ các mốc tốc độ [(khung, m/s)]."""
    v = path(rows)
    f0 = int(rows[0][0])
    xs = np.arange(f0 - 2, int(rows[-1][0]) + 5)
    ds = base + np.concatenate([[0], np.cumsum([v(g) / FPS for g in xs[:-1]])])
    return lambda g: float(np.interp(g, xs, ds))


# ================================================================ vải, tóc, má rung trong gió
def _texture(name, size):
    tx = bpy.data.textures.get(name) or bpy.data.textures.new(name, "CLOUDS")
    tx.noise_scale, tx.noise_depth = size, 1
    return tx


def _group(ob, name, fn):
    """Nhóm đỉnh theo toạ độ lúc đứng thẳng: fn(mảng xyz) → 0..1."""
    x = np.empty(len(ob.data.vertices) * 3, np.float32)
    ob.data.vertices.foreach_get("co", x)
    w = np.clip(fn(x.reshape(-1, 3)), 0, 1)
    vg = ob.vertex_groups.get(name) or ob.vertex_groups.new(name=name)
    for lv in range(1, 11):
        hit = np.nonzero(np.round(w * 10).astype(int) == lv)[0]
        if len(hit):
            vg.add([int(i) for i in hit], lv / 10, "REPLACE")
    return vg


def _ripple(S, ob, name, group, size, k, speed, wind, on=None):
    e = Q.empty(f"{ob.name}_{name}")
    d = Vector(wind).normalized()
    S.move(e, lambda g: d * speed * g / FPS + Vector((0.013 * math.sin(g * 1.7), 0.011 * math.sin(g * 2.3), 0)))
    m = ob.modifiers.new(name, "DISPLACE")
    m.texture, m.texture_coords, m.texture_coords_object, m.mid_level, m.vertex_group = _texture(f"{name}{size}", size), "OBJECT", e, 0.5, group
    if on:
        S.value(m, "strength", lambda g: k * on(g))
    else:
        m.strength = k
    return m


def fresh():
    """Vật của sân khấu đang dựng. Sân khấu dựng xong đã nằm trong bộ sưu tập riêng: tên người trùng nhau (ava, man) thì không đụng tới."""
    done = {ob for c in bpy.context.scene.collection.children for ob in c.objects}
    return [ob for ob in bpy.data.objects if ob not in done]


def parts(who, *words):
    return [ob for ob in fresh() if ob.type == "MESH" and ob.name.startswith(f"{who}:") and any(w in ob.name for w in words)]


def flutter(S, who, k=1.0, wind=(0, 0, 1), on=None, cheeks=1.0):
    """Tay áo, ống quần rung phần phật, má gợn: sóng chạy dọc theo gió. on = hàm(khung) → độ mạnh."""
    for ob in parts(who, ":suit"):
        if "helmet" in ob.name or "glove" in ob.name:
            continue
        def loose(x):
            r = np.hypot(x[:, 0], x[:, 1] * 1.3)
            arm, leg = np.clip((np.abs(x[:, 0]) - 0.19) / 0.05, 0, 1) * (x[:, 2] > 0.7), np.clip((0.82 - x[:, 2]) / 0.12, 0, 1)
            return np.maximum(np.maximum(arm, leg), 0.22 * (r > 0.1))
        _group(ob, "flap", loose)
        _ripple(S, ob, "flapA", "flap", 0.075, 0.034 * k, 2.4, wind, on)
        _ripple(S, ob, "flapB", "flap", 0.030, 0.010 * k, 3.7, wind, on)
    if cheeks:
        for ob in parts(who, ":skin"):
            _group(ob, "cheek", lambda x: np.exp(-(((np.abs(x[:, 0]) - 0.043) / 0.016) ** 2 + ((x[:, 2] - 1.474) / 0.020) ** 2)) * (x[:, 1] < -0.06))
            _ripple(S, ob, "cheekA", "cheek", 0.030, 0.012 * cheeks, 1.1, wind, on)


def ponytail(S, who, wind=(0, 0, 1), length=0.30, color="#2c170e", at=(0, 0.045, 1.505), k=1.0):
    """Đuôi tóc thò ra dưới mũ, bay xuôi gió. wind = hướng hoặc hàm(khung)."""
    m = Q.mat("tail", lambda n: R.solid(n, R.hexlin(color), rough=0.42, noise=0.3, scale=220))
    kit, rnd = Kit(), R.rng(5)
    for _ in range(70):
        a, r, ln = rnd.uniform(0, TAU), 0.011 * math.sqrt(rnd.random()), length * rnd.uniform(0.62, 1.05)
        d, o = Vector((math.cos(a), math.sin(a), 0)), rnd.uniform(1.4, 3.6)
        kit.tube([d * r * (1 + o * (u ** 1.5) * (1 - 0.35 * u)) + UP * ln * u for u in np.linspace(0, 1, 13)], 0.0013, m, n=4, radii=[1.0 - 0.85 * u ** 3 for u in np.linspace(0, 1, 13)])
    kit.lathe([(0.0125, -0.006), (0.0155, 0.0), (0.0155, 0.010), (0.0125, 0.016)], col("hairtie", (0.60, 0.30, 0.02), rough=0.8), n=20)
    ob = kit.ob(f"{who}_tail")
    vg = ob.vertex_groups.new(name="free")
    for v in ob.data.vertices:
        vg.add([v.index], min(1.0, max(0.0, v.co.z / length)) ** 1.4, "REPLACE")
    fn = wind if callable(wind) else (lambda _g: Vector(wind))
    for i, axis in enumerate("XY"):
        e = Q.empty(f"{who}_tailwind{axis}", (3.1 * i, 0, 0))
        S.move(e, lambda g, i=i: Vector((3.1 * i, 0, 1.55 * g / FPS)))
        mod = ob.modifiers.new(axis, "DISPLACE")
        mod.texture, mod.texture_coords, mod.texture_coords_object, mod.direction, mod.mid_level, mod.strength, mod.vertex_group = _texture("tail0.16", 0.16), "OBJECT", e, axis, 0.5, 0.17 * k, "free"

    def put(g):
        return Matrix.Translation(S.bone(who, "head", g) @ Vector(at)) @ UP.rotation_difference(fn(g)).to_matrix().to_4x4()
    return S.move(ob, put)


# ================================================================ đồng hồ tốc độ trên cổ tay trái
WR = moves.J["wrL"]
ARMDIR = (moves.J["wrL"] - moves.J["elL"]).normalized()
DIAL_N = (Vector((0, 1, 0)) - ARMDIR * ARMDIR.y).normalized()
DIAL = WR - ARMDIR * 0.022 + DIAL_N * 0.060


def dial_at(S, who, g):
    """(tâm mặt, hướng mặt, hướng số 12) trong thế giới."""
    m = S.bone(who, "foreL", g)
    r = m.to_3x3().normalized()
    return m @ DIAL, r @ DIAL_N, r @ ARMDIR


def dial(S, who, speed):
    """Đồng hồ tốc độ rơi kiểu đeo tay của dân nhảy dù: vỏ cao su, kính vòm, vạch phát sáng, kim cam. speed = hàm(khung) → 0..1 (hết vòng số)."""
    case, rub, face = col("dial_case", (0.045, 0.05, 0.055), rough=0.35, metal=0.7), col("dial_rubber", (0.02, 0.021, 0.024), rough=0.65), col("dial_face", (0.012, 0.014, 0.018), rough=0.55)
    ink, hot, warm = col("dial_ink", (0.85, 0.90, 0.92), glow=0.35), col("dial_needle", (1.0, 0.25, 0.02), glow=0.9), col("dial_zone", (0.95, 0.42, 0.04), glow=0.4)
    k = Kit().lathe([(0, -0.012), (0.030, -0.012), (0.034, -0.008), (0.034, 0.002), (0.0325, 0.006), (0.0295, 0.0075), (0.0288, 0.005), (0.0288, 0.002)], case, n=64).lathe([(0.0288, 0.002), (0, 0.002)], face, n=48)
    for i in range(12):
        a = i * TAU / 12
        k.box((0.004, 0.0035, 0.007), (0.0345 * math.sin(a), 0.0345 * math.cos(a), -0.003), rub, 0.001, (0, 0, -a))
    span = lambda u: math.radians(-140 + 280 * u)  # noqa: E731
    for i in range(41):
        a, big = span(i / 40), i % 5 == 0
        k.box((0.0011 if big else 0.0006, 0.0055 if big else 0.0030, 0.0004), (0, 0, 0), ink if i < 30 else warm, 0, mx=Matrix.Rotation(-a, 4, "Z") @ Matrix.Translation((0, 0.0245 if big else 0.0258, 0.0025)))
    k.tube([(0.0280 * math.sin(span(u)), 0.0280 * math.cos(span(u)), 0.0024) for u in np.linspace(0.75, 1.0, 14)], 0.0006, warm, n=5)   # sát viền, ngoài vạch: trong nữa là đè lên số 160, 200
    k.grid([[(math.cos(a) * 0.037, w, -0.053 + math.sin(a) * 0.041) for a in np.linspace(math.radians(142), math.radians(398), 40)] for w in (-0.013, 0.013)], rub)
    for s in (-1, 1):
        k.box((0.012, 0.026, 0.008), (s * 0.031, 0, -0.017), rub, 0.003, (0, s * 0.7, 0))
    ob = k.ob(f"{who}_dial")
    n = Kit().add([(-0.0013, -0.005, 0), (0.0013, -0.005, 0), (0.0004, 0.0225, 0), (-0.0004, 0.0225, 0), (-0.0013, -0.005, 0.0008), (0.0013, -0.005, 0.0008), (0.0004, 0.0225, 0.0008), (-0.0004, 0.0225, 0.0008)],
                  [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], hot, False).lathe([(0.0028, 0), (0.0028, 0.0016), (0, 0.0018)], case, n=16).ob(f"{who}_needle")

    def frame(g):
        p, z, y = dial_at(S, who, g)
        y = -(y - z * y.dot(z)).normalized()                                        # số 100 quay về phía bàn tay: máy quay nhìn từ đó đọc xuôi
        return Matrix.Translation(p) @ Matrix((y.cross(z), y, z)).transposed().to_4x4()
    flat = Matrix.Rotation(-math.pi / 2, 4, "X")                                    # số dặm một giờ: 0 … 200, vạch 120 nằm đúng chỗ kim dừng
    for i, t in enumerate(("0", "40", "80", "120", "160", "200")):
        a, h = span(i / 5), 0.0047
        d = P.digits(t, ink, (0, 0, 0), h, f"{who}_d{t}")
        spot = Matrix.Translation((0.0178 * math.sin(a) - 0.38 * h * len(t), 0.0178 * math.cos(a) - h / 2, 0.0026)) @ flat
        S.move(d, lambda g, spot=spot: frame(g) @ spot)
    S.move(ob, frame)
    S.move(n, lambda g: frame(g) @ Matrix.Translation((0, 0, 0.0036)) @ Matrix.Rotation(-span(speed(g)), 4, "Z"))
    return ob


# ================================================================ không khí nhìn thấy được
def _veil(name, color, power, attr=None, edge=1.8, core=0.05):
    """Vật liệu mờ: viền sáng, lòng trong; attr = thuộc tính đỉnh nhân thêm vào độ rõ. Trả về (vật liệu, ổ cắm độ rõ 0..1)."""
    m = bpy.data.materials.new(Q.tagged(name))
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    new = nt.nodes.new
    out, mix, tr, em, lw, pw, add, on = (new(q) for q in ("ShaderNodeOutputMaterial", "ShaderNodeMixShader", "ShaderNodeBsdfTransparent", "ShaderNodeEmission", "ShaderNodeLayerWeight", "ShaderNodeMath", "ShaderNodeMath", "ShaderNodeMath"))
    val = new("ShaderNodeValue")
    em.inputs[0].default_value, em.inputs[1].default_value = (*color, 1), power
    lw.inputs[0].default_value = 0.5
    pw.operation, pw.inputs[1].default_value, add.operation, add.inputs[1].default_value, on.operation, on.use_clamp = "POWER", edge, "ADD", core, "MULTIPLY", True
    val.outputs[0].default_value = 1.0
    for a, b in ((lw.outputs["Facing"], pw.inputs[0]), (pw.outputs[0], add.inputs[0]), (add.outputs[0], on.inputs[0]), (val.outputs[0], on.inputs[1]), (on.outputs[0], mix.inputs[0]), (tr.outputs[0], mix.inputs[1]), (em.outputs[0], mix.inputs[2]), (mix.outputs[0], out.inputs[0])):
        nt.links.new(a, b)
    if attr:
        fade, mul = new("ShaderNodeAttribute"), new("ShaderNodeMath")
        fade.attribute_name, mul.operation = attr, "MULTIPLY"
        nt.links.new(on.outputs[0], mul.inputs[0])
        nt.links.new(fade.outputs["Fac"], mul.inputs[1])
        nt.links.new(mul.outputs[0], mix.inputs[0])
    m.cycles.emission_sampling = "NONE"
    return m, val.outputs[0]


def parcels(S, name, rows, r=0.012, color=(0.86, 0.93, 1.0), power=0.85):
    """Hạt băng, bụi nước li ti trong không khí, nhoè thành vệt ngắn theo chiều gió như máy quay thật thu được (không còn là bong bóng).

    rows = [hàm(khung) → (vị trí, vận tốc m/khung, cỡ 0..1)]."""
    m, _on = _veil(f"{name}_air", color, power, edge=0.35, core=0.30)
    me = Kit().tube([(0, 0, -0.5), (0, 0, -0.2), (0, 0, 0.2), (0, 0, 0.5)], 1.0, m, n=8, radii=[0.04, 0.8, 1.0, 0.06], res=4).mesh(name)
    slim = min(0.0034, 0.11 * r + 0.0006)

    def put(fn):
        def at(g):
            p, v, s = fn(g)
            v = Vector(v)
            q = UP.rotation_difference(v).to_matrix().to_4x4() if v.length > 1e-6 else Matrix()
            ln = max(4.0 * slim, min(0.26, v.length * 1.15))
            w = max(1e-4, slim * min(1.2, s))
            return Matrix.Translation(p) @ q @ Matrix.Diagonal((w, w, max(1e-4, ln * min(1.0, s)), 1))
        return at
    out = []
    for i, fn in enumerate(rows):
        ob = Q.put(f"{name}{i}", me)
        ob.visible_shadow = False
        out.append(S.move(ob, put(fn), scale=True))
    return out


def ribbons(S, name, lines, run, *, on=None, w=0.004, gap=0.9, fill=0.12, color=(0.72, 0.89, 1.0), power=1.4, seed=3, fade=0.16):
    """Dải khí mảnh chảy dọc theo đường: lines = [[điểm, …]]; run(khung) = quãng khí đã đi (m); on(khung) = độ rõ 0..1; gap = khoảng cách hai vệt sáng (m)."""
    m = bpy.data.materials.new(Q.tagged(name))
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    new = nt.nodes.new
    out, mix, tr, em, s, e, run_, on_ = (new(q) for q in ("ShaderNodeOutputMaterial", "ShaderNodeMixShader", "ShaderNodeBsdfTransparent", "ShaderNodeEmission", "ShaderNodeAttribute", "ShaderNodeAttribute", "ShaderNodeValue", "ShaderNodeValue"))
    s.attribute_name, e.attribute_name = "s", "fade"
    em.inputs[0].default_value, em.inputs[1].default_value = (*color, 1), power

    def math_(op, a, b, clamp=False):
        n = new("ShaderNodeMath")
        n.operation, n.use_clamp = op, clamp
        for i, v in enumerate((a, b)):
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                nt.links.new(v, n.inputs[i])
        return n.outputs[0]
    wave = math_("SINE", math_("MULTIPLY", math_("SUBTRACT", s.outputs["Fac"], run_.outputs[0]), TAU / gap), 0)
    dash = math_("POWER", math_("ADD", math_("MULTIPLY", wave, 0.5), 0.5), 3.2)              # vệt mềm hai đầu, giữa các vệt gần như trong suốt
    a = math_("MULTIPLY", math_("ADD", math_("MULTIPLY", dash, 0.85 - fill), fill * 0.35), e.outputs["Fac"])
    nt.links.new(math_("MULTIPLY", a, on_.outputs[0], True), mix.inputs[0])
    for p, q in ((tr.outputs[0], mix.inputs[1]), (em.outputs[0], mix.inputs[2]), (mix.outputs[0], out.inputs[0])):
        nt.links.new(p, q)
    m.cycles.emission_sampling = "NONE"
    S.value(run_.outputs[0], "default_value", run)
    S.value(on_.outputs[0], "default_value", on or (lambda _g: 1.0))
    kit, ss, ff, rnd = Kit(), [], [], R.rng(seed)
    for ln in lines:
        p = np.array([tuple(q) for q in ln], float)
        d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
        u, off = d / d[-1], rnd.uniform(0, gap)
        f = np.clip(np.minimum(u, 1 - u) / fade, 0, 1)
        kit.tube(p, 0.42 * w, m, n=5, radii=0.15 + 0.85 * f)
        ss += list(np.repeat(d + off, 5))
        ff += list(np.repeat(f, 5))
    ob = kit.ob(name)
    for k, v in (("s", ss), ("fade", ff)):
        ob.data.attributes.new(k, "FLOAT", "POINT").data.foreach_set("value", np.array(v, np.float32))
    ob.visible_shadow = False
    return ob


def around(r, *, wide=1.8, rings=3, spokes=12, lo=-1.6, hi=2.2, squash=(1, 1), n=40, seed=8, keep=None, wake=0.35):
    """Đường dòng của khí đi lên vòng quanh một khối tròn bán kính r ở gốc; squash = (ngang, dọc) theo x, y. Phía sau khép lại từ từ (wake)."""
    rnd, out = R.rng(seed), []
    for i in range(rings):
        b = r * wide * math.sqrt((i + 0.35) / rings)
        for j in range(spokes):
            t = TAU * (j + 0.5 * (i % 2) + rnd.uniform(-0.22, 0.22)) / spokes
            if keep and not keep(math.cos(t), math.sin(t)):
                continue
            pts = []
            for z in np.linspace(lo, hi, n):
                push = 1.12 * r * math.exp(-abs(z / (r * (0.75 if z < 0 else 1.0 / max(0.05, wake)))) ** 2)
                x = (b ** 3 + push ** 3) ** (1 / 3)
                pts.append(Vector((x * math.cos(t) * squash[0], x * math.sin(t) * squash[1], z)))
            out.append(pts)
    return out


# ================================================================ trời
def air(S, fallen, time="day", light=0.0, **kw):
    out = places.sky(S, time, speed=fallen, **kw)
    S.exposure += light
    return out


def face_light(at, look, power=10, size=0.7, color=(1.0, 0.90, 0.80)):
    ob = R.area(at, look, power, color, size)
    ob.visible_camera = False
    return ob


def rush(lines, n, dist, *, on=None, size=1.0, seed=4):
    """Túi khí chạy theo các đường dòng: dist(khung) = quãng đã đi (m); on(khung, i) = độ hiện của túi thứ i. Dùng cho parcels()."""
    rnd, out = R.rng(seed), []
    tab = []
    for ln in lines:
        p = np.array([tuple(q) for q in ln], float)
        d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
        tab.append((p, d))
    for i in range(n):
        p, d = tab[int(rnd.random() * len(tab)) % len(tab)]
        ph, big = rnd.random(), size * rnd.uniform(0.65, 1.3)

        def fn(g, p=p, d=d, ph=ph, big=big, i=i):
            s = (ph * d[-1] + dist(g)) % d[-1]
            at = lambda q: Vector([float(np.interp(q, d, p[:, k])) for k in range(3)])  # noqa: E731
            u, v = s / d[-1], dist(g) - dist(g - 1)
            q = at(s)
            return q, (at(min(d[-1], s + 0.02)) - q) / 0.02 * v, big * min(1.0, min(u, 1 - u) * 8) * (on(g, i) if on else 1.0)
        out.append(fn)
    return out


def arrow(S, name, base, length, up=True, *, r=0.045, color=(0.55, 0.85, 1.0), power=1.0, on=None):
    """Mũi tên lực trong mờ: base(khung) = chỗ gắn (đầu mũi tên chỉ lên chạm vào đó, hoặc gốc mũi tên chỉ xuống); length(khung) = mét."""
    m, val = _veil(name, color, 0.75 * power, edge=0.6, core=0.55)
    r *= 0.42
    if on:
        S.value(val, "default_value", on)
    head = r * 3.6
    a = Kit().tube([(0, 0, 0), (0, 0, 1)], r, m, n=24).ob(f"{name}_shaft")
    b = Kit().lathe([(0, 0), (r * 2.3, 0), (r * 2.2, r * 0.25), (0, head)], m, n=28).ob(f"{name}_head")
    for ob in (a, b):
        ob.visible_shadow = False
    s = 1 if up else -1

    def ends(g):
        p, ln = Vector(base(g)), max(head + 0.02, length(g))
        lo = p - UP * ln if up else p
        return lo, ln
    S.move(a, lambda g: Matrix.Translation(ends(g)[0]) @ Matrix.Diagonal((1, 1, s * (ends(g)[1] - head), 1)), scale=True)
    S.move(b, lambda g: Matrix.Translation(ends(g)[0] + UP * s * (ends(g)[1] - head)) @ Matrix.Diagonal((1, 1, s, 1)), scale=True)
    return m


def hull_ring(S, name, pts, z, *, pad=0.10, w=0.006, on=None, color=(1.0, 0.80, 0.42), power=3.0):
    """Đường viền mềm ôm một nhóm điểm (nhìn từ dưới lên), nằm ngang ở cao độ z."""
    p = np.array([(q[0], q[1]) for q in pts])
    c = p.mean(0)
    a = np.linspace(0, TAU, 73)[:-1]
    d = np.stack([np.cos(a), np.sin(a)], 1)
    r = np.array([max(((p - c) @ q).max(), 0.02) for q in d]) + pad
    soft_ = np.array([np.mean([r[(i + k) % 72] for k in range(-4, 5)]) for i in range(72)])
    m, val = _veil(name, color, power, edge=0.5, core=0.6)
    if on:
        S.value(val, "default_value", on)
    ob = Kit().tube([(c[0] + soft_[i % 72] * d[i % 72][0], c[1] + soft_[i % 72] * d[i % 72][1], z) for i in range(73)], w, m, n=8).ob(name)
    ob.visible_shadow = False
    return ob


def supple(prof, wide=0.15):
    """Đường qua các mốc, làm mượt để dòng khí lượn chứ không gãy khúc."""
    raw, lo, hi = path(prof), prof[0][0], prof[-1][0]
    step = wide / 10
    zs = np.arange(lo - 0.6, hi + 0.6, step)
    ker = np.exp(-(np.arange(-24, 25) * step / wide) ** 2)
    val = np.convolve(np.pad([raw(min(hi, max(lo, z))) for z in zs], 24, "edge"), ker / ker.sum(), "valid")
    return lambda z: float(np.interp(z, zs, val))


def sheath(prof, offs=(0.03, 0.10, 0.20), spokes=9, lo=-1.5, hi=2.0, n=80, seed=8, keep=None, squash=(1, 1)):
    """Đường dòng ôm một thân người dài: prof = [(z, bán kính)]; offs = cách da bao nhiêu mét ở phía trước luồng."""
    rad, rnd, out = supple(prof, 0.13), R.rng(seed), []
    for i, b in enumerate(offs):
        for j in range(spokes):
            t = TAU * (j + 0.5 * (i % 2) + rnd.uniform(-0.2, 0.2)) / spokes
            if keep and not keep(math.cos(t), math.sin(t)):
                continue
            out.append([Vector((math.cos(t) * squash[0] * math.hypot(b, rad(z) * 1.04 + 0.012), math.sin(t) * squash[1] * math.hypot(b, rad(z) * 1.04 + 0.012), z)) for z in np.linspace(lo, hi, n)])
    return out


# ================================================================ người
def clear_goggles(who, tint=(0.86, 0.90, 0.92)):
    for ob in parts(who, "helmet"):
        if len(ob.material_slots) > 2:
            ob.material_slots[2].material = Q.clear_glass("goggle", tint)


def dress(S, who, *, tail=False, k=1.0, on=None, cheeks=1.0, wind=(0, 0, 1)):
    """Việc phải làm cho mỗi người nhảy sau S.person: kính trong, vải rung, tóc bay."""
    clear_goggles(who)
    flutter(S, who, k, on=on, cheeks=cheeks, wind=wind)
    if tail:
        ponytail(S, who, wind)


def gaze(m, target):
    """Mắt nhìn một điểm trong thế giới: target = hàm(khung) → Vector."""
    return m.but("look", look=lambda f: (1.0, m["root"](f).inverted() @ Vector(target(f))))


def hand(m, q, rows, shake=0.004, seed=1, world=None):
    """Đưa một bàn tay theo các mốc trong hệ của người: rows = [(khung, độ mạnh 0..1, cổ tay, hướng ngón, hướng lòng bàn tay, nắm)]. world = hàm(khung) → chỗ cổ tay trong thế giới (thay cột cổ tay)."""
    old = {k: m["drive"].get(k) or (lambda _f, k=k: (1.0, m["base"][k])) for k in (f"ha{q}", f"had{q}", f"hap{q}", f"curl{q}", f"pol{q}", f"elb{q}") if k in m["drive"] or k in m["base"]}
    w = path([(r[0], r[1]) for r in rows])
    goal = {k: path([(r[0], r[i]) for r in rows]) for k, i in ((f"ha{q}", 2), (f"had{q}", 3), (f"hap{q}", 4), (f"curl{q}", 5))}

    def chan(k):
        def fn(f):
            a = moves.act.flat(old[k](f)[1])
            u = w(f)
            b = moves.act.flat(goal[k](f)) if k in goal else [0, 0, 0] if k.startswith("pol") else [30.0]
            if world and k == f"ha{q}":
                b = list(m["root"](f).inverted() @ Vector(world(f)))
            elif k == f"ha{q}":
                b = [x + shake * moves.wob(f * 0.9 + i * 5, seed + i) for i, x in enumerate(b)]
            if k.startswith("pol"):
                x = -1 if q == "R" else 1
                b = [x * 0.85, 0.35, -0.55]
            return 1.0, [x * (1 - u) + y * u for x, y in zip(a, b, strict=True)]
        return fn
    free = {f"on{q}": lambda _f: (1.0, 0.0)} if f"on{q}" in m["base"] else {}
    return m.but(**{k: chan(k) for k in old}, **free)


def laid(at=(0, 0, 0), pitch=84.0, yaw=0.0, roll=0.0, size=1.0, pivot=(0, -0.05, 1.0)):
    """Ma trận đặt người: pitch 84 = sấp, −84 = ngửa, 176 = cắm đầu; at = hàm(khung) hoặc điểm (hông)."""
    get = lambda v, g: v(g) if callable(v) else v  # noqa: E731
    return lambda g: Matrix.Translation(Vector(get(at, g))) @ turn(z=get(yaw, g)) @ turn(x=get(pitch, g), y=get(roll, g)) @ Matrix.Scale(size, 4) @ Matrix.Translation(-Vector(pivot))
