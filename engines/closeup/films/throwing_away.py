"""D-057 — phim throwing, những nơi khác: giải đấu ban đêm, sân tập trong sương và lúc hoàng hôn, phòng tạ, sân bóng, hố nhảy xa."""
import math
from functools import lru_cache
from types import SimpleNamespace as NS

import moves
import numpy as np
import places
import props as Q
from throwing_kit import (
    CHALK,
    COOL,
    FPS,
    GRAV,
    MATES,
    UP,
    WARM,
    Kit,
    Matrix,
    Vector,
    act_move,
    along,
    arc,
    col,
    dust,
    face_light,
    fire,
    iron,
    kayla,
    lens,
    lerp,
    mood,
    one,
    ramp,
    reach,
    retime,
    st,
    streak,
    trace,
    tuck,
    turn,
)

# ================================================================ C03: chung kết ban đêm
ELITE = [{"build": "man", "skin": "#c08a66", "hair": "#2a1a10", "hairdo": "short", "top": "tee:#8c2b1f", "bottom": "leggings:#17181c", "shoes": "sneakers:#e4e1d8:#8c2b1f"},
         {"build": "man", "skin": "#5d3a24", "hair": "#0f0a07", "hairdo": "buzz", "top": "tee:#1d6b52", "bottom": "leggings:#17181c", "shoes": "sneakers:#e4e1d8:#1d6b52"},
         {"build": "man", "skin": "#cf9b78", "hair": "#8a6a40", "hairdo": "short", "top": "tee:#c9a02c", "bottom": "leggings:#1c2436", "shoes": "sneakers:#e4e1d8:#c9a02c"}]
RATE = 0.62
SHOWN = ((12, 37.6, 1.15), (26, 38.2, 1.13), (39, 38.0, 1.16))                      # (khung rời tay trong câu, góc, vóc người)


def elite(S, i, still=False):
    at, deg, size = SHOWN[i]
    r0 = S.f("C03", 0) + at
    m = moves.shot_put(r0, angle=deg, speed=13.7, size=size)
    m = retime(m, (lambda g: r0 + RATE * (g - r0)) if not still else (lambda g: r0 + min(30.0, RATE * (g - r0))))
    S.person("man", look=ELITE[i], size=size, keys=[(r0 - 40, mood("strain"), 1)], **m)
    return r0, m


def night(S):
    places.stadium(S, time="night")


def light_line(S, i, name, power=5.0, r=0.016):
    at, deg, size = SHOWN[i]
    r0 = S.f("C03", 0) + at
    m = moves.shot_put(r0, angle=deg, speed=13.7, size=size)
    pts = arc(m.p0, 13.7, deg, 140)
    total = reach(13.7, deg, m.p0.z)[1] * FPS
    trace(S, name, pts, WARM, power, r, reveal=lambda g: max(0.0, RATE * (g - r0) / total))
    return m.p0, pts


def final(i):
    """Ba người ném nối nhau trên cùng một đường lướt máy; vệt sáng của người trước còn ở lại."""
    def stage(S):
        _r0, m = elite(S, i)
        S.track("ball", m.ball)
        if S.ghost:
            return
        night(S)
        iron(S, m.ball, worn=False)
        for j in range(i + 1):
            light_line(S, j, f"line{j}")
        face_light((-2.4, -3.0, 3.0), (0, -0.4, 1.4), 60, 0.8, (1.0, 0.86, 0.70))
    return stage


