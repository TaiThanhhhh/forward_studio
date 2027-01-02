"""Con ngựa chuyển động của phim `horse`: đi, chạy kiệu, phi (đúng thứ tự móng chạm đất), đứng nghỉ; khớp chân, cổ, tai, bờm, đuôi, nhịp thở.

    go = Pace("trot", line=straight((0, 2), 0), dist=lambda g: 3.8 * g / 30)
    h = build(S, go, coat="bay")          # h.at("head", điểm gốc, khung) → điểm thế giới
Khung nào cũng tính lại được; móng đang trụ đứng yên trên đất."""
import math
from types import SimpleNamespace as NS

import body_kit as BK
import bpy
import horse_beast as B
import inner
import mouse_kit as M
import numpy as np
import props as Q
import rig as R
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from props import Kit

V3, tau = Vector, math.tau
sm = BK.s1
SPINE = [(0, -0.45, 1.36), (0, -0.66, 1.49), (0, -0.84, 1.69), (0, -1.03, 1.90)]
PTS = {True: [(0.140, -0.42, 1.45), (0.160, -0.40, 0.94), (0.143, -0.458, 0.505), (0.140, -0.437, 0.238), (0.140, -0.486, 0.100), (0.140, -0.498, 0.0)],
       False: [(0.130, 0.42, 1.28), (0.158, 0.40, 0.98), (0.144, 0.728, 0.600), (0.141, 0.705, 0.240), (0.141, 0.652, 0.100), (0.141, 0.640, 0.0)]}
LEGS = {"FR": (-1, True), "FL": (1, True), "HR": (-1, False), "HL": (1, False)}
WAIST, DOCK = (0, 0.24, 1.40), (0, 0.800, 1.440)
# thứ tự móng (phần của chu kỳ lúc chạm đất), phần thời gian trụ, sải (m), nhấc trước/sau, gập móng
GAITS = {
    "walk": ({"HL": 0.0, "FL": 0.25, "HR": 0.5, "FR": 0.75}, 0.62, 1.75, (0.09, 0.07), 0.85),
    "trot": ({"HL": 0.0, "FR": 0.0, "HR": 0.5, "FL": 0.5}, 0.40, 2.70, (0.20, 0.15), 1.35),
    "canter": ({"HR": 0.0, "HL": 0.27, "FR": 0.27, "FL": 0.52}, 0.34, 3.60, (0.26, 0.20), 1.45),
    "gallop": ({"HR": 0.0, "HL": 0.11, "FR": 0.36, "FL": 0.48}, 0.24, 5.60, (0.34, 0.26), 1.75),
}


def straight(at, yaw=0.0):
    """Đường thẳng qua `at` (x, y), đầu quay theo yaw độ (0 = về −y, + sang trái)."""
    a = math.radians(yaw)
    d = V3((math.sin(a), -math.cos(a), 0))
    return lambda s: (V3((at[0], at[1], 0)) + d * s, a)


