"""Phim "Why do phantom traffic jams happen?" (D-057): một tài xế, một cú chạm phanh, một con sóng chạy ngược.

Mọi xe trên xa lộ chạy theo MỘT mô hình (xe i lặp lại xe i − 1 trễ TAU giây, gần hơn GAP mét, và mỗi người ghì mạnh hơn một chút):
sóng phanh vì thế lùi đúng GAP / TAU = 5,4 m/s = 12 dặm/giờ ở mọi cảnh. `Road.at(làn, xe, khung phim)` cho chỗ, tốc độ, gia tốc.
Chiều xe chạy là +y (xe quay 180°), làn x = 10.4, 14, 17.6 của places.highway; người lái ngồi bên trái xe."""
import math

import bpy
import moves
import numpy as np
import places
import props as Q
import rig as R
from mathutils import Matrix, Vector
from traffic_far import c06nerve, c14, c17, three
from traffic_kit import (
    DAN,
    DANIEL,
    FAMILY,
    FPS,
    GAP,
    LANES,
    LENA,
    STOP,
    TAU,
    Y0,
    Cars,
    Road,
    beams,
    belt,
    cockpit,
    crew,
    ease,
    fill,
    fleet,
    flow,
    gut,
    highway,
    lump,
    own_red,
    real_car,
    shoe_light,
    st,
    under,
    when,
)
from traffic_ring import c03, c04, c10, c15


# ================================================================ C01: đèn phanh bừng lên, hộp bánh lao tới
def c01(S):
    f0, cut = S.f("C01", 0), S.f("C01", "no")
    road = Road(S, [(f0 - 5, 8.30, 1.0), (cut, 10.42, 1.0)])
    hit = when(road, S, 10.52, 1)
    mat = lambda g: road.body("A", DAN, g)
    S.track("dan", lambda g: road.at("A", DAN, g)[0])
    S.track("ahead", lambda g: road.at("A", 7, g)[0])
    S.track("cab", lambda g: mat(g) @ Vector((0, 0, 0)))
    slide = lambda g: 0.062 * st((g - hit - 2) / 7) - 0.006 * st((g - hit - 11) / 6)

    def catch(m):
        point = lambda g: mat(g) @ Vector((-0.315, 0.02 - 0.142 - slide(g), 0.672 + 0.105))
        hold = m.but("R", **moves.hand_on(point, "R", root=m["root"], had=(-0.92, -0.15, 0.10), hap=(0.12, 1, -0.05), curl=0.22, body=m.pose, out=0.6))
        return moves.blend(m, hold, hit + 1, hit + 10)
    m = crew(S, "dan", DANIEL, mat, taps=[(hit - 2, 200, 1.0)], tweak=catch, keys=[
        (hit + 1, {"look": (-0.45, -0.9, 0.30), **moves.mood("surprise")}, 5), (hit + 15, {"look": (-0.72, -0.10, 0.22), **moves.mood("strain", 0.55)}, 8)])
    if S.ghost:
        return
    highway(S)
    fleet(S, road, skip={("A", DAN)}, span=(-90, 170))
    car = real_car(S, road, "A", DAN, "green", "suv", 0)
    gut(car.body)
    cockpit(S, car, m.wheel, brake=m.brake, gas=m.gas, speed=lambda g: road.at("A", DAN, g)[1] * 2.237, cake=slide)
    fill(car, 18.0)
    places.haze(S)
    belt(S, "dan", S.film[-1], car.body)


