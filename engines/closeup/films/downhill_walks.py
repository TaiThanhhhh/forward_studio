"""D-057 — phim downhill, hai lần chạy sau: dốc núi mùa thu, Ben sờ đùi chờ đau mà không thấy gì (C15) và ngọn đồi cỏ thoai thoải ở rìa thị trấn (C16)."""
import math

import moves
import numpy as np
import places
import places_kit as P
import props as Q
import rig as R
from downhill_kit import BEN, cloth, fill, FPS, Kit, ramp, runner, RUTH, Slope, spray, squash, STEEP, TAU, warm
from mathutils import Matrix, Vector


def thumb(m, f0, f1, side="R", at=(-0.24, -0.46, 1.22)):
    """Giơ ngón cái: nắm tay, ngón cái lên trời, lòng bàn tay quay vào trong. at = chỗ nắm tay trong hệ của người."""
    s = -1 if side == "R" else 1
    spot = Vector((abs(at[0]) * s, at[1], at[2]))
    w = lambda g: ramp(g, f0, f0 + 8) * (1 - ramp(g, f1 - 9, f1))
    bob = lambda g: 0.018 * math.sin((g - f0) * 0.75) * w(g)
    point = lambda g: m["root"](g) @ (spot + Vector((0, 0, bob(g))))
    return m.but(side, **moves.hand_on(point, side, had=(-0.18 * s, -0.95, 0.12), hap=(-s, -0.10, 0.0), root=m["root"], body=m.pose, curl=0.98, w=w))


# ================================================================ C15: cùng con dốc, mùa thu
def leaf_mat(n):
    m, nt, p = R._nodes(n)
    at = nt.nodes.new("ShaderNodeObjectInfo")
    nt.links.new(R._ramp(nt, at.outputs["Random"], [(0.0, (0.62, 0.30, 0.030)), (0.45, (0.72, 0.42, 0.045)), (0.75, (0.60, 0.17, 0.025)), (1.0, (0.42, 0.21, 0.05))]), p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = 0.55
    p.inputs["Subsurface Weight"].default_value, p.inputs["Subsurface Scale"].default_value = 0.25, 0.01
    return m


def leaf_mesh(n):
    k, rows = Kit(), []
    for u in np.linspace(0, 1, 9):                                                 # lá bạch dương: bầu ở gốc, nhọn ở đầu, gập nhẹ theo gân
        w = 0.42 * math.sin(math.pi * min(1.0, u ** 0.62)) + 0.004
        rows.append([(x * w, u - 0.4, 0.22 * abs(x) * w + 0.10 * math.sin(3 * u)) for x in np.linspace(-1, 1, 7)])
    k.grid(rows, Q.mat("fallleaf", leaf_mat)).tube([(0, -0.40, 0), (0.01, -0.62, 0.03)], 0.014, Q.mat("fallleaf", leaf_mat), n=5)
    return k.mesh(n)


def leaves(S, land, near, n_air=46, n_floor=1500, seed=4):
    """Lá vàng rải hai bên đường và lá đang rơi, chao theo gió; near(g) = chỗ người chạy."""
    rnd, rn = R.rng(seed), np.random.default_rng(seed)
    child = Q.put("leafone", Q.shared("leafone", leaf_mesh))
    y = rn.uniform(-9, 9, n_floor)
    x = land.way(y) + np.sign(rn.normal(size=n_floor)) * np.abs(rn.normal(0, 1.0, n_floor)) ** 0.8
    P.scatter("leaffloor", child, np.stack([x, y, land.zs(x, y) + 0.012, rn.uniform(0, 6.28, n_floor), rn.uniform(0.035, 0.065, n_floor), rn.uniform(-0.5, 0.5, n_floor), rn.uniform(-0.5, 0.5, n_floor)], 1))
    mid = near((min(S.film) + max(S.film)) / 2)
    for i in range(n_air):
        a, d = rnd.uniform(0, TAU), rnd.uniform(0.9, 5.0)
        p = mid + Vector((d * math.cos(a), d * math.sin(a), rnd.uniform(0.3, 3.4)))
        if p.y < mid.y - 1.6 and abs(p.x - mid.x) < 0.8:                           # không bay ngang sát ống kính
            continue
        w, ph, sz, sp = rnd.uniform(1.6, 3.0), rnd.uniform(0, TAU), rnd.uniform(0.045, 0.062), rnd.uniform(0.55, 0.95)
        ax = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), 0.4)).normalized()
        ob = Q.put(f"leafair{i}", Q.shared("leafone", leaf_mesh))

        def at(g, p=p, w=w, ph=ph, sz=sz, sp=sp, ax=ax):
            t = (g - min(S.film)) / FPS
            q = p + Vector((0.30 * math.sin(w * t + ph) + 0.35 * t, 0.12 * math.cos(w * t + ph), -sp * t - 0.06 * math.cos(2 * w * t + 2 * ph)))
            return Matrix.Translation(q) @ Matrix.Rotation(1.1 * math.sin(w * t + ph) + 2.0 * t, 4, ax) @ Matrix.Scale(sz, 4)
        S.move(ob, at, scale=True)