class Pace:
    """Nhịp chân bám quãng đường nên đổi tốc độ không trượt móng. ground(x, y) → cao độ đất."""

    def __init__(self, kind, line, dist, *, ground=None, size=1.0, shift=0.0, neck=(0.10, 0.0, 0.0), stride=None, tired=0.0):
        self.kind, self.line, self.dist, self.size, self.shift, self.carry, self.tired = kind, line, dist, size, shift, neck, tired
        self.ground = ground or (lambda _x, _y: 0.0)
        self.off, self.duty, st, self.lift, self.curl = GAITS[kind]
        self.stride = (stride or st) * size

    def phase(self, g):
        return self.dist(g) / self.stride + self.shift

    def frame(self, s):
        p, yaw = self.line(s)
        return p, Matrix.Rotation(yaw, 4, "Z")

    def body(self, g):
        s, t, k = self.dist(g), self.phase(g), self.size
        p, rz = self.frame(s)
        f, h = (p + rz @ V3((0, y * k, 0)) for y in (-0.45, 0.68))
        zf, zh = (self.ground(q.x, q.y) for q in (f, h))
        pitch = math.atan2(zh - zf, 1.13 * k)                                      # dốc: đầu thấp thì đổ về trước
        up = roll = 0.0
        if self.kind == "walk":
            up, roll = -0.012 + 0.010 * math.cos(2 * tau * t + 0.4), 0.018 * math.sin(tau * t)
        elif self.kind == "trot":
            up, roll = -0.030 - 0.034 * math.cos(2 * tau * (t - self.duty / 2)), 0.010 * math.sin(tau * t)
        else:
            a = 0.075 if self.kind == "gallop" else 0.090
            up = -0.040 + 0.040 * math.cos(tau * (t - 0.86))                       # bay lên sau khi chân trước dẫn rời đất
            pitch += a * math.cos(tau * (t - 0.50))                                # hai chân trước trụ thì đầu chúi
        z = (zf + zh) / 2 + up * k
        return Matrix.Translation((p.x, p.y, z)) @ rz @ Matrix.Translation((0, 0.1 * k, 1.1 * k)) @ Matrix.Rotation(pitch, 4, "X") @ Matrix.Rotation(roll, 4, "Y") @ Matrix.Translation((0, -0.1 * k, -1.1 * k)) @ Matrix.Scale(k, 4)

    def flex(self, g):
        """Lưng gập mở khi phi: + = mông thu xuống, hai chân sau với tới trước."""
        if self.kind in ("gallop", "canter"):
            return (0.20 if self.kind == "gallop" else 0.12) * math.cos(tau * (self.phase(g) - 0.93))
        return 0.0

    def neck(self, g):
        t, (dip, turn, nod) = self.phase(g), self.carry
        if self.kind == "walk":
            dip += 0.05 * math.sin(2 * tau * t)
        elif self.kind == "trot":
            dip += 0.022 * math.sin(2 * tau * t + 0.6)
        else:
            dip += 0.10 * math.cos(tau * (t - 0.44))
            nod -= 0.08 * math.cos(tau * (t - 0.44))
        return dip + 0.35 * self.tired, turn + 0.02 * math.sin(g * 0.06), nod - 0.10 * self.tired + 0.012 * math.sin(g * 0.13)

    def foot(self, g, q):
        """(ma trận móng ở tâm đế, độ oằn cổ chân, 0..1 đang vung)."""
        s, fore = LEGS[q]
        x, y, _z = PTS[fore][5]
        u = self.phase(g) - self.off[q]
        k, ph, d = math.floor(u), u - math.floor(u), self.duty

        def spot(n):
            sm_ = (n + self.off[q] + d / 2 - self.shift) * self.stride
            p, rz = self.frame(sm_)
            reach = 0.0 if self.kind in ("walk", "trot") else (-0.10 if fore else -0.14)
            w = p + rz @ V3((s * x * (1.0 if self.kind == "walk" else 0.72), y + reach, 0)) * self.size
            return V3((w.x, w.y, self.ground(w.x, w.y))), rz
        p0, rz = spot(k)
        toe = V3((0, -0.062 * self.size, 0))

        def tip(a):                                                                # lăn qua mũi móng
            return Matrix.Translation(toe) @ Matrix.Rotation(a, 4, "X") @ Matrix.Translation(-toe)
        if ph < d:
            v = ph / d
            roll = 0.85 * sm(v, 0.72, 1.04) ** 1.5
            load = math.sin(math.pi * min(1, v * 1.05)) ** 0.8 * (0.16 if self.kind == "walk" else 0.42)
            return Matrix.Translation(p0) @ rz @ tip(roll), -load + 0.25 * sm(v, 0.8, 1.0), 0.0
        v = (ph - d) / (1 - d)
        p1, rz1 = spot(k + 1)
        go = v + 0.055 * math.sin(tau * v) * -1.0                                  # kéo lên chậm, vụt qua giữa, hãm trước khi chạm
        go = min(1.0, go + 0.030 * math.sin(math.pi * v) * (v > 0.5))
        a0 = 0.85 * sm(1.0, 0.72, 1.04) ** 1.5
        curl = M.path([(0.0, a0), (0.34, self.curl), (0.86, -0.20), (1.0, 0.0)])(v)
        h = self.lift[0 if fore else 1] * self.size * math.sin(math.pi * v ** (0.72 if fore else 0.80)) ** 1.15
        p = p0.lerp(p1, go)
        p.z = max(p0.z + (p1.z - p0.z) * go, self.ground(p.x, p.y)) + h
        return Matrix.Translation(p) @ rz1 @ tip(curl), 0.25 * (1 - sm(v, 0.0, 0.25)) + 0.30 * math.sin(math.pi * v), math.sin(math.pi * min(1.0, v)) ** 0.35


