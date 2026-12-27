"""Phim kẹt xe ma: vòng thử 22 xe (C03, C04, C10, C15)."""
import math
from functools import lru_cache

import bpy
import moves
import numpy as np
import places
import props as Q
from mathutils import Matrix, Vector
from traffic_kit import Cars, FPS, belt, cockpit, crew, ease, fill, gut, own_red, real_car, st, under


# ================================================================ vòng thử 22 xe: C03, C04, C10, C15
RAD, NCAR = 36.6, 22
RING, RGAP, RTAU, RV = math.tau * RAD, 6.2, 1.13, 7.0                              # chu vi 230 m; trong vệt kẹt hai xe cách nhau 6,2 m; vệt lùi 5,5 m/s = 12 dặm/giờ


@lru_cache(None)
def lap():
    """Một chu kỳ của xe trên vòng có đúng một vệt kẹt: chạy, phanh, đứng, chạy tiếp. Chu kỳ NCAR·RTAU giây, quãng RING − NCAR·RGAP mét."""
    T, D = NCAR * RTAU, RING - NCAR * RGAP
    ts = np.linspace(0, T, 1601)

    def speed(hold):
        t1 = RV / 2.9 + hold
        v = np.where(ts < t1, np.maximum(0, RV - 2.9 * ts), np.minimum(RV, 1.7 * (ts - t1)))
        w = np.hanning(61)
        return np.convolve(np.concatenate([v[-31:-1], v, v[1:31]]), w / w.sum(), "valid")
    lo, hi = 0.0, T
    for _ in range(40):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if under(speed(mid), ts) > D else (lo, mid)
    v = speed(lo)
    x = np.concatenate([[0], np.cumsum((v[1:] + v[:-1]) / 2 * np.diff(ts))])
    return ts, v, x * D / x[-1], T, D


class Ring(Cars):
    """22 xe trên vòng. jam(g) 1 = có vệt kẹt, 0 = đều tăm tắp ở tốc độ `even`. tail = chỗ đuôi vệt kẹt (mét cung, 0 = gốc toạ độ, + = theo chiều xe) lúc đồng hồ chỉ 0."""

    def __init__(self, spans, jam=lambda _g: 1.0, tail=0.0, even=None):
        self.spans, self.jam, self.tail = spans, jam, tail
        self.even = (RING - NCAR * RGAP) / (NCAR * RTAU) if even is None else even
        self.mean = float(np.mean([self.wavy(i, 0.0)[0] + i * RING / NCAR for i in range(NCAR)]))

    def wavy(self, i, t):
        ts, v, x, T, D = lap()
        n, r = divmod(t - i * RTAU, T)
        return n * D + float(np.interp(r, ts, x)) - i * RGAP, float(np.interp(r, ts, v))

    def arc(self, i, g):
        t, j = self.clock(g), self.jam(g)
        even = self.mean + self.even * t - i * RING / NCAR
        if j <= 0:
            return self.tail + even
        return self.tail + even + (self.wavy(i, t)[0] - even) * j

    def at(self, lane, i, g):
        rate = max(0.2, next((r[2] for r in reversed(self.spans) if r[0] <= g + 0.01), 1.0))
        a, b, c = (self.arc(i, g + d) for d in (-1.0, 0.0, 1.0)) if not any(g - 1.01 < r[0] <= g + 1.01 and r[0] > self.spans[0][0] for r in self.spans) else [self.arc(i, g + d * 0.2) for d in (0.0, 0.0, 1.0)]
        k = FPS / rate
        v = (c - a) * k / 2 if a != b else (c - b) * k * 5
        return ring_spot(b), v, (c - 2 * b + a) * k * k if a != b else 0.0

    def heading(self, lane, i, g):
        return ring_turn(self.arc(i, g))

    def dist(self, lane, i, g):
        return self.arc(i, g)

    def lamp(self, lane, i, g):
        _p, v, a = self.at(lane, i, g)
        return self.RED if a < -0.7 or v < 0.35 else 0.5


def ring_spot(s, out=0.0):
    """Điểm trên vòng ở cung s mét (lệch ra ngoài `out`). s < 0 chưa vào vòng thì không dùng."""
    a = s / RAD
    return Vector(((RAD + out) * math.sin(a), RAD - (RAD + out) * math.cos(a), 0))


def ring_turn(s):
    return math.degrees(s / RAD) + 90


def track(S, sun=(-55, 26)):
    t = places.test_track(S, sun=sun, cars=1, jam=False, people=False)
    for q in t.cars:
        bpy.data.objects.remove(q.root)
    return t


