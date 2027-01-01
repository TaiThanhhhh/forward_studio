"""D-057 — phim throwing, vòng ném sân trường ban ngày: cú ném dốc mở phim, quả tạ hay cuốn sách, hai đường cong, đẩy tới hay đẩy lên, ba độ dốc, cú ném thấp, khép vòng."""
import math
from types import SimpleNamespace as NS

import moves
import numpy as np
import props as Q
from throwing_kit import (
    COOL,
    FPS,
    UP,
    WARM,
    Kit,
    Matrix,
    Vector,
    arc,
    col,
    crew,
    face_light,
    flag,
    iron,
    kayla,
    lawn,
    mood,
    ramp,
    retime,
    school,
    sod,
    speed,
    streak,
    trace,
    turn,
)

STEEP, LOW = 52.0, 38.0
WIDE = 13.7                                                                        # m/s, tốc độ trung bình của lượt chung kết 1972 (nguồn S1): dùng cho hai đường 45° và 42°


def opening(S, r0):
    """Cú ném đầu phim và cũng là khung cuối: bóng rời tay ở khung r0."""
    m = moves.shot_put(r0, angle=STEEP, speed=speed(STEEP), face="strain")
    down = m.landing
    keys = [(r0 - 2, {**mood("strain", 0.9), "look": tuple(m.ball(r0 + 6))}, 2)]
    keys += [(r0 + f, {"look": tuple(m.ball(r0 + f + 2))}, 3) for f in range(4, int(down - r0) + 1, 3)]
    keys += [(r0 + 12, mood("curious", 0.7, brow=0.7, jaw=0.15), 8), (r0 + 34, mood("focus", 0.8, jaw=0.15), 8), (down + 1, mood("doubt", 0.9, sad=1.0, tilt=0.9, jaw=0.08), 6)]
    kayla(S, m, keys)
    S.track("ball", m.ball)
    S.track("land", lambda _g: m.ball(down + 2))
    crew(S)
    if S.ghost:
        return
    school(S)
    iron(S, m.ball)
    p = m.ball(down + 2)
    sod(S, (p.x, p.y, 0), down)
    flag(S, (-0.46, p.y - 0.95, 0), h=0.42)
    lawn(S, "drop_lawn", -3, 3, p.y - 3.2, p.y + 3.0, (0, p.y - 0.6), density=230, falloff=1.6)
    streak(S, "steep_streak", m.ball, r0, until=down, span=4.0, power=2.0, r=0.016)
    face_light((1.6, -3.4, 2.1), (0, -0.7, 1.5), 26, 1.2)


def c01(S):
    """Cú ném dốc: bóng vừa rời tay, leo lên nắng, rơi trước lá cờ."""
    opening(S, S.f("C01", 0) - 4)


def c16end(S):
    """Khung cuối khớp khung đầu: xoay, đẩy, bóng rời tay."""
    opening(S, S.f("C16", 1) - 3)


# ================================================================ C06
def plank(at, yaw=0.0, seat=0.43, wide=1.5):
    wood, blk = Q.grain("plank_wood", (0.20, 0.115, 0.055), (0.42, 0.27, 0.15), scale=9, axis=(0.5, 8, 8), bump=0.2, dist=0.001, rough=0.55, coat=0.1), col("plank_leg", (0.030, 0.032, 0.035), rough=0.45, metal=0.5)
    k = Kit()
    for i in range(3):
        k.box((wide, 0.105, 0.032), (0, -0.112 + 0.112 * i, seat - 0.016), wood, 0.006)
    for s in (-1, 1):
        x = s * (wide / 2 - 0.16)
        k.box((0.05, 0.33, 0.035), (x, 0, seat - 0.05), blk, 0.005)
        for q in (-1, 1):
            k.box((0.045, 0.045, seat - 0.05), (x, q * 0.14, (seat - 0.05) / 2), blk, 0.005)
    ob = k.ob("plank")
    ob.location, ob.rotation_euler = at, (0, 0, math.radians(yaw))
    return ob


