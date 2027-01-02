"""Ống thông từ tai giữa xuống họng của phim `ears`: khe niêm mạc xẹp, bật mở; miệng ống trên thành họng mũi. 1 đơn vị = 1 cm, cùng hệ với ears_kit.

s chạy 0 (eo ống, sát khoang tai) → 1 (miệng ống ở họng). wide(s, khung) 0..1 = khe mở bao nhiêu, mảng s vào mảng ra."""
import math

import belly_water as W
import body_kit as BK
import ears_kit as E
import numpy as np
import props as Q
import rig as R
from mathutils import Vector
from mathutils.noise import fractal

TOP, LOW = np.array((1.36, 0.86, -0.34)), np.array((3.05, 2.25, -1.62))            # hai đầu đoạn sụn của ống
LIP = 0.46                                                                         # nửa chiều cao khe ở miệng ống
NS, NM, NA = 96, 50, 104


def centre(s):
    """Trục ống: hơi cong như thật."""
    s = np.asarray(s, float)[..., None]
    return TOP + (LOW - TOP) * s + np.array((0.10, -0.06, 0.13)) * np.sin(math.pi * s)


def axes(s):
    """(dọc ống về phía họng, ngang khe, dọc khe)."""
    t = centre(np.asarray(s, float) + 0.01) - centre(np.asarray(s, float) - 0.01)
    t /= np.linalg.norm(t, axis=-1, keepdims=True)
    v = np.array((0, 0, 1.0)) - t * t[..., 2:3]
    v /= np.linalg.norm(v, axis=-1, keepdims=True)
    return t, np.cross(t, v), v


def tall(s):
    return 0.125 + (LIP - 0.125) * np.asarray(s, float) ** 0.75


def half(s, o):
    """Nửa bề ngang khe."""
    s = np.asarray(s, float)
    return 0.112 * (1 - BK.sm(s, 0.0, 0.24)) + 0.0010 + np.maximum(o, 0) * (0.13 + 0.13 * s)


def point(s, u=0.0, v=0.0):
    """Điểm trong lòng ống: u ngang, v dọc khe."""
    t, a, b = axes(s)
    return Vector(centre(s) + a * u + b * v + t * 0)


def _crook(v, s):
    return 0.055 * np.sin(v * 7.5 + 2.2 * s) * (0.3 + 0.7 * s)


