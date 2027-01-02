"""Đồ nghề của phim `whip`: chiếc roi da bện và cách nó cong.

Roi là một sợi dây không co giãn. Hình của nó ở mỗi khung chỉ là góc hướng theo chiều dài θ(s), cộng dồn từng đoạn bằng nhau nên độ dài luôn
đúng. Cú lắc ở cổ tay là một bước nhảy góc chạy dọc dây: chỗ bước nhảy đang đi qua chính là vòng roi, và nó chạy nhanh dần vì roi thon dần."""
import math
from functools import lru_cache

import belly_water as BW
import body_kit as BK
import bpy
import numpy as np
import places_kit as P
import props as Q
import rig as R
from mathutils import Matrix, Vector

sm = BK.sm
HILT, GRIP = 0.245, 0.120                                                          # cán cứng dài bao nhiêu, tay nắm cách đầu cán bao nhiêu
AWAY = 8                                                                           # số sợi bện mỗi chiều: xem plait()
LEATHER = ((0.150, 0.050, 0.014), (0.330, 0.135, 0.042))
DARK = ((0.030, 0.011, 0.005), (0.105, 0.036, 0.013))


def girth(s, length, fat=1.0):
    """Bán kính ở chiều dài s: núm đầu cán, cán, nút cuối cán, thân thon dần, dải da mỏng (fall), sợi nổ (cracker)."""
    a = length
    xs = [0, 0.006, 0.018, 0.032, 0.042, 0.052, 0.120, 0.226, 0.236, 0.250, 0.262, 0.275, 0.34, 0.30 * a, 0.55 * a, 0.765 * a, 0.772 * a, 0.780 * a, 0.90 * a, 0.945 * a, 0.95 * a, a]
    rs = [0.004, 0.0150, 0.0205, 0.0195, 0.0140, 0.0118, 0.0128, 0.0125, 0.0158, 0.0172, 0.0155, 0.0122, 0.0118, 0.0098, 0.0072, 0.0046, 0.0056, 0.0034, 0.0027, 0.0022, 0.0019, 0.0013]
    return np.interp(np.asarray(s, float), xs, rs) * fat