def c03seat(S):
    """Từ hàng rào bên cánh: Kayla giơ hai ngón tay đo góc; ba đường sáng chồng nhau, đường phấn 45° treo bên trên."""
    f0, end = S.f("C03", "at"), S.f("C03", 1)
    at, yaw = Vector((7.6, -2.9, 0)), -90.0
    m = act_move([(f0 - 20, {"pel": (0, 0, 0.884), "ch": (4, 0, 0)}), (f0 + 16, {"ch": (6, 2, 0)}), (end, {"ch": (8, 3, 0)})], left=[(f0, {"flex": 22, "elbow": 66, "abd": 16, "inward": 34})], at=at, yaw=yaw, seed=5)
    put = m["root"]
    hand = lambda g: put(g) @ Vector((-0.045 + 0.02 * ramp(g, f0, end), -0.50, 1.350 + 0.030 * ramp(g, f0, f0 + 10)))
    m = m.but("R", **moves.hand_on(hand, "R", had=(0.15, -0.35, 0.9), hap=(0.95, 0.0, -0.15), root=put, body=m.pose, curl=0.75, hold=False))
    kayla(S, m, [(f0 - 20, {**mood("curious", 0.9), "look": tuple(put(0).inverted() @ Vector((0, -3.5, 3.4)))}, 1), (f0 + 14, {"headr": (0, 0, 13)}, 10), (f0 + 26, {**mood("surprise", 0.55), "look": tuple(put(0).inverted() @ Vector((0, -3.5, 3.0)))}, 7)], hair="back")
    _r0, k = elite(S, 2, still=True)
    S.track("ball", k.ball)
    S.track("hand", hand)
    for i, (x, y, ph) in enumerate(((7.9, -1.9, 0.2), (7.8, -4.3, 0.7))):
        S.person(f"fan{i}", look=MATES[i], extra=True, **moves.extras_cycle("cheer" if i else "clap", ph, at=(x, y, 0), yaw=-90, size=0.97))
    if S.ghost:
        return
    night(S)
    from habit_beast import fingers  # noqa: PLC0415 — đổi độ gập từng ngón (đọc, không sửa)
    fingers(S, "kay", "R", lambda _g: {0: -0.35, 1: 0.05, 2: 0.95, 3: 1.0, 4: 1.0})
    for j in range(3):
        p0, _pts = light_line(S, j, f"line{j}", power=4.5, r=0.030)
    trace(S, "chalk45", arc(p0, 13.7, 45, 140), CHALK, 2.4, 0.026, reveal=lambda g: ramp(g, f0 - 14, f0 + 8), dash=46)
    k_ = Kit()
    st_ = col("rail_steel", (0.32, 0.33, 0.34), rough=0.35, metal=0.9)
    for z in (0.55, 1.02):
        k_.tube([(6.95, -9, z), (6.95, 4, z)], 0.020, st_, n=10)
    for i in range(9):
        k_.tube([(6.95, -9 + 1.6 * i, 0), (6.95, -9 + 1.6 * i, 1.02)], 0.022, st_, n=10)
    k_.ob("side_rail")
    face_light((6.0, -4.6, 2.4), at + UP * 1.5, 40, 0.9, (1.0, 0.86, 0.72))
    face_light((9.4, -1.2, 2.6), at + UP * 1.4, 22, 0.6, (0.70, 0.82, 1.0))


# ================================================================ C04, C05: sân tập năm xưa
HIM = {"build": "man", "skin": "#b98260", "hair": "#2a1a10", "hairdo": "short", "top": "sweater:#8d8f92", "bottom": "joggers:#3b3f46", "shoes": "sneakers:#d8d4c8:#6b6f74"}
SCI = [{"build": "man", "skin": "#cf9b78", "hair": "#5a4632", "hairdo": "short", "top": "jacket:#2f5a78", "bottom": "trousers:#5b5344", "shoes": "sneakers:#cfcabd", "hat": "cap:#2a3642"},
       {"build": "man", "skin": "#c08a66", "hair": "#3a2c20", "hairdo": "short", "top": "jacket:#a86a24", "bottom": "trousers:#3f4650", "shoes": "sneakers:#cfcabd", "hat": "cap:#6b5a3a"}]
PAL = {"build": "teen", "skin": "#cf9b78", "hair": "#3a2616", "hairdo": "short", "top": "halfzip:#28506e", "bottom": "joggers:#28506e", "shoes": "sneakers:#d8d4c8:#28506e"}


