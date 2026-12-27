"""D-057 — bước chân: đi, chạy, máy chạy bộ, cầu thang. Đạo diễn dùng qua `import moves`."""
import math
from functools import lru_cache

import numpy as np
from mathutils import Matrix, Vector
from moves_core import (arm_fk, ARMS, bases, drives, euler, FPS, G, hermite, hill, J, L1, L2, LEG, LEGS, lerp, lowest,
    mood, Move, rot, SHOE, SOLE, st, st5, STAND_Z, TORSO, tread, trunk, wob)


# ---------------------------------------------------------------- đường đi
class Line:
    """Đường trên mặt đất theo chiều dài: điểm, hướng mặt, độ cao. pts = [(x, y[, z])]; một điểm + yaw = đường thẳng vô tận."""

    def __init__(self, pts, yaw=0.0, slope=0.0, soft=0.35):
        pts, self.slope, self.length = [Vector((*p, 0.0)[:3]) for p in pts], slope, None
        if len(pts) == 1:
            d = Vector((math.sin(math.radians(yaw)), -math.cos(math.radians(yaw)), 0))
            pts = [pts[0], pts[0] + d]
        else:
            self.length = 0.0
        dense = []
        ends = [2 * pts[0] - pts[1], *pts, 2 * pts[-1] - pts[-2]]
        for a, b, c, d in zip(ends, ends[1:], ends[2:], ends[3:], strict=False):   # Catmull-Rom
            n = max(2, int((c - b).length / 0.05)) if len(pts) > 2 else 2
            for i in range(n):
                u = i / n
                dense.append(0.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3))
        dense.append(pts[-1])
        self.p = np.array([v[:] for v in dense])
        flatd = np.linalg.norm(np.diff(self.p[:, :2], axis=0), axis=1)
        self.s = np.concatenate([[0], np.cumsum(flatd)])
        if self.length is not None:
            self.length = float(self.s[-1])
        self.soft = soft if len(pts) > 2 else 0.0

    def raw(self, s):
        """Điểm tại s mét; ngoài hai đầu thì đi thẳng tiếp."""
        i = 0 if s < 0 else len(self.p) - 2 if s > self.s[-1] else int(np.clip(np.searchsorted(self.s, s, side="right") - 1, 0, len(self.p) - 2))
        a, b = self.p[i], self.p[i + 1]
        u = (s - self.s[i]) / max(1e-9, self.s[i + 1] - self.s[i])
        q = a + (b - a) * u
        q[2] += self.slope * s
        return Vector(q)

    def at(self, s):
        return self.raw(s)

    def yaw(self, s):
        """Hướng mặt (radian), nhìn đón trước khúc cua."""
        a, b = self.raw(s - max(0.05, self.soft)), self.raw(s + max(0.05, self.soft))
        return math.atan2(b.x - a.x, -(b.y - a.y))

    def grade(self, s):
        """Góc dốc (độ, + = đang lên)."""
        a, b = self.raw(s - 0.05), self.raw(s + 0.05)
        return math.degrees(math.atan2(b.z - a.z, 0.1))


# ---------------------------------------------------------------- bước chân: đi và chạy
def _ramp(x):
    """Tích phân của smoothstep: quãng đường khi tốc độ tăng êm từ 0 lên 1."""
    return 0.0 if x <= 0 else x ** 3 - x ** 4 / 2 if x < 1 else x - 0.5