# ================================================================ C02: Daniel nhoài ra cửa sổ, rồi máy bay qua hàng xe tới con đường trống
def c02(S):
    f0, cut = S.f("C02", 0), S.f("C02", "but")
    road = Road(S, [(f0, 14.0, 1.0), (cut, 14.15, 1.0)])
    mat = lambda g: road.body("A", DAN, g)
    S.track("dan", lambda g: road.at("A", DAN, g)[0])
    lean = lambda g: 0.72 + 0.28 * ease((g - f0 - 2) / 16) + 0.03 * math.sin((g - f0) / 9)

    def out(m):
        door = lambda g: mat(g) @ Vector((0.905, -0.40, 1.085))
        m = m.but("L", **moves.hand_on(door, "L", root=m["root"], had=(0.55, -0.75, -0.25), hap=(0.1, 0.15, -1), curl=0.55, body=m.pose, out=0.9))
        add = lambda x: (lambda g: (1.0, tuple(q * lean(g) for q in x)))
        return m.plus({"+pel": add((0.115, -0.02, 0.012)), "+pelr": add((6, 0, 13)), "+sp": add((4, 8, 21)), "+ch": add((-2, 8, 19)), "+headr": add((-4, 0, -30))})
    crew(S, "dan", DANIEL, mat, taps=[(f0 - 60, 400, 1.0)], tweak=out, face="curious", keys=[
        (S.f("C02", "look"), {"look": (0.9, -30, 0.9)}, 6), (S.f("C02", "crash"), {"look": (0.2, -30, 0.7), **moves.mood("doubt")}, 6)])
    bob = moves.stand("curious", seed=5, at=(12.15, Y0 - 5.4, 0), yaw=180, look=(0.3, -20, 1.4))
    bob = moves.gesture(bob, "shrug", S.f("C02", "crash") - 10, 40)
    S.person("bob", extra=True, look={"build": "man", "skin": "#8a5a3c", "hair": "#120c09", "top": "hoodie:#c9962f", "bottom": "jeans", "shoes": "sneakers"}, seed=5, **bob)
    if S.ghost:
        return
    highway(S)
    cars = fleet(S, road, skip={("A", DAN)}, span=(-95, 200))
    car = real_car(S, road, "A", DAN, "green", "suv", 0)
    gut(car.body, open_window=True)
    cockpit(S, car, lambda g: 0.0, brake=lambda g: 1.0, cake=lambda g: 0.056)
    fill(car, 14.0, at=(1.75, 0.55, 1.95), to=(0.85, -0.10, 1.30), size=0.9)
    places.haze(S)
    return cars


# ================================================================ C05–C07: cú chạm phanh, mắt người lái sau, khoảng cách co lại
def c05(S):
    f0, tap, cut = S.f("C05", 0), S.f("C05", "tap"), S.f("C05", "of")
    road = Road(S, [(f0, -(tap - f0) / FPS, 1.0), (cut, -0.30, 1.0)], ref=0.0)
    mat = lambda g: road.body("A", 0, g)
    S.track("c0", lambda g: road.at("A", 0, g)[0])
    S.track("cab", lambda g: mat(g) @ Vector((0, 0, 0)))
    m = crew(S, "tap", {"build": "man", "skin": "#b98260", "hair": "#20140e", "top": "hoodie:#5d6b62", "bottom": "jeans:#33496b", "shoes": "sneakers:#e6dfd2:#b3432f"}, mat, taps=[(tap - 8, 5, 0.40)], face="calm")
    if S.ghost:
        return
    highway(S)
    fleet(S, road, skip={("A", 0)}, span=(-75, 200), first=0)
    car = real_car(S, road, "A", 0, "silver", "suv", 0)
    gut(car.body)
    cockpit(S, car, m.wheel, trim="grey", brake=m.brake, gas=m.gas, name="cab0")
    shoe_light(car, 10.0)
    places.haze(S)


def c06foot(S):
    """Nhịp chậm: xung tới bắp chân, giày mới bắt đầu rời bàn ga."""
    f0, go = S.f("C06", "to"), S.f("C06", "react")
    road = Road(S, [(f0, 1.02, 0.42)], ref=17.0)
    mat = lambda g: road.body("A", 1, g)
    S.track("cab", lambda g: mat(g) @ Vector((0, 0, 0)))
    look = {**LENA, "xray": {"at": ["hipR", "kneeR", "ankleR"], "r": 0.10, "amount": [(S.l("C06", "to"), 0.0), (S.l("C06", "to") + 4, 0.85), (S.l("C06", 1), 0.75)], "show": ["bone", "muscle", "nerve"], "glass": 0.8,
                             "fire": {"at": ["kneeR", "ankleR"], "r": 0.075, "amount": [(S.l("C06", "react") - 6, 0.0), (S.l("C06", "react") + 3, 1.0), (S.l("C06", 1), 0.7)], "power": 1.5, "color": "#ff7a2a"}, "side": "R"}}
    m = crew(S, "lena", look, mat, taps=[(go - 1, 60, 1.0)], face="focus", seed=5)
    if S.ghost:
        return
    highway(S)
    fleet(S, road, skip={("A", 1)}, span=(-60, 170), first=0)
    car = real_car(S, road, "A", 1, "white", "suv", 0)
    gut(car.body)
    cockpit(S, car, m.wheel, trim="grey", brake=m.brake, gas=m.gas, name="cab1")
    shoe_light(car, 7.0)
    places.haze(S)