def ring(S, benches=()):
    """Vòng ném cũ giữa đồng cỏ: bê tông nứt, vành thép, bệ gỗ sơn trắng tróc, vạch phấn, nhà kho dụng cụ, hàng cọc."""
    k, conc = Kit(), Q.grain("old_conc", (0.17, 0.165, 0.155), (0.33, 0.32, 0.295), scale=22, bump=0.5, dist=0.003, rough=0.9)
    k.lathe([(0, 0.030), (1.0675, 0.030), (1.0675, 0.0)], conc, n=72).lathe([(1.0675, 0.0), (1.0675, 0.046), (1.075, 0.050), (1.082, 0.046), (1.082, 0.0)], Q.grain("old_steel", (0.10, 0.06, 0.04), (0.42, 0.40, 0.37), scale=30, bump=0.2, dist=0.001, rough=0.5, metal=0.7), n=96)
    k.lathe([(1.08, 0.022), (1.75, 0.014), (1.95, -0.02)], Q.grain("worn_soil", (0.06, 0.045, 0.028), (0.19, 0.145, 0.09), scale=26, bump=0.7, dist=0.006, rough=0.95), n=72)
    k.grid([[(r * math.sin(a), -r * math.cos(a), z) for r, z in ((1.078, 0.03), (1.078, 0.128), (1.086, 0.134), (1.186, 0.134), (1.194, 0.128), (1.194, 0.02))] for a in np.linspace(-0.56, 0.56, 24)],
           Q.grain("old_board", (0.42, 0.38, 0.30), (0.72, 0.70, 0.64), scale=16, axis=(6, 1, 1), bump=0.35, dist=0.002, rough=0.7), smooth=False)
    white = col("lime_white", (0.62, 0.61, 0.56), rough=0.95)
    for s in (-1, 1):
        a = math.radians(17.46) * s
        k.box((0.055, 24, 0.004), (13.2 * math.sin(a), -13.2 * math.cos(a), 0.022), white, 0, (0, 0, a))
    wood, tin = Q.grain("shed_wood", (0.10, 0.070, 0.045), (0.28, 0.21, 0.14), scale=7, axis=(8, 8, 0.6), bump=0.6, dist=0.005, rough=0.85), Q.grain("shed_tin", (0.13, 0.15, 0.155), (0.30, 0.31, 0.31), scale=3, bump=0.1, dist=0.002, rough=0.45, metal=0.7)
    for i in range(18):                                                            # nhà kho nhỏ, cửa gỗ, mái tôn
        k.box((0.19, 0.03, 2.2), (-6.7 + 0.2 * i, 7.0, 1.1), wood, 0.004)
    k.box((3.7, 2.3, 2.1), (-5.0, 8.2, 1.05), wood).box((4.1, 3.0, 0.06), (-5.0, 8.0, 2.38), tin, 0.01, (0.12, 0, 0)).box((0.95, 0.04, 1.95), (-4.3, 6.97, 0.98), col("shed_door", (0.10, 0.17, 0.16), rough=0.6), 0.01)
    for i in range(6):                                                             # quả tạ dự trữ xếp trên ván, cọc tiêu
        k.ball((2.35 + 0.16 * i, 1.55 + 0.02 * (i % 2), 0.115), 0.060, Q.grain("cast_iron", (0.022, 0.021, 0.021), (0.12, 0.115, 0.11), scale=60, bump=0.5, dist=0.0015, rough=0.5, metal=0.75), 24)
    k.box((1.15, 0.20, 0.05), (2.75, 1.56, 0.028), wood, 0.004)
    for r in (8, 12, 16):
        k.box((0.05, 0.05, 0.42), (-(r * 0.31 + 0.5), -r * 0.95, 0.2), white, 0.006)
    k.ob("old_ring")
    bare = lambda x, y: np.hypot(x, y) > 1.72
    places.grass(S, "rough", (-7, 7, -9, 8), 120, 0.075, bare, falloff=5, colors=((0.040, 0.075, 0.018), (0.150, 0.185, 0.050)), wind=4)
    return NS(z=0.030)


def boxy():
    """Máy quay cầm tay to bản, loa che nắng cao su, đèn báo đỏ nhỏ. Gốc: tâm thân máy, ống kính −y."""
    k, body, rub, glass = Kit(), col("cam_body", (0.055, 0.057, 0.062), rough=0.5), col("cam_rubber", (0.015, 0.015, 0.016), rough=0.8), col("cam_glass", (0.01, 0.014, 0.03), rough=0.04, coat=1.0)
    k.box((0.115, 0.30, 0.150), (0, 0, 0), body, 0.012).box((0.045, 0.20, 0.060), (0.0, 0.03, 0.105), body, 0.010).box((0.018, 0.16, 0.10), (0.066, 0.02, 0.0), col("cam_grey", (0.16, 0.165, 0.17), rough=0.45), 0.006)
    k.lathe([(0.0, 0.0), (0.043, 0.0), (0.043, -0.045), (0.052, -0.05), (0.052, -0.09), (0.047, -0.09), (0.044, -0.06), (0, -0.055)], rub, (0, -0.15, 0.005), "Y", 32).lathe([(0.038, 0.0), (0.02, -0.006), (0, -0.008)], glass, (0, -0.212, 0.005), "Y", 28)
    k.tube([(0.0, 0.12, 0.10), (0.0, 0.19, 0.095)], 0.024, rub, n=16).ball((0.040, -0.150, 0.062), 0.0045, col("cam_led", (1.0, 0.04, 0.02), glow=6.0), 10)
    root = Q.empty("boxcam")
    k.ob("boxcam_body", root)
    return root


def board():
    """Bìa kẹp hồ sơ: ván nâu, kẹp thép, giấy có vài đường cong. Gốc: tâm, giấy hướng −y."""
    k = Kit().box((0.235, 0.004, 0.32), (0, 0, 0), Q.grain("masonite", (0.12, 0.065, 0.032), (0.23, 0.135, 0.07), scale=40, bump=0.1, dist=0.0004, rough=0.6), 0.002).box((0.212, 0.0015, 0.285), (0, -0.003, -0.010), col("sheet_c", (0.74, 0.73, 0.68), rough=0.9))
    k.box((0.11, 0.012, 0.030), (0, -0.007, 0.142), col("clip_steel", (0.55, 0.55, 0.54), rough=0.25, metal=1.0), 0.003)
    root = Q.empty("clipboard")
    k.ob("clipboard_body", root)
    return root


