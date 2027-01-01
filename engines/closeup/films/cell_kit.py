"""Bên trong pin lithium-ion theo cấu tạo thật, phóng to hàng triệu lần: các tấm graphene xếp lớp (cực âm than chì), màng xốp sợi nhựa ở giữa, tinh thể oxit
coban xếp lớp (cực dương), dung môi ethylene carbonate, ion Li⁺ khoác bốn phân tử dung môi khi bơi và trần trụi khi nằm giữa hai lớp. Pin đang dùng: ion đi từ trái sang phải."""
import math
from types import SimpleNamespace as NS

import body_kit as BK
import bpy
import numpy as np
import props as Q
from mathutils import Matrix, Quaternion, Vector

FPS = 30.0
AN, CA = -0.62, 0.62                                                               # mép cực âm (trái) và mép cực dương (phải)
GAP = 0.36                                                                         # khoảng cách hai lớp


def st(u):
    u = max(0.0, min(1.0, float(u)))
    return u * u * (3 - 2 * u)


# ================================================================ vật liệu
def mats():
    return NS(
        c=Q.col("cell_c", (0.030, 0.031, 0.035), rough=0.30, metal=0.35, coat=0.5),
        bond=Q.col("cell_cb", (0.060, 0.062, 0.070), rough=0.38, metal=0.3),
        co=Q.col("cell_co", (0.045, 0.060, 0.30), rough=0.34, coat=0.5),
        ox=Q.col("cell_ox", (0.52, 0.030, 0.022), rough=0.30, coat=0.4),
        li=Q.col("cell_li", (1.0, 0.36, 0.035), rough=0.28, coat=0.6, glow=0.55),
        cc=Q.col("ec_c", (0.11, 0.12, 0.13), rough=0.32, coat=0.5),
        eo=Q.col("ec_o", (0.60, 0.050, 0.035), rough=0.30, coat=0.5),
        h=Q.col("ec_h", (0.72, 0.74, 0.77), rough=0.34, coat=0.4),
        sep=Q.grain("cell_sep_w", (0.44, 0.45, 0.46), (0.76, 0.77, 0.77), scale=9, bump=0.35, dist=0.006, rough=0.62),
        cu=Q.grain("cell_cu", (0.40, 0.15, 0.070), (0.72, 0.33, 0.17), scale=5, axis=(1, 1, 0.1), bump=0.25, dist=0.004, rough=0.34, metal=1.0),
        al=Q.grain("cell_al", (0.36, 0.37, 0.38), (0.66, 0.67, 0.68), scale=5, axis=(1, 1, 0.1), bump=0.25, dist=0.004, rough=0.36, metal=1.0),
    )


# ================================================================ lưới dùng chung
def graphene(n, x0=-1.75, x1=AN, y0=-0.62, y1=1.7, a=0.098):
    """Một tấm graphene: nguyên tử cacbon ở đỉnh lục giác, mép gần khe hơi răng cưa."""
    m, k, P = mats(), Q.Kit(), {}
    dx, dy = a * 1.5, a * math.sqrt(3)
    for i in range(int((x1 - x0) / dx) + 2):
        for j in range(int((y1 - y0) / dy) + 2):
            cx, cy = x1 - a - i * dx, y0 + (j + 0.5 * (i % 2)) * dy
            if cy > y1:
                continue
            ring = []
            for q in range(6):
                x, y = cx + a * math.cos(q * math.pi / 3), cy + a * math.sin(q * math.pi / 3)
                key = (round(x / a * 4), round(y / a * 4))
                P.setdefault(key, (x, y, 0.010 * math.sin(x * 3.1 + y * 2.3)))
                ring.append(key)
            for u, v in zip(ring, ring[1:] + ring[:1], strict=True):
                P.setdefault(("b", *sorted((u, v))), (u, v))
    for key, v in P.items():
        if key[0] == "b":
            k.tube([P[v[0]], P[v[1]]], 0.0105, m.bond, n=5)
        else:
            k.ball(v, 0.0245, m.c, 9)
    return k.mesh(n)


