"""Buồng chụp dòng khí của phim `whip` (C09, C10): vòng roi đen lao tới trước gương sáng, không khí dồn thành bức tường, tường quét qua ngọn nến.

Sóng KHÔNG vẽ tay: giải phương trình sóng âm trên lưới 2 mm với nguồn là vòng roi đang chạy nhanh dần. Chậm hơn âm thì sóng chạy thoát ra trước,
nhanh hơn âm thì chúng chồng lên nhau thành nêm Mach. Ảnh là độ dốc của mật độ khí, đúng thứ gương schlieren cho thấy."""
import math
from functools import lru_cache

import beats
import belly_water as BW
import bpy
import coals_kit
import events
import joins
import numpy as np
import places_kit as P
import props as Q
import rig as R
import whip_kit as W
from mathutils import Matrix, Vector

CELL, LOW, HIGH = 0.002, (-0.42, 0.84), (0.66, 1.74)                               # ô lưới (m), khoảng x và khoảng z của vùng khí
MID, DISC = Vector((0.21, 0.0, 1.20)), 0.50                                        # tâm và bán kính gương


def times(S):
    a, wall, bang = S.f("C09", 0), S.f("C10", "wall"), S.f("C10", "bang")
    return a, S.f("C09", "air"), wall, bang


def line_of(S):
    """Một cú quất cho cả hai câu: đầu C09 vòng ở 72 % chiều dài, bung hết ở chữ "wall"."""
    a, _air, wall, _bang = times(S)
    k, u0 = 3.4, 0.72
    e = 1 - math.exp(-k)
    q0 = (1 - math.exp(-k * u0)) / e
    run = (wall - a) / (1 - q0)
    line = W.Line(None, (1, 0), [(0, 176), (0.7, 180), (1, 187)], [(a - q0 * run, run, [(0, 1), (0.7, 0), (1, 1)], (0.090, 0.030), k)], n=900, floor=None, fat=1.35,
                  wave=lambda u, g: 0.05 * beats.ring(g - wall, 0.5, 40) * np.sin((u - 0.8) * 22) * (u > 0.8))
    line.hand = lambda _g: Vector((-1.945, -0.03, 1.20))
    return line


@lru_cache(None)
def air(marks):
    """{khung: ảnh độ dốc mật độ} cho cả C09 và C10. Nguồn sóng = mép trước của vòng roi."""
    class Fake:                                                                    # chỉ cần mốc thời gian nên giữ được kết quả giữa hai sân khấu
        f = staticmethod(lambda shot, when: dict(marks)[(shot, when)])
    a, near, wall, bang = times(Fake)
    last, line = int(Fake.f("C10", 1.0)) + 3, line_of(Fake)

    @lru_cache(None)
    def nose(g):
        p = line.at(g)[0]
        i = int(np.argmax(p[:, 0]))
        return p[i, 0], p[i, 2]
    c = nose(near + 1)[0] - nose(near)[0]                                          # vận tốc âm của cảnh chậm: vòng roi chạm nó đúng ở chữ "air"
    xs, zs = np.arange(*LOW, CELL), np.arange(*HIGH, CELL)
    X, Z = np.meshgrid(xs, zs)
    sub = int(math.ceil(c / CELL / 0.55))
    k2 = (c / CELL / sub) ** 2
    edge = np.minimum.reduce([np.arange(len(xs))[None] * np.ones((len(zs), 1)), np.arange(len(xs))[::-1][None] * np.ones((len(zs), 1)), np.arange(len(zs))[:, None] * np.ones((1, len(xs))), np.arange(len(zs))[::-1][:, None] * np.ones((1, len(xs)))])
    damp = 1 - 0.10 * np.clip(1 - edge / 30, 0, 1) ** 2
    p, old, out = np.zeros_like(X), np.zeros_like(X), {}
    for g in range(int(a) - 40, last):
        for s in range(sub):
            t = g + s / sub
            lap = -4 * p
            lap[1:-1, 1:-1] += p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:]
            new = (2 * p - old + k2 * lap) * damp
            (x, z), (x1, z1) = nose(t), nose(t + 1)
            go = math.hypot(x1 - x, z1 - z) / c                                    # số Mach của mép vòng
            if t < wall + 2:
                blob = np.exp(-((X - x - 0.004) ** 2 + (Z - z) ** 2) / 0.0060 ** 2)
                new += blob * (min(1.0, (t - a + 40) / 45) * 0.10 * min(go, 1.9) ** 2 * (1 + 0.5 * math.sin(t * 1.9))) / sub * 3
            if abs(t - wall) < 3:                                                  # roi bung thẳng: cú đẩy khí mạnh nhất
                new += np.exp(-((X - x) ** 2 + (Z - z) ** 2) / 0.0085 ** 2) * 1.1 * math.cos((t - wall) / 3 * math.pi / 2) / sub
            p, old = new, p * damp
        gx, gz = np.gradient(p)[1], np.gradient(p)[0]
        lap2 = np.zeros_like(p)
        lap2[1:-1, 1:-1] = p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:] - 4 * p[1:-1, 1:-1]
        out[g] = np.tanh(2.3 * (0.80 * gx + 0.45 * gz) - 3.2 * lap2).astype(np.float32)
    return out, c, xs, zs


