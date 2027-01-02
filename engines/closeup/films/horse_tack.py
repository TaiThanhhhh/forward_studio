"""Yên cương và người cưỡi của phim `horse`: lót yên, yên da, đai bụng, bàn đạp, dây cương ép sát đúng da con ngựa; người cưỡi ngồi theo từng kiểu đi (nhấp yên khi chạy kiệu, nhổm khi phi)."""
import math

import beats
import belly_water as W
import body_kit as BK
import bpy
import horse_beast as B
import horse_gait as G
import moves
import moves_core as MC
import numpy as np
import props as Q
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from props import Kit

V3, tau = Vector, math.tau
SEAT, FOOT = V3((0, -0.105, 1.545)), V3((0.335, -0.235, 0.985))                    # đáy yên; cổ chân người cưỡi (bên trái)
HAND = V3((0.075, -0.52, 1.735))


def _tree(h):
    return BVHTree.FromPolygons([tuple(c) for c in h.co], [p.vertices[:] for p in h.mesh.data.polygons])


def _polar(tree, y, a, off, zc=1.20):
    """Điểm trên da ngựa nhìn từ trục thân ra theo góc a (0 = đỉnh lưng, + sang trái), nhô ra `off`."""
    d = V3((math.sin(a), 0, math.cos(a)))
    hit, nrm, _i, _d = tree.ray_cast(V3((0, y, zc)) + d * 1.2, -d)
    return (hit + d * off) if hit else V3((0, y, zc)) + d * 0.28


def _slab(k, rows, thick, mat, out):
    """Tấm có bề dày: mặt ngoài, mặt trong, viền kín. out(hàng, cột) = hướng nhô ra."""
    a = np.array([[tuple(p) for p in r] for r in rows])
    b = a - np.array([[tuple(out(i, j) * thick) for j in range(a.shape[1])] for i in range(a.shape[0])])
    k.grid(a, mat).grid(b[:, ::-1], mat)
    for e, f in ((a[0], b[0]), (b[-1], a[-1]), (b[:, 0], a[:, 0]), (a[:, -1], b[:, -1])):
        k.grid(np.stack([e, f]), mat)


def _smooth_path(pts, n):
    p = np.array([tuple(q) for q in pts], float)
    t = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    e = np.concatenate([[2 * p[0] - p[1]], p, [2 * p[-1] - p[-2]]])
    out = []
    for u in np.linspace(0, t[-1], n):
        i = min(len(p) - 2, int(np.searchsorted(t, u, "right")) - 1)
        w = (u - t[i]) / (t[i + 1] - t[i])
        a, b, c, d = e[i:i + 4]
        out.append(0.5 * (2 * b + (c - a) * w + (2 * a - 5 * b + 4 * c - d) * w * w + (3 * b - a - 3 * c + d) * w ** 3))
    return np.array(out)


def strap(k, tree, pts, mat, width=0.018, off=0.0035, n=40, thick=0.0035):
    """Dây da nằm sát da theo các điểm gần đúng (mỗi điểm tự hút về mặt da gần nhất)."""
    c, nr = [], []
    for p in _smooth_path(pts, n):
        near, nrm, _i, _d = tree.find_nearest(V3(p))
        c.append(near + nrm * off)
        nr.append(nrm)
    c = [(c[max(0, i - 1)] + c[i] * 2 + c[min(n - 1, i + 1)]) / 4 for i in range(n)]
    nr = [(nr[max(0, i - 1)] + nr[i] + nr[min(n - 1, i + 1)]).normalized() for i in range(n)]
    rows = []
    for i in range(n):
        t = (c[min(n - 1, i + 1)] - c[max(0, i - 1)]).normalized()
        s = t.cross(nr[i]).normalized() * width / 2
        rows.append([c[i] - s - nr[i] * thick, c[i] - s * 0.9 + nr[i] * thick * 0.4, c[i] + s * 0.9 + nr[i] * thick * 0.4, c[i] + s - nr[i] * thick])
    k.grid(rows, mat)
    return c