def c15h(S):
    """Dốc cũ dưới nắng thu: Ben đáp êm, liếc xuống vỗ thử vào đùi, chờ cái đau quen thuộc... không thấy gì, nhướng mày cười; bà Ruth chạy vượt lên giơ ngón cái."""
    a, hill, hurts, less, end = S.f("C15", "next"), S.f("C15", "hill"), S.f("C15", "hurts"), S.f("C15", "less"), S.f("C15", 1.0)
    land = Slope(STEEP)
    m = runner(land, y0=1.6, f0=a, speed=2.7, cadence=168, back=7, sink=0.040, wide=36, elbow=62, strike=(hill - 2, "R"), look=(0, -6, 0.6))
    pat = lambda g: 0.020 * abs(math.sin((g - hurts) * 0.42))

    def thigh(g):
        """Mặt trước đùi phải, giữa hông và gối (gối tính từ hông và cổ chân, xương dài 0,42 m)."""
        h, k = m.world("pel", g) + Vector((-0.10, 0, -0.04)), m.world("ftR", g)
        knee = (h + k) / 2 + Vector((0, -1, 0)) * math.sqrt(max(0.0, 0.42 ** 2 - (h - k).length_squared / 4))
        return h.lerp(knee, 0.60) + Vector((-0.02, -0.085 - pat(g), 0.045))
    w = lambda g: ramp(g, hurts - 10, hurts - 1) * (1 - ramp(g, less + 6, less + 15))
    m2 = m.but("R", **moves.hand_on(thigh, "R", had=(0.25, -0.55, -0.80), hap=(0.10, 0.95, -0.25), root=m["root"], body=m.pose, curl=0.22, w=w))
    wary = {**moves.mood("doubt", 0.7), "look": (-0.12, -0.75, 0.60)}
    S.person("ben", look=BEN, keys=[(0, {**moves.mood("focus", 0.5), "look": (0, -6, 0.7)}, 0), (hurts - 9, wary, 8), (less - 2, {**moves.mood("surprise", 0.55, smile=0.35, jaw=0.12), "look": (0.15, -4, 1.5)}, 7), (less + 9, {**moves.mood("joy", 0.8, grin=0.6), "look": (0.35, -4, 1.5)}, 8)], **m2)
    r = runner(land, y0=1.85, f0=a, speed=3.15, cadence=172, dx=0.64, back=6, sink=0.030, wide=26, elbow=84, seed=9, strike=(hill + 3, "L"), look=(-1.0, -3.0, 1.35))
    r2 = thumb(r, less - 8, end + 30, "R")
    S.person("ruth", look=RUTH, size=0.95, keys=[(0, {**moves.mood("joy", 0.7, smile=0.7), "look": (-1.6, -2.4, 1.45)}, 0)], **r2)
    S.track("ben", m.at)
    if S.ghost:
        return
    places.mountain_trail(S, sun=(-62, 24), slope=land.slope, people=False)
    gold = [(-3.4, 6.5, 1.0), (3.6, 9.0, 1.15), (-5.2, 12.5, 1.2), (4.6, 3.6, 0.85), (6.5, 14.0, 1.3), (-2.9, 17.0, 1.1), (2.8, 20.0, 1.2), (-7.5, 4.0, 1.1), (7.8, 7.0, 1.2), (-8.0, 19.0, 1.3), (-4.4, -3.5, 0.9), (5.4, -3.0, 1.0), (0.0, 27.0, 1.3), (9.5, 22.0, 1.4)]
    P.trees(S, "gold", [(x + float(land.way(y)), y, land.z(x + float(land.way(y)), y) - 0.12, s) for x, y, s in gold], "birch", "autumn", 2)
    cloth(S, "ben", m)
    squash(S, "ben", m)
    cloth(S, "ruth", r, 0.6)
    squash(S, "ruth", r)
    fill(S, m, power=40, color=(1.0, 0.82, 0.60))
    spray(S, m, min(S.film), max(S.film), chips=5, puffs=2)
    spray(S, r, min(S.film), max(S.film), chips=4, puffs=2, seed=11)
    leaves(S, land, m.at)
    P.haze(S, 30, 900)