def tube(S, wide, *, purse=None, shake=None, name="eustachian", throat=True, mat=None):
    """Cả ống và vùng họng quanh miệng ống, một mặt liền. purse(khung) 0..1 = mép miệng ống bị hút tụt vào; shake(khung) = rung nhẹ (cm)."""
    purse, shake = purse or (lambda _g: 0.0), shake or (lambda _g: 0.0)
    a = np.linspace(0, math.tau, NA, endpoint=False)[None]
    s = np.linspace(0, 1, NS)[:, None]
    ca, sa = np.cos(a), np.sin(a)
    rough = np.array([[fractal(Vector((2.2 * q[0], 2.2 * q[1], 2.2 * q[2])), 0.9, 2.1, 4) for q in row] for row in (centre(s[:, 0])[:, None] + 0.3 * np.stack([ca * 0 + ca, sa, 0 * ca], -1))])
    fold = 0.020 * np.sin(7 * a + 2.0 * np.sin(6 * s)) + 0.011 * np.sin(15 * a + 9 * s) + 0.045 * rough     # nếp dọc của niêm mạc
    t, side, up = (q[:, None] for q in axes(s[:, 0]))
    c, H = centre(s[:, 0])[:, None], tall(s)
    mu = np.linspace(0, 1, NM + 1)[1:, None] ** 1.25 * math.asinh(3.4 / LIP)
    far = np.sinh(mu) * LIP                                                        # cách mép khe bao xa
    t1, a1, b1 = axes(1.0)
    c1 = centre(1.0)
    arch = BK.sm(sa, -0.35, 0.55) * (0.75 + 0.25 * ca)                              # gờ vòi ôm phía trên và phía sau miệng ống như móng ngựa
    bulge = 0.30 * arch * np.exp(-((far - 0.40) / 0.24) ** 2) + 0.10 * (1 - arch) * np.exp(-((far - 0.32) / 0.2) ** 2)
    lumps = np.array([[fractal(Vector((1.1 * f * x, 1.1 * f * z, 3.0)), 0.9, 2.1, 5) for x, z in zip(ca[0], sa[0], strict=True)] for f in far[:, 0]]) * BK.sm(far, 0.05, 0.7)
    pucker = 0.020 * np.sin(13 * a + 1.2 * np.sin(3 * a)) * np.exp(-far / 0.30)

    def fn(g):
        o = wide(s[:, 0], g)[:, None]
        w, tr = half(s, o), shake(g)
        open_ = BK.sm(w, 0.01, 0.12)
        v = H * sa * (1 + fold * 0.6 * open_)
        u = w * ca * np.abs(ca) ** (0.25 * open_) * (1 + 2.6 * fold * open_) + _crook(H * sa, s) * (1 - 0.55 * open_) + tr * np.sin(9 * s + 3 * sa) * (0.4 + 0.6 * s)
        flare = 1 + 0.34 * np.exp(-s / 0.018)                                       # mép trên loe ra, ăn vào thành khoang tai
        u, v = u * flare, v * flare
        tub = c + side * u[..., None] + up * v[..., None]
        if not throat:
            return tub.reshape(-1, 3)
        w1, p = half(1.0, wide(np.array([1.0]), g)[0]), purse(g)
        v2 = LIP * np.cosh(mu) * sa
        u2 = (w1 * np.exp(-1.7 * mu) + LIP * np.sinh(mu)) * ca + _crook(LIP * sa, 1.0) * np.exp(-2.2 * mu) * (1 - 0.55 * BK.sm(w1, 0.01, 0.12))
        d = 0.15 * (1 - np.exp(-far / 0.10)) + bulge * (1 + 0.15 * p) + 0.11 * lumps + pucker * (0.6 + 1.4 * p) + 0.045 * far ** 2 - 0.20 * p * np.exp(-(far / 0.26) ** 2) + tr * 1.4 * np.exp(-far / 0.3) * np.sin(2 * a)
        plate = c1 + a1 * u2[..., None] + b1 * v2[..., None] + t1 * d[..., None]
        return np.concatenate([tub.reshape(-1, 3), plate.reshape(-1, 3)])
    n = NS + (NM if throat else 0)
    m = mat or E.tissue("tube_mucosa", (0.40, 0.085, 0.080), (0.80, 0.33, 0.28), amount=0.75, scale=4.5, wet=1.0, rough=0.20, bump=0.35, sss=0.07, fine=2.8)
    ob = W.morph(S, Q.tagged(name), fn, np.array(BK.grid_faces(n, NA)), m, shadow=True)
    ob.data.polygons.foreach_set("use_smooth", [True] * len(ob.data.polygons))
    return ob


def slime(name="mucus"):
    """Nhầy trong: nhìn xuyên, mép bóng."""
    m = R.solid(Q.tagged(name), (0.95, 0.80, 0.70), rough=0.06, trans=0.82, ior=1.36, coat=1.0)
    return m


def threads(S, wide, rows, *, snap=0.55, name="mucus_threads"):
    """Sợi nhầy bắc ngang khe: căng mảnh dần khi khe mở rồi đứt ở độ mở `snap`. rows = [(s, v phần chiều cao, dày)]."""
    seg, k = 15, 6
    x, ang = np.linspace(-1, 1, seg), np.linspace(0, math.tau, k, endpoint=False)
    r0 = np.array([q[2] for q in rows])
    base = [(float(q[0]), *axes(float(q[0])), float(q[1]) * float(tall(q[0]))) for q in rows]

    def fn(g):
        out = []
        for i, (s, t, side, up, v) in enumerate(base):
            o = float(wide(np.array([s]), g)[0])
            w = float(half(s, o)) * math.sqrt(max(0.0, 1 - (v / float(tall(s))) ** 2))
            gone = max(0.0, (o - snap * (0.8 + 0.4 * ((i * 0.618) % 1))) / 0.25)
            reach = np.clip(np.abs(x), min(1.0, gone), 1)                          # đứt ở giữa rồi co về hai thành
            px = np.sign(x) * reach * w
            thin = r0[i] * min(1.0, 0.035 / max(w, 0.004)) * (0.35 + 0.65 * np.abs(x) ** 2) * (np.abs(x) > min(1.0, gone) - 1e-6) * min(1.0, max(0.02, o / 0.22))
            mid = centre(s) + side * px[:, None] + side * float(_crook(v, s)) * (1 - 0.55 * min(1, w / 0.12)) + up * (v - 0.10 * w * (1 - x ** 2) + w * 0.55 * math.sin(i * 2.4 + 0.7) * x)[:, None]
            out.append(mid[:, None] + (up * np.cos(ang)[:, None] + t * np.sin(ang)[:, None])[None] * thin[:, None, None])
        return np.stack(out).reshape(-1, 3)
    f = [((i * seg + j) * k + q, (i * seg + j) * k + (q + 1) % k, (i * seg + j + 1) * k + (q + 1) % k, (i * seg + j + 1) * k + q) for i in range(len(rows)) for j in range(seg - 1) for q in range(k)]
    return W.morph(S, Q.tagged(name), fn, np.array(f), slime(f"{name}_m"))


