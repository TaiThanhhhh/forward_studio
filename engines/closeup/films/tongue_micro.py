"""Phim `tongue`, cỡ kính hiển vi (1 đơn vị ≈ 1 mm): rừng gai lưỡi ngập nước bọt (C06), mao mạch chạy đua với cái lạnh (C08), nước bọt đóng băng giữa các gai (C09), mặt cắt băng cài hai bên (C10)."""
import math

import belly_water as W
import body_kit as BK
import numpy as np
import places_kit as P
import props as Q
import rig as R
import tongue_kit as T
from mathutils import Matrix, Vector
from mathutils.kdtree import KDTree
from props import Kit

ease, path = T.ease, T.path
BG = (0.070, 0.016, 0.014)


# ================================================================ gai lưỡi
def _skin(name, dark, light, **kw):
    return R.flesh(Q.tagged(name), dark, light, **{"scale": 9, "bump": 0.35, "dist": 0.012, "rough": 0.32, "wet": 0.85, "sss": 0.6, "sss_scale": 0.09, "radius": (1.0, 0.28, 0.18), **kw})


def _tipped(m):
    """Thân gai nhạt dần lên ngọn (lớp sừng dày) để nối liền màu với chùm sợi."""
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    old = p.inputs["Base Color"].links[0].from_socket
    tc, sep, mx = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeSeparateXYZ"), nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    nt.links.new(BK.math_(nt, "MULTIPLY", BK.math_(nt, "SUBTRACT", sep.outputs["Z"], 0.17), 5.0, clamp=True), mx.inputs[0])
    nt.links.new(old, mx.inputs[6])
    mx.inputs[7].default_value = (0.88, 0.44, 0.37, 1)
    nt.links.new(mx.outputs[2], p.inputs["Base Color"])
    return m


def _filiform(seed, body, hair):
    """Gai chỉ: thân nón mập, ngọn tua thành chùm sợi sừng ngắn ngả về phía cuống lưỡi."""
    r, k = R.rng(seed), Kit()
    lx, ly, h = r.uniform(-0.03, 0.03), r.uniform(0.03, 0.08), r.uniform(0.33, 0.41)
    k.tube([(0, 0, -0.06), (0, 0.004, 0.08), (lx * 0.5, ly * 0.4, h * 0.70), (lx * 0.9, ly * 0.9, h * 0.94), (lx, ly, h)], 0.112, body, n=20, radii=[1.18, 1.0, 0.86, 0.60, 0.22], res=5)
    for ring, n, q0, ln0 in ((0, 15, 0.076, 0.090), (1, 10, 0.046, 0.125), (2, 4, 0.016, 0.140)):
        for i in range(n):
            a = math.tau * (i + 0.5 * ring) / n + r.uniform(-0.22, 0.22)
            q, ln = q0 * r.uniform(0.85, 1.1), ln0 * r.uniform(0.7, 1.3)
            x, y, z = lx * 0.8 + q * math.cos(a), ly * 0.8 + q * math.sin(a), h * (0.76 + 0.09 * ring)
            k.tube([(x, y, z - 0.02), (x + 0.20 * q * math.cos(a), y + 0.20 * q * math.sin(a) + 0.006, z + ln * 0.5), (x + 0.34 * q * math.cos(a), y + 0.30 * q * math.sin(a) + 0.034, z + ln)], 0.0150, hair, n=6, radii=[0.9, 0.95, 0.10], res=4)
    return k.ob(f"filiform{seed}")


def _fungiform(seed, mat):
    """Gai nấm: mũ tròn đỏ vì mao mạch sát mặt, cổ thắt."""
    r, k = R.rng(seed + 40), Kit()
    s = r.uniform(0.92, 1.08)
    n, m = 40, 48
    prof = Q.pchip([0, 0.18, 0.34, 0.52, 0.70, 0.86, 1.0], [0.27, 0.22, 0.27, 0.345, 0.325, 0.20, 0.0])
    z = Q.pchip([0, 0.18, 0.34, 0.52, 0.70, 0.86, 1.0], [-0.08, 0.12, 0.26, 0.38, 0.49, 0.555, 0.575])
    u, a = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, math.tau, m, endpoint=False), indexing="ij")
    lump = 1 + 0.07 * (P.fbm(np.cos(a) * 2 + seed, np.sin(a) * 2 + u * 2, seed, 4) - 0.5) * 2
    rad = prof(u) * lump * s
    k.grid(np.stack([rad * np.cos(a), rad * np.sin(a), z(u) * s], -1), mat, wrap=True)
    return k.ob(f"fungiform{seed}")