def waves(S):
    keys = (("C09", 0), ("C09", "air"), ("C10", "wall"), ("C10", "bang"), ("C10", 1.0))
    return air(tuple((k, S.f(*k)) for k in keys))


DEEP = 0.010                                                                       # độ lồi của lưới mang giá trị ảnh: máy nhìn thẳng nên không thấy


def screen(S, x0, x1, z0, z1, step, *, disc=None, dim=None, tone=((0.030, 0.036, 0.040), (0.40, 0.44, 0.45), (0.97, 1.0, 0.98)), power=1.0):
    """Mặt gương sáng mang ảnh sóng. Giá trị nằm trong độ lồi của lưới nên chuyển động giữa hai khung vẫn mượt."""
    im, _c, xs, zs = waves(S)
    i, j = (np.arange(np.searchsorted(a, p), min(len(a), np.searchsorted(a, q)), step) for a, p, q in ((xs, x0, x1), (zs, z0, z1)))
    X, Z = np.meshgrid(xs[i], zs[j])
    faces = BW.grid_faces(len(j), len(i))
    if disc:
        c = np.stack([X, Z], -1).reshape(-1, 2)[faces].mean(1)
        faces = faces[np.hypot(c[:, 0] - MID.x, c[:, 1] - MID.z) < disc]
    lo, hi = min(im), max(im)

    def co(g):
        v = im[int(min(hi, max(lo, round(g))))][np.ix_(j, i)]
        return np.stack([X, MID.y + 0.02 - DEEP * v, Z], -1).reshape(-1, 3)
    m = bpy.data.materials.new(Q.tagged("field_light"))
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    o, e, tc, sep = (nt.nodes.new(k) for k in ("ShaderNodeOutputMaterial", "ShaderNodeEmission", "ShaderNodeTexCoord", "ShaderNodeSeparateXYZ"))
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    v = P._m(nt, "DIVIDE", P._m(nt, "SUBTRACT", MID.y + 0.02, sep.outputs[1]), DEEP)
    dx, dz = P._m(nt, "SUBTRACT", sep.outputs[0], MID.x), P._m(nt, "SUBTRACT", sep.outputs[2], MID.z)
    far = P._m(nt, "SQRT", P._m(nt, "ADD", P._m(nt, "MULTIPLY", dx, dx), P._m(nt, "MULTIPLY", dz, dz)))
    grainy = P._m(nt, "MULTIPLY", P._m(nt, "SUBTRACT", R._noise(nt, R._coords(nt, (1, 1, 1)), 900, 2, 0.6), 0.5), 0.10)
    cloud = P._m(nt, "MULTIPLY", P._m(nt, "SUBTRACT", R._noise(nt, R._coords(nt, (1, 1, 1)), 5, 3, 0.6), 0.5), 0.16)
    val = P._m(nt, "ADD", P._m(nt, "ADD", P._m(nt, "MULTIPLY", v, 0.46), 0.52), P._m(nt, "ADD", grainy, cloud))
    val = P._m(nt, "SUBTRACT", val, P._m(nt, "MULTIPLY", P._m(nt, "POWER", P._m(nt, "DIVIDE", far, 0.52), 3.0), 0.16))
    nt.links.new(R._ramp(nt, val, [(0.0, tone[0]), (0.52, tone[1]), (1.0, tone[2])]), e.inputs[0])
    if dim:
        from body_kit import value  # noqa: PLC0415
        nt.links.new(value(S, nt, lambda g: power * dim(g)), e.inputs[1])
    else:
        e.inputs[1].default_value = power
    nt.links.new(e.outputs[0], o.inputs[0])
    ob = BW.morph(S, "field_mirror", co, faces, m)
    ob.visible_diffuse = bool(disc)
    return ob


