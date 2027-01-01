"""D-057 — thể thao: nhảy, nâng tạ, cuốn tạ, đẩy tạ, đá chân, kéo co. Đạo diễn dùng qua `import moves`."""
import math
from functools import lru_cache

import act
from mathutils import Matrix, Vector
from moves_core import (_act, ARM, ARM0, arm_fk, _arms, BALL, ballistic, bases, drives, euler, feet, _flat1, fold,
    FPS, G, grip, _hang, hermite, hill, idle, J, L1, L2, LEG, lerp, mood, Move, place, plant, reach_z, rot, settle,
    SHOE, SHOT, _shot_hand, SOLE, st, st5, STAND_Z, tether, through, trunk, turned, wob, wrist_turn)


def jump(f0, height=0.35, *, g=G, v0=None, dist=0.0, at=(0, 0, 0), yaw=0.0, size=1.0, sole=SHOE, look=(0, -4, 1.4), depth=1.0, face=None):
    """Nhảy bằng hai chân: hít lên, chùng gối, đạp, bay đúng parabol, chạm mũi rồi gót, sụm gối hấp thụ, chỉnh thăng bằng. f0 = khung bắt đầu chùng.
    height (m, đo ở g) hoặc v0 (m/s). g nhỏ (Mặt Trăng 1.62) thì bay cao, lâu. Trả về m.takeoff, m.apex, m.land (khung), m.v0, m.rise(f) = độ cao hông bay thêm."""
    v = v0 or math.sqrt(2 * g * height)
    off, on = {q: plant(q, x * 0.105, 0.0, -8 * x, 60.0, sole) for q, x in (("R", -1), ("L", 1))}, {q: plant(q, x * 0.125, 0.0, -8 * x, 24.0, sole) for q, x in (("R", -1), ("L", 1))}
    zs, zt, zl = STAND_Z + sole, off["R"]["ftR"].z + math.sqrt((0.988 * LEG) ** 2 - (off["R"]["ftR"].y + 0.045) ** 2 - 0.0009), STAND_Z + sole - 0.012
    k = min(1.15, max(0.35, v / 2.6)) * depth
    zc = zs - 0.285 * k
    tc, tp = 0.46, max(0.20, 1.75 * (zt - zc) / v)
    tf = (v + math.sqrt(v * v + 2 * g * (zt - zl))) / g
    vl = v - g * tf
    ta = 0.20 + 0.05 * min(1.5, -vl / 2.6)
    zb = zl + vl * ta * 0.46
    vh = dist / (tf + 0.5 * tp + 0.5 * ta)
    T0 = f0 / FPS
    T1, T2 = T0 + tc, T0 + tc + tp
    T3, T4 = T2 + tf, T2 + tf + ta
    T5 = T4 + 0.62
    F_ = [x * FPS for x in (T0, T1, T2, T3, T4, T5)]
    mid = (F_[2] + F_[3]) / 2
    body = through([(F_[0] - 8, {"pelr": (0, 0, 0), "sp": (0, 0, 0), "ch": (0, 0, 0)}), (F_[0], {"pelr": (-1.5, 0, 0), "sp": (-1, 0, 0), "ch": (-3, 0, 0)}), (F_[1], {"pelr": (30 * k, 0, 0), "sp": (12 * k, 0, 0), "ch": (8 * k, 0, 0)}),
                    (F_[2], {"pelr": (1, 0, 0), "sp": (-2, 0, 0), "ch": (-5, 0, 0)}), (mid, {"pelr": (5, 0, 0), "sp": (3, 0, 0), "ch": (1, 0, 0)}), (F_[3], {"pelr": (10, 0, 0), "sp": (4, 0, 0), "ch": (2, 0, 0)}),
                    (F_[4], {"pelr": (26 * k, 0, 0), "sp": (12 * k, 0, 0), "ch": (9 * k, 0, 0)}), (F_[5], {"pelr": (0, 0, 0), "sp": (0, 0, 0), "ch": (0, 0, 0)})], {"sp": 1, "ch": 2})
    arm = _arms([(F_[0] - 6, ARM0), (F_[0] + 2, {"flex": 14, "elbow": 22}), (F_[1] - 3, {"flex": -52 * min(1, k), "abd": 14, "elbow": 20, "inward": 6}), (F_[2] + 4, {"flex": 122 * min(1, k + 0.1), "abd": 16, "elbow": 42, "inward": 10, "pro": 0}),
                 (max(mid, F_[2] + 7) + 2, {"flex": 74, "abd": 34, "elbow": 38}), (F_[3], {"flex": 46, "abd": 40, "elbow": 40, "inward": 10}), (F_[4] + 1, {"flex": 22, "abd": 30, "elbow": 48, "inward": 20, "pro": 40}), (F_[5] + 6, ARM0)])
    curl = through([(F_[0], {"c": 0.35}), (F_[2], {"c": 0.55}), (mid, {"c": 0.15}), (F_[4], {"c": 0.2}), (F_[5], {"c": 0.35})])
    long_ = min(1.0, max(0.0, (tf - 0.5) / 1.2))

    def fly(t):
        return min(tf, max(0.0, t - T2))

    def rise(f):
        u = fly(f / FPS)
        return v * u - g * u * u / 2

    def state(f):
        t = f / FPS
        s = {key: v_ for key, v_ in body(f).items()}
        u = fly(t) / tf
        if t < T1:
            z = lerp(zs, zc, st5((t - T0) / tc)) + 0.010 * hill((t - T0 + 0.30) / 0.42)
            y = lerp(-0.02, 0.105 * k, st5((t - T0) / tc))
        elif t < T2:
            w = (t - T1) / tp
            z, y = hermite(zc, zt, 0, v * tp, w), lerp(0.105 * k, -0.045, st(w)) - 0.5 * vh * tp * w * w
        elif t < T3:
            z, y = lerp(zt, zl, st(u)), -0.045 + 0.040 * st(u) - vh * (0.5 * tp + fly(t)) + dist * u
        elif t < T4:
            w = (t - T3) / ta
            z, y = hermite(zl, zb, vl * ta, 0, w), lerp(-0.005, 0.085 * k, st(w)) + 0.5 * vh * ta * (1 - w) ** 2
        else:
            z, y = lerp(zb, zs, st5((t - T4) / (T5 - T4))) + 0.006 * settle(t - T5 + 0.25), lerp(0.085 * k, -0.02, st5((t - T4) / (T5 - T4))) + 0.010 * settle(t - T5 + 0.30, 1.1, 0.5)
        s["pel"] = (0.006 * settle(t - T3, 1.3, 0.5), y, z)
        for q, x in (("R", -1), ("L", 1)):
            a = -8 * x
            if t < T2:                                                             # đứng, rồi nhón dần khi đạp
                p = 60 * max(0.0, (t - T1 - 0.45 * tp) / (0.55 * tp)) ** 1.6
                s |= plant(q, x * 0.105, 0.0, a, p, sole)
            elif t < T3:                                                           # chân duỗi, hơi co ở đỉnh, vươn mũi chân đón đất
                w, tuck, late = st5(u), hill(u, 0.5, 3) * (0.05 + 0.10 * long_), hill(u, 0.35, 3) * 0.05
                a0, a1 = off[q][f"ft{q}"] - Vector((0, -0.045 - 0.5 * vh * tp, zt)), on[q][f"ft{q}"] - Vector((0, -0.005 + 0.5 * vh * ta, zl))
                s |= {f"ft{q}": Vector((lerp(a0.x, a1.x, w), y + lerp(a0.y, a1.y, w) + late * (1.3 if q == "R" else 0.8) + tuck * 0.5, z + lerp(a0.z, a1.z, w) + tuck)), f"ftr{q}": euler(rot(0, a) @ rot(lerp(60, 24, st(u)) - 14 * hill(u))),
                      f"mtp{q}": lerp(60, 6, st(u / 0.35)) * (1 - u) + 24 * st((u - 0.8) / 0.2)}
            else:
                s |= plant(q, x * 0.125, 0.0, a, 24 * (1 - st((t - T3) / 0.075)), sole)
            s[f"toe{q}"], s[f"splay{q}"] = 0.0, 8.0
        if T2 <= t < T3:
            tether(s)
        c = trunk(s)[2]
        am = _flat1(arm(f))
        for q, d in (("R", 0.0), ("L", 1.5)):
            s |= arm_fk(c, q, **{**am, "flex": am["flex"] + d * math.sin(f / 9), "abd": am["abd"] + d})
            s[f"curl{q}"] = float(curl(f)["c"][0])
        return s

    def root(f):
        t = f / FPS
        u = fly(t) / tf
        return Matrix.Translation((0, -dist * u, rise(f) - (lerp(zt, zl, st(u)) - zt) if T2 <= t < T3 else 0.0))
    base = {**bases(sole)["STAND"], "look": look, **(mood(face) if face else {})}
    return _act(base, state, at, yaw, size, root=root, takeoff=F_[2], apex=(T2 + v / g) * FPS, land=F_[3], v0=v, rise=rise, done=F_[5], phases=F_)