def oxide(n, x0=CA, x1=1.75, y0=-0.62, y1=1.7, a=0.215):
    """Một lớp oxit coban: các khối tám mặt chung cạnh, coban xanh ở giữa, ôxy đỏ ở đỉnh."""
    m, k, o = mats(), Q.Kit(), {}
    h = a * 0.408
    for i in range(int((x1 - x0) / (a * 0.866)) + 1):
        for j in range(int((y1 - y0) / a) + 1):
            c = Vector((x0 + 0.07 + i * a * 0.866, y0 + (j + 0.5 * (i % 2)) * a, 0))
            r = a / math.sqrt(3)
            top = [c + Vector((r * math.cos(q), r * math.sin(q), h)) for q in (0, 2.0944, 4.18879)]
            low = [c + Vector((r * math.cos(q), r * math.sin(q), -h)) for q in (1.0472, 3.14159, 5.23599)]
            v = [c + (p - c) * 0.93 for p in top + low]
            f = [(0, 1, 2), (3, 5, 4), (0, 3, 1), (1, 3, 4), (1, 4, 2), (2, 4, 5), (2, 5, 0), (0, 5, 3)]
            k.add([tuple(p) for p in v], f, m.co, False)
            for p in top + low:
                o[tuple(round(q, 3) for q in p)] = p
    for p in o.values():
        k.ball(p, 0.034, m.ox, 10)
    return k.mesh(n)


def ec(n):
    """Ethylene carbonate C₃H₄O₃: vòng năm cạnh, ôxy C=O thò ra (hướng −x, tức hướng về ion khi khoác áo)."""
    m, k = mats(), Q.Kit()
    r = 0.058
    ring = [Vector((r * math.cos(math.pi + q * math.tau / 5), r * math.sin(math.pi + q * math.tau / 5), 0.006 * (-1) ** q)) for q in range(5)]
    kind = ("c", "o", "c", "c", "o")
    for i, p in enumerate(ring):
        k.ball(p, 0.030 if kind[i] == "c" else 0.029, m.cc if kind[i] == "c" else m.eo, 14)
        k.tube([p, ring[(i + 1) % 5]], 0.012, m.cc, n=6)
    tip = ring[0] + Vector((-0.062, 0, 0))
    k.tube([ring[0], tip], 0.012, m.cc, n=6).ball(tip, 0.030, m.eo, 14)
    for i in (2, 3):
        d = Vector((ring[i].x, ring[i].y, 0)).normalized()
        for s in (-1, 1):
            q = ring[i] + d * 0.026 + Vector((0, 0, s * 0.036))
            k.ball(q, 0.0175, m.h, 10)
    return k.mesh(n)


def ion_mesh(n, r=0.052):
    return Q.Kit().ball((0, 0, 0), r, mats().li, 24).mesh(n)


COAT = [Vector(p).normalized() for p in ((1, 1, 1), (-1, -1, 1), (-1, 1, -1), (1, -1, -1))]


def coat_pose(way, out=0.140, twist=0.0):
    """Phân tử dung môi quay đầu C=O vào ion, cách ion `out`."""
    q = Vector((1, 0, 0)).rotation_difference(way)
    return Matrix.Translation(way * (out + 0.062)) @ (q @ Quaternion((1, 0, 0), twist)).to_matrix().to_4x4()


def swimmer_mesh(n):
    """Ion khoác đủ bốn phân tử, gộp một lưới cho cảnh rộng."""
    k = Q.Kit()
    k.ball((0, 0, 0), 0.050, mats().li, 14)
    me, one = Q.shared("ec", ec), k.mesh(n)
    bm = __import__("bmesh").new()
    bm.from_mesh(one)
    slots = list(one.materials)
    for i, w in enumerate(COAT):
        t = me.copy()
        t.transform(coat_pose(w, 0.149, i * 1.3))
        idx = []
        for mt in me.materials:
            if mt not in slots:
                slots.append(mt)
            idx.append(slots.index(mt))
        for p in t.polygons:
            p.material_index = idx[p.material_index]
        bm.from_mesh(t)
        bpy.data.meshes.remove(t)
    bm.to_mesh(one)
    bm.free()
    for mt in slots[1:]:
        one.materials.append(mt)
    return one


# ================================================================ dựng ngăn pin
def layers(z0=-1.98, n=12):
    return [z0 + GAP * i for i in range(n)]


