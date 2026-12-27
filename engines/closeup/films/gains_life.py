"""D-057 — phim gains, đời sống quanh Tess: phòng ngủ, cầu thang, ga-ra, xe hơi, và các phòng đo lực (1979, 1992, 2004)."""
import math
from types import SimpleNamespace as NS

import figure as F
import gains_kit as GK
import inside
import moves
import moves_core as MC
import numpy as np
import places
import props as Q
import rig as R
import wardrobe
from gains_kit import FPS, OLD_KG, TAU, along, bell, cooler, glass, key_light, lifter, mood, muscles, st, turn
from mathutils import Matrix, Vector
from props import Kit, col, grain

J = F.J


def grip_at(S, who, q, g):
    """Khung nắm tay của người đã dựng: gốc giữa lòng bàn tay, z hướng ngược lòng bàn tay, y dọc bàn tay."""
    m = S.bone(who, f"hand{q}", g)
    m3 = m.to_3x3()
    d, p = (m3 @ (J[f"ha{q}"] - J[f"wr{q}"])).normalized(), m3 @ wardrobe.F.FRONT
    p = (p - d * p.dot(d)).normalized()
    t = d.cross(p) * (1 if q == "R" else -1)
    at = m @ J[f"wr{q}"] + d * 0.090 + p * 0.032
    return Matrix.Translation(at) @ Matrix((t, (-p).cross(t), -p)).transposed().to_4x4()


# ================================================================ C03, C11: phòng ngủ
def basket(name="basket"):
    """Giỏ đồ giặt mây tre, khăn nhô lên."""
    k, w = Kit(), grain("wicker", (0.30, 0.19, 0.10), (0.52, 0.37, 0.21), scale=70, axis=(1, 1, 0.25), bump=0.9, dist=0.004, rough=0.8)
    k.lathe([(0, 0.0), (0.17, 0.0), (0.215, 0.26), (0.222, 0.27), (0.215, 0.275), (0.205, 0.26)], w, n=36)
    for i, c in enumerate(((0.62, 0.60, 0.55), (0.16, 0.26, 0.34), (0.60, 0.32, 0.22))):
        k.ball((0.07 * math.cos(i * 2.1), 0.07 * math.sin(i * 2.1), 0.25 + 0.02 * i), 0.115, Q.fabric(f"laundry{i}", c, 200), 18, (1, 0.9, 0.55))
    return k.ob(name)


def c03(S):
    """Gồng tay trước gương, so với ảnh cũ trên điện thoại; nụ cười tắt, tay buông, thổi lọn tóc."""
    f0, noth, ch = S.f("C03", 0), S.f("C03", "nothings"), S.f("C03", "changed")
    at = (1.18, 1.02, 0)
    m = moves.stand("curious", seed=3, at=at, yaw=180, size=0.94, look=(0, -2.4, 1.45))
    m = moves.gesture(m, "flex", f0 - 20, noth - f0 + 16, "R", up=14, back=18)
    m = moves.carry(m, "phone", "L", look=False)
    inv = m["root"](0).inverted()
    glass_ = tuple(inv @ Vector((1.32, 2.42, 1.50)))
    side = tuple(inv @ Vector((1.60, 2.42, 1.42)))
    S.person("tess", look=GK.TESS, keys=[(-5, {**mood("calm", smile=0.55, brow=0.35), "look": glass_}, 1), (f0 + 20, {"look": side, **mood("curious", 0.7)}, 8), (noth - 5, {**mood("doubt", 0.9), "look": glass_}, 8), (ch - 4, {**mood("doubt", 0.6, sad=0.55, smile=-0.35), "headr": (7, 0, 0), "look": tuple(inv @ Vector((1.25, 2.3, 1.15)))}, 11),
                                          (ch + 14, {**mood("tired", 0.5, sad=0.35, jaw=0.06), "headr": (-3, 0, 4)}, 8)], size=0.94, **m)
    w = moves.walk(0.95, frm=(2.05, -1.30), to=(1.30, -3.95), start=noth - 14)
    w = moves.carry(w, "box")
    S.person("mia", look={"build": "woman", "skin": "#8a5a3c", "hair": "#17100c", "hairdo": "curly", "top": "sweater:#b08a4a", "bottom": "joggers:#3a4150", "shoes": "socks"}, extra=True, **w)
    if S.ghost:
        return
    places.bedroom(S, "morning")
    b = basket()
    S.move(b, lambda g: w.held(g))
    ph = Q.phone(True)
    S.move(ph.root, m.held)
    key_light((0.55, 1.95, 1.95), (1.18, 1.02, 1.42), 11)


def ribbon(length, bend, w=0.019, name="tape"):
    """Dải thước dây vải vàng cong hình chữ S, vạch chia đen, không số. Gốc giữa dải, dài theo x."""
    k = Kit()
    n = 44
    xs = np.linspace(-length / 2, length / 2, n)
    z = [bend * math.sin(x / length * TAU * 1.1) for x in xs]
    k.grid([[(x, q * w / 2, b) for q in (-1, 1)] for x, b in zip(xs, z, strict=True)], col("tape_yellow", (0.86, 0.62, 0.10), rough=0.55))
    for i in range(1, n - 1):
        k.box((0.0011, w * (0.55 if i % 5 else 0.95), 0.0003), (xs[i], w * (0.22 if i % 5 else 0.0), z[i] + 0.0006), col("tape_mark", (0.02, 0.02, 0.02), rough=0.6))
    k.box((0.012, w * 1.1, 0.0022), (xs[-1], 0, z[-1]), col("tape_tip", (0.7, 0.7, 0.68), rough=0.3, metal=1.0), 0.0005)
    ob = k.ob(name)
    ob.modifiers.new("thick", "SOLIDIFY").thickness = 0.0007
    return ob


def band(S, who, bone, at, axis, r, w=0.018, name="band", m=None, squeeze=None):
    """Vòng thước dây quấn quanh một đoạn chi, bám theo xương. at, axis theo dáng đứng gốc."""
    k = Kit()
    k.lathe([(1.0, -w / 2), (1.0, w / 2)], m or col("tape_yellow", (0.86, 0.62, 0.10), rough=0.55), n=40)
    for i in range(30):
        a = TAU * i / 30
        k.box((0.004, 0.022, w * (0.5 if i % 5 else 0.95)), (1.004 * math.cos(a), 1.004 * math.sin(a), 0), col("tape_mark", (0.02, 0.02, 0.02), rough=0.6), 0, (0, 0, a))
    ob = k.ob(name)
    face = Vector(axis).to_track_quat("Z", "Y").to_matrix().to_4x4()
    S.move(ob, lambda g: S.bone(who, bone, g) @ Matrix.Translation(at) @ face @ Matrix.Diagonal((r * (squeeze(g) if squeeze else 1), r * (squeeze(g) if squeeze else 1), 1, 1)), scale=True)
    return ob