BACK = Vector((0, 0.050, 1.345))                                                   # thanh đòn nằm trên cơ cầu vai, toạ độ ngực


def _bar_hands(s, at, half, had, hap, down, out=0.4, curl=0.95):
    c, r = trunk(s)[2], {}
    for q, x in (("R", -1), ("L", 1)):
        d, p = Vector((x * had[0], had[1], had[2])).normalized(), Vector((x * hap[0], hap[1], hap[2]))
        p = (p - d * p.dot(d)).normalized()
        r |= {f"ha{q}": grip(at + Vector((x * half, 0, 0)), d, p, q), f"had{q}": d, f"hap{q}": p, f"pol{q}": fold(c, q, None, down, out), f"curl{q}": curl, f"on{q}": 0.0}
    return r


def _solve(fn, lo, hi, n=26):
    """Tìm góc để fn đổi dấu (chia đôi)."""
    a = fn(lo) > 0
    for _ in range(n):
        m = (lo + hi) / 2
        if (fn(m) > 0) == a:
            lo = m
        else:
            hi = m
    return (lo + hi) / 2


def lift(kind, f0, reps=3, *, down=42, up=30, rest=18, effort=0.6, half=None, bench=0.44, at=(0, 0, 0), yaw=0.0, size=1.0, sole=SHOE, look=None, face="strain"):
    """Tập với thanh đòn: kind = "squat" | "deadlift" | "bench" | "press" | "air" (squat tay không, hai tay đưa ra trước). down/up/rest = khung hạ, nâng, nghỉ mỗi lần; effort 0..1: các lần sau chậm và run hơn, khựng ở điểm khó.
    Tay khép quanh đòn, chỉnh tay nắm và hít sâu trước lần đầu. m.bar(f) = Matrix thế giới của thanh đòn (trục x), m.depth(f) 0..1, m.reps = [(khung bắt đầu, khung thấp nhất, khung xong)].
    bench: người nằm, đầu về +y, mặt ghế cao `bench`, lưng tại gốc toạ độ."""
    first = 1 if kind == "deadlift" else 0                                         # deadlift bắt đầu từ sàn
    rows, t = [], f0 + 16
    for i in range(reps):
        slow = 1 + 0.45 * effort * i / max(1, reps - 1)
        a, b, c = t, t + down, t + down + 5 + up * slow
        rows.append((a, b, c) if not first else (a, a + up * slow, a + up * slow + 6 + down))
        t = rows[-1][2] + rest

    def stick(u):                                                                  # điểm khó: chậm lại giữa chừng
        return u + 0.075 * (0.5 + effort) * math.sin(math.tau * u)

    def depth(f):
        d = float(first)
        for a, b, c in rows:
            if f <= a:
                break
            if first:
                d = 1 - st5(stick((f - a) / (b - a))) if f < b + 6 else st5((f - b - 6) / (c - b - 6))
            else:
                d = st5((f - a) / (b - a)) if f < b + 3 else 1 - st5(stick((f - b - 3) / (c - b - 3)))
            if f < c:
                break
        return d

    def hard(f):
        """Đang gắng sức tới đâu 0..1 (lúc nâng, tăng dần theo lần)."""
        for i, (a, b, c) in enumerate(rows):
            lo, hi = (a, b) if first else (b, c)
            if lo <= f <= hi + 6:
                return hill((f - lo) / (hi + 6 - lo), 0.5, 1.2) * lerp(0.55, 1.0, i / max(1, reps - 1))
        return 0.0
    foot_y, sx = -0.045, {"squat": 0.17, "air": 0.15, "press": 0.13}.get(kind, 0.115)
    half = half or {"squat": 0.40, "deadlift": 0.275, "bench": 0.36, "press": 0.27, "air": 0.4}[kind]
    zb = SOLE + sole

    def b_lean(s):
        return s["pelr"][0] + s["sp"][0] + s["ch"][0]

    def torso(s, b):
        s |= {"pelr": (0.72 * b, 0, s["pelr"][2]), "sp": (0.20 * b, 0, 0), "ch": (0.08 * b, 0, 0)}
        return s

    def state(f):
        d, e, t = depth(f), hard(f) * effort, f / FPS
        ready = st5((f - f0) / 14)
        shake = e * 0.0022 * (math.sin(t * 61) + 0.6 * math.sin(t * 83 + 1))
        brace = ready * hill((f - f0) / 26, 0.5, 2) + sum(hill((f - a + 12) / 22, 0.5, 2) for a, _b, _c in rows[1:])
        s = {"pelr": (0, 0, 1.2 * math.sin(t * 5.1) * e), "splayR": 6.0, "splayL": 6.0, "toeR": 0.0, "toeL": 0.0}
        if kind == "bench":
            z = bench + 0.095
            pose = turned(_hang({"pel": (0, 0, 0), "pelr": (0, 0, 0), "sp": (-7, 0, 0), "ch": (-5 - 2 * brace, 0, 0), "look": (0, -3.0, 1.0), "ftR": (0, 0, 0), "ftL": (0, 0, 0), "ftrR": (0, 0, 0), "ftrL": (0, 0, 0)}), pitch=-90, to=(0, 0, z))
            s |= {k: pose[k] for k in ("pel", "pelr", "sp", "ch")}
            for q, x in (("R", -1), ("L", 1)):
                s |= plant(q, x * 0.25, -0.40, x * 14, 0.0, sole)
                s[f"splay{q}"] = 24.0
            c = trunk(s)[2]
            low, top = c @ Vector((0, -0.262, 1.215)), c @ Vector((0, -0.070 - math.sqrt((0.97 * ARM) ** 2 - (half - 0.158) ** 2) - 0.086, 1.325))
            p = low.lerp(top, 1 - d)
            p.y = lerp(top.y, low.y, st(d))
            p.z += shake * 2
            s |= _bar_hands(s, p, half, (0.10, 0.10, 1.0), (0.0, -1.0, 0.12), (0, -0.35, -1), 0.85)
            s["bar"] = p
            return s
        if kind == "press":
            s |= {"pel": (0.004 * math.sin(t * 3), -0.022 - 0.030 * hill(d, 0.6, 2), STAND_Z + sole - 0.004), "sp": (-3 - 6 * hill(1 - d, 0.35, 2), 0, 0), "ch": (-3 - 4 * hill(1 - d, 0.35, 2) - 2 * brace, 0, 0)}
            for q, x in (("R", -1), ("L", 1)):
                s |= plant(q, x * sx, 0.0, -x * 8, 0.0, sole)
            reach_z(s, sole)
            c = trunk(s)[2]
            low, top = c @ Vector((0, -0.225, 1.335)), c @ Vector((0, -0.045, 1.310 + 0.985 * ARM + 0.06))
            p = low.lerp(top, 1 - d) + Vector((0, -0.045 * hill(1 - d, 0.35, 2), shake * 2))
            s |= _bar_hands(s, p, half, (0.05, 0.28, 1.0), (0.0, -1.0, 0.28), (0, -0.45, -1), 0.15)
            s["bar"] = p
            return s
        dl = kind == "deadlift"
        back, shin = math.radians(lerp(2, 66 if dl else 96, d)), math.radians(lerp(1, 15 if dl else 33, d))
        if not dl:
            back, shin = back + math.radians(2.5 * hill(1 - d, 0.35, 2) * effort), shin
        hip = Vector((shake * 1.5, -L2 * math.sin(shin) + L1 * math.sin(back) - 0.005 - (0.0 if dl else 0.032 * (1 - d)), zb + (L2 * math.cos(shin) + L1 * math.cos(back)) * 0.9935 - 0.006 * d))
        s["pel"] = tuple(hip)
        for q, x in (("R", -1), ("L", 1)):
            s |= plant(q, x * sx, 0.0, x * (12 if not dl else 2), 0.0, sole)
            s[f"splay{q}"] = lerp(6, 26 if not dl else 5, st(d * 1.4))
        if dl:
            s["pel"] = (hip.x, hip.y, hip.z)
            z = lerp(0.225 + 0.012, STAND_Z + sole - 0.128, 1 - d) + shake
            p = Vector((0, lerp(-0.112, -0.105, d) - 0.010 * hill(1 - d, 0.5, 2), z))
            had, hap = Vector((0.0, -0.04, -1.0)), Vector((0.0, 1.0, 0.0))
            w = grip(p + Vector((-half, 0, 0)), had, hap)

            def gap(b):
                return (trunk(torso(dict(s), b))[2] @ J["shR"] - w).length - 0.988 * ARM
            torso(s, _solve(gap, 0, 104) if gap(0) > 0 else 0.0)
            s["ch"] = (s["ch"][0] + 7 * d - 3 * brace, 0, 0)
            reach_z(s, sole)
            s |= _bar_hands(s, p, half, (0.0, -0.04, -1.0), (0.0, 1.0, 0.0), (0, 0.8, -0.6), 0.6)
            s["bar"] = p
            return s
        torso(s, _solve(lambda b: (trunk(torso(dict(s), b))[2] @ BACK).y - foot_y - (0.045 if kind == "air" else 0.0), 0, 80))
        s["ch"] = (s["ch"][0] - 2.5 * brace, 0, 0)
        reach_z(s, sole)
        c = trunk(s)[2]
        if kind == "air":                                                          # tay đưa ra trước để giữ thăng bằng khi hạ
            for q in "RL":
                s |= arm_fk(c, q, flex=lerp(4, 62 + b_lean(s), st5(d * 1.15)), abd=lerp(9, 4, d), elbow=lerp(16, 26, d), inward=16, pro=lerp(22, 78, d))
                s[f"curl{q}"] = 0.25
            s["bar"] = c @ BACK
            return s
        p = c @ BACK
        wig = 0.006 * hill((f - f0) / 14, 0.5, 2) * math.sin(f * 0.9)               # xoay cổ tay chỉnh tay nắm
        s |= _bar_hands(s, p, half + wig, (-0.30, -0.10, 0.95), (0.05, -1.0, -0.12), (0, 0.55, -1), 0.25)
        s["bar"] = p
        return s
    fast = lru_cache(None)(state)
    names = [k for k in fast(0.0) if k != "bar"]
    put = place(at, yaw, size)
    base = {**bases(sole)["LIE" if kind == "bench" else "STAND"], "look": look or ((0, 0.3, 2.6) if kind == "bench" else (0, -3.0, 1.15))}
    base |= {k: v for k, v in fast(0.0).items() if k in base}
    calm, worked = mood("focus", 0.8), mood(face)
    drv = drives(fast, names) | {k: (lambda f, k=k: (1.0, lerp(calm[k], worked[k], hard(f)))) for k in act.FACE}
    if kind == "deadlift" and not look:                                            # cổ thẳng theo lưng: cúi thì nhìn sàn phía trước
        drv["look"] = lambda f: (1.0, Vector((0, -3.0, 1.35)).lerp(Vector((0, -1.7, 0.10)), depth(f)))
    m = Move(base, drv, lambda _f: put, depth=depth, reps=rows, hard=hard, done=rows[-1][2] + 10, bar=lambda f: put @ Matrix.Translation(fast(f)["bar"]))
    return m.plus(idle("seated" if kind != "bench" else "lying", 3, arms=False, look=False, k=0.6))