def separator(name="separator", w=0.105, y0=-0.70, y1=1.7, z0=-2.0, z1=2.0, seed=4, front=None):
    """Màng xốp: sợi nhựa polyetylen đan thành lưới nhiều lớp, đầy lỗ cho ion lách qua."""
    m, k, rng = mats(), Q.Kit(), np.random.default_rng(seed)
    for lay in range(2):
        x0 = (lay - 0.5) * w
        for i in range(8):                                                         # bó sợi chạy đứng, uốn lượn, chừa lỗ rộng
            y = y0 + (i + 0.5 * lay + rng.uniform(-0.2, 0.2)) * (y1 - y0) / 7.5
            f, p, amp = rng.uniform(1.5, 3.2), rng.uniform(0, 6.3), rng.uniform(0.04, 0.09)
            zz = np.linspace(z0, z1, 40)
            k.tube([(x0 + 0.03 * math.sin(z * 3 + p), y + amp * math.sin(z * f + p), z) for z in zz], 1.0, m.sep, n=9, radii=[0.034 * (1 + 0.35 * math.sin(z * 5.1 + p)) for z in zz])
            for q in (-1, 1):                                                      # sợi con tách khỏi bó
                k.tube([(x0 + q * 0.03 + 0.02 * math.cos(z * 4 + p), y + (amp + 0.05) * math.sin(z * f + p + q), z) for z in zz], 0.011, m.sep, n=6)
        for i in range(12):                                                        # sợi ngang nối các bó
            z, f, p = z0 + (i + 0.5 * lay + rng.uniform(-0.3, 0.3)) * (z1 - z0) / 11.5, rng.uniform(2, 4), rng.uniform(0, 6.3)
            yy = np.linspace(y0, y1, 28)
            k.tube([(x0 + 0.03 * math.cos(y * 4 + p), y, z + 0.08 * math.sin(y * f + p)) for y in yy], 1.0, m.sep, n=8, radii=[0.021 * (1 + 0.4 * math.sin(y * 6 + p)) for y in yy])
    return k.ob(name)


def electrodes(S, *, foil=True):
    g, o, zs = Q.shared("graphene", graphene), Q.shared("oxide", oxide), layers()
    for i, z in enumerate(zs):
        ob = Q.put(f"graphene_{i}", g)
        ob.location = (-0.035 * ((i * 7) % 3), 0.05 * (i % 2), z)
        ob = Q.put(f"oxide_{i}", o)
        ob.location = (0.030 * ((i * 5) % 3), 0.10 * (i % 2), z)
    if foil:
        m = mats()
        Q.Kit().box((0.07, 2.6, 4.6), (-1.80, 0.5, 0), m.cu, 0.006).box((0.07, 2.6, 4.6), (1.86, 0.5, 0), m.al, 0.006).ob("foils")


def solvent(S, *, n=170, warm=1.0, seed=8, x=(AN + 0.10, CA - 0.10), y=(-0.60, 1.5), z=(-1.9, 1.9), clear=None):
    """Chất lỏng: phân tử dung môi trôi và xoay; warm nhỏ = lạnh = nhúc nhích rất chậm, chen sát nhau."""
    me, rng, pts = Q.shared("ec", ec), np.random.default_rng(seed), []
    tries = 0
    while len(pts) < n and tries < n * 60:
        tries += 1
        p = rng.uniform((x[0], y[0], z[0]), (x[1], y[1], z[1]))
        if abs(p[0]) < 0.12 or (clear and clear(p)):
            continue
        if all(np.linalg.norm(p - q) > 0.205 for q in pts):
            pts.append(p)
    for i, p in enumerate(pts):
        ob = Q.put(f"ec_{i}", me)
        ob.scale = (0.70,) * 3
        f, ph, ax = rng.uniform(0.5, 1.2, 3), rng.uniform(0, 6.28, 7), Vector(rng.normal(size=3)).normalized()

        def at(g, p=p, f=f, ph=ph, ax=ax):
            t = g / FPS * warm
            q = Vector(p) + Vector([0.050 * (0.35 + 0.65 * warm) * math.sin(f[c] * 2.3 * t + ph[c]) for c in range(3)])
            return Matrix.Translation(q) @ Matrix.Rotation(ph[3] + t * 1.5 * f[0], 4, ax) @ Matrix.Scale(0.70, 4)
        S.move(ob, at, scale=True)