RTINT = ("white", "silver", "blue", "white", "gray", "red", "black", "silver", "teal", "white", "beige")


def ring_fleet(S, road, *, skip=(), near=(), special=None, people=1):
    out = {}
    for i in range(NCAR):
        if i in skip:
            continue
        tint, kind = (special or {}).get(i) or (RTINT[i % len(RTINT)], ("hatch", "sedan", "hatch", "suv", "hatch")[i % 5])
        if i in near:
            out[i] = real_car(S, road, "R", i, tint, kind, people)
            continue
        ob = Q.car_far(tint, kind, name=f"ring{i}")
        red = own_red(f"rtail{i}")
        for q in ob.material_slots:
            if q.material and "|tail_" in q.material.name:
                q.material = red
        S.value(Q.glow(red), "default_value", lambda g, i=i: road.lamp("R", i, g))
        S.move(ob, lambda g, i=i: road.body("R", i, g))
        out[i] = ob
    return out


def scientist(S, name, at, yaw, look, base, keys=(), extra=False):
    """Người làm thí nghiệm: áo ghi lê phản quang, mũ rộng vành che nắng."""
    S.person(name, look=look, keys=list(keys), extra=extra, **base)
    if S.ghost:
        return
    straw = Q.grain("straw", (0.36, 0.27, 0.14), (0.60, 0.48, 0.28), scale=120, axis=(9, 9, 1), bump=0.5, dist=0.0008, rough=0.9)
    k = Q.Kit().lathe([(0.178, -0.022), (0.150, -0.006), (0.098, 0.004), (0.094, 0.030), (0.086, 0.072), (0.060, 0.092), (0, 0.096)], straw, n=48)
    k.lathe([(0.0985, 0.004), (0.0965, 0.028)], Q.col("hat_band", (0.05, 0.07, 0.12), rough=0.7), n=48)
    hat = k.ob(f"{name}_hat")
    sit = Matrix.Translation((0, -0.072, 1.580)) @ Matrix.Rotation(-0.10, 4, "X") @ Matrix.Diagonal((1, 1.16, 1.0, 1))
    S.move(hat, lambda g: S.bone(name, "head", g) @ sit, scale=True)


def clipboard(S, name, held):
    k = Q.Kit().box((0.225, 0.004, 0.315), (0, 0, 0), Q.col("clip_board", (0.16, 0.075, 0.030), rough=0.6), 0.002).box((0.205, 0.0012, 0.285), (0, -0.0028, -0.008), Q.col("clip_paper", (0.80, 0.79, 0.75), rough=0.9))
    k.box((0.090, 0.012, 0.022), (0, -0.006, 0.148), Q.col("clip_metal", (0.55, 0.55, 0.56), rough=0.25, metal=1.0), 0.003)
    for i in range(9):
        k.box((0.150 - 0.02 * (i % 3), 0.0004, 0.0022), (-0.01 * (i % 3), -0.0036, 0.105 - 0.026 * i), Q.col("clip_ink", (0.10, 0.12, 0.20), rough=0.9))
    ob = k.ob(f"{name}_clipboard")
    S.move(ob, held)
    return ob


CREW = {"build": "man", "skin": "#b98260", "hair": "#1d1512", "top": "polo:#d7d2c4", "bottom": "trousers:#4a4a42", "shoes": "sneakers:#cfc9bc"}
CREW2 = {"build": "woman", "skin": "#d8a583", "hair": "#2a1a12", "hairdo": "ponytail", "top": "longsleeve:#5c7f8f", "bottom": "jeans", "shoes": "sneakers"}