def curl(f0, reps=4, *, sides="RL", alternate=True, tempo=(34, 26), effort=0.5, at=(0, 0, 0), yaw=0.0, size=1.0, sole=SHOE, look=(0, -3.5, 1.35), face="strain"):
    """Cuốn tạ tay. m.dumbbell("R", f) = Matrix thế giới của tạ (trục x là cán). m.flexed(q, f) 0..1 = bắp tay co tới đâu."""
    lo, up = tempo
    span = lo + up + 10

    def amount(q, f):
        t = f - f0 - (span / 2 if alternate and q == "L" else 0)
        i = math.floor(t / span)
        if t < 0 or i >= reps:
            return 0.0
        u, slow = t - i * span, 1.0
        return st5((u / up / slow) + 0.05 * effort * math.sin(math.tau * u / up)) if u < up + 4 else 1 - st5((u - up - 4) / lo)
    base = {**bases(sole)["STAND"], "look": look}

    def state(f):
        a = {q: amount(q, f) if q in sides else 0.0 for q in "RL"}
        e, t = max(a.values()), f / FPS
        diff = a["R"] - a["L"]
        s = {"pel": (0.010 * diff, -0.024 - 0.008 * e, STAND_Z + sole - 0.002), "pelr": (-1.5 * e, 1.5 * diff, 1.2 * diff), "sp": (-2.5 * e * (0.5 + effort), 0, -1.2 * diff), "ch": (-2.0 * e, 2 * diff, -1.5 * diff)}
        c = trunk(s)[2]
        for q in "RL":
            z, trem = a[q], 0.8 * effort * hill(a[q], 0.5, 1) * math.sin(t * 57)
            s |= arm_fk(c, q, flex=lerp(-2, 17, z ** 1.5), abd=11, elbow=lerp(16, 134, z) + trem, inward=lerp(6, 14, z), pro=lerp(-62, -92, st(z * 2)) if q in sides else 22, wrist=lerp(2, 12, z))
            s[f"curl{q}"] = 0.95 if q in sides else 0.35
        return s
    m = _act(base, state, at, yaw, size)
    fast, put = m.state, m.put

    def bell(q, f):
        s = fast(f)
        d, p = Vector(s[f"had{q}"]).normalized(), Vector(s[f"hap{q}"]).normalized()
        x = d.cross(p).normalized()
        r = Matrix((x, d, x.cross(d))).transposed()
        return put @ Matrix.Translation(Vector(s[f"ha{q}"]) + d * 0.088 + p * 0.030) @ r.to_4x4()
    calm, worked = mood("focus", 0.7), mood(face)
    m["drive"] |= {k: (lambda f, k=k: (1.0, lerp(calm[k], worked[k], max(amount(q, f) for q in sides) ** 2 * lerp(0.4, 1, effort)))) for k in act.FACE}
    m.dumbbell, m.flexed, m.done = bell, amount, f0 + reps * span + span / 2
    return m.plus(idle("seated", 5, arms=False, look=False))