class Gait:
    """Bộ máy bước: điểm đặt chân cố định trên đất, hông đi theo con lắc ngược (đi) hoặc nảy (chạy), chân vung tính theo góc đùi và cổ chân."""

    def __init__(g, kind, speed, cadence, line, start, stop, at_f, *, arms, sole, effort, belt, width, first, seed, stairs, phase, look):  # noqa: N805
        g.run, g.line, g.sole, g.effort, g.belt, g.arms, g.seed, g.stairs, g.lead, g.look = kind == "run", line, sole, effort, belt, arms, seed, stairs, (0 if first == "R" else 1), look
        T = 60.0 / (cadence or (150 + 6 * speed if g.run else 110 * (max(0.4, speed) / 1.3) ** 0.5))
        a = d = 3.0 if g.run else 1.5
        S, half = line.length, 0.5 * (a + d)
        g.t0, g.N, g.s0 = -math.inf, math.inf, 0.0
        duty = min(0.46, min(0.29, 0.75 / speed) / (2 * T)) if g.run else 0.645 - 0.025 * min(2.0, speed / 1.3)
        if start is not None and (stop is not None or S is not None):
            g.t0 = start / FPS
            if stop is not None:
                span = (stop - start) / FPS
                g.N = max(2, round(span / T))
                T = span / g.N
            else:
                g.N = round(S / stairs[1]) + 1 if stairs else max(2, round(S / (speed * T) + half + 1 - duty))
            a = d = min(a, 0.5 * (g.N - 1 + duty))
            run = T * (g.N - 1 + duty - 0.5 * (a + d))
            speed = S / run if S is not None else speed
        elif start is not None:
            g.t0 = start / FPS
        elif stop is not None:
            g.N = math.ceil((stop / FPS + 6) / T) + 8
            g.t0 = stop / FPS - g.N * T
            g.s0 = (S or 0.0) - speed * T * (g.N - 1 + duty - half)
        g.v, g.T, g.duty, g.a, g.d, g.at = speed, T, duty, a * T, d * T, at_f / FPS + phase * 2 * T
        g.tb = g.t0 + (g.N - 1 + duty) * T - g.d if g.N < math.inf else math.inf
        g.swing_t = (2 - 2 * duty) * T
        g.end = g.t0 + g.N * T if g.N < math.inf else math.inf
        w = (0.024 if g.run else 0.045) if width is None else width / 2
        g.half, k = w, min(1.25, max(0.6, speed / 1.3))
        up = line.slope
        g.on = (-7.0 - 3 * effort if speed < 4 else 4.0) if g.run else -19.0 * min(1.1, k)                    # chạm đất bằng gót; chạy nhanh thì bằng nửa trước bàn chân
        g.on = g.on - 60 * max(0.0, -up) if up < 0 else min(g.on + 80 * up, 6.0)
        g.off = (56.0 + 2 * min(3.0, speed - 3)) if g.run else 63.0 * min(1.08, 0.55 + 0.45 * k)
        if stairs:
            g.on, g.off = (-3.0, 34.0) if up > 0 else (20.0, 34.0)
        g.k, g.up = k, up
        g.lag = 0.0
        g.floor = max(((g._reach(x), x) for x in np.linspace(-0.04, 0.22, 27)), key=lambda q: q[0])
        g.lag = 0.0 if stairs else float(g.floor[1])
        z = STAND_Z + sole
        g.stand = z
        g.high = min(z - 0.010 * k, 9) if not g.run else min(z - 0.012, g.floor[0]) - 0.012 * effort
        g.pelvis, g.foot, g.state = lru_cache(None)(g._pelvis), lru_cache(None)(g._foot), lru_cache(None)(g._state)
        g.defect, g.swing = lru_cache(None)(g._defect), lru_cache(None)(g._swing)

    # ---- nhịp
    def dist(g, t):  # noqa: N805
        """Quãng đường hông đã đi (m)."""
        if g.t0 == -math.inf:
            return g.v * (t - g.at)
        s = g.a * _ramp((t - g.t0) / g.a)
        if g.tb < math.inf:
            s -= g.d * _ramp((t - g.tb) / g.d)
        return g.s0 + g.v * s

    def zero(g):  # noqa: N805
        return g.at if g.t0 == -math.inf else g.t0

    def land(g, k):  # noqa: N805
        """Giây bàn chân thứ k chạm đất."""
        return g.zero() + (k + 1) * g.T

    def env(g, t):  # noqa: N805
        """0 = đang đứng, 1 = đang bước đều."""
        if g.t0 == -math.inf:
            return 1.0
        e = st5((t - g.t0 + 0.05) / (1.3 * g.T))
        return e * (1 - st5((t - g.end + 1.5 * g.T) / (1.5 * g.T))) if g.N < math.inf else e

    def side(g, k):  # noqa: N805
        return "RL"[(k + g.lead) % 2]

    def index(g, q, t):  # noqa: N805
        """Lần chạm đất gần nhất của chân q."""
        k = math.floor((t - g.zero()) / g.T + 1e-9) - 1
        if g.t0 > -math.inf:
            k = int(min(max(k, -1), g.N - 1))
        k = int(k)
        return k if g.side(k) == q else k - 1

    def off_at(g, k):  # noqa: N805
        return g.land(k + 2) - g.swing_t if k + 2 <= g.N - 1 else math.inf

    def spot(g, k):  # noqa: N805
        """Điểm đặt chân thứ k: (quãng, độ cao đất, nửa bề rộng bước, độ dài bước so với bước đều trước/sau)."""
        def x_of(i):
            if g.stairs:
                n = min(max(0, i + 1), g.N - 1) if g.t0 > -math.inf else i + 1
                return g.s0 + n * g.stairs[1] - 0.055                              # cả bàn chân nằm gọn trên mặt bậc
            if g.t0 > -math.inf and i < 0:
                return g.s0
            t = g.land(i) + g.duty * g.T
            v = (g.dist(t + 0.05) - g.dist(t - 0.05)) / 0.1
            return g.dist(t) - g.lag * min(1.0, v / g.v)
        x, n = x_of(k), 2 * g.v * g.T
        lo, hi = min(1.15, abs(x - x_of(k - 2)) / n), min(1.15, abs(x_of(k + 2) - x) / n)
        still = g.t0 > -math.inf and (k < 0 or k >= g.N - 2)
        w = 0.095 if still else g.half + (0.0 if g.stairs else 0.004 * math.sin(k * 12.99 + g.seed))
        return x, w, lo if k >= 0 or g.t0 == -math.inf else 0.0, hi

    def ground(g, s):  # noqa: N805
        """Độ cao mặt đất tại quãng s (bậc thang hoặc dốc)."""
        if g.stairs:
            rise, tr = g.stairs
            n = math.floor(s / tr + 0.5)
            if g.t0 > -math.inf:
                n = min(max(n, 0), g.N - 1)
            return n * rise
        return g.line.at(s).z

    # ---- thân đi
    def root(g, t):  # noqa: N805
        s = g.dist(t)
        p = g.line.at(0 if g.belt else s)
        if g.stairs:
            p.z = g.rail(s)
        return Matrix.Translation(p) @ Matrix.Rotation(g.line.yaw(0 if g.belt else s), 4, "Z")

    def rail(g, s):  # noqa: N805
        """Đường nghiêng trơn qua các bậc."""
        rise, tr = g.stairs
        if g.t0 == -math.inf:
            return s / tr * rise
        n = (g.N - 1) * tr
        return rise / tr * 0.5 * (s + n - math.sqrt((s - n) ** 2 + 0.01))

    def ride(g, t):  # noqa: N805
        """Khung của người trên đường (cả khi chạy tại chỗ): dùng để tính bàn chân."""
        s = g.dist(t)
        p = g.line.at(s)
        if g.stairs:
            p.z = g.rail(s)
        return Matrix.Translation(p) @ Matrix.Rotation(g.line.yaw(s), 4, "Z")

    def turn(g, t):  # noqa: N805
        """Pha: 0 = chân phải chạm đất, π = chân trái."""
        return math.pi * ((t - g.zero()) / g.T - 1 - (g.lead % 2))

    def body(g, t):  # noqa: N805
        """Hông, bụng, ngực trừ độ cao hông."""
        ph, e = g.turn(t), g.env(t)
        c, k, ef = math.cos(ph), g.k, g.effort
        lean = math.degrees(math.atan(g.up))
        acc = 0.0
        if g.t0 > -math.inf:                                                       # tăng tốc thì đổ người ra trước, phanh thì ngả lại
            acc = ((g.dist(t + 0.12) - 2 * g.dist(t) + g.dist(t - 0.12)) / 0.0144) / G * 57.3 * (0.55 if g.run else 0.8)
        n = 0.8 * wob(t, g.seed) * (1 + ef)
        if g.run:
            yaw, roll, sway, twist = 6.5 * c, 4.2 * math.sin(ph + 0.35), -0.010 * math.sin(ph - 0.1), (9 + 5 * ef) * math.cos(ph - 0.12)
            pitch = (5.5 + 1.2 * max(0.0, g.v - 3) + 5 * ef + (0.45 if lean > 0 else 0.30) * lean, 3 + 3 * ef, 2.5 + 3 * ef)
        else:
            yaw, roll, sway, twist = 4.6 * k * c, 3.4 * math.sin(ph + 0.3), -0.021 * math.sin(ph - 0.25), 5.0 * k * math.cos(ph - 0.16)
            pitch = (1.8 + 1.3 * math.cos(2 * ph + 0.6) + (0.45 if lean > 0 else 0.25) * lean, 1.3 + 2 * ef, 1.2 + 3 * ef)
        if g.arms == "locked":                                                     # tay bó sát: thân trên phải xoay theo hông, người lắc nhiều hơn
            yaw, twist, sway, roll = yaw * 1.5, -7.0 * k * math.cos(ph - 0.35), sway * 1.5, roll * 1.25
        if g.stairs:
            pitch, sway = (pitch[0] + (6 if g.up > 0 else -3), pitch[1], pitch[2]), sway * 1.3
        tot = -(yaw + twist)
        return {"x": sway * e, "y": 0.03 if g.stairs else -0.02, "pelr": ((pitch[0] + n * 0.5) * e + acc * 0.7, yaw * e, roll * e), "sp": (pitch[1] * e + acc * 0.2, 0.42 * tot * e, -0.50 * roll * e),
                "ch": (pitch[2] * e + acc * 0.1, 0.58 * tot * e + n, -0.55 * roll * e + 0.4 * n)}

    def bounce(g, t):  # noqa: N805
        """Độ cao hông khi chạy: lúc bay là rơi tự do thật, lúc chạm đất là lò xo nén."""
        T, tc = g.T, min(0.97, 2 * g.duty) * g.T
        u, w = (t - g.zero()) % T, T - tc
        P = G * math.pi * T / (2 * tc)

        def low(x):
            return -G * w / 2 * x - G * x * x / 2 - P * (tc / math.pi) ** 2 * math.sin(math.pi * x / tc) + P * tc / math.pi * x
        z = low(u) if u < tc else low(tc) + G * w / 2 * (u - tc) - G * (u - tc) ** 2 / 2
        z -= 0.020 * g.effort * hill(u / tc, 0.36, 5) if u < tc else 0.0            # mệt: gối sụm sâu hơn sau mỗi lần chạm
        return z

    def want(g, t):  # noqa: N805
        e = g.env(t)
        return lerp(g.stand, g.high + g.bounce(t), e) if g.run else lerp(g.stand, g.high - (0.03 if g.stairs else 0.0), e)

    def _reach(g, lag):  # noqa: N805
        """Đang chọn chỗ đặt chân: hông cao nhất mà cả lúc chạm lẫn lúc rời đất chân vẫn với tới."""
        flat, best, tst = rot(-math.degrees(math.atan(g.up))), 9.0, 2 * g.duty * g.T
        for i in range(25):
            u = i / 24
            ahead = -g.v * (u - 0.5) * tst - lag
            o, _m = tread("R", g.pitch(u * tst, (1 - u) * tst, 1.0, 1.0), flat, g.sole)
            z = SOLE + g.sole + o.z + g.up * ahead + math.sqrt(max(1e-4, ((0.985 if g.run else 0.985 - 0.030 * st(2 * u - 1)) * LEG) ** 2 - (-ahead + o.y + 0.02) ** 2))
            best = min(best, z - (g.bounce(g.zero() + u * tst) if g.run else 0.0))
        return best

    def pitch(g, since, left, lo, hi):  # noqa: N805
        """Độ nghiêng bàn chân đang đứng: chạm gót → đặt bằng → nhón. since/left = giây từ lúc chạm / tới lúc rời đất."""
        tst = 2 * g.duty * g.T
        a, b = (0.16 if g.run else 0.15) * tst, (0.50 if g.run else 0.52) * tst
        p = g.on * lo * (1 - st(since / a)) if since < a else 0.0
        return p + (g.off * min(1.0, 0.25 + 0.75 * hi) * max(0.0, 1 - left / b) ** (1.7 if g.run else 1.9) if left < b and hi > 0 else 0.0)

    def stance(g, k, t):  # noqa: N805
        """Bàn chân đang đứng trên điểm k, tính trong hệ của người ở giây t: (cổ chân, hướng, nghiêng)."""
        q = g.side(k)
        x, w, lo, hi = g.spot(k)
        p = g.pitch(t - g.land(k), g.off_at(k) - t, lo, hi)
        toe = (10 if g.run else 9) * (1 if q == "R" else -1)
        yaw = math.degrees(g.line.yaw(x))
        flat = rot(0, yaw) @ rot(0.0 if g.stairs else -g.line.grade(x)) @ rot(0, toe)
        off, m = tread(q, p, flat, g.sole)
        at = g.line.at(x) + rot(0, yaw) @ Vector((-w if q == "R" else w, 0, 0))
        if g.stairs:
            at.z = g.ground(x)
        inv = g.ride(t).inverted()
        return inv @ (at + flat @ Vector((0, 0, SOLE + g.sole)) + off), inv.to_3x3() @ m, max(0.0, p)

    def on_ground(g, q, t):  # noqa: N805
        k = g.index(q, t)
        return k, t < g.off_at(k)

    # ---- độ cao hông: không bao giờ kéo chân quá dài
    def _defect(g, i):  # noqa: N805
        t = i / 60
        b, worst = g.body(t), 0.0
        s = {"pel": (b["x"], b["y"], 0.0), "pelr": b["pelr"], "sp": b["sp"], "ch": b["ch"]}
        p = trunk(s)[0]
        for q in "RL":
            k, on = g.on_ground(q, t)
            if on:
                a, h = g.stance(k, t)[0], p @ J[f"hip{q}"]
                cap = a.z - h.z + math.sqrt(max(0.05, (0.990 * LEG) ** 2 - (a.x - h.x) ** 2 - (a.y - h.y) ** 2))
                worst = max(worst, g.want(t) - cap)
        return worst

    def _pelvis(g, t):  # noqa: N805
        R = 5
        c, num, den = t * 60, 0.0, 0.0
        for i in range(math.ceil(c - R), math.floor(c + R) + 1):
            w = math.cos((i - c) / R * math.pi / 2) ** 2
            num, den = num + w * max(g.defect(i + j) for j in range(-R, R + 1)), den + w
        b = g.body(t)
        s = {"pel": (b["x"], b["y"], g.want(t) - num / den), "pelr": b["pelr"], "sp": b["sp"], "ch": b["ch"]}
        return s, trunk(s)

    # ---- chân vung
    def polar(g, q, a, t):  # noqa: N805
        h = g.pelvis(t)[1][0] @ J[f"hip{q}"]
        v = a - h
        return math.atan2(-v.y, -v.z), math.hypot(v.y, v.z)

    @staticmethod
    def shin(th, r):
        """Góc ngả của cẳng chân (độ, + = gối ở trước cổ chân)."""
        r = min(r, 0.995 * LEG)
        return math.degrees(-th + math.acos(max(-1.0, min(1.0, (L2 * L2 + r * r - L1 * L1) / (2 * L2 * r)))))

    def _swing(g, k):  # noqa: N805
        """Mốc hai đầu của lần vung sau điểm k (chỉ tính một lần)."""
        q, t0 = g.side(k), g.off_at(k)
        t1, T, e = t0 + g.swing_t, g.swing_t, 0.010
        a0, m0, mtp = g.stance(k, t0 - 1e-4)
        a1, m1, _ = g.stance(k + 2, t1 + 1e-4)
        (th0, r0), (th1, r1) = g.polar(q, a0, t0), g.polar(q, a1, t1)
        thb, rb = g.polar(q, g.stance(k, t0 - e)[0], t0 - e)
        tha, ra = g.polar(q, g.stance(k + 2, t1 + e)[0], t1 + e)
        e0, e1 = euler(m0), euler(m1)
        pb = euler(g.stance(k, t0 - e)[1])[0]
        x, _w, _lo, hi = g.spot(k)
        go = min(1.0, hi)
        bend = math.radians(lerp(20, (82 + 12 * max(0.0, g.v - 2.5) - 8 * g.effort if g.run else 60 + 4 * g.k), go) + (22 if g.stairs else 0))
        tight = math.sqrt(L1 * L1 + L2 * L2 + 2 * L1 * L2 * math.cos(bend))
        c = 0.42 if g.run else 0.38
        dip = max(0.0, hermite(r0, r1, (r0 - rb) / e * T * 0.9, (ra - r1) / e * T * 0.3, c) - tight)
        d = {"q": q, "t0": t0, "a0": a0, "a1": a1, "th": (th0, th1, (th0 - thb) / e * T * 0.92, (tha - th1) / e * T * (0.45 if g.run else 0.65)), "r": (r0, r1, (r0 - rb) / e * T * 0.9, (ra - r1) / e * T * 0.3), "dip": dip, "c": c,
             "k": (e0[0] - g.shin(th0, r0), e1[0] - g.shin(th1, r1), ((e0[0] - pb) - (g.shin(th0, r0) - g.shin(thb, rb))) / e * T * 0.7), "e0": e0, "e1": e1, "mtp": mtp, "lift": 0.0, "w0": g.ride(t0) @ a0, "w1": g.ride(t1) @ a1}
        need = 0.0
        for i in range(2, 24):                                                      # nâng thêm nếu mũi chân (hoặc gót) sắp quẹt đất, quẹt mép bậc
            u = i / 25
            a, m, bent = g.fly(d, t0 + u * T)
            back = g.ride(t0 + u * T)
            for p in lowest(q, a, m, bent, g.sole):
                w = back @ p
                gap = w.z - g.top(w, x)
                need = max(need, ((0.016 if not g.stairs else 0.030) * hill(u, 0.5, 2) - gap) / max(0.08, hill(u, 0.45, 2.2)))
        d["lift"] = min(0.08 if g.stairs else 0.12, need)
        return d

    def top(g, w, near):  # noqa: N805
        """Mặt đất dưới một điểm thế giới."""
        if g.stairs:
            a = g.line.at(0)
            yaw = g.line.yaw(0)
            s = (w.x - a.x) * math.sin(yaw) - (w.y - a.y) * math.cos(yaw)
            return max(g.ground(s - 0.02), g.ground(s + 0.02))
        if not g.up and len(g.line.p) < 3:
            return g.line.at(0).z
        a = g.line.at(near)
        yaw = g.line.yaw(near)
        return g.line.at(near + (w.x - a.x) * math.sin(yaw) - (w.y - a.y) * math.cos(yaw)).z

    def fly(g, d, t):  # noqa: N805
        """Cổ chân, hướng bàn chân, độ gập ngón lúc đang vung."""
        q, u = d["q"], min(1.0, max(0.0, (t - d["t0"]) / g.swing_t))
        if g.stairs:                                                               # bậc thang: nhấc thẳng lên rồi mới đưa tới; xuống thì đưa ra rồi mới thả
            up = g.up > 0
            w = d["w0"].lerp(d["w1"], st5((u - (0.17 if up else 0.0)) / (0.81 if up else 0.66)))
            w.z = lerp(d["w0"].z, d["w1"].z, st(u / 0.55) if up else st((u - 0.40) / 0.60)) + (0.075 if up else 0.045) * hill(u, 0.55 if up else 0.4, 3) + d["lift"] * hill(u, 0.45, 2.2)
            p = lerp(lerp(d["e0"][0], 12.0 if up else 4.0, st(u / 0.55)), d["e1"][0], st((u - 0.45) / 0.55))
            return g.ride(t).inverted() @ w, rot(p, lerp(d["e0"][1], d["e1"][1], st(u)), 0.0), d["mtp"] * (1 - st(u / 0.28))
        th = hermite(*d["th"][:2], *d["th"][2:], u)
        r = min(0.992 * LEG, hermite(*d["r"][:2], *d["r"][2:], u) - d["dip"] * hill(u, d["c"], 5.0 if g.run else 4.2))
        h = g.pelvis(t)[1][0] @ J[f"hip{q}"]
        k0, k1, mk = d["k"]
        ank = hermite(k0, -2.0 if not g.run else 6.0, mk * 0.5, 0.0, u / 0.5) if u < 0.5 else lerp(-2.0 if not g.run else 6.0, k1, st((u - 0.5) / 0.5))
        p = g.shin(th, r) + ank
        x = lerp(d["a0"].x, d["a1"].x, st5(u))
        m = rot(p, lerp(d["e0"][1], d["e1"][1], st(u)), lerp(d["e0"][2], d["e1"][2], st(u)))
        a = Vector((x, h.y - math.sin(th) * r, h.z - math.cos(th) * r + d["lift"] * hill(u, 0.45, 2.2)))
        return a, m, d["mtp"] * (1 - st(u / 0.28))

    def _foot(g, q, t):  # noqa: N805
        k, on = g.on_ground(q, t)
        return g.stance(k, t) if on else g.fly(g.swing(k), t)

    # ---- cả người
    def _state(g, f):  # noqa: N805
        t = f / FPS
        s, (_p, _w, c) = g.pelvis(t)
        s, e, ph = dict(s), g.env(t), g.turn(t)
        for q in "RL":
            a, m, bent = g.foot(q, t)
            s |= {f"ft{q}": a, f"ftr{q}": euler(m), f"mtp{q}": bent, f"toe{q}": 0.0, f"splay{q}": 5.0}
        if g.arms in ("hold", None):
            return s
        for q, sg in (("R", -1), ("L", 1)):                                        # tay ngược chân
            still = {"flex": 2.0, "abd": 9.0, "elbow": 15.0, "inward": 16.0, "pro": 22.0, "wrist": 6.0}
            if g.arms == "locked":
                go = {"flex": 1.0, "abd": 5.0, "elbow": 6.0, "inward": 6.0, "pro": 12.0, "wrist": 0.0}
            elif g.run:
                w, amp = sg * math.cos(ph - 0.10 - 0.1 * g.effort), min(48, 31 + 6 * max(0.0, g.v - 2.5)) * (1 + 0.18 * g.effort)
                go = {"flex": -9 + amp * w, "abd": 15 + 4 * g.effort, "elbow": 92 + 13 * sg * math.cos(ph - 0.55) - 4 * g.effort, "inward": 24 + 12 * w + 8 * g.effort, "pro": 26, "wrist": 4 + 5 * sg * math.cos(ph - 0.9)}
            else:
                w, amp = sg * math.cos(ph - 0.22), 19 * g.k ** 1.2
                go = {"flex": 2 + amp * w, "abd": 8.5, "elbow": 15 + 6 * g.k + 9 * g.k * sg * math.cos(ph - 0.62), "inward": 20 + 5 * w, "pro": 30, "wrist": 6 + 5 * sg * math.cos(ph - 1.0)}
            s |= arm_fk(c, q, **{k: lerp(still[k], go[k], e) for k in still})
            s[f"curl{q}"] = lerp(0.35, 0.72 + 0.15 * g.effort if g.run else 0.10 if g.arms == "locked" else 0.40, e)
        return s