def tape(S, a, b, width=0.025):
    """Thước dây vàng căng giữa hai điểm (hàm khung), vạch đen không số, hộp thép ở đầu a."""
    yel, ink = col("tape_yellow", (0.80, 0.52, 0.03), rough=0.35, coat=0.3), col("tape_ink", (0.02, 0.02, 0.02), rough=0.7)
    k = Kit().grid([[(x, 0.0022 * (1 - (2 * v - 1) ** 2), width * (v - 0.5)) for v in np.linspace(0, 1, 5)] for x in np.linspace(0, 1, 20)], yel)
    for i in range(1, 21):
        big = i % 5 == 0
        k.box((0.0030, 0.0009, width * (0.75 if big else 0.42)), (i / 20 - 0.001, -0.0012, width * (0.12 if big else 0.28)), ink)
    ob = k.ob("tape_blade")

    def put(g):
        p, q = Vector(a(g)), Vector(b(g))
        d = q - p
        x = d.normalized()
        y = x.cross(UP).normalized() * -1
        z = x.cross(y)
        z = -z if z.z < 0 else z
        return Matrix(((x.x * d.length, y.x, z.x, p.x), (x.y * d.length, y.y, z.y, p.y), (x.z * d.length, y.z, z.z, p.z), (0, 0, 0, 1)))
    S.move(ob, put, scale=True)
    box = Kit().box((0.066, 0.036, 0.064), (-0.036, 0, -0.012), col("tape_case", (0.06, 0.065, 0.07), rough=0.4), 0.010).lathe([(0.0, -0.020), (0.022, -0.020), (0.022, 0.020), (0, 0.020)], col("tape_mark", (0.75, 0.45, 0.03), rough=0.4), (-0.036, 0, -0.012), "Y", 24).ob("tape_box")
    S.move(box, lambda g: Matrix.Translation(a(g)))


def held_apple(m, root, at, seed=2):
    """Quả tạ nằm trong lòng một bàn tay ngửa như quả táo, nhấp nhẹ."""
    ball = lambda g: Vector(at) + Vector((0.004 * math.sin(g / 13 + seed), 0, 0.006 * math.sin(g / 17)))
    return m.but("R", **moves.hand_on(ball, "R", had=(0.10, -1, 0.10), hap=(-0.05, 0.10, 1), body=m.pose, curl=lambda g: 0.40 + 0.06 * math.sin(g / 6.0))), (lambda g: root(g) @ ball(g))