class Line:
    """Đường tim của roi. hand(khung) → điểm nắm (Vector); aim = hướng ngang (x, y) mà roi quất tới.

    rest = dáng đầu [(u, góc độ)]: 0 = chỉ tới trước, 90 = lên trời, 180 = ra sau, −90 = xuống đất.
    flicks = [(khung bắt đầu, số khung chạy hết roi, dáng sau khi vòng đi qua, (bán kính vòng ở cán, ở đầu roi), tăng tốc)]."""

    def __init__(self, hand, aim, rest, flicks=(), *, length=2.5, fat=1.0, n=260, floor=0.0, side=None, wave=None):
        self.hand, self.length, self.fat, self.n, self.floor, self.wave = hand, length, fat, n, floor, wave
        way = None if callable(aim) else Vector((aim[0], aim[1], 0)).normalized()
        self.aim = aim if callable(aim) else (lambda _g: way)
        self.s = np.linspace(0, length, n)
        self.u = np.clip((self.s - HILT) / (length - HILT), 0, 1)
        self.rest, self.flicks, self.side = self._shape(rest), [(f0, t, self._shape(a), r, k) for f0, t, a, r, k in flicks], side
        self.r = girth(self.s, length, fat)
        self.at = lru_cache(None)(self._at)

    def _shape(self, rows):
        x, y = zip(*rows, strict=True)
        return np.radians(np.interp(self.u, x, y))

    def when(self, i, u=1.0):
        """Khung mà vòng thứ i đi tới chỗ u (0 = cán, 1 = đầu roi)."""
        f0, t, _a, _r, k = self.flicks[i]
        return f0 + t * (1 - math.exp(-k * u)) / (1 - math.exp(-k))

    def where(self, i, g):
        """Vòng thứ i đang ở chỗ u nào tại khung g."""
        f0, t, _a, _r, k = self.flicks[i]
        q = min(1.0, max(0.0, (g - f0) / t)) * (1 - math.exp(-k))
        return min(1.0, -math.log(max(1e-6, 1 - q)) / k)

    def angle(self, g):
        th, was = self.rest.copy(), self.rest
        for f0, t, goal, r, k in self.flicks:
            e = 1 - math.exp(-k)
            mid = f0 + t * (1 - np.exp(-k * self.u)) / e                           # lúc vòng đi qua từng đoạn
            slow = t * k * np.exp(-k * self.u) / e / (self.length - HILT)          # khung cho mỗi mét: nhỏ dần = nhanh dần
            span = (r[0] + (r[1] - r[0]) * self.u) * np.maximum(np.abs(goal - was), 0.35)
            x = np.clip((g - mid) / np.maximum(span * slow, 0.5) + 0.5, 0, 1)
            th += (goal - was) * (0.55 * x + 0.45 * x * x * (3 - 2 * x))
            was = goal
        if self.wave:
            th = th + self.wave(self.u, g)
        return th

    def _at(self, g):
        """(n, 3) điểm đường tim, (n, 3) hướng. Chạm đất thì bò theo mặt đất, không xuyên."""
        th, a = self.angle(g), self.aim(g)
        w = self.side(self.u, g) if self.side else np.zeros(self.n)
        left = Vector((-a.y, a.x, 0))
        c, s, cw, sw = np.cos(th), np.sin(th), np.cos(w), np.sin(w)
        d = np.stack([c * cw * a.x + sw * left.x, c * cw * a.y + sw * left.y, s * cw], 1)
        ds = self.length / (self.n - 1)
        p0 = np.array(self.hand(g), float) - d[0] * GRIP
        p = p0 + np.concatenate([np.zeros((1, 3)), np.cumsum((d[1:] + d[:-1]) / 2, 0)]) * ds
        if self.floor is None or (p[:, 2] > self.floor + self.r).all():
            return p, d
        p, d = [p0], d.copy()
        for i in range(1, self.n):
            v, low = d[i], self.floor + self.r[i]
            z = p[-1][2] + v[2] * ds
            if z < low:
                up = min(0.9, max(-0.9, (low - p[-1][2]) / ds))
                h = np.array([v[0], v[1], 0.0])
                if np.linalg.norm(h) < 0.25:                                       # rơi thẳng xuống thì đổ dài theo hướng quất
                    h = h + 0.5 * np.array([a.x, a.y, 0.0])
                v = h / np.linalg.norm(h) * math.sqrt(1 - up * up) + np.array([0, 0, up])
                d[i] = v
            p.append(p[-1] + v * ds)
        return np.array(p), d

    def point(self, g, u):
        """Điểm trên roi, u = phần chiều dài kể từ cuối cán."""
        p = self.at(g)[0]
        x = (HILT + u * (self.length - HILT)) / self.length * (self.n - 1)
        i = min(self.n - 2, int(x))
        return Vector(p[i] + (p[i + 1] - p[i]) * (x - i))

    def hilt(self, g):
        """Hướng cán (từ núm ra thân roi); chỉ cần góc, chưa cần biết bàn tay ở đâu."""
        a, th = self.aim(g), float(self.angle(g)[0])
        return Vector((a.x * math.cos(th), a.y * math.cos(th), math.sin(th)))


class Lay:
    """Roi nằm yên theo một đường cho sẵn (trên bàn, trong tay thợ): rải đều điểm cho đúng chiều dài."""

    def __init__(self, pts, *, length=2.5, fat=1.0, n=900, r=None):
        from garments import smooth_path  # noqa: PLC0415
        q = np.array([tuple(p) for p in smooth_path([Vector(p) for p in pts], n * 2)], float)
        arc = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))])
        self.length, self.fat, self.n = min(length, arc[-1]) if length else arc[-1], fat, n
        self.s = np.linspace(0, self.length, n)
        p = np.stack([np.interp(self.s, arc, q[:, k]) for k in range(3)], 1)
        d = np.gradient(p, axis=0)
        self.p, self.d, self.r = p, d / np.linalg.norm(d, axis=1, keepdims=True), r(self.s) if r else girth(self.s, self.length, fat)
        self.at = lambda _g: (self.p, self.d)
        self.aim = lambda _g: Vector((1, 0, 0))


