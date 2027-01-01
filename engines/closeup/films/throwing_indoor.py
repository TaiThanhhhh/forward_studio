"""D-057 — phim throwing: lớp học (đường phấn 45°, khẩu pháo đồng trên bàn thầy), phòng tạ của trường, ném biên và nhảy xa."""
import math

import moves
import numpy as np
import places
import props as Q
import rig as R
from throwing_kit import (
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
    col,
    dust,
    face_light,
    fire,
    iron,
    kayla,
    lens,
    lerp,
    light_mat,
    mood,
    one,
    ramp,
    streak,
    trace,
    turn,
)

TEACH = {"build": "man", "skin": "#c89472", "hair": "#6f6a63", "hairdo": "short", "beard": "moustache", "glasses": "#1b1b1d", "top": "shirt_rolled:#b9cbd6", "tie": "#7a2f22", "bottom": "trousers:#4a4438", "shoes": "sneakers:#3a2c22"}
PUPILS = [{"build": "teen", "skin": "#d8a583", "hair": "#6b4526", "hairdo": "long", "top": "sweater:#8a5a86", "bottom": "jeans"}, {"build": "teen", "skin": "#6b4028", "hair": "#120c08", "hairdo": "buzz", "top": "tee:#c9a23a", "bottom": "jeans"},
          {"build": "teen", "skin": "#c8906a", "hair": "#1a100a", "hairdo": "short", "top": "overshirt:#4b6a58", "bottom": "jeans"}, {"build": "woman", "skin": "#8a5a3c", "hair": "#17100c", "hairdo": "curly", "top": "tee:#c2543a", "bottom": "jeans"},
          {"build": "teen", "skin": "#d8a583", "hair": "#b98a4a", "hairdo": "bob", "top": "tee:#3f7f8c", "bottom": "jeans"}, {"build": "man", "skin": "#c08a66", "hair": "#2a1a10", "hairdo": "short", "top": "hoodie:#5b6472", "bottom": "jeans"}]
SEATS = ((-2.58, -3.12, 0), (-2.02, -3.12, 1), (-0.28, -3.12, 2), (2.02, -3.12, 3), (-0.28, -4.62, 4), (2.58, -4.62, 5), (-2.02, -4.62, 3), (0.28, -6.12, 0))
RANGE, FROM = 2.45, Vector((-2.35, 1.72, 1.12))                                     # đường ném 45° vẽ trên bảng: tầm 2,45 m
V45 = math.sqrt(GRAV * RANGE)


def on_board(u, y=1.8815):
    """Điểm của đường phấn 45° (u = 0..1 theo bề ngang)."""
    return Vector((FROM.x + RANGE * u, y, FROM.z + RANGE * u * (1 - u)))


def chart(k, mx):
    """Mặt đất, vạch chia, góc 45°, vài nét tính mờ; đường cong chính vẽ riêng để hiện dần."""
    chalk = col("chalk", (0.74, 0.74, 0.70), rough=1.0)
    b = lambda x, z: (x + 0.35, 0, z - 1.62)
    k.tube([b(-2.42, 1.12), b(1.35, 1.12)], 0.0045, chalk, n=5, mx=mx)
    for i in range(13):
        k.tube([b(-2.35 + 0.28 * i, 1.09), b(-2.35 + 0.28 * i, 1.12)], 0.0025, chalk, n=4, mx=mx)
    k.tube([b(-2.35, 1.12), b(-1.55, 1.92)], 0.0022, chalk, n=4, mx=mx).tube([b(-2.35 + 0.34 * math.cos(q), 1.12 + 0.34 * math.sin(q)) for q in np.linspace(0, math.pi / 4, 12)], 0.0035, col("chalk_yellow", (0.85, 0.58, 0.12), rough=1.0), n=4, mx=mx)
    k.tube([b(0.95, 1.62), b(0.95, 1.98), b(0.93, 1.93)], 0.0033, chalk, n=4, mx=mx).tube([b(0.95, 1.62), b(1.42, 1.62), b(1.37, 1.64)], 0.0033, chalk, n=4, mx=mx).tube([b(0.95 + 0.33 * u, 1.62 + 0.33 * u) for u in (0, 1)], 0.0045, col("chalk_yellow", (0.85, 0.58, 0.12)), n=4, mx=mx)


def pupils(S, skip=(), cheer=None, only=None):
    for i, (x, y, who) in enumerate(SEATS):
        if i in skip or (only and i not in only):
            continue
        m = moves.extras_cycle("sit", 0.13 * i + 0.05, seat=0.45, at=(x, y, 0), yaw=180, look=(0, -6, 1.5))
        if cheer and i in (0, 2, 3, 5, 6):
            m = moves.gesture(m, "cheer" if i != 6 else "clap", cheer + 2 * i, 40)
        S.person(f"pupil{i}", look=PUPILS[who], extra=True, **m)


def curve_line(S, reveal=None):
    return trace(S, "chalk_curve", [on_board(u) for u in np.linspace(0, 1, 90)], (0.86, 0.86, 0.80), 0.85, 0.0060, reveal=reveal)