# ---------------------------------------------------------------- đẩy tạ
def shot_put(release, *, angle=38.0, speed=11.0, at=(0, 0, 0), yaw=0.0, size=1.0, sole=SHOE, g=G, face="strain"):
    """Đẩy tạ kiểu trượt, tay phải: đứng quay lưng, hạ thấp, trượt qua vòng, xoay hông rồi vai, đẩy tay, đảo chân giữ thăng bằng. Hướng đẩy = −y của người (xoay bằng yaw), at = tâm vòng (bán kính 1,07 m).
    release = khung tạ rời tay (bắt đầu chuyển động từ release − 60). Trả về m.ball(f) = tâm tạ (cầm rồi bay, dừng trên sàn), m.p0, m.v0, m.landing (khung), m.angle."""
    R = release
    rows = [(-72, (0.0, 0.92, 0.880), 0, -180, 0, 0, 0), (-60, (0.0, 0.92, 0.884), -2, -180, 0, 0, -1), (-45, (0.055, 0.845, 0.660), 42, -180, 0, 0, 16), (-38, (0.055, 0.80, 0.640), 42, -179, 0, 0, 17), (-29, (0.050, 0.60, 0.620), 40, -176, 0, -2, 16),
            (-20, (0.035, 0.30, 0.625), 32, -164, -3, -10, 14), (-14, (0.025, 0.055, 0.645), 20, -142, -9, -24, 10), (-8, (0.035, -0.085, 0.700), 4, -98, -11, -42, 3), (-4, (0.050, -0.19, 0.785), -5, -46, -4, -34, -7), (0, (0.060, -0.34, 0.915), -5, -8, 6, 8, -11),
            (5, (0.045, -0.46, 0.935), 6, 16, 6, 24, 3), (13, (0.020, -0.57, 0.760), 22, 32, 2, 20, 11), (22, (0.010, -0.60, 0.790), 14, 24, -2, 10, 7), (38, (0.0, -0.60, 0.872), 0, 6, 0, 0, 0)]
    body = through([(R + f, {"pel": p, "pelr": (a, y, r), "sp": (0.9 * b, 0.45 * tw, 0), "ch": (0.8 * b, 0.55 * tw, 0)}) for f, p, a, y, r, tw, b in rows])
    step = feet([(R - 41, R - 12, "L", 0.13, -0.585, -42, 0.15, -4), (R - 24, R - 15, "R", 0.02, 0.05, -122, 0.022, 14), (R - 10, R - 3, "R", 0.03, 0.0, -45, 0.014, 40), (R + 3, R + 12, "R", 0.0, -0.76, 12, 0.10, 8), (R + 4, R + 14, "L", 0.06, -0.12, 6, 0.17, 22)],
                {"R": (0.095, 0.93, -172), "L": (-0.095, 0.91, -188)}, sole)
    left = _arms([(R - 72, {**ARM0, "abd": 14}), (R - 60, {"flex": 70, "abd": 24, "elbow": 30}), (R - 45, {"flex": 62, "abd": 6, "elbow": 16}), (R - 20, {"flex": 48, "abd": 26, "elbow": 20}), (R - 10, {"flex": 30, "abd": 78, "elbow": 24, "inward": 0}), (R - 4, {"flex": 34, "abd": 72, "elbow": 62}),
                  (R, {"flex": 4, "abd": 36, "elbow": 108, "inward": 30}), (R + 6, {"flex": -24, "abd": 58, "elbow": 58}), (R + 14, {"flex": -8, "abd": 66, "elbow": 40, "inward": 10}), (R + 38, ARM0)])
    a0 = math.radians(angle)
    push, back = Vector((0, -math.cos(a0), math.sin(a0))), Vector((0.10, math.sin(a0), math.cos(a0)))
    v0 = push * speed

    def torso(f):
        s = _flat1(body(f))
        x, y, z = s["pel"]
        s |= {"pel": (x, y, z + sole), **step(f), "splayR": 8.0, "splayL": 10.0}
        reach_z(s, sole, legs=step.planted(f))
        return tether(s)
    torso = lru_cache(None)(torso)
    neck = lru_cache(None)(lambda f: trunk(torso(f))[2] @ SHOT)
    sh0 = trunk(torso(float(R)))[2] @ J["shR"]
    wr0 = sh0 + (push + Vector((0, 0, 0.12))).normalized() * 0.965 * ARM
    p0 = wr0 + back.normalized() * 0.075 + push * 0.062
    n = min(7.0, max(3.0, 2 * (p0 - neck(float(R - 5))).length / (speed / FPS)))

    def held(f):
        if f <= R - n:
            return neck(f)
        u = (f - R + n) / n
        a = neck(float(R - n))
        return hermite(a, p0, (a - neck(float(R - n - 0.5))) * 2 * n * 0.6, v0 / FPS * n, min(1.0, u))

    def state(f):
        s = dict(torso(f))
        c = trunk(s)[2]
        l_ = _flat1(left(f))
        s |= arm_fk(c, "L", **l_)
        s["curlL"] = 0.35 if f < R - 6 else 0.5
        grab, _p = _shot_hand(s)
        fk = arm_fk(c, "R", **ARM0)
        if f <= R:
            w = st5((f - R + n) / n)
            hd, hp = wrist_turn(grab["hadR"], grab["hapR"], back, push, w)
            hd, hp = hd.normalized(), hp.normalized()
            b = held(f)
            s |= {"haR": b - hd * 0.075 - hp * 0.062, "hadR": hd, "hapR": hp, "polR": Vector((-1.0, lerp(0.25, 0.75, w), lerp(-0.35, 0.05, w))), "curlR": lerp(0.32, 0.10, w), "elbR": 40.0, "onR": 0.0, "ball": b}
        else:                                                                      # tay vuốt theo hướng đẩy rồi hạ dần
            u, k = (f - R) / 12, st5((f - R - 9) / 26)
            d = Vector((0.12 * u, -1, lerp(0.85, -0.25, st(u / 1.1)))).normalized()
            wr = c @ J["shR"] + d * lerp(0.965, 0.86, st(u)) * ARM
            hd, hp = wrist_turn(back, push, d, Vector((0.35, -0.2, -0.9)), st(u / 0.6))
            hd2, hp2 = wrist_turn(hd, hp, fk["hadR"], fk["hapR"], k)
            s |= {"haR": wr.lerp(fk["haR"], k), "hadR": hd2, "hapR": hp2, "polR": Vector((-1.0, 0.75, 0.05)).lerp(fk["polR"], k), "curlR": lerp(0.10, 0.35, k), "elbR": 40.0, "onR": 0.0, "ball": p0}
        s |= {"toeR": 0.0, "toeL": 0.0}
        return s
    fast, put = lru_cache(None)(state), place(at, yaw, size)
    P0, V0 = put @ p0, put.to_3x3() @ v0
    fly = ballistic(P0, V0, g, R, Vector((*at, 0)[:3]).z + 0.055)
    inv = put.inverted()

    def look(f):
        b = inv @ fly(max(R, f - 2))
        far = Vector((b.x, min(b.y, -2.4), max(0.9, b.z)))
        seq = through([(R - 72, {"l": (0.3, 3.4, 1.2)}), (R - 48, {"l": (0.3, 2.6, 0.2)}), (R - 14, {"l": (0.6, 2.0, 0.7)}), (R - 7, {"l": (-1.6, 0.4, 1.6)}), (R - 1, {"l": (0.0, -3.0, 2.9)})])
        return Vector(seq(f)["l"]).lerp(far, st5((f - R) / 9)) if f < R + 9 else far
    names = [k for k in fast(0.0) if k != "ball"]
    base = {**bases(sole)["STAND"], **{k: v for k, v in fast(0.0).items() if k != "ball"}, "look": (0, 3, 1.2)}
    calm, worked, after = mood("focus"), mood(face), mood("curious", 0.6)
    drv = drives(fast, names) | {"look": lru_cache(None)(lambda f: (1.0, look(f)))}
    drv |= {k: (lambda f, k=k: (1.0, lerp(lerp(calm[k], worked[k], st((f - R + 16) / 10)), after[k], st((f - R - 6) / 12)))) for k in act.FACE}
    m = Move(base, drv, lambda _f: put, ball=lambda f: put @ fast(f)["ball"] if f <= R else fly(f), release=R, p0=P0, v0=V0, landing=fly.end, angle=angle, start=R - 60, done=R + 38)
    return m.plus(idle("relaxed", 5, arms=False, shift=False, look=False, w=lambda f: st((f - R - 40) / 20) + 1 - st((f - R + 66) / 8)))