def stored(S, side, *, share=1.0, seed=5, warm=1.0):
    """Ion nằm trần giữa hai lớp của một cực: side = -1 than chì, 1 = oxit."""
    me, rng, zs = Q.shared("li", ion_mesh), np.random.default_rng(seed), layers()
    i = 0
    for z in zs[:-1]:
        for x in np.arange(0.75, 1.72, 0.205):
            for y in np.arange(-0.52, 0.75, 0.255):
                if rng.random() > share:
                    continue
                ob, ph, c = Q.put(f"li{side}_{i}", me), rng.uniform(0, 6.28, 3), Vector((side * x + rng.normal() * 0.02, y + rng.normal() * 0.02, z + GAP / 2))
                i += 1
                S.move(ob, lambda g, c=c, ph=ph: c + Vector([0.008 * math.sin(g * 0.21 * (0.3 + 0.7 * warm) + q) for q in ph]))


def lane(i, seed=3):
    """Một đường đi: rời khe giữa hai lớp than chì, bơi qua lỗ màng, chui vào khe oxit."""
    rng, zs = np.random.default_rng(seed * 100 + i), layers()
    a, b = zs[int(rng.integers(2, 9))] + GAP / 2, zs[int(rng.integers(2, 9))] + GAP / 2
    b = a + max(-GAP, min(GAP, b - a))
    y0, y1, mid = rng.uniform(-0.56, 0.45), rng.uniform(-0.56, 0.45), (a + b) / 2 + rng.uniform(-0.12, 0.12)
    way = [(-1.55, y0, a), (-0.95, y0, a), (AN + 0.03, y0, a), (-0.36, y0 * 0.8 + y1 * 0.2, a * 0.8 + mid * 0.2), (0.0, (y0 + y1) / 2, mid), (0.36, y1 * 0.8 + y0 * 0.2, b * 0.8 + mid * 0.2), (CA - 0.03, y1, b), (0.95, y1, b), (1.55, y1, b)]
    ts = [0, 0.18, 0.30, 0.40, 0.52, 0.63, 0.72, 0.84, 1.0]
    return lambda u: Vector([float(np.interp(u, ts, [w[c] for w in way])) for c in range(3)])


def traffic(S, phase, *, n=26, seed=3, warm=1.0):
    """Dòng ion: phase(g) tăng dần (1 = một ion đi hết đường). Trong chất lỏng thì khoác áo, trong hai cực thì trần."""
    bare, dressed = Q.shared("li", ion_mesh), Q.shared("li_dressed", swimmer_mesh)
    for i in range(n):
        path, ph = lane(i, seed), (i * 0.6180339) % 1.0
        ax = Vector((math.sin(i * 2.1), math.cos(i * 1.3), math.sin(i * 0.7))).normalized()
        pos = lambda g, path=path, ph=ph, i=i: path((phase(g) + ph) % 1.0) + Vector((0, 0.018 * math.sin(g * 0.13 * warm + i), 0.018 * math.cos(g * 0.11 * warm + i)))  # noqa: E731
        inside = lambda g, ph=ph: st(((phase(g) + ph) % 1.0 - 0.315) / 0.05) * (1 - st(((phase(g) + ph) % 1.0 - 0.665) / 0.05))  # noqa: E731
        S.move(Q.put(f"ion_{i}", bare), pos)
        S.move(Q.put(f"swim_{i}", dressed), lambda g, pos=pos, inside=inside, ax=ax, i=i: Matrix.Translation(pos(g)) @ Matrix.Rotation(g * 0.045 * warm + i, 4, ax) @ Matrix.Scale(max(0.001, 0.75 * inside(g)), 4), scale=True)
    return lane


def studio(S, *, cold=0.0, exposure=0.0):
    """Phòng đen, đèn mềm: ấm bên cực âm, trung tính bên kia; lạnh thì cả khối ngả xanh thép."""
    Q.tag(S.name)
    S.sky((0.010 - 0.004 * cold, 0.013, 0.020 + 0.012 * cold), 1.0)
    S.far, S.near, S.exposure = 60.0, 0.006, exposure
    w, c = (1.0, 0.84, 0.66), (0.56, 0.76, 1.0)
    a = tuple(p * (1 - cold) + q * cold for p, q in zip(w, c, strict=True))
    BK.lamp((-1.6, -3.0, 2.2), (-0.2, 0, 0), 130 - 30 * cold, a, 1.8)
    BK.lamp((2.4, -2.2, 0.8), (0.4, 0, 0), 74, (0.80, 0.90, 1.0), 1.5)
    BK.lamp((0.0, 0.9, 2.9), (0, 0.2, 0), 90, c if cold > 0.3 else (1.0, 0.92, 0.84), 1.4)
    BK.lamp((0.2, 2.6, -0.6), (0, 0, 0), 46, (0.60, 0.78, 1.0), 1.6)