# ================================================================ C16: ngọn đồi cỏ thoai thoải
class Lawn(Slope):
    """Đồi cỏ nhỏ ở rìa thị trấn: thoải 6 độ xuống phía −y, chân đồi phẳng dần, đỉnh đồi bằng."""

    def __init__(self):
        super().__init__(0.105)

    def way(self, y):
        y = np.asarray(y, float)
        return 0.9 * np.sin(y * 0.055) * np.clip(abs(y) / 10, 0, 1)

    def zs(self, x, y, rough=True):
        x, y = np.asarray(x, float), np.asarray(y, float)
        h = np.where(y > 9, self.slope * (9 + 6 * np.tanh((y - 9) / 6)), np.where(y < -13, self.slope * (-13 + 6 * np.tanh((y + 13) / 6)), self.slope * y))
        d = abs(x - self.way(y))
        far_ = np.clip((d - 1.2) / 8, 0, 1)
        h = h + (P.fbm(x * 0.09, y * 0.09, 14, 4) - 0.5) * 1.6 * far_ - 0.03 * np.exp(-(d / 0.7) ** 2)
        return h + ((P.fbm(x * 1.6, y * 1.6, 6, 3) - 0.5) * 0.03 if rough else 0)


LAWN = Lawn()


def lawn_land(S):
    xs, ys = P.spread(4.0, 0.075, 420, 1.06), P.spread(8.0, 0.075, 420, 1.06)
    X, Y = np.meshgrid(xs, ys)

    def turf(n):                                                                   # cỏ có vệt cắt, lối mòn sỏi mịn ở giữa
        m, nt, p = R._nodes(n)
        v = R._coords(nt)
        green = R._ramp(nt, R._noise(nt, v, 1.3, 7, 0.62), [(0.34, (0.050, 0.095, 0.018)), (0.54, (0.105, 0.165, 0.034)), (0.72, (0.190, 0.225, 0.060))])
        path = R._ramp(nt, R._noise(nt, v, 60, 5, 0.65), [(0.34, (0.200, 0.158, 0.110)), (0.60, (0.36, 0.30, 0.22))])
        at = nt.nodes.new("ShaderNodeAttribute")
        at.attribute_name = "trail"
        edge = P._m(nt, "ADD", at.outputs["Fac"], P._m(nt, "MULTIPLY_ADD", R._noise(nt, v, 5.0, 4, 0.6), 0.5, -0.25))
        nt.links.new(P._mix(nt, R._ramp(nt, edge, [(0.42, (0, 0, 0)), (0.60, (1, 1, 1))]), green, path), p.inputs["Base Color"])
        p.inputs["Roughness"].default_value = 0.96
        R._bump(nt, p, R._noise(nt, v, 70, 5, 0.7), 0.6, 0.008)
        return m
    land = P.field("lawn", xs, ys, LAWN.zs(X, Y), Q.mat("turfpath", turf))
    land.data.attributes.new("trail", "FLOAT", "POINT").data.foreach_set("value", np.clip(1.7 - abs(X - LAWN.way(Y)) / 0.62, 0, 1).reshape(-1).astype(np.float32))
    return land


