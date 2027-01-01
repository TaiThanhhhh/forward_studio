"""Phim `skater` — trong cơ thể: tai trong đúng giải phẫu (ba ống bán khuyên vuông góc nhau, mỗi ống một bóng phình, ốc tai hai vòng rưỡi, tiền đình, dây thần kinh) và bên trong một bóng ampulla (cupula dạng gel trên mào tế bào lông) cho C03; các sợi cơ vân co lại cho C10."""
import math

import body_kit as BK
import neuro_kit as NK
import numpy as np
import props as Q
import rig as R
from mathutils import Matrix, Vector

FPS = 30


def st(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def _lights(at=(0, 0, 0), k=1.0):
    x, y, z = at
    BK.lamp((x - 0.95, y - 1.45, z + 0.95), at, 46 * k, (1.0, 0.86, 0.72), 0.9)
    BK.lamp((x + 1.15, y + 0.35, z + 0.75), at, 46 * k, (0.50, 0.70, 1.0), 0.9)
    BK.lamp((x + 0.75, y - 1.35, z - 0.70), at, 11 * k, (1.0, 0.52, 0.38), 1.0)


def _path(a, b, normal, bow, n=40):
    """Cung tròn gần 2/3 vòng nối hai chân a, b, phồng về hướng bow, nằm trong mặt phẳng có pháp tuyến normal."""
    a, b = Vector(a), Vector(b)
    mid, half = (a + b) / 2, (b - a).length / 2
    ex = (b - a).normalized()
    ey = Vector(normal).normalized().cross(ex).normalized()
    ey = ey if ey.dot(Vector(bow)) > 0 else -ey
    out, r = [], half / math.sin(math.radians(62))
    c = mid + ey * r * math.cos(math.radians(62))
    for i in range(n):
        t = math.radians(-152 - 236 * i / (n - 1))
        out.append(c + ex * math.cos(t) * r + ey * math.sin(t) * r)
    return out


# ba ống bán khuyên: chân có bóng phình (ampulla) → chân trơn; ống trước và ống sau dùng chung một chân (crus commune)
CRUS = Vector((-0.10, 0.10, 0.30))
AMP = {"sup": Vector((0.20, -0.06, 0.16)), "lat": Vector((0.15, -0.20, 0.06)), "pos": Vector((-0.16, 0.10, -0.16))}
CANALS = {
    "sup": _path(AMP["sup"], CRUS, (0.35, 0.94, 0.0), (0.1, 0.0, 1.0)),
    "lat": _path(AMP["lat"], (-0.12, 0.12, 0.05), (0.10, -0.30, 1.0), (-0.75, -0.65, -0.1)),
    "pos": _path(AMP["pos"], CRUS, (0.62, -0.78, 0.0), (-0.75, -0.6, 0.05)),
}


def _membrane(name, dark, light, alpha):
    m = R.flesh(Q.tagged(name), dark, light, scale=9, bump=0.18, dist=0.006, rough=0.22, wet=0.95, sss=0.8, sss_scale=0.05, radius=(1.0, 0.62, 0.42))
    p = m.node_tree.nodes["Principled BSDF"]
    if alpha < 1:
        nt = m.node_tree
        lw = nt.nodes.new("ShaderNodeLayerWeight")
        lw.inputs["Blend"].default_value = 0.42
        nt.links.new(BK.math_(nt, "ADD", alpha, BK.math_(nt, "MULTIPLY", lw.outputs["Facing"], 1 - alpha), clamp=True), p.inputs["Alpha"])
    return m


def _spiral(turns=2.6, n=150):
    """Ốc tai: đường xoắn hai vòng rưỡi, thắt nhỏ và nhô cao dần về đỉnh; trục ốc hơi hướng ra trước."""
    out, rad = [], []
    turn = Matrix.Rotation(math.radians(-68), 3, "X") @ Matrix.Rotation(math.radians(20), 3, "Y")
    for i in range(n):
        u = i / (n - 1)
        a = math.tau * turns * u + 2.2
        r = 0.255 * (1 - u) ** 0.85 + 0.022
        out.append(Vector((0.30, -0.10, -0.30)) + turn @ Vector((r * math.cos(a), r * math.sin(a), 0.24 * u)))
        rad.append(0.088 * (1 - 0.62 * u))
    return out, rad


def c03ear(S):
    """Toàn bộ tai trong nằm trong xương thái dương: ba ống bán khuyên, tiền đình, ốc tai, dây thần kinh; dịch bên trong đang xoáy."""
    S.track("ear_mid", lambda _g: Vector((0.02, 0.0, 0.03)))
    S.track("ampulla", lambda _g: AMP["lat"])
    f0 = S.f("C03", "inner")
    if S.ghost:
        return
    BK.dark(S, (0.014, 0.010, 0.012), exposure=0.05)
    body = _membrane("labyrinth", (0.74, 0.47, 0.38), (0.98, 0.83, 0.70), 0.42)
    k = Q.Kit()
    for nm, pts in CANALS.items():
        k.tube(pts, 0.040, body, n=20, res=3)
        k.ball(pts[0].lerp(pts[2], 0.6), 0.078, body, 26, (1.0, 1.0, 1.0))
        del nm
    k.ball((0.0, 0.0, 0.05), 0.150, body, 30, (1.30, 0.95, 1.0)).ball((0.10, -0.04, -0.10), 0.115, body, 28)   # utricle và saccule
    k.tube([CRUS, (-0.08, 0.06, 0.16), (-0.02, 0.0, 0.06)], 0.050, body, n=20)
    k.tube([(-0.12, 0.12, 0.05), (-0.06, 0.05, 0.05)], 0.044, body, n=18)
    pts, rad = _spiral()
    k.tube([(0.10, -0.04, -0.12), (0.12, -0.05, -0.20), pts[0]], 0.080, body, n=20)
    k.tube(pts, 0.088, body, n=22, radii=[q / 0.088 for q in rad])
    lab = BK.blend("labyrinth", k, body, voxel=0.0085, soft=7)
    lab.visible_shadow = False
    # dịch trong ống: những hạt keo nhỏ trôi thành dòng, chậm dần
    mote = R.solid(Q.tagged("lymph"), (0.55, 0.80, 0.98), rough=0.12, coat=1.0, glow=0.55)
    seed = R.rng(3)
    ball = Q.shared("lymph_dot", lambda n: Q.Kit().ball((0, 0, 0), 1.0, mote, 12).mesh(n))
    for nm, path in CANALS.items():
        for i in range(30):
            ph, off = i / 30 + seed.uniform(-0.01, 0.01), Vector([seed.uniform(-0.017, 0.017) for _ in range(3)])
            ob = Q.put(f"lymph_{nm}{i}", ball)
            size = seed.uniform(0.0045, 0.0085)

            def go(g, ph=ph, off=off, path=path, size=size, nm=nm):
                u = (ph + (g - f0) / FPS * {"lat": 0.55, "sup": 0.22, "pos": 0.18}[nm]) % 1.0
                i0 = min(len(path) - 2, int(u * (len(path) - 1)))
                p = path[i0].lerp(path[i0 + 1], u * (len(path) - 1) - i0)
                return Matrix.Translation(p + off) @ Matrix.Scale(size * st(u / 0.05) * st((1 - u) / 0.05) + 1e-5, 4)
            S.move(ob, go, scale=True)
    # dây thần kinh tiền đình – ốc tai: nhánh từ từng bóng phình và từ trục ốc tai gom lại
    nerve = BK.nerve_mat(S, "vest", beat=lambda g: (g - f0) / FPS * 3.2, amp=lambda _g: 2.2, idle=0.02)
    hub = Vector((0.36, 0.30, 0.06))
    for i, (nm, a) in enumerate(AMP.items()):
        BK.cable(Q.tagged(f"n_{nm}"), [a + Vector((0.02, 0.06, -0.03)), a.lerp(hub, 0.5) + Vector((0.04, 0.06, 0.02 * i)), hub], 0.018, nerve, u0=0.05, u1=0.6, strands=5, seed=i)
    BK.cable(Q.tagged("n_coch"), [Vector((0.30, -0.02, -0.28)), Vector((0.36, 0.16, -0.14)), hub], 0.030, nerve, u0=0.05, u1=0.6, strands=7, seed=8)
    BK.cable(Q.tagged("n_main"), [hub, Vector((0.62, 0.44, 0.10)), Vector((1.10, 0.60, 0.05))], 0.055, nerve, u0=0.6, u1=1.0, strands=11, seed=9)
    _petrous()
    _lights((0, -0.05, 0), 0.8)
    BK.lamp((0.0, 0.55, 0.15), (0.0, 0.0, 0.0), 5, (1.0, 0.62, 0.40), 0.5)


def _petrous():
    """Xương thái dương cắt mở quanh tai trong: vách xương đặc nhẵn sát mê đạo, phía ngoài là xương xốp có hốc."""
    m = R.flesh(Q.tagged("petrous"), (0.36, 0.25, 0.17), (0.74, 0.60, 0.44), scale=7, bump=0.9, dist=0.030, rough=0.62, wet=0.25, sss=0.35, sss_scale=0.03, radius=(1, 0.6, 0.35))
    th, r = np.linspace(0, math.tau, 220, endpoint=False), np.linspace(0, 1, 70)
    T, U = np.meshgrid(th, r)
    edge = 0.74 + 0.05 * np.sin(3 * T + 0.6) + 0.035 * np.sin(5 * T + 2.0)
    rad = edge * U ** 0.55 * (U < 0.62) / 0.62 ** 0.55 + (edge + (U - 0.62) / 0.38 * 1.9) * (U >= 0.62)
    dep = np.where(U < 0.62, 0.62 - 0.72 * (U / 0.62) ** 3.0, -0.10 - 0.10 * (U - 0.62))
    X, Z = rad * np.cos(T), rad * np.sin(T) * 1.12
    from places_kit import fbm  # noqa: PLC0415
    rough = fbm(X * 7, Z * 7, 5, 4) - 0.5
    cells = np.clip(fbm(X * 11 + 4, Z * 11, 9, 3) - 0.52, 0, 1) * 3.2
    dep = dep + 0.05 * rough + np.where(U >= 0.66, 0.30 * cells, 0.0)
    BK.mesh(Q.tagged("petrous"), np.stack([X, dep, Z], -1), BK.grid_faces(70, 220), m)


def c03cup(S):
    """Bên trong bóng ampulla xẻ dọc: dịch đẩy lá gel cupula cong đi, kéo lông của tế bào lông; ở "adapt" lá gel bớt cong, tín hiệu thần kinh thưa và mờ đi."""
    f0, adapt, end = S.f("C03", "to"), S.f("C03", "adapt"), S.f("C03", 1.0)
    S.track("cup", lambda _g: Vector((0.02, 0.10, 0.0)))
    if S.ghost:
        return
    BK.dark(S, (0.014, 0.008, 0.010), exposure=0.05)
    calm = lambda g: st((g - adapt - 2) / max(6.0, end - adapt - 4))   # noqa: E731
    bend = lambda g: (0.25 + 0.75 * st((g - f0 + 8) / 12.0)) * (1 - 0.62 * calm(g)) + 0.05 * math.sin(g * 0.5)   # noqa: E731
    wall_in = BK.lumen_mat("amp_in", (0.62, 0.30, 0.25), (0.95, 0.70, 0.58), cell=15, bump=0.35, dist=0.004)
    rim = _membrane("amp_rim", (0.78, 0.46, 0.38), (0.98, 0.80, 0.70), 1.0)
    rad = lambda z: 0.24 + 0.36 * math.exp(-(z / 0.42) ** 4)   # noqa: E731
    BK.split_vein("ampulla", rad, -1.5, 1.5, wall_in, rim, rim, thick=0.045, open_=0.05, n=200, ring=80)
    # mào (crista): gờ mô mang tế bào lông, nhô từ vách trái
    crest = R.flesh(Q.tagged("crista"), (0.52, 0.16, 0.15), (0.88, 0.48, 0.42), scale=14, bump=0.35, dist=0.005, rough=0.36, wet=0.7, sss_scale=0.03)
    ys, t = np.linspace(-0.03, 0.50, 40), np.linspace(-1, 1, 60)
    prof = lambda q, y: (-0.60 + 0.30 * math.exp(-(q / 0.42) ** 2) * (0.92 - 0.55 * y ** 2) + 0.05 * y * y, q * 0.52)   # noqa: E731
    BK.mesh(Q.tagged("crista"), np.array([[(prof(q, y)[0], y, prof(q, y)[1]) for q in t] for y in ys]), BK.grid_faces(40, 60, False), crest)
    lid = [(prof(q, -0.03)[0], -0.03, prof(q, -0.03)[1]) for q in t]
    BK.mesh(Q.tagged("crista_cut"), np.array([lid, [(-0.62, -0.03, q[2]) for q in lid]]), BK.grid_faces(2, 60, False), crest)
    # tế bào lông xếp hàng trên mặt cắt của mào, mỗi tế bào một nhân và một chùm lông cắm vào gel
    cell = R.flesh(Q.tagged("haircell"), (0.66, 0.34, 0.16), (0.98, 0.74, 0.42), scale=26, bump=0.2, dist=0.003, rough=0.32, wet=0.8, sss_scale=0.02)
    nuc = R.flesh(Q.tagged("hairnuc"), (0.20, 0.10, 0.30), (0.46, 0.30, 0.58), scale=30, bump=0.2, dist=0.002, rough=0.35, wet=0.7, sss_scale=0.01)
    fuzz = R.solid(Q.tagged("cilia"), (0.96, 0.88, 0.70), rough=0.35, coat=0.4, glow=0.10)
    k, roots = Q.Kit(), []
    for row in range(5):
        for i in range(13):
            q = -0.36 + 0.72 * i / 12 + (0.03 if row % 2 else 0)
            y = -0.045 + 0.085 * row
            x, z = prof(q, y)
            x2, z2 = prof(q + 0.01, y)
            nn = Vector((z2 - z, 0, -(x2 - x))).normalized()
            p = Vector((x, y, z))
            k.ball(p + nn * 0.018, 0.021, cell, 14, (1.0, 1.0, 1.0)).tube([p - nn * 0.045, p + nn * 0.012, p + nn * 0.034], 0.019, cell, n=12, radii=[0.75, 1.1, 0.8])
            if row == 0:
                k.ball(p - nn * 0.016 + Vector((0, -0.012, 0)), 0.0105, nuc, 12)
            roots.append((p + nn * 0.034, nn, i, row))
    k.ob(Q.tagged("haircells"))
    push = lambda x: math.sin(math.pi * min(1.0, max(0.0, (x + 0.36) / 0.94))) ** 0.8   # noqa: E731  gel dính hai đầu: giữa cong nhiều nhất
    amp = 0.27
    n_, co0, co1, fc = 9, [], [], []
    for p, nn, i, row in roots:                                                   # chùm lông: 5 sợi dài ngắn bậc thang
        for j in range(5):
            ln = 0.17 + 0.035 * j
            s = np.linspace(0, 1, n_)
            base = np.array(p) + np.array([0, 0.004 * (j % 2), (j - 2) * 0.0055])
            way = np.array(nn) * 0.45 + np.array([0.75, 0, 0])
            way /= np.linalg.norm(way)
            line = base + s[:, None] * way * ln
            off = np.array([push(q[0]) * amp * u for q, u in zip(line, s ** 0.8, strict=True)])
            a = len(co0) * n_ * 5
            for bag, ln2 in ((co0, line), (co1, line + np.stack([0 * off, 0 * off, off], -1))):
                w = np.linspace(0, math.tau, 5, endpoint=False)
                r = 0.0021 * (1 - 0.5 * s)
                bag.append(np.stack([ln2[:, None, 0] + 0 * w, ln2[:, None, 1] + np.cos(w) * r[:, None], ln2[:, None, 2] + np.sin(w) * r[:, None]], -1).reshape(-1, 3))
            fc += [tuple(a + v for v in f) for f in BK.grid_faces(n_, 5)]
        del i, row
    ob = BK.mesh(Q.tagged("ciliae"), np.concatenate(co0), fc, fuzz)
    BK.shape(S, ob, "bend", np.concatenate(co1), bend)
    # cupula: lá gel trong bắc ngang lòng bóng, từ mào tới vách đối diện
    gel = R.solid(Q.tagged("cupula"), (1.0, 0.86, 0.66), rough=0.10, trans=0.90, ior=1.20, coat=0.6)
    u, w = np.linspace(0, 1, 46), np.linspace(0, math.tau, 48, endpoint=False)
    U, W = np.meshgrid(u, w, indexing="ij")
    X = -0.30 + 0.875 * U
    thick = 0.135 * (1 - 0.35 * U) + 0.10 * (1 - U) ** 4
    Y = 0.215 + np.sign(np.cos(W)) * np.abs(np.cos(W)) ** 0.5 * 0.255
    Z = np.sign(np.sin(W)) * np.abs(np.sin(W)) ** 0.7 * thick
    c0 = np.stack([X, Y, Z], -1).reshape(-1, 3)
    c1 = c0.copy()
    c1[:, 2] += np.array([push(q) for q in c0[:, 0]]) * amp
    ends = [tuple(range(48)), tuple(range(45 * 48, 46 * 48))]
    g_ = BK.mesh(Q.tagged("cupula"), c0, [*BK.grid_faces(46, 48), *ends], gel)
    BK.shape(S, g_, "bend", c1, bend)
    g_.visible_shadow = False
    # dịch endolymph: hạt li ti trôi lên, ép vào lá gel rồi chậm lại
    mote = R.solid(Q.tagged("lymph2"), (0.62, 0.84, 1.0), rough=0.1, coat=1.0, glow=0.35)
    dot, rnd = Q.shared("lymph_dot2", lambda n: Q.Kit().ball((0, 0, 0), 1.0, mote, 12).mesh(n)), R.rng(6)
    for i in range(110):
        z0, a, q, size = rnd.uniform(-1.5, -0.16), rnd.uniform(0.0, math.pi), rnd.uniform(0.1, 0.92), rnd.uniform(0.0045, 0.0105)

        def go(g, z0=z0, a=a, q=q, size=size):
            z = z0 + 0.34 * bend(g) * st((z0 + 1.5) / 0.5) + 0.02 * math.sin(g * 0.06 + a * 7)
            r = rad(z) * q * 0.94
            return Matrix.Translation((math.cos(a) * r, 0.02 + math.sin(a) * r, z)) @ Matrix.Scale(size, 4)
        S.move(Q.put(f"lymph{i}", dot), go, scale=True)
        up = Q.put(f"lymphb{i}", dot)
        S.move(up, lambda g, z0=z0, a=a, q=q, size=size: Matrix.Translation((math.cos(a) * rad(-z0) * q * 0.92, 0.02 + math.sin(a) * rad(-z0) * q * 0.92, -z0 + 0.26 * bend(g))) @ Matrix.Scale(size, 4), scale=True)
    # sợi thần kinh từ chân tế bào lông gom thành bó xuyên vách ra ngoài; xung thưa và mờ dần khi quen
    beat = BK.count(lambda g: 60 * (6.0 - 4.6 * calm(g)), f0 - 6)
    nm = BK.nerve_mat(S, "cupnerve", beat=beat, amp=lambda g: 3.2 * (1 - 0.86 * calm(g)), idle=0.02)
    for i in range(11):
        q = -0.32 + 0.64 * i / 10
        x, z = prof(q, -0.03)
        BK.cable(Q.tagged(f"cn{i}"), [Vector((x - 0.05, -0.050, z)), Vector((x - 0.14, -0.055, z * 0.72)), Vector((-0.62, -0.060, z * 0.38)), Vector((-0.86, -0.05, z * 0.20 - 0.02)), Vector((-1.25, 0.0, -0.10 + 0.02 * i / 10))], 0.0085, nm, u0=0.0, u1=1.0, strands=3, seed=i, n=60)
    BK.bed(S, y=0.95, z=(-1.6, 1.6), wide=1.7, seed=4, fat=0, webs=0)
    _lights((0, 0, 0), 0.9)


def c10muscle(S):
    """Bên trong cơ ngực và vai: bó sợi cơ vân thật co ngắn, phình ra, run lên khi kéo cánh tay vào ngược với lực muốn văng ra."""
    f0, f1 = S.f("C10", "because"), S.f("C10", "want")
    S.track("muscle_mid", lambda _g: Vector((0.0, 0.0, 0.0)))
    if S.ghost:
        return
    BK.dark(S, (0.014, 0.006, 0.005), exposure=0.05)
    pull = lambda g: 0.12 + 0.88 * st((g - f0 + 4) / max(1.0, f1 - f0)) + 0.045 * math.sin(g * 2.1) * st((g - f0 - 6) / 10.0)   # noqa: E731
    mat = NK.fibre_mat(S, "pullfib", pitch=0.036, dark=(0.20, 0.017, 0.014), light=(0.58, 0.150, 0.105))
    rows = [(0.02, z) for z in (-0.60, -0.30, 0.0, 0.30, 0.60)] + [(0.27, z) for z in (-0.75, -0.45, -0.15, 0.15, 0.45, 0.75)] + [(0.52, z) for z in (-0.60, -0.30, 0.0, 0.30, 0.60)]
    for i, (y, z) in enumerate(rows):
        NK.fibre(S, f"pf{i}_", (0.0, y, z), 0.150 * (0.94 + 0.12 * ((i * 0.618) % 1)), mat, half=1.7, axis="X", squeeze=lambda g, i=i: max(0.0, min(1.0, pull(g + (i % 3) - 1))), short=0.26, seed=30 + i, nuclei=6 if i < 5 else 0)
    cap = R.flesh(Q.tagged("capil"), (0.40, 0.030, 0.030), (0.74, 0.14, 0.11), scale=20, bump=0.2, dist=0.003, rough=0.3, wet=0.8, sss_scale=0.02)
    for i, z in enumerate((-0.46, -0.15, 0.15, 0.45)):                               # mao mạch luồn giữa các sợi
        Q.Kit().tube([(x, -0.085 + 0.018 * math.sin(3 * x + i), z + 0.022 * math.sin(5 * x + 2 * i)) for x in np.linspace(-1.7, 1.7, 30)], 0.017, cap, n=12).ob(Q.tagged(f"cap{i}"))
    _lights((0, 0, 0), 1.0)


STAGES = {f.__name__: f for f in (c03ear, c03cup, c10muscle)}