def plug():
    """Khoang tai ở đầu trên của ống, nhìn từ họng lên: niêm mạc thay vì khoảng trống."""
    t = axes(0.0)[0]
    return Q.Kit().ball(tuple(centre(0.0) - t * 0.42), 0.46, E.tissue("far_room", (0.40, 0.11, 0.09), (0.80, 0.36, 0.28), scale=5), 30).ob(Q.tagged("far_room"))


def spray(S, f0, s, n=70, *, seed=4, rate=1 / 90, name="mucus_drops"):
    """Giọt nhầy li ti bật ra khi khe mở ở khung f0, bay về phía họng."""
    rnd = np.random.default_rng(seed)
    t, side, up = axes(s)
    p0 = centre(s) + up * rnd.uniform(-0.8, 0.8, (n, 1)) * float(tall(s)) + side * rnd.normal(0, 0.02, (n, 1))
    v0 = t * rnd.uniform(0.5, 4.5, (n, 1)) + side * rnd.normal(0, 1.3, (n, 1)) + up * rnd.normal(0, 1.1, (n, 1))
    r = 0.003 + 0.012 * rnd.uniform(0, 1, n) ** 2.5

    def fn(g):
        q = max(0.0, (g - f0) * rate) * 6
        k = (1 - math.exp(-2.2 * q)) / 2.2
        return p0 + v0 * k + np.array((0, 0, -0.5)) * q * q, r * (q > 0) * min(1.0, q * 4), v0 * 0.02 * math.exp(-2.2 * q)
    return W.beads(S, Q.tagged(name), fn, slime(f"{name}_m"), 2)


def mist(S, head, *, n=900, span=0.5, seed=8, name="moist_air", size=(0.0005, 0.0019), lane=0.75, wide=None, power=1.0, eye=None):
    """Không khí ẩm trong ống: hạt sương li ti trôi theo dòng. head(khung) = đầu dòng đang tới đâu (s, có thể vượt 1 = đã ra họng, hoặc đi ngược)."""
    rnd = np.random.default_rng(seed)
    lag, q, a = rnd.uniform(0, 1, n) ** 1.3 * span, np.sqrt(rnd.uniform(0, 1, n)) * lane, rnd.uniform(0, math.tau, n)
    r, ph = rnd.uniform(*size, n), rnd.uniform(0, 6.28, n)

    def at(g):
        s = head(g) - lag
        on = (s > 0.0) & (s < 1.7)
        sc = np.clip(s, 0, 1)
        t, side, up = axes(sc)
        o = wide(sc, g) if wide else np.ones(n)
        spread = 1 + 2.2 * np.clip(s - 1, 0, 1)
        v, w = q * np.sin(a) * tall(sc) * spread, q * np.cos(a) * half(sc, o) * spread
        c = centre(sc) + t * (np.clip(s - 1, 0, 1) * 2.4)[:, None] + side * (w + 0.010 * np.sin(g * 0.2 + ph))[:, None] + up * (v + 0.010 * np.cos(g * 0.17 + ph))[:, None]
        near = BK.sm(s, eye(g) + 0.06, eye(g) + 0.20) if eye else 1.0               # hạt sát ống kính nở thành đĩa trắng: bỏ
        return c, r * near * on * BK.sm(s, 0.0, 0.05) * (1 - BK.sm(s, 1.35, 1.7))

    def fn(g):
        c, rr = at(g)
        b, _r = at(g - 1)
        return c, rr, (c - b) * 9
    m = R.solid(Q.tagged(f"{name}_m"), (0.92, 0.78, 0.70), rough=0.5, alpha=0.45, glow=0.10 * power)
    ob = W.beads(S, Q.tagged(name), fn, m, 1)
    ob["grain"] = 1
    return ob