def c03(S):
    """22 xe nối đuôi cuộn vào vòng, rồi máy hạ xuống sát hông xe."""
    f0, on = S.f("C03", 0), S.f("C03", "empty")
    road = Ring([(f0, 0.0, 1.0)], jam=lambda _g: 0.0, even=8.3)
    front = lambda g: 221.0 - 128.0 * (1 - st((g - f0 + 34) / (S.f("C03", "on") - f0 + 34)))  # noqa: E731 — tua nhanh khi nhìn từ trên
    j = 3
    side = lambda g, a, b, z: ring_spot(road.arc(j, g)) + Matrix.Rotation(math.radians(ring_turn(road.arc(j, g))), 3, "Z") @ Vector((a, b, z))
    S.track("eye3", lambda g: side(g, 2.5, 1.9, 0.62))
    S.track("aim3", lambda g: side(g, 0.15, -3.4, 0.62))
    S.track("mast", lambda _g: Vector((0, RAD, 0)))
    for n, at, yaw, lk, kind in (("crew1", (-2.2, RAD - 2.5, 0), 15, CREW, "curious"), ("crew2", (1.7, RAD - 1.4, 0), -35, CREW2, "waiting")):
        scientist(S, n, at, yaw, lk, moves.stand(kind, seed=len(n) + int(yaw), at=at, yaw=yaw), extra=True)
    if S.ghost:
        return
    track(S)
    if S.film[0] < on - 3:

        def spot(i, g):
            s = front(g) - i * RING / NCAR
            return (ring_spot(s), ring_turn(s)) if s > 0 else (Vector((s, 0, 0)), 90.0)
        for i in range(NCAR):
            ob = Q.car_far(RTINT[i % len(RTINT)], ("hatch", "sedan", "hatch", "suv", "hatch")[i % 5], name=f"in{i}")
            S.move(ob, lambda g, i=i: Matrix.Translation(spot(i, g)[0]) @ Matrix.Rotation(math.radians(spot(i, g)[1]), 4, "Z"))
            for q in [on]:
                S.value(ob, "hide_render", lambda g, q=q: g >= q)
    if S.film[-1] >= on:
        for ob in ring_fleet(S, road, near=(j - 1, j, j + 1)).values():
            for q in [ob] if hasattr(ob, "name") else [ob.root, *ob.root.children_recursive]:
                S.value(q, "hide_render", lambda g: g < on)
    places.haze(S)


def c04(S):
    f0, cut, seen = S.f("C04", 0), S.f("C04", "but"), S.f("C04", "appeared")
    road = Ring([(f0, 0.0, 1.0), (cut, 0.0, 1.3)], jam=lambda g: 0.0 if g < cut else 1.0, even=8.3, tail=-28.0)
    j = 5
    mat = lambda g: road.body("R", j, g)
    S.track("cab", lambda g: mat(g) @ Vector((0, 0, 0)))
    ahead = lambda dx, dy, z: (lambda g: mat(g) @ Vector((dx, dy, z)))
    S.track("eye4", ahead(-0.08, 0.36, 1.47))
    S.track("aim4", ahead(0.27, -1.0, 1.10))
    m = crew(S, "maya", {"build": "woman", "skin": "#8a5a3c", "hair": "#17100c", "hairdo": "curly", "top": "tee:#e0b84c", "bottom": "jeans", "shoes": "sneakers"}, mat, steer=lambda _g: 24.0, face="calm", seed=8, gaze=(2.0, -14, 0.45))
    at = Vector((-7.0, 6.3, 0))
    base = moves.stand("curious", seed=6, at=at, yaw=28, look=(0.5, -7, 0.7), face="focus")
    lower = lambda g: ease((g - S.f("C04", "jam") - 2) / 12)
    board = lambda g: Vector((0.13, -0.33, 1.14)).lerp(Vector((0.30, -0.10, 0.80)), lower(g))
    put = Matrix.Translation(at) @ Matrix.Rotation(math.radians(28), 4, "Z")
    base = base.but("L", **moves.hand_on(lambda g: put @ (board(g) + Vector((0.045, 0.01, -0.10))), "L", root=base["root"], had=lambda g: (-0.75 + 0.75 * lower(g), -0.55, 0.1 - 0.9 * lower(g)), hap=lambda g: (0.1 - 0.9 * lower(g), -0.2, 1 - 0.8 * lower(g)), curl=0.7, body=base.pose, out=0.4))
    base = moves.gesture(base, "scratch", seen - 9, 60, "R")
    scientist(S, "crew1", at, 28, CREW, base, keys=[(S.f("C04", "jam"), {"look": (0.2, -7, 0.5), **moves.mood("surprise", 0.7)}, 5), (seen, moves.mood("doubt"), 7)])
    if S.ghost:
        return
    track(S)
    if S.film[0] < cut - 3:
        car = real_car(S, road, "R", j, "white", "suv", 0)
        gut(car.body)
        cockpit(S, car, m.wheel, trim="cream", gas=m.gas, speed=lambda _g: 19.0, name="cabm")
        fill(car, 4.0, color=(1.0, 0.94, 0.86))
        ring_fleet(S, road, skip={j}, near=(j - 1, j + 1))
    else:
        ring_fleet(S, road, near=tuple(range(NCAR)))
    if S.film[0] < cut - 3 and S.film[-1] > cut + 3:
        for q in [car.root, *car.root.children_recursive]:
            q.hide_render = False
    clipboard(S, "crew1", lambda g: put @ Matrix.Translation(board(g)) @ Matrix.Rotation(-0.9 + 0.8 * lower(g), 4, "X") @ Matrix.Rotation(0.5 * lower(g), 4, "Y"))
    places.haze(S)


