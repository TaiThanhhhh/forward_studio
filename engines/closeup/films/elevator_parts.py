"""Phim `elevator` — đồ vật dựng đúng hình thật: bảng số tầng bảy vạch, cà phê không trọng lượng, cáp thép bện, hạt xốp nhỏ, trứng vỡ, máy bay B-25, tòa Empire State, đệm khí."""
import math

import body_kit as BK
import numpy as np
import props as Q
import rig as R
from mathutils import Matrix, Vector
from props import Kit, col, empty, glow, grain

FPS = 30.0
SEG = {0: "abcdef", 1: "bc", 2: "abged", 3: "abgcd", 4: "fgbc", 5: "afgcd", 6: "afgedc", 7: "abc", 8: "abcdefg", 9: "abcdfg"}


def st(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def floor_display(S, pos, yaw=0.0, fn=None, name="floor_display"):
    """Màn hình số tầng: hai chữ số bảy vạch đỏ cam đọc được ngay, mũi tên chỉ xuống chạy."""
    root = empty(name, pos)
    root.rotation_mode, root.rotation_euler = "XYZ", (0, 0, yaw)
    Kit().box((0.36, 0.035, 0.15), (0, 0, 0), col("disp_case", (0.06, 0.065, 0.072), rough=0.28, metal=0.9), 0.008).box((0.32, 0.006, 0.12), (0, 0.018, 0), col("disp_glass", (0.004, 0.005, 0.007), rough=0.08, coat=1.0), 0.002).ob(f"{name}_body", root)
    w, h, t = 0.021, 0.036, 0.0046                                                 # nửa bề ngang, nửa cao một ô, nửa bề dày vạch
    at = {"a": (0, h, 0), "g": (0, 0, 0), "d": (0, -h, 0), "f": (-w, h / 2, 1), "b": (w, h / 2, 1), "e": (-w, -h / 2, 1), "c": (w, -h / 2, 1)}
    for d, x0 in ((10, 0.020), (1, 0.084)):                                        # nhìn từ mặt trước (+y cục bộ) thì +x cục bộ nằm bên trái
        for q, (x, z, up) in at.items():
            m = col(f"{name}_{d}{q}", (1.0, 0.30, 0.05), glow=9.0)
            ln = (h if up else 2 * w) / 2 - 0.0028
            p = [(-ln, 0), (-ln + t, t), (ln - t, t), (ln, 0), (ln - t, -t), (-ln + t, -t)]
            Kit().add([(-(x0 + x + (b if up else a)), 0.0225, z + (a if up else b)) for a, b in p], [tuple(range(6))], m, False).ob(f"{name}_{d}{q}", root)
            S.value(glow(m), "default_value", lambda g, d=d, q=q: 9.0 if (n := int(fn(g))) >= d % 10 * 0 + (10 if d == 10 else 0) and q in SEG[n // d % 10] else 0.04)
    for i in range(3):                                                             # ba mũi tên xuống, sáng lần lượt
        m = col(f"{name}_ar{i}", (1.0, 0.30, 0.05), glow=6.0)
        z = 0.030 - 0.026 * i
        Kit().tube([(0.082 + 0.024, 0.023, z + 0.010), (0.082, 0.023, z - 0.010), (0.082 - 0.024, 0.023, z + 0.010)], 0.0042, m, n=8).ob(f"{name}_ar{i}", root)
        S.value(glow(m), "default_value", lambda g, i=i: 9.0 if int(g / 4) % 3 == i else 0.5)
    return root


# ================================================================ cà phê bay
def coffee(S, at, start, mouth, name="coffee"):
    """Cà phê thoát khỏi cốc: một khối chất lỏng rung lượn như gel, sợi thắt nối về miệng cốc rồi đứt thành giọt, giọt nhỏ bay kèm. at(g) = tâm khối, mouth(g) = miệng cốc."""
    m = Q.mat("coffee_zero", lambda n: _coffee_mat(n))
    u, v = np.linspace(0.03, math.pi - 0.03, 48), np.linspace(0, math.tau, 80, endpoint=False)
    U, V = np.meshgrid(u, v, indexing="ij")
    d = np.stack([np.sin(U) * np.cos(V), np.sin(U) * np.sin(V), np.cos(U)], -1).reshape(-1, 3)
    wave = lambda a, b, c, k: np.sin(k * d @ np.array(a) + b) * np.cos(k * d @ np.array(c) + 1.3 * b)   # noqa: E731
    base = 1 + 0.10 * wave((1, 0.3, 0.5), 0.7, (0.2, 1, -0.4), 1.9) + 0.05 * wave((0.2, 1, 0.3), 2.0, (1, -0.2, 0.7), 3.1)
    ends = [tuple(range(80)), tuple(range(47 * 80, 48 * 80))]
    ob = BK.mesh(Q.tagged(name), d * base[:, None], [*BK.grid_faces(48, 80), *ends], m)
    for i, (a, c, k, f) in enumerate((((1, 0, 0), (0, 0, 1), 1.6, 5.1), ((0, 1, 0.4), (1, 0, 0.3), 2.2, 7.3), ((0.4, 0.2, 1), (0, 1, 0), 3.0, 9.4))):
        BK.shape(S, ob, f"w{i}", d * (base + (0.30, 0.21, 0.13)[i] * wave(a, i, c, k))[:, None], lambda g, i=i, f=f: 0.5 + 0.5 * math.sin((g - start) / FPS * f + i))
    grow = lambda g: 0.0075 + 0.0215 * st((g - start) / 22.0)   # noqa: E731
    S.move(ob, lambda g: Matrix.Translation(at(g)) @ Matrix.Rotation(0.5 * math.sin((g - start) * 0.035), 4, "Y") @ Matrix.Diagonal((grow(g), grow(g), grow(g) * (1 + 0.55 * math.exp(-max(0, g - start) / 9.0)), 1)), scale=True)
    rnd = R.rng(12)
    ball = Q.shared("coffee_drop", lambda n: Kit().ball((0, 0, 0), 1.0, m, 22).mesh(n))
    for i in range(13):                                                            # giọt: chuỗi hạt từ sợi vừa đứt + giọt lang thang
        r, ph, side = rnd.uniform(0.0022, 0.0078) if i > 2 else 0.0095 - 0.002 * i, rnd.uniform(0, math.tau), Vector([rnd.uniform(-1, 1) for _ in range(3)])
        k = (i + 0.5) / 13

        def go(g, r=r, ph=ph, side=side, k=k):
            t = max(0.0, g - start - 6 - 14 * k)
            a, b = mouth(g), at(g)
            p = a.lerp(b, k * 0.80 * st((g - start) / 18.0)) + side * (0.0012 * t ** 0.9)
            wob = 1 + 0.10 * math.sin(g * 0.5 + ph)
            return Matrix.Translation(p) @ Matrix.Diagonal((r * wob, r, r / wob, 1)) @ Matrix.Scale(st((g - start - 3) / 6.0) + 1e-4, 4)
        S.move(Q.put(f"{name}_d{i}", ball), go, scale=True)
    return ob


def _coffee_mat(n):
    m = R.solid(n, (0.030, 0.011, 0.004), rough=0.03, coat=1.0)
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Subsurface Weight"].default_value, p.inputs["Subsurface Scale"].default_value = 0.25, 0.010
    p.inputs["Subsurface Radius"].default_value = (1.0, 0.36, 0.10)
    return m


# ================================================================ cáp thép
def wire_mat():
    return Q.mat("rope_wire", lambda n: R.solid(n, (0.30, 0.30, 0.295), rough=0.36, metal=0.60))


def rope(name, pts, r, *, strands=6, wires=6, pitch=None, mat=None, n=None):
    """Cáp thép bện thật: `strands` tao xoắn quanh lõi, mỗi tao `wires` sợi con xoắn ngược lại. pts = đường tâm."""
    mat, pts = mat or wire_mat(), [Vector(p) for p in pts]
    pitch = pitch or r * 13
    ln = [0.0]
    for a, b in zip(pts, pts[1:], strict=False):
        ln.append(ln[-1] + (b - a).length)
    n = n or max(40, int(ln[-1] / pitch * 20))
    T = np.linspace(0, ln[-1], n)
    P = np.stack([np.interp(T, ln, [p[i] for p in pts]) for i in range(3)], -1)
    d = np.gradient(P, axis=0)
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    e = np.zeros_like(d)
    x = np.cross(d[0], (0.31, 0.77, 0.55))
    for i in range(n):                                                             # khung trượt song song: không bị vặn đột ngột
        x = x - d[i] * (x @ d[i])
        x /= np.linalg.norm(x)
        e[i] = x
    f = np.cross(d, e)
    R1, r1 = r * 0.64, r * 0.36
    vs, fs, ring = [], [], np.linspace(0, math.tau, 6, endpoint=False)
    rows = [(None, 0.0, r * 0.32)] + [(s, w, r1 * 0.40) for s in range(strands) for w in range(wires)]
    for s, w, rw in rows:
        c = P.copy()
        if s is not None:
            a = math.tau * (s / strands + T / pitch)
            u = np.cos(a)[:, None] * e + np.sin(a)[:, None] * f
            v = -np.sin(a)[:, None] * e + np.cos(a)[:, None] * f
            b = math.tau * (w / wires - T / (pitch * 0.42))
            c = P + u * R1 + (np.cos(b)[:, None] * u + np.sin(b)[:, None] * (0.55 * v + 0.55 * d)) * r1 * 0.62
        tan = np.gradient(c, axis=0)
        tan /= np.linalg.norm(tan, axis=1, keepdims=True)
        p1 = np.cross(tan, e + 0.013 * f)
        p1 /= np.linalg.norm(p1, axis=1, keepdims=True)
        p2 = np.cross(tan, p1)
        k = len(vs) * n * 6
        vs.append((c[:, None] + (np.cos(ring)[None, :, None] * p1[:, None] + np.sin(ring)[None, :, None] * p2[:, None]) * rw).reshape(-1, 3))
        fs += [tuple(k + q for q in fc) for fc in BK.grid_faces(n, 6)]
    return BK.mesh(Q.tagged(name), np.concatenate(vs), fs, mat)


def snapping(S, name, x, y, z, r, cut, *, up=1.8, down=1.6, seed=0):
    """Một sợi cáp căng rồi đứt ở độ cao z: các tao bung ra từng tao một, hai đầu giật ra xa, đầu tao xoè cong như chổi."""
    rnd = R.rng(40 + seed)
    m = wire_mat()
    for sg, far in ((1, up), (-1, down)):
        co0, co1, fc = [], [], []
        N, ring = 46, np.linspace(0, math.tau, 7, endpoint=False)
        T = np.linspace(0, 1, N) ** 1.6                                            # dày điểm ở gần chỗ đứt
        for s in range(6):
            for w in range(6):
                a = math.tau * s / 6 + sg * T * far / (r * 13) * math.tau
                b = math.tau * w / 6 - sg * T * far / (r * 5.5) * math.tau
                rad = np.stack([np.cos(a), np.sin(a), 0 * a], -1)
                tn = np.stack([-np.sin(a), np.cos(a), 0 * a], -1)
                c = rad * r * 0.64 + (np.cos(b)[:, None] * rad + np.sin(b)[:, None] * tn) * r * 0.24
                c[:, 2] = sg * T * far
                open_ = np.clip(1 - T * far / (r * rnd.uniform(7, 13)), 0, 1)      # tao xoè: càng gần đầu đứt càng cong ra
                way = np.array([math.cos(math.tau * s / 6 + 0.3 * w), math.sin(math.tau * s / 6 + 0.3 * w), 0])
                bent = c + way[None] * (open_ ** 1.7 * r * rnd.uniform(1.8, 4.2))[:, None]
                bent[:, 2] += sg * open_ ** 2 * r * rnd.uniform(0.5, 3.0)
                k = len(co0) * N * 7
                for bag, q in ((co0, c), (co1, bent)):
                    bag.append((q[:, None] + np.stack([np.cos(ring), np.sin(ring), 0 * ring], -1)[None] * r * 0.125).reshape(-1, 3))
                fc += [tuple(k + i for i in f) for f in BK.grid_faces(N, 7)]
        ob = BK.mesh(Q.tagged(f"{name}_{'up' if sg > 0 else 'dn'}"), np.concatenate(co0), fc, m)
        BK.shape(S, ob, "fray", np.concatenate(co1), lambda g: st((g - cut + 7) / 9.0) * 0.35 + 0.65 * st((g - cut) / 3.0))

        def go(g, sg=sg):
            t = max(0.0, g - cut)
            pull = 0.15 * (1 - math.exp(-t / 3.0)) if sg > 0 else -0.11 * (1 - math.exp(-t / 3.0)) - 0.0008 * t * t
            hum = 0.0020 * math.sin(g * 0.42 + seed) * (1 if t <= 0 else 0)
            whip = math.radians(11 * math.sin(t * 0.55) * math.exp(-t / 16.0)) * (1 if seed % 2 else -1)
            far_ = Vector((0, 0, up if sg > 0 else -down))
            return Matrix.Translation((x + hum, y, z + pull)) @ Matrix.Translation(far_) @ Matrix.Rotation(whip, 4, "Y") @ Matrix.Translation(-far_)
        S.move(ob, go)


# ================================================================ hạt xốp
def bead_mat():
    return Q.mat("eps_bead", lambda n: R.solid(n, (0.90, 0.91, 0.92), rough=0.45, coat=0.15))


def balls(name, pts, rad, mat, n=8):
    """Rất nhiều viên cầu nhỏ trong một lưới duy nhất. pts (k, 3), rad (k,)."""
    u, v = np.linspace(0, math.pi, n), np.linspace(0, math.tau, 2 * n - 2, endpoint=False)
    U, V = np.meshgrid(u, v, indexing="ij")
    b = np.stack([np.sin(U) * np.cos(V), np.sin(U) * np.sin(V), np.cos(U)], -1).reshape(-1, 3)
    f = np.array(BK.grid_faces(n, 2 * n - 2))
    pts, rad = np.asarray(pts, float), np.asarray(rad, float)
    co = (pts[:, None] + b[None] * rad[:, None, None]).reshape(-1, 3)
    return BK.mesh(name, co, (f[None] + (np.arange(len(pts)) * len(b))[:, None, None]).reshape(-1, 4).tolist(), mat)


def spray(S, at, f0, *, n=620, r=0.62, seed=5):
    """Hạt xốp nhỏ bắn tung quanh mũi khoang khi nó lún vào thùng: hạt bay chậm lại vì rất nhẹ, rồi rơi lả tả."""
    rnd = R.rng(seed)
    kinds = [Q.shared(f"eps{i}", lambda nm, i=i: Kit().ball((0, 0, 0), 0.0115 + 0.0025 * i, bead_mat(), 10).mesh(nm)) for i in range(3)]
    for i in range(n):
        a, v, vz, t0 = rnd.uniform(0, math.tau), abs(rnd.gauss(0, 1)) * 1.25 + 0.15, rnd.uniform(0.8, 4.6), rnd.uniform(0, 13)

        def go(g, a=a, v=v, vz=vz, t0=t0):
            t = max(0.0, (g - f0 - t0) / FPS) * 0.8
            k = 1.9                                                                # sức cản không khí lên hạt xốp
            e = (1 - math.exp(-k * t)) / k
            s = r * (0.80 + 0.2 * math.sin(a * 5)) + v * e
            z = (vz + 9.81 / k) * e - 9.81 / k * t
            return Vector((at[0] + s * math.cos(a), at[1] + s * math.sin(a), at[2] + max(-0.05, z - 0.05)))
        S.move(Q.put(f"eps_fly{i}", kinds[i % 3]), go)


# ================================================================ trứng
def egg(S, name, at, z_fn, crack=None):
    """Quả trứng thật (đầu to đầu nhỏ, vỏ nâu lấm tấm); crack = khung vỡ: vỏ tách hai nửa mép răng cưa, lòng trắng loang, lòng đỏ phồng."""
    shell = Q.mat("egg_shell2", lambda n: R.flesh(n, (0.62, 0.38, 0.24), (0.80, 0.56, 0.40), scale=160, bump=0.10, dist=0.0003, rough=0.42, wet=0.10, sss=0.3, sss_scale=0.004))
    inner = col("egg_inner", (0.92, 0.89, 0.83), rough=0.55)
    prof = lambda u: (0.0222 * math.sin(math.pi * u) * (1 + 0.16 * math.cos(math.pi * u)), -0.029 * math.cos(math.pi * u))   # noqa: E731  u = 0 đầu to phía dưới
    whole = Kit().lathe([prof(u) for u in np.linspace(0, 1, 30)], shell, n=40).ob(f"{name}_whole")
    x, y = at
    S.move(whole, lambda g: Matrix.Translation((x, y, z_fn(g))) @ Matrix.Scale(1e-4 if crack is not None and g >= crack else 1.0, 4), scale=True)
    if crack is None:
        return
    top = z_fn(crack) - 0.029
    up = lambda g: 1.0 if g >= crack else 1e-4   # noqa: E731
    rnd = R.rng(3)
    jag = [0.045 * rnd.uniform(-1, 1) for _ in range(40)]
    for sg in (-1, 1):                                                             # hai nửa vỏ
        rows = [[(prof(u)[0], prof(u)[1]) for u in (np.linspace(0.0, 0.50 + jag[j % 40], 14) if sg < 0 else np.linspace(1.0, 0.50 + jag[j % 40], 14))] for j in range(41)]
        k = Kit()
        for off, m in ((0.0, shell), (-0.0007, inner)):
            k.grid([[((r + off) * math.cos(j * math.tau / 40), (r + off) * math.sin(j * math.tau / 40), z) for r, z in row] for j, row in enumerate(rows)], m)
        half = k.ob(f"{name}_half{sg}")

        def go(g, sg=sg):
            t = st((g - crack) / 11.0)
            return Matrix.Translation((x + sg * 0.046 * t, y - 0.012 * t, top + 0.024 - 0.002 * t)) @ Matrix.Rotation(math.radians(sg * 78 * t), 4, "Y") @ Matrix.Scale(up(g), 4)
        S.move(half, go, scale=True)
    th = np.linspace(0, math.tau, 90, endpoint=False)
    edge = 1 + 0.16 * np.sin(3 * th + 0.4) + 0.08 * np.sin(7 * th + 2) + 0.05 * np.sin(11 * th)
    rr = np.linspace(0, 1, 16)
    co = np.stack([np.outer(rr, np.cos(th) * edge) * 0.074, np.outer(rr, np.sin(th) * edge) * 0.060, np.outer(0.0060 * np.sqrt(np.clip(1 - rr ** 3, 0, 1)), np.ones(90))], -1)
    white = BK.mesh(f"{name}_white", co, BK.grid_faces(16, 90), R.solid("egg_white", (0.98, 0.95, 0.84), rough=0.05, trans=0.86, ior=1.34, coat=0.8))
    S.move(white, lambda g: Matrix.Translation((x, y, top)) @ Matrix.Diagonal((max(1e-4, st((g - crack) / 14.0)),) * 2 + (up(g), 1)), scale=True)
    yolk = R.flesh("egg_yolk2", (0.86, 0.34, 0.010), (0.98, 0.55, 0.030), scale=30, bump=0.05, dist=0.0004, rough=0.10, wet=1.0, sss=0.6, sss_scale=0.008, radius=(1.0, 0.5, 0.1))
    y_ = Kit().ball((0, 0, 0), 0.0185, yolk, 30, (1.0, 1.0, 0.62)).ob(f"{name}_yolk")
    S.move(y_, lambda g: Matrix.Translation((x + 0.004, y - 0.006, top + 0.0095 + 0.010 * math.exp(-max(0, g - crack) / 4.0))) @ Matrix.Scale(up(g) * (1 + 0.05 * math.sin((g - crack) * 0.9) * math.exp(-max(0, g - crack) / 9.0)), 4), scale=True)


# ================================================================ 1945
def bomber(name="b25"):
    """Máy bay ném bom B-25 (sải cánh 20.6 m, dài 16 m): thân dài, mũi kính, hai động cơ tròn, đuôi hai cánh đứng. Mũi hướng −x."""
    skin = grain("b25_skin", (0.23, 0.24, 0.22), (0.34, 0.35, 0.32), scale=3, bump=0.15, dist=0.01, rough=0.42, metal=0.55)
    glass, dark = col("b25_glass", (0.04, 0.05, 0.06), rough=0.08, coat=1.0), col("b25_dark", (0.03, 0.03, 0.032), rough=0.5)
    k = Kit()
    prof = [(-8.0, 0.05, 0.05, -0.1), (-7.7, 0.45, 0.50, -0.05), (-6.6, 0.68, 0.85, 0.0), (-4.5, 0.72, 1.05, 0.10), (-1.0, 0.72, 1.05, 0.10), (2.5, 0.62, 0.88, 0.15), (5.5, 0.42, 0.55, 0.30), (8.0, 0.16, 0.22, 0.40)]
    k.grid([[(x, a * math.cos(t), z + b * math.sin(t)) for t in np.linspace(0, math.tau, 30, endpoint=False)] for x, a, b, z in prof], skin, wrap=True)
    k.ball((-7.15, 0, 0.05), 0.62, glass, 22, (1.25, 0.95, 1.0)).ball((-5.2, 0, 0.95), 0.62, glass, 20, (1.7, 0.95, 0.75)).ball((1.2, 0, 1.05), 0.45, glass, 16)
    foil = lambda c, h: [(c * (u - 0.3), h * 0.5 * s * math.sqrt(max(0.0, u)) * (1 - u) * 2.6) for s, us in ((1, np.linspace(0, 1, 12)), (-1, np.linspace(1, 0, 12))) for u in us]   # noqa: E731
    for s in (-1, 1):
        k.grid([[(x0 + a, s * y, z0 + b) for a, b in foil(c, h)] for y, c, h, x0, z0 in ((0.3, 3.3, 0.62, -1.6, 0.0), (3.2, 2.9, 0.52, -1.5, 0.35), (10.1, 1.4, 0.24, -1.1, 0.15), (10.3, 0.5, 0.05, -0.9, 0.15))], skin, wrap=True)
        k.lathe([(0.0, -1.7), (0.55, -1.7), (0.72, -1.4), (0.75, -0.6), (0.68, 1.2), (0.30, 3.6), (0, 4.0)], skin, (-2.6, s * 3.0, 0.20), "X", 26).lathe([(0, -1.72), (0.52, -1.72)], dark, (-2.6, s * 3.0, 0.20), "X", 26).lathe([(0, -2.15), (0.14, -2.05), (0.18, -1.7)], skin, (-2.6, s * 3.0, 0.20), "X", 14)
        k.grid([[(7.4 + a, s * y, 0.75 + b) for a, b in foil(c, 0.18)] for y, c in ((0.0, 1.8), (3.0, 1.4))], skin, wrap=True)
        k.box((1.7, 0.10, 2.3), (7.6, s * 3.05, 0.95), skin, 0.045)
    ob = k.ob(name)
    pm = Q.mat("prop_blur", lambda n: _haze_mat(n, (0.10, 0.10, 0.11), 0.30))
    for s in (-1, 1):
        Kit().lathe([(0.2, -2.0), (1.9, -2.0)], pm, (-2.6, s * 3.0, 0.20), "X", 40).ob(f"{name}_prop{s}", ob)
    return ob


def _haze_mat(n, color, alpha):
    m = R.solid(n, color, rough=0.6)
    m.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = alpha
    return m


def empire(S, at=(0, 330, 0), yaw=0.0):
    """Tòa Empire State theo tỉ lệ thật (mái 320 m, đỉnh cột 381 m): bệ 5 tầng, các nấc lùi, thân thẳng đứng với dải cửa sổ dọc giữa các trụ đá vôi, chóp bạc và cột neo khí cầu."""
    stone = grain("esb_lime", (0.33, 0.30, 0.25), (0.47, 0.43, 0.36), scale=0.10, bump=0.25, dist=0.05, rough=0.85)
    glass, span = col("esb_glass", (0.030, 0.038, 0.050), rough=0.18, metal=0.3), col("esb_spandrel", (0.13, 0.135, 0.14), rough=0.4, metal=0.7)
    lit, silver = col("esb_lit", (1.0, 0.74, 0.40), glow=1.8), col("esb_silver", (0.42, 0.43, 0.44), rough=0.35, metal=0.9)
    k, rnd = Kit(), R.rng(31)
    top = lambda w, d, z0, z1, mat=stone: k.box((w, d, z1 - z0), (0, 0, (z0 + z1) / 2), mat, 0)   # noqa: E731

    def shaft(w, d, z0, z1, cx=0.0, cy=0.0):
        """Một khối: lõi kính sẫm lùi vào, trụ đá chạy suốt chiều cao, ô ngăn giữa hai tầng."""
        k.box((w - 1.0, d - 1.0, z1 - z0), (cx, cy, (z0 + z1) / 2), glass, 0)
        for ax, long_, other in ((0, w, d), (1, d, w)):
            n = max(3, round(long_ / 5.6))
            for i in range(n + 1):
                p, wide = -long_ / 2 + long_ * i / n, 1.7 if i % 2 == 0 else 0.9
                wide = 3.2 if i in (0, n) else wide
                p = min(long_ / 2 - wide / 2, max(-long_ / 2 + wide / 2, p))
                for s in (-1, 1):
                    q = (cx + p, cy + s * (other / 2 - 0.35)) if ax == 0 else (cx + s * (other / 2 - 0.35), cy + p)
                    k.box((wide, 0.75, z1 - z0) if ax == 0 else (0.75, wide, z1 - z0), (*q, (z0 + z1) / 2), stone, 0)
            for z in np.arange(z0 + 1.2, z1 - 0.6, 3.72):
                for s in (-1, 1):
                    q = (cx, cy + s * (other / 2 - 0.48)) if ax == 0 else (cx + s * (other / 2 - 0.48), cy)
                    k.box((long_ - 1, 0.10, 1.35) if ax == 0 else (0.10, long_ - 1, 1.35), (*q, z), span, 0)
                if rnd.random() < 0.35:
                    x = rnd.randint(0, n - 1) * long_ / n - long_ / 2 + long_ / n / 2
                    q = (cx + x, cy - other / 2 + 0.42) if ax == 0 else (cx + other / 2 - 0.42, cy + x)
                    k.box((1.5, 0.06, 1.9) if ax == 0 else (0.06, 1.5, 1.9), (*q, z + 1.7), lit, 0)
        k.box((w + 0.2, d + 0.2, 1.8), (cx, cy, z1 + 0.6), stone, 0)
    shaft(129, 60, 0, 24)
    shaft(104, 52, 24, 78)
    shaft(88, 46, 78, 94)
    shaft(76, 42, 94, 112)
    shaft(56, 41, 112, 270)                                                        # thân chính, giữa nhô ra hai bên lùi vào
    shaft(33, 45, 112, 283)
    shaft(48, 36, 270, 300)
    shaft(38, 31, 300, 320)
    top(26, 22, 320, 327, silver)
    for i in range(4):
        a = i * math.pi / 2
        k.box((5.2, 5.0, 40), (7.2 * math.cos(a), 7.2 * math.sin(a), 345), silver, 0.4, (0, 0, a))
    k.lathe([(6.6, 327), (6.6, 366), (5.2, 368), (5.2, 372), (3.4, 376), (1.2, 381), (0.5, 383), (0.25, 392), (0, 393)], silver, n=28)
    ob = k.ob("empire_state", None, at)
    ob.rotation_mode = "XYZ"
    ob.rotation_euler = (0, 0, yaw)
    return ob


# ================================================================ đệm khí
def cushion(S, car_z, floor, half=(1.10, 1.05), n=900, seed=8):
    """Khí bị nhốt dưới thang: bụi lơ lửng trong giếng bị ép lại dày dần dưới đáy thang rồi phụt lên qua khe hẹp hai bên."""
    m = R.solid(Q.tagged("air_mote"), (0.50, 0.47, 0.43), rough=0.9, glow=0.25)
    rnd = R.rng(seed)
    kinds = [Q.shared(f"air_mote{i}", lambda nm, i=i: Kit().ball((0, 0, 0), 0.0026 + 0.0016 * i, m, 7).mesh(nm)) for i in range(3)]
    z0 = car_z(S.film[0]) if len(S.film) else 0.0
    for i in range(n):
        x, y, u, late = rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.random(), rnd.random()
        leak = i % 4 == 0

        def go(g, x=x, y=y, u=u, late=late, leak=leak):
            c = car_z(g)
            sq = (c - floor) / max(0.1, z0 - floor)                                # 1 → còn nguyên, 0 → ép hết
            z = floor + 0.02 + (c - floor - 0.06) * u
            wob = Vector((0.03 * math.sin(g * 0.11 + u * 40), 0.03 * math.cos(g * 0.13 + x * 9), 0.02 * math.sin(g * 0.17 + y * 20)))
            if leak:                                                               # hạt chạy ra mép rồi lên khe
                t = max(0.0, (1 - sq) * 1.9 - late * 0.9)
                side = 1 if x > 0 else -1
                out = st(t / 0.35)
                return Vector((x * half[0] * (1 - out) + side * (half[0] + 0.045) * out, y * half[1], z * (1 - out) + (c - 0.05 + 3.4 * max(0, t - 0.30)) * out)) + wob * (1 - out)
            return Vector((x * half[0], y * half[1], z)) + wob
        S.move(Q.put(f"mote{i}", kinds[i % 3]), go)


def car45(name, color, at, yaw=0.0):
    """Xe Mỹ đời 1940: mui dài bo tròn, vè bánh phồng rời thân, đèn tròn, lưới tản nhiệt và cản mạ crôm, kính nhỏ."""
    paint, tire, chrome = col(f"paint45{color}", color, rough=0.22, coat=1.0), col("tire45", (0.025, 0.025, 0.027), rough=0.8), col("chrome45", (0.66, 0.67, 0.68), rough=0.14, metal=1.0)
    glass, lamp = col("glass45", (0.012, 0.016, 0.020), rough=0.05, coat=1.0), col("lamp45", (0.85, 0.83, 0.74), rough=0.15, coat=1.0, glow=0.5)
    loft = lambda k, rows, m, p=2.7: k.grid([[(math.copysign(abs(math.cos(t)) ** (2 / p), math.cos(t)) * w, y, z0 + (z1 - z0) * (0.5 + 0.5 * math.copysign(abs(math.sin(t)) ** (2 / p), math.sin(t)))) for t in np.linspace(0, math.tau, 40, endpoint=False)] for y, w, z0, z1 in rows], m, wrap=True)   # noqa: E731
    k = Kit()
    loft(k, [(-2.32, 0.05, 0.55, 0.85), (-2.30, 0.34, 0.42, 0.98), (-2.05, 0.46, 0.38, 1.05), (-1.2, 0.58, 0.36, 1.10), (-0.7, 0.72, 0.34, 1.12), (0.2, 0.80, 0.32, 1.12), (1.2, 0.76, 0.34, 1.10), (2.0, 0.60, 0.38, 0.98), (2.34, 0.30, 0.45, 0.75), (2.36, 0.05, 0.5, 0.7)], paint)
    loft(k, [(-0.86, 0.10, 1.02, 1.06), (-0.80, 0.52, 1.0, 1.12), (-0.42, 0.62, 1.0, 1.52), (0.0, 0.64, 1.0, 1.63), (0.7, 0.63, 1.0, 1.62), (1.25, 0.56, 0.9, 1.45), (1.75, 0.44, 0.8, 1.18), (2.0, 0.2, 0.8, 0.95)], paint, 2.9)
    for s in (-1, 1):
        k.ball((s * 0.74, -1.42, 0.50), 0.44, paint, 24, (0.46, 1.32, 0.86)).ball((s * 0.76, 1.38, 0.50), 0.44, paint, 24, (0.44, 1.35, 0.86)).ball((s * 0.70, -1.93, 0.72), 0.135, paint, 18)
    body = BK.blend(Q.tagged(name), k, paint, voxel=0.045, soft=4)
    q = Kit()
    for s in (-1, 1):
        for y in (-1.42, 1.38):
            q.lathe([(0, -0.09), (0.30, -0.09), (0.345, -0.05), (0.345, 0.05), (0.30, 0.09), (0, 0.09)], tire, (s * 0.80, y, 0.345), "X", 30).lathe([(0, 0.0), (0.17, 0.0), (0.12, 0.05), (0, 0.07)] if s > 0 else [(0, 0.0), (0.17, 0.0), (0.12, -0.05), (0, -0.07)], chrome, (s * 0.90, y, 0.345), "X", 24)
        q.ball((s * 0.70, -2.035, 0.72), 0.098, lamp, 20, (1, 0.45, 1)).lathe([(0.094, 0.0), (0.112, 0.0), (0.112, 0.03), (0.094, 0.03)], chrome, (s * 0.70, -2.06, 0.72), "Y", 28)
        q.box((0.012, 0.50, 0.28), (s * 0.640, 0.0, 1.34), glass, 0.02, (0, s * -0.16, 0)).box((0.012, 0.50, 0.27), (s * 0.632, 0.64, 1.34), glass, 0.02, (0, s * -0.16, 0)).box((0.42, 0.012, 0.32), (s * 0.24, -0.655, 1.30), glass, 0.01, (math.radians(-42), 0, s * 0.18))
    for i in range(9):
        q.box((0.44 - 0.015 * abs(i - 4), 0.03, 0.016), (0, -2.31 + 0.004 * i, 0.55 + 0.042 * i), chrome, 0.005)
    q.tube([(-0.86, -2.30, 0.46), (-0.5, -2.46, 0.46), (0.5, -2.46, 0.46), (0.86, -2.30, 0.46)], 0.050, chrome, n=12).tube([(-0.86, 2.30, 0.46), (-0.5, 2.48, 0.46), (0.5, 2.48, 0.46), (0.86, 2.30, 0.46)], 0.050, chrome, n=12).tube([(0, -2.2, 1.06), (0, -1.0, 1.125)], 0.012, chrome, n=8)
    root = empty(name, at)
    root.rotation_euler = (0, 0, math.radians(yaw))
    body.parent = root
    q.ob(f"{name}_trim", root)
    return root


def sparks(S, at, f0, f1, *, n=170, seed=4, name="sparks"):
    """Tia lửa mài thép: vệt mảnh kéo theo hướng bay, toé hình quạt rồi cong xuống, nguội dần."""
    m = R.solid(Q.tagged("spark_hot"), (1.0, 0.55, 0.16), rough=0.5, glow=26.0)
    rnd = R.rng(seed)
    bit = Q.shared("spark_bit", lambda nm: Kit().ball((0, 0, 0), 1.0, m, 8).mesh(nm))
    for i in range(n):
        t0, life = rnd.uniform(f0, f1), rnd.uniform(6, 16)
        v = Vector((rnd.gauss(0, 0.55), rnd.uniform(-1.7, -0.1), rnd.uniform(-1.6, 1.3)))
        w = rnd.uniform(0.0007, 0.0014)

        def go(g, t0=t0, life=life, v=v, w=w):
            t = (g - t0) / FPS
            u = (g - t0) / life
            if not 0 <= u <= 1:
                return Matrix.Translation(at) @ Matrix.Scale(1e-5, 4)
            vel = v + Vector((0, 0, -9.81 * t))
            return Matrix.Translation(Vector(at) + v * t + Vector((0, 0, -4.905 * t * t))) @ vel.to_track_quat("X", "Z").to_matrix().to_4x4() @ Matrix.Diagonal((vel.length * 0.011 * (1 - 0.6 * u), w * (1 - 0.5 * u), w * (1 - 0.5 * u), 1))
        S.move(Q.put(f"{name}{i}", bit), go, scale=True)


def axe(name="cut_axe"):
    """Rìu thợ mộc rèn tay: đầu dày ở mắt rìu, xoè rộng và mỏng dần ra lưỡi cong mài sáng, cán gỗ cong. Lưỡi hướng +x."""
    forged, edge = grain("axe_forged", (0.10, 0.10, 0.105), (0.24, 0.24, 0.25), scale=60, bump=0.5, dist=0.0015, rough=0.5, metal=0.95), col("axe_edge", (0.72, 0.73, 0.75), rough=0.16, metal=1.0)
    prof = [(-0.055, 0.0165, 0.032), (-0.050, 0.0185, 0.036), (0.012, 0.0175, 0.036), (0.045, 0.0110, 0.041), (0.085, 0.0072, 0.058), (0.120, 0.0048, 0.082), (0.138, 0.0036, 0.094), (0.156, 0.0003, 0.104)]
    k, zs = Kit(), np.linspace(-1, 1, 15)
    pt = lambda x, t, h, z, s: (x - 0.030 * max(0.0, (x - 0.02) / 0.136) * z * z, s * t, h * z)   # noqa: E731
    for rows, m in ((prof[:7], forged), (prof[6:], edge)):
        for s in (-1, 1):
            k.grid([[pt(x, t, h, z, s) for z in zs] for x, t, h in rows], m)
        for z in (-1, 1):
            k.grid([[pt(x, t, h, z, s) for s in (-1, 1)] for x, t, h in rows], m)
    k.grid([[pt(*prof[0], z, s) for z in zs] for s in (-1, 1)], forged)
    k.tube([(0, 0, 0.055), (0, 0, -0.10), (0.010, 0, -0.28), (-0.006, 0, -0.48), (0.012, 0, -0.62)], 0.0165, grain("axe_ash", (0.30, 0.18, 0.09), (0.48, 0.31, 0.17), scale=22, axis=(6, 6, 0.6), bump=0.3, dist=0.001, rough=0.55), n=16)
    return k.ob(name)
