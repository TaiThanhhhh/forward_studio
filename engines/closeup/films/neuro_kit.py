"""Thần kinh và sợi cơ cho phim: neuron vận động, tuỷ sống trong đốt sống thật, thoi cơ, cơ quan gân Golgi, sợi cơ có vân, dây thần kinh bị phong bế.

Đơn vị cảnh; xung sáng luôn chạy đúng chiều truyền tin. Dùng chung với body_kit."""
import math

import anatomy as A
import body_kit as BK
import inner
import numpy as np
import props as Q
import rig as R
import tunnel as T
from mathutils import Matrix, Vector

TAU = math.tau
GO, STOP = (1.0, 0.30, 0.05), (0.10, 0.46, 1.0)                                    # "go" cam ấm, "stop" xanh lạnh: cả phim dùng đúng hai màu này


def smooth_path(pts, n=60, passes=10):
    p = np.asarray([tuple(q) for q in pts], float)
    x = np.linspace(0, len(p) - 1, n)
    c = np.stack([np.interp(x, np.arange(len(p)), p[:, j]) for j in range(3)], -1)
    for _ in range(passes):
        c[1:-1] = (c[:-2] + 2 * c[1:-1] + c[2:]) / 4
    return c


# ================================================================ neuron
def soma_mat(S, name, fire=None, hot=GO, dark=(0.22, 0.20, 0.36), light=(0.62, 0.52, 0.66)):
    """Thân neuron: màng mờ ướt tím xám, bên trong loé khi bắn xung. fire(khung) = độ sáng."""
    m = R.flesh(Q.tagged(name), dark, light, scale=9, bump=0.35, dist=0.006, rough=0.30, wet=0.85, sss=0.8, sss_scale=0.06, radius=(0.9, 0.6, 0.8))
    if fire:
        nt, p = m.node_tree, m.node_tree.nodes["Principled BSDF"]
        core = BK.math_(nt, "ADD", 0.25, BK.math_(nt, "MULTIPLY", R._noise(nt, R._coords(nt), 7, 5, 0.6), 1.1))
        nt.links.new(BK.math_(nt, "MULTIPLY", core, BK.value(S, nt, fire)), p.inputs["Emission Strength"])
        p.inputs["Emission Color"].default_value = (*hot, 1)
    return m


def neuron(S, name, at, mat, *, size=1.0, seed=3, arms=8, axon=None, axon_mat=None, sheath=True, spread=1.0):
    """Neuron vận động: thân đa cực, 7–9 đuôi gai thon chẻ nhánh nhiều lần, gai synap nhỏ, sợi trục có bao myelin từng đoạn. Trả về (vật gốc, điểm trên mặt để gắn synap)."""
    rnd = np.random.RandomState(seed)
    k, thin, tips, skin = Q.Kit(), [], [], []
    k.ball((0, 0, 0), 0.150, None, 28, (1.0, 0.92, 1.12))

    def grow(p, d, r, n, depth):
        pts, rs = [p], [r]
        for i in range(n):
            d = d + rnd.normal(0, 0.17, 3)
            d /= np.linalg.norm(d)
            p = p + d * 0.052
            pts.append(p)
            rs.append(r * (1 - 0.62 * (i + 1) / n))
            if depth < 4 and i > 0 and rnd.rand() < (0.26, 0.30, 0.26, 0.16)[depth]:
                side = np.cross(d, rnd.normal(size=3))
                grow(p, d + side / np.linalg.norm(side) * rnd.uniform(0.5, 1.0), rs[-1] * 0.74, int(n * 0.70), depth + 1)
        if len(pts) > 2:
            thin.append((np.array(pts), rs))
            tips.append(pts[-1])
    for i in range(arms):
        z = 1 - 2 * (i + 0.5) / arms
        a = i * 2.399 + rnd.uniform(-0.25, 0.25)
        d = np.array([math.cos(a) * math.sqrt(1 - z * z), math.sin(a) * math.sqrt(1 - z * z), z * 0.95])
        if axon is not None and d @ np.array([0, 0, -1.0]) > 0.75:                 # chừa chỗ gò sợi trục phía dưới
            continue
        k.tube([d * 0.04, d * 0.13, d * 0.21, d * 0.30], 0.050, None, n=16, res=4, radii=[1.5, 1.25, 0.86, 0.66])
        grow(d * 0.27, d, 0.034, 9, 0)
        skin.append(d * 0.155)
    if axon is not None:
        k.tube([(0, 0, -0.08), (0, 0, -0.17), (0, 0, -0.27)], 0.060, None, n=16, res=4, radii=[1.5, 0.95, 0.52])
    root = Q.empty(Q.tagged(name))
    root.matrix_world = Matrix.Translation(Vector(at)) @ Matrix.Scale(size, 4)
    body = BK.blend(name, k, mat, 0.011, 7)
    obs, spines = [body], []
    for i, (pts, rs) in enumerate(thin):
        c = smooth_path(pts, max(10, len(pts) * 4), 3)
        r = np.array(rs)
        obs.append(T.pipe(f"{name}_d{i}", c, lambda u, a, r=r: np.interp(u, np.linspace(0, 1, len(r)), r), mat, ring=9))
        for q in c[4::3]:
            if rnd.rand() < 0.5:
                d = rnd.normal(size=3)
                w = np.interp(0.5, np.linspace(0, 1, len(r)), r)
                spines.append((q + d / np.linalg.norm(d) * (w + 0.004), rnd.uniform(0.0035, 0.0062)))
    if spines:
        obs.append(R.dots(Q.tagged(f"{name}_spines"), spines, mat))
    if axon is not None:
        am = axon_mat or mat
        c = smooth_path([(0, 0, -0.22), *axon], 220, 26)
        far = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))])
        obs.append(T.pipe(f"{name}_axon", c, 0.021, am, ring=14, u0=0.0, u1=spread))
        if sheath:
            seg = 0.34
            ph = lambda u: (u * far[-1] - 0.10) / seg   # noqa: E731
            shape = lambda u, a: np.where(ph(u) < 0, 0.020, 0.021 + 0.026 * (1 - np.exp(-((np.minimum(ph(u) % 1, 1 - ph(u) % 1)) / 0.075) ** 2))) * (1 + 0.04 * np.sin(5 * a + 30 * u))   # noqa: E731
            my = BK.nerve_mat(S, f"{name}_myelin")
            obs.append(T.pipe(f"{name}_myelin", c, shape, my, ring=22))
    for ob in obs:
        ob.parent = root
    return root, [np.array(q) for q in skin], [np.array(q) for q in tips]