def c10(S):
    """Xe vàng thoát ở đầu vệt kẹt, xe mới nhập vào đuôi."""
    f0, go, cut = S.f("C10", 0), S.f("C10", "escape"), S.f("C10", "but")
    ts, v, x, _T, _D = lap()
    away = float(ts[np.argmax((v > 0.6) & (ts > 3))])                              # giây từ lúc phanh tới lúc lăn bánh lại
    y = 4                                                                          # xe vàng bắt đầu chạy ở giây y·RTAU + away
    t_go = y * RTAU + away
    tail = 8.0 + y * RGAP - float(np.interp(away, ts, x))                          # xe vàng lăn bánh ở cung 8 m, trước mặt máy quay
    road = Ring([(f0, t_go - (go - 10 - f0) / FPS * 1.6, 1.6), (cut, (tail - 9.0) / RGAP * RTAU, 1.2)], tail=tail)
    S.track("yellow", lambda g: road.at("R", y, g)[0])
    S.track("tail", lambda g: ring_spot(road.tail - RGAP / RTAU * road.clock(g)))
    if S.ghost:
        return
    track(S)
    ring_fleet(S, road, near=tuple(range(NCAR)), special={y: ("yellow", "hatch")})
    places.haze(S)


def c15(S):
    """Một người lái đều: đèn đỏ sau lưng chị tắt dần quanh vòng."""
    f0, cut, end = S.f("C15", 0), S.f("C15", "cut"), S.f("C15", "in")
    b = 7
    calm = lambda g: 1 - ease((g - cut - 4) / (end - cut - 8))
    road = Ring([(f0, 2.0, 1.0), (cut, 9.0, 2.0)], jam=lambda g: 0.10 if g < cut else calm(g), tail=30.0)
    off = lambda i: cut + 8 + (end - cut - 24) * ((i - b) % NCAR) / NCAR           # sau xe xanh, từng xe một thôi phanh
    base_lamp = Ring.lamp
    road.lamp = lambda lane, i, g: 0.5 if g < cut or g > off(i) else 5.0 * max(base_lamp(road, lane, i, g), Cars.RED if (i * 7) % 5 < 4 else 0.5)
    mat = lambda g: road.body("R", b, g)
    spot = lambda x, y, z: (lambda g: mat(g) @ Vector((x, y, z)))
    S.track("cab", spot(0, 0, 0))
    S.track("hood", spot(-0.42, -2.05, 1.42))
    S.track("face", spot(0.24, 0.0, 1.30))
    S.track("mast", lambda _g: Vector((0, RAD, 0)))
    m = crew(S, "steady", {"build": "woman", "skin": "#d8a583", "hair": "#3a2417", "hairdo": "bun", "top": "halfzip:#2f4f6f", "bottom": "slim", "shoes": "runners"}, mat, steer=lambda _g: 22.0, face="calm", seed=12, gaze=(3.0, -20, 0.55),
             keys=[(S.f("C15", "driver") - 4, {"smile": 0.25}, 10)])
    at = Vector((-3.0, 8.5, 0))
    clap = moves.gesture(moves.stand("curious", seed=3, at=at, yaw=8, look=(0, -8, 0.8), face="joy"), "clap", end - 4, 40)
    scientist(S, "crew1", at, 8, CREW, clap)
    scientist(S, "crew2", (-1.6, 9.3, 0), -12, CREW2, moves.stand("curious", seed=9, at=(-1.6, 9.3, 0), yaw=-12, look=(-1.5, -8, 0.9), face="joy"), extra=True)
    if S.ghost:
        return
    track(S)
    ring_fleet(S, road, skip={b}, near=tuple(range(NCAR)))
    car = real_car(S, road, "R", b, (0.012, 0.035, 0.13), "suv", 0)
    gut(car.body)
    cockpit(S, car, m.wheel, trim="grey", gas=m.gas, speed=lambda _g: 17.0, name="cabs", drop=0.11)
    fill(car, 6.0, color=(1.0, 0.94, 0.86))
    places.haze(S)
    belt(S, "steady", S.film[0] + 5, car.body)