def c04(S):
    """Sương sớm: người ném to lớn nhìn từ sau, hai nhà khoa học; cây bút vẽ đường dốc hơn trong không khí; thước dây mở ra 20 inch."""
    f0, told, higher, gain, inch, end = (S.f("C04", w) for w in (0, "told", "aim", "gain", "twenty", 1))
    body = act_move([(f0 - 5, {"pel": (0, 0, 0.888), "ch": (2, 0, 0)}), (told, {"ch": (4, 6, 0)}), (higher + 20, {"ch": (2, -4, 0)}), (end, {"ch": (6, 0, 0)})], left=[(f0, {"flex": 4, "abd": 14, "elbow": 18})], size=1.10, seed=3)
    root = body["root"]
    m, ball = held_apple(body, root, (-0.235, -0.345, 1.105))
    S.person("him", look=HIM, size=1.10, keys=[(f0 - 20, {"look": (0.35, -2.6, 1.45)}, 1), (higher + 6, {"look": (-0.2, -1.9, 1.25)}, 8), (inch + 12, {"look": (-0.23, -0.6, 1.1)}, 8)], **m)
    from throwing_kit import chalk  # noqa: PLC0415
    # người quay phim (bên phải khung hình)
    ca, cy = Vector((1.05, -2.75, 0)), 160.0
    cam_ = act_move([(f0 - 5, {"pel": (0, 0, 0.888), "ch": (3, 0, 0)})], at=ca, yaw=cy, seed=8)
    cr = cam_["root"]
    eye = lambda g: Vector((0.03, -0.335, 1.535 + 0.003 * math.sin(g / 15)))
    for q, x in (("R", -1), ("L", 1)):
        cam_ = cam_.but(q, **moves.hand_on(lambda g, x=x: cr(g) @ (eye(g) + Vector((x * 0.085, 0.02, -0.075))), q, had=(-x * 0.35, -0.7, 0.75), hap=(-x * 0.9, -0.1, 0.45), root=cr, body=cam_.pose, curl=0.5))
    S.person("shooter", look=SCI[0], keys=[(f0 - 20, {"look": (0, -4, 1.52)}, 1)], **cam_)
    # người cầm bút
    pa, py = Vector((-0.42, -2.35, 0)), 176.0
    pen_ = act_move([(f0 - 5, {"pel": (0, 0, 0.888), "ch": (5, 0, 0)}), (higher, {"ch": (9, 0, 0)}), (inch, {"ch": (7, 0, 0)})], at=pa, yaw=py, seed=12)
    pr = pen_["root"]
    base = Vector((-0.70, -1.86, 0.925))                                            # hai đường cong nhỏ vẽ trong mặt phẳng x–z trước ngực: 32° rồi 41°
    small = lambda deg, u, k=0.092: base + Vector((reach(13.7, deg, 2.15)[1] * 13.7 * math.cos(math.radians(deg)) * u * k * 0.42, 0, k * 0.62 * (13.7 * math.sin(math.radians(deg)) * reach(13.7, deg, 2.15)[1] * u - GRAV * (reach(13.7, deg, 2.15)[1] * u) ** 2 / 2)))
    pen_u = lambda g: ramp(g, higher - 2, gain - 4)
    tip = lambda g: small(41, pen_u(g)).lerp(Vector((-0.35, -1.95, 1.02)), ramp(g, gain, gain + 10))
    pen_ = pen_.but("R", **moves.hand_on(lambda g: tip(g) + Vector((0.0, -0.045, -0.045)), "R", had=(0.35, -1, 0.15), hap=(0.6, 0.2, -0.75), root=pr, body=pen_.pose, curl=0.72))
    clip = lambda _g: pr(0) @ Vector((0.13, -0.27, 1.33))
    pen_ = pen_.but("L", **moves.hand_on(lambda g: clip(g) + Vector((0, 0.01, -0.15)), "L", had=(-0.55, -0.7, 0.4), hap=(-0.3, 0.5, 0.75), root=pr, body=pen_.pose, curl=0.55))
    S.person("writer", look=SCI[1], keys=[(f0 - 20, {"look": (0.1, -0.6, 1.1)}, 1)], **pen_)
    # hai bàn tay cầm thước
    open_ = lambda g: 0.10 + 0.408 * ramp(g, inch - 4, inch + 16)
    off = lambda g: Vector((3.2, -1.5, 0)) if g < gain - 1 else Vector()             # chưa tới lượt thì đứng ngoài khung, khỏi che cây bút
    ta, tb = (lambda g: Vector((-0.36, -1.02, 1.135)) + off(g)), (lambda g: Vector((-0.36 + open_(g), -1.02, 1.135 + 0.004 * math.sin(g / 7))) + off(g))
    if S.film[-1] > gain - 14:
        t_ = act_move([(f0 - 5, {"pel": (0, 0, 0.870), "ch": (6, 0, 0)})], at=(-0.08, -1.42, 0), yaw=180, seed=20).ride(lambda g: Matrix.Translation(off(g)))
        tr = t_["root"]
        t_ = t_.but("R", **moves.hand_on(lambda g: tb(g) + Vector((0.012, 0, -0.012)), "R", had=(0.55, -1, 0.05), hap=(0.75, 0.25, -0.2), root=tr, body=t_.pose, curl=0.8))
        t_ = t_.but("L", **moves.hand_on(lambda g: ta(g) + Vector((-0.04, 0, -0.02)), "L", had=(-0.55, -1, 0.05), hap=(-0.75, 0.25, -0.2), root=tr, body=t_.pose, curl=0.75))
        S.person("taper", look={**SCI[1], "top": "jacket:#6b7f4a"}, keys=[(f0 - 20, {"look": (0, -0.4, 1.1)}, 1)], **t_)
    S.track("ball", ball)
    S.track("pen", tip)
    S.track("tape", lambda g: (ta(g) + tb(g)) / 2)
    if S.ghost:
        return
    chalk("him", ((-0.085, -0.045, 1.385, 0.060), (-0.285, -0.165, 0.68, 0.085)), 0.75)
    places.meadow(S, time="day", family=False)
    ring(S)
    places.haze(S, 2.5, 34, 0.97)
    iron(S, ball)
    c = boxy()
    S.move(c, lambda g: cr(g) @ Matrix.Translation(eye(g) + Vector((0, 0.06, 0))))
    b = board()
    S.move(b, lambda g: pr(g) @ Matrix.Translation(Vector((0.13, -0.27, 1.33))) @ turn(x=-24, z=184))
    pen = Kit().tube([(0, 0, 0), (0, 0, 0.018), (0, 0, 0.135)], 0.0045, col("pen_blue", (0.02, 0.05, 0.25), rough=0.3), n=10, radii=[0.12, 1, 1]).ob("pen")
    S.move(pen, lambda g: Matrix.Translation(tip(g)) @ turn(x=48, y=22))
    n = 60
    trace(S, "low_ink", [small(32, u) for u in np.linspace(0, 1, n)], (0.95, 0.97, 1.0), 1.3, 0.0032, fade=lambda g: 0.75 * ramp(g, higher - 16, higher - 6))
    trace(S, "high_ink", [small(41, u) for u in np.linspace(0, 1, n)], WARM, 4.0, 0.0050, reveal=pen_u, fade=lambda g: ramp(g, higher - 4, higher - 2))
    if S.film[-1] > gain - 14:
        tape(S, ta, tb)
    face_light((-2.2, -0.8, 2.2), (-0.2, -0.5, 1.2), 30, 1.0)