def kick(f0, reps=1, *, seat=0.62, up=7, hold=5, rest=26, side="R", effort=0.8, at=(0, 0, 0), yaw=0.0, size=1.0, sole=SHOE, look=(0, -3, 1.2), face="strain"):
    """Ngồi ghế cao đo lực, một cẳng chân đá thẳng ra đẩy thanh đệm (up ít khung = bật nhanh). m.pad(f) = Matrix giữa mặt trước cẳng chân (đặt đệm), m.knee(f) = độ duỗi 0..80, m.reps, m.done."""
    T = up + hold + rest
    b = bases(sole)["STAND"]

    def ang(f):
        k = min(reps - 1, max(0, int((f - f0) // T)))
        u = f - f0 - k * T
        return 78 * (st5(u / up) - st((u - up - hold) / (rest * 0.7))) + 4 * settle((u - up) / FPS, 5, 0.06) if u > 0 else 0.0

    def state(f):
        e = effort * (st((f - f0 + 6) / 6) * hill(min(1.0, max(0.0, ((f - f0) % T) / T)), 0.3, 2) if f0 - 6 < f < f0 + reps * T else 0.0)
        s = {"pel": Vector((0, 0.01 * e, seat + 0.088)), "pelr": (-7 - 6 * e, 0, 0), "sp": (5 + 1 * e, 0, 0), "ch": (5 + 4 * e, 0, 0), "headr": (3 * e, 0, 0), "splayR": 5.0, "splayL": 5.0, "toeR": 0.0, "toeL": 0.0}
        p = trunk(s)[0]
        for q, x in (("R", -1), ("L", 1)):
            a = ang(f) if q == side else 3 + 3 * wob(f / FPS, 2)
            kn = p @ J[f"hip{q}"] + Vector((x * 0.03, -0.995, -0.09)).normalized() * L1
            s |= {f"ft{q}": kn + rot(-a - 2) @ Vector((0, 0, -L2 * 0.995)), f"ftr{q}": (-a - 2 + (14 - 22 * a / 78 if q == side else 12), -x * 3, 0), f"mtp{q}": 0.0}
        c = trunk(s)[2]
        for q, x in (("R", -1), ("L", 1)):                                         # tay bấu mép ghế
            s |= {f"ha{q}": Vector((x * 0.235, 0.045, seat + 0.105)), f"had{q}": Vector((-x * 0.10, -0.30, -0.95)), f"hap{q}": Vector((-x * 0.99, 0.05, -0.1)), f"pol{q}": fold(c, q, None, (0, 1, -0.3), 0.6), f"curl{q}": 0.75 + 0.2 * e, f"on{q}": 0.0, f"elb{q}": 15.0}
        return s
    base = {**b, "look": look, **mood("focus")}
    m = _act(base, state, at, yaw, size, knee=ang, reps=[(f0 + i * T, f0 + i * T + up) for i in range(reps)], done=f0 + reps * T)
    on = lru_cache(None)(lambda f: max(0.0, min(1.0, ang(f - 1) / 50)))
    m["drive"] = {**m["drive"], **{k: (lambda f, k=k: (on(f), mood(face)[k])) for k in act.FACE}}

    def pad(f):
        s = m.state(f)
        kn = trunk(s)[0] @ J[f"hip{side}"] + Vector((0, -0.995, -0.09)).normalized() * L1
        a = rot(-ang(f) - 2)
        return m.put @ Matrix.Translation(kn + a @ Vector((0, -0.062, -0.72 * L2))) @ a.to_4x4()
    m.pad = pad
    return m.plus(idle("seated", 7, arms=False, shift=False))


def tug(pull, f0=0, f1=300, *, ground="grip", phase=0.0, z=0.88, at=(0, 0, 0), yaw=0.0, size=1.0, sole=SHOE, look=(-0.2, -6, 1.1), face="strain", curl=1.0, palm=0.030, slip=None):
    """Kéo co: dây chạy dọc trục y của người ngay trên at, người đứng bên trái dây, đối thủ ở phía −y. pull(khung) = mét dây đã chạy về phía sau lưng người này (đội kia dùng −pull).
    ground = "grip" (đế bám, bước lùi từng bước) | "ice" (chân trượt theo dây, giày không bám). f0 = khung dây căng. phase 0..1 lệch nhịp giữa người cùng đội (cách nhau ≥ 0,9 m).
    slip = khung giày bung khỏi đất (chỉ với ground="ice"): hai chân vọt ra trước, người ngã ngồi phịch xuống. m.rope(f) = [điểm tay trước, điểm tay sau] để dựng dây."""
    foot0 = {"L": (0.29, -0.30, -8), "R": (0.13, 0.12, -52)}
    tight = lambda f: st5((f - f0 + 4) / 12)  # noqa: E731
    low = lambda f: (z + sole - 0.50) * min(1.0, max(0.0, f - slip) / (0.40 * FPS)) ** 1.8 if slip is not None else 0.0  # noqa: E731  — ngã thì tay kéo dây xuống theo
    rows, spot, busy = [], {"R": 0.0, "L": 0.0}, -1e9
    if ground == "grip":
        for f in range(int(f0), int(f1)):                                          # chân nào bị bỏ lại nhiều hơn thì bước
            if f < busy:
                continue
            err = {q: pull(f + 5) - spot[q] for q in "RL"}
            q = max(err, key=lambda k: abs(err[k]))
            if abs(err[q]) > 0.09:
                spot[q] = pull(f + 7) + 0.13 * math.copysign(1, err[q])
                x, y, a = foot0[q]
                rows.append((f, f + 7, q, x + 0.015 * math.sin(f), y + spot[q], a, 0.045, 4))
                busy = f + 7
    step = feet(rows, foot0, sole)

    def state(f):
        k, t, d = tight(f), f / FPS, pull(f)
        h = k * (0.5 + 0.5 * math.sin(math.tau * (1.05 * t + phase))) ** 1.6
        v = (pull(f + 1) - pull(f - 1)) * FPS / 2
        sk = min(1.0, max(0.0, -v * 1.5)) if ground == "ice" else 0.0
        s = {"pel": Vector((0.170 + 0.008 * wob(t, phase * 9), lerp(0.06, 0.13, k) + d + 0.045 * h - 0.05 * sk, lerp(0.815, 0.665, k) - 0.030 * h + 0.03 * sk + sole)), "pelr": euler(rot(0, lerp(-24, -12, k)) @ rot(lerp(4, -20, k) - 4 * h + 12 * sk, 0, lerp(0, 5, k))),
             "sp": (lerp(4, 0, k) - 2 * h + 5 * sk, -5, 0), "ch": (lerp(5, 5, k) - 3 * h + 5 * sk, -5, 0), "headr": (4 * h, 0, 4 * h * math.sin(phase * 7)), "splayR": 9.0, "splayL": 5.0, "toeR": 0.0, "toeL": 0.0}
        if ground == "ice":
            for q in "RL":
                x, y, a = foot0[q]
                jit = 0.022 * sk * math.sin(t * 23 + (2 if q == "R" else 0))
                s |= plant(q, x + jit, y + d - 0.05 * sk * (q == "L"), a + 160 * jit, 0.0, sole)
            if slip is not None and f > slip:
                u, out = min(1.0, (f - slip) / (0.40 * FPS)) ** 1.8, st5((f - slip) / (0.34 * FPS))
                back = settle((f - slip) / FPS - 0.40, 2.2, 0.16)                      # chạm đất thì nảy nhẹ
                hx, hy, hz = s["pel"]
                s["pel"] = Vector((lerp(hx, 0.02, u), hy + 0.16 * u, lerp(hz, 0.115 + sole, u) + 0.020 * max(0.0, back)))
                s["pelr"] = euler(rot(0, lerp(-12, -4, u)) @ rot(lerp(-20, -16, u) - 5 * back, 0, lerp(5, 0, u)))
                s["sp"], s["ch"] = (lerp(s["sp"][0], 10, u) + 4 * back, -3, 0), (lerp(s["ch"][0], 14, u) + 4 * back, -3, 0)
                for q, lx, ly in (("L", 0.17, -0.62), ("R", -0.13, -0.50)):
                    x, y, a = foot0[q]
                    s |= plant(q, lerp(x, lx, out), lerp(y, ly, out) + d, lerp(a, 14 if q == "L" else -18, out), -20 * out, sole, z=0.10 * math.sin(math.pi * min(1.0, (f - slip) / (0.44 * FPS))))
        else:
            s |= step(f)
        reach_z(s, sole, legs=step.planted(f) if ground == "grip" else "" if slip is not None and f > slip else "RL")
        tether(s)
        c = trunk(s)[2]
        for q, y in (("L", -0.08), ("R", 0.11)):
            had, hap = Vector((-0.95, -0.25, -0.12)), Vector((-0.10, 0.45, 0.80)) if q == "L" else Vector((0.02, 0.45, -0.88))
            hap = (hap - had * hap.dot(had) / had.length_squared).normalized()
            s |= {f"ha{q}": grip((0, y + d, z + sole - low(f)), had, hap, q, palm=palm), f"had{q}": had, f"hap{q}": hap, f"pol{q}": fold(c, q, None, (0, 0.6, -1), 1.15 if q == "R" else 0.45), f"curl{q}": curl, f"on{q}": 0.0, f"elb{q}": 15.0}
        return s
    base = {**bases(sole)["LEAN"], "look": look, **mood("focus")}
    m = _act(base, state, at, yaw, size, steps=[(b, q) for _a, b, q, *_r in rows])
    m["drive"] = {**m["drive"], **{k: (lambda f, k=k: (tight(f), mood(face)[k])) for k in act.FACE}}
    m.rope = lambda f: [m.put @ Vector((0, y + pull(f), z + sole - low(f))) for y in (-0.08, 0.11)]
    return m.plus(idle("tired", int(phase * 10) + 1, arms=False, shift=False, look=False, k=0.5))


# ---------------------------------------------------------------- đạp xe, xoay trên băng, đánh gôn
SADDLE, BARS, CRANK = Vector((0, 0.205, 0.955)), (Vector((-0.235, -0.415, 0.995)), Vector((0.235, -0.415, 0.995))), Vector((0, 0, 0.285))      # khớp props.bicycle
HEAD1, STEER = Vector((0, -0.405, 0.87)), Vector((0, 0.05, 0.17)).normalized()


def cycle(speed=4.0, *, dist=None, turn=None, steer=None, roll=None, shaky=0.0, hands=True, start=0, at=(0, 0, 0), yaw=0.0, size=1.0, sole=SHOE, look=(0, -9, 1.0), face=None, seed=4):
    """Đạp xe tới trước, khớp props.bicycle: S.move(xe.root, m.bike, scale=True); turn = xe.ride(S, m.dist, m.steer). at = chỗ xe ở khung `start`. size nhỏ (trẻ em) thì xe nhỏ theo.
    dist = hàm(khung) → mét (mặc định speed đều). turn = hàm(khung) → góc đùi đĩa rad (mặc định như xe.ride; giữ nguyên = thả trôi không đạp). steer, roll = độ (+ = trái).
    shaky 0..1 = mới tập đi: tay lái và thân lắc ngược pha, người ghì cứng. hands=False = buông tay."""
    go = dist or (lambda f: speed * (f - start) / FPS)
    spin_ = turn or (lambda f: go(f) / (0.34 * 2.6))
    t_ = lambda f: f / FPS
    bar = lru_cache(None)(lambda f: (steer(f) if steer else 0.0) + 1.2 * wob(t_(f), seed) + 15 * shaky * wob(t_(f) * 1.5 + 0.25, seed + 1))
    tip = lru_cache(None)(lambda f: (roll(f) if roll else 0.0) + 0.5 * wob(t_(f) * 0.9, seed + 2) - 5.0 * shaky * wob(t_(f) * 1.5, seed + 1))
    put = place(at, yaw, size)

    def root(f):
        return Matrix.Translation(Vector((0, -go(f) / size, 0))) @ rot(0, 0, tip(f)).to_4x4()

    def state(f):
        a, w = spin_(f), tip(f)
        rate = min(1.0, abs(spin_(f + 1) - spin_(f - 1)) * 4)
        s = {"pel": SADDLE + Vector((0.006 * math.sin(a), 0.015, 0.078)), "pelr": (23 if hands else 5, 2 * math.sin(a) * rate, 2.2 * math.sin(a) * rate - 0.7 * w), "sp": (14 if hands else 3, 0, -0.2 * w), "ch": (9 if hands else 3, -1.5 * math.sin(a) * rate, -1.2 * math.sin(a) * rate),
             "headr": (0, 0, -0.5 * w), "splayR": 3.0, "splayL": 3.0, "toeR": 0.0, "toeL": 0.0}
        for q, x in (("R", -1), ("L", 1)):
            b = a if q == "R" else a + math.pi                                     # 0 = bàn đạp ở trên cùng, tăng = đi ra trước
            pad = CRANK + Vector((x * 0.115, -0.170 * math.sin(b), 0.170 * math.cos(b) + 0.011))
            m = rot(0, -x * 5) @ rot(13 + 11 * math.cos(b - math.radians(240)))
            s |= {f"ft{q}": pad - m @ Vector((BALL[q].x * 0.5, BALL[q].y + 0.012, -SOLE - sole)), f"ftr{q}": euler(m), f"mtp{q}": 0.0}
        tether(s)
        c, h = trunk(s)[2], Matrix.Rotation(math.radians(bar(f)), 3, STEER)
        for q, x, g in (("R", -1, BARS[0]), ("L", 1, BARS[1])):
            if hands:
                had, hap = h @ Vector((-x * 0.06, -0.93, -0.36)), h @ Vector((0, 0.36, -0.93))
                s |= {f"ha{q}": grip(HEAD1 + h @ (g - HEAD1), had, hap, q, 0.078, 0.030), f"had{q}": had, f"hap{q}": hap, f"pol{q}": fold(c, q, None, (0, 0.5, -1), 0.7), f"curl{q}": 0.95, f"on{q}": 0.0, f"elb{q}": 15.0}
            else:
                s |= {**arm_fk(c, q, flex=8 + 3 * wob(t_(f), x), abd=12 + 0.8 * x * w, elbow=24, inward=20), f"curl{q}": 0.35}
        return s
    base = {**bases(sole)["SEATED_BIKE"], "look": look, **(mood(face) if face else {})}
    m = _act(base, state, at, yaw, size, root=root, dist=go, turn=spin_, steer=bar, roll=tip)
    m.bike = lambda f: put @ root(f)
    return m.plus(idle("tired" if shaky > 0.5 else "relaxed", seed, arms=False, shift=False, look=shaky < 0.5, k=0.6))


def spin(f0=0, *, tight=(40, 62), out=None, slow=1.5, ratio=3.0, up=26, clockwise=False, at=(0, 0, 0), yaw=0.0, size=1.0, sole=SHOE, look=(0, -4, 1.45), face=None, girl=0.0):
    """Xoay đứng trên băng quanh mũi chân trái. f0 = vào vòng, mất `up` khung để đạt `slow` vòng/giây; tight = (bắt đầu thu tay, thu xong): quán tính giảm `ratio` lần nên tốc độ tăng đúng `ratio` lần (động lượng giữ nguyên).
    out = khung dang tay lại, xoay chậm dần. m.rate(f) = vòng/giây, m.inertia(f), m.turns(f) = tổng số vòng, m.arms(f) 0 dang .. 1 khép."""
    b_, sgn = bases(sole), -1 if clockwise else 1
    a, b = b_["SKATE_WIDE"], b_["SKATE_TIGHT"]
    keep = [k for k in a if k[:2] != "at" and k not in act.FACE and k in b and k != "look"]
    pull = lru_cache(None)(lambda f: st5((f - tight[0]) / (tight[1] - tight[0])) * (1 - (st5((f - out) / 16) if out else 0.0)))

    def inertia(f):
        return 1.0 / (1 + (ratio - 1) * pull(f) ** 1.25)

    def rate(f):
        return slow * st5((f - f0) / up) / inertia(f) * (math.exp(-max(0.0, f - out) / 70) if out else 1.0)
    n0 = int(f0) - 2

    @lru_cache(None)
    def whole(i):
        return 0.0 if i <= n0 else whole(i - 1) + sum(rate(i - 1 + (j + 0.5) / 8) for j in range(8)) / 8 / FPS
    for i in range(n0, int(f0) + 1500, 50):                                        # tính dần để không đệ quy sâu
        whole(i)

    def turns(f):
        i = math.floor(f)
        return whole(i) + (f - i) * rate((f + i) / 2) / FPS

    def state(f):
        u, late, t = pull(f), pull(f - 2), f / FPS
        s, w = {}, min(1.0, rate(f) / slow)
        for k in keep:
            if k[:3] in ("had", "hap"):
                continue
            p, q, v = act.flat(a[k]), act.flat(b[k]), late if k[:2] in ("cu", "po") else u
            s[k] = [i + (j - i) * v for i, j in zip(p, q, strict=True)]
        for q in "RL":
            s[f"had{q}"], s[f"hap{q}"] = wrist_turn(Vector(a[f"had{q}"]).normalized(), Vector(a[f"hap{q}"]).normalized(), Vector(b[f"had{q}"]).normalized(), Vector(b[f"hap{q}"]).normalized(), late)
            s[f"ha{q}"] = Vector(s[f"ha{q}"]) + Vector((0, -0.10 * hill(u, 0.5, 2), 0.02 * math.sin(t * 2.2) * (1 - u) * (1 if q == "R" else -1)))
        s["ftR"] = Vector(s["ftR"]) + Vector((0, 0, 0.015 * math.sin(t * 3.1)))
        s["ch"] = [s["ch"][0] - 2 * w, s["ch"][1], s["ch"][2] + 1.2 * math.sin(t * 2.0)]
        s["headr"] = (0, -sgn * 10 * w * (1 - 0.5 * u), 0)
        return tether(s)
    foot = Vector((0.0, -0.10, 0))                                                 # điểm tì: mũi lưỡi trượt chân trái

    def root(f):
        w, t = min(1.0, rate(f) / slow), f / FPS
        lean = 1.6 * w * (1 - 0.6 * pull(f)) + 1.0 * w * abs(math.sin(t * 1.1))
        drift = Vector((0.05 * math.sin(t * 0.9), 0.05 * math.cos(t * 0.7) - 0.05, 0)) * w
        tilt = Matrix.Rotation(math.radians(lean), 4, Vector((math.cos(t * 2.4), math.sin(t * 2.4), 0)))
        return Matrix.Translation(foot + drift + Vector((0, 0, 0.17 * math.sin(math.radians(lean))))) @ tilt @ Matrix.Rotation(sgn * math.tau * turns(f), 4, "Z") @ Matrix.Translation(-Vector((0.022, 0, 0)) - foot)
    base = {**a, "look": look, **(mood(face) if face else mood("focus", 0.5))}
    m = _act(base, state, at, yaw, size, names=[*keep], root=root, rate=rate, inertia=inertia, turns=turns, arms=pull)
    return m


def golf(impact, *, tee=0.050, speed=58.0, launch=13.0, at=(0, 0, 0), yaw=0.0, size=1.0, sole=SHOE, flight=(0, 0), face="focus"):
    """Vung gậy gôn tay phải, mặt quay về bóng (−y), bóng bay sang TRÁI người (+x). impact = khung chạm bóng (bắt đầu đưa gậy ở impact − 34, đứng ngắm trước đó).
    m.club(f) = Matrix cho props.club, m.p0 = tâm bóng (đặt tee, bóng ở đây), m.v0 = vận tốc lúc rời gậy, m.ball(f) = nằm yên rồi bay thẳng (có trọng lực, không có gió), tee = cao tâm bóng, m.top, m.finish."""
    R = impact
    body = through([(R - 60, {"x": -0.004, "z": 0.845, "py": -2, "cy": 0, "p": 25, "b": 15, "r": 4}), (R - 34, {"x": -0.004, "z": 0.845, "py": -2, "cy": 0, "p": 25, "b": 15, "r": 4}), (R - 24, {"cy": -26, "py": -10}),
                    (R - 10, {"x": -0.032, "z": 0.838, "py": -42, "cy": -50, "p": 25, "b": 14, "r": 0}), (R - 6, {"x": 0.0, "z": 0.825, "py": -26, "cy": -53}), (R - 3, {"py": 10, "cy": -38}), (R, {"x": 0.075, "z": 0.850, "py": 38, "cy": -16, "p": 23, "b": 13, "r": 9}),
                    (R + 4, {"x": 0.105, "z": 0.868, "py": 62, "cy": 10, "p": 17, "b": 9, "r": 9}), (R + 13, {"x": 0.135, "z": 0.880, "py": 86, "cy": 30, "p": 3, "b": -4, "r": 2}), (R + 40, {"x": 0.140, "z": 0.880, "py": 84, "cy": 26, "p": 2, "b": -2, "r": 0})])
    swing = through([(R - 60, {"t": 9, "a": 12}), (R - 34, {"t": 9, "a": 12}), (R - 26, {"t": -40, "a": -68}), (R - 18, {"t": -98, "a": -180}), (R - 10, {"t": -146, "a": -252}), (R - 8, {"t": -146, "a": -258}), (R - 5, {"t": -104, "a": -222}), (R - 3, {"t": -58, "a": -168}), (R - 1.4, {"t": -24, "a": -88}),
                     (R, {"t": 4, "a": 0}), (R + 1.5, {"t": 30, "a": 58}), (R + 4, {"t": 80, "a": 122}), (R + 9, {"t": 140, "a": 214}), (R + 15, {"t": 163, "a": 258}), (R + 34, {"t": 158, "a": 250})])

    def pose(f):
        b = {k: float(v[0]) for k, v in body(f).items()}
        s = {"pel": Vector((b["x"], 0.055 - 0.05 * st((f - R) / 13), b["z"] + sole)), "pelr": euler(rot(b["p"], 0, 0) @ rot(0, b["py"], 0) @ rot(0, 0, b["r"] * 0.4)), "sp": (0.45 * b["b"], 0.40 * b["cy"], 0.4 * b["r"]), "ch": (0.55 * b["b"], 0.60 * b["cy"], 0.5 * b["r"]), "headr": (0, 0, 0), "splayR": 5.0, "splayL": 10.0, "toeR": 0.0, "toeL": 0.0}
        u = st5((f - R + 2) / 15)
        p, a = 70 * u, lerp(-10, 52, u)
        fr = rot(0, a) @ Vector((BALL["R"].x, BALL["R"].y, 0)) - rot(0, -10) @ Vector((BALL["R"].x, BALL["R"].y, 0))
        s |= plant("R", -0.235 - fr.x, 0.0 - fr.y, a, p, sole) | plant("L", 0.235, 0.0, 22, 0.0, sole)
        reach_z(s, sole)
        c = trunk(s)[2]
        g = swing(f)
        th, al = math.radians(float(g["t"][0])), math.radians(float(g["a"][0]))
        w1 = Vector((0, 0.40, 0.916))
        r = lerp(0.60, 0.50, max(st((-float(g["t"][0]) - 60) / 80), st((float(g["t"][0]) - 70) / 80)))
        return s, c, c @ Vector((0, -0.05, 1.30)) + r * (-w1 * math.cos(th) + Vector((1, 0, 0)) * math.sin(th)), al
    pose = lru_cache(None)(pose)
    side = Vector((1, 0, 0))

    def near(c, h, d):                                                             # hai tay không bao giờ phải với quá tầm
        for _i in range(3):
            for q, k in (("L", 0.045), ("R", -0.045)):
                v = h - d * k - c @ J[f"sh{q}"]
                top = 0.985 * ARM + 0.035
                if v.length > top:
                    h = h - v.normalized() * (v.length - top)
        return h

    def tilt(f, z):                                                                # mặt phẳng gậy vừa đủ để đầu gậy xuống tới độ cao z
        _s, c, h, _al = pose(f)
        b = 0.6
        for _i in range(12):
            b = math.acos(min(0.97, (near(c, h, -Vector((0, math.sin(b), math.cos(b)))).z - z + 0.052 * math.sin(b)) / 0.985))
        return b
    b1, b0 = tilt(float(R), tee - 0.004), tilt(float(R - 40), tee - 0.012)

    def shaft(f):
        s, c, h, al = pose(f)
        b = lerp(b0, b1, st((f - R + 32) / 22))
        up = Vector((0, math.sin(b), math.cos(b)))
        if f < R - 20:                                                             # nhấp nhẹ gậy trước khi vung
            al = al + 0.10 * math.sin((f - R) * 0.42) * hill((f - R + 60) / 26, 0.5, 2) - 0.045 * (1 - st((f - R + 34) / 8))
        d = -up * math.cos(al) + side * math.sin(al)
        return near(c, h, d), d, side * math.cos(al) + up * math.sin(al)
    shaft = lru_cache(None)(shaft)

    def state(f):
        s, c, _h, _a = pose(f)
        s = dict(s)
        h, d, n = shaft(f)
        late, out_ = st((f - R - 3) / 8), d.cross(n)                               # out_ = hướng mũi gậy, ra xa người
        for q, k, pn in (("L", 0.045, -1), ("R", -0.045, 1)):
            had = (d * 0.72 + out_ * 0.70).normalized()
            hap = pn * n
            hap = (hap - had * hap.dot(had)).normalized()
            s |= {f"ha{q}": grip(h - d * k, had, hap, q, 0.070, 0.024), f"had{q}": had, f"hap{q}": hap, f"curl{q}": 1.0, f"on{q}": 0.0, f"elb{q}": 15.0}
        s["polL"] = fold(c, "L", None, (0, 0.2, -1), lerp(0.4, 0.9, late))
        s["polR"] = fold(c, "R", None, (0, 0.4, -1), 0.5)
        return s
    put = place(at, yaw, size)

    def club(f):
        h, d, n = shaft(f)
        return put @ Matrix.Translation(h) @ Matrix(((-n).cross(-d), -n, -d)).transposed().to_4x4()
    head = club(float(R)) @ Vector((-0.052, -0.032, -0.985))
    p0 = head + put.to_3x3() @ (side * 0.0215)
    v0 = put.to_3x3() @ Vector((math.cos(math.radians(launch)), 0, math.sin(math.radians(launch)))).normalized() * speed
    base = {**bases(sole)["STAND"], **{k: v for k, v in state(float(R - 60)).items()}, "look": (0, -0.9, 0.05), **mood(face)}
    m = _act(base, state, at, yaw, size, club=club, p0=p0, v0=v0, ball=ballistic(p0, v0, G, R), top=R - 9, finish=R + 15, start=R - 34)
    inv = put.inverted()
    spot = inv @ p0
    far = Vector((9.0, -1.2, 4.0))

    def look(f):                                                                   # ngắm đích, nhìn bóng tới sau khi chạm, rồi dõi theo
        aim = hill((f - R + 78) / 34, 0.5, 6)
        return 1.0, spot.lerp(Vector((9, -1.5, 1.2)), aim).lerp(far, st5((f - R - 3) / 9))
    glad = mood("curious", 0.7)
    m["drive"] = {**m["drive"], "look": look, **{k: (lambda f, k=k: (st((f - R - 8) / 12), glad[k])) for k in act.FACE}}
    return m.plus(idle("relaxed", 8, arms=False, shift=False, look=False, k=0.6))