def ink():
    """Roi trước nền sáng: chỉ còn bóng đen, mép hơi hắt sáng."""
    return Q.col("whip_black", (0.006, 0.006, 0.007), rough=0.55, coat=0.1)


def nose_track(S, line):
    def at(g):
        p = line.at(g)[0]
        return Vector(p[int(np.argmax(p[:, 0]))])
    S.track("nose", at)
    return at


# ================================================================ C09
def shadowgraph(S):
    line = line_of(S)
    nose_track(S, line)
    if S.ghost:
        return
    P.begin(S, far=60.0)
    S.sky((0.02, 0.022, 0.025), 0.4)
    screen(S, -0.42, 0.62, 0.68, 1.72, 1)
    ob = W.skin(S, "whip", line, seg=14, tuft=46)
    for o in (ob, bpy.data.objects.get("whip_tuft")):
        if o:
            o.data.materials.clear()
            o.data.materials.append(ink())


# ================================================================ C10
def flame(S, at, blow, life):
    """Ngọn lửa nến: giọt thon, bị sóng đẩy rạp sang bên rồi bật lại; life(khung) 1 → 0 là tắt."""
    nu, nv = 30, 20
    t, a = np.linspace(0, 1, nu), np.linspace(0, math.tau, nv, endpoint=False)
    prof = np.interp(t, (0, 0.10, 0.28, 0.50, 0.75, 0.92, 1), (0.0022, 0.0050, 0.0066, 0.0055, 0.0030, 0.0011, 0.0001))

    def co(g):
        b, k = blow(g), max(0.02, life(g))
        h = 0.046 * k * (1 - 0.30 * min(1.0, abs(b))) * (1 + 0.05 * math.sin(g * 0.47) + 0.03 * math.sin(g * 1.13))
        sway = 0.0022 * np.sin(t * 3 - g * 0.33) * t
        x = b * 0.046 * t ** 1.5 + sway
        r = prof * (0.45 + 0.55 * k)
        return np.stack([at.x + x[:, None] + r[:, None] * np.cos(a), np.full((nu, nv), at.y) + r[:, None] * np.sin(a), at.z + (h * t * (1 - 0.35 * abs(b) * t))[:, None] * np.ones(nv)], -1).reshape(-1, 3)
    m = bpy.data.materials.new(Q.tagged("candle_light"))
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    o, e, tr, mx, lw = (nt.nodes.new(k) for k in ("ShaderNodeOutputMaterial", "ShaderNodeEmission", "ShaderNodeBsdfTransparent", "ShaderNodeMixShader", "ShaderNodeLayerWeight"))
    u = nt.nodes.new("ShaderNodeAttribute")
    u.attribute_name = "u"
    nt.links.new(R._ramp(nt, u.outputs["Fac"], [(0.0, (0.03, 0.10, 0.65)), (0.12, (0.16, 0.15, 0.40)), (0.26, (1.0, 0.42, 0.10)), (0.55, (1.0, 0.70, 0.28)), (1.0, (1.0, 0.50, 0.12))]), e.inputs[0])
    nt.links.new(R._ramp(nt, u.outputs["Fac"], [(0.0, (0.05,) * 3), (0.14, (0.10,) * 3), (0.34, (0.9,) * 3), (0.7, (1.0,) * 3), (1.0, (0.35,) * 3)]), nt.nodes.new("ShaderNodeRGBToBW").inputs[0])
    bw = next(n for n in nt.nodes if n.type == "RGBTOBW")
    nt.links.new(P._m(nt, "MULTIPLY", bw.outputs[0], 16.0), e.inputs[1])
    lw.inputs[0].default_value = 0.35
    nt.links.new(P._m(nt, "MULTIPLY", P._m(nt, "SUBTRACT", 1.0, lw.outputs["Facing"]), P._m(nt, "ADD", 0.25, bw.outputs[0]), clamp=True), mx.inputs[0])
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(e.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], o.inputs[0])
    m.cycles.emission_sampling = "NONE"
    ob = BW.morph(S, "candle_flame", co, BW.grid_faces(nu, nv, True), m, {"u": np.repeat(t, nv)})
    li = bpy.data.lights.new("flame_light", "POINT")
    li.color, li.shadow_soft_size = (1.0, 0.58, 0.24), 0.012
    lo = P.put("flame_light", li, None, at + Vector((0, 0, 0.024)))
    S.value(li, "energy", lambda g: 1.5 * life(g) * (1 + 0.04 * math.sin(g * 0.47)))
    return ob, lo