class Rest(Pace):
    """Đứng yên: dồn trọng lượng, một chân sau nghỉ. pose(khung) → (cúi cổ, quay cổ, cúi đầu)."""

    def __init__(self, at, yaw=0.0, *, ground=None, size=1.0, pose=None, cocked="HR", seed=0.0):
        super().__init__("walk", straight(at, yaw), lambda _g: 0.0, ground=ground, size=size)
        self.pose, self.cocked, self.seed = pose or (lambda _g: (0.05, 0.0, 0.0)), cocked, seed

    def body(self, g):
        p, rz = self.frame(0)
        f, h = (p + rz @ V3((0, y * self.size, 0)) for y in (-0.45, 0.68))
        zf, zh = (self.ground(q.x, q.y) for q in (f, h))
        return Matrix.Translation((p.x, p.y, (zf + zh) / 2 - 0.012)) @ rz @ Matrix.Rotation(math.atan2(zh - zf, 1.13 * self.size), 4, "X") @ Matrix.Rotation(0.012 * math.sin(g * 0.030 + self.seed) + (0.014 if self.cocked else 0), 4, "Y") @ Matrix.Scale(self.size, 4)

    def flex(self, g):
        return 0.0

    def neck(self, g):
        a, b, c = self.pose(g)
        return a + 0.018 * math.sin(g * 0.052 + self.seed), b + 0.02 * math.sin(g * 0.037 + self.seed), c + 0.012 * math.sin(g * 0.09 + self.seed)

    def foot(self, _g, q):
        s, fore = LEGS[q]
        x, y, _z = PTS[fore][5]
        p, rz = self.frame(0)
        w = p + rz @ V3((s * x, y + (0.05 if q == "FL" else 0.0) - (0.06 if q == self.cocked else 0.0), 0)) * self.size
        a = 0.55 if q == self.cocked else 0.0
        toe = V3((0, -0.062 * self.size, 0))
        return Matrix.Translation((w.x, w.y, self.ground(w.x, w.y))) @ rz @ Matrix.Translation(toe) @ Matrix.Rotation(a, 4, "X") @ Matrix.Translation(-toe), -0.05 + 0.3 * a, 0.0