def textbook(name="textbook"):
    """Sách vật lý mở: hai trang cong nhẹ, đường ném in sẵn, vài dòng xám không đọc được. Gốc: giữa gáy, trang ngửa lên +z, mép trên sách ở −y."""
    k, pg, cov = Kit(), Q.grain("page_white", (0.62, 0.60, 0.54), (0.78, 0.765, 0.70), scale=30, bump=0.05, dist=0.0002, rough=0.85), col("cover_teal", (0.02, 0.13, 0.17), rough=0.5)
    up = lambda x: 0.016 * math.sin(min(1.0, abs(x) / 0.16) * math.pi) ** 0.8 * (1 - 0.35 * abs(x) / 0.17) + 0.006
    for s in (-1, 1):
        k.grid([[(s * x, y, up(x)) for y in (-0.115, 0.115)] for x in np.linspace(0.0, 0.168, 18)], pg)
        k.grid([[(s * x, y, z) for z in (0.0, up(x))] for x in np.linspace(0.0, 0.168, 18) for y in (-0.115,)], pg).grid([[(s * x, 0.115, z) for z in (0.0, up(x))] for x in np.linspace(0.0, 0.168, 18)], pg)
        k.box((0.176, 0.238, 0.003), (s * 0.088, 0, -0.002), cov, 0.001)
    ink, red = col("print_grey", (0.30, 0.30, 0.31), rough=0.9), col("print_red", (0.60, 0.10, 0.03), rough=0.8)
    for i in range(9):                                                             # khối chữ: dải xám mờ
        for s in (-1, 1):
            if s < 0 and i > 3:
                continue
            w = 0.120 - 0.030 * (i % 4 == 3)
            pts = [(s * 0.022 + (x if s > 0 else x - 0.120), 0.085 - 0.021 * i, 0) for x in np.linspace(0, w, 7)]
            k.tube([(x, -y, up(x) + 0.0003) for x, y, _z in pts], 0.0011, ink, n=4)
    pts = [(-0.150 + 0.125 * u, 0.050 + 0.0 * u, 4 * 0.055 * u * (1 - u)) for u in np.linspace(0, 1, 26)]
    k.tube([(x, 0.085 - h, up(x) + 0.0006) for x, _y, h in pts], 0.0016, red, n=5).tube([(x, 0.085, up(x) + 0.0004) for x in np.linspace(-0.155, -0.015, 8)], 0.0010, ink, n=4)
    root = Q.empty(name)
    return NS(root=root, body=k.ob(f"{name}_body", root))


def c06(S):
    """Trên ghế cạnh vòng: sách trên gối trái, quả tạ lăn tới chạm giày phải; cô nhìn bên này, bên kia, rồi vươn tới quả tạ."""
    at, yaw = Vector((1.75, 1.55, 0)), 8.0
    who, right, end = S.f("C06", "who"), S.f("C06", "right"), S.f("C06", 1)
    m = moves.sit_to_stand(end - 6, seat=0.43, at=at, yaw=yaw)
    put = moves.place(at, yaw)
    foot, knee = Vector((-0.115, -0.505, 0)), Vector((0.13, -0.36, 0.565))
    book = lambda g: put @ (knee + Vector((0, 0, 0.0)))
    m = m.but("arms", **moves.hand_on(lambda g: put @ (knee + Vector((0.155, 0.03, 0.010))), "L", had=(-0.35, -1, 0.0), hap=(-0.6, 0, 0.75), root=m["root"], body=m.pose, curl=0.55),
              **moves.hand_on(lambda g: put @ Vector((-0.20, -0.30, 0.60)), "R", had=(0.15, -1, -0.25), hap=(0.1, 0, -1), root=m["root"], body=m.pose, curl=0.30))
    end_ball = foot + Vector((-0.112, 0.02, 0.0600))
    far = lambda g: max(0.0, who - g) / FPS
    path = lambda g: put @ (end_ball + Vector((-0.72, -0.55, 0)) * (far(g) * 0.75 + far(g) ** 2 * 0.9) + Vector((-0.024, -0.014, 0)) * ramp(g, who, who + 5))
    S.track("ball", path)
    S.track("book", book)
    S.track("shoe", lambda _g: put @ (foot + Vector((0, 0, 0.05))))
    kayla(S, m, [(who - 30, {**mood("focus", 0.4), "look": tuple(put @ (knee + Vector((0, 0, 0.02))))}, 1), (who + 2, {"look": tuple(put @ end_ball), **mood("surprise", 0.45, jaw=0.05)}, 5), (right - 2, {"look": tuple(put @ knee), **mood("doubt", 0.8)}, 5),
                 (right + 9, {"look": tuple(put @ end_ball), **mood("curious", 0.5, smile=0.5)}, 6)])
    crew(S, skip=("watch", "coach"))
    if S.ghost:
        return
    school(S)
    plank(at + Vector((0, 0.05, 0)), yaw)
    spin = lambda g: Matrix.Rotation((path(g) - path(who)).length / 0.0605 * (-1 if g < who else 0.4), 4, Vector((-0.55, 0.72, 0)))
    iron(S, lambda g: Matrix.Translation(path(g)) @ spin(g))
    t = textbook()
    S.move(t.root, lambda g: put @ Matrix.Translation(knee) @ turn(x=-8, y=6, z=6 + 0.8 * math.sin(g / 21)))
    face_light((2.3, -1.6, 1.9), at + Vector((0, -0.2, 1.1)), 24, 1.0)