def forest(S, *, x=(-3.0, 3.0), y=(-1.6, 6.5), seed=5, clear=None):
    """Mặt lưỡi: nền mô đỏ, hàng nghìn gai chỉ, lác đác gai nấm. Trả về (n, 3) chân gai và bán kính."""
    rnd = np.random.RandomState(seed)
    body = _tipped(_skin("fil_body", (0.50, 0.125, 0.115), (0.78, 0.30, 0.26)))
    hair = _skin("fil_hair", (0.80, 0.40, 0.33), (0.96, 0.66, 0.56), rough=0.36, sss=0.25, sss_scale=0.03, bump=0.15)
    red = _skin("fun_red", (0.60, 0.095, 0.085), (0.84, 0.270, 0.230), scale=24, bump=0.55, dist=0.016, rough=0.40, wet=0.55)
    base = _skin("tongue_bed", (0.30, 0.045, 0.045), (0.56, 0.135, 0.120), scale=6, bump=0.5)
    ground = lambda X, Y: 0.13 * (P.fbm(np.asarray(X) * 0.55 + 7, np.asarray(Y) * 0.55, 3, 4) - 0.5)  # noqa: E731
    xs, ys = np.arange(x[0] - 0.6, x[1] + 0.6, 0.06), np.arange(y[0] - 0.4, y[1] + 0.6, 0.06)
    X, Y = np.meshgrid(xs, ys)
    P.field("tongue_bed", xs, ys, ground(X, Y), base)
    fun = []
    while len(fun) < 11:
        q = (rnd.uniform(*x), rnd.uniform(*y))
        if (not clear or math.hypot(q[0] - clear[0], q[1] - clear[1]) > clear[2]) and all(math.hypot(q[0] - p[0], q[1] - p[1]) > 1.35 for p in fun):
            fun.append(q)
    gap, pts, i = 0.285, [], 0
    for yy in np.arange(y[0], y[1], gap * 0.866):
        for xx in np.arange(x[0] + (i % 2) * gap / 2, x[1], gap):
            q = (xx + rnd.normal(0, 0.034), yy + rnd.normal(0, 0.034))
            if all(math.hypot(q[0] - p[0], q[1] - p[1]) > 0.43 for p in fun):
                pts.append(q)
        i += 1
    pts = np.array(pts)
    zs = ground(pts[:, 0], pts[:, 1])
    kind = rnd.randint(0, 5, len(pts))
    for v in range(5):
        c = _filiform(v + 1, body, hair)
        w = kind == v
        P.scatter(f"filiforms{v}", c, [(a, b, z, r_, s, t0, t1) for (a, b), z, r_, s, t0, t1 in zip(pts[w], zs[w], rnd.normal(0, 0.5, w.sum()), rnd.uniform(0.86, 1.16, w.sum()), rnd.normal(0, 0.08, w.sum()), rnd.normal(0, 0.08, w.sum()), strict=True)])
    f = np.array(fun)
    for v in range(3):
        P.scatter(f"fungiforms{v}", _fungiform(v, red), [(a, b, float(ground(a, b)), rnd.uniform(0, 6), rnd.uniform(0.9, 1.12)) for a, b in f[v::3]])
    return np.concatenate([pts, f]), np.concatenate([np.full(len(pts), 0.10), np.full(len(f), 0.30)]), ground


def film(S, feet, rad, mat, *, level=0.335, x=(-3.1, 3.1), y=(-1.7, 6.6), step=0.036, rise=0.060):
    """Màng nước bọt: mặt nước nằm giữa các gai, dâng cong lên quanh từng gai."""
    kd = KDTree(len(feet))
    for i, q in enumerate(feet):
        kd.insert((q[0], q[1], 0), i)
    kd.balance()
    xs, ys = np.arange(x[0], x[1], step), np.arange(y[0], y[1], step)
    z = np.empty((len(ys), len(xs)))
    for j, b in enumerate(ys):
        for i, a in enumerate(xs):
            _c, n, d = kd.find((a, b, 0))
            z[j, i] = level + rise * math.exp(-max(0.0, d - rad[n]) / 0.055)
    z += 0.030 * (P.fbm(np.meshgrid(xs, ys)[0] * 0.9, np.meshgrid(xs, ys)[1] * 0.9, 8, 3) - 0.5)
    for _ in range(3):                                                             # sức căng bề mặt: không gờ, không răng cưa
        z[1:-1, 1:-1] = (z[1:-1, 1:-1] * 2 + z[:-2, 1:-1] + z[2:, 1:-1] + z[1:-1, :-2] + z[1:-1, 2:]) / 6
    ob = P.field("saliva", xs, ys, z, mat)
    X, Y = np.meshgrid(xs, ys)
    return W.calm_water(ob), X, Y


def _spit(S, clock):
    """Nước bọt trong veo, sánh: nhìn xuyên xuống, mặt bắt bóng đèn thành mảng ướt lượn chậm."""
    m, nt, out = W._new("saliva_live")
    vec, _g = W._pos(nt)
    w = W._clock(S, nt, clock)
    b = nt.nodes.new("ShaderNodeBump")
    b.inputs["Strength"].default_value, b.inputs["Distance"].default_value = 0.70, 0.05
    nt.links.new(BK.math_(nt, "ADD", W._noise4(nt, vec, w, 2.2, 2, 0.45), BK.math_(nt, "MULTIPLY", W._noise4(nt, vec, w, 6.5, 1, 0.4), 0.25)), b.inputs["Height"])
    tr, gl, fr, mx = (nt.nodes.new(q) for q in ("ShaderNodeBsdfTransparent", "ShaderNodeBsdfGlossy", "ShaderNodeFresnel", "ShaderNodeMixShader"))
    tr.inputs[0].default_value, gl.inputs["Color"].default_value, gl.inputs["Roughness"].default_value, fr.inputs[0].default_value = (0.90, 0.70, 0.66, 1), (1.0, 0.86, 0.80, 1), 0.24, 1.45
    for q in (gl, fr):
        nt.links.new(b.outputs[0], q.inputs["Normal"])
    nt.links.new(BK.math_(nt, "MINIMUM", BK.math_(nt, "MULTIPLY", fr.outputs[0], 0.70), 0.13), mx.inputs[0])   # nhìn sát mặt nước cũng không thành tấm gương trắng
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(gl.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs[0])
    m["own"] = True
    return m