def c05(S):
    """Hoàng hôn: bạn tập ngồi trên ghế với cuốn sổ đầy đường cong; gạch một đường; đặt tay lên vai người to lớn, lắc đầu."""
    f0, future, phys, told, not_, end = (S.f("C05", w) for w in (0, "future", "physicist", "told", "not", 1))
    seat, back = 0.44, 180.0
    ax, bx = Vector((-0.30, 0.0, 0)), Vector((0.42, 0.02, 0))                       # người gầy bên trái khung, người to bên phải (máy ở phía −y nhìn vào lưng, về mặt trời)
    base = moves.seat_pose(seat, look=(0, -2.5, 1.2))
    put_a, put_b = moves.place(ax, back), moves.place(bx, back - 6, 1.10)
    knees = Vector((0.0, -0.335, 0.595))
    page = lambda _g: put_a @ Matrix.Translation(knees) @ turn(x=14)
    # nét gạch chéo rồi nét vẽ cánh tay
    cross = [Vector((-0.060 + 0.125 * u, -0.012 + 0.052 * u + 0.004 * math.sin(u * 9), 0.0)) for u in np.linspace(0, 1, 14)]
    armline = [Vector(p) for p in ((0.040, 0.060, 0), (0.048, 0.040, 0), (0.062, 0.026, 0), (0.078, 0.036, 0), (0.092, 0.052, 0), (0.104, 0.064, 0), (0.112, 0.060, 0), (0.106, 0.050, 0), (0.090, 0.034, 0), (0.072, 0.012, 0), (0.052, 0.018, 0), (0.036, 0.036, 0))]
    top = lambda p: Vector((p.x, p.y, 0.0085))
    c0, c1, a1 = future - 2, phys - 8, told - 2
    along_ = lambda pts, u: pts[int(min(len(pts) - 1.001, max(0.0, u * (len(pts) - 1))))].lerp(pts[int(min(len(pts) - 1.001, max(0.0, u * (len(pts) - 1)))) + 1], (u * (len(pts) - 1)) % 1.0 if u < 1 else 1.0)
    uc, ua = (lambda g: ramp(g, c0, c1 - 6)), (lambda g: min(1.0, max(0.0, (g - c1) / (a1 - c1))))
    tip = lambda g: page(g) @ top(along_(cross, uc(g)) if g < c1 - 5 else cross[-1].lerp(armline[0], ramp(g, c1 - 5, c1)) if g < c1 else along_(armline, ua(g)))
    shoulder = lambda g: S.bone("him", "chest", g) @ Vector((0.190, -0.005, 1.330))    # vai trái của người to nằm sát vai phải bạn
    m = moves.Move({**base}, {}, lambda _f: put_a).plus(moves.idle("seated", 4, arms=False, shift=False, look=False))
    m = m.but(base={**base, "ch": (14, 0, 0), "sp": (12, 0, 0)})
    w = lambda g: ramp(g, told - 2, told + 12)
    pen_at = lambda g: tip(g) + (put_a.to_3x3() @ Vector((-0.030, 0.050, 0.035)))
    b = S.person("him", look=HIM, size=1.10, keys=[(f0 - 20, {"look": (0.1, -0.7, 0.8)}, 1), (told + 8, {"look": (0.9, -0.9, 1.35)}, 10), (not_ + 12, {"look": (0.0, -0.8, 0.45)}, 10)],
                 **lowered(moves.Move({**base, "ch": (8, 0, 0), "sp": (8, 0, 0)}, {}, lambda _f: put_b).plus(moves.idle("seated", 9, arms=False, shift=False, look=False)), not_, S, put_b))
    _ = b
    # yaw=180: tay PHẢI (R) gần người to hơn (~0.37 m) -> vẽ xong đặt lên vai trái anh; tay TRÁI (L) giữ mép sổ bên trái
    left_hold = lambda g: page(g) @ Vector((0.115, -0.02, 0.014))
    m = m.but("L", **moves.hand_on(left_hold, "L", had=(-0.15, -0.96, -0.20), hap=(0.0, 0.20, -1.0), root=m["root"], body=m.pose, curl=0.28))
    r_target = lambda g: pen_at(g).lerp(shoulder(g), w(g)) + UP * (0.10 * math.sin(math.pi * w(g)) + 0.008 * w(g))
    m = m.but("R", **moves.hand_on(
        r_target, "R",
        had=lambda g: Vector((0.30, -1.0, -0.25)).lerp(Vector((-0.95, -0.22, 0.10)), w(g)),
        hap=lambda g: Vector((0.55, 0.10, -0.80)).lerp(Vector((0.0, 0.12, -1.0)), w(g)),
        root=m["root"], body=m.pose, curl=lambda g: 0.78 * (1 - w(g)) + 0.30 * w(g), out=0.50,
    ))
    shake = lambda g: 17.0 * math.sin((g - not_ + 4) / 3.4) * ramp(g, not_ - 6, not_) * (1 - ramp(g, end - 6, end + 6))
    m = m.plus({"+headr": lambda g: (1.0, (0.0, shake(g), 0.0))})
    S.person("pal", look=PAL, keys=[(f0 - 20, {"look": (0.0, -0.40, 0.62)}, 1), (told, {"look": (1.0, -0.75, 1.35)}, 10)], **m)
    S.track("tip", tip)
    S.track("page", lambda g: page(g) @ Vector((0.02, 0.02, 0)))
    S.track("touch", shoulder)
    S.track("ball", lambda g: put_b @ low_ball(not_)(g))
    if S.ghost:
        return
    places.meadow(S, time="evening", family=False)
    ring_at(S)
    k = Kit()
    wood, blk = Q.grain("old_bench", (0.13, 0.085, 0.05), (0.33, 0.24, 0.15), scale=9, axis=(0.5, 8, 8), bump=0.4, dist=0.002, rough=0.7), col("bench_iron", (0.016, 0.018, 0.018), rough=0.45, metal=0.6)
    for i in range(3):
        k.box((2.1, 0.105, 0.036), (0.05, -0.115 + 0.115 * i, seat - 0.018), wood, 0.006)
    for s in (-0.75, 0.85):
        k.box((0.06, 0.34, 0.04), (s, 0, seat - 0.055), blk, 0.005).box((0.06, 0.05, seat - 0.07), (s, -0.13, (seat - 0.07) / 2), blk, 0.005).box((0.06, 0.05, seat - 0.07), (s, 0.13, (seat - 0.07) / 2), blk, 0.005)
    k.ob("camp_bench")
    note = notebook()
    S.move(note, page)
    ink = lambda name, pts, u: trace(S, name, pts, (0.030, 0.030, 0.034), 1.0, 0.00075, reveal=u, n=5)
    for ob in (ink("cross_ink", [top(p) for p in smooth_pts(cross)], uc), ink("arm_ink", [top(p) for p in smooth_pts(armline)], lambda g: ua(g) if g >= c1 else -0.01)):
        S.move(ob, page)
    pencil = Kit().tube([(0, 0, 0), (0, 0, 0.004), (0, 0, 0.018), (0, 0, 0.150)], 0.0036, Q.grain("pencil", (0.62, 0.36, 0.03), (0.80, 0.50, 0.06), scale=60, bump=0.05, rough=0.35), n=6, radii=[0.08, 0.3, 1, 1]).ob("pencil")

    def pencil_m(g):
        pw = ramp(g, told - 2, told + 4)
        mh = Matrix.Translation(tip(g)) @ put_a.to_3x3().to_4x4() @ turn(x=-38, y=-24)
        mr = page(g) @ Matrix.Translation(Vector((armline[-1].x - 0.015, armline[-1].y - 0.015, 0.012))) @ turn(x=88, z=28)
        if pw <= 0.0:
            return mh
        if pw >= 1.0:
            return mr
        return Matrix.Translation(mh.translation.lerp(mr.translation, pw)) @ mh.to_quaternion().slerp(mr.to_quaternion(), pw).to_matrix().to_4x4()
    S.move(pencil, pencil_m)
    iron(S, lambda g: put_b @ low_ball(not_)(g))
    face_light((-1.7, 1.3, 1.7), (-0.2, 0, 1.0), 14, 0.8, (1.0, 0.66, 0.40))
    face_light((0.3, -1.9, 2.0), (0, -0.1, 0.9), 10, 1.2, (0.62, 0.72, 1.0))