def _gait(kind, speed, *, cadence=None, frm=(0, 0, 0), to=None, path=None, yaw=0.0, start=None, stop=None, at_f=0, slope=0.0, arms="free", sole=SHOE, effort=0.0, in_place=False, width=None, first="R", seed=1, stairs=None, phase=0.0,
          look=(0, -5, 1.45), face=None):
    pts = path or ([frm, to] if to is not None else [frm])
    line = Line(pts, yaw, slope)
    if not stairs and to is not None and path is None and len(frm) > 2 and len(to) > 2:
        line.slope = 0.0
    g = Gait(kind, speed, cadence, line, start, stop, at_f, arms=arms, sole=sole, effort=effort, belt=in_place, width=width, first=first, seed=seed, stairs=stairs, phase=phase, look=look)
    base = {**bases(sole)["STAND"], "look": look, **(mood(face) if face else {})}
    names = [*TORSO, *LEGS, *([] if arms in ("hold", None) else ARMS)]
    names = [n for n in names if not n.startswith("on") or arms not in ("hold", None)]
    k0 = -10 ** 9 if g.t0 == -math.inf else 0
    root = lambda f: g.root(f / FPS)  # noqa: E731
    out = Move(base, drives(g.state, names), root, gait=g, speed=g.v, cadence=60 / g.T)
    out.start, out.arrive = (g.t0 * FPS if g.t0 > -math.inf else None), (g.end * FPS if g.end < math.inf else None)
    out.dist = lambda f: g.dist(f / FPS) - g.s0
    out.steps = lambda a, b: [(g.land(k) * FPS, g.side(k)) for k in range(max(k0, math.floor((a / FPS - g.zero()) / g.T) - 2), int(min(g.N, math.ceil((b / FPS - g.zero()) / g.T) + 2))) if a <= g.land(k) * FPS <= b]
    out.belt = lambda f: g.dist(f / FPS)
    if g.end < math.inf:
        m = g.root(g.end + 1)
        out.end = {"at": tuple(m.translation), "yaw": math.degrees(m.to_euler().z)}
    return out