# ================================================================ C07
ORIGIN = Vector((-0.02, -0.80, 2.15))                                               # tâm bóng khi "rời tay ở khoảng 7 feet"


def c07(S):
    """Thời gian đứng lại: quả tạ treo ngay trên đầu ngón tay; thước ánh sáng 7 nấc; đường 45° rơi ngắn hơn rồi gấp xuống đường 42°."""
    a, b, d = S.f("C07", "seven"), S.f("C07", "trims"), S.f("C07", "forty-two")
    R0 = S.f("C07", 0) + 40
    m = moves.shot_put(R0, angle=44, speed=9.0, size=1.07)
    m = retime(m, lambda g: R0 + 0.4 + 0.004 * (g - R0))
    kayla(S, m, [(0, {**mood("strain", 0.7), "look": (0.0, -3.2, 3.3)}, 0)], size=1.07)
    ball = Vector((m.p0.x, m.p0.y - 0.16, ORIGIN.z))
    lift = lambda g: ball + UP * 0.006 * math.sin(g / 14)
    S.track("ball", lift)
    steep, flat = arc(ball, WIDE, 45, 120), arc(ball, WIDE, 42, 120)
    S.track("land", lambda _g: flat[-1].lerp(steep[-1], 0.5))
    crew(S)
    if S.ghost:
        return
    school(S)
    iron(S, lift)
    face_light((1.8, -3.2, 2.0), (0, -0.7, 1.5), 24, 1.2)
    r = lambda g: ramp(g, a - 8, a + 16)                                            # thước ánh sáng: bảy nấc, mỗi nấc 1 foot
    foot = Vector((ball.x, ball.y, 0.012))
    trace(S, "plumb", [foot + UP * (ball.z - 0.07) * u for u in np.linspace(0, 1, 40)], COOL, 4.0, 0.006, reveal=r)
    for i in range(8):
        z = 0.012 + 0.3048 * i
        trace(S, f"rung{i}", [foot + UP * (z - 0.012) + Vector((x, 0, 0)) for x in np.linspace(-0.085, 0.085, 4)], COOL, 4.0, 0.005, fade=lambda g, i=i: ramp(g, a - 8 + 3 * i, a - 4 + 3 * i))
    ring = [foot + Vector((math.cos(q), math.sin(q), 0)) * 0.16 for q in np.linspace(0, math.tau, 40)]
    trace(S, "spot", ring, COOL, 3.0, 0.006, fade=lambda g: ramp(g, a - 10, a - 2))
    fold = lambda g: ramp(g, d - 2, d + 12)
    grow = lambda g: ramp(g, b - 12, b + 9)
    s = trace(S, "arc45", steep, COOL, 4.5, 0.040, reveal=grow, fade=lambda g: 1 - 0.9 * ramp(g, d + 8, d + 16), thin=0.22)
    trace(S, "arc42", flat, WARM, 5.0, 0.040, reveal=grow, thin=0.22)
    s.shape_key_add(name="Basis")
    key = s.shape_key_add(name="fold")
    n = len(steep)
    for i, v in enumerate(key.data):
        v.co = v.co + (flat[i * n // len(key.data)] - steep[i * n // len(key.data)])
    S.value(key, "value", fold)
    for name, pts, color in (("g45", steep, COOL), ("g42", flat, WARM)):            # hai quả bóng ánh sáng chạm cỏ: cách nhau 9 cm
        k = Kit().ball((0, 0, 0), 0.0605, col(f"{name}_glow", color, glow=0.75, rough=0.5), 24).ob(name)
        k.visible_shadow = False
        S.move(k, lambda g, pts=pts: Matrix.Translation(pts[min(119, int(119 * grow(g)))] + UP * 0.055) @ Matrix.Scale(1.0 if grow(g) > 0.04 else 1e-4, 4), scale=True)
    p = flat[-1]
    lawn(S, "far_lawn", -2.0, 2.0, p.y - 2.2, p.y + 2.2, (0, p.y), density=230, falloff=1.4)


STAGES = {"c01": c01, "c06": c06, "c07": c07, "c16end": c16end}