def clasp(line, root, fore, *, least=52.0):
    """Hướng bàn tay và lòng bàn tay để nắm được cán, hệ của người. fore(khung) = hướng cẳng tay (hệ của người); cán nằm chéo trong lòng bàn tay như người thật nắm roi."""
    @lru_cache(None)
    def both(g):
        h = (root(g).to_3x3().normalized().inverted() @ line.hilt(g)).normalized()
        d = Vector(fore(g) if callable(fore) else fore).normalized()
        side = d - h * d.dot(h)
        if side.length < 0.25:
            side = side + 0.35 * (Vector((0, 0, 1)) - h * h.z)
        side.normalize()
        a = math.atan2(d.dot(side), d.dot(h))
        a = min(math.radians(180 - least), max(math.radians(least), a))
        d = h * math.cos(a) + side * math.sin(a)
        return d, h.cross(d).normalized()
    return (lambda g: both(g)[0]), (lambda g: both(g)[1])


# ================================================================ da bện
def plait(u, v):
    """Hai chùm sợi chéo đan trên–dưới. u = vòng quanh (0..1), v = dọc thân (ô). → (độ nhô 0..1, sợi nào đang ở trên)."""
    p, q = u * AWAY + v, u * AWAY - v
    top = (np.floor(p) + np.floor(q)) % 2
    a, b = (1 - np.abs(2 * (x - np.floor(x)) - 1) ** 2.4 for x in (p, q))
    return np.where(top < 0.5, a * (0.62 + 0.38 * np.sqrt(np.maximum(b, 0))), b * (0.62 + 0.38 * np.sqrt(np.maximum(a, 0)))), top


def braid_mat(name, dark, light, *, two=0.0, bump=0.9, dist=0.0016, rough=0.42, coat=0.22):
    """Da thuộc bện: sợi nhô, khe tối, vài sợi sẫm hơn. Đọc thuộc tính bu, bv, bh (bh > 0: lưới đã nặn sẵn sợi, chỉ tô khe)."""
    def make(n):
        m, nt, p = R._nodes(n)

        def attr(k):
            a = nt.nodes.new("ShaderNodeAttribute")
            a.attribute_name = k
            return a.outputs["Fac"]
        M = lambda op, *v, **k: P._m(nt, op, *v, **k)  # noqa: E731
        u, v = M("MULTIPLY", attr("bu"), float(AWAY)), attr("bv")
        a, b = M("ADD", u, v), M("SUBTRACT", u, v)
        top = M("FLOORED_MODULO", M("ADD", M("FLOOR", a), M("FLOOR", b)), 2.0)
        prof = lambda x: M("SUBTRACT", 1.0, M("POWER", M("ABSOLUTE", M("SUBTRACT", M("MULTIPLY", M("FRACT", x), 2.0), 1.0)), 2.4))  # noqa: E731
        pa, pb = prof(a), prof(b)
        over = lambda x, y: M("MULTIPLY", x, M("ADD", 0.62, M("MULTIPLY", M("SQRT", M("MAXIMUM", y, 0.0)), 0.38)))  # noqa: E731
        h = M("ADD", M("MULTIPLY", over(pa, pb), M("SUBTRACT", 1.0, top)), M("MULTIPLY", over(pb, pa), top))
        rest = R._coords(nt, (1, 1, 1), "rest")
        fine = R._noise(nt, rest, 260, 4, 0.65)
        wide = R._noise(nt, rest, 9, 3, 0.6)
        base = P._mix(nt, M("ADD", M("MULTIPLY", fine, 0.45), M("MULTIPLY", wide, 0.55)), tuple(dark), tuple(light))
        if two:                                                                    # một chùm sợi da sẫm: mắt thấy ngay các sợi đan nhau
            base = P._mix(nt, M("MULTIPLY", top, two), base, tuple(c * 0.22 for c in dark))
        gap = M("SUBTRACT", 1.0, M("POWER", M("MAXIMUM", h, 0.0), 0.55), clamp=True)
        base = P._mix(nt, M("MULTIPLY", gap, 0.92), base, (0.008, 0.004, 0.002))
        nt.links.new(base, p.inputs["Base Color"])
        nt.links.new(M("ADD", rough, M("MULTIPLY", M("SUBTRACT", fine, 0.5), 0.5)), p.inputs["Roughness"])
        p.inputs["Coat Weight"].default_value, p.inputs["Coat Roughness"].default_value = coat, 0.30
        R._bump(nt, p, M("ADD", h, M("MULTIPLY", fine, 0.10)), bump, dist)
        return m
    return Q.mat(name, make)