def walk(speed=1.3, **kw):
    """Đi bộ. frm→to hoặc path=[(x, y)…]; start/stop = khung bắt đầu bước / khung đứng yên (bỏ trống = đang đi sẵn, qua `frm` ở khung at_f). slope = dốc (0.1 = 10 %).
    arms: "free" | "locked" (tay bó sát) | "hold" (không điều khiển tay). in_place=True: đi trên máy chạy, băng trượt m.belt(f) mét."""
    return _gait("walk", speed, **kw)


def run(speed=3.0, **kw):
    """Chạy bộ, tham số như walk; effort 0..1 = nặng nhọc hơn (đổ người, sụm gối, vung tay mạnh)."""
    return _gait("run", speed, **kw)


def treadmill(speed=2.8, **kw):
    """Chạy tại chỗ trên băng: m.belt(f) = quãng băng đã trượt về phía sau lưng (+y), mét."""
    return _gait("run" if speed > 2.05 else "walk", speed, in_place=True, **kw)


def stairs(n=8, rise=0.17, run_=0.28, *, up=True, start=None, cadence=92, **kw):
    """Leo (hoặc xuống) n bậc: mép bậc thứ i ở cách `frm` (i − 0,5)·run_ mét theo hướng đi, cao i·rise. start=None: đang leo vô tận."""
    k = 1 if up else -1
    yaw, frm = kw.pop("yaw", 0.0), kw.pop("frm", (0, 0, 0))
    d = Vector((math.sin(math.radians(yaw)), -math.cos(math.radians(yaw)), 0)) * n * run_
    more = {"to": tuple(Vector((*frm, 0)[:3]) + d)} if start is not None else {"yaw": yaw}
    return _gait("walk", run_ * cadence / 60, cadence=cadence, frm=frm, start=start, stairs=(k * rise, run_), slope=k * rise / run_, width=0.15, **more, **kw)