def c11(S):
    """Đêm, nằm ê ẩm trên giường, xoa bắp tay; đầu thước dây tuột tay rơi xuống mặt."""
    f0, gr, yet = S.f("C11", 0), S.f("C11", "growing"), S.f("C11", "yet")
    lie = MC.bases(MC.SHOE)["LIE"]
    put = MC.place((-0.92, 1.26, 0.555), 0.0, 0.94)
    m = moves.stand("lying", seed=4, pose=lie, arms=False, look=(0.15, 0.35, 2.4))
    m["root"] = lambda _f: put
    rub = Vector((-0.235, 0.375, 0.185))
    up = Vector((0.215, 0.610, 0.480))
    w = lambda f: st((f - gr + 14) / 14)
    spot = lambda f: put @ (rub + Vector((0.0, 0.040 * math.sin(f / 4.2), 0.004 * math.sin(f / 2.1)))).lerp(up, w(f))
    mix = lambda a, b: (lambda f: tuple(Vector(a).lerp(Vector(b), w(f))))
    m = m.but("L", **moves.hand_on(spot, "L", had=mix((-0.95, 0.22, -0.16), (-0.55, 0.45, 0.70)), hap=mix((-0.10, 0.0, -0.99), (-0.35, 0.55, -0.60)), root=m["root"], body=m.pose, curl=lambda f: 0.30 + 0.45 * w(f) - 0.50 * st((f - yet + 3) / 4), out=0.8))
    S.person("tess", look={**GK.TESS, "top": "longsleeve:#5b6f86", "bottom": "joggers:#4a4c55", "shoes": "socks"}, size=0.94, **m,
             keys=[(-5, {**mood("pain", 0.55), "look": (-0.15, 0.30, 1.0)}, 1), (gr - 12, {**mood("doubt", 0.8), "look": (0.03, 0.55, 0.60)}, 8), (yet + 4, {**mood("tired", 0.4, shut=1.0, knit=0.6), "look": (0.03, 0.60, 1.5)}, 4), (yet + 13, {**mood("doubt", 0.7, sad=0.4), "look": (0.4, 0.4, 1.6)}, 6)])
    S.track("face", lambda _g: put @ Vector((0.0, 0.66, 0.24)))
    S.track("arm", lambda _g: put @ rub)
    if S.ghost:
        return
    places.bedroom(S, "night")
    band(S, "tess", "armR", (-0.196, -0.075, 1.165), (0.20, 0.0, 0.98), 0.062, name="loop")
    t = ribbon(0.34, 0.020)
    lay = put @ Vector((0.205, 0.640, 0.165))
    hang = lambda f: spot(f) + Vector((-0.02, 0.0, -0.165))

    def fall(f):
        a = Matrix.Translation(hang(min(f, yet))) @ turn(0.1, math.pi / 2, 0.4)
        if f <= yet:
            return a
        d = 0.5 * 9.81 * ((f - yet) / FPS) ** 2
        z = max(lay.z, a.translation.z - d)
        k = st((f - yet) / 7)
        p = a.translation.lerp(lay, k)
        return Matrix.Translation((p.x, p.y, z)) @ (a.to_quaternion().slerp(turn(-0.12, 0, 0.5).to_quaternion(), k)).to_matrix().to_4x4()
    S.move(t, fall)
    key_light((-0.10, 1.35, 1.35), tuple(put @ Vector((0, 0.6, 0.2))), 9, (1.0, 0.74, 0.50), 0.35)
    _ = f0