def wet(S):
    """C06: ấm và ướt: bay thấp qua rừng gai, nước bọt sóng sánh."""
    f = lambda w, n=1: S.f("C06", w, n)  # noqa: E731
    if S.ghost:
        return
    BK.dark(S, BG, exposure=0.10)
    feet, rad, _g = forest(S, clear=(0.1, -0.9, 1.1))
    a = f(0)
    film(S, feet, rad, level=0.400, rise=0.045, mat=_spit(S, lambda g: (g - a) / 30 * 0.55))
    n = 40                                                                         # bọt nước bọt li ti nằm trên màng nước
    rnd = np.random.RandomState(7)
    at = np.stack([rnd.uniform(-1.6, 1.6, n), rnd.uniform(-0.8, 3.6, n), np.full(n, 0.420)], 1)
    size, small = rnd.uniform(0.010, 0.026, n), rnd.uniform(0.004, 0.011, 520)
    W.beads(S, "saliva_bubbles", lambda g: (at + np.array((0.02 * math.sin(g * 0.05), 0.03 * (g - a) / 30, 0)), size), W.bubble_mat("spit_bubbles"), sub=3)
    near = np.flatnonzero((np.abs(feet[:, 0]) < 1.8) & (feet[:, 1] < 3.4) & (rad < 0.2))   # giọt bám sườn chùm gai: ướt đọc từ hàng trăm chấm sáng nhỏ, không từ một tấm gương
    pick, a_ = rnd.choice(near, 520), rnd.uniform(0, math.tau, 520)
    lift = rnd.uniform(0.0, 1.0, 520)
    d = 0.088 - 0.030 * lift
    dew = np.stack([feet[pick, 0] + d * np.cos(a_), feet[pick, 1] + 0.03 + d * np.sin(a_), 0.395 + 0.095 * lift], 1)
    W.beads(S, "saliva_dew", lambda g: (dew, small), W.drop_mat("spit_dew"), sub=3)
    BK.lamp((-2.6, 2.6, 3.0), (0, 1.2, 0.2), 95, (1.0, 0.80, 0.62), 1.4)
    BK.lamp((2.4, 4.6, 1.5), (0, 1.5, 0.3), 70, (1.0, 0.46, 0.34), 1.2).visible_glossy = False   # đèn thấp: soi vào màng nước thành mảng trắng
    BK.lamp((0.8, -3.0, 2.6), (0, 0.6, 0.2), 30, (1.0, 0.90, 0.82), 1.6)
    BK.lamp((0.2, 5.4, 3.4), (0, 0.8, 0.3), 16, (1.0, 0.80, 0.70), 2.8)   # tấm sáng lớn phía sau: màng nước ánh lên mềm


# ================================================================ C09: nước bọt đóng băng
def _freeze_mat(S, front, water=(0.97, 0.96, 0.95)):
    """Nước → băng theo mặt trận: thuộc tính `far` = khoảng cách tới thép; front(khung) = băng đã đi tới đâu."""
    m, nt, out = W._new("freezing")
    at = nt.nodes.new("ShaderNodeAttribute")
    at.attribute_name = "far"
    v = R._coords(nt)
    fern = nt.nodes.new("ShaderNodeTexVoronoi")
    fern.feature, fern.inputs["Scale"].default_value = "DISTANCE_TO_EDGE", 5.5
    warp = R._noise(nt, v, 3.0, 5, 0.65)
    cm = nt.nodes.new("ShaderNodeVectorMath")
    cm.operation = "ADD"
    nt.links.new(v, cm.inputs[0])
    sc = nt.nodes.new("ShaderNodeCombineXYZ")
    for i in (0, 1):
        nt.links.new(BK.math_(nt, "MULTIPLY", warp, 0.55), sc.inputs[i])
    nt.links.new(sc.outputs[0], cm.inputs[1])
    nt.links.new(cm.outputs[0], fern.inputs["Vector"])
    fine = R._noise(nt, v, 34, 7, 0.72)
    gone = BK.math_(nt, "SUBTRACT", W._clock(S, nt, front), BK.math_(nt, "ADD", at.outputs["Fac"], BK.math_(nt, "MULTIPLY", BK.math_(nt, "SUBTRACT", fine, 0.5), 0.55)))
    k = BK.math_(nt, "MULTIPLY", gone, 5.0, clamp=True)
    edge = BK.math_(nt, "MULTIPLY", BK.math_(nt, "SUBTRACT", 0.055, fern.outputs["Distance"]), 16.0, clamp=True)
    gl, ice, wh, tl, a, b, c = (nt.nodes.new(q) for q in ("ShaderNodeBsdfGlass", "ShaderNodeBsdfGlass", "ShaderNodeBsdfDiffuse", "ShaderNodeBsdfTranslucent", "ShaderNodeMixShader", "ShaderNodeMixShader", "ShaderNodeMixShader"))
    gl.inputs["IOR"].default_value, gl.inputs["Color"].default_value = 1.333, (*water, 1)
    ice.inputs["IOR"].default_value, ice.inputs["Color"].default_value, ice.inputs["Roughness"].default_value = 1.31, (0.84, 0.94, 1.0, 1), 0.22
    wh.inputs[0].default_value = tl.inputs[0].default_value = (0.80, 0.90, 1.0, 1)
    a.inputs[0].default_value = 0.5
    nt.links.new(wh.outputs[0], a.inputs[1])
    nt.links.new(tl.outputs[0], a.inputs[2])
    milky = BK.math_(nt, "ADD", BK.math_(nt, "MULTIPLY", edge, 0.55), BK.math_(nt, "MULTIPLY", BK.math_(nt, "SUBTRACT", fine, 0.38), 2.1, clamp=True), clamp=True)
    nt.links.new(milky, b.inputs[0])
    nt.links.new(ice.outputs[0], b.inputs[1])
    nt.links.new(a.outputs[0], b.inputs[2])
    nt.links.new(k, c.inputs[0])
    nt.links.new(gl.outputs[0], c.inputs[1])
    nt.links.new(b.outputs[0], c.inputs[2])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Distance"].default_value = 0.05
    nt.links.new(BK.math_(nt, "ADD", fine, edge), bp.inputs["Height"])
    nt.links.new(BK.math_(nt, "MULTIPLY", k, 0.7), bp.inputs["Strength"])
    for q in (ice, wh):
        nt.links.new(bp.outputs[0], q.inputs["Normal"])
    nt.links.new(c.outputs[0], out.inputs[0])
    m["own"] = True
    return m


