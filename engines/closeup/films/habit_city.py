"""D-057 — phim "thói quen": phòng bác sĩ (C03) và toà nhà nhiều người cùng tập thói quen (C04, C11). Dùng qua habit.py."""
import math

import bpy
import moves
import numpy as np
import places
import props as Q
import rig as R
from habit_beast import cling, feel, fingers, fist, glowing, lit, ramp, T, TAU, turn, upright
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from props import col, Kit

SEAT = Vector((0.12, -1.18, 0))                                                    # ghế bệnh nhân, mặt quay về bác sĩ (+y)
FACE = Vector((0.13, -0.985, 1.195))                                               # sống mũi bệnh nhân lúc ngồi
CAM_DIR = Vector((-0.46, -1.0, 0.13)).normalized()                                 # từ gương nhìn ra máy quay, sát vai trái
MIRROR = FACE + Vector((0.0, 0.345, -0.020))


def office(S):
    """Bác sĩ (chỉ thấy lưng) ngừng bút khi bệnh nhân soi gương, quay mặt qua lại làm quen với gương mặt mới."""
    a, watch, use, touch = T(S, "C03"), T(S, "C03", "watching"), T(S, "C03", "used"), T(S, "C03", "new")
    seat = moves.seat_pose(0.48, look=(0.0, -1.5, 1.05))
    pen_at = lambda g: Vector((-0.115 + 0.020 * min(1.0, (g - a + 30) / (watch - a + 30)) * 3, 0.060 - 0.004 * math.sin(g * 0.13), 0.800)) + Vector((0.0045 * math.sin(g * 0.95), 0.003 * math.sin(g * 1.9), 0.0015 * math.sin(g * 1.4))) * (1 - ramp(g, watch - 14, watch - 8)) + Vector((0, 0.02, 0.03)) * ramp(g, watch - 10, watch + 2)
    m = moves.stand("tired", seed=3, at=(0, 0.66, 0), yaw=0, pose=seat).plus({"+ch": lambda g: (1.0, (9 - 7 * ramp(g, watch - 10, watch + 8), 0, 0))})
    m = m.but("R", **moves.hand_on(pen_at, "R", had=(0.35, -0.86, -0.36), hap=(0.55, -0.05, -0.83), root=m["root"], body=m.pose, curl=0.62, out=0.6)).but("L", **moves.hand_on(lambda _g: Vector((0.17, 0.10, 0.782)), "L", had=(-0.35, -0.93, -0.08), hap=(-0.05, -0.08, -1), root=m["root"], body=m.pose, curl=0.12, out=0.6))
    S.person("doc", look={"build": "man", "hairdo": "short", "hair": "#8f8c86", "skin": "#c99476", "age": "old", "glasses": True, "suit": "lab", "bottom": "trousers:#3a3a3e"}, keys=[(0, {"look": (0.0, -0.55, 0.72)}, 0), (watch - 8, {"look": (0.0, -1.7, 1.12)}, 9)], **m)
    n = (CAM_DIR + (FACE - MIRROR).normalized()).normalized()                     # mặt gương chia đôi góc: máy quay thấy đúng khuôn mặt trong gương
    up = ramp
    lift = lambda g: up(g, watch - 2, watch + 26)
    rest = Vector((0.20, -0.72, 0.86))
    grip_ = lambda g: rest.lerp(MIRROR + Vector((0.004, 0.0, -0.165)), lift(g)) + Vector((0, 0.05, 0)) * math.sin(math.pi * lift(g))
    p = moves.stand("tired", seed=9, at=tuple(SEAT), yaw=180, pose=moves.seat_pose(0.46, look=(0, -1.0, 1.1)))
    p = p.but("R", **moves.hand_on(grip_, "R", had=(0.42, -0.90, 0.10), hap=(0.90, 0.40, 0.0), root=p["root"], body=p.pose, curl=0.92, out=0.45))
    p = moves.gesture(p, "face", touch - 14, 60, "L", up=14)
    see = [(0, {"look": (-0.08, -0.46, 0.86), **feel("tired", 0.6)}, 0), (watch + 4, {"look": (0.0, -0.40, 1.13), **feel("fear", 0.35)}, 14), (use - 2, {"look": (-0.22, -0.45, 1.13), **feel("curious", 0.6)}, 12), (use + 16, {"look": (0.06, -0.42, 1.13)}, 12), (touch + 2, {**feel("calm", smile=0.45, brow=0.35, squint=0.15)}, 14)]
    S.person("pat", look={"build": "man", "hairdo": "short", "hair": "#2a1b12", "skin": "#cf9c7e", "top": "shirt:#8fa0a8", "tie": "#5a2a1e", "bottom": "trousers:#4a4238", "shoes": "boots"}, keys=see, **p)
    nur = Vector((-1.55, -3.22, 0))
    pull = lambda g: 0.5 + 0.5 * math.sin((g - a) / 30 * 1.7)
    q = moves.stand("relaxed", seed=12, at=tuple(nur), yaw=0, size=0.94)
    q = q.but("R", **moves.hand_on(lambda g: Vector((-1.66, -3.71 + 0.16 * pull(g), 1.10)), "R", had=(0.1, -0.98, 0.1), hap=(0, -0.1, -1), root=q["root"], body=q.pose, curl=0.7))
    S.person("nurse", look={"build": "woman", "hairdo": "bun", "hair": "#4a2a18", "skin": "#e0b08e", "suit": "lab", "bottom": "trousers:#d8d4c8"}, keys=[], **q)
    S.track("mirror", lambda _g: MIRROR)
    if S.ghost:
        return
    places.surgeon_office(S, "evening")
    fingers(S, "doc", "R", lambda _g: {0: 0.75, 1: 0.52, 2: 0.62, 3: 0.85, 4: 0.92})
    k, wood, lea, st = Kit(), places.oak("chair_oak", (0.13, 0.065, 0.030), (0.30, 0.165, 0.080), "Z"), Q.grain("seat_leather", (0.085, 0.045, 0.022), (0.17, 0.095, 0.050), scale=70, bump=0.4, dist=0.001, rough=0.45), col("steel", (0.50, 0.50, 0.505), rough=0.30, metal=1.0)
    c = SEAT
    k.box((0.48, 0.46, 0.06), (c.x, c.y - 0.02, 0.425), lea, 0.02).box((0.46, 0.05, 0.30), (c.x, c.y - 0.27, 0.80), lea, 0.02, (0.10, 0, 0))
    for sx in (-1, 1):
        k.tube([(c.x + sx * 0.21, c.y - 0.24, 0), (c.x + sx * 0.21, c.y - 0.25, 0.42), (c.x + sx * 0.21, c.y - 0.30, 0.96)], 0.017, wood, n=10).tube([(c.x + sx * 0.21, c.y + 0.18, 0), (c.x + sx * 0.20, c.y + 0.17, 0.41)], 0.017, wood, n=10)
    green = col("cabinet_green", (0.115, 0.145, 0.115), rough=0.45, metal=0.3)
    k.box((0.95, 0.42, 1.30), (-1.70, -3.97, 0.65), green, 0.012)
    k.box((1.6, 0.34, 0.03), (-1.55, -4.0, 1.62), wood, 0.004)
    places.books(k, -2.25, -0.85, -4.02, 1.637, 44, 0.2)
    k.ob("visit")
    k = Kit().box((0.44, 0.40, 0.28), (0, -0.20, 0), green, 0.006).box((0.10, 0.02, 0.02), (0.08, 0.012, 0), st, 0.004)
    for i in range(12):
        k.box((0.36, 0.004, 0.22), (0, -0.05 - 0.026 * i, 0.03 + 0.012 * (i % 3)), col("old_paper", (0.62, 0.55, 0.40)), 0.0005)
    S.move(k.ob("drawer"), lambda g: Vector((-1.70, -3.745 + 0.16 * pull(g), 1.10)))
    k = Kit().tube([(0, 0, -0.006), (0, 0, 0.010), (0, 0, 0.125)], 0.0052, col("pen_black", (0.01, 0.01, 0.011), rough=0.15, coat=1.0), n=12, radii=[0.25, 1, 0.9]).tube([(0, 0, 0.066), (0, 0, 0.071)], 0.0057, col("brass", (0.55, 0.38, 0.16), rough=0.3, metal=1.0), n=12)

    def pen(g):                                                                    # bút tựa giữa ngón cái và ngón trỏ, ngòi chạm giấy
        nib = pen_at(g) + Vector((0.022, -0.030, -0.0185))
        return Matrix.Translation(nib) @ Vector((-0.30, 0.42, 0.86)).to_track_quat("Z", "Y").to_matrix().to_4x4()
    S.move(k.ob("pen"), pen)
    k, ring = Kit(), places.oak("mirror_wood", (0.10, 0.045, 0.022), (0.26, 0.13, 0.060), "Z")
    k.lathe([(0, -0.004), (0.082, -0.004), (0.090, 0.0), (0.090, 0.007), (0.083, 0.009), (0.080, 0.005)], ring, (0, 0, 0), "Y", 48).tube([(0, 0.002, -0.088), (0, 0.002, -0.10), (0, 0.002, -0.165), (0, 0.002, -0.225)], 0.0125, ring, n=14, res=5, radii=[0.7, 0.75, 1.05, 0.85])
    k.lathe([(0, 0.0052), (0.0805, 0.0052)], col("mirror_glass", (0.94, 0.95, 0.95), rough=0.0, metal=1.0), (0, 0, 0), "Y", 48)

    def glass(g):                                                                  # mặt gương +y của vật → hướng n; cán chúc xuống, đúng trong nắm tay
        h, w = fist(S, "pat", "R", g).translation, lift(g)
        d = Vector((0.0, -0.6, 0.8)).lerp(n, w).normalized()
        z = (Vector((0, 0.8, 0.6)).lerp(Vector((0, 0, 1)), w) - d * Vector((0, 0.8, 0.6)).lerp(Vector((0, 0, 1)), w).dot(d)).normalized()
        return Matrix.Translation(h + z * 0.165) @ Matrix((d.cross(z), d, z)).transposed().to_4x4()
    S.move(k.ob("mirror"), glass)
    bandage(S, "pat")
    for at, look, power, tint, s in (((0.55, 0.05, 1.75), (0.12, -1.0, 1.14), 9, (1.0, 0.86, 0.68), 0.6), ((-1.5, -1.9, 1.7), (0.1, -1.0, 1.1), 11, (0.72, 0.82, 1.0), 0.7), ((-0.9, 1.9, 1.9), (0, 0.7, 1.25), 16, (1.0, 0.80, 0.55), 0.6), ((-1.2, -2.2, 2.4), (-1.75, -3.6, 1.2), 26, (1.0, 0.86, 0.66), 0.8)):
        R.area(at, look, power, tint, s).visible_camera = False