def c02draw(S):
    """Thầy vẽ nốt nửa cuối đường cong; bụi phấn trong nắng."""
    f0, cls = S.f("C02", 0), S.f("C02", "class")
    u = along([(f0 - 6, 0.50), (cls + 4, 0.985), (cls + 30, 1.0)])
    tip = lambda g: on_board(u(g), 1.872)
    root = lambda g: moves.place((tip(g).x - 0.33, 1.22, 0), 176)
    base = {**moves.STAND, "look": (0, -0.7, 1.5)}
    m = moves.Move(base, {}, root).plus(moves.idle("relaxed", 3, arms=False, shift=False, look=False))
    m = m.but("R", **moves.hand_on(lambda g: tip(g) + Vector((0.0, -0.035, -0.012)), "R", had=(0.05, -0.75, 0.65), hap=(0.55, -0.75, -0.35), root=root, body=m.pose, curl=0.72))
    m = m.but("L", **moves.hand_on(lambda g: root(g) @ Vector((0.27, -0.10, 0.98)), "L", had=(-0.2, -0.6, -0.8), hap=(-1, 0, 0.1), root=root, body=m.pose, curl=0.5))
    S.person("teach", look=TEACH, keys=[(f0 - 20, {**mood("calm", smile=0.4)}, 1)], **m)
    S.track("tip", tip)
    pupils(S, only=(2, 4))
    if S.ghost:
        return
    places.classroom(S, time="morning", cannon=False, chart=chart)
    curve_line(S, u)
    stick = Kit().lathe([(0, 0), (0.0045, 0.0), (0.0052, 0.004), (0.0052, 0.062), (0, 0.062)], col("chalk", (0.74, 0.74, 0.70), rough=1.0), n=12).ob("stick")
    S.move(stick, lambda g: Matrix.Translation(tip(g)) @ turn(x=62, y=14))
    for i in range(5):
        a = f0 - 6 + 6 * i
        dust(S, [(a, tip(a) + Vector((0, -0.02, 0)), Vector((0.10, -0.25, -0.35)), 0.030)], name=f"cd{i}", color=(0.85, 0.85, 0.80), k=0.30, life=0.9)
    face_light((0.6, -0.4, 2.3), (-0.6, 1.8, 1.5), 26, 0.8)


def c02toss(S):
    """Viên giấy vo bay đúng theo đường phấn, rơi vào thùng; nửa lớp reo."""
    go = S.f("C02", "forty-five") - 1
    fly = moves.ballistic(FROM, Vector((V45, 0, V45)) * math.sqrt(0.5), GRAV, go, 0.11)
    at, yaw = Vector((-2.74, 1.40, 0)), 90.0
    m = act_move([(go - 24, {"pel": (0, 0, 0.880), "pelr": (4, 0, 0)}), (go - 8, {"pel": (0, 0.05, 0.835), "pelr": (15, 6, 0), "ch": (8, 8, 0)}), (go + 3, {"pel": (0, -0.05, 0.882), "pelr": (3, -6, 0), "ch": (-3, -8, 0)}), (go + 20, {"pelr": (0, 0, 0), "ch": (0, 0, 0)})],
                 left=[(go - 24, {"elbow": 40}), (go + 26, {"elbow": 30}), (go + 32, {"flex": 120, "abd": 24, "elbow": 80, "curl": 1.0})], at=at, yaw=yaw, seed=5)
    root = m["root"]
    back = Vector((-3.02, 1.66, 0.80))
    hand = along([(go - 24, 0.0), (go - 9, -0.35), (go, 1.0)])

    def ball(g):
        if g >= go:
            return fly(g)
        a = Vector((-2.72, 1.60, 0.98))
        w = hand(g)
        return a.lerp(back, -w / 0.35) if w <= 0 else back.lerp(FROM, w) - UP * 0.07 * math.sin(math.pi * w)
    after = lambda g: FROM + Vector((0.10, -0.04, 0.34)) * ramp(g, go, go + 6) - Vector((0.24, 0.02, 0.62)) * ramp(g, go + 10, go + 34)
    grab = lambda g: ball(g) if g < go else after(g)
    m = m.but("R", **moves.hand_on(grab, "R", had=lambda g: Vector((0.05, -0.7, -0.7)).lerp(Vector((0.05, -0.6, 0.8)), ramp(g, go - 8, go + 5) - 0.8 * ramp(g, go + 10, go + 34)), hap=lambda g: Vector((0.1, -0.7, 0.7)).lerp(Vector((0, -0.8, -0.6)), ramp(g, go - 4, go + 6)),
              root=root, body=m.pose, curl=lambda g: 0.75 - 0.65 * ramp(g, go - 2, go + 2)))
    S.person("teach", look=TEACH, keys=[(go - 40, {**mood("focus", 0.7), "look": (0.0, -3.4, 1.2)}, 1), (go + 5, {**mood("curious", 0.8), "look": (0.0, -2.2, 1.7)}, 6), (go + 27, mood("joy", 1.0), 5)], **m)
    S.track("ball", ball)
    pupils(S, cheer=go + 26)
    if S.ghost:
        return
    places.classroom(S, time="morning", cannon=False, chart=chart)
    curve_line(S)
    p = Q.protractor()
    p.root.location = (FROM.x, 1.868, FROM.z)
    crumple = Kit()
    rnd = R.rng(3)
    crumple.ball((0, 0, 0), 0.040, col("paper_ball", (0.80, 0.79, 0.74), rough=0.9), 14)
    ob = crumple.ob("paper_ball")
    for v in ob.data.vertices:
        v.co = v.co * rnd.uniform(0.80, 1.14)
    ob.data.polygons.foreach_set("use_smooth", [False] * len(ob.data.polygons))
    S.move(ob, lambda g: Matrix.Translation(ball(g)) @ turn(x=9 * (g - go) if g > go and g < go + 28 else 0, z=14 * min(28, max(0, g - go))))
    land = fly(go + 60)
    k, wire = Kit(), col("bin_green", (0.035, 0.10, 0.085), rough=0.45)
    k.lathe([(0, 0.004), (0.115, 0.004), (0.150, 0.31), (0.157, 0.315), (0.157, 0.325), (0.146, 0.322), (0.112, 0.012), (0, 0.012)], wire, (land.x, land.y, 0), n=40)
    for i in range(4):
        k.ball((land.x + 0.05 * math.cos(i * 1.7), land.y + 0.05 * math.sin(i * 1.7), 0.05), 0.038, col("paper_ball", (0.80, 0.79, 0.74), rough=0.9), 9)
    k.ob("bin")
    streak(S, "paper_tail", ball, go, until=go + 26, span=6.0, power=1.4, r=0.014, color=(1.0, 0.92, 0.75))
    face_light((-1.2, -0.3, 2.4), (-2.4, 1.6, 1.4), 26, 0.9)