def cell(S, phase, *, warm=1.0, cold=0.0, n=26, crowd=170, share=0.7):
    studio(S, cold=cold)
    electrodes(S)
    separator()
    solvent(S, n=crowd, warm=warm)
    stored(S, -1, share=share, warm=warm)
    stored(S, 1, share=0.22, seed=9, warm=warm)
    traffic(S, phase, n=n, warm=warm)


# ================================================================ một ion cởi áo
def undress(S, pos, off, *, tug=None, warm=1.0, name="hero"):
    """Ion cỡ lớn khoác bốn phân tử. off(g, i) = 0..1 phân tử i đã rời; tug(g, i) = kéo căng rồi bật về."""
    S.move(Q.put(f"{name}_li", Q.shared("li", ion_mesh)), pos)
    me = Q.shared("ec", ec)
    for i, w in enumerate(COAT):
        side = Vector((-0.75, w.y * 0.8, w.z)).normalized()

        def at(g, i=i, w=w, side=side):
            u, pull = off(g, i), tug(g, i) if tug else 0.0
            spin = Matrix.Rotation(g * 0.020 * warm * (1 - min(1.0, u * 2)), 3, "X")
            d = (spin @ w).normalized()
            fly = side * (0.85 * u ** 1.3)
            return Matrix.Translation(pos(g) + fly) @ coat_pose(d, 0.134 + 0.006 * math.sin(g * 0.5 * warm + i * 2) + 0.10 * pull + 0.05 * u, i * 1.3 + 2.2 * u)
        S.move(Q.put(f"{name}_ec{i}", me), at)


# ================================================================ lithium bám ngoài cực âm khi sạc lúc đóng băng
def dendrites(S, grow, *, n=15, seed=11):
    """Kim loại lithium mọc thành cành rêu bạc từ mép than chì. grow(g) 0..1."""
    m = Q.grain("li_metal", (0.34, 0.35, 0.36), (0.72, 0.73, 0.74), scale=38, bump=0.6, dist=0.005, rough=0.36, metal=0.9)
    rng, zs = np.random.default_rng(seed), layers()
    for i in range(n):
        k = Q.Kit()

        def branch(p, d, ln, r, depth, k=k):
            pts = [p]
            for _ in range(9):
                d = (d + Vector(rng.normal(size=3)) * 0.30).normalized()
                p = p + d * ln / 9
                pts.append(p)
            k.tube([tuple(q) for q in pts], 1.0, m, n=8, radii=[r * (1 - 0.70 * j / 9) * rng.uniform(0.82, 1.2) for j in range(10)])
            for q in pts[1:]:
                if rng.random() < 0.55:                                            # mấu sần
                    k.ball(q + Vector(rng.normal(size=3)) * r * 0.5, r * rng.uniform(0.5, 0.95), m, 9)
            if depth:
                for j in (3, 5, 7):
                    if rng.random() < 0.85:
                        e = (d + Vector(rng.normal(size=3)) * 0.95).normalized()
                        branch(pts[j], e, ln * 0.55, r * 0.60, depth - 1, k)
        z = zs[1 + i % 8] + rng.uniform(-0.05, 0.05)
        branch(Vector((0, 0, 0)), Vector((1, rng.uniform(-0.3, 0.3), rng.uniform(-0.3, 0.3))).normalized(), rng.uniform(0.30, 0.62), 0.030, 2)
        ob, at, late = k.ob(f"dendrite_{i}"), Vector((AN - 0.02, rng.uniform(-0.55, 0.55), z)), rng.uniform(0, 0.35)
        S.move(ob, lambda g, at=at, late=late: Matrix.Translation(at) @ Matrix.Scale(max(0.001, st((grow(g) - late) / (1 - late))), 4), scale=True)