def c06eye(S):
    """Mắt người lái sau: hai đèn phanh đỏ soi trong giác mạc."""
    f0 = S.f("C06", 0)
    road = Road(S, [(f0, 0.08, 0.4)], ref=17.0)
    mat = lambda g: road.body("A", 1, g)
    S.track("cab", lambda g: mat(g) @ Vector((0, 0, 0)))
    m = crew(S, "lena", LENA, mat, face="calm", seed=5, gaze=(0, -30, 0.35), keys=[(f0 + 16, {"brow": 0.35, "shut": -0.16}, 7)])
    S.track("eye", lambda g: S.bone("lena", "head", g) @ Vector((-0.0305, -0.158, 1.518)))
    if S.ghost:
        return
    highway(S)
    fleet(S, road, skip={("A", 1)}, span=(-60, 170), first=0)
    car = real_car(S, road, "A", 1, "white", "suv", 0)
    gut(car.body)
    cockpit(S, car, m.wheel, trim="grey", brake=m.brake, gas=m.gas, name="cab1")
    red = own_red("mirror_red")
    k = Q.Kit()
    for s in (-1, 1):                                                              # đèn phanh xe trước, chỉ hiện trong phản chiếu của mắt
        k.box((0.060, 0.004, 0.020), (s * 0.085, 0, 0), red, 0.006)
    k.box((0.060, 0.004, 0.008), (0, 0, 0.045), red, 0.003)
    ob = k.ob("eye_red")
    ob.visible_camera = ob.visible_shadow = False
    S.move(ob, lambda g: S.bone("lena", "head", g) @ Matrix.Translation((-0.020, -0.62, 1.500)))
    S.value(Q.glow(red), "default_value", lambda g: 0.6 + 26.0 * st((g - f0 - 9) / 3))
    wash = R.area((0, 0, 0), (0, 1, 0), 1.0, (1.0, 0.07, 0.03), 0.5)               # đèn phanh hắt đỏ lên mặt chị
    wash.visible_camera = wash.visible_glossy = False
    S.move(wash, lambda g: S.bone("lena", "head", g) @ Matrix.Translation((-0.10, -1.05, 1.42)) @ Matrix.Rotation(math.pi / 2, 4, "X"))
    S.value(wash.data, "energy", lambda g: 0.2 + 7.0 * st((g - f0 - 9) / 3))
    fill(car, 4.0)
    places.haze(S)