def c02note(S):
    """Kayla hàng ghế thứ hai chép đường cong, gạch chân hai lần, gật đầu."""
    a = S.f("C02", "degrees") - 6
    at = Vector((0.28, -4.62, 0))
    put = moves.place(at, 180)
    page = Vector((0.24, -4.155, 0.7385))
    low = lambda u: page + Vector((-0.062 + 0.124 * u, -0.012 + 0.124 * u * (1 - u) * 1.0, 0.0095))
    under = [[page + Vector((-0.066 + 0.132 * u, -0.030 - 0.010 * j + 0.0015 * math.sin(u * 7 + j), 0.0095)) for u in np.linspace(0, 1, 16)] for j in range(2)]
    t = (a + 2, a + 13, a + 17, a + 21, a + 24, a + 28)

    def tip(g):
        if g < t[1]:
            return low(ramp(g, t[0], t[1]))
        if g < t[2]:
            return low(1).lerp(under[0][0], ramp(g, t[1], t[2])) + UP * 0.008 * math.sin(math.pi * ramp(g, t[1], t[2]))
        if g < t[3]:
            return under[0][0].lerp(under[0][-1], ramp(g, t[2], t[3]))
        if g < t[4]:
            return under[0][-1].lerp(under[1][0], ramp(g, t[3], t[4])) + UP * 0.006 * math.sin(math.pi * ramp(g, t[3], t[4]))
        return under[1][0].lerp(under[1][-1], ramp(g, t[4], t[5]))
    base = moves.seat_pose(0.45, look=(0, -0.45, 0.80))
    m = moves.Move({**base, "sp": (12, 0, 0), "ch": (14, 0, 0)}, {}, lambda _f: put).plus(moves.idle("seated", 6, arms=False, shift=False, look=False))
    m = m.but("R", **moves.hand_on(lambda g: tip(g) + Vector((0.032, -0.052, 0.034)), "R", had=(0.35, -1, -0.22), hap=(0.55, 0.1, -0.8), root=m["root"], body=m.pose, curl=0.80))
    m = m.but("L", **moves.hand_on(lambda _g: page + Vector((-0.125, -0.06, 0.026)), "L", had=(-0.35, -1, -0.05), hap=(-0.1, 0, -1), root=m["root"], body=m.pose, curl=0.25))
    nod = lambda g: 9.0 * math.sin((g - t[5]) / 2.6) * ramp(g, t[5] - 2, t[5] + 3)
    m = m.plus({"+headr": lambda g: (1.0, (nod(g), 0.0, 0.0))})
    kayla(S, m, [(a - 30, {**mood("focus", 0.6), "look": (0.02, -0.46, 0.76)}, 1), (t[3], {**mood("calm", smile=0.55, brow=0.35), "look": (0.0, -2.6, 1.32)}, 7)], look={"bottom": "joggers:#1c2436"})
    S.track("page", lambda _g: page)
    pupils(S, skip=(7,), cheer=a - 6)
    if S.ghost:
        return
    places.classroom(S, time="morning", cannon=False, chart=chart)
    curve_line(S)
    k = Kit().box((0.300, 0.205, 0.008), page + UP * 0.003, col("note_red", (0.42, 0.08, 0.05), rough=0.5), 0.002).box((0.288, 0.196, 0.003), page + UP * 0.0078, col("note_page", (0.76, 0.75, 0.70), rough=0.9), 0.0005)
    for i in range(16):
        k.box((0.280, 0.0004, 0.0001), page + Vector((0, -0.086 + 0.0115 * i, 0.0094)), col("note_rule", (0.40, 0.52, 0.66), rough=0.9))
    k.ob("note")
    ink, n = (0.02, 0.05, 0.22), 40
    trace(S, "ink_curve", [low(u) for u in np.linspace(0, 1, n)], ink, 1.0, 0.0011, reveal=lambda g: ramp(g, t[0], t[1]), n=5)
    for j, (a_, b_) in enumerate(((t[2], t[3]), (t[4], t[5]))):
        trace(S, f"ink_under{j}", under[j], ink, 1.0, 0.0010, reveal=lambda g, a_=a_, b_=b_: ramp(g, a_, b_) if g > a_ else -0.1, n=5)
    pen = Kit().tube([(0, 0, 0), (0, 0, 0.004), (0, 0, 0.018), (0, 0, 0.145)], 0.0040, col("pen_teal", (0.03, 0.28, 0.30), rough=0.3), n=10, radii=[0.10, 0.35, 1, 1]).ob("pen")
    S.move(pen, lambda g: Matrix.Translation(tip(g)) @ turn(x=36, y=30))
    face_light((0.9, -3.0, 1.9), (0.28, -4.3, 1.1), 16, 0.8)


# ================================================================ C09: khẩu pháo đồng trên bàn thầy
GUN, TINY, V9 = Vector((1.30, 0.62, 0.7625)), 0.10, 2.6