def kite(S, hand, at):
    """Diều vải hình thoi hai màu, đuôi nơ uốn lượn, dây căng về tay đứa bé. at(g) = chỗ con diều."""
    a, b, c = Q.fabric("kite_red", (0.62, 0.07, 0.035), 300), Q.fabric("kite_yel", (0.75, 0.46, 0.05), 300), Q.col("kite_rod", (0.08, 0.06, 0.04), rough=0.6)
    k = Kit()
    for s in (-1, 1):
        for lo, hi, m in ((-0.75, 0.0, a if s > 0 else b), (0.0, 0.42, b if s > 0 else a)):
            rows = []
            for u in np.linspace(0, 1, 7):
                z = lo + (hi - lo) * u
                wide = 0.46 * (1 - abs(z) / (0.75 if z < 0 else 0.42)) if z else 0.46
                rows.append([(s * wide * q, 0.10 * (q * wide / 0.46) ** 2 - 0.03 * math.sin(math.pi * q) * wide, z) for q in np.linspace(0, 1, 6)])
            k.grid(rows, m)
    k.tube([(0, 0.004, -0.75), (0, 0.004, 0.42)], 0.006, c, n=6).tube([(-0.46, 0.10, 0), (-0.2, 0.02, 0), (0, 0.006, 0), (0.2, 0.02, 0), (0.46, 0.10, 0)], 0.005, c, n=6)
    ob = k.ob("kite")
    tilt = lambda g: Matrix.Translation(at(g)) @ Matrix.Rotation(0.25 * math.sin(g / 17), 4, "Y") @ Matrix.Rotation(-0.55, 4, "X")
    S.move(ob, tilt)
    for i in range(9):                                                             # đuôi: chín cái nơ nối nhau, trễ dần theo gió
        o = Kit().box((0.11, 0.012, 0.035), (0, 0, 0), a if i % 2 else b, 0.004).ob(f"kitetail{i}")
        S.move(o, lambda g, i=i: Matrix.Translation(tilt(g - 2 * i) @ Vector((0.07 * i ** 0.6 * math.sin(g / 6 - 0.9 * i), 0.10 + 0.05 * i, -0.85 - 0.17 * i))) @ Matrix.Rotation(0.6 * math.sin(g / 6 - 0.9 * i), 4, "Y"))
    line = Kit().tube([(0, 0, 0), (0, 0, 1)], 0.0022, Q.col("kite_line", (0.75, 0.74, 0.70), rough=0.5), n=5).ob("kiteline")

    def wire(g):
        p, q = hand(g), at(g)
        d = q - p
        return Matrix.Translation(p) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Diagonal((1, 1, d.length, 1))
    S.move(line, wire, scale=True)