def smooth_pts(pts, k=6):
    e = [2 * pts[0] - pts[1], *pts, 2 * pts[-1] - pts[-2]]
    out = []
    for i in range(1, len(e) - 2):
        a, b, c, d = e[i - 1:i + 3]
        out += [0.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3) for u in (j / k for j in range(k))]
    return [*out, pts[-1]]


def low_ball(f):
    """Quả tạ trên tay người to: từ ngang ngực hạ xuống đùi khi nghe lời bạn (toạ độ của chính anh)."""
    return lambda g: Vector((-0.10, -0.34, 1.02)).lerp(Vector((-0.10, -0.345, 0.660)), ramp(g, f - 2, f + 16))


def lowered(m, f, _S, put):
    ball = low_ball(f)
    m = m.but("R", **moves.hand_on(lambda g: put @ ball(g), "R", had=(0.12, -1, 0.05), hap=(0, 0.1, 1), root=m["root"], body=m.pose, curl=0.40))
    return m.but("L", **moves.hand_on(lambda g: put @ (ball(g) + Vector((0.085, 0.0, -0.015))), "L", had=(-0.60, -0.8, 0.05), hap=(-0.75, 0.1, 0.6), root=m["root"], body=m.pose, curl=0.35))


def notebook():
    """Sổ lò xo: trang ô vuông nhạt đầy đường cong bút chì. Gốc: tâm trang phải, giấy ngửa +z."""
    k, pg, lead = Kit(), col("graph_paper", (0.74, 0.73, 0.67), rough=0.9), col("pencil_lead", (0.10, 0.10, 0.11), rough=0.6)
    k.box((0.300, 0.205, 0.010), (0.0, 0, 0.0), col("note_cover", (0.05, 0.09, 0.07), rough=0.6), 0.002).box((0.290, 0.198, 0.0046), (0.0, 0, 0.0056), pg, 0.0006)
    grid = col("grid_blue", (0.42, 0.52, 0.60), rough=0.9)
    for i in range(28):
        k.box((0.00035, 0.194, 0.0001), (-0.138 + 0.0102 * i, 0, 0.0080), grid)
    for i in range(19):
        k.box((0.286, 0.00035, 0.0001), (0, -0.092 + 0.0102 * i, 0.0080), grid)
    for i in range(22):
        k.lathe([(0.0042, -0.0006), (0.0050, 0), (0.0042, 0.0006)], col("wire", (0.5, 0.5, 0.5), rough=0.25, metal=1.0), (-0.134 + 0.0128 * i, 0.099, 0.004), "X", 12)
    for x0, y0, sx, degs in ((-0.066, -0.020, 0.0060, (32, 38, 45)), (-0.125, -0.080, 0.0042, (30, 41)), (0.020, -0.080, 0.0046, (25, 35, 50))):
        k.tube([(x0 - 0.006, y0, 0.0082), (x0 + 0.115, y0, 0.0082)], 0.00045, lead, n=4)
        for d in degs:
            t1 = reach(13.7, d, 2.0)[1]
            k.tube([(x0 + 13.7 * math.cos(math.radians(d)) * t * sx * 0.92, y0 + sx * 1.15 * (2.0 + 13.7 * math.sin(math.radians(d)) * t - GRAV * t * t / 2) - 0.002, 0.0082) for t in np.linspace(0, t1, 26)], 0.00050 if d != 45 else 0.00080, lead, n=4)
    for i in range(5):
        k.tube([(-0.130 + 0.010 * j, 0.080 - 0.012 * i + 0.0014 * math.sin(j * 2.3 + i), 0.0082) for j in range(5 + (i * 3) % 4)], 0.00045, lead, n=4)
    root = Q.empty("notebook")
    k.ob("notebook_body", root)
    return root