def c09(S):
    """Cánh tay Kayla song song nòng pháo; pháo nhả viên bi, nòng ngẩng từng nấc, tốc độ y hệt nhau; viên giữa đi xa nhất, đổ hộp bút."""
    f0, can, just = S.f("C09", 0), S.f("C09", "cannon"), S.f("C09", "just")
    shots = ((can + 1, 20.0), (just + 9, 44.0), (just + 35, 68.0))
    deg = along([(f0, 20.0), (can + 14, 20.0), (just + 2, 44.0), (just + 19, 44.0), (just + 29, 68.0)])
    kick = lambda g: sum(-0.016 * math.exp(-(g - s) / 5.0) * min(1.0, (g - s) / 1.0) for s, _d in shots if g > s)
    gunroot = lambda g: Matrix.Translation(GUN + Vector((kick(g), 0, 0))) @ turn(z=90) @ Matrix.Scale(TINY, 4)
    tilt = lambda d: Matrix.Translation((0, -0.10, 0.92)) @ Matrix.Rotation(-math.radians(d), 4, "X") @ Vector((0, -1.17, 0))
    flights = []
    for s, d in shots:
        p0 = Matrix.Translation(GUN) @ turn(z=90) @ Matrix.Scale(TINY, 4) @ tilt(d)
        v = Vector((math.cos(math.radians(d)), 0, math.sin(math.radians(d)))) * V9
        flights.append((s, d, p0, moves.ballistic(p0, v, GRAV, s, 0.7625 + 0.012), v))

    def marble(i):
        s, _d, p0, fly, v = flights[i]
        hit = fly.end
        rest = fly(hit)

        def fn(g):
            if g <= s:
                return p0 - Vector((0.03, 0, 0.0))
            if g <= hit:
                return fly(g)
            t = (g - hit) / FPS
            stop = 0.060 if i == 1 else 0.10 + 0.03 * i
            return rest + Vector((stop * (1 - math.exp(-t * v.x * 1.6 / max(0.05, stop) * 0.5)), -0.02 * (1 - math.exp(-3 * t)), 0.030 * abs(math.sin(t * 21)) * math.exp(-t * 11)))
        return fn
    balls = [marble(i) for i in range(3)]
    S.track("gun", lambda g: gunroot(g) @ tilt(deg(g)))
    S.track("mid", lambda _g: GUN + Vector((0.45, 0, 0.16)))
    # thầy cúi sau bàn, cằm kê mặt bàn
    base = {**moves.KNEEL, "look": (-0.4, -1.0, 0.95)}
    tz = -0.20
    tp = moves.place((1.86, 1.42, tz), 4)
    t_ = moves.Move(base, {}, lambda _f: tp).plus(moves.idle("curious", 3, arms=False, shift=False, look=False))
    for q, x in (("R", -1), ("L", 1)):
        t_ = t_.but(q, **moves.hand_on(lambda g, x=x: Vector((1.86 + x * 0.21, 1.115, 0.785)), q, had=(-x * 0.35, -1, 0.05), hap=(0, 0.1, -1), root=t_["root"], body=t_.pose, curl=0.35))
    mid = shots[1][0]
    S.person("teach", look=TEACH, keys=[(f0 - 20, {**mood("curious", 0.8, smile=0.5), "look": (0.55, -0.75, 0.95)}, 1), (can + 4, {**mood("joy", 0.9), "look": (0.15, -0.8, 1.1)}, 5), (mid + 6, {"look": (-0.35, -0.8, 1.05), **mood("surprise", 0.6, smile=0.6)}, 5), (mid + 16, mood("joy", 1.0), 5)], **t_)
    # Kayla ngồi đầu bàn, tay duỗi song song nòng pháo
    at, yaw = Vector((0.47, 0.47, 0)), 90.0
    put = moves.place(at, yaw)
    m = moves.Move({**moves.seat_pose(0.46, look=(0.3, -1.2, 1.0)), "ch": (6, 0, 0)}, {}, lambda _f: put).plus(moves.idle("seated", 6, arms=False, shift=False, look=False))
    still = m.pose
    sh = lambda g: put @ (moves.trunk(still(g))[2] @ moves.J["shR"])
    out = lambda g: 0.40 + 0.095 * ramp(g, S.f("C09", "your") - 6, S.f("C09", "arm") + 2)
    way = Vector((math.cos(math.radians(20)), 0, math.sin(math.radians(20))))
    m = m.but("R", **moves.hand_on(lambda g: sh(g) + way * out(g) * (1 - 0.30 * ramp(g, can + 6, can + 24)) - UP * 0.10 * ramp(g, can + 6, can + 24), "R", had=(0, -math.cos(math.radians(20)), math.sin(math.radians(20))), hap=(0, -0.34, -0.94), root=m["root"], body=m.pose, curl=lambda g: 0.95 - 0.8 * ramp(g, S.f("C09", "your") - 6, S.f("C09", "arm")), hold=False))
    kayla(S, m, [(f0 - 20, {**mood("focus", 0.6), "look": (-0.1, -1.2, 1.1)}, 1), (can + 3, {**mood("surprise", 0.7), "look": (0.05, -1.0, 0.95)}, 5)], look={"bottom": "joggers:#1c2436"})
    S.track("fist", lambda g: S.bone("kay", "handR", g) @ moves.J["haR"])
    pupils(S, only=(2, 3))
    if S.ghost:
        return
    places.classroom(S, time="morning", cannon=False, chart=chart)
    curve_line(S)
    gun = Q.cannon("toy", elevation=20.0)
    S.move(gun.root, gunroot, scale=True)
    gun.aim(S, deg)
    steel = col("marble_steel", (0.55, 0.55, 0.57), rough=0.16, metal=1.0)
    for i, (s, _d, p0, fly, _v) in enumerate(flights):
        ob = Kit().ball((0, 0, 0), 0.0115, steel, 24).ob(f"marble{i}")
        S.move(ob, lambda g, i=i, s=s: Matrix.Translation(balls[i](g)) @ Matrix.Scale(1.0 if g >= s else 1e-4, 4), scale=True)
        c = (WARM, (1.0, 0.80, 0.45), COOL)[i]
        total = fly.end - s
        trace(S, f"path{i}", [fly(s + total * u) for u in np.linspace(0, 1, 50)], c, 1.6, 0.0022, reveal=lambda g, s=s, total=total: max(0.0, (g - s) / total))
        streak(S, f"zip{i}", balls[i], s, until=fly.end, span=3.0, power=2.6, r=0.0075, color=c)
        w = Vector((math.cos(math.radians(_d)), 0, math.sin(math.radians(_d))))
        rnd = R.rng(i + 2)
        dust(S, [(s + 0.2 * j, p0 + w * 0.01 * j, w * rnd.uniform(0.25, 1.0) + Vector((rnd.uniform(-0.12, 0.12), rnd.uniform(-0.14, 0.14), rnd.uniform(0.0, 0.16))), rnd.uniform(0.030, 0.062)) for j in range(9)], name=f"smoke{i}", color=(0.72, 0.71, 0.69), k=0.75, life=1.25, grow=0.9)
        fl, vals = light_mat(f"flash{i}", (1.0, 0.62, 0.22), 14.0, fade=lambda g, s=s: 1.0 if 0 <= g - s < 2 else 0.0)
        fo = Kit().lathe([(0.004, 0.0), (0.012, 0.012), (0.007, 0.030), (0.0, 0.055)], fl, n=16).ob(f"flash{i}")
        fo.matrix_world = Matrix.Translation(p0) @ UP.rotation_difference(w).to_matrix().to_4x4()
        for sock, fn in vals.values():
            S.value(sock, "default_value", fn)
    # hộp bút bị viên giữa đánh đổ
    hit = flights[1][3].end + 0.6
    foot = flights[1][3](hit) + Vector((0.052, 0, 0))
    foot.z = 0.7625
    k = Kit().lathe([(0, 0.002), (0.036, 0.002), (0.037, 0.095), (0.034, 0.095), (0.033, 0.006), (0, 0.006)], col("cup_enamel", (0.04, 0.22, 0.24), rough=0.25, coat=0.5), n=36)
    for i in range(7):
        a = i * 0.9
        c = ((0.75, 0.42, 0.03), (0.55, 0.06, 0.03), (0.04, 0.12, 0.35), (0.05, 0.05, 0.05))[i % 4]
        k.tube([(0.012 * math.cos(a), 0.012 * math.sin(a), 0.008), (0.030 * math.cos(a), 0.030 * math.sin(a), 0.165 + 0.012 * (i % 3)), (0.0315 * math.cos(a), 0.0315 * math.sin(a), 0.180 + 0.012 * (i % 3))], 0.0036, col(f"pencil{i % 4}", c, rough=0.4), n=6, radii=[1, 1, 0.1])
    cup = k.ob("pencil_cup")
    fall = lambda g: 90 * ramp(g, hit, hit + 9) - 5 * math.sin(max(0.0, g - hit - 9) * 0.9) * math.exp(-max(0.0, g - hit - 9) / 6) * (g > hit + 9)
    S.move(cup, lambda g: Matrix.Translation(foot + Vector((0.036, 0, 0)) + Vector((0.05, 0.02, 0)) * ramp(g, hit + 6, hit + 22)) @ turn(y=max(0.0, fall(g))) @ Matrix.Translation((-0.036, 0, 0)))
    face_light((1.5, -0.9, 1.9), (1.6, 0.9, 0.95), 20, 1.0)