def bandage(S, who):
    """Nẹp mũi mỏng và hai miếng gạc nhỏ, ép sát theo da mặt thật (bắn tia vào lưới lúc đứng gốc)."""
    arm = S.people[who].arm
    kids = sorted((ob for ob in bpy.data.objects if ob.type == "MESH" and (ob.parent is arm or ob.find_armature() is arm)), key=lambda ob: -len(ob.data.vertices))
    trees = []
    for ob in kids:
        v = [q.co for q in ob.data.vertices]
        if any(abs(q.x) < 0.02 and 1.50 < q.z < 1.54 and q.y < -0.10 for q in v[:: max(1, len(v) // 40000)]):
            trees.append(BVHTree.FromPolygons(v, [p.vertices for p in ob.data.polygons]))

    def skin(x, z):
        ys = [h[0].y for h in (t.ray_cast(Vector((x, -0.6, z)), Vector((0, 1, 0)), 1.0) for t in trees) if h[0]]
        return min(ys) if ys else -0.17
    tape, pad = Q.fabric("tape", (0.72, 0.66, 0.56), 900), Q.fabric("gauze", (0.80, 0.79, 0.75), 420)
    k = Kit()

    def patch(cx, cz, w, h, m, th=0.0016, a=0.0, nx=22, nz=8):
        rows, hit = [], []
        for j in range(nz + 1):
            v = -1 + 2 * j / nz
            rows.append([])
            for i in range(nx + 1):
                u = -1 + 2 * i / nx
                x, z = u * w / 2, v * h / 2
                x, z = cx + x * math.cos(a) - z * math.sin(a), cz + x * math.sin(a) + z * math.cos(a)
                rows[-1].append((x, z, th * (1 - max(abs(u), abs(v)) ** 8) + 0.0003))
        hit = np.array([[skin(x, z) for x, z, _t in r] for r in rows])
        low = hit.copy()
        for _ in range(14):                                                        # băng căng qua chỗ lõm, không lọt vào da
            p = np.pad(low, 1, mode="edge")
            low = np.minimum(hit, (p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:]) / 4)
        rows = [[(x, low[j][i] - t, z) for i, (x, z, t) in enumerate(r)] for j, r in enumerate(rows)]
        k.grid(rows, m)
    patch(0, 1.519, 0.058, 0.013, tape)
    patch(0, 1.500, 0.036, 0.022, pad, 0.0030)
    patch(0, 1.500, 0.066, 0.0090, tape, 0.0040)
    patch(-0.044, 1.470, 0.026, 0.022, pad, 0.0028, 0.2)
    patch(0.034, 1.583, 0.030, 0.015, pad, 0.0028, -0.15)
    cling(S, k.ob("bandage"), who, "head")


# ================================================================ toà nhà: phòng nào cũng một người, một thói quen
RED = (0.95, 0.035, 0.020)


def clear(name, alpha, color=(0.80, 0.90, 0.95)):
    """Thuỷ tinh, nước rẻ: trong mờ có ánh bóng, không đen đi khi nền tối."""
    return Q.mat(name, lambda n: R.solid(n, color, rough=0.05, coat=1.0, alpha=alpha))


def look_(i):
    skins, hairs = ("#d8a583", "#8a5a3c", "#b98260", "#6b4028", "#e2b592"), ("#20140e", "#4a2a18", "#17110e", "#7a5a34", "#2d1c14")
    tops, bots = ("tee:#c96f4a", "sweater:#3f6b66", "tee:#e2d6bd", "hoodie:#5a5f86", "longsleeve:#b8902f", "tee:#7f9a5a", "shirt:#8fa6b5", "sweater:#8c3b2e"), ("joggers:#343a47", "jeans:#34486a", "leggings:#2a2d33", "shorts:#454a3c", "slim:#6a5a48")
    woman = i % 2 == 1
    return {"build": "woman" if woman else "man", "hairdo": ("long", "ponytail", "bob", "bun")[i % 4] if woman else ("short", "curly", "buzz")[i % 3], "hair": hairs[i % 5], "skin": skins[(i * 3) % 5], "top": tops[(i * 5) % 8], "bottom": bots[(i * 2) % 5], "shoes": ("sneakers", "runners", "socks:#d8cfba")[i % 3]}


def sit_up(f0, reps, at, yaw, period=62, stay=None, sole=0.022):
    """Gập bụng: lưng trên thảm, gối co, bàn chân cắm một chỗ, hai tay ôm ngực. stay = khung ngồi hẳn dậy và nghỉ."""
    def u(f):
        if stay is not None and f >= stay:
            return 1.0
        t = (f - f0) / period
        if t < 0 or t > reps:
            return 0.0
        w = t - math.floor(t)
        return ramp(w, 0.08, 0.46) * (1 - ramp(w, 0.56, 0.96))
    base = moves.seat_pose(0.10, look=(0, -1.2, 1.3), hands="hang")
    base = {**base, "pel": (0, 0.02, 0.118 - sole)}
    base["ftR"], base["ftL"] = [(v[0], v[1] - 0.10, v[2]) if len(v) == 3 else v for v in (base["ftR"], base["ftL"])]
    m = moves.stand("tired", seed=5, at=at, yaw=yaw, pose=base, arms=False)
    m = m.plus({"+pelr": lambda f: (1.0, (-78 + 62 * u(f), 0, 0)), "+sp": lambda f: (1.0, (-6 + 26 * math.sin(math.pi * 0.5 * u(f)) + 4 * u(f), 0, 0)), "+ch": lambda f: (1.0, (-2 + 16 * u(f), 0, 0)), "+pel": lambda f: (1.0, (0, 0.05 * (1 - u(f)), 0.004 * u(f)))})
    m.up = u
    return moves.gesture(m, "hug", f0 - 60, 1e6, "R", up=1)


def seat_of(S, B, c, f, dx, dy, dz=0.012):
    return B.room(c, f) + Vector((dx, dy - 1.2, dz))


def drink(m, who, S, point, had=(0.42, -0.90, 0.05), hap=(0.90, 0.42, 0.0)):
    """Tay phải cầm cốc theo quỹ đạo point (đích = tâm cốc)."""
    return m.but("R", **moves.hand_on(point, "R", had=had, hap=hap, root=m["root"], body=m.pose, curl=0.62, out=0.5))


def people_(S, base_z, width, second):
    """14 người nền; trả về việc cần làm sau khi đã có vật (gắn đồ vào tay)."""
    a, todo = T(S, "C11" if second else "C04"), []
    X = lambda c: -width * 3 / 2 + width * (c + 0.5)
    spot = lambda c, f, x, y: (X(c) + x, y, base_z + 2.9 * f + 0.012)

    def one(name, i, m, prop=None):
        S.person(name, look=look_(i), keys=[], extra=True, **m)
        if prop:
            todo.append((name, prop))
    loop = lambda m, kind, n, per, off, **kw: loop(moves.gesture(m, kind, a - 60 + off + per * (n - 1), int(per * 0.45), **kw), kind, n - 1, per, off, **kw) if n else m
    chair = moves.seat_pose(0.47)
    if not second:                                                                 # C11: chỗ này là cậu sinh viên
        one("s00", 1, loop(moves.stand("relaxed", seed=2, at=spot(0, 0, 0.9, 0.85), yaw=-12), "eat", 3, 78, 10), "glass")
    one("s10", 2, moves.extras_cycle("squat", 0.35, at=spot(1, 0, -0.1, 0.8), yaw=25))
    one("s20", 3, moves.stand("relaxed", seed=6, at=spot(2, 0, -0.55, 1.70), yaw=18, pose=moves.seat_pose(0.50, lean=46, look=(0, -0.5, 0.1), hands="hang")).plus({"+ch": lambda f: (1.0, (14, 0, 4 * math.sin(f * 0.11)))}))
    one("s01", 4, loop(moves.stand("relaxed", seed=8, at=spot(0, 1, 0.55, 0.8), yaw=20), "chin", 2, 110, 0), None)
    one("s11", 6, sit_up(a - 40, 9, spot(1, 1, 0.55, 0.85), -78))
    one("s21", 5, loop(moves.stand("relaxed", seed=11, at=spot(2, 1, -0.55, 1.05), yaw=8), "eat", 3, 70, 26), "apple")
    one("s02", 8, loop(moves.stand("relaxed", seed=13, at=spot(0, 2, 0.2, 0.8), yaw=-20), "flex", 4, 52, 8), "bell")
    one("s12", 7, moves.carry(moves.stand("relaxed", seed=14, at=spot(1, 2, -0.55, 1.75), yaw=-10, pose=chair), "box", "R"), "book")
    one("s22", 10, moves.extras_cycle("treadmill", 0.2, frm=spot(2, 2, 0.35, 1.2), yaw=-62))
    one("s03", 9, moves.extras_cycle("squat", 0.8, at=spot(0, 3, 0.3, 0.8), yaw=-25))
    one("s13", 11, loop(moves.stand("relaxed", seed=17, at=spot(1, 3, -0.7, 0.9), yaw=14), "eat", 3, 82, 40), "glass")
    one("s23", 12, moves.calf_stretch(a - 50, wall=0.62, at=spot(2, 3, 1.05, 0.95), yaw=90))
    one("s04", 13, loop(moves.stand("relaxed", seed=19, at=spot(0, 4, 0.5, 0.8), yaw=0), "cheer", 3, 96, 16))
    one("s24", 15, moves.extras_cycle("phone", 0.6, at=spot(2, 4, -0.3, 0.9), yaw=30))
    one("run", 17, moves.extras_cycle("jog", 0.4, frm=(9.0 if second else -7.0, -2.2, 0), to=(-60.0 if second else 60.0, -2.2, 0), at_f=a))
    return todo, spot


def rooms(S, todo, spot, second):
    """Đồ trong tay, lịch có vòng đỏ trong từng phòng, thảm, máy chạy bộ."""
    k = Kit().lathe([(0, 0), (0.030, 0), (0.036, 0.115), (0.034, 0.115), (0.028, 0.006)], clear("tumbler", 0.32), n=20).lathe([(0, 0.004), (0.029, 0.004), (0.033, 0.075), (0, 0.075)], clear("water", 0.60, (0.40, 0.68, 0.82)), n=20)
    data = {"glass": k.mesh(Q.tagged("tum")), "apple": Kit().ball((0, 0, 0), 0.040, col("apple", (0.55, 0.05, 0.03), rough=0.3, coat=0.4), 16).tube([(0, 0, 0.034), (0.004, 0, 0.055)], 0.002, col("stalk", (0.08, 0.04, 0.02))).mesh(Q.tagged("apl")), "book": Kit().box((0.30, 0.22, 0.022), (0, 0, 0.03), col("bookc", (0.45, 0.12, 0.05)), 0.004).box((0.29, 0.21, 0.004), (0, 0, 0.043), col("bookp", (0.75, 0.72, 0.64)), 0.001).mesh(Q.tagged("bk")),
            "bell": Kit().tube([(-0.09, 0, 0), (0.09, 0, 0)], 0.014, col("steel", (0.50, 0.50, 0.505), rough=0.30, metal=1.0)).lathe([(0, -0.03), (0.055, -0.03), (0.055, 0.03), (0, 0.03)], col("bell", (0.03, 0.03, 0.035), rough=0.5), (0.10, 0, 0), "X", 16).lathe([(0, -0.03), (0.055, -0.03), (0.055, 0.03), (0, 0.03)], col("bell", (0.03, 0.03, 0.035), rough=0.5), (-0.10, 0, 0), "X", 16).mesh(Q.tagged("bl"))}
    for who, prop in todo:
        if prop == "book":
            S.move(Q.put(f"{who}_{prop}", data[prop]), lambda g, who=who: Matrix.Translation((fist(S, who, "R", g).translation + fist(S, who, "L", g).translation) / 2) @ turn(0.7, 0, -0.17))
            continue
        for q in ("RL" if prop == "bell" else "R"):
            ob = Q.put(f"{who}_{prop}{q}", data[prop])
            S.move(ob, (lambda g, who=who, q=q: fist(S, who, q, g)) if prop == "bell" else (lambda g, who=who, z=-0.055 if prop == "glass" else 0.0: upright(fist(S, who, "R", g).translation) @ Matrix.Translation((0, 0, z))))
    a = T(S, "C11" if second else "C04")
    hit, dim = (T(S, "C04", "twenty-one"), T(S, "C04", "wasnt")) if not second else (-1e6, 1e6)
    page, ink = col("cal_page", (0.82, 0.80, 0.74), rough=0.8), col("cal_dark", (0.12, 0.13, 0.15), rough=0.8)
    k = Kit().box((0.62, 0.012, 0.80), (0, 0, 0), page, 0.003).box((0.60, 0.014, 0.22), (0, -0.001, 0.27), Q.grain("cal_pic", (0.035, 0.10, 0.13), (0.62, 0.38, 0.19), scale=2.2, axis=(1.2, 1, 4.5), bump=0, rough=0.4), 0.001)
    for i in range(7):
        for j in range(4):
            k.box((0.030, 0.014, 0.022), (-0.24 + 0.08 * i, -0.0012, 0.09 - 0.115 * j), ink, 0.001)
    cal = k.mesh(Q.tagged("page"))
    ring, cross = lit("ring", RED, 1.0), lit("ring_x", RED, 0.8)
    mark = Kit().tube([(0.24 + 0.050 * math.cos(t), -0.014, -0.14 + 0.055 * math.sin(t)) for t in (TAU * i / 40 for i in range(41))], 0.0085, ring, n=8).mesh(Q.tagged("ringm"))
    rnd = R.rng(31)
    for f in range(5):
        for c in range(3):
            if second and (c, f) in ((0, 0), (1, 4)):
                continue
            p = Vector(spot(c, f, (0.15, 0.35, -0.05)[(c + f) % 3], 4.12)) + Vector((0, 0, 1.72))
            Q.put(f"page{c}{f}", cal, at=p)
            Q.put(f"mark{c}{f}", mark, at=p)
            x = Kit()
            for i in range(7 * 3 if not second else 3 + int(rnd.uniform(3, 24))):
                q = (-0.24 + 0.08 * (i % 7), -0.012, 0.09 - 0.115 * (i // 7))
                x.tube([(q[0] - 0.026, q[1], q[2] + 0.034), (q[0] + 0.026, q[1], q[2] - 0.034)], 0.0045, cross, n=4).tube([(q[0] + 0.026, q[1], q[2] + 0.034), (q[0] - 0.026, q[1], q[2] - 0.034)], 0.0045, cross, n=4)
            x.ob(f"x{c}{f}").location = p
    glowing(S, ring, lambda g: 0.7 + (0 if second else 22 * ramp(g, hit - 2, hit + 3) * (1 - 0.72 * ramp(g, hit + 6, hit + 26)) * (1 - 0.9 * ramp(g, dim, dim + 16))))
    k, mat_, rub, st = Kit(), col("mat_teal", (0.05, 0.20, 0.21), rough=0.85), col("rubber_blk", (0.02, 0.02, 0.022), rough=0.7), col("steel", (0.50, 0.50, 0.505), rough=0.30, metal=1.0)
    for c, f, x, y in ((1, 1, 0.20, 0.85), (1, 4, 0.15, 0.80)):
        k.box((1.95, 0.66, 0.012), Vector(spot(c, f, x, y)) + Vector((0, 0, 0.004)), mat_, 0.004)
    o, w = Vector(spot(2, 2, 0.35, 1.2)), math.radians(-62)
    mx = Matrix.Translation(o) @ turn(0, 0, w)
    k.box((0.62, 1.55, 0.10), (0, 0, -0.045), rub, 0.02, mx=mx).box((0.05, 0.05, 1.05), (-0.29, -0.70, 0.52), st, 0.01, mx=mx).box((0.05, 0.05, 1.05), (0.29, -0.70, 0.52), st, 0.01, mx=mx).box((0.62, 0.10, 0.22), (0, -0.72, 1.10), rub, 0.02, mx=mx)
    k.ob("mats")
    lamps = [ob for ob in bpy.data.objects if ob.type == "LIGHT" and ob.location.y > 1.0 and ob.location.y < 2.4 and ob.location.z > 2 and abs(ob.location.x) < 7]
    keep = {1, 7, 11}
    for i, ob in enumerate(sorted(lamps, key=lambda o: (round(o.location.z), o.location.x))):
        e0, s = ob.data.energy * (1.7 if second else 1.45), rnd.uniform(0, 14)
        if second:
            ob.data.energy = e0
            continue

        def e(g, e0=e0, s=s, i=i):                                                 # đèn chập chờn rồi tắt gần hết: hai mươi mốt ngày chưa đủ
            if i in keep:
                return e0
            t = g - dim - s
            blink = 0.35 + 0.65 * (0.5 + 0.5 * math.sin(t * 1.9 + s)) if 0 < t < 11 else 1.0
            return e0 * (blink if t < 11 else 1 - 0.90 * ramp(t, 11, 16))
        S.value(ob.data, "energy", e)
    return a


def tower(S, second=False):
    base_z, width = 0.55, 4.2
    todo, spot = people_(S, base_z, width, second)
    return todo, spot


def block(S):
    """C04: toà nhà mở mặt tiền lúc chạng vạng; vòng tròn đỏ cùng loé rồi đèn các phòng yếu dần."""
    todo, spot = tower(S)
    if S.ghost:
        return
    places.apartment_block(S, "evening", people=False)
    rooms(S, todo, spot, False)


def block2(S):
    """C11: cậu sinh viên với cốc nước ngày 18; vụt lên qua bốn mùa; anh gập bụng trên tầng cao nhất."""
    a, eig, days, two, hund = (T(S, "C11", w) for w in (0.0, "eighteen", "days", "two", "hundred"))
    todo, spot = tower(S, True)
    at = Vector(spot(0, 0, 1.25, 1.72))
    P = lambda x, y, z: at + Vector((x, y, z))
    go = lambda g: ramp(g, eig - 26, eig - 6) * (1 - ramp(g, eig + 24, eig + 44))
    cup0, cup1 = P(-0.52, -0.12, 0.815), P(-0.245, -0.012, 1.158)
    cup = lambda g: cup0.lerp(cup1, go(g)) + Vector((-0.05, 0, 0.03)) * math.sin(math.pi * go(g))
    m = moves.stand("relaxed", seed=2, at=tuple(at), yaw=-90, pose=moves.seat_pose(0.47, look=(0.25, -0.75, 0.78)))
    m = drink(m, "stu", S, cup).but("L", **moves.hand_on(lambda _g: P(-0.42, 0.20, 0.79), "L", had=(-0.2, -0.97, -0.1), hap=(0, -0.05, -1), root=m["root"], body=m.pose, curl=0.15))
    S.person("stu", look={"build": "man", "hairdo": "curly", "hair": "#1c120d", "skin": "#9a6644", "top": "tee:#d9a23a", "bottom": "joggers:#39415a", "shoes": "socks:#e6dfcf", "glasses": True}, keys=[(0, {"look": (0.10, -0.62, 0.80), **feel("focus", 0.5)}, 0), (eig - 24, {"look": (0.5, -2.2, 1.2), **feel("calm", brow=0.2)}, 12), (eig + 26, {**feel("calm", smile=0.65, squint=0.25), "look": (0.9, -1.5, 1.05)}, 12)], **m)
    top = Vector(spot(1, 4, 0.55, 0.80))
    h = sit_up(two - 40, 1, tuple(top), -72, period=52, stay=two - 12)
    h = moves.gesture(h, "wipe", two - 10, 9, "R", up=9, back=11)
    S.person("hero", look={"build": "man", "hairdo": "short", "hair": "#2b1c13", "skin": "#c98f6b", "beard": "stubble", "top": "tee:#4f7d74", "bottom": "shorts:#6a6f7c", "shoes": "runners"}, keys=[(0, {"look": (0, -1.5, 1.2), **feel("strain", 0.9)}, 0), (two - 6, {**feel("tired", 0.7), "look": (0.35, -2.0, 0.75)}, 9), (hund + 4, {**feel("calm", smile=1.0, squint=0.45, brow=0.25), "look": (0.75, -1.6, 0.85)}, 10)], **h)
    S.track("top", lambda _g: top + Vector((0, 0, 0.72)))
    S.track("stu", lambda _g: P(-0.12, 0, 1.18))
    if S.ghost:
        return
    places.apartment_block(S, "evening", people=False)
    rooms(S, todo, spot, True)
    cal = Q.calendar(S, crossed=18, name="cal18")
    cal.root.location = Vector(spot(0, 0, 0.20, 4.10)) + Vector((0, 0, 1.95))
    cal.root.scale = (1.7,) * 3
    cal = Q.calendar(S, crossed=34, name="cal254")
    cal.root.location = Vector(spot(1, 4, 0.55, 4.10)) + Vector((0, 0, 1.95))
    cal.root.scale = (1.7,) * 3
    k = Kit().lathe([(0, 0), (0.031, 0), (0.037, 0.120), (0.0355, 0.120), (0.029, 0.006)], clear("tumbler", 0.32), n=36)
    S.move(k.ob("tumbler"), lambda g: Matrix.Translation(cup(g)) @ turn(0, math.radians(-38) * ramp(go(g), 0.75, 1.0), 0) @ Matrix.Translation((0, 0, -0.055)))
    level = lambda g: 0.088 - 0.045 * ramp(g, eig - 4, eig + 26)                   # mực nước nằm ngang trong hệ thế giới: đĩa nước nghiêng ngược lại cốc
    w = Kit().lathe([(0, 0), (0.0325, 0), (0.0325, 0.001), (0, 0.001)], clear("water_top", 0.55, (0.62, 0.82, 0.90)), n=30).ob("water_top")
    body = Kit().lathe([(0, 0.0), (0.0290, 0.0), (0.0325, 0.080), (0, 0.080)], clear("water", 0.50, (0.40, 0.68, 0.82)), n=30).ob("water_in")
    tilt = lambda g: math.radians(-38) * ramp(go(g), 0.75, 1.0)
    S.move(body, lambda g: Matrix.Translation(cup(g)) @ turn(0, tilt(g), 0) @ Matrix.Translation((0, 0, -0.049)) @ Matrix.Diagonal((1, 1, max(0.15, level(g) / 0.080 - 0.06 - 0.30 * abs(tilt(g))), 1)), scale=True)
    S.move(w, lambda g: Matrix.Translation(cup(g)) @ turn(0, tilt(g), 0) @ Matrix.Translation((0, 0, -0.049 + level(g) - 0.005 - 0.024 * abs(tilt(g)))) @ turn(0, -tilt(g), 0) @ Matrix.Diagonal((1 / max(0.6, math.cos(tilt(g))) ** 0.5, 1, 1, 1)), scale=True)
    book = Q.book((0.10, 0.16, 0.30), "text_book")
    book.root.location, book.root.rotation_mode, book.root.rotation_euler = P(-0.62, 0.16, 0.775), "XYZ", (0, 0, -1.45)
    season(S)
    for p, at_, e, c, s in ((P(-0.75, -0.75, 1.75), P(-0.1, 0, 1.15), 10, (1.0, 0.86, 0.70), 0.5), (top + Vector((-0.8, -1.1, 1.5)), top + Vector((0, 0, 0.7)), 16, (1.0, 0.86, 0.70), 0.6)):
        R.area(p, at_, e, c, s).visible_camera = False


def season(S):
    """Mỗi tầng một mùa: tuyết, hoa, lá xanh, lá cam trong bồn cây trước mép sàn, và thứ rơi trong không khí."""
    k, pot = Kit(), col("planter", (0.20, 0.12, 0.06), rough=0.8)
    falls = ((0.030, (0.80, 0.86, 0.95), 0.6), (0.026, (0.85, 0.42, 0.50), 0.25), (0.016, (0.30, 0.55, 0.12), 0.15), (0.034, (0.80, 0.26, 0.03), 0.25))
    for f, name in enumerate(("snowy", "spring", "summer", "autumn")):
        z = 0.55 + 2.9 * f
        for j, x in enumerate((-2.55, 2.55)):
            k.box((0.80, 0.42, 0.42), (x, -0.42, z + 0.05), pot, 0.015)
            places.trees(S, f"t{name}{j}", [(x, -0.42, z + 0.22, 0.17)], kind="birch" if name in ("spring", "autumn") else "oak", season=name, variants=1, leaves=5000)
        r, c, g = falls[f]
        places.stream(S, f"fall{f}", col(f"fall{f}", c, glow=g, rough=0.8), (9.0, 2.2, 2.9), 150, (0.25, 0.05, -0.55), "flake", r, 0.25, seed=40 + f, center=(0, -1.6, z + 1.35))
    k.ob("pots")


STAGES = {"office": office, "block": block, "block2": block2}
__all__ = ["STAGES"]