# ================================================================ C14: cầu thang, bốn túi đồ
def shopping(kind=0, name="bag"):
    """Túi vải đi chợ, quai buông từ gốc (z = 0 là chỗ tay nắm); đồ ăn nhô lên miệng túi."""
    k = Kit()
    cloth = Q.fabric(f"tote{kind % 3}", ((0.60, 0.53, 0.40), (0.14, 0.24, 0.20), (0.55, 0.28, 0.16))[kind % 3], 500)
    a, b, h, top = 0.155, 0.085, 0.33, -0.27
    th = np.linspace(0, TAU, 41)
    rows = []
    for u in np.linspace(0, 1, 12):
        f = 0.86 + 0.16 * math.sin(math.pi * min(1, u * 1.15 + 0.12)) if u > 0 else 0.80
        rows.append([(a * f * Q._sq(math.cos(t), 3.2) * (1 + 0.02 * math.sin(5 * t + 7 * u)), b * f * Q._sq(math.sin(t), 3.2) * (1 + 0.05 * math.sin(4 * t + 9 * u)), top - h + h * u + 0.010 * math.cos(2 * t) * u) for t in th])
    k.grid(rows, cloth).grid([[(0.8 * a * r * math.cos(t), 0.8 * b * r * math.sin(t), top - h) for t in th] for r in (0, 1.0)], cloth)
    for s in (-1, 1):
        k.tube([(-0.075, s * 0.070, top - 0.05), (-0.070, s * 0.060, top + 0.05), (-0.030, s * 0.016, -0.018), (0, s * 0.006, 0.0), (0.030, s * 0.016, -0.018), (0.070, s * 0.060, top + 0.05), (0.075, s * 0.070, top - 0.05)], 0.0085, cloth, n=8, res=5)
    leaf, z = col("leaf_fresh", (0.05, 0.17, 0.03), rough=0.5), top
    if kind == 0:                                                                   # hộp sữa và dứa
        k.box((0.075, 0.075, 0.21), (-0.075, 0, z - 0.02), col("milk", (0.78, 0.80, 0.82), rough=0.35), 0.004, (0, 0.05, 0)).box((0.076, 0.012, 0.030), (-0.073, 0, z + 0.10), col("milk_blue", (0.05, 0.22, 0.45), rough=0.35), 0.002)
        k.ball((0.07, 0, z - 0.005), 0.068, grain("pine", (0.30, 0.16, 0.03), (0.62, 0.40, 0.08), scale=34, bump=1.2, dist=0.008, rough=0.7), 22, (1, 1, 1.35))
        for i in range(16):
            t, r = i * 2.4, 0.012 + 0.0022 * i
            k.tube([(0.07 + 0.012 * math.cos(t), 0.012 * math.sin(t), z + 0.075), (0.07 + r * 1.1 * math.cos(t), r * 1.1 * math.sin(t), z + 0.13), (0.07 + r * 2.1 * math.cos(t), r * 2.1 * math.sin(t), z + 0.175 - 0.002 * i)], 0.007, leaf, n=5, radii=[1, 1, 0.1], res=3)
    elif kind == 1:                                                                 # bánh mì dài, cần tây
        for q in (-1, 1):
            k.tube([(0.03 * q - 0.05, 0.012 * q, z - 0.12), (0.05 * q - 0.05, 0.02 * q, z + 0.16)], 0.027, grain("crust", (0.42, 0.20, 0.06), (0.74, 0.47, 0.20), scale=22, bump=0.8, dist=0.004, rough=0.75), n=14, radii=[1, 0.72])
        for i in range(9):
            t = i * 0.9
            k.tube([(0.07, 0, z - 0.10), (0.07 + 0.022 * math.cos(t), 0.022 * math.sin(t), z + 0.05), (0.07 + 0.055 * math.cos(t), 0.05 * math.sin(t), z + 0.13)], 0.007, leaf, n=6, res=3)
    else:                                                                           # cam, hộp trứng
        for i in range(6):
            k.ball((-0.05 + 0.05 * (i % 3), -0.024 + 0.048 * (i // 3), z - 0.012 + 0.014 * (i % 2)), 0.036, grain("orange", (0.62, 0.20, 0.01), (0.84, 0.34, 0.03), scale=180, bump=0.3, dist=0.0008, rough=0.45), 18)
    return k.ob(name)


def c14(S):
    """Bốn túi đồ một lượt: vai trĩu, bước chắc; bạn cùng nhà kéo một túi, đứng thở phía dưới. Cuối câu Tess nhận ra mình không hề hụt hơi."""
    f0, bef, sl, end = S.f("C14", 0), S.f("C14", "before"), S.f("C14", "sleeves"), S.f("C14", 1)
    m = moves.stairs(15, 0.175, 0.27, up=True, frm=(0.02, 0.215, 0), yaw=180, arms="hold", at_f=f0 - 75, cadence=88)
    body = m.pose

    def arms(f, q):
        x = 1 if q == "L" else -1
        c = MC.trunk(body(f))[2]
        return MC.arm_fk(c, q, flex=3 + 3.0 * math.sin(f / FPS * TAU * 88 / 120 + (0 if x > 0 else math.pi)), abd=15, elbow=15, inward=3, pro=6, wrist=2)
    drive = {}
    for q in "RL":
        drive |= {k: (lambda f, k=k, q=q: (1.0, arms(f, q)[k])) for k in arms(f0, q)}
        drive[f"curl{q}"] = lambda _f: (1.0, 0.96)
    m = m.but(**drive).plus({"+pel": lambda f: (1.0, (0, 0, -0.008))})
    ahead = lambda g, y, z: m["root"](g) @ Vector((0, y, z))
    here = lambda g: m["root"](g) @ Vector(m.pose(g)["pel"])
    look = lambda f, d: tuple(m["root"](f).inverted() @ (here(f) + d))
    S.person("tess", look={**GK.TESS, "bottom": "jeans:#33455c"}, **m, keys=[(-5, {**mood("focus", 0.5), "look": look(f0, Vector((0, 3, 1.1)))}, 1), (bef - 4, {**mood("curious", 0.8, brow=0.6), "look": look(bef + 10, Vector((0.55, 1.50, 0.42)))}, 9), (sl + 4, {**mood("joy", 0.60, brow=0.65, skew=0.0), "look": look(end, Vector((0.35, 1.9, 0.80)))}, 9)])
    p = moves.pant(f0 - 60, 200, at=(0.10, 0.30, 0), yaw=180, rest=False)
    S.person("mia", look={"build": "woman", "skin": "#8a5a3c", "hair": "#17100c", "hairdo": "curly", "top": "sweater:#b08a4a", "bottom": "joggers:#3a4150", "shoes": "sneakers:#d9d5cb"}, extra=True, **p)
    S.track("sleeve", lambda g: here(g) + Vector((0.27, 0.03, 0.33)))
    S.track("tess", here)
    if S.ghost:
        return
    places.stairs_home(S, "day")
    for i, (q, side) in enumerate((("R", -1), ("R", 1), ("L", -1), ("L", 1))):
        b = shopping(i if i < 3 else 1, f"bag{i}")
        ph = 0.8 * i
        S.move(b, lambda g, q=q, side=side, ph=ph: Matrix.Translation(grip_at(S, "tess", q, g).translation + Vector((0, 0.006 * side, 0.0))) @ turn(0.16 * side + 0.05 * math.sin(g / FPS * TAU * 88 / 60 + ph), 0.04 * math.sin(g / FPS * TAU * 88 / 120 + ph), 1.35 + 0.10 * side))
    b = shopping(2, "bag_mia")
    b.location, b.rotation_euler = (0.52, 0.02, 0.61), (0, 0, 0.4)
    k = lambda g: here(g) + Vector((0.5, 1.3, 0.95))
    li = key_light((0, 0, 0), (0, 0, -1), 16, size=0.5)
    S.move(li, lambda g: Matrix.Translation(k(g)) @ (here(g) + Vector((0, 0, 0.55)) - k(g)).to_track_quat("-Z", "Y").to_matrix().to_4x4())
    _ = ahead


# ================================================================ C15, C16: ga-ra
HOOD = {**GK.TESS, "top": "hoodie:#c98a3a", "bottom": "joggers:#2b3038"}


def chalk_kids(S):
    """Hai đứa trẻ ngồi xổm vẽ phấn ngoài sân xe."""
    for i, (x, y, yaw, c, h) in enumerate(((-0.95, 5.6, 40, "#d25a3c", "#3a2414"), (0.62, 6.5, -60, "#3f8fb0", "#1a120c"))):
        m = moves.stand("curious", seed=11 + i, at=(x, y, -0.02), yaw=yaw, size=0.66, pose="CROUCH", look=(0.1, -0.5, 0.1))
        root = m["root"]
        m = m.but("R", **moves.hand_on(lambda f, r=root, i=i: r(f) @ Vector((-0.10 + 0.09 * math.sin(f / 5 + i), -0.46 + 0.05 * math.sin(f / 8), 0.05)), "R", had=(0.1, -0.6, -0.75), hap=(0.2, 0.6, -0.5), root=root, body=m.pose, curl=0.7))
        S.person(f"kid{i}", look={"build": "kid", "skin": "#d8a583", "hair": h, "top": f"tee:{c}", "bottom": "shorts:#3a4658", "shoes": "sneakers:#e8e4dc"}, extra=True, **m)


def chalk(at=(-0.2, 5.6)):
    """Nét phấn trên sân: mặt trời, ngôi nhà, ô nhảy lò cò."""
    k, cs = Kit(), [col(f"chalk{i}", c, rough=0.95, noise=0.5, scale=300) for i, c in enumerate(((0.80, 0.78, 0.70), (0.80, 0.45, 0.50), (0.42, 0.62, 0.80), (0.82, 0.70, 0.30)))]
    x, y, z = *at, -0.0145
    for i in range(6):
        for a, b in (((0, 0), (0.42, 0)), ((0.42, 0), (0.42, 0.42)), ((0.42, 0.42), (0, 0.42)), ((0, 0.42), (0, 0))):
            k.tube([(x + 0.55 + a[0] - 0.21 * (i % 2), y - 1.6 + 0.44 * i + a[1], z), (x + 0.55 + b[0] - 0.21 * (i % 2), y - 1.6 + 0.44 * i + b[1], z)], 0.011, cs[i % 3], n=5)
    k.tube([(x - 0.6 + 0.2 * math.cos(t), y - 0.5 + 0.2 * math.sin(t), z) for t in np.linspace(0, TAU, 24)], 0.011, cs[3], n=5)
    for i in range(9):
        t = TAU * i / 9
        k.tube([(x - 0.6 + 0.26 * math.cos(t), y - 0.5 + 0.26 * math.sin(t), z), (x - 0.6 + 0.38 * math.cos(t), y - 0.5 + 0.38 * math.sin(t), z)], 0.011, cs[3], n=5)
    ob = k.ob("chalk")
    ob.scale = (1, 1, 0.25)
    ob.location.z = z * 0.75
    return ob


def c15(S):
    """Ngồi ghế gỗ: tay trái đút sâu vào túi áo, chỉ tay phải nắm quả tạ nằm bên cạnh rồi nhấc lên khoe."""
    f0, st_, ner = S.f("C15", 0), S.f("C15", "starts"), S.f("C15", "nerves")
    at, seat = (0.0, 0.45, 0.0), 0.45
    pose = moves.seat_pose(seat, look=(0, -0.5, 0.9))
    m = moves.stand("seated", seed=5, at=at, size=0.94, pose=pose)
    put, grab = m["root"](0), f0 + 13
    low, high, pock = Vector((-0.335, 0.335, seat + 0.072)), put @ Vector((-0.185, -0.430, 0.985)), put @ Vector((0.075, -0.215, 0.735))
    dn, up = lambda f: st((f - f0 + 9) / 20), lambda f: st((f - st_ + 6) / 21)
    way = lambda a_, b_, k: tuple(Vector(a_).lerp(Vector(b_), k))

    def fist(f):                                                                    # giữa lòng bàn tay: hạ xuống cán tạ, giữ một nhịp, rồi nhấc theo cung ra trước
        k = up(f)
        return low + Vector((0, 0, 0.075 * (1 - dn(f)))) + (high - low) * k + Vector((-0.045, -0.040, 0.0)) * math.sin(math.pi * k) + Vector((0, 0, 0.004 * math.sin(f * 1.3) * k))
    had, hap = lambda f: way((0.02, -0.10, -1.0), (0.16, -0.80, 0.58), up(f)), lambda f: way((1.0, 0.0, 0.0), (0.45, 0.42, 0.78), up(f))

    def wrist(f):
        h, p = Vector(had(f)).normalized(), Vector(hap(f))
        return fist(f) + h * 0.010 - (p - h * p.dot(h)).normalized() * 0.030
    m = m.but("R", **moves.hand_on(wrist, "R", had=had, hap=hap, root=m["root"], body=m.pose, curl=lambda f: 0.30 + 0.64 * st((f - grab + 5) / 6)))
    m = m.but("L", **moves.hand_on(lambda f: pock + Vector((0, 0, 0.030 * (1 - st((f - f0 + 4) / 16)))), "L", had=(-0.90, 0.30, -0.35), hap=(-0.20, 0.95, 0.10), root=m["root"], body=m.pose, curl=0.5, out=0.8))
    S.person("tess", look=HOOD, size=0.94, **m, keys=[(-5, {**mood("curious", 0.8), "look": (-0.9, -0.9, 0.75)}, 1), (st_ - 2, {**mood("strain", 0.45), "look": (-0.7, -1.8, 1.05)}, 8), (ner - 2, {**mood("joy", 0.8, brow=0.45), "look": (-0.15, -3, 1.22), "headr": (0, 0, -5)}, 9)])
    S.track("bell15", lambda g: fist(g))
    chalk_kids(S)
    if S.ghost:
        return
    places.garage(S, "morning")
    GK.wood_bench((0, 0.48, 0), 0)
    d = Q.dumbbell(OLD_KG, "one")
    S.move(d.root, lambda g: grip_at(S, "tess", "R", max(g, grab)))
    chalk()
    key_light((-0.7, -1.3, 1.5), (0, 0.4, 1.1), 24, size=0.7)


def pocketed(m, at):
    """Tay trái nằm yên trong túi áo trước bụng."""
    return m.but("L", **moves.hand_on(lambda f: at(f), "L", had=(-0.92, 0.12, -0.36), hap=(-0.25, 0.95, 0.10), root=m["root"], body=m.pose, curl=0.5, out=0.8))


def c16(S):
    """Chỉ tay phải cuốn, hết lần này tới lần khác; vệt nắng quét qua sàn như nhiều ngày trôi."""
    f0, end = S.f("C16", 0), S.f("C16", "your", 2)
    e = lambda f: 0.43 - 0.43 * math.cos((f - f0 + 7) / 42 * TAU)
    m = lifter(e, heavy=0.6, shake=lambda f: 0.4, at=(0, 0.1, 0))
    m = pocketed(m, lambda f: m["root"](f) @ (MC.trunk(m.state(f))[2] @ Vector((0.070, -0.200, 1.000))))
    S.person("tess", look=HOOD, size=0.94, **m, keys=[(-5, {**mood("focus"), "look": (-0.3, -3, 1.42)}, 1), (f0 + 18, {**mood("strain", 0.6), "look": (-0.5, -3, 1.40)}, 9), (end - 8, {**mood("calm", smile=0.4), "look": (0, -3, 1.4)}, 8)])
    S.track("bell", lambda g: m.bell(g).translation)
    chalk_kids(S)
    if S.ghost:
        return
    places.garage(S, "morning")
    bell(S, m, OLD_KG)
    chalk()
    key_light((-0.6, -1.5, 1.6), (0, 0.1, 1.2), 18, size=0.7)
    li = R.area((0, 0, 0), (0, 0, -1), 95, (1.0, 0.80, 0.54), 0.25, size_y=1.6)
    li.visible_camera = False
    li.data.spread = math.radians(35)

    def day(g):
        u = ((g - f0) / 24.0) % 1.0
        p = Vector((-2.4 + 4.8 * u, 2.2, 2.3 + 0.35 * math.sin(math.pi * u)))
        return Matrix.Translation(p) @ (Vector((0.6 - 1.2 * u, -0.4, 0.2)) - p).to_track_quat("-Z", "Y").to_matrix().to_4x4()
    S.move(li, day)
    S.value(li.data, "energy", lambda g: 190 * math.sin(math.pi * (((g - f0) / 24.0) % 1.0)) ** 1.3)


def jar(name="jar"):
    """Lọ dầu bóng màu hổ phách, gốc ở đáy; nắp thiếc rời."""
    root = Q.empty(name)
    k = Kit()
    k.lathe([(0, 0.001), (0.040, 0.001), (0.0445, 0.008), (0.0445, 0.098), (0.036, 0.112), (0.034, 0.128), (0.0315, 0.128), (0.0335, 0.111), (0.0415, 0.097), (0.0415, 0.010), (0, 0.006)], col("varnish", (0.66, 0.30, 0.05), rough=0.22, coat=1.0, glow=0.10))
    k.ob(f"{name}_glass", root)
    lid = Kit().lathe([(0.0, 0.020), (0.030, 0.020), (0.0372, 0.0185), (0.0385, 0.016), (0.0385, 0.002), (0.0375, 0.0)], col("tin_lid", (0.62, 0.10, 0.05), rough=0.38, coat=0.5), n=56)
    for i in range(40):
        a = TAU * i / 40
        lid.box((0.0016, 0.0026, 0.012), (0.0388 * math.cos(a), 0.0388 * math.sin(a), 0.009), col("tin_lid", (0.62, 0.10, 0.05), rough=0.38, coat=0.5), 0.0005, (0, 0, a))
    return NS(root=root, lid=lid.ob(f"{name}_lid"), top=0.112)


def c16jar(S):
    """Lọ vít cứng đầu: bạn đã chịu thua; tay trái chưa từng tập vặn một cái là bật nắp."""
    left, st_, too = S.f("C16", "left"), S.f("C16", "stronger"), S.f("C16", "too")
    top, jat, pop = 0.93, Vector((0.0, -0.36, 0.93)), st_ + 5
    spin = lambda f: -0.10 * st((f - left + 2) / 14) - 0.95 * st((f - pop) / 7)
    rise = lambda f: 0.0 if f < pop else 0.085 * st((f - pop - 2) / 10)
    lid = lambda f: Matrix.Translation(jat + Vector((0.055 * st((f - pop - 4) / 12), -0.01 * st((f - pop - 4) / 12), 0.112 + rise(f)))) @ turn(0.25 * st((f - pop - 4) / 12), 0, spin(f) * 1.0)
    m = moves.stand("curious", seed=5, at=(0, 0, 0), size=0.94, look=(0, -0.4, 1.0), arms=False)
    push = lambda f: st((f - left + 4) / 12) * (1 - st((f - pop) / 4))
    m = m.plus({"+sp": lambda f: (1.0, (5 * push(f), 3 * push(f), 0)), "+ch": lambda f: (1.0, (4 * push(f), 0, 2.0 * math.sin(f / 1.7) * 0.25 * push(f)))})
    m = m.but("R", **moves.hand_on(lambda f: jat + Vector((-0.050, 0.012, 0.052)), "R", had=(0.62, -0.76, -0.16), hap=(0.90, 0.30, 0.0), root=m["root"], body=m.pose, curl=0.58))
    m = m.but("L", **moves.hand_on(lambda f: lid(f).translation + Vector((0.004, 0.0, 0.030)), "L", had=lambda f: tuple(turn(0, 0, 0.55 + 0.75 * spin(f)) @ Vector((-0.55, -0.80, -0.22))), hap=(-0.05, -0.12, -0.99), root=m["root"], body=m.pose, curl=0.55, out=0.9))
    S.person("tess", look=HOOD, size=0.94, **m, keys=[(-5, {**mood("focus"), "look": (0, -0.5, 0.95)}, 1), (left, {**mood("strain", 0.9), "look": (0.02, -0.45, 1.0)}, 8), (pop + 2, {**mood("surprise", 0.8), "look": (0.08, -0.45, 1.05)}, 4), (too, {**mood("joy", 0.9), "look": (0.5, -0.45, 1.36), "headr": (0, 0, 4)}, 7)])
    n = moves.stand("curious", seed=9, at=(0.56, 0.06, 0), yaw=-26, look=(-0.3, -0.5, 1.0))
    n = moves.gesture(n, "hip", 0, 9000, "L")
    S.person("leo", look={"build": "man", "skin": "#6b4028", "hair": "#120c08", "hairdo": "curly", "beard": "stubble", "top": "overshirt:#3f5a4a", "bottom": "jeans:#2a3342", "shoes": "sneakers:#d9d5cb"}, **n,
             keys=[(-5, {**mood("doubt", 0.8), "look": (-0.55, -0.45, 1.0)}, 1), (pop + 3, {**mood("surprise", 0.9), "look": (-0.70, -0.90, 1.32)}, 4), (too + 4, {**mood("joy", 0.8, brow=0.7), "look": (-0.90, -0.55, 1.45)}, 8)])
    S.track("lid", lambda g: lid(g).translation)
    chalk_kids(S)
    if S.ghost:
        return
    places.garage(S, "morning")
    k, oak, blk = Kit(), grain("bench_top", (0.24, 0.14, 0.07), (0.45, 0.30, 0.17), scale=9, axis=(0.4, 6, 6), bump=0.4, dist=0.002, rough=0.6), col("powder_black", (0.020, 0.021, 0.023), rough=0.42)
    k.box((1.75, 0.58, 0.05), (0.25, -0.44, top - 0.026), oak, 0.006).box((1.62, 0.03, 0.10), (0.25, -0.70, top - 0.10), oak, 0.004)
    for x in (-0.56, 1.06):
        for y in (-0.68, -0.20):
            k.box((0.05, 0.05, top - 0.05), (x, y, (top - 0.05) / 2), blk, 0.006)
    k.box((0.23, 0.13, 0.09), (0.72, -0.40, top + 0.045), col("tub_blue", (0.03, 0.10, 0.20), rough=0.45), 0.01)
    rnd = R.rng(2)
    for _ in range(14):
        k.lathe([(0, 0.004), (0.0042, 0.004), (0.0042, 0.001), (0.002, 0.0008), (0.002, -0.011)], col("zinc", (0.55, 0.55, 0.56), rough=0.35, metal=1.0), mx=Matrix.Translation((rnd.uniform(0.10, 0.42), rnd.uniform(-0.60, -0.36), top + 0.003)) @ turn(math.pi / 2, 0, rnd.uniform(0, 6)), n=8)
    k.ob("workbench")
    ham = Q.hammer("bench_hammer")
    ham.root.matrix_basis = Matrix.Translation((-0.36, -0.52, top + 0.018)) @ turn(0, math.pi / 2, 0.6)
    j = jar()
    j.root.location = jat
    S.move(j.lid, lid)
    chalk()
    key_light((-0.75, -1.5, 1.85), (0.15, -0.1, 1.25), 26, size=0.8)


# ================================================================ phòng đo lực
def dial(k, mx, r, m_face, m_mark, ticks=21, sweep=240):
    """Mặt đồng hồ tròn: vành, nền sáng, vạch, không số."""
    rim = col("dial_rim", (0.10, 0.10, 0.11), rough=0.3, metal=0.8)
    k.lathe([(0, 0.0), (r * 1.10, 0.0), (r * 1.12, -r * 0.12), (r * 1.06, -r * 0.16), (r * 1.0, -r * 0.08), (0, -r * 0.075)], rim, axis="Y", n=56, mx=mx)
    k.lathe([(0, -r * 0.080), (r * 0.99, -r * 0.080)], m_face, axis="Y", n=56, mx=mx)
    for i in range(ticks):
        a = math.radians(-sweep / 2 + sweep * i / (ticks - 1))
        ln = r * (0.17 if i % 5 == 0 else 0.09)
        c = r * 0.93 - ln / 2
        k.box((r * (0.020 if i % 5 == 0 else 0.011), 0.0004, ln), (c * math.sin(a), -r * 0.086, c * math.cos(a)), m_mark, 0, (0, a, 0), mx=mx)


def needle(S, base, r, value, color=(0.75, 0.05, 0.02), name="needle", y=-0.11, sweep=240, w=0.030):
    """Kim đồng hồ: value(g) 0..1; base(g) = Matrix của mặt đồng hồ."""
    k = Kit()
    k.tube([(0, 0, -r * 0.18), (0, 0, r * 0.84)], r * w, col(f"needle_{name}", color, rough=0.4), n=6, radii=[1.0, 0.35])
    k.lathe([(0, -r * 0.03), (r * 0.075, -r * 0.03), (r * 0.075, r * 0.02)], col("dial_rim", (0.10, 0.10, 0.11), rough=0.3, metal=0.8), axis="Y", n=20)
    ob = k.ob(name)
    S.move(ob, lambda g: base(g) @ Matrix.Translation((0, y * r, 0)) @ turn(0, math.radians(-sweep / 2 + sweep * value(g)), 0))
    return ob


def lab(S, era=1979, rain=0.0):
    """Phòng đo sức cơ ở góc trường đại học. 1979: ốp gỗ, gạch xanh ô-liu, máy có núm vặn · 1992: tường sáng, máy tính màn cong · 2004: yên tĩnh, thảm, ghế bành, cây."""
    places.begin(S, far=300.0, exposure={1979: 0.18, 1992: 0.12, 2004: 0.16}[era])
    places.outside(S, "garden", "day" if era != 1979 else "morning", 1, (0, 1))
    x0, x1, y0, y1, h = -3.0, 3.0, -4.2, 2.3, 2.9
    warm = {1979: (0.42, 0.33, 0.20), 1992: (0.52, 0.56, 0.57), 2004: (0.50, 0.50, 0.46)}[era]
    wal, wood = places.plaster(f"lab_wall{era}", warm), places.oak("lab_wood", (0.15, 0.080, 0.038), (0.30, 0.175, 0.085), "Z", 0.45)
    fl = {1979: lambda: places.tiles("lab_tiles79", (0.20, 0.205, 0.13), (0.09, 0.09, 0.06), (0.30, 0.30), 0.30, 0.0), 1992: lambda: places.tiles("lab_tiles92", (0.40, 0.42, 0.42), (0.24, 0.25, 0.25), (0.40, 0.40), 0.28, 0.0), 2004: lambda: places.planks("lab_oak", (0.24, 0.155, 0.09), (0.42, 0.295, 0.18))}[era]()
    places.shell(S, x0, x1, y0, y1, h, {"N": wal, "S": wal, "E": wal, "W": wal}, fl, windows=[("N", -1.55, 1.35, 0.95, 2.45, 3, 0)], doors=[("S", 1.2, 2.1, 2.1)], ceiling=col("lab_ceiling", (0.56, 0.56, 0.53), rough=0.8), skirting=col("lab_skirt", (0.12, 0.085, 0.05) if era == 1979 else (0.42, 0.42, 0.40), rough=0.5))
    k, cream = Kit(), col("case_cream", (0.60, 0.555, 0.44), rough=0.42)
    if era == 1979:                                                                 # ốp gỗ thấp, tủ sách, dao động ký
        for i in range(40):
            x = x0 + 0.075 + 0.15 * i
            k.box((0.143, 0.022, 0.92), (x, y1 - 0.012, 0.46), wood, 0.004)
        k.box((x1 - x0, 0.035, 0.05), (0, y1 - 0.018, 0.93), wood, 0.004)
    top, metal = (oak_top := wood if era == 1979 else col("lab_top", (0.55, 0.55, 0.53), rough=0.35)), col("lab_leg", (0.42, 0.42, 0.42), rough=0.35, metal=0.9)
    _ = oak_top
    k.box((2.5, 0.60, 0.04), (1.62, y1 - 0.36, 0.80), top, 0.006)
    for x in (0.48, 2.80):
        for y in (y1 - 0.62, y1 - 0.12):
            k.box((0.04, 0.04, 0.78), (x, y, 0.39), metal, 0.004)
    bx = 1.05                                                                       # máy trên bàn sau: thùng, màn hình tròn hoặc cong, núm
    scr = col(f"scope{era}", (0.02, 0.30, 0.14) if era == 1979 else (0.05, 0.16, 0.30), rough=0.2, glow=0.6)
    k.box((0.42, 0.44, 0.34), (bx, y1 - 0.34, 0.99), cream, 0.012).box((0.39, 0.006, 0.31), (bx, y1 - 0.562, 0.99), col("panel", (0.16, 0.165, 0.17), rough=0.5), 0.003)
    if era == 1979:
        k.lathe([(0, 0), (0.085, 0), (0.092, -0.010), (0.092, 0.0)], scr, (bx - 0.075, y1 - 0.566, 1.02), "Y", 40)
        for i in range(8):
            k.lathe([(0.0, -0.022), (0.015, -0.022), (0.018, 0.0)], cream if i % 3 else col("knob_red", (0.45, 0.05, 0.03), rough=0.4), (bx + 0.075 + 0.05 * (i % 2), y1 - 0.566, 0.90 + 0.058 * (i // 2)), "Y", 18)
    else:
        k.box((0.30, 0.012, 0.225), (bx, y1 - 0.568, 1.005), scr, 0.02).box((0.42, 0.16, 0.022), (bx, y1 - 0.78 + 0.10, 0.832), cream, 0.006)
    places.books(k, 1.62, 2.55, y1 - 0.22, 0.82, 6 + era)
    for z in (1.42, 1.80):
        k.box((1.15, 0.24, 0.028), (2.25, y1 - 0.14, z), top, 0.003)
        places.books(k, 1.75, 2.72, y1 - 0.15, z + 0.014, int(z * 10) + era)
    k.ob("lab_things")
    places.big_plant("lab_fig" if era != 2004 else "monstera", (-2.35, 1.55, 0), 1.3, 15, 6, S=S)
    li = R.area((-0.1, y1 - 0.12, 1.75), (0, 0, 0.9), 120 if era != 2004 else 95, (1.0, 0.90, 0.76) if era == 1979 else (0.88, 0.94, 1.0), 2.7, size_y=1.4)
    li.visible_camera = li.visible_glossy = False
    top_ = R.area((0, -0.4, h - 0.06), (0, -0.4, 0), 46, (1.0, 0.86, 0.66) if era == 1979 else (1.0, 0.96, 0.90), 1.3, size_y=0.25)
    top_.visible_camera = top_.visible_glossy = False
    key_light((-1.5, -2.9, 2.0), (0, 0, 1.15), 62, (1.0, 0.86, 0.68) if era == 1979 else (1.0, 0.91, 0.80), 1.4)
    places.dust(S, (4, 4, 2.4), 60, (0.012, 0.01, 0.015), (0, 0, 1.3), 0.0014, (1.0, 0.88, 0.66), 1.0)


def glasses(who, color=(0.10, 0.05, 0.03), drop=0.0):
    """Kính gọng nhựa bám theo đầu; drop = tuột xuống sống mũi (nhìn qua trên gọng)."""
    k, m = Kit(), col("rim", color, rough=0.3, coat=0.6)
    c = Vector((0, -0.186, 1.512 - drop))
    for s in (-1, 1):
        k.tube([(c.x + s * 0.0325 + 0.0245 * math.cos(t), c.y - 0.012 * drop / 0.02 + 0.004 * math.cos(t) * s * -1 + 0.002, c.z + 0.0195 * math.sin(t)) for t in np.linspace(0, TAU, 30)], 0.0018, m, n=6)
        k.tube([(s * 0.0570, c.y + 0.003, c.z + 0.006), (s * 0.0715, c.y + 0.030, c.z + 0.008), (s * 0.0755, -0.085, 1.514)], 0.0016, m, n=6)
    k.tube([(-0.0082, c.y, c.z + 0.004), (0, c.y - 0.003, c.z + 0.007), (0.0082, c.y, c.z + 0.004)], 0.0017, m, n=6)
    ob = k.ob(f"{who}_glasses")
    return GK.wear(who, ob)


# ================================================================ C02: nghiên cứu tám tuần, 1979
def c02(S):
    """Bút của máy ghi chạy trên giấy cuộn; dây dẫn tới điện cực trên tay người tình nguyện; thước dây vẫn khép đúng vạch cũ."""
    f0, first, wer = S.f("C02", 0), S.f("C02", "first"), S.f("C02", "werent")
    pull = lambda f: 0.35 + 0.10 * math.sin(f / 7.0) + 0.55 * st((f - first + 2) / 9)
    m = lifter(lambda f: 0.60 + 0.012 * math.sin(f / 3) * pull(f), heavy=0.9, shake=lambda f: 1.6 * pull(f), size=1.0, at=(0.0, 0.0, 0))
    S.person("ray", look={"build": "man", "skin": "#c98f68", "hair": "#2a1a0e", "hairdo": "curly", "beard": "moustache", "top": "tee:#c9b98a:#8a3b22", "bottom": "shorts:#8a3b22", "shoes": "sneakers:#e6e0d0", "socks": "#e6e0d0"}, **m,
             keys=[(-5, {**mood("focus"), "look": (-0.4, -2, 1.2)}, 1), (first, {**mood("strain", 0.9), "look": (-0.5, -1.6, 1.2)}, 8), (wer + 10, {**mood("curious", 0.8), "look": (0.55, -0.35, 1.25)}, 10)])
    jy = moves.stand("curious", seed=8, at=(0.62, -0.30, 0), yaw=-62, size=0.95, look=(-0.1, -0.5, 1.15), arms=False)
    arm = lambda f: S.bone("ray", "armL", f) @ Vector((0.196, -0.075, 1.165))
    tight = along([(wer - 14, 1.35), (wer + 12, 1.0)])
    for q, s_ in (("R", -1), ("L", 1)):
        root = jy["root"]
        jy = jy.but(q, **moves.hand_on(lambda f, s_=s_: arm(f) + Vector((0.060 * tight(f) * 0.7, s_ * -0.030 - 0.055, 0.004)), q, had=(-s_ * 0.45, -0.86, 0.10), hap=(-s_ * 0.55, -0.10, -0.80), root=root, body=jy.pose, curl=0.72))
    S.person("joan", look={"build": "woman", "age": "old", "skin": "#d8a583", "hair": "#6e6257", "hairdo": "bob", "top": "coat:#7d5b36", "bottom": "trousers:#3a3226", "shoes": "sneakers:#4a3524"}, size=0.95, **jy,
             keys=[(-5, {**mood("focus", 0.5), "look": (-0.05, -0.45, 1.16)}, 1), (wer + 24, {**mood("doubt", 0.5, brow=0.85, skew=0.0), "look": (-1.5, -1.9, 1.45), "headr": (9, 0, 0)}, 9)])
    pen0, v = Vector((-0.92, -0.34, 0.965)), 0.062
    amp = lambda t: 0.004 + 0.021 * st((t - (first - f0) / FPS + 0.10) / 0.35)

    def wave(t, j):
        return (0.55 * math.sin(t * 47 + j) + 0.45 * math.sin(t * 83 + 2 * j) + 0.25 * math.sin(t * 131)) * amp(t) * (1.0 if j == 0 else 0.55)
    S.track("pen", lambda g: pen0 + Vector((wave((g - f0) / FPS, 0), 0, 0)))
    S.track("wire", lambda _g: Vector((-0.50, -0.18, 1.12)))
    S.track("tape", arm)
    if S.ghost:
        return
    lab(S, 1979)
    glasses("joan", drop=0.012)
    band(S, "ray", "armL", (0.196, -0.075, 1.165), (-0.20, 0.0, 0.98), 0.057, squeeze=tight)
    k, cream, blk, st_ = Kit(), col("case_cream", (0.60, 0.555, 0.44), rough=0.42), col("panel", (0.16, 0.165, 0.17), rough=0.5), col("chrome_soft", (0.52, 0.52, 0.53), rough=0.22, metal=1.0)
    cx, cy, cz = -0.92, -0.16, 0.78                                                 # máy ghi trên xe đẩy: thùng kem, mặt núm, khay giấy cuộn
    k.box((0.40, 0.30, 0.20), (cx, cy + 0.02, cz + 0.10), cream, 0.012).box((0.38, 0.31, 0.010), (cx, cy + 0.02, cz + 0.203), blk, 0.003)
    k.box((0.36, 0.44, 0.016), (cx, pen0.y - 0.14, pen0.z - 0.012), cream, 0.004)
    k.box((0.38, 0.46, 0.13), (cx, pen0.y - 0.14, pen0.z - 0.090), cream, 0.012)
    for i in range(6):
        k.lathe([(0, -0.020), (0.014, -0.020), (0.017, 0.0)], blk if i % 2 else col("knob_red", (0.45, 0.05, 0.03), rough=0.4), (cx - 0.14 + 0.055 * i, pen0.y - 0.372, pen0.z - 0.085), "Y", 18)
    for s in (-1, 1):
        k.lathe([(0, -0.175), (0.020, -0.175), (0.020, 0.175), (0, 0.175)], st_, (cx, pen0.y - 0.385 * (s > 0) + 0.035 * (s < 0), pen0.z - 0.018), "X", 20)
        for y in (-0.62, 0.10):
            k.tube([(cx + s * 0.20, y, 0.04), (cx + s * 0.20, y, cz)], 0.011, st_, n=10)
    k.box((0.46, 0.78, 0.022), (cx, -0.26, cz - 0.012), cream, 0.006).box((0.46, 0.78, 0.018), (cx, -0.26, 0.30), cream, 0.006)
    k.box((0.30, 0.05, 0.028), (cx, pen0.y + 0.045, pen0.z + 0.034), blk, 0.006)
    post = Vector((-0.235, -0.36, 0.0))                                             # xích từ tay nắm xuống cảm biến bắt trên sàn
    k.box((0.34, 0.34, 0.022), (post.x, post.y, 0.011), blk, 0.004).lathe([(0, 0.0), (0.035, 0.0), (0.035, 0.11), (0.012, 0.13), (0, 0.13)], st_, (post.x, post.y, 0.022), n=24)
    k.ob("polygraph")
    pap = Kit()
    ln = (S.f("C02", 1) - f0) / FPS * v + 0.40
    pap.box((0.300, ln, 0.0006), (0, ln / 2 - 0.40, 0), grain("chart_paper", (0.72, 0.67, 0.55), (0.80, 0.75, 0.63), scale=60, bump=0.05, dist=0.0002, rough=0.85))
    red = col("chart_grid", (0.62, 0.30, 0.22), rough=0.9)
    for i in range(16):
        pap.box((0.0007 if i % 5 else 0.0014, ln, 0.0002), (-0.15 + 0.02 * i, ln / 2 - 0.40, 0.0004), red)
    for i in range(int(ln / 0.02)):
        pap.box((0.300, 0.0007 if i % 5 else 0.0014, 0.0002), (0, -0.40 + 0.02 * i, 0.0004), red)
    for j, x in enumerate((0.0, -0.085, 0.085)):
        ts = np.arange(-0.38 / v, (ln - 0.40) / v, 0.011)
        pap.tube([(x + wave(t, j), v * t, 0.0008) for t in ts], 0.0009, col("ink", (0.015, 0.03, 0.16) if j == 0 else (0.02, 0.02, 0.025), rough=0.5), n=4)
    po = pap.ob("chart")
    front = pen0.y - 0.37
    cut_box(po, lambda m: clip_y(m, front, pen0.y + 0.03))
    S.move(po, lambda g: Vector((cx, pen0.y - v * (g - f0) / FPS, pen0.z - 0.0030)))
    for j, x in enumerate((0.0, -0.085, 0.085)):
        p = Kit().tube([(0, 0, 0), (0, 0.035, 0.022), (0, 0.075, 0.034)], 0.0028, st_, n=8, res=4).lathe([(0.0006, 0.0), (0.0022, 0.006), (0.0030, 0.016), (0, 0.018)], blk, n=10)
        ob = p.ob(f"pen{j}")
        S.move(ob, lambda g, j=j, x=x: Vector((cx + x + wave((g - f0) / FPS, j), pen0.y, pen0.z - 0.0020)))
    chain = Kit()
    hook = lambda g: grip_at(S, "ray", "R", g).translation
    top = hook(f0 + 40)
    for i in range(int((top.z - 0.16) / 0.026)):
        chain.tube([(0.007 * math.cos(t), 0.0, 0.017 * math.sin(t)) for t in np.linspace(0, TAU, 13)], 0.0021, st_, n=6, mx=Matrix.Translation((0, 0, -0.030 - 0.026 * i)) @ turn(0, 0, math.pi / 2 * (i % 2)))
    ch = chain.lathe([(0.0125, -0.062), (0.0145, 0), (0.0125, 0.062)], blk, axis="X", n=18).tube([(-0.066, 0, 0), (-0.066, 0, -0.022), (0.066, 0, -0.022), (0.066, 0, 0)], 0.004, st_, n=8).ob("chain")
    S.move(ch, lambda g: Matrix.Translation(hook(g)) @ (hook(g) - Vector((post.x, post.y, 0.15))).to_track_quat("Z", "X").to_matrix().to_4x4())
    for i, p in enumerate(((-0.212, -0.128, 1.185), (-0.206, -0.128, 1.135))):       # điện cực trên áo tay ngắn: đặt ngay dưới mép tay áo, dây về máy
        e = Kit().lathe([(0, 0.0), (0.013, 0.0), (0.013, 0.004), (0.006, 0.007), (0, 0.007)], st_, n=20).ob(f"electrode{i}")
        face = Vector((-0.35, -0.94, 0)).to_track_quat("Z", "Y").to_matrix().to_4x4()
        at = lambda g, p=p: S.bone("ray", "armR", g) @ Matrix.Translation(Vector(p) + Vector((0, -0.002, -0.052)))
        S.move(e, lambda g, at=at, face=face: at(g) @ face)
        a = at(f0 + 40).translation
        q = Vector((cx + 0.17, cy - 0.05 + 0.03 * i, cz + 0.21))
        mid = (a + q) / 2 - Vector((0, 0.03 + 0.02 * i, 0.16 + 0.03 * i))
        Kit().tube([a, a + Vector((-0.03, -0.05, -0.01)), mid, q + Vector((0.05, 0, 0.03)), q], 0.0021, col(f"lead{i}", ((0.55, 0.05, 0.03), (0.04, 0.10, 0.30))[i], rough=0.45), n=7, res=8).ob(f"wire{i}")
    key_light((-1.25, -1.0, 1.55), (-0.92, -0.45, 0.96), 7, size=0.4)


def clip_y(m, lo, hi):
    """Chỉ thấy vật liệu trong khoảng y thế giới [lo, hi]: giấy chui vào máy, ra khỏi máy."""
    nt = m.node_tree
    n = inside.Nodes(nt)
    out = next(x for x in nt.nodes if x.type == "OUTPUT_MATERIAL" and x.is_active_output)
    old, tr, mix = out.inputs["Surface"].links[0].from_socket, nt.nodes.new("ShaderNodeBsdfTransparent"), nt.nodes.new("ShaderNodeMixShader")
    g, sep = nt.nodes.new("ShaderNodeNewGeometry"), nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(g.outputs["Position"], sep.inputs[0])
    on = n.op("MULTIPLY", n.op("GREATER_THAN", sep.outputs[1], lo), n.op("LESS_THAN", sep.outputs[1], hi))
    nt.links.new(on, mix.inputs[0])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(old, mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])


def cut_box(ob, fn):
    for i, m in enumerate(ob.data.materials):
        m = m.copy()
        ob.data.materials[i] = m
        fn(m)


# ================================================================ C08: gân kheo bớt kéo ngược
def c08(S):
    """Ghế đo lực duỗi gối: đùi hoá kính, nhóm sau (xanh) dịu đi, rồi chân đá vọt lên."""
    f0, ea, jw = S.f("C08", 0), S.f("C08", "eased"), S.f("C08", "just")
    kick_ = moves.kick(jw + 2, 1, seat=0.62, up=8, hold=30, rest=40, effort=0.8)
    a0, a1, a2 = S.l("C08", "study"), S.l("C08", "it"), S.l("C08", "just")
    S.person("theo", look={"build": "man", "skin": "#e0b08c", "hair": "#3a2616", "hairdo": "short", "top": "tee:#3f6f62", "bottom": "shorts:#22262e", "shoes": "runners:#dcdcd6:#2a6ea0", "xray": glass(at=["hipR", "kneeR"], amount=[(a0 + 6, 0.0), (a1 - 1, 1.0), (a2 + 2, 1.0), (a2 + 16, 0.0)], r=0.150)}, **kick_,
             keys=[(-5, {**mood("focus"), "look": (-0.1, -1.4, 0.6)}, 1), (jw, {**mood("strain", 0.7), "look": (-0.1, -1.0, 0.65)}, 6), (jw + 15, {**mood("surprise", 0.9), "look": (-0.09, -0.7, 0.70)}, 5), (jw + 26, {**mood("joy", 0.7, brow=0.5), "look": (-0.75, -1.1, 1.3)}, 7)])
    n = moves.stand("curious", seed=6, at=(-0.95, 0.42, 0), yaw=38, size=0.95, look=(0.35, -1.0, 0.75), arms=False)
    clip = lambda f: n["root"](f) @ Vector((0.03, -0.30, 1.06))
    n = n.but("L", **moves.hand_on(lambda f: clip(f) + Vector((0.10, 0.03, -0.02)), "L", had=(-0.75, -0.62, 0.1), hap=(-0.2, 0.3, 0.93), root=n["root"], body=n.pose, curl=0.6))
    pump = lambda f: st((f - jw - 6) / 9)
    n = n.but("R", **moves.hand_on(lambda f: n["root"](f) @ Vector((-0.10, -0.36, 1.10)).lerp(Vector((-0.30, -0.18, 1.52 + 0.03 * math.sin(f / 2.5))), pump(f)), "R", had=lambda f: tuple(Vector((0.55, -0.72, -0.42)).lerp(Vector((0.1, -0.15, 0.98)), pump(f))), hap=lambda f: tuple(Vector((0.35, 0.10, -0.93)).lerp(Vector((0.95, -0.2, 0)), pump(f))), root=n["root"], body=n.pose, curl=lambda f: 0.6 + 0.38 * pump(f)))
    S.person("nina", look={"build": "woman", "skin": "#8a5a3c", "hair": "#17100c", "hairdo": "ponytail", "top": "sweater:#4b6ea8", "bottom": "jeans:#39485e", "shoes": "sneakers:#e8e4dc"}, size=0.95, **n,
             keys=[(-5, {**mood("focus", 0.4), "look": (0.4, -1.0, 0.8)}, 1), (jw + 9, {**mood("joy", 0.9), "look": (0.55, -0.6, 1.15)}, 6)])
    S.track("thigh", lambda g: S.bone("theo", "thighR", g) @ Vector((-0.085, -0.075, 0.60)))
    S.track("pad", lambda g: kick_.pad(g).translation)
    if S.ghost:
        return
    lab(S, 1992)
    k, frame, pad_, st_ = Kit(), col("frame_white", (0.60, 0.61, 0.62), rough=0.35, coat=0.3), col("vinyl_teal", (0.03, 0.14, 0.17), rough=0.38), col("chrome_soft", (0.52, 0.52, 0.53), rough=0.22, metal=1.0)
    k.box((0.50, 0.47, 0.075), (0, 0.02, 0.582), pad_, 0.028).box((0.44, 0.075, 0.62), (0, 0.300, 0.96), pad_, 0.028, (-0.16, 0, 0))
    k.box((0.42, 0.40, 0.03), (0, 0.03, 0.530), frame, 0.004).box((0.07, 0.07, 1.10), (0, 0.375, 0.62), frame, 0.006, (-0.10, 0, 0))
    for s in (-1, 1):
        k.box((0.055, 0.90, 0.055), (s * 0.24, 0.02, 0.03), frame, 0.006).box((0.05, 0.05, 0.50), (s * 0.20, 0.16, 0.28), frame, 0.005).box((0.05, 0.05, 0.50), (s * 0.20, -0.12, 0.28), frame, 0.005)
        k.tube([(s * 0.262, -0.02, 0.60), (s * 0.262, 0.12, 0.60)], 0.012, st_, n=12)
    k.box((0.06, 0.05, 0.05), (-0.245, -0.18, 0.555), frame, 0.005)
    k.ob("leg_chair")
    a = Kit().tube([(-0.075, 0, 0), (0.075, 0, 0)], 0.045, pad_, n=26).tube([(-0.115, 0, 0), (0.115, 0, 0)], 0.012, st_, n=14)
    a.box((0.022, 0.030, 0.33), (-0.112, 0.012, 0.150), frame, 0.004)
    pad_ob = a.ob("leg_arm")
    S.move(pad_ob, lambda g: kick_.pad(g) @ Matrix.Translation((0, -0.046, 0)))
    muscles(S, "theo", "R", part="leg", bic=lambda f: 0.18 + 0.82 * st((f - jw + 6) / 8), tri=lambda f: 1.0 - 0.62 * st((f - ea) / 16), power=1.1)
    for i, (y, z) in enumerate(((-0.165, 0.62), (0.010, 0.56))):                    # cảm biến dán trước và sau đùi
        for j in range(2):
            e = Kit().lathe([(0, 0), (0.012, 0), (0.012, 0.004), (0.005, 0.007), (0, 0.007)], st_, n=18).ob(f"sensor{i}{j}")
            face = Vector((-0.2, -1 if i == 0 else 1, 0)).to_track_quat("Z", "Y").to_matrix().to_4x4()
            S.move(e, lambda g, y=y, z=z, j=j, face=face: S.bone("theo", "thighR", g) @ Matrix.Translation((-0.095, y, z - 0.035 * j)) @ face)
    cb = Kit().box((0.225, 0.008, 0.31), (0, 0, 0), grain("masonite", (0.20, 0.11, 0.05), (0.32, 0.19, 0.09), scale=60, bump=0.05), 0.003).box((0.205, 0.002, 0.27), (0, -0.005, -0.01), col("sheet", (0.74, 0.73, 0.69), rough=0.8)).box((0.09, 0.012, 0.022), (0, -0.008, 0.142), st_, 0.003).ob("clipboard")
    S.move(cb, lambda g: Matrix.Translation(clip(g)) @ turn(0, 0, math.radians(38)) @ turn(-0.95, 0, 0))
    cooler((-1.0, 0.35, 1.25), 8)
    key_light((-0.55, -1.7, 1.75), (0, 0, 1.2), 26, size=0.7)
    _ = f0