def _crystal(seed, mat):
    """Chùm tinh thể băng: lăng trụ sáu cạnh nhọn đầu mọc chụm từ một gốc."""
    r, k = R.rng(seed + 70), Kit()
    for i in range(9):
        a, tilt = r.uniform(0, math.tau), r.uniform(0.15, 1.15)
        ln, w = r.uniform(0.16, 0.40) * (1.2 - 0.5 * tilt), r.uniform(0.014, 0.030)
        d = Vector((math.sin(tilt) * math.cos(a), math.sin(tilt) * math.sin(a), math.cos(tilt)))
        k.lathe([(w * 0.9, -0.04), (w, ln * 0.62), (w * 0.55, ln * 0.86), (0, ln)], mat, n=6, mx=d.to_track_quat("Z", "Y").to_matrix().to_4x4(), smooth=False)
        del i
    return k.mesh(f"crystal{seed}")


def freeze(S):
    """C09: thanh thép áp ở phía sau; băng mọc từ mép thép lan tới, chui xuống giữa các gai."""
    f = lambda w, n=1: S.f("C09", w, n)  # noqa: E731
    if S.ghost:
        return
    a = f(0)
    BK.dark(S, (0.006, 0.010, 0.016), exposure=0.08)
    feet, rad, _g = forest(S, y=(-1.6, 4.6), seed=11, clear=(0.0, -1.1, 1.5))
    front = path([(a - 4, -0.30), (f("spit"), -0.05), (f("freezes"), 0.55), (f("down"), 1.9), (f("bumps"), 3.1), (f(1.0) + 3, 3.9)])
    edge_y = 2.15
    ob, X, Y = film(S, feet, rad, _freeze_mat(S, front), y=(-1.5, 4.7), level=0.335)
    far = np.maximum(0.0, edge_y - Y) + 0.55 * (P.fbm(X * 1.3, Y * 1.3, 5, 5) - 0.5) + 0.10 * np.abs(X)
    ob.data.attributes.new("far", "FLOAT", "POINT").data.foreach_set("value", far.astype(np.float32).ravel())
    ice = T.ice_mat(S, "crystal_ice", scale=7.0, dist=0.02, deep=0.25)
    kinds, rnd = [_crystal(i, ice) for i in range(6)], np.random.RandomState(3)
    n = 0
    while n < 260:                                                                 # tinh thể chỉ mọc trong khe, không xuyên gai nấm
        x, y = rnd.uniform(-1.9, 1.9), rnd.uniform(-1.2, edge_y + 0.1)
        if np.min(np.hypot(feet[:, 0] - x, feet[:, 1] - y) - rad) < 0.015:
            continue
        d = max(0.0, edge_y - y) + 0.10 * abs(x)
        o = Q.put(f"crystal_{n}", kinds[n % 6])
        o.visible_shadow = False
        size, turn, late = rnd.uniform(0.55, 1.15) * (1.15 - 0.10 * d), rnd.uniform(0, math.tau), rnd.uniform(-0.12, 0.25)
        S.move(o, lambda g, x=x, y=y, d=d, s=size, t=turn, e=late: Matrix.Translation((x, y, 0.300)) @ Matrix.Rotation(t, 4, "Z") @ Matrix.Scale(max(1e-4, s * T.st((front(g) - d - e) / 0.75)), 4), scale=True)
        n += 1
    steel = Q.grain("macro_steel", (0.34, 0.36, 0.385), (0.60, 0.625, 0.65), scale=5, axis=(0.25, 6, 6), bump=0.5, dist=0.02, rough=0.42, metal=0.80)
    xs, vs = np.linspace(-4.5, 4.5, 260), np.linspace(0, 1, 90)                    # mép ống thép: mặt trụ rất lớn, hơi rỗ
    ang = np.radians(-100 + 105 * vs)
    XX, AA = np.meshgrid(xs, ang, indexing="ij")
    pit = 0.030 * (P.fbm(XX * 4, AA * 9, 3, 5) - 0.5)
    k = Kit().grid(np.stack([XX, 4.15 - (2.0 + pit) * np.cos(AA), 2.42 + (2.0 + pit) * np.sin(AA)], -1)[:, ::-1], steel)
    k.ob("steel_edge")
    m = 24000                                                                       # sương mọc trên thép
    x, t = rnd.uniform(-3.4, 3.4, m), np.radians(rnd.uniform(-92, 0, m))
    out = np.stack([0 * x, -np.cos(t), np.sin(t)], 1)
    lump = np.clip(P.fbm(x * 2.2, t * 5, 9, 4) * 2.3 - 0.55, 0.1, 1.5)
    T.needles("steel_rime", np.array([0, 4.15, 2.42]) + out * 2.0 + np.stack([x, 0 * x, 0 * x], 1), out, 0.085 * lump * rnd.uniform(0.5, 1.2, m), T.rime_mat("macro_rime"), wide=0.17, seed=8)
    BK.lamp((-2.6, -0.6, 2.8), (0, 1.0, 0.2), 80, (0.70, 0.86, 1.0), 1.3).visible_glossy = True
    BK.lamp((2.9, 1.6, 1.4), (0, 1.0, 0.2), 55, (0.50, 0.74, 1.0), 1.0)
    BK.lamp((0.6, -3.4, 1.8), (0, 0.3, 0.2), 26, (1.0, 0.72, 0.60), 1.4)