# ================================================================ C11: phòng tạ của trường
def wet_gym(S):
    g = places.gym(S, time="day", mirror="W")
    places.rain(S, box=(3.0, 9, 6), n=700, center=(6.6, -0.6, 2.5))
    return g


def c11bench(S):
    """Nằm ghế, đẩy đều bốn bánh tạ; bạn đứng đỡ sau đầu."""
    f0, end = S.f("C11", 0), S.f("C11", "than")
    at = Vector((1.55, 0.02, 0))
    m = moves.lift("bench", f0 - 62, 3, down=34, up=26, rest=8, effort=0.35, bench=0.43, at=at)
    push = lambda g: 0.25 + 0.75 * ramp(1 - m.depth(g), 0.02, 0.5) * ramp(g, f0 - 8, f0)
    kayla(S, m, [(f0 - 30, mood("focus", 0.8), 1)], look={"xray": lens(S, ["elR", "shR", (-0.06, -0.10, 1.22), (0.06, -0.10, 1.22), "shL", "elL"], 0.105, [(S.f("C11", "bench") - 7, 0.0), (S.f("C11", "bench") + 3, 1.0), (end + 20, 1.0)])}, hair=None)
    S.track("bar", lambda g: m.bar(g).translation)
    s = act_move([(f0 - 5, {"pel": (0, 0, 0.87), "ch": (12, 0, 0), "pelr": (10, 0, 0)}), (end, {"ch": (9, 0, 0)})], at=(1.55, 1.14, 0), yaw=0, seed=4)
    for q, x in (("R", -1), ("L", 1)):
        s = s.but(q, **moves.hand_on(lambda g, x=x: m.bar(g).translation + Vector((x * 0.12, 0.05, -0.075)), q, had=(-x * 0.12, -1, 0.10), hap=(0, 0.05, 1), root=s["root"], body=s.pose, curl=0.10))
    S.person("spot", look=MATES[1], keys=[(f0 - 20, {**mood("curious", 0.6, smile=0.4), "look": (0, -0.6, 0.9)}, 1)], **s)
    if S.ghost:
        return
    wet_gym(S)
    b = Q.barbell((20, 15), "bench_bar")
    S.move(b.root, m.bar)
    fire(S, "kay", [(("pectoralis",), "RL", push), (("triceps", "deltoid"), "RL", lambda g: 0.85 * push(g))], power=1.6)
    face_light((0.6, -1.4, 2.2), at + UP * 0.8, 26, 0.9)