def inputs(S, name, spots, origin, mat, *, r=0.0085, seed=1, sag=0.10):
    """Sợi tới từ xa cắm cúc synap lên màng neuron. spots = [(điểm chạm, hướng ra ngoài)], xung chạy từ xa (u = 0) tới cúc (u = 1)."""
    rnd = np.random.RandomState(seed)
    obs = []
    for i, (p, d) in enumerate(spots):
        p, d = np.asarray(p, float), np.asarray(d, float)
        o = np.asarray(origin, float) + rnd.normal(0, 0.10, 3) + d * np.array([0.35, 0.5, 1.35])   # mỗi sợi tới từ một hướng riêng
        c = smooth_path([o, o * 0.6 + p * 0.4 + rnd.normal(0, sag, 3), p + d * 0.34 + rnd.normal(0, 0.05, 3), p + d * 0.12, p + d * 0.04, p + d * 0.012], 90, 26)
        obs.append(T.pipe(f"{name}{i}", c, lambda u, a: r * (1 + 1.9 * np.exp(-((u - 0.975) / 0.022) ** 2) + 0.7 * np.exp(-((u - 0.80) / 0.02) ** 2)), mat, ring=12))
    return inner.join(obs, Q.tagged(name))


# ================================================================ tuỷ sống
def cord(S, *, at=(0, 0, 0), size=11.0, fire=None, level="first lumbar vertebra"):
    """Đốt sống thật cắt ngang, trong ống sống là tuỷ sống với chất xám hình cánh bướm, rễ thần kinh toả hai bên. Phía trước là −y."""
    root = Q.empty(Q.tagged("cordroot"))
    root.matrix_world = Matrix.Translation(Vector(at)) @ Matrix.Scale(size, 4)
    bone = R.flesh(Q.tagged("bone"), (0.58, 0.45, 0.32), (0.88, 0.77, 0.60), scale=150, bump=0.45, dist=0.0006, rough=0.55, wet=0.30, sss=0.35, sss_scale=0.003)
    spongy = R.flesh(Q.tagged("spongy"), (0.30, 0.075, 0.050), (0.74, 0.50, 0.33), scale=1300, bump=1.0, dist=0.0006, rough=0.55, wet=0.6, sss=0.3, sss_scale=0.002)
    ob = inner.light(A.weld(A.load(level, bone, name=Q.tagged("vertebra")), 0.0002), 50000)
    co = inner.co_of(ob)
    lo, hi = co.min(0), co.max(0)
    mid = (lo + hi) / 2
    # ống sống: khe rỗng ngay sau thân đốt; tìm bằng cách dò cột trống trên trục giữa
    band = co[(np.abs(co[:, 0] - mid[0]) < 0.004) & (np.abs(co[:, 2] - mid[2]) < 0.007)]
    ys = np.sort(band[:, 1])
    gap = np.argmax(np.diff(ys)[len(ys) // 10:]) + len(ys) // 10 if len(ys) > 20 else 0
    hole = (ys[gap] + ys[gap + 1]) / 2 if len(ys) > 20 else mid[1] + 0.01
    c = np.array([mid[0], hole, mid[2] + 0.002])
    ob.data.vertices.foreach_set("co", (co - c).ravel())
    ob.data.update()
    BK.slice_(ob, (0, 0, 0.0), (0, 0, 1), spongy)
    ob.parent = root
    # mặt cắt tuỷ: chất trắng và cánh bướm xám tính bằng hàm khoảng cách
    n, m = 90, 180
    r, a = np.linspace(0, 1, n)[:, None], np.linspace(0, TAU, m, endpoint=False)[None]
    rx, ry = 0.0062, 0.0050
    notch = 1 - 0.20 * np.exp(-((a - 1.5 * math.pi) / 0.10) ** 2) - 0.07 * np.exp(-((a - 0.5 * math.pi) / 0.06) ** 2)
    x, y = r * np.cos(a) * rx * notch, r * np.sin(a) * ry * notch
    X, Y = np.abs(x) / rx, y / ry

    def seg(ax, ay, bx, by, ra, rb):
        t = np.clip(((X - ax) * (bx - ax) + (Y - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2), 0, 1)
        return np.hypot(X - ax - t * (bx - ax), Y - ay - t * (by - ay)) - (ra + (rb - ra) * t)
    d = np.min([seg(0, 0, 0.30, 0.0, 0.085, 0.10), seg(0.30, 0.0, 0.42, -0.42, 0.13, 0.20), seg(0.30, 0.0, 0.46, 0.66, 0.12, 0.065)], axis=0)
    grey = 1 - BK.sm(d, -0.015, 0.025)
    mt, nt, p = R._nodes(Q.tagged("cord"))
    v = R._coords(nt)
    axons = R._noise(nt, v, 5200, 4, 0.65)
    tract = R._noise(nt, v, 900, 3, 0.5)
    white = R._ramp(nt, BK.math_(nt, "ADD", BK.math_(nt, "MULTIPLY", axons, 0.6), BK.math_(nt, "MULTIPLY", tract, 0.4)), [(0.35, (0.74, 0.60, 0.46)), (0.65, (0.95, 0.88, 0.76))])
    pink = R._ramp(nt, BK.math_(nt, "ADD", BK.math_(nt, "MULTIPLY", axons, 0.5), BK.math_(nt, "MULTIPLY", tract, 0.5)), [(0.35, (0.40, 0.20, 0.22)), (0.65, (0.68, 0.42, 0.40))])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    nt.links.new(BK.attr(nt, "grey"), mix.inputs[0])
    nt.links.new(white, mix.inputs[6])
    nt.links.new(pink, mix.inputs[7])
    nt.links.new(mix.outputs[2], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value, p.inputs["Coat Weight"].default_value = 0.35, 0.8
    p.inputs["Subsurface Weight"].default_value, p.inputs["Subsurface Scale"].default_value = 0.5, 0.0012
    R._bump(nt, p, axons, 0.35, 0.00012)
    if fire:                                                                       # sừng trước hai bên: ổ neuron vận động sáng lên
        horn = np.exp(-(np.hypot(X - 0.42, Y + 0.44) / 0.17) ** 2)
        p.inputs["Emission Color"].default_value = (*GO, 1)
        nt.links.new(BK.math_(nt, "MULTIPLY", BK.math_(nt, "MULTIPLY", BK.attr(nt, "horn"), BK.math_(nt, "MULTIPLY", BK.math_(nt, "GREATER_THAN", R._noise(nt, v, 2600, 2, 0.4), 0.56), 1.0)), BK.value(S, nt, fire)), p.inputs["Emission Strength"])
    zc = 0.0016 * (1 - r ** 6) + 0.0002
    top = np.stack([x, y, zc + 0 * a - 0.0], -1).reshape(-1, 3)
    side = np.stack([np.cos(a) * rx * notch, np.sin(a) * ry * notch, np.full_like(a, -0.03)], -1).reshape(-1, 3)
    co = np.concatenate([top, side])
    f = BK.grid_faces(n, m) + [((n - 1) * m + j, (n - 1) * m + (j + 1) % m, n * m + (j + 1) % m, n * m + j) for j in range(m)]
    c_ob = BK.mesh(Q.tagged("cordcut"), co, f, mt)
    inner.write(c_ob, "grey", np.concatenate([grey.ravel(), np.zeros(m)]))
    if fire:
        inner.write(c_ob, "horn", np.concatenate([horn.ravel(), np.zeros(m)]))
    c_ob.parent = root
    # màng cứng, rễ thần kinh trước (vận động) và sau (cảm giác) có hạch
    dura = R.flesh(Q.tagged("dura"), (0.62, 0.50, 0.46), (0.90, 0.82, 0.76), scale=500, bump=0.2, dist=0.0002, rough=0.35, wet=0.8, sss_scale=0.002)
    a1 = np.linspace(0, TAU, 80, endpoint=False)
    sleeve = BK.mesh(Q.tagged("dura"), np.concatenate([np.stack([np.cos(a1) * 0.0084, np.sin(a1) * 0.0070, np.full(80, z)], -1) for z in (-0.03, -0.004, -0.0006)]), BK.grid_faces(3, 80), dura)
    sleeve.modifiers.new("t", "SOLIDIFY").thickness = 0.0005
    sleeve.parent = root
    nm = BK.nerve_mat(S, "root")
    for s in (-1, 1):
        rows = []
        for i in range(6):
            q = (i - 2.5) * 0.0006
            rows.append(([(s * 0.0027, -0.0043, -0.0004 + q * 0.4), (s * 0.0056, -0.0062, -0.0016 + q), (s * 0.0095, -0.0045, -0.0036 + q * 0.6), (s * 0.0135, -0.0016, -0.0062)], 0.00050))
            rows.append(([(s * 0.0032, 0.0037, -0.0004 + q * 0.4), (s * 0.0062, 0.0040, -0.0016 + q), (s * 0.0098, 0.0016, -0.0036 + q * 0.6), (s * 0.0135, -0.0010, -0.0062)], 0.00050))
        for i, (pts, w) in enumerate(rows):
            T.pipe(Q.tagged(f"root{s}{i}"), smooth_path(pts, 40, 8), w, nm, ring=10).parent = root
        BK.cable(f"spinal{s}", [(s * 0.0125, -0.0016, -0.0058), (s * 0.017, -0.0026, -0.0080), (s * 0.024, -0.0060, -0.0125), (s * 0.034, -0.0120, -0.020)], 0.0019, nm)[0].parent = root
    return root


# ================================================================ sợi cơ có vân
def fibre_mat(S, name, *, dark=(0.23, 0.020, 0.016), light=(0.62, 0.165, 0.115), pitch=0.030, tired=0.0, flash=None, pull=None, hot=GO):
    """Vân ngang thật của sợi cơ vân: đĩa tối, đĩa sáng, vạch Z mảnh. Đọc `len` (chiều dài dọc sợi lúc nghỉ) nên khi sợi co các vân sít lại."""
    m, nt, p = R._nodes(Q.tagged(name))
    u, v = BK.attr(nt, "len"), BK.attr(nt, "fib", "Vector")
    wob = R._noise(nt, v, 26, 3, 0.5)
    ph = BK.math_(nt, "FRACT", BK.math_(nt, "ADD", BK.math_(nt, "DIVIDE", u, pitch), BK.math_(nt, "MULTIPLY", wob, 0.9)))
    c = BK.math_(nt, "ABSOLUTE", BK.math_(nt, "SUBTRACT", ph, 0.5))
    band = BK.math_(nt, "MULTIPLY", BK.math_(nt, "SUBTRACT", c, 0.24), 14.0, clamp=True)   # 1 = đĩa sáng
    zline = BK.math_(nt, "MULTIPLY", BK.math_(nt, "SUBTRACT", c, 0.462), 60.0, clamp=True)
    long_ = R._noise(nt, v, 240, 4, 0.6)
    tone = BK.math_(nt, "ADD", BK.math_(nt, "MULTIPLY", band, 0.55), BK.math_(nt, "MULTIPLY", long_, 0.45))
    tone = BK.math_(nt, "SUBTRACT", tone, BK.math_(nt, "MULTIPLY", zline, 0.6))
    grey = lambda q: tuple(x * (1 - tired) + (sum(q) / 3 * 0.75) * tired for x in q)   # noqa: E731
    nt.links.new(R._ramp(nt, tone, [(0.10, grey(dark)), (0.80, grey(light))]), p.inputs["Base Color"])
    p.inputs["Roughness"].default_value, p.inputs["Coat Weight"].default_value, p.inputs["Coat Roughness"].default_value = 0.40, 0.55, 0.18
    p.inputs["Subsurface Weight"].default_value, p.inputs["Subsurface Scale"].default_value, p.inputs["Subsurface Radius"].default_value = 0.4, 0.02, (1.0, 0.25, 0.14)
    R._bump(nt, p, BK.math_(nt, "ADD", BK.math_(nt, "MULTIPLY", band, 0.6), long_), 0.45, 0.003)
    if pull:                                                                       # đang ghì: ánh ấm hắt lên từ các đĩa tối, thớ mạnh thớ yếu
        nt.links.new(BK.math_(nt, "MULTIPLY", BK.math_(nt, "MULTIPLY", BK.math_(nt, "SUBTRACT", 1.0, band), long_), BK.value(S, nt, pull)), p.inputs["Emission Strength"])
        p.inputs["Emission Color"].default_value = (1.0, 0.16, 0.03, 1)
    if flash:                                                                      # sóng điện lan từ chỗ dây chạm (len = 0) ra hai đầu
        d = BK.math_(nt, "SUBTRACT", BK.value(S, nt, flash), BK.math_(nt, "ABSOLUTE", u))
        wave = BK.math_(nt, "EXPONENT", BK.math_(nt, "MULTIPLY", BK.math_(nt, "MULTIPLY", d, d), -26.0))
        nt.links.new(BK.math_(nt, "MULTIPLY", wave, 1.5), p.inputs["Emission Strength"])
        p.inputs["Emission Color"].default_value = (*hot, 1)
    return m


def fibre(S, name, at, r, mat, *, half=1.6, axis="Z", squeeze=None, short=0.24, seed=1, nuclei=9, bend=0.02, taper=0.0, ring=44):
    """Một sợi cơ (dọc z hoặc x): mặt gồ nhẹ, nhân dẹt nằm sát màng. squeeze(khung) 0..1: ngắn lại và phình ra, giữ nguyên thể tích."""
    rnd = R.rng(seed)
    n = 170
    s = np.linspace(-half, half, n)
    g, w = T.bumps(rnd, 0.05, 6), rnd.uniform(0, 6)

    def line(k):
        q = np.stack([bend * np.sin(1.7 * s + w), bend * np.cos(1.3 * s + w), s * (1 - short * k)], -1)
        return (q if axis == "Z" else q[:, [2, 1, 0]]) + np.asarray(at, float)
    prof = lambda u, a, k: r * (1 + (1 / math.sqrt(1 - short * k) - 1)) * g(u, a) * (1 - taper * np.abs(2 * u - 1) ** 3) * (0.975 + 0.03 * np.abs(np.sin(9 * a)))   # noqa: E731
    ob = T.pipe(Q.tagged(name), line(0.0), lambda u, a: prof(u, a, 0.0), mat, ring=ring, squash=1.0, tone=rnd.random())
    inner.write(ob, "len", np.repeat(s, ring))
    if squeeze:
        tmp = T.pipe("tmp", line(1.0), lambda u, a: prof(u, a, 1.0), mat, ring=ring)
        BK.shape(S, ob, "sq", inner.co_of(tmp), squeeze)
        import bpy  # noqa: PLC0415
        bpy.data.objects.remove(tmp)
    obs = [ob]
    if nuclei:
        nm = Q.mat("myonucleus", lambda n_: R.flesh(n_, (0.13, 0.045, 0.16), (0.30, 0.13, 0.33), scale=40, bump=0.2, dist=0.002, rough=0.35, wet=0.7, sss_scale=0.01))
        for _ in range(nuclei):
            t, a = rnd.uniform(-half * 0.92, half * 0.92), rnd.uniform(0, TAU)
            nu = Q.Kit().ball((0, 0, 0), r * 0.17, nm, 16, (0.8, 0.45, 2.3)).ob(Q.tagged(f"{name}_nuc"))

            def ride(f, t=t, a=a):
                k = squeeze(f) if squeeze else 0.0
                i = (t + half) / (2 * half) * (n - 1)
                L_ = line(k)
                p = L_[int(i)]
                q = r / math.sqrt(1 - short * k) * 0.985
                off = np.array([math.cos(a) * q, math.sin(a) * q, 0]) if axis == "Z" else np.array([0, math.sin(a) * q, math.cos(a) * q])
                rot = Matrix.Rotation(a + math.pi / 2, 4, "Z") if axis == "Z" else Matrix.Rotation(math.pi / 2, 4, "Y") @ Matrix.Rotation(-a + math.pi / 2, 4, "Z")
                return Matrix.Translation(Vector(p + off)) @ rot
            S.move(nu, ride)
            obs.append(nu)
    return obs


def endplate(S, name, at, mat, *, r=0.2, seed=2, frm=(0, -1.2, 1.2), u0=0.0, u1=1.0):
    """Bản vận động: sợi trục toả thành chùm nhánh cúc bám dẹt trên mặt sợi cơ nằm dọc x, tâm `at`, mặt ngoài hướng −y."""
    rnd, at = np.random.RandomState(seed), np.asarray(at, float)
    top = at + np.array([0, -r - 0.035, 0])
    obs = [T.pipe(f"{name}_main", smooth_path([frm, np.asarray(frm) * 0.45 + top * 0.55 + np.array([0.05, -0.10, 0.05]), top + np.array([0.0, -0.05, 0.02]), top], 80, 16), lambda u, a: 0.020 * (1 + 0.55 * (1 - u) ** 2), mat, ring=16, u0=u0, u1=u1 * 0.86)]
    for i in range(9):
        a = i * TAU / 9 + rnd.uniform(-0.25, 0.25)
        ln, pts = rnd.uniform(0.15, 0.27), []
        for q in np.linspace(0, 1, 9):
            x, th = math.cos(a + 0.5 * q * rnd.choice((-1, 1))) * ln * q, math.sin(a) * ln * q / r
            pts.append(at + np.array([x, -math.cos(th) * (r + 0.012 + 0.024 * (1 - q)), math.sin(th) * (r + 0.012)]))
        obs.append(T.pipe(f"{name}_t{i}", smooth_path(pts, 60, 3), lambda u, a_: 0.0115 * (1 - 0.35 * u) * (1 + 0.75 * np.sin(u * 5.5 * math.pi) ** 6 + 0.9 * np.exp(-((u - 0.96) / 0.05) ** 2)), mat, ring=12, u0=u1 * 0.86, u1=u1))
    return inner.join(obs, Q.tagged(name))


# ================================================================ cảm biến trong cơ và gân
def spindle(S, nerve, *, stretch=None, half=0.80):
    """Thoi cơ: vỏ mô liên kết hình thoi xẻ mặt trước, sáu sợi nội thoi phình nhân ở giữa, đầu dây Ia quấn vòng quanh từng sợi rồi chụm về một dây. Trục z."""
    n = 170
    s = np.linspace(-half, half, n)
    pull = stretch or (lambda _g: 0.0)
    root = Q.empty(Q.tagged("spindle"))
    S.move(root, lambda g: Matrix.Diagonal((1 - 0.05 * pull(g), 1 - 0.05 * pull(g), 1 + 0.12 * pull(g), 1)), scale=True)
    cap = R.flesh(Q.tagged("capsule"), (0.58, 0.40, 0.34), (0.93, 0.80, 0.70), scale=16, bump=0.35, dist=0.004, rough=0.28, wet=0.95, sss=0.8, sss_scale=0.05, radius=(1, 0.5, 0.35))
    a = np.linspace(-0.62, math.pi + 0.62, 90)[None]
    ro = (0.055 + 0.150 * np.exp(-(s / 0.40) ** 2))[:, None] * T.bumps(R.rng(3), 0.05)(((s + half) / 2 / half)[:, None], a)
    for q, inn in ((1.0, 0), (1.045, 1)):
        co = np.stack([np.cos(a) * ro * q, np.sin(a) * ro * q, s[:, None] + 0 * a], -1)
        BK.mesh(Q.tagged(f"capsule{inn}"), co, BK.grid_faces(n, 90, False), cap).parent = root
    lip = Q.Kit()
    for j in (0, 89):
        lip.tube([(math.cos(a[0, j]) * ro[i, j] * 1.022, math.sin(a[0, j]) * ro[i, j] * 1.022, s[i]) for i in range(0, n, 3)], 0.0065, cap, n=8)
    lip.ob(Q.tagged("capsule_lip"), root)
    im = fibre_mat(S, "intrafusal", dark=(0.34, 0.040, 0.030), light=(0.80, 0.30, 0.21), pitch=0.022)
    nu = R.flesh(Q.tagged("nuc"), (0.14, 0.05, 0.18), (0.32, 0.15, 0.36), scale=40, bump=0.2, dist=0.002, rough=0.35, wet=0.7, sss_scale=0.01)
    wraps, rnd = [], np.random.RandomState(6)
    for i in range(6):
        th = i * TAU / 6 + 0.3
        rad = (0.024 + 0.066 * np.exp(-(s / 0.42) ** 2)) * (0.45 if i == 0 else 1.0)
        bag = i < 2
        w = lambda u, a_, bag=bag: (0.0165 if bag else 0.0125) * (1 + (0.75 if bag else 0.12) * np.exp(-((u - 0.5) * 2 * half / 0.10) ** 2))   # noqa: E731
        c = np.stack([np.cos(th + 0.5 * s) * rad, np.sin(th + 0.5 * s) * rad - 0.01, s], -1)
        ob = T.pipe(Q.tagged(f"intra{i}"), c, w, im, ring=20, squash=1.0, tone=rnd.rand())
        inner.write(ob, "len", np.repeat(s, 20))
        ob.parent = root
        spots = [(c[n // 2 + q] + rnd.normal(0, 0.006, 3), 0.0085) for q in range(-10, 11, 2 if bag else 3)]
        R.dots(Q.tagged(f"nuclei{i}"), spots, nu, seg=2).parent = root
        t = np.linspace(-0.17, 0.17, 240)                                          # đầu dây quấn vòng, bước vòng không đều như thật
        core = np.stack([np.interp(t, s, c[:, j]) for j in range(3)], -1)
        turn = (6.5 + i % 3) * TAU * (t + 0.17) / 0.34 + 0.5 * np.sin(19 * t + i)
        rr = np.array([w(np.array((q + half) / 2 / half), 0) for q in t]) + 0.0045
        ring = core + np.stack([np.cos(turn) * rr, np.sin(turn) * rr, 0.004 * np.sin(3 * turn)], -1)
        wraps.append(T.pipe(f"wrap{i}", ring, 0.0062, nerve, ring=9, u0=0.0, u1=0.16))
        out = smooth_path([ring[-1], ring[-1] + np.array([0.02, -0.05, 0.05]), (0.115, -0.150, 0.27), (0.170, -0.170, 0.36)], 40, 6)
        wraps.append(T.pipe(f"lead{i}", out, lambda u, a_: 0.0055 + 0.002 * u, nerve, ring=9, u0=0.16, u1=0.34))
    trunk = smooth_path([(0.150, -0.165, 0.32), (0.205, -0.180, 0.44), (0.25, -0.16, 0.70), (0.24, -0.10, 1.05), (0.30, -0.05, 1.7)], 90, 14)
    wraps.append(T.pipe("ia", trunk, lambda u, a_: 0.021 * (1 - 0.35 * np.exp(-(u / 0.06) ** 2)) * (1 - 0.40 * np.exp(-((np.minimum((u * 5) % 1, 1 - (u * 5) % 1)) / 0.05) ** 2)), nerve, ring=18, u0=0.34, u1=1.0))
    inner.join(wraps, Q.tagged("ia")).parent = root
    return root


def golgi(S, nerve, *, pull=None):
    """Cơ quan gân Golgi ở chỗ sợi cơ (trên) nối vào bó collagen của gân (dưới): nhánh dây Ib luồn giữa các dải collagen xoắn. Trục z."""
    root = Q.empty(Q.tagged("golgi"))
    tug = pull or (lambda _g: 0.0)
    S.move(root, lambda g: Matrix.Diagonal((1 - 0.04 * tug(g), 1 - 0.04 * tug(g), 1 + 0.05 * tug(g), 1)), scale=True)
    colm = T._fiber_mat(Q.tagged("collagen"), (0.58, 0.46, 0.38), (0.96, 0.90, 0.82), grain=230, bump=0.75, wet=0.95, sss=0.02)
    mus = fibre_mat(S, "extrafusal", pitch=0.026)
    rnd, n = np.random.RandomState(9), 150
    for i in range(19):
        q, th = math.sqrt((i + 0.4) / 19), i * 2.399
        s = np.linspace(-1.7, 0.42, n)
        crimp = 0.0055 * np.sin(34 * s + th)                                       # gân nghỉ có gợn sóng đều
        tw = th + 0.55 * s
        rad = q * (0.115 + 0.035 * np.exp(-((s - 0.0) / 0.35) ** 2) + 0.17 * BK.sm(s, 0.15, 0.55))
        c = np.stack([np.cos(tw) * rad + crimp, np.sin(tw) * rad, s], -1)
        T.pipe(Q.tagged(f"strand{i}"), c, lambda u, a: 0.030 * (0.92 + 0.10 * np.abs(np.sin(4 * a + 5 * u))) * (1 - 0.35 * u ** 6), colm, ring=30, squash=0.9, tone=rnd.rand()).parent = root
        if i < 13:
            q2 = math.sqrt((i + 0.4) / 13)
            s2 = np.linspace(0.18, 2.3, n)
            rd = q2 * (0.20 + 0.20 * BK.sm(s2, 0.2, 1.0))
            c2 = np.stack([np.cos(th + 0.13) * rd, np.sin(th + 0.13) * rd, s2], -1)
            ob = T.pipe(Q.tagged(f"mus{i}"), c2, lambda u, a: 0.076 * BK.sm(u, -0.02, 0.16) ** 0.7 * (0.97 + 0.03 * np.sin(9 * a)), mus, ring=36, squash=1.0, tone=rnd.rand())
            inner.write(ob, "len", np.repeat(s2, 36))
            ob.parent = root
    obs = []
    for i in range(15):                                                            # nhánh tận Ib len lỏi, dẹt, có nút
        th, z0 = i * 2.399 + 0.6, rnd.uniform(-0.42, 0.10)
        s = np.linspace(0, 1, 70)
        rr = 0.142 + 0.018 * np.sin(9 * s + i) + 0.02 * np.exp(-((z0) / 0.3) ** 2)
        front = -math.pi / 2 + ((th % TAU) / TAU - 0.5) * 3.4
        ph = front * (1 - s ** 1.4) + (-math.pi / 2 + 0.25) * s ** 1.4 + 0.35 * np.sin(6 * s + i) * (1 - s)
        z = z0 + (0.10 - z0) * s ** 1.6 + 0.10 * np.sin(3 * s + i) * (1 - s)
        obs.append(T.pipe(f"ib{i}", np.stack([np.cos(ph) * rr, np.sin(ph) * rr, z], -1), lambda u, a: (0.0052 + 0.0045 * u) * (1 + 0.9 * np.sin(u * 7 * math.pi) ** 8 * (1 - u)), nerve, ring=10, u0=0.0, u1=0.34))
    e = np.array([math.cos(-math.pi / 2 + 0.25) * 0.150, math.sin(-math.pi / 2 + 0.25) * 0.150, 0.10])
    trunk = smooth_path([e, e + np.array([0.05, -0.05, 0.04]), (0.17, -0.22, 0.32), (0.30, -0.24, 0.75), (0.36, -0.16, 1.6)], 90, 12)
    obs.append(T.pipe("ibtrunk", trunk, lambda u, a: 0.022 * (1 - 0.40 * np.exp(-((np.minimum((u * 5) % 1, 1 - (u * 5) % 1)) / 0.05) ** 2)), nerve, ring=18, u0=0.34, u1=1.0))
    inner.join(obs, Q.tagged("ib")).parent = root
    return root


def pack_of(S, name, mat, spots, r, **kw):
    """Nhiều sợi cơ song song: spots = [(x, y)]."""
    out = []
    for i, (x, y) in enumerate(spots):
        out += fibre(S, f"{name}{i}", (x, y, 0), r * (0.92 + 0.16 * ((i * 0.618) % 1)), mat, seed=i + 5, **kw)
    return out


# ================================================================ phong bế thần kinh
def blocked_nerve(S, power, block, *, r=0.17):
    """Dây thần kinh thật (vỏ, bó sợi, mạch nuôi) dọc z; đầu kim bơm thuốc tê loang quanh dây; xung từ bàn chân đi lên tới chỗ thuốc thì tắt. block(khung) 0..1."""
    nm = BK.nerve_mat(S, "trunk", beat=lambda g: g / 30 * 1.55, amp=power, spread=3.2, tail=13.0)
    nt, p = nm.node_tree, nm.node_tree.nodes["Principled BSDF"]
    src = p.inputs["Emission Strength"].links[0].from_socket
    gate = BK.math_(nt, "SUBTRACT", 1.0, BK.math_(nt, "MULTIPLY", BK.value(S, nt, block), BK.math_(nt, "MULTIPLY", BK.math_(nt, "SUBTRACT", BK.attr(nt, "u"), 0.455), 26.0, clamp=True), clamp=True))
    nt.links.new(BK.math_(nt, "MULTIPLY", src, gate), p.inputs["Emission Strength"])
    zs = np.linspace(-1.8, 1.8, 13)
    ob, c = BK.cable("trunk", [(0.03 * math.sin(1.6 * z), 0.02 * math.cos(1.2 * z), z) for z in zs], r, nm, u0=0.0, u1=1.0, strands=11, n=200)
    red = R.flesh(Q.tagged("vasa"), (0.46, 0.014, 0.012), (0.76, 0.055, 0.035), scale=40, bump=0.1, sss_scale=0.01, wet=0.85)
    for i in range(7):                                                             # mạch nuôi bò ngoằn ngoèo trên vỏ dây
        s = np.linspace(-1.7, 1.7, 160)
        an = -math.pi / 2 + (i - 3) * 0.55 + 0.20 * np.sin(4 * s + i) + 0.05 * np.sin(17 * s)
        mid = np.stack([np.interp(s, c[:, 2], c[:, j]) for j in range(3)], -1)
        T.pipe(Q.tagged(f"vasa{i}"), mid + np.stack([np.cos(an) * r * 0.99, np.sin(an) * r * 0.99, 0 * s], -1), 0.0045 + 0.004 * (i % 3 == 0), red, ring=8)
    steel = R.solid(Q.tagged("steel"), (0.80, 0.82, 0.85), rough=0.34, metal=0.85)
    tip, back = Vector((0.13, -0.235, 0.03)), Vector((1.25, -0.95, 1.05))
    d = (back - tip).normalized()
    k = Q.Kit().tube([tip + d * 0.075, back], 0.026, steel, n=32)
    ex, ey = d.orthogonal().normalized(), None
    ey = d.cross(ex)
    ring_ = [(math.cos(q), math.sin(q)) for q in np.linspace(0, TAU, 32, endpoint=False)]
    k.grid([[tip + d * (0.075 - 0.075 * (0.5 - 0.5 * a) * t) + (ex * a + ey * b) * 0.026 for a, b in ring_] for t in (0, 1)], steel, wrap=True)      # mũi vát
    k.grid([[tip + d * (0.075 - 0.075 * (0.5 - 0.5 * a)) + (ex * a + ey * b) * w for a, b in ring_] for w in (0.026, 0.017)], steel, wrap=True)
    k.ob(Q.tagged("needle"))
    fluid = R.solid(Q.tagged("fluid"), (0.55, 0.80, 0.98), rough=0.02, coat=1.0, alpha=0.26, noise=0.0)
    a = np.linspace(0, TAU, 72, endpoint=False)[None]
    z = np.linspace(-0.44, 0.44, 60)[:, None]
    lob = T.bumps(R.rng(21), 0.16, 7)((z + 0.44) / 0.88, a)
    full = np.stack([np.cos(a) * (r * 0.97 + 0.085 * lob * np.sqrt(np.clip(1 - (z / 0.44) ** 2, 0, 1))), np.sin(a) * (r * 0.97 + 0.085 * lob * np.sqrt(np.clip(1 - (z / 0.44) ** 2, 0, 1))), z + 0 * a], -1).reshape(-1, 3)
    drop = np.array([0.10, -0.205, 0.03]) + (full * np.array([0.16, 0.16, 0.10]))
    pool = BK.mesh(Q.tagged("lidocaine"), drop, BK.grid_faces(60, 72), fluid)
    BK.shape(S, pool, "spread", full, block)
    pool.visible_shadow = False
    return ob