def c07(S):
    f0, cut = S.f("C07", 0), S.f("C07", "so")
    road = Road(S, [(f0, 0.75, 1.0), (cut, 1.32, 0.85)], ref=30.0)
    mat = lambda g: road.body("A", 1, g)
    S.track("c1", lambda g: road.at("A", 1, g)[0])
    S.track("c0", lambda g: road.at("A", 0, g)[0])
    S.track("cab", lambda g: mat(g) @ Vector((0, 0, 0)))
    hit = when(road, S, 1.42, 1)
    m = crew(S, "lena", LENA, mat, taps=[(hit - 4, 60, 1.0)], face="focus", seed=5, keys=[(hit + 1, {**moves.mood("surprise"), "look": (0, -12, 0.45)}, 5), (hit + 20, moves.mood("strain", 0.7), 8)])
    if S.ghost:
        return
    highway(S)
    fleet(S, road, skip={("A", 1)}, span=(-80, 180), first=0)
    car = real_car(S, road, "A", 1, "white", "suv", 0)
    gut(car.body)

    def tip(g):                                                                    # mặt cà phê theo gia tốc, trễ và vọt lố một nhịp
        a = [road.at("A", 1, g - q)[2] for q in (2, 5, 9)]
        return math.degrees(math.atan((1.25 * a[0] - 0.15 * a[1] - 0.1 * a[2]) / 9.81))
    cockpit(S, car, m.wheel, trim="grey", brake=m.brake, gas=m.gas, speed=lambda g: road.at("A", 1, g)[1] * 2.237, coffee=tip, name="cab1")
    fill(car, 5.0)
    places.haze(S)
    belt(S, "lena", S.film[len(S.film) // 2], car.body)


# ================================================================ C08: mỗi người ghì mạnh hơn, tới khi Daniel đứng hẳn
def c08(S):
    a, b, c, stop = S.f("C08", 0), S.f("C08", "harder"), S.f("C08", "until"), S.f("C08", "stops")
    road = Road(S, [(a, 3.72, 1.0), (b, 7.55, 1.0), (c, DAN * TAU + 2.62 - (stop - c) / FPS, 1.0)], ref=STOP)
    mat = lambda g: road.body("A", DAN, g)
    for n, i in (("c3", 3), ("c6", 6), ("dan", DAN)):
        S.track(n, lambda g, i=i: road.at("A", i, g)[0])
    m = crew(S, "dan", DANIEL, mat, taps=[(c - 40, 200, 1.0)], face="strain", keys=[(stop + 3, {**moves.mood("tired"), "headr": (6, 0, 0)}, 8), (stop + 14, {**moves.mood("tired", 1.0), "jaw": 0.22, "headr": (9, 0, 0)}, 7)])
    if S.ghost:
        return
    highway(S)
    fleet(S, road, skip={("A", DAN)}, span=(-150, 150), near=130)
    car = real_car(S, road, "A", DAN, "green", "suv", 0)
    gut(car.body, open_window=True)
    cockpit(S, car, m.wheel, brake=m.brake, gas=m.gas, cake=lambda g: 0.056)
    fill(car, 4.0)
    places.haze(S)
    belt(S, "dan", S.film[-1], car.body)


# ================================================================ C09: chẳng ai làm gì sai


def c09(S):
    f0, cut, wrong = S.f("C09", 0), S.f("C09", "anything"), S.f("C09", "wrong")
    road = Road(S, [(f0, 17.6, 0.6)])
    near, mine = (lambda g: road.body("A", 9, g)), (lambda g: road.body("A", DAN, g))
    S.track("fam", lambda g: road.at("A", 9, g)[0])
    S.track("cab", lambda g: mine(g) @ Vector((0, 0, 0)))
    bite = moves.driver((), at=Vector((-0.36, -0.05, 0.67)), look=(0.5, -1.4, 0.55), face="joy", seed=9)
    bite = moves.gesture(bite.but("arms"), "eat", f0 + 4, 40).ride(near)
    S.person("gran", look=FAMILY["gran"], seed=9, **bite)
    crew(S, "grandpa", FAMILY["grandpa"], near, face="calm", seed=11, keys=[(f0 + 6, {"look": (-0.7, -0.5, 0.65), **moves.mood("joy", 0.8)}, 9)])
    glass = Matrix.Translation((0.615, 0.93, 0.405)) @ Matrix.Rotation(math.radians(72), 4, "Z") @ Matrix.Scale(0.68, 4)
    sit = {**moves.seat_pose(0.42), "pelr": (10, 0, 0), "look": (0.6, -4, 1.1), "haR": (-0.17, -0.24, 1.00), "hadR": (0.05, -0.12, 1), "hapR": (0, -1, -0.1), "onR": 0.0, "curlR": 0.03,
           "haL": (0.17, -0.24, 1.02), "hadL": (-0.05, -0.12, 1), "hapL": (0, -1, -0.1), "onL": 0.0, "curlL": 0.03, **moves.mood("curious")}
    S.person("kid", base=sit, look=FAMILY["kid"], root=lambda g: near(g) @ glass, seed=4)

    def phone(m):
        m = moves.carry(m, "phone", f0=cut - 14, look=False)
        S.held = m.held
        return m
    crew(S, "dan", DANIEL, mine, taps=[(f0 - 90, 500, 1.0)], tweak=phone, face="tired", keys=[
        (cut - 12, {"look": (-0.12, -0.42, 0.42)}, 7), (wrong - 4, {**moves.mood("tired", 0.8), "smile": 0.32, "tilt": 0.75}, 9), (wrong + 13, {"look": (0.0, -9, 0.75), "headr": (-3, 0, 0)}, 7)])
    if S.ghost:
        return
    highway(S)
    fleet(S, road, skip={("A", DAN), ("A", 9)}, span=(-90, 170))
    for i, name, tint, trim, body in (("A", "cabf", "beige", "cream", 9), ("A", "cab", "green", "tan", DAN)):
        car = real_car(S, road, i, body, tint, "suv", 0)
        gut(car.body, open_window=body == 9)
        cockpit(S, car, lambda g: 0.0, trim=trim, brake=lambda g: 1.0, cake=(lambda g: 0.056) if body == DAN else None, name=name)
        fill(car, 15.0)
    places.haze(S)
    ph = Q.phone(True, "ph")
    lit = photo(ph.root)
    S.move(ph.root, S.held)
    for m, k in lit:
        S.value(Q.glow(m), "default_value", lambda g, k=k: k * st((g - wrong + 4) / 4))
    toast(S, "gran")


def photo(root):
    """Ảnh trên màn hình: bé gái đội vương miện giấy (khối màu phẳng, không chữ)."""
    k, out = Q.Kit(), []

    def ink(n, c, g):
        m = Q.mat(f"photo_{n}", lambda q: R.solid(q, tuple(v * 0.1 for v in c), rough=0.3, glow=g))
        m.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (*c, 1)
        m.cycles.emission_sampling = "NONE"
        out.append((m, g))
        return m

    def disc(x, z, r, m, lay, sx=1.0, sz=1.0, a0=0.0, a1=math.tau):
        a = np.linspace(a0, a1, 40)
        k.add([(x, -0.0052 - 0.00012 * lay, z), *[(x + r * sx * math.cos(q), -0.0052 - 0.00012 * lay, z + r * sz * math.sin(q)) for q in a]], [(0, i + 1, i + 2) for i in range(39)], m, False)
    wall, skin, hair, crown, dress, dark, pink = (ink(*q) for q in (("wall", (0.95, 0.62, 0.36), 1.5), ("skin", (0.95, 0.60, 0.42), 1.6), ("hair", (0.30, 0.12, 0.045), 1.3), ("crown", (1.0, 0.72, 0.10), 2.4), ("dress", (0.90, 0.22, 0.34), 1.5), ("ink", (0.10, 0.04, 0.03), 0.8), ("ball", (0.25, 0.62, 0.85), 1.5)))
    k.box((0.0655, 0.0002, 0.142), (0, -0.0051, 0), wall)
    for x, z in ((-0.022, 0.050), (0.024, 0.040), (0.018, 0.060)):
        disc(x, z, 0.008, pink, 1, 0.85)
    disc(0, -0.071, 0.030, dress, 2, 1.0, 1.25, 0, math.pi)
    disc(0, -0.008, 0.0235, hair, 3, 1.0, 1.12)
    disc(0, -0.052, 0.018, hair, 3, 1.25, 1.6, 0, math.pi)
    disc(0, -0.012, 0.0180, skin, 4, 0.95, 1.10)
    disc(0, 0.0, 0.0195, hair, 5, 0.95, 0.72, 0.12 * math.pi, 0.88 * math.pi)
    for s in (-1, 1):
        disc(s * 0.0068, -0.012, 0.0022, dark, 6)
        disc(s * 0.0105, -0.0195, 0.0030, dress, 5, 1.2, 0.8)
    disc(0, -0.0190, 0.0062, dark, 6, 1.0, 0.75, math.pi, math.tau)
    pts = [(-0.018, 0.010), (0.018, 0.010), (0.021, 0.030), (0.0105, 0.020), (0, 0.034), (-0.0105, 0.020), (-0.021, 0.030)]
    k.add([(x, -0.0061, z) for x, z in pts], [(0, 1, 3), (1, 2, 3), (0, 3, 5), (3, 4, 5), (0, 5, 6)], crown, False)
    k.ob("photo", root)
    return out


def toast(S, who):
    """Bánh mì kẹp trong tay phải."""
    k = Q.Kit()
    bread, crust, green, red = Q.col("bread", (0.62, 0.40, 0.20), rough=0.9), Q.col("crust", (0.30, 0.14, 0.05), rough=0.8), Q.col("lettuce", (0.12, 0.30, 0.04), rough=0.5), Q.col("tomato", (0.50, 0.05, 0.02), rough=0.3, coat=0.5)
    for z, m, r in ((0.011, bread, 1.0), (-0.011, bread, 1.0), (0.003, green, 1.07), (-0.003, red, 0.96)):
        lump(k, (0, 0, z), (0.052 * r, 0.047 * r, 0.0075 if m is bread else 0.003), m, 0.5)
    k.tube([(0.052 * math.cos(a), 0.047 * math.sin(a), 0.011) for a in np.linspace(0, math.tau, 24)], 0.006, crust, n=6)
    ob = k.ob("toast")
    hold = Matrix.Translation(moves.J["haR"]) @ Matrix.Translation((0.028, -0.045, -0.045)) @ Matrix.Rotation(1.35, 4, "Y")
    S.move(ob, lambda g: S.bone(who, "handR", g) @ hold)


# ================================================================ C11: vệt đèn đỏ lăn ngược lúc chạng vạng
def c11(S):
    f0, cut = S.f("C11", 0), S.f("C11", "about")
    mid = 24                                                                       # xe đứng lại đúng chỗ Y0 ở mốc 0
    t0 = mid * TAU
    road = Road(S, [(f0, t0 - 6.0, 2.4), (cut, t0 - 1.0, 1.0)], ref=flow(mid, t0 + 6)[0])
    wave = lambda g, late=0.90: Y0 - GAP / TAU * (road.clock(g) - t0) - 26.0
    bike = moves.cycle(5.385, dist=lambda g: (wave(cut) - wave(g)), at=(0, 0, 0), face="calm", look=(1.6, -7, 1.0), seed=6)
    side = Matrix.Translation((24.5, wave(cut) + 1.5, 0.42))
    S.person("rider", look={"build": "man", "skin": "#8a5a3c", "hair": "#120c09", "top": "jacket:#c65a1e", "bottom": "slim:#23262c", "shoes": "sneakers", "hat": "bike:#e6e6e3", "backpack": True}, seed=6,
             keys=[(cut + 10, {"look": (6, -3.0, 0.9), **moves.mood("curious")}, 10), (cut + 34, {**moves.mood("doubt")}, 6), (cut + 36, {"headr": (0, 11, 0)}, 4), (cut + 41, {"headr": (0, -11, 0)}, 5), (cut + 47, {"headr": (0, 9, 0)}, 5)],
             **bike.ride(lambda g: side))
    S.track("rider", lambda g: side @ bike.bike(g).translation)
    S.track("mid", lambda g: Vector((14, Y0, 0)))
    if S.ghost:
        return
    p = highway(S, "dusk")
    fleet(S, road, span=(-130, 330), near=36 if S.film[-1] > cut else 14, first=6, last=74)
    xs, ys = np.linspace(23.1, 25.9, 8), np.linspace(20, 230, 90)
    floor = np.array([[max(p.z(x, y) for x in xs) for _x in xs] for y in ys])
    base = np.convolve(np.pad(floor[:, 0], 12, mode="edge"), np.ones(25) / 25, "valid")
    top = 0.42
    k = Q.Kit().grid([[(x, y, top) for x in xs] for y in ys], places.asphalt_mat("path_tar"))
    for x in (xs[0], xs[-1]):
        k.box((0.10, 210, 0.9), (x, 125, top - 0.44), Q.col("kerb", (0.30, 0.29, 0.27), rough=0.9))
    k.box((0.07, 210, 0.004), (24.5, 125, top + 0.003), Q.mats_get("line_white"))
    k.ob("path")
    del base
    b = Q.bicycle((0.62, 0.60, 0.55), "tour")
    S.move(b.root, lambda g: side @ bike.bike(g), scale=True)
    b.ride(S, bike.dist, bike.steer)
    lampb = Q.Kit().ball((0, -0.62, 0.86), 0.030, Q.col("bike_lamp", (1.0, 0.94, 0.80), glow=14.0), 12).ob("bike_lamp", b.root)
    lampb.visible_shadow = False
    R.area((26.5, wave(cut) - 9, 4.2), (24.4, wave(cut) - 5, 1.0), 160, (1.0, 0.72, 0.50), 2.4).visible_camera = False
    places.haze(S)


# ================================================================ C13: con sóng phanh, đường nhô lên như sợi dây
class Swell(Road):
    """Đường phồng dưới vệt đỏ: đỉnh sóng đi cùng đoạn xe đang đứng."""
    high, wide, start = 3.4, 34.0, 0.0

    def crest(self, g):
        return self.y0 - GAP / TAU * (self.clock(g) - self.t0) + 22.0

    def rise(self, y, g):
        v = max(0.0, 1 - abs(y - self.crest(g)) / self.wide)
        return self.high * st((g - self.start) / 16) * v * v * (3 - 2 * v)

    def lift(self, lane, i, g):
        y = self.at(lane, i, g)[0].y
        return self.rise(y, g), -math.degrees(math.atan((self.rise(y + 1, g) - self.rise(y - 1, g)) / 2))


def bed(S, road=None, y0=-160.0, y1=520.0, step=2.0, x0=-9.4, x1=22.6, still=False):
    """Mặt đường mười hai làn chia lưới mịn (thay "road" của places.highway) để uốn được theo `road.rise`."""
    old = bpy.data.objects.get("road")
    if old:
        bpy.data.objects.remove(old)
    ys, tar, white, yellow = np.arange(y0, y1, step), places.asphalt_mat(), Q.col("line_white", (0.62, 0.61, 0.57), rough=0.7), Q.col("line_yellow", (0.60, 0.36, 0.03), rough=0.7)
    worn = Q.grain("asphalt_worn", (0.045, 0.044, 0.043), (0.095, 0.092, 0.088), scale=70, bump=0.5, dist=0.004, rough=0.7)
    k = Q.Kit().grid([[(x, y, 0) for x in np.linspace(x0, x1, 9)] for y in ys], tar)
    strip = lambda x, w, m, z, keep=None: k.grid([[(x - w / 2, y, z), (x + w / 2, y, z)] for y in ys], (lambda c, i, _j: m if keep is None or keep(i) else None))
    for x in (-3.6, 0.0, 3.6, 10.4, 14.0, 17.6):
        for s in (-0.78, 0.78):
            strip(x + s, 0.48, worn, 0.004)
    for x, m in ((-5.45, white), (8.55, yellow), (19.45, white), (5.45, yellow)):
        strip(x, 0.15, m, 0.007)
    for x in (-1.8, 1.8, 12.2, 15.8):
        strip(x, 0.14, white, 0.007, lambda i: i % 5 < 2)
    conc = Q.grain("jersey", (0.14, 0.135, 0.13), (0.26, 0.25, 0.235), scale=5, bump=0.3, dist=0.006, rough=0.85)
    k.grid([[(7.0 + a, y, z) for a, z in ((0.32, 0), (0.32, 0.08), (0.16, 0.33), (0.09, 0.86), (-0.09, 0.86), (-0.16, 0.33), (-0.32, 0.08), (-0.32, 0))] for y in ys], conc)
    zinc = Q.col("rail_zinc", (0.42, 0.43, 0.44), rough=0.42, metal=0.9)
    for x, s in ((-8.6, 1), (21.8, -1)):
        k.grid([[(x - s * a, y, z) for a, z in ((0.0, 0.44), (0.055, 0.47), (0.055, 0.53), (0.0, 0.60), (0.055, 0.67), (0.055, 0.73), (0.0, 0.76))] for y in ys], zinc)
        for y in ys[::2]:
            k.box((0.10, 0.12, 0.74), (x + s * 0.08, y, 0.37), zinc)
    ob = k.ob("roadbed")
    if road:
        tex = bpy.data.textures.new("swell", "BLEND")
        tex.progression, tex.use_color_ramp = "SPHERICAL", True
        ramp = tex.color_ramp
        ramp.interpolation = "EASE"
        ramp.elements[0].position, ramp.elements[1].position = 0.0, 1.0
        ramp.elements[0].color, ramp.elements[1].color = (0, 0, 0, 1), (1, 1, 1, 1)
        hub = Q.empty("swell_at")
        S.move(hub, lambda g: Matrix.Translation((14, road.crest(g), 0)) @ Matrix.Diagonal((9000, road.wide, 9000, 1)), scale=True)
        mod = ob.modifiers.new("swell", "DISPLACE")
        mod.texture, mod.texture_coords, mod.texture_coords_object, mod.direction, mod.mid_level = tex, "OBJECT", hub, "Z", 0.0
        S.value(mod, "strength", lambda g: road.high * st((g - road.start) / 16))
    return ob


def c13(S):
    f0, cut, wave = S.f("C13", 0), S.f("C13", "it's"), S.f("C13", "wave")
    mid = 20
    road = Swell(S, [(f0, mid * TAU + 6.0, 0.8), (cut, mid * TAU + 0.5, 2.6)], ref=flow(mid, mid * TAU + 6)[0])
    road.t0, road.start = mid * TAU, wave - 12
    mat = lambda g: road.body("A", mid, g)
    S.track("dan", lambda g: road.at("A", mid, g)[0])
    S.track("cab", lambda g: mat(g) @ Vector((0, 0, 0)))
    crew(S, "dan", DANIEL, mat, taps=[(f0 - 60, 60 + cut - f0, 1.0)], face="tired", keys=[
        (S.f("C13", "is"), {"look": (0.6, -30, 3.2), **moves.mood("curious")}, 9), (S.f("C13", "reason") + 2, {**moves.mood("relief", 0.9), "brow": 0.45}, 8)])
    if S.ghost:
        return
    highway(S, "haze")
    bed(S, road)
    fleet(S, road, skip={("A", mid)}, span=(-130, 250), near=30, first=2, last=60)
    car = real_car(S, road, "A", mid, "green", "suv", 0)
    gut(car.body)
    cockpit(S, car, lambda g: 0.0, brake=lambda g: 1.0, cake=lambda g: 0.056, drop=0.11)
    fill(car, 18.0)
    places.haze(S)
    belt(S, "dan", S.film[0] + 5, car.body)


# ================================================================ C16: chừa khoảng trống thì cú chạm phanh tan đi
class Cruise(Cars):
    """Giờ xanh: xe trước chạm phanh một cái, Daniel chỉ nhả ga, xe sau không hề sáng đèn. Xe 7 trước, 8 Daniel, 9 sau."""
    V, y0 = 13.0, Y0

    def __init__(self, spans, tap):
        self.spans, self.tap, self.t0 = spans, tap, spans[0][1]

    def loss(self, i, t):
        """(tốc độ hụt, quãng hụt, gia tốc) của xe i."""
        cut, late, down, hold, up = {7: (3.2, 0.0, 0.7, 0.5, 1.8), 8: (1.5, 0.45, 2.0, 1.1, 2.4), 9: (0.8, 1.2, 2.6, 1.6, 3.0)}.get(i, (0, 0, 1, 1, 1))
        if not cut:
            return 0.0, 0.0, 0.0
        v = lambda q: cut * (ease((q - self.tap - late) / down) - ease((q - self.tap - late - down - hold) / up))
        ts = np.linspace(self.t0 - 1, t, 120)
        return v(t), float(under([v(q) for q in ts], ts)), (v(t - 0.05) - v(t + 0.05)) / 0.1

    def at(self, lane, i, g):
        t = self.clock(g)
        dv, dx, a = self.loss(i, t) if lane == "A" else (0.35 * math.sin(t * 0.7 + i), -0.5 * math.cos(t * 0.7 + i), 0.0)
        slot = {7: 18.7, 8: 0.0, 9: -17.5}.get(i, 18.7 + 15.0 * (7 - i) if i < 7 else -17.5 - 15.0 * (i - 9)) if lane == "A" else 14.6 * (8 - i) + {"B": 0.5, "C": -4.0}[lane] + 2.2 * math.sin(i * 2.4)
        return Vector((LANES[lane][0], self.y0 + slot + self.V * (t - self.t0) - dx, 0)), self.V - dv, a

    def lamp(self, lane, i, g):
        return self.RED if self.at(lane, i, g)[2] < -1.4 else 0.55


def c16(S):
    f0, cut, tap, fade = S.f("C16", 0), S.f("C16", "and"), S.f("C16", "that"), S.f("C16", "fade")
    road = Cruise([(f0, 0.0, 1.0), (cut, (cut - f0) / FPS, 1.0)], (tap - f0) / FPS)
    mat = lambda g: road.body("A", 8, g)
    S.track("dan", lambda g: road.at("A", 8, g)[0])
    S.track("cab", lambda g: mat(g) @ Vector((0, 0, 0)))

    def pat(m):
        lid = lambda g: mat(g) @ Vector((-0.30, 0.0, 0.672 + 0.166 + 0.030 * max(0.0, math.sin((g - fade - 6) / 3.2)) * st((g - fade - 6) / 3)))
        soft = m.but("R", **moves.hand_on(lid, "R", root=m["root"], had=(-0.80, -0.60, -0.05), hap=(0, 0, -1), curl=0.15, body=m.pose, out=0.7))
        return moves.blend(m, soft, fade - 4, fade + 8)
    m = crew(S, "dan", DANIEL, mat, face="calm", tweak=pat, keys=[(tap + 6, {"look": (0, -18, 0.45), **moves.mood("focus", 0.5)}, 8), (fade + 2, {"look": (-0.6, -0.9, 0.35), **moves.mood("joy", 0.7)}, 9)])
    if S.ghost:
        return
    highway(S, "blue")
    fleet(S, road, skip={("A", 8)}, span=(-70, 230), first=-6, last=16)
    car = real_car(S, road, "A", 8, "green", "suv", 0)
    gut(car.body)
    cockpit(S, car, m.wheel, gas=m.gas, speed=lambda g: road.at("A", 8, g)[1] * 2.237, cake=lambda g: 0.0)
    fill(car, 15.0, color=(0.86, 0.88, 1.0))
    S.exposure = 0.9
    beams(S, road, 8, car)
    places.haze(S)
    belt(S, "dan", S.film[-1], car.body)


STAGES = {"c01": c01, "c02": c02, "c03": c03, "c04": c04, "c05": c05, "c06eye": c06eye, "c06nerve": c06nerve, "c06foot": c06foot, "c07": c07, "c08": c08, "c09": c09, "c10": c10, "c11": c11,
          "c12snow": three("snow"), "c12coast": three("coast"), "c12night": three("night"), "c13": c13, "c14": c14, "c15": c15, "c16": c16, "c17": c17}