def ring_at(S):
    """Vòng ném nằm xa hơn, phía mặt trời, nên hai người ngồi trên ghế nhìn về nó."""
    k, conc = Kit(), Q.grain("old_conc", (0.17, 0.165, 0.155), (0.33, 0.32, 0.295), scale=22, bump=0.5, dist=0.003, rough=0.9)
    at = (0.7, 4.6, 0.0)
    k.lathe([(0, 0.030), (1.0675, 0.030), (1.0675, 0.0)], conc, at, n=64).lathe([(1.0675, 0.0), (1.0675, 0.046), (1.082, 0.046), (1.082, 0.0)], col("rim_old", (0.40, 0.38, 0.35), rough=0.4, metal=0.8), at, n=80)
    k.grid([[(at[0] + r * math.sin(a), at[1] + r * math.cos(a), z) for r, z in ((1.078, 0.03), (1.078, 0.130), (1.19, 0.130), (1.19, 0.02))] for a in np.linspace(-0.56, 0.56, 20)], col("board_old", (0.60, 0.57, 0.50), rough=0.7), smooth=False)
    white = col("lime_white", (0.62, 0.61, 0.56), rough=0.95)
    for s in (-1, 1):
        a = math.radians(17.46) * s
        k.box((0.055, 24, 0.004), (at[0] + 13.2 * math.sin(a), at[1] + 13.2 * math.cos(a), 0.012), white, 0, (0, 0, -a))
    k.ob("far_ring")
    places.grass(S, "rough", (-6, 6, -5, 8), 120, 0.075, None, falloff=5, colors=((0.040, 0.075, 0.018), (0.150, 0.185, 0.050)), wind=4)


STAGES = {"c03a": final(0), "c03b": final(1), "c03c": final(2), "c03seat": c03seat, "c04": c04, "c05": c05}
_ = (COOL, along, dust, fire, lens, lerp, lru_cache, one, st, streak, tuck)