def c11press(S):
    """Đứng đẩy qua đầu: mất hai bánh mà thanh vẫn run, gối nhún, thở phì rồi cười."""
    f0, end = S.f("C11", "than"), S.f("C11", 1)
    m = moves.lift("press", f0 - 30, 1, down=6, up=42, rest=60, effort=1.0, at=(0.1, -0.2, 0), yaw=8)
    on = lambda g: ramp(g, f0 - 4, f0 + 12)
    shake = lambda g: on(g) * math.sin(g * 1.15)
    m = m.plus({"+pelr": lambda g: (1.0, (0.8 * shake(g + 1), 0, 1.5 * shake(g))), "+pel": lambda g: (1.0, (0.008 * shake(g + 2), 0, -0.010 * abs(shake(g))))})
    kayla(S, m, [(f0 - 40, mood("strain", 0.9), 1), (S.f("C11", "press", 2), mood("pain", 0.8, jaw=0.2), 6), (end - 12, mood("relief", 0.7, jaw=0.5, smile=0.7), 6)])
    bar = lambda g: m.bar(g) @ turn(y=2.4 * shake(g), z=1.1 * shake(g + 3))
    S.track("bar", lambda g: m.bar(g).translation)
    w = moves.gesture(moves.stand("curious", seed=3, at=(-1.25, 1.35, 0), yaw=38), "clap", f0 + 14, 60)
    S.person("spot", look=MATES[1], extra=True, **w)
    if S.ghost:
        return
    wet_gym(S)
    b = Q.barbell((20,), "press_bar")
    S.move(b.root, bar)
    face_light((-0.9, -2.0, 1.7), (0.1, -0.2, 1.6), 26, 0.9)


# ================================================================ C14: sân bóng, hố cát
GREEN = {"build": "man", "skin": "#c08a66", "hair": "#2a1a10", "hairdo": "short", "top": "tee:#1f8a4c", "bottom": "shorts:#15181d", "shoes": "sneakers:#e4e1d8:#d0551f", "socks": "#1f8a4c"}
RED = {"build": "man", "skin": "#8a5a3c", "hair": "#120c08", "hairdo": "buzz", "top": "tee:#c9c3b4", "bottom": "shorts:#2a3a5a", "shoes": "sneakers:#e4e1d8", "socks": "#c9c3b4"}


def c14a(S):
    """Ném biên: hai chân trên đất, bóng sau gáy, lưng cong; bóng rời tay thấp và phẳng, bay qua đầu hậu vệ."""
    f0, near = S.f("C14", 0), S.f("C14", "near")
    let = near - 4
    m = act_move([(f0 - 5, {"pel": (0, 0.02, 0.884), "pelr": (-3, 0, 0), "ch": (-4, 0, 0)}), (let - 14, {"pel": (0, -0.09, 0.850), "pelr": (-13, 0, 0), "sp": (-10, 0, 0), "ch": (-12, 0, 0)}), (let, {"pel": (0, -0.10, 0.874), "pelr": (7, 0, 0), "sp": (9, 0, 0), "ch": (9, 0, 0)}), (let + 10, {"pel": (0, -0.12, 0.868), "pelr": (15, 0, 0), "sp": (12, 0, 0), "ch": (10, 0, 0)}), (let + 30, {"pel": (0, -0.05, 0.884), "pelr": (2, 0, 0), "sp": (0, 0, 0), "ch": (0, 0, 0)})],
                 start={"R": (-0.12, 0.17, 6), "L": (0.12, -0.10, -6)}, seed=4, look=(0, -8, 1.6))
    still = m.pose
    chest = lambda g: moves.trunk(still(g))[2]
    way = moves.through([(f0 - 5, {"p": (0, -0.23, 1.80)}), (f0 + 10, {"p": (0, -0.10, 1.90)}), (let - 14, {"p": (0, 0.19, 1.62)}), (let - 8, {"p": (0, 0.13, 1.74)}), (let, {"p": (0, -0.36, 1.86)})])
    grip_ = lambda g: chest(g) @ Vector(way(min(g, let))["p"])
    p0, v = m["root"](let) @ grip_(let), Vector((0.10, -math.cos(math.radians(30)), math.sin(math.radians(30)))) * 14.5
    fly = moves.ballistic(p0, v, GRAV, let, 0.11)
    ball = lambda g: m["root"](g) @ grip_(g) if g <= let else fly(g)
    mr = m["root"]
    drop = lambda g: ramp(g, let + 8, let + 30)
    for q, x in (("R", -1), ("L", 1)):
        after = lambda g, x=x: chest(g) @ (Vector((x * 0.23, -0.42, 1.56)).lerp(Vector((x * 0.28, -0.24, 0.96)), drop(g)))
        m = m.but(q, **moves.hand_on(lambda g, x=x, after=after: (mr(g) @ grip_(g) + Vector((x * 0.092, 0.035, -0.010))).lerp(mr(g) @ after(g), ramp(g, let, let + 6)), q, had=lambda g, x=x: Vector((-x * 0.25, 0.30, 1)).lerp(Vector((-x * 0.1, -1, -0.1)), ramp(g, let - 9, let + 6)),
                  hap=lambda g, x=x: Vector((-x, -0.35, 0.1)).lerp(Vector((-x * 0.6, 0.0, -0.8)), ramp(g, let - 2, let + 8)), root=m["root"], body=m.pose, curl=0.30, out=0.50))
    S.person("ace", look=GREEN, keys=[(f0 - 20, {**mood("focus", 0.8), "look": (0.4, -7, 1.6)}, 1), (let - 6, mood("strain", 0.9), 5), (let + 12, mood("curious", 0.7), 7)], **m)
    S.track("ball", ball)
    for i, (x, y, kind) in enumerate(((-0.55, -5.4, "cheer"), (0.75, -6.6, "stand"), (-1.0, -8.6, "stand"))):
        w = moves.extras_cycle("stand", 0.3 * i + 0.1, at=(x, y, 0), yaw=180 + 8 * i, look=(0, -5, 2.4))
        S.person(f"foe{i}", look=RED if i != 1 else GREEN, extra=True, **(moves.gesture(w, "cheer", let + 2, 16) if kind == "cheer" else w))
    if S.ghost:
        return
    places.soccer_field(S, time="evening")
    b = Q.soccer_ball()
    S.move(b.root, lambda g: Matrix.Translation(ball(g)) @ turn(x=-14 * max(0.0, g - let)))
    streak(S, "throwin", ball, let, span=4.0, power=1.8, r=0.045)
    face_light((1.6, -2.8, 1.9), (0, 0, 1.6), 40, 1.1, (1.0, 0.84, 0.68))