def strip_mat():
    return Q.grain("whip_fall", (0.23, 0.115, 0.042), (0.42, 0.235, 0.100), scale=420, bump=0.3, dist=0.0004, rough=0.62)


def cord_mat():
    return Q.grain("whip_cracker", (0.52, 0.42, 0.27), (0.80, 0.70, 0.50), scale=900, bump=0.5, dist=0.0003, rough=0.85)


def skin(S, name, line, *, seg=16, carve=False, two=(0.9, 0.0), tuft=34, dark=LEATHER, shadow=True, still=False):
    """Thịt của roi quanh đường tim `line`. carve = nặn sợi vào lưới (cận cảnh, lưới dày). still = một khung, không làm hoạt hình."""
    n, r0 = line.n, line.r
    a = np.linspace(0, 1, seg + 1)
    cell = np.concatenate([[0], np.cumsum(AWAY / (2 * math.pi * np.maximum((r0[1:] + r0[:-1]) / 2, 0.0022)) * np.diff(line.s) * 0.52)])
    bu, bv = np.tile(a, n), np.repeat(cell, seg + 1)
    plaited = np.repeat(1 - sm((line.s / line.length - 0.765) / 0.006) if line.length > 1.2 else np.ones(n), seg + 1).reshape(n, seg + 1)
    amp = (plait(bu, bv)[0].reshape(n, seg + 1) - 0.55) * 0.13 * plaited if carve else 0.0
    flat = np.array([1.0 + 0.9 * sm((q - 0.775) / 0.01) * (1 - sm((q - 0.935) / 0.02)) for q in line.s / line.length]) if line.length > 1.2 else np.ones(n)   # dải fall dẹt như dây giày
    twist = 1 + 0.16 * np.sin(2 * (a[None] * math.tau + line.s[:, None] * 900)) * ((line.s / line.length > 0.95) & (line.length > 1.2))[:, None]
    rad = r0[:, None] * (1 + amp) * twist
    ca, sa = np.cos(a * math.tau), np.sin(a * math.tau)

    def co(g):
        p, d = line.at(g)
        f = line.aim(g)
        b = np.tile(np.array([-f.y, f.x, 0.0]), (n, 1))
        if isinstance(line, Lay):
            b = np.cross(np.tile([0, 0, 1.0], (n, 1)), d)
        b -= d * (b * d).sum(1, keepdims=True)
        b /= np.maximum(np.linalg.norm(b, axis=1, keepdims=True), 1e-6)
        c = np.cross(d, b)
        out = p[:, None] + (b[:, None] * ca[None, :, None] * flat[:, None, None] + c[:, None] * sa[None, :, None] / flat[:, None, None]) * rad[:, :, None]
        return out.reshape(-1, 3)
    faces = BW.grid_faces(n, seg + 1)
    mats = [braid_mat("whip_hilt", *DARK, two=0.0) if not two[0] else braid_mat("whip_hilt", *dark, two=two[0]), braid_mat("whip_thong", *dark, two=two[1]), strip_mat(), cord_mat()]
    attrs = {"bu": bu, "bv": bv}
    if still:
        ob = P.put(name, P.quads(name, co(0), faces, mats[0]))
        for k, v in attrs.items():
            ob.data.attributes.new(k, "FLOAT", "POINT").data.foreach_set("value", np.asarray(v, np.float32))
    else:
        ob = BW.morph(S, name, co, faces, mats[0], attrs, shadow)
    for m in mats[1:]:
        ob.data.materials.append(m)
    mid = np.repeat((line.s[1:] + line.s[:-1]) / 2, seg)
    q = mid / line.length
    ob.data.polygons.foreach_set("material_index", np.where((mid < 0.272) | (line.length < 1.2), 0, np.where(q < 0.772, 1, np.where(q < 0.945, 2, 3))).astype(np.int32))
    rest = np.stack([np.repeat(line.s, seg + 1), np.tile(ca, n) * rad.ravel(), np.tile(sa, n) * rad.ravel()], 1)
    ob.data.attributes.new("rest", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", rest.astype(np.float32).ravel())
    if tuft:
        fray(S, f"{name}_tuft", line, tuft, still)
    return ob


def fray(S, name, line, n=34, still=False, *, long=0.055, r=0.00042, seed=4, open_=None):
    """Chùm tua ở đầu sợi nổ: từng sợi xoè ra rồi chụm lại theo tốc độ đầu roi."""
    rnd, m = np.random.default_rng(seed), 7
    a, k, ln = rnd.uniform(0, math.tau, n), np.sqrt(rnd.uniform(0.02, 1, n)), long * rnd.uniform(0.55, 1.1, n)
    t, ph = np.linspace(0, 1, m), rnd.uniform(0, 6.28, n)
    tri = np.linspace(0, math.tau, 4)[:3]

    def co(g):
        p, d = line.at(g)
        e, back = d[-1], d[-7]
        wide = (open_(g) if open_ else 0.42)
        b = np.cross(e, [0.3, 0.2, 0.93])
        b /= np.linalg.norm(b)
        c = np.cross(e, b)
        out = b[None] * np.cos(a)[:, None] + c[None] * np.sin(a)[:, None]
        lag = (e - back) * 0.9
        x = p[-1] + ln[:, None, None] * (t[None, :, None] * e + (t[None, :, None] ** 1.5) * wide * (k[:, None] * out)[:, None] + (t[None, :, None] ** 2) * 0.5 * lag + 0.05 * (np.sin(t[None] * 7 + ph[:, None]))[:, :, None] * c)
        rr = r * (1 - 0.6 * t)[None, :, None, None]
        ring = b[None] * np.cos(tri)[:, None] + c[None] * np.sin(tri)[:, None]
        return (x[:, :, None] + ring[None, None] * rr).reshape(-1, 3)
    i, j, q = (z.ravel() for z in np.meshgrid(np.arange(n), np.arange(m - 1), np.arange(3), indexing="ij"))
    at = lambda jj, qq: (i * m + jj) * 3 + qq % 3  # noqa: E731
    faces = np.stack([at(j, q), at(j, q + 1), at(j + 1, q + 1), at(j + 1, q)], 1)
    if still:
        return P.put(name, P.quads(name, co(0), faces, cord_mat()))
    return BW.morph(S, name, co, faces, cord_mat(), shadow=True)


def strap(S, name, line):
    """Quai da ở núm cán, đung đưa theo cán."""
    ob = Q.Kit().tube([(0, 0.004, 0), (-0.030, 0.016, -0.030), (-0.060, 0.010, -0.085), (-0.055, -0.010, -0.100), (-0.026, -0.016, -0.045), (0, -0.004, 0)], 0.0032, strip_mat(), n=8, res=8).ob(name)

    def at(g):
        p, d = line.at(g)
        e, z = Vector(d[0]), Vector((0, 0, 1))
        y = (z - e * z.dot(e)).normalized() if abs(e.z) < 0.97 else Vector((1, 0, 0))
        m = Matrix((e, y.cross(e), y)).transposed()
        return Matrix.Translation(Vector(p[0]) + e * 0.008) @ m.to_4x4()
    if S:
        S.move(ob, at)
    else:
        ob.matrix_world = at(0)
    return ob



def marks(S, name, pts, draw, r, mat, *, lift=(0, 0, 1), n=6):
    """Nét bút, nét phấn hiện dần: draw(khung) 0..1 = đã vẽ tới đâu. lift = hướng nhô khỏi mặt giấy, mặt bảng."""
    p = np.array([tuple(q) for q in pts], float)
    m = len(p)
    d = np.gradient(p, axis=0)
    d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9)
    up = np.array(lift, float)
    side = np.cross(d, up)
    a = np.linspace(0, math.tau, n, endpoint=False)
    rag = 1 + 0.25 * np.sin(np.arange(m) * 1.7) * np.sin(np.arange(m) * 0.61)

    def co(g):
        k = np.clip(draw(g) * (m - 1) - np.arange(m) + 0.5, 0, 1) * rag * r
        end = min(m - 1, int(max(0.0, draw(g)) * (m - 1)))
        q = np.where((np.arange(m) <= end)[:, None], p, p[end])
        return (q[:, None] + side[:, None] * np.cos(a)[None, :, None] * k[:, None, None] + up[None, None] * np.sin(a)[None, :, None] * k[:, None, None] * 0.4).reshape(-1, 3)
    return BW.morph(S, name, co, BW.grid_faces(m, n, True), mat)


_ = bpy