def tack(S, h, *, pad=(0.50, 0.49, 0.45), trim=(0.07, 0.12, 0.24), reins=None):
    """Đóng yên cương lên con ngựa `h` (kết quả của horse_gait.build). reins(khung) → [tay phải, tay trái] (thế giới); bỏ trống = dây cương vắt trên cổ."""
    tree, n = _tree(h), h.name
    tan, dark = Q.grain("tack_tan", (0.085, 0.034, 0.014), (0.20, 0.088, 0.036), scale=34, bump=0.25, dist=0.0008, rough=0.42), Q.grain("tack_dark", (0.016, 0.009, 0.006), (0.050, 0.026, 0.015), scale=40, bump=0.25, dist=0.0006, rough=0.40)
    steel, cloth, edge = Q.col("tack_steel", (0.55, 0.55, 0.56), rough=0.22, metal=1.0), Q.fabric(f"{n}_pad", pad, 420), Q.fabric(f"{n}_trim", trim, 500)
    k = Kit()
    ya, aa = np.linspace(-0.405, 0.165, 30), np.linspace(-1.42, 1.42, 61)          # lót yên: vải dày, mép viền màu
    rows = [[_polar(tree, y, a, 0.013 + 0.0012 * math.sin(a * 46) * math.sin(y * 110)) for a in aa] for y in ya]
    _slab(k, rows, 0.010, cloth, lambda i, j: V3((math.sin(aa[j]), 0, math.cos(aa[j]))))
    for yy in ((-0.405, -0.390), (0.150, 0.165)):
        k.grid([[_polar(tree, y, a, 0.0155) for a in aa] for y in yy], edge)
    for s in (-1, 1):
        k.grid([[_polar(tree, y, s * a, 0.0155) for a in (1.37, 1.42)][::s] for y in ya], edge)
    for s in (-1, 1):                                                              # tà yên: mép trước cong ra, mép sau thẳng
        rr = []
        for u in np.linspace(0, 1, 22):
            a = s * (0.26 + 1.00 * u)
            y0, y1 = -0.305 - 0.075 * math.sin(math.pi * min(1, u * 1.25)) ** 1.2 + 0.05 * u ** 3, 0.045 - 0.060 * u - 0.05 * u ** 4
            rr.append([_polar(tree, y0 + (y1 - y0) * v, a, 0.030 + 0.012 * math.exp(-((v - 0.10) / 0.09) ** 2) * (1 - u) + 0.006 * (1 - u)) for v in np.linspace(0, 1, 18)])
        _slab(k, rr if s > 0 else [r[::-1] for r in rr], 0.006, tan, lambda i, j, s=s: V3((s * math.sin(0.26 + i / 21), 0, math.cos(0.26 + i / 21))))
    seat = []                                                                     # mặt yên: mũi cao, lòng trũng, đuôi vểnh
    for v in np.linspace(0, 1, 30):
        y = -0.335 + 0.430 * v
        top = _polar(tree, y, 0, 0).z
        w = 0.062 + 0.105 * BK.s1(v, 0.18, 0.72) - 0.075 * BK.s1(v, 0.86, 1.0)
        hi = 0.072 * (1 - BK.s1(v, 0.0, 0.42)) + 0.046 + 0.062 * BK.s1(v, 0.60, 0.97)
        seat.append([V3((x * w, y + 0.025 * (1 - x * x) * (1 if v > 0.5 else -1) * abs(2 * v - 1) ** 3, max(top, 1.49) + hi * (1 - 0.18 * abs(x) ** 2.2) - 0.050 * abs(x) ** 5)) for x in np.linspace(-1, 1, 25)])
    _slab(k, seat, 0.034, tan, lambda i, j: V3((0, 0, 1)))
    k.grid([[_polar(tree, y, a, 0.011) for y in (-0.385, -0.300)] for a in np.linspace(1.15, tau - 1.15, 60)], dark)      # đai bụng
    for s in (-1, 1):
        k.grid([[_polar(tree, y, s * a, 0.034) for y in ((-0.222, -0.196) if s < 0 else (-0.196, -0.222))] for a in np.linspace(0.45, 1.25, 16)], dark)   # dây bàn đạp trên tà yên
        foot = V3((s * FOOT.x, FOOT.y, FOOT.z))
        ball = foot + V3((s * 0.028, -0.115, -0.088))
        top = ball + V3((-s * 0.016, 0.004, 0.155))
        knee = _polar(tree, -0.209, s * 1.25, 0.036)
        k.tube([knee, knee.lerp(top, 0.5) + V3((s * 0.010, 0, 0)), top], 0.0085, dark, n=8)
        arch = [ball + V3((x * 0.062, 0, 0.145 * math.sqrt(max(0.0, 1 - abs(x) ** 2.6)))) for x in np.linspace(-1, 1, 17)]
        k.tube([ball + V3((-0.062, 0, 0)), *arch, ball + V3((0.062, 0, 0))], 0.0055, steel, n=8)
        k.box((0.126, 0.052, 0.009), ball, steel, 0.004)
    S.move(k.ob(f"{n}_saddle"), lambda g: h.solve(g)["body"], scale=h.go.size != 1)
    k, p = Kit(), lambda x, y, z: (x, *B._h(y, z))                                 # cương đầu
    for s in (-1, 1):
        strap(k, tree, [p(0, -1.060, 2.050), p(s * 0.065, -1.105, 1.990), p(s * 0.095, -1.165, 1.880), p(s * 0.085, -1.235, 1.760), p(s * 0.060, -1.330, 1.610), p(s * 0.050, -1.408, 1.505)], dark, 0.017)
        strap(k, tree, [p(0, -1.045, 2.045), p(s * 0.065, -1.065, 1.930), p(s * 0.065, -1.060, 1.820), p(s * 0.040, -1.085, 1.745), p(0, -1.090, 1.735)], dark, 0.012)
        ring = V3(p(s * 0.061, -1.412, 1.498))
        k.tube([ring + V3((s * 0.004, 0.030 * math.cos(a), 0.030 * math.sin(a))) for a in np.linspace(0, tau, 25)], 0.0036, steel, n=7)
        k.ball(ring, 0.009, steel, 10)
    strap(k, tree, [p(-0.085, -1.125, 1.965), p(-0.062, -1.185, 1.990), p(0, -1.200, 1.990), p(0.062, -1.185, 1.990), p(0.085, -1.125, 1.965)], dark, 0.019, 0.005)
    c, v = V3(p(0, -1.330, 1.655)), V3((0, -0.72, 0.69))
    ring = [c + V3((0.060 * math.cos(a), 0, 0)) + v * 0.062 * math.sin(a) for a in np.linspace(0, tau, 15)]
    strap(k, tree, ring, dark, 0.021, 0.004, 64)
    S.move(k.ob(f"{n}_bridle"), lambda g: h.solve(g)["head"], scale=h.go.size != 1)
    bits = [V3(p(s * 0.066, -1.412, 1.498)) for s in (-1, 1)]
    nu, ring6 = 26, 6

    def line(g):
        sol, out = h.solve(g), []
        ends = reins(g) if reins else None
        for i, s in enumerate((-1, 1)):
            a = sol["head"] @ bits[i]
            if ends:
                b = V3(ends[i])
                sag = 0.035 + 0.02 * math.sin(g * 0.3 + i)
                pts = [a.lerp(b, u) - V3((0, 0, sag * 4 * u * (1 - u))) for u in np.linspace(0, 1, nu)]
            else:
                b = sol["neck1"] @ V3((0, -0.60, 1.735))
                m1 = sol["neck2"] @ V3((s * 0.125, -0.93, 1.66))
                m2 = sol["neck1"] @ V3((s * 0.150, -0.72, 1.60))
                pts = [V3(q) for q in _smooth_path([a, m1, m2, b], nu)]
            for j, q in enumerate(pts):
                t = (pts[min(nu - 1, j + 1)] - pts[max(0, j - 1)]).normalized()
                e1 = t.cross(V3((0, 0, 1))).normalized()
                e2 = e1.cross(t)
                out += [q + e1 * 0.0026 * math.cos(w) + e2 * 0.0080 * math.sin(w) for w in np.linspace(0, tau, ring6, endpoint=False)]
        return np.array([tuple(q) for q in out])
    faces = []
    for r in range(2):
        for i in range(nu - 1):
            for j in range(ring6):
                a, b = r * nu * ring6 + i * ring6 + j, r * nu * ring6 + i * ring6 + (j + 1) % ring6
                faces.append((a, b, b + ring6, a + ring6))
    W.morph(S, f"{n}_reins", line, np.array(faces), dark, shadow=True)