def houses(spots):
    """Dãy nhà cuối phố: tường vữa, mái ngói, cửa sổ, ống khói; hiện đại, không chữ."""
    tones = [(0.62, 0.56, 0.47), (0.50, 0.42, 0.34), (0.66, 0.63, 0.58), (0.44, 0.30, 0.22)]
    roof, glass_, frame = Q.col("roof_tile", (0.20, 0.085, 0.055), rough=0.85), Q.col("house_pane", (0.05, 0.07, 0.09), rough=0.08, coat=0.6), Q.col("house_frame", (0.72, 0.70, 0.66), rough=0.5)
    k = Kit()
    for i, (x, y, yaw, w, d, h) in enumerate(spots):
        z = LAWN.z(x, y) - 0.4
        M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(yaw), 4, "Z")
        wall = Q.col(f"house{i % 4}", tones[i % 4], rough=0.9)
        k.box((w, d, h), (0, 0, h / 2), wall, 0.02, mx=M)
        rise = w * 0.34
        for s in (-1, 1):
            k.box((math.hypot(w / 2 + 0.35, rise), d + 0.7, 0.16), (s * (w / 4 + 0.12), 0, h + rise / 2 - 0.05), roof, 0.02, (0, s * math.atan2(rise, w / 2 + 0.35), 0), mx=M)
        for s in (-1, 1):                                                          # tam giác đầu hồi
            k.grid([[(q * w / 2 * (1 - u), s * (d / 2 - 0.01), h + rise * u) for q in np.linspace(-1, 1, 5)[::-s]] for u in (0, 0.5, 0.999)], wall, mx=M)
        k.box((0.5, 0.5, 1.5), (w * 0.22, d * 0.2, h + rise * 0.75), wall, 0.02, mx=M)
        for fl in range(max(1, int(h // 2.7))):
            for j in range(int(w // 2)):
                px, pz = -w / 2 + 1.1 + j * 2.0, 1.5 + 2.7 * fl
                k.box((1.0, 0.10, 1.25), (px, -d / 2 - 0.01, pz), frame, 0.01, mx=M).box((0.84, 0.10, 1.08), (px, -d / 2 - 0.03, pz), glass_, 0.0, mx=M)
    return k.ob("houses")


def small_dog(S, path, name="pup"):
    """Chó nhỏ đi dạo ở xa: thân, đầu, tai, đuôi vẫy, bốn chân bước chéo. path(g) → (x, y, hướng độ, quãng đường)."""
    fur, dark, coll = Q.fabric(f"{name}_fur", (0.44, 0.24, 0.10), 200), Q.col("pup_dark", (0.02, 0.015, 0.012), rough=0.5), Q.fabric("pup_collar", (0.05, 0.25, 0.42), 300)
    root = Q.empty(name)
    k = Kit().tube([(0, 0.24, 0.36), (0, 0.0, 0.37), (0, -0.20, 0.38)], 0.095, fur, n=16, res=6, radii=[0.85, 0.95, 1.05]).tube([(0, -0.20, 0.40), (0, -0.31, 0.52)], 0.062, fur, n=14)
    k.ball((0, -0.34, 0.565), 0.075, fur, 16, (0.9, 1.1, 0.9)).ball((0, -0.43, 0.545), 0.040, fur, 12, (0.9, 1.4, 0.8)).ball((0, -0.485, 0.553), 0.014, dark, 8)
    for s in (-1, 1):
        k.ball((s * 0.062, -0.325, 0.575), 0.034, fur, 12, (0.4, 0.9, 1.5)).ball((s * 0.034, -0.405, 0.585), 0.009, dark, 8)
    k.lathe([(0.066, -0.012), (0.066, 0.012)], coll, (0, -0.265, 0.47), "Z", 20)
    k.ob(f"{name}_body", root)
    tail = Kit().tube([(0, 0, 0), (0, 0.10, 0.10), (0, 0.13, 0.22)], 0.022, fur, n=8, res=5, radii=[1, 0.8, 0.5]).ob(f"{name}_tail", root)
    S.move(tail, lambda g: Matrix.Translation((0, 0.30, 0.40)) @ Matrix.Rotation(0.6 * math.sin(g * 0.9), 4, "Y"))
    for i, (x, y, ph) in enumerate(((-0.055, -0.17, 0), (0.055, -0.17, math.pi), (-0.055, 0.22, math.pi), (0.055, 0.22, 0))):
        leg = Kit().tube([(0, 0, 0), (0, 0.012, -0.17), (0, 0, -0.32)], 0.026, fur, n=10, res=4, radii=[1.4, 0.9, 0.8]).ball((0, -0.015, -0.325), 0.028, fur, 10, (0.9, 1.2, 0.7)).ob(f"{name}_leg{i}", root)
        S.move(leg, lambda g, x=x, y=y, ph=ph: Matrix.Translation((x, y, 0.345)) @ Matrix.Rotation(0.42 * math.sin(path(g)[3] / 0.46 * TAU + ph), 4, "X"))
    S.move(root, lambda g: Matrix.Translation((path(g)[0], path(g)[1], LAWN.z(path(g)[0], path(g)[1]))) @ Matrix.Rotation(math.radians(path(g)[2]), 4, "Z"))


def walkers(S):
    """Hàng xóm buổi sớm: hai người dắt chó, một người chạy bộ phía xa, đứa bé thả diều."""
    line = lambda x0, y0, vx, vy: (lambda g: (x0 + vx * g / FPS, y0 + vy * g / FPS, math.degrees(math.atan2(vx, -vy)), math.hypot(vx, vy) * g / FPS))
    a = S.f("C16", 0.0)
    back = lambda p: (lambda g: p(g - a))
    rows = [("strollA", back(line(7.4, 8.4, -0.2, -1.05)), "walk", (0.10, 0.22, 0.30), (0.09, 0.08, 0.07), 3), ("strollB", back(line(9.6, 1.6, -0.25, 1.05)), "walk", (0.58, 0.44, 0.14), (0.05, 0.06, 0.09), 5),
            ("jogA", back(line(15.0, 14.0, -0.4, -2.9)), "run", (0.46, 0.10, 0.07), (0.03, 0.03, 0.04), 7), ("strollC", back(line(-8.5, 15.0, 0.9, 0.35)), "walk", (0.34, 0.33, 0.30), (0.05, 0.07, 0.12), 9)]
    for name, p, gait, shirt, pants, seed in rows:
        o, lift = Q.bystander(S, p, gait, shirt=shirt, pants=pants, seed=seed, name=name), Q.empty(f"{name}_up")
        o.root.parent = lift
        S.move(lift, lambda g, p=p: Vector((0, 0, LAWN.z(p(g)[0], p(g)[1]))))
    for name, p, off in (("pupA", rows[0][1], (-0.75, -0.75)), ("pupB", rows[1][1], (0.65, 0.85))):
        q = lambda g, p=p, off=off: (p(g)[0] + off[0], p(g)[1] + off[1], p(g)[2], p(g)[3])
        small_dog(S, q, name)
        leash = Kit().tube([(0, 0, 0), (0, 0, 1)], 0.006, Q.fabric("pup_collar", (0.05, 0.25, 0.42), 300), n=6).ob(f"{name}_leash")

        def tie(g, p=p, q=q):
            h = Vector((p(g)[0] + 0.25 * (q(g)[0] - p(g)[0]), p(g)[1] + 0.25 * (q(g)[1] - p(g)[1]), LAWN.z(p(g)[0], p(g)[1]) + 0.86))
            n = Matrix.Translation((q(g)[0], q(g)[1], LAWN.z(q(g)[0], q(g)[1]))) @ Matrix.Rotation(math.radians(q(g)[2]), 4, "Z") @ Vector((0, -0.24, 0.52))
            d = n - h
            return Matrix.Translation(h) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Diagonal((1, 1, d.length, 1))
        S.move(leash, tie, scale=True)


def c16(S):
    """Sáng sớm ở rìa thị trấn: Ben ngước nhìn đường mòn dốc trên núi, rồi quay xuống ngọn đồi cỏ nhỏ, chạy bước ngắn thả lỏng; bà Ruth chạy cạnh, giơ ngón cái."""
    a, short, hill, end = S.f("C16", 0.0), S.f("C16", "short"), S.f("C16", "hill"), S.f("C16", 1.0)
    y1 = 6.6
    z1 = LAWN.z(float(LAWN.way(y1)), y1)
    here = Vector((float(LAWN.way(y1)), y1, z1))
    if S.name == "c16a":
        m = moves.stand("curious", seed=5, at=here, yaw=16, look=(1.2, 6.0, 4.0), pose="STAND_RELAXED")
        m = moves.gesture(m, "hip", -40, 9999, "R")
        S.person("ben", look=BEN, keys=[(0, {**moves.mood("strain", 0.35, brow=0.5), "look": (3.4, 1.2, 3.4)}, 0), (a + 13, {**moves.mood("calm", 0.8, smile=0.45), "look": (0.2, -4, 0.7)}, 11), (a + 28, {**moves.mood("joy", 0.55, smile=0.7), "look": (0.6, -3, 1.2)}, 8)], **m)
        r = here + Vector((0.72, 0.18, 0))
        r.z = LAWN.z(r.x, r.y)
        rm = moves.gesture(moves.stand("relaxed", seed=8, at=r, yaw=-24, look=(-0.4, -3, 1.2), pose="STAND_RELAXED"), "point", a + 8, 40, "R")
        S.person("ruth", look=RUTH, size=0.95, keys=[(0, {**moves.mood("calm", 0.9, smile=0.55), "look": (-1.6, -0.9, 1.6)}, 0), (a + 12, {"look": (0.3, -4, 0.5), "jaw": 0.12}, 9)], **rm)
        at = lambda _g: here
    else:
        m = runner(LAWN, y0=1.8, f0=short, speed=2.05, cadence=182, back=3, sink=0.022, arms="free", strike=(short + 3, "R"), look=(0, -6, 1.0))
        S.person("ben", look=BEN, keys=[(0, {**moves.mood("calm", 1.0, smile=0.6, brow=0.15), "look": (0, -6, 1.1)}, 0), (hill - 4, {**moves.mood("joy", 0.75, grin=0.45), "look": (2.2, -3.0, 1.5)}, 9)], **m)
        r = runner(LAWN, y0=0.98, f0=short, speed=2.05, cadence=176, dx=0.82, back=3, sink=0.020, arms="free", seed=9, strike=(short + 7, "L"), look=(0, -6, 1.1))
        r2 = thumb(r, short + 13, end + 30, "R", (0.22, -0.44, 1.26))
        S.person("ruth", look=RUTH, size=0.95, keys=[(0, {**moves.mood("joy", 0.7, smile=0.75), "look": (-1.6, -0.9, 1.5)}, 0)], **r2)
        at = m.at
    S.track("ben", at)
    if S.ghost:
        return
    P.begin(S, far=7000.0, exposure=0.42)
    sun = (-118, 24)
    P.dome(S, sun=sun, nishita=0.10, air=(0.66, 0.72, 0.80), sunny=(1.9, 1.45, 1.05), clouds=0.35, lit=(1.45, 1.22, 1.02))
    lawn_land(S)
    P.grass(S, "sward", (-9, 9, -10, 12), 95, 0.085, lambda x, y: abs(x - LAWN.way(y)) > 0.60 + 0.12 * np.sin(y * 2.3 + x), falloff=7, z=LAWN.zs, wind=7, center=(0, 0), colors=((0.060, 0.115, 0.020), (0.230, 0.300, 0.070)))
    rnd = R.rng(12)
    spots = [(10, 14.5, 1.0), (-7.5, 11, 1.1), (13, 3.5, 1.15), (-11, 2, 1.2), (15, 18, 1.3), (-15, 19, 1.3), (20, -7, 1.2), (-13, -13, 1.0), (22, 9, 1.3), (6.5, 24, 1.2), (-4, 27, 1.1), (27, 20, 1.4), (30, -2, 1.3)]
    P.trees(S, "parkoak", [(x, y, LAWN.z(x, y) - 0.1, s) for x, y, s in spots], "oak", "summer", 2)
    P.trees(S, "parkbush", [(x, y, LAWN.z(x, y) - 0.05, rnd.uniform(0.5, 0.9)) for x, y in ((4.5, 13), (12, 9), (-6, 6), (12, -3), (-8, -4), (16, 6), (18, 1), (-5.5, 16))], "bush", "summer", 2)
    houses([(34, 14, -80, 9, 8, 5.6), (36, 1, -92, 8, 9, 5.6), (35, -12, -84, 10, 8, 3.2), (37, 28, -70, 9, 9, 5.6), (-30, 30, 30, 10, 8, 5.6), (18, 42, 5, 9, 8, 5.6), (33, -26, -95, 9, 8, 5.6), (47, 8, -90, 10, 9, 8.4), (48, -8, -88, 11, 9, 8.4)])
    rock = [P.lawn_mat(f"mount{i}", c, tuple(q * 1.8 for q in c), 0.05) for i, c in enumerate(((0.026, 0.046, 0.018), (0.060, 0.066, 0.062)))]
    P.hills("mount0", rock[0], y=250, height=105, width=1100, seed=9, scale=0.0085, depth=190, base=-8, ridge=True)
    P.hills("mount1", rock[1], y=520, height=260, width=1900, seed=6, scale=0.0032, depth=330, base=-20, ridge=True)
    P.plane("plain", -4000, 4000, -4000, 4000, P.lawn_mat("plain", (0.035, 0.065, 0.018), (0.10, 0.13, 0.04), 0.02), -3.2)
    walkers(S)
    if S.name == "c16b":                                                           # đứa bé thả diều ở lưng chừng đồi phía xa
        kid = Vector((6.6, 9.6, 0))
        kid.z = LAWN.z(kid.x, kid.y)
        kp = lambda g: (kid.x + 0.10 * math.sin(g / 14), kid.y, 150, 0.0)
        o, lift = Q.bystander(S, kp, "stand", shirt=(0.70, 0.32, 0.05), pants=(0.05, 0.10, 0.20), seed=2, size=0.72, name="kid"), Q.empty("kid_up")
        o.root.parent = lift
        S.move(lift, lambda _g: Vector((0, 0, kid.z)))
        kite(S, lambda _g: kid + Vector((-0.12, 0.10, 0.80)), lambda g: kid + Vector((1.4 + 0.5 * math.sin(g / 21), -3.0 + 0.3 * math.sin(g / 33), 4.3 + 0.35 * math.sin(g / 15))))
        cloth(S, "ben", m, 0.7)
        squash(S, "ben", m)
        squash(S, "ruth", r)
        fill(S, m, at=(-1.6, -1.9, 1.7), power=30)
    else:
        warm(here + Vector((-1.2, -2.4, 1.9)), here + Vector((0.2, 0, 1.45)), 46, (1.0, 0.88, 0.74), 1.4)
    P.sunlight(sun, 4.6, (1.0, 0.84, 0.62), 0.7)
    P.haze(S, 30, 1300)


STAGES = {"c15h": c15h, "c16a": c16, "c16b": c16}
