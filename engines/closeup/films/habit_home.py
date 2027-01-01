"""D-057 — phim "thói quen": các buổi sáng trong bếp của Mia (C01, C02, C05, C06, C12–C15). Dùng qua habit.py."""
import math
import random

import bpy
import moves
import numpy as np
import places
import props as Q
import rig as R
import wardrobe
from habit_beast import (
    BOW,
    FPS,
    LIE,
    MAY,
    MIA,
    SIT,
    SIZE,
    STAND,
    TAU,
    J,
    T,
    basis,
    dog,
    dog_face,
    feel,
    fingers,
    fist,
    glowing,
    lit,
    ramp,
    st,
)
from mathutils import Matrix, Vector
from props import Kit, col, grain

# ================================================================ bếp của Mia
CAL = Vector((2.690, -1.95, 1.80))                                                 # lỗ đinh treo lịch trên tường phải, mặt lịch hướng −x
HANG = Matrix.Translation(CAL) @ Matrix.Rotation(-math.pi / 2, 4, "Z")
INK = (0.56, 0.012, 0.010)


def cell(i, dx=0.0, dz=0.0, out=0.004):
    """Tâm ô thứ i trên lịch (toạ độ thế giới), lệch dx, dz mét trong mặt giấy, cách giấy `out`."""
    return HANG @ Vector((0.039 * (i % 7 - 3) + dx, -0.0036 - out, -0.196 - 0.039 * (i // 7 + 0.5) + dz))


def local(at, yaw, p):
    return tuple(moves.place(at, yaw, SIZE).inverted() @ Vector(p))


def sole():
    return wardrobe.lift(MIA)


def room(S, time, season, crossed, circle=20, gap=None, star=True):
    """Bếp + tờ lịch của Mia: ngôi sao nhỏ trong vòng tròn đỏ, vụn bút chì."""
    k_ = places.kitchen(S, time, season)
    c = Q.calendar(S, crossed=crossed, circle=circle, name="cal")
    c.root.location, c.root.rotation_quaternion = CAL, HANG.to_quaternion()
    ink = col("star_ink", (0.80, 0.42, 0.02), rough=0.5)
    if star:
        q, n = c.cell(circle), 10
        pts = [q + Vector((0.0068 * (1 if i % 2 else 0.42) * math.sin(TAU * i / n), -0.0011, -0.0068 * (1 if i % 2 else 0.42) * math.cos(TAU * i / n))) for i in range(n + 1)]
        Kit().tube(pts, 0.00085, ink, n=5).ob("cal_star", c.root)
    if gap is not None:
        for ob in c.marks[gap]:
            bpy.data.objects.remove(ob)
        q, blue = c.cell(gap), col("pen_blue", (0.015, 0.05, 0.22), rough=0.5)
        f = lambda *ps: [q + Vector((a, -0.0011, b)) for a, b in ps]
        Kit().tube(f((-0.009, -0.008), (0.009, -0.0078), (0.0092, 0.004), (-0.0088, 0.0042), (-0.009, -0.0083)), 0.0007, blue, n=5).tube(f((-0.0035, 0.004), (-0.0033, 0.0075), (0.0033, 0.0076), (0.0036, 0.004)), 0.0007, blue, n=5).tube(
            f((-0.0052, -0.008), (-0.0050, 0.004)), 0.0005, blue, n=5).tube(f((0.0050, -0.008), (0.0052, 0.004)), 0.0005, blue, n=5).ob("cal_case", c.root)
    k, rnd = Kit(), random.Random(3)                                               # vụn chì đỏ dính trên giấy
    for _ in range(60):
        i = rnd.randrange(8, 21)
        p = c.cell(i) + Vector((rnd.uniform(-0.02, 0.02), -0.0006, rnd.uniform(-0.02, 0.02)))
        k.ball(p, rnd.uniform(0.00025, 0.0006), col("dust_red", INK, rough=0.9), 6)
    k.ob("cal_dust", c.root)
    k_.cal = c
    return k_


def pencil(name="pencil", color=INK):
    """Bút sáp chì đỏ sáu cạnh 16 cm. Gốc: đầu bút, thân bút về +z."""
    k, m = Kit(), col("pencil_paint", color, rough=0.32, coat=0.5)
    k.lathe([(0.0004, 0), (0.0019, 0.0055), (0.0019, 0.0056)], col("pencil_lead", tuple(c * 0.8 for c in color), rough=0.5), n=12).lathe([(0.0019, 0.0056), (0.0042, 0.021)], grain("pencil_wood", (0.45, 0.27, 0.13), (0.62, 0.42, 0.22), scale=300, bump=0.1), n=12)
    k.lathe([(0.0042, 0.021), (0.0043, 0.150)], m, n=6, smooth=False).lathe([(0.0044, 0.150), (0.0044, 0.160), (0, 0.161)], col("pencil_cap", (0.75, 0.68, 0.5), rough=0.4), n=12)
    root = Q.empty(name)
    k.ob(f"{name}_b", root)
    return root


SHAFT = Vector((-0.70, -0.55, -0.06)).normalized()                                 # hướng thân bút khi viết lên tường phải


def draw(i, f0, n=24):
    """Đầu bút vạch dấu × ở ô i: hai nét, giữa hai nét nhấc bút. Trả về (đầu bút(g), số ô đã gạch(g))."""
    a, b, c, d = cell(i, 0.0135, 0.0135, 0.0008), cell(i, -0.0135, -0.013, 0.0008), cell(i, -0.0135, 0.0135, 0.0008), cell(i, 0.0135, -0.013, 0.0008)
    far = cell(i, 0.03, -0.045, 0.055)
    lift_ = lambda p: p + Vector((-0.012, 0, 0))
    path = moves.through([(f0 - 14, {"p": far}), (f0 - 2, {"p": lift_(a)}), (f0, {"p": a}), (f0 + n * 0.42, {"p": b}), (f0 + n * 0.50, {"p": lift_((b + c) / 2)}), (f0 + n * 0.58, {"p": c}), (f0 + n, {"p": d}), (f0 + n + 5, {"p": lift_(d)}), (f0 + n + 16, {"p": far})])
    done = lambda g: i + 0.5 * st((g - f0) / (n * 0.42)) + 0.5 * st((g - f0 - n * 0.58) / (n * 0.42))
    return lambda g: Vector(path(g)["p"]), done


def tip_wrist(target, had, hap, q="R", bend=0.0):
    """Cổ tay (hệ người, cỡ 1) để đầu ngón trỏ duỗi thẳng chạm đúng `target`."""
    d, p = Vector(had).normalized(), Vector(hap).normalized()
    p = (p - d * p.dot(d)).normalized()
    s = d.cross(p) * (1 if q == "R" else -1)
    return Vector(target) - d * 0.171 - s * 0.018 - p * 0.012


def reach_tip(m, q, target, had, hap, w=None, curl=0.10, down=(0, 0, -1), out=0.4):
    """Đầu ngón trỏ tay q chạm target(g) (thế giới)."""
    root = m["root"]
    return m.but(q, **moves.hand_on(lambda g: root(g) @ tip_wrist(root(g).inverted() @ Vector(target(g)), had, hap, q), q, had=had, hap=hap, root=root, body=m.pose, curl=curl, hold=False, w=w, down=down, out=out))


WRITE = {"had": (0.30, -0.82, 0.48), "hap": (0.75, -0.02, -0.52)}


def at_calendar(S, m, tip, w=None):
    """Tay phải cầm bút viết: đầu bút ở tip(g)."""
    m = m.but("R", **moves.hand_on(lambda g: tip(g) + SHAFT * 0.052, "R", root=m["root"], body=m.pose, curl=0.62, w=w, out=0.55, **WRITE))
    return m


def held_pencil(S, who, tip, w=None):
    """Bút theo tay: khi viết thì đầu bút đúng điểm, khi buông tay thì nằm trong nắm tay."""
    ob = pencil()

    def fn(g):
        u = w(g) if w else 1.0
        z = SHAFT
        x = z.orthogonal().normalized()
        a = basis(tip(g), x, z.cross(x), z)
        if u >= 1:
            return a
        b = fist(S, who, "R", g) @ Matrix.Rotation(math.pi / 2, 4, "Y") @ Matrix.Translation((0, 0, -0.05))
        return Matrix.LocRotScale(b.translation.lerp(a.translation, u), b.to_quaternion().slerp(a.to_quaternion(), u), None)
    S.move(ob, fn)
    return ob


# ---------------------------------------------------------------- C01: nửa đường của một lần ngồi xuống
SPOT_, YAW_ = (-0.42, -0.62, 0), 42


def floor_shot(S, f0, look, keys, clothes, time, season, crossed, easy, watch_up=True, down=42, up=30):
    """Góc sàn nhà ngang mũi chó: khung đầu và khung cuối phim."""
    m = moves.lift("air", f0, 1, down=down, up=up, effort=0.0 if easy else 1.0, at=SPOT_, yaw=YAW_, size=SIZE, sole=sole(), face="calm" if easy else "strain")
    if not easy:                                                                   # đùi run khi giữ nửa chừng
        m = m.plus({"+pel": lambda g: (m.depth(g), (0.0030 * math.sin(g * 2.1), 0.0012 * math.sin(g * 2.7), 0.0026 * math.sin(g * 2.45 + 1)))})
    S.person("mia", look=clothes, keys=[(0, {"look": local(SPOT_, YAW_, look)}, 0), *keys], **m)
    biscuit = dog(S, (0.57, -1.60, 0), -80, [(0, LIE)], watch=lambda g: S.joint("mia", "eyes", g))
    if S.ghost:
        return None
    k_ = room(S, time, season, crossed)
    dog_face(biscuit)
    rug(S, (0.25, -1.62))
    return k_


def rug(S, at, w=1.7, d=1.05):
    """Thảm len dệt sọc có tua, chỗ nằm của chó."""
    k = Kit()
    a, b = Q.fabric("rug_a", (0.40, 0.355, 0.29), 260), Q.fabric("rug_b", (0.115, 0.150, 0.165), 260)
    n = 34
    g = [[(at[0] - w / 2 + w * i / n, at[1] - d / 2 + d * j / 14, 0.009 + 0.0012 * math.sin(i * 1.7 + j)) for j in range(15)] for i in range(n + 1)]
    k.grid(g, lambda _c, i, _j: b if i % 11 in (3, 4, 8) else a)
    k.box((w, d, 0.006), (at[0], at[1], 0.004), a, 0.002)
    for i in range(70):
        for s in (-1, 1):
            y = at[1] - d / 2 + d * (i + 0.5) / 70
            k.tube([(at[0] + s * w / 2, y, 0.008), (at[0] + s * (w / 2 + 0.03), y + 0.004 * math.sin(i * 2.3), 0.005), (at[0] + s * (w / 2 + 0.055), y + 0.006 * math.sin(i * 1.3), 0.003)], 0.0022, a, n=4)
    return k.ob("rug")


def k_squat(S):
    up = T(S, "C01", "habit")
    floor_shot(S, up - 90, (2.69, -1.95, 1.55), [(0, feel("strain", 0.8, grin=0.15), 0), (up - 4, feel("pain", 0.9, grin=0.2, jaw=0.0, lift=0.1), 8), (up + 14, feel("tired", 0.9, jaw=0.1), 10)], MIA, "dawn", "winter", 19, False, up=34)


def k_cal(S):
    """Trước tờ lịch: vạch dấu × rồi gõ ngón tay vào ngày 21."""
    f0, tap = T(S, "C01", "really") - 4, T(S, "C02", "twenty-one")
    at, yaw = (2.17, -1.88, 0), 90
    tip, done = draw(19, f0, 24)
    m = moves.stand("tired", seed=4, at=at, yaw=yaw, size=SIZE, sole=sole(), look=local(at, yaw, cell(19)))
    hit = moves.through([(tap - 16, {"d": 0.09}), (tap + 3, {"d": 0.0}), (tap + 6, {"d": 0.0}), (tap + 11, {"d": 0.022}), (tap + 15, {"d": 0.0}), (tap + 40, {"d": 0.0})])
    poke = lambda g: cell(20, 0.0, -0.002, 0.0035) + Vector((-1, 0, -0.35)) * float(hit(g)["d"][0])
    write = at_calendar(S, m, tip)
    if S.film[-1] > tap - 25:
        write = reach_tip(m, "R", poke, (0.10, -0.86, 0.50), (0.10, -0.50, -0.86), w=lambda g: ramp(g, tap - 26, tap - 6), out=0.5)
    S.person("mia", look=MIA, keys=[(0, feel("tired", 0.5), 0), (f0, feel("focus", 0.7), 6), (f0 + 26, feel("calm", smile=0.35, shut=0.2), 8), (tap - 30, {"look": local(at, yaw, cell(20))}, 8), (tap - 8, feel("curious", 0.8, smile=0.45), 8), (tap + 10, {**feel("calm"), "smile": 0.8, "brow": 0.45, "squint": 0.15}, 10)], **write)
    if S.ghost:
        return
    room(S, "dawn", "winter", done if S.film[0] < tap - 60 else 20)
    if S.film[-1] > tap - 25:
        fingers(S, "mia", "R", lambda _g: {0: 0.7, 1: 0.10, 2: 0.80, 3: 0.92, 4: 0.95})
    else:
        fingers(S, "mia", "R", lambda _g: {0: 0.9, 1: 0.55, 2: 0.66, 3: 0.85, 4: 0.92})
        held_pencil(S, "mia", tip)
    R.area((2.05, -2.70, 1.95), (2.55, -1.95, 1.45), 9, (1.0, 0.80, 0.58), 0.7).visible_camera = False
    Q.steam(S, (1.18, 2.36, 1.12), 0.5, 0.07, strength=0.8, name="kettle_steam")


# ---------------------------------------------------------------- C05: sáng ngày 22
GLUM = {"tilt": 0.55, "sad": 0.40, "shut": 0.22, "knit": 0.15}
SMILE = {"smile": 0.75, "squint": 0.30, "brow": 0.20}


def whole(m):
    """chain() có lúc trả giá trị rỗng cho kênh mà một động tác không điều khiển; thay bằng "không điều khiển" để nối thêm cử chỉ được."""
    def safe(k, fn):
        def run(f):
            w, x = fn(f)
            return (0.0, m["base"].get(k.lstrip("+"), (0, 0, -1))) if x is None else (w, x)
        return run
    return m.but(**{k: safe(k, fn) for k, fn in m["drive"].items()})


def lamp(at, look, power, size=0.8, color=(1.0, 0.80, 0.58)):
    R.area(at, look, power, color, size).visible_camera = False


def k_low(S):
    """Trước tờ lịch, vai chùng: ô đỏ đã qua, ô kế tiếp còn trống."""
    f0, at, yaw = T(S, "C05"), (2.12, -1.86, 0), 90
    sigh = lambda g: ramp(g, f0 + 14, f0 + 30) - 0.5 * ramp(g, f0 + 34, f0 + 50)
    m = moves.stand("tired", seed=9, at=at, yaw=yaw, size=SIZE, sole=sole(), look=local(at, yaw, cell(21)), pose="STAND_RELAXED")
    m = m.plus({"+ch": lambda g: (1.0, (7 + 5 * sigh(g), 0, 0)), "+sp": lambda g: (1.0, (4 + 2 * sigh(g), 0, 0)), "+headr": lambda g: (1.0, (3 * sigh(g), 0, 3))})
    S.person("mia", look=MIA, keys=[(0, {**feel("calm"), **GLUM}, 0), (f0 + 26, {"look": local(at, yaw, (2.72, -2.52, 0.82)), "shut": 0.35}, 10)], **m)
    if S.ghost:
        return
    room(S, "dawn", "winter", 21)
    lamp((2.45, -2.95, 1.75), (2.2, -1.9, 1.4), 7)


def k_hard(S):
    """Lần ngồi xuống chậm nhất, một tay vịn mép đảo bếp."""
    f0, at = T(S, "C05", "still"), (0.60, -1.72, 0)
    m = moves.lift("air", f0 - 44, 1, down=62, up=40, effort=1.0, at=at, yaw=0, size=SIZE, sole=sole(), face="strain")
    m = m.plus({"+pel": lambda g: (m.depth(g), (0.0034 * math.sin(g * 2.2), 0, 0.0028 * math.sin(g * 2.6)))})
    m = m.but("L", **moves.hand_on(lambda g: Vector((1.275, -1.455, 0.915)), "L", had=(0.86, 0.42, -0.10), hap=(0.0, -0.20, -1.0), root=m["root"], body=m.pose, curl=0.45, out=0.9))
    S.person("mia", look=MIA, keys=[(0, {"look": local(at, 0, (0.3, -4.0, 0.9)), **feel("pain", 0.8, grin=0.15, jaw=0.0, lift=0.1)}, 0)], **m)
    b = dog(S, (-0.55, -1.15, 0), 40, [(0, LIE)], watch=lambda g: S.joint("mia", "eyes", g))
    if S.ghost:
        return
    room(S, "dawn", "winter", 21)
    dog_face(b)
    lamp((-0.3, -3.3, 1.9), (0.6, -1.8, 0.9), 26, 1.1)


def k_dog(S, inside=False):
    """Chó đặt cằm lên gối Mia; C06: chị ngẩng lên, nhắm mắt, máy chui vào trán."""
    f0, f1, at, yaw = T(S, "C05", "youre"), T(S, "C06"), Vector((-0.55, -1.0, 0)), 90
    b = dog(S, (0.235, -1.10, 0), -90, [(f0 - 6, {**SIT, "A": (0, -0.12, 0.72), "C": (0, 0.035, 0.345)}), (f0 + 13, SIT), (f0 + 17, {**SIT, "A": (0, -0.235, 0.575)})], watch=lambda _g: Vector((-0.40, -1.02, 1.22)), wag=11)
    pet = lambda g: b.at("head", g) @ Vector((0.012, -0.285 + 0.035 * math.sin(g / 30 * 5.2), 0.758))
    m = moves.stand("relaxed", seed=6, at=at, yaw=yaw, size=SIZE, sole=sole(), pose=moves.bases(sole())["KNEEL"])
    m = m.but("L", **moves.hand_on(pet, "L", had=(-0.30, -0.93, -0.22), hap=(0.05, 0.22, -0.97), root=m["root"], body=m.pose, curl=0.28, w=lambda g: ramp(g, f0 + 8, f0 + 24)))
    m = m.but("R", **moves.hand_on(lambda _g: Vector((-0.34, -1.135, 0.555)), "R", had=(0.25, -0.96, -0.12), hap=(0.0, -0.12, -0.99), root=m["root"], body=m.pose, curl=0.25))
    puff = lambda g: math.exp(-((g - f0 - 26) / 7) ** 2) + 0.6 * math.exp(-((g - f0 - 38) / 5) ** 2)
    m = m.plus({"+ch": lambda g: (1.0, (6 + 4 * puff(g), 0, 0)), "+sp": lambda g: (1.0, (5 + 2 * puff(g), 0, 0))})
    look = {**MIA}
    if inside:
        a = S.l("C06")
        look["xray"] = {"at": "head", "r": 0.17, "amount": [(a + 5, 0.0), (a + 21, 1.0)], "show": ["brain"], "brain": [(a, 0.05), (a + 24, 0.35)]}
    keys = [(0, {"look": local(tuple(at), yaw, (-0.12, -1.10, 0.62)), **feel("calm"), **GLUM}, 0), (f0 + 14, {**feel("calm"), **SMILE, "tilt": 0.30}, 9)]
    if inside:
        keys += [(f1 - 12, {"look": (0.15, -3.0, 1.35)}, 12), (f1 + 1, {"shut": 0.85, "smile": 0.35, "squint": 0.1, "tilt": 0.1}, 8)]
    S.person("mia", look=look, keys=keys, **m)
    if S.ghost:
        return
    room(S, "dawn", "winter", 21)
    dog_face(b, 0.5)
    lamp((0.55, -2.35, 1.75), (-0.35, -1.05, 1.0), 20, 0.9)
    lamp((0.3, 0.6, 1.9), (-0.4, -1.0, 1.0), 16, 0.7, (0.62, 0.74, 1.0))


def k_mind(S):
    k_dog(S, True)


# ---------------------------------------------------------------- C12: mùa xuân, ngày 66
def page(S, name, crossed, lift):
    """Một tờ lịch cuốn lên theo gió: lift(khung phim) = góc cuốn ở mép dưới (rad)."""
    c = Q.calendar(None, crossed=crossed, name=name, paper=(0.80, 0.785, 0.74))
    me = Q.fuse(c.root, name)
    ob = Q.put(name, me)
    n = len(me.vertices)
    co = np.empty(n * 3, np.float32)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3).astype(float)
    ob.shape_key_add(name="Basis")
    t, h = np.clip((-0.016 - co[:, 2]) / 0.42, 0, 1.05), 0.42
    steps = (0.7, 1.4, 2.1, 2.8)
    for i, a in enumerate(steps):
        s = np.linspace(0, 1.05, 80)
        th = a * s ** 1.25
        y, z = -np.concatenate([[0], np.cumsum(np.sin((th[1:] + th[:-1]) / 2)) * (s[1] - s[0])]) * h, -np.concatenate([[0], np.cumsum(np.cos((th[1:] + th[:-1]) / 2)) * (s[1] - s[0])]) * h
        q, off = np.interp(t, s, th), co[:, 1]
        new = np.c_[co[:, 0], np.interp(t, s, y) + off * np.cos(q), -0.016 + np.interp(t, s, z) - off * np.sin(q)]
        new = np.where((t > 0)[:, None], new, co)
        kb = ob.shape_key_add(name=f"k{i}")
        kb.data.foreach_set("co", new.astype(np.float32).ravel())
        S.value(kb, "value", lambda g, i=i: max(0.0, 1 - abs(max(0.0, lift(g)) / 0.7 - (i + 1))))
    ob.location, ob.rotation_euler = CAL, HANG.to_euler()
    return ob


def k_pages(S):
    """Cửa sổ mở, gió xuân lật ba tháng dấu gạch."""
    f0 = T(S, "C12")
    if S.ghost:
        return
    places.kitchen(S, "day", "spring")
    a = page(S, "month3", 7, lambda g: 0.10 + 0.06 * math.sin(g * 0.35))
    a.location.x += 0.002
    b = page(S, "month2", 28, lambda g: 0.45 + 1.15 * ramp(g, f0 + 6, f0 + 26) + 0.20 * math.sin(g * 0.42 + 1))
    b.location.x -= 0.002
    c = page(S, "month1", 31, lambda g: 1.05 + 1.35 * ramp(g, f0 - 4, f0 + 16) + 0.22 * math.sin(g * 0.50))
    c.location.x -= 0.005
    places.big_plant("palm", (2.30, -2.95, 0), 1.75, 21, 7, S=S)
    lamp((1.2, -3.2, 2.1), (2.69, -1.95, 1.55), 30, 1.0, (1.0, 0.93, 0.82))


def k_easy(S):
    """Vừa đọc tin nhắn vừa ngồi xuống, đứng dậy rồi mới nhận ra."""
    f0, at, yaw = T(S, "C12", "took"), (0.05, -0.75, 0), 8
    m0 = moves.lift("air", f0 - 48, 1, down=30, up=22, effort=0.0, at=at, yaw=yaw, size=SIZE, sole=sole(), face="calm")
    m = moves.carry(m0, "phone", "R", look=False)
    away, inv = Vector((0.35, -2.6, 1.42)), moves.place(at, yaw, SIZE).inverted()
    m = m.but(look=lambda g: (1.0, (inv @ m.held(g).translation).lerp(away, ramp(g, f0 + 20, f0 + 27))))
    m = m.but("L", **{k: v for k, v in moves.gesture(m, "hip", f0 + 20, 400, "L")["drive"].items() if k[-1] == "L" and k[:2] != "ft"})
    S.person("mia", look=MAY, keys=[(0, feel("calm", smile=0.15), 0), (f0 + 13, {**feel("calm"), "brow": 1.0, "shut": -0.10, "smile": 0.35, "jaw": 0.10}, 5), (f0 + 21, {"brow": 0.50, "smile": 1.0, "jaw": 0.0, "squint": 0.30}, 8)], **m)
    b = dog(S, (1.02, -1.62, 0), -40, [(0, LIE)], watch=lambda g: S.joint("mia", "eyes", g), wag=8)
    if S.ghost:
        return
    places.kitchen(S, "day", "spring")
    dog_face(b, 0.4)
    ph = Q.phone()
    S.move(ph.root, m.held)
    rug(S, (0.95, -1.62))
    places.big_plant("palm", (-1.95, -1.05, 0), 1.80, 21, 7, S=S)
    lamp((0.5, -3.2, 1.9), (0, -0.8, 1.2), 34, 1.2, (1.0, 0.93, 0.84))


# ---------------------------------------------------------------- C13, C14: cà phê là hiệu lệnh
SPOUT, BUTTON, TRAY = Vector((-1.28, 2.225, 1.125)), Vector((-1.243, 2.136, 1.275)), 0.977
AT_MACHINE = (-1.13, 1.47, 0)


def mug(S, fill, name="mug", color=(0.62, 0.22, 0.09)):
    """Cốc sứ men đất 9,5 cm, mực cà phê dâng theo fill(khung) 0..1. Gốc: đáy cốc, quai hướng −x."""
    por, raw, cof = R.solid(Q.tagged(f"{name}_glaze"), color, rough=0.25, coat=0.8, noise=0.06, scale=70), col("mug_foot", (0.45, 0.33, 0.22), rough=0.8), col("coffee_in", (0.060, 0.022, 0.008), rough=0.06, coat=1.0)
    k = Kit().lathe([(0, 0.0), (0.034, 0.0), (0.037, 0.004), (0.039, 0.010)], raw, n=48).lathe([(0.039, 0.010), (0.0425, 0.030), (0.0430, 0.092), (0.0415, 0.095), (0.0395, 0.092), (0.0390, 0.030), (0.034, 0.010), (0, 0.008)], por, n=48)
    k.tube([(-0.041, 0, 0.078), (-0.064, 0, 0.080), (-0.074, 0, 0.054), (-0.062, 0, 0.028), (-0.040, 0, 0.026)], 0.0058, por, n=12, res=6)
    root = Q.empty(name)
    k.ob(f"{name}_b", root)
    disc = Kit().lathe([(1.0, 0), (0.97, 0.0004), (0, 0.0004)], cof, n=40).lathe([(0.999, 0.0005), (0.90, 0.0009)], col("crema", (0.42, 0.20, 0.07), rough=0.5), n=40).ob(f"{name}_level", root)
    S.move(disc, lambda g: Matrix.Translation((0, 0, 0.012 + 0.064 * fill(g))) @ Matrix.Diagonal((0.0390, 0.0390, 1, 1)), scale=True)
    return root


def pour(S, on, fill):
    """Hai tia cà phê mảnh từ vòi xuống cốc: on(khung) 0..1 = độ dày tia; lúc mới bật là từng giọt rơi theo g."""
    cof = col("coffee_thread", (0.085, 0.030, 0.010), rough=0.08, coat=1.0)
    for s in (-1, 1):
        top = SPOUT + Vector((s * 0.016, 0, 0))
        ob = Kit().lathe([(1, 0), (0.82, -0.5), (0.70, -1)], cof, n=12).ob(f"thread{s}")
        S.move(ob, lambda g, top=top, s=s: Matrix.Translation(top) @ Matrix.Diagonal((max(1e-4, 0.0022 * on(g) * (1 + 0.12 * math.sin(g * 1.9 + s))), max(1e-4, 0.0022 * on(g)), max(1e-4, (top.z - TRAY - 0.012 - 0.064 * fill(g)) * min(1.0, on(g) * 30)), 1)), scale=True)


def drops(S, times, fill):
    cof = col("coffee_thread", (0.085, 0.030, 0.010), rough=0.08, coat=1.0)
    for i, f in enumerate(times):
        ob = Kit().ball((0, 0, 0), 0.0038, cof, 14).ob(f"drop{i}")

        def fn(g, f=f, i=i):
            t = (g - f) / FPS
            z = SPOUT.z - 0.006 - 4.905 * max(0.0, t) ** 2
            low = TRAY + 0.012 + 0.064 * fill(g)
            k = ramp(g, f - 8, f) if z > low else 1e-4
            return Matrix.Translation((SPOUT.x + 0.016 * (-1) ** i, SPOUT.y, max(z, low))) @ Matrix.Diagonal((k, k, k * (1 + min(0.8, 6 * max(0.0, t))), 1))
        S.move(ob, fn, scale=True)


def led(S, on):
    """Vòng đèn quanh nút bấm của máy pha."""
    m = lit("led_ring", (1.0, 0.62, 0.22), 1.0)
    Kit().tube([BUTTON + Vector((0.0145 * math.cos(a), 0.0055, 0.0145 * math.sin(a))) for a in np.linspace(0, TAU, 33)], 0.0014, m, n=6).ob("led_ring")
    glowing(S, m, lambda g: 0.3 + 14 * on(g))


def presser(f0, seed=5, back=None):
    """Đứng trước máy pha, ngón trỏ phải bấm nút lúc f0; back = khung rút tay về."""
    m = moves.stand("relaxed", seed=seed, at=AT_MACHINE, yaw=180, size=SIZE, sole=sole(), look=local(AT_MACHINE, 180, BUTTON))
    m = m.plus({"+sp": lambda _g: (1.0, (5, 0, 0)), "+ch": lambda _g: (1.0, (5, 0, 0))})
    hit = moves.through([(f0 - 14, {"d": 0.050}), (f0, {"d": -0.002}), (f0 + 4, {"d": -0.002}), (f0 + 11, {"d": 0.022})])
    w = (lambda g: 1 - ramp(g, back, back + 13)) if back else None
    return reach_tip(m, "R", lambda g: BUTTON + Vector((0.0, -1.0, 0.1)) * float(hit(g)["d"][0]), (-0.06, -0.95, 0.10), (0.05, -0.12, -0.99), w=w)


def k_press(S):
    f0 = T(S, "C13", "so") + 6
    S.person("mia", look=MAY, keys=[(0, feel("calm", smile=0.2, shut=0.25), 0)], **presser(f0))
    if S.ghost:
        return
    places.kitchen(S, "morning", "spring")
    fingers(S, "mia", "R", lambda _g: {0: 0.7, 1: 0.08, 2: 0.75, 3: 0.88, 4: 0.92})
    fill = lambda g: 0.10 + 0.25 * ramp(g, f0 + 12, f0 + 60)
    mug(S, fill).location = (SPOUT.x, SPOUT.y, TRAY)
    led(S, lambda g: ramp(g, f0 - 1, f0 + 1))
    drops(S, [f0 + 6 + 4 * i for i in range(4)], fill)
    pour(S, lambda g: ramp(g, f0 + 22, f0 + 30), fill)
    Q.steam(S, (SPOUT.x, SPOUT.y, TRAY + 0.07), 0.30, 0.045, strength=0.9)
    lamp((-1.75, 1.75, 1.75), SPOUT, 5, 0.4)


def k_drip(S):
    """Nhìn từ sau máy pha qua làn hơi: giọt rơi, phía sau Mia ngồi xuống cùng nhịp."""
    f0 = T(S, "C13", "something")
    at, yaw = (0.55, 1.26, 0), -118
    m = moves.lift("air", f0 - 14, 2, down=17, up=14, rest=3, effort=0.0, at=at, yaw=yaw, size=SIZE, sole=sole(), face="calm")
    S.person("mia", look=MAY, keys=[(0, {"look": local(at, yaw, (-1.3, 2.3, 1.1)), **feel("calm", smile=0.4)}, 0)], **m)
    if S.ghost:
        return
    places.kitchen(S, "morning", "spring")
    fill = lambda g: 0.35 + 0.5 * ramp(g, f0 - 10, f0 + 55)
    mug(S, fill).location = (SPOUT.x, SPOUT.y, TRAY)
    led(S, lambda _g: 1.0)
    pour(S, lambda g: 0.55 + 0.45 * math.sin(g * 0.42), fill)
    drops(S, [m.reps[i][j] for i in range(2) for j in (0, 1)], fill)
    Q.steam(S, (SPOUT.x, SPOUT.y, TRAY + 0.09), 0.34, 0.055, strength=1.3)
    lamp((-1.72, 1.98, 1.36), (-1.28, 2.22, 1.02), 1.6, 0.25, (1.0, 0.86, 0.68))
    lamp((-0.35, 1.0, 1.9), (0.5, 1.3, 1.1), 16, 0.8, (1.0, 0.88, 0.70))


def k_wide(S):
    """Toàn cảnh ngang: lần cuối đứng lên với cốc đầy, chó già vươn vai bắt chước."""
    f0, at, yaw = T(S, "C13", "like"), (0.18, -0.35, 0), -82
    m = moves.lift("air", f0 - 40, 1, down=22, up=34, effort=0.0, at=at, yaw=yaw, size=SIZE, sole=sole(), face="calm")
    m = moves.carry(m, "cup", "R")
    S.person("mia", look=MAY, keys=[(0, {"look": local(at, yaw, (-1.4, -1.0, 0.6)), **feel("calm", smile=0.5)}, 0), (f0 + 20, {"look": local(at, yaw, (-0.9, -1.2, 0.45)), **feel("calm"), **SMILE}, 9)], **m)
    b = dog(S, (-0.28, -1.12, 0), -96, [(f0 - 4, STAND), (f0 + 14, BOW), (f0 + 30, {**BOW, "H": (0, 0.30, 0.462), "C": (0, -0.005, 0.248)}), (f0 + 52, STAND)], wag=14)
    if S.ghost:
        return
    places.kitchen(S, "morning", "spring")
    dog_face(b, 0.7)
    cup = mug(S, lambda _g: 0.92)
    S.move(cup, m.held)
    Q.steam(S, (0, 0, 0.09), 0.26, 0.045, parent=cup, strength=0.9)
    lamp((-1.2, -3.2, 1.8), (0, -0.6, 0.9), 26, 1.2, (1.0, 0.90, 0.74))


CORE = Vector((0, -0.062, 1.545))                                                  # lõi sâu giữa hai bán cầu, toạ độ dáng đứng


def k_spark(S):
    """Bấm nút: tia ấm chạy từ ngón tay lên cánh tay vào lõi trong đầu; gối đã chùng trước khi mắt mở hẳn."""
    f0, sig = T(S, "C14", "that") + 4, T(S, "C14", "start")
    a = presser(f0, back=f0 + 26)
    b = moves.lift("air", sig - 18, 1, down=30, up=26, effort=0.0, at=AT_MACHINE, yaw=180, size=SIZE, sole=sole(), face="calm")
    m = whole(moves.chain(a, (sig - 3, b, 7)))
    edge = Vector((-1.62, 1.975, 0.925))
    m = m.but("L", **moves.hand_on(lambda _g: edge, "L", had=(0.25, -0.95, -0.08), hap=(0, -0.1, -1), root=m["root"], body=m.pose, curl=0.4, out=0.6))
    l0, ls = S.l("C14", "that") + 4, S.l("C14", "start")
    glass = {"at": "head", "r": 0.17, "amount": [(l0 + 16, 0.0), (l0 + 30, 1.0), (ls + 11, 1.0), (ls + 19, 0.0)], "show": ["brain"], "brain": [(l0, 0.0), (ls - 2, 0.03), (ls + 2, 0.5), (ls + 14, 0.1)]}
    S.person("mia", look={**MAY, "xray": glass}, keys=[(0, {"look": local(AT_MACHINE, 180, BUTTON), **feel("calm", shut=0.35)}, 0), (sig + 9, {"look": (-0.42, -1.5, 1.55), **feel("calm"), "brow": 0.9, "shut": 0.0}, 6), (sig + 17, {**feel("joy", 1.0), "smile": 1.0}, 7)], **m)
    way = [("handR", J["haR"], 0.028), ("handR", J["wrR"], 0.036), ("foreR", J["elR"], 0.055), ("armR", J["shR"] + Vector((0, 0, 0.02)), 0.065), ("neck", Vector((-0.02, -0.055, 1.42)), 0.050), ("head", CORE, 0.0)]
    side = Vector((0.75, 0.10, 0.65)).normalized()                                 # phía máy quay: tia chạy trên mặt áo

    def path(g):
        u = min(4.999, max(0.0, (g - f0 - 1) / (sig - f0 - 1) * 5))
        i = int(u)
        p = [S.bone("mia", n, g) @ q + side * o for n, q, o in way[i:i + 2]]
        return p[0].lerp(p[1], u - i)
    S.track("spark", path)
    if S.ghost:
        return
    places.kitchen(S, "morning", "spring")
    fingers(S, "mia", "R", lambda g: dict.fromkeys(range(5), 0.25) if g > f0 + 34 else {0: 0.7, 1: 0.08, 2: 0.75, 3: 0.88, 4: 0.92})
    mug(S, lambda g: 0.12).location = (SPOUT.x, SPOUT.y, TRAY)
    led(S, lambda g: ramp(g, f0 - 1, f0 + 1))
    drops(S, [f0 + 7 + 5 * i for i in range(12)], lambda _g: 0.12)
    hot = lit("spark", (1.0, 0.45, 0.10), 34)
    for i in range(40):                                                            # tia và đuôi sáng nhỏ dần
        ob = Kit().ball((0, 0, 0), 0.0078 * (1 - i / 44), hot, 12).ob(f"spark{i}")
        S.move(ob, lambda g, i=i: Matrix.Translation(path(g - 0.17 * i)) @ Matrix.Scale(max(1e-4, ramp(g, f0, f0 + 2) * (1 - ramp(g, sig + 1, sig + 5))), 4), scale=True)
        ob.visible_shadow = False
    core = lit("core", (1.0, 0.42, 0.09), 1.0)
    kit = Kit()
    for s in (-1, 1):
        kit.ball((s * 0.013, 0, 0), 1.0, core, 20, (0.0105, 0.021, 0.014))
    ob = kit.ob("core")
    S.move(ob, lambda g: S.bone("mia", "head", g) @ Matrix.Translation(CORE) @ Matrix.Scale(1 + 0.25 * math.exp(-((g - sig - 2) / 4) ** 2), 4), scale=True)
    glowing(S, core, lambda g: 0.4 + 22 * math.exp(-max(0.0, g - sig) / 9) * ramp(g, sig - 2, sig + 1))
    ob.visible_shadow = False
    lamp((-0.55, 2.2, 1.9), (-1.13, 1.5, 1.4), 7, 0.6, (1.0, 0.86, 0.66))


# ---------------------------------------------------------------- C15: lỡ một ngày vẫn đi tiếp
def k_gap(S):
    rub, on = T(S, "C15", "miss"), T(S, "C15", "keep")
    at, yaw = (2.17, -1.86, 0), 90
    tip, done = draw(24, on + 3, 20)
    m = at_calendar(S, moves.stand("relaxed", seed=12, at=at, yaw=yaw, size=SIZE, sole=sole(), look=local(at, yaw, cell(23))), tip, w=lambda g: ramp(g, on - 14, on - 2))
    m = reach_tip(m, "L", lambda g: cell(23, 0.008 * math.sin((g - rub) * 0.42), -0.012 + 0.006 * math.sin((g - rub) * 0.42 + 1), 0.0035) + Vector((-0.05, 0.03, -0.03)) * (1 - ramp(g, rub - 14, rub - 3) + ramp(g, on - 8, on + 4) * 2.2), (-0.12, -0.86, 0.50), (-0.10, -0.50, -0.86),
                  w=lambda g: ramp(g, rub - 26, rub - 10) * (1 - ramp(g, on - 4, on + 12)), out=0.5)
    S.person("mia", look=MAY, keys=[(0, {**feel("calm"), "sad": 0.35, "tilt": 0.45}, 0), (on - 8, {"look": local(at, yaw, cell(24)), **feel("focus", 0.5)}, 7), (on + 16, {**feel("calm"), **SMILE}, 8)], **m)
    if S.ghost:
        return
    room(S, "morning", "spring", done, gap=23)
    fingers(S, "mia", "L", lambda _g: {0: 0.7, 1: 0.10, 2: 0.80, 3: 0.92, 4: 0.95})
    held_pencil(S, "mia", tip, w=lambda g: ramp(g, on - 14, on - 2))
    lamp((2.35, -3.0, 1.9), (2.5, -1.95, 1.5), 9, 0.7, (1.0, 0.90, 0.74))


def k_end(S):
    f0 = T(S, "C15", "back")
    k_ = floor_shot(S, f0 - 14, (2.69, -1.95, 1.55), [(0, feel("calm", smile=0.5), 0), (f0 - 10, {"headr": (0, 9, 0)}, 5), (f0 - 5, {"headr": (0, -8, 0)}, 5), (f0 + 1, {"headr": (0, 0, 0), **feel("calm"), **SMILE}, 6)], MAY, "morning", "spring", 25, True, down=34, up=26)
    if k_:
        lamp((-0.9, -2.9, 1.8), (-0.4, -0.7, 1.1), 24, 1.0, (1.0, 0.90, 0.76))


STAGES = {f.__name__: f for f in (k_squat, k_cal, k_low, k_hard, k_dog, k_mind, k_pages, k_easy, k_press, k_drip, k_wide, k_spark, k_gap, k_end)}
