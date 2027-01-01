"""D-057 — đời thường: thả đồ, ngồi xuống, đứng lên, rơi tự do, lái xe, đẩy xe. Đạo diễn dùng qua `import moves`."""
import math
from functools import lru_cache

import act
from mathutils import Matrix, Vector
from moves_core import (_act, arm_fk, bases, _belly, carry, _dive, drives, fall, feet, FEET0, _flat1, fold, FPS, G,
    gesture, grip, hand_on, _hash, hill, idle, J, L1, L2, LEG, lerp, mood, Move, place, plant, _pose, reach_z, rot,
    settle, SHOE, st, st5, stand, STAND_Z, tether, through, trunk, wob, wrist_turn)
from moves_gait import (run, treadmill, walk)
from moves_sport import (lift)


# ---------------------------------------------------------------- cầm hai vật rồi thả
def drop(f0, *, z=1.32, gap=0.25, reach=0.46, sides="RL", late=0, at=(0, 0, 0), yaw=0.0, size=1.0, sole=SHOE, g=G, terminal=(None, None), face="curious", down="down", raise_from=None):
    """Đứng giữ hai vật ngang tầm mắt rồi thả cùng lúc ở khung f0 (`late` = tay trái thả trễ mấy khung). Ngón tay mở trước, mắt đuổi theo vật, người khom nhìn.
    raise_from = khung bắt đầu đưa tay lên từ tư thế buông. m.thing(q, f) = tâm vật (đang cầm rồi rơi, dừng ở sàn), m.hit(q) = khung chạm sàn, m.release, m.p0[q]. terminal = tốc độ giới hạn (R, L)."""
    base = {**bases(sole)["STAND_RELAXED"], **(mood(face) if face else {})}
    lift_ = 1.0 if raise_from is None else None
    legs = {k: base[k] for k in base if k[:-1] in ("ft", "ftr", "mtp", "splay")}

    def state(f):
        up = st5((f - raise_from) / 24) if lift_ is None else 1.0
        after = st5((f - f0 - 7) / 22)
        s = {**legs, "pel": Vector(base["pel"]) + Vector((0, 0.012 * up + 0.030 * after, -0.004 - 0.020 * after)), "pelr": (-1.5 * up + 13 * after, 2, -3.2), "sp": (1 - 2.0 * up + 7 * after, 1, -1.0), "ch": (1 - 2 * up + 7 * after, 0, 0)}
        reach_z(s, sole)
        c = trunk(s)[2]
        for q, x in (("R", -1), ("L", 1)):
            t0 = f0 + (late if q == "L" else 0)
            hang = arm_fk(c, q)
            if q not in sides:
                s |= hang
                s[f"curl{q}"] = 0.35
                continue
            open_ = st((f - t0 + 2) / 4)
            flick = hill((f - t0 + 1) / 11, 0.35, 3)                               # nhả tay thì bàn tay nảy nhẹ lên và ra ngoài
            ease_ = st5((f - t0 - 12) / 26)
            had, hap = Vector((-x * 0.10, -0.96, 0.10 - 0.25 * ease_)), Vector((-x * 0.30, 0.05, -0.95))
            pt = Vector((x * gap + 0.006 * wob(f / FPS, 3 + x) + x * 0.020 * flick, c.translation.y * 0 - reach - 0.02, z + sole + 0.004 * wob(f / FPS, 8 + x) + 0.022 * flick - 0.10 * ease_))
            w, u = grip(pt, had, hap, q, 0.092, 0.036), up
            a = Vector(hang[f"ha{q}"])
            s |= {f"ha{q}": a.lerp(w, u) + Vector((x * 0.03, -0.05, 0)) * 4 * u * (1 - u), f"had{q}": Vector(hang[f"had{q}"]).lerp(had, st(u * 1.1)), f"hap{q}": Vector(hang[f"hap{q}"]).lerp(hap, st(u * 1.1)), f"elb{q}": 25.0, f"on{q}": 0.0,
                  f"pol{q}": Vector(hang[f"pol{q}"]).normalized().lerp(fold(c, q, None, (0, 0.25, -1), 0.45).normalized(), u), f"curl{q}": lerp(0.80, 0.02, open_) + 0.22 * ease_}
            s["pt" + q] = s[f"ha{q}"] + s[f"had{q}"].normalized() * 0.092 + s[f"hap{q}"].normalized() * 0.036
        return s
    fast, put = lru_cache(None)(state), place(at, yaw, size)
    p0 = {q: put @ fast(float(f0 + (late if q == "L" else 0)))["pt" + q] for q in sides}
    ground = Vector((*at, 0.0)[:3]).z
    paths = {q: fall(p0[q], f0 + (late if q == "L" else 0), g, terminal[i], ground) for i, q in enumerate("RL") if q in sides}

    def thing(q, f):
        return put @ fast(f)["pt" + q] if f <= f0 + (late if q == "L" else 0) else paths[q](f)

    def hit(q):
        f = f0
        while paths[q](f).z > ground + 1e-4 and f < f0 + 3000:
            f += 1
        return f
    inv = put.inverted()

    def look(f):                                                                   # mắt: nhìn vật thật trước, rồi đuổi theo lúc rơi
        ps = [inv @ thing(q, f) for q in sides]
        m = sum(ps, Vector()) / len(ps)
        a = ps[int((f // 34) % len(ps))] if f < f0 - 14 else m
        if raise_from is not None:
            a = Vector((0.2, -4, 1.35)).lerp(a, st5((f - raise_from - 2) / 22))
        return a if down == "down" else Vector((0, -3, 1.45))
    slow = lru_cache(None)(lambda f: sum((look(f - i) * (7 - i) for i in range(7)), Vector()) / 28)
    names = [k for k in fast(0.0) if k[:2] != "pt"]
    return Move({**base, **{k: v for k, v in fast(0.0).items() if k in base}}, {**drives(fast, names), "look": lambda f: (1.0, slow(f)), "+eyes": lambda f: (1.0, look(f + 1) - slow(f))}, lambda _f: put, thing=thing, hit=hit, release=f0, p0=p0).plus(
        idle("relaxed", 4, arms=False, look=False, shift=False))


# ---------------------------------------------------------------- ngồi, đứng lên, ngồi xuống
def seat_pose(seat=0.42, sole=SHOE, *, lean=0.0, look=(0, -3, 1.15), hands="thighs"):
    """Ngồi trên mặt ghế cao `seat`, hông tại gốc toạ độ, bàn chân bằng trên sàn phía trước. hands: "thighs" | "hang"."""
    s = _pose((0, 0.0, seat + 0.088 - sole), (-6 + 0.5 * lean, 0, 0), (5 + 0.3 * lean, 0, 0), (5 + 0.2 * lean, 0, 0), feet={"R": (-0.115, -0.405, 4, 0), "L": (0.12, -0.425, -6, 0)}, splay=(7, 8), sole=sole, look=look, curl=0.28)
    for q, x in (("R", -1), ("L", 1)) if hands == "thighs" else ():
        s |= {f"had{q}": (-x * 0.18, -1, -0.30), f"hap{q}": (-x * 0.05, 0, -1), f"elb{q}": 38.0, f"on{q}": 1.0, f"at{q}": (x, 0, 0.66, 0.098, x * 0.012), f"ha{q}": (x * 0.14, -0.26, seat + 0.17)}
        s.pop(f"pol{q}")
    return s


def _rise(seat, sole, stand_y):
    """Đường đi của hông: trượt ra trước, đổ thân, nhấc khỏi ghế, vươn lên. Trả về hàm(u 0..1) → dict hông/thân."""
    z0, z1, y1 = seat + 0.088, STAND_Z + sole, stand_y - 0.018
    return through([(0.0, {"pel": (0, 0, z0), "pelr": (-6, 0, 0), "sp": (5, 0, 0), "ch": (5, 0, 0)}), (0.10, {"pelr": (-9, 0, 0), "sp": (3, 0, 0), "ch": (1, 0, 0)}), (0.36, {"pel": (0, -0.050, z0 + 0.004)}),
                    (0.44, {"pelr": (27, 0, 0), "sp": (14, 0, 0), "ch": (8, 0, 0)}), (0.52, {"pel": (0, -0.115, z0 + 0.060)}), (0.72, {"pel": (0, y1 * 0.80, lerp(z0, z1, 0.66))}), (0.76, {"pelr": (16, 0, 0), "sp": (8, 0, 0), "ch": (4, 0, 0)}),
                    (0.96, {"pel": (0, y1, z1)}), (1.0, {"pelr": (0, 0, 0), "sp": (0, 0, 0), "ch": (0, 0, 0)})])


def sit_to_stand(f0, dur=58, *, seat=0.42, dizzy=0.0, at=(0, 0, 0), yaw=0.0, size=1.0, sole=SHOE, look=(0, -3.5, 1.35), face=None):
    """Đang ngồi rồi đứng lên: kéo chân vào, đổ thân ra trước, tay chống đùi, nhấc hông, vươn thẳng, chỉnh thăng bằng. at = điểm trên sàn ngay dưới hông lúc ngồi, ghế phía sau.
    dizzy 0..1 = đứng dậy thì choáng, người đảo vòng, tay phải ôm đầu. m.up = khung rời ghế, m.done, m.end = chỗ đứng."""
    sy = -0.330
    go, base = _rise(seat, sole, sy), {**seat_pose(seat, sole, look=look), **(mood(face) if face else {})}
    step = feet([(f0 + 2, f0 + 11, "R", -0.105, sy, 6, 0.022, 6), (f0 + 7, f0 + 17, "L", 0.110, sy - 0.01, -7, 0.022, 6)], {"R": (-0.115, -0.405, 4), "L": (0.12, -0.425, -6)}, sole)

    def state(f):
        u, t = min(1.0, max(0.0, (f - f0) / dur)), (f - f0 - dur * 0.80) / FPS
        s = _flat1(go(u))
        amp = dizzy * st5(t / 0.7) * (1 - st5((t - 3.4) / 1.6)) if dizzy else 0.0
        sway = Vector((0.070 * math.sin(t * 2.3) + 0.024 * math.sin(t * 4.1 + 1), 0.040 * math.sin(t * 2.3 + 1.4) + 0.012 * math.sin(t * 5.0), -0.055 * (0.6 + 0.4 * math.sin(t * 1.7)))) * amp
        s["pel"] = Vector(s["pel"]) + sway + Vector((0, 0.012 * settle(t - 0.15, 1.2, 0.45), 0.0))
        s["pelr"] = (s["pelr"][0] + 9 * amp + 60 * sway.y, 0, -70 * sway.x)
        s["sp"], s["ch"] = (s["sp"][0] + 7 * amp + 90 * sway.y, 0, 60 * sway.x), (s["ch"][0] + 5 * amp, 0, 55 * sway.x)
        s |= step(f)
        s |= {"splayR": 7.0, "splayL": 7.0, "headr": (9 * amp + 6 * amp * math.sin(t * 2.9), 5 * amp * math.sin(t * 1.9), 9 * amp * math.sin(t * 2.3 + 0.7))}
        if u > 0.4:
            reach_z(s, sole)
        c = trunk(s)[2]
        off = st5((u - 0.62) / 0.34)
        for q, x in (("R", -1), ("L", 1)):                                         # tay chống đùi rồi buông theo đà
            fk = arm_fk(c, q, flex=2 + 16 * hill((u - 0.62) / 0.5, 0.45, 2), elbow=15 + 14 * hill((u - 0.62) / 0.5, 0.5, 2), abd=9 + 16 * amp * (q == "L"))
            s |= {f"ha{q}": fk[f"ha{q}"], f"had{q}": Vector((-x * 0.18, -1, -0.30)).lerp(fk[f"had{q}"], off), f"hap{q}": Vector((-x * 0.05, 0.1, -1)).lerp(fk[f"hap{q}"], off), f"on{q}": 1 - off, f"at{q}": (x, 0, lerp(0.66, 0.80, st5(u / 0.35)), 0.098, x * 0.014),
                  f"curl{q}": lerp(0.28, 0.35, off), f"elb{q}": lerp(38.0, 15.0, off)}
        return s
    m = _act(base, state, at, yaw, size, up=f0 + 0.46 * dur, done=f0 + dur)
    end = m.put @ Vector((0, sy, 0))
    m.end = {"at": tuple(end), "yaw": yaw}
    m = m.plus(idle("tired" if dizzy > 0.3 else "relaxed", 6, look=False, k=0.7, w=lambda f: st((f - f0 - dur) / 20)), idle("seated", 2, arms=False, look=False, w=lambda f: 1 - st((f - f0 + 8) / 10)))
    return gesture(m, "head", f0 + dur * 0.95, 62, "R") if dizzy > 0.3 else m


def stand_to_sit(f0, dur=54, *, seat=0.42, at=(0, 0, 0), yaw=0.0, size=1.0, sole=SHOE, look=(0, -3.5, 1.3), face=None):
    """Đang đứng rồi ngồi xuống: liếc ghế, đưa hông ra sau, tay tìm đùi, chạm ghế lún nhẹ rồi ngả lại. at như sit_to_stand (điểm dưới hông KHI ĐÃ NGỒI)."""
    sy = -0.330
    go, base = _rise(seat, sole, sy), {**bases(sole)["STAND"], "look": look, **(mood(face) if face else {})}
    step = feet([], {"R": (-0.105, sy, 6), "L": (0.110, sy - 0.01, -7)}, sole)

    def state(f):
        u = 1 - min(1.0, max(0.0, (f - f0) / dur)) ** 1.05
        t = (f - f0 - dur * 0.66) / FPS
        s = _flat1(go(u))
        s["pel"] = Vector(s["pel"]) + Vector((0, 0, -0.012 * settle(t, 2.6, 0.13)))
        s |= {**step(f), "splayR": 8.0, "splayL": 8.0, "headr": (0, 0, 0)}
        if u > 0.4:
            reach_z(s, sole)
        c, off = trunk(s)[2], 1 - st5((f - f0 - 0.15 * dur) / (0.42 * dur))
        for q, x in (("R", -1), ("L", 1)):
            fk = arm_fk(c, q, flex=2 - 14 * hill((f - f0) / (0.6 * dur), 0.4, 2))
            s |= {f"ha{q}": fk[f"ha{q}"], f"had{q}": Vector((-x * 0.18, -1, -0.30)).lerp(fk[f"had{q}"], off), f"hap{q}": Vector((-x * 0.05, 0.1, -1)).lerp(fk[f"hap{q}"], off), f"on{q}": 1 - off, f"at{q}": (x, 0, 0.70, 0.098, x * 0.014), f"curl{q}": 0.3, f"elb{q}": lerp(38.0, 15.0, off)}
        return s

    def look_(f):                                                                  # liếc xuống phía ghế trước khi hạ người
        return 1.0, Vector(look).lerp(Vector((1.1, -0.9, 0.35)), hill((f - f0 + 10) / 26, 0.4, 2))
    m = _act(base, state, at, yaw, size, touch=f0 + 0.66 * dur, done=f0 + dur)
    m["drive"] = {**m["drive"], "look": look_}
    return m.plus(idle("seated", 2, arms=False, look=False, w=lambda f: st((f - f0 - dur) / 16)))


# ---------------------------------------------------------------- rơi tự do
def freefall(kind="belly", *, f0=0, f1=30, at=(0, 0, 0), yaw=0.0, size=1.0, sole=SHOE, seed=2, calm=1.0, face=None):
    """Nhảy dù rơi tự do, lơ lửng quanh `at` (hông). kind = "belly" (sấp) | "headdown" (cắm đầu) | "to_headdown" | "to_belly" (đổi tư thế giữa f0 và f1).
    Gió đập làm tay chân run nhẹ, người chòng chành như thật. Thân tự đặt theo hướng rơi; đạo diễn cho nền, mây trôi lên."""
    a, b, dive = _belly(sole), _dive(sole), {"belly": lambda _f: 0.0, "headdown": lambda _f: 1.0, "to_headdown": lambda f: st5((f - f0) / (f1 - f0)), "to_belly": lambda f: 1 - st5((f - f0) / (f1 - f0))}[kind]
    keep = [k for k in a if k[:2] != "at" and k not in act.FACE]
    pivot = Vector((0, -0.05, 1.0))

    def state(f):
        u, t = dive(f), f / FPS
        n = lambda k, hz=1.0: wob(t * hz, seed + k)  # noqa: E731
        buf = 0.0016 * (math.sin(t * 71 + 1) + math.sin(t * 97)) * calm
        s, late = {}, dive(f - 5)
        for k in keep:
            p, q, w = act.flat(a[k]), act.flat(b[k]), late if k[:2] in ("ha", "po", "cu", "ft") else u
            s[k] = [i + (j - i) * w for i, j in zip(p, q, strict=True)]
        s["sp"][2] += 3.5 * n(1) * calm
        s["ch"][2] += 3.0 * n(2) * calm
        s["pelr"][1] += 4 * n(3) * calm
        c = trunk(s)[2]
        for q, x in (("R", -1), ("L", 1)):                                         # tay giữ thăng bằng: bên này hạ thì bên kia nâng
            k = lambda i, j: lerp(i, j, late)  # noqa: E731
            s |= arm_fk(c, q, flex=k(-14, -20) + 5 * n(4 + x, 1.3) * calm, abd=k(88, 20) + 7 * x * n(5) * calm + 90 * buf, elbow=k(84, 13) + 6 * n(6 + x, 1.6) * calm, inward=k(178, 16) if late < 0.5 else 16 + (178 - 16) * (1 - late), pro=k(-70, 60), wrist=-6 + 130 * buf)
            s[f"ft{q}"] = [s[f"ft{q}"][0] + 0.02 * n(7 + x) * calm, s[f"ft{q}"][1] + 0.045 * n(9 + x, 1.2) * calm + 2 * buf, s[f"ft{q}"][2] + 0.02 * n(8 + x) * calm + buf]
        return tether(s)

    def root(f):
        u, t = dive(f), f / FPS
        m = rot(lerp(84, 176, u) + 3.5 * wob(t, seed) * calm, 5 * wob(t * 0.5, seed + 1) * calm, 5.5 * wob(t * 0.8, seed + 2) * calm)
        d = Vector((0.05 * wob(t * 0.7, seed + 3), 0.04 * wob(t * 0.6, seed + 4), 0.06 * wob(t * 0.9, seed + 5))) * calm
        return Matrix.Translation(d) @ m.to_4x4() @ Matrix.Translation(-pivot)
    base = {**bases(sole)["STAND"], **a, **(mood(face) if face else {})}
    return _act(base, state, at, yaw, size, names=keep, root=root, dive=dive)


# ---------------------------------------------------------------- lái xe, đá chân, đẩy xe, giằng dây
def jolt(f0, k=1.0):
    """Lớp cộng: cú giật (thang máy khựng, xe xóc, bị va): gối nhún, thân gập, đầu gật trễ. m.plus(jolt(f))."""
    def fn(f):
        t = (f - f0) / FPS
        a, b, c = (settle(t - d, 2.9, 0.17) * k for d in (0.0, 0.035, 0.09))
        return {"+pel": (0.006 * b, 0.010 * a, -0.050 * a if a > 0 else -0.008 * a), "+pelr": (3.0 * a, 0, 1.5 * b), "+sp": (5.0 * b, 0, 0), "+ch": (6.0 * b, 0, -1.5 * c), "+headr": (11.0 * c, 0, 2.0 * c)}
    fn = lru_cache(None)(fn)
    return {n: (lambda f, n=n: (1.0, fn(f)[n])) for n in ("+pel", "+pelr", "+sp", "+ch", "+headr")}


def driver(taps=(), *, steer=None, at=(0, 0, 0), yaw=0.0, size=1.0, sole=SHOE, floor=-0.25, look=(0, -30, 0.55), face=None, seed=3):
    """Người lái xe: at = xe.seat (mặt nệm ghế lái của props.car), rồi .ride(hàm Matrix của xe). Hai tay trên vô lăng, gót phải tì sàn, mũi chân ở bàn ga.
    taps = [(khung nhấc chân ga, giữ bao nhiêu khung, mạnh 0..1)]: chân chuyển sang bàn phanh, đạp, xe ghì làm thân chúi rồi ngả lại. steer = hàm(khung) → độ vô lăng (+ = trái).
    m.brake(f) 0..1 (đèn phanh, đầu xe chúi), m.gas(f), m.wheel(f) độ, m.pedals = {"gas", "brake"} vị trí mặt bàn đạp (toạ độ như at)."""
    turn = lru_cache(None)(lambda f: (steer(f) if steer else 0.0) + 1.6 * wob(f / FPS * 0.9, seed))

    def over(f):
        return max([0.0, *(st5((f - a) / 5) - st5((f - a - 5 - h) / 9) for a, h, _k in taps)])

    def press(f):
        return max([0.0, *(k * (st((f - a - 4) / 4) - st((f - a - 5 - h) / 6)) for a, h, k in taps)])

    def state(f):
        nod = 0.65 * press(f - 4) + 0.75 * (press(f - 5) - press(f - 14))
        b, o = press(f), over(f)
        s = {"pel": Vector((0, -0.014 * nod, 0.088)), "pelr": (-13 + 2 * nod, 0, 0), "sp": (5 + 4 * nod, 0, 0), "ch": (10 + 5 * nod, 0, 0), "headr": (7 * nod, 0, 0), "splayR": 5.0, "splayL": 9.0, "toeR": 0.0, "toeL": 0.0}
        x = lerp(-0.155, -0.050, o)
        p = lerp(-46 + 9 * (1 - o), -50 + 17 * b, o) - 7 * hill(o, 0.5, 2)
        s |= plant("R", x, -0.715, -4 + 6 * o, p, sole, floor + 0.022 * hill(o, 0.5, 2)) | plant("L", 0.135, -0.665, 6, -36, sole, floor)
        s |= {"mtpR": 0.0, "mtpL": 0.0}
        c = trunk(s)[2]
        for q, x, a0 in (("R", -1, 157), ("L", 1, 23)):
            a = math.radians(a0 - max(-75.0, min(75.0, turn(f))))
            out_ = Vector((math.cos(a), -0.27 * math.sin(a), 0.92 * math.sin(a)))
            rim = Vector((0, -0.44, 0.29)) + 0.185 * out_
            had = Vector((0.10 * -x, -0.95, 0.30))
            hap = (-out_ - had * (-out_).dot(had) / had.length_squared).normalized()
            s |= {f"ha{q}": grip(rim, had, hap, q, 0.080, 0.026), f"had{q}": had, f"hap{q}": hap, f"pol{q}": fold(c, q, None, (0, 0.1, -1), 0.55), f"curl{q}": 0.92 + 0.06 * wob(f / FPS, seed + x), f"on{q}": 0.0, f"elb{q}": 15.0}
        return s
    base = {**bases(sole)["STAND"], "look": look, **(mood(face) if face else {})}
    names = [k for k in state(0.0)]
    m = _act(base, state, at, yaw, size, names, brake=press, wheel=turn, gas=lambda f: 1 - over(f))
    m.pedals = {"gas": m.put @ Vector((-0.185, -0.855, floor + 0.13)), "brake": m.put @ Vector((-0.080, -0.835, floor + 0.15))}
    return m.plus(idle("seated", seed, arms=False, shift=False))


def push(speed=0.7, load=0.6, *, handles=None, slip=0.0, **kw):
    """Đẩy xe cút kít, xe hàng: đi và dồn cả thân tới trước theo load 0..1, tay thẳng giữ hai càng. slip = mét giày trượt lùi mỗi bước (sỏi, bùn). kw như walk (frm, to, start, yaw…).
    handles = {"R": (x, y, z), "L": …} trong hệ của người (mặc định càng cút kít dọc trục y ở z 0,87 − 0,07·load, x ±0,25). Vật đi cùng người: S.move(xe, lambda f: m["root"](f) @ …)."""
    m = walk(speed, arms="hold", effort=load, **kw)
    at = handles or {"R": (-0.25, -0.22, 0.87 - 0.07 * load), "L": (0.25, -0.22, 0.87 - 0.07 * load)}
    g = m.gait
    lean = lru_cache(None)(lambda f: (0.35 + 0.65 * g.env(f / FPS)) * load)
    lay = {"+pelr": lambda f: (lean(f), (17, 0, 0)), "+sp": lambda f: (lean(f), (7, 0, 0)), "+ch": lambda f: (lean(f), (3, 0, 0)), "+pel": lambda f: (lean(f), (0, -0.085, -0.075)), "+headr": lambda f: (lean(f), (-6, 0, 3 * wob(f / FPS, 4)))}
    if slip:
        hits = {q: [f for f, s in m.steps(-60, 6000) if s == q] for q in "RL"}

        def skid(q):
            def fn(f):
                last = [h for h in hits[q] if h <= f]
                if not last:
                    return 1.0, (0, 0, 0)
                u = (f - last[-1]) / (2 * g.T * FPS)
                return 1.0, (0, slip * (st5((u - 0.16) / 0.26) - st5((u - 0.62) / 0.3)), 0)
            return fn
        lay |= {"+ftR": skid("R"), "+ftL": skid("L")}
    m = m.plus(lay)
    body = m.pose
    hold = {}
    for q, x in (("R", -1), ("L", 1)):
        hold |= hand_on(lambda f, q=q: Vector(at[q]) + Vector((0, 0, 0.006 * wob(f / FPS * 2, 3))), q, had=(-x * 0.05, -0.28, -0.96), hap=(-x * 1.0, 0.0, 0.05), curl=1.0, down=(0, 1, -0.2), out=0.5, body=body)
    out = m.but(**hold)
    return out


# ---------------------------------------------------------------- lơ lửng, thở dốc, giãn cơ, người ở hậu cảnh
def elevator(f0, *, rise=0.07, rail=None, at=(0, 0, 0), yaw=0.0, size=1.0, sole=SHOE, look=(0, -3, 1.45), face="fear", seed=5):
    """Đang đứng trong thang máy thì khung f0 cáp đứt: người mất trọng lượng, gối bật duỗi, gót rời sàn, trôi lên `rise` mét rồi chòng chành, tay dang tìm thăng bằng.
    rail = hàm(khung) → điểm thế giới của tay vịn, tay phải bám. m.loose(f) 0..1 để cà vạt, thẻ, cà phê bay lên. Muốn nhảy trong thang rơi: jump(f, v0=0.4, g=0.5)."""
    a, b = bases(sole)["STAND"], bases(sole)["ELEVATOR_FLOAT"]
    keep = [k for k in a if k in b and k[:2] != "at" and k not in act.FACE and k != "look"]
    loose = lambda f: 1 - math.exp(-max(0.0, f - f0) / 9)  # noqa: E731
    pivot = Vector((0, -0.05, 0.95))

    def state(f):
        t, u, s = (f - f0) / FPS, st5((f - f0 - 1) / 26), {}
        arm = st5((f - f0 - 4) / 24)
        for k in keep:
            v = arm if k[:2] in ("ha", "po", "cu") else u
            p, q = act.flat(a[k]), act.flat(b[k])
            s[k] = [i + (j - i) * v for i, j in zip(p, q, strict=True)]
        c = trunk(s)[2]
        for q, x in (("R", -1), ("L", 1)):
            n = 1.0 * arm
            s |= arm_fk(c, q, flex=lerp(2, 38 if x < 0 else 28, arm) + 9 * n * wob(t * 0.8, seed + x), abd=lerp(9, 38, arm) + 8 * n * wob(t * 0.7, seed + 3 * x), elbow=lerp(15, 44, arm) + 7 * n * wob(t, seed + 5 * x), inward=16, pro=lerp(22, 60, arm))
            s[f"ft{q}"] = Vector(s[f"ft{q}"]) + Vector((0.02 * wob(t, x), 0.035 * wob(t * 0.9, seed + 7 * x), 0.012 * wob(t * 0.8, 2 * x))) * u
        return tether(s)

    def root(f):
        t, u = (f - f0) / FPS, loose(f)
        if u <= 0:
            return Matrix()
        m = rot(5 * u * math.sin(t * 0.9), 6 * u * math.sin(t * 0.6), 5 * u * math.sin(t * 0.75 + 0.4) * min(1, t))
        return Matrix.Translation(pivot + Vector((0.02 * math.sin(t), 0, rise * u + 0.012 * math.sin(t * 1.3) * u))) @ m.to_4x4() @ Matrix.Translation(-pivot)
    base = {**a, "look": look, **mood("curious", 0.3)}
    m = _act(base, state, at, yaw, size, names=keep, root=root, loose=loose)
    m["drive"] = {**m["drive"], **{k: (lambda f, k=k: (st((f - f0) / 7), mood(face)[k])) for k in act.FACE}}
    m = m.plus(idle("waiting", seed, w=lambda f: 1 - st((f - f0) / 5)))
    return m.but("R", **hand_on(rail, "R", root=m["root"], had=(-0.6, -0.75, -0.2), hap=(-0.2, 0.0, -0.98), curl=1.0, body=m.pose)) if rail else m


def pant(f0, dur=90, *, bend=24, back=26, at=(0, 0, 0), yaw=0.0, size=1.0, sole=SHOE, look=(0, -1.5, 0.35), face="tired", rest=True):
    """Hết hơi: cúi xuống chống hai tay lên gối từ khung f0, vai phập phồng, `dur` khung sau thì chống gối đứng dậy (rest=False = cúi mãi). Nối sau khi chạy: chain(chạy, (chạy.arrive, pant(chạy.arrive, **chạy.end), 10))."""
    end = f0 + bend + dur

    def low(f):
        return st5((f - f0) / bend) * (1 - (st5((f - end) / back) if rest else 0.0))
    step = feet([(f0 + 1, f0 + 9, "L", 0.150, -0.03, -14, 0.03, 4)], {"R": FEET0["R"][:3], "L": FEET0["L"][:3]}, sole)

    def state(f):
        u, late = low(f), low(f - 3)
        s = {"pel": Vector((0.012 * u, lerp(-0.02, 0.150, u), lerp(STAND_Z, 0.765, u) + sole)), "pelr": (42 * u, 0, 0), "sp": (18 * u, 0, 0), "ch": (12 * u, 0, 0), "headr": (-8 * u + 10 * hill(u, 0.5, 2), 0, 0), "splayR": 6.0, "splayL": 8.0, "toeR": 0.0, "toeL": 0.0, **step(f)}
        reach_z(s, sole)
        p, _w, c = trunk(s)
        for q, x in (("R", -1), ("L", 1)):                                         # bàn tay úp ngay trên đầu gối, khuỷu gần thẳng chống người
            hip, ank = p @ J[f"hip{q}"], Vector(s[f"ft{q}"])
            v = ank - hip
            d = min(v.length, 0.995 * LEG)
            up = (L1 * L1 + d * d - L2 * L2) / (2 * d)
            fwd = Vector((0, -1, 0)) - v * (Vector((0, -1, 0)).dot(v) / v.length_squared)
            kn = hip + v.normalized() * up + fwd.normalized() * math.sqrt(max(0.0, L1 * L1 - up * up))
            th = (kn - hip).normalized()
            n = Vector((0, -1, 0)) - th * Vector((0, -1, 0)).dot(th)
            n.normalize()
            pt = kn - th * 0.075 + n * 0.072
            fk = arm_fk(c, q, flex=2 + 20 * hill(u, 0.4, 2))
            had, hap = (th * 0.72 + Vector((-x * 0.30, 0, 0))).normalized(), -n
            hd, hp = wrist_turn(fk[f"had{q}"], fk[f"hap{q}"], had, (hap - had * hap.dot(had)).normalized(), late)
            s |= {**fk, f"ha{q}": Vector(fk[f"ha{q}"]).lerp(grip(pt, had, hap, q, 0.075, 0.018), late), f"had{q}": hd, f"hap{q}": hp, f"curl{q}": lerp(0.35, 0.42, late), f"pol{q}": Vector(fk[f"pol{q}"]).normalized().lerp(fold(c, q, None, (0, 0.8, -0.2), 1.0).normalized(), late)}
        return s
    m = _act({**bases(sole)["STAND"], "look": look, **mood(face)}, state, at, yaw, size, down=f0 + bend, done=end + back, end={"at": at, "yaw": yaw})
    if rest:
        m["drive"] = {**m["drive"], "look": lambda f: (1.0, Vector(look).lerp(Vector((0, -4, 1.4)), st5((f - end + 4) / back)))}
    return m.plus(idle("tired", 6, arms=False, shift=False, look=False, k=1.15))


def calf_stretch(f0=0, *, side="R", wall=0.62, at=(0, 0, 0), yaw=0.0, size=1.0, sole=SHOE, look=(0, -1, 0.9), face="strain"):
    """Giãn bắp chân: hai tay chống tường cách `wall` m phía trước (−y), chân `side` duỗi ra sau, gót ép sàn, người dồn tới từng nhịp. Tường: mặt phẳng y = −wall trong hệ của người."""
    k = -1 if side == "R" else 1
    o = "L" if side == "R" else "R"

    def state(f):
        t = max(0.0, (f - f0) / FPS)
        u = st5(t / 1.0) * (0.86 + 0.14 * math.sin(t * 1.9 - 1.2))
        s = {"pel": Vector((0.03 * -k, lerp(0.05, -0.085, u), 0.80 + sole)), "pelr": (13, 0, 0), "sp": (3, 0, 0), "ch": (0, 0, 0), "headr": (4 * u, 0, 0), "splayR": 5.0, "splayL": 5.0, "toeR": 0.0, "toeL": 0.0,
             **plant(side, k * 0.10, 0.40, -k * 1.0, 0.0, sole), **plant(o, -k * 0.10, -0.30, k * 5, 0.0, sole)}
        reach_z(s, sole)
        c = trunk(s)[2]
        for q, x in (("R", -1), ("L", 1)):
            had, hap = Vector((-x * 0.10, -0.12, 0.99)), Vector((0, -0.99, -0.12))
            s |= {f"ha{q}": Vector((x * 0.19, -wall + 0.040, 1.18 + sole)), f"had{q}": had, f"hap{q}": hap, f"pol{q}": fold(c, q, None, (0, 0.2, -1), 0.8), f"curl{q}": 0.10, f"on{q}": 0.0, f"elb{q}": 15.0}
        return s
    m = _act({**bases(sole)["STAND"], "look": look, **mood(face, 0.55)}, state, at, yaw, size)
    return m.plus(idle("tired", 3, arms=False, shift=False, look=False, k=0.4))


EXTRAS = ("walk", "stroll", "jog", "stand", "wait", "cold", "phone", "walk_phone", "watch", "cheer", "clap", "sit", "squat", "treadmill")


def extras_cycle(kind="walk", phase=0.0, **kw):
    """Người ở hậu cảnh, mỗi người một `phase` 0..1 nên không ai trùng nhịp ai: walk stroll jog (kw: frm, to, start hoặc yaw) · stand wait cold phone watch · cheer clap (khán đài) · sit (seat=) · squat · treadmill · walk_phone.
    S.person("x1", look=…, extra=True, **moves.extras_cycle("wait", 0.3, at=(2, 4), yaw=40))."""
    n = int(phase * 97) + 1
    v = 0.9 + 0.2 * _hash(n, 1)
    if kind in ("walk", "stroll", "walk_phone"):
        m = walk((0.95 if kind == "stroll" else 1.3) * v, phase=phase, seed=n, **kw)
        return carry(m, "phone", "RL"[n % 2]) if kind == "walk_phone" else m
    if kind == "jog":
        return run(2.7 * v, phase=phase, seed=n, **kw)
    if kind == "treadmill":
        return treadmill(2.6 * v, phase=phase, seed=n, **kw)
    if kind == "squat":
        return lift("air", -int(phase * 90), 60, effort=0.4, **kw)
    if kind == "sit":
        seat = kw.pop("seat", 0.44)
        return stand("seated", seed=n, pose=seat_pose(seat), **kw)
    if kind in ("stand", "watch", "wait") and set(kw) <= {"at", "yaw", "size"}:       # người thật đứng chờ: dồn chân, xoay vai, không ai giống ai
        from moves_real import real  # noqa: PLC0415
        name, *cut = (("idle", 20, 330), ("idle2", 20, 420), ("arms_folded", 20, 440), ("hands_on_hips", 20, 330))[n % 4]
        return real(name, -int(phase * 230) - 5, cut=tuple(cut), loop=True, mirror=n % 8 > 3, speed=0.9 + 0.2 * _hash(n, 2), **kw)
    m = stand({"cold": "cold", "watch": "curious", "stand": "relaxed"}.get(kind, "waiting"), seed=n, **({"pose": "STAND_RELAXED"} if n % 3 else {}), **kw)
    if kind == "phone":
        return carry(m, "phone", "RL"[n % 2])
    if kind == "cold":
        return gesture(m, "hug" if n % 2 else "rub", -400, 100000)
    if kind in ("cheer", "clap"):
        return gesture(m, kind, -400 - n, 100000)
    return m