def _seg(co, a, b, r, side=0):
    a, b = np.array(a, float), np.array(b, float)
    u = np.clip(((co - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1)
    return np.linalg.norm(co - a - u[:, None] * (b - a), axis=1) / r + (60.0 * (co[:, 0] * side < -0.004) if side else 0)


def weights(co):
    far = {"body": np.minimum(_seg(co, (0, -0.48, 1.16), (0, 0.12, 1.18), 0.30), _seg(co, (0, -0.42, 1.42), (0, 0.10, 1.38), 0.20)), "rump": _seg(co, (0, 0.34, 1.26), (0, 0.66, 1.25), 0.28)}
    for i, r in enumerate((0.200, 0.150, 0.115)):
        far[f"neck{i}"] = _seg(co, SPINE[i], SPINE[i + 1], r)
    a, b = (B._h(*p) for p in ((-1.14, 1.90), (-1.44, 1.50)))
    far["head"] = _seg(co, (0, *a), (0, *b), 0.095)
    for q, (s, fore) in LEGS.items():
        p = [(s * x, y, z) for x, y, z in PTS[fore]]
        for i, r in enumerate((0.105, 0.078, 0.042, 0.050) if fore else (0.170, 0.085, 0.045, 0.050)):
            a = p[i] if i or not fore else (p[0][0], p[0][1], 1.30)
            far[f"{'abcd'[i]}{q}"] = _seg(co, a, p[i + 1], r, s)
    m = np.stack([np.exp(-3.6 * np.minimum(v, 15)) for v in far.values()], 1) + 1e-30
    m /= m.sum(1, keepdims=True)
    return dict(zip(far, m.T, strict=True))


def _hold(a0, b0, a1, b1):
    return Matrix.Translation(a1) @ (b0 - a0).rotation_difference(b1 - a1).to_matrix().to_4x4() @ Matrix.Translation(-a0)


def solver(go):
    """Hàm(khung) → {xương: ma trận thế giới} cho một con ngựa."""
    memo = {}

    def run(g):
        key = round(float(g), 3)
        if key in memo:
            return memo[key]
        b, k = go.body(g), go.size
        ru = b @ M.about(WAIST, -go.flex(g))
        out, last, (dip, turn, nod) = {"body": b, "rump": ru}, b, go.neck(g)
        for i in range(3):
            last = last @ M.about(SPINE[i], dip / 3, turn / 3, 0)
            out[f"neck{i}"] = last
        out["head"] = last @ M.about(SPINE[3], nod, turn * 0.25, 0)
        for q, (s, fore) in LEGS.items():
            p = [V3((s * x, y, z)) for x, y, z in PTS[fore]]
            top, (hoof, sag, air) = (b if fore else ru) @ p[0], go.foot(g, q)
            hm = hoof @ Matrix.Scale(k, 4) @ Matrix.Translation(-p[5])
            fet = hm @ (p[4] + Matrix.Rotation(sag, 3, "X") @ (p[3] - p[4]))
            l2, l3 = (p[2] - p[1]).length * k, (p[3] - p[2]).length * k
            fwd = b.to_3x3().normalized()
            v0, v1 = fwd @ (p[3] - p[0]), fet - top
            swing = Matrix.Identity(3).lerp(v0.rotation_difference(v1).to_matrix(), 0.50).normalized()
            short = max(0.0, 1 - v1.length / (v0.length * k))
            e0 = top + swing @ (fwd @ (p[1] - p[0])) * k + fwd @ (V3((0, 0.10, 0.34)) if fore else V3((0, -0.34, 0.30))) * short * k
            d = e0 - fet
            full = (l2 + l3) * 0.9992
            n = d.length
            want = min(n, full)
            if fore:                                                               # chân trước đang trụ: gối khoá thẳng
                want += (full - want) * (1 - min(1.0, air * 1.6))
            el = fet + d.normalized() * want
            kn = M_two(el, fet, l2, l3, fwd @ V3((0, -1, 0)) if fore else fwd @ V3((0, 1, 0)))
            out |= {f"a{q}": _hold(p[0], p[1], el - (el - top).normalized() * (p[1] - p[0]).length, el) if k == 1 else _hold(p[0], p[1], top, el), f"b{q}": _hold(p[1], p[2], el, kn), f"c{q}": _hold(p[2], p[3], kn, fet), f"d{q}": _hold(p[3], p[4], fet, hm @ p[4]), f"hoof{q}": hm}
            if k != 1:
                for a_, c_ in zip("abcd", (p[1], p[2], p[3], p[4]), strict=True):       # ngựa con: xương cũng nhỏ theo
                    m = out[f"{a_}{q}"]
                    out[f"{a_}{q}"] = Matrix.Translation(m @ c_) @ m.to_3x3().to_4x4() @ Matrix.Scale(k, 4) @ Matrix.Translation(-c_)
        memo[key] = out
        return out
    return run


def M_two(a, c, l1, l2, bend):
    v = c - a
    n = min(v.length, (l1 + l2) * 0.9998)
    u = v.normalized()
    x = (l1 * l1 + n * n - l2 * l2) / (2 * n)
    return a + u * x + (bend - u * bend.dot(u)).normalized() * math.sqrt(max(0.0, l1 * l1 - x * x))


def _bits(name, kind, skin):
    """Mắt, mí, tai, móng: vật rời gắn vào xương."""
    eye = Q.col("horse_eye", (0.016, 0.008, 0.004), rough=0.04, coat=1.0)
    k = Kit()
    head = BVHTree.FromPolygons([v.co[:] for v in skin.data.vertices], [p.vertices[:] for p in skin.data.polygons])
    y, z = B._h(-1.232, 1.897)
    lid = Q.col(f"{name}_lid", tuple(0.30 * c + 0.004 for c in B.COATS[kind][0]), rough=0.6)
    for s in (-1, 1):                                                              # mắt hình hạnh nhân nằm chéo theo đầu, mí ôm sát
        mx = Matrix.Translation((s * 0.0765, y, z)) @ Matrix.Rotation(0.50, 4, "X")
        r = 0.0225
        k.ball((0, 0, 0), r, eye, 30, (0.62, 1.0, 0.86), mx=mx)
        for up in (1, -1):
            rows = []
            for e in np.linspace(0, 1, 7):
                row = []
                for a in np.linspace(-1, 1, 19):
                    edge = (0.46 if up > 0 else 0.52) * (1 - a * a) ** 0.8 + 0.02       # mép mí cong, hai khoé khép lại
                    v = edge + (1.35 - edge) * e
                    w = 1.02 * r * a * (1.18 + 0.10 * e)
                    bulge = V3((s * (0.70 * r * math.sqrt(max(0.02, 1 - 0.40 * v * v - 0.45 * a * a)) + 0.0022), w, up * v * r * 0.92))
                    q = mx @ bulge
                    near, nrm, _i, _d = head.find_nearest(q)
                    stick = (near - nrm * 0.003).lerp(near + nrm * 0.004, 1 - BK.sm(e, 0.55, 1.0))  # mép ngoài chìm vào da mặt, không vểnh ra
                    row.append(q.lerp(stick, BK.sm(max(e, abs(a) ** 3), 0.15, 0.85)))
                rows.append(row)
            k.grid(rows, lid)
    face = k.ob(f"{name}_eyes")
    ears = []
    coat = Q.col(f"{name}_ear", tuple(c * 0.75 for c in B.COATS[kind][0]), rough=0.9, noise=0.5, scale=400)
    inside = Q.col(f"{name}_earin", tuple(0.55 * c + 0.01 for c in B.COATS[kind][0]), rough=0.9)
    for s in (-1, 1):
        rows, rows2 = [], []
        for u in np.linspace(0, 1, 15):
            w = 0.029 * (math.sin(math.pi * (0.20 + 0.80 * u)) ** 0.75) * (1 - 0.10 * u) + 0.0006
            cup = 1.75 - 0.95 * u                                                  # vành cuộn thành ống ở gốc, mở dần lên trên
            row = []
            for v in np.linspace(-1, 1, 13):
                a = v * cup
                row.append(V3((s * (0.012 * math.sin(3.0 * u) + w * math.sin(a)), 0.022 - w * 0.95 * (1 - math.cos(a)) - 0.022 * u + w * 0.7, 0.142 * u)))
            rows.append(row)
            rows2.append([p + V3((0, -0.0022, 0)) for p in row])
        e = Kit().grid(rows, coat).grid([r[::-1] for r in rows2], inside).ob(f"{name}_ear{s}")
        ears.append((e, s))
    horn = Q.grain(f"{name}_horn", (0.030, 0.024, 0.020), (0.095, 0.075, 0.058), scale=60, axis=(1, 1, 0.08), bump=0.22, dist=0.001, rough=0.5)
    hooves = {}
    for q, (s, fore) in LEGS.items():
        x, y, _z = PTS[fore][5]
        prof = ((0.001, 0.0, 0.0), (0.055, 0.0, 0.0), (0.0625, 0.004, 0.0), (0.0490, 0.080, 0.022 if not fore else 0.017), (0.0455, 0.094, 0.024 if not fore else 0.019), (0.001, 0.098, 0.02))
        hooves[q] = Kit().grid([[(s * x + r * 0.97 * math.cos(a), y + 0.008 + dy + r * 1.10 * math.sin(a) * (1.06 if math.sin(a) < 0 else 0.92), z) for a in np.linspace(0, tau, 36, endpoint=False)] for r, z, dy in prof], horn, wrap=True).ob(f"{name}_hoof{q}")
    return face, ears, hooves


def build(S, go, name="horse", coat="bay", *, blaze=0.018, socks=("HL",), wet=None, breath=None, ears=None, wind=0.25, side=1, voxel=0.0068, hairs=1.0, fur=0):
    """Dựng con ngựa. wet(khung) 0..1 = ướt mồ hôi; breath = (nhịp/giây, độ mạnh); ears(khung, ±1) = xoay tai rad; side = phía bờm đổ xuống; fur = số sợi lông thật (cảnh gần ~160000)."""
    ob, co, no = B.body(f"{name}_body", voxel)
    w = weights(co)
    M._groups(ob, w)
    inner.write(ob, "rest", co, "FLOAT_VECTOR")
    tint = np.ones((len(co), 4), np.float32)
    tint[:, :3] = B.paint(co, no, coat, blaze, socks)
    ob.data.attributes.new("paint", "FLOAT_COLOR", "POINT").data.foreach_set("color", tint.ravel())
    y, z = co[:, 1], co[:, 2]
    damp = np.maximum.reduce([np.exp(-(((y + 0.78) / 0.24) ** 2 + ((z - 1.50) / 0.24) ** 2)), BK.sm(-y, 0.36, 0.46) * (1 - BK.sm(-y, 0.66, 0.80)) * 0.9, np.exp(-(((y - 0.10) / 0.42) ** 2 + ((z - 1.18) / 0.20) ** 2)) * 0.9, np.exp(-(((y - 0.55) / 0.10) ** 2 + ((z - 1.02) / 0.15) ** 2)) * 0.8]) * BK.sm(z, 0.60, 0.85)
    inner.write(ob, "damp", damp)
    ob.data.materials.clear()
    ob.data.materials.append(B.hide_mat(S, f"{name}_hide", wet))
    if breath:
        hz, k = breath
        rib = BK.sm(y, -0.35, -0.10) * (1 - BK.sm(y, 0.25, 0.48)) * BK.sm(z, 0.84, 0.95) * (1 - BK.sm(z, 1.30, 1.46))
        ny, nz = B._h(-1.464, 1.530)
        nose = np.exp(-(((y - ny) / 0.026) ** 2 + ((z - nz) / 0.030) ** 2)) * (np.abs(co[:, 0]) > 0.015)
        t = lambda g: 0.5 - 0.5 * math.cos(tau * hz * g / 30)  # noqa: E731
        BK.shape(S, ob, "ribs", co + no * (rib * 0.016 * k)[:, None], lambda g: t(g))
        BK.shape(S, ob, "nose", co + np.stack([np.sign(co[:, 0]) * nose * 0.011 * k, 0 * y, nose * 0.004 * k], 1), lambda g: t(g + 30 / hz * 0.12))
    pts, t = B.mane(f"{name}_mane", co, coat, int(5600 * hairs), side=side)
    hair = B.hair_of(name, coat)
    top = B.forelock(int(700 * hairs))
    allp = np.concatenate([pts, top])
    mane = B.strands(f"{name}_mane", allp, hair)
    root = np.concatenate([pts[:, 0] - np.array((0, 0, 0.05)), np.tile((0, *B._h(-1.16, 1.90)), (len(top), 1))])
    mw = weights(root)
    loose = np.linspace(0, 1, 10) ** 1.5 * 0.85
    gw = {}
    for key, v in mw.items():
        if key not in ("body", "neck0", "neck1", "neck2", "head"):
            continue
        keep = v[:, None] * (1 - (loose[None] if key.startswith("neck") else 0))
        gw[key] = np.repeat(np.broadcast_to(keep, (len(root), 10)).ravel(), 2)
        if key.startswith("neck"):
            gw[key.replace("neck", "mane")] = np.repeat((v[:, None] * loose[None]).ravel(), 2)
    M._groups(mane, gw)
    tp = B.tail(int(5200 * hairs))
    tail = B.strands(f"{name}_tail", tp + np.array(DOCK), hair, 0.0012, nr=(0, 1.0, 0))
    u = np.clip(-tp[:, :, 2] / 0.28, 0, 2.999)
    M._groups(tail, {f"tail{i}": np.repeat(np.clip(1 - np.abs(u - i), 0, 1).ravel(), 2) for i in range(4)})
    arm = bpy.data.objects.new(f"{name}_rig", bpy.data.armatures.new(Q.tagged(f"{name}_rig")))
    bpy.context.collection.objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    names = [*w, *(f"mane{i}" for i in range(3)), *(f"tail{i}" for i in range(4))]
    bpy.ops.object.mode_set(mode="EDIT")
    for q in names:
        eb = arm.data.edit_bones.new(q)
        eb.head, eb.tail = (0, 0, 0), (0, 0.1, 0)
    bpy.ops.object.mode_set(mode="OBJECT")
    solve = solver(go)
    fast = {"walk": 0.10, "trot": 0.45, "canter": 0.7, "gallop": 1.0}[go.kind] if not isinstance(go, Rest) else 0.0

    def more(g):
        out = dict(solve(g))
        for i in range(3):                                                         # bờm bung theo nhịp nảy, tạt ra sau
            a, c = V3(SPINE[i]), V3(SPINE[i + 1])
            ph = tau * go.phase(g) * (2 if go.kind in ("walk", "trot") else 1) - 0.7 - 0.5 * i
            flap = side * -(0.10 * wind * (1 + math.sin(g * 0.21 + i)) + fast * (0.16 + 0.20 * math.sin(ph)))
            blow = -(0.10 * wind * (1 + math.sin(g * 0.16 + 1 + i)) + fast * (0.22 + 0.10 * math.sin(ph + 1)))
            piv = (a + c) / 2 + V3((0, 0.06, 0.09))
            out[f"mane{i}"] = out[f"neck{i}"] @ Matrix.Translation(piv) @ Matrix.Rotation(flap, 4, (c - a).normalized()) @ Matrix.Rotation(-blow, 4, "X") @ Matrix.Translation(-piv)
        last = solve(g)["rump"]
        for i in range(4):
            ph = tau * go.phase(g) * (2 if go.kind in ("walk", "trot") else 1) - 0.8 * i
            a = (0.62, 0.10, 0.02, -0.04)[i] * fast + 0.07 * fast * math.sin(ph) + 0.03 * math.sin(g * 0.07 - i)
            r = 0.06 * math.sin(g * 0.09 - 0.7 * i) + 0.05 * fast * math.sin(ph * 0.5)
            last = last @ M.about((DOCK[0], DOCK[1], DOCK[2] - 0.28 * i), a, 0, r)
            out[f"tail{i}"] = last
        return out
    solved = [more(g) for g in S.film]
    for q in names:
        arm.pose.bones[q].rotation_mode = "QUATERNION"
        R.bake(arm, f'pose.bones["{q}"].', [m[q] for m in solved], S.frames, scale=go.size != 1.0)
    coat_obs = []
    if fur:
        hair_, tri, mix = B.fur(f"{name}_fur", ob, co, no, fur)
        M._groups(hair_, {k_: np.einsum("nk,nk->n", mix, v[tri]) for k_, v in w.items()}, np.arange(fur * 6).reshape(fur, 6))
        coat_obs = [hair_]
    for o in (ob, mane, tail, *coat_obs):
        o.modifiers.new("rig", "ARMATURE").object = arm
    face, ear_obs, hooves = _bits(name, coat, ob)
    S.move(face, lambda g: solve(g)["head"], scale=go.size != 1.0)
    base = V3((0, *B._h(-1.085, 2.010)))
    for e, s in ear_obs:
        turn = ears or (lambda g, s_: 0.16 * math.sin(g * 0.045 + 2.1 * s_) + 0.10 * s_)
        S.move(e, lambda g, s=s, turn=turn: solve(g)["head"] @ Matrix.Translation(base + V3((s * 0.040, 0, 0))) @ Matrix.Rotation(s * 0.10, 4, "Y") @ Matrix.Rotation(0.30 + 0.5 * go.tired * 0 + 0.04 * math.sin(g * 0.11 + s), 4, "X") @ Matrix.Rotation(turn(g, s), 4, "Z"), scale=go.size != 1.0)
    for q, o in hooves.items():
        S.move(o, lambda g, q=q: solve(g)[f"hoof{q}"], scale=go.size != 1.0)
    at = lambda bone, p, g: solve(g)[bone] @ V3(p)  # noqa: E731
    return NS(name=name, mesh=ob, co=co, no=no, go=go, solve=solve, at=at, arm=arm, hooves=hooves)


def tracks(S, go, name="horse"):
    """Điểm cho máy quay (gọi cả khi S.ghost): @horse thân, @horse_head đầu, @horse_neck cổ."""
    solve = solver(go)
    S.track(name, lambda g: solve(g)["body"] @ V3((0, 0, 1.2)))
    S.track(f"{name}_head", lambda g: solve(g)["head"] @ V3((0, *B._h(-1.25, 1.80))))
    S.track(f"{name}_neck", lambda g: solve(g)["neck1"] @ V3((0, -0.72, 1.55)))
    return solve


__all__ = ["bpy"]
