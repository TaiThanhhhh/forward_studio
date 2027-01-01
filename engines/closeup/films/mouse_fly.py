"""Con ruồi của phim `mouse`: dính trong cốc nước, màng nước leo quanh chân, lùi khỏi giọt sương. C16–C18 (nửa sau).

1 đơn vị = 1 mm (S.unit = 40). Ruồi nhà dài ~7 mm, mặt hướng −y, chân ở z = 0."""
import math

import belly_water as W
import clips_pov as V
import hair_shoes as H
import mosquito_kit as MK
import mouse_kit as M
import numpy as np
import places_kit as P
import props as Q
import rig as R
from mathutils import Matrix, Vector
from props import Kit, col, grain

HIPS = {0: (0.62, -1.75, 1.75), 1: (0.78, -0.95, 1.65), 2: (0.70, -0.10, 1.70)}
FEET = {0: (2.35, -4.35, 0.0), 1: (3.55, -0.85, 0.0), 2: (2.95, 3.35, 0.0)}


def _hide(name, base, dark, shine=0.35, blotch=3.2):
    """Vỏ kitin xám phủ phấn, sọc theo thuộc tính `stripe`."""
    m, nt, p = R._nodes(Q.tagged(name))
    at, mx = nt.nodes.new("ShaderNodeAttribute"), nt.nodes.new("ShaderNodeMix")
    at.attribute_name, mx.data_type = "stripe", "RGBA"
    n = R._noise(nt, R._coords(nt), blotch, 6, 0.6)
    nt.links.new(R._ramp(nt, n, [(0.32, tuple(c * 0.62 for c in base)), (0.70, tuple(min(1, c * 1.25) for c in base))]), mx.inputs[6])
    mx.inputs[7].default_value = (*dark, 1)
    nt.links.new(at.outputs["Fac"], mx.inputs[0])
    nt.links.new(mx.outputs[2], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value, p.inputs["Coat Weight"].default_value, p.inputs["Coat Roughness"].default_value = 0.52, shine, 0.22
    R._bump(nt, p, R._noise(nt, R._coords(nt), 26, 4, 0.6), 0.25, 0.02)
    return m


def _egg(name, at, r, m, stripe=None, seg=(64, 96), pinch=0.0):
    """Khối trứng thuôn theo y."""
    u, a = np.linspace(0.0, math.pi, seg[0]), np.linspace(0, math.tau, seg[1], endpoint=False)
    y = -np.cos(u)
    w = np.sin(u) ** 0.86 * (1 - pinch * y)
    co = np.stack([np.outer(w, np.cos(a)) * r[0], np.outer(y, np.ones(len(a))) * r[1], np.outer(w, np.sin(a)) * r[2]], -1).reshape(-1, 3) + np.array(at)
    ob = P.put(name, P.quads(name, co, W.grid_faces(*seg, True), m))
    k = np.zeros(len(co)) if stripe is None else stripe((co - np.array(at)) / np.array(r))
    ob.data.attributes.new("stripe", "FLOAT", "POINT").data.foreach_set("value", np.asarray(k, np.float32))
    return ob


def _eyes():
    """Mắt kép nâu đỏ: hàng nghìn mắt con."""
    m, nt, p = R._nodes(Q.tagged("compound_eye"))
    vo = nt.nodes.new("ShaderNodeTexVoronoi")
    vo.inputs["Scale"].default_value = 17.0
    nt.links.new(R._coords(nt), vo.inputs["Vector"])
    nt.links.new(R._ramp(nt, vo.outputs["Distance"], [(0.0, (0.30, 0.050, 0.022)), (0.55, (0.165, 0.022, 0.012)), (0.9, (0.040, 0.006, 0.004))]), p.inputs["Base Color"])
    p.inputs["Roughness"].default_value, p.inputs["Coat Weight"].default_value, p.inputs["Coat Roughness"].default_value = 0.30, 0.9, 0.10
    nv = nt.nodes.new("ShaderNodeMath")
    nv.operation, nv.inputs[0].default_value = "SUBTRACT", 1.0
    nt.links.new(vo.outputs["Distance"], nv.inputs[1])
    R._bump(nt, p, nv.outputs[0], 0.5, 0.03)
    return m


def _membrane():
    """Màng cánh trong, óng nhẹ."""
    m, nt, p = R._nodes(Q.tagged("fly_wing"))
    lw, out = nt.nodes.new("ShaderNodeLayerWeight"), next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    tr, gl, mx = nt.nodes.new("ShaderNodeBsdfTransparent"), nt.nodes.new("ShaderNodeBsdfGlossy"), nt.nodes.new("ShaderNodeMixShader")
    tr.inputs[0].default_value, gl.inputs["Roughness"].default_value, lw.inputs[0].default_value = (0.80, 0.77, 0.70, 1), 0.16, 0.40
    n = R._noise(nt, R._coords(nt), 0.9, 2, 0.5)
    nt.links.new(R._ramp(nt, n, [(0.30, (0.95, 0.75, 0.62)), (0.50, (0.66, 0.92, 0.80)), (0.70, (0.72, 0.74, 1.0))]), gl.inputs["Color"])
    k = nt.nodes.new("ShaderNodeMath")
    k.operation, k.inputs[1].default_value, k.inputs[2].default_value = "MULTIPLY_ADD", 0.55, 0.10
    nt.links.new(lw.outputs["Facing"], k.inputs[0])
    for a, b in ((k.outputs[0], mx.inputs[0]), (tr.outputs[0], mx.inputs[1]), (gl.outputs[0], mx.inputs[2]), (mx.outputs[0], out.inputs[0])):
        nt.links.new(a, b)
    del p
    return m


def _wing(s, parent):
    """Cánh ruồi: mép trước thẳng dày, mép sau bầu, gân thật; gốc ở khớp, dài 6 mm theo +y."""
    film, vein = _membrane(), R.solid(Q.tagged("wing_vein"), (0.085, 0.055, 0.035), rough=0.5)
    t = np.linspace(0, 1, 60)
    front = 0.16 + 0.95 * np.sin(math.pi * np.clip(t * 0.93 + 0.03, 0, 1)) ** 0.62 * (0.55 + 0.45 * t)
    back = -(0.10 + 1.35 * np.sin(math.pi * np.clip(t * 0.96 + 0.02, 0, 1)) ** 0.75 * (1 - 0.32 * t))
    v = np.linspace(0, 1, 15)
    X = s * (back[:, None] * (1 - v) + front[:, None] * v)
    Y = 6.1 * t[:, None] * np.ones(15)
    Zz = 0.10 * np.sin(5 * t)[:, None] * (v - 0.5) + 0.05 * np.sin(X * 3)
    ob = P.put(f"wing{s}", P.quads(f"wing{s}", np.stack([X, Y, Zz], -1).reshape(-1, 3), W.grid_faces(60, 15), film), parent)
    k = Kit()

    def on(u, w):
        i, j = u * 59, w * 14
        i0, j0 = int(min(58, i)), int(min(13, j))
        a, b = i - i0, j - j0
        g = lambda q: (q[i0, j0] * (1 - a) * (1 - b) + q[i0 + 1, j0] * a * (1 - b) + q[i0, j0 + 1] * (1 - a) * b + q[i0 + 1, j0 + 1] * a * b)  # noqa: E731
        return (g(X), g(Y), g(Zz) + 0.004)
    lines = [([(0.0, 0.95), (0.3, 1.0), (0.7, 1.0), (0.97, 0.75)], 0.045), ([(0.0, 0.80), (0.35, 0.86), (0.75, 0.90), (0.95, 0.80)], 0.030), ([(0.0, 0.70), (0.35, 0.68), (0.70, 0.72), (0.98, 0.62)], 0.028), ([(0.0, 0.60), (0.35, 0.47), (0.62, 0.42), (0.80, 0.62), (0.93, 0.68)], 0.026),
             ([(0.0, 0.50), (0.30, 0.28), (0.55, 0.16), (0.70, 0.02)], 0.022), ([(0.0, 0.42), (0.20, 0.16), (0.36, 0.02)], 0.020), ([(0.42, 0.67), (0.43, 0.46)], 0.018), ([(0.62, 0.71), (0.60, 0.43)], 0.018), ([(0.55, 0.16), (0.61, 0.43)], 0.018)]
    for pts, r in lines:
        q = np.array(pts)
        s_ = np.linspace(0, len(q) - 1, 24)
        k.tube([on(np.interp(a, range(len(q)), q[:, 0]), np.interp(a, range(len(q)), q[:, 1])) for a in s_], r, vein, n=7)
    k.ob(f"veins{s}", parent)
    return ob


def fly(S, root, *, wing, legs=None, hair=1.0, name="fly"):
    """Ruồi nhà. root(khung) → Matrix; wing(khung, s) → Matrix của cánh bên s trong hệ thân (gốc ở khớp cánh); legs(khung, s, i) → Vector dời bàn chân (hệ thân)."""
    MK.lerp  # noqa: B018
    dark = R.solid(Q.tagged("fly_leg"), (0.030, 0.024, 0.021), rough=0.38, coat=0.5, noise=0.5, scale=9)
    hull = MK.empty(name)
    S.move(hull, root)
    skin = _hide("fly_skin", (0.150, 0.145, 0.130), (0.022, 0.020, 0.019))
    belly = _hide("fly_belly", (0.235, 0.190, 0.115), (0.032, 0.026, 0.021), 0.45, 2.0)
    band = lambda q: np.clip(np.cos(q[:, 0] * 13.5) * 5.0, 0, 1) * M.s1(q[:, 2], 0.10, 0.45) * M.s1(-q[:, 1], -0.92, -0.70)  # noqa: E731  bốn sọc dọc lưng ngực
    check = lambda q: np.clip(M.s1(np.abs(np.sin(q[:, 1] * 5.6 + 0.5)), 0.72, 0.95) + 0.8 * (1 - M.s1(np.abs(q[:, 0]), 0.05, 0.16)) * (q[:, 2] > 0) + 0.45 * np.clip(np.sin(q[:, 0] * 8) * np.sin(q[:, 1] * 11), 0, 1), 0, 1)  # noqa: E731
    th = _egg("thorax", (0, -0.95, 2.35), (1.18, 1.62, 1.16), skin, band, pinch=0.06)
    sc = _egg("scutellum", (0, 0.62, 2.95), (0.62, 0.46, 0.34), skin)
    ab = _egg("abdomen", (0, 1.95, 1.98), (1.26, 2.05, 1.02), belly, check, pinch=0.16)
    hd = _egg("head", (0, -3.02, 2.20), (1.02, 0.62, 0.90), skin)
    eye = _eyes()
    parts = [th, sc, ab, hd]
    for s in (-1, 1):
        e = _egg(f"eye{s}", (0, 0, 0), (0.60, 0.72, 0.92), eye)
        e.matrix_world = Matrix.Translation((s * 0.70, -3.10, 2.34)) @ Matrix.Rotation(s * 0.42, 4, "Z") @ Matrix.Rotation(-s * 0.16, 4, "Y")
        parts.append(e)
        parts.append(V.limb(f"ant{s}", [(s * 0.13, -3.60, 2.42), (s * 0.17, -3.80, 2.25), (s * 0.18, -3.83, 1.98)], [0.075, 0.095, 0.070], dark, seg=14))
        parts.append(H.strands(np.array([[(s * 0.18, -3.82, 2.20), (s * 0.30, -4.02, 2.30), (s * 0.46, -4.20, 2.42)]]), 0.016, dark, name=Q.tagged(f"arista{s}")))
    parts.append(V.limb("proboscis", [(0, -3.25, 1.50), (0, -3.42, 1.05), (0, -3.36, 0.62)], [0.24, 0.17, 0.27], dark, seg=22))
    if hair:                                                                       # lông cứng đen và lông tơ xám
        parts.append(V.fur(th, int(260 * hair), 0.62, 0.017, dark, along=(0, 1, 0.35), lift=0.52, droop=0.0, steps=5, want=lambda p, n: n[:, 2] > 0.1))
        parts.append(V.fur(th, int(3600 * hair), 0.17, 0.0065, dark, along=(0, 1, 0.1), lift=0.45, droop=0.0, steps=4))
        parts.append(V.fur(ab, int(2600 * hair), 0.26, 0.0075, dark, along=(0, 1, 0), lift=0.30, droop=0.0, steps=4))
        parts.append(V.fur(ab, int(90 * hair), 0.60, 0.015, dark, along=(0, 1, 0.1), lift=0.35, droop=0.0, steps=5, want=lambda p, n: p[:, 1] > 2.6))
        parts.append(V.fur(sc, 26, 0.80, 0.018, dark, along=(0, 1, 0.2), lift=0.35, droop=0.0, steps=5, want=lambda p, n: n[:, 2] > 0.0))
        parts.append(V.fur(hd, int(420 * hair), 0.24, 0.0085, dark, along=(0, -0.2, 1), lift=0.7, droop=0.0, steps=4))
    for ob in parts:
        ob.parent = hull
    for s in (-1, 1):
        hinge = MK.empty(f"hinge{s}", hull)
        _wing(s, hinge)
        S.move(hinge, lambda g, s=s: Matrix.Translation((0.88 * s, -0.55, 2.92)) @ wing(g, s))
        for i in range(3):
            leg(S, f"{name}_l{s}{i}", hull, s, i, dark, legs)
    return hull


def leg(S, name, hull, s, i, dark, legs=None, hair=170):
    """Một chân sáu khớp giải bằng hai đoạn: đùi, ống, bàn; bàn chân đứng đúng chỗ."""
    hip, foot = Vector(HIPS[i]), Vector(FEET[i])
    hip, foot = Vector((hip.x * s, hip.y, hip.z)), Vector((foot.x * s, foot.y, foot.z))
    toe = Vector((s * 0.62, (-0.75, -0.10, 0.80)[i], 0)).normalized() * 1.05          # bàn chân nằm sát đất
    ank = foot - toe + Vector((0, 0, 0.30))
    a, b = 1.95, (ank - hip).length * 0.62 + 0.45
    segs = []
    for q, (ln, r0, r1, h) in enumerate(((a, 0.21, 0.150, 1.0), (b, 0.135, 0.085, 0.9), (1.10, 0.075, 0.045, 0.8))):
        e = MK.empty(f"{name}_{q}", hull)
        ob = V.limb(f"{name}s{q}", [(0, 0, 0), (0, 0, ln * 0.5), (0, 0, ln)], [r0, (r0 + r1) / 2 * 1.06, r1], dark, seg=16)
        f = V.fur(ob, int(hair * h), 0.26, 0.010, dark, along=(0, 0, 1), lift=0.45, droop=0.0, seed=7 + q + i, steps=4)
        tip = R.ball((0, 0, ln), r1 * 1.12, dark, 16)
        for x in (ob, f, tip):
            x.parent = e
        if q == 2:
            c = Kit()
            for w in (-1, 1):
                c.tube([(w * 0.02, 0, ln), (w * 0.10, 0.03, ln + 0.10), (w * 0.12, 0.10, ln + 0.17)], 0.018, dark, n=6, radii=[1, 0.8, 0.3], res=3).ball((w * 0.05, 0.05, ln + 0.05), 0.050, dark, 10, (1, 0.5, 1.2))
            c.ob(f"{name}_claw", e)
        segs.append(e)
    del foot

    def solve(g):
        d = Vector(legs(g, s, i)) if legs else Vector()
        k = ank + d
        v = k - hip
        n = min(v.length, a + b - 0.02)
        u = v.normalized()
        c = (a * a + n * n - b * b) / (2 * a * n)
        up = (Vector((s * 0.55, 0, 1.0)) - u * Vector((s * 0.55, 0, 1.0)).dot(u)).normalized()
        kn = hip + u * a * c + up * a * math.sqrt(max(0.0, 1 - c * c))
        k = hip + u * n
        return (hip, kn), (kn, k), (k, k + toe - Vector((0, 0, 0.27)))
    for q, e in enumerate(segs):
        def at(g, q=q):
            p0, p1 = solve(g)[q]
            return Matrix.Translation(p0) @ (p1 - p0).to_track_quat("Z", "Y").to_matrix().to_4x4()
        S.move(e, at)


def folded(s, g=0.0):
    """Cánh xếp lên lưng lúc đậu."""
    del g
    return Matrix.Rotation(-s * 0.30, 4, "Z") @ Matrix.Rotation(-0.10, 4, "X") @ Matrix.Rotation(s * 0.14, 4, "Y")


DAY = [(0.0, (0.52, 0.40, 0.29)), (0.10, (0.80, 0.68, 0.52)), (0.30, (0.92, 0.90, 0.84)), (1.0, (0.62, 0.76, 0.92))]


# ================================================================ C16: màng nước trùm lên cánh
GLASS = 33.0


def _sill(S, exposure=1.0, far=420.0):
    """Hậu cảnh bếp buổi sáng: cửa sổ bốn ô sáng (soi xuống mặt nước thành dải), tường ấm, chanh, táo, chậu cây nhoè."""
    MK.scene(S, DAY, 0.55, exposure, unit=40.0, near=0.05, far=9000.0)
    wall, pane, frame = P.plaster("kitchen_wall", (0.33, 0.235, 0.150)), col("window_glow", (1.0, 0.90, 0.74), glow=3.4), col("window_frame", (0.42, 0.36, 0.28), rough=0.5)
    k = Kit().box((9000, 20, 5000), (0, far + 30, 400), wall).box((20, 5000, 5000), (-1500, -1500, 400), wall).box((20, 5000, 5000), (1700, -1500, 400), wall)
    for x in (-150, 40):
        for z in (75, 290):
            k.box((165, 4, 190), (x, far + 18, z), pane)
    for x in (-242, -55, 132):
        k.box((22, 16, 440), (x, far + 12, 180), frame, 2)
    for z in (-32, 182, 396):
        k.box((396, 16, 22), (-55, far + 12, z), frame, 2)
    k.ob("kitchen_window")
    V.sun((-0.50, 0.72, 0.50), 4.6, (1.0, 0.84, 0.62), 1.2)


def _basin(r_of, near=16.0, rings=150, spokes=300):
    """Lưới tròn dày quanh gốc, thưa dần tới mép r_of(góc): (bán kính, góc) → X, Y tương đối và mặt."""
    th = np.linspace(0, math.tau, spokes, endpoint=False)
    edge = r_of(th)
    u = np.concatenate([np.linspace(0, 0.62, rings - 40, endpoint=False), np.linspace(0.62, 1, 40)])
    rr = np.minimum(near, edge)[None, :] * np.minimum(u / 0.62, 1)[:, None] + np.maximum(0, edge - near)[None, :] * np.clip((u - 0.62) / 0.38, 0, 1)[:, None]
    f = W.grid_faces(rings, spokes, True)
    X, Y = rr * np.cos(th), rr * np.sin(th)
    co = np.stack([X, Y], -1).reshape(-1, 2)
    a, b, c = (co[f[spokes * 5 + 3, q]] for q in (0, 1, 2))
    if (b - a)[0] * (c - a)[1] - (b - a)[1] * (c - a)[0] < 0:                      # mặt phải ngửa lên, không thì nước khúc xạ ngược
        f = f[:, ::-1]
    return X, Y, f


def glass(S):
    """Ruồi mắc trên mặt nước trong cốc: thân ướt sũng, một cánh dính bẹp xuống nước, cánh kia đập không nổi."""
    f = lambda w, n=1: S.f("C16", w, n)  # noqa: E731
    at, yaw, low = Vector((9.0, -13.0, 0.0)), 0.55, -1.78
    try_ = [(f("a"), 1.0, 12), (f("fly"), 1.0, 12), (f("lift"), 1.25, 16), (f("times"), 0.8, 12)]         # những đợt gắng bay
    push = lambda g: max([k * math.sin(math.pi * min(1.0, max(0.0, (g - a) / d))) for a, k, d in try_])  # noqa: E731

    def root(g):
        p = push(g)
        return Matrix.Translation(at + Vector((0, 0, low + 0.34 * p + 0.04 * math.sin(g * 0.31)))) @ Matrix.Rotation(yaw + 0.05 * math.sin(g * 0.19) + 0.03 * p * math.sin(g * 1.9), 4, "Z") @ Matrix.Rotation(-0.07 + 0.09 * p, 4, "Y") @ Matrix.Rotation(-0.10 * p + 0.02 * math.sin(g * 0.4), 4, "X")

    def wing(g, s):
        if s > 0:                                                                  # cánh dính: gần nằm ngang trên mặt nước, chỉ nhấc được gốc
            return Matrix.Rotation(-1.02, 4, "Z") @ Matrix.Rotation(0.10, 4, "Y") @ Matrix.Rotation(-0.165 - 0.045 * push(g), 4, "X")
        p = push(g)
        beat = math.sin(g * 2.399 * 2 + 0.4)
        a = 0.85 * min(1.0, p * 1.3)
        return Matrix.Rotation(0.62 + 0.5 * min(1.0, p * 2), 4, "Z") @ Matrix.Rotation(0.12 + 0.55 * a * (beat + 0.75), 4, "X") @ Matrix.Rotation(-0.10, 4, "Y")
    legs = lambda g, s, i: Vector((s * 0.35 * math.sin(g * 0.62 + i * 2 + s), 0.55 * math.sin(g * 0.75 + i * 2.1 + s * 1.3), 1.55 + 0.35 * math.sin(g * 0.8 + i * 1.7)))  # noqa: E731
    S.track("fly", lambda _g: at + Vector((0, 0, 0.6)))
    S.track("wing", lambda g: root(g) @ Matrix.Translation((0.88, -0.55, 2.92)) @ wing(g, 1) @ Vector((0, 3.4, 0)))
    if S.ghost:
        return
    _sill(S)
    wood = grain("counter", (0.105, 0.052, 0.024), (0.30, 0.175, 0.090), scale=0.045, axis=(0.8, 9, 9), bump=0.2, dist=0.5, rough=0.42, coat=0.35)
    Kit().box((3400, 900, 30), (0, 20, -115), wood).ob("counter")
    for n, size, spot, ya in (("lemon", 74, (-84, 135, -100), 0.4), ("lemon", 70, (0, 190, -100), 2.0), ("food_apple_01", 82, (95, 120, -100), 1.0), ("potted_plant_04", 330, (-190, 330, -100), 0.8), ("food_apple_01", 78, (-130, 40, -100), 2.2)):
        P.imported(n, size, spot, ya)
    gl = Q.clear_glass("tumbler", (0.95, 0.98, 0.98))
    k = Kit().lathe([(GLASS - 3.5, -98), (GLASS + 0.8, 3.6), (GLASS + 0.9, 4.5), (GLASS + 0.2, 5.0), (GLASS - 0.7, 4.5), (GLASS - 0.8, 3.6), (GLASS - 4.8, -92), (0, -92)], gl, n=128)
    k.lathe([(0, -100), (GLASS - 3.8, -100), (GLASS - 3.5, -98)], gl, n=96)
    k.ob("tumbler")
    fly(S, root, wing=wing, legs=legs)
    c, sn = math.cos(yaw), math.sin(yaw)
    waves = [(a + 2 + 3.4 * j, k * (1 - 0.18 * j)) for a, k, d in try_ for j in range(int(d / 3.4))]

    def level(x, y, g):
        dx, dy = x - at.x, y - at.y
        u, v = dx * c + dy * sn, -dx * sn + dy * c                                  # hệ của ruồi
        out = 1.35 * np.exp(-(GLASS - 1.2 - np.hypot(x, y)) / 1.9)                   # nước leo lên thành cốc
        body = np.sqrt((u / 1.30) ** 2 + ((v - 0.4) / 3.9) ** 2)
        out = out + 0.60 * np.exp(-np.maximum(0, body - 0.92) * 1.5) * (1 + 0.35 * push(g))   # nước bám quanh thân
        r = np.sqrt((u / 1.3) ** 2 + ((v - 0.3) / 2.6) ** 2) * 2.0
        for t0, k in waves:
            t = (g - t0) / 30
            if t > 0:
                out = out + 0.075 * k * np.sin((r - 34 * t) * 2.6) * np.exp(-((r - 34 * t) / 2.6) ** 2) * math.exp(-t * 2.1)
        return out
    R0 = GLASS - 0.95
    X, Y, fw = _basin(lambda th: -(at.x * np.cos(th) + at.y * np.sin(th)) + np.sqrt(np.maximum(0, R0 ** 2 - (at.x * np.sin(th) - at.y * np.cos(th)) ** 2)))
    X, Y = X + at.x, Y + at.y
    W.calm_water(W.morph(S, "water_top", lambda g: np.stack([X, Y, level(X, Y, g)], -1).reshape(-1, 3), fw, W.surface(S, "glass_water", (0.86, 0.96, 0.96), ripple=0.0)))
    n, m = 60, 34                                                                  # màng nước mỏng trùm lên cánh dính, mép hoà vào mặt nước
    t, w = np.linspace(0.26, 1.06, n), np.linspace(-1.22, 1.22, m)
    T_, W_ = np.meshgrid(t, w, indexing="ij")
    lobe = 1.45 * np.sin(math.pi * np.clip(T_ * 0.92 + 0.05, 0, 1)) ** 0.6 + 0.12

    def sheet(g):
        mx = root(g) @ Matrix.Translation((0.88, -0.55, 2.92)) @ wing(g, 1)
        q = np.stack([lobe * W_ - 0.15, 6.1 * T_, 0.09 + 0.0 * T_], -1).reshape(-1, 3)
        a = np.array(mx)
        p = q @ a[:3, :3].T + a[:3, 3]
        lv = level(p[:, 0], p[:, 1], g)
        rim = np.sqrt(np.clip((np.abs(W_) / 1.22) ** 4 + (np.abs((T_ - 0.66) / 0.40)) ** 4, 0, 1)).ravel()
        k = M.s1(rim, 0.25, 1.0)
        top = np.maximum(p[:, 2], lv + 0.10)
        p[:, 2] = top * (1 - k) + (lv + 0.006) * k
        return p
    fc = W.grid_faces(n, m)
    W.calm_water(W.morph(S, "wing_film", sheet, fc, W.surface(S, "film_water", (0.97, 0.99, 0.99), ripple=0.0)))
    P.soft((-24, -52, 34), at, 3600, (1.0, 0.92, 0.80), 18).visible_glossy = True
    P.soft((40, -10, 34), at, 1700, (0.74, 0.88, 1.0), 14)


# ================================================================ C17: nước leo quanh chân ruồi
def ankle(S):
    """Siêu cận: ruồi đứng trên mặt nước, nhấc từng chân mà nước cứ bám theo, kéo thành cổ nước quanh bàn chân đầy lông."""
    f = lambda w, n=1: S.f("C17", w, n)  # noqa: E731
    a = f(0.0)
    pulls = {(1, 0): M.path([(a - 3, 0.05), (f("math"), 0.30), (f("lots"), 0.35), (f("surface"), 1.0), (f("surface") + 14, 0.86), (f("weight"), 1.0), (f(1.0) + 3, 0.72)]), (-1, 0): M.path([(a, 0.25), (f("of"), 0.6), (f("surface"), 0.15), (f("weight"), 0.4)]),
             (1, 1): M.path([(a, 0.2), (f("lots"), 0.6), (f("any"), 0.2)]), (-1, 1): M.path([(a, 0.3), (f("any"), 0.7)]), (1, 2): M.path([(a, 0.5), (f("math"), 0.1), (f("any"), 0.5)]), (-1, 2): lambda _g: 0.25}
    up = lambda g, s, i: 0.62 * pulls[(s, i)](g) + 0.015 * math.sin(g * 0.8 + i * 2 + s)  # noqa: E731
    root = lambda g: Matrix.Translation((0, 0, 0.10 + 0.10 * pulls[(1, 0)](g) + 0.03 * math.sin(g * 0.23))) @ Matrix.Rotation(-0.05 * pulls[(1, 0)](g), 4, "X") @ Matrix.Rotation(0.012 * math.sin(g * 0.31), 4, "Y")  # noqa: E731
    toe = lambda s, i: (FEET[i][0] * s - 0.40 * s * (0.62 if i else 0.55), FEET[i][1] + (0.42, 0.05, -0.42)[i])  # noqa: E731
    S.track("foot", lambda g: Vector((*toe(1, 0), 0.25 + 0.6 * up(g, 1, 0))))
    S.track("face", lambda g: root(g) @ Vector((0, -3.3, 2.2)))
    if S.ghost:
        return
    _sill(S, 0.45)
    fly(S, root, wing=lambda g, s: folded(s) @ Matrix.Rotation(0.05 * math.sin(g * 0.9 + s), 4, "Z"), legs=lambda g, s, i: Vector((0, 0, up(g, s, i) - 0.06)), hair=1.3)
    deep = col("deep_water", (0.075, 0.150, 0.150), rough=0.8)
    Kit().box((3000, 1400, 4), (0, 0, -60), deep).ob("bed")

    def h(X, Y, g):
        out = 0.030 * np.sin(X * 0.55 + g * 0.09) * np.cos(Y * 0.48 - g * 0.07)
        for (s, i), _p in pulls.items():
            x, y = toe(s, i)
            du, dv = X - x, Y - y
            r = np.maximum(np.hypot(du * 1.25, dv * 0.95) - 0.22, 0)
            top = (root(g) @ Vector((x, y, up(g, s, i) - 0.06))).z + 0.16               # nước bám tới đúng bàn chân
            out = out + top * np.exp(-(r / 0.40) ** 0.85) * (1 + 0.06 * np.sin(5 * np.arctan2(dv, du) + i))
        return out
    X, Y, fw = _basin(lambda th: 0 * th + 330.0, 9.5, 240, 420)
    W.calm_water(W.morph(S, "skin_of_water", lambda g: np.stack([X, Y - 1.0, h(X, Y - 1.0, g)], -1).reshape(-1, 3), fw, W.surface(S, "macro_water", (0.88, 0.96, 0.97), ripple=0.0)))
    P.soft((-14, -22, 18), (1, -3, 1), 900, (1.0, 0.92, 0.80), 7).visible_glossy = True
    P.soft((18, -6, 12), (1, -3, 1), 620, (0.74, 0.88, 1.0), 6)


# ================================================================ C18b: ruồi lùi khỏi giọt sương trên mỏm đá
DUSK = [(0.0, (1.0, 0.50, 0.22)), (0.08, (0.95, 0.52, 0.34)), (0.24, (0.50, 0.40, 0.48)), (0.55, (0.16, 0.22, 0.40)), (1.0, (0.05, 0.09, 0.22))]


def rock_z(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    return 2.3 * (P.fbm(x * 0.045 + 3, y * 0.045, 41, 5) - 0.5) + 0.42 * (P.fbm(x * 0.42, y * 0.42, 42, 4) - 0.5) - 0.020 * np.maximum(0, y - 24) ** 1.6


def dew(S):
    f = lambda w, n=1: S.f("C18", w, n)  # noqa: E731
    back = M.path([(f("small") - 3, 0.0), (f("ones") - 6, 0.0), (f("fear") + 2, 2.4), (f("the", 2), 2.4), (f("puddle") + 14, 5.6), (f(1.0) + 5, 6.2)])
    base = Vector((-1.6, 3.4, 0))
    yaw = -0.30
    d = Matrix.Rotation(yaw, 3, "Z") @ Vector((0, 1, 0))
    z = lambda p: float(rock_z(p.x, p.y))  # noqa: E731
    pos = lambda g: base + d * back(g)  # noqa: E731
    floor = lambda g: z(pos(g)) * 0.5 + 0.25 * (z(pos(g) + d * 2.5) + z(pos(g) - d * 2.5)) + 0.10  # noqa: E731

    def root(g):
        p = pos(g)
        lean = 0.10 * M.st(g, f("ones"), f("fear"))
        return Matrix.Translation((p.x, p.y, floor(g) + 0.03 * math.sin(g * 0.5))) @ Matrix.Rotation(yaw + 0.03 * math.sin(g * 0.2), 4, "Z") @ Matrix.Rotation(-lean, 4, "X")

    def legs(g, s, i):                                                             # bước lùi kiểu kiềng ba chân: chân trụ đứng yên trên đá
        step, ph = 1.6, 0.0 if (i + (s > 0)) % 2 else 0.5
        u = back(g) / step + ph
        k, x = math.floor(u), u - math.floor(u)
        moving = min(1.0, abs(back(g + 1) - back(g - 1)) * 8)
        plant = (k - ph + 0.25) * step if x < 0.5 else ((k - ph + 0.25) + M.st(x, 0.5, 1.0)) * step
        up = 0.55 * math.sin(math.pi * (x - 0.5) / 0.5) * moving if x > 0.5 else 0.0
        foot = Vector((FEET[i][0] * s, FEET[i][1], 0))
        w = pos(g) + Matrix.Rotation(yaw, 3, "Z") @ foot + d * (plant - back(g))
        wave = Vector((0, 0.35 * math.sin(g * 1.1), 0.75 + 0.3 * math.sin(g * 0.9))) * (M.st(g, f("small"), f("small") + 6) * (1 - M.st(g, f("ones") - 8, f("ones") - 2))) if (i, s) == (0, 1) else Vector()   # đưa chân dò giọt nước trước khi lùi
        return Vector((0, plant - back(g), z(w) - floor(g) + 0.02 + up)) + wave
    S.track("fly", lambda g: root(g) @ Vector((0, -1.2, 2.0)))
    S.track("drop", lambda _g: Vector((0.9, -5.2, z(Vector((0.9, -5.2, 0))) + 1.2)))
    if S.ghost:
        return
    MK.scene(S, DUSK, 0.95, 0.10, unit=40.0, near=0.05, far=6000.0)
    V.sun((0.35, 0.92, 0.20), 4.4, (1.0, 0.60, 0.32), 1.0)
    xs, ys = P.spread(11, 0.085, 130, 1.07), P.spread(11, 0.085, 60, 1.07)
    X, Y = np.meshgrid(xs, ys)
    stone = grain("cliff_stone", (0.085, 0.072, 0.064), (0.30, 0.25, 0.215), scale=0.55, bump=0.8, dist=0.12, rough=0.85)
    P.field("rock", xs, ys, rock_z(X, Y), stone)
    P.field("sea_of_haze", np.linspace(-5000, 5000, 8), np.linspace(300, 5500, 8), np.full((8, 8), -900.0), col("haze_floor", (0.60, 0.34, 0.24), rough=1.0))
    fly(S, root, wing=lambda g, s: folded(s) @ Matrix.Rotation(0.05 * math.sin(g * 0.9 + s), 4, "Z"), legs=legs)
    wat = W.surface(S, "dew_water", (0.96, 0.99, 0.99), ripple=0.0)
    for i, (x, y, r, hh) in enumerate(((0.9, -5.2, 2.5, 1.9), (5.6, -3.4, 1.1, 0.95), (-5.2, -6.4, 0.85, 0.75), (4.0, -8.6, 1.4, 1.15), (-7.5, 0.8, 0.6, 0.5))):
        u, a = np.linspace(0, 1, 40), np.linspace(0, math.tau, 72, endpoint=False)
        prof_r, prof_z = r * np.sin(u * math.pi * 0.60) / math.sin(math.pi * 0.5), hh * (np.cos(u * math.pi * 0.60) - math.cos(math.pi * 0.60)) / (1 - math.cos(math.pi * 0.60))
        k = 1 + 0.04 * np.sin(2 * a + i) + 0.025 * np.sin(3 * a + 2 * i)
        gx, gy = np.outer(prof_r, np.cos(a) * k) + x, np.outer(prof_r, np.sin(a) * k) + y
        gz = np.outer(prof_z, np.ones(72)) + rock_z(x, y) * (1 - M.s1(u, 0.5, 1.0))[:, None] + rock_z(gx, gy) * M.s1(u, 0.5, 1.0)[:, None] - 0.03
        W.calm_water(P.put(f"drop{i}", P.quads(f"drop{i}", np.stack([gx, gy, gz], -1).reshape(-1, 3), W.grid_faces(40, 72, True), wat)))
    P.soft((-16, -24, 18), (0, 0, 1.5), 1300, (1.0, 0.84, 0.70), 9).visible_glossy = True
    P.soft((16, 14, 14), (0, 1, 1.5), 700, (1.0, 0.62, 0.38), 8).visible_glossy = True


STAGES = {"glass": glass, "ankle": ankle, "dew": dew}