# ================================================================ mặt cắt mô
def _bumps(x, y, seed=0, gap=0.64, tall=0.62):
    """Mặt lưỡi cắt ngang: gai tròn đầu đứng cách đều, hơi lệch nhau."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    out = np.zeros(np.broadcast(x, y).shape)
    i0 = np.round(x / gap)
    j0 = np.round(y / gap)
    for di in (-1, 0, 1):
        for dj in (-1, 0, 1):
            i, j = i0 + di, j0 + dj
            h1, h2 = np.sin(i * 12.9 + j * 78.2 + seed) * 0.5, np.sin(i * 39.3 + j * 11.1 + seed) * 0.5
            cx, cy = (i + 0.10 * h1) * gap, (j + 0.10 * h2 * (j != 0)) * gap
            d = np.hypot(x - cx, y - cy)
            out = np.maximum(out, tall * (0.86 + 0.24 * h2) * np.exp(-(d / 0.185) ** 3.2))
    return out + 0.05 * (P.fbm(x * 1.4 + 3, y * 1.4, 2, 3) - 0.5)


def _tissue_mat(S, name, chill=None):
    """Mô lưỡi cắt ngang: lớp biểu mô nhạt ở trên (`deep` nhỏ), dưới là mô đỏ có hạt; chill(khung) = độ sâu cái lạnh đã ngấm (nhạt màu, ngả xanh)."""
    m, nt, p = R._nodes(Q.tagged(name))
    v, at = R._coords(nt), nt.nodes.new("ShaderNodeAttribute")
    at.attribute_name = "deep"
    n1, n2 = R._noise(nt, v, 7, 6, 0.6), R._noise(nt, v, 30, 5, 0.65)
    d = BK.math_(nt, "ADD", at.outputs["Fac"], BK.math_(nt, "MULTIPLY", BK.math_(nt, "SUBTRACT", n1, 0.5), 0.10))
    base = R._ramp(nt, d, [(0.0, (0.80, 0.48, 0.42)), (0.10, (0.74, 0.36, 0.31)), (0.14, (0.50, 0.105, 0.095)), (0.45, (0.44, 0.070, 0.062)), (1.0, (0.28, 0.028, 0.026))])
    cel = nt.nodes.new("ShaderNodeTexVoronoi")
    cel.inputs["Scale"].default_value = 26
    nt.links.new(v, cel.inputs["Vector"])
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type, mx.blend_type = "RGBA", "MULTIPLY"
    nt.links.new(BK.math_(nt, "MULTIPLY", BK.math_(nt, "SUBTRACT", 0.30, cel.outputs["Distance"]), 1.4, clamp=True), mx.inputs[0])
    nt.links.new(base, mx.inputs[6])
    mx.inputs[7].default_value = (0.55, 0.30, 0.30, 1)
    last = mx.outputs[2]
    if chill:
        k = BK.math_(nt, "MULTIPLY", BK.math_(nt, "SUBTRACT", W._clock(S, nt, chill), d), 3.6, clamp=True)
        c = nt.nodes.new("ShaderNodeMix")
        c.data_type = "RGBA"
        nt.links.new(BK.math_(nt, "MULTIPLY", k, 0.80), c.inputs[0])
        nt.links.new(last, c.inputs[6])
        c.inputs[7].default_value = (0.56, 0.64, 0.76, 1)
        last = c.outputs[2]
    nt.links.new(last, p.inputs["Base Color"])
    p.inputs["Roughness"].default_value, p.inputs["Coat Weight"].default_value, p.inputs["Coat Roughness"].default_value = 0.58, 0.10, 0.35
    p.inputs["Specular IOR Level"].default_value = 0.25
    p.inputs["Subsurface Weight"].default_value, p.inputs["Subsurface Scale"].default_value, p.inputs["Subsurface Radius"].default_value = 0.5, 0.06, (1.0, 0.3, 0.2)
    R._bump(nt, p, BK.math_(nt, "ADD", n1, BK.math_(nt, "MULTIPLY", n2, 0.6)), 0.45, 0.03)
    m["own"] = True
    return m


def _slab(S, name, top, low, mat, *, x=(-2.5, 2.5), y=(0.0, 1.9), nx=230, ny=66, rows=46, bend=None, over=False):
    """Khối mô cắt phẳng ở y = 0: mặt cắt phía trước và mặt trên gồ ghề. top(x, y); bend(điểm, khung) làm biến dạng. over: khối nằm trên, mặt gồ ghề ở dưới."""
    xs, ys = np.linspace(*x, nx), y[0] + (y[1] - y[0]) * np.linspace(0, 1, ny) ** 1.2
    X, Y = np.meshgrid(xs, ys)
    surf = np.stack([X, Y, top(X, Y)], -1).reshape(-1, 3)
    edge, u = top(xs, 0 * xs), np.linspace(0, 1, rows)[:, None] ** 1.35
    cut = np.stack([np.broadcast_to(xs, (rows, nx)), np.zeros((rows, nx)), edge[None] + (low - edge)[None] * u], -1).reshape(-1, 3)
    deep = np.concatenate([np.zeros(len(surf)), np.abs(edge[None] - cut[:, 2].reshape(rows, nx)).ravel()])
    co = np.concatenate([surf, cut])
    fs = W.grid_faces(ny, nx)
    f = np.concatenate([fs[:, ::-1] if not over else fs, (W.grid_faces(rows, nx) if not over else W.grid_faces(rows, nx)[:, ::-1]) + ny * nx])
    if bend:
        ob = W.morph(S, name, lambda g: bend(co, g), f, mat, attrs={"deep": deep}, shadow=True)
    else:
        ob = P.put(name, P.quads(name, co, f, mat))
        ob.data.attributes.new("deep", "FLOAT", "POINT").data.foreach_set("value", deep.astype(np.float32))
    return ob


def _membrane(name):
    """Thành mao mạch một lớp tế bào: gần như trong, mép hồng bóng."""
    m, nt, out = W._new(name)
    tr, gl, df, a, b, lw = (nt.nodes.new(q) for q in ("ShaderNodeBsdfTransparent", "ShaderNodeBsdfGlossy", "ShaderNodeBsdfDiffuse", "ShaderNodeMixShader", "ShaderNodeMixShader", "ShaderNodeLayerWeight"))
    tr.inputs[0].default_value, gl.inputs["Color"].default_value, gl.inputs["Roughness"].default_value, df.inputs[0].default_value = (0.98, 0.84, 0.80, 1), (0.5, 0.42, 0.40, 1), 0.38, (0.72, 0.22, 0.18, 1)
    lw.inputs[0].default_value = 0.32
    a.inputs[0].default_value = 0.16
    nt.links.new(df.outputs[0], a.inputs[1])
    nt.links.new(gl.outputs[0], a.inputs[2])
    nt.links.new(BK.math_(nt, "MULTIPLY_ADD", BK.math_(nt, "POWER", lw.outputs["Facing"], 2.0), 0.85, 0.07, clamp=True), b.inputs[0])
    nt.links.new(tr.outputs[0], b.inputs[1])
    nt.links.new(a.outputs[0], b.inputs[2])
    nt.links.new(b.outputs[0], out.inputs[0])
    return m


def flow(S):
    """C08: máu ấm dồn lên các quai mao mạch dưới gai lưỡi; cái lạnh vẫn ngấm xuống nhanh hơn, mô nhạt dần."""
    f = lambda w, n=1: S.f("C08", w, n)  # noqa: E731
    if S.ghost:
        return
    a = f(0)
    BK.dark(S, (0.012, 0.006, 0.009), exposure=0.10)
    chill = path([(a - 4, 0.05), (f("cant"), 0.16), (f("back"), 0.62), (f(1.0) + 3, 1.10)])
    top = lambda x, y: 0.75 + _bumps(x, y, 3, gap=1.12, tall=0.80)  # noqa: E731
    _slab(S, "tissue", top, -2.6, _tissue_mat(S, "tissue_chill", chill))
    wall, red = _membrane("capillary"), BK.red_mat("rbc_tongue")
    speed = path([(a - 4, 0.0), (f(1.0) + 4, 5.4)])
    loops = []
    for i, cx in enumerate((-1.12, 0.0, 1.12)):                                    # quai mao mạch: lên sát ngọn gai rồi vòng xuống
        hi = float(top(np.array(cx), np.array(0.0))) - 0.26
        w = 0.125
        rnd = R.rng(i + 3)
        j = lambda s=0.05, r_=rnd: r_.uniform(-s, s)  # noqa: E731
        pts = [(cx - 0.42, -0.02, -1.55), (cx - w - 0.10 + j(), -0.03, -0.95), (cx - w + j(), -0.04, -0.25), (cx - w + j(0.03), -0.05, 0.45), (cx - w * 0.75, -0.05, hi - 0.10), (cx, -0.05, hi), (cx + w * 0.75, -0.05, hi - 0.10),
               (cx + w + j(0.03), -0.05, 0.45), (cx + w + j(), -0.04, -0.25), (cx + w + 0.10 + j(), -0.03, -0.95), (cx + 0.42, -0.02, -1.55)]
        loops.append(T._bend(pts, 150))
    for i, p in enumerate(loops):
        BK.wall(f"capillary{i}", p, 0.088, wall, ring=30, seed=i + 2)
        BK.blood(S, p, 0.080, lambda g, i=i: 0.9 * speed(g) + i, n=58, r=0.064, seed=5 + i, name=f"cap{i}", mat=red, fill=0.34, pale=0, tumble=0.5)
    feed = T._bend([(-3.0, -0.05, -1.72), (-1.2, -0.10, -1.66), (0.4, -0.10, -1.74), (3.0, -0.05, -1.66)], 120)   # tiểu động mạch nuôi ở dưới
    BK.wall("arteriole", feed, 0.265, wall, ring=44, seed=8)
    BK.blood(S, feed, 0.25, lambda g: 1.5 * speed(g), n=150, r=0.072, seed=9, name="feed", mat=red, fill=0.80, pale=1)
    roof = lambda x, y: 1.60 + 0.10 * (P.fbm(np.asarray(x) * 1.7 + 20, np.asarray(y) * 1.7 + 9, 6, 5) - 0.5)  # noqa: E731
    _slab(S, "cold_steel", roof, 4.2, Q.grain("steel_over", (0.20, 0.22, 0.25), (0.44, 0.47, 0.51), scale=3.2, axis=(0.5, 5, 7), bump=0.35, dist=0.02, rough=0.34, metal=0.9), over=True)
    m = 3600                                                                       # sương trên ngọn gai
    rnd = np.random.RandomState(5)
    x, y = rnd.uniform(-2.4, 2.4, m), rnd.uniform(0.0, 1.8, m)
    e = 0.01
    z = top(x, y)
    no = np.stack([-(top(x + e, y) - z) / e, -(top(x, y + e) - z) / e, np.ones(m)], 1)
    no /= np.linalg.norm(no, axis=1, keepdims=True)
    T.needles("cold_rime", np.stack([x, y, z], 1), no, rnd.uniform(0.03, 0.11, m), T.rime_mat("cold_rime_m"), wide=0.15, seed=4)
    BK.lamp((-1.6, -3.2, 2.6), (0, 0, 0.4), 72, (0.72, 0.86, 1.0), 1.2).visible_glossy = True
    BK.lamp((1.6, -3.0, -1.8), (0, 0, -0.6), 78, (1.0, 0.62, 0.44), 1.2)
    BK.lamp((0.0, 1.6, 3.4), (0, 0.4, 0.8), 40, (0.55, 0.76, 1.0), 1.2)


def grip(S):
    """C10: mặt cắt: thép ở trên, lưỡi ở dưới, băng cài răng lược vào cả hai; kéo thử thì mô giãn mà băng không nhả."""
    f = lambda w, n=1: S.f("C10", w, n)  # noqa: E731
    if S.ghost:
        return
    BK.dark(S, (0.008, 0.012, 0.018), exposure=0.08)
    a = f(0)
    tz = lambda x, y: -0.62 + _bumps(x, y, 0)  # noqa: E731
    sz = lambda x, y: 0.40 + 0.34 * np.abs(np.sin(np.asarray(x) * 4.1 + 2.2 * P.fbm(np.asarray(x) * 1.3 + 20, np.asarray(y) * 1.3 + 9, 6, 3))) ** 0.7 * (0.35 + P.fbm(np.asarray(x) * 1.7 + 30, np.asarray(y) * 1.7 + 4, 9, 3)) + 0.07 * (P.fbm(np.asarray(x) * 9 + 50, np.asarray(y) * 9 + 5, 4, 4) - 0.5)  # noqa: E731
    tug = path([(a - 4, 0.0), (f("holding"), 0.0), (f("you") + 3, 0.30), (f("metal"), 0.08), (f("together") + 4, 0.38), (f(1.0) + 4, 0.30)])

    def bend(co, g):                                                               # chỉ phần mô dưới chân gai bị kéo xuống, trên mặt băng giữ chặt
        d = np.clip((-0.42 - co[:, 2]) / 1.5, 0, 1)
        k = tug(g) * d * d * (3 - 2 * d)
        out = co.copy()
        out[:, 2] -= k
        out[:, 0] *= 1 - 0.10 * tug(g) * np.sin(np.pi * np.clip(d * 1.1, 0, 1))
        return out
    _slab(S, "tongue_cut", tz, -2.9, _tissue_mat(S, "tongue_cut_m"), bend=bend)
    steel = Q.grain("steel_cut", (0.17, 0.185, 0.20), (0.40, 0.42, 0.44), scale=3.2, axis=(0.5, 5, 7), bump=0.35, dist=0.02, rough=0.30, metal=0.92)
    _slab(S, "steel_block", sz, 2.9, steel, over=True)
    nx, rows = 230, 26
    xs, u = np.linspace(-2.5, 2.5, nx), np.linspace(0, 1, rows)[:, None]
    lo, hi = tz(xs, 0 * xs) + 0.002, sz(xs, 0 * xs) - 0.002
    face = np.stack([np.broadcast_to(xs, (rows, nx)), -0.012 + 0.020 * (P.fbm(np.broadcast_to(xs, (rows, nx)) * 5, (lo + (hi - lo) * u) * 5, 4, 4) - 0.5), lo[None] + (hi - lo)[None] * u], -1)
    ice = _cut_ice(S)
    P.put("ice_cut", P.quads("ice_cut", face.reshape(-1, 3), W.grid_faces(rows, nx), ice)).visible_shadow = False
    rnd, n = np.random.RandomState(12), 150                                        # bọt khí bị nhốt trong băng
    bx, bu = rnd.uniform(-2.3, 2.3, n), rnd.uniform(0.12, 0.88, n)
    bz = np.interp(bx, xs, lo) + (np.interp(bx, xs, hi) - np.interp(bx, xs, lo)) * bu
    at, size = np.stack([bx, rnd.uniform(-0.028, -0.018, n), bz], 1), rnd.uniform(0.008, 0.028, n)
    W.beads(S, "ice_bubbles", lambda _g: (at, size), W.bubble_mat("trapped_air"), sub=3)
    vessel = BK.red_mat("cut_vessel", (0.30, 0.012, 0.012), (0.62, 0.05, 0.035))
    v = Kit()
    D = -0.004                                                                     # nằm nông đều dưới mặt cắt: không chỗ nào chìm hẳn vào mô
    for i in range(9):                                                             # mỗi gai một quai liền: tiểu động mạch lên, vòng ở ngọn, tiểu tĩnh mạch xuống
        x0 = (i - 4) * 0.64
        w = lambda k=0.05: rnd.uniform(-k, k)  # noqa: E731
        up = [(x0 - 0.19 + w(0.03), D, -2.85), (x0 - 0.13 + w(), D, -2.15), (x0 - 0.12 + w(0.03), D, -1.55), (x0 - 0.085, D, -1.05), (x0 - 0.045, D, -0.55), (x0 - 0.035, D, -0.27)]
        down = [(x0, D, -0.20), (x0 + 0.035, D, -0.27), (x0 + 0.045, D, -0.55), (x0 + 0.095, D, -1.05), (x0 + 0.13 + w(0.03), D, -1.55), (x0 + 0.15 + w(), D, -2.15), (x0 + 0.21 + w(0.03), D, -2.85)]
        way = T._bend([*up, *down], 150)
        z_ = np.array([q[2] for q in way])
        v.tube(way, 0.0135, vessel, n=10, radii=1.0 + 0.9 * np.clip((-1.0 - z_) / 1.5, 0, 1))
    vo = v.ob("cut_vessels")
    co = np.array([q.co for q in vo.data.vertices])
    vo.shape_key_add(name="base")
    key = vo.shape_key_add(name="tug")
    key.slider_max = 1.0
    full = co.copy()
    d = np.clip((-0.42 - co[:, 2]) / 1.5, 0, 1)
    full[:, 2] -= d * d * (3 - 2 * d)
    full[:, 0] *= 1 - 0.10 * np.sin(np.pi * np.clip(d * 1.1, 0, 1))                # thóp ngang cùng mô, không thì mạch trượt khỏi mặt cắt
    key.data.foreach_set("co", full.astype(np.float32).ravel())
    S.value(key, "value", tug)
    BK.lamp((-1.8, -3.4, 2.0), (0, 0, 0.2), 74, (0.78, 0.89, 1.0), 1.2).visible_glossy = True
    BK.lamp((2.0, -2.8, -1.2), (0, 0, -0.4), 52, (1.0, 0.70, 0.56), 1.2)
    BK.lamp((0.2, 2.2, 0.0), (0, 0, 0.0), 30, (0.60, 0.82, 1.0), 0.9)


def _cut_ice(S):
    """Băng ở mặt cắt: xanh trong, cột tinh thể đứng dọc, vết nứt trắng."""
    m, nt, p = R._nodes(Q.tagged("cut_ice"))
    v = R._coords(nt, (2.6, 1, 0.75))
    n1, n2 = R._noise(nt, v, 5, 6, 0.65), R._noise(nt, R._coords(nt), 22, 6, 0.7)
    cr = nt.nodes.new("ShaderNodeTexVoronoi")
    cr.feature, cr.inputs["Scale"].default_value = "DISTANCE_TO_EDGE", 2.6
    nt.links.new(v, cr.inputs["Vector"])
    crack = BK.math_(nt, "MULTIPLY", BK.math_(nt, "SUBTRACT", 0.020, cr.outputs["Distance"]), 42.0, clamp=True)
    base = R._ramp(nt, n1, [(0.30, (0.26, 0.47, 0.62)), (0.52, (0.48, 0.70, 0.82)), (0.72, (0.82, 0.91, 0.96))])
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    nt.links.new(crack, mx.inputs[0])
    nt.links.new(base, mx.inputs[6])
    mx.inputs[7].default_value = (0.92, 0.96, 1.0, 1)
    nt.links.new(mx.outputs[2], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value, p.inputs["Coat Weight"].default_value, p.inputs["IOR"].default_value = 0.34, 0.25, 1.31
    p.inputs["Subsurface Weight"].default_value, p.inputs["Subsurface Scale"].default_value, p.inputs["Subsurface Radius"].default_value = 0.7, 0.18, (0.5, 0.8, 1.0)
    p.inputs["Emission Color"].default_value, p.inputs["Emission Strength"].default_value = (0.35, 0.62, 0.85, 1), 0.05
    R._bump(nt, p, BK.math_(nt, "ADD", n2, crack), 0.5, 0.025)
    del S
    return m


STAGES = {"wet": wet, "flow": flow, "freeze": freeze, "grip": grip}