JUMPER = {"build": "woman", "skin": "#d8a583", "hair": "#3a2414", "hairdo": "ponytail", "top": "longsleeve:#c2452d", "bottom": "leggings:#1b1e27", "shoes": "sneakers:#e4e1d8:#c2452d"}


def c14b(S):
    """Nhảy xa: giậm ván, bay phẳng khoảng 20°, hai chân vươn tới, cát bắn lên."""
    up = S.f("C14", "jumps") + 1
    v, deg = 8.0, 20.0
    vy, vz = v * math.cos(math.radians(deg)), v * math.sin(math.radians(deg))
    m = moves.run(7.2, frm=(0, 7.2 * 60 / FPS), to=(0, -3.0), start=up - 60, effort=0.35)
    y0 = m["root"](up).translation.y
    z0 = moves.act.flat(m.pose(up)["pel"])[2]
    low = 0.44
    air = (vz + math.sqrt(vz * vz + 2 * GRAV * (z0 - low))) / GRAV
    down = up + air * FPS
    t = lambda g: min(air, max(0.0, (g - up) / FPS))
    slide = lambda g: 0.42 * (1 - math.exp(-max(0.0, g - down) / 5.0))
    root = lambda g: Matrix.Translation((0, y0 - vy * t(g) - slide(g), 0))
    pel = lambda g: (0.0, -0.02, (z0 + vz * t(g) - GRAV * t(g) ** 2 / 2) - 0.14 * ramp(g, down, down + 6))
    legs = moves.through([(up - 2, {"R": (-0.10, 0.34, -0.72), "L": (0.10, -0.42, -0.60), "r": (30,), "l": (-10,)}), (up + 6, {"R": (-0.11, 0.05, -0.72), "L": (0.11, -0.46, -0.52), "r": (24,), "l": (-14,)}), (up + 13, {"R": (-0.11, -0.50, -0.38), "L": (0.11, -0.54, -0.36), "r": (-20,), "l": (-20,)}),
                          (down, {"R": (-0.12, -0.70, -0.28), "L": (0.12, -0.70, -0.28), "r": (-28,), "l": (-28,)}), (down + 7, {"R": (-0.14, -0.52, -0.17), "L": (0.14, -0.52, -0.17), "r": (-12,), "l": (-12,)})])
    body = moves.through([(up - 2, {"pelr": (4, 0, 0), "ch": (2, 0, 0)}), (up + 7, {"pelr": (-6, 0, 0), "ch": (-6, 0, 0)}), (up + 14, {"pelr": (10, 0, 0), "sp": (10, 0, 0), "ch": (12, 0, 0)}), (down, {"pelr": (6, 0, 0), "sp": (22, 0, 0), "ch": (20, 0, 0)}), (down + 8, {"pelr": (10, 0, 0), "sp": (24, 0, 0), "ch": (18, 0, 0)}), (down + 24, {"pelr": (4, 0, 0), "sp": (14, 0, 0), "ch": (8, 0, 0)})])
    arm = moves.through([(up - 2, {"flex": 60, "abd": 14, "elbow": 80}), (up + 6, {"flex": 150, "abd": 22, "elbow": 30}), (up + 13, {"flex": 120, "abd": 16, "elbow": 16}), (down, {"flex": 62, "abd": 14, "elbow": 14}), (down + 9, {"flex": 20, "abd": 26, "elbow": 26}), (down + 24, {"flex": 40, "abd": 40, "elbow": 40})])

    def state(g):
        s = {"pel": pel(g), "pelr": (0, 0, 0), "sp": (0, 0, 0), "ch": (0, 0, 0), **one(body(g)), "splayR": 4.0, "splayL": 4.0, "toeR": 0.0, "toeL": 0.0, "mtpR": 0.0, "mtpL": 0.0}
        w, p = legs(g), Vector(s["pel"])
        for q in "RL":
            f = p + Vector(w[q])
            s[f"ft{q}"], s[f"ftr{q}"] = Vector((f.x, f.y, max(0.075, f.z))), (float(w[q.lower()][0]), 0.0, 0.0)
        moves.tether(s)
        c = moves.trunk(s)[2]
        a = one(arm(g))
        for q in "RL":
            s |= moves.arm_fk(c, q, **{**moves.ARM0, **a})
            s[f"curl{q}"] = 0.2
        return s
    fly = moves.Move({**moves.STAND, **{k: x for k, x in state(up).items() if k in moves.STAND}}, moves.drives(state, list(state(up))), root)
    m = moves.blend(m, fly, up - 1, up + 3)
    S.person("jumper", look=JUMPER, keys=[(up - 60, {**mood("focus", 1.0), "look": (0, -8, 1.3)}, 1), (up, mood("strain", 0.9), 4), (down + 4, mood("joy", 0.9), 8)], **m)
    S.track("body", lambda g: Vector((0, y0 - vy * max(-0.6, (g - up) / FPS) if g < up else y0 - vy * t(g) - slide(g), 0.9)))
    S.track("board", lambda _g: Vector((0, y0 - 0.25, 0)))
    S.track("pit", lambda _g: Vector((0, y0 - vy * air - 0.45, 0)))
    for i, (x, y, k) in enumerate(((2.3, y0 - 5.8, "cheer"), (2.7, y0 - 4.7, "clap"), (2.2, y0 - 2.6, "watch"))):
        S.person(f"see{i}", look=MATES[i], extra=True, **moves.extras_cycle(k, 0.3 * i + 0.1, at=(x, y, 0), yaw=90 - 180, size=0.95))
    if S.ghost:
        return
    places.stadium(S, time="evening", field_="none", full=0.2)
    lane = Q.grain("runway", (0.22, 0.040, 0.024), (0.33, 0.075, 0.045), scale=110, bump=0.6, dist=0.003, rough=0.85)
    sand = Q.grain("sand", (0.36, 0.27, 0.165), (0.62, 0.50, 0.34), scale=26, bump=1.0, dist=0.010, rough=0.95)
    white = col("line_white", (0.62, 0.61, 0.57), rough=0.7)
    k = Kit().box((1.25, 36, 0.016), (0, y0 - 1.0 + 18, 0.006), lane)
    for s in (-1, 1):
        k.box((0.05, 36, 0.004), (s * 0.60, y0 - 1.0 + 18, 0.016), white)
    k.box((1.22, 0.20, 0.006), (0, y0 - 0.22, 0.016), white, 0.002).box((1.22, 0.10, 0.007), (0, y0 - 0.37, 0.016), col("plasticine", (0.05, 0.16, 0.12), rough=0.6), 0.002)
    xs, ys = np.linspace(-1.4, 1.4, 50), np.linspace(y0 - 9.5, y0 - 1.6, 130)
    ly = y0 - vy * air - 0.60
    bump = lambda x, y: 0.012 * math.sin(x * 9 + y * 3) * math.sin(y * 7) + 0.010 * math.sin(x * 23 + 1) * math.sin(y * 19) - 0.05 * math.exp(-((x / 0.30) ** 2 + ((y - ly) / 0.36) ** 2)) + 0.045 * math.exp(-(((math.hypot(x / 0.30, (y - ly) / 0.36)) - 1.5) / 0.35) ** 2)
    k.grid([[(x, y, 0.012 + bump(x, y)) for y in ys] for x in xs], sand)
    for s in (-1, 1):
        k.box((0.09, 8.0, 0.06), (s * 1.44, y0 - 5.55, 0.020), col("pit_edge", (0.50, 0.49, 0.45), rough=0.8), 0.01)
    k.box((2.97, 0.09, 0.06), (0, y0 - 9.55, 0.020), col("pit_edge", (0.50, 0.49, 0.45)), 0.01)
    k.ob("jump_pit")
    rnd, grains = R.rng(4), Kit().ball((0, 0, 0), 1.0, sand, 6).mesh("grain_sand")
    for i in range(150):
        a, p = rnd.uniform(-1.2, 1.2), Vector((rnd.uniform(-0.22, 0.22), ly + rnd.uniform(-0.15, 0.25), 0.03))
        vv = Vector((math.sin(a) * rnd.uniform(0.5, 2.4), -math.cos(a) * rnd.uniform(0.6, 3.0), rnd.uniform(0.9, 3.4)))
        at, big, t1 = down - 1 + rnd.uniform(0, 3.5), rnd.uniform(0.004, 0.013), 2 * vv.z / GRAV
        S.move(Q.put(f"sg{i}", grains), lambda g, p=p, vv=vv, at=at, big=big, t1=t1: Matrix.Translation(p + vv * min(t1, max(0.0, (g - at) / FPS)) - UP * GRAV * min(t1, max(0.0, (g - at) / FPS)) ** 2 / 2) @ Matrix.Scale(big if g > at else 1e-4, 4), scale=True)
    dust(S, [(down - 1 + 0.4 * i, Vector((rnd.uniform(-0.2, 0.2), ly + rnd.uniform(-0.2, 0.2), 0.05)), Vector((rnd.uniform(-1.2, 1.2), rnd.uniform(-2.2, 0.2), rnd.uniform(0.4, 1.7))), rnd.uniform(0.16, 0.32)) for i in range(12)], name="sandcloud", color=(0.62, 0.50, 0.34), k=0.75, life=1.0)
    face_light((-2.0, y0 - 5.0, 1.8), (0, y0 - 3.5, 1.0), 40, 1.4, (1.0, 0.84, 0.68))


STAGES = {"c02draw": c02draw, "c02toss": c02toss, "c02note": c02note, "c09": c09, "c11bench": c11bench, "c11press": c11press, "c14a": c14a, "c14b": c14b}
_ = (iron, lerp)