def lab_dark(S):
    a, _near, wall, bang = times(S)
    line = line_of(S)
    nose_track(S, line)
    _im, c, _xs, _zs = waves(S)
    end, f1 = line.at(wall)[0][-1], S.f("C10", 1.0)
    wick = Vector((end[0] + c * (bang - wall) - 0.008, -0.075, end[2] - 0.075))       # nến đặt đúng chỗ bức tường đi tới ở chữ "bang"
    out = bang + 11
    S.track("wick", lambda _g: wick)
    S.track("wall", lambda g: Vector((end[0] + max(0.0, g - wall) * c, 0, end[2])))
    S.track("mid", lambda _g: MID)
    ev = events.happen(S, "crack", bang, wick, 0.8)
    if S.ghost:
        return
    P.begin(S, far=80.0, exposure=0.15)
    S.sky((0.010, 0.016, 0.020), 0.5)
    dim = lambda g: 1.0 - 0.93 * beats.ease((g - out - 2) / max(6.0, f1 - out - 5))  # noqa: E731
    screen(S, MID.x - DISC - 0.01, MID.x + DISC + 0.01, MID.z - DISC - 0.01, MID.z + DISC + 0.01, 2, disc=DISC, dim=dim, power=0.95)
    ob = W.skin(S, "whip", line, seg=12, tuft=40)
    for o in (ob, bpy.data.objects.get("whip_tuft")):
        o.data.materials.clear()
        o.data.materials.append(ink())
    k = Q.Kit()                                                                    # gương lõm trên giá gang, bàn quang học, tường phòng tối
    iron, brass, wood = Q.grain("cast_iron", (0.016, 0.018, 0.019), (0.050, 0.055, 0.058), scale=40, bump=0.4, dist=0.002, rough=0.55, metal=0.6), Q.col("lab_brass", (0.55, 0.38, 0.15), rough=0.28, metal=1.0), Q.grain("lab_oak", (0.055, 0.030, 0.016), (0.15, 0.085, 0.045), scale=4, axis=(1, 8, 8), bump=0.2, dist=0.001, rough=0.5, coat=0.2)
    k.lathe([(DISC - 0.006, -0.028), (DISC + 0.004, -0.034), (DISC + 0.040, -0.030), (DISC + 0.050, 0.0), (DISC + 0.044, 0.050), (DISC - 0.01, 0.060), (0, 0.062)], iron, tuple(MID + Vector((0, 0.03, 0))), "Y", 96)
    for i in range(12):
        t = i / 12 * math.tau
        k.lathe([(0, -0.012), (0.010, -0.010), (0.011, 0.0)], brass, tuple(MID + Vector(((DISC + 0.022) * math.cos(t), -0.004, (DISC + 0.022) * math.sin(t)))), "Y", 14)
    top = MID.z - DISC - 0.11
    k.box((2.6, 0.72, 0.05), (MID.x, 0.02, top - 0.025), wood, 0.008).box((0.34, 0.20, 0.07), (MID.x, 0.06, top + 0.035), iron, 0.012)
    for s in (-1, 1):
        k.box((0.07, 0.07, top - 0.05), (MID.x + s * 1.15, 0.0, (top - 0.05) / 2), wood, 0.006)
    cz = wick.z - 0.008
    base = Vector((wick.x, wick.y, top))
    k.lathe([(0, 0), (0.055, 0), (0.058, 0.006), (0.050, 0.014), (0.016, 0.022), (0.011, 0.040), (0.011, cz - top - 0.115), (0.020, cz - top - 0.108), (0.026, cz - top - 0.104), (0.0135, cz - top - 0.100), (0.0135, cz - top - 0.090)], brass, tuple(base), n=36)
    wax = Q.col("candle_wax", (0.80, 0.73, 0.58), rough=0.42, coat=0.15)
    k.lathe([(0.0108, cz - top - 0.100), (0.0110, cz - top - 0.004), (0.0098, cz - top + 0.0015), (0.0075, cz - top - 0.0015), (0, cz - top - 0.0025)], wax, tuple(base), n=28)
    k.tube([(wick.x + 0.0095, wick.y - 0.004, cz), (wick.x + 0.0112, wick.y - 0.005, cz - 0.020), (wick.x + 0.0113, wick.y - 0.005, cz - 0.042)], 0.0026, wax, n=8, radii=[0.7, 1.0, 1.25], res=4)
    k.tube([(wick.x, wick.y, cz - 0.003), (wick.x + 0.0006, wick.y, cz + 0.004), (wick.x + 0.0018, wick.y, cz + 0.0095)], 0.0007, Q.col("wick_burnt", (0.010, 0.008, 0.007), rough=0.9), n=6, res=3)
    k.ob("mirror_stand")
    w = Q.Kit()
    wall_m = Q.grain("lab_wall", (0.030, 0.046, 0.050), (0.052, 0.074, 0.078), scale=2.2, bump=0.15, dist=0.004, rough=0.85)
    w.box((7, 0.1, 3.4), (0, 1.55, 1.7), wall_m).box((7, 5, 0.1), (0, 0, -0.05), Q.grain("lab_floor", (0.030, 0.024, 0.020), (0.07, 0.055, 0.045), scale=5, bump=0.1, dist=0.001, rough=0.6))
    for i, (x, z, h) in enumerate(((-0.95, 1.30, 0.20), (-0.78, 1.30, 0.28), (-0.62, 1.30, 0.17), (1.20, 1.45, 0.24), (1.36, 1.45, 0.18))):   # kệ chai phía sau
        w.lathe([(0, 0), (0.05, 0), (0.055, 0.01), (0.055, h * 0.6), (0.022, h * 0.78), (0.020, h), (0, h)], Q.glass(f"flask{i % 2}", ((0.10, 0.22, 0.20), (0.24, 0.15, 0.06))[i % 2]), (x, 1.38, z), n=26)
    w.box((0.75, 0.24, 0.025), (-0.78, 1.38, 1.287), wood, 0.004).box((0.60, 0.24, 0.025), (1.28, 1.38, 1.437), wood, 0.004)
    w.ob("dark_lab")
    shock = lambda g: (1.35 * beats.ease((g - bang + 1) / 4) if g < bang + 3 else 1.35 * math.exp(-(g - bang - 3) / 7) * math.cos((g - bang - 3) * 0.55))  # noqa: E731
    life = lambda g: (1.0 - 0.45 * beats.ease((g - bang) / 4)) * (1 - beats.ease((g - out + 5) / 6))  # noqa: E731
    flame(S, wick, shock, life)
    smoke = coals_kit.smoke(S, "wick_smoke", wick + Vector((0.001, 0, -0.002)), h=0.30, r=0.030, dens=1.4, color=(0.62, 0.66, 0.70), rate=0.35, on=lambda g: beats.ease((g - out + 3) / 8))
    smoke.visible_shadow = False
    rnd, n = np.random.default_rng(6), 260                                         # bụi trên bàn bật lên khi bức tường khí đi qua
    p0 = np.stack([wick.x + rnd.normal(0, 0.06, n), rnd.uniform(-0.30, -0.02, n), np.full(n, top + 0.002)], 1)
    r = rnd.uniform(0.00015, 0.0006, n)
    v0 = np.stack([rnd.uniform(0.1, 0.7, n), rnd.normal(0, 0.15, n), rnd.uniform(0.2, 0.9, n)], 1)
    when = bang + (p0[:, 0] - wick.x) / c

    def motes(g):
        t = (g - when) / 90
        p, v = events.flight(p0, v0, np.maximum(events.fall_speed(r, 600), 0.10), t)
        return p, r * (t > 0) * (p[:, 2] > top), v / 30
    BW.beads(S, "bench_dust", motes, Q.col("bench_dust_grain", (0.62, 0.60, 0.55), rough=0.9), 1)
    ev.done |= {"surface", "matter"}                                               # lửa rạp, bụi bàn bật lên, khói
    R.area((-1.1, -1.5, 2.3), (0.2, 0, 1.1), 9, (0.62, 0.80, 0.90), 0.8)
    red = R.area((1.5, -0.9, 2.2), (0.4, 0.1, 0.9), 5, (1.0, 0.16, 0.05), 0.35)      # đèn đỏ phòng tối, nối sang C11
    red.visible_glossy = False
    joins.sweep(S, curtain(), "C10", "out", way=(1, 0), far=0.07)
    _ = a, Matrix


def curtain(name="join_curtain"):
    """Tấm màn nhung đen của phòng tối: kéo ngang ống kính."""
    return joins.sheet(name, Q.grain("dark_velvet", (0.010, 0.005, 0.005), (0.040, 0.014, 0.012), scale=6, axis=(14, 0.4, 1), bump=0.8, dist=0.003, rough=0.95), wide=0.085, high=0.074, rough=0.010, seed=8)


STAGES = {"shadowgraph": shadowgraph, "lab_dark": lab_dark}