def rider(go, solve, *, look=(0.0, -6.0, 1.9), seed=3, lean=0.0, sit=None):
    """Người ngồi trên yên: dict base/drive/root cho S.person. Kiểu đi quyết định cách ngồi; sit(khung) 0..1 = ngồi hẳn xuống dù ngựa đang chạy."""
    kind = "rest" if isinstance(go, G.Rest) else go.kind
    base = {"rest": (2, 2, 0), "walk": (3, 2, 1), "trot": (15, 5, 2), "canter": (12, 6, 3), "gallop": (34, 10, 5)}[kind]

    def root(g):
        m = solve(g)["body"]
        return Matrix.Translation(m.translation) @ m.to_3x3().normalized().to_4x4()

    def state(f):
        t = go.phase(f)
        up, fwd, pit = 0.0, 0.0, 0.0
        if kind == "trot":                                                         # nhấp yên: một nhịp nhổm, một nhịp ngồi mỗi chu kỳ
            r = (0.5 - 0.5 * math.cos(tau * (t - 0.12))) * (1 - (sit(f) if sit else 0))
            up, fwd, pit = 0.105 * r, -0.055 * r, 5 * r
        elif kind == "walk":
            fwd, pit = 0.012 * math.sin(2 * tau * t), 1.5 * math.sin(2 * tau * t)
        elif kind == "canter":
            up, pit = 0.022 * (1 + math.cos(tau * (t - 0.8))), 5 * math.cos(tau * (t - 0.5))
        elif kind == "gallop":
            up, fwd, pit = 0.125 + 0.020 * math.cos(tau * (t - 0.4)), -0.050, -3 * math.cos(tau * (t - 0.5))
        s = {"pel": SEAT + V3((0, 0.030 + fwd, 0.088 + up)), "pelr": (base[0] + pit + lean, 0, 0), "sp": (base[1], 0, 0), "ch": (base[2], 0, 0), "splayR": 27.0, "splayL": 27.0, "toeR": 0.0, "toeL": 0.0}
        for q, x in (("R", -1), ("L", 1)):
            give = 0.010 * math.sin(tau * t * (2 if kind == "trot" else 1) + 0.5) if kind != "rest" else 0.0
            s |= {f"ft{q}": V3((x * FOOT.x, FOOT.y, FOOT.z + give * 0.3)), f"ftr{q}": MC.euler(MC.rot(0, x * 14) @ MC.rot(-9 - 260 * give)), f"mtp{q}": 0.0}
        c = MC.trunk(s)[2]
        for q, x in (("R", -1), ("L", 1)):
            had, hap = V3((-x * 0.22, -0.95, -0.16)), V3((-x * 0.95, 0.20, -0.22))
            p = HAND + V3((0, 0.030 * math.sin(2 * tau * t) if kind in ("walk", "canter") else 0, 0.035 if kind == "gallop" else 0))
            s |= {f"ha{q}": MC.grip((x * p.x, p.y, p.z), had, hap, q), f"had{q}": had, f"hap{q}": hap, f"pol{q}": MC.fold(c, q, None, (0, 0.35, -1), 0.45), f"curl{q}": 0.96, f"on{q}": 0.0, f"elb{q}": 15.0}
        return MC.tether(s)
    b = {**moves.bases()["SEATED_BIKE"], "look": look, **moves.mood("focus", 0.5)}
    m = MC._act(b, state, root=root)
    return m.plus(moves.idle("relaxed", seed, arms=False, shift=False, look=False, k=0.6))


def holds(m, h):
    """Hàm(khung) → chỗ hai nắm tay cầm cương của người cưỡi m trên ngựa h."""
    return lambda g: [m["root"](g) @ V3((x * HAND.x, HAND.y, HAND.z)) for x in (-1, 1)]


def pat(m, h, f0, f1, side="L"):
    """Tay rời cương, vỗ cổ ngựa hai cái rồi trở lại. Trả về Move mới."""
    x = 1 if side == "L" else -1
    one, two = (beats.stroke(f0 + d, up=8, hold=2, down=8) for d in (12, 27))
    hit = lambda g: max(one(g), two(g))  # noqa: E731
    spot = lambda g: h.solve(g)["neck0"] @ V3((x * (0.215 + 0.13 * (1 - hit(g))), -0.63, 1.50 + 0.03 * (1 - hit(g))))
    w = lambda g: beats.ease((g - f0) / 9) * (1 - beats.ease((g - f1 + 10) / 10))
    return m.but(side, **moves.hand_on(spot, side, had=(-x * 0.30, -0.80, -0.50), hap=(-x * 0.95, 0.10, -0.15), root=m["root"], body=m.pose, curl=0.15, w=w))


__all__ = ["bpy"]
