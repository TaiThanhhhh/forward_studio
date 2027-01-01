"""Đồ nghề năng lượng của cơ (EK): ATP, creatine phosphate, hạt glycogen, ty thể xẻ đôi, lactate, oxy. Phân tử phóng to nhiều lần so với sợi cơ để người xem đọc được hình dạng thật của chúng.

Mọi phân tử cỡ gốc 1 đơn vị, đặt bằng ma trận. Nhóm phosphate màu vàng kim: còn gắn = còn năng lượng, văng ra = đã tiêu."""
import math

import body_kit as BK
import numpy as np
import props as Q
import rig as R
from mathutils import Matrix, Vector

TAU = math.tau
Kit = Q.Kit


def st(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def _soft(tag, dark, light, glow=0.0):
    m = R.flesh(Q.tagged(tag), dark, light, scale=2.6, bump=0.25, dist=0.05, rough=0.32, wet=0.75, sss=0.5, sss_scale=0.12)
    if glow:
        p = m.node_tree.nodes["Principled BSDF"]
        p.inputs["Emission Color"].default_value = (*light, 1)
        p.inputs["Emission Strength"].default_value = glow
    return m


def mats():
    return {
        "p": _soft("mol_p", (0.78, 0.36, 0.030), (1.0, 0.70, 0.16), 0.22),        # phosphat
        "o": _soft("mol_o", (0.48, 0.040, 0.030), (0.86, 0.16, 0.10)),            # oxy trong phân tử
        "a": _soft("mol_a", (0.12, 0.19, 0.42), (0.36, 0.50, 0.80)),              # adenine
        "s": _soft("mol_s", (0.42, 0.40, 0.42), (0.80, 0.78, 0.76)),              # khung carbon
        "c": _soft("mol_c", (0.05, 0.27, 0.22), (0.20, 0.62, 0.48)),              # creatine
        "l": _soft("mol_l", (0.20, 0.15, 0.28), (0.50, 0.42, 0.60)),              # lactate
        "g": _soft("mol_g", (0.70, 0.50, 0.24), (0.98, 0.86, 0.60)),              # đường
        "x": _soft("mol_x", (0.44, 0.030, 0.050), (0.94, 0.24, 0.22), 0.10),      # khí oxy O2: hai nguyên tử dính nhau
    }


def _phos(k, m, c, out, r=0.27):
    """Một nhóm phosphate: nhân vàng, ba nguyên tử oxy đỏ bám quanh."""
    c, out = Vector(c), Vector(out).normalized()
    side = out.orthogonal().normalized()
    k.ball(c, r, m["p"], 20)
    for i in range(3):
        d = Matrix.Rotation(TAU * i / 3 + 0.4, 3, out) @ side
        k.ball(c + d * r * 0.98 + out * 0.05, r * 0.50, m["o"], 14)


def _ring(k, m, c, n, r, tilt, size):
    c, t = Vector(c), Matrix.Rotation(tilt, 3, "Y")
    pts = [c + t @ Vector((r * math.cos(TAU * i / n), r * math.sin(TAU * i / n), 0)) for i in range(n)]
    for i, p in enumerate(pts):
        k.ball(p, size, m, 14)
        k.tube([p, pts[(i + 1) % n]], size * 0.62, m, n=10)


P3 = Vector((1.46, 0.10, 0.10))                                                    # chỗ của phosphate cuối cùng trên ATP
CP3 = Vector((0.94, 0.06, 0.05))                                                   # chỗ của phosphate trên creatine phosphate


def adp_mesh(n):
    """ADP: adenine hai vòng – đường ribose năm cạnh – hai phosphate. Gắn thêm phosphate thứ ba thành ATP."""
    m, k = mats(), Kit()
    _ring(k, m["a"], (-1.34, 0.10, 0.0), 6, 0.30, 0.3, 0.165)
    _ring(k, m["a"], (-0.88, -0.10, 0.04), 5, 0.24, 0.3, 0.155)
    _ring(k, m["s"], (-0.26, 0.0, 0.0), 5, 0.24, -0.5, 0.150)
    k.tube([(-0.68, -0.06, 0.02), (-0.46, -0.02, 0.0)], 0.10, m["s"], n=10)
    k.tube([(-0.05, 0.0, 0.0), (0.16, 0.10, 0.04), (0.32, 0.02, 0.0)], 0.10, m["s"], n=10)
    _phos(k, m, (0.42, 0.0, 0.0), (1, 0.05, 0.1))
    k.ball((0.68, 0.08, 0.02), 0.14, m["o"], 14)
    _phos(k, m, (0.94, 0.03, 0.03), (1, 0.1, 0.0))
    k.ball((1.20, 0.10, 0.07), 0.14, m["o"], 14)
    return k.mesh(n)


def pi_mesh(n):
    m, k = mats(), Kit()
    _phos(k, m, (0, 0, 0), (1, 0.05, 0.0), 0.29)
    return k.mesh(n)


def cr_mesh(n):
    """Creatine: phân tử nhỏ, ngắn, màu xanh lục bảo; mang được đúng một phosphate."""
    m, k = mats(), Kit()
    for p, r in (((0.42, 0.0, 0.0), 0.22), ((0.10, 0.14, 0.02), 0.24), ((-0.24, -0.04, 0.0), 0.22), ((0.12, 0.46, 0.06), 0.18), ((-0.56, 0.14, 0.02), 0.22), ((-0.26, -0.38, 0.05), 0.18)):
        k.ball(p, r, m["c"], 18)
    k.tube([(0.62, 0.02, 0.02), (0.42, 0.0, 0.0), (0.10, 0.14, 0.02), (-0.24, -0.04, 0.0), (-0.56, 0.14, 0.02)], 0.12, m["c"], n=10).tube([(0.10, 0.14, 0.02), (0.12, 0.46, 0.06)], 0.10, m["c"], n=10).tube([(-0.24, -0.04, 0.0), (-0.26, -0.38, 0.05)], 0.10, m["c"], n=10)
    k.ball((-0.78, 0.30, 0.10), 0.16, m["o"], 14).ball((-0.76, -0.02, -0.12), 0.16, m["o"], 14)
    return k.mesh(n)


def lac_mesh(n):
    """Lactate: ba carbon nối nhau, ba oxy."""
    m, k = mats(), Kit()
    k.tube([(-0.55, 0.0, 0), (0.0, 0.18, 0), (0.55, 0.0, 0)], 0.15, m["l"], n=12)
    for p in ((-0.55, 0.0, 0), (0.0, 0.18, 0), (0.55, 0.0, 0)):
        k.ball(p, 0.29, m["l"], 18)
    for p in ((0.04, 0.55, 0.12), (0.80, 0.28, 0.10), (0.74, -0.32, -0.08)):
        k.ball(p, 0.20, m["o"], 16)
    return k.mesh(n)


def o2_mesh(n):
    m, k = mats(), Kit()
    k.ball((-0.36, 0, 0), 0.50, m["x"], 20).ball((0.36, 0, 0), 0.50, m["x"], 20)
    return k.mesh(n)


def glu_mesh(n):
    """Một mắt đường: vòng sáu cạnh hơi vênh."""
    m, k = mats(), Kit()
    pts = [Vector((0.52 * math.cos(TAU * i / 6), 0.52 * math.sin(TAU * i / 6), 0.14 * (-1) ** i)) for i in range(6)]
    for i, p in enumerate(pts):
        k.ball(p, 0.26, m["g"], 14).tube([p, pts[(i + 1) % 6]], 0.18, m["g"], n=10)
    k.ball((0.95, 0.10, 0.10), 0.19, m["o"], 12).ball((-0.62, 0.72, -0.1), 0.19, m["o"], 12)
    return k.mesh(n)


MESH = {"adp": adp_mesh, "pi": pi_mesh, "cr": cr_mesh, "lac": lac_mesh, "o2": o2_mesh, "glu": glu_mesh}


def put(name, kind):
    return Q.put(name, Q.shared(f"mol_{kind}", MESH[kind]))


def drift(at, seed, amp=0.006, spin=0.5):
    """Trôi lơ lửng trong dịch tế bào: hàm khung → ma trận (chưa có cỡ)."""
    rnd = R.rng(seed)
    e, w = [rnd.uniform(0, 6.3) for _ in range(3)], [rnd.uniform(0.6, 1.4) for _ in range(6)]
    at = Vector(at)

    def fn(g):
        p = at + amp * Vector((math.sin(g * 0.045 * w[0] + e[0]), math.sin(g * 0.041 * w[1] + e[1]), math.sin(g * 0.050 * w[2] + e[2])))
        t = spin * g * 0.012
        return Matrix.Translation(p) @ (Matrix.Rotation(e[0] + t * w[3], 4, "X") @ Matrix.Rotation(e[1] + t * w[4], 4, "Y") @ Matrix.Rotation(e[2] + t * w[5], 4, "Z"))
    return fn


def carrier(S, name, kind, pose, size, *, leave=None, join=None, away=None, shown=None):
    """ADP hoặc creatine cùng phosphate của nó. leave = khung phosphate văng ra; join = khung phosphate bay tới gắn vào; away = điểm đến/đi. shown(khung) 0..1."""
    slot = P3 if kind == "adp" else CP3
    body, pi = put(f"{name}_b", kind), put(f"{name}_p", "pi")
    vis = shown or (lambda _g: 1.0)
    away = Vector(away) if away is not None else None

    def kick(g):
        if leave is None or g < leave:
            return pose(g)
        return pose(g) @ Matrix.Rotation(0.35 * math.exp(-(g - leave) / 7.0) * math.sin((g - leave) * 0.9), 4, "Z")
    S.move(body, lambda g: kick(g) @ Matrix.Scale(max(1e-4, size * vis(g)), 4), scale=True)

    def pi_at(g):
        home = pose(g) @ Matrix.Translation(slot * size)
        k, scale = home, size * vis(g)
        if leave is not None and g >= leave:
            u = (g - leave) / 34.0
            d = (home.translation - pose(g).translation).normalized()
            goal = away if away is not None else home.translation + d * size * 3.2 + Vector((0, 0, size * 0.8))
            e = 1 - math.exp(-3.2 * u)
            k = Matrix.Translation(home.translation.lerp(goal, e)) @ Matrix.Rotation(2.4 * e, 4, "X") @ home.to_3x3().to_4x4()
            scale *= 1 - 0.92 * st((u - 0.55) / 0.6) if away is None else 1.0
        elif join is not None and g < join:
            u = st((g - join + 22) / 22.0)
            src = away if away is not None else home.translation + Vector((size * 4, 0, size * 2))
            k = Matrix.Translation(src.lerp(home.translation, u)) @ Matrix.Rotation(2.0 * (1 - u), 4, "Y") @ home.to_3x3().to_4x4()
            scale *= st((g - join + 26) / 7.0) if away is None else 1.0
        return k @ Matrix.Scale(max(1e-4, scale), 4)
    S.move(pi, pi_at, scale=True)
    return body, pi


def cloud(n, box, seed, *, hole=0.0, at=(0, 0, 0), gap=0.03):
    """Vị trí rải đều (không chồng nhau) trong hộp, chừa trụ bán kính `hole` quanh trục z."""
    rnd, out, a = R.rng(seed), [], Vector(at)
    for _ in range(n * 60):
        p = a + Vector([rnd.uniform(-b, b) for b in box])
        if math.hypot(p.x, p.y) < hole or any((p - q).length < gap for q in out):
            continue
        out.append(p)
        if len(out) == n:
            break
    return out


# ================================================================ glycogen
def glycogen(S, name, at, r, burn=None, *, seed=3, units=210, mol=0.0125):
    """Hạt glycogen: chuỗi đường phân nhánh từ một lõi ra thành quả cầu xù. burn(khung) 0..1 = phần đã bị cắt dần từ ngoài vào, từng mắt đường rời ra."""
    rnd, at = np.random.RandomState(seed), Vector(at)
    tips, nodes = [], []
    dirs = [np.array([math.cos(a) * math.sqrt(1 - z * z), math.sin(a) * math.sqrt(1 - z * z), z]) for z, a in ((1 - 2 * (i + 0.5) / 12, i * 2.39996) for i in range(12))]
    for d in dirs:
        tips.append((d * 0.24 * r, d, 0))
    step = mol * 1.35
    while tips and len(nodes) < units:
        p, d, dep = tips.pop(0)
        nodes.append((p, d))
        q = d + rnd.normal(0, 0.30, 3) + 0.35 * p / (np.linalg.norm(p) + 1e-6)
        q /= np.linalg.norm(q)
        if np.linalg.norm(p + q * step) < r:
            tips.append((p + q * step, q, dep + 1))
            if rnd.rand() < 0.45:
                e = np.cross(q, rnd.normal(0, 1, 3))
                e = q + 0.9 * e / np.linalg.norm(e)
                e /= np.linalg.norm(e)
                tips.append((p + e * step, e, dep + 1))
    nodes.sort(key=lambda t: np.linalg.norm(t[0]))
    core = Q.mat("glyc_core", lambda k: R.flesh(k, (0.30, 0.15, 0.06), (0.58, 0.36, 0.16), scale=60, bump=0.6, dist=0.002, rough=0.4, wet=0.6, sss_scale=0.01))
    k = Kit().ball((0, 0, 0), r * 0.20, core, 26)
    root = k.ob(f"{name}_core")
    spin = drift((0, 0, 0), seed, 0.0, 0.35)
    turn = lambda g: Matrix.Translation(at) @ spin(g)   # noqa: E731
    S.move(root, turn)
    n = len(nodes)
    for i, (p, d) in enumerate(nodes):
        ob = put(f"{name}_u{i}", "glu")
        base = Matrix.Translation(Vector(p)) @ Vector((0, 0, 1)).rotation_difference(Vector(d)).to_matrix().to_4x4() @ Matrix.Rotation(i * 1.1, 4, "Z")
        when = 1 - i / n                                                           # mắt ngoài cùng rời đi trước
        out = Vector(p).normalized() * r * 1.5 + Vector(rnd.normal(0, 0.30 * r, 3))

        def fly(g, base=base, when=when, out=out, i=i):
            u = 0.0 if burn is None else max(0.0, (burn(g) - when * 0.92 - 0.02) / 0.16)
            e = st(u)
            s = mol * 0.62 * (1 - 0.98 * st((u - 0.65) / 0.35))
            return turn(g) @ Matrix.Translation(out * e) @ base @ Matrix.Rotation(3 * e + i, 4, "X") @ Matrix.Scale(max(1e-5, s), 4)
        if burn is None:
            ob.parent = root
            ob.matrix_world = base @ Matrix.Scale(mol * 0.62, 4)
        else:
            S.move(ob, fly, scale=True)
    return root


# ================================================================ ty thể
def mito_parts():
    """Ty thể xẻ dọc, dài 2 theo z, bán kính 0.42: màng ngoài trơn, màng trong gấp thành nhiều nếp (cristae) mọc so le từ hai phía, máy làm ATP li ti dọc mép nếp."""
    L, rr = 1.0, 0.42
    prof = lambda z: rr * np.clip(1 - np.abs(z / L) ** 3.2, 0, 1) ** 0.5 * (1 + 0.035 * np.sin(5 * z + 1))   # noqa: E731
    zs = np.sin(np.linspace(-math.pi / 2, math.pi / 2, 70)) * L * 0.9995
    a = np.linspace(-0.10, math.pi + 0.10, 60)
    shell = lambda k: np.stack([np.stack([np.cos(a) * prof(z) * k, np.sin(a) * prof(z) * k, np.full(60, z * (1 - (1 - k) * 0.5))], -1) for z in zs])   # noqa: E731
    rnd = np.random.RandomState(6)
    plates, dots = [], []
    n = 17
    for i in range(n):
        z0 = -0.86 + 1.72 * i / (n - 1)
        rad = float(prof(z0)) * 0.90
        side = 1 if i % 2 else -1
        reach = rnd.uniform(0.10, 0.62) * rad                                      # nếp thò quá giữa
        w = np.linspace(-1, 1, 34)
        d = np.linspace(0, 1, 9)
        U, V = np.meshgrid(w, d)
        x0, x1 = -side * rad, side * reach
        x = x0 + (x1 - x0) * (0.5 + 0.5 * U)
        depth = np.sqrt(np.clip(rad ** 2 - x ** 2, 0, None))
        y = V * depth - 0.02
        z = z0 + 0.030 * np.sin(4 * x / rr + i) + 0.022 * np.sin(5 * V + i * 2) + 0.05 * side * (x / rr)
        plates.append(np.stack([x, y, z], -1))
        for j in range(3, 34, 2):
            for q in (0.0, 0.25, 0.5):
                iv = int(q * 8)
                dots.append((x[iv, j], y[iv, j] - (0.012 if iv == 0 else 0), z[iv, j] + 0.040 * (1 if j % 4 == 1 else -1)))
    return shell, plates, dots


def mito(S, name, at, size, on, *, rot=(0, 0, 0), detail=True):
    """on(khung) 0..1: ty thể đang làm việc, nếp gấp ấm sáng lên."""
    shell, plates, dots = mito_parts()
    outer = R.flesh(Q.tagged(f"{name}_out"), (0.42, 0.105, 0.075), (0.80, 0.33, 0.22), scale=7, bump=0.35, dist=0.012, rough=0.34, wet=0.8, sss_scale=0.05)
    rim = R.flesh(Q.tagged(f"{name}_rim"), (0.80, 0.44, 0.30), (0.98, 0.74, 0.56), scale=10, bump=0.2, dist=0.01, rough=0.3, wet=0.8, sss_scale=0.05)
    crist = R.flesh(Q.tagged(f"{name}_crist"), (0.56, 0.17, 0.045), (0.96, 0.52, 0.18), scale=9, bump=0.4, dist=0.01, rough=0.34, wet=0.75, sss_scale=0.06)
    knob = R.flesh(Q.tagged(f"{name}_knob"), (0.66, 0.40, 0.10), (1.0, 0.82, 0.40), scale=20, bump=0.1, dist=0.004, rough=0.3, wet=0.6, sss_scale=0.03)
    for m, k in ((crist, 0.24), (knob, 0.70), (outer, 0.04)):
        p = m.node_tree.nodes["Principled BSDF"]
        p.inputs["Emission Color"].default_value = (1.0, 0.42, 0.08, 1)
        S.value(p.inputs["Emission Strength"], "default_value", lambda g, k=k: 0.01 + k * on(g))
    root = Q.empty(Q.tagged(f"{name}_root"))
    root.matrix_world = Matrix.Translation(Vector(at)) @ (Matrix.Rotation(rot[2], 4, "Z") @ Matrix.Rotation(rot[1], 4, "Y") @ Matrix.Rotation(rot[0], 4, "X")) @ Matrix.Scale(size, 4)
    F = BK.grid_faces(70, 60, False)
    for tag, k, m in (("out", 1.0, outer), ("in", 0.925, rim)):
        ob = BK.mesh(Q.tagged(f"{name}_{tag}"), shell(k), F, m)
        ob.modifiers.new("thick", "SOLIDIFY").thickness = 0.026
        ob.parent = root
    co, fc = [], []
    f1 = BK.grid_faces(9, 34, False)
    for i, pl in enumerate(plates):
        co.append(pl.reshape(-1, 3))
        fc += [tuple(v + i * 306 for v in f) for f in f1]
    ob = BK.mesh(Q.tagged(f"{name}_cr"), np.concatenate(co), fc, crist)
    md = ob.modifiers.new("thick", "SOLIDIFY")
    md.thickness, md.offset = 0.036, 0.0
    bv = ob.modifiers.new("round", "BEVEL")
    bv.width, bv.segments = 0.012, 3
    ob.parent = root
    if detail:
        R.dots(Q.tagged(f"{name}_dots"), [(Vector(d), 0.0125) for d in dots], knob).parent = root
    return root
